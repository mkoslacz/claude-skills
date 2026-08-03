# Implementation Verification Report — the expected-effect contract and `outcome-review`

## Verification moment
- **Date:** 2026-08-03 20:26:08
- **Branch:** `main`
- **Commit:** `e73814a` — docs: implementation report for the expected-effect round [IMPL-1..IMPL-9]
- **Impl guide:** `docs/impl-guides/operator-findings-20260803-1724-impl-guide-20260803-1741.md`
- **Implementation report:** `docs/impl-guides/operator-findings-20260803-1724-impl-guide-20260803-1741-impl-report-20260803-2009.md`
- **Source reports:** `docs/audits/operator-findings-20260803-1724.md` (OP-01)
- **Reviewer:** Claude (impl-verify skill)
- **Toolkit version:** 5.8.0

**Session independence.** Fresh session, no implementation context. Every probe below was executed
here against the committed tree, not read from the implementation report.

**Verification tier.** Cards implemented at `economy`/`standard`/`high` verified at `high` — at or
above each card's implementation tier, per `references/runtime-execution.md`.

## Dashboard

| Metric | Value |
|--------|-------|
| Total cards | 9 |
| ✅ Implemented | 9 (100%) |
| ⚠️ Partial | 0 |
| ❌ Not implemented | 0 |
| 🔀 Differently than plan | 0 |
| 🗑️ No longer needed | 0 |
| Total DoD points | 57 |
| DoD points met | 57 (100%) |
| Tests required | unit + integration per card |
| Tests existing | 23 new (100%) |
| Tests passing | 232 / 232 |
| Branch coverage (changed files) | `references/finding_guard.py` 93% (floor 82); `tools/*` 95% (floor 47) |
| Mutation score (changed files) | N/A — no mutation tooling; 4 revert/mutant probes reproduced instead |
| New findings (holistic audit) | 1 |

## Completion score: 100%

---

## Card verification

| Card | Outcome | Evidence |
|------|---------|----------|
| `docs/impl-guides/operator-findings-20260803-1724-impl-guide-20260803-1741.md#IMPL-1` | verified | `484cfd7`; `references/review-lifecycle.md:105-136` carries the four-cell table, the worked example, the rubric naming `"the code is correct"` and `"the issue is fixed"` verbatim, the revert-probe form, the manual-observation allowance, and the defect-of-the-finding rule; `:25-26` states the no-closure/no-mutation boundary |
| `docs/impl-guides/operator-findings-20260803-1724-impl-guide-20260803-1741.md#IMPL-2` | verified | `484cfd7`; `EFF` in `FINDING_TOKEN:19`; `_parse_effects:387-484` presence-gated; 11 tests cover every listed failure mode; independent probe — removing the completeness check reddens exactly 2 tests, removing the presence gate deadlocks the live committed corpus |
| `docs/impl-guides/operator-findings-20260803-1724-impl-guide-20260803-1741.md#IMPL-3` | verified | `2c7a129`; `grep -L "## Expected effects"` over the eight prints nothing; every example row is an exact `path#ID` in that skill's own prefix; no file restates the rubric |
| `docs/impl-guides/operator-findings-20260803-1724-impl-guide-20260803-1741.md#IMPL-4` | verified | `2c7a129`; `vault-review/SKILL.md` 29,554 B (was 29,979); `TARGET_EXEMPTIONS` still exactly `design-prototype`; all six cut rules audited to survive at a canonical home |
| `docs/impl-guides/operator-findings-20260803-1724-impl-guide-20260803-1741.md#IMPL-5` | verified | `484cfd7`; `outcome-review/SKILL.md` 20,028 B, budget `ok`; `references` symlink resolves; version-display citation names `**Toolkit version:**`; all three classes with `CR-38`/`OP-03`/`CR-39` present |
| `docs/impl-guides/operator-findings-20260803-1724-impl-guide-20260803-1741.md#IMPL-6` | verified | `2c7a129`; `outcome-review` in `delivery.skills` and `delivery.evidence_skills`; 3 briefs name it; `claim_threshold` still 0.5; the `measured` block re-measured live and matching exactly (ratio 0.426, 28/6/3) |
| `docs/impl-guides/operator-findings-20260803-1724-impl-guide-20260803-1741.md#IMPL-7` | verified | `0af9c3d`; sweep derives its set from disk; independent probes — stripping the section from `ux-review/SKILL.md` reddens 10 tests with a message naming that file, deleting class C from `outcome-review/SKILL.md` reddens 7 |
| `docs/impl-guides/operator-findings-20260803-1724-impl-guide-20260803-1741.md#IMPL-8` | verified | `ddb6831`; `grep -rn "18-skill\|18 discovered" CLAUDE.md AGENTS.md README.md` prints nothing; skill-map row present; `tests/test_version_consistency.py` 7/7 |
| `docs/impl-guides/operator-findings-20260803-1724-impl-guide-20260803-1741.md#IMPL-9` | verified | `2808d48` + `4e1ab9b`; `./install.sh` → 19 skills linked; all five families' recorded maxima re-measured live with `invocation_bytes()` and matching to the byte; no ceiling raised; `version.txt` 5.8.0 with CHANGELOG entry |

