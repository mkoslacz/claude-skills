*plumbrule v14.0.0*

# Implementation guide — enforce delivery and prove the review

**Generated:** 2026-09-10 09:10:00
**Toolkit version:** 14.0.0
**Source:** `docs/audits/operator-findings-20260910-0900-flow-enforcement.md`, `docs/impl-guides/operator-findings-20260830-1244-learning-ingest-impl-guide-20260830-1406-verify-report-20260830-2318-iv-guide-20260831-0002-verify-report-20260831-2049-iv-guide-20260831-2118-verify-report-20260831-2339.md`, `docs/audits/vault-review-report-v1.md`
**Severity filter:** medium
**Start profile:** default
**Goal doc:** `docs/impl-guides/operator-findings-20260904-2115-session-close-impl-guide-20260904-2155-goal.md`
**First guide:** `docs/impl-guides/operator-findings-20260904-2115-session-close-impl-guide-20260904-2155.md`
**Parent cycle:** `docs/impl-guides/review-cycle-delivery-20260904-2130.md`

## Triage notes

The operator accepted these repairs on 2026-09-10. This is round 29 of the existing cycle, whose bound remains 50. The new source owns four previously unevidenced enforcement mechanisms. Node IV-01/IV-03 and VAULT-04/VAULT-05/VAULT-08 retain their exact original identities. Other open findings and D-62 remain open; this guide makes no decision row or historical closure.

The prior Node report measured files in design-prototype, which has since been extracted. Its historical readings below remain verbatim for provenance; this delivery exercises the same toolkit capability against a disposable Node repository with a real declared test. It does not recreate the extracted product. For memory, all real-vault readings are read-only; historical receipt corrections are reported as residue, not silently folded into a parser repair.

### Hazards for the writers

- Use Python 3.12+; this host resolves Python 3.14.5 with inherited PYTHONPATH `/Users/botmateusz/.claude/skills-runtime/lib/python3.14/site-packages`. Verify imports of markdown_it, coverage and yaml; do not clear the only working dependency path. No node_modules or virtualenv may be copied from another checkout.
- Full suite baseline is 3502 tests / 57 modules at `8c89bb72553a75066b3dbe1a1cd06d09256748a7`, 329.8 seconds in the retained run; module timings below are sizing data only. Run commands asynchronously above harness defaults and retain actual exit codes. Two full release blocks never overlap.
- Delegated writers do not commit or install globally. Only edit the named Scope. Orchestrator commits returned bytes verbatim, records real integration repairs separately, captures and re-collects before protected launches.
- Never hand-edit `tests/fixtures/skill-behaviour/context-budget.json`; integration uses `tools/context_budget_rerecord.py`. `./install.sh` runs from main after integration, so installed skills do not point at an ephemeral worktree.
- Keep code comments short and explanatory. Report rationale in delivery evidence. Do not add rule-name tests as a substitute for behavior or a new persistent state store.
- An unavailable experiment is reported with the exact attempted command, exit and output; no unsupported impossibility claim. No push, CI billing investigation, or vault-manifest change.

### IMPL-1: Validate the protected brief at actual dispatch

**Source:** `docs/audits/operator-findings-20260910-0900-flow-enforcement.md#OP-01`
**Severity/Priority:** medium
**Workstream:** A — core flow and evidence
**Wave:** 2
**Reasoning tier:** high
**Test baseline:** `Ran 3502 tests in 329.8s across 57 modules (0 failed)`, `python3 tools/concurrent_test_run.py`, measured at `8c89bb72553a75066b3dbe1a1cd06d09256748a7`; modules: tests.test_context_packet 32.1s, tests.test_codex_thread 33.1s, tests.test_launch_preconditions 56.0s, tests.test_protected_runtime_record 10.4s.

#### Context

Deliver the exact source outcomes below using the existing modules in Scope. The source supplies the defect and boundary; the behavioral controls distinguish a real repair from wording-only agreement.

#### Reading at guide time

Source `docs/audits/operator-findings-20260910-0900-flow-enforcement.md#OP-01` Read how: Independent verifier traces `tools/codex_thread.py:main` to the prompt delivered to `run_thread`, then exercises that same dispatch with a recording fake transport: complete canonical prefix and correct tuple, truncated prefix, changed source tuple, and a changed payload after preparation. Record started-call counts and diagnostics; the complete case must reach exactly one call and each invalid case zero. Native ciphertext is opaque evidence, never treated as a plaintext prompt.

Value at emission: Current protected dispatch has no complete-payload check; F-134 reached a native verifier with an incomplete prefix. Implementation-wave `_read_prompts` supplies the existing valid control but governs a different dispatch.

#### What to do

1. Use the existing full-prefix generator to construct the complete protected prompt from an exact ordered source tuple and mechanical envelope. The actual prompt delivered to the transport, including a prompt-file path if supported, is validated immediately before dispatch; a digest of that actual payload is retained in the existing launch record.
2. Extend the existing protected record reader to verify this dispatch binding for new records. Keep existing immutable native records readable; distinguish opaque runtime ciphertext from a plaintext payload and never claim to reconstruct it. Reuse the current same-host protected route and admitted-state collection, preserving fresh independent ownership.
3. Provide the generated-payload route for verification and outcome callers without manually transcribing the prefix. No supplied admission field may substitute for missing payload validation. Keep old CLI behavior for non-protected probes.

