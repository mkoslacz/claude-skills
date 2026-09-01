# Implementation Verification Report

**Delivery round:** `none` outside a Review Cycle
**Source:** `docs/impl-guides/merged-review-v4-impl-guide-20260831-1102.md`, `docs/impl-guides/merged-review-v4-impl-guide-20260831-1102-impl-report-20260831-1516.md`, `none`

## Verification moment
- **Date:** 2026-08-31 17:33:12
- **Branch:** wip/20260830-2116-learning-ingest
- **Commit:** `8a93a944b1a44ad57084877ffcb43381af9b1795` — docs: report the merged-review-v4 round-1 implementation [IMPL-01, IMPL-02, IMPL-03]
- **Impl guide:** docs/impl-guides/merged-review-v4-impl-guide-20260831-1102.md
- **Implementation report:** docs/impl-guides/merged-review-v4-impl-guide-20260831-1102-impl-report-20260831-1516.md
- **Goal doc:** none
- **First guide:** none
- **Parent cycle:** none
- **Severity floor:** medium
- **Start profile:** default
- **Previous verification-chain head:** none
- **Attempted cards:** `docs/impl-guides/merged-review-v4-impl-guide-20260831-1102.md#IMPL-01`, `docs/impl-guides/merged-review-v4-impl-guide-20260831-1102.md#IMPL-02`, `docs/impl-guides/merged-review-v4-impl-guide-20260831-1102.md#IMPL-03`
- **Source reports:** `docs/audits/merged-review-v4.md` (presentation projection); originals `docs/audits/operator-findings-20260831-1034-phase-machine-standalone-continuation.md`, `docs/audits/operator-findings-20260831-1050-report-commit-grammar.md`
- **Reviewer:** Claude (impl-verify skill)
- **Toolkit version:** 12.0.1
- **Reasoning tier applied:** verifier `independent verification` / `final` tier on the `default` start profile, resolved model `claude-opus-5`, resolved effort `xhigh`, both read from this run's own native launch receipt rather than assumed. The implementation report's final implementing rung is **partly unresolved in that report itself**: it states the three writers' returns never named the model or effort they resolved to, and resolves only the integrator half to `claude-opus-5` at its session effort. This verifier's rung is therefore at least as strong as every rung the implementation report actually resolves, and no `economy` rung was used anywhere in this pass.
- **Protected admission:** complete; `resolved_model=claude-opus-5`; `resolved_effort=xhigh`; `expected_base=8a93a944b1a44ad57084877ffcb43381af9b1795`; `no_history_run_id=a78cff209df1e368a`; `execution_owner=execution:a78cff209df1e368a`; `verdict_owner=verdict:a78cff209df1e368a`. The record under `## Protected independent admission` was emitted by the code-owned producer path `python tools/protected_runtime_record.py --runtime claude --native <this run's own JSONL launch receipt> --writer-native <the admitted writer's JSONL> --state <admitted state>` at exit 0, and re-validated by `python tools/protected_runtime_record.py --validate <record.json>`, which printed valid at exit 0. No coordinate here was inherited, defaulted or reconstructed from the launch brief.
- **Routing receipt:** source `docs/audits/merged-review-v4.md`; open set at verification `finding guard: ok (817 findings, 563 cards, 130 open)`; route `Workflow(script) -> agent(prompt, {model, effort})`, authority independent verifier, capability full-route worker-protocol transport with digest `sha256:8a36796370c3429b8dd7d9bc906cb8d09e2e23d943023d40a71186bfa2065d5c` recomputed from the resolved toolkit and matched before work; rung final/default; expected base `8a93a944b1a44ad57084877ffcb43381af9b1795`; started HEAD `8a93a944b1a44ad57084877ffcb43381af9b1795` with a clean tree, so no recovery was performed; workspace: read-only source checkout plus five managed probe worktrees; execution owner `execution:a78cff209df1e368a`; verdict owner `verdict:a78cff209df1e368a`; no fallback, no escalation.
- **Cost vector:** tokens `unavailable` and money `unavailable` — the runtime exposes neither to this session, and neither is guessed. Prompt/context bytes: 53,893 B prompt plus 14,439 B context, 68,332 B together — the prompt figure is the exact byte count of the two grammar arguments (guide 18,151 B plus implementation report 35,742 B) and the context figure is the exact stdout of `context_packet.py full-prefix --toolkit-root /Users/botmateusz/workspaces/claude/claude-skills`. Wall clock 3,735 s measured from this run's own launch receipt timestamp `2026-08-31T14:30:57.014Z` to the report-writing minute. Coordination: 1 launch, 0 handoffs, 6 blocking waits (Python gate block, Node gate block, probe batch 1, probe batch 2, the standalone report-content module reading, and the serial re-measurement of one contended test), 1 retry (the probe batch re-invoked per spec after the first invocation stopped at V-04). Every local action and byte above remains separately countable.
- **Managed-probe capacity evidence:** limits held identical for all five allocations — `--max-live-owners 1`, `--max-managed-bytes 2000000000`, `--min-free-bytes 5000000000`. Conservative estimate for the first allocation: `allocated_bytes` 25,436,160 / `logical_bytes` 22,509,549 by method `git ls-tree blob sizes rounded to filesystem allocation unit 4096, plus directory/.git overhead`, with 0 declared checkout filters to neutralize and sparse checkout disabled. Observed managed bytes before 0 / after 24,903,680 allocated (22,555,325 logical) on the first allocation; free bytes 24,597,250,048 before and 24,740,036,608 after. Live-owner concurrency never exceeded 1 (`live_owners_before` empty, `live_owners_after` exactly one owner on every allocation). `refusal_reason` was `null` and `admitted` was `true` for every allocation; no refusal occurred. Results: 10 probes started, 10 executed, 0 skipped, 10 restorations verified byte-identical.
- **Managed-probe owner closeout:** five owners, each closed out clean and serially — `verifier:v4-round1-independent` `{"clean": true, "lease_absent": true, "path_absent": true, "proof_error": null, "registration_absent": true}`; `verifier:v4-round1-independent-b`, `verifier:v4-round1-independent-c`, `verifier:v4-round1-independent-d` and `verifier:v4-round1-independent-e` each returned the identical five-field clean closeout object.
- **Source-integrity evidence:** measured after the last owner closed out and before this report was staged — `git status --porcelain` empty; HEAD still `8a93a944b1a44ad57084877ffcb43381af9b1795`; worktrees 6 (`git worktree list --porcelain | grep -c '^worktree '`), unchanged; `impl-save/*` tags 0 (`git tag --list 'impl-save/*' | wc -l`); `worktree-wf_*` branches 0 (`git for-each-ref --format='%(refname)' 'refs/heads/worktree-wf_*' | wc -l`); tracked-list bytes 87,649 (`git ls-files | wc -c`); untracked-list bytes 0 (`git ls-files --others --exclude-standard | wc -c`); index-list bytes 144,249 (`git ls-files -s | wc -c`); refs 82 (`git for-each-ref | wc -l`); stashes 0 (`git stash list | wc -l`). No local or shared Git configuration, ref, or Git-administration file was modified by this pass. The probe specs this pass authored were written under `probe-specs-verifier-v4/` and deleted before the measurements above, which is why untracked-list bytes read 0.
- **Final post-join global audit:** `python3 /Users/botmateusz/workspaces/claude/claude-skills/references/scratch_workspace.py audit --repo /private/tmp/claude-skills-learning-ingest-20260830-continuation --assert-clean --json` returned `"managed_path_count":0`, `"managed_registered_count":0`, `"allocated_bytes":0`, `"logical_bytes":0`, `"rows":[]`, `"violations":[]`, `"duplicate_owners":[]`, `"private_object_stores":[]`, `"registry_path_divergence":[]` at exit 0.

