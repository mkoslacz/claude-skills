# Implementation Verification Report

**Delivery round:** 1 of 5
**Source:** `docs/impl-guides/operator-findings-20261126-2225-canonical-layout-impl-guide-20261127-0010.md`, `docs/impl-guides/operator-findings-20261126-2225-canonical-layout-impl-guide-20261127-0010-impl-report-20261127-0155.md`, `none`

## Verification moment
- **Date:** 2026-11-27 02:20:00
- **Branch:** detached HEAD in the dedicated clean verifier checkout `/Users/botmateusz/workspaces/claude/claude-skills/.plumbrule/tmp.noindex/evidence/c30-next-20261116/verify-target-cl` (the toolkit branch `claude/delivery-overhead-cuts-20261013` at the same commit)
- **Commit:** `8af23af142cc028a97d0879b7f1128d75b0da759` — docs: report the 16.12.29 canonical source layout implementation attempt 1 (IMPL-1..IMPL-4)
- **Impl guide:** docs/impl-guides/operator-findings-20261126-2225-canonical-layout-impl-guide-20261127-0010.md
- **Implementation report:** docs/impl-guides/operator-findings-20261126-2225-canonical-layout-impl-guide-20261127-0010-impl-report-20261127-0155.md
- **Goal doc:** docs/impl-guides/operator-findings-20261126-2225-canonical-layout-impl-guide-20261127-0010-goal.md
- **First guide:** docs/impl-guides/operator-findings-20261126-2225-canonical-layout-impl-guide-20261127-0010.md
- **Parent cycle:** docs/impl-guides/review-cycle-direct-change-20261127-0010.md
- **Severity floor:** low
- **Start profile:** default
- **Previous verification-chain head:** none
- **Attempted cards:** `docs/impl-guides/operator-findings-20261126-2225-canonical-layout-impl-guide-20261127-0010.md#IMPL-1`, `docs/impl-guides/operator-findings-20261126-2225-canonical-layout-impl-guide-20261127-0010.md#IMPL-2`, `docs/impl-guides/operator-findings-20261126-2225-canonical-layout-impl-guide-20261127-0010.md#IMPL-3`, `docs/impl-guides/operator-findings-20261126-2225-canonical-layout-impl-guide-20261127-0010.md#IMPL-4`
- **Source reports:** `docs/audits/operator-findings-20261126-2225-canonical-layout.md`
- **Reviewer:** Claude (impl-verify skill)
- **Toolkit version:** 16.12.28
- **Reasoning tier applied:** verifier `standard` (required `standard`), start profile `promoted`, `claude-opus-5-5` at `high` through the Workflow `agent()` launch (`model: opus`, `effort: high`; the native record reads `claude-opus-5-5` and `high`). Final implementing rung from the implementation report: Agent 1 (IMPL-1 to IMPL-4) `standard/default`, delegated to Codex gpt-6-luna at max under the executor act X-10
- **Protected admission:** `resolved_model=claude-opus-5-5`; `resolved_effort=high`; `expected_base=8af23af142cc028a97d0879b7f1128d75b0da759`; `no_history_run_id=a1542d4277dc3f855`; `execution_owner=verifier:e372482d9f40ab44b7bf0aa078a53a2f`; `verdict_owner=verdict:e372482d9f40ab44b7bf0aa078a53a2f`
- **Round evidence collection:** the launch's own `/Users/botmateusz/.claude/skills-runtime/bin/python3 /Users/botmateusz/workspaces/claude/claude-skills-overhead-cuts/tools/round_evidence.py collect --root /Users/botmateusz/workspaces/claude/claude-skills-overhead-cuts --guide docs/impl-guides/operator-findings-20261126-2225-canonical-layout-impl-guide-20261127-0010.md --wave 1 --admitted-head 8af23af142cc028a97d0879b7f1128d75b0da759 --capture /Users/botmateusz/workspaces/claude/claude-skills/.plumbrule/tmp.noindex/evidence/c30-next-20261116/records.noindex/c30-cl-w1/launch-verify/capture-integration-final.json --integration-only --cards IMPL-1,IMPL-2,IMPL-3,IMPL-4`, exit 0, admitted HEAD `8af23af142cc028a97d0879b7f1128d75b0da759`, merged with the wave collection `records.noindex/c30-cl-w1/collect.json` (3 writers). The verifier then ran `round_evidence.py admitted-state --root /Users/botmateusz/workspaces/claude/claude-skills/.plumbrule/tmp.noindex/evidence/c30-next-20261116/verify-target-cl --guide docs/impl-guides/operator-findings-20261126-2225-canonical-layout-impl-guide-20261127-0010.md --cards IMPL-1,IMPL-2,IMPL-3,IMPL-4 --collected <collect.json> --collected <collect-final.json> --runtime claude-code --orchestrator-runtime claude-code --native <own agent-a1542d4277dc3f855.jsonl> --execution-owner verifier:e372482d9f40ab44b7bf0aa078a53a2f --verdict-owner verdict:e372482d9f40ab44b7bf0aa078a53a2f` (exit 0), then `protected_runtime_record.py --runtime claude-code --native <same> --state <state.json> --launch-context <launch-context.json> --dispatch-calls <dispatch-calls.json>` (exit 0) and `--validate <record> --root /Users/botmateusz/workspaces/claude/claude-skills/.plumbrule/tmp.noindex/evidence/c30-next-20261116/verify-target-cl` (prints `valid`)
- **Routing receipt:**
  - Source: `docs/audits/operator-findings-20261126-2225-canonical-layout.md#OP-01` to `#OP-04`, attempted on the first pass. Open set: no earlier verification of this guide and no open target IV.
  - Route `independent verification`, authority `final`. Capability: Workflow `agent(prompt, {label, phase, model, effort})` with `model: opus` and `effort: high`, resolving to `claude-opus-5-5` at `high`. Rung standard/promoted.
  - Payload: the protected dispatch payload is 35,477 B, SHA-256 `b34fec17188c69362d1209d82c13b2a9c2e9b8f1d1ab3f2fd71171fd0195c9e3`, recomputed with `wc -c` and `shasum -a 256` and equal. The protocol digest `4a34015a9898c71a2edcefb117141fbd99af535db8b065974a6a992a578a8e59` was recomputed from the resolved toolkit and is equal. The three source-tuple originals were re-hashed at the target (101,474 B, 71,256 B and 49,656 B, digests equal) and read in full after admission.
  - Expected base and started HEAD: `8af23af142cc028a97d0879b7f1128d75b0da759`.
  - Workspace: the dedicated clean checkout `verify-target-cl`, read-only for this verifier. Base readings ran in a `git archive` export of `75353a53e57248e86cb67abf9f8a5c0706dc877a` under `launch-verify/verifier/base`; drafts and logs stay under `launch-verify/verifier/`.
  - Owners: execution `verifier:e372482d9f40ab44b7bf0aa078a53a2f`, verdict `verdict:e372482d9f40ab44b7bf0aa078a53a2f`.
  - No fallback and no escalation.
