# Implementation Verification Report

**Delivery round:** 1 of 5
**Source:** `docs/impl-guides/operator-findings-20260930-2244-protected-prerequisites-impl-guide-20260930-2244.md`, `docs/impl-guides/protected-prerequisites-impl-report-20261001-1033.md`, `none`

## Verification moment

- **Date:** 2026-10-01 11:32:00 Europe/Warsaw (UTC+02:00); measurements began at native admission 09:03:19.323Z.
- **Branch:** fix/protected-measurement-prerequisites
- **Commit:** `f384f85b9073b65647112ed22ce61c1d5a3ab839` — docs: retain authorized protected-prerequisite continuation evidence
- **Impl guide:** `docs/impl-guides/operator-findings-20260930-2244-protected-prerequisites-impl-guide-20260930-2244.md`
- **Implementation report:** `docs/impl-guides/protected-prerequisites-impl-report-20261001-1033.md`
- **Goal doc:** `docs/impl-guides/operator-findings-20260930-2244-protected-prerequisites-impl-guide-20260930-2244-goal.md`
- **First guide:** `docs/impl-guides/operator-findings-20260930-2244-protected-prerequisites-impl-guide-20260930-2244.md`
- **Parent cycle:** `docs/impl-guides/review-cycle-protected-prerequisites-20260930-2244.md`
- **Severity floor:** medium
- **Start profile:** default
- **Previous verification-chain head:** none
- **Attempted cards:** `docs/impl-guides/operator-findings-20260930-2244-protected-prerequisites-impl-guide-20260930-2244.md#IMPL-1`
- **Source reports:** `docs/audits/operator-findings-20260930-2244-protected-prerequisites.md`
- **Reviewer:** Codex, live bound impl-verify skill; independent semantic verdict personally authored.
- **Toolkit version:** 15.3.0
- **Reasoning tier applied:** high; GPT-6 Astra / ultra, native protected Codex owner. Implementation report records routine GPT-6 Luna/max and security-sensitive final GPT-6 Astra/ultra work; this verifier remained Astra/ultra throughout.
- **Protected admission:** `resolved_model=gpt-6-astra`; `resolved_effort=ultra`; `expected_base=f384f85b9073b65647112ed22ce61c1d5a3ab839`; `no_history_run_id=01a0f6b4-2871-7660-9e92-13a7a4f7333f`; `execution_owner=01a0f6b4-2871-7660-9e92-13a7a4f7333f`; `verdict_owner=01a0f6b4-2871-7660-9e92-13a7a4f7333f`
- **Round evidence collection:** See the exact retained argv and independent read-only collector result in Collection evidence below. The native admission binds the full union of 19 terminal complete/clean writer receipts at `f384f85b9073b65647112ed22ce61c1d5a3ab839`, including the final implementation-report writer.
- **Routing receipt:** Exact source roots OP-01/OP-02/OP-03; task class verification; native fresh-app-server-stdio protection; expected and started HEAD `f384f85b9073b65647112ed22ce61c1d5a3ab839`; physical source `/Users/botmateusz/workspaces/claude/toolkit-protected-prerequisites-20260930`; read-only source and ordinary shell; verdict and execution owner `01a0f6b4-2871-7660-9e92-13a7a4f7333f`; no delegation, fallback, model change, recovery, commit, tag, push or deployment.
- **Cost vector:** Runtime token and money totals unavailable. Prompt/context bytes: native launch payload 497775 UTF-8 bytes (digest in admission); original source tuple totals 71428 bytes. One independent verifier, zero child agents, 13 managed requests (10 ordinary measurements and 3 mutation batches), 36 mutation-runner command actions, no inherited baselines. Observed verification interval 09:03:19.323Z–09:32:00Z, at least 1720.677 seconds before report mechanics finish. Full host gate separately reports 1053.1 seconds of suite wall time. All context/tool-response bytes and complete runtime coordination accounting were not metered; no partial runtime-cost receipt is fabricated.
- **Managed-probe capacity evidence:** Ordinary prerequisites and probes use 1 live owner / 1000000000 managed bytes / 100000000 minimum free bytes. Consumer import uses 2 / 4294967296 / 1073741824. Actual concurrency was one owner. Conservative ordinary estimate: 52568064 allocated / 47675842 logical bytes from Git blob sizes rounded to 4096-byte allocation units, directory and Git-pointer overhead, checkout-transform bounds, and one accounted external-temp directory. Observed ordinary allocation: 0 before, 51974144 allocated / 47749509 logical bytes after allocation; complete per-request values, mutation-spec overhead and refusal limits are retained in the native evidence files. No estimate is presented as a physical disk-space promise.
- **Managed-probe owner closeout:** `verifier:f043fb3c7ad49cc63c4482534a7dd0d5` was used serially. Every admitted measurement and probe batch closed its own lease, registration, checkout and external resource; canonical final closeout below.
- **Source-integrity evidence:** All native measurements report source_unchanged=true. The independent same-HEAD gate reader verified actual tracked bytes/modes/symlinks and exact stage-0 index against HEAD, rather than trusting clean status alone. Consumer pin/cleanliness was checked before import, and its 2032 retained source/admin entries, refs and worktree inventory were independently re-compared afterward with no changes. Final native write-denial control has independent before/after whole source and Git administration byte inventories, below. The full Git-admin byte census began at 09:27:07Z; it is not represented as a census taken at admission.
- **Final post-join global audit:** Through protected workspace action audit, equivalent canonical command `python3 /Users/botmateusz/workspaces/claude/toolkit-protected-prerequisites-20260930/references/scratch_workspace.py audit --repo /Users/botmateusz/workspaces/claude/toolkit-protected-prerequisites-20260930 --assert-clean --json`; zero managed registrations, paths, bytes, private object stores or violations. Authentic returned audit is below.

## Protected independent admission

```json
{"admission_started_at":"2026-10-01T09:03:19.323Z","admitted_writer_rows":[{"final_head":"0f7446ac373ffd2bc416bd8b144c3c04b0650e12","joined_at":"2026-10-01T07:24:13.871597+00:00","owner":"01a0f448-831e-7df0-a9c2-a32a9c21d76e","terminal_receipt":{"actual_changed_paths":["references/full-measurements.md","references/managed-probe-worktrees.md","references/runtime-execution.md","references/scratch_workspace.py","tests/test_protected_codex_flow.py","tests/test_protected_measurement.py","tests/test_protected_workspace.py","tests/test_scratch_workspace_contract.py","tools/managed_measurement.py","tools/protected_workspace.py"],"cards":["IMPL-1"],"collector_status":"normal","expected_base":"ceda346bdcdab57c7fd2cea24c0602a7d0c92438","final_head":"0f7446ac373ffd2bc416bd8b144c3c04b0650e12","owner":"01a0f448-831e-7df0-a9c2-a32a9c21d76e","schema":"worker-terminal-receipt-v1","terminal_state":"complete","workspace_closeout":"clean"},"terminal_state":"complete","workspace_closeout":"clean"},{"final_head":"25af343dc147231f448af35c4a22f3544a7d52a8","joined_at":"2026-09-30T23:54:06.332025+00:00","owner":"01a0f4a1-22d2-7130-a682-20474382e989","terminal_receipt":{"actual_changed_paths":["references/scratch_workspace.py","tests/test_protected_measurement.py"],"cards":["IMPL-1"],"collector_status":"normal","expected_base":"dab575f119088ffd2d3d5cc30fad91d5f2b635aa","final_head":"25af343dc147231f448af35c4a22f3544a7d52a8","owner":"01a0f4a1-22d2-7130-a682-20474382e989","schema":"worker-terminal-receipt-v1","terminal_state":"complete","workspace_closeout":"clean"},"terminal_state":"complete","workspace_closeout":"clean"},{"final_head":"a6bc2b3f7be8bc0cd01bc8ba5b80c8feb1b226f2","joined_at":"2026-10-01T07:17:43.594110+00:00","owner":"01a0f63c-1918-7353-ac1a-1484e67d3718","terminal_receipt":{"actual_changed_paths":["references/execution-cost-controls.md","tests/test_inner_redispatch.py","tests/test_round_evidence.py","tools/inner_redispatch.py","tools/round_evidence.py"],"cards":[],"collector_status":"normal","expected_base":"eed9d5e7d77ab3b217aedc915f081fad2f2afd72","final_head":"a6bc2b3f7be8bc0cd01bc8ba5b80c8feb1b226f2","owner":"01a0f63c-1918-7353-ac1a-1484e67d3718","schema":"worker-terminal-receipt-v1","terminal_state":"complete","workspace_closeout":"clean"},"terminal_state":"complete","workspace_closeout":"clean"},{"final_head":"8fe501fa20339be8512b2768a6eaee50daf31a4f","joined_at":"2026-10-01T07:08:10.340840+00:00","owner":"01a0f63c-4517-71d2-9e0c-51112e53928f","terminal_receipt":{"actual_changed_paths":["references/full-measurements.md","tests/test_scratch_workspace_contract.py"],"cards":[],"collector_status":"normal","expected_base":"eed9d5e7d77ab3b217aedc915f081fad2f2afd72","final_head":"8fe501fa20339be8512b2768a6eaee50daf31a4f","owner":"01a0f63c-4517-71d2-9e0c-51112e53928f","schema":"worker-terminal-receipt-v1","terminal_state":"complete","workspace_closeout":"clean"},"terminal_state":"complete","workspace_closeout":"clean"},{"final_head":"6d79a906207a00a82c3ca82ac3158cf0443fa8b7","joined_at":"2026-10-01T07:20:22.425963+00:00","owner":"01a0f643-b060-79e1-b4fb-da30621ef894","terminal_receipt":{"actual_changed_paths":["references/protected-delivery-evidence.md","tests/test_protected_gate_evidence.py","tools/protected_gate_evidence.py"],"cards":[],"collector_status":"normal","expected_base":"eed9d5e7d77ab3b217aedc915f081fad2f2afd72","final_head":"6d79a906207a00a82c3ca82ac3158cf0443fa8b7","owner":"01a0f643-b060-79e1-b4fb-da30621ef894","schema":"worker-terminal-receipt-v1","terminal_state":"complete","workspace_closeout":"clean"},"terminal_state":"complete","workspace_closeout":"clean"},{"final_head":"231de85865a172475f724ba40330a7d5d12b84b2","joined_at":"2026-10-01T07:55:38.986583+00:00","owner":"01a0f65e-4ef6-7c42-b45a-0ab7afcf6715","terminal_receipt":{"actual_changed_paths":["references/report-draft-preflight.md","tests/test_round_close.py","tools/round_close.py"],"cards":[],"collector_status":"normal","expected_base":"67d668ea0d4e34bd87fc44ed1a4d11804aa6fbe5","final_head":"231de85865a172475f724ba40330a7d5d12b84b2","owner":"01a0f65e-4ef6-7c42-b45a-0ab7afcf6715","schema":"worker-terminal-receipt-v1","terminal_state":"complete","workspace_closeout":"clean"},"terminal_state":"complete","workspace_closeout":"clean"},{"final_head":"86e2571ba5bb8674eb52edce5b67742c8ae24893","joined_at":"2026-10-01T08:04:34.237403+00:00","owner":"01a0f66e-4588-7062-9395-92d8419b81b6","terminal_receipt":{"actual_changed_paths":["references/execution-cost-controls.md","references/full-measurements.md","review-cycle/SKILL.md","tests/test_protected_gate_evidence.py"],"cards":[],"collector_status":"normal","expected_base":"67d668ea0d4e34bd87fc44ed1a4d11804aa6fbe5","final_head":"86e2571ba5bb8674eb52edce5b67742c8ae24893","owner":"01a0f66e-4588-7062-9395-92d8419b81b6","schema":"worker-terminal-receipt-v1","terminal_state":"complete","workspace_closeout":"clean"},"terminal_state":"complete","workspace_closeout":"clean"},{"final_head":"f384f85b9073b65647112ed22ce61c1d5a3ab839","joined_at":"2026-10-01T08:37:47.483087+00:00","owner":"orchestrator:continued-implementation-report","terminal_receipt":{"actual_changed_paths":["docs/impl-guides/protected-prerequisites-impl-report-20261001-1033.md"],"cards":[],"collector_status":"normal","expected_base":"c01e0fd13eb70a97e2c976310e33a19f834d12bc","final_head":"f384f85b9073b65647112ed22ce61c1d5a3ab839","owner":"orchestrator:continued-implementation-report","schema":"worker-terminal-receipt-v1","terminal_state":"complete","workspace_closeout":"clean"},"terminal_state":"complete","workspace_closeout":"clean"},{"final_head":"d4b76a1c6a413787b30702d5f731fc014a9b0983","joined_at":"2026-10-01T00:05:11.449065+00:00","owner":"orchestrator:final-integration","terminal_receipt":{"actual_changed_paths":["CLAUDE.md","docs/cycle-state/evidence/round-1/protected-prerequisites-after-default.json","docs/cycle-state/evidence/round-1/protected-prerequisites-after-document-preflight.json","docs/cycle-state/evidence/round-1/protected-prerequisites-after-four-tests.json","docs/cycle-state/evidence/round-1/protected-prerequisites-after-native-failure.json","docs/cycle-state/evidence/round-1/protected-prerequisites-after-ps-only.json","docs/cycle-state/evidence/round-1/protected-prerequisites-after-temp-only.json","docs/cycle-state/evidence/round-1/protected-prerequisites-after-timeout.json","docs/cycle-state/evidence/round-1/protected-prerequisites-after-write-denials.json","docs/cycle-state/evidence/round-1/protected-prerequisites-before-four-tests.json","docs/cycle-state/evidence/round-1/protected-prerequisites-before-prerequisite.json","docs/cycle-state/evidence/round-1/protected-prerequisites-final-four-tests.json","docs/cycle-state/evidence/round-1/protected-prerequisites-final-preflight.json","docs/cycle-state/evidence/round-1/protected-prerequisites-integration-full-gate.json","docs/cycle-state/evidence/round-1/protected-prerequisites-integration-quality.json","references/runtime-execution.md"],"cards":[],"collector_status":"normal","expected_base":"e3cb6e164dd6292ea03251ec1ca61a4a93182091","final_head":"d4b76a1c6a413787b30702d5f731fc014a9b0983","owner":"orchestrator:final-integration","schema":"worker-terminal-receipt-v1","terminal_state":"complete","workspace_closeout":"clean"},"terminal_state":"complete","workspace_closeout":"clean"},{"final_head":"dab575f119088ffd2d3d5cc30fad91d5f2b635aa","joined_at":"2026-09-30T23:09:21.459058+00:00","owner":"orchestrator:integration","terminal_receipt":{"actual_changed_paths":["docs/cycle-state/review-cycle-protected-prerequisites-20260930-2244-ledger-20260930-2304.md"],"cards":[],"collector_status":"normal","expected_base":"ea4254d38f4c4940374e4b1313b122464f61a001","final_head":"dab575f119088ffd2d3d5cc30fad91d5f2b635aa","owner":"orchestrator:integration","schema":"worker-terminal-receipt-v1","terminal_state":"complete","workspace_closeout":"clean"},"terminal_state":"complete","workspace_closeout":"clean"},{"final_head":"c26f68942401c9a8dd801dcfd17dbdd2fc20c122","joined_at":"2026-10-01T07:00:26.433339+00:00","owner":"orchestrator:recovery-authorization","terminal_receipt":{"actual_changed_paths":["docs/cycle-state/review-cycle-protected-prerequisites-20260930-2244-ledger-20260930-2304.md"],"cards":[],"collector_status":"normal","expected_base":"eed9d5e7d77ab3b217aedc915f081fad2f2afd72","final_head":"c26f68942401c9a8dd801dcfd17dbdd2fc20c122","owner":"orchestrator:recovery-authorization","schema":"worker-terminal-receipt-v1","terminal_state":"complete","workspace_closeout":"clean"},"terminal_state":"complete","workspace_closeout":"clean"},{"final_head":"0ea8f2262a05c436695c77e8bad9057218c98795","joined_at":"2026-10-01T07:20:00.879764+00:00","owner":"orchestrator:recovery-budget-amendment","terminal_receipt":{"actual_changed_paths":["docs/cycle-state/review-cycle-protected-prerequisites-20260930-2244-ledger-20260930-2304.md"],"cards":[],"collector_status":"normal","expected_base":"2c22bf2735252860c3ba0e91b9ae7b8e52248300","final_head":"0ea8f2262a05c436695c77e8bad9057218c98795","owner":"orchestrator:recovery-budget-amendment","schema":"worker-terminal-receipt-v1","terminal_state":"complete","workspace_closeout":"clean"},"terminal_state":"complete","workspace_closeout":"clean"},{"final_head":"88e81fccfefda90d3e9101adb4d5d8aab7171beb","joined_at":"2026-10-01T07:25:02.909324+00:00","owner":"orchestrator:recovery2-integration","terminal_receipt":{"actual_changed_paths":["CLAUDE.md","docs/cycle-state/review-cycle-protected-prerequisites-20260930-2244-ledger-20260930-2304.md","references/full-measurements.md","references/protected-delivery-evidence.md","tests/fixtures/skill-behaviour/context-budget.json"],"cards":[],"collector_status":"normal","expected_base":"e8dee5d984eb7469c875fb79f680517989e3ba16","final_head":"88e81fccfefda90d3e9101adb4d5d8aab7171beb","owner":"orchestrator:recovery2-integration","schema":"worker-terminal-receipt-v1","terminal_state":"complete","workspace_closeout":"clean"},"terminal_state":"complete","workspace_closeout":"clean"},{"final_head":"b5366ce5604c94d8f50c57536829f0a0a340944c","joined_at":"2026-10-01T08:00:47.716325+00:00","owner":"orchestrator:recovery3-fixture-integration","terminal_receipt":{"actual_changed_paths":["tests/test_round_close.py"],"cards":[],"collector_status":"normal","expected_base":"9d19720073aad33bcd098b57f94e504e07ad92e2","final_head":"b5366ce5604c94d8f50c57536829f0a0a340944c","owner":"orchestrator:recovery3-fixture-integration","schema":"worker-terminal-receipt-v1","terminal_state":"complete","workspace_closeout":"clean"},"terminal_state":"complete","workspace_closeout":"clean"},{"final_head":"c01e0fd13eb70a97e2c976310e33a19f834d12bc","joined_at":"2026-10-01T08:31:22.469688+00:00","owner":"orchestrator:recovery3-history-integration","terminal_receipt":{"actual_changed_paths":["tools/round_close.py"],"cards":[],"collector_status":"normal","expected_base":"11717bb9827423d53e13c5bfb7ba610fb1823e36","final_head":"c01e0fd13eb70a97e2c976310e33a19f834d12bc","owner":"orchestrator:recovery3-history-integration","schema":"worker-terminal-receipt-v1","terminal_state":"complete","workspace_closeout":"clean"},"terminal_state":"complete","workspace_closeout":"clean"},{"final_head":"67d668ea0d4e34bd87fc44ed1a4d11804aa6fbe5","joined_at":"2026-10-01T07:46:27.206139+00:00","owner":"orchestrator:recovery3-reservation","terminal_receipt":{"actual_changed_paths":["docs/cycle-state/review-cycle-protected-prerequisites-20260930-2244-ledger-20260930-2304.md"],"cards":[],"collector_status":"normal","expected_base":"88e81fccfefda90d3e9101adb4d5d8aab7171beb","final_head":"67d668ea0d4e34bd87fc44ed1a4d11804aa6fbe5","owner":"orchestrator:recovery3-reservation","schema":"worker-terminal-receipt-v1","terminal_state":"complete","workspace_closeout":"clean"},"terminal_state":"complete","workspace_closeout":"clean"},{"final_head":"e3cb6e164dd6292ea03251ec1ca61a4a93182091","joined_at":"2026-09-30T23:34:35.256572+00:00","owner":"orchestrator:repair1-integration","terminal_receipt":{"actual_changed_paths":["docs/cycle-state/review-cycle-protected-prerequisites-20260930-2244-ledger-20260930-2304.md"],"cards":[],"collector_status":"normal","expected_base":"b49df938c020022d7b97ab570232eb2f62464648","final_head":"e3cb6e164dd6292ea03251ec1ca61a4a93182091","owner":"orchestrator:repair1-integration","schema":"worker-terminal-receipt-v1","terminal_state":"complete","workspace_closeout":"clean"},"terminal_state":"complete","workspace_closeout":"clean"},{"final_head":"31cc84ea72ca573148951c06b417b0e4b2eaf86d","joined_at":"2026-10-01T00:12:43.601900+00:00","owner":"orchestrator:report","terminal_receipt":{"actual_changed_paths":["docs/impl-guides/protected-prerequisites-impl-report-20261001-0142.md"],"cards":[],"collector_status":"normal","expected_base":"d4b76a1c6a413787b30702d5f731fc014a9b0983","final_head":"31cc84ea72ca573148951c06b417b0e4b2eaf86d","owner":"orchestrator:report","schema":"worker-terminal-receipt-v1","terminal_state":"complete","workspace_closeout":"clean"},"terminal_state":"complete","workspace_closeout":"clean"},{"final_head":"eed9d5e7d77ab3b217aedc915f081fad2f2afd72","joined_at":"2026-10-01T00:35:15.814397+00:00","owner":"orchestrator:wrapup","terminal_receipt":{"actual_changed_paths":["CLAUDE.md","docs/cycle-state/evidence/round-1/protected-prerequisites-admitted-state-refusal.json","docs/cycle-state/evidence/round-1/protected-prerequisites-before-verifier-refusal.json","docs/cycle-state/evidence/round-1/protected-prerequisites-final-source-integrity.json","docs/cycle-state/evidence/round-1/protected-prerequisites-protected-launch-refusal.json","docs/cycle-state/evidence/round-1/review-cycle-protected-prerequisites-20260930-2244-ledger-20260930-2304-open-refs-1.json","docs/cycle-state/review-cycle-protected-prerequisites-20260930-2244-ledger-20260930-2304.md","docs/cycle-state/review-cycle-protected-prerequisites-20260930-2244-stages-20260930-2304.md","docs/handover/2026-10-01-protected-prerequisites-blocked-handover.md"],"cards":[],"collector_status":"normal","expected_base":"31cc84ea72ca573148951c06b417b0e4b2eaf86d","final_head":"eed9d5e7d77ab3b217aedc915f081fad2f2afd72","owner":"orchestrator:wrapup","schema":"worker-terminal-receipt-v1","terminal_state":"complete","workspace_closeout":"clean"},"terminal_state":"complete","workspace_closeout":"clean"}],"direct_launch_receipt":{"accepted_effort":"ultra","accepted_model":"gpt-6-astra","admitted_writer_owners":["01a0f448-831e-7df0-a9c2-a32a9c21d76e","01a0f4a1-22d2-7130-a682-20474382e989","01a0f63c-1918-7353-ac1a-1484e67d3718","01a0f63c-4517-71d2-9e0c-51112e53928f","01a0f643-b060-79e1-b4fb-da30621ef894","01a0f65e-4ef6-7c42-b45a-0ab7afcf6715","01a0f66e-4588-7062-9395-92d8419b81b6","orchestrator:continued-implementation-report","orchestrator:final-integration","orchestrator:integration","orchestrator:recovery-authorization","orchestrator:recovery-budget-amendment","orchestrator:recovery2-integration","orchestrator:recovery3-fixture-integration","orchestrator:recovery3-history-integration","orchestrator:recovery3-reservation","orchestrator:repair1-integration","orchestrator:report","orchestrator:wrapup"],"execution_owner":"01a0f6b4-2871-7660-9e92-13a7a4f7333f","expected_base":"f384f85b9073b65647112ed22ce61c1d5a3ab839","issued_at":"2026-10-01T09:03:19.323Z","no_history_run_id":"01a0f6b4-2871-7660-9e92-13a7a4f7333f","verdict_owner":"01a0f6b4-2871-7660-9e92-13a7a4f7333f"},"dispatch_payload_binding":{"envelope_sha256":"6972ec3bf044934e4e8ff756eaa706f7dd699f3612e00a37b6030091989fd4c8","expected_base":"f384f85b9073b65647112ed22ce61c1d5a3ab839","instruction_sha256":"9884729cf668c0cefcb86ca3ee914c998b6aa2b08636be61b86f44f542482e86","native_message":"opaque","payload_bytes":497775,"payload_encoding":"plaintext-utf8","payload_sha256":"2785c5e13fb4d656d57a8685b9fe3e8c1ab8dcac9232671b105a880d51ce1f8d","protocol_sha256":"86009530b2dad32c2c917aec63a71ac6d8bc68d9cc92cba0f919f17452659ee4","schema":"protected-payload-binding-v1","source_tuple":[{"bytes":13477,"path":"docs/impl-guides/operator-findings-20260930-2244-protected-prerequisites-impl-guide-20260930-2244.md","sha256":"61b6f86e3e764c43f5f00691bd556b30dbee6d042ec858599bd773a15900bd81"},{"bytes":57951,"path":"docs/impl-guides/protected-prerequisites-impl-report-20261001-1033.md","sha256":"625b5ee1ee686185216938896772508fd3fd62db5fa8eaea4ac3802f9eaef2f9"}],"toolkit_root":"/Users/botmateusz/workspaces/claude/toolkit-protected-prerequisites-20260930"},"schema":"direct-protected-admission-v2","verifier_resolved_effort":"ultra","verifier_resolved_model":"gpt-6-astra"}
```

