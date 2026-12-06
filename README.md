# SentinelAI

**Autonomous Production Incident Detection & Investigation Platform**

SentinelAI is a local AIOps engineering platform that ingests service telemetry, detects incident patterns, investigates likely causes, retrieves relevant runbooks, and guides an operator through an approval-gated remediation simulation.

> This repository is a development/demo environment. It does not connect to production by default and never executes production remediation.

## Architecture

```text
Payment demo service -> FastAPI event ingestion -> PostgreSQL event store
                                     |
                                     v
                              Rule-based detection
                                     |
                                     v
                              Incident lifecycle
                                     |
                                     v
                           LangGraph investigation
                        /          |           \
                     Logs        Metrics       Triage
                                     |
                                     v
                           Root-cause hypothesis
                                     |
                              pgvector RAG
                                     |
                                     v
                          Human approval required
                                     |
                                     v
                          Remediation simulation
                                     |
                                     v
                           Recovery verification
                                     |
                                     v
                          React command dashboard
```

## Features

- FastAPI backend and PostgreSQL persistence with Alembic migrations.
- Structured telemetry ingestion and incident APIs.
- Rule-based detection for five or more error/critical events per service in a rolling five-minute window.
- Active incident grouping by service.
- Local payment-service simulator with controllable failure injection.
- LangGraph workflow with triage, log signals, metric observations, root-cause hypothesis, and recommendations.
- Optional Azure OpenAI embeddings and PostgreSQL pgvector retrieval for runbooks.
- Human approval gate before remediation simulation.
- Incident, approval, remediation and verification state in the React dashboard.
- Safe local-only remediation simulation; no production system is changed.

## Technology

Python 3.11+, FastAPI, SQLAlchemy, Alembic, PostgreSQL 16 + pgvector, Redis, LangGraph, Azure OpenAI embeddings (optional), React, TypeScript, Vite, Docker Compose, pytest.

## Quick start (Windows PowerShell)

1. Copy the environment template and start data services:

```powershell
Copy-Item .env.example .env
docker compose up -d postgres redis
```

2. Create a virtual environment and install the backend:

```powershell
python -m venv .venv
.venv\Scripts\Activate.ps1
pip install -e ".[dev]"
alembic upgrade head
uvicorn sentinelai.main:app --app-dir backend --reload
```

3. Start the demo payment service in another terminal:

```powershell
pip install -r demo/requirements.txt
uvicorn payment_service:app --app-dir demo --reload --port 8001
```

4. Start the dashboard in another terminal:

```powershell
cd frontend
npm install
npm run dev
```

Open dashboard at http://localhost:5173, API docs at http://localhost:8000/docs, and health at http://localhost:8000/health.

## Docker Compose stack

After creating `.env`, you can start the complete local stack:

```powershell
docker compose up --build
```

Dashboard: http://localhost:5173 · API: http://localhost:8000 · Payment simulator: http://localhost:8001

## End-to-end demo

1. Enable simulated payment failure:

```powershell
Invoke-RestMethod -Method Post -Uri http://localhost:8001/admin/failure -ContentType "application/json" -Body '{"enabled":true}'
```

2. Send at least five failing payment requests within five minutes:

```powershell
1..6 | ForEach-Object {
  $body = @{order_id="demo-$_"; amount=1499} | ConvertTo-Json
  try { Invoke-RestMethod -Method Post -Uri http://localhost:8001/pay -ContentType "application/json" -Body $body } catch {}
}
```

3. In the dashboard, click **Run detection**. Select the payment-service incident and click **Investigate**.

4. Optional RAG setup: configure your Azure OpenAI embedding deployment in `.env` (deployment must support 1536-dimensional embeddings), then ingest the bundled runbook:

```powershell
python scripts/seed_knowledge.py
```

Without embedding credentials, incident investigation still works; semantic retrieval is skipped and its status is included in the investigation.

5. Review the evidence and hypothesis. Click **Approve**, then **Simulate fix**, then **Verify recovery**. The API refuses remediation simulation until approval is recorded.

6. Disable simulated failures:

```powershell
Invoke-RestMethod -Method Post -Uri http://localhost:8001/admin/failure -ContentType "application/json" -Body '{"enabled":false}'
```

## API routes

| Method | Route | Purpose |
|---|---|---|
| POST | `/api/v1/events` | Ingest telemetry |
| GET | `/api/v1/events` | List telemetry |
| POST | `/api/v1/detection/run` | Run detection |
| GET | `/api/v1/incidents` | List incidents |
| GET | `/api/v1/incidents/{id}` | Incident detail |
| POST | `/api/v1/incidents/{id}/investigate` | Run investigation and optional RAG |
| POST | `/api/v1/incidents/{id}/approve` | Record human approval |
| POST | `/api/v1/incidents/{id}/remediate` | Record safe remediation simulation |
| POST | `/api/v1/incidents/{id}/verify` | Mark demo verification complete |
| POST | `/api/v1/knowledge/ingest` | Chunk and embed a runbook |
| POST | `/api/v1/knowledge/search` | Semantic runbook search |

## Tests

```powershell
pytest
```

Tests are included but have not been executed in this hosted repository-editing session. Run them locally and resolve any environment-specific failures before presenting the project as verified.

## Engineering limitations

- Investigation nodes currently use deterministic Python analysis orchestrated by LangGraph; they are not autonomous LLM reasoning agents.
- Azure OpenAI embeddings are optional and require your own deployment credentials. The embedding deployment must support 1536 dimensions.
- Demo recovery verification checks the simulated workflow state. A real health-check probe and metrics-based recovery window are future extensions.
- Detection is intentionally simple and can be improved with baselines, deduplication windows, and richer correlation.
- Redis is provisioned for future queue/cache use; ingestion is currently synchronous.
- No real production integrations or automated production changes are enabled.

## Safety

- Local simulated services only by default.
- Human approval required before the remediation simulation endpoint.
- The simulation never calls external infrastructure or runs shell commands.
- Never commit API keys, private keys, database passwords, or customer data.
