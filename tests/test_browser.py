"""Optional, local-only browser test with a fake xAI response."""

import os
import runpy
import socket
import subprocess
import sys
import time
from pathlib import Path
from urllib.request import urlopen

import httpx
import pytest

ROOT = Path(__file__).resolve().parents[1]


def mock_app():
    sys.path.insert(0, str(ROOT))
    from src.samples import demo

    def respond(*args, **kwargs):
        language = "ja" if "Japanese" in kwargs["json"]["instructions"] else "en"
        result = demo("booking", language, "en").issue
        part = {"type": "output_text", "text": result.model_dump_json()}
        return httpx.Response(
            200,
            json={
                "status": "completed",
                "output": [{"type": "message", "role": "assistant", "content": [part]}],
            },
        )

    # Streamlit calls event handlers before it reruns the entry script.
    # Keep this stub installed throughout the disposable server process.
    httpx.post = respond
    runpy.run_path(str(ROOT / "app.py"))


@pytest.fixture
def server():
    pytest.importorskip("playwright.sync_api")
    with socket.socket() as sock:
        sock.bind(("127.0.0.1", 0))
        port = sock.getsockname()[1]
    url = f"http://127.0.0.1:{port}"
    env = dict(os.environ, XAI_API_KEY="fixture-only", PYTHON_DOTENV_DISABLED="1")
    process = subprocess.Popen(
        [sys.executable, "-m", "streamlit", "run", __file__, "--server.port", str(port)],
        cwd=ROOT,
        env=env,
    )
    try:
        for _ in range(100):
            try:
                with urlopen(url + "/_stcore/health", timeout=1):
                    break
            except OSError:
                time.sleep(0.1)
        else:
            pytest.fail("Local test server unavailable")
        yield url
    finally:
        process.terminate()
        process.wait(timeout=10)


def test_changing_input_invalidates_all_exports(server):
    pw = pytest.importorskip("playwright.sync_api")
    with pw.sync_playwright() as p:
        browser = p.chromium.launch(channel=os.getenv("BROWSER_CHANNEL"))
        page = browser.new_page()
        page.route(
            "**/*", lambda r: r.continue_() if r.request.url.startswith(server + "/") else r.abort()
        )
        page.goto(server)
        ui = page.locator
        pw.expect(ui("#preview h2")).to_contain_text("booking", timeout=15000)
        ui("[data-example=invoices]").click()
        pw.expect(ui("#preview")).to_contain_text("Feature Request")
        pw.expect(ui("#case-study")).to_be_visible()
        ui("[data-example=vague]").click()
        pw.expect(ui("#case-study")).to_be_hidden()
        pw.expect(ui("#preview ul")).to_have_count(0)
        ui("[data-mode=paste]").click()
        ui("#text").fill("I canceled my booking, but when I refresh the page, it comes back.")
        for change in (
            lambda: ui("#text").fill("New report"),
            lambda: ui("#output").select_option("ja"),
            lambda: ui("[data-mode=x]").click(),
        ):
            ui("#generate").click()
            pw.expect(ui("#copy")).to_be_enabled()
            label = "直接入力" if ui("#output").input_value() == "ja" else "Pasted text"
            pw.expect(ui("#markdown")).to_contain_text(label)
            change()
            pw.expect(ui("#copy")).to_be_disabled()
            pw.expect(ui("#download")).to_be_disabled()
            pw.expect(ui("#preview")).to_be_empty()
            pw.expect(ui("#markdown")).to_be_empty()
        browser.close()


if __name__ == "__main__":
    mock_app()
