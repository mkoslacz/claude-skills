# Implementation Verification Report

**Delivery round:** 1 of 5
**Source:** `docs/impl-guides/operator-findings-20260825-0016-cutover-and-speed-impl-guide-20260825-0026.md`, `docs/impl-guides/operator-findings-20260825-0016-cutover-and-speed-impl-guide-20260825-0026-impl-report-20260825-0835.md`, `none`

## Verification moment
- **Date:** 2026-08-25 09:16:00
- **Branch:** main
- **Commit:** `6dbcae2ef4ce0ee279f75c409f6333faaae16cec` — docs: record the cutover-and-speed implementation [IMPL-01..IMPL-12]
- **Impl guide:** `docs/impl-guides/operator-findings-20260825-0016-cutover-and-speed-impl-guide-20260825-0026.md`
- **Implementation report:** `docs/impl-guides/operator-findings-20260825-0016-cutover-and-speed-impl-guide-20260825-0026-impl-report-20260825-0835.md`
- **Goal doc:** `docs/impl-guides/operator-findings-20260825-0016-cutover-and-speed-impl-guide-20260825-0026-goal.md`
- **First guide:** `docs/impl-guides/operator-findings-20260825-0016-cutover-and-speed-impl-guide-20260825-0026.md`
- **Parent cycle:** `docs/impl-guides/review-cycle-delivery-20260825-0023.md`
- **Severity floor:** medium
- **Start profile:** promoted
- **Previous verification-chain head:** none
- **Attempted cards:** `docs/impl-guides/operator-findings-20260825-0016-cutover-and-speed-impl-guide-20260825-0026.md#IMPL-01`, `docs/impl-guides/operator-findings-20260825-0016-cutover-and-speed-impl-guide-20260825-0026.md#IMPL-02`, `docs/impl-guides/operator-findings-20260825-0016-cutover-and-speed-impl-guide-20260825-0026.md#IMPL-03`, `docs/impl-guides/operator-findings-20260825-0016-cutover-and-speed-impl-guide-20260825-0026.md#IMPL-04`, `docs/impl-guides/operator-findings-20260825-0016-cutover-and-speed-impl-guide-20260825-0026.md#IMPL-05`, `docs/impl-guides/operator-findings-20260825-0016-cutover-and-speed-impl-guide-20260825-0026.md#IMPL-06`, `docs/impl-guides/operator-findings-20260825-0016-cutover-and-speed-impl-guide-20260825-0026.md#IMPL-07`, `docs/impl-guides/operator-findings-20260825-0016-cutover-and-speed-impl-guide-20260825-0026.md#IMPL-08`, `docs/impl-guides/operator-findings-20260825-0016-cutover-and-speed-impl-guide-20260825-0026.md#IMPL-09`, `docs/impl-guides/operator-findings-20260825-0016-cutover-and-speed-impl-guide-20260825-0026.md#IMPL-10`, `docs/impl-guides/operator-findings-20260825-0016-cutover-and-speed-impl-guide-20260825-0026.md#IMPL-11`, `docs/impl-guides/operator-findings-20260825-0016-cutover-and-speed-impl-guide-20260825-0026.md#IMPL-12`
- **Source reports:** `docs/audits/operator-findings-20260825-0016-cutover-and-speed.md`, `docs/audits/operator-findings-20260824-1901-delivery-terminal-states.md`, `docs/audits/operator-findings-20260824-1813-context-packet-git-fanout.md`, `docs/audits/operator-findings-20260824-1727-guide-me-self-containment.md`, `docs/audits/operator-findings-20260823-2348-suite-speed-and-loop-guard.md`, `docs/audits/operator-findings-20260822-1643-default-optimization-admission.md`, `docs/audits/operator-findings-20260822-0954-memoization-expected-effect.md`
- **Reviewer:** Claude (impl-verify skill)
- **Toolkit version:** 10.0.0
- **Reasoning tier applied:** independent verification / final — `standard/promoted` floor raised to the strongest judged rung: model `claude-opus-5`, effort `xhigh`, read from this run's own harness launch record, never economy. The strongest final implementing rung in the report under test is `claude-opus-5` / `xhigh` (its nine `high` cards); this verification matches it.
- **Protected admission:** `resolved_model=claude-opus-5`, `resolved_effort=xhigh`, `expected_base=6dbcae2ef4ce0ee279f75c409f6333faaae16cec`, `no_history_run_id=ad25e9504f33872af`, `execution_owner=execution:ad25e9504f33872af`, `verdict_owner=verdict:ad25e9504f33872af`
- **Routing receipt:** source `docs/impl-guides/operator-findings-20260825-0016-cutover-and-speed-impl-guide-20260825-0026.md` plus the 25 refs in its Handoff Scope; open set `119 / 753` at admission, re-derived here by `finding_guard.py check`. Route: fresh no-history sub-agent verification, authority `final`, capability `independent verification`, rung `claude-opus-5`/`xhigh`. Expected base `6dbcae2ef4ce0ee279f75c409f6333faaae16cec`; started HEAD identical, so the clean-ancestor fast-forward arm was never reached. Workspace: the primary checkout for read-only measurement, one managed detached worktree for every mutation. Execution owner `execution:ad25e9504f33872af` and verdict owner `verdict:ad25e9504f33872af` are the same fresh protected verifier, which the direct-admission route permits; neither is a writer. No fallback and no escalation fired.
- **Cost vector:** tokens — runtime-reported token and spend totals are `unavailable` to this session; wall clock — Python suite 229.6 s, Node block ~7 min, two managed probe batches 307.6 s and 118.9 s, whole verification ~26 min; coordination — 0 sub-agent launches, 0 handoffs, 0 retries, 2 managed probe batches under 1 live owner. **Prompt/context bytes** of every family, live-derived at this commit with the CLAUDE.md budget one-liner: `review` **110,112 B** (ceiling 124,000 B), `delivery` **122,168 B** (ceiling 137,000 B), `experience` **124,221 B** (ceiling 144,000 B), `memory` **75,523 B** (ceiling 85,000 B), `design` **51,416 B** (ceiling 57,000 B). This verification changes no mandatory invocation path, so its own delta is 0 B.
- **Managed-probe capacity evidence:** limits `max_live_owners` 1, `max_managed_bytes` 2,000,000,000, `min_free_bytes` 2,000,000,000 on both batches. Conservative estimate 23,285,760 allocated / 20,556,970 logical bytes by "git ls-tree blob sizes rounded to filesystem allocation unit 4096, plus directory/.git overhead"; 0 declared checkout filters neutralized, sparse checkout disabled, 0 submodule entries. Both batches admitted with `admitted: true`; live-owner concurrency never exceeded 1; no refusal.
- **Managed-probe owner closeout:** `verifier:ad25e9504f33872af` closed `{"clean": true, "lease_absent": true, "path_absent": true, "proof_error": null, "registration_absent": true}` after each batch; `restorations_verified` 8 of 8 and 3 of 3, `reset_failures` 0.
- **Source-integrity evidence:** measured before and after every batch and identical: HEAD `6dbcae2ef4ce0ee279f75c409f6333faaae16cec`, `head_tree == index_tree == d9fe61f89990b040f0df083c26acfa55ae18ccb4`, tracked bytes 20,549,914, index entries 1,049, refs 65, local Git config lines 12, `impl-save/*` tags 0, `worktree-wf_*` branches 0. The only untracked paths were the two probe specs this verification authored. Two worktrees beyond the primary checkout are pre-existing and foreign to this round (`/private/tmp/claude-skills-o0.IL9qKY`, `…-mutation-evidence-1011`); neither was created, modified nor removed here. No shared Git administration was touched.
- **Final post-join global audit:** `python3 /Users/botmateusz/workspaces/claude/claude-skills/references/scratch_workspace.py audit --repo /Users/botmateusz/workspaces/claude/claude-skills --assert-clean --json` — recorded below under Regressions.

## Protected independent admission

```json
{"admission_started_at":"2026-08-25T06:49:47.766Z","admitted_writer_rows":[{"final_head":"6dbcae2ef4ce0ee279f75c409f6333faaae16cec","joined_at":"2026-08-25T06:49:43.821Z","owner":"session:fbdceea4-0b80-457d-b64b-fb9988ee5328","terminal_state":"complete","workspace_closeout":"clean"}],"direct_launch_receipt":{"accepted_effort":"xhigh","accepted_model":"claude-opus-5","admitted_writer_owners":["session:fbdceea4-0b80-457d-b64b-fb9988ee5328"],"execution_owner":"execution:ad25e9504f33872af","expected_base":"6dbcae2ef4ce0ee279f75c409f6333faaae16cec","issued_at":"2026-08-25T06:49:47.766Z","no_history_run_id":"ad25e9504f33872af","verdict_owner":"verdict:ad25e9504f33872af"},"schema":"direct-protected-admission-v1","verifier_resolved_effort":"xhigh","verifier_resolved_model":"claude-opus-5"}
```

## Dashboard