---

## Per-card verification

### IMPL-1 — The expected-effect obligation in the lifecycle contract ✅

**DoD checklist:**
- [x] Four-cell table, exact-ref first cell, worked example — `references/review-lifecycle.md:111-116`
- [x] The rubric names at least one rejected phrasing verbatim and says why — `:120-125` names both
      `"the code is correct"` and `"the issue is fixed"`, and grounds the rejection in `Value at
      emission`: "a sentence of judgement cannot produce one"
- [x] Inadmissible expected effect is a defect **of the finding** — `:131-132`
- [x] Revert-probe form for existence-shaped observables — `:126-128`
- [x] `## Guarantee and boundary` states no closure added, no outcome mutated — `:25-26`
- [x] `finding_guard.py check --root . --base HEAD` passes — `ok (90 findings, 94 cards, 12 open)`
- [x] Full suite passes — 232/232

**Edge cases:**
- ✅ Manual observation allowed when the observable lives outside the repository, "what is read and by
  whom" — `:129-130`; the bar is stated as reproducibility, not automation
- ✅ Merge/snapshot reports mint no findings and carry none — `:108-109`
- ⚠️ Byte budget: +2,183 B against a stated ~2 kB, 9% over. Disclosed as a deviation, measured, and
  fits with 2,801 B of headroom on the binding family. Not a finding.

**Notes:** the guide's own edge case named `design` as the binding family; the implementation measured
that `design-prototype` never cites `review-lifecycle.md` on its mandatory path, so the change cannot
move `design` at all. I re-measured this independently — `design` is unchanged at 46,190 B. The
correction is right and is now in `CLAUDE.md`.

### IMPL-2 — Guard support for `## Expected effects` and the `EFF-nn` identity ✅