- **Cost vector:** tokens: runtime-only, `unavailable`; spend: `unavailable`. Wall clock (UTC): admission 01:10:16Z; admitted state, record and `valid` by about 01:11Z; the three originals read about 01:11Z to 01:13Z; readings at the verified commit and the base, gate-reuse, the DoD checks and the review evidence about 01:13Z to 01:16Z; the draft and preflight from about 01:16Z. Coordination: one verifier launch, no sub-agent, no managed-probe owner, no whole-tree gate run (both gates reused under `gate-reuse` v3). Prompt/context bytes: the dispatch payload 35,477 B and the three source-tuple originals 222,386 B (101,474 + 71,256 + 49,656). No runtime cost receipt is embedded, because the runtime reported no token or spend values for this attempt
- **Managed-probe capacity evidence:** `not applicable` — every card is documentation-only (`A = 0` for each), so no product mutation was owed and no `run-probes` owner was allocated
- **Managed-probe owner closeout:** not applicable — no managed-probe owner was allocated, so no role-qualified owner closeout exists
- **Source-integrity evidence:** the target checkout `verify-target-cl` was snapshot after admission, before the judgments, and again after every reading, and the two are identical (`diff` exit 0): head=8af23af142cc028a97d0879b7f1128d75b0da759, tree=index_tree=`f4d10a0a784de0203035b4c25f87257b483339cc`, status_lines=0, tracked_bytes=84977451, untracked_count=0, index_sha=065be6fa50b10de7, config_local_sha=e4d77cade1b63579, refs_sha=593b580387a487d1 (296 refs), worktrees=1, Git dir the checkout's own `.git`. `index_sha` is SHA-256 over the index file, `config_local_sha` over `git config --local --list`, `refs_sha` over every ref and its object. Readings ran with `PYTHONPATH` and `VIRTUAL_ENV` unset and the skills-runtime interpreter first on `PATH`.
- **Final post-join global audit:** `python3 /Users/botmateusz/workspaces/claude/claude-skills-overhead-cuts/references/scratch_workspace.py audit --repo /Users/botmateusz/workspaces/claude/claude-skills/.plumbrule/tmp.noindex/evidence/c30-next-20261116/verify-target-cl --assert-clean --json` exited 0: managed_path_count 0, managed_registered_count 0, logical_bytes 0, allocated_bytes 0, rows [], duplicate_owners [], common_directories [], private_object_stores [], registry_path_divergence [], violations []

## Protected independent admission

