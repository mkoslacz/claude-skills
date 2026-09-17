# Implementation guide — scoped outcome continuation repair

**Toolkit version:** 15.0.0
**Source:** `docs/impl-guides/scoped-outcome-verify-report-20260917-1313.md`, `docs/audits/operator-findings-20260917-1137-scoped-outcome.md`, `docs/impl-guides/scoped-outcome-impl-guide-20260917-1137.md`
**Generated:** 2026-09-17 14:19:00
**Severity filter:** medium
**Start profile:** default
**Goal doc:** `docs/impl-guides/scoped-outcome-impl-guide-20260917-1137-goal.md`
**First guide:** `docs/impl-guides/scoped-outcome-impl-guide-20260917-1137.md`
**Parent cycle:** `docs/impl-guides/review-cycle-direct-change-20260917-1137.md`

## Triage notes

This is the operator-requested continuous continuation of the existing package, not a new Goal or source cycle. Ordinary source IV-01 receives IMPL-01; still-open original OP-01–05 receive IMPL-02–06. The old five cards and their `partial` rows in `docs/impl-guides/scoped-outcome-verify-report-20260917-1313.md` remain immutable evidence; this guide neither closes them nor claims prior verification succeeded. Protected admission did occur in that attempt, so the blocked-before-admission record-only re-carding route does not apply.

The subject has one paid implementation/verification attempt, delivery round 1 of the existing bound 5. For each original OP, the predecessor is `docs/impl-guides/scoped-outcome-impl-guide-20260917-1137.md#IMPL-01` through `#IMPL-05`, respectively; all five recorded `partial` in `docs/impl-guides/scoped-outcome-verify-report-20260917-1313.md` and no original OP closed. IV-01 is newly emitted from that attempt and has no prior repair attempt. One continuation attempt will spend round 2; guides, waves, samples and outcomes do not spend further rounds. The existing Goal, five BCs, severity medium, profile default, bound 5, stall window 2 and original outcome root `docs/audits/operator-findings-20260917-1137-scoped-outcome.md` remain unchanged. IV-01 is descendant work sourced from `docs/impl-guides/scoped-outcome-verify-report-20260917-1313.md`, not a replacement for that original outcome root.

Fresh read-only source readings at `c7827d8daea47a781424bbfdcde308b7e9256cf3`: the original five exact commands each return exit 0 and `behavioral_pass=True`; the IV-01 exact reader returns exit 1 and `ScopeViolation: scoped mapping must cover exactly the current target findings`. Those direct green tests did not establish BC-1–5 in the prior independent report, because the required fresh falsifiability evidence and BC-4 Git scope derivation were incomplete. Retain that distinction. The full baseline is 3615 tests, one unchanged filename failure, at `d9304c7219b51a71af6a835d7dbeb05e03399067`; no new baseline run or global-green claim is implied by this guide.

Fresh global open set: 51 refs, digest `599c266def2fb29c40e50e1e973d9d7631f8644d05c1c39bfa1dc7f2ee32f565`, from `python3 references/finding_guard.py open --root .` at `c7827d8daea47a781424bbfdcde308b7e9256cf3`. The five original OPs and current IV-01 are the six selected findings; legacy refs remain visible and outside this work.

## Continuation authority and executable limitation

The operator explicitly resumed continuous work and directed completion of useful repairs, preserving the six gates. The frozen 13:29 ledger remains an honest GLOBAL_GATE stop before card folding/IV admission; replaying it cannot silently turn red gates green. `continuous-mode.md` permits `round_close.py replay` / `rehydrate_committed_ledger_cost` to carry only spent cost, with historical verdict/head unavailable. However, `ContinuationResumeScope` requires every selected finding's report in `resume_roots`; this six-finding continuation cannot satisfy that shape while retaining the immutable original-only outcome root. Normal `accept_target_iv_guide` also requires no remaining dirty current-guide cards. The orchestrator records the operator-authorized continuation around this unmodeled resume shape, with spent cost 1 and prospective attempt 2, rather than fabricating an oracle admission or changing root/closure semantics. No phase-tool redesign is in scope. The next implementation report must disclose the actual admission/route used and this limitation.

## Execution constraints

