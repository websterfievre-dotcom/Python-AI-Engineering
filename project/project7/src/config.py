from pathlib import Path
from os import getenv
from urllib.parse import urlparse

from dotenv import load_dotenv
from langfuse import Langfuse
from langfuse.langchain import CallbackHandler

ROOT = Path(__file__).resolve().parents[1]
CHAT_MODEL = "gpt-5.4-mini-2026-03-17"
EMBED_MODEL = "text-embedding-3-small"


def configure() -> None:
    load_dotenv(ROOT / ".env", override=False, encoding="utf-8-sig")


def trace_config(enabled: bool):
    if not enabled:
        return None, {"tags": ["project7", "offline"]}
    public, secret = getenv("LANGFUSE_PUBLIC_KEY"), getenv("LANGFUSE_SECRET_KEY")
    if not public or not secret:
        raise ValueError("Preencha LANGFUSE_PUBLIC_KEY e LANGFUSE_SECRET_KEY no .env.")
    host = getenv("LANGFUSE_BASE_URL") or getenv("LANGFUSE_HOST") or "https://cloud.langfuse.com"
    url = urlparse(host)
    if url.scheme != "https" or not url.hostname or url.username or url.password:
        raise ValueError("Use a URL HTTPS do seu projeto Langfuse, sem usuário ou senha.")
    client = Langfuse(public_key=public, secret_key=secret, base_url=host, environment="project7-study",
                      sample_rate=1.0)
    if not client.auth_check():
        raise ValueError("Langfuse não autenticou. Confira as chaves e a região no .env.")
    return client, {"callbacks": [CallbackHandler(public_key=public, update_trace=True)],
                    "tags": ["project7", "routing-rag"]}
