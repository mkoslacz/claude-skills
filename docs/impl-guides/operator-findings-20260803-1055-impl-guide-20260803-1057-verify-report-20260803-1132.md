# Implementation Verification Report — open visibility and model calibration

## Verification moment
- **Date:** 2026-08-03 11:32:10
- **Branch:** main
- **Commit:** 0ef1211 — docs: implementation report for open visibility and model calibration [IMPL-1..IMPL-3]
- **Impl guide:** `docs/impl-guides/operator-findings-20260803-1055-impl-guide-20260803-1057.md`
- **Implementation report:** `docs/impl-guides/operator-findings-20260803-1055-impl-guide-20260803-1057-impl-report-20260803-1126.md`
- **Source reports:** `docs/audits/operator-findings-20260803-1055.md` (OP-01, OP-02 — its Research evidence section is the factual authority for the calibration numbers)
- **Reviewer:** Claude (impl-verify skill) — independent agent; verified rounds 1–3 of this chain, implemented nothing in any round
- **Toolkit version:** 5.5.0

Session-independence note: planning, implementation, and integration ran in one operator session
with role-separated agents; this verification is a fresh agent context, satisfying the
fresh-session requirement. Additional boundary this round: the implementation agent died after
completing its edits, so the implementer's revert/removal evidence was never produced — the
implementation report discloses this and defers those checks to this round. Every mutant and
removal check below is therefore first-time evidence, not a reproduction of the implementer's.

## Dashboard

| Metric | Value |
|--------|-------|
| Total cards | 3 |
| ✅ Implemented | 3 (100%) |
| ⚠️ Partial | 0 (0%) |
| ❌ Not implemented | 0 (0%) |
| 🔀 Differently than plan | 0 |
| 🗑️ No longer needed | 0 |
| Total DoD points | 10 |
| DoD points met | 10 (100%) |
| Tests required | 5 (2 open-count format, 2 new contract, live-corpus integration) |
| Tests existing | 5, plus the extended runtime-neutrality sweep |
| Tests passing | 112 / 112 |
| Branch coverage (changed files) | N/A — no Python coverage tooling configured |
| Mutation score (changed files) | N/A tooling — 1 mutant + 6 removal/boundary probes, all conclusive |
| New findings (holistic audit) | 0 |

## Completion score: 100%

---

## Card verification

| Card | Outcome | Evidence |
|------|---------|----------|
| `docs/impl-guides/operator-findings-20260803-1055-impl-guide-20260803-1057.md#IMPL-1` | verified | `771e46a` verified at `0ef1211`. Live `check --base HEAD` prints exactly `finding guard: ok (68 findings, 26 cards, 45 open)`. My own CLI fixtures: a scope-broken artifact exits 1 with empty stdout (errors path carries no count line); a one-open no-Git fixture keeps the count on the no-HEAD warning path (`1 open` + "guards were skipped" on stderr); a fully verified chain prints `0 open`. Dropping the `, K open` suffix in a scratch copy reddens exactly the two new format tests (42-test module) — the revert-check the dead implementer never evidenced |
| `docs/impl-guides/operator-findings-20260803-1055-impl-guide-20260803-1057.md#IMPL-2` | verified | `771e46a`. Every number in `## Advisory calibration (measured 2026-08-03)` matches the source report's Research evidence exactly — prices (Fable 5 $10/$50, Opus 5 $5/$25, Sonnet 5 $3/$15, Haiku 4.5 $1/$5; Sol $5/$30, Luna $1/$6, Terra $2.50/$15), effort ladders per tier, the Terra-Pareto skip rationale, the one-line Luna-vs-Opus-4.8 ~¼-cost claim, and the bolded Haiku no-effort warning; the Claude-side numbers also agree with the skill-resident API reference cached 2026-06-24 that the report cites. Deleting only the section reddens exactly `test_the_adapter_calibrates_three_tiers_with_a_dated_table`; reverting the whole adapter file does the same (1/112). Staleness contract and intro carve-out verified in place; payload budget and behaviour-family ceilings green |
| `docs/impl-guides/operator-findings-20260803-1055-impl-guide-20260803-1057.md#IMPL-3` | verified | `771e46a`. Reverting each skill alone in a scratch clone reddens exactly one test — `impl-guide/SKILL.md`, `start-impl/SKILL.md`, and `impl-verify/SKILL.md` each redden `test_delivery_skills_speak_the_three_tier_vocabulary` (1/112 per removal; the three skills share that contract test, with per-skill assertions inside it). Card format line includes economy; no live instruction file still carries the two-tier vocabulary alone. Planting "Opus" outside the dated section reddens exactly the runtime-neutrality sweep — the mask is not a hole |

