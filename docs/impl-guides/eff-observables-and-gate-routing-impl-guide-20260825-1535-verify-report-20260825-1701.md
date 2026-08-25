# Implementation Verification Report

**Delivery round:** 3 of 5
**Source:** `docs/impl-guides/eff-observables-and-gate-routing-impl-guide-20260825-1535.md`, `docs/impl-guides/eff-observables-and-gate-routing-impl-guide-20260825-1535-impl-report-20260825-1609.md`, `none`

## Verification moment
- **Date:** 2026-08-25 17:01:36
- **Branch:** main
- **Commit:** `882508dab416c43ccc76686bfa3bd348bf3d8357` — docs: record the EFF repair round [IMPL-01..IMPL-04]
- **Impl guide:** `docs/impl-guides/eff-observables-and-gate-routing-impl-guide-20260825-1535.md`
- **Implementation report:** `docs/impl-guides/eff-observables-and-gate-routing-impl-guide-20260825-1535-impl-report-20260825-1609.md`
- **Goal doc:** `docs/impl-guides/operator-findings-20260825-0016-cutover-and-speed-impl-guide-20260825-0026-goal.md`
- **First guide:** `docs/impl-guides/operator-findings-20260825-0016-cutover-and-speed-impl-guide-20260825-0026.md`
- **Parent cycle:** `docs/impl-guides/review-cycle-delivery-20260825-0023.md`
- **Severity floor:** medium
- **Start profile:** promoted
- **Previous verification-chain head:** none
- **Attempted cards:** `docs/impl-guides/eff-observables-and-gate-routing-impl-guide-20260825-1535.md#IMPL-01`, `docs/impl-guides/eff-observables-and-gate-routing-impl-guide-20260825-1535.md#IMPL-02`, `docs/impl-guides/eff-observables-and-gate-routing-impl-guide-20260825-1535.md#IMPL-03`, `docs/impl-guides/eff-observables-and-gate-routing-impl-guide-20260825-1535.md#IMPL-04`
- **Source reports:** `docs/audits/outcome-review-operator-findings-20260825-0016-cutover-and-speed-20260825-1400.md`, `docs/audits/outcome-review-operator-findings-20260825-0957-delivery-authoring-waste-20260825-1418.md`, `docs/audits/operator-findings-20260825-0016-cutover-and-speed.md`, `docs/audits/operator-findings-20260825-0957-delivery-authoring-waste.md`
- **Reviewer:** Claude (impl-verify skill)
- **Toolkit version:** 10.0.0
- **Reasoning tier applied:** independent verification / final — the `standard/promoted` floor raised to the strongest judged rung: model `claude-opus-5`, effort `xhigh`, both read from this run's own harness launch record (`agent-ac292891e7e96ba6d.jsonl`, first assistant record at `2026-08-25T14:29:19.661Z`) rather than asserted, and never `economy`. The strongest final implementing rung in the report under test is `claude-opus-5` / `xhigh` (its two `high` cards IMPL-01 and IMPL-02); this verification matches it and exceeds the `medium` rung its two `standard`/`promoted` cards used.
- **Protected admission:** `resolved_model=claude-opus-5`, `resolved_effort=xhigh`, `expected_base=882508dab416c43ccc76686bfa3bd348bf3d8357`, `no_history_run_id=ac292891e7e96ba6d`, `execution_owner=execution:ac292891e7e96ba6d`, `verdict_owner=verdict:ac292891e7e96ba6d`
- **Admitted writer set — one row, not four, and which reading I took:** three implementation sub-agents ran concurrently over four cards, each committing its own card (`db974b2`, `2c643c0`, `46b6fe9`, `04e8387`), and the orchestrating session then integrated and authored the report commit at HEAD. The contract requires every admitted writer row's `final_head` to equal the receipt's `expected_base` **and** this verifier's admitted HEAD. Each sub-agent finished at its own earlier card commit, so none of the three can carry `final_head = 882508da…` without that cell being invented, and the contract forbids fabricating equal values. **The reading I took is the single terminal writer that actually produced the admitted head** — the orchestrating session — which is the same reading the two previous verifiers of this cycle recorded; the three sub-agents stay recorded in the implementation report's own `## Card results` and `Agent bases` envelope, which is where a per-agent head belongs. `joined_at` was read from that session's own transcript by me, not copied from my brief: `fbdceea4-0b80-457d-b64b-fb9988ee5328.jsonl` carries an assistant record `f560a16a` at harness timestamp `2026-08-25T14:29:10.814Z`, strictly before this admission's `2026-08-25T14:29:17.506Z`, which is my own transcript's first record.
- **Routing receipt:** source `docs/impl-guides/eff-observables-and-gate-routing-impl-guide-20260825-1535.md` plus the four `EFF-nn` refs in its Handoff Scope; open set `98 / 761` at admission, re-derived here by `finding_guard.py check` (`761 findings, 534 cards, 98 open`). Route: fresh no-history sub-agent verification, authority `final`, capability `independent verification`, rung `claude-opus-5`/`xhigh`. Expected base `882508dab416c43ccc76686bfa3bd348bf3d8357`; started HEAD identical and `git status --porcelain` empty, so the clean-ancestor fast-forward arm of the recovery contract was never reached. Workspace: the primary checkout for read-only measurement, one managed detached worktree per mutation batch. Execution owner `execution:ac292891e7e96ba6d` and verdict owner `verdict:ac292891e7e96ba6d` are the same fresh protected verifier, which the direct-admission route permits; neither is a writer. No fallback and no escalation fired.
- **Cost vector:** tokens — runtime-reported for this run and read from its own transcript: input 286, cache-creation 1,038,177, cache-read 22,445,813, output 51,779. Money `unavailable` to this session; never estimated. Wall clock — admission `2026-08-25T14:29:17.506Z`; published Python suite 1,319.7 s serial under coverage; four coverage floors, `finding_guard`, budget, ruff format, ruff check, mypy and shellcheck a further ~120 s; Node 22 block ~370 s; two managed probe batches 93.4 s and 116.9 s; whole verification ≈ 32 min. **Every timing on this host is contended** (`uptime` recorded beside each reading): unrelated load ran the 1-minute average from 9.1 to 223.8 during this verification, so no wall clock here is a quiet measurement and none is offered as one — the contention-independent readings are the counts, exit codes and set differences below. Coordination — 0 sub-agent launches, 0 handoffs, 0 retries, 2 managed probe batches under 1 live owner each, 0 refusals, 85 local `tool_use` records of which 14 (16.5%) read a `*.log`. **Prompt/context bytes** of every family, live-derived at this commit with the CLAUDE.md budget one-liner: `delivery` **122,274 B** (ceiling 137,000 B, headroom 14,726 B), `review` **110,112 B** (124,000 B), `experience` **124,221 B** (144,000 B), `memory` **75,523 B** (85,000 B), `design` **51,416 B** (57,000 B). All five match their recorded fixture maximum byte-exactly. This verification changes no mandatory invocation path, so its own delta is 0 B.
- **Managed-probe capacity evidence:** two batches, each with limits `max_live_owners` 1, `max_managed_bytes` 2,000,000,000, `min_free_bytes` 2,000,000,000. Conservative estimate 23,666,688 allocated / 20,919,241 logical bytes (batch 1) and 23,666,688 / 20,918,195 (batch 2) by "git ls-tree blob sizes rounded to filesystem allocation unit 4096, plus directory/.git overhead"; 0 declared checkout filters neutralized, sparse checkout disabled, 0 submodule entries, 0 LFS bytes. Free bytes 4,048,736,256 → 4,021,551,104 (batch 1) and 3,876,593,664 → 3,843,944,448 (batch 2); managed allocated 0 → 23,158,784 while live and 0 after closeout in both. Both admitted with `admitted: true` and `refusal_reason: null`; live-owner concurrency never exceeded 1; no refusal.
- **Managed-probe owner closeout:** `verifier:ac292891e7e96ba6d` closed `{"clean": true, "lease_absent": true, "path_absent": true, "proof_error": null, "registration_absent": true}` after each batch. Batch 1: `restorations_verified` 4 of 4, `reset_failures` 0, `specs_planned`/`specs_started` 1 and `specs_skipped` 0, `command_actions` 8 of 8 known, `children_without_validated_evidence` 0, `grouped_fail_stop` false. Batch 2: `restorations_verified` 2 of 2, `reset_failures` 0, `command_actions` 4 of 4 known, same zero fields.
- **Source-integrity evidence:** measured before the first batch and after the last and identical on every coordinate: HEAD `882508dab416c43ccc76686bfa3bd348bf3d8357`, `head_tree == index_tree == eb64e12eb137cc545e25a89665bb970b5f81a3a5`, tracked bytes 20,916,238, index entries 1,061, refs 65, local Git config lines 12, `impl-save/*` tags 0, `worktree-wf_*` branches 0, worktrees beyond the primary checkout 2. The only untracked paths at any point were the two probe specs this verification authored (`verify-r3-probes.json`, `verify-r3-probes-2.json`), both removed before this report; `git status --porcelain` is empty afterwards. The two extra worktrees (`/private/tmp/claude-skills-o0.IL9qKY`, `…-mutation-evidence-1011`) are pre-existing and foreign to this round; neither was created, modified nor removed here. No shared Git administration was touched.
- **Final post-join global audit:** `python3 /Users/botmateusz/workspaces/claude/claude-skills/references/scratch_workspace.py audit --repo /Users/botmateusz/workspaces/claude/claude-skills --assert-clean --json` — exit 0, `managed_path_count` 0, `managed_registered_count` 0, `allocated_bytes` 0, `logical_bytes` 0, and empty `violations`, `registry_path_divergence`, `duplicate_owners`, `private_object_stores`, `common_directories`, `rows`.