```json
{"admission_started_at":"2026-11-27T01:10:16.698Z","admitted_writer_rows":[{"final_head":"e78c8ef0b9bd0c8dda7606613e06dae9c96bbc14","joined_at":"2026-11-27T00:32:08.563848+00:00","owner":"01a21a55-6e87-7e23-9be8-09cb6bc70bcc","terminal_receipt":{"actual_changed_paths":["impl-guide/SKILL.md","kickstart/SKILL.md","learn-project/SKILL.md","references/canonical-layout.md","references/convention-fit.md"],"cards":["IMPL-1","IMPL-2","IMPL-3","IMPL-4"],"collector_status":"normal","expected_base":"75353a53e57248e86cb67abf9f8a5c0706dc877a","final_head":"e78c8ef0b9bd0c8dda7606613e06dae9c96bbc14","owner":"01a21a55-6e87-7e23-9be8-09cb6bc70bcc","schema":"worker-terminal-receipt-v1","terminal_state":"complete","workspace_closeout":"clean"},"terminal_state":"complete","workspace_closeout":"clean"},{"final_head":"8af23af142cc028a97d0879b7f1128d75b0da759","joined_at":"2026-11-27T01:09:56.447329+00:00","owner":"orchestrator:integration-final-8af23af142cc","terminal_receipt":{"actual_changed_paths":["docs/impl-guides/operator-findings-20261126-2225-canonical-layout-impl-guide-20261127-0010-impl-report-20261127-0155.md","tests/fixtures/skill-behaviour/context-budget.json"],"cards":[],"collector_status":"normal","expected_base":"3035cb33e7f1a26d8cb5c0cb229bb67e235e4e8c","final_head":"8af23af142cc028a97d0879b7f1128d75b0da759","owner":"orchestrator:integration-final-8af23af142cc","schema":"worker-terminal-receipt-v1","terminal_state":"complete","workspace_closeout":"clean"},"terminal_state":"complete","workspace_closeout":"clean"},{"final_head":"3035cb33e7f1a26d8cb5c0cb229bb67e235e4e8c","joined_at":"2026-11-27T00:32:09.212962+00:00","owner":"orchestrator:integration-w1-3035cb33e7f1","terminal_receipt":{"actual_changed_paths":["impl-guide/SKILL.md","kickstart/SKILL.md","learn-project/SKILL.md","references/canonical-layout.md","references/convention-fit.md"],"cards":[],"collector_status":"normal","expected_base":"75353a53e57248e86cb67abf9f8a5c0706dc877a","final_head":"3035cb33e7f1a26d8cb5c0cb229bb67e235e4e8c","owner":"orchestrator:integration-w1-3035cb33e7f1","schema":"worker-terminal-receipt-v1","terminal_state":"complete","workspace_closeout":"clean"},"terminal_state":"complete","workspace_closeout":"clean"}],"direct_launch_receipt":{"accepted_effort":"high","accepted_model":"claude-opus-5-5","admitted_writer_owners":["01a21a55-6e87-7e23-9be8-09cb6bc70bcc","orchestrator:integration-final-8af23af142cc","orchestrator:integration-w1-3035cb33e7f1"],"execution_owner":"verifier:e372482d9f40ab44b7bf0aa078a53a2f","expected_base":"8af23af142cc028a97d0879b7f1128d75b0da759","issued_at":"2026-11-27T01:10:16.698Z","no_history_run_id":"a1542d4277dc3f855","verdict_owner":"verdict:e372482d9f40ab44b7bf0aa078a53a2f"},"dispatch_payload_binding":{"envelope_sha256":"13ad3a4cb15d36522c82ddfc8a3885de3652344f3757536f61d0cee38a48e78d","expected_base":"8af23af142cc028a97d0879b7f1128d75b0da759","instruction_sha256":"e7985cdc8ad242a2db800910057f915d0eda4a1e71c4bd70ae59f73b90e229c1","native_message":"opaque","payload_bytes":35477,"payload_encoding":"plaintext-utf8","payload_sha256":"b34fec17188c69362d1209d82c13b2a9c2e9b8f1d1ab3f2fd71171fd0195c9e3","protocol_sha256":"4a34015a9898c71a2edcefb117141fbd99af535db8b065974a6a992a578a8e59","schema":"protected-payload-binding-v1","source_tuple":[{"bytes":101474,"path":"docs/impl-guides/operator-findings-20261126-2225-canonical-layout-impl-guide-20261127-0010.md","sha256":"e9310de275b98cb9807cedff71299384765cf707f347adab691a4990552e14e5"},{"bytes":71256,"path":"docs/impl-guides/operator-findings-20261126-2225-canonical-layout-impl-guide-20261127-0010-impl-report-20261127-0155.md","sha256":"64cdcec6b04fee7b07b721ad4c3f03cd0fcec0a863b62955d593f9cf34882bad"},{"bytes":49656,"path":"docs/audits/operator-findings-20261126-2225-canonical-layout.md","sha256":"b9643d2258be1718c89bb352c56810964ac43dcb7e7afcafc73e7983cb8a4991"}],"toolkit_root":"/Users/botmateusz/workspaces/claude/claude-skills-overhead-cuts"},"schema":"direct-protected-admission-v2","verifier_resolved_effort":"high","verifier_resolved_model":"claude-opus-5-5"}
```

## Global checks

| Check | Outcome | Evidence |
|---|---|---|
| full regression | PASS | `python3 tools/concurrent_test_run.py` exit 0; tests 6103/6103; reused from `9d642912fa146f53c1d042d4bbaf47a156e8e36a` under environment `/Users/botmateusz/workspaces/claude/claude-skills/.plumbrule/tmp.noindex/evidence/c30-next-20261116/records.noindex/c30-cl-w1/launch-verify/gate-environment.json` SHA-256 `f6d0691e7d4db1421e01ead75fe25222178610004bb3d4821870374fd3e22bc0` per gate-reuse. `round_evidence.py gate-reuse --root . --measured 9d642912fa146f53c1d042d4bbaf47a156e8e36a --head 8af23af142cc028a97d0879b7f1128d75b0da759 --implementation-report <the implementation report> --gate "full regression" --command "python3 tools/concurrent_test_run.py" --environment <that file>` exited 0 with `full-gate-reuse-v3`, `reusable: true`, `changed_gate_inputs: []` (only the receipted implementation report changed) and no identity mismatch. The reused log `close-round/full-gate.log` (12,105 B, SHA-256 `8c0eb01b7f7b557de7cdc4c37a82bc5f5ecaf7f24a1377c084331cbdd820e923`, re-hashed) reads `Ran 6103 tests in 363.3s across 127 modules (0 failed)` with an empty failing-records block |
| quality gates | PASS | `/bin/sh /Users/botmateusz/workspaces/claude/claude-skills/.plumbrule/tmp.noindex/evidence/c30-next-20261116/records.noindex/c30-cl-w1/close-round/quality-gates.sh` exit 0; stages 11/11; reused from `9d642912fa146f53c1d042d4bbaf47a156e8e36a` under environment `/Users/botmateusz/workspaces/claude/claude-skills/.plumbrule/tmp.noindex/evidence/c30-next-20261116/records.noindex/c30-cl-w1/launch-verify/gate-environment.json` SHA-256 `f6d0691e7d4db1421e01ead75fe25222178610004bb3d4821870374fd3e22bc0` per gate-reuse. The same `gate-reuse` with `--gate "quality gates"` exited 0, `reusable: true`, no mismatch. The reused log `close-round/quality-gate.log` (7,978 B, SHA-256 `b5b3d51c08518de12b2b4bc600e14465946fa97ee0b3ea4623cfac8579313eeb`, re-hashed) reads `=== GATE 01 EXIT=0` to `=== GATE 11 EXIT=0` and `QUALITY GATES OK`: five coverage floors, finding guard, payload budget, ruff format, ruff check, mypy and shellcheck |
| holistic audit | PASS | `## Holistic audit`; completed independent walk at `8af23af142cc028a97d0879b7f1128d75b0da759`; it emits no new target IV |

