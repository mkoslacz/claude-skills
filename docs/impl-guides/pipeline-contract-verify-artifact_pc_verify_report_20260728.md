# Implementation Verification Report

## Lineage
- **Project:** `project_claude_skills` / `github.com/mkoslacz/claude-skills`
- **Guide / attempts / cases:** `artifact_pipeline_contract_plan_20260728` at `sha256:2d923d449213bddfb8808111b83457c56e4f40f67c57e1d0422b085b36bf5a9e`, producing run `run_pipeline_contract_plan_20260728` / the six integrated attempts `attempt_pc_a_proposal_items`, `attempt_pc_b_version_path`, `attempt_pc_c_start_impl_rules`, `attempt_pc_d_proposal_root_at_current`, `attempt_pc_e_ingress_clock_at_current`, `attempt_pc_f_proposal_routing` / all 9 guide cases; guide scope = the same 9; outstanding after this run `[]`
- **Verification run / artifact:** `run_pc_verify_20260728` / `artifact_pc_verify_report_20260728`. Its content digest is the one `register-artifact` binds from these finalized bytes; it is deliberately not restated inside them.
- **Verified ref set:** `repo_claude_skills` / `toolkit` → head/tree/content `sha256:44699a9cc2251beacca56d2f7c265f4997118995be6b6a47d6107638df6bf834`
- **Graph frontier:** `evt_v5_verification_recorded` before these verify events — this run follows the v5 remediation verification appended earlier today at the same code ref
- **Stranded attempts, deliberately not verified:** `attempt_pc_d_proposal_root` and `attempt_pc_e_ingress_clock` remain `integration_state: candidate` with zero integration records. Confirmed on the graph this run: each carries the **same** `hypothesis_id` and `root_cause_digest` as its `_at_current` twin, so the pair is one piece of work re-bound at a moved head, not two failures. They are the subject of `case_4e0c85827db37be81461a3b9` and are outside this verification's scope.
- **Authority:** only this report's passed `verification_recorded` event may set
  listed cases to `verified_resolved`; it is not merge, deploy, or live proof.

## Semantic retrieval
- **Semantic summary:** Verifies all nine cards of the pipeline-contract remediation at `sha256:44699a9c…` — the proposal ingress now refuses an empty or misnamed item list, a proposal-rooted graph carries its own `ROOT_BOOTSTRAPPED_FROM_PARTIAL_SOURCE:proposal` warning, the version procedure reaches `version.txt`, three `start-impl` rules are restated at the level they hold, the postflight window is executable, and the ingress clock convention is decided and written where a reader lands from the refusal — with all four claims the handover refused to take on trust re-derived live rather than read; eight cards fully met, one partial on an inventory obligation, one new finding.
- **Delivery state:** verified. This report's checks passed; it does not mean merged, pushed, or deployed.
- **Provenance:** guide `docs/impl-guides/pipeline-contract-remediation-artifact_pipeline_contract_plan_20260728.md@sha256:2d923d44…` (`verify-artifact` complete); implementation report `docs/impl-guides/pipeline-contract-impl-artifact_pc_impl_report_20260728.md@sha256:5b4c96d2…` (`verify-artifact` complete), resolved through `artifact_pc_impl_report_20260728`'s registered `document_ref`; source review `art_pipeline_contract_20260728` (`verify-artifact` complete). Verification — `python3 -m unittest discover -s tests -t .` → 445 OK; `ruff` → clean; `mypy` → clean (13 files); `coverage report` → 76.7% exit 0; `./install.sh` → exit 0, 17 linked; `lint --root .` → complete; `verify-snapshot` → complete.
- **Live/deployment boundary:** not checked — no deployment was made and no live URL was exercised. The implementation report states merged to local `main`, not pushed; this run neither confirms nor extends that.
- **Retrieval terms:** proposal ingress item refusal; proposal-root bootstrap marker; version-display repo root resolution; expected-base round condition; postflight resolve window; finalization order late findings; `recorded_at` instant convention; stranded attempt re-binding

