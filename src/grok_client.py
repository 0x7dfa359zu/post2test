"""Small, synchronous xAI Responses client. No redirect, retry or post URL fetch."""

import json
import os
import re
from typing import TypeVar

import httpx
from pydantic import BaseModel, ValidationError

from .prompts import ANALYZE, RETRIEVE
from .schemas import Draft, Issue, Language, RetrievedPost

API = "https://api.x.ai/v1/responses"
DEFAULT_MODEL = "grok-4.7"
TIMEOUT = 45.0
MAX_TURNS = 2
POST = re.compile(
    r"https://(?:(?:www|mobile)\.)?(?:x|twitter)\.com/"
    r"(?:[a-z0-9_]{1,15}|i/web)/status/([1-9][0-9]{0,19})/?(?:[?#][^\s]*)?",
    re.ASCII | re.IGNORECASE,
)
UNVERIFIED = "Could not verify that exact X post. Choose Paste Text and paste the report."
INVALID = "Grok returned an incomplete or invalid draft. Review the report and try again."
Schema = TypeVar("Schema", bound=BaseModel)


class UserError(Exception):
    """Only these locally authored messages can be shown to the user."""


def post_id(value: str) -> str | None:
    if not isinstance(value, str) or len(value) > 2048:
        return None
    match = POST.fullmatch(value)
    return match.group(1) if match else None


def _items(value):
    return value if isinstance(value, list) else []


def _parse(payload: dict, schema: type[Schema]) -> tuple[Schema, set[str]]:
    if (
        not isinstance(payload, dict)
        or payload.get("status") != "completed"
        or payload.get("error")
    ):
        raise UserError(INVALID)
    # Never treat model-written text, URLs or returned post_id as citation metadata.
    citations = [url for url in _items(payload.get("citations")) if isinstance(url, str)]
    texts = []
    for message in _items(payload.get("output")):
        if not isinstance(message, dict) or message.get("type") != "message":
            continue
        if message.get("role") != "assistant":
            continue
        for part in _items(message.get("content")):
            if not isinstance(part, dict) or part.get("type") != "output_text":
                continue
            texts.append(part.get("text"))
            for annotation in _items(part.get("annotations")):
                if isinstance(annotation, dict) and annotation.get("type") == "url_citation":
                    citations.append(annotation.get("url"))
    if len(texts) != 1 or not isinstance(texts[0], str):
        raise UserError(INVALID)
    try:
        result = schema.model_validate_json(texts[0])
    except ValidationError:
        raise UserError(INVALID) from None
    return result, {pid for url in citations if (pid := post_id(url))}


def _request(schema: type[Schema], instructions: str, content: str) -> tuple[Schema, set[str]]:
    key = os.getenv("XAI_API_KEY", "").strip()
    if not key:
        raise UserError("Set XAI_API_KEY on the server or use Demo.")
    body = {
        "model": os.getenv("XAI_MODEL", "").strip() or DEFAULT_MODEL,
        "store": False,
        "instructions": instructions,
        "input": [{"role": "user", "content": content}],
        "max_output_tokens": 4096,
        "text": {
            "format": {
                "type": "json_schema",
                "name": schema.__name__,
                "schema": schema.model_json_schema(),
                "strict": True,
            }
        },
    }
    if schema is RetrievedPost:
        body.update(tools=[{"type": "x_search"}], max_turns=MAX_TURNS, parallel_tool_calls=False)
    try:
        response = httpx.post(
            API,
            headers={"Authorization": f"Bearer {key}"},
            json=body,
            timeout=TIMEOUT,
            follow_redirects=False,
            trust_env=False,
        )
    except httpx.TimeoutException:
        raise UserError("Grok timed out. Please try again later.") from None
    except (httpx.HTTPError, ValueError):
        raise UserError("Could not reach Grok. Check the server connection and key.") from None
    if response.status_code in (401, 403):
        raise UserError("Grok rejected access. Check the server key and model permissions.")
    if response.status_code in (402, 429):
        raise UserError("Grok usage limit reached. Check credits or try again later.")
    if not response.is_success:
        raise UserError("The Grok request failed. Check the model setting or try later.")
    try:
        return _parse(response.json(), schema)
    except ValueError:
        raise UserError(INVALID) from None


def _retrieve(pid: str) -> str:
    try:
        post, cited = _request(RetrievedPost, RETRIEVE, f"https://x.com/i/status/{pid}")
    except UserError as exc:
        if str(exc) == INVALID:
            raise UserError(UNVERIFIED) from None
        raise UserError(f"{exc} You can also choose Paste Text.") from None
    if not post.text or post.post_id != pid or pid not in cited:
        raise UserError(UNVERIFIED)
    return post.text


def generate_issue(mode: str, value: str, language: Language) -> Draft:
    if mode not in ("paste", "x") or language not in ("en", "ja"):
        raise UserError("Choose a valid mode and output language.")
    if not isinstance(value, str) or not value.strip():
        raise UserError("Enter an X post URL or paste a report first.")
    original = value.strip()
    pid = None
    if mode == "x":
        pid = post_id(original)
        if not pid:
            raise UserError("Enter a public https://x.com/handle/status/123 URL or use Paste Text.")
        original = _retrieve(pid)
    elif len(original) > 12000:
        raise UserError("Keep the report within 12,000 characters.")

    instructions = ANALYZE.format(language="Japanese" if language == "ja" else "English")
    issue, _ = _request(Issue, instructions, json.dumps({"report": original}, ensure_ascii=False))
    # Keep supported content even when the model paraphrases a purported quote.
    if issue.quote and issue.quote not in original:
        issue = issue.model_copy(update={"quote": None})
    return Draft(issue=issue, language=language, source=mode, original=original, post_id=pid)
