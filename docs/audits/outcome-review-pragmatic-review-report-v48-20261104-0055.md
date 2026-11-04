# Outcome Review — pragmatic-review-report-v48

## Review moment
- **Date:** 2026-11-04 00:54:16
- **Branch:** none — the dedicated clean clone `/Users/botmateusz/workspaces/claude/claude-skills/.plumbrule/tmp.noindex/evidence/c23-1612-20261103/outcome-target-17` is detached at `8eb74d3b99631a19b92dfc3b84092886fc086e19`, so `git branch --show-current` prints nothing
- **Commit:** `8eb74d3b99631a19b92dfc3b84092886fc086e19` — docs: observe O(1) of the 16.12.0 second delivery after its verification
- **Source report:** `docs/audits/pragmatic-review-report-v48.md`
- **Mode:** closing
- **Verification report:** `docs/impl-guides/pragmatic-review-report-v48-impl-guide-20261103-1910-verify-report-20261103-2258.md`
- **Closing report:** `docs/impl-guides/pragmatic-review-report-v48-impl-guide-20261103-1910-verify-report-20261103-2258.md`
- **Guide:** `docs/impl-guides/pragmatic-review-report-v48-impl-guide-20261103-1910.md`. This is the one guide the closing report's Handoff Source names; the other two members are the round-1 implementation report and `none` for the previous verification-chain head. The source's one finding has one card: `IMPL-1` sources `CR-01`.
- **Scoped findings:** none — closing
- **Scoped card evidence:** none — closing
- **Closing-chain fold:** the guide's chain holds one verification, the closing head (round 1 of 5, committed in `e63c406b`, measured at `d3ebe4cd0da1decc7d0402ae014362ed638c8152`). It marks `IMPL-1` `verified` and carries no `IV-nn` row. `python3 references/finding_guard.py cards --root .` at `8eb74d3b99631a19b92dfc3b84092886fc086e19` reads `IMPL-1` `verified` (`implemented`, `verified`).
- **Effect-readings reuse:** admissible but not taken. The closing head's `## Effect readings` row for `docs/audits/pragmatic-review-report-v48.md#CR-01` carries a Read how equal to the source row's and the value `OK` at `d3ebe4cd0da1decc7d0402ae014362ed638c8152`. `git diff --name-only d3ebe4cd0da1decc7d0402ae014362ed638c8152 8eb74d3b99631a19b92dfc3b84092886fc086e19 -- tools/wave_driver.py tests/test_wave_driver.py tests/test_protected_runtime_record.py tests/test_protected_codex_flow.py` prints nothing; the whole diff lists only the closing verification report and two cycle-state files. The finding was nevertheless read fresh in this session, with a revert control.
- **Findings:** 1 in source — 1 freshly measured, 0 reused achieved, 0 excluded; classes: 1 achieved, 0 A, 0 B, 0 C, 0 not read
- **Reviewer:** Claude (outcome-review skill)
- **Toolkit version:** 16.12.0
- **Protected admission:** `resolved_model=claude-opus-5-5`; `resolved_effort=high`; `expected_base=8eb74d3b99631a19b92dfc3b84092886fc086e19`; `no_history_run_id=a2405e65532d3c138`; `execution_owner=outcome:eec1e166a75e23ab9221c0f610029b1f`; `verdict_owner=verdict:eec1e166a75e23ab9221c0f610029b1f`. The full recomputed envelope:
  - `task_class=outcome measurement`; `route=standard/promoted` (`reasoning_tier=standard`, `required_reasoning_tier=standard`, `start_profile=promoted`); `authority=final`; `invocation_mode=closing`; `provenance=verification`.
  - `capability=full-route worker-protocol transport plus the generated protected dispatch payload (protected-dispatch-request-v1, complete original reads); read-only on the target checkout`.
  - Workspace: the dedicated clean clone is read-only for the reviewer, with no edits, no staging and no commits. The reading and the collision reading ran in a `git clone --shared` scratch clone, and the revert control in a second one. The draft and its preflight live under `/Users/botmateusz/workspaces/claude/claude-skills/.plumbrule/tmp.noindex/evidence/c23-1612-20261103/records.noindex/launch-outcome-17/outcome`.
  - `started_head=8eb74d3b99631a19b92dfc3b84092886fc086e19`; `recovered_head=8eb74d3b99631a19b92dfc3b84092886fc086e19`; `recovery_action=none`; `canonical_cwd=/Users/botmateusz/workspaces/claude/claude-skills/.plumbrule/tmp.noindex/evidence/c23-1612-20261103/outcome-target-17`. `head_tree` and `index_tree` are both `20494227f8c3a314c923cc000c940eee30b73a20` (`git rev-parse HEAD^{tree}`, `git write-tree`); `git status --porcelain` printed 0 lines before admission and after the readings, so staged, tracked-diff and untracked sets are empty.
  - `no_history_semantic_inputs`: the ordered invocation `/outcome-review docs/audits/pragmatic-review-report-v48.md docs/impl-guides/pragmatic-review-report-v48-impl-guide-20261103-1910-verify-report-20261103-2258.md` and the three-path source tuple (12,533 B, 41,146 B and 43,647 B, each re-hashed equal to the envelope's SHA-256 and read in full, in that order), plus the untrusted-content rule. No implementation reasoning was supplied.
  - `mechanical_launch_envelope`: the dispatch envelope of `/Users/botmateusz/workspaces/claude/claude-skills/.plumbrule/tmp.noindex/evidence/c23-1612-20261103/records.noindex/launch-outcome-17/prompt.txt` (33,566 B, SHA-256 `eeb8396b594fe75abf2760e608a6850c88207103de0168df8a555da0379a8177`, re-hashed). The launch call was Workflow `agent(prompt, {label, phase, model, effort})` with `model` `opus` and `effort` `high` (`args.json`). `launch_preconditions.py --root <canonical cwd> --expected-base 8eb74d3b99631a19b92dfc3b84092886fc086e19 --admission-collection …/launch-outcome-17/merged-collection.json` was re-run and exited 0. The worker protocol digest `999e27ff71aa4266475afa21d331b60e5f55e60ede173c4f4515a7c1f2c5d1ae` was recomputed from the resolved toolkit and matched.
  - `writer_terminal_evidence`: 5 admitted writers, each complete with a clean closeout and joined before admission: the IMPL-1 executor `01a1a31a-f395-7ec3-bea8-eacaea3ddc39`, `orchestrator:integration-w1-03f5bea31262`, `orchestrator:integration-final-d3ebe4cd0da1`, `orchestrator:outcome-gap-3-8eb74d3b9963` and this launch's no-op `orchestrator:outcome-eec1e166a75e23ab9221c0f610029b1f`. `fallback=none`; `escalation=none`.
  - The commands, all exit 0: `round_evidence.py admitted-state --root <canonical cwd> --guide docs/impl-guides/pragmatic-review-report-v48-impl-guide-20261103-1910.md --cards IMPL-1 --head 8eb74d3b99631a19b92dfc3b84092886fc086e19 --runtime claude-code --orchestrator-runtime claude-code --execution-owner outcome:eec1e166a75e23ab9221c0f610029b1f --verdict-owner verdict:eec1e166a75e23ab9221c0f610029b1f --output …/outcome/state.json` over the four collections the envelope names, with this run's native record (`agent-a2405e65532d3c138.jsonl`). Then `protected_runtime_record.py --runtime claude-code --native … --state … --dispatch-calls …/launch-outcome-17/dispatch-calls.json --launch-context …/launch-outcome-17/launch-context.json` produced the `direct-protected-admission-v2` record below. `protected_runtime_record.py --validate` over that record, with the dedicated clone as root, printed `valid`.
  - No harness-constraint carrier was supplied, so no constraint validation was owed.
- **Routing receipt:**
  - Source and open set: `docs/audits/pragmatic-review-report-v48.md` (the second 16.12.0 delivery's only root), against the closing chain head `docs/impl-guides/pragmatic-review-report-v48-impl-guide-20261103-1910-verify-report-20261103-2258.md`. `finding_guard.py open --root .` at `8eb74d3b99631a19b92dfc3b84092886fc086e19` prints `open findings: 56 / 1691`, with no finding of this source and no IV of the guide.
  - Route: task class `outcome measurement`, route `standard/promoted`, authority `final`, capability as above, rung `claude-opus-5-5` at `high`. The expected base and the started HEAD are both `8eb74d3b99631a19b92dfc3b84092886fc086e19`.
  - Workspace: the dedicated clean clone, read-only.
  - Owners: execution `outcome:eec1e166a75e23ab9221c0f610029b1f`, verdict `verdict:eec1e166a75e23ab9221c0f610029b1f`.
  - Fallback none; escalation none.
- **Concurrent-pair collisions:** guide `docs/impl-guides/pragmatic-review-report-v48-impl-guide-20261103-1910.md` over its one round, `3c177025ff89a190ce8cf9c6fd9957a78a298975..e63c406b8746f0b04bab3adc3cdc78fbd6ec876a` (the guide's adding commit to the closing verification's commit, 4 commits), verbatim: `0 collisions`; `corpus: 0 concurrent pairs`; `shared-file arm: 0 pairs share a declared file`; `subject arm: 0 commits name two or more cards`. Neither arm could fire over this range: the plan's one wave has one agent carrying one card, so no concurrent pair exists.
- **Cost vector:**
  - Tokens of this launch, as the last usage record of each distinct message id in its native record (`agent-a2405e65532d3c138.jsonl`) through 2026-11-03T23:55:25.008Z: input 74, output 15,345, cache creation 185,224 and cache read 4,857,955, over 37 messages. The tail after that instant is not counted: report assembly, preflight, the staged gate and return.
  - Spend: `unavailable`, because the record carries no price.
  - Wall clock: 233 s from the launch's first record (2026-11-03T23:51:31.676Z) to that instant.
  - Coordination: one Workflow launch, no sub-agent, no handoff, no retry.
  - Local counts: 1 fresh reading (1.304 s) and 1 revert control (1.314 s), with no whole-tree run.
  - Prompt/context bytes: dispatch payload 33,566 B; source tuple 97,326 B.

## Protected independent admission

```json
{"admission_started_at":"2026-11-03T23:51:35.723Z","admitted_writer_rows":[{"final_head":"839c36f79a0d4f6de584976cce28362c9e2ffa13","joined_at":"2026-11-03T20:49:18.023195+00:00","owner":"01a1a31a-f395-7ec3-bea8-eacaea3ddc39","terminal_receipt":{"actual_changed_paths":["tests/test_protected_codex_flow.py","tests/test_protected_runtime_record.py","tests/test_wave_driver.py","tools/wave_driver.py"],"cards":["IMPL-1"],"collector_status":"normal","expected_base":"4dbb946db3c5d26977e139b5abd7c6cf8da101b7","final_head":"839c36f79a0d4f6de584976cce28362c9e2ffa13","owner":"01a1a31a-f395-7ec3-bea8-eacaea3ddc39","schema":"worker-terminal-receipt-v1","terminal_state":"complete","workspace_closeout":"clean"},"terminal_state":"complete","workspace_closeout":"clean"},{"final_head":"d3ebe4cd0da1decc7d0402ae014362ed638c8152","joined_at":"2026-11-03T21:48:44.861888+00:00","owner":"orchestrator:integration-final-d3ebe4cd0da1","terminal_receipt":{"actual_changed_paths":["docs/impl-guides/pragmatic-review-report-v48-impl-guide-20261103-1910-impl-report-20261103-2245.md"],"cards":[],"collector_status":"normal","expected_base":"03f5bea31262a46e730dcceb3c4563da3dc39841","final_head":"d3ebe4cd0da1decc7d0402ae014362ed638c8152","owner":"orchestrator:integration-final-d3ebe4cd0da1","schema":"worker-terminal-receipt-v1","terminal_state":"complete","workspace_closeout":"clean"},"terminal_state":"complete","workspace_closeout":"clean"},{"final_head":"03f5bea31262a46e730dcceb3c4563da3dc39841","joined_at":"2026-11-03T20:49:19.801127+00:00","owner":"orchestrator:integration-w1-03f5bea31262","terminal_receipt":{"actual_changed_paths":["tests/test_protected_codex_flow.py","tests/test_protected_runtime_record.py","tests/test_wave_driver.py","tools/wave_driver.py"],"cards":[],"collector_status":"normal","expected_base":"4dbb946db3c5d26977e139b5abd7c6cf8da101b7","final_head":"03f5bea31262a46e730dcceb3c4563da3dc39841","owner":"orchestrator:integration-w1-03f5bea31262","schema":"worker-terminal-receipt-v1","terminal_state":"complete","workspace_closeout":"clean"},"terminal_state":"complete","workspace_closeout":"clean"},{"final_head":"8eb74d3b99631a19b92dfc3b84092886fc086e19","joined_at":"2026-11-03T23:51:23.894769+00:00","owner":"orchestrator:outcome-eec1e166a75e23ab9221c0f610029b1f","terminal_receipt":{"actual_changed_paths":[],"cards":[],"collector_status":"no-op","expected_base":"8eb74d3b99631a19b92dfc3b84092886fc086e19","final_head":"8eb74d3b99631a19b92dfc3b84092886fc086e19","owner":"orchestrator:outcome-eec1e166a75e23ab9221c0f610029b1f","schema":"worker-terminal-receipt-v1","terminal_state":"complete","workspace_closeout":"clean"},"terminal_state":"complete","workspace_closeout":"clean"},{"final_head":"8eb74d3b99631a19b92dfc3b84092886fc086e19","joined_at":"2026-11-03T23:51:22.396138+00:00","owner":"orchestrator:outcome-gap-3-8eb74d3b9963","terminal_receipt":{"actual_changed_paths":["docs/cycle-state/evidence/round-1/review-cycle-delivery-20261103-1910-ledger-20261103-2126-open-refs-1.json","docs/cycle-state/review-cycle-delivery-20261103-1910-ledger-20261103-2126.md","docs/impl-guides/pragmatic-review-report-v48-impl-guide-20261103-1910-verify-report-20261103-2258.md"],"cards":[],"collector_status":"normal","expected_base":"d3ebe4cd0da1decc7d0402ae014362ed638c8152","final_head":"8eb74d3b99631a19b92dfc3b84092886fc086e19","owner":"orchestrator:outcome-gap-3-8eb74d3b9963","schema":"worker-terminal-receipt-v1","terminal_state":"complete","workspace_closeout":"clean"},"terminal_state":"complete","workspace_closeout":"clean"}],"direct_launch_receipt":{"accepted_effort":"high","accepted_model":"claude-opus-5-5","admitted_writer_owners":["01a1a31a-f395-7ec3-bea8-eacaea3ddc39","orchestrator:integration-final-d3ebe4cd0da1","orchestrator:integration-w1-03f5bea31262","orchestrator:outcome-eec1e166a75e23ab9221c0f610029b1f","orchestrator:outcome-gap-3-8eb74d3b9963"],"execution_owner":"outcome:eec1e166a75e23ab9221c0f610029b1f","expected_base":"8eb74d3b99631a19b92dfc3b84092886fc086e19","issued_at":"2026-11-03T23:51:35.723Z","no_history_run_id":"a2405e65532d3c138","verdict_owner":"verdict:eec1e166a75e23ab9221c0f610029b1f"},"dispatch_payload_binding":{"envelope_sha256":"cf87a181971792e5e5c08ea7aa8a60ee88ce3d24c82543efd72aa2e8ae8a5d69","expected_base":"8eb74d3b99631a19b92dfc3b84092886fc086e19","instruction_sha256":"a763dd7c20268445efa962c435a6c4e64e6e368ffbc2e4eaf7315f1cb70b3688","native_message":"opaque","payload_bytes":33566,"payload_encoding":"plaintext-utf8","payload_sha256":"eeb8396b594fe75abf2760e608a6850c88207103de0168df8a555da0379a8177","protocol_sha256":"999e27ff71aa4266475afa21d331b60e5f55e60ede173c4f4515a7c1f2c5d1ae","schema":"protected-payload-binding-v1","source_tuple":[{"bytes":12533,"path":"docs/audits/pragmatic-review-report-v48.md","sha256":"59da706a25d65d6d86ee20efa3e9261830b570834e1fb524691677e8866e978b"},{"bytes":41146,"path":"docs/impl-guides/pragmatic-review-report-v48-impl-guide-20261103-1910-verify-report-20261103-2258.md","sha256":"b03fada2a433cb0d2b8444204b5ee4314467a60196afa7e8ca68477f2a641677"},{"bytes":43647,"path":"docs/impl-guides/pragmatic-review-report-v48-impl-guide-20261103-1910.md","sha256":"b8f9527eeae81cc44d6cc911791aeab00471c05d83d96078531761d891dc7cd6"}],"toolkit_root":"/Users/botmateusz/workspaces/claude/claude-skills-overhead-cuts"},"schema":"direct-protected-admission-v2","verifier_resolved_effort":"high","verifier_resolved_model":"claude-opus-5-5"}
```

## Measurements

| Finding | Class | Observable | Value at emission | Value now | Read how |
|---|---|---|---|---|---|
| `docs/audits/pragmatic-review-report-v48.md#CR-01` | achieved | `judgment_tier_fields` returns the attempted card's tier from its execution-plan agent line over a one-card guide whose card line carries trailing rationale and whose agent line says `reasoning: high`, returning `{'reasoning_tier': 'high', 'required_reasoning_tier': 'high'}` without raising | At `525a2670ec766bc56e2577894a4a3ee3e792eec9` the test is absent. With only the test added it reads `FAILED (errors=1)`, and with the prototype `OK` (`Ran 1 test`) | exit 0, `Ran 1 test in 1.304s`, `OK`. Control: the same command, with only `tools/wave_driver.py` restored from the planning base `416bcea2fea4cbb89c0d5b525be0551c6bd5d26d`, exits 1 with `FAILED (errors=1)`, ending `tools.wave_driver.WaveDriverError: WAVE_DRIVER_JUDGMENT: IMPL-1 needs exactly one reasoning tier`: the restored card-line `re.findall` refuses the rationale-carrying card line, exactly as the source's revert probe states. Measured now at `8eb74d3b99631a19b92dfc3b84092886fc086e19` | From the repository root: `python3 -m unittest tests.test_wave_driver.LaunchVerifyTests.test_judgment_tier_fields_read_the_execution_plan_agent_tier`. The observable is the exit status of the test the card writes. Revert probe: with the card-line `re.findall` restored, it errors with `WaveDriverError: WAVE_DRIVER_JUDGMENT: IMPL-1 needs exactly one reasoning tier` |

How the reading ran:
- Value now is the result line and exit status of the Read how, run once and serially at `8eb74d3b99631a19b92dfc3b84092886fc086e19`.
- It ran in a `git clone --shared` scratch clone of the dedicated clone (`/Users/botmateusz/workspaces/claude/claude-skills/.plumbrule/tmp.noindex/evidence/c23-1612-20261103/records.noindex/launch-outcome-17/outcome/rc`), clean before and after.
- The interpreter was `/usr/local/bin/python3` (Python 3.14.5), with `PYTHONPATH=/Users/botmateusz/.claude/skills-runtime/lib/python3.14/site-packages`, `VIRTUAL_ENV` unset and `markdown_it` and `coverage` importable. No gate was running on the host (no `concurrent_test_run` process; load averages 6.73, 3.33, 3.22).
- The observable is unittest's own result line, an exact structural reading.

How the control ran:
- The revert control ran in a second scratch clone (`…/launch-outcome-17/outcome/ctl`) at the same commit.
- It restored the whole production file from the planning base. Over `416bcea2fea4cbb89c0d5b525be0551c6bd5d26d..8eb74d3b99631a19b92dfc3b84092886fc086e19`, `tools/wave_driver.py` carries only `IMPL-1`'s change (`03f5bea3`, 8 insertions and 11 deletions), so the restore removes exactly the card's change and brings back the card-line `re.findall`.
- The change was undone with `git checkout HEAD -- tools/wave_driver.py`, and `git status --porcelain` read 0 lines afterwards.
- The control reddens the reading, so the `OK` above is caused by the delivered change.

The production text behind the reading, read at `8eb74d3b99631a19b92dfc3b84092886fc086e19` (`git diff 416bcea2 8eb74d3b -- tools/wave_driver.py`): `judgment_tier_fields` no longer runs `re.findall(r"(?m)^\*\*Reasoning tier:\*\*\s*(\S+)\s*$", body)` over the card body and no longer carries the `has invalid reasoning tier` branch. After the `unknown card` check it reads `agents = tier.read_plan(plan_reading_text(guide_text))` once and takes each card's `assigned_tier` from the one agent line naming it, refusing `{card} needs exactly one reasoning tier` otherwise. The `economy` → `standard` floor and the strongest-tier result are unchanged.

## Reused scoped achievements (closing only)

| Finding | Scoped report | Named measured commit | Covering cards and declared scope | Scope-change evidence |
|---|---|---|---|---|

No scoped outcome review of this source exists, so nothing is reused.

## Excluded from measurement

| Finding | Reason | Evidence |
|---|---|---|

No finding of this source is excluded. Its one finding is closed by a `verified` card, and it is neither still open nor decided.

## Findings

| ID | Class | Severity | Closed finding | Card | Problem | Recommendation |
|----|-------|----------|----------------|------|---------|----------------|

## Expected effects

| Finding | Observable | Read how | Value at emission |
|---|---|---|---|

## Next step

None. The measured effect is achieved, so nothing carries forward.

## Handoff
- Source: `docs/audits/pragmatic-review-report-v48.md`, `docs/impl-guides/pragmatic-review-report-v48-impl-guide-20261103-1910-verify-report-20261103-2258.md`
- Scope: none
- State: `reviewed`
- Evidence: `8eb74d3b99631a19b92dfc3b84092886fc086e19`; the Read how command of `docs/audits/pragmatic-review-report-v48.md` `## Expected effects`, `CR-01`, run from the repository root under the published gate's interpreter, with one revert control
- Next: none
