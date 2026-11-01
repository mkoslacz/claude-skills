# Pragmatic Review — v39

## Review moment
- **Date:** 2026-11-01 13:16:44
- **Branch:** claude/delivery-overhead-cuts-20261013
- **Commit:** d37dc559c5e996322176eb6e8e6cea8c42de3be6 — docs: reserve planned dispatch c21-w2 for wave 2 of docs/impl-guides/pragmatic-review-report-v38-impl-guide-20261101-0950.md
- **Scope:** one toolkit defect a consumer reported. The Litoralul website session reported it on 2026-11-01 against `tools/wave_driver.py` `launch-outcome`, and it is admitted into the running 16.11.0 cycle. The subject is how `launch-outcome` reads the verification report's `## Verification moment` → `Impl guide` field. It is judged under G-48 (`docs/audits/operator-decisions-20261022-1712-pipeline-defect-review-and-wave-2-close.md#G-48`), which prefers removal or reuse over new machinery.
- **Evidence:** the readings and the prototype are under `R39` = `/Users/botmateusz/workspaces/claude/claude-skills/.plumbrule/tmp.noindex/evidence/c21-20261101/v39/`. `R39/fix.patch` is the proposed diff, prototyped in a `git clone --shared` at `d37dc559`. This checkout was only read.
- **Reviewer:** Claude (pragmatic-review skill)
- **Toolkit version:** 16.10.0

## Summary

`launch-outcome` is the only reader of a verification report's `Impl guide` field that runs a private parser. That parser is `re.findall` over code spans, so it accepts only a backticked path. Every sibling reader takes the field through `.strip("` ")`, and so does the Source-tuple binding `report_preflight.source_errors`, which `launch-outcome` runs five lines earlier. The `impl-verify` template writes the field bare: `- **Impl guide:** {path to guide}`. A verifier that follows the template therefore commits an immutable report that `source_errors` accepts and `launch-outcome` refuses, so no protected closing outcome can be launched from it. In this repository, 38 committed verification reports carry a bare path. `CR-01` replaces the private parser with the siblings' reading: one changed file, +1/−3, plus one test that only adds lines. The template stays unchanged.

## Findings

