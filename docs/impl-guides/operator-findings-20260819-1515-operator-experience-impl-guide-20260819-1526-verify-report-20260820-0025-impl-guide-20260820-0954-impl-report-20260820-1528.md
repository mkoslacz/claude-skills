# Implementation Report — make the card-walk contract singular and enforceable

**Delivery round:** 3 of 5

## Summary

- **Source guide:** `docs/impl-guides/operator-findings-20260819-1515-operator-experience-impl-guide-20260819-1526-verify-report-20260820-0025-impl-guide-20260820-0954.md`
- **Source report:** `docs/impl-guides/operator-findings-20260819-1515-operator-experience-impl-guide-20260819-1526-verify-report-20260820-0025.md`
- **Goal doc:** `docs/impl-guides/operator-findings-20260819-1515-operator-experience-impl-guide-20260819-1526-goal.md`
- **First guide:** `docs/impl-guides/operator-findings-20260819-1515-operator-experience-impl-guide-20260819-1526.md`
- **Parent cycle:** none — standalone goal
- **Severity floor:** low
- **Start profile:** default
- **Invocation mode:** initial/full
- **Verification feedback:** `none — initial/full attempt`
- **Previous verification-chain head:** `none`
- **Newest prior implementation evidence:** `none — initial/full attempt`
- **Attempted card subset:** `docs/impl-guides/operator-findings-20260819-1515-operator-experience-impl-guide-20260819-1526-verify-report-20260820-0025-impl-guide-20260820-0954.md#IMPL-01`, `docs/impl-guides/operator-findings-20260819-1515-operator-experience-impl-guide-20260819-1526-verify-report-20260820-0025-impl-guide-20260820-0954.md#IMPL-02`
- **Result commit:** `e8248af181e9191648b944799bdc083f9734e404`
- **Toolkit version:** 10.0.0
- **Runtime and workspace mode:** Codex collaboration API; shared working directory. One sequential high workstream used a direct sub-agent launch because this active Review Cycle turn provided multi-agent admission; its exact two-path ownership prevented concurrent writes.
- **Reasoning tier applied:** Workstream A: `high` → GPT-5.6 Sol at `ultra` effort, per-agent. The independent read-only review used the same resolution; there was no degradation or mixed bundle.
- **Agent bases:** workstream owner and independent reviewer began at clean `cc499f4ae9bdc3356e8c421909e05cbbbc4000ef`; it was the expected base, so no recovery was needed.
- **Baseline tests:** Python 1212; targeted falsifiable-card module 27; Node 357 (353 pass / 4 skip / 0 fail).
- **Final tests:** Python 1214 (+2); targeted falsifiable-card module 29; Node 357 (353 pass / 4 skip / 0 fail).
- **Branch coverage (changed files):** N/A — the changed paths are a Markdown procedure and its contract test; the documented coverage floors are scoped to production `references/` and `tools/` paths.
- **Mutation score (changed files):** N/A — this repository has no configured mutation-score gate for these paths; the measured byte-restored reversions are recorded in `## Card walk`.
- **Managed-probe capacity evidence:** not applicable — the exact two-path card scope used hand-measured, byte-restored reversions and allocated no managed workspace.
- **Managed-probe owner closeout:** not applicable.
- **Source-integrity evidence:** worktree count beyond the primary checkout: 0 (`git worktree list | wc -l` → 1); `impl-save/*` tag count: 0 (`git tag -l 'impl-save/*' | wc -l`); `worktree-wf_*` branch count: 0 (`git branch --list 'worktree-wf_*' | wc -l`). `git diff --numstat cc499f4ae9bdc3356e8c421909e05cbbbc4000ef e8248af181e9191648b944799bdc083f9734e404` measured only the two owned tracked paths; no untracked path or index entry existed before the result commit, and no local/shared Git configuration, ref, or Git-administration change was made.
- **Final post-join global audit:** not applicable — no managed workspace was allocated.
- **Total cards:** 2 | ✅ 2 | ❌ 0 | ⏸️ 0
- **Cards merged (shared root cause):** none.

## Card results

