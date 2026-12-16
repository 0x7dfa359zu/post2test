"""Offline replay of the first Grok Chat reply to a fictional Japanese request."""

import json
from pathlib import Path

from src.markdown_export import markdown
from src.prompts import ANALYZE
from src.samples import demo
from src.schemas import Draft, Issue

RUN = Path(__file__).resolve().parents[1] / "evaluation" / "grok"


def test_chat_prompt_and_sample():
    prompt = (RUN / "prompt.txt").read_text(encoding="utf-8")
    instructions, report = prompt.rsplit("\nInput\n", 1)
    assert instructions.startswith(ANALYZE.format(language="English") + "\n")
    assert json.loads(report) == {"report": demo("invoices", "en", "ja").original}
    assert json.loads(instructions.strip().splitlines()[-1]) == Issue.model_json_schema()


def test_recorded_chat_reply_and_export():
    original = demo("invoices", "en", "ja").original
    issue = Issue.model_validate_json((RUN / "response.json").read_bytes())
    draft = Draft(issue=issue, language="en", source="paste", original=original)
    assert issue.report_type == "Feature Request"
    assert issue.quote == original
    assert issue.expectation == "reported"
    assert not issue.steps
    assert len(issue.tests) == 2
    assert len(issue.missing) == 3
    assert markdown(draft) == (RUN / "draft.md").read_text(encoding="utf-8")