## Protected independent admission

```json
{"admission_started_at":"2026-08-25T14:29:17.506Z","admitted_writer_rows":[{"final_head":"882508dab416c43ccc76686bfa3bd348bf3d8357","joined_at":"2026-08-25T14:29:10.814Z","owner":"session:fbdceea4-0b80-457d-b64b-fb9988ee5328","terminal_state":"complete","workspace_closeout":"clean"}],"direct_launch_receipt":{"accepted_effort":"xhigh","accepted_model":"claude-opus-5","admitted_writer_owners":["session:fbdceea4-0b80-457d-b64b-fb9988ee5328"],"execution_owner":"execution:ac292891e7e96ba6d","expected_base":"882508dab416c43ccc76686bfa3bd348bf3d8357","issued_at":"2026-08-25T14:29:17.506Z","no_history_run_id":"ac292891e7e96ba6d","verdict_owner":"verdict:ac292891e7e96ba6d"},"schema":"direct-protected-admission-v1","verifier_resolved_effort":"xhigh","verifier_resolved_model":"claude-opus-5"}
```

## Dashboard

| Metric | Value |
|--------|-------|
| Total cards | 4 |
| ✅ Implemented | 4 (100%) |
| ⚠️ Partial | 0 (0%) |
| ❌ Not implemented | 0 (0%) |
| 🔀 Differently than plan | 0 |
| 🗑️ No longer needed | 0 |
| Total DoD points | 20 |
| DoD points met | 20 (100%) |
| Tests required | 8 |
| Tests existing | 8 (100%) — the unit and integration scenario named by each of the four cards, all re-run here |
| Tests passing | Python 1,729 / 1,729 (`Ran 1729 tests in 1319.737s`, `OK`, exit 0); Node 354 / 358 (0 failed, 4 skipped) |
| Falsifiability samples recorded | 4 of 4 walked cards |
| Branch coverage (changed files) | `tools/git_spawn_census.py` 98% branch — the only changed file any published floor includes. The four published floors were measured whole on the delivered tree from one combined dataset and all exit 0: `references/finding_guard.py` 92% (floor 91), `tools/*` 89% (83), `references/scratch_workspace.py` 83% (83), `references/review-cycle-phase-contract.py` 86% (85) |
| Mutation score (changed files) | N/A as a scalar — six named managed probes below, 4 `match` and 2 `mismatch`, no declared green control |
| New findings (holistic audit) | 0 |

## Completion score: 100%

Calculate: (4 * 1.0 + 0 * 0.5) / (4 - 0) * 100 = 100%

---

## Card verification

| Card | Outcome | Evidence |
|------|---------|----------|
| `docs/impl-guides/eff-observables-and-gate-routing-impl-guide-20260825-1535.md#IMPL-01` | verified | `db974b267d93b800ce418713666e32e4f4a6fa2c`; `review-cycle/SKILL.md` names `stall`, `bound` and `gate` as `BLOCKED` terminal states and `floor met` as the exempt one, beside the table; `PV-01` reverting that clause to its implication-only predecessor reddens the new contract test and nothing else; the test derives both groups from the terminator table's own cells, which I re-read in source rather than trusting; file 32,972 B with 28 B of margin, budget exit 0, and no family ceiling moved |
| `docs/impl-guides/eff-observables-and-gate-routing-impl-guide-20260825-1535.md#IMPL-02` | verified | `2c643c05525940acfc0b1c0c11e8436ec92a9825`; `python3 tools/git_spawn_census.py` re-run here reports **672 git processes / 38 tests**, exit 0, within the 1,000 target — the emission's units with the test count beside it. I attacked the "cannot report a zero it should refuse" claim directly: all four refusal paths exit **2** with `measured: false`, including two I constructed myself outside the repository tree; `PV-06` blinding the unloadable-module guard reddens two named tests; census branch coverage 98% |
| `docs/impl-guides/eff-observables-and-gate-routing-impl-guide-20260825-1535.md#IMPL-03` | verified | `46b6fe9da44243bd49890b66e0bd4c5725e3cc44`; the published command run verbatim prints ``0 of 7 post-boundary `Cost vector` carrier(s) state no prompt/context byte number``, exit 0. I re-demonstrated all three predicate properties in-process: `**Prompt/context bytes**` and `prompt/context byte` both pass, a table-cell quotation carries no field and is not a subject, and a bullet naming the dimension without a number is a defect. `PV-03` dropping `re.IGNORECASE` reddens the reading test, so case-insensitivity is load-bearing rather than incidental |
| `docs/impl-guides/eff-observables-and-gate-routing-impl-guide-20260825-1535.md#IMPL-04` | verified | `04e83873803d6e0ca16917339bde42455d2c994d`; two readings, never one — gated `1 of 170 … (boundary 04e8387)` and, separately, `ungated post-rule corpus: 179 report(s), 170 field carrier(s) (floor 8: holds), 166 resolving tier row(s) (floor 16: holds)`. I blinded both parsers myself in-process: the field parser breaches **both** floors and the resolution predicates breach `floor 16`, while the gated reading falls to `0 of …` in each case — the alarm the second row exists to keep visible. `PV-05` deleting the floors from that row reddens three tests |

