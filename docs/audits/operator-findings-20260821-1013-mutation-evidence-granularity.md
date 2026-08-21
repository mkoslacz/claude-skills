# Operator findings — mutation evidence is priced by prose points, not independent behaviour

**Toolkit version:** 10.0.0
**Generated:** 2026-08-21 10:13:49
**Source:** Operator request of 2026-08-21: “to co jest nie tak w skillu z tymi mutacjami pod tym kątem że to tak się wolno ciągnie” and “Zapisz to dokladnie i daj handover prompt do sesji w folderze skillow aby to naprawic zgodnie z review cycle”. The requested repair is grounded in measurements from the completed DIX nested-hue delivery and in the current toolkit tree.
**Target:** `/Users/botmateusz/workspaces/claude/claude-skills`
**Route:** `direct-change` — the DIX artifacts are measured historical evidence, not a normative capability specification.

## Brief coverage

| Brief ID | Operator requirement | Evidence | Findings |
|---|---|---|---|
| B-01 | Repair the mutation workflow so it preserves measured falsifiability without making a delivery drag through redundant Xcode runs. | E-01, E-02, E-03, E-04, E-05, E-06, E-07 | OP-01, OP-02, OP-03 |
| B-02 | Preserve the exact diagnosis and hand it to a fresh session in the skills repository for a Review Cycle delivery. | E-01 | No lifecycle finding — this report and its committed handoff are the requested record. |

## Research evidence

| Evidence ID | Kind | Exact source | Reading / boundary | Status | Supports |
|---|---|---|---|---|---|
| E-01 | operator | Conversation, 2026-08-21 | The operator asks for the cause of the slow mutation work, then expressly requests that the diagnosis be recorded and repaired through Review Cycle. | observed | B-01, B-02 |
| E-02 | supplied-reference | `repo:discinventoryz@v0.15.0:docs/impl-guides/operator-findings-20260820-1004-nested-treemap-hue-high-fanout-impl-guide-20260820-1007-impl-report-20260820-1441.md` | The implementation measured 19 final mutation probes for a guide whose five Edge cases and five non-UI Test scenarios required at least 10. The nine extra probes covered formula and invariant components, not additional requested points. | observed | B-01 |
| E-03 | supplied-reference | `repo:discinventoryz@v0.15.0:docs/impl-guides/operator-findings-20260820-1004-nested-treemap-hue-high-fanout-impl-guide-20260820-1007-verify-report-20260820-1629.md` | The independent verifier recorded `A = 121`, so the current `ceil(sqrt(A))` rule required 11 final samples. Five earlier payload attempts were uncollected or neutral and required repair before the 11 binding matches existed. | observed | B-01 |
| E-04 | local | `start-impl/SKILL.md`, mandatory card procedure and `## Card walk` template | Every Edge cases and Test scenarios bullet must have exactly one Card walk row, with one applied product change and result. The contract has no evidence-group mapping that lets one measured mutation prove several points. | observed | B-01, OP-01 |
| E-05 | local | `impl-verify/SKILL.md`, `### Step 2: Per-card verification` | The verifier samples `ceil(sqrt(A))` raw new or changed assertions and requires a byte-exact product mutation per sampled assertion. It does not preserve raw `A` while grouping selected assertions by one independently discriminating mutation. | observed | B-01, OP-02 |
| E-06 | local | `references/review-lifecycle.md`, `## Expected effects`; `tools/probe_runner.py`, baseline carry-forward | The lifecycle permits one invocation to batch only disjoint predicted reddened sets. The runner already reuses a baseline for consecutive equal command and target probes, but no planning rule tells an author to group equivalent commands or exposes the expected baseline and mutation count before the batch starts. | observed | B-01, OP-03 |
| E-07 | local | `tests.test_falsifiable_card_contract` | The three targeted contract classes do not exist. Each proposed expected-effect command exits 1 with `AttributeError`, so the current tree has no executable contract for grouped Card walks, grouped verifier samples, or a costed pilot plan. | observed | B-01, OP-01, OP-02, OP-03 |
| E-08 | supplied-reference | `docs/audits/operator-findings-20260819-2009-falsifiable-card-contract.md#OP-02`, `#OP-03`, `#OP-06`; `docs/audits/operator-findings-20260818-1749-probe-baseline-per-batch.md#OP-01` | Earlier work correctly made falsifiability mandatory, required raw-assertion sampling, required disjoint batched red sets, and added inherited baselines for consecutive equal commands. It did not define the independent-behaviour unit that prevents one fact being charged repeatedly. | observed | OP-01, OP-02, OP-03 |

## Conflicts

None.

## Assumptions

| Assumption ID | Hypothesis | Origin | Validation | Material? | Status |
|---|---|---|---|---|---|
| A-01 | The new contract can use the existing `tests.test_falsifiable_card_contract` module rather than a new test subsystem. | E-04, E-05, E-07 | The implementation guide must inspect the module and either extend it or document a justified different owner. | no | non-material |

## Gate decisions

| Gate | Evidence | Decision | Status |
|---|---|---|---|
| G-TARGET | E-01 | Exact toolkit repository and affected workflow are named. | cleared |
| G-ACCEPTANCE | E-01, E-04, E-05, E-06, E-07 | The three outcomes below have independent executable observables. | cleared |
| G-REFERENCE | E-02 through E-08 | Named current and historical material was readable; DIX is evidence only. | cleared |
| G-CONFLICT | E-02 through E-08 | No material disagreement: earlier safeguards remain required. | not-triggered |
| G-EVIDENCE | E-02 through E-08 | Every emitted conclusion has observed evidence. | cleared |
| G-WEB | E-01 through E-08 | Web: skip — the change is governed by local repository behavior and recorded delivery evidence, with no unstable external claim. | not-triggered |
| G-DECISION | E-01 through E-08 | The operator requested repair; no alternative product scope changes the three checks. | not-triggered |

