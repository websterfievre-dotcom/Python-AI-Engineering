"""Token accounting and safe CSV logging (no question or response text)."""
import csv
from dataclasses import asdict, dataclass, fields
from decimal import Decimal
from pathlib import Path

DEFAULT_MODEL = "gpt-5.4-mini-2026-03-17"


@dataclass(frozen=True)
class Rates:
    input_per_million: Decimal
    output_per_million: Decimal

    def __post_init__(self) -> None:
        for value in (self.input_per_million, self.output_per_million):
            if not value.is_finite() or not 0 <= value <= 100_000:
                raise ValueError("Invalid price per million tokens")

    def cost(self, usage: "Usage") -> float:
        estimated = (usage.prompt * self.input_per_million
                     + usage.completion * self.output_per_million) / Decimal(1_000_000)
        return float(estimated.quantize(Decimal("0.00000001")))


DEFAULT_RATES = Rates(Decimal("0.75"), Decimal("4.50"))


@dataclass(frozen=True)
class Usage:
    prompt: int
    completion: int
    total: int

    @classmethod
    def from_api(cls, raw: object) -> "Usage | None":
        if not isinstance(raw, dict):
            return None
        values = [raw.get("input_tokens"), raw.get("output_tokens"), raw.get("total_tokens")]
        if any(type(value) is not int or value < 0 for value in values):
            return None
        if values[0] + values[1] != values[2]:
            return None
        return cls(*values)


@dataclass(frozen=True)
class Metrics:
    timestamp: str
    tokens_prompt: int | None
    tokens_completion: int | None
    total_tokens: int | None
    latency_ms: float
    estimated_cost_usd: float | None
    source: str
    status: str
    safety_decision: str
    model: str


def append_metrics(path: Path, metrics: Metrics) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("a+", encoding="utf-8", newline="") as sink:
        sink.seek(0, 2)
        writer = csv.DictWriter(sink, fieldnames=[field.name for field in fields(Metrics)])
        if sink.tell() == 0:
            writer.writeheader()
        writer.writerow(asdict(metrics))