| Metric | Value |
|--------|-------|
| Total cards | 12 |
| ✅ Implemented | 11 (91.7%) |
| ⚠️ Partial | 1 (8.3%) |
| ❌ Not implemented | 0 (0%) |
| 🔀 Differently than plan | 0 |
| 🗑️ No longer needed | 0 |
| Total DoD points | 56 |
| DoD points met | 55 (98.2%) |
| Tests required | 24 (one unit + one integration scenario per card) |
| Tests existing | 24 (100%) |
| Tests passing | 1667 / 1667 |
| Falsifiability samples recorded | 12 of 12 walked cards |
| Branch coverage (changed files) | `tools/*` 89%, `references/finding_guard.py` 92%, `references/scratch_workspace.py` 83%, `references/review-cycle-phase-contract.py` 86% |
| Mutation score (changed files) | N/A — named falsifiability probes recorded per card below |
| New findings (holistic audit) | 1 |

## Completion score: 95.8%

Calculate: (11 × 1.0 + 1 × 0.5) / (12 − 0) × 100 = 95.83%.

---

## Card verification

| Card | Outcome | Evidence |
|------|---------|----------|
| `docs/impl-guides/operator-findings-20260825-0016-cutover-and-speed-impl-guide-20260825-0026.md#IMPL-01` | verified | `cac9c10`; both recorded readings re-measured here `0` and `0`; `FS-IMPL-01` reddens `test_every_family_has_a_recorded_ceiling` and `test_no_invocation_exceeds_its_family_ceiling` on a ceiling lowered below its measured maximum |
| `docs/impl-guides/operator-findings-20260825-0016-cutover-and-speed-impl-guide-20260825-0026.md#IMPL-02` | verified | `116e2c8`; six-file census re-measured `0`, both extra modules absent, no module imports any deleted name, and the full suite collects 1,667 tests with `0` `unittest.loader._FailedTest` |
| `docs/impl-guides/operator-findings-20260825-0016-cutover-and-speed-impl-guide-20260825-0026.md#IMPL-03` | partial | `43a7331`; census re-measured `0` and the renamed refusal reason carries no `candidate-` prefix, but the control literal `full-singleton` and the retired key `grouping_route: candidate-grouped-v3` survive as live instructions in `impl-verify/SKILL.md` — see the detailed section below |
| `docs/impl-guides/operator-findings-20260825-0016-cutover-and-speed-impl-guide-20260825-0026.md#IMPL-04` | verified | `0bb3174`; live derivation re-measured `review` 110,112 B and `delivery` 122,168 B, both ceilings lowered, the new `references/optimization-shadow-contract.md` on no skill's mandatory path; `FS-IMPL-04` reddens its closed-shape guard |
| `docs/impl-guides/operator-findings-20260825-0016-cutover-and-speed-impl-guide-20260825-0026.md#IMPL-05` | verified | `f5bdfcd`; all four published floors pass from one combined dataset (92/89/83/86), no floor lowered, no deleted module retained, the five `NODE_*` constants and their paragraphs gone together. `FS-IMPL-05` is a **green control** — recorded as `IV-01`, which does not change this card's outcome |
| `docs/impl-guides/operator-findings-20260825-0016-cutover-and-speed-impl-guide-20260825-0026.md#IMPL-06` | verified | `6969dac`; inside a test run `shutil.which("git")` resolves to the shim directory's developer-git symlink while `shutil.which("python3")` stays `/usr/local/bin/python3`; `FS-IMPL-06` reddens three entry-point assertions when the `PATH` prepend is deleted |
| `docs/impl-guides/operator-findings-20260825-0016-cutover-and-speed-impl-guide-20260825-0026.md#IMPL-07` | verified | `18ca7ea`; the named test re-measured **15.77 s** real against the 60 s threshold and the 71.38 s / 86.66 s baselines; `FS-IMPL-07` reddens `test_the_retained_parse_result_is_immutable` when the `frozenset` retention is removed |
| `docs/impl-guides/operator-findings-20260825-0016-cutover-and-speed-impl-guide-20260825-0026.md#IMPL-08` | verified | `58cf61b`; the adapted counting recipe re-measured **672** git processes against the 1,000 threshold, `Ran 38 tests`, `OK`; `references/finding_guard.py` unmodified; `FS-IMPL-08` reddens the module on an argument reorder |
| `docs/impl-guides/operator-findings-20260825-0016-cutover-and-speed-impl-guide-20260825-0026.md#IMPL-09` | verified | `54f0401`; `concurrent_test_run` present in all four copies, the three documented fences byte-identical (sha256 `05750e8bd9f4d84f…`), all four floors reported from the combined dataset, gate wall clock 229.6 s against the 1,700 s threshold; `FS-IMPL-09` matched exactly |
| `docs/impl-guides/operator-findings-20260825-0016-cutover-and-speed-impl-guide-20260825-0026.md#IMPL-10` | verified | `3c9ee36`; the `guide-me` keyword command re-measured `4`, `review-cycle/SKILL.md` 32,886 B ≤ 33,000 B with `skill_payload_budget.py` exit 0, no family ceiling raised; `FS-IMPL-10` matched exactly |
| `docs/impl-guides/operator-findings-20260825-0016-cutover-and-speed-impl-guide-20260825-0026.md#IMPL-11` | verified | `a2e224e`; the post-boundary restricted reading re-measured **0 violators of 1 carrier**, the assertion opens the report corpus ancestry-gated at `2e5e687` with `d2-fixtures/` excluded, floors (233 / 16) not equalities, waiver bijection self-invalidating |
| `docs/impl-guides/operator-findings-20260825-0016-cutover-and-speed-impl-guide-20260825-0026.md#IMPL-12` | verified | `0e8d3ee`; membership-shape pin over the five `runtime-execution.md` readers and the twenty `review-lifecycle.md` readers, subject set derived with no literal count; `FS-IMPL-12` reddens four pin assertions on an anchor swap |

## Verification chain

- Report under test: `docs/impl-guides/operator-findings-20260825-0016-cutover-and-speed-impl-guide-20260825-0026-impl-report-20260825-0835.md`
- Previous verification-chain head: `none`
- New head: `docs/impl-guides/operator-findings-20260825-0016-cutover-and-speed-impl-guide-20260825-0026-verify-report-20260825-0916.md`
- Attempted set: all twelve — `docs/impl-guides/operator-findings-20260825-0016-cutover-and-speed-impl-guide-20260825-0026.md#IMPL-01` … `docs/impl-guides/operator-findings-20260825-0016-cutover-and-speed-impl-guide-20260825-0026.md#IMPL-12`
- Re-measured set: the same twelve. This is the first pass, so the attempted set is every initial target card and no card abstains as `not checked`.
- Cumulative verified set: `IMPL-01`, `IMPL-02`, `IMPL-04`, `IMPL-05`, `IMPL-06`, `IMPL-07`, `IMPL-08`, `IMPL-09`, `IMPL-10`, `IMPL-11`, `IMPL-12` — eleven of twelve; `IMPL-03` remains open on this same guide.

---

## Probe results

