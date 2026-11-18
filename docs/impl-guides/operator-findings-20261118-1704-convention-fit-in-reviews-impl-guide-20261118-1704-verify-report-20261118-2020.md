# Implementation Verification Report

**Delivery round:** 1 of 5
**Source:** `docs/impl-guides/operator-findings-20261118-1704-convention-fit-in-reviews-impl-guide-20261118-1704.md`, `docs/impl-guides/operator-findings-20261118-1704-convention-fit-in-reviews-impl-guide-20261118-1704-impl-report-20261118-1955.md`, `none`

## Verification moment
- **Date:** 2026-11-18 20:20:00
- **Branch:** detached HEAD in the dedicated clean verifier checkout `/Users/botmateusz/workspaces/claude/claude-skills/.plumbrule/tmp.noindex/evidence/c30-next-20261116/verify-target-cf` (the toolkit branch `claude/delivery-overhead-cuts-20261013` at the same commit)
- **Commit:** `c0b041751f11637a435c6ad344499d6a08c88fa4` — docs: report the 16.12.19 package implementation attempt 1 (convention fit in reviews; 4 cards implemented)
- **Impl guide:** docs/impl-guides/operator-findings-20261118-1704-convention-fit-in-reviews-impl-guide-20261118-1704.md
- **Implementation report:** docs/impl-guides/operator-findings-20261118-1704-convention-fit-in-reviews-impl-guide-20261118-1704-impl-report-20261118-1955.md
- **Goal doc:** docs/impl-guides/operator-findings-20261118-1704-convention-fit-in-reviews-impl-guide-20261118-1704-goal.md
- **First guide:** docs/impl-guides/operator-findings-20261118-1704-convention-fit-in-reviews-impl-guide-20261118-1704.md
- **Parent cycle:** docs/impl-guides/review-cycle-delivery-20261118-1704.md
- **Severity floor:** low
- **Start profile:** default
- **Previous verification-chain head:** none
- **Attempted cards:** `docs/impl-guides/operator-findings-20261118-1704-convention-fit-in-reviews-impl-guide-20261118-1704.md#IMPL-1`, `docs/impl-guides/operator-findings-20261118-1704-convention-fit-in-reviews-impl-guide-20261118-1704.md#IMPL-2`, `docs/impl-guides/operator-findings-20261118-1704-convention-fit-in-reviews-impl-guide-20261118-1704.md#IMPL-3`, `docs/impl-guides/operator-findings-20261118-1704-convention-fit-in-reviews-impl-guide-20261118-1704.md#IMPL-4`
- **Source reports:** `docs/audits/operator-findings-20261118-1704-convention-fit-in-reviews.md`
- **Reviewer:** Claude (impl-verify skill)
- **Toolkit version:** 16.12.18
- **Reasoning tier applied:** verifier `standard` (required `standard`), start profile `promoted`, `claude-opus-5-5` at `high` through the Workflow `agent()` launch; final implementing rung from the implementation report: Agent 1 (IMPL-1 to IMPL-4) `standard/default`, delegated Codex gpt-6-luna at max under the executor act X-10
- **Protected admission:** `resolved_model=claude-opus-5-5`; `resolved_effort=high`; `expected_base=c0b041751f11637a435c6ad344499d6a08c88fa4`; `no_history_run_id=a89a581bc23c3ccea`; `execution_owner=verifier:f7ab59a20380447074ed56e8077c8b9c`; `verdict_owner=verdict:f7ab59a20380447074ed56e8077c8b9c`
- **Round evidence collection:** the launch's own `/usr/local/opt/python@3.14/bin/python3.14 /Users/botmateusz/workspaces/claude/claude-skills-overhead-cuts/tools/round_evidence.py collect --root /Users/botmateusz/workspaces/claude/claude-skills-overhead-cuts --guide docs/impl-guides/operator-findings-20261118-1704-convention-fit-in-reviews-impl-guide-20261118-1704.md --wave 1 --admitted-head c0b041751f11637a435c6ad344499d6a08c88fa4 --capture /Users/botmateusz/workspaces/claude/claude-skills/.plumbrule/tmp.noindex/evidence/c30-next-20261116/records.noindex/c30-cf-w1/launch-verify/capture-integration-final.json --integration-only --cards IMPL-1,IMPL-2,IMPL-3,IMPL-4` exit 0 (launch envelope `collection_commands`; `admitted_state_probe` exit 0) at admitted HEAD `c0b041751f11637a435c6ad344499d6a08c88fa4`, beside the round's `…/c30-cf-w1/collect.json`; then this verifier's `python3 /Users/botmateusz/workspaces/claude/claude-skills-overhead-cuts/tools/round_evidence.py admitted-state --root /Users/botmateusz/workspaces/claude/claude-skills/.plumbrule/tmp.noindex/evidence/c30-next-20261116/verify-target-cf --guide docs/impl-guides/operator-findings-20261118-1704-convention-fit-in-reviews-impl-guide-20261118-1704.md --cards IMPL-1,IMPL-2,IMPL-3,IMPL-4 --collected …/c30-cf-w1/collect.json --collected …/c30-cf-w1/launch-verify/collect-final.json --runtime claude-code --orchestrator-runtime claude-code --native <this verifier's agent-a89a581bc23c3ccea.jsonl> --execution-owner verifier:f7ab59a20380447074ed56e8077c8b9c --verdict-owner verdict:f7ab59a20380447074ed56e8077c8b9c --output …/launch-verify/verifier/state.json` exit 0 (three admitted writers), `protected_runtime_record.py --runtime claude-code --native <same record> --state <that state.json> --dispatch-calls …/launch-verify/dispatch-calls.json --launch-context …/launch-verify/launch-context.json` exit 0, and `protected_runtime_record.py --validate <that record> --root <the verifier checkout>` printed `valid`
- **Routing receipt:** source `docs/audits/operator-findings-20261118-1704-convention-fit-in-reviews.md#OP-01` to `#OP-04` (the Goal's one root); open set: the four target cards of this guide, first pass of this guide; route `independent verification`, authority `final`, Workflow `agent(prompt, {label, phase, model, effort})` resolving to `claude-opus-5-5` at `high`; capability: protected payload (35,528 B, SHA-256 `57430f791156`) bound by `…/launch-verify/binding.json`, prompt byte count and digest re-measured before reading; worker protocol digest `4a34015a9898` recomputed from the resolved toolkit; the three source-tuple byte counts and digests re-measured in the target checkout and each original read in full after admission; expected base and started HEAD `c0b041751f11637a435c6ad344499d6a08c88fa4`; workspace: the dedicated clean checkout, read-only for this verifier, with readings in its own `git clone --shared` checkouts `clone` and `mut` under the verifier scratch; execution owner `verifier:f7ab59a20380447074ed56e8077c8b9c`, verdict owner `verdict:f7ab59a20380447074ed56e8077c8b9c`; fallback none; escalation none
- **Cost vector:** tokens: runtime-only, `unavailable`; spend: `unavailable`; wall clock (UTC): admission 19:11:03Z; source-tuple reads to about 19:12Z; the four readings, controls and leads A, C and D in `clone` about 19:12Z, lead B and the scope checks about 19:13Z; the 235 DoD-named reader and corpus-sweep tests 29.1 s and `skill_payload_budget.py` about 19:14Z; gate-reuse v3 admitted both gates about 19:15Z, so no whole-tree gate ran; the six counterfactuals in `mut` about 19:16Z; review evidence, draft and preflight after them; coordination: 0 whole-tree runs, 0 quality-block runs, 0 run-probes owners, 1 unittest invocation, 2 gate-reuse calls, 2 scratch clones, no sub-agent; prompt/context bytes: payload 35,528 B plus the three originals 73,876 B, 73,946 B and 36,840 B read in full
- **Managed-probe capacity evidence:** not applicable — no Definition of Done names a probe, every card has `A = 0` new or changed test assertions, and no `run-probes` owner was allocated; the guide's own test-scenario counterfactuals ran as readings in the verifier's plain `git clone --shared` checkout `mut`, each restored (`git status --porcelain` 0 lines)
- **Managed-probe owner closeout:** not applicable — no managed-probe owner was allocated
- **Source-integrity evidence:** after the verification in `/Users/botmateusz/workspaces/claude/claude-skills/.plumbrule/tmp.noindex/evidence/c30-next-20261116/verify-target-cf`: status=0 (untracked included), head=c0b041751f11637a435c6ad344499d6a08c88fa4, index_tree=head_tree=e27d690e6ddbeea447272562c85e329117e2a5b2, tracked regular-file bytes=81788494, config_sha=e4d77cade1b63579, refs_sha=0da83db47ccf4827, worktrees=1; no before snapshot was taken, and this verifier wrote nothing into the target (its only commands there were Git reads, `admitted-state`, `--validate`, `gate-reuse`, `review_evidence.py build` and the audit; every reading and counterfactual ran in its own clones under the verifier scratch)
- **Final post-join global audit:** `python3 /Users/botmateusz/workspaces/claude/claude-skills-overhead-cuts/references/scratch_workspace.py audit --repo /Users/botmateusz/workspaces/claude/claude-skills/.plumbrule/tmp.noindex/evidence/c30-next-20261116/verify-target-cf --assert-clean --json` exit 0: managed_path_count 0, managed_registered_count 0, logical_bytes 0, allocated_bytes 0, duplicate_owners [], common_directories [], private_object_stores [], violations []