## Verification chain

- Report under test: `docs/impl-guides/eff-observables-and-gate-routing-impl-guide-20260825-1535-impl-report-20260825-1609.md`
- Previous verification-chain head: `none`
- New head: `docs/impl-guides/eff-observables-and-gate-routing-impl-guide-20260825-1535-verify-report-20260825-1701.md`
- Attempted set: `docs/impl-guides/eff-observables-and-gate-routing-impl-guide-20260825-1535.md#IMPL-01`, `docs/impl-guides/eff-observables-and-gate-routing-impl-guide-20260825-1535.md#IMPL-02`, `docs/impl-guides/eff-observables-and-gate-routing-impl-guide-20260825-1535.md#IMPL-03`, `docs/impl-guides/eff-observables-and-gate-routing-impl-guide-20260825-1535.md#IMPL-04`
- Re-measured set: the whole attempted set. This is the first pass on this guide, so no previously `verified` card exists and the scope-change clause adds nothing; every guide card is walked and none abstains.
- Cumulative verified set: all four cards above; no earlier closure exists to fold over and none is subtracted.

---

## Probe results

| Probe | Card | Target | Payload (old → new) | Command | Verdict | Reddened (set difference) |
|-------|------|--------|----------------------|---------|---------|---------------------------|
| `PV-01` | `docs/impl-guides/eff-observables-and-gate-routing-impl-guide-20260825-1535.md#IMPL-01` | `review-cycle/SKILL.md` | `probe-payload:v1:eyJhZnRlciI6IiIsImJlZm9yZSI6IiIsIm5ldyI6IkEgdGVybWluYWwgYEJMT0NLRURgIGFsc28gZW5kcyB0aGUgZHJpdmVuIHR1cm4gYnkgKipwcm9kdWNpbmcgdGhlIGBndWlkZS1tZWAgd2Fsa3Rocm91Z2ggaW4gdGhlXG5yZXBseSoqOiB0aGUgZXhhY3QgcXVlc3Rpb24sIHdoeSBpdCBjYW5ub3QgYmUgYW5zd2VyZWQgd2l0aG91dCB0aGUgb3BlcmF0b3IsIG9uZSByb3cgcGVyIG9wdGlvbiB3aXRoXG53aGF0IGl0IGNvc3RzLiIsIm9sZCI6IioqYHN0YWxsYCwgYGJvdW5kYCBhbmQgYGdhdGVgIGFyZSBlYWNoIGEgYEJMT0NLRURgIHRlcm1pbmFsIHN0YXRlOyBvbmx5IGBmbG9vciBtZXRgIGlzIG5vdCoqLCBhbmRcbmVhY2ggb2YgdGhlIHRocmVlIGVuZHMgdGhlIGRyaXZlbiB0dXJuIGJ5ICoqcHJvZHVjaW5nIHRoZSBgZ3VpZGUtbWVgIHdhbGt0aHJvdWdoIGluIHRoZSByZXBseSoqOiB0aGVcbmV4YWN0IHF1ZXN0aW9uLCB3aHkgaXQgY2Fubm90IGJlIGFuc3dlcmVkIHdpdGhvdXQgdGhlIG9wZXJhdG9yLCBvbmUgcm93IHBlciBvcHRpb24gd2l0aCB3aGF0IGl0XG5jb3N0cy4iLCJ0YXJnZXQiOiJyZXZpZXctY3ljbGUvU0tJTEwubWQifQ` | `python3 /Users/botmateusz/workspaces/claude/claude-skills/references/scratch_workspace.py run-probes --repo /Users/botmateusz/workspaces/claude/claude-skills --ref 882508dab416c43ccc76686bfa3bd348bf3d8357 --owner verifier:ac292891e7e96ba6d --spec verify-r3-probes.json --max-live-owners 1 --max-managed-bytes 2000000000 --min-free-bytes 2000000000 --json` | match | `test_every_blocked_terminator_is_named_as_one_beside_the_table` |
| `PV-02` | `docs/impl-guides/eff-observables-and-gate-routing-impl-guide-20260825-1535.md#IMPL-02` | `tools/git_spawn_census.py` | `probe-payload:v1:eyJhZnRlciI6IiIsImJlZm9yZSI6IiIsIm5ldyI6IiAgICBpZiBGYWxzZTpcbiIsIm9sZCI6IiAgICBpZiBsb2FkZXIuZXJyb3JzOlxuIiwidGFyZ2V0IjoidG9vbHMvZ2l0X3NwYXduX2NlbnN1cy5weSJ9` | `python3 /Users/botmateusz/workspaces/claude/claude-skills/references/scratch_workspace.py run-probes --repo /Users/botmateusz/workspaces/claude/claude-skills --ref 882508dab416c43ccc76686bfa3bd348bf3d8357 --owner verifier:ac292891e7e96ba6d --spec verify-r3-probes.json --max-live-owners 1 --max-managed-bytes 2000000000 --min-free-bytes 2000000000 --json` | mismatch | `test_an_unloadable_module_raises_rather_than_reporting_zero`, `test_json_mode_reports_an_unmeasured_run_as_measured_false` |
| `PV-03` | `docs/impl-guides/eff-observables-and-gate-routing-impl-guide-20260825-1535.md#IMPL-03` | `tests/test_report_content_contract.py` | `probe-payload:v1:eyJhZnRlciI6IiIsImJlZm9yZSI6IiIsIm5ldyI6IlBST01QVF9DT05URVhUX0RJTUVOU0lPTiA9IHJlLmNvbXBpbGUoclwicHJvbXB0XFxzKi9cXHMqY29udGV4dFxccytieXRlcz9cIilcbiIsIm9sZCI6IlBST01QVF9DT05URVhUX0RJTUVOU0lPTiA9IHJlLmNvbXBpbGUoclwicHJvbXB0XFxzKi9cXHMqY29udGV4dFxccytieXRlcz9cIiwgcmUuSUdOT1JFQ0FTRSlcbiIsInRhcmdldCI6InRlc3RzL3Rlc3RfcmVwb3J0X2NvbnRlbnRfY29udHJhY3QucHkifQ` | `python3 /Users/botmateusz/workspaces/claude/claude-skills/references/scratch_workspace.py run-probes --repo /Users/botmateusz/workspaces/claude/claude-skills --ref 882508dab416c43ccc76686bfa3bd348bf3d8357 --owner verifier:ac292891e7e96ba6d --spec verify-r3-probes.json --max-live-owners 1 --max-managed-bytes 2000000000 --min-free-bytes 2000000000 --json` | match | `test_the_reading_finds_no_defective_carrier_on_the_current_tree` |
| `PV-04` | `docs/impl-guides/eff-observables-and-gate-routing-impl-guide-20260825-1535.md#IMPL-04` | `tests/test_report_content_contract.py` | `probe-payload:v1:eyJhZnRlciI6IiIsImJlZm9yZSI6IiIsIm5ldyI6IiAgICBwb3N0ID0gbmFycm93X3RvX3Vuc2V0dGxlZChyZXBvcnRzLnBvc3QsIHNldHRsZWRfcmVwb3J0X3BhdGhzKHJvb3Q9cm9vdCkpXG4gICAgcm93cyA9IHN1bShsZW4ocm93c19yZXNvbHZpbmdfYV90aWVyKGNhcnJpZWQpKSBmb3IgX3JlY29yZCwgY2FycmllZCBpbiBwb3N0KVxuIiwib2xkIjoiICAgIHBvc3QgPSByZXBvcnRzLnBvc3RcbiAgICByb3dzID0gc3VtKGxlbihyb3dzX3Jlc29sdmluZ19hX3RpZXIoY2FycmllZCkpIGZvciBfcmVjb3JkLCBjYXJyaWVkIGluIHBvc3QpXG4iLCJ0YXJnZXQiOiJ0ZXN0cy90ZXN0X3JlcG9ydF9jb250ZW50X2NvbnRyYWN0LnB5In0` | `python3 /Users/botmateusz/workspaces/claude/claude-skills/references/scratch_workspace.py run-probes --repo /Users/botmateusz/workspaces/claude/claude-skills --ref 882508dab416c43ccc76686bfa3bd348bf3d8357 --owner verifier:ac292891e7e96ba6d --spec verify-r3-probes.json --max-live-owners 1 --max-managed-bytes 2000000000 --min-free-bytes 2000000000 --json` | mismatch | — |
| `PV-05` | `docs/impl-guides/eff-observables-and-gate-routing-impl-guide-20260825-1535.md#IMPL-04` | `tests/test_report_content_contract.py` | `probe-payload:v1:eyJhZnRlciI6IiIsImJlZm9yZSI6IiIsIm5ldyI6IiAgICByZXR1cm4gKFxuICAgICAgICBmXCJ1bmdhdGVkIHBvc3QtcnVsZSBjb3JwdXM6IHtyZXBvcnRzLnBvc3RfcmVwb3J0c30gcmVwb3J0KHMpLCB7bGVuKHBvc3QpfSBcIlxuICAgICAgICBmXCJmaWVsZCBjYXJyaWVyKHMpLCB7cm93c30gXCJcbiAgICAgICAgZlwicmVzb2x2aW5nIHRpZXIgcm93KHMpXCJcbiAgICApXG4iLCJvbGQiOiIgICAgcmV0dXJuIChcbiAgICAgICAgZlwidW5nYXRlZCBwb3N0LXJ1bGUgY29ycHVzOiB7cmVwb3J0cy5wb3N0X3JlcG9ydHN9IHJlcG9ydChzKSwge2xlbihwb3N0KX0gXCJcbiAgICAgICAgZlwiZmllbGQgY2FycmllcihzKSAoe2FnYWluc3QobGVuKHBvc3QpLCBQT1NUX1JVTEVfUkVQT1JUX0ZMT09SKX0pLCB7cm93c30gXCJcbiAgICAgICAgZlwicmVzb2x2aW5nIHRpZXIgcm93KHMpICh7YWdhaW5zdChyb3dzLCBQT1NUX1JVTEVfVElFUl9ST1dfRkxPT1IpfSlcIlxuICAgIClcbiIsInRhcmdldCI6InRlc3RzL3Rlc3RfcmVwb3J0X2NvbnRlbnRfY29udHJhY3QucHkifQ` | `python3 /Users/botmateusz/workspaces/claude/claude-skills/references/scratch_workspace.py run-probes --repo /Users/botmateusz/workspaces/claude/claude-skills --ref 882508dab416c43ccc76686bfa3bd348bf3d8357 --owner verifier:ac292891e7e96ba6d --spec verify-r3-probes-2.json --max-live-owners 1 --max-managed-bytes 2000000000 --min-free-bytes 2000000000 --json` | match | `test_a_blinded_parser_still_breaches_a_floor_with_every_subject_gated`, `test_the_floor_reading_reports_the_ungated_counts_and_both_floors`, `test_the_two_readings_are_two_values_and_are_never_collapsed` |
| `PV-06` | `docs/impl-guides/eff-observables-and-gate-routing-impl-guide-20260825-1535.md#IMPL-02` | `tools/git_spawn_census.py` | `probe-payload:v1:eyJhZnRlciI6IiIsImJlZm9yZSI6IiIsIm5ldyI6IiAgICBpZiBGYWxzZTpcbiIsIm9sZCI6IiAgICBpZiBsb2FkZXIuZXJyb3JzOlxuIiwidGFyZ2V0IjoidG9vbHMvZ2l0X3NwYXduX2NlbnN1cy5weSJ9` | `python3 /Users/botmateusz/workspaces/claude/claude-skills/references/scratch_workspace.py run-probes --repo /Users/botmateusz/workspaces/claude/claude-skills --ref 882508dab416c43ccc76686bfa3bd348bf3d8357 --owner verifier:ac292891e7e96ba6d --spec verify-r3-probes-2.json --max-live-owners 1 --max-managed-bytes 2000000000 --min-free-bytes 2000000000 --json` | match | `test_an_unloadable_module_raises_rather_than_reporting_zero`, `test_json_mode_reports_an_unmeasured_run_as_measured_false` |