| Probe | Card | Target | Payload (old → new) | Command | Verdict | Reddened (set difference) |
|-------|------|--------|----------------------|---------|---------|---------------------------|
| `FS-IMPL-01` | `docs/impl-guides/operator-findings-20260825-0016-cutover-and-speed-impl-guide-20260825-0026.md#IMPL-01` | `tests/fixtures/skill-behaviour/context-budget.json` | `probe-payload:v1:eyJhZnRlciI6IiIsImJlZm9yZSI6IiIsIm5ldyI6IiAgICAgIFwiY2VpbGluZ19ieXRlc1wiOiAxMTAwMDAsXG4gICAgICBcIm1lYXN1cmVkX21heF9ieXRlc1wiOiAxMTAxMTIsXG4iLCJvbGQiOiIgICAgICBcImNlaWxpbmdfYnl0ZXNcIjogMTI0MDAwLFxuICAgICAgXCJtZWFzdXJlZF9tYXhfYnl0ZXNcIjogMTEwMTEyLFxuIiwidGFyZ2V0IjoidGVzdHMvZml4dHVyZXMvc2tpbGwtYmVoYXZpb3VyL2NvbnRleHQtYnVkZ2V0Lmpzb24ifQ` | `python3 /Users/botmateusz/workspaces/claude/claude-skills/references/scratch_workspace.py run-probes --repo /Users/botmateusz/workspaces/claude/claude-skills --ref 6dbcae2ef4ce0ee279f75c409f6333faaae16cec --owner verifier:ad25e9504f33872af --spec fs-probes-a.json --spec fs-probes-b.json --max-live-owners 1 --max-managed-bytes 2000000000 --min-free-bytes 2000000000 --timeout 3000 --json` | match | `test_every_family_has_a_recorded_ceiling`, `test_no_invocation_exceeds_its_family_ceiling` |
| `FS-IMPL-03` | `docs/impl-guides/operator-findings-20260825-0016-cutover-and-speed-impl-guide-20260825-0026.md#IMPL-03` | `tools/probe_runner.py` | `probe-payload:v1:eyJhZnRlciI6IiIsImJlZm9yZSI6IiIsIm5ldyI6IiAgICAgICAgICAgIHJlYXNvbj1cImNhbmRpZGF0ZS1hdHRyaWJ1dGFibGUtZXZpZGVuY2UtcGxhblwiLCIsIm9sZCI6IiAgICAgICAgICAgIHJlYXNvbj1cInZhbGlkLWF0dHJpYnV0YWJsZS1ldmlkZW5jZS1wbGFuXCIsIiwidGFyZ2V0IjoidG9vbHMvcHJvYmVfcnVubmVyLnB5In0` | `python3 /Users/botmateusz/workspaces/claude/claude-skills/references/scratch_workspace.py run-probes --repo /Users/botmateusz/workspaces/claude/claude-skills --ref 6dbcae2ef4ce0ee279f75c409f6333faaae16cec --owner verifier:ad25e9504f33872af --spec fs-probes-a.json --spec fs-probes-b.json --max-live-owners 1 --max-managed-bytes 2000000000 --min-free-bytes 2000000000 --timeout 3000 --json` | match | `test_a_valid_plan_alone_selects_grouped_evidence` |
| `FS-IMPL-04` | `docs/impl-guides/operator-findings-20260825-0016-cutover-and-speed-impl-guide-20260825-0026.md#IMPL-04` | `references/optimization-shadow-contract.md` | `probe-payload:v1:eyJhZnRlciI6IiIsImJlZm9yZSI6IiIsIm5ldyI6Ikl0IGNyZWF0ZXMgZXZpZGVuY2Ugb25seS4iLCJvbGQiOiJJdCBjcmVhdGVzIGV2aWRlbmNlIG9ubHk7IGl0IGRvZXMgbm90IGFkbWl0IGEgY2FuZGlkYXRlLCBzd2l0Y2ggYSBzZWxlY3Rvciwgb3IgY2hhbmdlIGEgZGVmYXVsdC4iLCJ0YXJnZXQiOiJyZWZlcmVuY2VzL29wdGltaXphdGlvbi1zaGFkb3ctY29udHJhY3QubWQifQ` | `python3 /Users/botmateusz/workspaces/claude/claude-skills/references/scratch_workspace.py run-probes --repo /Users/botmateusz/workspaces/claude/claude-skills --ref 6dbcae2ef4ce0ee279f75c409f6333faaae16cec --owner verifier:ad25e9504f33872af --spec fs-probes-a.json --spec fs-probes-b.json --max-live-owners 1 --max-managed-bytes 2000000000 --min-free-bytes 2000000000 --timeout 3000 --json` | mismatch | `test_economy_and_candidate_cannot_own_the_verdict_or_default`, `test_the_surviving_b0_procedure_is_closed` |
| `FS-IMPL-05` | `docs/impl-guides/operator-findings-20260825-0016-cutover-and-speed-impl-guide-20260825-0026.md#IMPL-05` | `tools/review_route_plan.py` | `probe-payload:v1:eyJhZnRlciI6IiIsImJlZm9yZSI6IiIsIm5ldyI6IiIsIm9sZCI6IiAgICBpZiBhbnkocGFydCBpbiB7XCJcIiwgXCIuXCIsIFwiLi5cIn0gZm9yIHBhcnQgaW4gcGF0aC5wYXJ0cykgb3IgcGF0aC5wYXJ0c1swXSA9PSBcIi5naXRcIjpcbiAgICAgICAgcmFpc2UgUm91dGVQbGFuUmVmdXNlZChmXCJ7bGFiZWx9IGlzIG5vdCBhIHNhZmUgcmVwb3NpdG9yeS1yZWxhdGl2ZSBwYXRoXCIpXG4iLCJ0YXJnZXQiOiJ0b29scy9yZXZpZXdfcm91dGVfcGxhbi5weSJ9` | `python3 /Users/botmateusz/workspaces/claude/claude-skills/references/scratch_workspace.py run-probes --repo /Users/botmateusz/workspaces/claude/claude-skills --ref 6dbcae2ef4ce0ee279f75c409f6333faaae16cec --owner verifier:ad25e9504f33872af --spec fs-probes-a.json --spec fs-probes-b.json --max-live-owners 1 --max-managed-bytes 2000000000 --min-free-bytes 2000000000 --timeout 3000 --json` | green-control | — |
| `FS-IMPL-06` | `docs/impl-guides/operator-findings-20260825-0016-cutover-and-speed-impl-guide-20260825-0026.md#IMPL-06` | `tests/__init__.py` | `probe-payload:v1:eyJhZnRlciI6IiIsImJlZm9yZSI6IiIsIm5ldyI6IiIsIm9sZCI6IiAgICBvcy5lbnZpcm9uW1wiUEFUSFwiXSA9IG9zLnBhdGhzZXAuam9pbihcbiAgICAgICAgKGRpcmVjdG9yeSwgb3MuZW52aXJvbi5nZXQoXCJQQVRIXCIsIG9zLmRlZnBhdGgpKVxuICAgIClcbiIsInRhcmdldCI6InRlc3RzL19faW5pdF9fLnB5In0` | `python3 /Users/botmateusz/workspaces/claude/claude-skills/references/scratch_workspace.py run-probes --repo /Users/botmateusz/workspaces/claude/claude-skills --ref 6dbcae2ef4ce0ee279f75c409f6333faaae16cec --owner verifier:ad25e9504f33872af --spec fs-probes-a.json --spec fs-probes-b.json --max-live-owners 1 --max-managed-bytes 2000000000 --min-free-bytes 2000000000 --timeout 3000 --json` | mismatch | `test_a_child_process_inherits_the_same_resolution`, `test_the_install_only_ever_adds_an_entry_and_never_drops_one`, `test_the_prepended_directory_shadows_git_and_nothing_else` |
| `FS-IMPL-07` | `docs/impl-guides/operator-findings-20260825-0016-cutover-and-speed-impl-guide-20260825-0026.md#IMPL-07` | `tests/test_goal_loop_contract.py` | `probe-payload:v1:eyJhZnRlciI6IiIsImJlZm9yZSI6IiIsIm5ldyI6IiAgICByZXR1cm4gZGVzdGluYXRpb25zIiwib2xkIjoiICAgIHJldHVybiBmcm96ZW5zZXQoZGVzdGluYXRpb25zKSIsInRhcmdldCI6InRlc3RzL3Rlc3RfZ29hbF9sb29wX2NvbnRyYWN0LnB5In0` | `python3 /Users/botmateusz/workspaces/claude/claude-skills/references/scratch_workspace.py run-probes --repo /Users/botmateusz/workspaces/claude/claude-skills --ref 6dbcae2ef4ce0ee279f75c409f6333faaae16cec --owner verifier:ad25e9504f33872af --spec fs-probes-a.json --spec fs-probes-b.json --max-live-owners 1 --max-managed-bytes 2000000000 --min-free-bytes 2000000000 --timeout 3000 --json` | match | `test_the_retained_parse_result_is_immutable` |
| `FS-IMPL-08` | `docs/impl-guides/operator-findings-20260825-0016-cutover-and-speed-impl-guide-20260825-0026.md#IMPL-08` | `tools/context_packet.py` | `probe-payload:v1:eyJhZnRlciI6IiIsImJlZm9yZSI6IiIsIm5ldyI6Il9naXQocm9vdCwgXCJyZXYtcGFyc2VcIiwgZlwie2NvbW1pdH1ee3tjb21taXR9fVwiLCBcIkhFQURcIiwgXCItLXNob3ctdG9wbGV2ZWxcIikiLCJvbGQiOiJfZ2l0KHJvb3QsIFwicmV2LXBhcnNlXCIsIFwiLS1zaG93LXRvcGxldmVsXCIsIGZcIntjb21taXR9Xnt7Y29tbWl0fX1cIiwgXCJIRUFEXCIpIiwidGFyZ2V0IjoidG9vbHMvY29udGV4dF9wYWNrZXQucHkifQ` | `python3 /Users/botmateusz/workspaces/claude/claude-skills/references/scratch_workspace.py run-probes --repo /Users/botmateusz/workspaces/claude/claude-skills --ref 6dbcae2ef4ce0ee279f75c409f6333faaae16cec --owner verifier:ad25e9504f33872af --spec fs-probes-a.json --spec fs-probes-b.json --max-live-owners 1 --max-managed-bytes 2000000000 --min-free-bytes 2000000000 --timeout 3000 --json` | mismatch | `test_active_direct_package_packets_each_card_and_the_combined_set`, `test_body_only_fields_cannot_supply_the_guide_package_tuple`, `test_builder_reads_the_committed_blob_not_a_changed_worktree_file`, `test_changed_digest_selects_every_recursive_original_for_full_read`, `test_checkout_head_must_equal_the_expected_base`, `test_cli_uses_stdin_stdout_and_does_not_create_a_packet_file`, `test_committed_blob_reads_ignore_local_git_replacement_refs`, `test_cross_file_anchor_refuses_before_packet_use`, `test_directly_cited_evidence_rows_are_scanned_for_links`, `test_duplicate_requested_identity_refuses`, `test_exact_committed_bytes_digests_coverage_and_package_tuple`, `test_fenced_card_source_and_nonclosing_fence_text_are_inert`, `test_fenced_finding_and_handoff_rows_cannot_supply_structure`, `test_hostile_packet_shapes_refuse_to_trusted_full_reads`, `test_inert_commonmark_blocks_cannot_supply_a_finding_row`, `test_legacy_finding_heading_and_wrapped_identity_refuse`, `test_malformed_cli_packet_uses_trusted_requests_for_full_reads`, `test_markdown_commands_remain_inert_data`, `test_missing_exact_source_blocks_and_names_every_attempted_original`, `test_mixed_valid_and_invalid_card_sources_refuse_without_dropping_valid_path`, `test_mixed_valid_and_invalid_links_keep_every_discovered_original`, `test_omitted_cited_effect_row_refuses_even_with_valid_other_digests`, `test_recursive_parse_refusal_keeps_every_discovered_original`, `test_reference_refusal_keeps_a_later_valid_exact_link`, `test_reference_style_links_refuse_as_unsupported_structure`, `test_rejected_packet_cannot_inject_an_extra_fallback_path`, `test_repository_and_commit_validate_in_one_positional_rev_parse`, `test_requested_implementation_card_requires_the_package_tuple`, `test_same_line_abbreviated_ref_uses_the_prior_exact_path_only`, `test_scope_membership_is_an_exact_identity_not_a_substring`, `test_shortcut_reference_links_refuse_with_their_definition_target`, `test_unresolved_markdown_link_blocks_instead_of_becoming_instructions`, `test_unsupported_identity_retains_its_safe_original_path`, `test_verifier_binds_the_packet_to_caller_supplied_request_order` |
| `FS-IMPL-12` | `docs/impl-guides/operator-findings-20260825-0016-cutover-and-speed-impl-guide-20260825-0026.md#IMPL-12` | `tests/test_skill_behaviour.py` | `probe-payload:v1:eyJhZnRlciI6IiIsImJlZm9yZSI6IiIsIm5ldyI6IiAgICBcInJ1bnRpbWUtZXhlY3V0aW9uLm1kXCI6IGZyb3plbnNldChcbiAgICAgICAge1xuICAgICAgICAgICAgXCJraWNrc3RhcnRcIixcbiIsIm9sZCI6IiAgICBcInJ1bnRpbWUtZXhlY3V0aW9uLm1kXCI6IGZyb3plbnNldChcbiAgICAgICAge1xuICAgICAgICAgICAgXCJpbXBsLWd1aWRlXCIsXG4iLCJ0YXJnZXQiOiJ0ZXN0cy90ZXN0X3NraWxsX2JlaGF2aW91ci5weSJ9` | `python3 /Users/botmateusz/workspaces/claude/claude-skills/references/scratch_workspace.py run-probes --repo /Users/botmateusz/workspaces/claude/claude-skills --ref 6dbcae2ef4ce0ee279f75c409f6333faaae16cec --owner verifier:ad25e9504f33872af --spec fs-probes-a.json --spec fs-probes-b.json --max-live-owners 1 --max-managed-bytes 2000000000 --min-free-bytes 2000000000 --timeout 3000 --json` | mismatch | `test_a_sixth_mandatory_reader_does_not_redden_the_pin`, `test_every_anchored_citation_is_still_mandatory`, `test_reconditioning_any_anchored_citation_reddens_the_pin`, `test_the_named_anchors_cannot_be_deleted_from_the_pin` |
| `FS-IMPL-09` | `docs/impl-guides/operator-findings-20260825-0016-cutover-and-speed-impl-guide-20260825-0026.md#IMPL-09` | `CLAUDE.md` | `probe-payload:v1:eyJhZnRlciI6IiIsImJlZm9yZSI6IiIsIm5ldyI6InB5dGhvbjMgLW0gY292ZXJhZ2UgcmVwb3J0IC0taW5jbHVkZT0ndG9vbHMvKicgLS1mYWlsLXVuZGVyPTgxIiwib2xkIjoicHl0aG9uMyAtbSBjb3ZlcmFnZSByZXBvcnQgLS1pbmNsdWRlPSd0b29scy8qJyAtLWZhaWwtdW5kZXI9ODMiLCJ0YXJnZXQiOiJDTEFVREUubWQifQ` | `python3 /Users/botmateusz/workspaces/claude/claude-skills/references/scratch_workspace.py run-probes --repo /Users/botmateusz/workspaces/claude/claude-skills --ref 6dbcae2ef4ce0ee279f75c409f6333faaae16cec --owner verifier:ad25e9504f33872af --spec fs-probes-b.json --max-live-owners 1 --max-managed-bytes 2000000000 --min-free-bytes 2000000000 --timeout 3000 --json` | match | `test_ci_runs_the_coverage_commands_the_docs_publish`, `test_every_documented_gate_block_copy_is_identical` |
| `FS-IMPL-10` | `docs/impl-guides/operator-findings-20260825-0016-cutover-and-speed-impl-guide-20260825-0026.md#IMPL-10` | `review-cycle/SKILL.md` | `probe-payload:v1:eyJhZnRlciI6IiIsImJlZm9yZSI6IiIsIm5ldyI6IiIsIm9sZCI6IiBBXG50ZXJtaW5hbCBgQkxPQ0tFRGAgYWxzbyBlbmRzIHRoZSBkcml2ZW4gdHVybiBieSAqKnByb2R1Y2luZyB0aGUgYGd1aWRlLW1lYCB3YWxrdGhyb3VnaCBpbiB0aGVcbnJlcGx5Kio6IHRoZSBleGFjdCBxdWVzdGlvbiwgd2h5IGl0IGNhbm5vdCBiZSBhbnN3ZXJlZCB3aXRob3V0IHRoZSBvcGVyYXRvciwgYW5kIG9uZSByb3cgcGVyIG9wdGlvblxud2l0aCB3aGF0IGl0IGNvc3RzLiBDb3B5IHRoYXQgaW50byB0aGUgbGVkZ2VyLCBuYW1pbmcgYGd1aWRlLW1lL1NLSUxMLm1kYCBieSBwYXRoLiBSZXN0YXRpbmcgdGhlXG5ibG9jayBpcyBub3QgZW5kaW5nIHRoZSB0dXJuIOKAlCB0aGUgb3BlcmF0b3IgaXMgdGhlIGJsb2NrZXIgYW5kIG5vdGhpbmcgZWxzZSB0ZWxscyBoaW0uIiwidGFyZ2V0IjoicmV2aWV3LWN5Y2xlL1NLSUxMLm1kIn0` | `python3 /Users/botmateusz/workspaces/claude/claude-skills/references/scratch_workspace.py run-probes --repo /Users/botmateusz/workspaces/claude/claude-skills --ref 6dbcae2ef4ce0ee279f75c409f6333faaae16cec --owner verifier:ad25e9504f33872af --spec fs-probes-b.json --max-live-owners 1 --max-managed-bytes 2000000000 --min-free-bytes 2000000000 --timeout 3000 --json` | match | `test_a_terminal_block_routes_the_operator_to_the_walkthrough`, `test_the_walkthrough_skill_is_not_isolated_to_its_own_file` |
| `FS-IMPL-11` | `docs/impl-guides/operator-findings-20260825-0016-cutover-and-speed-impl-guide-20260825-0026.md#IMPL-11` | `docs/impl-guides/operator-findings-20260825-0016-cutover-and-speed-impl-guide-20260825-0026-impl-report-20260825-0835.md` | `probe-payload:v1:eyJhZnRlciI6IiIsImJlZm9yZSI6IiIsIm5ldyI6IioqRmFtaWx5IGNvbnRleHQgb2YgdGhlIGZhbWlsaWVzIHRoaXMgcm91bmQgY2hhbmdlZCwgYXQgYmFzZSBhbmQgaGVhZCoqIiwib2xkIjoiKipQcm9tcHQvY29udGV4dCBieXRlcyBvZiB0aGUgZmFtaWxpZXMgdGhpcyByb3VuZCBjaGFuZ2VkLCBhdCBiYXNlIGFuZCBoZWFkKioiLCJ0YXJnZXQiOiJkb2NzL2ltcGwtZ3VpZGVzL29wZXJhdG9yLWZpbmRpbmdzLTIwMjYwODI1LTAwMTYtY3V0b3Zlci1hbmQtc3BlZWQtaW1wbC1ndWlkZS0yMDI2MDgyNS0wMDI2LWltcGwtcmVwb3J0LTIwMjYwODI1LTA4MzUubWQifQ` | `python3 /Users/botmateusz/workspaces/claude/claude-skills/references/scratch_workspace.py run-probes --repo /Users/botmateusz/workspaces/claude/claude-skills --ref 6dbcae2ef4ce0ee279f75c409f6333faaae16cec --owner verifier:ad25e9504f33872af --spec fs-probes-b.json --max-live-owners 1 --max-managed-bytes 2000000000 --min-free-bytes 2000000000 --timeout 3000 --json` | mismatch | — |

