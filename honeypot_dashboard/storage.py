import sqlite3
from pathlib import Path


SCHEMA = """
CREATE TABLE IF NOT EXISTS lab_sessions (
    session_id TEXT PRIMARY KEY,
    source_ip TEXT NOT NULL,
    attempted_username TEXT,
    review_status TEXT NOT NULL DEFAULT 'new'
        CHECK (review_status IN ('new', 'reviewed'))
);

CREATE TABLE IF NOT EXISTS interaction_events (
    session_id TEXT NOT NULL REFERENCES lab_sessions(session_id) ON DELETE CASCADE,
    event_type TEXT NOT NULL,
    timestamp_utc TEXT NOT NULL,
    source_ip TEXT NOT NULL,
    attempted_username TEXT,
    command_input TEXT
);

CREATE INDEX IF NOT EXISTS interaction_events_timeline
    ON interaction_events(session_id, timestamp_utc);

CREATE UNIQUE INDEX IF NOT EXISTS interaction_events_identity
    ON interaction_events (
        session_id,
        event_type,
        timestamp_utc,
        source_ip,
        COALESCE(attempted_username, ''),
        COALESCE(command_input, '')
    );
"""


def initialize_database(database_path):
    database_path = Path(database_path)
    database_path.parent.mkdir(parents=True, exist_ok=True)
    connection = sqlite3.connect(database_path)
    try:
        connection.execute("PRAGMA foreign_keys = ON")
        connection.executescript(SCHEMA)
    finally:
        connection.close()


def open_database(database_path):
    connection = sqlite3.connect(database_path)
    connection.row_factory = sqlite3.Row
    connection.execute("PRAGMA foreign_keys = ON")
    connection.execute("PRAGMA busy_timeout = 5000")
    return connection
