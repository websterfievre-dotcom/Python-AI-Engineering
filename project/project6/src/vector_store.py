"""Small JSON vector store and exact cosine k-nearest neighbors."""
from dataclasses import asdict, dataclass
import json
import math
import os
from pathlib import Path
from tempfile import NamedTemporaryFile

from .chunking import Chunk


def normalize(vector: list[float]) -> list[float]:
    if not vector or any(type(v) not in (int, float) or not math.isfinite(v) for v in vector):
        raise ValueError("Vector vacío o inválido.")
    norm = math.hypot(*vector)
    return [v / norm for v in vector] if norm else [0.0 for _ in vector]


@dataclass(frozen=True)
class Entry:
    chunk: Chunk
    vector: list[float]


@dataclass(frozen=True)
class Match:
    chunk: Chunk
    similarity: float

    def to_dict(self) -> dict:
        return {**asdict(self.chunk), "similarity": round(self.similarity, 6)}


@dataclass(frozen=True)
class VectorIndex:
    backend: str
    embedding_model: str
    source_sha256: str
    entries: list[Entry]

    def __post_init__(self):
        dimensions = {len(entry.vector) for entry in self.entries}
        if len(dimensions) != 1 or 0 in dimensions:
            raise ValueError("El índice debe tener vectores de una dimensión consistente.")
        if len({entry.chunk.id for entry in self.entries}) != len(self.entries):
            raise ValueError("El índice contiene IDs duplicados.")

    def search(self, query_vector: list[float], top_k: int) -> list[Match]:
        if not 2 <= top_k <= 5:
            raise ValueError("top-k debe estar entre 2 y 5.")
        vector = normalize(query_vector)
        if len(vector) != len(self.entries[0].vector):
            raise ValueError("La dimensión de la consulta no coincide con la del índice.")
        # Unit vectors: dot product equals cosine similarity, no ANN approximation.
        matches = [Match(e.chunk, math.fsum(a * b for a, b in zip(vector, e.vector)))
                   for e in self.entries]
        return sorted(matches, key=lambda item: (-item.similarity, item.chunk.id))[:top_k]


def save_index(index: VectorIndex, path: Path) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    temporary: Path | None = None
    try:
        with NamedTemporaryFile("w", encoding="utf-8", delete=False, dir=path.parent) as handle:
            temporary = Path(handle.name)
            json.dump({"version": 1, **asdict(index)}, handle, ensure_ascii=False, allow_nan=False)
        os.replace(temporary, path)
    finally:
        if temporary is not None:
            temporary.unlink(missing_ok=True)


def load_index(path: Path) -> VectorIndex:
    body = json.loads(path.read_text(encoding="utf-8"))
    if body.get("version") != 1:
        raise ValueError("Formato de índice desconocido. Reconstruye el índice.")
    entries = [Entry(Chunk(**record["chunk"]), normalize(record["vector"]))
               for record in body["entries"]]
    return VectorIndex(body["backend"], body["embedding_model"], body["source_sha256"], entries)