**DoD checklist:**
- [x] `EFF-01` parses as a finding ID — `FINDING_TOKEN` at `references/finding_guard.py:19`; no
      pre-existing collision (the only `EFF-[0-9]` hits in `docs/` are the guide's own DoD text)
- [x] A report with the section and one row per finding passes — `test_an_expected_effect_id_is_a_finding_identity`
- [x] Each failure mode fails with a message naming the offending row — bare ID, foreign ref, empty
      cell, fewer than four cells, duplicate subject, uncovered finding, grouped ref: seven dedicated
      tests at `tests/test_finding_guard.py:2188-2377`
- [x] A report with findings and no section passes unchanged — `test_a_report_with_findings_and_no_effects_section_passes`
- [x] Every new assertion settled by a revert probe — reproduced independently, below
- [x] `coverage report --include='references/finding_guard.py' --fail-under=82` → **93%**
- [x] `check --root . --base HEAD` passes on the live tree
- [x] `ruff format --check .`, `ruff check .`, `mypy` all green

**Independent probes:**

| # | Probe | Recorded | Measured here | Match |
|---|---|---|---|---|
| A | Remove the completeness check | 2 tests: `test_rejects_a_finding_with_no_expected_effect_row`, `test_rejects_a_bare_id_in_an_expected_effect_row` | `FAILED (failures=2)` / 232, exactly those two | ✅ exact |
| B | Remove the presence gate | "37 tests **and** deadlocks the live corpus" | `FAILED (failures=33)` / 232; live corpus deadlocks — every committed report errors with `every emitted finding needs one row`, and the immutability guard forbids repairing them | ⚠️ substance yes, count no — see IV-01 |

Probe B is the operational evidence for the gate's design and it holds: I reproduced the deadlock
directly, with `docs/audits/code-review-report-v10.md` demanding 45 rows it can never legally gain.
The recorded failure count does not reproduce; see the finding.

**Edge cases:**
- ✅ The contract file's own fenced example registers nothing — `test_a_quoted_expected_effects_table_registers_nothing`, and the live `check` is green with the example present
- ✅ A report with no findings and no section is unaffected
- ✅ Grouped first cell rejected — `test_rejects_a_grouped_ref_in_an_expected_effect_row`

**Deviation reviewed:** `artifact.effects` was added to the Handoff requirement beyond the card's six
items (`test_rejects_new_expected_effect_rows_without_handoff`). Zero blast radius on the committed
corpus, its own test. Keeping `effects` out of `_validate_scope`'s role precedence is the right call —
promoting it would have demanded exact refs in source-report Handoff Scope with no measured failure
asking for it. Acceptable.

### IMPL-3 — `## Expected effects` in the eight straightforward report templates ✅

**DoD checklist:**
- [x] `grep -L` over the eight prints nothing
- [x] Each example row's first cell is an exact `path#ID` using that skill's own prefix — verified one
      by one: `CR-01`, `CR-01`, `LCR-03`, `IV-01`, `UX-01`, `PR-01`, `CONV-01`, `LEG-01`
- [x] No file restates the rubric — `grep -l 'the code is correct'` over all nine emitters returns
      nothing; each cites `references/review-lifecycle.md`
- [x] No new `over-target` skill among the eight
- [x] Full suite passes

**Edge cases:**
- ✅ `impl-verify`'s rows describe the observable behind the regression in revert-probe form, not the
  card's DoD — and there are three rows matching its own template's three IV examples, which is the
  half-filled-table defect the new check exists to catch, caught at integration
- ✅ `conversion-review` uses a funnel-step rate (`shipping → payment`, 38%), not a severity
- ✅ `legal-review` uses the manual-observation form, naming what is read and by whom

### IMPL-4 — `vault-review` absorbs the section inside the 30 kB target ✅

**DoD checklist:**
- [x] Section present in `vault-review/SKILL.md`
- [x] `skill_payload_budget.py` → `vault-review 29554 B ok`
- [x] `TARGET_EXEMPTIONS` unchanged — exactly `["design-prototype"]`
- [x] Byte delta and route recorded — trim, 29,979 → 29,554 B
- [x] No area, safety rule, or untrusted-content boundary removed — audited independently below
- [x] Full suite passes

**Independent audit of the deletion.** The cut `## TIPS FOR THE REVIEWER` block held six rules; I
checked each against a surviving canonical home rather than accepting the claim:

| Cut rule | Survives | Where |
|---|---|---|
| Numbers from scans, never impressions | ✅ | SCAN PROTOCOL evidence rules, same `43%` example |
| One finding per defect class, root cause once | ✅ | `:85` "Recurrence beats instance" — stronger wording |
| Check the bot's quality logs against findings | ✅ | `:287` flag→noise as a top-severity finding |
| Future dates are not always errors | ✅ | `:178` verify against the bot's scheduling conventions |
| Generated files regenerate | ✅ | `:83` "Generated vs owned" — point at the generator |
| Protect the owner / sensitive data | ✅ | SAFETY PROTOCOL rule 2, plus the Area 18 cross-reference at `:269` |

Nothing was lost. The route taken was a genuine trim, not a move to a conditional reference, so the
invocation cost fell too — confirmed by the `memory` family's re-measured maximum.

### IMPL-5 — The `outcome-review` skill ✅

**DoD checklist:**
- [x] `outcome-review/references -> ../references` resolves
- [x] `./install.sh` → `19 skill(s) linked`, `38 link(s) across 2 agent(s)`
- [x] `skill_payload_budget.py` reports `ok` — 20,028 B, no new exemption
- [x] Version-display citation names its display target — `outcome-review/SKILL.md:23`
- [x] All three detection classes with their measured cases — `:155` A/`CR-38`, `:169` B/`OP-03`,
      `:184` C/`CR-39`
- [x] Report template documents `## Findings` with `EFF-nn`, `## Expected effects`, five-field `## Handoff`
- [x] States it closes nothing and mutates no prior outcome — `:12` and `:19`
- [x] Full suite passes

**Edge cases:**
- ✅ `## Measurements` is declared non-parsed, with the explicit warning that a row there without a
  matching `EFF-nn` row is lost work
- ✅ Self-application present, including the class-C row whose own expected effect is admissible
- ✅ Class B stated as "not an accusation" — the framing that keeps it from reading as blame

### IMPL-6 — Routing and family registration for the 19th skill ✅

**DoD checklist:**
- [x] `outcome-review` in `delivery.skills` and `delivery.evidence_skills`
- [x] Three briefs name it — one direct, one Polish, one `paraphrase: true`
- [x] `claim_threshold` still 0.5; no global tolerance
- [x] `RoutingTests` green in full, including the unbounded false-positive sweep
- [x] Every `known_limit` carries winner, winner score, expected score, ratio and a reason —
      asserted continuously by `test_known_limit_briefs_stay_accurately_measured`, which re-measures
      the ratio on every run
- [x] The `measured` block reflects this round's real numbers — **re-measured independently here**
      with the suite's own `rank_skills`: `strongest_competitor_ratio` 0.426 recorded vs 0.426 live
      (`session-wrap-up` on the full-code-review brief), briefs 28/28, paraphrase 6/6,
      known_limits 3/3
- [x] Full suite passes

**Notes.** Five `allowances` entries (four on the delivery roadmap brief, one on the outcome-review
paraphrase brief) each carry a named reason, enforced by the sweep itself. The recorded
`measured_at_commit` says `484cfd7 working tree (workstream F, pre-integration)`; it is one commit
behind the round, and it says so. Since every recorded number re-measures identically at `e73814a`,
the stamp is precise rather than stale — no finding.

### IMPL-7 — Sweeps that make an omitted section and a hollowed skill visible ✅

**DoD checklist:**
- [x] The sweep derives its skill list from disk and covers all nine emitters plus `outcome-review` —
      confirmed by the probe, which enumerated exactly those ten
- [x] A non-vacuity test proves the predicate discriminates —
      `test_dropping_the_section_from_any_one_emitter_reddens_the_sweep`, subtested per emitter
- [x] The substance sweep asserts three detection classes and the three measured case IDs —
      `test_outcome_review_keeps_every_detection_class_and_its_measured_case`, plus per-class and
      per-case non-vacuity subtests
- [x] Both revert probes run and recorded — reproduced independently below
- [x] The module docstring lists property 6
- [x] Suite, ruff, mypy green

**Independent probes:**

| # | Probe | Recorded | Measured here | Match |
|---|---|---|---|---|
| C | Strip `## Expected effects` from `ux-review/SKILL.md` | 10 failures naming that file | `FAILED (failures=10)`; message reads `ux-review/SKILL.md documents '## Findings' and no '## Expected effects' heading` | ✅ exact |
| D | Delete class C from `outcome-review/SKILL.md` | 7 failures | `FAILED (failures=7)` | ✅ exact |

**Edge cases:**
- ✅ `merge-reviews` and `open-threads` document `## Finding projection` and are excluded by shape;
  the probe's enumeration confirms neither appears in the emitter set
- ✅ `impl-guide` and `start-impl` likewise excluded

### IMPL-8 — Nineteen skills in the project documentation ✅

**DoD checklist:**
- [x] `grep -rn "18-skill\|18 discovered" CLAUDE.md AGENTS.md README.md` prints nothing
- [x] Skill map lists `outcome-review` with a one-line responsibility
- [x] `## Lifecycle` states the expected-effect obligation in one sentence
- [x] Gate block byte-identical across copies — `tests/test_version_consistency.py` 7/7
- [x] Full suite passes

**Edge case:** ✅ `AGENTS.md` names no literal semver — count changed, version not.

### IMPL-9 — Round integration ✅

**DoD checklist:**
- [x] `./install.sh` from the main checkout → 19 skills linked per target
- [x] `context-budget.json` re-recorded once, `measured_at_commit` naming `0af9c3d working tree` with
      a full decomposition of what moved and why
- [x] Every moved family's rationale says what grew; `design` untouched because it does not cite the
      changed reference
- [x] No ceiling raised — `git diff 69ef0de..HEAD` shows no `ceiling_bytes` change
- [x] `skill_payload_budget.py` exits 0, no `over-target`, no new exemption
- [x] `version.txt` is `5.8.0`, every copy agrees, `CHANGELOG.md` has the entry
- [x] Full gate block passes; Node block's status stated (not required — nothing under
      `design-prototype/` changed)
