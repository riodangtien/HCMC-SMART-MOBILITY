CREATE TABLE runs (
    run_id TEXT PRIMARY KEY,
    scenario_id TEXT NOT NULL,
    network_id TEXT NOT NULL,
    request_json TEXT NOT NULL,
    state TEXT NOT NULL CHECK(state IN ('QUEUED','VALIDATING','RUNNING','COMPLETED','CANCELLED','FAILED','BLOCKED')),
    reason TEXT,
    created REAL NOT NULL,
    updated REAL NOT NULL,
    cancel_requested INTEGER NOT NULL DEFAULT 0 CHECK(cancel_requested IN (0,1)),
    worker_pid INTEGER,
    worker_created REAL,
    last_sequence INTEGER NOT NULL DEFAULT 0,
    last_sim_time_s INTEGER
);
CREATE INDEX run_queue ON runs(state, created, run_id);
CREATE UNIQUE INDEX one_worker ON runs ((1)) WHERE state IN ('VALIDATING','RUNNING');
CREATE TABLE idempotency (
    key_hash TEXT PRIMARY KEY,
    request_hash TEXT NOT NULL,
    run_id TEXT NOT NULL REFERENCES runs(run_id)
);
CREATE TABLE artifacts (
    run_id TEXT NOT NULL REFERENCES runs(run_id),
    artifact_id TEXT NOT NULL,
    relative_path TEXT NOT NULL,
    sha256 TEXT NOT NULL,
    size INTEGER NOT NULL,
    PRIMARY KEY(run_id, artifact_id)
);
CREATE TABLE mock_sessions (
    token_hash TEXT PRIMARY KEY,
    alias TEXT NOT NULL UNIQUE,
    expires REAL NOT NULL
);
CREATE TABLE consents (
    token_hash TEXT NOT NULL REFERENCES mock_sessions(token_hash) ON DELETE CASCADE,
    scope TEXT NOT NULL CHECK(scope IN ('schedule','priority','accessibility')),
    expires REAL NOT NULL,
    PRIMARY KEY(token_hash, scope)
);
