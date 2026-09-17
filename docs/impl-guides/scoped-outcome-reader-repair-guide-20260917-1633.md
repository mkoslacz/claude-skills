# Implementation guide — bounded finding-reference reader repair

**Toolkit version:** 15.0.0
**Source:** `docs/impl-guides/scoped-outcome-repair-verify-report-20260917-1556.md`, `docs/impl-guides/scoped-outcome-verify-report-20260917-1313.md`, `docs/audits/operator-findings-20260917-1137-scoped-outcome.md`, `docs/impl-guides/scoped-outcome-repair-guide-20260917-1419.md`
**Generated:** 2026-09-17T16:33:45+02:00
**Severity filter:** medium
**Start profile:** default
**Goal doc:** `docs/impl-guides/scoped-outcome-impl-guide-20260917-1137-goal.md`
**First guide:** `docs/impl-guides/scoped-outcome-impl-guide-20260917-1137.md`
**Parent cycle:** `docs/impl-guides/review-cycle-direct-change-20260917-1137.md`

## Triage notes

This ordinary IV continuation retains all seven open findings: the current reader-performance IV, the prior carried-provenance IV, and original OP-01–05. No finding is silently dropped, rejected, landed, closed or replaced. The current independent source and its author's clarification select `/impl-guide docs/impl-guides/scoped-outcome-repair-verify-report-20260917-1556.md medium`, because the newly identified reader defect was outside the preceding six-card guide.

At `20972faa0d56e6078924b366cad120db5b27d221`, independent verifier `01a0af89-cd22-7c70-ad32-ceee1d47d4f9` recorded all six preceding cards `partial`: scoped-outcome behavior and samples passed, BC-1–5 were true, and the shared global-regression criterion remained unmet. The reported `full_regression`, `quality_gates`, and `holistic_audit` booleans were false. These are committed-source claims to re-read, never an outcome-review achievement or current cumulative-clean assertion.

The original OP subject has spent two attempts. Round 1 wrote `docs/impl-guides/scoped-outcome-impl-guide-20260917-1137.md#IMPL-01` through `#IMPL-05`, executed the scoped entry, and `docs/impl-guides/scoped-outcome-verify-report-20260917-1313.md` recorded all five `partial`; its new IV concerned carried scope provenance. Round 2 wrote `docs/impl-guides/scoped-outcome-repair-guide-20260917-1419.md#IMPL-02` through `#IMPL-06`, repaired provenance and Git-scope evidence, and `docs/impl-guides/scoped-outcome-repair-verify-report-20260917-1556.md` recorded all five `partial` because the full gate timed out; its new IV concerns the raw reference reader on the report payload. Both costs count, including the toolkit-defect attempt. The alternate convergence trigger is false: these are distinct new subjects, not two attempts each ending in a fresh finding about the same subject. The original OP attempted count is 2, below 3; no new ratification is required at this count, and the count is not reset.

The prior IV subject has one attempted cycle: `docs/impl-guides/scoped-outcome-repair-guide-20260917-1419.md#IMPL-01` was executed and remains `partial` in `docs/impl-guides/scoped-outcome-repair-verify-report-20260917-1556.md` solely for the shared global criterion; its provenance behavior passed. The new reader-performance IV has zero prior attempted cards; its discovery in a holistic audit was not a prior reader-repair attempt. Neither completed attempt was a paperwork-only cycle: both changed product code/tests. No paperwork-run gate fires. Re-evaluate the unchanged convergence rules if the attempted count grows; this is rule application, not a waiver.

Fresh guide-time identity and scope readings: source report commit `4ddb4801e87a5ba4cb5327e338f261fdc2d380ee`; exact clean guide-reading HEAD `69b454ad6e23274cce85249b995f870a65855660`; global open-set reading `52 refs; digest 978d8bed853d59bfd3c4d9831bd759db9c31630688484213cb07ad8acc1877c5; `python3 /Users/botmateusz/workspaces/claude/claude-skills-scoped-outcome/references/finding_guard.py open --root /Users/botmateusz/workspaces/claude/claude-skills-scoped-outcome`, measured at 69b454ad6e23274cce85249b995f870a65855660`. The selected seven exact refs are listed in Handoff Scope; unrelated open refs remain outside this repair.

## Continuation and round accounting

Keep the existing Goal, First guide, Parent cycle, medium floor, default profile, bound 5, stall window 2 and original BC-1–5 byte-for-byte. The original OP root is retained. Current measurement-source order is `docs/impl-guides/scoped-outcome-repair-verify-report-20260917-1556.md`, `docs/impl-guides/scoped-outcome-verify-report-20260917-1313.md`, `docs/audits/operator-findings-20260917-1137-scoped-outcome.md`; descendants do not replace an original root. No scoped measurement or semantic outcome has occurred in this live delivery.

After the current report, a truthful spent-2 ledger, and this guide are committed, use the existing public committed-cost continuation route with all seven exact cards/findings and those three source roots. The route accepts a non-BLOCKED continuation; it carries paid cost and requires fresh O(0), rather than importing old verification/outcome facts. Record the actual ledger path/commit/digest, replay command and admission evidence: `Planned after this guide and `docs/cycle-state/review-cycle-direct-change-20260917-1137-stages-20260917-1633.md` are committed: `python3 -B /private/tmp/scoped-outcome-continuation/prepare_round3.py replay --guide docs/impl-guides/scoped-outcome-reader-repair-guide-20260917-1633.md --ledger docs/cycle-state/review-cycle-direct-change-20260917-1137-ledger-20260917-1630.md --stages docs/cycle-state/review-cycle-direct-change-20260917-1137-stages-20260917-1633.md --out {fresh external admission directory}`. Actual replay output must admit attempt 3/5 with prior verdict unavailable and no inherited verification head before any worker launch; record that receipt in the subsequent implementation evidence.`. This guide makes no `accept_target_iv_guide` admission claim and requires no private state edits.

