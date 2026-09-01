# Merged Review v4

## Metadata
- Sources: `docs/audits/operator-findings-20260831-1034-phase-machine-standalone-continuation.md` (audited ref `a9527a2be51e0c517a60711323003c3198f4e0d6`), `docs/audits/operator-findings-20260831-1050-report-commit-grammar.md` (audited ref `07df05fab8488c2f5d913692e4e0d1cf80ce4e28`)
- Native finding types: `OP`
- Types not included: `CR`, `LCR`, `PR`, `UX`, `CONV`, `LEG`, `VAULT`, `IV`, `EFF` — no active row of those types is in this selection
- Coverage caveats: both sources are operator findings measured while driving the learning-ingest Review Cycle on macOS with the pinned Python 3.14.5 venv and Node 22. Neither source audited the toolkit broadly; each records exactly the defect that blocked the cycle in front of it. Nothing here re-audits the learning-ingest delivery itself, whose own open rows stay in their own reports.

## Summary

Three operator findings, all ❌ critical, all in the same class: **a toolkit contract that the
toolkit's own published surface or workflow cannot satisfy.** They were measured in sequence while
driving one Review Cycle to completion, and each one blocked it.

The phase-machine finding stops a standalone Goal package from ever re-entering a bounded run after
any stop. The two grammar findings stop the report-content contract from going green — one because
the published templates produce a shape the reader refuses, the other because two already-committed,
immutable reports carry that shape and cannot be edited.

They are not duplicates of each other: different files, different mechanisms, different repairs. They
are grouped here only so one guide can plan all three.

## Legal stop-lines

None. No source raises a regulatory or consumer-law stop-line.

## Finding projection

| Source finding | Native type | Area | Severity | Location | Problem/evidence | Recommendation |
|---|---|---|---|---|---|---|
| `docs/audits/operator-findings-20260831-1034-phase-machine-standalone-continuation.md#OP-01` | `[OP]` | delivery phase machine | `critical` | `references/review-cycle-phase-contract.py:1706` (with `:489`, `:560`) | `ContinuationPackageIdentity` validates `parent_cycle` with an unconditional `_exact_markdown_path`, while `TerminalPackageContext` and the package-context normaliser both exempt the `STANDALONE_PARENT_CYCLE` sentinel; `rehydrate_continuation` requires the two values to be equal, so a standalone Goal package can never rehydrate. Controlled probe differing only in `parent_cycle`: parented `accepted`, standalone refused. Measured live — this cycle's round 2 could not be admitted after round 1 stopped at a global gate. | Exempt the standalone sentinel on the continuation arm exactly as the two sibling sites already do, add no new state store, and cover the standalone arm with an end-to-end regression test. |
| `docs/audits/operator-findings-20260831-1050-report-commit-grammar.md#OP-01` | `[OP]` | report templates | `critical` | `impl-verify/SKILL.md:321`, `start-impl/SKILL.md:315` | `report_result_commit` matches the declared result commit only as a backticked full SHA, and the established corpus follows that convention, but both published templates show the SHA unbackticked. An author following either template verbatim produces a report the reader refuses; two consecutive rounds of this cycle did exactly that. | Publish in each template exactly the shape its own reader accepts, so following the template cannot produce a refused report. |
| `docs/audits/operator-findings-20260831-1050-report-commit-grammar.md#OP-02` | `[OP]` | committed-artifact grammar | `critical` | `tests/test_report_content_contract.py::report_result_commit` | The two reports carrying the refused shape are committed and immutable, so the corpus cannot be greened by editing them, and the resulting red regression fails the `quality gates` global check that `accept_verification` requires — stopping every later verification of the package. `references/committed-artifact-repair.md` step 1 governs this: teach the checker, never the artifact. | Accept both the backticked and the bare full-SHA forms with unchanged single-match strictness, admitting no short SHA, no second commit line, and no SHA inside prose. |

## Quick wins

`docs/audits/operator-findings-20260831-1050-report-commit-grammar.md#OP-01` is a two-line documentation correction in two skills, and its reading is a one-line
executable check. It is the cheapest of the three and it stops the defect recurring, but on its own
it greens nothing — the already-committed reports still carry the old shape.

## Strategic recommendations

Repair `docs/audits/operator-findings-20260831-1050-report-commit-grammar.md#OP-02` and `docs/audits/operator-findings-20260831-1050-report-commit-grammar.md#OP-01` together and in that order of dependence: the reader change is
what returns the corpus to green, and the template change is what stops the next report re-entering
the same state. Neither is complete without the other.

`docs/audits/operator-findings-20260831-1034-phase-machine-standalone-continuation.md#OP-01` is independent of both and can be implemented in parallel by a different owner; it
touches one file those two never open.

## Invariants to protect

- No new registry, event log, sidecar, cache, or second lifecycle state store — from
  `docs/audits/operator-findings-20260831-1034-phase-machine-standalone-continuation.md`'s own requested outcome and from CLAUDE.md's standing rule.
- No committed lifecycle artifact is edited, renamed with edits, or deleted; the repair for a
  refused committed shape is a reader change, per `references/committed-artifact-repair.md`.
- The reader's single-match strictness stays: exactly one declared result commit per report, full
  40 hex characters, never a short SHA and never one lifted from prose.
- Every existing accepted shape keeps working; these are additive admissions, not replacements.

## Merge notes

The two sources do not disagree anywhere. They were written by the same orchestrator hours apart and
each records a distinct mechanism, so nothing had to be reconciled and no winner was chosen.

Both sources number their first finding `OP-01`. Those are two different findings in two different
reports; the exact `path#ID` refs above are the identities, and any downstream card must cite them
in full rather than by bare ID.

## Projection boundary
- Lifecycle role: presentation only; never a root or effect source; legal only as the initial entry projection/work source.
- Delivery provenance: retain the ordered original report paths and native refs in the downstream guide.
- Outcome provenance: only an original report, then its newest emitted effect report, may be measured.

## Handoff
- Source: `docs/audits/operator-findings-20260831-1034-phase-machine-standalone-continuation.md`, `docs/audits/operator-findings-20260831-1050-report-commit-grammar.md`
- Scope: `docs/audits/operator-findings-20260831-1034-phase-machine-standalone-continuation.md#OP-01`, `docs/audits/operator-findings-20260831-1050-report-commit-grammar.md#OP-01`, `docs/audits/operator-findings-20260831-1050-report-commit-grammar.md#OP-02`
- State: `reviewed`
- Evidence: `6c2b8eb`; both sources committed and staged-role gated at exit 0; each source's own reading re-run verbatim from its committed text at exit 0
- Next: `/impl-guide docs/audits/merged-review-v4.md medium`
