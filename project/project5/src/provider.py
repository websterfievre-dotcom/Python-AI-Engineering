"""OpenAI Responses API adapter and an explicit offline fixture."""
import json
import socket
from dataclasses import dataclass
from urllib.error import HTTPError, URLError
from urllib.request import HTTPRedirectHandler, Request, build_opener

from .metrics import Usage
from .schema import SCHEMA

URL = "https://api.openai.com/v1/responses"
MAX_OUTPUT_TOKENS = 350


class ProviderError(Exception):
    """A safe status code, never an upstream response body."""


class _NoRedirect(HTTPRedirectHandler):
    def redirect_request(self, req, fp, code, msg, headers, newurl):
        # Do not forward the Authorization header to a different endpoint.
        return None


@dataclass(frozen=True)
class ProviderResult:
    output: str
    usage: Usage | None
    status: str = "ok"


def parse_response(body: dict) -> ProviderResult:
    usage = Usage.from_api(body.get("usage"))
    if body.get("status") != "completed":
        return ProviderResult("", usage, "model_incomplete")
    texts = []
    for item in body.get("output") or []:
        if not isinstance(item, dict) or item.get("type") != "message":
            continue
        for part in item.get("content") or []:
            if not isinstance(part, dict):
                continue
            if part.get("type") == "refusal":
                return ProviderResult("", usage, "model_refused")
            if part.get("type") == "output_text" and isinstance(part.get("text"), str):
                texts.append(part["text"])
    return ProviderResult("".join(texts), usage)


def call_openai(prompt: str, question: str, *, api_key: str, model: str) -> ProviderResult:
    body = {
        "model": model,
        "instructions": prompt,
        "input": [{"role": "user", "content": [{"type": "input_text", "text": question}]}],
        "text": {"format": {"type": "json_schema", "name": "support_answer",
                            "strict": True, "schema": SCHEMA}},
        "max_output_tokens": MAX_OUTPUT_TOKENS,
        "store": False,
    }
    request = Request(URL, data=json.dumps(body).encode("utf-8"), method="POST",
                      headers={"Authorization": f"Bearer {api_key}",
                               "Content-Type": "application/json"})
    try:
        with build_opener(_NoRedirect()).open(request, timeout=25) as response:
            raw = json.loads(response.read(512 * 1024))
        if not isinstance(raw, dict):
            raise ProviderError("invalid_provider_response")
        return parse_response(raw)
    except HTTPError as exc:
        raise ProviderError(f"http_{exc.code}") from None
    except (URLError, socket.timeout, OSError):
        raise ProviderError("network_error") from None
    except (ValueError, TypeError, UnicodeError):
        raise ProviderError("invalid_provider_response") from None


def offline_fixture(_prompt: str, _question: str) -> ProviderResult:
    """Fixed example, not a model or an answer to arbitrary questions."""
    return ProviderResult(json.dumps({
        "answer": "Usa la recuperación de cuenta desde la pantalla de acceso y revisa tu correo.",
        "confidence": 0.9,
        "actions": ["Solicitar un enlace de recuperación", "Revisar la carpeta de spam"],
    }), Usage(prompt=250, completion=42, total=292))
