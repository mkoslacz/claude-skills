# Implementation Verification Report

**Delivery round:** 2 of 5
**Source:** `docs/impl-guides/operator-findings-20260825-0016-cutover-and-speed-iv-guide-20260825-1006.md`, `docs/impl-guides/operator-findings-20260825-0016-cutover-and-speed-iv-guide-20260825-1006-impl-report-20260825-1244.md`, `none`

## Verification moment
- **Date:** 2026-08-25 13:25:00
- **Branch:** main
- **Commit:** `0de35edb7d403d1ffef946f187a6f6b6dfec8e5f` — docs: record the IV-round implementation [IMPL-01..IMPL-05]
- **Impl guide:** `docs/impl-guides/operator-findings-20260825-0016-cutover-and-speed-iv-guide-20260825-1006.md`
- **Implementation report:** `docs/impl-guides/operator-findings-20260825-0016-cutover-and-speed-iv-guide-20260825-1006-impl-report-20260825-1244.md`
- **Goal doc:** `docs/impl-guides/operator-findings-20260825-0016-cutover-and-speed-impl-guide-20260825-0026-goal.md`
- **First guide:** `docs/impl-guides/operator-findings-20260825-0016-cutover-and-speed-impl-guide-20260825-0026.md`
- **Parent cycle:** `docs/impl-guides/review-cycle-delivery-20260825-0023.md`
- **Severity floor:** medium
- **Start profile:** promoted
- **Previous verification-chain head:** none
- **Attempted cards:** `docs/impl-guides/operator-findings-20260825-0016-cutover-and-speed-iv-guide-20260825-1006.md#IMPL-01`, `docs/impl-guides/operator-findings-20260825-0016-cutover-and-speed-iv-guide-20260825-1006.md#IMPL-02`, `docs/impl-guides/operator-findings-20260825-0016-cutover-and-speed-iv-guide-20260825-1006.md#IMPL-03`, `docs/impl-guides/operator-findings-20260825-0016-cutover-and-speed-iv-guide-20260825-1006.md#IMPL-04`, `docs/impl-guides/operator-findings-20260825-0016-cutover-and-speed-iv-guide-20260825-1006.md#IMPL-05`
- **Source reports:** `docs/impl-guides/operator-findings-20260825-0016-cutover-and-speed-impl-guide-20260825-0026-verify-report-20260825-0916.md`, `docs/audits/operator-findings-20260825-0957-delivery-authoring-waste.md`, `docs/audits/operator-findings-20260825-0016-cutover-and-speed.md`, `docs/audits/operator-findings-20260823-2348-suite-speed-and-loop-guard.md`, `docs/audits/operator-findings-20260822-0954-memoization-expected-effect.md`
- **Reviewer:** Claude (impl-verify skill)
- **Toolkit version:** 10.0.0
- **Reasoning tier applied:** independent verification / final — the `standard/promoted` floor raised to the strongest judged rung: model `claude-opus-5`, effort `xhigh`, both read from this run's own harness launch record (`agent-a460aec6bc514d967.jsonl`, first assistant record) rather than asserted, and never `economy`. The strongest final implementing rung in the report under test is `claude-opus-5` / `xhigh` (its three `high` cards IMPL-01, IMPL-02, IMPL-05); this verification matches it and exceeds the `medium` rung its two `standard`/`promoted` cards used.
- **Protected admission:** `resolved_model=claude-opus-5`, `resolved_effort=xhigh`, `expected_base=0de35edb7d403d1ffef946f187a6f6b6dfec8e5f`, `no_history_run_id=a460aec6bc514d967`, `execution_owner=execution:a460aec6bc514d967`, `verdict_owner=verdict:a460aec6bc514d967`
- **Admitted writer set — one row, not five, and why:** five implementation sub-agents ran, each committing exactly one card (`383e13d`, `f459517`, `86925d2`, `5e9ae57`, `79df9c1`), and the orchestrating session then integrated and authored the report commit at HEAD. The contract requires every admitted writer row's `final_head` to equal the receipt's `expected_base` **and** this verifier's admitted HEAD. Each sub-agent finished at its own earlier card commit, so none of the five can carry `final_head = 0de35edb…` without that cell being invented. The single terminal writer that actually produced the admitted head is therefore the orchestrating session, and it is the only admitted row — the five remain recorded in the implementation report's own `## Card results` and `Agent bases` envelope, which is where a per-agent head belongs. `joined_at` is read from that session's own transcript (`fbdceea4-0b80-457d-b64b-fb9988ee5328.jsonl`, assistant record `8be1781b`, harness timestamp `2026-08-25T11:00:50.198Z`) — its last harness action before it launched this verifier at `11:00:56.829Z`, strictly before this admission's `11:00:56.902Z`. Neither number is inferred: both were read from transcript records in this session.
- **Routing receipt:** source `docs/impl-guides/operator-findings-20260825-0016-cutover-and-speed-iv-guide-20260825-1006.md` plus the seven refs in its Handoff Scope; open set `101 / 757` at admission, re-derived here by `finding_guard.py check`. Route: fresh no-history sub-agent verification, authority `final`, capability `independent verification`, rung `claude-opus-5`/`xhigh`. Expected base `0de35edb7d403d1ffef946f187a6f6b6dfec8e5f`; started HEAD identical and the tree clean, so the clean-ancestor fast-forward arm of the recovery contract was never reached. Workspace: the primary checkout for read-only measurement, one managed detached worktree for every mutation. Execution owner `execution:a460aec6bc514d967` and verdict owner `verdict:a460aec6bc514d967` are the same fresh protected verifier, which the direct-admission route permits; neither is a writer. No fallback and no escalation fired.
- **Cost vector:** tokens — runtime-reported token and spend totals are `unavailable` to this session; retained local counts: 87 `tool_use` records at the time of the transcript reading below, of which 15 read a `*.log` (17.2%), median inter-arrival gap 69.3 s, one gap under 10 s. Wall clock — admission `2026-08-25T11:00:56.902Z`; published Python block 390 s total (concurrent suite 368.4 s) under load 6.5 → 93; published Node block 343 s under load 128 → 138; one managed probe batch 187.6 s under load 128 → 22; whole verification ≈ 25 min. **Every timing on this host is contended** (`uptime` recorded beside each): unrelated load ran the 1-minute average from 6.5 to 242 during the round, so no wall clock here is a quiet measurement and none is offered as one — the contention-independent readings are the counts and set differences below. Coordination — 0 sub-agent launches, 0 handoffs, 0 retries, 1 managed probe batch under 1 live owner, 0 refusals. **Prompt/context bytes** of every family, live-derived at this commit with the CLAUDE.md budget one-liner: `delivery` **122,274 B** (ceiling 137,000 B, headroom 14,726 B), `review` **110,112 B** (124,000 B), `experience` **124,221 B** (144,000 B), `memory` **75,523 B** (85,000 B), `design` **51,416 B** (57,000 B). This verification changes no mandatory invocation path, so its own delta is 0 B.
- **Managed-probe capacity evidence:** limits `max_live_owners` 1, `max_managed_bytes` 2,000,000,000, `min_free_bytes` 2,000,000,000. Conservative estimate 23,441,408 allocated / 20,713,396 logical bytes by "git ls-tree blob sizes rounded to filesystem allocation unit 4096, plus directory/.git overhead"; 0 declared checkout filters neutralized, sparse checkout disabled, 0 submodule entries, 0 LFS bytes. Free bytes 5,445,685,248 → 5,425,852,416; managed allocated 0 → 22,933,504 while live and 0 after closeout. The batch admitted with `admitted: true` and `refusal_reason: null`; live-owner concurrency never exceeded 1; no refusal.
- **Managed-probe owner closeout:** `verifier:a460aec6bc514d967` closed `{"clean": true, "lease_absent": true, "path_absent": true, "proof_error": null, "registration_absent": true}`; `restorations_verified` 4 of 4, `reset_failures` 0, `specs_planned`/`specs_started` 2 and `specs_skipped` 0, `command_actions` 8 of 8 known, `children_without_validated_evidence` 0, `grouped_fail_stop` false.
- **Source-integrity evidence:** measured before and after the batch and identical on every coordinate: HEAD `0de35edb7d403d1ffef946f187a6f6b6dfec8e5f`, `head_tree == index_tree == b2d2fca743af9545e819d32d57d328ad3a005cb9`, tracked bytes 20,708,279, index entries 1,053, refs 65, local Git config lines 12, `impl-save/*` tags 0, `worktree-wf_*` branches 0, worktrees beyond the primary checkout 2. The only untracked paths at any point were the three probe specs this verification authored (`verify-grouped-probe.json`, `verify-singleton-probes.json`, `verify-retired-key-probe.json`), all removed before this report; `git status --porcelain` is empty afterwards. The two extra worktrees (`/private/tmp/claude-skills-o0.IL9qKY`, `…-mutation-evidence-1011`) are pre-existing and foreign to this round; neither was created, modified nor removed here. No shared Git administration was touched.
- **Final post-join global audit:** `python3 /Users/botmateusz/workspaces/claude/claude-skills/references/scratch_workspace.py audit --repo /Users/botmateusz/workspaces/claude/claude-skills --assert-clean --json` — exit 0, `managed_path_count` 0, `managed_registered_count` 0, `allocated_bytes` 0, `logical_bytes` 0, and empty `violations`, `registry_path_divergence`, `duplicate_owners`, `private_object_stores`, `common_directories`, `rows`.