#### Scope

- Files: `tools/context_packet.py`, `tools/codex_thread.py`, `tools/launch_preconditions.py`, `tools/protected_runtime_record.py`, `tests/test_context_packet.py`, `tests/test_codex_thread.py`, `tests/test_launch_preconditions.py`, `tests/test_protected_runtime_record.py`, `references/runtime-execution.md`
- New files: none
- Dependencies: none

#### Definition of Done

- [ ] A complete correct tuple reaches exactly one recorded transport call; truncated prefix, wrong tuple, a changed file after preparation and missing payload binding reach zero.
- [ ] Existing same-host native admission and permitted delegated implementation still work; old immutable receipts stay readable without gaining new compliance claims.
- [ ] The actual first reviewer of this delivery uses the new payload constructor/validator and its launch evidence identifies the sent bytes.
- [ ] Scoped verification: `python3 -m unittest tests.test_context_packet tests.test_codex_thread tests.test_launch_preconditions tests.test_protected_runtime_record` passes with each new behavioral control demonstrated.
- [ ] After integration the permanent published full local gate block passes; corpus readers over changed carriers run there, including `tests.test_runtime_execution_contract`, `tests.test_skill_behaviour`, `tests.test_report_content_contract`, `tests.test_report_content_contract_2`, `tests.test_gate_reader_scope_contract` and `tests.test_falsifiable_card_contract`.

#### Edge cases

- A source tuple with duplicate, reordered or additional semantic inputs refuses with its named mismatch.
- A runtime-native encrypted message is reported as opaque and is never compared with or decoded into a forged plaintext prompt.

#### Test scenarios

- **Unit:** the valid control and each invalid case in What to do/Definition of Done produce the named distinct outcome; removing the operative validation makes the invalid control fail.
- **Integration:** exercise the actual public reader/dispatch/CLI over a disposable repository, retaining command, output, exit and source restoration. No existing user checkout is a mutation fixture.

#### Dependencies

- Blocked by: none
- Blocks: IMPL-2, IMPL-3, IMPL-4

### IMPL-2: Complete the existing closeout and progress route

**Source:** `docs/audits/operator-findings-20260910-0900-flow-enforcement.md#OP-02`
**Severity/Priority:** medium
**Workstream:** A — core flow and evidence
**Wave:** 2
**Reasoning tier:** high
**Test baseline:** `Ran 3502 tests in 329.8s across 57 modules (0 failed)`, `python3 tools/concurrent_test_run.py`, measured at `8c89bb72553a75066b3dbe1a1cd06d09256748a7`; modules: tests.test_wave_driver 39.9s, tests.test_round_close 28.3s, tests.test_lifecycle_gate_dispatch 33.1s, tests.test_continuous_mode_contract 3.6s.

#### Context

Deliver the exact source outcomes below using the existing modules in Scope. The source supplies the defect and boundary; the behavioral controls distinguish a real repair from wording-only agreement.

#### Reading at guide time

Source `docs/audits/operator-findings-20260910-0900-flow-enforcement.md#OP-02` Read how: Independent verifier uses a disposable repository and the shipped closeout/dispatcher/hook: ordinary source-only commit, successful admitted source commit, failing gate, staged-byte change after a passing gate, interrupted closeout resumed from Git, and completed-stage progress rendering. Record exit codes, before/after HEAD and derived progress. The unchanged valid route is the positive control; failed/stale cases must leave HEAD unchanged.

Value at emission: Ordinary hook ignores source-only paths; full progress rendering exists only in the round-28 session script. Gate/commit binding exists inside the dispatcher but the source-only ordinary route and full transition display are not connected to it.

The observation above is exercised through `tools/lifecycle_gate_dispatch.py` in this card's Scope.

#### What to do

1. Connect the existing ordered closeout operations rather than introduce another engine or state file: actual returned bytes, capture, collection, explicit gates, commit, and a derived complete progress display. Generate required argv from the existing launch/guide records where possible; never guess ownership or silently skip a required step.
2. Make the installed hook route this toolkit's source-only changes through the dispatcher's existing staged-byte-bound gate-and-commit operation. Do not impose the toolkit's source layout on a foreign project; the target's resolved gate policy and supplied path set govern foreign commits. Test source, documentation and foreign inputs.
3. Provide a shipped progress renderer from committed lifecycle artifacts, available to the existing progress-status and emitted after successful closeout/observation transitions. Preserve unavailable denominators and historical owed rows. Read both standalone and inline stable-cycle metadata through existing readers.
4. Resume derives completed work from Git and the same launch records. Exercise failure after each meaningful boundary; refuse stale gate/index or incomplete mandatory inputs before commit. Preserve complete card Test baseline in generated briefs instead of duplicating the baseline contract.

5. Make resumed budget accounting derive the spent attempt count from committed continuous ledger evidence when historical verification links are incomplete. Keep prior verdicts unavailable and never fabricate a predecessor or reset spent cost. The current guide and stable package tuple remain exact; next attempt is checked against the existing bound. Implement this in the existing phase oracle/driver, not in a second state file.

#### Scope

