# Operator findings — promoted semantic review floor and a lossless delivery envelope

**Toolkit version:** 10.0.0
**Generated:** 2026-08-21 12:22:36
**Source:** Operator requests of 2026-08-20 and 2026-08-21: preserve review quality while moving
mechanical evidence work off the strongest agents; make Codex semantic review start on Terra rather
than Luna; and add the mutation-evidence, lifecycle-artifact gate, and handover-routing work from the
supplied handover prompt to one future authorized run without duplicating existing findings or
collapsing two lifecycle packages into one identity.
**Target:** `/Users/botmateusz/workspaces/claude/claude-skills-mutation-evidence-1011`
**Branch:** `wip/20260821-1011-mutation-evidence-cycle`
**Base:** `13feb14ffcf26eeab8ea4853522fe8d424528eba`
**Analyzed HEAD:** `b17e4341118cf529a2435a28f695dfae802ca14d`
**Route:** reference-backed capability planning; plan only.
**Planning route:** task class `planning`; authority `final`; reasoning tier `high`; start profile
`promoted`; capability `cross-cutting lifecycle architecture, adversarial test design, and phase
lineage reconciliation`.

## Delivery boundary

This is the additional operator source and execution envelope, not implementation. No skill, shared
reference, test, fixture, guide, Goal package, source predecessor, branch, commit, tag, remote, or
worktree was changed as part of the plan except this new uncommitted report. No `/impl-guide`,
`/start-impl`, Review Cycle delivery, install, full quality block, merge, push, reset, stash, or clean
was run.

The original worktree at `/Users/botmateusz/workspaces/claude/claude-skills` is outside the write
scope. It contains unrelated user work. This plan lives only in the clean local WIP named above.

## Brief coverage

| Brief ID | Operator requirement | Evidence | Owning identity |
|---|---|---|---|
| B-01 | Preserve semantic, security, lifecycle, verification, and outcome quality while cheaper workers gather mechanical evidence. | E-01, E-03, E-04 | new `OP-01`; existing routing `OP-02`–`OP-04` |
| B-02 | In Codex, semantic review starts on Terra or stronger rather than trying Luna first; a stronger active Review Cycle route is never downshifted. | E-01, E-03 | new `OP-01` |
| B-03 | Reuse the existing tier/profile/capability resolver and vendor calibration instead of adding task-by-model-by-effort combinations. | E-02, E-03 | existing routing `OP-01`, `OP-04`, `OP-06`; new `OP-01` only fixes the neutral floor |
| B-04 | Make tests, gates, inventories, baselines, mutation command execution, and log collection cheaper where they are mechanical. | E-01, E-04, E-05 | existing routing `OP-02`, `OP-04`; existing mutation `OP-03` |
| B-05 | Replace the role-blind seven-module/566-test Markdown-reader union with a fail-closed staged-index artifact-role gate without removing lossless validation or executing Markdown commands. | E-05, E-06, E-07 | existing `session-waste.md#OP-03`; no new finding |
| B-06 | Price mutation evidence by independently discriminating behavior, while retaining raw `A`, selected identities, `ceil(sqrt(A))`, attribution, baselines, restoration, and serial mutable ownership. | E-08 | existing mutation `OP-01`–`OP-03`; no new finding |
| B-07 | “Give me a handover prompt for a future Review Cycle” selects handover and follows its existing wrap-up-first/urgent-exception boundary; it does not enter operator-brief/Review Cycle admission or pre-emptively mint lifecycle artifacts/run gates. | E-09, E-10 | new `OP-02` |
| B-08 | Preserve the exact worker recovery contract in every launch prompt. | E-02, E-11 | existing routing `OP-05`; package invariant |
| B-09 | Make one later authorized `run` able to sequence the work without an illegal partial merge, duplicate `OP-03`, competing card history, or a second lifecycle state store; keep today's `plan-only` handoff Stage-A-only. | E-12, E-13, E-14 | execution envelope; no new finding |
| B-10 | Stop at a decision-ready, falsifiable plan. | E-01 | this report |

## Research evidence

