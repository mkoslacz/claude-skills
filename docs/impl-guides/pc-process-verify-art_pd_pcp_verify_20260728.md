# Implementation Verification Report

## Lineage
- **Project:** `project_claude_skills` / `github.com/mkoslacz/claude-skills`
- **Guide / attempts / cases:** `artifact_pc_process_plan_20260728` at `sha256:323f4222d14d353252b7c325984a9fa76419fd446512f985d8467d45d757a656`, producing run `run_pc_process_plan_20260728` / `attempt_pcp_a_ingress_keys`, `attempt_pcp_b_artifact_integrity`, `attempt_pcp_c_integration_window`, `attempt_pcp_d_skill_descriptions`, `attempt_pcp_e_mypy_scope` / all 5 guide cases; guide scope 5; outstanding before this run 5, after it 0
- **Verification run / artifact:** `run_pd_pcp_verify_20260728` / `art_pd_pcp_verify_20260728`
- **Verified ref set:** `repo_claude_skills` / `toolkit` → head, tree and content digest all `sha256:b68e01fb82d5d5c0424551bda5ad9a3d9b06e99d6e90a9b3d7faa917884a954e`
- **Graph frontier:** `evt_pd_v5p_verification_recorded` before this report's verify events
- **Authority:** only this report's passed `verification_recorded` event may set
  listed cases to `verified_resolved`; it is not merge, deploy, or live proof.

## Semantic retrieval
- **Semantic summary:** Verifies the five pipeline-contract process-debt cards at `sha256:b68e01fb…` — all five satisfied, with `lint`'s new byte-integrity check demonstrated live on this repository's own ledger (a mutated registered receipt produced `ARTIFACT_BYTES_MUTATED` as a warning while `complete` stayed `complete`, census 65/1, restored to 66/0), the ingress key refusals reproduced through the real CLI, and IMPL-3 shipped as route 2 with route 1's rejection measured rather than asserted.
- **Delivery state:** verified. `verified` means this report's checks passed; it does not mean merged, pushed, or deployed.
- **Provenance:** guide `docs/impl-guides/pc-process-debt-artifact_pc_process_plan_20260728.md`@`sha256:b68e01fb…`; implementation report `docs/impl-guides/process-debt-impl-art_pd_impl_report_20260728.md`@`sha256:22226b72e5ac1c28640a9491746445f0d906de160e884ff7e496db402a459c2b`; verification — 590 tests OK, `ruff` clean, `mypy` clean over 13 files, branch coverage 77.5% against `fail_under=73`, `./install.sh` 17 skills, `lint --root .` complete with `document_integrity` 67/67 verified, plus the live probes recorded per card below.
- **Live/deployment boundary:** not checked for deployment; nothing was pushed, merged upstream or deployed by this run. No live URL exists.
- **Retrieval terms:** registered artifact byte integrity in lint; ingress request-key whitelist reproduced; attempt-integration stranding stated as a cost; skill description capability parity; mypy configured scope caveat

## Verification moment
- **Date:** 2026-07-28 22:40:48
- **Branch:** main
- **Commit:** 6cc72e836d6b554c0c03ac1f395955f074d7ce39 — docs: record the process-debt round's implementation report and round-3 receipt
- **Impl guide:** docs/impl-guides/pc-process-debt-artifact_pc_process_plan_20260728.md
- **Source reports:** docs/impl-guides/pipeline-contract-impl-artifact_pc_impl_report_20260728.md (the guide's source); docs/impl-guides/process-debt-impl-art_pd_impl_report_20260728.md (the attempt's implementation report)
- **Reviewer:** Claude (impl-verify skill)
- **Toolkit version:** 1.24.0

## Dashboard

