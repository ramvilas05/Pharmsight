from uuid import UUID

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.domain.models.conversation import Conversation
from app.domain.models.message import Message


class ConversationRepository:
    def __init__(self, session: Session) -> None:
        self.session = session

    def list_for_user(self, tenant_id: UUID, user_id: UUID) -> list[Conversation]:
        return list(
            self.session.scalars(
                select(Conversation)
                .where(
                    Conversation.tenant_id == tenant_id,
                    Conversation.user_id == user_id,
                )
                .order_by(Conversation.created_at.desc())
            )
        )

    def get_for_user(
        self,
        tenant_id: UUID,
        user_id: UUID,
        conversation_id: UUID,
    ) -> Conversation | None:
        return self.session.scalar(
            select(Conversation).where(
                Conversation.tenant_id == tenant_id,
                Conversation.user_id == user_id,
                Conversation.id == conversation_id,
            )
        )

    def add(self, conversation: Conversation) -> Conversation:
        self.session.add(conversation)
        self.session.flush()
        return conversation

    def list_messages(
        self,
        tenant_id: UUID,
        conversation_id: UUID,
    ) -> list[Message]:
        return list(
            self.session.scalars(
                select(Message)
                .where(
                    Message.tenant_id == tenant_id,
                    Message.conversation_id == conversation_id,
                )
                .order_by(Message.created_at.asc())
            )
        )

    def add_message(self, message: Message) -> Message:
        self.session.add(message)
        self.session.flush()
        return message
