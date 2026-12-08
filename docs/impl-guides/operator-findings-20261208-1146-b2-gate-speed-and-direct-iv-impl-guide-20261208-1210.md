# Implementation guide — Package B-2: close a repaired card-bound IV inside its repair verification, move synthetic reader self-tests out of the staged gate, shard the five long-pole E2E modules, and drop the stale Node 22 hints (OP-01..OP-04)

**Toolkit version:** 16.12.77
**Source:** `docs/audits/operator-findings-20261208-1146-b2-gate-speed-and-direct-iv.md`
**Generated:** 2026-12-08 12:10 CET
**Severity filter:** low
**Start profile:** default
**Goal doc:** `docs/impl-guides/operator-findings-20261208-1146-b2-gate-speed-and-direct-iv-impl-guide-20261208-1210-goal.md`
**First guide:** `docs/impl-guides/operator-findings-20261208-1146-b2-gate-speed-and-direct-iv-impl-guide-20261208-1210.md`
**Parent cycle:** `docs/impl-guides/review-cycle-delivery-20261208-1210.md`
**Acceptance sweep:** none

## Subject history and triage

- **Lineage.** The source is the operator's Package B-2 of 2026-12-08, promoted directly from final decisions (E-01) with no specification step. Earlier guides carried target IVs through repair verifications (`## Carried target IVs`) and closed them only through a later replan card, which is the gap E-02 measured; no guide carded a direct closure table, a reclassification of the staged reader modules by whether a test reads the bound staged target, a split of these five E2E modules, or the removal of the Node 22 hints. The 16.12.77 batching of the staged readers into one process (`…-0317-gate-routing-wave-speedup.md#OP-01`) is a neighbouring subject: it cut process starts, not the number of tests each staged gate selects. Every finding counts **attempted = 0**, so no convergence gate fires.
- **Paperwork gate.** No prior cycle on these subjects, so the run is zero.
- **Triage.** All four findings clear the `low` floor and each becomes one card. No rejection, `landed` row or recurrence `Source` ref is proposed, and no card needs an operator decision: every boundary is decided in the source (B-01..B-05, `G-DECISION` cleared).

## Planning base and evidence

- **Base.** `3d45ea3c19dc6e3a437b76b51b34b9567c3f7ce9` on `claude/b2-gate-speed-and-direct-iv-20261208`, `version.txt` `16.12.77`. It is the source's read commit `8997fbdc87d27270df50ae1b3b63d0e6884f102c` (release 16.12.77) plus the source report alone (`git diff --name-only 8997fbdc 3d45ea3c` names one file).
- **Environment.** Every reading ran from the repository root with `PYTHONPATH` and `VIRTUAL_ENV` unset and `/Users/botmateusz/.claude/skills-runtime/bin` then `/opt/homebrew/bin` first on `PATH`: `python3` is Python 3.14.10 and `node` is the host default `/opt/homebrew/bin/node` (v26.13.1).
- **Source cells.** Each card copies its finding's `Read how` and `Value at emission` cells byte for byte. SHA-256 of each command followed by one newline: OP-01 `7ebf97a42fe9473695954a7f295eee80dd395441b45b72e5195d906cd7c9f7c1`, OP-02 `3e56be91fb7ed01ae68bc65543cbe82db78c7686cb1ae253fc7d690712796e25`, OP-03 `35c73de5752863856a901033fdac0eb89e058039c0a802e5a3f71968c050758f`, OP-04 `9171d34bbdf1ed00bcc3674fdd88f1ad6572b4bafcb3b8388fd07dd36bd6dd16`.

### What the base reads

1. **The four source readings** each exit 0 at the base and print their value at emission unchanged: `0 unsupported 1`, `True 835 1518`, `20 (4, 8, 2, 4, 2)` and `1 2`.
2. **The cards' own readings** (their Definitions of Done) print at the base: IMPL-1's three new test classes `FAILED (errors=1)` each (absent) and the silent-drop refusal test `OK`; IMPL-2's `StagedBlobReaderGuardTests` `FAILED (errors=1)` (absent) and its kept-tests reading `1518 0`; IMPL-3's kept-tests reading `20 0` and `SplitShardCollectionTests` `OK`; IMPL-4's `tests.test_version_consistency` `OK`.
3. **The staged-target probe, which derives IMPL-2's reclassification.** `/Users/botmateusz/workspaces/claude/claude-skills-b2/.plumbrule/tmp.noindex/evidence/b2-20261208/staged_target_reads.py` (SHA-256 `5a42a7f7eec47d9e89d201cb9c132bc25727fe077631f834eaafd5eb1c647ed5`) runs one reader module under `LIFECYCLE_GATE_SCOPE=staged-artifact` with `LIFECYCLE_GATE_TARGET_ROOT` and `LIFECYCLE_GATE_STAGED_PATHS` bound to a temporary repository, clears every `functools` cache before each test, and records per test whether its run read either bound variable (attributing a `setUpClass` read to its class). It ran twice per module, once over a staged `docs/note.md` and once over a staged guide. Of the 742 `staged-artifact` tests of the eleven modules, **651 read neither variable** in either run and 91 read one; the 93 `corpus-sweep` tests all read one except two. Per module, the tests that read neither: `test_finding_guard` 8, `test_finding_guard_2` 6, `test_falsifiable_card_contract` 113, `test_goal_loop_contract` 14, `test_lightweight_contract` 57, `test_report_content_contract` 97, `test_report_content_contract_2` 83, `test_report_content_contract_3` 46, `test_review_cycle_change_brief_contract` 36, `test_runtime_execution_contract` 191, `test_gate_reader_scope_contract` 0. Every probed test passed or skipped as it does at the base. The only reads outside a test were two import-time environment copies in a `tools` Git helper, which no test's outcome depends on.
4. **Corpus sweeps over each scope.** Every `corpus-sweep` test of the `GATE_COMMANDS` reader modules ran under `LIFECYCLE_GATE_SCOPE=staged-artifact` with the card's Scope bound as the staged subject, and a test not skipped reads a scoped path. IMPL-1 reaches `tests.test_finding_guard`, `tests.test_goal_loop_contract`, `tests.test_lightweight_contract`, `tests.test_report_content_contract_3`, `tests.test_review_cycle_change_brief_contract`, `tests.test_runtime_execution_contract` and `tests.test_gate_reader_scope_contract`; IMPL-2 and IMPL-3 reach `tests.test_lightweight_contract`, `tests.test_report_content_contract_3` and `tests.test_gate_reader_scope_contract`; IMPL-4 reaches those of IMPL-1 plus `tests.test_falsifiable_card_contract`. All passed at the base.
5. **Recorded values.** `impl-verify/SKILL.md` sits on the `delivery` mandatory path (24,945 B under its ceiling) and `handover/SKILL.md` on `memory` (102,421 B); `CLAUDE.md` is on no family's path but carries recorded context figures. `python3 tools/context_budget_rerecord.py check` prints `context budget: check OK; 0 files changed`. `python3 tools/skill_payload_budget.py` exits 0: `impl-verify/SKILL.md` 47,328 B and `impl-guide/SKILL.md` 47,952 B against the 48,000 B target, orchestration code 4,250,818 B against the 4,324,000 B cap (73,182 B).
6. **Context packet.** The planner read the source report in full and, at the base, `_accept_verification`, `VerificationEvidence`, `_normalise_verification_evidence`, `finding_identity_aliases`, `_parse_iv_carry`, `open_findings`, `closed_findings`, the `resume_machine` verification step of `tools/round_close.py`, `assert_staged_blob_reader_is_staged_scoped` and its unit test, `tests/gate_scope.py`, the five E2E modules, `SPLIT_SHARDS`, `NOT_IN_LANE` and `CHAIN_MATRIX`.
7. **Whole-tree baseline.** The 16.12.77 release gate's run of `python3 tools/concurrent_test_run.py` at `8997fbdc87d27270df50ae1b3b63d0e6884f102c` recorded 183 module records in `~/.local/state/plumbrule/gate-timings.jsonl`, every `returncode` 0, 6,861 tests, `jobs` 18; the base adds one file under `docs/`, so that run is the base's. Its module wall clock, first start to last end, was 608.4 s, and its five longest modules were exactly the five of OP-03 (608 s, 425 s, 395 s, 381 s, 350 s), then `test_source_reports_correction_e2e` 309 s and `test_in_artifact_reader_e2e` 308 s. These seconds size the run and are never a threshold.

## Triage notes

Decisions this guide relies on, never restated as new decisions:
- **B-01..B-04** fix each finding's requested outcome and acceptance; B-01's fail-closed preconditions (card-bound only, every bound card freshly `verified` in that exact repair report, not carried at the same time, no silent drop, no holistic direct closure) are copied into IMPL-1 unchanged.
- **B-05**: everything stays on `claude/b2-gate-speed-and-direct-iv-20261208`; no merge to `main`, no `./install.sh`, no `version.txt`, `CHANGELOG.md` or `CLAUDE.md` `- Version:` edit, no push. No card reads or writes `/Users/botmateusz/workspaces/claude/shortcuts_cheatsheet` (`G-435`), measurement repair (`measurement_repair`, `supplement`, `references/measurement-corrections.md`), `tools/claude_models.py` or the Claude table of `references/runtime-execution.md`. `ORCHESTRATION_CODE_CAP_BYTES` (4,324,000 B) and `TARGET_BYTES` (48,000 B) are never raised; `impl-guide/SKILL.md` is not touched and `impl-verify/SKILL.md` stays at or under 48,000 B. OP-02 and OP-03 delete no test.

