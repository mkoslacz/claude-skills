# Implementation Verification Report

**Delivery round:** 3 of 5
**Source:** `docs/impl-guides/b16-brain-memory-impl-guide-20261216-1112.md`, `docs/impl-guides/b16-brain-memory-impl-guide-20261216-1112-impl-report-20261216-1323.md`, `docs/impl-guides/b16-brain-memory-impl-guide-20261216-1112-verify-report-20261216-1312.md`

## Verification moment

- **Date:** 2026-12-16 13:58:41 CET
- **Branch:** codex/b16-brain-memory-vault-mcp-and-hygiene-20261216
- **Commit:** `ee6ea2e40aa8ead42454c84c1a688d99e1a1b1bc` — docs: record B-16 round 3 implementation stage before independent verification
- **Impl guide:** `docs/impl-guides/b16-brain-memory-impl-guide-20261216-1112.md`
- **Implementation report:** `docs/impl-guides/b16-brain-memory-impl-guide-20261216-1112-impl-report-20261216-1323.md`
- **Goal doc:** `docs/impl-guides/b16-brain-memory-impl-guide-20261216-1112-goal.md`
- **First guide:** `docs/impl-guides/b16-brain-memory-impl-guide-20261216-1112.md`
- **Parent cycle:** `docs/impl-guides/review-cycle-delivery-20261216-1111.md`
- **Severity floor:** low
- **Start profile:** default
- **Previous verification-chain head:** `docs/impl-guides/b16-brain-memory-impl-guide-20261216-1112-verify-report-20261216-1312.md`
- **Attempted cards:** `docs/impl-guides/b16-brain-memory-impl-guide-20261216-1112.md#IMPL-1`, `docs/impl-guides/b16-brain-memory-impl-guide-20261216-1112.md#IMPL-3`
- **Source reports:** `docs/audits/operator-findings-20261216-1110-b16-brain-memory-vault-mcp-and-hygiene.md`
- **Reviewer:** Codex (impl-verify skill)
- **Toolkit version:** 16.12.92
- **Reasoning tier applied:** Independent verification high/default gpt-6.3-astra/high. The pre-launch tier-resolution-v1 and implementation report agree on Agent 1 standard/default gpt-6.2-sol/low for IMPL-1 and IMPL-3. The implementation signer used gpt-6.1-terra/low.
- **Protected admission:** `resolved_model=gpt-6.3-astra`; `resolved_effort=high`; `expected_base=ee6ea2e40aa8ead42454c84c1a688d99e1a1b1bc`; `no_history_run_id=01a27ee7-60c0-76b1-9a93-7623731064e9`; `execution_owner=01a27ee7-60c0-76b1-9a93-7623731064e9`; `verdict_owner=01a27ee7-60c0-76b1-9a93-7623731064e9`
- **Round evidence collection:** `python3 tools/round_evidence.py collect --root . --guide "$G" --wave 1 --capture "$R/writer-capture.json" --capture "$RUN/capture-integration.json" --capture "$R/impl-capture.json" --capture "$D/mark-impl3.capture.json" --verification "$V2" --cards "$CARDS" --attempt-context "$D/r3-attempt.json" --admitted-head "$(git rev-parse HEAD)" > "$E3/collection.json"` exit 0 at `ee6ea2e40aa8ead42454c84c1a688d99e1a1b1bc`. I recomputed each of four receipts using `tools.worker_terminal_record.collect_receipts` on the original manifest entry, terminal record and that owner's NUL-delimited Git diff without rename detection. They matched the collection. All four owners had joined with clean closeout. Git confirms previous verification commit `2f074fe8c8a49ca7784512d3b9edc0f8d274c503` precedes implementation report commit `f9ca5c4dba2d549989aa9542f1cbedc8723e21c4`. The five Goal coordinates and the exact two-card repair selection agree across the package, attempt and report.
- **Routing receipt:** Entered with OP-01 and OP-03 open among 80 total refs, no target IV and no measurement correction. Native Codex collaboration.spawn_agent, final authority, explicit model and effort, no history. Execution and verdict owner `01a27ee7-60c0-76b1-9a93-7623731064e9`. Shared read-only checkout `/Users/botmateusz/workspaces/claude/claude-skills-b16-brain-memory`. Expected, started and measured HEAD `ee6ea2e40aa8ead42454c84c1a688d99e1a1b1bc`, clean tree `d30715acada2bcb9c44a6f8bdbd7547f8eb48618`. No recovery, fallback or escalation. I verified the protocol and native admission before reading all seven bound sources in order against Git under `references/untrusted-content.md`. No real home, vault or external memory service was used.
- **Cost vector:** prompt/context bytes: 257672 B (40333 B bound dispatch plus 217339 B of bound source text, once each). From native admission to editable drafting 497 seconds. One fresh launch, no children, two host evidence reads. Total context, runtime tokens, spend, all-attempt wall time and complete coordination costs unavailable. No whole-run receipt.
- **Managed-probe capacity evidence:** The launch's pinned checkout estimate before generated specs was 121118720 B with 302008446976 B free. Limits were 1 concurrent owner, 1000000000 managed bytes and 100000000 free bytes minimum. The operator restricted Git work to the named checkout, with a specific exception for the automatic report-staging fixture. A managed mutation needs a separate linked worktree. No allocation, pilot, execution measurements or runner refusal. Final global audit found zero live owners and zero managed bytes.
- **Managed-probe owner closeout:** `verifier:c9ddfa59bcc0bc9871989baa12aa8fef` reserved only. No lease, child or owner closeout JSON exists.
- **Source-integrity evidence:** Matching pre/post fixture snapshots of tracked and untracked path modes and bytes, status, staged index entries, local config, absence of worktree config, refs and Git administration (worktree registry, Git directory identities and HEAD). SHA-256 `{"tracked": [3828, "06bb5858f31471d3d99b2158a7cf162a692064c18b807841331dcccf2b401bc7"], "untracked": [0, "4f53cda18c2baa0c0354bb5f9a3ecbe5ed12ab4d8e11ba873c2f11161202b945"], "status": "e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855", "index": "1a798021c324a8f78068b1891a12b6914e253ae2219d52197b3f73e0745af4a7", "config": "0c213f175e8d7b5d3d31dcf1e7f259eb6289ad1dd9fc9ed871cf4119b1c24f10", "worktree_config": null, "refs": "e6ff22187610aec60e5c53082bd53181a8cc374dd7ba5cad253d63ba6ddcaf0d", "admin": "718a57cdfdda3f669761c4b781f8fb9ae9f3fc4e08833f4c20d9082b73750de4"}`.
- **Final post-join global audit:** `python3 /Users/botmateusz/workspaces/claude/claude-skills-b16-brain-memory/references/scratch_workspace.py audit --repo /Users/botmateusz/workspaces/claude/claude-skills-b16-brain-memory --assert-clean --json` exit 0. `{"allocated_byte_method":"st_blocks*512 when the filesystem exposes st_blocks","allocated_bytes":0,"common_directories":[],"duplicate_owners":[],"filesystem_caveat":"allocated bytes are diagnostic only: copy-on-write, compression, sparse files, and hardlinks can make them differ from physical reclaim","logical_bytes":0,"managed_path_count":0,"managed_registered_count":0,"managed_root":"/private/tmp/b16.ogB1UChL/tmp/codex-managed-probe-worktrees-v1/e2d9a06f25cd6ba28978a35828b3d8a0e469ed232380806da90cc257c13d4c8e","private_object_stores":[],"registry_path_divergence":[],"repository":"sha256:e2d9a06f25cd6ba28978a35828b3d8a0e469ed232380806da90cc257c13d4c8e","rows":[],"schema_version":1,"source_common_dir":"/Users/botmateusz/workspaces/claude/claude-skills/.git","timestamp":"2026-12-16T12:55:45.945859+00:00","unique_common_directory_count":0,"violations":[]}`