The next actual implementation plus fresh verification is delivery attempt 3 of 5. Drafting, guide admission, its one execution wave, probes, reports and observations do not separately spend a round. No extra Goal or Parent is created.

## Execution constraints

- Only IMPL-01 plans source changes, confined to `tests/test_falsifiable_card_contract.py`. IMPL-02–07 retain their original declared feature scope and criteria. They authorize no further feature code/test change without a newly reproduced failure and the ordinary scope/admission rules.
- Preserve each finding's original expected-effect semantics, exact source ref, declared scope, four terminators, six gates, and the two finding-closure authorities. The present partial rows remain immutable.
- Preserve the operator-confirmed historical filename policy already delivered in the preceding attempt. Do not rename/rewrite old reports, exempt payloads from readers, raise gate limits, weaken assertions, change runtime policy, add a state store or bump/release/push the toolkit.
- Root owns guide/implementation-report/ledger authoring, verbatim persistence of independent reports, integration and Git commits. One high/default delegated worker owns the source workstream. The fresh verifier is independent and read-only; actual model/effort and protected admission follow the current runtime contract.
- Use exact source readers, the existing managed mutation-probe CLI, actual result/restoration evidence and required full gate points. Serialize heavyweight gates. No incomplete suite or stale coverage dataset is a passing release gate.
- Count new/changed assertions from this attempt's actual baseline-to-produced diff. Keep a full ordered inventory, per-card raw A and S, and one sample row per walked card; a justified zero is recorded, never omitted. The prior independent samples remain exact historical evidence, not newly executed samples. The fresh verifier owns its current selection and any retained obligation it judges necessary.
- Every edge/scenario point receives its actual card-walk evidence under the existing worker protocol. A predicted mutation result is not a measured one. Consolidate only where exact commands, assertion identities, observed red sets and restoration establish the claimed coverage.

## Continuation map

| Current card | Finding | Prior card or affected set | Remaining criterion |
|---|---|---|---|
| IMPL-01 | `docs/impl-guides/scoped-outcome-repair-verify-report-20260917-1556.md#IV-01` | current source explicitly affects `docs/impl-guides/scoped-outcome-repair-guide-20260917-1419.md#IMPL-01` through `#IMPL-06` | Bound the real reference reader, preserve captured IDs and complete the unchanged global gates. |
| IMPL-02 | `docs/impl-guides/scoped-outcome-verify-report-20260917-1313.md#IV-01` | `docs/impl-guides/scoped-outcome-repair-guide-20260917-1419.md#IMPL-01` — partial in `docs/impl-guides/scoped-outcome-repair-verify-report-20260917-1556.md` | Retain proven feature behavior/provenance and establish the previously unmet global-regression criterion with current evidence. |
| IMPL-03 | `docs/audits/operator-findings-20260917-1137-scoped-outcome.md#OP-01` | `docs/impl-guides/scoped-outcome-repair-guide-20260917-1419.md#IMPL-02` — partial in `docs/impl-guides/scoped-outcome-repair-verify-report-20260917-1556.md` | Retain proven feature behavior/provenance and establish the previously unmet global-regression criterion with current evidence. |
| IMPL-04 | `docs/audits/operator-findings-20260917-1137-scoped-outcome.md#OP-02` | `docs/impl-guides/scoped-outcome-repair-guide-20260917-1419.md#IMPL-03` — partial in `docs/impl-guides/scoped-outcome-repair-verify-report-20260917-1556.md` | Retain proven feature behavior/provenance and establish the previously unmet global-regression criterion with current evidence. |
| IMPL-05 | `docs/audits/operator-findings-20260917-1137-scoped-outcome.md#OP-03` | `docs/impl-guides/scoped-outcome-repair-guide-20260917-1419.md#IMPL-04` — partial in `docs/impl-guides/scoped-outcome-repair-verify-report-20260917-1556.md` | Retain proven feature behavior/provenance and establish the previously unmet global-regression criterion with current evidence. |
| IMPL-06 | `docs/audits/operator-findings-20260917-1137-scoped-outcome.md#OP-04` | `docs/impl-guides/scoped-outcome-repair-guide-20260917-1419.md#IMPL-05` — partial in `docs/impl-guides/scoped-outcome-repair-verify-report-20260917-1556.md` | Retain proven feature behavior/provenance and establish the previously unmet global-regression criterion with current evidence. |
| IMPL-07 | `docs/audits/operator-findings-20260917-1137-scoped-outcome.md#OP-05` | `docs/impl-guides/scoped-outcome-repair-guide-20260917-1419.md#IMPL-06` — partial in `docs/impl-guides/scoped-outcome-repair-verify-report-20260917-1556.md` | Retain proven feature behavior/provenance and establish the previously unmet global-regression criterion with current evidence. |

### IMPL-01: Bound reference scanning while preserving captured findings

**Source:** `docs/impl-guides/scoped-outcome-repair-verify-report-20260917-1556.md#IV-01`
**Severity/Priority:** medium
**Workstream:** A — reference-reader repair and carried conformance
**Wave:** 1
**Reasoning tier:** high
**Gate reader:** `tests/test_falsifiable_card_contract.py`
**Test baseline:** 3,433 completed tests across 58 modules, 57 completed modules and one 188-test module timed out; `python3 tools/concurrent_test_run.py`, measured at `20972faa0d56e6078924b366cad120db5b27d221`; the runner refused complete coverage combination. This is a failed recorded baseline, not a complete passing suite. Recorded module durations from that same run: tests.test_falsifiable_card_contract 1800.1s (timed out, 0 completed tests); tests.test_review_cycle_phase_contract 40.3s; tests.test_goal_loop_contract 259.1s. These are baseline evidence, not thresholds.

#### Context

The current source identifies a required corpus reader whose unanchored greedy path prefix retries through a long canonical payload. Its implementation returns captured finding IDs rather than full regex spans. Repair this reader so the original report remains readable and real malformed refs remain detectable. The implementation report named by the source is an immutable trigger/input, not a file to edit.

#### Reading at guide time