## Protected independent admission

```json
{"admission_started_at":"2026-11-18T19:11:03.963Z","admitted_writer_rows":[{"final_head":"4ce32738aa3091661d26f63c064f1773d9b0fc47","joined_at":"2026-11-18T17:33:55.120930+00:00","owner":"01a1efa4-14f9-73c0-b9f9-764385fc925d","terminal_receipt":{"actual_changed_paths":["extended-code-review/SKILL.md","latest-changes-review/SKILL.md","redo-code-review/SKILL.md","references/convention-fit.md","references/pragmatic-review-areas.md"],"cards":["IMPL-1","IMPL-2","IMPL-3","IMPL-4"],"collector_status":"normal","expected_base":"a1d50a8e8b7985fa1ecd4f9a99a06a964f8d34f2","final_head":"4ce32738aa3091661d26f63c064f1773d9b0fc47","owner":"01a1efa4-14f9-73c0-b9f9-764385fc925d","schema":"worker-terminal-receipt-v1","terminal_state":"complete","workspace_closeout":"clean"},"terminal_state":"complete","workspace_closeout":"clean"},{"final_head":"c0b041751f11637a435c6ad344499d6a08c88fa4","joined_at":"2026-11-18T19:10:10.038103+00:00","owner":"orchestrator:integration-final-c0b041751f11","terminal_receipt":{"actual_changed_paths":["docs/impl-guides/operator-findings-20261118-1704-convention-fit-in-reviews-impl-guide-20261118-1704-impl-report-20261118-1955.md"],"cards":[],"collector_status":"normal","expected_base":"037fcbbaa4f687a4eb7a2fff41812c622830d5f0","final_head":"c0b041751f11637a435c6ad344499d6a08c88fa4","owner":"orchestrator:integration-final-c0b041751f11","schema":"worker-terminal-receipt-v1","terminal_state":"complete","workspace_closeout":"clean"},"terminal_state":"complete","workspace_closeout":"clean"},{"final_head":"037fcbbaa4f687a4eb7a2fff41812c622830d5f0","joined_at":"2026-11-18T17:33:58.164109+00:00","owner":"orchestrator:integration-w1-037fcbbaa4f6","terminal_receipt":{"actual_changed_paths":["extended-code-review/SKILL.md","latest-changes-review/SKILL.md","redo-code-review/SKILL.md","references/convention-fit.md","references/pragmatic-review-areas.md"],"cards":[],"collector_status":"normal","expected_base":"a1d50a8e8b7985fa1ecd4f9a99a06a964f8d34f2","final_head":"037fcbbaa4f687a4eb7a2fff41812c622830d5f0","owner":"orchestrator:integration-w1-037fcbbaa4f6","schema":"worker-terminal-receipt-v1","terminal_state":"complete","workspace_closeout":"clean"},"terminal_state":"complete","workspace_closeout":"clean"}],"direct_launch_receipt":{"accepted_effort":"high","accepted_model":"claude-opus-5-5","admitted_writer_owners":["01a1efa4-14f9-73c0-b9f9-764385fc925d","orchestrator:integration-final-c0b041751f11","orchestrator:integration-w1-037fcbbaa4f6"],"execution_owner":"verifier:f7ab59a20380447074ed56e8077c8b9c","expected_base":"c0b041751f11637a435c6ad344499d6a08c88fa4","issued_at":"2026-11-18T19:11:03.963Z","no_history_run_id":"a89a581bc23c3ccea","verdict_owner":"verdict:f7ab59a20380447074ed56e8077c8b9c"},"dispatch_payload_binding":{"envelope_sha256":"464dd18cb1b202e2305e9e82b60cf12bfb6a5d136d25a79e7527b1d6171d6b50","expected_base":"c0b041751f11637a435c6ad344499d6a08c88fa4","instruction_sha256":"98ce8214742f5093d36f69154eb77ce70be036eef2b335efa1c12a9ccafb92c2","native_message":"opaque","payload_bytes":35528,"payload_encoding":"plaintext-utf8","payload_sha256":"57430f7911562dc3e6e9cc45849f0b40abfcf9c4295e8a7445c6e77371588cfd","protocol_sha256":"4a34015a9898c71a2edcefb117141fbd99af535db8b065974a6a992a578a8e59","schema":"protected-payload-binding-v1","source_tuple":[{"bytes":73876,"path":"docs/impl-guides/operator-findings-20261118-1704-convention-fit-in-reviews-impl-guide-20261118-1704.md","sha256":"ad8e2044dc544b19a5bc6e4bdc5049ab63d08c011b521db9c7f6f66105dfed56"},{"bytes":73946,"path":"docs/impl-guides/operator-findings-20261118-1704-convention-fit-in-reviews-impl-guide-20261118-1704-impl-report-20261118-1955.md","sha256":"4247fa31a6b21c69178c2094ca63f805213249f2c80999a5ae0acb954a636cb9"},{"bytes":36840,"path":"docs/audits/operator-findings-20261118-1704-convention-fit-in-reviews.md","sha256":"88841725d6a1b0f026bcd2e09c2c61c5f65ca2708636fd3b335c5d8b526a50dd"}],"toolkit_root":"/Users/botmateusz/workspaces/claude/claude-skills-overhead-cuts"},"schema":"direct-protected-admission-v2","verifier_resolved_effort":"high","verifier_resolved_model":"claude-opus-5-5"}
```