## Protected independent admission

```json
{"admission_started_at":"2026-12-16T12:50:23.836Z","admitted_writer_rows":[{"final_head":"fa58b2b480e895f48c51650f0b511f219ca5ed37","joined_at":"2026-12-16T12:23:53.623509+00:00","owner":"01a27ecc-7c43-7333-82e1-ef6e61af3d53","terminal_receipt":{"actual_changed_paths":["brain-memory/setup/profile.py","brain-memory/setup/session_quality.py","tests/test_brain_memory_contract.py","tests/test_brain_memory_setup_contract.py"],"cards":["IMPL-1","IMPL-3"],"collector_status":"normal","expected_base":"ec0039bdaff0fa04a6a35e98d936224df89ad76f","final_head":"fa58b2b480e895f48c51650f0b511f219ca5ed37","owner":"01a27ecc-7c43-7333-82e1-ef6e61af3d53","schema":"worker-terminal-receipt-v1","terminal_state":"complete","workspace_closeout":"clean"},"terminal_state":"complete","workspace_closeout":"clean"},{"final_head":"f9ca5c4dba2d549989aa9542f1cbedc8723e21c4","joined_at":"2026-12-16T12:37:56.949005+00:00","owner":"orchestrator:implementation-report3","terminal_receipt":{"actual_changed_paths":["docs/impl-guides/b16-brain-memory-impl-guide-20261216-1112-impl-report-20261216-1323.md"],"cards":[],"collector_status":"normal","expected_base":"fa58b2b480e895f48c51650f0b511f219ca5ed37","final_head":"f9ca5c4dba2d549989aa9542f1cbedc8723e21c4","owner":"orchestrator:implementation-report3","schema":"worker-terminal-receipt-v1","terminal_state":"complete","workspace_closeout":"clean"},"terminal_state":"complete","workspace_closeout":"clean"},{"final_head":"fa58b2b480e895f48c51650f0b511f219ca5ed37","joined_at":"2026-12-16T12:23:54.497818+00:00","owner":"orchestrator:integration-w1-fa58b2b480e8","terminal_receipt":{"actual_changed_paths":["brain-memory/setup/profile.py","brain-memory/setup/session_quality.py","tests/test_brain_memory_contract.py","tests/test_brain_memory_setup_contract.py"],"cards":[],"collector_status":"normal","expected_base":"ec0039bdaff0fa04a6a35e98d936224df89ad76f","final_head":"fa58b2b480e895f48c51650f0b511f219ca5ed37","owner":"orchestrator:integration-w1-fa58b2b480e8","schema":"worker-terminal-receipt-v1","terminal_state":"complete","workspace_closeout":"clean"},"terminal_state":"complete","workspace_closeout":"clean"},{"final_head":"ee6ea2e40aa8ead42454c84c1a688d99e1a1b1bc","joined_at":"2026-12-16T12:38:26.056031+00:00","owner":"orchestrator:mark-impl3","terminal_receipt":{"actual_changed_paths":["docs/cycle-state/review-cycle-delivery-20261216-1111-stages-20261216-1118.md"],"cards":[],"collector_status":"normal","expected_base":"f9ca5c4dba2d549989aa9542f1cbedc8723e21c4","final_head":"ee6ea2e40aa8ead42454c84c1a688d99e1a1b1bc","owner":"orchestrator:mark-impl3","schema":"worker-terminal-receipt-v1","terminal_state":"complete","workspace_closeout":"clean"},"terminal_state":"complete","workspace_closeout":"clean"}],"direct_launch_receipt":{"accepted_effort":"high","accepted_model":"gpt-6.3-astra","admitted_writer_owners":["01a27ecc-7c43-7333-82e1-ef6e61af3d53","orchestrator:implementation-report3","orchestrator:integration-w1-fa58b2b480e8","orchestrator:mark-impl3"],"execution_owner":"01a27ee7-60c0-76b1-9a93-7623731064e9","expected_base":"ee6ea2e40aa8ead42454c84c1a688d99e1a1b1bc","issued_at":"2026-12-16T12:50:23.836Z","no_history_run_id":"01a27ee7-60c0-76b1-9a93-7623731064e9","verdict_owner":"01a27ee7-60c0-76b1-9a93-7623731064e9"},"dispatch_payload_binding":{"envelope_sha256":"5be80fcd81e0fe834b3c1d01337241a0525e3bc9853262efc02cb427dc5cc458","expected_base":"ee6ea2e40aa8ead42454c84c1a688d99e1a1b1bc","instruction_sha256":"6a2c67a04b1ffb207ddb699e1dc62312d6dae5c6fedcf9be2a2f2a0cac37985f","native_message":"opaque","payload_bytes":40333,"payload_encoding":"plaintext-utf8","payload_sha256":"892f8b870c8458d4eae465f907e34142af940d60bc2d1d5d2120069fa68d32d4","protocol_sha256":"eea202ff78884e60bf04d2368485c5973c1c4f3d312d0d80d43e7a40bc6a33f9","schema":"protected-payload-binding-v1","source_tuple":[{"bytes":32388,"path":"docs/impl-guides/b16-brain-memory-impl-guide-20261216-1112.md","sha256":"9ab80fbf51c056a9fabd8cd74cb8804aef2242c5cf086f72ce3e43e7bd183a76"},{"bytes":20635,"path":"docs/impl-guides/b16-brain-memory-impl-guide-20261216-1112-impl-report-20261216-1323.md","sha256":"b9f00dafddac67f2d59af518cd809d846c83071fa4a60b054a0daf5a5829a197"},{"bytes":20592,"path":"docs/audits/operator-findings-20261216-1110-b16-brain-memory-vault-mcp-and-hygiene.md","sha256":"af07731450d52f217cd0990c152ccb0b5fb5fae2cb2eda2aa98684229d337e9a"},{"bytes":6546,"path":"docs/impl-guides/b16-brain-memory-impl-guide-20261216-1112-goal.md","sha256":"2768a50098ac53b12d69f53207ed8a201d97979f38c0c8e40e88914d6f1037e7"},{"bytes":25034,"path":"docs/impl-guides/review-cycle-delivery-20261216-1111.md","sha256":"6c04a6bcdd24ab089fd52a845cedede16f3e3fb3adb5f6f86462b03f3ca59aac"},{"bytes":52852,"path":"docs/impl-guides/b16-brain-memory-impl-guide-20261216-1112-verify-report-20261216-1312.md","sha256":"b23e9da74711e19a9e163591264d60dd5225535e211c5509e36cff226e2d2f96"},{"bytes":59292,"path":"docs/impl-guides/b16-brain-memory-impl-guide-20261216-1112-verify-report-20261216-1222.md","sha256":"606c58bab5e9c1e6b2fa3060a3369b7a1bde3f370def9697187c3122fac3afff"}],"toolkit_root":"/Users/botmateusz/workspaces/claude/claude-skills-b16-brain-memory"},"schema":"direct-protected-admission-v2","verifier_resolved_effort":"high","verifier_resolved_model":"gpt-6.3-astra"}
```