Staged inputs at probe time: none — all six probes ran against the committed tree at
`882508dab416c43ccc76686bfa3bd348bf3d8357` with an empty index diff, and the only untracked paths
were the two spec files this report names, both since removed. This report itself was written and
staged **after** the last probe, so no probe measured a tree containing it.

**Neither `mismatch` is a defect of the implementation, and `PV-04` is the more interesting of the
two.** `PV-02` was an incomplete prediction by me: blinding the census's unloadable-module guard
reddens a second test as well, because the JSON entry point asserts `measured: false` on the same
path. `PV-06` re-ran the identical payload with the widened predicted set and matched — the
documented `PROBE-B2` shape, widen the prediction rather than narrow the command.

`PV-04` reddened **nothing**, and the reason is a property worth recording rather than a dead
assertion. `rule_module_boundary()` fails **open** whenever any of `RULE_MODULE_PATHS` —
`tests/test_report_content_contract.py`, `tests/contract_support.py`,
`references/finding_guard.py` — differs from `HEAD` in the index or work tree. A mutation probe on
that module *is* such a difference, so inside the probe `settled_report_paths()` returns `None`,
`narrow_to_unsettled` keeps every subject, and my mutation — swapping the ungated corpus for the
gated one — became a literal no-op. **A revert probe can therefore never falsify a
gate-*dependent* assertion in this module**, and any future verifier reaching for one should expect
an empty set that means "neutralised", not "unfalsifiable". `PV-05` is the gate-*independent*
mutation that does falsify the same card's property, and it reddens three tests. The row is
recorded rather than deleted because a probe that measured nothing and a probe nobody ran read
identically otherwise.

