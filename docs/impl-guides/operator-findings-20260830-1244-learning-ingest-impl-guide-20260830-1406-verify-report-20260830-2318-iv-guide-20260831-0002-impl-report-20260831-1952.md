# Implementation Report — operator-findings-20260830-1244-learning-ingest-impl-guide-20260830-1406-verify-report-20260830-2318-iv-guide-20260831-0002

**Delivery round:** 3 of 4
**Source:** `docs/impl-guides/operator-findings-20260830-1244-learning-ingest-impl-guide-20260830-1406-verify-report-20260830-2318-iv-guide-20260831-0002.md`, `none`

## Summary

- **Source guide:** `docs/impl-guides/operator-findings-20260830-1244-learning-ingest-impl-guide-20260830-1406-verify-report-20260830-2318-iv-guide-20260831-0002.md`
- **Source report:** `docs/impl-guides/operator-findings-20260830-1244-learning-ingest-impl-guide-20260830-1406-verify-report-20260830-2318.md`
- **Goal doc:** docs/impl-guides/operator-findings-20260830-1244-learning-ingest-impl-guide-20260830-1406-goal.md
- **First guide:** docs/impl-guides/operator-findings-20260830-1244-learning-ingest-impl-guide-20260830-1406.md
- **Parent cycle:** none — standalone goal
- **Severity floor:** medium
- **Start profile:** default
- **Invocation mode:** repair — **re-attestation under `references/runtime-execution.md` → `## Protected independent admission`**, whose recovery clause reads "Recover with a fresh implementation report from a writer, restoring an implementation writer as the terminal producer of that HEAD; never edit a committed report." Nine commits from an unrelated toolkit-contract lineage landed after `a9527a2` (the previous implementation report's commit), so no protected verifier could satisfy `final_head == expected_base == admitted HEAD` against it. This round re-measures the same three cards against the current tree and re-establishes an implementation writer as the terminal producer of HEAD. It writes no product code.
- **Verification feedback:** `docs/impl-guides/operator-findings-20260830-1244-learning-ingest-impl-guide-20260830-1406-verify-report-20260830-2318.md`
- **Previous verification-chain head:** `none`
- **Newest prior implementation evidence:** docs/impl-guides/operator-findings-20260830-1244-learning-ingest-impl-guide-20260830-1406-verify-report-20260830-2318-iv-guide-20260831-0002-impl-report-20260831-1016.md
- **Attempted card subset:** `docs/impl-guides/operator-findings-20260830-1244-learning-ingest-impl-guide-20260830-1406-verify-report-20260830-2318-iv-guide-20260831-0002.md#IMPL-01`, `docs/impl-guides/operator-findings-20260830-1244-learning-ingest-impl-guide-20260830-1406-verify-report-20260830-2318-iv-guide-20260831-0002.md#IMPL-02`, `docs/impl-guides/operator-findings-20260830-1244-learning-ingest-impl-guide-20260830-1406-verify-report-20260830-2318-iv-guide-20260831-0002.md#IMPL-03`
- **Worker terminal receipts:** none — this round launched no worker. One writer executed it end to end, in the target checkout, and that writer is the author of this report. `tools/worker_terminal_record.py` was not run, because a collector receipt would have to carry a `final_head`, and this writer's own final head is the commit that carries this report — a value that does not exist until after the collector could have run. The writer's terminal event follows that commit, which is precisely the ordering the recovery clause requires; the next verifier reads the writer's terminal evidence from its own runtime records, not from a receipt copied into this report.
- **Ownership result:** validated by construction — one writer, one owned path, and that path is this report itself. The global changed-path set between `b602a64892e6d5f9d8f688754f2271a8613f2281` and the result commit is exactly `{this report}`; no product, test, skill or reference file is modified by this round. Every mutation this report measures was applied in place and restored, and the tree was confirmed clean by `git status --porcelain` after each.
- **Result commit:** 7f50b11102b268798b1f6641ef1e2c22c01c9a01 — the commit that carries the three cards' implementation, confirmed an ancestor of the current base by `git merge-base --is-ancestor 7f50b11102b268798b1f6641ef1e2c22c01c9a01 HEAD` (exit 0). This round adds no code, so it declares no new code commit; its own report commit becomes the branch head and this writer's final head.
- **Toolkit version:** 12.0.1
- **Runtime and workspace mode:** shared working directory, single-agent sequential — one writer, no sub-agent launch call used. Claude Code on claude-opus-5. Python 3.14.5 from the pinned venv at `/tmp/claude-skills-learning-ingest-venv.bv9PHg`, Node v22.22.3 from `/usr/local/opt/node@22`, `CHROME_PATH` the pinned Chrome for Testing 151.0.7922.47.
- **Reasoning tier applied:** the guide plans IMPL-01 high, IMPL-02 standard, IMPL-03 high on the `default` start profile. **No per-card tier was resolved this round, because no per-card agent was launched**: one writer executed all three re-measurements in one session, so there is no per-agent model or effort to report and none is reconstructed. That writer resolved to model `claude-opus-5`; its effort is this session's own coordinate rather than a per-card one, and the session did not expose an effort value the writer could read back, so the effort half is recorded as unresolved rather than assumed.
- **Agent bases:** one writer; started HEAD `b602a64892e6d5f9d8f688754f2271a8613f2281`, equal to the expected base. The tree was clean at start (`git status --porcelain` empty), so the clean-ancestor recovery was not entered and no fast-forward was performed. No mismatch arose.
- **Routing receipt:** source `docs/impl-guides/operator-findings-20260830-1244-learning-ingest-impl-guide-20260830-1406-verify-report-20260830-2318.md`; target subset IV-01, IV-02, IV-03; route single writer in the shared target checkout, no sub-agent; authority the writer itself, with the independent verdict reserved to a fresh `/impl-verify`; capability full-route worker protocol transport, digest `sha256:8a36796370c3429b8dd7d9bc906cb8d09e2e23d943023d40a71186bfa2065d5c` recomputed from `/Users/botmateusz/workspaces/claude/claude-skills/references/worker-execution-protocol.md` and matched before work; expected base `b602a64892e6d5f9d8f688754f2271a8613f2281`; started HEAD the same; workspace shared; execution owner `writer:iv-reattestation`; verdict owner the fresh `/impl-verify` that follows; no fallback, no escalation. Admission for this round is the recovery clause named under **Invocation mode**, not a machine-issued admission.
- **Cost vector:** tokens `unavailable` — the runtime exposed no native token count to this writer; money `unavailable` for the same reason. Wall clock, measured locally: Node block 258 s of gate commands (`npm ci`, audit policy, `timeout 900 npm run test` 107 s, bare `npm run test` 101 s, `npm run test:coverage` 42 s, format, lint); Python block 310 s for `tools/concurrent_test_run.py` plus the five coverage floors, guard, budget, Ruff, mypy and shellcheck; card-walk mutations 13 applied, run and restored. Coordination: 0 launches, 0 handoffs, 0 waits on peers, 0 retries — there were no peers. Prompt/context bytes: this round changes no mandatory invocation-path file, so no mandatory family's budget moves — its single added path is a report under `docs/impl-guides/`, which no skill's invocation set contains. Derived live for the record with CLAUDE.md's own one-liner over `families.json` and `context-budget.json`: `delivery` 127,591 B against its 137,000 B ceiling, `review` 115,828 B against its 124,000 B ceiling, `experience` 124,856 B against 144,000 B, `memory` 76,195 B against 85,000 B, `design` 51,416 B against 57,000 B. Every figure is unchanged by this round.
- **Baseline tests:** Python 1,860 tests across 46 modules; Node 371 tests. **This is not the count the previous implementation report recorded** (Python 1,850): the +10 arrived with the nine unrelated toolkit-contract commits between `a9527a2` and `b602a64`, not from this round.
- **Final tests:** Python 1,860 tests across 46 modules (+0 new); Node 371 tests, 366 pass, 0 fail, 5 skipped (+0 new). This round writes no test, so both counts are unchanged and no count dropped.
- **Branch coverage (changed files):** not applicable as a changed-file measurement — this round changes no source file. All five published floors were measured whole from the combined dataset and are green: `references/finding_guard.py` 92% (floor 91), `tools/*` 84% (floor 83), `references/scratch_workspace.py` 83% (floor 83), `references/review-cycle-phase-contract.py` 85% (floor 85), `references/learning_report_guard.py` 98% (floor 95). Node coverage receipt `design-prototype/node-coverage-receipt/v1`, status `passed`, 371 tests, evidence digest `sha256:b637fb3613d451981d67e653d7e73f96d2f8a926df339253b030ff8196f79ed6`.
- **Mutation score (changed files):** not measured as a score, and no percentage is claimed. 13 distinct falsifying mutations were applied, run and restored first-hand by this writer, and every one is recorded row by row in `## Card walk`. Each restore was verified by SHA-256 digest **and** by an empty `git status --porcelain` for its path.
- **Managed-probe capacity evidence:** not applicable — no managed workspace was allocated this round, so there are no limits, no estimate, no observed bytes and no owner concurrency to record. The reason is structural: the managed route pins an exact 40-character commit, and every mutation this round measures is an in-place edit of the committed tree that must be observed against that same tree and then restored. There was no uncommitted work needing isolation, because this round writes only its own report.
- **Managed-probe owner closeout:** no owner was allocated; there is nothing to close out.
- **Source-integrity evidence:** measured in the target checkout immediately before staging, each with its command — worktrees beyond the primary checkout 5 (`git worktree list --porcelain | grep -c '^worktree '` = 6, including this checkout); `impl-save/*` tag count 0 (`git tag --list 'impl-save/*' | wc -l`); `worktree-wf_*` branch count 0 (`git for-each-ref --format='%(refname)' 'refs/heads/worktree-wf_*' | wc -l`); tracked-list bytes 87,951 (`git ls-files | wc -c`); untracked-list bytes 0 (`git ls-files --others --exclude-standard | wc -c`); index-list bytes 144,701 (`git ls-files --stage | wc -c`); refs 82 (`git for-each-ref | wc -l`); stashes 0 (`git stash list | wc -l`). No local or shared Git configuration, ref, or Git-administration file was modified by this round, and no foreign worktree was touched.
- **Final post-join global audit:** `python3 references/scratch_workspace.py audit --repo . --assert-clean --json` was **not run**, because no managed workspace was allocated for it to audit. The equivalent whole-tree check that was run is `python3 references/finding_guard.py check --root . --base HEAD` → `finding guard: ok (821 findings, 563 cards, 131 open); 769 artifacts in scope, 769 Git-visible, 0 changed since the base`, exit 0.
- **Total cards:** 3 | ✅ 3 | ❌ 0 | ⏸️ 0
- **Cards merged (shared root cause):** none — the three cards own disjoint surfaces

## Target findings and severity

| ID | Severity | State |
|---|---|---|
| `IV-01` | medium | implemented, re-measured at the current base, awaiting independent verification |
| `IV-02` | medium | implemented, re-measured at the current base, awaiting independent verification |
| `IV-03` | medium | implemented, re-measured at the current base, awaiting independent verification |

## Card readings at the current base

Each card's `#### Reading at guide time` block was re-run by this writer against
`b602a64892e6d5f9d8f688754f2271a8613f2281`. These readings are this report's primary evidence; the
previous round's recorded values were not relied on.

| Card (this guide) | Value at emission | Value now | Command |
|---|---|---|---|
| IMPL-01 | `claude=1` with `BLOCKED: Claude native record is missing writer_terminal_evidence`; `codex=1` with `BLOCKED: Codex native record is missing accepted_model` | `claude=0`, `codex=0`, and both emitted records pass `--validate` with exit 0 | `python3 tools/protected_runtime_record.py --runtime claude --native "$CLAUDE" --state state.json` and the same for `--runtime codex --native "$CODEX"`, against a real Claude sub-agent transcript and a real Codex rollout |
| IMPL-02 | `status=0` — the gate marker is deleted and the test still passes | `status=1` — the same deletion now fails the named test on `contract_defects(SKILL, fixture)` with `terminal-state-shape` and `proposal-branch-shape` | the finding's own `Read how`, verbatim, then `git checkout -- memory-curate/SKILL.md` |
| IMPL-03 | `test=124` (killed at the 900 s bound); `coverage=1` with `COVERAGE_CHILD_TIMEOUT` | `test=0` in 107 s, 371 tests, 366 pass, 0 fail, 5 skipped; `coverage=0` in 42 s, receipt status `passed` | `timeout 900 npm run test; echo "test=$?"` and `npm run test:coverage; echo "coverage=$?"` from `design-prototype/tools` |

The `#IMPL-01` reading needed one deviation of form, not of substance, recorded in
`## Deviations from plan`: the admitted-state file was written to a scratch directory outside the
repository rather than to the repository root, so the target checkout stayed clean. The command
shape is otherwise verbatim.

The two native records read were a real Claude sub-agent transcript
(`agentId` `aa583254b85e12d4e`, parent `sessionId` `62976c6f-bd5c-496e-8b30-a87ba1feb7a2` — the two
differ, so the record proves which one the producer took) and a real Codex rollout
(`session_meta.id` `01a057d0-fb06-7e02-acf5-02ef8a614390`). The Claude adapter derived
`accepted_model` `claude-opus-5`, `accepted_effort` `xhigh`, `no_history_run_id`
`aa583254b85e12d4e` — the `agentId`, never the parent session — and one writer row with
`terminal_state` `complete`. The Codex adapter derived `accepted_model` `gpt-5.6-luna` and
`accepted_effort` `xhigh` from their real `payload` locations, `no_history_run_id`
`01a057d0-fb06-7e02-acf5-02ef8a614390`, and one writer row from the rollout's `task_complete`
event. The cross-runtime handover was driven end to end as well —
`--runtime claude-code --native <Claude transcript> --writer-runtime codex --writer-native <Codex rollout>`
exited 0, its record passed `--validate` with exit 0, and the emitted
`verifier_resolved_model` / `verifier_resolved_effort` were `claude-opus-5` / `high` from the
verifier file while the sole admitted writer owner came from the Codex file. The writer's own
`gpt-5.6-luna` / `xhigh` did not reach either verifier coordinate.

## Card results

| Card | Outcome | Evidence |
|------|---------|----------|
| `docs/impl-guides/operator-findings-20260830-1244-learning-ingest-impl-guide-20260830-1406-verify-report-20260830-2318-iv-guide-20260831-0002.md#IMPL-01` | implemented | 7f50b11102b268798b1f6641ef1e2c22c01c9a01; re-measured at `b602a64892e6d5f9d8f688754f2271a8613f2281` — the producer read a real Claude sub-agent transcript and a real Codex rollout at exit 0 where both refused at emission, and the cross-runtime handover produced one record that `--validate` accepted at exit 0; `python3 -m unittest tests.test_protected_runtime_record` 17 tests OK; strongest falsification, applied and restored by this writer: deleting the `agentId` term from the Claude run-id chain turns 8 distinct tests red including `test_claude_transcript_yields_agent_id_not_parent_session`, restore byte-exact to sha256 97eceb3ad55946bb483540c8ab3ae64de535eb96febec5b4cb6996d4fac8d41b |
| `docs/impl-guides/operator-findings-20260830-1244-learning-ingest-impl-guide-20260830-1406-verify-report-20260830-2318-iv-guide-20260831-0002.md#IMPL-02` | implemented | 7f50b11102b268798b1f6641ef1e2c22c01c9a01; re-measured at `b602a64892e6d5f9d8f688754f2271a8613f2281` — the source finding's own `Read how` prints `status=1` against its `Value at emission` of `status=0`, measured first-hand by this writer, with `memory-curate/SKILL.md` restored to sha256 4e9e5de401e4c8d7e3845888a455a0aa6c99c1fd2b932db318ada4784b911047 and `git status --porcelain memory-curate/SKILL.md` empty; module `Ran 6 tests`, `OK` on the restored tree |
| `docs/impl-guides/operator-findings-20260830-1244-learning-ingest-impl-guide-20260830-1406-verify-report-20260830-2318-iv-guide-20260831-0002.md#IMPL-03` | implemented | 7f50b11102b268798b1f6641ef1e2c22c01c9a01; re-measured at `b602a64892e6d5f9d8f688754f2271a8613f2281` — the command CLAUDE.md publishes, bare `npm run test`, exited **0 in 101 s**, and the finding's own wrapped form `timeout 900 npm run test` exited **0 in 107 s** where it was killed at 124 at emission; `npm run test:coverage` exited 0 in 42 s where it exited 1 on `COVERAGE_CHILD_TIMEOUT`; 371 tests, 366 pass, 0 fail, 5 skipped |

Fix level: no fix was applied this round. All three cards were implemented at
`7f50b11102b268798b1f6641ef1e2c22c01c9a01`; this round re-measures them and adds only its own
report, so the protocol's occurrence-count rung is not entered.

## Gates

Every row's state is read from that command's own exit code, captured to its own named marker file
and read back from that file. Node 22 was first on `PATH`, `PYTHONPATH` unset, `CHROME_PATH` the
pinned Chrome for Testing. The Node block and the Python block were run serially, never
overlapping, because the host's load average had spiked above 200 earlier in the session from
unrelated work.

| Gate | Command | Exit | State |
|---|---|---:|---|
| Python full regression | `python3 tools/concurrent_test_run.py` | 1 | **red** — 1,860 tests in 308.2 s across 46 modules, 1 module failed with 3 failures; all three attributed below, none caused by this round |
| Coverage floor — finding_guard | `python3 -m coverage report --include='references/finding_guard.py' --fail-under=91` | 0 | green (92%) |
| Coverage floor — tools | `python3 -m coverage report --include='tools/*' --fail-under=83` | 0 | green (84%) |
| Coverage floor — scratch_workspace | `python3 -m coverage report --include='references/scratch_workspace.py' --fail-under=83` | 0 | green (83%) |
| Coverage floor — phase contract | `python3 -m coverage report --include='references/review-cycle-phase-contract.py' --fail-under=85` | 0 | green (85%) |
| Coverage floor — learning_report_guard | `python3 -m coverage report --include='references/learning_report_guard.py' --fail-under=95` | 0 | green (98%) |
| Lossless finding guard | `python3 references/finding_guard.py check --root . --base HEAD` | 0 | green — 821 findings, 563 cards, 131 open; 769 artifacts, 769 Git-visible, 0 changed since the base |
| Skill payload budget | `python3 tools/skill_payload_budget.py` | 0 | green |
| Ruff format | `python3 -m ruff format --check .` | 0 | green |
| Ruff check | `python3 -m ruff check .` | 0 | green |
| mypy | `python3 -m mypy` | 0 | green |
| shellcheck | `git ls-files -z -- '*.sh' \| xargs -0 shellcheck --severity=error` | 0 | green |
| Node — install | `npm ci` | 0 | green |
| Node — audit evidence policy | `node quality/check-npm-audit.js "$NPM_AUDIT_RAW" --stderr … --exit-status … --normalized-output …` | 0 | green — raw `npm audit --json` exit 0; policy accepted 0 advisory paths with 0 approved exceptions |
| Node — package test (published form) | `npm run test` | 0 | green, 101 s — resolves to `node quality/run-node-tests.js`; 371 tests, 366 pass, 0 fail, 5 skipped |
| Node — package test (finding's wrapped form) | `timeout 900 npm run test` | 0 | green, 107 s — the `#IMPL-03` reading, run verbatim |
| Node — native coverage | `npm run test:coverage` | 0 | green, 42 s; receipt `status: passed`, 371 tests |
| Node — format | `npm run format:check` | 0 | green |
| Node — lint | `npm run lint` | 0 | green |
| Foreign-target gate | `tests.test_foreign_repo_gate`, inside the full regression | 0 | green |
| Report-staged contract re-run | the modules `grep -l tracked_markdown_records tests/*.py` names, with this report staged | 1 | 3 failures, all pre-existing and none naming this report; full row in `### Staged gate re-runs` |
| Exact lifecycle gate | staged-role dispatch on this report | 0 | green — `disposition: exact`, role `implementation`; full row in `### Staged gate re-runs` |
| Holistic regression audit | — | — | **not run — verifier-owned.** A fresh `/impl-verify` owns it, and this report does not claim it. |

### The three Python failures, attributed by measurement

All three live in `tests.test_report_content_contract` and all three name **committed, immutable
reports from earlier rounds**. This round changes no tracked file other than adding its own report,
so it can neither cause nor repair them.

| Failure | Names | Attribution |
|---|---|---|
| `ChainHeadInImplementationReportsTests.test_no_post_rule_report_violates_the_chain_head_rule` | `…-iv-guide-20260831-0002-impl-report-20260831-1016.md` | **pre-existing.** That report's `Previous verification-chain head` names `…-verify-report-20260830-2318.md`, which is a verification report of the **first** guide, not of the IV guide the report itself implements. `chain_head_violates` requires `none` or a verification report of the report's own guide. The report is committed and immutable. |
| `ChainHeadInImplementationReportsTests.test_the_pre_rule_corpus_would_have_failed_and_is_load_bearing` | the same report, via the `leaked` assertion | **pre-existing**, and the same defect seen from the other side: the assertion is `leaked == {}`, and the same 1016 report is the sole member. It cannot be discharged by any later artifact, because the subject is that committed file's own text. |
| `DirectProtectedAdmissionInVerificationReportsTests.test_every_post_rule_verification_report_has_one_valid_direct_record` | `…-impl-guide-20260830-1406-verify-report-20260830-2318.md` | **pre-existing.** Round 1's `BLOCKED` verification report carries neither a valid direct receipt nor the narrow pre-admission blocked form. Immutable; only a later lifecycle artifact can discharge it. |

**These reds are reported, not waived.** The runner's exit code is 1 and this report does not claim
otherwise. This report adds no fourth failure: its `Previous verification-chain head` is `none`,
which `chain_head_violates` admits, and the staged re-run recorded in `## Deviations from plan` is
what proves that rather than predicting it.

The load-induced `tests.test_scratch_workspace_contract` flake the previous round recorded did
**not** recur: that module ran green inside this round's concurrent run.

## Target delta and closure boundary

| Quantity | Before attempt | After implementation report |
|---|---:|---:|
| O(n) global open refs | 131 | 131 |
| target IV open refs | 3 | 3 |
| target OP open refs | 0 | 0 |
| target EFF open refs | 0 | 0 |
| left(n) | [] | [] |
| entered(n) | [] | [] |
| effect queue | [] | [] |
| implementation reports for this attempt | 1 | 2 |
| verification reports for this guide | 0 | 0 |
| outcome reports | 0 | 0 |

No finding was silently closed or entered. The global open count is 131 rather than the 127 the
previous round recorded; the difference arrived with the nine unrelated commits, not with this
round.

## Card walk

One row per edge and scenario bullet of all three cards, 17 in total. Every `match` row below was
applied, run and restored **by this writer** at `b602a64892e6d5f9d8f688754f2271a8613f2281`; no row
is carried forward from the previous round. Each restore was verified twice — by SHA-256 digest and
by an empty `git status --porcelain` for the path — and each mutated module was re-run after
restore to confirm it returned to green.

| Point | Card | Test | Change applied (old → new) | Applied result |
|-------|------|------|-----------------------------|----------------|
| `edge 1 — agentId, never the parent sessionId` | `docs/impl-guides/operator-findings-20260830-1244-learning-ingest-impl-guide-20260830-1406-verify-report-20260830-2318-iv-guide-20260831-0002.md#IMPL-01` | `tests.test_protected_runtime_record.ProtectedRuntimeRecordTests.test_claude_transcript_yields_agent_id_not_parent_session` | `or _first_text(records, "agentId")` → line deleted from the Claude run-id chain | `match` — 8 tests went red including the named one, exit 1; restored to sha256 97eceb3ad55946bb483540c8ab3ae64de535eb96febec5b4cb6996d4fac8d41b, module green again |
| `edge 2 — turn_aborted yields blocked and still validates` | `docs/impl-guides/operator-findings-20260830-1244-learning-ingest-impl-guide-20260830-1406-verify-report-20260830-2318-iv-guide-20260831-0002.md#IMPL-01` | `tests.test_protected_runtime_record.ProtectedRuntimeRecordTests.test_codex_rollout_aborted_last_turn_is_blocked_and_still_validates` | `terminal = "blocked"` → `terminal = "complete"` under `elif kind == "turn_aborted":` | `match` — exactly the named test went red, exit 1; restored byte-exact, module green again |
| `edge 3 — admitted writer absent from the native evidence is refused` | `docs/impl-guides/operator-findings-20260830-1244-learning-ingest-impl-guide-20260830-1406-verify-report-20260830-2318-iv-guide-20260831-0002.md#IMPL-01` | `tests.test_protected_runtime_record.ProtectedRuntimeRecordTests.test_writer_evidence_still_binds_owners_runtimes_and_pairing` | `if not _text(owner) or owner not in native_writers:` → `if not _text(owner):` | `match` — exactly the named test went red, exit 1; restored byte-exact, module green again |
| `edge 4 — a writer's model or effort can never leak into verifier_resolved_*` | `docs/impl-guides/operator-findings-20260830-1244-learning-ingest-impl-guide-20260830-1406-verify-report-20260830-2318-iv-guide-20260831-0002.md#IMPL-01` | `tests.test_protected_runtime_record.ProtectedRuntimeRecordTests.test_reading_a_verifier_coordinate_from_the_writer_file_is_refused` | `native = adapter.read_verifier(native_path)` → `native = adapter.read_verifier(writer_native_path)` | `match` — 3 tests went red including the named one and `test_cross_runtime_handover_produces_one_validating_record`, exit 1; restored byte-exact. The same single applied change also discharges scenario 2 below; it was applied once and reported in both rows rather than counted twice. |
| `edge 5 — a file with neither shape exits 1 naming the FIRST missing coordinate` | `docs/impl-guides/operator-findings-20260830-1244-learning-ingest-impl-guide-20260830-1406-verify-report-20260830-2318-iv-guide-20260831-0002.md#IMPL-01` | `tests.test_protected_runtime_record.ProtectedRuntimeRecordTests.test_unreadable_native_shapes_name_the_first_missing_coordinate` | `ADAPTER_COORDINATES` order: `WRITER_COORDINATE` and `"issued_at"` swapped | `match` — exactly the named test went red, exit 1; restored byte-exact, module green again. The previous round reported this bullet needed a fixture missing both trailing coordinates before it could be observed; that fixture is committed, and the mutation is observable here on the first attempt. |
| `scenario 1 (unit) — real Claude fixture yields agentId; real Codex fixture yields model and effort from payload` | `docs/impl-guides/operator-findings-20260830-1244-learning-ingest-impl-guide-20260830-1406-verify-report-20260830-2318-iv-guide-20260831-0002.md#IMPL-01` | `tests.test_protected_runtime_record.ProtectedRuntimeRecordTests.test_codex_rollout_reads_model_and_effort_from_payload` | two separate mutations: (a) the `payload.collaboration_mode.settings.model` descent deleted from `_codex_model`; (b) the `payload.get("effort")` read deleted from `_codex_effort` | `match` — each mutation independently turned exactly the named test red, exit 1; both restored byte-exact and the module returned to green after each. The `agentId` half of this bullet is the edge-1 row above. |
| `scenario 2 (integration) — cross-runtime handover produces one record --validate accepts` | `docs/impl-guides/operator-findings-20260830-1244-learning-ingest-impl-guide-20260830-1406-verify-report-20260830-2318-iv-guide-20260831-0002.md#IMPL-01` | `tests.test_protected_runtime_record.ProtectedRuntimeRecordTests.test_cross_runtime_handover_produces_one_validating_record` | `native = adapter.read_verifier(native_path)` → `native = adapter.read_verifier(writer_native_path)` (the same single applied change as edge 4) | `match` — the named test went red on the model/effort mismatch the card predicts. Unmutated, this writer additionally drove the real handover end to end at exit 0 with `--validate` exit 0. |
| `edge 1 — ONE and SEVERAL still exercise every proposal row; reading SKILL only for the marker is a coverage trade` | `docs/impl-guides/operator-findings-20260830-1244-learning-ingest-impl-guide-20260830-1406-verify-report-20260830-2318-iv-guide-20260831-0002.md#IMPL-02` | `tests.test_memory_curate_terminal_gate.MemoryCurateTerminalGateTests.test_blocked_payload_names_every_proposal_path_and_guide_me_input` | `memory-curate/SKILL.md`: `\| Affected paths (exact, enumerated) \|` → `\| Affected paths \|` | `match` — renaming one shipped contract column turned the named test red plus 2 siblings, exit 1, proving the per-proposal assertions bind to the shipped header rather than to the test's own build; restored to sha256 4e9e5de401e4c8d7e3845888a455a0aa6c99c1fd2b932db318ada4784b911047 with `git status --porcelain` empty |
| `edge 2 — a prose-only skill edit around the terminal block leaves the test green` | `docs/impl-guides/operator-findings-20260830-1244-learning-ingest-impl-guide-20260830-1406-verify-report-20260830-2318-iv-guide-20260831-0002.md#IMPL-02` | `tests.test_memory_curate_terminal_gate` (all 6) | `memory-curate/SKILL.md`: `The row is a request for a decision, not permission to apply it.` → `This row requests a decision; it is not permission to apply one.` | `match` — the bullet predicts **no** change of state and none occurred: exit 0 with the one-line edit confirmed present on disk. This is the bullet's own assertion satisfied, not an empty falsification: an unchanged green is what the bullet asserts. Restored byte-exact. |
| `edge 3 — the empty fixture still yields exactly one COMPLETE and no BLOCKED` | `docs/impl-guides/operator-findings-20260830-1244-learning-ingest-impl-guide-20260830-1406-verify-report-20260830-2318-iv-guide-20260831-0002.md#IMPL-02` | `tests.test_memory_curate_terminal_gate.MemoryCurateTerminalGateTests.test_empty_and_proposal_fixtures_have_exactly_one_terminal_marker` | `memory-curate/SKILL.md`: `Terminal disposition: complete — no operator decision` → `Terminal disposition: done — no operator decision` | `match` — 3 tests went red including the named one, exit 1; restored byte-exact with `git status --porcelain` empty |
| `scenario 1 (unit) — deleting the gate marker fails the test; restoring it passes` | `docs/impl-guides/operator-findings-20260830-1244-learning-ingest-impl-guide-20260830-1406-verify-report-20260830-2318-iv-guide-20260831-0002.md#IMPL-02` | `tests.test_memory_curate_terminal_gate.MemoryCurateTerminalGateTests.test_blocked_payload_names_every_proposal_path_and_guide_me_input` | `memory-curate/SKILL.md`: `Terminal disposition: BLOCKED — unresolved operator gate` → `Terminal disposition: complete` | `match`, and this is the exact reversal the source finding demanded: 2 tests went red including the named one, exit 1, against a `Value at emission` of `status=0`. The failure names `contract_defects(SKILL, fixture)` returning `terminal-state-shape` and `proposal-branch-shape`, so the assertion's subject really is the shipped skill. Restored: digest matches, `git status --porcelain` empty, `Ran 6 tests`, `OK`. |
| `edge 1 — a child ignoring SIGTERM is still reaped, and the failure says which signal ended it` | `docs/impl-guides/operator-findings-20260830-1244-learning-ingest-impl-guide-20260830-1406-verify-report-20260830-2318-iv-guide-20260831-0002.md#IMPL-03` | `design-prototype/tools/quality/run-node-tests.js` bound, observed through `npm run test` | `const NODE_TEST_BUDGET_MS = 1_200_000;` → `const NODE_TEST_BUDGET_MS = 3_000;` | `match` — `npm run test` exited 1 in 4 s with `NODE_TEST_BUDGET_EXCEEDED: the Node package test exceeded its 3000 ms budget and was stopped; its process group was ended by SIGTERM.`; restored to sha256 bda8c1e87d7636ba3a9405f96c136a016503fdba81074dccd2b13e85a3401a97 with `git status --porcelain` empty |
| `edge 2 — on a platform without process groups the bound degrades to the direct child, stated not silent` | `docs/impl-guides/operator-findings-20260830-1244-learning-ingest-impl-guide-20260830-1406-verify-report-20260830-2318-iv-guide-20260831-0002.md#IMPL-03` | `design-prototype/tools/quality/run-node-tests.js` `GROUP_SIGNALS_SUPPORTED` disclosure | none applied | `cited, not covered` — **not a runner verdict.** The host is macOS, where process groups exist, so the degraded branch cannot be entered without falsifying the platform itself. Two named independent mechanisms hold the bullet: the `GROUP_SIGNALS_SUPPORTED` constant's own stated disclosure, and the precedent it follows in the nested coverage spawn. Repeated in `## Deviations from plan`. |
| `edge 3 — a run finishing just inside the budget exits 0 with no diagnostic noise` | `docs/impl-guides/operator-findings-20260830-1244-learning-ingest-impl-guide-20260830-1406-verify-report-20260830-2318-iv-guide-20260831-0002.md#IMPL-03` | `npm run test` end to end | none applied — the bullet asserts the unmutated behaviour | `match` — the published bare `npm run test` exited **0 in 101 s** against a 1,200,000 ms budget, `# fail 0`, and its log carries no `NODE_TEST_BUDGET` diagnostic. The bound is a failure path here, exactly as the bullet requires. |
| `edge 4 — the nested 300000 ms coverage bound is neither replaced nor shadowed, and the two failures stay distinguishable` | `docs/impl-guides/operator-findings-20260830-1244-learning-ingest-impl-guide-20260830-1406-verify-report-20260830-2318-iv-guide-20260831-0002.md#IMPL-03` | `design-prototype/tools/test/quality/executable-quality.test.js` (`NODE_TEST_BUDGET_MS >= 2 * COVERAGE_PACKAGE_BUDGET_MS`) | none applied | `cited, not covered` — **not a runner verdict.** Two named independent mechanisms hold it: the committed inequality assertion, which fails the gate if the outer budget could ever shadow the inner one, and the two distinct error codes `NODE_TEST_BUDGET_EXCEEDED` and `COVERAGE_CHILD_TIMEOUT`, whose messages name the "Node package test" and the "coverage command" respectively. Repeated in `## Deviations from plan`. |
| `scenario 1 (unit) — an injected over-long spawn fails with a message naming the budget and the group kill` | `docs/impl-guides/operator-findings-20260830-1244-learning-ingest-impl-guide-20260830-1406-verify-report-20260830-2318-iv-guide-20260831-0002.md#IMPL-03` | `design-prototype/tools/quality/run-node-tests.js` bound, observed through `npm run test` | `const NODE_TEST_BUDGET_MS = 1_200_000;` → `const NODE_TEST_BUDGET_MS = 3_000;` (the same applied change as edge 1) | `match` — the named failure was produced in 4 s and names both its own budget and the SIGTERM that ended the process group; restore byte-exact. Applied once and reported in both rows rather than counted twice. |
| `scenario 2 (integration) — the exact command CLAUDE.md publishes runs to completion and exits 0; changing the published command turns the contract test red` | `docs/impl-guides/operator-findings-20260830-1244-learning-ingest-impl-guide-20260830-1406-verify-report-20260830-2318-iv-guide-20260831-0002.md#IMPL-03` | `design-prototype/tools/test/quality/executable-quality.test.js` → `the published gate block IS the bounded package command, with no wrapper this file assumes` | `CLAUDE.md` published block: `npm run test` → `timeout 900 npm run test` | `match`, both halves measured by this writer: unmutated, the named test is `ok 1` / `# pass 1` and the published command itself exits 0 (row `edge 3` above); mutated, node exits 1 with `not ok 1` / `# fail 1` and the message `the block must publish the outer Node command bare and once`. `CLAUDE.md` restored byte-exact to sha256 f960aec3d0ad0c18d06849961ade062148fa5bea071a165410d4d31c99cb5f03 with `git status --porcelain` empty. |

## Probe results

| Probe | Card | Target | Payload (old → new) | Command | Verdict | Reddened (set difference) |
|-------|------|--------|----------------------|---------|---------|---------------------------|

Zero rows, and this report makes no claim of managed-workspace evidence anywhere. No managed
workspace was allocated, so `run-probes` was never invoked and there is nothing to report here.
Every mutation this round measured was applied in place and restored, and each is a `## Card walk`
row above.

## Architectural changes

None. This round adds no mechanism, changes no interface and refactors nothing. The two mechanisms
this guide introduced — the separated verifier-receipt and writer-terminal evidence paths in
`tools/protected_runtime_record.py`, and the code-owned bound on the outer Node package test in
`design-prototype/tools/quality/run-node-tests.js` — were delivered at
`7f50b11102b268798b1f6641ef1e2c22c01c9a01` and are unchanged. This report re-measures them; it does
not touch them.

## Warnings

- The two `ChainHeadInImplementationReportsTests` failures cannot be discharged by any later
  implementation report, including this one. Their subject is the committed text of
  `…-impl-report-20260831-1016.md`, which is immutable. They will stay red until a lifecycle
  artifact that is allowed to speak about a committed report addresses them — which is verifier or
  IV work, not writer work. This report deliberately does not attempt it.
- `design-prototype/tools/README.md:70` still describes `CHROME_PATH` as being for `dump-dom.js`
  only; it also selects the Node gate's browser. Outside every card's declared scope, unchanged.
- `test/comments/panel-controls.test.js` still selects with `PUPPETEER_EXECUTABLE_PATH` and falls
  back to `/Applications/Google Chrome.app`.
- The nested coverage pass has thin headroom against its 300 s ceiling on a loaded host. This
  round measured the whole `npm run test:coverage` at 42 s on a quieter host, so the margin was
  comfortable here, but the previous round's 234 s reading stands as the loaded-host figure.

## CLAUDE.md Changes Made

None. `CLAUDE.md` was mutated once as the `scenario 2` falsification for `#IMPL-03` and restored
byte-exact to sha256 f960aec3d0ad0c18d06849961ade062148fa5bea071a165410d4d31c99cb5f03; `git status
--porcelain` was empty afterwards. No durable edit was made to it.

## Deviations from plan

1. **This round implements nothing.** The guide plans three cards across three parallel
   workstreams; this round launches no agent and writes no product code, because all three cards
   were already implemented at `7f50b11102b268798b1f6641ef1e2c22c01c9a01`. The deviation is
   authorized by name: `references/runtime-execution.md` → `## Protected independent admission`
   requires that no commit land between the last writer's terminal event and admission, and nine
   commits from an unrelated toolkit-contract lineage landed after the previous implementation
   report was committed at `a9527a2`. Its remedy is exactly "a fresh implementation report from a
   writer, restoring an implementation writer as the terminal producer of that HEAD; never edit a
   committed report." That is what this report is.
2. **`Previous verification-chain head` is `none`, where the previous round wrote a path.** The
   previous report named `…-verify-report-20260830-2318.md`, which is a verification report of the
   **first** guide, not of the IV guide it implements — the defect
   `test_no_post_rule_report_violates_the_chain_head_rule` reports. This IV guide has never been
   verified, so its chain head is `none` and this report records that. `Verification feedback`
   still names the 2318 report, because that verification is genuinely what produced this IV
   guide's findings; the two fields are not synonyms here, and conflating them is what produced
   the failure.
3. **`Result commit` declares the code commit, not this report's commit.** This round produces no
   code, so it declares `7f50b11102b268798b1f6641ef1e2c22c01c9a01`, the commit carrying the three
   cards' implementation, and states in the same cell that its own report commit becomes the branch
   head and this writer's final head.
4. **The `#IMPL-01` admitted-state file was written outside the repository.** The finding's
   `Read how` says "From the repository root … write an admitted-state file `state.json`". Writing
   it there would have left an untracked file in the target checkout and made the source-integrity
   reading untruthful. It was written to a scratch directory instead and passed by absolute path;
   the command shape is otherwise verbatim, and `untracked-list bytes 0` above is the consequence.
5. **`#IMPL-03` edge 2 and edge 4 are `cited, not covered`, not runner verdicts.** Neither can be
   falsified on this host without falsifying the platform or deleting a committed assertion; each
   is held by two named independent mechanisms, given in its own row. This is the disposition the
   protocol reserves for exactly that case, and it is repeated here as the protocol requires.
6. **No `worker-terminal-receipt-v1` was collected.** There was one writer and no worker, and a
   collector receipt would have to declare a `final_head` that does not exist until after the
   commit this writer's terminal event follows. Recording a stale head would reproduce the exact
   defect this round exists to repair.
7. **One measurement was re-taken after a reading error of my own.** The first run of `scenario 2`
   for `#IMPL-03` captured `${pipestatus[1]}` outside a subshell pipeline, so the value printed was
   `grep`'s status rather than node's. The mutation was re-applied and re-run with node's exit code
   captured directly; the row above reports the second, correct reading (`node_exit=1`). The first
   reading is discarded rather than reported.

### Staged gate re-runs

Recorded after `git add` of this report alone, per CLAUDE.md's rule that a gate whose input
includes the round's own artifacts is measured with those artifacts staged.

| Gate | Command | Exit | Result |
|---|---|---:|---|
| Report-staged contract modules | `python3 -m unittest tests.test_falsifiable_card_contract tests.test_goal_loop_contract tests.test_finding_guard tests.test_lightweight_contract tests.test_review_cycle_change_brief_contract tests.test_runtime_execution_contract tests.test_report_content_contract` — the modules `grep -l tracked_markdown_records tests/*.py` names, excluding `tests/contract_support.py` | 1 | 737 tests, 3 failures, **all three the pre-existing ones attributed above** and none naming this report. This run is why the table below it is short: the first staged run named **this report five times**, and every one of those was a real defect in it — a `Total cards` count of 3 against 6 `## Card results` rows, because the `## Card readings at the current base` table's first column was also a backticked `#IMPL-` ref and `CARD_RESULTS_ROW` counted it; and a `Cost vector` field naming no prompt/context byte dimension, which failed three separate cost-vector assertions at once. Both were repaired and re-measured, not waived. |
| Exact lifecycle gate | `python tools/lifecycle_gate_dispatch.py --root /private/tmp/claude-skills-learning-ingest-20260830-continuation --path <this report> --execute` | 0 | green — `disposition: exact`, role `implementation`, `parse_shape: handoff+results`, `reasons: []`; the five derived gates `lossless`, `markdown-finding-reader`, `markdown-falsifiability-reader`, `markdown-report-reader`, `markdown-runtime-reader` all ran, 598 tests, all OK |
| Lossless check | `python3 references/finding_guard.py check --root . --base HEAD` | 0 | green — 821 findings, 563 cards, 131 open; 770 artifacts in scope, 770 Git-visible, 1 changed since the base (this report, staged) |

## Failed / skipped cards

None. All three cards are `implemented` and each was re-measured first-hand at the current base.

## Follow-up

- **Verify next:** in a fresh session run
  `/impl-verify docs/impl-guides/operator-findings-20260830-1244-learning-ingest-impl-guide-20260830-1406-verify-report-20260830-2318-iv-guide-20260831-0002.md docs/impl-guides/operator-findings-20260830-1244-learning-ingest-impl-guide-20260830-1406-verify-report-20260830-2318-iv-guide-20260831-0002-impl-report-20260831-1952.md`
  using this exact implementation-report path; never discover or substitute it. **No commit may
  land between this report's commit and that verifier's admission** — that is the failure this
  round repaired, and a tenth unrelated commit would reproduce it exactly.
- The two immutable-report failures named under `### The three Python failures` are open work this
  report cannot close. They belong in the next verification's findings.

## Code-owned cost evidence

Native token and money counts were not exposed by the runtime to this writer and are therefore
omitted rather than estimated. Locally counted, discharged by number: 13 falsifying mutations
applied, run and restored; 21 gate commands executed with their exit codes captured to named
markers; 3 card readings re-run verbatim; 1 writer; 0 sub-agent launches; 0 retries; 0 managed
workspaces allocated. Wall clock is given in the `Cost vector` cell above.

## Handoff

- Source: `docs/impl-guides/operator-findings-20260830-1244-learning-ingest-impl-guide-20260830-1406-verify-report-20260830-2318-iv-guide-20260831-0002.md`
- Scope: `docs/impl-guides/operator-findings-20260830-1244-learning-ingest-impl-guide-20260830-1406-verify-report-20260830-2318-iv-guide-20260831-0002.md#IMPL-01`, `docs/impl-guides/operator-findings-20260830-1244-learning-ingest-impl-guide-20260830-1406-verify-report-20260830-2318-iv-guide-20260831-0002.md#IMPL-02`, `docs/impl-guides/operator-findings-20260830-1244-learning-ingest-impl-guide-20260830-1406-verify-report-20260830-2318-iv-guide-20260831-0002.md#IMPL-03`
- State: `implemented`
- Evidence: `7f50b11102b268798b1f6641ef1e2c22c01c9a01`; strongest test command `python3 -m unittest tests.test_protected_runtime_record` (17 tests OK) together with the three re-run card readings in `## Card readings at the current base`
- Next: `/impl-verify docs/impl-guides/operator-findings-20260830-1244-learning-ingest-impl-guide-20260830-1406-verify-report-20260830-2318-iv-guide-20260831-0002.md docs/impl-guides/operator-findings-20260830-1244-learning-ingest-impl-guide-20260830-1406-verify-report-20260830-2318-iv-guide-20260831-0002-impl-report-20260831-1952.md`
