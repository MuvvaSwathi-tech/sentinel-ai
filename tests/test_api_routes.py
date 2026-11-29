from fastapi.testclient import TestClient

from sentinelai.main import app

client = TestClient(app)


def test_event_and_incident_routes_are_registered() -> None:
    schema = client.get("/openapi.json").json()
    paths = schema["paths"]

    assert "/api/v1/events" in paths
    assert "/api/v1/incidents" in paths