## Falsifiability samples

| Card | `A` | Sampled | Mutation (old → new) | Reddened (set difference) | Restored |
|------|-----|---------|----------------------|---------------------------|----------|
| `docs/impl-guides/eff-observables-and-gate-routing-impl-guide-20260825-1535.md#IMPL-01` | 8 | 3 — `S=ceil(sqrt(8))=3`; in `test_every_blocked_terminator_is_named_as_one_beside_the_table`: `assertEqual(len(stating), 1)` (exactly one clause beside the table states which terminators are terminal states), the per-name ``assertIn(f"`{name}`", claim)`` over the `blocked` set derived from the table's own last cell, and the `assertIn(element, obligation)` pair over `guide-me/SKILL.md` and `ledger` | `PV-01`: `review-cycle/SKILL.md` — replace the new bolded clause with its implication-only predecessor, leaving every element the older sibling test reads intact | `test_every_blocked_terminator_is_named_as_one_beside_the_table` | byte-identical (`restore_verified: true`, batch `restorations_verified` 4/4, `reset_failures` 0) |
| `docs/impl-guides/eff-observables-and-gate-routing-impl-guide-20260825-1535.md#IMPL-02` | 90 | 10 — `S=ceil(sqrt(90))=10`; `assertIn("could not load", message)` and `assertIn("no count to report", message)` in `test_an_unloadable_module_raises_rather_than_reporting_zero`, plus the refusal assertions of `test_a_module_collecting_no_tests_raises_rather_than_reporting_zero`, `test_a_failing_run_raises_rather_than_reporting_its_partial_count`, `test_a_window_in_which_nothing_spawned_raises_rather_than_reporting_zero`, `test_a_counter_that_observes_nothing_raises_rather_than_counting`, `test_the_canary_is_excluded_from_the_reported_count`, `test_the_test_count_is_reported_beside_the_process_count`, `test_an_unmeasured_run_exits_two_and_prints_nothing_to_stdout` and `test_json_mode_reports_an_unmeasured_run_as_measured_false` | `PV-06` (payload identical to `PV-02`, prediction widened): `tools/git_spawn_census.py` — `    if loader.errors:` → `    if False:` | `test_an_unloadable_module_raises_rather_than_reporting_zero`, `test_json_mode_reports_an_unmeasured_run_as_measured_false` | byte-identical (`restore_verified: true`, batch 2 `restorations_verified` 2/2, `reset_failures` 0) |
| `docs/impl-guides/eff-observables-and-gate-routing-impl-guide-20260825-1535.md#IMPL-03` | 6 | 3 — `S=ceil(sqrt(6))=3`; `assertRegex(reading, r"^0 of [1-9]\d* post-boundary ")` in `test_the_reading_finds_no_defective_carrier_on_the_current_tree`, `assertTrue(reading.startswith("unavailable"))` in `test_an_underivable_corpus_reads_unavailable_and_never_zero`, and `assertEqual(completed.stdout.strip(), cost_vector_reading())` in `test_the_documented_command_prints_exactly_what_the_reading_returns` | `PV-03`: `tests/test_report_content_contract.py` — drop `re.IGNORECASE` from `PROMPT_CONTEXT_DIMENSION`, so the shipped capitalised label stops matching | `test_the_reading_finds_no_defective_carrier_on_the_current_tree` | byte-identical (`restore_verified: true`) |
| `docs/impl-guides/eff-observables-and-gate-routing-impl-guide-20260825-1535.md#IMPL-04` | 14 | 4 — `S=ceil(sqrt(14))=4`; the `startswith(f"{len(unsettled)} of {len(reports.post)} …")` assertion in `test_the_gated_reading_reports_the_set_the_assertion_narrows_to`, `assertIn(f"floor {POST_RULE_REPORT_FLOOR}", reading)` in `test_the_floor_reading_reports_the_ungated_counts_and_both_floors`, `assertNotIn("floor", gated)` in `test_the_two_readings_are_two_values_and_are_never_collapsed`, and `assertIn(f"floor {POST_RULE_REPORT_FLOOR}: BREACHED", floors)` in `test_a_blinded_parser_still_breaches_a_floor_with_every_subject_gated` | `PV-05`: `tests/test_report_content_contract.py` — delete both `against(...)` floor clauses from `post_rule_floor_reading`'s return, collapsing the alarm row into bare counts. (`PV-04`, the gate-dependent mutation attempted first, was neutralised by the module's own fail-open boundary and is recorded above.) | `test_a_blinded_parser_still_breaches_a_floor_with_every_subject_gated`, `test_the_floor_reading_reports_the_ungated_counts_and_both_floors`, `test_the_two_readings_are_two_values_and_are_never_collapsed` | byte-identical (`restore_verified: true`) |

---

## Per-card verification

### IMPL-1 — A gate terminator is a BLOCKED terminal state, and says so ✅

**Status:** `review-cycle/SKILL.md` now states in so many words which three terminators are `BLOCKED` terminal states and which one is not, and a contract test that derives both groups from the terminator table's own cells holds it.

