"""Mock citizen incident reports. Synthetic alias only, never dispatched outside the app."""

import re
import secrets
import time

from services.backend.store import ServiceError

LIMIT = 500
# Free text must not carry contact or identity data: phone, e-mail, 9/12-digit ID numbers.
PII = re.compile(
    r"[\w.+-]+@[\w-]+\.[\w.]+"
    r"|(?:\+?84|0)(?:[\s.-]?\d){8,10}"
    r"|\b\d{9}\b|\b\d{12}\b",
)


def public(row):
    return {
        "incident_id": row["incident_id"],
        "alias": row["alias"],
        "network_id": row["network_id"],
        "edge_id": row["edge_id"],
        "category": row["category"],
        "note": row["note"],
        "status": row["status"],
        "created_utc_s": row["created"],
        "updated_utc_s": row["updated"],
        "data_class": "MOCK",
        "dispatched": False,
    }


class Incidents:
    def __init__(self, store, clock=time.time):
        self.store = store
        self.clock = clock

    def create(self, alias, q):
        note = " ".join(q.note.split())
        if PII.search(note):
            raise ServiceError("PII_NOT_ALLOWED", 422)
        now = self.clock()
        incident_id = "inc-" + secrets.token_hex(6)
        with self.store.transaction() as db:
            # the same report sent again within 2 minutes (double tap, retry) is not a new one
            same = db.execute(
                "SELECT * FROM mock_incidents WHERE alias=? AND category=? AND note=? "
                "AND coalesce(edge_id,'')=coalesce(?,'') AND created>? ORDER BY created DESC",
                (alias, q.category, note, q.edge_id, now - 120),
            ).fetchone()
            if same:
                return public(same)
            db.execute(
                "INSERT INTO mock_incidents VALUES(?,?,?,?,?,?,?,?,?)",
                (
                    incident_id,
                    alias,
                    q.network_id,
                    q.edge_id,
                    q.category,
                    note,
                    "RECEIVED",
                    now,
                    now,
                ),
            )
            db.execute(
                "DELETE FROM mock_incidents WHERE incident_id NOT IN "
                "(SELECT incident_id FROM mock_incidents ORDER BY created DESC LIMIT ?)",
                (LIMIT,),
            )
            row = db.execute(
                "SELECT * FROM mock_incidents WHERE incident_id=?", (incident_id,)
            ).fetchone()
        return public(row)

    def list(self, limit=50, status=None):
        with self.store.transaction() as db:
            sql = "SELECT * FROM mock_incidents"
            args = []
            if status:
                sql += " WHERE status=?"
                args.append(status)
            rows = db.execute(sql + " ORDER BY created DESC LIMIT ?", (*args, limit)).fetchall()
        return [public(r) for r in rows]

    def set_status(self, incident_id, status):
        with self.store.transaction() as db:
            row = db.execute(
                "SELECT * FROM mock_incidents WHERE incident_id=?", (incident_id,)
            ).fetchone()
            if row is None:
                raise ServiceError("INCIDENT_NOT_FOUND", 404)
            if row["status"] != "RECEIVED":
                raise ServiceError("INCIDENT_ALREADY_CLOSED", 409)
            db.execute(
                "UPDATE mock_incidents SET status=?, updated=? WHERE incident_id=?",
                (status, self.clock(), incident_id),
            )
            row = db.execute(
                "SELECT * FROM mock_incidents WHERE incident_id=?", (incident_id,)
            ).fetchone()
        return public(row)
