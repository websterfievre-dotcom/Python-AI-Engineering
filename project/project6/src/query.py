"""Query the built index: python -m src.query "pregunta"."""
import argparse
from pathlib import Path
import sys

from .config import DEFAULT_INDEX, DEMO_INDEX, settings
from .display import print_output, render_human, to_json
from .provider import APIError, OpenAI, demo_embeddings
from .rag import answer_query, extract_demo, generate_answer
from .vector_store import load_index


def query_index(question: str, path: Path, *, demo=False, top_k=2,
                min_similarity: float | None = None) -> dict:
    index = load_index(path)
    if index.backend != ("demo" if demo else "openai"):
        raise ValueError("El modo de consulta debe coincidir con el modo de indexación.")
    if demo:
        embed, generate, default_similarity = demo_embeddings, extract_demo, 0.13
    else:
        config = settings()
        api = OpenAI(config.get("OPENAI_API_KEY", ""))
        # Reuse the index's embedding model, even if the environment changed.
        embed = lambda texts: api.embed(index.embedding_model, texts)
        generate = lambda question, matches: generate_answer(question, matches, api, config["CHAT_MODEL"])
        default_similarity = 0.30
    cutoff = default_similarity if min_similarity is None else min_similarity
    if not 0 <= cutoff <= 1:
        raise ValueError("La similitud mínima debe estar entre 0 y 1.")
    return answer_query(question, index, embed, generate, top_k=top_k, min_similarity=cutoff)


def main(argv=None) -> int:
    parser = argparse.ArgumentParser(description="Consultar las FAQs y devolver JSON.")
    parser.add_argument("question")
    parser.add_argument("--demo", action="store_true")
    parser.add_argument("--human", action="store_true", help="Mostrar resumen legible en vez de JSON.")
    parser.add_argument("--index", type=Path)
    parser.add_argument("--top-k", type=int, choices=range(2, 6), default=2)
    parser.add_argument("--min-similarity", type=float)
    parser.add_argument("--output", type=Path, help="Guardar una copia en UTF-8.")
    args = parser.parse_args(argv)
    try:
        path = args.index or (DEMO_INDEX if args.demo else DEFAULT_INDEX)
        result = query_index(args.question, path, demo=args.demo, top_k=args.top_k,
                             min_similarity=args.min_similarity)
        output = to_json(result)
        if args.output:
            args.output.parent.mkdir(parents=True, exist_ok=True)
            args.output.write_text(output + "\n", encoding="utf-8")
        print_output(render_human(result) if args.human else output)
        return 0
    except (OSError, AttributeError, KeyError, TypeError, ValueError, APIError) as exc:
        print(f"Error de consulta: {exc}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