Read how: From the target repository, an independent verifier runs `/usr/local/opt/python@3.14/bin/python3.14 -B -c 'from pathlib import Path; from tests.test_falsifiable_card_contract import three_digit_reference_defects; p="docs/impl-guides/scoped-outcome-repair-impl-report-20260917-1509.md"; print(three_digit_reference_defects([(p,Path(p).read_text())]))'` as a child with a 30-second timeout, recording completion, exit status, stdout and elapsed time; kill and join on timeout. Then inspect the actual completion/status/coverage evidence from `python3 tools/concurrent_test_run.py` at the repaired commit.

Source Value at emission: Full-report reader exceeded 30 seconds and was killed/joined; 65,536-character prefix took 16.051281 s. Fresh full suite exited 1 after the falsifiable-card module’s 1,800-second timeout and refused complete coverage combination.

Value at emission: `{"child_killed_and_joined": true, "elapsed_seconds": 30.00767981586978, "exit_status": null, "reader_completed": false, "stdout": "", "timeout_seconds": 30}`. The bounded observation was freshly executed at `69b454ad6e23274cce85249b995f870a65855660`. Its complete transport is retained in `/private/tmp/scoped-outcome-continuation/round3-guide/reader-01.json`; the full failed before-side remains the exact retained suite/log above and was not rerun. Target after repair: the source's full-report child completes successfully with `[]`, and the unchanged full suite completes with a fresh complete coverage dataset. The source's observation bound is retained; suite timings are never a DoD threshold.

#### What to do

1. Bound candidate work in `THREE_DIGIT_REFERENCE` while preserving the public `three_digit_reference_defects` captured-ID sequence, per-record deduplication and diagnostic text. Its sole consumer needs captured IDs, not complete match spans; eliminating unnecessary greedy path-prefix consumption is the minimal available repair. Do not add a left boundary that drops adjacent refs or narrow the existing digit semantics.
2. Add two focused public-reader regressions in the existing `FindingReferenceMintingTests`: literal expected output for positive/negative/duplicate and immediately adjacent refs; and a long uninterrupted canonical-like path run with real refs before and after it. Keep the slow-path exercise in a direct subprocess with a 10-second cleanup bound; convert timeout into an observation that the normal result assertion rejects. Use the existing subprocess pattern and actual checkout, not a second regex oracle.
3. Retain the actual whole-corpus reader and the unchanged full gate block. Apply and restore small production mutations through the managed CLI to establish that the semantic and bounded-execution regressions can fail. Do not execute the original slow reader unbounded on the real report.

#### Scope

- Files: `tests/test_falsifiable_card_contract.py`
- New files: none
- Dependencies: none

#### Definition of Done

- [ ] The exact source reader completes the full immutable report with exit 0 and `[]`; its existing observation harness records actual completion and cleanup, not a substituted fixture-only result.
- [ ] `python3 -B -m unittest tests.test_falsifiable_card_contract.FindingReferenceMintingTests` passes, including `test_three_digit_reader_preserves_captured_reference_semantics` and `test_three_digit_reader_bounds_long_path_runs`; real adjacent refs, existing Unicode-digit behavior and per-record duplicate semantics remain detectable.
- [ ] `python3 -m unittest tests.test_falsifiable_card_contract` completes; the existing corpus sweep still reads the real committed lifecycle artifacts, including the long report that triggered this IV. Managed mutation/restoration evidence demonstrates both new regressions and every listed walk point.
- [ ] The unchanged full published local block completes with no failing module and a fresh complete combined coverage dataset; all declared coverage floors and quality checks pass. The independent verifier reruns the source observable and completes current conformance/holistic review.

#### Edge cases

- Two malformed path-qualified refs immediately adjacent in one text remain two captured IDs; a boundary-based shortcut that drops the second ref fails the literal expected-output regression.
- A long allowed-character run with real refs on both sides returns those exact diagnostics; restoring the greedy retry behavior fails the bounded subprocess observation without monopolizing the full module allowance.

#### Test scenarios

- **Unit:** `test_three_digit_reader_preserves_captured_reference_semantics` calls the public reader and rejects lost, reordered or falsely admitted refs and incorrect per-record deduplication.
- **Integration:** `test_three_digit_reader_bounds_long_path_runs` exercises the imported checkout reader in a bounded child; the source's full-report observation and unchanged corpus/full suite establish that the actual immutable report is still read successfully.

#### Dependencies

- Blocked by: none
- Blocks: nothing


### IMPL-02: Preserve admitted carried-IV provenance

**Source:** `docs/impl-guides/scoped-outcome-verify-report-20260917-1313.md#IV-01`
**Severity/Priority:** medium
**Workstream:** A — reference-reader repair and carried conformance
**Wave:** 1
**Reasoning tier:** high
**Test baseline:** 3,433 completed tests across 58 modules, 57 completed modules and one 188-test module timed out; `python3 tools/concurrent_test_run.py`, measured at `20972faa0d56e6078924b366cad120db5b27d221`; the runner refused complete coverage combination. This is a failed recorded baseline, not a complete passing suite. Recorded module durations from that same run: tests.test_falsifiable_card_contract 1800.1s (timed out, 0 completed tests); tests.test_review_cycle_phase_contract 40.3s; tests.test_goal_loop_contract 259.1s. These are baseline evidence, not thresholds.

#### Context

Scoped admission succeeds after legal carried-IV replan and fresh explicit verification while retaining the complete admitted provenance mapping. This card carries `docs/impl-guides/scoped-outcome-repair-guide-20260917-1419.md#IMPL-01`, whose partial outcome in `docs/impl-guides/scoped-outcome-repair-verify-report-20260917-1556.md` leaves the shared global-regression criterion unmet. It is ordinary carried conformance work; protected verification was admitted, so the blocked-before-admission Record-only route does not apply.

#### Reading at guide time