| Evidence ID | Kind | Exact source | Reading / boundary | Status | Supports |
|---|---|---|---|---|---|
| E-01 | operator | conversation, 2026-08-20 through 2026-08-21 | The operator accepts cheaper mechanical runners but requires Terra-or-stronger Codex semantic review, no quality loss, and one handoff covering the routing, mutation, artifact-gate, and handover-intent work. | observed | B-01–B-10 |
| E-02 | local | `docs/audits/operator-findings-20260820-1600-cross-cutting-routing-policy.md#OP-01`–`#OP-07` | The existing source already owns the eight task classes, authority separation, freshness/strength, wall-clock split, recovery receipt, one-home policy, and falsifiable probes. It must not be restated as a second resolver. | observed | B-01, B-03, B-04, B-08 |
| E-03 | local | `references/runtime-execution.md`, `## Step 2 — map the reasoning tier` and dated advisory calibration | The live adapter already has exactly three tiers and `default`/`promoted`. At this HEAD, Codex `standard/default` maps to Luna and `standard/promoted` maps to Terra; stronger routes remain ordered above it. Vendor names belong only in this dated adapter evidence, not cards or consumer policy. | observed | B-01–B-03 |
| E-04 | local | routing source matrix and `references/runtime-execution.md` | The earlier plan left ordinary semantic review at `standard/default`. That does not express the operator's accepted Terra floor. Command execution and interpretation are not yet separate task-class receipts. | observed | new `OP-01` |
| E-05 | measured | `grep -l tracked_markdown_records tests/*.py`; `unittest.defaultTestLoader.loadTestsFromNames(...)` | The current lexical rule selects eight Python files: one helper plus seven collectible test modules containing 566 tests, whether or not the staged source report is read by them. | observed | B-04, B-05 |
| E-06 | local | `references/review-lifecycle.md:296-304`; `start-impl/SKILL.md`; `impl-verify/SKILL.md` | The committed generic union applies to every staged lifecycle role. It preserves the lossless guard but cannot distinguish a source OP report from an implementation/verification report or executable change. | observed | B-05 |
| E-07 | local | `docs/audits/operator-findings-20260819-1230-session-waste.md#OP-03`; `docs/impl-guides/session-learnings-impl-guide-20260819-1620.md#IMPL-02` | The finding correctly owns artifact commit-gate economics, but its immutable card requires the now-rejected generic union. `finding_guard open` still reports the finding as `not attempted`; neither source nor guide may be rewritten. | observed | B-05, B-09 |
| E-08 | local | `docs/audits/operator-findings-20260821-1013-mutation-evidence-granularity.md#OP-01`–`#OP-03` | The committed source already owns point-to-evidence groups, selected assertion grouping with raw `A` and `ceil(sqrt(A))`, and a costed baseline/pilot plan. The supplied handover adds no fourth mutation finding. | observed | B-04, B-06 |
| E-09 | local | `handover/SKILL.md`; `operator-brief/SKILL.md`; `review-cycle/SKILL.md` | Handover already states it writes no lifecycle artifact. No active lifecycle finding protects the collision where a request names both a handover prompt and a future Review Cycle. | observed | B-07, new `OP-02` |
| E-10 | measured | live routing corpus in `tests/test_skill_behaviour.py` | The exact brief “Give me a handover prompt for a future Review Cycle” already ranks `handover` 1.5526, while `operator-brief` and `review-cycle` each rank 0.4360. A new fixture alone would therefore be green before the repair and would be false assurance; the negative side-effect boundary needs its own non-inert test. | observed | B-07, new `OP-02` |
| E-11 | operator / local | supplied handover; existing routing `OP-05` | Every future launched worker retains exactly: “a CLEAN tree whose HEAD is an ANCESTOR of the expected base runs git merge --ff-only <base> and PROCEEDS; only a divergent or dirty tree stops.” | accepted invariant | B-08 |
| E-12 | measured | `python3 references/finding_guard.py open --root .` at `b17e434` | The open set is 121/706. `session-waste#OP-03` is `not attempted` and mapped to the exact existing `IMPL-02`; routing `OP-01`–`OP-07` and mutation `OP-01`–`OP-03` are unplanned. | observed | B-09 |
| E-13 | local | `merge-reviews/SKILL.md`; `references/review-lifecycle.md`; current open set | A merge selects whole reports. Selecting the session-waste report would pull all active `OP-01`–`OP-17`; projecting only `OP-03` would be contract-invalid even though the current guard does not detect that incompleteness. | observed | B-09 |
| E-14 | local | `references/goal-loop.md:85-114`; `references/review-cycle-phase-contract.py`; `tests/test_review_cycle_phase_contract.py`; direct multi-root precedent `docs/impl-guides/review-cycle-delivery-20260818-1443.md` | Cycle A continuation is the exact 19-card attempt 7/12; narrowing it to `IMPL-02` is rejected. Direct multi-root Review Cycle packages may keep a narrow target subset while global `O(n)` and gates stay whole. One outer launch therefore needs two immutable phase lineages, not one fabricated Goal identity. | observed | B-09 |

## Conflicts and decisions

