import pytest
from pydantic import ValidationError

from sentinelai.domain.event import EventSeverity
from sentinelai.schemas.event import EventCreate


def test_event_create_uses_safe_defaults() -> None:
    event = EventCreate(
        source="demo-api",
        service_name="payments",
        event_type="application.log",
        message="Payment request received",
    )

    assert event.severity == EventSeverity.INFO
    assert event.attributes == {}
    assert event.occurred_at.tzinfo is not None


def test_event_create_rejects_empty_message() -> None:
    with pytest.raises(ValidationError):
        EventCreate(
            source="demo-api",
            service_name="payments",
            event_type="application.log",
            message="",
        )
