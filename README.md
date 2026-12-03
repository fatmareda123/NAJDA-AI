# NAJDA AI — AI-Powered Emergency Response & Disaster Coordination System (MVP)

## 1. Project Overview
NAJDA AI is an MVP emergency coordination assistant built to help human operators triage incoming incident reports, extract structured risk assessments using Gemini, flag possible duplicate reports, and match sample local resources.

> **Important Disclaimer:** This MVP uses simulated local resource data (`SQLite`). It does not connect to real emergency dispatch systems, and AI outputs are advisory only—every decision requires human operator review.

## 2. Features
- **Structured AI Incident Analysis:** Classifies incident type, estimates severity, extracts grounded risk factors, and flags missing information via Gemini structured JSON output.
- **Duplicate Detection:** Checks recent incidents in SQLite for matching incident type and area.
- **Sample Resource Matching:** Queries available sample resources (`Ambulance`, `Fire Truck`, `Hospital`) in the reported area.
- **Interactive Dashboard:** Streamlit UI with live SQLite metrics, incident history, and an explicit offline Demo Mode fallback.

## 3. Architecture
`User -> Streamlit Frontend (app.py) -> Backend Orchestrator (incident_service.py) -> Gemini AI Service (ai_service.py) + SQLite Database (database.py)`

## 4. Technologies
- Python, Streamlit, SQLite
- Google Gen AI SDK (`google-genai`), Pydantic, python-dotenv

## 5. Installation
```bash
git clone <your-repo-url>
cd NAJDA-AI
python -m venv venv
# Windows PowerShell:
.\venv\Scripts\Activate.ps1
pip install -r requirements.txt
