# Implementation Verification Report — addendum 3, the decision-row mechanism

## Verification moment
- **Date:** 2026-08-03 20:53:00
- **Branch:** `main`
- **Commit:** `215988a` — docs: independent verification of the 1740 and 1741 rounds [IV-01]
- **Impl guide:** `docs/impl-guides/code-review-report-v10-impl-guide-20260803-1455.md`
- **Implementation report:** `docs/impl-guides/code-review-report-v10-impl-guide-20260803-1430-impl-report-20260803-1531.md`
  (shared by four guides; read for IMPL-33..IMPL-35 only)
- **Source reports:** `docs/audits/operator-findings-20260803-1454.md` (OP-01)
- **Reviewer:** Claude (impl-verify skill)
- **Toolkit version:** 5.8.0

**Constraint on this round.** Two sibling verifications ran concurrently in the same working
directory, so this round modified no file in the repository. Every probe that needs a mutation is
specified under `## Probes specified for the integrator` rather than executed — the repository's own
rule that the probe belongs to whoever integrates the round. Everything else below was reproduced
independently in scratch repositories outside the tree, or read directly from committed artifacts.

## Dashboard

| Metric | Value |
|--------|-------|
| Total cards | 3 |
| ✅ Implemented | 3 (100%) |
| ⚠️ Partial | 0 |
| ❌ Not implemented | 0 |
| 🔀 Differently than plan | 0 |
| 🗑️ No longer needed | 0 |
| Total DoD points | 14 |
| DoD points met | 14 (100%) |
| Tests required | 2 (IMPL-33: unit + integration) |
| Tests existing | 2 (100%) |
| Tests passing | 232 / 232 |
| Branch coverage (changed files) | `references/finding_guard.py` 93% (floor 82%) |
| Mutation score (changed files) | N/A — no mutation tool configured; probes specified below |
| New findings (holistic audit) | 2 |

## Completion score: 100%

`(3 × 1.0 + 0 × 0.5) / (3 − 0) × 100 = 100%`

---

## Card verification

| Card | Outcome | Evidence |
|------|---------|----------|
| `docs/impl-guides/code-review-report-v10-impl-guide-20260803-1455.md#IMPL-33` | verified | `cc3ca4d`; all five refusals reproduced independently against the shipped guard in a scratch repo (bare ID, three empty fields, planned-finding conflict), happy path closes exactly one finding; old guard at `0a822e5` and current guard both derive `85 findings, 82 cards, 40 open` on the pre-change corpus |
| `docs/impl-guides/code-review-report-v10-impl-guide-20260803-1455.md#IMPL-34` | verified | `c48a064`; `impl-guide/SKILL.md:73-82` proposes and never decides, cites the shape without restating it; `open-threads/SKILL.md:32-33` still describes `open`'s output correctly; `tools/skill_payload_budget.py` green, `impl-guide` 17,835 B |
| `docs/impl-guides/code-review-report-v10-impl-guide-20260803-1455.md#IMPL-35` | verified | `c48a064`; independent differential on a `git archive c48a064 docs` copy — removing only `docs/audits/operator-decisions-20260803-1512.md` moves `open` 35 → 40 and the set difference is exactly `CR-27, CR-30, CR-35, CR-41, CR-43`, inventory unchanged at 85 |

---

## Per-card verification

### IMPL-33 — A finding the operator decided against can be closed ✅

**Status:** The contract section, the parser, the closure, and the refusals all exist and all fire;
the two-sidedness of the guard was proved directly rather than taken from the implementation report.

**DoD checklist:**
- [x] A well-formed decision row closes its finding, count drops by exactly one per row —
      `references/finding_guard.py:914-917` skips `analysis.decided` in `open_findings`;
      `:86-92` builds `decided` from active artifacts only. Scratch repo: two findings, one decision
      row → `finding guard: ok (2 findings, 0 cards, 1 open)`. Live differential under IMPL-35 shows
      five rows dropping exactly five refs.