## Global checks

| Check | Outcome | Evidence |
|---|---|---|
| full regression | PASS | `python3 tools/concurrent_test_run.py` exit 0, tests 7466/7466 at `ee6ea2e40aa8ead42454c84c1a688d99e1a1b1bc`. Fresh host evidence R1. |
| quality gates | PASS | `sh -c 'python3 tools/concurrent_test_run.py && python3 -m coverage report --include='"'"'references/finding_guard.py'"'"' --fail-under=91 && python3 -m coverage report --include='"'"'tools/*'"'"' --fail-under=83 && python3 -m coverage report --include='"'"'references/scratch_workspace.py'"'"' --fail-under=83 && python3 -m coverage report --include='"'"'references/review-cycle-phase-contract.py'"'"' --fail-under=85 && python3 -m coverage report --include='"'"'references/learning_report_guard.py'"'"' --fail-under=95 && python3 references/finding_guard.py check --root . --base HEAD && python3 tools/skill_payload_budget.py && python3 -m ruff format --check . && python3 -m ruff check . && python3 -m mypy && git ls-files -z -- '"'"'*.sh'"'"' &#124; xargs -0 --no-run-if-empty shellcheck --severity=error'` exit 0, stages 12/12 at `ee6ea2e40aa8ead42454c84c1a688d99e1a1b1bc`. Fresh host evidence R2. |
| holistic audit | PASS | `## Holistic audit` completed for all six areas at `ee6ea2e40aa8ead42454c84c1a688d99e1a1b1bc`. |

I reconstructed CMD using `shlex.join(["sh", "-c", " && ".join(lines)])` from `CLAUDE.md` lines 447–458 and verified the identical block in `AGENTS.md`. The table encodes its pipeline separator. Both independent reads returned identical output apart from the gate name. They bind the native exit, 3828 tracked inputs, the post-join producer and the distinct verdict owner. I read the full 25773 B log `/private/tmp/b16.ogB1UChL/verifygate3.log` SHA-256 `60998a27e558509073433a29f04f0aa6d2b201dc66bbce191c9ca866fcf1de3b`. The 195 module counts sum to 7466, with an empty failing-record set and zero differential, held, stale or flaky lane entries.

- R1 — `python3 -B tools/protected_gate_evidence.py read --context /private/tmp/b16.ogB1UChL/round3/verify/context.json --admission /private/tmp/b16.ogB1UChL/round3/verify/admission.json --gate "full regression" --command "$CMD" --python python3 --executable git --executable xargs --executable shellcheck` exit 0.
- R2 — `python3 -B tools/protected_gate_evidence.py read --context /private/tmp/b16.ogB1UChL/round3/verify/context.json --admission /private/tmp/b16.ogB1UChL/round3/verify/admission.json --gate "quality gates" --command "$CMD" --python python3 --executable git --executable xargs --executable shellcheck` exit 0.

## Dashboard

| Metric | Value |
|---|---|
| Total cards | 3 |
| ✅ Implemented | 3 (100%) |
| ⚠️ Partial | 0 (0%) |
| ❌ Not implemented | 0 (0%) |
| 🔀 Differently than plan | 0 |
| 🗑️ No longer needed | 0 |
| Total DoD points | 16 |
| DoD points met | 16 (100%) |
| Tests required | 6 named unit and integration scenarios |
| Tests existing | 6 (100%) |
| Tests passing | 7466 / 7466 |
| Falsifiability samples recorded | 3 of 3 walked cards, 6 selected, execution NOT RUN |
| Branch coverage (changed files) | 295/462 Python branches (63.9%) in the focused subset |
| Mutation score (changed files) | N/A |
| New findings (holistic audit) | 0 |

## Completion score: 100%

Three verified cards out of three. The completion score measures the guide obligations. The managed mutation sample remains unexecuted.

## Card verification

| Card | Outcome | Evidence |
|---|---|---|
| `docs/impl-guides/b16-brain-memory-impl-guide-20261216-1112.md#IMPL-1` | verified | `ee6ea2e40aa8ead42454c84c1a688d99e1a1b1bc` — my loopback server saw only initialize and notification on three malformed acknowledgements. A normal exchange reached memory_status and both client registration fixtures passed. |
| `docs/impl-guides/b16-brain-memory-impl-guide-20261216-1112.md#IMPL-2` | verified | `ee6ea2e40aa8ead42454c84c1a688d99e1a1b1bc` — the installed Write and Edit paths returned one parseable diagnostic for each invalid note, preserved bytes and stayed silent on valid notes and excluded paths. |
| `docs/impl-guides/b16-brain-memory-impl-guide-20261216-1112.md#IMPL-3` | verified | `ee6ea2e40aa8ead42454c84c1a688d99e1a1b1bc` — CLI and doctor produced the same 1667 B index from 13 fixtures. All eight malformed filenames were reported and retained under Nieprzypisane. |

