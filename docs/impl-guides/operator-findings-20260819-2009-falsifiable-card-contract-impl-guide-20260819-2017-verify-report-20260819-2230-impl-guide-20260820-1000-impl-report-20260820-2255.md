# Implementation Report — replayable report evidence and produced-report checks

**Delivery round:** not applicable — standalone target-IV replan with no Goal package

## Summary

- **Source guide:** `docs/impl-guides/operator-findings-20260819-2009-falsifiable-card-contract-impl-guide-20260819-2017-verify-report-20260819-2230-impl-guide-20260820-1000.md`
- **Source report:** `docs/impl-guides/operator-findings-20260819-2009-falsifiable-card-contract-impl-guide-20260819-2017-verify-report-20260819-2230.md`
- **Goal doc:** none — direct target-IV replan
- **First guide:** `docs/impl-guides/operator-findings-20260819-2009-falsifiable-card-contract-impl-guide-20260819-2017.md`
- **Parent cycle:** none — standalone target-IV replan
- **Severity floor:** low
- **Start profile:** default
- **Invocation mode:** initial/full
- **Verification feedback:** none — initial/full attempt
- **Previous verification-chain head:** none
- **Newest prior implementation evidence:** `docs/impl-guides/operator-findings-20260819-2009-falsifiable-card-contract-impl-guide-20260819-2017-impl-report-20260819-2156.md`
- **Attempted card subset:** `docs/impl-guides/operator-findings-20260819-2009-falsifiable-card-contract-impl-guide-20260819-2017-verify-report-20260819-2230-impl-guide-20260820-1000.md#IMPL-01`, `docs/impl-guides/operator-findings-20260819-2009-falsifiable-card-contract-impl-guide-20260819-2017-verify-report-20260819-2230-impl-guide-20260820-1000.md#IMPL-02`
- **Result commit:** `941e377b4b5216cf8adc2b6785affea98d15b47b`
- **Toolkit version:** 10.0.0
- **Runtime and workspace mode:** Codex collaboration API; shared working directory; one sequential workstream.
- **Reasoning tier applied:** Workstream A: `high` → GPT-5.6 Sol at `ultra` effort. Independent review used the same tier and found then closed concrete parser defects before the global gates.
- **Agent base:** `85b7ff6cc84280f9092f29ecc6ddc139a59c4e8f`; it was the expected clean base, so recovery was not needed.
- **Baseline tests:** `tests.test_report_content_contract` 64/64.
- **Final tests:** `tests.test_report_content_contract` 107/107; complete Python 1257/1257; Node 357 total (353 pass / 4 skip / 0 fail) on Node 22.22.3.
- **Branch coverage (changed files):** N/A — the documented floors cover `finding_guard`, `tools`, `scratch_workspace`, and the phase contract; all four passed at 94/90/84/85.
- **Mutation score (changed files):** N/A — no repository mutation-score gate is configured; byte-restored controlled reversions are recorded in `## Card walk`.
- **Source integrity:** the code commit contains only the four guide-owned paths. A foreign untracked audit was preserved outside the checkout before global gates (SHA-256 `096c0861d1d91c38797e4d6d8b4cee066da6627aa7a284d4109b632a4ec02bec`) and is not part of this delivery.
- **Total cards:** 2 | ✅ 2 | ❌ 0 | ⏸️ 0

## Card results

| Card | Outcome | Evidence |
|------|---------|----------|
| `docs/impl-guides/operator-findings-20260819-2009-falsifiable-card-contract-impl-guide-20260819-2017-verify-report-20260819-2230-impl-guide-20260820-1000.md#IMPL-01` | implemented | `941e377b4b5216cf8adc2b6785affea98d15b47b`; canonical `probe-payload:v1` evidence is projected into the lifecycle and both templates, and the report reader validates index bytes, result-commit replay, and canonical structure. |
| `docs/impl-guides/operator-findings-20260819-2009-falsifiable-card-contract-impl-guide-20260819-2017-verify-report-20260819-2230-impl-guide-20260820-1000.md#IMPL-02` | implemented | `941e377b4b5216cf8adc2b6785affea98d15b47b`; one shared reader derives role corpora, validates real sections and their tables, preserves the Git boundary, and includes staged records. |

