# Implementation Verification Report

## Verification moment
- **Date:** 2026-08-04 12:33:00
- **Branch:** `main`
- **Commit:** `7bb8581` — *feat: round integration — budget re-measured, CLAUDE.md, implementation report [IMPL-4]*
- **Impl guide:** `docs/impl-guides/merged-review-v1-impl-guide-20260804-1108.md`
- **Implementation report:** `docs/impl-guides/merged-review-v1-impl-guide-20260804-1108-impl-report-20260804-1214.md`
- **Source reports:** `docs/audits/operator-findings-20260804-1033.md` (`OP-01`, `OP-02`),
  `docs/impl-guides/operator-findings-20260804-0832-impl-guide-20260804-0837-verify-report-20260804-1041.md` (`IV-01`).
  `docs/audits/merged-review-v1.md` is the guide's presentation-only entry artifact and owns no
  finding identity; nothing here binds to it.
- **Reviewer:** Claude (impl-verify skill), fresh independent session, no implementation context
- **Toolkit version:** 5.10.0
- **Reasoning tier applied:**
  - *This verification* — model **Opus 5**, per the model identity this session was launched with.
    The launch call carried no effort parameter this session can read, so the effort half is
    **recorded as missing** rather than inferred: it is an abstention in the adapter's sense, and it
    is deliberately not read from `~/.claude/settings.json`, which
    `references/runtime-execution.md:77-78` names as the measured wrong answer. Verification ran at
    or above the strongest implementing tier (`high`) by model choice; `economy` was never in play.
  - *Implementing tiers, quoted from the implementation report* — Round 1 (IMPL-1, IMPL-2) and its
    follow-up: tier `standard` → **Sonnet 5** at effort `xhigh`, per-agent; Round 2 (IMPL-3): tier
    `high` → **Opus 5** at effort `xhigh`, per-agent; Round 3 (IMPL-4): no sub-agent, orchestrating
    session at **Opus 5**, effort `xhigh`.
  - This field was written to satisfy `NamedModelInReportsTests`, the guard IMPL-3 shipped — every
    row of it that resolves an **Opus 5** or **Sonnet 5** coordinate names that model. That the
    author had to think about it is itself evidence the guard is live; see `IV-01`, where the round's
    own implementation report did not.

## Dashboard

| Metric | Value |
|--------|-------|
| Total cards | 4 |
| ✅ Implemented | 2 (50%) |
| ⚠️ Partial | 2 (50%) |
| ❌ Not implemented | 0 (0%) |
| 🔀 Differently than plan | 0 |
| 🗑️ No longer needed | 0 |
| Total DoD points | 29 |
| DoD points met | 27 (93%) |
| Tests required | 5 |
| Tests existing | 5 (100%) |
| Tests passing | 283 / 285 |
| Branch coverage (changed files) | N/A — no production Python changed; `finding_guard.py` 93%, `tools/*` 83% both above their gates |
| Mutation score (changed files) | N/A — no Python mutation harness configured |
| New findings (holistic audit) | 6 |

## Completion score: 75%

`(2 × 1.0 + 2 × 0.5) / 4 × 100`.

---

## Card verification

| Card | Outcome | Evidence |
|------|---------|----------|
| `docs/impl-guides/merged-review-v1-impl-guide-20260804-1108.md#IMPL-1` | verified | `3876624`; `grep -cin "off-scale\|not a value the chosen call\|outside that enumerated set" references/runtime-execution.md` → `2`; file grew exactly **474 B** (17,232 → 17,706), the figure `IMPL-4` recorded; `references/runtime-execution.md:51`'s no-vocabulary prohibition intact; `IV-P1` match |
| `docs/impl-guides/merged-review-v1-impl-guide-20260804-1108.md#IMPL-2` | verified | `3876624`; `IV-P2`/`-P3`/`-P4` all match — the three `PROBE-IV-D`/`-E`/`-F` green controls have flipped; the mid-round constant hardening survives every mutation I could construct (`IV-P5` match, plus 5 in-process mutations); `review-cycle/SKILL.md` untouched by the round |
| `docs/impl-guides/merged-review-v1-impl-guide-20260804-1108.md#IMPL-3` | partial | `2367f8e`; the guard is real and non-vacuous — subject set derived (9 post-rule / 8 pre-rule at HEAD, printed), boundary derived, no-work-tree skip confirmed, `IV-P6`/`-P7` reproduce at `2367f8e`. But its row trigger is a bare keyword in both directions (`IV-02`), its waiver prefix is unconstrained (`IV-03`, `IV-P8` green control), and the DoD item *"Full Python suite green"* is false at HEAD (`IV-01`) |
| `docs/impl-guides/merged-review-v1-impl-guide-20260804-1108.md#IMPL-4` | partial | `7bb8581`; **all five family maxima independently re-derived with `invocation_bytes()` and equal to `tests/fixtures/skill-behaviour/context-budget.json` to the byte**; `review` unmoved at 55,684 B; `check` ok against `HEAD` and `da9fb09`; version/CHANGELOG untouched. But the DoD item *"Full gate block green"* is false at HEAD — the integration commit itself reddened the suite (`IV-01`, `IV-06`) |

