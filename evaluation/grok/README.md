# What did Grok add to a one-sentence feature request?

**Grok kept the Japanese quote intact and classified the report as a feature request. One of its two proposed tests needs clarification.**

The fictional report asks whether two invoice numbers can appear side by side when the amounts match. It says nothing about duplicate payments.

> 請求金額が同じときに、2枚の請求書の番号を横に並べて表示してもらえませんか？

Grok titled the English issue **Display two invoice numbers side by side when amounts match**. It asked three follow-up questions, including what to do when more than two invoices share an amount.

[Read the rendered draft](draft.md) · [Inspect the prompt](prompt.txt) · [Inspect the first reply](response.json) · [Run the checks](../../tests/test_grok_chat.py)

## Which test would I keep?

| Grok's proposed behavior | Review |
| --- | --- |
| Show both numbers together when amounts match. | Keep. This follows directly from the request. The screen still needs to be specified. |
| Avoid forcing the same layout when amounts differ. | Ask first. The report leaves that case open. A reviewer might also want to compare unequal totals. |

The second suggestion is a reasonable question for a product owner. Turning it directly into a requirement would narrow the feature without the reporter's input. Post2Test labels both tests **AI suggestion** in the export. The draft makes no claim that anyone paid twice.

## How the check worked

On 16 December 2026, an AI assistant operated the free Grok Chat website at my request. It submitted one prompt in a new private chat in **Fast** mode. The underlying model version was unspecified. The input used Post2Test's [English instructions](../../src/prompts.py), the [Issue schema](../../src/schemas.py) as plain text and the Japanese quote from the [invoice example](../../samples/invoices.json). No example answer was included. The first reply was saved without corrections.

| Check on the saved reply | Observation |
| --- | --- |
| Strict Issue and Draft validation | Both passed |
| Source fidelity | The quote matched the entire Japanese report |
| Classification and expectation | Feature Request, reported |
| Reproduction steps | None invented |
| Proposed questions and tests | Three questions and two tests |
| Local Markdown export | Reproduces [draft.md](draft.md) |

The source and schema checks are automated. The interpretation of the second test is a separate editorial review.

## Replay the result offline

After installing the project's dependencies, run this from the repository root.

```sh
python -m pytest -q tests/test_grok_chat.py
```

The tests validate the recorded reply with the application's own models and compare the export to the saved Markdown. They make no network calls. To try a fresh run, paste the contents of [prompt.txt](prompt.txt) into a new Grok chat. Results may vary.

This single example exercises the prompt and local validation. The run did not call the Responses API, enforce server-side Structured Outputs, use X Search or publish an issue. The [interactive demo](https://0x7dfa359zu.github.io/post2test/#invoices) still uses a fixed draft.

[Back to Post2Test](../../README.md) · [See the paired invoice image experiment](https://github.com/0x7dfa359zu/paper-to-ledger/tree/main/evaluation/grok)
