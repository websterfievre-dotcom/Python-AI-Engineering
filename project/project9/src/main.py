"""FastAPI entry point: py -m uvicorn src.main:app"""
from pathlib import Path

from fastapi import FastAPI, HTTPException, Request
from fastapi.responses import FileResponse
from openai import APIConnectionError, APIStatusError, APITimeoutError
from pydantic import ValidationError
from starlette.concurrency import run_in_threadpool

from .config import ROOT, settings
from .triage import (DemoAnalyzer, ExampleOnlyError, EXAMPLES, ImageError, MAX_BYTES,
                     OpenAIAnalyzer, TriageResult, VisionResultError, decide, normalize)

STATIC = Path(__file__).resolve().parent / "static"
FIXTURES = ROOT / "data" / "examples"


def create_app(mode: str, analyzer=None) -> FastAPI:
    app = FastAPI(title="Project 9 | Triagem de documentos", version="1.0")
    # Restrict all cross-origin embedding; no permissive CORS.
    @app.middleware("http")
    async def headers(request, call_next):
        response = await call_next(request)
        response.headers["X-Content-Type-Options"] = "nosniff"
        response.headers["Cache-Control"] = "no-store"
        response.headers["X-Frame-Options"] = "DENY"
        return response

    @app.get("/", include_in_schema=False)
    def index():
        return FileResponse(STATIC / "index.html")

    @app.get("/app.js", include_in_schema=False)
    def script():
        return FileResponse(STATIC / "app.js", media_type="text/javascript")

    @app.get("/style.css", include_in_schema=False)
    def styles():
        return FileResponse(STATIC / "style.css", media_type="text/css")

    @app.get("/examples/{example}", include_in_schema=False)
    def example_file(example: str):
        if example not in EXAMPLES:
            raise HTTPException(404, "Exemplo não encontrado.")
        return FileResponse(FIXTURES / EXAMPLES[example][0], media_type="image/png")

    @app.get("/api/status")
    def status():
        return {"mode": mode, "configured": analyzer is not None}

    @app.post("/api/triage", response_model=TriageResult, openapi_extra={
        "requestBody": {"required": True, "content": {
            kind: {"schema": {"type": "string", "format": "binary"}}
            for kind in ("image/png", "image/jpeg")
        }}
    })
    async def triage(request: Request):
        # The browser or curl sends a raw image, not form fields. Stop before storing
        # more than the allowed number of bytes, even without Content-Length.
        kind = request.headers.get("content-type", "").partition(";")[0].lower().strip()
        if kind not in {"image/png", "image/jpeg"}:
            raise HTTPException(415, "Envie a imagem como image/png ou image/jpeg.")
        declared = request.headers.get("content-length")
        if declared:
            try:
                declared_size = int(declared)
            except ValueError as exc:
                raise HTTPException(400, "Tamanho informado inválido.") from exc
            if declared_size > MAX_BYTES:
                raise HTTPException(413, "A imagem ultrapassa 5 MiB.")
        if analyzer is None:
            raise HTTPException(503, "Preencha OPENAI_API_KEY em .env e reinicie o servidor.")
        data = bytearray()
        async for chunk in request.stream():
            if len(chunk) + len(data) > MAX_BYTES:
                raise HTTPException(413, "A imagem ultrapassa 5 MiB.")
            data.extend(chunk)
        raw = bytes(data)
        try:
            normalized = await run_in_threadpool(normalize, raw)
            observation = await run_in_threadpool(analyzer.classify, raw, normalized)
        except ImageError as exc:
            raise HTTPException(400, str(exc)) from exc
        except ExampleOnlyError as exc:
            raise HTTPException(422, str(exc)) from exc
        except APITimeoutError as exc:
            raise HTTPException(504, "A análise demorou demais. Tente novamente.") from exc
        except APIConnectionError as exc:
            raise HTTPException(502, "Não foi possível conectar à OpenAI.") from exc
        except APIStatusError as exc:
            hints = {401: "Confira OPENAI_API_KEY no .env.",
                     429: "Confira o saldo ou o limite de uso da OpenAI.",
                     404: "Confira se OPENAI_MODEL está disponível para sua conta."}
            raise HTTPException(502, hints.get(exc.status_code, "A OpenAI não conseguiu analisar a imagem.")) from exc
        except (VisionResultError, ValidationError) as exc:
            raise HTTPException(502, "A IA não retornou uma classificação válida. Tente outra imagem fictícia.") from exc
        return decide(observation, mode)

    return app


def configured_app():
    mode, model, key = settings()
    analyzer = DemoAnalyzer(FIXTURES) if mode == "demo" else (OpenAIAnalyzer(key, model) if key else None)
    return create_app(mode, analyzer)


app = configured_app()
