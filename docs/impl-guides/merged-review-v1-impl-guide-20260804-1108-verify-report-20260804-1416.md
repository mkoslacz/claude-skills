# Implementation Verification Report

## Verification moment
- **Date:** 2026-08-04 14:16:49
- **Branch:** `main`
- **Commit:** `e3f5947` — *chore: bump version to 5.10.1 [post-impl]*
- **Impl guide:** `docs/impl-guides/merged-review-v1-impl-guide-20260804-1108.md`
- **Implementation report:** `docs/impl-guides/merged-review-v1-impl-guide-20260804-1108-impl-report-20260804-1214.md`
- **Previous verification of this guide:** `docs/impl-guides/merged-review-v1-impl-guide-20260804-1108-verify-report-20260804-1233.md` — read in full first; it is this round's predecessor, not its authority. Every outcome below was re-derived against the current tree.
- **Repair round read as context:** `docs/impl-guides/merged-review-v1-impl-guide-20260804-1108-verify-report-20260804-1233-impl-guide-20260804-1246.md` and its implementation report `…-impl-report-20260804-1342.md`
- **Source reports:** `docs/audits/operator-findings-20260804-1033.md` (`OP-01`, `OP-02`), `docs/impl-guides/operator-findings-20260804-0832-impl-guide-20260804-0837-verify-report-20260804-1041.md` (`IV-01`). `docs/audits/merged-review-v1.md` is the guide's presentation-only entry artifact and owns no finding identity; nothing here binds to it.
- **Reviewer:** Claude (impl-verify skill), fresh independent session, no implementation context
- **Toolkit version:** 5.10.1
- **Reasoning tier applied:**
  - *This verification* — model **Opus 5**, the model identity this session was launched with and states in its own environment. The launch call carried no effort parameter this session can read, so the effort half is **recorded as missing** — an abstention in the adapter's sense, deliberately not inferred from `~/.claude/settings.json`, which `references/runtime-execution.md:76-79` names as the measured wrong answer. **Opus 5** meets the verification-tier floor: the strongest implementing tier in the round was `high`, and `economy` was never in play.
  - *Implementing tiers, quoted from `…-impl-report-20260804-1214.md`* — Round 1 (IMPL-1, IMPL-2) and its follow-up: tier `standard` → **Sonnet 5** at effort **`xhigh`**, per-agent; Round 2 (IMPL-3): tier `high` → **Opus 5** at effort **`xhigh`**, per-agent; Round 3 (IMPL-4): no sub-agent, orchestrating session at **Opus 5**, effort **`xhigh`**.
  - *Repair-round tiers, quoted from `…-impl-report-20260804-1342.md`* — Round 1: tier `high` → **Opus 5** at effort **`xhigh`**; Rounds 2 and 3: tier `standard` → **Sonnet 5** at effort **`xhigh`**; orchestrating session **Opus 5** at effort **`xhigh`**.

## Dashboard

| Metric | Value |
|--------|-------|
| Total cards | 4 |
| ✅ Implemented | 4 (100%) |
| ⚠️ Partial | 0 (0%) |
| ❌ Not implemented | 0 (0%) |
| 🔀 Differently than plan | 0 |
| 🗑️ No longer needed | 0 |
| Total DoD points | 29 |
| DoD points met | 29 (100%) |
| Tests required | 5 |
| Tests existing | 5 (100%) |
| Tests passing | 292 / 292 |
| Branch coverage (changed files) | N/A — no production Python changed; `finding_guard.py` 93%, `tools/*` 83%, both above their gates |
| Mutation score (changed files) | N/A — no Python mutation harness configured |
| New findings (holistic audit) | 1 |

## Completion score: 100%

`(4 × 1.0 + 0 × 0.5) / 4 × 100`.

---

## Card verification

