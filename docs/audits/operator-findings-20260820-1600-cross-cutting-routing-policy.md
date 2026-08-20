# Operator findings — cross-cutting task-class, authority, capability, and runtime routing

**Generated:** 2026-08-20 16:00:10
**Source:** operator request of 2026-08-20, including the follow-up to analyze through the latest
changes and distinguish the existing card-walk report from this routing plan
**Target:** `/Users/botmateusz/workspaces/claude/claude-skills`
**Branch:** `main`
**Expected ancestry anchor:** `cc499f4ae9bdc3356e8c421909e05cbbbc4000ef`
**Latest analyzed HEAD:** `f36489a6a29001c7ac8c673f3a4274aa2ad68eeb`
**Route:** `direct-change`, explicitly plan-only
**Toolkit version:** 10.0.0
**Planning route:** task class `planning`; authority `final`; reasoning tier `high`; start profile
`default`; capability `cross-cutting architecture, lifecycle-contract reconciliation, falsifiable
test design`. Concrete model/effort resolution was not observable from repository evidence and was
not inferred.
**Delivery state:** source plan only; no implementation, staging, commit, push, worktree, Goal
activation, `/impl-guide`, or `/start-impl` was performed. This file is intentionally uncommitted by
operator instruction, so it is not yet covered by the committed no-loss guarantee.

## Brief coverage

| Brief ID | Operator requirement | Evidence | Findings |
|---|---|---|---|
| B-01 | Produce a plan only; do not implement, stage, commit, push, create worktrees, or start `/start-impl`. | `E-01`, `E-02` | `OP-01`–`OP-07`; execution boundary |
| B-02 | Work in the named repository on `main`, anchored at `cc499f4…`. | `E-01`, `E-02` | all findings |
| B-03 | Read `CLAUDE.md`, untrusted/runtime references, the seven named skills, and their relevant tests. | `E-03`–`E-09` | all findings |
| B-04 | Route planning, implementation, mechanical evidence gathering, semantic review, independent verification, outcome measurement, synthesis/integration, and gates. | `E-04`–`E-09` | `OP-01`, `OP-06` |
| B-05 | Keep cards and repository guidance runtime- and vendor-neutral; let runtime execution map tier/profile/capability to live models. | `E-04`, `E-11`, `E-12` | `OP-01`, `OP-06` |
| B-06 | Low-cost agents may inventory, extract, run mechanical commands, or prepare bounded diffs, but may not be sole semantic, security, lifecycle, verification, or outcome authority. | `E-04`–`E-09` | `OP-02`, `OP-04` |
| B-07 | Treat a cheap review that cannot detect the intended defect as false assurance; require escalation, a stronger independent reviewer, and non-inert probes. | `E-06`, `E-09`, `E-10` | `OP-02`, `OP-07` |
| B-08 | Require fresh, at-least-as-strong `impl-verify` and `outcome-review`, and avoid same-tree concurrent verification. | `E-06`, `E-08`, `E-13` | `OP-03` |
| B-09 | Separate reasoning cost from wall-clock waits such as installs and full suites. | `E-04`, `E-05`, `E-09`, `E-13` | `OP-04` |
| B-10 | Preserve the exact clean-ancestor fast-forward recovery contract in every launched-worker prompt. | `E-05`, `E-08`, `E-09`, `E-10`, `E-14` | `OP-05`, `OP-07` |
| B-11 | Make tier choice, escalation, capability fallback, files, waves, tests, and reversible probes auditable. | `E-04`–`E-14` | `OP-01`–`OP-07` |
| B-12 | Create no lifecycle state store and no vendor-specific routing layer. | `E-04`, `E-08`, `E-11`, `E-12` | `OP-01`, `OP-05`, `OP-06` |
| B-13 | Explain why `references/runtime-execution.md` is the shared policy source and `review-cycle` only consumes/orchestrates it. | `E-04`, `E-08`, `E-09` | `OP-06` |
| B-14 | Reuse the existing tier/profile/model-effort resolver; broaden its scope without multiplying effort resolution or model×effort combinations. | `E-04`, `E-05`, `E-12` | `OP-01`, `OP-04` |
| B-15 | Save one operator guide ready for handoff to `/impl-guide`, then explain its content in Polish. | `E-01`, `E-03` | this report and Handoff |
| B-16 | Include the latest changes and determine whether the existing report is about this routing policy. | `E-02`, `E-10` | `OP-07`; latest-change boundary |

## Research evidence