- One high-tier workstream owns both overlapping files. The delegated implementation worker writes code/tests; root owns integration, guide/records, Git commits, and mechanical host execution. Independent verifier selects and judges its own evidence through the protected same-runtime route.
- Preserve outcome measurement/classification semantics, explicit current-report `verified` eligibility, ordinary EFF, the shared declared-scope rule, four terminators, six gates and two finding-closure authorities. Keep complete admitted guide provenance without admitting unrelated foreign mappings.
- The historical 234-byte filename remains the unchanged baseline failure of `tests.test_lightweight_contract.RepeatableArtifactTests.test_no_tracked_path_component_exceeds_the_write_path_ceiling`. Its prospective exception is an unanswered operator decision, not authorized implementation: do not rename/edit old reports, widen the ceiling, add an exception or silence the gate. Continue independent feature/proof work and retain the actual red result.
- Run the whole published local block once at the final integrated commit; use targeted test methods during edits and serialize heavyweight gates. Python 3.12+ and the known working dependency environment are required; retain the restored inherited PYTHONPATH if clearing it removes `markdown_it`.
- Every source reader below is rerun verbatim. For every walked card, the fresh verifier records ordered assertion identities, raw A and S=ceil(sqrt(A)), executed mutations, observed differences and restorations; it does not borrow the first integrator's four probes as its own. A green test or a disabled entry that stops before the relevant assertion does not fill missing negative-guard evidence.
- Fresh verifier may return exact target-relative spec bytes and the canonical `scratch_workspace.py run-probes` request for mechanical root execution, with a fresh `verifier:<native-id>` owner. Root handles filesystem mechanics only; the verifier owns sample selection and interpretation. Predeclare the transport in its mechanical envelope and preserve the pinned source/index/ref/config state, exact capacity/closeout and exclusive audit evidence. Admit spec bytes through the existing source-relative spec mechanism; never execute a child runner or private checkout directly. Existing implementation tests are retained for production-revert probes.
- Root may update CLAUDE.md only as separately declared integration if needed, rerecord context fixtures only through their tool if actual instruction carriers change, and install changed skills only from the final durable checkout when delivery permits. No release, version change, push, external Asystent edits or unrelated backlog.

## Continuation map

| Current card | Finding | Prior card/evidence | Unfinished outcome |
|---|---|---|---|
| IMPL-01 | `docs/impl-guides/scoped-outcome-verify-report-20260917-1313.md#IV-01` | emitted by `docs/impl-guides/scoped-outcome-verify-report-20260917-1313.md` from `docs/impl-guides/scoped-outcome-impl-guide-20260917-1137.md#IMPL-01` | Legal carried-IV mapping remains admissible without deleting canonical provenance. |
| IMPL-02 | `docs/audits/operator-findings-20260917-1137-scoped-outcome.md#OP-01` | `docs/impl-guides/scoped-outcome-impl-guide-20260917-1137.md#IMPL-01` — partial in `docs/impl-guides/scoped-outcome-verify-report-20260917-1313.md` | Original BC-1; fresh complete evidence still owed. |
| IMPL-03 | `docs/audits/operator-findings-20260917-1137-scoped-outcome.md#OP-02` | `docs/impl-guides/scoped-outcome-impl-guide-20260917-1137.md#IMPL-02` — partial in `docs/impl-guides/scoped-outcome-verify-report-20260917-1313.md` | Original BC-2; fresh complete evidence still owed. |
| IMPL-04 | `docs/audits/operator-findings-20260917-1137-scoped-outcome.md#OP-03` | `docs/impl-guides/scoped-outcome-impl-guide-20260917-1137.md#IMPL-03` — partial in `docs/impl-guides/scoped-outcome-verify-report-20260917-1313.md` | Original BC-3; fresh complete evidence still owed. |
| IMPL-05 | `docs/audits/operator-findings-20260917-1137-scoped-outcome.md#OP-04` | `docs/impl-guides/scoped-outcome-impl-guide-20260917-1137.md#IMPL-04` — partial in `docs/impl-guides/scoped-outcome-verify-report-20260917-1313.md` | Original BC-4; fresh complete evidence still owed. |
| IMPL-06 | `docs/audits/operator-findings-20260917-1137-scoped-outcome.md#OP-05` | `docs/impl-guides/scoped-outcome-impl-guide-20260917-1137.md#IMPL-05` — partial in `docs/impl-guides/scoped-outcome-verify-report-20260917-1313.md` | Original BC-5; fresh complete evidence still owed. |

### IMPL-01: Preserve admitted carried-IV provenance