## Protected independent admission

```json
{"admission_started_at":"2026-08-25T11:00:56.902Z","admitted_writer_rows":[{"final_head":"0de35edb7d403d1ffef946f187a6f6b6dfec8e5f","joined_at":"2026-08-25T11:00:50.198Z","owner":"session:fbdceea4-0b80-457d-b64b-fb9988ee5328","terminal_state":"complete","workspace_closeout":"clean"}],"direct_launch_receipt":{"accepted_effort":"xhigh","accepted_model":"claude-opus-5","admitted_writer_owners":["session:fbdceea4-0b80-457d-b64b-fb9988ee5328"],"execution_owner":"execution:a460aec6bc514d967","expected_base":"0de35edb7d403d1ffef946f187a6f6b6dfec8e5f","issued_at":"2026-08-25T11:00:56.902Z","no_history_run_id":"a460aec6bc514d967","verdict_owner":"verdict:a460aec6bc514d967"},"schema":"direct-protected-admission-v1","verifier_resolved_effort":"xhigh","verifier_resolved_model":"claude-opus-5"}
```

## Dashboard

| Metric | Value |
|--------|-------|
| Total cards | 5 |
| ✅ Implemented | 5 (100%) |
| ⚠️ Partial | 0 (0%) |
| ❌ Not implemented | 0 (0%) |
| 🔀 Differently than plan | 0 |
| 🗑️ No longer needed | 0 |
| Total DoD points | 20 |
| DoD points met | 20 (100%) |
| Tests required | 10 |
| Tests existing | 10 (100%) — 8 automated test methods plus the 2 keyword readings IMPL-03 and IMPL-04 name as their own unit check, both re-run here |
| Tests passing | Python 1,676 / 1,676 (0 failed, 37 modules); Node 354 / 358 (0 failed, 4 skipped) |
| Falsifiability samples recorded | 5 of 5 walked cards |
| Branch coverage (changed files) | N/A for the changed set — this round changed only `tests/**`, one fixture and two `SKILL.md` files, none of which any published floor includes. The four published floors were nonetheless measured whole on the delivered tree and all exit 0: `references/finding_guard.py` 92% (floor 91), `tools/*` 89% (83), `references/scratch_workspace.py` 83% (83), `references/review-cycle-phase-contract.py` 86% (85) |
| Mutation score (changed files) | N/A as a scalar — four named managed probes below, 2 `match` and 2 `mismatch`, no green control |
| New findings (holistic audit) | 0 |

## Completion score: 100%

Calculate: (5 * 1.0 + 0 * 0.5) / (5 - 0) * 100 = 100%

---

## Card verification

| Card | Outcome | Evidence |
|------|---------|----------|
| `docs/impl-guides/operator-findings-20260825-0016-cutover-and-speed-iv-guide-20260825-1006.md#IMPL-01` | verified | `383e13d`; the `IV-01` emission green control re-run independently at HEAD as `PV-01` reddens exactly four named tests, and `PV-02` shows the reason itself — not merely the refusal — is held |
| `docs/impl-guides/operator-findings-20260825-0016-cutover-and-speed-iv-guide-20260825-1006.md#IMPL-02` | verified | `86925d2`; census `grep -c 'grouping_route\|candidate-grouped-v3\|full-singleton' impl-verify/SKILL.md start-impl/SKILL.md` reads `0:0`, a spec written as the amended file instructs was **admitted and ran** `mode: "grouped"`, and one carrying the retired key is still refused by name |
| `docs/impl-guides/operator-findings-20260825-0016-cutover-and-speed-iv-guide-20260825-1006.md#IMPL-03` | verified | `5e9ae57`; `grep -c 'green control'` reads `1` in both delivery skills, the successor receipt is live for all five families with all four recorded history blocks byte-identical, and `PV-03` proves the receipt is bound to the sentence it records |
| `docs/impl-guides/operator-findings-20260825-0016-cutover-and-speed-iv-guide-20260825-1006.md#IMPL-04` | verified | `79df9c1`; both delivery skills state the blocking wait beside the backgrounding rule, no `poll` is left unqualified, all five recorded family maxima match a live remeasure byte-exactly, and this verifier's own transcript supplies the first post-commit reading of the observable: 15 of 87 = 17.2%, median gap 69.3 s |
| `docs/impl-guides/operator-findings-20260825-0016-cutover-and-speed-iv-guide-20260825-1006.md#IMPL-05` | verified | `f459517`; gated subjects **1** against an ungated **168** carrying the field across **177** post-rule reports, both floors independently re-measured firing on the ungated set with every subject gated away, and the gate re-measured failing open in all three unknown-boundary states |

## Verification chain