## Verification moment
- **Date:** 2026-07-28 14:56:23
- **Branch:** main
- **Commit:** 7e00fe642632677e61e3ceb97ca404f3c7678c7b — docs: triage the 17 unplanned process cases and add the closure plan
- **Impl guide:** `docs/impl-guides/pipeline-contract-remediation-artifact_pipeline_contract_plan_20260728.md`
- **Source reports:** `docs/audits/pipeline-contract-review-art_pipeline_contract_20260728.md` (`art_pipeline_contract_20260728`)
- **Reviewer:** Claude (impl-verify skill)
- **Toolkit version:** 1.23.0

**One provenance discrepancy, resolved against the graph.** The invocation stated the source review's digest as `sha256:bc6491c501738fe7119b39e3faf5a1cbaf01bd819d482f8444f70fd019e50db9`. That value matches neither the bytes on disk nor the graph: the registered content digest is `sha256:07511f77e7063aa3e82bfd5115932f53f88d1902b12ef729e5880695c0c06885`, and `verify-artifact --artifact-id art_pipeline_contract_20260728` returns `complete` against the file. `sha256:dc9ac995…`, which the guide's Lineage block carries, is that review's **ref set head**, a different thing again. The graph is authority, the artifact is unmutated, and nothing downstream is affected — but the stated digest is wrong and is recorded here rather than silently reconciled.

## Dashboard

| Metric | Value |
|--------|-------|
| Total cards | 9 |
| ✅ Implemented | 8 (89%) |
| ⚠️ Partial | 1 (11%) |
| ❌ Not implemented | 0 (0%) |
| 🔀 Differently than plan | 0 |
| 🗑️ No longer needed | 0 |
| Total DoD points | 42 |
| DoD points met | 41 (98%) |
| Tests required | 9 cards name DoD gates; 6 name new tests |
| Tests existing | 9 (100%) |
| Tests passing | 445 / 445 |
| Branch coverage (changed files) | 76.7% package-wide (gate `fail_under=73`) |
| Mutation score (changed files) | N/A — quality tier 2; the round ran 50 hand probes, this run re-ran 3 |
| New findings (holistic audit) | 1 |

## Completion score: 94%

(8 implemented + 1 partial × 0.5) / (9 − 0) × 100.

---

## Per-card verification

### IMPL-1: Refuse a proposal that carries no items — ⚠️ Partially

**Status:** The defect is fixed and I reproduced both refusals live; one DoD bullet — the inventory of sibling sites — is not met.

**DoD checklist:**
- [x] `items: []` refused, appends nothing, names its own reason — reproduced on a clean graph this run: `PROPOSAL_HAS_NO_ITEMS` reachable, request refused, **zero** event files on disk
- [x] A request carrying `findings` instead of `items` refused with a reason naming `items` — reproduced live: `PROPOSAL_ITEMS_UNDER_WRONG_KEY:findings:items`, which names both the wrong key and the right one; zero events written
- [x] A valid request still succeeds and opens its cases — reproduced live: `appended: true`, `lint` complete, 1 case opened
- [x] Defect reproduced before the fix and shown refused after it — the round recorded it; **I re-ran the after-state myself** rather than accepting the transcript, per the invocation's instruction
- [ ] **Every other silent `request.get(key, [])` in `lineage/cli.py` is listed in the report** — **NOT MET.** Five such sites exist. `cli.py:515` is the one this card fixed (and carries a comment explaining why its `[]` default is now safe); `cli.py:411` (`run_ingest_review`) is reported, as the implementation report's finding 3. **Three are listed nowhere**: `cli.py:536` (`run_ingest_findings`) and `cli.py:557-558` (`run_ingest_merged_review`)
- [x] Suite / ruff / mypy clean

**Tests:** Unit ×8 present and passing, including a whitelist pinned against the handler's own source so the two cannot drift.

**Architecture:** ✅ The guard sits on the **source kind**, not the entry point, exactly as the card required — so `ingest_proposal` delegating to `ingest_review` does not leak the refusal onto the review path. Confirmed by `test_the_refusal_follows_the_source_kind_not_the_entry_point`.