- Files: `tools/wave_driver.py`, `tools/round_close.py`, `tools/lifecycle_gate_dispatch.py`, `hooks/pre-commit`, `tests/test_wave_driver.py`, `tests/test_round_close.py`, `tests/test_lifecycle_gate_dispatch.py`, `references/continuous-mode.md`, `review-cycle/SKILL.md`, `progress-status/SKILL.md`, `tests/test_continuous_mode_contract.py`, `references/review-cycle-phase-contract.py`, `references/prototype-delivery-phase-machine.md`, `tests/test_review_cycle_phase_contract.py`
- New files: none
- Dependencies: none

#### Definition of Done

- [ ] A valid disposable source change closes through the shipped route, produces the expected commit/capture and prints derived progress.
- [ ] Ordinary source-only commits, failed gates and stage mutations after a pass cannot produce an admitted commit; the false-success path is tested through real hook/dispatcher execution.
- [ ] An interrupted closeout resumes without duplicate commits or records and with required capture plus collection refreshed before the next protected action.
- [ ] Progress displays current-guide completion separately from the Goal source outcome fraction and does not invent overall SUCCESS.
- [ ] Scoped verification: `python3 -m unittest tests.test_wave_driver tests.test_round_close tests.test_lifecycle_gate_dispatch tests.test_continuous_mode_contract` passes with each new behavioral control demonstrated.
- [ ] After integration the permanent published full local gate block passes; corpus readers over changed carriers run there, including `tests.test_runtime_execution_contract`, `tests.test_skill_behaviour`, `tests.test_report_content_contract`, `tests.test_report_content_contract_2`, `tests.test_gate_reader_scope_contract` and `tests.test_falsifiable_card_contract`.

- [ ] An incomplete historical ledger with a committed spent-round count resumes cost-only without importing a verification verdict; missing/stale/contradictory evidence refuses, and a spent bound prevents any launch.
- [ ] `python3 -m unittest tests.test_review_cycle_phase_contract` passes (baseline 29.7s from the same retained whole-tree run).

#### Edge cases

- A finished current guide with historical owed stages does not yield a complete cycle claim.
- A foreign dirty checkout is preserved; the route names the exact reason and a clean isolated continuation remains possible.

#### Test scenarios

- **Unit:** the valid control and each invalid case in What to do/Definition of Done produce the named distinct outcome; removing the operative validation makes the invalid control fail.
- **Integration:** exercise the actual public reader/dispatch/CLI over a disposable repository, retaining command, output, exit and source restoration. No existing user checkout is a mutation fixture.

#### Dependencies

- Blocked by: IMPL-1
- Blocks: IMPL-3, IMPL-4

### IMPL-3: Run the creation ownership reader on current guides

**Source:** `docs/audits/operator-findings-20260910-0900-flow-enforcement.md#OP-03`
**Severity/Priority:** medium
**Workstream:** A — core flow and evidence
**Wave:** 2
**Reasoning tier:** high
**Gate reader:** `tests/test_runtime_execution_contract.py`
**Test baseline:** `Ran 3502 tests in 329.8s across 57 modules (0 failed)`, `python3 tools/concurrent_test_run.py`, measured at `8c89bb72553a75066b3dbe1a1cd06d09256748a7`; modules: tests.test_runtime_execution_contract 241.5s.

#### Context

Deliver the exact source outcomes below using the existing modules in Scope. The source supplies the defect and boundary; the behavioral controls distinguish a real repair from wording-only agreement.

#### Reading at guide time

Source `docs/audits/operator-findings-20260910-0900-flow-enforcement.md#OP-03` Read how: Independent verifier stages a new guide in a disposable repository, retains a required creation in What to do and removes only that path from Scope and the agent line, then runs the existing staged runtime-contract reader. Restore both declarations and rerun. Also commit the malformed guide in the disposable history and prove the committed prospective sweep catches it; no production artifact is rewritten.

Value at emission: `card_required_new_path_defects` has ten synthetic/fixed-historical call sites and no current composed-scope caller, so its targeted reader can fail while the live guide sweep remains green.

The observation above is exercised through `tests/test_runtime_execution_contract.py` in this card's Scope.

#### What to do

1. Reuse the current staged-plus-committed guide subject derivation and card_required_new_path_defects. Enforce the rule on staged-new guides and committed additions after the rule boundary; preserve measured historical defects through the same self-invalidating boundary mechanism already used by the other guide readers.
2. Test the live gate path, not just the function: stage a new guide requiring a created path absent from both Scope and its agent line, and run the existing selected runtime reader; correcting both declarations must pass. Also cover a newly committed defective guide and a quoted creation that is not an instruction.
3. Do not hand-edit a tool-owned fixture. If this fixture is code-owned, use its existing recorder; if no baseline change is needed, leave it unchanged.

#### Scope

- Files: `tests/test_runtime_execution_contract.py`, `tests/fixtures/skill-behaviour/guide-plan-defect-baseline.json`
- New files: none
- Dependencies: none

#### Definition of Done

- [ ] The actual current-guide gate refuses the missing creation owner by card and path; restoring scope and agent ownership passes.
- [ ] The same defect is found after the disposable guide is committed and is never waived as a historical ceiling.
- [ ] A historical immutable boundary remains explicit and self-invalidating; newly introduced defects receive no ceiling.
- [ ] Scoped verification: `python3 -m unittest tests.test_runtime_execution_contract` passes with each new behavioral control demonstrated.
- [ ] After integration the permanent published full local gate block passes; corpus readers over changed carriers run there, including `tests.test_runtime_execution_contract`, `tests.test_skill_behaviour`, `tests.test_report_content_contract`, `tests.test_report_content_contract_2`, `tests.test_gate_reader_scope_contract` and `tests.test_falsifiable_card_contract`.

