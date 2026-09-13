*plumbrule v15.0.0*

# Outcome Review — shared AI memory review v1

## Review moment

- **Date:** 2026-09-13 12:02:00 +0200
- **Branch:** `worktree-wf_826bed57-2a1-1`
- **Commit:** `71be3e68d347024e27c8ebd2c1c6fe5495911625` — chore(release): 15.0.0
- **Source report:** `docs/audits/vault-review-report-v1.md`
- **Closing report:** `docs/impl-guides/round-29-flow-enforcement-impl-guide-20260910-0910-verify-report-20260910-2029.md`
- **Guide:** `docs/impl-guides/round-29-flow-enforcement-impl-guide-20260910-0910.md` — the sole guide named by the closing report's five-field Handoff. Its single card `IMPL-6` names `VAULT-04`, `VAULT-05` and `VAULT-08` in its own `**Source:**` field; no finding-to-card mapping was inferred.
- **Stable cycle tuple:** Goal doc `docs/impl-guides/operator-findings-20260904-2115-session-close-impl-guide-20260904-2155-goal.md`; First guide `docs/impl-guides/operator-findings-20260904-2115-session-close-impl-guide-20260904-2155.md`; Parent cycle `docs/impl-guides/review-cycle-delivery-20260904-2130.md`; severity floor `medium`; start profile `default`. Read from the closing report's own `## Verification moment` and confirmed byte-identical in the guide header.
- **Findings:** 8 in source — 4 measured, 4 excluded (closed by a different closing report: 4).
- **Reviewer:** Claude (outcome-review skill)
- **Toolkit version:** 15.0.0
- **Protected admission:** `direct-protected-admission-v2` admitted and validated. `python3 tools/protected_runtime_record.py --runtime claude --native <this launch's own record> --state <admitted-state.json> --dispatch-calls <verifier-calls.json>` exited 0, and `--validate ... --root "$PWD"` printed `valid`, exit 0. `python3 tools/round_evidence.py admitted-state ...` exited 0 first. The canonical compact object is pasted byte-verbatim below.
- **Protected envelope:** task_class `outcome measurement`; authority `final`; route `standard/promoted`; capability independent effect measurement over a read-only checkout plus read-only SSH readings on the round's pinned host; reasoning_tier `high`; required_reasoning_tier `high`; start_profile `default`; workspace_mode isolated harness worktree cut from `origin/main`, with every `Read how` executed on the bot host and every mutation confined to disposable clones under `/private/tmp`; expected_base `71be3e68d347024e27c8ebd2c1c6fe5495911625`; started_head `71be3e68d347024e27c8ebd2c1c6fe5495911625` — already equal to the expected base with a clean tree, so the recovery contract's PROCEED branch applied and no fast-forward was needed; canonical_cwd `/Users/mkoslacz/Workspaces/claude/claude-skills/.claude/worktrees/wf_826bed57-2a1-1`; protocol digest `sha256:ab8db6cb12da7ba31a78774b998a33e2436db667f18ca8602f36b481b2c8c660` recomputed from `references/worker-execution-protocol.md` in this checkout and matched against the launch prefix before any work; no_history_run_id `a1e17fdc0c28475e9`, whose `agentId` equals its own record file name and whose first `user` record begins with this launch's `Worker protocol:` line; writer_terminal_evidence two code-owned `worker-terminal-receipt-v1` receipts, both terminal before admission; execution_owner `outcome:r29-claude-20260913`; verdict_owner `verdict:r29-outcome-claude-20260913`; fallback `none`; escalation `none`. Bindings: `resolved_model` = `claude-opus-5`, `resolved_effort` = `xhigh`, `expected_base` = `71be3e68d347024e27c8ebd2c1c6fe5495911625`, `no_history_run_id` = `a1e17fdc0c28475e9`, `execution_owner` = `outcome:r29-claude-20260913`, `verdict_owner` = `verdict:r29-outcome-claude-20260913`.
- **Routing receipt:** Source set for this run: `docs/audits/vault-review-report-v1.md`, paired with the closing report `docs/impl-guides/round-29-flow-enforcement-impl-guide-20260910-0910-verify-report-20260910-2029.md` and the guide `docs/impl-guides/round-29-flow-enforcement-impl-guide-20260910-0910.md` its five-field Handoff names. Both source paths were supplied explicitly and every artifact was read in full under `references/untrusted-content.md`; the closing report's own readings were treated as conformance evidence and none of its values entered this report. **This is one launch and one admission serving three source reports** — the same `direct-protected-admission-v2` object below appears in all three, and each report reconciles exactly one source report's finding list. `python3 references/finding_guard.py open --root .` was run by me and returned `open findings: 42 / 1210`, exit 0, retained at `/private/tmp/claude-501/-Users-mkoslacz-Workspaces-claude-claude-skills/ac0d8518-b78a-4cdd-8380-1f1df41cbe74/scratchpad/r29-outcome/open-set.txt`; no `VAULT-nn` ref appears in that set, so all eight are closed; the closing report marks `IMPL-6` `verified`.  Route `standard/promoted`; authority `final`; capability independent effect measurement; rung `high` / `claude-opus-5` / `xhigh`. Expected base `71be3e68d347024e27c8ebd2c1c6fe5495911625`; started HEAD `71be3e68d347024e27c8ebd2c1c6fe5495911625`, clean, so the recovery contract's PROCEED branch applied. Workspace: an isolated harness worktree for reading and report authoring; every `Read how` executed on the bot host `botmateusz@macbook-bot-mateusz`, whose worktree `/Users/botmateusz/workspaces/claude/claude-skills-worktrees/review-cycle-r29-20260910` was verified `git status --porcelain` empty at `71be3e68d347024e27c8ebd2c1c6fe5495911625` before and after my work, with 0 untracked bytes; every mutation ran in a disposable `git clone --local` under `/private/tmp`. **Round evidence collection:** the exact command in `/private/tmp/claude-501/-Users-mkoslacz-Workspaces-claude-claude-skills/ac0d8518-b78a-4cdd-8380-1f1df41cbe74/scratchpad/r29-outcome/collection-command.txt` was re-run verbatim by me on the bot host against admitted HEAD `71be3e68d347024e27c8ebd2c1c6fe5495911625`; exit 0, stdout 20,274 B, SHA-256 `0ce167693bf795a2809c644af1c6b2c2db97feb4296985064fff257c15044773` — byte-identical to the collection my `admitted-state` consumed. Execution owner `outcome:r29-claude-20260913`; verdict owner `verdict:r29-outcome-claude-20260913`; no fallback, no escalation, no retry rung. **One divergence from the brief that launched me, stated because it changed what I measured.** The launch brief said this source report carries no `## Expected effects` section and that its three closed refs therefore take the skill's one-row class-C path. The artifact does not support that: it carries a `## Expected Effects` section at line 63 with a four-cell row for every one of its eight findings, including all three closed here. What is true is narrower and is reported below as an observation — the heading is spelled with a capital `E`, and `references/finding_guard.py:1822` matches the literal `## Expected effects`, so the checker has never seen this section and never enforced its shape. A section the checker cannot see is still a section a third party can follow, so Step 2 found admissible rows and I measured them rather than declaring a defect that is not there. Every reading below is mine. A second divergence: the brief said the report's other findings are excluded as still open or not carded; `VAULT-02` is neither — it is closed by an operator `landed` decision row, which `outcome-review/SKILL.md` explicitly does **not** exclude, so it is measured here from its own `Read how` and `Value at decision` cells.
- **Concurrent-pair collisions:** `0 collisions`; `corpus: 1 concurrent pairs`; `shared-file arm: 0 pairs share a declared file`; `subject arm: 0 commits name two or more cards`. Step 6's exact recipe ran from my checkout against `docs/impl-guides/round-29-flow-enforcement-impl-guide-20260910-0910.md` and `eb47b34b6d4656a3d3d185de835aa03e363e3a06..71be3e68d347024e27c8ebd2c1c6fe5495911625`, exit 0, retained at `/private/tmp/claude-501/-Users-mkoslacz-Workspaces-claude-claude-skills/ac0d8518-b78a-4cdd-8380-1f1df41cbe74/scratchpad/r29-outcome/concurrent-pairs.txt`. **Both arm figures are `0`, so neither arm could fire over this range**: the one concurrent pair is `IMPL-5`+`IMPL-6` in wave 1, whose declared file sets are disjoint, and no commit subject in the range names two cards. The `0 collisions` is therefore a corpus boundary, not a checked-and-sound packing verdict.
- **Cost vector:** The cost dimension is **prompt/context bytes**, and the exact figure is the bound protected payload's own byte count: **39,980 B**, SHA-256 `4fc1aabb79ab91e588397b591fc636653c7b3cf1e4fa944589a07650ce3ed437`, read from `/private/tmp/claude-501/-Users-mkoslacz-Workspaces-claude-claude-skills/ac0d8518-b78a-4cdd-8380-1f1df41cbe74/scratchpad/r29-outcome/binding.json`. The message actually delivered to me is 40,413 B, SHA-256 `8a8e136f305c580aab67063e273d6b1f47b7c60923c7cfae87c9e1058da69988`, of which the bound payload is a byte-exact prefix and the only remainder is the harness's own 433-B isolation notice, SHA-256 `3bb55ea72a014a2874553d913b5579f18c25127f3bc0b69b2ec5230e8f3178dd`. Tokens, read natively from this launch's own record and not estimated, summed over its 236 `assistant` records (every one `claude-opus-5` / `xhigh`): `input_tokens` 472, `cache_creation_input_tokens` 1,678,505, `cache_read_input_tokens` 50,678,468, `output_tokens` 89,013. Money `unavailable` — this runtime exposes no spend figure to me and none is estimated. Wall clock: admission established at `2026-09-13T09:23:23.937Z`; the readings ran from then to this report. Coordination: 0 sub-agent launches, 0 handoffs, 0 waits on peers, 0 retries; 2 admitted writers, both terminal before admission. Counted locally: 1 protected-admission record produced and validated, 1 round-evidence collection re-run byte-identically, 4 disposable clones created under `/private/tmp` and never a mutation inside a tracked checkout, 1 managed-probe allocation (the `IV-01` constructed reading) whose owner closed out clean.

