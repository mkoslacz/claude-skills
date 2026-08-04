# Implementation Verification Report

## Verification moment
- **Date:** 2026-08-04 08:06:40
- **Branch:** `main`
- **Commit:** `57b231f` — chore: bump version to 5.9.0 [post-impl] (round commit `ab66266`, planning base `d68dbf6`)
- **Impl guide:** `docs/impl-guides/operator-findings-20260803-2125-impl-guide-20260803-2140.md`
- **Implementation report:** `docs/impl-guides/operator-findings-20260803-2125-impl-guide-20260803-2140-impl-report-20260803-2345.md`
- **Source reports:** `docs/audits/operator-findings-20260803-2125.md` (OP-01..OP-04);
  `docs/impl-guides/code-review-report-v10-impl-guide-20260803-1441-verify-report-20260803-2106.md`
  (IV-01, IV-02);
  `docs/impl-guides/code-review-report-v10-impl-guide-20260803-1449-verify-report-20260803-2104.md`
  (IV-01, IV-02, IV-03)
- **Reviewer:** Claude (impl-verify skill)
- **Toolkit version:** 5.9.0
- **Reasoning tier applied:** this verification ran at tier `high` — model **Opus 5**, effort
  **`xhigh`**, **per-agent** (resolved by the `Workflow` launch call, not inherited from the
  orchestrating session). Implementing tier read from the implementation report: `high` —
  **Opus 5** at **`xhigh`**, per-agent, for IMPL-1..IMPL-6, and `standard` — **Sonnet 5** at
  **`xhigh`**, per-agent, for IMPL-7 and IMPL-8; **IMPL-9 / Workstream D is `not stated`** — the
  report's tier table has no row for it (see IV-04). The floor
  (`references/runtime-execution.md:57-58`) is satisfied: `high`/Opus 5/`xhigh` is at least as
  strong as every stated implementing tier.
- **Session identity — attestation, not measurement:** this verification ran as a role-separated
  agent in a shared working directory, the repository's sanctioned variant of the fresh-session
  requirement. No artifact can observe session identity, so this is recorded as an attestation. The
  session scratchpad is shared with the implementing round; the implementer's `probe.py`,
  `probes.json`, `probe-ledger.md` and `probe-results*.json` were deliberately **not read** before
  the measurements below were taken. Every number in this report comes from probes written here
  (`iv-probe.py`, `iv-probe2.py`, `iv-probe3.py` in the same scratchpad), executed against an
  independent copy of the tree.

## Dashboard

| Metric | Value |
|--------|-------|
| Total cards | 9 |
| ✅ Implemented | 9 (100%) |
| ⚠️ Partial | 0 (0%) |
| ❌ Not implemented | 0 (0%) |
| 🔀 Differently than plan | 0 |
| 🗑️ No longer needed | 0 |
| Total DoD points | 56 |
| DoD points met | 56 (100%) |
| Tests required | 9 |
| Tests existing | 9 (100%) |
| Tests passing | 247 / 247 |
| Branch coverage (changed files) | N/A for this guide's files (all Markdown or test code); `references/finding_guard.py` 93% (floor 82), `tools/*` 95% (floor 47) re-measured here |
| Mutation score (changed files) | N/A — no mutation tooling configured |
| New findings (holistic audit) | 5 |

## Completion score: 100%

(9 × 1.0 + 0 × 0.5) / (9 − 0) × 100 = 100%.

---

## Card verification

| Card | Outcome | Evidence |
|------|---------|----------|
| `docs/impl-guides/operator-findings-20260803-2125-impl-guide-20260803-2140.md#IMPL-1` | verified | `ab66266`; `grep -nE 'settings\.json\|live value\|running at' references/runtime-execution.md` → 4 lines (76–79), value at emission was no match; deleting the bullet reddens `test_the_effort_rule_has_exactly_one_home` + `test_the_inherited_effort_is_a_resolution_the_orchestrator_owns` (probe D1, measured here) |
| `docs/impl-guides/operator-findings-20260803-2125-impl-guide-20260803-2140.md#IMPL-2` | verified | `grep -c Workflow references/runtime-execution.md` → `1` (was `0`); `grep -c "more than one tier"` → adapter `1`, `start-impl` `0`; deleting Step 1 item 1 reddens `test_step_one_detects_a_tier_lever_per_launch_call`, deleting the three-branch rule reddens `test_the_launch_call_is_chosen_by_rule_and_recorded` (probes D3, D12) |
| `docs/impl-guides/operator-findings-20260803-2125-impl-guide-20260803-2140.md#IMPL-3` | verified | prohibition present at `references/runtime-execution.md:82-85`, citing *Advisory calibration*; deleting the prohibition alone reddens `test_the_inherited_effort_is_a_resolution_the_orchestrator_owns` (probe D9); `:129-144` carries no second statement of the within-row rule |
| `docs/impl-guides/operator-findings-20260803-2125-impl-guide-20260803-2140.md#IMPL-4` | verified | ladder at `:93-101`; `grep -rniE 'prior attempt .*failed\|re-attempted one step'` matches `:93`, `:132`; deleting either the ladder or the escalation reason reddens `test_a_failed_card_escalates_one_step_and_the_report_records_it` (probes D13, D14); calibration rows byte-identical to `d68dbf6`, `TIER_WORDS` absent from the diff |
| `docs/impl-guides/operator-findings-20260803-2125-impl-guide-20260803-2140.md#IMPL-5` | verified | `grep -c "single-tier round needs no check"` → `start-impl` `0`, adapter `1`; two-sided independently re-measured — planting the wording in `brain-memory/setup/README.md` reddens `test_the_effort_rule_has_exactly_one_home`, rewording the only home reddens it too (probes 5A, 5B) |
| `docs/impl-guides/operator-findings-20260803-2125-impl-guide-20260803-2140.md#IMPL-6` | verified | all nine specified deletions re-derived here (probes D1–D9): each reddens ≥ 1 named test, none measured 0; S proven structural (probes S-A, S-B, S-C, S-, S~); C proven two-sided in isolation (probe C-1: retired framing added with the new framing left byte-intact still reddens) |
| `docs/impl-guides/operator-findings-20260803-2125-impl-guide-20260803-2140.md#IMPL-7` | verified | needle text byte-identical to `d68dbf6`'s; in-band "keep the sentence unbroken" clause absent from every active instruction; reverting the one-line normalization reddens exactly `test_the_adapter_states_the_verification_tier_floor` (probe 7A′), deleting the bullet reddens the same one test (probe 7B); no test added by this card |
| `docs/impl-guides/operator-findings-20260803-2125-impl-guide-20260803-2140.md#IMPL-8` | verified | `grep -c "Reasoning tier applied" impl-verify/SKILL.md` → `1` (was `0`), label byte-identical to `start-impl/SKILL.md:314`'s; deleting the field reddens `test_the_reasoning_tier_applied_label_matches_across_both_templates` (probe D15), and so does merely rewording one side (probe L1); reverting the widened record heading reddens two tests (probe H1) |
| `docs/impl-guides/operator-findings-20260803-2125-impl-guide-20260803-2140.md#IMPL-9` | verified | all five family maxima re-measured here with the suite's own `invocation_bytes()` — review 54,079 / delivery 70,633 / experience 108,959 / design 46,190 / memory 55,926 B, every figure and every `measured_max_skill` exactly as recorded; `78,000 = ceil(70,633 × 1.10 / 1000) × 1000` matches the recorded `headroom_rule`; full gate block re-run green; `CHANGELOG.md` and `version.txt` absent from `d68dbf6..ab66266` |