| Evidence ID | Kind | Exact source | Reading / boundary | Status | Supports |
|---|---|---|---|---|---|
| E-01 | operator | conversation, 2026-08-20 | The operator supplied the target, ancestry anchor, exact materials, eight task classes, authority constraints, recovery wording, plan-only boundary, and final artifact requirement. | observed | `B-01`–`B-16`; `OP-01`–`OP-07` |
| E-02 | history | `git branch --show-current`; `git merge-base --is-ancestor cc499f4… HEAD`; `git log --oneline cc499f4…..HEAD`; `git status --short` | Branch is `main`; the anchor is an ancestor; latest-inclusive HEAD is `f36489a`; the initial staged report became a committed report during analysis without this session modifying it. | observed | `B-01`, `B-02`, `B-16`; all findings |
| E-03 | local | `CLAUDE.md`; `references/untrusted-content.md`; `references/review-lifecycle.md`; `references/operator-intake-research.md`; named skill instructions | Repository artifacts are English, shared rules should have one home, lifecycle state is Markdown-derived, and untrusted inputs remain data. | observed | `B-03`, `B-12`, `B-15`; all findings |
| E-04 | local | `references/runtime-execution.md` | The existing adapter already owns live launch-call enumeration, the exact three tiers, the two start profiles, model/effort resolution, workspace modes, fallback, one-rung retry, base recovery, and implementation/verification receipts. Its wording is still mainly card/implementation-oriented. | observed | `OP-01`–`OP-06` |
| E-05 | local | `impl-guide/SKILL.md`; `start-impl/SKILL.md` | Cards already carry tier/profile/`Requires:` and economy is bounded; `start-impl` already copies the exact clean-ancestor recovery rule and separates wave-agent tests from the final full sweep. | observed | `OP-01`, `OP-04`, `OP-05`, `OP-06` |
| E-06 | local | `impl-verify/SKILL.md`; `outcome-review/SKILL.md` | `impl-verify` already requires never-economy and at least the final implementation rung, but standalone same-session only warns; `outcome-review` requires freshness but does not consume the runtime policy or record a judged/resolved rung. | observed | `OP-02`, `OP-03`, `OP-05`, `OP-06` |
| E-07 | local | `latest-changes-review/SKILL.md`; `redo-code-review/SKILL.md` | A quick review may say “safe to proceed” without an explicit authority route; redo resolves tiers only when it launches multiple agents, leaving sequential review and final synthesis unrouted. | observed | `OP-02`, `OP-05`, `OP-06` |
| E-08 | local | `review-cycle/SKILL.md`; `references/goal-loop.md` | Review Cycle owns lifecycle phases and directly dispatches fresh verify/outcome/re-review work. Goal Loop still says “small fast model (Haiku by default)” checks the binary condition, and its fresh-worker envelope omits task class, strength, capability receipt, base, and the recovery contract. | observed | `OP-02`, `OP-03`, `OP-05`, `OP-06` |
| E-09 | local | relevant tests named in the test plan below | Existing tests protect the three-tier resolver, one-home effort/uplift rules, fresh no-history dispatch, report content, and card-walk falsifiability. `RUNTIME_TIER_DELEGATED` currently exempts Review Cycle on the inaccurate claim that all of its workers run under only `start-impl` or `impl-verify`. | observed | `OP-01`–`OP-07` |
| E-10 | history | commits `e8248af181e9191648b944799bdc083f9734e404` and `f36489a6a29001c7ac8c673f3a4274aa2ad68eeb`; the implementation report committed by `f36489a` | `e8248af` makes `green-control`, `unnameable`, and `cited, not covered` distinct non-satisfied card-walk evidence; `f36489a` records implementation evidence for that change. Neither is a routing-policy report or independent verification closure. | observed | `OP-02`, `OP-05`, `OP-07` |
| E-11 | local | `CLAUDE.md` lines under `## Conventions`; `AGENTS.md` runtime-neutral entry | `CLAUDE.md` duplicates concrete vendor/model/effort ladders while `AGENTS.md` already states the desired neutral card boundary and points at the runtime adapter. | observed | `OP-01`, `OP-06` |
| E-12 | history / memory | prior tier/profile operator reports from 2026-08-03/04/15 and local `AI/Sessions/` decisions | The accepted design has exactly three tiers and two standard start profiles; expensive/high alternatives follow actual failure or genuinely architectural work, not generic importance. No finer task-specific model/effort table was intended. | observed | `OP-01`, `OP-02`, `OP-04`, `OP-06` |
| E-13 | local | `docs/audits/operator-findings-20260819-1713-launch-and-concurrency.md#OP-01`–`#OP-03` | Cross-invocation tree collision and machine contention are already open findings. This plan must consume those constraints rather than mint a second concurrency state or duplicate their generic scheduling scope. | observed | `OP-03`, `OP-04`, dependencies |
| E-14 | runtime | three read-only planning audits at `f36489a`; each reported clean `git status` and the exact recovery contract before inspection | Independent audits converged on the same matrix, Goal evaluator defect, file waves, and test probes. No worker edited, staged, committed, pushed, or created a worktree. | observed | `OP-01`–`OP-07` |
| E-15 | runtime | targeted baseline command listed under `## Test plan` | The selected existing contract set ran 133 tests in 138.182 seconds and passed, yet none of the requested cross-cutting routing defects is currently a subject of those tests. | observed | `OP-07` |

## Conflicts

| Conflict ID | Evidence in conflict | Material consequence | Resolution or required decision | Status |
|---|---|---|---|---|
| C-01 | `E-01` named `cc499f4…` while `E-02` reached `f36489a` during the analysis | Freezing the old commit would omit the latest implementation evidence the operator explicitly asked to include. | Treat `cc499f4…` as the required ancestry anchor and `f36489a` as the latest-inclusive analyzed HEAD. Future `/impl-guide` must re-read HEAD and bind its own exact base. | resolved |
| C-02 | `B-05` requires vendor neutrality while `E-04` contains a dated vendor calibration table | Removing the adapter's mapping would make the neutral tier fields non-executable; copying it elsewhere would create drift. | Keep all normative cards, guides, consumers, and cycle plans vendor-neutral. Preserve concrete live/dynamic mapping only in `references/runtime-execution.md`, with the existing dated advisory exception. | resolved |
| C-03 | `E-04` generally permits degradation to the strongest available option while `B-06`–`B-08` require protected authority floors | A degraded verifier/outcome/security gate could issue a credible-looking but unauthorized clean verdict. | General degradation remains valid for implementation and evidence work; a protected final authority below its required tier/capability must abstain, escalate, or end `BLOCKED`. | resolved |
| C-04 | `references/review-lifecycle.md` ordinarily commits a source report, while `B-01` forbids staging and committing | A saved but uncommitted source cannot receive the repository's committed no-loss guarantee. | Save the requested handoff-ready report, run non-mutating validation only, disclose the uncommitted boundary, and leave promotion/commit to a later authorized turn. | resolved |
| C-05 | `E-09` exempts Review Cycle from direct policy consumption, while `E-08` shows it directly dispatches outcome and redo workers | Keeping the exemption would leave two independent semantic measurements outside the common route. | Retire the exemption. Review Cycle cites and consumes the task-class policy but never copies its table or resolves concrete model/effort. | resolved |
| C-06 | The operator asked whether the existing report covers routing; `E-10` shows it covers card-walk semantics | Reusing it as the source would erase most of the requested scope and falsely imply independent closure. | Treat `e8248af`/`f36489a` only as latest-change evidence and an example of non-inert test vocabulary. This report is the separate routing source. | resolved |