**DoD checklist:**
- [x] States that `stall`, `bound` and `gate` are each a `BLOCKED` terminal state owing the walkthrough and the `guide-me` path — `review-cycle/SKILL.md`, the paragraph immediately after `### The four terminators, each ending in a report`: "**`stall`, `bound` and `gate` are each a `BLOCKED` terminal state; only `floor met` is not**", followed by the walkthrough obligation and "naming `guide-me/SKILL.md` by path"
- [x] A contract test asserts it and reddens when the statement is removed — `tests/test_skill_behaviour.py`, `TerminalBlockOperatorRoutingTests.test_every_blocked_terminator_is_named_as_one_beside_the_table`; `PV-01` measures the redden
- [x] `review-cycle/SKILL.md` at or below 33,000 B and `tools/skill_payload_budget.py` exits 0 — 32,972 B, 28 B of margin; budget exit 0 with `review-cycle … ok`
- [x] No family ceiling rises; the recorded maximum matches a live remeasure byte-exactly — all five families re-derived live: `delivery` 122,274, `review` 110,112, `experience` 124,221, `memory` 75,523, `design` 51,416, each equal to its fixture `measured_max_bytes`; ceilings unchanged at 137,000 / 124,000 / 144,000 / 85,000 / 57,000
- [x] The whole published quality block, both languages, is green — recorded under Holistic audit

**Tests:**
- Unit: ✅ 1/1 — `test_every_blocked_terminator_is_named_as_one_beside_the_table` passes on the amended file and reddens under `PV-01`
- Integration: ✅ `tools/skill_payload_budget.py` exit 0; the mandatory-path derivation for `review-cycle/SKILL.md` reads `(23785, 'delivery')`, i.e. headroom rather than a breach

**Edge cases:**
- ✅ Removing the statement reddens the new contract test — `PV-01`, measured, exactly one test in the class
- ✅ `floor met` is not covered and the text says which three are — the test's `exempt` set is derived from rows whose last cell lacks `BLOCKED`, and it requires a clause naming `floor met` *with* a negation rather than letting the reader subtract. I re-read the derivation in source: `blocked = {row[0] for row in body if "BLOCKED" in row[-1]}` and `exempt = {row[0] for row in body if "BLOCKED" not in row[-1]}` — **no literal list of three names anywhere in the test**, which is the fourth claim I was asked to check rather than trust. A fifth terminator row is covered the day it is added
- ✅ The addition does not push the file past 33,000 B — 32,972 B
- ✅ The committed ledger is unchanged — `git log --oneline -1 -- docs/impl-guides/review-cycle-delivery-20260825-0023-ledger-20260825-1433.md` still names `0f13e60`, and the file has exactly one commit in its whole history

**Architecture:** ✅ The rule landed in the skill that owns the terminators, and its test in the module that already owned the `TerminalBlockOperatorRoutingTests` class.

**Notes on `EFF-02` — the third claim I was asked to check.** The card's own source effect did **not** move, and the implementation report says so rather than claiming otherwise. I re-ran the restricted ledger command recorded at `…-cutover-and-speed-20260825-1400.md#EFF-02` verbatim: it prints `0 of 1`, and the sole member of that denominator is `docs/impl-guides/review-cycle-delivery-20260825-0023-ledger-20260825-1433.md`. That ledger is committed, immutable and single-commit, and the card forbids touching it — so **no work inside this round could have moved this reading**, and a report claiming movement would have had to fabricate it. The honest `0 of 1` is what an unmeasurable-until-later effect looks like; it closes only when a future driven turn terminates `BLOCKED` after the promotion commit `2e5e687b…` and its own ledger names `guide-me`. The card's DoD never required the reading to move, so this does not hold `IMPL-01` open.

---

### IMPL-2 — Make the git-process reading survive the suite's own entry point ✅

**Status:** `tools/git_spawn_census.py` is an executable in-process census that reproduces `672 git processes / 38 tests` here and refuses, rather than returning `0`, on every path where nothing was measured.

**DoD checklist:**
- [x] Executable from the repository, returns a number in the emission's units with the module's test count beside it — `python3 tools/git_spawn_census.py --quiet` → `git processes: 672`, `tests run: 38`, `subprocess spawns observed: 673`, `target: at most 1000 git processes — met`, exit 0
- [x] At most 1,000 git processes and states the test count — 672 ≤ 1,000, 38 tests, `within_target: true` in the JSON form
- [x] Cannot silently return `0` when nothing was counted — see the adversarial section below
- [x] The closed finding and its expected-effect row are unchanged — `docs/audits/operator-findings-20260825-0016-cutover-and-speed.md` has exactly one commit (`2e5e687`) in its entire history, as does the outcome review that emitted `EFF-01`
- [x] The whole published quality block, both languages, is green

**Tests:**
- Unit: ✅ 45 test methods in `tests/test_git_spawn_census.py`, all passing inside the 1,729-test suite; branch coverage 98%
- Integration: ✅ the reader run against the current tree, above

**The first claim I was asked to check rather than trust — "it cannot report `0` for nothing was measured".** I attacked it directly, including with two modules I wrote outside the repository tree so the suite's own fixtures could not do the work for me:

| Attempt | Result |
|---|---|
| `--module tests.no_such_module` (unloadable) | exit **2**, `measured: false`, "could not load … nothing was measured, so there is no count to report" |
| `--module tests.contract_support` (collects no tests) | exit **2**, `measured: false`, "collected no tests, so the run counted nothing" |
| a module of mine that passes and spawns nothing at all | exit **2**, `measured: false`, "the counter observed no spawn of any program … although its canary was seen" |
| a module of mine that spawns git and then fails | exit **2**, `measured: false`, "did not pass … no comparable count to report" |

All four refusal paths fire, each with its own message, and none of them returns a zero. `PV-06` proves the first path is held by live assertions rather than by a guard nobody tests.

**Two zeros that *are* reachable, and why neither contradicts the claim.** A module whose git calls all go through `os.system` reports `git_processes: 0` at exit 0 — I measured it — and so does a module that recovers the pristine `Popen.__init__` out of the counter's own closure, displaces the counter mid-window and restores it. The first is **disclosed in the module's own docstring** as the seam's boundary ("a git process spawned by `os.posix_spawn`, `os.execv` or `os.system` directly … is not counted"), and the module the observable actually names spawns git only through in-process `subprocess.run`. The second required deliberately hostile introspection of the census's internals; the docstring anticipates the displacement class and refuses the variant it can see (a dead window). Neither is a case of "nothing was measured" being reported as a measurement of zero, which is the claim under test — both are honest counts of the seam the module says it watches.

**Edge cases:**
- ✅ A run where the counter is displaced or never invoked reports an error, never `0` — the canary path and the `subprocess_spawns == 0` path, both measured above
- ✅ The process count moves with the test count and the test count is printed beside it — `672 / 38` in both output forms; the JSON carries `git_processes`, `tests_run` and `subprocess_spawns` as separate keys
- ✅ The original `OP-03` row is byte-identical to its committed form — single-commit history

**Architecture:** ✅ A new `tools/` module with its own `tests/` module, matching where the repository puts executable readers.

---

### IMPL-3 — Re-emit the cost-receipt reading as the predicate the implementation ships ✅

