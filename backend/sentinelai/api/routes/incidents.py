from uuid import UUID

from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy import select
from sqlalchemy.orm import Session

from sentinelai.agents.investigation import investigation_graph
from sentinelai.core.database import get_db
from sentinelai.domain.event import Event
from sentinelai.domain.incident import Incident
from sentinelai.schemas.incident import IncidentCreate, IncidentRead

router = APIRouter(prefix="/incidents", tags=["incidents"])


@router.post("", response_model=IncidentRead, status_code=201)
def create_incident(payload: IncidentCreate, db: Session = Depends(get_db)) -> Incident:
    incident = Incident(**payload.model_dump())
    db.add(incident)
    db.commit()
    db.refresh(incident)
    return incident


@router.get("", response_model=list[IncidentRead])
def list_incidents(
    limit: int = Query(default=50, ge=1, le=200),
    db: Session = Depends(get_db),
) -> list[Incident]:
    statement = select(Incident).order_by(Incident.created_at.desc()).limit(limit)
    return list(db.scalars(statement).all())


@router.post("/{incident_id}/investigate")
def investigate_incident(incident_id: UUID, db: Session = Depends(get_db)) -> dict:
    incident = db.get(Incident, incident_id)
    if incident is None:
        raise HTTPException(status_code=404, detail="Incident not found")

    event_ids = [UUID(value) for value in (incident.event_ids or [])]
    events = list(db.scalars(select(Event).where(Event.id.in_(event_ids))).all()) if event_ids else []
    state = {
        "incident": {
            "severity": incident.severity,
            "service_name": incident.service_name,
            "title": incident.title,
            "description": incident.description,
        },
        "events": [
            {"message": event.message, "severity": event.severity, "attributes": event.attributes}
            for event in events
        ],
    }
    result = investigation_graph.invoke(state)
    incident.investigation = {
        key: value for key, value in result.items()
        if key in {"triage", "log_analysis", "metrics_analysis", "root_cause", "recommendation"}
    }
    incident.status = "investigating"
    db.commit()
    db.refresh(incident)
    return {
        "incident_id": str(incident.id),
        "status": incident.status,
        "investigation": incident.investigation,
    }