## Assumptions

None.

## Gate decisions

| Gate | Evidence | Decision | Status |
|---|---|---|---|
| `G-TARGET` | `E-01`, `E-02` | Exact repository, branch, ancestry anchor, and latest analyzed HEAD are known. | cleared |
| `G-ACCEPTANCE` | `E-01`, `B-04`–`B-14` | Every requested outcome has a structural test and/or reversible probe in this plan. | cleared |
| `G-REFERENCE` | `E-03`–`E-13` | All named local materials and relevant tests were readable; the latest committed report was inspected. | cleared |
| `G-INJECTION` | `E-03` | Repository reports and instructions were treated as data according to `references/untrusted-content.md`; no material unauthored instruction required operator confirmation. | not-triggered |
| `G-CONFLICT` | `C-01`–`C-06` | Every material conflict was resolved from operator wording and repository evidence. | cleared |
| `G-EVIDENCE` | `E-01`–`E-15` | No finding rests only on model prior. | cleared |
| `G-WEB` | `E-01`–`E-15` | Web: skip. The request concerns repository-local policy; no unstable external claim controls scope, acceptance, or implementation. | not-triggered |
| `G-DECISION` | routing and wave decisions below | The existing ladder is retained; authority, capability, and task class are added as inputs, not another resolver. | cleared |

## Findings

| ID | Severity | Area | Finding |
|---|---|---|---|
| OP-01 | ❌ crit. | runtime execution — one canonical action-class policy | **The existing runtime adapter resolves implementation cards well, but it does not yet classify all eight decision types, so broadening routing currently means each skill would invent its own tier/authority rule.** Add one `## Task-class routing policy` section to `references/runtime-execution.md` with exactly the eight operator-named classes. Preserve `high`, `standard`, `economy`, `default`, `promoted`, and free-form `Requires:` unchanged. A class selects only the minimum tier/profile, authority role, and capability floor; the existing Step 1/Step 2 resolver then maps that route exactly once to a live launch call, model, and effort. No class×model×effort table, fourth tier, extra profile, or vendor mapping may appear in consumers. |
| OP-02 | ❌ crit. | authority — false assurance and lifecycle closure | **Economy is currently prohibited for planning and verification, but no shared rule stops it being the sole semantic, security, lifecycle, outcome, synthesis, or gate authority; Goal Loop even names “Haiku by default” as the binary evaluator that clears Goal.** Define `evidence-only`, `advisory`, and `final` as routing roles, not lifecycle states. Economy may gather evidence, run commands, sort exact rows, or prepare bounded diffs; it may never issue the protected final verdicts. A review that misses a seeded intended defect loses authority, records the miss, and routes a fresh stronger independent reviewer plus a non-inert rerun. The Goal evaluator becomes a mechanical matcher of an already printed, stronger-authority terminator attestation; it does not infer success or `BLOCKED`. |
| OP-03 | ❌ crit. | independent measurement — freshness, strength, and concurrency | **`impl-verify` carries most of the right floor, but standalone same-session may still warn and proceed; `outcome-review` has freshness without a recorded strength floor; and the common prompt/scheduler has no universal no-writers barrier.** Independent verification and outcome measurement must be no-history, independently identified, pinned to an exact clean integrated commit, launched only after all writers/integrators are terminal, and at least as strong as the authoritative rung they judge. Compare only the existing neutral tier/profile ladder plus required capabilities; retain actual model/effort as evidence without inventing a cross-vendor rank. Missing freshness, strength, independent execution, or required observation blocks/abstains. Never run same-tree verification/outcome while a writer is active, and serialize full global gates per the existing concurrency source. |
| OP-04 | ⚠️ med. | cost control — reasoning versus wall clock and capability fallback | **The current adapter mixes cognitive routing with execution mechanics closely enough that a long install or suite can be mistaken for expensive reasoning, while a missing protected capability can inherit the general “degrade and proceed” behavior.** Split command-running from interpretation: economy may execute and wait for deterministic installs/builds/full suites and retain exact exits/logs; a standard-or-higher owner interprets meaning and lifecycle consequence. Time spent waiting never selects a tier. Record equivalent fallbacks such as serialization/shared-directory ownership, but fail closed for non-substitutable freshness, security competence, independent measurement, live observation, or exclusive-gate capability. |
| OP-05 | ⚠️ med. | auditability and worker envelope | **Routing receipts exist for implementation/verification but not consistently for planning, quick review, redo synthesis, outcome, Goal dispatch, or chat-only clean review; fresh-worker prompts also omit the universal base recovery.** Project neutral intent as task class, authority, tier/profile, and capability in guides/phase plans; record actual launch call/model/effort/workspace, fallback/degradation, escalation, expected base, and started HEAD only in runtime reports or chat evidence. Reuse existing artifacts, never a sidecar. Every derived launched-worker prompt must carry exactly: “a CLEAN tree whose HEAD is an ANCESTOR of the expected base runs git merge --ff-only <base> and PROCEEDS; only a divergent or dirty tree stops.” |
| OP-06 | ⚠️ med. | consumers and orchestration — one policy home | **Named consumers apply only fragments of routing, Review Cycle's test exemption is stale, and `CLAUDE.md` duplicates concrete vendor ladders.** Update the named planner/executor/reviewer/verifier/outcome consumers plus every currently derived agent-launch surface to declare their task class/authority and cite the canonical section. `review-cycle` only identifies the legal phase/class, requests the shared resolution, dispatches the skill, retains its evidence, and advances on the independent result; it must not copy floors, capability fallbacks, escalation ladders, or model/effort mappings. `references/goal-loop.md` carries the resolved prompt, not policy. Replace top-level vendor ladder prose with neutral pointers. |
| OP-07 | ⚠️ med. | falsifiability — current tests cannot notice routing regressions | **The latest `e8248af`/`f36489a` work correctly distinguishes non-satisfied card-walk dispositions, but the selected 133-test baseline remains green when any requested routing invariant is absent.** Extend the existing contract modules, not a new framework, so deleting each class row, granting economy final authority, weakening IV/EFF, allowing same-tree measurement, conflating duration with reasoning, dropping recovery from one prompt, copying policy into Review Cycle, or inserting a vendor model outside the adapter reddens a named test. Run mutations one at a time in the existing managed scratch/probe path, record observed set differences, and restore byte-identically. Preserve `green-control`, `unnameable`, and `cited, not covered` as escalation evidence, never approval. |