## Dashboard

| Metric | Value |
|--------|-------|
| Total cards | 4 |
| ✅ Implemented | 3 (75%) |
| ⚠️ Partial | 1 (25%) |
| ❌ Not implemented | 0 (0%) |
| 🔀 Differently than plan | 0 |
| 🗑️ No longer needed | 0 |
| Total DoD points | 33 |
| DoD points met | 33 (100%); IMPL-1 is partial on its inherited source requirement, not on a DoD bullet |
| Tests required | 0 (no card adds a test; guide choice 5, P7 deferred by D6-A) |
| Tests existing | N/A — the readings and leads are the cards' observables |
| Tests passing | 6103 / 6103 whole tree (reused) |
| Falsifiability samples recorded | 4 of 4 walked cards (each a recorded zero) |
| Branch coverage (changed files) | N/A — Markdown and one JSON fixture; every published floor met (reused gates 01 to 05) |
| Mutation score (changed files) | N/A — no mutation tool configured and no product code changed |
| New findings (holistic audit) | 0 |

## Completion score: 88%

(3 * 1.0 + 1 * 0.5) / (4 - 0) * 100 = 87.5%, shown rounded.

---

## Card verification

| Card | Outcome | Evidence |
|------|---------|----------|
| `docs/impl-guides/operator-findings-20261126-2225-canonical-layout-impl-guide-20261127-0010.md#IMPL-1` | partial | `8974fa04`, at `8af23af142cc028a97d0879b7f1128d75b0da759`. OP-01 prints `{'sections': ['The rule', 'Reading', 'Recording'], 'urls': 0, 'cited': True}` and its control `{'sections': [], 'urls': 1, 'cited': False}`, where the base `75353a53` prints empty sections, urls 0 and cited False; the lead prints `True True 0`, control `False False 1`, base `False False 0`. The reference is 2,450 B. Every DoD bullet holds, but OP-01's Reach asks that convention fit's `## Inputs` gain the layout rule and its source apart from the card input, and guide step 6 asks for one more input: the delivered layout-rule input sits inside the bullet that opens `For a card,`, so a whole-tree or diff review subject has no layout-rule input. Uncovered case: a non-card subject's `## Inputs` |
| `docs/impl-guides/operator-findings-20261126-2225-canonical-layout-impl-guide-20261127-0010.md#IMPL-2` | verified | `f554b2e7` and the re-record `9d642912`, at `8af23af142cc028a97d0879b7f1128d75b0da759`. OP-02 prints `True`, control `False`, base `False`; the lead prints `47953 True`, control `47953 False`, base `47889 False`. `skill_payload_budget.py` exits 0 (47 B headroom warning). Exactly one commit, `9d642912`, changes the fixture, only it, after the clause, moving only `mandatory_path_bytes` 878074 → 878138 and `distinct_bytes` 432245 → 432309; `context_budget_rerecord.py check` prints `context budget: check OK; 0 files changed`; the one-liner prints `[(45169, 'delivery')]`. No byte of the worker protocol or `start-impl/SKILL.md` changed. Whole tree 6103/6103 (reused) |
| `docs/impl-guides/operator-findings-20261126-2225-canonical-layout-impl-guide-20261127-0010.md#IMPL-3` | verified | `71d828ec`, at `8af23af142cc028a97d0879b7f1128d75b0da759`. OP-03 prints `True`, control `False`, base `False`; the lead prints `66934 True`, control `66934 False`, base `64332 False`, 1,066 B under the 68,000 B bound, which `LearnProjectFanoutContractTests` reads inside the reused whole-tree run. One plain bullet, no condition word; `references/claude-md-template.md` unchanged |
| `docs/impl-guides/operator-findings-20261126-2225-canonical-layout-impl-guide-20261127-0010.md#IMPL-4` | verified | `3035cb33`, at `8af23af142cc028a97d0879b7f1128d75b0da759`. OP-04 prints `True`, control `False`, base `False`; the lead prints `43791 True`, control `43791 False`, base `41104 False`. The rule sits directly under `**Flat start**` in `#### Rules:`; the diff is one added line, so the four rules and the TypeScript example read as at the base |

## Verification chain

- Report under test: `docs/impl-guides/operator-findings-20261126-2225-canonical-layout-impl-guide-20261127-0010-impl-report-20261127-0155.md`
- Previous verification-chain head: `none`
- New head: `docs/impl-guides/operator-findings-20261126-2225-canonical-layout-impl-guide-20261127-0010-verify-report-20261127-0220.md`
- Attempted set: `docs/impl-guides/operator-findings-20261126-2225-canonical-layout-impl-guide-20261127-0010.md#IMPL-1`, `docs/impl-guides/operator-findings-20261126-2225-canonical-layout-impl-guide-20261127-0010.md#IMPL-2`, `docs/impl-guides/operator-findings-20261126-2225-canonical-layout-impl-guide-20261127-0010.md#IMPL-3`, `docs/impl-guides/operator-findings-20261126-2225-canonical-layout-impl-guide-20261127-0010.md#IMPL-4`
- Re-measured set: `docs/impl-guides/operator-findings-20261126-2225-canonical-layout-impl-guide-20261127-0010.md#IMPL-1`, `docs/impl-guides/operator-findings-20261126-2225-canonical-layout-impl-guide-20261127-0010.md#IMPL-2`, `docs/impl-guides/operator-findings-20261126-2225-canonical-layout-impl-guide-20261127-0010.md#IMPL-3`, `docs/impl-guides/operator-findings-20261126-2225-canonical-layout-impl-guide-20261127-0010.md#IMPL-4`
- Cumulative verified set: `docs/impl-guides/operator-findings-20261126-2225-canonical-layout-impl-guide-20261127-0010.md#IMPL-2`, `docs/impl-guides/operator-findings-20261126-2225-canonical-layout-impl-guide-20261127-0010.md#IMPL-3`, `docs/impl-guides/operator-findings-20261126-2225-canonical-layout-impl-guide-20261127-0010.md#IMPL-4`

