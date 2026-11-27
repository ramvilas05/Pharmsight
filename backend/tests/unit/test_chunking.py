from app.services.document_ingestion.chunking import chunk_text
from app.services.retrieval.retrieval_service import (
    _has_deterministic_term_overlap,
    _lexical_overlap_score,
)


def test_chunk_text_preserves_offsets_and_overlap():
    text = ("alpha " * 40) + ("\nbeta " * 40)
    chunks = chunk_text(text, chunk_size=80, chunk_overlap=20)
    assert len(chunks) >= 2
    assert chunks[0].ordinal == 0
    assert chunks[0].start_offset == 0
    assert chunks[0].end_offset > chunks[0].start_offset
    assert chunks[1].start_offset < chunks[0].end_offset


def test_deterministic_retrieval_requires_two_term_matches():
    assert _has_deterministic_term_overlap(
        "What are the oncology market trends?",
        "Oncology market trends include targeted therapies.",
    )
    assert not _has_deterministic_term_overlap(
        "Martian crystal therapy on Europa",
        "Cardivastin commercial strategy and market research.",
    )


def test_deterministic_lexical_score_rewards_relevant_terms():
    score = _lexical_overlap_score(
        "oncology market trends",
        "Oncology market trends show targeted therapy growth.",
    )
    assert score > 0.5