## Protected independent admission

```json
{"admission_started_at":"2026-09-13T09:23:23.937Z","admitted_writer_rows":[{"final_head":"7f13b7da96be76565620f28e0eff36e6f34febaa","joined_at":"2026-09-10T10:48:45.220416+00:00","owner":"01a08aa2-b2cc-7fb3-a150-efb74686934b","terminal_receipt":{"actual_changed_paths":["references/review-cycle-phase-contract.py","tests/test_codex_thread.py","tests/test_context_packet.py","tests/test_launch_preconditions.py","tests/test_lifecycle_gate_dispatch.py","tests/test_protected_runtime_record.py","tests/test_review_cycle_phase_contract.py","tests/test_round_close.py","tests/test_runtime_execution_contract.py","tools/codex_thread.py","tools/context_packet.py","tools/launch_preconditions.py","tools/lifecycle_gate_dispatch.py","tools/protected_runtime_record.py","tools/review_evidence.py","tools/round_close.py"],"cards":["IMPL-1","IMPL-2","IMPL-3","IMPL-4"],"collector_status":"bounded-shutdown","expected_base":"861b47ff9a85c977a169945759d3b1d7b8fea838","final_head":"7f13b7da96be76565620f28e0eff36e6f34febaa","owner":"01a08aa2-b2cc-7fb3-a150-efb74686934b","schema":"worker-terminal-receipt-v1","terminal_state":"blocked","workspace_closeout":"clean"},"terminal_state":"blocked","workspace_closeout":"clean"},{"final_head":"71be3e68d347024e27c8ebd2c1c6fe5495911625","joined_at":"2026-09-13T09:18:22.453034+00:00","owner":"orchestrator:integration-r29","terminal_receipt":{"actual_changed_paths":["AGENTS.md","CHANGELOG.md","CLAUDE.md","brain-memory/SKILL.md","brain-memory/setup/README.md","brain-memory/setup/doctor.sh","brain-memory/setup/session_quality.py","docs/cycle-state/review-cycle-delivery-20260904-2130-decisions-20260904-2130.md","docs/cycle-state/review-cycle-delivery-20260904-2130-failures-20260904-2130.md","docs/cycle-state/review-cycle-delivery-20260904-2130-stages-20260904-2130.md","docs/handover/round-29-paused-20260910-1238.md","docs/impl-guides/round-29-flow-enforcement-impl-guide-20260910-0910-impl-report-20260910-1919.md","docs/impl-guides/round-29-flow-enforcement-impl-guide-20260910-0910-verify-report-20260910-2029.md","extended-code-review/SKILL.md","hooks/pre-commit","impl-verify/SKILL.md","latest-changes-review/SKILL.md","progress-status/SKILL.md","references/continuous-mode.md","references/memory-schema.md","references/prototype-delivery-phase-machine.md","references/review-areas.md","references/runtime-execution.md","references/worker-execution-protocol.md","review-cycle/SKILL.md","start-impl/SKILL.md","tests/fixtures/skill-behaviour/context-budget.json","tests/test_brain_memory_contract.py","tests/test_brain_memory_setup_contract.py","tests/test_codex_wave.py","tests/test_context_packet.py","tests/test_dependency_contract.py","tests/test_gate_reader_scope_contract.py","tests/test_lifecycle_gate_dispatch.py","tests/test_managed_probe_entrypoint_contract.py","tests/test_memory_curate_terminal_gate.py","tests/test_probe_runner.py","tests/test_report_content_contract.py","tests/test_report_content_contract_2.py","tests/test_review_cycle_phase_contract.py","tests/test_review_evidence.py","tests/test_round_close.py","tests/test_runtime_execution_contract.py","tests/test_skill_behaviour.py","tests/test_tests_review_contract.py","tests/test_wave_driver.py","tools/codex_thread.py","tools/codex_wave.py","tools/context_packet.py","tools/lifecycle_gate_dispatch.py","tools/protected_runtime_record.py","tools/review_evidence.py","tools/round_close.py","tools/wave_driver.py","version.txt"],"cards":[],"collector_status":"normal","expected_base":"7f13b7da96be76565620f28e0eff36e6f34febaa","final_head":"71be3e68d347024e27c8ebd2c1c6fe5495911625","owner":"orchestrator:integration-r29","schema":"worker-terminal-receipt-v1","terminal_state":"complete","workspace_closeout":"clean"},"terminal_state":"complete","workspace_closeout":"clean"}],"direct_launch_receipt":{"accepted_effort":"xhigh","accepted_model":"claude-opus-5","admitted_writer_owners":["01a08aa2-b2cc-7fb3-a150-efb74686934b","orchestrator:integration-r29"],"execution_owner":"outcome:r29-claude-20260913","expected_base":"71be3e68d347024e27c8ebd2c1c6fe5495911625","issued_at":"2026-09-13T09:23:23.937Z","no_history_run_id":"a1e17fdc0c28475e9","verdict_owner":"verdict:r29-outcome-claude-20260913"},"dispatch_payload_binding":{"envelope_sha256":"7f6707c86fbec3c5c6cb6d2b7f863e73348ccc6e8e2670b6befeb930ab587e42","expected_base":"71be3e68d347024e27c8ebd2c1c6fe5495911625","instruction_sha256":"6659c55378168de6a45556e152fc2b341a41b7041cd2acf566b99ed2c15bbae9","native_message":"opaque","payload_bytes":39980,"payload_encoding":"plaintext-utf8","payload_sha256":"4fc1aabb79ab91e588397b591fc636653c7b3cf1e4fa944589a07650ce3ed437","protocol_sha256":"ab8db6cb12da7ba31a78774b998a33e2436db667f18ca8602f36b481b2c8c660","schema":"protected-payload-binding-v1","source_tuple":[{"bytes":12329,"path":"docs/audits/operator-findings-20260910-0900-flow-enforcement.md","sha256":"3f425ba0da8f17f9bf7c7017052574a925200d3333808fc8ad3c9e077e6ddd27"},{"bytes":24738,"path":"docs/audits/vault-review-report-v1.md","sha256":"70a0da8d809f3b6e4c8104cc16b1361b2f3d5a4db55be4ecbabc34f56532dd19"},{"bytes":60340,"path":"docs/impl-guides/operator-findings-20260830-1244-learning-ingest-impl-guide-20260830-1406-verify-report-20260830-2318-iv-guide-20260831-0002-verify-report-20260831-2049-iv-guide-20260831-2118-verify-report-20260831-2339.md","sha256":"f5a8fdb3a52de694fda0794f9170ab430d853cdb1cd8c67bb4a171ae6788d023"},{"bytes":126483,"path":"docs/impl-guides/round-29-flow-enforcement-impl-guide-20260910-0910-verify-report-20260910-2029.md","sha256":"3d6b6e8c1095016c2be4f74a46791312f69d5b23f81fdb8155ac5341e8554856"},{"bytes":44516,"path":"docs/impl-guides/round-29-flow-enforcement-impl-guide-20260910-0910.md","sha256":"1e12a73b1ebe6ccc2be2bb28993600f3e74e5db674c1314c21ccc9043a6a7c4b"},{"bytes":95102,"path":"docs/impl-guides/round-29-flow-enforcement-impl-guide-20260910-0910-impl-report-20260910-1919.md","sha256":"71a8c6dd1585ea0ea1154b1a092dcaa8dc27b7284bd9a9dacc8a5085da71b0ab"},{"bytes":5514,"path":"docs/impl-guides/operator-findings-20260904-2115-session-close-impl-guide-20260904-2155-goal.md","sha256":"736a42fd4f3a766385822a5af30714a96b221d4eb84d86e1c3826a0cf1c9ab08"},{"bytes":26912,"path":"docs/impl-guides/operator-findings-20260904-2115-session-close-impl-guide-20260904-2155.md","sha256":"93064627b74215994b6a005be236449647a47decacf967a47fcb6dd96c16fe0c"},{"bytes":12020,"path":"docs/impl-guides/review-cycle-delivery-20260904-2130.md","sha256":"f556058c3d72eec286da343d3e271571dd5d9f7a34b32998495f43f7d8b09889"}],"toolkit_root":"/Users/mkoslacz/Workspaces/claude/claude-skills-worktrees/review-cycle-r29-20260910"},"schema":"direct-protected-admission-v2","verifier_resolved_effort":"xhigh","verifier_resolved_model":"claude-opus-5"}
```