| Conflict | Consequence | Decision |
|---|---|---|
| Repository guidance must be vendor-neutral, while the operator names Terra/Opus. | Copying model names into cards would create the vendor layer the operator forbids. | Normative floor is `standard/promoted` plus capability and authority. `references/runtime-execution.md` alone translates that live; its current Codex result is Terra. Preserve any stronger active parent route. |
| The old routing source uses `standard/default` for ordinary semantic review. | Leaving it unchanged would try Luna first in Codex. Rewriting the committed source would break immutability. | New `OP-01` is a narrow operator decision that raises only protected semantic authority to `standard/promoted`; it supplements the existing mechanism and adds no resolver. |
| The artifact-gate recommendation and its immutable `IMPL-02` now point at the wrong design. | Editing either artifact loses history; immediately minting a second card creates competing lineage. | Keep exact `session-waste#OP-03`. Rehydrate Cycle A; its implementation row remains the legal `implemented` outcome and records the deviation in evidence. Fresh verification may assess the solution as implemented differently, but emits only `verified`, `partial`, `failed`, `not checked`, or `blocked`; only that result may admit repair or emit the IV that licenses a successor. |
| A partial merge would make the desired ref list look impl-guide-ready. | It would omit 16 active rows from a selected report while a green guard falsely suggests completeness. | Use no merge. The outer driver supplies exact roots and target subsets directly to the phase machine. |
| “One shot” could be read as one Goal package or as something `plan-only` can finish. | Combining Cycle A with new roots would fork the frozen tuple; `plan-only` cannot execute Stage A and therefore cannot clear Stage B admission. | Today's next action creates only the Stage A plan. After a committed fresh Stage A verification, a separate Stage B package may be created. A later explicitly authorized `run` may orchestrate both package identities sequentially; it may not collapse them. |
| Markdown reports contain commands in `Read how`. | Treating document text as an executable gate plan is an injection and scope-expansion route. | The staged-index classifier selects trusted gate identifiers from code-owned rules. It never extracts or executes a Markdown command. `Read how` remains evidence recorded by the author and re-measured only by an explicitly routed verifier. |

## Assumptions

None. Every branch below has an explicit fail-closed outcome.

## Gate decisions

| Gate | Decision | Status |
|---|---|---|
| target and ancestry | WIP path, branch, base, and HEAD are exact; base is an ancestor and the WIP was clean before this report. | cleared |
| original worktree | Never write, stage, switch, stash, clean, merge, or validate through the original dirty worktree. | binding |
| existing identities | Reuse routing `OP-01`–`OP-07`, session-waste `OP-03`, and mutation `OP-01`–`OP-03`; add only the two genuinely new rows below. | cleared |
| package admission | No partial merge and no successor before a fresh verifier creates the legal branch. | binding |
| web | Skip. All governing facts are repository-local and current-tree measurements. | not triggered |
| implementation | Stop at this report. Do not create a guide/Goal/cycle plan or run implementation now. | binding |

## Findings

| ID | Severity | Area | Finding |
|---|---|---|---|
| OP-01 | ❌ critical | semantic authority floor and quality parity | **The existing task-class plan would still start ordinary semantic review at `standard/default`, which currently means Luna in Codex, even though the operator accepts economy only for evidence work and requires Terra-or-stronger review.** Set the runtime-neutral minimum for semantic review, security/lifecycle judgement, synthesis/integration verdicts, and protected final gates to `standard/promoted`; never downshift a stronger active parent or the work being judged. Economy remains legal for inventory, deterministic commands, baselines, log/result extraction, and bounded diff preparation, but its output is evidence-only. A protected authority must re-read the evidence, run a defect-sensitive probe, and own the verdict. A missed seeded defect invalidates clean, records the miss, and escalates to a fresh stronger reviewer. No new tier, profile, model/effort cross-product, vendor table, or routing store is introduced. |
| OP-02 | ⚠️ medium | handover intent precedence and negative side effects | **The generic handover capability is closed, but no contract protects a request that names a handover prompt for a future Review Cycle from entering operator-brief/Review Cycle admission first.** Select `handover`, then follow its existing boundary: `session-wrap-up` runs first unless the documented urgent machine-ending exception applies; handover itself emits the prompt and, when unfinished work exists and the operator authorizes it, WIP state. The future-cycle phrase must not enter operator-brief/Review Cycle admission or create a spec, OP source, implementation guide, Goal doc, parent cycle, decision report, or pre-emptive gate run. Add the exact EN collision fixture and a Polish counterpart, but do not count their already-green ranking as the repair. Add a non-inert boundary test/probe that preserves wrap-up-first/urgent-exception behavior and reddens when the handover route can mint a lifecycle artifact or execute a gate before the receiving session starts. |

## Expected effects

| Finding | Observable | Read how | Value at emission |
|---|---|---|---|
| `docs/audits/operator-findings-20260821-1222-review-quality-floor-and-delivery-envelope.md#OP-01` | The shared task-class contract requires `standard/promoted` for protected semantic authority, preserves a stronger parent/judged rung, and rejects economy as final; consumers carry the neutral route without model names. | `python3 -m unittest tests.test_runtime_execution_contract.TaskClassRoutingPolicyTests tests.test_goal_loop_contract.IndependentMeasurementRoutingTests` | exit 1 — both planned test classes are absent |
| `docs/audits/operator-findings-20260821-1222-review-quality-floor-and-delivery-envelope.md#OP-02` | Exact EN/PL “handover for a future Review Cycle” cases select handover, and a separate behavior contract proves no spec/source/guide/Goal/gate side effect occurs. | `python3 -m unittest tests.test_skill_behaviour.HandoverIntentPrecedenceTests tests.test_review_cycle_change_brief_contract.HandoverExclusionContractTests` | exit 1 — both planned test classes are absent; the ranking fixture by itself would already be green |

