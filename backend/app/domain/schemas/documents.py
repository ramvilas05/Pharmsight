from datetime import datetime

from pydantic import BaseModel, Field


class DocumentResponse(BaseModel):
    id: str
    title: str
    filename: str
    mime_type: str
    category: str
    status: str
    content_hash: str
    created_at: datetime

    model_config = {"from_attributes": True}


class IngestionJobResponse(BaseModel):
    id: str
    document_id: str
    status: str
    attempt_count: int
    failure_reason: str | None
    created_at: datetime


class DocumentDetailResponse(DocumentResponse):
    jobs: list[IngestionJobResponse] = Field(default_factory=list)
