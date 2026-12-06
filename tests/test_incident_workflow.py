from fastapi.testclient import TestClient

from sentinelai.main import app


def test_health_endpoint() -> None:
    response = TestClient(app).get("/health")
    assert response.status_code == 200
    assert response.json()["status"] == "ok"


def test_approval_routes_are_registered() -> None:
    paths = {route.path for route in app.routes}
    assert "/api/v1/incidents/{incident_id}/approve" in paths
    assert "/api/v1/incidents/{incident_id}/remediate" in paths
    assert "/api/v1/incidents/{incident_id}/verify" in paths
