"""Run three labeled retrieval cases and write examples plus precision."""
import argparse
import json
from pathlib import Path
import sys

from .config import DEFAULT_INDEX, DEMO_INDEX, ROOT
from .provider import APIError
from .query import query_index

CASES = ROOT / "tests" / "retrieval_cases.json"


def measure(cases: list[dict], path: Path, demo: bool) -> tuple[list[dict], dict]:
    examples, rows = [], []
    for case in cases:
        result = query_index(case["question"], path, demo=demo)
        examples.append(result)
        ids = [chunk["id"] for chunk in result["chunks_related"]]
        relevant = sum(item in case["relevant_ids"] for item in ids)
        rows.append({"question_type": case["type"], "retrieved_ids": ids,
                     "relevant": relevant, "retrieved": len(ids)})
    found = sum(row["relevant"] for row in rows)
    delivered = sum(row["retrieved"] for row in rows)
    valid = sum(2 <= row["retrieved"] <= 5 for row in rows)
    return examples, {"mode": "demo" if demo else "openai", "queries": len(rows),
                      "relevant_chunks": found, "returned_chunks": delivered,
                      "precision": round(found / delivered, 4) if delivered else 0,
                      "queries_returning_2_to_5": valid, "details": rows}


def _write(path: Path, value) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(value, ensure_ascii=False, indent=2, allow_nan=False) + "\n", encoding="utf-8")


def main(argv=None) -> int:
    parser = argparse.ArgumentParser(description="Measure precision against three labeled questions.")
    parser.add_argument("--demo", action="store_true")
    parser.add_argument("--index", type=Path)
    parser.add_argument("--examples", type=Path, default=ROOT / "outputs" / "local_queries.json")
    parser.add_argument("--metrics", type=Path, default=ROOT / "outputs" / "local_retrieval_metrics.json")
    args = parser.parse_args(argv)
    try:
        cases = json.loads(CASES.read_text(encoding="utf-8"))
        path = args.index or (DEMO_INDEX if args.demo else DEFAULT_INDEX)
        output, metrics = measure(cases, path, args.demo)
        _write(args.examples, output)
        _write(args.metrics, metrics)
        print(json.dumps(metrics, indent=2))
        return 0 if metrics["precision"] >= 0.8 and metrics["queries_returning_2_to_5"] == len(cases) else 1
    except (OSError, AttributeError, KeyError, TypeError, ValueError, APIError) as exc:
        print(f"Error de evaluación: {exc}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
