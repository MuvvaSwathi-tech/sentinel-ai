"""Ingest the sample payment-service runbook into pgvector."""
from sentinelai.core.database import SessionLocal
from sentinelai.services.knowledge import ingest_knowledge

RUNBOOK = """
Payment Service: Database Connection Pool Exhaustion Runbook
Symptoms: payment timeouts, rising latency and errors, and db_connections reaching db_connection_limit.
Investigate service health, recent logs, database availability, slow queries, deployments, long transactions,
and connection leaks. Compare active connections with the configured pool limit.
Do not terminate sessions or change production pool limits automatically. Escalate to the database on-call
engineer. Consider rollback only after reviewing the change and obtaining approval. Increase pool capacity
only after checking database max_connections and resource headroom.
Recovery: verify connections fall below the pool limit, health endpoint is healthy, controlled non-production
payment succeeds, and error rate and latency return to baseline. All actions require authorized human review.
Never log payment credentials or sensitive customer payment data.
"""

if __name__ == "__main__":
    with SessionLocal() as db:
        rows = ingest_knowledge(db, source="runbooks/payment-db-pool-exhaustion.md",
                                title="Payment database connection pool exhaustion", content=RUNBOOK)
        print(f"Ingested {len(rows)} knowledge chunks.")
