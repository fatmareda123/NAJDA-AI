import streamlit as st

from database import (
    find_available_resources,
    get_dashboard_stats,
    get_recent_incidents,
)
from incident_service import AIAnalysisError, process_incident

AREAS = ["El Warraq", "Dokki", "Giza"]

DEMO_DESCRIPTION = (
    "A fuel truck overturned and caught fire on El Warraq Ring Road. "
    "Several vehicles are nearby and approximately ten people may be affected."
)


def build_offline_demo_result(description: str, location: str) -> dict:
    """Return a clearly labeled offline sample result when Demo Mode is selected."""
    required_types = ["Fire Truck", "Ambulance", "Hospital"]
    matched_resources = find_available_resources(location, required_types)
    return {
        "incident_id": None,
        "incident_type": "Fire",
        "severity": "Critical",
        "risk_factors": [
            "Active fire involving an overturned fuel truck",
            "Potential risk to nearby vehicles",
            "Potential risk to people reported as possibly affected",
        ],
        "required_resource_types": required_types,
        "missing_information": [
            "Are any people currently trapped?",
            "Is fuel actively leaking beyond the fire?",
            "Are any lanes of the Ring Road completely blocked?",
        ],
        "is_possible_duplicate": False,
        "matched_incident_id": None,
        "duplicate_reason": None,
        "matched_resources": matched_resources,
        "response_plan": [
            "Flag the potential need for firefighting and medical support to human operators.",
            "Verify exact road blockage and trapped-person status with field authorities.",
            "Review nearby hospital capacity for potential casualties.",
        ],
        "public_safety_advice": [
            "Keep a safe distance away from the fire and overturned fuel truck.",
            "Follow all instructions issued by local emergency authorities.",
            "Do not approach the scene or attempt to fight the fire.",
        ],
        "requires_human_review": True,
        "is_demo_mode": True,
    }


st.set_page_config(
    page_title="NAJDA AI",
    page_icon="🚨",
    layout="wide",
)

if "analysis_result" not in st.session_state:
    st.session_state.analysis_result = None
if "demo_prefill" not in st.session_state:
    st.session_state.demo_prefill = ""

# Sidebar controls
with st.sidebar:
    st.header("System Controls")
    mode = st.radio(
        "Analysis Mode",
        ["Live AI Mode (Gemini)", "Demo Mode (Offline Sample)"],
        index=0,
    )
    use_demo_mode = mode == "Demo Mode (Offline Sample)"

    if use_demo_mode:
        st.warning(
            "DEMO MODE ACTIVE: Using fixed offline sample analysis "
            "(not live Gemini AI) and not saving to database."
        )

    if st.button("Load Fuel Truck Scenario", use_container_width=True):
        st.session_state.demo_prefill = DEMO_DESCRIPTION
        st.rerun()

    st.divider()
    st.caption(
        "MVP Notice: Resource records are sample data for simulation. "
        "AI outputs are advisory only and require human operator review."
    )

# Main Header
st.title("🚨 NAJDA AI")
st.caption("AI-Powered Emergency Response & Disaster Coordination System (MVP)")
st.divider()

# Dashboard Overview (Live SQLite Metrics)
st.header("Emergency Overview")
try:
    stats = get_dashboard_stats()
    recent_incidents = get_recent_incidents(limit=20)
except Exception as db_err:
    st.error(f"Could not load database records: {db_err}")
    stats = {"total_incidents": 0, "critical_incidents": 0, "available_resources": 0}
    recent_incidents = []

col1, col2, col3 = st.columns(3)
with col1:
    st.metric("Total Incidents", stats["total_incidents"])
with col2:
    st.metric("Critical Incidents", stats["critical_incidents"])
with col3:
    st.metric("Available Sample Resources", stats["available_resources"])

st.divider()

# New Incident Form
st.header("Submit New Incident")
st.write("Report an emergency for AI-powered analysis and response coordination.")

with st.form("incident_form"):
    description = st.text_area(
        "Incident Description",
        value=st.session_state.demo_prefill,
        placeholder="Describe what happened...",
        height=130,
    )
    location = st.selectbox("Incident Area", AREAS)
    people_unknown = st.checkbox("Number of people affected is unknown")
    people_count = st.number_input(
        "People Affected (ignored if unknown is checked)",
        min_value=0,
        max_value=10000,
        value=10 if st.session_state.demo_prefill else 0,
        step=1,
    )
    submitted = st.form_submit_button("🚨 Analyze Incident", use_container_width=True)

people_affected = None if people_unknown else int(people_count)