#### Edge cases

- A guide newly staged under either artifact root is included.
- Untracked, unstaged guides remain outside the index measurement and cannot make another staged guide pass.

#### Test scenarios

- **Unit:** the valid control and each invalid case in What to do/Definition of Done produce the named distinct outcome; removing the operative validation makes the invalid control fail.
- **Integration:** exercise the actual public reader/dispatch/CLI over a disposable repository, retaining command, output, exit and source restoration. No existing user checkout is a mutation fixture.

#### Dependencies

- Blocked by: IMPL-1, IMPL-2, IMPL-5
- Blocks: nothing

### IMPL-4: Bind real Karpathy and comment review evidence to the diff

**Source:** `docs/audits/operator-findings-20260910-0900-flow-enforcement.md#OP-04`
**Severity/Priority:** medium
**Workstream:** A — core flow and evidence
**Wave:** 2
**Reasoning tier:** high
**Gate reader:** `tests/test_report_content_contract.py`
**Test baseline:** `Ran 3502 tests in 329.8s across 57 modules (0 failed)`, `python3 tools/concurrent_test_run.py`, measured at `8c89bb72553a75066b3dbe1a1cd06d09256748a7`; modules: tests.test_review_evidence unmeasured, tests.test_tests_review_contract 4.3s, tests.test_skill_behaviour 71.1s, tests.test_report_content_contract 255.6s.

#### Context

Deliver the exact source outcomes below using the existing modules in Scope. The source supplies the defect and boundary; the behavioral controls distinguish a real repair from wording-only agreement.

#### Reading at guide time

Source `docs/audits/operator-findings-20260910-0900-flow-enforcement.md#OP-04` Read how: Independent verifier reads the final code-review evidence, recomputes its source/diff identity and comment distribution from Git, and checks the four judgments against the actual change. Remove measurements while leaving rule names, change a source blob, and substitute another diff's record; each altered review must refuse. A long legitimate why-comment must remain admissible with a recorded judgment.

Value at emission: Rule-placement tests and synthetic comment calculations pass; there is no reviewed-diff-bound record or admission check proving the real scan and semantic assessment ran.

The observation above is exercised through `tools/review_evidence.py` in this card's Scope.

#### What to do

1. Add one small stateless Git-backed measurement tool that emits the exact reviewed base/head and changed-source identities, actual comment/code and longest-block measurements, and repository medians/distribution. Read actual source blobs, handle paths safely, distinguish comment syntax from strings where the language parser supports it, and label approximations. A zero-code file has no ratio.
2. Define a compact report section or embedded record combining those machine-derived facts with specific human judgments for Think Before Coding, Simplicity First, Surgical Changes and Goal-Driven Execution. Each judgment cites the changed function/path and evidence or an explicit grounded non-applicability; a rule name or generic OK alone is insufficient. The reviewer decides semantics, the tool only validates identity/completeness.
3. Require the evidence on newly emitted applicable implementation/review/verification records through the existing report gate. Recompute binding and reject absent measurements, stale blobs, unrelated copied diffs and truncated decisions while leaving legacy reports immutable. Keep rollout prospective and classify roles structurally.
4. Use the measured relative comment lens to review this actual delivery: retain legitimate why-comments with a stated judgment and identify redundant what-comments with a concrete removal or extraction decision. Publish the real final record in the implementation and independent review artifacts; do not impose a global quota or add filler rationale.

#### Scope

- Files: `tools/review_evidence.py`, `tests/test_review_evidence.py`, `references/review-areas.md`, `references/worker-execution-protocol.md`, `start-impl/SKILL.md`, `latest-changes-review/SKILL.md`, `extended-code-review/SKILL.md`, `impl-verify/SKILL.md`, `tests/test_tests_review_contract.py`, `tests/test_skill_behaviour.py`, `tests/test_report_content_contract.py`
- New files: `tools/review_evidence.py`, `tests/test_review_evidence.py`
- Dependencies: none

#### Definition of Done

- [ ] The generated real-diff measurement can be recomputed byte-for-byte from its Git inputs and is included in this delivery's actual review evidence.
- [ ] Removing measurements while retaining all rule prose, changing a source blob and copying another diff's record each refuse through the report gate.
- [ ] A long legitimate rationale comment is accepted with its semantic judgment; a string containing comment-like text is not falsely counted by a supported syntax reader.
- [ ] The four decisions assess the actual change and its tests; evidence does not claim that a structural validator proves semantic correctness.
- [ ] Scoped verification: `python3 -m unittest tests.test_review_evidence tests.test_tests_review_contract tests.test_skill_behaviour tests.test_report_content_contract` passes with each new behavioral control demonstrated.
- [ ] After integration the permanent published full local gate block passes; corpus readers over changed carriers run there, including `tests.test_runtime_execution_contract`, `tests.test_skill_behaviour`, `tests.test_report_content_contract`, `tests.test_report_content_contract_2`, `tests.test_gate_reader_scope_contract` and `tests.test_falsifiable_card_contract`.

