from uuid import UUID

from sqlalchemy.orm import Session

from app.domain.schemas.routing import QuestionResponse, RouteType
from app.services.analytics.parameter_validation import AnalyticsValidationError
from app.services.analytics.tools import AnalyticsService
from app.services.rag.rag_service import RAGService
from app.services.routing.route_parser import RouteParser


class Orchestrator:
    def __init__(self, session: Session) -> None:
        self.session = session
        self.parser = RouteParser()
        self.rag = RAGService(session)
        self.analytics = AnalyticsService(session)

    def handle(
        self,
        *,
        tenant_id: UUID,
        question: str,
        conversation_id: str,
        category: str | None = None,
    ) -> QuestionResponse:
        route = self.parser.parse(question)

        if route == RouteType.REJECTION:
            return QuestionResponse(
                conversation_id=conversation_id,
                route=route,
                answer=(
                    "This request was rejected because it is unsafe, unsupported, "
                    "or asks for unauthorized access."
                ),
            )

        if route == RouteType.CLARIFICATION:
            return QuestionResponse(
                conversation_id=conversation_id,
                route=route,
                answer=(
                    "Please clarify the product, geography, period, or document "
                    "focus so I can run a precise analysis."
                ),
            )

        if route == RouteType.DOCUMENT:
            answer, evidence = self.rag.answer(
                tenant_id=tenant_id,
                question=question,
                category=category,
            )
            return QuestionResponse(
                conversation_id=conversation_id,
                route=route,
                answer=answer,
                citations=evidence.citations,
                evidence_notes=(
                    ["Insufficient document evidence"] if evidence.insufficient else []
                ),
            )

        if route == RouteType.ANALYTICS:
            try:
                result = self.analytics.infer_and_run(
                    tenant_id=tenant_id,
                    question=question,
                )
            except AnalyticsValidationError as exc:
                return QuestionResponse(
                    conversation_id=conversation_id,
                    route=RouteType.CLARIFICATION,
                    answer=str(exc),
                )
            return QuestionResponse(
                conversation_id=conversation_id,
                route=route,
                answer=result.answer,
                analytics=result.evidence,
            )

        # combined
        partial: dict[str, str] = {}
        citations = []
        analytics = None
        hypotheses: list[str] = []
        answer_parts: list[str] = []

        try:
            result = self.analytics.infer_and_run(
                tenant_id=tenant_id,
                question=question,
            )
            analytics = result.evidence
            answer_parts.append(f"Measured performance: {result.answer}")
        except Exception as exc:  # noqa: BLE001
            partial["analytics"] = str(exc)

        try:
            doc_answer, evidence = self.rag.answer(
                tenant_id=tenant_id,
                question=question,
                category=category,
            )
            citations = evidence.citations
            if evidence.insufficient:
                partial["documents"] = "insufficient evidence"
            else:
                answer_parts.append(f"Document-supported findings: {doc_answer}")
                hypotheses.append(
                    "Further investigation may be needed to confirm causal links "
                    "between sales variance and qualitative market factors."
                )
        except Exception as exc:  # noqa: BLE001
            partial["documents"] = str(exc)

        if not answer_parts:
            answer = "Unable to complete the combined analysis."
        else:
            answer = "\n\n".join(answer_parts)
            if hypotheses:
                answer += "\n\nHypotheses: " + " ".join(hypotheses)

        return QuestionResponse(
            conversation_id=conversation_id,
            route=route,
            answer=answer,
            citations=citations,
            analytics=analytics,
            hypotheses=hypotheses,
            evidence_notes=[
                "Combined answers separate measured facts, cited claims, and hypotheses."
            ],
            partial_failure=partial or None,
        )
