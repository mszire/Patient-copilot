# Patient Intake & Triage Copilot

Production-minded take-home implementation of a patient intake and triage copilot. The system uses LangGraph for orchestration, deterministic rule engines for all safety-critical decisions, Gemini only for bounded assistive tasks, and FastAPI plus SQLite for a runnable API surface.

## Highlights

- Deterministic emergency detection and disposition logic
- Multi-turn gap analysis and follow-up questioning
- YAML-backed protocol engine with cited rules
- Safety override layer that escalates on uncertainty
- Structured JSON logging and LangSmith-friendly architecture
- Synthetic evaluation harness with 100 labeled cases
- FastAPI, SQLAlchemy, Docker, and pytest coverage

## Stack

- Python 3.12
- FastAPI
- Pydantic v2
- SQLAlchemy
- SQLite
- LangGraph
- LangChain
- Google Gemini

## Quick Start

1. Create a virtual environment and install dependencies.

```bash
python3.12 -m venv .venv
source .venv/bin/activate
pip install -e ".[dev]"
```

If you prefer requirements files instead of editable installs:

```bash
pip install -r requirements-dev.txt
```

2. A safe starter `.env` is already included for convenience. If you want a fresh copy, run:

```bash
cp .env.example .env
```

3. Add a Google AI Studio API key to `.env` if you want live Gemini calls. The app still runs with deterministic fallbacks when no key is present.

4. Start the API.

```bash
uvicorn app.main:app --reload
```

5. Open `http://localhost:8000/docs`.

## Docker

```bash
docker compose up --build
```

This starts:

- FastAPI at `http://localhost:8000`
- Streamlit UI at `http://localhost:8501`

## Streamlit UI

Run the backend:

```bash
uvicorn app.main:app --reload
```

In a second terminal, run:

```bash
STREAMLIT_API_BASE_URL=http://localhost:8000 streamlit run streamlit_app.py
```

The UI provides a simple chat-style workflow that talks to the existing conversation API and shows the current disposition, protocol, and cited rules in the sidebar.

## API

### Start a conversation

```bash
curl -X POST http://localhost:8000/conversation/start \
  -H "Content-Type: application/json" \
  -d '{"initial_message":"I have a sore throat and a fever."}'
```

### Continue a conversation

```bash
curl -X POST http://localhost:8000/conversation/<conversation_id>/message \
  -H "Content-Type: application/json" \
  -d '{"message":"It has been 3 days and swallowing is okay."}'
```

### Health

```bash
curl http://localhost:8000/health
```

## Example Behavior

Emergency example:

- User: `I have chest pain and shortness of breath.`
- Result: immediate `EMERGENCY`
- Citation: `ER-001`
- Follow-up questions skipped

Multi-turn example:

- User: `I have a sore throat.`
- Assistant: asks only for missing protocol fields
- User: `2 days, no fever, no trouble swallowing, mild.`
- Result: `SELF_CARE`
- Citation: `ST-001`

## Evaluations

The repository includes 100 labeled synthetic cases across:

- 20 emergency
- 20 urgent care
- 20 primary care
- 20 telehealth
- 20 self care

Run:

```bash
python run_evals.py
```

Metrics:

- `emergency_recall`
- `emergency_precision`
- `under_triage_rate`
- `over_triage_rate`
- `average_turns`
- `protocol_accuracy`

## Testing

```bash
pytest
```

## Submission Notes

- `.env.example` is sanitized and contains no real credentials.
- `.env` is included with safe blank keys so the project boots locally without extra setup.
- The app remains runnable without Gemini credentials because deterministic fallbacks are built in.
- Local artifacts such as `.venv/`, `triage.db`, and caches are ignored for cleaner submission hygiene.

## Safety Boundaries

- No diagnosis output
- No medication or dosage output
- Deterministic emergency and disposition decisions
- Safety validator escalates on uncertainty
- Emergency findings short-circuit further questioning

## Repository Layout

```text
app/
  agents/
  api/
  db/
  graph/
  models/
  nodes/
  repositories/
  services/
data/protocols/
evals/
tests/
```
# Patient-copilot
