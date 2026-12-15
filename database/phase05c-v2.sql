CREATE TABLE mock_incidents (
    incident_id TEXT PRIMARY KEY,
    alias TEXT NOT NULL,
    network_id TEXT,
    edge_id TEXT,
    category TEXT NOT NULL CHECK(category IN ('congestion','minor_crash','flooding','signal_fault','obstruction','other')),
    note TEXT NOT NULL DEFAULT '',
    status TEXT NOT NULL CHECK(status IN ('RECEIVED','ACKNOWLEDGED','DISMISSED')),
    created REAL NOT NULL,
    updated REAL NOT NULL
);
CREATE INDEX incident_recent ON mock_incidents(created DESC);
