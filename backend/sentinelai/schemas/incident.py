from datetime import datetime, timezone
from typing import Any
from uuid import UUID

from pydantic import BaseModel, ConfigDict, Field

from sentinelai.domain.incident import IncidentSeverity, IncidentStatus


class IncidentCreate(BaseModel):
    title: str = Field(min_length=3, max_length=200)
    description: str = Field(min_length=1, max_length=4000)
    service_name: str = Field(min_length=1, max_length=100)
    severity: IncidentSeverity = IncidentSeverity.MEDIUM
    status: IncidentStatus = IncidentStatus.OPEN
    started_at: datetime = Field(default_factory=lambda: datetime.now(timezone.utc))


class IncidentRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: UUID
    title: str
    description: str
    service_name: str
    severity: IncidentSeverity
    status: IncidentStatus
    started_at: datetime
    resolved_at: datetime | None
    event_ids: list[str]
    detection_reason: str | None
    investigation: dict[str, Any] | None
    approval_status: str
    remediation_status: str
    verification: dict[str, Any] | None
    created_at: datetime
    updated_at: datetime


class DetectionRunRead(BaseModel):
    scanned_events: int
    incidents_created: int
    incident_ids: list[UUID]
    message: str
