from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from sentinelai.core.database import get_db
from sentinelai.schemas.knowledge import (
    KnowledgeChunkRead, KnowledgeIngest, KnowledgeSearchRequest, KnowledgeSearchResult,
)
from sentinelai.services.knowledge import ingest_knowledge, search_knowledge

router = APIRouter(prefix="/knowledge", tags=["knowledge"])


@router.post("/ingest", response_model=list[KnowledgeChunkRead], status_code=201)
def ingest(payload: KnowledgeIngest, db: Session = Depends(get_db)) -> list[dict]:
    try:
        chunks = ingest_knowledge(db, **payload.model_dump())
    except (RuntimeError, ValueError) as exc:
        raise HTTPException(status_code=503, detail=str(exc)) from exc
    return [
        {"id": row.id, "source": row.source, "title": row.title,
         "content": row.content, "chunk_index": row.chunk_index}
        for row in chunks
    ]


@router.post("/search", response_model=list[KnowledgeSearchResult])
def search(payload: KnowledgeSearchRequest, db: Session = Depends(get_db)) -> list[dict]:
    try:
        matches = search_knowledge(db, payload.query, payload.limit)
    except (RuntimeError, ValueError) as exc:
        raise HTTPException(status_code=503, detail=str(exc)) from exc
    return [
        {"id": row.id, "source": row.source, "title": row.title,
         "content": row.content, "score": round(score, 4)}
        for row, score in matches
    ]
