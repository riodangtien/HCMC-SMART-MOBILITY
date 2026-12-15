"""SQLite metadata. Each mutation has a bounded transaction."""

import hashlib
import json
import secrets
import sqlite3
import time
from contextlib import closing, contextmanager

from services.unified.common import ROOT

TERMINAL = {"COMPLETED", "CANCELLED", "FAILED", "BLOCKED"}
ACTIVE = ("VALIDATING", "RUNNING")


class ServiceError(Exception):
    def __init__(self, code, status=409):
        super().__init__(code)
        self.code, self.status = code, status


def key_hash(value):
    return hashlib.sha256(value.encode()).hexdigest()


class Store:
    def __init__(self, path):
        self.path = path

    def connect(self):
        con = sqlite3.connect(self.path, timeout=2)
        con.row_factory = sqlite3.Row
        con.execute("PRAGMA foreign_keys=ON")
        return con

    @contextmanager
    def transaction(self):
        with closing(self.connect()) as con, con:
            con.execute("BEGIN IMMEDIATE")
            yield con

    def migrate(self):
        steps = ("database/phase04-v1.sql", "database/phase05c-v2.sql", "database/phase07-v3.sql")
        with closing(self.connect()) as con:
            version = con.execute("PRAGMA user_version").fetchone()[0]
            if version not in range(len(steps) + 1):
                raise ServiceError("DATABASE_SCHEMA_INCOMPATIBLE", 503)
            if version == 0:
                con.execute("PRAGMA journal_mode=WAL")
            for number, rel in enumerate(steps[version:], start=version + 1):
                migration = (ROOT / rel).read_text(encoding="utf-8")
                con.executescript(
                    f"BEGIN IMMEDIATE;\n{migration}\nPRAGMA user_version={number};\nCOMMIT;"
                )
            self.check()

    def check(self):
        with closing(self.connect()) as con:
            if con.execute("PRAGMA quick_check").fetchone()[0] != "ok":
                raise ServiceError("DATABASE_CORRUPTED", 503)
            con.execute("SELECT state FROM runs LIMIT 1")

    def create(self, payload, key, limit):
        body = json.dumps(payload, sort_keys=True, separators=(",", ":"))
        with self.transaction() as con:
            if key:
                existing = self.find_key(con, key, body)
                if existing:
                    return existing, False
            count = con.execute("SELECT count(*) FROM runs WHERE state='QUEUED'").fetchone()[0]
            if count >= limit:
                raise ServiceError("QUEUE_FULL", 503)
            run_id = "r-" + secrets.token_hex(16)
            now = time.time()
            con.execute(
                "INSERT INTO runs(run_id,scenario_id,network_id,request_json,"
                "state,created,updated) "
                "VALUES(?,?,?,?,'QUEUED',?,?)",
                (run_id, payload["scenario_id"], payload["network_id"], body, now, now),
            )
            if key:
                con.execute(
                    "INSERT INTO idempotency VALUES(?,?,?)", (key_hash(key), key_hash(body), run_id)
                )
            return self.lookup(con, run_id), True

    def find_key(self, con, key, body):
        stored = con.execute(
            "SELECT * FROM idempotency WHERE key_hash=?", (key_hash(key),)
        ).fetchone()
        if stored is None:
            return None
        if stored["request_hash"] != key_hash(body):
            raise ServiceError("IDEMPOTENCY_CONFLICT")
        return self.lookup(con, stored["run_id"])

    def previous(self, key, payload):
        if key is None:
            return None
        with closing(self.connect()) as con:
            return self.find_key(
                con, key, json.dumps(payload, sort_keys=True, separators=(",", ":"))
            )

    @staticmethod
    def lookup(con, run_id):
        row = con.execute("SELECT * FROM runs WHERE run_id=?", (run_id,)).fetchone()
        if row is None:
            raise ServiceError("RUN_NOT_FOUND", 404)
        return dict(row)

    def run(self, run_id):
        with closing(self.connect()) as con:
            return self.lookup(con, run_id)

    def list(self, limit=50):
        with closing(self.connect()) as con:
            return [
                dict(row)
                for row in con.execute(
                    "SELECT * FROM runs ORDER BY created DESC,run_id LIMIT ?", (limit,)
                )
            ]

    def claim(self):
        with self.transaction() as con:
            if con.execute("SELECT 1 FROM runs WHERE state IN ('VALIDATING','RUNNING')").fetchone():
                return None
            row = con.execute(
                "SELECT run_id FROM runs WHERE state='QUEUED' ORDER BY created, run_id LIMIT 1"
            ).fetchone()
            if row is None:
                return None
            run_id = row["run_id"]
            con.execute(
                "UPDATE runs SET state='VALIDATING',updated=? WHERE run_id=?", (time.time(), run_id)
            )
            return self.lookup(con, run_id)

    def in_flight(self):
        with closing(self.connect()) as con:
            return [
                dict(row)
                for row in con.execute("SELECT * FROM runs WHERE state IN ('VALIDATING','RUNNING')")
            ]

    def owner(self, run_id, pid, created):
        with self.transaction() as con:
            con.execute(
                "UPDATE runs SET worker_pid=?,worker_created=?,updated=? WHERE run_id=? "
                "AND state='VALIDATING'",
                (pid, created, time.time(), run_id),
            )

    def cancel(self, run_id):
        with self.transaction() as con:
            row = self.lookup(con, run_id)
            if row["state"] in TERMINAL:
                raise ServiceError("RUN_ALREADY_TERMINAL")
            con.execute(
                "UPDATE runs SET cancel_requested=1,updated=?,"
                "state=CASE WHEN state='QUEUED' THEN 'CANCELLED' ELSE state END,"
                "reason=CASE WHEN state='QUEUED' THEN 'OPERATOR_CANCELLED' ELSE reason END "
                "WHERE run_id=?",
                (time.time(), run_id),
            )
            return self.lookup(con, run_id)

    def update(self, run_id, state, reason=None, sequence=0, sim_time=None, artifacts=()):
        if state not in TERMINAL | {"RUNNING"}:
            raise ValueError("INVALID_WORKER_STATE")
        with self.transaction() as con:
            cur = con.execute(
                "UPDATE runs SET state=?,reason=?,updated=?,last_sequence=max(last_sequence,?),"
                "last_sim_time_s=coalesce(?,last_sim_time_s) WHERE run_id=? "
                "AND state IN ('VALIDATING','RUNNING')",
                (state, reason, time.time(), sequence, sim_time, run_id),
            )
            if cur.rowcount:
                con.executemany(
                    "INSERT INTO artifacts VALUES(?,?,?,?,?)",
                    [(run_id, *artifact) for artifact in artifacts],
                )

    def artifact_rows(self, run_id):
        with closing(self.connect()) as con:
            return [
                dict(row)
                for row in con.execute(
                    "SELECT * FROM artifacts WHERE run_id=? ORDER BY artifact_id", (run_id,)
                )
            ]
