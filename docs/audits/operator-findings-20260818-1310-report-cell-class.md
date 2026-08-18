# Operator findings — the implementation report's measurable cells are unguarded as a class

**Generated:** 2026-08-18 13:10:00
**Source:** operator decision in session, 2026-08-18 — asked whether to keep closing this subject one cell at a time or to plan the class, and answered "B — zaplanować klasę"; the same exchange raised the cycle round bound from 5 to 8
**Target:** `/Users/botmateusz/workspaces/claude/claude-skills` — `start-impl/SKILL.md` and `tests/test_report_content_contract.py`

## What happened

`start-impl/SKILL.md`'s implementation-report template mandates **27** bullets. Some are narrative by
nature (`Runtime and workspace mode`, `Reasoning tier applied`). Others assert something a machine
can check against the repository: `Result commit` must resolve and contain the card's work,
`Toolkit version` must equal `version.txt`, `Attempted card subset` must name refs the guide carries,
`Agent bases` must be resolvable SHAs, `Total cards` must agree with `## Card results`.

**Two of those cells are now guarded. The other measurable ones are not, and there is no mechanism
that notices when the template grows a twenty-eighth.**

Five cycles have worked this subject, and three consecutive rounds ended with a fresh verifier finding
a mandated cell untrue — each time a different cell:

| Cycle | Cell | Guard built | What came back |
|---|---|---|---|
| `code-review-report-v11.md#CR-26` | a skill's restatement of the guard vocabulary | `guard_outcome_vocabularies()` | the class persisted |
| `code-review-report-v13.md#CR-06` | stale byte figures in the binding file | none — the figures were deleted | a stale **test name** |
| `IV-01` replan (`7e50e46`) | a documented test name | `test_every_documented_test_name_resolves_to_a_defined_test` | `code-review-report-v14.md#CR-04` **and** `…-1751.md#IV-01` |
| this round, `IMPL-07` + `IMPL-08` | estimator dispositions; `Previous verification-chain head` | two derived, floored guards | `…-0341.md#IV-01` — `Source-integrity evidence` false |
| this round, `…-0846.md#IMPL-01` | `Source-integrity evidence` | a third derived, floored guard | `…-1036.md#IV-02` — `Result commit` false |

Every guard built was correct, load-bearing and independently verified. The class returned anyway,
because each guard covers one cell and nothing covers the set.

The newest evidence is the sharpest available: the residue guard is `partial` because
`_RESIDUE_COMMAND_SPAN` accepts any backtick span as a command while the template the same commit
ships mandates the category names in backticks — **the guard is defeated by its own template.** And
while writing the decision rows that closed the two instances above, the orchestrator inserted a
fourth unverified claim into the reason cell (`grep -c 'own child' …` asserted non-zero, measured
`0`), catching it only because it ran the command before committing. Author discipline is not the
mechanism; it fails even in the artifact whose subject is that failure.

## Findings

| ID | Severity | Area | Finding |
|---|---|---|---|
| OP-01 | ⚠️ medium | 17. Quality Feedback Loop / 18. Prompt Quality | The implementation-report template mandates 27 bullets, of which roughly half assert something machine-checkable, and only `Previous verification-chain head` and `Source-integrity evidence` are guarded. Nothing derives the mandated set from the template, nothing requires a new cell to be classified as measurable or narrative, and nothing checks the measurable ones against the repository. Requested outcome: one guard whose subject set is **derived from `start-impl/SKILL.md`'s template itself**, which requires every mandated cell to carry an explicit measurable-or-narrative classification, checks each measurable cell against the artifact it describes, and **fails closed with a named message when the template carries a cell no classification covers** — so a twenty-eighth bullet cannot arrive unguarded. The per-cell guards already built are kept and subsumed, not replaced. |

## Expected effects

| Finding | Observable | Read how | Value at emission |
|---|---|---|---|
| `docs/audits/operator-findings-20260818-1310-report-cell-class.md#OP-01` | the number of mandated implementation-report template cells that no test classifies or checks, and whether an unclassified new cell fails closed | From the repository root, line-anchored so a prose mention of a heading cannot truncate the span (the first draft of this row used `str.index` and returned `0` because `## Card results` occurs earlier in prose): `awk '/^## Summary$/{f=1;next} /^## /{f=0} f' start-impl/SKILL.md | grep -cE '^- [*][*][^:*]+:[*][*]'` for the mandated count, and `grep -rlE 'Result commit\|Toolkit version.*version\.txt' tests/` for whether any test opens a second measurable cell. Then, once the guard exists, add a bullet to the template that no classification covers and confirm the named failure. | mandated cells `27`; tests opening a measurable cell beyond the two already guarded: none; adding an unclassified cell fails nothing |

## Boundary

This asks for the classification and the fail-closed set derivation. It does **not** ask for every
measurable cell's checker to be written in one card — a checker per cell can land incrementally
behind the classification, provided an unclassified cell is a named failure from the first commit.
It does not ask to weaken or remove the two guards already built, and it does not ask to edit any
committed report: the pre-rule corpus stays frozen, as both existing guards already do.

## Handoff

- Source: `operator decision in session, 2026-08-18 — "B — zaplanować klasę"`
- Scope: `OP-01`
- State: `reviewed`
- Evidence: `0466230`; 27 mandated template bullets measured at this commit; three consecutive rounds of a fresh verifier finding a different mandated cell untrue; the residue guard `partial` because its own template defeats it
- Next: `/impl-guide docs/audits/operator-findings-20260818-1310-report-cell-class.md medium`