- [x] `check --root . --base HEAD` passes

**Independent re-measurement.** I re-derived all five family maxima with the suite's own
`invocation_bytes()` classifier rather than trusting the file:

| Family | Recorded | Live | Ceiling | Match |
|---|---|---|---|---|
| review | extended-code-review 53,199 | 53,199 | 56,000 | ✅ |
| delivery | start-impl 65,983 | 65,983 | 71,000 | ✅ |
| experience | conversion-review 108,079 | 108,079 | 117,000 | ✅ |
| design | design-prototype 46,190 | 46,190 | 51,000 | ✅ |
| memory | vault-review 55,046 | 55,046 | 59,000 | ✅ |

Every figure matches to the byte, and `delivery`'s new member `outcome-review` is correctly not the
family maximum.

---

## Holistic audit

### Consistency across cards — ✅
The contract (IMPL-1), the checker (IMPL-2), the nine templates (IMPL-3, IMPL-4), the skill (IMPL-5),
the fixtures (IMPL-6) and the sweeps (IMPL-7) express one rule once and cite it everywhere else. No
file restates the admissibility rubric. `EFF` flows through the token regexes rather than being
special-cased.

### Regressions — ✅
232/232 Python. `finding_guard.py check --root . --base HEAD` → `ok (90 findings, 94 cards, 12 open)`.
`ruff format --check .`, `ruff check .`, `mypy` strict, `shellcheck --severity=error`, and the payload
budget all green. The Node block was correctly skipped — nothing under `design-prototype/` changed;
verified against the round's diff. No committed report was downgraded, so no `IV-nn` regression row is
owed on that account.

