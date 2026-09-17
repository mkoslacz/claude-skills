# Operator findings — scoped outcome measurement

**Generated:** 2026-09-17 11:37:00
**Toolkit version:** 15.0.0
**Source:** Operator's 2026-09-17 `/review-cycle` request, including its five acceptance criteria and Asystent 2.0 I1-alpha evidence at `/Users/botmateusz/workspaces/asystent-2`, commit `ae7abc3`.
**Target:** `/Users/botmateusz/workspaces/claude/claude-skills`; isolated execution checkout `/tmp/plumbrule-scoped-outcome`.
**Baseline:** `4327c8b7d5aca807c77e678a621b25576e10c760`
**Route:** `direct-change`, execution mode `run`, severity floor `medium`, Start profile `default`.

## Brief coverage

| Brief ID | Operator requirement | Evidence | Findings |
|---|---|---|---|
| B-01 | After any verification, findings whose own cards that report explicitly marks `verified` may receive scoped outcome measurement concurrently with repair of `partial`, `failed`, or `blocked` cards. | E-01, E-02, E-03 | OP-01, OP-02, OP-03 |
| B-02 | Scoped outcome takes the current verification report as its second argument, identifies itself as scoped, and enumerates the exact measured finding refs. | E-01, E-02, E-04 | OP-01 |
| B-03 | A scoped `EFF-nn` is an ordinary effect finding with ordinary consequences, never provisional. | E-01, E-03 | OP-03, OP-05 |
| B-04 | Closing outcome re-measures a scoped `achieved` finding if and only if a file in its cards' declared scope changed since the commit the scoped report names, using the existing card re-measurement rule. | E-01, E-02, E-03 | OP-04 |
| B-05 | Closing outcome still requires cumulative clean and accounts for every original root; scoped measurement is an addition. | E-01, E-02, E-03 | OP-05 |
| B-06 | Outcome on a dirty card remains forbidden: eligibility is its own verified outcome, never impatience; unfinished work does not become disguised EFF work. | E-01, E-03 | OP-02 |
| B-07 | A verification report remains the structural second argument; outcome never runs before verification exists. | E-01, E-03, E-04 | OP-01, OP-02, OP-05 |
| B-08 | Preserve the four terminators, six operator gates, and the two closures: independent `verified` outcome or operator-confirmed decision row. | E-01, E-02, E-03 | OP-03, OP-05 |
| B-09 | Motivation: Asystent I1-alpha has 78 findings/cards, 73 implemented and five blocked; 32 at target; independent sweeps cost about 20 minutes with six jobs or 100 minutes sequentially, dominated by 60-second intake waits. | E-01, E-05 | Informational evidence; no external-project change or timing target is requested. |
| B-10 | AC1: mixed `verified`/`partial` verification admits a scoped report naming exactly the verified subset. | E-01, E-06 | OP-01; acceptance restatement of B-01/B-02. |
| B-11 | AC2: selecting findings whose cards are partial is refused with the blocking card outcome named. | E-01, E-06 | OP-02; acceptance restatement of B-06. |
| B-12 | AC3: scoped outcome and repair `/start-impl` for the same guide may both be in flight without invalidating either admission. | E-01, E-06 | OP-03; acceptance restatement of B-01. |
| B-13 | AC4: closing re-measures a scoped achievement touched by repair and does not re-measure one with untouched card scope. | E-01, E-06 | OP-04; acceptance restatement of B-04. |
| B-14 | AC5: closing refuses dirty cumulative verification and still covers every original root. | E-01, E-06 | OP-05; acceptance restatement of B-05. |
| B-15 | Change outcome-review admission only. Its expected-effect re-reading semantics remain intact and it closes nothing. | E-01, E-04 | OP-01, OP-02, OP-03, OP-04, OP-05 |

## Research evidence