`FS-IMPL-11`'s empty set is a **non-measurement, not a green control**, and the two are indistinguishable in the runner's output. The managed probe mutates the worktree, while `tracked_report_corpus` takes each subject's regular **stage-0 blob** as content authority, so that mutation was invisible to the command by design. `IMPL-11`'s falsifiability was therefore re-measured with a **staged** mutation and is recorded in the row below; the raw probe row is kept here rather than deleted, because a discarded non-measurement is exactly what hides this failure mode from the next reader.

## Falsifiability samples

| Card | `A` | Sampled | Mutation (old → new) | Reddened (set difference) | Restored |
|------|-----|---------|----------------------|---------------------------|----------|
| `docs/impl-guides/operator-findings-20260825-0016-cutover-and-speed-impl-guide-20260825-0026.md#IMPL-01` | 5 | 3 — `test_a_receipt_does_not_pin_its_family_ceiling`, `test_a_lowered_ceiling_is_legal_but_one_at_the_maximum_is_not`, `test_every_family_has_a_recorded_ceiling` (now calling the extracted `recorded_ceiling_defects()`) | `tests/fixtures/skill-behaviour/context-budget.json` `review.ceiling_bytes` `124000` → `110000`, below its 110,112 B measured maximum | `test_every_family_has_a_recorded_ceiling`, `test_no_invocation_exceeds_its_family_ceiling` | byte-identical (`restorations_verified` 8/8, `reset_failures` 0) |
| `docs/impl-guides/operator-findings-20260825-0016-cutover-and-speed-impl-guide-20260825-0026.md#IMPL-02` | 0 | 0 — recorded zero: a deletion-only card (8 files, 17,332 deletions, **zero insertions**), so it introduced no assertion to mutate. Its falsifiable evidence is structural instead and was re-measured: the six-file census prints `0`, and the whole suite collects 1,667 tests with `0` `unittest.loader._FailedTest` — the exact shape a dangling module-level import would produce | — | — | — |
| `docs/impl-guides/operator-findings-20260825-0016-cutover-and-speed-impl-guide-20260825-0026.md#IMPL-03` | 155 | 13 — `test_the_observer_counts_only_canonical_reads_and_retains_nothing`, `test_a_check_process_emits_exactly_one_observer_line`, `test_observer_json_is_accepted_only_by_check`, `test_gate_plan_main_prints_the_plan_in_process_and_returns_its_status`, `test_gate_plan_main_returns_one_for_a_refused_plan`, `test_path_is_accepted_only_by_gate_plan`, `test_the_role_plan_is_the_only_plan_and_carries_no_route`, `test_the_retired_gate_route_flag_is_rejected_by_name_not_aliased`, `test_the_retired_reader_route_value_is_rejected_by_name_not_aliased`, `test_the_retired_route_flag_is_rejected_by_name_not_aliased`, `test_no_staged_gate_route_selector_survives_in_the_dispatcher`, `test_a_static_invalid_plan_refuses_before_allocation`, `test_a_retired_grouping_route_key_refuses_before_allocation` | `tools/probe_runner.py` `reason="valid-attributable-evidence-plan"` → `reason="candidate-attributable-evidence-plan"` | `test_a_valid_plan_alone_selects_grouped_evidence` | byte-identical |
| `docs/impl-guides/operator-findings-20260825-0016-cutover-and-speed-impl-guide-20260825-0026.md#IMPL-04` | 29 | 6 — `test_the_surviving_b0_procedure_is_closed`, `test_the_contract_left_the_mandatory_invocation_path`, `test_no_deleted_apparatus_is_described_as_if_it_still_ran`, `test_the_two_surviving_observer_splitters_are_still_named`, `test_semantic_projection_cannot_become_a_caller_assertion`, `test_retry_or_post_result_binding_cannot_be_relaxed` | `references/optimization-shadow-contract.md` — the sentence "It creates evidence only; it does not admit a candidate, switch a selector, or change a default." → "It creates evidence only." | `test_economy_and_candidate_cannot_own_the_verdict_or_default`, `test_the_surviving_b0_procedure_is_closed` | byte-identical |
| `docs/impl-guides/operator-findings-20260825-0016-cutover-and-speed-impl-guide-20260825-0026.md#IMPL-05` | 18 | 5 — `test_a_non_string_key_in_the_plan_object_is_refused`, `test_a_malformed_expected_head_is_refused`, `test_a_malformed_source_digest_is_refused`, `test_an_unsafe_or_non_canonical_expected_path_is_refused`, `test_a_duplicate_expected_path_is_refused` | `tools/review_route_plan.py` — delete `_safe_path`'s two-line `.git`/`..`/`.` containment branch and its `RoutePlanRefused` raise | **empty set** — `green-control`; the module stayed green (34 tests, `OK`). Recorded as `IV-01`; per the skill this is a finding about that test, not a failed verification step, so `IMPL-05` keeps its `verified` outcome | byte-identical |
| `docs/impl-guides/operator-findings-20260825-0016-cutover-and-speed-impl-guide-20260825-0026.md#IMPL-06` | 39 | 7 — `test_git_resolves_to_the_developer_binary_inside_a_test_run`, `test_the_prepended_directory_shadows_git_and_nothing_else`, `test_a_child_process_inherits_the_same_resolution`, `test_the_install_only_ever_adds_an_entry_and_never_drops_one`, `test_a_host_without_a_developer_git_keeps_the_ambient_path`, `test_a_resolver_that_raises_keeps_the_ambient_path`, `test_an_unwritable_temporary_directory_keeps_the_ambient_path` | `tests/__init__.py` — delete the `os.environ["PATH"] = os.pathsep.join(...)` prepend | `test_a_child_process_inherits_the_same_resolution`, `test_the_install_only_ever_adds_an_entry_and_never_drops_one`, `test_the_prepended_directory_shadows_git_and_nothing_else` | byte-identical |
| `docs/impl-guides/operator-findings-20260825-0016-cutover-and-speed-impl-guide-20260825-0026.md#IMPL-07` | 7 | 3 — `test_equal_text_yields_equal_destinations_across_calls`, `test_mutating_a_result_cannot_corrupt_a_later_call`, `test_distinct_text_is_parsed_on_its_own_terms` | `tests/test_goal_loop_contract.py` `return frozenset(destinations)` → `return destinations` | `test_the_retained_parse_result_is_immutable` | byte-identical |
| `docs/impl-guides/operator-findings-20260825-0016-cutover-and-speed-impl-guide-20260825-0026.md#IMPL-08` | 3 | 2 — `test_repository_and_commit_validate_in_one_positional_rev_parse` and the two changed assertions inside the existing HEAD-precondition and top-level refusal tests | `tools/context_packet.py` — move `--show-toplevel` from first to last in the single `rev-parse` | 34 ids across `tests.test_context_packet`, including `test_repository_and_commit_validate_in_one_positional_rev_parse`; the prediction was narrower than the blast radius because `_validate_repository_and_commit` is reached from seven production sites | byte-identical |
| `docs/impl-guides/operator-findings-20260825-0016-cutover-and-speed-impl-guide-20260825-0026.md#IMPL-09` | 45 | 7 — `test_it_collects_exactly_what_unittest_discover_would`, `test_the_largest_module_starts_first`, `test_an_empty_tests_directory_is_an_error_not_a_green_run`, `test_each_module_runs_under_branch_coverage`, `test_each_module_writes_a_shard_named_after_itself`, `test_coverage_file_selects_where_the_dataset_and_shards_land`, `test_the_child_environment_selects_that_shard` | `CLAUDE.md` gate fence `--include='tools/*' --fail-under=83` → `--fail-under=81` | `test_ci_runs_the_coverage_commands_the_docs_publish`, `test_every_documented_gate_block_copy_is_identical` | byte-identical (`restorations_verified` 3/3) |
| `docs/impl-guides/operator-findings-20260825-0016-cutover-and-speed-impl-guide-20260825-0026.md#IMPL-10` | 4 | 2 — `test_the_walkthrough_skill_is_not_isolated_to_its_own_file`, `test_a_terminal_block_routes_the_operator_to_the_walkthrough` | `review-cycle/SKILL.md` — delete the terminal-`BLOCKED` `guide-me` walkthrough sentence | `test_a_terminal_block_routes_the_operator_to_the_walkthrough`, `test_the_walkthrough_skill_is_not_isolated_to_its_own_file` | byte-identical |
| `docs/impl-guides/operator-findings-20260825-0016-cutover-and-speed-impl-guide-20260825-0026.md#IMPL-11` | 31 | 6 — `test_the_subject_derivation_is_still_reading_the_corpus`, `test_every_post_boundary_report_states_its_prompt_context_number`, `test_the_recorded_exception_still_names_a_live_defect`, `test_the_pinned_d2_fixture_is_excluded_and_does_not_deadlock_the_sweep`, `test_a_field_stating_a_byte_number_is_clean`, `test_a_field_naming_a_file_instead_of_a_number_is_a_defect` | **this report's own `Cost vector`**, staged: `**Prompt/context bytes**` → `**Context footprint**` | `test_every_post_boundary_report_states_its_prompt_context_number`, `test_the_recorded_exception_still_names_a_live_defect` | byte-identical (`cmp` against a pre-mutation copy), re-staged, module green again |
| `docs/impl-guides/operator-findings-20260825-0016-cutover-and-speed-impl-guide-20260825-0026.md#IMPL-12` | 12 | 4 — `test_every_anchored_citation_is_still_mandatory`, `test_reconditioning_any_anchored_citation_reddens_the_pin`, `test_a_sixth_mandatory_reader_does_not_redden_the_pin`, `test_an_anchored_skill_that_vanished_reddens_the_pin` | `tests/test_skill_behaviour.py` — swap `"impl-guide"` for `"kickstart"` in the `runtime-execution.md` classification anchor | `test_a_sixth_mandatory_reader_does_not_redden_the_pin`, `test_every_anchored_citation_is_still_mandatory`, `test_reconditioning_any_anchored_citation_reddens_the_pin`, `test_the_named_anchors_cannot_be_deleted_from_the_pin` | byte-identical |