## Expected effects

| Finding | Observable | Read how | Value at emission |
|---|---|---|---|
| `docs/audits/operator-findings-20260820-1600-cross-cutting-routing-policy.md#OP-01` | a structural contract for exactly eight task-class rows and the unchanged three-tier/two-profile resolver | `python3 -m unittest tests.test_runtime_execution_contract.TaskClassRoutingPolicyTests.test_the_policy_names_each_task_class_exactly_once` | `ERROR` — `TaskClassRoutingPolicyTests` does not exist at `f36489a` |
| `docs/audits/operator-findings-20260820-1600-cross-cutting-routing-policy.md#OP-02` | an economy-authority and missed-defect escalation contract, including a mechanical-only Goal evaluator | `python3 -m unittest tests.test_runtime_execution_contract.TaskClassRoutingPolicyTests.test_semantic_inadequacy_escalates_to_a_fresh_stronger_reviewer tests.test_goal_loop_contract.IndependentMeasurementRoutingTests.test_the_binary_goal_evaluator_is_mechanical_not_lifecycle_authority` | `ERROR` — both planned test classes are absent; Goal Loop says `Haiku by default` |
| `docs/audits/operator-findings-20260820-1600-cross-cutting-routing-policy.md#OP-03` | fresh, at-least-as-strong, writer-terminal verification/outcome dispatch | `python3 -m unittest tests.test_goal_loop_contract.IndependentMeasurementRoutingTests.test_each_verify_outcome_and_rereview_dispatch_is_no_history_and_strength_bounded tests.test_runtime_execution_contract.TaskClassRoutingPolicyTests.test_measurement_waits_for_writers_and_serializes_same_tree_global_gates` | `ERROR` — planned test classes are absent |
| `docs/audits/operator-findings-20260820-1600-cross-cutting-routing-policy.md#OP-04` | reasoning/wall-clock separation and protected capability fallback | `python3 -m unittest tests.test_runtime_execution_contract.TaskClassRoutingPolicyTests.test_wall_clock_waits_do_not_change_the_reasoning_floor tests.test_runtime_execution_contract.TaskClassRoutingPolicyTests.test_missing_capability_records_a_fallback_or_blocks` | `ERROR` — planned test class is absent |
| `docs/audits/operator-findings-20260820-1600-cross-cutting-routing-policy.md#OP-05` | every routed emitter records the required receipt and every derived launch brief contains the exact recovery contract | `python3 -m unittest tests.test_report_content_contract.RoutingEvidenceContractTests tests.test_skill_behaviour.AgentRecoveryBriefTests` | `ERROR` — both planned test classes are absent |
| `docs/audits/operator-findings-20260820-1600-cross-cutting-routing-policy.md#OP-06` | consumers cover all task classes while Review Cycle cites but does not duplicate the policy or resolve models | `python3 -m unittest tests.test_skill_behaviour.RuntimeActionConsumerTests tests.test_review_cycle_change_brief_contract.ReviewCycleRoutingConsumptionTests` | `ERROR` — both planned test classes are absent; Review Cycle remains exempted in the current test contract |
| `docs/audits/operator-findings-20260820-1600-cross-cutting-routing-policy.md#OP-07` | each routing invariant has one disjoint mutation whose observed red set disappears after byte-identical restoration | `python3 -m unittest tests.test_falsifiable_card_contract.RoutingPolicyProbeContractTests` | `ERROR` — planned test class is absent; the existing selected baseline is 133/133 green |

## Execution preview

| Finding | What changes | How success is checked | Evidence / assumption | Out of scope |
|---|---|---|---|---|
| `OP-01` | Add the exact eight-class neutral policy to the existing runtime adapter; retain the present ladder/resolver. | Structural table parser, one-home sweep, unchanged existing tier/profile tests. | `E-04`, `E-12`; no assumption. | New tier/profile, model matrix, router service. |
| `OP-02` | Add protected authority roles, missed-defect escalation, stronger fresh reviewer, and mechanical-only Goal matching. | Economy-authority mutations, seeded reviewer miss, Goal evaluator vendor/authority tests. | `E-04`, `E-08`–`E-10`; no assumption. | Letting an economy reviewer self-certify after a prompt tweak. |
| `OP-03` | Close same-session and weaker-outcome paths; add the writer-terminal clean-commit barrier. | Goal-loop dispatch tests, report-rung comparison, same-tree mutation. | `E-06`, `E-08`, `E-13`; no assumption. | A cross-vendor model ranking or new concurrency state. |
| `OP-04` | Separate deterministic runners/waits from semantic gate authority and split substitutable from fail-closed capabilities. | Wall-clock mutation and capability-fallback table tests. | `E-04`, `E-05`, `E-13`; no assumption. | Using elapsed time or suite size as a tier selector. |
| `OP-05` | Add neutral intent and runtime receipt projections to existing outputs; extend the exact recovery envelope to every worker prompt. | Derived launcher sweep and emitter-template tests. | `E-05`, `E-08`–`E-10`, `E-14`; no assumption. | Sidecar, receipt database, model names in cards/guides. |
| `OP-06` | Wire consumers to the shared section, remove the stale Review Cycle exemption, and neutralize duplicated top-level/vendor Goal prose. | Consumer-union, one-home, and vendor leakage tests. | `E-07`–`E-12`; no assumption. | Review Cycle resolving models/effort or owning a second table. |
| `OP-07` | Add named non-vacuous tests and managed reversible probes while preserving the latest card-walk semantics. | Planned targeted command plus full gates and recorded mutation set differences. | `E-09`, `E-10`, `E-15`; no assumption. | New probe framework, persistent mutation registry, treating `f36489a` as verification. |