The two admission coordinates below that are the adapter's own derivation rather than a value a
caller would guess are recorded as measured, not as claimed. `issued_at` is
`2026-08-31T14:30:59.330Z`, the value `ClaudeNativeRecordAdapter.read_verifier` derives, not this
transcript's first line (`2026-08-31T14:30:57.014Z`); the producer requires `issued_at` to equal
`admission_started_at`, so the adapter's value is the only one that validates. The writer owner is
the bare `agentId` `a753d46b836d9b987`, because `_claude_transcript_writers` reads `agentId` and the
producer matches admitted writers against exactly that key; its `joined_at` `2026-08-31T10:44:48.016Z`
is that transcript's **first** record for the owner, which is what the adapter's documented
derivation returns. `terminal_state` `complete` is likewise the code's own reading of the
transcript's last record rather than a claim copied from the launch brief, which is what makes it
independent evidence that the writer returned.

## Protected independent admission

```json
{"admission_started_at":"2026-08-31T14:30:59.330Z","admitted_writer_rows":[{"final_head":"8a93a944b1a44ad57084877ffcb43381af9b1795","joined_at":"2026-08-31T10:44:48.016Z","owner":"a753d46b836d9b987","terminal_state":"complete","workspace_closeout":"clean"}],"direct_launch_receipt":{"accepted_effort":"xhigh","accepted_model":"claude-opus-5","admitted_writer_owners":["a753d46b836d9b987"],"execution_owner":"execution:a78cff209df1e368a","expected_base":"8a93a944b1a44ad57084877ffcb43381af9b1795","issued_at":"2026-08-31T14:30:59.330Z","no_history_run_id":"a78cff209df1e368a","verdict_owner":"verdict:a78cff209df1e368a"},"schema":"direct-protected-admission-v1","verifier_resolved_effort":"xhigh","verifier_resolved_model":"claude-opus-5"}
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
| Total DoD points | 18 |
| DoD points met | 18 (100%) |
| Tests required | 6 |
| Tests existing | 6 (100%) |
| Tests passing | 1857 / 1860 Python; 366 / 371 Node (5 skipped) |
| Falsifiability samples recorded | 3 of 3 walked cards |
| Branch coverage (changed files) | 85% (`references/review-cycle-phase-contract.py`, floor 85); 84% (`tools/*`, floor 83) |
| Mutation score (changed files) | N/A — 10 individual falsifying changes applied, run and restored; no aggregate score claimed |
| New findings (holistic audit) | 2 |

`Tests passing` is read from `python3 tools/concurrent_test_run.py`, the coverage form CLAUDE.md
publishes as the gate; it is the substitution `references/quality-feedback-loop.md` authorises for an
otherwise identical plain run, and it is named here rather than left implicit. Of the three Python
failures, all three are pre-existing content defects in two committed, immutable reports written by
earlier rounds and none is attributable to this guide — see `### Regressions`. A fourth module
failure in that same run was a host-contention artifact and is excluded from the count on the
strength of its own serial re-measurement, also recorded there.

## Completion score: 100%

Calculate: (3 * 1.0 + 0 * 0.5) / (3 - 0) * 100 = 100%

---

## Card verification

| Card | Outcome | Evidence |
|------|---------|----------|
| `docs/impl-guides/merged-review-v4-impl-guide-20260831-1102.md#IMPL-01` | verified | `8a93a944b1a44ad57084877ffcb43381af9b1795`; the card's own reading re-run independently prints `{"continuation_identity": true, "terminal_context": true}` at exit 0 against the base blob's `{"continuation_identity": false, "terminal_context": true}`; strongest independent test `python3 -m unittest tests.test_review_cycle_phase_contract.CycleAContinuationTests` (23 tests, exit 0), whose `test_standalone_and_parented_packages_rehydrate_alike` reddens under all four sampled mutations |
| `docs/impl-guides/merged-review-v4-impl-guide-20260831-1102.md#IMPL-02` | verified | `8a93a944b1a44ad57084877ffcb43381af9b1795`; `python3 -m unittest tests.test_report_content_contract` measured independently at `Ran 177 tests` / `FAILED (failures=3)`, exit 1, and each remaining failure independently attributed to a rule this guide does not carry; the old backtick-only grammar returns 0 matches on both committed bare-commit reports while the delivered grammar returns their exact declared commits |
| `docs/impl-guides/merged-review-v4-impl-guide-20260831-1102.md#IMPL-03` | verified | `8a93a944b1a44ad57084877ffcb43381af9b1795`; the card's own reading re-run independently prints both booleans `true` at exit 0 against both `false` at the base blob; `python3 tools/skill_payload_budget.py` exit 0 and `tests.test_skill_behaviour` green inside `python3 tools/concurrent_test_run.py`. `IV-01` is emitted about what no assertion pins, and does not reduce this outcome |

## Verification chain

- Report under test: `docs/impl-guides/merged-review-v4-impl-guide-20260831-1102-impl-report-20260831-1516.md`
- Previous verification-chain head: `none`
- New head: `docs/impl-guides/merged-review-v4-impl-guide-20260831-1102-verify-report-20260831-1733.md`
- Attempted set: `docs/impl-guides/merged-review-v4-impl-guide-20260831-1102.md#IMPL-01`, `docs/impl-guides/merged-review-v4-impl-guide-20260831-1102.md#IMPL-02`, `docs/impl-guides/merged-review-v4-impl-guide-20260831-1102.md#IMPL-03`
- Re-measured set: all three attempted cards — this is the first verification pass, so no card abstains as `not checked` and no previously verified card exists to fold over
- Cumulative verified set: `docs/impl-guides/merged-review-v4-impl-guide-20260831-1102.md#IMPL-01`, `docs/impl-guides/merged-review-v4-impl-guide-20260831-1102.md#IMPL-02`, `docs/impl-guides/merged-review-v4-impl-guide-20260831-1102.md#IMPL-03`

---

## Probe results

| Probe | Card | Target | Payload (old → new) | Command | Verdict | Reddened (set difference) |
|-------|------|--------|----------------------|---------|---------|---------------------------|
| `V-01` | `docs/impl-guides/merged-review-v4-impl-guide-20260831-1102.md#IMPL-01` | `references/review-cycle-phase-contract.py` | `probe-payload:v1:eyJhZnRlciI6IiIsImJlZm9yZSI6IiIsIm5ldyI6IiAgICAgICAgX2V4YWN0X21hcmtkb3duX3BhdGgoc2VsZi5wYXJlbnRfY3ljbGUsIGtpbmQ9XCJjb250aW51YXRpb24gcGFyZW50IGN5Y2xlXCIpXG4iLCJvbGQiOiIgICAgICAgIF9leGFjdF9wYXJlbnRfY3ljbGUoc2VsZi5wYXJlbnRfY3ljbGUsIGtpbmQ9XCJjb250aW51YXRpb24gcGFyZW50IGN5Y2xlXCIpXG4iLCJ0YXJnZXQiOiJyZWZlcmVuY2VzL3Jldmlldy1jeWNsZS1waGFzZS1jb250cmFjdC5weSJ9` | `python3 /Users/botmateusz/workspaces/claude/claude-skills/references/scratch_workspace.py run-probes --repo /private/tmp/claude-skills-learning-ingest-20260830-continuation --ref 8a93a944b1a44ad57084877ffcb43381af9b1795 --owner verifier:v4-round1-independent --spec probe-specs-verifier-v4/v4-impl01.json --max-live-owners 1 --max-managed-bytes 2000000000 --min-free-bytes 5000000000 --timeout 3600 --json` | match | `test_every_parent_cycle_reader_admits_one_exact_set`, `test_standalone_and_parented_packages_rehydrate_alike`, `test_standalone_sentinel_never_weakens_the_package_equality` |
| `V-02` | `docs/impl-guides/merged-review-v4-impl-guide-20260831-1102.md#IMPL-01` | `references/review-cycle-phase-contract.py` | `probe-payload:v1:eyJhZnRlciI6IiIsImJlZm9yZSI6IiIsIm5ldyI6IiIsIm9sZCI6IiAgICBpZiB2YWx1ZSA9PSBTVEFOREFMT05FX1BBUkVOVF9DWUNMRTpcbiAgICAgICAgcmV0dXJuXG4iLCJ0YXJnZXQiOiJyZWZlcmVuY2VzL3Jldmlldy1jeWNsZS1waGFzZS1jb250cmFjdC5weSJ9` | `python3 /Users/botmateusz/workspaces/claude/claude-skills/references/scratch_workspace.py run-probes --repo /private/tmp/claude-skills-learning-ingest-20260830-continuation --ref 8a93a944b1a44ad57084877ffcb43381af9b1795 --owner verifier:v4-round1-independent --spec probe-specs-verifier-v4/v4-impl01.json --max-live-owners 1 --max-managed-bytes 2000000000 --min-free-bytes 5000000000 --timeout 3600 --json` | match | `test_every_parent_cycle_reader_admits_one_exact_set`, `test_standalone_and_parented_packages_rehydrate_alike`, `test_standalone_sentinel_never_weakens_the_package_equality` |
| `V-03` | `docs/impl-guides/merged-review-v4-impl-guide-20260831-1102.md#IMPL-01` | `references/review-cycle-phase-contract.py` | `probe-payload:v1:eyJhZnRlciI6IiIsImJlZm9yZSI6IiIsIm5ldyI6IiAgICBpZiB2YWx1ZS5zdHJpcCgpLmNhc2Vmb2xkKCkgPT0gU1RBTkRBTE9ORV9QQVJFTlRfQ1lDTEUuY2FzZWZvbGQoKTpcbiIsIm9sZCI6IiAgICBpZiB2YWx1ZSA9PSBTVEFOREFMT05FX1BBUkVOVF9DWUNMRTpcbiIsInRhcmdldCI6InJlZmVyZW5jZXMvcmV2aWV3LWN5Y2xlLXBoYXNlLWNvbnRyYWN0LnB5In0` | `python3 /Users/botmateusz/workspaces/claude/claude-skills/references/scratch_workspace.py run-probes --repo /private/tmp/claude-skills-learning-ingest-20260830-continuation --ref 8a93a944b1a44ad57084877ffcb43381af9b1795 --owner verifier:v4-round1-independent --spec probe-specs-verifier-v4/v4-impl01.json --max-live-owners 1 --max-managed-bytes 2000000000 --min-free-bytes 5000000000 --timeout 3600 --json` | match | `test_every_parent_cycle_reader_admits_one_exact_set` |
| `V-04` | `docs/impl-guides/merged-review-v4-impl-guide-20260831-1102.md#IMPL-01` | `references/review-cycle-phase-contract.py` | `probe-payload:v1:eyJhZnRlciI6IiIsImJlZm9yZSI6IiIsIm5ldyI6IiIsIm9sZCI6IiAgICAgICAgICAgIG9yIGV4YWN0X3Rlcm1pbmFsX2NvbnRleHQucGFyZW50X2N5Y2xlICE9IHBhY2thZ2VfaWRlbnRpdHkucGFyZW50X2N5Y2xlXG4iLCJ0YXJnZXQiOiJyZWZlcmVuY2VzL3Jldmlldy1jeWNsZS1waGFzZS1jb250cmFjdC5weSJ9` | `python3 /Users/botmateusz/workspaces/claude/claude-skills/references/scratch_workspace.py run-probes --repo /private/tmp/claude-skills-learning-ingest-20260830-continuation --ref 8a93a944b1a44ad57084877ffcb43381af9b1795 --owner verifier:v4-round1-independent --spec probe-specs-verifier-v4/v4-impl01.json --max-live-owners 1 --max-managed-bytes 2000000000 --min-free-bytes 5000000000 --timeout 3600 --json` | mismatch | `test_standalone_sentinel_never_weakens_the_package_equality`, `test_terminal_context_is_exact_and_privately_copied_on_continuation` |
| `V-05` | `docs/impl-guides/merged-review-v4-impl-guide-20260831-1102.md#IMPL-02` | `tests/test_report_content_contract.py` | `probe-payload:v1:eyJhZnRlciI6IiIsImJlZm9yZSI6IiIsIm5ldyI6Iig_UDx0aWNrPmApKD9QPGNvbW1pdD5bMC05YS1mXXt7NDB9fSkoPyFbMC05YS1mXSkoP1A9dGljaykiLCJvbGQiOiIoP1A8dGljaz5gPykoP1A8Y29tbWl0PlswLTlhLWZde3s0MH19KSg_IVswLTlhLWZdKSg_UD10aWNrKSIsInRhcmdldCI6InRlc3RzL3Rlc3RfcmVwb3J0X2NvbnRlbnRfY29udHJhY3QucHkifQ` | `python3 /Users/botmateusz/workspaces/claude/claude-skills/references/scratch_workspace.py run-probes --repo /private/tmp/claude-skills-learning-ingest-20260830-continuation --ref 8a93a944b1a44ad57084877ffcb43381af9b1795 --owner verifier:v4-round1-independent-b --spec probe-specs-verifier-v4/v4-impl02.json --max-live-owners 1 --max-managed-bytes 2000000000 --min-free-bytes 5000000000 --timeout 3600 --json` | match | `test_a_second_declared_line_is_refused_whichever_forms_are_mixed`, `test_both_delimiter_forms_are_admitted_for_every_role`, `test_bullet_colon_and_indent_variations_survive_the_widening`, `test_the_committed_bare_commit_reports_read_under_their_own_role`, `test_trailing_prose_after_the_value_is_never_captured` |
| `V-06` | `docs/impl-guides/merged-review-v4-impl-guide-20260831-1102.md#IMPL-02` | `tests/test_report_content_contract.py` | `probe-payload:v1:eyJhZnRlciI6IiIsImJlZm9yZSI6IiIsIm5ldyI6Iig_UDxjb21taXQ-WzAtOWEtZl17ezM5LDQxfX0pIiwib2xkIjoiKD9QPGNvbW1pdD5bMC05YS1mXXt7NDB9fSkiLCJ0YXJnZXQiOiJ0ZXN0cy90ZXN0X3JlcG9ydF9jb250ZW50X2NvbnRyYWN0LnB5In0` | `python3 /Users/botmateusz/workspaces/claude/claude-skills/references/scratch_workspace.py run-probes --repo /private/tmp/claude-skills-learning-ingest-20260830-continuation --ref 8a93a944b1a44ad57084877ffcb43381af9b1795 --owner verifier:v4-round1-independent-b --spec probe-specs-verifier-v4/v4-impl02.json --max-live-owners 1 --max-managed-bytes 2000000000 --min-free-bytes 5000000000 --timeout 3600 --json` | match | `test_neither_form_admits_a_wrong_length_or_uppercase_value` |
| `V-07` | `docs/impl-guides/merged-review-v4-impl-guide-20260831-1102.md#IMPL-02` | `tests/test_report_content_contract.py` | `probe-payload:v1:eyJhZnRlciI6IiIsImJlZm9yZSI6IiIsIm5ldyI6IiAgICBpZiBsZW4obWF0Y2hlcykgPCAxOlxuICAgICAgICByYWlzZSBWYWx1ZUVycm9yKFxuICAgICAgICAgICAgZlwicmVwb3J0IG11c3QgY2FycnkgZXhhY3RseSBvbmUgZnVsbCA0MC1jaGFyYWN0ZXIge2xhYmVsIXJ9OyBnb3Qge2xlbihtYXRjaGVzKX1cIlxuIiwib2xkIjoiICAgIGlmIGxlbihtYXRjaGVzKSAhPSAxOlxuICAgICAgICByYWlzZSBWYWx1ZUVycm9yKFxuICAgICAgICAgICAgZlwicmVwb3J0IG11c3QgY2FycnkgZXhhY3RseSBvbmUgZnVsbCA0MC1jaGFyYWN0ZXIge2xhYmVsIXJ9OyBnb3Qge2xlbihtYXRjaGVzKX1cIlxuIiwidGFyZ2V0IjoidGVzdHMvdGVzdF9yZXBvcnRfY29udGVudF9jb250cmFjdC5weSJ9` | `python3 /Users/botmateusz/workspaces/claude/claude-skills/references/scratch_workspace.py run-probes --repo /private/tmp/claude-skills-learning-ingest-20260830-continuation --ref 8a93a944b1a44ad57084877ffcb43381af9b1795 --owner verifier:v4-round1-independent-b --spec probe-specs-verifier-v4/v4-impl02.json --max-live-owners 1 --max-managed-bytes 2000000000 --min-free-bytes 5000000000 --timeout 3600 --json` | match | `test_a_second_declared_line_is_refused_whichever_forms_are_mixed` |
| `V-08` | `docs/impl-guides/merged-review-v4-impl-guide-20260831-1102.md#IMPL-03` | `impl-verify/SKILL.md` | `probe-payload:v1:eyJhZnRlciI6IiIsImJlZm9yZSI6IiIsIm5ldyI6Ii0gKipDb21taXQ6Kioge1NIQX0g4oCUIHttZXNzYWdlfVxuIiwib2xkIjoiLSAqKkNvbW1pdDoqKiBge1NIQX1gIOKAlCB7bWVzc2FnZX1cbiIsInRhcmdldCI6ImltcGwtdmVyaWZ5L1NLSUxMLm1kIn0` | `python3 /Users/botmateusz/workspaces/claude/claude-skills/references/scratch_workspace.py run-probes --repo /private/tmp/claude-skills-learning-ingest-20260830-continuation --ref 8a93a944b1a44ad57084877ffcb43381af9b1795 --owner verifier:v4-round1-independent-c --spec probe-specs-verifier-v4/v4-impl03-a.json --max-live-owners 1 --max-managed-bytes 2000000000 --min-free-bytes 5000000000 --timeout 3600 --json` | mismatch | `test_a_receipt_does_not_pin_its_family_ceiling`, `test_delivery_remeasurement_delta_matches_structured_component_arithmetic`, `test_the_green_control_receipt_is_live_and_carries_its_own_arithmetic`, `test_the_recorded_family_maximum_matches_a_live_remeasure` |
| `V-09` | `docs/impl-guides/merged-review-v4-impl-guide-20260831-1102.md#IMPL-03` | `start-impl/SKILL.md` | `probe-payload:v1:eyJhZnRlciI6IiIsImJlZm9yZSI6IiIsIm5ldyI6Ii0gKipSZXN1bHQgY29tbWl0OioqIHtTSEF9LCBvciBgdW5jb21taXR0ZWRgIHdpdGggcmVhc29uXG4iLCJvbGQiOiItICoqUmVzdWx0IGNvbW1pdDoqKiBge1NIQX1gLCBvciBgdW5jb21taXR0ZWRgIHdpdGggcmVhc29uXG4iLCJ0YXJnZXQiOiJzdGFydC1pbXBsL1NLSUxMLm1kIn0` | `python3 /Users/botmateusz/workspaces/claude/claude-skills/references/scratch_workspace.py run-probes --repo /private/tmp/claude-skills-learning-ingest-20260830-continuation --ref 8a93a944b1a44ad57084877ffcb43381af9b1795 --owner verifier:v4-round1-independent-e --spec probe-specs-verifier-v4/v4-impl03-startimpl.json --max-live-owners 1 --max-managed-bytes 2000000000 --min-free-bytes 5000000000 --timeout 3600 --json` | green-control | — |
| `V-10` | `docs/impl-guides/merged-review-v4-impl-guide-20260831-1102.md#IMPL-03` | `tests/test_skill_behaviour.py` | `probe-payload:v1:eyJhZnRlciI6IiIsImJlZm9yZSI6IiIsIm5ldyI6IiAgICAgICAgXCJjdXJyZW50X21lYXN1cmVkX21heF9ieXRlc1wiOiAxMjdfNTg5LFxuICAgICAgICBcImRlbHRhX2J5dGVzXCI6IDAsXG4iLCJvbGQiOiIgICAgICAgIFwiY3VycmVudF9tZWFzdXJlZF9tYXhfYnl0ZXNcIjogMTI3XzU5MSxcbiAgICAgICAgXCJkZWx0YV9ieXRlc1wiOiAyLFxuIiwidGFyZ2V0IjoidGVzdHMvdGVzdF9za2lsbF9iZWhhdmlvdXIucHkifQ` | `python3 /Users/botmateusz/workspaces/claude/claude-skills/references/scratch_workspace.py run-probes --repo /private/tmp/claude-skills-learning-ingest-20260830-continuation --ref 8a93a944b1a44ad57084877ffcb43381af9b1795 --owner verifier:v4-round1-independent-d --spec probe-specs-verifier-v4/v4-impl03-b.json --max-live-owners 1 --max-managed-bytes 2000000000 --min-free-bytes 5000000000 --timeout 3600 --json` | mismatch | `test_delivery_remeasurement_delta_matches_structured_component_arithmetic` |

Ten probes, five managed owners, one probe run per owner and never two live at once. Every payload
above is the byte-exact pair the runner applied and restored; `Reddened` is this run's measured
baseline set difference, never the spec's prediction. Three verdicts are `mismatch` and one is
`green-control`, and the difference between those two words is the whole result: a `mismatch` here
means my *prediction* was the wrong size while the sampled assertion did redden, and the
`green-control` on `V-09` means a delivered change reddened **nothing at all**, which is `IV-01`.

- `V-04` reddened a strict **superset** of its prediction: `test_terminal_context_is_exact_and_privately_copied_on_continuation` guards the same equality term and I did not predict it. The sampled assertion is falsifiable; my prediction was too narrow.
- `V-08` likewise reddened a superset — `test_a_receipt_does_not_pin_its_family_ceiling` also moves when `impl-verify/SKILL.md` loses two bytes.
- `V-10` reddened a strict **subset**: only the chain-head assertion moved. Zeroing the delivery numbers in the Python constant `V4_CONTRACTS_CONTEXT_REMEASUREMENT_HISTORY` cannot reach `green_control_context_remeasurement_defects`, which reads the budget JSON fixture instead. That is a correct reading of a boundary I mispredicted, not a defect: the implementation report's own six green-control changes were made to the fixture, a different artifact from the one this probe mutated.

## Falsifiability samples

| Card | `A` | Sampled | Mutation (old → new) | Reddened (set difference) | Restored |
|------|-----|---------|----------------------|---------------------------|----------|
| `docs/impl-guides/merged-review-v4-impl-guide-20260831-1102.md#IMPL-01` | 11 | 4 — `V-01` `_exact_parent_cycle` continuation call, `V-02` shared-predicate sentinel exemption, `V-03` exact sentinel comparison, `V-04` package-equality `parent_cycle` term; `S = ceil(sqrt(11)) = 4`, singleton mode (`evidence-plan-omitted`), 1 measured baseline + 3 inherited, 5 command actions | `references/review-cycle-phase-contract.py:1720` `_exact_parent_cycle(...)` → `_exact_markdown_path(...)`; `:151-152` `if value == STANDALONE_PARENT_CYCLE:` + `return` → deleted; `:151` exact `==` → `value.strip().casefold() == STANDALONE_PARENT_CYCLE.casefold()`; `:3533` `or exact_terminal_context.parent_cycle != package_identity.parent_cycle` → deleted | `V-01` and `V-02` each: `test_every_parent_cycle_reader_admits_one_exact_set`, `test_standalone_and_parented_packages_rehydrate_alike`, `test_standalone_sentinel_never_weakens_the_package_equality`; `V-03`: `test_every_parent_cycle_reader_admits_one_exact_set`; `V-04`: `test_standalone_sentinel_never_weakens_the_package_equality`, `test_terminal_context_is_exact_and_privately_copied_on_continuation` | byte-identical, `restore_verified: true` on all four |
| `docs/impl-guides/merged-review-v4-impl-guide-20260831-1102.md#IMPL-02` | 7 | 3 — `V-05` optional-delimiter alternative, `V-06` fixed 40-character length, `V-07` single-match strictness; `S = ceil(sqrt(7)) = 3`, singleton mode, 1 measured baseline + 2 inherited, 4 command actions | `tests/test_report_content_contract.py:6410` `` (?P<tick>`?) `` → `` (?P<tick>`) ``; `:6410` `[0-9a-f]{40}` → `[0-9a-f]{39,41}`; `:6417` `if len(matches) != 1:` → `if len(matches) < 1:` | `V-05`: `test_a_second_declared_line_is_refused_whichever_forms_are_mixed`, `test_both_delimiter_forms_are_admitted_for_every_role`, `test_bullet_colon_and_indent_variations_survive_the_widening`, `test_the_committed_bare_commit_reports_read_under_their_own_role`, `test_trailing_prose_after_the_value_is_never_captured`; `V-06`: `test_neither_form_admits_a_wrong_length_or_uppercase_value`; `V-07`: `test_a_second_declared_line_is_refused_whichever_forms_are_mixed` | byte-identical, `restore_verified: true` on all three |
| `docs/impl-guides/merged-review-v4-impl-guide-20260831-1102.md#IMPL-03` | 7 | 3 — `V-08` `impl-verify` declared-commit delimiters, `V-09` `start-impl` declared-commit delimiters, `V-10` delivery successor-receipt arithmetic; `S = ceil(sqrt(7)) = 3`, singleton mode, 3 measured baselines (three distinct targets, so no baseline was inheritable), 6 command actions | `impl-verify/SKILL.md:321` ``- **Commit:** `{SHA}` — {message}`` → `- **Commit:** {SHA} — {message}`; `start-impl/SKILL.md:315` ``- **Result commit:** `{SHA}`, or `uncommitted` with reason`` → ``- **Result commit:** {SHA}, or `uncommitted` with reason``; `tests/test_skill_behaviour.py` delivery `current_measured_max_bytes` 127_591 → 127_589 and `delta_bytes` 2 → 0 | `V-08`: `test_a_receipt_does_not_pin_its_family_ceiling`, `test_delivery_remeasurement_delta_matches_structured_component_arithmetic`, `test_the_green_control_receipt_is_live_and_carries_its_own_arithmetic`, `test_the_recorded_family_maximum_matches_a_live_remeasure`; `V-09`: **empty set** over the whole 224-test `tests.test_skill_behaviour` module — see `IV-01`; `V-10`: `test_delivery_remeasurement_delta_matches_structured_component_arithmetic` | byte-identical, `restore_verified: true` on all three |

`A` counts new or changed assertion-bearing statements attributable to each card, derived from the
delivery diff `3f535f2a..7afe77b9`: 11 added `self.assert*` calls in
`tests/test_review_cycle_phase_contract.py`, 7 in `tests/test_report_content_contract.py`, and for
`IMPL-03` the 5 new `defects.extend`/`defects.append` checks plus the 2 repointed `ContextCostTests`
assertions that the card's own +2 B forced. `IMPL-03` is deliberately **not** recorded as `A = 0`:
it has product bytes to mutate, and mutating them is exactly how `IV-01` was found.

---

## Per-card verification

### IMPL-1 — Let a standalone Goal package rehydrate ✅

**Status:** The two package-identity contracts now agree about the standalone sentinel, one shared
predicate holds the rule, and every value the continuation arm refused before is still refused.

**DoD checklist:**
- [x] The source reading prints `{"continuation_identity": true, "terminal_context": true}` at exit 0 — re-run independently, exit 0; the base blob at `3f535f2a` prints `{"continuation_identity": false, "terminal_context": true}`, so the reading moved for this delivery and not before it.
- [x] `rehydrate_continuation` returns a usable machine for a standalone package, proven by a control differing only in `parent_cycle` — `tests/test_review_cycle_phase_contract.py::CycleAContinuationTests::test_standalone_and_parented_packages_rehydrate_alike` builds both, asserts phase, target cards, target findings, ledger stem and `begin_implementation_attempt`, then compares the two machines' full `__dict__` state with only `parent_cycle` substituted. That last assertion is what makes "differ only in `parent_cycle`" a measurement rather than a claim.
- [x] Every previously refused value is still refused — measured directly against `ContinuationPackageIdentity`: empty string, `docs/impl-guides/g.txt`, and an arbitrary prose sentence each raise `EvidenceViolation`; so do an absolute path and a traversal path.
- [x] No new registry, event log, sidecar, cache, or second lifecycle state store — the delivery adds one pure predicate, `_exact_parent_cycle`, which returns `None` and stores nothing; the whole diff to the module is 26 lines.
- [x] `references/review-cycle-phase-contract.py` holds its 85% branch-coverage floor — measured 85% against floor 85 from the combined dataset, exit 0.
- [x] Existing tests pass; Ruff format, Ruff check and mypy pass — exits 0, 0, 0 (181 files formatted, all checks passed, 16 source files clean).

**Tests:** Unit ✅ and integration ✅ — three new tests, all in `CycleAContinuationTests`, the class running green at 23 tests. Falsifiability: all four sampled mutations reddened; see `## Falsifiability samples`.

**Edge cases:**
- ✅ Sentinel and a real plan path both rehydrate, nothing else does — measured.
- ✅ A near-sentinel is still refused — I measured trailing space, hyphen-minus instead of em dash, and title case; all three raise. `V-03` confirms the guard is load-bearing: weakening the comparison to `strip().casefold()` reddens exactly the test that pins it.
- ✅ The package equality is not weakened — `V-04` deletes the `parent_cycle` term and two independent guards go red.
- ✅ A parented package's behaviour is byte-identical — the state-equality assertion above is the direct evidence.

**Architecture:** ✅ Changes land in `references/review-cycle-phase-contract.py` and its test module, exactly the card's declared scope.

**Notes:** The guide named **three** `parent_cycle` sites and the implementation migrated **two**. I checked this rather than accepting either number: at the base commit, `:489` and `:1706` are validators, while `:560` — which the source finding called "the package-context normaliser" — is `_canonical_terminal_ledger_stem`, a *consumer* that already branched on the sentinel correctly and needed no change. The implementation report's `## Warnings` claim that `parent_cycle` had "exactly two validating copies" is therefore correct, and the guide's own site count was the loose one. I also swept the remaining consumers at HEAD (`:561`, `:574`, `:906`, `:1764`, `:3533`): none makes the unconditional path assumption, so the class is closed.

### IMPL-2 — Teach the report reader the committed commit shape ✅

**Status:** The declared commit reads backticked or bare with a backreference that keeps the two
forms from drifting, and every refusal the card demanded has its own test.

**DoD checklist:**
- [x] The source reading no longer reports the failures caused by the bare commit shape; exact new summary line recorded — I ran the card's own command and measured `Ran 177 tests` then `FAILED (failures=3)`, exit 1, against `Ran 170 tests` / `FAILED (failures=5)` at emission. I then attributed all three survivors individually, and none is a commit-grammar failure.
- [x] A bare full-SHA declared commit is accepted for both roles and a backticked one still is — `test_both_delimiter_forms_are_admitted_for_every_role` loops both roles against both shapes. I also measured it outside the suite: the old backtick-only pattern returns **0** matches on each of the two committed bare-commit reports, and the delivered pattern returns exactly their recorded commits `488a85c9…` and `7f50b111…`.
- [x] A short SHA, a second declared line, a SHA in prose, and a SHA in a fenced or quoted block are each still refused, with a test per case — all five present, plus uppercase, 39/41-character, non-hex-tail, table cell, indented code, HTML comment, strikethrough, the other role's label, and an unterminated delimiter.
- [x] No committed lifecycle artifact is edited, renamed or deleted — `git diff --name-status 3f535f2a..7afe77b9 -- docs/` is empty, and the only `docs/` path in the whole delivery is the implementation report added by the later commit.
- [x] Any failure this card does not close is named with the rule it belongs to — the implementation report names four; I measured three at the committed tree and confirmed the report's own explanation of the difference.
- [x] Existing tests pass; Ruff format, Ruff check and mypy pass — exits 0.

**Tests:** Unit ✅ 7 new tests. Integration ✅ — the module runs over the real committed corpus. Falsifiability: all three sampled mutations reddened, `V-05` reddening five tests including the two-committed-report acceptance test.

**Edge cases:**
- ✅ Both delimiter forms on two lines is still two matches — `V-07` proves the single-match rule is load-bearing.
- ✅ A 39- or 41-character hex run is not a match — `V-06` proves the exact length is load-bearing.
- ✅ Uppercase is not admitted — covered in the same test.
- ✅ A bare SHA followed by an em dash and a subject is admitted with the prose uncaptured — this is the exact shape of the committed verification report, and I read that report's real bytes to confirm it.

**Architecture:** ✅ The change is confined to `tests/test_report_content_contract.py`, the card's declared scope, and reuses the existing `GUARD._visible_lines` masking the card told it to follow.

**Notes on the card's own mismatch.** The card predicted the corpus run would lose "exactly the two bare-commit failures" and the implementation report honestly recorded a `mismatch` because it lost one. I re-derived the arithmetic and the card's premise, not the work, is what was wrong. Both committed reports **were** refused by the old grammar — I measured 0 matches for each — and both **are** read correctly now. The second report's module failure never depended on the grammar: it is owned by the prose-claim rule, which returns before `report_result_commit` is called. The card's DoD anticipated exactly this by requiring the new summary line "whatever it is" and by requiring unclosed failures to be named rather than silenced, and both requirements are met. The card is whole.

### IMPL-3 — Publish the commit shape the reader accepts ✅

**Status:** Both template lines now publish the backticked full-SHA form, `start-impl`'s
`uncommitted` alternative survives intact, and the byte cost was re-recorded rather than absorbed —
but one of the two delivered lines is pinned by no assertion at all, which is `IV-01`.

**DoD checklist:**
- [x] The source reading prints both booleans `true` at exit 0 — re-run independently, exit 0; both print `false` at the base blob.
- [x] `start-impl`'s `uncommitted` alternative is still published and still legal — the delivered line reads ``- **Result commit:** `{SHA}`, or `uncommitted` with reason``, and the placeholder and the alternative are both intact.
- [x] Any other skill publishing a declared-commit line is corrected too, or the search is recorded as finding none — see the note below; I am recording this as met and stating the tension rather than hiding it.
- [x] `python3 tools/skill_payload_budget.py` exits 0 and no recorded exemption goes stale — exit 0; the only over-target exemption is `design-prototype` at 43,942 B, still current.
- [x] `tests/test_skill_behaviour.py` passes, including its context-budget assertions — green inside the runner; I independently re-derived the arithmetic it now records.
- [x] Existing tests pass — see `### Regressions`.

**Tests:** Unit ✅ — the card's reading returns both booleans true. Integration ✅ — budget and skill-behaviour contract both exit 0. Falsifiability: `V-08` and `V-10` reddened; **`V-09` reddened nothing**, which is a finding about the guard, not about the delivered bytes.

**Edge cases:**
- ✅ Adding two backtick pairs must not cross a byte target — `impl-verify/SKILL.md` measures 32,972 B against a 33,000 B target, **28 B of headroom**. It did not cross, so this is not a finding, but the margin is thin enough to name.
- ✅ The backticks must not terminate or corrupt the surrounding fence — the template block still parses; the commit line sits inside it intact.
- ✅ A placeholder still reads as a placeholder — `{SHA}` is still a placeholder, now delimited.

**Architecture:** ✅ The two template lines are the card's declared scope. Two further paths —
`tests/test_skill_behaviour.py` and `tests/fixtures/skill-behaviour/context-budget.json` — were
changed by the integrator and are outside every worker receipt; that is examined under
`### Consistency across cards`, and I found the receipts honest about it.

**Notes on the "correct the class" bullet.** The DoD offers two dispositions — correct the other
skills, or record the search as finding none — and the delivery did literally neither: it found six
other skills publishing a bare `{SHA}` declared-commit line and left them. I measured the claim
rather than accepting it. `REPORT_COMMIT_LABEL` covers only the `implementation` and `verification`
roles, and `REPORT_ROLE_NAME` is `-(?:impl-report|verify-report)-\d{8}-\d{4}\.md$`, so the reader
reaches only those two report kinds. I opened all six sites: `product-review:155`,
`extended-code-review:112`, `pragmatic-review:136`, `redo-code-review:181` and `outcome-review:288`
publish audit-report metadata, and `review-cycle:339` publishes a cycle-plan header. None produces a
report whose filename that grammar reads. The class the finding is about — a template whose own
reader refuses what it publishes — is therefore exactly the two the card names, and the six textual
near-matches are recorded rather than silently dropped. I am counting the bullet met on that
reading, and naming the gap between its literal wording and its intent so a later reader can
disagree with me on the evidence.

**Notes on the card's observable.** The implementation report flagged that the card's reading checks
only the **opening** backtick. I measured it, and it is worse than reported — the observable and the
real reader now disagree in *both* directions. A half-backticked template line makes the card's
reading return `true` while `report_result_commit` returns 0 matches and refuses it; and the
original bare form, the exact defect `OP-01` was raised about, makes the reading return `false`
while the delivered reader now **accepts** it. The delivered bytes are correct either way, so this
is not an open defect in the templates. It is a defect in the expected effect, which
`references/review-lifecycle.md` assigns to `outcome-review` rather than to a card, and `IV-01`'s
recommended repair — an assertion over the published bytes — would subsume it.

---

## Holistic audit

### Consistency across cards — ✅

The three cards own disjoint surfaces and no two touch the same file. The one cross-card interaction
is real and was handled correctly: `IMPL-03`'s two added bytes moved the `delivery` family's live
invocation maximum, because `impl-verify` is that family's `measured_max_skill`, which broke seven
`ContextCostTests` assertions pinned to a now-stale figure. CLAUDE.md warns in as many words that an
edit here can silently rewrite recorded history, so I checked that first rather than last. It did
not: `PIECE1_CONTEXT_REMEASUREMENT_HISTORY`, `B0_CONTEXT_REMEASUREMENT_HISTORY` and
`IV_ROUND2_CONTEXT_REMEASUREMENT_HISTORY` are **byte-identical** between base and HEAD (SHA-256 of
each sliced constant matches), and the budget fixture is purely additive — a structural key diff
shows `v4_contracts_remeasurement` and its rationale added to all five families, **no key removed
from any family**, and exactly one value changed anywhere: `delivery.measured_max_bytes` 127,589 →
127,591. The raw line diff looks like deletions only because the JSON was reordered.

I re-derived the arithmetic independently: `impl-verify/SKILL.md` grew 32,970 → 32,972 B and
`start-impl/SKILL.md` 28,127 → 28,129 B, and the live `invocation_bytes("impl-verify")` reads
127,591, exactly the recorded successor figure. The delivery delta of +2 B with component
`impl-verify/SKILL.md: +2` is truthful, and `start-impl`'s own +2 B correctly contributes nothing
because it is not the family maximum. The new arm is also load-bearing rather than decorative:
`V-08` and `V-10` both redden it.

### Regressions — ⚠️

`python3 tools/concurrent_test_run.py` reported `Ran 1860 tests in 970.7s across 46 modules
(2 failed)` and exited **1**. Both failing modules were examined rather than attributed by
assumption.

1. `tests.test_report_content_contract` — `FAILED (failures=3)`. Every one is a content defect in a
   committed, immutable report from an earlier round, and each names its own subject:
   `ChainHeadInImplementationReportsTests.test_no_post_rule_report_violates_the_chain_head_rule` on
   `…-iv-guide-20260831-0002-impl-report-20260831-1016.md`;
   `ChainHeadInImplementationReportsTests.test_the_pre_rule_corpus_would_have_failed_and_is_load_bearing`,
   the corpus leak of that same rule; and
   `DirectProtectedAdmissionInVerificationReportsTests.test_every_post_rule_verification_report_has_one_valid_direct_record`
   on `…-verify-report-20260830-2318.md`. None is a declared-commit-grammar failure — I confirmed
   that directly by measuring the delivered grammar against both reports, where it returns their
   exact commits. The implementation report predicted this exact set at the committed tree, and my
   independent run reproduces it. **Not this round's to fix**, and not repairable by editing those
   artifacts.
2. `tests.test_scratch_workspace_contract` — `FAILED (failures=1)` on
   `test_a_grandchild_cannot_outlive_the_probe_child_bound`, whose message is "the child never
   reached its grandchild before the bound". This is a timing assertion, and the host was at load
   average 179–352 on 12 CPUs from unrelated local work (Flutter test engines, an `openclaw` process
   and a long `rg`) for the whole run. I re-measured it alone:
   `python3 -m unittest tests.test_scratch_workspace_contract.ScratchWorkspaceContractTests.test_a_grandchild_cannot_outlive_the_probe_child_bound`
   → `Ran 1 test in 6.515s`, `OK`, **exit 0**. It is a contention artifact in a module this round
   does not touch, and it is excluded from the passing count on that measurement rather than on the
   implementation report's say-so.

No card that an earlier committed verification report marked `verified` was downgraded here — there
is no earlier report, this being the first pass — so no `IV-nn` is owed under the downgrade rule.
The build is clean: Ruff format, Ruff check, mypy and shellcheck all exit 0.

### Missed aspects — ⚠️

Both original source findings are fully addressed and neither carries an unimplemented remainder.
Two things the guide did not carry surfaced anyway and are recorded as `IV-01` and `IV-02` below.

The six other skills publishing a bare `{SHA}` declared-commit line are **not** promoted to a
finding: I measured that none is read by `report_result_commit`, so none can produce the refusal
`OP-01` describes, and manufacturing work for a textual resemblance would be invention rather than
review. They are named here so a future widening of `REPORT_ROLE_NAME` has somewhere to start.

### Implementation cleanliness — ✅

No debug or WIP code, no commented-out blocks, no new TODOs. The two commits are cleanly separated
into the fix and its report. `git status --porcelain` was empty at the start of this pass and is
empty now. The `## Deviations from plan` section of the implementation report is unusually candid —
it records its own mismatch, its own discarded gate run, a defect it found in its own work after
committing, and the fact that one writer delivered no card walk — and every deviation I re-measured
held up.

### Quality metrics — ✅

All five published coverage floors pass from the combined dataset: `references/finding_guard.py`
92% (floor 91), `tools/*` 84% (floor 83), `references/scratch_workspace.py` 83% (floor 83),
`references/review-cycle-phase-contract.py` 85% (floor 85), `references/learning_report_guard.py`
98% (floor 95). The floor most relevant to this delivery is the phase contract's, and it sits
exactly **at** its floor with no headroom. The whole cross-language Node block is green: `npm ci`,
the `npm audit` policy check (0 advisory paths, 0 approved exceptions), `npm run test` (371 tests,
366 pass, 0 fail, 5 skipped), `npm run test:coverage` (receipt `status: passed`, 371 tests),
`npm run format:check` and `npm run lint`, each exit 0. No mutation score is claimed; ten individual
falsifying changes were applied, measured and restored instead.

### Security & performance of new code — ✅

The delivery adds one pure validating predicate and widens one read-only regular expression. There
is no new input surface, no I/O, no network, no persistence, and no unbounded loop or retry. The
widened pattern is anchored, bounded to exactly 40 hexadecimal characters, and guarded by a
backreference, so it admits no shape the old one refused beyond the one deliberate bare form — a
claim `V-05`, `V-06` and `V-07` each independently falsify.

### Post-staging re-run, and the five defects it caught in this report — ⚠️ then ✅

CLAUDE.md requires a gate whose input includes the round's own artifacts to be measured with those
artifacts staged. This report was therefore `git add`-ed and the seven modules that
`grep -l tracked_markdown_records tests/*.py` names were re-run against it, skipping
`tests/contract_support.py`, which `unittest discover` cannot collect.

| Module | Exit (first staged run) | Exit (after repair) |
|---|---|---|
| `tests.test_falsifiable_card_contract` | 0 | 0 |
| `tests.test_goal_loop_contract` | 0 | 0 |
| `tests.test_finding_guard` | 0 | 0 |
| `tests.test_lightweight_contract` | 0 | 0 |
| `tests.test_review_cycle_change_brief_contract` | 0 | 0 |
| `tests.test_runtime_execution_contract` | 0 | 0 |
| `tests.test_report_content_contract` | **1**, `FAILED (failures=8)` | **1**, `FAILED (failures=3)` |

Staging this report took that module from 3 failures to 8, and **all five new failures were defects
in this report**, caught before it was committed rather than after. They are recorded here because a
verification that hid its own repaired defects would be asking for trust it had just demonstrated it
should not get.

1. `CanonicalProbePayloadEvidenceTests.test_every_git_derived_post_rule_probe_row_replays_at_its_report_commit`
   — `row 8: payload JSON/base64url is not in its one canonical form`. Row 8 is `V-08`, the only
   probe whose payload contains a non-ASCII character (the em dash in `— {message}`). I had encoded
   the payload with `json.dumps`'s default `ensure_ascii=True`, which escapes it to `—`, while
   `_canonical_payload_json` specifies `ensure_ascii=False`. Nine rows were canonical and one was
   not, which is exactly the shape of defect an eyeball comparison of base64 blobs never finds. All
   ten payloads are now produced by the module's own `encode_probe_payload` and round-trip through
   its own `decode_probe_payload`.
2. `CostVectorStatesItsNumberTests.test_every_post_boundary_report_states_its_prompt_context_number`
   — the field named "Prompt bytes … context bytes" and `PROMPT_CONTEXT_DIMENSION` matches
   `prompt/context bytes`. The dimension was therefore not stated at all, even though both numbers
   were present. The cell now names the dimension and discharges it with its numbers.
3. `CostVectorReadingTests.test_the_reading_finds_no_defective_carrier_on_the_current_tree` and
   4. `CostVectorStatesItsNumberTests.test_the_recorded_exception_still_names_a_live_defect` — the
   same defect leaking corpus-wide (`1 of 23 post-boundary carrier(s)`) and through the exception
   register. Both closed with it.
5. `DirectProtectedAdmissionInVerificationReportsTests.test_every_post_rule_verification_report_has_one_valid_direct_record`
   — two errors: `direct protected-admission section contains prose or content outside its JSON
   fence`, and `verification report has no parseable current protected-admission envelope`. The
   first was my derivation notes sitting under the section heading; they now sit above it, and the
   section carries the fence alone. The second was the `Protected admission` metadata field spelling
   its six bindings as separate backticked names and values rather than as the six backticked
   `key=value` clauses `_parse_current_protected_envelope` accepts. Worth naming precisely: the
   launch brief asked for "six backticked bindings", and six backticked bindings is exactly what the
   first draft had — the parser wants six backticked *assignments*, and only running it says so.

After the repairs the module reports `FAILED (failures=3)` and **none of the three names this
report**; they are the same three pre-existing failures on two committed immutable reports set out
under `### Regressions`. The other six modules were re-run after the repair as well and all remained
at exit 0.

---

## Findings (sorted by severity)

| ID | Type | Severity | Source | Location | Problem | Recommendation |
|----|------|----------|--------|----------|---------|----------------|
| IV-01 | Missing test | ⚠️ med. | IMPL-3 | `start-impl/SKILL.md:315` | The delivered declared-commit template line is pinned by **no assertion anywhere in the suite**. Probe `V-09` removed its backticks — reproducing exactly the `OP-01` defect this round was raised to fix — and the reddened set over the whole 224-test `tests.test_skill_behaviour` module was **empty**. The sibling line in `impl-verify/SKILL.md` is pinned today only incidentally: `V-08` reddens four tests because that file happens to be the `delivery` family's byte maximum, so the guard is over its *size*, not its *content*, and it evaporates the moment another skill becomes the maximum. The card's own observable cannot substitute, because it disagrees with the real reader in both directions: it returns `true` for a half-backticked line `report_result_commit` refuses, and `false` for the bare line that reader now accepts. | Add one content assertion over the published bytes — for each report-producing template, extract the declared-commit line and require `report_result_commit` to read it — so a regression of either template reddens on its own account rather than through a byte count. This subsumes the weak observable as a side effect. |
| IV-02 | DoD gap | ⚠️ med. | holistic | `tools/durable_projection.py:315-318`, `start-impl/SKILL.md:325`, `impl-verify/SKILL.md:339` | Both delivery templates mandate a `- **Cost vector:**` metadata bullet, and `CostVectorStatesItsNumberTests` requires any report carrying it to state a number — while `durable_projection.py` refuses **any** report carrying that bullet, unconditionally, with `projection refused: manual cost vector is not runtime receipt evidence`. An author following either published template therefore produces a report whose own compact-projection tool rejects it. This is the same defect class as `OP-01`, one surface over: a template publishing a shape its own reader refuses. Measured on the committed implementation report under test (exit 2) and on this verification report, which is why the compact projection below is a refusal rather than eight fields. Two receipt-carrying reports without the bullet project successfully, so the tool itself works; the conflict is the templates'. | Decide which surface owns the cost evidence and make the other agree: either drop the mandated bullet from both templates and let the `runtime-cost-receipt-v1` fence be the sole source, or teach `durable_projection.py` to accept a bullet that accompanies a valid receipt. Do not weaken `CostVectorStatesItsNumberTests` — it is the rule keeping the bullet honest while the bullet exists. |

## Expected effects

| Finding | Observable | Read how | Value at emission |
|---|---|---|---|
| `docs/impl-guides/merged-review-v4-impl-guide-20260831-1102-verify-report-20260831-1733.md#IV-01` | the set of tests that redden when `start-impl/SKILL.md`'s declared-commit backticks are removed | From the target repository root, with the pinned venv first on `PATH` and `PYTHONPATH` unset, write a probe spec containing one probe with `target_path` `start-impl/SKILL.md`, `payload_old` ``- **Result commit:** `{SHA}`, or `uncommitted` with reason\n``, `payload_new` ``- **Result commit:** {SHA}, or `uncommitted` with reason\n``, `command` `python3 -m unittest tests.test_skill_behaviour`, and `predicted_reddened_tests` `[]`; then run `python3 /Users/botmateusz/workspaces/claude/claude-skills/references/scratch_workspace.py run-probes --repo <target-repository> --ref <exact-40-character-commit-sha> --owner verifier:<identity> --spec <that spec path> --max-live-owners 1 --max-managed-bytes 2000000000 --min-free-bytes 5000000000 --timeout 3600 --json` and record the row's `observed_reddened_tests` array. | `[]` — an empty reddened set with verdict `green-control`, measured at `8a93a944b1a44ad57084877ffcb43381af9b1795` |
| `docs/impl-guides/merged-review-v4-impl-guide-20260831-1102-verify-report-20260831-1733.md#IV-02` | whether the compact projection of a report written to the published template is produced or refused | From the target repository root run `python3 tools/durable_projection.py --root . --commit <the report's own declared commit> --artifact-path docs/impl-guides/merged-review-v4-impl-guide-20260831-1102-impl-report-20260831-1516.md` and record the first output line and the exit code. | `projection refused: manual cost vector is not runtime receipt evidence` at exit 2 |

## Recommendation

- ⚠️ **New target IV planning required** — this report emitted `IV-01, IV-02`. Run `/impl-guide docs/impl-guides/merged-review-v4-impl-guide-20260831-1102-verify-report-20260831-1733.md low`; do not use this route for dirty card rows alone.

## Suggested CLAUDE.md Updates

### Known Issues Updates
- RESOLVED: the standalone-continuation rehydration refusal and the declared-commit grammar mismatch are both closed and independently verified at `8a93a944b1a44ad57084877ffcb43381af9b1795`.
- ADD: `tools/durable_projection.py` refuses any report carrying the `- **Cost vector:**` bullet that both delivery templates mandate, so the compact projection is currently unobtainable for a template-conformant report (`IV-02`).

### Pattern Clarifications
- **Quality gates:** the published block's `tools/concurrent_test_run.py` runs 46 modules at once, and on a loaded host its timing assertions fail for the host's reasons. `tests.test_scratch_workspace_contract.ScratchWorkspaceContractTests.test_a_grandchild_cannot_outlive_the_probe_child_bound` failed under load average 179–352 and passed in 6.5 s alone. Two consecutive rounds have now hit this; the practice of re-measuring a suspicious red serially before attributing it deserves to be written beside the gate block rather than rediscovered each time.

### New Patterns to Document
- **Successor context-remeasurement receipts:** when an edit moves a family's live invocation maximum, the established repair is to retain the previous receipt as pinned history, add a named successor receipt, and repoint only the chain-head assertion. `merged-review-v4` follows the `IV round-2` precedent and adds `retained_context_remeasurement_history_defects` pinning for its predecessor, which is what makes the retained history genuinely immutable rather than merely unedited.

## Handoff
- Source: `docs/impl-guides/merged-review-v4-impl-guide-20260831-1102.md`, `docs/impl-guides/merged-review-v4-impl-guide-20260831-1102-impl-report-20260831-1516.md`, `none`
- Scope: `docs/impl-guides/merged-review-v4-impl-guide-20260831-1102.md#IMPL-01`, `docs/impl-guides/merged-review-v4-impl-guide-20260831-1102.md#IMPL-02`, `docs/impl-guides/merged-review-v4-impl-guide-20260831-1102.md#IMPL-03`, IV-01, IV-02
- State: `verified`
- Evidence: `8a93a944b1a44ad57084877ffcb43381af9b1795`; strongest independent commands `python3 tools/concurrent_test_run.py` (1,860 tests, 46 modules, 3 pre-existing failures on two committed immutable reports and one contention artifact green on serial re-measurement) and `python3 -m unittest tests.test_report_content_contract` (`Ran 177 tests`, `FAILED (failures=3)`); ten managed-probe mutations applied, measured and restored byte-identical across five owners, with the final global audit clean at zero managed paths
- Next: `/impl-guide docs/impl-guides/merged-review-v4-impl-guide-20260831-1102-verify-report-20260831-1733.md low`