- [x] Each malformed shape fails loudly with a message naming the row — **reproduced one by one
      against the shipped guard**, not read from the tests:
      - bare ID → `## Finding decisions: a bare ID collides across reports; name an exact path#ID ref in row: | CR-02 | rejected | op, 2026 | why | when |`
      - empty confirmed-by → `... docs/audits/review.md#CR-02 row has an empty confirmed by field`
      - empty reason → `... row has an empty reason field`
      - empty revisit-when → `... row has an empty revisit when field`
      - decision on planned work → `decision on docs/audits/review.md#CR-02 conflicts with docs/impl-guides/guide.md#IMPL-01; a rejection closes only work no active guide plans`
      Each refusal also records no decision (`continue` before `artifact.decisions.append`), so a
      refusal never doubles as a closure.
- [x] The guard is two-sided rather than trusting the happy path — established by the positive
      direction above (every refusal fires on the shipped code against fixtures written here) plus a
      line-by-line trace of the test suite's inversion. 11 of the 12 decision test methods assert an
      error message or an exact `open` set that a dead parser cannot produce; the twelfth
      (`test_a_quoted_decision_row_closes_nothing`) asserts absence and inverts under the fence
      mutation instead. Both probes are specified below; the constraint on this round forbade
      running them.
- [x] Fixtures built in a scratch repository, never against this repository's `docs/` — every
      decision test in `tests/test_finding_guard.py:1834-2112` opens a
      `tempfile.TemporaryDirectory()` and writes `DECIDABLE_SOURCE` / `ONE_DECISION` /
      `TWO_DECISIONS` / `QUOTED_DECISION` into it. No decision test reads the live corpus.
- [x] `check` on the live tree derives the same counts as before the change — verified by
      differential rather than by assertion: `git archive 0a822e5 docs references/finding_guard.py`
      into scratch, then the **old** guard and the **current** guard both print
      `finding guard: ok (85 findings, 82 cards, 40 open)` on the same pre-change corpus.
- [x] Full Python gates green — 232 tests OK; `ruff format --check` 100 files formatted;
      `ruff check` passed; `mypy` clean; `finding_guard.py` branch coverage 93% against the 82% floor.

**Tests:**
- Unit (scratch-repo fixtures, happy path and each refusal): ✅ 12 methods, 14 assertions, all passing.
- Integration (live-corpus derivation identical before and after): ✅ reproduced independently above.

**Edge cases:**
- ✅ Fenced decision row creates no state — `parse_artifact:499` feeds `_visible_lines(...)` to
  `_parse_decisions`, and `test_a_quoted_decision_row_closes_nothing` pins it.
- ✅ Two rows for the same finding in one artifact — `references/finding_guard.py:380-384`,
  `duplicate decision rows: …`.
- ✅ Decision naming a finding that does not exist — `:635-639`, `missing decided finding …`.
- ✅ One decision per row; a grouped ref `#{CR-02,CR-03}` is refused (`:349-354`).
- ✅ Vocabulary held at one word — `DECISION_WORDS = {"rejected"}`; `deferred` is refused by name.

**Architecture:** ✅ Contract in `references/review-lifecycle.md:74-103`, parser and derivation in
`references/finding_guard.py`, tests in `tests/test_finding_guard.py` — exactly the card's scope, no
registry, event log, or sidecar added. The parser follows `_silent_downgrades`' pattern: a docstring
that reasons about what it deliberately does not accept.

**Notes:** the parser's docstring earns its length — it states why a bare ID is refused rather than
ignored, why one ref per row, and why `Revisit when` is checked for presence only. That last carve-out
is also written into the contract. The neighbouring `Confirmed by` rule got no such carve-out, which
is `IV-02`.

---

### IMPL-34 — impl-guide proposes rejections; only the operator writes them ✅

**Status:** Triage now ends in a proposal; the confirmation is written as a precondition an executing
agent cannot read as optional; `open-threads` needed no change and its own wording still holds.

