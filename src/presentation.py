"""Localized labels shared by the preview and the Markdown document."""

from .schemas import Draft

LABELS = {
    "en": {
        "type": "Report type",
        "behavior": "Reported behavior",
        "steps": "Suggested steps to reproduce",
        "expected": "Expected behavior",
        "missing": "Missing information",
        "tests": "Acceptance tests",
        "source": "Source",
        "reported": "Report",
        "inferred": "AI suggestion",
        "unknown": "Unknown",
        "assumption": "Assumption",
        "given": "Given",
        "when": "When",
        "then": "Then",
        "demo": "Fixed demo",
        "paste": "Pasted text",
        "x": "X post",
        "note": "Fictional example with fixed output. No API call was made.",
        "review": "Draft for review. The behavior has not been reproduced and the tests have not been run.",
        "verified": "Post ID matched in X Search citations.",
    },
    "ja": {
        "type": "報告の種類",
        "behavior": "報告された現象",
        "steps": "再現手順の候補",
        "expected": "期待される動作",
        "missing": "確認が必要な情報",
        "tests": "受け入れテスト",
        "source": "出典",
        "reported": "報告",
        "inferred": "AIの提案",
        "unknown": "未確認",
        "assumption": "仮定",
        "given": "前提",
        "when": "操作",
        "then": "期待結果",
        "demo": "固定デモ",
        "paste": "直接入力",
        "x": "X投稿",
        "note": "架空の報告と固定の出力例です。APIは呼び出していません。",
        "review": "レビュー用の下書きです。現象の再現確認とテストの実行は行っていません。",
        "verified": "X Searchの引用情報と投稿IDが一致しました。",
    },
}

JA_TYPES = {
    "Bug Report": "不具合報告",
    "Feature Request": "機能要望",
    "Usability Issue": "使いやすさの問題",
    "Insufficient Information": "情報不足",
}


def report_type(draft: Draft) -> str:
    kind = draft.issue.report_type
    return kind if draft.language == "en" else JA_TYPES[kind]


def present(draft: Draft) -> dict:
    return {
        **draft.model_dump(),
        "kind": report_type(draft),
        "labels": LABELS[draft.language],
        "url": draft.url,
    }
