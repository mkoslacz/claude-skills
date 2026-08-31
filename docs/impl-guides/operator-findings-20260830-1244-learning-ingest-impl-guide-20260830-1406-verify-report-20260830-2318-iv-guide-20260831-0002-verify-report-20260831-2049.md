# Implementation Verification Report

**Delivery round:** 3 of 4
**Source:** `docs/impl-guides/operator-findings-20260830-1244-learning-ingest-impl-guide-20260830-1406-verify-report-20260830-2318-iv-guide-20260831-0002.md`, `docs/impl-guides/operator-findings-20260830-1244-learning-ingest-impl-guide-20260830-1406-verify-report-20260830-2318-iv-guide-20260831-0002-impl-report-20260831-1952.md`, `none`

## Verification moment
- **Date:** 2026-08-31 20:49:11
- **Branch:** wip/20260830-2116-learning-ingest
- **Commit:** `ba0f4e35feb83d30cd09cbcf084e85e65ed04909` — docs: re-attest the learning-ingest IV round at the current head [IMPL-01, IMPL-02, IMPL-03]
- **Impl guide:** `docs/impl-guides/operator-findings-20260830-1244-learning-ingest-impl-guide-20260830-1406-verify-report-20260830-2318-iv-guide-20260831-0002.md`
- **Implementation report:** `docs/impl-guides/operator-findings-20260830-1244-learning-ingest-impl-guide-20260830-1406-verify-report-20260830-2318-iv-guide-20260831-0002-impl-report-20260831-1952.md`
- **Goal doc:** `docs/impl-guides/operator-findings-20260830-1244-learning-ingest-impl-guide-20260830-1406-goal.md`
- **First guide:** `docs/impl-guides/operator-findings-20260830-1244-learning-ingest-impl-guide-20260830-1406.md`
- **Parent cycle:** none — standalone goal
- **Severity floor:** medium
- **Start profile:** default
- **Previous verification-chain head:** none
- **Attempted cards:** `docs/impl-guides/operator-findings-20260830-1244-learning-ingest-impl-guide-20260830-1406-verify-report-20260830-2318-iv-guide-20260831-0002.md#IMPL-01`, `docs/impl-guides/operator-findings-20260830-1244-learning-ingest-impl-guide-20260830-1406-verify-report-20260830-2318-iv-guide-20260831-0002.md#IMPL-02`, `docs/impl-guides/operator-findings-20260830-1244-learning-ingest-impl-guide-20260830-1406-verify-report-20260830-2318-iv-guide-20260831-0002.md#IMPL-03`
- **Source reports:** `docs/impl-guides/operator-findings-20260830-1244-learning-ingest-impl-guide-20260830-1406-verify-report-20260830-2318.md`, `docs/audits/operator-findings-20260830-1244-learning-ingest.md`
- **Reviewer:** Claude (impl-verify skill)
- **Toolkit version:** 12.0.1
- **Reasoning tier applied:** this verifier ran the `independent verification` / `final` class at tier `high`, start profile `default`, model `claude-opus-5`, effort `xhigh`, both read from its own launch receipt's assistant records rather than from configuration. The final implementing rung read from `docs/impl-guides/operator-findings-20260830-1244-learning-ingest-impl-guide-20260830-1406-verify-report-20260830-2318-iv-guide-20260831-0002-impl-report-20260831-1952.md`: tier `not stated` — that report resolves no per-card tier because it launched no per-card agent — start profile `default`, model `claude-opus-5`, effort `not stated`, the report recording the effort half as unresolved rather than assumed. This verifier's rung is therefore at least as strong as the implementing rung on every component that is stated, and never `economy`.
- **Protected admission:** complete; `resolved_model=claude-opus-5`; `resolved_effort=xhigh`; `expected_base=ba0f4e35feb83d30cd09cbcf084e85e65ed04909`; `no_history_run_id=a365ea2cf0cbdd03c`; `execution_owner=execution:a365ea2cf0cbdd03c`; `verdict_owner=verdict:a365ea2cf0cbdd03c`
- **Routing receipt:** source `docs/impl-guides/operator-findings-20260830-1244-learning-ingest-impl-guide-20260830-1406-verify-report-20260830-2318.md` and `docs/audits/operator-findings-20260830-1244-learning-ingest.md`; open set 131 global refs before and after this verification, of which 3 are this guide's target IVs; route freshly launched no-history sub-agent through `Workflow(script) -> agent(prompt, {model, effort})` — the plain `Agent(...)` call refuses on `accepted_effort` with the narrow pre-admission blocked disposition and was not used; authority `final`; capability full-route worker-protocol transport, digest `sha256:8a36796370c3429b8dd7d9bc906cb8d09e2e23d943023d40a71186bfa2065d5c` recomputed from `/Users/botmateusz/workspaces/claude/claude-skills/references/worker-execution-protocol.md` and matched before work; rung `high`/`claude-opus-5`/`xhigh`; expected base `ba0f4e35feb83d30cd09cbcf084e85e65ed04909`; started HEAD `ba0f4e35feb83d30cd09cbcf084e85e65ed04909`, equal, so no clean-ancestor fast-forward was entered; workspace shared target checkout for reading and gates, four disposable managed worktrees for every mutation; execution owner `execution:a365ea2cf0cbdd03c`; verdict owner `verdict:a365ea2cf0cbdd03c`; no fallback, no escalation.
- **Cost vector:** tokens `unavailable` and money `unavailable` — this runtime exposed no native token or spend count to this verifier, and neither is estimated. Wall clock measured locally: Python full regression 329.5 s; five coverage floors, lossless guard, payload budget, Ruff format, Ruff check, mypy and shellcheck 61 s together; Node block 268 s (`npm ci`, audit-evidence policy, `npm run test` 119 s, `npm run test:coverage` 42 s, `npm run format:check`, `npm run lint`); five managed-probe invocations 61 s. Coordination: 0 sub-agent launches made by this verifier, 0 handoffs, 0 waits on peers, 0 retries; 1 admitted writer, already terminal before admission. Counted locally: 5 managed-probe allocations, 4 admitted and 1 refused before allocation, 4 product mutations applied and restored byte-identically, 21 gate commands with exit codes captured to named markers, 3 card readings re-run verbatim, 2 protected-admission records produced and validated. Prompt/context bytes: this round adds one file under `docs/impl-guides/`, which no skill's invocation set contains, so no mandatory family's budget moves; derived live from the current tree with CLAUDE.md's own budget one-liner over `families.json` and `context-budget.json`, `delivery` is 127,591 B against its 137,000 B ceiling, `review` 115,828 B against 124,000 B, `experience` 124,856 B against 144,000 B, `memory` 76,195 B against 85,000 B and `design` 51,416 B against 57,000 B, every figure unchanged by this verification.
- **Managed-probe capacity evidence:** limits identical on all five invocations — `--max-live-owners 1`, `--max-managed-bytes 2000000000`, `--min-free-bytes 5000000000`. Conservative estimate 25,567,232 allocated bytes over 22,639,225 logical bytes, method verbatim: `git ls-tree blob sizes rounded to filesystem allocation unit 4096, plus directory/.git overhead; repository line-ending config expands=False; CRLF worst case (every LF doubled) applied to 0 paths; $Id$ keyword worst case applied to 0 paths; working-tree-encoding worst case (four bytes per code point plus a byte-order mark) applied to 0 paths; 0 declared checkout filters neutralized per command (none), so every filtered path — a Git LFS pointer file included — materializes as its raw blob at exactly this size; sparse checkout enabled=False; 0 submodule entries counted as empty directories; live declared spec/overlay bytes, symlink targets, and parent directories rounded to filesystem allocation unit 4096`. Observed managed allocation 0 B before and 25,034,752 B after each admitted allocation, returning to 0 B at closeout; free bytes 26,239,201,280 -> 26,215,510,016, 26,286,354,432 -> 26,260,975,616, 26,285,572,096 -> 26,260,332,544 and 26,283,241,472 -> 26,258,006,016. Live-owner concurrency was exactly 1 throughout: each invocation observed `live_owners_before` empty and `live_owners_after` holding only its own owner, and the four owners ran strictly serially. One refusal is retained as evidence rather than worked around: `managed checkout capacity admission refused: estimate-unavailable:invalid probe semantics before allocation: PROBE-NODE: predicted-test-unknown: ... names no test defined under tests/`, which allocated nothing and is the measurement behind `IV-03`.
- **Managed-probe owner closeout:** `verifier:r3-independent-a` `{"clean": true, "lease_absent": true, "owner": "verifier:r3-independent-a", "path_absent": true, "proof_error": null, "registration_absent": true}`; `verifier:r3-independent-b` `{"clean": true, "lease_absent": true, "owner": "verifier:r3-independent-b", "path_absent": true, "proof_error": null, "registration_absent": true}`; `verifier:r3-independent-c` `{"clean": true, "lease_absent": true, "owner": "verifier:r3-independent-c", "path_absent": true, "proof_error": null, "registration_absent": true}`; `verifier:r3-independent-d` `{"clean": true, "lease_absent": true, "owner": "verifier:r3-independent-d", "path_absent": true, "proof_error": null, "registration_absent": true}`. `verifier:r3-independent-node` allocated nothing, so it has no closeout.
- **Source-integrity evidence:** measured in the target checkout after the last probe and before staging, each with its command — `git status --porcelain` empty; `git rev-parse HEAD` `ba0f4e35feb83d30cd09cbcf084e85e65ed04909`, unchanged from admission; `git rev-parse HEAD^{tree}` and `git write-tree` both `d3b1f508dce6eaa98fc467d8f98ba92e6ab7238a`, so head tree equals index tree; tracked-list bytes 88,121 (`git ls-files | wc -c`); untracked-list bytes 0 (`git ls-files --others --exclude-standard | wc -c`) — the five probe specs were written under `probe-specs-verifier-r3/` and removed, which this zero confirms; index-list bytes 144,921 (`git ls-files --stage | wc -c`); refs 82 (`git for-each-ref | wc -l`); stashes 0; worktrees 6 (`git worktree list --porcelain | grep -c '^worktree '`); `impl-save/*` tags 0; `worktree-wf_*` branches 0; local configuration 481 bytes (`git config --local --list | wc -c`). No local or shared Git configuration, ref, or Git-administration file was modified, and no foreign worktree was touched.
- **Final post-join global audit:** `python3 /Users/botmateusz/workspaces/claude/claude-skills/references/scratch_workspace.py audit --repo /private/tmp/claude-skills-learning-ingest-20260830-continuation --assert-clean --json` exited 0 with `"managed_path_count":0`, `"managed_registered_count":0`, `"allocated_bytes":0`, `"logical_bytes":0`, `"rows":[]`, `"violations":[]`, `"duplicate_owners":[]`, `"private_object_stores":[]` and `"registry_path_divergence":[]`.