---

## Probe results

| Probe | Card | Target | Payload (old → new) | Command | Verdict | Reddened (set difference) |
|-------|------|--------|----------------------|---------|---------|---------------------------|

## Falsifiability samples

| Card | `A` | Sampled | Mutation (old → new) | Reddened (set difference) | Restored |
|------|-----|---------|----------------------|---------------------------|----------|
| `docs/impl-guides/operator-findings-20261126-2225-canonical-layout-impl-guide-20261127-0010.md#IMPL-1` | 0 | 0 — documentation-only card: a new reference and three convention-fit edits, with no test added or changed, so nothing to mutate. Its observable was falsified by the base export (`{'sections': [], 'urls': 0, 'cited': False}`, `False False 0`) and both negative controls | — | — | — |
| `docs/impl-guides/operator-findings-20261126-2225-canonical-layout-impl-guide-20261127-0010.md#IMPL-2` | 0 | 0 — documentation-only card: one clause in `impl-guide/SKILL.md`, no test added or changed. Falsified by the base (`False`, `47889 False`) and both controls | — | — | — |
| `docs/impl-guides/operator-findings-20261126-2225-canonical-layout-impl-guide-20261127-0010.md#IMPL-3` | 0 | 0 — documentation-only card: one bullet in `learn-project/SKILL.md`, no test added or changed. Falsified by the base (`False`, `64332 False`) and both controls | — | — | — |
| `docs/impl-guides/operator-findings-20261126-2225-canonical-layout-impl-guide-20261127-0010.md#IMPL-4` | 0 | 0 — documentation-only card: one rule in `kickstart/SKILL.md`, no test added or changed. Falsified by the base (`False`, `41104 False`) and both controls | — | — | — |

## Effect readings

| Finding | Read how | Value now | Measured commit |
|---------|----------|-----------|-----------------|
| `docs/audits/operator-findings-20261126-2225-canonical-layout.md#OP-02` | `python3 -c "t=open('impl-guide/SKILL.md',encoding='utf-8').read();s=t.index(chr(10)+'### Step 2: ');e=t.index(chr(10)+'### Step 3: ',s);print(any('references/canonical-layout.md' in l for l in t[s:e].split(chr(10))))"` — from the toolkit root; proxy: the Step 2 section between the `### Step 2: ` and `### Step 3: ` headings, located with `str.index`, and the reference path as a substring of its lines; negative control: the same command with `### Step 3: ` and `### Step 4: ` in place of `### Step 2: ` and `### Step 3: ` → False, exit 0, at the head and on the stand-in; positive control: the stand-in of E-16 → True | True | `8af23af142cc028a97d0879b7f1128d75b0da759` |
| `docs/audits/operator-findings-20261126-2225-canonical-layout.md#OP-03` | `python3 -c "t=open('learn-project/SKILL.md',encoding='utf-8').read();s=t.index(chr(10)+'#### 1c. ');e=t.index(chr(10)+'#### 1d. ',s);print(any('references/canonical-layout.md' in l for l in t[s:e].split(chr(10))))"` — from the toolkit root; proxy: the 1c section between the `#### 1c. ` and `#### 1d. ` headings, located with `str.index`, and the reference path as a substring of its lines; negative control: the same command with `#### 1b. ` and `#### 1c. ` in place of `#### 1c. ` and `#### 1d. ` → False, exit 0, at the head and on the stand-in; positive control: the stand-in of E-16 → True | True | `8af23af142cc028a97d0879b7f1128d75b0da759` |
| `docs/audits/operator-findings-20261126-2225-canonical-layout.md#OP-04` | `python3 -c "t=open('kickstart/SKILL.md',encoding='utf-8').read();s=t.index(chr(10)+'### Phase 1: ');e=t.index(chr(10)+'### Phase 2: ',s);print(any('references/canonical-layout.md' in l for l in t[s:e].split(chr(10))))"` — from the toolkit root; proxy: the Phase 1 section between the `### Phase 1: ` and `### Phase 2: ` headings, located with `str.index`, and the reference path as a substring of its lines; negative control: the same command with `### Phase 2: ` and `### Phase 3: ` in place of `### Phase 1: ` and `### Phase 2: ` → False, exit 0, at the head and on the stand-in; positive control: the stand-in of E-16 → True | True | `8af23af142cc028a97d0879b7f1128d75b0da759` |

---

## Per-card verification

### IMPL-1 — `references/canonical-layout.md` is one conditional, stack-neutral layout rule, and convention fit applies it ⚠️

**Status:** The reference is delivered and complete, and convention fit applies it from its `## Checks` preamble for every subject, but the layout rule is listed as an input only for a card subject, where the source asks for it as an input of every subject.