**Source:** `docs/impl-guides/scoped-outcome-verify-report-20260917-1313.md#IV-01`
**Severity/Priority:** medium
**Workstream:** A — scoped outcome continuation
**Wave:** 1
**Reasoning tier:** high
**Test baseline:** 3615 tests / 58 modules / 1 unchanged baseline failure, `python3 tools/concurrent_test_run.py`, measured at `d9304c7219b51a71af6a835d7dbeb05e03399067`; modules: tests.test_review_cycle_phase_contract 18.2s, tests.test_goal_loop_contract 149.0s, tests.test_runtime_execution_contract 289.9s, tests.test_outcome_review_achieved_contract 18.4s

#### Context

Scoped admission succeeds after legal carried-IV replan and fresh explicit verification while retaining the complete admitted provenance mapping. The previous partial evidence remains in the continuation map; this is an implementation/evidence repair, not a record-only or pre-admission-blocked card.

#### Reading at guide time

Original source Read how (unchanged evidence): `python3 -B -c 'from tests import test_review_cycle_phase_contract as t;c=t.CONTRACT;s,pr,pi,cr,ci=t.carried_target_iv_subject(c);g="docs/impl-guides/carried-current-iv-guide.md"; card=g+"#IMPL-01"; op="docs/audits/carried-canonical-op.md#OP-01"; m={card:frozenset({ci,pi,op})};p=c.CarriedTargetIVProvenance(current_head=cr,direct_current_iv=ci,predecessor_report=pr,current_head_predecessor_reports=frozenset({pr}),carried_predecessor_iv=pi,canonical_op=op,canonical_op_parents=frozenset({ci}));s.accept_target_iv_guide(evidence=c.TargetIVReplanEvidence(guide=g,source_reports=frozenset({cr}),card_sources=m,carried_provenance=p),target_cards=frozenset({card}),invocation_interface_cards=frozenset());i="docs/impl-guides/carried-current-iv-impl-report-3.md"; v="docs/impl-guides/carried-current-iv-verify-report-3.md";t.admit_and_accept_implementation(s,t.implementation(i,1,frozenset({card}),guide=g));s.accept_verification(t.verification(report=v,implementation_report=i,implementation_order=1,previous=None,outcomes={card:"verified"},guide=g));s.begin_scoped_outcome(source_report=cr,verification_report=v,measurement_commit="a"*40,outcome_report="docs/audits/scoped-carried.md",finding_refs=frozenset({ci}),card_sources=m);print("admitted=True")'`

The original reader intentionally exits 1 with empty stdout on this defect. This guide uses an explicit observation wrapper so its own reading exits 0 and prints the refusal; it executes the same original argv and changes no source report or expected behavior.

Read how: `python3 -c 'import subprocess; r=subprocess.run(['"'"'python3'"'"', '"'"'-B'"'"', '"'"'-c'"'"', '"'"'from tests import test_review_cycle_phase_contract as t;c=t.CONTRACT;s,pr,pi,cr,ci=t.carried_target_iv_subject(c);g="docs/impl-guides/carried-current-iv-guide.md"; card=g+"#IMPL-01"; op="docs/audits/carried-canonical-op.md#OP-01"; m={card:frozenset({ci,pi,op})};p=c.CarriedTargetIVProvenance(current_head=cr,direct_current_iv=ci,predecessor_report=pr,current_head_predecessor_reports=frozenset({pr}),carried_predecessor_iv=pi,canonical_op=op,canonical_op_parents=frozenset({ci}));s.accept_target_iv_guide(evidence=c.TargetIVReplanEvidence(guide=g,source_reports=frozenset({cr}),card_sources=m,carried_provenance=p),target_cards=frozenset({card}),invocation_interface_cards=frozenset());i="docs/impl-guides/carried-current-iv-impl-report-3.md"; v="docs/impl-guides/carried-current-iv-verify-report-3.md";t.admit_and_accept_implementation(s,t.implementation(i,1,frozenset({card}),guide=g));s.accept_verification(t.verification(report=v,implementation_report=i,implementation_order=1,previous=None,outcomes={card:"verified"},guide=g));s.begin_scoped_outcome(source_report=cr,verification_report=v,measurement_commit="a"*40,outcome_report="docs/audits/scoped-carried.md",finding_refs=frozenset({ci}),card_sources=m);print("admitted=True")'"'"'],capture_output=True,text=True); print("admitted="+str(r.returncode==0 and r.stdout.strip()=="admitted=True")); print("source_exit="+str(r.returncode)); print("source_error="+(r.stderr.strip().splitlines()[-1] if r.stderr.strip() else "none"))'`

