from dataclasses import dataclass


@dataclass(frozen=True)
class TextChunk:
    ordinal: int
    content: str
    start_offset: int
    end_offset: int


def chunk_text(text: str, *, chunk_size: int, chunk_overlap: int) -> list[TextChunk]:
    cleaned = text.strip()
    if not cleaned:
        return []

    if chunk_overlap >= chunk_size:
        raise ValueError("chunk_overlap must be smaller than chunk_size")

    chunks: list[TextChunk] = []
    start = 0
    ordinal = 0
    length = len(cleaned)

    while start < length:
        end = min(start + chunk_size, length)
        if end < length:
            split_at = cleaned.rfind("\n", start, end)
            if split_at <= start + chunk_size // 3:
                split_at = cleaned.rfind(" ", start, end)
            if split_at > start:
                end = split_at

        content = cleaned[start:end].strip()
        if content:
            chunks.append(
                TextChunk(
                    ordinal=ordinal,
                    content=content,
                    start_offset=start,
                    end_offset=end,
                )
            )
            ordinal += 1

        if end >= length:
            break
        start = max(end - chunk_overlap, start + 1)

    return chunks