- Report under test: `docs/impl-guides/operator-findings-20260825-0016-cutover-and-speed-iv-guide-20260825-1006-impl-report-20260825-1244.md`
- Previous verification-chain head: `none`
- New head: `docs/impl-guides/operator-findings-20260825-0016-cutover-and-speed-iv-guide-20260825-1006-verify-report-20260825-1325.md`
- Attempted set: `docs/impl-guides/operator-findings-20260825-0016-cutover-and-speed-iv-guide-20260825-1006.md#IMPL-01`, `docs/impl-guides/operator-findings-20260825-0016-cutover-and-speed-iv-guide-20260825-1006.md#IMPL-02`, `docs/impl-guides/operator-findings-20260825-0016-cutover-and-speed-iv-guide-20260825-1006.md#IMPL-03`, `docs/impl-guides/operator-findings-20260825-0016-cutover-and-speed-iv-guide-20260825-1006.md#IMPL-04`, `docs/impl-guides/operator-findings-20260825-0016-cutover-and-speed-iv-guide-20260825-1006.md#IMPL-05`
- Re-measured set: the whole attempted set. This is the first pass on this guide, so no previously `verified` card exists and the scope-change clause adds nothing; every guide card is walked and none abstains.
- Cumulative verified set: all five cards above; no earlier closure exists to fold over and none is subtracted.

---

## Probe results

| Probe | Card | Target | Payload (old → new) | Command | Verdict | Reddened (set difference) |
|-------|------|--------|----------------------|---------|---------|---------------------------|
| `PV-01-containment-deleted` | `docs/impl-guides/operator-findings-20260825-0016-cutover-and-speed-iv-guide-20260825-1006.md#IMPL-01` | `tools/review_route_plan.py` | `probe-payload:v1:eyJhZnRlciI6IiAgICBub3JtYWxpemVkID0gXCIvXCIuam9pbihwYXRoLnBhcnRzKVxuIiwiYmVmb3JlIjoiICAgIHBhdGggPSBQdXJlUG9zaXhQYXRoKHJhdylcbiAgICBpZiBwYXRoLmlzX2Fic29sdXRlKCkgb3Igbm90IHBhdGgucGFydHM6XG4gICAgICAgIHJhaXNlIFJvdXRlUGxhblJlZnVzZWQoZlwie2xhYmVsfSBpcyBub3QgYSBzYWZlIHJlcG9zaXRvcnktcmVsYXRpdmUgcGF0aFwiKVxuIiwibmV3IjoiIiwib2xkIjoiICAgIGlmIGFueShwYXJ0IGluIHtcIlwiLCBcIi5cIiwgXCIuLlwifSBmb3IgcGFydCBpbiBwYXRoLnBhcnRzKSBvciBwYXRoLnBhcnRzWzBdID09IFwiLmdpdFwiOlxuICAgICAgICByYWlzZSBSb3V0ZVBsYW5SZWZ1c2VkKGZcIntsYWJlbH0gaXMgbm90IGEgc2FmZSByZXBvc2l0b3J5LXJlbGF0aXZlIHBhdGhcIilcbiIsInRhcmdldCI6InRvb2xzL3Jldmlld19yb3V0ZV9wbGFuLnB5In0` | `python3 /Users/botmateusz/workspaces/claude/claude-skills/references/scratch_workspace.py run-probes --repo /Users/botmateusz/workspaces/claude/claude-skills --ref 0de35edb7d403d1ffef946f187a6f6b6dfec8e5f --owner verifier:a460aec6bc514d967 --spec verify-grouped-probe.json --spec verify-singleton-probes.json --max-live-owners 1 --max-managed-bytes 2000000000 --min-free-bytes 2000000000 --json` | match | `test_a_traversal_or_git_expected_path_is_refused_before_it_is_looked_up`, `test_a_traversal_or_git_source_is_refused_as_unsafe_not_as_uncovered`, `test_an_unsafe_or_empty_expected_inventory_is_non_actionable`, `test_an_unsafe_or_non_canonical_expected_path_is_refused` |
| `PV-02-containment-reason-swapped` | `docs/impl-guides/operator-findings-20260825-0016-cutover-and-speed-iv-guide-20260825-1006.md#IMPL-01` | `tools/review_route_plan.py` | `probe-payload:v1:eyJhZnRlciI6IlwiKVxuIiwiYmVmb3JlIjoiICAgIGlmIGFueShwYXJ0IGluIHtcIlwiLCBcIi5cIiwgXCIuLlwifSBmb3IgcGFydCBpbiBwYXRoLnBhcnRzKSBvciBwYXRoLnBhcnRzWzBdID09IFwiLmdpdFwiOlxuICAgICAgICByYWlzZSBSb3V0ZVBsYW5SZWZ1c2VkKGZcIntsYWJlbH0gaXMgIiwibmV3Ijoibm90IGEgY2Fub25pY2FsIHJlcG9zaXRvcnktcmVsYXRpdmUgcGF0aCIsIm9sZCI6Im5vdCBhIHNhZmUgcmVwb3NpdG9yeS1yZWxhdGl2ZSBwYXRoIiwidGFyZ2V0IjoidG9vbHMvcmV2aWV3X3JvdXRlX3BsYW4ucHkifQ` | `python3 /Users/botmateusz/workspaces/claude/claude-skills/references/scratch_workspace.py run-probes --repo /Users/botmateusz/workspaces/claude/claude-skills --ref 0de35edb7d403d1ffef946f187a6f6b6dfec8e5f --owner verifier:a460aec6bc514d967 --spec verify-grouped-probe.json --spec verify-singleton-probes.json --max-live-owners 1 --max-managed-bytes 2000000000 --min-free-bytes 2000000000 --json` | match | `tests.test_review_route_plan.ReviewRoutePlanTests.test_a_traversal_or_git_source_is_refused_as_unsafe_not_as_uncovered` |
| `PV-03-green-control-sentence-deleted` | `docs/impl-guides/operator-findings-20260825-0016-cutover-and-speed-iv-guide-20260825-1006.md#IMPL-03` | `impl-verify/SKILL.md` | `probe-payload:v1:eyJhZnRlciI6IlN0YWdlZC91bnRyYWNrZWQgc2V0cyBtb3ZlIHdpdGggdGhlIGluZGV4OyBuYW1lIHN0YWdlZCBpbnB1dHMgYmVjYXVzZSB0aGlzIHJlcG9ydCBjaGFuZ2VzIHRoZVxuIiwiYmVmb3JlIjoibm90IG9ubHkgYHJhbj1gLlxuIiwibmV3IjoiIiwib2xkIjoiQSBkZWNsYXJlZCBncmVlbiBjb250cm9sIHdyaXRlcyBg4oCUYCBhbG9uZTogYW4gZW1wdHkgc2V0IGhhcyBubyBtZW1iZXJzIHRvIG5hbWUsIGFuZCBhXG5jb3VudCBpcyBub3Qgb25lLlxuIiwidGFyZ2V0IjoiaW1wbC12ZXJpZnkvU0tJTEwubWQifQ` | `python3 /Users/botmateusz/workspaces/claude/claude-skills/references/scratch_workspace.py run-probes --repo /Users/botmateusz/workspaces/claude/claude-skills --ref 0de35edb7d403d1ffef946f187a6f6b6dfec8e5f --owner verifier:a460aec6bc514d967 --spec verify-grouped-probe.json --spec verify-singleton-probes.json --max-live-owners 1 --max-managed-bytes 2000000000 --min-free-bytes 2000000000 --json` | mismatch | `test_a_receipt_does_not_pin_its_family_ceiling`, `test_delivery_remeasurement_delta_matches_structured_component_arithmetic`, `test_the_green_control_receipt_is_live_and_carries_its_own_arithmetic`, `test_the_recorded_family_maximum_matches_a_live_remeasure` |
| `PV-04-floors-moved-onto-the-gated-set` | `docs/impl-guides/operator-findings-20260825-0016-cutover-and-speed-iv-guide-20260825-1006.md#IMPL-05` | `tests/test_report_content_contract.py` | `probe-payload:v1:eyJhZnRlciI6IiAgICAgICAgc2VsZi5hc3NlcnRHcmVhdGVyRXF1YWwoXG4iLCJiZWZvcmUiOiIgICAgZGVmIHRlc3RfZXZlcnlfcG9zdF9ydWxlX3JlcG9ydF9uYW1lc190aGVfbW9kZWxfaXRzX3RpZXJfcmVzb2x2ZWRfdG8oc2VsZikgLT4gTm9uZTpcbiIsIm5ldyI6IiAgICAgICAgcG9zdCwgXyA9IHNlbGYucmVwb3J0cygpXG4gICAgICAgIHBvc3QgPSBuYXJyb3dfdG9fdW5zZXR0bGVkKHBvc3QsIHNldHRsZWRfcmVwb3J0X3BhdGhzKCkpXG4iLCJvbGQiOiIgICAgICAgIHBvc3QsIF8gPSBzZWxmLnJlcG9ydHMoKVxuIiwidGFyZ2V0IjoidGVzdHMvdGVzdF9yZXBvcnRfY29udGVudF9jb250cmFjdC5weSJ9` | `python3 /Users/botmateusz/workspaces/claude/claude-skills/references/scratch_workspace.py run-probes --repo /Users/botmateusz/workspaces/claude/claude-skills --ref 0de35edb7d403d1ffef946f187a6f6b6dfec8e5f --owner verifier:a460aec6bc514d967 --spec verify-grouped-probe.json --spec verify-singleton-probes.json --max-live-owners 1 --max-managed-bytes 2000000000 --min-free-bytes 2000000000 --json` | mismatch | `test_a_parser_matching_nothing_still_fails_a_floor_with_everything_gated` |