Value at emission: `admitted=False`; `source_exit=1`; `source_error=review_cycle_phase_contract.ScopeViolation: scoped mapping must cover exactly the current target findings`, wrapper exit 0. Target after repair: `admitted=True`, `source_exit=0`, `source_error=none`. Both original reader and wrapper were executed at `c7827d8daea47a781424bbfdcde308b7e9256cf3`.

#### What to do

1. Repair the new admission composition so complete provenance already admitted by direct/carried/re-carried guide routes remains intact. Validate requested findings against current target membership separately; retain exact card coverage, current verification, dirty refusal and immutable admission evidence.
2. Add a focused regression combining the real carried-IV guide route, fresh explicit verification and scoped admission. Retain negative controls for foreign extra provenance, missing required provenance, foreign selected finding and dirty own card. Use existing admitted mapping authority; do not replace the equality with unrestricted superset acceptance.

#### Scope

- Files: `references/review-cycle-phase-contract.py`, `tests/test_review_cycle_phase_contract.py`
- New files: none
- Dependencies: none

#### Definition of Done

- [ ] Scoped admission succeeds after legal carried-IV replan and fresh explicit verification while retaining the complete admitted provenance mapping.
- [ ] `python3 -m unittest tests.test_review_cycle_phase_contract.ScopedOutcomeTests.test_scoped_preserves_carried_iv_provenance` passes; the exact source reader reaches its stated target. Existing BC-1–5 remain unchanged.
- [ ] The implementation report carries the actual per-bullet walk and managed production-mutation result/restoration; the fresh verifier independently completes this card's mandatory sample, recording raw assertion identities, A/S and observed reddened sets.
- [ ] Changed behavior introduces no new regression; full published gates run at the integrated commit, and any unchanged historical failure remains explicit. No full-green, independent verified, or live closing claim is made while its required evidence is red or incomplete.

#### Edge cases

- Complete current IV/predecessor IV/canonical OP mapping succeeds without stripping the OP.
- Unrelated extra refs or altered admitted provenance still refuse before state mutation.

#### Test scenarios

- **Unit:** `test_scoped_preserves_carried_iv_provenance` exercises the real oracle transition and exact evidence; targeted guard mutation reaches the relevant assertion and fails.
- **Integration:** The existing carried-IV replan plus fresh explicit verification accepts the complete mapping and refuses a forged extra lineage ref.

#### Dependencies

- Blocked by: none
- Blocks: nothing

### IMPL-02: Establish exact verified-subset measurement

**Source:** `docs/audits/operator-findings-20260917-1137-scoped-outcome.md#OP-01`
**Severity/Priority:** medium
**Workstream:** A — scoped outcome continuation
**Wave:** 1
**Reasoning tier:** high
**Test baseline:** 3615 tests / 58 modules / 1 unchanged baseline failure, `python3 tools/concurrent_test_run.py`, measured at `d9304c7219b51a71af6a835d7dbeb05e03399067`; modules: tests.test_review_cycle_phase_contract 18.2s, tests.test_goal_loop_contract 149.0s, tests.test_runtime_execution_contract 289.9s, tests.test_outcome_review_achieved_contract 18.4s

#### Context

Given current verification marking some cards verified and others partial, scoped outcome runs against that report and emits scoped evidence naming exactly the verified subset. The previous partial evidence remains in the continuation map; this is an implementation/evidence repair, not a record-only or pre-admission-blocked card.

#### Reading at guide time

Read how: `python3 -c "import io, unittest; s=unittest.defaultTestLoader.loadTestsFromName('tests.test_review_cycle_phase_contract.ScopedOutcomeTests.test_scoped_verified_subset_is_exact'); r=unittest.TextTestRunner(stream=io.StringIO()).run(s); print('behavioral_pass='+str(r.wasSuccessful()))"`

Value at emission: `behavioral_pass=True`, exit 0; this direct reading does not establish the outstanding independent sample/BC evidence. Measured at `c7827d8daea47a781424bbfdcde308b7e9256cf3`.

#### What to do

1. Retain the original scoped entry behavior and its current verification as the second argument. Complete targeted independent evidence for exact refs/cards, report mode, source and measurement commit; adjust production only if a reproduced mismatch requires it.
2. Bind the original BC-1 to the renewed verification report and a retained-test production-revert sample which reaches the relevant assertion.

#### Scope

- Files: `references/review-cycle-phase-contract.py`, `tests/test_review_cycle_phase_contract.py`
- New files: none
- Dependencies: none

#### Definition of Done

