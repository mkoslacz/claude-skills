# Code Review — Full Audit v5 (Delta)

## Audit metadata
- **Date:** 2026-07-28 07:30:00
- **Branch:** main
- **Commit:** `69d0a62a0c9c7627db05bd4415af81b96154bcfc` — chore: record the round 2 integration and register the implementation report (plus uncommitted `CLAUDE.md` / `docs/pipeline-notes.md` edits, recorded as `evt_cr_v5_movement`)
- **Previous audit:** v4 from 2026-07-27 (`art_code_review_v4_20260727` @ `sha256:457fe530…c065ece`, run `run_code_review_v4_20260727`, audited ref `sha256:cc437f67…63c00c3d`)
- **Reviewer:** Claude (redo-code-review skill)
- **Toolkit version:** 1.22.0

## Source lineage
- **Audited ref set:** `repo_claude_skills` / `toolkit` → `sha256:756ac186258d3198f82e1f10daef7e43ae477acc815992f0c986a2c53d712a4a` (head = tree = content digest), 140 in-scope entries, `verify-snapshot` → `complete`
- **Graph frontier at preflight:** `evt_cr_v5_movement`; resolver `redo-code-review` → **complete**, 0 warnings
- **Planned review run / artifact:** `run_code_review_v5_20260728` / `art_code_review_v5_20260728`
- **Routing note:** preflight first returned `STALE_CODE_HEAD:audited_ref_set` with exactly one graph head. A verified snapshot of the tree (`756ac186…`) differed from `current_refs` (`10a57318…`), so this is out-of-pipeline movement, not a stale request. Recorded as `evt_cr_v5_movement` (`manual_hotfix`, empty `attempt_ids` / `case_ids`, receipt `artifact_cr_v5_move_20260728`) before the audit began. It claims no repair.
- **Authority:** only the `review_ingested` event and its receipt bind this document's content digest, ref set, frontier and producer-key → case mapping. This Markdown is never amended after hashing.

## Change Dashboard

### Severity breakdown

| Metric             | v4 | v5 | Delta | Trend |
|--------------------|----|----|-------|-------|
| Critical           | 2  | 1  | −1    | ↓     |
| Medium             | 9  | 11 | +2    | ↑     |
| Low                | 5  | 4  | −1    | ↓     |
| **Total findings** | 16 | 16 | 0     | →     |

### Overall trend

**Improving** — with the arithmetic stated plainly, because the headline count hides it.
By the stated metric (critical + medium) this is 11 → **12**, marginally worse.
Three things make the direction right anyway:

1. **All 16 v4 cases are `verified_resolved` on the graph** — the first round in this
   repository's history where a whole audit closed. Fix rate 100%, regression rate 0%.
2. **Six of the 16 new findings are audit-depth gain in code that did not change since
   v4** (`recorded_at`, the 166 KB skill, the merge `Match` column, `install.sh`,
   `### Who runs this`, a graph case documented as not being one). Those are findings
   v4 should have had; the codebase did not degrade into them.
3. **Two more are deliberate, documented deferrals from this very round** — the missing
   coverage threshold and the 6-byte `CLAUDE.md` headroom were both self-reported by the
   implementation and verification runs before this audit opened.

What actually changed underneath: the first automated quality gate in the project's
history, branch coverage measured at all for the first time, a LICENSE, 20 annotated
tags, the untrusted-content boundary written once and cited 16 times, `model.py` down
52%, and the shell removed from the Node tools. Areas rated ❌ went 3 → **1**.

### Flow of statuses

| Status                | Count | Findings |
|-----------------------|-------|----------|
| Verified resolved     | 16    | all v4 cases — exact graph evidence in `evt_v4_verification_recorded`, see table below |
| Not observed          | 1     | #4 snapshot exclusions (`case_8649476f85e85e6bd722eb35`) — defect absent at this ref; closure still requires an attempt |
| Improved              | 0     | — |
| Persists              | 3     | #1 `init_ledger` two transactions; #2 artifact locator unbound; #3 `append_event` half-guarded |
| Worsened              | 0     | — |
| Regression            | 0     | no case that was `verified_resolved` has returned |
| New (in new code)     | 6     | #6 absence tests, #7 function length, #9 coverage threshold, #10 CLAUDE.md headroom, #14 "eight modules", #16 truncated `job.out` |
| New (in old code)     | 6     | #5 `recorded_at`, #8 skill size, #11 merge `Match`, #12 `install.sh` symlinks, #13 `Who runs this`, #15 case documented as non-graph |
| Removed w/code        | 0     | — |

### Additional metrics

| Metric                                  | v4       | v5       | Delta |
|-----------------------------------------|----------|----------|-------|
| Files analyzed (snapshot scope)         | 128      | 140      | +12   |
| `lineage/` source lines                 | 7,197    | 7,845    | +648  |
| Tests                                   | 333      | 354      | +21   |
| Test runtime                            | 21.5 s   | 37.6 s   | +16.1 |
| Areas OK                                | 8        | 8        | 0     |
| Areas needing improvement               | 12       | 14       | +2    |
| Areas with problems                     | 3        | 1        | −2    |
| Branch coverage (`lineage/`)            | not measured | 75.7% | new   |
| Mutation score                          | N/A      | N/A      | —     |
| Fix rate (verified resolved / previous total)  | — | **100%** (16/16) | — |
| Regression rate (regressions / fixed)          | — | **0%** (0/16)    | — |
| New code defect rate (new-in-new / total)      | — | **38%** (6/16)   | — |
| Audit depth gain (new-in-old / total)          | — | **38%** (6/16)   | — |

Measured this run: `python3 -m unittest discover -s tests -t .` → **354 tests, OK, 37.6 s**;
`python3 -m ruff check .` → **All checks passed!**; `python3 -m mypy` → **Success: no issues
found in 13 source files**; `python3 -m coverage run -m unittest … && coverage report` →
**TOTAL 75.7%**, 4,001 statements / 1,810 branches. All four gate caches were directed
outside the tree so the audited snapshot stayed clean.

---

## Summary

The remediation round did what it said: every one of the 16 findings from v4 is
`verified_resolved` on the graph, the project has an automated quality gate for the first
time, and the three worst-rated areas — DevOps, quality feedback loop, prompt quality —
all moved off ❌. What remains at the top is unchanged and known: `ingest_review` still
bootstraps and appends its receipt as **two transactions**, so a competitor landing
between them leaves a half-initialized graph behind an `appended: false`. The other
persistent pair is the same shape as before — an artifact's bytes are bound but its
locator revision is not, and the provenance boundary is still three layers with a
half-guarded public middle. The genuinely new material is mostly *measurement the
previous audit did not take*: `recorded_at` is validated for shape and never against the
parent chain (three inversions exist on this very ledger), `conversion-review/SKILL.md` is
**166 KB** — four times the hard cap this toolkit imposes on `CLAUDE.md` and the largest
per-invocation context cost in the repository — and `install.sh` still cannot detect the
one failure mode the project's own Gotchas call silent. Direction is right; the debt that
is left is now mostly about the toolkit measuring itself with the instruments it hands to
everyone else.