**Why the case still resolves while the card is partial.** The case is the *defect* — the silent proposal item loss — and it is gone, guarded, and demonstrated gone. The unmet bullet is an inventory obligation whose whole purpose was to make someone look at the siblings; not doing it leaves new work, not an unfixed defect. Recording it as `unresolved` would map to evidence `failed` and assert the fix failed, which is untrue. It is carried as finding 1 instead.

---

### IMPL-2: Point the version procedure at the repository root — ✅

**DoD checklist:**
- [x] The step names the repository root with a concrete derivation — `references/version-display.md:7-14` names two hops and cites `Path(__file__).resolve().parents[1]`
- [x] **Following the procedure by hand reaches `version.txt` — demonstrated, not asserted.** I entered the way a skill actually does, through the install symlink: `~/.claude/skills/impl-verify/references/version-display.md` → real path `<repo>/references/version-display.md` → `parents[1]` = `<repo>` → `version.txt` **exists**, value **1.23.0**. The old one-hop rule resolves to `<repo>/references/version.txt`, which does not exist — so the correction is load-bearing, not cosmetic
- [x] Any skill restating rather than citing the rule is reported, not edited — the citation line has exactly one variant across all 17 skills, asserted by `test_the_citation_line_has_exactly_one_variant`, so no skill restates it
- [x] Suite passes

**Notes:** The symlink case is the one the sentence exists for, and it is the case I tested.

---

### IMPL-3: Separate the exclusion rule from this repository's example — ✅

**DoD checklist:**
- [x] The rule stated separately from the example, and the example labelled — `start-impl/SKILL.md:928-942`: the derivation comes first, then "**The rule is the derivation; everything below it is a worked example.**", then "**Worked example, `docs/` excluded — this toolkit's own repository.**"
- [x] A variant written for a project where `docs/` is in scope — `:964` onward, with round artifacts created **before** the result snapshot and registered on a ref set that already contains them
- [x] The two orderings distinguishable by a reader who knows only their own exclusion set — the section states the deciding question outright: "**is the directory this run writes its round artifacts to — the implementation report and the integration receipts — inside your union or outside it?**"
- [x] Suite passes

**Notes:** Two derived consequences are stated beyond the DoD — that registering an artifact is never an in-scope write in any project, and that a document inside the audited tree cannot print its own ref-set digest. Both generalize correctly.

---

### IMPL-6: Raise the expected-base block to a round-correctness condition — ✅

**DoD checklist:**
- [x] Stated as a condition of a correct round, not a recommendation — `start-impl/SKILL.md:468-495`
- [x] `Started from base` is a **mandatory** report field and the orchestrator's `git merge-base --is-ancestor` pre-pick check is part of the same rule — `:516`, `:520` ("two halves of one"), `:619`, `:779`, `:793`
- [x] The measured rate recorded as a characteristic across three rounds — **3 of 3**, **5 of 6**, **9 of 9**, each with its repository and its circumstances, explicitly "a **characteristic of the harness, not one round's anecdote**"
- [x] The DoD states the harness-side fix is out of this repository's control and does not promise it — "**The durable fix is not available to this toolkit.**… nothing in this repository can set it or read it back. What follows is the **mitigation**, and it is stated as one"
- [x] Suite passes

**Notes:** The card said half of it could not be closed here and required the text to say so; it does, unambiguously.

---

### IMPL-7: Say what the postflight actually is for start-impl — ✅

**Status:** Route (a) chosen, documented in both files, and **executable** — which is the half the invocation refused to take on trust.

**DoD checklist:**
- [x] One route chosen and the reason the other was not taken written down — route (a); the rejected third-mode route is refused in the contract with its reason ("Verifying a closed attempt against a carried-forward ref set is `impl-verify`'s flow… `start-impl` may not verify"), pinned by `test_the_rejected_route_is_recorded_with_its_reason`
- [x] The window stated in `references/lineage-v4.md` **and** `start-impl` runs its postflight inside it, with a `complete` result demonstrated — see below
- [x] The checks that do work named as the real postflight outside the window — "`lint`, `verify-artifact` on the registered bytes, and `project-cases` for the affected cases"
- [x] Suite / ruff / mypy clean

