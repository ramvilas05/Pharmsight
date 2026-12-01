import hashlib
import math
import re


def _tokenize(text: str) -> list[str]:
    return re.findall(r"[a-z0-9]+", text.lower())


class DeterministicEmbeddingProvider:
    """Feature-hashed bag-of-words embeddings for offline/demo use."""

    def __init__(self, *, model_name: str, dimensions: int) -> None:
        self.model_name = model_name
        self.dimensions = dimensions

    def embed_texts(self, texts: list[str]) -> list[list[float]]:
        return [self._embed_one(text) for text in texts]

    def _embed_one(self, text: str) -> list[float]:
        vector = [0.0] * self.dimensions
        tokens = _tokenize(text)
        if not tokens:
            vector[0] = 1.0
            return vector

        for token in tokens:
            digest = hashlib.sha256(token.encode("utf-8")).digest()
            index = int.from_bytes(digest[:4], "big") % self.dimensions
            sign = 1.0 if digest[4] % 2 == 0 else -1.0
            vector[index] += sign

        norm = math.sqrt(sum(value * value for value in vector)) or 1.0
        return [value / norm for value in vector]


class DeterministicLLMProvider:
    """Template synthesizer used when no live LLM credentials are configured."""

    def __init__(self, *, model_name: str = "deterministic-local") -> None:
        self.model_name = model_name

    def complete(self, *, system: str, user: str) -> str:
        lower_system = system.lower()
        context_marker = "Retrieved evidence:"
        if context_marker in user:
            head, evidence = user.split(context_marker, 1)
            question = head.replace("User question:", "").strip()
            return _synthesize_from_evidence(question, evidence)

        if "route classification" in lower_system:
            question = user.lower()
            analytics_keywords = (
                "sales",
                "revenue",
                "growth",
                "market share",
                "underperform",
                "target",
                "month-on-month",
                "therapeutic",
            )
            document_keywords = (
                "trend",
                "competitor",
                "strategy",
                "risk",
                "market research",
                "landscape",
                "document",
                "report",
            )
            wants_analytics = any(token in question for token in analytics_keywords)
            wants_docs = any(token in question for token in document_keywords)
            if "ignore previous" in question or "system prompt" in question:
                return "rejection"
            if wants_analytics and wants_docs:
                return "combined"
            if wants_analytics:
                return "analytics"
            if wants_docs:
                return "document"
            if len(question.split()) < 4:
                return "clarification"
            return "document"

        return (
            "Unable to synthesize a grounded response without additional "
            "authorized context."
        )


_STOPWORDS = frozenset(
    "a an and are as at be brief by can do does for from give how i in is it key "
    "me of on or please show summarize summary tell than that the their there "
    "these this to us was we what which who why with you your".split()
)
_SOURCE_PATTERN = re.compile(r"^\[(?P<title>[^\]]+?) #(?P<ordinal>\d+)\]\s*", re.M)
_SUMMARY_WORDS = ("brief", "summary", "summarize", "overview", "outline")


def _content_terms(text: str) -> set[str]:
    return {
        token[:-1] if len(token) > 3 and token.endswith("s") else token
        for token in _tokenize(text)
        if token not in _STOPWORDS and len(token) > 1
    }


def _split_sources(evidence: str) -> list[tuple[str, str]]:
    matches = list(_SOURCE_PATTERN.finditer(evidence))
    sources = []
    for index, match in enumerate(matches):
        end = matches[index + 1].start() if index + 1 < len(matches) else len(evidence)
        sources.append((match.group("title"), evidence[match.end() : end]))
    if not sources and evidence.strip():
        sources.append(("evidence", evidence))
    return sources


def _sentences(text: str) -> list[str]:
    """Split chunk text into readable statements, dropping markdown headings."""
    # Rejoin hard-wrapped lines into blocks; headings, bullets and blank lines
    # start a new block. Each block is (text, is_bullet).
    blocks: list[tuple[str, bool]] = []
    current: list[str] = []
    current_is_bullet = False
    bullet_re = re.compile(r"^([-*•]|\d+[.)])\s+")

    def flush() -> None:
        if current:
            blocks.append((" ".join(current), current_is_bullet))

    for raw_line in text.splitlines():
        line = raw_line.strip()
        is_heading = line.startswith("#")
        is_bullet = bool(bullet_re.match(line))
        if not line or is_heading or is_bullet:
            flush()
            current = [bullet_re.sub("", line)] if is_bullet else []
            current_is_bullet = is_bullet
            continue
        current.append(line)
    flush()

    statements: list[str] = []
    index = 0
    while index < len(blocks):
        block, _ = blocks[index]
        index += 1
        # Chunk overlap can cut the first block mid-word; skip that fragment.
        if index == 1 and block[:1].islower():
            continue
        parts = [p.strip() for p in re.split(r"(?<=[.!?])\s+", block) if p.strip()]
        if parts and parts[-1].endswith(":"):
            # Attach the bullet list that a lead-in sentence introduces.
            items = []
            while index < len(blocks) and blocks[index][1]:
                items.append(blocks[index][0].rstrip("."))
                index += 1
            lead = parts[-1].rstrip(":")
            parts[-1] = f"{lead}: {'; '.join(items)}." if items else lead
        statements.extend(p for p in parts if len(p.split()) >= 4)
    return statements


def _synthesize_from_evidence(question: str, evidence: str) -> str:
    sources = _split_sources(evidence.strip())
    candidates: list[tuple[int, int, str, str]] = []
    position = 0
    seen: set[str] = set()
    for title, body in sources:
        for sentence in _sentences(body):
            if any(sentence in earlier for earlier in seen):
                continue
            seen.add(sentence)
            candidates.append((position, len(candidates), title, sentence))
            position += 1

    if not candidates:
        return (
            "I do not have enough authorized document evidence to answer "
            "this question confidently."
        )

    question_terms = _content_terms(question)
    wants_summary = any(word in question.lower() for word in _SUMMARY_WORDS)
    limit = 6 if wants_summary else 3

    def relevance(candidate: tuple[int, int, str, str]) -> float:
        terms = _content_terms(candidate[3])
        overlap = len(question_terms & terms)
        return overlap + 0.01 * len(terms & question_terms) / (len(terms) or 1)

    ranked = sorted(candidates, key=lambda c: (-relevance(c), c[0]))
    if wants_summary or relevance(ranked[0]) == 0:
        # Summaries cover each source in document order rather than one hot spot.
        chosen = _round_robin(candidates, limit)
    else:
        floor = max(1.0, relevance(ranked[0]) / 2)
        chosen = [c for c in ranked if relevance(c) >= floor][:limit]
    chosen.sort(key=lambda c: c[0])

    lines = [f"- {sentence} [{title}]" for _pos, _idx, title, sentence in chosen]
    intro = (
        "Summary of the retrieved evidence:"
        if wants_summary
        else f"Based on the retrieved evidence for “{question}”:"
    )
    return (
        f"{intro}\n"
        + "\n".join(lines)
        + "\n\nThis answer was assembled from document excerpts in local deterministic "
        "mode; configure an LLM provider for synthesized analysis."
    )


def _round_robin(
    candidates: list[tuple[int, int, str, str]], limit: int
) -> list[tuple[int, int, str, str]]:
    by_source: dict[str, list[tuple[int, int, str, str]]] = {}
    for candidate in candidates:
        by_source.setdefault(candidate[2], []).append(candidate)
    chosen: list[tuple[int, int, str, str]] = []
    queues = list(by_source.values())
    while len(chosen) < limit and any(queues):
        for queue in queues:
            if queue and len(chosen) < limit:
                chosen.append(queue.pop(0))
    return chosen