## Findings (sorted by severity)

| # | Area | Severity | Status | First observed | Location | Problem | Recommendation |
|---|------|----------|--------|----------------|----------|---------|----------------|
| 1 | 14. Concurrency, 15. Data Integrity | ❌ crit. | Persists | `artifact_root_code_review_20260726_v2` / `run_root_code_review_20260726_v2` @ `sha256:8a1d389e…` | `lineage/ingress.py` `ingest_review` (`init_ledger` call, then `append_event`) | `case_90ded47282637a0fc9000cb4`. Bootstrap and the review receipt are still **two transactions**. The dry-run (`build_graph([*bootstrap_events, …])`) closed the malformed-input half, but the bootstrap lock is released when `init_ledger` returns, so a competitor that appends in the gap makes the receipt raise `StaleGraphHead` — the function returns `appended: false` while `project_registered` + `repository_registered` sit on disk. A postflight `LedgerError` produces the same state. On an append-only ledger the recovery is manual. | Journal both as one batch through the existing initialization transaction, or roll the bootstrap back when the receipt append raises. Two attempts have failed on this; the next one needs a different root cause than "validate earlier". |
| 2 | 15. Data Integrity | ⚠️ med. | Persists | `artifact_root_code_review_20260726_v2` / `run_root_code_review_20260726_v2` @ `sha256:8a1d389e…` | `lineage/model.py` `register_finalized_artifact` | `case_fc74fd0276d61a22b0baf5e2`. The writer digests the file and never validates the event's `document_ref` revision, so an artifact recorded at a revision absent from the graph is accepted. Every guide, report and receipt — including this one — enters this way. The bare `validate_document_ref` inside `_apply_artifact` is *not* the site: it is on the projection path and must stay bare, or every historical locator is retro-validated on each `load_graph`. | Call `bind_document_ref` beside the digest check in `register_finalized_artifact`, write-time only. `lineage/locator.py` already exports it and `ingress.py` already uses it. |
| 3 | 2. Architecture, 9. Maintainability | ⚠️ med. | Persists | `artifact_v3_verify_report_20260727` / `run_v3_verification_20260727` @ `sha256:7ae66e02…` | `lineage/__init__.py` `__all__`, `lineage/model.py` `append_event` vs `append_lifecycle_event` | `case_8b8803ac6f63ef2cfee25bde`. Three layers, the middle one public and half-guarded: `append_event` is exported in `__all__` carrying only the `verification_recorded` refusal, while `append_lifecycle_event` holds the real `PROVENANCE_EVENT_WRITERS` refusal set. A new in-tree caller reaching for the public name bypasses the boundary silently. The docstring says this is deliberate, which makes it a documented hazard rather than an accident, but not a guarded one. | Either move the refusal down and give the test harness an explicit internal writer (`write_unchecked_event` already exists for the divergent-worktree case), or drop `append_event` from `__all__` and export only `append_lifecycle_event`. |
| 4 | 5. Security, 15. Data Integrity | ⚠️ med. | Not observed | `artifact_root_code_review_20260726_v2` / `run_root_code_review_20260726_v2` @ `sha256:8a1d389e…` | `lineage/snapshot.py` `_normalise_exclusions` | `case_8649476f85e85e6bd722eb35`. Re-checked at this ref: caller exclusions are unioned with `DEFAULT_EXCLUSIONS` and cannot narrow them. **The defect is absent — this is not proof of a fix.** The case is open because both prior attempts failed and the working code arrived via an attemptless movement record, which the contract says never stands in for work. | One attempt over this case at the current head, then `/impl-verify`. Do not close it on movement-delivered code. |
| 5 | 15. Data Integrity, 12. Observability | ⚠️ med. | New (old code) | this run — `art_code_review_v5_20260728` / `run_code_review_v5_20260728` @ `sha256:756ac186…` | `lineage/model.py` `seal_event` (`RFC3339_PATTERN.fullmatch`, `setdefault("recorded_at", utc_now())`) | `recorded_at` is caller-supplied and checked only for RFC3339 shape — never against the parent event's timestamp, never against now. The parents are already loaded for the CAS check, so the comparison is available and unused. **Three parent→child inversions exist on this ledger today** (`evt_v4_verify_run` 09:00:12Z under a parent at 09:41:00Z, `evt_v4_plan_artifact` 21:30:01Z under 21:35:00Z, and this run's own movement run at 07:27:00Z under a parent stamped 09:00:12Z). Root cause of the first two: hand-authored events written with local wall-clock time labelled `Z`. This audit sorted the ledger by `recorded_at` and reconstructed a false history before falling back to the parent chain. | Reject an append whose `recorded_at` precedes the maximum of its parents' — a one-line comparison in `seal_event`/`_append_event` where the parents are already in hand. Consider refusing a caller-supplied value outright: `setdefault(…, utc_now())` already produces the correct one. |
| 6 | 4. Tests & Coverage, 23. Evaluation | ⚠️ med. | New (new code) | this run — `art_code_review_v5_20260728` / `run_code_review_v5_20260728` @ `sha256:756ac186…` | `tests/` (no file), `references/untrusted-content.md`, `references/version-display.md` | Both fixes span 16 and 17 sites and neither has a test. Verified by hand this run: 16 of 17 skills cite `untrusted-content.md` (`kickstart` the stated exclusion) and 17 of 17 cite `version-display.md`. **Nothing fails** when a skill added tomorrow carries no citation, or when the version-display line re-drifts into a second variant — the exact five-variant decay 1.22.0 undid. This repository's own documented guard for a multi-site fix is an absence test across every file that could hold the pattern, and `tests/test_lineage_v4_artifact_names.py` already implements that shape for the naming rule. Independently surfaced by the verify report (finding 1). | Add a test asserting the citation is present in every `*/SKILL.md` except `kickstart`, and that the version-display citation line hashes to exactly one value across all 17. Assert the **containment direction**, never equality against a hard-coded 16 — the same reason `tests/test_lineage_v4_planning_window.py` does. |
| 7 | 16. File Size, 9. Maintainability | ⚠️ med. | New (new code) | this run — `art_code_review_v5_20260728` / `run_code_review_v5_20260728` @ `sha256:756ac186…` | `lineage/ingress.py` `ingest_review` (220), `lineage/cli.py` `parser` (191), `lineage/projection_handlers.py` `_apply_artifact` (160) / `_apply_verification` (156) | v4 finding 11 named file size **and** function length and listed `ingress.py`; IMPL-11's DoD bound only `model.py`'s size and `cli.main`. `case_a9d349f30749ddcfe980bf98` is `verified_resolved` on the file-size half, which is decisively met (2,774 → 1,410). Four functions of ≥150 lines remain and `ingest_review` is now the package's longest at **220**, up from the 217 the guide measured — it grew during the round that closed its case. Only `cli.parser` carries a written justification for staying whole. Independently surfaced by the verify report (finding 3). | One card per function with a named seam, or an explicit recorded decision that function length is not tracked here. `ingest_review` has an obvious seam at the preflight/validation block versus the event-construction block. |
| 8 | 19. Context Management, 22. LLM Costs, 16. File Size | ⚠️ med. | New (old code) | this run — `art_code_review_v5_20260728` / `run_code_review_v5_20260728` @ `sha256:756ac186…` | `conversion-review/SKILL.md` (166,391 bytes), `legal-review/SKILL.md` (78,578), `ux-review/SKILL.md` (72,034), `start-impl/SKILL.md` (69,474) | `references/claude-md-template.md:10` sets a **hard cap of 40,000 bytes** on `CLAUDE.md` and argues the number from measured per-line cost. No equivalent budget exists for a `SKILL.md`, and `conversion-review/SKILL.md` is **4.2× that cap** — the single largest context cost in the repository, loaded in full on every invocation. Four skills exceed the cap the toolkit enforces on the file it calls its largest per-session cost; the 17 total **650 KB**. v4 rated a 56 KB `CLAUDE.md` medium and the fix worked; nothing measures the artifacts that are three times bigger. | State a byte budget for `SKILL.md` in the same place and unit as the `CLAUDE.md` cap, then apply the mechanism that already worked: move the per-area checklists of `conversion-review`, `legal-review` and `ux-review` into `references/` files the skill cites per area, so an invocation loads the procedure plus the areas it was asked for. |
| 9 | 17. Quality Feedback Loop | ⚠️ med. | New (new code) | this run — `art_code_review_v5_20260728` / `run_code_review_v5_20260728` @ `sha256:756ac186…` | `pyproject.toml` `[tool.coverage.report]`, `.github/workflows/tests.yml` *Branch coverage* | Tier 2 is measured but not gated: no `fail_under`, and no diff-coverage gate on PR or pre-push. `references/quality-feedback-loop.md` lists **both** branch coverage and diff coverage as tier 2, and `references/review-areas.md:127` scores "thresholds not configured" as medium by this project's own rule. The deferral is documented with a good reason — nothing had ever measured the package, so any number would have been a habit — and the first real figures now exist: TOTAL 75.7%, `projection_handlers.py` 69.8%, `legacy_bootstrap.py` 73.2%, `resolver.py` 74.7%. The reason to defer has therefore expired. | Set `fail_under` slightly below the measured TOTAL (73 is one honest choice) and name the modules allowed to sit lower. Add diff coverage on changed lines, which is the signal that actually catches an untested new branch — a package-wide floor never will. |
| 10 | 19. Context Management | ⚠️ med. | New (new code) | this run — `art_code_review_v5_20260728` / `run_code_review_v5_20260728` @ `sha256:756ac186…` | `CLAUDE.md` (39,994 bytes), `references/claude-md-template.md:10` | The 40,000-byte hard cap now leaves **6 bytes** of headroom, down from the 48 the verification run measured — the mandatory post-report update of that very run consumed 42 of them, and this audit's own mandatory update has to fit in 6. A cap that the process maintaining the file breaches every cycle forces a curation pass per round instead of per quarter. Independently surfaced by the verify report (finding 2), and this run reproduced the mechanism by hitting it. | Either raise the cap with a stated per-round growth allowance derived from measured update sizes, or state in the template that the mandatory post-report update spills to `docs/pipeline-notes.md` **by default** rather than by exception. |
| 11 | 21. Output Parsing & Validation | ⚠️ med. | New (old code) | this run — `art_code_review_v5_20260728` / `run_code_review_v5_20260728` @ `sha256:756ac186…` | `merge-reviews/SKILL.md:232` (findings table header) | The merged-report row schema is `# / Source / ID / Canonical case IDs / Area / Severity / Location / Problem / Recommendation` — **no `Match` column**. `extended-code-review/SKILL.md:244` emits `Match` and this skill emits `Status`, both carrying the `regression` verdict that `### Root-review ingress` defines as a distinct matching outcome. Merge is the boundary where planning consumes reviews, so a regression flag is dropped exactly where it changes what gets prioritised. Distinct from the missing-source case: this is the missing sink. | Add `Match` to the merged findings schema and require it to carry each source observation's verdict unchanged. A row grouping several cases carries several verdicts; that is presentation grouping and still asserts nothing about case state. |
| 12 | 11. DevOps & Deployment | ⚠️ med. | New (old code) | this run — `art_code_review_v5_20260728` / `run_code_review_v5_20260728` @ `sha256:756ac186…` | `install.sh:26-50`, `tests/` (no file) | `install.sh` links the 17 skill directories and never checks the inner `{skill}/references` symlink that makes every shared rule resolve. A checkout with `core.symlinks=false` materializes all 17 as 13-byte regular files containing `../references`, the index still at mode 120000, and **`git status` reports clean** — so `untrusted-content.md`, `lineage-v4.md`, `review-areas.md` and `version-display.md` silently stop resolving inside every skill while nothing looks wrong. This project's Gotchas call the failure silent and name `[ -L {skill}/references ]` as the check; no code and no test runs it. Verified intact in the main tree this run — by hand, again. | Add the loop to `install.sh` (it already iterates the same directories) and fail loudly with the repair command. Add a test asserting `Path(skill, "references").is_symlink()` for every directory holding a `SKILL.md` — and note in it that the check is main-tree only, because a Claude Code worktree reproduces all 17 failures for a correct repository. |
| 13 | 1. Code Quality, 18. Prompt Quality | 💡 low | New (old code) | this run — `art_code_review_v5_20260728` / `run_code_review_v5_20260728` @ `sha256:756ac186…` | `references/lineage-v4.md` > `### Who runs this` | IMPL-16 replaced the stale four-skill enumeration in the opening sentence with a category so it could not drift again. One section down the same paragraph still enumerates: ten graph-touching skills, then six deliberately outside — **16 of 17**. `design-prototype` appears in neither list, having been added in 1.19.0 after the paragraph was written. Confirmed genuinely outside the graph, so this is a documentation gap and not a routing one — but it is the identical drift the card was fixing, surviving one section below the fix. Independently surfaced by the verify report (finding 5). | Add `design-prototype` to the "Outside it by design" sentence with its reason (it builds a design artifact, records no event, opens no case). Better: derive the ten from a criterion the way IMPL-1 derived its citation list, so the sentence cannot go stale a third time. |
| 14 | 1. Code Quality, 19. Context Management | 💡 low | New (new code) | this run — `art_code_review_v5_20260728` / `run_code_review_v5_20260728` @ `sha256:756ac186…` | `CLAUDE.md:191` | The sentence introduced by IMPL-11 reads "`lineage/` is eight modules" and then enumerates **ten** (`schema`, `projection_handlers`, `model`, `ingress`, `resolver`, `snapshot`, `locator`, `projection`, `cli`, `legacy_bootstrap`). The package holds **thirteen** `.py` files; `linter.py` — 64 lines, the module behind every `lint` call in the contract — is named nowhere. A count contradicted by its own list, in the file loaded into every session. | Say "ten modules plus `linter.py` and the two package entry points", or drop the count and keep the layering, which is the part that carries information. The layering claim itself was verified correct this run by walking every import. |
| 15 | 1. Code Quality, 19. Context Management | 💡 low | New (old code) | this run — `art_code_review_v5_20260728` / `run_code_review_v5_20260728` @ `sha256:756ac186…` | `CLAUDE.md` > *Not graph cases — no review has observed these, so nothing can plan them* | The bullet "The provenance boundary exists only at the CLI layer" sits under a heading asserting no review has observed it. It **is** a graph case — `case_8b8803ac6f63ef2cfee25bde`, open, first observed by `artifact_v3_verify_report_20260727` / `run_v3_verification_20260727`. The heading's whole purpose is to tell a planner what cannot be planned, so a plannable case filed under it is the one error that section cannot afford. Present at v4 and not caught then. | Move it to *Open cases on the graph* with its case ID. Then re-derive the whole section against `project-cases` rather than by hand — this run found one misfile out of twelve bullets, which is a rate, not an incident. |
| 16 | 8. Defensive Coding | 💡 low | New (new code) | this run — `art_code_review_v5_20260728` / `run_code_review_v5_20260728` @ `sha256:756ac186…` | `design-prototype/tools/dump-frames.js:51-71` | IMPL-4 bounded the child render at 90 s, kills it, clears the timer first and checks `timedOut` before the exit code — all correct. What it cannot do is stop the killed child leaving a **truncated `job.out`** on disk, which a later `generate-fig.js` reads as good. Deleting it is not the fix: a re-run that times out would then destroy a previously good dump. The implementation reported this itself rather than papering over it. Independently surfaced by the verify report (finding 4). | Write the dump to a temporary path and rename on success. A partial file then cannot be mistaken for a complete one, and a failed re-run cannot destroy a good prior dump. |

