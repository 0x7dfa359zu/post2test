# Display two invoice numbers side by side when amounts match

**Report type** · Feature Request

> Draft for review. The behavior has not been reproduced and the tests have not been run.

## Reported behavior · Report

When the billing amounts are the same, display the numbers of two invoices side by side.

> 請求金額が同じときに、2枚の請求書の番号を横に並べて表示してもらえませんか？

## Expected behavior · Report

When invoice amounts are the same, show the two invoice numbers side by side.

## Missing information · Unknown

- In which screen or list should the side-by-side invoice numbers appear?
- How should the numbers be formatted or separated when shown side by side?
- What should happen if more than two invoices share the same amount?

## Acceptance tests · AI suggestion

- [ ] **Given** Two invoices exist with identical billing amounts · **When** The relevant list or view is opened · **Then** The two invoice numbers are shown side by side
- [ ] **Given** Invoices with differing billing amounts · **When** The relevant list or view is opened · **Then** Invoice numbers are not forced into side-by-side display for those items

## Source

Pasted text