**Executable check re-run this session, as instructed.** `StartImplPostflightWindowContractTests` is not prose-only: `test_inside_the_window_the_postflight_really_returns_complete` opens a case, registers a guide, starts an attempt, and calls the **real resolver** with `flow: start-impl`, `mode: resume`, `expected_head_set = current_refs` — both immediately after `attempt_started` and again after `attempt_progressed`. I ran the class directly: **5 tests, all OK**, both resolves `complete`. The card did not fail.

**Architecture:** ✅ The skill orders its postflight before the integration (`test_the_skill_runs_its_postflight_inside_the_window` asserts the ordering by index, not by presence).

---

### IMPL-8: Reconcile the finalization order with its own collection deadline — ✅

**DoD checklist:**
- [x] The contradiction resolved in one direction and written in **both** files — `references/lineage-v4.md` `### Artifact finalization order` ("**`lint` and the postflight `resolve` run after the bytes are bound, so nothing they surface can enter the artifact that surfaced it.**") and `start-impl/SKILL.md:1077-1088` ("**This deadline and `### Artifact finalization order` do not contradict each other, and this is the reconciliation.**")
- [x] Findings from `lint` and the postflight `resolve` have a stated home — "belongs to the **next artifact this loop produces that has a `## Findings` table**", reached as a row with its run and frontier, never as prose
- [x] The postflight is read-only, so where it can run before finalization the contract says so and against which frontier — the third bullet states it, and names `start-impl` as that flow with its window
- [x] Suite passes

**Notes:** The reconciliation is written so neither file can be read alone and mislead, which is what the card asked for. This report is itself an instance: its own `lint` and postflight run after its bytes are bound, and nothing they surface entered it.

---

### IMPL-4: Mark a proposal-rooted graph — ✅

**Status:** Verified live on a purpose-built graph, including the instruction half the invocation warned is invisible without IMPL-9.

**DoD checklist:**
- [x] A graph rooted only on a `proposal` carries a marker distinguishable from the partial-source one — **reproduced this run**: I built a fresh repository, snapshotted it, ingested a proposal at `GENESIS` with `bootstrap: {source_kind: proposal, reason: …}`, and `lint` returned `complete` with `warnings: ['ROOT_BOOTSTRAPPED_FROM_PARTIAL_SOURCE:proposal']` and 1 case. The `:proposal` suffix is what distinguishes it
- [x] A proposal appended to an existing graph carries no marker — asserted by test; the marker is about the root
- [x] The resolver's `_attach_root_bootstrap_warning` surfaces the new kind on every flow — `proposal` is a `ROOT_BOOTSTRAP_SOURCE_KINDS` member and the warning reached `lint` in my run
- [x] `references/lineage-v4.md` describes it — `### Partial-bootstrap ingress`
- [x] Suite / ruff / mypy clean

**The additive-marker gap, checked as instructed.** Nothing forces a caller to declare the bootstrap, so the marker is only as real as the instruction that produces it. `impl-guide/SKILL.md:120-126` carries it: "**At `GENESIS` — when this ingest roots a brand-new graph — the request must also carry `bootstrap: {"source_kind": "proposal", "reason": <why>}`**", with `BOOTSTRAP_FLAG_REQUIRES_GENESIS` named for the declare-only-here rule. Without that sentence the marker would never appear from the one path that creates such roots; it is there.

---

### IMPL-5: Carry the clock repair and decide the stamping convention — ✅

**Status:** No production change to the escape itself was needed; the deliverable is the guard plus a decided convention, and both are verified.

**DoD checklist:**
- [x] The `recorded_at` escape guarded by tests that fail when removed, mutation-probed — `IngressRecordedAtEscapeTests` plus `test_every_ingress_accepts_a_caller_supplied_recorded_at` and `test_the_cli_passes_recorded_at_through_for_every_ingress`, all passing
- [x] The stamping convention **decided and written down, with the reason** — see the three landing points below
- [x] The refusal message lets an operator act — `RECORDED_AT_PRECEDES_PARENT:{yours}:{parent event_id}:{parent stamp}` names the parent and both instants, which is exactly the pair needed for the sanctioned restatement
- [x] This repository's own ledger stays valid — see below
- [x] Suite / ruff / mypy clean