| Card | Outcome | Evidence |
|------|---------|----------|
| `docs/impl-guides/merged-review-v1-impl-guide-20260804-1108.md#IMPL-1` | verified | `3876624`; `grep -cin "off-scale\|not a value the chosen call\|outside that enumerated set" references/runtime-execution.md` → `2`; the diff `da9fb09..HEAD` for that file is the off-scale branch and nothing else, +474 B (17,232 → 17,706), one home, no effort vocabulary added; `PROBE-V2-1` match against a **green** baseline; suite 292/292, ruff/mypy green |
| `docs/impl-guides/merged-review-v1-impl-guide-20260804-1108.md#IMPL-2` | verified | `3876624`; `PROBE-V2-2`/`-V2-3`/`-V2-4` each delete one of the three sections (3,893 / 1,170 / 1,332 B — byte-identical to the sections `PROBE-IV-D`/`-E`/`-F` measured as green controls) and each reddens `test_the_termination_contract_boundary_and_gate_list_are_guarded`; the assertion pins five structural keywords, no cost arithmetic and no example number; `review-cycle/SKILL.md` has no commit touching it in `da9fb09..HEAD` |
| `docs/impl-guides/merged-review-v1-impl-guide-20260804-1108.md#IMPL-3` | verified | `2367f8e` as repaired by `f3ce83d`/`e011386`; subject set derived live — 11 post-rule / 8 pre-rule reports, 26 tier rows resolving, exactly one defective row and it is the waived one; `PROBE-V2-5` (empty `TIER_ROW_EXCEPTIONS`), `PROBE-V2-6` (boundary moved to `da9fb09`) and `PROBE-V2-7` (a waiver the corpus does not justify) all match; the failure names `…-1017.md` verbatim; 3 skips and 0 failures with `git` unavailable; **suite green at HEAD**, which is the item this card missed at `7bb8581` |
| `docs/impl-guides/merged-review-v1-impl-guide-20260804-1108.md#IMPL-4` | verified | `7bb8581`; all five family maxima re-derived with `invocation_bytes()` in a clean clone **checked out at this card's own commit** — 55,684 / 74,115 / 110,564 / 46,190 / 57,531, equal to the fixture and to the card's recorded table to the byte, max skill matching in all five; `review` unmoved; `check` ok against `HEAD` and `da9fb09`; `version.txt`/`CHANGELOG.md` untouched by every commit of the round; **the full gate block, Node block included, is green at HEAD with the round's own report in the corpus** — the condition that was false at `7bb8581` and is the reason this card was `partial` |

---

## Probe results

Every probe below was specified by this session from the live artifacts — no spec file from either
earlier round was reused — validated with `python3 tools/probe_runner.py --spec … --validate-only`
(all seven `valid`) and then executed. Command for every row:
`python3 -m unittest tests.test_lightweight_contract`, whose **baseline is green at HEAD**, so each
set difference is a real reddening rather than a difference against an already-red tree. Spec:
this session's scratchpad, `iv2-probes.json`.

| Probe | Card | Verdict | Reddened (set difference) |
|-------|------|---------|---------------------------|
| `PROBE-V2-1` — delete the off-scale branch from `references/runtime-execution.md` | `…-1108.md#IMPL-1` | match | `test_the_off_scale_effort_answer_is_named_and_never_folds_into_the_model` (ran=56) |
| `PROBE-V2-2` — delete `review-cycle/SKILL.md`'s `## Termination` (3,893 B) | `…-1108.md#IMPL-2` | match | `test_the_termination_contract_boundary_and_gate_list_are_guarded` (ran=56) |
| `PROBE-V2-3` — delete `## The boundary: this skill invokes nothing` (1,170 B) | `…-1108.md#IMPL-2` | match | `test_the_termination_contract_boundary_and_gate_list_are_guarded` (ran=56) |
| `PROBE-V2-4` — delete `## Operator gates — …` (1,332 B) | `…-1108.md#IMPL-2` | match | `test_the_termination_contract_boundary_and_gate_list_are_guarded` (ran=56) |
| `PROBE-V2-5` — empty `TIER_ROW_EXCEPTIONS` | `…-1108.md#IMPL-3` | match | `test_every_post_rule_report_names_the_model_its_tier_resolved_to`, `test_the_recorded_exception_still_names_a_live_defect` (ran=56) |
| `PROBE-V2-6` — move `TIER_RULE_COMMIT` to `da9fb09` | `…-1108.md#IMPL-3` | match | `test_every_post_rule_report_names_the_model_its_tier_resolved_to`, `test_the_recorded_exception_still_names_a_live_defect` (ran=56) |
| `PROBE-V2-7` — add a waiver for a **compliant** report (the staleness half) | `…-1108.md#IMPL-3` | match | `test_the_recorded_exception_still_names_a_live_defect` (ran=56) |

`git status --porcelain` was empty after the run, and the runner's own byte-for-byte restore check
passed on all seven.