Use exactly one row per guide card. Allowed outcomes: `verified`, `partial`, `failed`,
`not checked`, `blocked`. Detailed sections below explain the rows; they do not replace them.

No earlier **committed** verification report covers any card in this guide — confirmed, not
assumed: `python3 references/finding_guard.py open --root .` lists all nine source refs as
`not verified` with the implementation report as their only downstream evidence. The `IV-nn`
downgrade rule therefore does not arise for this round.

---

## Probe method

Every measurement below was taken in an independent copy of the tree at `57b231f`
(`…/scratchpad/work`, a full `cp -R` including `.git`, symlinks intact — verified, because a
`core.symlinks=false` checkout would falsely redden the symlink contract 18 times). Baseline:
`Ran 247 tests … OK`, zero failures. Each probe edits one anchor whose occurrence count is asserted
to be exactly 1, runs the full suite, restores the file, and asserts the restored bytes equal the
original; a post-restore run confirms the tree is green again. Reported figures are **set
differences** against the green baseline, per `CLAUDE.md`.

| Probe | Subject | Reddened set |
|---|---|---|
| D1 | the inherited-effort bullet, deleted | `test_the_effort_rule_has_exactly_one_home`, `test_the_inherited_effort_is_a_resolution_the_orchestrator_owns` |
| D2 | `start-impl`'s "State your own resolved model and effort" paragraph, deleted | `test_start_impl_states_its_own_resolved_tier_before_launching` |
| D3 | Step 1 item 1, deleted | `test_step_one_detects_a_tier_lever_per_launch_call` |
| D4 | the launch-call record line, deleted | `test_the_launch_call_is_chosen_by_rule_and_recorded` |
| D5 | effort rule — per-agent resolution, deleted | `test_the_effort_coordinate_resolves_per_card_or_states_its_fallback` |
| D6 | effort rule — session-wide check, deleted | `test_the_effort_coordinate_resolves_per_card_or_states_its_fallback` |
| D7 | the Step 2 runtime table, deleted | `test_every_declared_runtime_gets_a_tier_mapping`, `test_every_runtime_row_resolves_both_coordinates_per_agent` |
| D8 | the single-tier clause, deleted | `test_the_effort_coordinate_resolves_per_card_or_states_its_fallback` |
| D9 | the new substitution prohibition, deleted | `test_the_inherited_effort_is_a_resolution_the_orchestrator_owns` |
| D10 | the tier-lever sentence in Step 1, deleted | `test_step_one_detects_a_tier_lever_per_launch_call` |
| D11 | the `Agent`/`Workflow` enumeration sentence, deleted | **nothing** — see IV-01 |
| D12 | the three-branch call-selection rule, deleted | `test_the_launch_call_is_chosen_by_rule_and_recorded` |
| D13 | the failure-escalation ladder, deleted | `test_a_failed_card_escalates_one_step_and_the_report_records_it` |
| D14 | the failed-attempt escalation reason, deleted | `test_a_failed_card_escalates_one_step_and_the_report_records_it` |
| D15 | `impl-verify`'s `Reasoning tier applied` field, deleted | `test_the_reasoning_tier_applied_label_matches_across_both_templates` |
| D16 | the adapter's verification-report record line, deleted | **nothing** — see IV-05 |
| D17 | `start-impl`'s failed-card ladder line, deleted | **nothing** — see IV-05 |
| D18 | the round-announcement obligation, deleted | **nothing** — see IV-03 |
| D19 | the round-boundary progress clause, deleted | **nothing** — see IV-03 |
| S-A | a fourth runtime declared in `install.sh` | `test_every_declared_runtime_gets_a_tier_mapping`, `test_every_runtime_row_resolves_both_coordinates_per_agent` |
| S-B | Step 2's table reverted to its pre-`IMPL-32` three-column shape | `test_every_runtime_row_resolves_both_coordinates_per_agent` |
| S-C | Step 2's coordinate sentence renamed (`model` → `engine`) | `test_every_runtime_row_resolves_both_coordinates_per_agent` |
| S- | the effort half dropped from the Codex row | `test_every_runtime_row_resolves_both_coordinates_per_agent` |
| S~ | `per-agent` dropped from the Claude Code row | `test_every_runtime_row_resolves_both_coordinates_per_agent` |
| S+ | a fourth **row** added for an undeclared runtime | nothing — correct, see *Invariant S* below |
| C-1 | `**The agent API.**` added, new framing left byte-intact | `test_step_one_detects_a_tier_lever_per_launch_call` |
| C-2 | new framing replaced by the retired one (one-sided control) | `test_step_one_detects_a_tier_lever_per_launch_call` |
| H1 | the record heading reverted to implementation-only | `test_the_launch_call_is_chosen_by_rule_and_recorded`, `test_the_report_records_both_coordinates_and_which_was_inherited` |
| L1 | `impl-verify`'s label reworded (divergence, not deletion) | `test_the_reasoning_tier_applied_label_matches_across_both_templates` |
| 7A′ | the IMPL-7 normalization reverted in the test | `test_the_adapter_states_the_verification_tier_floor` |
| 7B | the verification-floor bullet deleted | `test_the_adapter_states_the_verification_tier_floor` |
| 5A | the effort rule's wording planted in `brain-memory/setup/README.md` | `test_the_effort_rule_has_exactly_one_home` |
| 5B | the effort rule's only home reworded | `test_the_effort_rule_has_exactly_one_home`, `test_the_inherited_effort_is_a_resolution_the_orchestrator_owns` |

