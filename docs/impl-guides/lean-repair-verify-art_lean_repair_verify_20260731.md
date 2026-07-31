# Implementation Verification Report

## Lineage
- **Project:** `project_claude_skills` / `github.com/mkoslacz/claude-skills`
- **Guide / attempts / cases:** `art_lean_root_defects_20260731` / `attempt_lean_ingress_staging`, `attempt_lean_cli_status` / `case_9e12a41ba2267f5108723c20`, `case_2ac682b7662ff5255ffe70a0`; guide scope `case_9e12a41ba2267f5108723c20`, `case_2ac682b7662ff5255ffe70a0`, `case_70f57735fc7ab85112f5c53b`, `case_170425e9b3198680a10fbacd`; outstanding `case_70f57735fc7ab85112f5c53b`, `case_170425e9b3198680a10fbacd`
- **Verification run / artifact:** `run_lean_repair_verify_20260731` / `art_lean_repair_verify_20260731`; digest bound by the `artifact_registered` event, not printed here
- **Verified ref set:** `repo_claude_skills` / `toolkit` → `git:44833baddeced425d4853ba3cd9d455807dc6020`, `git-tree:` of that commit
- **Graph frontier:** `evt_lean_findings_20260731` before the verify events
- **Authority:** only this report's passed `verification_recorded` event may set the listed cases to `verified_resolved`; it is not merge, deploy, or live proof.

## Semantic retrieval
- **Semantic summary:** Both cards of the lean-root repair round verified against the code and the graph — the ignored staging directory now lets the documented ingress recipe run, and the CLI's `OSError` clause keeps every handler inside the five-status exit contract — with both new test groups mutation-checked and the full suite green; merged, not deployed.
- **Delivery state:** verified — this report's checks passed; it does not mean deployed.
- **Provenance:** guide `docs/impl-guides/lean-root-defects-art_lean_root_defects_20260731.md`@`git:b135439435504a1935a71edcb1bb5c7fac4d5065`; implementation report `art_lean_defect_repair_20260731` at `docs/impl-guides/lean-defect-repair-art_lean_defect_repair_20260731.md`@`git:44833baddeced425d4853ba3cd9d455807dc6020`; verification commands and outcomes recorded per card below.
- **Live/deployment boundary:** not checked — no deployment was made.
- **Retrieval terms:** ingress staging unblocked, OSError status contract, mutation-checked regression tests, lean-root live cycle verification, wrong-target probe

## Verification moment
- **Date:** 2026-07-31 16:40:00
- **Branch:** main
- **Commit:** f25b68e — chore(lineage): record the lean-root repair round — attempts, integration, report
- **Impl guide:** `docs/impl-guides/lean-root-defects-art_lean_root_defects_20260731.md`
- **Source reports:** `docs/audits/code-review-report-v8.md`
- **Reviewer:** Claude (impl-verify skill)
- **Toolkit version:** 4.0.0

> **Fresh-session requirement not met.** This verification ran in the same
> session as the implementation, because both are stages of one deliberate
> end-to-end cycle (lineage diet Step 5). The skill states a fresh context is
> the only reliable way to get unbiased verification, so read every ✅ below as
> resting on the recorded command output rather than on this run's judgement.
> The mitigation applied was to mutation-check both new test groups — break the
> subject, confirm the failure, restore — so each pass is backed by a
> demonstrated failure rather than by a green run alone.

## Dashboard

| Metric | Value |
|--------|-------|
| Total cards | 2 (of 4 in the guide; 2 not selected for this round) |
| ✅ Implemented | 2 (100%) |
| ⚠️ Partial | 0 (0%) |
| ❌ Not implemented | 0 (0%) |
| 🔀 Differently than plan | 0 |
| 🗑️ No longer needed | 0 |
| Total DoD points | 12 |
| DoD points met | 12 (100%) |
| Tests required | 2 groups |
| Tests existing | 2 (100%) |
| Tests passing | 863 / 863 |
| Branch coverage (changed files) | 88.8% (`lineage/cli.py`); repository total 80.1% |
| Mutation score (changed files) | N/A — no mutation gate configured (tier 2) |
| New findings (holistic audit) | 1 |

## Completion score: 100%

