"""Capability sessions: synthetic (mock) or bound to a local account (accounts.py).
Only token hashes and allowlisted scope expiry persist."""

import re
import secrets
import time

from services.backend.store import ServiceError, key_hash

SESSION_COOKIE = "hcmc_mock"
TOKEN = re.compile(r"^mock-[0-9a-f]{64}$")


class Identity:
    def __init__(self, store, clock=time.time):
        self.store = store
        self.clock = clock

    def create(self, ttl, username=None, role=None):
        token = "mock-" + secrets.token_hex(32)
        alias = ("acct-" if username else "synthetic-") + secrets.token_hex(8)
        now = self.clock()
        end = now + ttl
        with self.store.transaction() as db:
            self.purge(db, now)
            if db.execute("SELECT count(*) FROM mock_sessions").fetchone()[0] >= 2048:
                raise ServiceError("MOCK_SESSION_LIMIT", 503)
            db.execute(
                "INSERT INTO mock_sessions(token_hash,alias,expires,username) VALUES(?,?,?,?)",
                (key_hash(token), alias, end, username),
            )
        return token, {
            "mode": "ACCOUNT" if username else "MOCK",
            "alias": username or alias,
            "username": username,
            "role": role,
            "expires_utc_s": end,
            "consents": [],
            "claims": [],
            "normal_travel_available": True,
        }

    @staticmethod
    def purge(db, now):
        db.execute("DELETE FROM mock_sessions WHERE expires<=?", (now,))
        db.execute("DELETE FROM consents WHERE expires<=?", (now,))

    @staticmethod
    def token_key(token):
        if token is None:
            return None
        if not TOKEN.fullmatch(token):
            raise ServiceError("INVALID_MOCK_SESSION", 401)
        return key_hash(token)

    def access(self, token, *, scopes=None, ttl=None, revoke=False, logout=False):
        key = self.token_key(token)
        if key is None:
            if scopes or revoke or logout:
                raise ServiceError("MOCK_SESSION_REQUIRED", 401)
            return {
                "mode": "GUEST",
                "alias": None,
                "username": None,
                "role": None,
                "expires_utc_s": None,
                "consents": [],
                "claims": [],
                "normal_travel_available": True,
            }
        now = self.clock()
        result = None
        with self.store.transaction() as db:
            self.purge(db, now)
            row = db.execute(
                "SELECT s.alias,s.expires,s.username,a.role FROM mock_sessions s "
                "LEFT JOIN accounts a ON a.username=s.username WHERE s.token_hash=?",
                (key,),
            ).fetchone()
            if row and logout:
                db.execute("DELETE FROM mock_sessions WHERE token_hash=?", (key,))
            if row and not logout:
                if revoke:
                    db.execute("DELETE FROM consents WHERE token_hash=?", (key,))
                if scopes:
                    expiry = min(row["expires"], now + ttl)
                    db.executemany(
                        "INSERT INTO consents VALUES(?,?,?) ON CONFLICT(token_hash,scope) "
                        "DO UPDATE SET expires=excluded.expires",
                        [(key, s, expiry) for s in sorted(set(scopes))],
                    )
                claims = [
                    {"scope": r["scope"], "expires_utc_s": r["expires"]}
                    for r in db.execute(
                        "SELECT scope,expires FROM consents WHERE token_hash=? ORDER BY scope",
                        (key,),
                    )
                ]
                result = {
                    "mode": "ACCOUNT" if row["username"] else "MOCK",
                    "alias": row["username"] or row["alias"],
                    "username": row["username"],
                    "role": row["role"],
                    "expires_utc_s": row["expires"],
                    "consents": claims,
                    "claims": [
                        {
                            "kind": "account_scope" if row["username"] else "synthetic_scope",
                            **claim,
                            "verification": "LOCAL_ACCOUNT" if row["username"] else "MOCK_ONLY",
                        }
                        for claim in claims
                    ],
                    "normal_travel_available": True,
                }
        if not row:
            raise ServiceError("MOCK_SESSION_EXPIRED_OR_UNKNOWN", 401)
        return self.access(None) if logout else result

    def has(self, token, scope):
        return any(row["scope"] == scope for row in self.access(token)["consents"])