if submitted:
    st.session_state.analysis_result = None

    if not description.strip():
        st.warning("Please enter the incident description.")
    else:
        try:
            with st.spinner("Analyzing incident..."):
                if use_demo_mode:
                    result = build_offline_demo_result(description.strip(), location)
                else:
                    result = process_incident(
                        description.strip(),
                        location,
                        people_affected,
                    )
                    result["is_demo_mode"] = False

            st.session_state.analysis_result = result
            st.success("Incident analysis completed!")
            # Refresh stats & history after saving a real incident
            if not use_demo_mode:
                stats = get_dashboard_stats()
                recent_incidents = get_recent_incidents(limit=20)

        except ValueError as val_err:
            st.warning(f"Input validation error: {val_err}")
        except AIAnalysisError as ai_err:
            st.error(f"AI Service error: {ai_err}")
            st.info(
                "If internet or Gemini API is unavailable, you can switch to "
                "'Demo Mode (Offline Sample)' from the sidebar."
            )
        except Exception as err:
            st.error(f"Unexpected system error: {err}")

# Display Analysis Result
if st.session_state.analysis_result:
    result = st.session_state.analysis_result

    st.divider()
    st.header("AI Analysis Result")

    if result.get("is_demo_mode"):
        st.warning(
            "DEMO MODE OUTPUT: The analysis below is a fixed offline sample, "
            "not a live Gemini API response."
        )
    else:
        st.caption(
            f"Saved as Incident #{result.get('incident_id')} | "
            "Human operator review required."
        )

    c1, c2 = st.columns(2)
    with c1:
        st.metric("Incident Type", result["incident_type"])
    with c2:
        st.metric("Estimated Severity", result["severity"])

    # Duplicate Detection
    st.subheader("Duplicate Detection")
    if result.get("is_possible_duplicate"):
        matched_id = result.get("matched_incident_id")
        reason = result.get("duplicate_reason") or "Similar recent incident found"
        st.warning(
            f"Possible Duplicate Detected — Matches Incident #{matched_id} ({reason})"
        )
        matched_record = next(
            (inc for inc in recent_incidents if inc["id"] == matched_id),
            None,
        )
        if matched_record:
            with st.expander(f"View Matched Incident #{matched_id} Details"):
                st.write(f"**Location:** {matched_record['location']}")
                st.write(f"**Severity:** {matched_record['severity']}")
                st.write(f"**Description:** {matched_record['description']}")
                st.write(f"**Recorded At (UTC):** {matched_record['created_at']}")
    else:
        st.info("No possible duplicate found in recent incidents.")

    # Risk Factors & Missing Information
    col_risk, col_missing = st.columns(2)
    with col_risk:
        st.subheader("Risk Factors")
        if result["risk_factors"]:
            for risk in result["risk_factors"]:
                st.warning(risk)
        else:
            st.info("No specific risk factors listed.")

    with col_missing:
        st.subheader("Missing Information")
        if result["missing_information"]:
            for item in result["missing_information"]:
                st.write(f"- {item}")
        else:
            st.info("No missing information flagged.")

    # Resource Matching
    st.subheader("Available Sample Resources")
    req_types = result.get("required_resource_types", [])
    st.caption(f"Required resource types: {', '.join(req_types) if req_types else 'None'}")

    matched_resources = result.get("matched_resources", [])
    if matched_resources:
        st.table(matched_resources)
    else:
        st.info("No available sample resources found in this area for the required types.")

    # Response Plan & Public Safety Advice
    col_plan, col_advice = st.columns(2)
    with col_plan:
        st.subheader("Suggested Response Plan")
        if result["response_plan"]:
            for idx, step in enumerate(result["response_plan"], start=1):
                st.write(f"{idx}. {step}")
        else:
            st.info("No response steps provided.")

    with col_advice:
        st.subheader("Public Safety Advice")
        advice = result["public_safety_advice"]
        if advice:
            for item in advice:
                st.info(item)
        else:
            st.info("No public safety advice provided.")

# Incident History
st.divider()
st.header("Incident History")
if recent_incidents:
    history_rows = [
        {
            "ID": inc["id"],
            "Type": inc["incident_type"],
            "Severity": inc["severity"],
            "Area": inc["location"],
            "People": inc["people_affected"] if inc["people_affected"] is not None else "Unknown",
            "Duplicate": "Yes" if inc["is_possible_duplicate"] else "No",
            "Description": inc["description"],
        }
        for inc in recent_incidents
    ]
    st.dataframe(history_rows, use_container_width=True, hide_index=True)
else:
    st.info("No incidents recorded yet. Submit an incident above to get started.")