---

## Probe results

Every probe was re-specified from the artifact by this session — none of the round's four spec files
was reused — and executed with `python3 tools/probe_runner.py`, `--validate-only` first. Command for
every row: `python3 -m unittest tests.test_lightweight_contract`. Specs are in this session's
scratchpad (`iv-probes.json`, `iv-probes-b.json`, `iv-probe-blindspot.json`).

| Probe | Card | Verdict | Reddened (set difference) |
|-------|------|---------|---------------------------|
| `IV-P1` — delete the off-scale branch from `references/runtime-execution.md` | `…-1108.md#IMPL-1` | match | `test_the_off_scale_effort_answer_is_named_and_never_folds_into_the_model` (ran=49) |
| `IV-P2` — delete `review-cycle/SKILL.md`'s `## Termination` | `…-1108.md#IMPL-2` | match | `test_the_termination_contract_boundary_and_gate_list_are_guarded` (ran=49) |
| `IV-P3` — delete `## The boundary: this skill invokes nothing` | `…-1108.md#IMPL-2` | match | `test_the_termination_contract_boundary_and_gate_list_are_guarded` (ran=49) |
| `IV-P4` — delete `## Operator gates — …` | `…-1108.md#IMPL-2` | match | `test_the_termination_contract_boundary_and_gate_list_are_guarded` (ran=49) |
| `IV-P5` — empty `TERMINATION_ELEMENT_KEYWORDS` | `…-1108.md#IMPL-2` | match | `test_the_termination_contract_boundary_and_gate_list_are_guarded` (ran=49) |
| `IV-P6` — empty `TIER_ROW_EXCEPTIONS`, run at `HEAD` | `…-1108.md#IMPL-3` | **mismatch** | — (ran=49). Kept, not deleted: both predicted tests are **already in the baseline failing set** at `7bb8581`, so the difference is empty by construction. The miss is evidence about `IV-01`, not about the constant |
| `IV-P7` — move `TIER_RULE_COMMIT` to `da9fb09`, run at `HEAD` | `…-1108.md#IMPL-3` | **mismatch** | — (ran=49). Same cause |
| `IV-P6-at-2367f8e` — same payload, run against a clean clone checked out at `2367f8e` | `…-1108.md#IMPL-3` | match | `test_every_post_rule_report_names_the_model_its_tier_resolved_to`, `test_the_recorded_exception_still_names_a_live_defect` (ran=49) |
| `IV-P7-at-2367f8e` — same payload, same clone | `…-1108.md#IMPL-3` | match | `test_every_post_rule_report_names_the_model_its_tier_resolved_to`, `test_the_recorded_exception_still_names_a_live_defect` (ran=49) |
| `IV-P8` — add a `TIER_ROW_EXCEPTIONS` entry whose `row` is `""` | `…-1108.md#IMPL-3` | green-control | — (ran=49); **healed** `test_every_post_rule_report_names_the_model_its_tier_resolved_to`, `test_the_recorded_exception_still_names_a_live_defect`. Staying green is the defect: nothing constrains a waiver's row prefix, so one entry silences a whole file and the staleness assertion does not notice |

The tree was verified clean (`git status --porcelain` empty) after every run; the runner's own
byte-for-byte restore check passed on all ten.

**The three green controls the source finding recorded have flipped.** `PROBE-IV-D`, `-E` and `-F`
in `…-verify-report-20260804-1041.md` each deleted one section of `review-cycle/SKILL.md` and
reddened nothing at `ran=280`. Re-specified independently as `IV-P2`, `IV-P3` and `IV-P4`, each now
reddens `test_the_termination_contract_boundary_and_gate_list_are_guarded` by name. That is the
observable `IV-01` of that report named, and it is met.

---

## Per-card verification

### IMPL-1 — The ask branch has no answer for an off-scale reply ✅

**Status:** The off-scale branch is in the adapter, says all four required things, and reddens a
named test when deleted.

