from types import SimpleNamespace
from uuid import uuid4

from app.domain.models.document import DocumentStatus
from app.domain.models.ingestion_job import IngestionStatus
from app.services.document_ingestion.ingestion_service import IngestionService


class _NoCallProvider:
    model_name = "test-provider"

    def embed_texts(self, texts):
        raise AssertionError("provider must not be called after retry limit")


def test_processing_stops_at_retry_limit():
    document_id = uuid4()
    tenant_id = uuid4()
    document = SimpleNamespace(id=document_id, status=DocumentStatus.FAILED)
    job = SimpleNamespace(
        attempt_count=3,
        status=IngestionStatus.FAILED,
        failure_reason=None,
    )
    service = IngestionService.__new__(IngestionService)
    service.settings = SimpleNamespace(ingestion_max_retries=3)
    service.session = SimpleNamespace(flush=lambda: None)
    service.documents = SimpleNamespace(
        get_for_tenant=lambda tenant, document_id: document
    )
    service.jobs = SimpleNamespace(latest_for_document=lambda tenant, document: job)
    service.embedding_provider = _NoCallProvider()

    result = service.process_document(document_id, tenant_id=tenant_id)

    assert result is document
    assert document.status == DocumentStatus.FAILED
    assert job.status == IngestionStatus.FAILED
    assert job.failure_reason == "Retry limit exceeded"