Status values: Verified resolved, Not observed, Improved, Persists, Worsened,
Regression, New (new code), New (old code), Removed w/code, Adopted.

`First observed` was read from
`python3 references/lineage-v4.py project-cases --root . --case-id {case_id}` and taken
from each case's `earliest_observation`. No cell was inferred from a filename, a version
number or the previous report. Rows 5–16 open cases at ingest, so they report **this
run's own identifiers** — that is the correct answer, not a blank. `last_ingress_match`
was checked for all four carried cases: three read `exact` against
`artifact_code_review_20260727_v3` and one carries `NO_INGRESS_MATCH_RECORDED`
(`case_8b8803ac6f63ef2cfee25bde`, admitted through `findings_observed` rather than a
review ingress). **No row is marked `Regression`** — that verdict requires a
`verified_resolved` case returning, and the graph records none.

## Verified resolved since v4

All 16 cases opened by `art_code_review_v4_20260727` closed in one round. Evidence for
every row: verification artifact `artifact_v4_verify_report_20260728`, run
`run_v4_verify_20260728`, verified ref `sha256:10a57318…c87049338`, event
`evt_v4_verification_recorded` (aggregate outcome **`passed`**).

| Case ID | Area | Was | Exact verification evidence |
|---------|------|-----|-----------------------------|
| `case_1122c119a6d24c153dab0f24` | 18. Prompt Quality | ❌ crit. — no untrusted-content boundary in any skill | IMPL-1 DoD 5/5. `references/untrusted-content.md` + 16 citations, `kickstart` excluded on a stated criterion; 17/17 symlinks intact |
| `case_4aa68fb19a7b523f10a925ec` | 17. Quality Feedback Loop | ❌ crit. — no CI, lint, formatter or type checker | IMPL-2 DoD 6/6. `ruff check .` exit 0, `mypy` exit 0, 354 tests OK, workflow YAML parsed, one named `ignore` with its reason |
| `case_04a142f9e124f1ce592d90c0` | 5. Security | ⚠️ med. — `execSync` built by string interpolation | IMPL-3 DoD 4/4. Zero `execSync`, zero `shell:`; independent injection fixture produced no execution and no marker |
| `case_817f0e54deaf061ee2cca3ad` | 8. Defensive Coding | ⚠️ med. — child render awaited with no timeout | IMPL-4 DoD 5/5. SIGKILL timer, clear-first, timeout checked before exit code, 90 s justified and overridable two ways |
| `case_313bed4d000ace0cdfd0fed5` | 13. Dependency Management | ⚠️ med. — three npm deps, no manifest or lockfile | IMPL-5 DoD 6/6. `package.json` with three pinned deps + `engines.node >= 22`, lockfile committed, no `node_modules` |
| `case_499b2414f959ecb8e68c5f8c` | 19. Context Management | ⚠️ med. — `CLAUDE.md` 56 KB, 33 bullets in one sub-section | IMPL-6 DoD 5/6. 62,972 → 39,952 bytes; the observed 33-bullet sub-section is 5; bullet set-difference vs `298218d` = 0 lost |
| `case_37a67b42607e88c408380fef` | 18. Prompt Quality | ⚠️ med. — 1,229-line contract with no index | IMPL-7 DoD 4/4. Independent body-vs-index diff: 28 headings, 28 entries, empty difference both ways |
| `case_f15396e732dd070b79e4029d` | 11. DevOps & Deployment | ⚠️ med. — semver policy with no git tags | IMPL-8 DoD 7/8, one deviated upward. 20 annotated tags, zero lightweight; `git tag … head -1` = `v1.22.0` = `version.txt` |
| `case_eaf6f72478eaafcc763c6c62` | 13. Dependency Management | ⚠️ med. — public repo with no LICENSE | IMPL-9 DoD 4/4. `LICENSE` diffed against canonical MIT — exactly one differing line, the copyright |
| `case_09537015f6383f2b16d93551` | 4. Tests & Coverage | ⚠️ med. — branch coverage never measured | IMPL-10 DoD 4/4. Per-module branch figures reproduced independently, `TOTAL 75.7%`, CI surfaces the report |
| `case_a9d349f30749ddcfe980bf98` | 16. File Size & Bloat | ⚠️ med. — `model.py` 2,774 lines | IMPL-11 DoD 7/7. `model.py` → 1,410; 20 handlers extracted, 0 left; stdlib-only proved by AST walk; `lint`/`project-cases`/`resolve` JSON byte-identical vs `298218d`. **File-size half only — see finding 7** |
| `case_50d66abd355ac13756d14412` | 3. Duplication | 💡 low — version-display copied into 17 skills, 5 variants | IMPL-12 DoD 4/4. One citation variant × 17, byte-identical; per-skill `Display target` clauses preserved |
| `case_7b5ea1ca058c5a202bb15e6b` | 4. Tests & Coverage | 💡 low — 2,825 bytes of JSON on the test run's stdout | IMPL-13 DoD 4/4. stdout measured at **0 bytes**; four further `main([` sites swept and all already redirected |
| `case_be52143cce277140a89eafed` | 8. Defensive Coding | 💡 low — `readFileSync` `length` option Node ignores | IMPL-14 DoD 5/5. `openSync`/`readSync(…,8,0)`/`closeSync` in `try`/`finally`; short-file guard |
| `case_c108fef233f55bab990a0279` | 7. Error Handling | 💡 low — `sips` failure swallowed by an empty catch | IMPL-15 DoD 5/5. Zero empty catches in `tools/`; ENOENT branch names the platform requirement |
| `case_7c88968d5c5def28bbfc6725` | 1. Code Quality | 💡 low — contract's opening sentence named 4 of 10 skills | IMPL-16 DoD 5/5. Opening sentence reads "every graph-touching skill". **One section down is finding 13** |