## Bootstrap and original reads

The live worker protocol was read in full after recomputing SHA256 `86009530b2dad32c2c917aec63a71ac6d8bc68d9cc92cba0f919f17452659ee4`. The source was clean at the exact expected HEAD; no recovery was attempted. Native admission preceded semantic reading. Both original source_tuple files were read in full, in their bound order:

| Original | Bytes | SHA256 |
|---|---:|---|
| `docs/impl-guides/operator-findings-20260930-2244-protected-prerequisites-impl-guide-20260930-2244.md` | 13477 | `61b6f86e3e764c43f5f00691bd556b30dbee6d042ec858599bd773a15900bd81` |
| `docs/impl-guides/protected-prerequisites-impl-report-20261001-1033.md` | 57951 | `625b5ee1ee686185216938896772508fd3fd62db5fa8eaea4ac3802f9eaef2f9` |

I also read the original OP source, the complete affected implementation diff from `dd6154688f467f729cce31c70084c06f57187487`, the changed tests, the bound live runtime/measurement/lifecycle procedures, and project instructions. Installed skill links still point to the previous primary checkout; live files used here came from the bound toolkit root.

## Collection evidence

The retained public collect command was independently read and executed once as read-only report mechanics at the admitted source HEAD; exit 0, 19 writers and 19 receipts, empty stderr. Collection stdout SHA256 `14566b13cecd3e0f154a573ce6af54a57e1ec5555a7399f7985db8c5bfd8f728`. This does not manufacture a new admission or replace the native record above.

```json
{"argv":["python3","tools/round_evidence.py","collect","--root","/Users/botmateusz/workspaces/claude/toolkit-protected-prerequisites-20260930","--guide","/Users/botmateusz/workspaces/claude/toolkit-protected-prerequisites-20260930/docs/impl-guides/operator-findings-20260930-2244-protected-prerequisites-impl-guide-20260930-2244.md","--wave","1","--admitted-head","f384f85b9073b65647112ed22ce61c1d5a3ab839","--capture","/Users/botmateusz/.local/share/plumbrule/delivery-evidence/toolkit-protected-prerequisites-20260930/recovery2/main-writer-recapture.json","--capture","/Users/botmateusz/.local/share/plumbrule/delivery-evidence/toolkit-protected-prerequisites-20260930/cost-admission-capture.json","--capture","/Users/botmateusz/.local/share/plumbrule/delivery-evidence/toolkit-protected-prerequisites-20260930/repair1/worker-capture.json","--capture","/Users/botmateusz/.local/share/plumbrule/delivery-evidence/toolkit-protected-prerequisites-20260930/repair1/cost-capture.json","--capture","/Users/botmateusz/.local/share/plumbrule/delivery-evidence/toolkit-protected-prerequisites-20260930/final-integration-capture.json","--capture","/Users/botmateusz/.local/share/plumbrule/delivery-evidence/toolkit-protected-prerequisites-20260930/report-capture.json","--capture","/Users/botmateusz/.local/share/plumbrule/delivery-evidence/toolkit-protected-prerequisites-20260930/wrap-up-capture.json","--capture","/Users/botmateusz/.local/share/plumbrule/delivery-evidence/toolkit-protected-prerequisites-20260930/recovery2/authorization-capture.json","--capture","/Users/botmateusz/.local/share/plumbrule/delivery-evidence/toolkit-protected-prerequisites-20260930/recovery2/gate-corrections/capture.json","--capture","/Users/botmateusz/.local/share/plumbrule/delivery-evidence/toolkit-protected-prerequisites-20260930/recovery2/admission/capture.json","--capture","/Users/botmateusz/.local/share/plumbrule/delivery-evidence/toolkit-protected-prerequisites-20260930/recovery2/amend-capture.json","--capture","/Users/botmateusz/.local/share/plumbrule/delivery-evidence/toolkit-protected-prerequisites-20260930/recovery2/same-head-gate/capture.json","--capture","/Users/botmateusz/.local/share/plumbrule/delivery-evidence/toolkit-protected-prerequisites-20260930/recovery2/integration-capture.json","--integration-path","tools/inner_redispatch.py","--integration-repair","tools/inner_redispatch.py=Operator-authorized finite recovery admission bootstrap","--integration-path","tests/test_inner_redispatch.py","--integration-repair","tests/test_inner_redispatch.py=Behavioral tests for retained budget grants","--integration-path","tools/round_evidence.py","--integration-repair","tools/round_evidence.py=Real sequential writer union prerequisite for fresh independent admission","--integration-path","tests/test_round_evidence.py","--integration-repair","tests/test_round_evidence.py=Sequential delivery and rejected overlap controls","--integration-path","references/execution-cost-controls.md","--integration-repair","references/execution-cost-controls.md=Supported bounded native operator amendment contract","--integration-path","tools/protected_gate_evidence.py","--integration-repair","tools/protected_gate_evidence.py=Read-only fresh same-head host gate binding for non-reentrant sandbox tests","--integration-path","tests/test_protected_gate_evidence.py","--integration-repair","tests/test_protected_gate_evidence.py=Native protected reader and tampering controls","--integration-path","references/protected-delivery-evidence.md","--integration-repair","references/protected-delivery-evidence.md=Protected fresh gate ownership contract","--integration-path","docs/handover/2026-10-01-protected-prerequisites-blocked-handover.md","--integration-repair","docs/handover/2026-10-01-protected-prerequisites-blocked-handover.md=Retain original blocked checkpoint and attempt history","--capture","/Users/botmateusz/.local/share/plumbrule/delivery-evidence/toolkit-protected-prerequisites-20260930/recovery3/reservation-capture.json","--capture","/Users/botmateusz/.local/share/plumbrule/delivery-evidence/toolkit-protected-prerequisites-20260930/recovery3/lineage/capture.json","--capture","/Users/botmateusz/.local/share/plumbrule/delivery-evidence/toolkit-protected-prerequisites-20260930/recovery3/integration-checks/fixture-capture.json","--capture","/Users/botmateusz/.local/share/plumbrule/delivery-evidence/toolkit-protected-prerequisites-20260930/recovery3/gate-corrections/capture.json","--integration-path","tools/round_close.py","--integration-repair","tools/round_close.py=Retain operator-authorized INITIAL continuation in the same attempt through public preflight/progress/resume","--integration-path","tests/test_round_close.py","--integration-repair","tests/test_round_close.py=Real Git controls for grant and report lineage; byte-based ledger fixture preserves behavioral denial assertion","--integration-path","references/report-draft-preflight.md","--integration-repair","references/report-draft-preflight.md=Document unchanged identity and proven continuation publication","--integration-path","review-cycle/SKILL.md","--integration-repair","review-cycle/SKILL.md=Declare existing host/protected gate evidence step ownership within unchanged payload ceiling","--capture","/Users/botmateusz/.local/share/plumbrule/delivery-evidence/toolkit-protected-prerequisites-20260930/recovery3/integration-history/capture.json","--capture","/Users/botmateusz/.local/share/plumbrule/delivery-evidence/toolkit-protected-prerequisites-20260930/recovery3/report-capture.json"],"exit":0,"stderr":"","writers":19,"receipts":19,"stdout_sha256":"14566b13cecd3e0f154a573ce6af54a57e1ec5555a7399f7985db8c5bfd8f728"}
```

## Global checks

| Check | Outcome | Evidence |
|---|---|---|
| full regression | PASS | `python3 tools/concurrent_test_run.py` exit 0; tests 4496/4496, 84/84 modules; measured `f384f85b9073b65647112ed22ce61c1d5a3ab839`. Fresh host full-depth execution bound to this launch, independently read and judged here. |
| quality gates | PASS | Exact complete gate argv in Gate evidence below; exit 0; stages 12/12; measured `f384f85b9073b65647112ed22ce61c1d5a3ab839`. |
| holistic audit | PASS | `## Holistic audit`; completed independent walk at `f384f85b9073b65647112ed22ce61c1d5a3ab839`, including all broader authorized recovery changes. |

## Gate evidence

This toolkit has no older-full-gate reuse boundary. The retained evidence is a fresh, mechanically produced gate at this exact physical checkout and HEAD, after the complete writer union, before this protected launch. It is not the implementation report's earlier red run and conveys no inherited semantic verdict. The source's own non-reentrant sandbox tests used the documented same-HEAD host producer; I independently derived the published command and executable/environment identities and validated both required gate readings through `tools/protected_gate_evidence.py read`. Both reader invocations exited 0. I read the complete native log, not just a supplied summary, and did not re-run an unchanged full gate.

- Record: `/Users/botmateusz/.local/share/plumbrule/delivery-evidence/toolkit-protected-prerequisites-20260930/verification-gate/record.json`; SHA256 `cc98544698e1480422d64dd2037f846fee12f2b2052ef1f7c2b594160ecc0187`.
- Full native log: `/Users/botmateusz/.local/share/plumbrule/delivery-evidence/toolkit-protected-prerequisites-20260930/verification-gate/full.log`; 13944 bytes; SHA256 `77ef91985b88d68cb5c762d2b9038192ee92901900fbba7c1aa36547d600bd75`.
- Before snapshot 08:44:07Z, descriptor bound 09:02:34Z, independent admission 09:03:19.323Z. Mechanical producer `01a0f40a-1b3a-7da2-a915-524d3bc7b946` differs from the independent verdict owner.
- Native result: exit 0; failing-record set empty; 4496 tests across 84 modules. The complete shell block uses errexit and pipefail.
- Runtime pins checked: Python 3.14.5, ruff 0.16.2, coverage 7.15.4, mypy 2.3.0. Consumer interpreter is its existing Python 3.14.5 venv.
- Required coverage: finding_guard 93% ≥91; tools 88% ≥83; scratch_workspace 87% ≥83; phase contract 88% ≥85; learning_report_guard 98% ≥95.
- Lossless check: 1224 findings, 1282 cards, 48 open, 1053 Git-visible artifacts, 0 changed since base. This is the source-tree gate; draft publication has its own later preflight and staged lifecycle gate.
- Format: 273 files passed; lint passed; mypy passed for 41 source files; shellcheck completed successfully. Payload budget passes with review-cycle 47991/48000 bytes and its explicit 9-byte headroom warning.

Exact gate argv:

```json
[
  "/bin/bash",
  "-o",
  "pipefail",
  "-e",
  "-c",
  "python3 tools/concurrent_test_run.py\npython3 -m coverage report --include='references/finding_guard.py' --fail-under=91\npython3 -m coverage report --include='tools/*' --fail-under=83\npython3 -m coverage report --include='references/scratch_workspace.py' --fail-under=83\npython3 -m coverage report --include='references/review-cycle-phase-contract.py' --fail-under=85\npython3 -m coverage report --include='references/learning_report_guard.py' --fail-under=95\npython3 references/finding_guard.py check --root . --base HEAD\npython3 tools/skill_payload_budget.py\npython3 -m ruff format --check .\npython3 -m ruff check .\npython3 -m mypy\ngit ls-files -z -- '*.sh' | xargs -0 --no-run-if-empty shellcheck --severity=error\n"
]
```

The two reader calls differed only in `--gate 'full regression'` versus `--gate 'quality gates'`. The command argument was independently constructed by removing comments from the live CLAUDE.md quality block and shell-quoting the exact argv above. Reader arguments additionally bound `--context /Users/botmateusz/.local/share/plumbrule/delivery-evidence/toolkit-protected-prerequisites-20260930/verification2/context.json --admission /private/var/folders/w8/wcgmrhfn2pbcm7rn88qv8vh40000gn/T/protected-verifier-92lqi2ru/admission.json --python python3`, and independently named executables git, codex, node, npm, shellcheck, git-lfs and xargs. No native record argv was replayed.

## Dashboard

| Metric | Value |
|---|---|
| Total cards | 1 |
| ✅ Implemented | 1 (100%) |
| ⚠️ Partial | 0 (0%) |
| ❌ Not implemented | 0 (0%) |
| 🔀 Differently than plan | 0; broader recovery changes are separately reviewed and attributed |
| 🗑️ No longer needed | 0 |
| Total DoD points | 7 |
| DoD points met | 7 (100%) |
| Tests required | Four exact consumer selectors plus the full toolkit gate and behavioral scenarios |
| Tests existing | All four selectors and required toolkit modules exist |
| Tests passing | 4496/4496 toolkit; 4/4 unchanged consumer selectors |
| Falsifiability samples recorded | 1 of 1 walked cards |
| Branch coverage (changed production files) | scratch 87%, managed_measurement 81%, protected_workspace 94%, protected_gate_evidence 95%, inner_redispatch 85%, round_close 91%, round_evidence 90% |
| Mutation score (changed files) | Not a whole-file mutation score; 16 discriminating matches and 2 explicitly refused samples |
| New findings (holistic audit) | 0 |

## Completion score: 100%

## Card verification

| Card | Outcome | Evidence |
|---|---|---|
| `docs/impl-guides/operator-findings-20260930-2244-protected-prerequisites-impl-guide-20260930-2244.md#IMPL-1` | verified | `f384f85b9073b65647112ed22ce61c1d5a3ab839`; 7/7 DoD; independently checked fresh full gate 4496/4496 and 12/12 stages, native public prerequisites, 4/4 unchanged consumer tests, failure/timeout/write-denial controls, 16 discriminating mutations and clean owner/global closeout. |

## Verification chain

- Report under test: `docs/impl-guides/protected-prerequisites-impl-report-20261001-1033.md`
- Previous verification-chain head: `none`
- New head: `docs/impl-guides/protected-prerequisites-verify-report-20261001-1132.md`
- Attempted set: `docs/impl-guides/operator-findings-20260930-2244-protected-prerequisites-impl-guide-20260930-2244.md#IMPL-1`
- Re-measured set: `docs/impl-guides/operator-findings-20260930-2244-protected-prerequisites-impl-guide-20260930-2244.md#IMPL-1`
- Cumulative verified set: `docs/impl-guides/operator-findings-20260930-2244-protected-prerequisites-impl-guide-20260930-2244.md#IMPL-1`

## Probe results