| Card | Outcome | Evidence |
|------|---------|----------|
| `docs/impl-guides/operator-findings-20260819-1515-operator-experience-impl-guide-20260819-1526-verify-report-20260820-0025-impl-guide-20260820-0954.md#IMPL-01` | implemented | `e8248af181e9191648b944799bdc083f9734e404`; the procedure, progress example, and report template now require one row per attempted bullet and make `unnameable`, `cited, not covered`, and runner `green-control` distinct. |
| `docs/impl-guides/operator-findings-20260819-1515-operator-experience-impl-guide-20260819-1526-verify-report-20260820-0025-impl-guide-20260820-0954.md#IMPL-02` | implemented | `e8248af181e9191648b944799bdc083f9734e404`; a derived two-surface contract parses the live Step 9 and fenced report block, locks their one-row/unnameable clause, runner vocabulary, and non-overlap. |

## Card walk

| Point | Card | Test | Change applied (old → new) | Applied result |
|-------|------|------|-----------------------------|----------------|
| `edge 1` — unnameable still has a row and a deviation | `docs/impl-guides/operator-findings-20260819-1515-operator-experience-impl-guide-20260819-1526-verify-report-20260820-0025-impl-guide-20260820-0954.md#IMPL-01` | `tests.test_falsifiable_card_contract.MandatoryCardWalkTests.test_step_nine_and_report_format_share_the_unnameable_row_rule` | append `If no falsifying change can be named, it gets no row` to the report-format surface | `match` — the report-format subtest failed once on two competing unnameable clauses; restored byte-identically. |
| `edge 2` — two mechanisms remain a non-runner disposition | `docs/impl-guides/operator-findings-20260819-1515-operator-experience-impl-guide-20260819-1526-verify-report-20260820-0025-impl-guide-20260820-0954.md#IMPL-01` | `tests.test_falsifiable_card_contract.MandatoryCardWalkTests.test_runner_vocabulary_excludes_both_non_runner_dispositions` | append ``green-control` maps to `cited, not covered` for this case` to the report-format surface | `match` — the report-format subtest failed once because the two named dispositions occupied one clause; restored byte-identically. |
| `edge 3` — measured empty redness stays runner `green-control` | `docs/impl-guides/operator-findings-20260819-1515-operator-experience-impl-guide-20260819-1526-verify-report-20260820-0025-impl-guide-20260820-0954.md#IMPL-01` | `tests.test_falsifiable_card_contract.MandatoryCardWalkTests.test_runner_vocabulary_excludes_both_non_runner_dispositions` | append ``green-control` reads `cited, not covered` and names the same two mechanisms` to the report-format surface | `match` — the report-format subtest failed once on a third `green-control` clause; restored byte-identically. |
| `unit` — both authored surfaces parse one row rule and three dispositions | `docs/impl-guides/operator-findings-20260819-1515-operator-experience-impl-guide-20260819-1526-verify-report-20260820-0025-impl-guide-20260820-0954.md#IMPL-01` | `tests.test_falsifiable_card_contract.MandatoryCardWalkTests.test_step_nine_and_report_format_share_the_unnameable_row_rule` | append `An `unnameable` bullet has no row` to the report-format surface | `match` — the report-format subtest failed once on a second unnameable clause; restored byte-identically. |
| `integration` — a report-format mapping cannot invent a sixth outcome | `docs/impl-guides/operator-findings-20260819-1515-operator-experience-impl-guide-20260819-1526-verify-report-20260820-0025-impl-guide-20260820-0954.md#IMPL-01` | `tests.test_falsifiable_card_contract.MandatoryCardWalkTests.test_runner_vocabulary_excludes_both_non_runner_dispositions` | append ``green-control` maps to `cited, not covered` for this case` to the produced-report format | `match` — the distinct semantic-separation assertion reddened while the unnameable assertion remained attributable; restored byte-identically. |
| `edge 1` — a restored row/no-row contradiction is detected | `docs/impl-guides/operator-findings-20260819-1515-operator-experience-impl-guide-20260819-1526-verify-report-20260820-0025-impl-guide-20260820-0954.md#IMPL-02` | `tests.test_falsifiable_card_contract.MandatoryCardWalkTests.test_step_nine_and_report_format_share_the_unnameable_row_rule` | append `If no falsifying change can be named, it gets no row` to the report-format surface | `match` — the derived cross-section assertion failed once; restored byte-identically. |
| `edge 2` — a restored green-control overload is detected separately | `docs/impl-guides/operator-findings-20260819-1515-operator-experience-impl-guide-20260819-1526-verify-report-20260820-0025-impl-guide-20260820-0954.md#IMPL-02` | `tests.test_falsifiable_card_contract.MandatoryCardWalkTests.test_runner_vocabulary_excludes_both_non_runner_dispositions` | append ``green-control` reads `cited, not covered` and names the same two mechanisms` to the report-format surface | `match` — the semantic-separation assertion failed once; restored byte-identically. |
| `unit` — Step 9 drift is visible without a report-corpus reader | `docs/impl-guides/operator-findings-20260819-1515-operator-experience-impl-guide-20260819-1526-verify-report-20260820-0025-impl-guide-20260820-0954.md#IMPL-02` | `tests.test_falsifiable_card_contract.MandatoryCardWalkTests.test_step_nine_and_report_format_share_the_unnameable_row_rule` | replace Step 9's visible `unnameable` row disposal with an omitted row | `match` — the derived cross-section assertion and the pre-existing Step-9 disposal assertion failed; restored byte-identically. |
| `integration` — report-format green-control drift has its own assertion | `docs/impl-guides/operator-findings-20260819-1515-operator-experience-impl-guide-20260819-1526-verify-report-20260820-0025-impl-guide-20260820-0954.md#IMPL-02` | `tests.test_falsifiable_card_contract.MandatoryCardWalkTests.test_runner_vocabulary_excludes_both_non_runner_dispositions` | append ``green-control` maps to `cited, not covered` for this case` to the report-format surface | `match` — only the semantic-separation assertion reddened; restored byte-identically. |

