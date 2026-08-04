# Implementation Verification Report

## Verification moment
- **Date:** 2026-08-04 10:41:00
- **Branch:** `main`
- **Commit:** `902df9b` — chore: bump version to 5.10.0 [post-impl] — the round under verification.
  A concurrent session committed `b1b112b` (`docs: two findings from the tier row the adopted habit
  produced [OP-01, OP-02]`) partway through this run; it adds a new report under `docs/audits/` and
  touches no file this guide's cards own. Every measurement below was taken against the round's own
  tree, and the open-set figures are given both before and after that commit landed.
- **Impl guide:** `docs/impl-guides/operator-findings-20260804-0832-impl-guide-20260804-0837.md`
- **Implementation report:** `docs/impl-guides/operator-findings-20260804-0832-impl-guide-20260804-0837-impl-report-20260804-1017.md`
- **Source reports:** `docs/audits/operator-findings-20260804-0832.md`,
  `docs/audits/operator-findings-20260803-2345.md`,
  `docs/impl-guides/operator-findings-20260803-2125-impl-guide-20260803-2140-verify-report-20260804-0030.md`
- **Reviewer:** Claude (impl-verify skill)
- **Toolkit version:** 5.10.0
- **Reasoning tier applied:**
  - *This verification:* single-agent sequential — no sub-agent launch call was used, so no
    per-agent coordinate was resolved. Model: **Opus 5**, the model this session runs on, which is
    the `high` row's first-listed model and therefore clears the verification floor for every card
    (the strongest implementing tier in the round is `high`). Effort: **not stated by the operator
    in this turn** and deliberately not inferred from `~/.claude/settings.json` —
    `references/runtime-execution.md` forbids reading it there, and the abstention is recorded
    rather than guessed. Never `economy`.
  - *Implementing tier, read from the implementation report:* Workstream A (IMPL-1, IMPL-2) and
    Workstream B (IMPL-3, IMPL-4) — tier `high` → **Opus 5 at `xhigh`**, per-agent via `Workflow`.
    Workstream C (IMPL-5..IMPL-8) and Workstream D (IMPL-9) — tier `standard` → **Sonnet 5 at
    `xhigh`**, per-agent. Integration (the orchestrating session) — model **not named** ("the model
    this session runs on"), effort recorded verbatim as **`ultracode`**. That row's unnamed model
    half is already carried as an open finding by `docs/audits/operator-findings-20260804-1033.md`
    from the concurrent session, so this report does not re-emit it.

## Dashboard

| Metric | Value |
|--------|-------|
| Total cards | 9 |
| ✅ Implemented | 9 (100%) |
| ⚠️ Partial | 0 (0%) |
| ❌ Not implemented | 0 (0%) |
| 🔀 Differently than plan | 0 |
| 🗑️ No longer needed | 0 |
| Total DoD points | 57 |
| DoD points met | 57 (100%) |
| Tests required | 9 cards' scenarios |
| Tests existing | 9 (100%) |
| Tests passing | 280 / 280 |
| Branch coverage (changed files) | `references/finding_guard.py` 93% (floor 82); `tools/*` 83% (floor 47), `tools/probe_runner.py` 81% |
| Mutation score (changed files) | N/A — no mutation harness configured on the Python side |
| New findings (holistic audit) | 3 |

## Completion score: 100%

`(9 × 1.0 + 0 × 0.5) / (9 − 0) × 100 = 100%`

---

## Card verification

| Card | Outcome | Evidence |
|------|---------|----------|
| `docs/impl-guides/operator-findings-20260804-0832-impl-guide-20260804-0837.md#IMPL-1` | verified | `review-cycle/SKILL.md` at `9fc4a38`, 18,803 B, payload budget `ok`; all five termination elements present under their own headings; `review-cycle/references` resolves; `./install.sh` run twice, identical output, 20 skills / 40 links; every one of the file's seven `references/*` citations resolves, including `goal-loop.md`'s K=2 and bound=5 defaults |
| `docs/impl-guides/operator-findings-20260804-0832-impl-guide-20260804-0837.md#IMPL-2` | verified | `PROBE-A1-CORRECTED` reddens exactly `test_every_family_and_every_installed_skill_is_accounted_for` (ran=43); `claim_threshold` still `0.5`; `grep -c 0.5 …/routing-briefs.json` = 10, identical at `9e0db68`, `7745b34` and HEAD; three new briefs, direct brief won outright |
| `docs/impl-guides/operator-findings-20260804-0832-impl-guide-20260804-0837.md#IMPL-3` | verified | `PROBE-3A` and `PROBE-3B-CORRECTED` both reproduce their recorded reddened sets (ran=103); `check --root . --base HEAD` ok and `open` does not list `…-2053.md#IV-01`; guard branch coverage 93% |
| `docs/impl-guides/operator-findings-20260804-0832-impl-guide-20260804-0837.md#IMPL-4` | verified | `PROBE-4A` reddens `test_a_payload_that_leaves_the_file_byte_identical_is_refused` (ran=23); both 2140 replay fixtures traced verbatim to `…-2345.md:304,307`; all 13 probes this report ran restored the tree byte-for-byte (`git status --porcelain` empty each time) |
| `docs/impl-guides/operator-findings-20260804-0832-impl-guide-20260804-0837.md#IMPL-5` | verified | `PROBE-5A` reddens `test_step_one_detects_a_tier_lever_per_launch_call` (ran=44); the added assertion contains neither `Workflow` nor `Agent` as a literal — the call name is matched by the generic `LAUNCH_CALL_NAME` regex |
| `docs/impl-guides/operator-findings-20260804-0832-impl-guide-20260804-0837.md#IMPL-6` | verified | `PROBE-6A` reddens `test_a_failed_card_escalates_one_step_and_the_report_records_it` (ran=44); the `economy` row is explicitly scoped in the same clause, which the card's edge case demanded |
| `docs/impl-guides/operator-findings-20260804-0832-impl-guide-20260804-0837.md#IMPL-7` | verified | `PROBE-7A` and `PROBE-7B` independently redden `test_start_impl_announces_round_place_and_reprints_progress_at_boundaries` — one per half, so neither half rides on the other (ran=44 each) |
| `docs/impl-guides/operator-findings-20260804-0832-impl-guide-20260804-0837.md#IMPL-8` | verified | `PROBE-8A` reddens `test_the_report_records_both_coordinates_and_which_was_inherited`; `PROBE-8B` reddens `test_start_impl_states_its_own_resolved_tier_before_launching` (ran=44 each) |
| `docs/impl-guides/operator-findings-20260804-0832-impl-guide-20260804-0837.md#IMPL-9` | verified | all five family maxima re-derived live with `invocation_bytes()` and every one equals the recorded figure to the byte; full gate block green including the Node block re-run independently here; `CHANGELOG.md`/`version.txt` untouched by all three card commits |

---

## Probe results

Every probe below was re-specified from scratch in this session against the current artifact and run
with `python3 tools/probe_runner.py --spec …`, never by hand. All ten specs passed `--validate-only`
before any of them ran. Commands are scoped to the module that owns the assertion, so each set
difference is against **that command's** baseline, not the suite's; the baseline was green in every
case. `PROBE-3B` and `PROBE-A1` are recorded twice: the first pair are mismatches against **my**
predictions, kept rather than deleted, because a re-specified probe that misses is evidence about the
probe and not about the guard. Both corrections then reproduce the implementation report's recorded
sets exactly.

| Probe | Card | Verdict | Reddened (set difference) |
|-------|------|---------|---------------------------|
| `PROBE-5A` | `…-0837.md#IMPL-5` | match | `test_step_one_detects_a_tier_lever_per_launch_call` (ran=44) |
| `PROBE-6A` | `…-0837.md#IMPL-6` | match | `test_a_failed_card_escalates_one_step_and_the_report_records_it` (ran=44) |
| `PROBE-7A` | `…-0837.md#IMPL-7` | match | `test_start_impl_announces_round_place_and_reprints_progress_at_boundaries` (ran=44) |
| `PROBE-7B` | `…-0837.md#IMPL-7` | match | `test_start_impl_announces_round_place_and_reprints_progress_at_boundaries` (ran=44) |
| `PROBE-8A` | `…-0837.md#IMPL-8` | match | `test_the_report_records_both_coordinates_and_which_was_inherited` (ran=44) |
| `PROBE-8B` | `…-0837.md#IMPL-8` | match | `test_start_impl_states_its_own_resolved_tier_before_launching` (ran=44) |
| `PROBE-3A` | `…-0837.md#IMPL-3` | match | `test_a_discharged_row_closes_a_finding_whose_residue_cannot_converge` (ran=103) |
| `PROBE-3B` | `…-0837.md#IMPL-3` | mismatch | `test_a_discharge_leaving_a_convergent_card_unresolved_is_refused`, `test_a_discharge_naming_no_card_that_could_still_converge_is_refused`, `test_a_discharge_without_the_cited_verified_outcome_is_refused` (ran=103) — my payload deleted both graph checks, so it reddened one test **more** than predicted |
| `PROBE-3B-CORRECTED` | `…-0837.md#IMPL-3` | match | `test_a_discharge_naming_no_card_that_could_still_converge_is_refused`, `test_a_discharge_without_the_cited_verified_outcome_is_refused` (ran=103) |
| `PROBE-4A` | `…-0837.md#IMPL-4` | match | `test_a_payload_that_leaves_the_file_byte_identical_is_refused` (ran=23) |
| `PROBE-A1` | `…-0837.md#IMPL-2` | mismatch | `test_every_skill_outside_the_evidence_set_declares_its_gap` (ran=43) — my payload removed the `gaps` entry, which the accounting test does not read; it reads `family["skills"]` |
| `PROBE-A1-CORRECTED` | `…-0837.md#IMPL-2` | match | `test_every_family_and_every_installed_skill_is_accounted_for` (ran=43) |
| `PROBE-IV-A` | holistic — `IMPL-4` | green-control | — (ran=280) — deleting `start-impl`'s whole `## Probe results` section reddens nothing |
| `PROBE-IV-B` | holistic — `IMPL-4` | green-control | — (ran=280) — same for `impl-verify`'s `## Probe results` section |
| `PROBE-IV-C` | holistic — `IMPL-4` | green-control | — (ran=280) — same for `start-impl`'s Step 9 probe-specification instruction |
| `PROBE-IV-D` | holistic — `IMPL-1` | green-control | — (ran=280) — deleting `review-cycle`'s entire `## Termination` section (3,893 B) reddens nothing |
| `PROBE-IV-E` | holistic — `IMPL-1` | green-control | — (ran=280) — same for `## The boundary: this skill invokes nothing` (1,170 B) |
| `PROBE-IV-F` | holistic — `IMPL-1` | green-control | — (ran=280) — same for `## Operator gates` (1,332 B) |

The six `green-control` rows are the evidence behind `IV-01` and `IV-02`. Each declares what staying
green demonstrates, which is what makes a green run evidence rather than an absence — the
distinction `tools/probe_runner.py` was built to draw. The tree was verified byte-for-byte identical
after every run.

---

## Per-card verification

### IMPL-1 — A skill that emits the cycle as a goal-loop plan instead of running it ✅

**Status:** `review-cycle/SKILL.md` exists, emits a plan, and invokes nothing. Read in full.

**DoD checklist:**
- [x] Emits a plan and invokes no other skill — `review-cycle/SKILL.md:38-54` states the boundary
      with its reason, and every skill name in the file appears only inside emitted plan text or
      inside the prohibition itself. The one command it runs is `finding_guard.py open`, read-only.
- [x] Both pipelines named and enumerated — `:85-107`. `full` reaches `/redo-code-review` at step 8;
      `delivery` explicitly "never reaches `/redo-code-review`".
- [x] All five termination elements, each under its own heading — `:114` open set not count,
      `:129` stall, `:135` round bound, `:142` severity floor, `:157` why zero is not the default.
- [x] The measured non-convergence case — `:159-161`, 13 cards closed and 7 findings emitted,
      attributed to the 2140 round at `9e0db68`.
- [x] Every operator gate enumerated, and the loop stops rather than decides — `:181-200`, four
      gates, each pausing and asking.
- [x] `review-cycle/references` resolves (`readlink` → `../references`, and
      `review-cycle/references/review-lifecycle.md` opens); `./install.sh` run twice with identical
      output — 20 skills, 40 links, 2 agents.
- [x] `python3 tools/skill_payload_budget.py` exit 0, `review-cycle 18803 B ok`, no new exemption.
- [x] Full Python suite 280/280 OK; `ruff format --check` 103 files formatted; `ruff check` passed.

**Tests:** Unit — IMPL-2's assertions, present and passing. Integration — full suite, payload budget,
skill-count and symlink contracts all green. The symlink contract sweeps `ROOT.glob("*/SKILL.md")`,
so the new directory is covered without being listed.

**Edge cases:**
- ✅ No goal loop at all — `:298-300` makes the plan the whole deliverable.
- ✅ Cycle entered mid-flight — `:302-303`, `delivery` accepts an existing artifact.
- ✅ `redo-code-review`'s fresh-session contract — `:304-306`, hands it a fresh invocation and says
      why.

**Architecture:** ✅ Correct layer — a `SKILL.md` plus the standard symlink; no code, no state.

**Notes:** Two things I checked that the DoD did not ask for and both hold. First, every one of the
seven `references/*` paths the skill cites resolves, and the two defaults it attributes to
`references/goal-loop.md` (stall `K = 2`, bound `5`) are genuinely recorded there at `:114-115` —
this round has spent three findings on dangling citations, so it was worth confirming the new skill
adds none. Second, I materialized the documented cycle-plan template as a real file under
`docs/impl-guides/` and ran `finding_guard.py check`: it passed unchanged at 112 findings / 116 cards
/ 7 open, so the artifact this skill emits neither manufactures identities nor trips the Handoff
rule. The absent five-field Handoff is deliberate and is argued in `families.json`.

---

### IMPL-2 — Wire the twentieth skill into the fixtures that already sweep all of them ✅

**Status:** Registered, routed, re-measured, with every ratio move accounted for.

**DoD checklist:**
- [x] Appears in `families.json` — in the `delivery` family's `skills` list, and in that family's
      `gaps` with a written reason arguing why an orchestrator that mints no finding ID cannot be an
      evidence skill. The card asked for the argument, not just the entry.
- [x] Three routing briefs — direct (won outright, 13.0213; runner-up `impl-guide` at 0.227),
      Polish (won outright, 5.5), and a paraphrase recorded as a `known_limit` after six measured
      attempts.
- [x] Every moved brief re-recorded with its reason; four new claimants across two briefs are named
      `allowances` with the compression mechanism spelled out; **`claim_threshold` is still `0.5`**,
      byte-identical to `9e0db68`.
- [x] `grep -c 0.5 tests/fixtures/skill-behaviour/routing-briefs.json` = **10**, identical at
      `9e0db68`, `7745b34` and HEAD.
- [x] Every skill count reads 20 — `tests/test_skill_behaviour.py:45` and `:1138`; no `19` remains in
      any test module. The symlink contract globs skills dynamically.
- [x] Full suite green; ruff green.

**Tests:** Unit — routing sweep, family accounting, symlink contract, all passing.
`PROBE-A1-CORRECTED` proves the accounting is falsifiable.

**Edge cases:**
- ✅ Real overlap vs. compression is separated explicitly on each allowance: `latest-changes-review`
      is named as real topical overlap on "fix"; `brain-memory`, `kickstart` and `start-impl` are
      each named as ratio compression with unchanged scores.
- ✅ The symlink contract test was not run from a worktree — this round used a shared working
      directory throughout.

**Architecture:** ✅ Fixtures only, as scoped.

**Notes:** The paraphrase brief's `known_limit` records that review-cycle's *first draft* description
won this brief on a single meaningless token (`each`) and that the word was dropped before anything
was recorded. That is the honest disposition the fixture's own rules demand, and it is the harder
one to write.

---

### IMPL-3 — A finding whose planned work landed but cannot converge needs a legal closure ✅

**Status:** `discharged` shipped as a second decision word with a mandatory sixth cell, and closed
the ref the guide deliberately left open.

**DoD checklist:**
- [x] The plain no-override rule still refuses an unevidenced rejection of planned work —
      `references/finding_guard.py:779-786` keeps the conflict error verbatim and only exempts refs
      the artifact declared as discharges. `PROBE-3A` proves the carve-out itself is falsifiable.
- [x] The new form closes `…-2053.md#IV-01` specifically — `docs/audits/operator-decisions-20260804-0940.md`
      carries the row, `check --root . --base HEAD` is `ok`, and `open` no longer lists the ref. The
      card's own expected effect, whose value at emission was `verification open`, is met: the open
      set is exactly this round's own seven refs.
- [x] The enforcement split is named — `references/review-lifecycle.md:104-113` says which halves the
      checker re-derives ("both cards plan this finding, exactly one is `verified`, and every other
      card planning it is `verified` too") and which is content ("*Why* the named card cannot
      converge is the reason cell, and no checker reads it").
- [x] Two-sided revert probe — `PROBE-3A` (remove the carve-out → a legitimate closure is refused)
      and `PROBE-3B-CORRECTED` (remove the evidence requirement → an illegitimate one is accepted).
      Both reproduced here independently.
- [x] Branch coverage of `references/finding_guard.py` = **93%**, floor 82.
- [x] Byte delta measured against the `review` family's headroom: +1,605 B against 1,921 B — no
      breach, and the round did not silently absorb the shortfall. See Warnings.
- [x] `mypy` — no issues in 4 source files; suite green; ruff green.

**Tests:** Unit — accepted shape, shape missing its evidence, shape leaving a convergent card
unresolved, and the unchanged plain refusal, all present in `tests/test_finding_guard.py`.
Integration — `check` on the live tree, open set re-derived.

**Edge cases:**
- ✅ Three cards, two verified, one unconvergent — the rule is expressed as "every other card
      planning the finding is verified too", not as a count, and `_discharge_errors` implements it.
- ✅ A card that could still converge is refused — `test_a_discharge_leaving_a_convergent_card_unresolved_is_refused`
      exists and is reddened by the broader `PROBE-3B`.
- ✅ A finding no guide plans is pointed back at `rejected` rather than admitted.

**Architecture:** ✅ Deviation 2 in the implementation report is correct and better than the card:
the row-shape half genuinely cannot see another report's outcomes, so splitting it into
`_discharge_errors` called from `analyze` is the only place the graph is visible. Same error channel,
same prefix.

**Notes:** The refusal-drops-the-decision mechanic (`analyze` removing a refused discharge from
`artifact.decisions`) is the subtle part and it is right: without it a refusal would close the very
finding it refuses. It is directly tested.

---

### IMPL-4 — A probe gets a declared spec, a validating runner, and a recorded home ✅

**Status:** `tools/probe_runner.py` exists, refuses six classes before measuring, and both delivery
templates carry `## Probe results`.

**DoD checklist:**
- [x] A probe spec shape is declared with byte-exact payload and predicted set —
      `references/review-lifecycle.md:148-154`. *Caveat, carried as `IV-03` rather than as a DoD
      failure:* "in exactly one place" is met for the normative home, but that home's field list is
      a strict subset of what the runner requires.
- [x] Refuses a payload not present verbatim, before running anything — `validate():244-249`,
      asserted against the deliberately stale 2140 payload.
- [x] Refuses a payload leaving the file byte-identical — `:255-260`, and `PROBE-4A` proves the
      refusal is falsifiable.
- [x] Restore from a **working-tree** snapshot, verified byte-for-byte — `measure():303,313-316`,
      with `test_a_probe_run_leaves_the_working_tree_byte_identical`. Independently confirmed: 13
      probe runs here, `git status --porcelain` empty after every one.
- [x] The two 2140 specs replayed as fixtures, not invented — traced verbatim to
      `…-2345.md:304` (both stale method names) and `:307` (the trailing-prose description). The
      fixture *reads* the code half out of the live file rather than pasting it, so a shape change
      fails loudly instead of passing for the wrong reason, and each rejection is paired with a
      control so a refuse-everything runner cannot satisfy them.
- [x] Both delivery templates name where a probe result is recorded — `grep -c probe` is 6 and 6,
      was 0 and 0 at `9e0db68`.
- [x] `coverage report --include='tools/*' --fail-under=47` → 83%.
- [x] Floor entries — not applicable; the coverage checker requiring them is the Node one, and no
      `.js` file was added.
- [x] Suite, ruff, mypy green.

**Tests:** Unit — payload-not-found, ambiguous, inert, stale prediction, restore verification, set
difference, all present (23 tests). Integration — the runner's first real use is this round's own
ten probes, re-executed here.

**Edge cases:**
- ✅ Scoped command differenced against its own baseline — proven here three times (`ran=103`,
      `ran=103`, `ran=23`) against six full-suite runs in the same session.
- ✅ Known-red trees report a set difference, never a total.
- ✅ Not a required step for a card specifying no probe — `test_a_card_specifying_no_probe_is_not_a_failure`.

**Architecture:** ✅ `tools/` is the right home; nothing persists beyond the run.

**Notes:** The vacuous-probe distinction is drawn where it is actually drawable — before execution,
by refusing an inert payload and requiring a green probe to declare itself. That is the correct
answer to a question the card admitted the revert probe cannot close itself, and I exercised the
green-control path six times in this verification.

---

### IMPL-5 — The launch-call enumeration is guarded, not just its obligation ✅

**Status:** The assertion now counts launch calls structurally.

**DoD checklist:**
- [x] Counts structurally, not by fixed phrase — `LAUNCH_CALL_NAME = re.compile(r"`([A-Za-z][\w-]*)`\s*—\s*per-agent")`
      plus a distinctness assertion and a `NO_EFFORT_MARKER` regex.
- [x] No host-specific call name pinned — neither `Workflow` nor `Agent` appears as a literal
      anywhere in the added lines.
- [x] Revert probe — `PROBE-5A` reddens `test_step_one_detects_a_tier_lever_per_launch_call` by name.
- [x] Whitespace-normalized — the assertion reads `step_one`, produced by the file's existing
      normalization.
- [x] Suite green; ruff green.

**Edge cases:**
- ✅ A future single-launch-call runtime is addressed explicitly in the comment: the count pins the
      currently-shipped, currently-measured claim, and the obligation half survives regardless. The
      card asked for the reason if a count was kept, and it is written down.

**Architecture:** ✅ Test-only, as scoped.

**Notes:** The card's DoD quotes "value at emission is 247/247 green", which was already stale when
the card ran. The implementation report says so plainly rather than editing the guide. I measured the
probe on a scoped command (ran=44) with a green baseline, which is a stronger reading than either
figure.

---

### IMPL-6 — The escalation clause and the ladder must not answer the same question differently ✅

**DoD checklist:**
- [x] One answer for a failed `standard` card — the clause is now scoped "**and only at `high`**",
      and the ladder's tier step is named as the re-attempt below `high`. Both passages are quoted in
      the implementation report.
- [x] The extended assertion covers the scoping clause — the exact sentence is pinned in
      `test_a_failed_card_escalates_one_step_and_the_report_records_it`.
- [x] Revert probe — `PROBE-6A` reddens that test by name.
- [x] No vendor model name added outside `## Advisory calibration` — the change is confined to that
      section's own bullet.
- [x] Suite green; ruff green.

**Edge cases:**
- ✅ The `economy` row is decided explicitly, in the same sentence: "the same scoping applies to the
      `economy` row's alternative". The card warned that leaving it ambiguous reproduces the finding
      one row down.

**Notes:** The round also cleaned up a second, related ambiguity the card did not require:
`Opus 5 medium` is now stated as answering a latency-sensitive workstream "— never a prior failure,
which escalates to `high` instead", which closes the same conflict from the other direction.

---

### IMPL-7 — The round-announcement obligation gets a guard ✅

**DoD checklist:**
- [x] One assertion covers both halves — `test_start_impl_announces_round_place_and_reprints_progress_at_boundaries`
      asserts the pre-launch announcement and the round-boundary reprint separately inside one test.
- [x] A revert probe **per half** — `PROBE-7A` (announcement) and `PROBE-7B` (reprint) each redden
      the test alone. This is the card's sharpest requirement and it is satisfied: I reverted each
      half independently and both reddened.
- [x] Whitespace-normalized and anchored on the section body, not a line number.
- [x] Suite green; ruff green.

**Edge cases:**
- ✅ The progress-line format is not pinned — the assertion stops at "print:" and never touches the
      fenced example, so the example stays editable.

**Notes:** Two probes over one assertion is deliberate here and correctly explained in the
implementation report. It is the opposite of the "relax the blast radius down to one" mistake
`CLAUDE.md` warns about.

---

### IMPL-8 — Two rules added to make citations resolve are themselves guarded ✅

**DoD checklist:**
- [x] Deleting the adapter's verification-report record line reddens a named test — `PROBE-8A` →
      `test_the_report_records_both_coordinates_and_which_was_inherited`.
- [x] Deleting `start-impl`'s failed-vs-impossible line reddens a named test — `PROBE-8B` →
      `test_start_impl_states_its_own_resolved_tier_before_launching`.
- [x] Neither assertion pins prose beyond what identifies the rule — both needles are the
      distinguishing clause, not the whole paragraph.
- [x] Suite green; ruff green.

**Edge cases:**
- ✅ The record heading's existing guard is not duplicated; the new assertion reads the list item
      under it, which is exactly the gap the finding named.

---

### IMPL-9 — Round integration ✅

**DoD checklist:**
- [x] All five family maxima re-measured live and `context-budget.json` re-recorded once —
      independently re-derived here with `invocation_bytes()`: review `extended-code-review` 55,684 B,
      delivery `start-impl` 73,641 B, experience `conversion-review` 110,564 B, design
      `design-prototype` 46,190 B, memory `vault-review` 57,531 B. **All five equal the recorded
      figures to the byte, and every `measured_max_skill` matches.** No ceiling was raised.
- [x] `finding_guard.py check --root . --base HEAD` → `ok (112 findings, 116 cards, 7 open)`.
      Also re-run against the pre-round base `7745b34`: still `ok`, so no committed artifact was
      rewritten during the round.
- [x] `tools/skill_payload_budget.py` exit 0, one pre-existing exemption, none added.
- [x] The Node block's status is stated in the implementation report, with the advisory it hit and
      the fix. **Independently re-run here and green**: `npm ci` ok, npm-audit policy "accepted 0
      advisory paths with 0 approved exceptions", 89 tests 0 fail, coverage `status: passed`, format
      and lint clean. `npm-audit-policy.json` exceptions list is still empty, as `CLAUDE.md` requires.
- [x] Every card's probes executed with exact reddened sets recorded — 10 rows in the implementation
      report; all 10 reproduced here.
- [x] `CLAUDE.md` records all four facts — the twentieth skill in the skill map plus all three
      counts, the no-auto-invoke boundary attached to the existing gotcha, the `discharged` carve-out
      with its first real use, and the probe spec/runner with its refusal vocabulary.
- [x] The `Reasoning tier applied` table has a row for the integration workstream — present at
      `…-1017.md:14`. Its model half is unnamed; see the tier note in the header.
- [x] `CHANGELOG.md` and `version.txt` untouched by `9fc4a38`, `cb7157e` and `3fb0158`; both changed
      only in the separate bump commit `902df9b`.
- [x] Full gate block green.

**Edge cases:**
- ✅ The `review` family's shortfall was reported, not absorbed — no ceiling raised, and the
      re-flooring arithmetic is recorded in the fixture as an option.
- ✅ The twentieth skill was measured rather than assumed: `review-cycle` is 49,450 B, well under
      `start-impl`, so `measured_max_skill` legitimately did not move.

**Notes:** `context-budget.json`'s `measured_at_commit` reads "cb7157e working tree", which predates
this card's own `CLAUDE.md` edit. That is correct rather than stale: `CLAUDE.md` sits on no family's
mandatory path, so no figure could have moved after Round 2.

---

## Holistic audit

### Consistency across cards — ✅

The four workstreams touched disjoint file sets exactly as the execution plan declared, and the two
cards sharing `references/review-lifecycle.md` (IMPL-3 then IMPL-4) landed in one agent, in order, as
the guide required. No duplicated mechanism was introduced: `discharged` reuses the decision-row
parser and the existing error channel, and the probe runner reuses nothing because nothing existed.
The one genuine cross-card interaction — IMPL-3 and IMPL-4 both spending the `review` family's
headroom — was measured jointly by IMPL-9 rather than per card, which is the only way the number
means anything.

### Regressions — ✅

280/280 tests pass (baseline 247; +33 new). `ruff format --check` 103 files, `ruff check` clean,
`mypy` clean on 4 source files, `shellcheck --severity=error` clean. The Node block is green
independently. `finding_guard.py check` passes against both `HEAD` and the pre-round base, so the
immutability guard confirms nothing committed was rewritten. No earlier `verified` outcome was
downgraded by this round, so no `IV-nn` downgrade row is owed.

### Missed aspects — ✅

Both proposed rejections from the guide's triage were confirmed by the operator in `7745b34` before
the round started, so `…-0030.md#IV-04` and `…-2026.md#IV-01` are legitimately closed and are not
silent drops. The one ref the guide deliberately left open, `…-2053.md#IV-01`, was closed by IMPL-3's
own carve-out exactly as planned — the guide predicted this and the mechanism delivered it. Nothing
in the three source reports went unaddressed.

### Implementation cleanliness — ✅

No TODO, FIXME, debug print or commented-out block in any new file. The ad-hoc
`## Integrator probe execution` heading is retired: it survives only inside committed, immutable
reports and appears in no skill or reference. `AGENTS.md` was corrected for a gap inherited from the
previous round (`outcome-review` missing from its skill table) and now lists both new delivery
skills. The `package-lock.json` change is attributed to no card and said so, which is the honest
placement for an operator-directed response to a newly published advisory.

### Quality metrics — ✅

Branch coverage: `references/finding_guard.py` 93% against a floor of 82; `tools/*` 83% against 47,
with `tools/probe_runner.py` itself at 81%. Both match the implementation report. Node coverage
receipt `status: passed` over 89 tests. No mutation harness is configured on the Python side, which
the implementation report states rather than skipping silently.

### Security & performance of new code — ✅

`tools/probe_runner.py` runs its `command` field through `subprocess.run(shell=True)`. That is the
right call and not a finding: the spec is an operator-authored local file naming a test command, the
tool exists to run exactly that command, and the alternative would forbid the shell pipelines a
scoped test invocation legitimately uses. Worth noting once, because a probe spec arriving from an
untrusted source would be an execution vector — no such path exists today, and
`references/untrusted-content.md` already governs report text the skills read. Everything else is
bounded: no loops without an end, no network, no writes outside the target file, and the target is
restored in a `finally` block with a byte-for-byte check after it.

---

## Findings (sorted by severity)

| ID | Type | Severity | Source | Location | Problem | Recommendation |
|----|------|----------|--------|----------|---------|----------------|
| IV-01 | Unguarded addition | ⚠️ med. | IMPL-1 | `review-cycle/SKILL.md` `## Termination`, `## The boundary: this skill invokes nothing`, `## Operator gates` | **The round's headline deliverable is unfalsifiable.** The guide called the termination contract "the card's real deliverable" and IMPL-1's DoD asserts all five elements are present — but nothing tests it. Measured: deleting the entire `## Termination` section (3,893 B), the no-auto-invoke boundary section (1,170 B), or the four operator gates (1,332 B) each leaves the suite at 280/280 green (`PROBE-IV-D`, `PROBE-IV-E`, `PROBE-IV-F`). IMPL-1's test scenario delegated its unit coverage to "IMPL-2's assertions over the new skill", and those assert routing and family accounting only. This is the same class as `…-0030.md#IV-01`/`#IV-03`/`#IV-05`, which this very round closed for three other files. `CLAUDE.md` now records the four-element termination contract as a convention every future autonomous loop owes, so the text it points at can be deleted without a red test. | Add one assertion in `tests/test_lightweight_contract.py` reading `review-cycle/SKILL.md`, normalized, that pins the *shape* rather than the prose: the five termination elements each present as their own heading, the no-auto-invoke boundary stated, and the gate list non-empty. Derive the needles from the section bodies as IMPL-5..IMPL-8 did. Do not pin the cost arithmetic or the example numbers, which legitimately change. |
| IV-02 | Unguarded addition | 💡 low | IMPL-4 | `start-impl/SKILL.md` Step 9 and `## Probe results`; `impl-verify/SKILL.md` `## Probe results` | The probe machinery's *documentation* half is unguarded, exactly like the machinery it documents was before this round. Measured: deleting `start-impl`'s `## Probe results` section, `impl-verify`'s `## Probe results` section, or `start-impl`'s Step 9 probe-specification instruction each leaves the suite at 280/280 green (`PROBE-IV-A`, `PROBE-IV-B`, `PROBE-IV-C`). No test outside `tests/test_probe_runner.py` names `## Probe results` or `probe_runner` at all. IMPL-4's DoD bullet 6 turned `grep -c probe` from 0 to 6 on both templates; nothing holds it there, and the addition costs +1,097 B on the delivery family's mandatory path. | Extend the existing documented-template assertions so both delivery templates are required to carry a `## Probe results` section naming the five verdicts, and `start-impl`'s executor steps are required to name the runner invocation. The template tests already read both files, so this is an added assertion rather than a new fixture. |
| IV-03 | Contract gap | 💡 low | IMPL-4 | `references/review-lifecycle.md:148-154`; `start-impl/SKILL.md:173-178` | **The declared probe-spec shape is a strict subset of what the runner accepts, so an author following the contract writes a probe the runner refuses.** Measured: `grep -c green_control` is **0** in `references/review-lifecycle.md`, **0** in `start-impl/SKILL.md` and **0** in `impl-verify/SKILL.md`, while `tools/probe_runner.py` refuses any probe predicting an empty set without that field (`undeclared-green-prediction`). `impl-verify` names `green-control` as a *verdict* but never the field that produces it. The field is documented only in the runner's own docstring. `probe_id` is likewise required by the runner and named in neither prose home. I hit this directly: the six green-control probes in this report are only executable because I read `tools/probe_runner.py`, not because the contract told me. The field list is also restated in three places with nothing asserting the three agree — the drift shape `…-0030.md#IV-02` was raised for. | Add `green_control` and `probe_id` to the field list in `references/review-lifecycle.md`'s `## Expected effects`, with one clause on when a green control is legitimate. Then make `start-impl`'s Step 9 cite that list instead of restating it, so there is one normative home and one citation rather than two prose copies plus a docstring. Budget note: the `review` family has 316 B of headroom, so this needs to be a net-neutral edit or to wait on the ceiling decision in Warnings. |

## Expected effects

| Finding | Observable | Read how | Value at emission |
|---|---|---|---|
| `docs/impl-guides/operator-findings-20260804-0832-impl-guide-20260804-0837-verify-report-20260804-1041.md#IV-01` | a test in `tests/test_lightweight_contract.py` that reddens when `review-cycle/SKILL.md`'s termination, boundary or gate sections are deleted | re-run `PROBE-IV-D`, `PROBE-IV-E` and `PROBE-IV-F` with `python3 tools/probe_runner.py`; each must change from `green-control` to a `match` naming the new test | all three are `green-control` at `ran=280` — every section deletes with the suite fully green |
| `docs/impl-guides/operator-findings-20260804-0832-impl-guide-20260804-0837-verify-report-20260804-1041.md#IV-02` | a test that reddens when either delivery template's `## Probe results` section or `start-impl`'s Step 9 is deleted | re-run `PROBE-IV-A`, `PROBE-IV-B` and `PROBE-IV-C`; each must change from `green-control` to a `match` naming the new test | all three are `green-control` at `ran=280`; `grep -rn 'Probe results\|probe_runner' tests/` outside `tests/test_probe_runner.py` returns nothing |
| `docs/impl-guides/operator-findings-20260804-0832-impl-guide-20260804-0837-verify-report-20260804-1041.md#IV-03` | whether the declared spec names every field the runner requires | `grep -c green_control references/review-lifecycle.md` and compare the contract's field list against `probe_runner.REQUIRED_FIELDS` plus the `green_control` refusal | `0` — the contract names 4 of the runner's 6 required fields and none of the green-control field; the same list is restated in `start-impl/SKILL.md` and in the runner's docstring, with nothing asserting the three agree |

Each observable here is the finding's own symptom — a deletion that reddens nothing — rather than
the originating card's Definition of Done, which `## Card verification` already covers. All three
cards are `verified`; these findings are holistic and none of them downgrades a card.

## Warnings carried forward, not new findings

- **The `review` family has 316 B of headroom** (`extended-code-review` 55,684 B against a 56,000 B
  ceiling), the tightest ever recorded here and below the 367 B that triggered the delivery family's
  re-floor last round. This round correctly declined to raise a ceiling with no breach. The next
  addition to `references/review-lifecycle.md` — including `IV-03`'s — will breach it. The recorded
  arithmetic if the operator chooses to re-floor is 55,684 × 1.10 = 61,252.4 → 62,000 B. **This is an
  operator decision and it is now blocking a queued finding**, which is a change of status from the
  implementation report's phrasing.
- A concurrent session committed `b1b112b` during this verification, emitting two new findings in
  `docs/audits/operator-findings-20260804-1033.md`. The open count is **7** for the refs this guide
  owns and **9** including that report's. One of its findings covers the unnamed model half of the
  implementation report's integration tier row, which is why this report does not re-emit it.

## Recommendation

⚠️ **Requires fixes** — all 9 cards verified and every DoD point met, but 3 holistic findings remain,
one of them medium. Run `/impl-guide docs/impl-guides/operator-findings-20260804-0832-impl-guide-20260804-0837-verify-report-20260804-1041.md`
to generate fix cards. Consider merging with `docs/audits/operator-findings-20260804-1033.md` first,
since both target the same round and one guide over both avoids a second budget re-measure.

## Suggested CLAUDE.md Updates

### Known Issues Updates

Nothing to remove — no Known Issue was addressed or introduced as a code defect.

### Pattern Clarifications

- `## Gotchas`, the "derive a regression guard from the invariant" entry: it lists five instances of
  a guard that could not fail. This round adds a sixth shape that the entry does not yet name —
  **a rule that ships with no guard at all**, which is weaker than a vacuous guard because there is
  nothing to probe. Three of the four findings the round closed (`IV-01`, `IV-03`, `IV-05` of the
  2140 round) were this shape, and `IV-01`/`IV-02` here are it again, in the same round's own
  output. Worth one sentence: an addition to a `SKILL.md` or a shared reference gets a contract
  assertion in the same card that adds it, or the card records why the text needs none.

### New Patterns to Document

- **The declared green control.** `tools/probe_runner.py` separates "changed nothing the assertion
  reads" from "legitimately expected to stay green" *before* execution, because both end in a green
  run. A probe predicting an empty reddened set must declare `green_control` and say what staying
  green demonstrates. That turns a green run into evidence, and it is how `IV-01` and `IV-02` above
  are evidenced rather than merely asserted. Currently documented only in the runner's docstring —
  see `IV-03`.

## Next step

To generate a fix plan from these findings, run:
`/impl-guide docs/impl-guides/operator-findings-20260804-0832-impl-guide-20260804-0837-verify-report-20260804-1041.md`

## Handoff
- Source: `docs/impl-guides/operator-findings-20260804-0832-impl-guide-20260804-0837.md`, `docs/impl-guides/operator-findings-20260804-0832-impl-guide-20260804-0837-impl-report-20260804-1017.md`
- Scope: `docs/impl-guides/operator-findings-20260804-0832-impl-guide-20260804-0837.md#IMPL-1`, `docs/impl-guides/operator-findings-20260804-0832-impl-guide-20260804-0837.md#IMPL-2`, `docs/impl-guides/operator-findings-20260804-0832-impl-guide-20260804-0837.md#IMPL-3`, `docs/impl-guides/operator-findings-20260804-0832-impl-guide-20260804-0837.md#IMPL-4`, `docs/impl-guides/operator-findings-20260804-0832-impl-guide-20260804-0837.md#IMPL-5`, `docs/impl-guides/operator-findings-20260804-0832-impl-guide-20260804-0837.md#IMPL-6`, `docs/impl-guides/operator-findings-20260804-0832-impl-guide-20260804-0837.md#IMPL-7`, `docs/impl-guides/operator-findings-20260804-0832-impl-guide-20260804-0837.md#IMPL-8`, `docs/impl-guides/operator-findings-20260804-0832-impl-guide-20260804-0837.md#IMPL-9`, IV-01, IV-02, IV-03
- State: `verified`
- Evidence: `commit 902df9b; Ran 280 tests OK; finding_guard check ok against both HEAD and the pre-round base 7745b34 (112 findings, 116 cards, 7 open); 12 probes re-specified and re-executed here reproduce all 10 recorded sets; all five family maxima re-derived byte-identical with invocation_bytes(); Node block re-run green independently`
- Next: `/impl-guide docs/impl-guides/operator-findings-20260804-0832-impl-guide-20260804-0837-verify-report-20260804-1041.md`
