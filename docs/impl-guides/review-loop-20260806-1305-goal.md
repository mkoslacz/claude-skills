# Goal — one loop over both open scopes: the seven verification cards, and what the discussion round shipped without

**Toolkit version:** 6.0.1
**Generated:** 2026-08-06 13:05
**Base commit:** `77e1115`

## Goal

Close two scopes that are open at the same time and must not be run as two competing loops against
one working tree. They are ordered, not parallel: **Scope A** has a guide already, **Scope B** needs
one built first, and Scope B contains the card that decides how this repository's largest `SKILL.md`
grows — a decision the loop should not take while another agent is editing the same file.

| | Scope A — the verification cards | Scope B — the discussion round's omissions |
|---|---|---|
| Entry artifact | `docs/impl-guides/operator-findings-20260806-0750-impl-guide-20260806-0846-verify-report-20260806-0935-impl-guide-20260806-1025.md` (7 cards, already planned) | `docs/audits/operator-findings-20260806-1300.md` (3 findings, **not yet planned**) |
| Its own goal doc | `…-1025-goal.md` — BC-1…BC-5 live there, unchanged | this document, BC-6…BC-8 |
| First step | `/start-impl` on the guide | `/impl-guide docs/audits/operator-findings-20260806-1300.md` |
| Filename budget | tight — see below | fresh: the entry name is 35 B, so its chain has room |

**Do Scope A first.** Its filename chain is at 112 B and allows two more clean iterations; Scope B's
chain starts from a short name and is unconstrained. Running B first would spend wall-clock while A's
bound sits still, and A's `IMPL-7` teaches the loop the re-measurement branch that B can then use.

## Business acceptance criteria

Scope A's five are defined in `…-1025-goal.md` and are **not restated here** — a second copy would
diverge from the first the moment either moved. Read them there; report them by number.

| # | Criterion | How it is read |
|---|---|---|
| BC-6 | An operator building a prototype from the skill can learn that inline discussion exists, how it mounts, and why `data-c` must come from the data — and the `design` family is not over its ceiling | `grep -c "proto-discussion" design-prototype/SKILL.md` → **≥ 1** together with whatever on-demand reference it cites (`0` at emission), **and** `invocation_bytes('design-prototype')` ≤ the recorded `ceiling_bytes`. If the card moved the ceiling, its rationale in `tests/fixtures/skill-behaviour/context-budget.json` says why, in its own words, and names what it rejected |
| BC-7 | Every mechanism `81839d8` shipped has been shown to fail when removed | A `## Probe results` table covering the four seam methods, the entry-scoped filter, the non-optimistic write, the signed-out branch, the once-per-thread hydration, and the vm harness's absolute-path requirement — **9 rows, 9 `match`**, each recording the reddened **set difference** against its own command's baseline (`0` probes at emission) |
| BC-8 | The overview reads thread bodies through the method built for it, and stops neutralising behaviour it never wanted | `grep -c "history.replaceState = " design-prototype/templates/comments.html` → **0** (`1` at emission) and `grep -c "loadDetail" design-prototype/templates/comments.html` → **≥ 1** (`0` at emission), with the overview's existing tests still green — including the two that currently pin the counter, which must be replaced by tests of the new route rather than deleted |

## Loop playbook (what each turn does)

1. **Pick the scope.** Scope A until every one of its seven refs has left the open set; then Scope B.
2. **Plan, only when the scope has no guide.** Scope B's first turn runs
   `/impl-guide docs/audits/operator-findings-20260806-1300.md`. Scope A never re-plans from scratch.
3. **Implement** — `/start-impl` on the scope's current guide.
4. **Verify** — `/impl-verify` on that same guide.
5. **Take the short path when it applies.** If the only work left in a scope is `partial` cards that
   can still converge, repair them and run `/impl-verify` on the **original** guide again rather than
   planning a new round: re-measurement writes a new minute-stamped report and can move a card
   `partial` → `verified`. This is measured, not theoretical — it closed three cards in this
   repository at 10:05 today. A finding no card plans, and a card that `failed` on a blocker, still
   need a new guide. Scope A's `IMPL-7` writes this branch into `impl-verify` and `review-cycle`; do
   it by hand until that card lands.