Choices this guide makes:
1. **One card per finding**, IMPL-n for OP-0n.
2. **One wave, four agents.** The four relations of `impl-guide/SKILL.md` Step 4 were derived pair by pair (`## Execution plan`). The cards' file sets are disjoint once one shared module pair is assigned: `tests/test_finding_guard.py` is an OP-01 test home in the source's `Area` and, with its `_2` shard (which the plan's ownership check assigns with it), two of OP-02's eleven measured modules holding 14 probe-selected tests. Both are IMPL-2's, so IMPL-1 places its guard tests beside its resume tests in `tests/test_round_close_2.py`, whose fixtures already build committed verification chains for the guard and `resume`.
3. **IMPL-2 reclassifies by a measured rule, not by reading test bodies.** A `staged-artifact` test moves to `whole-tree` exactly when the base item 3 probe records no read of `LIFECYCLE_GATE_TARGET_ROOT` or `LIFECYCLE_GATE_STAGED_PATHS` in its run: such a test cannot speak about the staged subject, which is `tests/gate_scope.py`'s definition of `whole-tree`. A test that reads either variable keeps its declaration, so every check that can read the staged target repository stays in the staged gate, and `corpus-sweep` declarations do not move. Competing reading, named: a hand classification by "uses `TemporaryDirectory()`" would also catch fixture tests that bind the target through the environment, which is exactly the class that must stay.
4. **IMPL-2's guard rewrite keeps a falsifiable subject.** `assert_staged_blob_reader_is_staged_scoped` stops guarding fixture repositories (a disposable `TemporaryDirectory()` is the reader's own synthetic input) and guards the one root that is the staged target: the root bound by `LIFECYCLE_GATE_TARGET_ROOT`, other than this repository. Its unit test is rewritten to that subject, never deleted.
5. **IMPL-3 splits by `TestCase`, keeping each moved class's base and attributes.** Each family keeps its original module and gains `_2`, `_3` siblings that reach the original module's fixtures by attribute, never by importing a `TestCase` by name, and are registered in `SPLIT_SHARDS`. Where one class holds more tests than a shard may (`LegacyAgyChainTests` holds three), its helper methods move to a test-free fixture class and its tests are divided between classes on that fixture; method names are kept.
6. **Recorded values belong to the final integration.** IMPL-1 grows `impl-verify/SKILL.md` (delivery) and IMPL-4 shrinks `handover/SKILL.md` (memory) and edits `CLAUDE.md`, so recorded context figures move. Neither value is a card's: the integration owner re-records them once (`## Open at planning`).
7. **Tiers.** IMPL-1 is `high`: it changes a cross-module lifecycle contract (the phase oracle, the lossless guard and resume) that every later round depends on, and its refusals must stay fail-closed. IMPL-2 and IMPL-3 are `standard` (mechanical, measured moves inside test code); IMPL-4 is `economy` (two documentation edits).
8. **No consumer and no `docs/` history is touched.** No card or test reads the consumer repository, and no committed artifact under `docs/` changes.

## Open at planning

- **The context re-record, at the final integration.** IMPL-1 changes `impl-verify/SKILL.md` (delivery mandatory path) and IMPL-4 changes `handover/SKILL.md` (memory) and `CLAUDE.md`, so recorded figures move. No writer runs the re-record; a `tests.test_skill_behaviour`, `tests.test_context_budget_rerecord` or `tests.test_version_consistency` failure naming only recorded context figures is expected in those agents' own runs. At the final integration the integration writer commits the inputs, runs `python3 tools/context_budget_rerecord.py apply --advance-provenance`, commits its outputs, repeats the command, and runs `python3 tools/context_budget_rerecord.py check` before the full gate (`start-impl/SKILL.md` `### Step 4`). A family whose maximum changes hands needs `--allow-handover`.
- **The orchestration-code cap, at the final integration.** Only IMPL-1 adds bytes to `tools/*.py` and `references/*.py` (73,182 B of headroom). The integration owner runs `python3 tools/skill_payload_budget.py` once at the integration commit; a breach is repaired by trimming the round's own code, never by raising `ORCHESTRATION_CODE_CAP_BYTES` (B-05).
- **The wall clock is an observation, not a criterion.** The integration owner reports the run of record's module wall clock and its five longest modules beside the base's 608.4 s, read from `~/.local/state/plumbrule/gate-timings.jsonl`; no Definition of Done compares seconds.
- **Coverage floors.** A floor read below its threshold at the final integration is a gate failure for the round's repair; no floor is lowered.
- **`shellcheck` is installed** (`/opt/homebrew/bin/shellcheck` 0.12.0, E-10), so "the published quality block" is `CLAUDE.md`'s whole block, `shellcheck` line included.
- **Blocker mode** (`G-426`). Before the wave, the final close or the verifier, check whether a hotfix is in flight; while one is, start none of them.
- **No release step.** `version.txt`, `CHANGELOG.md`, the `CLAUDE.md` `- Version:` line, merge to `main`, `./install.sh` and push stay with the operator (B-05).

**Outside this guide's scope, named so their absence is not read as completion:** every other open ref of the open set at emission (none in this source's lineage), measurement repair (P2), and Claude Code routing.

## Requirement trace

| Source | Production caller and owner | Observable | Integration owner |
|---|---|---|---|
| `docs/audits/operator-findings-20261208-1146-b2-gate-speed-and-direct-iv.md#OP-01` | IMPL-1 changes `VerificationEvidence` and `_accept_verification` in `references/review-cycle-phase-contract.py`, which `tools/round_close.py`'s `resume_machine` verification step feeds from each committed verification report; the same step and `references/finding_guard.py` read the report's new `## Resolved prior IVs` table; `impl-verify/SKILL.md` tells the verifier when to write it | `OP-01`'s reading; IMPL-1's phase, guard and resume test classes | Orchestrator integration owner |
| `docs/audits/operator-findings-20261208-1146-b2-gate-speed-and-direct-iv.md#OP-02` | IMPL-2 changes the `gate_scope` declarations of the reader modules `tools/lifecycle_gate_dispatch.py`'s `GATE_COMMANDS` launches with `LIFECYCLE_GATE_SCOPE=staged-artifact`, and `assert_staged_blob_reader_is_staged_scoped`, which `indexed_report_inventory` calls on every tracked-report read | `OP-02`'s reading; IMPL-2's guard and kept-tests readings | Orchestrator integration owner |
| `docs/audits/operator-findings-20261208-1146-b2-gate-speed-and-direct-iv.md#OP-03` | IMPL-3 moves `TestCase` classes into shard modules that `tools/concurrent_test_run.py` discovers by its `test*.py` pattern, one process each | `OP-03`'s reading; IMPL-3's kept-tests and shard-collection readings | Orchestrator integration owner, whose whole-tree run is the shard measurement |
| `docs/audits/operator-findings-20261208-1146-b2-gate-speed-and-direct-iv.md#OP-04` | IMPL-4 edits `CLAUDE.md` and `handover/SKILL.md`, which planners and the `handover` skill copy into guides and handover prompts | `OP-04`'s reading; `tests.test_version_consistency` | Orchestrator integration owner, at the final integration for the context re-record |

## Cards

### IMPL-1: close a repaired card-bound IV inside its repair verification — `VerificationEvidence.resolved_target_ivs` and a `## Resolved prior IVs` table admit, only when every bound card is freshly `verified` in that repair report, a prior card-bound IV the oracle, the guard and resume then read as closed, still refusing a silent drop, a holistic IV, an unverified bound card and a ref carried at once

**Source:** `docs/audits/operator-findings-20261208-1146-b2-gate-speed-and-direct-iv.md#OP-01`
**Severity/Priority:** high
**Workstream:** A — direct IV closure
**Wave:** 1
**Reasoning tier:** high
**Critical business path:** none — this repository's record declares no running application (`docs/plumbrule/critical-paths.md`)
**Test baseline:** 6,861 tests across 183 modules, 0 failed, `python3 tools/concurrent_test_run.py`, measured at `8997fbdc87d27270df50ae1b3b63d0e6884f102c` on this host by the 16.12.77 release gate; the round's own integrated whole-tree run, at its result commit, is its measurement. Seconds read from `~/.local/state/plumbrule/gate-timings.jsonl` at `jobs` 18, retained only to size the run. modules: tests.test_review_cycle_phase_contract 4.2 s, tests.test_round_close_2 171.6 s, tests.test_round_close 93.2 s, tests.test_report_preflight 38.8 s, tests.test_global_gate_resumption 40.7 s

#### Context

`_accept_verification` refuses any repair verification that omits a target IV open on entry (`a repair verification must carry every target IV open on entry`), and `VerificationEvidence` has no field that could say an omitted IV was resolved (base item 1). `references/finding_guard.py` closes an IV only through a later guide's card whose `**Source:**` cites it, or a decision row. So when a repair round freshly verifies the very card an IV names, the cycle must still spend one more `/start-impl` → verify round on a record-only replan just to close that IV (E-02: Cheatboard R6 and R10, `plumbrule-debloat` R3). `tools/round_close.py`'s `resume_machine` builds `VerificationEvidence` from each committed verification report and hands every omitted entry IV to `_decision_closures`, which refuses an omission no committed decision closed.

