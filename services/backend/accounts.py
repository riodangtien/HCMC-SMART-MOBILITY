"""Local accounts for the campus deployment: scrypt password hashes, two roles.

Residents register themselves (role citizen). Operators are created on the server
machine with ``python -m services.backend.accounts create <name> --role operator``.
Only the hash is stored; sessions reuse the httpOnly session cookie of identity.py.
"""

import argparse
import getpass
import hashlib
import hmac
import json
import re
import secrets
import time

from services.backend.store import ServiceError

USERNAME = re.compile(r"^[a-z0-9][a-z0-9._-]{2,31}$")
SCRYPT = {"n": 2**14, "r": 8, "p": 1, "dklen": 32}
MAX_FAILED = 5
LOCK_S = 300
MAX_ACCOUNTS = 5000


def hash_password(password, salt=None):
    salt = salt or secrets.token_bytes(16)
    digest = hashlib.scrypt(password.encode(), salt=salt, **SCRYPT)
    return f"scrypt${SCRYPT['n']}${SCRYPT['r']}${SCRYPT['p']}${salt.hex()}${digest.hex()}"


DUMMY = hash_password("not-a-real-account")


def check_password(password, stored):
    try:
        _, n, r, p, salt, digest = stored.split("$")
        got = hashlib.scrypt(
            password.encode(), salt=bytes.fromhex(salt), n=int(n), r=int(r), p=int(p), dklen=32
        )
    except (ValueError, TypeError):
        return False
    return hmac.compare_digest(got.hex(), digest)


def valid_password(password, username):
    if not 8 <= len(password) <= 128:
        raise ServiceError("PASSWORD_LENGTH_8_TO_128", 422)
    if password.lower() == username or password.isdigit() and len(set(password)) <= 2:
        raise ServiceError("PASSWORD_TOO_WEAK", 422)


class Accounts:
    def __init__(self, store, clock=time.time):
        self.store, self.clock = store, clock

    def create(self, username, password, role="citizen"):
        username = username.strip().lower()
        if not USERNAME.fullmatch(username):
            raise ServiceError("USERNAME_3_TO_32_LOWERCASE", 422)
        if role not in ("citizen", "operator"):
            raise ServiceError("ROLE_UNKNOWN", 422)
        valid_password(password, username)
        stored = hash_password(password)
        with self.store.transaction() as db:
            if db.execute("SELECT count(*) FROM accounts").fetchone()[0] >= MAX_ACCOUNTS:
                raise ServiceError("ACCOUNT_LIMIT", 503)
            if db.execute("SELECT 1 FROM accounts WHERE username=?", (username,)).fetchone():
                raise ServiceError("USERNAME_TAKEN", 409)
            db.execute(
                "INSERT INTO accounts(username,password_hash,role,created) VALUES(?,?,?,?)",
                (username, stored, role, self.clock()),
            )
        return {"username": username, "role": role}

    def verify(self, username, password):
        username = username.strip().lower()
        now = self.clock()
        error = None
        with self.store.transaction() as db:  # failures must commit, so raise after it
            row = db.execute(
                "SELECT password_hash,role,failed,locked_until FROM accounts WHERE username=?",
                (username,),
            ).fetchone()
            if row and row["locked_until"] > now:
                error = "ACCOUNT_TEMPORARILY_LOCKED"
            else:
                # hash even for unknown names so timing does not reveal which names exist
                ok = check_password(password, row["password_hash"] if row else DUMMY)
                if row and ok:
                    db.execute(
                        "UPDATE accounts SET failed=0, locked_until=0 WHERE username=?",
                        (username,),
                    )
                else:
                    error = "LOGIN_FAILED"
                    if row:
                        failed = row["failed"] + 1
                        locked = now + LOCK_S if failed >= MAX_FAILED else 0
                        db.execute(
                            "UPDATE accounts SET failed=?, locked_until=? WHERE username=?",
                            (0 if locked else failed, locked, username),
                        )
        if error:
            raise ServiceError(error, 429 if error.startswith("ACCOUNT") else 401)
        return {"username": username, "role": row["role"]}

    def role(self, username):
        with self.store.transaction() as db:
            row = db.execute("SELECT role FROM accounts WHERE username=?", (username,)).fetchone()
        return row["role"] if row else None

    def trip(self, username, value=None):
        with self.store.transaction() as db:
            if value is not None:
                db.execute(
                    "UPDATE accounts SET trip_json=? WHERE username=?",
                    (json.dumps(value, sort_keys=True), username),
                )
            row = db.execute(
                "SELECT trip_json FROM accounts WHERE username=?", (username,)
            ).fetchone()
        return json.loads(row["trip_json"]) if row and row["trip_json"] else None

    def delete(self, username):
        with self.store.transaction() as db:
            db.execute("DELETE FROM mock_sessions WHERE username=?", (username,))
            db.execute("DELETE FROM accounts WHERE username=?", (username,))


def main():
    from services.backend.config import Settings
    from services.backend.store import Store

    parser = argparse.ArgumentParser(description="Manage local HCMC Smart Mobility accounts")
    sub = parser.add_subparsers(dest="command", required=True)
    make = sub.add_parser("create")
    make.add_argument("username")
    make.add_argument("--role", choices=("citizen", "operator"), default="operator")
    sub.add_parser("list")
    args = parser.parse_args()
    s = Settings.load()
    s.prepare()
    store = Store(s.db)
    store.migrate()
    if args.command == "list":
        with store.transaction() as db:
            for r in db.execute("SELECT username,role,created FROM accounts ORDER BY username"):
                print(
                    r["username"],
                    r["role"],
                    time.strftime("%Y-%m-%d", time.localtime(r["created"])),
                )
        return 0
    password = getpass.getpass("Mật khẩu (ít nhất 8 ký tự): ")
    if password != getpass.getpass("Nhập lại mật khẩu: "):
        print("Hai lần nhập không khớp.")
        return 2
    try:
        print(json.dumps(Accounts(store).create(args.username, password, args.role)))
    except ServiceError as exc:
        print("Lỗi:", exc.code)
        return 2
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