---

## Per-card verification

### IMPL-1 — `check` reports the open count on success ✅

**Status:** The one command every lifecycle step runs now surfaces open work; the count derives
from the already-built analysis, and the errors path is untouched.

**DoD checklist:**
- [x] Success output includes the open count derived from the same analysis —
      `references/finding_guard.py:679-682` calls `open_findings(analysis)` on the analysis
      already in hand (a pure derivation, no second parse; the comment above it states why).
      Live repository at `0ef1211`: `finding guard: ok (68 findings, 26 cards, 45 open)` — the
      guide's expected `… 45 open`. The 45 decomposes as 42 unplanned CR-04..CR-45 plus
      OP-01/OP-02/IV-01-chain work closed after this round's rows land (my previous reports'
      derivations confirm the arithmetic).
- [x] Tests pin the format for open>0 and open==0; revert reddens them — shipped
      `test_check_success_line_reports_the_open_count` (`tests/test_finding_guard.py:732`,
      asserting `1 open` and doubling as the no-HEAD-path fixture) and
      `test_check_success_line_reports_zero_open` (`:750`). My mutant (suffix restored to the
      two-field line in a scratch copy): exactly those two tests red, 40 green.
- [x] Full gates pass; live repo prints `… 45 open` — all run by me at `0ef1211`: 112/112
      unittest, `check --base HEAD` ok with the new suffix, payload budget ok (largest 38,729 B),
      `ruff format --check` 383 files, `ruff check` clean, `mypy` clean.

**Edge cases:**
- ✅ Errors path unchanged — my fixture: a Scope-mismatch artifact → exit 1, `ERROR:` lines on
  stderr, stdout empty (no count line anywhere).
- ✅ No-HEAD warning path still prints the count — my fixture: no Git work tree → exit 0, warning
  on stderr, `ok (1 findings, 0 cards, 1 open)` on stdout; the shipped open>0 test pins the same
  path.

**Architecture:** ✅ One print statement plus a comment in `main()`; `open`'s own output is
untouched (round-3 `open` derivations in this chain print identically).

---

### IMPL-2 — Calibration table and `economy` tier in the runtime adapter ✅

**Status:** The adapter speaks three tiers with a stated economy boundary, and the dated advisory
table carries the source report's numbers without drift, under an explicit staleness contract.