---

## Per-card verification

### IMPL-1 — The orchestrator's own effort is a live value, never a config read ✅

**Status:** The inherited-effort bullet now names the live source, rules the config file out with the
measured case, and states the ask-the-operator fallback; the rule is guarded on both halves.

**DoD checklist:**
- [x] The bullet states the effort is the value the session is running at — `references/runtime-execution.md:75-76`, "**That effort is a live value** — the one the session is actually running at"
- [x] `~/.claude/settings.json` named inadmissible with one clause on why — `:77-78`, "record a default, and the one measured resolution read `high` there while the session was running at `max`"
- [x] The ask-the-operator fallback is stated and cites rather than restates — `:79-80`, "**ask the operator** before launching (*Where a mapping is genuinely unknown*, below)". **Deviation:** cited by section name, not by the DoD's literal `:75-76`, because this round's own edits move those lines. Recorded in the implementation report; the citation resolves (`:102-103`)
- [x] `grep -nE 'settings\.json' references/runtime-execution.md` matches — 1 hit at `:77`, value at emission was no match
- [x] IMPL-6's invariant P covers this bullet — `test_the_inherited_effort_is_a_resolution_the_orchestrator_owns` asserts all four new clauses; probes D1 and D9 confirm
- [x] Full Python suite green; `ruff format --check .` and `ruff check .` green — re-run here

**Tests:** Unit ✅ 1/1 (`test_the_inherited_effort_is_a_resolution_the_orchestrator_owns`), passing.
Integration ✅ full suite 247/247; no family exceeds its ceiling (re-measured).

**Edge cases:**
- ✅ A runtime whose session effort genuinely is a file setting — the shipped wording forbids
  *inferring* from the file, not stating an observed equality.
- ✅ No per-runtime table row added; the rule sits in Step 2's prose, one rule for every runtime.

**Architecture:** ✅ Single file, the adapter, as scoped.

---

### IMPL-2 — Name the `Workflow` launch call and the opt-in it costs ✅

**Status:** Both calls are named with real parameter sets in Step 1, the three-branch selection rule
sits once in Step 2 with an explicit "ask for nothing" branch, and `start-impl` cites rather than
restates. The *obligation* to enumerate is guarded; the concrete enumeration is not (IV-01).

**DoD checklist:**
- [x] `grep -c Workflow references/runtime-execution.md` ≥ 1 — measured `1`, value at emission `0`
- [x] Both calls named with their real parameter sets including that `Agent` has no `effort` — `:20-22`
- [x] The three-branch rule is stated once, in Step 2, and the single-tier branch asks for nothing — `:64-70`, "proceed on the simpler call and **ask for nothing**"
- [x] `start-impl/SKILL.md` cites and does not restate — `:64-66`; `grep -c "more than one tier" start-impl/SKILL.md` → `0`, adapter → `1`
- [x] IMPL-6's invariant C covers the enumeration — `test_step_one_detects_a_tier_lever_per_launch_call`; probes D3, D10, C-1 confirm it is live and two-sided
- [x] Full suite green; ruff green

**Tests:** Unit ✅ `test_step_one_detects_a_tier_lever_per_launch_call`,
`test_the_launch_call_is_chosen_by_rule_and_recorded`. Integration ✅ full suite; payload budget
exits 0; delivery family 70,633 B against its (re-recorded) 78,000 B ceiling.

**Edge cases:**
- ✅ A runtime exposing one call — "One call is the common case and answers all of this in a line"
  (`:24`) survives; the enumeration is not a required table.
- ✅ The opt-in is described by shape ("an explicit user opt-in to multi-agent orchestration"), and
  the guard does not pin a trigger word.

**Notes:** the shipped enumeration itself is deletable with zero test reddening — IV-01.

---

### IMPL-3 — An off-table effort licenses no model substitution ✅

**Status:** The prohibition is one sentence at the point of the misreading, citing the two rules it
defers to rather than restating either.

**DoD checklist:**
- [x] The prohibition is carried by the inherited-effort bullet in one sentence — `:82-85`
- [x] It names the failure concretely — "restore an on-table pair" by "substituting a different model"
- [x] No text added to the within-row rule; it keeps exactly one home — the *Advisory calibration*
      block is the only statement, and IMPL-3 added nothing to it. **Deviation:** cites the section
      name rather than `:102-114`, same recorded reason as IMPL-1
- [x] IMPL-6's invariant P asserts the prohibition — `assertIn("never licenses substituting a different model")`; probe D9 reddens on its deletion alone
- [x] Full suite green; ruff green

**Tests:** Unit ✅ invariant P. Integration ✅ full suite.

**Edge cases:**
- ✅ The `economy` row's "no `effort` parameter; sending one errors" carve-out survives verbatim at
  `:121`, and the bullet's closing clause ("one that rejects `effort` never acquires an implied
  value") is itself asserted.
- ✅ The prohibition is not phrased as "never use Fable 5"; it forbids the arithmetic route only.

---

### IMPL-4 — A card that fails is re-attempted one step up ✅

