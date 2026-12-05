import argparse
import time
from datetime import datetime, timezone

import httpx


API_URL = "http://localhost:8000/api/v1/events"


def send_event(client: httpx.Client, service: str, index: int) -> None:
    payload = {
        "source": "sentinelai-demo",
        "service_name": service,
        "event_type": "application.error",
        "severity": "critical" if index % 3 == 0 else "error",
        "message": (
            "Payment database connection timeout: connection pool exhausted"
            if service == "payment-service"
            else "Request failed with HTTP 500"
        ),
        "occurred_at": datetime.now(timezone.utc).isoformat(),
        "attributes": {
            "error_rate": 35.0,
            "latency_ms": 8500,
            "db_connections": 100,
            "db_connection_limit": 100,
            "failed_payments": 120,
        },
    }
    response = client.post(API_URL, json=payload)
    response.raise_for_status()
    print(f"Sent {service} event {index + 1}: {response.status_code}")


def main() -> None:
    parser = argparse.ArgumentParser(description="Generate simulated SentinelAI incident events.")
    parser.add_argument("--count", type=int, default=8)
    parser.add_argument("--service", default="payment-service")
    parser.add_argument("--interval", type=float, default=0.2)
    args = parser.parse_args()

    with httpx.Client(timeout=10) as client:
        for index in range(args.count):
            send_event(client, args.service, index)
            time.sleep(args.interval)


if __name__ == "__main__":
    main()