Staged inputs at probe time: none — the four probes ran against the committed tree at
`0de35edb7d403d1ffef946f187a6f6b6dfec8e5f` with an empty index diff, and the only untracked paths
were the three spec files this report names, all since removed. `PV-02` ran from
`verify-grouped-probe.json` and reports canonical unittest IDs because a grouped plan requires
them; `PV-01`, `PV-03` and `PV-04` ran from the singleton spec and report the bare method names
that route uses. Neither `mismatch` is a green control: both reddened a non-empty measured set, and
both are prediction errors by this verifier, analysed per card below.

## Falsifiability samples

| Card | `A` | Sampled | Mutation (old → new) | Reddened (set difference) | Restored |
|------|-----|---------|----------------------|---------------------------|----------|
| `docs/impl-guides/operator-findings-20260825-0016-cutover-and-speed-iv-guide-20260825-1006.md#IMPL-01` | 8 | 3 — `S=ceil(sqrt(8))=3`; `tests/test_review_route_plan.py` `assert_refused_by` present-delegation, `assert_refused_by` absent-denial, and `test_a_traversal_or_git_expected_path_is_refused_before_it_is_looked_up`'s `assertEqual(result["reasons"], [UNSAFE_INVENTORY_REASON])` | `PV-01`: `tools/review_route_plan.py` — delete `_safe_path`'s `..`/`.`/`""`/`.git` containment branch and its `RoutePlanRefused` raise | `test_a_traversal_or_git_expected_path_is_refused_before_it_is_looked_up`, `test_a_traversal_or_git_source_is_refused_as_unsafe_not_as_uncovered`, `test_an_unsafe_or_empty_expected_inventory_is_non_actionable`, `test_an_unsafe_or_non_canonical_expected_path_is_refused` | byte-identical (`restore_verified: true`, batch `restorations_verified` 4/4, `reset_failures` 0) |
| `docs/impl-guides/operator-findings-20260825-0016-cutover-and-speed-iv-guide-20260825-1006.md#IMPL-02` | 0 | 0 — recorded zero: the card's commit `86925d2` touches one file, `impl-verify/SKILL.md`, with 5 insertions and 5 deletions and no assertion anywhere, so it introduced nothing to mutate. Its falsifiable evidence is structural and was re-measured instead: the census reads `0:0`, a spec written as the amended file instructs was admitted and executed `mode: "grouped"` with verdict `match`, and a spec carrying `grouping_route` is refused by name before allocation | — | — | — |
| `docs/impl-guides/operator-findings-20260825-0016-cutover-and-speed-iv-guide-20260825-1006.md#IMPL-03` | 7 | 3 — `S=ceil(sqrt(7))=3`; `green_control_context_remeasurement_defects(self.budget) == []`, `delivery["component_deltas"] == {"impl-verify/SKILL.md": 106}`, and `delivery["current_measured_max_bytes"] == invocation_bytes("impl-verify")` | `PV-03`: `impl-verify/SKILL.md` — delete the two-line green-control sentence the card exists to add | `test_a_receipt_does_not_pin_its_family_ceiling`, `test_delivery_remeasurement_delta_matches_structured_component_arithmetic`, `test_the_green_control_receipt_is_live_and_carries_its_own_arithmetic`, `test_the_recorded_family_maximum_matches_a_live_remeasure` | byte-identical (`restore_verified: true`) |
| `docs/impl-guides/operator-findings-20260825-0016-cutover-and-speed-iv-guide-20260825-1006.md#IMPL-04` | 0 | 0 — recorded zero: the card's commit `79df9c1` touches only `impl-verify/SKILL.md` and `start-impl/SKILL.md` and adds no assertion. Re-measured structurally instead: both files carry the blocking-wait guidance beside the backgrounding rule, neither leaves `poll` unqualified, all five recorded family maxima match a live remeasure byte-exactly, and this verifier's own transcript is the first reading of the source observable taken from an agent launched after the commit | — | — | — |
| `docs/impl-guides/operator-findings-20260825-0016-cutover-and-speed-iv-guide-20260825-1006.md#IMPL-05` | 23 | 5 — `S=ceil(sqrt(23))=5`; `narrow_to_unsettled` exact-record membership, `narrow_to_unsettled(subjects, None) == subjects`, the settled/unsettled split in `test_only_subjects_added_since_the_boundary_are_asserted`, the intact case of `test_a_parser_matching_nothing_still_fails_a_floor_with_everything_gated`, and its two blinded-parser floor-message cases | `PV-04`: `tests/test_report_content_contract.py` — move the two floor assertions off the ungated corpus and onto the gated subject set | `test_a_parser_matching_nothing_still_fails_a_floor_with_everything_gated` | byte-identical (`restore_verified: true`) |