- [ ] Given current verification marking some cards verified and others partial, scoped outcome runs against that report and emits scoped evidence naming exactly the verified subset.
- [ ] `python3 -m unittest tests.test_review_cycle_phase_contract.ScopedOutcomeTests.test_scoped_verified_subset_is_exact` passes; the exact source reader reaches its stated target. Existing BC-1–5 remain unchanged.
- [ ] The implementation report carries the actual per-bullet walk and managed production-mutation result/restoration; the fresh verifier independently completes this card's mandatory sample, recording raw assertion identities, A/S and observed reddened sets.
- [ ] Changed behavior introduces no new regression; full published gates run at the integrated commit, and any unchanged historical failure remains explicit. No full-green, independent verified, or live closing claim is made while its required evidence is red or incomplete.

#### Edge cases

- A finding with two cards is excluded when either card is not explicitly verified now.
- Empty, stale, missing-verification or foreign selections are refused atomically.

#### Test scenarios

- **Unit:** `test_scoped_verified_subset_is_exact` exercises the real oracle transition and exact evidence; targeted guard mutation reaches the relevant assertion and fails.
- **Integration:** The original BC-1 is independently re-read with retained-test production-revert evidence and existing full-root/closure controls.

#### Dependencies

- Blocked by: none
- Blocks: nothing

### IMPL-03: Establish dirty-card refusal and named outcomes

**Source:** `docs/audits/operator-findings-20260917-1137-scoped-outcome.md#OP-02`
**Severity/Priority:** medium
**Workstream:** A — scoped outcome continuation
**Wave:** 1
**Reasoning tier:** high
**Test baseline:** 3615 tests / 58 modules / 1 unchanged baseline failure, `python3 tools/concurrent_test_run.py`, measured at `d9304c7219b51a71af6a835d7dbeb05e03399067`; modules: tests.test_review_cycle_phase_contract 18.2s, tests.test_goal_loop_contract 149.0s, tests.test_runtime_execution_contract 289.9s, tests.test_outcome_review_achieved_contract 18.4s

#### Context

Selecting a finding with a partial own card is refused and names that card outcome; failed, blocked, not checked and missing verification are likewise refused. The previous partial evidence remains in the continuation map; this is an implementation/evidence repair, not a record-only or pre-admission-blocked card.

#### Reading at guide time

Read how: `python3 -c "import io, unittest; s=unittest.defaultTestLoader.loadTestsFromName('tests.test_review_cycle_phase_contract.ScopedOutcomeTests.test_scoped_dirty_cards_are_refused_with_outcome'); r=unittest.TextTestRunner(stream=io.StringIO()).run(s); print('behavioral_pass='+str(r.wasSuccessful()))"`

Value at emission: `behavioral_pass=True`, exit 0; this direct reading does not establish the outstanding independent sample/BC evidence. Measured at `c7827d8daea47a781424bbfdcde308b7e9256cf3`.

#### What to do

1. Retain exact per-card current-report eligibility and verify state is unchanged on each refused input. Preserve all existing history/current-report safeguards while repairing provenance.
2. Complete independent targeted mutation evidence for the dirty-card check and its diagnostic rather than relying only on removal of the entire entry.

#### Scope

- Files: `references/review-cycle-phase-contract.py`, `tests/test_review_cycle_phase_contract.py`
- New files: none
- Dependencies: none

#### Definition of Done

- [ ] Selecting a finding with a partial own card is refused and names that card outcome; failed, blocked, not checked and missing verification are likewise refused.
- [ ] `python3 -m unittest tests.test_review_cycle_phase_contract.ScopedOutcomeTests.test_scoped_dirty_cards_are_refused_with_outcome` passes; the exact source reader reaches its stated target. Existing BC-1–5 remain unchanged.
- [ ] The implementation report carries the actual per-bullet walk and managed production-mutation result/restoration; the fresh verifier independently completes this card's mandatory sample, recording raw assertion identities, A/S and observed reddened sets.
- [ ] Changed behavior introduces no new regression; full published gates run at the integrated commit, and any unchanged historical failure remains explicit. No full-green, independent verified, or live closing claim is made while its required evidence is red or incomplete.

#### Edge cases

- Historically verified but currently not checked cannot enter a new scoped measurement.
- One dirty card shared by eligible-looking findings refuses all affected selections.

#### Test scenarios

- **Unit:** `test_scoped_dirty_cards_are_refused_with_outcome` exercises the real oracle transition and exact evidence; targeted guard mutation reaches the relevant assertion and fails.
- **Integration:** The original BC-2 is independently re-read with retained-test production-revert evidence and existing full-root/closure controls.

