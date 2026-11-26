# Implementation Verification Report

**Delivery round:** 2 of 5
**Source:** `docs/impl-guides/operator-findings-20261126-0005-guardian-mode-impl-guide-20261126-0049.md`, `docs/impl-guides/operator-findings-20261126-0005-guardian-mode-impl-guide-20261126-0049-impl-report-20261126-1650.md`, `docs/impl-guides/operator-findings-20261126-0005-guardian-mode-impl-guide-20261126-0049-verify-report-20261126-0425.md`

## Verification moment
- **Date:** 2026-11-26 17:17:58
- **Branch:** detached HEAD in the dedicated clean verifier checkout `/Users/botmateusz/workspaces/claude/claude-skills/.plumbrule/tmp.noindex/evidence/c30-next-20261116/verify-target-gm-r2` (the toolkit branch `claude/delivery-overhead-cuts-20261013` at the same commit)
- **Commit:** `bde1d571b06ca0c429671befe0c040071882a4ec` — docs: report the 16.12.28 package implementation attempt 2 (review-cycle guardian mode repair; IMPL-2..IMPL-4)
- **Impl guide:** docs/impl-guides/operator-findings-20261126-0005-guardian-mode-impl-guide-20261126-0049.md
- **Implementation report:** docs/impl-guides/operator-findings-20261126-0005-guardian-mode-impl-guide-20261126-0049-impl-report-20261126-1650.md
- **Goal doc:** docs/impl-guides/operator-findings-20261126-0005-guardian-mode-impl-guide-20261126-0049-goal.md
- **First guide:** docs/impl-guides/operator-findings-20261126-0005-guardian-mode-impl-guide-20261126-0049.md
- **Parent cycle:** docs/impl-guides/review-cycle-direct-change-20261126-0049.md
- **Severity floor:** low
- **Start profile:** default
- **Previous verification-chain head:** docs/impl-guides/operator-findings-20261126-0005-guardian-mode-impl-guide-20261126-0049-verify-report-20261126-0425.md
- **Attempted cards:** `docs/impl-guides/operator-findings-20261126-0005-guardian-mode-impl-guide-20261126-0049.md#IMPL-2`, `docs/impl-guides/operator-findings-20261126-0005-guardian-mode-impl-guide-20261126-0049.md#IMPL-3`, `docs/impl-guides/operator-findings-20261126-0005-guardian-mode-impl-guide-20261126-0049.md#IMPL-4`
- **Source reports:** `docs/audits/operator-findings-20261126-0005-guardian-mode.md`
- **Reviewer:** Claude (impl-verify skill)
- **Toolkit version:** 16.12.27
- **Reasoning tier applied:** verifier `standard` (required `standard`), start profile `promoted`, `claude-opus-5-5` at `high` through the Workflow `agent()` launch (`model: opus`, `effort: high`); final implementing rung from the implementation report: Agent 1 (IMPL-2 to IMPL-4) `standard/default`, delegated Codex gpt-6-luna at max under the executor act X-10
- **Protected admission:** `resolved_model=claude-opus-5-5`; `resolved_effort=high`; `expected_base=bde1d571b06ca0c429671befe0c040071882a4ec`; `no_history_run_id=ab0a032fabf349748`; `execution_owner=verifier:566c8cfc908b94f2ebe6163ea9eda291`; `verdict_owner=verdict:566c8cfc908b94f2ebe6163ea9eda291`
- **Round evidence collection:** the launch's own `/opt/homebrew/opt/python@3.14/bin/python3.14 /Users/botmateusz/workspaces/claude/claude-skills-overhead-cuts/tools/round_evidence.py collect --root /Users/botmateusz/workspaces/claude/claude-skills-overhead-cuts --guide docs/impl-guides/operator-findings-20261126-0005-guardian-mode-impl-guide-20261126-0049.md --wave 1 --admitted-head bde1d571b06ca0c429671befe0c040071882a4ec --capture /Users/botmateusz/workspaces/claude/claude-skills/.plumbrule/tmp.noindex/evidence/c30-next-20261116/records.noindex/c30-gm-r2-w1/launch-verify/capture-integration-final.json --integration-only --cards IMPL-2,IMPL-3,IMPL-4 --verification docs/impl-guides/operator-findings-20261126-0005-guardian-mode-impl-guide-20261126-0049-verify-report-20261126-0425.md`, exit 0 (`steps.json` step `collect`, status ok), admitted head `bde1d571b06ca0c429671befe0c040071882a4ec`; merged with the wave collection `records.noindex/c30-gm-r2-w1/collect.json` (3 writers admitted); `admitted-state --probe` exit 0 and `launch_preconditions.py` exit 0 before launch, preflight `ready`; the verifier's own `round_evidence.py admitted-state` over both collections (`--cards IMPL-2,IMPL-3,IMPL-4`, runtime and orchestrator runtime `claude-code`, native record `agent-ab0a032fabf349748.jsonl`) exit 0, and `protected_runtime_record.py --dispatch-calls … --launch-context …` produced the record below, which `--validate --root <target>` reads `valid`
- **Routing receipt:** source `docs/audits/operator-findings-20261126-0005-guardian-mode.md#OP-02` to `#OP-04` (attempted) beside `#OP-01` (IMPL-1, re-measured); open set: IMPL-2, IMPL-3 and IMPL-4 dirty from the previous head, no open target IV; route `independent verification`, authority `final`, capability: Workflow `agent(prompt, {label, phase, model, effort})` with `model: opus`, `effort: high`, resolving to `claude-opus-5-5` at `high`; protected payload 35,616 B, SHA-256 `be9ccd520db3e9fb1805ef45d8e79e560382ed2e7196e45c1236b7404028dc24`, recomputed with `wc -c` and `shasum -a 256` and equal; protocol digest `4a34015a9898c71a2edcefb117141fbd99af535db8b065974a6a992a578a8e59` recomputed from the resolved toolkit and equal; the three source-tuple originals re-hashed at the target and equal; rung standard/promoted; expected base and started HEAD `bde1d571b06ca0c429671befe0c040071882a4ec`; workspace: the dedicated clean checkout `verify-target-gm-r2`, read-only for this verifier, with readings, gates and tests in the verifier's own `git clone --shared` clones under `launch-verify/verifier/` (`read` and `clone` at the verified commit, `base` at the attempt base `494c14f7`, `plan` at the planning base `f8b7cb41`); execution owner `verifier:566c8cfc908b94f2ebe6163ea9eda291`, verdict owner `verdict:566c8cfc908b94f2ebe6163ea9eda291`; no fallback and no escalation. One retry: the verifier's first full-gate launch was a shell `&` job left reparented to pid 1 when its tool call returned, so the verifier stopped its whole process tree about one minute in (no result read), cleaned the clone (`git clean -xfd`, `git status --porcelain --ignored` 0 lines) and relaunched it inside its own session. This verifier started no guardian, `tmux` session, `codex queue` or `SendMessage`
- **Cost vector:** tokens: runtime-only, `unavailable`; spend: `unavailable`; wall clock (UTC): admission 15:52:05Z; admitted state, record and `valid` about 15:53Z; the three originals and the chain head read about 15:53Z to 15:56Z; the live-acceptance records, both Claude transcripts and the Codex rollouts read about 15:56Z to 16:10Z; aborted gate launch 15:58:18Z to about 15:59Z; full regression 15:59:11Z to 16:16:38Z; quality gates about 16:17Z; readings at three commits, the seven Codex homes, the P1 scratch measurement, review evidence, snapshot and audit between them; draft and preflight from about 16:18Z. Coordination: one verifier launch, no sub-agent, no managed-probe owner, one gate retry. Prompt/context bytes: the dispatch payload 35,616 B and the three source-tuple originals 244,895 B (118,819 + 72,570 + 53,506), plus the 50,786 B chain head. No runtime cost receipt is embedded, because token and spend values were not reported by the runtime for this attempt
- **Managed-probe capacity evidence:** not applicable — no `run-probes` owner was allocated: all four cards are documentation-only and add or change no test assertion (`A = 0` each, `## Falsifiability samples`), so no mutation was owed. Their observables were falsified by the readings' negative controls, the attempt-base and planning-base values and the seven synthetic Codex homes
- **Managed-probe owner closeout:** not applicable — no managed-probe owner was allocated, so `verifier:566c8cfc908b94f2ebe6163ea9eda291` holds no lease to close
- **Source-integrity evidence:** the target checkout `verify-target-gm-r2` read at admission (`git status --short` 0 lines, HEAD `bde1d571b06ca0c429671befe0c040071882a4ec`), then snapshot before the readings and gates and again after them, identical (`diff` exit 0): status=0, tracked_bytes=83909411, untracked=0, index_sha=7270604e88466809, head=bde1d571b06ca0c429671befe0c040071882a4ec, config_sha=e4d77cade1b63579, refs_sha=7ea81a0d8779ea8d, worktrees=1, admin_sha=e1111c917204ff83. `index_sha` is SHA-256 over `git ls-files -s`, `config_sha` over `git config --local --list`, `refs_sha` over every ref and its object, and `admin_sha` over the Git administration files outside objects, logs and the index. Readings and gates ran with `PYTHONDONTWRITEBYTECODE=1` in the verifier's own shared clones, which stayed clean (`git status --porcelain` 0 lines after each)
- **Final post-join global audit:** `python3 /Users/botmateusz/workspaces/claude/claude-skills-overhead-cuts/references/scratch_workspace.py audit --repo /Users/botmateusz/workspaces/claude/claude-skills/.plumbrule/tmp.noindex/evidence/c30-next-20261116/verify-target-gm-r2 --assert-clean --json` exit 0: managed_path_count 0, managed_registered_count 0, logical_bytes 0, allocated_bytes 0, duplicate_owners [], common_directories [], private_object_stores [], registry_path_divergence [], violations []

