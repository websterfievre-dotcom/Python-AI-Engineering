"""Create local config and keep secrets out of the repository."""
import os
from pathlib import Path

from dotenv import load_dotenv

ROOT = Path(__file__).resolve().parents[1]


def ensure_env(root: Path = ROOT) -> Path:
    target = root / ".env"
    if not target.exists():
        template = (root / ".env.example").read_bytes()
        try:
            with target.open("xb") as stream:
                stream.write(template)
        except FileExistsError:
            pass  # Another startup created it first. Never overwrite.
    return target


def settings() -> tuple[str, str, str]:
    load_dotenv(ensure_env(), override=False)
    mode = os.getenv("TRIAGE_MODE", "demo").strip().lower()
    if mode not in {"demo", "openai"}:
        raise ValueError("TRIAGE_MODE precisa ser demo ou openai.")
    return mode, os.getenv("OPENAI_MODEL", "gpt-5.4-mini"), os.getenv("OPENAI_API_KEY", "")


if __name__ == "__main__":
    ensure_env()
    print(".env pronto. Valores existentes não foram alterados.")