## Quality-equivalent routing policy

This table is a planning delta to the existing routing source. It does not replace the canonical
policy that implementation must put in `references/runtime-execution.md`.

| Task class | Cheapest legal execution owner | Final authority floor | What prevents quality loss |
|---|---|---|---|
| planning | none; evidence inventory may be economy | `high` for this cross-cutting package | Planner owns dependencies, scope, probes, and phase legality; evidence workers cannot choose acceptance. |
| implementation | card route; economy only for tightly bounded/mechanical cards | integrator at least `standard/promoted`, `high` for cross-cutting policy | Bounded diffs are reviewed at integration; failure gets one existing-rung escalation. |
| mechanical evidence gathering | economy or direct deterministic command runner | evidence-only | Exact argv, commit, exit, stdout/stderr artifact, duration, and restoration are retained; no clean/closed/achieved claim. |
| semantic review | economy may inventory only | `standard/promoted`; capability can raise to `high` | Fresh strong reviewer, defect-sensitive probe, miss-triggered escalation, and no downshift from stronger parent. |
| independent verification | economy forbidden as verifier | `max(standard/promoted, strongest authoritative implementation rung)` | No history, exact clean commit, terminal writers, separate workspace, non-inert probes, abstain/BLOCKED if capability is unavailable. |
| outcome measurement | economy may collect observations only | at least the closing authority and `standard/promoted` | Fresh observation, original effect source, no same-tree writer, missing observable is not success. |
| synthesis/integration | economy may prepare a bounded candidate diff/evidence index | `standard/promoted`, or `high` when architecture/security requires it | Integrator re-reads originals, reconciles contradictions, owns global gate meaning, and records fallback/escalation. |
| gates | economy may run/wait for deterministic commands | `standard/promoted` verdict owner; security/lifecycle capability may require `high` | Wall-clock cost never selects reasoning tier. Raw green is evidence; authority interprets relevance, baseline, and lifecycle consequence. |

On the current dated adapter, `standard/promoted` resolves to Terra at the strongest accepted Codex
effort and to the adapter's recorded promoted Claude rung. If the Review Cycle controller or judged
work is already at any stronger live rung, final semantic work stays at least there; the policy is a
floor, never a reason to spend less on the authority. Concrete coordinates remain evidence in the
dated adapter and runtime receipt, not consumer policy.

### What becomes cheaper and what does not

| Work | Cost change | Boundary |
|---|---|---|
| `git` inventory, exact path/ref extraction, source/guide row inventory | economy | Output is a cited inventory, never prioritization or closure. |
| installs, builds, full suites, targeted tests, mutation command execution | economy command runner | Long waits are wall-clock cost. A promoted/stronger owner decides whether the command and result prove the gate. |
| baseline collection, red-set capture, log normalization, raw `A` and selected-identity extraction | economy | All raw evidence is retained; ambiguous/uncollected evidence stops. |
| bounded diff preparation with exact files and acceptance already fixed | economy allowed | Semantic integrator reviews and owns the landed result. |
| review conclusions, security judgement, lifecycle phase admission/closure | unchanged or stronger | `standard/promoted` minimum; high when capability requires it. |
| fresh `impl-verify` and `outcome-review` | unchanged | At least as strong as the work/closure judged, fresh context, isolated from active writers. |
| synthesis, conflict resolution, final gate verdict | unchanged | Protected authority; no economy clean verdict. |

## Refinement of `session-waste#OP-03` without another finding

The source identity remains
`docs/audits/operator-findings-20260819-1230-session-waste.md#OP-03`. The desired implementation is
a role-aware replacement for the generic union, not a second problem statement.

### Staged-index artifact-role gate

| Staged state | Required plan | Explicitly not required |
|---|---|---|
| new/changed source OP report only | `finding_guard.py check`; source-report structural/content class; verify every `Read how` has a recorded emission value and provenance; exact-path commit | generic Markdown-reader union; executing a command copied from the report; Python/Node/full quality block |
| implementation or verification report only | `finding_guard.py check`; the staged report content-reader class for that exact role; exact-path commit | unrelated source-report readers; executable-code gates unless executable paths are also staged |
| guide, Goal, cycle plan, merge, decision, or outcome artifact | `finding_guard.py check`; the exact structural/content class derived for that role | every module containing the shared helper |
| code, tool, test, shell, fixture, or skill behavior change | relevant targeted tests and lint/type/format gates derived from owned paths; final integration block when behavior changed | lifecycle-only shortcut |
| mixed roles | union of the role plans, de-duplicated by trusted gate identifier | choosing the cheapest single role |
| unknown role, unstaged lifecycle path, foreign dirty path, ambiguous heading/path, or classifier failure | fail closed and name every unresolved path/reason | guessing, silently falling back to the generic union, or staging foreign work |

