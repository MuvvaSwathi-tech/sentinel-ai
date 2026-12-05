from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from sentinelai.core.database import get_db
from sentinelai.schemas.incident import DetectionRunRead
from sentinelai.services.detection import detect_incidents

router = APIRouter(prefix="/detection", tags=["detection"])


@router.post("/run", response_model=DetectionRunRead)
def run_detection(db: Session = Depends(get_db)) -> dict:
    return detect_incidents(db)