| Evidence ID | Kind | Exact source | Reading / boundary | Status | Supports |
|---|---|---|---|---|---|
| E-01 | operator | Current conversation, user message beginning `run /review-cycle on this repository.` | Explicit target, five outcomes, boundaries, execution authority, and motivating external measurements. External counts/timings are operator-supplied and were not re-measured. | observed | B-01–B-15; OP-01–OP-05 |
| E-02 | local | `review-cycle/SKILL.md`, `references/review-cycle-scheduling.md`, `references/goal-loop.md` at baseline | Delivery and Goal paths admit outcome only after cumulative clean; scheduling lacks a scoped outcome candidate. Card re-measurement already uses non-verified current outcome or changed declared scope. | observed | B-01, B-02, B-04, B-05, B-08; OP-01, OP-03, OP-04, OP-05 |
| E-03 | local | `references/review-cycle-phase-contract.py`; `references/prototype-delivery-phase-machine.md`; `tests/test_review_cycle_phase_contract.py` at baseline | The oracle owns repair admission, cumulative closure, root/effect queue, and phase legality. Existing `EvidenceAndTransitionTests.test_verify_dirty_cannot_enter_outcome` requires cumulative clean; no scoped outcome API exists. | observed | B-01, B-03–B-08; OP-01–OP-05 |
| E-04 | local | `outcome-review/SKILL.md`; `references/review-lifecycle.md` at baseline | Outcome accepts a source and verification report, re-reads expected effects, emits ordinary EFF findings, and closes nothing. This request extends admission rather than the measurement semantics or closure vocabulary. | observed | B-02, B-07, B-15; OP-01, OP-02, OP-05 |
| E-05 | supplied-reference | `git -C /Users/botmateusz/workspaces/asystent-2 show ae7abc3:acceptance/run.py` | `--jobs` uses independent child probes; its help describes waiting for the design's 60-second intake window. A source comment records sequential 32/78 versus parallel 31/78, with OP-01 run exclusively. No expensive sweep was rerun; 73/5 and elapsed durations remain E-01 evidence. | observed | B-09 |
| E-06 | runtime | The five exact `Read how` commands below, executed at `4327c8b7d5aca807c77e678a621b25576e10c760` | Each returns `behavioral_pass=False`: its named behavioral acceptance test does not exist. Forward discriminant: implement the behavior and test, yielding True; retained tests against reverted production scope must return False. | observed | B-10–B-14; OP-01–OP-05 |
| E-07 | memory | `/Users/botmateusz/workspaces/obsidian/brain/AI/__manifest.md`, `AI/Working-Agreement.md`, `AI/Owner-Profile.md`; search of `AI/Sessions/` for scoped outcome, ae7abc3, I1-alpha | Parent read canonical local memory and found no earlier scoped-outcome implementation. `2026-09-16-1232-claude-asystent-audyt-r7-gotowosc-review-cycle.md` supplies readiness context only. MCP is unavailable independently of the readable local vault. | observed | B-09; no additional scope |

**Web:** skip. E-01–E-06 settle every material repository-owned claim; the operator requested no web research and no unresolved externally governed, unstable, or high-stakes claim controls this change.

## Conflicts

None.

## Assumptions

None.

## Gate decisions

| Gate | Evidence | Decision | Status |
|---|---|---|---|
| G-TARGET | E-01, baseline Git identity | Exact target and isolated checkout agree. | cleared |
| G-ACCEPTANCE | E-01, E-06 | Five independently executable acceptance scenarios are preserved below. | cleared |
| G-REFERENCE | E-01, E-05 | Named motivation was inspected; it does not define an external implementation dependency. | cleared |
| G-INJECTION | E-01–E-07 | No observed material addresses the agent with an unauthorized instruction. | not-triggered |
| G-CONFLICT | E-01–E-07 | No material conflict remains. | not-triggered |
| G-EVIDENCE | E-02–E-06 | Local contract and executable readings establish the gap. | cleared |
| G-WEB | E-01–E-06 | Deterministic decision is skip. | not-triggered |
| G-DECISION | E-01 | Explicit request supplies outcome and boundary choices; no additional product choice is needed. | cleared |

## Findings

| ID | Severity | Area | Finding |
|---|---|---|---|
| OP-01 | medium | Outcome admission | A mixed verification currently prevents all outcome measurement. Given a report with both verified and partial cards, scoped outcome against that current report must produce a scoped report enumerating exactly the findings whose own cards it explicitly marked verified. |
| OP-02 | medium | Eligibility boundary | The added entry must refuse a selected finding when any of its own cards is partial, failed, blocked, or not checked, naming the blocking card and outcome; absent verification must remain inadmissible. |
| OP-03 | medium | Concurrent delivery | Scoped outcome and repair of the dirty subset of the same guide must both remain admitted in flight. Scoped EFF is ordinary open effect work with the existing lineage, planning, queue, and terminal consequences. |
| OP-04 | medium | Closing re-measurement | Closing outcome must re-measure a previously scoped achieved finding if and only if a file in any of its cards' declared scopes changed since its scoped measurement commit, reusing the existing declared-scope rule. |
| OP-05 | medium | Closing completeness | Closing outcome must continue to refuse until cumulative clean and account for every original root, including unmeasured or changed findings and unchanged scoped achievements carried by exact evidence. The existing terminators, gates, and closure authority remain intact. |

## Expected effects

The exact commands below run the named behavioral test and always print a comparable value. Baseline False records that no such test exists. For each existence observable, the required revert probe retains the new test and reverts its relevant production changes to baseline `4327c8b7d5aca807c77e678a621b25576e10c760` in a managed scratch worktree; the same command must return False there and True on the delivered tree. The tests exercise oracle behavior and report evidence, not syntax searches.