### Missed aspects — ✅
`OP-01` was the source report's only actionable row and both halves it named shipped together. The
guide's honest scope caveat holds: the obligation binds findings emitted after it landed, and the
committed corpus stays class C by design. Presence-gating is what makes that survivable, and probe B
proves it operationally rather than rhetorically.

### Implementation cleanliness — ✅
No debug code, no commented-out blocks. `CLAUDE.md` carries the round's four gotchas including the
**fourth** vacuous-guard instance, with the new lesson — a guard iterating a constant must assert that
constant against something derived from the artifact.

### Quality metrics — ✅
`references/finding_guard.py` 93% branch against floor 82; `tools/*` 95% against floor 47. Both above
the round's own recorded figures.

### Security & performance of new code — ✅
Parser only; no new inputs, endpoints, or unbounded work. `_parse_effects` is linear in the section's
rows and gated on the heading's presence.

---

## Findings (sorted by severity)

| ID | Type | Severity | Source | Location | Problem | Recommendation |
|----|------|----------|--------|----------|---------|----------------|
| IV-01 | Evidence precision | 💡 low | IMPL-2 | `docs/impl-guides/operator-findings-20260803-1724-impl-guide-20260803-1741-impl-report-20260803-2009.md:80` | The integrator probe is recorded as "removing the presence gate reddens **37** tests". Re-run at `e73814a` it reddens **33**. The gap is almost certainly the 4 `RoutingTests` failures already red on the `484cfd7` tree the probe ran against — the same commit message says "222 tests with 4 known failures" — so the recorded blast radius silently includes 4 failures the probe did not cause. In a repository whose standing rule is to record the *exact* reddened set, an unreconciled count leaves a future reader unable to tell a weakened guard from a moved baseline. The gate's substance is unaffected: the corpus deadlock reproduces exactly. | When a probe runs against a tree with known failures, record the set difference, not the raw total — or state the baseline alongside it. A one-line correction in a follow-up artifact is enough; the committed report is immutable. |