**`PROBE-V2-5` and `PROBE-V2-6` are the two probes the predecessor could not measure.** At `7bb8581`
both predicted tests were already in the baseline failing set, so the difference was empty by
construction and both were recorded as kept mismatches (`IV-P6`, `IV-P7`). With the suite green at
`e3f5947` the same two mutations produce the predicted set exactly. The predecessor's fallback —
re-running them in a clone at `2367f8e` — is now unnecessary: they reproduce on the live tree.

---

## Per-card verification

### IMPL-1 — The ask branch has no answer for an off-scale reply ✅

**Status:** The off-scale branch is in the adapter, states all four required things, lives in exactly
one home, and reddens a named test when deleted — now against a green baseline.

**DoD checklist:**
- [x] `grep -cin "off-scale\|not a value the chosen call\|outside that enumerated set" references/runtime-execution.md` → **2** (was `0` at emission). The text at `:80-85` states all four clauses: *"is not a resolution"*; *"recorded verbatim and named explicitly as **off-scale**"*; *"the effort half then resolves to the strongest available option with the degradation stated"*; *"the model half is resolved and named independently; an off-scale answer is never folded into the model half"*
- [x] No effort vocabulary added anywhere. `git diff da9fb09..HEAD -- references/runtime-execution.md` is exactly the six added lines above and nothing else; `:51` still reads *"Enumerate the accepted values at run time; do not carry a list in this file."* and the file carries no list
- [x] `test_the_off_scale_effort_answer_is_named_and_never_folds_into_the_model` fails when the branch is deleted — `PROBE-V2-1`, specified from the live file by this session
- [x] Probe executed through `tools/probe_runner.py`; set difference recorded by test name, `ran=56`, restore verified byte-for-byte
- [x] Byte delta measured and handed to `IMPL-4`: 17,232 → 17,706 = **+474 B**, the figure `IMPL-4` recorded and the exact amount the `delivery` family moved that round
- [x] Full Python suite green — `Ran 292 tests … OK` on a clean tree at `e3f5947`; `ruff format --check` (103 files), `ruff check`, `mypy` (4 files) all green

**Tests:** Unit ✅ 1/1, falsifiable. Integration ✅ `skill_payload_budget.py` exit 0.

**Edge cases:**
- ✅ An unstated effort is still an abstention — the branch is scoped to an answer that *was* given, and the abstention path is untouched. This session's own tier field exercises that path.
- ✅ "Record it verbatim" not weakened — the clause keeps *"recorded verbatim"* and adds the label.
- ✅ Sized to the `delivery` family: +474 B against 4,359 B of headroom at the time; the family now sits at 74,547 B against a 78,000 B ceiling.

**Architecture:** ✅ One home in the adapter; `CLAUDE.md:136-138` is a digest that cites it rather than competing with it.

**Notes:** `IV-05` of the predecessor (the four pins were 437 of 470 added bytes) was repaired by the
follow-up round: the pins are now four short labels, each asserted to match *exactly once* in the
file. That is strictly stronger than the `assertIn` it replaced — a duplicated clause fails too — and
`PROBE-V2-1` confirms it still fails on deletion.

---

### IMPL-2 — The cycle skill's termination contract gets a guard ✅

**Status:** One assertion, three deletions, three matches. Unchanged since the predecessor verified
it, and re-measured rather than inherited.

**DoD checklist:**
- [x] Deleting `## Termination` reddens `test_the_termination_contract_boundary_and_gate_list_are_guarded` — `PROBE-V2-2`
- [x] Deleting `## The boundary: this skill invokes nothing` reddens it — `PROBE-V2-3`
- [x] Deleting `## Operator gates — …` reddens it — `PROBE-V2-4`
- [x] All three run through `tools/probe_runner.py`, `ran=56` each, tree restored byte-for-byte after each
- [x] No cost arithmetic and no example numbers pinned. The assertion reads: at least five `### ` subheadings; a two-way bijection between `TERMINATION_ELEMENT_KEYWORDS` (`open set`, `stall`, `round bound`, `severity floor`, `why zero is not`) and the `### <digit>.` headings; the phrase *"the harness is the invoker"*; a non-empty numbered gate list. `K = 2`, the round bound `5`, the cost table and the 13-closed/7-emitted measurement are all free to change
- [x] `review-cycle/SKILL.md` not edited by this card — `git log da9fb09..HEAD -- review-cycle/SKILL.md` is empty, so no commit in **either** iteration touched it
- [x] Full Python suite green; ruff and mypy green