Read how: `python3 -B -c 'from tests import test_review_cycle_phase_contract as t;c=t.CONTRACT;s,pr,pi,cr,ci=t.carried_target_iv_subject(c);g="docs/impl-guides/carried-current-iv-guide.md"; card=g+"#IMPL-01"; op="docs/audits/carried-canonical-op.md#OP-01"; m={card:frozenset({ci,pi,op})};p=c.CarriedTargetIVProvenance(current_head=cr,direct_current_iv=ci,predecessor_report=pr,current_head_predecessor_reports=frozenset({pr}),carried_predecessor_iv=pi,canonical_op=op,canonical_op_parents=frozenset({ci}));s.accept_target_iv_guide(evidence=c.TargetIVReplanEvidence(guide=g,source_reports=frozenset({cr}),card_sources=m,carried_provenance=p),target_cards=frozenset({card}),invocation_interface_cards=frozenset());i="docs/impl-guides/carried-current-iv-impl-report-3.md"; v="docs/impl-guides/carried-current-iv-verify-report-3.md";t.admit_and_accept_implementation(s,t.implementation(i,1,frozenset({card}),guide=g));s.accept_verification(t.verification(report=v,implementation_report=i,implementation_order=1,previous=None,outcomes={card:"verified"},guide=g));s.begin_scoped_outcome(source_report=cr,verification_report=v,measurement_commit="a"*40,outcome_report="docs/audits/scoped-carried.md",finding_refs=frozenset({ci}),card_sources=m);print("admitted=True")'`

Source Value at emission: Executed at the admitted commit: exit 1; `ScopeViolation: scoped mapping must cover exactly the current target findings`; `admitted=True` is not reached

Value at emission: `admitted=True`; exit `0`, measured at `69b454ad6e23274cce85249b995f870a65855660`. The current independent source records this reading at target at `20972faa0d56e6078924b366cad120db5b27d221`, and the guide-time value above is a fresh execution at the stated guide-reading HEAD. Preserve the source emission value separately and do not rewrite it.

#### What to do

1. Re-read this finding's exact source observable and the retained feature tests. Preserve the existing behavior and complete provenance already judged conforming in `docs/impl-guides/scoped-outcome-repair-verify-report-20260917-1556.md`; no additional feature code/test change is planned. If a fresh reproduced mismatch appears, record it and follow the ordinary scope/repair route rather than silently broadening this reader fix.
2. Establish the remaining shared global criterion after IMPL-01's source change within this same owner: retain the original card's criterion/test/scope evidence, record its current reader result and whole-block result, and let fresh independent verification decide current conformance. The prior report's passed samples are cited as prior measurements, never relabeled as samples run in this attempt.

#### Scope

- Files: `references/review-cycle-phase-contract.py`, `tests/test_review_cycle_phase_contract.py`
- New files: none
- Dependencies: none

#### Definition of Done

- [ ] Scoped admission succeeds after legal carried-IV replan and fresh explicit verification while retaining the complete admitted provenance mapping.
- [ ] `python3 -m unittest tests.test_review_cycle_phase_contract.ScopedOutcomeTests.test_scoped_preserves_carried_iv_provenance` passes; the exact source reader reaches its stated target. Existing BC-1–5 remain unchanged.
- [ ] The implementation report retains the original criterion evidence with exact prior refs and records the current per-bullet walk; the fresh verifier records its actual raw new/changed assertion identities, A/S, current sample disposition and any required measured mutation/restoration evidence. No prior run is relabeled as current.
- [ ] The unchanged full published gates complete at the integrated commit with a fresh complete coverage dataset and no failing module. No full-green, independent verified or live closing claim is made while required evidence is red or incomplete.

#### Edge cases

- Complete current IV/predecessor IV/canonical OP mapping succeeds without stripping the OP.
- Unrelated extra refs or altered admitted provenance still refuse before state mutation.

#### Test scenarios

- **Unit:** `test_scoped_preserves_carried_iv_provenance` exercises the real oracle transition and exact evidence; targeted guard mutation reaches the relevant assertion and fails.
- **Integration:** The existing carried-IV replan plus fresh explicit verification accepts the complete mapping and refuses a forged extra lineage ref.

#### Dependencies

- Blocked by: none
- Blocks: nothing

### IMPL-03: Establish exact verified-subset measurement

**Source:** `docs/audits/operator-findings-20260917-1137-scoped-outcome.md#OP-01`
**Severity/Priority:** medium
**Workstream:** A — reference-reader repair and carried conformance
**Wave:** 1
**Reasoning tier:** high
**Test baseline:** 3,433 completed tests across 58 modules, 57 completed modules and one 188-test module timed out; `python3 tools/concurrent_test_run.py`, measured at `20972faa0d56e6078924b366cad120db5b27d221`; the runner refused complete coverage combination. This is a failed recorded baseline, not a complete passing suite. Recorded module durations from that same run: tests.test_falsifiable_card_contract 1800.1s (timed out, 0 completed tests); tests.test_review_cycle_phase_contract 40.3s; tests.test_goal_loop_contract 259.1s. These are baseline evidence, not thresholds.

#### Context

Given current verification marking some cards verified and others partial, scoped outcome runs against that report and emits scoped evidence naming exactly the verified subset. This card carries `docs/impl-guides/scoped-outcome-repair-guide-20260917-1419.md#IMPL-02`, whose partial outcome in `docs/impl-guides/scoped-outcome-repair-verify-report-20260917-1556.md` leaves the shared global-regression criterion unmet. It is ordinary carried conformance work; protected verification was admitted, so the blocked-before-admission Record-only route does not apply.

#### Reading at guide time

Read how: `python3 -c "import io, unittest; s=unittest.defaultTestLoader.loadTestsFromName('tests.test_review_cycle_phase_contract.ScopedOutcomeTests.test_scoped_verified_subset_is_exact'); r=unittest.TextTestRunner(stream=io.StringIO()).run(s); print('behavioral_pass='+str(r.wasSuccessful()))"`

Source Value at emission: `behavioral_pass=False` — no such test exists

