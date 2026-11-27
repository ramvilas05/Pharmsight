from app.services.document_ingestion.chunking import chunk_text


def test_chunk_text_preserves_offsets_and_overlap():
    text = ("alpha " * 40) + ("\nbeta " * 40)
    chunks = chunk_text(text, chunk_size=80, chunk_overlap=20)
    assert len(chunks) >= 2
    assert chunks[0].ordinal == 0
    assert chunks[0].start_offset == 0
    assert chunks[0].end_offset > chunks[0].start_offset
    assert chunks[1].start_offset < chunks[0].end_offset