#### Dependencies

- Blocked by: none
- Blocks: nothing

### IMPL-04: Establish concurrent repair and ordinary EFF

**Source:** `docs/audits/operator-findings-20260917-1137-scoped-outcome.md#OP-03`
**Severity/Priority:** medium
**Workstream:** A — scoped outcome continuation
**Wave:** 1
**Reasoning tier:** high
**Test baseline:** 3615 tests / 58 modules / 1 unchanged baseline failure, `python3 tools/concurrent_test_run.py`, measured at `d9304c7219b51a71af6a835d7dbeb05e03399067`; modules: tests.test_review_cycle_phase_contract 18.2s, tests.test_goal_loop_contract 149.0s, tests.test_runtime_execution_contract 289.9s, tests.test_outcome_review_achieved_contract 18.4s

#### Context

Scoped outcome and repair for the same guide can both be in flight in either admission order, while emitted EFF remains ordinary target work. The previous partial evidence remains in the continuation map; this is an implementation/evidence repair, not a record-only or pre-admission-blocked card.

#### Reading at guide time

Read how: `python3 -c "import io, unittest; s=unittest.defaultTestLoader.loadTestsFromName('tests.test_review_cycle_phase_contract.ScopedOutcomeTests.test_scoped_outcome_and_repair_coexist'); r=unittest.TextTestRunner(stream=io.StringIO()).run(s); print('behavioral_pass='+str(r.wasSuccessful()))"`

Value at emission: `behavioral_pass=True`, exit 0; this direct reading does not establish the outstanding independent sample/BC evidence. Measured at `c7827d8daea47a781424bbfdcde308b7e9256cf3`.

#### What to do

1. Preserve the pending repair attempt, round, verification lineage and scoped admission through either completion order. Confirm scoped EFF is queued/accounted normally and prevents premature success.
2. Complete fresh independent samples for admission coexistence and ordinary EFF consequences; retain the existing tree-isolation and heavyweight-gate contract without changing runtime policy.

#### Scope

- Files: `references/review-cycle-phase-contract.py`, `tests/test_review_cycle_phase_contract.py`
- New files: none
- Dependencies: none

#### Definition of Done

- [ ] Scoped outcome and repair for the same guide can both be in flight in either admission order, while emitted EFF remains ordinary target work.
- [ ] `python3 -m unittest tests.test_review_cycle_phase_contract.ScopedOutcomeTests.test_scoped_outcome_and_repair_coexist` passes; the exact source reader reaches its stated target. Existing BC-1–5 remain unchanged.
- [ ] The implementation report carries the actual per-bullet walk and managed production-mutation result/restoration; the fresh verifier independently completes this card's mandatory sample, recording raw assertion identities, A/S and observed reddened sets.
- [ ] Changed behavior introduces no new regression; full published gates run at the integrated commit, and any unchanged historical failure remains explicit. No full-green, independent verified, or live closing claim is made while its required evidence is red or incomplete.

#### Edge cases

- Late scoped completion preserves the frozen report/commit while repair advances the verification head.
- An EFF emitted during repair cannot reset its attempt, disappear or become provisional.

#### Test scenarios

- **Unit:** `test_scoped_outcome_and_repair_coexist` exercises the real oracle transition and exact evidence; targeted guard mutation reaches the relevant assertion and fails.
- **Integration:** The original BC-3 is independently re-read with retained-test production-revert evidence and existing full-root/closure controls.

#### Dependencies

- Blocked by: none
- Blocks: nothing

### IMPL-05: Establish changed-scope closing selection from Git

**Source:** `docs/audits/operator-findings-20260917-1137-scoped-outcome.md#OP-04`
**Severity/Priority:** medium
**Workstream:** A — scoped outcome continuation
**Wave:** 1
**Reasoning tier:** high
**Test baseline:** 3615 tests / 58 modules / 1 unchanged baseline failure, `python3 tools/concurrent_test_run.py`, measured at `d9304c7219b51a71af6a835d7dbeb05e03399067`; modules: tests.test_review_cycle_phase_contract 18.2s, tests.test_goal_loop_contract 149.0s, tests.test_runtime_execution_contract 289.9s, tests.test_outcome_review_achieved_contract 18.4s

#### Context

A scoped achieved finding is re-measured at closing iff a file in any declared card scope changed since its named measurement commit; untouched scope is reused. The previous partial evidence remains in the continuation map; this is an implementation/evidence repair, not a record-only or pre-admission-blocked card.

