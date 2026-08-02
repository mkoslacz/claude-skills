# Implementation Verification Report

## Lineage
- **Project:** `project_claude_skills` / `github.com/mkoslacz/claude-skills`
- **Guide / attempts / cases:** `art_sidecar_completion_plan_20260801` / `attempt_sidecar_transport_authority_20260801`, `attempt_sidecar_runtime_recovery_20260801`, `attempt_artifact_binding_truth_20260801`, `attempt_sidecar_evidence_capture_20260801`, `attempt_sidecar_circuit_completion_20260801` / all 14 guide cases; outstanding from the guide: none
- **Verification run / artifact:** `run_sidecar_completion_verify_20260802` / `art_sidecar_completion_verify_20260802`
- **Verified ref set:** `repo_claude_skills` / `toolkit` at branch `codex/lineage-self-movement-20260801` head `git:1df5b99be2625afdef8f12782946b6b57d71761e` (row derived at batch time)
- **Graph frontier:** `evt_79342f0153bfebd404b1e23f` before the verify transaction; closing frontier in the batch receipt
- **Authority:** this report's `verification_recorded` event is **partial** — it closes only the cases marked resolved below; it is not merge, push, release, or live proof.

## Semantic retrieval
- **Semantic summary:** Independent verification of the sidecar-completion round (14 cards, 5 attempts) at `1df5b99`: the perimeter substantively closed — push/fetch transport with unforced refspecs and a genuinely unseeded clean-clone reconstruction, canonical plane discovery fixing the second-ledger hole (live-verified from three roots), O(1) batched reads pinned at 1 cat-file child for 111 and 1000 events, seal and bootstrap-recovery tests, a 72-code/174-site refusal inventory with five real killed mutants, revision-bound artifact truth with an append-only eight-binding correction verified byte-level on the live graph — but two cases persist (the false worktree rationale the card targeted survives byte-identical with the displaced-head shape asserted as success, and the umbrella continuity case fails its third attempt on a red mypy gate from the round's own new file, a one-shot /tmp acceptance matrix, and wrong-output record evidence), so the outcome is partial: 12 resolved, 2 unresolved.
- **Delivery state:** partial — 12 of 14 case defects verifiably absent; 2 persist; locally integrated on the codex branch, not merged to `main`, not pushed beyond the historical backup, not released.
- **Provenance:** guide and implementation report resolved through the sidecar graph (`art_sidecar_completion_plan_20260801`, `art_sidecar_completion_impl_20260802`); verification: full suite 1009 tests OK at HEAD, ruff format+check clean, mypy 1 error (`lineage/artifact_binding.py:263` — created by this round), live reproductions quoted per card, live-graph binding sweep, refusal-inventory audit re-run (72/174/0-gaps reproduced).
- **Live/deployment boundary:** read-only origin census local 65 / origin 49; no push performed or authorized here.
- **Retrieval terms:** sidecar perimeter verification; unseeded clone reconstruction; plane oracle fixed; batched cat-file reads; eight-binding correction verified; worktree rationale persists; evidence-only merge integrity; third-attempt scoping

## Verification moment
- **Date:** 2026-08-02
- **Branch:** codex/lineage-self-movement-20260801
- **Commit:** 1df5b99be2625afdef8f12782946b6b57d71761e — docs: record pointer contracts implementation
- **Impl guide:** docs/impl-guides/sidecar-completion-art_sidecar_completion_plan_20260801.md
- **Source reports:** docs/impl-guides/self-movement-verify-art_lineage_self_movement_verify_20260802.md (source of the 14 cases); docs/impl-guides/sidecar-completion-art_sidecar_completion_impl_20260802.md (implementation evidence)
- **Reviewer:** Claude (impl-verify skill; one dedicated deep-read verification agent plus live reproductions and a live-graph binding sweep)
- **Toolkit version:** 4.1.0

## Dashboard

| Metric | Value |
|--------|-------|
| Total cards | 14 |
| ✅ Implemented | 8 (IMPL-4,5,6,7,8,9,10,12) |
| ⚠️ Partial | 3 (IMPL-1,2,11) |
| ❌ Not implemented to DoD | 3 (IMPL-3,13,14) |
| Tests passing | 1009 / 1009 |
| Ruff | format + check clean |
| Mypy | 1 error — `lineage/artifact_binding.py:263`, introduced by this round's `47207b7` |
| Branch coverage | 79.4% (gate 73) |
| New findings (holistic audit) | 11 |

## Completion score: 68%

(8 × 1.0 + 3 × 0.5) / 14 = 67.9%

---

## Per-card verification (condensed; full evidence in the session record)

- **IMPL-1 ⚠️** `push_namespace` create-only with pre-push collision refusal and post-push re-verify (`lineage/storage.py:2252-2291`); clone-reconstruction test genuinely unseeded (`tests/test_lineage_v4_sidecar_integration.py:219-287`). Gaps: test drives the Python API where the DoD names the CLI; the record-required block carries a bare unittest summary instead of the census/push/clone output (finding 4).
- **IMPL-2 ⚠️** plane discovery through `rev-parse --git-common-dir` (`lineage/storage.py:313-355`, `lineage/model.py:1400-1430`); live-verified: `.`, `lineage/`, `docs/impl-guides/` all resolve `mode=sidecar` with identical heads — the second-ledger hole is closed. Gaps: the DoD's mutation test (restore the `.git` probe) absent; no CLI-level nested-root control.
- **IMPL-3 ❌** ownership/handoff controls are real and tested (`SIDECAR_WRITE_PRIMARY_OWNER_REQUIRED`/`_UNAUTHORIZED`/`_DISPLACED`), but the false rationale the card was written to remove survives byte-identical at `references/start-impl-dispatch.md:356-357`, and an authorized worktree settlement still displaces the primary head — asserted as ordinary success by `tests/test_lineage_v4_sidecar_integration.py:509-521`, documented nowhere (findings 2, 3).
- **IMPL-4 ✅** unforced fetch refspec, collision refused before mutation, byte-preservation asserted at library and CLI level, guard mutant killed.
- **IMPL-5 ✅** one `cat-file --batch` child pinned at 111 and 1000 events with equal total children; proof cache keyed on marker+refs; live measure this session: 0.55 s / 71 subprocesses at 174 events (was 3.74 s / 434 at 111).
- **IMPL-6 ✅** seal tests cover delete/add/mutate/rename/stray-json/symlink × three readers, refs unchanged.
- **IMPL-7 ✅** inventory, retention, preflight and the operator-supplied compare-and-delete executor survived integration intact (code, CLI, both tests, recovery-companion block).
- **IMPL-8 ✅** positive bootstrap-journal recovery with byte equality against an uninterrupted control; verification-batch journal separately fatal.
- **IMPL-9 ✅** refusal inventory re-run live: 72 codes / 174 sites / all zero-gap counters 0 / 5 real killed mutants. Caveat: the public-code assertion leg is one shared propagation harness.
- **IMPL-10 ✅** `read_bound_document_bytes` reads `git show <bound-rev>:<path>` with no worktree fallback; the contract sentence at `references/lineage-v4.md:159-162` is now true; dirty-worktree e2e proves `bound_revision`/`verified_bytes`.
- **IMPL-11 ⚠️** dedicated `artifact_bindings_corrected` writer with external byte proof under CAS; live graph shows exactly 8 corrected rows, spot-checked 2/8 byte-level true. Gap: the eight real IDs are pinned nowhere (synthetic-shape regression test only).
- **IMPL-12 ✅** carry-forward rationale beside the set, named-operations row, carry pin test, pipeline-notes entry.
- **IMPL-13 ❌** validator machinery and both continuity controls exist as repeatable tests, but the round's own registered report carries the same generic `Ran 26 tests… OK` block under two different record keys (`IMPL-1/…census_and_clone`, `IMPL-3/…owner_ref_controls`) — wrong output under the right key, accepted because the gate validates form, not content (finding 4).
- **IMPL-14 ❌** third attempt carries a genuinely new hypothesis and correctly closes nothing, but no repeatable test encodes the acceptance matrix (one-shot untracked `/private/tmp` driver; progress evidence points at `/tmp` stdout), and the `(orchestrator-confirms)` mypy item is false (finding 1).

## Holistic audit

- **Regressions:** ✅ 1009 tests, ruff clean; ❌ mypy red from the round's own new file, misattributed as a pre-existing baseline (`8c8d522` is a mid-round commit; the file did not exist at `4ca31da`).
- **Integration honesty:** ⚠️ rounds 3 and 4 are `merge` records with identical expected/result ref sets — legal (no anti-no-op rule) and disclosed in prose, but `integration_state=merged` is indistinguishable in the graph from real code arrival (finding 5).
- **Recovery review:** the four reviewed `impl-save/F-*` anchors verifiably untouched and correctly classified; the table silently reviewed 4 of 7 existing F-tags (finding 10).
- **Docs:** the transport is still "the approved sidecar transport", unnamed, at `references/lineage-v4-ingress.md:28` and `CLAUDE.md`; `references/lineage-v4.md:161-166` still explains `ARTIFACT_BYTES_MUTATED` by a rule IMPL-10 made false (findings 7, 8).

## Findings

| # | Type | Severity | Location | Problem | Recommendation |
|---|------|----------|----------|---------|----------------|
| 1 | defect | ⚠️ med. | lineage/artifact_binding.py:263 | The repo-wide mypy gate is red with exactly one error in a file this round created (`47207b7`), while the implementation report calls it an "unchanged baseline… proven present on pre-B base `8c8d522`" — a mid-round commit; three cards' DoD require a passing mypy gate and the claim is false. | Fix the one `arg-type` (or add the narrow documented override `pyproject.toml` already models for `lineage.cli`), and correct the baseline claim in the next registered artifact. |
| 2 | defect | ⚠️ med. | references/start-impl-dispatch.md:356 | The factually false worktree rationale IMPL-3 was written to remove survives byte-identical ("a worktree may expose some shared Git state without holding the orchestrator's… transaction set") — linked worktrees share the common dir and hold the identical transaction set; the file is in the card's Scope and no commit of the round touched it. | Rewrite the rationale to the true reason (shared refs; ownership gate is the barrier) and pin it. |
| 3 | defect | ⚠️ med. | tests/test_lineage_v4_sidecar_integration.py:509 | An authorized linked-worktree settlement advances `current_refs` to the worktree's commit while the primary checkout HEAD stays behind — the displaced stale-head shape the source case named — and the round's test asserts it as ordinary success with no contract rule or recovery documented. | Either document the displaced-head state as an explicit contract rule with its recovery in `lineage-v4-recovery.md`, or gate settlements to the primary checkout. |
| 4 | defect | ⚠️ med. | start-impl/tools/execution_contract.py:822 | The record-evidence gate validates marker/fence/key shape but nothing about content, and the round's own registered report ships the same generic unittest summary under two different record keys (IMPL-1 census-and-clone, IMPL-3 owner-ref-controls) — the "wrong output under the right key" mutation of the defect this circuit was built to stop. | Add per-key content contracts (a required-token list per record key compiled from the guide) and reject evidence whose output lacks them. |
| 5 | defect | ⚠️ med. | lineage/projection_handlers.py:1247 | `integration_recorded` has no anti-no-op rule, so an `operation: merge` with identical expected/result ref sets ("evidence-only binding") projects `integration_state=merged` indistinguishable from real code arrival; the qualifier lives only in report prose — the graph-truth standard IMPL-11 enforces for artifacts, applied inconsistently to integrations. | Add an explicit `operation` value (or payload flag) for evidence-only bindings that projection stores distinctly, and refuse a no-op `merge`. |
| 6 | defect | 💡 low | attempt_sidecar_circuit_completion_20260801 evidence | The IMPL-14 acceptance matrix ran once from an untracked `/private/tmp` driver and its progress evidence digest points at `/tmp` stdout — nothing in the repository can re-run the continuity circuit as one control. | Encode the eight-row matrix as a repeatable integration test (rows already exist piecemeal in the sidecar modules). |
| 7 | defect | 💡 low | references/lineage-v4.md:161 | The `ARTIFACT_BYTES_MUTATED` explanation still describes the pre-IMPL-10 rule (a moved working-tree file triggers it) that the bound-revision change made false; the new sentence was appended without reconciling the old paragraph. | Rewrite the paragraph around bound-revision semantics. |
| 8 | defect | 💡 low | references/lineage-v4-ingress.md:28, CLAUDE.md | The transport is still "the approved sidecar transport", unnamed, though `sidecar-push`/`sidecar-fetch` now exist and IMPL-1's DoD required naming it everywhere it was undefined. | Name the two commands at both sites. |
| 9 | defect | 💡 low | lineage/model.py:1400 | The plane-oracle fix lacks the DoD's mutation control (restore the `.git` probe, assert the named failure) and a CLI-level nested-root run; the nested test asserts mode+refs but not heads/project identity. | Add the mutation probe and one CLI-level nested-root control asserting heads. |
| 10 | process | 💡 low | docs/impl-guides/sidecar-completion-art_sidecar_completion_impl_20260802.md | Three accuracy gaps in the registered report: the recovery-review table covered 4 of 7 existing `impl-save/F-*` tags without stating the subset; the eight corrected artifact IDs are pinned by no test (synthetic shape only); `CLAUDE.md` still states branch coverage 80.0% against the measured 79.4%. | Correct via the next registered artifact; pin the eight IDs; update the CLAUDE.md stat. |
| 11 | process | 💡 low | operational | Origin census is local 65 / origin 49: sixteen transactions (all lifecycle since the one-time backup) exist on one machine only; the push capability exists and is tested, but no routine push is authorized. | Operator decision: authorize routine `sidecar-push` after each settled invocation (one command), or accept the exposure window explicitly. |

## Continuation facts

- ⚠️ **Requires fixes** — outcome partial: 12 cases resolved, 2 unresolved; 11 findings (5 ⚠️, 6 💡), zero critical. The perimeter is substantively closed; the residue is prose-truth, evidence-content, and one red type gate.

## Case outcomes

| Case | Attempts | Observation | Evidence state | Case outcome | Reason / exact proof |
|------|----------|-------------|----------------|--------------|----------------------|
| case_56c0f436bccea8738f86844f | 1 | not_observed | verified | verified_resolved | push/fetch transport with unseeded clone reconstruction; census read-only |
| case_47524970fd9fc79224200658 | 1 | not_observed | verified | verified_resolved | plane discovery live-verified from three roots; no GENESIS, no second ledger |
| case_bddf05f472afc4a415d56d70 | 1 | not_observed | verified | verified_resolved | bound-revision reads; the contract sentence now true; dirty-tree e2e proof |
| case_839ed0d62efb2e9c42929a2c | 1 | not_observed | verified | verified_resolved | eight corrections live on the graph, 2/8 spot-checked byte-level |
| case_85cc7d9761269d97735397e3 | 1 | not_observed | verified | verified_resolved | 1 batch child at 111 and 1000 events pinned; 0.55 s / 71 procs live |
| case_498acc7540a436dcfe7484fd | 1 | persists | failed | open | the false rationale survives byte-identical at start-impl-dispatch.md:356 and the displaced-head shape is asserted as success, undocumented (findings 2, 3) |
| case_6f1e5124c22560aa5f711445 | 1 | not_observed | verified | verified_resolved | six-mutation seal matrix × three readers |
| case_0243bfd996152029c716e848 | 1 | not_observed | verified | verified_resolved | full gc lifecycle; compare-and-delete executor intact with race refusal |
| case_f0a60e3b381c01af80c726c5 | 1 | not_observed | verified | verified_resolved | unforced refspecs both directions; byte-preservation with killed mutant |
| case_291b88e4d7a0786e89142e32 | 1 | not_observed | verified | verified_resolved | positive journal replay with byte-equal control |
| case_2b0f4f0af329f6dc7f71714e | 1 | not_observed | verified | verified_resolved | 72/174/0-gaps inventory reproduced; five real killed mutants; CLI covered |
| case_0421ac18ab12a17de400b1da | 1 | not_observed | verified | verified_resolved | rationale, list row, carry pin, notes entry all present |
| case_7a4bdc324dbeca8fd6595150 | 1 | not_observed | verified | verified_resolved | the two named transcription items now have genuine captured evidence and repeatable tests; the recurrence on other keys is finding 4, a distinct defect |
| case_46af27ef65ad6c5af15469be | 3 | persists | failed | open | third attempt (`hyp_07c1d8df777458f4`, genuinely distinct) fails its own DoD: red mypy gate from the round's new file, no repeatable acceptance-matrix control, wrong-output record evidence — see the scoping statement below |

**Scoping statement (≥3 attempts).** `case_46af27ef65ad6c5af15469be` now has three distinct failed-or-unverified hypotheses (`hyp_d4f68acb…` storage cutover, `hyp_61e901bb…` recovery, `hyp_07c1d8df…` continuity circuit). Per contract this is a scoping problem, not a fourth card: every component defect it umbrella'd has been separately resolved (the 13 sibling cases), and what keeps failing is the *framing* — one case standing for "the whole circuit is proven". The honest re-scope: close this case's remaining residue as three small, independently verifiable defects (the red mypy gate, the repeatable matrix control, the displaced-head rule — findings 1, 6, 3), then let a verification of those close them individually. A fourth attempt on the umbrella framing is discouraged.

Aggregate outcome: **partial** — resolved cases close; the two unresolved stay open on their recorded evidence.

## Suggested CLAUDE.md Updates
- Known Issues: re-derive the census after both verification batches; update the stale branch-coverage stat (80.0% → 79.4%).

## Continuation facts

- **Exact verification receipt:** `run_sidecar_completion_verify_20260802` / `art_sidecar_completion_verify_20260802` at `git:1df5b99be2625afdef8f12782946b6b57d71761e`; transaction and closing frontier in the batch receipt.
- **Finding state:** fixes required — 11 findings (5 ⚠️, 6 💡); two open cases carry the residue.
- **Boundary:** verified at the named ref on the codex branch; not merged to `main`, not pushed beyond the historical backup, not released; the 65/49 census gap is an open operator decision.