(2 implemented × 1.0 + 0 partial × 0.5) / (2 − 0) × 100 = 100%. Scored over the
two selected cards only; the guide's other two cases stay open and are listed as
outstanding above.

---

## Per-card verification

### IMPL-1: Ignore the caller-written staging directory — ✅

**Status:** Implemented as planned; the rule is in `.gitignore` and the property it exists for was measured directly.

**DoD checklist:**
- [x] `.gitignore` ignores `.review-lineage/pending/` — `git check-ignore -v .review-lineage/pending/verify-probe.json` → `.gitignore:13:.review-lineage/pending/`
- [x] **(record-required)** staged request leaves `git status --porcelain` silent — measured with a probe file present: zero lines mention `review-lineage/pending`
- [x] a test asserts it and fails if the rule is removed — mutation-checked: deleting the `.gitignore` line makes `StagingDirectoryDoesNotDirtyTheTreeTests` fail; restoring it returns OK
- [x] no other tracked file became ignored — `git ls-files | git check-ignore --stdin` returns nothing

**Tests:**
- Unit: ✅ 2/2 exist, passing (`tests/test_lineage_lean_invariants.py::StagingDirectoryDoesNotDirtyTheTreeTests`)
- Integration: ✅ the containment direction is covered — `.review-lineage/v4/events/` is asserted *not* ignored
- E2E: ✅ implicit — the review ingress of this very cycle failed with `GIT_TREE_DIRTY:1` before the rule and is the reason the card exists

**Edge cases:**
- ✅ event log stays tracked — asserted by `test_the_rule_does_not_reach_the_event_log`
- ✅ `.review-lineage/cutover-20260731.json` stays tracked — confirmed by the tracked-file sweep above

**Architecture:** ✅ One `.gitignore` rule beside the existing lineage-lock block, with the reason written next to it.

### IMPL-2: Bring OSError inside the CLI status contract — ✅

**Status:** Implemented as planned, at the single seam every handler returns through rather than at the one handler where the defect was observed.

**DoD checklist:**
- [x] `main()` maps `OSError` to `unavailable` / exit 12 with a named reason — `lineage/cli.py`, trailing `except OSError` clause plus `host_io_reason`
- [x] **(record-required)** the reproduction now prints status JSON and exits 12 — `gc` against a mode-500 staging directory returns `HOST_IO_UNAVAILABLE:PermissionError:request.json`, `"status": "unavailable"`, exit `12` (pre-fix: traceback, empty stdout, exit `1`)
- [x] a test asserts status **and** exit code — `test_gc_on_an_unwritable_staging_directory_reports_unavailable` asserts both
- [x] a guard asserts every exit code is in `EXIT_BY_STATUS.values()` — `test_every_handled_family_maps_into_the_declared_exit_codes`, derived from the source of `main()` and asserting its own matcher is non-empty
- [x] existing tests pass — 863/863
- [x] linting / CI passes — `ruff format --check`, `ruff check`, `mypy` all clean

**Tests:**
- Unit: ✅ 4/4 exist, passing (`tests/test_lineage_v4_cli_flags.py::HostIoStaysInsideTheStatusContractTests`)
- Integration: ✅ the containment guard covers every present and future subcommand by construction, not by enumerating today's list
- E2E: N/A (not required by the card)

**Edge cases:**
- ✅ `BrokenPipeError` — an `OSError`, now reported as `unavailable`; the card called this acceptable and deliberate
- ✅ named families keep their statuses — `test_oserror_is_caught_after_the_named_families` pins the clause ordering, and none of the five is an `OSError` subclass

**Architecture:** ✅ `host_io_reason` is a private CLI helper next to `load_json` and `emit`; no new shared mechanism, no module-layering change.

**Notes:** The first mutation attempt on this card's tests reported PASSED — a
wrong-target probe: a naive first-occurrence replacement hit the unrelated
`except OSError` at `lineage/cli.py:1222` instead of the new clause in `main()`.
Re-anchored on the preceding `except (GraphError, …)` line, the mutation made two
tests fail, which is what makes the ✅ above evidence rather than assertion.

---

## Holistic audit

### Consistency across cards — ✅
The two cards touch disjoint files (`.gitignore` + one test module; `lineage/cli.py` + another test module) and introduce no shared code. No duplication was introduced.