## Card walk

| Point | Card | Test | Change applied (old → new) | Applied result |
|-------|------|------|-----------------------------|----------------|
| `1` — one reversible form | `docs/impl-guides/operator-findings-20260819-2009-falsifiable-card-contract-impl-guide-20260819-2017-verify-report-20260819-2230-impl-guide-20260820-1000.md#IMPL-01` | `CanonicalProbePayloadEvidenceTests.test_multiline_and_literal_table_delimiter_round_trip_exactly` | flattened cell text → canonical unpadded base64url JSON carrying `after`, `before`, `new`, `old`, and `target` | `match` — exact newline, literal-pipe, and contextual payload cases passed; a flattened alternative failed and was restored byte-identically. |
| `2` — one projected contract | `docs/impl-guides/operator-findings-20260819-2009-falsifiable-card-contract-impl-guide-20260819-2017-verify-report-20260819-2230-impl-guide-20260820-1000.md#IMPL-01` | `CanonicalProbePayloadEvidenceTests.test_summaries_ellipsis_and_flattened_payloads_are_not_canonical` | raw payload field prose → identical canonical form in lifecycle and both templates | `match` — ellipsis, summary, duplicate authority, escaped-pipe spelling, and noncanonical cells failed; `&#124;` continued to resolve. |
| `3` — Git-derived replay | `docs/impl-guides/operator-findings-20260819-2009-falsifiable-card-contract-impl-guide-20260819-2017-verify-report-20260819-2230-impl-guide-20260820-1000.md#IMPL-01` | `IndexBackedReportCorpusTests.test_index_blobs_are_authoritative_over_worktree_surrogates` | working-tree report bytes → stage-0 regular-file blob and its stated commit | `match` — replacement, tree-object, ancestry, surrogate, CRLF, non-UTF-8, ambiguity, and zero-occurrence controls failed closed. |
| `4` — staged delivery subject | `docs/impl-guides/operator-findings-20260819-2009-falsifiable-card-contract-impl-guide-20260819-2017-verify-report-20260819-2230-impl-guide-20260820-1000.md#IMPL-01` | `IndexBackedReportCorpusTests.test_index_visible_uncommitted_probe_report_is_post_rule_and_fails_closed` | staged malformed row accepted → staged malformed row rejected | `match` — staged index subjects participated before commit; legal empty scaffolding remained a no-claim control. |
| `1` — role-derived corpus | `docs/impl-guides/operator-findings-20260819-2009-falsifiable-card-contract-impl-guide-20260819-2017-verify-report-20260819-2230-impl-guide-20260820-1000.md#IMPL-02` | `ProducedReportSectionContractTests.test_post_rule_corpora_have_real_subjects_and_locked_boundaries` | fixed report list → role/path and Git-bound corpus derivation | `match` — 3 post-rule implementation and 5 post-rule verification records were read; immutable predecessors remained baseline. |
| `2` — actual table form | `docs/impl-guides/operator-findings-20260819-2009-falsifiable-card-contract-impl-guide-20260819-2017-verify-report-20260819-2230-impl-guide-20260820-1000.md#IMPL-02` | `ProducedReportSectionContractTests.test_every_mandatory_data_cell_is_nonblank_for_both_roles` | incidental heading text → parser-recognized heading, exact columns, and nonblank cells | `match` — prose, incomplete, encoded-blank, short, extra, indented, detached, and barrier-separated forms failed; the explicit zero-bullet Card walk form remained legal. |
| `3` — non-vacuous boundary | `docs/impl-guides/operator-findings-20260819-2009-falsifiable-card-contract-impl-guide-20260819-2017-verify-report-20260819-2230-impl-guide-20260820-1000.md#IMPL-02` | `ProducedReportSectionContractTests.test_detached_fragments_fail_after_accepted_tables_for_both_roles_and_stage` | first table only / unscanned tail → one authoritative table with a checked section tail | `match` — second tables and short, exact, or extra detached fragments failed across blank, comment, fence, HTML, and preformatted barriers. |
| `4` — staged reports included | `docs/impl-guides/operator-findings-20260819-2009-falsifiable-card-contract-impl-guide-20260819-2017-verify-report-20260819-2230-impl-guide-20260820-1000.md#IMPL-02` | `IndexBackedReportCorpusTests.test_staged_reports_are_included_in_each_role_corpus` | committed-only reader → stage-visible corpus reader | `match` — staged missing or malformed sections failed before a commit could hide them. |