## Verification chain

- Report under test: `docs/impl-guides/b16-brain-memory-impl-guide-20261216-1112-impl-report-20261216-1323.md`
- Previous verification-chain head: `docs/impl-guides/b16-brain-memory-impl-guide-20261216-1112-verify-report-20261216-1312.md`
- New head: `docs/impl-guides/b16-brain-memory-impl-guide-20261216-1112-verify-report-20261216-1357.md`
- Attempted set: `docs/impl-guides/b16-brain-memory-impl-guide-20261216-1112.md#IMPL-1`, `docs/impl-guides/b16-brain-memory-impl-guide-20261216-1112.md#IMPL-3`
- Re-measured set: `docs/impl-guides/b16-brain-memory-impl-guide-20261216-1112.md#IMPL-1`, `docs/impl-guides/b16-brain-memory-impl-guide-20261216-1112.md#IMPL-2`, `docs/impl-guides/b16-brain-memory-impl-guide-20261216-1112.md#IMPL-3`
- Cumulative verified set: `docs/impl-guides/b16-brain-memory-impl-guide-20261216-1112.md#IMPL-1`, `docs/impl-guides/b16-brain-memory-impl-guide-20261216-1112.md#IMPL-2`, `docs/impl-guides/b16-brain-memory-impl-guide-20261216-1112.md#IMPL-3`

The repair changed `tests/test_brain_memory_setup_contract.py` within IMPL-2's declared scope since `6048474b4ae8bfd45713e7d9112f1ab0183a7b46`. That requires an independent walk of IMPL-2 despite the narrower attempt.

## Probe results

| Probe | Card | Target | Payload (old → new) | Command | Verdict | Reddened (set difference) |
|---|---|---|---|---|---|---|

## Falsifiability samples

| Card | `A` | Sampled | Mutation (old → new) | Reddened (set difference) | Restored |
|---|---|---|---|---|---|
| `docs/impl-guides/b16-brain-memory-impl-guide-20261216-1112.md#IMPL-1` | 6 | 0 — not testable: the operator excludes the additional linked Git worktree required for managed mutations. Ordered A `T1@531,532,533,534,535,536`. S=3 selected, NOT RUN. VPROBE-01 T1@534, VPROBE-02 T1@535, VPROBE-03 T1@536. Planned 1 distinct command, 3 fresh baselines, 0 inherited, 3 mutations, 6 actions. No pilot. G/C/F unmeasured. | `brain-memory/setup/doctor.sh` `"niepoprawna odpowiedź initialize/memory_status"` → `"błąd odpowiedzi initialize/memory_status"` • `brain-memory/setup/profile.py` `"if response.read(1):"` → `"if response.read(1) and response.status != 200:"` • `brain-memory/setup/profile.py` `"if response.read(1):"` → `"if response.read(1) and response.status != 202:"` | NOT RUN — no observed set | NOT RUN — no change to restore |
| `docs/impl-guides/b16-brain-memory-impl-guide-20261216-1112.md#IMPL-2` | 0 | 0 — not testable: this remeasurement covers the unchanged hook tests. All added assertions in its shared setup module concern the HTTP acknowledgement. Ordered A empty, S=0. No commands, baselines, mutations or actions planned. G/C/F inapplicable. | — | NOT RUN — no observed set | NOT RUN — no change to restore |
| `docs/impl-guides/b16-brain-memory-impl-guide-20261216-1112.md#IMPL-3` | 6 | 0 — not testable: the operator excludes the additional linked Git worktree required for managed mutations. Ordered A `T2@534,535,536,537 • T3@1097,1098`. S=3 selected, NOT RUN. VPROBE-04 T2@537, VPROBE-05 T3@1097, VPROBE-06 T3@1098. Planned 2 distinct commands, 3 fresh baselines, 0 inherited, 3 mutations, 6 actions. No pilot. G/C/F unmeasured. | `brain-memory/setup/session_quality.py` `"YAML mapping tag requires a mapping node"` → `"YAML mapping type mismatch"` • `brain-memory/setup/session_quality.py` `"and lag < lag_threshold"` → `"and lag <= lag_threshold"` • `brain-memory/setup/session_quality.py` `"if not isinstance(node, yaml.nodes.MappingNode):"` → `"if node.value and not isinstance(node, yaml.nodes.MappingNode):"` | NOT RUN — no observed set | NOT RUN — no change to restore |

I intersected the zero-context Git diff from `ec0039bdaff0fa04a6a35e98d936224df89ad76f` with assertion call sites in the two test files. The line numbers at the measured commit plus their full identities below give all 12 changed sites. S is `ceil(sqrt(A))` per card. Each singleton uses `python3 -m unittest` followed by the corresponding identity, with only that test predicted to fail. The payloads are JSON strings in selection order. The generated document `.verify-probe-specs/b16-v3.json` SHA-256 `c6b19dbfe853aeae3498f05619896114517a36fb9e6d46ad7296f38191de0a16` in the external `generated-specs.json` passed `tools.probe_runner.validate_preflight_spec_bytes` with managed command, payload and test inventory checks. Three distinct commands, six fresh baselines, zero inherited and six mutations would require twelve actions. No reset, restoration, measured red set or alternate mutation execution occurred. The staging fixture is solely for the report publication check.

- T1 — `tests.test_brain_memory_setup_contract.BrainMemorySetupContractTests.test_http_doctor_uses_only_the_configured_endpoint_and_session`
- T2 — `tests.test_brain_memory_contract.SessionQualityBehaviourTests.test_exact_note_check_ignores_other_notes_but_refuses_bad_selection`
- T3 — `tests.test_brain_memory_contract.SessionIndexRefreshTests.test_stale_boundary_and_doctor_match_direct_cli`

## Effect readings