**The convention is written where a reader lands from the refusal — all three points checked.** (1) `lineage/model.py` `utc_now`: "`recorded_at` is an *instant*… `Z` means UTC and nothing else… What is never legal is wall-clock time *labelled* `Z`", with the rejected alternative weighed rather than skipped, and the note that `utc_now` always produced a correct instant so the skew came entirely from hand-authored `--event` documents. (2) `_require_recorded_at_not_before_parents`: the four-step procedure for meeting a head stamped in the future, including "do not repair the parent" and the restatement route. (3) `references/lineage-v4.md`, beside the event envelope: the same rule in the contract, cross-referencing the refusal.

**Ledger validity, checked on a copy as instructed.** `lint` over a **copy** of `.review-lineage/` returns `complete`, 0 errors, 285 events. The **three** historical parent→child inversions are intact and still project, and I enumerated them rather than counting: `evt_cr_v5_move_run` @ `07:27:00Z` under `evt_v4_verification_recorded` @ `09:00:12Z`; `evt_v4_plan_artifact` @ `21:30:01Z` under `evt_v4_planning_run` @ `21:35:00Z`; `evt_v4_verify_run` @ `09:00:12Z` under `evt_v4_impl_report_artifact` @ `09:41:00Z`. Three, exactly as the guide recorded, and no new one has been added — which is the property the unconditional write-time refusal buys.

**Deviation, accepted.** The card offered "make the pipeline write true UTC"; the implementation measured it as a no-op because `utc_now()` is `datetime.now(UTC)` and always was, and said so. Rejecting a card's framing after measuring it is the behaviour the card itself invited.

---

### IMPL-9: Put the operator-proposal path in the description — ✅

**DoD checklist:**
- [x] `description` names the operator-feature-request path and its effect — "Also accepts an operator's own feature request with no report at all — it becomes a `proposal` document, admitted onto the graph as `kind: capability` cases"
- [x] Triggers in both languages, and every pre-existing trigger still present — verified against the whitespace-normalized frontmatter: all five named triggers present (`feature request`, `nowa funkcjonalność`, `dodaj funkcję`, `chcę żeby aplikacja robiła`, `zaplanuj feature`), and all nine pre-existing triggers retained
- [x] The wording matches the behaviour after IMPL-1 and IMPL-4 — it does: a proposal now genuinely refuses an empty item list (IMPL-1) and roots a marked graph (IMPL-4), both of which I reproduced live above
- [x] Suite passes

**Notes:** A naive `grep` reports `chcę żeby aplikacja robiła` missing because the phrase wraps across a YAML line break; it is present. Worth recording, since the same false negative would mislead the next reader checking this card.

---

## Holistic audit

### Consistency across cards — ✅

No conflicts. The round's declared deviations hold up: IMPL-7 chose route (a) and was not blocked; IMPL-5 rejected the card's framing after measuring it. The two round-2 receipts are both on the graph on purpose and both verify — `artifact_pc_r2_integration_20260728` (registered, unmutated, never used by an integration: it described the binding that was refused) and `artifact_pc_r2_rebound_20260728` (the proof the integration actually used). `verify-artifact` returns `complete` for both.

### Regressions — ✅

445 tests pass, `ruff` and `mypy` clean, `./install.sh` exit 0 with 17 skills linked, `lint --root .` complete over 266 events at preflight. Coverage 76.7% against `fail_under=73`. Nothing this round broke.

### Missed aspects — ✅

Severity filter was `low`, so all nine review findings became cards; none was skipped.

### Implementation cleanliness — ✅

No debug or WIP residue, no commented-out code, no untracked TODOs across the touched files. The proposal-path `[]` default at `cli.py:515` is retained deliberately and carries a comment explaining why it is now safe — the correct outcome, not an oversight.

### Quality metrics — ✅

Same package-wide figures as the v5 verification run at this identical ref: branch coverage 76.7%, gate passing, no module regressed. `lineage/cli.py` is 86.9% and `lineage/ingress.py` 78.4%, both above the floor, and both were touched by this round.