---

## Per-card verification

### IMPL-1 — Delete the ceiling's self-derivation ✅

**Status:** The self-derivation is gone and lowering a ceiling is now legal, while a ceiling at or below its measured maximum still fails.

**DoD checklist:**
- [x] `grep -c 'expected_ceiling = refloored' tests/test_skill_behaviour.py` → `0`
- [x] `grep -c 'or record a new measured_max_bytes' tests/fixtures/skill-behaviour/context-budget.json` → `0`
- [x] Lowering no longer produces a headroom defect, while a ceiling at the maximum still fails — measured directly by `FS-IMPL-01`, which reddened `test_every_family_has_a_recorded_ceiling` and `test_no_invocation_exceeds_its_family_ceiling` at `ceiling_bytes = 110000` against a 110,112 B maximum
- [x] Retained B0/B2/B5 history still rejects a coordinated predecessor rewrite — `test_retained_b0_b2_history_rejects_coordinated_predecessor_rewrite` green in the full run
- [x] Whole published quality block green in both languages

**Tests:** Unit ✅ 2 new (`test_a_receipt_does_not_pin_its_family_ceiling`, `test_a_lowered_ceiling_is_legal_but_one_at_the_maximum_is_not`) plus the extracted `recorded_ceiling_defects()` shared by probe and live test. Integration ✅.

