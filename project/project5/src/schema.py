import json
import math
from dataclasses import dataclass

# This same contract is sent to OpenAI and checked locally on every response.
SCHEMA = {
    "type": "object",
    "properties": {
        "answer": {"type": "string"},
        "confidence": {"type": "number"},
        "actions": {"type": "array", "items": {"type": "string"}},
    },
    "required": ["answer", "confidence", "actions"],
    "additionalProperties": False,
}


@dataclass(frozen=True)
class Answer:
    answer: str
    confidence: float
    actions: list[str]


def _reject_duplicates(pairs: list[tuple]) -> dict:
    result = {}
    for key, value in pairs:
        if key in result:
            raise ValueError("Duplicate JSON key")
        result[key] = value
    return result


def parse_answer(raw: str) -> Answer:
    data = json.loads(raw, object_pairs_hook=_reject_duplicates)
    if not isinstance(data, dict) or set(data) != set(SCHEMA["required"]):
        raise ValueError("Unexpected answer fields")
    answer, confidence, actions = data["answer"], data["confidence"], data["actions"]
    if not isinstance(answer, str) or not answer.strip() or len(answer) > 500:
        raise ValueError("Invalid answer")
    if (type(confidence) not in (float, int) or not 0 <= confidence <= 1
            or not math.isfinite(confidence)):
        raise ValueError("Invalid confidence")
    if (not isinstance(actions, list) or len(actions) > 4
            or any(not isinstance(item, str) or not item.strip() or len(item) > 160
                   for item in actions)):
        raise ValueError("Invalid actions")
    return Answer(answer.strip(), float(confidence), [item.strip() for item in actions])