**Status:** `cost_vector_reading()` is the published, executable spelling of the shipped predicate, and its documented command runs verbatim.

**DoD checklist:**
- [x] Executable and returns `0 of N` on the current tree — `COST_VECTOR_READING_COMMAND` run verbatim prints ``0 of 7 post-boundary `Cost vector` carrier(s) state no prompt/context byte number``, exit 0
- [x] Does not count a file that merely quotes the dimension in a table cell — re-demonstrated in-process: a text carrying ``| IV-01 | the report omits `Prompt/context bytes` | fix it |`` plus prose mentioning the dimension yields `cost_vector_field(...) is None`, i.e. a non-subject
- [x] Case-insensitive — `**Cost vector:** … **Prompt/context bytes** 122,274 B.` and `**Cost vector:** … prompt/context byte 122,274 B.` both yield a field with `cost_vector_defect(...) is None`. `PV-03` shows the property is load-bearing: dropping `re.IGNORECASE` reddens the reading test
- [x] The closed finding and its expected-effect row are unchanged — `…-cutover-and-speed.md` and its outcome review both single-commit
- [x] The whole published quality block, both languages, is green

**Tests:**
- Unit: ✅ the three fixtures the card names — capitalised label passes, quoting-only is a non-subject, dimension-without-number is a defect ("names the prompt/context byte dimension and states no value for it")
- Integration: ✅ the reading over the ancestry-gated corpus reports `0 of 7` at HEAD

**Edge cases:**
- ✅ A bullet stating a byte number passes regardless of the label's case
- ✅ A report quoting the dimension without a `Cost vector` field bullet is not a subject
- ✅ A bullet naming the dimension with no number is a defect

**Note on the denominator.** The guide recorded `0 of 4` at emission and `0 of 7` re-measured; the implementation report recorded `0 of 6`; I read `0 of 7`. The set is live and grows with every post-boundary report added, so the denominator is *supposed* to move — the defective count is `0` at every one of those readings, which is the value the DoD names.

**Architecture:** ✅ The reading lives beside the predicate it publishes, in the module that already owned `cost_vector_defect` / `cost_vector_field`.

---

### IMPL-4 — Re-emit the corpus reading against the set the assertion actually uses ✅

**Status:** Two readings, reported separately — the gated subject count as the effect, and the ungated corpus with both floor values as the parser-drift alarm.

**DoD checklist:**
- [x] The corrected reading reports the gated subject count — `post_rule_gated_reading()` → `1 of 170 post-rule field carrier(s) are asserted per subject (boundary 04e8387)`, composed exactly as the live assertion composes it, `narrow_to_unsettled(post, settled_report_paths())`
- [x] A second, separate reading reports the ungated count and both floor values — `post_rule_floor_reading()` → `ungated post-rule corpus: 179 report(s), 170 field carrier(s) (floor 8: holds), 166 resolving tier row(s) (floor 16: holds)`
- [x] Blinding the parser still fires a floor under the gated reading — **the second claim I was asked to check.** I did not take the test's word for it; I blinded the parsers myself, in-process, and read both functions:

| Blinded | Gated reading | Floor reading |
|---|---|---|
| nothing (baseline) | `1 of 170 …` | `179 report(s), 170 field carrier(s) (floor 8: holds), 166 resolving tier row(s) (floor 16: holds)` |
| `TIER_FIELD_BULLET` (the field parser) | `0 of 0 …` | `179 report(s), 0 field carrier(s) (**floor 8: BREACHED**), 0 resolving tier row(s) (**floor 16: BREACHED**)` |
| the four resolution predicates | `1 of 170 …` | `179 report(s), 170 field carrier(s) (floor 8: holds), 0 resolving tier row(s) (**floor 16: BREACHED**)` |
| restored | `1 of 170 …` | back to `floor 8: holds`, `floor 16: holds` |

  The gated reading alone would read `0 of 0` under a blinded field parser — a silent collapse indistinguishable from success. The separate floor row is what fires, which is exactly the recommendation's explicit condition and why a single collapsed number would have been the worse artifact.
- [x] The closed finding and its expected-effect row are unchanged — `docs/audits/operator-findings-20260825-0957-delivery-authoring-waste.md` has exactly one commit (`022b020`); only `tests/test_report_content_contract.py` changed for this card
- [x] The whole published quality block, both languages, is green

**Tests:**
- Unit: ✅ the gated and ungated readings differ on the current tree (`1 of 170` against `170` carriers over `179` reports) and the gated set is a subset of the ungated one
- Integration: ✅ a mutation that blinds the parser breaches a floor while the gated count is in use — measured above and pinned by `test_a_blinded_parser_still_breaches_a_floor_with_every_subject_gated`, which `PV-05` reddens

**Edge cases:**
- ✅ The gated reading falls when a round settles subjects; the ungated one does not — the gated reading is `1` at HEAD against `170` ungated carriers
- ✅ A blinded field parser fires `POST_RULE_REPORT_FLOOR` and blinded resolution predicates fire `POST_RULE_TIER_ROW_FLOOR`, under the gated reading as under the ungated one
- ✅ The two readings are reported as two values, never collapsed — `PV-05` proves the separation is asserted: deleting the floors from the ungated row reddens three tests

**Note on the gated value.** The guide recorded `176 → 2`; the implementation report recorded `0`; I read `1`. The gated set is by construction "reports added since the rule module last changed", so it moves with every commit — the implementation report's own commit settled the outstanding subjects, and the report commit at HEAD then added one new unsettled carrier. The DoD asks for the gated count *for the current tree*, which is what the reading returns.

---

## Holistic audit

### Consistency across cards — ✅
The four cards touch five files with no overlap except `tests/test_report_content_contract.py`, which `IMPL-03` and `IMPL-04` shared under a single owner precisely because the plan forbids one path under two agents. The two readings they added sit in adjacent, separately-commented sections and share no helper that either mutates. `tools/git_spawn_census.py` introduces no duplication: it is the only in-process spawn counter in the tree. The three published readings follow one shape — a `*_COMMAND` constant beside a function, each returning `unavailable: …` rather than a zero when its corpus cannot be derived — which is a consistency the round created rather than inherited.

### Regressions — ✅
Full published Python suite, run whole and unscoped: `python3 -m coverage run --branch -m unittest discover -s tests -t .` → **`Ran 1729 tests in 1319.737s`, `OK`, exit 0** (host contended, load average 9.1 → 223.8 across the run). That is the implementation report's own count re-measured independently, +53 against the round-2 baseline of 1,676, with no deletions. Node 22 block: `npm ci` 0, audit policy `accepted 0 advisory paths with 0 approved exceptions` 0, `npm run test` 0 (**354 pass, 0 fail, 4 skipped of 358**), `npm run test:coverage` 0 (receipt `status: passed`, 358 tests), `npm run format:check` 0, `npm run lint` 0, on `node v22.22.3` / `npm 10.9.8`. No previously `verified` card exists to downgrade — this is the first pass on this guide — so no `IV-nn` regression row is owed.

