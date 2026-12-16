"""GitHub Flavored Markdown. Only this module supplies markup and links."""

import re

from .presentation import LABELS, report_type
from .schemas import Draft


def plain(value: str) -> str:
    # Keep each field on one line and prevent HTML, images, task injection and mentions.
    line = " ".join(value.split())
    line = re.sub(r"([\\`*_{\}\[\]<>#!|~])", r"\\\1", line)
    line = line.replace("&", "&amp;").replace("@", "&#64;")
    return re.sub(r"^([-+]|[0-9]+[.)]) ", lambda m: m[1][:-1] + "\\" + m[1][-1] + " ", line)


def markdown(draft: Draft) -> str:
    item = draft.issue
    labels = LABELS[draft.language]
    kind = report_type(draft)
    blocks = [f"# {plain(item.title)}", f"**{labels['type']}** · {kind}"]
    if draft.source == "demo":
        blocks.append(f"> **{labels['demo']}** · {labels['note']}")
    blocks.append(f"> {labels['review']}")

    def section(name: str, certainty: str, body: str) -> None:
        blocks.extend([f"## {labels[name]} · {labels[certainty]}", body])

    section("behavior", "reported", plain(item.reported))
    if item.quote:
        blocks.append("> " + plain(item.quote))
    if item.steps:
        steps = []
        for number, step in enumerate(item.steps, 1):
            prefix = f"**{labels['assumption']}** — " if step.assumption else ""
            steps.append(f"{number}. {prefix}{plain(step.action)}")
        section("steps", "inferred", "\n".join(steps))
    if item.expected:
        section("expected", item.expectation, plain(item.expected))
    if item.missing:
        section("missing", "unknown", "\n".join(f"- {plain(q)}" for q in item.missing))
    if item.tests:
        cases = []
        for case in item.tests:
            clauses = [f"**{labels[k]}** {plain(v)}" for k, v in case.model_dump().items()]
            cases.append("- [ ] " + " · ".join(clauses))
        section("tests", "inferred", "\n".join(cases))

    source = labels[draft.source]
    if draft.url:
        source = f"[{source} {draft.post_id}]({draft.url}) · {labels['verified']}"
    blocks.extend([f"## {labels['source']}", source])
    return "\n\n".join(blocks) + "\n"
