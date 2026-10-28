# Operator decisions — 16.9.0 part 2: closing the round by hand

**Generated:** 2026-10-28 20:45:00
**Source:** `docs/impl-guides/pragmatic-review-report-v23-impl-guide-20261028-0830-verify-report-20261028-1951.md` (commit `ad0d97a5d63a9eec349395dcddbfa041582bf01a`).
- Mateusz, 2026-10-28, in session: "dobra jak z palca da się łatwo zrobić tego impl 16 przez drobny dryf to z palca i landed bo już za długo".
- Standing rules: "nie pytaj tylko działaj" and "Bez efektu produkcyjnego nie ma zmiany".

**Target:** `/Users/botmateusz/workspaces/claude/claude-skills-overhead-cuts`, branch `claude/delivery-overhead-cuts-20261013`, head `d0695b191979d4201d4174bff00520e391d1a4e6`

## Context

The part 2 verification verified 15 of 16 cards. `IMPL-16` is `partial`: a `close` rerun after the writers were picked took the pre-integration capture over the integrated writers. `IV-01` is low-severity drift in two texts that still stated the replay rule `IMPL-7` replaced. The operator chose a hand fix over another delivery round. Both fixes landed by direct commit. `landed` cannot take a `partial` card out of the dirty set, so `IMPL-16`'s sole Source is closed `discharged` on that card and cites the fix commit. `IV-01` is closed `landed`.

## Decisions

| Decision | Question | Answer | Approved scope | Operator | Status |
|---|---|---|---|---|---|
| G-121 | How did part 2's first close admit IMPL-4, IMPL-13, IMPL-15 and IMPL-16? Their executors declared FAILED, but each card's own re-measurement exits 0 at its commit, and there is no Fixed-by commit. | Through `close-round --final --remeasured-failure CARD=ARGV`, the route IMPL-3 delivered in this round | The close recorded in the implementation report. v32 proposes deleting this route together with the Fixed-by refusal. | Mateusz (standing instruction; recommended option taken by the coordinator) | approved |
| G-122 | Close IMPL-16 by hand instead of a repair round? | yes: hand fix `8b79dc21`, and `discharged` on IMPL-16, because `landed` would leave the partial card dirty | The first row below. | Mateusz (in session, 2026-10-28) | approved |
| G-123 | Close IV-01 by hand? | yes, `landed` | The second row below. | Mateusz (in session, 2026-10-28) | approved |

## Finding decisions
| Finding | Decision | Confirmed by | Reason | Revisit when | Convergence evidence |
|---|---|---|---|---|---|
| `docs/audits/pragmatic-review-report-v30.md#CR-02` | discharged | Mateusz (G-122) | The defect behind IMPL-16's partial outcome is repaired by direct commit `8b79dc21b817dea067c4af66b85c29daca8e9ef9`. `integrate` takes no pre-integration capture once a writer is already applied at HEAD, and `test_a_rerun_after_the_picks_writes_no_pre_integration_capture` reads it. The tests IMPL-16 delivered encoded the defective rerun capture, and that commit reverses them, so the card as delivered cannot reach `verified`. v32 `CR-06` replaces the mechanism in part 3. | a close rerun takes a pre-integration capture over integrated writers again | `docs/impl-guides/pragmatic-review-report-v23-impl-guide-20261028-0830.md#IMPL-16` cannot converge |

| Finding | Decision | Confirmed by | Reason | Revisit when | Delivery commit | Read how | Value at decision |
|---|---|---|---|---|---|---|---|
| `docs/impl-guides/pragmatic-review-report-v23-impl-guide-20261028-0830-verify-report-20261028-1951.md#IV-01` | landed | Mateusz (G-123) | landed (G-123): the reference and the docstring state IMPL-7's replay rule. A writer head is re-read when it is reachable or its commit object is present. Only an absent object is recorded, not re-read. | either stale clause reappears | `d0695b191979d4201d4174bff00520e391d1a4e6` | `grep -c -e 'a writer head is re-read only when reachable from that commit' -e 'writer heads unreachable from that commit are recorded, not re-read' references/report-draft-preflight.md tools/protected_runtime_record.py`. proxy: lines of the two files carrying either stale clause's exact words; negative control: the same command over `tools/worker_terminal_record.py`, whose docstring IMPL-7 rewrote → `0` (exit 1) | `references/report-draft-preflight.md:0` and `tools/protected_runtime_record.py:0` (exit 1) at `d0695b191979d4201d4174bff00520e391d1a4e6` on 2026-10-28 |

## Handoff
- Source: `operator instruction in session, 2026-10-28`
- Scope: `docs/audits/pragmatic-review-report-v30.md#CR-02`, `docs/impl-guides/pragmatic-review-report-v23-impl-guide-20261028-0830-verify-report-20261028-1951.md#IV-01`
- State: `reviewed`
- Evidence: `d0695b191979d4201d4174bff00520e391d1a4e6`
- Next: observe O(2), resume, closing outcome over the eight part 2 roots