**DoD checklist:**
- [x] OP-01's reading prints `{'sections': ['The rule', 'Reading', 'Recording'], 'urls': 0, 'cited': True}`, the base `{'sections': [], 'urls': 0, 'cited': False}`, the control `{'sections': [], 'urls': 1, 'cited': False}` — this verifier's run at `8af23af142cc028a97d0879b7f1128d75b0da759` and in the base export.
- [x] The lead prints `True True 0`, the base `False False 0`, the control `False False 1`.
- [x] The reference is 2,450 B (`wc -c`), opens with `Read this file only when a step that cites it applies.`, and carries the rule's three parts (lines 5-11), the four questions with the single-answer test (line 17), the import count (line 19), the host's single home (line 21) and the recording with medium and low (line 25).
- [x] Convention fit's card input names a new file's place (`references/convention-fit.md:15`), its Checks preamble judges a tree's layout under the reference and never against the tree itself (lines 22-24), and check 1 reads `structure and layering, including where each file and directory lives` (lines 26-27).
- [x] `git diff --stat 75353a53e57248e86cb67abf9f8a5c0706dc877a 8af23af142cc028a97d0879b7f1128d75b0da759 -- extended-code-review/SKILL.md redo-code-review/SKILL.md latest-changes-review/SKILL.md impl-verify/SKILL.md references/review-areas.md` prints nothing.
- [x] The `CLAUDE.md` one-liner prints `[]` for both files.
- [x] The named whole-tree readers pass: they are inside the reused whole-tree run at `9d642912fa146f53c1d042d4bbaf47a156e8e36a` (6103/6103), whose inputs `gate-reuse` proves unchanged at `8af23af142cc028a97d0879b7f1128d75b0da759`.
- [x] The named corpus sweeps pass inside the same run.
- [x] The card changes only its Scope (`8974fa04` touches exactly the two files) and edits no committed lifecycle artifact.
- [x] Existing tests and quality gates pass (reused).

**Tests:** none required (guide choice 5). The readings discriminate: each moves between the base and the head, and each negative control holds at both.

**Edge cases:**
- ✅ A stack name would raise the lead's third value — the control on convention fit's own text prints `1`; the reference prints `0`.
- ✅ A URL would raise `'urls'` — the ponytail control prints `1`; the reference prints `0`.
- ✅ A citation only under `## Recording` would leave `cited` False — the citation sits in `## Inputs` and the Checks preamble.
- ✅ Over 3,400 B would break `learn-project`'s bound — 2,450 B, and `learn-project` reads 66,934 B.

**Requirement trace (the uncovered case):** OP-01's Reach reads: "Convention fit's `## Inputs` gains the layout rule and its source, per the reference, and its card input names a new file's place beside a new module." The sentence names two changes, and the guide's step 6 keeps them apart ("the card input names a new file's place beside a new module, and one more input names the layout rule and its source by the reference's path"). At `8af23af142cc028a97d0879b7f1128d75b0da759`, `## Inputs` has four bullets and only the fourth names the reference: `For a card, its Reuse: line and the reason its Context gives for a new module, the path of a new file beside that module, and the layout rule and source per references/canonical-layout.md.` Its `For a card,` opening scopes every item in it to a card subject. Three of the four callers OP-01 names (`extended-code-review`, `redo-code-review` and `latest-changes-review`) cite convention fit with a whole-tree or diff subject, so for them `## Inputs` lists no layout rule and no maintainer page. The reviewer still reaches the reference through the Checks preamble, so the review behaviour is not shown to fail, but the requested input is narrowed to cards, and the implementation report records no deviation for it. The reading (from the toolkit root, `python3 -c "import sys;p=sys.argv[1];c=open('references/convention-fit.md',encoding='utf-8').read();i=c[c.index(chr(10)+'## Inputs'):c.index(chr(10)+'## Checks')];print([b.split(',')[0] for b in i.split(chr(10)+'- ')[1:] if p in b])" references/canonical-layout.md`) prints `['For a card']` at `8af23af142cc028a97d0879b7f1128d75b0da759` and `[]` at the base. The repair is to move the layout-rule half into its own subject-independent input bullet, keeping the new file's place in the card bullet. Both of OP-01's readings read the whole `## Inputs` section, so they keep their values.

**Architecture:** ✅ The new file is in `references/`, the place `CLAUDE.md` gives shared on-demand procedures, which is where the reference's own rule puts it.

**Notes:** The reference cites `G-316` and `G-314` by bare ID, as `references/guardian-mode.md` cites `G-162`. That is an existing pattern, not a finding.

---

## Holistic audit

### Consistency across cards — ✅
The four cards share one rule without conflict. IMPL-2's clause cites the reference conditionally, inside the sentence that keeps "when it exists", so `impl-guide`'s mandatory path does not grow (the lead's second value is `True`). IMPL-3's bullet and IMPL-4's rule cite it unconditionally, so it joins `learn-project`'s and `kickstart`'s mandatory paths, as planned. The reference's `G-316` line ("If the host already keeps that role in one place, use that place") is the placement IMPL-2's clause hands the planner, and convention fit's card input reads a card's Context reason, as C-04 resolves. No duplication of an existing rule: `references/convention-fit.md` keeps the host as the rule for symbols and sends a tree's layout to the reference.

### Regressions — ✅
The whole-tree run reads `Ran 6103 tests in 363.3s across 127 modules (0 failed)` and the quality gates read `QUALITY GATES OK`, both measured at the result commit `9d642912fa146f53c1d042d4bbaf47a156e8e36a` and reused under `gate-reuse` v3. No earlier verified card lies on this chain, so no downgrade is owed. The run used Node 26.13.1, not the `node@22` the guide's Execution plan names (implementation report Warnings 3). The repository pins no Node version (no `.nvmrc`, `.node-version` or `engines` field), and every changed file is Markdown or the JSON fixture, which no Node-run test reads, so the verifier does not rerun the gate for it.

### Missed aspects — ✅
Every source finding has a card, and the source's `## Considered and excluded` items (P1's carve-out, P2, P3, P7, the writer clause, the area-2 bullet) stay out, as G-312, G-315, G-317, G-318 and G-321 direct. The closing acceptance (BC-6) waits for the release and the NOP review, which no toolkit commit satisfies. The one narrowing found is IMPL-1's input scope, recorded on that card.

### Implementation cleanliness — ✅
No debug text, TODO or commented-out text. No change to `CLAUDE.md`, `version.txt` or `CHANGELOG.md`, which the release step owns. `finding_guard.py check --root . --base HEAD` at `8af23af142cc028a97d0879b7f1128d75b0da759` prints `finding guard: ok (1830 findings, 1696 cards, 68 open); 1771 artifacts in scope, 1771 Git-visible, 0 changed since the base`.