| Finding | Read how | Value now | Measured commit |
|---|---|---|---|
| `docs/audits/operator-findings-20261216-1110-b16-brain-memory-vault-mcp-and-hygiene.md#OP-01` | `python3 -c "import json,pathlib as P,subprocess,sys,tempfile;d=P.Path(tempfile.mkdtemp());okc=d/'ok.json';badc=d/'bad.json';okc.write_text(json.dumps({'brain_memory':{'schema_version':1,'vault_root':'/tmp','profile':'brain_vault_http','brain_vault_http':{'mcp_name':'brain-vault','url':'https://mac-mini-bot.tail59dda3.ts.net:8767/mcp','timeout':30}}}));badc.write_text(json.dumps({'brain_memory':{'schema_version':1,'vault_root':'/tmp','profile':'brain_vault_http','brain_vault_http':{'mcp_name':'brain-vault','url':'http://example.com:8767/mcp','timeout':30}}}));r1=subprocess.run([sys.executable,'brain-memory/setup/profile.py','render','--config',str(okc),'--client','claude'],capture_output=True,text=True);r2=subprocess.run([sys.executable,'brain-memory/setup/profile.py','render','--config',str(okc),'--client','codex'],capture_output=True,text=True);r3=subprocess.run([sys.executable,'brain-memory/setup/profile.py','resolve','--config',str(badc)],capture_output=True,text=True);t1='brain-vault' in P.Path('brain-memory/setup/templates/claude-session-start.sh').read_text(encoding='utf-8');t2='brain-vault' in P.Path('brain-memory/setup/templates/codex-session-start.sh').read_text(encoding='utf-8');t3='brain-vault' in P.Path('brain-memory/SKILL.md').read_text(encoding='utf-8');print(r1.returncode==0 and r2.returncode==0 and r3.returncode!=0 and t1 and t2 and t3)"` | True | `ee6ea2e40aa8ead42454c84c1a688d99e1a1b1bc` |
| `docs/audits/operator-findings-20261216-1110-b16-brain-memory-vault-mcp-and-hygiene.md#OP-02` | `python3 -c "import os,pathlib as P,subprocess;p=P.Path('brain-memory/setup/templates/claude-session-post-write.sh');s=P.Path('brain-memory/setup/setup.sh').read_text(encoding='utf-8');c=P.Path('brain-memory/setup/templates/codex-session-start.sh').read_text(encoding='utf-8');r=subprocess.run([str(p)],input='{\"tool_input\":{\"file_path\":\"/tmp/other.md\"}}',text=True,capture_output=True) if p.is_file() and os.access(p,os.X_OK) else None;print(bool(r and r.returncode==0 and r.stdout=='' and 'PostToolUse' in s and '--session-quality' in c))"` | True | `ee6ea2e40aa8ead42454c84c1a688d99e1a1b1bc` |
| `docs/audits/operator-findings-20261216-1110-b16-brain-memory-vault-mcp-and-hygiene.md#OP-03` | `python3 -c "import pathlib as P,subprocess,sys,tempfile;d=P.Path(tempfile.mkdtemp());s=d/'AI'/'Sessions';s.mkdir(parents=True);(s/'2026-12-16-0900-codex-ok.md').write_text('---\ntype: ai-session\nsession_contract: 3\ndate: 2026-12-16\ntopic: Test\nrecord_type: audit\ndelivery_state: not-applicable\nsemantic_summary: OK.\n---\n# T\n');(s/'2026-12-16-0901-codex-bad.md').write_text('---\nfoo: [unclosed\n---\n# B\n');r=subprocess.run([sys.executable,'brain-memory/setup/session_quality.py','refresh-index','--vault',str(d)],text=True,capture_output=True);idx=(s/'__index.md').read_text(encoding='utf-8') if (s/'__index.md').is_file() else '';doc=P.Path('brain-memory/setup/doctor.sh').read_text(encoding='utf-8');print(r.returncode==0 and 'kind: session-index' in idx and 'notes: 2' in idx and '## Nieprzypisane' in idx and '## Recent' in idx and '--refresh-index' in doc)"` | True | `ee6ea2e40aa8ead42454c84c1a688d99e1a1b1bc` |

All three commands matched the source row and guide. The two attempted readings also matched the implementation report. Each independently returned exit 0 in the isolated environment.

## Per-card verification

### IMPL-1 — HTTP profile and diagnostics ✅

**Status:** Both registered clients retained the intended endpoint. The repaired handshake stopped on each malformed acknowledgement before a status call could mask the error.

**DoD checklist:**

- [x] OP-01 printed `True`. The renderer accepted Tailscale HTTPS for both clients and refused remote plain HTTP.
- [x] `brain-memory/setup/profile.py:157–246` validates the original URL and the profile shape. The profile controls at `tests/test_brain_memory_contract.py:1218–1350` ran both loopback forms, HTTPS with and without a port, IPv6 and invalid neighbors. They rejected remote HTTP, missing port, zero, 65536, malformed port, missing host or path, unsupported scheme, malformed authority, user information, whitespace, controls, query and fragment. The default name and 30-second timeout, 5 and 120, adjacent failures, booleans, fractional and string inputs, wrong name, unexpected key and mixed profiles were exercised.
- [x] `profile.py:267–367` and `setup.sh:515–587` route the profile through both file readers, check conflicts before writes and read back each registration. The real setup migration test at `tests/test_brain_memory_setup_contract.py:184` used isolated CLI substitutes. Claude JSON retained the exact HTTP type and URL and Codex TOML the same URL. Existing registrations, unrelated settings, backup, repeat application, dry-run, drift, wrong transport and skip controls passed.
- [x] `profile.py:397–484` and `doctor.sh:456–471` kept the local verdict distinct. My offline run sent zero requests. The opted-in fixture at `/only` saw initialize, notifications/initialized and tools/call for memory_status with empty arguments. Both later requests carried the issued session ID. An empty 202 succeeded. JSON-RPC error documents under 200 and 202, and a truncated 202, each stopped at the second request and returned network-unverified. Missing server identity stopped after one request. A missing text value or isError stopped a positive verdict. A seven-second delayed response returned network-unverified in 5.25 seconds while local checks passed. No SSH or client substitute ran under skip. I inspected both installed startup handlers inside and outside the fixture vault and both pointers. All supplied the four primary tools, optional legacy route and artifact handle. Both were silent under delegation. `brain-memory/SKILL.md:90–106,347–367` agrees.
- [x] Both brain-memory modules, the three corpus modules and the full local block passed within the platform limit below.

**Tests:** The unit and integration scenarios passed. T1 also checked the SSE response, negotiated version and request sequence. Legacy render controls and `test_explicit_legacy_profile_reuses_its_stored_endpoint` checked both command transports. Repeating the same selection reused the stored server, while an unconfigured or switched transport required one.

**Edge cases:** The registration fixture preserved openclaw_memory beside brain-vault and refused a conflicting same-name URL without altering the home. Failed initialization never triggered a later operation or transport switch.

