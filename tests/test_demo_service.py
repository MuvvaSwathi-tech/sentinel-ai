from fastapi.testclient import TestClient

from payment_service import app


client = TestClient(app)


def test_demo_payment_service_health() -> None:
    response = client.get("/health")
    assert response.status_code == 200
    assert response.json()["service"] == "payment-service"


def test_demo_failure_can_be_enabled_and_disabled() -> None:
    enabled = client.post("/admin/failure", json={"enabled": True})
    assert enabled.json()["failure_mode"] is True

    disabled = client.post("/admin/failure", json={"enabled": False})
    assert disabled.json()["failure_mode"] is False
