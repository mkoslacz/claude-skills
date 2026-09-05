# Four observables in one round counted mentions instead of instances

Not four incidents. One class, measured four times in a single night, each by a different agent
working on a different card, each verified independently rather than inherited from a report.

CLAUDE.md already carries this class as a gotcha from an EARLIER round ("An expected-effect
observable can be invalidated by a sibling card in its own package", the git-fan-out recipe that
measured 0 after a sibling's shim landed). That it recurred four times here is the argument for a
structural fix rather than another prose warning.

| # | Observable | What it counted | What it should have counted |
|---|---|---|---|
| 1 | `…-1405#OP-01`'s test classifier | `'corpus' in body` over test source | tests declaring their own gate class. The memoisation moved the corpus derivation behind an `lru_cache`d wrapper and **17 tests silently reclassified** into the per-artifact class — the dangerous direction |
| 2 | `…-2044#IV-23`'s `Read how` | the **first** `proceed` in `references/runtime-execution.md` (line 461, Step 2) | the `proceed` in the recovery block (line 604). It already returned `mutated_exit=1` at the base from an unrelated assertion, so its recorded `Value at emission: 0` never held and it passes for the wrong reason |
| 3 | `…-1818#IMPL-74` bullet 2 | substring occurrences of a documented gate invocation | actual invocations. The 13th is a possessive **mention** of `lifecycle_gate_dispatch.py`'s `GATE_COMMANDS` constant, landed by sibling card `IMPL-85` (critical, verified) |
| 4 | `…-1818#IMPL-75` bullet 2 | files whose text matches a launch instruction | files that instruct a launch. The 11th is `session-learnings/SKILL.md`, a **retrospection** skill: every one of its nine `launch` occurrences READS launch evidence produced elsewhere |

## What makes this one class rather than four bugs

Each observable uses a **substring or first-occurrence proxy** for a semantic property. Each proxy
was correct at emission and each was invalidated by ordinary, correct sibling work — three of the
four by cards of the **same guide**, one by a same-round commit. None failed loudly:

- #1 and #3 and #4 return a **plausible wrong number**, so a reader sees a healthy non-zero.
- #2 returns a **healthy non-zero from the wrong subject**, which is worse: a verifier re-running it
  concludes the guard works.

The failure direction matters. In #1 the drift moved tests INTO the class the card was shrinking; in
#3 and #4 it pushed a control literal out of reach, so a later repair round is asked to close a
bullet whose only route is deleting a sibling's delivered, verified work.

## Measured cost this round

Two repair agents spent full rounds proving their bullets unmeetable and correctly changed nothing
(`IMPL-74`/`IMPL-75`: no commit, tree clean). One repair agent proved the same for `IMPL-9` and
`IMPL-41`. That is three agents' work spent establishing that an observable, not an implementation,
was wrong — which is exactly the toolkit's own rule ("an inadmissible expected effect is a defect of
the finding, not the implementation") arriving three rounds too late to save the effort.

## What a fix would have to do

An expected effect whose reading is a substring or ordinal proxy should have to declare that it is
one, and carry a **negative control**: an input the proxy must NOT match. `IMPL-75` is the clean
example — a control asserting that a file which merely *reads* launch evidence is not counted would
have failed at emission, when it was cheap, rather than in a repair round two guides later.

This belongs in `references/review-lifecycle.md`'s expected-effect contract, beside the existing
admissibility rules. It is new lineage and needs its own finding; nothing here was self-authorised.

---

## 2026-09-04 — a worker measured this failure mode on its own card, unprompted

`merged-review-v7#IMPL-1` reported it in its own deviations, addressed to outcome-review:

> THE EXPECTED EFFECT IS STRUCTURALLY BLIND TO THIS CARD'S MAIN DELIVERABLE. OP-01's `Read how`
> globs `*/SKILL.md` + `references/*.md` + `tests/*.py`. It does NOT include `tools/`.
> `tools/tier_honouring.py` — the entire mechanism — can never be counted by that reading whatever
> it says or does; only the test module is in scope.

It then measured the consequence instead of asserting it: at its base the reading was `0`; with the
996-line tool and the 1,051-line test module present but no prose touched, **still `0`**; after
adding one true sentence to the test module's docstring, `1`.

**So the reading moves on a docstring and does not move on the mechanism.** The worker wrote the
sentence — it is true of the module it sits in, and DoD bullets 1–4 are independent evidence — and
then said plainly that the count is a weak proxy and must not be read as the card's outcome alone.

Two things follow, and the second is the one worth keeping:

1. This row is a defect of the **finding**, not of the implementation, exactly as
   `references/review-lifecycle.md` describes. `outcome-review` measures it without closing or
   mutating the outcome.
2. **The negative-control rule did not catch this one, and could not have.** Its control excluded
   the wrong producers; it never asked whether the glob reaches the directory where the deliverable
   would live. A control proves a reading is not matching something irrelevant. It does not prove
   the reading can see the thing it is about. Those are different properties and this session has
   now paid for both separately.
