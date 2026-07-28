# Implementation Verification Report

## Lineage
- **Project:** `project_claude_skills` / `github.com/mkoslacz/claude-skills`
- **Guide / attempts / cases:** `artifact_v5_plan_20260728` at `sha256:8c12b17403eecdaeea8ed6a25e02ef97c42aad72a4e1c6dd5c133ba32c6b303d`, producing run `run_v5_planning_20260728` / `attempt_v5_a_write_path`, `attempt_v5_b_exclusions`, `attempt_v5_c_reference_guards`, `attempt_v5_d_byte_budgets`, `attempt_v5_e_coverage_gate`, `attempt_v5_f_merge_match`, `attempt_v5_g_enumerations`, `attempt_v5_h_dump_artifact`, `attempt_v5_i_function_length` / all 16 guide cases; guide scope = the same 16; outstanding after this run `[]`
- **Verification run / artifact:** `run_v5_verify_20260728` / `artifact_v5_verify_report_20260728`. Its content digest is the one `register-artifact` binds from these finalized bytes; it is deliberately not restated inside them, because a digest written in after registration would break the binding it claims.
- **Verified ref set:** `repo_claude_skills` / `toolkit` → head/tree/content `sha256:44699a9cc2251beacca56d2f7c265f4997118995be6b6a47d6107638df6bf834`
- **Graph frontier:** `evt_28022b48f1f3f7da48745552` before the verify events; the postflight frontier is recorded by the closing `verification_recorded`
- **Authority:** only this report's passed `verification_recorded` event may set
  listed cases to `verified_resolved`; it is not merge, deploy, or live proof.

## Semantic retrieval
- **Semantic summary:** Verifies all 16 cards of the code-review-v5 remediation at `sha256:44699a9c…` — every write-path trust check now runs at the append that makes it authoritative, the `SKILL.md` byte budget holds across all 17 skills with zero headings lost in the three splits, the coverage floor gates in both directions, and the four functions the length finding named are all accounted for — with the three claims the handover refused to take on trust re-derived independently (the exclusion-narrowing guard mutation-probed, IMPL-7's purity re-run over 137 KB of byte-identical CLI output, `cli.parser`'s stays-whole justification read out of its own docstring); two new findings, neither in a card's scope.
- **Delivery state:** verified. This report's checks passed; it does not mean merged, pushed, or deployed.
- **Provenance:** guide `docs/impl-guides/v5-remediation-artifact_v5_plan_20260728.md@sha256:8c12b174…` (`verify-artifact` complete); implementation report `docs/impl-guides/v5-remediation-impl-artifact_v5_impl_report_20260728.md@sha256:58f96c6e…` (`verify-artifact` complete), resolved through `artifact_v5_impl_report_20260728`'s registered `document_ref`; verification — `python3 -m unittest discover -s tests -t .` → 445 OK; `python3 -m ruff check .` → clean; `python3 -m mypy` → clean (13 files); `coverage report` → 76.7% exit 0, exit 2 at `--fail-under=76.8` and at `95`; `./install.sh` → exit 0, 17 linked, 34 links; `lineage-v4.py lint --root .` → complete; `verify-snapshot` → complete before and after the gates.
- **Live/deployment boundary:** not checked — no deployment was made and no live URL was exercised. The implementation report states merged to local `main`, not pushed; this run neither confirms nor extends that.
- **Retrieval terms:** atomic graph genesis verification; write-time locator binding; `recorded_at` parent-chain refusal; exclusion-narrowing mutation probe; `SKILL.md` byte budget split; coverage `fail_under` gate demonstration; function-length threshold drift; temp-then-rename dump artifact

## Verification moment
- **Date:** 2026-07-28 14:56:23
- **Branch:** main
- **Commit:** 7e00fe642632677e61e3ceb97ca404f3c7678c7b — docs: triage the 17 unplanned process cases and add the closure plan
- **Impl guide:** `docs/impl-guides/v5-remediation-artifact_v5_plan_20260728.md`
- **Source reports:** `docs/audits/code-review-v5-art_code_review_v5_20260728.md` (`art_code_review_v5_20260728`, `verify-artifact` complete)
- **Reviewer:** Claude (impl-verify skill)
- **Toolkit version:** 1.23.0

## Dashboard

| Metric | Value |
|--------|-------|
| Total cards | 16 |
| ✅ Implemented | 15 (94%) |
| ⚠️ Partial | 0 (0%) |
| ❌ Not implemented | 0 (0%) |
| 🔀 Differently than plan | 1 (IMPL-3 — accepted) |
| 🗑️ No longer needed | 0 |
| Total DoD points | 87 |
| DoD points met | 87 (100%) — 86 as written, 1 by an accepted alternative |
| Tests required | 16 cards name test scenarios |
| Tests existing | 16 (100%) |
| Tests passing | 445 / 445 |
| Branch coverage (changed files) | 76.7% package-wide (gate `fail_under=73`) |
| Mutation score (changed files) | N/A — quality tier 2, no mutation tooling; 3 hand probes re-run here |
| New findings (holistic audit) | 2 |

