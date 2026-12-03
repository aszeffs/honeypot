import argparse
import ipaddress
import json
import sqlite3
from datetime import datetime, timezone
from pathlib import Path

from honeypot_dashboard.storage import initialize_database

ALLOWED_TEST_CLIENT_IP = "192.168.56.1"
LOGIN_EVENTS = {"cowrie.login.failed", "cowrie.login.success"}
COMMAND_EVENT = "cowrie.command.input"


def _required_text(record, key, line_number, maximum):
    value = record.get(key)
    if not isinstance(value, str) or not value.strip() or len(value) > maximum:
        raise ValueError(f"invalid {key} in Cowrie event on line {line_number}")
    return value.strip()


def _timestamp_utc(value, line_number):
    if not isinstance(value, str):
        raise ValueError(f"invalid timestamp in Cowrie event on line {line_number}")
    try:
        parsed = datetime.fromisoformat(value.replace("Z", "+00:00"))
    except ValueError:
        raise ValueError(
            f"invalid timestamp in Cowrie event on line {line_number}"
        ) from None
    if parsed.tzinfo is None:
        raise ValueError(f"timestamp is not timezone-aware on line {line_number}")
    return parsed.astimezone(timezone.utc).isoformat(timespec="microseconds")


def _source_ip(value, previous, line_number):
    candidate = value if isinstance(value, str) and value else previous
    try:
        parsed = ipaddress.ip_address(candidate)
    except (ValueError, TypeError):
        raise ValueError(
            f"invalid test-client source IP in Cowrie event on line {line_number}"
        ) from None
    if isinstance(parsed, ipaddress.IPv6Address) and parsed.ipv4_mapped:
        parsed = parsed.ipv4_mapped
    normalized = str(parsed)
    if normalized != ALLOWED_TEST_CLIENT_IP:
        raise ValueError(
            f"unexpected source IP in Cowrie event on line {line_number}"
        )
    return normalized


def _read_records(raw_path):
    try:
        text = raw_path.read_text(encoding="utf-8")
    except UnicodeDecodeError:
        raise ValueError(f"Cowrie batch {raw_path.name} is not valid UTF-8") from None
    records = []
    for line_number, line in enumerate(text.splitlines(), start=1):
        if not line.strip():
            continue
        try:
            record = json.loads(line)
        except json.JSONDecodeError:
            raise ValueError(
                f"invalid JSON in Cowrie batch {raw_path.name} on line {line_number}"
            ) from None
        if not isinstance(record, dict):
            raise ValueError(
                f"Cowrie event is not an object in {raw_path.name} on line {line_number}"
            )
        records.append((line_number, record))
    if not records:
        raise ValueError(f"Cowrie batch {raw_path.name} contains no events")
    return records


def import_jsonl(raw_path, database_path):
    raw_path = Path(raw_path)
    if raw_path.suffix.lower() not in {".jsonl", ".ndjson"}:
        raise ValueError("Cowrie input must be a closed .jsonl or .ndjson batch")
    if not raw_path.is_file():
        raise FileNotFoundError(f"Cowrie batch not found: {raw_path}")

    records = _read_records(raw_path)
    initialize_database(database_path)
    connection = sqlite3.connect(database_path)
    try:
        connection.execute("PRAGMA foreign_keys = ON")
        connection.execute("BEGIN IMMEDIATE")
        context = {}
        for line_number, record in records:
            session_id = _required_text(record, "session", line_number, 255)
            event_type = _required_text(record, "eventid", line_number, 128)
            timestamp = _timestamp_utc(record.get("timestamp"), line_number)
            current = context.get(session_id)
            if current is None:
                previous = connection.execute(
                    "SELECT source_ip, attempted_username FROM lab_sessions "
                    "WHERE session_id = ?",
                    (session_id,),
                ).fetchone()
                current = {
                    "source_ip": previous[0] if previous else None,
                    "attempted_username": previous[1] if previous else None,
                }
                context[session_id] = current

            source_ip = _source_ip(record.get("src_ip"), current["source_ip"], line_number)
            username = current["attempted_username"]
            if event_type in LOGIN_EVENTS:
                username = _required_text(record, "username", line_number, 255)
            command_input = None
            if event_type == COMMAND_EVENT and "input" in record:
                command_input = record["input"]
                if not isinstance(command_input, str) or len(command_input) > 4096:
                    raise ValueError(
                        f"invalid command input in Cowrie event on line {line_number}"
                    )

            connection.execute(
                """
                INSERT INTO lab_sessions (
                    session_id, source_ip, attempted_username, review_status
                ) VALUES (?, ?, ?, 'new')
                ON CONFLICT(session_id) DO UPDATE SET
                    source_ip = excluded.source_ip,
                    attempted_username = COALESCE(
                        excluded.attempted_username, lab_sessions.attempted_username
                    )
                """,
                (session_id, source_ip, username),
            )
            connection.execute(
                """
                INSERT OR IGNORE INTO interaction_events (
                    session_id, event_type, timestamp_utc, source_ip,
                    attempted_username, command_input
                ) VALUES (?, ?, ?, ?, ?, ?)
                """,
                (session_id, event_type, timestamp, source_ip, username, command_input),
            )
            current["source_ip"] = source_ip
            if event_type in LOGIN_EVENTS:
                current["attempted_username"] = username

        connection.commit()
    except Exception:
        connection.rollback()
        raise
    finally:
        connection.close()

    raw_path.unlink()
    return len(records)


def import_directory(input_directory, database_path):
    batches = sorted(
        list(Path(input_directory).glob("*.jsonl"))
        + list(Path(input_directory).glob("*.ndjson"))
    )
    return sum(import_jsonl(batch, database_path) for batch in batches)


def main(argv=None):
    parser = argparse.ArgumentParser(
        description="Import closed Cowrie JSONL batches into the minimal lab database."
    )
    parser.add_argument("--input-dir", required=True, type=Path)
    parser.add_argument("--database", required=True, type=Path)
    arguments = parser.parse_args(argv)
    imported = import_directory(arguments.input_dir, arguments.database)
    print(f"Imported {imported} Cowrie events.")


if __name__ == "__main__":
    main()