## Expected effects

| Finding | Observable | Read how | Value at emission |
|---|---|---|---|
| `docs/impl-guides/operator-findings-20260803-1724-impl-guide-20260803-1741-verify-report-20260803-2026.md#IV-01` | the failure count when the `## Expected effects` presence gate is removed from `_parse_effects`, compared against the count recorded in the probe that shipped it | delete the `if "## Expected effects" not in lines: return` guard, run `python3 -m unittest discover -s tests -t .`, compare the reported failure count with the number recorded for that probe | recorded 37, measured 33 — a 4-failure discrepancy with no stated baseline |

## Recommendation

⚠️ **Requires fixes** — 1 finding, 💡 low, documentation precision only. All nine cards are verified
and every gate is green; nothing blocks closing the iteration. The finding is worth carrying because
it is a mild instance of the exact class this repository has now burned on four times: a probe whose
recorded result cannot be reproduced from the artifact alone.

## Suggested CLAUDE.md Updates

### Pattern Clarifications
- **Gotchas — vacuous guards**: the entry now demands the probe be executed by the integrator and its
  exact reddened set recorded. Worth one clause: when the tree carries known failures, record the set
  *difference*. A raw total taken against a red baseline is not reproducible later, which is the
  property the rule exists to buy.

## Next step

To generate a fix plan from this finding, run:
`/impl-guide docs/impl-guides/operator-findings-20260803-1724-impl-guide-20260803-1741-verify-report-20260803-2026.md`

Given the severity, folding it into the next round's guide is equally defensible.

## Handoff
- Source: `docs/impl-guides/operator-findings-20260803-1724-impl-guide-20260803-1741.md`, `docs/impl-guides/operator-findings-20260803-1724-impl-guide-20260803-1741-impl-report-20260803-2009.md`
- Scope: `docs/impl-guides/operator-findings-20260803-1724-impl-guide-20260803-1741.md#IMPL-1`, `docs/impl-guides/operator-findings-20260803-1724-impl-guide-20260803-1741.md#IMPL-2`, `docs/impl-guides/operator-findings-20260803-1724-impl-guide-20260803-1741.md#IMPL-3`, `docs/impl-guides/operator-findings-20260803-1724-impl-guide-20260803-1741.md#IMPL-4`, `docs/impl-guides/operator-findings-20260803-1724-impl-guide-20260803-1741.md#IMPL-5`, `docs/impl-guides/operator-findings-20260803-1724-impl-guide-20260803-1741.md#IMPL-6`, `docs/impl-guides/operator-findings-20260803-1724-impl-guide-20260803-1741.md#IMPL-7`, `docs/impl-guides/operator-findings-20260803-1724-impl-guide-20260803-1741.md#IMPL-8`, `docs/impl-guides/operator-findings-20260803-1724-impl-guide-20260803-1741.md#IMPL-9`, IV-01
- State: `verified`
- Evidence: `e73814a; 232/232 Python; four adversarial probes reproduced independently (completeness check 2/232, presence gate corpus deadlock, ux-review strip 10/232, class-C delete 7/232); all five context-budget maxima re-measured live and matching to the byte; routing measured block re-measured live (ratio 0.426); guard branch coverage 93% against floor 82; python3 -m coverage run --branch -m unittest discover -s tests -t .`
- Next: `/impl-guide docs/impl-guides/operator-findings-20260803-1724-impl-guide-20260803-1741-verify-report-20260803-2026.md`