Preferred implementation seam: extend the existing stateless `references/finding_guard.py` parser
with `derive_staged_gate_plan(root) -> GatePlan` and a staged-index `gate-plan --format json` mode
that emit only a closed `GateId` set plus role/path evidence. Add
`tools/lifecycle_gate_dispatch.py` as the sole executable dispatcher: its closed enum maps each
known `GateId` to an immutable code-owned argv tuple, refuses an unknown/missing ID before executing
anything, accepts no free-form command argument, and never reads Markdown content as argv. Focused
tests own the API/CLI boundary and prove a marker-writing `Read how` cannot affect the command list.
This reuses the existing role parser while adding no registry, sidecar, receipt store, or second
lifecycle parser.

The immutable `IMPL-02` is not edited. The implementation report records legal outcome
`implemented` and places the role-blind-DoD deviation, exact changed paths, and evidence in its
deviation/evidence fields. Fresh verification may assess the solution under its human-readable
“Implemented differently” category because the original expected effect—named, bounded, lossless
artifact commit gates—is achieved with stronger evidence and lower irrelevant cost; the lifecycle
row is `verified` only if that assessment is accepted, otherwise `partial`, `failed`, or `blocked`.

## Mutation evidence contract retained from the committed source

| Invariant | Planned rule |
|---|---|
| full point coverage | Every Edge case/Test scenario point maps to exactly one auditable evidence group. |
| lawful grouping | Several points/assertions share a group only when one executed product mutation and its measured red set discriminate every member. |
| verifier sample | Preserve raw `A`, the selected assertion identities, and `ceil(sqrt(A))`; grouping changes run count, not the selected sample. |
| attribution | Record group ID, members, mutation, command group, predicted and observed red set, baseline source, run status, and actual action count. Split on ambiguity. |
| cost plan | Before the series, record evidence groups, command groups, measured/inherited baselines, mutated runs, total actions, and predicted red sets. |
| pilots | Run one or two compile-safe pilots. Any mismatch, neutral, or uncollected result stops the remaining series and repairs the plan. |
| mutable ownership | One owner mutates/restores one checkout serially. No same-tree concurrent verifier or probe writer. |
| restoration | Preserve differential baselines and raw results; restore byte-identically and prove clean state before the next group. |

## One future authorized run, two immutable phase lineages

“One shot” is available only to a later explicitly authorized `run` that persists through both
stages. It does not mean one Goal identity, because the first stage already belongs to a frozen
Cycle A package. This turn remains plan-only: its next package is Stage A alone.

### Stage A — adjudicate the existing gate-economics card

1. Re-run `python3 references/finding_guard.py open --root .` and resolve exact paths/HEAD. Any
   changed identity or missing committed predecessor fails closed.
2. Rehydrate Cycle A's retained tuple and admit exact attempt 7/12:
   `docs/impl-guides/session-learnings-impl-guide-20260819-1620.md`, both original source reports,
   and all `IMPL-01`–`IMPL-19`. A singleton `IMPL-02` start is illegal at the current state.
3. Treat current direct commits only as evidence inputs. Emit the still-missing implementation
   report for the admitted attempt; do not retroactively claim closure.
4. For `IMPL-02`, implement the staged-role plan above and emit implementation outcome
   `implemented`, keeping exact source `session-waste.md#OP-03`; record the immutable-DoD deviation
   and changed-path evidence explicitly. Run its targeted tests/probes and the one integration gate
   block required by the behavior-changing attempt; an economy runner may execute commands, but not
   judge them.
5. Launch fresh independent verification, at least as strong as the strongest implementation rung,
   on a clean committed integration SHA with all writers terminal.
6. Branch only on that verifier's legal lifecycle outcome:
   - `verified` after accepting the implemented-differently assessment → no successor;
   - `partial`, `failed`, or `blocked` with no target IV → exact same-guide selective `IMPL-02` repair, then newer report and
     fresh verification;
   - material immutable-card/spec conflict emits target `IV-nn` → `/impl-guide` that exact verify
     report is the sole legitimate successor; its card retains the IV and original `OP-03` lineage.
7. Stage B stays closed until the Stage A target is cumulatively verified. Do not pre-mint the
   successor or a duplicate OP.

### Stage B — direct multi-root routing, handover, and mutation delivery

Create the new Review Cycle package only after Stage A clears. Use `entry_projection: none`, start
profile `promoted`, and these ordered original roots/target refs:

| Ordered root | Exact target subset |
|---|---|
| `docs/audits/operator-findings-20260821-1222-review-quality-floor-and-delivery-envelope.md` | `OP-01`, `OP-02` |
| `docs/audits/operator-findings-20260820-1600-cross-cutting-routing-policy.md` | `OP-01`–`OP-07` |
| `docs/audits/operator-findings-20260821-1013-mutation-evidence-granularity.md` | `OP-01`–`OP-03` |

The fixed Stage B target subset is 12 exact refs. Global `O(n)`, regression, consistency, and
quality gates remain whole; every other open ref stays visible legacy evidence and cannot enter
cards without the normal operator scope gate. Outcome measurement runs separately for all three
ordered original roots on the same cumulative clean verification head. The projection is `none`;
do not create `merged-review-v4.md` as a partial-merge workaround.

## Exact implementation file plan

This table adds the handover scope to the existing routing and mutation source plans. `/impl-guide`
must re-ground line numbers and byte budgets at its own exact base.

| Ownership group | Exact files | Planned change | Dependency |
|---|---|---|---|
| Stage A role authority | `references/finding_guard.py`, `references/review-lifecycle.md`, `tools/lifecycle_gate_dispatch.py` | Add staged-index role derivation, closed trusted gate IDs, immutable code-owned argv dispatch, mixed/unknown/unknown-ID fail-closed behavior, and keep lossless validation. | Cycle A admission |
| Stage A emitters | `start-impl/SKILL.md`, `impl-verify/SKILL.md` | Replace the generic lexical union with the shared role-plan invocation and exact-path/foreign-work boundary. | role authority frozen |
| Stage A tests | `tests/test_finding_guard.py`, `tests/test_lifecycle_gate_dispatch.py`, `tests/test_runtime_execution_contract.py`, `tests/test_report_content_contract.py`, `tests/test_lightweight_contract.py` | Exercise staged roles, closed ID→argv mapping, unknown IDs, mixed/unknown paths, source/report readers, untrusted Markdown command inertness, and lossless preservation. | role authority API |
| canonical routing | `references/runtime-execution.md` | Own all eight task classes, authority roles, `standard/promoted` protected semantic floor, stronger-parent rule, fallback/escalation, wall-clock split, recovery, and receipt schema. | Stage A verified |
| planner/executor consumers | `impl-guide/SKILL.md`, `start-impl/SKILL.md` | Carry neutral task class/authority/capability; preserve existing tier/profile resolver; add evidence-group Card walk contract. | canonical routing |
| verification/outcome | `impl-verify/SKILL.md`, `outcome-review/SKILL.md` | Fresh at-least-as-strong route, raw assertion/group report, outcome observation floor, no same-tree writers. | canonical routing; implementation receipt |
| semantic review consumers | `latest-changes-review/SKILL.md`, `redo-code-review/SKILL.md`, `extended-code-review/SKILL.md`, `learn-project/SKILL.md`, `vault-review/SKILL.md` | Economy evidence is advisory; final synthesis starts promoted; miss escalates to fresh stronger review plus probe. | canonical routing |
| orchestration | `review-cycle/SKILL.md`, `references/goal-loop.md` | Consume the shared route; preserve package/phase strength, recovery, writer barrier, and mechanical Goal matcher. No local matrix/resolver. | all consumer receipts |
| handover precedence | `handover/SKILL.md`, `operator-brief/SKILL.md`, `review-cycle/SKILL.md` | State intent precedence, preserve wrap-up-first/urgent-exception behavior, and forbid admission/artifact/gate side effects for a future-cycle handover request. | no routing-layer creation |
| behavior/routing fixtures | `tests/fixtures/skill-behaviour/routing-briefs.json`, `tests/test_skill_behaviour.py`, `tests/test_review_cycle_change_brief_contract.py` | Add EN/PL collision rows, re-measure corpus, and separately test the no-side-effect boundary. | handover wording stable |
| routing/independence tests | `tests/test_runtime_execution_contract.py`, `tests/test_goal_loop_contract.py`, `tests/test_report_content_contract.py`, `tests/test_falsifiable_card_contract.py` | Cover task classes, promoted floor, authority/fallback, receipts, fresh strength, recovery, grouped evidence, pilots, and non-inert probes. | consumers stable |
| top-level integration | `CLAUDE.md`, `AGENTS.md`, `tests/fixtures/skill-behaviour/context-budget.json` | Keep only neutral pointers, re-measure mandatory-path budgets once, and avoid a new exemption unless live measurement requires it. | all content stable |

No lifecycle state store, routing ledger, vendor-specific consumer layer, fourth tier, third start
profile, report registry, or commands-from-Markdown executor is in scope.

## Dependency-safe waves