#### Edge cases

- Empty code diffs and pure documentation changes carry an explicit applicable-role decision without fabricated scan numbers.
- Renames, deleted files, zero-code files, missing refs and mixed-language files are either measured correctly or explicitly refused/labeled; paths never become shell syntax.

#### Test scenarios

- **Unit:** the valid control and each invalid case in What to do/Definition of Done produce the named distinct outcome; removing the operative validation makes the invalid control fail.
- **Integration:** exercise the actual public reader/dispatch/CLI over a disposable repository, retaining command, output, exit and source restoration. No existing user checkout is a mutation fixture.

#### Dependencies

- Blocked by: IMPL-1, IMPL-2
- Blocks: nothing

### IMPL-5: Admit and score real Node tests in managed probes

**Source:** `docs/impl-guides/operator-findings-20260830-1244-learning-ingest-impl-guide-20260830-1406-verify-report-20260830-2318-iv-guide-20260831-0002-verify-report-20260831-2049-iv-guide-20260831-2118-verify-report-20260831-2339.md#IV-01`, `docs/impl-guides/operator-findings-20260830-1244-learning-ingest-impl-guide-20260830-1406-verify-report-20260830-2318-iv-guide-20260831-0002-verify-report-20260831-2049-iv-guide-20260831-2118-verify-report-20260831-2339.md#IV-03`
**Severity/Priority:** medium
**Workstream:** E — Admit and score real Node tests in managed probes
**Wave:** 1
**Reasoning tier:** high
**Test baseline:** `Ran 3502 tests in 329.8s across 57 modules (0 failed)`, `python3 tools/concurrent_test_run.py`, measured at `8c89bb72553a75066b3dbe1a1cd06d09256748a7`; modules: tests.test_probe_runner 42.9s, tests.test_scratch_workspace_contract 192.2s, tests.test_managed_probe_entrypoint_contract 211.8s.

#### Context

Deliver the exact source outcomes below using the existing modules in Scope. The source supplies the defect and boundary; the behavioral controls distinguish a real repair from wording-only agreement.

#### Reading at guide time

Source `docs/impl-guides/operator-findings-20260830-1244-learning-ingest-impl-guide-20260830-1406-verify-report-20260830-2318-iv-guide-20260831-0002-verify-report-20260831-2049-iv-guide-20260831-2118-verify-report-20260831-2339.md#IV-01` Read how: From the repository root, with the pinned venv first on `PATH` and `PYTHONPATH` unset, write `probe-specs-iv01/node-real.json` containing `{"probes":[{"probe_id":"PROBE-NODE-REAL","target_path":"design-prototype/tools/quality/run-node-tests.js","payload_old":"const NODE_TEST_BUDGET_MS = 1_200_000;","payload_new":"const NODE_TEST_BUDGET_MS = 3_000;","command":"node --test design-prototype/tools/test/quality/executable-quality.test.js","predicted_reddened_tests":["the outer Node test bound fails by name and escalates to a process-group SIGKILL"]}]}`, then run `python3 ./references/scratch_workspace.py run-probes --repo . --ref $(git rev-parse HEAD) --owner verifier:iv01-check --spec probe-specs-iv01/node-real.json --max-live-owners 1 --max-managed-bytes 2000000000 --min-free-bytes 5000000000 --json; echo "status=$?"` — invoking the **target checkout's own** `references/scratch_workspace.py`, never an absolute path into another toolkit — record the printed `admission.refusal_reason`, `allocation_attempted` and status, then delete `probe-specs-iv01/`.

Value at emission: `status=1`, `allocation_attempted: false`, `refusal_reason` = `estimate-unavailable:invalid probe semantics before allocation: PROBE-NODE-REAL: predicted-test-unknown: the outer Node test bound fails by name and escalates to a process-group SIGKILL names no test this repository declares — no Python ``test_*`` method under tests/ and no ``node:test`` title in a file ``node --test`` collects; the prediction describes code that has since been revised`; nothing was allocated

Source `docs/impl-guides/operator-findings-20260830-1244-learning-ingest-impl-guide-20260830-1406-verify-report-20260830-2318-iv-guide-20260831-0002-verify-report-20260831-2049-iv-guide-20260831-2118-verify-report-20260831-2339.md#IV-03` Read how: From the repository root, with the pinned venv first on `PATH` and Node 22 on `PATH`, run `node --test design-prototype/tools/test/review-pages/usecase-contract-metadata.test.js > /tmp/iv03-node.log 2>&1; echo "node status=$?"`, then with `PYTHONPATH=tools` run `python3 -c "import pathlib, probe_runner as m; out=pathlib.Path('/tmp/iv03-node.log').read_text(encoding='utf-8'); print('reported_test_count=', m.reported_test_count(out)); print('failing_test_identities=', sorted(m.failing_test_identities(out))); print('uncollected_reason=', m.uncollected_reason(out))"` and record all three printed values, then delete `/tmp/iv03-node.log`.

Value at emission: `node status=0` with `# tests 1`, `# pass 1`, `# fail 0`; `reported_test_count= None`; `failing_test_identities= []`; `uncollected_reason=` the `Ran N tests` message, i.e. a real green Node run is read as a suite that never ran

