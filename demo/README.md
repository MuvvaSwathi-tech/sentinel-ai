# SentinelAI demo payment service

A local FastAPI service that simulates payment dependency failures and forwards structured events to SentinelAI.

## Run locally

Start the SentinelAI API first. In a second terminal:

```bash
pip install -r demo/requirements.txt
uvicorn payment_service:app --app-dir demo --reload --port 8001
```

## Simulate a failure

Enable failure mode:

```bash
curl -X POST http://localhost:8001/admin/failure -H "Content-Type: application/json" -d '{"enabled":true}'
```

Send at least five failing payment requests within five minutes:

```bash
curl -X POST http://localhost:8001/pay -H "Content-Type: application/json" -d '{"order_id":"order-1001","amount":1499.0}'
```

Repeat the payment request at least five times. Trigger detection:

```bash
curl -X POST http://localhost:8000/api/v1/detection/run
```

Inspect incidents at `http://localhost:8000/api/v1/incidents` or Swagger at `http://localhost:8000/docs`.

Run the investigation workflow for an incident:

```bash
curl -X POST http://localhost:8000/api/v1/incidents/INCIDENT_UUID/investigate
```

Replace `INCIDENT_UUID` with the ID returned by the incidents endpoint.

Disable failure mode:

```bash
curl -X POST http://localhost:8001/admin/failure -H "Content-Type: application/json" -d '{"enabled":false}'
```

The simulator is local and safe. It does not connect to or modify any production service.