#### Reading at guide time

Read how: `python3 -c "import io, unittest; s=unittest.defaultTestLoader.loadTestsFromName('tests.test_review_cycle_phase_contract.ScopedOutcomeTests.test_closing_remeasures_only_changed_scoped_achievements'); r=unittest.TextTestRunner(stream=io.StringIO()).run(s); print('behavioral_pass='+str(r.wasSuccessful()))"`

Value at emission: `behavioral_pass=True`, exit 0; this direct reading does not establish the outstanding independent sample/BC evidence. Measured at `c7827d8daea47a781424bbfdcde308b7e9256cf3`.

#### What to do

1. Complete the missing BC-4 evidence by independently deriving changed files from exact Git commits and declared file/directory scopes before supplying changed-card facts to the existing select_repair_cards rule. Cover touched own scope, untouched own scope and unrelated change. Do not introduce a second scope matcher or persisted cache.
2. Retain named report/measurement-commit provenance and refusals for missing, foreign or contradictory baseline facts. Add a meaningful focused integration test only if the existing tests cannot establish the complete Git-to-selection behavior; use the existing repository/scratch test helpers.

#### Scope

- Files: `references/review-cycle-phase-contract.py`, `tests/test_review_cycle_phase_contract.py`
- New files: none
- Dependencies: none

#### Definition of Done

- [ ] A scoped achieved finding is re-measured at closing iff a file in any declared card scope changed since its named measurement commit; untouched scope is reused.
- [ ] `python3 -m unittest tests.test_review_cycle_phase_contract.ScopedOutcomeTests.test_closing_remeasures_only_changed_scoped_achievements` passes; the exact source reader reaches its stated target. Existing BC-1–5 remain unchanged.
- [ ] The implementation report carries the actual per-bullet walk and managed production-mutation result/restoration; the fresh verifier independently completes this card's mandatory sample, recording raw assertion identities, A/S and observed reddened sets.
- [ ] Changed behavior introduces no new regression; full published gates run at the integrated commit, and any unchanged historical failure remains explicit. No full-green, independent verified, or live closing claim is made while its required evidence is red or incomplete.

#### Edge cases

- Any touched file inside a declared directory invalidates reuse; unrelated directory changes do not.
- Missing or contradictory commit/scope evidence cannot authorize reuse.

#### Test scenarios

- **Unit:** `test_closing_remeasures_only_changed_scoped_achievements` exercises the real oracle transition and exact evidence; targeted guard mutation reaches the relevant assertion and fails.
- **Integration:** Exact committed Git diff plus declared file/directory scope feeds closing selection; both touched and untouched paths are demonstrated.

#### Dependencies

- Blocked by: none
- Blocks: nothing

### IMPL-06: Establish cumulative-clean complete closing

**Source:** `docs/audits/operator-findings-20260917-1137-scoped-outcome.md#OP-05`
**Severity/Priority:** medium
**Workstream:** A — scoped outcome continuation
**Wave:** 1
**Reasoning tier:** high
**Test baseline:** 3615 tests / 58 modules / 1 unchanged baseline failure, `python3 tools/concurrent_test_run.py`, measured at `d9304c7219b51a71af6a835d7dbeb05e03399067`; modules: tests.test_review_cycle_phase_contract 18.2s, tests.test_goal_loop_contract 149.0s, tests.test_runtime_execution_contract 289.9s, tests.test_outcome_review_achieved_contract 18.4s

#### Context

Closing outcome refuses until cumulative clean and still accounts for every original root through fresh readings or valid unchanged scoped achievements. The previous partial evidence remains in the continuation map; this is an implementation/evidence repair, not a record-only or pre-admission-blocked card.

#### Reading at guide time

Read how: `python3 -c "import io, unittest; s=unittest.defaultTestLoader.loadTestsFromName('tests.test_review_cycle_phase_contract.ScopedOutcomeTests.test_closing_requires_clean_and_covers_all_roots'); r=unittest.TextTestRunner(stream=io.StringIO()).run(s); print('behavioral_pass='+str(r.wasSuccessful()))"`

Value at emission: `behavioral_pass=True`, exit 0; this direct reading does not establish the outstanding independent sample/BC evidence. Measured at `c7827d8daea47a781424bbfdcde308b7e9256cf3`.

#### What to do

