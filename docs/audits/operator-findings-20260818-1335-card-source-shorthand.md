# Operator findings — a card's abbreviated `Source:` ref is invisible to the checker, and blinds `open` for the whole repository

**Generated:** 2026-08-18 13:35:00
**Source:** operator decision in session, 2026-08-18 — a delivery in another repository ran its full cycle against a guide whose checker error was present before the first edit and could not be repaired there, because a committed lifecycle artifact is immutable. The operator chose to document the defect here and hand its repair to this repository rather than let the consuming project carry it as tribal knowledge.
**Target:** `/Users/botmateusz/workspaces/claude/claude-skills` — `references/finding_guard.py`
**Observed in:** `/Users/botmateusz/workspaces/szallas-apps-master/szallasappsource` at `9da1f56`, where it is carried as `docs/audits/operator-findings-20260818-0450-post-delivery-decisions.md#OP-01`

## What happened

A planner wrote a card whose `**Source:**` line names four findings from one report, and abbreviated
after the first:

```markdown
**Source:** `docs/audits/report.md#OP-07`, `#OP-09`, `#OP-12`, `#OP-13`
```

A human reads that as four refs into one report, which is what it means. `_extract_refs` in
`references/finding_guard.py` requires `path#ID` and sees exactly one. So the card is recorded as
planning `OP-07` alone, and `OP-09`, `OP-12` and `OP-13` are treated as planned by nothing.

The consequence is not a warning on that card. `_validate_scope` compares the guide's `## Handoff`
Scope against the union of its card sources, the two sets differ by the abbreviated refs, and the
guide fails. Because `check` and `open` fail closed on any invalid artifact, **`open` then prints no
open set at all for the entire repository** — the command every Goal package names as its convergence
measure, and the one a fresh session runs to learn what is still open.

The consuming project could not repair it. The guide was committed, a committed lifecycle artifact is
immutable, and a successor guide restating eleven already-implemented and already-verified cards
would create the competing card histories `goal-loop.md` calls `BLOCKED`. So a correct, complete
delivery — eleven cards verified, two emitted `IV` planned and verified, one `EFF` measured
achieved — finished with its own checker permanently red, on a defect nobody in that repository
introduced and nobody there can close.

## Why this is a defect here and not there

The grouped form is already supported on the other side of the same contract:
`` `docs/audits/report.md#{CR-01,CR-02}` `` is expanded by `GROUPED_REF` for Handoff Scope, precisely
so an author need not repeat a long path. `review-lifecycle.md` documents that as "To avoid repeating
a long path". A card's `Source:` line has the identical problem and no equivalent relief, so the
toolkit teaches the habit in one place and fails it in another.

The failure is also silent about its own cause. The error reads `Handoff Scope exact refs differ:
expected [...11 refs...], got [...16 refs...]` — two long sorted lists a reader must diff by eye. It
never says that four card sources were unreadable, or which, or why. In the observed repository this
cost an entire cycle's worth of confusion about whether four findings were open or closed, and the
answer had to be derived by hand, twice, by two different sessions.

## Findings

| ID | Severity | Area | Finding |
|---|---|---|---|
| OP-01 | ❌ crit. | checker | `_extract_refs` cannot read a card `**Source:**` ref abbreviated to `#ID` after a full `path#ID` on the same line, so every ref after the first is dropped from the card's sources. The guide then fails `_validate_scope`, and because `check` and `open` fail closed, **`finding_guard.py open --root .` prints no open set for the whole repository** — including every unrelated artifact. Measured at `szallasappsource@9da1f56`: `open` exits 1 with a single ERROR and no output, while fifteen of that source's sixteen findings are in fact closed by independently verified cards. The grouped form `path#{A,B}` is already expanded for Handoff Scope by `GROUPED_REF`; a card's `Source:` line has no equivalent. |
| OP-02 | ⚠️ med. | checker | The scope error names neither the cause nor the offending cells. It prints the expected and actual ref lists in full and leaves the reader to diff two sorted lists of long paths by eye, which is how a parser limitation reads as a planning mistake. Two independent sessions in the observed repository each had to derive the real closed set by hand before they could trust anything the checker said. |
| OP-03 | ⚠️ med. | lifecycle | A committed guide whose card sources are unreadable has no repair path at all. It is immutable by contract; a successor guide restating implemented and verified cards is `BLOCKED` by `goal-loop.md`'s competing-histories rule; and no `## Finding decisions` verb fits, because nothing was rejected, discharged or landed. The contract should say what a project does when the defect is in the artifact rather than in the work — even if the answer is a named, checkable exception. |

## Expected effects

| Finding | Observable | Read how | Value at emission |
|---|---|---|---|
| `docs/audits/operator-findings-20260818-1335-card-source-shorthand.md#OP-01` | whether a card `Source:` line carrying one full ref and three abbreviated ones yields four card sources | `cd /Users/botmateusz/workspaces/claude/claude-skills && python3 -c "import importlib.util,sys; s=importlib.util.spec_from_file_location('g','references/finding_guard.py'); m=importlib.util.module_from_spec(s); s.loader.exec_module(m); print(m._extract_refs('\`docs/audits/r.md#OP-07\`, \`#OP-09\`, \`#OP-12\`, \`#OP-13\`'))"` | prints one ref, `['docs/audits/r.md#OP-07']` |
| `docs/audits/operator-findings-20260818-1335-card-source-shorthand.md#OP-02` | whether the scope error names the unreadable cells | `cd /Users/botmateusz/workspaces/szallas-apps-master/szallasappsource && python3 /Users/botmateusz/.claude/skills/start-impl/references/finding_guard.py check --root .` | one ERROR printing two full sorted ref lists and no mention of a card, a `Source:` line, or an unreadable ref |
| `docs/audits/operator-findings-20260818-1335-card-source-shorthand.md#OP-03` | whether any document states what a project does when a committed guide's own refs are malformed | `cd /Users/botmateusz/workspaces/claude/claude-skills && grep -rn "immutable" references/review-lifecycle.md references/goal-loop.md references/prototype-delivery-phase-machine.md` | immutability is stated in three places and no repair path for a malformed committed artifact is stated in any of them |

## Handoff
- Source: `operator decision in session, 2026-08-18; defect observed and carried in /Users/botmateusz/workspaces/szallas-apps-master/szallasappsource at 9da1f56 as docs/audits/operator-findings-20260818-0450-post-delivery-decisions.md#OP-01`
- Scope: `OP-01, OP-02, OP-03`
- State: `reviewed`
- Evidence: `szallasappsource@9da1f56: finding_guard.py open --root . exits 1 and prints no open set; its single ERROR names docs/impl-guides/operator-findings-20260817-1400-mobile-app-production-needs-impl-guide-20260817-1450.md, whose IMPL-05 Source line reads one full ref followed by #OP-09, #OP-12, #OP-13 and whose IMPL-06 Source line reads one full ref followed by #OP-04; all eleven cards of that guide are independently verified`
- Next: `/impl-guide docs/audits/operator-findings-20260818-1335-card-source-shorthand.md medium`
