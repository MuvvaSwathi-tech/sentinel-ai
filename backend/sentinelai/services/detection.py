from datetime import datetime, timedelta, timezone
from uuid import UUID

from sqlalchemy import select
from sqlalchemy.orm import Session

from sentinelai.domain.event import Event
from sentinelai.domain.incident import Incident, IncidentSeverity, IncidentStatus


WINDOW_MINUTES = 5
ERROR_THRESHOLD = 5
ACTIVE_STATUSES = [IncidentStatus.OPEN.value, IncidentStatus.ACKNOWLEDGED.value, IncidentStatus.INVESTIGATING.value]


def detect_incidents(db: Session) -> dict:
    now = datetime.now(timezone.utc)
    cutoff = now - timedelta(minutes=WINDOW_MINUTES)
    events = list(
        db.scalars(
            select(Event)
            .where(Event.occurred_at >= cutoff, Event.severity.in_(["error", "critical"]))
            .order_by(Event.occurred_at.asc())
        ).all()
    )

    by_service: dict[str, list[Event]] = {}
    for event in events:
        by_service.setdefault(event.service_name, []).append(event)

    created_ids: list[UUID] = []
    for service_name, service_events in by_service.items():
        if len(service_events) < ERROR_THRESHOLD:
            continue

        event_ids = [str(event.id) for event in service_events]
        active = db.scalar(
            select(Incident).where(
                Incident.service_name == service_name,
                Incident.status.in_(ACTIVE_STATUSES),
            ).order_by(Incident.created_at.desc())
        )
        if active:
            existing = set(active.event_ids or [])
            active.event_ids = sorted(existing.union(event_ids))
            active.detection_reason = (
                f"{len(service_events)} error/critical events for {service_name} "
                f"within {WINDOW_MINUTES} minutes; event group refreshed"
            )
            continue

        critical_count = sum(event.severity == "critical" for event in service_events)
        severity = IncidentSeverity.CRITICAL if critical_count >= 3 else IncidentSeverity.HIGH
        incident = Incident(
            title=f"{service_name}: elevated application errors",
            description=(
                f"Detected {len(service_events)} error/critical events in "
                f"{WINDOW_MINUTES} minutes."
            ),
            service_name=service_name,
            severity=severity.value,
            status=IncidentStatus.OPEN.value,
            started_at=service_events[0].occurred_at,
            event_ids=event_ids,
            detection_reason=(
                f"{len(service_events)} error/critical events in {WINDOW_MINUTES} minutes; "
                f"{critical_count} critical"
            ),
        )
        db.add(incident)
        db.flush()
        created_ids.append(incident.id)

    db.commit()
    return {
        "scanned_events": len(events),
        "incidents_created": len(created_ids),
        "incident_ids": created_ids,
        "message": "Detection completed",
    }
