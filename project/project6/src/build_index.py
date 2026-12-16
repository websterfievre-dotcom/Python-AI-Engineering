"""Build and persist an index: python -m src.build_index."""
import argparse
import hashlib
from pathlib import Path
import sys

from .chunking import MIN_CHUNKS, chunk_document, read_document
from .config import DEFAULT_DOCUMENT, DEFAULT_INDEX, DEMO_INDEX, settings
from .provider import APIError, DEMO_MODEL, OpenAI, demo_embeddings
from .vector_store import Entry, VectorIndex, normalize, save_index


def build_index(document: Path, embed, *, backend: str, embedding_model: str) -> VectorIndex:
    text = read_document(document)
    chunks = chunk_document(text)
    if len({chunk.text.strip() for chunk in chunks}) < MIN_CHUNKS:
        raise ValueError(f"Se necesitan al menos {MIN_CHUNKS} chunks distintos.")
    vectors = embed([chunk.text for chunk in chunks])
    if len(vectors) != len(chunks):
        raise ValueError("Cada chunk debe tener exactamente un embedding.")
    entries = [Entry(chunk, normalize(vector)) for chunk, vector in zip(chunks, vectors)]
    if any(not any(entry.vector) for entry in entries):
        raise ValueError("Un chunk produjo un vector vacío.")
    return VectorIndex(backend, embedding_model, hashlib.sha256(text.encode()).hexdigest(), entries)


def main(argv=None) -> int:
    parser = argparse.ArgumentParser(description="Construir el índice vectorial de las FAQs.")
    parser.add_argument("--document", type=Path, default=DEFAULT_DOCUMENT)
    parser.add_argument("--index", type=Path)
    parser.add_argument("--demo", action="store_true")
    args = parser.parse_args(argv)
    try:
        if args.demo:
            index = build_index(args.document, demo_embeddings, backend="demo", embedding_model=DEMO_MODEL)
        else:
            config = settings()
            model = config["EMBEDDING_MODEL"]
            api = OpenAI(config.get("OPENAI_API_KEY", ""))
            index = build_index(args.document, lambda texts: api.embed(model, texts),
                                backend="openai", embedding_model=model)
        path = args.index or (DEMO_INDEX if args.demo else DEFAULT_INDEX)
        save_index(index, path)
        print(f"{len(index.entries)} chunks y {len(index.entries)} embeddings guardados en {path}",
              file=sys.stderr)
        return 0
    except (OSError, ValueError, APIError) as exc:
        print(f"Error de indexación: {exc}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