| ID | Area | Severity | Location | Price | Breaks if removed | Recorded justification | Proposed subtraction |
|----|------|----------|----------|-------|-------------------|------------------------|----------------------|
| CR-01 | 6 | ❌ crit. | `tools/wave_driver.py` `launch_outcome`: the `bound_guides = re.findall(r"`([^`]+)`", report_preflight._field(moment, "Impl guide") or "")` reading, before the refusal `verification must bind exactly the supplied guide`. Test home: `tests/test_wave_driver.py` `LaunchOutcomeTests`. | **Every closing outcome over a template-following verification is blocked.** The `impl-verify` template (`impl-verify/SKILL.md`, the `- **Impl guide:** {path to guide}` line, the field's only occurrence there) writes the path bare. On such a report, `launch-outcome` exits 2 with `wave driver: WAVE_DRIVER_OUTCOME: verification must bind exactly the supplied guide`. This was reproduced at `d37dc559` by the new test, which runs the shipped CLI on a fixture whose only change is the bare field. The report is immutable, so the refusal is permanent for it. **Count:** among the 210 committed `docs/impl-guides/*verify-report*.md` reports that carry the field, 171 are backticked and 39 bare. Of the 39, 38 are bare paths and 1 is prose (`…-verify-report-20260909-2303.md`); the shell loop and every reading are in `R39/readings.txt`. The parser is the only one of its kind. `round_evidence.py:2061`, `reader_dependencies.py:439` and `:557`, and `reader_adjudications.py:53` and `:246` all read the field with `.strip("` ")`. `round_close._report_guide_links` reads it through `_entries`, backticked else comma-split. `report_preflight.source_errors` binds it with `.strip("`")`. | **Nothing.** The canonical comparison against `--guide` stays, so a bare field naming another committed guide is still refused with the same exit 2 and message (the test's second half). A field holding two code spans strips to ``a.md`, `b.md``, which is not equal to any single canonical path, so it is still refused. That was checked with `finding_guard._canonical_artifact_path` → `False`. The `len(bound_guides) != 1` conjunct becomes vacuous. Deleting it would take the hunk to −7/+2, outside the inline bound, and it is left to the next edit of these lines. | **None.** `git log -S` on the parser line returns only `036d3ce4` (2026-10-15, "launch-outcome assembles a closing outcome owner's protected launch [IMPL-5]", executed by a delegated Codex writer). Its message records no reason to read the field differently from its siblings. | **Reuse the siblings' reading** (`R39/fix.patch`: `tools/wave_driver.py` +1/−3; `tests/test_wave_driver.py` +29/−0, added lines only). Replace the three-line `re.findall(...)` with `bound_guides = [(report_preflight._field(moment, "Impl guide") or "").strip("` ")]`; the canonical comparison below it is unchanged. The new test `test_launch_outcome_binds_a_bare_impl_guide_field` has two parts. (1) It commits the fixture verification with a bare `Impl guide` and asserts `launch-outcome` returns `(0, "ok")`. (2) It asserts that `--guide` naming another committed guide still returns exit 2 with the exact stderr refusal line. **Template unchanged:** backticking it would leave the 38 committed bare reports here, and every consumer's committed ones, still blocked. It would also be a 2-byte edit to a `delivery`-family mandatory-path file (24,393 B of ceiling headroom), which forces a context-budget re-record. **Rejected:** a new tolerant parser or a shared helper. Five siblings already read the field one way, and this aligns the sixth with them. |

## Expected effects

| Finding | Observable | Read how | Value at emission |
|---|---|---|---|
| `docs/audits/pragmatic-review-report-v39.md#CR-01` | Whether `launch-outcome` binds a verification report whose `Impl guide` field is a bare path, while still refusing a bare field that names another guide | `python3 -m unittest tests.test_wave_driver.LaunchOutcomeTests.test_launch_outcome_binds_a_bare_impl_guide_field` — run from the repository root under the published gate's interpreter. The observable is unittest's own result line, an exact structural reading. | At `d37dc559`: `FAILED (errors=1)`, because the test is absent. With only the `tests/` half of `R39/fix.patch` applied: `FAILED (failures=1)`, `(2, None)` against `(0, 'ok')`, stderr `wave driver: WAVE_DRIVER_OUTCOME: verification must bind exactly the supplied guide`. With the whole patch: `OK`. |

## Priced and kept

| Subject | Price | Why it stays | Evidence |
|---|---|---|---|
| The `launch-outcome` guide-binding refusal itself | One string comparison per launch | It stops a closing outcome from launching against a verification of another guide. The new test's second half pins it, and no existing test did: `grep -rn "verification must bind exactly" tests/` returned 0 at `d37dc559`. | `tools/wave_driver.py` `launch_outcome` |
| The `impl-verify` template's bare `Impl guide` line | 0 B; changing it would cost a `delivery` context re-record | Every reader accepts it once `CR-01` lands. Changing it would not unblock any committed report. | `impl-verify/SKILL.md`; the census in `CR-01` |

## Additive recommendations found and dropped

- A census test that fails when a new reader of `Impl guide` parses the field differently from `.strip("` ")`. It is new machinery for one defect, and the six readers are listed in `CR-01`.

## Handoff
- Source: `operator request 2026-11-01 (Litoralul website session report)`
- Scope: `CR-01`
- State: `reviewed`
- Evidence: `d37dc559c5e996322176eb6e8e6cea8c42de3be6`
- Next: the inline repair route, `references/inline-repair.md`, for the running 16.11.0 cycle, after admission under G-64 (`/add-to-cycle docs/audits/pragmatic-review-report-v39.md`). Stage the two files of `R39/fix.patch` and run `python3 <resolved-toolkit>/tools/lifecycle_gate_dispatch.py --root . --commit-index --inline-repair docs/audits/pragmatic-review-report-v39.md#CR-01 --message-file <file>`. Close with an eight-cell `landed` row whose `Value at decision` records this row's `Read how` at `<commit>^` and at `<commit>`.
