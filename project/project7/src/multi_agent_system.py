"""Compose a single LangChain graph and preserve trace context across branches."""
import argparse
import json
import os
from pathlib import Path
import re
import sys

from langchain_core.runnables import RunnableBranch, RunnableLambda, RunnablePassthrough
from langchain_openai import ChatOpenAI, OpenAIEmbeddings
from openai import OpenAIError

from .agents.orchestrator import build_router
from .agents.rag_agent import RAGAgent
from .config import CHAT_MODEL, EMBED_MODEL, configure, trace_config
from .demo import DemoEmbeddings
from .knowledge import store_for
from .schemas import DOMAINS


def _handoff(inputs: dict) -> dict:
    route = inputs["route"]
    question = inputs["question"]
    answer = ("Essa solicitação está fora das três áreas atendidas." if route.department == "out_of_scope"
              else "Você pode dizer se precisa de ajuda com RH, um problema técnico ou Finanças?")
    return {"question": question, "department": route.department, "route_confidence": route.confidence,
            "route_reason": route.reason, "status": route.department,
            "answer": answer, "citations": [], "retrieved_ids": []}


def _branch(department, agent):
    return (lambda inputs: inputs["route"].department == department, agent.chain())


class SupportSystem:
    def __init__(self, router, agents: dict) -> None:
        branch = RunnableBranch(*[_branch(dept, agents[dept]) for dept in DOMAINS],
                                RunnableLambda(_handoff).with_config(run_name="clarify_or_out_of_scope")
                                ).with_config(run_name="route_by_department")
        self.flow = (RunnablePassthrough.assign(route=router) | branch).with_config(
            run_name="project7_support_workflow"
        )

    def ask(self, question: str, config=None) -> dict:
        question = question.strip()
        if not question or len(question) > 1500:
            raise ValueError("Digite uma pergunta de 1 a 1.500 caracteres.")
        if re.search(r"\b(?:sk-(?:lf-)?|pk-lf-)[A-Za-z0-9_-]{10,}", question):
            raise ValueError("Não envie chaves ou segredos como parte da pergunta.")
        return self.flow.invoke({"question": question}, config=config)


def build_system(*, demo: bool, cache: bool = True) -> SupportSystem:
    configure()
    model = None
    if demo:
        embedding, embedding_id, threshold = DemoEmbeddings(), "demo-hash-512-v2", 0.13
    else:
        if not os.getenv("OPENAI_API_KEY"):
            raise ValueError("Preencha OPENAI_API_KEY no .env.")
        model = ChatOpenAI(model=os.getenv("OPENAI_CHAT_MODEL", CHAT_MODEL), use_responses_api=True,
                           max_tokens=600, timeout=40, max_retries=1, store=False)
        embedding_id = os.getenv("OPENAI_EMBEDDING_MODEL", EMBED_MODEL)
        embedding = OpenAIEmbeddings(model=embedding_id, request_timeout=40, max_retries=1)
        threshold = 0.30
    agents = {dept: RAGAgent(dept, store_for(dept, embedding, embedding_id, cache=cache),
                             model, threshold=threshold) for dept in DOMAINS}
    return SupportSystem(build_router(model), agents)


def main(argv=None) -> int:
    parser = argparse.ArgumentParser(description="Roteie uma pergunta para RH, TI ou Finanças.")
    parser.add_argument("question")
    parser.add_argument("--demo", action="store_true", help="Não usa OpenAI nem Langfuse.")
    parser.add_argument("--trace-demo", action="store_true", help="Demo sem OpenAI, com Langfuse.")
    parser.add_argument("--output", type=Path)
    args = parser.parse_args(argv)
    client = None
    try:
        configure()
        demo = args.demo or args.trace_demo
        client, config = trace_config(not demo or args.trace_demo)
        result = build_system(demo=demo).ask(args.question, config)
        output = json.dumps(result, ensure_ascii=False, indent=2, allow_nan=False)
        if args.output:
            args.output.parent.mkdir(parents=True, exist_ok=True)
            args.output.write_text(output + "\n", encoding="utf-8")
        sys.stdout.reconfigure(encoding="utf-8")
        print(output)
        return 0
    except (OSError, ValueError) as exc:
        print(f"Erro: {exc}", file=sys.stderr)
        return 1
    except OpenAIError as exc:
        print(f"Falha na OpenAI ({type(exc).__name__}). Confira a chave, o acesso ao modelo e a cota.",
              file=sys.stderr)
        return 1
    finally:
        if client is not None:
            client.flush()


if __name__ == "__main__":
    raise SystemExit(main())
