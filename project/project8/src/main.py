"""Run with: python -m src.main ORIGINAL.png AMENDMENT.png"""
import argparse
import json
import os
import sys
from pathlib import Path

from dotenv import load_dotenv
from langchain_core.runnables import RunnableLambda, RunnablePassthrough
from openai import APIConnectionError, APIStatusError, APITimeoutError
from pydantic import ValidationError

from .agents.contextualization_agent import ContextualizationAgent
from .agents.extraction_agent import ExtractionAgent
from .gateway import ModelOutputError, OpenAIGateway
from .image_parser import InputError, load_image, parse_contract_image
from .models import ContractChangeOutput
from .setup_env import ROOT, ensure_env
from .tracing import Trace


def analyze(original, amendment, gateway, trace):
    def parse(_):
        docs = {}
        for key, scan in (("original", original), ("amendment", amendment)):
            docs[key] = parse_contract_image(scan, gateway, f"parse_{key}_contract")
            if docs[key].unreadable_regions or "[ilegible]" in docs[key].text.casefold():
                raise InputError(f"{scan.name}: há texto ilegível. Envie uma imagem mais nítida antes de comparar.")
        return {"documents": docs}

    def extract(state):
        if not state["context_map"].comparable:
            raise InputError("O original e a adenda não parecem pertencer ao mesmo contrato.")
        return extraction_agent.invoke(state)

    def validate(result):
        with trace.stage("validate_output", {"schema": "ContractChangeOutput"}) as update:
            data = result.model_dump(mode="json") if isinstance(result, ContractChangeOutput) else result
            checked = ContractChangeOutput.model_validate(data, strict=True)
            update(output={"valid": True, "changed_sections": len(checked.sections_changed)})
            return checked

    context_agent = ContextualizationAgent(gateway)
    extraction_agent = ExtractionAgent(gateway)
    flow = (
        RunnableLambda(parse)
        | RunnablePassthrough.assign(context_map=RunnableLambda(lambda state: context_agent.invoke(state["documents"])))
        | RunnableLambda(extract)
        | RunnableLambda(validate)
    )
    with trace.stage("contract-analysis", {"original": original.metadata(), "amendment": amendment.metadata()}) as update:
        result = flow.invoke(None)
        update(output=trace.payload(result.model_dump(mode="json")))
        return result


def configure_trace():
    from langfuse import Langfuse

    missing = [key for key in ("LANGFUSE_PUBLIC_KEY", "LANGFUSE_SECRET_KEY") if not os.getenv(key)]
    if missing:
        raise InputError("Preencha no .env: " + ", ".join(missing))
    client = Langfuse(host=os.getenv("LANGFUSE_HOST", "https://cloud.langfuse.com"))
    if not client.auth_check():
        raise InputError("Langfuse não autenticou. Confira o par de chaves do projeto e a região em LANGFUSE_HOST.")
    return client


def main(argv=None):
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")
    if hasattr(sys.stderr, "reconfigure"):
        sys.stderr.reconfigure(encoding="utf-8")
    parser = argparse.ArgumentParser(description="Compara duas imagens de contratos LegalMove.")
    parser.add_argument("original", type=Path)
    parser.add_argument("amendment", type=Path)
    mode = parser.add_mutually_exclusive_group()
    mode.add_argument("--demo", action="store_true", help="Exemplos locais; não usa chaves ou rede")
    mode.add_argument("--trace-demo", action="store_true", help="Exemplos locais; envia a execução ao Langfuse")
    args = parser.parse_args(argv)
    client = None
    try:
        ensure_env()
        load_dotenv(ROOT / ".env", override=False)
        original, amendment = load_image(args.original), load_image(args.amendment)
        if not (args.demo or args.trace_demo) and not os.getenv("OPENAI_API_KEY"):
            raise InputError("Preencha OPENAI_API_KEY no .env.")
        if not args.demo:
            client = configure_trace()
        trace = Trace(client, os.getenv("LANGFUSE_CAPTURE_CONTENT", "false").casefold() == "true")
        if args.demo or args.trace_demo:
            from .demo import DemoGateway
            gateway = DemoGateway(trace)
        else:
            gateway = OpenAIGateway(trace, os.getenv("OPENAI_VISION_MODEL", "gpt-4o"),
                                    os.getenv("OPENAI_TEXT_MODEL", "gpt-4o"))
        result = analyze(original, amendment, gateway, trace)
        print(json.dumps(result.model_dump(mode="json"), indent=2, ensure_ascii=False))
        return 0
    except (InputError, ModelOutputError) as exc:
        print(f"Erro: {exc}", file=sys.stderr)
    except APITimeoutError:
        print("Erro: a OpenAI demorou demais. Tente novamente.", file=sys.stderr)
    except APIConnectionError:
        print("Erro: não foi possível conectar à OpenAI.", file=sys.stderr)
    except APIStatusError as exc:
        messages = {401: "confira OPENAI_API_KEY", 429: "confira o limite de uso ou saldo da API",
                    400: "confira o modelo, o tamanho e a legibilidade das imagens"}
        print(f"Erro da OpenAI ({exc.status_code}): {messages.get(exc.status_code, 'tente novamente ou confira a conta')}.", file=sys.stderr)
    except ValidationError:
        print("Erro: o relatório não cumpriu o esquema JSON. Nenhum resultado foi emitido.", file=sys.stderr)
    except Exception as exc:
        print(f"Erro no pipeline ({type(exc).__name__}). Confira a configuração e a conexão.", file=sys.stderr)
    finally:
        if client is not None:
            try:
                client.flush()
            except Exception:
                print("Aviso: não consegui confirmar o envio da trace ao Langfuse.", file=sys.stderr)
    return 1


if __name__ == "__main__":
    raise SystemExit(main())