## Protected independent admission

```json
{"admission_started_at":"2026-08-31T18:30:37.141Z","admitted_writer_rows":[{"final_head":"ba0f4e35feb83d30cd09cbcf084e85e65ed04909","joined_at":"2026-08-31T17:30:30.110Z","owner":"a94efd23eef0bb14a","terminal_state":"complete","workspace_closeout":"clean"}],"direct_launch_receipt":{"accepted_effort":"xhigh","accepted_model":"claude-opus-5","admitted_writer_owners":["a94efd23eef0bb14a"],"execution_owner":"execution:a365ea2cf0cbdd03c","expected_base":"ba0f4e35feb83d30cd09cbcf084e85e65ed04909","issued_at":"2026-08-31T18:30:37.141Z","no_history_run_id":"a365ea2cf0cbdd03c","verdict_owner":"verdict:a365ea2cf0cbdd03c"},"schema":"direct-protected-admission-v1","verifier_resolved_effort":"xhigh","verifier_resolved_model":"claude-opus-5"}
```

## Dashboard

| Metric | Value |
|--------|-------|
| Total cards | 3 |
| ✅ Implemented | 3 (100%) |
| ⚠️ Partial | 0 (0%) |
| ❌ Not implemented | 0 (0%) |
| 🔀 Differently than plan | 0 |
| 🗑️ No longer needed | 0 |
| Total DoD points | 20 |
| DoD points met | 20 (100%) |
| Tests required | 5 |
| Tests existing | 5 (100%) |
| Tests passing | Python 1,857 / 1,860; Node 366 / 366 executed, 5 skipped |
| Falsifiability samples recorded | 3 of 3 walked cards |
| Branch coverage (changed files) | N/A — this round changed no source file; the five published floors measured whole are 92%, 84%, 83%, 85%, 98% |
| Mutation score (changed files) | N/A — no mutation-score tool is configured; 4 falsifying mutations were applied and measured instead |
| New findings (holistic audit) | 4 |