**Status:** The ladder, its bound, and the failed-attempt escalation reason all landed and are all
guarded. The card also carries the round's largest deviation — an operator-directed narrowing of the
escalation-reason list from four reasons to two — which held the boundary but left one internal
inconsistency (IV-02).

**DoD checklist:**
- [x] The failed attempt appears among the named escalation reasons — `:131-133`
- [x] The ladder is stated once, names `economy → standard → high`, and says explicitly that no
      fourth tier exists — `:93-95`. **Deviation:** it points at "the within-row alternative named
      under *Advisory calibration*" instead of naming `Opus 5` → `Fable 5` at Step 2. Verified
      necessary, not convenient: `test_the_adapter_resolves_tiers_against_the_live_environment`
      asserts no vendor name appears outside the dated table, so the literal DoD wording would have
      reddened an existing guard
- [x] The one-step-per-round bound is stated — `:96-97`, "One step per card per round, never a retry
      loop: a card that fails at the top of its ladder stays `failed`"
- [x] `start-impl`'s terminal path distinguishes impossible from failed and cites — `:214-218`
- [x] `grep -rniE 'prior attempt .*failed|re-attempted one step' references/runtime-execution.md`
      matches at `:93` and `:132`; value at emission was no match anywhere
- [x] `TIER_WORDS` unchanged and the vocabulary assertions still pass — `TIER_WORDS` does not appear
      in `d68dbf6..ab66266`; suite green
- [x] Full suite green; ruff green

**Tests:** Unit ✅ `test_a_failed_card_escalates_one_step_and_the_report_records_it`; probes D13 and
D14 both redden it. Integration ✅ `tests/test_lightweight_contract.py` in full.

**Edge cases:**
- ✅ A card failing at `economy` steps to `standard` — the ladder is explicit.
- ✅ A verification card's ladder starts at its floor — `:98`, by citation.
- ✅ A plan defect goes back to the guide rather than up a tier — `:98-100`.

**Boundary check on the narrowing (the guide planned an addition, the operator directed a
narrowing):** the calibration table's three rows are **byte-identical** to `d68dbf6`; the tier
vocabulary line is byte-identical; `TIER_WORDS` is untouched; no active instruction outside
`references/runtime-execution.md` references the removed reasons, so nothing dangles. **Coherence:**
no calibration combination became unreachable — `Fable 5 xhigh/high` is reachable by a prior
`failed` outcome and by the architectural/structural clause, `Opus 5 medium` also by a short
latency-sensitive workstream, `Luna xhigh` as a cost move. One inconsistency does survive: the
clause's promise that a prior failure buys `Opus 5 medium` over `Sonnet 5 xhigh` "for the re-attempt
alone" contradicts the ladder, which sends a failed `standard` card to `high` rather than sideways
inside `standard` — IV-02.

---

### IMPL-5 — `start-impl` cites the effort rule instead of restating it ✅

**Status:** The 658 B three-rule restatement is gone, replaced by an action plus a scoped citation,
and the one-home guard is two-sided by independent measurement.

**DoD checklist:**
- [x] `start-impl/SKILL.md` states the action and cites; it restates none of the three rules — `:68-72`
- [x] `grep -c "single-tier round needs no check"` → `start-impl` `0`, adapter `1`
- [x] `test_the_effort_rule_has_exactly_one_home` exists, derives its file set from
      `tracked_markdown_records()`, uses `assertEqual`, and asserts the sweep found > 20 files (so it
      cannot pass with zero subjects)
- [x] **Two-sided revert probe, re-executed here:** planting the wording in a second tracked file
      (`brain-memory/setup/README.md`) reddens exactly `test_the_effort_rule_has_exactly_one_home`
      (probe 5A); rewording the only home reddens
      `test_the_effort_rule_has_exactly_one_home` **and**
      `test_the_inherited_effort_is_a_resolution_the_orchestrator_owns` (probe 5B)
- [x] Net byte delta on `start-impl/SKILL.md` recorded — +632 B for the file across IMPL-2, IMPL-4,
      IMPL-5 and the out-of-card progress addition, decomposed in `context-budget.json`
- [x] Full suite green; ruff green

**Tests:** Unit ✅ the new one-home test plus the unchanged `test_the_uplift_rule_has_exactly_one_home`.
Integration ✅ the two-sided probe over the full suite, tree restored and byte-verified after each.

**Edge cases:**
- ✅ The two legitimate *touchpoints* survive — the needle is the rule's normative wording
  (`inherited effort is a resolution decision|the effort half of every agent`), not the topic
  "effort", which still appears in both files by design.
- ✅ The cancelling deltas on the delivery mandatory path were measured rather than assumed.

**Notes:** the implementation report's `P-IMPL5-B` **MISMATCH** admission is accurate — my probe 5B
reproduces exactly the two-test blast radius it reports against a one-test prediction. The direction
is more coverage, not less; nothing is hidden by it.

---

### IMPL-6 — Three invariants that make the adapter's tier rules falsifiable ✅

**Status:** The round's central gate. All nine specified deletions re-derived independently: every
one reddens at least one named test. S is genuinely structural; C is genuinely two-sided.

**DoD checklist:**
- [x] S, P and C each have at least one assertion, and **S is structural, not a phrase list** — see
      *Invariant S* below
- [x] Every new needle is whitespace-normalized — every new assertion matches against
      `" ".join(...split())`; `table_rows()` re-normalizes each cell
- [x] **Revert probes re-executed here with their exact reddened sets** — probes D1–D9 in the table
      above. **Nine of nine redden at least one named test; none measured 0.** The guide's recorded
      pre-round baseline of 0 of 232 was independently confirmed as a 232-test baseline at `d68dbf6`
- [x] C's two-sidedness proven — probe C-1 adds `**The agent API.**` while leaving
      `**Every call that launches a sub-agent**` byte-intact, and
      `test_step_one_detects_a_tier_lever_per_launch_call` still reddens. This is the half a
      presence-only check cannot buy, and it is measured, not asserted
- [x] The module docstring lists the new properties — a new module docstring adds properties 5
      (tier resolution) and 6 (one home per rule)
- [x] Full suite green; ruff and mypy green — re-run here

