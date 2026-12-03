# NAJDA AI — Project Scope (MVP)

## Goal
Help human operators turn unstructured emergency reports into structured, reviewable information, so they can plan a response faster. NAJDA AI supports decisions; it never makes them.

## In Scope (implemented in this MVP)
- Incident report intake (description, area, number of people affected or unknown)
- AI analysis with Gemini returning strict, schema-validated JSON: incident type, estimated severity, grounded risk factors, required resource types, missing information, response plan, and public-safety advice
- Missing-information detection to guide operator follow-up
- Possible-duplicate detection against recent stored incidents (same incident type and same area)
- Sample resource matching (Ambulance, Fire Truck, Hospital) from a local SQLite database
- Streamlit dashboard with live metrics and incident history
- Offline **Demo Mode** as a fallback when the internet or the Gemini API is unavailable
- Input validation, error handling, and automated tests (mocked AI, temporary database)

## Out of Scope (not in this MVP)
- Connection to real emergency dispatch systems, GPS, or live resource data
- Automatic dispatch or any autonomous decision
- Route planning and live traffic
- Sending alerts to the public (draft alerts are planned, with authority approval)
- User accounts, roles, and audit logging
- Languages other than English (tested path)

## Assumptions
- Resource data is simulated sample data for three areas: El Warraq, Dokki, Giza.
- Every AI output requires human operator review (`requires_human_review` is always `True`).
- The AI may be incomplete or wrong; it is instructed not to invent facts and to list unknowns as missing information.

## Test Scenario
An overturned, burning fuel truck on El Warraq Ring Road with about ten people possibly affected. Submitting the same scenario again demonstrates duplicate detection.

## Success Criteria (MVP)
- A report produces a complete, schema-valid analysis in a few seconds.
- Missing information and possible duplicates are clearly flagged.
- Matching resources in the reported area are listed.
- The app remains usable offline through Demo Mode.
- Automated tests pass without using Gemini quota or touching the real database.

## Future Work
A dedicated Response Coordination agent that reasons over matched resources, draft alerts for authority review, route suggestions, smarter duplicate detection (time window, proximity, text similarity), real resource and hospital-capacity data, and Arabic-language support.