## Findings

| ID | Severity | Area | Finding |
|---|---|---|---|
| OP-01 | ⚠️ medium | `start-impl` — Card walk evidence model | **The mandatory Card walk prices every prose point as a separate mutation even when one product change and measured red set prove several independent claims.** Its one-row-per-bullet rule has no auditable mapping from points to a shared evidence group (`E-04`). In the DIX hue delivery, that converted ten required points into 19 final probes (`E-02`). Preserve full point coverage, but make the unit an evidence group: every point maps to exactly one group; a group names one executed mutation and measured red set; several points may share it only when that same run discriminates each named point. An unmapped point, an ambiguous red set, or a group whose mutation does not discriminate every mapped point must fail visibly. |
| OP-02 | ⚠️ medium | `impl-verify` — falsifiability sampling | **The independent verifier charges raw assertion count directly to Xcode runs.** It samples `ceil(sqrt(A))` new or changed assertions and requires one product mutation per sampled assertion (`E-05`). This preserved rigor but made `A = 121` become 11 independent DIX probe runs (`E-03`) even where several assertions had one independently discriminating change. Keep `A`, the selected assertion identities, and the sampling formula as audit data; then group the selected assertions by independent product mutation and measure one run per group. The report must name `A`, selected assertions, groups, group membership, and actual run count, and must split a group when one red set cannot attribute every member. |
| OP-03 | ⚠️ medium | mutation-probe planning and batch economics | **The toolkit has safe baseline reuse but no mandatory preflight that makes the price and attribution plan visible.** The runner can inherit a baseline only for consecutive equal command and target probes, while the lifecycle only says predicted red sets must be disjoint (`E-06`). A guide can therefore choose a unique method command for every point, miss baseline reuse, and discover a compile-unsafe payload only after a long batch. Require a written probe plan before a multi-probe series: evidence groups, command groups, expected measured and inherited baselines, mutated runs, total actions, predicted red sets, and one or two compile-safe pilot probes. Prefer a common stable command when it preserves exact attribution; on any pilot mismatch or uncollected result, stop the series and repair the plan before the remaining probes run. |

## Expected effects

| Finding | Observable | Read how | Value at emission |
|---|---|---|---|
| `docs/audits/operator-findings-20260821-1013-mutation-evidence-granularity.md#OP-01` | A Card walk contract accepts two points mapped to one measured evidence group and rejects an unmapped point. | `python3 -m unittest tests.test_falsifiable_card_contract.CardWalkEvidenceGroupTests` | exit 1 — `AttributeError`: `CardWalkEvidenceGroupTests` does not exist |
| `docs/audits/operator-findings-20260821-1013-mutation-evidence-granularity.md#OP-02` | A verifier-sample contract retains raw `A` and selected assertion identities while permitting only groups with one discriminating mutation and attributable measured red set. | `python3 -m unittest tests.test_falsifiable_card_contract.FalsifiabilitySampleGroupingTests` | exit 1 — `AttributeError`: `FalsifiabilitySampleGroupingTests` does not exist |
| `docs/audits/operator-findings-20260821-1013-mutation-evidence-granularity.md#OP-03` | A multi-probe plan contract requires costed command groups and compile-safe pilot evidence before it permits the full series. | `python3 -m unittest tests.test_falsifiable_card_contract.ProbePlanCostAndPilotTests` | exit 1 — `AttributeError`: `ProbePlanCostAndPilotTests` does not exist |

## Execution preview

| Finding | What changes | How success is checked | Evidence / assumption | Out of scope |
|---|---|---|---|---|
| OP-01 | Replace one-row-per-point Card walk wording and report contract with point-to-evidence-group mapping and fail-closed coverage rules. | New grouped-card-walk contract tests plus a measured revert probe of the new enforcement. | E-02, E-04, E-07, E-08 | Removing measured falsifiability or allowing ambiguous attribution. |
| OP-02 | Keep raw-assertion audit data but define selection-to-mutation-group grouping and report actual probe-run count. | New verifier-grouping contract tests plus a mutation that restores raw assertion-to-run coupling and reddens them. | E-03, E-05, E-07, E-08 | Lowering the sample below `ceil(sqrt(A))` without a separately measured decision. |
| OP-03 | Add a costed, command-aware plan and pilot-stop rule to the mutation workflow, aligned with existing same-command baseline reuse. | New probe-plan/pilot contract tests plus a mutation that removes a required plan field or bypasses pilot stop. | E-06, E-07, E-08 | Unsafe source execution, cross-command baseline reuse, parallelizing one mutable probe checkout, or changing CI. |

## Handoff

- Source: `operator request of 2026-08-21`, with measured DIX evidence listed in `## Research evidence`
- Scope: `OP-01`, `OP-02`, `OP-03`
- State: `reviewed`
- Evidence: `13feb14ffcf26eeab8ea4853522fe8d424528eba`; current target readings E-04 through E-07 and the completed DIX delivery evidence E-02 through E-03
- Baseline quality boundary: on the clean base, `python3 -m unittest tests.test_falsifiable_card_contract.TestCommandOutputReadingTests.test_the_rule_sits_in_a_section_that_instructs_running_something` exits 1 because the existing `impl-verify/SKILL.md` `## GUIDELINES` section lacks a colocated execution instruction. This is not attributed to OP-01 through OP-03; reproduce it before changing the skill, then either fix it as a direct consequence of relocating the rule or record a separate finding.
- Next: `/impl-guide docs/audits/operator-findings-20260821-1013-mutation-evidence-granularity.md medium --goal`