## Completion score: 100%

(15 implemented + 1 implemented-differently-with-goal-achieved) / (16 − 0) × 100.

---

## Per-card verification

### IMPL-1: Make graph genesis one transaction — ✅

**Status:** Genesis and its receipt are one journaled batch under both locks; the two-transaction gap is closed.

**DoD checklist:**
- [x] Interleaving test with zero event files — `tests/test_lineage_v4_bootstrap.py` `test_a_competitor_winning_the_genesis_race_leaves_no_events_from_this_ingress`, plus `test_a_byte_identical_competing_genesis_does_not_absorb_this_receipt`
- [x] Same assertion for a `LedgerError` from the postflight — `test_a_refused_postflight_removes_the_whole_bootstrap_batch`
- [x] Successful bootstrap still yields the three events in parent order with one head — `test_bootstrap_ingest_commits_genesis_and_its_receipt_as_one_batch`
- [x] `recover-init` handles the new shape — `test_recover_init_completes_an_interrupted_three_event_batch`, `test_a_recovered_batch_must_match_the_shape_and_receipt_the_caller_asked_for`
- [x] Suite / ruff / mypy — 445 OK, both clean

**Tests:** Unit + integration present and passing. **Architecture:** `_initialize_ledger` / `init_ledger_with_receipt` (`lineage/model.py`) keep `init_ledger`'s signature; route chosen is the batch, not the rollback, and the docstring says why.

**Notes:** Case had 2 prior attempts on the validation-ordering hypothesis; this attempt's digests differ, as the card required.

---

### IMPL-2: Bind the document locator where the artifact's bytes are bound — ✅

**Status:** `register_finalized_artifact` binds the locator beside the digest check; the projection path is untouched.

**DoD checklist:**
- [x] Rejects an unadmitted revision and an unregistered repo key — `register_finalized_artifact` (`lineage/model.py`) calls `bind_document_ref`; `tests/test_lineage_v4_bootstrap.py` asserts `DOCUMENT_REF_REVISION_NOT_ADMITTED:document_ref` and `DOCUMENT_REF_REPOSITORY_NOT_ADMITTED:document_ref`, each with heads and file count unchanged
- [x] Valid registration still succeeds; existing registration tests pass unchanged — 445 OK
- [x] `_apply_artifact` unchanged, with the reason stated — `test_an_unbindable_locator_already_on_the_ledger_still_projects` carries it in its docstring
- [x] `lint --root .` complete — verified this run
- [x] Suite / ruff / mypy clean

**Tests:** Unit ×2 (refusals) + integration (real registration) present. **Architecture:** write-path only; the import is function-local with the cycle reason given.

**Notes:** All 34 historical artifacts still bind — `lint` is complete and all eight artifacts I spot-checked verify.

---

### IMPL-3: Put the provenance refusal behind the name callers reach — 🔀 (accepted)

**Status:** Goal achieved by the cheap route; one refusal string differs from the DoD's literal wording, deliberately and on the record.

**DoD checklist:**
- [x] Exactly one un-caveated public writer — `append_event` is absent from `lineage/__init__.py` `__all__` (asserted at runtime); `append_lifecycle_event` is exported and carries the full `PROVENANCE_EVENT_WRITERS` set
- [x] Absence test asserted by containment — `test_the_package_exports_one_append_writer_and_no_module_reaches_past_it` (AST-based, exception list by containment, no count)
- [~] Named-form refusal for the seven listed types — met for 7 of the 8 types in the set. `verification_recorded` is explicitly excluded at `lineage/model.py:1151` and answers `VERIFICATION_EVENT_REQUIRES_IMPL_VERIFY_WRITER` instead of `PROVENANCE_EVENT_REQUIRES_DEDICATED_WRITER:<type>:<command>`
- [x] Suite / ruff / mypy clean

**Deviation assessment — accepted.** The older string predates the boundary, is part of the published CLI contract, and three existing assertions pin it; the implementation report declares this under `## Deviations from plan`. The refusal still fires, still names its dedicated writer in prose, and the refusal set is *wider* than the DoD listed (8 types, including `findings_observed`). Following the card literally would have broken a published contract to gain nothing.

**Architecture:** ✅ Three layers preserved; `write_unchecked_event` still available for the divergent-worktree case.

---

### IMPL-5: Reject an append whose `recorded_at` precedes its parents — ✅

