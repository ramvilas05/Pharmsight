from types import SimpleNamespace
from uuid import uuid4

from app.domain.models.document import DocumentStatus
from app.domain.models.ingestion_job import IngestionStatus
from app.services.document_ingestion.ingestion_service import IngestionService


class _FailOnceThenSucceedProvider:
    model_name = "test-provider"
    dimensions = 1536

    def __init__(self):
        self.calls = 0

    def embed_texts(self, texts):
        self.calls += 1
        if self.calls == 1:
            raise RuntimeError("simulated provider failure")
        return [[0.0] * self.dimensions for _ in texts]


def test_failed_processing_can_be_retried_successfully():
    tenant_id = uuid4()
    document_id = uuid4()
    document = SimpleNamespace(
        id=document_id,
        tenant_id=tenant_id,
        raw_text="Cardivastin oncology market research",
        status=DocumentStatus.QUEUED,
    )
    job = SimpleNamespace(
        attempt_count=0,
        status=IngestionStatus.QUEUED,
        failure_reason=None,
    )
    latest_jobs = [job]

    class JobRepository:
        def latest_for_document(self, tenant, document):
            return latest_jobs[-1]

        def add(self, value):
            latest_jobs.append(value)

    class DocumentRepository:
        def get_for_tenant(self, tenant, document_id):
            return document

        def delete_chunks_and_embeddings(self, tenant, document):
            return None

    provider = _FailOnceThenSucceedProvider()
    service = IngestionService.__new__(IngestionService)
    service.settings = SimpleNamespace(
        ingestion_max_retries=3,
        chunk_size=800,
        chunk_overlap=120,
    )
    service.session = SimpleNamespace(flush=lambda: None, add=lambda value: None)
    service.documents = DocumentRepository()
    service.jobs = JobRepository()
    service.embedding_provider = provider

    first = service.process_document(document_id, tenant_id=tenant_id)
    assert first.status == DocumentStatus.FAILED
    assert latest_jobs[-1].status == IngestionStatus.FAILED
    assert latest_jobs[-1].failure_reason == "Document processing failed"

    second = service.retry(tenant_id=tenant_id, document_id=document_id)
    assert second.status == DocumentStatus.COMPLETED
    assert latest_jobs[-1].status == IngestionStatus.COMPLETED
    assert provider.calls == 2
