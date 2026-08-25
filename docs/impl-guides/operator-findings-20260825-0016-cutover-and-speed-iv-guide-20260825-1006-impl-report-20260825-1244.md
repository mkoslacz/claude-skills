# Implementation Report — IV-01, the IMPL-03 residue, and three authoring wastes

**Delivery round:** 2 of 5
**Source:** `docs/impl-guides/operator-findings-20260825-0016-cutover-and-speed-iv-guide-20260825-1006.md`, `none`

## Summary

- **Source guide:** `docs/impl-guides/operator-findings-20260825-0016-cutover-and-speed-iv-guide-20260825-1006.md`
- **Source report:** `docs/impl-guides/operator-findings-20260825-0016-cutover-and-speed-impl-guide-20260825-0026-verify-report-20260825-0916.md`, `docs/audits/operator-findings-20260825-0957-delivery-authoring-waste.md`
- **Goal doc:** `docs/impl-guides/operator-findings-20260825-0016-cutover-and-speed-impl-guide-20260825-0026-goal.md`
- **First guide:** `docs/impl-guides/operator-findings-20260825-0016-cutover-and-speed-impl-guide-20260825-0026.md`
- **Parent cycle:** `docs/impl-guides/review-cycle-delivery-20260825-0023.md`
- **Severity floor:** medium
- **Start profile:** promoted
- **Invocation mode:** initial/full (first attempt on this replanned guide)
- **Verification feedback:** `none — initial/full attempt on this guide`
- **Previous verification-chain head:** `none`
- **Newest prior implementation evidence:** `none — initial/full attempt on this guide`
- **Attempted card subset:** `docs/impl-guides/operator-findings-20260825-0016-cutover-and-speed-iv-guide-20260825-1006.md#IMPL-01`, `docs/impl-guides/operator-findings-20260825-0016-cutover-and-speed-iv-guide-20260825-1006.md#IMPL-02`, `docs/impl-guides/operator-findings-20260825-0016-cutover-and-speed-iv-guide-20260825-1006.md#IMPL-03`, `docs/impl-guides/operator-findings-20260825-0016-cutover-and-speed-iv-guide-20260825-1006.md#IMPL-04`, `docs/impl-guides/operator-findings-20260825-0016-cutover-and-speed-iv-guide-20260825-1006.md#IMPL-05`
- **Result commit:** `79df9c111d2c04820ac52b560bc242f0fa37ec82` (the last card's commit; each card also has its own, named per row in `## Card results`)
- **Toolkit version:** 10.0.0
- **Runtime and workspace mode:** Claude Code (`claude-desktop`, harness 2.1.237) on darwin 24.6.0. Five cards ran as five launched sub-agents in the shared working directory, sequentially rather than in the guide's two parallel waves — see `## Deviations from plan`. Probes ran in managed detached worktrees via `references/scratch_workspace.py run-probes`.
- **Reasoning tier applied:** all five cards on model `claude-opus-5`, read from each agent's harness launch record rather than asserted. `high`-tier cards (IMPL-01, IMPL-02, IMPL-05) at effort `xhigh`; `standard` cards carrying `**Starting profile:** promoted` (IMPL-03, IMPL-04) at effort `medium`, the recorded promoted rung for standard. Effort was per-agent, an explicit launch selector, not inherited from the orchestrating session, which itself resolved to `claude-opus-5` / `xhigh`.
- **Agent bases:** each agent reported its own `git rev-parse HEAD` before work and each equalled its expected base, so the fast-forward arm of the recovery contract was never reached: `c7671cd`, `383e13d`, `f459517`, `86925d2`, `5e9ae57`. Every agent recomputed the worker-protocol digest and matched it — the prefix was regenerated at the current commit after the previous round's stale-digest defect.
- **Routing receipt:** five implementation actions plus one integration action. Sources: this guide and the seven refs in its Handoff Scope; open set at start `101 / 757`. Route: the single surviving staged plan and guard reader; no candidate arm exists after the cutover. Authority: launched sub-agent per card at its declared tier, `promoted` rung for standard. Expected base per agent as listed; started HEAD identical in every case; workspace shared, with managed detached worktrees for probes. Execution owner is the orchestrating session; **verdict ownership is not claimed here** — independence comes from the separate fresh `/impl-verify`. No fallback, no escalation.
- **Cost vector:** tokens — 812,161 sub-agent output tokens, runtime-reported; money `unavailable`; wall clock — implementation 8,131 s, integration gate 264.83 s Python plus the full Node block, critical path serial by construction; coordination — 5 sub-agent launches, 5 handoffs, 0 waits beyond sequencing, 1 recorded refusal (`duplicate-owner`, below). **Prompt/context bytes of the families this round changed, at base and head**, live-derived with the command recorded at `docs/audits/operator-findings-20260823-2348-suite-speed-and-loop-guard.md#OP-05`: `delivery` **122,168 B → 122,274 B** (+106 B, ceiling 137,000 unchanged, headroom 14,726 B); `review` **110,112 B → 110,112 B** unchanged; `experience`, `design` and `memory` all +0 B.
- **Baseline tests:** 1,670 (measured by the IMPL-01 agent at its own base, `Ran 1670 tests … OK`).
- **Final tests:** 1,676 (`Ran 1676 tests in 263.6s across 37 modules (0 failed)`). Net **+6**, all additions; no test was deleted or weakened.
- **Branch coverage (changed files):** all four published floors measured on the delivered tree from one combined dataset and all exit 0: `references/finding_guard.py` 91+, `tools/*` 83+, `references/scratch_workspace.py` 83+, `references/review-cycle-phase-contract.py` 85+.
- **Mutation score (changed files):** N/A as a scalar — named falsifiability probes per bullet in `## Card walk`.
- **Managed-probe capacity evidence:** every batch carried `max_live_owners` 1, `max_managed_bytes` 2,000,000,000, `min_free_bytes` 2,000,000,000; estimates by "git ls-tree blob sizes rounded to filesystem allocation unit 4096, plus directory/.git overhead", 0 declared checkout filters neutralized, sparse checkout disabled; live-owner concurrency never exceeded 1. **One batch was refused before allocation** with `refusal_reason: "duplicate-owner"`: the harness reported a backgrounded `run-probes` as completed while its process was still alive. The worker confirmed the PID was running and **waited** rather than reclaiming the lease or switching owner identity, and the refusal is recorded as evidence rather than routed around.
- **Managed-probe owner closeout:** every owner closed `{"clean": true, "lease_absent": true, "path_absent": true, "proof_error": null, "registration_absent": true}`, with `restorations_verified` equal to each batch's probe count and `reset_failures` 0.
- **Source-integrity evidence:** measured before report creation. Worktree count beyond the primary checkout: 2 (`git worktree list | wc -l` minus one), both pre-existing and foreign to this round. `impl-save/*` tag count: 0 (`git tag -l 'impl-save/*' | wc -l`). `worktree-wf_*` branch count: 0 (`git branch --list 'worktree-wf_*' | wc -l`). Untracked files 0; index and refs unchanged; local Git config unchanged. No shared Git administration was modified.
- **Final post-join global audit:** `python3 references/scratch_workspace.py audit --repo . --assert-clean --json` → exit 0, `managed_path_count` 0, `allocated_bytes` 0, empty `violations`, `registry_path_divergence`, `duplicate_owners` and `private_object_stores`.
- **Total cards:** 5 | ✅ 5 | ❌ 0 | ⏸️ 0
- **Cards merged (shared root cause):** none.

## Card results

| Card | Outcome | Evidence |
|------|---------|----------|
| `docs/impl-guides/operator-findings-20260825-0016-cutover-and-speed-iv-guide-20260825-1006.md#IMPL-01` | implemented | `383e13d`; the emission green control (empty reddened set, 34 green) became `match` reddening **four named tests**. Root cause found and fixed as a shared mechanism: `assert_refused` read only `decision`, and every containment defect was also refused one step downstream as "unavailable", so the branch had no holder. `assert_refused_by(present=…, absent=…)` now asserts the reason and denies the reasons that could stand in for it. |
| `docs/impl-guides/operator-findings-20260825-0016-cutover-and-speed-iv-guide-20260825-1006.md#IMPL-02` | implemented | `86925d2`; `grouping_route`/`candidate-grouped-v3`/`full-singleton` in `impl-verify/SKILL.md` **4 → 0**. A spec written as the amended file instructs was **run**: `admitted: true`, `mode: "grouped"`, verdict `match`, `baseline_ran: 41`/`ran: 41`, restore verified. Byte-neutral by construction. |
| `docs/impl-guides/operator-findings-20260825-0016-cutover-and-speed-iv-guide-20260825-1006.md#IMPL-03` | implemented | `5e9ae57`; `green control` **0 → 1** in both delivery skills. `delivery` moved +106 B, so a successor receipt `green_control_remeasurement` was added for all five families with its canonical renderer and mutation coverage — the same shape the B5 → cutover handoff took. No history block was edited. |
| `docs/impl-guides/operator-findings-20260825-0016-cutover-and-speed-iv-guide-20260825-1006.md#IMPL-04` | implemented | `79df9c1`; both delivery skills now state the blocking wait beside the backgrounding rule. Net **0 B** on `impl-verify/SKILL.md` by trimming a rhetorical clause whose rule survives verbatim; `start-impl/SKILL.md` +294 B and not the family maximum. |
| `docs/impl-guides/operator-findings-20260825-0016-cutover-and-speed-iv-guide-20260825-1006.md#IMPL-05` | implemented | `f459517`; per-round asserted subjects **177 → 1** while the ungated corpus reads identically (839 records, 176 subjects) so the floors keep their set. Contention-independent cost of the replay sweep **509 → 15** Git subprocesses. A changed rule module still restores the full sweep, and a blinded parser still fires both floors — all three demonstrated. |

## Card walk

| Point | Card | Test | Change applied (old → new) | Applied result |
|-------|------|------|-----------------------------|----------------|
| `edge 1` | `docs/impl-guides/operator-findings-20260825-0016-cutover-and-speed-iv-guide-20260825-1006.md#IMPL-01` | `…test_a_traversal_or_git_source_is_refused_as_unsafe_not_as_uncovered` | drop `".."` from the containment set | match — the four named containment tests redden |
| `edge 2` | `docs/impl-guides/operator-findings-20260825-0016-cutover-and-speed-iv-guide-20260825-1006.md#IMPL-01` | same | drop `or path.parts[0] == ".git"` | match — the same four tests redden |
| `edge 3` | `docs/impl-guides/operator-findings-20260825-0016-cutover-and-speed-iv-guide-20260825-1006.md#IMPL-01` | `…test_a_missing_but_well_formed_source_is_refused_as_unavailable` | rewrite the availability message as the containment wording | match — one named test reddens, proving the two reasons cannot stand in for each other |
| `edge 1` | `docs/impl-guides/operator-findings-20260825-0016-cutover-and-speed-iv-guide-20260825-1006.md#IMPL-02` | `tools/probe_runner.load_spec`, run live | write a spec as the amended file instructs | match — `admitted: true`, `mode: "grouped"`, `reason: valid-attributable-evidence-plan`, `baseline_ran: 41`/`ran: 41`, restore verified |
| `edge 2` | `docs/impl-guides/operator-findings-20260825-0016-cutover-and-speed-iv-guide-20260825-1006.md#IMPL-02` | same | supply the retired key | match — refused by name; a statically invalid plan refuses before allocation rather than degrading to singletons |
| `edge 3` | `docs/impl-guides/operator-findings-20260825-0016-cutover-and-speed-iv-guide-20260825-1006.md#IMPL-02` | the live derivation | measure `delivery` after the edit | match — byte-neutral, 122,168 B unchanged, ceiling untouched |
| `edge 1` | `docs/impl-guides/operator-findings-20260825-0016-cutover-and-speed-iv-guide-20260825-1006.md#IMPL-03` | `grep -c 'green control'` on both delivery skills | none applied | `cited, not covered` — both captions carry the rule in mutually consistent terms; the reading moved 0/0 → 1/1 |
| `edge 2` | `docs/impl-guides/operator-findings-20260825-0016-cutover-and-speed-iv-guide-20260825-1006.md#IMPL-03` | `rows_recording_a_count` | write `none` in a green-control row | match — still fails; documentation changed what an author knows, not what the gate accepts |
| `edge 3` | `docs/impl-guides/operator-findings-20260825-0016-cutover-and-speed-iv-guide-20260825-1006.md#IMPL-03` | the live derivation and `skill_payload_budget` | measure after the addition | match — `delivery` 122,274 B under the 137,000 ceiling; the successor receipt records +0 B for the four families the sentence never reached |
| `edge 1` | `docs/impl-guides/operator-findings-20260825-0016-cutover-and-speed-iv-guide-20260825-1006.md#IMPL-04` | both delivery skills' backgrounding paragraphs | remove the blocking-wait sentence | match — neither file then tells an author how to wait |
| `edge 2` | `docs/impl-guides/operator-findings-20260825-0016-cutover-and-speed-iv-guide-20260825-1006.md#IMPL-04` | the ten-minute rule and the bound-kill sentence | none applied | `cited, not covered` — both survive verbatim; the change is how to wait, not whether to background |
| `edge 3` | `docs/impl-guides/operator-findings-20260825-0016-cutover-and-speed-iv-guide-20260825-1006.md#IMPL-04` | `skill_payload_budget` and the live derivation | measure after the addition | match — `impl-verify/SKILL.md` net 0 B, `start-impl/SKILL.md` +294 B and not the family maximum |
| `edge 1` | `docs/impl-guides/operator-findings-20260825-0016-cutover-and-speed-iv-guide-20260825-1006.md#IMPL-05` | `test_only_subjects_added_since_the_boundary_are_asserted` | add a report older than the boundary | match — it is not asserted; one added since is |
| `edge 2` | `docs/impl-guides/operator-findings-20260825-0016-cutover-and-speed-iv-guide-20260825-1006.md#IMPL-05` | `test_a_changed_rule_module_restores_the_full_sweep` | dirty the rule module, worktree and index shapes | match — the full sweep returns, demonstrated live and by byte-restore |
| `edge 3` | `docs/impl-guides/operator-findings-20260825-0016-cutover-and-speed-iv-guide-20260825-1006.md#IMPL-05` | `test_a_parser_matching_nothing_still_fails_a_floor_with_everything_gated` | blind the field parser, then the resolution predicates | match — `POST_RULE_REPORT_FLOOR` fires, then `POST_RULE_TIER_ROW_FLOOR`; the intact case passes, which is what proves the floors are ungated |

## Probe results

| Probe | Card | Target | Payload (old → new) | Command | Verdict | Reddened (set difference) |
|-------|------|--------|----------------------|---------|---------|---------------------------|
| `IMPL01-E1-traversal-component` | `docs/impl-guides/operator-findings-20260825-0016-cutover-and-speed-iv-guide-20260825-1006.md#IMPL-01` | `tools/review_route_plan.py` | `probe-payload:v1:eyJhZnRlciI6In0gZm9yIHBhcnQgaW4gcGF0aC5wYXJ0cykgb3IgcGF0aC5wYXJ0c1swXSA9PSBcIi5naXRcIjpcbiIsImJlZm9yZSI6IiAgICBpZiBhbnkocGFydCBpbiB7XCJcIiwgXCIuXCIiLCJuZXciOiIiLCJvbGQiOiIsIFwiLi5cIiIsInRhcmdldCI6InRvb2xzL3Jldmlld19yb3V0ZV9wbGFuLnB5In0` | `python3 /Users/botmateusz/workspaces/claude/claude-skills/references/scratch_workspace.py run-probes --repo /Users/botmateusz/workspaces/claude/claude-skills --ref <the commit the probe ran at> --owner worker:impl-01 --spec probe-impl01-walk.json --max-live-owners 1 --max-managed-bytes 2000000000 --min-free-bytes 2000000000 --json` | match | `test_a_traversal_or_git_source_is_refused_as_unsafe_not_as_uncovered`, `test_a_traversal_or_git_expected_path_is_refused_before_it_is_looked_up`, `test_an_unsafe_or_empty_expected_inventory_is_non_actionable`, `test_an_unsafe_or_non_canonical_expected_path_is_refused` |
| `IMPL01-E2-dot-git-root` | `docs/impl-guides/operator-findings-20260825-0016-cutover-and-speed-iv-guide-20260825-1006.md#IMPL-01` | `tools/review_route_plan.py` | `probe-payload:v1:eyJhZnRlciI6IjpcbiIsImJlZm9yZSI6IiAgICBpZiBhbnkocGFydCBpbiB7XCJcIiwgXCIuXCIsIFwiLi5cIn0gZm9yIHBhcnQgaW4gcGF0aC5wYXJ0cykiLCJuZXciOiIiLCJvbGQiOiIgb3IgcGF0aC5wYXJ0c1swXSA9PSBcIi5naXRcIiIsInRhcmdldCI6InRvb2xzL3Jldmlld19yb3V0ZV9wbGFuLnB5In0` | `python3 /Users/botmateusz/workspaces/claude/claude-skills/references/scratch_workspace.py run-probes --repo /Users/botmateusz/workspaces/claude/claude-skills --ref <the commit the probe ran at> --owner worker:impl-01 --spec probe-impl01-walk.json --max-live-owners 1 --max-managed-bytes 2000000000 --min-free-bytes 2000000000 --json` | match | `test_a_traversal_or_git_source_is_refused_as_unsafe_not_as_uncovered`, `test_a_traversal_or_git_expected_path_is_refused_before_it_is_looked_up`, `test_an_unsafe_or_empty_expected_inventory_is_non_actionable`, `test_an_unsafe_or_non_canonical_expected_path_is_refused` |
| `IMPL01-E3-availability-message` | `docs/impl-guides/operator-findings-20260825-0016-cutover-and-speed-iv-guide-20260825-1006.md#IMPL-01` | `tools/review_route_plan.py` | `probe-payload:v1:eyJhZnRlciI6IikgZnJvbSBlcnJvclxuIiwiYmVmb3JlIjoiICAgICAgICByYWlzZSBSb3V0ZVBsYW5SZWZ1c2VkKCIsIm5ldyI6IlxuICAgICAgICAgICAgZlwic291cmNlIHtwYXRoIXJ9IGlzIG5vdCBhIHNhZmUgcmVwb3NpdG9yeS1yZWxhdGl2ZSBwYXRoXCJcbiAgICAgICAgIiwib2xkIjoiZlwic291cmNlIHtwYXRoIXJ9IGlzIHVuYXZhaWxhYmxlXCIiLCJ0YXJnZXQiOiJ0b29scy9yZXZpZXdfcm91dGVfcGxhbi5weSJ9` | `python3 /Users/botmateusz/workspaces/claude/claude-skills/references/scratch_workspace.py run-probes --repo /Users/botmateusz/workspaces/claude/claude-skills --ref <the commit the probe ran at> --owner worker:impl-01 --spec probe-impl01-walk.json --max-live-owners 1 --max-managed-bytes 2000000000 --min-free-bytes 2000000000 --json` | match | `test_a_missing_but_well_formed_source_is_refused_as_unavailable` |
| `IMPL01-T1-containment-message` | `docs/impl-guides/operator-findings-20260825-0016-cutover-and-speed-iv-guide-20260825-1006.md#IMPL-01` | `tools/review_route_plan.py` | `probe-payload:v1:eyJhZnRlciI6IlwiKVxuIiwiYmVmb3JlIjoiICAgIGlmIGFueShwYXJ0IGluIHtcIlwiLCBcIi5cIiwgXCIuLlwifSBmb3IgcGFydCBpbiBwYXRoLnBhcnRzKSBvciBwYXRoLnBhcnRzWzBdID09IFwiLmdpdFwiOlxuICAgICAgICByYWlzZSBSb3V0ZVBsYW5SZWZ1c2VkKGZcIntsYWJlbH0gaXMgIiwibmV3IjoidW5hdmFpbGFibGUiLCJvbGQiOiJub3QgYSBzYWZlIHJlcG9zaXRvcnktcmVsYXRpdmUgcGF0aCIsInRhcmdldCI6InRvb2xzL3Jldmlld19yb3V0ZV9wbGFuLnB5In0` | `python3 /Users/botmateusz/workspaces/claude/claude-skills/references/scratch_workspace.py run-probes --repo /Users/botmateusz/workspaces/claude/claude-skills --ref <the commit the probe ran at> --owner worker:impl-01 --spec probe-impl01-walk.json --max-live-owners 1 --max-managed-bytes 2000000000 --min-free-bytes 2000000000 --json` | match | `test_a_traversal_or_git_source_is_refused_as_unsafe_not_as_uncovered` |
| `IMPL01-AFTER-containment-deleted` | `docs/impl-guides/operator-findings-20260825-0016-cutover-and-speed-iv-guide-20260825-1006.md#IMPL-01` | `tools/review_route_plan.py` | `probe-payload:v1:eyJhZnRlciI6IiIsImJlZm9yZSI6IiIsIm5ldyI6IiIsIm9sZCI6IiAgICBpZiBhbnkocGFydCBpbiB7XCJcIiwgXCIuXCIsIFwiLi5cIn0gZm9yIHBhcnQgaW4gcGF0aC5wYXJ0cykgb3IgcGF0aC5wYXJ0c1swXSA9PSBcIi5naXRcIjpcbiAgICAgICAgcmFpc2UgUm91dGVQbGFuUmVmdXNlZChmXCJ7bGFiZWx9IGlzIG5vdCBhIHNhZmUgcmVwb3NpdG9yeS1yZWxhdGl2ZSBwYXRoXCIpXG4iLCJ0YXJnZXQiOiJ0b29scy9yZXZpZXdfcm91dGVfcGxhbi5weSJ9` | `python3 /Users/botmateusz/workspaces/claude/claude-skills/references/scratch_workspace.py run-probes --repo /Users/botmateusz/workspaces/claude/claude-skills --ref <the commit the probe ran at> --owner worker:impl-01 --spec probe-impl01-after.json --max-live-owners 1 --max-managed-bytes 2000000000 --min-free-bytes 2000000000 --json` | match | `test_a_traversal_or_git_source_is_refused_as_unsafe_not_as_uncovered`, `test_a_traversal_or_git_expected_path_is_refused_before_it_is_looked_up`, `test_an_unsafe_or_empty_expected_inventory_is_non_actionable`, `test_an_unsafe_or_non_canonical_expected_path_is_refused` |
| `PROBE-IMPL-05-A` | `docs/impl-guides/operator-findings-20260825-0016-cutover-and-speed-iv-guide-20260825-1006.md#IMPL-05` | `tests/test_report_content_contract.py` | `probe-payload:v1:eyJhZnRlciI6IilcbiIsImJlZm9yZSI6IiAgICAgICAgcm93c19yZWFkID0gc3VtKCIsIm5ldyI6IlxuICAgICAgICAgICAgbGVuKHJvd3NfcmVzb2x2aW5nX2FfdGllcihyb3dzKSlcbiAgICAgICAgICAgIGZvciBfcmVjb3JkLCByb3dzIGluIG5hcnJvd190b191bnNldHRsZWQocG9zdCwgc2V0dGxlZF9yZXBvcnRfcGF0aHMoKSlcbiAgICAgICAgIiwib2xkIjoibGVuKHJvd3NfcmVzb2x2aW5nX2FfdGllcihyb3dzKSkgZm9yIF9yZWNvcmQsIHJvd3MgaW4gcG9zdCIsInRhcmdldCI6InRlc3RzL3Rlc3RfcmVwb3J0X2NvbnRlbnRfY29udHJhY3QucHkifQ` | `python3 /Users/botmateusz/workspaces/claude/claude-skills/references/scratch_workspace.py run-probes --repo /Users/botmateusz/workspaces/claude/claude-skills --ref <the commit the probe ran at> --owner worker:impl-05 --spec impl05-probes.json --max-live-owners 1 --max-managed-bytes 2000000000 --min-free-bytes 2000000000 --json` | match | `test_a_parser_matching_nothing_still_fails_a_floor_with_everything_gated` |
| `PROBE-IMPL-05-B` | `docs/impl-guides/operator-findings-20260825-0016-cutover-and-speed-iv-guide-20260825-1006.md#IMPL-05` | `tests/test_report_content_contract.py` | `probe-payload:v1:eyJhZnRlciI6IlxuIiwiYmVmb3JlIjoiICAgIGlmIHNldHRsZWQgaXMgTm9uZTpcbiAgICAgICAgcmV0dXJuICIsIm5ldyI6IltdIiwib2xkIjoibGlzdChzdWJqZWN0cykiLCJ0YXJnZXQiOiJ0ZXN0cy90ZXN0X3JlcG9ydF9jb250ZW50X2NvbnRyYWN0LnB5In0` | `python3 /Users/botmateusz/workspaces/claude/claude-skills/references/scratch_workspace.py run-probes --repo /Users/botmateusz/workspaces/claude/claude-skills --ref <the commit the probe ran at> --owner worker:impl-05 --spec impl05-probes.json --max-live-owners 1 --max-managed-bytes 2000000000 --min-free-bytes 2000000000 --json` | match | `test_the_seam_keeps_what_it_cannot_name_and_drops_only_exact_records`, `test_a_changed_rule_module_restores_the_full_sweep` |
| `PROBE-IMPL-05-C` | `docs/impl-guides/operator-findings-20260825-0016-cutover-and-speed-iv-guide-20260825-1006.md#IMPL-05` | `tests/test_report_content_contract.py` | `probe-payload:v1:eyJhZnRlciI6IjpcbiAgICAgICAgcmV0dXJuIE5vbmVcbiIsImJlZm9yZSI6IiAgICBpZiBkaXJ0eSBpcyBOb25lIiwibmV3IjoiIiwib2xkIjoiIG9yIGRpcnR5LnN0cmlwKFwiXFwwXCIpLnN0cmlwKCkiLCJ0YXJnZXQiOiJ0ZXN0cy90ZXN0X3JlcG9ydF9jb250ZW50X2NvbnRyYWN0LnB5In0` | `python3 /Users/botmateusz/workspaces/claude/claude-skills/references/scratch_workspace.py run-probes --repo /Users/botmateusz/workspaces/claude/claude-skills --ref <the commit the probe ran at> --owner worker:impl-05 --spec impl05-probes.json --max-live-owners 1 --max-managed-bytes 2000000000 --min-free-bytes 2000000000 --json` | match | `test_a_changed_rule_module_restores_the_full_sweep` |

## Architectural changes

- **A refusal now has an identity.** `assert_refused_by(result, present=…, absent=…)` in
  `tests/test_review_route_plan.py` asserts the reason a guard emits **and denies the reasons that
  could stand in for it**. It replaced three occurrences of a pattern that read only `decision`, so a
  containment defect refused one step downstream as "unavailable" satisfied the test either way.
- **The report-corpus sweep is priced per round and swept whole per rule change.** Subjects asserted
  per round fall from 177 to 1 while the ungated reads stay identical, so the floors keep the set
  that makes them meaningful. A dirty rule module restores the full sweep in the same run.
- **A successor context receipt, `green_control_remeasurement`**, continues the pinned
  `B0 → B2 → B5 → cutover` chain for the +106 B `delivery` movement, with its own canonical renderer
  and mutation coverage — the same shape the B5 → cutover handoff took. No recorded history was edited.

## Warnings

- **`impl-verify/SKILL.md` sits 9 B under the 33,000 B per-file payload target** (32,991 B). The next
  byte added to it fails `tools/skill_payload_budget.py`. The choice between a further in-file trim
  and a reviewed `TARGET_EXEMPTIONS` entry is a review decision, deliberately not taken by a card.
  **This is flagged for the operator.**
- The harness can report a backgrounded `run-probes` as completed while its process is still alive;
  the next `run-probes` for the same owner is then refused `duplicate-owner`. Block on a completion
  marker rather than trusting the completion signal.

## CLAUDE.md Changes Made

None in this round. The two rules this round's cards added live where an author reads them — the
probe-table caption and the backgrounding paragraph of both delivery skills — rather than in
CLAUDE.md, which is on no mandatory invocation path and is not where a delivery author looks while
writing a report. The round introduced no new architecture, gotcha or shared mechanism that
CLAUDE.md does not already cover.

## Deviations from plan

1. **The guide's two parallel waves were run sequentially, by the integrator's decision.** Waves 1
   and 3 each declare parallel agents on disjoint files. The host was running at load 10-120 from
   unrelated work for the whole round, so parallel agents would have thrashed rather than
   overlapped, and concurrent commits risk a Git index race. Card dependencies were all still
   satisfied and no path was owned by two agents.
2. **IMPL-02 describes the retired key rather than naming it.** Its `#### What to do` says to write
   "there is no `grouping_route` key", but its DoD requires the census to read `0`, and that census
   matches the literal `grouping_route`. Writing the key would have failed the card's own measurable
   criterion. The agent used `tools/probe_runner.py`'s own wording — "There is no route key and no
   arm to pick" — which states the rule without reintroducing the literal, and the runner still
   refuses the key by name at runtime, which is what the edge case asks for. **The card's prose and
   its DoD were in conflict; the DoD won, and the conflict is reported rather than silently resolved.**
3. **IMPL-02's edit is byte-neutral on purpose, and that is load-bearing.** A first draft was +3 B
   and reddened **7 tests**, because the `cutover_remeasurement` receipt is simultaneously pinned in
   `CUTOVER_CONTEXT_REMEASUREMENT_HISTORY` and required to equal the live maximum. Any byte change to
   a `delivery` mandatory-path file therefore forces a whole new receipt generation. With IMPL-03 and
   IMPL-04 editing the same files next, three receipt generations in one wave would each have had to
   rewrite the previous card's pinned history — the exact anti-pattern the brief warns about. The
   agent absorbed the 3 B by adopting a phrase already used in `probe_runner.py`.
4. **IMPL-03 widened scope to `tests/test_skill_behaviour.py`,** which its card admitted only "if a
   maximum moves". It moved, and re-recording `measured_max_bytes` alone reddens six tests, so the
   successor receipt above was required. Four of five families record `+0 B` in it, which is itself
   the evidence that the sentence reached only the delivery path.
5. **IMPL-03 did not give the two skills identical text.** `impl-verify/SKILL.md` breached the
   33,000 B per-file target with the full sentence (33,126 B) and now carries a terse form;
   `start-impl/SKILL.md` carries the fuller wording. The DoD asks for "mutually consistent terms",
   which this satisfies.
6. **IMPL-04 reports an observable that did not move, honestly.** Its reading is a launched agent's
   polling ratio, and a textual instruction can only move it for an agent launched **after** the
   commit. The agent re-measured the same corpus before and after, reported the unchanged 15% median
   / 70% for the emission-class verifier, and said plainly that the AFTER value which matters is a
   future agent's transcript. It also noted that it used two blocking `until grep -q DONE` waits and
   **zero polls** for its own multi-minute runs — the first direct evidence the guidance is followable.
7. **IMPL-01 waited on a refused probe batch rather than routing around it.** A backgrounded
   `run-probes` was reported completed while alive; the rerun was refused `duplicate-owner`. The
   agent confirmed the PID, waited, and recorded the refusal as evidence.

## Failed / skipped cards

None. Five cards attempted, five implemented. IMPL-05 carried an explicit right to end `blocked` if
gating could not keep the floors meaningful; it did not need it, and demonstrated all three
directions instead.

## Follow-up

- **Operator decision owed:** `impl-verify/SKILL.md` at 9 B of headroom against the 33,000 B target.
- **Verify next:** in a fresh session run `/impl-verify docs/impl-guides/operator-findings-20260825-0016-cutover-and-speed-iv-guide-20260825-1006.md docs/impl-guides/operator-findings-20260825-0016-cutover-and-speed-iv-guide-20260825-1006-impl-report-20260825-1244.md` using this exact implementation-report
  path; never discover or substitute it.

## Handoff

- Source: `docs/impl-guides/operator-findings-20260825-0016-cutover-and-speed-iv-guide-20260825-1006.md`
- Scope: `docs/impl-guides/operator-findings-20260825-0016-cutover-and-speed-iv-guide-20260825-1006.md#IMPL-01`, `docs/impl-guides/operator-findings-20260825-0016-cutover-and-speed-iv-guide-20260825-1006.md#IMPL-02`, `docs/impl-guides/operator-findings-20260825-0016-cutover-and-speed-iv-guide-20260825-1006.md#IMPL-03`, `docs/impl-guides/operator-findings-20260825-0016-cutover-and-speed-iv-guide-20260825-1006.md#IMPL-04`, `docs/impl-guides/operator-findings-20260825-0016-cutover-and-speed-iv-guide-20260825-1006.md#IMPL-05`
- State: `implemented`
- Evidence: `79df9c1`; `python3 tools/concurrent_test_run.py` → `Ran 1676 tests in 263.6s across 37 modules (0 failed)`; four floors green; Node 22 block green (358 tests, 354 pass, 0 fail); per-round asserted corpus subjects 177 → 1; the IV-01 green control now reddens four named tests
- Next: `/impl-verify docs/impl-guides/operator-findings-20260825-0016-cutover-and-speed-iv-guide-20260825-1006.md docs/impl-guides/operator-findings-20260825-0016-cutover-and-speed-iv-guide-20260825-1006-impl-report-20260825-1244.md`