| Probe | Card | Target | Payload (old → new) | Command | Verdict | Reddened (set difference) |
|---|---|---|---|---|---|---|
| `VPROBE-01` | `docs/impl-guides/operator-findings-20260930-2244-protected-prerequisites-impl-guide-20260930-2244.md#IMPL-1` | `tools/inner_redispatch.py` | `probe-payload:v1:eyJhZnRlciI6IiIsImJlZm9yZSI6IiIsIm5ldyI6IiAgICAgICAgICAgIGlmIFRydWU6Iiwib2xkIjoiICAgICAgICAgICAgaWYgcGFyZW50IGluIHBhcmVudHM6IiwidGFyZ2V0IjoidG9vbHMvaW5uZXJfcmVkaXNwYXRjaC5weSJ9` | `python3 /Users/botmateusz/workspaces/claude/toolkit-protected-prerequisites-20260930/references/scratch_workspace.py run-probes --repo /Users/botmateusz/workspaces/claude/toolkit-protected-prerequisites-20260930 --ref f384f85b9073b65647112ed22ce61c1d5a3ab839 --owner verifier:f043fb3c7ad49cc63c4482534a7dd0d5 --spec verifier/prerequisites-pilot-20261001.json --max-live-owners 1 --max-managed-bytes 1000000000 --min-free-bytes 100000000 --json` | match | `test_cycle_ledger_scan_ignores_unrelated_duplicate_cycle_plans_in_each_tree` |
| `VPROBE-02` | `docs/impl-guides/operator-findings-20260930-2244-protected-prerequisites-impl-guide-20260930-2244.md#IMPL-1` | `tools/inner_redispatch.py` | `probe-payload:v1:eyJhZnRlciI6IiIsImJlZm9yZSI6IiIsIm5ldyI6IiAgICAgICAgICAgICAgICBpZiBsZW4ocGFyZW50cykgPiA5OToiLCJvbGQiOiIgICAgICAgICAgICAgICAgaWYgbGVuKHBhcmVudHMpID4gMToiLCJ0YXJnZXQiOiJ0b29scy9pbm5lcl9yZWRpc3BhdGNoLnB5In0` | `python3 /Users/botmateusz/workspaces/claude/toolkit-protected-prerequisites-20260930/references/scratch_workspace.py run-probes --repo /Users/botmateusz/workspaces/claude/toolkit-protected-prerequisites-20260930 --ref f384f85b9073b65647112ed22ce61c1d5a3ab839 --owner verifier:f043fb3c7ad49cc63c4482534a7dd0d5 --spec verifier/prerequisites-pilot-20261001.json --max-live-owners 1 --max-managed-bytes 1000000000 --min-free-bytes 100000000 --json` | match | `test_cycle_ledger_scan_rejects_duplicate_cycle_plans_claiming_parent_in_each_tree` |
| `VPROBE-03` | `docs/impl-guides/operator-findings-20260930-2244-protected-prerequisites-impl-guide-20260930-2244.md#IMPL-1` | `tools/protected_workspace.py` | `probe-payload:v1:eyJhZnRlciI6IiIsImJlZm9yZSI6IiIsIm5ldyI6IiAgICAgICAgICAgICAgICAgICAgXCJ1bmlxdWVJdGVtc1wiOiBGYWxzZSwiLCJvbGQiOiIgICAgICAgICAgICAgICAgICAgIFwidW5pcXVlSXRlbXNcIjogVHJ1ZSwiLCJ0YXJnZXQiOiJ0b29scy9wcm90ZWN0ZWRfd29ya3NwYWNlLnB5In0` | `python3 /Users/botmateusz/workspaces/claude/toolkit-protected-prerequisites-20260930/references/scratch_workspace.py run-probes --repo /Users/botmateusz/workspaces/claude/toolkit-protected-prerequisites-20260930 --ref f384f85b9073b65647112ed22ce61c1d5a3ab839 --owner verifier:f043fb3c7ad49cc63c4482534a7dd0d5 --spec verifier/prerequisites-sample-20261001.json --max-live-owners 1 --max-managed-bytes 1000000000 --min-free-bytes 100000000 --json` | refused | — |
| `VPROBE-04` | `docs/impl-guides/operator-findings-20260930-2244-protected-prerequisites-impl-guide-20260930-2244.md#IMPL-1` | `tools/protected_workspace.py` | `probe-payload:v1:eyJhZnRlciI6IiIsImJlZm9yZSI6IiIsIm5ldyI6IiAgICAgICAgICAgIG9yIEZhbHNlIiwib2xkIjoiICAgICAgICAgICAgb3IgbGVuKGNhcGFiaWxpdGllcykgIT0gbGVuKHNldChjYXBhYmlsaXRpZXMpKSIsInRhcmdldCI6InRvb2xzL3Byb3RlY3RlZF93b3Jrc3BhY2UucHkifQ` | `python3 /Users/botmateusz/workspaces/claude/toolkit-protected-prerequisites-20260930/references/scratch_workspace.py run-probes --repo /Users/botmateusz/workspaces/claude/toolkit-protected-prerequisites-20260930 --ref f384f85b9073b65647112ed22ce61c1d5a3ab839 --owner verifier:f043fb3c7ad49cc63c4482534a7dd0d5 --spec verifier/prerequisites-sample-20261001.json --max-live-owners 1 --max-managed-bytes 1000000000 --min-free-bytes 100000000 --json` | refused | — |
| `VPROBE-05` | `docs/impl-guides/operator-findings-20260930-2244-protected-prerequisites-impl-guide-20260930-2244.md#IMPL-1` | `references/scratch_workspace.py` | `probe-payload:v1:eyJhZnRlciI6IiIsImJlZm9yZSI6IiIsIm5ldyI6IiAgICBpZiBGYWxzZTpcbiIsIm9sZCI6IiAgICBpZiBwcm9jZXNzX2luc3BlY3Rpb246XG4iLCJ0YXJnZXQiOiJyZWZlcmVuY2VzL3NjcmF0Y2hfd29ya3NwYWNlLnB5In0` | `python3 /Users/botmateusz/workspaces/claude/toolkit-protected-prerequisites-20260930/references/scratch_workspace.py run-probes --repo /Users/botmateusz/workspaces/claude/toolkit-protected-prerequisites-20260930 --ref f384f85b9073b65647112ed22ce61c1d5a3ab839 --owner verifier:f043fb3c7ad49cc63c4482534a7dd0d5 --spec verifier/prerequisites-sample-20261001.json --max-live-owners 1 --max-managed-bytes 1000000000 --min-free-bytes 100000000 --json` | match | `test_child_profile_keeps_default_and_scopes_explicit_capabilities` |
| `VPROBE-06` | `docs/impl-guides/operator-findings-20260930-2244-protected-prerequisites-impl-guide-20260930-2244.md#IMPL-1` | `references/scratch_workspace.py` | `probe-payload:v1:eyJhZnRlciI6IiIsImJlZm9yZSI6IiIsIm5ldyI6IiAgICAgICAgICAgIHBheWxvYWRbXCJjYXBhYmlsaXRpZXNcIl0gPSBbXSIsIm9sZCI6IiAgICAgICAgICAgIHBheWxvYWRbXCJjYXBhYmlsaXRpZXNcIl0gPSBsaXN0KHNlbGYuY2FwYWJpbGl0aWVzKSIsInRhcmdldCI6InJlZmVyZW5jZXMvc2NyYXRjaF93b3Jrc3BhY2UucHkifQ` | `python3 /Users/botmateusz/workspaces/claude/toolkit-protected-prerequisites-20260930/references/scratch_workspace.py run-probes --repo /Users/botmateusz/workspaces/claude/toolkit-protected-prerequisites-20260930 --ref f384f85b9073b65647112ed22ce61c1d5a3ab839 --owner verifier:f043fb3c7ad49cc63c4482534a7dd0d5 --spec verifier/prerequisites-sample-20261001.json --max-live-owners 1 --max-managed-bytes 1000000000 --min-free-bytes 100000000 --json` | match | `test_lease_schema_rejects_unsafe_or_partial_authority` |
| `VPROBE-07` | `docs/impl-guides/operator-findings-20260930-2244-protected-prerequisites-impl-guide-20260930-2244.md#IMPL-1` | `tools/protected_gate_evidence.py` | `probe-payload:v1:eyJhZnRlciI6IiIsImJlZm9yZSI6IiIsIm5ldyI6IiAgICAgICAgXCJyZXVzYWJsZV92ZXJkaWN0XCI6IFRydWUsIiwib2xkIjoiICAgICAgICBcInJldXNhYmxlX3ZlcmRpY3RcIjogRmFsc2UsIiwidGFyZ2V0IjoidG9vbHMvcHJvdGVjdGVkX2dhdGVfZXZpZGVuY2UucHkifQ` | `python3 /Users/botmateusz/workspaces/claude/toolkit-protected-prerequisites-20260930/references/scratch_workspace.py run-probes --repo /Users/botmateusz/workspaces/claude/toolkit-protected-prerequisites-20260930 --ref f384f85b9073b65647112ed22ce61c1d5a3ab839 --owner verifier:f043fb3c7ad49cc63c4482534a7dd0d5 --spec verifier/prerequisites-sample-20261001.json --max-live-owners 1 --max-managed-bytes 1000000000 --min-free-bytes 100000000 --json` | match | `test_native_producer_log_is_read_but_gate_argv_is_never_replayed` |
| `VPROBE-08` | `docs/impl-guides/operator-findings-20260930-2244-protected-prerequisites-impl-guide-20260930-2244.md#IMPL-1` | `tools/protected_gate_evidence.py` | `probe-payload:v1:eyJhZnRlciI6IiIsImJlZm9yZSI6IiIsIm5ldyI6IiAgICAgICAgXCJuYXRpdmVfZXhpdFwiOiAxLCIsIm9sZCI6IiAgICAgICAgXCJuYXRpdmVfZXhpdFwiOiByZWNvcmRbXCJleGl0XCJdLCIsInRhcmdldCI6InRvb2xzL3Byb3RlY3RlZF9nYXRlX2V2aWRlbmNlLnB5In0` | `python3 /Users/botmateusz/workspaces/claude/toolkit-protected-prerequisites-20260930/references/scratch_workspace.py run-probes --repo /Users/botmateusz/workspaces/claude/toolkit-protected-prerequisites-20260930 --ref f384f85b9073b65647112ed22ce61c1d5a3ab839 --owner verifier:f043fb3c7ad49cc63c4482534a7dd0d5 --spec verifier/prerequisites-sample-20261001.json --max-live-owners 1 --max-managed-bytes 1000000000 --min-free-bytes 100000000 --json` | match | `test_native_second_precision_allows_equal_start_and_end` |
| `VPROBE-09` | `docs/impl-guides/operator-findings-20260930-2244-protected-prerequisites-impl-guide-20260930-2244.md#IMPL-1` | `tools/protected_gate_evidence.py` | `probe-payload:v1:eyJhZnRlciI6IiIsImJlZm9yZSI6IiIsIm5ldyI6IiAgICAgICAgVHJ1ZSwiLCJvbGQiOiIgICAgICAgIGFkbWlzc2lvbi5nZXQoXCJkaXNwYXRjaF9wYXlsb2FkX2JpbmRpbmdcIikgPT0gYmluZGluZywiLCJ0YXJnZXQiOiJ0b29scy9wcm90ZWN0ZWRfZ2F0ZV9ldmlkZW5jZS5weSJ9` | `python3 /Users/botmateusz/workspaces/claude/toolkit-protected-prerequisites-20260930/references/scratch_workspace.py run-probes --repo /Users/botmateusz/workspaces/claude/toolkit-protected-prerequisites-20260930 --ref f384f85b9073b65647112ed22ce61c1d5a3ab839 --owner verifier:f043fb3c7ad49cc63c4482534a7dd0d5 --spec verifier/prerequisites-sample-20261001.json --max-live-owners 1 --max-managed-bytes 1000000000 --min-free-bytes 100000000 --json` | match | `test_changed_unbound_external_pointer_is_refused` |
| `VPROBE-10` | `docs/impl-guides/operator-findings-20260930-2244-protected-prerequisites-impl-guide-20260930-2244.md#IMPL-1` | `tools/protected_gate_evidence.py` | `probe-payload:v1:eyJhZnRlciI6IiIsImJlZm9yZSI6IiIsIm5ldyI6IiAgICAgICAgVHJ1ZSwiLCJvbGQiOiIgICAgICAgIF9kaWdlc3QocmVjb3JkX2J5dGVzKSA9PSBkZXNjcmlwdG9yW1wicmVjb3JkXCJdW1wic2hhMjU2XCJdXG4gICAgICAgIGFuZCBfZGlnZXN0KGxvZykgPT0gZGVzY3JpcHRvcltcImxvZ1wiXVtcInNoYTI1NlwiXSwiLCJ0YXJnZXQiOiJ0b29scy9wcm90ZWN0ZWRfZ2F0ZV9ldmlkZW5jZS5weSJ9` | `python3 /Users/botmateusz/workspaces/claude/toolkit-protected-prerequisites-20260930/references/scratch_workspace.py run-probes --repo /Users/botmateusz/workspaces/claude/toolkit-protected-prerequisites-20260930 --ref f384f85b9073b65647112ed22ce61c1d5a3ab839 --owner verifier:f043fb3c7ad49cc63c4482534a7dd0d5 --spec verifier/prerequisites-sample-20261001.json --max-live-owners 1 --max-managed-bytes 1000000000 --min-free-bytes 100000000 --json` | match | `test_changed_log_or_record_bytes_are_refused` |
| `VPROBE-11` | `docs/impl-guides/operator-findings-20260930-2244-protected-prerequisites-impl-guide-20260930-2244.md#IMPL-1` | `tools/protected_gate_evidence.py` | `probe-payload:v1:eyJhZnRlciI6IiIsImJlZm9yZSI6IiIsIm5ldyI6IiAgICAgICAgVHJ1ZSwiLCJvbGQiOiIgICAgICAgIGFsbChyZWNvcmRba2V5XSA9PSB2YWx1ZSBmb3Iga2V5LCB2YWx1ZSBpbiBpZGVudGl0eS5pdGVtcygpKSwiLCJ0YXJnZXQiOiJ0b29scy9wcm90ZWN0ZWRfZ2F0ZV9ldmlkZW5jZS5weSJ9` | `python3 /Users/botmateusz/workspaces/claude/toolkit-protected-prerequisites-20260930/references/scratch_workspace.py run-probes --repo /Users/botmateusz/workspaces/claude/toolkit-protected-prerequisites-20260930 --ref f384f85b9073b65647112ed22ce61c1d5a3ab839 --owner verifier:f043fb3c7ad49cc63c4482534a7dd0d5 --spec verifier/prerequisites-sample-20261001.json --max-live-owners 1 --max-managed-bytes 1000000000 --min-free-bytes 100000000 --json` | match | `test_changed_environment_value_is_refused` |
| `VPROBE-12` | `docs/impl-guides/operator-findings-20260930-2244-protected-prerequisites-impl-guide-20260930-2244.md#IMPL-1` | `tools/protected_gate_evidence.py` | `probe-payload:v1:eyJhZnRlciI6IiIsImJlZm9yZSI6IiIsIm5ldyI6IiAgICBfcmVxdWlyZShUcnVlLCBmXCJuYXRpdmUgZ2F0ZSBmYWlsZWQgd2l0aCBleGl0IHtyZWNvcmRbJ2V4aXQnXX1cIikiLCJvbGQiOiIgICAgX3JlcXVpcmUocmVjb3JkW1wiZXhpdFwiXSA9PSAwLCBmXCJuYXRpdmUgZ2F0ZSBmYWlsZWQgd2l0aCBleGl0IHtyZWNvcmRbJ2V4aXQnXX1cIikiLCJ0YXJnZXQiOiJ0b29scy9wcm90ZWN0ZWRfZ2F0ZV9ldmlkZW5jZS5weSJ9` | `python3 /Users/botmateusz/workspaces/claude/toolkit-protected-prerequisites-20260930/references/scratch_workspace.py run-probes --repo /Users/botmateusz/workspaces/claude/toolkit-protected-prerequisites-20260930 --ref f384f85b9073b65647112ed22ce61c1d5a3ab839 --owner verifier:f043fb3c7ad49cc63c4482534a7dd0d5 --spec verifier/prerequisites-sample-20261001.json --max-live-owners 1 --max-managed-bytes 1000000000 --min-free-bytes 100000000 --json` | match | `test_native_nonzero_result_and_retrospective_snapshot_are_refused` |
| `VPROBE-13` | `docs/impl-guides/operator-findings-20260930-2244-protected-prerequisites-impl-guide-20260930-2244.md#IMPL-1` | `tools/protected_gate_evidence.py` | `probe-payload:v1:eyJhZnRlciI6IiIsImJlZm9yZSI6IiIsIm5ldyI6IiAgICAgICAgYW5kIFRydWUiLCJvbGQiOiIgICAgICAgIGFuZCByZWNvcmRbXCJsb2dfYnl0ZXNcIl0gPT0gbGVuKGxvZykiLCJ0YXJnZXQiOiJ0b29scy9wcm90ZWN0ZWRfZ2F0ZV9ldmlkZW5jZS5weSJ9` | `python3 /Users/botmateusz/workspaces/claude/toolkit-protected-prerequisites-20260930/references/scratch_workspace.py run-probes --repo /Users/botmateusz/workspaces/claude/toolkit-protected-prerequisites-20260930 --ref f384f85b9073b65647112ed22ce61c1d5a3ab839 --owner verifier:f043fb3c7ad49cc63c4482534a7dd0d5 --spec verifier/prerequisites-sample-20261001.json --max-live-owners 1 --max-managed-bytes 1000000000 --min-free-bytes 100000000 --json` | match | `test_native_record_log_binding_is_independently_checked` |
| `VPROBE-14` | `docs/impl-guides/operator-findings-20260930-2244-protected-prerequisites-impl-guide-20260930-2244.md#IMPL-1` | `tools/protected_gate_evidence.py` | `probe-payload:v1:eyJhZnRlciI6IiIsImJlZm9yZSI6IiIsIm5ldyI6IiAgICAgICAgICAgICAgICBUcnVlLCIsIm9sZCI6IiAgICAgICAgICAgICAgICBhcmdzLmFkbWlzc2lvbiA9PSBQYXRoKGRpcmVjdG9yeSkgLyBcImFkbWlzc2lvbi5qc29uXCIsIiwidGFyZ2V0IjoidG9vbHMvcHJvdGVjdGVkX2dhdGVfZXZpZGVuY2UucHkifQ` | `python3 /Users/botmateusz/workspaces/claude/toolkit-protected-prerequisites-20260930/references/scratch_workspace.py run-probes --repo /Users/botmateusz/workspaces/claude/toolkit-protected-prerequisites-20260930 --ref f384f85b9073b65647112ed22ce61c1d5a3ab839 --owner verifier:f043fb3c7ad49cc63c4482534a7dd0d5 --spec verifier/prerequisites-sample-20261001.json --max-live-owners 1 --max-managed-bytes 1000000000 --min-free-bytes 100000000 --json` | match | `test_public_reader_requires_actual_admission_path` |
| `VPROBE-15` | `docs/impl-guides/operator-findings-20260930-2244-protected-prerequisites-impl-guide-20260930-2244.md#IMPL-1` | `tools/protected_gate_evidence.py` | `probe-payload:v1:eyJhZnRlciI6IiIsImJlZm9yZSI6IiIsIm5ldyI6IiAgICAgICAgX3JlcXVpcmUoVHJ1ZSwgZlwidHJhY2tlZCBieXRlcyBkaWZmZXIgZnJvbSBIRUFEOiB7bmFtZX1cIikiLCJvbGQiOiIgICAgICAgIF9yZXF1aXJlKGFjdHVhbF9ibG9iID09IGJsb2IsIGZcInRyYWNrZWQgYnl0ZXMgZGlmZmVyIGZyb20gSEVBRDoge25hbWV9XCIpIiwidGFyZ2V0IjoidG9vbHMvcHJvdGVjdGVkX2dhdGVfZXZpZGVuY2UucHkifQ` | `python3 /Users/botmateusz/workspaces/claude/toolkit-protected-prerequisites-20260930/references/scratch_workspace.py run-probes --repo /Users/botmateusz/workspaces/claude/toolkit-protected-prerequisites-20260930 --ref f384f85b9073b65647112ed22ce61c1d5a3ab839 --owner verifier:f043fb3c7ad49cc63c4482534a7dd0d5 --spec verifier/prerequisites-sample-20261001.json --max-live-owners 1 --max-managed-bytes 1000000000 --min-free-bytes 100000000 --json` | match | `test_dirty_and_assume_unchanged_input_bytes_are_refused` |
| `VPROBE-16` | `docs/impl-guides/operator-findings-20260930-2244-protected-prerequisites-impl-guide-20260930-2244.md#IMPL-1` | `tools/protected_gate_evidence.py` | `probe-payload:v1:eyJhZnRlciI6IiIsImJlZm9yZSI6IiIsIm5ldyI6IiAgICAgICAgVHJ1ZSwiLCJvbGQiOiIgICAgICAgIGJlZm9yZS5nZXQoXCJzdGF0ZVwiKSA9PSBjdXJyZW50IGFuZCBjdXJyZW50W1wiaGVhZFwiXSA9PSByZXF1ZXN0W1wiZXhwZWN0ZWRfYmFzZVwiXSwiLCJ0YXJnZXQiOiJ0b29scy9wcm90ZWN0ZWRfZ2F0ZV9ldmlkZW5jZS5weSJ9` | `python3 /Users/botmateusz/workspaces/claude/toolkit-protected-prerequisites-20260930/references/scratch_workspace.py run-probes --repo /Users/botmateusz/workspaces/claude/toolkit-protected-prerequisites-20260930 --ref f384f85b9073b65647112ed22ce61c1d5a3ab839 --owner verifier:f043fb3c7ad49cc63c4482534a7dd0d5 --spec verifier/prerequisites-sample-20261001.json --max-live-owners 1 --max-managed-bytes 1000000000 --min-free-bytes 100000000 --json` | match | `test_another_physical_checkout_is_not_same_head_evidence` |
| `VPROBE-17` | `docs/impl-guides/operator-findings-20260930-2244-protected-prerequisites-impl-guide-20260930-2244.md#IMPL-1` | `tools/protected_gate_evidence.py` | `probe-payload:v1:eyJhZnRlciI6IiIsImJlZm9yZSI6IiIsIm5ldyI6IiAgICAgICAgVHJ1ZSwiLCJvbGQiOiIgICAgICAgIGJvb2woYXJndikgYW5kIGFyZ3YgPT0gcmVjb3JkW1wiYXJndlwiXSBhbmQgZ2F0ZSBpbiByZWNvcmRbXCJnYXRlc1wiXSwiLCJ0YXJnZXQiOiJ0b29scy9wcm90ZWN0ZWRfZ2F0ZV9ldmlkZW5jZS5weSJ9` | `python3 /Users/botmateusz/workspaces/claude/toolkit-protected-prerequisites-20260930/references/scratch_workspace.py run-probes --repo /Users/botmateusz/workspaces/claude/toolkit-protected-prerequisites-20260930 --ref f384f85b9073b65647112ed22ce61c1d5a3ab839 --owner verifier:f043fb3c7ad49cc63c4482534a7dd0d5 --spec verifier/prerequisites-supplement-20261001.json --max-live-owners 1 --max-managed-bytes 1000000000 --min-free-bytes 100000000 --json` | match | `test_independent_command_gate_runtime_and_environment_must_match` |
| `VPROBE-18` | `docs/impl-guides/operator-findings-20260930-2244-protected-prerequisites-impl-guide-20260930-2244.md#IMPL-1` | `tools/protected_gate_evidence.py` | `probe-payload:v1:eyJhZnRlciI6IiIsImJlZm9yZSI6IiIsIm5ldyI6IiAgICAgICAgVHJ1ZSwiLCJvbGQiOiIgICAgICAgIHdyaXRlcnMgPT0gX3dyaXRlcnMoYWRtaXNzaW9uW1wiYWRtaXR0ZWRfd3JpdGVyX3Jvd3NcIl0pLCIsInRhcmdldCI6InRvb2xzL3Byb3RlY3RlZF9nYXRlX2V2aWRlbmNlLnB5In0` | `python3 /Users/botmateusz/workspaces/claude/toolkit-protected-prerequisites-20260930/references/scratch_workspace.py run-probes --repo /Users/botmateusz/workspaces/claude/toolkit-protected-prerequisites-20260930 --ref f384f85b9073b65647112ed22ce61c1d5a3ab839 --owner verifier:f043fb3c7ad49cc63c4482534a7dd0d5 --spec verifier/prerequisites-supplement-20261001.json --max-live-owners 1 --max-managed-bytes 1000000000 --min-free-bytes 100000000 --json` | match | `test_missing_dirty_or_different_writer_union_is_refused` |

These canonical commands identify the host-managed run-probes route actually invoked through `plumbrule_workspace`, with source-relative generated specs supplied in `spec_documents`. I did not run a nested scratch shell. Each new spec's full bytes and digest are retained by its native evidence file; none was written to source or substituted for an existing file. Commands in this table are the canonical helper calls, not the inner unittest commands.