## Probe results

| Probe | Card | Target | Payload (old → new) | Command | Verdict | Reddened (set difference) |
|-------|------|--------|----------------------|---------|---------|---------------------------|

## Architectural changes

None. The delivery makes one pre-existing procedure/test contract singular; it introduces no new
runtime mechanism or report-corpus reader.

## Warnings

`start-impl/SKILL.md` is 32,734 B against the 33,000 B target. The rule was compacted and the
payload gate remains green, but future additions to the mandatory path have only 266 B of headroom.

## CLAUDE.md Changes Made

None. The operator's exact-path boundary for this repair authorizes the two guide-owned paths; the
repository convention remains represented by the changed procedure and its derived contract test.

## Deviations from plan

None. The complete gate initially classified the phrase `zero tests reddened` inside copied Step 9
as an unapproved agent testing instruction. It was tightened in scope to `the runner recorded an
empty reddened set`, preserving the measured runner meaning while keeping the copied executor block
within its fixed scoped-testing contract; the targeted runtime-contract test and an independent
review both verified that adjustment.

## Failed / skipped cards

None. Both admitted cards are implemented.

## Follow-up

- **Verify next:** in a fresh session run `/impl-verify docs/impl-guides/operator-findings-20260819-1515-operator-experience-impl-guide-20260819-1526-verify-report-20260820-0025-impl-guide-20260820-0954.md docs/impl-guides/operator-findings-20260819-1515-operator-experience-impl-guide-20260819-1526-verify-report-20260820-0025-impl-guide-20260820-0954-impl-report-20260820-1528.md`.

## Handoff

- Source: `docs/impl-guides/operator-findings-20260819-1515-operator-experience-impl-guide-20260819-1526-verify-report-20260820-0025-impl-guide-20260820-0954.md`
- Scope: `docs/impl-guides/operator-findings-20260819-1515-operator-experience-impl-guide-20260819-1526-verify-report-20260820-0025-impl-guide-20260820-0954.md#IMPL-01`, `docs/impl-guides/operator-findings-20260819-1515-operator-experience-impl-guide-20260819-1526-verify-report-20260820-0025-impl-guide-20260820-0954.md#IMPL-02`
- State: implemented
- Evidence: `e8248af181e9191648b944799bdc083f9734e404`; Python 1214/1214 and Node 357 total (353 pass / 4 skip / 0 fail) on Node 22.22.3; all documented local gates green.
- Next: `/impl-verify docs/impl-guides/operator-findings-20260819-1515-operator-experience-impl-guide-20260819-1526-verify-report-20260820-0025-impl-guide-20260820-0954.md docs/impl-guides/operator-findings-20260819-1515-operator-experience-impl-guide-20260819-1526-verify-report-20260820-0025-impl-guide-20260820-0954-impl-report-20260820-1528.md`