## Protected independent admission

```json
{"admission_started_at":"2026-11-26T15:52:05.780Z","admitted_writer_rows":[{"final_head":"0d431dd99572f54e0476942d44e1604aa58205ed","joined_at":"2026-11-26T04:14:41.088306+00:00","owner":"01a215f6-9c35-70d0-b86b-438091951d7c","terminal_receipt":{"actual_changed_paths":["references/guardian-mode.md"],"cards":["IMPL-2","IMPL-3","IMPL-4"],"collector_status":"normal","expected_base":"494c14f7d17b060d46aa1c66b65cf7427c2f60bc","final_head":"0d431dd99572f54e0476942d44e1604aa58205ed","owner":"01a215f6-9c35-70d0-b86b-438091951d7c","schema":"worker-terminal-receipt-v1","terminal_state":"complete","workspace_closeout":"clean"},"terminal_state":"complete","workspace_closeout":"clean"},{"final_head":"bde1d571b06ca0c429671befe0c040071882a4ec","joined_at":"2026-11-26T15:51:40.295842+00:00","owner":"orchestrator:integration-final-bde1d571b06c","terminal_receipt":{"actual_changed_paths":["docs/impl-guides/operator-findings-20261126-0005-guardian-mode-impl-guide-20261126-0049-impl-report-20261126-1650.md"],"cards":[],"collector_status":"normal","expected_base":"0497ea382a8ec468b1ec2f2ac64cd3dec9913785","final_head":"bde1d571b06ca0c429671befe0c040071882a4ec","owner":"orchestrator:integration-final-bde1d571b06c","schema":"worker-terminal-receipt-v1","terminal_state":"complete","workspace_closeout":"clean"},"terminal_state":"complete","workspace_closeout":"clean"},{"final_head":"0497ea382a8ec468b1ec2f2ac64cd3dec9913785","joined_at":"2026-11-26T04:14:42.727680+00:00","owner":"orchestrator:integration-w1-0497ea382a8e","terminal_receipt":{"actual_changed_paths":["references/guardian-mode.md"],"cards":[],"collector_status":"normal","expected_base":"494c14f7d17b060d46aa1c66b65cf7427c2f60bc","final_head":"0497ea382a8ec468b1ec2f2ac64cd3dec9913785","owner":"orchestrator:integration-w1-0497ea382a8e","schema":"worker-terminal-receipt-v1","terminal_state":"complete","workspace_closeout":"clean"},"terminal_state":"complete","workspace_closeout":"clean"}],"direct_launch_receipt":{"accepted_effort":"high","accepted_model":"claude-opus-5-5","admitted_writer_owners":["01a215f6-9c35-70d0-b86b-438091951d7c","orchestrator:integration-final-bde1d571b06c","orchestrator:integration-w1-0497ea382a8e"],"execution_owner":"verifier:566c8cfc908b94f2ebe6163ea9eda291","expected_base":"bde1d571b06ca0c429671befe0c040071882a4ec","issued_at":"2026-11-26T15:52:05.780Z","no_history_run_id":"ab0a032fabf349748","verdict_owner":"verdict:566c8cfc908b94f2ebe6163ea9eda291"},"dispatch_payload_binding":{"envelope_sha256":"d83f09171d08dfbf3ce55533686853cd6fb908a81bcece2e805bd04ddb87e290","expected_base":"bde1d571b06ca0c429671befe0c040071882a4ec","instruction_sha256":"1cd49a15992bd45243169156c9aaab7d894ef012decaf77b2f6266ba8e590212","native_message":"opaque","payload_bytes":35616,"payload_encoding":"plaintext-utf8","payload_sha256":"be9ccd520db3e9fb1805ef45d8e79e560382ed2e7196e45c1236b7404028dc24","protocol_sha256":"4a34015a9898c71a2edcefb117141fbd99af535db8b065974a6a992a578a8e59","schema":"protected-payload-binding-v1","source_tuple":[{"bytes":118819,"path":"docs/impl-guides/operator-findings-20261126-0005-guardian-mode-impl-guide-20261126-0049.md","sha256":"81820b6971d1fc7296ac4a85200f01878de222b07649fdcc923c5c1b608cfacc"},{"bytes":72570,"path":"docs/impl-guides/operator-findings-20261126-0005-guardian-mode-impl-guide-20261126-0049-impl-report-20261126-1650.md","sha256":"1bcb02032eeb819b6a56310d2bd753bfc4aa3970f2078a6209a4a2976721e882"},{"bytes":53506,"path":"docs/audits/operator-findings-20261126-0005-guardian-mode.md","sha256":"0b96bc9fe2d4ea19b253c597567968e57f5577853026ec7762914da467301e20"}],"toolkit_root":"/Users/botmateusz/workspaces/claude/claude-skills-overhead-cuts"},"schema":"direct-protected-admission-v2","verifier_resolved_effort":"high","verifier_resolved_model":"claude-opus-5-5"}
```