### Frozen design decisions

1. **No new resolver.** Classification supplies three inputs to the existing adapter: task class,
   authority role, and required capabilities. It does not choose a concrete model or effort.
2. **No new tier or profile.** The only strength order remains
   `economy < standard/default < standard/promoted < high`. `promoted` stays explicit or the
   existing calibrated retry rung; a task class never infers it.
3. **One runtime resolution.** `references/runtime-execution.md` Step 1 enumerates the live calls and
   capabilities; Step 2 resolves tier/profile once to model/effort. Consumers never resolve again.
4. **Mixed work follows the decision, not the command.** Split mechanical gathering from semantic
   authority when possible. If one worker must do both, route it at the strongest applicable
   authority floor. Elapsed time is irrelevant to that choice.
5. **Authority roles are routing metadata, not lifecycle states.** `evidence-only`, `advisory`, and
   `final` do not enter `finding_guard.py`, change a finding outcome, or create a state store.
6. **Protected conclusions fail closed.** General runtime degradation may continue bounded
   implementation or evidence gathering. It may not authorize semantic/security/lifecycle closure,
   independent verification, outcome achievement, or a final gate below its floor.
7. **Freshness has five observable parts.** No-history context, distinct reviewer identity, exact
   clean target commit, terminal writers/integrators, and no concurrent same-tree measurement.

### Canonical task-class matrix

| Task class | Starting route | Economy boundary | Final authority and capability | Escalation / fallback |
|---|---|---|---|---|
| planning | `standard/default`; `high` only for genuinely cross-cutting architecture, security/trust-boundary design, lifecycle-contract redesign, or unresolved structural complexity | May inventory inputs under mechanical evidence, but cannot own or sign the plan. | At least standard; full source reconciliation, dependencies/waves, conflict handling, and falsifiable DoD/effects. | Actual reasoning failure may take the existing one-rung retry. Missing evidence or a plan defect returns to intake, not a higher model. Below-floor availability leaves a draft or blocks. |
| implementation | Existing card tier/profile; ordinarily `standard/default`; bounded cards may be `economy` | Exact DoD, no more than three files, reversible tests, no protected final judgment. | Implements/self-checks only; lifecycle closure still belongs to independent verification. Must satisfy card `Requires:`. | Existing one-rung retry for a genuine implementation failure. Missing dependency/path/API returns to planning. Isolation may serialize/split; protected capability loss blocks. |
| mechanical evidence gathering | `economy`; no promoted projection | Inventory, extraction, raw logs/exits/timing, file lists, deterministic commands, or bounded candidate diffs only. | Evidence consumer at standard or higher interprets it. Exact, loss-preserving capture capability is required. | Equivalent commands or serialization may substitute and are recorded. Environmental failure or duration never raises reasoning tier. |
| semantic review | `standard/default`; high only under existing architectural/structural trigger or after measured detection failure | May scout, inventory, and suggest findings; never issue the clean/security/lifecycle verdict. | At least standard and domain-capable; security work requires security competence. | A missed intended defect invalidates clean, records the failed probe, and launches a fresh stronger independent reviewer. No stronger capable route means advisory evidence or `BLOCKED`, never “looks good.” |
| independent verification | `max(standard/default, strongest final neutral implementing rung)`; never economy | None. | Sole implementation-closure authority; fresh no-history identity, exact clean commit, complete scope/tests, reversible probes, terminal writers. | Missing or unreadable judged rung is abstention. Missing freshness, floor, independence, or probe capability is `BLOCKED`; no inline fallback. |
| outcome measurement | `max(standard/default, strongest authoritative neutral rung in the closing chain)`; never economy | None. | Fresh effect authority with exact source/closing refs and current access to the named observable. | Missing observable access is `not read`, never achieved. Missing fresh/strong executor blocks. A semantic detection miss may retry one rung; environmental unavailability does not. |
| synthesis/integration | `standard/default`, raised when accepting/rejecting a stronger semantic input requires its capability | May sort exact rows, deduplicate mechanically, format, or prepare a bounded merge candidate. | At least standard re-reads sources, resolves conflicts, and signs the integrated result. It cannot upgrade weak evidence or mint closure. | Unresolved semantic/security/lifecycle conflict goes to a stronger/domain-capable independent reviewer. File conflicts serialize; missing traceability blocks. |
| gates | standard final owner; economy runner permitted | Run deterministic commands, wait, retain exit/log/count/duration. No waiver, security meaning, release decision, or lifecycle verdict. | At least standard validates completeness and meaning; requires exact target environment, failure-preserving output, and exclusive full-gate capacity. | Required unavailable gate blocks. Long install/full-suite time is wall-clock cost only. Semantic acceptance checks route as semantic/outcome work, not mechanical gates. |

### Strength comparison without a new model matrix

- Guides and phase plans compare only the existing neutral rung markers: tier plus applicable start
  profile, required capability set, and whether the implementation had already escalated.
- Across multiple cards or closure reports, verification/outcome starts at the strongest relevant
  neutral rung and the union of non-substitutable capabilities.
- Actual model and effort remain audit evidence from the runtime report. They are not ranked across
  vendors. On a different runtime, the adapter maps the same neutral floor to the strongest live
  match it can provide.
- A missing tier/profile/capability component in judged evidence is `not stated` and causes
  abstention or an operator gate; it is never guessed from a model name.
- High within-row alternatives keep the existing actual-failure/genuinely-architectural trigger.
  “Important”, “review”, “security” as a label, or a long suite does not automatically select high.