1. Retain the original closing barrier, root accounting and finding closure authorities. Independently prove a dirty own card prevents closing and a second original root cannot disappear after scoped success.
2. Complete BC-5 evidence and the renewed full regression/quality/holistic readings. Report the historical baseline failure distinctly and leave live closing inadmissible while its actual mandatory global gate remains red; a fixture demonstrating the clean branch is not a claim this delivery is clean.

#### Scope

- Files: `references/review-cycle-phase-contract.py`, `tests/test_review_cycle_phase_contract.py`
- New files: none
- Dependencies: none

#### Definition of Done

- [ ] Closing outcome refuses until cumulative clean and still accounts for every original root through fresh readings or valid unchanged scoped achievements.
- [ ] `python3 -m unittest tests.test_review_cycle_phase_contract.ScopedOutcomeTests.test_closing_requires_clean_and_covers_all_roots` passes; the exact source reader reaches its stated target. Existing BC-1–5 remain unchanged.
- [ ] The implementation report carries the actual per-bullet walk and managed production-mutation result/restoration; the fresh verifier independently completes this card's mandatory sample, recording raw assertion identities, A/S and observed reddened sets.
- [ ] Changed behavior introduces no new regression; full published gates run at the integrated commit, and any unchanged historical failure remains explicit. No full-green, independent verified, or live closing claim is made while its required evidence is red or incomplete.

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

None. Reuse admitted provenance authority, the existing phase cursor/queues, declared-scope rule and managed-probe entry point. The operator-authorized resume limitation is a run record, not a new runtime mechanism.

## Execution plan

One workstream owns both overlapping files; do not run concurrent writers. Apply the carried-IV fix first within that worker, then complete retained behavior and evidence gaps. Root executes host-only mechanics and commits; a fresh same-runtime protected verifier chooses its own samples and owns all verdicts.

### Guide execution wave 1 (sequential ownership)

- Relation forced by: file ownership — all six cards cover the shared oracle and its behavioral test module; they stay in one workstream.
- **Agent 1 — Workstream A: scoped outcome continuation** — IMPL-01, IMPL-02, IMPL-03, IMPL-04, IMPL-05, IMPL-06 — files: `references/review-cycle-phase-contract.py`, `tests/test_review_cycle_phase_contract.py` — complexity: L — reasoning: high

| Guide execution wave | Agents | Cards | Complexity | Reasoning | Start profile | Dependencies | Target repository | Fast lane | Wave lane | Full lane |
|---|---|---|---|---|---|---|---|---|---|---|
| 1 | 1 | 6 | L | high | default | none | `/Users/botmateusz/workspaces/claude/claude-skills-scoped-outcome` | full — no shallow recall admission; `python3 tools/concurrent_test_run.py` | full — no shallow recall admission; `python3 tools/concurrent_test_run.py` | `python3 tools/concurrent_test_run.py` |

Targeted worker commands are edit feedback, not a replacement for the final whole-tree block. The wave and this guide remain within one prospective renewed delivery attempt, round 2 of 5. Retain actual launch coordinates, base, ownership, no-new-regression baseline comparison and every skipped/unavailable evidence item. No retry is hidden by counting it as another guide wave.

## Handoff

- Source: `docs/impl-guides/scoped-outcome-verify-report-20260917-1313.md`, `docs/audits/operator-findings-20260917-1137-scoped-outcome.md`, `docs/impl-guides/scoped-outcome-impl-guide-20260917-1137.md`
- Scope: `docs/impl-guides/scoped-outcome-verify-report-20260917-1313.md#IV-01`, `docs/audits/operator-findings-20260917-1137-scoped-outcome.md#OP-01`, `docs/audits/operator-findings-20260917-1137-scoped-outcome.md#OP-02`, `docs/audits/operator-findings-20260917-1137-scoped-outcome.md#OP-03`, `docs/audits/operator-findings-20260917-1137-scoped-outcome.md#OP-04`, `docs/audits/operator-findings-20260917-1137-scoped-outcome.md#OP-05`
- State: `planned`
- Evidence: current `c7827d8daea47a781424bbfdcde308b7e9256cf3`; exact IV reader fails and five original readers pass directly; prior independent five partial/BC-unestablished rows retained; paid cost 1/5; this guide is uncommitted at emission.
- Next: `/start-impl docs/impl-guides/scoped-outcome-repair-guide-20260917-1419.md` under the documented continuation authority, then newer exact implementation report and fresh protected verification. Historical filename decision remains deferred; closing requires its actual cumulative-clean/global-gate prerequisites.
