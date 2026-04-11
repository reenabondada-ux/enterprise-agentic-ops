import json
from typing import Any, Dict, List, Optional

import psycopg
from psycopg.rows import dict_row

from config.settings import DATABASE_URL


def get_connection() -> psycopg.Connection:
    """Establish a connection to the PostgreSQL database."""
    return psycopg.connect(DATABASE_URL, row_factory=dict_row)


def initialize_db():
    """Initialize the database with the required tables."""
    with get_connection() as conn:
        with conn.cursor() as cursor:
            cursor.execute("""
                CREATE TABLE IF NOT EXISTS incidents (
                    incident_id TEXT PRIMARY KEY,
                    event_type TEXT,
                    description TEXT,
                    severity TEXT,
                    status TEXT,
                    retries INTEGER DEFAULT 0,
                    max_retries INTEGER DEFAULT 3,
                    validation_result TEXT,
                    final_resolution TEXT,
                    result_json JSONB,
                    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
                )
            """)

            cursor.execute("""
                CREATE TABLE IF NOT EXISTS incident_events (
                    id SERIAL PRIMARY KEY,
                    incident_id TEXT REFERENCES incidents(incident_id),
                    ts TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                    agent TEXT,
                    message TEXT,
                    payload_json JSONB
                )
            """)

            cursor.execute("""
                CREATE INDEX IF NOT EXISTS idx_incidents_status
                ON incidents(status)
            """)

            cursor.execute("""
                CREATE INDEX IF NOT EXISTS idx_incidents_severity
                ON incidents(severity)
            """)

            cursor.execute("""
                CREATE INDEX IF NOT EXISTS idx_incidents_created_at
                ON incidents(created_at)
            """)

            cursor.execute("""
                CREATE INDEX IF NOT EXISTS idx_incident_events_incident_id
                ON incident_events(incident_id)
            """)

        conn.commit()


def create_incident(record: Dict[str, Any]):
    with get_connection() as conn:
        with conn.cursor() as cursor:
            cursor.execute(
                """
                INSERT INTO incidents (
                    incident_id, event_type, description, severity, status,
                    retries, max_retries, validation_result, final_resolution, result_json
                ) VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, %s)
                """,
                (
                    record["incident_id"],
                    record["event_type"],
                    record["description"],
                    record["severity"],
                    record["status"],
                    record.get("retries", 0),
                    record.get("max_retries", 3),
                    record.get("validation_result"),
                    record.get("final_resolution"),
                    json.dumps(record.get("result_json"))
                        if record.get("result_json") is not None else None,
                ),
            )
        conn.commit()


def update_incident(incident_id: str, updates: Dict[str, Any]):
    allowed = {
        "updated_at", "status", "retries", "validation_result",
        "final_resolution", "result_json"
    }

    fields = []
    values = []
    for k, v in updates.items():
        if k in allowed:
            fields.append(f"{k} = %s")
            if k == "result_json" and v is not None:
                values.append(json.dumps(v))
            else:
                values.append(v)

    if not fields:
        return

    values.append(incident_id)

    with get_connection() as conn:
        with conn.cursor() as cursor:
            cursor.execute(
                f"UPDATE incidents SET {', '.join(fields)}, updated_at = CURRENT_TIMESTAMP WHERE incident_id = %s",
                values,
            )
        conn.commit()


def add_incident_event(
    incident_id: str,
    agent: str,
    message: str,
    payload: Optional[Dict[str, Any]] = None
):
    with get_connection() as conn:
        with conn.cursor() as cursor:
            cursor.execute(
                """
                INSERT INTO incident_events (incident_id, agent, message, payload_json)
                VALUES (%s, %s, %s, %s)
                """,
                (
                    incident_id,
                    agent,
                    message,
                    json.dumps(payload) if payload is not None else None,
                ),
            )
        conn.commit()


def list_incidents(limit: int = 100) -> List[Dict[str, Any]]:
    with get_connection() as conn:
        with conn.cursor() as cursor:
            cursor.execute(
                """
                SELECT * FROM incidents
                ORDER BY created_at DESC
                LIMIT %s
                """,
                (limit,),
            )
            return cursor.fetchall()


def get_incident(incident_id: str) -> Optional[Dict[str, Any]]:
    with get_connection() as conn:
        with conn.cursor() as cursor:
            cursor.execute(
                "SELECT * FROM incidents WHERE incident_id = %s",
                (incident_id,)
            )
            return cursor.fetchone()


def list_incident_events(incident_id: str) -> List[Dict[str, Any]]:
    with get_connection() as conn:
        with conn.cursor() as cursor:
            cursor.execute(
                """
                SELECT * FROM incident_events
                WHERE incident_id = %s
                ORDER BY ts ASC, id ASC
                """,
                (incident_id,),
            )
            return cursor.fetchall()


def get_metrics() -> Dict[str, Any]:
    with get_connection() as conn:
        with conn.cursor() as cursor:
            cursor.execute("SELECT COUNT(*) AS total FROM incidents")
            total = cursor.fetchone()["total"]

            cursor.execute("SELECT status, COUNT(*) AS c FROM incidents GROUP BY status")
            status_counts = {r["status"]: r["c"] for r in cursor.fetchall()}

            cursor.execute("SELECT AVG(retries) AS avg_retries FROM incidents")
            avg_retries = cursor.fetchone()["avg_retries"] or 0

            cursor.execute("SELECT severity, COUNT(*) AS c FROM incidents GROUP BY severity")
            severity_counts = {r["severity"]: r["c"] for r in cursor.fetchall()}

    return {
        "total_incidents": total,
        "status_counts": status_counts,
        "severity_counts": severity_counts,
        "avg_retries": round(avg_retries, 2),
    }


if __name__ == "__main__":
    print("Initializing database...")
    initialize_db()
    print("Database initialized successfully.")