**DoD checklist:**
- [x] `grep -cin "off-scale\|not a value the chosen call\|outside that enumerated set" references/runtime-execution.md` → **2** (was `0`), and the text at `:80-85` states all four clauses: not a resolution; recorded verbatim and named off-scale; effort resolves to the strongest available option with the degradation stated; model half resolved and named independently, never folded
- [x] No effort vocabulary added — `references/runtime-execution.md:51` still reads *"Enumerate the accepted values at run time; do not carry a list in this file."* and the file carries no list
- [x] `test_the_off_scale_effort_answer_is_named_and_never_folds_into_the_model` fails when the branch is deleted — `IV-P1`, independently specified from the file
- [x] Probe executed through `tools/probe_runner.py`, set difference recorded, `ran=49`, restore verified
- [x] Byte delta measured: 17,232 → 17,706 = **+474 B**, the exact figure `IMPL-4` recorded and the exact delta the `delivery` family moved
- [x] `ruff format --check` (103 files), `ruff check`, `mypy` (4 files) all green. The suite red at HEAD is not this card's — `IV-P1`'s baseline shows the two failures are `NamedModelInReportsTests`, and the clone at `2367f8e`, which contains this card's work, runs 285/285 OK

**Tests:** Unit ✅ 1/1 exists and is falsifiable. Integration ✅ `skill_payload_budget.py` exit 0.

**Edge cases:**
- ✅ An unstated effort is not an off-scale effort — the branch is scoped to *"An operator answer that is not a value the chosen call's effort parameter accepts"*, i.e. an answer that was given. The abstention path at `:88` is untouched.
- ✅ "Record it verbatim" not weakened — the clause keeps *"recorded verbatim"* and adds the label.
- ✅ Sized to the `delivery` family: +474 B against 4,359 B of headroom.

**Architecture:** ✅ The rule landed in the one home the finding argued for, and `CLAUDE.md`'s digest bullet cites it rather than competing with it (*"That file owns the branch."*).

**Notes:** One residual, recorded as `IV-05`: the assertion pins 437 of the 470 added bytes — 93% — which is the whole paragraph, against the card's own instruction to pin the distinguishing clause.

---

### IMPL-2 — The cycle skill's termination contract gets a guard ✅

**Status:** One assertion covers all three sections; the mid-round constant hardening holds under
every mutation I could construct.

**DoD checklist:**
- [x] Deleting `## Termination` reddens `test_the_termination_contract_boundary_and_gate_list_are_guarded` — `IV-P2`
- [x] Deleting `## The boundary: this skill invokes nothing` reddens it — `IV-P3`
- [x] Deleting `## Operator gates — …` reddens it — `IV-P4`
- [x] All three run through `tools/probe_runner.py`, `ran=49`, byte-for-byte restore verified
- [x] No cost arithmetic and no example numbers pinned — the assertion reads headings, a five-way keyword bijection, the phrase *"the harness is the invoker"*, and a non-empty numbered gate list. The cost table, `K = 2`, the round bound `5` and the "13 closed / 7 emitted" measurement are all free to change
- [x] `review-cycle/SKILL.md` not edited by the round — `git diff da9fb09..HEAD --stat` lists 7 files and that is not one of them
- [x] Suite, ruff, mypy green at the card's own commit

**The hardening was attacked directly.** `TERMINATION_ELEMENT_KEYWORDS` is asserted as a bijection
against the section's `### <digit>.` headings. Measured, in-process, one mutation at a time:

| Mutation | Result |
|---|---|
| tuple emptied `()` | **red** |
| one keyword trimmed | **red** |
| an unmatched keyword added | **red** |
| a keyword loosened to `"the"` (matches several headings) | **red** |
| `### 3. Round bound` deleted from the skill | **red** |
| a sixth numbered element added to the skill | **red** |
| the operator-gate list emptied, heading kept | **red** |
| `"the harness is the invoker"` reworded | **red** |
| all five keywords renamed but still mapping 1:1 | green — a legitimate rename, not a defang |
| every numbered element's **body** emptied, headings kept | green — see `IV-04` |

The vacuous shape the integrator caught mid-round is genuinely closed: this is the first constant in
the round's additions that is asserted against something derived from the artifact in both
directions, and it behaves like it.

**Tests:** Unit ✅ 1/1, falsifiable three ways. Integration ✅ skill-count and symlink contracts green.

**Edge cases:** ✅ Three probes over one assertion, as the card required. ✅ Shape, not word list —
the bijection is over heading *identity*, and the five keywords are structural (`open set`, `stall`,
`round bound`, `severity floor`, `why zero is not`). ✅ The `## Cycle plan format` fenced template
echoes two of the same bare headings later in the file; `section_body`'s `lines.index` takes the
first (real) occurrence, and the operator-gates heading carries a suffix the echo does not. I
verified the ordering in the file: real sections at `:109` and `:181`, template echoes at `:266` and
`:280`.

**Architecture:** ✅ Test-only, in the module that owns skill-contract assertions.

---

### IMPL-3 — The named-model rule is enforced against report content ⚠️

**Status:** The precedent is sound and the guard is not vacuous — but its row trigger is a bare
keyword, it fires on the round's own report, and the suite is red at HEAD because of it.

