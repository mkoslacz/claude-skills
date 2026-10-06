# Implementation Report — dispatch budget for an EFF replan guide's first pass

**Delivery round:** `none` outside a Review Cycle
**Source:** `docs/impl-guides/operator-findings-20261006-1817-eff-replan-dispatch-budget-impl-guide-20261006-2000.md`, `none`

## Summary
- **Source guide:** `docs/impl-guides/operator-findings-20261006-1817-eff-replan-dispatch-budget-impl-guide-20261006-2000.md`
- **Source report:** `docs/audits/operator-findings-20261006-1817-eff-replan-dispatch-budget.md`
- **Goal doc:** none
- **First guide:** none
- **Parent cycle:** none
- **Severity floor:** medium
- **Start profile:** default
- **Invocation mode:** initial/full
- **Verification feedback:** none — initial/full attempt
- **Previous verification-chain head:** none
- **Newest prior implementation evidence:** none — initial/full attempt
- **Attempted card subset:** `docs/impl-guides/operator-findings-20261006-1817-eff-replan-dispatch-budget-impl-guide-20261006-2000.md#IMPL-1`
- **Worker terminal receipts:** wave 1 (2 receipts) `[{"actual_changed_paths":["references/execution-cost-controls.md","tests/test_inner_redispatch.py","tools/inner_redispatch.py","tools/round_evidence.py"],"cards":["IMPL-1"],"collector_status":"normal","expected_base":"47e332ba4d16ad455e24734a101fe13922833b7e","final_head":"dcd2be2aaf85081528c33819770ffa0507bdeceb","owner":"a4e6ce49b089e163f","schema":"worker-terminal-receipt-v1","terminal_state":"complete","workspace_closeout":"clean"},{"actual_changed_paths":["tests/test_inner_redispatch.py","tools/inner_redispatch.py"],"cards":[],"collector_status":"normal","expected_base":"dcd2be2aaf85081528c33819770ffa0507bdeceb","final_head":"b6fff9b95b2f9441d1a9cfa1d779dba68875ca86","owner":"orchestrator:integration","schema":"worker-terminal-receipt-v1","terminal_state":"complete","workspace_closeout":"clean"}]`
- **Integration writer:** wave 1: integration repair `b6fff9b95b2f9441d1a9cfa1d779dba68875ca86` by `orchestrator:integration` (`tools/inner_redispatch.py`, `tests/test_inner_redispatch.py`), gated and committed through `lifecycle_gate_dispatch.py --execute --then-commit --capture-base dcd2be2a… --capture-output integration-repair.json`, and declared to the collector with `--integration-path`/`--integration-repair`.
- **Ownership result:** `round_evidence.py collect --guide <guide> --wave 1 --capture w1.json --capture integration-repair.json --admitted-head b6fff9b95b2f9441d1a9cfa1d779dba68875ca86 --integration-path … --integration-repair …` exited 0. Writer `a4e6ce49b089e163f` owns its four changed paths at `dcd2be2a`; the integration owner owns the repair. Evidence: `~/.local/share/plumbrule/delivery-evidence/toolkit-eff-replan-budget-20261006/captures/`.
- **Wave gate exit status:** wave 1: 0 (collect exit 0; tier honouring `agree`)
- **Installation:** `not applicable` — no `*/SKILL.md` changed
- **Result commit:** `b6fff9b95b2f9441d1a9cfa1d779dba68875ca86`
- **Toolkit version:** 15.5.0
- **Runtime and workspace mode:** claude-code (CLI in host tmux, Remote Control). Writer launch call: `Workflow` `agent()` with `model: claude-sonnet-5-5`, `effort: xhigh`; `wave_driver.py prepare` rendered the brief (40,273 B, SHA-256 `b24a8078…5ff8e81e6`) unchanged. Workspace: a dedicated detached toolkit worktree at `47e332ba` (`scratchpad/tkw4`); serial integration by the orchestrator on branch `claude/recovery-partial-source-20261005`.
- **Reasoning tier applied:** Agent 1 at `standard`/`default`; native `claude-sonnet-5-5`/`xhigh`; `tier_honouring.py report` printed `agree`. Orchestrator and integration-repair author `claude-opus-5-5`.
- **Agent bases:** Agent 1 reported `47e332ba4d16ad455e24734a101fe13922833b7e`, clean.
- **Routing receipt:** Planning, integration and the integration repair by the orchestrator `claude-opus-5-5`, `final`; implementation by one writer at standard/default, `advisory`. No fallback, no escalation.
- **Cost vector:** Tokens: writer 80,758 subagent tokens (harness result); orchestrator unavailable. Money: unavailable. Wall clock: writer 1,564.6 s; integration gate whole tree 3,876.4 s suite time; an earlier whole-tree run at `dcd2be2a` was stopped by the orchestrator once the reservation defect was found. Coordination: 1 writer launch, 0 retries, 0 operator gates. Prompt/context bytes: writer brief 40,273 B, read once.
- **Baseline tests:** admitted recorded baseline 4764 tests across 98 modules at `df03b8cc` (ancestor; identical command); no re-run.
- **Final tests:** `Ran 4768 tests in 3876.4s across 98 modules (0 failed)` — exit 0 (+4 new), measured on the staged integration-repair tree committed as `b6fff9b95b2f9441d1a9cfa1d779dba68875ca86`
- **Branch coverage (changed files):** published floors all exit 0: finding_guard 94% (91), tools/* 88% (83), scratch_workspace 87% (83), review-cycle-phase-contract 88% (85), learning_report_guard 98% (95).
- **Mutation score (changed files):** N/A — no mutation tool in the published block; the writer's mutations are in Card walk
- **Managed-probe capacity evidence:** not applicable — no managed run-probes owner was allocated
- **Managed-probe owner closeout:** not applicable
- **Source-integrity evidence:** measured in the shared checkout at `b6fff9b9`:
  - `git worktree list --porcelain | grep -c '^worktree '`: 119 entries, including this session's five orchestrator-created scratch worktrees (`scratchpad/tk`, `tkw`, `tkw2`, `tkw3`, `tkw4`).
  - `git tag --list 'impl-save/*' | wc -l`: 1, pre-existing; none created.
  - `git branch --list 'worktree-wf_*' | wc -l`: 97, pre-existing; none created.
  - `git status --porcelain` in the shared checkout lists only four pre-existing untracked files, unread and unchanged.
- **Final post-join global audit:** not run — no managed scratch owner was allocated
- **Total cards:** 1 | ✅ 1 | ❌ 0 | ⏸️ 0
- **Cards merged (shared root cause):** none

## Card results

| Card | Outcome | Evidence |
|------|---------|----------|
| `docs/impl-guides/operator-findings-20261006-1817-eff-replan-dispatch-budget-impl-guide-20261006-2000.md#IMPL-1` | implemented | Writer `dcd2be2a` plus integration repair `b6fff9b9`. OP-01: `python3 tools/inner_redispatch.py --root /Users/botmateusz/workspaces/asystent-2 --guide /Users/botmateusz/workspaces/asystent-2/docs/plumbrule/impl-guides/alpha-acceptance-eff01-impl-guide-20261006-1727.md --wave 1 --agent "Agent 1" --request <budget>` without `--reserve`: exit 0, `"reserved": false`, `"used": 0`, consumer unchanged (writer, at `dcd2be2a`). The real `wave_driver.py prepare … --execution-budget <budget>` at `b6fff9b9` then exited 0 and reserved `attempt2-wave1` inside the consumer ledger's cost table with its observation-correction block byte-identical. OP-02: `python3 -m unittest tests.test_inner_redispatch`: `Ran 52 tests` `OK`; with the EFF acceptance in `admit` reverted the positive tests fail. Whole tree 4768/4768. |

## Card walk

| Point | Card | Test | Change applied (old → new) | Applied result |
|-------|------|------|-----------------------------|----------------|
| DoD 1 | `docs/impl-guides/operator-findings-20261006-1817-eff-replan-dispatch-budget-impl-guide-20261006-2000.md#IMPL-1` | OP-01 pure preflight; real consumer reservation | none — readings only | `cited, not covered` — exit 0; reservation row inside the table |
| DoD 2 | `docs/impl-guides/operator-findings-20261006-1817-eff-replan-dispatch-budget-impl-guide-20261006-2000.md#IMPL-1` | EFF tests in `tests.test_inner_redispatch` | EFF acceptance present → reverted (writer M0, M0b and five one-line predicate mutations) | `cited, not covered` — pass; each mutation fails at least one test |
| Integration | `docs/impl-guides/operator-findings-20261006-1817-eff-replan-dispatch-budget-impl-guide-20261006-2000.md#IMPL-1` | `test_a_trailing_observation_correction_keeps_its_bytes_beside_a_new_row` | cost section must be last → row appended inside the table before a correction block | `cited, not covered` — passes; another trailing section still refuses |
| DoD 3–6 | `docs/impl-guides/operator-findings-20261006-1817-eff-replan-dispatch-budget-impl-guide-20261006-2000.md#IMPL-1` | targeted modules; integration whole tree; quality block | none | `cited, not covered` — all exit 0 |

## Probe results

| Probe | Card | Target | Payload (old → new) | Command | Verdict | Reddened (set difference) |
|-------|------|--------|----------------------|---------|---------|---------------------------|

No managed `run-probes` row; runner verdicts belong to the independent verifier.

## Diff review evidence

```json
{"comment_decisions":[],"judgments":[{"decision":"pass","evidence":"The guide fixed one reading: an EFF replan guide's first pass is fed by its sole closing outcome Source. The writer traced admit, _pending_row_owner and declare in tools/round_evidence.py; the orchestrator found at the real reservation that tools/observation_correction appends after the cost table, and repaired tools/inner_redispatch.py so the row lands inside the table with that block byte-identical.","rule":"Think Before Coding","subject":"tools/inner_redispatch.py eff_replan_feedback and the cost-table tail"},{"decision":"pass","evidence":"tools/inner_redispatch.py adds one predicate eff_replan_feedback used at three sites and two helpers, _cost_tail and _with_rows, reused by the reservation and pending validation; no new module or state.","rule":"Simplicity First","subject":"tools/inner_redispatch.py one predicate and two small helpers"},{"decision":"pass","evidence":"The writer receipt names references/execution-cost-controls.md, tests/test_inner_redispatch.py, tools/inner_redispatch.py and tools/round_evidence.py; the integration repair touches only tools/inner_redispatch.py and tests/test_inner_redispatch.py, declared through collect --integration-repair.","rule":"Surgical Changes","subject":"writer and integration diffs limited to declared paths"},{"decision":"pass","evidence":"The pure preflight in tools/inner_redispatch.py exits 0 for the consumer EFF guide; the real wave_driver prepare at b6fff9b9 reserved the row inside the consumer ledger's cost table leaving its correction block unchanged; tests/test_inner_redispatch.py passes 52 tests and the integrated whole tree 4768.","rule":"Goal-Driven Execution","subject":"OP-01 preflight and the real consumer reservation through tools/inner_redispatch.py"}],"measurement":{"base":"47e332ba4d16ad455e24734a101fe13922833b7e","changed_paths":[{"base":{"blob_oid":"46123a1943a00b806a367154f533bbefbbaeaa4c","bytes":14885,"sha256":"8754b5d18e5fb438cf2e14013c943e3b29b27b863e2756de6d8cd95823a61ab8"},"head":{"blob_oid":"1c819451db3ab23d2333415aa7ba528e00f1dfe7","bytes":15128,"sha256":"a9390784c5b9c0f11f709782b896d5a8ab93c426ab22da524a15a1e5251fecc4"},"old_path":"references/execution-cost-controls.md","path":"references/execution-cost-controls.md","status":"M"},{"base":{"blob_oid":"1b4f9be245fdd8b99e5287790736724e5f4fd0ae","bytes":65261,"sha256":"90f873ce3f319079076f71979b2e46487cd4e279eeaeede78b10a7157f4a7540"},"head":{"blob_oid":"11edcc67a97c3e610c798d79b7201eba24050c9e","bytes":74094,"sha256":"e8b1e04abf26874d9267a32dd2a88a36bcb097e2094a7c16309299262a637bb0"},"old_path":"tests/test_inner_redispatch.py","path":"tests/test_inner_redispatch.py","status":"M"},{"base":{"blob_oid":"85628b3595e4f0d8f73b443dae184db8250717d6","bytes":59172,"sha256":"3380ab1d534bad45bc065e73cc7f4fd1f83f18c7ce12b92f8542301003ad6c6d"},"head":{"blob_oid":"3c0b50fc27bcf9a4c66e987a638884f53203b659","bytes":62089,"sha256":"7257cbe8aeeae050d9b95489041a8ac7aae81dcd1d403688749b3417f9639e63"},"old_path":"tools/inner_redispatch.py","path":"tools/inner_redispatch.py","status":"M"},{"base":{"blob_oid":"c6baabc831e6a9001244bb28ecc40380fe9a1513","bytes":175323,"sha256":"67e95b1344b592df4237e52122dc68b28e1c8f6d3fd05a2d96dcfb30aa9a79f9"},"head":{"blob_oid":"5f214ddce06f0b5a6923800a9801a6e6707afd6a","bytes":175940,"sha256":"c01fba5b017f5cbc061213144577fa1237eb926ca77fed07ceb58c5c4921a637"},"old_path":"tools/round_evidence.py","path":"tools/round_evidence.py","status":"M"}],"changed_source":[{"head":{"blob_oid":"11edcc67a97c3e610c798d79b7201eba24050c9e","bytes":74094,"sha256":"e8b1e04abf26874d9267a32dd2a88a36bcb097e2094a7c16309299262a637bb0"},"metrics":{"code_lines":1671,"comment_lines":17,"comment_to_code":"17/1671","longest_comment_block":{"end":193,"lines":2,"start":192},"parser":"python-tokenize"},"path":"tests/test_inner_redispatch.py","status":"M"},{"head":{"blob_oid":"3c0b50fc27bcf9a4c66e987a638884f53203b659","bytes":62089,"sha256":"7257cbe8aeeae050d9b95489041a8ac7aae81dcd1d403688749b3417f9639e63"},"metrics":{"code_lines":1445,"comment_lines":29,"comment_to_code":"29/1445","longest_comment_block":{"end":840,"lines":5,"start":836},"parser":"python-tokenize"},"path":"tools/inner_redispatch.py","status":"M"},{"head":{"blob_oid":"5f214ddce06f0b5a6923800a9801a6e6707afd6a","bytes":175940,"sha256":"c01fba5b017f5cbc061213144577fa1237eb926ca77fed07ceb58c5c4921a637"},"metrics":{"code_lines":3975,"comment_lines":115,"comment_to_code":"115/3975","longest_comment_block":{"end":1124,"lines":7,"start":1118},"parser":"python-tokenize"},"path":"tools/round_evidence.py","status":"M"}],"head":"b6fff9b95b2f9441d1a9cfa1d779dba68875ca86","repository_distribution":{"longest_comment_block":{"count":155,"max":142,"median":"3/1","p90":19},"ratio":{"count":155,"max":"170/161","median":"125/6712","p90":"44/481"}},"schema":"review-diff-measurement-v1"},"schema":"review-evidence-v1"}
```

## Full-gate runs

Integration gate of `b6fff9b9` (`lifecycle_gate_dispatch.py` python-integration block over the staged tree): `Ran 4768 tests in 3876.4s across 98 modules (0 failed)`, output retained at `~/.local/share/plumbrule/delivery-evidence/toolkit-eff-replan-budget-20261006/integration/integration-gate.out` (SHA-256 `00f740fbca48e98146513fe2c91afd567f8a296e0603756eb902c3258b395975`). Published quality block at `b6fff9b9`: coverage floors, `finding_guard.py check`, `skill_payload_budget.py`, `ruff format --check`, `ruff check`, `mypy` and `shellcheck` all exit 0 (`integration/quality-block.txt`).

## Deviations from plan

1. The first real reservation in the consumer refused `cost section must end the execution record`: `tools/observation_correction.py` had appended its code-owned block after the cost table at `cfab7707`. The orchestrator repaired `tools/inner_redispatch.py` as an integration repair inside OP-01's B-01 (reservation in the cycle's existing ledger) rather than moving any ledger bytes, and added one test. It was simulated on a clone of the consumer before the real reservation.
2. The writer did not touch `tests/test_round_evidence.py` or `tests/test_wave_driver.py`; its `declare` test lives in `tests/test_inner_redispatch.py` beside the shared fixtures. The cycle-guide check in `admit` needed no edit.
3. The whole-tree run is the dispatcher's integration gate rather than a separate `gate-run` record.

## Handoff
- Source: `docs/impl-guides/operator-findings-20261006-1817-eff-replan-dispatch-budget-impl-guide-20261006-2000.md`
- Scope: `docs/impl-guides/operator-findings-20261006-1817-eff-replan-dispatch-budget-impl-guide-20261006-2000.md#IMPL-1`
- State: `implemented`
- Evidence: `b6fff9b95b2f9441d1a9cfa1d779dba68875ca86`; whole-tree 4768/4768; OP-01 preflight exit 0 and real reservation
- Next: `/impl-verify docs/impl-guides/operator-findings-20261006-1817-eff-replan-dispatch-budget-impl-guide-20261006-2000.md docs/impl-guides/operator-findings-20261006-1817-eff-replan-dispatch-budget-impl-report-20261006-2147.md`