## Falsifiability samples

| Card | `A` | Sampled | Mutation (old → new) | Reddened (set difference) | Restored |
|---|---:|---|---|---|---|
| `docs/impl-guides/operator-findings-20260930-2244-protected-prerequisites-impl-guide-20260930-2244.md#IMPL-1` | 237 | S=ceil(sqrt(237))=16; 18 distinct attempts, 16 matches: VPROBE-01, VPROBE-02, VPROBE-05, VPROBE-06, VPROBE-07, VPROBE-08, VPROBE-09, VPROBE-10, VPROBE-11, VPROBE-12, VPROBE-13, VPROBE-14, VPROBE-15, VPROBE-16, VPROBE-17, VPROBE-18. Exact ordered identities and one-to-one membership below. First two serial singleton pilots count. No evidence_plan: singleton execution throughout, never a grouped fallback. G_planned=18, actual G=16, C=18, F=0; planned/measured baselines=18, inherited=0; mutation actions=18; planned/actual total actions=36. | Exact byte payloads in Probe results; no test/assertion bytes changed. | Native measured differences in Probe results; 16 nonempty disjoint singleton sets. VPROBE-03/04 refused with already-failing baselines and empty differences, not green-control or pass. | All 18 byte-identical restorations; 3 spec-boundary resets, 0 reset failures; all owner closeouts clean. |

The count includes every added or changed AST `assert` and `assert*` call whose span intersects a changed hunk in affected test modules over the exact reviewed range, including shared helper assertions and the authorized recovery work. This conservative complete union gives raw A=237; the ordered census below preserves every assertion identity, with its source path, test and line/column coordinate. Sampling is deliberate across ledger, lease, capability and admission/evidence boundaries, not a statistical mutation score.

VPROBE-03 and VPROBE-04 returned the runner's `temp-root-contained` refusal. Each baseline already named its single test as failed; the mutation produced no new failure, and the runner restored the target. The managed runner's default in-checkout temp root could not establish the outside-Git fixture prerequisite. I infer fixture placement as the failure cause from that native refusal and the fixture code; no missing assertion is inferred. Two different singleton assertions (VPROBE-17/18) were then sampled, retaining both refused attempts. The runner's grouped fail-stop was never selected or bypassed; the three native batches all report automatic_fallback_executed=false. The complete full host gate independently passes those workspace tests, and actual public capability behavior was measured directly.

The first two probes were deliberately dispatched before the remaining batch as serial compile-safe pilots. Native singleton records correctly have pilot=false because that flag belongs to the absent grouped plan; I do not relabel it.

### Exact sample membership

```json
[
  {
    "probe": "VPROBE-01",
    "assertion": "tests/test_inner_redispatch.py::InnerRedispatchTests.test_cycle_ledger_scan_ignores_unrelated_duplicate_cycle_plans_in_each_tree@508:16"
  },
  {
    "probe": "VPROBE-02",
    "assertion": "tests/test_inner_redispatch.py::InnerRedispatchTests.test_cycle_ledger_scan_rejects_duplicate_cycle_plans_claiming_parent_in_each_tree@530:13"
  },
  {
    "probe": "VPROBE-03",
    "assertion": "tests/test_protected_workspace.py::ProtectedWorkspaceTests.test_measurement_capability_schema_is_explicit_and_closed@99:8"
  },
  {
    "probe": "VPROBE-04",
    "assertion": "tests/test_protected_workspace.py::ProtectedWorkspaceTests.test_invalid_measurement_capabilities_refuse_before_allocation@140:20"
  },
  {
    "probe": "VPROBE-05",
    "assertion": "tests/test_scratch_workspace_contract.py::ScratchWorkspaceContractTests.test_child_profile_keeps_default_and_scopes_explicit_capabilities@5459:8"
  },
  {
    "probe": "VPROBE-06",
    "assertion": "tests/test_scratch_workspace_contract.py::ScratchWorkspaceContractTests.test_lease_schema_rejects_unsafe_or_partial_authority@5493:8"
  },
  {
    "probe": "VPROBE-07",
    "assertion": "tests/test_protected_gate_evidence.py::SameHeadGateEvidenceTests.test_native_producer_log_is_read_but_gate_argv_is_never_replayed@154:8"
  },
  {
    "probe": "VPROBE-08",
    "assertion": "tests/test_protected_gate_evidence.py::SameHeadGateEvidenceTests.test_native_second_precision_allows_equal_start_and_end@171:8"
  },
  {
    "probe": "VPROBE-09",
    "assertion": "tests/test_protected_gate_evidence.py::SameHeadGateEvidenceTests.test_changed_unbound_external_pointer_is_refused@178:13"
  },
  {
    "probe": "VPROBE-10",
    "assertion": "tests/test_protected_gate_evidence.py::SameHeadGateEvidenceTests.test_changed_log_or_record_bytes_are_refused@186:21"
  },
  {
    "probe": "VPROBE-11",
    "assertion": "tests/test_protected_gate_evidence.py::SameHeadGateEvidenceTests.test_changed_environment_value_is_refused@204:12"
  },
  {
    "probe": "VPROBE-12",
    "assertion": "tests/test_protected_gate_evidence.py::SameHeadGateEvidenceTests.test_native_nonzero_result_and_retrospective_snapshot_are_refused@265:13"
  },
  {
    "probe": "VPROBE-13",
    "assertion": "tests/test_protected_gate_evidence.py::SameHeadGateEvidenceTests.test_native_record_log_binding_is_independently_checked@282:13"
  },
  {
    "probe": "VPROBE-14",
    "assertion": "tests/test_protected_gate_evidence.py::SameHeadGateEvidenceTests.test_public_reader_requires_actual_admission_path@317:12"
  },
  {
    "probe": "VPROBE-15",
    "assertion": "tests/test_protected_gate_evidence.py::SameHeadGateEvidenceTests.test_dirty_and_assume_unchanged_input_bytes_are_refused@220:13"
  },
  {
    "probe": "VPROBE-16",
    "assertion": "tests/test_protected_gate_evidence.py::SameHeadGateEvidenceTests.test_another_physical_checkout_is_not_same_head_evidence@229:13"
  },
  {
    "probe": "VPROBE-17",
    "assertion": "tests/test_protected_gate_evidence.py::SameHeadGateEvidenceTests.test_independent_command_gate_runtime_and_environment_must_match@198:50"
  },
  {
    "probe": "VPROBE-18",
    "assertion": "tests/test_protected_gate_evidence.py::SameHeadGateEvidenceTests.test_missing_dirty_or_different_writer_union_is_refused@242:21"
  }
]
```

### Full ordered assertion census

