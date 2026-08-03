# Implementation Verification Report — row-only downgrade coverage + open-work process wiring

## Verification moment
- **Date:** 2026-08-03 09:24:40
- **Branch:** codex/lightweight-text-pipeline
- **Commit:** cae1d0d — docs: implementation report for open-work wiring; align lifecycle downgrade wording [IMPL-1, IMPL-2]
- **Impl guides:** `docs/impl-guides/downgrade-verify-report-0857-impl-guide-20260803-0900.md` (A), `docs/impl-guides/operator-findings-20260803-0908-impl-guide-20260803-0909.md` (B)
- **Implementation reports:** `docs/impl-guides/downgrade-verify-report-0857-impl-guide-20260803-0900-impl-report-20260803-0912.md`, `docs/impl-guides/operator-findings-20260803-0908-impl-guide-20260803-0909-impl-report-20260803-0917.md`
- **Source reports:** `docs/impl-guides/latest-changes-review-20260803-0822-impl-guide-20260803-0833-verify-report-20260803-0857.md` (IV-01 → A), `docs/audits/operator-findings-20260803-0908.md` (OP-01, OP-02 → B)
- **Reviewer:** Claude (impl-verify skill) — independent agent; verified round 1 (report 0857), implemented nothing in either round
- **Toolkit version:** 5.4.0

Session-independence note: planning and implementation for both guides ran in the operator's
session with implementation delegated to separate agents; this verification is a fresh agent
context. The fresh-session requirement is satisfied through that fresh context, not a separate
operator session. Guide A's source finding (IV-01) is my own round-1 finding — I verify here that
the fix closes the exact reproduction I built then, which is the strongest independence this chain
allows: the fixture predates the fix and was authored against the implementers.

## Dashboard

