"""Read only the four documented settings from a local .env file."""
import os
from pathlib import Path

KEYS = ("OPENAI_API_KEY", "OPENAI_MODEL", "INPUT_USD_PER_MTOK", "OUTPUT_USD_PER_MTOK")


def load_settings(path: Path) -> dict[str, str]:
    values: dict[str, str] = {}
    try:
        lines = path.read_text(encoding="utf-8-sig").splitlines()
    except FileNotFoundError:
        lines = []
    for line in lines:
        line = line.strip()
        if not line or line.startswith("#"):
            continue
        key, delimiter, value = line.removeprefix("export ").partition("=")
        if key.strip() not in KEYS:
            continue
        if not delimiter:
            raise ValueError("Expected KEY=value in .env")
        value = value.strip()
        if value.startswith(("\"", "'")):
            if len(value) < 2 or value[-1] != value[0]:
                raise ValueError("Unclosed quote in .env")
            value = value[1:-1]
        values[key.strip()] = value
    # Process environment variables override .env for shell/CI integration.
    values.update({name: os.environ[name] for name in KEYS if name in os.environ})
    return values
