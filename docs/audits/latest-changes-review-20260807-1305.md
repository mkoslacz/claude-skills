# Latest Changes Review — review-cycle capability entry and Goal handoff

**Toolkit version:** 7.1.1
**Scope:** uncommitted `review-cycle/SKILL.md` candidate plus the exact capability-entry report and cycle-plan handoff created for it
**Diff size:** 3 files changed, +199/-28 lines
**Areas reviewed:** 1, 4, 9, 16, 18, 19, 20, 23, 24

## Findings

| ID | Severity | File:Line | Problem | Fix |
|----|----------|-----------|---------|-----|
| LCR-01 | ❌ crit. | `review-cycle/SKILL.md:387` | The inner `````text`` fence closes the surrounding `````markdown`` cycle-plan template. Markdown parsing therefore loses the `## Iteration ledger` and termination rows from the template; two existing contract tests fail. | Use a fence shape that permits the Goal condition example inside the outer template, then add capability-specific contract assertions without weakening the existing template tests. |
| LCR-02 | ❌ crit. | `docs/impl-guides/review-cycle-capability-20260807-1237.md:54` | The Goal condition explains iteration 1 and the first implement/verify/outcome sequence, but never says what the next iteration does when target findings remain. The binding Goal contract requires normal `/impl-guide` on the latest `*-verify-report-*.md`; without it this is a one-pass handoff, not the requested loop. | Add the explicit conditional re-plan step on the latest verification report and state that the produced guide becomes the current guide for the next iteration. |
| LCR-03 | ⚠️ med. | `docs/impl-guides/review-cycle-capability-20260807-1237.md:42` | The plan and Goal condition surface only the global count and target subset. They nevertheless claim that every unrelated entering ref fires a scope gate. A count cannot identify `entered(n)`, so the evaluator cannot enforce that gate or distinguish replacement from progress. | Surface exact `left(n)` and `entered(n)` identities on every turn, plus the exact target subset; retain or link the exact global `O(n)` measurement required by the source contract. |
| LCR-04 | ⚠️ med. | `docs/impl-guides/review-cycle-capability-20260807-1237.md:5` | The recorded baseline SHA `b569fc7441e68d433b4d1ba2f4567ed2327f7133` does not exist in this repository, so the handoff has no reproducible base. The live uncommitted candidate is based on `40447cb824c5c50ecef20a55093ea2fa9b4504e1`. | Record a reachable exact commit and regenerate every baseline measurement against it. |
| LCR-05 | ⚠️ med. | `review-cycle/SKILL.md:7` | Expanding the routing description makes `review-cycle` falsely claim the full-code-review brief at ratio 0.601 and also invalidates an existing known-limit measurement. The routing suite has two deterministic failures. | Keep capability routing vocabulary discriminative and minimal, remeasure the whole routing corpus, and record only an honest allowance or description change that restores the no-false-claim contract. |
| LCR-06 | ⚠️ med. | `docs/audits/operator-findings-20260807-1235-review-cycle-capability-entry.md:21` | All three source findings use manual rereading as `Read how`. The `/impl-guide` invocation consumes this report, not the cycle plan's prose note about executable coverage, so it can legitimately create cards that add no regression guard for the new route. | Replace the manual-only effects with executable contract observables for capability input, delta-report creation, Goal handoff emission, target lineage, and the standard re-plan loop. |
| LCR-07 | ⚠️ med. | `review-cycle/SKILL.md:1` | The candidate grows the mandatory skill payload from 23,379 B to 30,220 B, exceeding the repository's 30,000 B target without a reviewed exemption. The normal payload command reports `review-cycle ... over-target` but does not fail, so the proposed Goal success condition would miss it. | Trim the mandatory path or move non-binding explanation to an on-demand reference; keep the skill at or below the target unless a separately reviewed, measured exemption is justified. |
| LCR-08 | ⚠️ med. | `docs/audits/operator-findings-20260807-1235-review-cycle-capability-entry.md:5` | The source report contains Polish repository-facing prose in its metadata, findings, and expected effects. The repository language policy permits Polish for operator-facing output such as the Goal condition, not for audit artifacts. | Rewrite the source report in English while leaving the paste-ready Goal condition in Polish. |

## Expected effects

