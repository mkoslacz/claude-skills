# Implementation Report — operator-findings-20261209-2105-b8-luna-sandbox-and-cycle-fixes-impl-guide-20261209-2225.md

**Source:** `docs/impl-guides/operator-findings-20261209-2105-b8-luna-sandbox-and-cycle-fixes-impl-guide-20261209-2225.md`, `none`
**Delivery round:** 1 of 5

## Summary

- **Source guide:** `docs/impl-guides/operator-findings-20261209-2105-b8-luna-sandbox-and-cycle-fixes-impl-guide-20261209-2225.md`
- **Source report:** `docs/audits/operator-findings-20261209-2105-b8-luna-sandbox-and-cycle-fixes.md`
- **Goal doc:** `docs/impl-guides/operator-findings-20261209-2105-b8-luna-sandbox-and-cycle-fixes-impl-guide-20261209-2225-goal.md`
- **First guide:** `docs/impl-guides/operator-findings-20261209-2105-b8-luna-sandbox-and-cycle-fixes-impl-guide-20261209-2225.md`
- **Parent cycle:** `docs/impl-guides/review-cycle-delivery-20261209-2225.md`
- **Severity floor:** low
- **Start profile:** default
- **Invocation mode:** initial/full
- **Verification feedback:** `none — initial/full attempt`
- **Previous verification-chain head:** `none`
- **Newest prior implementation evidence:** `none — initial/full attempt`
- **Attempted card subset:** `docs/impl-guides/operator-findings-20261209-2105-b8-luna-sandbox-and-cycle-fixes-impl-guide-20261209-2225.md#IMPL-1`, `docs/impl-guides/operator-findings-20261209-2105-b8-luna-sandbox-and-cycle-fixes-impl-guide-20261209-2225.md#IMPL-2`, `docs/impl-guides/operator-findings-20261209-2105-b8-luna-sandbox-and-cycle-fixes-impl-guide-20261209-2225.md#IMPL-3`, `docs/impl-guides/operator-findings-20261209-2105-b8-luna-sandbox-and-cycle-fixes-impl-guide-20261209-2225.md#IMPL-4`, `docs/impl-guides/operator-findings-20261209-2105-b8-luna-sandbox-and-cycle-fixes-impl-guide-20261209-2225.md#IMPL-5`, `docs/impl-guides/operator-findings-20261209-2105-b8-luna-sandbox-and-cycle-fixes-impl-guide-20261209-2225.md#IMPL-6`, `docs/impl-guides/operator-findings-20261209-2105-b8-luna-sandbox-and-cycle-fixes-impl-guide-20261209-2225.md#IMPL-7`
- **Worker terminal receipts:** Seven canonical worker-terminal-receipt-v1 receipts, one per card-carrying worker, copied verbatim as compact sorted-key JSON from the `receipts` of `b8-w1/collect.json`, `b8-w2/collect.json` and `b8-w3/collect.json` under the wave run directory (SHA-256 3077ba3449e4e24a14606f50b480ca88f8dea2393b322fd611999022f1c9c80a, fea9a3ad175282b74d20f8da8bc9486d3846bea2384c18b71d5f40313bca4b24 and e449be317cc9944d0837d139f84a991d54fb8c501406f136223a8c0669b0e7a1, re-hashed by this author): receipt 1 (b8-w1, Agent 1, IMPL-1) {"actual_changed_paths":["references/implementation-report-authorship.md","tests/test_delegated_pipeline_integrity.py","tests/test_delegated_routing.py","tests/test_direct_runner_e2e.py","tests/test_tier_honouring.py","tests/test_wave_driver.py","tests/test_wave_driver_2.py","tests/test_workflow_codex.py","tools/delegated_routing.py","tools/wave_driver.py","tools/workflow_codex.py"],"cards":["IMPL-1"],"collector_status":"normal","expected_base":"a24ecb547ee4cf0626760f2be4e7a8836b71ee2c","final_head":"280a9e00739bc938712acc419f0602deec255153","owner":"a300e6feada576b36","schema":"worker-terminal-receipt-v1","terminal_state":"complete","workspace_closeout":"clean"} receipt 2 (b8-w2, Agent 2, IMPL-2) {"actual_changed_paths":["tests/test_writer_checks.py","tools/writer_checks.py"],"cards":["IMPL-2"],"collector_status":"normal","expected_base":"309585a8795ec43ef71747de6aaf219e374807eb","final_head":"f9749a685e2102c5ac9ffbf4074064cf8a070fbb","owner":"01a25d01-33ce-70f1-aeef-dcdd5772d631","schema":"worker-terminal-receipt-v1","terminal_state":"complete","workspace_closeout":"clean"} receipt 3 (b8-w2, Agent 3, IMPL-4) {"actual_changed_paths":["references/finding_guard.py","tests/test_finding_guard.py","tests/test_lifecycle_gate_dispatch.py"],"cards":["IMPL-4"],"collector_status":"normal","expected_base":"309585a8795ec43ef71747de6aaf219e374807eb","final_head":"fc1408197dc1e46b290358509db48110cb80eef9","owner":"01a25d01-3420-77b0-9dd6-ba9599f39b8f","schema":"worker-terminal-receipt-v1","terminal_state":"complete","workspace_closeout":"clean"} receipt 4 (b8-w2, Agent 4, IMPL-5) {"actual_changed_paths":["tests/test_wave_driver.py","tests/test_wave_driver_routes.py","tools/wave_driver.py"],"cards":["IMPL-5"],"collector_status":"normal","expected_base":"309585a8795ec43ef71747de6aaf219e374807eb","final_head":"4d50f5718d241862665d9740616f9283a09a0532","owner":"01a25d01-346f-7352-99b6-2eaf28b6ab24","schema":"worker-terminal-receipt-v1","terminal_state":"complete","workspace_closeout":"clean"} receipt 5 (b8-w2, Agent 5, IMPL-6) {"actual_changed_paths":["tests/test_lightweight_contract.py","tests/test_review_facts.py","tools/review_facts.py"],"cards":["IMPL-6"],"collector_status":"normal","expected_base":"309585a8795ec43ef71747de6aaf219e374807eb","final_head":"b07f96a1c30576878d7e22c1401c5ce5a23e2fa4","owner":"01a25d01-34ad-7583-8d65-3fdce11ba632","schema":"worker-terminal-receipt-v1","terminal_state":"complete","workspace_closeout":"clean"} receipt 6 (b8-w3, Agent 6, IMPL-3) {"actual_changed_paths":["references/finding_guard.py","tests/test_falsifiable_card_contract.py","tests/test_finding_guard.py","tests/test_report_preflight.py","tools/report_preflight.py"],"cards":["IMPL-3"],"collector_status":"normal","expected_base":"94ebcd292e723c40d844a1b68ae935fb70836e65","final_head":"347ecd501aed020c645a154e66364b37c1d626a5","owner":"01a25d2d-6148-7593-bad0-2ecc218c390c","schema":"worker-terminal-receipt-v1","terminal_state":"complete","workspace_closeout":"clean"} receipt 7 (b8-w3, Agent 7, IMPL-7) {"actual_changed_paths":["references/runtime-execution.md","tests/test_delegated_routing.py","tests/test_implementation_authorship.py","tests/test_launch_preconditions.py","tests/test_runtime_execution_contract.py","tests/test_wave_driver.py","tests/test_workflow_codex.py"],"cards":["IMPL-7"],"collector_status":"normal","expected_base":"94ebcd292e723c40d844a1b68ae935fb70836e65","final_head":"68d341ff3c9994a297847c0b7b4fd69ac434a6e6","owner":"01a25d2d-61af-75d1-804e-7e403f21cf17","schema":"worker-terminal-receipt-v1","terminal_state":"complete","workspace_closeout":"clean"}. Each integration owner (orchestrator:integration-w1-280a9e00739b, orchestrator:integration-w2-8d7b9a9722b8, orchestrator:integration-w3-38ebff4361b7) and the operator-act owners (orchestrator:operator-act-94ebcd292e723c40d844a1b68ae935fb70836e65 and orchestrator:launch-verify-gap-1) carries its own cardless receipt in the same collections (`terminal_state` complete, `workspace_closeout` clean).
- **Integration writer:** Each wave was integrated by the `integrate` step of `close-round` (`round_close.py integrate --root /Users/botmateusz/workspaces/claude/claude-skills-b8`), whose capture necessarily follows the commit it describes: wave 1 `--base a24ecb547ee4cf0626760f2be4e7a8836b71ee2c --wave 1 --writer 280a9e00739bc938712acc419f0602deec255153 --capture-base a24ecb547ee4cf0626760f2be4e7a8836b71ee2c`, owner `orchestrator:integration-w1-280a9e00739b`, observed head 280a9e00739bc938712acc419f0602deec255153, committed true, terminal_state complete, workspace_closeout retained-clean, captured 2026-12-09T22:40:24Z; wave 2 `--base 309585a8795ec43ef71747de6aaf219e374807eb --wave 2` with the five `--writer` heads 5a7e6c31, fc140819, b07f96a1, f9749a68 and 4d50f571 and `--capture-base 309585a8795ec43ef71747de6aaf219e374807eb`, owner `orchestrator:integration-w2-8d7b9a9722b8`, observed head 8d7b9a9722b82d1c97fbe3451860594d1faf3bf6, captured 2026-12-09T23:27:53Z; wave 3 `--base 94ebcd292e723c40d844a1b68ae935fb70836e65 --wave 3 --writer 347ecd501aed020c645a154e66364b37c1d626a5 --writer 68d341ff3c9994a297847c0b7b4fd69ac434a6e6 --integration-path references/runtime-execution.md --capture-base 94ebcd292e723c40d844a1b68ae935fb70836e65`, then the `context` step (`context_budget_rerecord.py apply --advance-provenance`) and a second integrate that committed `CLAUDE.md`, `tests/fixtures/skill-behaviour/context-budget.json` and `tests/test_skill_behaviour.py`, owner `orchestrator:integration-w3-38ebff4361b7`, observed head 38ebff4361b7d779d2f2cd34302769d198b1d824, captured 2026-12-10T00:32:47Z (capture file SHA-256 07c63b4d21997c59fc1aaadc7f5395c9580e2bcf5d3ad9e39b2567499a3d3cbe). Three earlier wave 3 captures are retained beside the live one as superseded by the repair and the re-record passes (`capture-integration.superseded-6a9a3e480941-20261210-002038-425190.json`, `capture-integration.superseded-680b2dbb1866-20261210-003245-218063.json` and `capture-integration.superseded-38ebff4361b7-20261210-003247-754282.json`). The operator-act capture `orchestrator:operator-act-94ebcd292e723c40d844a1b68ae935fb70836e65` covers the cycle ledger `docs/cycle-state/review-cycle-delivery-20261209-2225-ledger-20261209-2318.md` between waves 2 and 3. The report commit and the verifier launch need their own captures (`--capture-owner orchestrator:report`).
- **Ownership result:** `worker_terminal_record.py` (close step `gate`, `--workspace-mode isolated`, exit 0 in each of the three closes) validated, per wave, each card-carrying worker's owned paths and the integration owner's union against the NUL-safe changed-path inventory: wave 1 Agent 1 (IMPL-1; 11 owned paths, union 11); wave 2 Agents 2 to 5 (IMPL-2, IMPL-4, IMPL-5, IMPL-6; 11 paths in the union, each worker inside its own set); wave 3 Agents 6 and 7 (IMPL-3, IMPL-7; the writers' union is 12 paths, and the integration owner's 15 add the three context re-record paths `CLAUDE.md`, `tests/fixtures/skill-behaviour/context-budget.json` and `tests/test_skill_behaviour.py`, with `references/runtime-execution.md` declared as an integration path for the repair). The global changed-path union equals the union of the per-worker sets in every wave and no worker changed a path outside its Scope. Workspace attribution is isolated: one detached writer worktree per agent at the wave's reservation commit, reclaimed after integration (the three run directories' `worktrees` hold 0 entries; `git worktree list` in the toolkit checkout shows no `b8-w*` entry).
- **Wave gate exit status:** wave 1: 0 (marker present, log 37574B); wave 2: 0 (marker present, log 39038B); wave 3: 0 (marker present, log 18163B)
- **Installation:** `not applicable` — install.sh was not run and none was owed: no skill directory was added or renamed (`git diff --name-status a24ecb547ee4cf0626760f2be4e7a8836b71ee2c 38ebff4361b7d779d2f2cd34302769d198b1d824` lists no `SKILL.md`), and the guide (B-08) keeps `./install.sh`, merge and push with the operator
- **Result commit:** `38ebff4361b7d779d2f2cd34302769d198b1d824`
- **Toolkit version:** 16.12.82
- **Runtime and workspace mode:** claude-code orchestrator, session 795bbf36-1405-43f3-bbff-e11825158c9d (the executor act X-11's cycle invocation; its own model and effort were not read by this author), in the linked worktree /Users/botmateusz/workspaces/claude/claude-skills-b8 on branch claude/b8-luna-sandbox-and-cycle-fixes-20261209. Wave 1 is native: one Workflow agent (`wf_a49bb339-c02`, `Workflow.agent`, args `launchedAt`). Waves 2 and 3 are delegated through the two-stage direct runner (`"runner": "direct"`, `launcher_model: direct-runner`): `workflow_codex.py run-wave` started the Codex executors as background shell commands, then the rendered `launch.workflow.js` ran the Claude integrator and `fix` stages (`wf_8d5e77bd-078` wave 2, `wf_cf082d15-f49` wave 3). Workspace mode isolated, one detached worktree per agent under each run directory, reclaimed after integration. This report's author is one Claude Code agent launched as the report-kit signer (route `claude-sonnet-5-5` at `high`, `signer-route.json`).
- **Reasoning tier applied:** Agent 1 (IMPL-1): tier high, profile default, `claude-opus-5-5` at `high` (`tier-resolution.json` of b8-w1, SHA-256 c74e01903b1bbea39b1a9220b28ea7295f34f9c74433095e3269ab80b862ed3e, declared 2026-12-09T22:19:54Z). Agents 2 to 5 (IMPL-2, IMPL-4, IMPL-5, IMPL-6): tier economy, profile default, resolved to Codex `gpt-6-luna` at `high` (`resolved: gpt-6-luna/high from economy/default`; b8-w2 SHA-256 ecdbd300c949be8623b37c6db47a6d5b643e6772610bc81982b742989db52d00, declared 2026-12-09T22:51:21Z); their `integrator` and `fix` stages resolved to `claude-haiku-5-5` at `low` because IMPL-7 had not landed. Agents 6 and 7 (IMPL-3, IMPL-7): tier standard, profile default, resolved to Codex `gpt-6-luna` at `max` (`resolved: gpt-6-luna/max from standard/default`; b8-w3 SHA-256 30852afd6c21924c2356b9c86e6ff041d9ebc1c81057c1b8f8ec1999bc9625bc, declared 2026-12-09T23:39:40Z); their stages resolved to `claude-sonnet-5-5` at `high`. Requested and declared coordinates are equal for every agent; `tier_honouring.py check` exited 0 in each close. Delegation authority: `docs/audits/operator-decisions-20261209-2220-b8-codex-delegation.md#X-11` (delegation scope economy+standard, execution runtime codex, orchestrator runtime claude-code, sha256 1ca62e485edea6c11e6b6db81417360f92dbe324e3c876474f1eea176865a923 per `tier-resolution.json`). No degradation, mixed-bundle uplift or off-table card.
- **Agent bases:** Wave 1 Agent 1 `a24ecb547ee4cf0626760f2be4e7a8836b71ee2c`; wave 2 Agents 2 to 5 `309585a8795ec43ef71747de6aaf219e374807eb`; wave 3 Agents 6 and 7 `94ebcd292e723c40d844a1b68ae935fb70836e65`. Each equals the wave's reservation commit (`docs: reserve planned dispatch b8-w1/b8-w2/b8-w3`) and the `expected_base` of that worker's terminal receipt; no mismatch. Final heads: Agent 1 280a9e00739bc938712acc419f0602deec255153; Agent 2 f9749a685e2102c5ac9ffbf4074064cf8a070fbb; Agent 3 fc1408197dc1e46b290358509db48110cb80eef9 (executor commit 5a7e6c31d6e401f13c8ab97709671bf261843b67 plus the fix commit); Agent 4 4d50f5718d241862665d9740616f9283a09a0532; Agent 5 b07f96a1c30576878d7e22c1401c5ce5a23e2fa4; Agent 6 347ecd501aed020c645a154e66364b37c1d626a5; Agent 7 68d341ff3c9994a297847c0b7b4fd69ac434a6e6. The integrate step cherry-picked the delegated heads as bb184071, 0b549e16, 08b99145 with 5435a5be, 8d7b9a97, 0d2cb8a8 and db35b157 (tags `impl-save/b8-w2-B-f9749a685e21`, `-D-fc1408197dc1`, `-E-4d50f5718d24`, `-F-b07f96a1c305`, `b8-w3-C-347ecd501aed` and `-G-68d341ff3c99` pin the writer heads).
- **Routing receipt:** Wave 1: one native implementation action, dispatch b8-w1 reserved at a24ecb547ee4cf0626760f2be4e7a8836b71ee2c (internal redispatch limit 1, cycle 0, feedback initial, cost event launch:fb10cfdcf9ad9eb789369247f1bde4fe88748472aced07b550a8d18f33195593), Agent 1 requested and observed `claude-opus-5-5` at `high` on all 201 assistant rows of `records/agent1-workstream-A.jsonl` (launcher `Workflow.agent`, no fallback). Wave 2: dispatch b8-w2 (launch:6a08c6d30985551b4a08bf5619a691f2e99c332035e05b0ab8c35738b0f3b660), four pipelines, each executor Codex `gpt-6-luna` at `high` in sandbox `workspace-write` (`CODEX-MODEL`, `CODEX-EFFORT`, `CODEX-EXIT=0`, `WRAPPER-EXIT=0` read back from `codex-B.out`, `-D`, `-E`, `-F`), launcher `direct-runner`, integrator `claude-haiku-5-5` at `low` on every retained row, fix stages for Agents 3 and 4 only (`claude-haiku-5-5` at `low`; `Agent 2/fix` and `Agent 5/fix` not run because the integrator's re-measurement passed). Wave 3: dispatch b8-w3 (launch:6fdbb7a0b8703e696c5cb6c1d16e081ee25d789d9af4148f6b8e7ab84738cf44), two pipelines, each executor Codex `gpt-6-luna` at `max` (`codex-C.out`, `codex-G.out`), integrator `claude-sonnet-5-5` at `high`, a fix stage for Agent 7 only (`claude-sonnet-5-5` at `high`, no edits; `Agent 6/fix` not run). Execution owner the executor, verdict owner the fresh independent verifier; integration, gates and commits by the orchestrator; requested and actual model and effort coincide for every stage; the internal redispatch budget (1) was not spent (no card was handed a redispatch in any close, `failed_cards_redispatch` empty).
- **Cost vector:** tokens: Codex executors (CODEX-USAGE input / cached input / output / reasoning output, read back from each `.out`): Agent 2 3,449,290 / 3,344,512 / 23,347 / 13,427; Agent 3 3,966,639 / 3,867,648 / 19,107 / 9,651; Agent 4 4,025,288 / 3,937,024 / 18,463 / 9,343; Agent 5 1,776,539 / 1,710,464 / 12,191 / 6,024; Agent 6 6,675,696 / 6,328,832 / 111,936 / 85,982; Agent 7 9,169,930 / 8,942,848 / 104,307 / 86,931. Claude transcripts retained under the run directories (assistant rows summed by this author: output / cache-creation / cache-read tokens): Agent 1 writer 161,364 / 524,912 / 38,584,657 over 201 rows; wave 2 stages (Haiku low) integrators B 13,425 / 98,674 / 1,604,040, D 13,576 / 137,383 / 1,373,554, E 21,321 / 433,747 / 1,728,313, F 19,510 / 113,581 / 1,569,606 and fix stages D 17,758 / 233,692 / 1,941,069, E 11,360 / 190,409 / 1,342,066; wave 3 stages (Sonnet high) integrators C 11,272 / 266,365 / 1,845,803, G 16,635 / 165,958 / 2,183,368 and fix G 10,317 / 188,706 / 1,159,250. The orchestrator session's own usage and this author's were not summed, so the Claude total is unavailable here. money: unavailable. wall clock (UTC): wave 1 writer 22:20:18 to 22:40:15 on 2026-12-09, close to about 22:50; wave 2 executors 22:51:28 to 23:03:19, integrator and fix stages to 23:15:30, close run 1 stopped at the handover refusals, close run 2 integrated at 23:27:53 and ended about 23:38; wave 3 executors 23:39:43 to 00:12:36 on 2026-12-10, integrator and fix stages to 00:20:16, whole-tree run 1 ended 00:30:18 (429.3 s, 1 failed), repair 680b2dbb 00:32:37, whole-tree run 2 00:32:51 to 00:42:40 (438.9 s), quality gates to 00:42:48, readings and handover after. coordination: 3 prepares, 3 Workflow launches (`wf_a49bb339-c02`, `wf_8d5e77bd-078`, `wf_cf082d15-f49`), 6 Codex executor runs, 6 integrator stages, 3 fix stages (Agents 3, 4 and 7), 5 close-round invocations (wave 1 one, wave 2 two, wave 3 two), 2 whole-tree runs (the first red) and 1 quality-gate run, 5 integration repair or re-record commits (fabd584b, 6a9a3e48, 680b2dbb, 6daaee03, 38ebff43) and 2 orchestrator delegated-corpus ledger rows, 1 report-kit run, this report author one further launch. prompt/context bytes: the executor briefs are 54,974 B (C) and 51,746 B (G) in wave 3; no locally counted launch-prompt byte totals for the whole round are held, so no runtime cost receipt is embedded and a measured part of the round is not presented as its whole cost.
- **Baseline tests:** `Ran 7053 tests in 420.6s across 192 modules (0 failed)`, empty `Failing records:`, `LANE modules=11 differential=0 held=0 stale=0 flaky=0`, `tools/plumbrule-env python3 tools/concurrent_test_run.py`, measured at `10a42c4f3693421d7d9a231a7e9b573d9d6bb505` by the coordinator before planning (the guide records it as its baseline, base item 12); admitted: `10a42c4f3693421d7d9a231a7e9b573d9d6bb505` is an ancestor of the result commit and the command is the one the final run used
- **Final tests:** `Ran 7089 tests in 438.9s across 192 modules (0 failed)` (+36 new, 0 deleted: the AST census over the changed test files names 36 added and 0 removed `test` methods, IMPL-1 12, IMPL-2 4, IMPL-3 8, IMPL-4 4, IMPL-5 5, IMPL-6 3, IMPL-7 0; empty `Failing records:`, `LANE modules=11 differential=0 held=0 stale=0 flaky=0`), measured at `38ebff4361b7d779d2f2cd34302769d198b1d824` by `python3 tools/concurrent_test_run.py` in the clean clone of `close-round 3 --final` (run 2, exit 0, started 2026-12-10T00:32:51Z, ended 00:42:40Z, log `close-round/full-gate.log` 18,163 B, SHA-256 60196cd1535647b03b26ed8f2c6586b07eabd11f684241c1808a9eecf5967567, re-hashed by this author); the first run of the same command in the same close (run 1, ended 2026-12-10T00:30:18Z, 429.3 s, exit 1) failed 1 of 7089 tests and is not a reading of the result commit, see Deviations from plan 4
- **Branch coverage (changed files):** measured by `quality-gates.sh` from the combined dataset at the result commit (statement plus branch `Cover`): `tools/wave_driver.py` 88%, `tools/workflow_codex.py` 85%, `tools/delegated_routing.py` 95%, `tools/writer_checks.py` 93%, `tools/report_preflight.py` 91%, `tools/review_facts.py` 94%, `references/finding_guard.py` 94%; the published floors read `references/finding_guard.py` 94% (floor 91), `tools/*` 88% (floor 83), `references/scratch_workspace.py` 88% (floor 83), `references/review-cycle-phase-contract.py` 88% (floor 85) and `references/learning_report_guard.py` 98% (floor 95), all exit 0 (`close-round/quality-gate.log`, 8,235 B, SHA-256 f0b006097cb5e88a1bcd3c8013a62ac4495e7ea9afe60efb79caee3aebaaa787)
- **Mutation score (changed files):** N/A — the repository declares no mutation script in its quality gates and none ran; no card Definition of Done names a managed probe, so the guide's negative controls are the card scenarios, not a score
- **Managed-probe capacity evidence:** `not applicable`
- **Managed-probe owner closeout:** `not applicable`
- **Source-integrity evidence:** measured read-only by this author on 2026-12-10 at about 00:49 UTC in /Users/botmateusz/workspaces/claude/claude-skills-b8 at HEAD 38ebff4361b7d779d2f2cd34302769d198b1d824, after the gates and before this report: `git status --porcelain | wc -l` prints 0; `git worktree list | wc -l` prints 15 (14 beyond the primary: the toolkit worktrees b2 to b8, `-debloat`, `-overhead-cuts` and `-speedup`, a Codex worktree, one retained c30 worktree and two Guardian worktrees; no worktree of this round's three runs is listed and the `worktrees` directory of each run holds 0 entries); `git tag -l 'impl-save/*' | wc -l` prints 271, of which 6 are this round's (`impl-save/b8-w2-B-f9749a685e21`, `-D-fc1408197dc1`, `-E-4d50f5718d24`, `-F-b07f96a1c305`, `b8-w3-C-347ecd501aed`, `-G-68d341ff3c99`); `git branch --list 'worktree-wf_*' | wc -l` prints 1 (`worktree-wf_9c42ab6d-952-8`, none of this round's workflows); `git for-each-ref | wc -l` prints 676; `git config --local --list | wc -l` prints 16; `version.txt` reads 16.12.82. Tracked and untracked byte totals, local and shared Git configuration, refs and Git administration were not measured before and after this round.
- **Final post-join global audit:** `python3 references/scratch_workspace.py audit --repo . --assert-clean --json` in the toolkit worktree (HEAD 38ebff4361b7d779d2f2cd34302769d198b1d824), exit 0: `{"allocated_bytes":0,"common_directories":[],"duplicate_owners":[],"logical_bytes":0,"managed_path_count":0,"managed_registered_count":0,"private_object_stores":[],"registry_path_divergence":[],"rows":[],"schema_version":1,"unique_common_directory_count":0,"violations":[]}` (timestamp 2026-12-10T00:49:46Z, the keys not shown are the measurement's method, caveat, managed root, repository digest and source common directory). `python3 references/finding_guard.py check --root . --base HEAD` (gate 06 of the final close) exit 0: `finding guard: ok (2062 findings, 1869 cards, 85 open); 2162 artifacts in scope, 2162 Git-visible, 0 changed since the base`
- **Total cards:** 7 | ✅ 7 | ❌ 0 | ⏸️ 0
- **Cards merged (shared root cause):** none — each of the seven cards repairs its own finding (IMPL-n for OP-0n)

## Card results

| Card | Outcome | Evidence |
|---|---|---|
| `docs/impl-guides/operator-findings-20261209-2105-b8-luna-sandbox-and-cycle-fixes-impl-guide-20261209-2225.md#IMPL-1` | implemented | Agent 1 (native, Opus 5.5 high) writer commit 280a9e00739bc938712acc419f0602deec255153, 11 paths; 12 new tests; OP-01 reading True True True, new-tests reading OK, 710 tests kept and 0 lost; workflow_codex +1,196 B and delegated_routing +286 B; readings at the result commit below |
| `docs/impl-guides/operator-findings-20261209-2105-b8-luna-sandbox-and-cycle-fixes-impl-guide-20261209-2225.md#IMPL-2` | implemented | Agent 2 (Codex Luna high) writer head f9749a685e2102c5ac9ffbf4074064cf8a070fbb, integrated bb184071; OP-02 reading True True, 4 new tests OK, 33 kept and 0 lost; writer_checks +562 B; integrator REMEASUREMENT=PASS; readings below |
| `docs/impl-guides/operator-findings-20261209-2105-b8-luna-sandbox-and-cycle-fixes-impl-guide-20261209-2225.md#IMPL-3` | implemented | Agent 6 (Codex Luna max) writer head 347ecd501aed020c645a154e66364b37c1d626a5, integrated 0d2cb8a8; OP-03 reading True True True, moved-not-copied [] True, history exempt True False, 8 new tests OK, 729 kept and 0 lost; report_preflight +3,494 B; package +7,123 B; integrator REMEASUREMENT=PASS; readings below |
| `docs/impl-guides/operator-findings-20261209-2105-b8-luna-sandbox-and-cycle-fixes-impl-guide-20261209-2225.md#IMPL-4` | implemented | Agent 3 (Codex Luna high) writer head 5a7e6c31d6e401f13c8ab97709671bf261843b67 integrated 08b99145 plus fix commit fc1408197dc1e46b290358509db48110cb80eef9 integrated 5435a5be; corrected reading True True, OP-04 source reading False True as planned, 4 new tests OK, 514 kept and 0 lost; readings below |
| `docs/impl-guides/operator-findings-20261209-2105-b8-luna-sandbox-and-cycle-fixes-impl-guide-20261209-2225.md#IMPL-5` | implemented | Agent 4 (Codex Luna high) writer head 4d50f5718d241862665d9740616f9283a09a0532, integrated 0b549e16; OP-05 reading True True, 5 new tests OK, route test OK, 390 kept and 0 lost; wave_driver +921 B in total; fix stage re-measured PASS; readings below |
| `docs/impl-guides/operator-findings-20261209-2105-b8-luna-sandbox-and-cycle-fixes-impl-guide-20261209-2225.md#IMPL-6` | implemented | Agent 5 (Codex Luna high) writer head b07f96a1c30576878d7e22c1401c5ce5a23e2fa4, integrated 8d7b9a97; OP-06 reading True True True True True, 3 new tests OK, wiring tests OK, 164 kept and 0 lost; review_facts 10,988 B; integrator REMEASUREMENT=PASS; readings below |
| `docs/impl-guides/operator-findings-20261209-2105-b8-luna-sandbox-and-cycle-fixes-impl-guide-20261209-2225.md#IMPL-7` | implemented | Agent 7 (Codex Luna max) writer head 68d341ff3c9994a297847c0b7b4fd69ac434a6e6, integrated db35b157, plus integration repair 680b2dbb18662326b2bb46f2753c113ec3aafb13; OP-07 reading True, both arms and dated note, windows True True -3 -3, 1006 kept and 0 lost, context re-record check OK; readings below |

Each card section below carries its card's `Read how` commands and their literal results as `close-round 3 --final`'s `readings` step recorded them at the result commit `38ebff4361b7d779d2f2cd34302769d198b1d824` (`required-readings.json`, 52 readings, every one exit 0, SHA-256 1f7117ff38b44f266a53aa25eebf7479d11c87ea7c3999d31ff9164396c62240, re-hashed by this author). The whole-tree run at the same commit is the reading of record for every judgment bullet (existing tests, corpus sweeps, lint and types): `Ran 7089 tests in 438.9s across 192 modules (0 failed)`; `QUALITY GATES OK`.

### IMPL-1

Outcome `implemented`. Wave 1, Agent 1 (native Workflow agent, `claude-opus-5-5` at `high`, owner a300e6feada576b36, base a24ecb547ee4cf0626760f2be4e7a8836b71ee2c, 201 assistant rows all at that model and effort). A delegated `FAILED` card is now cleared only on positive evidence: `delegated_routing.remeasured` (replacing `_remeasurement_failed`) reads the integrator's saved return and `.integration.md` table, `workflow_codex.cleared` is the one clearance predicate (executor not `blocked`, `REMEASUREMENT=PASS`, a `test` row for every `FAILED` card, every `Exit` 0), and `stage_due`, the retain path, `_close_agent`'s receipt (it gains `terminal_state`, `remeasurement` and `integration_rows`), `wave_driver._delegated_unfixed_failed_cards` and the generated pipeline (`executorBlocked` carried apart from `executorRequiresFix`) all read it; the writer and integrator prompts state the sandbox-pending and re-run rules and `references/implementation-report-authorship.md` states the new `fix` rule. Writer commit `280a9e00739bc938712acc419f0602deec255153` (the close's `commit-agent-1` step committed the writer's bytes; worker head and integrated commit are one), 11 paths. New tests: 12 in five classes (`SandboxPendingWriterPromptTests` 1, `ClearedDelegatedFailureTests` 4, `CleanRemeasurementFixSkipTests` 4, `CleanRemeasurementStageDueTests` 2, `ClearedFixStageHonouringTests` 1); the writer's return said 13, the AST census says 12 and the whole-tree delta of 36 agrees only with 12, see Deviations from plan 9. Budgets: `tools/workflow_codex.py` +1,196 B of 1,200 B, `tools/delegated_routing.py` +286 B of 600 B, its share of `tools/wave_driver.py` +599 B of 700 B (472,616 B to 473,215 B). The writer's pending checks were environment refusals in its isolated worktree (a missing `docs/cycle-state/decisions.md`); the wave 1 close (`close-round-1-run-1.json`, status ok) ran 129 reached modules green in the default layout, 8 in the new layout, ruff and mypy over 10 Python paths and 6 readings, and the whole-tree run covers the rest. Waves 2 and 3 ran on this code: their retains record `fix` as not run where the integrator returned `REMEASUREMENT=PASS` (Agents 2, 5 and 6) and a `fix` transcript where it returned `REMEASUREMENT=FAIL` (Agents 3, 4 and 7); no executor declared a `FAILED` card in this round, so the sandbox-only clearance itself is measured by the card's readings and tests, not by a live delegated run.

Command:

```text
python3 -c "import sys;sys.path.insert(0,'.');from tools import wave_driver as WD;closed={'delegated_execution':[{'failed_cards':['IMPL-5'],'terminal_state':'complete','commits':[],'remeasurement':'PASS','integration_rows':[{'card':'IMPL-5','kind':'test','exit':0}]}]};cleared=WD._delegated_unfixed_failed_cards(closed)==[];blocked_closed={'delegated_execution':[{'failed_cards':['IMPL-5'],'terminal_state':'blocked','commits':[],'remeasurement':'PASS','integration_rows':[{'card':'IMPL-5','kind':'test','exit':0}]}]};blocked_kept=WD._delegated_unfixed_failed_cards(blocked_closed)==['IMPL-5'];failed_row={'delegated_execution':[{'failed_cards':['IMPL-5'],'terminal_state':'complete','commits':[],'remeasurement':'FAIL','integration_rows':[{'card':'IMPL-5','kind':'test','exit':1}]}]};fail_kept=WD._delegated_unfixed_failed_cards(failed_row)==['IMPL-5'];print(cleared,blocked_kept,fail_kept)"
```

Result:

```text
True True True
```

Command:

```text
python3 -m unittest tests.test_wave_driver.SandboxPendingWriterPromptTests tests.test_wave_driver_2.ClearedDelegatedFailureTests tests.test_workflow_codex.CleanRemeasurementFixSkipTests tests.test_delegated_routing.CleanRemeasurementStageDueTests tests.test_tier_honouring.ClearedFixStageHonouringTests 2>&1 | tail -1
```

Result:

```text
OK
```

Command:

```text
python3 -m unittest tests.test_wave_driver_2.CloseRoundTests.test_a_failed_card_is_handed_its_in_round_redispatch tests.test_workflow_codex_reports.HeadingMarkedFinalBlockTests 2>&1 | tail -1
```

Result:

```text
OK
```

Command:

```text
python3 -c "import ast,pathlib as P,subprocess as S;B='10a42c4f3693421d7d9a231a7e9b573d9d6bb505';fs=['tests/test_wave_driver.py','tests/test_wave_driver_2.py','tests/test_wave_driver_routes.py','tests/test_workflow_codex.py','tests/test_workflow_codex_reports.py','tests/test_delegated_routing.py','tests/test_tier_honouring.py','tests/test_direct_runner_e2e.py','tests/test_delegated_pipeline_integrity.py','tests/test_with_run_chain_e2e.py','tests/test_with_run_chain_e2e_2.py','tests/test_delivery_flow_e2e.py','tests/test_delivery_flow_e2e_2.py'];g=lambda f,s:{(f,c.name,n.name) for c in ast.parse(s).body if isinstance(c,ast.ClassDef) for n in c.body if isinstance(n,(ast.FunctionDef,ast.AsyncFunctionDef)) and n.name.startswith('test')};b=set().union(*(g(f,S.run(['git','show',B+':'+f],capture_output=True,text=True,check=True).stdout) for f in fs));h=set().union(*(g(f,P.Path(f).read_text(encoding='utf-8')) for f in fs));print(len(b),len(b-h))"
```

Result:

```text
710 0
```

Command:

```text
python3 -c "import sys;sys.path.insert(0,'.');from pathlib import Path;from tests import artifact_layout as A;print(A.unplaced_modules(Path('.')))"
```

Result:

```text
[]
```

Command:

```text
python3 -c "import pathlib as P,subprocess as S;B='10a42c4f3693421d7d9a231a7e9b573d9d6bb505';fs=('tools/workflow_codex.py','tools/delegated_routing.py');print([len(P.Path(f).read_bytes())-len(S.run(['git','show',B+':'+f],capture_output=True,check=True).stdout) for f in fs])"
```

Result:

```text
[1196, 286]
```

### IMPL-2

Outcome `implemented`. Wave 2, Agent 2 (delegated: Codex `gpt-6-luna` at `high`, economy; owner 01a25d01-33ce-70f1-aeef-dcdd5772d631, base 309585a8795ec43ef71747de6aaf219e374807eb; `CODEX-EXIT=0`, `WRAPPER-EXIT=0`, usage 3,449,290 input / 3,344,512 cached / 23,347 output / 13,427 reasoning tokens). `run_check` in `tools/writer_checks.py` gives every check a writable `TMPDIR` outside the repository (`<tempdir>/plumbrule-writer` outside the Git toplevel, found by one shared `_git_toplevel` lookup), falling back to the ignored in-worktree scratch and then to an unoverridden `TMPDIR`; four new tests (`ExternalWriterTmpdirTests`). Writer head `f9749a685e2102c5ac9ffbf4074064cf8a070fbb`, integrated as `bb184071` (one tree). Integrator (`claude-haiku-5-5` at `low`): `REMEASUREMENT=PASS`, `tests.test_writer_checks` 37 tests OK and the delegated-corpus sweep 137 tests OK, table `codex-B.integration.md`; `fix` not run. `tools/writer_checks.py` +562 B of 600 B.

Command:

```text
python3 -c "import pathlib as P,subprocess as S,sys,tempfile as T;N=chr(10);td=T.TemporaryDirectory();d=P.Path(td.name).resolve();S.run(['git','init','-q'],cwd=d,check=True);S.run(['git','config','user.email','t@e.com'],cwd=d,check=True);S.run(['git','config','user.name','T'],cwd=d,check=True);(d/'.gitignore').write_text('.plumbrule/tmp.noindex/'+N,encoding='utf-8');S.run(['git','add','.gitignore'],cwd=d,check=True);S.run(['git','commit','-q','-m','init'],cwd=d,check=True);lt=T.TemporaryDirectory();led=P.Path(lt.name)/'l.jsonl';out=S.run([sys.executable,str(P.Path('tools/writer_checks.py').resolve()),'--ledger',str(led),'run','--family','t','--',sys.executable,'-c','import os;print(os.environ.get(chr(84)+chr(77)+chr(80)+chr(68)+chr(73)+chr(82),chr(0)))'],cwd=d,capture_output=True,text=True);tmp_val=out.stdout.strip().splitlines()[0] if out.stdout.strip() else '';outside=bool(tmp_val) and tmp_val!=chr(0) and not P.Path(tmp_val).resolve().is_relative_to(d);td.cleanup();lt.cleanup();print(out.returncode==0,outside)"
```

Result:

```text
True True
```

Command:

```text
python3 -m unittest tests.test_writer_checks.ExternalWriterTmpdirTests 2>&1 | tail -1
```

Result:

```text
OK
```

Command:

```text
python3 -c "import ast,pathlib as P,subprocess as S;B='10a42c4f3693421d7d9a231a7e9b573d9d6bb505';fs=['tests/test_writer_checks.py'];g=lambda f,s:{(f,c.name,n.name) for c in ast.parse(s).body if isinstance(c,ast.ClassDef) for n in c.body if isinstance(n,(ast.FunctionDef,ast.AsyncFunctionDef)) and n.name.startswith('test')};b=set().union(*(g(f,S.run(['git','show',B+':'+f],capture_output=True,text=True,check=True).stdout) for f in fs));h=set().union(*(g(f,P.Path(f).read_text(encoding='utf-8')) for f in fs));print(len(b),len(b-h))"
```

Result:

```text
33 0
```

Command:

```text
python3 -c "import sys;sys.path.insert(0,'.');from pathlib import Path;from tests import artifact_layout as A;print(A.unplaced_modules(Path('.')))"
```

Result:

```text
[]
```

Command:

```text
python3 -c "import pathlib as P,subprocess as S;B='10a42c4f3693421d7d9a231a7e9b573d9d6bb505';fs=('tools/writer_checks.py',);print([len(P.Path(f).read_bytes())-len(S.run(['git','show',B+':'+f],capture_output=True,check=True).stdout) for f in fs])"
```

Result:

```text
[562]
```

### IMPL-3

Outcome `implemented`. Wave 3, Agent 6 (delegated: Codex `gpt-6-luna` at `max`, standard; owner 01a25d2d-6148-7593-bad0-2ecc218c390c, base 94ebcd292e723c40d844a1b68ae935fb70836e65; `CODEX-EXIT=0`, `WRAPPER-EXIT=0`, usage 6,675,696 input / 6,328,832 cached / 111,936 output / 85,982 reasoning tokens). The negative-control key reader (`NEGATIVE_CONTROL_CLAUSE`, `UNREACHED_KEYS_CLAUSE`, `_BALANCED_DICT_LITERAL`, `_literal_dicts`, `negative_control_key_coverage_defect` and `negative_control_key_coverage_defects`) moved from `tests/test_falsifiable_card_contract.py` into `tools/report_preflight.py`, which the test module now re-exports; `draft_errors` for a new source report (with a root) and `finding_guard.py check` apply it prospectively, and the committed OP-class reports stay admitted. Eight new tests (`ProspectiveNegativeControlTests` 5, `ProspectiveNegativeControlGuardTests` 3). Writer head `347ecd501aed020c645a154e66364b37c1d626a5`, integrated as `0d2cb8a8`. The writer reported one deviation: the moved reader rejected the documented `unreached: {b}` form because it kept the braces, and token trimming now accepts them. Integrator (`claude-sonnet-5-5` at `high`): `REMEASUREMENT=PASS`, delegated-corpus sweep 137 tests OK and the new classes plus `NegativeControlKeyCoverageTests` 15 tests OK; `fix` not run. Budgets: `tools/report_preflight.py` +3,494 B of 3,700 B; `references/finding_guard.py` +288 B in total (IMPL-4 +125 B, IMPL-3 +163 B, each under 300 B); orchestration code 4,321,451 B, +7,123 B over the planning base against 8,500 B and 2,549 B under the 4,324,000 B cap.

Command:

```text
python3 -c "import pathlib as P,subprocess as S,sys,tempfile as T;sys.path.insert(0,'.');from tools import report_preflight as RP;N=chr(10);B=chr(124);Q=chr(96);A=chr(8594);has_fn=callable(getattr(RP,'negative_control_key_coverage_defects',None));bad=N.join(['# Operator findings','','## Findings','',B+' ID '+B+' Severity '+B+' Area '+B+' Finding '+B,B+'---'+B+'---'+B+'---'+B+'---'+B,B+' OP-01 '+B+' high '+B+' app '+B+' Gap '+B,'','## Expected effects','',B+' Finding '+B+' Observable '+B+' Read how '+B+' Value at emission '+B,B+'---'+B+'---'+B+'---'+B+'---'+B,B+' '+Q+'docs/audits/op.md#OP-01'+Q+' '+B+' x '+B+' '+Q+'python3 -c 1'+Q+' — proxy: keys; negative control: alt '+A+' {\"a\": 0, \"b\": 1} '+B+' {\"a\": 1, \"b\": 1} '+B,'','## Handoff','- Source: operator','- Scope: '+Q+'OP-01'+Q,'- State: '+Q+'reviewed'+Q,'- Evidence: '+Q+'abc'+Q,'- Next: '+Q+'/impl-guide docs/audits/op.md'+Q,'']);errs=RP.draft_errors(bad,artifact_path='docs/audits/op.md',role='source');pref_catches=any(any(w=='control' for w in e.split()) for e in errs);td=T.TemporaryDirectory();d=P.Path(td.name);S.run(['git','init','-q'],cwd=d,check=True);S.run(['git','config','user.email','t@e.com'],cwd=d,check=True);S.run(['git','config','user.name','T'],cwd=d,check=True);(d/'README.md').write_text('hi'+N,encoding='utf-8');S.run(['git','add','README.md'],cwd=d,check=True);S.run(['git','commit','-q','-m','init'],cwd=d,check=True);(d/'docs/audits').mkdir(parents=True);(d/'docs/audits/op.md').write_text(bad,encoding='utf-8');fg=S.run([sys.executable,'references/finding_guard.py','check','--root',str(d),'--base','HEAD'],capture_output=True,text=True);fg_catches=fg.returncode!=0 and any(w=='control' for w in (fg.stdout+' '+fg.stderr).split());td.cleanup();print(has_fn,pref_catches,fg_catches)"
```

Result:

```text
True True True
```

Command:

```text
python3 -c "import ast,sys;sys.path.insert(0,'.');from tests import test_falsifiable_card_contract as F;from tools import report_preflight as R;n=('NEGATIVE_CONTROL_CLAUSE','UNREACHED_KEYS_CLAUSE','_BALANCED_DICT_LITERAL','_literal_dicts','negative_control_key_coverage_defect','negative_control_key_coverage_defects');t=ast.parse(open('tests/test_falsifiable_card_contract.py',encoding='utf-8').read());d={x.name for x in t.body if isinstance(x,ast.FunctionDef)}|{x.targets[0].id for x in t.body if isinstance(x,ast.Assign) and isinstance(x.targets[0],ast.Name)};print(sorted(set(n+('expected_effect_full_rows',))&d),all(getattr(F,k) is getattr(R,k,None) for k in n))"
```

Result:

```text
[] True
```

Command:

```text
python3 -c "import sys,pathlib as P;sys.path.insert(0,'.');from tools import report_preflight as RP;p='docs/audits/operator-findings-20260907-1003-round-13-package.md';t=P.Path(p).read_text(encoding='utf-8');w=lambda es:any('negative control never moved' in e for e in es);print(w(RP.draft_errors(t,artifact_path=p,role='source')),w(RP.draft_errors(t,artifact_path=p,role='source',root=P.Path('.'))))"
```

Result:

```text
True False
```

Command:

```text
python3 -m unittest tests.test_report_preflight.ProspectiveNegativeControlTests tests.test_finding_guard.ProspectiveNegativeControlGuardTests 2>&1 | tail -1
```

Result:

```text
OK
```

Command:

```text
python3 -m unittest tests.test_falsifiable_card_contract.NegativeControlKeyCoverageTests 2>&1 | tail -1
```

Result:

```text
OK
```

Command:

```text
python3 -c "import ast,pathlib as P,subprocess as S;B='10a42c4f3693421d7d9a231a7e9b573d9d6bb505';fs=['tests/test_falsifiable_card_contract.py','tests/test_report_preflight.py','tests/test_finding_guard.py','tests/test_finding_guard_2.py'];g=lambda f,s:{(f,c.name,n.name) for c in ast.parse(s).body if isinstance(c,ast.ClassDef) for n in c.body if isinstance(n,(ast.FunctionDef,ast.AsyncFunctionDef)) and n.name.startswith('test')};b=set().union(*(g(f,S.run(['git','show',B+':'+f],capture_output=True,text=True,check=True).stdout) for f in fs));h=set().union(*(g(f,P.Path(f).read_text(encoding='utf-8')) for f in fs));print(len(b),len(b-h))"
```

Result:

```text
729 0
```

Command:

```text
python3 -c "import sys;sys.path.insert(0,'.');from pathlib import Path;from tests import artifact_layout as A;print(A.unplaced_modules(Path('.')))"
```

Result:

```text
[]
```

Command:

```text
python3 -c "import pathlib as P,subprocess as S;B='10a42c4f3693421d7d9a231a7e9b573d9d6bb505';fs=('tools/report_preflight.py','references/finding_guard.py');print([len(P.Path(f).read_bytes())-len(S.run(['git','show',B+':'+f],capture_output=True,check=True).stdout) for f in fs])"
```

Result:

```text
[3494, 288]
```

Command:

```text
python3 references/finding_guard.py check --root . --base HEAD
```

Result:

```text
finding guard: ok (2062 findings, 1869 cards, 85 open); 2162 artifacts in scope, 2162 Git-visible, 0 changed since the base
```

Command:

```text
python3 -c "import sys;sys.path.insert(0,'.');from pathlib import Path;from tools import skill_payload_budget as b;m=b.measure_orchestration_code(Path('.'));print(m-4314328,m<=b.ORCHESTRATION_CODE_CAP_BYTES,b.ORCHESTRATION_CODE_CAP_BYTES,b.TARGET_BYTES)"
```

Result:

```text
7123 True 4324000 48000
```

Command:

```text
python3 -c "import subprocess as S,sys;r=S.run([sys.executable,'tools/skill_payload_budget.py'],capture_output=True,text=True);print(r.returncode,r.stdout.count('headroom:'))"
```

Result:

```text
0 0
```

### IMPL-4

Outcome `implemented`. Wave 2, Agent 3 (delegated: Codex `gpt-6-luna` at `high`, economy; owner 01a25d01-3420-77b0-9dd6-ba9599f39b8f; `CODEX-EXIT=0`, `WRAPPER-EXIT=0`, usage 3,966,639 input / 3,867,648 cached / 19,107 output / 9,651 reasoning tokens). `_RETAINED_EVIDENCE_PATH` in `references/finding_guard.py` now also matches a flat `.json` file directly under `docs/(plumbrule/)cycle-state/evidence/`, which `_classify_retained_evidence` bounds and validates as before (malformed JSON, scripts, executables, oversized and non-JSON root files still refused, nested paths keep their roles); the `StagedRole` value `retained-evidence` is unchanged. Four new tests (`RootRetainedEvidenceTests` 2, `RootRetainedEvidenceDispatchTests` 1, one added to `StagedArtifactRoleGatePlanTests`). Writer head `5a7e6c31d6e401f13c8ab97709671bf261843b67`, integrated as `08b99145`. The integrator (`claude-haiku-5-5` at `low`) returned `REMEASUREMENT=FAIL`: one pre-existing assertion, `StagedArtifactRoleGatePlanTests.test_retained_data_is_flat_bounded_and_root_specific`, still expected `docs/cycle-state/evidence/capture.json` to route to `PYTHON_INTEGRATION`, contradicting the card's own change. The fix stage (`claude-haiku-5-5` at `low`) moved that path to a positive assertion in `tests/test_finding_guard.py` only (commit `fc1408197dc1e46b290358509db48110cb80eef9`, trailer `Fixed-by: claude-haiku-5-5 low (delegated fix stage)`, integrated as `5435a5be`); its own return was `REMEASUREMENT=FAIL` because the corpus sweep had no ledger path, and the orchestrator then took the delegated-corpus row at that commit (exit 0, 2026-12-09T23:27:29Z) before close run 2 admitted it, see Deviations from plan 2. `references/finding_guard.py` +125 B of 300 B. OP-04's own source reading prints `False True` at the result commit and IMPL-4's corrected reading prints `True True`, the divergence the guide recorded under `## Open at planning` before any card ran.

Command:

```text
python3 -c "import pathlib as P,subprocess as S,sys,tempfile as T;sys.path.insert(0,'.');import references.finding_guard as FG;N=chr(10);td=T.TemporaryDirectory();d=P.Path(td.name);S.run(['git','init','-q'],cwd=d,check=True);S.run(['git','config','user.email','t@e.com'],cwd=d,check=True);S.run(['git','config','user.name','T'],cwd=d,check=True);(d/'README.md').write_text('hi'+N,encoding='utf-8');S.run(['git','add','README.md'],cwd=d,check=True);S.run(['git','commit','-q','-m','init'],cwd=d,check=True);ep=d/'docs/cycle-state/evidence/outcome-accounting.json';ep.parent.mkdir(parents=True);ep.write_text('{\"schema\":\"ok\",\"count\":1}'+N,encoding='utf-8');S.run(['git','add',str(ep.relative_to(d))],cwd=d,check=True);res=FG.derive_staged_gate_plan(d);role=res.evidence[0].role.value if res.evidence else None;bad=d/'docs/cycle-state/evidence/bad.json';bad.write_text('{broken',encoding='utf-8');S.run(['git','add',str(bad.relative_to(d))],cwd=d,check=True);res_bad=FG.derive_staged_gate_plan(d);td.cleanup();print(role=='retained_evidence',not res_bad.executable)"
```

Result:

```text
False True
```

Command:

```text
python3 -c "import pathlib as P,subprocess as S,sys,tempfile as T;sys.path.insert(0,'.');import references.finding_guard as FG;N=chr(10);td=T.TemporaryDirectory();d=P.Path(td.name);S.run(['git','init','-q'],cwd=d,check=True);S.run(['git','config','user.email','t@e.com'],cwd=d,check=True);S.run(['git','config','user.name','T'],cwd=d,check=True);(d/'README.md').write_text('hi'+N,encoding='utf-8');S.run(['git','add','README.md'],cwd=d,check=True);S.run(['git','commit','-q','-m','init'],cwd=d,check=True);ep=d/'docs/cycle-state/evidence/outcome-accounting.json';ep.parent.mkdir(parents=True);ep.write_text('{\"schema\":\"ok\",\"count\":1}'+N,encoding='utf-8');S.run(['git','add',str(ep.relative_to(d))],cwd=d,check=True);res=FG.derive_staged_gate_plan(d);role=res.evidence[0].role.value if res.evidence else None;bad=d/'docs/cycle-state/evidence/bad.json';bad.write_text('{broken',encoding='utf-8');S.run(['git','add',str(bad.relative_to(d))],cwd=d,check=True);res_bad=FG.derive_staged_gate_plan(d);td.cleanup();print(role=='retained-evidence',not res_bad.executable)"
```

Result:

```text
True True
```

Command:

```text
python3 -m unittest tests.test_finding_guard.RootRetainedEvidenceTests tests.test_lifecycle_gate_dispatch.RootRetainedEvidenceDispatchTests 2>&1 | tail -1
```

Result:

```text
OK
```

Command:

```text
python3 -c "import ast,pathlib as P,subprocess as S;B='10a42c4f3693421d7d9a231a7e9b573d9d6bb505';fs=['tests/test_finding_guard.py','tests/test_finding_guard_2.py','tests/test_lifecycle_gate_dispatch.py'];g=lambda f,s:{(f,c.name,n.name) for c in ast.parse(s).body if isinstance(c,ast.ClassDef) for n in c.body if isinstance(n,(ast.FunctionDef,ast.AsyncFunctionDef)) and n.name.startswith('test')};b=set().union(*(g(f,S.run(['git','show',B+':'+f],capture_output=True,text=True,check=True).stdout) for f in fs));h=set().union(*(g(f,P.Path(f).read_text(encoding='utf-8')) for f in fs));print(len(b),len(b-h))"
```

Result:

```text
514 0
```

Command:

```text
python3 -c "import sys;sys.path.insert(0,'.');from pathlib import Path;from tests import artifact_layout as A;print(A.unplaced_modules(Path('.')))"
```

Result:

```text
[]
```

Command:

```text
python3 references/finding_guard.py check --root . --base HEAD
```

Result:

```text
finding guard: ok (2062 findings, 1869 cards, 85 open); 2162 artifacts in scope, 2162 Git-visible, 0 changed since the base
```

### IMPL-5

Outcome `implemented`. Wave 2, Agent 4 (delegated: Codex `gpt-6-luna` at `high`, economy; owner 01a25d01-346f-7352-99b6-2eaf28b6ab24; `CODEX-EXIT=0`, `WRAPPER-EXIT=0`, usage 4,025,288 input / 3,937,024 cached / 18,463 output / 9,343 reasoning tokens). `wave_driver.default_verify_target(root, out)` derives `launch-verify`'s default clone path as `<system temporary directory>/plumbrule-verify/<repository name>-<16-hex digest of the repository and output paths>`, outside the repository and one per run, and `launch_verify` calls it in place of `out / "target"`; an explicit `--target` is handled as before. Five new tests (`DefaultVerifyTargetTests`); `WaveDriverRouteTests.test_launch_verify_derives_attempted_cards_base_and_target` is updated in place. Writer head `4d50f5718d241862665d9740616f9283a09a0532`, integrated as `0b549e16`. The integrator (`claude-haiku-5-5` at `low`) returned `REMEASUREMENT=FAIL` on one test of `tests.test_wave_driver_2` (a lint-step fixture that failed under the default `python3` on PATH, which has no ruff); the fix stage edited nothing, re-ran all 176 tests green under the skills-runtime interpreter with `TMPDIR` outside the worktree and returned `REMEASUREMENT=PASS`. Its share of `tools/wave_driver.py` is +322 B of 500 B (473,215 B to 473,537 B) and the file's total growth +921 B of 1,200 B.

Command:

```text
python3 -c "import pathlib as P,sys;sys.path.insert(0,'.');from tools import wave_driver as WD;fn=getattr(WD,'default_verify_target',None);root=P.Path('.').resolve();out=root/'.plumbrule/tmp.noindex/verify/v1';tgt=fn(root,out) if callable(fn) else (out/'target');print(callable(fn),not tgt.resolve().is_relative_to(root))"
```

Result:

```text
True True
```

Command:

```text
python3 -m unittest tests.test_wave_driver.DefaultVerifyTargetTests 2>&1 | tail -1
```

Result:

```text
OK
```

Command:

```text
python3 -m unittest tests.test_wave_driver_routes.WaveDriverRouteTests.test_launch_verify_derives_attempted_cards_base_and_target 2>&1 | tail -1
```

Result:

```text
OK
```

Command:

```text
python3 -c "import ast,pathlib as P,subprocess as S;B='10a42c4f3693421d7d9a231a7e9b573d9d6bb505';fs=['tests/test_wave_driver.py','tests/test_wave_driver_2.py','tests/test_wave_driver_routes.py'];g=lambda f,s:{(f,c.name,n.name) for c in ast.parse(s).body if isinstance(c,ast.ClassDef) for n in c.body if isinstance(n,(ast.FunctionDef,ast.AsyncFunctionDef)) and n.name.startswith('test')};b=set().union(*(g(f,S.run(['git','show',B+':'+f],capture_output=True,text=True,check=True).stdout) for f in fs));h=set().union(*(g(f,P.Path(f).read_text(encoding='utf-8')) for f in fs));print(len(b),len(b-h))"
```

Result:

```text
390 0
```

Command:

```text
python3 -c "import sys;sys.path.insert(0,'.');from pathlib import Path;from tests import artifact_layout as A;print(A.unplaced_modules(Path('.')))"
```

Result:

```text
[]
```

Command:

```text
python3 -c "import pathlib as P,subprocess as S;B='10a42c4f3693421d7d9a231a7e9b573d9d6bb505';fs=('tools/wave_driver.py',);print([len(P.Path(f).read_bytes())-len(S.run(['git','show',B+':'+f],capture_output=True,check=True).stdout) for f in fs])"
```

Result:

```text
[921]
```

### IMPL-6

Outcome `implemented`. Wave 2, Agent 5 (delegated: Codex `gpt-6-luna` at `high`, economy; owner 01a25d01-34ad-7583-8d65-3fdce11ba632; `CODEX-EXIT=0`, `WRAPPER-EXIT=0`, usage 1,776,539 input / 1,710,464 cached / 12,191 output / 6,024 reasoning tokens). `tools/review_facts.py` reads the plural layer directories `services`, `models` and `domains`, lists at most 50 readability outliers worst-first with `readability_outliers_total`, and prints this repository's packet under 64 KB; the file is 10,988 B (+376 B, cap 12,000 B). Three new tests (`OutlierCapAndPluralLayerTests`); the `ReviewFactsWiringContractTests` reader in `tests/test_lightweight_contract.py` changes by one line. Writer head `b07f96a1c30576878d7e22c1401c5ce5a23e2fa4`, integrated as `8d7b9a97`. Integrator (`claude-haiku-5-5` at `low`): `REMEASUREMENT=PASS`, five `test` rows at exit 0 (`tests.test_review_facts` 30 tests in both layouts, `ReviewFactsWiringContractTests` 2 tests in both layouts) and the delegated-corpus sweep 137 tests OK; `fix` not run.

Command:

```text
python3 -c "import json,pathlib as P,subprocess as S,sys;sys.path.insert(0,'.');from tools import review_facts as RF;has_pl={'services','models','domains'}.issubset(set(RF.LAYERS));r=S.run([sys.executable,'tools/review_facts.py','--root','.'],capture_output=True,text=True,check=True);data=json.loads(r.stdout);out_len=len(data.get('readability_outliers',[]));tot=data.get('readability_outliers_total');sz=P.Path('tools/review_facts.py').stat().st_size;print(has_pl,out_len<=50,isinstance(tot,int) and tot>50,len(r.stdout)<65536,sz<=12000)"
```

Result:

```text
True True True True True
```

Command:

```text
python3 -m unittest tests.test_review_facts.OutlierCapAndPluralLayerTests 2>&1 | tail -1
```

Result:

```text
OK
```

Command:

```text
python3 -m unittest tests.test_lightweight_contract.ReviewFactsWiringContractTests 2>&1 | tail -1
```

Result:

```text
OK
```

Command:

```text
python3 -c "import ast,pathlib as P,subprocess as S;B='10a42c4f3693421d7d9a231a7e9b573d9d6bb505';fs=['tests/test_review_facts.py','tests/test_lightweight_contract.py'];g=lambda f,s:{(f,c.name,n.name) for c in ast.parse(s).body if isinstance(c,ast.ClassDef) for n in c.body if isinstance(n,(ast.FunctionDef,ast.AsyncFunctionDef)) and n.name.startswith('test')};b=set().union(*(g(f,S.run(['git','show',B+':'+f],capture_output=True,text=True,check=True).stdout) for f in fs));h=set().union(*(g(f,P.Path(f).read_text(encoding='utf-8')) for f in fs));print(len(b),len(b-h))"
```

Result:

```text
164 0
```

Command:

```text
python3 -c "import sys;sys.path.insert(0,'.');from pathlib import Path;from tests import artifact_layout as A;print(A.unplaced_modules(Path('.')))"
```

Result:

```text
[]
```

Command:

```text
python3 -c "import pathlib as P,subprocess as S;B='10a42c4f3693421d7d9a231a7e9b573d9d6bb505';f='tools/review_facts.py';n=len(P.Path(f).read_bytes());print(n<=12000,n-len(S.run(['git','show',B+':'+f],capture_output=True,check=True).stdout))"
```

Result:

```text
True 376
```

### IMPL-7

Outcome `implemented`. Wave 3, Agent 7 (delegated: Codex `gpt-6-luna` at `max`, standard; owner 01a25d2d-61af-75d1-804e-7e403f21cf17; `CODEX-EXIT=0`, `WRAPPER-EXIT=0`, usage 9,169,930 input / 8,942,848 cached / 104,307 output / 86,931 reasoning tokens). In `references/runtime-execution.md` the Claude `economy` arm is Haiku 5.5 at `high` (was `low`) with a dated line `**Economy reason:** Mateusz, 2026-12-09: reliability at negligible cost.`; the Sonnet 5.5 at `low` arm, the report drafter's `medium` and every other row are unchanged (the four pinned lines compare equal), and the tests that read the live `economy` pair follow in six test modules (`tests/test_runtime_execution_contract.py`, `tests/test_launch_preconditions.py`, `tests/test_wave_driver.py`, `tests/test_delegated_routing.py`, `tests/test_implementation_authorship.py`, `tests/test_workflow_codex.py`). No test is added. Writer head `68d341ff3c9994a297847c0b7b4fd69ac434a6e6`, integrated as `db35b157`. The integrator (`claude-sonnet-5-5` at `high`) returned `REMEASUREMENT=FAIL`: five tests of `tests.test_launch_preconditions.ManagedCodexLauncherTests` failed with `WRITER_TEST_SCOPE: brief differs from generated instructions` and the same five failed identically at base 94ebcd29 in a shared clone, so they are not IMPL-7's; the fix stage (`claude-sonnet-5-5` at `high`) edited nothing. The clean-clone whole-tree run at the result commit passes the whole module (138 tests OK). The first `close-round 3` run failed its whole-tree gate on `tests.test_context_budget_rerecord` (the `review` window under its fixed 214,000 B ceiling was 0 B, the writer having grown `references/runtime-execution.md` by 16 B); integration repair `680b2dbb18662326b2bb46f2753c113ec3aafb13` condensed the unread first sentence of `## Advisory calibration` and labelled the dated note, leaving the file 3 B below the planning base, and the final close re-recorded the context figures (`review` 194,527 B to 194,524 B, `delivery` 240,376 B to 240,373 B) in `CLAUDE.md`, `tests/fixtures/skill-behaviour/context-budget.json` and `tests/test_skill_behaviour.py`, see Deviations from plan 4.

Command:

```text
python3 -c "import pathlib as P,sys;sys.path.insert(0,'.');from tools import launch_preconditions as LP;col=LP.advisory_claude_column(P.Path('references/runtime-execution.md').read_text(encoding='utf-8'));arms=col.get('economy',((),))[0];first=(arms[0].model,arms[0].efforts) if arms else None;print(first==('claude-haiku-5-5',('high',)))"
```

Result:

```text
True
```

Command:

```text
python3 -c "import pathlib as P,sys;sys.path.insert(0,'.');from tools import launch_preconditions as LP;t=P.Path('references/runtime-execution.md').read_text(encoding='utf-8');a=LP.advisory_claude_column(t)['economy'][0];s=LP._ADVISORY_SECTION.search(t).group(0);print([(x.model,x.efforts) for x in a],'2026-12-09' in s)"
```

Result:

```text
[('claude-haiku-5-5', ('high',)), ('claude-sonnet-5-5', ('low',))] True
```

Command:

```text
python3 -c "import subprocess as S,pathlib as P;B='10a42c4f3693421d7d9a231a7e9b573d9d6bb505';Q=chr(96);f='references/runtime-execution.md';o=S.run(['git','show',B+':'+f],capture_output=True,text=True,check=True).stdout;n=P.Path(f).read_text(encoding='utf-8');p=('**Report drafter reason:**','**Planning effort reason:**','| '+Q+'high'+Q+' |','| '+Q+'standard'+Q+' |');k=lambda t:[l for l in t.splitlines() if l.startswith(p)];print(len(k(o)),k(o)==k(n))"
```

Result:

```text
4 True
```

Command:

```text
python3 -c "import sys;sys.path.insert(0,'.');from tests.test_skill_behaviour import invocation_bytes;r=invocation_bytes('redo-code-review');d=invocation_bytes('impl-verify');print(192601<=r<=194545,d<=241818,r-194527,d-240376)"
```

Result:

```text
True True -3 -3
```

Command:

```text
python3 -m unittest tests.test_runtime_execution_contract.RuntimeExecutionContractTests.test_economy_codex_row_is_runtime_neutral_and_keeps_both_tiers tests.test_runtime_execution_contract.RuntimeExecutionContractTests.test_the_adapter_calibrates_three_tiers_with_a_dated_table 2>&1 | tail -1
```

Result:

```text
OK
```

Command:

```text
python3 -m unittest tests.test_launch_preconditions.CardlessRungTests 2>&1 | tail -1
```

Result:

```text
OK
```

Command:

```text
python3 -m unittest tests.test_delegated_routing.DelegatedRoutingTests 2>&1 | tail -1
```

Result:

```text
OK
```

Command:

```text
python3 -m unittest tests.test_wave_driver.EconomyCardWaveTests tests.test_wave_driver.MixedTierWaveTests tests.test_wave_driver.PrepareEmitsEveryLaunchArtifactTests 2>&1 | tail -1
```

Result:

```text
OK
```

Command:

```text
python3 -m unittest tests.test_workflow_codex.DelegatedStageTests tests.test_workflow_codex.WorkflowCodexTests 2>&1 | tail -1
```

Result:

```text
OK
```

Command:

```text
python3 -m unittest tests.test_implementation_authorship 2>&1 | tail -1
```

Result:

```text
OK
```

Command:

```text
python3 -c "import ast,pathlib as P,subprocess as S;B='10a42c4f3693421d7d9a231a7e9b573d9d6bb505';fs=['tests/test_runtime_execution_contract.py','tests/test_launch_preconditions.py','tests/test_wave_driver.py','tests/test_wave_driver_2.py','tests/test_delegated_routing.py','tests/test_implementation_authorship.py','tests/test_workflow_codex.py'];g=lambda f,s:{(f,c.name,n.name) for c in ast.parse(s).body if isinstance(c,ast.ClassDef) for n in c.body if isinstance(n,(ast.FunctionDef,ast.AsyncFunctionDef)) and n.name.startswith('test')};b=set().union(*(g(f,S.run(['git','show',B+':'+f],capture_output=True,text=True,check=True).stdout) for f in fs));h=set().union(*(g(f,P.Path(f).read_text(encoding='utf-8')) for f in fs));print(len(b),len(b-h))"
```

Result:

```text
1006 0
```

Command:

```text
python3 tools/context_budget_rerecord.py check 2>&1 | tail -1
```

Result:

```text
context budget: check OK; 0 files changed
```

## Card walk

| Point | Card | Test | Change applied (old → new) | Applied result |
| --- | --- | --- | --- | --- |

## Probe results

| Probe | Card | Target | Payload (old → new) | Command | Verdict | Reddened (set difference) |
| --- | --- | --- | --- | --- | --- | --- |

## Diff review evidence

```json
{"comment_decisions":[{"decision":"Keep: pre-existing block this diff adds no line inside.","judgment":"legitimate-why","lines":36,"path":"references/finding_guard.py","start":3762},{"decision":"Keep: pre-existing block this diff adds no line inside.","judgment":"legitimate-why","lines":4,"path":"tests/test_delegated_pipeline_integrity.py","start":602},{"decision":"Keep: pre-existing block this diff adds no line inside.","judgment":"legitimate-why","lines":2,"path":"tests/test_delegated_routing.py","start":671},{"decision":"Keep: pre-existing block this diff adds no line inside.","judgment":"legitimate-why","lines":3,"path":"tests/test_direct_runner_e2e.py","start":35},{"decision":"Keep: pre-existing block this diff adds no line inside.","judgment":"legitimate-why","lines":19,"path":"tests/test_falsifiable_card_contract.py","start":5394},{"decision":"Keep: pre-existing block this diff adds no line inside.","judgment":"legitimate-why","lines":18,"path":"tests/test_finding_guard.py","start":1462},{"decision":"Keep: pre-existing block this diff adds no line inside.","judgment":"legitimate-why","lines":3,"path":"tests/test_implementation_authorship.py","start":982},{"decision":"Keep: pre-existing block this diff adds no line inside.","judgment":"legitimate-why","lines":7,"path":"tests/test_launch_preconditions.py","start":584},{"decision":"Keep: pre-existing block this diff adds no line inside.","judgment":"legitimate-why","lines":31,"path":"tests/test_lifecycle_gate_dispatch.py","start":3346},{"decision":"Keep: pre-existing block this diff adds no line inside.","judgment":"legitimate-why","lines":20,"path":"tests/test_lightweight_contract.py","start":1801},{"decision":"Keep: pre-existing block this diff adds no line inside.","judgment":"legitimate-why","lines":3,"path":"tests/test_report_preflight.py","start":1000},{"decision":"Keep: pre-existing block this diff adds no line inside.","judgment":"legitimate-why","lines":54,"path":"tests/test_runtime_execution_contract.py","start":2791},{"decision":"Keep: pre-existing block this diff adds no line inside.","judgment":"legitimate-why","lines":13,"path":"tests/test_skill_behaviour.py","start":4061},{"decision":"Keep: pre-existing block this diff adds no line inside.","judgment":"legitimate-why","lines":4,"path":"tests/test_tier_honouring.py","start":43},{"decision":"Keep: pre-existing block this diff adds no line inside.","judgment":"legitimate-why","lines":4,"path":"tests/test_wave_driver.py","start":117},{"decision":"Keep: pre-existing block this diff adds no line inside.","judgment":"legitimate-why","lines":4,"path":"tests/test_wave_driver_2.py","start":5045},{"decision":"Keep: pre-existing block this diff adds no line inside.","judgment":"legitimate-why","lines":2,"path":"tests/test_wave_driver_routes.py","start":318},{"decision":"Keep: pre-existing block this diff adds no line inside.","judgment":"legitimate-why","lines":3,"path":"tests/test_workflow_codex.py","start":2235},{"decision":"Keep: pre-existing block this diff adds no line inside.","judgment":"legitimate-why","lines":3,"path":"tests/test_writer_checks.py","start":403},{"decision":"Keep: pre-existing block this diff adds no line inside.","judgment":"legitimate-why","lines":3,"path":"tools/delegated_routing.py","start":30},{"decision":"Keep: pre-existing block this diff adds no line inside.","judgment":"legitimate-why","lines":10,"path":"tools/report_preflight.py","start":3136},{"decision":"Keep: pre-existing block this diff adds no line inside.","judgment":"legitimate-why","lines":2,"path":"tools/review_facts.py","start":18},{"decision":"Keep: pre-existing block this diff adds no line inside.","judgment":"legitimate-why","lines":11,"path":"tools/wave_driver.py","start":197},{"decision":"Keep: pre-existing block this diff adds no line inside.","judgment":"legitimate-why","lines":5,"path":"tools/workflow_codex.py","start":63},{"decision":"Keep: pre-existing block this diff adds no line inside.","judgment":"legitimate-why","lines":38,"path":"tools/writer_checks.py","start":53}],"judgments":[{"decision":"pass","evidence":"The guide measured before any card ran that OP-04's first key compares a role spelled retained_evidence with the enum value retained-evidence, so it cannot move; the diff of references/finding_guard.py widens only the path regular expression and its comment, renames no StagedRole value, and IMPL-4 records both its corrected reading (True True) and the source reading (False True) instead of silently reconciling them.","rule":"Think Before Coding","subject":"references/finding_guard.py retained-evidence path regex against OP-04's defective first reading"},{"decision":"pass","evidence":"git diff --numstat a24ecb54 38ebff43 prints 90 added and 5 deleted lines for tools/report_preflight.py and 6 added and 129 deleted for tests/test_falsifiable_card_contract.py, so the reader moved instead of being copied; no source or test file is created in the round, orchestration code grows 7,123 B of the guide's 8,500 B budget and the 4,324,000 B cap is unchanged.","rule":"Simplicity First","subject":"tools/report_preflight.py moved negative-control reader and tests/test_falsifiable_card_contract.py re-export"},{"decision":"pass","evidence":"Every changed path is a card-owned file, the cycle ledger, or one of the declared integration paths (CLAUDE.md, tests/fixtures/skill-behaviour/context-budget.json and tests/test_skill_behaviour.py from the context re-record, plus references/runtime-execution.md trimmed by repair 680b2dbb); version.txt and CHANGELOG.md are untouched and CLAUDE.md changes only the two figures of its context-ceiling sentence.","rule":"Surgical Changes","subject":"the 31-path changed union against the seven cards' owned paths and the declared integration paths"},{"decision":"pass","evidence":"close-round --final recorded 52 required readings, every one exit 0, including the OP-01 reading True True True over tools/wave_driver.py and tools/workflow_codex.py; the clean-clone whole-tree run at the result commit read Ran 7089 tests across 192 modules (0 failed), 36 above the 7,053 baseline, and the AST census over the changed test files names 36 added and 0 deleted tests.","rule":"Goal-Driven Execution","subject":"the 52 required readings and the whole-tree run at 38ebff43 for tools/wave_driver.py and tools/workflow_codex.py"}],"measurement":{"base":"a24ecb547ee4cf0626760f2be4e7a8836b71ee2c","changed_paths":[{"base":{"blob_oid":"04632be7181f9a8cf1ca7f459d552a2f9bf56054","bytes":81604,"sha256":"837434c64a035bbbdba8e93d9229ba498badb32d60e1d793c9bb357aee75efc5"},"head":{"blob_oid":"4f95d523948f91a0dccca87a4c411db66b0abf02","bytes":81604,"sha256":"2e94d23e000a405b71af0179e8a6166b0ccc82906e5622def327dcd304dbf384"},"old_path":"CLAUDE.md","path":"CLAUDE.md","status":"M"},{"base":{"blob_oid":"2760f00db82f96701258dd115585e2f9f89b9dfa","bytes":1732,"sha256":"57276dd333d847a1f40586aeb6b05bda1148bd422220590327709131cc48ddfb"},"head":{"blob_oid":"d0935a118da5faaceaf3013767eecd981796f414","bytes":2238,"sha256":"b564f89333e6ea2daf486f1ba9abf3efcdccec6107093aef8d28d4d8cb7efcd9"},"old_path":"docs/cycle-state/review-cycle-delivery-20261209-2225-ledger-20261209-2318.md","path":"docs/cycle-state/review-cycle-delivery-20261209-2225-ledger-20261209-2318.md","status":"M"},{"base":{"blob_oid":"a47bafcef18bacea633102f33e89e43d843f6abb","bytes":289538,"sha256":"6bc514edd2e3b0414d34cebfb228f3ed5f10a127b231a73000d8235fe7c8e5af"},"head":{"blob_oid":"898f5afb3bbab9bb1687f8153dd8ae57394fcdee","bytes":289826,"sha256":"f8b405b66d8b66fed4fd56b35a694409bd3fdc6210eec410193ff5d48a976627"},"old_path":"references/finding_guard.py","path":"references/finding_guard.py","status":"M"},{"base":{"blob_oid":"a1d0b43a25781c968a1110713c1fcee1f0928abd","bytes":24050,"sha256":"fd4de168574495eeeeceea4781288eeaeec004d0dc04e13783e1d4b7f11e4afd"},"head":{"blob_oid":"74dc2362ea9cc10432a62664e3348c79b1f6d30e","bytes":24323,"sha256":"fd54aa5c1d93fe508d92723b19246b3b675ec2a7f2b1e6986706e0351e787ad4"},"old_path":"references/implementation-report-authorship.md","path":"references/implementation-report-authorship.md","status":"M"},{"base":{"blob_oid":"edabd3218b8ad2d573fbcd972311fd9eadce05e4","bytes":87501,"sha256":"76d3e59ba7d6f546eb9d7eefb92896760fdb1d6e029a51a44e8434e48e31bc11"},"head":{"blob_oid":"c3b6e2142f6870beb0df41efbbec4b9773dc89b4","bytes":87498,"sha256":"bd518a7ef9b28f64179fbef44c6e384127692fb3422a6c07a169a22f6466375c"},"old_path":"references/runtime-execution.md","path":"references/runtime-execution.md","status":"M"},{"base":{"blob_oid":"33d778a945f3d98eed8df8763af6099f62e6e705","bytes":124379,"sha256":"8c06debb40372a5a61157888bac4a1eb4a14040bd568e20635cd720830a1158e"},"head":{"blob_oid":"fd193779cea3f84315750a9fd8348cdbdf6db305","bytes":124777,"sha256":"2f274d67760d851da2c75ce066f7dce3ea1c0d96de68fbf0941a0b657db6174d"},"old_path":"tests/fixtures/skill-behaviour/context-budget.json","path":"tests/fixtures/skill-behaviour/context-budget.json","status":"M"},{"base":{"blob_oid":"26092ffbae7f0f91ad8c7e41cf63109b35b8eed2","bytes":53695,"sha256":"75ab233acae1a60f612bdb5dca338f247d4f226375fe8f495d1040f5d54b9440"},"head":{"blob_oid":"e1d79204eb77d838d15c4a5cc268f5d48505399e","bytes":54468,"sha256":"c47f0b1fa0e65a02910b8f7357748e5b542952de87787fb336c484151c9accb6"},"old_path":"tests/test_delegated_pipeline_integrity.py","path":"tests/test_delegated_pipeline_integrity.py","status":"M"},{"base":{"blob_oid":"53f9cab370c782d9c36a55e08aa688560c19556f","bytes":68131,"sha256":"dff12a6e3bde5cb3b2878649764cdce3356c59c209cb3eff99615016ebaf7280"},"head":{"blob_oid":"3a143e6e161aea62613d2a1f47b583b76ce64bd4","bytes":71247,"sha256":"63e78901838966c87098bad815854f4b51fe40c6da290176ccb63dee0a652eb7"},"old_path":"tests/test_delegated_routing.py","path":"tests/test_delegated_routing.py","status":"M"},{"base":{"blob_oid":"ba4a15f70610d81e3f56fef7f294f90599d3b837","bytes":27561,"sha256":"481516ab620f604cf7e706616587c4193a14d3f87c91e358d659fa9899f6ce03"},"head":{"blob_oid":"ca2419911942838ab9a4b315f175dde1eeb371d7","bytes":28625,"sha256":"1f451a219f30a3fd87237378ea1f472ba33ff7db6cca6f52e648bced725bef18"},"old_path":"tests/test_direct_runner_e2e.py","path":"tests/test_direct_runner_e2e.py","status":"M"},{"base":{"blob_oid":"9600db6f42e2187e43dc0da8928711e28e860fcd","bytes":395458,"sha256":"1c7d36984256bb5ba98e0b6b205e30b5b88652cfc84c07044c30fcba9c85c98a"},"head":{"blob_oid":"3225e8973f3a695c0839a1829b7b0f25e9ceb318","bytes":389889,"sha256":"05d86d00f052186899aecd38ec01e9c7b88b8e399751960e9cbf6b110ecdfa3b"},"old_path":"tests/test_falsifiable_card_contract.py","path":"tests/test_falsifiable_card_contract.py","status":"M"},{"base":{"blob_oid":"5b5ad62f636d4d54b99c95698f683dc7adefb1b2","bytes":384453,"sha256":"a74e03ed12150ed66e21920cac0c603f38c3deef80a0e8502de45543ff010367"},"head":{"blob_oid":"142f8a89c7ab1f8314638b64aeb24e2aedb49985","bytes":391673,"sha256":"3bd0d4386b4938868f8cafda9a4feb55110bca64a087d0e74d6842dd81c24e5e"},"old_path":"tests/test_finding_guard.py","path":"tests/test_finding_guard.py","status":"M"},{"base":{"blob_oid":"e9cb84b0d4d9a01aa48e14a35d5a3d25f0ff06b8","bytes":73471,"sha256":"a14912b5c3a1c377125df1aeb1a538c2dbf916eccc025fc2e7bfef9b986f907f"},"head":{"blob_oid":"6dde24f0990ebc0df225bfa43ff139f9f3267f09","bytes":73472,"sha256":"b8a032c0a1e4adff75980422ed03b659d3ffccf7bdb010298f2d5526ed911a7a"},"old_path":"tests/test_implementation_authorship.py","path":"tests/test_implementation_authorship.py","status":"M"},{"base":{"blob_oid":"e366962c33b33cc2f2ae97d1b180c4886d961fec","bytes":175276,"sha256":"5d0c9e0f94a161b53b51a046b4c8e336e5c5eccf01ca70d869af6bc22118814d"},"head":{"blob_oid":"fdecc4420cbf75470e7ec1746deb4ffb00814b9d","bytes":175280,"sha256":"667cd4b96af465992e7f79cf426ef3637bdc5af02085f5c74e8e03ea0ff53f67"},"old_path":"tests/test_launch_preconditions.py","path":"tests/test_launch_preconditions.py","status":"M"},{"base":{"blob_oid":"749bee79bd69a8d7103ed1a285102758e0cdfeaa","bytes":190931,"sha256":"4ef4afaee0f23f005f2ef6cd0abcceb854209e339ca32669965d0107c96c18a7"},"head":{"blob_oid":"d4e553a684e3804a1141d1f55e3416688e6ca84f","bytes":192637,"sha256":"ed8d0862f651d26596570eae4d9984851567e8c60a11d949d826c8ba855da5cd"},"old_path":"tests/test_lifecycle_gate_dispatch.py","path":"tests/test_lifecycle_gate_dispatch.py","status":"M"},{"base":{"blob_oid":"c429ad1300be32e23d0d1302afad6db20e09dd2e","bytes":306051,"sha256":"580bd867c4e7c392b3997cecbc8ad99dc9345c34577db588393f42cb655d5b53"},"head":{"blob_oid":"4ca032046ed244624b63c632766e4c6ea7869270","bytes":306084,"sha256":"9a134b07f715f66fa8fd21eb873bf3a7e2935d18e7c153ae89fc21917bb0cc21"},"old_path":"tests/test_lightweight_contract.py","path":"tests/test_lightweight_contract.py","status":"M"},{"base":{"blob_oid":"52273deab4209ab52256d18d9feabac44260f461","bytes":126849,"sha256":"ae64d6acd913040a9b765319ab2ea97580270fd280d55c60290976da415b5cfa"},"head":{"blob_oid":"bccf50498442fd34346ce8f52e3d79fd1ccd384f","bytes":129857,"sha256":"65725dd3db2c632fdac3368f610902a0f3835a231624875634f100c5d6087792"},"old_path":"tests/test_report_preflight.py","path":"tests/test_report_preflight.py","status":"M"},{"base":{"blob_oid":"f3153944d704330dc90eedecdd31a02717de2b30","bytes":21729,"sha256":"8b729f291927c3e74e180939e1efa6888287373ac154da10efda167aa1875137"},"head":{"blob_oid":"a3794ac290d79fc2c18b0f7cecc663cb1f41e0c1","bytes":23563,"sha256":"d04228f6946f8618a0fbebf6093eba086cc77d9c2f9b41ff546e354fdf9db0cb"},"old_path":"tests/test_review_facts.py","path":"tests/test_review_facts.py","status":"M"},{"base":{"blob_oid":"b852eb58b418cd5c8478a6147ed64ec87668cd8a","bytes":639839,"sha256":"056d9b9b7a8a50c6b51b1053344892ad3e627dde90b69b7685f7baa1ea21568b"},"head":{"blob_oid":"686123b1c9e5dce38022ad3bd49b6074fd4807c7","bytes":639841,"sha256":"b2ceb425cb2eb5b2fe29fa4b92f4fc902d613c7ed714a09942f132763ac40755"},"old_path":"tests/test_runtime_execution_contract.py","path":"tests/test_runtime_execution_contract.py","status":"M"},{"base":{"blob_oid":"45f62bc0d10170c1224994a8c62483b79e405a3d","bytes":499414,"sha256":"5358b91a0d8ead42f7392e0da40da95ace35a10a608146535d1b50a461126c5a"},"head":{"blob_oid":"adb529377136046787827117009e5a01557e83e4","bytes":499414,"sha256":"3efd3b89ca14a4bda6236ec9f566ee2598011b7de463c44ae5ae2f73d101905e"},"old_path":"tests/test_skill_behaviour.py","path":"tests/test_skill_behaviour.py","status":"M"},{"base":{"blob_oid":"6c993a0230998d94620d7a7c9097106f680ffa2b","bytes":107841,"sha256":"fb576643a4fcaed762ff3eb63736f9a61fbf3ecb39dc31db8842fcb504bde3b7"},"head":{"blob_oid":"114c3425d1ec5f57eb3b69c524b415142ab018d8","bytes":109609,"sha256":"7b046951dce18b77e6a7d6b4d46e9d9a6df6eec54d92cf3babf8fbc321dbd0fe"},"old_path":"tests/test_tier_honouring.py","path":"tests/test_tier_honouring.py","status":"M"},{"base":{"blob_oid":"d65f0e0207f039395d7bf949de15683adee7cd96","bytes":310348,"sha256":"33c68b8ac1300c97ecc903ef8a744822835261ff736c1c865dfe0030b5caf63d"},"head":{"blob_oid":"ded223d0daadcd03a60632597159c9cf0b9edf08","bytes":314026,"sha256":"db6ab6202ebd2bf9f7b5b30121cfad8de2eb7e5fd951e9a7c8681f7e93adb100"},"old_path":"tests/test_wave_driver.py","path":"tests/test_wave_driver.py","status":"M"},{"base":{"blob_oid":"91efd9df6aa7598773c5dac9fff71dc5b4d4bc3a","bytes":373518,"sha256":"bdd5752765f7c61b944063b5e898193ba06f401af61cf72f6dd0d866dfad74fb"},"head":{"blob_oid":"4e0fc384e0aaac7e54e7f7e75e620628ff641682","bytes":377983,"sha256":"1d3f091b8d38714bf877da5358847a7ff0f056d9014e99ed74d30169f513b2d6"},"old_path":"tests/test_wave_driver_2.py","path":"tests/test_wave_driver_2.py","status":"M"},{"base":{"blob_oid":"1ce1a2e5463c41f93b1d184e239be29c0b49cb17","bytes":50217,"sha256":"77ffd97d623a553e3baa012d356d63bfc45c59446756704baab5d8d330773fc7"},"head":{"blob_oid":"c5351e0c20fcc711f4725c617b1c5eefe9c744c5","bytes":50333,"sha256":"310b180eee543e6879c60eee14096a368a95371bf78a3f4d7d2e7ec660986b7c"},"old_path":"tests/test_wave_driver_routes.py","path":"tests/test_wave_driver_routes.py","status":"M"},{"base":{"blob_oid":"5693cc4f66a5cb7fee0d14d7a547edf6b84230ef","bytes":163754,"sha256":"6418ae1d8bf3434391afc1b5f7064ac7e66928ac74f70c37e1ec489b4b1dcec5"},"head":{"blob_oid":"1f442d43d55a068181c3eab80b34ab4392dfb1d2","bytes":171990,"sha256":"5e1f3739bf09ad65ec396ede8089f6d3297c0decde86ab35b2aa7f315f51fc9b"},"old_path":"tests/test_workflow_codex.py","path":"tests/test_workflow_codex.py","status":"M"},{"base":{"blob_oid":"6226a33817de13c413acc32ab173455f4cdaccf2","bytes":100438,"sha256":"1fa88f433b51c45af8f2b63f3a6a9c078d02e8b7c22ca872ab4e53b525e75718"},"head":{"blob_oid":"787b540343ee94e48e9d7a12830d48703e0fbad7","bytes":104681,"sha256":"5cec0d684283635b5b56a9925b487f473786d3073ac09d4458a401c7a2c8ba97"},"old_path":"tests/test_writer_checks.py","path":"tests/test_writer_checks.py","status":"M"},{"base":{"blob_oid":"5972acabc0745c5242c269b4add214eed8cce04a","bytes":45196,"sha256":"68e7a6c7798b867f04a961458d3c316250deac2a826970a7895f703d2a291b9b"},"head":{"blob_oid":"0fdcf79eb7c3157dd1b081db83d671778502e0fc","bytes":45482,"sha256":"607a8205efabbdc30c53afa2efbc2703878be3d9bf34d0c8d40dda17fbbfd61a"},"old_path":"tools/delegated_routing.py","path":"tools/delegated_routing.py","status":"M"},{"base":{"blob_oid":"6d4c1c41e8e42c2483886907de74cf88f07e78ef","bytes":156850,"sha256":"c6323157c3397e82471d82b793e1a377498ee476d40a6324ee8a64676c91a6ac"},"head":{"blob_oid":"b08cd36c88a9099c57e76b36e0a672eea501747c","bytes":160344,"sha256":"76efd982d84836c0bc072d563ecb2fb32ba8d8e77c46e28459472808f4a32a57"},"old_path":"tools/report_preflight.py","path":"tools/report_preflight.py","status":"M"},{"base":{"blob_oid":"f74b71505a95ae1dbedab9c9fbe09a8f757333ee","bytes":10612,"sha256":"44f42903f9b085181ef28a92c8bd512a4324b115d40dffbe61e6fcf9e40c9865"},"head":{"blob_oid":"f4b05c45f7a99f3111198a16a1b0f2f6204ba963","bytes":10988,"sha256":"7886ae6a747b106f2fe729ccdbcc8185b56375b2220f4c5fe5398f5217cb36ac"},"old_path":"tools/review_facts.py","path":"tools/review_facts.py","status":"M"},{"base":{"blob_oid":"616352a53f6590ae1bd15e630ad739a736b31263","bytes":472616,"sha256":"8b7a676863f6ae9f64c58fe96e9701ee5107f0da467e09ecf3912dc10b8a69d1"},"head":{"blob_oid":"4605497099ac1aa4d311284947336cb0416c06b7","bytes":473537,"sha256":"8739f38daa0c1d9687ac31fef9c9b3b2546ae3c7b0fb8432f190991197f1b929"},"old_path":"tools/wave_driver.py","path":"tools/wave_driver.py","status":"M"},{"base":{"blob_oid":"57af5b6339a5cae3550b7b74c166397cf80296f0","bytes":105164,"sha256":"9fa90e2b3c9ae7c82ce77747a328246f86a50f04ff896621bda80daa57f9c556"},"head":{"blob_oid":"8b3f0151c9399e31e818a840b0d78595200a9213","bytes":106360,"sha256":"7301534b4de15d666e568c14096b19c0d9f26a95263f5fcd5210947f3fda82fc"},"old_path":"tools/workflow_codex.py","path":"tools/workflow_codex.py","status":"M"},{"base":{"blob_oid":"5b371c5ffb36fe924fdc40633df6664ce29f16cc","bytes":38570,"sha256":"78240ba352f992b3f0caeaa1d1bc8b767f3b472ff27bfb301d959b557993aa21"},"head":{"blob_oid":"17ec7a6bb23bbfc5029d2a11764470550cfd4c11","bytes":39132,"sha256":"9aeab7d47b771f777599d1006c77015d52cb74c64a58bcbf4c51be4c95b1727e"},"old_path":"tools/writer_checks.py","path":"tools/writer_checks.py","status":"M"}],"changed_source":[{"head":{"blob_oid":"898f5afb3bbab9bb1687f8153dd8ae57394fcdee","bytes":289826,"sha256":"f8b405b66d8b66fed4fd56b35a694409bd3fdc6210eec410193ff5d48a976627"},"metrics":{"code_lines":5519,"comment_lines":478,"comment_to_code":"478/5519","longest_comment_block":{"end":3797,"lines":36,"start":3762},"parser":"python-tokenize"},"path":"references/finding_guard.py","status":"M"},{"head":{"blob_oid":"e1d79204eb77d838d15c4a5cc268f5d48505399e","bytes":54468,"sha256":"c47f0b1fa0e65a02910b8f7357748e5b542952de87787fb336c484151c9accb6"},"metrics":{"code_lines":1213,"comment_lines":17,"comment_to_code":"17/1213","longest_comment_block":{"end":605,"lines":4,"start":602},"parser":"python-tokenize"},"path":"tests/test_delegated_pipeline_integrity.py","status":"M"},{"head":{"blob_oid":"3a143e6e161aea62613d2a1f47b583b76ce64bd4","bytes":71247,"sha256":"63e78901838966c87098bad815854f4b51fe40c6da290176ccb63dee0a652eb7"},"metrics":{"code_lines":1616,"comment_lines":20,"comment_to_code":"20/1616","longest_comment_block":{"end":672,"lines":2,"start":671},"parser":"python-tokenize"},"path":"tests/test_delegated_routing.py","status":"M"},{"head":{"blob_oid":"ca2419911942838ab9a4b315f175dde1eeb371d7","bytes":28625,"sha256":"1f451a219f30a3fd87237378ea1f472ba33ff7db6cca6f52e648bced725bef18"},"metrics":{"code_lines":738,"comment_lines":13,"comment_to_code":"13/738","longest_comment_block":{"end":37,"lines":3,"start":35},"parser":"python-tokenize"},"path":"tests/test_direct_runner_e2e.py","status":"M"},{"head":{"blob_oid":"3225e8973f3a695c0839a1829b7b0f25e9ceb318","bytes":389889,"sha256":"05d86d00f052186899aecd38ec01e9c7b88b8e399751960e9cbf6b110ecdfa3b"},"metrics":{"code_lines":8238,"comment_lines":332,"comment_to_code":"332/8238","longest_comment_block":{"end":5412,"lines":19,"start":5394},"parser":"python-tokenize"},"path":"tests/test_falsifiable_card_contract.py","status":"M"},{"head":{"blob_oid":"142f8a89c7ab1f8314638b64aeb24e2aedb49985","bytes":391673,"sha256":"3bd0d4386b4938868f8cafda9a4feb55110bca64a087d0e74d6842dd81c24e5e"},"metrics":{"code_lines":8437,"comment_lines":362,"comment_to_code":"362/8437","longest_comment_block":{"end":1479,"lines":18,"start":1462},"parser":"python-tokenize"},"path":"tests/test_finding_guard.py","status":"M"},{"head":{"blob_oid":"6dde24f0990ebc0df225bfa43ff139f9f3267f09","bytes":73472,"sha256":"b8a032c0a1e4adff75980422ed03b659d3ffccf7bdb010298f2d5526ed911a7a"},"metrics":{"code_lines":1652,"comment_lines":28,"comment_to_code":"28/1652","longest_comment_block":{"end":984,"lines":3,"start":982},"parser":"python-tokenize"},"path":"tests/test_implementation_authorship.py","status":"M"},{"head":{"blob_oid":"fdecc4420cbf75470e7ec1746deb4ffb00814b9d","bytes":175280,"sha256":"667cd4b96af465992e7f79cf426ef3637bdc5af02085f5c74e8e03ea0ff53f67"},"metrics":{"code_lines":3870,"comment_lines":86,"comment_to_code":"86/3870","longest_comment_block":{"end":590,"lines":7,"start":584},"parser":"python-tokenize"},"path":"tests/test_launch_preconditions.py","status":"M"},{"head":{"blob_oid":"d4e553a684e3804a1141d1f55e3416688e6ca84f","bytes":192637,"sha256":"ed8d0862f651d26596570eae4d9984851567e8c60a11d949d826c8ba855da5cd"},"metrics":{"code_lines":3918,"comment_lines":259,"comment_to_code":"259/3918","longest_comment_block":{"end":3376,"lines":31,"start":3346},"parser":"python-tokenize"},"path":"tests/test_lifecycle_gate_dispatch.py","status":"M"},{"head":{"blob_oid":"4ca032046ed244624b63c632766e4c6ea7869270","bytes":306084,"sha256":"9a134b07f715f66fa8fd21eb873bf3a7e2935d18e7c153ae89fc21917bb0cc21"},"metrics":{"code_lines":5940,"comment_lines":390,"comment_to_code":"390/5940","longest_comment_block":{"end":1820,"lines":20,"start":1801},"parser":"python-tokenize"},"path":"tests/test_lightweight_contract.py","status":"M"},{"head":{"blob_oid":"bccf50498442fd34346ce8f52e3d79fd1ccd384f","bytes":129857,"sha256":"65725dd3db2c632fdac3368f610902a0f3835a231624875634f100c5d6087792"},"metrics":{"code_lines":2833,"comment_lines":37,"comment_to_code":"37/2833","longest_comment_block":{"end":1002,"lines":3,"start":1000},"parser":"python-tokenize"},"path":"tests/test_report_preflight.py","status":"M"},{"head":{"blob_oid":"a3794ac290d79fc2c18b0f7cecc663cb1f41e0c1","bytes":23563,"sha256":"d04228f6946f8618a0fbebf6093eba086cc77d9c2f9b41ff546e354fdf9db0cb"},"metrics":{"code_lines":591,"comment_lines":0,"comment_to_code":"0/591","longest_comment_block":{"end":null,"lines":0,"start":null},"parser":"python-tokenize"},"path":"tests/test_review_facts.py","status":"M"},{"head":{"blob_oid":"686123b1c9e5dce38022ad3bd49b6074fd4807c7","bytes":639841,"sha256":"b2ceb425cb2eb5b2fe29fa4b92f4fc902d613c7ed714a09942f132763ac40755"},"metrics":{"code_lines":12272,"comment_lines":956,"comment_to_code":"956/12272","longest_comment_block":{"end":2844,"lines":54,"start":2791},"parser":"python-tokenize"},"path":"tests/test_runtime_execution_contract.py","status":"M"},{"head":{"blob_oid":"adb529377136046787827117009e5a01557e83e4","bytes":499414,"sha256":"3efd3b89ca14a4bda6236ec9f566ee2598011b7de463c44ae5ae2f73d101905e"},"metrics":{"code_lines":9982,"comment_lines":314,"comment_to_code":"314/9982","longest_comment_block":{"end":4073,"lines":13,"start":4061},"parser":"python-tokenize"},"path":"tests/test_skill_behaviour.py","status":"M"},{"head":{"blob_oid":"114c3425d1ec5f57eb3b69c524b415142ab018d8","bytes":109609,"sha256":"7b046951dce18b77e6a7d6b4d46e9d9a6df6eec54d92cf3babf8fbc321dbd0fe"},"metrics":{"code_lines":2513,"comment_lines":63,"comment_to_code":"63/2513","longest_comment_block":{"end":46,"lines":4,"start":43},"parser":"python-tokenize"},"path":"tests/test_tier_honouring.py","status":"M"},{"head":{"blob_oid":"ded223d0daadcd03a60632597159c9cf0b9edf08","bytes":314026,"sha256":"db6ab6202ebd2bf9f7b5b30121cfad8de2eb7e5fd951e9a7c8681f7e93adb100"},"metrics":{"code_lines":7135,"comment_lines":94,"comment_to_code":"94/7135","longest_comment_block":{"end":120,"lines":4,"start":117},"parser":"python-tokenize"},"path":"tests/test_wave_driver.py","status":"M"},{"head":{"blob_oid":"4e0fc384e0aaac7e54e7f7e75e620628ff641682","bytes":377983,"sha256":"1d3f091b8d38714bf877da5358847a7ff0f056d9014e99ed74d30169f513b2d6"},"metrics":{"code_lines":8791,"comment_lines":83,"comment_to_code":"83/8791","longest_comment_block":{"end":5048,"lines":4,"start":5045},"parser":"python-tokenize"},"path":"tests/test_wave_driver_2.py","status":"M"},{"head":{"blob_oid":"c5351e0c20fcc711f4725c617b1c5eefe9c744c5","bytes":50333,"sha256":"310b180eee543e6879c60eee14096a368a95371bf78a3f4d7d2e7ec660986b7c"},"metrics":{"code_lines":1167,"comment_lines":4,"comment_to_code":"4/1167","longest_comment_block":{"end":319,"lines":2,"start":318},"parser":"python-tokenize"},"path":"tests/test_wave_driver_routes.py","status":"M"},{"head":{"blob_oid":"1f442d43d55a068181c3eab80b34ab4392dfb1d2","bytes":171990,"sha256":"5e1f3739bf09ad65ec396ede8089f6d3297c0decde86ab35b2aa7f315f51fc9b"},"metrics":{"code_lines":3678,"comment_lines":58,"comment_to_code":"58/3678","longest_comment_block":{"end":2237,"lines":3,"start":2235},"parser":"python-tokenize"},"path":"tests/test_workflow_codex.py","status":"M"},{"head":{"blob_oid":"787b540343ee94e48e9d7a12830d48703e0fbad7","bytes":104681,"sha256":"5cec0d684283635b5b56a9925b487f473786d3073ac09d4458a401c7a2c8ba97"},"metrics":{"code_lines":2398,"comment_lines":62,"comment_to_code":"62/2398","longest_comment_block":{"end":405,"lines":3,"start":403},"parser":"python-tokenize"},"path":"tests/test_writer_checks.py","status":"M"},{"head":{"blob_oid":"0fdcf79eb7c3157dd1b081db83d671778502e0fc","bytes":45482,"sha256":"607a8205efabbdc30c53afa2efbc2703878be3d9bf34d0c8d40dda17fbbfd61a"},"metrics":{"code_lines":1071,"comment_lines":13,"comment_to_code":"13/1071","longest_comment_block":{"end":32,"lines":3,"start":30},"parser":"python-tokenize"},"path":"tools/delegated_routing.py","status":"M"},{"head":{"blob_oid":"b08cd36c88a9099c57e76b36e0a672eea501747c","bytes":160344,"sha256":"76efd982d84836c0bc072d563ecb2fb32ba8d8e77c46e28459472808f4a32a57"},"metrics":{"code_lines":3787,"comment_lines":74,"comment_to_code":"74/3787","longest_comment_block":{"end":3145,"lines":10,"start":3136},"parser":"python-tokenize"},"path":"tools/report_preflight.py","status":"M"},{"head":{"blob_oid":"f4b05c45f7a99f3111198a16a1b0f2f6204ba963","bytes":10988,"sha256":"7886ae6a747b106f2fe729ccdbcc8185b56375b2220f4c5fe5398f5217cb36ac"},"metrics":{"code_lines":273,"comment_lines":4,"comment_to_code":"4/273","longest_comment_block":{"end":19,"lines":2,"start":18},"parser":"python-tokenize"},"path":"tools/review_facts.py","status":"M"},{"head":{"blob_oid":"4605497099ac1aa4d311284947336cb0416c06b7","bytes":473537,"sha256":"8739f38daa0c1d9687ac31fef9c9b3b2546ae3c7b0fb8432f190991197f1b929"},"metrics":{"code_lines":11188,"comment_lines":207,"comment_to_code":"207/11188","longest_comment_block":{"end":207,"lines":11,"start":197},"parser":"python-tokenize"},"path":"tools/wave_driver.py","status":"M"},{"head":{"blob_oid":"8b3f0151c9399e31e818a840b0d78595200a9213","bytes":106360,"sha256":"7301534b4de15d666e568c14096b19c0d9f26a95263f5fcd5210947f3fda82fc"},"metrics":{"code_lines":2290,"comment_lines":50,"comment_to_code":"50/2290","longest_comment_block":{"end":67,"lines":5,"start":63},"parser":"python-tokenize"},"path":"tools/workflow_codex.py","status":"M"},{"head":{"blob_oid":"17ec7a6bb23bbfc5029d2a11764470550cfd4c11","bytes":39132,"sha256":"9aeab7d47b771f777599d1006c77015d52cb74c64a58bcbf4c51be4c95b1727e"},"metrics":{"code_lines":811,"comment_lines":95,"comment_to_code":"95/811","longest_comment_block":{"end":90,"lines":38,"start":53},"parser":"python-tokenize"},"path":"tools/writer_checks.py","status":"M"}],"head":"38ebff4361b7d779d2f2cd34302769d198b1d824","repository_distribution":{"longest_comment_block":{"count":283,"max":142,"median":"2/1","p90":11},"ratio":{"count":283,"max":"175/188","median":"4/369","p90":"9/148"}},"schema":"review-diff-measurement-v1"},"schema":"review-evidence-v1"}
```

## Full-gate runs

Acceptance sweep: the guide records `**Acceptance sweep:** none`, so no sweep ran in this round and the verifier owns any it needs. Both runs below are `round_evidence.py gate-run` records at the result commit `38ebff4361b7d779d2f2cd34302769d198b1d824`, taken by `close-round 3 --final` (run 2) on a clean clone; the full regression record is `close-round/full-gate.record.json` (SHA-256 c6df7b47a8b450879e3180530637eac14e593d752d2143545b8a79e973436845) and the quality-gate record `close-round/quality-gate.record.json` (SHA-256 eb6587de94a0f995c753317dd12246507226286d300684a4cc3c846a9742a8c6), both re-hashed by this author; the run environment values are in `close-round/full-gate.log.environment.json` (SHA-256 e00045a95bb8864ee4c0f84b5ed8e9309c12dbffaa76c5b2adcaafddeda244c8).

Whole-tree run (`Final tests:`):

```json
{"argv":["python3","tools/concurrent_test_run.py"],"ended_at":"2026-12-10T00:42:40Z","environment":{"CI":null,"LANG":"sha256:297f792bd0768734cdd318f150dea7c95b8ea4d5e61328884748382fc8e10a29","LC_ALL":null,"LC_CTYPE":null,"LIFECYCLE_GATE_SCOPE":null,"LIFECYCLE_GATE_STAGED_PATHS":null,"NODE_OPTIONS":null,"NODE_PATH":null,"PATH":"sha256:c9c3ea93fee70675b10247fe29bc79d42e01dc62a0f0696bf9c51db0a46818aa","PLUMBRULE_PYTHON":null,"PYTHONHASHSEED":null,"PYTHONHOME":null,"PYTHONPATH":null,"TZ":null,"VIRTUAL_ENV":null},"executables":{"git":{"path":"/usr/bin/git","sha256":"ed6f5284033aa2aae6a58427c25ba3ab119947b40365627b24e5d51a4b70a1cd"},"node":{"path":"/opt/homebrew/Cellar/node/26.13.1_4/bin/node","sha256":"baf711fcb4123b962f3bc68558ff3f757fdc1186964911d31f31f794a56df1c9"},"python3":{"path":"/opt/homebrew/Cellar/python@3.14/3.14.10/Frameworks/Python.framework/Versions/3.14/bin/python3.14","sha256":"5504147b44ff4544bb4f1039d2b4a7bed66aac3cfa4534471e32ef559687f28d"},"shellcheck":{"path":"/opt/homebrew/Cellar/shellcheck/0.12.0/bin/shellcheck","sha256":"6af507d793f62f5b3ba804d9cf270aa31fb54c6ab5647933205fc9f4db74109b"}},"exit":0,"gates":["full regression"],"last_line":"LANE modules=11 differential=0 held=0 stale=0 flaky=0","log_bytes":18163,"log_sha256":"60196cd1535647b03b26ed8f2c6586b07eabd11f684241c1808a9eecf5967567","measured":"38ebff4361b7d779d2f2cd34302769d198b1d824","pythons":{"python3":{"distributions":13,"distributions_sha256":"c705d8548cd876f8d9388e0c46724b8c39d7a7844d100ab3739365001b41c444","path":"/opt/homebrew/Cellar/python@3.14/3.14.10/Frameworks/Python.framework/Versions/3.14/bin/python3.14","version":"3.14.10 (main, Oct 25 2026, 17:12:00) [Clang 21.0.0 (clang-2100.3.34.2)]"}},"schema":"full-gate-run-v1","started_at":"2026-12-10T00:32:51Z"}
```

Quality gates (`CLAUDE.md` `## Quality gates`, run through `quality-gates.sh`, 11 gates, `QUALITY GATES OK`):

```json
{"argv":["/bin/sh","/Users/botmateusz/workspaces/claude/claude-skills/.plumbrule/tmp.noindex/waves/b8-w3/close-round/quality-gates.sh"],"ended_at":"2026-12-10T00:42:48Z","environment":{"CI":null,"LANG":"sha256:297f792bd0768734cdd318f150dea7c95b8ea4d5e61328884748382fc8e10a29","LC_ALL":null,"LC_CTYPE":null,"LIFECYCLE_GATE_SCOPE":null,"LIFECYCLE_GATE_STAGED_PATHS":null,"NODE_OPTIONS":null,"NODE_PATH":null,"PATH":"sha256:c9c3ea93fee70675b10247fe29bc79d42e01dc62a0f0696bf9c51db0a46818aa","PLUMBRULE_PYTHON":null,"PYTHONHASHSEED":null,"PYTHONHOME":null,"PYTHONPATH":null,"TZ":null,"VIRTUAL_ENV":null},"executables":{"/Users/botmateusz/workspaces/claude/claude-skills/.plumbrule/tmp.noindex/waves/b8-w3/close-round/quality-gates.sh":{"path":"/Users/botmateusz/workspaces/claude/claude-skills/.plumbrule/tmp.noindex/waves/b8-w3/close-round/quality-gates.sh","sha256":"d91adbc40d3fc57710a1febf7ab56ffca2e85efdc850af17f25c7c0be5e1e56a"},"/bin/sh":{"path":"/bin/sh","sha256":"f338dc2ba97328cb8aa29c57a348abf3267de71ef42ee1adf293b179542f2962"},"git":{"path":"/usr/bin/git","sha256":"ed6f5284033aa2aae6a58427c25ba3ab119947b40365627b24e5d51a4b70a1cd"},"node":{"path":"/opt/homebrew/Cellar/node/26.13.1_4/bin/node","sha256":"baf711fcb4123b962f3bc68558ff3f757fdc1186964911d31f31f794a56df1c9"},"shellcheck":{"path":"/opt/homebrew/Cellar/shellcheck/0.12.0/bin/shellcheck","sha256":"6af507d793f62f5b3ba804d9cf270aa31fb54c6ab5647933205fc9f4db74109b"}},"exit":0,"gates":["quality gates"],"last_line":"QUALITY GATES OK","log_bytes":8235,"log_sha256":"f0b006097cb5e88a1bcd3c8013a62ac4495e7ea9afe60efb79caee3aebaaa787","measured":"38ebff4361b7d779d2f2cd34302769d198b1d824","pythons":{"python3":{"distributions":13,"distributions_sha256":"c705d8548cd876f8d9388e0c46724b8c39d7a7844d100ab3739365001b41c444","path":"/opt/homebrew/Cellar/python@3.14/3.14.10/Frameworks/Python.framework/Versions/3.14/bin/python3.14","version":"3.14.10 (main, Oct 25 2026, 17:12:00) [Clang 21.0.0 (clang-2100.3.34.2)]"}},"schema":"full-gate-run-v1","started_at":"2026-12-10T00:42:40Z"}
```

The first whole-tree run of the close (`close-round-3-run-1.json`, ended 2026-12-10T00:30:18Z, log `close-round/full-gate.run-1.log` 20,028 B) failed `tests.test_context_budget_rerecord.ContextBudgetRerecordTests.test_explicit_provenance_advance_uses_two_real_committed_git_passes` at the head that preceded integration repair `680b2dbb`; it measured a tree this report does not describe and is recorded under `## Deviations from plan`.

## Architectural changes

Two mechanisms are new, matching the guide's `## New Patterns This Guide Introduces`; the table is unchanged.

- A delegated close receipt that carries the integrator's verdict and parsed rows (IMPL-1): `delegated_routing.remeasured` is the one reader of the integrator's saved return and `.integration.md` table, `workflow_codex.cleared` the one clearance predicate, and `_close_agent`'s receipt now carries `terminal_state`, `remeasurement` and `integration_rows`, which `stage_due`, `retain`, `tier_honouring.py check`, `wave_driver._delegated_unfixed_failed_cards` and the generated pipeline (`executorBlocked` beside `executorRequiresFix`) all read; a receipt without the keys, every close written before this round, keeps its old answer.
- A prospective report rule reached lazily by the guard, now carrying two readers (IMPL-3): `tools/report_preflight.py` hosts `negative_control_key_coverage_defects` beside the proxy readers, `draft_errors` and `finding_guard.py check` apply it to a new source report only, and `tests/test_falsifiable_card_contract.py` re-exports it.

Smaller changes: the writer-check `TMPDIR` outside the repository (IMPL-2), the flat root `.json` retained-evidence path (IMPL-4), the default verifier target outside the repository (IMPL-5), the plural layers and the 50-outlier cap of the review facts packet (IMPL-6) and the Claude `economy` row at Haiku 5.5 `high` with a dated reason (IMPL-7).

## Warnings

1. Code headroom: orchestration code is 4,321,451 B against the 4,324,000 B cap (2,549 B left, `skill_payload_budget.py` prints no `headroom:` line); the round grew it 7,123 B of the guide's 8,500 B budget, and the largest skill is `impl-verify` at 46,173 B under the 48,000 B target.
2. Context windows: the `review` maximum is 194,524 B and `delivery` 240,373 B at the result commit, each 3 B below the planning base; the headroom rule bounds `review` at 194,545 B, so 21 B remain before the ceiling must move, of which `tests.test_context_budget_rerecord`'s two-pass test itself adds 18 B. Any further byte on a `review`-family mandatory file needs a trim first; no ceiling was raised (B-08).
3. OP-04's source `Read how` prints `False True` at the result commit by construction (its first key compares `retained_evidence` with the enum value `retained-evidence`); only IMPL-4's corrected reading prints `True True`. The guide expected the closing outcome review to emit an `EFF-nn` for OP-04 unless the operator accepts the corrected reading by a decision row; that decision is open and keeps the cycle short of `cycle_complete` until made.
4. `docs/audits/operator-findings-20261205-1416-speed-defaults-16171.md#OP-02` (open, never carded) expects a writer check's temporary directory inside the checkout; after IMPL-2 its own reading moves away from its target on a host with a writable temporary directory, and `CLAUDE.md`'s Gotchas line that `writer_checks.py` puts `TMPDIR` inside the writer's worktree is stale. No card edits either (B-08).
5. Executor claims are values, not evidence: each executor return states its own Definition-of-Done count and `Tests: N new` (Agent 1 claimed 13 new tests, the census counts 12); the `implemented` outcomes rest on the 52 close-round readings, the integrators' re-run rows and the whole-tree run, never on those declarations.
6. Three integrators returned `REMEASUREMENT=FAIL` mid-wave (IMPL-4 a stale assertion, repaired; IMPL-5 a lint fixture that needs the skills-runtime interpreter; IMPL-7 five `ManagedCodexLauncherTests` that fail in the integrator's worktree location and at the base alike). The clean-clone whole-tree run at the result commit passes all three modules, so those readings are not the result commit's; the IMPL-7 `WRITER_TEST_SCOPE` failures appeared in the integrator's worktree and in a shared clone of the wave base but not in the final clean clone, and their cause was not isolated, so they may recur for another card run from a worktree under a run directory.
7. The whole-tree gate ran under the host default Node 26.13.1 (`/opt/homebrew/Cellar/node/26.13.1_4/bin/node`, from the gate record's executables), as the guide's environment note asks; a verifier that needs another Node runs its Node-bearing readers again.
8. `git branch --list 'worktree-wf_*'` lists one branch, `worktree-wf_9c42ab6d-952-8`, from an earlier run; it is not one of this round's three workflows and was left untouched.
9. Waves 1 and 2 ran no whole-tree gate: by the guide's rule the round takes one whole-tree run at the final integration commit, so their `Wave gate exit status` entries record the close's own `reach-default` run (129 modules in wave 1, 135 in wave 2) with that step's output size, and wave 3's the whole-tree log size.
10. The diff review evidence is measured from `a24ecb547ee4cf0626760f2be4e7a8836b71ee2c`, the wave 1 reservation commit every wave 1 writer started from, to the result commit; its comment decisions bind each changed source file's longest measured block, and every one of those blocks is unchanged by this diff.

## CLAUDE.md Changes Made

CLAUDE.md changed in one sentence, written by the final close's `context` step (`context_budget_rerecord.py apply --advance-provenance`, commits `6daaee03` and `38ebff43` after the earlier pair `fabd584b` and `6a9a3e48` was superseded by the repair): the `review` family maximum moved from 194,527 B to 194,524 B and the `delivery` maximum from 240,376 B to 240,373 B, with the matching `tests/fixtures/skill-behaviour/context-budget.json` and `tests/test_skill_behaviour.py` records. No `- Version:` line, architecture, convention or gotcha section was edited; the new delegated-clearance receipt keys, the prospective negative-control reader, the root retained-evidence path, the external writer `TMPDIR`, the default verifier target and the review facts cap are therefore not described in `CLAUDE.md` yet, and its Gotchas line on the writer `TMPDIR` is now stale. See Follow-up.

## Deviations from plan

1. Execution plan: three waves as planned (wave 1 Agent 1 native `high`; wave 2 Agents 2 to 5 economy on Codex Luna; wave 3 Agents 6 and 7 standard on Codex Luna), each wave one executor, no run mixing native and delegated writers; no routing retry or degradation. No executor declared a `FAILED` card.
2. Wave 2 close: run 1 (`close-round-2-run-1.json`, status partial) refused Agent 3 (IMPL-4) and Agent 5 (IMPL-6) with `DELEGATED_REMEASUREMENT_REQUIRED`, because `python3 -m unittest tests.test_lightweight_contract` had no successful `delegated-corpus` row at their final commits in the `writer_checks.py` ledger; the orchestrator took those rows (Agent 3 at `fc1408197dc1e46b290358509db48110cb80eef9`, Agent 5 at `b07f96a1c30576878d7e22c1401c5ce5a23e2fa4`, exit 0, 2026-12-09T23:27:29Z and 23:27:37Z) and run 2 closed ok. IMPL-4's integrator returned `REMEASUREMENT=FAIL` on one pre-existing assertion its own change contradicts and the fix stage repaired it in `tests/test_finding_guard.py` (commit `fc1408197dc1e46b290358509db48110cb80eef9`, integrated `5435a5be`); IMPL-5's integrator returned `REMEASUREMENT=FAIL` on a lint fixture that fails only under a `python3` without ruff, and its fix stage edited nothing and re-ran green.
3. Wave 3 close, IMPL-7: the integrator returned `REMEASUREMENT=FAIL` for five `tests.test_launch_preconditions.ManagedCodexLauncherTests` tests (`WRITER_TEST_SCOPE: brief differs from generated instructions`) that fail the same way at the wave base in a shared clone; the fix stage made no edit, noting a fixture/production brief-render mismatch as the likely class without isolating it. The executor also shortened the first sentence of `## Advisory calibration` (not named by the card, to save bytes) and updated the adjacent low-effort Haiku operator-pair refusal expectation because `low` is no longer a listed Claude combination for that pair.
4. Wave 3 close: run 1 (`close-round-3-run-1.json`) stopped at `full-gate`, `Ran 7089 tests in 429.3s across 192 modules (1 failed)`, the failing test being `tests.test_context_budget_rerecord.ContextBudgetRerecordTests.test_explicit_provenance_advance_uses_two_real_committed_git_passes` (the `review` window was 0 B because IMPL-7 grew `references/runtime-execution.md` by 16 B). Four orchestrator commits followed in two passes: the first re-record (`fabd584b`, `6a9a3e48`), then integration repair `680b2dbb18662326b2bb46f2753c113ec3aafb13` (`references/runtime-execution.md` 4 changed lines: condense the unread first sentence of `## Advisory calibration`, label the dated note, file 3 B below the planning base) and the second re-record (`6daaee03`, `38ebff43`); run 2 declared `--integration-path` and `--integration-repair` for `references/runtime-execution.md`, `CLAUDE.md`, `tests/fixtures/skill-behaviour/context-budget.json` and `tests/test_skill_behaviour.py` and closed ok. Three superseded captures are retained beside the live wave 3 capture.
5. Guide wave-2 expectation met: the wave 2 `economy` Claude stages resolved to Haiku 5.5 at `low` (IMPL-7 had not landed), as the guide's choice 4 states; a repair round prepared after this close resolves `economy` stages to Haiku 5.5 at `high`.
6. Version bump, `CHANGELOG.md` entry, `CLAUDE.md` `- Version:` line, merge to `main`, `./install.sh` and push were not done and were not owed: B-08 reserves them for the operator (`git diff --name-only 10a42c4f3693421d7d9a231a7e9b573d9d6bb505 HEAD -- version.txt CHANGELOG.md` prints nothing; `git merge-base --is-ancestor HEAD main` exits 1).
7. No card Definition of Done names a probe, so `## Card walk` and `## Probe results` are empty by design. No toolkit defect was met that needed a `toolkit-repair` intake; the IMPL-7 `WRITER_TEST_SCOPE` observation (Warnings 6) names no finding or intake ref because no repair was opened.
8. Two reading values differ from a plain read of the guide and are recorded rather than adjusted: IMPL-4's first reading prints `False True` (the guide's own base item 3 and `## Open at planning` say the source cell's first key cannot move) next to the corrected `True True`; IMPL-7's window reading prints `True True -3 -3`, two equal integers below the guide's 18 B bound because the repair left the file 3 B below the planning base.
9. IMPL-1's writer return says 13 new tests in five classes; the classes it names hold 1, 4, 4, 2 and 1 methods, 12 in all, and the whole-tree count rises by exactly 36 across the seven cards (12, 4, 8, 4, 5, 3 and 0), so 12 is the figure of record.
10. The wave 1 and wave 2 `Wave gate exit status` entries record the close's `reach-default` output size, not a whole-tree log, as Warnings 9 explains.

## Failed / skipped cards

None. All seven cards are `implemented` and every writer returned `terminal_state` `complete` with a `clean` workspace closeout; no card is failed, skipped or blocked.

## Suggested Memory Updates

None. Nothing about the user's working preferences was discovered in this round; the project lessons are under `## Warnings`.

## Follow-up

The integration capture is taken after every orchestrator commit the delegation it feeds will run above, and a further integration capture is owed before each admission-requiring delegation of the round, so a round with a verification and an outcome review takes two. The captures of this report cover waves 1 to 3 (wave 3 integration capture at `38ebff4361b7d779d2f2cd34302769d198b1d824`); the report commit and its verifier launch need their own.

Before verifier launch, run `python3 /Users/botmateusz/workspaces/claude/claude-skills-b8/tools/round_evidence.py admitted-state --probe --guide docs/impl-guides/operator-findings-20261209-2105-b8-luna-sandbox-and-cycle-fixes-impl-guide-20261209-2225.md --cards IMPL-1,IMPL-2,IMPL-3,IMPL-4,IMPL-5,IMPL-6,IMPL-7 …` at the report's HEAD (the remaining arguments are the orchestrator's), require exit 0, and use the three wave collections plus `operator-acts.json`, `--wave 3`, `--integration-base 38ebff4361b7d779d2f2cd34302769d198b1d824`, the four `--integration-path` and `--integration-repair` pairs and the `--gate-environment` and `--required-readings` of the close's `handover.md` `launch-verify` command.

- **Verify next:** in a fresh session run `/impl-verify docs/impl-guides/operator-findings-20261209-2105-b8-luna-sandbox-and-cycle-fixes-impl-guide-20261209-2225.md docs/impl-guides/operator-findings-20261209-2105-b8-luna-sandbox-and-cycle-fixes-impl-guide-20261209-2225-impl-report-20261210-0150.md` using this exact implementation-report path; never discover or substitute it.
- For the operator or orchestrator: update `CLAUDE.md` for the six mechanisms (Warnings 3 and 4 and the CLAUDE.md section above), decide OP-04's closing effect (Warnings 3), decide the version bump and `CHANGELOG.md` entry, and carry the review-family headroom (Warnings 2) into the next card that touches a `review`-family file.
- Run `/redo-code-review` after a major wave

## Implementation report authorship

```json
{"admission":{"finding_guard":0,"head":"38ebff4361b7d779d2f2cd34302769d198b1d824","preflight":0,"report_sha256":"e48991463ad41d5d78e063daf101484e13603323f2ca416a9c323627fd29e475"},"contract":{"runtime_execution_sha256":"bd518a7ef9b28f64179fbef44c6e384127692fb3422a6c07a169a22f6466375c","toolkit_commit":"38ebff4361b7d779d2f2cd34302769d198b1d824"},"decisions":{"card_outcomes":{"docs/impl-guides/operator-findings-20261209-2105-b8-luna-sandbox-and-cycle-fixes-impl-guide-20261209-2225.md#IMPL-1":"implemented","docs/impl-guides/operator-findings-20261209-2105-b8-luna-sandbox-and-cycle-fixes-impl-guide-20261209-2225.md#IMPL-2":"implemented","docs/impl-guides/operator-findings-20261209-2105-b8-luna-sandbox-and-cycle-fixes-impl-guide-20261209-2225.md#IMPL-3":"implemented","docs/impl-guides/operator-findings-20261209-2105-b8-luna-sandbox-and-cycle-fixes-impl-guide-20261209-2225.md#IMPL-4":"implemented","docs/impl-guides/operator-findings-20261209-2105-b8-luna-sandbox-and-cycle-fixes-impl-guide-20261209-2225.md#IMPL-5":"implemented","docs/impl-guides/operator-findings-20261209-2105-b8-luna-sandbox-and-cycle-fixes-impl-guide-20261209-2225.md#IMPL-6":"implemented","docs/impl-guides/operator-findings-20261209-2105-b8-luna-sandbox-and-cycle-fixes-impl-guide-20261209-2225.md#IMPL-7":"implemented"},"report_sha256":"e48991463ad41d5d78e063daf101484e13603323f2ca416a9c323627fd29e475","signer_run_id":"a08a8fa9ef1e5007f"},"schema":"implementation-report-authorship-v1","signer":{"launch_receipt":{"accepted_effort":"high","accepted_model":"claude-sonnet-5-5","issued_at":"2026-12-10T00:44:58.726Z","launch_sha256":"bd616fd2c20b9b0aace560a27eab2fe5d0c698701508123c6458945969cc025d","native_record":"/Users/botmateusz/.claude/projects/-Users-botmateusz-workspaces-claude-claude-skills-b8/795bbf36-1405-43f3-bbff-e11825158c9d/subagents/workflows/wf_590598a3-ae9/agent-a08a8fa9ef1e5007f.jsonl","no_history_run_id":"a08a8fa9ef1e5007f"},"resolution":{"arguments":{"effort":"high","model":"claude-sonnet-5-5"},"authority":"final","model_evidence":{"kind":"cache","payload":{"catalog":{"config":{"id":"cc","models":[{"capabilities":{"compass":true,"gsuite_tools":true,"mm_images":true,"mm_pdf":true,"web_search":true},"description":"For complex work and everyday tasks","fast_mode":{"name":"Fast mode","options":[{"id":"fast","name":"Enable fast mode","selector_label":"Fast"},{"id":"off","name":"Off"}],"type":"toggle"},"id":"claude-opus-5-5","min_claude_code_version":"2.1.280","name":"Opus 5.5","quick_select":true,"runtime":{"capabilities":["compass","gsuite_tools","mm_images","mm_pdf","web_search"],"default_effort":"medium","effort_levels":["low","medium","high","xhigh","max"],"family":"opus","image_limits":{"max_height":2576,"max_image_tokens":4784,"max_width":2576},"max_input_tokens":1000000,"max_output_tokens":128000},"section":"main","short_name":"Opus","thinking":{"description":"Higher effort means more thorough responses, but takes longer and uses your limits faster.","effort_options":[{"id":"low","name":"Low"},{"badge":{"message":"Recommended","variant":"neutral"},"id":"medium","name":"Medium"},{"id":"high","name":"High"},{"id":"xhigh","name":"Extra"},{"badge":{"message":"3.5\u00d7 or more usage","variant":"warning"},"id":"max","name":"Max","tooltip":{"content":"Claude thinks longer with Max effort and can consume 3.5\u00d7 or more usage than Medium."}}],"type":"effort"}},{"capabilities":{"compass":true,"gsuite_tools":true,"mm_images":true,"mm_pdf":true,"web_search":true},"description":"For your toughest challenges","fast_mode":{"name":"Fast mode","options":[{"id":"fast","name":"Enable fast mode","selector_label":"Fast"},{"id":"off","name":"Off"}],"type":"toggle"},"id":"claude-fable-5-2","min_claude_code_version":"2.1.290","name":"Fable 5.2","notice":{"banner_id":"model_usage_banner_subscription","cta":null,"is_dismissible":false,"text":"Fable is the most capable model and draws down usage much faster than Opus","title":null},"quick_select":true,"runtime":{"capabilities":["compass","gsuite_tools","mm_images","mm_pdf","org_locked_thinking","per_turn_effort","refusal_fallback","rejects_disabled_thinking","web_search"],"default_effort":"medium","default_output_tokens":128000,"effort_levels":["low","medium","high","xhigh","max"],"family":"fable","image_limits":{"max_height":2576,"max_image_tokens":4784,"max_width":2576},"max_input_tokens":1000000,"max_output_tokens":128000},"section":"main","short_name":"Fable","thinking":{"description":"Higher effort means more thorough responses, but takes longer and uses your limits faster.","effort_options":[{"id":"low","name":"Low"},{"badge":{"message":"Recommended","variant":"neutral"},"id":"medium","name":"Medium"},{"id":"high","name":"High"},{"id":"xhigh","name":"Extra"},{"id":"max","name":"Max","tooltip":{"content":"May use excessive tokens resulting in long response times and may hit token limits. Use sparingly for the hardest tasks."}}],"type":"effort"}},{"capabilities":{"compass":true,"gsuite_tools":true,"mm_images":true,"mm_pdf":true,"web_search":true},"description":"Most efficient for simpler tasks","id":"claude-sonnet-5-5","name":"Sonnet 5.5","quick_select":true,"runtime":{"capabilities":["compass","gsuite_tools","mm_images","mm_pdf","web_search"],"default_effort":"medium","effort_levels":["low","medium","high","xhigh","max"],"family":"sonnet","image_limits":{"max_height":2576,"max_image_tokens":4784,"max_width":2576},"max_input_tokens":1000000,"max_output_tokens":128000},"section":"main","short_name":"Sonnet","thinking":{"description":"Higher effort means more thorough responses, but takes longer and uses your limits faster.","effort_options":[{"id":"low","name":"Low"},{"badge":{"message":"Recommended","variant":"neutral"},"id":"medium","name":"Medium"},{"id":"high","name":"High"},{"id":"xhigh","name":"Extra"},{"id":"max","name":"Max","tooltip":{"content":"May use excessive tokens resulting in long response times and may hit token limits. Use sparingly for the hardest tasks."}}],"type":"effort"}},{"capabilities":{"compass":true,"gsuite_tools":true,"mm_images":true,"mm_pdf":true,"web_search":true},"description":"Fastest for quick answers","id":"claude-haiku-5-5","name":"Haiku 5.5","quick_select":true,"runtime":{"capabilities":["compass","gsuite_tools","mm_images","mm_pdf","web_search"],"default_effort":"medium","effort_levels":["low","medium","high","xhigh","max"],"family":"haiku","image_limits":{"max_height":2576,"max_image_tokens":4784,"max_width":2576},"max_input_tokens":1000000,"max_output_tokens":128000},"section":"main","short_name":"Haiku","thinking":{"description":"Higher effort means more thorough responses, but takes longer and uses your limits faster.","effort_options":[{"id":"low","name":"Low"},{"badge":{"message":"Recommended","variant":"neutral"},"id":"medium","name":"Medium"},{"id":"high","name":"High"},{"id":"xhigh","name":"Extra"},{"id":"max","name":"Max","tooltip":{"content":"May use excessive tokens resulting in long response times and may hit token limits. Use sparingly for the hardest tasks."}}],"type":"effort"}},{"capabilities":{"compass":true,"gsuite_tools":true,"mm_images":true,"mm_pdf":true,"web_search":true},"id":"claude-fable-5-1","min_claude_code_version":"2.1.251","name":"Fable 5.1","notice":{"banner_id":"model_usage_banner_subscription","cta":null,"is_dismissible":false,"text":"Fable is the most capable model and draws down usage much faster than Opus","title":null},"runtime":{"capabilities":["compass","gsuite_tools","mm_images","mm_pdf","web_search"],"default_effort":"high","effort_levels":["low","medium","high","xhigh","max"],"family":"fable","image_limits":{"max_height":2576,"max_image_tokens":4784,"max_width":2576},"max_input_tokens":1000000,"max_output_tokens":128000},"section":"overflow","short_name":"Fable","thinking":{"description":"Higher effort means more thorough responses, but takes longer and uses your limits faster.","effort_options":[{"id":"low","name":"Low"},{"id":"medium","name":"Medium"},{"badge":{"message":"Recommended","variant":"neutral"},"id":"high","name":"High"},{"id":"xhigh","name":"Extra"},{"id":"max","name":"Max","tooltip":{"content":"May use excessive tokens resulting in long response times and may hit token limits. Use sparingly for the hardest tasks."}}],"type":"effort"}},{"auto_permission_mode":"unavailable","auto_permission_mode_note":"Requires Claude 4.6 or newer","capabilities":{"compass":true,"gsuite_tools":true,"mm_images":true,"mm_pdf":true,"web_search":true},"id":"claude-haiku-4-5-20251001","name":"Haiku 4.5","runtime":{"capabilities":["compass","gsuite_tools","mm_images","mm_pdf","web_search"],"family":"haiku","image_limits":{"max_height":1568,"max_image_tokens":1568,"max_width":1568},"max_input_tokens":200000,"max_output_tokens":64000},"section":"overflow","short_name":"Haiku","thinking":{"type":"none"}},{"capabilities":{"compass":true,"gsuite_tools":true,"mm_images":true,"mm_pdf":true,"web_search":true},"id":"claude-sonnet-5","name":"Sonnet 5","runtime":{"capabilities":["compass","gsuite_tools","mm_images","mm_pdf","web_search"],"default_effort":"high","effort_levels":["low","medium","high","xhigh","max"],"family":"sonnet","image_limits":{"max_height":2576,"max_image_tokens":4784,"max_width":2576},"max_input_tokens":1000000,"max_output_tokens":128000},"section":"overflow","short_name":"Sonnet","thinking":{"description":"Higher effort means more thorough responses, but takes longer and uses your limits faster.","effort_options":[{"id":"low","name":"Low"},{"id":"medium","name":"Medium"},{"badge":{"message":"Recommended","variant":"neutral"},"id":"high","name":"High"},{"id":"xhigh","name":"Extra"},{"id":"max","name":"Max","tooltip":{"content":"May use excessive tokens resulting in long response times and may hit token limits. Use sparingly for the hardest tasks."}}],"type":"effort"}},{"capabilities":{"compass":true,"gsuite_tools":true,"mm_images":true,"mm_pdf":true,"web_search":true},"fast_mode":{"name":"Fast mode","options":[{"id":"fast","name":"Enable fast mode","selector_label":"Fast"},{"id":"off","name":"Off"}],"type":"toggle"},"id":"claude-opus-5","name":"Opus 5","runtime":{"capabilities":["compass","gsuite_tools","mm_images","mm_pdf","web_search"],"default_effort":"high","effort_levels":["low","medium","high","xhigh","max"],"family":"opus","image_limits":{"max_height":2576,"max_image_tokens":4784,"max_width":2576},"max_input_tokens":1000000,"max_output_tokens":128000},"section":"overflow","short_name":"Opus","thinking":{"description":"Higher effort means more thorough responses, but takes longer and uses your limits faster.","effort_options":[{"id":"low","name":"Low"},{"id":"medium","name":"Medium"},{"badge":{"message":"Recommended","variant":"neutral"},"id":"high","name":"High"},{"id":"xhigh","name":"Extra"},{"id":"max","name":"Max","tooltip":{"content":"May use excessive tokens resulting in long response times and may hit token limits. Use sparingly for the hardest tasks."}}],"type":"effort"}},{"capabilities":{"compass":true,"gsuite_tools":true,"mm_images":true,"mm_pdf":true,"web_search":true},"id":"claude-fable-5","name":"Fable 5","notice":{"banner_id":"model_usage_banner_subscription","cta":null,"is_dismissible":false,"text":"Fable is the most capable model and draws down usage much faster than Opus","title":null},"runtime":{"capabilities":["compass","gsuite_tools","mm_images","mm_pdf","web_search"],"default_effort":"high","effort_levels":["low","medium","high","xhigh","max"],"family":"fable","image_limits":{"max_height":2576,"max_image_tokens":4784,"max_width":2576},"max_input_tokens":1000000,"max_output_tokens":128000},"section":"overflow","short_name":"Fable","thinking":{"description":"Higher effort means more thorough responses, but takes longer and uses your limits faster.","effort_options":[{"id":"low","name":"Low"},{"id":"medium","name":"Medium"},{"badge":{"message":"Recommended","variant":"neutral"},"id":"high","name":"High"},{"id":"xhigh","name":"Extra"},{"id":"max","name":"Max","tooltip":{"content":"May use excessive tokens resulting in long response times and may hit token limits. Use sparingly for the hardest tasks."}}],"type":"effort"}},{"capabilities":{"compass":true,"gsuite_tools":true,"mm_images":true,"mm_pdf":true,"web_search":true},"id":"claude-opus-4-8","name":"Opus 4.8","runtime":{"capabilities":["compass","gsuite_tools","mm_images","mm_pdf","web_search"],"default_effort":"high","effort_levels":["low","medium","high","xhigh","max"],"family":"opus","image_limits":{"max_height":2576,"max_image_tokens":4784,"max_width":2576},"max_input_tokens":1000000,"max_output_tokens":128000},"section":"overflow","short_name":"Opus","thinking":{"description":"Higher effort means more thorough responses, but takes longer and uses your limits faster.","effort_options":[{"id":"low","name":"Low"},{"id":"medium","name":"Medium"},{"badge":{"message":"Recommended","variant":"neutral"},"id":"high","name":"High"},{"id":"xhigh","name":"Extra"},{"id":"max","name":"Max","tooltip":{"content":"May use excessive tokens resulting in long response times and may hit token limits. Use sparingly for the hardest tasks."}}],"type":"effort"}},{"capabilities":{"compass":true,"gsuite_tools":true,"mm_images":true,"mm_pdf":true,"web_search":true},"id":"claude-opus-4-7","name":"Opus 4.7","runtime":{"capabilities":["compass","gsuite_tools","mm_images","mm_pdf","web_search"],"default_effort":"xhigh","effort_levels":["low","medium","high","xhigh","max"],"family":"opus","image_limits":{"max_height":2576,"max_image_tokens":4784,"max_width":2576},"max_input_tokens":1000000,"max_output_tokens":128000},"section":"overflow","short_name":"Opus","thinking":{"description":"Higher effort means more thorough responses, but takes longer and uses your limits faster.","effort_options":[{"id":"low","name":"Low"},{"id":"medium","name":"Medium"},{"id":"high","name":"High"},{"badge":{"message":"Recommended","variant":"neutral"},"id":"xhigh","name":"Extra"},{"id":"max","name":"Max","tooltip":{"content":"May use excessive tokens resulting in long response times and may hit token limits. Use sparingly for the hardest tasks."}}],"type":"effort"}},{"capabilities":{"compass":true,"gsuite_tools":true,"mm_images":true,"mm_pdf":true,"web_search":true},"fast_mode":{"name":"Fast mode","options":[{"id":"fast","name":"Enable fast mode","selector_label":"Fast"},{"id":"off","name":"Off"}],"type":"toggle"},"id":"claude-opus-4-6","name":"Opus 4.6","runtime":{"capabilities":["compass","gsuite_tools","mm_images","mm_pdf","web_search"],"default_effort":"high","effort_levels":["low","medium","high","max"],"family":"opus","image_limits":{"max_height":1568,"max_image_tokens":1568,"max_width":1568},"max_input_tokens":1000000,"max_output_tokens":128000},"section":"overflow","short_name":"Opus","thinking":{"description":"Higher effort means more thorough responses, but takes longer and uses your limits faster.","effort_options":[{"id":"low","name":"Low"},{"id":"medium","name":"Medium"},{"badge":{"message":"Recommended","variant":"neutral"},"id":"high","name":"High"},{"id":"max","name":"Max","tooltip":{"content":"May use excessive tokens resulting in long response times and may hit token limits. Use sparingly for the hardest tasks."}}],"type":"effort"}},{"badge":{"message":"Available until December 17","variant":"neutral"},"capabilities":{"compass":true,"gsuite_tools":true,"mm_images":true,"mm_pdf":true,"web_search":true},"id":"claude-sonnet-4-6","name":"Sonnet 4.6","runtime":{"capabilities":["compass","gsuite_tools","mm_images","mm_pdf","web_search"],"default_effort":"high","effort_levels":["low","medium","high","max"],"family":"sonnet","image_limits":{"max_height":1568,"max_image_tokens":1568,"max_width":1568},"max_input_tokens":1000000,"max_output_tokens":128000},"section":"overflow","selector_badge":{"message":"Leaves Dec 17","variant":"neutral"},"short_name":"Sonnet","thinking":{"description":"Higher effort means more thorough responses, but takes longer and uses your limits faster.","effort_options":[{"id":"low","name":"Low"},{"id":"medium","name":"Medium"},{"badge":{"message":"Recommended","variant":"neutral"},"id":"high","name":"High"},{"id":"max","name":"Max","tooltip":{"content":"May use excessive tokens resulting in long response times and may hit token limits. Use sparingly for the hardest tasks."}}],"type":"effort"},"tooltip":{"content":"Sonnet 4.6 will be removed from Claude Code on December 17. We recommend switching to Sonnet 5.5."}}],"provider_alias_targets":{"fable":{"default":"claude-fable-5-2","per_provider":{"gateway":"claude-fable-5"}},"haiku":{"default":"claude-haiku-5-5"},"opus":{"default":"claude-opus-5-5","per_provider":{"anthropic_aws":"claude-opus-5-5","bedrock":"claude-opus-5-5","foundry":"claude-opus-4-6","gateway":"claude-opus-4-7","mantle":"claude-opus-5-5","vertex":"claude-opus-5-5"}},"sonnet":{"default":"claude-sonnet-5-5","per_provider":{"anthropic_aws":"claude-sonnet-4-6","gateway":"claude-sonnet-4-6"}}},"settings_vocabulary":{"create_mode":{"default":1},"effort_level":{"high":3,"low":1,"max":5,"medium":2,"xhigh":4},"thinking_mode":{"auto":2,"extended":1,"off":3}}},"state":{"id":"cc","model":"claude-opus-5-5","selection_source":"user_setting","thinking":{"effort":"high","type":"effort"},"thinking_by_model":[{"id":"claude-fable-5-2","thinking":{"effort":"high","type":"effort"}},{"id":"claude-opus-5-5","thinking":{"effort":"high","type":"effort"}},{"id":"claude-sonnet-5-5","thinking":{"effort":"medium","type":"effort"}},{"id":"claude-haiku-5-5","thinking":{"effort":"medium","type":"effort"}},{"id":"claude-fable-5-1","thinking":{"effort":"max","type":"effort"}},{"id":"claude-fable-5","thinking":{"effort":"max","mode":"auto","type":"effort_and_mode"}},{"id":"claude-opus-5","thinking":{"effort":"max","type":"effort"}},{"id":"claude-opus-4-8","thinking":{"effort":"xhigh","mode":"auto","type":"effort_and_mode"}},{"id":"claude-opus-4-7","thinking":{"effort":"xhigh","type":"effort"}},{"id":"claude-opus-4-6","thinking":{"effort":"high","type":"effort"}},{"id":"claude-sonnet-5","thinking":{"effort":"high","type":"effort"}},{"id":"claude-sonnet-4-6","thinking":{"effort":"high","type":"effort"}}]},"surface":"cc"},"fetchedAt":1796862093026,"staleAt":1796865373900,"version":2},"resolved_at":1796863491059.795,"schema":"claude-model-evidence-v1","sha256":"c913733c1a05245d138eb45af7a54821dd874d0e35311d3e083fe8f2d05402e0","source":"/Users/botmateusz/.claude/cache/model-catalog/d7940f60-0e63-4fb4-8fda-e5e3afdc8711-3bd68b91137a-cc.json"},"model_evidence_seconds_left":1882,"model_evidence_stale_at":"2026-12-10T01:16:13Z","placement":{"profile":"default","tier":"standard"},"profile":"default","resolved":{"effort":"high","model":"claude-sonnet-5-5"},"runtime":"claude-code","schema":"cardless-rung-v1","selectors":["model","effort"],"source":"contract","task_class":"synthesis/integration","tier":"standard"}}}
```

## Handoff
- Source: `docs/impl-guides/operator-findings-20261209-2105-b8-luna-sandbox-and-cycle-fixes-impl-guide-20261209-2225.md`
- Scope: `docs/impl-guides/operator-findings-20261209-2105-b8-luna-sandbox-and-cycle-fixes-impl-guide-20261209-2225.md#IMPL-1`, `docs/impl-guides/operator-findings-20261209-2105-b8-luna-sandbox-and-cycle-fixes-impl-guide-20261209-2225.md#IMPL-2`, `docs/impl-guides/operator-findings-20261209-2105-b8-luna-sandbox-and-cycle-fixes-impl-guide-20261209-2225.md#IMPL-3`, `docs/impl-guides/operator-findings-20261209-2105-b8-luna-sandbox-and-cycle-fixes-impl-guide-20261209-2225.md#IMPL-4`, `docs/impl-guides/operator-findings-20261209-2105-b8-luna-sandbox-and-cycle-fixes-impl-guide-20261209-2225.md#IMPL-5`, `docs/impl-guides/operator-findings-20261209-2105-b8-luna-sandbox-and-cycle-fixes-impl-guide-20261209-2225.md#IMPL-6`, `docs/impl-guides/operator-findings-20261209-2105-b8-luna-sandbox-and-cycle-fixes-impl-guide-20261209-2225.md#IMPL-7`
- State: implemented
- Evidence: result commit `38ebff4361b7d779d2f2cd34302769d198b1d824`; strongest test command `python3 tools/concurrent_test_run.py` → `Ran 7089 tests in 438.9s across 192 modules (0 failed)`, exit 0, and `quality-gates.sh` → `QUALITY GATES OK`
- Next: `/impl-verify docs/impl-guides/operator-findings-20261209-2105-b8-luna-sandbox-and-cycle-fixes-impl-guide-20261209-2225.md docs/impl-guides/operator-findings-20261209-2105-b8-luna-sandbox-and-cycle-fixes-impl-guide-20261209-2225-impl-report-20261210-0150.md`