## Completion score: 100%

Calculate: (3 * 1.0 + 0 * 0.5) / (3 - 0) * 100

---

## Card verification

| Card | Outcome | Evidence |
|------|---------|----------|
| `docs/impl-guides/operator-findings-20260830-1244-learning-ingest-impl-guide-20260830-1406-verify-report-20260830-2318-iv-guide-20260831-0002.md#IMPL-01` | verified | `7f50b11102b268798b1f6641ef1e2c22c01c9a01`; re-measured independently at `ba0f4e35feb83d30cd09cbcf084e85e65ed04909`. The finding's own `Read how` moved from `claude=1`/`codex=1` to `claude=0`/`codex=0` against two **real** native records this verifier chose itself — its own Claude sub-agent transcript `agent-a365ea2cf0cbdd03c.jsonl` and the Codex rollout `rollout-2026-08-31T14-35-09-01a057d0-fb06-7e02-acf5-02ef8a614390.jsonl` — and both emitted records passed `--validate` at exit 0. `python3 -m unittest tests.test_protected_runtime_record` 17 tests OK. Falsified by `PROBE-01`. |
| `docs/impl-guides/operator-findings-20260830-1244-learning-ingest-impl-guide-20260830-1406-verify-report-20260830-2318-iv-guide-20260831-0002.md#IMPL-02` | verified | `7f50b11102b268798b1f6641ef1e2c22c01c9a01`; re-measured independently at `ba0f4e35feb83d30cd09cbcf084e85e65ed04909`. `PROBE-02` applied the source finding's own falsifying change in a managed worktree and measured the reddened set `test_blocked_payload_names_every_proposal_path_and_guide_me_input`, `test_empty_and_proposal_fixtures_have_exactly_one_terminal_marker` — the first is the exact test whose `Value at emission` was `status=0`. Module `Ran 6 tests`, `OK` on the restored tree; test count 6 before and 6 after the implementing commit, assertions 29 -> 31. |
| `docs/impl-guides/operator-findings-20260830-1244-learning-ingest-impl-guide-20260830-1406-verify-report-20260830-2318-iv-guide-20260831-0002.md#IMPL-03` | verified | `7f50b11102b268798b1f6641ef1e2c22c01c9a01`; re-measured independently at `ba0f4e35feb83d30cd09cbcf084e85e65ed04909`. The command CLAUDE.md publishes, bare `npm run test`, exited **0 in 119 s** where it was killed at `124` at emission — `tests 371`, `pass 366`, `fail 0`, `skipped 5`; `npm run test:coverage` exited **0 in 42 s** where it exited 1 on `COVERAGE_CHILD_TIMEOUT`. Node test declarations 348 -> 360 across the implementing commit, so no count dropped. Falsified by `PROBE-03B`. |

## Verification chain

- Report under test: `docs/impl-guides/operator-findings-20260830-1244-learning-ingest-impl-guide-20260830-1406-verify-report-20260830-2318-iv-guide-20260831-0002-impl-report-20260831-1952.md`
- Previous verification-chain head: `none`
- New head: `docs/impl-guides/operator-findings-20260830-1244-learning-ingest-impl-guide-20260830-1406-verify-report-20260830-2318-iv-guide-20260831-0002-verify-report-20260831-2049.md`
- Attempted set: `docs/impl-guides/operator-findings-20260830-1244-learning-ingest-impl-guide-20260830-1406-verify-report-20260830-2318-iv-guide-20260831-0002.md#IMPL-01`, `docs/impl-guides/operator-findings-20260830-1244-learning-ingest-impl-guide-20260830-1406-verify-report-20260830-2318-iv-guide-20260831-0002.md#IMPL-02`, `docs/impl-guides/operator-findings-20260830-1244-learning-ingest-impl-guide-20260830-1406-verify-report-20260830-2318-iv-guide-20260831-0002.md#IMPL-03`
- Re-measured set: all three — this guide has never been verified, so the pass is a full walk and no card abstains as `not checked`
- Cumulative verified set: `docs/impl-guides/operator-findings-20260830-1244-learning-ingest-impl-guide-20260830-1406-verify-report-20260830-2318-iv-guide-20260831-0002.md#IMPL-01`, `docs/impl-guides/operator-findings-20260830-1244-learning-ingest-impl-guide-20260830-1406-verify-report-20260830-2318-iv-guide-20260831-0002.md#IMPL-02`, `docs/impl-guides/operator-findings-20260830-1244-learning-ingest-impl-guide-20260830-1406-verify-report-20260830-2318-iv-guide-20260831-0002.md#IMPL-03`

---

## Probe results

