# SentinelAI

**Autonomous Production Incident Detection & Investigation Platform**

SentinelAI is an AIOps engineering project that ingests application telemetry, detects incidents, correlates related events, and uses a LangGraph workflow to investigate likely root causes and recommend safe remediation.

> The initial version uses a local demo environment. Connections to real production systems require authorized access and explicit configuration. Remediation remains human-approved.

## Implemented

- FastAPI backend with PostgreSQL persistence and Alembic migrations.
- Structured event ingestion and event listing endpoints.
- Incident creation and listing endpoints.
- Rule-based incident detection: at least five error/critical events for one service in a rolling five-minute window.
- Active incident deduplication by service.
- Local simulated payment service with configurable failure mode.
- LangGraph workflow with triage, log investigation, metrics analysis, root-cause hypothesis, and resolution recommendation nodes.
- Investigation results persisted on the incident record.

## Local setup

Requirements: Python 3.11+, Docker Desktop / Docker Engine.

```powershell
Copy-Item .env.example .env
docker compose up -d postgres redis
python -m venv .venv
.venv\Scripts\Activate.ps1
pip install -e ".[dev]"
alembic upgrade head
uvicorn sentinelai.main:app --app-dir backend --reload
```

Open http://localhost:8000/docs for the API.

## Run the end-to-end demo

In another terminal:

```powershell
pip install -r demo/requirements.txt
uvicorn payment_service:app --app-dir demo --reload --port 8001
```

Enable simulated payment failures:

```powershell
Invoke-RestMethod -Method Post -Uri http://localhost:8001/admin/failure -ContentType "application/json" -Body '{"enabled":true}'
```

Send at least five payment requests within five minutes:

```powershell
1..6 | ForEach-Object {
  try {
    Invoke-RestMethod -Method Post -Uri http://localhost:8001/pay -ContentType "application/json" -Body "{\"order_id\":\"demo-$_\",\"amount\":1499}"
  } catch {}
}
```

Run detection:

```powershell
Invoke-RestMethod -Method Post -Uri http://localhost:8000/api/v1/detection/run
```

List incidents at http://localhost:8000/api/v1/incidents. Copy an incident ID and invoke its investigation route:

```powershell
Invoke-RestMethod -Method Post -Uri http://localhost:8000/api/v1/incidents/INCIDENT_UUID/investigate
```

Replace `INCIDENT_UUID` with the actual incident ID.

## Tests

```powershell
pytest
```

The tests are committed but must be run in your local environment to confirm the complete setup.

## Current limitations / next milestones

- The investigation nodes currently use deterministic analysis; connect an LLM provider for natural-language reasoning in a later iteration.
- The RAG knowledge base and pgvector retrieval are not implemented yet.
- Metrics are carried as event attributes in the demo; a dedicated metrics pipeline is future work.
- The frontend dashboard, approval UI, and recovery verification are not implemented yet.
- The demo payment service is a simulator, not a real payment processor.

## Safety principles

- Read-only monitoring by default.
- No production credentials committed to source control.
- Secrets supplied through environment variables.
- AI findings must distinguish facts from hypotheses and cite evidence.
- Human approval required before executing remediation.