**Architecture:** ✅ Confined to the gate module and its fixture.

**Notes:** The report's deviation 4 — deleting a mutation subtest and replacing it with a two-directional test — is the right move: the deleted subtest asserted precisely the equality the card ordered removed.

---

### IMPL-2 — Delete the shadow apparatus and everything that only exists to feed it ✅

**Status:** All eight files are absent and nothing imports them.

**DoD checklist:**
- [x] All eight files absent; six-file census prints nothing (re-measured `0`)
- [x] No module imports any of them, and `unittest discover` collects with **zero** `_FailedTest` across 1,667 tests
- [x] The report records, per deleted test module, deleted-with-its-tool or rewritten
- [x] Whole published quality block green in both languages

**Edge cases:**
- ✅ Zero `unittest.loader._FailedTest` — measured on the full run
- ⚠️ The card's `grep` edge case, read literally, still returns 17 hits outside `docs/`. **Every one is either a guard asserting those names are absent** (`tests/test_runtime_execution_contract.py`'s absent-name list, `tests/test_lifecycle_gate_dispatch.py`'s retired-route tuple) **or a comment explaining the deletion** (`tests/test_review_route_plan.py:459`). There is no live reference to a deleted module, which is the DoD's actual wording ("No module in the repository imports any of them") and is met. The implementation report flagged this honestly at its own commit (deviation 5).
- ✅ Collected count fell by exactly the deleted modules' own tests, reconciled in the report's `Baseline tests` / `Final tests` arithmetic

**Architecture:** ✅ Deletion only — 8 files, 17,332 deletions, zero insertions.

---

### IMPL-3 — Cut the five surviving routes over and delete the two that lost ⚠️

**Status:** The code-side cutover is complete and the census is `0`, but two live instruction sentences in `impl-verify/SKILL.md` still describe the deleted two-arm world — including a documented spec key the tool now refuses by name.

**DoD checklist:**
- [x] The census command prints `0` (re-measured)
- [ ] **No control literal from the five enabled pairs survives anywhere outside `docs/`** — **MISSING**: `full-singleton`, the control of `candidate-grouped-v3`, survives in `impl-verify/SKILL.md`. `full-staged-v2`, `full-extended-review-v2`, `full-latest-review-v2` and `full-redo-review-v2` survive only inside tests as retirement/absence guards, which is legitimate; `full-singleton` in a `SKILL.md` is not.
- [x] The compact-transport decision is recorded as deleted, with its measurement
- [x] The renamed refusal reason carries no `candidate-` prefix (`valid-attributable-evidence-plan`, `evidence-plan-invalid-before-allocation`) and its assertions pass
- [x] Whole published quality block green in both languages

**What survives, exactly.** `impl-verify/SKILL.md` lines 198–200 read:

> Only `grouping_route: candidate-grouped-v3` with valid `evidence_plan` groups. An absent route, or an explicit candidate with a static-invalid plan but valid ordinary probes, uses full-singleton before allocation; an unknown/malformed `grouping_route` refuses.

Three things are wrong with that text on the delivered tree, and I measured the first:

1. **A spec written as instructed is refused.** `tools/probe_runner.py` holds `RETIRED_GROUPING_ROUTE_KEY = "grouping_route"` and rejects it by name. A spec carrying `"grouping_route": "candidate-grouped-v3"` exits `1` with `grouping_route is retired; a top-level evidence_plan selects grouped execution and 'candidate-grouped-v3' names no route`. The card's own new test `test_a_retired_grouping_route_key_refuses_before_allocation` asserts exactly this — the code guard landed, the documentation did not follow.
2. **`full-singleton` is the deleted control literal** the DoD names.
3. **The described fallback is inverted.** The sentence says a static-invalid plan "uses full-singleton before allocation"; the current contract *refuses* it before allocation rather than degrading into a singleton batch, which is what `references/worker-execution-protocol.md` states correctly.

**Why this is the card's and not another's.** `impl-verify/SKILL.md` is in IMPL-05's declared file scope, not IMPL-03's — but the unmet criterion is IMPL-03's repository-wide DoD, and its "What to do" step 1 orders deleting "the prose that describes a choice between arms", which this is. IMPL-03 already widened scope to five Markdown files for exactly this reason and fixed the identical defect in `start-impl/SKILL.md`, which is clean; `impl-verify/SKILL.md` was missed.

**Severity of the miss.** It fails closed and loudly — a refused batch, not corrupted evidence — but it misdirects every future `/impl-verify` run, and this verification is itself the first to pay that cost. It is an ordinary dirty card: repairable on the same guide, and it mints no new finding lineage.

**Tests:** Unit ✅ 46 new test definitions; the retired-route refusals are pinned by name. Integration ✅ all four named modules pass.

---

### IMPL-4 — Move the shadow contract off the mandatory path and bring the ceilings down ✅

**Status:** The relocation is a genuine file-content trim into a new conditionally-cited reference, and both families fell far past their targets.

**DoD checklist:**
- [x] `review` **110,112 B** ≤ 124,252 B (a 29,140 B fall) and `delivery` **122,168 B** ≤ 134,190 B (a 27,022 B fall) — each well beyond the required 15,000 B
- [x] No family's `ceiling_bytes` rose; `review` 154,000 → 124,000 and `delivery` 165,000 → 137,000 both **fell**
- [x] The relocation is a file-content trim into the new `references/optimization-shadow-contract.md` (10,215 B), which `invocation_files()` places on **no** skill's mandatory path; no existing mandatory citation was made conditional
- [x] `test_the_recorded_family_maximum_matches_a_live_remeasure` passes byte-exactly
- [x] Whole published quality block green in both languages

**Edge cases:** ✅ new reference off every mandatory path (measured, empty skill list); ✅ `runtime-execution.md` still mandatory for exactly the same five skills, which IMPL-12's pin now enforces; ✅ relocated headings carry their pins.

---

### IMPL-5 — Repair the suites the deletions redden, and hold the coverage floor ✅

**Status:** Every floor passes from one combined dataset with none lowered, and the Node carry-forward retired cleanly.

**DoD checklist:**
- [x] `python3 -m coverage report --include='tools/*' --fail-under=83` exits `0` — measured **89%**
- [x] The other three floors pass: `finding_guard.py` **92%** (91), `scratch_workspace.py` **83%** (83), `review-cycle-phase-contract.py` **86%** (85)
- [x] The report records the coverage differential with per-file deltas for the four surviving tools
- [x] No published floor lowered and no deleted module retained — verified against the gate-block copies, which still read 91/83/83/85
- [x] Whole published quality block green in both languages

**Tests:** Unit ✅ 11 new route-plan tests replacing the coverage the deleted module supplied. Integration ✅ all four floors from the same combined run.

**Notes:** The five `NODE_*` constants and the four Markdown paragraphs they pinned are gone together, so the byte-exact tuple equalities have no orphaned half. The falsifiability sample against this card's new route-plan tests is a **green control** — recorded as `IV-01` below. Per the skill that is a finding about the test, not about this card, whose own DoD is fully met.

---

### IMPL-6 — Resolve git to the real binary at the test entry point ✅

**Status:** The single-`git`-symlink technique is installed at the one true entry point and fails soft in every direction.

**DoD checklist:**
- [x] Inside a test run `shutil.which("git")` resolves to `…/plumbrule-suite-git-*/git`, not `/usr/bin/git`; `xcrun --find git` reports `/Applications/Xcode.app/…/usr/bin/git` on this host
- [x] Fail-soft paths preserved — three separate tests cover absent `xcode-select`, a raising resolver, and an unwritable temporary directory
- [x] `_ROLE_D2_TRUSTED_GIT_EXECUTABLE` unchanged (absolute pin, untouched by `PATH`)
- [x] The git-heavy pair is measurably faster; the report records 57.27 s → 43.95 s (−23.3%) under identical background conditions
- [x] Whole published quality block green in both languages

**Edge cases:** ✅ the prepended directory holds exactly one entry, and `shutil.which("python3")` still resolves to `/usr/local/bin/python3` — the operator's interpreter, not Xcode's, which is the recorded failure this technique exists to avoid.

---

### IMPL-7 — Memoize the Markdown link parse in the goal-loop contract ✅

**Status:** Memoized on the single hashable argument, with the retained value immutable and the call site handing out copies.

**DoD checklist:**
- [x] The named test runs in **15.77 s** real — against the 60 s threshold and both stated baselines (71.38 s recorded, 86.66 s re-measured at guide time). Measured at load average 15.43 → 15.58, i.e. a **contended** machine, which can only have made it slower; the margin is 3.8×.
- [x] `tests.test_goal_loop_contract` passes with the same test count
- [x] Mutating the returned value cannot corrupt a later call — `_parsed_markdown_link_destinations` is `@cache`d and returns a `frozenset`; `_markdown_link_destinations` returns `set(...)` of it
- [x] Whole published quality block green in both languages