### Security & performance of new code — ✅

The round's additions are refusals and documentation. The proposal whitelist is a set membership test over request keys, adds no I/O, and fails closed. No new inputs cross a trust boundary; no new endpoints, loops or retries.

### Cross-run observation, deliberately not duplicated here

`lineage/ingress.py` `ingest_findings` is **155 lines** at this ref, over the 150-line threshold and without a stays-whole justification, and `cli.parser`'s docstring claim that it is "the one function in `lineage/` over the 150-line threshold" is consequently false. `git log -L :ingest_findings:lineage/ingress.py` puts the last change to that function at `3e6fdb7` — **this round's IMPL-5** — which grew its region from 150 to 157 lines. So the drift is attributable to this round, but it was observed against the v5 guide's IMPL-7 (the function-length card) and is already recorded as finding 1 of `artifact_v5_verify_report_20260728`. It is **not** repeated in this report's findings table, because a second row would open a second case for one defect.

---

## Findings (sorted by severity)

| # | Type | Severity | Source | Location | Problem | Recommendation |
|---|------|----------|--------|----------|---------|----------------|
| 1 | DoD gap | ⚠️ medium | IMPL-1 | `lineage/cli.py` `run_ingest_findings`, `lineage/cli.py` `run_ingest_merged_review` | IMPL-1's DoD required every other silent `request.get(key, [])` in `lineage/cli.py` to be listed in the report, precisely so someone would look at the siblings. Five sites exist. `cli.py:515` is the one the card fixed and `cli.py:411` is carried as the implementation report's finding 3, but `cli.py:536` (`run_ingest_findings`, `findings`) and `cli.py:557-558` (`run_ingest_merged_review`, `source_artifacts` and `presentation_rows`) appear in no report at all. Whether each is independently exploitable is unestablished — a probe against `ingest-findings` was refused earlier in the pipeline for an unrelated reason and settled nothing — and that is the point: the inventory was the step that would have answered it. This is the project's own recorded gotcha recurring, that a fix naming its sites will be incomplete. | Complete the inventory: for each of the three unlisted sites state whether a misnamed or absent key can produce a `complete` result with zero cases, and fix or explicitly exempt each. Then guard it the way this repository already guards multi-site fixes — an absence test over every `request.get(…, [])` in `lineage/cli.py` asserting each is either whitelist-protected or listed as exempt, asserted by containment rather than against a count of five. |

## Recommendation

⚠️ **Requires fixes** — 1 finding to address. All nine cases resolve on the
evidence above, and eight of nine cards meet their DoD in full; the single gap is
an inventory obligation whose remedy is new work rather than a re-attempt. Run
`/impl-guide` on this verification artifact to turn finding 1 into a card.

## Case outcomes

| Case | Attempts | Observation | Evidence state | Case outcome | Reason / exact proof |
|------|----------|-------------|----------------|--------------|----------------------|
| `case_40a1ac6ae1dfc09d36735a9e` | 1 | open | verified | verified_resolved | IMPL-1; both refusals reproduced live on a clean graph (`PROPOSAL_ITEMS_UNDER_WRONG_KEY:findings:items`, `PROPOSAL_HAS_NO_ITEMS` path), zero events written, valid request still opens its case |
| `case_fa4f0ab3619a5de7ab2df284` | 1 | open | verified | verified_resolved | IMPL-2; procedure followed by hand through the install symlink → `version.txt` = 1.23.0; the old one-hop target does not exist |
| `case_6ad6dcb032d8fef38b269043` | 1 | open | verified | verified_resolved | IMPL-3; rule/example separation with the deciding question stated, `start-impl/SKILL.md:928-985` |
| `case_3f494f79934aee6a720b11ce` | 1 | open | verified | verified_resolved | IMPL-6; 3/3 · 5/6 · 9/9 recorded as a characteristic; `Started from base` mandatory; harness fix declared out of scope |
| `case_f8e9f3e75e592052cd528d63` | 1 | open | verified | verified_resolved | IMPL-7; `StartImplPostflightWindowContractTests` run directly — 5 tests OK, the real resolver returns `complete` inside the window |
| `case_d98d7956c532dca83879cbeb` | 1 | open | verified | verified_resolved | IMPL-8; reconciliation written in both files with the next findings table named as the home |
| `case_ccedc13f7ff8b2d1aff283e6` | 2 | open | verified | verified_resolved | IMPL-4; proposal-rooted graph built live → `ROOT_BOOTSTRAPPED_FROM_PARTIAL_SOURCE:proposal`; `impl-guide` requires the declaration at `GENESIS` |
| `case_a6b0bce734baae55e9159d6b` | 2 | open | verified | verified_resolved | IMPL-5; convention at all three landing points; `lint` complete over a ledger copy with the three inversions enumerated and intact |
| `case_3ff383243314b9fc364b4e8e` | 1 | open | verified | verified_resolved | IMPL-9; all five triggers present in both languages, all nine pre-existing triggers retained |

