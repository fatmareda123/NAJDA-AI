"""SQLite data-access layer for the NAJDA AI MVP."""

import json
import sqlite3
from datetime import datetime, timezone
from pathlib import Path
from typing import Any


# Keep najda.db beside this Python file, regardless of the terminal's cwd.
DB_PATH = Path(__file__).resolve().with_name("najda.db")


RESOURCE_SEED_DATA = [
    ("Ambulance A1", "Ambulance", "El Warraq", "Available"),
    ("Ambulance A2", "Ambulance", "El Warraq", "Available"),
    ("Fire Truck F1", "Fire Truck", "El Warraq", "Available"),
    ("Ambulance A3", "Ambulance", "Dokki", "Available"),
    ("Fire Truck F2", "Fire Truck", "Giza", "Busy"),
    ("Hospital H1", "Hospital", "El Warraq", "Available"),
]


def _get_connection() -> sqlite3.Connection:
    """Open a configured connection and enable row dictionaries/FK checks."""
    connection = sqlite3.connect(DB_PATH)
    connection.row_factory = sqlite3.Row
    connection.execute("PRAGMA foreign_keys = ON")
    return connection


def _load_json(value: str | None, default: Any) -> Any:
    """Decode a JSON column, returning a default for NULL/empty values."""
    if value is None or value == "":
        return default
    return json.loads(value)


def init_db() -> None:
    """Create the MVP tables and indexes if they do not already exist."""
    connection = _get_connection()

    try:
        cursor = connection.cursor()

        cursor.execute(
            """
            CREATE TABLE IF NOT EXISTS incidents (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                description TEXT NOT NULL,
                location TEXT NOT NULL,
                people_affected INTEGER,
                incident_type TEXT,
                severity TEXT,
                risk_factors TEXT,
                required_resource_types TEXT,
                analysis_json TEXT,
                is_possible_duplicate INTEGER NOT NULL DEFAULT 0
                    CHECK (is_possible_duplicate IN (0, 1)),
                matched_incident_id INTEGER,
                created_at TEXT NOT NULL,
                FOREIGN KEY (matched_incident_id)
                    REFERENCES incidents(id)
            )
            """
        )

        cursor.execute(
            """
            CREATE TABLE IF NOT EXISTS resources (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                name TEXT NOT NULL,
                resource_type TEXT NOT NULL,
                area TEXT NOT NULL,
                status TEXT NOT NULL CHECK (
                    status IN ('Available', 'Busy', 'Unavailable')
                )
            )
            """
        )

        # Resource names identify the mock resource and prevent duplicate seeds.
        cursor.execute(
            """
            CREATE UNIQUE INDEX IF NOT EXISTS idx_resources_name
            ON resources(name)
            """
        )

        connection.commit()

    except Exception:
        connection.rollback()
        raise
    finally:
        connection.close()


def seed_resources() -> None:
    """Insert the sample resources; existing names are left unchanged."""
    connection = _get_connection()

    try:
        connection.executemany(
            """
            INSERT INTO resources (name, resource_type, area, status)
            VALUES (?, ?, ?, ?)
            ON CONFLICT(name) DO NOTHING
            """,
            RESOURCE_SEED_DATA,
        )
        connection.commit()

    except Exception:
        connection.rollback()
        raise
    finally:
        connection.close()


