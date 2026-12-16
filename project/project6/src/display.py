"""Keep JSON machine-readable and offer an opt-in terminal view."""
import json
import re
import sys


def _line(text: str) -> str:
    return re.sub(r"[\x00-\x1f\x7f-\x9f]", " ", text).strip()


def to_json(result: dict) -> str:
    return json.dumps(result, ensure_ascii=False, indent=2, allow_nan=False)


def render_human(result: dict) -> str:
    lines = [f"Pergunta: {_line(result['user_question'])}", "",
             f"Resposta: {_line(result['system_answer'])}", ""]
    sources = result["chunks_related"]
    if sources:
        lines.append("Trechos consultados")
        lines.extend(f"- [{item['id']}] {_line(item['title'])} "
                     f"(similaridade: {item['similarity']:.3f})" for item in sources)
    else:
        lines.append("Nenhum trecho relevante foi encontrado.")
    return "\n".join(lines)


def print_output(text: str) -> None:
    reconfigure = getattr(sys.stdout, "reconfigure", None)
    if reconfigure is not None:
        reconfigure(encoding="utf-8")
    print(text)
