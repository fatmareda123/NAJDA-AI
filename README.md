# NAJDA AI — AI-Powered Emergency Response & Disaster Coordination System (MVP)

> *Turning chaos into coordinated action.*

**Live Demo:** https://najda-ai-demo.streamlit.app/
*(The hosted demo runs in **Demo Mode (Offline Sample)**: a fixed sample analysis. Live Gemini analysis requires an API key and is shown in the demo video. See "Installation & Run" to run it locally with your own key.)*

**Demo Video:** https://youtu.be/YMLnzxGPsBk?si=t7mhLFQfTHE8u28p

## 1. Project Overview
NAJDA AI is an MVP emergency coordination assistant. It helps human operators triage incoming incident reports by extracting a structured risk assessment with Gemini, flagging possible duplicate reports, listing missing information, and matching sample local resources.

Instead of answering a single question like a chatbot, NAJDA AI runs a connected workflow: **analyze the report → check what is missing → compare with recent reports → match available resources → suggest a response plan and public-safety advice → hand everything to a human operator for review.**

> **Important Disclaimer:** This MVP uses simulated local resource data (SQLite). It does not connect to real emergency dispatch systems. AI outputs are advisory only — every decision requires human operator review.

## 2. How It Works (Two-Stage Workflow)

| Stage | What it does | Where |
|---|---|---|
| **1. Incident Intelligence** | Classifies incident type, estimates severity, extracts grounded risk factors, lists missing information, and checks recent reports for possible duplicates. | `ai_service.py`, `incident_service.py` |
| **2. Response Coordination** | Matches available sample resources in the reported area, and presents a non-binding response plan and public-safety advice for operator review. | `incident_service.py`, `database.py`, `app.py` |

The final decision always stays with the competent authorities (`requires_human_review` is always `True`).

## 3. Features
- **Structured AI Incident Analysis** — Gemini returns strict, schema-validated JSON (Pydantic) with type, severity, risk factors, required resources, missing information, response plan and safety advice.
- **Grounded outputs** — the AI is instructed not to invent injuries, people counts or events; unknowns are listed as *Missing Information*.
- **Duplicate Detection** — compares the new report with recent incidents (same incident type and same area) and shows the matched earlier report.
- **Sample Resource Matching** — queries available sample resources (`Ambulance`, `Fire Truck`, `Hospital`) in the reported area.
- **Interactive Dashboard** — Streamlit UI with live SQLite metrics and incident history.
- **Demo Mode (Offline Sample)** — a clearly labeled fixed sample result for when the internet or Gemini API is unavailable. It is not saved to the database.
- **Input validation** — rejects empty text, negative or boolean people counts, and invalid areas.

## 4. Architecture
```
User → Streamlit Frontend (app.py)
     → Backend Orchestrator (incident_service.py)
         ├─ Gemini AI Service (ai_service.py)
         └─ SQLite Database (database.py)
```
See [`INTERFACES.md`](INTERFACES.md) for the exact function contracts between modules.

## 5. Project Structure
```
app.py                Streamlit dashboard
incident_service.py   Backend orchestration, validation, duplicate detection
ai_service.py         Gemini integration (structured output, retry, error handling)
database.py           SQLite layer (incidents, sample resources, dashboard stats)
INTERFACES.md         Module contracts
tests/                Automated tests (isolated, mocked AI, temporary database)
scripts/              Manual smoke test for the live Gemini call
data/                 Placeholder folder
.env.example          Environment variable template
requirements.txt      Python dependencies
```

## 6. Technologies
Python 3.10+, Streamlit, SQLite, Google Gen AI SDK (`google-genai`), Pydantic, python-dotenv.

## 7. Installation & Run

```bash
git clone https://github.com/fatmareda123/NAJDA-AI.git
cd NAJDA-AI
python -m venv venv

# Windows PowerShell:
.\venv\Scripts\Activate.ps1
# macOS / Linux:
# source venv/bin/activate

pip install -r requirements.txt
```

Create your environment file and add your own Gemini API key:

```bash
# Windows PowerShell:
copy .env.example .env
# macOS / Linux:
# cp .env.example .env
```

Edit `.env`:
```
GEMINI_API_KEY=your_api_key_here
GEMINI_MODEL=gemini-3.5-flash-lite
```
> Never commit `.env`. It is listed in `.gitignore`.

Start the app:
```bash
streamlit run app.py
```
The SQLite database (`najda.db`) and the sample resources are created automatically on first run.

## 8. Demo Walkthrough
1. In the sidebar, click **Load Fuel Truck Scenario**.
2. Choose **Live AI Mode (Gemini)** and click **Analyze Incident**.
3. Review the incident type, severity, risk factors, missing information, matched resources, response plan and safety advice.
4. Submit the same scenario again to see **Possible Duplicate Detected** with the details of the earlier report.
5. If the internet is unavailable, switch to **Demo Mode (Offline Sample)**.

## 9. Running the Tests
```bash
python -m unittest discover tests
```
Tests run in isolation: the AI service is mocked and a temporary database is used, so `najda.db` is not touched and no Gemini quota is consumed.

To manually check the live Gemini connection (uses your API key):
```bash
python scripts/smoke_test_ai.py
```

## 10. Known Limitations (MVP)
- Resources are **simulated sample data**; no real dispatch or GPS integration.
- Duplicate detection currently compares incident type and area only (no time window or text similarity).
- Both stages currently rely on one structured Gemini call plus local logic; they are not yet independent agents.
- Areas are limited to a fixed list (El Warraq, Dokki, Giza).
- English-language reports are the tested path.
- No authentication or multi-operator support.

## 11. Roadmap
See "Future Work" in the project submission: a dedicated Response Coordination agent, draft alerts for authority review, route suggestions, smarter duplicate detection, and real resource data.

## 12. Team
NAJDA AI — built for the competition by the NAJDA AI team.