## Details per area

### 1. Code Quality & Clean Code — ⚠️
Naming stays intention-revealing across the split (`ref_set_is_current_or_carried_forward`,
`_normalise_exclusions`, `bind_document_ref`) and the docstring discipline survived the
refactor intact — `append_lifecycle_event`'s docstring now carries the full
provenance-establishing criterion with both of its deliberate exceptions named, which is
the best single piece of prose in the package. No dead code, no commented-out code, no
`TODO`/`FIXME`/`HACK` anywhere in `lineage/`, `tests/`, `design-prototype/tools/` or the
shell scripts (the only hits are review checklists describing TODOs as a thing to look
for). `ruff` passes clean on the whole repository, unscoped. All three findings in this
area are documentation drift in files that describe the code (13, 14, 15) — the same class
v4 finding 16 belonged to, at a lower per-item cost but a higher count.

### 2. Architecture & Design — ⚠️
The 1.22.0 split landed well. `schema.py` (closed vocabularies, error types, validators)
sits below `projection_handlers.py` (twenty `_apply_*` handlers mixed into `Graph`) below
`model.py` (envelope, CAS, writers), and **the layering claim was verified rather than
assumed** — every `from .` import in the package was walked this run, and no module
imports upward. `model.py` re-exporting the schema vocabulary keeps
`from lineage.model import …` as the single import site, so the split cost callers nothing.
`resolver.py` and `legacy_bootstrap.py` defer a few imports into function bodies to break
cycles, and `pyproject.toml` disables `PLC0415` by name with exactly that reason — a
disabled rule with a written justification is the right shape. The one architectural
defect is finding 3: a three-layer append path whose public middle carries one refusal out
of eight.

