"""Structured outputs for each stage."""
from pydantic import BaseModel, ConfigDict, Field, field_validator, model_validator


class StrictModel(BaseModel):
    model_config = ConfigDict(extra="forbid", strict=True)


class ParsedContract(StrictModel):
    text: str = Field(description="Faithful transcription with clause headings and numbers")
    unreadable_regions: list[str] = Field(description="Any missing, cropped or unreadable region")

    @field_validator("text")
    @classmethod
    def not_blank(cls, value: str) -> str:
        if not value.strip():
            raise ValueError("Transcription is blank")
        return value


class ClauseLink(StrictModel):
    original_section: str | None
    amendment_section: str | None
    topic: str
    purpose: str


class ContractMap(StrictModel):
    clause_links: list[ClauseLink]
    document_relation: str
    comparable: bool = Field(description="False only if the documents clearly concern unrelated agreements or the amendment cannot be matched to the original")
    coverage: str = Field(description="Whether the second document explicitly replaces the whole contract or is a partial amendment")


class ContractChangeOutput(StrictModel):
    sections_changed: list[str] = Field(description="Unique identifiers of changed clauses")
    topics_touched: list[str] = Field(description="Unique legal or commercial topics affected")
    summary_of_the_change: str = Field(description="Added, removed and modified terms, with old and new wording or values when available")

    @field_validator("sections_changed", "topics_touched")
    @classmethod
    def unique_labels(cls, value: list[str]) -> list[str]:
        normalized = [item.strip().casefold() for item in value]
        if any(not label for label in normalized) or len(set(normalized)) != len(value):
            raise ValueError("Labels must be non-blank and unique")
        return value

    @model_validator(mode="after")
    def validate_summary(self):
        if not self.summary_of_the_change.strip():
            raise ValueError("Summary is blank")
        if bool(self.sections_changed) != bool(self.topics_touched):
            raise ValueError("Sections and topics must both be populated or both be empty")
        return self