### Missed aspects — ✅
The two source outcome reviews emitted exactly four `EFF-nn` rows between them (`EFF-01`, `EFF-02`, `EFF-03` from `…-1400.md`; `EFF-01` from `…-1418.md`), and all four are carded one-to-one. `EFF-02` is `💡 low`, below this cycle's `medium` floor, and was carded anyway on the operator's explicit 2026-08-25 answer — that is inclusion beyond the floor, not omission. No source row was dropped. The implementation introduced no new defect I could find: the new module is 98%-covered, the two new readings are `unavailable`-safe on a corpus-less tree, and the one behavioural change to a shipped skill is a five-line clarification with a derived contract test.

### Implementation cleanliness — ✅
No `TODO`, `FIXME`, `XXX`, `HACK`, `WIP`, `breakpoint`, `pdb.set_trace` or debug print anywhere in the round's diff. No commented-out code in the new module. Five commits, each naming its card ID and its source finding, no WIP or fixup commits. Documentation is in the artifacts that own it: the census's rationale is its module docstring, the two readings' rationale is the block comment above each, and the terminator rule is in the skill that defines terminators. `CLAUDE.md` was deliberately not touched, which the implementation report states and justifies; nothing in this round contradicts a rule CLAUDE.md already carries.

### Quality metrics — ✅
One whole-suite run, not two: the coverage form is the published gate command and I read `Tests passing` from it, substituting nothing. Four published floors from that single combined dataset, all exit 0 — `references/finding_guard.py` **92%** (floor 91), `tools/*` **89%** (83), `references/scratch_workspace.py` **83%** (83), `references/review-cycle-phase-contract.py` **86%** (85). The round's only changed file inside a floor is `tools/git_spawn_census.py` at **98%** branch, so the new module raised rather than diluted the `tools/*` aggregate. `python3 references/finding_guard.py check --root . --base HEAD` → `ok (761 findings, 534 cards, 98 open); 729 artifacts in scope, 729 Git-visible, 0 changed since the base`. `tools/skill_payload_budget.py` exit 0. `ruff format --check` (165 files), `ruff check`, `mypy` (12 source files) and `shellcheck --severity=error` all exit 0, each exit code read directly rather than through a pipe.

### Security & performance of new code — ✅
`tools/git_spawn_census.py` executes no input it did not construct: its only spawn is the fixed `("git", "--version")` canary, bounded by a 30 s timeout, and the modules it loads arrive as dotted names through `argparse`. It patches `subprocess.Popen.__init__` inside a context manager whose `__exit__` restores the original even when the body raises — pinned by `test_it_restores_the_constructor_even_when_the_body_raises` and by `test_it_restores_the_constructor_after_a_refusal`, which `PV-02`/`PV-06` reddened as a pair. Its measured run's own output goes to `stderr` so `stdout` carries only the reading, which is what makes `--json` safe to pipe. The two new readings are pure derivations over an existing corpus with no unbounded loop and no new Git call; `post_rule_floor_reading` costs the ungated parse the module's other sweeps already share. No new endpoint, input surface or credential path exists in this round.

---

## Findings (sorted by severity)

| ID | Type | Severity | Source | Location | Problem | Recommendation |
|----|------|----------|--------|----------|---------|----------------|

No target `IV-nn` was emitted. Every card met every DoD point on independent measurement; all four
of the claims I was asked to check rather than trust survived being attacked; and neither
`mismatch` verdict is a defect in the implementation — `PV-02` was my own incomplete prediction,
corrected and re-run as `PV-06`, and `PV-04` was neutralised by a fail-open boundary the module
documents, with `PV-05` supplying the falsification that boundary blocked. Two items this round
leaves behind are carried in Handoff rather than minted as findings: `impl-verify/SKILL.md` at
**9 B** of headroom and `review-cycle/SKILL.md` at **28 B** against the 33,000 B per-file target
are a review decision the operator already took (option A, 2026-08-25) and violate no card's DoD
and no gate; and `EFF-02`'s observable stays at `0 of 1` by construction, which its own outcome
review already records as open work rather than something this round could close.

## Expected effects

| Finding | Observable | Read how | Value at emission |
|---|---|---|---|

No finding was emitted, so no expected effect is owed. The table is written empty rather than
omitted so that "no effects were claimed" and "nobody wrote this section" stay distinguishable.

## Recommendation

- ✅ **Implementation complete** — cumulative closure covers every target card, no target IV is
  open, and all global checks are green in both languages.

## Suggested CLAUDE.md Updates

### New Patterns to Document

- **A revert probe cannot falsify a gate-dependent assertion inside the rule module itself.**
  `rule_module_boundary()` fails open whenever `tests/test_report_content_contract.py`,
  `tests/contract_support.py` or `references/finding_guard.py` differs from `HEAD` — and a mutation
  probe on any of those *is* that difference. Measured here as `PV-04`: swapping the ungated corpus
  for the gated one inside `post_rule_floor_reading` reddened **nothing**, because inside the probe
  `settled_report_paths()` returned `None` and the swap became a no-op. The empty set means
  "neutralised", not "unfalsifiable"; reach for a gate-*independent* mutation instead, as `PV-05`
  did. Worth recording beside the existing note that a mandatory-path probe also reddens the budget
  test — both are ways a correct guard produces a misleading probe result.

## Handoff
- Source: `docs/impl-guides/eff-observables-and-gate-routing-impl-guide-20260825-1535.md`, `docs/impl-guides/eff-observables-and-gate-routing-impl-guide-20260825-1535-impl-report-20260825-1609.md`, `none`
- Scope: `docs/impl-guides/eff-observables-and-gate-routing-impl-guide-20260825-1535.md#IMPL-01`, `docs/impl-guides/eff-observables-and-gate-routing-impl-guide-20260825-1535.md#IMPL-02`, `docs/impl-guides/eff-observables-and-gate-routing-impl-guide-20260825-1535.md#IMPL-03`, `docs/impl-guides/eff-observables-and-gate-routing-impl-guide-20260825-1535.md#IMPL-04`
- State: `verified`
- Evidence: `882508dab416c43ccc76686bfa3bd348bf3d8357`; `python3 -m coverage run --branch -m unittest discover -s tests -t .` → `Ran 1729 tests in 1319.737s`, `OK`, exit 0; four coverage floors 92/89/83/86 against 91/83/83/85 all exit 0; `python3 tools/git_spawn_census.py` → 672 git processes / 38 tests, exit 0; `finding_guard.py check` ok with 0 artifacts changed since the base; Node 22 block green (354/358 pass, 0 fail). Taken at load averages 9.1 → 223.8, i.e. **contended**, from unrelated host work
- Next: `none`