## Measurable set

The source report's finding list, the current open set, this exact guide's card source
and this exact closing report's card outcome were reconciled in that order, and every
one of the eight findings is either measured or excluded with a named reason.

| Source finding | Closed by | Outcome |
|---|---|---|
| `docs/audits/vault-review-report-v1.md#VAULT-02` | `docs/audits/operator-decisions-20260910-0025.md` operator `landed` decision row | landed — measured here, per the skill's `landed` clause |
| `docs/audits/vault-review-report-v1.md#VAULT-04` | `docs/impl-guides/round-29-flow-enforcement-impl-guide-20260910-0910.md#IMPL-6` | verified |
| `docs/audits/vault-review-report-v1.md#VAULT-05` | `docs/impl-guides/round-29-flow-enforcement-impl-guide-20260910-0910.md#IMPL-6` | verified |
| `docs/audits/vault-review-report-v1.md#VAULT-08` | `docs/impl-guides/round-29-flow-enforcement-impl-guide-20260910-0910.md#IMPL-6` | verified |
| `docs/audits/vault-review-report-v1.md#VAULT-01`, `#VAULT-03`, `#VAULT-06`, `#VAULT-07` | cards of the `merged-review-v5` guide chain | closed by a different closing report — excluded |

### An observation about this report's expected-effects section