**Independent extraction cross-check:** I located the three sections by line range and measured them
at 3,893 / 1,170 / 1,332 B — byte-identical to the sizes `IV-01` of `…-1041.md` recorded for
`PROBE-IV-D`/`-E`/`-F`. The three green controls that finding measured are therefore the same three
mutations, and all three now redden by name.

**Tests:** Unit ✅ 1/1, falsifiable three ways. Integration ✅ skill-count and symlink contracts green.

**Edge cases:** ✅ Three probes over one assertion, as the card required. ✅ Shape, not word list. ✅
The fenced `## Cycle plan format` template echoes two of the same bare headings later in the file;
`section_body` takes the first (real) occurrence, and my payload extraction confirmed each of the
three section texts is unique in the file, which the runner also refuses to proceed without.

**Notes:** `IV-04` of the predecessor — the element *bodies* are unguarded — is unchanged and stays
open. It is a residual of this card, not a miss: the card's DoD asked for headings.

---

### IMPL-3 — The named-model rule is enforced against report content ✅

**Status:** The guard reads committed reports, is non-vacuous in both directions, and the suite it
reddened at `7bb8581` is green at HEAD with the same corpus plus four more reports.

**DoD checklist:**
- [x] `grep -rn "Reasoning tier applied" tests/*.py` → 11 matches in `tests/test_lightweight_contract.py`, and `NamedModelInReportsTests.reports()` opens every report under `docs/impl-guides/` matching `REPORT_ROLE_NAME`
- [x] The subject set is derived from `tracked_markdown_records()`; no report path is hardcoded as a *subject*. Printed live this session: **11 post-rule** and **8 pre-rule** reports, **26** post-rule rows resolving a tier
- [x] Pre-`cc3ca4d` reports are excluded by a derived ancestry test, not a list of 8 paths — `PROBE-V2-6` moves `TIER_RULE_COMMIT` to `da9fb09`, which collapses the post-rule set to 3 and reddens two tests by name
- [x] The assertion skips cleanly with no Git work tree — measured with a `git` that exits 1 on `PATH`: `Ran 8 tests … OK (skipped=3)`, the three corpus-reading tests skipping with *"no Git work tree; cannot enumerate committed reports"* and no failure anywhere
- [x] The known-defective row is a recorded exception naming its path, row label, reason and finding ref (`docs/audits/operator-findings-20260804-1033.md#OP-02`), and the `finding` ref is resolved against the filesystem by the assertion itself
- [x] A staleness assertion fails if the exception becomes unjustified — `PROBE-V2-7` adds a waiver for a compliant report and reddens `test_the_recorded_exception_still_names_a_live_defect` alone; the same assertion is what fires if the waived report leaves the subject set, which `PROBE-V2-6` demonstrates
- [x] Revert probe: removing the exception makes the assertion fail on `…-1017.md` **by name** — `PROBE-V2-5`, `ran=56`, byte-for-byte restore. Read out of the failure message in-process: *"docs/impl-guides/operator-findings-20260804-0832-impl-guide-20260804-0837-impl-report-20260804-1017.md: a `Reasoning tier applied` row resolves a tier and names no model…"*
- [x] **Full Python suite green — now MET.** `python3 -m unittest discover -s tests -t .` at `e3f5947` on a clean tree: `Ran 292 tests … OK`. Reproduced the predecessor's measurement for contrast in a clean clone at `7bb8581`: `Ran 285 tests … FAILED (failures=2)`

**Why this item flipped, and why that is not a rubber stamp.** The predecessor's `partial` rested on
three things: a bare-keyword row predicate wrong in both directions (`IV-02`), an unconstrained
waiver prefix (`IV-03`), and the resulting red suite (`IV-01`). All three were repaired by
`f3ce83d`/`e011386`, and I re-measured each rather than reading the repair report:

- the predicate is now three shape regexes (`TIER_NAME_RESOLVED`, `COORDINATE_BOUND_TO_VALUE`,
  `COORDINATE_IDENTIFIED`) and the retired `EFFORT_CLAIM` keyword is gone. Its two constructed
  counterexamples are now fixtures reading the rows out of the committed artifacts
  (`SUMMARY_BULLET_ROW`, `DESCRIBED_MODEL_ROW`), and both pass;
- the waiver's `row` is asserted non-blank and a prefix of **exactly one** row over all rows of the
  report's field — `IV-P8`, the predecessor's green control, is a `match` in the repair round's own
  record and the assertion I read enforces it directly;