6. **Business-verify** — run BC-1…BC-5 (from `…-1025-goal.md`) while Scope A is live, and BC-6…BC-8
   once Scope B is. Print a pass/fail table. This repository has no runnable UI: every BC is a
   command or a behavioural check through the Node suite.

## Surface every turn

- iteration number and which scope is live
- `/impl-verify` completion %, and findings by severity
- weighted open count `3×crit + 2×med + low`
- the **set difference** of open refs from `finding_guard.py open` since last turn — the set, not the count
- the BC table for the live scope
- Node and repository test counts
- the longest filename this iteration will write, in bytes

## Guardrails

- **Never weaken a test or lower a floor to make a gate pass.** Neither test count may fall: Node is
  172 and the repository suite is 505 at emission.
- **`IV-05` is closed and must not be re-planned.** It was rejected by operator decision in
  `docs/audits/operator-decisions-20260806-1045.md`. If a report re-mints it, that is a defect of the
  report.
- **Another session writes to this working tree.** It has happened twice today, both times mid-round,
  and once it invalidated two probe payloads. Run probes from **one** runner in an isolated
  `git clone --local` pinned at the commit under test. A `payload-absent` refusal is a stop signal to
  read, never something to route around by stashing or reverting someone else's uncommitted work —
  that hazard is Scope A's `IV-06`.
- **`design-prototype/SKILL.md` has 24 B of headroom** and this session already cut 517 B of
  restatement out of it. BC-6's card may not fund itself with another trim of that kind. Either move
  the material off the mandatory path into an on-demand `references/` file the phase cites — which is
  what the budget's `on_failure` ranks first — or argue the ceiling on its own merits and record the
  argument. Choose explicitly; do not discover the answer by trying edits until the gate passes.
- **A gate whose input includes this round's own artifacts is measured with them staged.** `git add`
  the report, then re-run the full repository suite before committing it.

### The filename bound

Scope A's guide is 112 B. Its iteration-2 verify report computes to 193 B and iteration 3's to
246 B — past the 236 B point where the editor's `.tmp.<pid>.<hash>` sibling breaks the 255 B
component limit. **Scope A therefore has at most 2 more iterations**, and that is a hard stop, not a
target. Scope B starts from a 35 B name and is not constrained.

If Scope A stops on this bound with work still open, do not work around it: say so, and reset the
chain by writing a fresh short-named `docs/audits/operator-findings-*.md` from the last verification
report's still-open findings.

## Termination

**Met** when every ref in the live scope has left the open set, `/impl-verify` reports 100 % with no
critical findings, and every BC for that scope is green — for **both** scopes.

**Stopped**, with a `BLOCKED` summary naming what is unresolved, when any of:

- 6 iterations have run in total;
- the weighted open count has not fallen for 2 consecutive iterations;
- a `/start-impl` turn implements 0 cards;
- the longest filename the next iteration would write exceeds 236 B;
- a probe reports `payload-absent` on a target another session has edited — stop and report, rather
  than deciding on someone else's behalf what their uncommitted work meant.

## Iteration ledger

Append one row per turn: iteration, scope, cards attempted/implemented, completion %, findings by
severity, weighted open count, open-ref set difference, BC table, Node and repository test counts,
longest filename written.

## Base state, for the first turn to check against

Commit `77e1115`. Node suite 172/172, repository suite 505/505,
`python3 references/finding_guard.py check --root . --base HEAD` ok with **196 open**. Seven refs in
Scope A, three in Scope B; `IV-05` closed by operator decision and outside both.

A goal document carries no `## Handoff` block: it plans no cards and mints no findings, so it is not
a lifecycle artifact. The guide and the report it points at carry theirs.