Value at emission: `behavioral_pass=True`; exit `0`, measured at `69b454ad6e23274cce85249b995f870a65855660`. The current independent source records this reading at target at `20972faa0d56e6078924b366cad120db5b27d221`, and the guide-time value above is a fresh execution at the stated guide-reading HEAD. Preserve the source emission value separately and do not rewrite it.

#### What to do

1. Re-read this finding's exact source observable and the retained feature tests. Preserve the existing behavior and complete provenance already judged conforming in `docs/impl-guides/scoped-outcome-repair-verify-report-20260917-1556.md`; no additional feature code/test change is planned. If a fresh reproduced mismatch appears, record it and follow the ordinary scope/repair route rather than silently broadening this reader fix.
2. Establish the remaining shared global criterion after IMPL-01's source change within this same owner: retain the original card's criterion/test/scope evidence, record its current reader result and whole-block result, and let fresh independent verification decide current conformance. The prior report's passed samples are cited as prior measurements, never relabeled as samples run in this attempt.

#### Scope

- Files: `references/review-cycle-phase-contract.py`, `tests/test_review_cycle_phase_contract.py`
- New files: none
- Dependencies: none

#### Definition of Done

- [ ] Given current verification marking some cards verified and others partial, scoped outcome runs against that report and emits scoped evidence naming exactly the verified subset.
- [ ] `python3 -m unittest tests.test_review_cycle_phase_contract.ScopedOutcomeTests.test_scoped_verified_subset_is_exact` passes; the exact source reader reaches its stated target. Existing BC-1–5 remain unchanged.
- [ ] The implementation report retains the original criterion evidence with exact prior refs and records the current per-bullet walk; the fresh verifier records its actual raw new/changed assertion identities, A/S, current sample disposition and any required measured mutation/restoration evidence. No prior run is relabeled as current.
- [ ] The unchanged full published gates complete at the integrated commit with a fresh complete coverage dataset and no failing module. No full-green, independent verified or live closing claim is made while required evidence is red or incomplete.

#### Edge cases

- A finding with two cards is excluded when either card is not explicitly verified now.
- Empty, stale, missing-verification or foreign selections are refused atomically.

#### Test scenarios

- **Unit:** `test_scoped_verified_subset_is_exact` exercises the real oracle transition and exact evidence; targeted guard mutation reaches the relevant assertion and fails.
- **Integration:** The original BC-1 is independently re-read with retained-test production-revert evidence and existing full-root/closure controls.

#### Dependencies

- Blocked by: none
- Blocks: nothing

### IMPL-04: Establish dirty-card refusal and named outcomes

**Source:** `docs/audits/operator-findings-20260917-1137-scoped-outcome.md#OP-02`
**Severity/Priority:** medium
**Workstream:** A — reference-reader repair and carried conformance
**Wave:** 1
**Reasoning tier:** high
**Test baseline:** 3,433 completed tests across 58 modules, 57 completed modules and one 188-test module timed out; `python3 tools/concurrent_test_run.py`, measured at `20972faa0d56e6078924b366cad120db5b27d221`; the runner refused complete coverage combination. This is a failed recorded baseline, not a complete passing suite. Recorded module durations from that same run: tests.test_falsifiable_card_contract 1800.1s (timed out, 0 completed tests); tests.test_review_cycle_phase_contract 40.3s; tests.test_goal_loop_contract 259.1s. These are baseline evidence, not thresholds.

#### Context

Selecting a finding with a partial own card is refused and names that card outcome; failed, blocked, not checked and missing verification are likewise refused. This card carries `docs/impl-guides/scoped-outcome-repair-guide-20260917-1419.md#IMPL-03`, whose partial outcome in `docs/impl-guides/scoped-outcome-repair-verify-report-20260917-1556.md` leaves the shared global-regression criterion unmet. It is ordinary carried conformance work; protected verification was admitted, so the blocked-before-admission Record-only route does not apply.

#### Reading at guide time

Read how: `python3 -c "import io, unittest; s=unittest.defaultTestLoader.loadTestsFromName('tests.test_review_cycle_phase_contract.ScopedOutcomeTests.test_scoped_dirty_cards_are_refused_with_outcome'); r=unittest.TextTestRunner(stream=io.StringIO()).run(s); print('behavioral_pass='+str(r.wasSuccessful()))"`

Source Value at emission: `behavioral_pass=False` — no such test exists

Value at emission: `behavioral_pass=True`; exit `0`, measured at `69b454ad6e23274cce85249b995f870a65855660`. The current independent source records this reading at target at `20972faa0d56e6078924b366cad120db5b27d221`, and the guide-time value above is a fresh execution at the stated guide-reading HEAD. Preserve the source emission value separately and do not rewrite it.

#### What to do

1. Re-read this finding's exact source observable and the retained feature tests. Preserve the existing behavior and complete provenance already judged conforming in `docs/impl-guides/scoped-outcome-repair-verify-report-20260917-1556.md`; no additional feature code/test change is planned. If a fresh reproduced mismatch appears, record it and follow the ordinary scope/repair route rather than silently broadening this reader fix.
2. Establish the remaining shared global criterion after IMPL-01's source change within this same owner: retain the original card's criterion/test/scope evidence, record its current reader result and whole-block result, and let fresh independent verification decide current conformance. The prior report's passed samples are cited as prior measurements, never relabeled as samples run in this attempt.

#### Scope

- Files: `references/review-cycle-phase-contract.py`, `tests/test_review_cycle_phase_contract.py`
- New files: none
- Dependencies: none

#### Definition of Done

- [ ] Selecting a finding with a partial own card is refused and names that card outcome; failed, blocked, not checked and missing verification are likewise refused.
- [ ] `python3 -m unittest tests.test_review_cycle_phase_contract.ScopedOutcomeTests.test_scoped_dirty_cards_are_refused_with_outcome` passes; the exact source reader reaches its stated target. Existing BC-1–5 remain unchanged.
- [ ] The implementation report retains the original criterion evidence with exact prior refs and records the current per-bullet walk; the fresh verifier records its actual raw new/changed assertion identities, A/S, current sample disposition and any required measured mutation/restoration evidence. No prior run is relabeled as current.
- [ ] The unchanged full published gates complete at the integrated commit with a fresh complete coverage dataset and no failing module. No full-green, independent verified or live closing claim is made while required evidence is red or incomplete.