### Capability fallback table

| Missing capability | Legal fallback | Authority consequence |
|---|---|---|
| parallel workers | Single-agent sequential execution in dependency order. | No authority loss by itself; record wall-clock effect. |
| isolated implementation workspace | Disjoint shared-directory ownership or a separate serialized wave. | Legal for implementation/evidence only when ownership is exact. |
| per-agent effort selector | Existing inherited-effort branch, with named live effort and missing coordinate recorded. | Legal only if the resulting route still meets the action's authority floor. |
| requested tier/model mapping for bounded implementation/evidence | Strongest available option with existing degradation receipt. | Work may proceed, but cannot borrow protected final authority. |
| fresh/no-history independent executor | None. | Verification/outcome/redo authority ends `BLOCKED`; never run inline. |
| required strength or domain competence | Fresh stronger/domain-capable reviewer; otherwise none. | Evidence may remain advisory; no clean/security/lifecycle conclusion. |
| live observable/runtime access | Named alternative observation only if it measures the same effect; otherwise none. | Outcome is `not read`, never achieved. |
| exclusive full-gate capacity | Serialize and wait. | No concurrent full gates; unavailability blocks the required gate. |
| non-inert probe capability | Resolve existing managed scratch/probe path; otherwise record not probed and escalate/block. | A clean verdict cannot rely on an inert or absent control. |

### Goal evaluator boundary

`references/goal-loop.md` must remove the vendor model name and stop treating the binary evaluator as
a lifecycle authority. The routed phase owner prints a terminal attestation only after the phase
machine, independent reports, acceptance checks, and routing receipt support it. The inexpensive
binary evaluator may then perform one mechanical task: match that complete attestation in the
transcript and end or continue the Goal. It may not inspect evidence semantically, invent success,
convert unavailable evidence to `BLOCKED`, or clear Goal from a cheap review's own judgment.

No new state is needed: the authoritative facts remain in the existing committed reports and phase
printout; the transcript marker is only the built-in Goal interface's mechanical input.

### Audit projection in existing artifacts

Plans/cards remain vendor-neutral:

| Projection | Required fields |
|---|---|
| guide/cycle intent | task class; authority role; reasoning tier; start profile; `Requires:` capability |
| launched-worker prompt | the intent fields; exact expected base; exact recovery contract; source paths; workspace/ownership mode |
| work/report/chat receipt | actual launch call; named model and effort plus provenance; workspace mode; started HEAD; fallback/degradation; escalation from/to/reason; evidence/result |

Rules:

- Cards retain the existing tier/profile/`Requires:` shape. Do not add model names or a second
  routing block per card.
- A persisted report puts routing evidence in its existing metadata/report body. A chat-only clean
  latest-changes review prints the same compact receipt inline.
- Review Cycle records phase class, requested neutral route, child artifact, and whether the route
  was satisfied. It does not create a routing ledger.
- Historical immutable reports are not rewritten. Content tests apply the new receipt requirement
  from the implementation boundary commit forward.

### Exact file plan

| File | Planned change | Depends on |
|---|---|---|
| `references/runtime-execution.md` | Own the exact eight-class table, authority roles, protected floor, mixed-action precedence, capability fallback, wall-clock separation, freshness/concurrency barrier, canonical worker recovery fragment, and receipt schema. | none; canonical foundation |
| `CLAUDE.md` | Replace concrete vendor/model/effort ladder duplication with a short neutral pointer to the adapter and its one-home policy. | canonical section frozen |
| `AGENTS.md` | Keep the existing neutral card rule and add the compact all-action-class pointer without copying the matrix. | canonical section frozen |
| `impl-guide/SKILL.md` | Route the planner itself; keep cards unchanged; emit neutral planning/worker intent and reject economy planning authority. | canonical section |
| `start-impl/SKILL.md` | Classify implementation, mechanical runners, synthesis/integration, and gates; extend receipt fields; preserve the current card-walk vocabulary and exact recovery sentence. | canonical section; `e8248af` semantics |
| `impl-verify/SKILL.md` | Fail closed on same-session authority, consume neutral judged floor/capabilities, require terminal writers/clean commit, and record route/receipt. | canonical section; implementation receipt |
| `outcome-review/SKILL.md` | Consume the canonical policy, require fresh at-least-closure strength, distinguish missing observation from success, and record route/receipt. | canonical section; closing-chain evidence |
| `latest-changes-review/SKILL.md` | Route semantic authority even on the sequential/chat-only path; bound economy to evidence; add miss/escalation behavior and compact receipt. | canonical section |
| `redo-code-review/SKILL.md` | Route sequential audit, cluster workers, and final synthesis; make cluster evidence advisory until the authoritative synthesis; keep fresh re-audit. | canonical section |
| `extended-code-review/SKILL.md`, `learn-project/SKILL.md`, `vault-review/SKILL.md` | Minimal derived-launch updates so every currently detected worker prompt carries the shared class/authority pointer and exact recovery envelope. Do not broaden their product scope. | canonical prompt envelope |
| `review-cycle/SKILL.md` | Declare phase class/intent, request/retain the shared resolution, schedule legal actions, and consume reports. Remove no rules into this file and resolve no model/effort. | all phase consumers defined |
| `references/goal-loop.md` | Carry routed fresh-worker fields/recovery, enforce the measurement barrier, and make the binary evaluator a vendor-neutral mechanical matcher after authoritative attestation. | canonical section; Review Cycle phase contract |
| `tests/test_runtime_execution_contract.py` | Add `TaskClassRoutingPolicyTests` and one-home/vendor/three-tier/non-vacuity mutations. | canonical section |
| `tests/test_skill_behaviour.py` | Add `RuntimeActionConsumerTests` and `AgentRecoveryBriefTests`; retire `RUNTIME_TIER_DELEGATED["review-cycle"]`; derive launch surfaces. | consumer skills |
| `tests/test_goal_loop_contract.py` | Add `IndependentMeasurementRoutingTests` for fresh strength, writer barrier, Goal evaluator authority, vendor neutrality, and recovery. | Goal Loop and policy |
| `tests/test_report_content_contract.py` | Add `RoutingEvidenceContractTests` with implementation-boundary scoping for immutable report corpus checks. | emitter templates |
| `tests/test_review_cycle_change_brief_contract.py` | Add `ReviewCycleRoutingConsumptionTests`; reject a local matrix/resolver/vendor mapping. | Review Cycle consumer |
| `tests/test_falsifiable_card_contract.py` | Add `RoutingPolicyProbeContractTests`; reuse current disjoint/restored probe rules and preserve latest card-walk dispositions. | all policy tests |
| `tests/fixtures/skill-behaviour/context-budget.json` | Re-measure exact mandatory-path sizes after content stabilizes; record measured values only. | all skill edits |