## Global checks

| Check | Outcome | Evidence |
|---|---|---|
| full regression | PASS | `python3 tools/concurrent_test_run.py` exit 0; tests 6051/6051; `bde1d571b06ca0c429671befe0c040071882a4ec`, run by this verifier through `round_evidence.py gate-run` in its clean clone on mac-mini-bot under the host gate lock, 15:59:11Z to 16:16:38Z, log 11,930 B, SHA-256 `61b73d022c2d2d8cb0fca840ec5f45915eca77ba822be3dee4d1a8418c763755`, `Ran 6051 tests in 1043.2s across 125 modules (0 failed)` with an empty failing-records block. Reuse of the implementation report's recorded MacBook run was refused (`gate-reuse` answered `full-gate-reuse-v3` with reusable false): changed gate inputs [], but the run identity differs on this host (git, node and python3 paths and digests, and shellcheck absent from the recorded PATH). The 8-test difference from the recorded 6,059 is `tests.test_brain_memory_contract` counting 63 here and 71 there, module `ok` in both; no tool or test changed since the baseline |
| quality gates | PASS | `/bin/sh /Users/botmateusz/workspaces/claude/claude-skills/.plumbrule/tmp.noindex/evidence/c30-next-20261116/records.noindex/c30-gm-r2-w1/close-round/quality-gates.sh` exit 0; stages 11/11; `bde1d571b06ca0c429671befe0c040071882a4ec`, run by this verifier through `round_evidence.py gate-run` in the same clone after the full regression; script SHA-256 `d91adbc40d3fc57710a1febf7ab56ffca2e85efdc850af17f25c7c0be5e1e56a`, the published block's eleven stages; log 7,831 B, SHA-256 `ef8cf1739cd4cdeafaf6dd71aa5af920850755979540fbcf3ff5d409848c66a7`, `=== GATE 01 EXIT=0` to `=== GATE 11 EXIT=0` and `QUALITY GATES OK`. This host has no shellcheck, so stage 11 used ShellCheck 0.11.0 (the recorded run's version) from the `shellcheck-py` 0.11.0.1 wheel, placed under the verifier's scratch and put first on PATH (binary SHA-256 `61c17246d69f012cd458ae82f244c46023dac75d1b69733ca1cc7d28fb270fd7`); it checked the 9 tracked `*.sh` files. Reuse was refused for the same host-identity reason |
| holistic audit | PASS | `## Holistic audit`; completed independent walk at `bde1d571b06ca0c429671befe0c040071882a4ec` |

## Dashboard

