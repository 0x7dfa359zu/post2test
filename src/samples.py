import json
from pathlib import Path

from .schemas import Draft, Issue, Language

DIRECTORY = Path(__file__).resolve().parents[1] / "samples"
SAMPLES = ("booking", "csv", "vague", "invoices")


def demo(name: str, language: Language, original_language: Language) -> Draft:
    if name not in SAMPLES:
        raise ValueError("Unknown example")
    pair = json.loads((DIRECTORY / f"{name}.json").read_text(encoding="utf-8"))
    original = pair[original_language]["quote"]
    issue = Issue.model_validate({**pair[language], "quote": original})
    return Draft(issue=issue, language=language, source="demo", original=original)