#### Edge cases

- Historically verified but currently not checked cannot enter a new scoped measurement.
- One dirty card shared by eligible-looking findings refuses all affected selections.

#### Test scenarios

- **Unit:** `test_scoped_dirty_cards_are_refused_with_outcome` exercises the real oracle transition and exact evidence; targeted guard mutation reaches the relevant assertion and fails.
- **Integration:** The original BC-2 is independently re-read with retained-test production-revert evidence and existing full-root/closure controls.

#### Dependencies

- Blocked by: none
- Blocks: nothing

### IMPL-05: Establish concurrent repair and ordinary EFF

**Source:** `docs/audits/operator-findings-20260917-1137-scoped-outcome.md#OP-03`
**Severity/Priority:** medium
**Workstream:** A — reference-reader repair and carried conformance
**Wave:** 1
**Reasoning tier:** high
**Test baseline:** 3,433 completed tests across 58 modules, 57 completed modules and one 188-test module timed out; `python3 tools/concurrent_test_run.py`, measured at `20972faa0d56e6078924b366cad120db5b27d221`; the runner refused complete coverage combination. This is a failed recorded baseline, not a complete passing suite. Recorded module durations from that same run: tests.test_falsifiable_card_contract 1800.1s (timed out, 0 completed tests); tests.test_review_cycle_phase_contract 40.3s; tests.test_goal_loop_contract 259.1s. These are baseline evidence, not thresholds.

#### Context

Scoped outcome and repair for the same guide can both be in flight in either admission order, while emitted EFF remains ordinary target work. This card carries `docs/impl-guides/scoped-outcome-repair-guide-20260917-1419.md#IMPL-04`, whose partial outcome in `docs/impl-guides/scoped-outcome-repair-verify-report-20260917-1556.md` leaves the shared global-regression criterion unmet. It is ordinary carried conformance work; protected verification was admitted, so the blocked-before-admission Record-only route does not apply.

#### Reading at guide time

Read how: `python3 -c "import io, unittest; s=unittest.defaultTestLoader.loadTestsFromName('tests.test_review_cycle_phase_contract.ScopedOutcomeTests.test_scoped_outcome_and_repair_coexist'); r=unittest.TextTestRunner(stream=io.StringIO()).run(s); print('behavioral_pass='+str(r.wasSuccessful()))"`

Source Value at emission: `behavioral_pass=False` — no such test exists

Value at emission: `behavioral_pass=True`; exit `0`, measured at `69b454ad6e23274cce85249b995f870a65855660`. The current independent source records this reading at target at `20972faa0d56e6078924b366cad120db5b27d221`, and the guide-time value above is a fresh execution at the stated guide-reading HEAD. Preserve the source emission value separately and do not rewrite it.

#### What to do

1. Re-read this finding's exact source observable and the retained feature tests. Preserve the existing behavior and complete provenance already judged conforming in `docs/impl-guides/scoped-outcome-repair-verify-report-20260917-1556.md`; no additional feature code/test change is planned. If a fresh reproduced mismatch appears, record it and follow the ordinary scope/repair route rather than silently broadening this reader fix.
2. Establish the remaining shared global criterion after IMPL-01's source change within this same owner: retain the original card's criterion/test/scope evidence, record its current reader result and whole-block result, and let fresh independent verification decide current conformance. The prior report's passed samples are cited as prior measurements, never relabeled as samples run in this attempt.

#### Scope

- Files: `references/review-cycle-phase-contract.py`, `tests/test_review_cycle_phase_contract.py`
- New files: none
- Dependencies: none

#### Definition of Done

- [ ] Scoped outcome and repair for the same guide can both be in flight in either admission order, while emitted EFF remains ordinary target work.
- [ ] `python3 -m unittest tests.test_review_cycle_phase_contract.ScopedOutcomeTests.test_scoped_outcome_and_repair_coexist` passes; the exact source reader reaches its stated target. Existing BC-1–5 remain unchanged.
- [ ] The implementation report retains the original criterion evidence with exact prior refs and records the current per-bullet walk; the fresh verifier records its actual raw new/changed assertion identities, A/S, current sample disposition and any required measured mutation/restoration evidence. No prior run is relabeled as current.
- [ ] The unchanged full published gates complete at the integrated commit with a fresh complete coverage dataset and no failing module. No full-green, independent verified or live closing claim is made while required evidence is red or incomplete.

#### Edge cases

- Late scoped completion preserves the frozen report/commit while repair advances the verification head.
- An EFF emitted during repair cannot reset its attempt, disappear or become provisional.

#### Test scenarios

- **Unit:** `test_scoped_outcome_and_repair_coexist` exercises the real oracle transition and exact evidence; targeted guard mutation reaches the relevant assertion and fails.
- **Integration:** The original BC-3 is independently re-read with retained-test production-revert evidence and existing full-root/closure controls.

#### Dependencies

- Blocked by: none
- Blocks: nothing

### IMPL-06: Establish changed-scope closing selection from Git

**Source:** `docs/audits/operator-findings-20260917-1137-scoped-outcome.md#OP-04`
**Severity/Priority:** medium
**Workstream:** A — reference-reader repair and carried conformance
**Wave:** 1
**Reasoning tier:** high
**Test baseline:** 3,433 completed tests across 58 modules, 57 completed modules and one 188-test module timed out; `python3 tools/concurrent_test_run.py`, measured at `20972faa0d56e6078924b366cad120db5b27d221`; the runner refused complete coverage combination. This is a failed recorded baseline, not a complete passing suite. Recorded module durations from that same run: tests.test_falsifiable_card_contract 1800.1s (timed out, 0 completed tests); tests.test_review_cycle_phase_contract 40.3s; tests.test_goal_loop_contract 259.1s. These are baseline evidence, not thresholds.

