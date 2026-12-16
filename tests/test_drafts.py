import httpx
import pytest
from pydantic import ValidationError

from src.markdown_export import markdown
from src.samples import SAMPLES, demo
from src.schemas import Draft, Issue


@pytest.mark.parametrize("sample", SAMPLES)
@pytest.mark.parametrize("source", ["en", "ja"])
@pytest.mark.parametrize("output", ["en", "ja"])
def test_offline_examples(monkeypatch, sample, source, output):
    monkeypatch.delenv("XAI_API_KEY", raising=False)
    monkeypatch.setattr(httpx, "post", lambda *a, **kw: pytest.fail("Unexpected request"))
    draft = demo(sample, output, source)
    text = markdown(draft)
    assert draft.issue.quote == draft.original == demo(sample, source, source).original
    assert draft.original in text
    assert text.startswith("# " + draft.issue.title)
    assert ("Fixed demo" if output == "en" else "固定デモ") in text
    assert ("Reported behavior" if output == "en" else "報告された現象") in text
    assert ("Unknown" if output == "en" else "未確認") in text
    if sample == "vague":
        assert draft.issue.report_type == "Insufficient Information"
        assert len(draft.issue.missing) == 3
        assert not draft.issue.steps and not draft.issue.tests
        assert "- [ ]" not in text and "## Suggested" not in text
    else:
        assert text.count("- [ ] ") == 2
        assert ("**Given**" if output == "en" else "**前提**") in text
        if sample == "invoices":
            assert draft.issue.report_type == "Feature Request"
            assert draft.issue.expectation == "reported"
            assert not draft.issue.steps
            assert (
                "## Expected behavior · Report" if output == "en" else "## 期待される動作 · 報告"
            ) in text
        else:
            assert ("1. **Assumption**" if output == "en" else "1. **仮定**") in text


def test_meaning_of_examples():
    booking = demo("booking", "en", "ja").issue
    assert "refresh" in booking.tests[0].when and "sign back in" in booking.tests[1].when
    assert "browser" in " ".join(booking.missing)
    csv = demo("csv", "en", "en").issue
    assert "does not establish" in csv.reported and "text editor" in csv.missing[0]


@pytest.mark.parametrize(
    "changes",
    [
        {"title": "  "},
        {"missing": ["unknown"] * 4},
        {"report_type": "Other"},
        {"expectation": "unknown"},
        {"reported": True},
        {"unexpected": "value"},
        {"tests": [{"given": "X", "when": "Y", "then": "Z"}] * 5},
        {"report_type": "Insufficient Information"},
    ],
)
def test_schema_rejects_invalid_or_unsupported_details(changes):
    fields = demo("booking", "en", "en").issue.model_dump()
    with pytest.raises(ValidationError):
        Issue.model_validate(fields | changes)


def test_reported_expectation_and_safe_markdown():
    item = demo("booking", "en", "en").issue.model_copy(
        update={
            "expectation": "reported",
            "quote": None,
            "reported": "![image](url)\n# title <tag> @group",
        }
    )
    text = markdown(Draft(issue=item, source="paste", language="en", original="example"))
    assert "## Expected behavior · Report" in text and "Pasted text" in text
    assert "\n# title" not in text and "<tag>" not in text
    assert "![image]" not in text and "@group" not in text
    assert "Fixed demo" not in text