## Global checks

| Check | Outcome | Evidence |
|---|---|---|
| full regression | PASS | `python3 tools/concurrent_test_run.py` exit 0; tests 6028/6028; reused from `037fcbbaa4f687a4eb7a2fff41812c622830d5f0` under environment `/Users/botmateusz/workspaces/claude/claude-skills/.plumbrule/tmp.noindex/evidence/c30-next-20261116/records.noindex/c30-cf-w1/launch-verify/gate-environment.json` SHA-256 `63bb5bbc75ddc7b1db22daabaab13e93e16452226c522708303595f2677f8510` per gate-reuse (`full-gate-reuse-v3`, reusable true, no changed gate input, identity mismatches []; the one changed path, the implementation report, is receipted); the reused close-round log `…/c30-cf-w1/close-round/full-gate.log`, 11,842 B, SHA-256 `d635c0267d95a4560e01cff2831356d003ecb9a2195082e9b322acbc0afb1631`, re-hashed by this verifier, ends `Ran 6028 tests in 4168.3s across 124 modules (0 failed)` with an empty failing-records block |
| quality gates | PASS | `/bin/sh /Users/botmateusz/workspaces/claude/claude-skills/.plumbrule/tmp.noindex/evidence/c30-next-20261116/records.noindex/c30-cf-w1/close-round/quality-gates.sh` exit 0; stages 11/11; reused from `037fcbbaa4f687a4eb7a2fff41812c622830d5f0` under environment `/Users/botmateusz/workspaces/claude/claude-skills/.plumbrule/tmp.noindex/evidence/c30-next-20261116/records.noindex/c30-cf-w1/launch-verify/gate-environment.json` SHA-256 `63bb5bbc75ddc7b1db22daabaab13e93e16452226c522708303595f2677f8510` per gate-reuse (`full-gate-reuse-v3`, reusable true, identity mismatches []); the reused log `…/c30-cf-w1/close-round/quality-gate.log`, 7,757 B, SHA-256 `9fb3c85da5e59626412288c1b536501647fd9856fb5ed9f2a3ba6116dbb43483`, re-hashed by this verifier, 11 `EXIT=0` stages, ends `QUALITY GATES OK` |
| holistic audit | PASS | `## Holistic audit`; completed independent walk at `c0b041751f11637a435c6ad344499d6a08c88fa4` |

## Dashboard

