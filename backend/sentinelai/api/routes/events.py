from fastapi import APIRouter, Depends, status
from sqlalchemy.orm import Session

from sentinelai.core.database import get_db
from sentinelai.domain.event import Event
from sentinelai.schemas.event import EventCreate, EventRead

router = APIRouter(prefix="/events", tags=["events"])


@router.post("", response_model=EventRead, status_code=status.HTTP_201_CREATED)
def ingest_event(payload: EventCreate, db: Session = Depends(get_db)) -> Event:
    event = Event(**payload.model_dump())
    db.add(event)
    db.commit()
    db.refresh(event)
    return event