**Invariant S — structural, verified:** `test_every_runtime_row_resolves_both_coordinates_per_agent`
reads the coordinate names out of Step 2's own sentence via `COORDINATE_SENTENCE` and its row set out
of `install.sh` via `INSTALL_TARGET`. Four independent probes confirm it is not a phrase list:
renaming a coordinate in the artifact's own sentence reddens it (S-C), reverting the table to its
pre-`IMPL-32` three-column shape reddens it (S-B), dropping the effort half from a row reddens it
(S-), and dropping `per-agent` from a row reddens it (S~). Declaring a fourth runtime in `install.sh`
reddens it too, together with the older mapping test (S-A). Adding a fourth **row** for a runtime
nobody declared reddens nothing (S+) — that is correct rather than a gap: S asserts every *declared*
runtime has a conforming row, and a row for an undeclared runtime violates no invariant. The
brief's "add a fourth runtime row" is answered by S-A, the reading under which the row is real.

**Vacuous-guard sweep (`CLAUDE.md`'s five recorded instances):** `declared_runtimes()` now compares
`install.sh`'s targets to `RUNTIME_LABELS` with `assertEqual` **both ways**, so trimming the constant
to nothing fails instead of leaving every iterating assertion passing with zero subjects — the fourth
recorded instance is closed for this constant, not merely commented about.
`test_the_effort_rule_has_exactly_one_home` guards its own sweep size (`assertGreater(len(paths), 20)`).
No new assertion iterates a constant without also deriving that constant from an artifact.

**Tests:** Unit ✅ 10 new tests in `tests/test_lightweight_contract.py` (measured:
`git diff -- tests/test_lightweight_contract.py | grep -cF '+    def test_'` → 10); Guide B added 5 to
`tests/test_finding_guard.py`; 232 + 15 = 247, matching the report. Integration ✅ the nine-deletion
matrix over the full suite, restored and byte-verified between each.

**Edge cases:**
- ✅ The suite is green after IMPL-1..5 landed; no probe reddened for a reason unrelated to its rule
  (each reddened set is the test that names the deleted rule).
- ✅ No sentence is pinned beyond what identifies its rule; the longest needle is one clause.
- ✅ The `economy` carve-out never reaches S — `table_rows()` is applied to Step 2's body only.

---

### IMPL-7 — The verification-tier assertion must pin the rule, not its line break ✅

**Status:** Normalized, needle unchanged, in-band clause gone, and the fix is demonstrably
load-bearing rather than cosmetic.

**DoD checklist:**
- [x] The assertion normalizes whitespace and its needle text is byte-identical to `d68dbf6`'s —
      diff shows only `reference = " ".join(self.runtime_reference().split())` changed
- [x] The in-band "keep the sentence unbroken" clause is gone — no hit anywhere outside `docs/` and
      the changelog; the bullet is re-wrapped to the prose margin at `:57-58`
- [x] **Two-sided probe re-executed:** the shipped bullet's wrapping now breaks the sentence across
      lines, so reverting the normalization reddens exactly
      `test_the_adapter_states_the_verification_tier_floor` (probe 7A′) — which is the same fact as
      "a re-wrap no longer reddens", read from the other side; deleting the bullet still reddens
      exactly that one test (probe 7B)
- [x] Suite stays at its post-IMPL-6 count; no new test added — the diff adds no `def test_` under
      this card
- [x] `impl-verify/SKILL.md`'s citing line still resolves — `impl-verify/SKILL.md:22` against
      `references/runtime-execution.md:57`
- [x] Full suite green; ruff green

**Tests:** Unit ✅ the normalized assertion against the re-wrapped bullet. Integration ✅ the
two-sided probe over the full suite.

**Edge cases:**
- ✅ Byte delta is negative on the mandatory path (−70 B, recorded); stated rather than re-recorded
  alone.
- ✅ Only this assertion was normalized in passing.

**Notes on the admitted vacuity:** the implementation report's `PROBE-7A` **vacuous** admission is
accurate and correctly classified. The original probe's "new" wrapping equalled the shipped wrapping,
so it could not fail either before or after — the fifth instance of the repository's
guard-that-cannot-fail pattern, this time inside a probe. The replacement, `PROBE-7A-CORRECTED`, does
prove what the original was meant to prove: because the shipped bullet's wrapping differs from
`d68dbf6`'s single-line form, reverting the normalization makes the raw match fail, which is exactly
the statement "the normalization, not the wrapping, is what carries the assertion". I re-derived it
independently (probe 7A′) rather than accepting the report's word for it.

---

### IMPL-8 — The verification tier becomes readable from the two artifacts ✅

**Status:** The field, the label match, and the widened record heading all landed; the label guard is
two-sided and the heading is guarded indirectly. The verification-specific list *line* is not
guarded (IV-05).

**DoD checklist:**
- [x] `grep -c "Reasoning tier applied" impl-verify/SKILL.md` → `1`, value at emission `0`
- [x] The label is byte-identical to `start-impl`'s — both are `**Reasoning tier applied:**`; the
      test extracts each from its own template's bold markup rather than from a literal
- [x] The adapter's record heading covers both report kinds (`:230`) and its list names the
      verification line (`:240-242`); `impl-verify:162`'s citation resolves to that text
- [x] One assertion pins the cross-artifact label match, derived from both templates — `FIELD_LABEL`
      over `markdown_blocks` selected by `TEMPLATE_MARKERS`
- [x] **Revert probe re-executed:** removing the field reddens
      `test_the_reasoning_tier_applied_label_matches_across_both_templates` by name (probe D15), and
      so does merely rewording one side without touching the other (probe L1) — the two-sided half
      the DoD did not require but the card's purpose does
- [x] `impl-verify/SKILL.md` byte delta recorded (+197 B) and delivery measured at 70,633 B, under
      the 71,000 B ceiling in force at the time
- [x] Full suite green; ruff green

**Tests:** Unit ✅ `test_the_reasoning_tier_applied_label_matches_across_both_templates`, plus the
removal probe. Integration ✅ full suite; payload budget; context-budget ceilings.

**Edge cases:**
- ✅ `impl-verify`'s `## Expected effects` obligation is undisturbed — the field was inserted into
  `## Verification moment` only.
- ✅ An unreadable implementing tier records `not stated` as an abstention — stated at `:240-242`,
  and exercised by this very report for IMPL-9.

---

### IMPL-9 — Round integration ✅

**Status:** Every family maximum re-measured here matches the re-recorded fixture exactly, and the
raised ceiling follows the recorded `headroom_rule` arithmetically rather than approximately.

**DoD checklist:**
- [x] All five family maxima re-measured live — independently reproduced with the suite's own
      `invocation_bytes()`:

      | Family | Max skill | Measured here | Recorded | Ceiling |
      |---|---|---|---|---|
      | review | extended-code-review | 54,079 B | 54,079 B | 56,000 |
      | delivery | start-impl | 70,633 B | 70,633 B | 78,000 |
      | experience | conversion-review | 108,959 B | 108,959 B | 117,000 |
      | design | design-prototype | 46,190 B | 46,190 B | 51,000 |
      | memory | vault-review | 55,926 B | 55,926 B | 59,000 |

      Every figure, every `measured_max_skill`, and the "design did not move" claim are correct.
      `context-budget.json` was re-recorded exactly once.
- [x] No ceiling raised without a measured breach and a written reason — the breach is of the
      recorded `headroom_rule`, not of the ceiling: 71,000 − 70,633 = **367 B**, against a rule that
      targets 10% (≈ 7,063 B). The rule was applied **as written, not approximated**:
      70,633 × 1.10 = 77,696.3, rounded up to the next 1,000 B = **78,000**. The same reasoning is
      already recorded in this fixture's own delivery rationale for the 64,000 → 71,000 raise
      ("200 B of headroom, which is noise, not budget"), so this is precedent, not novelty
- [x] `python3 tools/skill_payload_budget.py` exits 0, no `over-target`, no new exemption —
      `design-prototype` remains the sole exemption at 39,579 B, unchanged
- [x] `python3 references/finding_guard.py check --root . --base HEAD` passes —
      `finding guard: ok (103 findings, 107 cards, 14 open)`
- [x] `CHANGELOG.md` and `version.txt` untouched by this round — absent from
      `git diff --stat d68dbf6..ab66266`; both move only in the separate `57b231f` bump commit
- [x] Every card's probes executed with exact reddened sets recorded; mismatches reported rather than
      rounded — the report's ledger declares `P-IMPL5-B` MISMATCH and `PROBE-7A` vacuous, and both
      admissions reproduce here
- [x] Full gate block green; Node block status stated — re-run below

**Gate block, re-run independently at `57b231f`:**

| Gate | Result |
|---|---|
| `python3 -m coverage run --branch -m unittest discover -s tests -t .` | `Ran 247 tests … OK` |
| `coverage report --include='references/finding_guard.py' --fail-under=82` | 93% |
| `coverage report --include='tools/*' --fail-under=47` | 95% |
| `python3 references/finding_guard.py check --root . --base HEAD` | ok (103 findings, 107 cards, 14 open) |
| `python3 tools/skill_payload_budget.py` | exit 0, one exemption, unchanged |
| `python3 -m ruff format --check .` | 100 files already formatted |
| `python3 -m ruff check .` | All checks passed |
| `python3 -m mypy` | Success: no issues found in 3 source files |
| `shellcheck --severity=error` over tracked `*.sh` | exit 0 |
| Node block (`design-prototype/tools`) | **not required and not run** — `git diff --stat d68dbf6..ab66266` touches no path under `design-prototype/`; confirmed here, not taken on the report's word |

**Edge cases:**
- ✅ Guide B's concurrent growth is accounted: `review`, `experience` and `memory` each moved by
  exactly +880 B and nothing else, which reproduces on re-measurement.
- ✅ The re-record happened even though delivery's raise was not forced by a ceiling breach.

---

## Holistic audit

### Consistency across cards — ⚠️

The nine cards compose cleanly: IMPL-5's deletion and IMPL-2/IMPL-4's additions on
`start-impl/SKILL.md` net to +632 B and the file reads as one voice, not three patches; IMPL-6's
invariants assert text that IMPL-1..IMPL-5 landed and all of it exists; IMPL-7 and IMPL-8 share two
files with IMPL-6 without collision. One inconsistency survives *inside* IMPL-4's own subject: the
ladder and the within-row escalation clause disagree about a card that fails below `high` (IV-02).

### Regressions — ✅

247/247 green, from a 232-test pre-round baseline reproduced at `d68dbf6`. No previously passing test
was weakened: the only edit to an existing assertion is IMPL-7's normalization, whose needle text is
byte-identical and whose deletion probe still reddens. `test_the_uplift_rule_has_exactly_one_home`,
`test_the_adapter_resolves_tiers_against_the_live_environment`, `TIER_WORDS` and the calibration rows
are all untouched.

### Missed aspects — ⚠️

All four source findings (OP-01..OP-04) and all five inherited `IV-nn` refs are addressed in
substance, and every one of their recorded expected effects now reads the value the finding asked
for. OP-02's own observable (`grep -c Workflow`) is the one that nothing holds down (IV-01). Nothing
from the source reports was silently dropped.

### Implementation cleanliness — ✅

No debug or WIP content, no commented-out code, no TODOs added. The implementation report records
the discarded first attempt, the three `Stage 2 classifier error` re-runs, four citation-form
deviations, the operator-directed narrowing with a full before/after quote, and the out-of-card
progress addition with its measured +340 B — a level of disclosure that made this verification
cheaper and that I found accurate everywhere I checked it. `CLAUDE.md` and `CHANGELOG.md` were
updated in the correct commits.

### Quality metrics — ✅

`references/finding_guard.py` 93% branch coverage against a floor of 82; `tools/*` 95% against 47.
Neither file belongs to this guide, so these are unchanged-by-construction and re-measured to prove
it. No mutation tooling is configured. This guide's own changed files are Markdown and test code, so
no coverage subject moved.

### Security & performance of new code — ✅

No executable code changed under this guide. The ladder is explicitly bounded to one step per card
per round, which is the only unbounded-retry surface the round could have introduced, and the bound
is guarded (`test_a_failed_card_escalates_one_step_and_the_report_records_it` asserts "One step per
card per round, never a retry loop").

---

## Findings (sorted by severity)

| ID | Type | Severity | Source | Location | Problem | Recommendation |
|----|------|----------|--------|----------|---------|----------------|
| IV-01 | Uncovered rule | ⚠️ med. | IMPL-2 | `references/runtime-execution.md:20-22` | The round's headline addition — the sentence naming `Agent` and `Workflow` with their real parameter sets, the only place `Workflow` appears and OP-02's own measured observable — is unguarded. Deleting it drops `grep -c Workflow` from `1` to `0` and leaves the suite at 247/247 green (probe D11). Invariant C guards the *obligation* to enumerate but not the enumeration, so an editorial pass can silently return this file to the exact state OP-02 measured. | Add a structural half to `test_step_one_detects_a_tier_lever_per_launch_call`: assert Step 1 names **at least two** distinct launch calls and that at least one is recorded as carrying no `effort` parameter. Derive both from the section's own text; do not pin the host-specific call names, which the round rightly declined to do. |
| IV-02 | Rule conflict | 💡 low | IMPL-4 | `references/runtime-execution.md:93-95` against `:131-134` | The narrowed escalation clause says a prior `failed` outcome buys `Opus 5 medium` over `Sonnet 5 xhigh` "for the re-attempt alone", but the ladder says a failed card's step is the **next tier** while one exists — so a failed `standard` card re-attempts at `high`, never sideways inside the `standard` row. The two rules give different answers for the same situation, and the `standard`-row half of the clause has no reachable case. Nothing tests either reading. | Scope the clause to the row where the ladder's step is within-row: state that a prior `failed` outcome buys the within-row alternative **at `high`**, where no further tier exists, and that below `high` the ladder's tier step is the re-attempt. Extend `test_a_failed_card_escalates_one_step_and_the_report_records_it` with the scoping clause. |
| IV-03 | Unguarded addition | 💡 low | holistic (out-of-card deviation) | `start-impl/SKILL.md:78-81`, `:228` | The operator-directed round-announcement obligation and the round-boundary progress clause landed outside any card and nothing guards either: deleting them leaves 247/247 green (probes D18, D19). They also carry +340 B on the delivery family's mandatory path — 93% of the 367 B of headroom whose disappearance justified re-flooring delivery's ceiling — so an unguarded addition is paying a measured budget cost. The placement itself is right: the announcement sits in "How to launch a round" step 1 and the reprint in `## PROGRESS TRACKING`. | Add one assertion in `tests/test_lightweight_contract.py` that `start-impl/SKILL.md` states the round's place before launching (cards done of total, round N of M, this round's card IDs) and reprints at every round boundary. Derive the needle from the section body, normalized, as the round's other new assertions do. |
| IV-04 | Record gap | 💡 low | IMPL-9 | `…-impl-report-20260803-2345.md:22-31` | The implementation report's `Reasoning tier applied` table carries rows for Guide A rounds 1–4, Guide B rounds 1–3 and the audits, but **none for Workstream D / IMPL-9** — the guide's own Round 5. `references/runtime-execution.md:235-236` requires the tier applied per workstream, so the round that re-recorded the context budget is the one workstream whose tier is unstated. This verification records it as `not stated`, the abstention IMPL-8 provided for. | In the next round's implementation report, give the integration workstream its own row rather than letting it inherit the orchestrator's tier implicitly; consider naming the integration round explicitly in `start-impl/SKILL.md`'s record instruction. |
| IV-05 | Uncovered rule | 💡 low | IMPL-4, IMPL-8 | `references/runtime-execution.md:240-242`; `start-impl/SKILL.md:217-218` | Two rules this round added to close cited-text gaps are themselves unguarded: the adapter's verification-report record line (the text that makes `impl-verify:162`'s citation resolve) and `start-impl`'s failed-card ladder line (IMPL-4's fourth DoD bullet). Deleting either leaves 247/247 green (probes D16, D17). The *heading* above the first is guarded — reverting it reddens two tests (probe H1) — so the gap is the list item, and deleting it restores exactly the dangling attribution IMPL-8 was written to prevent. | Extend `test_the_report_records_both_coordinates_and_which_was_inherited` to assert the record section names the verification report's own line, and add the failed-vs-impossible distinction to the `start-impl` assertions that already read that file. |

