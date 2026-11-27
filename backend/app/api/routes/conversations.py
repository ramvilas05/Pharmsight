from uuid import UUID

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from app.api.dependencies.auth import get_current_context
from app.api.dependencies.database import get_db
from app.auth.context import TenantContext
from app.db.repositories.conversations import ConversationRepository
from app.domain.models.conversation import Conversation
from app.domain.models.message import Message
from app.domain.schemas.conversations import (
    ConversationCreate,
    ConversationDetailResponse,
    ConversationResponse,
    MessageResponse,
)
from app.domain.schemas.routing import QuestionRequest, QuestionResponse
from app.services.routing.orchestrator import Orchestrator

router = APIRouter(prefix="/api", tags=["conversations"])


def _conversation_response(conversation: Conversation) -> ConversationResponse:
    return ConversationResponse(
        id=str(conversation.id),
        title=conversation.title,
        created_at=conversation.created_at,
    )


def _message_response(message: Message) -> MessageResponse:
    return MessageResponse(
        id=str(message.id),
        role=message.role,
        content=message.content,
        route=message.route,
        evidence=message.evidence,
        created_at=message.created_at,
    )


@router.get("/conversations", response_model=list[ConversationResponse])
def list_conversations(
    context: TenantContext = Depends(get_current_context),
    session: Session = Depends(get_db),
) -> list[ConversationResponse]:
    rows = ConversationRepository(session).list_for_user(
        context.tenant_id,
        context.user_id,
    )
    return [_conversation_response(row) for row in rows]


@router.post("/conversations", response_model=ConversationResponse)
def create_conversation(
    payload: ConversationCreate,
    context: TenantContext = Depends(get_current_context),
    session: Session = Depends(get_db),
) -> ConversationResponse:
    conversation = Conversation(
        tenant_id=context.tenant_id,
        user_id=context.user_id,
        title=payload.title or "New conversation",
    )
    ConversationRepository(session).add(conversation)
    session.commit()
    return _conversation_response(conversation)


@router.get("/conversations/{conversation_id}", response_model=ConversationDetailResponse)
def get_conversation(
    conversation_id: str,
    context: TenantContext = Depends(get_current_context),
    session: Session = Depends(get_db),
) -> ConversationDetailResponse:
    try:
        parsed = UUID(conversation_id)
    except ValueError as exc:
        raise HTTPException(status_code=404, detail="Conversation not found") from exc

    repo = ConversationRepository(session)
    conversation = repo.get_for_user(context.tenant_id, context.user_id, parsed)
    if conversation is None:
        raise HTTPException(status_code=404, detail="Conversation not found")
    messages = repo.list_messages(context.tenant_id, parsed)
    base = _conversation_response(conversation)
    return ConversationDetailResponse(
        **base.model_dump(),
        messages=[_message_response(message) for message in messages],
    )


@router.post("/questions", response_model=QuestionResponse)
def ask_question(
    payload: QuestionRequest,
    context: TenantContext = Depends(get_current_context),
    session: Session = Depends(get_db),
) -> QuestionResponse:
    repo = ConversationRepository(session)
    conversation: Conversation | None = None

    if payload.conversation_id:
        try:
            parsed = UUID(payload.conversation_id)
        except ValueError as exc:
            raise HTTPException(status_code=404, detail="Conversation not found") from exc
        conversation = repo.get_for_user(context.tenant_id, context.user_id, parsed)
        if conversation is None:
            raise HTTPException(status_code=404, detail="Conversation not found")
    else:
        conversation = Conversation(
            tenant_id=context.tenant_id,
            user_id=context.user_id,
            title=payload.question[:80],
        )
        repo.add(conversation)

    repo.add_message(
        Message(
            tenant_id=context.tenant_id,
            conversation_id=conversation.id,
            role="user",
            content=payload.question,
        )
    )

    result = Orchestrator(session).handle(
        tenant_id=context.tenant_id,
        question=payload.question,
        conversation_id=str(conversation.id),
        category=payload.category,
    )

    repo.add_message(
        Message(
            tenant_id=context.tenant_id,
            conversation_id=conversation.id,
            role="assistant",
            content=result.answer,
            route=result.route.value,
            evidence={
                "citations": [c.model_dump() for c in result.citations],
                "analytics": result.analytics.model_dump() if result.analytics else None,
                "hypotheses": result.hypotheses,
                "partial_failure": result.partial_failure,
            },
        )
    )
    session.commit()
    return result