Current portable reading, executed 2026-09-10: write a temporary `.test.cjs` containing `const { test } = require('node:test'); const assert = require('node:assert/strict'); test('real portable title', () => assert.equal(1, 1));`; run `node --test --test-reporter=tap <temporary>/baseline.test.cjs` and pass its captured stdout to `tools.probe_runner.reported_test_count`, `failing_test_identities` and `uncollected_reason`. Temporary files are removed by the context manager.

Value at guide time: Node exit 0, TAP `# tests 1`, `# pass 1`, `# fail 0`; `reported_test_count=None`, `failing_test_identities=[]`; `uncollected_reason` says no `Ran N tests` line. Raw stdout is retained in `/private/tmp/plumbrule-r29-20260910/node-baseline.json`. The target is the same toolkit readers with a real disposable Node source, not the extracted product.

#### What to do

1. Use tools.probe_runner.is_node_test_path in the virtual pre-allocation inventory so real Node test titles reach admission alongside Python tests. Preserve unknown-title refusal and do not depend on the extracted design-prototype checkout.
2. Teach the output readers Node TAP counts and failure identities while retaining unittest behavior. Handle actual node --test TAP including nested subtests, suite wrapper failures, skipped/todo tests, duplicate titles and malformed or missing summaries; ambiguous output must not produce a false match.
3. Run a tiny disposable foreign Node project through the real managed baseline/mutation/reset/restore route. The spec names a title that the same temporary project actually declares. Preserve the foreign source tree and Git state.

#### Scope

- Files: `references/scratch_workspace.py`, `tools/probe_runner.py`, `tests/test_probe_runner.py`, `tests/test_scratch_workspace_contract.py`, `tests/test_managed_probe_entrypoint_contract.py`
- New files: none
- Dependencies: none

#### Definition of Done

- [ ] A declared Node title passes pre-allocation admission and an undeclared title refuses.
- [ ] Real green and failing Node TAP are scored and the managed probe reaches match or mismatch instead of baseline-uncollected for recognized complete output.
- [ ] Existing Python probe behavior passes unchanged, malformed/incomplete output refuses, and both successful and interrupted foreign probes leave source bytes and Git state unchanged.
- [ ] Scoped verification: `python3 -m unittest tests.test_probe_runner tests.test_scratch_workspace_contract tests.test_managed_probe_entrypoint_contract` passes with each new behavioral control demonstrated.
- [ ] After integration the permanent published full local gate block passes; corpus readers over changed carriers run there, including `tests.test_runtime_execution_contract`, `tests.test_skill_behaviour`, `tests.test_report_content_contract`, `tests.test_report_content_contract_2`, `tests.test_gate_reader_scope_contract` and `tests.test_falsifiable_card_contract`.

#### Edge cases

- A Node project without package.json can execute an explicit node --test command when no package install is required.
- Nested child failures use a stable identity compatible with the enumerator and do not confuse duplicate bare titles with unique tests.

#### Test scenarios

- **Unit:** the valid control and each invalid case in What to do/Definition of Done produce the named distinct outcome; removing the operative validation makes the invalid control fail.
- **Integration:** exercise the actual public reader/dispatch/CLI over a disposable repository, retaining command, output, exit and source restoration. No existing user checkout is a mutation fixture.

#### Dependencies

- Blocked by: none
- Blocks: IMPL-3

### IMPL-6: Validate memory provenance and return bounded current retrieval

**Source:** `docs/audits/vault-review-report-v1.md#VAULT-04`, `docs/audits/vault-review-report-v1.md#VAULT-05`, `docs/audits/vault-review-report-v1.md#VAULT-08`
**Severity/Priority:** critical
**Workstream:** F — Validate memory provenance and return bounded current retrieval
**Wave:** 1
**Reasoning tier:** high
**Test baseline:** `Ran 3502 tests in 329.8s across 57 modules (0 failed)`, `python3 tools/concurrent_test_run.py`, measured at `8c89bb72553a75066b3dbe1a1cd06d09256748a7`; modules: tests.test_brain_memory_contract 108.8s, tests.test_brain_memory_setup_contract 16.2s, tests.test_memory_curate_terminal_gate 1.8s, tests.test_dependency_contract 7.3s.

#### Context

Deliver the exact source outcomes below using the existing modules in Scope. The source supplies the defect and boundary; the behavioral controls distinguish a real repair from wording-only agreement.

#### Reading at guide time

Source `docs/audits/vault-review-report-v1.md#VAULT-04` Read how: `wc -c AI/Sessions/__index.md`; compare `notes:` with session files; derive inbound `supersedes`; inspect Current State frontmatter

Value at emission: 213,573 B; 27-note lag; no reverse status; 28-day snapshot lag at audit time

Source `docs/audits/vault-review-report-v1.md#VAULT-05` Read how: parse every frontmatter with a YAML parser; resolve declared local reports and Git refs

Value at emission: 8 YAML failures; at least 1 confirmed D6 false-state correction; no provenance resolver

Source `docs/audits/vault-review-report-v1.md#VAULT-08` Read how: fixed query suite plus cohort report over receipts with genuine prior-memory use

Value at emission: no benchmark/effect metric; 257 prior-session citations; 183 lessons; 200 blind alleys; 209 overdue `review_after` markers