#### Reading at guide time

`docs/audits/operator-findings-20261208-1146-b2-gate-speed-and-direct-iv.md#OP-01` — Read how: `python3 -c "import dataclasses,sys;sys.path.insert(0,\".\");from tests import test_review_cycle_phase_contract as T;C=T.CONTRACT;m=T.machine();i1=\"docs/impl-guides/r1-impl-report-20260101-0100.md\";v1=\"docs/impl-guides/r1-verify-report-20260101-0110.md\";i2=\"docs/impl-guides/r2-impl-report-20260101-0200.md\";v2=\"docs/impl-guides/r2-verify-report-20260101-0210.md\";c1=sorted(T.CARDS)[0];iv=f\"{v1}#IV-01\";T.admit_and_accept_implementation(m,T.implementation(i1,1,T.CARDS));m.accept_verification(T.verification(report=v1,implementation_report=i1,implementation_order=1,previous=None,outcomes={c:(\"partial\" if c==c1 else \"verified\") for c in T.CARDS},target_ivs={iv:frozenset({c1})}));oset=frozenset({T.SOURCE_OP_01,iv});m.record_iteration(C.IterationSnapshot.derive(iteration=1,previous_open=frozenset({T.SOURCE_OP_01}),current_open=oset,target_subset=oset),entering_ref_accounting=(C.EnteringRefAccounting(ref=iv,subject=\"card-bound IV\",prior_cycle_count=0,current_cycle_cost=1),));T.admit_and_accept_implementation(m,T.implementation(i2,2,frozenset({c1}),feedback=v1));has_f=sum(f.name==\"resolved_target_ivs\" for f in dataclasses.fields(C.VerificationEvidence));m.accept_verification(C.VerificationEvidence(report=v2,guide=T.GUIDE,implementation_report=i2,implementation_order=2,previous_verification_report=v1,outcomes={c:(\"verified\" if c==c1 else \"not checked\") for c in T.CARDS},target_open_ivs={},resolved_target_ivs=frozenset({iv}),global_checks=T.CHECKS)) if has_f else None;print(has_f,m.phase.value if has_f else \"unsupported\",len(m.open_target_ivs))"` — from the toolkit root

Value at emission: `0 unsupported 1` at `8997fbdc`; target: `1 verify clean 0`

The two lines above are the source cell and its value, verbatim, behind the ref and a `Read how:` label. It drives `DeliveryPhaseMachine` of `references/review-cycle-phase-contract.py`, through the helpers of `tests/test_review_cycle_phase_contract.py`, across a dirty round 1 that emits a card-bound `IV-01`, then a repair round 2 whose verification freshly verifies that card and names the IV in `resolved_target_ivs`. Re-run at the planning base it prints the value at emission.

#### What to do

