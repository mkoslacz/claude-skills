# Implementation Report — outcome recovery eligibility, repair 1

**Delivery round:** `none` outside a Review Cycle
**Source:** `docs/impl-guides/operator-findings-20261005-2313-recovery-partial-source-eligibility-impl-guide-20261005-2321.md`, `docs/impl-guides/operator-findings-20261005-2313-recovery-partial-source-eligibility-verify-report-20261006-0336.md`

## Summary
- **Source guide:** `docs/impl-guides/operator-findings-20261005-2313-recovery-partial-source-eligibility-impl-guide-20261005-2321.md`
- **Source report:** `docs/audits/operator-findings-20261005-2313-recovery-partial-source-eligibility.md`
- **Goal doc:** none
- **First guide:** none
- **Parent cycle:** none
- **Severity floor:** medium
- **Start profile:** default
- **Invocation mode:** repair: `IMPL-1`
- **Verification feedback:** `docs/impl-guides/operator-findings-20261005-2313-recovery-partial-source-eligibility-verify-report-20261006-0336.md`
- **Previous verification-chain head:** `docs/impl-guides/operator-findings-20261005-2313-recovery-partial-source-eligibility-verify-report-20261006-0336.md`
- **Newest prior implementation evidence:** `docs/impl-guides/operator-findings-20261005-2313-recovery-partial-source-eligibility-impl-report-20261006-0236.md`
- **Attempted card subset:** `docs/impl-guides/operator-findings-20261005-2313-recovery-partial-source-eligibility-impl-guide-20261005-2321.md#IMPL-1`
- **Worker terminal receipts:** wave 1 (2 receipts) `[{"actual_changed_paths":["references/outcome-measurement-recovery.md","tests/outcome_recovery_fixture.py","tests/test_outcome_measurement_recovery_refusals.py","tools/outcome_measurement_recovery.py"],"cards":["IMPL-1"],"collector_status":"normal","expected_base":"ad636b6681d4429d9c5c6f1c88235edc3ce81e9c","final_head":"e22c44990bc909dd1af14f035e32918e8e88218d","owner":"ac5d1286782d1a9fe","schema":"worker-terminal-receipt-v1","terminal_state":"complete","workspace_closeout":"clean"},{"actual_changed_paths":[],"cards":[],"collector_status":"no-op","expected_base":"e22c44990bc909dd1af14f035e32918e8e88218d","final_head":"e22c44990bc909dd1af14f035e32918e8e88218d","owner":"orchestrator:integration","schema":"worker-terminal-receipt-v1","terminal_state":"complete","workspace_closeout":"clean"}]`
- **Integration writer:** wave 1: `python3 tools/round_evidence.py capture --root . --expected-base e22c44990bc909dd1af14f035e32918e8e88218d --integration-owner orchestrator:integration`, a no-op: the repair writer's bytes were committed verbatim.
- **Ownership result:** `round_evidence.py collect --guide <guide> --wave 1 --cards IMPL-1 --verification <verification> --capture w1.json --capture integration.json --admitted-head e22c44990bc909dd1af14f035e32918e8e88218d` exited 0. Writer `ac5d1286782d1a9fe` owns the four changed paths; the changed-path set `ad636b66..e22c4499` equals the validated union. Evidence: `~/.local/share/plumbrule/delivery-evidence/toolkit-recovery-partial-source-20261005/repair1/`.
- **Wave gate exit status:** wave 1: 0 (collect exit 0; tier honouring `agree`)
- **Installation:** `not applicable` — no `*/SKILL.md` changed
- **Result commit:** `e22c44990bc909dd1af14f035e32918e8e88218d`
- **Toolkit version:** 15.5.0
- **Runtime and workspace mode:** claude-code (CLI in host tmux, Remote Control). Repair writer launch call: `Agent` (`general-purpose`, `model: sonnet`, background); `wave_driver.py prepare … --cards IMPL-1 --verification <verification>` rendered the brief (41,752 B, SHA-256 `beb9e6a1…ffe53535`) unchanged, including its Repair feedback section bound to the verification digest. Workspace: a dedicated detached toolkit worktree at `ad636b66` (`scratchpad/tkw2`), used by this writer only. Serial integration by the orchestrator on branch `claude/recovery-partial-source-20261005`, fast-forwarded into the shared checkout.
- **Reasoning tier applied:** Agent 1 at `standard`/`default`; declared `claude-sonnet-5-5`/`xhigh`, launched with alias `sonnet` on `Agent` (no effort selector); native `claude-sonnet-5`/`high`; `tier_honouring.py report` printed `agree`. Orchestrator `claude-opus-5-5`.
- **Agent bases:** Agent 1 reported `ad636b6681d4429d9c5c6f1c88235edc3ce81e9c`, clean.
- **Routing receipt:** Repair admitted from the exact verification head `docs/impl-guides/operator-findings-20261005-2313-recovery-partial-source-eligibility-verify-report-20261006-0336.md` (IMPL-1 `partial`). Implementation by one writer at standard/default, `advisory`; integration and mechanical evidence by the orchestrator `claude-opus-5-5`. No fallback, no escalation.
- **Cost vector:** Tokens: repair writer 184,745 subagent tokens (harness result); orchestrator unavailable. Money: unavailable. Wall clock: repair writer 2,073.1 s; whole-tree run 2,889.4 s suite time (gate-run 06:08:15Z–06:56:29Z); OP-01 public prepare about 12 min, concurrent with the whole-tree run. Coordination: 1 writer launch, 0 retries, 0 operator gates. Prompt/context bytes: repair writer brief 41,752 B, read once.
- **Baseline tests:** admitted recorded baseline 4750 tests across 98 modules at `0ee9ed9b` (ancestor; identical command); the previous attempt's integrated run read 4761 at `162b0120`.
- **Final tests:** `Ran 4763 tests in 2889.4s across 98 modules (0 failed)` — exit 0 (+2 new), empty `Failing records:`, measured at `e22c44990bc909dd1af14f035e32918e8e88218d`
- **Branch coverage (changed files):** published floors all exit 0: finding_guard 94% (91), tools/* 88% (83), scratch_workspace 87% (83), review-cycle-phase-contract 88% (85), learning_report_guard 98% (95); `tools/outcome_measurement_recovery.py` 91%.
- **Mutation score (changed files):** N/A — no mutation tool in the published block; the writer's revert check is in Card walk
- **Managed-probe capacity evidence:** not applicable — no managed run-probes owner was allocated
- **Managed-probe owner closeout:** not applicable
- **Source-integrity evidence:** measured in the shared checkout at `e22c4499`:
  - `git worktree list --porcelain | grep -c '^worktree '`: 117 entries, 116 beyond the primary, including this cycle's three orchestrator-created scratch worktrees (`scratchpad/tk`, `scratchpad/tkw`, `scratchpad/tkw2`).
  - `git tag --list 'impl-save/*' | wc -l`: 1, pre-existing; none created.
  - `git branch --list 'worktree-wf_*' | wc -l`: 97, pre-existing; none created.
  - `git status --porcelain` in the shared checkout lists only four pre-existing untracked files, unread and unchanged.
- **Final post-join global audit:** not run — no managed scratch owner was allocated
- **Total cards:** 1 | ✅ 1 | ❌ 0 | ⏸️ 0
- **Cards merged (shared root cause):** none

## Card results

| Card | Outcome | Evidence |
|------|---------|----------|
| `docs/impl-guides/operator-findings-20261005-2313-recovery-partial-source-eligibility-impl-guide-20261005-2321.md#IMPL-1` | implemented | Repair bytes committed verbatim as `e22c4499`. OP-01: `python3 tools/outcome_measurement_recovery.py prepare --request <dir>/request.json --context <dir>/context.json` from the shared checkout at `e22c4499`, `<dir>` = `~/.local/share/plumbrule/delivery-evidence/asystent-alpha-acceptance-20261001/continuation-20261005-claude-opus55/prepare-compat-e22c4499/` (retained request with only `directory` changed), consumer `97efea1a` clean before and after: exit 0, empty stderr, `context.json` written (SHA-256 `7c43eb2f…bf727d`; not a launch). OP-02: `python3 -m unittest tests.test_outcome_measurement_recovery_refusals tests.test_round_close_outcome_recovery_2.PartialSourceRecoveryTests`: `Ran 22 tests in 285.989s` `OK` and `Ran 1 test in 119.740s` `OK`; with the producer reverted to `ad636b66` the two new refusal tests fail. Whole tree 4763/4763. |

## Card walk

| Point | Card | Test | Change applied (old → new) | Applied result |
|-------|------|------|-----------------------------|----------------|
| Feedback case 1 | `docs/impl-guides/operator-findings-20261005-2313-recovery-partial-source-eligibility-impl-guide-20261005-2321.md#IMPL-1` | `tests.test_outcome_measurement_recovery_refusals.PartialSourceEligibilityRefusalTests.test_goal_root_with_no_selected_finding_refuses` | scope check `<=` → `==` the Goal Source reports | `cited, not covered` — passes; with the producer at `ad636b66` it fails (refused for measurements instead of scope) |
| Feedback case 2 | `docs/impl-guides/operator-findings-20261005-2313-recovery-partial-source-eligibility-impl-guide-20261005-2321.md#IMPL-1` | `tests.test_outcome_measurement_recovery_refusals.PartialSourceEligibilityRefusalTests.test_exclusion_row_outside_goal_roots_refuses` | exclusion rows naming a report outside the Goal Source reports: ignored → refused | `cited, not covered` — passes; at `ad636b66` `ValueError not raised` |
| DoD 1 | `docs/impl-guides/operator-findings-20261005-2313-recovery-partial-source-eligibility-impl-guide-20261005-2321.md#IMPL-1` | OP-01 public prepare (Card results) | none — reading only | `cited, not covered` — exit 0, context written |
| DoD 2–6 | `docs/impl-guides/operator-findings-20261005-2313-recovery-partial-source-eligibility-impl-guide-20261005-2321.md#IMPL-1` | targeted modules; integrated whole-tree run; published quality block | none | `cited, not covered` — all exit 0 |

## Probe results

| Probe | Card | Target | Payload (old → new) | Command | Verdict | Reddened (set difference) |
|-------|------|--------|----------------------|---------|---------|---------------------------|

No managed `run-probes` row. The previous verification recorded every managed probe over these modules as `refused` (`temp-root-contained`: the fixtures build Git repositories under a temporary root the probe places inside its own worktree); the writer's revert check ran in its own worktree and is recorded in Card walk.

## Diff review evidence

```json
{"comment_decisions":[{"decision":"Explains why cards 4 and 5 gain a second selected finding: every Goal root must keep a selected finding while its original one is excluded.","judgment":"legitimate-why","lines":3,"path":"tests/outcome_recovery_fixture.py","start":510}],"judgments":[{"decision":"pass","evidence":"The verification feedback named exactly two uncovered OP-01 cases, and OP-01 fixes both readings: selected source paths equal the Goal Source reports, and an exclusion row naming a report outside the Goal is refused. tools/outcome_measurement_recovery.py implements exactly those two predicates; no competing interpretation arose.","rule":"Think Before Coding","subject":"tools/outcome_measurement_recovery.py scope equality and foreign exclusion rows"},{"decision":"pass","evidence":"tools/outcome_measurement_recovery.py replaces one subset operator with equality against a goal_roots set and adds one conjunct over the root's exclusion rows; no helper or abstraction. tests/test_outcome_measurement_recovery_refusals.py adds two tests reusing the existing assert_refuses and fixture builders.","rule":"Simplicity First","subject":"tools/outcome_measurement_recovery.py two predicate changes"},{"decision":"pass","evidence":"The worker receipt's actual_changed_paths are tools/outcome_measurement_recovery.py, references/outcome-measurement-recovery.md, tests/outcome_recovery_fixture.py and tests/test_outcome_measurement_recovery_refusals.py, all within the guide Scope; the fixture change only gives roots 3 and 7 a selected second finding so the positive test remains a legal partial selection.","rule":"Surgical Changes","subject":"repair diff limited to four declared paths"},{"decision":"pass","evidence":"Public prepare from the shared checkout at e22c4499 on the unchanged consumer exits 0 and writes a context; the writer showed both new tests in tests/test_outcome_measurement_recovery_refusals.py fail with the producer reverted to ad636b66 and pass with the repair; the whole tree passes 4763 tests.","rule":"Goal-Driven Execution","subject":"OP-01 public prepare and OP-02 refusal tests over tools/outcome_measurement_recovery.py"}],"measurement":{"base":"ad636b6681d4429d9c5c6f1c88235edc3ce81e9c","changed_paths":[{"base":{"blob_oid":"efb3bc82c13162aa1e46a338797cdfad3ea0d49d","bytes":8101,"sha256":"f1fe10e5695aa1b921261b40f44bcca75ca5bf2adfa2003b9962d13aa4d36a17"},"head":{"blob_oid":"37527c1d70b5fc97b6f31cb5339786bd230e4455","bytes":8232,"sha256":"1d068a51069f7caab26efb50ba4712c42e52837d7ab33b27a77d788cf0ca87aa"},"old_path":"references/outcome-measurement-recovery.md","path":"references/outcome-measurement-recovery.md","status":"M"},{"base":{"blob_oid":"a87ef846fdcc376fd52ef8ebf6817ed815d86271","bytes":20970,"sha256":"dadf9e0a41b0afd052ba3b2371ad2e662ff51ab60a38c65c7c99b0e349184e24"},"head":{"blob_oid":"315d0bf2ee29ee22e248f10a73e1c0516def15bc","bytes":21240,"sha256":"d8a46107ee70ee33e4510c8fefa76366c62ad5df7e01af5577e48766e744afe3"},"old_path":"tests/outcome_recovery_fixture.py","path":"tests/outcome_recovery_fixture.py","status":"M"},{"base":{"blob_oid":"9bf680b50d2c2ea319dca5043c2762fe7eb67c7b","bytes":26225,"sha256":"338d9f380ed390291d77612c969b44a6c1a0da2bb69c7cc5bbab5b44371ab23b"},"head":{"blob_oid":"76fe287742b1e2660f27c8eece2eef38f146d2fc","bytes":27759,"sha256":"279059bc8cd278d06980ec029aa09e7879f15715bd4435424c201985485aaace"},"old_path":"tests/test_outcome_measurement_recovery_refusals.py","path":"tests/test_outcome_measurement_recovery_refusals.py","status":"M"},{"base":{"blob_oid":"4cc30fe0bc5a1505cd8bd0168ca92f89c8229048","bytes":70341,"sha256":"81ae42904ea175bef9b53528e08a51214dd2df6af28270465e4cf239c379ea80"},"head":{"blob_oid":"8370f2509c2a29f0b763565baa7310de6ef08d4b","bytes":70583,"sha256":"02a3e419ddf68c056678a976426ad7ade3259510940774dd9eb4342871cd66d6"},"old_path":"tools/outcome_measurement_recovery.py","path":"tools/outcome_measurement_recovery.py","status":"M"}],"changed_source":[{"head":{"blob_oid":"315d0bf2ee29ee22e248f10a73e1c0516def15bc","bytes":21240,"sha256":"d8a46107ee70ee33e4510c8fefa76366c62ad5df7e01af5577e48766e744afe3"},"metrics":{"code_lines":496,"comment_lines":3,"comment_to_code":"3/496","longest_comment_block":{"end":512,"lines":3,"start":510},"parser":"python-tokenize"},"path":"tests/outcome_recovery_fixture.py","status":"M"},{"head":{"blob_oid":"76fe287742b1e2660f27c8eece2eef38f146d2fc","bytes":27759,"sha256":"279059bc8cd278d06980ec029aa09e7879f15715bd4435424c201985485aaace"},"metrics":{"code_lines":616,"comment_lines":4,"comment_to_code":"4/616","longest_comment_block":{"end":41,"lines":2,"start":40},"parser":"python-tokenize"},"path":"tests/test_outcome_measurement_recovery_refusals.py","status":"M"},{"head":{"blob_oid":"8370f2509c2a29f0b763565baa7310de6ef08d4b","bytes":70583,"sha256":"02a3e419ddf68c056678a976426ad7ade3259510940774dd9eb4342871cd66d6"},"metrics":{"code_lines":1776,"comment_lines":7,"comment_to_code":"7/1776","longest_comment_block":{"end":28,"lines":3,"start":26},"parser":"python-tokenize"},"path":"tools/outcome_measurement_recovery.py","status":"M"}],"head":"e22c44990bc909dd1af14f035e32918e8e88218d","repository_distribution":{"longest_comment_block":{"count":155,"max":142,"median":"3/1","p90":19},"ratio":{"count":155,"max":"170/161","median":"1/54","p90":"44/481"}},"schema":"review-diff-measurement-v1"},"schema":"review-evidence-v1"}
```

## Full-gate runs

```json
{"argv":["python3","tools/concurrent_test_run.py"],"ended_at":"2026-10-06T06:56:29Z","environment":{"ASYSTENT_REPRO_ROOT":"sha256:aa81b4f9ff8b93f811106746c58b662ad09affc9cc5641a2a2220f85570df770","CI":null,"LANG":"sha256:99fed2d548c2eb1022f4067f97fe838a2c3ea60ee0e0f53086788505c3ababad","LC_ALL":"sha256:99fed2d548c2eb1022f4067f97fe838a2c3ea60ee0e0f53086788505c3ababad","LC_CTYPE":"sha256:99fed2d548c2eb1022f4067f97fe838a2c3ea60ee0e0f53086788505c3ababad","LIFECYCLE_GATE_SCOPE":null,"LIFECYCLE_GATE_STAGED_PATHS":null,"NODE_OPTIONS":null,"NODE_PATH":null,"PATH":"sha256:90ea99ce266c84b1a989105eeb3f8cdd6266211acf5a5d807d79d11c19220666","PLUMBRULE_PYTHON":null,"PYTHONHASHSEED":null,"PYTHONHOME":null,"PYTHONPATH":"sha256:3895c8a25c55dc221adf84d40927bad50a07a688cd77a583c99cc062a25bd2ea","TZ":null,"VIRTUAL_ENV":null},"executables":{"python3":{"path":"/usr/local/Cellar/python@3.14/3.14.5/Frameworks/Python.framework/Versions/3.14/bin/python3.14","sha256":"4ce18cb186d0df2a429cc82827111f59798f3a6f3042420a0290ab87676910ad"}},"exit":0,"gates":["full regression"],"last_line":"Failing records:","log_bytes":9405,"log_sha256":"acdebca7ca24796825ea1204deaff03fde585756e0187109ec487373440df371","measured":"e22c44990bc909dd1af14f035e32918e8e88218d","pythons":{"python3":{"distributions":28,"distributions_sha256":"cc9746487bb040f61cfe9cb3af2bd55083776aaefee0fb7f08814f07ba6cec7a","path":"/usr/local/Cellar/python@3.14/3.14.5/Frameworks/Python.framework/Versions/3.14/bin/python3.14","version":"3.14.5 (main, May 10 2026, 10:21:34) [Clang 17.0.0 (clang-1700.6.4.2)]"}},"schema":"full-gate-run-v1","started_at":"2026-10-06T06:08:15Z"}
```

Published quality block at `e22c4499`: coverage floors, `finding_guard.py check`, `skill_payload_budget.py`, `ruff format --check`, `ruff check`, `mypy` and `shellcheck` all exit 0 (`repair1/quality-block.txt`).

## Deviations from plan

1. `PartialSourceFixture` gives roots 3 and 7 a second finding (`root_counts` override) that a card selects, so the positive fixture stays a legal partial selection under the repaired equality rule; the excluded findings are unchanged.
2. The repair writer's launch call carried no effort selector.
3. The managed mutation-probe route cannot measure these Git-fixture tests (`temp-root-contained`); revert evidence is the writer's own worktree run.

## Handoff
- Source: `docs/impl-guides/operator-findings-20261005-2313-recovery-partial-source-eligibility-impl-guide-20261005-2321.md`
- Scope: `docs/impl-guides/operator-findings-20261005-2313-recovery-partial-source-eligibility-impl-guide-20261005-2321.md#IMPL-1`
- State: `implemented`
- Evidence: `e22c44990bc909dd1af14f035e32918e8e88218d`; whole-tree 4763/4763; OP-01 public prepare exit 0
- Next: `/impl-verify docs/impl-guides/operator-findings-20261005-2313-recovery-partial-source-eligibility-impl-guide-20261005-2321.md docs/impl-guides/operator-findings-20261005-2313-recovery-partial-source-eligibility-impl-report-20261006-0857.md`