---

## Per-card verification

### IMPL-01 — Make the route-plan tests assert why a plan is refused, not merely that it is ✅

**Status:** The green control `IV-01` recorded at emission is gone: the same mutation now reddens four named tests, and a second, independent mutation shows the *reason* is what holds them, not the refusal.

**DoD checklist:**
- [x] Deleting `_safe_path`'s containment branch reddens at least one named test — `PV-01`, four tests, measured in a managed worktree at HEAD, not read from the implementation report.
- [x] The containment refusal and the availability refusal are asserted separately and cannot satisfy each other — `assert_refused_by(present=…, absent=…)` at `tests/test_review_route_plan.py:156-181` asserts the emitted reason and then asserts the substitutable reasons are *absent*; `test_a_traversal_or_git_source_…` denies `OUTSIDE_INVENTORY`, `CANONICAL` and `AVAILABILITY`, and its pair `test_a_missing_but_well_formed_source_is_refused_as_unavailable` denies `CONTAINMENT` and `UNSAFE_INVENTORY`. `PV-02` swaps the containment message for the canonical one and reddens exactly the test that names it, so the reason cell is load-bearing on its own.
- [x] `python3 -m unittest tests.test_review_route_plan` passes — 37 tests, `ok`, inside the whole-suite run (`Ran 1676 tests … 0 failed`), and again as both probes' collected baseline.
- [x] The whole published quality block, both languages, is green — see Regressions.

**Tests:**
- Unit: ✅ 3/3 exist and pass — `test_a_traversal_or_git_source_is_refused_as_unsafe_not_as_uncovered`, `test_a_traversal_or_git_expected_path_is_refused_before_it_is_looked_up`, `test_a_missing_but_well_formed_source_is_refused_as_unavailable`.
- Integration: ✅ the emission mutation is no longer a green control — `PV-01` `match`, reddened set of four.
- E2E: N/A (not required by the card).

**Edge cases:**
- ✅ A `..` traversal is refused with the containment message, not the availability message — asserted in the pair, and `PV-01` shows the availability message is what takes over when the branch is deleted.
- ✅ A path inside `.git` is refused with the containment message — the same three-value subTest loop covers `.git/config`.
- ✅ A genuinely missing but well-formed source is still refused with the availability message — `test_a_missing_but_well_formed_source_…`, which additionally denies the containment reason.

**Architecture:** ✅ Test-only change in `tests/test_review_route_plan.py`, exactly the card's declared scope. The repair was made as a shared mechanism (`assert_refused_by` replacing three occurrences of a `decision`-only pattern), which is the correct fix level for three occurrences.

**Notes:** the guide's own "Reading at guide time" is worth one correction for the record: it states `grep -c … impl-verify/SKILL.md` had "value at guide time: 4 (lines 198, 200 ×2, 207)", but `grep -c` counts matching **lines**, and the command actually printed `3` at `c7671cd`. The DoD's target (`0`) is unaffected and is met; the mis-stated before-value belongs to IMPL-02's context, not to any measurement this round depends on.

---

### IMPL-02 — Remove the retired-route instructions from impl-verify/SKILL.md ✅

**Status:** The residue is gone by census and, more importantly, by execution: a spec written the way the amended file now instructs is admitted and runs.

**DoD checklist:**
- [x] `grep -c 'grouping_route\|candidate-grouped-v3\|full-singleton' impl-verify/SKILL.md` prints `0` — measured here as `impl-verify/SKILL.md:0` and `start-impl/SKILL.md:0`.
- [x] A probe spec written exactly as the amended file instructs is **accepted**, not refused — demonstrated by running one. `verify-grouped-probe.json` was written from the amended paragraph alone (a valid top-level `evidence_plan`, no route key), and `run-probes` reported `mode: "grouped"`, `groups_planned` 1, `groups_matched` 1, `baseline_source: "measured"`, `restore_verified: true`, verdict `match`. The negative half was checked too: `verify-retired-key-probe.json` carrying `grouping_route: "candidate-grouped-v3"` is refused with `grouping_route is retired; a top-level evidence_plan selects grouped execution and 'candidate-grouped-v3' names no route`.
- [x] No family ceiling rises; the recorded maximum matches a live remeasure byte-exactly — this card's own commit is **byte-neutral**, confirmed independently: `impl-verify/SKILL.md` is 32,885 B at both `c7671cd` and `86925d2`, and the commit touches no other file, so no receipt could have needed regeneration. The implementation report's claim is honest.
- [x] The whole published quality block, both languages, is green — see Regressions.

**Tests:**
- Unit: ✅ `test_a_valid_plan_alone_selects_grouped_evidence` and `test_a_retired_grouping_route_key_refuses_before_allocation` exist in `tests/test_probe_runner.py` and pass; both directions were also exercised live here.
- Integration: ✅ `tests.test_skill_behaviour` (223 tests) and `tests.test_runtime_execution_contract` (122 tests) pass.

**Edge cases:**
- ✅ A spec following the amended instructions runs; the one following the old instructions still refuses, naming `grouping_route` as retired — both measured above.
- ✅ `start-impl/SKILL.md` and `impl-verify/SKILL.md` describe grouping in mutually consistent terms — the amended paragraph mirrors the wording `references/worker-execution-protocol.md` transports.
- ✅ The `delivery` family maximum after the edit is still below 137,000 B — 122,168 B after this card, 122,274 B after the round.

**Architecture:** ✅ Documentation change confined to the card's file.

**Notes:** the implementation report's deviation 2 is accurate and was the right call. The card's prose said to write "there is no `grouping_route` key" while its DoD required the census to read `0`; the two are in direct conflict, and the DoD is the measurable half. The amended text states the rule without the literal, and the runner still refuses the key by name at run time, which is what the edge case actually asks for. Deviation 3 is also confirmed: any byte change to a `delivery` mandatory-path file forces a new receipt generation, and absorbing the 3 B rather than generating one was what let IMPL-03 and IMPL-04 edit the same files afterwards without rewriting a predecessor's pinned history.

---

### IMPL-03 — Document the `—` form for a declared green control ✅

**Status:** Both delivery skills carry the rule in their probe-table caption, and the successor context receipt that the resulting +106 B required is live, arithmetically bound, and added without touching one byte of recorded history.

**DoD checklist:**
- [x] `grep -c 'green control' impl-verify/SKILL.md start-impl/SKILL.md` is non-zero in both — `1` and `1`.
- [x] The sentence states the `—` form and why a count is wrong there — `impl-verify/SKILL.md:413` ("an empty set has no members to name, and a count is not one") and `start-impl/SKILL.md:381` ("the set difference is empty, so …"), both inside the caption directly under the probe table.
- [x] No family ceiling rises; the recorded maximum matches a live remeasure byte-exactly — all five ceilings are unchanged (`delivery` 137,000, `review` 124,000, `experience` 144,000, `memory` 85,000, `design` 57,000) and all five recorded `measured_max_bytes` equal a live remeasure exactly (122,274 / 110,112 / 124,221 / 75,523 / 51,416).
- [x] The whole published quality block, both languages, is green — see Regressions.