1. In `references/review-cycle-phase-contract.py`, add `resolved_target_ivs: frozenset[str] = frozenset()` to `VerificationEvidence` (normalised as exact `IV-` refs in `__post_init__`) and copy it in `_normalise_verification_evidence`. In `_accept_verification`, admit a ref of `resolved_target_ivs` only when all of these hold, else raise `EvidenceViolation` naming the ref and the failed condition: it is open on entry (`self.open_target_ivs`); its entry binding is card-bound (a non-empty card set — a holistic IV is never directly resolved); every bound card's outcome in this report is `verified` and lies in the measured scope (the attempted cards plus declared re-measured cards); and it is not also a key of `target_open_ivs`. The silent-drop refusal becomes `entry_target_ivs - target_open_ivs.keys() - resolved_target_ivs`, keeping its message, and the exact-binding check applies to the carried refs only. A resolved ref leaves `open_target_ivs`, so the phase reaches `verify clean` when nothing else is open. A decision-closed ref keeps its current handling.
2. In `references/finding_guard.py`, parse an optional `## Resolved prior IVs` section of a verification report (`| Finding | Cards | Evidence |`: one exact `IV-` ref, its exact `IMPL-` card refs, a non-empty evidence cell) into the `Artifact`, and validate each row in the lossless check under the same preconditions as step 1, read from Markdown: the ref is a finding of the report's exact `Previous verification-chain head` or carried by it; its cards equal that finding's bound cards and are non-empty; each card's row in this report's card results is `verified`; the ref is not in this report's `## Carried target IVs`. A refused row is an error naming the report and the ref. A valid row closes the ref for `open` and lists it in `closed` with the report that resolved it; an invalid row closes nothing.
3. In `tools/round_close.py`, read the same table into `VerificationEvidence.resolved_target_ivs` where `resume_machine` builds it, and exclude those refs from the set handed to `_decision_closures`, so `resume` replays the repair round to `verify clean` with no target-IV replan.
4. In `impl-verify/SKILL.md`, beside the `## Carried target IVs` instruction, document `## Resolved prior IVs` in at most three short sentences plus its one-row template: list a prior card-bound IV there instead of carrying it only when every card it names is freshly `verified` in this report; never a holistic IV; never in both tables. The file stays at or under 48,000 B; tighten neighbouring prose if needed and change no other rule.
5. Tests, every new one declared `@gate_scope(WHOLE_TREE_SCOPE)` (their subjects are synthetic): `ResolvedPriorIVTests` in `tests/test_review_cycle_phase_contract.py` (the source reading's chain reaches `verify clean` with no open target IV; a silent drop, a holistic IV, an IV whose bound card is `partial` or `not checked` in the repair report, a ref not open on entry, and a ref both carried and resolved each raise `EvidenceViolation`); `ResolvedPriorIVGuardTests` in `tests/test_round_close_2.py` (a valid table closes the IV in `open_findings` and lists it in `closed_findings`; each invalid row is an error and closes nothing); `ResolvedPriorIVResumeTests` in `tests/test_round_close_2.py` (a committed repair verification with a valid table resumes to `verify clean` with the IV closed and no replan owed; one that omits the IV without the table still refuses).

Reuse: `grep -n "must carry every target IV open on entry\|def _normalise_verification_evidence\|holistic_ivs" references/review-cycle-phase-contract.py` → the refusal, the normaliser and the holistic set this card extends; `grep -n "def _parse_iv_carry\|def open_findings\|def closed_findings\|def finding_target_cards\|def finding_is_holistic" references/finding_guard.py` → the carry parser to mirror and the two derivations to extend; `grep -n "_decision_closures(\|contract.VerificationEvidence(" tools/round_close.py` → the one construction site.

A check your sandbox refuses is a pending check through `tools/writer_checks.py`, never a card failure.

#### Scope
- Files: `references/review-cycle-phase-contract.py`, `references/finding_guard.py`, `tools/round_close.py`, `tools/report_preflight.py`, `impl-verify/SKILL.md`, `tests/test_review_cycle_phase_contract.py`, `tests/test_round_close_2.py`, `tests/test_report_preflight.py`
- New files: none
- Dependencies: none
- `OP-01`'s `Area` also names modules `tests.test_finding_guard` and `tests.test_report_content_contract`; both are IMPL-2's (it reclassifies tests in them), so this card's guard tests go to `tests/test_round_close_2.py` and it adds no test to a staged reader module. `tools/report_preflight.py` and its test module join only if the verification draft preflight must accept the new section; leave them unchanged otherwise.
- Whole-tree readers this change reaches, run by name: tests.test_global_gate_resumption (it pins the silent-drop message), tests.test_report_preflight, tests.test_round_close, and the corpus sweeps of base item 4.

#### Definition of Done
- [ ] **At target.** reading: `python3 -c "import dataclasses,sys;sys.path.insert(0,\".\");from tests import test_review_cycle_phase_contract as T;C=T.CONTRACT;m=T.machine();i1=\"docs/impl-guides/r1-impl-report-20260101-0100.md\";v1=\"docs/impl-guides/r1-verify-report-20260101-0110.md\";i2=\"docs/impl-guides/r2-impl-report-20260101-0200.md\";v2=\"docs/impl-guides/r2-verify-report-20260101-0210.md\";c1=sorted(T.CARDS)[0];iv=f\"{v1}#IV-01\";T.admit_and_accept_implementation(m,T.implementation(i1,1,T.CARDS));m.accept_verification(T.verification(report=v1,implementation_report=i1,implementation_order=1,previous=None,outcomes={c:(\"partial\" if c==c1 else \"verified\") for c in T.CARDS},target_ivs={iv:frozenset({c1})}));oset=frozenset({T.SOURCE_OP_01,iv});m.record_iteration(C.IterationSnapshot.derive(iteration=1,previous_open=frozenset({T.SOURCE_OP_01}),current_open=oset,target_subset=oset),entering_ref_accounting=(C.EnteringRefAccounting(ref=iv,subject=\"card-bound IV\",prior_cycle_count=0,current_cycle_cost=1),));T.admit_and_accept_implementation(m,T.implementation(i2,2,frozenset({c1}),feedback=v1));has_f=sum(f.name==\"resolved_target_ivs\" for f in dataclasses.fields(C.VerificationEvidence));m.accept_verification(C.VerificationEvidence(report=v2,guide=T.GUIDE,implementation_report=i2,implementation_order=2,previous_verification_report=v1,outcomes={c:(\"verified\" if c==c1 else \"not checked\") for c in T.CARDS},target_open_ivs={},resolved_target_ivs=frozenset({iv}),global_checks=T.CHECKS)) if has_f else None;print(has_f,m.phase.value if has_f else \"unsupported\",len(m.open_target_ivs))"` prints `1 verify clean 0` at the round's result commit; the planning base prints `0 unsupported 1`.
- [ ] **Phase oracle tests.** reading: `python3 -m unittest tests.test_review_cycle_phase_contract.ResolvedPriorIVTests 2>&1 | tail -1` prints `OK` at the round's result commit, the class asserting what What to do step 5 states; the planning base prints `FAILED (errors=1)` (the class is absent).
- [ ] **Silent drop still refused.** reading: `python3 -m unittest tests.test_review_cycle_phase_contract.EvidenceAndTransitionTests.test_repair_verification_must_carry_every_target_iv_open_on_entry 2>&1 | tail -1` prints `OK` at the round's result commit, as at the planning base, with the test unchanged.
- [ ] **Guard tests.** reading: `python3 -m unittest tests.test_round_close_2.ResolvedPriorIVGuardTests 2>&1 | tail -1` prints `OK` at the round's result commit; the planning base prints `FAILED (errors=1)`.
- [ ] **Resume tests.** reading: `python3 -m unittest tests.test_round_close_2.ResolvedPriorIVResumeTests 2>&1 | tail -1` prints `OK` at the round's result commit; the planning base prints `FAILED (errors=1)`.
- [ ] **Skill documented within budget.** reading: `python3 -c "import pathlib as P;b=P.Path('impl-verify/SKILL.md').read_bytes();print(b.count(b'## Resolved prior IVs')>=1,len(b)<=48000)"` prints `True True` at the round's result commit; the planning base prints `False True`.
- [ ] **No staged reader grows.** judgment: this card adds no test to any of the eleven modules IMPL-2's reading measures, so IMPL-2's counts move only by IMPL-2.
- [ ] **Corpus sweeps over the scope.** judgment: the corpus-sweep tests the base item 4 scan found reading this card's scope — modules tests.test_finding_guard, tests.test_goal_loop_contract, tests.test_lightweight_contract, tests.test_report_content_contract_3, tests.test_review_cycle_change_brief_contract, tests.test_runtime_execution_contract and tests.test_gate_reader_scope_contract — pass in the round's integrated whole-tree run.
- [ ] **Surviving modules green.** judgment: tests.test_review_cycle_phase_contract, tests.test_round_close_2, tests.test_round_close, tests.test_global_gate_resumption and tests.test_report_preflight pass in the round's integrated whole-tree run, at its result commit; each is also the writer's targeted run, one module per process.
- [ ] **Existing tests.** judgment: every existing test passes; the round's integrated whole-tree run, at its result commit, is the reading of record.
- [ ] **Lint and types.** judgment: `python3 -m ruff format --check`, `python3 -m ruff check` and `python3 -m mypy` exit 0.
- [ ] **Local gate block.** judgment: `CLAUDE.md`'s published quality block passes at the round's result commit, run once by the integration owner.

#### Edge cases
- A repair verification that both carries and resolves one IV raises `EvidenceViolation` in the oracle and is an error in the guard; neither reads it closed.
- A holistic IV (`Card` `holistic`) listed under `## Resolved prior IVs` is refused; it still closes only through its own replan card.
- An IV whose bound card is `verified` cumulatively but `not checked` in this repair report is refused: the closure needs a fresh `verified` row in this exact report.
- An IV not open on the predecessor (a typo, an IV of another guide, an already-closed one) is refused by name.
- A verification report with no `## Resolved prior IVs` section behaves exactly as at the base, so every committed report reads unchanged.

#### Test scenarios
- **Unit:** dropping the `resolved_target_ivs` subtraction from the silent-drop check makes the positive `ResolvedPriorIVTests` case raise; removing the freshness condition makes the `not checked` case pass and the test fail.
- **Integration:** a committed two-round chain in a temporary repository whose repair verification carries a valid table reads `IV-01` closed in `finding_guard.py open` and resumes to `verify clean` through `round_close.py resume`; the same chain without the table refuses at resume.

#### Dependencies
- Blocked by: none
- Blocks: nothing

### IMPL-2: move synthetic reader self-tests out of the staged gate — every `staged-artifact` test of the reader modules whose run reads neither bound staged-target variable is declared `whole-tree`, and `assert_staged_blob_reader_is_staged_scoped` guards the bound staged target instead of disposable fixtures, with no test deleted

**Source:** `docs/audits/operator-findings-20261208-1146-b2-gate-speed-and-direct-iv.md#OP-02`
**Severity/Priority:** high
**Workstream:** B — staged gate scope
**Wave:** 1
**Reasoning tier:** standard
**Gate reader:** `tests/test_finding_guard.py`, `tests/test_finding_guard_2.py`, `tests/test_falsifiable_card_contract.py`, `tests/test_goal_loop_contract.py`, `tests/test_lightweight_contract.py`, `tests/test_report_content_contract.py`, `tests/test_report_content_contract_2.py`, `tests/test_report_content_contract_3.py`, `tests/test_review_cycle_change_brief_contract.py`, `tests/test_runtime_execution_contract.py`
**Critical business path:** none — this repository's record declares no running application (`docs/plumbrule/critical-paths.md`)
**Test baseline:** 6,861 tests across 183 modules, 0 failed, `python3 tools/concurrent_test_run.py`, measured at `8997fbdc87d27270df50ae1b3b63d0e6884f102c` on this host by the 16.12.77 release gate; the round's own integrated whole-tree run, at its result commit, is its measurement. Seconds read from `~/.local/state/plumbrule/gate-timings.jsonl` at `jobs` 18, retained only to size the run. modules: tests.test_finding_guard 34.7 s, tests.test_finding_guard_2 32.1 s, tests.test_falsifiable_card_contract 5.0 s, tests.test_goal_loop_contract 1.0 s, tests.test_lightweight_contract 13.2 s, tests.test_report_content_contract 25.6 s, tests.test_report_content_contract_2 17.8 s, tests.test_report_content_contract_3 48.4 s, tests.test_review_cycle_change_brief_contract 0.7 s, tests.test_runtime_execution_contract 7.5 s, tests.test_gate_scope 0.5 s, tests.test_lifecycle_gate_dispatch 83.7 s

#### Context

`tests/gate_scope.py` defines `whole-tree` as a test whose subject is the reader itself — "synthetic fixtures, mutation controls, parser unit tests. Nothing it asserts changes because a file was staged" — yet 835 of the eleven reader modules' 1,518 tests are selected by the staged gate on every staged commit (E-05), and the 47 E2E modules make over a thousand such commits (E-04). Base item 3 measured which of them can speak about the staged subject at all: 651 `staged-artifact` tests never read `LIFECYCLE_GATE_TARGET_ROOT` or `LIFECYCLE_GATE_STAGED_PATHS`, the only channel through which the dispatcher hands a reader its staged target. What kept many of them in the staged class is `assert_staged_blob_reader_is_staged_scoped` (E-06), which raises for a whole-tree test that reads a blob staged into its own temporary fixture repository.

#### Reading at guide time

`docs/audits/operator-findings-20261208-1146-b2-gate-speed-and-direct-iv.md#OP-02` — Read how: `python3 -c "import os,pathlib as P,subprocess as S,sys,tempfile as T,unittest;sys.path.insert(0,\".\");from tools import lifecycle_gate_dispatch as D;mods=[\"tests.test_finding_guard\",\"tests.test_finding_guard_2\",\"tests.test_falsifiable_card_contract\",\"tests.test_goal_loop_contract\",\"tests.test_lightweight_contract\",\"tests.test_report_content_contract\",\"tests.test_report_content_contract_2\",\"tests.test_report_content_contract_3\",\"tests.test_review_cycle_change_brief_contract\",\"tests.test_runtime_execution_contract\",\"tests.test_gate_reader_scope_contract\"];orig=S.Popen;exec(\"def spy(args,*a,**kw):\\n kw.setdefault(\x27stdout\x27,S.DEVNULL);kw.setdefault(\x27stderr\x27,S.DEVNULL)\\n return orig(args,*a,**kw)\");td=T.TemporaryDirectory();r=P.Path(td.name);S.run([\"git\",\"init\",\"-q\"],cwd=r,check=True);S.run([\"git\",\"config\",\"user.email\",\"t@e\"],cwd=r,check=True);S.run([\"git\",\"config\",\"user.name\",\"t\"],cwd=r,check=True);(r/\"README.md\").write_text(\"hi\\n\");S.run([\"git\",\"add\",\"README.md\"],cwd=r,check=True);S.run([\"git\",\"commit\",\"-q\",\"-m\",\"init\"],cwd=r,check=True);(r/\"docs\").mkdir();(r/\"docs/note.md\").write_text(\"# Note\\n\");S.run([\"git\",\"add\",\"docs/note.md\"],cwd=r,check=True);S.Popen=spy;plan,res=D.dispatch_staged(r);S.Popen=orig;td.cleanup();os.environ.pop(\"LIFECYCLE_GATE_SCOPE\",None);L=unittest.TestLoader();whole=staged=0;exec(\"def walk(s):\\n for x in s:\\n  if isinstance(x,unittest.TestSuite): yield from walk(x)\\n  else: yield x\");exec(\"for m in mods:\\n for t in walk(L.loadTestsFromName(m)):\\n  whole+=1\\n  fn=getattr(t,t._testMethodName)\\n  sc=getattr(fn,\x27lifecycle_gate_scopes\x27,None) or getattr(type(t),\x27lifecycle_gate_scopes\x27,None)\\n  if sc is None or any(v!=\x27whole-tree\x27 for v in sc): staged+=1\");print(all(x.returncode==0 for x in res) and len(res)==8,staged,whole)"` — from the toolkit root

Value at emission: `True 835 1518` at `8997fbdc`; target: `True`, staged-selected count at most `200`, and whole-tree total at least `1518`

The two lines above are the source cell and its value, verbatim, behind the ref and a `Read how:` label. It dispatches a staged note through all eight gates of `tools/lifecycle_gate_dispatch.py`, then counts, over the eleven reader modules, the tests the staged gate selects (undeclared or declared other than `whole-tree`) and all their tests. Re-run at the planning base it prints the value at emission.

#### What to do

1. In `tests/test_report_content_contract.py`, rewrite `assert_staged_blob_reader_is_staged_scoped` so its subject is the bound staged target: it returns at once unless `root` resolves to the directory `LIFECYCLE_GATE_TARGET_ROOT` names and that directory is not this repository's `ROOT`; for that root it keeps today's refusal of a declared test the staged gate does not run. A fixture repository a test built itself is never its subject. Rewrite `test_a_staged_blob_reader_declared_whole_tree_reddens_by_name` to the new subject, with the bound target set through `patch.dict(os.environ, …)` on a fixture directory: a whole-tree reader of the bound target raises by name, a staged reader of it does not, the same reader over an unbound fixture does not, and `ROOT` stays exempt. Put the class it lives in, or a new `StagedBlobReaderGuardTests`, at `tests.test_report_content_contract.StagedBlobReaderGuardTests` so the reading below names it; move the test, do not copy it.
2. Re-derive the reclassification set with base item 3's probe, `/Users/botmateusz/workspaces/claude/claude-skills-b2/.plumbrule/tmp.noindex/evidence/b2-20261208/staged_target_reads.py`, over each module this card owns, run from the repository root with the staged gate's three variables bound to a temporary repository (once with a staged `docs/note.md`, once with a staged guide), exactly as base item 3 states. For every `staged-artifact` test the probe records reading neither variable in both runs, replace its declaration with `@gate_scope(WHOLE_TREE_SCOPE)` — on the method, or on the class when every test the class declares moves. Change no test body, no `corpus-sweep` declaration, and no declaration of a test the probe saw read either variable. 
3. Run each module whole (no selector) and under `LIFECYCLE_GATE_SCOPE=staged-artifact` and `LIFECYCLE_GATE_SCOPE=whole-tree`, and fix any census in these modules or in `tests/test_gate_scope.py` that pinned a moved test's class. Never delete a test or weaken an assertion; a census that must change states the new figure it asserts.

Reuse: `grep -n "def assert_staged_blob_reader_is_staged_scoped\|def test_a_staged_blob_reader_declared_whole_tree_reddens_by_name" tests/test_report_content_contract.py` → the guard and its unit test; `grep -n "def gate_scope\|def gate_scopes_running\|STAGED_SUBJECT_ENVIRONMENT" tests/gate_scope.py` → the declaration and selection seams this card relies on unchanged.

A check your sandbox refuses is a pending check through `tools/writer_checks.py`, never a card failure.

#### Scope
- Files: `tests/test_report_content_contract.py`, `tests/test_report_content_contract_2.py`, `tests/test_report_content_contract_3.py`, `tests/test_lightweight_contract.py`, `tests/test_runtime_execution_contract.py`, `tests/test_falsifiable_card_contract.py`, `tests/test_goal_loop_contract.py`, `tests/test_review_cycle_change_brief_contract.py`, `tests/test_gate_scope.py`, `tests/test_finding_guard.py`, `tests/test_finding_guard_2.py`
- New files: none
- Dependencies: none
- `OP-02`'s `Area` names nine of these paths; `tests/test_finding_guard.py` and its `_2` shard join because the source reading measures them and they hold 8 and 6 probe-selected tests. Module `tests.test_gate_reader_scope_contract` holds no probe-selected test, so it does not change here. `tests/gate_scope.py` stays byte-unchanged.
- Whole-tree readers this change reaches, run by name: tests.test_lifecycle_gate_dispatch, tests.test_foreign_repo_gate, tests.test_gate_scope, tests.test_gate_reader_scope_contract, and the corpus sweeps of base item 4.

#### Definition of Done
- [ ] **At target.** reading: `python3 -c "import os,pathlib as P,subprocess as S,sys,tempfile as T,unittest;sys.path.insert(0,\".\");from tools import lifecycle_gate_dispatch as D;mods=[\"tests.test_finding_guard\",\"tests.test_finding_guard_2\",\"tests.test_falsifiable_card_contract\",\"tests.test_goal_loop_contract\",\"tests.test_lightweight_contract\",\"tests.test_report_content_contract\",\"tests.test_report_content_contract_2\",\"tests.test_report_content_contract_3\",\"tests.test_review_cycle_change_brief_contract\",\"tests.test_runtime_execution_contract\",\"tests.test_gate_reader_scope_contract\"];orig=S.Popen;exec(\"def spy(args,*a,**kw):\\n kw.setdefault(\x27stdout\x27,S.DEVNULL);kw.setdefault(\x27stderr\x27,S.DEVNULL)\\n return orig(args,*a,**kw)\");td=T.TemporaryDirectory();r=P.Path(td.name);S.run([\"git\",\"init\",\"-q\"],cwd=r,check=True);S.run([\"git\",\"config\",\"user.email\",\"t@e\"],cwd=r,check=True);S.run([\"git\",\"config\",\"user.name\",\"t\"],cwd=r,check=True);(r/\"README.md\").write_text(\"hi\\n\");S.run([\"git\",\"add\",\"README.md\"],cwd=r,check=True);S.run([\"git\",\"commit\",\"-q\",\"-m\",\"init\"],cwd=r,check=True);(r/\"docs\").mkdir();(r/\"docs/note.md\").write_text(\"# Note\\n\");S.run([\"git\",\"add\",\"docs/note.md\"],cwd=r,check=True);S.Popen=spy;plan,res=D.dispatch_staged(r);S.Popen=orig;td.cleanup();os.environ.pop(\"LIFECYCLE_GATE_SCOPE\",None);L=unittest.TestLoader();whole=staged=0;exec(\"def walk(s):\\n for x in s:\\n  if isinstance(x,unittest.TestSuite): yield from walk(x)\\n  else: yield x\");exec(\"for m in mods:\\n for t in walk(L.loadTestsFromName(m)):\\n  whole+=1\\n  fn=getattr(t,t._testMethodName)\\n  sc=getattr(fn,\x27lifecycle_gate_scopes\x27,None) or getattr(type(t),\x27lifecycle_gate_scopes\x27,None)\\n  if sc is None or any(v!=\x27whole-tree\x27 for v in sc): staged+=1\");print(all(x.returncode==0 for x in res) and len(res)==8,staged,whole)"` prints `True`, a staged-selected count of at most `200` and a whole-tree total of at least `1518` at the round's result commit (184 or fewer expected from base item 3); the planning base prints `True 835 1518`.
- [ ] **No test deleted from the eleven modules.** reading: `python3 -c "import ast,pathlib as P,subprocess as S;B='3d45ea3c19dc6e3a437b76b51b34b9567c3f7ce9';fs=['tests/test_'+m+'.py' for m in ('finding_guard','finding_guard_2','falsifiable_card_contract','goal_loop_contract','lightweight_contract','report_content_contract','report_content_contract_2','report_content_contract_3','review_cycle_change_brief_contract','runtime_execution_contract','gate_reader_scope_contract')];g=lambda f,s:{(f,c.name,n.name) for c in ast.parse(s).body if isinstance(c,ast.ClassDef) for n in c.body if isinstance(n,(ast.FunctionDef,ast.AsyncFunctionDef)) and n.name.startswith('test')};b=set().union(*(g(f,S.run(['git','show',B+':'+f],capture_output=True,text=True,check=True).stdout) for f in fs));h=set().union(*(g(f,P.Path(f).read_text(encoding='utf-8')) for f in fs));print(len(b),len(b-h))"` prints `1518 0` at the round's result commit (every test method the base defines in those modules still exists, by module, class and name), as at the planning base.
- [ ] **Guard rewritten to the bound target.** reading: `python3 -m unittest tests.test_report_content_contract.StagedBlobReaderGuardTests 2>&1 | tail -1` prints `OK` at the round's result commit; the planning base prints `FAILED (errors=1)`.
- [ ] **Only probe-silent tests moved.** judgment: every declaration this card changed belongs to a test base item 3's probe, re-run by the writer, records as reading neither variable in both runs; the writer's report lists the per-module moved counts beside base item 3's.
- [ ] **Corpus sweeps over the scope.** judgment: the corpus-sweep tests the base item 4 scan found reading this card's scope — modules tests.test_lightweight_contract, tests.test_report_content_contract_3 and tests.test_gate_reader_scope_contract — pass in the round's integrated whole-tree run.
- [ ] **Surviving modules green.** judgment: every module in this card's Scope, plus tests.test_lifecycle_gate_dispatch, tests.test_foreign_repo_gate and tests.test_gate_reader_scope_contract, passes in the round's integrated whole-tree run, at its result commit, and each scoped reader module also passes under `LIFECYCLE_GATE_SCOPE=staged-artifact` and `whole-tree` in the writer's targeted run.
- [ ] **Existing tests.** judgment: every existing test passes; the round's integrated whole-tree run, at its result commit, is the reading of record.
- [ ] **Lint and types.** judgment: `python3 -m ruff format --check`, `python3 -m ruff check` and `python3 -m mypy` exit 0.
- [ ] **Local gate block.** judgment: `CLAUDE.md`'s published quality block passes at the round's result commit, run once by the integration owner.

#### Edge cases
- A test that binds `LIFECYCLE_GATE_TARGET_ROOT` itself through `patch.dict` and reads it is recorded by the probe as a reader and keeps its declaration.
- A whole-tree test that stages a blob into its own `TemporaryDirectory()` fixture and reads it through `indexed_report_inventory` passes, because the fixture is not the bound target.
- Under `LIFECYCLE_GATE_SCOPE=staged-artifact`, a declared whole-tree test reading the bound target's staged blob raises `belongs to the staged-artifact gate` by name.
- The staged gate over a staged note still exits 0 in all eight gates.

#### Test scenarios
- **Unit:** returning early for every root makes the bound-target case of `StagedBlobReaderGuardTests` fail; keeping today's fixture subject makes the unbound-fixture case raise and fail.
- **Integration:** `dispatch_staged` over a staged note in a temporary repository exits 0 in eight gates while selecting at most 200 tests of the eleven reader modules.

#### Dependencies
- Blocked by: none
- Blocks: nothing

### IMPL-3: shard the five long-pole E2E modules by `TestCase` — each family keeps its original module and gains sibling shards holding at most `(2, 3, 1, 2, 1)` tests, reached by attribute and registered in every census that enumerates them, with no test deleted

**Source:** `docs/audits/operator-findings-20261208-1146-b2-gate-speed-and-direct-iv.md#OP-03`
**Severity/Priority:** high
**Workstream:** C — E2E sharding
**Wave:** 1
**Reasoning tier:** standard
**Critical business path:** none — this repository's record declares no running application (`docs/plumbrule/critical-paths.md`)
**Test baseline:** 6,861 tests across 183 modules, 0 failed, `python3 tools/concurrent_test_run.py`, measured at `8997fbdc87d27270df50ae1b3b63d0e6884f102c` on this host by the 16.12.77 release gate; the round's own integrated whole-tree run, at its result commit, is its measurement. Seconds read from `~/.local/state/plumbrule/gate-timings.jsonl` at `jobs` 18, retained only to size the run. modules: tests.test_admission_parity_e2e_4 608.4 s, tests.test_admission_parity_e2e_5 425.2 s, tests.test_source_reports_admission_e2e 395.4 s, tests.test_agy_delivery_e2e 380.8 s, tests.test_refusal_route_chain_e2e 350.2 s, tests.test_concurrent_test_run 2.4 s, tests.test_artifact_layout 13.6 s, tests.test_consumer_chain_e2e 182.3 s, tests.test_admission_parity_census 2.1 s, tests.test_source_reports_correction_e2e 309.1 s, tests.test_gate_depth 6.4 s

#### Context

`tools/concurrent_test_run.py` runs one process per module, so the slowest module sets the floor of the whole run however many cores are idle: at the base the five modules of this card were the run's five longest (base item 7), with `tests.test_admission_parity_e2e_4` alone 608 s of a 608.4 s module wall clock. Their 20 tests sit in `(4, 8, 2, 4, 2)` per module (E-07), each a Legacy/New layout pair of one cell. The suite already splits slow modules by `TestCase` into `_2` shards (`SPLIT_SHARDS` in `tests/test_concurrent_test_run.py`), and a shard must reach the retained module's classes through the module, because importing a `TestCase` by name collects it twice.

#### Reading at guide time

`docs/audits/operator-findings-20261208-1146-b2-gate-speed-and-direct-iv.md#OP-03` — Read how: `python3 -c "import pathlib as P,unittest;fams=(\"test_admission_parity_e2e_4\",\"test_admission_parity_e2e_5\",\"test_source_reports_admission_e2e\",\"test_agy_delivery_e2e\",\"test_refusal_route_chain_e2e\");L=unittest.TestLoader();tot=0;mx=[];exec(\"for f in fams:\\n ms=sorted(p.stem for p in P.Path(\x27tests\x27).glob(f+\x27*.py\x27))\\n cs=[L.loadTestsFromName(\x27tests.\x27+m).countTestCases() for m in ms]\\n tot+=sum(cs);mx.append(max(cs) if cs else 0)\");print(tot,tuple(mx))"` — from the toolkit root

Value at emission: `20 (4, 8, 2, 4, 2)` at `8997fbdc`; target: total at least `20` and per-family shard maxima at most `(2, 3, 1, 2, 1)`

The two lines above are the source cell and its value, verbatim, behind the ref and a `Read how:` label. It globs each family's modules (`tests/<family>*.py`: `tests/test_admission_parity_e2e_4.py`, `tests/test_admission_parity_e2e_5.py`, `tests/test_source_reports_admission_e2e.py`, `tests/test_agy_delivery_e2e.py`, `tests/test_refusal_route_chain_e2e.py` and their shards), loads each with `unittest`, and prints the families' total test count and each family's largest module. Re-run at the planning base it prints the value at emission.

#### What to do

1. Split each family by `TestCase` into its original module plus sibling shards named `<family>_2.py`, `<family>_3.py`, so no module holds more than its family's maximum: `tests/test_admission_parity_e2e_4.py` 2, `tests/test_admission_parity_e2e_5.py` 3, `tests/test_source_reports_admission_e2e.py` 1, `tests/test_agy_delivery_e2e.py` 2, `tests/test_refusal_route_chain_e2e.py` 1. A shard imports the original module (`from tests import test_agy_delivery_e2e as agy`) and subclasses its fixture by attribute; it never imports a `TestCase` by name. Each moved test keeps its method name, its layout (`artifact_root`, package attributes, `setUpClass` skips) and its body.
2. `LegacyAgyChainTests` holds three tests: move its helper methods (`launched_verifier` and the others the two refusal tests use) to a test-free fixture class in `tests/test_agy_delivery_e2e.py`, keep `test_agy` and one refusal test on `LegacyAgyChainTests` over that fixture, and put the other refusal test on a class over the same fixture in a shard.
3. Register every new shard in `SPLIT_SHARDS` (`tests/test_concurrent_test_run.py`) and in `tests/artifact_layout.py` (`NOT_IN_LANE`, with the reason its original module carries, or `LANE` where the original is there), and update every reference that names a moved class by module: `CHAIN_MATRIX` in `tests/test_consumer_chain_e2e.py` (the `agy` and `refusal-route` cells), the parity cells of `tests/test_admission_parity_census.py` if one names a moved class, and the by-attribute import in `tests/test_source_reports_correction_e2e.py` if the class it reaches moves. Find each with `git grep -n` on the family names.
4. Run each new shard and each original module in its own process, `tests.test_concurrent_test_run`, `tests.test_artifact_layout`, `tests.test_consumer_chain_e2e`, `tests.test_admission_parity_census`, `tests.test_gate_depth` and `tests.test_source_reports_correction_e2e`.

Reuse: `grep -n "SPLIT_SHARDS\|class SplitShardCollectionTests" tests/test_concurrent_test_run.py` → the shard register and its collection rule; `head -40 tests/test_admission_parity_e2e_6.py` → a shard that reaches its cells by attribute.

A check your sandbox refuses is a pending check through `tools/writer_checks.py`, never a card failure.

#### Scope
- Files: `tests/test_admission_parity_e2e_4.py`, `tests/test_admission_parity_e2e_5.py`, `tests/test_source_reports_admission_e2e.py`, `tests/test_agy_delivery_e2e.py`, `tests/test_refusal_route_chain_e2e.py`, `tests/artifact_layout.py`, `tests/test_concurrent_test_run.py`, `tests/test_admission_parity_census.py`, `tests/test_consumer_chain_e2e.py`, `tests/test_source_reports_correction_e2e.py`
- New files: `tests/test_admission_parity_e2e_4_2.py`, `tests/test_admission_parity_e2e_5_2.py`, `tests/test_admission_parity_e2e_5_3.py`, `tests/test_source_reports_admission_e2e_2.py`, `tests/test_agy_delivery_e2e_2.py`, `tests/test_refusal_route_chain_e2e_2.py`
- Dependencies: none
- The new file names are the minimum split; a further shard of a family follows the same `_N` pattern and joins this Scope and the agent line only through the guide's repair. `tests/test_source_reports_correction_e2e.py` changes only if a class it reaches by attribute moves.
- Whole-tree readers this change reaches, run by name: tests.test_concurrent_test_run, tests.test_artifact_layout, tests.test_consumer_chain_e2e, tests.test_admission_parity_census, tests.test_gate_depth, tests.test_source_reports_correction_e2e, and the corpus sweeps of base item 4.

#### Definition of Done
- [ ] **At target.** reading: `python3 -c "import pathlib as P,unittest;fams=(\"test_admission_parity_e2e_4\",\"test_admission_parity_e2e_5\",\"test_source_reports_admission_e2e\",\"test_agy_delivery_e2e\",\"test_refusal_route_chain_e2e\");L=unittest.TestLoader();tot=0;mx=[];exec(\"for f in fams:\\n ms=sorted(p.stem for p in P.Path(\x27tests\x27).glob(f+\x27*.py\x27))\\n cs=[L.loadTestsFromName(\x27tests.\x27+m).countTestCases() for m in ms]\\n tot+=sum(cs);mx.append(max(cs) if cs else 0)\");print(tot,tuple(mx))"` prints a total of at least `20` and per-family maxima of at most `(2, 3, 1, 2, 1)` at the round's result commit; the planning base prints `20 (4, 8, 2, 4, 2)`.
- [ ] **No test deleted from the five families.** reading: `python3 -c "import ast,collections as C,pathlib as P,subprocess as S;B='3d45ea3c19dc6e3a437b76b51b34b9567c3f7ce9';fams=('test_admission_parity_e2e_4','test_admission_parity_e2e_5','test_source_reports_admission_e2e','test_agy_delivery_e2e','test_refusal_route_chain_e2e');g=lambda s:C.Counter(n.name for c in ast.parse(s).body if isinstance(c,ast.ClassDef) for n in c.body if isinstance(n,(ast.FunctionDef,ast.AsyncFunctionDef)) and n.name.startswith('test'));b=sum((g(S.run(['git','show',B+':tests/'+f+'.py'],capture_output=True,text=True,check=True).stdout) for f in fams),C.Counter());h=sum((g(p.read_text(encoding='utf-8')) for f in fams for p in P.Path('tests').glob(f+'*.py')),C.Counter());print(sum(b.values()),sum((b-h).values()))"` prints `20 0` at the round's result commit (every base test method name of the five families, counted with multiplicity, still exists in a family module), as at the planning base.
- [ ] **Each shard collects only its own tests.** reading: `python3 -m unittest tests.test_concurrent_test_run.SplitShardCollectionTests 2>&1 | tail -1` prints `OK` at the round's result commit with every new shard in `SPLIT_SHARDS`, as at the planning base.
- [ ] **Layout census.** reading: `python3 -m unittest tests.test_artifact_layout 2>&1 | tail -1` prints `OK` at the round's result commit, as at the planning base.
- [ ] **Every shard passes in the run of record.** judgment: each family module and shard passes in the round's integrated whole-tree run with its own coverage shard, the runner reporting no missing shard, and its layout-differential lane reports no differential.
- [ ] **Corpus sweeps over the scope.** judgment: the corpus-sweep tests the base item 4 scan found reading this card's scope — modules tests.test_lightweight_contract, tests.test_report_content_contract_3 and tests.test_gate_reader_scope_contract — pass in the round's integrated whole-tree run.
- [ ] **Surviving modules green.** judgment: tests.test_consumer_chain_e2e, tests.test_admission_parity_census, tests.test_gate_depth and tests.test_source_reports_correction_e2e pass in the round's integrated whole-tree run, at its result commit.
- [ ] **Existing tests.** judgment: every existing test passes; the round's integrated whole-tree run, at its result commit, is the reading of record.
- [ ] **Lint and types.** judgment: `python3 -m ruff format --check`, `python3 -m ruff check` and `python3 -m mypy` exit 0.
- [ ] **Local gate block.** judgment: `CLAUDE.md`'s published quality block passes at the round's result commit, run once by the integration owner.

#### Edge cases
- A shard that imports a `TestCase` by name collects it twice and fails `SplitShardCollectionTests` by the shard's name.
- `NewRefusalRouteChainTests` keeps its `setUpClass` skip under the new-layout import hook in its shard.
- A `CHAIN_MATRIX` cell naming a class in its old module fails the consumer-chain census by name.
- The runner refuses by name a new shard that produces no coverage shard.

#### Test scenarios
- **Unit:** moving a test class into a shard by a name import makes `SplitShardCollectionTests` fail naming that shard.
- **Integration:** the whole-tree run collects at least 6,861 tests across at least 189 modules, every family module and shard returning 0.

#### Dependencies
- Blocked by: none
- Blocks: nothing

### IMPL-4: drop the stale Node 22 hints — `CLAUDE.md` names no `/usr/local/opt/node@22/bin` and `handover/SKILL.md` no `Node 22` precondition, so planners and handover prompts use the host's default `node` on `PATH`

**Source:** `docs/audits/operator-findings-20261208-1146-b2-gate-speed-and-direct-iv.md#OP-04`
**Severity/Priority:** medium
**Workstream:** D — Node hint cleanup
**Wave:** 1
**Reasoning tier:** economy
**Critical business path:** none — this repository's record declares no running application (`docs/plumbrule/critical-paths.md`)
**Test baseline:** 6,861 tests across 183 modules, 0 failed, `python3 tools/concurrent_test_run.py`, measured at `8997fbdc87d27270df50ae1b3b63d0e6884f102c` on this host by the 16.12.77 release gate; the round's own integrated whole-tree run, at its result commit, is its measurement. Seconds read from `~/.local/state/plumbrule/gate-timings.jsonl` at `jobs` 18, retained only to size the run. modules: tests.test_version_consistency 0.4 s, tests.test_skill_behaviour 9.2 s, tests.test_context_budget_rerecord 26.1 s

#### Context

`design-prototype` and its Node 22 gate left the toolkit, `tests/test_version_consistency.py` already forbids `node@22/bin` in `CLAUDE.md`'s gate block, and the whole suite passes on the host's default Node (E-08, E-10). Two stale hints remain: `CLAUDE.md`'s bot-host `PATH` gotcha still lists `/usr/local/opt/node@22/bin`, and `handover/SKILL.md` names "Node 22 first on PATH" as a precondition twice. A planner copying either pins `node@22`, and because `tools/round_evidence.py` binds `node` into a full-gate run record, the pin makes `gate-reuse` miss or forces a second full run.

#### Reading at guide time

`docs/audits/operator-findings-20261208-1146-b2-gate-speed-and-direct-iv.md#OP-04` — Read how: `python3 -c "import pathlib as P;c=P.Path(\"CLAUDE.md\").read_text().replace(chr(96),\" \").split();h=P.Path(\"handover/SKILL.md\").read_text().replace(\"{\",\" \").replace(\"}\",\" \").replace(\",\",\" \").replace(\";\",\" \").split();print(sum(t==\"/usr/local/opt/node@22/bin\" for t in c),sum((a,b)==(\"Node\",\"22\") for a,b in zip(h,h[1:])))"` — from the toolkit root

Value at emission: `1 2` at `8997fbdc`; target: `0 0`

The two lines above are the source cell and its value, verbatim, behind the ref and a `Read how:` label. It counts the exact whitespace-delimited token `/usr/local/opt/node@22/bin` in `CLAUDE.md` (backticks read as spaces) and the `('Node', '22')` bigram in `handover/SKILL.md`. Re-run at the planning base it prints the value at emission.

#### What to do

1. In `CLAUDE.md`'s gotcha "A non-login SSH shell on the bot host has `PATH=…`", remove `/usr/local/opt/node@22/bin` from the list of directories to prepend and say the default `node` on `PATH` is used; keep the `git-lfs`, `shellcheck` and `codex` directories. Change no other line, the `- Version:` line least of all; the historical measurement sentence naming "Node 22" under `## Current state` stays.
2. In `handover/SKILL.md`, remove the "Node 22 first on PATH" precondition from item 6 and from the template's `Preconditions:` example, keeping each sentence's other precondition (the configured Python venv for `ruff`, `mypy` and `coverage`). Change no other rule.
3. Run `tests.test_version_consistency`, `tests.test_skill_behaviour` and `tests.test_context_budget_rerecord`; a failure naming only recorded context figures is the integration writer's re-record, not this card's.

Reuse: `grep -n "node@22\|Node 22" CLAUDE.md handover/SKILL.md` → the three lines to edit and the one historical line to keep.

#### Scope
- Files: `CLAUDE.md`, `handover/SKILL.md`
- New files: none
- Dependencies: none
- `OP-04`'s `Area` also names `tests/fixtures/skill-behaviour/context-budget.json` and `tests/test_skill_behaviour.py`; both change only through the integration writer's context re-record (`## Open at planning`), never in this card.
- Whole-tree readers this change reaches, run by name: tests.test_version_consistency, tests.test_skill_behaviour, tests.test_context_budget_rerecord, and the corpus sweeps of base item 4.

#### Definition of Done
- [ ] **At target.** reading: `python3 -c "import pathlib as P;c=P.Path(\"CLAUDE.md\").read_text().replace(chr(96),\" \").split();h=P.Path(\"handover/SKILL.md\").read_text().replace(\"{\",\" \").replace(\"}\",\" \").replace(\",\",\" \").replace(\";\",\" \").split();print(sum(t==\"/usr/local/opt/node@22/bin\" for t in c),sum((a,b)==(\"Node\",\"22\") for a,b in zip(h,h[1:])))"` prints `0 0` at the round's result commit; the planning base prints `1 2`.
- [ ] **Version line untouched.** reading: `python3 -c "import subprocess as S;print(sum(1 for l in S.run(['git','diff','3d45ea3c19dc6e3a437b76b51b34b9567c3f7ce9','HEAD','--','CLAUDE.md'],capture_output=True,text=True).stdout.splitlines() if l[:1] in '+-' and l[1:].startswith('- Version:')))"` prints `0` at the round's result commit.
- [ ] **Consistency.** reading: `python3 -m unittest tests.test_version_consistency 2>&1 | tail -1` prints `OK` at the round's result commit, after the integration re-record, as at the planning base.
- [ ] **Context figures re-recorded.** judgment: `python3 tools/context_budget_rerecord.py check` exits 0 at the round's result commit, after the integration writer's re-record.
- [ ] **Corpus sweeps over the scope.** judgment: the corpus-sweep tests the base item 4 scan found reading this card's scope — modules tests.test_finding_guard, tests.test_falsifiable_card_contract, tests.test_goal_loop_contract, tests.test_lightweight_contract, tests.test_report_content_contract_3, tests.test_review_cycle_change_brief_contract, tests.test_runtime_execution_contract and tests.test_gate_reader_scope_contract — pass in the round's integrated whole-tree run.
- [ ] **Existing tests.** judgment: every existing test passes; the round's integrated whole-tree run, at its result commit, is the reading of record.
- [ ] **Local gate block.** judgment: `CLAUDE.md`'s published quality block passes at the round's result commit, run once by the integration owner.

#### Edge cases
- `CLAUDE.md` still names `git-lfs`, `shellcheck` and `codex` directories for the bot host's non-login shell.
- `handover/SKILL.md` item 6 still tells the author to copy the gate block's runtime preconditions, now without a Node pin.
- not testable, and why: whether a future planner stops pinning `node@22` is a behaviour of later sessions; this card removes the text they copied.

#### Test scenarios
- **Unit:** restoring either removed hint makes `OP-04`'s reading print a non-zero count.
- **Integration:** `tests.test_version_consistency` and `python3 tools/context_budget_rerecord.py check` pass at the integrated result commit after the re-record.

#### Dependencies
- Blocked by: none
- Blocks: nothing

## Execution plan

**Internal redispatch limit:** 1

Resolve runtime and workspace mode per `references/runtime-execution.md`. Compose by ownership and dependencies first, and split by tier/profile only when the launch call requires it. All waves remain inside this guide's initial `/start-impl` attempt and do not consume `delivery_round`. That attempt's fresh verify completes one round, and a dirty exact repair starts the next one. Each agent owns its listed files, and no agent line carries a tier range. Each agent runs one card at one tier; tier is an agent property and adds no wave boundary.

### Guide execution wave 1 (parallel)
- **Agent 1 — Workstream A: direct IV closure** — IMPL-1 — files: `references/review-cycle-phase-contract.py`, `references/finding_guard.py`, `tools/round_close.py`, `tools/report_preflight.py`, `impl-verify/SKILL.md`, `tests/test_review_cycle_phase_contract.py`, `tests/test_round_close_2.py`, `tests/test_report_preflight.py` — complexity: L — reasoning: high
- **Agent 2 — Workstream B: staged gate scope** — IMPL-2 — files: `tests/test_report_content_contract.py`, `tests/test_report_content_contract_2.py`, `tests/test_report_content_contract_3.py`, `tests/test_lightweight_contract.py`, `tests/test_runtime_execution_contract.py`, `tests/test_falsifiable_card_contract.py`, `tests/test_goal_loop_contract.py`, `tests/test_review_cycle_change_brief_contract.py`, `tests/test_gate_scope.py`, `tests/test_finding_guard.py`, `tests/test_finding_guard_2.py` — complexity: L — reasoning: standard
- **Agent 3 — Workstream C: E2E sharding** — IMPL-3 — files: `tests/test_admission_parity_e2e_4.py`, `tests/test_admission_parity_e2e_5.py`, `tests/test_source_reports_admission_e2e.py`, `tests/test_agy_delivery_e2e.py`, `tests/test_refusal_route_chain_e2e.py`, `tests/artifact_layout.py`, `tests/test_concurrent_test_run.py`, `tests/test_admission_parity_census.py`, `tests/test_consumer_chain_e2e.py`, `tests/test_source_reports_correction_e2e.py`, `tests/test_admission_parity_e2e_4_2.py`, `tests/test_admission_parity_e2e_5_2.py`, `tests/test_admission_parity_e2e_5_3.py`, `tests/test_source_reports_admission_e2e_2.py`, `tests/test_agy_delivery_e2e_2.py`, `tests/test_refusal_route_chain_e2e_2.py` — complexity: M — reasoning: standard
- **Agent 4 — Workstream D: Node hint cleanup** — IMPL-4 — files: `CLAUDE.md`, `handover/SKILL.md` — complexity: S — reasoning: economy

**Wave relations, derived pair by pair.** File ownership: the four agents' file sets are disjoint; the module pair two findings name, `tests/test_finding_guard.py` with its `_2` shard, is Agent 2's alone (Triage choice 2). Relation 1 (a measurement over a sibling's bytes): no card's Definition of Done states a byte count, payload size or headroom figure over a path another agent rewrites; IMPL-1's 48,000 B reading is its own `impl-verify/SKILL.md`. IMPL-2's reading counts tests over eleven modules, all Agent 2's, and IMPL-1's Definition of Done adds no test to any of them. Relation 2 (extending a sibling's artifact): no card creates an artifact another card extends. Relation 3 (a value recorded elsewhere): the recorded context figures, moved by IMPL-1 (`impl-verify/SKILL.md`) and IMPL-4 (`handover/SKILL.md`, `CLAUDE.md`), are the stated integration exception; the orchestration-code cap is moved by IMPL-1 alone and read once at the integration commit; `SPLIT_SHARDS`, `NOT_IN_LANE` and `CHAIN_MATRIX` bind only IMPL-3's modules. Relation 4 (a post-removal subject): no card removes a path. Claims: no two cards' Definitions of Done are mutually unsatisfiable. IMPL-2's dispatch reading runs the reader modules over a staged note and needs every reader green, which IMPL-1 keeps by adding no reader test and by leaving every committed report's reading unchanged; IMPL-1 and IMPL-4 read corpus sweeps that live in modules Agent 2 edits, and IMPL-2 changes no `corpus-sweep` declaration and no test body. IMPL-3's shards are whole-tree modules outside every reader gate.

| Guide execution wave | Agents | Cards | Complexity | Reasoning | Start profile | Dependencies | Target repository | Fast lane | Wave lane | Full lane |
|---|---|---|---|---|---|---|---|---|---|---|
| 1 | 4 | 4 | L | high, standard, economy | default | none | `/Users/botmateusz/workspaces/claude/claude-skills-b2` | `full — no shallower recall admission` | `full — no shallower recall admission` | `python3 tools/concurrent_test_run.py` |

The lane cells are this repository's declaration (`references/gate-depth.md`, `tools/gate_depth.py`): no gate point defaults to a shallower depth, and no recall comparison has admitted a `fast` or `wave` selection, so both read `full`.

**Worker targeted commands.** A worker runs its card's own readings, each in its own invocation and each test module in its own process, plus the modules its Scope names by name and `python3 -m ruff format --check`, `python3 -m ruff check` and `python3 -m mypy` over its files.

**Not in a worker:** the whole suite; `python3 tools/context_budget_rerecord.py apply` in any form; a change to the orchestration-code cap or `TARGET_BYTES`; `./install.sh`; any change to `version.txt`, `CHANGELOG.md` or the `CLAUDE.md` `- Version:` line; any other repository, the consumer included; a real `agy`, `claude` or `codex`; any push or remote call.

**Environment.** Run every reading from the repository root with `unset PYTHONPATH VIRTUAL_ENV` and `/Users/botmateusz/.claude/skills-runtime/bin` then `/opt/homebrew/bin` first on `PATH`, so `python3` is the skills-runtime interpreter (Python 3.14.10), `shellcheck` resolves, and `node` is the host default.

**Runs and integration.** The coordinator names the records root, run IDs and executor flags at `prepare`; this guide fixes none. The final integration owns, in order: integrating the four writers' commits; the context re-record of `## Open at planning`; `python3 tools/skill_payload_budget.py` over the integrated tree, with the cap and `TARGET_BYTES` unchanged; the round's integrated whole-tree run, once, at the final integration commit, under the host gate lock on a quiet host with the host's default `node`; and `CLAUDE.md`'s published quality block, `shellcheck` included. The protected verifier launches with explicit model and effort after `protected_runtime_record.py --preflight` reads `ready`. At the closing verification-chain head, the owner of the source report re-runs the four readings, and Business-verify reads the Goal doc's BC-1 to BC-8.

## Handoff
- Source: `docs/audits/operator-findings-20261208-1146-b2-gate-speed-and-direct-iv.md`
- Scope: `docs/audits/operator-findings-20261208-1146-b2-gate-speed-and-direct-iv.md#OP-01`, `docs/audits/operator-findings-20261208-1146-b2-gate-speed-and-direct-iv.md#OP-02`, `docs/audits/operator-findings-20261208-1146-b2-gate-speed-and-direct-iv.md#OP-03`, `docs/audits/operator-findings-20261208-1146-b2-gate-speed-and-direct-iv.md#OP-04`
- State: `planned`
- Evidence: `uncommitted`; planned at `3d45ea3c19dc6e3a437b76b51b34b9567c3f7ce9`, where every planning reading ran
- Next: `/start-impl docs/impl-guides/operator-findings-20261208-1146-b2-gate-speed-and-direct-iv-impl-guide-20261208-1210.md`