| Metric | Value |
|--------|-------|
| Total cards | 5 |
| ✅ Implemented | 5 (100%) |
| ⚠️ Partial | 0 (0%) |
| ❌ Not implemented | 0 (0%) |
| 🔀 Differently than plan | 0 |
| 🗑️ No longer needed | 0 |
| Total DoD points | 27 |
| DoD points met | 27 (100%) — two met by evidence re-established during this verification, annotated at IMPL-4 and IMPL-5 |
| Tests required | 5 cards name test scenarios; 4 require new tests |
| Tests existing | 4/4 (100%) |
| Tests passing | 590 / 590 |
| Branch coverage (changed files) | `cli.py` 92.0%, `linter.py` 95.7%, `ingress.py` 79.8%, `projection_handlers.py` 70.3%; 77.5% total |
| Mutation score (changed files) | N/A — quality tier 2. 2 hand-run probes this verification plus 1 live ledger probe, all restored |
| New findings (holistic audit) | 1 |

## Completion score: 100%

(5 implemented + 0 partial) / (5 − 0) × 100.

---

## Per-card verification

### IMPL-1: Extend the request-key whitelist to `run_ingest_review` — ✅

**Status:** Extracted as a parameterized mechanism and adopted by four handlers, not copied into one.

**DoD checklist:**
- [x] A review request carrying an unrecognized key is refused with a reason naming the expected key, and appends nothing — **reproduced live during this verification** on a fresh scratch root: a request with its list under `items` returns `status: invalid` / `REVIEW_VALUE_UNDER_WRONG_KEY:items:findings` and writes no ledger. The first probe attempt short-circuited at `MISSING_REF:expected_graph_heads` and proved nothing; it was re-run with the frontier supplied so the check was actually reached — the vacuity discipline the round's own finding 7 asks for
- [x] `findings: []` remains legal, and a copy of `PROPOSAL_HAS_NO_ITEMS` would fail — the same request with the list under `findings` passes the key check and proceeds; `PROPOSAL_HAS_NO_ITEMS` exists only on the proposal path (`lineage/ingress.py:606`)
- [x] The whitelist is pinned against the handler's own source — `REVIEW_REQUEST_KEYS` is derived from `run_ingest_review`'s source by the test, so handler and whitelist cannot drift
- [x] The defect reproduced before and refused after, with actual command output — in the commit body of `14ef20a` (`status: complete, appended: true, reasons: []` before; exit 13 with the refusal after), and re-established here
- [x] Suite passes, `ruff`/`mypy` clean

**Tests:** Unit ✅ ×10 across `ReviewIngressRefusalTests` and siblings; **independently mutation-probed here** — widening `read_keys=REVIEW_REQUEST_KEYS` to `REVIEW_REQUEST_KEYS | frozenset(request)` turns `test_any_other_unread_key_is_refused_under_its_own_reason` and `test_all_four_ingresses_answer_in_disjoint_vocabularies` red; restored byte-for-byte.

**Architecture:** ✅ `unread_request_key_reasons` / `emit_unread_request_key_refusal` in `lineage/cli.py` carry no handler name, no whitelist name and no reason prefix — asserted by test rather than claimed — so each of the four handlers costs three constants and one call. Whitelist sizes at the verified ref: review 12, proposal 13, findings 8, merged-review 11.

