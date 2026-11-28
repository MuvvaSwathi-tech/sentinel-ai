# SentinelAI

**Autonomous Production Incident Detection & Investigation Platform**

SentinelAI is an AIOps engineering project that ingests application telemetry, detects incidents, correlates related events, and uses AI agents to investigate likely root causes and recommend safe remediation.

> The initial version uses a local demo environment. Connections to real production systems require authorized access and explicit configuration. Remediation will remain human-approved.

## Project goals

- Ingest structured application events and health signals.
- Detect incidents using configurable rules and thresholds.
- Group related events into an incident timeline.
- Investigate incidents with specialized AI agents and evidence-backed findings.
- Retrieve relevant historical incidents and runbooks.
- Require human approval before remediation actions.
- Provide an operational dashboard and auditable activity history.

## Planned milestones

1. **Foundation:** repository structure, local development services, API skeleton.
2. **Incident engine:** event ingestion, detection rules, deduplication, severity, lifecycle.
3. **Demo environment:** sample services and reproducible failure scenarios.
4. **Agentic investigation:** LangGraph workflow, log analysis, root-cause hypotheses, verification.
5. **Knowledge retrieval:** runbooks and incident history search.
6. **Dashboard:** live incident list, timeline, agent activity, evidence, approvals.
7. **Hardening:** tests, observability, security, documentation, deployment.

## Repository layout

- `backend/` — API, domain logic, persistence, integrations, and agent workflows.
- `frontend/` — web dashboard.
- `demo/` — sample services and failure scenarios for local demonstrations.
- `infra/` — local infrastructure and deployment assets.
- `docs/` — architecture, API, and development documentation.
- `tests/` — automated tests.

## Local development

The initial scaffold is being established. Setup instructions will be added as the API and frontend foundations are implemented.

## Safety principles

- Read-only monitoring by default.
- No production credentials committed to source control.
- Secrets supplied through environment variables.
- AI findings must cite supporting evidence and distinguish facts from hypotheses.
- Human approval required before executing remediation.

## License

TBD.