Current read-only reading: parse frontmatter in `/Users/botmateusz/workspaces/obsidian/brain/AI/Sessions/*.md` with `yaml.safe_load`, retain filenames and parse exceptions, and inspect `brain-memory/setup/doctor.sh` for local Git/report resolution. Value at guide time: 545 frontmatter-bearing files, 12 actual session notes with YAML errors; the doctor is regex-based and has no local Git/report resolver. Exact filenames and errors are retained in `/private/tmp/plumbrule-readiness-20260910/vault-yaml-reading.json`. Historical error counts are not a claim that a prospective validator fixes past bytes.

#### What to do

1. Replace the doctor's YAML-shaped regex acceptance with a real YAML parser and validate session field types, duplicate keys and local repository/report/commit provenance. Install/resolve the parser through the existing portable runtime setup, not a global pip install; make unavailable repository evidence explicitly unresolved, never verified.
2. Provide a bounded fresh projection/retrieval route using existing session files as the authority: reverse supersession, unresolved provenance and stale index status are visible; query/token or result limits prevent loading the whole index by default. No new authoritative registry or cache.
3. Add optional reused_refs and reuse_effect only for actual prior-memory use, and a small fixed benchmark over real-shaped temporary receipts that measures retrieval freshness, supersession safety and evidence-backed reuse. Do not require filler on every note.
4. Validate against the local vault read-only and report exact historical YAML/provenance errors. Preserve original receipts and all vault manifests; any later corrective receipt is an explicit append-only correction, not a silent rewrite. Regenerate global blocks only through setup if the generator changes.

#### Scope

- Files: `brain-memory/setup/doctor.sh`, `brain-memory/setup/setup.sh`, `brain-memory/setup/session_quality.py`, `brain-memory/SKILL.md`, `memory-curate/SKILL.md`, `references/memory-schema.md`, `tests/test_brain_memory_contract.py`, `tests/test_brain_memory_setup_contract.py`, `tests/test_memory_curate_terminal_gate.py`, `tests/test_dependency_contract.py`, `pyproject.toml`, `brain-memory/setup/lib.sh`, `brain-memory/setup/README.md`
- New files: `brain-memory/setup/session_quality.py`
- Dependencies: PyYAML, resolved through the portable runtime setup; preserve project runtime dependency policy unless the actual production import requires an explicitly tested adjustment.

#### Definition of Done

- [ ] Valid block and flow YAML parse, malformed YAML and duplicate keys refuse, and unresolved/missing local reports or commits cannot impersonate verified delivery.
- [ ] Bounded retrieval excludes superseded answers from the active answer set, labels unavailable evidence and reports index drift without a full-index startup read.
- [ ] The fixed benchmark distinguishes stale/superseded/unresolved receipts from current supported answers, and optional reuse evidence is checked without making absence an error.
- [ ] The real-vault read-only result states current invalid notes and unresolved evidence without changing historical content or claiming it was repaired.
- [ ] Scoped verification: `python3 -m unittest tests.test_brain_memory_contract tests.test_brain_memory_setup_contract tests.test_memory_curate_terminal_gate tests.test_dependency_contract` passes with each new behavioral control demonstrated.
- [ ] After integration the permanent published full local gate block passes; corpus readers over changed carriers run there, including `tests.test_runtime_execution_contract`, `tests.test_skill_behaviour`, `tests.test_report_content_contract`, `tests.test_report_content_contract_2`, `tests.test_gate_reader_scope_contract` and `tests.test_falsifiable_card_contract`.

#### Edge cases

- A vault or repository unavailable on this host is named separately from malformed YAML or an invalid Git object.
- A malicious YAML constructor, path traversal or shell-looking ref is treated as data and cannot execute code or escape the declared repository.

#### Test scenarios

- **Unit:** the valid control and each invalid case in What to do/Definition of Done produce the named distinct outcome; removing the operative validation makes the invalid control fail.
- **Integration:** exercise the actual public reader/dispatch/CLI over a disposable repository, retaining command, output, exit and source restoration. No existing user checkout is a mutation fixture.

#### Dependencies

- Blocked by: none
- Blocks: nothing

## Execution plan

Resolve runtime and workspace from `references/runtime-execution.md`. The current live catalogue admits high/default as Sol/ultra. The Python import graph makes the four core cards one strongly connected ownership component: phase tests import skill behavior, skill behavior imports wave_driver, launch tests import round_close, and runtime readers consume these tools. One owner implements IMPL-1 through IMPL-4 sequentially; this introduces no tier uplift, since all are high. Node and memory are disjoint and run first, then the core owner reads their integrated bytes. Each writer has an isolated exact-base checkout; the orchestrator commits.

### Guide execution wave 1 (parallel)

- **Agent 5 — Workstream E — Admit and score real Node tests in managed probes** — IMPL-5 — files: `references/scratch_workspace.py`, `tools/probe_runner.py`, `tests/test_probe_runner.py`, `tests/test_scratch_workspace_contract.py`, `tests/test_managed_probe_entrypoint_contract.py` — complexity: L — reasoning: high
- **Agent 6 — Workstream F — Validate memory provenance and return bounded current retrieval** — IMPL-6 — files: `brain-memory/setup/doctor.sh`, `brain-memory/setup/setup.sh`, `brain-memory/setup/session_quality.py`, `brain-memory/SKILL.md`, `memory-curate/SKILL.md`, `references/memory-schema.md`, `tests/test_brain_memory_contract.py`, `tests/test_brain_memory_setup_contract.py`, `tests/test_memory_curate_terminal_gate.py`, `tests/test_dependency_contract.py`, `pyproject.toml`, `brain-memory/setup/lib.sh`, `brain-memory/setup/README.md` — complexity: L — reasoning: high