### 3. Duplication & Shared Mechanisms — ✅
The `references/` mechanism is now used everywhere it should be. 11 shared files;
`untrusted-content.md` cited by 16 skills and `version-display.md` by all 17, each as a
one-line citation with a skill-specific clause beside it — measured this run, one
byte-identical citation variant. The five-variant drift v4 measured is gone. `run()` in
`generate-fig.js` and `run_cli` in the projection tests are both single helpers replacing
three call sites, which is the project's own Rule of Three applied. The mechanism's
remaining weakness is that nothing *enforces* it (finding 6), which is a test gap rather
than a duplication one.

### 4. Tests & Coverage — ⚠️
354 tests, all passing, 37.6 s, one command, zero stdout pollution (measured: the
`2>/dev/null` output that carried 2,825 bytes at v4 is now 0). Branch coverage exists for
the first time: **75.7%** over 4,001 statements and 1,810 branches, per-module with
`precision = 1` so `legacy_bootstrap.py` cannot be flattered by a package average. The
test pyramid is appropriate — these are fast in-process unit and integration tests over a
local file format, with no E2E layer to invert. Two gaps: no absence test for the two
newest shared references (finding 6), and the least-covered module is now
`projection_handlers.py` at **69.8%**, which is the file the round created — 546 branches
with 180 partial. `__main__.py` at 0.0% is a three-line entry point and not worth chasing.

### 5. Security — ✅
The Node tools are materially safer than at v4: no `execSync`, no `shell:` option
anywhere, every argument passed as an array through one `execFileSync` helper, and the one
deletion done with `fs.rmSync` instead of a composed `rm -f`. `_normalise_component` and
`_normalise_exclusions` still reject absolute paths and `..` in every segment, callers can
extend but never narrow `DEFAULT_EXCLUSIONS`, `os.walk(followlinks=False)` prevents symlink
escape, and digests are recomputed rather than trusted. No hardcoded secrets. The CI
workflow is clean: `permissions: contents: read` with a stated reason, `pull_request`
rather than `pull_request_target`, no secrets referenced, no third-party actions.
`install.sh`/`uninstall.sh` still refuse to touch a symlink that does not point into this
repo. Finding 4's defect is absent at this ref.

### 6. Performance — ✅
Nothing here is hot. The largest operation is a full graph load and lint over **191
events** in **0.78 s** real, and `project-cases` renders 110,983 bytes of JSON in the same
order of time. Test runtime grew 21.5 s → 37.6 s, which tracks +21 tests and the larger
ledger, not a complexity change. No N+1 pattern, no quadratic scan worth flagging at this
size.

### 7. Error Handling & Resilience — ✅
The Python side fails closed with machine-readable reasons (`SNAPSHOT_CHANGED:{path}`,
`STALE_CODE_HEAD:audited_ref_set`, `PROVENANCE_EVENT_REQUIRES_DEDICATED_WRITER:…`) rather
than bare exceptions, and the resolver's five statuses map to five deterministic exit
codes. The empty `catch` v4 found in the Node tools is gone along with three more the
implementation discovered in the same directory; the `sips` path now distinguishes ENOENT
from a real failure and quotes `e.stderr`. The two remaining broad handlers are both
deliberate and both annotated: `inspect_legacy_ledger`'s `except GraphError: pass` is the
classification path where an unloadable graph is the expected input, and
`retrieval-eval.py:835` is a marked final boundary. Three `contextlib.suppress(OSError)`
sites replaced bare `try/except/pass` during the lint sweep.

### 8. Defensive Coding — ⚠️
`lineage/` bounds what it should: no `while True`, no unbounded recursion, CAS with an
advisory lock and a durable recovery journal, and a snapshot walk that cannot follow a
symlink out of the tree. The frame-render child is now bounded at a justified, overridable
90 s that is derived from the inner navigation bound rather than picked — and the killed
child can no longer be counted as a success, because `timedOut` is checked before the exit
code. What remains is finding 16: the bound is correct, but its artifact is not quarantined.

