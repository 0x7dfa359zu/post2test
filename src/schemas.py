"""Typed boundary shared by the fixed examples and live model output."""

from typing import Annotated, Literal, Self

from pydantic import BaseModel, ConfigDict, Field, StringConstraints, model_validator

Language = Literal["en", "ja"]
Kind = Literal["Bug Report", "Feature Request", "Usability Issue", "Insufficient Information"]
Line = Annotated[str, StringConstraints(strip_whitespace=True, min_length=1, max_length=500)]


class StrictModel(BaseModel):
    model_config = ConfigDict(extra="forbid", strict=True, hide_input_in_errors=True)


class Step(StrictModel):
    action: Line
    assumption: bool


class TestCase(StrictModel):
    given: Line
    when: Line
    then: Line


class Issue(StrictModel):
    title: Annotated[Line, Field(max_length=120)]
    report_type: Kind
    reported: Line
    quote: Annotated[Line, Field(max_length=200)] | None
    steps: list[Step] = Field(max_length=6)
    expected: Line | None
    expectation: Literal["reported", "inferred", "unknown"]
    missing: list[Line] = Field(max_length=3)
    tests: list[TestCase] = Field(max_length=4)

    @model_validator(mode="after")
    def consistent(self) -> Self:
        if (self.expected is None) != (self.expectation == "unknown"):
            raise ValueError("Inconsistent expectation")
        if self.report_type == "Insufficient Information" and (
            self.steps or self.tests or not self.missing or self.expectation == "inferred"
        ):
            raise ValueError("Ask for clarification before proposing steps or tests")
        return self


class RetrievedPost(StrictModel):
    post_id: str | None
    text: (
        Annotated[str, StringConstraints(strip_whitespace=True, min_length=1, max_length=25000)]
        | None
    )


class Draft(StrictModel):
    issue: Issue
    language: Language
    source: Literal["demo", "paste", "x"]
    original: str
    post_id: Annotated[str, Field(pattern=r"^[1-9][0-9]{0,19}$")] | None = None

    @model_validator(mode="after")
    def source_matches(self) -> Self:
        if (self.source == "x") != (self.post_id is not None):
            raise ValueError("Source mismatch")
        if self.issue.quote and self.issue.quote not in self.original:
            raise ValueError("Quote must be part of the input")
        return self

    @property
    def url(self) -> str | None:
        return f"https://x.com/i/status/{self.post_id}" if self.post_id else None