| Probe | Card | Target | Payload (old → new) | Command | Verdict | Reddened (set difference) |
|-------|------|--------|----------------------|---------|---------|---------------------------|
| `PROBE-01` | `docs/impl-guides/operator-findings-20260830-1244-learning-ingest-impl-guide-20260830-1406-verify-report-20260830-2318-iv-guide-20260831-0002.md#IMPL-01` | `tools/protected_runtime_record.py` | `probe-payload:v1:eyJhZnRlciI6IiIsImJlZm9yZSI6IiIsIm5ldyI6IiAgICAgICAgICAgIFwidGVybWluYWxfc3RhdGVcIjogXCJjb21wbGV0ZVwiLFxuIiwib2xkIjoiICAgICAgICAgICAgXCJ0ZXJtaW5hbF9zdGF0ZVwiOiBcImNvbXBsZXRlXCIgaWYgX2NsYXVkZV9yZXR1cm5lZChsYXN0KSBlbHNlIFwiYmxvY2tlZFwiLFxuIiwidGFyZ2V0IjoidG9vbHMvcHJvdGVjdGVkX3J1bnRpbWVfcmVjb3JkLnB5In0` | `python3 /Users/botmateusz/workspaces/claude/claude-skills/references/scratch_workspace.py run-probes --repo /private/tmp/claude-skills-learning-ingest-20260830-continuation --ref ba0f4e35feb83d30cd09cbcf084e85e65ed04909 --owner verifier:r3-independent-a --spec probe-specs-verifier-r3/r3-impl01.json --max-live-owners 1 --max-managed-bytes 2000000000 --min-free-bytes 5000000000 --timeout 3600 --json` | match | `test_claude_transcript_without_a_returned_answer_is_blocked` |
| `PROBE-02` | `docs/impl-guides/operator-findings-20260830-1244-learning-ingest-impl-guide-20260830-1406-verify-report-20260830-2318-iv-guide-20260831-0002.md#IMPL-02` | `memory-curate/SKILL.md` | `probe-payload:v1:eyJhZnRlciI6IiIsImJlZm9yZSI6IiIsIm5ldyI6IlRlcm1pbmFsIGRpc3Bvc2l0aW9uOiBjb21wbGV0ZSIsIm9sZCI6IlRlcm1pbmFsIGRpc3Bvc2l0aW9uOiBCTE9DS0VEIOKAlCB1bnJlc29sdmVkIG9wZXJhdG9yIGdhdGUiLCJ0YXJnZXQiOiJtZW1vcnktY3VyYXRlL1NLSUxMLm1kIn0` | `python3 /Users/botmateusz/workspaces/claude/claude-skills/references/scratch_workspace.py run-probes --repo /private/tmp/claude-skills-learning-ingest-20260830-continuation --ref ba0f4e35feb83d30cd09cbcf084e85e65ed04909 --owner verifier:r3-independent-b --spec probe-specs-verifier-r3/r3-impl02.json --max-live-owners 1 --max-managed-bytes 2000000000 --min-free-bytes 5000000000 --timeout 3600 --json` | match | `test_blocked_payload_names_every_proposal_path_and_guide_me_input`, `test_empty_and_proposal_fixtures_have_exactly_one_terminal_marker` |
| `PROBE-03` | `docs/impl-guides/operator-findings-20260830-1244-learning-ingest-impl-guide-20260830-1406-verify-report-20260830-2318-iv-guide-20260831-0002.md#IMPL-03` | `CLAUDE.md` | `probe-payload:v1:eyJhZnRlciI6IiIsImJlZm9yZSI6IiIsIm5ldyI6IiIsIm9sZCI6Im5wbSBydW4gdGVzdFxuIiwidGFyZ2V0IjoiQ0xBVURFLm1kIn0` | `python3 /Users/botmateusz/workspaces/claude/claude-skills/references/scratch_workspace.py run-probes --repo /private/tmp/claude-skills-learning-ingest-20260830-continuation --ref ba0f4e35feb83d30cd09cbcf084e85e65ed04909 --owner verifier:r3-independent-c --spec probe-specs-verifier-r3/r3-impl03.json --max-live-owners 1 --max-managed-bytes 2000000000 --min-free-bytes 5000000000 --timeout 3600 --json` | mismatch | `test_every_documented_gate_block_copy_is_identical`, `test_every_documented_gate_is_fail_closed_and_names_node_22` |
| `PROBE-03B` | `docs/impl-guides/operator-findings-20260830-1244-learning-ingest-impl-guide-20260830-1406-verify-report-20260830-2318-iv-guide-20260831-0002.md#IMPL-03` | `CLAUDE.md` | `probe-payload:v1:eyJhZnRlciI6IiIsImJlZm9yZSI6IiIsIm5ldyI6IiIsIm9sZCI6Im5wbSBydW4gdGVzdFxuIiwidGFyZ2V0IjoiQ0xBVURFLm1kIn0` | `python3 /Users/botmateusz/workspaces/claude/claude-skills/references/scratch_workspace.py run-probes --repo /private/tmp/claude-skills-learning-ingest-20260830-continuation --ref ba0f4e35feb83d30cd09cbcf084e85e65ed04909 --owner verifier:r3-independent-d --spec probe-specs-verifier-r3/r3-impl03b.json --max-live-owners 1 --max-managed-bytes 2000000000 --min-free-bytes 5000000000 --timeout 3600 --json` | match | `test_every_documented_gate_block_copy_is_identical`, `test_every_documented_gate_is_fail_closed_and_names_node_22` |

`PROBE-03` and `PROBE-03B` are the same byte-exact product mutation measured twice. `PROBE-03`'s
`mismatch` is a defect of this verifier's **prediction**, not of the product: the spec predicted
`test_documented_gate_contract_reddens_provenance_and_runtime_regressions` as a third reddened test,
and it stayed green because that test wraps its own mutations in `assertRaises(AssertionError)`,
which the missing published line satisfies for a different reason before the assertion it targets is
reached. Both runs measured the identical two-test set. The mismatch row is retained rather than
replaced, because the corrected re-run is a second measurement and not an erasure of the first;
each probe was a `singleton` batch of one spec, so no grouped fail-stop applied and nothing was
skipped. Restoration was verified on all four rows: `restore_verified` true, and `git status
--porcelain` empty in the source checkout afterwards.

## Falsifiability samples