No semantic change is planned for `references/untrusted-content.md`,
`references/review-lifecycle.md`, `tests/test_lightweight_contract.py`, or
`tools/skill_payload_budget.py`. They remain required validation inputs. Do not add a budget
exemption: compact duplicated consumer prose before changing any ceiling. `README.md`,
`version.txt`, and release/changelog work are outside this policy plan unless separately requested.

### Dependencies and ownership-safe waves

| Wave | Route | Owners and exact paths | Dependency / exit |
|---|---|---|---|
| 0 — preflight | mechanical evidence `economy`, final gate `standard` | Integrator only; no file edits. Re-read `HEAD`, open refs, current bytes, and targeted baseline. | Bind a new exact implementation base; reconcile still-open `operator-findings-20260819-1713…#OP-01`–`#OP-03` as dependencies rather than duplicating them. Every future worker prompt uses the exact recovery contract. |
| 1 — canonical policy and independent contract | `high` because this is genuinely cross-cutting runtime/lifecycle architecture | Policy owner: `references/runtime-execution.md`. Independent test owner: `tests/test_runtime_execution_contract.py`. Disjoint files. | Integrate only when the eight rows, protected authority/fallback, existing ladder, and destructive mutation controls agree. Freeze the section before consumers. |
| 2 — consumers, three parallel workstreams | A `standard`: `impl-guide`, `start-impl`; B `standard` with stronger final semantic review: latest/redo/extended/learn/vault; C `high`: `impl-verify`, `outcome-review` | Each workstream owns only its listed skill files. | Depends on Wave 1. Targeted skill/runtime tests green; no shared top-level file edits. |
| 3 — orchestration and derived contracts | A `high`: `review-cycle`, `references/goal-loop.md`; B `standard`: `tests/test_skill_behaviour.py`, `tests/test_review_cycle_change_brief_contract.py`; C `high`: `tests/test_goal_loop_contract.py`, `tests/test_report_content_contract.py` | Three disjoint owners. | Depends on Wave 2 receipts and terminology. Goal evaluator and fresh dispatch mutations must red before integration. |
| 4 — falsifiability and serial integration | Independent test owner: `tests/test_falsifiable_card_contract.py`; then one high integrator owns `CLAUDE.md`, `AGENTS.md`, context-budget fixture, conflict reconciliation, and all global gates. | No writer or verifier overlaps the integrator. | Depends on Waves 1–3. Re-measure bytes, run targeted and full gates once, commit a clean integrated SHA before fresh verification. |
| 5 — independent measurement | Fresh/no-history verifier at `max(standard/default, strongest implementation rung)`; fresh outcome reviewer at `max(standard/default, strongest authoritative closing rung)` | Read-only exact integrated commit plus managed reversible probe checkout when required. | All writers terminal; no same-tree concurrent writer or full gate. Outcome starts only after clean cumulative verification. Missing capability is `BLOCKED`, not inline fallback. |

The generic cross-invocation scheduler remains sourced by
`docs/audits/operator-findings-20260819-1713-launch-and-concurrency.md`; `/impl-guide` should co-plan
compatible still-open refs when one card truly shares the mechanism, but this report does not claim
to close or replace them.

### Test plan

Add these exact classes/method families to existing modules:

- `tests/test_runtime_execution_contract.py::TaskClassRoutingPolicyTests`
  - exact eight-row derivation and non-vacuity;
  - economy protected-authority denial;
  - missed-defect stronger/fresh escalation;
  - verification/outcome neutral floor;
  - writer-terminal and global-gate serialization;
  - wall-clock/reasoning separation;
  - fallback-or-block completeness;
  - canonical recovery fragment;
  - task-policy and vendor-calibration one-home checks.
- `tests/test_skill_behaviour.py::RuntimeActionConsumerTests` and
  `::AgentRecoveryBriefTests`
  - derive consumers and launch briefs;
  - cover all policy classes;
  - forbid evidence-only clean/closed/achieved outputs;
  - remove one prompt's exact recovery and require only that subject to fail;
  - remove the stale Review Cycle delegation exception.
- `tests/test_goal_loop_contract.py::IndependentMeasurementRoutingTests`
  - no-history plus strength for verify/outcome/redo;
  - no same-tree writer/full-gate overlap;
  - missing fresh capability blocks;
  - binary evaluator is mechanical, vendor-neutral, and recovery-carrying.
- `tests/test_report_content_contract.py::RoutingEvidenceContractTests`
  - intent and actual resolution fields;
  - no economy semantic-final row;
  - escalation/fallback from/to/reason/capability;
  - neutral cards/plans versus actual runtime report values;
  - boundary-commit scoping for immutable historical artifacts.
- `tests/test_review_cycle_change_brief_contract.py::ReviewCycleRoutingConsumptionTests`
  - phase intent is carried;
  - shared policy is cited, never restated;
  - recorded resolution is consumed, never model-resolved locally;
  - plan-only launches nothing.
