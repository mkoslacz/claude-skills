# Implementation Guide — addendum 3: closing a finding the operator decided against

**Source report:** `docs/audits/operator-findings-20260803-1454.md` (OP-01)
**Extends:** `docs/impl-guides/code-review-report-v10-impl-guide-20260803-1430.md`,
`docs/impl-guides/code-review-report-v10-impl-guide-20260803-1441.md`,
`docs/impl-guides/code-review-report-v10-impl-guide-20260803-1449.md`
**Generated:** 2026-08-03 14:55
**Severity filter:** `low`
**Toolkit version:** 5.6.0
**Base commit:** `9a73b83`

## Why a third addendum

The 1430 guide rejected five lows with written reasons and no way to record them as anything but
prose. That guide is committed and immutable, and the mechanism does not exist yet, so the work
lands here. Three cards: the contract and its guard, the skill that emits decisions, and the
application to the five findings that produced the finding in the first place.

**IMPL-35 is gated on the operator's explicit confirmation** and is `blocked` without it. That is
the mechanism working, not a planning defect — the whole point of the finding is that no skill may
close a finding on its own.

---

## Workstream R — The decision row and its guard

### IMPL-33: A finding the operator decided against can be closed

**Source:** `docs/audits/operator-findings-20260803-1454.md#OP-01`
**Severity/Priority:** ⚠️ medium
**Workstream:** R — Decision closure
**Reasoning tier:** high

#### Context
The lifecycle guarantees nothing disappears silently and offers no way to make something disappear
loudly. Implementation outcomes are `implemented/failed/skipped/blocked`
(`references/finding_guard.py:308`), verification outcomes `verified/partial/failed/not
checked/blocked` (`:314`), only `verified` closes, and `open` derives three states (`:629-659`) —
none of which is "decided against". So a rejected finding is indistinguishable from an unexamined
one, and the cheapest way to clear a finding you judged not worth doing is to do it.

The shape to copy already exists in this repository: `npm-audit-policy.json`'s reviewed exception,
with seven checker-enforced fields including owner, reason and review date. Its lesson applies here
too — an exception is safe exactly to the degree that its fields are mandatory and attributed.

#### What to do
1. Add a `## Finding decisions` table to the lifecycle contract in
   `references/review-lifecycle.md`. Row fields: the exact `path#ID` ref, the decision word
   `rejected`, who confirmed it, the reason, and `Revisit when` — the **fact** that reopens it, not
   a date. State that `rejected` is the only non-verification closure, that it requires explicit
   operator confirmation recorded in the row, and that reversal follows the existing immutability
   rule (a new finding identity in a later report, never an edit).
2. Teach `finding_guard.py` to parse the section, and to reject:
   - a bare ID in the first cell — IDs collide across reports, the same reasoning as `CR-32`;
   - any row with an empty confirmed-by, reason, or revisit-when field;
   - a decision naming a finding an active guide already plans. A rejection is for unplanned work;
     letting it override a live card would turn it into a silent way to drop planned work, which is
     the exact failure the lifecycle exists to prevent. Decide and document what the guard does when
     it sees one — an error is the safe default.
3. A confirmed decision closes the finding: `open` stops listing it.
4. Keep the vocabulary at exactly one word. Do not add `duplicate`, `obsolete`, `deferred` or a
   severity-based auto-close; each would need its own measured failure.

Follow the pattern in: `_silent_downgrades` — a narrow rule with a docstring that reasons about what
it deliberately does **not** accept and why.

#### Scope
- Files: `references/review-lifecycle.md`, `references/finding_guard.py`,
  `tests/test_finding_guard.py`

#### Definition of Done
- [ ] A well-formed decision row closes its finding — `open` no longer lists it, and the count drops
      by exactly one per row
- [ ] Each malformed shape fails loudly with a message naming the row: bare ID, each of the three
      empty fields, and a decision on a planned finding