**Architecture:** Setup owns registration, profile.py owns the outbound exchange and doctor owns the bounded process and visible verdict. No inbound service changed.

**Convention fit:** ✅ `_http_probe` and `exchange` → existing profile client. `acknowledgement` → fixture-local response pair in the existing handler. No second client, dependency, module or shared constant was needed.

### IMPL-2 — Immediate feedback after Claude writes ✅

**Status:** This prior closure survived the shared-file change. Both event variants still report a bad note immediately and leave the fixture unchanged.

**DoD checklist:**

- [x] OP-02 printed `True`. The installed template at `brain-memory/setup/templates/claude-session-post-write.sh:1–26` is executable and marked v1.
- [x] The installed-handler tests and my 16 calls covered Write with file_path and Edit with filePath, valid and invalid direct notes, physically present siblings, nested paths, other suffixes, manifest and index. The test module also exercised the opposite key combinations, malformed JSON, absent paths, an unrelated tool, delegated sessions, missing doctor and unavailable interpreter. The recording doctor received one basename with spaces and the exact options.
- [x] The good v3 note was silent. A missing routing table yielded both actionable FAIL lines in one PostToolUse object. A mistagged YAML note yielded the precise mapping-node failure on Write and Edit. I checked exit zero and unchanged vault bytes. The recording fixture covered quotes, multiple lines and unstructured failures. Both installed Codex locations included `doctor.sh --session-quality --note <basename>`. The ALLOWED_STATES assignment at `session_quality.py:62` matched `7bd5fa28` byte for byte, SHA-256 `dd43dac42b2674bbf194f68df9684d74dad8909b33cbc3b29671a08736e9c595`.
- [x] `setup.sh:476–513`, `lib.sh:119–157`, `doctor.sh:357–362` and `uninstall.sh:145–174` cover install, verification and removal. Reapply retained exactly one managed command alongside a foreign handler with the same matcher. Doctor detected a removed handler, uninstall kept the foreign entry and unrelated keys, and an unowned script was refused. Codex-only setup created no Claude directory.
- [x] The memory, setup and three corpus test modules and full local block passed.

**Tests:** The unit and integration scenarios passed. `tests/test_brain_memory_setup_contract.py:590–826` drove the installed hook with legacy vault fallback, a shared file carrying skills_root alone and a recording doctor. My independent home used a namespaced profile, configured skills_root and a vault path containing a space. Hook trust in an actual Codex installation remains outside the fixture.

**Edge cases:** The leading-dash selection produced a diagnostic. Both bad typed scalars returned one escaped object. The malformed-settings controls rejected invalid event shapes and multiple JSON roots without replacing the malformed settings.

**Architecture:** A separate managed event template selects one direct note and delegates to the existing doctor. The shared jq helpers govern command ownership and retention.

**Convention fit:** ✅ The shared setup test module changed only its HTTP fixture and assertions. No hook symbol or file was added by this repair.

### IMPL-3 — Deterministic Phase 1 refresh ✅

**Status:** The shared YAML reader now rejects invalid mapping tags per note. The valid neighbors remain visible and the refresh completes.

**DoD checklist:**

- [x] OP-03 printed `True` with a two-note index and both required sections.
- [x] `brain-memory/setup/session_quality.py:108–130,147–183` checks the node kind before flattening and reports a per-note error. The cluster test at `tests/test_brain_memory_contract.py:1005` covered block and flow YAML, topic precedence, the first retrieval item, slug fallback, unassigned notes, unsafe constructors, duplicates and non-mappings. My 13-note fixture reported all eight malformed basenames including empty and populated mismatched tags, bad scalars and broken syntax. Valid tagged mappings with and without entries were absent from the failure inventory. T2 confirmed the exact-note diagnostic.
- [x] `session_quality.py:1020–1148` produced the four canonical header keys, today's date, count 13 and memory-curate attribution. Two tied dates yielded B.md before A.md under Group and in Recent. Other contained C.md. Nieprzypisane contained the eight malformed notes plus the two valid unassigned ones. The cluster test checked a limit of two, escaped metadata, a topic also called Recent and zero contribution from manifest, nested and unrelated files. Rebuilding the same day preserved bytes.
- [x] T3 exercised lag 24 skip, custom threshold 24 rebuild and default lag 25 rebuild. My no-manifest fixture confirmed missing-index build, dry-run without publication, the ordinary stale skip and replacement of a boolean count. `test_failed_replace_preserves_old_index_and_allows_retry` exercised the adjacent file replacement and cleanup at `session_quality.py:1148–1159`. The old index survived failure, with no residue, and retry succeeded. Source notes remained unchanged.
- [x] Direct CLI and `doctor.sh:266–273` agreed on a 1667 B index, SHA-256 `1b8fd5fb04c356e3ba24711dd1388adcfc0fb5b3c6438abd1d09d3708c6b0322`. Doctor used the configured interpreter and reported each malformed filename. Invalid UTF-8 beyond the delimiter and body-only replacements had no effect. Both brain-memory modules, curation and dependency contracts passed.
- [x] The three corpus modules and the full local block passed.

**Tests:** Both unit and integration scenarios passed. The direct JSON and doctor text controls checked all four earlier mapping mismatches against valid neighbors. Both branches of the new node-kind check executed.

**Edge cases:** A malformed direct note remained unassigned even with a usable slug. Pipes and newlines stayed within one cell. The CLI needed no manifest for refresh. `memory-curate/SKILL.md:40–96` separates the standalone refresh from subsequent curation and retains its separate terminal disposition.

**Architecture:** The shared loader normalizes malformed input before the validation and index callers diverge. Ordering and adjacent replacement remain local to the refresh command. Retrieval has no new write path.

**Convention fit:** ✅ `_construct_unique_mapping` → existing constructor. `yaml.nodes.MappingNode` → existing PyYAML type. `FrontmatterError` → existing per-file exception. The fixture's `valid` rows complement its existing malformed inventory without introducing another parser or dependency.

## Holistic audit

### Consistency across cards — ✅

The new guards preserve two separate contracts. A failed HTTP exchange leaves the local installation verdict available. A malformed note is visible both to the author and to the index owner. The two Python sources and two test modules belong to the attempted workstream. Its implementation report and stage register are the only other changes in the verification range.

### Regressions — ✅

The complete host run executed 7466 tests in 440.9 seconds across 195 modules, matching integration and the last verification and exceeding the planning baseline by 15. Brain-memory contributed 68 and 39 executions, memory-curate 23, dependency 22, gate-reader scope 23, review-cycle change brief 42 and lightweight contracts 145. The cumulative test diff replaces the startup v3 assertion with v4 in lockstep with both templates. The repair retains the written-status assertion and adds exact malformed-set and HTTP failure controls. No test method disappeared. The guide declared no separate whole-set or source Class sweep. There was no downgrade.