| Metric | Value |
|--------|-------|
| Total cards | 4 |
| ✅ Implemented | 4 (100%) |
| ⚠️ Partial | 0 (0%) |
| ❌ Not implemented | 0 (0%) |
| 🔀 Differently than plan | 0 |
| 🗑️ No longer needed | 0 |
| Total DoD points | 32 |
| DoD points met | 32 (100%) |
| Tests required | 0 — no card adds or changes a test; each DoD names existing readers |
| Tests existing | 235 DoD-named reader and corpus-sweep tests |
| Tests passing | 235 / 235 |
| Falsifiability samples recorded | 4 of 4 walked cards (each a recorded zero) |
| Branch coverage (changed files) | N/A — the five changed files are Markdown; every published coverage floor met in the reused quality gates |
| Mutation score (changed files) | N/A — no mutation tool configured; the guide's condition-word and table counterfactuals each moved their reading |
| New findings (holistic audit) | 0 |

## Completion score: 100%

Calculate: (4 * 1.0 + 0 * 0.5) / (4 - 0) * 100 = 100

---

## Card verification

| Card | Outcome | Evidence |
|------|---------|----------|
| `docs/impl-guides/operator-findings-20261118-1704-convention-fit-in-reviews-impl-guide-20261118-1704.md#IMPL-1` | verified | `160a6b44` (two Scope files only) at `c0b04175`: the OP-01 reading prints the one extended paragraph and the subject-neutral opening, exit 0, control `[]` and `[]`; lead A `[]`; lead B prints the unchanged 2f subsection and the four verdict pairs; measured-cases rows byte-identical to the wave base; dropping `when` makes lead A print `['extended-code-review']` |
| `docs/impl-guides/operator-findings-20261118-1704-convention-fit-in-reviews-impl-guide-20261118-1704.md#IMPL-2` | verified | `c2f6d4c2` (one line) at `c0b04175`: the OP-02 reading prints the one `- **Convention fit**` line, exit 0, control `[]`; lead A omits `latest-changes-review`, and dropping `when` makes it list it; `CLAUDE.md pattern deviation` bullet unchanged |
| `docs/impl-guides/operator-findings-20261118-1704-convention-fit-in-reviews-impl-guide-20261118-1704.md#IMPL-3` | verified | `443dffa3` (one line) at `c0b04175`: the OP-03 reading prints the one 106-byte item `3.`, exit 0, control `[]`; lead C `19664`; lead D `0 files changed`; dropping `When` makes lead A list `redo-code-review`, lead C `19659` and lead D exit 1 |
| `docs/impl-guides/operator-findings-20261118-1704-convention-fit-in-reviews-impl-guide-20261118-1704.md#IMPL-4` | verified | `037fcbba` (two added lines) at `c0b04175`: the OP-04 reading prints area 6 with the one new bullet before the unchanged removal shape, exit 0; control `ValueError: substring not found`, exit 1; the two named reference-citation tests pass |

## Verification chain

- Report under test: `docs/impl-guides/operator-findings-20261118-1704-convention-fit-in-reviews-impl-guide-20261118-1704-impl-report-20261118-1955.md`
- Previous verification-chain head: `none`
- New head: `docs/impl-guides/operator-findings-20261118-1704-convention-fit-in-reviews-impl-guide-20261118-1704-verify-report-20261118-2020.md`
- Attempted set: `docs/impl-guides/operator-findings-20261118-1704-convention-fit-in-reviews-impl-guide-20261118-1704.md#IMPL-1`, `docs/impl-guides/operator-findings-20261118-1704-convention-fit-in-reviews-impl-guide-20261118-1704.md#IMPL-2`, `docs/impl-guides/operator-findings-20261118-1704-convention-fit-in-reviews-impl-guide-20261118-1704.md#IMPL-3`, `docs/impl-guides/operator-findings-20261118-1704-convention-fit-in-reviews-impl-guide-20261118-1704.md#IMPL-4`
- Re-measured set: `docs/impl-guides/operator-findings-20261118-1704-convention-fit-in-reviews-impl-guide-20261118-1704.md#IMPL-1`, `docs/impl-guides/operator-findings-20261118-1704-convention-fit-in-reviews-impl-guide-20261118-1704.md#IMPL-2`, `docs/impl-guides/operator-findings-20261118-1704-convention-fit-in-reviews-impl-guide-20261118-1704.md#IMPL-3`, `docs/impl-guides/operator-findings-20261118-1704-convention-fit-in-reviews-impl-guide-20261118-1704.md#IMPL-4`
- Cumulative verified set: `docs/impl-guides/operator-findings-20261118-1704-convention-fit-in-reviews-impl-guide-20261118-1704.md#IMPL-1`, `docs/impl-guides/operator-findings-20261118-1704-convention-fit-in-reviews-impl-guide-20261118-1704.md#IMPL-2`, `docs/impl-guides/operator-findings-20261118-1704-convention-fit-in-reviews-impl-guide-20261118-1704.md#IMPL-3`, `docs/impl-guides/operator-findings-20261118-1704-convention-fit-in-reviews-impl-guide-20261118-1704.md#IMPL-4`

---

## Probe results

| Probe | Card | Target | Payload (old → new) | Command | Verdict | Reddened (set difference) |
|-------|------|--------|----------------------|---------|---------|---------------------------|

## Falsifiability samples

| Card | `A` | Sampled | Mutation (old → new) | Reddened (set difference) | Restored |
|------|-----|---------|----------------------|---------------------------|----------|
| `docs/impl-guides/operator-findings-20261118-1704-convention-fit-in-reviews-impl-guide-20261118-1704.md#IMPL-1` | 0 | 0 — documentation-only card, no new or changed test assertion to mutate | — | — | — |
| `docs/impl-guides/operator-findings-20261118-1704-convention-fit-in-reviews-impl-guide-20261118-1704.md#IMPL-2` | 0 | 0 — documentation-only card, no new or changed test assertion to mutate | — | — | — |
| `docs/impl-guides/operator-findings-20261118-1704-convention-fit-in-reviews-impl-guide-20261118-1704.md#IMPL-3` | 0 | 0 — documentation-only card, no new or changed test assertion to mutate | — | — | — |
| `docs/impl-guides/operator-findings-20261118-1704-convention-fit-in-reviews-impl-guide-20261118-1704.md#IMPL-4` | 0 | 0 — documentation-only card, no new or changed test assertion to mutate | — | — | — |

