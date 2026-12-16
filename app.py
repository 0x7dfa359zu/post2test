"""Post2Test. Run with python -m streamlit run app.py."""

import os
from pathlib import Path

import streamlit as st
from dotenv import load_dotenv

from src.grok_client import UserError, generate_issue
from src.markdown_export import markdown
from src.presentation import present
from src.samples import SAMPLES, demo

ROOT = Path(__file__).resolve().parent
load_dotenv(ROOT / ".env", interpolate=False)
st.set_page_config(page_title="Post2Test", page_icon=ROOT / "ui" / "logo.svg", layout="wide")
st.html("""<style>
[data-testid="stHeader"], [data-testid="stToolbar"], #MainMenu, footer {display:none}
[data-testid="stMainBlockContainer"] {max-width:none; padding:0}
[data-testid="stMain"] {scrollbar-gutter:auto}
</style>""")


def asset(file):
    return (ROOT / "ui" / file).read_text(encoding="utf-8")


workspace = st.components.v2.component(
    "post2test",
    html=(
        asset("workspace.html")
        .replace("<!-- logo -->", asset("logo.svg"))
        .replace("<!-- flight -->", asset("flight.svg"))
    ),
    css=asset("workspace.css"),
    js=asset("workspace.js"),
)


def export(draft):
    return {**present(draft), "markdown": markdown(draft)}


def generate():
    # Only this button trigger can issue a request, never a normal rerun.
    event = st.session_state["editor"].get("generate")
    if not isinstance(event, dict) or not isinstance(event.get("id"), str):
        return
    if event["id"] == st.session_state.get("last_request"):
        return
    st.session_state.last_request = event["id"]
    reply = {"id": event["id"], "error": "", "draft": None}
    try:
        draft = generate_issue(event.get("mode"), event.get("value"), event.get("language"))
        reply["draft"] = export(draft)
    except UserError as exc:
        reply["error"] = str(exc)
    except Exception:  # noqa: BLE001
        # Neither a provider traceback nor the request should reach logs or the UI.
        reply["error"] = "Unable to generate a draft. Please check your input and try again."
    st.session_state.reply = reply


languages = ("en", "ja")
workspace(
    key="editor",
    data={
        "examples": {
            f"{name}-{lang}-{original}": export(demo(name, lang, original))
            for name in SAMPLES
            for lang in languages
            for original in languages
        },
        "configured": bool(os.getenv("XAI_API_KEY", "").strip()),
        "reply": st.session_state.pop("reply", None),
    },
    on_generate_change=generate,
)