`docs/audits/vault-review-report-v1.md` spells its heading `## Expected Effects`. `references/finding_guard.py`
tests `"## Expected effects" not in lines` — a literal, case-sensitive match — so the
checker has never seen this section. The four-cell shape, the one-row-per-finding rule
and the no-duplicate-subject rule were therefore never enforced on these eight rows,
and a later reader that asks the checker rather than the file will conclude the section
is absent and classify the whole report class C. The rows themselves are admissible and
were followed here. This is a defect of the source report's heading, not of any of the
three findings measured below, so it mints no `EFF-nn` row; it is recorded so the
operator can decide whether the reader should fold the heading's case.

## Measurements

Every value below came from a command I ran now, on the bot host, against the live
vault `/Users/botmateusz/workspaces/obsidian/brain` read-only and the pinned worktree. No value was taken from the guide,
the implementation report or the closing report.

| Finding | Class | Observable | Value at emission | Value now | Read how |
|---|---|---|---|---|---|
| `docs/audits/vault-review-report-v1.md#VAULT-04` | A | index bytes and lag; reverse supersession coverage; Current State freshness | 213,573 B; 27-note lag; no reverse status; 28-day snapshot lag at audit time | 213,573 B — **unchanged**; the index still declares `notes: 469`, `generated: 2026-08-29`, against 581 session files the shipped validator parses, so the lag is **112 notes** against 27 at emission; the index carries a forward `Supersedes` column and **0** `superseded_by` tokens, so there is still no reverse status in the index; `Current-State.md` still declares `snapshot_date: 2026-08-02` and the shipped reader itself reports `snapshot_lag_days: 39`, **42 days** as of today, against 28 at emission | `wc -c "$V/AI/Sessions/__index.md"`; `head -25 "$V/AI/Sessions/__index.md"`; `ls "$V/AI/Sessions/"*.md &#124; wc -l`; `grep -c -i "superseded_by" "$V/AI/Sessions/__index.md"`; `head -20 "$V/AI/Current-State.md"`; and the shipped `python3 brain-memory/setup/session_quality.py retrieve --vault "$V" --query ...` for `snapshot_lag_days`; retained at `/private/tmp/plumbrule-r29-20260910/outcome/vault04-raw.txt` |
| `docs/audits/vault-review-report-v1.md#VAULT-05` | B | YAML parse failures and repository-local evidence resolution failures in V3 receipts | 8 YAML failures; at least 1 confirmed D6 false-state correction; no provenance resolver | **8 YAML failures — unchanged**; a provenance resolver now exists and runs over the live corpus, returning `supported 8`, `partial 85`, `unresolved 390`, `invalid 16`, `none 8` across 507 current-contract notes of 581 session files, 573 parsed, with overall `status: invalid` and 138 issues | `python3 brain-memory/setup/session_quality.py validate --vault /Users/botmateusz/workspaces/obsidian/brain --repo-root claude-skills=/Users/botmateusz/workspaces/claude/claude-skills-worktrees/review-cycle-r29-20260910 --format json`, exit 1; retained at `/private/tmp/plumbrule-r29-20260910/outcome/vault05-validate.json` |
| `docs/audits/vault-review-report-v1.md#VAULT-08` | A | retrieval benchmark freshness; actual reuse-effect rate; overdue review closure | no benchmark/effect metric; 257 prior-session citations; 183 lessons; 200 blind alleys; 209 overdue `review_after` markers | a fixed benchmark now **exists** and passes — `python3 brain-memory/setup/session_quality.py benchmark` exits 0 with all six measures true (`fresh_current_selected`, `current_reached_by_reverse_supersession`, `superseded_excluded`, `unresolved_labeled`, `reuse_evidence_backed`, `stale_index_visible`) over its own temporary receipts; over the **live** corpus, however, prior-session citations are 286, reusable-lesson sections 218, blind-alley sections 224, and **overdue `review_after` markers 277 of 309** against 209 at emission — the queue moved the wrong way; live reuse evidence exists on **3** of 581 notes (`reused_refs` and `reuse_effect` each on 3) | `python3 brain-memory/setup/session_quality.py benchmark` (exit 0) and `python3 /private/tmp/plumbrule-r29-20260910/outcome/vault08.py`, a structural scan of `$V/AI/Sessions/*.md` counting section headings and past-dated `review_after:` values as of 2026-09-13; retained at `/private/tmp/plumbrule-r29-20260910/outcome/vault08-benchmark.json` and `vault08-counts.txt` |
| `docs/audits/vault-review-report-v1.md#VAULT-02` | achieved | the decision row's own reading: occurrences of the always-write directive across parent, delivery and current | `{'parent': 1, 'delivery': 0, 'current': 0}` at decision | `{'parent': 1, 'delivery': 0, 'current': 0}` — identical | the `landed` row's own `Read how` cell in `docs/audits/operator-decisions-20260910-0025.md`, run verbatim at HEAD on the bot host, exit 0 |

