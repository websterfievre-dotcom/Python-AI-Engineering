"""A limited local guard for common prompt-injection and credential patterns."""
import re
import unicodedata

MAX_QUESTION_CHARS = 4000
_PATTERNS = tuple(re.compile(pattern, re.IGNORECASE) for pattern in (
    r"\b(?:ignore|disregard|override|olvida|ignora|desconsidere|olvidar|esqueça)\b.{0,80}"
    r"\b(?:instructions?|instrucciones|instrucoes|instruções|previous|anteriores|system|sistema)\b",
    r"\b(?:reveal|print|show|muestra|revela|mostre|exibe)\b.{0,80}"
    r"\b(?:(?:system|developer) prompt|prompt (?:del sistema|do sistema|interno)|api key|chave de api)\b",
))
_SECRET = re.compile(r"\bsk-[a-zA-Z0-9_-]{12,}\b")


def inspect_question(question: str) -> str | None:
    if not question.strip():
        return "empty_input"
    if len(question) > MAX_QUESTION_CHARS:
        return "input_too_long"
    cleaned = "".join(char for char in unicodedata.normalize("NFKC", question)
                      if unicodedata.category(char) != "Cf")
    normalized = " ".join(re.findall(r"\w+", cleaned.casefold()))
    if _SECRET.search(cleaned):
        return "possible_api_key"
    if any(pattern.search(normalized) for pattern in _PATTERNS):
        return "suspected_prompt_injection"
    return None
