# CVP Call Survey Application

This repo contains:

- **CVP VoiceXML survey app**: `vxml/SurveyApp.vxml`
- **SQL logger service** (stores ANI + answers): `logger/app.py` (SQLite by default)

## 1) Deploy the logger service (SQL storage)

### Option A: Run with Python

```bash
python -m venv .venv
source .venv/bin/activate
pip install -r logger/requirements.txt
python logger/app.py
```

It will listen on port **5000** and create `logger/survey.db` (SQLite).

Health check: `http://<host>:5000/health`  
Recent rows: `http://<host>:5000/api/survey/recent`

### Option B: Run with Docker

```bash
docker build -t cvp-survey-logger ./logger
docker run --rm -p 5000:5000 cvp-survey-logger
```

## 2) Deploy the CVP VoiceXML app

1. Copy `vxml/SurveyApp.vxml` onto your **CVP VXML Server** (or any web server reachable by CVP).
2. Update the logger URL inside the VXML:
   - Search for `LOGGING_ENDPOINT` in `vxml/SurveyApp.vxml`
   - Set it to `http://<logger-host>:5000/api/survey`
3. Point your CVP Call Studio / CVP app configuration to the entry document:
   - `SurveyApp.vxml`

## Database schema

The logger creates a table named `survey_responses`:

- `created_at_utc` (timestamp string)
- `ani` (caller ANI / caller-id, best-effort)
- `q1` (1–5)
- `q2` (0–10)
- `q3` (1–4 reason bucket)

Schema file: `logger/schema.sql`