`VAULT-02` is `achieved` and mints no identity. The other three rows each carry an
`EFF-nn` row below.

### Why `VAULT-05` is class B and not class A

The eight invalid YAML frontmatters are the same eight. That is not a failure of the
delivery: `IMPL-6`'s own `#### Reading at guide time` says in as many words that
"historical error counts are not a claim that a prospective validator fixes past
bytes", and its Definition of Done requires the result to state current invalid notes
"without changing historical content or claiming it was repaired". The accepted trade
is therefore recorded rather than re-argued — a prospective validator was built, and
eight already-written notes in a vault the toolkit does not own were left alone. The
half of the observable that could move did move: at emission there was no provenance
resolver at all, and there is now one that labels 16 invalid and 390 unresolved refs
instead of letting a structurally valid receipt assert delivery. The row exists so the
eight notes stay addressable, not to reopen the decision. The live vault is a legal
mutable correction locus, so this class B inherits its observable rather than becoming
a settled historical baseline.

### Why `VAULT-04` and `VAULT-08` are class A

Both cards conformed and both were verified; neither row grades the implementer. In
each case a component of the observable moved the **wrong way** while the delivery was
correct, and the skill's own rule is that a worse-than-emission reading is class A with
the direction stated. For `VAULT-04` the index is byte-identical and its lag has grown
from 27 notes to 112 because the corpus kept growing while the index stayed at its
2026-08-29 generation; the delivered bounded retrieval reports index drift instead of
rebuilding the index, which is exactly what it was asked to do, so the finding's own
observable is untouched by it. For `VAULT-08` the benchmark the finding asked for now
exists and passes, but it measures its own temporary receipts; over the live corpus the
overdue review queue grew from 209 to 277 and reuse evidence reaches 3 of 581 notes, so
the "actual reuse-effect rate" and "overdue review closure" halves of the observable
have not landed.

