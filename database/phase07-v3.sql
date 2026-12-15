CREATE TABLE accounts (
    username TEXT PRIMARY KEY CHECK(length(username) BETWEEN 3 AND 32),
    password_hash TEXT NOT NULL,
    role TEXT NOT NULL CHECK(role IN ('citizen','operator')),
    created REAL NOT NULL,
    failed INTEGER NOT NULL DEFAULT 0,
    locked_until REAL NOT NULL DEFAULT 0,
    trip_json TEXT
);
ALTER TABLE mock_sessions ADD COLUMN username TEXT REFERENCES accounts(username) ON DELETE CASCADE;