## Effect readings

| Finding | Read how | Value now | Measured commit |
|---------|----------|-----------|-----------------|
| `docs/audits/operator-findings-20261118-1704-convention-fit-in-reviews.md#OP-01` | the source row's Read how, verbatim: the `python3 -c` command that splits `extended-code-review/SKILL.md` and `references/convention-fit.md` on blank lines and prints the paragraphs citing the reference and those opening `Read this file only when` | the one `**Convention fit:** when the project holds code, C1's brief also carries` paragraph, then the one `Read this file only when a step that cites it applies.` opening; exit 0, from the verifier's clone `clone` of the verified commit | `c0b041751f11637a435c6ad344499d6a08c88fa4` |
| `docs/audits/operator-findings-20261118-1704-convention-fit-in-reviews.md#OP-02` | the source row's Read how, verbatim: the `python3 -c` command that prints the Step 5 lines of `latest-changes-review/SKILL.md` opening `- **Convention` | the one `- **Convention fit** — when the diff adds code, check that code per` line; exit 0 | `c0b041751f11637a435c6ad344499d6a08c88fa4` |
| `docs/audits/operator-findings-20261118-1704-convention-fit-in-reviews.md#OP-03` | the source row's Read how, verbatim: the `python3 -c` command that prints the Step 2 lines of `redo-code-review/SKILL.md` whose first three characters are `3. ` | the one `3. When code exists, C1's brief carries` item; exit 0 | `c0b041751f11637a435c6ad344499d6a08c88fa4` |
| `docs/audits/operator-findings-20261118-1704-convention-fit-in-reviews.md#OP-04` | the source row's Read how, verbatim: the `python3 -c` command that prints `references/pragmatic-review-areas.md` area 6 with `repr` | area 6 with the one `A value, helper or mechanism restated beside existing code or a declared dependency` bullet before the unchanged removal shape; exit 0 | `c0b041751f11637a435c6ad344499d6a08c88fa4` |

---

## Per-card verification

Every reading below ran verbatim through `zsh` from the verifier's `git clone --shared` checkout `clone` of `c0b041751f11637a435c6ad344499d6a08c88fa4`, under the published gate's interpreter (`PYTHONPATH=/Users/botmateusz/.claude/skills-runtime/lib/python3.14/site-packages`, `VIRTUAL_ENV` unset); the counterfactuals ran in a second clone `mut`, each restored. The expected values were taken from the source report's Requested outcome and the guide's DoD before the delivered bytes were read.

### IMPL-1 — references/convention-fit.md becomes one shared check, and the extended review applies it to the whole project ✅

**Status:** the reference is subject-neutral and the extended review hands C1 the check with the whole project as its subject, behind a condition word.