- the suite is green with `…-1214.md`, `…-1233.md` and `…-1342.md` all in the corpus.

**Non-vacuity, re-derived rather than quoted:** 26 tier rows resolve across 11 post-rule reports
against a floor of 16; exactly one defective row exists and it is the waived one; 7 of the 8 pre-rule
reports would fail the rule, so the boundary gate is load-bearing rather than decorative.

**Tests:** Unit ✅ 3/3 sweep tests plus 4 fixture tests in the same class, 8/8 passing. Integration ✅
`finding_guard.py check` ok against `HEAD` and `da9fb09`.

**Edge cases:**
- ✅ An explicit abstention is legal and passes — `…-1041.md` records its effort as not stated and sits in the compliant set. This report exercises the same path.
- ✅ The quotation case is decided and written down at the constant's definition: a row quoting another report's defective row is not itself defective.
- ✅ The compliant post-rule reports really pass and the pre-rule set really would fail; the sweep is not over an empty set.
- ✅ No file was added under `docs/` by the card.

**Architecture:** ✅ Test-only, in the module that owns contract assertions, documented well enough at
its definition for the next content-level rule to copy it.

---

### IMPL-4 — Round integration ✅

**Status:** The budget arithmetic re-derives exactly at this card's own commit, and the gate block it
certifies is green at HEAD with the round's own report inside the corpus it is measured against.

**DoD checklist:**
- [x] **All five family maxima re-derived with `invocation_bytes()`**, in a clean clone checked out at `7bb8581` — this card's own tree, not today's — and every figure equals the card's recorded table to the byte, with the maximum skill matching in all five:

| Family | Max skill | Re-derived at `7bb8581` | Recorded by `IMPL-4` | Δ | Re-derived at `e3f5947` | Ceiling |
|---|---|---|---|---|---|---|
| review | `extended-code-review` | 55,684 B | 55,684 B | 0 | 55,684 B | 56,000 |
| delivery | `start-impl` | 74,115 B | 74,115 B | 0 | 74,547 B | 78,000 |
| experience | `conversion-review` | 110,564 B | 110,564 B | 0 | 110,564 B | 117,000 |
| design | `design-prototype` | 46,190 B | 46,190 B | 0 | 46,190 B | 51,000 |
| memory | `vault-review` | 57,531 B | 57,531 B | 0 | 57,531 B | 59,000 |

- [x] `review` confirmed unmoved and written down — 55,684 B then and now, byte-identical across both iterations; no card in this guide edits `references/review-lifecycle.md` and `git diff da9fb09..HEAD` confirms the file is untouched, so the ceiling gate correctly never fired. `delivery`'s +474 B that round is exactly `references/runtime-execution.md`'s growth, which cross-checks `IMPL-1`
- [x] **Full gate block green, Node block included, each result stated** — re-run in full at `e3f5947`:

| Gate | My result |
|---|---|
| `unittest discover` | **292 run, OK** |
| `coverage --include='references/finding_guard.py' --fail-under=82` | 93%, exit 0 |
| `coverage --include='tools/*' --fail-under=47` | 83%, exit 0 |
| `finding_guard.py check --base HEAD` | ok (123 findings, 125 cards, 10 open) |
| `finding_guard.py check --base da9fb09` | ok |
| `skill_payload_budget.py` | exit 0, one pre-existing exemption, none added |
| `ruff format --check` | 103 files already formatted |
| `ruff check` | All checks passed |
| `mypy` | no issues in 4 source files |
| `shellcheck --severity=error` | clean |
| Node: audit policy | accepted 0 advisory paths, 0 approved exceptions |
| Node: `npm run test` | pass 89, fail 0 |
| Node: `npm run test:coverage` | receipt `status: passed`, 89 tests |
| Node: format + lint | Prettier clean, eslint clean |

- [x] `check` ok against `HEAD` **and** `da9fb09` — re-run this session, both ok; no committed artifact was rewritten across either iteration
- [x] `## Probe results` carries one row per probe with its set difference and `ran=N` — 8 rows in `…-1214.md`, each naming a test and a `ran=` figure
- [x] `version.txt` and `CHANGELOG.md` untouched by every commit **in this round** — `git diff --stat da9fb09..9e31347` lists neither. The 5.10.1 bump lands in `e3f5947`, a later, operator-authorized round
- [x] The version bump is raised to the operator as a question and left unanswered by the card — `…-1214.md` `## Version bump`
- [x] The `Reasoning tier applied` field names a model and an effort per workstream — all four workstream rows do, and the report now passes `NamedModelInReportsTests` at HEAD, which is the guard this very round shipped