**Tests:**
- Unit: ✅ the keyword reading is non-zero in both files, re-run here.
- Integration: ✅ `tests.test_runtime_execution_contract` passes; the receipt is covered by `test_the_green_control_receipt_is_live_and_carries_its_own_arithmetic` and `test_green_control_receipts_are_mutation_sensitive`, both green.

**Edge cases:**
- ✅ The two delivery skills state the rule in mutually consistent terms — one terse, one fuller, same rule and same reason. The wording difference is the implementation report's deviation 5 and is caused by the 33,000 B per-file target, not by drift.
- ✅ A `green-control` row whose `Reddened` cell reads `none` still fails `rows_recording_a_count` — the gate is unchanged by this card; only what an author knows changed.
- ✅ The addition does not push `delivery` past its ceiling — 122,274 B against 137,000 B, headroom 14,726 B.

**Architecture:** ✅ The card widened scope to `tests/test_skill_behaviour.py`, which its own scope admitted "only if the recorded receipt must follow the maximum". It had to: **the claim that no recorded history block was edited is true and I checked it byte-exactly.** `B0_CONTEXT_REMEASUREMENT_HISTORY`, `B2_…`, `B5_…` and `CUTOVER_…` are byte-identical between `86925d2`, `5e9ae57` and HEAD (AST-extracted source segments compared directly), and every family's `cutover_remeasurement` receipt and rationale in the fixture are unchanged. A new `GREEN_CONTROL_CONTEXT_REMEASUREMENT_HISTORY` was added for **all five** families, and `require_live_maximum=True` moved from the cutover receipt to it — the successor-receipt shape the B5 → cutover handoff took, not an edit of the predecessor. Four of the five families record `delta_bytes: 0` and empty `component_deltas`, which is itself the evidence that the sentence reached only the delivery path.

**Notes:** `PV-03` deleted the sentence this card adds and reddened four tests where I predicted two — `test_a_receipt_does_not_pin_its_family_ceiling` and `test_delivery_remeasurement_delta_matches_structured_component_arithmetic` also read the live delivery maximum. The verdict is `mismatch` because my prediction was narrower than the blast radius, not because anything is inert: the mechanism is more tightly bound to the sentence than I forecast, which is the direction that favours the implementation. Recorded as a prediction error, exactly as the previous round recorded its own under `IMPL-08`.

---

### IMPL-04 — Tell agents how to wait, not only to background ✅

**Status:** Both delivery skills now state the blocking form beside the backgrounding rule with the one-clause reason; the observable itself could not move by the time the implementation report was written, and this verifier is the first agent that can read it after the fact.

**DoD checklist:**
- [x] Both delivery skills state the blocking wait beside the backgrounding instruction — `impl-verify/SKILL.md:191-192` inside the same `#### 2c. Tests` bullet list as the redirect/exit-code rule, and `start-impl/SKILL.md:197` inside the "Host facts" agent-brief bullet, immediately after "a bound-kill is not a gate failure".
- [x] Neither still tells an author merely to "poll" without saying how — both occurrences of the word now sit inside the guidance that names the blocking form (`an until loop on a done marker`, `an until loop on a completion marker, or a single wait on the job`) and gives the reason (`a poll is a model turn`).
- [x] No family ceiling rises; the recorded maximum matches a live remeasure byte-exactly — verified for all five families above. `impl-verify/SKILL.md` is net 0 B across this card (32,991 B before and after), `start-impl/SKILL.md` +294 B and not the family maximum.
- [x] The whole published quality block, both languages, is green — see Regressions.

**Tests:**
- Unit: ✅ both files contain the blocking-wait guidance beside the backgrounding rule, re-read here.
- Integration: ✅ `tools/skill_payload_budget.py` exits 0 and the live mandatory-path derivation matches the fixture byte-exactly for every family.

**Edge cases:**
- ✅ The guidance keeps the ten-minute foreground limit intact — it changes how to wait, not whether to background; both files still say to background first.
- ✅ A bound-kill is still not a gate failure — that clause survives verbatim in `start-impl/SKILL.md:197`, immediately before the new text.
- ✅ The wording does not name a tool the harness may not expose — it names a shell shape (`until` loop on a completion marker, or a single wait on the job), not a harness capability.

**Architecture:** ✅ Documentation change confined to the card's two files. The card absorbed its `impl-verify` bytes by trimming a rhetorical clause; I checked what was dropped. The removed sentence was "Scoping the per-card walk without this exemption is a **worse** outcome than scoping neither — it ships the toolkit faster and blinder in one commit"; the operative rule, "If only one half can be written, write neither and say so", survives verbatim. That is a trim of explanation, not of a rule — the ranking `on_failure` prescribes.

**Notes — the honesty check the source finding invites.** The implementation report's deviation 6 says the observable did not move and that the AFTER value which matters is a future agent's transcript. **That is honest and it is also now testable, because this verifier is such an agent.** Applying `#OP-02`'s own `Read how` to this run's transcript
(`~/.claude/projects/…/subagents/workflows/wf_1be4050e-34a/agent-a460aec6bc514d967.jsonl`) at the
time of reading gives **15 of 87 `tool_use` records = 17.2%**, median inter-arrival gap **69.3 s**,
with **one** gap under 10 s — against `267 of 406 = 65%`, median `4.6 s`, `231` under 10 s at
emission. The reading is mid-run and therefore provisional, and several of the 15 are result reads
rather than busy-waits, so the true poll share is lower still; the two long waits in this run were
single blocking `until … grep -q … DONE` loops, one of them 9 minutes. This is one agent and not a
population, so it closes nothing — `outcome-review` owns that judgement — but it is a measured
post-commit value where the implementation report could only record its absence.

---

### IMPL-05 — Gate the report-corpus sweep on what actually changed ✅

**Status:** Per-round asserted subjects fall to one while the floors keep the whole ungated corpus, and I re-measured the important half myself rather than reading it.

**DoD checklist:**
- [x] A round that adds one report asserts over materially fewer subjects than 176, measured before and after — measured here at HEAD: `tracked_markdown_records()` 840; `tracked_report_corpus(TIER_RULE_COMMIT)` 177 post-rule reports, of which **168** carry the tier field and are the ungated subject set; `settled_report_paths()` names 566 settled records and `narrow_to_unsettled` keeps **exactly 1** — `…-iv-guide-20260825-1006-impl-report-20260825-1244.md`, the one report this round added. The gated and ungated sets agree on every subject added since the boundary, because the single kept record is precisely that subject.
- [x] Changing the rule module still triggers the full sweep, demonstrated — re-measured in three separate ways by patching `git_output` alone: a dirty rule-module path, a Git call that cannot answer, and a `log` answer that is not a SHA each drive `rule_module_boundary()` and `settled_report_paths()` to `None`, and `narrow_to_unsettled(post, None)` then keeps **177 of 177**. `RULE_MODULE_PATHS` covers `tests/test_report_content_contract.py`, `tests/contract_support.py` **and** `references/finding_guard.py`, which is right — the last supplies the reader-visible line parser the rule depends on.
- [x] The floors still fail when the parser is made to match nothing — demonstrated with a mutation. **This is the half that matters and I ran it independently, not through the module's own test.** Forcing the gate to settle all 177 records and then running `NamedModelInReportsTests` three ways gives: intact → **passes** (which is what proves the floors read the ungated corpus, since a floor moved onto the gated set would read 0 here); field parser blinded → fails with `0 not greater than or equal to 8 : the sweep found 0 post-rule report(s) carrying the field`; resolution predicates blinded → fails with `0 not greater than or equal to 16 : only 0 tier row(s) across 168 report(s) resolve a tier`. Both floors fire, on the ungated set, with every subject gated away. Zero errors in both mutated runs, so each failed at the floor rather than by raising out of the parser.
- [x] The whole published quality block, both languages, is green — see Regressions.