### 9. Readability, Modularity & Maintainability — ⚠️
The split materially improved this. `model.py` at 1,410 lines is readable end to end for
the first time, and `cli.main` is a `SUBCOMMAND_HANDLERS` lookup plus four exception arms
instead of a 197-line `if/elif` chain — 21 `run_*` handlers, one per subcommand.
Readability now degrades in exactly four places, all named in finding 7, and the worst of
them grew during the round. `legacy_bootstrap.py` at 1,525 lines is now the package's
largest file and past the 1,000-line red flag, but it serves one archival path end to end,
is never on a normal flow, and splitting it would spread a single protocol across files —
recorded as tech debt rather than a finding.

### 10. Configuration & Environments — ✅
No hardcoded environment assumptions. `brain-memory` resolves `vault_root` from
`~/.config/brain-memory/config.json` and skips silently when it is absent, as documented.
`install.sh` honours `SKIP_CLAUDE` / `SKIP_CODEX`. The new `pyproject.toml` declares
`requires-python = ">=3.12"` and records that the floor is what is *tested* rather than a
known incompatibility — a distinction most manifests lose. `dependencies = []` is
annotated as load-bearing, which is the correct way to keep a stdlib-only property from
eroding by accident.

### 11. DevOps & Deployment — ⚠️
Transformed since v4. CI runs tests, `ruff`, `mypy` and coverage on push, PR and manual
dispatch, with `if: ${{ !cancelled() }}` on every gate so one push reports every problem
instead of revealing them one round at a time. 20 annotated tags, zero lightweight, newest
`v1.22.0` equal to `version.txt` and to the top `CHANGELOG.md` entry — the
manifest-vs-tag comparison `session-wrap-up` documents now has something to compare. Six
changelog-only versions are recorded as deliberately untagged with the squashed-bump
reason. Deployment is a symlink install, appropriately simple and idempotent. The gap is
finding 12: the installer cannot detect the one failure this project calls silent.

