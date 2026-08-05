# Operator findings — the medium slate selected for delivery

**Generated:** 2026-08-05 08:02
**Toolkit version:** 5.10.1

## Purpose

The operator reviewed the 41 open `⚠️ medium` findings and selected a slate for delivery: six
priority items plus a cheap-hygiene batch. This report exists only to record **which** rows were
selected and why the selection stops where it does. It mints no new finding identity — every row
below is an exact reference to a finding that already exists, and the guide that follows plans those
original refs, not these bullets.

## Selected — priority (7 refs, 6 items)

| Original ref | Why it was selected |
|---|---|
| `docs/impl-guides/code-review-report-v11-impl-guide-20260804-1951-verify-report-20260804-2256-impl-guide-20260804-2305-verify-report-20260805-0116.md#IV-05` | The only finding in the whole set that breaks something **today**: the HEAD-equal branch this remediation added hard-fails a branch creation, a tag push, and a repository's first push. All three passed before the round. |
| `docs/audits/code-review-report-v11.md#CR-08` | `probe_runner` does not enforce the containment its own docstring declares; a spec naming `../outside/victim.txt` rewrote a file outside the root and returned `green-control`, exit 0. The spec is authored by one agent and executed by another — a cross-agent trust boundary this loop crossed thirty-odd times. |
| `docs/audits/code-review-report-v11.md#CR-10` | A failed restore escapes as a raw traceback: the tree stays corrupted, every already-measured probe result is discarded before the table prints, and nothing names the file left mutated. Same file and same theme as `CR-08`. |
| `docs/audits/code-review-report-v11.md#CR-65` | The repository's only vulnerability alarm passes on a report that declares five vulnerabilities it never mapped. |
| `docs/audits/code-review-report-v11.md#CR-06` | Sibling of the `CR-07` fix this loop shipped, deliberately excluded from that scope. A gate that prints `ok` while comparing nothing, and writes a file while doing it. |
| `…-verify-report-20260805-0116.md#IV-02` | `cssStr` still admits a CSS-string terminator. Escalated on reading: the payload is U+000C, not the quote class the last fix covered, and it reproduces the full-viewport overlay end-to-end in real Chrome. |
| `docs/audits/code-review-report-v11.md#CR-68` | Stored XSS in the generated prototype: `anchor.page` is client-written, stored in Firestore, and reaches `location.assign` via `#c=<id>` with `javascript:` intact. The most dangerous row in the forty-one, rated medium only because it sits in a template. |

## Selected — hygiene batch (6 refs)

| Original ref | Shape |
|---|---|
| `docs/audits/code-review-report-v11.md#CR-22` | A `.gitattributes` rule protecting 0 of 945 files, because its path moved. |
| `docs/audits/code-review-report-v11.md#CR-24` | A dead `brain-memory/codex-setup/` — two competing installers, no signal which is live. |
| `docs/audits/code-review-report-v11.md#CR-19` | Two shared references unreachable from any instruction, and both state things that are false. |
| `docs/audits/code-review-report-v11.md#CR-17` | A README publishing floors that are not the enforced ones **and instructing readers to defend the published numbers**. |
| `docs/audits/code-review-report-v11.md#CR-28` | Standing-approval breadth: `cp *`, `find *`, `cd *`. |
| `docs/audits/code-review-report-v11.md#CR-29` | `git stash*` approved as reversible; `drop` and `clear` are not. |

Every one is the same shape: **text that reads as enforced and is not**. That is the class this
whole cycle has been tracking, so the batch is cheap in effort and on-theme in value.

## Considered and deliberately not selected

- `…-verify-report-20260805-0117.md#IV-02` — the fence's fourth manifestation. Not carded: this is
  the third delivery cycle on that invariant and the subject-recurrence gate is owed an operator
  decision about **approach**, not a fourth patch. Corpus blast radius is zero today.
- `…-verify-report-20260805-0117.md#IV-01` — `IMPL-3`'s unmeetable DoD. Not work at all; a
  `discharged` decision row is the contract's answer and only the operator may confirm one.
- `…-verify-report-20260805-0116.md#IV-03` — the shipped CI template silently skipping previews.
  Real and small, but it was not among the six the operator approved, and widening an approved slate
  silently is exactly what this toolkit exists to catch. Named here so the omission is visible.
- `CR-16` (the 1,403-LOC split) — deferred twice by operator triage; a third deferral should be a
  decision row, not another silent pass.
- `CR-37`, `CR-13` — real and large; each deserves its own round.
- `CR-11`, `CR-14`, `CR-15`, `CR-21`, `CR-23`, `CR-27`, `CR-32`, `CR-33`, `CR-35`, `CR-36`,
  `CR-66`, `CR-67` — housekeeping and meta-process, left to the next full audit.

## Handoff
- Source: `operator selection over the 41 open medium findings`
- Scope: `none — this report mints no findings; it records a selection over existing refs`
- State: `reviewed`
- Evidence: `uncommitted`
- Next: `/impl-guide docs/audits/operator-findings-20260805-0802.md`