## Expected effects

| Finding | Observable | Read how | Value at emission |
|---|---|---|---|
| `docs/impl-guides/operator-findings-20260803-2125-impl-guide-20260803-2140-verify-report-20260804-0030.md#IV-01` | a named test that reddens when Step 1's `Agent`/`Workflow` enumeration sentence is deleted from `references/runtime-execution.md` | delete the sentence beginning "Claude Code today exposes two:" through "…multi-agent orchestration." and run `python3 -m unittest discover -s tests -t .` | 0 of 247 reddened, suite `OK`; `grep -c Workflow references/runtime-execution.md` falls `1 → 0` with the suite still green (measured 2026-08-04, probe D11) |
| `docs/impl-guides/operator-findings-20260803-2125-impl-guide-20260803-2140-verify-report-20260804-0030.md#IV-02` | whether the ladder and the within-row escalation clause name the same re-attempt for a card that fails at `standard` | read `references/runtime-execution.md:93-95` against `:131-134` | they disagree — the ladder steps to `high`, the clause offers `Opus 5 medium` inside `standard` "for the re-attempt alone"; `test_a_failed_card_escalates_one_step_and_the_report_records_it` asserts neither reading |
| `docs/impl-guides/operator-findings-20260803-2125-impl-guide-20260803-2140-verify-report-20260804-0030.md#IV-03` | named tests that redden when the round-announcement obligation or the round-boundary progress clause is deleted from `start-impl/SKILL.md` | delete `:78-81`'s announcement clause, run the suite; restore, delete `:228`'s ", and again at every round boundary," and run it again | 0 of 247 for each deletion, suite `OK` both times (measured 2026-08-04, probes D18 and D19) |
| `docs/impl-guides/operator-findings-20260803-2125-impl-guide-20260803-2140-verify-report-20260804-0030.md#IV-04` | the set of workstreams carrying a row in an implementation report's `Reasoning tier applied` table, compared against that guide's execution-plan rounds | read the report's tier table against the guide's `## Execution plan` round table | 4 of the guide's 5 rounds have a row; Round 5 / Workstream D / IMPL-9 has none |
| `docs/impl-guides/operator-findings-20260803-2125-impl-guide-20260803-2140-verify-report-20260804-0030.md#IV-05` | named tests that redden when the adapter's verification-report record line or `start-impl`'s failed-card ladder line is deleted | delete `references/runtime-execution.md:240-242`, run the suite; restore, delete `start-impl/SKILL.md:217-218` and run it again | 0 of 247 for each deletion, suite `OK` both times (measured 2026-08-04, probes D16 and D17) |