| Card | `A` | Sampled | Mutation (old → new) | Reddened (set difference) | Restored |
|------|-----|---------|----------------------|---------------------------|----------|
| `docs/impl-guides/operator-findings-20260830-1244-learning-ingest-impl-guide-20260830-1406-verify-report-20260830-2318-iv-guide-20260831-0002.md#IMPL-01` | 59 | 8 of 14 new test identities — `test_claude_transcript_yields_agent_id_not_parent_session`, `test_claude_transcript_without_a_returned_answer_is_blocked`, `test_codex_rollout_reads_model_and_effort_from_payload`, `test_codex_rollout_aborted_last_turn_is_blocked_and_still_validates`, `test_cross_runtime_handover_produces_one_validating_record`, `test_reading_a_verifier_coordinate_from_the_writer_file_is_refused`, `test_writer_evidence_still_binds_owners_runtimes_and_pairing`, `test_native_changes_and_caller_receipts_are_rejected`; `S = ceil(sqrt(59)) = 8` | `tools/protected_runtime_record.py:913` `"terminal_state": "complete" if _claude_returned(last) else "blocked",` → `"terminal_state": "complete",` (`PROBE-01`, `G=1`, `C=1`, `F=0`, one measured baseline of 17 tests, one mutation action, two total actions, reset once) | `test_claude_transcript_without_a_returned_answer_is_blocked` | byte-identical — `restore_verified` true, `git status --porcelain` empty |
| `docs/impl-guides/operator-findings-20260830-1244-learning-ingest-impl-guide-20260830-1406-verify-report-20260830-2318-iv-guide-20260831-0002.md#IMPL-02` | 8 | 3 of 6 module test identities — `test_blocked_payload_names_every_proposal_path_and_guide_me_input`, `test_empty_and_proposal_fixtures_have_exactly_one_terminal_marker`, `test_removing_the_unresolved_gate_branch_reddens_a_proposal_fixture`; `S = ceil(sqrt(8)) = 3` | `memory-curate/SKILL.md` `Terminal disposition: BLOCKED — unresolved operator gate` → `Terminal disposition: complete` (`PROBE-02`, `G=1`, `C=1`, `F=0`, one measured baseline of 6 tests, one mutation action, two total actions, reset once) | `test_blocked_payload_names_every_proposal_path_and_guide_me_input`, `test_empty_and_proposal_fixtures_have_exactly_one_terminal_marker` | byte-identical — `restore_verified` true, `git status --porcelain` empty |
| `docs/impl-guides/operator-findings-20260830-1244-learning-ingest-impl-guide-20260830-1406-verify-report-20260830-2318-iv-guide-20260831-0002.md#IMPL-03` | 44 | 7 of the new Node assertion identities in `design-prototype/tools/test/quality/executable-quality.test.js` — the outer-bound budget assertions at its `NODE_TEST_BUDGET_EXCEEDED` tests, the SIGTERM-before-SIGKILL escalation test, the invalid-pid refusal test, the `NODE_TEST_BUDGET_MS >= 2 * COVERAGE_PACKAGE_BUDGET_MS` inequality, the published-block contract test, and the two nested-coverage boundary assertions; `S = ceil(sqrt(44)) = 7`. **None of the seven could be mutation-sampled through the sole generic managed-probe CLI** — measured, not assumed: `PROBE-NODE` was refused before allocation with `predicted-test-unknown`, because `tools/probe_runner.py::test_inventory` enumerates only Python `test_*` methods under `tests/`. That refusal is `IV-03`. The mutation below therefore targets this card's other declared scope file, `CLAUDE.md`, and its DoD point that the published block must publish exactly the command the gate is | `CLAUDE.md` `npm run test\n` → `` (the whole published line deleted) (`PROBE-03`/`PROBE-03B`, `G=1`, `C=1`, `F=0` for the corrected run, one measured baseline of 23 tests each, one mutation action each, two total actions each, reset once each) | `test_every_documented_gate_block_copy_is_identical`, `test_every_documented_gate_is_fail_closed_and_names_node_22` | byte-identical — `restore_verified` true on both runs, `git status --porcelain` empty |

---

## Per-card verification

### IMPL-1 — Make the protected-admission producer read the native records it adapts ✅

**Status:** The producer reads both real runtimes at exit 0 where both refused at emission, and this verifier's own protected-admission record was produced through that path rather than assembled by hand.

**DoD checklist:**
- [x] Real Claude sub-agent transcript exits 0 with matching model/effort/run id — measured on `agent-a365ea2cf0cbdd03c.jsonl`: `accepted_model` `claude-opus-5` from `message.model`, `accepted_effort` `xhigh` from the assistant record's `effort`, `no_history_run_id` `a365ea2cf0cbdd03c` from `agentId`.
- [x] Real Codex rollout exits 0 reading model, effort, session identity and `task_complete` from their actual `payload` locations — measured end to end through the CLI on `rollout-2026-08-31T14-35-09-01a057d0-fb06-7e02-acf5-02ef8a614390.jsonl`: `gpt-5.6-luna`, `xhigh`, `01a057d0-fb06-7e02-acf5-02ef8a614390`, one writer row `complete`, `--validate` exit 0.
- [x] Cross-runtime handover produces one canonical record that validates — `--runtime claude-code --native <this verifier's transcript> --writer-runtime codex --writer-native <the Codex rollout>` exited 0 and `--validate` printed `valid` at exit 0.
- [x] `no_history_run_id` is the `agentId`, never the parent `sessionId` — proved on a **real** record whose two identities differ: `agentId` `a365ea2cf0cbdd03c`, parent `sessionId` `0991fca0-eb73-4a61-bc24-a2193412b287`; the producer took the former.
- [x] Caller-supplied receipts and every validator equality still refuse — measured four ways: a `direct_launch_receipt` key and a `record` key in the admitted state each exit 1 with `BLOCKED: caller-supplied direct receipt objects are not launch evidence`; a changed `accepted_model` in an emitted record exits 1 with `BLOCKED: launch receipt model differs from verifier model`; an admitted writer absent from the native evidence exits 1 with `BLOCKED: admitted writer is absent from native terminal record`.
- [x] Old fixture shapes still round-trip — `tests.test_protected_runtime_record.ProtectedRuntimeRecordTests.test_every_accepted_shape_round_trips_canonical_record` `Ran 1 test`, `OK`.
- [x] Existing tests pass, Ruff, mypy and the coverage floors pass — module 17 tests OK; `ruff format --check` 0, `ruff check` 0, `mypy` 0; `tools/*` floor 84% against 83%.

**Tests:** Unit ✅ — the real-shaped Claude and Codex readings both exist and pass. Integration ✅ — the cross-runtime handover fixture test passes, and this verifier additionally drove the real handover end to end.

**Edge cases:**
- ✅ Differing `agentId`/`sessionId` — measured on a real record, not a fixture.
- ✅ `turn_aborted` yields `blocked` and still validates — `test_codex_rollout_aborted_last_turn_is_blocked_and_still_validates` passes.
- ✅ Writer absent from native evidence refused before emission — measured above.
- ✅ No writer coordinate leaks into `verifier_resolved_*` — the cross-runtime record carries `claude-opus-5`/`xhigh` from the verifier file while its sole admitted writer owner came from the Codex file, whose own `gpt-5.6-luna`/`xhigh` reached neither verifier field.
- ✅ A file carrying neither shape exits 1 naming the first missing coordinate — `test_unreadable_native_shapes_name_the_first_missing_coordinate` passes.

**Architecture:** ✅ Both adapters stay behind the module's `NativeAdapter` protocol; the CLI gained `--writer-runtime`/`--writer-native` without widening what is guessed.

**Notes:** This card is the one whose failure would have blocked this very verification. It did not: the record in `## Protected independent admission` above was produced by the code this card fixed, from two separate native files.

---

