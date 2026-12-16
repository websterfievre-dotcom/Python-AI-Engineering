from typing import Literal
from pydantic import BaseModel, ConfigDict

Department = Literal["hr", "tech", "finance", "clarify", "out_of_scope"]
DOMAINS = ("hr", "tech", "finance")


class Route(BaseModel):
    model_config = ConfigDict(extra="forbid")
    department: Department
    confidence: float
    reason: str


class GroundedAnswer(BaseModel):
    model_config = ConfigDict(extra="forbid")
    answerable: bool
    answer: str
    citations: list[str]
