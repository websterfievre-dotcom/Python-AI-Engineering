"""Live API client and deterministic demo embeddings."""
import hashlib
import json
import re
import unicodedata
from urllib.error import HTTPError, URLError
from urllib.request import HTTPRedirectHandler, Request, build_opener

DEMO_MODEL = "demo-hash-1024"
_STOP = set(("a al con de del el en es la las lo los me mi mis no o para por que se si "
             "su sus un una y ya puedo como un que tengo hacer hay cual cuando donde").split())


class APIError(Exception):
    pass


class _NoRedirect(HTTPRedirectHandler):
    def redirect_request(self, req, fp, code, msg, headers, newurl):
        return None


def keywords(text: str) -> list[str]:
    text = "".join(char for char in unicodedata.normalize("NFKD", text.casefold())
                   if not unicodedata.combining(char))
    return [word for word in re.findall(r"[a-z0-9]+", text) if word not in _STOP and len(word) > 1]


def demo_embeddings(texts: list[str]) -> list[list[float]]:
    """Vocabulary hashing for tests; not a trained semantic model."""
    vectors = []
    for text in texts:
        vector = [0.0] * 1024
        for word in keywords(text):
            index = int.from_bytes(hashlib.blake2b(word.encode(), digest_size=4).digest(), "big") % 1024
            vector[index] += 1
        vectors.append(vector)
    return vectors


class OpenAI:
    def __init__(self, api_key: str) -> None:
        self.api_key = api_key.strip()
        if not self.api_key:
            raise APIError("Falta OPENAI_API_KEY. Configura .env o usa --demo.")

    def _post(self, endpoint: str, body: dict) -> dict:
        request = Request(
            f"https://api.openai.com/v1/{endpoint}",
            data=json.dumps(body, ensure_ascii=False).encode("utf-8"),
            headers={"Authorization": f"Bearer {self.api_key}", "Content-Type": "application/json"},
            method="POST",
        )
        try:
            with build_opener(_NoRedirect()).open(request, timeout=60) as response:
                payload = json.loads(response.read(32 * 1024 * 1024))
        except HTTPError as exc:
            raise APIError(f"OpenAI respondió HTTP {exc.code}. Revisa acceso, cuota o clave.") from None
        except (URLError, OSError, ValueError):
            raise APIError("No se pudo procesar la respuesta de OpenAI.") from None
        if not isinstance(payload, dict):
            raise APIError("Respuesta inesperada de OpenAI.")
        return payload

    def embed(self, model: str, texts: list[str]) -> list[list[float]]:
        vectors = []
        for start in range(0, len(texts), 64):
            batch = texts[start:start + 64]
            body = self._post("embeddings", {
                "model": model, "input": batch, "encoding_format": "float",
            })
            try:
                rows = sorted(body["data"], key=lambda row: row["index"])
                if [row["index"] for row in rows] != list(range(len(batch))):
                    raise ValueError
                vectors.extend(row["embedding"] for row in rows)
            except (KeyError, TypeError, ValueError):
                raise APIError("Los embeddings no corresponden al lote enviado.") from None
        return vectors

    def structured(self, model: str, instructions: str, payload: dict, name: str, schema: dict) -> dict:
        body = self._post("responses", {
            "model": model, "instructions": instructions, "input": json.dumps(payload, ensure_ascii=False),
            "store": False, "max_output_tokens": 700,
            "text": {"format": {"type": "json_schema", "name": name, "strict": True, "schema": schema}},
        })
        if body.get("status") != "completed":
            raise APIError("El modelo no completó la respuesta.")
        try:
            parts = [part for item in body["output"] if item.get("type") == "message"
                     for part in item.get("content", [])]
            if any(part.get("type") == "refusal" for part in parts):
                raise APIError("El modelo rechazó la consulta.")
            result = json.loads("".join(part["text"] for part in parts if part.get("type") == "output_text"))
        except (KeyError, TypeError, ValueError):
            raise APIError("El modelo no devolvió JSON válido.") from None
        if not isinstance(result, dict):
            raise APIError("El modelo no devolvió un objeto JSON.")
        return result
