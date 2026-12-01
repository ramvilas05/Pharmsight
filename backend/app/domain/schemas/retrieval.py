from pydantic import BaseModel, Field


class Citation(BaseModel):
    document_id: str
    document_title: str
    document_filename: str
    chunk_id: str
    ordinal: int
    score: float
    excerpt: str
    # Full chunk text for prompt building; never serialized to clients.
    content: str = Field(default="", exclude=True)


class DocumentEvidence(BaseModel):
    citations: list[Citation] = Field(default_factory=list)
    insufficient: bool = False
