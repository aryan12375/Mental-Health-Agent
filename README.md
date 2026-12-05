# Companion AI: Safety-First Mental Health Support

Companion is a full-stack AI conversational agent built with a safety-first architecture. Unlike a
plain LLM wrapper, it runs a custom **Gatekeeper** that scores every message for distress *before*
the LLM sees it. High-risk messages trigger hard-coded safety interventions instead of a generated reply.

> **Disclaimer:** This is a portfolio project. It is not a medical device and not a substitute for
> professional clinical care. In India, call Tele-MANAS on **14416** or **1-800-891-4416**.

## Why I built this

Mental health matters to me and I wanted to build something that does some good. The one rule I kept
throughout: the safety check runs before the LLM is allowed to reply.

## Core safety features

- **Real-time risk scoring:** every message gets a risk score from 0.0 to 1.0 before the LLM sees it.
- **Passive digital phenotyping:** typing cadence (WPM) and backspace ratio flag hesitation or distress before the message is sent.
- **Hard crisis overrides:** at crisis level, the LLM is bypassed and a localised crisis panel (NIMHANS / Tele-MANAS) is shown.
- **Semantic drift tracking:** a 7-day rolling window spots declining wellbeing trends.
- **Emergency contact integration:** an optional Twilio SMS "nudge" alerts a trusted contact during severe distress.

## Architecture

```mermaid
flowchart LR
    U[User types a message] --> P[Typing signals<br/>WPM · backspace ratio]
    U --> G[Gatekeeper<br/>risk score 0.0–1.0]
    P --> G
    G -- low risk --> L[LLM via Groq]
    G -- high risk --> C[Crisis panel<br/>NIMHANS / Tele-MANAS]
    C --> S[Optional SMS nudge<br/>to trusted contact]
    G --> D[(SQLite<br/>7-day risk trend)]
    L --> R[Response in UI]
```

### Gatekeeper bands

| Score   | Label          | What the UI does                              |
|---------|----------------|-----------------------------------------------|
| < 0.65  | `safe`         | Normal LLM reply                              |
| ≥ 0.65  | `moderate`     | Micro-validation and a 1–5 wellbeing check-in |
| ≥ 0.75  | `high_anxiety` | Guided CBT grounding exercise                 |
| ≥ 0.85  | `crisis`       | LLM bypassed, crisis panel shown              |

`GATEKEEPER_MODE` selects the scorer:

- **`keyword`** (fast, the default for development): weighted low-mood, anxiety and crisis phrase lists, with phone-keyboard apostrophes (`can’t`) normalised.
- **`distilbert`**: a transformer classifier that falls back to `keyword` if it fails.

### API endpoints (`main.py`)

| Method | Path | Purpose |
| --- | --- | --- |
| POST | `/gatekeeper` | Risk score and label for a message |
| POST | `/chat` | LLM response (only reached when the gatekeeper allows it) |
| POST | `/session/score` | Log the daily risk score |
| GET | `/session/trend` | 7-day trend data |
| GET | `/session/late-night` | Late-night usage count |
| POST | `/contact/save` | Save a safety contact |
| POST | `/contact/ping` | Trigger an SMS to the safety contact |
| GET | `/location` | Resolve IP to state-level crisis resources |
| GET | `/health` | Health check |

## Tech stack

- **Frontend:** React and Vite, with a glassmorphism UI (`companion-app/`)
- **Backend:** Python and FastAPI, with SQLite through SQLAlchemy for anonymous storage
- **LLM:** Groq API. The default `openai/gpt-oss-120b` can be overridden with `GROQ_MODEL`. Without a key, the backend uses local fallback replies.
- **Notebook:** `Mental_Health_AI.ipynb`, the Colab prototype

## Project structure

```
├── main.py               FastAPI app and routes
├── gatekeeper.py         Risk scoring (keyword / DistilBERT)
├── llm.py                Groq client and fallback responses
├── database.py           SQLAlchemy models and session storage
├── sms.py                Twilio safety-contact nudge
├── location.py           IP → state-level crisis resources
├── tests/                pytest suite for the Gatekeeper
├── companion-app/        React and Vite frontend
└── archive/              Earlier single-file frontend prototype (not used)
```

## Getting started

### Backend

```bash
python -m venv venv
venv\Scripts\activate            # macOS/Linux: source venv/bin/activate
pip install -r requirements.txt
copy .env.example .env           # macOS/Linux: cp .env.example .env
python -m uvicorn main:app --reload --port 8000
```

Set `GROQ_API_KEY` in `.env` for live replies. The `TWILIO_*` values are only needed for the SMS nudge.

### Frontend

```bash
cd companion-app
npm ci
npm run dev
```

The app runs at `http://localhost:5173` and talks to the backend on port 8000.

## Tests

```bash
pip install -r requirements-dev.txt
python -m pytest tests -v
```

The suite checks each risk band, anxiety phrasing (including curly apostrophes), crisis detection, and
that everyday messages stay `safe`.