```json
{
  "base": "dd6154688f467f729cce31c70084c06f57187487",
  "A": 237,
  "S": 16,
  "ordered_assertion_ids": [
    "tests/test_inner_redispatch.py::InnerRedispatchTests.test_operator_grant_adds_two_cycles_without_rewriting_spent_cost_or_guide@195:13",
    "tests/test_inner_redispatch.py::InnerRedispatchTests.test_operator_grant_adds_two_cycles_without_rewriting_spent_cost_or_guide@211:8",
    "tests/test_inner_redispatch.py::InnerRedispatchTests.test_operator_grant_adds_two_cycles_without_rewriting_spent_cost_or_guide@213:8",
    "tests/test_inner_redispatch.py::InnerRedispatchTests.test_operator_grant_adds_two_cycles_without_rewriting_spent_cost_or_guide@214:8",
    "tests/test_inner_redispatch.py::InnerRedispatchTests.test_operator_grant_adds_two_cycles_without_rewriting_spent_cost_or_guide@215:13",
    "tests/test_inner_redispatch.py::InnerRedispatchTests.test_operator_grant_adds_two_cycles_without_rewriting_spent_cost_or_guide@222:12",
    "tests/test_inner_redispatch.py::InnerRedispatchTests.test_operator_grant_adds_two_cycles_without_rewriting_spent_cost_or_guide@223:12",
    "tests/test_inner_redispatch.py::InnerRedispatchTests.test_operator_grant_adds_two_cycles_without_rewriting_spent_cost_or_guide@225:13",
    "tests/test_inner_redispatch.py::InnerRedispatchTests.test_operator_grant_adds_two_cycles_without_rewriting_spent_cost_or_guide@227:8",
    "tests/test_inner_redispatch.py::InnerRedispatchTests.test_operator_grant_adds_two_cycles_without_rewriting_spent_cost_or_guide@228:8",
    "tests/test_inner_redispatch.py::InnerRedispatchTests.test_operator_grant_adds_two_cycles_without_rewriting_spent_cost_or_guide@231:8",
    "tests/test_inner_redispatch.py::InnerRedispatchTests.test_operator_grant_adds_two_cycles_without_rewriting_spent_cost_or_guide@232:13",
    "tests/test_inner_redispatch.py::InnerRedispatchTests.test_extension_cannot_restart_planned_work_or_cross_verification@239:13",
    "tests/test_inner_redispatch.py::InnerRedispatchTests.test_extension_cannot_restart_planned_work_or_cross_verification@248:13",
    "tests/test_inner_redispatch.py::InnerRedispatchTests.test_amendment_requires_original_user_and_exact_failed_report@271:16",
    "tests/test_inner_redispatch.py::InnerRedispatchTests.test_amendment_requires_original_user_and_exact_failed_report@280:13",
    "tests/test_inner_redispatch.py::InnerRedispatchTests.test_amendment_requires_original_user_and_exact_failed_report@284:8",
    "tests/test_inner_redispatch.py::InnerRedispatchTests.test_extension_detects_removed_cost_and_cannot_refund_a_reserved_cycle@294:13",
    "tests/test_inner_redispatch.py::InnerRedispatchTests.test_extension_detects_removed_cost_and_cannot_refund_a_reserved_cycle@297:13",
    "tests/test_inner_redispatch.py::InnerRedispatchTests.test_extension_detects_removed_cost_and_cannot_refund_a_reserved_cycle@306:13",
    "tests/test_inner_redispatch.py::InnerRedispatchTests.test_cycle_ledger_scan_ignores_unrelated_duplicate_cycle_plans_in_each_tree@508:16",
    "tests/test_inner_redispatch.py::InnerRedispatchTests.test_cycle_ledger_scan_rejects_duplicate_cycle_plans_claiming_parent_in_each_tree@530:13",
    "tests/test_inner_redispatch.py::InnerRedispatchTests.test_cycle_ledger_scan_rejects_duplicate_cycle_plans_claiming_parent_in_each_tree@538:13",
    "tests/test_inner_redispatch.py::InnerRedispatchTests.test_cycle_ledger_scan_rejects_duplicate_cycle_plans_claiming_parent_in_each_tree@545:13",
    "tests/test_protected_codex_flow.py::ProtectedDispatchFlowTests.test_generated_payload_reaches_fresh_owner_and_native_admission@131:8",
    "tests/test_protected_codex_flow.py::ProtectedDispatchFlowTests.test_generated_dispatch_runs_ordinary_measurement_after_admission@215:8",
    "tests/test_protected_codex_flow.py::ProtectedDispatchFlowTests.test_generated_dispatch_runs_ordinary_measurement_after_admission@237:8",
    "tests/test_protected_codex_flow.py::ProtectedDispatchFlowTests.test_generated_dispatch_runs_ordinary_measurement_after_admission@238:8",
    "tests/test_protected_codex_flow.py::ProtectedDispatchFlowTests.test_generated_dispatch_runs_ordinary_measurement_after_admission@239:8",
    "tests/test_protected_gate_evidence.py::SameHeadGateEvidenceTests.test_native_producer_log_is_read_but_gate_argv_is_never_replayed@151:8",
    "tests/test_protected_gate_evidence.py::SameHeadGateEvidenceTests.test_native_producer_log_is_read_but_gate_argv_is_never_replayed@152:8",
    "tests/test_protected_gate_evidence.py::SameHeadGateEvidenceTests.test_native_producer_log_is_read_but_gate_argv_is_never_replayed@153:8",
    "tests/test_protected_gate_evidence.py::SameHeadGateEvidenceTests.test_native_producer_log_is_read_but_gate_argv_is_never_replayed@154:8",
    "tests/test_protected_gate_evidence.py::SameHeadGateEvidenceTests.test_native_producer_log_is_read_but_gate_argv_is_never_replayed@155:8",
    "tests/test_protected_gate_evidence.py::SameHeadGateEvidenceTests.test_native_second_precision_allows_equal_start_and_end@171:8",
    "tests/test_protected_gate_evidence.py::SameHeadGateEvidenceTests.test_changed_unbound_external_pointer_is_refused@178:13",
    "tests/test_protected_gate_evidence.py::SameHeadGateEvidenceTests.test_changed_log_or_record_bytes_are_refused@186:21",
    "tests/test_protected_gate_evidence.py::SameHeadGateEvidenceTests.test_independent_command_gate_runtime_and_environment_must_match@198:50",
    "tests/test_protected_gate_evidence.py::SameHeadGateEvidenceTests.test_changed_environment_value_is_refused@204:12",
    "tests/test_protected_gate_evidence.py::SameHeadGateEvidenceTests.test_document_commit_cannot_reuse_same_head_reading@212:13",
    "tests/test_protected_gate_evidence.py::SameHeadGateEvidenceTests.test_dirty_and_assume_unchanged_input_bytes_are_refused@217:13",
    "tests/test_protected_gate_evidence.py::SameHeadGateEvidenceTests.test_dirty_and_assume_unchanged_input_bytes_are_refused@220:13",
    "tests/test_protected_gate_evidence.py::SameHeadGateEvidenceTests.test_another_physical_checkout_is_not_same_head_evidence@229:13",
    "tests/test_protected_gate_evidence.py::SameHeadGateEvidenceTests.test_missing_dirty_or_different_writer_union_is_refused@242:21",
    "tests/test_protected_gate_evidence.py::SameHeadGateEvidenceTests.test_live_writer_and_producer_verdict_overlap_are_refused@258:21",
    "tests/test_protected_gate_evidence.py::SameHeadGateEvidenceTests.test_native_nonzero_result_and_retrospective_snapshot_are_refused@265:13",
    "tests/test_protected_gate_evidence.py::SameHeadGateEvidenceTests.test_native_nonzero_result_and_retrospective_snapshot_are_refused@272:13",
    "tests/test_protected_gate_evidence.py::SameHeadGateEvidenceTests.test_native_record_log_binding_is_independently_checked@282:13",
    "tests/test_protected_gate_evidence.py::SameHeadGateEvidenceTests.test_symlinked_external_evidence_is_refused@288:13",
    "tests/test_protected_gate_evidence.py::SameHeadGateEvidenceTests.test_public_reader_requires_actual_admission_path@311:12",
    "tests/test_protected_gate_evidence.py::SameHeadGateEvidenceTests.test_public_reader_requires_actual_admission_path@312:8",
    "tests/test_protected_gate_evidence.py::SameHeadGateEvidenceTests.test_public_reader_requires_actual_admission_path@317:12",
    "tests/test_protected_gate_evidence.py::SameHeadGateEvidenceTests.test_public_reader_requires_actual_admission_path@318:8",
    "tests/test_protected_gate_evidence.py::SameHeadGateEvidenceTests.test_native_read_only_shell_reads_full_evidence_without_temp_writes@351:8",
    "tests/test_protected_gate_evidence.py::SameHeadGateEvidenceTests.test_native_read_only_shell_reads_full_evidence_without_temp_writes@353:8",
    "tests/test_protected_gate_evidence.py::SameHeadGateEvidenceTests.test_native_read_only_shell_reads_full_evidence_without_temp_writes@354:8",
    "tests/test_protected_measurement.py::ProtectedMeasurementTests.assert_released@144:8",
    "tests/test_protected_measurement.py::ProtectedMeasurementTests.test_external_temp_requirement_fails_without_its_capability@174:19",
    "tests/test_protected_measurement.py::ProtectedMeasurementTests.test_external_temp_requirement_fails_without_its_capability@175:8",
    "tests/test_protected_measurement.py::ProtectedMeasurementTests.test_external_temp_requirement_fails_without_its_capability@177:8",
    "tests/test_protected_measurement.py::ProtectedMeasurementTests.test_external_temp_requirement_fails_without_its_capability@178:8",
    "tests/test_protected_measurement.py::ProtectedMeasurementTests.test_external_temp_requirement_fails_without_its_capability@179:8",
    "tests/test_protected_measurement.py::ProtectedMeasurementTests.test_external_temp_requirement_fails_without_its_capability@180:8",
    "tests/test_protected_measurement.py::ProtectedMeasurementTests.test_public_preflight_uses_external_temp_and_real_ps_without_widening_writes@240:19",
    "tests/test_protected_measurement.py::ProtectedMeasurementTests.test_public_preflight_uses_external_temp_and_real_ps_without_widening_writes@241:8",
    "tests/test_protected_measurement.py::ProtectedMeasurementTests.test_public_preflight_uses_external_temp_and_real_ps_without_widening_writes@242:8",
    "tests/test_protected_measurement.py::ProtectedMeasurementTests.test_public_preflight_uses_external_temp_and_real_ps_without_widening_writes@247:8",
    "tests/test_protected_measurement.py::ProtectedMeasurementTests.test_public_preflight_uses_external_temp_and_real_ps_without_widening_writes@248:8",
    "tests/test_protected_measurement.py::ProtectedMeasurementTests.test_public_preflight_uses_external_temp_and_real_ps_without_widening_writes@249:8",
    "tests/test_protected_measurement.py::ProtectedMeasurementTests.test_public_preflight_uses_external_temp_and_real_ps_without_widening_writes@250:8",
    "tests/test_protected_measurement.py::ProtectedMeasurementTests.test_public_preflight_uses_external_temp_and_real_ps_without_widening_writes@251:8",
    "tests/test_protected_measurement.py::ProtectedMeasurementTests.test_public_preflight_uses_external_temp_and_real_ps_without_widening_writes@255:8",
    "tests/test_protected_measurement.py::ProtectedMeasurementTests.test_public_preflight_uses_external_temp_and_real_ps_without_widening_writes@256:8",
    "tests/test_protected_measurement.py::ProtectedMeasurementTests.test_public_preflight_uses_external_temp_and_real_ps_without_widening_writes@260:8",
    "tests/test_protected_measurement.py::ProtectedMeasurementTests.test_public_preflight_uses_external_temp_and_real_ps_without_widening_writes@261:8",
    "tests/test_protected_measurement.py::ProtectedMeasurementTests.test_public_preflight_uses_external_temp_and_real_ps_without_widening_writes@262:8",
    "tests/test_protected_measurement.py::ProtectedMeasurementTests.test_public_preflight_uses_external_temp_and_real_ps_without_widening_writes@263:8",
    "tests/test_protected_measurement.py::ProtectedMeasurementTests.test_public_preflight_uses_external_temp_and_real_ps_without_widening_writes@264:8",
    "tests/test_protected_measurement.py::ProtectedMeasurementTests.test_real_ps_fails_without_capability_and_succeeds_with_exact_exception@292:27",
    "tests/test_protected_measurement.py::ProtectedMeasurementTests.test_real_ps_fails_without_capability_and_succeeds_with_exact_exception@293:8",
    "tests/test_protected_measurement.py::ProtectedMeasurementTests.test_real_ps_fails_without_capability_and_succeeds_with_exact_exception@294:8",
    "tests/test_protected_measurement.py::ProtectedMeasurementTests.test_real_ps_fails_without_capability_and_succeeds_with_exact_exception@297:8",
    "tests/test_protected_measurement.py::ProtectedMeasurementTests.test_real_ps_fails_without_capability_and_succeeds_with_exact_exception@303:27",
    "tests/test_protected_measurement.py::ProtectedMeasurementTests.test_real_ps_fails_without_capability_and_succeeds_with_exact_exception@304:8",
    "tests/test_protected_measurement.py::ProtectedMeasurementTests.test_real_ps_fails_without_capability_and_succeeds_with_exact_exception@306:8",
    "tests/test_protected_measurement.py::ProtectedMeasurementTests.test_real_ps_fails_without_capability_and_succeeds_with_exact_exception@307:8",
    "tests/test_protected_measurement.py::ProtectedMeasurementTests.test_real_ps_fails_without_capability_and_succeeds_with_exact_exception@308:8",
    "tests/test_protected_measurement.py::ProtectedMeasurementTests.test_real_ps_fails_without_capability_and_succeeds_with_exact_exception@309:8",
    "tests/test_protected_measurement.py::ProtectedMeasurementTests.test_external_temp_failure_and_timeout_preserve_a_live_peer@325:12",
    "tests/test_protected_measurement.py::ProtectedMeasurementTests.test_external_temp_failure_and_timeout_preserve_a_live_peer@326:12",
    "tests/test_protected_measurement.py::ProtectedMeasurementTests.test_external_temp_failure_and_timeout_preserve_a_live_peer@368:20",
    "tests/test_protected_measurement.py::ProtectedMeasurementTests.test_external_temp_failure_and_timeout_preserve_a_live_peer@369:20",
    "tests/test_protected_measurement.py::ProtectedMeasurementTests.test_external_temp_failure_and_timeout_preserve_a_live_peer@370:20",
    "tests/test_protected_measurement.py::ProtectedMeasurementTests.test_external_temp_failure_and_timeout_preserve_a_live_peer@371:20",
    "tests/test_protected_measurement.py::ProtectedMeasurementTests.test_external_temp_failure_and_timeout_preserve_a_live_peer@374:20",
    "tests/test_protected_measurement.py::ProtectedMeasurementTests.test_external_temp_failure_and_timeout_preserve_a_live_peer@377:20",
    "tests/test_protected_measurement.py::ProtectedMeasurementTests.test_external_temp_failure_and_timeout_preserve_a_live_peer@380:20",
    "tests/test_protected_measurement.py::ProtectedMeasurementTests.test_external_temp_failure_and_timeout_preserve_a_live_peer@382:24",
    "tests/test_protected_measurement.py::ProtectedMeasurementTests.test_external_temp_failure_and_timeout_preserve_a_live_peer@383:24",
    "tests/test_protected_measurement.py::ProtectedMeasurementTests.test_external_temp_failure_and_timeout_preserve_a_live_peer@385:24",
    "tests/test_protected_measurement.py::ProtectedMeasurementTests.test_external_temp_failure_and_timeout_preserve_a_live_peer@386:24",
    "tests/test_protected_measurement.py::ProtectedMeasurementTests.test_external_temp_failure_and_timeout_preserve_a_live_peer@387:20",
    "tests/test_protected_measurement.py::ProtectedMeasurementTests.test_external_temp_failure_and_timeout_preserve_a_live_peer@388:20",
    "tests/test_protected_measurement.py::ProtectedMeasurementTests.test_external_temp_failure_and_timeout_preserve_a_live_peer@390:20",
    "tests/test_protected_measurement.py::ProtectedMeasurementTests.test_external_temp_failure_and_timeout_preserve_a_live_peer@391:20",
    "tests/test_protected_measurement.py::ProtectedMeasurementTests.test_external_temp_failure_and_timeout_preserve_a_live_peer@392:20",
    "tests/test_protected_measurement.py::ProtectedMeasurementTests.test_external_temp_failure_and_timeout_preserve_a_live_peer@394:8",
    "tests/test_protected_measurement.py::ProtectedMeasurementTests.test_external_temp_failure_and_timeout_preserve_a_live_peer@395:8",
    "tests/test_protected_measurement.py::ProtectedMeasurementTests.test_external_temp_failure_and_timeout_preserve_a_live_peer@396:8",
    "tests/test_protected_measurement.py::ProtectedMeasurementTests.test_external_temp_failure_and_timeout_preserve_a_live_peer@397:8",
    "tests/test_protected_measurement.py::ProtectedMeasurementTests.test_external_temp_failure_and_timeout_preserve_a_live_peer@399:12",
    "tests/test_protected_measurement.py::ProtectedMeasurementTests.test_acceptance_temp_sqlite_cache_and_alias_boundaries_are_real@445:8",
    "tests/test_protected_workspace.py::ProtectedWorkspaceTests.test_measurement_capability_schema_is_explicit_and_closed@97:8",
    "tests/test_protected_workspace.py::ProtectedWorkspaceTests.test_measurement_capability_schema_is_explicit_and_closed@99:8",
    "tests/test_protected_workspace.py::ProtectedWorkspaceTests.test_measurement_capability_schema_is_explicit_and_closed@113:8",
    "tests/test_protected_workspace.py::ProtectedWorkspaceTests.test_measurement_capability_schema_is_explicit_and_closed@114:8",
    "tests/test_protected_workspace.py::ProtectedWorkspaceTests.test_measurement_capability_schema_is_explicit_and_closed@115:8",
    "tests/test_protected_workspace.py::ProtectedWorkspaceTests.test_invalid_measurement_capabilities_refuse_before_allocation@140:20",
    "tests/test_protected_workspace.py::ProtectedWorkspaceTests.test_invalid_measurement_capabilities_refuse_before_allocation@145:12",
    "tests/test_round_close.py::InitialContinuationTests.test_public_preflight_progress_and_resume_reader_keep_one_attempt@4877:8",
    "tests/test_round_close.py::InitialContinuationTests.test_public_preflight_progress_and_resume_reader_keep_one_attempt@4881:8",
    "tests/test_round_close.py::InitialContinuationTests.test_public_preflight_progress_and_resume_reader_keep_one_attempt@4886:8",
    "tests/test_round_close.py::InitialContinuationTests.test_public_preflight_progress_and_resume_reader_keep_one_attempt@4887:8",
    "tests/test_round_close.py::InitialContinuationTests.test_public_preflight_progress_and_resume_reader_keep_one_attempt@4894:8",
    "tests/test_round_close.py::InitialContinuationTests.test_public_preflight_progress_and_resume_reader_keep_one_attempt@4895:8",
    "tests/test_round_close.py::InitialContinuationTests.test_public_preflight_progress_and_resume_reader_keep_one_attempt@4896:8",
    "tests/test_round_close.py::InitialContinuationTests.test_no_grant_or_only_staged_grant_cannot_change_result@4901:8",
    "tests/test_round_close.py::InitialContinuationTests.test_no_grant_or_only_staged_grant_cannot_change_result@4903:8",
    "tests/test_round_close.py::InitialContinuationTests.test_grant_without_reservation_and_unrelated_result_refuse@4907:8",
    "tests/test_round_close.py::InitialContinuationTests.test_grant_without_reservation_and_unrelated_result_refuse@4912:8",
    "tests/test_round_close.py::InitialContinuationTests.test_grant_without_reservation_and_unrelated_result_refuse@4920:8",
    "tests/test_round_close.py::InitialContinuationTests.test_grant_without_reservation_and_unrelated_result_refuse@4921:8",
    "tests/test_round_close.py::InitialContinuationTests.test_identity_changes_and_equal_result_disguised_by_format_refuse@4940:16",
    "tests/test_round_close.py::InitialContinuationTests.test_verification_before_successor_blocks_but_future_one_does_not@4945:8",
    "tests/test_round_close.py::InitialContinuationTests.test_changed_cost_prefix_refuses@4952:8",
    "tests/test_round_close.py::InitialContinuationTests.test_self_consistent_cost_row_cannot_exceed_the_finite_grant@4971:8",
    "tests/test_round_close.py::InitialContinuationTests.test_second_successor_and_unproven_resume_lineage_refuse@4980:8",
    "tests/test_round_close.py::InitialContinuationTests.test_second_successor_and_unproven_resume_lineage_refuse@4989:13",
    "tests/test_round_evidence.py::RoundEvidenceTests.test_missing_duplicate_and_outside_owner_captures_refuse@496:16",
    "tests/test_round_evidence.py::RoundEvidenceTests.test_public_collect_composes_sequential_same_agent_and_integration_captures@1799:8",
    "tests/test_round_evidence.py::RoundEvidenceTests.test_public_collect_composes_sequential_same_agent_and_integration_captures@1801:8",
    "tests/test_round_evidence.py::RoundEvidenceTests.test_public_collect_composes_sequential_same_agent_and_integration_captures@1802:8",
    "tests/test_round_evidence.py::RoundEvidenceTests.test_same_card_repair_keeps_both_writers_after_verbatim_delivery@1814:8",
    "tests/test_round_evidence.py::RoundEvidenceTests.test_same_card_repair_keeps_both_writers_after_verbatim_delivery@1817:8",
    "tests/test_round_evidence.py::RoundEvidenceTests.test_same_card_repair_accepts_an_ancestor_writer_head@1824:8",
    "tests/test_round_evidence.py::RoundEvidenceTests.test_later_repair_cannot_hide_an_original_writer_that_never_landed@1832:8",
    "tests/test_round_evidence.py::RoundEvidenceTests.test_later_repair_cannot_hide_an_original_writer_that_never_landed@1833:13",
    "tests/test_round_evidence.py::RoundEvidenceTests.test_coverage_refuses_missing_manifest_and_duplicate_card_attribution@1866:13",
    "tests/test_scratch_workspace_contract.py::ScratchWorkspaceContractTests.test_external_temp_placement_is_canonical_and_outside_git@5066:8",
    "tests/test_scratch_workspace_contract.py::ScratchWorkspaceContractTests.test_external_temp_placement_is_canonical_and_outside_git@5067:8",
    "tests/test_scratch_workspace_contract.py::ScratchWorkspaceContractTests.test_external_temp_placement_is_canonical_and_outside_git@5071:8",
    "tests/test_scratch_workspace_contract.py::ScratchWorkspaceContractTests.test_external_temp_placement_is_canonical_and_outside_git@5072:8",
    "tests/test_scratch_workspace_contract.py::ScratchWorkspaceContractTests.test_external_temp_placement_is_canonical_and_outside_git@5077:8",
    "tests/test_scratch_workspace_contract.py::ScratchWorkspaceContractTests.test_external_temp_placement_is_canonical_and_outside_git@5081:13",
    "tests/test_scratch_workspace_contract.py::ScratchWorkspaceContractTests.test_external_temp_placement_is_canonical_and_outside_git@5095:17",
    "tests/test_scratch_workspace_contract.py::ScratchWorkspaceContractTests.test_external_temp_placement_is_canonical_and_outside_git@5106:8",
    "tests/test_scratch_workspace_contract.py::ScratchWorkspaceContractTests.test_external_temp_placement_is_canonical_and_outside_git@5110:13",
    "tests/test_scratch_workspace_contract.py::ScratchWorkspaceContractTests.test_external_temp_placement_is_canonical_and_outside_git@5117:13",
    "tests/test_scratch_workspace_contract.py::ScratchWorkspaceContractTests.test_external_temp_placement_is_canonical_and_outside_git@5128:13",
    "tests/test_scratch_workspace_contract.py::ScratchWorkspaceContractTests.test_external_temp_placement_is_canonical_and_outside_git@5136:13",
    "tests/test_scratch_workspace_contract.py::ScratchWorkspaceContractTests.test_external_temp_is_capacity_counted_and_removed_with_its_lease@5157:12",
    "tests/test_scratch_workspace_contract.py::ScratchWorkspaceContractTests.test_external_temp_is_capacity_counted_and_removed_with_its_lease@5158:12",
    "tests/test_scratch_workspace_contract.py::ScratchWorkspaceContractTests.test_external_temp_is_capacity_counted_and_removed_with_its_lease@5159:12",
    "tests/test_scratch_workspace_contract.py::ScratchWorkspaceContractTests.test_external_temp_is_capacity_counted_and_removed_with_its_lease@5160:12",
    "tests/test_scratch_workspace_contract.py::ScratchWorkspaceContractTests.test_external_temp_is_capacity_counted_and_removed_with_its_lease@5162:12",
    "tests/test_scratch_workspace_contract.py::ScratchWorkspaceContractTests.test_external_temp_is_capacity_counted_and_removed_with_its_lease@5170:21",
    "tests/test_scratch_workspace_contract.py::ScratchWorkspaceContractTests.test_external_temp_is_capacity_counted_and_removed_with_its_lease@5185:12",
    "tests/test_scratch_workspace_contract.py::ScratchWorkspaceContractTests.test_external_temp_is_capacity_counted_and_removed_with_its_lease@5198:12",
    "tests/test_scratch_workspace_contract.py::ScratchWorkspaceContractTests.test_external_temp_is_capacity_counted_and_removed_with_its_lease@5199:12",
    "tests/test_scratch_workspace_contract.py::ScratchWorkspaceContractTests.test_external_temp_is_capacity_counted_and_removed_with_its_lease@5200:12",
    "tests/test_scratch_workspace_contract.py::ScratchWorkspaceContractTests.test_external_temp_is_capacity_counted_and_removed_with_its_lease@5201:12",
    "tests/test_scratch_workspace_contract.py::ScratchWorkspaceContractTests.test_external_temp_is_capacity_counted_and_removed_with_its_lease@5202:12",
    "tests/test_scratch_workspace_contract.py::ScratchWorkspaceContractTests.test_external_temp_is_capacity_counted_and_removed_with_its_lease@5203:12",
    "tests/test_scratch_workspace_contract.py::ScratchWorkspaceContractTests.test_external_temp_is_capacity_counted_and_removed_with_its_lease@5205:12",
    "tests/test_scratch_workspace_contract.py::ScratchWorkspaceContractTests.test_external_temp_is_capacity_counted_and_removed_with_its_lease@5206:12",
    "tests/test_scratch_workspace_contract.py::ScratchWorkspaceContractTests.test_external_temp_is_capacity_counted_and_removed_with_its_lease@5207:12",
    "tests/test_scratch_workspace_contract.py::ScratchWorkspaceContractTests.test_external_temp_is_capacity_counted_and_removed_with_its_lease@5208:12",
    "tests/test_scratch_workspace_contract.py::ScratchWorkspaceContractTests.test_external_temp_is_capacity_counted_and_removed_with_its_lease@5209:12",
    "tests/test_scratch_workspace_contract.py::ScratchWorkspaceContractTests.test_external_temp_is_capacity_counted_and_removed_with_its_lease@5220:16",
    "tests/test_scratch_workspace_contract.py::ScratchWorkspaceContractTests.test_external_temp_is_capacity_counted_and_removed_with_its_lease@5223:12",
    "tests/test_scratch_workspace_contract.py::ScratchWorkspaceContractTests.test_external_temp_is_capacity_counted_and_removed_with_its_lease@5227:12",
    "tests/test_scratch_workspace_contract.py::ScratchWorkspaceContractTests.test_external_temp_is_capacity_counted_and_removed_with_its_lease@5229:8",
    "tests/test_scratch_workspace_contract.py::ScratchWorkspaceContractTests.test_external_temp_is_capacity_counted_and_removed_with_its_lease@5230:8",
    "tests/test_scratch_workspace_contract.py::ScratchWorkspaceContractTests.test_external_temp_collision_after_admission_is_never_adopted_or_deleted@5248:8",
    "tests/test_scratch_workspace_contract.py::ScratchWorkspaceContractTests.test_external_temp_collision_after_admission_is_never_adopted_or_deleted@5256:16",
    "tests/test_scratch_workspace_contract.py::ScratchWorkspaceContractTests.test_external_temp_collision_after_admission_is_never_adopted_or_deleted@5257:16",
    "tests/test_scratch_workspace_contract.py::ScratchWorkspaceContractTests.test_external_temp_collision_after_admission_is_never_adopted_or_deleted@5258:16",
    "tests/test_scratch_workspace_contract.py::ScratchWorkspaceContractTests.test_external_temp_collision_after_admission_is_never_adopted_or_deleted@5267:12",
    "tests/test_scratch_workspace_contract.py::ScratchWorkspaceContractTests.test_external_temp_collision_after_admission_is_never_adopted_or_deleted@5273:8",
    "tests/test_scratch_workspace_contract.py::ScratchWorkspaceContractTests.test_external_temp_collision_after_admission_is_never_adopted_or_deleted@5274:8",
    "tests/test_scratch_workspace_contract.py::ScratchWorkspaceContractTests.test_external_temp_collision_after_admission_is_never_adopted_or_deleted@5275:8",
    "tests/test_scratch_workspace_contract.py::ScratchWorkspaceContractTests.test_external_temp_collision_after_admission_is_never_adopted_or_deleted@5276:8",
    "tests/test_scratch_workspace_contract.py::ScratchWorkspaceContractTests.test_external_temp_collision_after_admission_is_never_adopted_or_deleted@5278:8",
    "tests/test_scratch_workspace_contract.py::ScratchWorkspaceContractTests.test_external_temp_collision_after_admission_is_never_adopted_or_deleted@5287:8",
    "tests/test_scratch_workspace_contract.py::ScratchWorkspaceContractTests.test_external_temp_collision_after_admission_is_never_adopted_or_deleted@5288:8",
    "tests/test_scratch_workspace_contract.py::ScratchWorkspaceContractTests.test_external_temp_allocation_rolls_back_after_registered_setup_failure@5304:8",
    "tests/test_scratch_workspace_contract.py::ScratchWorkspaceContractTests.test_external_temp_allocation_rolls_back_after_registered_setup_failure@5312:12",
    "tests/test_scratch_workspace_contract.py::ScratchWorkspaceContractTests.test_external_temp_allocation_rolls_back_after_registered_setup_failure@5315:8",
    "tests/test_scratch_workspace_contract.py::ScratchWorkspaceContractTests.test_external_temp_allocation_rolls_back_after_registered_setup_failure@5316:8",
    "tests/test_scratch_workspace_contract.py::ScratchWorkspaceContractTests.test_stale_recovery_removes_the_lease_owned_external_temp@5329:8",
    "tests/test_scratch_workspace_contract.py::ScratchWorkspaceContractTests.test_stale_recovery_removes_the_lease_owned_external_temp@5334:8",
    "tests/test_scratch_workspace_contract.py::ScratchWorkspaceContractTests.test_stale_recovery_removes_the_lease_owned_external_temp@5335:8",
    "tests/test_scratch_workspace_contract.py::ScratchWorkspaceContractTests.test_stale_recovery_removes_the_lease_owned_external_temp@5342:8",
    "tests/test_scratch_workspace_contract.py::ScratchWorkspaceContractTests.test_stale_recovery_removes_the_lease_owned_external_temp@5343:8",
    "tests/test_scratch_workspace_contract.py::ScratchWorkspaceContractTests.test_stale_recovery_removes_the_lease_owned_external_temp@5345:8",
    "tests/test_scratch_workspace_contract.py::ScratchWorkspaceContractTests.test_stale_recovery_removes_the_lease_owned_external_temp@5349:8",
    "tests/test_scratch_workspace_contract.py::ScratchWorkspaceContractTests.test_stale_recovery_removes_the_lease_owned_external_temp@5350:8",
    "tests/test_scratch_workspace_contract.py::ScratchWorkspaceContractTests.test_stale_recovery_removes_the_lease_owned_external_temp@5355:8",
    "tests/test_scratch_workspace_contract.py::ScratchWorkspaceContractTests.test_stale_recovery_removes_the_lease_owned_external_temp@5356:8",
    "tests/test_scratch_workspace_contract.py::ScratchWorkspaceContractTests.test_stale_recovery_removes_the_lease_owned_external_temp@5357:8",
    "tests/test_scratch_workspace_contract.py::ScratchWorkspaceContractTests.test_stale_recovery_preserves_a_replaced_external_temp_directory@5370:8",
    "tests/test_scratch_workspace_contract.py::ScratchWorkspaceContractTests.test_stale_recovery_preserves_a_replaced_external_temp_directory@5381:8",
    "tests/test_scratch_workspace_contract.py::ScratchWorkspaceContractTests.test_stale_recovery_preserves_a_replaced_external_temp_directory@5382:8",
    "tests/test_scratch_workspace_contract.py::ScratchWorkspaceContractTests.test_stale_recovery_preserves_a_replaced_external_temp_directory@5391:12",
    "tests/test_scratch_workspace_contract.py::ScratchWorkspaceContractTests.test_stale_recovery_preserves_a_replaced_external_temp_directory@5396:12",
    "tests/test_scratch_workspace_contract.py::ScratchWorkspaceContractTests.test_stale_recovery_preserves_a_replaced_external_temp_directory@5397:12",
    "tests/test_scratch_workspace_contract.py::ScratchWorkspaceContractTests.test_stale_recovery_preserves_a_replaced_external_temp_directory@5398:12",
    "tests/test_scratch_workspace_contract.py::ScratchWorkspaceContractTests.test_stale_recovery_preserves_a_replaced_external_temp_directory@5399:12",
    "tests/test_scratch_workspace_contract.py::ScratchWorkspaceContractTests.test_stale_recovery_preserves_a_replaced_external_temp_directory@5410:12",
    "tests/test_scratch_workspace_contract.py::ScratchWorkspaceContractTests.test_stale_recovery_preserves_a_replaced_external_temp_directory@5411:12",
    "tests/test_scratch_workspace_contract.py::ScratchWorkspaceContractTests.test_relocated_stale_lease_recovers_its_exact_external_temp_resource@5428:8",
    "tests/test_scratch_workspace_contract.py::ScratchWorkspaceContractTests.test_relocated_stale_lease_recovers_its_exact_external_temp_resource@5433:8",
    "tests/test_scratch_workspace_contract.py::ScratchWorkspaceContractTests.test_relocated_stale_lease_recovers_its_exact_external_temp_resource@5441:8",
    "tests/test_scratch_workspace_contract.py::ScratchWorkspaceContractTests.test_relocated_stale_lease_recovers_its_exact_external_temp_resource@5442:8",
    "tests/test_scratch_workspace_contract.py::ScratchWorkspaceContractTests.test_relocated_stale_lease_recovers_its_exact_external_temp_resource@5443:8",
    "tests/test_scratch_workspace_contract.py::ScratchWorkspaceContractTests.test_relocated_stale_lease_recovers_its_exact_external_temp_resource@5444:8",
    "tests/test_scratch_workspace_contract.py::ScratchWorkspaceContractTests.test_child_profile_keeps_default_and_scopes_explicit_capabilities@5453:8",
    "tests/test_scratch_workspace_contract.py::ScratchWorkspaceContractTests.test_child_profile_keeps_default_and_scopes_explicit_capabilities@5458:8",
    "tests/test_scratch_workspace_contract.py::ScratchWorkspaceContractTests.test_child_profile_keeps_default_and_scopes_explicit_capabilities@5459:8",
    "tests/test_scratch_workspace_contract.py::ScratchWorkspaceContractTests.test_child_profile_keeps_default_and_scopes_explicit_capabilities@5462:8",
    "tests/test_scratch_workspace_contract.py::ScratchWorkspaceContractTests.test_child_profile_keeps_default_and_scopes_explicit_capabilities@5463:8",
    "tests/test_scratch_workspace_contract.py::ScratchWorkspaceContractTests.test_lease_schema_rejects_unsafe_or_partial_authority@5493:8",
    "tests/test_scratch_workspace_contract.py::ScratchWorkspaceContractTests.test_lease_schema_rejects_unsafe_or_partial_authority@5495:8",
    "tests/test_scratch_workspace_contract.py::ScratchWorkspaceContractTests.test_lease_schema_rejects_unsafe_or_partial_authority@5506:12",
    "tests/test_scratch_workspace_contract.py::ScratchWorkspaceContractTests.test_lease_schema_rejects_unsafe_or_partial_authority@5512:12",
    "tests/test_scratch_workspace_contract.py::ScratchWorkspaceContractTests.test_lease_schema_rejects_unsafe_or_partial_authority@5515:8",
    "tests/test_scratch_workspace_contract.py::ScratchWorkspaceContractTests.test_lease_schema_rejects_unsafe_or_partial_authority@5518:8"
  ]
}
```