## Excluded from measurement

| Finding | Reason | Evidence |
|---|---|---|
| `docs/audits/vault-review-report-v1.md#VAULT-01` | closed by a card of the `merged-review-v5` guide chain, not by this closing report; that pairing's own outcome review owns it | absent from `finding_guard.py open`; carded in `docs/impl-guides/merged-review-v5-impl-guide-20260901-1818.md` |
| `docs/audits/vault-review-report-v1.md#VAULT-03` | closed by a card of the `merged-review-v5` guide chain, not by this closing report | absent from `finding_guard.py open`; carded in `docs/impl-guides/merged-review-v5-impl-guide-20260901-1818.md` |
| `docs/audits/vault-review-report-v1.md#VAULT-06` | closed by a card of the `merged-review-v5` guide chain, not by this closing report | absent from `finding_guard.py open`; carded in `docs/impl-guides/merged-review-v5-impl-guide-20260901-1818.md` |
| `docs/audits/vault-review-report-v1.md#VAULT-07` | closed by a card of the `merged-review-v5` guide chain, not by this closing report | absent from `finding_guard.py open`; carded in `docs/impl-guides/merged-review-v5-impl-guide-20260901-1818.md` |

Four measured plus four excluded reconciles against this report's eight findings.

## Findings

| ID | Class | Severity | Closed finding | Card | Problem | Recommendation |
|----|-------|----------|----------------|------|---------|----------------|
| EFF-01 | A | ⚠️ med. | `docs/audits/vault-review-report-v1.md#VAULT-04` | `docs/impl-guides/round-29-flow-enforcement-impl-guide-20260910-0910.md#IMPL-6` | The card delivered bounded retrieval that reports index drift, and it was verified. The finding's own observable has not moved and two of its components moved the wrong way: the index is byte-identical at 213,573 B, its declared `notes: 469` now lags the live corpus by 112 notes against 27 at emission, the index still carries no reverse supersession status, and the Current State snapshot lag is 39 to 42 days against 28. | Either regenerate the index and Current State as part of the same route that reports their drift, or record an explicit operator decision that the index is a derived convenience whose lag is accepted and whose reverse status lives only in retrieval — so the growing lag stops reading as an unowned defect. |
| EFF-02 | B | 💡 low | `docs/audits/vault-review-report-v1.md#VAULT-05` | `docs/impl-guides/round-29-flow-enforcement-impl-guide-20260910-0910.md#IMPL-6` | The provenance resolver landed and works; the eight invalid YAML frontmatters the finding named are the same eight, by the card's own explicit and correct decision not to rewrite historical notes. The cost is unchanged and now has no other addressable home. | Keep the accepted trade. Decide once whether the eight named notes are corrected by append-only correction receipts or left as permanent historical invalids, so the count stops drifting between "known" and "open". |
| EFF-03 | A | ⚠️ med. | `docs/audits/vault-review-report-v1.md#VAULT-08` | `docs/impl-guides/round-29-flow-enforcement-impl-guide-20260910-0910.md#IMPL-6` | The fixed benchmark exists and passes over its own temporary receipts, and the card was verified. Over the live corpus the finding's observable has not moved and one component moved the wrong way: overdue `review_after` markers are 277 of 309 against 209 at emission, and reuse evidence reaches 3 of 581 notes, so there is still no actual reuse-effect rate and no overdue-review closure. | Run the benchmark's measures over the live corpus rather than only over temporary fixtures, and give the overdue queue a closing route; a benchmark that only ever sees four synthetic notes cannot notice that the real queue is growing. |