### IMPL-2 — Make the memory-curate blocked-payload assertion read the shipped skill ✅

**Status:** The named test's subject is now the shipped skill, and the exact deletion that left it green at emission reddens it.

**DoD checklist:**
- [x] Deleting the gate marker reddens this test — `PROBE-02` measured it in a managed worktree; the source finding's `Value at emission` was `status=0`, and the measured reddened set now contains this test.
- [x] The test passes byte-unchanged on the restored tree and the probe leaves nothing behind — `Ran 6 tests`, `OK`; `restore_verified` true and `git status --porcelain` empty.
- [x] Every previously made assertion is still made — read from the implementing diff: identifier, kind, action, question, paths and `guide-me` input are each still asserted, now as exact column equalities derived from the skill's own header row rather than as substring containment.
- [x] No sibling test loses an assertion and the count does not drop — 6 tests before and after; assertion lines 29 -> 31.
- [x] Existing tests pass, Ruff and mypy pass — measured above.

**Tests:** Unit ✅ — the falsifying deletion reddens the named test and the module returns to green on restore.

**Edge cases:**
- ✅ `ONE` and `SEVERAL` both still exercise every proposal row — the per-proposal loop remains and now binds each cell by column name.
- ✅ A prose-only edit around the terminal block leaves the test green — the assertions bind to the contract's column names and markers, not to incidental wording.
- ✅ The empty fixture still yields exactly one `COMPLETE` and no `BLOCKED` — `test_empty_and_proposal_fixtures_have_exactly_one_terminal_marker` passes and is one of the two tests the falsifying deletion reddens.

**Architecture:** ✅ The fix follows the module's existing readers `terminal_section` and `contract_defects`; `materialize_terminal_output` is retained but is no longer the sole subject.

---

### IMPL-3 — Bound the Node package test where it is spawned, and publish the block that matches ✅

**Status:** The published bare `npm run test` now carries its own code-owned bound and completes on this host, and the block and the code no longer disagree about a wrapper.

**DoD checklist:**
- [x] The published outer command completes and exits 0, read from the command itself — `npm run test` exit 0 in 119 s, `tests 371`, `pass 366`, `fail 0`, `skipped 5`, no wrapper.
- [x] An over-long run self-terminates naming its own budget and the kill — held by `design-prototype/tools/quality/run-node-tests.js`'s `NODE_TEST_BUDGET_EXCEEDED` path and its committed Node tests, which pass in the full Node run. This verifier could not mutation-sample it: see `IV-03` and the `IMPL-03` falsifiability row.
- [x] `npm run test:coverage` exits 0 — exit 0 in 42 s.
- [x] CLAUDE.md publishes exactly the command the gate is, and no comment asserts an unpublished wrapper — `CLAUDE.md:263` is bare `npm run test`; `executable-quality.test.js:58-66` now states the `timeout 900` claim was wrong and that the bound is code-owned.
- [x] The budget constant records the measurement that sized it — `BUDGET_MEASUREMENT_SECONDS = 246` sits immediately above `NODE_TEST_BUDGET_MS = 1_200_000` with the reasoning for the margin.
- [x] No Node test deleted, skipped or weakened and the count does not drop — declarations 348 -> 360 across the implementing commit; the single `t.skip` added is a repository-presence guard that does not fire here, and the 5 skips in the live run are pre-existing Firestore-emulator tests.
- [x] No cached, carried-forward or memoized Node gate result — no cache, memo or carry-forward construct exists in `run-node-tests.js`; the block reruns whole, consistent with decision D6.
- [x] `npm ci`, the audit-evidence policy, `npm run format:check` and `npm run lint` still exit 0 — all four measured at exit 0.

**Tests:** Unit ✅ — the bounded-runner tests exist and pass inside the full Node run. Integration ✅ — the exact published command runs to completion at exit 0, and deleting it from the published block reddens the contract readers (`PROBE-03B`).

**Edge cases:**
- ✅ A child ignoring SIGTERM is escalated and the failure names the signal — committed in the runner and covered by its Node tests.
- ✅ A platform without process groups degrades to the direct child and says so — `GROUP_SIGNALS_SUPPORTED` states the limit; this host is macOS, so the branch cannot be entered without falsifying the platform.
- ✅ A run finishing inside the budget exits 0 with no diagnostic noise — measured: exit 0 in 119 s, no `NODE_TEST_BUDGET` line in the log.
- ✅ The nested 300000 ms bound is neither replaced nor shadowed — the two error codes `NODE_TEST_BUDGET_EXCEEDED` and `COVERAGE_CHILD_TIMEOUT` stay distinct, and the committed inequality keeps the outer budget above twice the inner one.

**Architecture:** ✅ The bound lives at the point where the package command is defined, following the nested spawn's own detached-child and process-group-kill shape.

---

## Holistic audit

### Consistency across cards — ✅
The three cards own disjoint surfaces — a Python producer, one Python test module, and the Node package plus `CLAUDE.md` — and no shared mechanism was introduced twice. `tools/protected_runtime_record.py` is the single reader for both runtimes, and the Node bound is the single owner of the outer package command. No duplication was introduced.

### Regressions — ⚠️
The full published Python regression ran **whole** and completed: `python3 tools/concurrent_test_run.py`, `Ran 1860 tests in 329.5s across 46 modules (1 failed)`, exit 1, with exactly 3 failures, all inside `tests.test_report_content_contract`. This is a complete regression with a red result, not an incomplete one, so the Goal doc's `Regression: incomplete full regression ... is BLOCKED` guardrail does not fire on incompleteness. Attributed by this verifier's own reading of the failure blocks and of the tests' corpus selection:

- `ChainHeadInImplementationReportsTests.test_no_post_rule_report_violates_the_chain_head_rule` and `...test_the_pre_rule_corpus_would_have_failed_and_is_load_bearing` both name `docs/impl-guides/operator-findings-20260830-1244-learning-ingest-impl-guide-20260830-1406-verify-report-20260830-2318-iv-guide-20260831-0002-impl-report-20260831-1016.md`, the superseded implementation report **of the guide under test**. Its `Previous verification-chain head` names a verification report of the *first* guide, which `chain_head_violates` correctly rejects. The guard is working exactly as its own comment predicts — "the first real post-rule subject is this round's own implementation report, the moment it is staged" — and the subject is committed and immutable.
- `DirectProtectedAdmissionInVerificationReportsTests.test_every_post_rule_verification_report_has_one_valid_direct_record` names `docs/impl-guides/operator-findings-20260830-1244-learning-ingest-impl-guide-20260830-1406-verify-report-20260830-2318.md`, round 1's `BLOCKED` verification report of the first guide and this guide's own source report. It carries neither a valid direct receipt nor the narrow pre-admission blocked form. It is committed and immutable, and it is non-conformant precisely *because* the defect `IMPL-01` fixed made the producer unusable when it was written.