**DoD checklist:**
- [x] `impl-guide` cannot emit a rejection without the operator's confirmation —
      `impl-guide/SKILL.md:73-82`: "**Triage each finding … a card, or a proposed rejection — never
      silent prose.**", "`impl-guide` never writes a `## Finding decisions` row itself", "only for
      what the operator explicitly confirms right here", and the closing clause that removes the
      escape: "An unconfirmed proposal gets no row and no card: it stays open and the guide reports
      it as open, same as a finding nobody triaged." Step 3 (`:97`) reinforces it by scoping cards to
      "each finding that is not a confirmed rejection".
- [x] The decision-report shape is named once and cited, not restated — the SKILL says "in the shape
      `references/review-lifecycle.md` already defines and this file does not restate". Grep confirms
      `impl-guide/SKILL.md` carries no column list, no field names, and no example row.
- [x] `open-threads` verified against a tree containing a rejected finding, behaviour stated —
      reproduced here, not taken on trust: on the `c48a064` docs copy (which contains the five
      rejections) `open` lists 35 of 85, and `open-threads/SKILL.md:32-33` still describes its input
      accurately ("Its output is the complete unresolved set: `unplanned`, `not attempted`, `not
      verified`, or `verification open`"). A decided finding is not an unresolved one, so no wording
      in that skill contradicts the mechanism and no edit was owed.
- [x] Payload budget green; the delivery family stays under its context ceiling —
      `python3 tools/skill_payload_budget.py` ok (`impl-guide` 17,835 B, largest `design-prototype`
      39,579 B under its recorded exemption); the per-invocation family ceiling test in
      `tests/test_skill_behaviour.py` is part of the 232 passing.

**Tests:** none required by the card. ⚠️ Note, not a finding: no test pins the operator-confirmation
instruction itself, so a future edit could silently soften it. `tests/test_lightweight_contract.py`
sweeps the delivery skills for lifecycle structure but not for this sentence. The card asked for
wording, not for a guard, so the DoD is met as written.

**Architecture:** ✅ Both files in scope; `open-threads/SKILL.md` deliberately unchanged.

**Notes:** the sentence "never writes a `## Finding decisions` row itself — write one … only for what
the operator explicitly confirms" reads as self-contradictory on first pass; the intended meaning
("never on its own authority") only resolves from the following clause. It is unambiguous by the end
of the bullet, so this is an editorial observation, not a finding.

---

### IMPL-35 — Record the five confirmed rejections from the v10 triage ✅

**Status:** Exactly the five findings the 1430 guide rejected are closed, each with all five cells,
proved by set difference rather than by count.

**DoD checklist:**
- [x] `open` no longer lists the confirmed refs and the count drops by exactly the number confirmed —
      independent differential on a `git archive c48a064 docs` copy: with
      `docs/audits/operator-decisions-20260803-1512.md` present `open findings: 35 / 85`; with only
      that file deleted `open findings: 40 / 85`; `comm -23` of the two ref lists is exactly
      `docs/audits/code-review-report-v10.md#{CR-27,CR-30,CR-35,CR-41,CR-43}` and nothing else. The
      inventory stays 85 — a rejection closes a finding, it does not delete one.
- [x] Every row carries all four mandatory fields and an exact `path#ID` — all five rows in
      `docs/audits/operator-decisions-20260803-1512.md:16-20` carry a backticked
      `docs/audits/code-review-report-v10.md#CR-nn`, `rejected`, `Mateusz Koślacz, 2026-08-03`, a
      reason, and a `Revisit when` fact. Live derivation: `analyze()` reports 0 errors and
      `decided` = exactly those five refs.
- [x] Nothing outside the operator's confirmed list is closed — cross-checked against the source:
      `docs/impl-guides/code-review-report-v10-impl-guide-20260803-1430.md` marks **rejected** on
      exactly five rows (`:45,48,53,59,61` — CR-27, CR-30, CR-35, CR-41, CR-43), and the decision
      report closes exactly those. Each `Revisit when` is derived from that guide's own reasoning:
      CR-27 and CR-30 quote the triggers the guide states explicitly; CR-35, CR-41 and CR-43 derive
      theirs from the stated reasoning (automated provisioning path, a third occurrence, the file
      starting to cost) rather than inventing one, exactly as the card required.
- [x] `check` ok and the report carries a complete Handoff — `analyze()` on the live tree: 0 errors;
      Handoff carries all five fields and Scope groups the five decided refs, which
      `_validate_scope`'s decisions role checks against the parsed rows.

**Tests:** none required by the card; the differential above is the evidence.

**Edge cases:**
- ✅ Partial confirmation — not exercised; the operator confirmed the whole list.
- ⚠️ "Blocked without a confirmation on record" — the card's hard gate. The confirmation exists as
  the `Confirmed by` cell and as the operator challenge recorded in
  `docs/audits/operator-findings-20260803-1454.md:5-8`, written while reading the very triage table
  that holds these five ("if they are not worth doing, they have to be closed as rejected"). That is
  a real record and the card ran legitimately. What it is **not** is a reference an auditor can
  resolve from the row alone — see `IV-02`.

**Architecture:** ✅ One new file under `docs/audits/`, nothing else touched.

---

## Holistic audit

### Consistency across cards — ✅
The three cards are one mechanism in dependency order and they agree: the contract defines the row,
the guard enforces it, the skill proposes it, the report uses it. Downstream artifacts written after
this round already reason in the new vocabulary correctly — the 1740 guide (`:80`) explicitly
distinguishes a finding that is *not* closed by a decision row, and the 1741 guide (`:14`) records
that nothing in its round qualified for rejection, so no decision report belongs to it. The
mechanism is being used as intended by rounds that did not build it.

### Regressions — ✅
232/232 Python tests pass. `ruff format --check`, `ruff check`, and `mypy` are clean. The old guard
at `0a822e5` and the current guard produce byte-identical derivations on the pre-change corpus
(`85 findings, 82 cards, 40 open`), so the parser added a closure path without perturbing anything
that existed. No card here downgrades a card an earlier committed report marked `verified`.

### Missed aspects — ⚠️
Two rules the source finding OP-01 asked for are stated in the contract but not enforced by the
checker, while the contract claims blanket enforcement: the `docs/audits/` location of a decision
table (`IV-01`) and the attribution content of `Confirmed by` (`IV-02`). Both are gaps between the
contract text and the checker, not gaps against any card's DoD — every DoD bullet in all three cards
is met.

### Implementation cleanliness — ✅
No debug code, no commented-out blocks, no TODOs added. CLAUDE.md carries the closure rule under
Current state; CHANGELOG records it. The decision report's version line reads `v5.6.0`, matching the
version in force when the round's artifacts were written, consistent with its sibling guides.

### Quality metrics — ✅
`references/finding_guard.py` branch coverage 93% against the 82% floor (measured this round with
`COVERAGE_FILE` outside the repository so no sibling agent's run was disturbed). No mutation tool is
configured; the hand-built probes that substitute for one are specified below rather than executed.

### Security & performance of new code — ✅
The parser is a linear scan over already-read lines with no new I/O, no subprocess, no unbounded
loop, and no regex backtracking risk (`_cells` splits, it does not match). It adds one `set` lookup
per finding in `open_findings`. The decision path cannot widen what the guard reads: `_discover`
still scans only `docs/audits/` and `docs/impl-guides/`.

---

## Findings (sorted by severity)

| ID | Type | Severity | Source | Location | Problem | Recommendation |
|----|------|----------|--------|----------|---------|----------------|
| IV-01 | Contract/checker gap | ⚠️ med. | IMPL-33 | `references/review-lifecycle.md:76-78,101-103`; `references/finding_guard.py:310-384` | The contract says decision rows "live under exactly this heading in a report under `docs/audits/`" and then that "The checker enforces every rule above", but `_parse_decisions` runs on every scanned artifact. A `## Finding decisions` table placed in a guide under `docs/impl-guides/` closes the finding and `check` exits 0 — measured. The separate operator decision report, the one artifact that makes a non-verification closure independently attributable, is therefore optional in practice while reading as mandatory; a skill already writing a guide can close findings in the same file it plans in. | Refuse a `## Finding decisions` section in an artifact outside `docs/audits/`, naming the path, the same way a bare ID is refused rather than ignored. Derive the regression test from the rule: a decision table in `docs/impl-guides/guide.md` must error, and the identical table under `docs/audits/` must still close. |
| IV-02 | Unenforced stated rule | ⚠️ med. | IMPL-33 (observed in IMPL-35) | `references/review-lifecycle.md:91-95`; `docs/audits/operator-decisions-20260803-1512.md:16-20` | The contract requires `Confirmed by` to name "the operator **and the conversation**", and the checker enforces only that the cell is non-empty. Unlike the neighbouring `Revisit when` rule, which carries an explicit "No checker separates them, so that rule is yours" carve-out, this one carries none, so a reader comparing the two bullets concludes it is checked. It is not met anywhere it is used: the contract's own worked row reads `operator, session 2026-08-03` and all five production rows read `Mateusz Koślacz, 2026-08-03` — a date shared by at least nine same-day artifacts in this repository, which resolves to no conversation. The only closure outside independent verification therefore has no resolvable authorization trail. | Pick one and make the example demonstrate it: either require the cell to carry an exact artifact ref that records the confirmation (here, `docs/audits/operator-findings-20260803-1454.md`, which holds the operator's challenge verbatim) and check for a resolvable ref, or give the rule the same explicit "that rule is yours" carve-out `Revisit when` has, so no reader mistakes it for enforced. |

## Expected effects

| Finding | Observable | Read how | Value at emission |
|---|---|---|---|
| `docs/impl-guides/code-review-report-v10-impl-guide-20260803-1455-verify-report-20260803-2053.md#IV-01` | exit code of `finding_guard.py check` on a scratch tree whose decision table sits in `docs/impl-guides/guide.md` instead of `docs/audits/` | build the two-file fixture (a `docs/audits/review.md` emitting `CR-01`/`CR-02` with a five-field Handoff, and a `docs/impl-guides/guide.md` whose only lifecycle table is a well-formed `## Finding decisions` row for `docs/audits/review.md#CR-02`), then run `python3 references/finding_guard.py check --root <scratch>` and `… open --root <scratch>` | exit 0, `finding guard: ok (2 findings, 0 cards, 1 open)` — the misplaced table closed `CR-02` |
| `docs/impl-guides/code-review-report-v10-impl-guide-20260803-1455-verify-report-20260803-2053.md#IV-02` | committed `Confirmed by` cells that resolve to an artifact recording the confirmation, out of all committed decision rows | read the third data column of every decision row in `docs/audits/operator-decisions-*.md`, plus the worked row in `references/review-lifecycle.md:84`, and count the cells naming a resolvable artifact | 0 of 5 production rows (all `Mateusz Koślacz, 2026-08-03`); the contract's own example row is `operator, session 2026-08-03` — also 0 |

## Probes specified for the integrator

Three probes belong to this round and were **not** run here, because two sibling verifications shared
this working directory. Run them serially, in this order, on a clean tree; revert each before the
next. The predicted reddened set is the assertion — a probe that reddens less than predicted is
itself the finding.

### Probe A — IMPL-33, the parser revert (DoD bullet 3)

- **File:** `references/finding_guard.py`
- **Edit:** in `_parse_decisions` (starts line 310), delete the body — lines 334-384, from
  `for line in _section(lines, "## Finding decisions"):` to the closing `artifact.errors.append(...)`
  of the duplicate check — and leave `return None` in its place. Keep the signature and the docstring.
- **Command:** `python3 -m unittest discover -s tests -t . 2>&1 | tail -40`
- **Predicted result:** `Ran 232 tests`, `FAILED (failures=13)` — 11 distinct test methods, all in
  `tests/test_finding_guard.py`, one of them contributing 3 subTest records:
  1. `test_each_confirmed_rejection_closes_exactly_one_finding` (open set becomes 3 rows, not 1)
  2. `test_rejects_a_bare_id_in_a_decision_row`
  3. `test_rejects_a_decision_row_missing_an_attributed_field` — **3 subTest records**
     (`confirmed by`, `reason`, `revisit when`)
  4. `test_rejects_a_decision_row_with_fewer_than_five_cells`
  5. `test_a_rejection_is_only_valid_for_work_no_guide_plans`
  6. `test_rejects_a_decision_naming_a_finding_no_report_emits`
  7. `test_rejects_duplicate_decision_rows_for_one_finding`
  8. `test_rejects_a_decision_word_outside_the_one_word_vocabulary`
  9. `test_rejects_two_findings_sharing_one_decision_row`
  10. `test_rejects_new_decision_rows_without_handoff`
  11. `test_a_decision_report_scope_lists_every_decided_ref` (expected side collapses to `[]`)
- **Predicted NOT to redden:** `test_a_quoted_decision_row_closes_nothing`. It asserts absence, and a
  dead parser also produces absence. That is not a vacuous test — it is guarding the fence rule, which
  is Probe B's mutation. Do not "fix" it by strengthening it against this probe.

### Probe B — IMPL-33, the fence rule for the decision section (edge case 1)

- **File:** `references/finding_guard.py`
- **Edit:** line 504, change `_parse_decisions(lines, artifact)` to
  `_parse_decisions(content.splitlines(), artifact)` — scoped to this section, so the blast radius
  isolates it from the other fence-dependent tests.
- **Command:** `python3 -m unittest discover -s tests -t . 2>&1 | tail -20`
- **Predicted result:** `Ran 232 tests`, `FAILED (failures=1)` — exactly
  `test_a_quoted_decision_row_closes_nothing`, on its first assertion (`analysis.errors == []` gains a
  Handoff Scope error, because `QUOTED_DECISION`'s Scope reads `quotation fixture` while the now-parsed
  row expects `docs/audits/review.md#CR-02`).
- **Why nothing else reddens:** no artifact under `docs/audits/` or `docs/impl-guides/` carries a
  fenced line equal to `## Finding decisions`; the only fenced worked example lives in
  `references/review-lifecycle.md:81`, which `_discover` does not scan. Verified by grep across
  `docs/`, `references/`, and the root Markdown files.

### Probe C — IV-01, the location rule

- **Reproduce first (no repository file touched):** in a scratch directory write
  `docs/audits/review.md` (findings `CR-01`, `CR-02`, five-field Handoff, Scope `CR-01, CR-02`) and
  `docs/impl-guides/guide.md` containing **only** a `## Finding decisions` table with one well-formed
  row for `docs/audits/review.md#CR-02` plus a five-field Handoff whose Scope is that same exact ref.
  `python3 references/finding_guard.py check --root <scratch>` prints
  `finding guard: ok (2 findings, 0 cards, 1 open)` and exits 0 today.
- **After the fix:** the same fixture must exit 1 with a message naming
  `docs/impl-guides/guide.md`, and the identical decision table moved to `docs/audits/decisions.md`
  must still exit 0 and still close `CR-02`. Both halves in one test — the second half is what keeps
  the new rule from being satisfied by refusing everything.

---

## Recommendation

⚠️ **Requires fixes** — all three cards are verified and the mechanism works, but 2 findings separate
what the contract claims the checker enforces from what it enforces. Neither blocks the round.
Run `/impl-guide docs/impl-guides/code-review-report-v10-impl-guide-20260803-1455-verify-report-20260803-2053.md`
to turn them into cards, or fold them into the next round's guide.

The specific question this verification existed to answer: **the decision mechanism is no longer
self-attested.** Every refusal fires against the shipped guard on fixtures written here, the happy
path closes exactly one finding per row, the five production closures were reproduced by set
difference on an independent copy of the tree, and the parser demonstrably perturbs no pre-existing
derivation. What remains unattested is not the machinery but the human half of it — who confirmed,
and where that is recorded (`IV-02`) — plus the one structural rule the contract states and the
checker skips (`IV-01`).

## Suggested CLAUDE.md Updates

### Known Issues Updates
- ADD: a `## Finding decisions` table is parsed in **every** scanned artifact, not only in a report
  under `docs/audits/` — the contract's location sentence is currently unenforced (`IV-01`).

### Pattern Clarifications
- Current state, decision-row entry: the sentence "`references/review-lifecycle.md` owns the
  contract; a skill proposes rejections and never writes one itself" is accurate about intent but
  describes a rule no checker can see. Worth marking as procedure, the way `Revisit when` already is.

## Next step

To generate a fix plan from these findings, run:
`/impl-guide docs/impl-guides/code-review-report-v10-impl-guide-20260803-1455-verify-report-20260803-2053.md`

## Integrator probe execution

Executed by the integrating session (not by this report's author), serially against the full
232-test suite at `215988a`, each file restored and `git status`-verified between probes. Every
prediction below was written before execution and every one matched.

| Probe | Predicted | Measured | Match |
|---|---|---|---|
| A — gut `_parse_decisions` to `return None` | 13 failures across 11 named methods, and **not** `test_a_quoted_decision_row_closes_nothing` | `failures=13` / 232 across exactly those 11 methods; the fence test stayed green | ✅ exact |
| B — feed `_parse_decisions` unstripped `content.splitlines()` | 1 failure: `test_a_quoted_decision_row_closes_nothing` | `failures=1` / 232, exactly that test | ✅ exact |
| C — decision table under `docs/impl-guides/` (IV-01) | closes the finding and exits 0 | `ok (2 findings, 0 cards, 1 open)`, exit 0; `CR-02` closed. The identical file moved to `docs/audits/` behaves identically — same count, same exit, same closure | ✅ IV-01 **confirmed** |

Probes A and B together settle IMPL-33's guard: it fails when gutted and it fails when the fence
rule is broken, and the two blast radii are disjoint, so neither test is standing in for the other.

Probe C settles IV-01. `references/review-lifecycle.md:77-78` says decision rows live "in a report
under `docs/audits/`"; the checker's behaviour is identical in both locations, so the location is
authored convention, not an enforced rule.

## Handoff
- Source: `docs/impl-guides/code-review-report-v10-impl-guide-20260803-1455.md`, `docs/impl-guides/code-review-report-v10-impl-guide-20260803-1430-impl-report-20260803-1531.md`
- Scope: `docs/impl-guides/code-review-report-v10-impl-guide-20260803-1455.md#IMPL-33`, `docs/impl-guides/code-review-report-v10-impl-guide-20260803-1455.md#IMPL-34`, `docs/impl-guides/code-review-report-v10-impl-guide-20260803-1455.md#IMPL-35`, IV-01, IV-02
- State: `verified`
- Evidence: `215988a`; 232/232 Python, ruff format/check and mypy clean, `finding_guard.py` branch coverage 93% against floor 82; five refusals reproduced independently in scratch repos; `open` differential on a `git archive c48a064 docs` copy moves 35 → 40 on removing the decision report alone, set difference exactly `CR-27, CR-30, CR-35, CR-41, CR-43`; old guard at `0a822e5` and current guard both derive `85 findings, 82 cards, 40 open` on the pre-change corpus
- Next: `/impl-guide docs/impl-guides/code-review-report-v10-impl-guide-20260803-1455-verify-report-20260803-2053.md`