### Missed aspects — ✅

| Goal | Result | Independent fixture evidence |
|---|---|---|
| BC-1 | PASS | Both client formats and both legacy paths passed. Empty and error-bearing acknowledgements produced different method traces. |
| BC-2 | PASS | Installed valid, invalid and excluded events gave the expected output and left notes unchanged. |
| BC-3 | PASS | CLI and doctor agreed on counts, ordering, malformed names and output bytes. Failed replacement preserved the old index. |

The three source rows exhaust the target scope. No unrelated legacy reference, personal memory or external MCP observation enters these results.

### Implementation cleanliness — ✅

`git diff --check ec0039bd..HEAD` passed. I found no new debug output, work-in-progress branch, release edit, migration or dependency. The repair adds no product file. The cumulative event script sits beside the two startup handlers as specified. The repository uses Python, shell and Markdown. The setuptools declaration packages tools explicitly. The setup layer remains the portable bootstrap. `web-doc-unavailable` for https://setuptools.pypa.io/en/latest/userguide/package_discovery.html on 2026-12-16 under local-only verification. I used the repository layout and card context. The tracked census found 13 brain-memory files, two in each other skill, one common hook, 88 references, 60 tools and 268 tests. The standing layout triggers cover references, tests, tools and diagnostics. None applies to the event template directory. Templates hold user-facing text, profiles and the session loader handle data, and lib.sh owns shared shell behavior. No variant-specific layer applies.

### Quality metrics — ✅

Coverage totals in published order were 94%, 88%, 88%, 88% and 98%. The guard reported 80 open refs at entry. Payloads were 27805 B for brain-memory and 12124 B for memory-curate. Orchestration was 4376848 of 4420000 B. Formatting, lint, typing and shell checks completed.

I ran `python3 -m coverage run -m unittest -v tests.test_brain_memory_setup_contract tests.test_brain_memory_contract.BrainMemoryProfileContractTests tests.test_brain_memory_contract.BrainMemoryContractTests tests.test_brain_memory_contract.SessionQualityBehaviourTests.test_exact_note_check_ignores_other_notes_but_refuses_bad_selection tests.test_brain_memory_contract.SessionIndexRefreshTests tests.test_brain_memory_contract.BrainMemorySemanticLayerTests tests.test_memory_curate_terminal_gate` with an external branch/subprocess configuration for both changed Python sources. Exit 0, 93 tests in 42.390 seconds. One class skipped at setup because the pinned `/usr/local/bin/python3` was unavailable. Its eight legacy semantic cases are outside the executed count.

The supplemental subset excluded unrelated fixture-repository creation and wider retrieval cases. It covered profile.py 107/146 and session_quality.py 188/316 branches. Integration measured 107/146 and 274/316 over a different selection, so the lower focused total cannot establish a regression. The measured branch pairs were 428→429 and 428→430 for HTTP, and 111→112 and 111→113 for YAML. No mutation-score tool or shell branch instrument is configured. The unexecuted managed sample supplies no score.

### Security & performance of new code — ✅

The HTTP client reads at most one byte to detect a nonempty notification response. The five-second process bound and one MiB response limit remain. The local server saw only the configured path. The note handler caps feedback and invokes one exact-note check. Refresh reads bounded metadata, sorts it once and atomically replaces only the derived index. Per-file parse failures no longer interrupt the tested malformed-tag cases.

## Findings (sorted by severity)

No new target IV, no earlier target IV to carry or resolve, and no new finding requiring planning.

## Diff review evidence

