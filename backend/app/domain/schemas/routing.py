from enum import StrEnum
from typing import Any

from pydantic import BaseModel, Field

from app.domain.schemas.analytics import AnalyticsEvidence
from app.domain.schemas.retrieval import Citation


class RouteType(StrEnum):
    DOCUMENT = "document"
    ANALYTICS = "analytics"
    COMBINED = "combined"
    CLARIFICATION = "clarification"
    REJECTION = "rejection"


class QuestionRequest(BaseModel):
    question: str = Field(min_length=1, max_length=4000)
    conversation_id: str | None = None
    category: str | None = None


class QuestionResponse(BaseModel):
    conversation_id: str
    route: RouteType
    answer: str
    citations: list[Citation] = Field(default_factory=list)
    analytics: AnalyticsEvidence | None = None
    hypotheses: list[str] = Field(default_factory=list)
    evidence_notes: list[str] = Field(default_factory=list)
    partial_failure: dict[str, Any] | None = None
