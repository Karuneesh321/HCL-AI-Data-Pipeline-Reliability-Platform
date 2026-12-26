
import sqlite3
import json
from pathlib import Path
from datetime import datetime, timezone


class RecoveryAuditLogger:
    """Persist recovery activities in a local SQLite database."""

    def __init__(self, db_path="recovery_output/recovery_audit.db"):
        self.db_path = Path(db_path)
        self.db_path.parent.mkdir(parents=True, exist_ok=True)
        self._create_table()

    def _connect(self):
        return sqlite3.connect(self.db_path)

    def _create_table(self):
        with self._connect() as connection:
            connection.execute("""
                CREATE TABLE IF NOT EXISTS recovery_audit (
                    audit_id INTEGER PRIMARY KEY AUTOINCREMENT,
                    incident_id TEXT NOT NULL,
                    run_id TEXT,
                    action_type TEXT NOT NULL,
                    performed_by TEXT NOT NULL,
                    status TEXT NOT NULL,
                    details TEXT,
                    created_at TEXT NOT NULL
                )
            """)

    def log_event(
        self,
        incident_id,
        action_type,
        performed_by,
        status,
        run_id=None,
        details=None,
    ):
        if not incident_id:
            raise ValueError("incident_id is required.")

        if not action_type:
            raise ValueError("action_type is required.")

        if not performed_by:
            raise ValueError("performed_by is required.")

        if not status:
            raise ValueError("status is required.")

        timestamp = datetime.now(timezone.utc).isoformat()

        details_json = json.dumps(
            details if details is not None else {},
            default=str
        )

        with self._connect() as connection:
            cursor = connection.execute("""
                INSERT INTO recovery_audit (
                    incident_id,
                    run_id,
                    action_type,
                    performed_by,
                    status,
                    details,
                    created_at
                )
                VALUES (?, ?, ?, ?, ?, ?, ?)
            """, (
                incident_id,
                run_id,
                action_type,
                performed_by,
                status,
                details_json,
                timestamp,
            ))

            return cursor.lastrowid

    def get_incident_history(self, incident_id):
        with self._connect() as connection:
            connection.row_factory = sqlite3.Row

            rows = connection.execute("""
                SELECT *
                FROM recovery_audit
                WHERE incident_id = ?
                ORDER BY audit_id ASC
            """, (incident_id,)).fetchall()

        records = []

        for row in rows:
            record = dict(row)
            record["details"] = json.loads(record["details"])
            records.append(record)

        return records

    def get_all_events(self):
        with self._connect() as connection:
            connection.row_factory = sqlite3.Row

            rows = connection.execute("""
                SELECT *
                FROM recovery_audit
                ORDER BY audit_id ASC
            """).fetchall()

        records = []

        for row in rows:
            record = dict(row)
            record["details"] = json.loads(record["details"])
            records.append(record)

        return records