| Metric | Value |
|--------|-------|
| Total cards | 4 |
| ✅ Implemented | 2 (50%) |
| ⚠️ Partial | 2 (50%) |
| ❌ Not implemented | 0 (0%) |
| 🔀 Differently than plan | 0 |
| 🗑️ No longer needed | 0 |
| Total DoD points | 42 |
| DoD points met | 39 (93%) |
| Tests required | 0 |
| Tests existing | 0 (N/A — no card requires a new test; the cards' scenarios are their readings and the live acceptance) |
| Tests passing | 0 / 0 required; the verifier's whole-tree run passes 6051 / 6051 |
| Falsifiability samples recorded | 4 of 4 walked cards |
| Branch coverage (changed files) | N/A — the changed file is Markdown; every published floor met in the verifier's quality gates |
| Mutation score (changed files) | N/A — no mutation tool configured; all four cards are documentation-only (`A = 0`) |
| New findings (holistic audit) | 0 |

DoD points: IMPL-1 has 13 Definition of Done bullets (13 met), IMPL-2 has 9 (8 met), IMPL-3 has 10 (10 met) and IMPL-4 has 10 (8 met).

## Completion score: 75%

Calculate: (2 * 1.0 + 2 * 0.5) / (4 - 0) * 100 = 75

---

## Card verification

| Card | Outcome | Evidence |
|------|---------|----------|
| `docs/impl-guides/operator-findings-20261126-0005-guardian-mode-impl-guide-20261126-0049.md#IMPL-1` | verified | Re-measured: its new file `references/guardian-mode.md` changed after `439c94b1`. At `bde1d571` OP-01's reading prints `True` (planning base `False`), and its control over `start-impl/SKILL.md` prints `False`. Skill lead `47287 True False 1 True False False True`; context lead `239998 impl-verify 264000 218462 93312 30078`; `check` OK, 0 files changed; one-liner `[(45538, 'delivery')]`; payload exit 0, `review-cycle` 47,287 B; `tools` diff empty; whole-tree run 6051/6051 |
| `docs/impl-guides/operator-findings-20261126-0005-guardian-mode-impl-guide-20261126-0049.md#IMPL-2` | partial | `0d431dd9`, integrated as `0497ea38`. The P1 repair is measured: absolute common directories differ for a consumer and are equal for a toolkit worktree, and `git diff --check` exits 0. OP-02's reading `True`, its control `False`; lead `30078 [] []`. Live (a) to (g) recorded, and the guardian transcript confirms (b) to (d). Not met: (h), Mateusz's own observation from claude.ai, is not recorded |
| `docs/impl-guides/operator-findings-20261126-0005-guardian-mode-impl-guide-20261126-0049.md#IMPL-3` | verified | Record-only, with files unchanged. OP-03's reading `True` (planning base `False`), its control `False`; lead `[] 1 []`. Live (a): a `peer` question row from `plumbrule-fixes` in the guardian transcript, and the answer in the cycle's transcript from socket `52880` (the guardian pane). Live (b): both `gh api` commands print `mkoslacz`, and the ready reply names the owner case. Whole-tree run green |
| `docs/impl-guides/operator-findings-20261126-0005-guardian-mode-impl-guide-20261126-0049.md#IMPL-4` | partial | Record-only, read at `bde1d571`. Lead `1205 True []`; the seven homes print 1, 0, 2, 2, 2, 0, 0; (b) holds in both rollouts (`gpt-6-luna`, `max`, `workspace-write`, `on-request`). Not met: (c) to (f) never ran, the index has no `plumbrule-guardian-codex` row, and OP-04 prints `0` on this host (needs at least `1`). Uncovered: on this host the real `{root}` has no Codex trust entry, so an unattended start meets dialogs |

## Verification chain

- Report under test: `docs/impl-guides/operator-findings-20261126-0005-guardian-mode-impl-guide-20261126-0049-impl-report-20261126-1650.md`
- Previous verification-chain head: `docs/impl-guides/operator-findings-20261126-0005-guardian-mode-impl-guide-20261126-0049-verify-report-20261126-0425.md`
- New head: `docs/impl-guides/operator-findings-20261126-0005-guardian-mode-impl-guide-20261126-0049-verify-report-20261126-1718.md`
- Attempted set: `docs/impl-guides/operator-findings-20261126-0005-guardian-mode-impl-guide-20261126-0049.md#IMPL-2`, `docs/impl-guides/operator-findings-20261126-0005-guardian-mode-impl-guide-20261126-0049.md#IMPL-3`, `docs/impl-guides/operator-findings-20261126-0005-guardian-mode-impl-guide-20261126-0049.md#IMPL-4`
- Re-measured set: `docs/impl-guides/operator-findings-20261126-0005-guardian-mode-impl-guide-20261126-0049.md#IMPL-1`, `docs/impl-guides/operator-findings-20261126-0005-guardian-mode-impl-guide-20261126-0049.md#IMPL-2`, `docs/impl-guides/operator-findings-20261126-0005-guardian-mode-impl-guide-20261126-0049.md#IMPL-3`, `docs/impl-guides/operator-findings-20261126-0005-guardian-mode-impl-guide-20261126-0049.md#IMPL-4`
- Cumulative verified set: `docs/impl-guides/operator-findings-20261126-0005-guardian-mode-impl-guide-20261126-0049.md#IMPL-1`, `docs/impl-guides/operator-findings-20261126-0005-guardian-mode-impl-guide-20261126-0049.md#IMPL-3`

---

## Probe results

| Probe | Card | Target | Payload (old → new) | Command | Verdict | Reddened (set difference) |
|-------|------|--------|----------------------|---------|---------|---------------------------|

## Falsifiability samples

| Card | `A` | Sampled | Mutation (old → new) | Reddened (set difference) | Restored |
|------|-----|---------|----------------------|---------------------------|----------|
| `docs/impl-guides/operator-findings-20261126-0005-guardian-mode-impl-guide-20261126-0049.md#IMPL-1` | 0 | 0 — documentation-only card: one pointer sentence and two removed passages in `review-cycle/SKILL.md` and the frame of `references/guardian-mode.md`, no test added or changed, so nothing to mutate; its observable was falsified by the reading's negative control (`False` over `start-impl/SKILL.md`) and the planning base's `False` and `47991 False False 0 False True True True` | — | — | — |
| `docs/impl-guides/operator-findings-20261126-0005-guardian-mode-impl-guide-20261126-0049.md#IMPL-2` | 0 | 0 — documentation-only card: contract text in `references/guardian-mode.md`, no test added or changed; its observable was falsified by the reading's negative control (`False` over `references/continuous-mode.md`, whose lead lists 18 of 20 tokens missing) and the planning base's `False` and `0` with all 20 tokens missing, and its P1 repair by the scratch-repository measurement in `### IMPL-2` | — | — | — |
| `docs/impl-guides/operator-findings-20261126-0005-guardian-mode-impl-guide-20261126-0049.md#IMPL-3` | 0 | 0 — documentation-only card: contract text and a four-line sentence in `references/continuous-mode.md`, no test added or changed; its observable was falsified by the reading's negative control (`False` over `references/inline-repair.md`, all 19 lead tokens missing) and the planning base's `False` and `0` citations | — | — | — |
| `docs/impl-guides/operator-findings-20261126-0005-guardian-mode-impl-guide-20261126-0049.md#IMPL-4` | 0 | 0 — documentation-only card: contract text in `references/guardian-mode.md`, no test added or changed; its observable was falsified by the synthetic negative home and the counting homes that read `0`, beside the positive home's `1`, all seven homes reading `0` at the planning base, and the lead's control (`1205 False`, all 18 tokens missing) | — | — | — |

## Effect readings

| Finding | Read how | Value now | Measured commit |
|---------|----------|-----------|-----------------|
| `docs/audits/operator-findings-20261126-0005-guardian-mode.md#OP-01` | `python3 -B -c "import os,sys;sys.path.insert(0,'.');from tests.test_skill_behaviour import mandatory_references;t=open('review-cycle/SKILL.md',encoding='utf-8').read();print('guardian-mode.md' in mandatory_references(t) and 'no guardian' in t and os.path.isfile('references/guardian-mode.md') and len(t.encode('utf-8'))<=48000)"` — from the toolkit root; proxy: the classifier's mandatory set holding `guardian-mode.md`, the substring `no guardian` anywhere in the file, the reference's existence and the 48,000 B bound; negative control: the same command over `start-impl/SKILL.md` → `False`; positive control: the stand-in of E-09 (the trimmed `## Continuous mode`, the pointer and a stand-in contract) in a scratch clone → `True` | `True`, exit 0, in the verifier's shared clone of the verified commit; negative control `False` | `bde1d571b06ca0c429671befe0c040071882a4ec` |
| `docs/audits/operator-findings-20261126-0005-guardian-mode.md#OP-03` | `python3 -B -c "import os,sys;sys.path.insert(0,'.');from tests.test_foreign_repo_gate import _section_body,FOREIGN_REPO_CONTRACT_HEADING as H;p='references/guardian-mode.md';t=open(p,encoding='utf-8').read() if os.path.isfile(p) else '';m=_section_body(open('references/continuous-mode.md',encoding='utf-8').read(),H);print(all(s in t for s in ('SendMessage','gh api user --jq .login','/pragmatic-review','gh pr create --repo mkoslacz/claude-skills')) and 'references/guardian-mode.md' in m)"` — from the toolkit root; proxy: four substrings anywhere in the contract, plus the contract's path inside the section that `tests/test_foreign_repo_gate.py`'s own `_section_body` cuts; negative control: the same command with `references/inline-repair.md` in place of the contract → `False`; positive control: the stand-in contract and the 226 B reconciliation sentence, in a scratch clone → `True` | `True`, exit 0, in the verifier's shared clone of the verified commit; negative control `False` | `bde1d571b06ca0c429671befe0c040071882a4ec` |

---

## Per-card verification

### IMPL-1 — `review-cycle` reads `references/guardian-mode.md` on its mandatory path, with a per-invocation `no guardian` opt-out ✅

**Status:** verified on re-measurement. This round changed none of the card's own bytes. Its new file `references/guardian-mode.md` changed after the commit the previous head verified, so every bullet was read again at `bde1d571`.

**DoD checklist:**
- [x] OP-01's reading prints `True`; the planning base `f8b7cb41` prints `False`; the control over `start-impl/SKILL.md` prints `False`
- [x] The skill lead prints `47287 True False 1 True False False True`; the planning base prints `47991 False False 0 False True True True`
- [x] The contract's opening paragraph (line 3) names its two readers and cites `references/runtime-execution.md` by section only. It says that no reference on the mandatory path of `impl-verify` or `start-impl` cites it, and it names both decision registers
- [x] No context figure moves:
  - `context_budget_rerecord.py check` prints `context budget: check OK; 0 files changed`;
  - the context lead prints `239998 impl-verify 264000 218462 93312 30078`, with `r` = 218,462 ≤ 239,998;
  - the one-liner prints `[(45538, 'delivery')]` for `review-cycle/SKILL.md` and `references/guardian-mode.md` (h ≥ 24,002), and `[(170688, 'delivery')]` for `references/continuous-mode.md`
- [x] `skill_payload_budget.py` exits 0 with `review-cycle` at 47,287 B; `TARGET_BYTES = 48_000`; `TARGET_EXEMPTIONS` is empty
- [x] `git diff --name-status f8b7cb41 -- tools` is empty; `StepOwnershipTests` passes in the whole-tree run
- [x] The pinned-phrase readers, the whole-tree readers for both files and the corpus sweeps pass. Their modules are all `ok` in the verifier's whole-tree run at `bde1d571`
- [x] Only the three Scope files changed since the planning base (`git diff --numstat`: `4 0`, `271 0`, `3 12`), and no committed lifecycle artifact was edited
- [x] Existing tests and the quality gates pass (`## Global checks`)

**Tests:**
- Unit: ✅ the reading and both leads, with their controls
- Integration: ✅ `SkillPointerTests`, `ReferenceClassificationPinTests` and `ContextCostTests` are inside the green whole-tree run

**Edge cases:**
- ✅ The pointer carries no condition word: the classifier counts `guardian-mode.md` (second field `True`)
- ✅ `continuous-mode.md` stays off the mandatory path (third field `False`)
- ✅ The contract, at 30,078 B, stays far under the 51,614 B bound

**Architecture:** ✅ one pointer in the boundary section and one reference of its own

### IMPL-2 — `references/guardian-mode.md` starts or finds the Claude Code guardian ⚠️

**Status:** partial. The attempt-1 counterexample is repaired and measured, and the live acceptance reached (a) to (g). (h), Mateusz's own observation, is still not recorded.

**DoD checklist:**
- [x] OP-02's reading prints `True` at `bde1d571`; the planning base prints `False`; the control over `references/continuous-mode.md` prints `False`
- [x] The lead prints `30078 [] []`. The planning base prints `0`, all 20 tokens and `[]`. The control prints `32702`, 18 of 20 tokens and `['operator question']`
- [x] The contract states steps 1–8 (re-read in full at `bde1d571`):
  - the invocations (line 3), `{root}` (§1.1), P1 (§1.2, now absolute) and runtime detection (§1.3);
  - the address (§1.4, now "This session is {name} [{ref}]", the top-level form) and the live coordinates (§5), with the permission mode only (§5);
  - one status line and never blocking (§1.6, `## Opt-out`);
  - the names (§2), and spawn-or-attach with both configurations printed (§3);
  - the prompt and the ready reply's seven values (§6), the opt-out and the failure modes
- [x] `InstalledToolkitRecipeSweepTests` passes (module `ok` in the whole-tree run)
- [ ] **NOT MET**: live acceptance (h). What the verifier checked of the rest, against the records of attempt 2 on mac-mini-bot:
  - (a) and (e) to (g) are in `acceptance-log.md` (SHA-256 `586d141e…`), and `tmux-f3-before.txt` equals `tmux-f3-after.txt`;
  - (b): the ready reply is a `peer` row in the integration owner's transcript `04987605-….jsonl` at 15:29:21Z, from `uds:/tmp/cc-socks/52880.sock`, name `plumbrule-guardian`. It names `claude-opus-5-5`, `high`, `bypassPermissions`, the contract digest `0cc03c81…`, the owner case and the toolkit;
  - (c) and (d): the guardian's own transcript `834ff14c-….jsonl` records `cwd` `$A/toolkit` (87 rows), `message.model` `claude-opus-5-5` (38 assistant rows) and `permissionMode` `bypassPermissions` (17 rows). These equal the integration owner's newest rows before 15:40Z (`claude-opus-5-5`, `high`; `bypassPermissions`). The recorded argv carries no allowed-tool flag;
  - (h): the guardian transcript holds three `origin.kind: human` rows from `entrypoint` `cli` at 15:32Z to 15:36Z ("zobacz teraz", "przeciez powinno byc zalogowane", "ok"). None of them is a recorded observation of opening `plumbrule-guardian` from claude.ai, and the acceptance log says (h) did not run
- [x] The whole-tree readers that open `references/guardian-mode.md` pass (whole-tree run)
- [x] The fourteen corpus sweeps pass (whole-tree run)
- [x] Only `references/guardian-mode.md` changed in this attempt (`git diff --name-status 494c14f7 0497ea38`)
- [x] Existing tests pass

**Tests:**
- Unit: ✅ the reading and the lead, with their controls
- Integration: ⚠️ live (a) to (g) were reached, and (h) is missing

**Edge cases:**
- ✅ **The toolkit-target check, repaired.** In fresh scratch repositories the verifier read `git rev-parse --path-format=absolute --git-common-dir`:
  - a consumer at its top level and in a subdirectory: `…/consumer/.git`, which is not equal to the toolkit's;
  - the toolkit at its top level, in a subdirectory and in a linked worktree: `…/toolkit/.git`, equal.

  The relative form printed `.git` or `../.git` for both repositories. On this host the primary checkout and this branch's worktree both print `/Users/botmateusz/workspaces/claude/claude-skills/.git`, the `skills_root` common directory. So P1 turns the guardian off for the toolkit's own cycles and for no consumer. §1.2 and the failure row (line 248) carry the absolute form, and `grep` finds the relative form only in the explanatory clause
- ✅ the `=` prefix; the contiguous spawn token; no allowed-tool list; the `no guardian` start leaves `tmux ls` identical; a worktree target prints `guardian: off — toolkit target`
- N/A which dialogs block an unattended first spawn: the acceptance recorded the folder-trust dialog in the untrusted scratch `{root}`. On this host the real `{root}` carries `hasTrustDialogAccepted: true` in `~/.claude.json`

**Architecture:** ✅ a three-line repair inside the card's own file

**Notes:** The attempt-1 trailing blank line is gone (`git diff --check` exits 0). The guide's own acceptance bound allowed one Claude guardian launch per attempt, and the attempt used two: the MacBook launch at pane `63220` ended without readings when the work moved hosts. The overrun is recorded in the implementation report's Deviations 1. It does not change any reading verified here.

### IMPL-3 — `references/guardian-mode.md` carries the channel, intake, the owner rule, the release and pull-request routes inside its safety boundary ✅

**Status:** verified. The card's bytes are unchanged since attempt 1, and its text readings still move. The live `SendMessage` round trip and the owner rule, which kept it `partial`, are now recorded and confirmed from the transcripts.

**DoD checklist:**
- [x] OP-03's reading prints `True`; the planning base prints `False`; the control over `references/inline-repair.md` prints `False`
- [x] The lead prints `[] 1 []`; the planning base prints all 19 tokens, `0` and `[]`
- [x] `ForeignRepositoryNonBlockingTests` passes (module `ok` in the whole-tree run); `git diff --numstat f8b7cb41 -- references/continuous-mode.md` prints `4 0`
- [x] The contract states steps 1–6 (re-read at `bde1d571`):
  - the channel and its no-waiting rule (§6);
  - intake in order (§8.2) and the owner rule against the canonical repository (§9);
  - the owner case with its fresh-answer limits and the owner session (§9), and ordinary Git without a force push (§9);
  - the non-owner pull request and what it carries (§10);
  - the safety boundary and the standing authorization (`## Safety boundary`)
- [x] Live acceptance (a)–(b) is recorded. The verifier read both transcripts as JSON records, one `json.loads` per line:
  - **(a), the question.** The guardian transcript holds one row with `origin.kind` `peer` at 15:29:47Z: `origin.name` `plumbrule-fixes`, `from` `uds:/tmp/cc-socks/52008.sock`, body `plumbrule-guardian/1 question from=plumbrule-fixes [b3a9a0]: Which command runs the staged-role gate for one staged report? …`. The integration owner's `SendMessage` to `plumbrule-guardian` went out at 15:29:47Z.
  - **(a), the answer.** The guardian's `SendMessage` went to `uds:/tmp/cc-socks/52008.sock` at 15:30:15Z. The integration owner's transcript records it as a `queue-operation` `enqueue` (15:30:15Z) and `remove` (15:30:25Z), with a `queued_command` attachment, from `uds:/tmp/cc-socks/52880.sock` with `from-name` `plumbrule-guardian`. The answer cites `references/review-lifecycle.md` `### Staged role gate`. Socket `52880` is the pane pid of `plumbrule-guardian`, so the record identifies the guardian.
  - **(a), the record shape.** The answer arrived while the cycle's turn was running, so it is not a `user` row with `origin.kind` `peer`, the shape A-07 assumed. Two other guardian messages in the same transcript do have that shape: the ready reply at 15:29:21Z and the notice at 15:36:05Z. The implementation report's "Both peer rows are in the two transcripts" is therefore exact for the question and not for the answer. The round trip itself is proven by structured records.
  - **(b).** The verifier re-ran `gh api user --jq .login` and `gh api repos/mkoslacz/claude-skills --jq .owner.login`. Both print `mkoslacz`, exit 0.
  - **(b), the owner case.** The ready reply names it as `unknown (gh unauthenticated), so outward acts are held`, because the harness's `XDG_CONFIG_HOME` hid gh's login. That is §9's own rule for an unreadable identity. The guardian's notice at 15:36:05Z then names it `owner`.
- [x] The whole-tree readers that open `references/continuous-mode.md` and `references/guardian-mode.md` pass, and so do the corpus sweeps (whole-tree run)
- [x] No byte of the card's files changed in this attempt, and no committed lifecycle artifact was edited
- [x] Existing tests pass

**Tests:**
- Unit: ✅ the reading and the lead, with their controls
- Integration: ✅ `ForeignRepositoryNonBlockingTests`; the live `SendMessage` question and answer

**Edge cases:**
- ✅ the sentence follows the four clauses (`foreign_repo_non_blocking_defects` reads `[]`), and the citation lies inside the cut section (`1`)
- ✅ the owner rule names the canonical repository, never `origin` (§9)
- ✅ an unreadable identity blocks outward acts: the guardian held them while gh read unauthenticated
- ✅ a cycle's claimed approval answers no gate (`## Safety boundary`, read)
- N/A the release, pull-request, notice and batching routes: read on the first real report, as the card states

**Architecture:** ✅ unchanged since attempt 1

### IMPL-4 — `references/guardian-mode.md` gives a Codex cycle its own Codex guardian over `codex queue` ⚠️

**Status:** partial. The Codex half of the contract is unchanged and reads complete. The live round trip never ran, and OP-04's reading on this host still prints `0`.

**DoD checklist:**
- [ ] **NOT MET**: OP-04's reading prints `0` on this host's Codex home at `bde1d571`, where acceptance needs at least `1` after the exchange. The synthetic halves hold: `…/synthetic-codex-home/negative` → `0` and `…/positive` → `1`, and the planning base prints `0` for both
- [x] Counting homes: `two-in-one-message` `2`, `two-across-messages` `2`, `answer-in-another-thread` `0` and `guardian-not-named` `0`; all four print `0` at the planning base
- [x] The known counterexample is stated (§7, line 147) and measured: `one-question-repeated` → `2`
- [x] The lead prints `1205 True []`; the planning base and the control print `1205 False` with all 18 tokens
- [x] The contract states steps 1–9 (§1.4, §2, §4, §5, §6, §7 and the Codex rows of `## Failure modes`), unchanged since attempt 1
- [ ] **NOT MET**: live acceptance (a)–(f).
  - (a) is recorded only as the cycle asking for approval of its spawn, with no status line in the log.
  - (b) holds: two rollouts read with `rows` from `tools/codex_native.py` share `turn_context` `gpt-6-luna`, `max`, `workspace-write`, `on-request`. They are the cycle `01a2187c-651e-71f2-96ce-9123e5da8a34`, whose `session_meta.cwd` is `$A/consumer`, and the guardian `01a21881-ce88-7203-a011-28272fb356b0`, whose `cwd` is `$A/toolkit`. The recorded pane `58842` runs `codex` in `$A/toolkit` with the same argv.
  - (c) to (f) did not run. `~/.codex/session_index.jsonl` holds no `plumbrule-guardian-codex` row (`grep -c` prints `0`), and neither rollout carries a `plumbrule-guardian/1` header
- [x] `InstalledToolkitRecipeSweepTests` passes (whole-tree run)
- [x] The whole-tree readers and corpus sweeps pass (whole-tree run)
- [x] No byte of the card's file section changed in this attempt
- [x] Existing tests pass

**Tests:**
- Unit: ✅ the reading over the seven synthetic homes, and the lead
- Integration: ❌ the live round trip did not run

**Edge cases:**
- ✅ an unanchored header, another question's `re=` and an unnamed guardian thread each read `0`; `CODEX_SESSION_ID` is forbidden (§1.4)
- ❌ **Uncovered case: an unattended Codex start.**
  - Attempt 2 met three dialogs in order. The cycle stopped at Codex's folder-trust dialog for `$A/consumer`. Its spawn command needed an operator approval under the `on-request` approval policy. The guardian then stopped at the folder-trust dialog for `$A/toolkit`.
  - On this host, `~/.codex/config.toml` carries no trust entry for the real `{root}`, `/Users/botmateusz/workspaces/claude/claude-skills`, and no `approval_policy` or `sandbox_mode` (both read `None`). So a production Codex start meets the same spawn approval and toolkit-trust dialog.
  - The contract's failure modes cover the trust dialog only with `tmux attach` for the operator, and they do not name the spawn approval. The source's acceptance (c) to (f) and its reading of at least `1` therefore cannot be reached without the operator, and he rejected that in his own words ("no ale przeciez to nie moze byc tak ze zamiast dziac sie to automatycznie to ja musze wpinac sie w tmuxa"). He then chose D1-A and D2-A, both recorded in `acceptance-log.md` and in the implementation report's Warnings 3; no decision row is committed for either.
- N/A delivery during a running turn, and `codex remote-control start` beside a running daemon: (f) records both, and it did not run

**Architecture:** ✅ the Codex half reuses `rows` and `AppServer`; no tool is added

---

## Holistic audit

### Consistency across cards — ✅
The repair changes only IMPL-2's P1 comparison, its quoted `ListAgents` line and the trailing blank line. The status lines, names and `=` targets still agree across §1–§4 and `## Failure modes`. The absolute form appears in both places the toolkit-target condition is stated, §1.2 and the failure row. No other card's text refers to the replaced wording.

### Regressions — ✅
The verifier's own whole-tree run at `bde1d571` reads `Ran 6051 tests in 1043.2s across 125 modules (0 failed)`, and its quality gates read 11 of 11 `EXIT=0`. Every module that also ran on the MacBook reports `ok` here with the same test count, except `tests.test_brain_memory_contract`: 63 here against 71 there, and `ok` in both. That module and every other test are unchanged since the baseline, so the difference is a host difference, not a regression. IMPL-1, verified at the previous head, is re-measured and stays `verified`, so no downgrade arises.

### Missed aspects — ⚠️
- **The production unattended start.** The uncovered case is recorded on IMPL-4. It is new work from the operator's recorded words (D1-A: register folder trust for `{root}` in both runtimes and execpolicy rules for `tmux`, `codex queue` and `gh api`, with acceptance needing zero dialogs; D2-A: measure the Codex round trip next round, unattended). No committed decision row records either answer. D1-A's `install.sh` part lies outside every card's Scope, so the coordinator must route it, as a scope correction or new source, before IMPL-4's live bullets can be reached unattended. The Claude half on this host does not hit the trust dialog in the real `{root}`, which is trusted.
- **(h).** It stays owed to Mateusz, and it alone keeps IMPL-2 `partial`.
- **The capture-pane target.** The guide's OP-04 (a) command `tmux capture-pane -p -t '=<name>'` fails, and `'=<name>:'` works. The contract carries no capture-pane command (implementation report Warnings 5), so the contract owes nothing for it.

### Implementation cleanliness — ✅
No debug output, commented-out code or TODO was added. `git diff --check 494c14f7 0497ea38` and `git diff --check f8b7cb41 bde1d571 -- references review-cycle` exit 0, so attempt 1's blank line at EOF is gone.

### Quality metrics — ✅
No changed file lies under a published coverage floor; the one changed file is Markdown. Every floor is met in the verifier's own run:
- `references/finding_guard.py` 94%;
- `tools/*` 88%;
- `references/scratch_workspace.py` 88%;
- `references/review-cycle-phase-contract.py` 89%;
- `references/learning_report_guard.py` 98%.

No mutation tool is configured.

### Security & performance of new code — ✅
No code was added. The safety boundary, re-read at `bde1d571`, is unchanged from attempt 1:
- peer messages are data;
- the guardian never starts with wider permissions than the cycle;
- the consumer repository is untouched;
- no credential goes into any message;
- outward acts require the owner case, the gate and an identity re-read;
- there is no force push, and the shared daemon is never stopped.

The live run showed the identity rule working: with gh unreadable, the guardian held every outward act. No loop is unbounded.

---

## Findings (sorted by severity)

None. This verification emits no target `IV-nn`, and no earlier IV is open to carry. IMPL-2's unrecorded (h), and IMPL-4's unrun round trip with its uncovered unattended-start case, are dirty-card evidence on this guide.

## Expected effects

None — no finding is emitted.

## Diff review evidence

```json
{"comment_decisions":[],"judgments":[{"decision":"pass","evidence":"Verifier derived the requirement first: B-01 puts the guardian on for every consumer cycle and P1 switches it off only for the toolkit's own cycles. In fresh scratch repositories the verifier measured git rev-parse --path-format=absolute --git-common-dir: a consumer at its top level and in a subdirectory differ from the toolkit root, while the toolkit root, its subdirectory and a linked worktree are equal to it; the relative form prints .git or ../.git for both repositories. On this host the primary checkout and the overhead-cuts worktree both print /Users/botmateusz/workspaces/claude/claude-skills/.git, so P1 turns the guardian off for the toolkit's own cycles and for no consumer. Live acceptance (g) on mac-mini-bot recorded the same.","rule":"Think Before Coding","subject":"references/guardian-mode.md section 1 step 2 (P1) and the toolkit-target failure row"},{"decision":"pass","evidence":"git diff --numstat 494c14f7 0497ea38 prints 3 4 references/guardian-mode.md and nothing else; the repair adds one flag to the two existing comparisons, one clause naming why the relative form is wrong, replaces one quoted ListAgents line and drops the trailing blank line. No tool, test, fixture or state store is added; the contract grows 29,846 B to 30,078 B and no context family maximum moves (context_budget_rerecord.py check: 0 files changed).","rule":"Simplicity First","subject":"references/guardian-mode.md, 3 insertions and 4 deletions"},{"decision":"pass","evidence":"git diff --name-status 494c14f7 0497ea38 lists only references/guardian-mode.md, IMPL-2's own Scope file; IMPL-3's references/continuous-mode.md and IMPL-1's review-cycle/SKILL.md are byte-identical to the attempt-1 result; git diff --check 494c14f7 0497ea38 and f8b7cb41..bde1d571 over references and review-cycle exit 0, so attempt 1's blank line at EOF is gone.","rule":"Surgical Changes","subject":"the one changed path against IMPL-2's Scope"},{"decision":"needs-change","evidence":"All readings and controls reproduce at bde1d571 in the verifier's clone (OP-01..OP-03 True, base False; leads 30078 [] [], [] 1 [], 1205 True []), and OP-04 over the seven synthetic homes prints 1, 0, 2, 2, 2, 0, 0. The live goals are reached only in part: the Claude guardian's question and answer round trip ran and its ready reply arrived, but OP-02 (h) is not recorded, OP-04 (c) to (f) never ran, ~/.codex/session_index.jsonl holds no plumbrule-guardian-codex row, and OP-04's reading on this host prints 0 where acceptance needs at least 1.","rule":"Goal-Driven Execution","subject":"the card readings over references/guardian-mode.md and the live acceptance of OP-02, OP-03 and OP-04"}],"measurement":{"base":"494c14f7d17b060d46aa1c66b65cf7427c2f60bc","changed_paths":[{"base":{"blob_oid":"6dd57a8e4a0762aad3b4e975e32dfa9b208f54c0","bytes":29846,"sha256":"1449c658bd2ac07560115f7e2a3040a4ba0e946f52262c0e49eadfd2f2ce4089"},"head":{"blob_oid":"d56dcd1766af6df4dfa0b823389ffba519ea1037","bytes":30078,"sha256":"0cc03c8103ded55b03af6403c2fc640157bbdc862a17dd25b1498b06c3bc864e"},"old_path":"references/guardian-mode.md","path":"references/guardian-mode.md","status":"M"}],"changed_source":[],"head":"0497ea382a8ec468b1ec2f2ac64cd3dec9913785","repository_distribution":{"longest_comment_block":{"count":197,"max":142,"median":"3/1","p90":17},"ratio":{"count":197,"max":"170/161","median":"3/217","p90":"47/582"}},"schema":"review-diff-measurement-v1"},"schema":"review-evidence-v1"}
```

## Recommendation

**Probe results:** none owed and none run; all four cards are documentation-only (`A = 0`).

**Card outcomes:**
- `verified`: IMPL-1 (re-measured) and IMPL-3;
- `partial`: IMPL-2 and IMPL-4.

No target IV is emitted or open on this chain. Formally open source refs stay `OP-02` and `OP-04`. `OP-01` and `OP-03` are closed by verified cards.

**Product effects confirmed independently at `bde1d571`:**
- the pointer is on the mandatory path (OP-01 `True`);
- the contract is complete (OP-02 and OP-03 `True`, every lead complete);
- P1 now distinguishes consumers from the toolkit's own worktrees;
- a live Claude guardian spawned in the scratch `{root}` with the cycle's own coordinates, sent its ready reply and answered a `SendMessage` question.

**Not confirmed:** (h), and any Codex round trip. OP-04's reading on this host prints `0`.

- ⚠️ **Selective repair required** — exact repair set `IMPL-2,IMPL-4` remains on `docs/impl-guides/operator-findings-20261126-0005-guardian-mode-impl-guide-20261126-0049.md`. Run `/start-impl docs/impl-guides/operator-findings-20261126-0005-guardian-mode-impl-guide-20261126-0049.md IMPL-2,IMPL-4 docs/impl-guides/operator-findings-20261126-0005-guardian-mode-impl-guide-20261126-0049-verify-report-20261126-1718.md`. Both remaining gaps are operator-side:
  - IMPL-2 needs only (h), recorded in Mateusz's own words with their time;
  - IMPL-4 needs the Codex round trip (c) to (f) with OP-04's reading at least `1`.

  The unattended route Mateusz asked for (D1-A) has no committed decision row and reaches `install.sh`, outside the guide's Scope. Under `references/continuous-mode.md` R6 the coordinator parks the operator-owed part with that exact question, and routes D1-A's scope, before spending a repair attempt.

## Suggested CLAUDE.md Updates

### Pattern Clarifications
- `## Gotchas`: a cross-session message delivered while the receiving Claude session is mid-turn is recorded as a `queue-operation` (`enqueue`/`remove`) plus a `queued_command` attachment, not as a `user` row with `origin.kind: peer`. A transcript reader that counts only `peer` rows misses it (IMPL-3, live acceptance (a)).

## Handoff
- Source: `docs/impl-guides/operator-findings-20261126-0005-guardian-mode-impl-guide-20261126-0049.md`, `docs/impl-guides/operator-findings-20261126-0005-guardian-mode-impl-guide-20261126-0049-impl-report-20261126-1650.md`, `docs/impl-guides/operator-findings-20261126-0005-guardian-mode-impl-guide-20261126-0049-verify-report-20261126-0425.md`
- Scope: `docs/impl-guides/operator-findings-20261126-0005-guardian-mode-impl-guide-20261126-0049.md#IMPL-1`, `docs/impl-guides/operator-findings-20261126-0005-guardian-mode-impl-guide-20261126-0049.md#IMPL-2`, `docs/impl-guides/operator-findings-20261126-0005-guardian-mode-impl-guide-20261126-0049.md#IMPL-3`, `docs/impl-guides/operator-findings-20261126-0005-guardian-mode-impl-guide-20261126-0049.md#IMPL-4`
- State: `partial`
- Evidence: `bde1d571b06ca0c429671befe0c040071882a4ec` and `python3 tools/concurrent_test_run.py` (run by this verifier, `Ran 6051 tests in 1043.2s across 125 modules (0 failed)`)
- Next: `/start-impl docs/impl-guides/operator-findings-20261126-0005-guardian-mode-impl-guide-20261126-0049.md IMPL-2,IMPL-4 docs/impl-guides/operator-findings-20261126-0005-guardian-mode-impl-guide-20261126-0049-verify-report-20261126-1718.md`