**DoD checklist:**
- [x] `grep -rn "Reasoning tier applied" tests/*.py` returns 5 matches, and `NamedModelInReportsTests` opens reports under `docs/impl-guides/`
- [x] Subject set derived from `tracked_markdown_records()`; no report path is a hardcoded *subject*. Printed at run time: **9 post-rule** and **8 pre-rule** reports at HEAD (8 / 8 at `2367f8e`, the state the implementer measured)
- [x] Pre-`cc3ca4d` exclusion is a derived ancestry test — moving `TIER_RULE_COMMIT` to `da9fb09` or to `HEAD` reddens the sweep (`IV-P7`, and in-process)
- [x] Skips cleanly with no Git work tree — measured by renaming `.git` in a clone: all three tests `skipped 'no Git work tree; cannot enumerate committed reports'`
- [x] The known-defective row is a recorded exception naming path, row label, reason and finding ref
- [x] A staleness assertion fires — emptying the dict, deleting the `reason` key, blanking it, or pointing `finding` at a missing file all redden (`IV-P6-at-2367f8e` plus four in-process mutations)
- [x] Revert probe recorded with `ran=N` and a byte-for-byte restore — reproduced independently
- [ ] **Full Python suite green — NOT MET.** `python3 -m unittest discover -s tests -t .` at `7bb8581` on a clean tree: `Ran 285 tests … FAILED (failures=2)`, both in this card's own test class. See `IV-01`

**The three claims the implementation report flagged as unread, tested:**

1. *The subject set.* Printed at run time, not read from the report. 9 post-rule reports carrying
   the field (7 compliant, 1 waived, 1 **new defect**), 8 pre-rule. 21 rows resolve an effort. The
   report's "8 post-rule (7 clean + 1 exception)" was true at `2367f8e` and stopped being true at
   `7bb8581`.
2. *Every constant it iterates.* `TIER_ROW_EXCEPTIONS` — load-bearing except its `row` value
   (`IV-03`). `TIER_RULE_COMMIT` — load-bearing. `POST_RULE_REPORT_FLOOR`,
   `POST_RULE_EFFORT_ROW_FLOOR`, `PRE_RULE_REPORT_FLOOR` — all three drop to `0` with the suite
   green, which is the documented cost of a floor and is recorded in `CLAUDE.md` as one of three
   known defang paths; **not** a new finding. The floors do earn their place: neutering
   `REPORT_ROLE_NAME`, `TIER_FIELD_BULLET` or `EFFORT_CLAIM` — the parser-collapse case they exist
   for — reddens all three tests.
3. *A row that names no model but that the assertion accepts.* Constructed and measured. A row
   reading `**the model this session runs on**, at the live **setting** the operator stated when
   asked: \`ultracode\`` — the exact defect verbatim, one word changed from "effort" to "setting" —
   is invisible: `rows_naming_no_model()` returns `[]`. See `IV-02`.

**Tests:** Unit ⚠️ 3/3 exist; 2 of 3 fail at HEAD. Integration ✅ `finding_guard.py check` ok against
both bases.