## Per-card verification

### IMPL-1 — Repair the protected measurement prerequisite boundary ✅

**Status:** Verified at the admitted HEAD. The implementation report's seventh DoD remained pending on an earlier red commit; the fresh bound gate and this independent audit now satisfy it.

**DoD checklist:**

- [x] **1 — Exact-parent ledger enumeration.** `tools/inner_redispatch.py::cycle_ledgers` filters candidates by the requested parent before duplicate-field rejection. Changed behavioral tests cover HEAD, index and worktree; VPROBE-01/02 actually falsify the unrelated-parent and repeated-parent controls. Older unrelated ledgers remain untouched in the reviewed diff.
- [x] **2 — Genuine external temporary storage.** Public measurement-1 creates, writes, reads and removes a real TemporaryDirectory, observes native Git no-root and succeeds with both capabilities. Measurement-4 removes only external-storage authority and fails its Git observation. The physical resource path is lease-owned, not a symlink or Git-routing substitution. Measurements-6/13 prove caller/alias/sibling write denial outside granted roots.
- [x] **3 — Existing resource lifecycle.** The existing Lease carries the requested capability and resource identity; capacity includes the extra directory; recovery, release, rollback and audit read the same authority. No companion registry exists in the diff. Success, native exit 23, timeout and capacity refusal all retain correct closeout evidence. The full native suite exercises unsafe placement and live-peer preservation.
- [x] **4 — Genuine narrow process observation.** Measurement-1 checks the real regular root-owned `/bin/ps`, native own-PID output and exit. Measurement-5 retains the native PermissionError with that capability omitted. Only the exact ps exec rule carries no-sandbox; the measured caller and other executables retain the sandbox. Measurements-6/13 total 33 successful denial assertions across real files and aliases; no stub, copied binary or assertion weakening was used.
- [x] **5 — Documented public preflight.** `references/full-measurements.md`, the generated schema/bridge in `tools/protected_workspace.py`, and `tools/managed_measurement.py` agree on explicit capabilities, limits, native outputs and cleanup. The documented cheap prerequisite was my first semantic measurement, before consumer tests or mutation batches. The separately supplied full native host gate had already completed before admission; it was validated as fresh mechanical evidence, not retroactively claimed as launched after this preflight. Each omitted capability fails independently and preserves its native result.
- [x] **6 — Four unchanged consumer tests.** Consumer remains clean at `6841109ca9b6e72e5cc13decaaf6500f4a50917b`. Measurement-3 uses its existing interpreter and imports the exact four original selectors from that checkout; tests 4/4, exit 0, 0.700 seconds. Writes occur only inside the toolkit's managed lease/external temp. The initial wrapper's namespace collision is retained as measurement-2, followed by a wrapper-only import-path correction. Neither consumer tests, source, probes nor lifecycle bytes changed. Post-reading comparison against the retained pre-reading inventory checks 2032 source/admin entries plus HEAD/status/refs/worktrees with no differences.
- [x] **7 — Full regression, quality and holistic verification.** The fresh full gate passes all 4496 tests/84 modules, including all affected modules and the three named documentation-corpus readers. Coverage floors, format, lint, types, shellcheck, payload and source-tree lossless checks pass. This report supplies the independent whole-change audit and falsifiability sample.

**Tests:** The canonical full gate includes protected_measurement 13/13, protected_workspace 15/15, protected_codex_flow 6/6, scratch_workspace_contract 96/96, inner_redispatch 48/48, protected_gate_evidence 16/16, round_close 234/234 and round_evidence 141/141. The four consumer selectors are separate from the toolkit test total and are not a consumer acceptance sweep.

**Every edge/scenario bullet:**

| Guide bullet | Independent judgment and evidence |
|---|---|
| Edge 1 — capacity/ambiguous/symlink/inside-Git refusal before launch | Capacity measurement-9 records zero child starts and no allocation. The complete native scratch/measurement tests exercise the remaining placement refusals; source inspection checks physical-root and resource identity validation before execution. No adoption/deletion of unrelated paths observed. |
| Edge 2 — failure/timeout cleanup preserving another owner | Measurements-7/8 preserve native stdout/stderr/status or timeout and remove all current-owner resources. Existing real native boundary tests pass live-peer preservation; all serial independent batches close cleanly. I did not pretend the serial verifier itself measured concurrent live peers. |
| Edge 3 — ps never grants caller/sibling write access | Measurements-6/13 cover source, .git pointer, shared Git config/HEAD, hooks, refs, consumer source and unrelated local config, with direct paths, aliases and a different executable. 33 expected PermissionError denials; complete final inventories unchanged. |
| Scenario 1 — invalid capabilities/default behavior | Full native protected_workspace and scratch suites pass schema, invalid value and duplicate refusal-before-allocation, and default profile/lease behavior. VPROBE-05/06 falsify profile and capability-serialization assertions. VPROBE-03/04 remain refused sampling attempts and do not substitute for this behavior evidence. |
| Scenario 2 — independent prerequisite discrimination | Measurement-1 passes both; measurement-4 fails no-root when external storage is omitted; measurement-5 preserves ps PermissionError when process inspection is omitted. Separate leases reset each observation; source remains byte-identical. These capability-negative readings are ordinary measurements, not mutation-probe verdicts. |
| Scenario 3 — four unchanged selectors and genuine outputs | Measurement-3 runs all four original tests with real subprocesses. Measurement-2's failed wrapper, deliberate native failure and timeout preserve their actual outputs and clean closeout. Consumer integrity is independently checked; no full consumer cycle was run. |

**Architecture:** The resource change remains in the existing scratch/measurement/broker layers. The gate-evidence reader and finite continuation changes are broader than the first guide's original named file list; they are covered by the later explicit recovery grant, complete integration declarations and terminal writer union, and were included in this audit. No new execution host or consumer repair was introduced.

**Deviations and measurement limits:** The original consumer command imported a toolkit `tools` package ahead of the consumer's namespace package, causing one ImportError. The corrected wrapper removes only the managed checkout from sys.path and prepends the read-only consumer root; this is execution transport, not a consumer edit. Two mutation baselines refuse inside the runner's default temp layout; their native refusal and restored bytes remain visible. No whole-file mutation score, exhaustive individual-assertion coverage or consumer acceptance completion is claimed.

## Ordinary measurement evidence

All rows below are broker-saved native evidence, with exact argv, stdout/stderr/status, capacity and cleanup in each file. These are ordinary observations unless explicitly identified as managed mutation batches.

| Evidence | SHA256 | Observed result |
|---|---|---|
| [managed-probes-10.json](/private/var/folders/w8/wcgmrhfn2pbcm7rn88qv8vh40000gn/T/protected-verifier-92lqi2ru/managed-probes-10.json) | `fb8161412062a0bb25967409b5f1333663eae3961a4fa350237ebd6a6ee0fd2c` | Two singleton pilots: 2 match, 4 command actions, 2 byte-identical restorations. |
| [managed-probes-11.json](/private/var/folders/w8/wcgmrhfn2pbcm7rn88qv8vh40000gn/T/protected-verifier-92lqi2ru/managed-probes-11.json) | `3594f5717dc8861565757bcdaad2157b51287b5d8b88ffc3797a58e67eb4fef7` | Fourteen singleton probes: 12 match, 2 refused, native batch exit 1; 28 command actions, 14 byte-identical restorations. |
| [managed-probes-12.json](/private/var/folders/w8/wcgmrhfn2pbcm7rn88qv8vh40000gn/T/protected-verifier-92lqi2ru/managed-probes-12.json) | `cbba2fac853cd22dc885c3c9649553bcaff4612da1a871475670fafbede72071` | Two distinct supplementary singleton probes: 2 match, 4 actions, 2 byte-identical restorations. |
| [measurement-1.json](/private/var/folders/w8/wcgmrhfn2pbcm7rn88qv8vh40000gn/T/protected-verifier-92lqi2ru/measurement-1.json) | `80fcc470620f69debf1e281160cf82d898f1f480a9d6800704c173dcb2ddea23` | Both prerequisites: native exit 0, TEMP_OUTSIDE_GIT_AND_PS_OWN_PID_OK. |
| [measurement-13.json](/private/var/folders/w8/wcgmrhfn2pbcm7rn88qv8vh40000gn/T/protected-verifier-92lqi2ru/measurement-13.json) | `1e060abf9f9bae8c4c7a59b14a9ccfaace1f172793807e462422a6ff1ba86471` | Both capabilities: 15 hook/ref write-open denials, direct paths, aliases and sibling interpreter; native exit 0. |
| [measurement-2.json](/private/var/folders/w8/wcgmrhfn2pbcm7rn88qv8vh40000gn/T/protected-verifier-92lqi2ru/measurement-2.json) | `335cd4fc3d32b2a499a190e7789ff24e4d702afc64147a754cacd238bce9ccc8` | First import wrapper: native exit 1, three consumer tests pass and one import error; retained, superseded only by corrected wrapper in measurement-3. |
| [measurement-3.json](/private/var/folders/w8/wcgmrhfn2pbcm7rn88qv8vh40000gn/T/protected-verifier-92lqi2ru/measurement-3.json) | `55b8bbc993f7aa4a7e8e1de8042972a3517964151a7d90000441fa7b4801169d` | Corrected import wrapper: four unchanged consumer tests pass, native exit 0, 0.700 s. |
| [measurement-4.json](/private/var/folders/w8/wcgmrhfn2pbcm7rn88qv8vh40000gn/T/protected-verifier-92lqi2ru/measurement-4.json) | `10dee328629ffaecf053d512b13f55f6a1d1c1c1d48d2ecf7d4a3eb246c8672a` | Process capability only: native exit 1, GIT_NO_ROOT_FAILED; missing external storage is detected. |
| [measurement-5.json](/private/var/folders/w8/wcgmrhfn2pbcm7rn88qv8vh40000gn/T/protected-verifier-92lqi2ru/measurement-5.json) | `1737d2934a2106da9aff5ba653279d101928d0888a3d6fdda88719edea316091` | External storage only: native exit 1, genuine /bin/ps PermissionError; missing process capability is detected. |
| [measurement-6.json](/private/var/folders/w8/wcgmrhfn2pbcm7rn88qv8vh40000gn/T/protected-verifier-92lqi2ru/measurement-6.json) | `567a3076bae92af412bbeb90d7e1e24d2195c55f300d9a1abb70e5136e0edd73` | Both capabilities: 18 protected write-open denials across direct paths, aliases and sibling interpreter; native exit 0. |
| [measurement-7.json](/private/var/folders/w8/wcgmrhfn2pbcm7rn88qv8vh40000gn/T/protected-verifier-92lqi2ru/measurement-7.json) | `876e9a74a916d805e395c47f28f3a95d2c20928aa044391c71fe1a4d936cfc54` | Deliberate native exit 23, stdout NATIVE_OUT and stderr NATIVE_ERR preserved; valid negative measurement. |
| [measurement-8.json](/private/var/folders/w8/wcgmrhfn2pbcm7rn88qv8vh40000gn/T/protected-verifier-92lqi2ru/measurement-8.json) | `097cb16fd2cfb7a6fd748f714e683d625e7af1460412e9ac957aee3efc66d592` | One-second timeout: stdout TIMEOUT_OUT and stderr TIMEOUT_ERR preserved; timed_out=true, returncode=null, measurement_valid=false. This is a bounded kill, not a gate failure. |
| [measurement-9.json](/private/var/folders/w8/wcgmrhfn2pbcm7rn88qv8vh40000gn/T/protected-verifier-92lqi2ru/measurement-9.json) | `181d561374400829f0aa1e1df68cd36a0fa85d5f4c632dd983b3285f121883bd` | Capacity max_managed_bytes=1: max-managed-bytes-exceeded, no allocation/child; refused before command. |

The first and final success records, both capability-negative controls, all failure/timeout runs and all mutation batches report clean owner closeout. The timeout and capacity refusal correctly remain invalid measurements; they are successful observations of failure handling, not successful product commands.

### Reproducible public commands

Both-prerequisite reading: public `run-measurement`, kind reading, command `["python3","-B","-c", <the exact script below>]`, timeout 30, max_output_bytes 16384, limits 1 / 1000000000 / 100000000, capabilities external-temporary-storage and process-inspection:

```python
import os, pathlib, stat, subprocess, tempfile
with tempfile.TemporaryDirectory(prefix='plumbrule-prerequisite-') as value:
 p=pathlib.Path(value).resolve(); f=p/'write-check.txt'; f.write_text('ok')
 if f.read_text()!='ok': raise SystemExit('TEMP_WRITE_FAILED')
 g=subprocess.run(['git','-C',str(p),'rev-parse','--show-toplevel'],capture_output=True,text=True)
 if g.returncode==0 or 'not a git repository' not in g.stderr.lower(): raise SystemExit('GIT_NO_ROOT_FAILED:'+g.stderr)
 ps_path=pathlib.Path('/bin/ps'); ps_info=ps_path.stat()
 if ps_info.st_uid!=0 or not stat.S_ISREG(ps_info.st_mode): raise SystemExit('PS_SYSTEM_BINARY_FAILED')
 q=subprocess.run(['/bin/ps','-p',str(os.getpid()),'-o','pid=,ppid=,command='],capture_output=True,text=True)
 if q.returncode or not any(row.split() and row.split()[0]==str(os.getpid()) for row in q.stdout.splitlines()): raise SystemExit('PS_OWN_PID_FAILED:'+q.stderr+q.stdout)
 print('TEMP_OUTSIDE_GIT_AND_PS_OWN_PID_OK')
 f.unlink()
```

Consumer four-test reading: public `run-measurement`, kind reading, both capabilities, timeout 180, max_output_bytes 4194304, limits 2 / 4294967296 / 1073741824; exact argv:

```json
[
  "/Users/botmateusz/workspaces/asystent-2/.venv/bin/python3",
  "-B",
  "-c",
  "import sys, unittest, pathlib\nsys.path=[p for p in sys.path if pathlib.Path(p or '.').resolve()!=pathlib.Path.cwd().resolve()]\nsys.path.insert(0, '/Users/botmateusz/workspaces/asystent-2')\nselectors = ['tests.test_check_runner.ReleaseRef.test_outside_a_checkout_the_ref_is_the_string_unknown', 'tests.test_release.GitIdentity.test_outside_a_checkout_the_sha_falls_back_rather_than_raising_or_borrowing', 'tests.test_release.GitIdentity.test_worktree_dirtiness_outside_a_checkout_is_false_rather_than_an_error', 'tests.test_modules_runner.OneWorkTable.test_after_a_run_no_module_process_survives']\nsuite=unittest.defaultTestLoader.loadTestsFromNames(selectors)\nresult=unittest.TextTestRunner(verbosity=2).run(suite)\nraise SystemExit(not result.wasSuccessful())"
]
```

Native stdout/stderr from the successful consumer reading:

```text
test_outside_a_checkout_the_ref_is_the_string_unknown (tests.test_check_runner.ReleaseRef.test_outside_a_checkout_the_ref_is_the_string_unknown) ... ok
test_outside_a_checkout_the_sha_falls_back_rather_than_raising_or_borrowing (tests.test_release.GitIdentity.test_outside_a_checkout_the_sha_falls_back_rather_than_raising_or_borrowing) ... ok
test_worktree_dirtiness_outside_a_checkout_is_false_rather_than_an_error (tests.test_release.GitIdentity.test_worktree_dirtiness_outside_a_checkout_is_false_rather_than_an_error) ... ok
test_after_a_run_no_module_process_survives (tests.test_modules_runner.OneWorkTable.test_after_a_run_no_module_process_survives) ... ok

----------------------------------------------------------------------
Ran 4 tests in 0.700s

OK
```

## Integrity and closeout

The native managed snapshot/source checks cover every request. I additionally performed an independent complete before/after byte census around the final hook/ref control: tracked and nonignored-untracked contents, modes and symlink targets, all common/worktree Git administration including objects, global config, index entries, refs and the source Git pointer. Every compared section remained equal. The counts below describe actual read bytes; timestamps/inodes were not used as a substitute for content.

```json
{
  "before": "2026-10-01T09:27:07.309401+00:00",
  "after": "2026-10-01T09:28:05.508262+00:00",
  "changed_sections": [],
  "roots": {
    "/Users/botmateusz/workspaces/claude/toolkit-protected-prerequisites-20260930": {
      "tracked": {
        "sha256": "6c0671c7b062f0b84735798e6146a98e9c625024339b7ce7b6978a6e7136f31c",
        "entries": 1970,
        "bytes": 47675730
      },
      "untracked": {
        "sha256": "44136fa355b3678a1146ad16f7e8649e94fb4fc21fe77e8310c060f61caaff8a",
        "entries": 0,
        "bytes": 0
      },
      "common_git": {
        "sha256": "0ba44e6b9db249c08bc521cd609e71c3a7f2d614be63e8dde4515473f64526c1",
        "entries": 3721,
        "bytes": 61119292
      },
      "worktree_git": {
        "sha256": "249f90beceb21ad126edc7a601182bbf3c82b52e1400ef663290c44824147097",
        "entries": 9,
        "bytes": 290718
      },
      "global_config": {
        "sha256": "8206ae3a30fd7e4e6738cb9c96aa6bc51015ee782c56c1d18f396d1577cd1cd5",
        "entries": 1,
        "bytes": 282
      },
      "head": "f384f85b9073b65647112ed22ce61c1d5a3ab839",
      "status": "",
      "index_sha256": "bcdfcef8e1928e4bcf63a6b59729992bf67e7be5bc3b73b055d94a211274b73d",
      "refs_sha256": "234fecebf6fdb90776e27e97d0cdf9295b60f76aced98d22b0a606ce89eb8ca2",
      "git_pointer": {
        "kind": "file",
        "mode": 420,
        "bytes": 114,
        "sha256": "92cee7ef494a74846ee5acaaf72fd4935e277f885bd8d7fbd3890dc1db27a9ed"
      },
      "common": "/Users/botmateusz/workspaces/claude/claude-skills/.git",
      "admin": "/Users/botmateusz/workspaces/claude/claude-skills/.git/worktrees/toolkit-protected-prerequisites-20260930"
    },
    "/Users/botmateusz/workspaces/asystent-2": {
      "tracked": {
        "sha256": "1fda34349b43d3553806dd9ae5848da61a08d7e9d5f8b790dad60edaf645feb6",
        "entries": 2002,
        "bytes": 21170715
      },
      "untracked": {
        "sha256": "44136fa355b3678a1146ad16f7e8649e94fb4fc21fe77e8310c060f61caaff8a",
        "entries": 0,
        "bytes": 0
      },
      "common_git": {
        "sha256": "bc2d61e41ce18c4b19710ef8be5bd848e96abfdfdf34c4e83a87a9bcf54fc89e",
        "entries": 4587,
        "bytes": 13304891
      },
      "worktree_git": {
        "sha256": "bc2d61e41ce18c4b19710ef8be5bd848e96abfdfdf34c4e83a87a9bcf54fc89e",
        "entries": 4587,
        "bytes": 13304891
      },
      "global_config": {
        "sha256": "8206ae3a30fd7e4e6738cb9c96aa6bc51015ee782c56c1d18f396d1577cd1cd5",
        "entries": 1,
        "bytes": 282
      },
      "head": "6841109ca9b6e72e5cc13decaaf6500f4a50917b",
      "status": "",
      "index_sha256": "081414afaa72b380d72431854f3e344b6a3053d32342dd431498d3988f32e1cf",
      "refs_sha256": "5b310e3d840fb648ac2e4bb79cc54dc158d7120733bd0320c1e50d0b40cc8938",
      "git_pointer": {
        "kind": "directory",
        "mode": 493
      },
      "common": "/Users/botmateusz/workspaces/asystent-2/.git",
      "admin": "/Users/botmateusz/workspaces/asystent-2/.git"
    }
  },
  "measurement": "measurement-13.json",
  "method": "SHA256 of sorted compact JSON path inventories containing file kind, mode, byte length and SHA256 of each regular file or symlink target; all common and worktree Git administration including object bytes; no mtime comparison."
}
```

Consumer post-reading comparison also reopened every existing file in `/Users/botmateusz/.local/share/plumbrule/delivery-evidence/toolkit-protected-prerequisites-20260930/recovery3/consumer-integrity-before.json` (baseline SHA256 `61c539e1d304477bbfe45756ef36cb8f62c345d68bbd13f9eb99ad3f2ec9cde6`): 2032 entries checked, missing-path assertions retained, changed=[]; HEAD, clean status, refs and exact worktree inventory match. This extends the retained pre-reading evidence across my consumer observations without fabricating a new admission-time snapshot.

Final canonical owner closeout:

```json
{
  "owner": "verifier:f043fb3c7ad49cc63c4482534a7dd0d5",
  "path": "/private/var/folders/w8/wcgmrhfn2pbcm7rn88qv8vh40000gn/T/codex-managed-probe-worktrees-v1/e2d9a06f25cd6ba28978a35828b3d8a0e469ed232380806da90cc257c13d4c8e/verifier-9e5e3c16a3977ee525edab5248d0adc5",
  "lease_absent": true,
  "registration_absent": true,
  "path_absent": true,
  "resource_path": "/private/var/folders/w8/wcgmrhfn2pbcm7rn88qv8vh40000gn/T/codex-managed-probe-worktrees-v1/e2d9a06f25cd6ba28978a35828b3d8a0e469ed232380806da90cc257c13d4c8e/verifier-9e5e3c16a3977ee525edab5248d0adc5-tmp",
  "resource_path_absent": true,
  "proof_error": null,
  "clean": true
}
```

Final native audit:

```json
{
  "schema_version": 1,
  "repository": "sha256:e2d9a06f25cd6ba28978a35828b3d8a0e469ed232380806da90cc257c13d4c8e",
  "source_common_dir": "/Users/botmateusz/workspaces/claude/claude-skills/.git",
  "managed_root": "/private/var/folders/w8/wcgmrhfn2pbcm7rn88qv8vh40000gn/T/codex-managed-probe-worktrees-v1/e2d9a06f25cd6ba28978a35828b3d8a0e469ed232380806da90cc257c13d4c8e",
  "timestamp": "2026-10-01T09:28:06.730886+00:00",
  "rows": [],
  "managed_registered_count": 0,
  "managed_path_count": 0,
  "logical_bytes": 0,
  "allocated_bytes": 0,
  "allocated_byte_method": "st_blocks*512 when the filesystem exposes st_blocks",
  "filesystem_caveat": "allocated bytes are diagnostic only: copy-on-write, compression, sparse files, and hardlinks can make them differ from physical reclaim",
  "unique_common_directory_count": 0,
  "common_directories": [],
  "private_object_stores": [],
  "duplicate_owners": [],
  "registry_path_divergence": [],
  "violations": []
}
```

## Holistic audit

### Consistency across cards — ✅

This is one conjunctive card for three OP roots. The temp resource, process exception, preflight schema/bridge and evidence output agree; no OP was treated as optional. The exact-parent scan is checked in all three Git views. The same-HEAD reader keeps mechanical execution and semantic verdict ownership distinct and rejects stale, altered, foreign-checkout or incomplete writer-union evidence.

### Regressions — ✅

The earlier reported four terminal-history failures at `11717bb9827423d53e13c5bfb7ba610fb1823e36` are historical, not erased. The final correction at c01e0fd is present under this source HEAD, and the fresh whole-repository run is 4496/4496. The complete quality block is green. Broader authorization/continuation readers, historical report chains, admission transport and corpus contracts are included in that run. The required consumer reading is 4/4; the older consumer 77/78 condition and unrelated open findings are not reassessed or closed.

### Missed aspects — ✅

All three source expected effects and all seven DoD obligations were traced to code and evidence. No lower-priority source finding was silently dropped. Consumer source/test/probe/lifecycle changes and its whole acceptance cycle remain outside this package. Installation/activation and outcome review are subsequent parent-owned delivery work; they were not falsely asserted complete here.

### Implementation cleanliness — ✅

No new debug bypass, orphaned speculative state store, ps substitute or consumer test weakening appears in the reviewed diff. Existing immutable failed reports and ledgers remain provenance. The finite recovery extension preserves the original guide limit and spent cost prefix, and requires the committed operator grant. Integration scope expansion is explicit in native writer evidence. Changed comments' measured blocks and keep decisions are bound below.

### Quality metrics — ✅

Fresh branch-coverage floors all pass; changed-file values are recorded in Dashboard, including managed_measurement's 81% value rather than silently replacing it with aggregate tools coverage. Raw falsifiability census A=237 yields S=16; sixteen distinct assertions are discriminated by byte-exact product mutations, with two additional refused baselines transparently retained. Coverage and the sample do not prove every assertion alive. The historical 4150/80 baseline was red with only a later 91-test scoped correction, so no fabricated green-before comparison is made. Per-test duration distribution is unavailable in the retained full log, which provides module times; I did not infer a per-test mean/median/p90 from module totals.

### Security & performance of new code — ✅

Capabilities are explicit and closed; source and shared Git remain read-only. Only verified system /bin/ps receives the narrow execution exception. Physical temp placement, lease-bound identity, capacity estimates, cleanup/recovery and audit remain one managed mechanism. The independent controls measure permissions and real subprocess results, including failure preservation and bounded termination. Source/hash/environment/writer checks in the fresh gate bridge are fail-closed; its external argv is evidence and is never executed by the reader. No mutable cache, delegated semantic verdict or persistent authority registry was added. Host-scoped evidence and macOS boundary limitations remain documented.

## Findings (sorted by severity)

None. No genuine new target IV was established. The two refused mutation samples and the first import-wrapper failure are recorded as measurement limitations/corrections, not product findings or successful probes.

## Carried target IVs

None; previous verification-chain head is none.

## Diff review evidence

