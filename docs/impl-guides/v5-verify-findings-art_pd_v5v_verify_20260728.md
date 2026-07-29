# Implementation Verification Report

## Lineage
- **Project:** `project_claude_skills` / `github.com/mkoslacz/claude-skills`
- **Guide / attempts / cases:** `artifact_v5_verify_plan_20260728` at `sha256:5ea1a790c3611e9c01f7c8cfb79773e53815a713069e7e45e8658a325f2d3859`, producing run `run_v5_verify_plan_20260728` / `attempt_v5v_a_function_length`, `attempt_v5v_b_budget_exception` / `case_1eda1e9a0463317ed38d741c`, `case_967e49ac035d1c25ab02ef0e`; guide scope 2; outstanding before this run 2, after it 0
- **Verification run / artifact:** `run_pd_v5v_verify_20260728` / `art_pd_v5v_verify_20260728`
- **Verified ref set:** `repo_claude_skills` / `toolkit` → head, tree and content digest all `sha256:b68e01fb82d5d5c0424551bda5ad9a3d9b06e99d6e90a9b3d7faa917884a954e`
- **Graph frontier:** `evt_pd_pcp_verification_recorded` before this report's verify events
- **Authority:** only this report's passed `verification_recorded` event may set
  listed cases to `verified_resolved`; it is not merge, deploy, or live proof.

## Semantic retrieval
- **Semantic summary:** Verifies the two v5-verification-finding cards at `sha256:b68e01fb…` — the function-length rule restated as an AST-derived criterion (an independent AST walk finds exactly one function in `lineage/` at or over 150 lines, `cli.parser` at 225, and it carries the justification), the split proved pure by running the pre-split and post-split code over a copy of the real ledger with four byte-identical substantive outputs, and the byte-budget exception restated by criterion with its measurement dated; the scan the second card's DoD asked for was performed here and is negative.
- **Delivery state:** verified. `verified` means this report's checks passed; it does not mean merged, pushed, or deployed.
- **Provenance:** guide `docs/impl-guides/v5-verify-findings-artifact_v5_verify_plan_20260728.md`@`sha256:b68e01fb…`; implementation report `docs/impl-guides/process-debt-impl-art_pd_impl_report_20260728.md`@`sha256:22226b72e5ac1c28640a9491746445f0d906de160e884ff7e496db402a459c2b`; verification — 590 tests OK (6 of them `tests/test_lineage_v4_function_length.py`), `ruff` clean, `mypy` clean over 13 files, coverage 77.5%, `lint --root .` complete with `document_integrity` 68/68 verified, plus the purity probe recorded below.
- **Live/deployment boundary:** not checked for deployment; nothing was pushed, merged upstream or deployed by this run. No live URL exists.
- **Retrieval terms:** function length criterion derived by AST; stays-whole justification at the symbol; pre/post-split byte-identical CLI output; byte-budget exception by criterion; dated measurement not a standing claim

## Verification moment
- **Date:** 2026-07-28 22:40:48
- **Branch:** main
- **Commit:** 6cc72e836d6b554c0c03ac1f395955f074d7ce39 — docs: record the process-debt round's implementation report and round-3 receipt
- **Impl guide:** docs/impl-guides/v5-verify-findings-artifact_v5_verify_plan_20260728.md
- **Source reports:** docs/impl-guides/v5-remediation-verify-artifact_v5_verify_report_20260728.md (the guide's source); docs/impl-guides/process-debt-impl-art_pd_impl_report_20260728.md (the attempt's implementation report)
- **Reviewer:** Claude (impl-verify skill)
- **Toolkit version:** 1.24.0

## Dashboard

| Metric | Value |
|--------|-------|
| Total cards | 2 |
| ✅ Implemented | 2 (100%) |
| ⚠️ Partial | 0 (0%) |
| ❌ Not implemented | 0 (0%) |
| 🔀 Differently than plan | 0 |
| 🗑️ No longer needed | 0 |
| Total DoD points | 11 |
| DoD points met | 11 (100%) — one met by evidence re-established during this verification, annotated at IMPL-2 |
| Tests required | 2 cards name test scenarios; 1 requires a new test file |
| Tests existing | 1/1 (`tests/test_lineage_v4_function_length.py`, 6 tests) |
| Tests passing | 590 / 590 |
| Branch coverage (changed files) | `ingress.py` 79.8%, `cli.py` 92.0%; 77.5% total |
| Mutation score (changed files) | N/A — quality tier 2. The card's own AST check carries a mutation-derived regression pin |
| New findings (holistic audit) | 0 |

