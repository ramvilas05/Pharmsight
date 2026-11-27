SUPPORTED_MIME_TYPES = {
    "text/plain": ".txt",
    "text/markdown": ".md",
    "application/pdf": ".pdf",
}

SUPPORTED_EXTENSIONS = {".txt", ".md", ".pdf", ".markdown"}


class UnsupportedDocumentError(ValueError):
    pass


def extract_text(*, filename: str, mime_type: str, payload: bytes) -> str:
    extension = _extension(filename)
    normalized_mime = mime_type.split(";")[0].strip().lower()

    if extension not in SUPPORTED_EXTENSIONS and normalized_mime not in SUPPORTED_MIME_TYPES:
        raise UnsupportedDocumentError(
            f"Unsupported document type: {mime_type or extension}"
        )

    if extension == ".pdf" or normalized_mime == "application/pdf":
        return _extract_pdf(payload)

    try:
        return payload.decode("utf-8")
    except UnicodeDecodeError as exc:
        raise UnsupportedDocumentError("Text document must be UTF-8 encoded") from exc


def _extension(filename: str) -> str:
    if "." not in filename:
        return ""
    return "." + filename.rsplit(".", 1)[-1].lower()


def _extract_pdf(payload: bytes) -> str:
    # Minimal PDF text extraction without heavy dependencies: pull printable
    # literal strings from content streams. Sufficient for synthetic MVP PDFs.
    text_parts: list[str] = []
    data = payload.decode("latin-1", errors="ignore")
    cursor = 0
    while True:
        start = data.find("(", cursor)
        if start < 0:
            break
        end = data.find(")", start + 1)
        if end < 0:
            break
        chunk = data[start + 1 : end]
        if chunk and all(32 <= ord(ch) < 127 or ch in "\n\r\t" for ch in chunk):
            text_parts.append(chunk)
        cursor = end + 1
    text = "\n".join(text_parts).strip()
    if not text:
        raise UnsupportedDocumentError("Unable to extract text from PDF")
    return text