**Status:** Strict inversion refused at write time only, with the parent named in the error.

**DoD checklist:**
- [x] Refused with a named reason, no file written — `_require_recorded_at_not_before_parents`; `test_an_append_stamped_before_its_parent_is_refused_and_equality_is_accepted`
- [x] Equality accepted — same test
- [x] `lint` complete with the three inversions intact — verified this run (`complete`, 266 events)
- [x] A graph containing an inversion still projects — `test_a_parent_child_inversion_already_recorded_still_projects`
- [x] Suite / ruff / mypy clean

**Edge cases:** ✅ Genesis (no parents) returns early; ✅ multiple parents compare against the maximum (`test_the_latest_of_several_parents_decides_the_clock_refusal`); ✅ parsed instants, not strings (`_instant`), with `test_a_wall_clock_stamp_carrying_its_real_offset_is_compared_as_an_instant`; ✅ the error names the parent and both stamps.

**Notes:** The docstring records the operational procedure for a future-stamped head — the failure mode the implementation report raised as its finding 1, since closed by the pipeline-contract round's IMPL-5.

---

### IMPL-4: Guard `DEFAULT_EXCLUSIONS` against narrowing, by an attempt — ✅

**Status:** Defect confirmed absent at the ref; the deliverable is the guard, and the guard is real.

**DoD checklist:**
- [x] One test per enumerated narrowing route — 11 tests in `SnapshotExclusionNarrowingGuardTests` (`tests/test_lineage_v4_validation.py`): empty list, `None`, omits-every-default, some-defaults, path-prefix, absolute, `..` (leading and interior), backslash spelling, defaults-echoed, `.review-lineage`, plus a full-snapshot integration
- [x] Every assertion is containment — `assert_defaults_are_a_subset_of` uses `assertLessEqual` on sets; no hard-coded exclusion tuple anywhere in the class
- [x] Mutation probe performed **and re-run by this verification** — see below
- [x] Suite / ruff / mypy clean

