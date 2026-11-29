from datetime import datetime, timezone
from typing import Any
from uuid import UUID

from pydantic import BaseModel, ConfigDict, Field

from sentinelai.domain.event import EventSeverity


class EventCreate(BaseModel):
    source: str = Field(min_length=1, max_length=100)
    service_name: str = Field(min_length=1, max_length=100)
    event_type: str = Field(min_length=1, max_length=100)
    severity: EventSeverity = EventSeverity.INFO
    message: str = Field(min_length=1, max_length=4000)
    occurred_at: datetime = Field(default_factory=lambda: datetime.now(timezone.utc))
    attributes: dict[str, Any] = Field(default_factory=dict)


class EventRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: UUID
    source: str
    service_name: str
    event_type: str
    severity: EventSeverity
    message: str
    occurred_at: datetime
    attributes: dict[str, Any]
    received_at: datetime