**Tests:**
- Unit: ✅ 4/4 new tests exist and pass — `test_the_seam_keeps_what_it_cannot_name_and_drops_only_exact_records`, `test_a_changed_rule_module_restores_the_full_sweep`, `test_every_live_subject_the_gate_drops_was_in_the_tree_the_rule_last_swept`, `test_a_parser_matching_nothing_still_fails_a_floor_with_everything_gated`.
- Integration: ✅ `tests.test_report_content_contract` runs 157 tests `ok`; `PV-04` reddens the meta-test that owns this property.

**Edge cases:**
- ✅ A report added since the boundary is still asserted over; one older is not — the kept set is exactly the one report added since `f459517`.
- ✅ Editing the rule module restores the full sweep in the same run — all three unknown-boundary states verified above, and `PV-04` demonstrates it from the other direction (below).
- ✅ Making the parser match nothing still fails a floor, gated or not — measured directly.

**Architecture:** ✅ Change confined to `tests/test_report_content_contract.py`. The seam is three small pure functions (`rule_module_boundary`, `settled_report_paths`, `narrow_to_unsettled`) with a deliberate fail-open contract — `None` means "assert over everything" and is never an empty set, so "nothing is settled" and "the boundary is unknown" stay distinguishable, and membership is by exact record rather than by prefix. No cache, registry or persisted state was added. Both gated call sites (`NamedModelInReportsTests` and the direct-admission corpus sweep) narrow only after their floors have been asserted. One asymmetry worth naming as safe rather than as a defect: `direct_protected_admission_report_corpus` reads subtree `docs` while `settled_report_paths` defaults to `docs/impl-guides`, so a verification-shaped document outside `docs/impl-guides` is simply never settled — that errs toward more assertion, never less.

**Notes — why `PV-04` is a `mismatch` and why the result is better than the prediction.** I mutated the guard so that the two floors read the **gated** set instead of the ungated one, and predicted both `test_every_post_rule_report_names_the_model_its_tier_resolved_to` and `test_a_parser_matching_nothing_still_fails_a_floor_with_everything_gated` would redden. Only the second did. The reason is the gate's own fail-open rule: writing the mutation into `tests/test_report_content_contract.py` makes a rule-module path dirty **inside the probe worktree**, so `rule_module_boundary()` returns `None`, `settled_report_paths()` returns `None`, and the mutated line narrows nothing — the floor still sees all 177 and passes. The meta-test is what catches the defect, because it forces the gate to settle every subject before running the sweep. So the mutation was self-neutralising for the live gate and the only guard that could see it did. That is the design working in both directions at once, and it is the sharpest single piece of evidence this card produced.

---

## Holistic audit

### Consistency across cards — ✅

The three cards that share `impl-verify/SKILL.md` (IMPL-02, IMPL-03, IMPL-04) ran in wave order as
the guide required, never in parallel, and their combined effect on the file is coherent: the
grouping paragraph states one contract, the probe-table caption states the `—` rule once, and the
backgrounding bullet states the blocking wait once. No card contradicts another, no duplicated
sentence was introduced, and `start-impl/SKILL.md` states the same two rules in its own voice.
The one shared mechanism the round introduced (`assert_refused_by`) has a single home and three
consumers. The successor receipt is the only shared-state addition and it is additive by
construction — no predecessor block was touched.

### Regressions — ✅

Whole published block, both languages, run whole at HEAD with each exit code read from a file,
never from a live pipe. Node 22 (`v22.22.3`) was selected on `PATH` for both suites.

| Gate | Result | Exit |
|---|---|---|
| `python3 tools/concurrent_test_run.py` | `Ran 1676 tests in 368.4s across 37 modules (0 failed)`; 24 coverage files combined | 0 |
| `coverage report --include='references/finding_guard.py' --fail-under=91` | 92% | 0 |
| `coverage report --include='tools/*' --fail-under=83` | 89% | 0 |
| `coverage report --include='references/scratch_workspace.py' --fail-under=83` | 83% | 0 |
| `coverage report --include='references/review-cycle-phase-contract.py' --fail-under=85` | 86% | 0 |
| `finding_guard.py check --root . --base HEAD` | `ok (757 findings, 530 cards, 101 open); 723 artifacts in scope, 723 Git-visible, 0 changed since the base` | 0 |
| `tools/skill_payload_budget.py` | total 463,778 B; largest `design-prototype` 43,942 B (recorded exemption, not stale) | 0 |
| `ruff format --check .` | 163 files already formatted | 0 |
| `ruff check .` | All checks passed | 0 |
| `mypy` | no issues in 11 source files | 0 |
| `shellcheck --severity=error` | clean | 0 |
| `npm ci` | clean install | 0 |
| `npm audit` + `quality/check-npm-audit.js` | raw exit 0; policy accepted 0 advisory paths with 0 approved exceptions | 0 |
| `npm run test` | 354 pass, 0 fail, 4 skipped, 358 total, 156.3 s | 0 |
| `npm run test:coverage` | receipt `status: "passed"`, 358 tests, evidence 98,186 B | 0 |
| `npm run format:check` | all matched files use Prettier style | 0 |
| `npm run lint` | eslint `--max-warnings=0`, clean | 0 |

Baseline in the report under test was 1,670 tests and its final was 1,676; I measure 1,676 with 0
failed, so the +6 is confirmed and nothing was deleted or weakened. No card an earlier committed
report marked `verified` exists to regress — this is the first pass on this guide — and no `IV-nn`
is owed.

### Missed aspects — ✅

All seven refs in the guide's Handoff Scope are still open in `finding_guard.py open` awaiting this
verification, and none was silently dropped: `#IV-01` and `…delivery-authoring-waste.md#OP-01/02/03`
read `not verified`, and the three older recurrences behind IMPL-02
(`…cutover-and-speed.md#OP-02`, `…suite-speed-and-loop-guard.md#OP-04`,
`…memoization-expected-effect.md#OP-01`) read `verification open`. Every card cites the source
findings the guide assigned it. Nothing from the source reports was skipped: the operator answered
the scope gate `include`, and all three promoted wastes became cards. The round introduced no new
problem I could find — the full diff from `c7671cd` to HEAD is 7 files, and every one is either a
card's declared scope or the implementation report itself.

