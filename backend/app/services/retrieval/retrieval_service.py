from uuid import UUID

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.core.config import Settings, get_settings
from app.domain.models.chunk import Chunk
from app.domain.models.document import Document, DocumentStatus
from app.domain.models.embedding import Embedding
from app.domain.schemas.retrieval import Citation, DocumentEvidence
from app.services.providers.base import EmbeddingProvider
from app.services.providers.factory import get_embedding_provider


def _cosine_similarity(left: list[float], right: list[float]) -> float:
    return sum(a * b for a, b in zip(left, right, strict=True))


class RetrievalService:
    def __init__(
        self,
        session: Session,
        *,
        embedding_provider: EmbeddingProvider | None = None,
        settings: Settings | None = None,
    ) -> None:
        self.session = session
        self.settings = settings or get_settings()
        self.embedding_provider = embedding_provider or get_embedding_provider(
            self.settings
        )

    def retrieve(
        self,
        *,
        tenant_id: UUID,
        query: str,
        category: str | None = None,
        top_k: int | None = None,
        min_score: float | None = None,
    ) -> DocumentEvidence:
        limit = top_k or self.settings.retrieval_top_k
        threshold = (
            self.settings.retrieval_min_score if min_score is None else min_score
        )
        query_vector = self.embedding_provider.embed_texts([query])[0]

        stmt = (
            select(Embedding, Chunk, Document)
            .join(Chunk, Chunk.id == Embedding.chunk_id)
            .join(Document, Document.id == Chunk.document_id)
            .where(
                Embedding.tenant_id == tenant_id,
                Chunk.tenant_id == tenant_id,
                Document.tenant_id == tenant_id,
                Document.status == DocumentStatus.COMPLETED,
            )
        )
        if category:
            stmt = stmt.where(Document.category == category)

        rows = self.session.execute(stmt).all()
        scored: list[tuple[float, Embedding, Chunk, Document]] = []
        for embedding, chunk, document in rows:
            score = _cosine_similarity(query_vector, list(embedding.vector))
            if score >= threshold:
                scored.append((score, embedding, chunk, document))

        scored.sort(key=lambda item: item[0], reverse=True)
        citations: list[Citation] = []
        for score, _embedding, chunk, document in scored[:limit]:
            citations.append(
                Citation(
                    document_id=str(document.id),
                    document_title=document.title,
                    document_filename=document.filename,
                    chunk_id=str(chunk.id),
                    ordinal=chunk.ordinal,
                    score=round(float(score), 4),
                    excerpt=chunk.content[:500],
                )
            )

        return DocumentEvidence(
            citations=citations,
            insufficient=len(citations) == 0,
        )
