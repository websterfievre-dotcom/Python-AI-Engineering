"""Run with: python src/run_query.py "Your question" (add --demo for offline)."""
import argparse
import csv
import re
import sys
from decimal import Decimal, InvalidOperation
from functools import partial
from pathlib import Path

# Support both documented entry points: direct script and -m src.run_query.
if __package__ in (None, ""):
    sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from src.config import load_settings
from src.core import run_query
from src.display import print_output, render
from src.metrics import DEFAULT_MODEL, DEFAULT_RATES, Rates, append_metrics
from src.provider import call_openai, offline_fixture
from src.safety import MAX_QUESTION_CHARS

ROOT = Path(__file__).resolve().parents[1]


def config_rates(model: str, settings: dict[str, str]) -> Rates:
    price_in = settings.get("INPUT_USD_PER_MTOK")
    price_out = settings.get("OUTPUT_USD_PER_MTOK")
    if price_in is None and price_out is None and model == DEFAULT_MODEL:
        return DEFAULT_RATES
    if not price_in or not price_out:
        raise ValueError("Both pricing variables are required for a custom model")
    return Rates(Decimal(price_in), Decimal(price_out))


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Generate a JSON support response with metrics.")
    parser.add_argument("question", nargs="?", help="Question text; omit to read stdin.")
    parser.add_argument("--demo", action="store_true", help="Offline fixture; never sends a request.")
    parser.add_argument("--human", action="store_true", help="Readable terminal view instead of JSON.")
    parser.add_argument("--metrics", type=Path, default=ROOT / "metrics" / "local_metrics.csv",
                        help="Path of the CSV where each run logs its metrics.")
    args = parser.parse_args(argv)
    question = args.question if args.question is not None else sys.stdin.read(MAX_QUESTION_CHARS + 1)
    prompt = (ROOT / "prompts" / "main_prompt.txt").read_text(encoding="utf-8")
    error = None
    if args.demo:
        model, rates, source, provider = DEFAULT_MODEL, DEFAULT_RATES, "mock", offline_fixture
    else:
        try:
            settings = load_settings(ROOT / ".env")
        except (OSError, ValueError):
            settings = {}
            error = "invalid_env_file"
        model = settings.get("OPENAI_MODEL", DEFAULT_MODEL)
        source = "openai"
        key = settings.get("OPENAI_API_KEY", "").strip()
        if not key and error is None:
            error = "missing_api_key"
        try:
            if not re.fullmatch(r"[a-zA-Z0-9][a-zA-Z0-9_.:-]{0,119}", model):
                raise ValueError("Invalid model identifier")
            rates = config_rates(model, settings)
        except (ValueError, InvalidOperation):
            rates = DEFAULT_RATES
            error = error or "invalid_pricing_or_model"
        provider = partial(call_openai, api_key=key, model=model)
    result = run_query(question, prompt, provider, model=model, rates=rates,
                       source=source, config_error=error)
    try:
        append_metrics(args.metrics, result.metrics)
    except (OSError, csv.Error):
        print("Could not write the metrics CSV.", file=sys.stderr)
        print_output(render(result.to_dict(), human=args.human))
        return 2
    print_output(render(result.to_dict(), human=args.human))
    return 0 if result.metrics.status in ("ok", "blocked") else 1


if __name__ == "__main__":
    raise SystemExit(main())
