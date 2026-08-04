# Operator decision — the first discharge: planned work that landed against a card that cannot converge

*claude-skills v5.9.0*

`docs/impl-guides/operator-findings-20260804-0832-impl-guide-20260804-0837.md` deliberately left
`docs/impl-guides/code-review-report-v10-impl-guide-20260803-1455-verify-report-20260803-2053.md#IV-01`
open, and said why: it could not be rejected — measured, in the conversation that produced the guide —

```
ERROR: docs/audits/operator-decisions-20260804-0832.md: decision on …-2053.md#IV-01 conflicts
with …-2140.md#IMPL-1, …-2140.md#IMPL-4; a rejection closes only work no active guide plans
```

and could not be verified, because the DoD bullet its remaining card misses names text inside a
committed, immutable report. `IMPL-3` of that guide is what makes closing it legal, and this is the
row it was written for. The no-override rule is unchanged; `discharged` is its one exception and is
strictly narrower, because it additionally requires the finding's substance to have landed and been
independently verified.

The operator directed this row in the implementation session, after `IMPL-3` shipped and not before:
the carve-out had to exist and be enforced before a row could legally claim it. A skill proposes
decisions and never writes one itself.

Every structural half of the claim below is re-derived by the checker from the graph rather than
trusted from the cell — both cited cards plan this finding, exactly one is `verified`, and no other
card planning it is unverified. What stays the author's is *why* the named card cannot converge.

## Finding decisions

| Finding | Decision | Confirmed by | Reason | Revisit when | Convergence evidence |
|---|---|---|---|---|---|
| `docs/impl-guides/code-review-report-v10-impl-guide-20260803-1455-verify-report-20260803-2053.md#IV-01` | discharged | Mateusz Koślacz | The finding's substance — the decision report's location moved from a stated convention to a checked one — landed and was independently verified. What remains is the round-integration card, held at `partial` by one DoD bullet requiring the *implementation report* to state the Node block's status; that report is committed and immutable, so no legal edit can ever satisfy the bullet and the card can never reach `verified`. The habit the bullet asks for is adopted rather than re-carded: `…-0837.md#IMPL-9` requires the Node block's status in this round's implementation report, citing that omission as the reason. | The Node block's status for that round is found to have been unrun rather than merely unnamed, so the omission concealed a skipped gate instead of an unstated one. | `docs/impl-guides/code-review-report-v10-impl-guide-20260803-1455-verify-report-20260803-2053-impl-guide-20260803-2140.md#IMPL-1` is `verified`; `docs/impl-guides/code-review-report-v10-impl-guide-20260803-1455-verify-report-20260803-2053-impl-guide-20260803-2140.md#IMPL-4` is the card that cannot converge. |

## Handoff
- Source: `docs/impl-guides/operator-findings-20260804-0832-impl-guide-20260804-0837.md`
- Scope: `docs/impl-guides/code-review-report-v10-impl-guide-20260803-1455-verify-report-20260803-2053.md#IV-01`
- State: `decided`
- Evidence: `operator-directed in the implementation session on 2026-08-04, after IMPL-3 landed; both cited outcomes read from …-2140-verify-report-20260804-0030.md (IMPL-1 verified, IMPL-4 partial); measured open count 8 before this row, 7 after`
- Next: `/impl-verify docs/impl-guides/operator-findings-20260804-0832-impl-guide-20260804-0837.md`