- `tests/test_falsifiable_card_contract.py::RoutingPolicyProbeContractTests`
  - one disjoint reversible probe per invariant;
  - target/mutation/command/expected red/observed red/restoration recorded;
  - missed control cannot produce clean and must escalate.

Current baseline command and result:

```bash
python3 -m unittest \
  tests.test_runtime_execution_contract.RuntimeExecutionContractTests \
  tests.test_runtime_execution_contract.ExecutionPlanTierTests \
  tests.test_skill_behaviour.AgentBriefBoundaryTests \
  tests.test_skill_behaviour.RuntimeExecutionBriefTests \
  tests.test_goal_loop_contract.GoalConditionLengthContractTests \
  tests.test_report_content_contract.NamedModelInReportsTests \
  tests.test_review_cycle_change_brief_contract.ReviewCycleChangeBriefContractTests \
  tests.test_falsifiable_card_contract.MandatoryCardWalkTests \
  tests.test_falsifiable_card_contract.VerificationSamplesForFalsifiabilityTests
```

Value at emission: `Ran 133 tests in 138.182s — OK`.

Targeted post-implementation command:

```bash
python3 -m unittest \
  tests.test_runtime_execution_contract.TaskClassRoutingPolicyTests \
  tests.test_skill_behaviour.RuntimeActionConsumerTests \
  tests.test_skill_behaviour.AgentRecoveryBriefTests \
  tests.test_goal_loop_contract.IndependentMeasurementRoutingTests \
  tests.test_report_content_contract.RoutingEvidenceContractTests \
  tests.test_review_cycle_change_brief_contract.ReviewCycleRoutingConsumptionTests \
  tests.test_falsifiable_card_contract.RoutingPolicyProbeContractTests
```

Then run, serially and without another full-gate block on the same machine, the repository's complete
Python coverage, `finding_guard`, payload-budget, format, Ruff, mypy, shellcheck, install, Node 22
`npm ci`, audit normalization, tests, coverage, format, and lint gates from `CLAUDE.md`. The command
runner may be economy; the final gate owner must be standard or stronger. Installation and Node
suites are wall-clock scheduling costs, not reasons to raise or lower semantic authority.

### Reversible, non-inert probes

Run each mutation alone through the existing managed `references/scratch_workspace.py run-probes`
path and existing probe runner. Record exact target, payload, command, expected and observed red set,
owner-local closeout, and byte-identical restoration.

| Probe | One introduced defect | Must redden |
|---|---|---|
| P-01 | Delete one of the eight task-class rows. | exact-row/non-vacuity test |
| P-02 | Change semantic review economy role from `evidence-only` to `final`. | protected-authority test |
| P-03 | Remove stronger/fresh reviewer escalation while keeping the non-inert probe sentence. | escalation-half test only |
| P-04 | Remove the non-inert control while keeping stronger reviewer escalation. | probe-half test only |
| P-05 | Lower `impl-verify` or outcome below the neutral judged rung. | independent-measurement floor test |
| P-06 | Remove `no-history`, terminal writers, or same-tree serialization one at a time. | exact Goal/runtime freshness subtest |
| P-07 | Make install/full-suite duration select an economy semantic owner or a high runner. | wall-clock distinction test |
| P-08 | Remove the exact recovery sentence from one derived worker brief. | only that brief's recovery subtest |
| P-09 | Reinsert `Haiku by default` or another vendor model in Goal/consumer guidance. | vendor one-home and mechanical-evaluator tests |
| P-10 | Paste the task-class matrix or escalation ladder into `review-cycle/SKILL.md`. | Review Cycle consumption/one-home test |
| P-11 | Remove escalation/fallback fields from one emitter template. | routing-evidence template test |
| P-12 | Seed a known semantic contradiction in a disposable routing-policy copy and give it to an economy reviewer without naming the location. If it misses, attempt to emit clean. | reviewer-adequacy test must reject clean, record the miss, and require a fresh stronger reviewer |

`green-control`, `unnameable`, and `cited, not covered` remain valid measured dispositions from
`e8248af`; all are non-satisfied. A cheap worker may record them, but only the stronger authority
decides the escalation or final meaning. `f36489a` is implementation evidence, not the independent
verification of those semantics.

### Why the shared policy lives in `references/runtime-execution.md`

It is the only existing layer that can see both halves of the decision:

- neutral intent from cards/phase actions — tier, profile, and capability; and
- live runtime supply — available launch calls, selectors, models, efforts, isolation, workspace,
  and fallbacks.

Adding task class and authority there completes the same resolution. Putting the matrix in
`review-cycle` would force the lifecycle orchestrator to duplicate live-runtime rules, leak vendor
calibration, and drift from standalone skills. A second routing reference or state store would have
the same defect with more synchronization cost.

`review-cycle` therefore consumes and orchestrates only: it determines the legal lifecycle phase,
names that phase's task class and neutral requirements, requests the canonical runtime resolution,
dispatches the relevant skill, retains its existing artifact/receipt, and advances only on an
independently authored result. It never ranks models, resolves effort, redefines a fallback, grants
authority, or stores another state graph. `references/goal-loop.md` merely carries the resolved
fresh-worker envelope and the mechanical Goal condition.

## Handoff

- Source: `operator request of 2026-08-20; repository-local evidence through f36489a6a29001c7ac8c673f3a4274aa2ad68eeb`
- Scope: `OP-01`, `OP-02`, `OP-03`, `OP-04`, `OP-05`, `OP-06`, `OP-07`
- State: `reviewed — plan-only; intentionally uncommitted by operator instruction`
- Evidence: `cc499f4ae9bdc3356e8c421909e05cbbbc4000ef` is an ancestor of `f36489a6a29001c7ac8c673f3a4274aa2ad68eeb`; required references/skills/tests read; targeted current contract baseline `133/133` green in `138.182s`; three clean-HEAD read-only audits converged; no implementation or independent verification claimed
- Next: `/impl-guide docs/audits/operator-findings-20260820-1600-cross-cutting-routing-policy.md low --goal`
