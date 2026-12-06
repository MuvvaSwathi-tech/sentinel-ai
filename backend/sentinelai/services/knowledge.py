import re

from sqlalchemy import select
from sqlalchemy.orm import Session

from sentinelai.domain.knowledge import KnowledgeChunk
from sentinelai.services.embeddings import embed_text


def split_into_chunks(content: str, chunk_size: int = 1200, overlap: int = 150) -> list[str]:
    normalized = re.sub(r"\s+", " ", content).strip()
    if not normalized:
        return []
    if chunk_size < 1 or overlap < 0 or overlap >= chunk_size:
        raise ValueError("chunk_size must be positive and overlap must be smaller than chunk_size")
    chunks = []
    start = 0
    while start < len(normalized):
        end = min(start + chunk_size, len(normalized))
        if end < len(normalized):
            boundary = normalized.rfind(" ", start + chunk_size // 2, end)
            if boundary > start:
                end = boundary
        chunks.append(normalized[start:end].strip())
        if end >= len(normalized):
            break
        start = max(end - overlap, start + 1)
    return [chunk for chunk in chunks if chunk]


def ingest_knowledge(db: Session, *, source: str, title: str, content: str) -> list[KnowledgeChunk]:
    chunks = split_into_chunks(content)
    if not chunks:
        raise ValueError("Knowledge content must contain non-whitespace text.")
    rows = [
        KnowledgeChunk(source=source, title=title, content=chunk, chunk_index=index,
                       embedding=embed_text(chunk))
        for index, chunk in enumerate(chunks)
    ]
    db.add_all(rows)
    db.commit()
    for row in rows:
        db.refresh(row)
    return rows


def search_knowledge(db: Session, query: str, limit: int = 5) -> list[tuple[KnowledgeChunk, float]]:
    query_vector = embed_text(query)
    distance = KnowledgeChunk.embedding.cosine_distance(query_vector)
    rows = db.execute(
        select(KnowledgeChunk, distance.label("distance")).order_by(distance).limit(limit)
    ).all()
    return [(chunk, max(0.0, 1.0 - float(distance_value))) for chunk, distance_value in rows]