**The judgement this card turns on, written down.** The predecessor marked *"Full gate block green"*
NOT MET, correctly: the block was measured before the round's own report was staged, and the commit
that added the report reddened the suite. Two things have since changed, and I weighed them
separately rather than together.

1. *Is the observable green now?* Yes — I re-ran the entire block, Node included, on a clean tree at
   `e3f5947`, with `…-1214.md` committed and inside `NamedModelInReportsTests`'s corpus. The
   condition the DoD names is true of the tree the card produced, as that tree stands today.
2. *Is the reason it was false repaired, or merely papered over?* Repaired at the mechanism: the row
   predicate no longer reads a summary bullet as a resolution (`IV-01`/`IV-02`), and the report was
   **not** waived — `TIER_ROW_EXCEPTIONS` still holds exactly one entry, for `…-1017.md`. Closing it
   by waiver would have recorded a defect that is not one, which the predecessor explicitly warned
   against; the repair took the route the predecessor preferred.

What cannot be repaired is the report's own gate row reading *"285 tests, OK"*: `…-1214.md` is
committed and immutable, and re-running that gate today reads 292. That figure was true of the tree
it measured and false of the tree it created — which is exactly `IV-06`, a **process** finding
already carded and implemented in both delivery skills (`test_start_impl_stages_its_own_report_before_re_running_gates`,
`test_impl_verify_stages_its_own_report_before_re_running_gates`), not a DoD item of this card. I do
not re-mint it, and I do not hold a card open on a defect whose only remedy is editing an immutable
artifact — `outcome-review/SKILL.md` names that shape as a defect of the finding.

**Tests:** Integration ✅ the whole gate block, green, plus `check` against two bases.

**Edge cases:** ✅ No ceiling breached, none re-floored. ✅ Version bump asked, not taken. ✅ The
`IMPL-3` quotation case was decided rather than carried forward, so nothing was owed here.

**Notes:** I re-derived the budget table in a clone at the card's own commit specifically so the
figures are checked against the tree that produced them rather than against today's, where `delivery`
has legitimately moved +432 B for an unrelated round.

---

## Holistic audit

### Consistency across cards — ✅

The three implementation cards shared `tests/test_lightweight_contract.py` and were serialized by
file ownership; there is no merge damage in either iteration. The one cross-card inconsistency the
predecessor found — `IMPL-3` shipping a guard that `IMPL-4`'s own commit then violated — is closed at
the mechanism, and the same combination now holds: the guard reads three more reports than it did
then, including both of the repair round's, and passes.

### Regressions — ✅

`python3 -m unittest discover -s tests -t .` at `e3f5947` on a clean tree: **292 run, OK**. For
contrast, reproduced in a clean clone: `7bb8581` → `Ran 285 … FAILED (failures=2)`, both in
`NamedModelInReportsTests`. No card an earlier committed report marked `verified` is downgraded here,
so no `IV-nn` row is owed under the downgrade rule; the two movements are `partial` → `verified`,
which the optimistic union permits without a row.

### Missed aspects — ✅

`IV-02` and `IV-03` of `…-verify-report-20260804-1041.md` were excluded by the guide's `medium`
filter, remain open and unplanned in `finding_guard.py open`, and were never proposed for rejection.
`IV-04` of the predecessor is likewise open and unplanned. The guide's `## Boundary` held on all
three counts across both iterations: `references/review-lifecycle.md` untouched, `version.txt` and
`CHANGELOG.md` untouched by the round itself, no effort vocabulary added anywhere. Both source
findings' own expected effects are met and re-measured: `OP-01`'s grep is `2` (was `0`), and `OP-02`'s
observable — a test that fails when a committed report's row names a model by description — is
`PROBE-V2-5`, which reddens two tests and names `…-1017.md` in the failure.

### Implementation cleanliness — ⚠️

No debug code, no commented-out blocks, no bare `TODO`/`FIXME`/`print(` in the round's test diff; the
tree is clean and the new module comments are unusually good. The one thing that has now been
recorded three times without moving is size: `tests/test_lightweight_contract.py` is **108,122 B**,
up from 63,404 B at `da9fb09` — +70.5% across this delivery cycle, of which this guide's `IMPL-3`
contributed the single largest step (+21,474 B, `3876624` → `2367f8e`). The implementation report
called it a warning, the predecessor concurred and declined to card it, and it has grown 16,195 B
since. That is `IV-01` below; minting it is what stops a fourth prose warning from being invisible to
`finding_guard.py open`.

