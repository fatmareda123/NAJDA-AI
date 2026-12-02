
import json

from ai_service import (
    analyze_incident,
    IncidentAnalysisError,
    close_ai_service
)


try:
    result = analyze_incident(
        description=(
            "A fuel truck overturned and caught fire. "
            "Several cars are nearby."
        ),
        location="El Warraq Ring Road, Giza, Egypt",
        people_affected=10
    )

    required_fields = {
        "incident_type",
        "severity",
        "risk_factors",
        "required_resource_types",
        "missing_information",
        "response_plan",
        "public_safety_advice"
    }

    assert set(result.keys()) == required_fields

    print("LIVE GEMINI TEST PASSED!")
    print("\nIncident Analysis:")
    print(json.dumps(result, indent=2, ensure_ascii=False))

    print("\nPython Type:", type(result))

except IncidentAnalysisError as e:
    print("LIVE GEMINI TEST FAILED!")
    print("Reason:", e)

finally:
    close_ai_service()