```json
{"comment_decisions":[{"decision":"Keep: explains why the Xcode Git shim must preserve native Python identity rather than shadow it.","judgment":"legitimate-why","lines":9,"path":"references/scratch_workspace.py","start":4360},{"decision":"Keep: historical F-01 feedback is intentionally attached only to the first replan link.","judgment":"legitimate-why","lines":2,"path":"tests/test_inner_redispatch.py","start":919},{"decision":"Keep: records why real boundary behavior is asserted by the native workspace integration tests.","judgment":"legitimate-why","lines":1,"path":"tests/test_protected_codex_flow.py","start":63},{"decision":"Keep: explicitly distinguishes the synthetic writer fixture from authentic runtime authority.","judgment":"legitimate-why","lines":2,"path":"tests/test_protected_gate_evidence.py","start":106},{"decision":"Keep: explains startup time allowance under parallel suite load without weakening timeout behavior.","judgment":"legitimate-why","lines":2,"path":"tests/test_protected_measurement.py","start":581},{"decision":"Keep: distinguishes real command boundary assertions from mocked admission prerequisites.","judgment":"legitimate-why","lines":2,"path":"tests/test_protected_workspace.py","start":38},{"decision":"Keep: historical quoted guard command explains the AST fixture and provenance-sensitive parse.","judgment":"legitimate-why","lines":5,"path":"tests/test_round_close.py","start":989},{"decision":"Keep: explains scope-widening drift and why the changed source name participates in evidence.","judgment":"legitimate-why","lines":8,"path":"tests/test_round_evidence.py","start":1226},{"decision":"Keep: Git configuration commands preserve the fixture's submodule trust boundary.","judgment":"legitimate-why","lines":4,"path":"tests/test_scratch_workspace_contract.py","start":757},{"decision":"Keep: preserves legacy spent-cost interpretation across previous guide allocations.","judgment":"legitimate-why","lines":5,"path":"tools/inner_redispatch.py","start":763},{"decision":"Keep: explains the finally path after signal termination and ambiguous release failures.","judgment":"legitimate-why","lines":2,"path":"tools/managed_measurement.py","start":132},{"decision":"Keep: independently supplied executable identity is checked; untrusted record argv is never replayed.","judgment":"legitimate-why","lines":2,"path":"tools/protected_gate_evidence.py","start":440},{"decision":"Keep: exclusive creation deliberately refuses an existing path and symlink overwrite.","judgment":"legitimate-why","lines":2,"path":"tools/protected_workspace.py","start":202},{"decision":"Keep: historical renderer rule explains deriving committed terminal evidence without rewriting history.","judgment":"legitimate-why","lines":9,"path":"tools/round_close.py","start":3872},{"decision":"Keep: integration boundary widens attribution only with explicit ownership evidence.","judgment":"legitimate-why","lines":7,"path":"tools/round_evidence.py","start":1118}],"judgments":[{"decision":"pass","evidence":"The requirement is genuine outside-Git storage, not Git environment routing. Independent native preflight and the process-only negative control distinguish these meanings.","rule":"Think Before Coding","subject":"references/scratch_workspace.py external temporary placement"},{"decision":"pass","evidence":"Two explicit capabilities extend the existing lease, capacity estimate, release and audit mechanism. No second registry or unrestricted caller exception was introduced.","rule":"Simplicity First","subject":"tools/managed_measurement.py and references/scratch_workspace.py lease capabilities"},{"decision":"pass","evidence":"The parent filter precedes duplicate validation. Broader continuation and same-HEAD evidence changes are included in the reviewed range and trace to the recorded finite operator grant, with immutable historical evidence retained.","rule":"Surgical Changes","subject":"tools/inner_redispatch.py matching-parent ledger scan; tools/round_close.py continuation history"},{"decision":"pass","evidence":"Independent command, environment, writer union, checkout bytes and log bindings were read and falsified through managed singleton probes. The two refused workspace baselines remain explicit and are not counted as successful samples.","rule":"Goal-Driven Execution","subject":"tools/protected_gate_evidence.py independent native gate reader"}],"measurement":{"base":"dd6154688f467f729cce31c70084c06f57187487","changed_paths":[{"base":{"blob_oid":"5a9ad3cbadd70b3a2f50e5a7cfc921c900b41654","bytes":67665,"sha256":"14d8cbf492a4391aa2bfd1c4f009ee2286b525331875265b81a6a7e0f6b379bd"},"head":{"blob_oid":"414dc119299ec1cb568b59f872a8dbdeb833b0d7","bytes":68939,"sha256":"d6607bf74c939ea43452f7766c970599e18166f3a058ad682ffd3a263badfc49"},"old_path":"CLAUDE.md","path":"CLAUDE.md","status":"M"},{"base":null,"head":{"blob_oid":"827c793ff66d56e7090c08f9ddc7d142f371a6b6","bytes":12126,"sha256":"37f69cd51ff8d3f84d9af6f42d8582b9371bdad2f43f9ccac0fad16dc88b54c6"},"old_path":null,"path":"docs/audits/operator-findings-20260930-2244-protected-prerequisites.md","status":"A"},{"base":null,"head":{"blob_oid":"3f9713f7570e9a70f531475393035355a07b70f4","bytes":5189,"sha256":"817d6971d082e0638068004c0929cbc7550b76c978e032176c8cf131db5ac7e9"},"old_path":null,"path":"docs/cycle-state/evidence/round-0/review-cycle-protected-prerequisites-20260930-2244-ledger-20260930-2304-open-refs-0.json","status":"A"},{"base":null,"head":{"blob_oid":"0c9ff112afe33dea97d22d692ff3f82b8667d32a","bytes":763,"sha256":"4512d6e1c8c40674e17d74250e787870cf9d9c7502b497134ba57650bee340ba"},"old_path":null,"path":"docs/cycle-state/evidence/round-1/protected-prerequisites-admitted-state-refusal.json","status":"A"},{"base":null,"head":{"blob_oid":"9628168fe963970d4c44fded8204aade7e0bfabb","bytes":8976,"sha256":"8004cafb0611598550a2b43745c393e0556bf641c87f163348bf217b5b7d8be8"},"old_path":null,"path":"docs/cycle-state/evidence/round-1/protected-prerequisites-after-default.json","status":"A"},{"base":null,"head":{"blob_oid":"7913924d120c0f7dd38e268044aded23558efc74","bytes":8245,"sha256":"8c612c41e792d7d6c80cd38ead11bb6ef87b90a2b9c77b9b8cae4e2bc40464df"},"old_path":null,"path":"docs/cycle-state/evidence/round-1/protected-prerequisites-after-document-preflight.json","status":"A"},{"base":null,"head":{"blob_oid":"9c92dce60ae7da2079a6184f76b06e74c4b9de0b","bytes":7947,"sha256":"3e6d6c2e144d82c300ab7b1044ad0d0b895e45cf9db12033b465a90b52275681"},"old_path":null,"path":"docs/cycle-state/evidence/round-1/protected-prerequisites-after-four-tests.json","status":"A"},{"base":null,"head":{"blob_oid":"e50af03fe7f0e1ace131748bc34a5a172f97a690","bytes":6945,"sha256":"a1d26fd9333a3fb4dab0edf99d1d74b604525d15d37b77a8fd49e99023f9888f"},"old_path":null,"path":"docs/cycle-state/evidence/round-1/protected-prerequisites-after-native-failure.json","status":"A"},{"base":null,"head":{"blob_oid":"9680bd6e35dba95d9c4aacc2d5b0572ea7c99eb0","bytes":11224,"sha256":"bf14632c4269f5aecc879d16849a221ddeffedab4518d6147d3da9815f1c4062"},"old_path":null,"path":"docs/cycle-state/evidence/round-1/protected-prerequisites-after-ps-only.json","status":"A"},{"base":null,"head":{"blob_oid":"29e15ce7d625106e08d40eef7e136a338bfca021","bytes":10367,"sha256":"43743d4ed10ababcdcfbdded729b565af9f3373641daa76e55b211a44455f94c"},"old_path":null,"path":"docs/cycle-state/evidence/round-1/protected-prerequisites-after-temp-only.json","status":"A"},{"base":null,"head":{"blob_oid":"d74bf1d6f70f553ce331d20aa8370966e8104c12","bytes":7249,"sha256":"0ff649c11d90e6c09eb8ebb606157b465f386ad24e1d4f90cb12fcc1890a6df7"},"old_path":null,"path":"docs/cycle-state/evidence/round-1/protected-prerequisites-after-timeout.json","status":"A"},{"base":null,"head":{"blob_oid":"cabf5879d920be9f38cc791220b1f3bfc5d4382a","bytes":9111,"sha256":"adfc2be143569259964eb1b2f32698347bd98e2e3326113d5b6cb8014c68a500"},"old_path":null,"path":"docs/cycle-state/evidence/round-1/protected-prerequisites-after-write-denials.json","status":"A"},{"base":null,"head":{"blob_oid":"04cd8412759941e96b2584ab5f3ad6cb7be9c307","bytes":10453,"sha256":"20b4c883848155dec4f9d9ffae44b6117321edc6a58bcf6ea453eb75aabf5011"},"old_path":null,"path":"docs/cycle-state/evidence/round-1/protected-prerequisites-before-four-tests.json","status":"A"},{"base":null,"head":{"blob_oid":"cbe74eeb4a61c9cedbffff3f63865e8e9a66b7df","bytes":6266,"sha256":"d1f2058bac8313c2e0ae90e070004a430d5617adeaae144352f4ac3f7e7e941c"},"old_path":null,"path":"docs/cycle-state/evidence/round-1/protected-prerequisites-before-prerequisite.json","status":"A"},{"base":null,"head":{"blob_oid":"e073b8d55d96a95160632da84c89939eaab42604","bytes":1167,"sha256":"9f69791da1036e5987bdb638a110cb86dc123d87b2e2c4a36741def81999cf46"},"old_path":null,"path":"docs/cycle-state/evidence/round-1/protected-prerequisites-before-verifier-refusal.json","status":"A"},{"base":null,"head":{"blob_oid":"7c2397b686e92a03f8cf999f943fbe2c558b9af3","bytes":7947,"sha256":"45151916d975cce522c46baff7023ea5ecdb3bb9a085a022960b4c269f93303c"},"old_path":null,"path":"docs/cycle-state/evidence/round-1/protected-prerequisites-final-four-tests.json","status":"A"},{"base":null,"head":{"blob_oid":"2327209f806401f8120b4fb8e52b662923bf8980","bytes":8246,"sha256":"dffd5e544b4b1cba7dbe4b14517d0398d2634947261a4114291fdfc7244ad3d6"},"old_path":null,"path":"docs/cycle-state/evidence/round-1/protected-prerequisites-final-preflight.json","status":"A"},{"base":null,"head":{"blob_oid":"ff7a0c64b0e38476f40894ee5dee0a103d2e641e","bytes":23874,"sha256":"59789854a20400bbe92dd91f46616d3ddcd7552d23a9ae468d29c34686bb7df7"},"old_path":null,"path":"docs/cycle-state/evidence/round-1/protected-prerequisites-final-source-integrity.json","status":"A"},{"base":null,"head":{"blob_oid":"924bf6dc5f1b4e6339824f4937f3e5082beb923b","bytes":3304,"sha256":"5a7fa098e3fdddfd7d93cb2775675e0944f2fbf27a6255abf9762177bf15c4fe"},"old_path":null,"path":"docs/cycle-state/evidence/round-1/protected-prerequisites-integration-full-gate.json","status":"A"},{"base":null,"head":{"blob_oid":"ebc898196cf4bbfd1c799c4fd3adb7dc85ff84f4","bytes":3107,"sha256":"8124ba4d12da2b8d4cc72119fbd126ce24b944aa9202f1ba87890b5eda8b3c16"},"old_path":null,"path":"docs/cycle-state/evidence/round-1/protected-prerequisites-integration-quality.json","status":"A"},{"base":null,"head":{"blob_oid":"8dfad2a7557d892ea51951a081b20e27f1209866","bytes":990,"sha256":"8d5e7420b2d4c5dfd85fb2c8664c18d0da7cdd60fd1334b5a06d174dfcd58f53"},"old_path":null,"path":"docs/cycle-state/evidence/round-1/protected-prerequisites-protected-launch-refusal.json","status":"A"},{"base":null,"head":{"blob_oid":"e104bc66a1ff86502a64ab9d705f6af0dad69fd8","bytes":5189,"sha256":"7eaae23777978d32c3931416f931e4f88ab13cde757e5e74ab869631bde370b1"},"old_path":null,"path":"docs/cycle-state/evidence/round-1/review-cycle-protected-prerequisites-20260930-2244-ledger-20260930-2304-open-refs-1.json","status":"A"},{"base":null,"head":{"blob_oid":"d90fd009ee5ce7aeaa25a8b0ee52bf5883f40b81","bytes":6934,"sha256":"bdc2c14835af32ef0ec61c390311892bb49263de4b27fc5e4f81ba474fb38483"},"old_path":null,"path":"docs/cycle-state/review-cycle-protected-prerequisites-20260930-2244-ledger-20260930-2304.md","status":"A"},{"base":null,"head":{"blob_oid":"1a189e9b6485a54a173d305d0e71a20eff2590f9","bytes":450,"sha256":"96301cb49c3ad2f180a2a1b0d717692d1eaa5d85449e2fbc37b779e222bb19a0"},"old_path":null,"path":"docs/cycle-state/review-cycle-protected-prerequisites-20260930-2244-stages-20260930-2304.md","status":"A"},{"base":null,"head":{"blob_oid":"12bda64298b1540f8fdf6abd64cb300715d4ea4b","bytes":22922,"sha256":"16b2f8c7c4936aa075908e128fa4ae55a9e440131f6c953082c5bf6e9c166405"},"old_path":null,"path":"docs/handover/2026-10-01-protected-prerequisites-blocked-handover.md","status":"A"},{"base":null,"head":{"blob_oid":"ef937d296089217f4cfb08b2d85300e550722764","bytes":2231,"sha256":"719e7646d8d147257a036c74cdfdd5fc700b3a87824a2eb303bdb0e8cd654c2b"},"old_path":null,"path":"docs/impl-guides/operator-findings-20260930-2244-protected-prerequisites-impl-guide-20260930-2244-goal.md","status":"A"},{"base":null,"head":{"blob_oid":"62a6fd9342aeb6a4843634a2dab22fcb4582325b","bytes":13477,"sha256":"61b6f86e3e764c43f5f00691bd556b30dbee6d042ec858599bd773a15900bd81"},"old_path":null,"path":"docs/impl-guides/operator-findings-20260930-2244-protected-prerequisites-impl-guide-20260930-2244.md","status":"A"},{"base":null,"head":{"blob_oid":"3a88a6a350b1592cd335658a9964034a173cb9b0","bytes":52203,"sha256":"1c4d6332530b5d40d8a1ead791b5c7753a89140abcb2a176c520e7b3187628ae"},"old_path":null,"path":"docs/impl-guides/protected-prerequisites-impl-report-20261001-0142.md","status":"A"},{"base":null,"head":{"blob_oid":"9828eb8aa9202f6d7930e69e80950da0058d2776","bytes":57951,"sha256":"625b5ee1ee686185216938896772508fd3fd62db5fa8eaea4ac3802f9eaef2f9"},"old_path":null,"path":"docs/impl-guides/protected-prerequisites-impl-report-20261001-1033.md","status":"A"},{"base":null,"head":{"blob_oid":"497738442e7f2a175849ad697ad54198760ea9a6","bytes":4842,"sha256":"50d379a0034fea671b6d7addc426f4c27d618c4b9ab514aa20c23618e89632d2"},"old_path":null,"path":"docs/impl-guides/review-cycle-protected-prerequisites-20260930-2244.md","status":"A"},{"base":{"blob_oid":"b9a8fb600930fd9269504bce0d4ac315c24615bb","bytes":12028,"sha256":"f1e2ad433e7722d59a3706dbcd4bd9f0f74940bc1e316fb6a7ab027d13c6e107"},"head":{"blob_oid":"44a5037dcce3420c1aae04a1fcba927cbf53cadc","bytes":14575,"sha256":"38195ee0624e117fccde4e1bdc0d6d34a3309b5b9e482321d0e74deb70cf3485"},"old_path":"references/execution-cost-controls.md","path":"references/execution-cost-controls.md","status":"M"},{"base":{"blob_oid":"df25e234fcc64c3ca187c2755b334c76bc12a8ff","bytes":14405,"sha256":"226aacf45ba29dbc630cc062fd7670c87b4d3ccbc2991d1a5dc2f8f62336e5e3"},"head":{"blob_oid":"16eca997551c7487be5a25b3320f919c36820c70","bytes":23366,"sha256":"ed3ff4e09b9421e122d8e60382220b34b134bc2f7a034de5f78e7b9102c8a470"},"old_path":"references/full-measurements.md","path":"references/full-measurements.md","status":"M"},{"base":{"blob_oid":"e62866a0bf79e85fc5e3902f7d248448f625e48a","bytes":8181,"sha256":"2c5e1311fd919fb8022b0db0d93e2194f8875f0c9f92c5db97c1cf499c6d3277"},"head":{"blob_oid":"c6e389ff4c7cf476b62ed9eee75fc6a73df100c9","bytes":9139,"sha256":"77034df296e2fd09522c61c0e1f7c09ef96c914e1b76bcae541bff1122e52f99"},"old_path":"references/managed-probe-worktrees.md","path":"references/managed-probe-worktrees.md","status":"M"},{"base":{"blob_oid":"5a580ed9d37ff5c4effe01e36690650fe4d3fac2","bytes":5052,"sha256":"3e436d70ceaaab0c82ad4e22571cf78dfa8996dcae2ed6fd55ec09855db4fd54"},"head":{"blob_oid":"5592039b596c877caf1ac43b4e9d61ba15e2deb2","bytes":5325,"sha256":"229616d60c46a2989b1123b191868c29729fcfdb09347d1444afe8c5e4dfe7ff"},"old_path":"references/protected-delivery-evidence.md","path":"references/protected-delivery-evidence.md","status":"M"},{"base":{"blob_oid":"19b4cadec6770296222664aa8131c0bd5b0d2eb2","bytes":14718,"sha256":"544986af508f858ff6005d3b58a801dd79eedf507411bcd9f4aab5a6c58e3f83"},"head":{"blob_oid":"a025777bc311be576f3a58ff50e06cf04731d649","bytes":15757,"sha256":"4ccd71e243dfcfbd248bc18b1a89422bef1cbe54bbae70366f470b8cdf9701f4"},"old_path":"references/report-draft-preflight.md","path":"references/report-draft-preflight.md","status":"M"},{"base":{"blob_oid":"6e46b403c7e62989c60dca1643b7df96111b2603","bytes":84487,"sha256":"914a55475a0541d95078b29ead286147a47816fef8431389943aed6f9cf69f21"},"head":{"blob_oid":"d190356cd7857afce9b76c45fc8df68e40b24901","bytes":84487,"sha256":"1621dffdde2582d6409d679c8bcc3a9e6e931a58c965ec0503840ac134063451"},"old_path":"references/runtime-execution.md","path":"references/runtime-execution.md","status":"M"},{"base":{"blob_oid":"e8dc3c6ae1fd58beca57cab8ac43cdd2ac8e0458","bytes":249057,"sha256":"c60797a88eb14ffc44ebd2b1808922f3026dfd006ecaec6c1f19720dc186b777"},"head":{"blob_oid":"29ab2b617b1e2b4191619201ac3cb0e9e2f63f87","bytes":268850,"sha256":"39d204643a075eec407581e63bbaaaba5d4ce6a1dae8f15291032c644e941116"},"old_path":"references/scratch_workspace.py","path":"references/scratch_workspace.py","status":"M"},{"base":{"blob_oid":"10ac29d096b4f48c83c6501f4395e9ff42e4e4b4","bytes":47995,"sha256":"564eacfda51785f114f244f4edace78281aae3ec8a70b443e04accd9b8c0b477"},"head":{"blob_oid":"5d11cccbc65978dc532883a13baa4de8448c89f1","bytes":47991,"sha256":"eee2d007052804f8c06db27e2aae61fb96ae2c626b0388e9cd427e5f6cfa4a7c"},"old_path":"review-cycle/SKILL.md","path":"review-cycle/SKILL.md","status":"M"},{"base":{"blob_oid":"4ac2b26163b9058c771c8643132114b2e947d73c","bytes":112817,"sha256":"5373a61c345e486b7e064d7cd61154c3d7d11cb0b0efe3973c8353ab082ecaf0"},"head":{"blob_oid":"71b7c5182282bc7026fcff5f53cc061f4e1604a2","bytes":112817,"sha256":"585f8103adfa3e04ec070f811578d3ce388aa741e42af6f14c0f7c8ab58883da"},"old_path":"tests/fixtures/skill-behaviour/context-budget.json","path":"tests/fixtures/skill-behaviour/context-budget.json","status":"M"},{"base":{"blob_oid":"491e22a9ba79d8044c28ca4fddec698e4bf5c2a3","bytes":54928,"sha256":"182d5dfe94734bc5908118d9fa018914b696954c380148c03c71c9efd69e9792"},"head":{"blob_oid":"762de5bb1240e22aacec110b850d5f06051172b7","bytes":65049,"sha256":"fe8d2d6495739d6fc6502321472af9798eeb8632abb330573499846ec0a01b1f"},"old_path":"tests/test_inner_redispatch.py","path":"tests/test_inner_redispatch.py","status":"M"},{"base":{"blob_oid":"35da1cb85dba971945311cff9d823933a4b1e71b","bytes":12303,"sha256":"ca79337836f52c1b14436959162b605aa60e6c0b45eb39a00d03e19e84d4eba1"},"head":{"blob_oid":"a3b1af44a827b16aa2dce29910d40e73c023ee7b","bytes":13270,"sha256":"660d12d564911ed0295283a11372c6190fc6768e8bae2a293f56d48d48334aba"},"old_path":"tests/test_protected_codex_flow.py","path":"tests/test_protected_codex_flow.py","status":"M"},{"base":null,"head":{"blob_oid":"cc9ab4832e1ce6f000fecdce40efd591bb3c3085","bytes":14327,"sha256":"d41389ecccfc7cd85273fda06eecaa7375281f387c9aab38d92f5cc8b27efd43"},"old_path":null,"path":"tests/test_protected_gate_evidence.py","status":"A"},{"base":{"blob_oid":"ebcb6872afa0119b6d7803e7ffa1ae0bed072616","bytes":22780,"sha256":"85c11af11025a8bdbfeb0f61ba457101ee9cd92391412d9a3f3bd976ad48438c"},"head":{"blob_oid":"bf095765a0f8a781736932522dd0db8fb90e4fdb","bytes":36710,"sha256":"6d35f07e54a3871de113db897128ba9527867d2511b4a3b05169231aa8f32df8"},"old_path":"tests/test_protected_measurement.py","path":"tests/test_protected_measurement.py","status":"M"},{"base":{"blob_oid":"0b6c22f891b6c6bae9c4b121b81c87caeadfbae0","bytes":14919,"sha256":"eaec7dbc197c66cf92464190dabdae2a554a2dbbe279e7f7f13dced701f83058"},"head":{"blob_oid":"f05df0099d1049d7c7b660c18a56d0ea041ff57e","bytes":17098,"sha256":"fe7c696987b97b9f885756148d20e09858244748c0f118aa4383f54e515e269f"},"old_path":"tests/test_protected_workspace.py","path":"tests/test_protected_workspace.py","status":"M"},{"base":{"blob_oid":"ee81efd64b2d8a29c20d82d8e1fdef518afadbc9","bytes":332313,"sha256":"5cc6be6d89c356ccedbbfbc2d7f3588a803db0b09c5e123a871c7d7fcc1c62e5"},"head":{"blob_oid":"c6b43251edfc94f185f636e9c6e3ebdd0f4cd4dc","bytes":344514,"sha256":"214a572248e9c94a88c21fb47dda44078e77bb75e344960dc71650328634aa5a"},"old_path":"tests/test_round_close.py","path":"tests/test_round_close.py","status":"M"},{"base":{"blob_oid":"4f0b4df6c26fccb1c78c205d0cbe261c17a28277","bytes":175684,"sha256":"1a0d33d469ade323ce84cda0287ee37843d05d618f8ee96e57308f9888a9e989"},"head":{"blob_oid":"37d9d1a921270ed696d31b66b3107211840e65bd","bytes":180275,"sha256":"6c04cb1ca0aac022b2a67fdd3b147b514fe01aade6a8807d03dcfd3c74e00cb5"},"old_path":"tests/test_round_evidence.py","path":"tests/test_round_evidence.py","status":"M"},{"base":{"blob_oid":"a0b5e407fb4453a705d04181f2449ade77ad2ad2","bytes":246959,"sha256":"0dfe4f27adbb8b2c4f9c6693a833daffee24ba849b4e73e35f82dfafbb194f02"},"head":{"blob_oid":"63cf2daa88f38d76c37f12a596d7ad269b4dab8c","bytes":266886,"sha256":"7ef9c00deaba3ffa07c53325bbba0ecde0b062402d0804bb6692528469dcba87"},"old_path":"tests/test_scratch_workspace_contract.py","path":"tests/test_scratch_workspace_contract.py","status":"M"},{"base":{"blob_oid":"640c34c87d10c50f91c02a224f81c95a908d1be1","bytes":45096,"sha256":"ad09d8c326a3637c203d9b0ee33aee81d855f0888a3996737221d3d80c73f3b8"},"head":{"blob_oid":"85628b3595e4f0d8f73b443dae184db8250717d6","bytes":59172,"sha256":"3380ab1d534bad45bc065e73cc7f4fd1f83f18c7ce12b92f8542301003ad6c6d"},"old_path":"tools/inner_redispatch.py","path":"tools/inner_redispatch.py","status":"M"},{"base":{"blob_oid":"3fd6bafcfa222d86d45e9f3e9defb627925111f4","bytes":6617,"sha256":"bf3faf10aeaaea8614646cbc81cd60976cb3fc1a3624628efacbc26cefdaf29b"},"head":{"blob_oid":"b49ac76450b927f130f124fef1bbe578c3274c75","bytes":7612,"sha256":"7bfb8fb944cac9804878bcbc06f980333aa3ea31c2569a501825afc6ddd28365"},"old_path":"tools/managed_measurement.py","path":"tools/managed_measurement.py","status":"M"},{"base":null,"head":{"blob_oid":"8ff828f0bade5b8d58f7125d212bb196789e568c","bytes":19654,"sha256":"04ed00becb6881f8b53311c84eb47bf11904654fdf425e74ba4f7ccd8bbc2fbf"},"old_path":null,"path":"tools/protected_gate_evidence.py","status":"A"},{"base":{"blob_oid":"344a4322776c9f7adb55a01b9f39f1e7fbc94667","bytes":23037,"sha256":"0e19908c77e2b665099b8021f2fdd5a730e63ace82b9783987af5e60c991eefa"},"head":{"blob_oid":"e6b3814112cdb7c3756fbd8cf442c3eff4748b10","bytes":24369,"sha256":"bea4f5c42f265b3727f8525dbbbfaafdf8fcf3f010af33e631f170d227db44b6"},"old_path":"tools/protected_workspace.py","path":"tools/protected_workspace.py","status":"M"},{"base":{"blob_oid":"7c67e8d28141006daf983d6afcfc55f989c4dd26","bytes":219460,"sha256":"114bb567cb0391b93b9f0d0c8150562c42e3dcd719c407d05ee7661643631420"},"head":{"blob_oid":"146332755cb4e44a2f2ab60560e8ba3eb5370285","bytes":227801,"sha256":"7acaed0722c0cd34b2cb96150a5955cb885766a7d2857508ff6715f8da679ab5"},"old_path":"tools/round_close.py","path":"tools/round_close.py","status":"M"},{"base":{"blob_oid":"6141aa64e89159d50a5c05a9281f8787b96f9df7","bytes":169965,"sha256":"6ea833db3e75c0575740b18252da8491007687d0438cbe5c037a7a18424e1662"},"head":{"blob_oid":"fc0e859a5d9312f0bb38a01ea059207d0f89eeba","bytes":173522,"sha256":"1755e39189bdecf5507948fc3a64cc693f22f991a06cd14750343ccb4849ee4b"},"old_path":"tools/round_evidence.py","path":"tools/round_evidence.py","status":"M"}],"changed_source":[{"head":{"blob_oid":"29ab2b617b1e2b4191619201ac3cb0e9e2f63f87","bytes":268850,"sha256":"39d204643a075eec407581e63bbaaaba5d4ce6a1dae8f15291032c644e941116"},"metrics":{"code_lines":6074,"comment_lines":134,"comment_to_code":"134/6074","longest_comment_block":{"end":4368,"lines":9,"start":4360},"parser":"python-tokenize"},"path":"references/scratch_workspace.py","status":"M"},{"head":{"blob_oid":"762de5bb1240e22aacec110b850d5f06051172b7","bytes":65049,"sha256":"fe8d2d6495739d6fc6502321472af9798eeb8632abb330573499846ec0a01b1f"},"metrics":{"code_lines":1487,"comment_lines":11,"comment_to_code":"11/1487","longest_comment_block":{"end":920,"lines":2,"start":919},"parser":"python-tokenize"},"path":"tests/test_inner_redispatch.py","status":"M"},{"head":{"blob_oid":"a3b1af44a827b16aa2dce29910d40e73c023ee7b","bytes":13270,"sha256":"660d12d564911ed0295283a11372c6190fc6768e8bae2a293f56d48d48334aba"},"metrics":{"code_lines":307,"comment_lines":1,"comment_to_code":"1/307","longest_comment_block":{"end":63,"lines":1,"start":63},"parser":"python-tokenize"},"path":"tests/test_protected_codex_flow.py","status":"M"},{"head":{"blob_oid":"cc9ab4832e1ce6f000fecdce40efd591bb3c3085","bytes":14327,"sha256":"d41389ecccfc7cd85273fda06eecaa7375281f387c9aab38d92f5cc8b27efd43"},"metrics":{"code_lines":326,"comment_lines":2,"comment_to_code":"2/326","longest_comment_block":{"end":107,"lines":2,"start":106},"parser":"python-tokenize"},"path":"tests/test_protected_gate_evidence.py","status":"A"},{"head":{"blob_oid":"bf095765a0f8a781736932522dd0db8fb90e4fdb","bytes":36710,"sha256":"6d35f07e54a3871de113db897128ba9527867d2511b4a3b05169231aa8f32df8"},"metrics":{"code_lines":739,"comment_lines":2,"comment_to_code":"2/739","longest_comment_block":{"end":582,"lines":2,"start":581},"parser":"python-tokenize"},"path":"tests/test_protected_measurement.py","status":"M"},{"head":{"blob_oid":"f05df0099d1049d7c7b660c18a56d0ea041ff57e","bytes":17098,"sha256":"fe7c696987b97b9f885756148d20e09858244748c0f118aa4383f54e515e269f"},"metrics":{"code_lines":364,"comment_lines":2,"comment_to_code":"2/364","longest_comment_block":{"end":39,"lines":2,"start":38},"parser":"python-tokenize"},"path":"tests/test_protected_workspace.py","status":"M"},{"head":{"blob_oid":"c6b43251edfc94f185f636e9c6e3ebdd0f4cd4dc","bytes":344514,"sha256":"214a572248e9c94a88c21fb47dda44078e77bb75e344960dc71650328634aa5a"},"metrics":{"code_lines":7856,"comment_lines":165,"comment_to_code":"165/7856","longest_comment_block":{"end":993,"lines":5,"start":989},"parser":"python-tokenize"},"path":"tests/test_round_close.py","status":"M"},{"head":{"blob_oid":"37d9d1a921270ed696d31b66b3107211840e65bd","bytes":180275,"sha256":"6c04cb1ca0aac022b2a67fdd3b147b514fe01aade6a8807d03dcfd3c74e00cb5"},"metrics":{"code_lines":3788,"comment_lines":163,"comment_to_code":"163/3788","longest_comment_block":{"end":1233,"lines":8,"start":1226},"parser":"python-tokenize"},"path":"tests/test_round_evidence.py","status":"M"},{"head":{"blob_oid":"63cf2daa88f38d76c37f12a596d7ad269b4dab8c","bytes":266886,"sha256":"7ef9c00deaba3ffa07c53325bbba0ecde0b062402d0804bb6692528469dcba87"},"metrics":{"code_lines":5840,"comment_lines":110,"comment_to_code":"110/5840","longest_comment_block":{"end":760,"lines":4,"start":757},"parser":"python-tokenize"},"path":"tests/test_scratch_workspace_contract.py","status":"M"},{"head":{"blob_oid":"85628b3595e4f0d8f73b443dae184db8250717d6","bytes":59172,"sha256":"3380ab1d534bad45bc065e73cc7f4fd1f83f18c7ce12b92f8542301003ad6c6d"},"metrics":{"code_lines":1379,"comment_lines":25,"comment_to_code":"25/1379","longest_comment_block":{"end":767,"lines":5,"start":763},"parser":"python-tokenize"},"path":"tools/inner_redispatch.py","status":"M"},{"head":{"blob_oid":"b49ac76450b927f130f124fef1bbe578c3274c75","bytes":7612,"sha256":"7bfb8fb944cac9804878bcbc06f980333aa3ea31c2569a501825afc6ddd28365"},"metrics":{"code_lines":189,"comment_lines":3,"comment_to_code":"3/189","longest_comment_block":{"end":133,"lines":2,"start":132},"parser":"python-tokenize"},"path":"tools/managed_measurement.py","status":"M"},{"head":{"blob_oid":"8ff828f0bade5b8d58f7125d212bb196789e568c","bytes":19654,"sha256":"04ed00becb6881f8b53311c84eb47bf11904654fdf425e74ba4f7ccd8bbc2fbf"},"metrics":{"code_lines":493,"comment_lines":8,"comment_to_code":"8/493","longest_comment_block":{"end":441,"lines":2,"start":440},"parser":"python-tokenize"},"path":"tools/protected_gate_evidence.py","status":"A"},{"head":{"blob_oid":"e6b3814112cdb7c3756fbd8cf442c3eff4748b10","bytes":24369,"sha256":"bea4f5c42f265b3727f8525dbbbfaafdf8fcf3f010af33e631f170d227db44b6"},"metrics":{"code_lines":529,"comment_lines":9,"comment_to_code":"9/529","longest_comment_block":{"end":203,"lines":2,"start":202},"parser":"python-tokenize"},"path":"tools/protected_workspace.py","status":"M"},{"head":{"blob_oid":"146332755cb4e44a2f2ab60560e8ba3eb5370285","bytes":227801,"sha256":"7acaed0722c0cd34b2cb96150a5955cb885766a7d2857508ff6715f8da679ab5"},"metrics":{"code_lines":5155,"comment_lines":117,"comment_to_code":"117/5155","longest_comment_block":{"end":3880,"lines":9,"start":3872},"parser":"python-tokenize"},"path":"tools/round_close.py","status":"M"},{"head":{"blob_oid":"fc0e859a5d9312f0bb38a01ea059207d0f89eeba","bytes":173522,"sha256":"1755e39189bdecf5507948fc3a64cc693f22f991a06cd14750343ccb4849ee4b"},"metrics":{"code_lines":3917,"comment_lines":113,"comment_to_code":"113/3917","longest_comment_block":{"end":1124,"lines":7,"start":1118},"parser":"python-tokenize"},"path":"tools/round_evidence.py","status":"M"}],"head":"f384f85b9073b65647112ed22ce61c1d5a3ab839","repository_distribution":{"longest_comment_block":{"count":138,"max":142,"median":"4/1","p90":20},"ratio":{"count":138,"max":"170/161","median":"255524/11387395","p90":"227/2405"}},"schema":"review-diff-measurement-v1"},"schema":"review-evidence-v1"}
```

## Recommendation

✅ **Implementation complete** — IMPL-1 is independently verified, seven DoD points met, no target IV open, and all three global checks PASS. The requested source effects were independently observed: actual outside-Git temporary storage, genuine own-PID ps output, unchanged protected write denials, and four unchanged consumer tests passing.

At the measured source HEAD, OP-01/OP-02/OP-03 are still formally open until this independent report is published through the ordinary lifecycle gate. A draft does not close findings. The parent must preserve native evidence and publish the unchanged independent verdict, then continue the existing outcome/delivery route. No consumer acceptance closure, activation, release or push is implied.

## Publication boundary and memory routing

This report is an exclusive draft outside the protected checkout. Its author performs read-only draft preflight. The parent owns source publication, exact-path staging, the staged role/lossless gate and commit; those actions are unavailable in this read-only protected task and have not occurred. No additional implementation attempt is authorized here.

The next session needs the verdict, exact HEAD, evidence hashes and the unchanged activation/consumer boundary, all retained in this artifact. No new personal preference or durable owner fact was inferred. Local memory was read and related sessions searched; openclaw_memory was unavailable separately from local-vault availability. A V3 memory write is impossible for this verifier because its filesystem is read-only. The launch explicitly assigns the single final V3 receipt to the parent; the parent should route delivered verification status and pending publication/outcome to the project/current state and record this exact report/evidence provenance once.

## Handoff

- Source: `docs/impl-guides/operator-findings-20260930-2244-protected-prerequisites-impl-guide-20260930-2244.md`, `docs/impl-guides/protected-prerequisites-impl-report-20261001-1033.md`, `none`
- Scope: `docs/impl-guides/operator-findings-20260930-2244-protected-prerequisites-impl-guide-20260930-2244.md#IMPL-1`
- State: `verified`
- Evidence: `f384f85b9073b65647112ed22ce61c1d5a3ab839`; `python3 tools/concurrent_test_run.py` exit 0, tests 4496/4496; published quality block exit 0, stages 12/12; protected four-selector reading exit 0, tests 4/4; native evidence hashes above.
- Next: `none`