**DoD checklist:**
- [x] OP-01 reading — prints `["**Convention fit:** when the project holds code, C1's brief also carries\n`references/convention-fit.md`, with the whole project as its subject."]` and `["Read this file only when a step that cites it applies. That step keeps its subject, which is one\nattempted card's new code, a diff's added code or the whole tree, and records each miss as its own\nfinding; this file owns the inputs, the three checks, the recording and the measured cases."]`, exit 0; the opening names no single reader; its control (`merge-reviews/SKILL.md`, `references/repo-inventory.md`) prints `[]` and `[]`, exit 0. With the wave base's reference restored in `mut`, the second value reverts to the 2f-only opening.
- [x] Lead A prints `[]` at the result commit.
- [x] Lead B prints `'#### 2f. Convention fit\n- When an attempted card adds code: conventions, existing code and declared libraries, per `references/convention-fit.md`; each miss an `IV-nn` naming the card.\n'` and `[('Restated enum value', 'IV-nn'), ('Rebuilt framework component', 'IV-nn'), ('Missing role suffix', 'IV-nn'), ('Reuse control', 'none')]`, exit 0; changing the control row's verdict cell to `IV-nn` in `mut` moves its last pair to `('Reuse control', 'IV-nn')`.
- [x] Step 1's bullets — `references/convention-fit.md:3-5` the subject-neutral opening; `:9-16` the inputs (`CLAUDE.md` or `AGENTS.md` and their imports, the inventory, every manifest and lock file, a card's `Reuse:` line); `:19-31` the three named checks over the subject, outside-module first, check 2 with the Rule of Three sentence; `:35-47` the recording (one finding of the citing skill, `IV-nn`/`LCR-nn`/`CR-nn`, located at the symbol with a `path:line` fix, one finding per symbol, one per kind of miss per module for a whole tree, an existing duplication finding cited, `impl-verify`'s per-card rules kept, `pragmatic-review` checks 2 and 3 as removal candidates); the measured-cases table lines are byte-identical to `a1d50a8e` (`cmp` exit 0) and the sentence under it says `IV-nn` stands for a review's own finding.
- [x] `160a6b44` changes `extended-code-review/SKILL.md` only by the 3-line paragraph between the ponytail and pragmatic paragraphs (`extended-code-review/SKILL.md:66-67`).
- [x] `python3 tools/skill_payload_budget.py` exit 0, `extended-code-review 14107 B ok`.
- [x] The named readers pass — in the one 235-test invocation, `Ran 235 tests in 29.051s`, `OK`.
- [x] The declared corpus sweeps the plan lists pass in the same invocation.
- [x] Existing tests and the quality gates pass at the round's result commit — the reused close-round runs (`## Global checks`).
- [x] Production effect — the OP-01 Read how, verbatim from a clean clone of the verified commit, prints those two values with exit 0, and leads A and B print theirs.

**Tests:** no test added or required; 235 named readers and sweeps pass. **Edge cases:** ✅ dropping `when` from the extended paragraph makes lead A print `['extended-code-review']`; ✅ a measured-cases verdict cell change moves lead B; ✅ 2f untouched (`git diff --quiet a1d50a8e HEAD -- impl-verify/SKILL.md` exit 0); ✅ the base opening reproduces the base value; the consumer judgment stays the closing outcome's observation (A-01).

**Architecture:** ✅ C1 is the canonical split's cluster (`references/review-areas.md:9`), and the citation follows the conditional on-demand pattern the guide's New Patterns names.

**Convention fit:** ✅ — the card adds instruction text, not code; the citation reuses the existing reference (`git grep -n 'references/convention-fit.md'` → hit) and C1 (`grep -n 'C1. covers areas 1-4' references/review-areas.md` → hit); no check list is restated.

### IMPL-2 — the latest-changes review checks a diff's added code for convention fit against the whole repository ✅

**Status:** Step 5's module-local "Convention drift" bullet is replaced by a conditional convention-fit bullet over the diff's added code against the whole repository.

**DoD checklist:**
- [x] OP-02 reading prints `['- **Convention fit** — when the diff adds code, check that code per `references/convention-fit.md` against the whole repository, never the changed file alone']`, exit 0; control over `redo-code-review/SKILL.md` prints `[]`, exit 0.
- [x] Lead A omits `latest-changes-review`; dropping `when` in `mut` makes it print `['latest-changes-review']`.
- [x] `c2f6d4c2` changes `latest-changes-review/SKILL.md:170` only (1 insertion, 1 deletion); the `CLAUDE.md pattern deviation` bullet at `:171` is unchanged.
- [x] `skill_payload_budget.py` exit 0, `latest-changes-review 14431 B ok`.
- [x] The named readers pass in the 235-test invocation.
- [x] The corpus sweeps pass in the same invocation.
- [x] Existing tests and quality gates pass — the reused runs.
- [x] Production effect — the OP-02 Read how, verbatim, prints that one line with exit 0.

**Tests:** none added; `ContextCostTests.test_latest_changes_counts_its_unconditional_review_areas_read` is in the passing set. **Edge cases:** ✅ condition word load-bearing (measured); ✅ the pattern-deviation bullet still prints in Step 5 and the reading's filter does not match it; ✅ a deletion-only diff adds no code, so the condition does not hold.

**Architecture:** ✅ the change sits in Step 5's diff-specific list, the only home the source named.

**Convention fit:** ✅ — instruction text only; it reuses the shared reference and keeps the skill's `LCR-nn` class (`latest-changes-review/SKILL.md:178`).

### IMPL-3 — the fresh redo audit applies the convention-fit check to the whole tree, byte for byte in place of its CLAUDE.md-only line ✅

**Status:** Step 2 item 3 is replaced by a 106-byte conditional line handing C1 the check with the whole tree as its subject; the file stays 19,664 B.

**DoD checklist:**
- [x] OP-03 reading prints `["3. When code exists, C1's brief carries `references/convention-fit.md` with the whole tree as its subject."]`, exit 0; control over `latest-changes-review/SKILL.md` prints `[]`, exit 0.
- [x] Lead C prints `19664`.
- [x] Lead A omits `redo-code-review`; dropping `When` in `mut` makes it print `['redo-code-review']`, lead C `19659`, and lead D exit 1 with `review.measured_max_bytes: recorded 193298, live 196975`.
- [x] `443dffa3` changes `redo-code-review/SKILL.md:63` only.
- [x] The named readers pass in the 235-test invocation (including `RedoFreshFirstTests`, `ContextRemeasureWriterTests`, the goal-loop, routing, dispatch and context-rerecord tests the DoD names).
- [x] The corpus sweeps pass in the same invocation.
- [x] Existing tests and quality gates pass — the reused runs; lead D prints `context budget: check OK; 0 files changed`, exit 0.
- [x] Production effect — the OP-03 Read how, verbatim, prints that line with exit 0 and lead C prints `19664`.

**Tests:** none added. **Edge cases:** ✅ the line is exactly 106 B (the file length is unchanged); ✅ without the condition word the reference joins redo's mandatory path and lead D refuses; the protected synthesis judgment of a real delta audit is the closing outcome's observation (A-01). Item 3's `CLAUDE.md`-only evaluation is subsumed by the shared reference's check 1, whose inputs include `CLAUDE.md` (`references/convention-fit.md:10-11`), and item 2 still extracts the documented conventions the delta taxonomy's `ADOPTED` status reads.

**Architecture:** ✅ C1 is the canonical cluster redo's planner already populates (`redo-code-review/SKILL.md:88`).

**Convention fit:** ✅ — instruction text only; it reuses the shared reference and the canonical cluster name.

### IMPL-4 — the subtractive review's area 6 names a value or mechanism restated beside existing code or a declared dependency ✅

**Status:** area 6 gains one two-line bullet before its unchanged removal shape.

**DoD checklist:**
- [x] OP-04 reading prints area 6 with the four original lines unchanged and the one new bullet `- A value, helper or mechanism restated beside existing code or a declared dependency that does the job;\n  when checks 2 and 3 of `references/convention-fit.md` find one, the existing one is the survivor` before `- **Removal shape:**`, exit 0; control over `references/repo-inventory.md` prints `ValueError: substring not found`, exit 1.
- [x] `037fcbba` changes `references/pragmatic-review-areas.md:80-81` only, 2 insertions.
- [x] `ContextCostTests`, `ReferenceClassificationPinTests`, `test_every_reference_citation_inside_a_reference_resolves` and `test_all_literal_markdown_references_exist` pass in the 235-test invocation.
- [x] The corpus sweeps pass in the same invocation.
- [x] Existing tests and quality gates pass — the reused runs.
- [x] Production effect — the OP-04 Read how, verbatim, prints that area with exit 0.

**Tests:** none added. **Edge cases:** ✅ the cited reference exists, so the citation test passes; ✅ the survivor is the existing symbol or dependency and the removal shape is byte-identical; the reviewer's judgment on a consumer's manifests stays the closing outcome's observation (A-01). Dropping `when` here leaves lead A at `[]`; the guide owes no lead A for this card.

**Architecture:** ✅ the bullet lives in the canonical checklist `pragmatic-review/SKILL.md` reads; the shared reference's recording keeps `pragmatic-review` to checks 2 and 3, consistent with the bullet.

**Convention fit:** ✅ — instruction text only; it reuses area 6's removal shape and the shared reference.

---

## Holistic audit

### Consistency across cards — ✅
The four citations agree with the reference's recording rule: `CR-nn` for the extended and redo audits (both use `CR-nn`, `redo-code-review/SKILL.md:16`), `LCR-nn` for latest-changes, `CR-nn` removal candidates restricted to checks 2 and 3 for the subtractive review. Each citation carries a condition word, and lead A prints `[]`, so the reference is on no mandatory path. `git grep` of `references/convention-fit.md` outside `docs/` lists exactly `impl-verify/SKILL.md`, the three review skills and `references/pragmatic-review-areas.md`. No card restates another's text; no duplication of repository code was introduced. The retained `CLAUDE.md pattern deviation` bullet in latest-changes overlaps check 1 by subject, but the guide keeps it on purpose because it fills that skill's `## Pattern Deviations` table, and the shared reference says an existing finding is cited rather than repeated.

### Regressions — ✅
Full regression and quality gates reused under gate-reuse v3 at `037fcbba` (`## Global checks`); between `037fcbba` and the verified `c0b04175` the only change is the receipted implementation report. The guide's leave-alone list is byte-identical to the wave base (`git diff --quiet` exit 0). `context_budget_rerecord.py check` reads `0 files changed`; `skill_payload_budget.py` exits 0.

### Missed aspects — ✅
All four source findings are carded and their requested outcomes are present, including C-02 (one shared check), C-03 (redo byte-neutral, `references/review-areas.md` unchanged) and C-06 (the Rule of Three sentence). Every candidate under the source's `## Considered and excluded` remains unchanged, as the guide states.

### Implementation cleanliness — ✅
No debug text, TODO or commented-out content; `git diff --check a1d50a8e 037fcbba` prints nothing. One new Inputs line in `references/convention-fit.md:9` runs past the file's otherwise 100-column wrap; it is cosmetic, read by no reader, and owes no finding.

### Quality metrics — ✅
No changed file is Python, so branch coverage and mutation on changed files are N/A; the reused quality gates read every published floor met (finding_guard 94%, tools 88%, scratch_workspace 88%, phase contract 89%, learning guard 98%).

### Security & performance of new code — ✅
No executable code, input or loop is added. The only cost effect is context bytes: `extended-code-review` 14,107 B, `latest-changes-review` 14,431 B, `redo-code-review` 19,664 B unchanged, and the `review` family maximum stays 193,298 B.

---

## Findings (sorted by severity)

None — this verification emits no target `IV-nn`, and no earlier IV is carried.

## Expected effects

None — no finding is emitted.

## Diff review evidence

```json
{"comment_decisions":[],"judgments":[{"decision":"pass","evidence":"Verifier derived the requirement from OP-01..OP-04 before reading the diff: each code review must hand the existing references/convention-fit.md check its own subject (whole project, diff's added code, whole tree, area 6 survivor) behind a condition word so the reference stays off every mandatory path, while impl-verify 2f and the four measured-case verdicts stay unchanged. At c0b04175 the four source readings print the planned values, their negative controls print [] / [] / [] / ValueError exit 1, lead A prints [], lead B prints 2f and the four verdict pairs unchanged, lead C 19664, lead D 0 files changed; removing the condition word in a scratch clone makes lead A list extended-code-review, latest-changes-review or redo-code-review respectively.","rule":"Think Before Coding","subject":"references/convention-fit.md and the four citing lines in extended-code-review/SKILL.md, latest-changes-review/SKILL.md, redo-code-review/SKILL.md and references/pragmatic-review-areas.md"},{"decision":"pass","evidence":"No module, tool, test or state is added; the reference is reworded in place and the measured-cases table rows are byte-identical to the wave base (cmp of the table lines exits 0). The citing skills add one 3-line paragraph, replace one bullet, replace one 106-byte numbered item and add one two-line bullet; the product diff a1d50a8e..037fcbba is +34 -23 over five files.","rule":"Simplicity First","subject":"references/convention-fit.md rewrite and the four citing lines"},{"decision":"pass","evidence":"git diff --name-only a1d50a8e 037fcbba is exactly the five Scope files; git diff --quiet a1d50a8e HEAD -- impl-verify/SKILL.md references/review-areas.md pragmatic-review/SKILL.md CLAUDE.md tests tools version.txt CHANGELOG.md references/worker-execution-protocol.md exits 0; each per-card commit touches only its own Scope files (160a6b44 two files, c2f6d4c2/443dffa3 one line each, 037fcbba two added lines); git diff --check is empty.","rule":"Surgical Changes","subject":"extended-code-review/SKILL.md, latest-changes-review/SKILL.md, redo-code-review/SKILL.md, references/convention-fit.md and references/pragmatic-review-areas.md against the four cards' Scope"},{"decision":"pass","evidence":"Each card's DoD ends in its finding's executable reading; the verifier ran all four verbatim in its own clone at c0b04175 with exit 0 and the DoD values, the guide's test-scenario counterfactuals in a separate scratch clone (each restored, status 0 lines), the 235 DoD-named reader and corpus-sweep tests (Ran 235, OK) and skill_payload_budget.py (exit 0); gate-reuse v3 admitted the close-round full regression and quality gates at 037fcbba for both gates.","rule":"Goal-Driven Execution","subject":"the four source readings over extended-code-review/SKILL.md, latest-changes-review/SKILL.md, redo-code-review/SKILL.md and references/pragmatic-review-areas.md, leads A-D and the named readers"}],"measurement":{"base":"a1d50a8e8b7985fa1ecd4f9a99a06a964f8d34f2","changed_paths":[{"base":null,"head":{"blob_oid":"339a446c68d506d533070c1237792d00b6353b77","bytes":73946,"sha256":"4247fa31a6b21c69178c2094ca63f805213249f2c80999a5ae0acb954a636cb9"},"old_path":null,"path":"docs/impl-guides/operator-findings-20261118-1704-convention-fit-in-reviews-impl-guide-20261118-1704-impl-report-20261118-1955.md","status":"A"},{"base":{"blob_oid":"2c44f9908ec3597aad2c410831d18be1e3c3bd9a","bytes":13962,"sha256":"d5bd540553307ae4e2a891dda38221328972f1eea75e2735d22c5d6ce13cf10e"},"head":{"blob_oid":"5e717c611722bf31a2b16a179d2978dab06f5f63","bytes":14107,"sha256":"e103a5dae21ad09585fc423477d9f715cfbfe06291450b82f9d668da1a43bd1f"},"old_path":"extended-code-review/SKILL.md","path":"extended-code-review/SKILL.md","status":"M"},{"base":{"blob_oid":"54df1e7c9a69fcb1522e0748b015fb92f248ea71","bytes":14351,"sha256":"3bb9c85ae9561b9d7c3f3c5947eb430df6b4ee844f0aeb345fffff067cc9ae10"},"head":{"blob_oid":"00360db15389775a9c8f1845e3f13991a2d46c87","bytes":14431,"sha256":"f5de46daab04f13b803f05cfc1b80dcc55f628b931c729f543260c6685f57815"},"old_path":"latest-changes-review/SKILL.md","path":"latest-changes-review/SKILL.md","status":"M"},{"base":{"blob_oid":"505744343ad7e4ea450b5f105d79b6483fe8c746","bytes":19664,"sha256":"5f33721ef7ee4b95960d1d7fe50835c22e8e93535625f51e80ba7d74d737b590"},"head":{"blob_oid":"7eedc61063f0aa0eeec9d28a19532f39aef36d71","bytes":19664,"sha256":"a173024518ac74112d3376d259f6a5049442f73093ebd5ba01b0a26af4f8763d"},"old_path":"redo-code-review/SKILL.md","path":"redo-code-review/SKILL.md","status":"M"},{"base":{"blob_oid":"6b7af7d18cfb9719b285f809f32ab2c7ad7f0278","bytes":3017,"sha256":"e8787e50b56e1790a31bfd918e5f8e6011110c70797745b5dd50cb09ac3db2eb"},"head":{"blob_oid":"3ce7c8b1bdf6cd2d0e7a012f45789912090cb568","bytes":3682,"sha256":"9d01bcafd2aef034a1258f734789704a9050a9ea1f16d2fcbe5dfb061aee5425"},"old_path":"references/convention-fit.md","path":"references/convention-fit.md","status":"M"},{"base":{"blob_oid":"f083a486119c2efea5040c884cb01b16e5bb377f","bytes":6158,"sha256":"2a043bcd2b8e0609641a339788bf8fcd741b0aecddd30c06c2b967e9fdd6ce6e"},"head":{"blob_oid":"1a9bfeb7b737f0db271de7aa838347c9c9135e4a","bytes":6362,"sha256":"259020b506a13bfae5afe11c6ee0e29492f9529a6b1f0e1ec34a799d67d9fa04"},"old_path":"references/pragmatic-review-areas.md","path":"references/pragmatic-review-areas.md","status":"M"}],"changed_source":[],"head":"c0b041751f11637a435c6ad344499d6a08c88fa4","repository_distribution":{"longest_comment_block":{"count":195,"max":142,"median":"3/1","p90":17},"ratio":{"count":195,"max":"170/161","median":"119/8222","p90":"47/582"}},"schema":"review-diff-measurement-v1"},"schema":"review-evidence-v1"}
```

## Recommendation

Probe results: none owed and none run (every card is documentation-only, `A = 0`). Card outcomes: IMPL-1 to IMPL-4 `verified`. No target IV is emitted or open on this chain. Product effect: each skill now carries the citation its finding asked for, read verbatim at the verified commit; whether a reviewer reaches convention-fit rows on real consumer code is the closing outcome's observation (the source's A-01), not established here.

