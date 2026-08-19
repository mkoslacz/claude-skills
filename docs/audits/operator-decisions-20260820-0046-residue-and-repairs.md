# Operator decisions — the unmeetable DoD, the broken phrase, and the reclaimed residue

**Generated:** 2026-08-20 00:46:00
**Source:** operator decisions of 2026-08-19 and 2026-08-20, taken in conversation against measured evidence
**Target:** `/Users/botmateusz/workspaces/claude/claude-skills`

## What this report closes, and what it deliberately does not

Two decisions the operator confirmed are recorded below as rows. A third item the operator also
confirmed — closing the worktree-residue finding with a `landed` row — turned out not to be
available in the form it was approved in, and this report says so rather than forcing it. The work
itself was done; the closure was not. See `## The residue, and why no row closes it`.

## Finding decisions

| Finding | Decision | Decided by | Reason | Revisit when | Delivery commit | Read how | Value at decision |
|---|---|---|---|---|---|---|---|
| `docs/impl-guides/code-review-report-v11-impl-guide-20260804-1951-verify-report-20260805-0117.md#IV-01` | rejected | operator | The card `docs/impl-guides/code-review-report-v11-impl-guide-20260804-1951.md#IMPL-3` carries a DoD bullet requiring *the implementation report* to enumerate every `_git` call site and its timeout routing. That report is committed at `d73f7be` and immutable under the guard's own rule; it asserts a count twice and names no site. No future round can meet the bullet as written, because a later round's report is a different artifact. The card's substance is delivered and measured stronger than at emission — 12 of 12 `_git` call sites route today, up from the five at the time, the enumeration lives in the `_git` docstring, and an AST-derived sweep asserts the invariant. This is work that is impossible, not owed. `discharged` was considered first and refused by the guard for the right reason: `_discharge_errors` requires the finding to be planned by an active guide, and this one is `unplanned`. | A future round changes the immutability rule for committed lifecycle artifacts, or `IMPL-3`'s substance regresses — the AST sweep is what would surface the second | — | — | — |
| `docs/impl-guides/operator-findings-20260819-1515-operator-experience-impl-guide-20260819-1526-verify-report-20260820-0025.md#IV-01` | landed | operator | Repairing `IMPL-19` I bolded one word inside "the sole bounded orchestrator", which broke a phrase six committed, immutable artifacts quote verbatim — the source findings report, the guide, the card's own What-to-do, the implementation report and both verification reports — and my report claimed the grep resolved without having run it. The work is one emphasis marker removed; the defect is measured gone, and no card planned it. | The phrase is reworded again, or a future edit re-introduces markup inside a span other artifacts quote — a guard asserting that quoted cross-artifact phrases resolve would be the durable answer and does not exist | `e484155` | `grep -c 'sole bounded orchestrator' CLAUDE.md` | `1` — it returned `0` at `9a85dfc`, the commit that introduced the defect, and `1` at `e484155` |

## The residue, and why no row closes it

The operator approved closing
`docs/impl-guides/delivery-chain-live-impl-guide-20260819-1109-verify-report-20260819-1707.md#IV-02`
with a `landed` row after reclaiming the residue. **The reclamation happened; the row cannot.**

What was measured and done, at `e484155`:

| | before | after |
|---|---|---|
| worktrees beyond the primary checkout | 27 | **0** |
| `impl-save/*` tags | 27 | **0** |
| `worktree-wf_*` branches | 27 | **0** |
| `.claude/worktrees` on disk | 597,252 KB | **0** |

`references/runtime-execution.md` requires each tagged commit to be **merged or superseded** before
its tag is deleted, and the obvious test is the wrong one here: all 27 tags read `NOT ancestor` of
`HEAD`, because every one was integrated by `git cherry-pick`, which mints a new SHA. `git cherry`
is the test that answers the question actually asked — it reports whether an equivalent patch is
already upstream — and it returned **27 superseded, 0 not applied**. Nothing was deleted before
that ran.

**Why `landed` is unavailable.** It requires three tail cells, one of them `Delivery commit`,
"exactly one commit the checker resolves in this repository". Reclaiming worktrees, branches and
tags is Git administration and produces no commit. Naming an unrelated commit to satisfy the cell
would be exactly the shape the `landed` contract exists to prevent — a closure whose evidence a
third party cannot re-run against the thing it claims.

**And the finding is not wholly repaired anyway, which settles it.** `IV-02`'s subject is not only
that residue existed; it is that `start-impl` makes the integrator count three residue categories
while `references/runtime-execution.md`'s wave-cleanup paragraph requires one of the three removed,
and nothing enforces either. The disk is clean today and nothing prevents the next round from
leaving 27 more. That remaining half is ordinary open work, so `IV-02` stays open and unplanned
here rather than being closed on the half that was easy to do.

Recorded as a gap worth its own finding: **a defect repaired by an action that produces no commit
has no closure word in this vocabulary.** `rejected` says the work was declined and `landed`
demands a commit; a pure reclamation, a host-side install, or a setting changed outside the
repository fits neither. This is the second such case in one session — the seven skills that existed
in the repository and in neither agent were repaired by `./install.sh`, which likewise commits
nothing.

## Handoff
- Source: `operator decisions of 2026-08-19 and 2026-08-20, taken in conversation`
- Scope: `docs/impl-guides/code-review-report-v11-impl-guide-20260804-1951-verify-report-20260805-0117.md#IV-01`, `docs/impl-guides/operator-findings-20260819-1515-operator-experience-impl-guide-20260819-1526-verify-report-20260820-0025.md#IV-01`
- State: `decided`
- Evidence: `e484155`; `grep -c 'sole bounded orchestrator' CLAUDE.md` → `0` at `9a85dfc` and `1` at `e484155`; the residue reclaimed 27 → 0 in all three categories and 597,252 KB freed, with `git cherry` reporting 27 superseded and 0 not applied before any deletion; `discharged` refused for the first row by `_discharge_errors`' own precondition, which is why `rejected` is the word
- Next: `/impl-guide docs/impl-guides/operator-findings-20260819-1515-operator-experience-impl-guide-20260819-1526-verify-report-20260820-0025.md low`