| Wave | Owners / task route | Exit |
|---|---|---|
| A0 — exact continuation admission | high phase integrator; read-only open-set/tuple replay | Exact Cycle A 19-card attempt 7/12 admitted; otherwise `BLOCKED`. |
| A1 — role-aware gate and current attempt evidence | standard/promoted implementation; economy command runner allowed; one serial tree owner | Role classifier, closed dispatcher, and emitters agree; all 19 card rows receive honest dispositions; targeted tests and non-inert probes pass. |
| A2 — Cycle A integration and fresh verification | high/promoted integrator, then fresh at-least-as-strong verifier | Clean committed SHA; verifier chooses accepted/repair/IV branch; `session-waste#OP-03` no longer awaits adjudication before B0. |
| B0 — direct package bootstrap | high planner; no implementation | Three ordered roots, 12 exact refs, `entry_projection:none`, promoted profile, new Goal tuple, exact base, and recovery fragment recorded. |
| B1 — canonical runtime policy | high policy owner plus independent test owner on disjoint files | Eight rows, protected floor, fallback/escalation, wall-clock split, and one-home/vendor checks agree. |
| B2 — routing consumers | parallel standard/promoted owners with disjoint file groups; verification/outcome owner may be high | Targeted consumer tests green; no local resolver or model names outside adapter. |
| B3 — mutation evidence | standard/promoted `start-impl` and `impl-verify` owners serial where files overlap; independent falsifiability test owner | Grouping retains full coverage/sample; cost/pilot plan and restoration tests green. |
| B4 — handover and orchestration | standard/promoted handover owner; high Review Cycle/Goal owner; separate routing-test owner | EN/PL routing and negative-side-effect probes red on removal; phase consumer cites shared policy only. |
| B5 — serial integration | one high integrator; economy runner may execute gates | Byte budgets re-measured once; targeted suite, full repository block, install, and reversible probes recorded on one clean integrated SHA. |
| B6 — independent verification and outcomes | fresh, no-history, at least strongest judged rung; no active writer | Cumulative conformance clean, then all three roots measured in order; unavailable protected capability is `BLOCKED`. |

## Targeted test plan

Add or extend these existing modules; names are acceptance contracts, not permission to create a
parallel framework:

- `tests.test_finding_guard.StagedArtifactRoleGatePlanTests`
  - exact staged-index role for source, guide/Goal/plan, implementation, verification, outcome, and
    mixed changes;
  - unknown, unstaged, foreign, ambiguous, and parser failure stop with named paths;
  - no Markdown code fence or `Read how` string becomes executable argv;
  - generic helper-union restoration reddens the role-specific expectation.
- `tests.test_lifecycle_gate_dispatch.LifecycleGateDispatchTests`
  - every `GateId` has exactly one immutable argv tuple and every dispatcher entry has a planner ID;
  - unknown, missing, duplicated, or free-form command input refuses before the first subprocess;
  - Markdown text and a marker-writing `Read how` cannot alter argv or create the marker.
- `tests.test_runtime_execution_contract.TaskClassRoutingPolicyTests`
  - exact eight task classes and no fourth tier/profile;
  - protected semantic authority is `standard/promoted`, economy is evidence-only, and stronger
    parent/judged work cannot downshift;
  - command duration never selects authority; fallback/escalation and exact recovery are complete.
- `tests.test_goal_loop_contract.IndependentMeasurementRoutingTests`
  - fresh no-history strength, terminal writers, same-tree exclusion, capability-unavailable block,
    and mechanical Goal matcher.
- `tests.test_skill_behaviour.HandoverIntentPrecedenceTests` and
  `tests.test_review_cycle_change_brief_contract.HandoverExclusionContractTests`
  - exact EN/PL collision ranking;
  - removal of the handover boundary admits a forbidden artifact/gate and reddens even if ranking
    remains handover-first.
- `tests.test_falsifiable_card_contract.CardWalkEvidenceGroupTests`,
  `FalsifiabilitySampleGroupingTests`, and `ProbePlanCostAndPilotTests`
  - point coverage, one discriminating mutation per lawful group, raw `A`, selected identities,
    `ceil(sqrt(A))`, action count, pilot stop, serial mutable ownership, and restoration.
- `tests.test_report_content_contract.RoutingEvidenceContractTests`
  - neutral intent versus actual runtime receipt, execution owner versus verdict owner, escalation,
    fallback, base/HEAD/workspace, evidence groups, Stage A legal `implemented` outcome plus explicit
    deviation, and the verifier's legal disposition.

After each wave run only the tests owned by changed behavior. Run the repository's complete Python,
finding guard, payload, format, Ruff, mypy, shellcheck, install, and Node 22 block once per integrated
behavior-changing attempt, not once per evidence worker. An economy runner may wait for it; the
promoted/stronger integrator and fresh verifier own its meaning.

## Reversible, non-inert probes

