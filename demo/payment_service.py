import os
from datetime import datetime, timezone

import httpx
from fastapi import FastAPI, HTTPException
from pydantic import BaseModel

app = FastAPI(title="SentinelAI Demo Payment Service", version="0.1.0")
SENTINEL_API_URL = os.getenv("SENTINEL_API_URL", "http://localhost:8000/api/v1/events")
FAILURE_MODE = os.getenv("FAILURE_MODE", "false").lower() == "true"
REQUEST_COUNT = 0


class FailureConfig(BaseModel):
    enabled: bool


class PaymentRequest(BaseModel):
    order_id: str
    amount: float


def emit_event(severity: str, message: str, attributes: dict) -> None:
    payload = {
        "source": "payment-service",
        "service_name": "payment-service",
        "event_type": "application.error" if severity in ("error", "critical") else "application.info",
        "severity": severity,
        "message": message,
        "occurred_at": datetime.now(timezone.utc).isoformat(),
        "attributes": attributes,
    }
    try:
        with httpx.Client(timeout=2) as client:
            client.post(SENTINEL_API_URL, json=payload).raise_for_status()
    except httpx.HTTPError:
        pass


@app.get("/health")
def health() -> dict:
    return {"status": "degraded" if FAILURE_MODE else "ok", "service": "payment-service"}


@app.post("/admin/failure")
def configure_failure(config: FailureConfig) -> dict:
    global FAILURE_MODE
    FAILURE_MODE = config.enabled
    return {"failure_mode": FAILURE_MODE}


@app.post("/pay")
def pay(payment: PaymentRequest) -> dict:
    global REQUEST_COUNT
    REQUEST_COUNT += 1
    if FAILURE_MODE:
        metrics = {
            "error_rate": 35.0, "latency_ms": 8500, "db_connections": 100,
            "db_connection_limit": 100, "failed_payments": REQUEST_COUNT,
        }
        emit_event(
            "critical" if REQUEST_COUNT % 3 == 0 else "error",
            "Payment database connection timeout: connection pool exhausted",
            metrics,
        )
        raise HTTPException(status_code=503, detail="Payment service dependency unavailable")
    emit_event("info", "Payment request processed successfully", {"amount": payment.amount})
    return {"status": "accepted", "order_id": payment.order_id, "amount": payment.amount}