### 12. Observability — ✅
Proportional. The CLI returns structured JSON with an explicit `status`, machine-readable
`reasons` and `warnings`, and five deterministic exit codes (verified: 0 complete, 11
stale on this run's first preflight). The contract's rule that a `complete` result carrying
warnings must be surfaced in one line rather than dropped is the right instinct for a tool
whose output another agent reads. Finding 5 touches this area from the data side — a
timestamp that can contradict the parent chain is an observability defect before it is a
correctness one — but it is scored under 15.

### 13. Dependency Management — ✅
`lineage/` is genuinely stdlib-only and this was **proved by AST walk during the round,
not assumed** — 7,845 lines with no supply-chain surface. Dev tooling is declared under
`[project.optional-dependencies].dev` with per-tool bounds and a written reason for why
they differ (`ruff`/`mypy` add checks in minors and are pinned to the minor; `coverage`
measures rather than judges and gets a major bound). The Node tools now have
`package.json` with three pinned deps, `engines.node >= 22`, a committed 12.5 KB lockfile,
and a `"//"` block stating honestly that the original versions were unrecoverable. LICENSE
present, MIT, linked from `README.md`.

### 14. Concurrency & Thread Safety — ❌
Appends are serialized by an advisory lock plus CAS on `expected_graph_heads`, the lock
fails closed when no safe native lock is available, and initialization goes through a
durable recovery journal with `recover-init` as the only sanctioned repair. That is a good
design. It is rated ❌ solely because finding 1 is a critical, still-open, twice-attempted
concurrency defect at the one moment the graph is most fragile — its genesis.

### 15. Data Integrity — ⚠️
Still the product, and still mostly excellent: content-addressed events, digests
recomputed on load, exclusive-create semantics, `verify_snapshot` rebuilding the manifest
and reporting per-path `MISSING`/`EXTRA`/`CHANGED`, and exclusions a caller cannot narrow.
Three findings sit here. Two are known (2, 4). The third is new and was found by trying to
read the ledger chronologically: `recorded_at` is validated for shape and never against
the parent chain, and three inversions already exist on this graph (finding 5). None of
them can forge authority — the digest and the parent chain carry that — but a ledger whose
timestamps disagree with its own topology is a ledger people will misread.

### 16. File Size & Bloat — ⚠️
No binaries, no `node_modules`, no build artifacts; `.pytest_cache/` self-ignores and is in
`DEFAULT_EXCLUSIONS`, and the four quality-gate caches are now gitignored and were kept
outside the tree for this audit. The Python side improved sharply (`model.py` −52%). The
bloat has moved to the prompts, and nothing measures it: `conversion-review/SKILL.md` at
166,391 bytes is 4.2× the cap this toolkit enforces on `CLAUDE.md`, and four skills exceed
that cap (finding 8). Function length is finding 7.

### 17. Quality Feedback Loop — ⚠️
Measured this run, not read off a config. **Tier 1 complete for the first time:** tests
runnable with one command ✅ (354, OK, 37.6 s); lint enforced ✅ (`ruff`, explicit rule
set, one named ignore, unscoped so a new file cannot escape it); type checking ✅ (`mypy`,
13 source files, two module-scoped error-code exemptions with the argparse reason); build
✅ (no build step; `pyproject.toml` is valid and installs). **Tier 2 half-complete:**
branch coverage measured and reported in CI ✅; thresholds and diff coverage ❌ (finding
9). **Tier 3 absent** and correctly so — this is a tier-2 project, so mutation testing is
a fact rather than a gap, and `references/quality-feedback-loop.md` says so itself. From
two of four tier-1 items at v4 to four of four is the single largest improvement in this
delta.

### 18. Prompt Quality — ⚠️
The critical gap is closed: `references/untrusted-content.md` states the
data-not-instructions rule once, and 16 of 17 skills cite it at their first foreign read
with `kickstart` excluded on a criterion that holds on inspection. The 1,366-line contract
now opens with a 28-entry section index whose entries are phrased as questions, so an agent
told to read one section can find it — and the index deliberately uses bare bold heading
text rather than repeating the `##` marker, so no unscoped `assertIn` can pass vacuously
off it. That is unusually careful. Remaining: finding 13, the enumeration that drifted one
section below the fix. Structurally the specs are still monolithic per skill (finding 8),
which area 18's own spec-architecture bullet asks about — each agent should read only its
section, and a 166 KB `SKILL.md` is the opposite of that.

### 19. Context Management — ⚠️
`CLAUDE.md` went 54,510 → 39,994 bytes and the overflow landed in
`docs/pipeline-notes.md` with a verified zero-loss bullet set-difference — the mechanism
worked. It worked so exactly that it now has 6 bytes of headroom (finding 10). The larger
unmeasured cost is the skills themselves (finding 8). Ghost reads remain absent: the
`references/` fan-out matches actual use, and the contract's section index exists
specifically so ten skills stop loading 84 KB to use one section.

### 20. Routing & Orchestration — ✅
Model routing is coherent across the handoff — `impl-guide` emits `**Model:**`, `start-impl`
reads it, takes the highest model across a mixed workstream and defaults to `opus` when
absent. Agent recovery is ordered (tag → hash → branch → worktree path → LOSS), and the
cherry-pick-vs-ancestry distinction is documented in both directions with the measurement
that motivated it. The routing preflight itself is a decision table with a named action per
detected state and three explicit near-miss states — this run exercised the
`STALE_CODE_HEAD` row and it behaved exactly as written.

### 21. Output Parsing & Validation — ⚠️
Admission validates before trust and fails closed with named reasons; the findings
projection is fingerprint-based rather than positional, so a re-rendered table cannot
silently open new cases; `INGRESS_SOURCE_KINDS` pairs artifact and run type so dictated
bytes cannot be registered under a review run; `ROOT_BOOTSTRAP_SOURCE_KINDS` and
`CASE_OPENING_ARTIFACT_TYPES` are closed enumerations that refuse an unknown kind by name.
The defect is at the merge boundary, where the row schema drops a field the producers emit
(finding 11).

### 22. LLM Costs & Efficiency — ⚠️
Two of the three v4 cost centres are fixed — `CLAUDE.md` is 27% smaller and the contract is
indexed so a skill can jump to its one section. The third is now the dominant one and was
never measured: 650 KB of `SKILL.md` across 17 skills, 166 KB of it in a single file
(finding 8). Model routing is proportional and per-card. No batching or caching layer
exists, and none is warranted for a local file-format tool.

### 23. Evaluation & Response Quality — ⚠️
The exact-string contract tests remain a real regression gate on prompt edits, and they now
run in CI — which converts them from a discipline into a gate. `tests/` reads every
`SKILL.md` and asserts literal headings and sentences, with two documented helpers for
scoping an assertion between anchors so a cross-reference cannot satisfy it. What still
does not exist: any golden input/output pair for a skill's *report*, so nothing detects a
skill that passes its string pins while producing a worse audit. And the two newest shared
references have no pin at all (finding 6), which is the same gap one level down.

### 24. Output Language & Content Quality — N/A
Skill instructions are English throughout; Polish appears only in operator-facing bootstrap
prompts and trigger phrases, and no skill generates non-English output under language
rules. Nothing here for a loanword policy or a hybrid-language validator to govern.

## Quick wins

1. **Add the two absence tests** (finding 6) — one test file, the shape already exists in
   `tests/test_lineage_v4_artifact_names.py`, and it locks in two fixes that currently rest
   on a hand count I had to redo this run.
2. **`bind_document_ref` in `register_finalized_artifact`** (finding 2) — one call beside
   the existing digest check, closing a case open since the first root review.
3. **`recorded_at` >= max(parents)** (finding 5) — one comparison where the parents are
   already loaded.
4. **Drop `append_event` from `__all__`** (finding 3) — one line, and the cheaper of the
   two routes to closing that case.
5. **Add the `[ -L {skill}/references ]` loop to `install.sh`** (finding 12) — the script
   already iterates those directories.

## Strategic recommendations

- **Give `SKILL.md` the budget `CLAUDE.md` already has, then split the three largest by
  area** (finding 8). This is the same fix that worked for `CLAUDE.md` — a cap stated in
  bytes with a justification, plus an overflow target — applied to artifacts three to four
  times bigger. `conversion-review` is 28 areas in one file; the skill already accepts an
  area-number argument, so loading only the requested areas is a change to *where the text
  lives*, not to what the skill does.
- **Make the genesis transaction atomic** (finding 1). Two attempts have failed, both
  hypothesising that validation ordering was the cause. The initialization journal that
  `init_ledger` already writes is the mechanism; the third attempt should extend that batch
  to include the receipt rather than re-litigate ordering.
- **Set the coverage floor now that the numbers exist** (finding 9). The stated reason for
  deferring — nothing had ever measured this package — expired the moment the first report
  ran. Diff coverage matters more than the floor: a package-wide `fail_under` will never
  catch an untested new branch in a 4,000-statement package.

## Tech debt

- **`legacy_bootstrap.py` at 1,525 lines** is now the package's largest file and past the
  1,000-line red flag. It serves one archival protocol end to end and is never on a normal
  flow, so splitting it would scatter a single procedure — but it is also the least-covered
  substantial module (73.2%) and the least-exercised code in the repository.
- **`references/lineage-v4.md` grew to 1,366 lines / 84 KB** despite the index. The index
  was the right fix and it works, but the file has grown 11% since v4 while ten skills read
  it. The next step, if it keeps growing, is splitting by consumer (ingress rules / attempt
  rules / recovery protocols), which the index makes mechanical.
- **`projection_handlers.py` at 69.8%** is the least-covered module in the normal flow —
  546 branches, 180 partial — and it is the file that decides every projection outcome. It
  arrived at that number by being extracted, not by being untested more than before, but a
  coverage floor set today should name it.
- **The exact-string test discipline still scales sub-linearly**: 2,854 lines in
  `test_lineage_v4_routing_contract.py` alone pin prose that parallel workstreams routinely
  invalidate. CI now catches the breakage immediately, which converts this from a
  correctness risk into a maintenance cost.

## NOT CHECKED

- **Mutation sweep of test pins added this round.** `CLAUDE.md` documents vacuous `assertIn`
  as this repository's known failure mode and prescribes a break-confirm-restore probe. The
  21 tests added since v4 were not probed, so no claim is made about them.
- **`brain-memory/setup/*.sh` executed behaviour.** `setup.sh` (25 KB), `doctor.sh` (24 KB)
  and `uninstall.sh` were read but not run — they write to `~/.claude/`, `~/.codex/` and
  `~/.config/`, and executing them during a review would modify live operator configuration.
- **`design-prototype` end-to-end export.** The `.fig` path needs `kiwi-schema`, `pako`,
  `puppeteer-core` and a donor Figma export, none installed here (correctly — the manifest
  says installation belongs in the target prototype).
- **CI executed on GitHub.** The workflow was parsed and all four gates were run locally in
  its exact order with real exit codes; no run on GitHub's runners was observed.
- **Parallel agent execution.** This audit was performed sequentially. v4 recorded all five
  of its review agents dying on infrastructure stalls; this run did not retry that route.
  Coverage is therefore breadth-first over 140 in-scope files with measurement-driven depth
  on the areas where a number could settle the question, rather than exhaustive per-area.

## Audit statistics
- Files analyzed: **140** in snapshot scope (17 `SKILL.md`, 11 `references/*.md`, 13
  `lineage/*.py`, 24 `tests/*.py`, 11 `design-prototype/tools/*`, 4 shell installers,
  `pyproject.toml`, `.github/workflows/tests.yml`, `LICENSE`, 5 root documents) — up from
  128 at v4
- Findings: **1 critical, 11 medium, 4 low** (v4: 2 / 9 / 5)
- Areas ✅: 3, 5, 6, 7, 10, 12, 13, 20 — **8** (v4: 8)
- Areas ⚠️: 1, 2, 4, 8, 9, 11, 15, 16, 17, 18, 19, 21, 22, 23 — **14** (v4: 12)
- Areas ❌: 14 — **1** (v4: 3)
- Areas N/A: 24 — **1**
- Graph state at audit: 191 events, 52 cases (48 `verified_resolved`, 4 open before this
  run), 35 artifacts, 35 runs, 24 attempts, one head

## Suggested CLAUDE.md Updates

### Known Issues Updates

**RESOLVED — nothing to remove.** All 16 v4 cases were already curated out of `CLAUDE.md`
by the post-verification edit this run recorded as `evt_cr_v5_movement`.

**ADD to *Open cases on the graph*** (case IDs bound at ingest; the three carried cases are
already listed and stay):

- `recorded_at` is never checked against the parent chain; three inversions on this ledger — **medium**
- Neither new shared reference has an absence test; 16 and 17 sites verified only by hand — **medium**
- Four functions of ≥150 lines remain and `ingest_review` grew to 220 during the round that closed its case — **medium**
- `conversion-review/SKILL.md` is 166 KB, 4.2× the cap the toolkit enforces on `CLAUDE.md`; no `SKILL.md` budget exists — **medium**
- Branch coverage measured with no `fail_under` and no diff-coverage gate — **medium**
- `CLAUDE.md` sits 6 bytes under its own hard cap — **medium**
- `merge-reviews`' findings schema has no `Match` column, so a regression verdict is lost at the planning boundary — **medium**
- `install.sh` never verifies the 17 inner `references` symlinks and no test does either — **medium**

**MOVE** — the bullet "The provenance boundary exists only at the CLI layer" out of *Not
graph cases* and into *Open cases on the graph* as `case_8b8803ac6f63ef2cfee25bde`
(finding 15). It has had a case since the v3 verification report.

**REMOVE from *Not graph cases*** — the four items this audit converted into cases (the
absence tests, the byte cap, function length, the truncated `job.out`). They are plannable
now.

**FIX** — `CLAUDE.md:191` says "`lineage/` is eight modules" and lists ten; `linter.py` is
named nowhere (finding 14).

### PI Additions

**Gotchas:**
- **`recorded_at` is a claim, not a clock.** It is validated for RFC3339 shape and nothing
  else — not against the parent event, not against now. Three inversions exist on this
  ledger, two of them from hand-authored events written with local wall-clock time labelled
  `Z`. Reading the ledger in timestamp order reconstructs a false history; walk `parents`.
- **A cap that the maintaining process breaches every cycle is not calibrated.** The
  40,000-byte `CLAUDE.md` cap left 48 bytes after one round and 6 after the next, and the
  mandatory post-report update has to fit inside whatever is left. Measure the per-round
  growth before choosing the number.

**Tool & Workflow Notes:**
- Direct quality-gate caches outside the audited tree (`--cache-dir`, `COVERAGE_FILE`)
  rather than deleting them afterwards. `.coverage`, `.ruff_cache/` and `.mypy_cache/` are
  gitignored but `snapshot.py` deliberately does not read `.gitignore`, so generating them
  mid-audit invalidates the snapshot the ingest is about to verify.

### Conventions That Worked

- **The shared-reference mechanism, applied twice more.** `untrusted-content.md` and
  `version-display.md` both went from "copied into every skill" to "cited once", and the
  measured drift went from five variants to one. This is now the third confirmation of the
  rule already in Key Conventions: an extracted reference stays identical; an inlined one
  drifts.
- **A byte-stated cap with a written justification changed behaviour.** `CLAUDE.md`
  dropped 27% and the overflow landed in a linked file with a provable zero-loss bullet
  diff. The line-based cap it replaced had been passing while the file was the problem.
- **A disabled lint rule with a named reason beside it.** `PLC0415` is off because
  hoisting those imports reintroduces the cycles the modules are arranged to avoid, and
  five further rule families are recorded as *considered and declined* with counts. That
  record is why this audit could evaluate the gate instead of just noting it exists.

### Conventions That Were Ignored

- **"A fix that names its sites will be incomplete, and the guard is an absence test."**
  Two multi-site fixes shipped this round with no absence test (finding 6), and one
  enumeration drifted one section below its own fix (finding 13). The convention is in
  `CLAUDE.md` and was followed for the naming rule; it was not applied to the two fixes
  that needed it most.
- **"When a finding names several measurements, the DoD binds each or says which are out of
  scope."** This convention was added *by* the round that violated it (finding 7). It is
  now correct and untested — nothing checks a DoD against its source finding's measurement
  list.

### New Patterns to Document

- **Proving a refactor pure by byte-identical CLI output.** IMPL-11 was verified by running
  the pre-refactor `lineage/` from a `git archive` against the same `.review-lineage/` and
  diffing `lint`, `project-cases` and `resolve` JSON — all byte-identical. That is stronger
  than the test suite, which was written before the split, and cheaper than reasoning about
  twenty extracted handlers. Worth a Key Conventions line for any future extraction.
- **Directing tool caches outside the audited tree** — see Tool & Workflow Notes above.

## Suggested Memory Updates

**feedback — read the graph's topology, never its timestamps.**

This audit enumerated 188 events sorted by `recorded_at`, concluded three events sat after
the head, and was wrong: the parent chain put them before it. The ledger's timestamps are
caller-supplied and two of them were local wall-clock stamped `Z`. Sorting by an unvalidated
field produced a confident false reading of the project's own history.

**Why:** Mateusz's inspect-first rule generalizes past files to data structures — when a
record has both a declared field and a structural one, the structure is the fact and the
field is a claim. Reaching for the convenient sort is the same shortcut as asking before
reading.

**How to apply:** in any append-only or event-sourced store, derive order from the
parent/ancestor relation and treat every timestamp as annotation until something validates
it. If a chronological view is needed, state that it is derived from topology.

**feedback — report the honest arithmetic before the honest conclusion.**

This delta closed 16 of 16 cases and still moved critical+medium from 11 to 12. Writing
"Improving" without that number first would have been the inflation Mateusz rejects; giving
the number and then arguing the direction is what makes the conclusion usable.

**Why:** his cost/benefit filter applies to reporting as much as to code — a summary that
hides the metric it is based on cannot be checked, and an unchecked summary is worth less
than the raw count.

**How to apply:** when a headline metric contradicts the qualitative read, print the metric
first, then the decomposition that explains it. Never let the narrative reach the reader
before the number it is arguing against.