| Metric | Value |
|--------|-------|
| Total cards | 3 (A: IMPL-1; B: IMPL-1, IMPL-2) |
| ✅ Implemented | 3 (100%) |
| ⚠️ Partial | 0 (0%) |
| ❌ Not implemented | 0 (0%) |
| 🔀 Differently than plan | 0 |
| 🗑️ No longer needed | 0 |
| Total DoD points | 10 |
| DoD points met | 10 (100%) |
| Tests required | 5 (A: 2 unit + 1 integration; B: 2 contract) |
| Tests existing | 5 (A's accept scenario via the pre-existing accept trio, disclosed as a deviation) |
| Tests passing | 101 / 101 |
| Branch coverage (changed files) | N/A — no Python coverage tooling configured |
| Mutation score (changed files) | N/A tooling — 2 mutants + 1 guard revert (A) and 2 SKILL.md removal-checks (B), all conclusive |
| New findings (holistic audit) | 0 |

## Completion score: 100%

---

## Card verification

| Card | Outcome | Evidence |
|------|---------|----------|
| `docs/impl-guides/downgrade-verify-report-0857-impl-guide-20260803-0900.md#IMPL-1` | verified | `22d12ab` verified at `cae1d0d`. My own 13-scenario CLI matrix in scratch git repos: the exact 0857 IV-01 reproduction (prose full ref, zero rows) now exits 1 naming the card, as do the bare-ID prose slip, a malformed-row-only mention, and a header/separator-only table; a mention in a non-first column of a valid finding row, a row in a second `## Findings (…)` section, grouped refs, and the full round-1 accept/reject matrix all keep their required outcomes. Guard reverted to `22d12ab~1` under current tests reddens exactly `test_rejects_a_downgrade_named_only_outside_finding_rows` (1 red / 32 green, matching the impl report); a first-cell-only collection mutant reddens 5 accept/reject tests, proving whole-row collection load-bearing. All gates green at `cae1d0d` |
| `docs/impl-guides/operator-findings-20260803-0908-impl-guide-20260803-0909.md#IMPL-1` | verified | `8f1e88e`; Phase 1b exists with the silent-skip condition, skill-relative resolution, base-less `open --root .`, count + exact `path#ID` refs into the Phase 4 summary line and session context, and the `/open-threads` pointer (`session-wrap-up/SKILL.md:36-48`, `:276`). Reverting that SKILL.md alone in a scratch clone reddens exactly `test_session_wrap_up_derives_the_open_set_before_closing` (1/101), suite restored OK after |
| `docs/impl-guides/operator-findings-20260803-0908-impl-guide-20260803-0909.md#IMPL-2` | verified | `8f1e88e`; read-only sweep step with exact commands, detached-HEAD-safe `HEAD..` comparison, NUL note, and the always-rendered visibility-only `## Unmerged lifecycle branches` template (`open-threads/SKILL.md:29-35`, `:61-66`, `:78-80`). Reverting that SKILL.md alone reddens exactly `test_open_threads_sweeps_unmerged_lifecycle_branches` (1/101). I ran the documented commands read-only on this repository: 110 unmerged branches enumerated (52 `codex/*` + 58 `worktree-agent-*`), 1 carrying branch-side lifecycle commits at `cae1d0d`, and OP-02's measured numbers reproduce exactly in their stated vs-`main` frame (3 `worktree-agent-*` branches × 6 lifecycle commits) |

---

## Per-card verification

### IMPL-1 — Collect downgrade-coverage mentions only from finding rows (guide A) ✅

**Status:** Coverage now flows solely from identity-creating rows; the corner my round-1 IV-01
opened (prose-covered downgrade with zero `IV-nn` identity) is closed, and every prior accept and
reject behavior is intact.

**DoD checklist:**
- [x] Prose-only mention with zero rows fails naming the card — the row filter at
      `references/finding_guard.py:170-176` (`continue` before any `finding_refs` update unless the
      first cell is a valid finding ID); shipped test
      `test_rejects_a_downgrade_named_only_outside_finding_rows` (`tests/test_finding_guard.py:743`)
      with the `ROWLESS_FINDINGS` fixture (`:169`, prose + malformed row + header/separator in one
      document); my fixtures: the verbatim 0857 reproduction → exit 1, the bare-ID slip sentence
      ("No new findings beyond the IMPL-01 regression.") → exit 1.
- [x] A downgrade named in any column of a real finding row still passes — pre-existing accept trio
      (full ref, bare ID, and grouped ref all sit in the non-first Problem column of valid rows:
      `tests/test_finding_guard.py:124-135`) plus my fixtures: non-first-column full ref → exit 0,
      full+bare pair → exit 0, grouped → exit 0, valid row in a second `## Findings (round 2)`
      section → exit 0.
- [x] Reverting only the guard change turns the new test red — I ran the current tests against the
      `22d12ab~1` guard in a scratch tree: exactly the new test red, 32 green — the impl report's
      "1 red / 32 green" claim is precise.
- [x] Contract docs state the row-only rule; full gates pass — `references/review-lifecycle.md:59-62`
      ("finding whose **row** names the downgraded card … prose … creates no identity and never
      counts … per card"), CLAUDE.md gotcha (`:155-159`, "row that itself names … any column …
      prose … never counts"), CLAUDE.md Lifecycle paragraph aligned in `cae1d0d` (`:46-49`, "finding
      row naming **each** downgraded card"). Gates run by me at `cae1d0d`: 101/101 unittest,
      `check --base HEAD` ok (20 findings / 20 cards), payload budget ok (largest 38,729 B),
      `ruff format --check` 375 files, `ruff check` clean, `mypy` clean.

**Edge cases:**
- ✅ Malformed row (first cell not a valid ID) contributes nothing — my fixture J (only mention
  lives in a `| regressed | … |` row) → exit 1.
- ✅ Header/separator lines contribute nothing — my fixture L (table with only header + separator)
  → exit 1; the filter drops them structurally (no valid first cell), not by content accident.
- ✅ Multiple `## Findings (…)` sections all count, rows-only in each — my fixture K → exit 0.

**Mutants (scratch copies, never the repo):**

| Mutant | Result | Red tests |
|---|---|---|
| guard reverted to `22d12ab~1`, current tests | killed | exactly `…named_only_outside_finding_rows` (1/32) |
| refs collected from `cells[0]` only, not the whole row | killed | 5 red — accept trio, grouped, cover-only-one |

**Architecture:** ✅ Changes confined to the four files the card scoped; the parser stays
dependency-free stdlib; both docstrings state the row-only invariant and why
(`references/finding_guard.py:160-169`, `:462-484`). The `_parse_findings` reorder (identity check
before collection) is the minimal shape of the fix.

**Notes:** One deliberate looseness, guide-mandated and loss-free: the docs say "an `IV-nn`
finding whose row names…", while the code accepts any identity-creating finding row (my fixture M:
an `OP-01` row naming the card covers the downgrade). The guide's step 1 prescribed exactly this
condition ("rows whose first cell matches `FINDING_ID`"), and the covering row does create tracked
identity, so the regression still surfaces as open work — no silent loss, no finding.

---

### IMPL-1 — session-wrap-up derives the open set before closing a session (guide B) ✅

**Status:** The wrap-up now has a mandated, conditional open-work checkpoint whose output lands in
both the summary and the saved session context.

**DoD checklist:**
- [x] Conditional checkpoint documented with output in wrap-up and session context —
      `session-wrap-up/SKILL.md:36-48`: "Phase 1b: Derive Open Review Work (lifecycle repos only)";
      silent skip unless `docs/audits/` or `docs/impl-guides/` exists (`:38`); skill-relative
      resolution and the exact base-less command (`:40-44`) with the rationale ("`open` is a pure
      derivation that also works in a dirty tree or outside Git" — consistent with the checker:
      `open` never defaults a base, pinned by the pre-existing
      `test_open_without_a_base_stays_a_pure_derivation`); count + every exact `path#ID` ref into
      the Phase 4 summary and Session Handoff / Next Steps (`:46`); `/open-threads` pointer when
      non-zero (`:47`); new summary-template line "Open review work:" (`:276`).
- [x] Contract test pins the wiring — `tests/test_lightweight_contract.py:335-346` asserts the
      lifecycle-dir condition, `references/finding_guard.py`, `open --root .`, "Never pass
      `--base`", `path#ID`, and `/open-threads`. My removal-check: reverting
      `session-wrap-up/SKILL.md` alone to `8f1e88e~1` in a scratch clone reddens exactly this test
      (1 failure / 101), and restoring it returns the suite to OK.
- [x] Payload budget and full Python gates pass — run by me at `cae1d0d` (see guide A box 4).

**Edge cases:**
- ✅ Repository without lifecycle directories — "Skip this phase silently unless …" (`:38`).
- ✅ Non-Git directory — the step forbids `--base` and states why (`:40`); no base means no Git
  comparison, matching the checker's documented `open` semantics.

**Architecture:** ✅ Instruction change plus contract test only, in the two files the card scoped;
matches the module's existing literal-wiring test pattern; payload budget unaffected (largest file
unchanged at `design-prototype`).