**Notes:** The defensive shape is the stronger of the two the card allowed — a `frozenset` in the cache rather than a copy-on-return convention that a future caller could forget.

---

### IMPL-8 — Collapse the context-packet git fan-out ✅

**Status:** Four spawns became one positional `rev-parse`, every refusal string intact, and the process target is met.

**DoD checklist:**
- [x] The counting recipe reports **672** git processes ≤ 1,000 — but only when adapted; see below
- [x] Every refusal message byte-identical, including the HEAD-precondition message
- [x] `references/finding_guard.py` unmodified (confirmed against the diff)
- [x] `python3 -m unittest tests.test_context_packet` passes — `Ran 38 tests`, `OK`
- [x] Whole published quality block green in both languages

**The card's "same test count" reads 56 in the card and 38 on the tree; I attributed the drop rather than accepting it.** Counting `def test` in `tests/test_context_packet.py` at each card commit: 56 at the guide commit `a5ea9db`, 56 through `116e2c8`, **56 → 37 at `43a7331` (IMPL-03)**, then **37 → 38 at `58cf61b` (IMPL-08)**. IMPL-03 deleted the compact-transport arm and its tests — that module is in IMPL-03's declared scope and that deletion is the card's own instruction. IMPL-08 **added** one test and removed none. The criterion is met against the tree IMPL-08 actually changed.

**I re-measured the counting recipe myself, both ways.** As recorded in the source finding — an arbitrary directory holding an executable counting `git`, placed first on `PATH` — it reports **0**. Adapted as the report prescribes — a directory whose basename starts `plumbrule-suite-git-`, holding `git` as an executable **symlink** to a counting wrapper and nothing else, log written outside it — it reports **672**, `Ran 38 tests`, `OK`. Both readings confirm the implementation report's `## Follow-up`.

---

### IMPL-9 — Run the published Python gate concurrently, in all four copies ✅

**Status:** The concurrent runner is the published invocation in all four copies, and all four floors report from one combined dataset.

**DoD checklist:**
- [x] `concurrent_test_run` appears in `CLAUDE.md`, `AGENTS.md`, `README.md` and `.github/workflows/tests.yml`; the three documented fences are byte-identical (sha256 `05750e8bd9f4d84f…` for all three) and each doc still has exactly one `coverage run` bash fence
- [x] All four floors — 91, 83, 83, 85 — reported and passing under the concurrent runner from the combined dataset: 92 / 89 / 83 / 86
- [x] The published gate ran green in **229.6 s** — far under the 1,700 s threshold. Recorded with `uptime`: load average 15.12 before, **81.30** after, so this is a heavily **contended** reading; the threshold is met with a 7× margin regardless.
- [x] `test_every_documented_gate_block_copy_is_identical` and `test_ci_runs_the_coverage_commands_the_docs_publish` both pass — and `FS-IMPL-09` reddens **both** when one floor is changed in one copy, which is the two-sided evidence the card's edge cases ask for

---

### IMPL-10 — Make a terminal BLOCKED reach the operator, in words they can act on ✅

**Status:** The routing repair landed and was paid for in the same file.

**DoD checklist:**
- [x] The `guide-me` keyword command returns **4** (non-zero)
- [x] The post-boundary blocked-ledger rule is stated and pinned; no post-boundary blocked ledger exists yet, so the restriction is vacuously satisfied by derivation rather than by a path list
- [x] `review-cycle/SKILL.md` is **32,886 B** ≤ 33,000 B and `python3 tools/skill_payload_budget.py` exits `0`
- [x] No mandatory-path family ceiling rose — re-derived: every family sits below its ceiling
- [x] Whole published quality block green in both languages

**Notes:** The card's own instruction to label honestly was followed — the report says plainly that a substring count does not prove intelligibility. I agree and record the same limit: what I verified is routing, not comprehensibility.

---

### IMPL-11 — Make a cost receipt state its number ✅

**Status:** The assertion now opens the report corpus rather than four `SKILL.md` templates, and the post-boundary reading is clean.

**DoD checklist:**
- [x] The post-boundary restricted reading reports **0 violators of 1 carrier** (the unrestricted sweep reads 18 of 20, which is the immutable pre-boundary corpus and exactly why the gate is ancestry-derived)
- [x] The assertion opens the report corpus, ancestry-gated at `2e5e687`, with `docs/impl-guides/d2-fixtures/` excluded by an explicitly tested exclusion
- [x] The scope-split sentence exists in `references/runtime-execution.md`
- [x] Mandatory-path delta net-zero or negative for both references
- [x] Whole published quality block green in both languages

**Edge cases:** ✅ floors (233 pre-boundary reports, 16 carriers) are floors and not equalities, with the reason recorded; ✅ the waiver map is empty and `test_the_recorded_exception_still_names_a_live_defect` asserts a **bijection** rather than iterating — the shape that does not pass vacuously on an emptied constant.

---

### IMPL-12 — Pin the reference classification the relocation could otherwise evade ✅

**Status:** Membership-shape pin installed after the relocation, with the subject set derived.

**DoD checklist:**
- [x] Membership assertions exist for `runtime-execution.md` across the five named skills and for `review-lifecycle.md`, and are green
- [x] Making any anchored citation conditional reddens the pin — measured by `FS-IMPL-12`
- [x] No literal skill count appears; `reference_classification_defects` compares each anchor against live `mandatory_references(...)`
- [x] Whole published quality block green in both languages

**Edge cases:** ✅ a sixth mandatory reader does not redden the pin, and there is a named test for it; ✅ moving content out of a file that stays mandatory leaves the pin green, because classification and not size is pinned.

---

## Holistic audit

### Consistency across cards — ⚠️

Eleven cards agree. One inconsistency is real and is the `IMPL-03` gap above: the cutover landed
in code and in a new test (`test_a_retired_grouping_route_key_refuses_before_allocation`) while one
instruction file kept describing the pre-cutover two-arm world. The same class was fixed in
`start-impl/SKILL.md` and missed in `impl-verify/SKILL.md`, so this is an incomplete sweep rather
than a disagreement about intent. Shared code is otherwise consistent: there is one staged plan, one
guard reader, one refusal-reason vocabulary, and no duplicate route selector.

A second cross-card interaction resolved **cleanly** on measurement: `tests/test_context_packet.py`
runs 38 tests where IMPL-08's card names 56. Commit-by-commit counting attributes the whole drop to
IMPL-03's deletion of the compact-transport arm — a file in IMPL-03's declared scope — and shows
IMPL-08 adding one test and deleting none. No card weakened a suite to meet a threshold.

### Regressions — ✅

- Full Python suite: `Ran 1667 tests in 229.6s across 37 modules (0 failed)`, exit 0, zero
  `unittest.loader._FailedTest`. Recorded with `uptime`: load average 15.12 before and 81.30 after,
  so this is a **contended** timing; the pass/fail result is contention-independent.
- Four coverage floors from the one combined dataset: `finding_guard.py` 92% (≥91),
  `tools/*` 89% (≥83), `scratch_workspace.py` 83% (≥83), `review-cycle-phase-contract.py` 86% (≥85).
- `finding_guard.py check --root . --base HEAD` → exit 0, "ok (753 findings, 525 cards, 119 open);
  719 artifacts in scope, 719 Git-visible, 0 changed since the base".
- `skill_payload_budget.py` exit 0; `ruff format --check` exit 0 (163 files); `ruff check` exit 0;
  `mypy` exit 0; `shellcheck --severity=error` over all 8 tracked `*.sh` exit 0.
- Node 22 block, run whole: `npm ci` exit 0 with 0 vulnerabilities; `npm audit` policy accepted 0
  advisory paths with 0 approved exceptions, checker exit 0; `npm run test` exit 0 (358 tests, 354
  pass, 4 skipped, **0 fail**); `npm run test:coverage` exit 0 with a `passed` receipt;
  `npm run format:check` exit 0; `npm run lint` exit 0. Node was pinned to v22.22.3 for every run.
- Both languages were run whole and serially on this one checkout, with no global gate overlapping
  another and none overlapping a writer.
- Final post-join global audit: exit 0 with `managed_path_count` 0, `managed_registered_count` 0,
  `allocated_bytes` 0, `logical_bytes` 0 and empty `violations`, `registry_path_divergence`,
  `duplicate_owners` and `private_object_stores`.
- No card that an earlier committed verification marked `verified` was downgraded — there is no
  earlier verification report for this guide, so no `IV-nn` is owed under the downgrade rule.

### Missed aspects — ⚠️

The round deleted three tools, retired seven route literals and **changed the published quality-gate
invocation** — all breaking under this project's stated semver adherence — while `version.txt` stays
`10.0.0` and `CHANGELOG.md`'s newest entry is `[10.0.0] - 2026-08-20`. This is **not** recorded as a
defect of the round: no card owns versioning, this repository's own history puts the bump in a
separate commit after implementation (`chore: bump version to 10.0.0 [post-impl]`), and
`tests.test_version_consistency` — the guard the project actually uses — is green because every copy
still agrees. Flagged so the release step is not forgotten, not to open work.

Everything else the source reports asked for at or above the `medium` floor became a card; nothing
below the floor was silently dropped into this round.

### Implementation cleanliness — ✅

