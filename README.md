# SentinelAI

### Autonomous Production Incident Detection & Investigation Platform

SentinelAI is an AI-assisted incident management platform designed to detect service failures, investigate potential root causes, retrieve relevant runbooks, and guide engineers through safe, human-approved remediation.

The project simulates production incidents in a local e-commerce environment, making it possible to demonstrate an end-to-end AIOps workflow without connecting to real production infrastructure.

## Architecture

```text
     Simulated Microservices
               |
               v
       Telemetry Ingestion
               |
               v
       PostgreSQL Event Store
               |
               v
       Incident Detection
               |
               v
    LangGraph Investigation
       /      |       \
    Logs    Metrics   Triage
               |
               v
     Root-Cause Hypothesis
               |
               v
       RAG / Runbook Search
        (PostgreSQL + pgvector)
               |
               v
       Human Approval Gate
               |
               v
    Remediation Simulation
               |
               v
      Recovery Verification
               |
               v
       React Dashboard
```

## Core Capabilities

- **Incident detection:** identifies abnormal error patterns from service telemetry.
- **AI-assisted investigation:** analyzes logs and metrics to generate evidence-backed root-cause hypotheses.
- **Knowledge retrieval:** searches historical knowledge and operational runbooks using vector embeddings.
- **Human-in-the-loop workflow:** requires operator approval before a remediation simulation.
- **Recovery verification:** records the outcome of the simulated recovery workflow.
- **Monitoring dashboard:** provides an overview of incidents, investigation findings, and resolution progress.

## Technology Stack

| Area | Technologies |
|---|---|
| Backend | Python, FastAPI, SQLAlchemy |
| Agent orchestration | LangGraph |
| AI / RAG | Azure OpenAI Embeddings, pgvector |
| Database | PostgreSQL |
| Frontend | React, TypeScript, Vite |
| Infrastructure | Docker, Docker Compose, Redis |

## Dashboard

The React dashboard provides an incident command view with incident status, severity, investigation evidence, approval state, remediation progress, and recovery verification.

<!-- Add a real dashboard screenshot at docs/images/dashboard.png when available. -->

## Project Scope

SentinelAI is currently a local simulation and portfolio engineering project. Investigation workflows are orchestrated with LangGraph, and remediation is simulated only. It does not execute changes against production systems.
