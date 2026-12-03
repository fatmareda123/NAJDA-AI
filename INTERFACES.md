# NAJDA AI — Shared Interfaces

## 1. AI Service (`ai_service.py`)
- **Function:** `analyze_incident(description: str, location: str | None, people_affected: str | int | None) -> dict`
- **Raises:** `IncidentAnalysisError`
- **Output Keys (Strict Pydantic Schema):**
  - `incident_type`: `"Fire" | "Road Accident" | "Earthquake" | "Flood" | "Other"`
  - `severity`: `"Low" | "Medium" | "High" | "Critical" | "Unknown"`
  - `risk_factors`: `list[str]`
  - `required_resource_types`: `list["Ambulance" | "Fire Truck" | "Hospital"]`
  - `missing_information`: `list[str]`
  - `response_plan`: `list[str]`
  - `public_safety_advice`: `list[str]`

## 2. Database (`database.py`)
- `init_db() -> None`
- `seed_resources() -> None`
- `save_incident(description, location, people_affected, analysis, is_possible_duplicate, matched_incident_id=None) -> int`
- `get_recent_incidents(limit=20) -> list[dict]`
- `find_available_resources(area, required_types) -> list[dict]`
- `get_dashboard_stats() -> dict` (`total_incidents`, `critical_incidents`, `available_resources`)

## 3. Backend (`incident_service.py`)
- **Function:** `process_incident(description: str, location: str, people_affected: int | None) -> dict`
- **Raises:** `ValueError` (invalid input), `AIAnalysisError` (AI failure)
- **Returns:** 13-key dictionary (`incident_id`, `incident_type`, `severity`, `risk_factors`, `required_resource_types`, `missing_information`, `is_possible_duplicate`, `matched_incident_id`, `duplicate_reason`, `matched_resources`, `response_plan`, `public_safety_advice`, `requires_human_review`).

## 4. Frontend (`app.py`)
- Calls `process_incident()`, `get_dashboard_stats()`, `get_recent_incidents()`, and `find_available_resources()`.
