"""Private local configuration. Environment variables override .env."""
import os
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
DEFAULT_DOCUMENT = ROOT / "data" / "faq_document.txt"
DEFAULT_INDEX = ROOT / "data" / "vector_index.json"
DEMO_INDEX = ROOT / "data" / "demo_index.json"
EMBEDDING_MODEL = "text-embedding-3-small"
CHAT_MODEL = "gpt-5.4-mini-2026-03-17"
ENV_KEYS = {"OPENAI_API_KEY", "EMBEDDING_MODEL", "CHAT_MODEL"}


def settings() -> dict[str, str]:
    config = {"EMBEDDING_MODEL": EMBEDDING_MODEL, "CHAT_MODEL": CHAT_MODEL}
    env_file = ROOT / ".env"
    if env_file.is_file():
        for line in env_file.read_text(encoding="utf-8-sig").splitlines():
            key, sep, value = line.strip().partition("=")
            if sep and key.strip() in ENV_KEYS:
                value = value.strip()
                if len(value) >= 2 and value[0] == value[-1] and value[0] in "\"'":
                    value = value[1:-1]
                config[key.strip()] = value
    config.update({name: os.environ[name] for name in ENV_KEYS if name in os.environ})
    return config