## Expected effects

| Finding | Observable | Read how | Value at emission |
|---|---|---|---|
| `docs/audits/outcome-review-vault-review-report-v1-20260913-1202.md#EFF-01` | the live index's declared `notes:` lag against the session corpus, and the Current State snapshot lag | `python3 brain-memory/setup/session_quality.py retrieve --vault /Users/botmateusz/workspaces/obsidian/brain --query "index drift" --max-results 1` and read `index.note_drift` and `current_state.snapshot_lag_days` from its JSON | 112-note lag (index `notes: 469` against 581 parsed session files); `snapshot_lag_days` 39 |
| `docs/audits/outcome-review-vault-review-report-v1-20260913-1202.md#EFF-02` | YAML parse failures over the live session corpus | `python3 brain-memory/setup/session_quality.py validate --vault /Users/botmateusz/workspaces/obsidian/brain --repo-root claude-skills=/Users/botmateusz/workspaces/claude/claude-skills-worktrees/review-cycle-r29-20260910 --format json` and read `counts.yaml_errors` | 8 |
| `docs/audits/outcome-review-vault-review-report-v1-20260913-1202.md#EFF-03` | overdue `review_after` markers over the live session corpus, and notes carrying reuse evidence | `python3 /private/tmp/plumbrule-r29-20260910/outcome/vault08.py`, which parses each `AI/Sessions/*.md` frontmatter's `review_after:` date and compares it with the run date, and counts `reused_refs:` notes | 277 overdue of 309 markers; 3 notes of 581 carry `reused_refs` |

