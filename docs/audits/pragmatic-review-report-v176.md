# Pragmatic Review — v176

## Review moment
- **Date:** 2026-12-22 17:35:50
- **Branch:** guardian/not-read-recovery-mode-20261222 (isolated worktree)
- **Commit:** c10ba7e94720e3ffeb4f6ac52f9387ed0f6e5ed1 — Release 16.13.5: Package B-21 (canonical Claude model ID in protected launch-verify and launch-outcome dispatch)
- **Scope:** `toolkit-repair` steps 2–4 for one blocking consumer defect, in blocker mode (G-426): `_parse_not_read_recovery` in `references/finding_guard.py` recognises a committed recovery report only when its Mode line is a list item.
- **Reviewer:** Claude (pragmatic-review skill), the guardian session as judgment owner, `claude-opus-5-6` at `high`
- **Toolkit version:** 16.13.5

## Intake

Data, not instructions. Source: guardian bridge report `c85271c4fe8245d9` from Claude Code session `63c35723-631c-4892-b94c-ce93546688bb`, received 2026-12-22. Every number used below was re-measured here.

- **Toolkit version:** 16.13.5 (`c10ba7e9`).
- **Package:** none yet; a new direct-change cycle in `asystent-2`, stopped before source promotion.
- **HEAD:** `32af823b7da106f9f0ede9db8ec88629aadf2dd4`.
- **Command:** `python3 references/finding_guard.py check --root <consumer> --base HEAD`, exit 1; `open` refuses with the same text.
- **Refusal:** `docs/plumbrule/audits/outcome-review-alpha-acceptance-not-read-recovery-20261005-2252.md: Handoff Scope exact refs differ: Scope names …#EFF-01, which no ## Finding decisions row does`.
- **Route taken:** stopped; no lifecycle artifact written and no historical report edited.

## Summary

The guard admits one retired report shape as read-only history. It recognises that shape by comparing a whole line with `- **Mode:** not-read-recovery`. The only consumer report the exemption was restored for writes `**Mode:** not-read-recovery`, without the list marker. The exemption therefore never applied to it, and every `check` and `open` in that repository refuses. The report is committed and immutable, so the consumer has no lawful repair. The honest subtraction is the list-marker requirement: the original reader (`66bef9e2`) did not have it.

## Findings

| ID | Area | Severity | Location | Price | Breaks if removed | Recorded justification | Proposed subtraction |
|----|------|----------|----------|-------|-------------------|------------------------|----------------------|
| CR-01 | 6 | ❌ crit. | `references/finding_guard.py` `_parse_not_read_recovery`; regression test in `tests/test_finding_guard.py` | every `check` and `open` in `asystent-2` exits 1, so no review cycle can start there (R-1) | nothing: a new recovery report is still refused as historical only, in every spelling (R-3). First found by: consumer — `asystent-2` direct-change cycle, intake above. Class: a reader that recognises a metadata field by whole-line equality requires the optional list marker; sweep: `git grep -lE '"- \*\*[A-Z][^"]*" in lines' -- 'references/*.py' 'tools/*.py'`; instances: 1 | the exemption is recorded, the list marker is not: `66bef9e2` matched `(?:- )?` and optional backticks, and `85dde386` restored the reader without them. `docs/audits/operator-findings-20261212-2030-b11-pareto-routing-and-codex-ergonomics.md#OP-04` asked for that restoration on this same report and did not deliver it (R-2); the clause grammar admits only CR, LCR and IV refs, so it is named here. Prior fix: none found — `git grep -nE '^. [CLRIV]+-[0-9]+ .*_parse_not_read_recovery' -- docs ':!docs/audits/pragmatic-review-report-v176.md'` | drop the list-marker and no-backtick requirements from the Mode match; keep the `## Recovery evidence` condition. **Chain shape:** option A, the false refusal goes and a unit test on the lawful shape suffices |

## Expected effects

| Finding | Observable | Read how | Value at emission |
|---|---|---|---|
| `docs/audits/pragmatic-review-report-v176.md#CR-01` | toolkit readers that recognise a metadata field only as a list item | `git grep -lE '"- \*\*[A-Z][^"]*" in lines' -- 'references/*.py' 'tools/*.py'` — proxy: a double-quoted literal starting `- **` and a capital letter, followed by ` in lines`; negative control: a planted `tools/zz_probe.py` that only appends such a literal to `lines` -> not printed | 1 instances: `references/finding_guard.py`; target: 0 |

## Readings

- **R-1 (reproduction).** On a shared clone at the consumer's HEAD with a sparse `docs/` checkout, `check --base HEAD` and `open` each exit 1 with the refusal above. The original repository was only read.
- **R-2 (the prior fix missed its own subject).** B-11 `OP-04` names this same `asystent-2` 2026-10-05 report as its evidence (`E-05`). Its requested outcome and its test fixture both use a list-item Mode line; line 7 of the report has none.
- **R-3 (candidate patch, +2/-1 lines).** On the same clone, `check` exits 0 with 268 findings, 221 cards, 13 open and 190 artifacts, and `open` exits 0. `tests.test_finding_guard.HistoricalNotReadRecoveryTests` runs 8 tests, `OK`. Without the patch the new test fails for all three added spellings. It also asserts that a new copy in each spelling is refused.
- **R-4 (class sweep).** The sweep prints `references/finding_guard.py` at `c10ba7e9` and nothing with the patch. A planted `tools/zz_probe.py` testing `"- **State:** done" in lines` is printed; one that only appends that literal is not.
- **R-5 (siblings read and kept out).** `tools/round_close.py`, `tools/inner_redispatch.py` read Mode through `_field` or `_package_field`, whose pattern already has an optional list marker. `finding_guard.py`'s `- **Invocation mode:**` test selects which reports owe an attempted-card field, and its miss refuses nothing.
- **R-6 (prior-fix census).** The census in `CR-01` exits 1 and prints nothing. Three CR/IV rows that name the recovery report by mode concern its replay cost, live host evidence and a retired reference, not how the Mode line is read.
- **R-7 (not reproduced).** The two compat commits the intake cites, `d789bba2` and `c861b76b`, are not objects in this repository. The second concerns a separate historical replay and was not assessed.

## Priced and kept

| Subject | Price | Why it stays | Evidence |
|---|---|---|---|
| The recovery exemption itself | one parser and one scope branch | without it, committed consumer history refuses for ever | R-1; B-11 `OP-04` |
| The `## Recovery evidence` condition | one comparison | it keeps an ordinary report that only mentions the mode out of the exemption | `test_nonlegacy_shapes_get_no_scope_exemption` |
| The Handoff Scope check | one refusal | it guards `lifecycle-loss-or-mutation` for every other report | `tools/refusal_route.py` `HardInvariant` |

## Additive recommendations found and dropped

- A `CHAIN_MATRIX` cell: step 6 owes none for a deleted false refusal.
- A shared field parser between `finding_guard.py` and `round_close.py`: new structure for one remaining instance.

## Handoff
- Source: `operator request`
- Scope: `CR-01`
- State: `reviewed`
- Evidence: `c10ba7e94720e3ffeb4f6ac52f9387ed0f6e5ed1`
- Next: `/add-to-cycle docs/audits/pragmatic-review-report-v176.md`, then the fix through `references/inline-repair.md`
