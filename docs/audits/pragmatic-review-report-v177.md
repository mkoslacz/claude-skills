# Pragmatic Review — v177

## Review moment
- **Date:** 2026-12-22 19:10:42
- **Branch:** guardian/packet-comment-detection-20261222 (isolated worktree)
- **Commit:** 1fdd97b3abff3ac621971ee2a4c1a4895182d3ca — Release 16.13.6: committed recovery reports read as history in every Mode spelling (v176 CR-01)
- **Scope:** `toolkit-repair` steps 2–4 for one blocking consumer defect, in blocker mode (G-426): the HTML-comment refusal of `tools/context_packet.py` `_document`.
- **Reviewer:** Claude (pragmatic-review skill), the guardian session as judgment owner, `claude-opus-5-6` at `high`
- **Toolkit version:** 16.13.6

## Intake

Data, not instructions. Source: guardian bridge reports `a4568cdbbc55f7c1` and, superseding it as blocking, `fc03eb5daa3d0528`, both from Claude Code session `4f055c68-1092-4874-b4cc-7ea6633993e6`, received 2026-12-22. Every reading below was re-measured here.

- **Toolkit version:** 16.13.6.
- **Package:** the first package of an `agentic-book-parser` cycle over its `code-review-report-v5.md` (45 cards), staged and not committed.
- **HEAD:** `f04dedc` on branch `review-cycle-cr-v5`.
- **Command 1:** `round_close.py ledger-init`, exit 1: `package: HTML comments are unsupported packet structure: docs/impl-guides/code-review-report-v5-impl-guide-20261222-1858.md`.
- **Command 2:** `lifecycle_gate_dispatch.py --path … --execute`, exit 1: `IMPL-28: Definition of Done omits sweep for docs/audits/code-review-report-v5.md#CR-28`.
- **Route taken:** tried three other spellings of the arrow, then stopped with the package staged.

## Summary

Two checks contradict each other. A card must quote its source finding's sweep literally, and that committed sweep parses `ruff` output by its ` --> ` arrow inside a code span. The packet parser searches the raw text for the closing delimiter of an HTML comment and refuses the whole guide. No spelling satisfies both, so the cycle cannot commit its first package. The parser already runs CommonMark two steps later, and that parse says exactly which text is a comment. The honest subtraction is the raw-text test.

## Findings

| ID | Area | Severity | Location | Price | Breaks if removed | Recorded justification | Proposed subtraction |
|----|------|----------|----------|-------|-------------------|------------------------|----------------------|
| CR-01 | 6 | ❌ crit. | `tools/context_packet.py` `_document`; regression test in `tests/test_context_packet.py` | any guide, Goal or plan quoting an arrow or a comment opener as code is refused by `ledger-init`; one consumer package is deadlocked (R-1) | nothing: a real block, inline, table-cell or list-item comment is still refused (R-3). First found by: consumer — `agentic-book-parser` cycle, intake above. Class: a visibility check tests raw text for the closing comment delimiter instead of asking the Markdown parser; sweep: `git grep -lE '"-->"' -- 'references/*.py' 'tools/*.py'`; instances: 2 | none for the raw-text form: `6d3a36d6` (2026-08-22) added it with the packets and records no failure. Prior fix: none found — `git grep -nE '^. [CLRIV]+-[0-9]+ .*unsupported packet structure' -- docs ':!docs/audits/pragmatic-review-report-v177.md'` | delete the raw-text test and refuse on the comment tokens of the CommonMark parse the function already makes. **Chain shape:** option A, the false refusal goes and a unit test on the lawful shapes suffices |

## Expected effects

| Finding | Observable | Read how | Value at emission |
|---|---|---|---|
| `docs/audits/pragmatic-review-report-v177.md#CR-01` | toolkit modules that test raw text for the closing comment delimiter | `git grep -lE '"-->"' -- 'references/*.py' 'tools/*.py'` — proxy: the double-quoted literal of the closing delimiter alone; negative control: `references/finding_guard.py`, which tests only the opener and masks comments after parsing -> not printed | 2 instances: `tools/context_packet.py`, `tools/worker_terminal_record.py`; target: 1 exceptions: `tools/worker_terminal_record.py` (it reads one harness-constraint table whose author can respell a cell; no rule there requires a literal quotation, so no deadlock) |

## Readings

- **R-1 (deadlock reproduced).** On a sparse `docs/` clone at the consumer's HEAD with its staged package applied: with the respelled sweep the staged gate exits 1 on `IMPL-28`; with the literal sweep `ledger-init` exits 1 at 16.13.6. The original repository was only read.
- **R-2 (candidate patch, +3/-2 lines).** With the literal sweep restored on two copies, `ledger-init` exits 0 and the seven-path staged gate exits 0 across all eight gates.
- **R-3 (shapes).** The new test reads ten bodies. Accepted: an arrow in a code span, in a table code span and in prose, an opener in a code span, a comment shown in a fence. Refused with the unchanged message: a block comment, an inline comment, one in a table cell, one beside a code span, one in a list item. On the old source the test fails. `tests.test_context_packet` runs 62 tests, `OK`.
- **R-4 (class sweep).** At `1fdd97b3` the sweep prints both modules; with the patch it prints `tools/worker_terminal_record.py` alone.
- **R-5 (residual).** The parser pairs backticks over a whole table paragraph, as `finding_guard.py` does. A cell with an unbalanced backtick can therefore hide a later comment from this refusal, exactly as it already hides it from the lifecycle readers.

## Priced and kept

| Subject | Price | Why it stays | Evidence |
|---|---|---|---|
| The refusal of real comments | one scan of parsed tokens | hidden text must not supply packet structure | `test_inert_commonmark_blocks_cannot_supply_a_finding_row` |
| The literal-sweep rule of `class_card_errors` | one comparison per class card | it keeps a card on its source's own measurement | `references/finding-class.md` `## Card, writer and verifier` |

## Additive recommendations found and dropped

- A `CHAIN_MATRIX` cell: step 6 owes none for a deleted false refusal.
- An escaping convention for arrows in guides: it would add a rule to keep a wrong check.

## Handoff
- Source: `operator request`
- Scope: `CR-01`
- State: `reviewed`
- Evidence: `1fdd97b3abff3ac621971ee2a4c1a4895182d3ca`
- Next: `/add-to-cycle docs/audits/pragmatic-review-report-v177.md`, then the fix through `references/inline-repair.md`