### Implementation cleanliness — ✅

No debug or WIP code, no commented-out blocks, no bare `print(`/`breakpoint(`/`pdb` in any changed
file; the only `TODO` matches are the `impl-verify` template's own checklist wording. Every commit
message names its cards and states the actual scope. No migrations. Documentation was updated where
the round's rules belong — inside the two delivery skills, at the exact places an author reads while
writing a report — and the implementation report's decision to add nothing to `CLAUDE.md` is
defensible: neither rule is a new architecture, gotcha or shared mechanism, and `CLAUDE.md` is on no
mandatory invocation path. I would nonetheless suggest two additions below, for reasons this round
produced rather than for tidiness.

### Quality metrics — ✅

One whole-suite run, not two: `tools/concurrent_test_run.py` **is** the coverage form — it runs one
process per test module, each under `coverage run --branch`, and combines the shards into the single
dataset the four `coverage report` floors then read. There is no plain form carrying a selector or
environment guard this one drops, so no substitution was made and none needs naming. `Tests passing`
is read from that same run. All four floors clear with headroom, and none is scoped to a file this
round changed, so no coverage regression is possible from this diff. Mutation score is N/A as a
scalar by the guide's own design; the four named probes are the substitute and are recorded above.

### Security & performance of new code — ✅

No new inputs, endpoints, auth surfaces or queries: the round is test, fixture and documentation
work. The one behavioural change with a security flavour is the opposite of a weakening —
`_safe_path`'s containment branch now has tests that hold it, so a future deletion of the `..`/`.git`
guard reddens four named tests instead of passing silently. Performance moved the right way and only
there: per-round asserted corpus subjects 168 → 1, with the ungated reads unchanged, and the whole
Python suite still collects and runs 1,676 tests. The gate's fail-open direction means the sweep can
only ever become *more* expensive when the boundary is unknown, never blinder.

---

## Findings (sorted by severity)

| ID | Type | Severity | Source | Location | Problem | Recommendation |
|----|------|----------|--------|----------|---------|----------------|

No target `IV-nn` was emitted. Every card met every DoD point on independent measurement, both
`mismatch` verdicts are this verifier's own prediction errors rather than defects in the
implementation, and neither probe was a green control. The one operator-facing item this round
leaves behind — `impl-verify/SKILL.md` at 9 B of headroom against the 33,000 B per-file target — is
a review decision the implementation report already raised and deliberately did not take; it
violates no card's DoD and no gate, so it is carried in Handoff rather than minted as a finding.

## Expected effects

| Finding | Observable | Read how | Value at emission |
|---|---|---|---|

No finding was emitted, so no expected effect is owed. The table is written empty rather than
omitted so that "no effects were claimed" and "nobody wrote this section" stay distinguishable.

## Recommendation

- ✅ **Implementation complete** — cumulative closure covers every target card (5 of 5 `verified`),
  no target IV is open, and all global checks in both languages are green.

## Suggested CLAUDE.md Updates

### Known Issues Updates

- RESOLVED — the assertion gap `IV-01` measured on `tests/test_review_route_plan.py` is closed: the
  containment mutation that was a green control now reddens four named tests.
- No new Known Issue to add. The `impl-verify/SKILL.md` headroom item below is an operator decision,
  not a defect.

### Pattern Clarifications

- **Gotchas** — a probe that mutates a file inside `RULE_MODULE_PATHS` neutralises the report-corpus
  gate it is trying to test, because dirtying a rule-module path makes `rule_module_boundary()`
  return `None` and the sweep fails open. A prediction naming the gated guard is therefore wrong by
  construction; the guard that can see such a defect is
  `test_a_parser_matching_nothing_still_fails_a_floor_with_everything_gated`, which forces the gate
  to settle every subject first. Measured here as `PV-04`.
- **Gotchas** — a mutation that removes text from a `delivery` mandatory-path file reddens *four*
  context-cost tests, not the one or two an author expects: the live maximum is read by the family
  remeasure, the successor receipt's `current_measured_max_bytes`, the delta arithmetic and the
  ceiling pin. Predict the family, not the assertion. Measured here as `PV-03`.

### New Patterns to Document

- **Successor context receipt** — when a mandatory-path edit moves a family maximum, add a new
  `*_CONTEXT_REMEASUREMENT_HISTORY` constant plus its canonical renderer and mutation coverage, and
  move `require_live_maximum=True` onto it; never edit the predecessor block. Verified byte-exactly
  this round for `green_control_remeasurement` against `B0`/`B2`/`B5`/`CUTOVER`.

These are suggestions only. This verification commits its own report and nothing else, so
`CLAUDE.md` is unchanged here.

## Suggested Memory Updates

- Verification preference confirmed: blocking waits (`until … grep -q … DONE`) instead of log polls
  cut this run's log-reading share to 17.2% from the 65% measured on the previous verifier of the
  same guide family. Worth keeping as the default shape for any multi-minute gate.

## Handoff
- Source: `docs/impl-guides/operator-findings-20260825-0016-cutover-and-speed-iv-guide-20260825-1006.md`, `docs/impl-guides/operator-findings-20260825-0016-cutover-and-speed-iv-guide-20260825-1006-impl-report-20260825-1244.md`, `none`
- Scope: `docs/impl-guides/operator-findings-20260825-0016-cutover-and-speed-iv-guide-20260825-1006.md#IMPL-01`, `docs/impl-guides/operator-findings-20260825-0016-cutover-and-speed-iv-guide-20260825-1006.md#IMPL-02`, `docs/impl-guides/operator-findings-20260825-0016-cutover-and-speed-iv-guide-20260825-1006.md#IMPL-03`, `docs/impl-guides/operator-findings-20260825-0016-cutover-and-speed-iv-guide-20260825-1006.md#IMPL-04`, `docs/impl-guides/operator-findings-20260825-0016-cutover-and-speed-iv-guide-20260825-1006.md#IMPL-05`
- State: `verified`
- Evidence: `0de35edb7d403d1ffef946f187a6f6b6dfec8e5f`; `python3 tools/concurrent_test_run.py` → `Ran 1676 tests in 368.4s across 37 modules (0 failed)`, four coverage floors green, Node 22 block green (358 tests, 354 pass, 0 fail, 4 skipped); the strongest independent test is the `IV-01` re-measurement `python3 /Users/botmateusz/workspaces/claude/claude-skills/references/scratch_workspace.py run-probes --repo /Users/botmateusz/workspaces/claude/claude-skills --ref 0de35edb7d403d1ffef946f187a6f6b6dfec8e5f --owner verifier:a460aec6bc514d967 --spec verify-grouped-probe.json --spec verify-singleton-probes.json --max-live-owners 1 --max-managed-bytes 2000000000 --min-free-bytes 2000000000 --json`, whose emission green control now reddens four named tests. Operator decision owed and not taken here: `impl-verify/SKILL.md` sits at 32,991 B, 9 B under the 33,000 B per-file target, so the next byte added to it fails `tools/skill_payload_budget.py`; the choice between a further in-file trim and a reviewed `TARGET_EXEMPTIONS` entry is a review decision
- Next: `none`