**Notes:** Step 3 of the card asked for coordination rather than duplication with `case_afa70a753ea3422cdc8a4763`. That happened: the sibling card reused this mechanism and built no second one (verified in that guide's own report).

---

### IMPL-2: Make `lint` detect a mutated registered artifact — ✅

**Status:** `check_registered_documents` walks every registered artifact, resolves `document_ref` through the canonical parser and compares bytes to the bound digest.

**DoD checklist:**
- [x] `lint` warns and names the artifact when a registered document's bytes no longer match — **demonstrated on this repository's own live ledger, not on a copy**: appending one comment line to `docs/impl-guides/process-debt-round3-art_pd_r3_integration_20260728.md` produced `warnings: ['ARTIFACT_BYTES_MUTATED:art_pd_r3_integration_20260728']` with `status: complete` and census `{verified: 65, mutated: 1}`; restoring the bytes returned `{verified: 66, mutated: 0}` and zero warnings
- [x] An absent or moved document is not an error and not a warning of the same kind, and it is stated which — `unavailable` in the census, with the reason given in the contract: a ledger only grows, so warning there would train readers to skim past the one warning that means something
- [x] `lint --root .` still returns `complete` with no warnings on this repository — confirmed repeatedly through this verification; currently 67/67 verified after this round's own report was registered
- [x] **(orchestrator-confirms)** The added cost is measured and recorded — orchestrator recorded 1.8 ms over 63 artifacts against a 1946 ms graph load, 0.09%; the contract states 2.2 ms over 62, 0.1%. Both are the same order and neither is load-bearing
- [x] Suite passes, `ruff`/`mypy` clean

**Tests:** Unit ✅ (matching bytes → no warning; one byte changed → warning naming it; absent document → no mutation warning), in `tests/test_lineage_v4_hardening.py`.

**Architecture:** ✅ change confined to `lineage/linter.py` (95.7% branch coverage). The check is read-only and offline, as the card's edge case requires. A root whose graph registers more than one repository resolves nothing — stated, and the `other_repository` census bucket exists for it.

**Notes:** This is the one card whose mechanism the rest of this verification leaned on: every `lint` run in all four reports carries the census, which is how "67 of 67 byte-verified" is a checkable claim rather than a sentence.

---

### IMPL-3: Bind an attempt across a carried-forward head — ✅ (route 2, route 1 refuted by execution)

**Status:** Route 1 was implemented, run and rejected on evidence; route 2 shipped, and the rejection is recorded in three places.

**DoD checklist:**
- [x] One route chosen, implemented, and the rejected one recorded with its reason — route 2. Route 1's rejection is measured, not asserted: relaxing the equality in `_apply_integration` to `heads_carried_into` turns the round-ordering test in `tests/test_lineage_v4_routing_contract.py` red, because that equality is also the middle of the three rules `start-impl/SKILL.md` composes into "open a round's attempts after the previous round's integration, never before" — which that file calls an ordering rule and not a preference — and `merge` is itself a carry-forward operation, so the traversal reaches the abandoned head. Recorded in `references/lineage-v4.md`, in the code comment at `_apply_integration`, and in the commit body of `99ef93a`
- [x] *(n/a — route 1 not taken)* the binds/refuses demonstration
- [x] Route 2: the contract states the stranding and the re-binding procedure, pinned by exact-string tests, scoped and mutation-checked — `### A concurrent head move strands every open attempt`: what goes wrong, why the relaxation was refused, the four-step re-bind, and the two consequences to expect (`attempt_count` one higher than the number of repairs; `BLIND_RETRY_REQUIRES_NEW_HYPOTHESIS` if the stranded attempt was tidied away first). Nine tests — four graph fixtures plus five contract pins
- [x] The two stranded attempts stay exactly as they are — `attempt_pc_d_proposal_root` and `attempt_pc_e_ingress_clock` are untouched at `integration_state: candidate`; no integration event on the ledger names either, so no route could have re-bound them
- [x] **(orchestrator-confirms)** `lint --root .` still returns `complete` — confirmed here, repeatedly
- [x] Suite passes, `ruff`/`mypy` clean

**Tests:** Unit ✅ ×4 graph fixtures (both halves of the gate failing; the re-bind end to end; the blind-retry trap; the round-ordering rule the same equality enforces) + 5 contract pins.

**Architecture:** ✅ **purity independently confirmed** — the whole diff to `lineage/projection_handlers.py` in `99ef93a` is seven comment lines and nothing else, so the projection is provably unchanged. That is a stronger proof than the byte-identical CLI comparison the guide's integration step asked for, and it does not depend on a probe being non-vacuous.

**Notes:** The shipped route contradicts this workstream's own recorded hypothesis, which states route 1. That is correct behaviour under "card conflicts with the code → trust the code", and every artifact a human reads says so — but the graph does not. See the finding below.

---

### IMPL-4: Put the undocumented capabilities in their descriptions — ✅

**Status:** One description edited; the other's premise was false at the base and got a regression guard instead of a "fix".

**DoD checklist:**
- [x] `impl-verify`'s description names the detached-legacy assessment mode — "Also supports a detached legacy assessment of one explicitly supplied old guide after an archive-to-fresh-root cutover, with its own preflight, delivery states and artifact naming — historical evidence only, never lineage-graph closure or `verified_resolved`". The edge case is honoured: it explicitly denies closure
- [x] *(premise false at base; guarded rather than fixed)* `legal-review`'s description names the self-delta re-run in its siblings' wording — it already did, and had since its creation commit. Verified independently, not taken from the card: `legal-review/SKILL.md:23` reads "Defaults to all 24 areas. Re-running when a previous report exists produces a delta report.", byte-identical to `ux-review/SKILL.md:15` and `conversion-review/SKILL.md:24`, and `git show 0d3d3d9:legal-review/SKILL.md` shows the same sentence at line 23 of the founding commit. The attempt's contribution is `SELF_DELTA_SENTENCE` in `tests/test_lineage_v4_routing_contract.py`, which pins all three so the parity cannot silently break
- [x] Every pre-existing trigger still present, checked on normalized whitespace — asserted by `SkillDescriptionCapabilityContractTests` against the whitespace-normalized frontmatter, which is what the card's edge case about YAML line breaks requires
- [x] The rule question from step 3 answered in one line with its reason — answered in the round's record: no new convention file was written, because the convention's home (`references/claude-md-template.md`) is owned by no workstream and the card itself says to surface the edit rather than make it
- [x] Both files under the 88,000-byte cap — `impl-verify/SKILL.md` and `legal-review/SKILL.md` are far below it
- [x] Suite passes

**Tests:** Unit ✅ ×7. The regression pin is the durable half here: a card premise that was false at the base produced a guard, which is a better outcome than the edit the card asked for.

**Architecture:** ✅ frontmatter only, both files inside the workstream's ownership.

---

### IMPL-5: Publish the type-check command with its scope caveat — ✅

**DoD checklist:**
- [x] The published command has no positional path and the override caveat sits beside it — `CLAUDE.md` Environment & Setup: `python3 -m mypy --cache-dir /tmp/claude-skills-mypy-cache` "(no positional path — one overrides `pyproject.toml`'s configured `files = ["lineage"]` scope and surfaces the ~98 pre-existing `tests/` errors this gate excludes)"
- [x] *(evidence re-established here)* Both forms demonstrated — clean without a path, noisy with one. The implementation report asserts the conclusion without output; this verification ran both: `python3 -m mypy --cache-dir …` → "Success: no issues found in 13 source files"; `python3 -m mypy lineage tests --cache-dir …` → "Found 97 errors in 11 files (checked 40 source files)". The literal `mypy .` form dies even earlier, on a duplicate-module error from the skills' `references/` symlinks, which only strengthens the caveat. This is one of the two bullets behind finding 4 of `art_pd_v5p_verify_20260728`; it is named there and not restated as a finding here
- [x] `references/quality-feedback-loop.md` states the shape without hard-coding this repository's configured file set — line 181: "**A path argument on an already-scoped type-checker/linter command** → overrides the project's configured file scope (e.g. a `files`/`include` setting) and surfaces out-of-scope pre-existing errors the gate excludes — a clean, correctly-scoped run reads as broken." Portable, no repository-specific flag
- [x] `CLAUDE.md` within its cap — 39,867 of 40,000
- [x] Suite passes

**Tests:** Integration ✅ (the published command run verbatim exits 0 on a clean tree — done in this verification's gate run). Unit ✅ (`wc -c`).

**Edge cases:** the card asked whether `ruff` and `coverage` are affected rather than leaving it implied — answered in the implementation report: `ruff` unaffected, `coverage` affected in the opposite direction. `pyproject.toml`'s `files` setting is unchanged ✅.

**Architecture:** ✅ and the same two reasons were propagated to `.github/workflows/tests.yml` as adjacent comments — "Two adjacent steps, two different reasons for the same missing argument" — which is the cross-guide collision with `case_2800e438b1e2ebe4e3a46cd6` landing coherently rather than one edit overwriting the other.

---

## Holistic audit

### Consistency across cards — ✅

The guide predicted two cross-guide collisions and both resolved cleanly: `CLAUDE.md`'s Environment & Setup paragraph carries IMPL-5's scope caveat *and* the v5-process cache redirection in one sentence, and `lineage/cli.py` carries IMPL-1's whitelist mechanism reused — not duplicated — by the pc-verify card. No two cards left contradictory rules.

### Regressions — ✅

590 tests pass; `ruff` and `mypy` clean; `./install.sh` clean; `lint --root .` complete. IMPL-3's projection change is comment-only, so no historical attempt, integration or case could have changed state, and none did — the two stranded attempts remain `candidate`.

### Missed aspects — ✅

All 5 findings of the guide's source report became cards and all 5 are implemented. The residual the round measured itself — the legacy-bootstrap handlers still forwarding the whole request dict without a whitelist — is already row 5 of `art_pd_impl_report_20260728`'s findings table and is deliberately not restated here; a reworded row would open a second case beside it.

### Implementation cleanliness — ✅ (with the round-wide clock defect noted in `art_pd_v5p_verify_20260728`)

No debug code, no commented-out blocks, no TODOs in the changed files. `merge-reviews/SKILL.md` gained documentation of the merged-review refusal at the round-3 merge — correct content, but it is one of the two files finding 2 of `art_pd_v5p_verify_20260728` reports as missing from the implementation report's Files-changed column.

### Quality metrics — ✅

`lineage/cli.py` 92.0% and `lineage/linter.py` 95.7% branch coverage — both well above the project's `fail_under=73`, and both the primary files this guide changed. `lineage/projection_handlers.py` at 70.3% is unchanged in substance (comment-only diff). Total 77.5%, up from 76.7%. Mutation tooling does not exist at tier 2; three probes were run here instead.

### Security & performance of new code — ✅

The whitelist mechanism makes the CLI *stricter*, refusing input it previously read past — a net reduction in silent-failure surface. `lint`'s per-artifact read is bounded by the number of registered artifacts, is read-only and offline, and was measured at well under 0.1% of a graph load. No new inputs, endpoints or authorization surfaces.

---

## Findings (sorted by severity)

The four round-wide findings of this verification round are recorded once, in
`art_pd_v5p_verify_20260728` (`docs/impl-guides/v5-process-verify-art_pd_v5p_verify_20260728.md`),
and are deliberately not reworded here. The row below is specific to this guide.

| # | Type | Severity | Source | Location | Problem | Recommendation |
|---|------|----------|--------|----------|---------|----------------|
| 1 | Provenance gap | 💡 low | IMPL-3 | `attempt_pcp_c_integration_window` on the lineage graph; `references/lineage-v4.md` `## Case-scoped attempts, integration proof, and partial verification` | The attempt's recorded `hypothesis_digest` fixes route 1 — "let an integration bind an attempt whose opening head is an ancestor of `current_refs` through the recorded head chain" — and route 1 was implemented, run and refuted by the suite; route 2 shipped. Every artifact a human reads records the change (the contract, a code comment, the commit body), but the graph does not: an attempt marked `implemented` and now `verified_resolved` carries a hypothesis describing work that was rejected. `attempt_progressed` has an `evidence_digest` over "what was run and what it showed" that could carry it, and nothing requires it to. A later reader resolving `hyp_abb5ec59081005a9` gets the disproved strategy with no marker. | Require `/start-impl` to record a route change in the attempt's final `attempt_progressed` evidence when the shipped strategy differs from the attempt's own hypothesis, and say in the contract that the hypothesis is what was tried, not necessarily what shipped. Do not mint a second attempt for it — the work is one coherent repair and `BLIND_RETRY_REQUIRES_NEW_HYPOTHESIS` exists to keep it that way. |

## Recommendation

✅ **Implementation complete** — all 5 cards implemented, 27 of 27 DoD points
met, every gate green at the verified ref, and the two cards whose evidence
mattered most (`lint` byte integrity, the ingress refusals) demonstrated by
execution against real state rather than accepted on report. This guide's
iteration can be closed.

## Case outcomes

| Case | Attempts | Observation | Evidence state | Case outcome | Reason / exact proof |
|------|----------|-------------|----------------|--------------|----------------------|
| `case_81ea1b57ec63ff54ac0b1381` | 1 (`attempt_pcp_a_ingress_keys`, `hyp_a94871da725899cd`) | not_observed | verified | verified_resolved | IMPL-1; `lineage/cli.py` `REVIEW_REQUEST_KEYS` + `unread_request_key_reasons`; live CLI reproduction → `REVIEW_VALUE_UNDER_WRONG_KEY:items:findings`, `status: invalid`, no ledger written; whitelist mutation-probed here |
| `case_bdd3428725abb0ddeef96fbc` | 1 (`attempt_pcp_b_artifact_integrity`, `hyp_b5ded8609055b7f7`) | not_observed | verified | verified_resolved | IMPL-2; `lineage/linter.py` `check_registered_documents`; live probe on this ledger → `ARTIFACT_BYTES_MUTATED:art_pd_r3_integration_20260728` as a warning, census 65/1, restored 66/0 |
| `case_4e0c85827db37be81461a3b9` | 1 (`attempt_pcp_c_integration_window`, `hyp_abb5ec59081005a9`) | not_observed | verified | verified_resolved | IMPL-3 route 2; `references/lineage-v4.md` `### A concurrent head move strands every open attempt` + 9 tests; `lineage/projection_handlers.py` diff is comment-only, so the projection is provably unchanged and the two stranded attempts are untouched |
| `case_f1ef2bc72386ee83175e9953` | 1 (`attempt_pcp_d_skill_descriptions`, `hyp_48a708a781d49e69`) | not_observed | verified | verified_resolved | IMPL-4; `impl-verify/SKILL.md` frontmatter names the detached-legacy mode; `legal-review/SKILL.md:23` verified byte-identical to its two siblings and present at the founding commit `0d3d3d9`, now pinned by `SELF_DELTA_SENTENCE` |
| `case_580f9e58bb86c1503f644878` | 1 (`attempt_pcp_e_mypy_scope`, `hyp_763a84d4125c6c64`) | not_observed | verified | verified_resolved | IMPL-5; `CLAUDE.md` Environment & Setup + `references/quality-feedback-loop.md:181` + `.github/workflows/tests.yml`; both forms run here — configured clean over 13 files, `mypy lineage tests` 97 errors in 11 files |

All five covered cases resolve, so the aggregate `verification_recorded`
outcome is `passed`. `outstanding_case_ids` before this run was all five guide
cases; after it, none. No case carries `history_incomplete`. No case stands at
three or more attempts — every one is at its first.

## Suggested CLAUDE.md Updates

### Known Issues Updates
- **RESOLVED — remove:** the five cases above. Re-derive both Known Issues sections from the graph after all four verification reports of this round, never by editing them in place.

### PI Additions
- **Gotchas:** a probe against a CLI refusal must supply enough of the request to *reach* the check it is probing. The first reproduction of the `ingest-review` key refusal returned `MISSING_REF:expected_graph_heads` and settled nothing — the same vacuity shape the round recorded twice already, met a third time here and caught by reading the output rather than the exit code.

### Pattern Clarifications
- **Lineage graph operation:** `lint`'s `document_integrity` census is what makes "N of N byte-verified" checkable. State that a clean check is told apart from one that resolved nothing by reading the census, not the status — a `complete` with `verified: 0` is not a clean ledger.

## Suggested Memory Updates

**feedback — a rejected route is worth more written down than a chosen one.**
IMPL-3 implemented the preferred route, ran it, watched the suite refute it, and
then spent its remaining effort recording *why* — in the contract, in a code
comment and in the commit. The value of that card is almost entirely in the
refutation.

**Why:** the next agent to read `_apply_integration` will see an equality that
looks over-strict and will be tempted by exactly the same relaxation. The comment
is what stops it, and it costs seven lines.

**How to apply:** when a preferred approach is refuted by execution, record the
refutation next to the code that invites it, not only in the report of the round
that discovered it.

## Next step

To generate a fix plan from this finding, run:
`/impl-guide docs/impl-guides/pc-process-verify-art_pd_pcp_verify_20260728.md`
with this exact verification artifact (`art_pd_pcp_verify_20260728`), its case
IDs, and the graph frontier this run leaves.
