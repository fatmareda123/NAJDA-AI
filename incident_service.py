from ai_service import analyze_incident
from database import (
    find_available_resources,
    get_recent_incidents,
    init_db,
    save_incident,
    seed_resources,
)

# Prepare the real database once when this module loads (safe to repeat).
init_db()
seed_resources()


class AIAnalysisError(Exception):
    pass


TEXT_FIELDS = ["incident_type", "severity"]
LIST_FIELDS = [
    "risk_factors",
    "required_resource_types",
    "missing_information",
    "response_plan",
    "public_safety_advice",
]


def validate_analysis(analysis: dict) -> None:
    if not isinstance(analysis, dict):
        raise AIAnalysisError("AI result is not a dictionary.")

    for field in TEXT_FIELDS:
        if field not in analysis:
            raise AIAnalysisError(f"Missing required field '{field}' in AI result.")
        if not isinstance(analysis[field], str) or not analysis[field].strip():
            raise AIAnalysisError(f"Field '{field}' must be a non-empty string.")

    for field in LIST_FIELDS:
        if field not in analysis:
            raise AIAnalysisError(f"Missing required field '{field}' in AI result.")
        if not isinstance(analysis[field], list):
            raise AIAnalysisError(f"Field '{field}' must be a list.")


def normalize_text(text: str | None) -> str:
    if not isinstance(text, str):
        return ""
    return " ".join(text.lower().split())


def detect_possible_duplicate(new_analysis: dict, location: str, recent_incidents: list) -> dict:
    new_type = normalize_text(new_analysis.get("incident_type"))
    new_location = normalize_text(location)

    for incident in recent_incidents:
        old_type = normalize_text(incident.get("incident_type"))
        old_location = normalize_text(incident.get("location"))

        if old_type and old_location and old_type == new_type and old_location == new_location:
            return {
                "is_possible_duplicate": True,
                "matched_incident_id": incident["id"],
                "duplicate_reason": "Same incident type and same area",
            }

    return {
        "is_possible_duplicate": False,
        "matched_incident_id": None,
        "duplicate_reason": None,
    }


def process_incident(description: str, location: str, people_affected: int | None) -> dict:
    # 1. Input Validation
    if not isinstance(description, str) or not description.strip():
        raise ValueError("Incident description cannot be empty.")

    if not isinstance(location, str) or not location.strip():
        raise ValueError("Incident location cannot be empty.")

    if people_affected is not None:
        if (
            isinstance(people_affected, bool)
            or not isinstance(people_affected, int)
            or people_affected < 0
        ):
            raise ValueError("people_affected must be a non-negative integer or None.")

    # 2. Call AI Service and validate output
    try:
        analysis = analyze_incident(description, location, people_affected)
    except Exception as error:
        raise AIAnalysisError(f"AI service failed: {error}") from error

    validate_analysis(analysis)

    # 3 + 4. Check previous incidents & detect possible duplicates
    recent_incidents = get_recent_incidents()
    duplicate_result = detect_possible_duplicate(analysis, location, recent_incidents)

    # 5. Find available resources in the area
    matched_resources = find_available_resources(
        location, analysis["required_resource_types"]
    )

    # 6. Save incident to SQLite
    incident_id = save_incident(
        description,
        location,
        people_affected,
        analysis,
        duplicate_result["is_possible_duplicate"],
        duplicate_result["matched_incident_id"],
    )

    # 7. Build final response dictionary
    return {
        "incident_id": incident_id,
        "incident_type": analysis["incident_type"],
        "severity": analysis["severity"],
        "risk_factors": analysis["risk_factors"],
        "required_resource_types": analysis["required_resource_types"],
        "missing_information": analysis["missing_information"],
        "is_possible_duplicate": duplicate_result["is_possible_duplicate"],
        "matched_incident_id": duplicate_result["matched_incident_id"],
        "duplicate_reason": duplicate_result["duplicate_reason"],
        "matched_resources": matched_resources,
        "response_plan": analysis["response_plan"],
        "public_safety_advice": analysis["public_safety_advice"],
        "requires_human_review": True,
    }


if __name__ == "__main__":
    try:
        first = process_incident("fire truck on ring road", "El Warraq", 5)
        print("FIRST:", first["incident_id"], first["is_possible_duplicate"])

        second = process_incident("same fire again", "El Warraq", 3)
        print("SECOND:", second["incident_id"], second["is_possible_duplicate"], second["matched_incident_id"])
    except ValueError as error:
        print("Input error:", error)
    except AIAnalysisError as error:
        print("AI analysis error:", error)