## Probe results

| Probe | Card | Target | Payload (old → new) | Command | Verdict | Reddened (set difference) |
|-------|------|--------|----------------------|---------|---------|---------------------------|

## Architectural changes

The report reader is one in-memory, Git-bound contract over the existing Markdown lifecycle. It
adds no graph store, sidecar registry, or separate evidence state.

## Quality gates

- Python: 1257/1257; coverage floors 94/90/84/85; finding guard, payload budget, Ruff, mypy, and
  shellcheck passed.
- Node 22.22.3: `npm ci`, normalized audit, and `npm test` passed (353 pass / 4 skip). Its first
  native coverage receipt exceeded the child timeout during unrelated host load; an isolated retry
  passed with 357 tests, followed by format and lint.

## Warnings

`start-impl/SKILL.md` is 32,734 B and `impl-verify/SKILL.md` is 32,392 B against the 33,000 B
target. Both payload and mandatory-path context checks passed.

## CLAUDE.md Changes Made

None.

## Deviations from plan

The first full Python block exposed a text-contract regression: the compacted Expected-effects
bullet lost the exact `byte-exact payload` phrase. The same lifecycle paragraph restored it while
retaining its 21,887 B context ceiling; the named contract test and the repeated full Python block
passed.

## Failed / skipped cards

None.

## Follow-up

- **Verify next:** in a fresh session run `/impl-verify docs/impl-guides/operator-findings-20260819-2009-falsifiable-card-contract-impl-guide-20260819-2017-verify-report-20260819-2230-impl-guide-20260820-1000.md docs/impl-guides/operator-findings-20260819-2009-falsifiable-card-contract-impl-guide-20260819-2017-verify-report-20260819-2230-impl-guide-20260820-1000-impl-report-20260820-2255.md`.

## Handoff

- Source: `docs/impl-guides/operator-findings-20260819-2009-falsifiable-card-contract-impl-guide-20260819-2017-verify-report-20260819-2230-impl-guide-20260820-1000.md`
- Scope: `docs/impl-guides/operator-findings-20260819-2009-falsifiable-card-contract-impl-guide-20260819-2017-verify-report-20260819-2230-impl-guide-20260820-1000.md#IMPL-01`, `docs/impl-guides/operator-findings-20260819-2009-falsifiable-card-contract-impl-guide-20260819-2017-verify-report-20260819-2230-impl-guide-20260820-1000.md#IMPL-02`
- State: implemented
- Evidence: `941e377b4b5216cf8adc2b6785affea98d15b47b`; Python 1257/1257; Node 357 total (353 pass / 4 skip / 0 fail) on Node 22.22.3; all documented local gates green after the isolated native-coverage retry.
- Next: `/impl-verify docs/impl-guides/operator-findings-20260819-2009-falsifiable-card-contract-impl-guide-20260819-2017-verify-report-20260819-2230-impl-guide-20260820-1000.md docs/impl-guides/operator-findings-20260819-2009-falsifiable-card-contract-impl-guide-20260819-2017-verify-report-20260819-2230-impl-guide-20260820-1000-impl-report-20260820-2255.md`