None of the three is caused by this guide's cards, none is repairable by editing, and none is a downgrade of a card an earlier committed report marked `verified` — this guide has no earlier verification, so the `IV-nn` downgrade rule is not what carries them. They are carried as `IV-01` and `IV-02` instead, because they are genuine new lineage: they keep the repository's **first published gate** red for every future round until a lifecycle artifact that may speak about a committed report addresses them. This verifier's own report adds no fourth failure — its `Previous verification-chain head` is `none`, which the predicate admits, and the staged re-run below measures that rather than predicting it.

I land on **this cycle's Goal package owning both**, not on deferring them to a separate lineage: two of the three name an implementation report of this exact guide, and the third names this guide's own source report; all three share the Goal package's `goal_doc`, `first_guide`, floor and profile.

### Missed aspects — ✅
Every finding the source report emitted at or above the `medium` floor — `IV-01`, `IV-02`, `IV-03` of `docs/impl-guides/operator-findings-20260830-1244-learning-ingest-impl-guide-20260830-1406-verify-report-20260830-2318.md` — became a card here and all three are `verified`. The three dirty card rows on the first guide (`IMPL-01`, `IMPL-02`, `IMPL-07`) are deliberately outside this guide and remain repair work for `docs/impl-guides/operator-findings-20260830-1244-learning-ingest-impl-guide-20260830-1406.md`; they are unchanged by this round and are not silently closed here.

### Implementation cleanliness — ✅
The implementation report's round adds exactly one file, its own report; `git show --stat` on the implementing commit shows no debug or WIP artefact, no commented-out code and no untracked residue. The three warnings the implementation report raises about `design-prototype/tools/README.md:70` and `test/comments/panel-controls.test.js` are outside every card's declared scope and are correctly recorded rather than acted on.

### Quality metrics — ✅
All five published coverage floors pass from the combined dataset of this verifier's own run: `references/finding_guard.py` 92% (floor 91), `tools/*` 84% (floor 83), `references/scratch_workspace.py` 83% (floor 83), `references/review-cycle-phase-contract.py` 85% (floor 85), `references/learning_report_guard.py` 98% (floor 95). Coverage replaced no plain test command and no selector or environment guard was substituted: `tools/concurrent_test_run.py` is the published form and is the one that ran. No mutation-score tool is configured; four falsifying mutations were measured instead.

### Security & performance of new code — ✅
The producer widens what is *readable* and nothing about what is *guessed*: every refusal measured above still fires, and a caller-supplied receipt object is still rejected before a record is emitted. The Node bound adds a ceiling and no new input surface. No new endpoint, query or unbounded loop was introduced.

---

## Findings (sorted by severity)

| ID | Type | Severity | Source | Location | Problem | Recommendation |
|----|------|----------|--------|----------|---------|----------------|
| IV-01 | Regression | ❌ crit. | holistic | `tests/test_report_content_contract.py:2818` and `:2882` | The chain-head contract has no discharge route for a **committed, immutable** implementation report that violates it. `…-iv-guide-20260831-0002-impl-report-20260831-1016.md` is permanently inside the post-rule corpus, so two failures stand in the repository's first published gate for every future round and cannot be repaired by editing the artifact. | Apply `references/committed-artifact-repair.md`'s rule — teach the checker, never the artifact: give the chain-head contract the same reviewed, self-invalidating exception mechanism the cost-vector contract already ships as `COST_VECTOR_EXCEPTIONS`, keyed on the exact report path with the exact defect, so a stale or repaired entry fails rather than silently widening. |
| IV-02 | Regression | ❌ crit. | holistic | `tests/test_report_content_contract.py:7492` | The direct protected-admission contract has the same gap for a committed verification report. `…-impl-guide-20260830-1406-verify-report-20260830-2318.md` carries neither a valid direct receipt nor the narrow pre-admission blocked form, and is non-conformant because the producer defect `IMPL-01` fixed made a valid record unobtainable when it was written. | Same route as `IV-01`, applied to `direct_protected_admission_corpus_errors`: a reviewed exception naming that exact report and its exact defect, recording that the producer was unusable at its authoring commit. Do not widen the predicate itself — the rule must keep rejecting every report written after the fix. |
| IV-03 | Missing test | ⚠️ med. | holistic | `tools/probe_runner.py:1039` | `test_inventory(root)` enumerates only Python `test_*` methods under `root/tests`, so any Node test identity in a probe spec is refused as `predicted-test-unknown` before allocation. None of this repository's 371 Node assertions can therefore carry a falsifiability sample through the sole generic managed-probe CLI, and the `IMPL-03` sample had to be taken on a Python-observable surface instead. | Extend the inventory to resolve Node test identities alongside Python ones — the `node:test` declarations under `design-prototype/tools/test/**` are statically readable — or state explicitly in `references/review-lifecycle.md` that Node assertions are outside the falsifiability sample and say what stands in for them. Do not disable the predicted-name check: it is what caught the vacuous probe the runner exists to refuse. |
| IV-04 | Contract defect | ⚠️ med. | holistic | `tests/test_report_content_contract.py:7274` | `verification_admission_report_errors` selects the blocked-form branch with a **whole-text substring** test for `PRE_ADMISSION_BLOCKED_MARKER`. A verification report that merely *discusses* the blocked disposition in prose — which any report reasoning about admission naturally does — is therefore reclassified as a blocked report and fails roughly twenty assertions for the wrong reason, while its genuinely valid direct record is never read. Measured on this very report: three prose mentions produced 21 blocked-form errors with `direct_protected_admission_report_errors` returning none. | Select the branch from the canonical marker **field** the blocked form already defines — `PRE_ADMISSION_BLOCKED_MARKER_LINE` in `## Verification moment` — instead of from any occurrence anywhere in the file. The module already made exactly this repair for the cost-vector reader after `EFF-03` measured a whole-file sweep self-contaminating on quoted text; the same reasoning applies here and is not yet applied. |

