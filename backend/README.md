# Backend development

## Requirements

- Python 3.11+
- Docker Desktop / Docker Engine with Compose

## Start local infrastructure

From the repository root:

```bash
cp .env.example .env
docker compose up -d postgres redis
```

Change the sample database password in `.env` for your local environment. Do not commit real credentials.

## Install the API

```bash
python -m venv .venv
# Windows PowerShell: .venv\Scripts\Activate.ps1
# macOS/Linux: source .venv/bin/activate
pip install -e ".[dev]"
```

## Create the initial database tables

The current scaffold defines SQLAlchemy models and a database session factory. Schema migrations and a repeatable database initialization command are the next backend task. Do not use `Base.metadata.create_all` as a production migration strategy.

## Run the API

```bash
uvicorn sentinelai.main:app --app-dir backend --reload
```

- Health: http://localhost:8000/health
- OpenAPI docs: http://localhost:8000/docs
- Event ingestion: `POST /api/v1/events`
- Recent events: `GET /api/v1/events?limit=50`

The event endpoints require PostgreSQL to be running and the database schema to have been initialized.

## Run tests

```bash
pytest
```