A finding with no admissible expected effect is a defect of the finding, per
`references/review-lifecycle.md`.

Here the Observable is the regression's own symptom — what the `IV-nn` row reports broke — not the
originating card's Definition of Done, which `## Card verification` already covers.

## Recommendation

⚠️ **Requires fixes** — 5 findings to address, none of them blocking. All nine cards are `verified`:
every Definition-of-Done bullet was measured rather than read, the round's central gate (nine
deletions, each now reddening a named test) was re-derived independently and passed nine of nine, and
the two admissions the implementation report volunteered — `PROBE-7A` vacuous, `P-IMPL5-B` mismatched
— both reproduce exactly as described. The findings are one medium-severity uncovered rule (IV-01)
and four low-severity gaps, all of the same family the round itself was created to close, which is
the right kind of leftover for a round about falsifiability. Run
`/impl-guide docs/impl-guides/operator-findings-20260803-2125-impl-guide-20260803-2140-verify-report-20260804-0030.md`
to generate fix cards.

## Suggested CLAUDE.md Updates

### Known Issues Updates
- No new Known Issues entry is warranted; IV-01..IV-05 are open review findings and the graph is
  their register (`finding_guard.py open`), per `## Current state`.

### Pattern Clarifications
- `## Gotchas`, the "Derive a regression guard from the invariant" entry: the fifth instance is
  already recorded. Worth one added clause — **a probe that adds text is as falsifiable as one that
  deletes it, and the two-sided probe is the cheaper proof**: `PROBE-7A` tried to prove "a re-wrap
  is now harmless" by re-wrapping, which cannot fail; reverting the *fix* proves the same statement
  from the side that can.