def save_incident(
    description,
    location,
    people_affected,
    analysis,
    is_possible_duplicate,
    matched_incident_id=None,
):
    """Save an incident and its AI analysis; return the new incident ID."""
    if not isinstance(description, str) or not description.strip():
        raise ValueError("description must be a non-empty string")
    if not isinstance(location, str) or not location.strip():
        raise ValueError("location must be a non-empty string")
    if people_affected is not None and (
        isinstance(people_affected, bool)
        or not isinstance(people_affected, int)
        or people_affected < 0
    ):
        raise ValueError("people_affected must be a non-negative integer or None")
    if not isinstance(analysis, dict):
        raise ValueError("analysis must be a dictionary")
    if is_possible_duplicate not in (True, False, 0, 1):
        raise ValueError("is_possible_duplicate must be True, False, 0, or 1")
    if matched_incident_id is not None and (
        isinstance(matched_incident_id, bool)
        or not isinstance(matched_incident_id, int)
    ):
        raise ValueError("matched_incident_id must be an integer or None")

    risk_factors = analysis.get("risk_factors", [])
    required_types = analysis.get("required_resource_types", [])
    if not isinstance(risk_factors, list):
        raise ValueError("analysis['risk_factors'] must be a list")
    if not isinstance(required_types, list):
        raise ValueError("analysis['required_resource_types'] must be a list")

    incident_type = analysis.get("incident_type")
    severity = analysis.get("severity")
    created_at = datetime.now(timezone.utc).isoformat()

    connection = _get_connection()
    try:
        cursor = connection.execute(
            """
            INSERT INTO incidents (
                description,
                location,
                people_affected,
                incident_type,
                severity,
                risk_factors,
                required_resource_types,
                analysis_json,
                is_possible_duplicate,
                matched_incident_id,
                created_at
            )
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            """,
            (
                description.strip(),
                location.strip(),
                people_affected,
                incident_type,
                severity,
                json.dumps(risk_factors, ensure_ascii=False),
                json.dumps(required_types, ensure_ascii=False),
                json.dumps(analysis, ensure_ascii=False),
                int(bool(is_possible_duplicate)),
                matched_incident_id,
                created_at,
            ),
        )
        incident_id = cursor.lastrowid
        connection.commit()
        return incident_id

    except Exception:
        connection.rollback()
        raise
    finally:
        connection.close()


def get_recent_incidents(limit=20):
    """Return recent incidents as dictionaries, newest first."""
    if isinstance(limit, bool) or not isinstance(limit, int) or limit < 1:
        raise ValueError("limit must be a positive integer")

    connection = _get_connection()
    try:
        rows = connection.execute(
            """
            SELECT
                id,
                description,
                location,
                people_affected,
                incident_type,
                severity,
                risk_factors,
                required_resource_types,
                analysis_json,
                is_possible_duplicate,
                matched_incident_id,
                created_at
            FROM incidents
            ORDER BY id DESC
            LIMIT ?
            """,
            (limit,),
        ).fetchall()

        results = []
        for row in rows:
            item = dict(row)
            item["risk_factors"] = _load_json(item["risk_factors"], [])
            item["required_resource_types"] = _load_json(
                item["required_resource_types"], []
            )
            item["analysis_json"] = _load_json(item["analysis_json"], {})
            item["is_possible_duplicate"] = bool(
                item["is_possible_duplicate"]
            )
            results.append(item)

        return results

    finally:
        connection.close()


def find_available_resources(area, required_types):
    """Return Available resources matching an area and requested types."""
    if not isinstance(area, str) or not area.strip():
        raise ValueError("area must be a non-empty string")
    if isinstance(required_types, str) or not isinstance(
        required_types, (list, tuple, set)
    ):
        raise ValueError("required_types must be a list, tuple, or set of strings")

    normalized_types = []
    for resource_type in required_types:
        if not isinstance(resource_type, str) or not resource_type.strip():
            raise ValueError("each required resource type must be a non-empty string")
        normalized_types.append(resource_type.strip().casefold())

    # An empty request means there are no resource types to search for.
    if not normalized_types:
        return []

    placeholders = ", ".join("?" for _ in normalized_types)
    query = f"""
        SELECT id, name, resource_type, area, status
        FROM resources
        WHERE status = ?
          AND LOWER(TRIM(area)) = LOWER(TRIM(?))
          AND LOWER(TRIM(resource_type)) IN ({placeholders})
        ORDER BY id ASC
    """
    parameters = ["Available", area.strip(), *normalized_types]

    connection = _get_connection()
    try:
        rows = connection.execute(query, parameters).fetchall()
        return [dict(row) for row in rows]
    finally:
        connection.close()

def get_dashboard_stats() -> dict:
    """Return real counts from SQLite for the dashboard overview."""
    connection = _get_connection()
    try:
        total_incidents = connection.execute(
            "SELECT COUNT(*) FROM incidents"
        ).fetchone()[0]
        critical_incidents = connection.execute(
            "SELECT COUNT(*) FROM incidents WHERE LOWER(TRIM(severity)) = 'critical'"
        ).fetchone()[0]
        available_resources = connection.execute(
            "SELECT COUNT(*) FROM resources WHERE status = 'Available'"
        ).fetchone()[0]
        return {
            "total_incidents": total_incidents,
            "critical_incidents": critical_incidents,
            "available_resources": available_resources,
        }
    finally:
        connection.close()

if __name__ == "__main__":
    # Running this file prepares the database and seeds mock resources only.
    # It deliberately does not insert a sample incident on every run.
    init_db()
    seed_resources()
    print("NAJDA database is ready.")