| Finding | Observable | Read how | Value at emission |
|---|---|---|---|
| `docs/audits/latest-changes-review-20260807-1305.md#LCR-01` | cycle-plan template contract failures | `python3 -m unittest tests.test_report_content_contract.IterationLedgerContractTests tests.test_report_content_contract.SubjectRecurrenceContractTests` | 2 failures: no parsed template block contains `## Iteration ledger` |
| `docs/audits/latest-changes-review-20260807-1305.md#LCR-02` | explicit next-iteration `/impl-guide` route on a verification report in the Goal handoff | `rg -c "verify-report" docs/impl-guides/review-cycle-capability-20260807-1237.md` | 0 |
| `docs/audits/latest-changes-review-20260807-1305.md#LCR-03` | exact entered-ref identities required by the Goal handoff | `rg -c "entered\\(n\\)|entered" docs/impl-guides/review-cycle-capability-20260807-1237.md` | 0 |
| `docs/audits/latest-changes-review-20260807-1305.md#LCR-04` | recorded baseline object type | extract the SHA from the plan's `**Commit:**` field and run `git cat-file -t <SHA>` | fatal: object does not exist |
| `docs/audits/latest-changes-review-20260807-1305.md#LCR-05` | routing-contract failures caused by the changed description | `python3 -m unittest tests.test_skill_behaviour.RoutingTests.test_known_limit_briefs_stay_accurately_measured tests.test_skill_behaviour.RoutingTests.test_no_skill_outside_the_expected_set_claims_any_brief` | 2 failures; false claimant ratio 0.601 and stale ratio 0.099 vs 0.103 |
| `docs/audits/latest-changes-review-20260807-1305.md#LCR-06` | manual-only effect readings in the capability-entry source report | `rg -c "przeczytaj|prześledź" docs/audits/operator-findings-20260807-1235-review-cycle-capability-entry.md` | 3 |
| `docs/audits/latest-changes-review-20260807-1305.md#LCR-07` | mandatory bytes for `review-cycle/SKILL.md` | `python3 tools/skill_payload_budget.py` | 30,220 B, `over-target`; target 30,000 B |
| `docs/audits/latest-changes-review-20260807-1305.md#LCR-08` | Polish repository-facing rows outside an operator-output block | `rg -c "Bazowy|Gdy|brak|przeczytaj|prośba|korekta|pozostałe|nową|zapisuje|wymaga" docs/audits/operator-findings-20260807-1235-review-cycle-capability-entry.md` | 8 lines |

## Pattern Deviations

| # | CLAUDE.md Section | Documented Convention | Actual Code | File:Line |
|---|-------------------|----------------------|-------------|-----------|
| 1 | Hard-won patterns — text ships with a guard | A `SKILL.md` addition gets a contract assertion in the same card or records why none is needed. | The capability route adds no capability-specific assertion and already breaks four existing assertions. | `review-cycle/SKILL.md:142` |
| 2 | Quality gates — instruction payload | `SKILL.md` target is 30,000 B; detailed material moves to on-demand references unless a reviewed exemption exists. | `review-cycle/SKILL.md` measures 30,220 B with no exemption. | `review-cycle/SKILL.md:1` |
| 3 | Repository-language boundary | Repository-facing reports are English; Polish is reserved for operator/product output. | The capability-entry audit is Polish outside the Goal condition. | `docs/audits/operator-findings-20260807-1235-review-cycle-capability-entry.md:5` |

## Quality-gate evidence

- Targeted Python contracts: 127 tests, 4 deterministic failures (template structure and routing).
- Node executable-quality gate: 202 tests passed.
- Ruff format, Ruff lint, mypy, shellcheck, `git diff --check`, and lifecycle `finding_guard check`: passed.
- Payload budget: command completed but reported `review-cycle` at 30,220 B, 220 B over target.
- Full Python discovery reproduced the four target failures; its additional version-copy failure exists at `HEAD` and is outside this uncommitted handoff scope. A concurrent probe-runner error was not used as finding evidence.

## Summary

The intended architecture is correct: free-form capability intent first becomes a source-backed delta report and then enters the normal delivery lifecycle. The concrete handoff is not runnable yet because it is one-pass rather than iterative, its scope gate is not observable, its base SHA is invalid, and the candidate skill already breaks template and routing contracts.

❌ **Needs fixes** — 8 issues to address before passing this condition to Goal.

## Handoff
- Source: `uncommitted review-cycle capability candidate and exact handoff artifacts`
- Scope: `LCR-01`, `LCR-02`, `LCR-03`, `LCR-04`, `LCR-05`, `LCR-06`, `LCR-07`, `LCR-08`
- State: `reviewed`
- Evidence: `uncommitted on 40447cb824c5c50ecef20a55093ea2fa9b4504e1; targeted contracts 4 failures; Node 202 passed`
- Next: `/impl-guide docs/audits/latest-changes-review-20260807-1305.md`
