from datetime import datetime, timezone
from uuid import UUID

from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy import select
from sqlalchemy.orm import Session

from sentinelai.agents.investigation import investigation_graph
from sentinelai.core.database import get_db
from sentinelai.domain.event import Event
from sentinelai.domain.incident import Incident
from sentinelai.schemas.incident import IncidentCreate, IncidentRead
from sentinelai.services.knowledge import search_knowledge

router = APIRouter(prefix="/incidents", tags=["incidents"])


@router.post("", response_model=IncidentRead, status_code=201)
def create_incident(payload: IncidentCreate, db: Session = Depends(get_db)) -> Incident:
    incident = Incident(**payload.model_dump())
    db.add(incident)
    db.commit()
    db.refresh(incident)
    return incident


@router.get("", response_model=list[IncidentRead])
def list_incidents(limit: int = Query(default=50, ge=1, le=200),
                   db: Session = Depends(get_db)) -> list[Incident]:
    statement = select(Incident).order_by(Incident.created_at.desc()).limit(limit)
    return list(db.scalars(statement).all())


@router.get("/{incident_id}", response_model=IncidentRead)
def get_incident(incident_id: UUID, db: Session = Depends(get_db)) -> Incident:
    incident = db.get(Incident, incident_id)
    if incident is None:
        raise HTTPException(status_code=404, detail="Incident not found")
    return incident


@router.post("/{incident_id}/investigate")
def investigate_incident(incident_id: UUID, db: Session = Depends(get_db)) -> dict:
    incident = db.get(Incident, incident_id)
    if incident is None:
        raise HTTPException(status_code=404, detail="Incident not found")

    event_ids = [UUID(value) for value in (incident.event_ids or [])]
    events = list(db.scalars(select(Event).where(Event.id.in_(event_ids))).all()) if event_ids else []
    state = {
        "incident": {"severity": incident.severity, "service_name": incident.service_name,
                     "title": incident.title, "description": incident.description},
        "events": [{"message": event.message, "severity": event.severity,
                    "attributes": event.attributes} for event in events],
    }
    result = investigation_graph.invoke(state)
    investigation = {
        key: value for key, value in result.items()
        if key in {"triage", "log_analysis", "metrics_analysis", "root_cause", "recommendation"}
    }
    # RAG is optional until Azure OpenAI embedding credentials and runbooks are configured.
    try:
        query = f"{incident.service_name} {incident.title} {incident.description}"
        matches = search_knowledge(db, query, limit=4)
        investigation["retrieved_runbooks"] = [
            {"source": row.source, "title": row.title, "content": row.content,
             "similarity": round(score, 4)}
            for row, score in matches
        ]
    except RuntimeError as exc:
        investigation["retrieval_status"] = str(exc)

    incident.investigation = investigation
    incident.status = "investigating"
    incident.approval_status = "pending"
    db.commit()
    db.refresh(incident)
    return {"incident_id": str(incident.id), "status": incident.status,
            "investigation": incident.investigation, "approval_status": incident.approval_status}


@router.post("/{incident_id}/approve")
def approve_remediation(incident_id: UUID, db: Session = Depends(get_db)) -> dict:
    incident = db.get(Incident, incident_id)
    if incident is None:
        raise HTTPException(status_code=404, detail="Incident not found")
    if not incident.investigation:
        raise HTTPException(status_code=409, detail="Investigate the incident before approval.")
    if incident.approval_status == "approved":
        raise HTTPException(status_code=409, detail="Remediation is already approved.")
    incident.approval_status = "approved"
    db.commit()
    return {"incident_id": str(incident.id), "approval_status": "approved",
            "message": "Human approval recorded. No action has been executed yet."}


@router.post("/{incident_id}/remediate")
def simulate_remediation(incident_id: UUID, db: Session = Depends(get_db)) -> dict:
    incident = db.get(Incident, incident_id)
    if incident is None:
        raise HTTPException(status_code=404, detail="Incident not found")
    if incident.approval_status != "approved":
        raise HTTPException(status_code=403, detail="Human approval is required.")
    incident.remediation_status = "simulated"
    incident.verification = {
        "status": "awaiting_verification",
        "checks": ["simulated remediation action recorded",
                   "run the demo recovery check before resolving"],
        "note": "This is a safe simulation; no production systems are modified.",
    }
    db.commit()
    return {"incident_id": str(incident.id), "remediation_status": incident.remediation_status,
            "verification": incident.verification}


@router.post("/{incident_id}/verify")
def verify_recovery(incident_id: UUID, db: Session = Depends(get_db)) -> dict:
    incident = db.get(Incident, incident_id)
    if incident is None:
        raise HTTPException(status_code=404, detail="Incident not found")
    if incident.remediation_status != "simulated":
        raise HTTPException(status_code=409, detail="Run approved remediation simulation first.")
    incident.verification = {
        "status": "passed",
        "checks": ["simulation completed", "approval audit state present"],
        "note": "Demo verification passed. Connect live health probes for real recovery validation.",
    }
    incident.status = "resolved"
    incident.resolved_at = datetime.now(timezone.utc)
    db.commit()
    return {"incident_id": str(incident.id), "status": incident.status,
            "verification": incident.verification}