- [ ] Reverting the parser leaves the five malformed cases undetected — verify the guard is
      two-sided rather than trusting that the happy path works
- [ ] The regression tests are derived from the rule, not from the corpus that happens to be correct
      today: build fixtures in a scratch repository, never assert against this repository's own
      `docs/`
- [ ] `check --root . --base HEAD` on the live tree derives the same counts as before the change
- [ ] Full Python gates green

#### Edge cases
- A decision row inside a fenced block creates no state — the existing fence rule must keep holding
  for this section too, and a test should say so.
- Two decision rows for the same finding in one artifact: duplicate, and an error, like every other
  duplicate row in this module.
- A decision naming a finding that does not exist: dangling ref, and an error, like every other
  dangling ref.

#### Test scenarios
- **Unit:** scratch-repo fixtures for the happy path and each refusal.
- **Integration:** live-corpus derivation identical before and after.

#### Dependencies
- Blocked by: `docs/impl-guides/code-review-report-v10-impl-guide-20260803-1430.md#IMPL-16` (same
  files, earlier round)
- Blocks: IMPL-34, IMPL-35

---

## Workstream S — The skill that proposes, and the operator who confirms

### IMPL-34: impl-guide proposes rejections; only the operator writes them

**Source:** `docs/audits/operator-findings-20260803-1454.md#OP-01`
**Severity/Priority:** ⚠️ medium
**Workstream:** S — Decision emission
**Reasoning tier:** standard

#### Context
`impl-guide`'s triage currently writes rejections into the guide's prose, where they create no state
and are lost to every derivation. With `IMPL-33`'s row available, triage should end in a recorded
decision — but never one the skill made on its own.

#### What to do
1. In `impl-guide/SKILL.md`'s triage step: rejections are **proposed** to the operator with their
   reasons and revisit triggers, and decision rows are written only for what the operator confirms
   in that conversation. An unconfirmed rejection stays open and is reported as such.
2. The rows go into an operator decision report under `docs/audits/`, with a complete Handoff, and
   the guide cites it. The guide's own prose triage table stays — it is the reasoning; the decision
   row is the state.
3. Check `open-threads`: its snapshot derives from `open`, so a closed finding should drop out
   automatically. Confirm that and state it; if the skill carries its own wording about what is
   open, make it agree.

#### Scope
- Files: `impl-guide/SKILL.md`, `open-threads/SKILL.md`

#### Definition of Done
- [ ] `impl-guide` cannot emit a rejection without the operator's confirmation — the instruction
      says so in a way an executing agent cannot read as optional
- [ ] The decision-report shape is named once and cited, not restated
- [ ] `open-threads` is verified against a tree containing a rejected finding, and its behaviour is
      stated
- [ ] Payload budget green; the delivery family stays under its context ceiling

#### Edge cases
- A severity filter is not a rejection. Rows below the filter stay open and unproposed; conflating
  the two would let a filter silently close work.

#### Dependencies
- Blocked by: IMPL-33
- Blocks: nothing

---

### IMPL-35: Record the five confirmed rejections from the v10 triage

**Source:** `docs/audits/operator-findings-20260803-1454.md#OP-01`
**Severity/Priority:** 💡 low
**Workstream:** S — Decision emission
**Reasoning tier:** standard

#### Context
The 1430 guide rejected `CR-27`, `CR-30`, `CR-35`, `CR-41` and `CR-43` with reasons and, for two of
them, explicit reopening triggers. They are the measured failure that produced this mechanism, so
they are its first users.

#### What to do
1. Write one operator decision report under `docs/audits/` carrying a `## Finding decisions` row for
   **exactly** the findings the operator confirmed, no more.
2. Each row takes its reason from the 1430 guide's Triage decisions table and its `Revisit when`
   from the same reasoning — two of the five already state their trigger explicitly (`CR-27`: a
   third-party action enters the workflow or the token gains a write scope; `CR-30`: an untrusted
   party can supply the corpus). Derive the other three's triggers from their reasoning rather than
   inventing one.
