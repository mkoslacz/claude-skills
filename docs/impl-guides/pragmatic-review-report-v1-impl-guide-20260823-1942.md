# Implementation Guide — remove the duplicate pre-admission heading diagnostic

**Toolkit version:** 10.0.0
**Source:** `docs/audits/pragmatic-review-report-v1.md`
**Generated:** 2026-08-23 19:42:07 +0200
**Severity filter:** low
**Start profile:** default

`CR-01` becomes one card. Its subject has no prior implementation cycle: commit `22d41f0`
introduced the duplicate diagnostic but did not emit a finding or delivery attempt for it.

### IMPL-01: Remove the duplicate pre-admission semantic-heading diagnostic

**Source:** `docs/audits/pragmatic-review-report-v1.md#CR-01`
**Severity/Priority:** 💡 low
**Workstream:** A — pre-admission contract simplification
**Wave:** 1
**Reasoning tier:** standard

#### Context
`pre_admission_blocked_report_errors()` first rejects every H2 outside
`PRE_ADMISSION_BLOCKED_ALLOWED_H2`. The later
`PRE_ADMISSION_BLOCKED_SEMANTIC_HEADINGS` loop names three of those already-rejected H2 values a
second time. The duplicate only adds another error string; it cannot alter acceptance or refusal.

#### Reading at guide time
`rg -n 'PRE_ADMISSION_BLOCKED_SEMANTIC_HEADINGS\|contains semantic section' tests/test_report_content_contract.py \| wc -l`

Value at emission: `3`.

#### What to do
1. Delete `PRE_ADMISSION_BLOCKED_SEMANTIC_HEADINGS` and its trailing per-heading error extension
   from `tests/test_report_content_contract.py`.
2. Keep the general disallowed-heading guard as the only diagnostic path for those headings.
3. Preserve the canonical blocked form and the unmarked direct-admission form unchanged; adjust
   focused expectations only if they assert the removed duplicate wording.

#### Scope

- Files: `tests/test_report_content_contract.py`
- New files: none
- Dependencies: none

#### Definition of Done

- [ ] The removed symbol and duplicate diagnostic text no longer occur in the parser source.
- [ ] Each formerly specialized heading is still refused through the existing disallowed-heading
      diagnostic.
- [ ] A canonical pre-admission-blocked report and a valid direct-admission report retain their
      current acceptance behaviour.
- [ ] Focused contract tests, the full repository quality block, and the staged lifecycle gate pass.

#### Edge cases

- `## Expected effects`, `## Per-card verification`, and `## Holistic audit` each remain forbidden
  H2 headings even though their specialized diagnostic is gone.
- The removal changes no parser result for a canonical blocked report or a valid direct-admission
  report.

#### Test scenarios

- **Unit:** Each formerly specialized heading in an otherwise canonical pre-admission blocked
  fixture returns the general disallowed-heading error; a fixture without it remains accepted.
- **Integration:** `python3 -m unittest tests.test_report_content_contract` and
  `python3 references/finding_guard.py check --root . --base HEAD` both pass with the new guide and
  later implementation artifacts staged.

#### Dependencies

- Blocked by: none
- Blocks: nothing

## Execution plan

Runtime and workspace mode: resolved at execution time per `references/runtime-execution.md`.

### Guide execution wave 1 — `standard`

- **Agent 1 — Workstream A: pre-admission contract simplification** — IMPL-01 — files:
  `tests/test_report_content_contract.py` — complexity: S — reasoning: standard

### Guide execution wave 2 (sequential) — integration

- Run focused contract tests, the documented repository block, staged lifecycle gate, and commit the
  immutable implementation artifact.

| Guide execution wave | Agents | Cards | Complexity | Reasoning | Start profile | Dependencies |
|---|---|---|---|---|---|---|
| 1 | 1 | IMPL-01 | S | standard | default | none |
| 2 | 1 sequential | integration | S | standard | default | wave 1 |

## Handoff

- Source: `docs/audits/pragmatic-review-report-v1.md`
- Scope: `docs/audits/pragmatic-review-report-v1.md#CR-01`
- State: `planned`
- Evidence: `uncommitted`
- Next: `/start-impl docs/impl-guides/pragmatic-review-report-v1-impl-guide-20260823-1942.md`
