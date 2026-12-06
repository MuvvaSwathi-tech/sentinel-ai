from uuid import UUID

from pydantic import BaseModel, Field


class KnowledgeIngest(BaseModel):
    source: str = Field(min_length=1, max_length=300)
    title: str = Field(min_length=1, max_length=300)
    content: str = Field(min_length=30, max_length=50000)


class KnowledgeChunkRead(BaseModel):
    id: UUID
    source: str
    title: str
    content: str
    chunk_index: int


class KnowledgeSearchRequest(BaseModel):
    query: str = Field(min_length=3, max_length=2000)
    limit: int = Field(default=5, ge=1, le=20)


class KnowledgeSearchResult(BaseModel):
    id: UUID
    source: str
    title: str
    content: str
    score: float