Aggregate outcome `passed`: all 9 covered cases resolve and `outstanding_case_ids` is empty. The aggregate is about **case results**, not card statuses — IMPL-1's card is ⚠️ on an inventory bullet while its defect is verifiably fixed, and the gap travels as finding 1.

**On the two cases at two attempts.** `case_ccedc13f7ff8b2d1aff283e6` and `case_a6b0bce734baae55e9159d6b` each report `attempt_count: 2`, and neither is a repeat failure. Each pair is one piece of work bound twice: the stranded attempt and its `_at_current` twin carry **identical** `hypothesis_id` and `root_cause_digest`, confirmed on the graph this run, and the stranded half holds zero integration records at `integration_state: candidate`. A future reader must not read the count as two hypotheses tried; the escalation rule does not engage, and the underlying contract defect is `case_4e0c85827db37be81461a3b9`, not these.

## Suggested CLAUDE.md Updates

### Known Issues Updates
- **REMOVE nothing yet from the bullet list** — none of these nine cases appears under *Open cases on the graph*, which lists only the code-review-v5 set. The pipeline-contract cases were opened after that section was last re-derived.
- **Re-derive both Known Issues sections** using the preamble's own two commands. As of this run 25 cases moved to `verified_resolved` across the two verifications (16 from code review v5, 9 here), so the section's "all 16 … still `open`" preamble sentence and every bullet under it are stale.
- **ADD finding 1** (the three unlisted `request.get(key, [])` sites in `lineage/cli.py`) once a review or an `ingest-findings` admission observes it.

### Pattern Clarifications
- **Gotchas → "A fix that names its sites will be incomplete":** this is now the fourth recorded instance, and the first where the DoD explicitly asked for the inventory and the inventory was the part that got dropped. Worth stating that an inventory bullet needs the same absence test as the fix itself, or it is the bullet most likely to be skipped.

### New Patterns to Document
- **A card may legitimately resolve its case while its own DoD is partial.** IMPL-1 is the worked example: the case is the defect, the DoD bullet was an inventory obligation, and conflating them would have forced a re-attempt on a defect that is verifiably fixed. The distinction — case outcome tracks the defect, card status tracks the DoD, and the gap travels as a finding — is worth writing down in Key Conventions, because the closure vocabulary offers no third state and the next run will meet this again.

## Suggested Memory Updates

Nothing personal or preference-shaped emerged beyond what is recorded.
`feedback_inspect_first` was again the operative habit: every one of the four
claims this invocation flagged was re-derived by running it rather than by
reading the transcript, and one of them (IMPL-9's missing Polish trigger) would
have been reported as a defect had the check stopped at a naive `grep`.

## Next step

One finding to plan, so the loop continues rather than closes:

`/impl-guide docs/impl-guides/pipeline-contract-verify-artifact_pc_verify_report_20260728.md`
in a **new session**, with this exact verification artifact
`artifact_pc_verify_report_20260728`, verification run `run_pc_verify_20260728`,
the nine resolved case IDs above and the graph frontier this report's
`verification_recorded` leaves. Its `## Findings` table has one row, which
`ingest-findings` must admit before the plan can name a case for it.
