from src.static_demo import ROOT, build


def test_portable_demo_is_current_and_does_not_include_live_configuration(monkeypatch):
    monkeypatch.setenv("XAI_API_KEY", "private-test-marker")
    page = build()
    assert "private-test-marker" not in page
    assert "connect-src 'none'" in page
    assert 'id="generate"' not in page and 'id="text-field"' not in page
    assert "api.x.ai" not in page
    assert page == (ROOT / "docs" / "index.html").read_text(encoding="utf-8")