### Regressions — ✅
Full suite 863/863 OK, up from the 857 baseline by exactly the 6 tests these two cards added. `ruff format --check`, `ruff check` and `mypy` (15 source files) all clean.

### Missed aspects — ⚠️
Guide cases `case_70f57735fc7ab85112f5c53b` (IMPL-3, divergent-frontier refusal duplicated five times) and `case_170425e9b3198680a10fbacd` (IMPL-4, clean-head read duplicated twice) were deliberately not selected for this round and remain open with zero attempts. They are outstanding work, not silent omissions.

### Implementation cleanliness — ✅
No debug code, no commented-out blocks, no TODOs added. Both changes carry an explanatory comment stating why they exist rather than what they do.

### Quality metrics — ✅
`lineage/cli.py` branch coverage 88.8%; repository total 80.1% branch against a `fail_under=73` gate, marginally above the 80.0% CLAUDE.md records. No mutation gate is configured in this project (tier 2), so no mutation score is reported — absent by fact, not by omission.

### Security & performance of new code — ✅
`host_io_reason` deliberately reduces `exc.filename` to its basename, so a reason string cannot leak an absolute host path into a receipt or a log. No new loops, queries, inputs or endpoints.

---

## Findings (sorted by severity)

| # | Type | Severity | Source | Location | Problem | Recommendation |
|---|------|----------|--------|----------|---------|----------------|
| 1 | defect | 💡 low | holistic | impl-verify/SKILL.md:446 | The verification-report template inside the fenced block carries the heading `## Continuation facts` twice — once after `## Findings` as an outcome triage list, and again after `## Suggested Memory Updates` as the receipt and boundary block. A report following the template literally emits two identical `##` headings with different content, and a reader or parser taking "the Continuation facts section" gets whichever one it happens to find. | Keep one heading. The outcome triage belongs under a distinct name (for example `## Verification outcome`), leaving `## Continuation facts` for the receipt and boundary block that the terminal contract reads. |

## Case outcomes

| Case | Attempts | Observation | Evidence state | Case outcome | Reason / exact proof |
|------|----------|-------------|----------------|--------------|----------------------|
| `case_9e12a41ba2267f5108723c20` | 1 | not_observed | verified | verified_resolved | `git check-ignore -v` names `.gitignore:13`; a staged request leaves `git status --porcelain` silent; `StagingDirectoryDoesNotDirtyTheTreeTests` passes and fails when the rule is removed |
| `case_2ac682b7662ff5255ffe70a0` | 1 | not_observed | verified | verified_resolved | `gc` on a mode-500 staging directory returns `HOST_IO_UNAVAILABLE:PermissionError:request.json` with exit 12; `HostIoStaysInsideTheStatusContractTests` passes and two of its four tests fail when the clause is narrowed |

Both cases stand at one attempt each, so nothing escalates. Aggregate outcome
`passed`: every covered case is `resolved`.

## Suggested CLAUDE.md Updates

### Known Issues Updates
- Nothing to remove — this graph had no Known Issues entries before this cycle; it was at `GENESIS`. The Step 5 record re-derives the section against the now-initialized graph.

### Pattern Clarifications
- **Gotchas:** the wrong-target mutation probe in IMPL-2 above is a fresh instance of the recorded rule that a passing probe means "wrong target" at least as often as "vacuous test". Worth adding the concrete shape: a first-occurrence string replacement in a file that contains the same clause more than once mutates the wrong site and reports green. Anchor the mutation on a neighbouring unique line.

## Suggested Memory Updates

None — nothing personal or preference-shaped came out of this verification.

## Verification outcome

⚠️ **Requires fixes** — 1 finding, low severity, in a skill template rather than
in the verified code. Both selected cards are complete; two guide cases remain
unstarted.

## Continuation facts

- **Exact verification receipt:** run `run_lean_repair_verify_20260731` / artifact `art_lean_repair_verify_20260731`; verified ref set `git:44833baddeced425d4853ba3cd9d455807dc6020`; case scope `case_9e12a41ba2267f5108723c20`, `case_2ac682b7662ff5255ffe70a0`
- **Finding state:** fixes required — one low-severity finding, admitted from this report's own table
- **Boundary:** implemented and merged into `main`; not deployed, not live-verified. Two guide cases remain open with zero attempts, and six cases opened by the implementation report remain open with zero attempts.