### Quality metrics — ✅

`references/finding_guard.py` 93% branch coverage (gate 82), `tools/*` 83% (gate 47) — both above
gate; `tools/probe_runner.py` alone is 81%. Node coverage receipt `status: passed`, 89 tests. No
Python mutation harness is configured, which matches both implementation reports.

### Security & performance of new code — ✅

No inputs, endpoints, auth surfaces or queries. `paths_added_before()` still makes exactly two `git`
calls regardless of corpus size, and `git_output()` uses `check=False`, returning `None` so an
unknown commit degrades to a skip. Both corpus-reading tests call `self.reports()` independently, so
the two-call derivation runs three times per suite now rather than twice; the whole class runs in
0.23 s, so it is still not worth caching. One observation, deliberately **not** minted as a finding:
`measured_row()` calls `skipTest` when its fixture report is absent, which would silence the two
row-fixture tests if a committed report ever disappeared — unreachable in practice, because deleting
a committed lifecycle artifact is exactly what `finding_guard.py check` refuses.

---

## Findings (sorted by severity)

| ID | Type | Severity | Source | Location | Problem | Recommendation |
|----|------|----------|--------|----------|---------|----------------|
| IV-01 | Unbounded artifact | 💡 low | IMPL-3 + holistic | `tests/test_lightweight_contract.py` | **The contract-test module has grown 70.5% in one delivery cycle and nothing bounds it.** 63,404 B at `da9fb09` → 70,453 B (`3876624`, IMPL-1+IMPL-2) → 91,927 B (`2367f8e`, IMPL-3, +21,474 B in one card) → 108,122 B at `e3f5947`. `tools/skill_payload_budget.py` bounds a `SKILL.md`, `tests/test_skill_behaviour.py` bounds a skill's per-invocation payload, and no gate sees a test module at all. It is the largest single file an implementing agent must hold in context to change anything in this suite, and the round's own implementation report records that it *"measurably dominated Round 2's wall clock"*. This is the third consecutive round to record it and the first to give it an identity: `…-1214.md` `## Warnings` and `…-1233.md` `### Implementation cleanliness` both declined to card it, and it grew 16,195 B between them and now. | Two candidate routes, and the choice is the operator's. **(a)** Split the module along the boundaries it already has — the class docstrings name them (`RuntimeExecutionContractTests`, `ReviewCycleTerminationContractTests`, `NamedModelInReportsTests`, `DocumentedTemplateTests`) — into `tests/test_*_contract.py` siblings, which `unittest discover` picks up with no runner change. **(b)** Record a measured floor/ceiling for test modules the way `context-budget.json` does for skills, so growth becomes a stated decision instead of a warning nobody owns. Do **not** do both, and do not shrink assertions to hit a number — the module's mass is guards this cycle deliberately bought. |

## Expected effects