**DoD checklist:**
- [x] Tier vocabulary with the economy boundary — `references/runtime-execution.md:28` ("Cards
      carry … high | standard | economy, never a model name") and `:41-44`: economy is for
      well-specified, tightly scoped work (exact DoD, ≤3 files, revert-checkable tests) whose
      guide precision and independent verification carry the quality burden; never planning or
      verification cards; when uncertain keep `standard` — exactly the guide's definition.
- [x] Calibration table present with date, both families, efforts, prices, Terra rationale, Haiku
      warning — `:54` heading dated 2026-08-03; rows `:64-66`; Terra-Pareto bullet `:68-69`;
      Luna-vs-Opus-4.8 one-liner `:70-71`. **Number fidelity against the source report's Research
      evidence — every value checked, zero deviations:** Fable 5 $10/$50 at `xhigh`/`high`; Opus 5
      $5/$25 at `xhigh` (high) and `medium` (standard); Sonnet 5 $3/$15 at `xhigh` (standard) and
      `low` (economy); Haiku 4.5 $1/$5 with the bolded "no `effort` parameter; sending one errors";
      Sol $5/$30 at `xhigh`/`max` (high) and `high` (standard); Luna $1/$6 at `xhigh` (standard)
      and `xhigh`/`medium` (economy); Terra $2.50/$15 skipped with the frontier rationale ("Luna
      and Sol sit on the Pareto frontier ahead of it, so every Terra configuration has an
      equal-or-better Luna or Sol setting" — faithful to the evidence's phrasing); Luna `xhigh`
      beats Opus 4.8 on the Artificial Analysis Coding Agent Index at ~¼ cost, in one line as the
      guide mandated. The Claude-side prices, effort ladders, and the Haiku effort-errors fact
      also agree with the skill-resident Claude API reference (cached 2026-06-24) the report
      cites as its Claude source. The table's omission of Sonnet 5's introductory pricing is
      correct durable behavior — the sticker $3/$15 outlives the 2026-08-31 intro window the
      evidence parenthesizes.
- [x] Staleness contract stated; degradation rule unchanged — `:56-60`: enumerated values always
      win, consult only after Step 2, record degradations per the existing rule (which stands
      unmodified at `:45-46`), revisit when either vendor ships a new family.
- [x] Payload budget and behaviour-family ceilings pass — budget ok; the ceiling tests are inside
      the 112 (the adapter is on-demand for start-impl, and no `measured_max` shifted).

**Edge cases:**
- ✅ Unknown vendor — `:72-73`: "A runtime exposing neither family follows the generic rule
  unchanged: strongest available option, degradation recorded."
- ✅ Intro carve-out consistent with the table — `:5-7` rewords the neutrality sentence: mapping
  rules name no vendor model; the dated advisory table is the one deliberate exception and "never
  overrides what the runtime enumerates". Wording, table, and tests agree.

**Removal checks (mine, in a scratch clone):** deleting only the `## Advisory calibration` section
reddens exactly `test_the_adapter_calibrates_three_tiers_with_a_dated_table` ("dated advisory
calibration section missing"); reverting the whole file to `771e46a~1` reddens the same single
test. Suite restored to OK after each.

---

### IMPL-3 — Wire the tier into the delivery skills and pin with tests ✅

**Status:** All three delivery skills speak the extended vocabulary consistently with the adapter,
and every piece of wiring is pinned by a contract test that my removal checks prove non-vacuous.

**DoD checklist:**
- [x] Three skills speak the three-tier vocabulary consistently — `impl-guide/SKILL.md:140` card
      format `{high OR standard OR economy}` plus the assignment ladder (`:228` standard, `:234`
      high, `:241` "Assign `economy` only when ALL of these are true", with never-below-standard
      for planning/verification and keep-`standard`-when-torn); `start-impl/SKILL.md:58-61`:
      after enumerating accepted values, consult the adapter's dated advisory calibration table
      for the concrete model×effort pick, record the resolved combination per workstream in the
      implementation report, never send `effort` to a model that rejects it;
      `impl-verify/SKILL.md:19-21`: verification runs at a tier at least as strong as the
      implementing tier — never `economy`. Repo-wide sweep: no live instruction file still says
      the two-tier form alone (the only remaining occurrences are immutable `docs/` history).
- [x] Contract tests pin adapter table + skill wiring; each reddens when its wiring is removed —
      `tests/test_lightweight_contract.py:674` (adapter table) and `:689` (skill wiring); the
      extended neutrality sweep at `:657` masks only the dated section and still bites (my planted
      "Opus" outside the section reddens it). My removal matrix, each run in a clean clone at
      `0ef1211` and restored after: adapter file → calibrates test (1/112); `impl-guide` →
      delivery-vocabulary test (1/112); `start-impl` → same (1/112); `impl-verify` → same (1/112).
      Exactly one test red per removal; the three skills share the delivery test, whose per-skill
      assertions make each removal individually fatal — no wiring is unpinned.
- [x] Payload budget and per-family invocation ceilings pass — both green inside the 112 at
      `0ef1211`; the delivery-family additions stayed within the recorded ceiling, so the guide's
      STOP condition never triggered.

**Edge cases:**
- ✅ Behaviour-tier context-budget recompute — suite green with no `context-budget.json` change in
  the diff, so `measured_max` stayed under the ceiling and the orchestrator-only update rule was
  respected.
- ✅ `VENDOR_MODEL_NAMES` gains `fable`, `luna`, `terra` (`tests/test_lightweight_contract.py:243-253`)
  with "sol" deliberately excluded and the reason documented in a comment (bare substring matches
  "resolve") — an honest, verifiable narrowing; my probe B proves the sweep still enforces the
  boundary with the names it does carry.

---

## Holistic audit

### Consistency across cards — ✅
IMPL-2 defines the vocabulary once in the adapter; IMPL-3's three skills reference it rather than
restating the table (start-impl points at "that reference's dated advisory calibration table");
IMPL-1 is disjoint. One definition, three consumers, no duplication. The 2026-08-03
runtime-neutrality decision boundary holds mechanically: mapping rules are name-free, vendor names
live only inside the dated section, and the updated sweep test enforces exactly that partition —
proven non-vacuous in both directions (section removal reds one test; an out-of-section vendor
name reds the other).

### Regressions — ✅
112/112 at `0ef1211`; `check --base HEAD` ok with the new suffix (68/26/45); payload budget, ruff
format (383 files), ruff check, mypy clean. The entire round-1–3 guard matrix is inside the 112
and green; `open`'s own output format is unchanged.

### Missed aspects — ✅
OP-01 and OP-02's Fix cells are implemented in full, including the parts easy to drop: the
count-on-warning-path edge, the record-the-combo reporting duty in start-impl, and the
never-below-standard floor for planning/verification cards. Nothing from the source report was
left behind.

### Implementation cleanliness — ✅
No debug leftovers or TODOs in `771e46a`. CHANGELOG 5.5.0 describes both features accurately with
card and source markers (its "Sol / Luna at `none..max` efforts" matches the Research evidence's
six-level ladder); version.txt and the CLAUDE.md Current-state version track the bump; no new
gotchas were needed and none were added. The **agent-loss incident section** in the implementation
report holds up: the diff is complete against the guide card-by-card, the orchestrator's claimed
gate results reproduce exactly (112/112; `68 findings, 26 cards, 45 open`), the missing
revert/removal evidence is exactly what it says is missing, and this round supplied all of it —
the recovery followed the documented salvage ladder honestly.

### Quality metrics — ⚠️ (tooling, not the change)
No Python coverage/mutation tooling; stand-ins all conclusive: 1 mutant (open-count suffix drop →
exactly 2 red), 5 removal checks (each → exactly 1 red), 1 boundary plant (→ exactly 1 red).
Every load-bearing addition in this round demonstrably has a test that dies with it.

### Security & performance of new code — ✅
The success line adds one in-memory derivation over an already-built analysis (`open_findings` is
pure; live `check` runtime unchanged at ~0.2 s). Instruction-file changes execute nothing. No new
inputs or I/O.

---

## Recommendation

- ✅ **Implementation complete** — all three cards verified against every DoD point with
  independently built evidence, the deferred revert/removal checks are now all performed and
  conclusive, the calibration table is number-faithful to its designated authority with zero
  deviations, and no new finding was raised. The iteration can be closed.

## Next step

No fix plan is needed. Per the skill: `/redo-code-review` in a new session to confirm overall
improvement, then `/session-wrap-up` — whose open-work checkpoint now also rides on every bare
`check`.

## Handoff
- Source: `docs/impl-guides/operator-findings-20260803-1055-impl-guide-20260803-1057.md`, `docs/impl-guides/operator-findings-20260803-1055-impl-guide-20260803-1057-impl-report-20260803-1126.md`
- Scope: `docs/impl-guides/operator-findings-20260803-1055-impl-guide-20260803-1057.md#{IMPL-1,IMPL-2,IMPL-3}`
- State: `verified`
- Evidence: `771e46a verified at 0ef1211; 112/112 unittest, check --base HEAD ok (68 findings, 26 cards, 45 open), payload budget, ruff format/check, mypy all run by me; open-count fixtures (errors path silent, no-HEAD path counts, zero-open) green; suffix-drop mutant killed by exactly the 2 format tests; per-file removal checks each redden exactly 1 contract test and the section-only deletion reddens the dated-table test; out-of-section vendor plant reddens the neutrality sweep; calibration numbers verified against the source report's Research evidence with zero deviations`
- Next: `none`
