from pydantic import BaseModel, Field


class Citation(BaseModel):
    document_id: str
    document_title: str
    document_filename: str
    chunk_id: str
    ordinal: int
    score: float
    excerpt: str


class DocumentEvidence(BaseModel):
    citations: list[Citation] = Field(default_factory=list)
    insufficient: bool = False