```json
{"comment_decisions":[{"decision":"Keep the explanation for the tomllib compatibility branch on older hosts.","judgment":"legitimate-why","lines":2,"path":"brain-memory/setup/profile.py","start":25},{"decision":"Keep the interpreter selector used when executing this CLI directly.","judgment":"legitimate-why","lines":1,"path":"brain-memory/setup/session_quality.py","start":1},{"decision":"Retain the shared-file regression history that explains why an unrelated namespace must be present in the fixture.","judgment":"legitimate-why","lines":9,"path":"tests/test_brain_memory_contract.py","start":1455},{"decision":"Keep the partial migration explanation for the fixture in which both config files exist.","judgment":"legitimate-why","lines":7,"path":"tests/test_brain_memory_setup_contract.py","start":1518}],"judgments":[{"decision":"pass","evidence":"I challenged the distinction between HTTP success and notification acceptance. Both 200 and 202 error documents ended the exchange at its second request, while an empty 202 allowed the status call.","rule":"Think Before Coding","subject":"brain-memory/setup/profile.py _http_probe"},{"decision":"pass","evidence":"A single node check covers mismatched scalars and sequences, including empty values. It leaves valid tagged mappings on the existing unique-key path.","rule":"Simplicity First","subject":"brain-memory/setup/session_quality.py _construct_unique_mapping"},{"decision":"pass","evidence":"The six malformed plus nineteen valid documents preserve the 25-note stale boundary. Changing how the status is read retains its exact written expectation and adds a full filename-set comparison.","rule":"Surgical Changes","subject":"tests/test_brain_memory_contract.py SessionIndexRefreshTests"},{"decision":"pass","evidence":"The loopback fixture checks the local verdict, the network warning and the precise two-request prefix together. My separate server observed that prefix for each bad acknowledgement.","rule":"Goal-Driven Execution","subject":"tests/test_brain_memory_setup_contract.py test_http_doctor_uses_only_the_configured_endpoint_and_session"}],"measurement":{"base":"ec0039bdaff0fa04a6a35e98d936224df89ad76f","changed_paths":[{"base":{"blob_oid":"acb37ec9f20600ddc51841ba09c4e6676cecf282","bytes":20418,"sha256":"25946463b42c7c92803d4c9629077c8e8f255a69127ac6242fdcb64ebc79acb8"},"head":{"blob_oid":"f7b18d6abbb00684df44c8d36c68e8428972550b","bytes":20545,"sha256":"dfe5d8af559da639d2f2247104fb5658d6f813d1f81dd188eca3a7952fc034e3"},"old_path":"brain-memory/setup/profile.py","path":"brain-memory/setup/profile.py","status":"M"},{"base":{"blob_oid":"80b9a70167bbbee618a70f2c40e969adfd39ca31","bytes":59711,"sha256":"8695f5c93f77cbc3cf1e038c8c85c30b075524fea3c77273b1eb8862481b5b6a"},"head":{"blob_oid":"b31004bd49138fec21c926bcb019a890a995a3f8","bytes":59832,"sha256":"19154b3ec6506d916be668a19c8d1cdecfd592a90c246a2822ed14110cc76824"},"old_path":"brain-memory/setup/session_quality.py","path":"brain-memory/setup/session_quality.py","status":"M"},{"base":{"blob_oid":"563a4fdf57dbee29efcfcd4e37a5bf80c12446f6","bytes":1257,"sha256":"7086aeeadabe8c1557999a70d51f93b7438206afb992a44034b1def0af83f40c"},"head":{"blob_oid":"fbbf40dbeea1a31698c57b061adc87d4933b92b2","bytes":1448,"sha256":"08dc19d4f0a1ac3673369ddce233b2912ada290abc54a62ec4b4e0408de5fefe"},"old_path":"docs/cycle-state/review-cycle-delivery-20261216-1111-stages-20261216-1118.md","path":"docs/cycle-state/review-cycle-delivery-20261216-1111-stages-20261216-1118.md","status":"M"},{"base":null,"head":{"blob_oid":"0effb981d85e53d1c8b7ecc6faa89177a3c15937","bytes":20635,"sha256":"b9f00dafddac67f2d59af518cd809d846c83071fa4a60b054a0daf5a5829a197"},"old_path":null,"path":"docs/impl-guides/b16-brain-memory-impl-guide-20261216-1112-impl-report-20261216-1323.md","status":"A"},{"base":{"blob_oid":"122ba687fd20a0a7b2af21b83ea406ae00cd2002","bytes":111704,"sha256":"0ac27a23a28a6eabf065a76e4f770604cb0d389df0e5a04ca34fb7a3b96e9b21"},"head":{"blob_oid":"43754b8f420c04db707d6802f3b0747fbc5fc55c","bytes":113029,"sha256":"26bd33c15e40dbff3c52134ca8e9aa58f39af670b8d858a8c8ef62d6d8ec2308"},"old_path":"tests/test_brain_memory_contract.py","path":"tests/test_brain_memory_contract.py","status":"M"},{"base":{"blob_oid":"57c76c04a9ac21af9b7addec58cda6300a24a608","bytes":80670,"sha256":"fe194e5e02ed2c566547247bbcb0af94612eecf802a22744bf1beb75c1119017"},"head":{"blob_oid":"6dd5e85e119510919e9cf2cf4815bc51cf49b989","bytes":82059,"sha256":"0cd9666d3ecc7e37fb2d2a9dc6f353c1b829966fb14fb64379534cf8fbff6f1c"},"old_path":"tests/test_brain_memory_setup_contract.py","path":"tests/test_brain_memory_setup_contract.py","status":"M"}],"changed_source":[{"head":{"blob_oid":"f7b18d6abbb00684df44c8d36c68e8428972550b","bytes":20545,"sha256":"dfe5d8af559da639d2f2247104fb5658d6f813d1f81dd188eca3a7952fc034e3"},"metrics":{"code_lines":470,"comment_lines":6,"comment_to_code":"6/470","longest_comment_block":{"end":26,"lines":2,"start":25},"parser":"python-tokenize"},"path":"brain-memory/setup/profile.py","status":"M"},{"head":{"blob_oid":"b31004bd49138fec21c926bcb019a890a995a3f8","bytes":59832,"sha256":"19154b3ec6506d916be668a19c8d1cdecfd592a90c246a2822ed14110cc76824"},"metrics":{"code_lines":1629,"comment_lines":2,"comment_to_code":"2/1629","longest_comment_block":{"end":1,"lines":1,"start":1},"parser":"python-tokenize"},"path":"brain-memory/setup/session_quality.py","status":"M"},{"head":{"blob_oid":"43754b8f420c04db707d6802f3b0747fbc5fc55c","bytes":113029,"sha256":"26bd33c15e40dbff3c52134ca8e9aa58f39af670b8d858a8c8ef62d6d8ec2308"},"metrics":{"code_lines":2364,"comment_lines":59,"comment_to_code":"59/2364","longest_comment_block":{"end":1463,"lines":9,"start":1455},"parser":"python-tokenize"},"path":"tests/test_brain_memory_contract.py","status":"M"},{"head":{"blob_oid":"6dd5e85e119510919e9cf2cf4815bc51cf49b989","bytes":82059,"sha256":"0cd9666d3ecc7e37fb2d2a9dc6f353c1b829966fb14fb64379534cf8fbff6f1c"},"metrics":{"code_lines":1761,"comment_lines":70,"comment_to_code":"70/1761","longest_comment_block":{"end":1524,"lines":7,"start":1518},"parser":"python-tokenize"},"path":"tests/test_brain_memory_setup_contract.py","status":"M"}],"head":"ee6ea2e40aa8ead42454c84c1a688d99e1a1b1bc","repository_distribution":{"longest_comment_block":{"count":289,"max":107,"median":"2/1","p90":11},"ratio":{"count":289,"max":"127/188","median":"3/296","p90":"3/49"}},"schema":"review-diff-measurement-v1"},"schema":"review-evidence-v1"}
```

## Recommendation

✅ **Implementation complete** for the three-card guide. This verification supports closure of OP-01 and OP-03 and confirms the existing OP-02 closure. No target cards or IVs remain for repair. The three fixture effects met their targets. The separate closing outcome is still pending. No live installation, deployment, external MCP availability, release or change to the real vault was measured.

## Handoff

- Source: `docs/impl-guides/b16-brain-memory-impl-guide-20261216-1112.md`, `docs/impl-guides/b16-brain-memory-impl-guide-20261216-1112-impl-report-20261216-1323.md`, `docs/impl-guides/b16-brain-memory-impl-guide-20261216-1112-verify-report-20261216-1312.md`
- Scope: `docs/impl-guides/b16-brain-memory-impl-guide-20261216-1112.md#IMPL-1`, `docs/impl-guides/b16-brain-memory-impl-guide-20261216-1112.md#IMPL-2`, `docs/impl-guides/b16-brain-memory-impl-guide-20261216-1112.md#IMPL-3`
- State: `verified`
- Evidence: `ee6ea2e40aa8ead42454c84c1a688d99e1a1b1bc`, `python3 tools/concurrent_test_run.py`, independent loopback acknowledgement controls, installed Write and Edit calls and byte-identical CLI and doctor refresh.
- Next: `none`