---

### IMPL-2 — open-threads sweeps unmerged branches carrying lifecycle artifacts (guide B) ✅

**Status:** The snapshot now surfaces lifecycle work living only on unmerged branches, read-only,
with an unambiguous always-rendered section.

**DoD checklist:**
- [x] Branch sweep documented with exact read-only commands and the new template section, marked
      visibility-only — `open-threads/SKILL.md:29-35`: "Sweep unmerged branches, read-only — never
      check anything out", `git branch --no-merged HEAD --format='%(refname:short)'`,
      `git rev-list --count HEAD..<branch>`,
      `git log --oneline HEAD..<branch> -- docs/audits docs/impl-guides`, compare against `HEAD`
      "so the sweep also works under detached HEAD", NUL-record note; template section
      `## Unmerged lifecycle branches` with the boundary line "visibility only — no finding
      identity created, no workflow state changed" (`:61-66`); always render with `none` so absence
      is never ambiguous, rows never enter the Finding projection (`:78-80`).
- [x] Contract test pins the section name and sweep paths —
      `tests/test_lightweight_contract.py:348-361` asserts `git branch --no-merged HEAD`,
      `rev-list --count`, `-- docs/audits docs/impl-guides`, "never check anything out", the
      section heading, the table header, "visibility only", and the `none` rule. My removal-check:
      reverting `open-threads/SKILL.md` alone reddens exactly this test (1/101).
- [x] Payload budget and full Python gates pass — run by me at `cae1d0d`.

**Edge cases:**
- ✅ No qualifying branches — always-render-with-`none` chosen, the guide's stated preference.
- ✅ Detached HEAD — every command compares against `HEAD`, never a branch name.