## Completion score: 100%

(2 implemented + 0 partial) / (2 − 0) × 100.

---

## Per-card verification

### IMPL-1: Account for the fifth function over the threshold — ✅

**Status:** `ingest_findings` split from 155 to 127 lines at the admission seam its sibling already uses; `cli.parser`'s docstring restated as a criterion; a derived AST check bought so this cannot drift again.

**DoD checklist:**
- [x] `ingest_findings` is under the threshold, and the figure is reported — **measured independently here**: 155 lines at `22709ce^`, 127 at `22709ce`. It went under rather than taking the justification route, which the card explicitly allowed either way
- [x] `cli.parser`'s docstring no longer asserts a count a sixth function would falsify — `lineage/cli.py:118` now reads "…in `lineage/` at or over the 150-line threshold is either split at a named…", a criterion rather than "it is the one function over the threshold"
- [x] Every function in `lineage/` at or over 150 lines is enumerated by AST and its disposition stated — **re-derived independently**: an AST walk over all 13 `lineage/*.py` files at the verified ref returns exactly one, `lineage/cli.py:100 parser` at 225 lines, and it carries the stays-whole justification in its own docstring. No other function is at or over the threshold
- [x] The check's expected set is derived from the source, never hard-coded — `tests/test_lineage_v4_function_length.py`, and `test_the_derived_set_is_read_from_the_source_not_assumed_empty` exists precisely so a rule over an empty set cannot pass by accident. That is the same class of guard the project's own enumeration-drift lesson asks for
- [x] Behaviour unchanged, proved the way this repository proves a refactor pure — **re-run independently over a copy of the real 360-event ledger**, comparing `22709ce^` against `22709ce` (the split commit alone, not `HEAD`, so nothing from a later card is folded in):

  | Command | Result | Output size | Non-vacuity |
  |---|---|---|---|
  | `lint --root <copy>` | BYTE-IDENTICAL | 288 B each, exit 0 | real JSON, `"artifacts": 68` |
  | `project-cases --root <copy>` | BYTE-IDENTICAL | 197,716 B each, exit 0 | full case projection |
  | `project-cases --root <copy> --case-id …` | BYTE-IDENTICAL | 1,896 B each, exit 0 | real case row with `absent` |
  | `resolve --root <copy> --request …` | BYTE-IDENTICAL | 215 B each, exit 11 | projection-derived `STALE_GRAPH_HEAD` naming the actual head |

  Three of the four are unambiguous. The fourth is weaker and is reported as such: both sides return the same `stale` result, which *is* projection-derived — it computed and named `actual_graph_heads` — but it stops before the deeper checks, so it proves less than the other three. It is included for completeness, not as the load-bearing evidence.
- [x] Suite passes with no test edited to accommodate a rename; `ruff` and `mypy` clean — 590 OK, both clean. The split used private helpers, so `lineage/__init__.py`'s `__all__` is untouched, which is what the card's edge case asked for

**Tests:** Unit ✅ 6 in the new file, including `test_quoting_the_marker_in_the_body_does_not_count_as_declaring_it` — whose docstring records it as "the defect the mutation probe found, pinned so it cannot come back". That is a probe that changed the implementation rather than confirming it, which is the outcome a probe is for.

**Architecture:** ✅ `lineage/ingress.py` and `lineage/cli.py`, both inside the workstream's ownership. The extracted helpers stay inside the atomic ingress path, so the atomicity the card's edge case protects is intact — and the byte-identical projection above is the evidence for that, not an assertion.

**Notes:** Two commits, refactor then fix, per the project's rule for an extracted mechanism. That the round-1 cherry-pick took only one of them for a *different* workstream is already row 2 of `art_pd_impl_report_20260728`'s findings table; this workstream's pair both landed, which the 127-line measurement above confirms.