3. Record the operator's confirmation verbatim — who and when — in the row's confirmed-by field.

#### Scope
- New files: one `docs/audits/operator-decisions-YYYYMMDD-HHMM.md`

#### Definition of Done
- [ ] `finding_guard.py open --root .` no longer lists the confirmed refs, and the open count drops
      by exactly the number confirmed
- [ ] Every row carries all four mandatory fields and an exact `path#ID`
- [ ] Nothing outside the operator's confirmed list is closed — cross-check the list against the
      report before saving
- [ ] `check --root . --base HEAD` ok, and the report carries a complete Handoff

#### Edge cases
- If the operator confirms only part of the list, the rest stay open and the impl report says which
  and why. Do not round up.
- **If no confirmation is on record when this card runs, the card is `blocked`, not skipped** — and
  the implementation report says so. Inventing a confirmation would defeat the entire mechanism.

#### Dependencies
- Blocked by: IMPL-33, and the operator's confirmed list
- Blocks: nothing

---

## New Patterns This Guide Introduces

| Pattern | Created by | Location | Used by |
|---------|-----------|----------|---------|
| `## Finding decisions` row — operator-confirmed closure | IMPL-33 | `references/review-lifecycle.md`, `references/finding_guard.py` | IMPL-34, IMPL-35, every future triage |

---

## Execution plan

Two new agents, no new rounds.

### Folded into Round 3 (`high`)

- **Agent 18 — Workstream R: Decision closure** — IMPL-33 — files:
  `references/review-lifecycle.md`, `references/finding_guard.py`, `tests/test_finding_guard.py` —
  complexity: M — reasoning: high

No other Round-3 agent owns those files. Agent 5 (Round 2) and Agent 16 (Round 4) also touch the
guard modules, and the round order already sequences them correctly.

### Folded into Round 4

- **Agent 19 — Workstream S: Decision emission** — IMPL-34, IMPL-35 (in that order) — files:
  `impl-guide/SKILL.md`, `open-threads/SKILL.md`, one new `docs/audits/operator-decisions-*.md` —
  complexity: S — reasoning: standard

### Why a `standard` agent sits in a `high` round

Round 4 already holds Agent 16 (`IMPL-27`, `high`). Agent 19 is `standard`, and the two share a
round.

This does not violate the tier-first rule, and the distinction is worth stating because it is easy
to get backwards. The harm `docs/audits/operator-findings-20260803-1413.md#OP-01` names is a
**mixed bundle inside one agent**, where the executor silently takes `max()` and every cheaper card
inherits the expensive model. Two single-tier agents in one round resolve independently and nothing
is uplifted. Tier-ordered rounds are the mechanism that usually makes that fall out naturally; the
invariant they serve is "no agent carries two tiers", and here a hard dependency — `IMPL-34` and
`IMPL-35` cannot run before `IMPL-33` — sets the round while the invariant still holds.

The cost paid is the honest one: Round 4 gains a second agent rather than the plan gaining a fifth
round. No card pays an uplift.

| Round | Agents | Cards from this addendum | Complexity | Reasoning | Dependencies |
|-------|--------|--------------------------|------------|-----------|--------------|
| 3 | +1 (Agent 18) | IMPL-33 | M | high | Round 2 (IMPL-16) |
| 4 | +1 (Agent 19) | IMPL-34, IMPL-35 | S | standard | IMPL-33; operator confirmation for IMPL-35 |

## Handoff
- Source: `docs/audits/operator-findings-20260803-1454.md`, `docs/impl-guides/code-review-report-v10-impl-guide-20260803-1430.md`
- Scope: `docs/audits/operator-findings-20260803-1454.md#OP-01`
- State: `planned`
- Evidence: `uncommitted`
- Next: `/start-impl docs/impl-guides/code-review-report-v10-impl-guide-20260803-1430.md` with all three addenda folded in per their Execution plans