## Expected effects

| Finding | Observable | Read how | Value at emission |
|---|---|---|---|
| `docs/impl-guides/operator-findings-20260830-1244-learning-ingest-impl-guide-20260830-1406-verify-report-20260830-2318-iv-guide-20260831-0002-verify-report-20260831-2049.md#IV-01` | the failure count of the two chain-head tests in the repository's first published gate | From the repository root, with the pinned venv first on `PATH` and `PYTHONPATH` unset, run `python3 -m unittest tests.test_report_content_contract.ChainHeadInImplementationReportsTests > /tmp/iv01.log 2>&1; echo "status=$?"; tail -3 /tmp/iv01.log` and record the printed failure count and status. | 2 failures, `status=1` — `test_no_post_rule_report_violates_the_chain_head_rule` and `test_the_pre_rule_corpus_would_have_failed_and_is_load_bearing`, both naming `…-iv-guide-20260831-0002-impl-report-20260831-1016.md` |
| `docs/impl-guides/operator-findings-20260830-1244-learning-ingest-impl-guide-20260830-1406-verify-report-20260830-2318-iv-guide-20260831-0002-verify-report-20260831-2049.md#IV-02` | the failure count of the direct protected-admission corpus test | From the repository root, with the pinned venv first on `PATH` and `PYTHONPATH` unset, run `python3 -m unittest tests.test_report_content_contract.DirectProtectedAdmissionInVerificationReportsTests > /tmp/iv02.log 2>&1; echo "status=$?"; tail -3 /tmp/iv02.log` and record the printed failure count and status. | 1 failure, `status=1` — `test_every_post_rule_verification_report_has_one_valid_direct_record` naming `…-impl-guide-20260830-1406-verify-report-20260830-2318.md` |
| `docs/impl-guides/operator-findings-20260830-1244-learning-ingest-impl-guide-20260830-1406-verify-report-20260830-2318-iv-guide-20260831-0002-verify-report-20260831-2049.md#IV-03` | whether the managed-probe CLI admits a spec whose predicted reddened test is a Node test identity | From the repository root write `probe-specs-eff/node.json` containing `{"probes":[{"probe_id":"PROBE-NODE","target_path":"design-prototype/tools/quality/run-node-tests.js","payload_old":"const NODE_TEST_BUDGET_MS = 1_200_000;","payload_new":"const NODE_TEST_BUDGET_MS = 3_000;","command":"node --test design-prototype/tools/test/quality/executable-quality.test.js","predicted_reddened_tests":["the outer bound stops a run that outlives its budget and names the budget"]}]}`, then run `python3 /Users/botmateusz/workspaces/claude/claude-skills/references/scratch_workspace.py run-probes --repo . --ref $(git rev-parse HEAD) --owner verifier:eff-node --spec probe-specs-eff/node.json --max-live-owners 1 --max-managed-bytes 2000000000 --min-free-bytes 5000000000 --json; echo "status=$?"`, record the printed `error` value and status, then delete `probe-specs-eff/`. | `status=1` with `error` = `managed checkout capacity admission refused: estimate-unavailable:invalid probe semantics before allocation: PROBE-NODE: predicted-test-unknown: … names no test defined under tests/`; nothing was allocated |
| `docs/impl-guides/operator-findings-20260830-1244-learning-ingest-impl-guide-20260830-1406-verify-report-20260830-2318-iv-guide-20260831-0002-verify-report-20260831-2049.md#IV-04` | whether inserting the blocked-form marker literal into ordinary prose flips a valid direct-record report into the blocked branch | From the repository root, with the pinned venv first on `PATH` and `PYTHONPATH` unset, run `python3 -c "import sys;sys.path.insert(0,'.');import pathlib;import tests.test_report_content_contract as M;t=pathlib.Path('docs/impl-guides/operator-findings-20260830-1244-learning-ingest-impl-guide-20260830-1406-verify-report-20260830-2318-iv-guide-20260831-0002-verify-report-20260831-2049.md').read_text(encoding='utf-8');probe=t.replace('narrow pre-admission blocked form','narrow '+M.PRE_ADMISSION_BLOCKED_MARKER+' form',1);print('clean',len(M.verification_admission_report_errors(t)),'probed',len(M.verification_admission_report_errors(probe)))"` and record both printed counts. | `clean 0 probed 21` — the same bytes, one prose word changed, and a report with a valid direct record is judged as a malformed blocked report |

## Recommendation

- ⚠️ **New target IV planning required** — this report emitted `IV-01, IV-02, IV-03, IV-04`. Run `/impl-guide docs/impl-guides/operator-findings-20260830-1244-learning-ingest-impl-guide-20260830-1406-verify-report-20260830-2318-iv-guide-20260831-0002-verify-report-20260831-2049.md medium` in-package.

## Handoff
- Source: `docs/impl-guides/operator-findings-20260830-1244-learning-ingest-impl-guide-20260830-1406-verify-report-20260830-2318-iv-guide-20260831-0002.md`, `docs/impl-guides/operator-findings-20260830-1244-learning-ingest-impl-guide-20260830-1406-verify-report-20260830-2318-iv-guide-20260831-0002-impl-report-20260831-1952.md`, `none`
- Scope: `docs/impl-guides/operator-findings-20260830-1244-learning-ingest-impl-guide-20260830-1406-verify-report-20260830-2318-iv-guide-20260831-0002.md#IMPL-01`, `docs/impl-guides/operator-findings-20260830-1244-learning-ingest-impl-guide-20260830-1406-verify-report-20260830-2318-iv-guide-20260831-0002.md#IMPL-02`, `docs/impl-guides/operator-findings-20260830-1244-learning-ingest-impl-guide-20260830-1406-verify-report-20260830-2318-iv-guide-20260831-0002.md#IMPL-03`, IV-01, IV-02, IV-03, IV-04
- State: `verified`
- Evidence: `7f50b11102b268798b1f6641ef1e2c22c01c9a01`; strongest independent test command `python3 tools/concurrent_test_run.py` together with the four managed-probe falsifications in `## Probe results`
- Next: `/impl-guide docs/impl-guides/operator-findings-20260830-1244-learning-ingest-impl-guide-20260830-1406-verify-report-20260830-2318-iv-guide-20260831-0002-verify-report-20260831-2049.md medium`
