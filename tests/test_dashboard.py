import json
import sqlite3
import tempfile
import unittest
from pathlib import Path

from honeypot_dashboard.collector import import_jsonl
from honeypot_dashboard import HOST_ONLY_BIND_ADDRESS, create_app


class CowrieImportTests(unittest.TestCase):
    def test_import_keeps_only_allowed_fields_and_removes_successful_raw_batch(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            raw_path = root / "cowrie.jsonl"
            database_path = root / "lab.sqlite3"
            sentinel = "SYNTHETIC_SENTINEL_DO_NOT_STORE"
            records = [
                {
                    "eventid": "cowrie.session.connect",
                    "timestamp": "2026-07-01T10:00:00Z",
                    "session": "LAB-7F2A",
                    "src_ip": "192.168.56.1",
                    "dst_port": 2222,
                    "fingerprint": "not-retained",
                },
                {
                    "eventid": "cowrie.login.failed",
                    "timestamp": "2026-07-01T10:00:01Z",
                    "session": "LAB-7F2A",
                    "src_ip": "192.168.56.1",
                    "username": "analyst_demo",
                    "password": sentinel,
                    "message": "synthetic password " + sentinel,
                },
                {
                    "eventid": "cowrie.command.input",
                    "timestamp": "2026-07-01T10:00:02Z",
                    "session": "LAB-7F2A",
                    "src_ip": "192.168.56.1",
                    "input": "whoami",
                    "env": {"HOME": "/tmp"},
                },
            ]
            raw_path.write_text(
                "".join(json.dumps(record) + "\n" for record in records),
                encoding="utf-8",
            )

            imported = import_jsonl(raw_path, database_path)

            self.assertEqual(imported, 3)
            self.assertFalse(raw_path.exists())
            connection = sqlite3.connect(database_path)
            try:
                session = connection.execute(
                    "SELECT session_id, source_ip, attempted_username, review_status "
                    "FROM lab_sessions"
                ).fetchone()
                events = connection.execute(
                    "SELECT event_type, timestamp_utc, source_ip, attempted_username, command_input "
                    "FROM interaction_events ORDER BY timestamp_utc, rowid"
                ).fetchall()
                session_columns = [
                    row[1] for row in connection.execute("PRAGMA table_info(lab_sessions)")
                ]
                event_columns = [
                    row[1] for row in connection.execute("PRAGMA table_info(interaction_events)")
                ]
            finally:
                connection.close()

            self.assertEqual(
                session,
                ("LAB-7F2A", "192.168.56.1", "analyst_demo", "new"),
            )
            self.assertEqual([event[0] for event in events], [
                "cowrie.session.connect",
                "cowrie.login.failed",
                "cowrie.command.input",
            ])
            self.assertEqual(events[2][4], "whoami")
            self.assertEqual(
                session_columns,
                ["session_id", "source_ip", "attempted_username", "review_status"],
            )
            self.assertEqual(
                event_columns,
                [
                    "session_id",
                    "event_type",
                    "timestamp_utc",
                    "source_ip",
                    "attempted_username",
                    "command_input",
                ],
            )
            self.assertNotIn(sentinel.encode(), database_path.read_bytes())

    def test_failed_import_keeps_raw_batch_and_rolls_back_all_events(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            raw_path = root / "broken.jsonl"
            database_path = root / "lab.sqlite3"
            records = [
                {
                    "eventid": "cowrie.session.connect",
                    "timestamp": "2026-07-01T10:00:00Z",
                    "session": "LAB-7F2A",
                    "src_ip": "192.168.56.1",
                },
                {
                    "eventid": "cowrie.command.input",
                    "timestamp": "2026-07-01T10:00:01Z",
                    "session": "LAB-7F2A",
                    "src_ip": "203.0.113.8",
                    "input": "whoami",
                },
            ]
            raw_path.write_text(
                "".join(json.dumps(record) + "\n" for record in records),
                encoding="utf-8",
            )

            with self.assertRaisesRegex(ValueError, "source IP"):
                import_jsonl(raw_path, database_path)

            self.assertTrue(raw_path.exists())
            connection = sqlite3.connect(database_path)
            try:
                session_count = connection.execute(
                    "SELECT COUNT(*) FROM lab_sessions"
                ).fetchone()[0]
                event_count = connection.execute(
                    "SELECT COUNT(*) FROM interaction_events"
                ).fetchone()[0]
            finally:
                connection.close()
            self.assertEqual((session_count, event_count), (0, 0))


class DashboardHttpTests(unittest.TestCase):
    def test_search_timeline_and_review_update_use_imported_session(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            raw_path = root / "cowrie.jsonl"
            database_path = root / "lab.sqlite3"
            records = [
                {
                    "eventid": "cowrie.session.connect",
                    "timestamp": "2026-07-01T10:00:00Z",
                    "session": "LAB-7F2A",
                    "src_ip": "192.168.56.1",
                },
                {
                    "eventid": "cowrie.login.failed",
                    "timestamp": "2026-07-01T10:00:01Z",
                    "session": "LAB-7F2A",
                    "username": "analyst_demo",
                },
                {
                    "eventid": "cowrie.command.input",
                    "timestamp": "2026-07-01T10:00:02Z",
                    "session": "LAB-7F2A",
                    "input": "whoami",
                },
            ]
            raw_path.write_text(
                "".join(json.dumps(record) + "\n" for record in records),
                encoding="utf-8",
            )
            import_jsonl(raw_path, database_path)

            app = create_app(database_path)
            app.config["TESTING"] = True
            client = app.test_client()
            origin = "http://192.168.56.10:8080"

            response = client.get(
                "/?q=whoami&review_status=new",
                base_url=origin,
            )

            self.assertEqual(response.status_code, 200)
            body = response.get_data(as_text=True)
            self.assertIn("LAB-7F2A", body)
            self.assertIn("whoami", body)
            self.assertIn("192.168.56.1", body)
            self.assertIn("analyst_demo", body)
            self.assertIn("Connection opened", body)
            self.assertIn("Authentication attempted", body)
            self.assertIn("Command input", body)
            self.assertIn("SIMULATED", body)
            self.assertIn("refreshes every 7 seconds while idle", body)
            self.assertIn("window.location.reload()", body)
            self.assertLess(body.index("Connection opened"), body.index("Authentication attempted"))
            self.assertLess(body.index("Authentication attempted"), body.index("Command input"))

            by_timestamp = client.get(
                "/?q=10%3A00%3A02",
                base_url=origin,
            )
            self.assertIn("LAB-7F2A", by_timestamp.get_data(as_text=True))

            no_matches = client.get(
                "/?q=does-not-exist",
                base_url=origin,
            )
            self.assertEqual(no_matches.status_code, 200)
            self.assertIn("No matching lab sessions", no_matches.get_data(as_text=True))
            self.assertEqual(
                client.get("/", base_url="http://untrusted.example").status_code,
                400,
            )

            rejected = client.post(
                "/sessions/LAB-7F2A/review-status",
                data={"review_status": "reviewed", "filter_status": "all"},
                headers={"Origin": "http://untrusted.example"},
                base_url=origin,
            )
            self.assertEqual(rejected.status_code, 403)

            updated = client.post(
                "/sessions/LAB-7F2A/review-status",
                data={"review_status": "reviewed", "q": "whoami", "filter_status": "new"},
                headers={"Origin": origin},
                base_url=origin,
                follow_redirects=True,
            )

            self.assertEqual(updated.status_code, 200)
            self.assertIn("REVIEWED", updated.get_data(as_text=True))
            self.assertNotIn(">NEW<", updated.get_data(as_text=True))

            reset = client.post(
                "/sessions/LAB-7F2A/review-status",
                data={"review_status": "new", "q": "", "filter_status": "reviewed"},
                headers={"Origin": origin},
                base_url=origin,
                follow_redirects=True,
            )
            self.assertEqual(reset.status_code, 200)
            self.assertIn(">NEW<", reset.get_data(as_text=True))

    def test_dashboard_service_is_bound_to_the_host_only_address(self):
        root = Path(__file__).resolve().parents[1]
        service_path = root / "systemd" / "dashboard.service"
        service = service_path.read_text(encoding="utf-8")
        test_client = (root / "scripts" / "run_lab_client.py").read_text(
            encoding="utf-8"
        )

        self.assertEqual(HOST_ONLY_BIND_ADDRESS, "192.168.56.10")
        self.assertIn(
            "--listen=192.168.56.10:8080 app:app",
            service,
        )
        self.assertNotIn("0.0.0.0", service)
        self.assertIn('"192.168.56.10"', test_client)
        self.assertNotIn('"--host"', test_client)


if __name__ == "__main__":
    unittest.main()
