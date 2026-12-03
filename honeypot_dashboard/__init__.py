from datetime import datetime
import os
from pathlib import Path
from urllib.parse import urlsplit

from flask import Flask, abort, redirect, render_template, request, url_for

from honeypot_dashboard.storage import initialize_database, open_database


HOST_ONLY_BIND_ADDRESS = "192.168.56.10"
DATABASE_PATH = Path(__file__).resolve().parents[1] / "data" / "lab.sqlite3"


def _search_pattern(query):
    escaped = query.replace("\\", "\\\\").replace("%", "\\%").replace("_", "\\_")
    return f"%{escaped}%"


def _session_rows(connection, query, review_status):
    pattern = _search_pattern(query)
    return connection.execute(
        """
        SELECT s.session_id, s.source_ip, s.attempted_username, s.review_status,
               MIN(e.timestamp_utc) AS started_at, COUNT(e.rowid) AS event_count
        FROM lab_sessions AS s
        JOIN interaction_events AS e ON e.session_id = s.session_id
        WHERE (? = '' OR
            s.session_id LIKE ? ESCAPE '\\' OR
            s.source_ip LIKE ? ESCAPE '\\' OR
            COALESCE(s.attempted_username, '') LIKE ? ESCAPE '\\' OR
            EXISTS (
                SELECT 1 FROM interaction_events AS match_event
                WHERE match_event.session_id = s.session_id
                  AND (
                    match_event.event_type LIKE ? ESCAPE '\\' OR
                    match_event.timestamp_utc LIKE ? ESCAPE '\\' OR
                    COALESCE(match_event.attempted_username, '') LIKE ? ESCAPE '\\' OR
                    COALESCE(match_event.command_input, '') LIKE ? ESCAPE '\\'
                  )
            )
        )
        AND (? = 'all' OR s.review_status = ?)
        GROUP BY s.session_id, s.source_ip, s.attempted_username, s.review_status
        ORDER BY started_at DESC, s.session_id
        LIMIT 100
        """,
        (
            query,
            pattern,
            pattern,
            pattern,
            pattern,
            pattern,
            pattern,
            pattern,
            review_status,
            review_status,
        ),
    ).fetchall()


def _format_timestamp(value):
    parsed = datetime.fromisoformat(value)
    return parsed.strftime("%Y-%m-%d %H:%M:%S.%f")[:-3] + " UTC"


def create_app(database_path=None):
    database_path = Path(
        database_path or os.environ.get("HONEYPOT_DB_PATH") or DATABASE_PATH
    )
    initialize_database(database_path)
    app = Flask(__name__, template_folder="templates")
    app.config.update(
        DATABASE=str(database_path),
        AUTO_REFRESH_SECONDS=7,
        TRUSTED_HOSTS=[HOST_ONLY_BIND_ADDRESS],
    )
    app.add_template_filter(_format_timestamp, "utc_timestamp")

    @app.get("/")
    def dashboard():
        query = request.args.get("q", "").strip()[:128]
        review_status = request.args.get("review_status", "all")
        if review_status not in {"all", "new", "reviewed"}:
            abort(400)

        connection = open_database(app.config["DATABASE"])
        try:
            counts = connection.execute(
                """
                SELECT COUNT(*) AS total,
                       SUM(review_status = 'new') AS new_count,
                       SUM(review_status = 'reviewed') AS reviewed_count
                FROM lab_sessions
                """
            ).fetchone()
            sessions = _session_rows(connection, query, review_status)
            selected_id = request.args.get("session", "")
            if not any(row["session_id"] == selected_id for row in sessions):
                selected_id = sessions[0]["session_id"] if sessions else ""

            selected = None
            events = []
            if selected_id:
                selected = connection.execute(
                    "SELECT session_id, source_ip, attempted_username, review_status "
                    "FROM lab_sessions WHERE session_id = ?",
                    (selected_id,),
                ).fetchone()
                events = connection.execute(
                    """
                    SELECT event_type, timestamp_utc, source_ip,
                           attempted_username, command_input
                    FROM interaction_events
                    WHERE session_id = ?
                    ORDER BY timestamp_utc, rowid
                    """,
                    (selected_id,),
                ).fetchall()
        finally:
            connection.close()

        return render_template(
            "dashboard.html",
            query=query,
            review_status=review_status,
            sessions=sessions,
            selected=selected,
            events=events,
            counts=counts,
            event_labels={
                "cowrie.session.connect": "Connection opened",
                "cowrie.login.failed": "Authentication attempted",
                "cowrie.login.success": "Authentication accepted",
                "cowrie.command.input": "Command input",
            },
        )

    @app.post("/sessions/<session_id>/review-status")
    def update_review_status(session_id):
        origin = request.headers.get("Origin")
        if origin:
            parsed_origin = urlsplit(origin)
            if parsed_origin.scheme != request.scheme or parsed_origin.netloc != request.host:
                abort(403)

        review_status = request.form.get("review_status", "")
        if review_status not in {"new", "reviewed"}:
            abort(400)
        filter_status = request.form.get("filter_status", "all")
        if filter_status not in {"all", "new", "reviewed"}:
            abort(400)
        if filter_status != "all" and filter_status != review_status:
            filter_status = review_status

        connection = open_database(app.config["DATABASE"])
        try:
            cursor = connection.execute(
                "UPDATE lab_sessions SET review_status = ? WHERE session_id = ?",
                (review_status, session_id),
            )
            if cursor.rowcount != 1:
                abort(404)
            connection.commit()
        finally:
            connection.close()

        return redirect(
            url_for(
                "dashboard",
                q=request.form.get("q", "")[:128],
                review_status=filter_status,
                session=session_id,
            )
        )

    return app


__all__ = ["HOST_ONLY_BIND_ADDRESS", "create_app"]