| Probe | One reversible defect | Required red/stop |
|---|---|---|
| P-01 | Change semantic review from `standard/promoted` to `standard/default`. | protected-floor test; current Codex adapter would otherwise select Luna |
| P-02 | Let economy evidence emit `clean` after a seeded contradiction it failed to identify. | clean rejected; miss and fresh stronger escalation required |
| P-03 | Downshift a high/strong parent at synthesis or verification. | stronger-parent/judged-rung test |
| P-04 | Delete one task-class row or copy the matrix into `review-cycle/SKILL.md`. | exact-row or one-home consumer test |
| P-05 | Remove the recovery sentence from one derived worker prompt. | only that prompt's recovery subtest |
| P-06 | Stage a source OP report and restore the seven-module lexical union. | role plan differs; source-specific gate test reddens |
| P-07 | Stage an implementation report plus an executable file, then classify only the report. | mixed-role fail-closed/union test |
| P-08 | Put a marker-writing shell/Python command in a Markdown `Read how`/fence. | marker remains absent; gate plan contains trusted IDs only |
| P-09 | Supply an unknown, unstaged, foreign, or ambiguous lifecycle path. | named refusal; no guessed gate list |
| P-10 | Map two points to a group whose one mutation reddens only one member. | group rejected and split required |
| P-11 | Drop one selected assertion while leaving raw `A` and formula text. | sample identity/ceil contract reddens |
| P-12 | Make pilot observation differ from the predicted red set and continue the series. | stop-before-remaining-actions test |
| P-13 | Remove source restoration or allow concurrent mutable owners. | restoration hash/clean-state or exclusive-owner test |
| P-14 | Remove handover intent precedence or wrap-up-first/urgent-exception preservation while leaving the routing scores unchanged. | negative-side-effect/boundary test reddens |
| P-15 | Run verification while a writer or whole gate is active in the same tree. | fresh measurement admission refuses |

Every probe records target, mutation, command, expected red set, observed red set, restoration proof,
and owner. A cheap worker may execute and report those facts; only the protected authority decides
whether they satisfy the invariant.

## Routing receipt and unavailable-capability fallback

Every launched action records in an existing guide/report/chat receipt:

- task class and authority (`evidence-only`, `advisory`, or `final`);
- requested neutral tier/profile/capability and the stronger parent/judged floor;
- actual runtime call, model, effort, workspace mode, exact expected base, and started HEAD;
- execution owner versus interpretation/verdict owner;
- fallback or escalation from/to/reason and whether a seeded probe was missed;
- exact evidence artifacts, gate IDs, mutation groups, and restoration result.

Fallback is asymmetric: a missing economy runner moves the mechanical command to an available
stronger runner; it never blocks quality. A missing protected freshness, independence, security,
observation, isolation, or strength capability does not degrade—the authority abstains and the phase
ends `BLOCKED`. No fallback creates a new model rank or compares vendor names across runtimes.

## Why `references/runtime-execution.md` is shared policy and Review Cycle only consumes it

`references/runtime-execution.md` is the existing boundary that sees both neutral intent
(tier/profile/capability/authority) and live supply (available launch calls, model/effort selectors,
workspace/isolation, and fallbacks). Adding task class and protected floor there broadens the one
resolver already in use. It does not multiply effort resolution: each action still resolves the
same two runtime coordinates once through the existing ladder.

Review Cycle sees lifecycle legality and sequencing, not runtime inventory. It names the phase's
task class, preserves the requested neutral route, asks the shared adapter to resolve it, dispatches
the appropriate skill, retains the receipt, and advances only on independently authored evidence.
If it copied model names, floors, fallbacks, or the class matrix, standalone skills and the cycle
would drift. If it stored the result separately, Markdown would cease to be the single lifecycle
authority. Therefore Review Cycle consumes/orchestrates the policy and owns no resolver, vendor
mapping, routing ledger, or second state graph.

## Handoff

- Source: `operator requests of 2026-08-20 and 2026-08-21`, plus the exact committed sources and current-tree measurements in `## Research evidence`
- Scope: `OP-01`, `OP-02`
- State: `reviewed — plan-only; intentionally uncommitted and not yet covered by the committed no-loss guarantee`
- Evidence: clean WIP at `b17e4341118cf529a2435a28f695dfae802ca14d` before report emission; `finding_guard open` = 121/706; generic artifact gate = 7 collectible modules / 566 tests; handover collision ranking = 1.5526 versus 0.4360; three independent read-only audits converged on identity, merge, and phase legality
- Next: hand this report to `/review-cycle plan-only` for Stage A only. It must emit the exact Cycle A continuation/adjudication package and stop before `/start-impl`; it must not mint a Stage B guide/Goal/parent. After committed fresh Stage A verification clears the gate, use this report's fixed Stage B manifest (`entry_projection: none`, 12 exact target refs, `--runtime-profile promoted`) to create the separate direct multi-root package. A later explicitly authorized `run` may perform both sequentially. A direct partial `/merge-reviews` or `/impl-guide` call on only this file is not lossless for the existing refs.