**Edge cases:**
- ✅ An explicit abstention passes — `…-1041.md` records its own effort as not stated and is in the compliant set.
- ✅ The quotation case was decided explicitly and written down in the module comment (a row that quotes another report's defective row is not itself defective), which is what the card asked for whichever way it went.
- ✅ The compliant post-rule reports are really passing, and the pre-rule set really would fail: 7 of 8 pre-rule reports name no model anywhere in the field. The sweep is not over an empty set.
- ✅ No file added under `docs/` by the card.

**Architecture:** ✅ Test-only, and the pattern is documented at its definition well enough for the
next content-level rule to copy it. The design is right; the row predicate is what is wrong.

---

### IMPL-4 — Round integration ⚠️

**Status:** The budget arithmetic is exactly right — re-derived independently, to the byte. The gate
block it certifies green was measured on a tree that its own commit then invalidated.

**DoD checklist:**
- [x] **All five family maxima re-derived with `invocation_bytes()` and compared to the fixture. Every figure matches to the byte**, and the family maximum skill matches in all five cases:

| Family | Max skill | My live measurement | Recorded in fixture | Δ | Ceiling | Headroom |
|---|---|---|---|---|---|---|
| review | `extended-code-review` | 55,684 B | 55,684 B | 0 | 56,000 | 316 B |
| delivery | `start-impl` | 74,115 B | 74,115 B | 0 | 78,000 | 3,885 B |
| experience | `conversion-review` | 110,564 B | 110,564 B | 0 | 117,000 | 6,436 B |
| design | `design-prototype` | 46,190 B | 46,190 B | 0 | 51,000 | 4,810 B |
| memory | `vault-review` | 57,531 B | 57,531 B | 0 | 59,000 | 1,469 B |

- [x] `review` confirmed unmoved and written down — 55,684 B, unchanged from the pre-round record; no card edits `references/review-lifecycle.md`; the ceiling gate correctly did not fire. `delivery`'s +474 B is exactly `references/runtime-execution.md`'s growth, which cross-checks `IMPL-1`'s own delta
- [ ] **Full gate block green, each result stated — NOT MET.** Re-run independently at `7bb8581`:

| Gate | My result | Report's claim |
|---|---|---|
| `unittest discover` | **285 run, FAILED (failures=2)** | 285 tests, OK |
| `coverage --include='references/finding_guard.py' --fail-under=82` | 93%, exit 0 | not recorded |
| `coverage --include='tools/*' --fail-under=47` | 83%, exit 0 | not recorded |
| `finding_guard.py check --base HEAD` | ok (117 findings, 120 cards, 5 open) | same |
| `finding_guard.py check --base da9fb09` | ok | same |
| `skill_payload_budget.py` | exit 0, one pre-existing exemption | same |
| `ruff format --check` | 103 files already formatted | same |
| `ruff check` | All checks passed | same |
| `mypy` | no issues in 4 source files | same |
| `shellcheck --severity=error` | clean | same |
| Node: audit policy | accepted 0 advisory paths, 0 approved exceptions | same |
| Node: `npm run test` | pass 89, fail 0 | same |
| Node: `npm run test:coverage` | receipt `status: passed`, 89 tests | same |
| Node: format + lint | Prettier clean, eslint clean | same |

- [x] `check` ok against `HEAD` **and** `da9fb09` — re-run, both ok; no committed artifact was rewritten
- [x] `## Probe results` carries one row per probe with a set difference and `ran=N`
- [x] `version.txt` and `CHANGELOG.md` untouched — `git diff --name-only da9fb09..HEAD` lists neither
- [x] The version bump is raised as a question and left unanswered
- [x] The `Reasoning tier applied` field names a model and an effort per workstream — all four workstream rows do. The field nonetheless trips the round's own guard on a fifth, non-workstream summary bullet; that is `IV-01`/`IV-02`, not a failure of this checkbox

**Tests:** Integration ⚠️ — the whole gate block runs, one gate is red.

**Edge cases:** ✅ No ceiling breached, none re-floored. ✅ Version bump asked, not taken. ✅ The
`IMPL-3` quotation case was decided rather than carried forward, so nothing was owed here.

**Notes:** The budget re-measurement is the strongest work in the round. The brief asked me to
attack it because no one else had read it; it survives an independent re-derivation exactly, with no
discrepancy in any of the eleven numbers.

---

## Holistic audit

### Consistency across cards — ⚠️

The three implementation cards share `tests/test_lightweight_contract.py` and were serialized by
file ownership as planned; no two agents ran concurrently and there is no merge damage. The
inconsistency is at a different level: `IMPL-3` shipped a guard that reads committed reports, and
`IMPL-4` then committed a report the guard rejects. Round 2 and Round 3 were correct in isolation
and wrong together, which is exactly what an integration card exists to catch.

### Regressions — ❌

`python3 -m unittest discover -s tests -t .` at `7bb8581`, clean tree: **285 run, 2 failures**. Both
are `NamedModelInReportsTests`. The pre-round base `da9fb09` runs 280/280 OK and `2367f8e` — the
round's own second commit, containing every line of test code — runs 285/285 OK, both verified in a
clean clone. The regression is introduced by the final commit `7bb8581`, and the only thing that
commit adds to the guard's input is the implementation report itself. No existing feature broke; the
new guard is doing exactly what it was built to do, to an artifact nobody re-measured after adding
it. This is `IV-01`.

### Missed aspects — ✅

`IV-02` and `IV-03` of `…-verify-report-20260804-1041.md` were excluded by the `medium` filter,
remain open and unplanned in `finding_guard.py open`, and were never proposed for rejection — no
silent drop. No `## Finding decisions` row was owed or written. The guide's `## Boundary` held on all
three counts: `references/review-lifecycle.md` untouched, `version.txt`/`CHANGELOG.md` untouched, no
effort vocabulary added anywhere. Every card binds to an original source ref; nothing binds to a
merge row.

### Implementation cleanliness — ⚠️

No debug code, no commented-out blocks, no bare `TODO`s in the round's diff. Documentation is
unusually good — the new module comments are the reason an independent pass could attack the design
rather than reverse-engineer it. Two size observations, both already recorded as warnings by the
implementation report and neither carded here: `tests/test_lightweight_contract.py` is 91,927 B, up
from 63,404 B at `da9fb09` (+45% in one round), and nothing bounds a test module; `CLAUDE.md` is
now 29,741 B (the report's 27,834 B figure predates its own `## Gotchas` addition). I confirmed the
test-module measurement exactly and agree with the report's own judgment that both are a
two-occurrence warning rather than a finding, since no card in the guide owns either.

### Quality metrics — ✅

`references/finding_guard.py` 93% branch coverage (gate 82), `tools/*` 83% (gate 47) — both above
gate and unchanged in direction from the round's baseline; the round changed no Python outside
`tests/`. Node coverage receipt `status: passed`, 89 tests. No mutation harness is configured on the
Python side, which matches the report.

### Security & performance of new code — ✅

No inputs, endpoints, auth surfaces or queries. `paths_added_before()` makes exactly two `git` calls
regardless of corpus size, which is the right call — the rejected per-path alternative was measured
at ~120 ms per report against a corpus that grows every round. `git_output()` uses `check=False` and
returns `None` on failure, so an unknown commit degrades to a skip rather than an exception. The one
cost worth watching is that both `NamedModelInReportsTests` methods call `self.reports()`
independently, so the two-call Git derivation runs twice per suite; at 0.3 s for the class that is
not yet worth caching.

---

## Findings (sorted by severity)

| ID | Type | Severity | Source | Location | Problem | Recommendation |
|----|------|----------|--------|----------|---------|----------------|
| IV-01 | Regression | ❌ crit. | IMPL-3 + IMPL-4 | `tests/test_lightweight_contract.py`, `docs/impl-guides/merged-review-v1-impl-guide-20260804-1108-impl-report-20260804-1214.md:38` | **The suite is red on a clean tree at `HEAD`.** `Ran 285 tests … FAILED (failures=2)`: `test_every_post_rule_report_names_the_model_its_tier_resolved_to` and `test_the_recorded_exception_still_names_a_live_defect`. The round's own implementation report entered the guard's corpus when it was committed in `7bb8581`, and its `Reasoning tier applied` field's fifth bullet — *"No tier degraded, no card resolved off-table … The pre-launch session-wide-effort check is vacuous here by construction…"* — contains the word "effort" and names no model, so the guard reads it as a tier row that resolved an effort without naming a model. `da9fb09` is 280/280 OK and `2367f8e` is 285/285 OK, both verified in a clean clone; the final commit is what reddened it. The report's own gate row claims "285 tests, OK", measured before the report was staged. | Two legal repairs, and the choice is the operator's. **(a)** Narrow the row predicate so a bullet that resolves nothing is not read as a resolution — this also closes `IV-02` and needs no exception. **(b)** Add a `TIER_ROW_EXCEPTIONS` entry for `…-1214.md` naming that bullet, since the report is now committed and immutable. (a) is preferable: the bullet is not a defective tier row, it is a summary, and waiving it would record a defect that is not one. Do **not** edit the committed report. |
| IV-02 | Guard design | ⚠️ med. | IMPL-3 | `tests/test_lightweight_contract.py` — `EFFORT_CLAIM`, `rows_resolving_an_effort()` | **The "this row resolved an effort" test is a bare keyword match on the word "effort", and it is wrong in both directions.** False positive: any nested bullet mentioning the word is treated as a tier resolution — measured, it is what makes the suite red at HEAD, and `…-1017.md`'s equivalent summary bullet escaped only because it happens to say "combination" instead. False negative: a row reading `**the model this session runs on**, at the live **setting** the operator stated when asked: \`ultracode\`` — the exact defect the guard was built for, with one word changed — returns `rows_naming_no_model() == []` and passes. Constructed and measured in-process this session. The comment above the constant defends the choice as "the word the rule itself uses for the coordinate, never the row's layout", but a synonym is not layout. | Make the predicate about *resolution*, not vocabulary: a row is a tier row when it resolves a tier — e.g. it names a tier from the calibration table, or carries the `tier … →` resolution shape both templates use — and only then is the model half required. Keep the layout-independence the comment argues for by testing for a tier name rather than punctuation. Add the two constructed rows above as fixtures so the predicate is falsifiable in both directions. |
| IV-03 | Vacuous constant | ⚠️ med. | IMPL-3 | `tests/test_lightweight_contract.py` — `TIER_ROW_EXCEPTIONS`, `test_the_recorded_exception_still_names_a_live_defect` | **The waiver's `row` prefix is unconstrained, so one entry can silence a whole file while the staleness assertion stays green.** Measured as `IV-P8`: adding an entry with `"row": ""` for the currently-failing report heals both red tests and reddens nothing — verdict `green-control`, which here means the guard was defanged in silence. The entry's own comment claims *"`row` is the exempted row's leading label, so a second defect appearing in the same file is not absorbed by the entry"*; nothing enforces that. `reason` is asserted non-blank, `finding` is resolved against the filesystem, `row` is checked only with `startswith`, which `""` satisfies for every row. `CLAUDE.md`'s new gotcha lists three ways to defang this guard; this is an unlisted fourth, and unlike the other three no assertion sees it. | Assert the waiver's `row` the way `reason` is already asserted: non-blank, and a prefix of **exactly one** row of that report's field — not merely of some defective row. A uniqueness assertion over all rows, not just defective ones, also catches a prefix that grows ambiguous as a report gains rows. |
| IV-06 | Process gap | ⚠️ med. | holistic / IMPL-4 | `start-impl/SKILL.md`, `references/runtime-execution.md` | **A round that ships a guard over report content certified its gate block on a tree that did not yet contain its own report.** `tracked_markdown_records()` reads `git ls-files`, so a report becomes a subject the moment it is **staged** — `git add docs/impl-guides/…-1214.md && python3 -m unittest discover -s tests -t .` would have failed before the commit and the defect would have been free to fix, exactly as the module's own comment predicts ("the one moment the defect is still cheap to fix"). The gate block ran first, the report was written and committed afterwards, and nothing re-ran. The asymmetry the guard's design relies on — repairable while uncommitted, exception-only afterwards — is real, and this round landed on the wrong side of it. | State the ordering where integration is specified: with a content-level guard present, the integrator stages the round's own report and re-runs the suite **before** committing it. The generalization is one line: any gate whose input includes the round's own artifacts must be measured with those artifacts staged. |
| IV-04 | Unguarded text | 💡 low | IMPL-2 | `review-cycle/SKILL.md` `## Termination`, `tests/test_lightweight_contract.py` — `ReviewCycleTerminationContractTests` | **The termination guard pins heading presence and a keyword bijection, but no element's body.** Measured: emptying the body under every `### <digit>.` heading while keeping the headings leaves the assertion green. What deletes silently is the substance — `K = 2` and its provenance, the round bound of 5 and its cycle-wide scoping, the whole severity-floor table, and the 13-closed/7-emitted measurement that is the reason "until zero" is not the default. This is the same class the card closed, one level down: the heading survives, the contract under it does not. The card's DoD asked for headings, so this is a residual rather than a miss. | Pin one structural needle per element body — a number, a table, or a named artifact — chosen so an editorial rewrite passes and a deletion fails: e.g. the floor section contains a three-row table, element 5 cites a commit and two counts, elements 2 and 3 each state a default. Do not pin the values themselves, which legitimately change. |
| IV-05 | Brittle assertion | 💡 low | IMPL-1 | `tests/test_lightweight_contract.py` — `test_the_off_scale_effort_answer_is_named_and_never_folds_into_the_model` | **The assertion pins 437 of the addition's 470 bytes verbatim — 93%.** The card said to pin the branch's *distinguishing clause*, "not the whole paragraph"; four `assertIn` literals of 101, 55, 144 and 137 characters is the whole paragraph with the connective tissue removed. Any editorial rewording of the rule reddens the test, and the natural repair for a red test that is only a transcription mismatch is to loosen it — which is how a guard becomes vacuous later. | Reduce each of the four pins to the shortest fragment that no other sentence in the file could satisfy — the labels ("is not a resolution", "off-scale", "strongest available option", "never folded into the model half") rather than their full sentences. `IV-P1` must still match afterwards. |

## Expected effects

| Finding | Observable | Read how | Value at emission |
|---|---|---|---|
| `docs/impl-guides/merged-review-v1-impl-guide-20260804-1108-verify-report-20260804-1233.md#IV-01` | the full Python suite on a clean tree at `HEAD` | `python3 -m unittest discover -s tests -t .` | `Ran 285 tests … FAILED (failures=2)` — `test_every_post_rule_report_names_the_model_its_tier_resolved_to`, `test_the_recorded_exception_still_names_a_live_defect` |
| `docs/impl-guides/merged-review-v1-impl-guide-20260804-1108-verify-report-20260804-1233.md#IV-02` | whether `rows_naming_no_model()` flags a row that names a model only by description while avoiding the word "effort", and whether it spares a summary bullet that resolves nothing | feed both constructed rows through `tier_field_block()` → `tier_rows()` → `rows_naming_no_model()` (the two-row synthetic field in this session's transcript) | the defective row returns `[]` (missed) and the summary bullet is flagged (false positive) — wrong in both directions |
| `docs/impl-guides/merged-review-v1-impl-guide-20260804-1108-verify-report-20260804-1233.md#IV-03` | whether a `TIER_ROW_EXCEPTIONS` entry whose `row` is `""` is refused | re-run `IV-P8` (`python3 tools/probe_runner.py --spec iv-probe-blindspot.json`) | `green-control` — nothing reddens, and both currently-red tests heal |
| `docs/impl-guides/merged-review-v1-impl-guide-20260804-1108-verify-report-20260804-1233.md#IV-04` | whether emptying every numbered element's body in `review-cycle/SKILL.md` `## Termination`, headings kept, reddens `test_the_termination_contract_boundary_and_gate_list_are_guarded` | apply that mutation and run `python3 -m unittest tests.test_lightweight_contract.ReviewCycleTerminationContractTests` | green — 1 test, OK, with every element body emptied |
| `docs/impl-guides/merged-review-v1-impl-guide-20260804-1108-verify-report-20260804-1233.md#IV-05` | the number of bytes of `references/runtime-execution.md`'s 470 B off-scale addition pinned verbatim by the assertion | sum the string literals inside the test's four `assertIn` calls | 437 B of 470 — 93% |
| `docs/impl-guides/merged-review-v1-impl-guide-20260804-1108-verify-report-20260804-1233.md#IV-06` | whether the round's own report is in the guard's subject set when the integrator's gate block runs | `git add` the round's report, then `python3 -m unittest discover -s tests -t .` before committing | not in the set — the recorded gate row reads "285 tests, OK" and the same suite fails 2 once the report is staged |

## Recommendation

⚠️ **Requires fixes** — 6 findings, one of them a red suite on `main`. The round's substance is
sound: two cards verify outright, the budget arithmetic is exact, and the three green controls the
source finding recorded have all flipped to matches. What failed is the last mile — a guard that
reads committed artifacts was certified against a tree that did not yet contain the artifact the
round was about to commit.

Run `/impl-guide docs/impl-guides/merged-review-v1-impl-guide-20260804-1108-verify-report-20260804-1233.md`
to generate fix cards. `IV-01` and `IV-02` should be one card — narrowing the row predicate closes
both, and closing `IV-01` by waiver instead would record a defect that is not one.

## Suggested CLAUDE.md Updates

### Known Issues Updates
- **ADD:** the suite is red at `HEAD` (`7bb8581`) until `IV-01` is fixed — two failures in
  `NamedModelInReportsTests`, both caused by the round's own implementation report entering the
  corpus at commit time.

### Pattern Clarifications
- `## Gotchas`, the content-level-guard entry added this round: it lists three ways to defang the
  guard (lower a floor, empty the exception dict, move the boundary commit). Add the fourth, which
  is the one no assertion catches — widening a waiver's `row` prefix.

### New Patterns to Document
- **A gate whose input includes the round's own artifacts must be measured with those artifacts
  staged.** `git ls-files` sees a staged file; `git log --diff-filter=A` does not. That gap is the
  whole distance between "repairable" and "immutable, exception-only" for this repository's newest
  guard class, and this round fell into it on its first use.

## Suggested Memory Updates

- The operator's stop of the adversarial IMPL-3 pass was the right call on cost and the wrong call
  on coverage in one specific way worth remembering: the checks that pass got re-run by the
  integrator, but the one check only an independent reader performs — *does this round's own output
  satisfy the rule this round just wrote?* — is the one that found the critical defect. When a
  round's deliverable is a guard, the guard's first subject is the round itself.

## Next step

To generate a fix plan from these findings, run:
`/impl-guide docs/impl-guides/merged-review-v1-impl-guide-20260804-1108-verify-report-20260804-1233.md`

## Handoff
- Source: `docs/impl-guides/merged-review-v1-impl-guide-20260804-1108.md`, `docs/impl-guides/merged-review-v1-impl-guide-20260804-1108-impl-report-20260804-1214.md`
- Scope: `docs/impl-guides/merged-review-v1-impl-guide-20260804-1108.md#IMPL-1`, `docs/impl-guides/merged-review-v1-impl-guide-20260804-1108.md#IMPL-2`, `docs/impl-guides/merged-review-v1-impl-guide-20260804-1108.md#IMPL-3`, `docs/impl-guides/merged-review-v1-impl-guide-20260804-1108.md#IMPL-4`, IV-01, IV-02, IV-03, IV-04, IV-05, IV-06
- State: `partial`
- Evidence: `verified at 7bb8581 on a clean tree; python3 -m unittest discover -s tests -t . → Ran 285 tests, FAILED (failures=2); da9fb09 → 280/280 OK and 2367f8e → 285/285 OK, both in a clean clone; 10 independently re-specified probes through tools/probe_runner.py — 7 match, 2 kept mismatches whose predicted tests are already red at HEAD, 1 green control documenting a defang path; all five family maxima re-derived with invocation_bytes() and equal to the fixture to the byte; finding_guard.py check ok against HEAD and da9fb09; ruff, mypy, shellcheck, coverage gates and the whole Node block green`
- Next: `/impl-guide docs/impl-guides/merged-review-v1-impl-guide-20260804-1108-verify-report-20260804-1233.md`