**Independent mutation probe (this run, not the report's transcript):** on an isolated copy I replaced `for raw in (*DEFAULT_EXCLUSIONS, *caller_values):` with `for raw in (caller_values or DEFAULT_EXCLUSIONS):` — **7 of the 11 tests failed** (first failure: `'.review-lineage' not found in ['.claude']`); restored. The guard is not vacuous.

**Notes:** This case stood at **3 attempts**. The handover's warning — a third failure means the case needs a different hypothesis, not a retry — does not trigger: this attempt did not fail. Its hypothesis was correctly reframed away from "the code narrows" to "the behaviour rests on a movement record and nothing guards it", and that framing is what the probe above confirms.

---

### IMPL-6: Absence tests for the two newest shared references — ✅

**Status:** Both shared references asserted by absence across every `*/SKILL.md`.

**DoD checklist:**
- [x] A skill without the citation fails and the message names the directory — verified by probe below
- [x] `kickstart` exclusion is a named constant with its reason — `UNTRUSTED_CONTENT_EXCLUSIONS = frozenset({"kickstart"})`, plus `test_the_exclusion_set_names_only_skills_that_still_exist`
- [x] Containment direction; no `16`/`17` literal as an expected count — `required = all_skills - UNTRUSTED_CONTENT_EXCLUSIONS`
- [x] A second version-display variant fails and names both files — verified by probe below
- [x] Mutation probe performed for both — re-run here
- [x] Suite / ruff / mypy clean

**Independent mutation probe (this run):** (1) replaced one `references/untrusted-content.md` citation in `merge-reviews/SKILL.md` → failed, naming the directory. (2) added one trailing space to `product-review`'s version-display citation → `test_the_citation_line_has_exactly_one_variant` failed with `1 != 2`, printing both variants and every file under each. Restored.

---

### IMPL-12: Verify the inner `references` symlinks in the installer and in a test — ✅

**Status:** Installer fails loudly with a repair command; the test asserts all 17 and skips only on a `core.symlinks=false` checkout.

**DoD checklist:**
- [x] `install.sh` fails non-zero with a per-skill list and the repair command — `install.sh:30-50`, printing `rm -f … && ln -s ../references …`
- [x] `install.sh` succeeds and links all 17 on a healthy tree — run this session: exit 0, `17 skill(s) linked`, `34 link(s) across 2 agent(s)`
- [x] A test asserts the symlink for every `SKILL.md` directory — `SymlinkIntegrityTests.test_every_skill_has_a_resolving_references_symlink`
- [x] The test skips with a stated reason on a worktree checkout — skip path present and reached via an explicit detector, not a bare `except`
- [x] The skip path is documented in the docstring — module docstring lines 25-27 say the check is main-tree only and that a non-empty return means skip, never repair
- [x] Suite passes in the main tree; ruff and mypy clean

**Notes:** Verified from the main tree, as the card demands. `uninstall.sh`'s boundary is unchanged.

---

### IMPL-8: Give `SKILL.md` a byte budget, then split the three largest by area — ✅

**Status:** Budget stated and derived; three skills split; every area reachable; nothing summarized away.

**DoD checklist:**
- [x] Budget stated in bytes with a derivation and a named overflow target — `references/skill-byte-budget.md`: **hard cap 88,000 bytes**, argued from the combined invocation share (40,000 + 88,000 ≈ 32,000 tokens ≈ 16% of a 200,000-token window) and from a measured procedure-only floor
- [x] The three skills at or under budget — `conversion-review` 82,473; `legal-review` 46,337; `ux-review` 39,854 (all `wc -c`, all under 88,000)
- [x] The `start-impl` exception is written down with its reason — `## Named exception: start-impl`
- [x] Every area reachable, exactly one cited file each, and the file exists — verified programmatically: conversion 28/28 areas across 5 files, legal 24/24 across 6, UX 18/18 across 4; **zero** cited files missing on disk
- [x] Content moved, not summarized — **independently re-derived this run** by set-differencing headings between the pre-split commit (`abf69c3`) and the union of each `SKILL.md` with its new area files: conversion 74 headings → **0 lost**, legal 65 → **0 lost**, UX 55 → **0 lost**
- [x] Suite passes with no edit to `tests/test_lineage_v4_routing_contract.py` — that file was edited by workstream G for IMPL-13, not by D; D's hard constraint held
- [x] `./install.sh` clean and the new references resolve — exit 0, 17 linked; area files live in top-level `references/`

**Notes:** All 17 skills are now under the cap; the repo total is 526,822 bytes.

---

### IMPL-10: Calibrate the `CLAUDE.md` cap against measured per-round growth — ✅

**Status:** Both routes taken — an explicit allowance *and* spill-by-default — each argued from git history.

**DoD checklist:**
- [x] Per-round growth measured from git history, stated beside the number — `references/claude-md-template.md:60` names the exact `git log` command and the measurements
- [x] Allowance **and** the named default overflow target — curation target 36,000, hard cap 40,000, the 4,000 between them stated as a growth allowance; `references/post-report-apply.md:9-13` makes `docs/pipeline-notes.md` the default, not the exception
- [x] The existing "Why bytes, and why this number" argument updated, not contradicted — extended with `## Why the cap is not the target` and `### The mandatory post-report update spills by default`
- [x] Suite passes; the cap literal is pinned by `ClaudeMdBudgetTests.test_claude_md_is_within_the_cap_its_own_template_states`, which reads the number from the template rather than hard-coding it
- [x] The three CLAUDE.md-generating skills still cite the template with no per-skill edit

**Notes:** `CLAUDE.md` is 39,979 bytes — 21 under the cap. Card correctly did not touch `CLAUDE.md` itself.

---

### IMPL-9: Set the coverage floor and add diff coverage — ✅

**Status:** Floor set and justified; diff coverage added with no new dependency.

**DoD checklist:**
- [x] `fail_under` set and justified; the deferral comment replaced — `pyproject.toml:190-228`, `fail_under = 73`, "2.7 points below the measured TOTAL, not at it"
- [x] Below the floor fails, at the current level passes — **demonstrated both this run**: `coverage report` exit **0** at the configured 73; exit **2** at `--fail-under=76.8` (just above measured) and at `--fail-under=95`
- [x] Modules permitted below the floor named with figures and reasons — `pyproject.toml:211` onward
- [x] Diff-coverage gate on `pull_request` reporting changed-line coverage — `.github/workflows/tests.yml`, a separate step, scoped to `pull_request`, with `fetch-depth` set for the merge-base
- [x] `coverage run` + `coverage report` passes locally — 445 tests, 76.7%, exit 0
- [x] Caches directed outside the audited tree — `COVERAGE_FILE: ${{ runner.temp }}/.coverage`, `--cache-dir "${{ runner.temp }}/…"` for ruff and mypy
- [x] ruff and mypy clean

**Edge cases:** ✅ floor set below, not at, the measurement; ✅ `pull_request`-scoped with an explicit base; ✅ `__main__.py` omitted explicitly with the reason at `pyproject.toml:180-187`.

**Notes:** Diff coverage uses `coverage json` + `git diff --unified=0` — stdlib and `coverage` only, preserving the dependency-free property. The cache redirection is CI-only; the local-command half is the implementation report's own finding 5, already an open case.

---

### IMPL-11: Carry `Match` through the merge boundary — ✅

**Status:** `Match` added to the schema, the rule stated, all three sources named, pinned by a scoped test.

**DoD checklist:**
- [x] Schema carries `Match` and every example row shows a value — `merge-reviews/SKILL.md:232`
- [x] Verdict carried unchanged; a grouped row carries several without asserting case state — stated at `:238`, deliberately reusing the `Canonical case IDs` wording
- [x] All three sources named; `NO_INGRESS_MATCH_RECORDED` printed with its reason, never blank-or-guessed — `:238`, `:240`, `:296`
- [x] Exact-string test pinning the header, scoped between anchors, mutation-checked — `MergeReviewsMatchColumnContractTests` (`tests/test_lineage_v4_merge.py:390`), which explicitly asserts the cross-reference restatement is *absent* from the scoped slice so a pointer cannot satisfy the pin
- [x] Suite passes; no other skill's schema edited

**Notes:** The card named one site; the implementation found and fixed four. The scoping-against-a-cross-reference guard is exactly the repo's own recorded lesson about vacuous exact-string pins.

---

### IMPL-13: Derive `### Who runs this` from a criterion — ✅

**DoD checklist:**
- [x] `design-prototype` in the "Outside it by design" sentence with its reason — `references/lineage-v4.md:605`, "builds a design artifact, records no event and opens no case"
- [x] Both sides carry a written criterion — the criterion is stated *first*, before either list
- [x] A test asserts the two lists partition every `SKILL.md` directory, expected set derived from the filesystem — `test_the_two_lists_partition_every_skill_directory`
- [x] The existing `GRAPH_TOUCHING_SKILLS` pins still pass, updated for the new wording — the tuple stays explicit, as the card required
- [x] Mutation probe performed and recorded
- [x] Suite passes

**Notes:** The partition sentence itself is pinned, so the test is not a private convention of the suite.

---

### IMPL-14: Stop `CLAUDE.md` counting the `lineage/` modules by hand — ✅

**DoD checklist:**
- [x] `CLAUDE.md` names every `lineage/*.py` module or states its exclusion criterion, with no self-contradicting count — verified: the bullet lists all 11 modules plus "the two package entry points", totalling 13
- [x] A test derives the module set from the filesystem, expected set not hard-coded — `LineageModuleEnumerationTests.test_the_bullet_enumerates_exactly_the_modules_on_disk`, `…_entry_points_are_excluded_by_criterion_not_by_omission`, `…_stated_file_count_matches_the_package`
- [x] Mutation probe performed and recorded
- [x] `CLAUDE.md` within its cap — 39,979 / 40,000
- [x] Suite passes

**Notes:** The test lives in its own `tests/test_claude_md_enumerations.py`, not in the 2,854-line routing-contract file, as the card directed.

---

### IMPL-15: Re-derive the Known Issues sections from the graph — ✅

**DoD checklist:**
- [x] Every case ID under *Open cases on the graph* verified `open` via `project-cases`, count reported — the preamble records 64 cases re-derived on 2026-07-28, 16 bullets all `open`; **independently re-confirmed this run** for all 16 V5 IDs (all `complete` / `open`)
- [x] Every *Not graph cases* item verified to have no case, count reported — 7 items, stated in `docs/pipeline-notes.md`
- [x] Misfiled item moved with its case ID — `case_455dd908d327f9933de929f4` itself records the move
- [x] The re-derivation written down as a named step with its exact command — the Known Issues preamble carries both `project-cases` invocations and the "re-derived, never edited in place" rule
- [x] The reason no test performs this check is written down beside it — "**No test asserts these outcomes**: the ledger changes on every legitimate append"; pinned by `KnownIssuesDerivationTests`
- [x] `CLAUDE.md` within cap; suite passes

**Notes:** The card's own DoD is partly unsatisfiable through the graph alone — `project-cases` returns no problem/location text — which the implementation report raised as its finding 12 and is already an open case.

---

### IMPL-16: Quarantine a timed-out frame dump — ✅

**Status:** Temp-then-rename in place; failure path demonstrated live rather than assumed.

**DoD checklist:**
- [x] A failed render leaves no new `job.out` and any pre-existing one is byte-identical — **demonstrated this run** (below)
- [x] A successful render produces `job.out` as before — the rename is the only line touching `job.out` (`dump-frames.js:83`), reached only on `code === 0 && !timedOut`
- [x] Temp file removed on every failure path including an exception — `cleanupTmp()` in the failure, timeout and rename-failure branches
- [x] `generate-fig.js` cannot read the temporary file — **demonstrated by resolution path**: it reads explicit manifest-named paths (`page.file`, `manifestPath`) and never enumerates the dump directory, so a `.tmp-…` name is unreachable
- [x] The previous round's timeout behaviour unchanged — timer cleared first, `timedOut` checked before the exit code, 90 s justified at `:33-36` and overridable via `FRAME_TIMEOUT_MS` or `frameTimeoutMs`

**Live demonstration (this run):** in a scratch prototype with a pre-existing good `dump-probe.json`, `node tools/dump-frames.js` ran the real script; the child failed (dependencies install in the target prototype, not here), and afterwards the pre-existing dump was **byte-identical** (sha256 unchanged) and **zero** `.tmp-` files remained. This is the "scripted dry run" the card's edge case permits, and it exercised the real failure branch rather than a copy.

**Notes:** Temp name carries pid + random suffix, satisfying the concurrent-runs edge case.

---

### IMPL-7: Bind the function-length half of the size finding — ✅

**Status:** All four named functions accounted for; purity re-derived independently.

**DoD checklist:**
- [x] Each of the four under the threshold or carrying a written justification — measured by AST at the verified ref: `ingest_review` **147**, `_apply_artifact` **83**, `_apply_verification` **84**, `cli.parser` **209 with its justification in its own docstring**
- [x] `ingest_review` measurably shorter than 220, figure reported — **147** (guide measured 220; implementation reported 144; it has since grown 3 lines under the pipeline-contract round and is still well under the threshold)
- [x] Behaviour unchanged, proved byte-identical — re-derived independently, see below
- [x] Suite passes with no test edited to accommodate a rename; ruff and mypy clean
- [x] No module imports upward — ruff/mypy clean and the layering bullet's test passes

**Handover item 3 — `cli.parser` grew 191 → 209 and stays whole.** Its DoD binds it to "under the threshold **or** a written justification". The justification is present, in the docstring, at the symbol: 21 `add_parser` and 62 `add_argument` calls, one `return`, no branching, and the named risk of splitting (a registration helper written but never called). Growth accepted.

**Handover item 2 — the purity claim, re-derived.** The report's byte-identical claim was made at `sha256:815b4afe` and the ledger has grown since. Two things to report:

1. **The claim reproduces at IMPL-7's own boundary, substantively.** Running `010c596^` (pre-split) and `010c596` (post-split) against one fixed ledger: `lint` **byte-identical** (296 bytes, real counts — 217 events, 64 cases), `project-cases --root .` **byte-identical at 137,201 bytes**, `project-cases --case-id case_a3cdecf0…` **byte-identical** (2,073 bytes). Output of that size makes the probe non-vacuous.
2. **The same method cannot be re-run over the *current* ledger, and that is not an IMPL-7 defect.** My first attempt did exactly what the handover asked and produced identical 105-byte outputs on both sides — both were `{"status":"invalid","errors":["GUIDE_SOURCE_ARTIFACT_TYPE_MISMATCH"]}`. Pre-IMPL-7 code predates the `proposal` planning-source support added later by the pipeline-contract round, so it cannot project today's ledger at all. Reverse-applying the IMPL-7 diff onto the current tree also conflicts, for the same reason. An identical *error* on both sides proves nothing, so I discarded that probe rather than reporting it as a pass.

**Notes:** A fifth function has since crossed the threshold — see finding 1.

---

## Holistic audit

### Consistency across cards — ✅

No conflicts. The one cross-workstream collision the round hit — workstream A dropping `append_event` from `__all__` and breaking workstream F's import — was declared under `## Deviations from plan`, is already the implementation report's finding 7, and the two regions merged cleanly. The guide's "New Patterns" table matches what shipped: the byte-budget mechanism, the per-area `references/` shape, the absence-test shape (reused by both IMPL-6 and IMPL-12 in one file), write-to-temp-then-rename, and the write-time-only clock check.

### Regressions — ✅

445 tests pass (baseline 354, implementation reported 398; the pipeline-contract round accounts for the rest). `ruff` clean, `mypy` clean across 13 source files, `./install.sh` exit 0 with 17 skills and 34 links, `lineage-v4.py lint --root .` complete with zero errors and zero warnings over 266 events. `verify-artifact` complete for all eight artifacts checked. No existing feature broken.

### Missed aspects — ✅

The guide applied severity filter `low`, so all 16 v5 findings became cards and none was skipped. Nothing from the source review is unaddressed.

### Implementation cleanliness — ✅

No debug or WIP residue: zero `TODO`/`FIXME`/`XXX`/`pdb` hits across `lineage/`, `tests/`, `install.sh` and `design-prototype/tools/*.js`. No commented-out code. `CHANGELOG.md` and `version.txt` carry 1.23.0 and `CLAUDE.md` was updated in the same round. No migrations apply.

### Quality metrics — ✅

Branch coverage **76.7%** package-wide against `fail_under=73` — up from the 75.7% the review measured and marginally above the 76.5% the implementation reported. Per-module: `projection_handlers.py` 70.1%, `legacy_bootstrap.py` 73.2%, `resolver.py` 74.9%, all named in `pyproject.toml` as permitted-lower with reasons. No regression: no module changed this round sits below its recorded figure. Mutation tooling does not exist (tier 2) and its absence is not a gap; the three hand probes this verification re-ran are recorded per card above.

### Security & performance of new code — ✅

The new checks are all refusals on a write path that already holds a lock, so they add no unbounded work: the locator binding is one extra `load_graph` on a path that already reads the graph, and the clock check reuses parents already in memory for the CAS comparison. No new inputs cross a trust boundary, no new endpoints, no new loops or retries. `dump-frames.js`'s temp name uses pid plus a random suffix, so two concurrent runs cannot collide.

---

## Findings (sorted by severity)

| # | Type | Severity | Source | Location | Problem | Recommendation |
|---|------|----------|--------|----------|---------|----------------|
| 1 | Threshold drift | ⚠️ medium | IMPL-7 / holistic | `lineage/ingress.py` `ingest_findings`, `lineage/cli.py` `parser` | A fifth function crossed the 150-line threshold after IMPL-7 closed its four. `ingest_findings` is **155 lines** at the verified ref and carries no stays-whole justification, so the length half of the finding has silently reopened at a new site. It also falsifies a claim in shipped code: `cli.parser`'s docstring asserts "It is the one function in `lineage/` over the 150-line threshold", which is no longer true. The growth came from the pipeline-contract round (`1bb2b73`, `d646b8c`), not from IMPL-7. | Split `ingest_findings` at a named seam or give it a written justification, and correct `cli.parser`'s docstring sentence to state the criterion rather than a count of one — the same enumeration-drift fix IMPL-13/14 applied to prose, now needed inside a docstring. |
| 2 | Stale measurement | 💡 low | IMPL-8 / holistic | `references/skill-byte-budget.md` `## Named exception: start-impl` | The named exception argues from a measured figure that has drifted: it states `start-impl/SKILL.md` is **69,474 bytes**; at the verified ref it is **76,688**. The exception's reasoning still holds (no area list, procedure-only) and the file remains under the 88,000 cap, so nothing is mis-permitted — but a budget document whose own measurement is stale is the failure mode this workstream existed to fix. | Restate the figure, or express the exception by criterion rather than by byte count, so it cannot drift — matching the derivation-over-enumeration pattern IMPL-13 and IMPL-14 introduced. |

Both findings are new. Neither duplicates the 12 already ingested from the implementation report's own findings table (producer keys `artifact_v5_impl_report_20260728:finding-N`), which this run did not re-open.

## Recommendation

✅ **Implementation complete** — all 16 cards implemented, DoD fully accounted for, no critical findings, no regressions. The iteration can be closed. The two findings above are new observations outside this guide's scope and need a review to observe them before they can be planned.

## Case outcomes

| Case | Attempts | Observation | Evidence state | Case outcome | Reason / exact proof |
|------|----------|-------------|----------------|--------------|----------------------|
| `case_90ded47282637a0fc9000cb4` | 2 | open | verified | verified_resolved | IMPL-1; `tests/test_lineage_v4_bootstrap.py` race/postflight/recovery tests; suite 445 OK at `sha256:44699a9c…` |
| `case_fc74fd0276d61a22b0baf5e2` | 3 | open | verified | verified_resolved | IMPL-2; `register_finalized_artifact` binds via `bind_document_ref`; both refusal tests; `lint` complete |
| `case_8b8803ac6f63ef2cfee25bde` | 1 | open | verified | verified_resolved | IMPL-3; `append_event` absent from `__all__` (asserted at runtime); AST containment test |
| `case_d1fa0471f47501c5e1be7fb8` | 1 | open | verified | verified_resolved | IMPL-5; `_require_recorded_at_not_before_parents`; refusal/equality/multi-parent/projection tests |
| `case_8649476f85e85e6bd722eb35` | 3 | open | verified | verified_resolved | IMPL-4; 11 containment tests; mutation probe re-run by this verification — 7/11 fail when the union breaks |
| `case_369f4aefa244ccb875e17e18` | 1 | open | verified | verified_resolved | IMPL-6; `tests/test_shared_reference_integrity.py`; both mutation probes re-run here |
| `case_a3cdecf0dc328dfdf46bfea2` | 1 | open | verified | verified_resolved | IMPL-7; AST measurement of all four functions; purity re-derived byte-identical over 137,201 bytes |
| `case_5914e0e9bfbcdae01c0351c9` | 1 | open | verified | verified_resolved | IMPL-8; `wc -c` on all 17 skills under 88,000; heading set-difference zero across three splits |
| `case_9e987f16332f253db77146b3` | 1 | open | verified | verified_resolved | IMPL-9; `fail_under=73`; gate demonstrated exit 0 at 73, exit 2 at 76.8 and 95 |
| `case_e62765376dd99d6fec794b3e` | 1 | open | verified | verified_resolved | IMPL-10; 36,000 target + 4,000 allowance + spill-by-default, measured from git history |
| `case_8d66cd3c051904aa0f6b7fdf` | 1 | open | verified | verified_resolved | IMPL-11; `Match` in the schema at `merge-reviews/SKILL.md:232`; anchor-scoped pin |
| `case_d4b857a4dd58641ef91438b5` | 1 | open | verified | verified_resolved | IMPL-12; `install.sh` check with repair command; `./install.sh` exit 0, 17 linked |
| `case_65e5d1a4174a939a0f61f6b4` | 1 | open | verified | verified_resolved | IMPL-13; `design-prototype` placed with its reason; filesystem-derived partition test |
| `case_7320c2b3179dc25f9c0526eb` | 1 | open | verified | verified_resolved | IMPL-14; `tests/test_claude_md_enumerations.py` derives the module set from disk |
| `case_455dd908d327f9933de929f4` | 1 | open | verified | verified_resolved | IMPL-15; re-derivation step and command in the Known Issues preamble; 16/16 IDs re-confirmed `open` this run |
| `case_544360841d535bf5075f8e5f` | 1 | open | verified | verified_resolved | IMPL-16; temp-then-rename; failure path demonstrated live, pre-existing dump byte-identical, zero temp files left |

Aggregate outcome `passed`: all 16 covered cases resolve, and `outstanding_case_ids` is empty.

**On the two cases at three attempts.** `case_8649476f85e85e6bd722eb35` and `case_fc74fd0276d61a22b0baf5e2` each carry three attempts. The escalation rule applies to a case standing at three *without* `verified_resolved`; both resolve here on evidence this run re-derived independently, so neither is reported as a scoping problem. Worth recording why each took three: both earlier attempts on `case_8649476f…` hypothesised that the code narrowed the defaults, which was false, and the third attempt succeeded only by reframing the case as "working behaviour rests on a movement record and nothing guards it". `case_fc74fd02…`'s first two attempts named "the two remaining bare sites" and fixed the wrong ones; the third found the site nobody had named. In both, the third hypothesis was categorically different from the first two — which is the condition the anti-loop guard exists to force.

## Suggested CLAUDE.md Updates

### Known Issues Updates
- **REMOVE all 16 bullets** under *Open cases on the graph* — every one is `verified_resolved` by this verification's `verification_recorded` event. This is the first time these bullets may be removed: the preamble's own rule is that only a `verified_resolved` case leaves the list.
- **Rewrite the preamble sentence** "All 16 were implemented in 1.23.0 and every one is still `open`" — it is now false. Replace with the fact that code review v5's 16 cases are `verified_resolved` by `artifact_v5_verify_report_20260728`, and re-run the two `project-cases` commands to re-derive the section, as that same preamble instructs.
- **ADD finding 1** (`ingest_findings` at 155 lines with no justification, and `cli.parser`'s docstring claiming it is the only one) once a review observes it — it is not a case yet, so it belongs under *Not graph cases* until then.

### Pattern Clarifications
- **Key Conventions → Writing Skills:** the byte-budget rule now has a second failure mode worth naming — the exception text itself carries a measured figure that drifts (finding 2). State that a budget exception is expressed by criterion, not by a byte count.

### New Patterns to Document
- **Anchor-scoped exact-string pins that assert the cross-reference is absent.** `MergeReviewsMatchColumnContractTests` does something the existing Gotcha only implies: it asserts the restating sentence is *not* inside the scoped slice, so a pointer provably cannot satisfy the pin. That is a stronger guard than "scope between two anchors" and is worth naming as the shape to copy.

## Suggested Memory Updates

Nothing personal or preference-shaped emerged that is not already recorded. `feedback_question_defaults` was load-bearing again — the 88,000-byte cap, the 4,000-byte allowance and `fail_under=73` are each argued from measurements — and `feedback_inspect_first` matched this run's method of re-deriving claims rather than accepting transcripts. Both are accurate as written.

## Next step

All 16 cases resolve and no critical finding remains, so the next step is an
independent delta measurement rather than another fix plan:

`/redo-code-review` in a **new session**, with this exact verification artifact
`artifact_v5_verify_report_20260728`, verification run `run_v5_verify_20260728`,
the 16 case IDs above and the graph frontier this report's
`verification_recorded` leaves, measuring against `art_code_review_v5_20260728`.
The two findings in `## Findings` need that review — or another scoped one — to
observe them before `/impl-guide` can plan either.
