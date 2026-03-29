# OpenEnv Email Triage Environment

A real-world OpenEnv-style environment where an agent triages customer support emails through `reset()`, `step()`, and `state()` APIs.

## Why this is useful

Email triage is a genuine operational workflow used by support, billing, logistics, and security teams. This environment lets you train or evaluate agents on:
- understanding customer intent
- setting urgency
- routing to the right queue
- writing an appropriate response
- balancing correctness with limited steps

## Problem modeled

The agent receives one support email at a time and must complete a five-part workflow:
1. classify the issue
2. assign priority
3. route to the correct queue
4. draft a reply with the right tone
5. finalize triage

## API

### `POST /reset`
Starts a new episode. Optional body:

```json
{"task_id": "easy_refund"}
```

### `POST /step`
Accepts a `TriageAction` payload.

### `GET /state`
Returns the current `TriageState`.

### `GET /health`
Health endpoint for Docker / Hugging Face.

## Action space

```json
{
  "action_type": "analyze_email | set_priority | assign_queue | draft_reply | finalize_triage",
  "category": "optional string",
  "priority": "low | medium | high | urgent",
  "queue": "shipping | billing | technical | security | general",
  "flags": ["optional list of risk tags"],
  "tone": "empathetic | professional | firm",
  "reply": "optional reply text",
  "notes": "optional internal notes"
}
```

## Observation space

Each observation returns:
- current case details
- completion checklist
- progress score
- grader breakdown
- allowed actions
- done flag

## State space

The state stores:
- episode id and task id
- current category / priority / queue
- selected flags
- drafted reply and tone
- step count and accumulated reward
- workflow checklist

## Tasks

### 1) Easy — `easy_refund`
Delayed package and refund request.

Success criteria:
- category `refund_request`
- priority `high`
- queue `shipping`
- tone `empathetic`
- flags include `delay`
- reply includes refund + apology + timeline language

### 2) Medium — `medium_security`
Possible account takeover with suspicious transactions.

Success criteria:
- category `account_takeover`
- priority `urgent`
- queue `security`
- tone `firm`
- flags include `fraud_risk`, `security_breach`
- reply mentions securing and verifying the account

### 3) Hard — `hard_vip_incident`
Enterprise VIP customer during outage and duplicate billing event.

Success criteria:
- category `billing_outage_escalation`
- priority `urgent`
- queue `billing`
- tone `professional`
- flags include `vip`, `outage`, `duplicate_charge`
- reply mentions escalation, incident handling, and reversing the charge

## Reward design

Partial progress is rewarded during the trajectory:
- analyze email: positive reward for classification and useful flags
- set priority: positive reward if completed
- assign queue: positive reward if completed
- draft reply: positive reward for producing a reply
- finalize triage: adds deterministic grader score in `[0.0, 1.0]`
- excessive steps and idle behavior: penalized

This creates dense signals instead of only a sparse terminal reward.

## Grader design

The final score is deterministic and normalized to `[0.0, 1.0]`.

Weights:
- category: 0.25
- priority: 0.20
- queue: 0.20
- flags: 0.15
- tone: 0.05
- reply quality: 0.15

## Local setup

```bash
python -m venv .venv
source .venv/bin/activate   # Windows: .venv\Scripts\activate
pip install -r requirements.txt
uvicorn server.app:app --host 0.0.0.0 --port 8000 --reload
```

Open docs at `http://localhost:8000/docs`

## Docker

```bash
docker build -t openenv-email-triage .
docker run -p 8000:8000 openenv-email-triage
```

## Baseline inference

The baseline uses the OpenAI Python client and reads these variables:
- `API_BASE_URL` for the environment server
- `MODEL_NAME` for the model
- `OPENAI_API_KEY` for the model provider
- `OPENAI_BASE_URL` optional custom OpenAI-compatible endpoint

Run:

```bash
export API_BASE_URL=http://localhost:8000
export MODEL_NAME=gpt-4.1-mini
export OPENAI_API_KEY=your_key
python inference.py
```

Expected output format:

```json
{
  "easy_refund": 0.85,
  "medium_security": 0.9,
  "hard_vip_incident": 0.75,
  "average": 0.8333
}
```

## Suggested Hugging Face Space settings

- Space SDK: Docker
- Add tag: `openenv`
- Port: `8000`
- Secrets: `OPENAI_API_KEY`, `OPENAI_BASE_URL` if needed

## Files to submit

- `openenv.yaml`
- `Dockerfile`
- `inference.py`
- all environment source code
- README

## Notes

This project is designed to be easy to extend with more queues, richer reply grading, or a human-in-the-loop review stage.
# openenv-email-triage
