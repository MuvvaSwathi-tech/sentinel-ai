import pytest
from pydantic import ValidationError

from sentinelai.domain.incident import IncidentSeverity, IncidentStatus
from sentinelai.schemas.incident import IncidentCreate


def test_incident_create_uses_defaults() -> None:
    incident = IncidentCreate(
        title="Payment API errors",
        description="Payment requests are failing",
        service_name="payments",
    )

    assert incident.severity == IncidentSeverity.MEDIUM
    assert incident.status == IncidentStatus.OPEN
    assert incident.started_at.tzinfo is not None


def test_incident_create_rejects_short_title() -> None:
    with pytest.raises(ValidationError):
        IncidentCreate(
            title="",
            description="Payment requests are failing",
            service_name="payments",
        )