**Live sanity run (read-only, this repository at `cae1d0d`):** the documented enumeration returns
110 unmerged local branches (52 `codex/*`, 58 `worktree-agent-*`); per-branch commands work as
written — `codex/audit-f-integration-20260730` is 5 ahead with exactly 1 lifecycle commit
(OP-02's example, reproduced). OP-02's other measurement ("three `worktree-agent-*` branches: 6
lifecycle commits each") reproduces exactly in the frame its Problem cell states (commits "absent
from `main`": `worktree-agent-a35b889c…`, `…a39e6431…`, `…ade04605…`, 6 each); against the
checked-out `HEAD` those branches carry 0 branch-side lifecycle commits because the 6 are this
branch's own shared history — which is precisely why the guide's HEAD-relative sweep is the right
semantics (a repository's own history is not lost work), and the shipped instruction is
self-consistent.

**Architecture:** ✅ Read-only enumeration rendered into the existing presentation artifact; no
state written, no guard change — the OP-02 boundary holds.

---

## Holistic audit

### Consistency across cards — ✅
Guides A and B touch disjoint files except the test tree, where they own different modules
(`test_finding_guard.py` vs `test_lightweight_contract.py`). B's two cards share one module as the
guide planned (one workstream, one agent). The downgrade rule is stated in three places
(contract, Lifecycle paragraph, gotcha) with one semantics; no contradiction among them or with
the code across my 13-scenario matrix.

### Regressions — ✅
101/101 tests at `cae1d0d`; `check --root . --base HEAD` ok (20 findings, 20 cards); payload
budget ok; ruff format (375 files), ruff check, mypy all clean. The entire round-1 downgrade
matrix (two-card coverage, bare/full/grouped accepts, outside-section rejection, `not checked`
exemption, zero-findings rejection, different-card errors) re-ran unchanged — the row-only fix
regressed none of it. Round 1's corner regression (prose-covered downgrade) is now closed both
ways: reject fixtures exit 1, and the fix's own revert is caught by exactly one targeted test.

### Missed aspects — ✅
IV-01's recommendation is implemented to the letter (collect from identity-creating rows, any
column, restore zero-row rejection, pin with a fixture); OP-01/OP-02's Fix cells are implemented
including their contract tests. Two residual notes, neither a loss nor a finding:
`impl-verify/SKILL.md:100` keeps a coarser summary of the downgrade rule ("an `IV-nn` row carrying
the regression") without the naming detail — true, non-contradictory, outside guide A's stated
two-sentence scope, and the skill's header already defers to `references/review-lifecycle.md`; and
the docs' "IV-nn" naming vs the code's any-identity-row acceptance (fixture M) is guide-mandated
and identity-preserving.

### Implementation cleanliness — ✅
No debug leftovers, commented-out code, or TODOs in `22d12ab`/`8f1e88e`. CHANGELOG entries 5.3.2
and 5.4.0 describe the changes accurately with card and source markers; `version.txt` and the
CLAUDE.md Current-state version track each bump (5.3.0 → 5.3.2 → 5.4.0); commit messages carry
`[IMPL-…]` markers; the orchestrator-level Lifecycle-paragraph alignment in `cae1d0d` is disclosed
in impl report B.

### Quality metrics — ⚠️ (tooling, not the change)
No Python coverage or mutation tooling configured, so dashboard values are N/A. Stand-ins, all
conclusive: guide A — 1 guard revert (kills exactly the new test) + 1 independent mutant (killed by
5); guide B — 2 single-file removal-checks (each kills exactly its own contract test). Both impl
reports' quantitative claims (98→99→101 tests; "1 red / 32 green"; removal-check exactness)
reproduce precisely.

### Security & performance of new code — ✅
Guide A reorders parsing without new I/O; suite runtime unchanged (~5.6 s). Guide B adds
documented read-only Git enumeration (`branch`/`rev-list`/`log`) with an explicit
never-check-anything-out rule; nothing executes branch content. No new inputs, no auth surface.

---

## Recommendation

- ✅ **Implementation complete** — all three cards verified against every DoD point with
  independently built evidence; the round-1 regression corner is closed by the exact fixture that
  found it; no new finding. The iteration can be closed.

## Next step

No fix plan is needed. Per the skill: `/redo-code-review` in a new session to confirm overall
improvement, then `/session-wrap-up` — which, as of this round, will itself derive and hand over
the open set.

## Handoff
- Source: `docs/impl-guides/downgrade-verify-report-0857-impl-guide-20260803-0900.md`, `docs/impl-guides/downgrade-verify-report-0857-impl-guide-20260803-0900-impl-report-20260803-0912.md`, `docs/impl-guides/operator-findings-20260803-0908-impl-guide-20260803-0909.md`, `docs/impl-guides/operator-findings-20260803-0908-impl-guide-20260803-0909-impl-report-20260803-0917.md`
- Scope: `docs/impl-guides/downgrade-verify-report-0857-impl-guide-20260803-0900.md#IMPL-1`, `docs/impl-guides/operator-findings-20260803-0908-impl-guide-20260803-0909.md#{IMPL-1,IMPL-2}`
- State: `verified`
- Evidence: `22d12ab and 8f1e88e verified at cae1d0d; 101/101 python3 -m unittest discover -s tests -t .; finding_guard check --base HEAD ok (20/20); payload budget, ruff format/check, mypy clean; 13-scenario downgrade matrix incl. the 0857 IV-01 reproduction now rejected; guard revert and mutant killed; per-SKILL removal-checks redden exactly their own contract tests; documented branch sweep sanity-run read-only (110 unmerged branches, OP-02 numbers reproduced in frame)`
- Next: `none`