### New Patterns to Document
- **Structural invariant assertion** — `test_every_runtime_row_resolves_both_coordinates_per_agent`
  reads its coordinate names out of the artifact's own sentence and its row set out of `install.sh`,
  so an editorial rename, a shape change and a new runtime all redden it with no test edit. This is
  the shape to copy for the next adapter guard, and it is now measured, not just claimed
  (probes S-A, S-B, S-C, S-, S~).
- **Two-way constant assertion** — `declared_runtimes()` compares `install.sh`'s targets to
  `RUNTIME_LABELS` with `assertEqual` in both directions, closing the "guard that iterates a
  constant" class for that constant. Worth naming beside the existing `MEASURED_CASES` note.

## Suggested Memory Updates

- **Verification preference confirmed:** a probe ledger is only evidence when the verifier re-derives
  it. Every claim in this round's ledger held, which is the argument for keeping the ledger — but the
  three uncovered rules this verification found (IV-01, IV-03, IV-05) were all *outside* the nine the
  ledger enumerated. A ledger proves the listed subjects; it says nothing about the unlisted ones,
  and the next round's probe matrix should be derived from the diff rather than from the card list.

## Next step

To generate a fix plan from these findings, run:
`/impl-guide docs/impl-guides/operator-findings-20260803-2125-impl-guide-20260803-2140-verify-report-20260804-0030.md`

## Handoff
- Source: `docs/impl-guides/operator-findings-20260803-2125-impl-guide-20260803-2140.md`, `docs/impl-guides/operator-findings-20260803-2125-impl-guide-20260803-2140-impl-report-20260803-2345.md`
- Scope: `docs/impl-guides/operator-findings-20260803-2125-impl-guide-20260803-2140.md#IMPL-1`, `docs/impl-guides/operator-findings-20260803-2125-impl-guide-20260803-2140.md#IMPL-2`, `docs/impl-guides/operator-findings-20260803-2125-impl-guide-20260803-2140.md#IMPL-3`, `docs/impl-guides/operator-findings-20260803-2125-impl-guide-20260803-2140.md#IMPL-4`, `docs/impl-guides/operator-findings-20260803-2125-impl-guide-20260803-2140.md#IMPL-5`, `docs/impl-guides/operator-findings-20260803-2125-impl-guide-20260803-2140.md#IMPL-6`, `docs/impl-guides/operator-findings-20260803-2125-impl-guide-20260803-2140.md#IMPL-7`, `docs/impl-guides/operator-findings-20260803-2125-impl-guide-20260803-2140.md#IMPL-8`, `docs/impl-guides/operator-findings-20260803-2125-impl-guide-20260803-2140.md#IMPL-9`, IV-01, IV-02, IV-03, IV-04, IV-05
- State: `verified`
- Evidence: `57b231f; 247/247 python3 -m unittest discover -s tests -t .; nine-deletion gate re-derived independently, 9 of 9 redden a named test (probes D1-D9); invariant S structural (S-A, S-B, S-C, S-, S~), invariant C two-sided in isolation (C-1); IMPL-5 two-sided (5A, 5B); IMPL-7 normalization load-bearing (7A'); all five family maxima re-measured with invocation_bytes() and equal to the re-recorded fixture; full CLAUDE.md gate block green; Node block not required (no design-prototype/ path in d68dbf6..ab66266)`
- Next: `/impl-guide docs/impl-guides/operator-findings-20260803-2125-impl-guide-20260803-2140-verify-report-20260804-0030.md`
