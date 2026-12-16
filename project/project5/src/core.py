"""Process one support question through the guard, provider and validator."""
from collections.abc import Callable
from dataclasses import asdict, dataclass
from datetime import datetime, timezone
from time import perf_counter

from .metrics import Metrics, Rates, Usage
from .provider import ProviderError, ProviderResult
from .safety import inspect_question
from .schema import Answer, parse_answer

Provider = Callable[[str, str], ProviderResult]
SAFE = Answer("No puedo procesar esa solicitud. Describe el problema de soporte sin incluir secretos.",
              0.0, ["Reformular la pregunta", "Contactar con soporte si el problema continúa"])
FALLBACK = Answer("No se pudo verificar una respuesta. Un agente debe revisar la consulta.",
                  0.0, ["Escalar a soporte humano"])


@dataclass(frozen=True)
class QueryResult:
    response: Answer
    metrics: Metrics

    def to_dict(self) -> dict:
        return {**asdict(self.response), "metrics": asdict(self.metrics)}


def run_query(question: str, prompt: str, provider: Provider, *, model: str,
              rates: Rates, source: str, config_error: str | None = None) -> QueryResult:
    started_at = datetime.now(timezone.utc).isoformat(timespec="milliseconds")
    start = perf_counter()
    rejection = inspect_question(question)
    decision = "allow"
    usage: Usage | None = None
    response = FALLBACK
    if rejection:
        decision = rejection
        status, source, model = "blocked", "local", "none"
        usage = Usage(0, 0, 0)  # No provider call.
        response = SAFE
    elif config_error:
        status, source, model = config_error, "local", "none"
        usage = Usage(0, 0, 0)
    else:
        try:
            result = provider(prompt, question)
            usage = result.usage
            status = result.status
            if status == "ok":
                try:
                    response = parse_answer(result.output)
                except (ValueError, TypeError, RecursionError):
                    status = "invalid_model_output"
            if status == "model_refused":
                decision = "provider_refusal"
        except ProviderError as exc:
            status = str(exc)
    return QueryResult(response, Metrics(
        timestamp=started_at, tokens_prompt=usage.prompt if usage is not None else None,
        tokens_completion=usage.completion if usage is not None else None,
        total_tokens=usage.total if usage is not None else None,
        latency_ms=round((perf_counter() - start) * 1000, 3),
        estimated_cost_usd=rates.cost(usage) if usage is not None else None,
        source=source, status=status, safety_decision=decision, model=model,
    ))