| Finding | Observable | Read how | Value at emission |
|---|---|---|---|
| `docs/impl-guides/merged-review-v1-impl-guide-20260804-1108-verify-report-20260804-1416.md#IV-01` | the byte size of the largest single file in `tests/`, and whether any gate bounds it | `wc -c tests/test_lightweight_contract.py`, then `grep -rn "test_lightweight_contract" tools/*.py tests/test_skill_behaviour.py tests/test_skill_payload_budget.py` | 108,122 B, and no gate reads the file — the `grep` exits 1 with no match. (The only tracked mention outside the module itself is prose inside `tests/fixtures/skill-behaviour/context-budget.json`'s rationale, which bounds no test module.) |

## Recommendation

✅ **Implementation complete** — all four cards verified, one 💡 low finding, no critical or medium
finding. `docs/audits/operator-findings-20260804-1033.md#OP-01` and `#OP-02` are closable by this
report: every card citing them now verifies (`OP-01` via `IMPL-1` and `IMPL-4`, `OP-02` via
`IMPL-3`), and both findings' own expected effects were re-measured against the current artifacts
rather than read out of an earlier report.

The two cards this round upgraded were `partial` for reasons that were real when measured and are
repaired at the mechanism, not waived: the row predicate no longer reads a summary bullet as a
resolution, the waiver prefix is constrained to exactly one row, the staging rule is written into
both delivery skills and guarded, and the suite is green at HEAD with every artifact of both
iterations inside the corpus the guard reads.

The one 💡 low finding sits below the `medium` filter the delivery cycle is running, so it stays open
and unplanned rather than forcing another iteration.

## Suggested CLAUDE.md Updates

### Known Issues Updates
- **REMOVE:** the entry the predecessor suggested adding — *"the suite is red at `HEAD` (`7bb8581`) until `IV-01` is fixed"*. It is resolved: 292/292 green at `e3f5947`. (It was never actually added to `CLAUDE.md`, so this is a confirmation that none is owed, not a deletion.)

### Pattern Clarifications
- None. The `## Gotchas` content-guard entry was already corrected by the repair round for the renames (`EFFORT_CLAIM` retired, `POST_RULE_EFFORT_ROW_FLOOR` → `POST_RULE_TIER_ROW_FLOOR`, `rows_resolving_an_effort()` → `rows_resolving_a_tier()`) and for the fourth defang path now being closed. I re-read both against the code and they are accurate.

### New Patterns to Document
- **A second verification of the same guide is a first-class move, not a do-over.** Where a card was `partial` for a reason a later round repaired, the closure path is a new minute-stamped verification of the *original* guide, re-measuring that card's own DoD — never an edit of the earlier report and never a decision row. Measured here: two cards moved `partial` → `verified` on re-measurement, which closed two source findings that would otherwise have needed a `discharged` row they do not qualify for.
  **Applied** to `CLAUDE.md` `## Lifecycle`, immediately after the optimistic-union paragraph it extends: +613 B (31,068 → 31,681 B, against a 36,000 B curation target). Nothing else in this report's suggestions required an edit, so that is the round's whole `CLAUDE.md` delta. The suite, `finding_guard.py check`, `ruff format --check` and `ruff check` were all re-run with both artifacts **staged** afterwards and are green — the ordering `IV-06` of the predecessor put into this very skill, applied to the report that verifies it.

## Suggested Memory Updates

- A probe whose predicted tests are already red measures nothing, and the fix is usually *time*, not a clone: `IV-P6`/`IV-P7` were unmeasurable at `7bb8581` because their predicted tests were in the baseline failing set, and the same two specs produce exact matches once the tree is green. When a round's probes come back as kept mismatches for that reason, re-running them after the repair round is cheaper and stronger evidence than the clone workaround.

## Next step

No fix plan is required. If the operator wants the 💡 low finding planned, run:
`/impl-guide docs/impl-guides/merged-review-v1-impl-guide-20260804-1108-verify-report-20260804-1416.md low`

Otherwise the outstanding work is the second verification the repair round itself owes:
`/impl-verify docs/impl-guides/merged-review-v1-impl-guide-20260804-1108-verify-report-20260804-1233-impl-guide-20260804-1246.md`

## Handoff
- Source: `docs/impl-guides/merged-review-v1-impl-guide-20260804-1108.md`, `docs/impl-guides/merged-review-v1-impl-guide-20260804-1108-impl-report-20260804-1214.md`, `docs/impl-guides/merged-review-v1-impl-guide-20260804-1108-verify-report-20260804-1233.md`
- Scope: `docs/impl-guides/merged-review-v1-impl-guide-20260804-1108.md#IMPL-1`, `docs/impl-guides/merged-review-v1-impl-guide-20260804-1108.md#IMPL-2`, `docs/impl-guides/merged-review-v1-impl-guide-20260804-1108.md#IMPL-3`, `docs/impl-guides/merged-review-v1-impl-guide-20260804-1108.md#IMPL-4`, IV-01
- State: `verified`
- Evidence: `verified at e3f5947 on a clean tree; python3 -m unittest discover -s tests -t . → Ran 292 tests, OK (staged, with this report in the corpus); 7 probes independently specified from the live artifacts and executed through tools/probe_runner.py, 7 match against a green baseline, tree restored byte-for-byte after each; all five family maxima re-derived with invocation_bytes() in a clean clone at 7bb8581 and equal to IMPL-4's recorded table to the byte; the full gate block including the Node block green; finding_guard.py check ok against HEAD and da9fb09; NamedModelInReportsTests skips cleanly with git unavailable (8 tests, OK, skipped=3)`
- Next: `/impl-verify docs/impl-guides/merged-review-v1-impl-guide-20260804-1108-verify-report-20260804-1233-impl-guide-20260804-1246.md`
