"""Display an answer without changing its JSON contract."""
import json
import re
import sys


def _line(text: str) -> str:
    return re.sub(r"[\x00-\x1f\x7f-\x9f]", " ", text).strip()


def render(payload: dict, *, human: bool = False) -> str:
    if not human:
        return json.dumps(payload, ensure_ascii=False, indent=2, allow_nan=False)
    metrics = payload["metrics"]
    lines = ["Resposta", _line(payload["answer"]), ""]
    lines.append(f"Confiança estimada: {payload['confidence']:.0%}")
    if payload["actions"]:
        lines.extend(["", "Próximos passos"])
        lines.extend(f"{i}. {_line(action)}" for i, action in enumerate(payload["actions"], 1))
    tokens, cost = metrics["total_tokens"], metrics["estimated_cost_usd"]
    tokens_text = str(tokens) if tokens is not None else "não informado"
    cost_text = f"US$ {cost:.8f}" if cost is not None else "não informado"
    lines.extend(["", f"Tokens: {tokens_text} | Tempo: {metrics['latency_ms']:.1f} ms | Custo estimado: {cost_text}",
                  f"Origem: {metrics['source']} | Status: {metrics['status']}"])
    return "\n".join(lines)


def print_output(text: str) -> None:
    # Keep accents readable on Windows and when redirecting stdout to a file.
    reconfigure = getattr(sys.stdout, "reconfigure", None)
    if reconfigure is not None:
        reconfigure(encoding="utf-8")
    print(text)
