import hashlib
from uuid import UUID

from sqlalchemy.orm import Session

from app.core.config import Settings, get_settings
from app.core.observability import log_event
from app.db.repositories.documents import DocumentRepository, IngestionJobRepository
from app.domain.models.chunk import Chunk
from app.domain.models.document import Document, DocumentStatus
from app.domain.models.embedding import Embedding
from app.domain.models.ingestion_job import IngestionJob, IngestionStatus
from app.services.document_ingestion.chunking import chunk_text
from app.services.document_ingestion.extraction import (
    UnsupportedDocumentError,
    extract_text,
)
from app.services.providers.base import EmbeddingProvider
from app.services.providers.factory import get_embedding_provider


class DuplicateDocumentError(ValueError):
    def __init__(self, document: Document) -> None:
        self.document = document
        super().__init__("Duplicate document content for tenant")


class IngestionService:
    def __init__(
        self,
        session: Session,
        *,
        embedding_provider: EmbeddingProvider | None = None,
        settings: Settings | None = None,
    ) -> None:
        self.session = session
        self.settings = settings or get_settings()
        self.documents = DocumentRepository(session)
        self.jobs = IngestionJobRepository(session)
        self.embedding_provider = embedding_provider or get_embedding_provider(
            self.settings
        )

    def upload(
        self,
        *,
        tenant_id: UUID,
        title: str,
        filename: str,
        mime_type: str,
        category: str,
        payload: bytes,
    ) -> Document:
        text = extract_text(filename=filename, mime_type=mime_type, payload=payload)
        content_hash = hashlib.sha256(text.encode("utf-8")).hexdigest()
        existing = self.documents.find_by_content_hash(tenant_id, content_hash)
        if existing is not None:
            raise DuplicateDocumentError(existing)

        document = Document(
            tenant_id=tenant_id,
            title=title or filename,
            filename=filename,
            mime_type=mime_type,
            category=category,
            content_hash=content_hash,
            raw_text=text,
            status=DocumentStatus.QUEUED,
        )
        self.documents.add(document)
        job = IngestionJob(
            tenant_id=tenant_id,
            document_id=document.id,
            status=IngestionStatus.QUEUED,
            attempt_count=0,
        )
        self.jobs.add(job)
        self.session.flush()
        self.process_document(document.id, tenant_id=tenant_id)
        return document

    def process_document(self, document_id: UUID, *, tenant_id: UUID) -> Document:
        document = self.documents.get_for_tenant(tenant_id, document_id)
        if document is None:
            raise ValueError("Document not found")

        job = self.jobs.latest_for_document(tenant_id, document_id)
        if job is None:
            job = IngestionJob(
                tenant_id=tenant_id,
                document_id=document_id,
                status=IngestionStatus.QUEUED,
                attempt_count=0,
            )
            self.jobs.add(job)

        if job.attempt_count >= self.settings.ingestion_max_retries:
            document.status = DocumentStatus.FAILED
            job.status = IngestionStatus.FAILED
            job.failure_reason = "Retry limit exceeded"
            self.session.flush()
            log_event(
                "document.processing_retry_limit",
                tenant_id=str(tenant_id),
                document_id=str(document_id),
            )
            return document

        job.attempt_count += 1
        job.status = IngestionStatus.PROCESSING
        document.status = DocumentStatus.PROCESSING
        job.failure_reason = None
        self.session.flush()

        try:
            text = document.raw_text or ""
            if not text.strip():
                raise UnsupportedDocumentError("Document has no extractable text")

            self.documents.delete_chunks_and_embeddings(tenant_id, document_id)
            chunks = chunk_text(
                text,
                chunk_size=self.settings.chunk_size,
                chunk_overlap=self.settings.chunk_overlap,
            )
            if not chunks:
                raise UnsupportedDocumentError("Document produced no chunks")

            vectors = self.embedding_provider.embed_texts(
                [chunk.content for chunk in chunks]
            )
            for chunk, vector in zip(chunks, vectors, strict=True):
                chunk_row = Chunk(
                    tenant_id=tenant_id,
                    document_id=document_id,
                    ordinal=chunk.ordinal,
                    content=chunk.content,
                    start_offset=chunk.start_offset,
                    end_offset=chunk.end_offset,
                )
                self.session.add(chunk_row)
                self.session.flush()
                self.session.add(
                    Embedding(
                        tenant_id=tenant_id,
                        chunk_id=chunk_row.id,
                        model_name=self.embedding_provider.model_name,
                        dimensions=len(vector),
                        vector=vector,
                    )
                )

            document.status = DocumentStatus.COMPLETED
            job.status = IngestionStatus.COMPLETED
            self.session.flush()
            log_event(
                "document.processing_completed",
                tenant_id=str(tenant_id),
                document_id=str(document_id),
                chunk_count=len(chunks),
            )
            return document
        except Exception as exc:  # noqa: BLE001 - capture for job status
            document.status = DocumentStatus.FAILED
            job.status = IngestionStatus.FAILED
            job.failure_reason = "Document processing failed"
            self.session.flush()
            log_event(
                "document.processing_failed",
                tenant_id=str(tenant_id),
                document_id=str(document_id),
                error_type=type(exc).__name__,
            )
            return document

    def retry(self, *, tenant_id: UUID, document_id: UUID) -> Document:
        document = self.documents.get_for_tenant(tenant_id, document_id)
        if document is None:
            raise ValueError("Document not found")
        job = IngestionJob(
            tenant_id=tenant_id,
            document_id=document_id,
            status=IngestionStatus.QUEUED,
            attempt_count=0,
        )
        self.jobs.add(job)
        return self.process_document(document_id, tenant_id=tenant_id)

    def index_raw_text(
        self,
        *,
        tenant_id: UUID,
        document: Document,
        text: str,
    ) -> Document:
        document.raw_text = text
        document.content_hash = hashlib.sha256(text.encode("utf-8")).hexdigest()
        document.status = DocumentStatus.QUEUED
        self.session.flush()
        job = IngestionJob(
            tenant_id=tenant_id,
            document_id=document.id,
            status=IngestionStatus.QUEUED,
            attempt_count=0,
        )
        self.jobs.add(job)
        return self.process_document(document.id, tenant_id=tenant_id)