### Quality metrics — ✅
No Python line changed, so branch coverage on changed files is N/A. Every published floor is met in the reused gates 01 to 05. `skill_payload_budget.py` exits 0 and warns that `impl-guide` leaves 47 B under its 48,000 B target, as the guide's `## Open at planning` predicted. `learn-project` reads 66,934 B against its 68,000 B bound.

### Security & performance of new code — ✅
The changes are instructions only. The reference requires a page the maintainer publishes, read at review time, and fails by name when it cannot be read, so it introduces no cached copy and no fallback. It names no URL or stack, so it gives an agent no link to follow. The census is a `git ls-files` count, and the import count is bounded by the tree.

---

## Findings (sorted by severity)

No earlier target IV is open on this chain, so `## Carried target IVs` has no row. This verification emits no new target IV: IMPL-1's narrowing is a dirty card row, repaired on the same guide.

| ID | Type | Severity | Source | Location | Problem | Recommendation |
|----|------|----------|--------|----------|---------|----------------|

## Expected effects

| Finding | Observable | Read how | Value at emission |
|---|---|---|---|

## Diff review evidence

```json
{"comment_decisions":[],"judgments":[{"decision":"needs-change","evidence":"The verifier read OP-01's Reach first: convention fit's ## Inputs gains the layout rule and its source, and, separately, its card input names a new file's place beside a new module; guide IMPL-1 step 6 asks for one more input for the former. At 8af23af1 both are appended to the one bullet that opens 'For a card,', so the layout-rule input is scoped to card subjects and no input bullet names it for a whole-tree or diff review subject. The writer recorded no deviation for merging the two. The Checks preamble at lines 22-24 still sends every subject to references/canonical-layout.md.","rule":"Think Before Coding","subject":"references/convention-fit.md, the ## Inputs card bullet (line 15)"},{"decision":"pass","evidence":"git diff --numstat 75353a53 9d642912 prints 25 0 references/canonical-layout.md, 6 3 references/convention-fit.md, 1 1 impl-guide/SKILL.md, 1 0 learn-project/SKILL.md, 1 0 kickstart/SKILL.md and the integration owner's 2 2 fixture re-record. The reference is 2,450 B against its 3,400 B cap and names no stack, URL or directory token (lead third value 0). No tool, test, option, cache or state store was added.","rule":"Simplicity First","subject":"references/canonical-layout.md and the three one-line skill edits"},{"decision":"pass","evidence":"git diff --stat 75353a53 8af23af1 over extended-code-review/SKILL.md, redo-code-review/SKILL.md, latest-changes-review/SKILL.md, impl-verify/SKILL.md, references/review-areas.md, references/worker-execution-protocol.md, start-impl/SKILL.md and references/claude-md-template.md prints nothing. The kickstart, learn-project and impl-guide diffs are one line each, and the four existing kickstart rules and its TypeScript example are byte-unchanged. tests/fixtures/skill-behaviour/context-budget.json changes only in 9d642912, by the two mandated_delivery_round figures (+64 each).","rule":"Surgical Changes","subject":"the changed-path union of 75353a53..9d642912 against the five owned paths"},{"decision":"pass","evidence":"The verifier re-ran all eight readings and their negative controls at 8af23af1 and at the base 75353a53 under the skills-runtime interpreter: each exits 0, the head prints the after-values (the OP-01 dict, True True 0, True, 47953 True, True, 66934 True, True, 43791 True) and the base prints the before-values, so each discriminates. context_budget_rerecord.py check prints check OK; 0 files changed, skill_payload_budget.py exits 0, and both whole-tree gates at 9d642912 are admitted by gate-reuse v3.","rule":"Goal-Driven Execution","subject":"references/canonical-layout.md, impl-guide/SKILL.md, learn-project/SKILL.md and kickstart/SKILL.md against the eight readings"}],"measurement":{"base":"75353a53e57248e86cb67abf9f8a5c0706dc877a","changed_paths":[{"base":{"blob_oid":"47d5b859225ac9d1353b61cea382a8e2bf24bfce","bytes":47889,"sha256":"bc0328608db0d6c28f29ab8413873a3c70f1444e606bca15daf512a8cd8a51af"},"head":{"blob_oid":"49c032085c8c399974da64cfef0f688df9350ef6","bytes":47953,"sha256":"4487391e9bc8a92e1a9ad040bbc935176ca5204e53dce54b7f02fa9f3a084d12"},"old_path":"impl-guide/SKILL.md","path":"impl-guide/SKILL.md","status":"M"},{"base":{"blob_oid":"c0ba7490fa866ecf7d880d077b4158f8031f27ee","bytes":12659,"sha256":"1aa686e9cc12ec32a2e67eb8fc16d76963e2e360a1b9e6d3a73689cf0e478f52"},"head":{"blob_oid":"dddf265bd1718bb6a11bdb7c62e62391d41f172d","bytes":12896,"sha256":"db88a45908182f3ab82f53537dfa345a364d12c31923b2fb1933e8a9337129c7"},"old_path":"kickstart/SKILL.md","path":"kickstart/SKILL.md","status":"M"},{"base":{"blob_oid":"a86aa47923c98310a036bf66ea6401163a8116d7","bytes":21754,"sha256":"1d33495cbf39f858e81c6800e328f6380c8ec064e8c3568bd47ec7d6935be62e"},"head":{"blob_oid":"65a2d37bf307369a60a543a82cadb419e4cc43fb","bytes":21906,"sha256":"56a31c7588775a8125d98755230141223465178b21d7f87740f0081583b9acbe"},"old_path":"learn-project/SKILL.md","path":"learn-project/SKILL.md","status":"M"},{"base":null,"head":{"blob_oid":"b866e7246dcabac8fc9b3ba156c031ce85dbdbc0","bytes":2450,"sha256":"dfb8400fd9ff16858e1dbaa16acd3407add656dda7e921f106fedc730b8ae78d"},"old_path":null,"path":"references/canonical-layout.md","status":"A"},{"base":{"blob_oid":"e0bc9ea79ab6a12de5c4aeaf796d3d277e3d6f9c","bytes":3891,"sha256":"96ba57347a66ba81a1269bfae5d19158aa3d3b0a3cc12473d0190da231fd5873"},"head":{"blob_oid":"654702156e8bc14cd5363af7a43892323b7a2835","bytes":4280,"sha256":"f9d0e110082540219e28b4bfa8ed4f7e913df664cc63ea1d8e784def2c6ac5d4"},"old_path":"references/convention-fit.md","path":"references/convention-fit.md","status":"M"},{"base":{"blob_oid":"2d6f1ee062200d107e67cc86cf81579e10ee2c98","bytes":120473,"sha256":"7d8b15e02769fcc9b2c813f400abb827e0d69423bcf53e6746b53f17f0bb85ac"},"head":{"blob_oid":"05f79b160ce494cbdc2baa2dc75f67e018515f37","bytes":120473,"sha256":"8fa2cbbce8300749136530a8c90e39560220083cf2ea726254bfb1c44219001f"},"old_path":"tests/fixtures/skill-behaviour/context-budget.json","path":"tests/fixtures/skill-behaviour/context-budget.json","status":"M"}],"changed_source":[],"head":"9d642912fa146f53c1d042d4bbaf47a156e8e36a","repository_distribution":{"longest_comment_block":{"count":201,"max":142,"median":"3/1","p90":14},"ratio":{"count":201,"max":"170/161","median":"4/295","p90":"972/12643"}},"schema":"review-diff-measurement-v1"},"schema":"review-evidence-v1"}
```