### Guide execution wave 2 (sequential)

- **Agent 1 — Workstream A — core flow and evidence** — IMPL-1, IMPL-2, IMPL-3, IMPL-4 — files: `tools/context_packet.py`, `tools/codex_thread.py`, `tools/launch_preconditions.py`, `tools/protected_runtime_record.py`, `tests/test_context_packet.py`, `tests/test_codex_thread.py`, `tests/test_launch_preconditions.py`, `tests/test_protected_runtime_record.py`, `references/runtime-execution.md`, `tools/wave_driver.py`, `tools/round_close.py`, `tools/lifecycle_gate_dispatch.py`, `hooks/pre-commit`, `tests/test_wave_driver.py`, `tests/test_round_close.py`, `tests/test_lifecycle_gate_dispatch.py`, `references/continuous-mode.md`, `review-cycle/SKILL.md`, `progress-status/SKILL.md`, `tests/test_continuous_mode_contract.py`, `references/review-cycle-phase-contract.py`, `references/prototype-delivery-phase-machine.md`, `tests/test_review_cycle_phase_contract.py`, `tests/test_runtime_execution_contract.py`, `tests/fixtures/skill-behaviour/guide-plan-defect-baseline.json`, `tools/review_evidence.py`, `tests/test_review_evidence.py`, `references/review-areas.md`, `references/worker-execution-protocol.md`, `start-impl/SKILL.md`, `latest-changes-review/SKILL.md`, `extended-code-review/SKILL.md`, `impl-verify/SKILL.md`, `tests/test_tests_review_contract.py`, `tests/test_skill_behaviour.py`, `tests/test_report_content_contract.py` — complexity: L — reasoning: high

### Guide execution wave 3 (sequential) — Integration

- Orchestrator: run tool-owned context rerecord if needed, preserve real writer/integration evidence, run the full release block, retain actual review judgments and measurements, then capture and collect before fresh independent verification and outcome.

| Guide execution wave | Agents | Cards | Complexity | Reasoning | Start profile | Dependencies | Target repository | Fast lane | Wave lane | Full lane |
|---|---|---|---|---|---|---|---|---|---|---|
| 1 | 2 | 2 | L | high | default | none | `/Users/botmateusz/workspaces/claude/claude-skills` | `full — references/gate-depth.md admits no gate point below full` | `full — references/gate-depth.md admits no gate point below full` | `python3 tools/concurrent_test_run.py` |
| 2 | 1 | 4 | L | high | default | wave 1 | `/Users/botmateusz/workspaces/claude/claude-skills` | `full — references/gate-depth.md admits no gate point below full` | `full — references/gate-depth.md admits no gate point below full` | `python3 tools/concurrent_test_run.py` |
| 3 | 1 | integration | L | high | default | wave 2 | `/Users/botmateusz/workspaces/claude/claude-skills` | `full — references/gate-depth.md admits no gate point below full` | `full — references/gate-depth.md admits no gate point below full` | `python3 tools/concurrent_test_run.py` |

## Handoff
- Source: `docs/audits/operator-findings-20260910-0900-flow-enforcement.md`, `docs/impl-guides/operator-findings-20260830-1244-learning-ingest-impl-guide-20260830-1406-verify-report-20260830-2318-iv-guide-20260831-0002-verify-report-20260831-2049-iv-guide-20260831-2118-verify-report-20260831-2339.md`, `docs/audits/vault-review-report-v1.md`
- Scope: `docs/audits/operator-findings-20260910-0900-flow-enforcement.md#OP-01`, `docs/audits/operator-findings-20260910-0900-flow-enforcement.md#OP-02`, `docs/audits/operator-findings-20260910-0900-flow-enforcement.md#OP-03`, `docs/audits/operator-findings-20260910-0900-flow-enforcement.md#OP-04`, `docs/impl-guides/operator-findings-20260830-1244-learning-ingest-impl-guide-20260830-1406-verify-report-20260830-2318-iv-guide-20260831-0002-verify-report-20260831-2049-iv-guide-20260831-2118-verify-report-20260831-2339.md#IV-01`, `docs/impl-guides/operator-findings-20260830-1244-learning-ingest-impl-guide-20260830-1406-verify-report-20260830-2318-iv-guide-20260831-0002-verify-report-20260831-2049-iv-guide-20260831-2118-verify-report-20260831-2339.md#IV-03`, `docs/audits/vault-review-report-v1.md#VAULT-04`, `docs/audits/vault-review-report-v1.md#VAULT-05`, `docs/audits/vault-review-report-v1.md#VAULT-08`
- State: `planned`
- Evidence: new source committed at `0481a00ebf4a42a69c59b11e3a8afd7d19483000`; current Node and memory readings retained above; complete suite baseline from the independent round-28 verifier.
- Next: `/start-impl docs/impl-guides/round-29-flow-enforcement-impl-guide-20260910-0910.md` within the existing cycle.