No `TODO`, `FIXME`, `XXX` or `HACK` was added to any `.py` in the whole `a5ea9db..HEAD` range; no
`breakpoint()`, `pdb` import or debug print; zero commented-out code lines added. Documentation moved
with the code in all four gate-block copies. The only untracked paths in the tree were the two probe
specs this verification authored, and they are not committed.

### Quality metrics — ✅

Measured on the delivered tree from one combined dataset, not inherited from the report:
`tools/*` **89%** against an 83% floor — the forecast shortfall did not materialise and the figure is
**above** the 88% the implementation report recorded; `finding_guard.py` **92%** (91);
`scratch_workspace.py` **83%** (83); `review-cycle-phase-contract.py` **86%** (85). No floor was
lowered — the gate-block copies still publish 91/83/83/85. Mutation score is not a configured scalar
here; per-card falsifiability probes stand in its place and are recorded above.

### Security & performance of new code — ⚠️

One finding, `IV-01`, and it is an assertion gap rather than a live escape: `tools/review_route_plan.py`'s
containment branch is present and working, but nothing would notice its removal. Deleting it leaves
all 34 tests in `tests/test_review_route_plan.py` green, because those tests assert *that* a plan is
refused and never *why* — so a traversal or `.git` path falls through to a downstream **availability**
check, which I confirmed by driving the mutated planner directly and reading back
`source '../src/safe.py' is unavailable` rather than a containment refusal.

Otherwise the new code is sound: the `tests/__init__.py` `PATH` prepend adds exactly one entry, is
bounded, fails soft on four separate host conditions and provably does not shadow `python3`; the
single `rev-parse` preserves every refusal string byte-identically and still exits non-zero on a bad
commit; the concurrent runner errors rather than reporting a green run on an empty test directory.

**Both claims the implementation report flagged for checking were verified, and both hold.** The
recorded git-fan-out counting recipe returns **0** on the delivered tree — a non-measurement, exactly
as reported — while the adapted recipe returns **672**. And the `## Probe results` table carries
exactly fourteen rows whose `payload_old` I decoded from the canonical payloads and located at this
commit: **14 of 14 replay, each occurring exactly once**.

---

## Findings (sorted by severity)

| ID | Type | Severity | Source | Location | Problem | Recommendation |
|----|------|----------|--------|----------|---------|----------------|
| IV-01 | Missing test | ⚠️ med. | IMPL-5 | `tests/test_review_route_plan.py` | The route planner's containment assertions check only that a plan is refused, never the reason, so deleting `_safe_path`'s `.git`/`..`/`.` branch leaves the whole module green (measured: empty reddened set, 34 tests `OK`). The card installed these tests specifically to pin that boundary after `tests/test_optimization_shadow.py` was deleted; without a reason assertion the boundary is held only by a downstream availability check, which would not refuse a traversal path that happens to exist. | Pass `reason_fragment="safe repository-relative path"` to `assert_refused` for the `../`, `src/../` and `.git/` cases in `test_an_unsafe_or_non_canonical_expected_path_is_refused` and `test_an_unsafe_or_empty_expected_inventory_is_non_actionable`, so the containment refusal is discriminated from an availability refusal. |

## Expected effects

| Finding | Observable | Read how | Value at emission |
|---|---|---|---|
| `docs/impl-guides/operator-findings-20260825-0016-cutover-and-speed-impl-guide-20260825-0026-verify-report-20260825-0916.md#IV-01` | whether `tests.test_review_route_plan` reddens when `_safe_path`'s containment branch is deleted | Named manual observation — independent verifier mutation probe. In `tools/review_route_plan.py`'s `_safe_path`, delete the two-line branch beginning `if any(part in {"", ".", ".."} for part in path.parts) or path.parts[0] == ".git":` together with the `raise RoutePlanRefused(f"{label} is not a safe repository-relative path")` line directly beneath it. Run `python3 -m unittest tests.test_review_route_plan` and record the exact set of failing test ids. Then restore with `git checkout -- tools/review_route_plan.py` and re-run to confirm the module is green again. Report the recorded failing set. | empty set — the module stays green (`Ran 34 tests`, `OK`) with the branch deleted |

## Recommendation

⚠️ **Selective repair required** — exact repair set `IMPL-03` remains on `docs/impl-guides/operator-findings-20260825-0016-cutover-and-speed-impl-guide-20260825-0026.md`.
Run `/start-impl docs/impl-guides/operator-findings-20260825-0016-cutover-and-speed-impl-guide-20260825-0026.md IMPL-03 docs/impl-guides/operator-findings-20260825-0016-cutover-and-speed-impl-guide-20260825-0026-verify-report-20260825-0916.md`.

`IV-01` is separate new target lineage and does **not** travel with that repair. Plan it in-package
with `/impl-guide docs/impl-guides/operator-findings-20260825-0016-cutover-and-speed-impl-guide-20260825-0026-verify-report-20260825-0916.md medium`.

Eleven of twelve cards are cumulatively verified, every global check is green in both languages, and
no card carries a regression.

## Suggested CLAUDE.md Updates

### Known Issues Updates

- **RESOLVED — the context-cost gate could not redden on growth.** `IMPL-01` deleted the
  self-derivation; a ceiling may now be lowered and one at or below its measured maximum still fails.
- **RESOLVED — the candidate/control third state.** The `candidate-*` census in `references/*.py` +
  `tools/*.py` reads `0`.
- **ADD — a documented invocation can outlive the code that accepted it.** `impl-verify/SKILL.md`
  still instructs a spec key (`grouping_route`) that `tools/probe_runner.py` refuses by name. The
  cutover added the refusal *and its test* and updated `start-impl/SKILL.md`, but missed this file.
  When a card deletes a route, sweep every `SKILL.md` and reference for the invocation, not only the
  files in its declared scope — the code guard passing is not evidence the documentation followed.

### Pattern Clarifications

- **A managed probe mutates the worktree; a report-corpus guard reads the stage-0 blob.** Measured
  here: mutating a committed report's `Cost vector` inside the probe worktree reddened **nothing**,
  because `tracked_report_corpus` states in its own docstring that "each subject's regular stage-0
  blob is content authority" and that "worktree copies … cannot hide its bytes". That empty result is
  a **non-measurement**, not a green control, and the two are indistinguishable in the runner's
  output. Falsifiability evidence for a guard of that class must be produced with the mutation
  **staged** (`git add`), which is the same reason `start-impl` and `impl-verify` already require the
  round's own report to be staged before content-level gates run.

### New Patterns to Document

- **Attribute a changed test count to a commit before calling it a shortfall.** IMPL-08's card named
  56 tests and the module runs 38; counting `def test` at each card commit put the whole drop on
  IMPL-03, inside its declared scope, and showed IMPL-08 net **+1**. A card's recorded baseline ages
  the moment an earlier card in the same package touches its file.

## Handoff
- Source: `docs/impl-guides/operator-findings-20260825-0016-cutover-and-speed-impl-guide-20260825-0026.md`, `docs/impl-guides/operator-findings-20260825-0016-cutover-and-speed-impl-guide-20260825-0026-impl-report-20260825-0835.md`, `none`
- Scope: `docs/impl-guides/operator-findings-20260825-0016-cutover-and-speed-impl-guide-20260825-0026.md#IMPL-01`, `docs/impl-guides/operator-findings-20260825-0016-cutover-and-speed-impl-guide-20260825-0026.md#IMPL-02`, `docs/impl-guides/operator-findings-20260825-0016-cutover-and-speed-impl-guide-20260825-0026.md#IMPL-03`, `docs/impl-guides/operator-findings-20260825-0016-cutover-and-speed-impl-guide-20260825-0026.md#IMPL-04`, `docs/impl-guides/operator-findings-20260825-0016-cutover-and-speed-impl-guide-20260825-0026.md#IMPL-05`, `docs/impl-guides/operator-findings-20260825-0016-cutover-and-speed-impl-guide-20260825-0026.md#IMPL-06`, `docs/impl-guides/operator-findings-20260825-0016-cutover-and-speed-impl-guide-20260825-0026.md#IMPL-07`, `docs/impl-guides/operator-findings-20260825-0016-cutover-and-speed-impl-guide-20260825-0026.md#IMPL-08`, `docs/impl-guides/operator-findings-20260825-0016-cutover-and-speed-impl-guide-20260825-0026.md#IMPL-09`, `docs/impl-guides/operator-findings-20260825-0016-cutover-and-speed-impl-guide-20260825-0026.md#IMPL-10`, `docs/impl-guides/operator-findings-20260825-0016-cutover-and-speed-impl-guide-20260825-0026.md#IMPL-11`, `docs/impl-guides/operator-findings-20260825-0016-cutover-and-speed-impl-guide-20260825-0026.md#IMPL-12`, IV-01
- State: `partial`
- Evidence: `6dbcae2ef4ce0ee279f75c409f6333faaae16cec`; `python3 tools/concurrent_test_run.py` → `Ran 1667 tests in 229.6s across 37 modules (0 failed)`, exit 0, with floors 92/89/83/86 from the one combined dataset and the Node 22 block green (358 tests, 354 pass, 0 fail)
- Next: `/start-impl docs/impl-guides/operator-findings-20260825-0016-cutover-and-speed-impl-guide-20260825-0026.md IMPL-03 docs/impl-guides/operator-findings-20260825-0016-cutover-and-speed-impl-guide-20260825-0026-verify-report-20260825-0916.md`