## Recommendation

**Probe results:** no managed probe was owed; every card is documentation-only (`A = 0`), and each card's readings discriminate between the base `75353a53` and the head.

**Card outcomes:**
- `verified`: IMPL-2, IMPL-3 and IMPL-4;
- `partial`: IMPL-1.

**Formally open:** `OP-01`. `OP-02`, `OP-03` and `OP-04` are closed by the verified IMPL-2, IMPL-3 and IMPL-4. No target IV is open.

**Product effects confirmed independently at `8af23af142cc028a97d0879b7f1128d75b0da759`:** the reference exists, is conditional and stack-neutral, and convention fit's Checks preamble sends every subject to it; the planner's clause, `learn-project`'s bullet and `kickstart`'s rule each cite it, with the mandatory-path placement the guide planned. **Not confirmed:** any real review, planning, `learn-project` or `kickstart` run, which BC-6 and the guide reserve for after the release.

- ⚠️ **Selective repair required** — exact repair set `IMPL-1` remains on `docs/impl-guides/operator-findings-20261126-2225-canonical-layout-impl-guide-20261127-0010.md`. Run `/start-impl docs/impl-guides/operator-findings-20261126-2225-canonical-layout-impl-guide-20261127-0010.md IMPL-1 docs/impl-guides/operator-findings-20261126-2225-canonical-layout-impl-guide-20261127-0010-verify-report-20261127-0220.md`. The repair moves the layout rule and its source out of the `For a card,` bullet of `references/convention-fit.md`'s `## Inputs` into an input of its own. The card bullet keeps the new file's place beside a new module. OP-01's cell and IMPL-1's lead read the whole section, so both must keep `'cited': True` and `True True 0`. The repair must hold the 3,400 B cap and the reference's absence from every family's mandatory path, and change no calling `SKILL.md`. Afterwards, the reading in the IMPL-1 section above should print a list that holds a bullet other than `For a card`.

## Suggested CLAUDE.md Updates

### Pattern Clarifications
- `## Conventions`: a reference wired into `references/convention-fit.md` for every subject belongs in an input bullet of its own, never inside the `For a card,` bullet, whose opening scopes every item to a card subject (IMPL-1).

## Handoff
- Source: `docs/impl-guides/operator-findings-20261126-2225-canonical-layout-impl-guide-20261127-0010.md`, `docs/impl-guides/operator-findings-20261126-2225-canonical-layout-impl-guide-20261127-0010-impl-report-20261127-0155.md`, `none`
- Scope: `docs/impl-guides/operator-findings-20261126-2225-canonical-layout-impl-guide-20261127-0010.md#IMPL-1`, `docs/impl-guides/operator-findings-20261126-2225-canonical-layout-impl-guide-20261127-0010.md#IMPL-2`, `docs/impl-guides/operator-findings-20261126-2225-canonical-layout-impl-guide-20261127-0010.md#IMPL-3`, `docs/impl-guides/operator-findings-20261126-2225-canonical-layout-impl-guide-20261127-0010.md#IMPL-4`
- State: `partial`
- Evidence: `8af23af142cc028a97d0879b7f1128d75b0da759` and `python3 tools/concurrent_test_run.py` (reused from `9d642912fa146f53c1d042d4bbaf47a156e8e36a` under `gate-reuse` v3, `Ran 6103 tests in 363.3s across 127 modules (0 failed)`), with the verifier's own eight card readings and their negative controls at `8af23af142cc028a97d0879b7f1128d75b0da759` and at `75353a53e57248e86cb67abf9f8a5c0706dc877a`
- Next: `/start-impl docs/impl-guides/operator-findings-20261126-2225-canonical-layout-impl-guide-20261127-0010.md IMPL-1 docs/impl-guides/operator-findings-20261126-2225-canonical-layout-impl-guide-20261127-0010-verify-report-20261127-0220.md`