#### Context

A scoped achieved finding is re-measured at closing iff a file in any declared card scope changed since its named measurement commit; untouched scope is reused. This card carries `docs/impl-guides/scoped-outcome-repair-guide-20260917-1419.md#IMPL-05`, whose partial outcome in `docs/impl-guides/scoped-outcome-repair-verify-report-20260917-1556.md` leaves the shared global-regression criterion unmet. It is ordinary carried conformance work; protected verification was admitted, so the blocked-before-admission Record-only route does not apply.

#### Reading at guide time

Read how: `python3 -c "import io, unittest; s=unittest.defaultTestLoader.loadTestsFromName('tests.test_review_cycle_phase_contract.ScopedOutcomeTests.test_closing_remeasures_only_changed_scoped_achievements'); r=unittest.TextTestRunner(stream=io.StringIO()).run(s); print('behavioral_pass='+str(r.wasSuccessful()))"`

Source Value at emission: `behavioral_pass=False` — no such test exists

Value at emission: `behavioral_pass=True`; exit `0`, measured at `69b454ad6e23274cce85249b995f870a65855660`. The current independent source records this reading at target at `20972faa0d56e6078924b366cad120db5b27d221`, and the guide-time value above is a fresh execution at the stated guide-reading HEAD. Preserve the source emission value separately and do not rewrite it.

#### What to do

1. Re-read this finding's exact source observable and the retained feature tests. Preserve the existing behavior and complete provenance already judged conforming in `docs/impl-guides/scoped-outcome-repair-verify-report-20260917-1556.md`; no additional feature code/test change is planned. If a fresh reproduced mismatch appears, record it and follow the ordinary scope/repair route rather than silently broadening this reader fix.
2. Establish the remaining shared global criterion after IMPL-01's source change within this same owner: retain the original card's criterion/test/scope evidence, record its current reader result and whole-block result, and let fresh independent verification decide current conformance. The prior report's passed samples are cited as prior measurements, never relabeled as samples run in this attempt.

#### Scope

- Files: `references/review-cycle-phase-contract.py`, `tests/test_review_cycle_phase_contract.py`
- New files: none
- Dependencies: none

#### Definition of Done

- [ ] A scoped achieved finding is re-measured at closing iff a file in any declared card scope changed since its named measurement commit; untouched scope is reused.
- [ ] `python3 -m unittest tests.test_review_cycle_phase_contract.ScopedOutcomeTests.test_closing_remeasures_only_changed_scoped_achievements` passes; the exact source reader reaches its stated target. Existing BC-1–5 remain unchanged.
- [ ] The implementation report retains the original criterion evidence with exact prior refs and records the current per-bullet walk; the fresh verifier records its actual raw new/changed assertion identities, A/S, current sample disposition and any required measured mutation/restoration evidence. No prior run is relabeled as current.
- [ ] The unchanged full published gates complete at the integrated commit with a fresh complete coverage dataset and no failing module. No full-green, independent verified or live closing claim is made while required evidence is red or incomplete.

#### Edge cases

- Any touched file inside a declared directory invalidates reuse; unrelated directory changes do not.
- Missing or contradictory commit/scope evidence cannot authorize reuse.

#### Test scenarios

- **Unit:** `test_closing_remeasures_only_changed_scoped_achievements` exercises the real oracle transition and exact evidence; targeted guard mutation reaches the relevant assertion and fails.
- **Integration:** Exact committed Git diff plus declared file/directory scope feeds closing selection; both touched and untouched paths are demonstrated.

#### Dependencies

- Blocked by: none
- Blocks: nothing

### IMPL-07: Establish cumulative-clean complete closing

**Source:** `docs/audits/operator-findings-20260917-1137-scoped-outcome.md#OP-05`
**Severity/Priority:** medium
**Workstream:** A — reference-reader repair and carried conformance
**Wave:** 1
**Reasoning tier:** high
**Test baseline:** 3,433 completed tests across 58 modules, 57 completed modules and one 188-test module timed out; `python3 tools/concurrent_test_run.py`, measured at `20972faa0d56e6078924b366cad120db5b27d221`; the runner refused complete coverage combination. This is a failed recorded baseline, not a complete passing suite. Recorded module durations from that same run: tests.test_falsifiable_card_contract 1800.1s (timed out, 0 completed tests); tests.test_review_cycle_phase_contract 40.3s; tests.test_goal_loop_contract 259.1s. These are baseline evidence, not thresholds.

#### Context

Closing outcome refuses until cumulative clean and still accounts for every original root through fresh readings or valid unchanged scoped achievements. This card carries `docs/impl-guides/scoped-outcome-repair-guide-20260917-1419.md#IMPL-06`, whose partial outcome in `docs/impl-guides/scoped-outcome-repair-verify-report-20260917-1556.md` leaves the shared global-regression criterion unmet. It is ordinary carried conformance work; protected verification was admitted, so the blocked-before-admission Record-only route does not apply.

#### Reading at guide time

Read how: `python3 -c "import io, unittest; s=unittest.defaultTestLoader.loadTestsFromName('tests.test_review_cycle_phase_contract.ScopedOutcomeTests.test_closing_requires_clean_and_covers_all_roots'); r=unittest.TextTestRunner(stream=io.StringIO()).run(s); print('behavioral_pass='+str(r.wasSuccessful()))"`

Source Value at emission: `behavioral_pass=False` — no such test exists

Value at emission: `behavioral_pass=True`; exit `0`, measured at `69b454ad6e23274cce85249b995f870a65855660`. The current independent source records this reading at target at `20972faa0d56e6078924b366cad120db5b27d221`, and the guide-time value above is a fresh execution at the stated guide-reading HEAD. Preserve the source emission value separately and do not rewrite it.

#### What to do