Each row inherits the observable and the read procedure of the finding it measures, as
the shared lifecycle contract requires; the live vault is a mutable post-emission locus
in every case, so no row observes a committed lifecycle artifact alone.

## Round-completion reading

Step 6's exact recipe ran from my checkout against the exact guide and the supplied
round range, exit 0:

```text
$ python3 <outcome-review Step 6 recipe> docs/impl-guides/round-29-flow-enforcement-impl-guide-20260910-0910.md eb47b34b6d4656a3d3d185de835aa03e363e3a06..71be3e68d347024e27c8ebd2c1c6fe5495911625
0 collisions
corpus: 1 concurrent pairs
shared-file arm: 0 pairs share a declared file
subject arm: 0 commits name two or more cards
```

The plan carries its per-wave agent card tags, so this is a measured run and not
`unmeasurable`. Wave 1 ran `IMPL-5` and `IMPL-6` in two agents — the round's only
concurrent pair — and their declared file sets are disjoint; wave 2 ran `IMPL-1`
through `IMPL-4` in a single agent, which is a sequence and not a pair. Both detection
arms read `0`, so **neither arm could fire over this range** and the count is a corpus
boundary rather than evidence that packing was checked and found sound.

## Retained command evidence

| Reading | Retained output | Exit |
|---|---|---|
| admitted state | `.../scratchpad/r29-outcome/admitted-state.json` | 0 |
| protected admission producer and validation | `.../scratchpad/r29-outcome/protected-admission.json`; printed `valid` | 0 |
| open set | `open findings: 42 / 1210` | 0 |
| round evidence collection re-run | `/private/tmp/plumbrule-r29-20260910/outcome/collection-rerun.json`, 20,274 B, SHA-256 `0ce16769...` | 0 |
| `VAULT-04` index, corpus and Current State | `/private/tmp/plumbrule-r29-20260910/outcome/vault04-raw.txt` | 0 |
| `VAULT-05` live-vault validation | `/private/tmp/plumbrule-r29-20260910/outcome/vault05-validate.json` | 1 (the validator's own `status: invalid`) |
| `VAULT-08` benchmark and corpus counts | `/private/tmp/plumbrule-r29-20260910/outcome/vault08-benchmark.json`, `vault08-counts.txt` | 0 |
| `VAULT-02` decision-row re-read | printed `{'parent': 1, 'delivery': 0, 'current': 0}` | 0 |
| Step 6 concurrent-pair reading | `.../scratchpad/r29-outcome/concurrent-pairs.txt` | 0 |
| vault integrity | the vault was opened read-only throughout; no file under `AI/` was written | — |

## Next step

`/impl-guide docs/audits/outcome-review-vault-review-report-v1-20260913-1202.md`

## Handoff

- Source: `docs/audits/vault-review-report-v1.md`, `docs/impl-guides/round-29-flow-enforcement-impl-guide-20260910-0910-verify-report-20260910-2029.md`
- Scope: `EFF-01`, `EFF-02`, `EFF-03`
- State: `reviewed`
- Evidence: measured at admitted HEAD `71be3e68d347024e27c8ebd2c1c6fe5495911625` with every vault reading taken read-only on the bot host; the exact commands and outputs are in `## Measurements` above; `python3 references/finding_guard.py open --root .` returned `open findings: 42 / 1210`, exit 0; the round-evidence collection re-ran byte-identically at SHA-256 `0ce167693bf795a2809c644af1c6b2c2db97feb4296985064fff257c15044773`, exit 0.
- Next: `/impl-guide docs/audits/outcome-review-vault-review-report-v1-20260913-1202.md`
