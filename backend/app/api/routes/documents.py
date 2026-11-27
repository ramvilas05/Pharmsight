from fastapi import APIRouter, Depends, File, Form, HTTPException, UploadFile, status
from sqlalchemy.orm import Session

from app.api.dependencies.auth import get_current_context, require_admin
from app.api.dependencies.database import get_db
from app.auth.context import TenantContext
from app.db.repositories.documents import DocumentRepository, IngestionJobRepository
from app.domain.schemas.documents import (
    DocumentDetailResponse,
    DocumentResponse,
    IngestionJobResponse,
)
from app.services.document_ingestion.extraction import UnsupportedDocumentError
from app.services.document_ingestion.ingestion_service import (
    DuplicateDocumentError,
    IngestionService,
)

router = APIRouter(prefix="/api/documents", tags=["documents"])


def _to_response(document) -> DocumentResponse:
    return DocumentResponse(
        id=str(document.id),
        title=document.title,
        filename=document.filename,
        mime_type=document.mime_type,
        category=document.category,
        status=document.status,
        content_hash=document.content_hash,
        created_at=document.created_at,
    )


@router.get("", response_model=list[DocumentResponse])
def list_documents(
    context: TenantContext = Depends(get_current_context),
    session: Session = Depends(get_db),
) -> list[DocumentResponse]:
    docs = DocumentRepository(session).list_for_tenant(context.tenant_id)
    return [_to_response(doc) for doc in docs]


@router.get("/{document_id}", response_model=DocumentDetailResponse)
def get_document(
    document_id: str,
    context: TenantContext = Depends(get_current_context),
    session: Session = Depends(get_db),
) -> DocumentDetailResponse:
    from uuid import UUID

    try:
        parsed = UUID(document_id)
    except ValueError as exc:
        raise HTTPException(status_code=404, detail="Document not found") from exc

    document = DocumentRepository(session).get_for_tenant(context.tenant_id, parsed)
    if document is None:
        raise HTTPException(status_code=404, detail="Document not found")

    jobs = IngestionJobRepository(session).list_for_document(
        context.tenant_id,
        parsed,
    )
    base = _to_response(document)
    return DocumentDetailResponse(
        **base.model_dump(),
        jobs=[
            IngestionJobResponse(
                id=str(job.id),
                document_id=str(job.document_id),
                status=job.status,
                attempt_count=job.attempt_count,
                failure_reason=job.failure_reason,
                created_at=job.created_at,
            )
            for job in jobs
        ],
    )


@router.post("", response_model=DocumentResponse, status_code=status.HTTP_201_CREATED)
async def upload_document(
    file: UploadFile = File(...),
    title: str = Form(""),
    category: str = Form("General"),
    context: TenantContext = Depends(require_admin),
    session: Session = Depends(get_db),
) -> DocumentResponse:
    payload = await file.read()
    if not payload:
        raise HTTPException(status_code=400, detail="Empty file")

    service = IngestionService(session)
    try:
        document = service.upload(
            tenant_id=context.tenant_id,
            title=title or (file.filename or "Untitled"),
            filename=file.filename or "upload.bin",
            mime_type=file.content_type or "application/octet-stream",
            category=category,
            payload=payload,
        )
        session.commit()
    except DuplicateDocumentError as exc:
        session.rollback()
        raise HTTPException(
            status_code=409,
            detail={
                "message": "Duplicate document content",
                "existing_document_id": str(exc.document.id),
            },
        ) from exc
    except UnsupportedDocumentError as exc:
        session.rollback()
        raise HTTPException(status_code=400, detail=str(exc)) from exc

    return _to_response(document)


@router.post("/{document_id}/retry", response_model=DocumentResponse)
def retry_document(
    document_id: str,
    context: TenantContext = Depends(require_admin),
    session: Session = Depends(get_db),
) -> DocumentResponse:
    from uuid import UUID

    try:
        parsed = UUID(document_id)
    except ValueError as exc:
        raise HTTPException(status_code=404, detail="Document not found") from exc

    service = IngestionService(session)
    try:
        document = service.retry(tenant_id=context.tenant_id, document_id=parsed)
        session.commit()
    except ValueError as exc:
        session.rollback()
        raise HTTPException(status_code=404, detail=str(exc)) from exc

    return _to_response(document)
