# Implementation Report — managed mutation probes over Git-fixture tests

**Delivery round:** `none` outside a Review Cycle
**Source:** `docs/impl-guides/operator-findings-20261006-1112-probe-external-temporary-storage-impl-guide-20261006-1114.md`, `none`

## Summary
- **Source guide:** `docs/impl-guides/operator-findings-20261006-1112-probe-external-temporary-storage-impl-guide-20261006-1114.md`
- **Source report:** `docs/audits/operator-findings-20261006-1112-probe-external-temporary-storage.md`
- **Goal doc:** none
- **First guide:** none
- **Parent cycle:** none
- **Severity floor:** medium
- **Start profile:** default
- **Invocation mode:** initial/full
- **Verification feedback:** none — initial/full attempt
- **Previous verification-chain head:** none
- **Newest prior implementation evidence:** none — initial/full attempt
- **Attempted card subset:** `docs/impl-guides/operator-findings-20261006-1112-probe-external-temporary-storage-impl-guide-20261006-1114.md#IMPL-1`
- **Worker terminal receipts:** wave 1 (2 receipts) `[{"actual_changed_paths":["references/managed-probe-worktrees.md","references/scratch_workspace.py","tests/test_managed_probe_entrypoint_contract.py","tools/probe_runner.py"],"cards":["IMPL-1"],"collector_status":"normal","expected_base":"10e895ecfecc8aa44fb5370f56bb5f3e16d9dc68","final_head":"df03b8ccc444e0bd544ca1fb20e422dc39e74e49","owner":"a9760f20db6c96ade","schema":"worker-terminal-receipt-v1","terminal_state":"complete","workspace_closeout":"clean"},{"actual_changed_paths":[],"cards":[],"collector_status":"no-op","expected_base":"df03b8ccc444e0bd544ca1fb20e422dc39e74e49","final_head":"df03b8ccc444e0bd544ca1fb20e422dc39e74e49","owner":"orchestrator:integration","schema":"worker-terminal-receipt-v1","terminal_state":"complete","workspace_closeout":"clean"}]`
- **Integration writer:** wave 1: `python3 tools/round_evidence.py capture --root . --expected-base df03b8ccc444e0bd544ca1fb20e422dc39e74e49 --integration-owner orchestrator:integration`, a no-op: the writer's bytes were committed verbatim.
- **Ownership result:** `round_evidence.py collect --guide <guide> --wave 1 --capture w1.json --capture integration.json --admitted-head df03b8ccc444e0bd544ca1fb20e422dc39e74e49` exited 0. Writer `a9760f20db6c96ade` owns the four changed paths; the changed-path set `10e895ec..df03b8cc` equals the validated union. Evidence: `~/.local/share/plumbrule/delivery-evidence/toolkit-probe-external-temp-20261006/captures/`.
- **Wave gate exit status:** wave 1: 0 (collect exit 0)
- **Installation:** `not applicable` — no `*/SKILL.md` changed
- **Result commit:** `df03b8ccc444e0bd544ca1fb20e422dc39e74e49`
- **Toolkit version:** 15.5.0
- **Runtime and workspace mode:** claude-code (CLI in host tmux, Remote Control). Writer launch call: `Agent` (`general-purpose`, `model: sonnet`, background); `wave_driver.py prepare` rendered the brief (40,110 B, SHA-256 `93e6939e…fb294f5f8`) unchanged. Workspace: a dedicated detached toolkit worktree at `10e895ec` (`scratchpad/tkw3`) used by this writer only; serial integration by the orchestrator on branch `claude/recovery-partial-source-20261005`.
- **Reasoning tier applied:** Agent 1 at `standard`/`default`; declared `claude-sonnet-5-5`/`xhigh`; launched with alias `sonnet` on `Agent`, which has no effort selector; native `claude-sonnet-5`/`high`. `tier_honouring.py report` with the record placed at its declared name printed `mismatch` (declared model/effort not carried). Orchestrator `claude-opus-5-5`.
- **Agent bases:** Agent 1 reported `10e895ecfecc8aa44fb5370f56bb5f3e16d9dc68`, clean.
- **Routing receipt:** Planning and integration by the orchestrator `claude-opus-5-5`, `final`; implementation by one writer at standard/default, `advisory`, with the tier mismatch above. No fallback, no escalation.
- **Cost vector:** Tokens: writer 221,762 subagent tokens (harness result); orchestrator unavailable. Money: unavailable. Wall clock: writer 1,713.1 s; whole-tree run 4,552.7 s suite time (gate-run 14:42:52Z–15:58:58Z, concurrent with a single-process consumer test measurement on the same host). Coordination: 1 writer launch, 0 retries, 0 operator gates. Prompt/context bytes: writer brief 40,110 B, read once.
- **Baseline tests:** admitted recorded baseline 4763 tests across 98 modules at `3372d65f` (ancestor; identical command), exit 0; no re-run.
- **Final tests:** `Ran 4764 tests in 4552.7s across 98 modules (0 failed)` — exit 0 (+1 new), empty `Failing records:`, measured at `df03b8ccc444e0bd544ca1fb20e422dc39e74e49`
- **Branch coverage (changed files):** published floors all exit 0: finding_guard 94% (91), tools/* 88% (83), scratch_workspace 87% (83), review-cycle-phase-contract 88% (85), learning_report_guard 98% (95).
- **Mutation score (changed files):** N/A — no mutation tool in the published block; the writer's revert check is in Card walk
- **Managed-probe capacity evidence:** not applicable — no managed run-probes owner was allocated by the orchestrator
- **Managed-probe owner closeout:** not applicable
- **Source-integrity evidence:** measured in the shared checkout at `13e68e7f` before integration and on branch `claude/recovery-partial-source-20261005` at `df03b8cc`:
  - `git worktree list --porcelain | grep -c '^worktree '`: 118 entries, 117 beyond the primary, including this session's four orchestrator-created scratch worktrees (`scratchpad/tk`, `tkw`, `tkw2`, `tkw3`).
  - `git tag --list 'impl-save/*' | wc -l`: 1, pre-existing; none created.
  - `git branch --list 'worktree-wf_*' | wc -l`: 97, pre-existing; none created.
  - `git status --porcelain` in the shared checkout lists only four pre-existing untracked files, unread and unchanged.
- **Final post-join global audit:** not run — no managed scratch owner was allocated by the orchestrator
- **Total cards:** 1 | ✅ 1 | ❌ 0 | ⏸️ 0
- **Cards merged (shared root cause):** none; IMPL-1 carries OP-01 and OP-02 as planned

## Card results

| Card | Outcome | Evidence |
|------|---------|----------|
| `docs/impl-guides/operator-findings-20261006-1112-probe-external-temporary-storage-impl-guide-20261006-1114.md#IMPL-1` | implemented | Writer bytes committed verbatim as `df03b8cc`. OP-01: `python3 references/scratch_workspace.py run-probes --help` lists `[--capability {external-temporary-storage}]`. OP-02: `python3 -m unittest tests.test_managed_probe_entrypoint_contract`: `Ran 52 tests` `OK`; with the `capabilities=capabilities` forwarding reverted the new test fails (`AssertionError: 1 != 0`, verdict `refused`/`temp-root-contained`). `tests.test_scratch_workspace_contract` 96/96, `tests.test_probe_runner` 142/142, `tests.test_runtime_execution_contract` 325/325. Whole tree 4764/4764. |

## Card walk

| Point | Card | Test | Change applied (old → new) | Applied result |
|-------|------|------|-----------------------------|----------------|
| DoD 1 | `docs/impl-guides/operator-findings-20261006-1112-probe-external-temporary-storage-impl-guide-20261006-1114.md#IMPL-1` | OP-01 help reading | none — reading only | `cited, not covered` — option listed |
| DoD 2 | `docs/impl-guides/operator-findings-20261006-1112-probe-external-temporary-storage-impl-guide-20261006-1114.md#IMPL-1` | new entry-point test | forwarding present → reverted | `cited, not covered` — passes; reverted: fails `1 != 0` |
| DoD 3–6 | `docs/impl-guides/operator-findings-20261006-1112-probe-external-temporary-storage-impl-guide-20261006-1114.md#IMPL-1` | named modules; integrated whole-tree run; published quality block | none | `cited, not covered` — all exit 0 |

## Probe results

| Probe | Card | Target | Payload (old → new) | Command | Verdict | Reddened (set difference) |
|-------|------|--------|----------------------|---------|---------|---------------------------|

No managed `run-probes` row. The writer's revert check ran in its own worktree; runner verdicts belong to the independent verifier.

## Diff review evidence

```json
{"comment_decisions":[],"judgments":[{"decision":"pass","evidence":"The guide fixed one mechanism: forward the existing external-temporary-storage lease capability from the run-probes parser through _run_probes in references/scratch_workspace.py. The writer's one interpretive choice, a fixture in tests/test_managed_probe_entrypoint_contract.py that depends on containment because a nested git init under the in-tree temp root did not reproduce the refusal, is recorded as a deviation.","rule":"Think Before Coding","subject":"references/scratch_workspace.py run-probes --capability"},{"decision":"pass","evidence":"references/scratch_workspace.py adds one argparse option with a single choice and one capabilities parameter forwarded to ScratchWorkspace, the refusal-path closeout and the evidence payload; the lease, sandbox rule, child environment and teardown are reused unchanged.","rule":"Simplicity First","subject":"references/scratch_workspace.py one option and one forwarded parameter"},{"decision":"pass","evidence":"The worker receipt's actual_changed_paths are references/scratch_workspace.py, references/managed-probe-worktrees.md, tools/probe_runner.py and tests/test_managed_probe_entrypoint_contract.py, all inside the guide Scope; tools/protected_workspace.py and the documented command grammar are untouched.","rule":"Surgical Changes","subject":"writer diff limited to four declared paths"},{"decision":"pass","evidence":"run-probes --help now lists --capability {external-temporary-storage}; the writer showed the new test in tests/test_managed_probe_entrypoint_contract.py fails with the forwarding in references/scratch_workspace.py reverted; the integrated whole tree passes 4764 tests.","rule":"Goal-Driven Execution","subject":"OP-01 help reading and OP-02 entry-point test over references/scratch_workspace.py"}],"measurement":{"base":"10e895ecfecc8aa44fb5370f56bb5f3e16d9dc68","changed_paths":[{"base":{"blob_oid":"c6e389ff4c7cf476b62ed9eee75fc6a73df100c9","bytes":9139,"sha256":"77034df296e2fd09522c61c0e1f7c09ef96c914e1b76bcae541bff1122e52f99"},"head":{"blob_oid":"c2c57a398b4832a1a2d694f9671e24df090f2bd6","bytes":9311,"sha256":"03f250baa369c0661dddc0b991d5cebd26a1740816219064fa5f5c071eb2ee25"},"old_path":"references/managed-probe-worktrees.md","path":"references/managed-probe-worktrees.md","status":"M"},{"base":{"blob_oid":"7625fc19f7ac20e953278bb87883f0763895b12a","bytes":273567,"sha256":"02de3c7f6ae1eeb254432752c6cdc6b7b69180535d2e87021c7dc02cb5d10a69"},"head":{"blob_oid":"b6cc3879a3ea8258c4da13acfe0f2f8f77d18e5c","bytes":274237,"sha256":"2511d2eaa67ff4a9b835300bd3d5a4601034ee2466639ae2ebd7a7d5772e9a18"},"old_path":"references/scratch_workspace.py","path":"references/scratch_workspace.py","status":"M"},{"base":{"blob_oid":"bfb6864667641b4c1080c3104376629903ccf9c8","bytes":132385,"sha256":"2855cf9a2791936d1dc0766228c337ba53c65cbf4b9bbdecff0b3448fd1fe207"},"head":{"blob_oid":"701ef8df7638994b0dab444a9544cbdb219e644c","bytes":137848,"sha256":"fde5cdec1da27eade9d61c9fec5b32827c1af740a13d33e09d1e7280c9ad9531"},"old_path":"tests/test_managed_probe_entrypoint_contract.py","path":"tests/test_managed_probe_entrypoint_contract.py","status":"M"},{"base":{"blob_oid":"d00d3249f5bd6b61233e03ed42151082eb02e69a","bytes":148364,"sha256":"26a243b70985c397f6372a7bd37738b27bf55924e6c8c254bb98eb808c5911c0"},"head":{"blob_oid":"e9b7ea29651f91aa4d3efcbde4e993aa6f6ae4c3","bytes":148935,"sha256":"66e74b7f89f67208001170035ddd8fe9aef5e2212fcdce4c2fcc4a05baa99816"},"old_path":"tools/probe_runner.py","path":"tools/probe_runner.py","status":"M"}],"changed_source":[{"head":{"blob_oid":"b6cc3879a3ea8258c4da13acfe0f2f8f77d18e5c","bytes":274237,"sha256":"2511d2eaa67ff4a9b835300bd3d5a4601034ee2466639ae2ebd7a7d5772e9a18"},"metrics":{"code_lines":6204,"comment_lines":133,"comment_to_code":"133/6204","longest_comment_block":{"end":4450,"lines":9,"start":4442},"parser":"python-tokenize"},"path":"references/scratch_workspace.py","status":"M"},{"head":{"blob_oid":"701ef8df7638994b0dab444a9544cbdb219e644c","bytes":137848,"sha256":"fde5cdec1da27eade9d61c9fec5b32827c1af740a13d33e09d1e7280c9ad9531"},"metrics":{"code_lines":3097,"comment_lines":15,"comment_to_code":"15/3097","longest_comment_block":{"end":2514,"lines":3,"start":2512},"parser":"python-tokenize"},"path":"tests/test_managed_probe_entrypoint_contract.py","status":"M"},{"head":{"blob_oid":"e9b7ea29651f91aa4d3efcbde4e993aa6f6ae4c3","bytes":148935,"sha256":"66e74b7f89f67208001170035ddd8fe9aef5e2212fcdce4c2fcc4a05baa99816"},"metrics":{"code_lines":3062,"comment_lines":153,"comment_to_code":"153/3062","longest_comment_block":{"end":327,"lines":25,"start":303},"parser":"python-tokenize"},"path":"tools/probe_runner.py","status":"M"}],"head":"df03b8ccc444e0bd544ca1fb20e422dc39e74e49","repository_distribution":{"longest_comment_block":{"count":155,"max":142,"median":"3/1","p90":19},"ratio":{"count":155,"max":"170/161","median":"1/54","p90":"44/481"}},"schema":"review-diff-measurement-v1"},"schema":"review-evidence-v1"}
```

## Full-gate runs

```json
{"argv":["python3","tools/concurrent_test_run.py"],"ended_at":"2026-10-06T15:58:58Z","environment":{"ASYSTENT_REPRO_ROOT":"sha256:aa81b4f9ff8b93f811106746c58b662ad09affc9cc5641a2a2220f85570df770","CI":null,"LANG":"sha256:99fed2d548c2eb1022f4067f97fe838a2c3ea60ee0e0f53086788505c3ababad","LC_ALL":"sha256:99fed2d548c2eb1022f4067f97fe838a2c3ea60ee0e0f53086788505c3ababad","LC_CTYPE":"sha256:99fed2d548c2eb1022f4067f97fe838a2c3ea60ee0e0f53086788505c3ababad","LIFECYCLE_GATE_SCOPE":null,"LIFECYCLE_GATE_STAGED_PATHS":null,"NODE_OPTIONS":null,"NODE_PATH":null,"PATH":"sha256:90ea99ce266c84b1a989105eeb3f8cdd6266211acf5a5d807d79d11c19220666","PLUMBRULE_PYTHON":null,"PYTHONHASHSEED":null,"PYTHONHOME":null,"PYTHONPATH":"sha256:3895c8a25c55dc221adf84d40927bad50a07a688cd77a583c99cc062a25bd2ea","TZ":null,"VIRTUAL_ENV":null},"executables":{"python3":{"path":"/usr/local/Cellar/python@3.14/3.14.5/Frameworks/Python.framework/Versions/3.14/bin/python3.14","sha256":"4ce18cb186d0df2a429cc82827111f59798f3a6f3042420a0290ab87676910ad"}},"exit":0,"gates":["full regression"],"last_line":"Failing records:","log_bytes":9405,"log_sha256":"1a723c78bf0f57fca6b78301eb38e8ee593d6c517b91ee8dca07f7665cdd3289","measured":"df03b8ccc444e0bd544ca1fb20e422dc39e74e49","pythons":{"python3":{"distributions":28,"distributions_sha256":"cc9746487bb040f61cfe9cb3af2bd55083776aaefee0fb7f08814f07ba6cec7a","path":"/usr/local/Cellar/python@3.14/3.14.5/Frameworks/Python.framework/Versions/3.14/bin/python3.14","version":"3.14.5 (main, May 10 2026, 10:21:34) [Clang 17.0.0 (clang-1700.6.4.2)]"}},"schema":"full-gate-run-v1","started_at":"2026-10-06T14:42:52Z"}
```

Published quality block at `df03b8cc`: coverage floors, `finding_guard.py check`, `skill_payload_budget.py`, `ruff format --check`, `ruff check`, `mypy` and `shellcheck` all exit 0 (`integration/quality-block.txt`).

## Deviations from plan

1. The writer found that a naive Git-repository-under-temp test observed its mutation even inside `.scratch-child-tmp`, so it built the new fixture on a path that genuinely depends on containment; the refusal reproduces without the capability and is scored with it.
2. The writer launch call carried no effort selector and the alias resolved to `claude-sonnet-5`; tier honouring reads `mismatch`.
3. The `tools/probe_runner.py` module docstring now places the external-root sentence between "does not fire for it." and "It then reddens nothing", so that "It" reads less directly; wording only.

## Handoff
- Source: `docs/impl-guides/operator-findings-20261006-1112-probe-external-temporary-storage-impl-guide-20261006-1114.md`
- Scope: `docs/impl-guides/operator-findings-20261006-1112-probe-external-temporary-storage-impl-guide-20261006-1114.md#IMPL-1`
- State: `implemented`
- Evidence: `df03b8ccc444e0bd544ca1fb20e422dc39e74e49`; whole-tree 4764/4764
- Next: `/impl-verify docs/impl-guides/operator-findings-20261006-1112-probe-external-temporary-storage-impl-guide-20261006-1114.md docs/impl-guides/operator-findings-20261006-1112-probe-external-temporary-storage-impl-report-20261006-1801.md`