1. Re-read this finding's exact source observable and the retained feature tests. Preserve the existing behavior and complete provenance already judged conforming in `docs/impl-guides/scoped-outcome-repair-verify-report-20260917-1556.md`; no additional feature code/test change is planned. If a fresh reproduced mismatch appears, record it and follow the ordinary scope/repair route rather than silently broadening this reader fix.
2. Establish the remaining shared global criterion after IMPL-01's source change within this same owner: retain the original card's criterion/test/scope evidence, record its current reader result and whole-block result, and let fresh independent verification decide current conformance. The prior report's passed samples are cited as prior measurements, never relabeled as samples run in this attempt.

#### Scope

- Files: `references/review-cycle-phase-contract.py`, `tests/test_review_cycle_phase_contract.py`
- New files: none
- Dependencies: none

#### Definition of Done

- [ ] Closing outcome refuses until cumulative clean and still accounts for every original root through fresh readings or valid unchanged scoped achievements.
- [ ] `python3 -m unittest tests.test_review_cycle_phase_contract.ScopedOutcomeTests.test_closing_requires_clean_and_covers_all_roots` passes; the exact source reader reaches its stated target. Existing BC-1–5 remain unchanged.
- [ ] The implementation report retains the original criterion evidence with exact prior refs and records the current per-bullet walk; the fresh verifier records its actual raw new/changed assertion identities, A/S, current sample disposition and any required measured mutation/restoration evidence. No prior run is relabeled as current.
- [ ] The unchanged full published gates complete at the integrated commit with a fresh complete coverage dataset and no failing module. No full-green, independent verified or live closing claim is made while required evidence is red or incomplete.

#### Edge cases

- A second original root and ordinary EFF remain owed when the first root is measured.
- Incomplete measurement/ref accounting or outstanding scoped work refuses closing success.

#### Test scenarios

- **Unit:** `test_closing_requires_clean_and_covers_all_roots` exercises the real oracle transition and exact evidence; targeted guard mutation reaches the relevant assertion and fails.
- **Integration:** The original BC-5 is independently re-read with retained-test production-revert evidence and existing full-root/closure controls.

#### Dependencies

- Blocked by: none
- Blocks: nothing

## New Patterns This Guide Introduces

None. Use the existing public reader, bounded subprocess idiom, source/cost replay, managed probes and protected verification route. No new state or routing mechanism is introduced.

## Execution plan

One workstream owns the complete scope union. The new reader card supplies the only planned source edit; the six carried cards retain overlapping feature scope and require final-tree conformance evidence. Within this owner, finish the reader change before final measurements. There are no concurrent source writers and no extra round per card or wave.

### Guide execution wave 1 (sequential ownership)

- Relation forced by: underivable — packed conservatively. Final conformance shares one owner with the reader repair; IMPL-02–07 also share file ownership of the feature oracle and its tests. Measurements run after the same owner's source change.
- **Agent 1 — Workstream A: reference-reader repair and carried conformance** — IMPL-01, IMPL-02, IMPL-03, IMPL-04, IMPL-05, IMPL-06, IMPL-07 — files: `tests/test_falsifiable_card_contract.py`, `references/review-cycle-phase-contract.py`, `tests/test_review_cycle_phase_contract.py` — complexity: M — reasoning: high

| Guide execution wave | Agents | Cards | Complexity | Reasoning | Start profile | Dependencies | Target repository | Fast lane | Wave lane | Full lane |
|---|---|---|---|---|---|---|---|---|---|---|
| 1 | 1 | 7 | M | high | default | none | `/Users/botmateusz/workspaces/claude/claude-skills-scoped-outcome` | full — no admitted shallow recall; `python3 tools/concurrent_test_run.py` | full — no admitted shallow recall; `python3 tools/concurrent_test_run.py` | `python3 tools/concurrent_test_run.py` |

Targeted commands provide edit feedback; they do not replace required wave/final/fresh-verifier full-gate points. Keep every actual command/status/completion marker and distinguish the admitted failed baseline from the completed after-side. Root serializes heavyweight gates and captures the worker-produced tree before integration. Reports, spent-cost ledger and final fresh verification use the current committed artifacts and distinct actual owners.

## Handoff

- Source: `docs/impl-guides/scoped-outcome-repair-verify-report-20260917-1556.md`, `docs/impl-guides/scoped-outcome-verify-report-20260917-1313.md`, `docs/audits/operator-findings-20260917-1137-scoped-outcome.md`, `docs/impl-guides/scoped-outcome-repair-guide-20260917-1419.md`
- Scope: `docs/impl-guides/scoped-outcome-repair-verify-report-20260917-1556.md#IV-01`, `docs/impl-guides/scoped-outcome-verify-report-20260917-1313.md#IV-01`, `docs/audits/operator-findings-20260917-1137-scoped-outcome.md#OP-01`, `docs/audits/operator-findings-20260917-1137-scoped-outcome.md#OP-02`, `docs/audits/operator-findings-20260917-1137-scoped-outcome.md#OP-03`, `docs/audits/operator-findings-20260917-1137-scoped-outcome.md#OP-04`, `docs/audits/operator-findings-20260917-1137-scoped-outcome.md#OP-05`
- State: `planned`
- Evidence: source `docs/impl-guides/scoped-outcome-repair-verify-report-20260917-1556.md` committed at `4ddb4801e87a5ba4cb5327e338f261fdc2d380ee`; fresh guide readings at `69b454ad6e23274cce85249b995f870a65855660`; spent cost 2 of 5 from `docs/cycle-state/review-cycle-direct-change-20260917-1137-ledger-20260917-1630.md @ 69b454ad6e23274cce85249b995f870a65855660; SHA-256 89981e273193763db8ca6f58b48424ff0e9eda507057c5dbedd6ebc6b25753a0`; current guide `uncommitted` before its normal check/commit.
- Next: `/start-impl docs/impl-guides/scoped-outcome-reader-repair-guide-20260917-1633.md` through the public committed-cost continuation after the committed source/ledger/guide and fresh O(0), then its exact new implementation report and fresh protected verification. Preserve original root accounting and require actual cumulative clean before closing outcome.
