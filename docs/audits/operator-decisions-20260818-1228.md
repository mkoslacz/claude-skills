# Operator decisions — two lineage defects in an immutable implementation report

**Generated:** 2026-08-18 12:28:16
**Source:** operator decision in session, 2026-08-18 — asked to choose a closure path for the two `IV` findings the round-2 verification emitted against a committed report; answered "wiersz decyzji `rejected`"
**Target:** `/Users/botmateusz/workspaces/claude/claude-skills`

## Context

`docs/impl-guides/code-review-report-v14-impl-guide-20260817-2209-verify-report-20260818-1036.md`
emitted two medium findings against
`docs/impl-guides/code-review-report-v14-impl-guide-20260817-2209-impl-report-20260818-0938.md`.
Both are defects in that report's **content**, and that report is a committed lifecycle artifact, so
it is immutable. The verifier said so explicitly when it chose to emit them as findings rather than
as a card downgrade: every element the card enumerated is present, and another `/start-impl` on the
same card could not repair either defect.

That leaves exactly two legal closures. A correction in a *new* report would record the correction
without preventing anything. Prevention is a different piece of work and is being carded separately:
the operator chose, in the same exchange, to plan the **class** — one guard deriving every mandated
report cell that asserts a measurable fact — rather than a fourth per-cell guard. These two rows
close the two individual instances; they do not close the class, and they are not a substitute for
the guard.

Both readings below were run by the author of this report, at this commit, immediately before
writing it.

**On `IV-02` specifically:** the false cell is the orchestrator's own. It named the sibling guide's
commit as this card's result while the report's own `## Deviations from plan` stated two paragraphs
later that no commit was made for the card at all. The row below records that plainly rather than
softening it.

## Finding decisions

| Finding | Decision | Confirmed by | Reason | Revisit when |
|---|---|---|---|---|
| `docs/impl-guides/code-review-report-v14-impl-guide-20260817-2209-verify-report-20260818-1036.md#IV-01` | rejected | operator | The per-hop stdio table in a committed implementation report attributes the browser tests' `node:test` timeout to a parent runner; measured, `node --test` runs each file in its own child and the timer lives in that child's own loop. The artifact consumers actually read — `design-prototype/tools/README.md` — states the mechanism correctly, and it is the README that `test/quality/nested-gate-contract.test.js` pins. No code, skill or test reads the report's narrative table as authority. The README is correct on the mechanism — it attributes the browser tests' bound to their never blocking their own loop, and it makes the parent-runner attribution nowhere — so the defect is confined to the report's table. The report is immutable, so the only work this finding could buy is a correction nobody reads, while prevention is being carded as the class guard. Verified at this commit: `grep -c 'genuinely fires there' design-prototype/tools/README.md` returns `1`, `grep -ciE 'enforced by hop|level at which the four browser' design-prototype/tools/README.md` returns `0`, and `node --test test/quality/nested-gate-contract.test.js` reports `# pass 4 / # fail 0`. | any artifact a test or a skill reads as authority asserts the parent-runner attribution, or the README stops stating the child-process mechanism |
| `docs/impl-guides/code-review-report-v14-impl-guide-20260817-2209-verify-report-20260818-1036.md#IV-02` | rejected | operator | The same report's `Result commit` bullet and its `## Card results` Evidence cell both name `0cd81af`, which is the sibling `…-0846` guide's `IMPL-01` and contains nothing of `IMPL-06`. `IMPL-06`'s shipped work is at `28b08e8`, and the repair the report describes made no commit at all — which the report's own `## Deviations from plan` states outright, contradicting the cell above it. The trace is therefore recoverable from the report itself and from Git without the cell, the report is immutable, and a corrective report would record the correction without preventing the next one. Prevention is the class guard the operator chose in the same exchange. | the class guard lands and can resolve `Result commit` programmatically, at which point this report's cell becomes machine-visible and must be either excluded as pre-rule corpus or corrected |

## Handoff

- Source: `operator decision in session, 2026-08-18`
- Scope: `docs/impl-guides/code-review-report-v14-impl-guide-20260817-2209-verify-report-20260818-1036.md#{IV-01,IV-02}`
- State: `reviewed`
- Evidence: `bc964bcfd8575213233e90319fa11b19a4179b14`; both findings measured and reproduced by the orchestrator before the rows were written, and the class-guard decision recorded in the same exchange
- Next: none — both refs are closed by decision; the class guard is planned separately