---

### IMPL-2: State the `start-impl` carve-out by criterion — ✅

**Status:** The exception now leads with the criterion and keeps the byte count only as a dated snapshot that explicitly disclaims being a standing claim.

**DoD checklist:**
- [x] The exception is stated by criterion and stays true without editing when `start-impl` grows — "`start-impl/SKILL.md` is **deliberately not split**, and the exemption rests on its body's shape, not a byte count: it has no area list… The criterion holds regardless of size — it stays true as long as the body remains one procedure rather than growing an area list — so it needs no edit when the file grows again." It also extends: "A second named exception, should one ever be needed, extends the same test rather than inventing a different one", closing the card's second edge case
- [x] Any retained figure is dated and marked as a measurement — "Measured 76,688 bytes on 2026-07-28 — … That is a snapshot, not a standing claim: an earlier version of this section quoted 69,474 bytes and was already 7,214 bytes stale by the time this was corrected. Re-run `wc -c start-impl/SKILL.md` for the current count rather than trusting either number." **This mechanism is already being exercised**: the file finished the round at 86,090 bytes, so the dated figure went stale inside the same day — and reads as history rather than as a false claim, which is exactly what the card bought
- [x] *(evidence re-established here)* The file scanned for other inlined figures of the same kind, result reported including the negative — no registered artifact carries the scan, so this verification performed it. Every other size figure in `references/skill-byte-budget.md` is **still exact** at the verified ref: `ux-review` 39,854 = 39,854; `legal-review` 46,337 = 46,337; `conversion-review` 82,473 = 82,473 (quoted twice, once in the band survey and once as the cap's demonstrated floor). The remaining figures are not measurements of a current file — 166,391 is `conversion-review` *before* the split, +27,439 and +36,586 are historical deltas, 40,000 and 88,000 are the caps themselves. The band survey additionally carries "At the ref where this budget was written", a temporal qualifier present since the founding commit `43f20b3`, so the `conversion-review` figure the card's edge case singles out is already framed as a measurement. **Negative result: nothing else in the file needs the same treatment.** The missing report is one of the two bullets behind finding 4 of `art_pd_v5p_verify_20260728`; it is named there and not restated as a finding here
- [x] The 88,000-byte cap itself is untouched — confirmed, still 88,000, and its two derivations are unchanged
- [x] Suite passes; no test pinned the exception text before the edit and none broke after it — 590 OK

**Tests:** Unit ✅ — the stated criterion is true of `start-impl/SKILL.md` at its current size (one continuous procedure, no area list, 86,090 bytes, under the 88,000 cap).

**Architecture:** ✅ single file, inside the workstream's exclusive ownership.

**Notes:** The round separately recorded that `start-impl/SKILL.md` at 97.8% of its cap trips the budget document's own escalation criterion. That is row 12 of `art_pd_impl_report_20260728`'s findings table and is deliberately not restated here.

---

## Holistic audit

### Consistency across cards — ✅

The two cards share no file and no rule. IMPL-1's `lineage/cli.py` edit is a docstring in `parser`; the cross-guide collisions on that file (pc-process IMPL-1's whitelist, pc-verify IMPL-1's inventory) are in different functions and all three landed without conflict — `cli.py` is at 92.0% branch coverage after all three.

### Regressions — ✅

590 tests pass; `ruff` and `mypy` clean; `lint --root .` complete. The split is proved behaviour-preserving by the four-command byte-identical comparison above rather than by the suite alone.

### Missed aspects — ✅

Both findings of the guide's source report became cards and both are implemented. Nothing from that report was dropped.

### Implementation cleanliness — ✅ (with the round-wide clock defect noted in `art_pd_v5p_verify_20260728`)

No debug code, no TODOs, no commented-out blocks in either changed file. The new test file carries docstrings explaining what each pin protects, including one recording a defect its own mutation probe found.

### Quality metrics — ✅

`lineage/ingress.py` 79.8% and `lineage/cli.py` 92.0% branch coverage; total 77.5% against `fail_under=73`. The new `tests/test_lineage_v4_function_length.py` adds 6 tests and its mechanism tests exercise the checker itself against synthetic over-threshold functions, so the check is covered rather than merely present.

### Security & performance of new code — ✅

No new inputs, endpoints or authorization surfaces. The AST check runs only in the test suite, never at runtime. The split changes no I/O and no ordering — proven by the byte-identical projection.

---

## Findings (sorted by severity)

None. The round-wide findings of this verification round are recorded once, in
`art_pd_v5p_verify_20260728`
(`docs/impl-guides/v5-process-verify-art_pd_v5p_verify_20260728.md`), and its
finding 4 already names IMPL-2 of this guide; restating it here would open a
second case beside it.

## Recommendation

✅ **Implementation complete** — both cards implemented, 11 of 11 DoD points met,
no findings. This guide's iteration can be closed.

## Case outcomes

| Case | Attempts | Observation | Evidence state | Case outcome | Reason / exact proof |
|------|----------|-------------|----------------|--------------|----------------------|
| `case_1eda1e9a0463317ed38d741c` | 1 (`attempt_v5v_a_function_length`, `hyp_ee9c5a6b522f5a99`) | not_observed | verified | verified_resolved | IMPL-1; independent AST walk over `lineage/*.py` returns exactly one function ≥150 lines (`cli.py:100 parser`, 225) and it carries its justification; `ingest_findings` 155 → 127 lines; purity re-proved by four byte-identical substantive CLI outputs over a copy of the real ledger; `tests/test_lineage_v4_function_length.py` 6/6 |
| `case_967e49ac035d1c25ab02ef0e` | 1 (`attempt_v5v_b_budget_exception`, `hyp_90021f3d96f0ac68`) | not_observed | verified | verified_resolved | IMPL-2; `references/skill-byte-budget.md` `## Named exception: `start-impl`` states the exemption by criterion with the measurement dated and disclaimed; scan for other inlined figures performed here and negative — `ux-review` 39,854, `legal-review` 46,337, `conversion-review` 82,473 all still exact |

Both covered cases resolve, so the aggregate `verification_recorded` outcome is
`passed`. `outstanding_case_ids` before this run was both guide cases; after it,
none. No case carries `history_incomplete`. Neither case stands at three or more
attempts — both are at their first.

## Suggested CLAUDE.md Updates

### Known Issues Updates
- **RESOLVED — remove:** both cases above. Re-derive both Known Issues sections from the graph after all four verification reports of this round, never by editing them in place.

### PI Additions
- **Gotchas:** a purity probe needs its *own* non-vacuity check, and reading the byte count is not enough — a usage error and a real projection can both be four figures. This verification's first three attempts at the pre/post-split comparison were vacuous (a missing launcher twice, a shell-quoting slip once) and all three reported "BYTE-IDENTICAL" over 0-, 288- and 985-byte outputs. Check the exit code *and* the first characters of the output before believing a byte comparison.

### Pattern Clarifications
- **Writing Skills:** the byte-budget exception is now the toolkit's worked example of "state an exception by criterion, keep the measurement as dated history". Its own dated figure went stale inside one day and stayed honest, which is the argument for the pattern.

## Suggested Memory Updates

**feedback — a derived check is worth more than the fix it guards.** IMPL-1's
durable output is not the 28 lines removed from `ingest_findings`; it is the AST
walk that will notice the sixth function. The card offered "split it or justify
it" and separately suggested the check as optional; the check is what stops this
case recurring for a third time.

**Why:** the same defect had already been fixed once by naming four functions,
and a fifth crossed the threshold within days — the enumeration, not the
function, was the defect.

**How to apply:** when a finding is "this list is out of date", prefer buying the
derivation over correcting the list, and say so when the card leaves it optional.

## Next step

No findings to plan from this report. The next step for this guide's cases is
`/redo-code-review` in a new session with this exact verification artifact
(`art_pd_v5v_verify_20260728`) and its case scope, or — for the round as a whole
— `/impl-guide` over `art_pd_v5p_verify_20260728`, which carries the four
round-wide findings.
