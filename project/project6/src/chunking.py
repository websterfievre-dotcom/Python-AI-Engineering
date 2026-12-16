"""Lossless section-first chunking with explicit token bounds."""
from dataclasses import dataclass
from functools import lru_cache
from pathlib import Path
import re

import tiktoken

MIN_TOKENS = 50
MAX_TOKENS = 500
TARGET_TOKENS = 350
MIN_CHUNKS = 20


@dataclass(frozen=True)
class Chunk:
    id: str
    text: str
    tokens: int
    title: str


@lru_cache(maxsize=1)
def _encoding():
    return tiktoken.get_encoding("cl100k_base")


def token_count(text: str) -> int:
    return len(_encoding().encode_ordinary(text))


def read_document(path: Path) -> str:
    return path.read_text(encoding="utf-8-sig")


def _cut_at_tokens(text: str, target: int) -> int:
    encoding = _encoding()
    tokens = encoding.encode_ordinary(text)
    _, offsets = encoding.decode_with_offsets(tokens)
    cut = offsets[target]
    # Prefer a nearby word boundary; never discard a character.
    for pos in range(cut - 1, max(0, cut - 80), -1):
        if text[pos].isspace():
            return pos + 1
    return cut


def _sized_parts(section: str):
    while token_count(section) > MAX_TOKENS:
        cut = _cut_at_tokens(section, TARGET_TOKENS)
        yield section[:cut]
        section = section[cut:]
    if section:
        yield section


def _merge_small(parts) -> list[str]:
    result, pending = [], ""
    for piece in parts:
        pending += piece
        if token_count(pending) >= MIN_TOKENS:
            result.extend(_sized_parts(pending))
            pending = ""
    if pending:
        if not result:
            return [pending]
        combined = result.pop() + pending
        count = token_count(combined)
        if count <= MAX_TOKENS:
            result.append(combined)
        else:
            cut = _cut_at_tokens(combined, count // 2)
            result.extend((combined[:cut], combined[cut:]))
    return result


def _title(text: str) -> str:
    heading = re.search(r"(?m)^##[ \t]+([^\n]+)", text)
    return heading.group(1).strip() if heading else next(
        (line.strip()[:100] for line in text.splitlines() if line.strip()), "Sin título"
    )


def chunk_document(document: str) -> list[Chunk]:
    sections = re.split(r"(?m)(?=^##[ \t]+)", document)
    # A second merge pass handles a short tail created by splitting a long section.
    parts = _merge_small(_merge_small(piece for section in sections for piece in _sized_parts(section)))
    chunks = [Chunk(f"faq-{i:03}", text, token_count(text), _title(text))
              for i, text in enumerate(parts, start=1)]
    if "".join(chunk.text for chunk in chunks) != document:
        raise ValueError("El chunking no conservó el documento.")
    if any(not MIN_TOKENS <= c.tokens <= MAX_TOKENS for c in chunks):
        raise ValueError("No se pudo segmentar el texto dentro de 50–500 tokens.")
    return chunks