- ✅ **Implementation complete** — cumulative closure covers every target card, no target IV is open, and all global checks are green.

## Handoff
- Source: `docs/impl-guides/operator-findings-20261118-1704-convention-fit-in-reviews-impl-guide-20261118-1704.md`, `docs/impl-guides/operator-findings-20261118-1704-convention-fit-in-reviews-impl-guide-20261118-1704-impl-report-20261118-1955.md`, `none`
- Scope: `docs/impl-guides/operator-findings-20261118-1704-convention-fit-in-reviews-impl-guide-20261118-1704.md#IMPL-1`, `docs/impl-guides/operator-findings-20261118-1704-convention-fit-in-reviews-impl-guide-20261118-1704.md#IMPL-2`, `docs/impl-guides/operator-findings-20261118-1704-convention-fit-in-reviews-impl-guide-20261118-1704.md#IMPL-3`, `docs/impl-guides/operator-findings-20261118-1704-convention-fit-in-reviews-impl-guide-20261118-1704.md#IMPL-4`
- State: `verified`
- Evidence: `c0b041751f11637a435c6ad344499d6a08c88fa4` and `python3 tools/concurrent_test_run.py` (reused from `037fcbba`, `Ran 6028 tests in 4168.3s across 124 modules (0 failed)`)
- Next: `none`
