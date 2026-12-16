# Post2Test

**Turn an X post into a GitHub issue and acceptance tests.**

Paste a report or link one public X post. Review the original beside a draft that separates **what the reporter saw**, **what to try** and **what to ask next**. Copy the result as GitHub Markdown. You decide what gets filed.

**[Try the interactive demo](https://0x7dfa359zu.github.io/post2test/)** · [Run locally](#try-it-without-an-api-key) · [Use Grok](#run-it-with-grok) · [日本語](README.ja.md)

**[Grok Chat test](evaluation/grok/)** · One Japanese feature request, three questions and two proposed tests. See why one test needs clarification. The run used the free chat interface. The app's API path remains untested with a live model.

## Demo

**No install required.** Download [the standalone demo](docs/index.html) using GitHub’s **Download raw file** button and open it in a browser. It works offline. To process your own reports, use the local app below.

The app opens with a fictional booking report and its fixed draft. Switch samples or change the report and output languages independently. No key, account or model request is needed for these examples.

![Post2Test displaying a fictional booking report with evidence, proposed steps, unanswered questions and two acceptance tests](docs/images/demo-en.png)

## Before and after

> I canceled my booking, but when I refresh the page, it comes back.

**Canceled booking reappears after refresh** · Bug Report

| What belongs in the issue? | Fixed example |
| --- | --- |
| Report | A canceled booking appears again on refresh. |
| AI suggestion | Check whether cancellation also survives signing out and back in. |
| Unknown | Did a confirmation appear? Which browser and app versions were used? |

Try **CSV leading zeros** to separate a displayed value from the raw file. Try **Insufficient information** to see why three questions can be more useful than invented reproduction steps.

Try [Invoice comparison](https://0x7dfa359zu.github.io/post2test/#invoices) for a feature request. Asking to compare two invoice numbers does not mean someone paid twice. The example draws on [a payment review case study](https://github.com/0x7dfa359zu/paper-to-ledger) and uses fictional text.

## Why Post2Test?

A user can describe a real symptom in one sentence. The same sentence rarely tells a maintainer which assumptions are safe to make. Post2Test keeps the evidence visible while you decide which steps and tests belong in the issue.

## Features

- Classify a report as a bug, feature request, usability issue or insufficient information.
- Read a short source quotation next to the summary. Review proposed steps and flagged assumptions.
- Distinguish an explicitly stated expectation from an inferred one. Ask up to three prioritized questions.
- Review proposed Given / When / Then tests as unchecked GitHub tasks.
- Choose English or Japanese output, keeping the original quotation in its source language.
- Preview, copy or download a UTF-8 `.md` file. No GitHub token is needed.

## Try it without an API key

Use Python 3.11 or newer (developed with 3.12). From the extracted project directory, run the following in a terminal on macOS or Linux.

```bash
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
python -m streamlit run app.py
```

On Windows PowerShell, use `py -3.12 -m venv .venv` and `.venv\Scripts\Activate.ps1` for the first two lines. Open [127.0.0.1:8501](http://127.0.0.1:8501). Stop the server with Ctrl+C.

Select a sample, click **日本語** next to **Report text** and keep **Output language** set to English. Check the original quotation in **Preview**, then open **Markdown**. The overview, translated drafts and tests in Demo are fixed examples.

## Run it with Grok

**Live generation sends data to the Grok API and can incur charges.** Obtain an API key from the [xAI console](https://console.x.ai/). In the project directory, make a local copy of `.env.example` named `.env`. Keep an existing `.env` if you have one.

```dotenv
XAI_API_KEY=
XAI_MODEL=grok-4.7
```

Enter the key after the first equals sign in the local file. You can instead set these variables in the server environment, which takes precedence. Restart Streamlit after changes. Never commit the key or enter it in a report.

| Mode | What happens when you choose **Generate issue** |
| --- | --- |
| Paste Text | One analysis request with no search tools. |
| X Post URL | One X Search request for the target post, then one analysis request only if the citation check passes. |

Review the draft and source before copying to GitHub. Editing input, switching mode or changing output language clears the live result. Preview, copy, download and page refresh never request generation.

## How it works

1. Streamlit serves a [small interface](ui/) with no frontend build step. Demo switching and export controls run in the browser.
2. For X links, [the client](src/grok_client.py) accepts HTTPS post URLs on X or Twitter. It discards tracking data and sends only a canonical link built from the numeric ID to Grok. The app never fetches a submitted URL directly.
3. The extracted post ID and an ID in API citation metadata must both match the requested ID. A URL in generated prose cannot pass. Missing text or a failed check leads back to **Paste Text**.
4. A separate tool-free request analyzes just the text. [Pydantic models](src/schemas.py) validate the response. Quotations that do not occur in the input are omitted. [Markdown export](src/markdown_export.py) uses the same draft as the preview.

## How Grok is used

The default [Grok 4.7](https://docs.grok.com/developers/grok-4-7) model combines access to [X Search](https://docs.grok.com/developers/tools/x-search) with [Structured Outputs](https://docs.grok.com/developers/model-capabilities/text/structured-outputs). The [Responses API](https://docs.grok.com/developers/rest-api-reference/inference/responses) receives a JSON schema for each step. An alternative `XAI_MODEL` needs support for the features you use.

The retrieval check follows the [official X post cookbook](https://github.com/xai-org/xai-cookbook/tree/main/examples/x-post-fact-check). It reads [citation metadata](https://docs.grok.com/developers/tools/citations) from `citations` or `url_citation` annotations. X Search has a two-turn limit and parallel tool calls are disabled. This bounds tool turns, not the number of posts a search may return. Each HTTP request has a 45-second I/O timeout and no automatic retry.

## Example output

Excerpt from the fixed booking example, ready to paste into an issue body.

```markdown
## Acceptance tests · AI suggestion

- [ ] **Given** a confirmed cancellation · **When** the page is refreshed · **Then** the booking is still canceled.
- [ ] **Given** a signed-in user has canceled a booking · **When** they sign out and sign back in · **Then** the booking is absent from their active bookings.
```

## Privacy and data handling

- The app keeps session data in memory. It has no database and does not intentionally log reports, responses or keys. Clipboard content and downloads are under your control.
- The server reads the key. Live requests use `store: false` to disable retrieval of saved Responses. Provider processing and retention policies still apply. Remove personal or confidential details before submitting.
- Reports are untrusted input. Search is limited to the retrieval step. No code in a report is executed. Review all generated content, including links and quoted text.
- The default server binds to loopback. This is a local tool without authentication or per-user spending controls. Keep a key-backed server private.

## Limitations

One post’s text only. No media, thread synthesis or bulk import. X Search may miss public posts. A citation match establishes the ID in the returned sources and cannot guarantee an exact transcription. Compare the retrieved text with the linked original. Pasted reports are limited to 12,000 characters.

Model output can contain mistakes. The app does not reproduce bugs, execute tests or publish issues. Fixed examples and mock tests do not measure live model quality or verify account access.

## Testing

```bash
python -m pytest -q
```

The API tests use local fixtures. The browser check is optional. To include it, install Playwright and Chromium, then run the suite again.

```bash
python -m pip install playwright
python -m playwright install chromium
python -m pytest -q
```

With Google Chrome already installed, you can use `BROWSER_CHANNEL=chrome python -m pytest -q` on macOS or Linux after installing Playwright. The browser test starts a temporary local server with a stubbed API.

After changing the interface or fixtures, run `python -m src.static_demo` to rebuild `docs/index.html`. For GitHub Pages, publish the `/docs` folder from the `main` branch. The static demo has no live input or server key.

## Roadmap

- More fictional examples for feature requests and ambiguous reports.
- Optional Markdown layouts for repository-specific issue templates.

## Contributing

Use fictional reports in tests and screenshots. Include a regression test for changes to citation checks, assumptions or export behavior. Please leave API keys and private reports out of issues and pull requests.

## License

[MIT](LICENSE) · Post2Test Contributors