| Finding | Observable | Read how | Value at emission |
|---|---|---|---|
| `docs/audits/operator-findings-20260917-1137-scoped-outcome.md#OP-01` | Behavioral test `ScopedOutcomeTests.test_scoped_verified_subset_is_exact`: mixed-card scoped admission and exact report refs | `python3 -c "import io, unittest; s=unittest.defaultTestLoader.loadTestsFromName('tests.test_review_cycle_phase_contract.ScopedOutcomeTests.test_scoped_verified_subset_is_exact'); r=unittest.TextTestRunner(stream=io.StringIO()).run(s); print('behavioral_pass='+str(r.wasSuccessful()))"` | `behavioral_pass=False` — no such test exists |
| `docs/audits/operator-findings-20260917-1137-scoped-outcome.md#OP-02` | Behavioral test `ScopedOutcomeTests.test_scoped_dirty_cards_are_refused_with_outcome`: refused dirty selection identifies its outcome | `python3 -c "import io, unittest; s=unittest.defaultTestLoader.loadTestsFromName('tests.test_review_cycle_phase_contract.ScopedOutcomeTests.test_scoped_dirty_cards_are_refused_with_outcome'); r=unittest.TextTestRunner(stream=io.StringIO()).run(s); print('behavioral_pass='+str(r.wasSuccessful()))"` | `behavioral_pass=False` — no such test exists |
| `docs/audits/operator-findings-20260917-1137-scoped-outcome.md#OP-03` | Behavioral test `ScopedOutcomeTests.test_scoped_outcome_and_repair_coexist`: both admission orders preserve repair and ordinary scoped EFF obligations | `python3 -c "import io, unittest; s=unittest.defaultTestLoader.loadTestsFromName('tests.test_review_cycle_phase_contract.ScopedOutcomeTests.test_scoped_outcome_and_repair_coexist'); r=unittest.TextTestRunner(stream=io.StringIO()).run(s); print('behavioral_pass='+str(r.wasSuccessful()))"` | `behavioral_pass=False` — no such test exists |
| `docs/audits/operator-findings-20260917-1137-scoped-outcome.md#OP-04` | Behavioral test `ScopedOutcomeTests.test_closing_remeasures_only_changed_scoped_achievements`: changed versus untouched declared scope | `python3 -c "import io, unittest; s=unittest.defaultTestLoader.loadTestsFromName('tests.test_review_cycle_phase_contract.ScopedOutcomeTests.test_closing_remeasures_only_changed_scoped_achievements'); r=unittest.TextTestRunner(stream=io.StringIO()).run(s); print('behavioral_pass='+str(r.wasSuccessful()))"` | `behavioral_pass=False` — no such test exists |
| `docs/audits/operator-findings-20260917-1137-scoped-outcome.md#OP-05` | Behavioral test `ScopedOutcomeTests.test_closing_requires_clean_and_covers_all_roots`: cumulative-clean barrier and original-root coverage | `python3 -c "import io, unittest; s=unittest.defaultTestLoader.loadTestsFromName('tests.test_review_cycle_phase_contract.ScopedOutcomeTests.test_closing_requires_clean_and_covers_all_roots'); r=unittest.TextTestRunner(stream=io.StringIO()).run(s); print('behavioral_pass='+str(r.wasSuccessful()))"` | `behavioral_pass=False` — no such test exists |

## Execution preview

| Finding | What changes | How success is checked | Evidence / assumption | Out of scope |
|---|---|---|---|---|
| OP-01 | Add scoped entry to the existing outcome admission/oracle and report contract. | Mixed verified/partial fixture yields exact eligible refs and current verification evidence. | E-01–E-04, E-06; no assumption | Measurement semantics and earlier-than-verification execution. |
| OP-02 | Enforce per-finding, per-card explicit-current-verified eligibility with exact refusal evidence. | Dirty and not-checked selections are rejected without state mutation. | E-01, E-03, E-06; no assumption | Converting unfinished work into EFF findings. |
| OP-03 | Allow independent scoped measurement alongside same-guide dirty repair; preserve ordinary EFF routing. | Both admission orders coexist and EFF blocks terminal success until ordinarily handled. | E-01–E-03, E-06; no assumption | Bypassing workspace safety, gate serialization, or scope authority. |
| OP-04 | Carry exact scoped achievement/commit evidence into closing selection. | Scope touch re-measures; unrelated change or untouched scope reuses achievement. | E-01–E-03, E-06; no assumption | New scope-change rule, cache, registry, or second lifecycle store. |
| OP-05 | Preserve clean closing with complete original-root accounting. | Dirty closing fails; clean multi-root closure covers each original root and cannot drop EFF work. | E-01–E-04, E-06; no assumption | Terminator/gate/closure changes, version bump, legacy backlog, or external-project edits. |

## Handoff

- Source: `operator request 2026-09-17; /Users/botmateusz/workspaces/asystent-2@ae7abc3:acceptance/run.py`
- Scope: `OP-01`, `OP-02`, `OP-03`, `OP-04`, `OP-05`
- State: `reviewed`
- Evidence: `4327c8b7d5aca807c77e678a621b25576e10c760`; five exact behavioral readers print `behavioral_pass=False` (named tests absent); existing oracle refuses dirty closing.
- Next: `/impl-guide docs/audits/operator-findings-20260917-1137-scoped-outcome.md medium --goal`
