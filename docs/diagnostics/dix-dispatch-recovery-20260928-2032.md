# DIX: returning to the admitted dispatch path after hand-launched waves

State read on 2026-09-28 20:32, read-only: package `7dbaa54` (plan, guide, Goal; no live
ledger), branch head `3be0da9` with 20 integrated wave-1 commits, wave-2 worktrees open, no
implementation or verification report for `merged-review-v2-impl-guide-20260928-1725.md`.
Wave 1 was launched from hand-written briefs after `wave_driver.py prepare` and
`round_evidence.py declare` correctly refused (no execution ledger, no `writer_dispatch`). That
work is real and spent; none of it was admitted or reserved. This note applies once the operator
has pinned a toolkit that contains `round_close.py ledger-init`, at a point where no writer runs.

## Never

- Revert, squash or re-dispatch completed card work, or reset any cost.
- Add rows to `## Internal dispatch cost` for launches that already happened: each row is a
  reservation made before its launch. No backdated reservation, admission, receipt or brief.
- Render another brief by hand or launch around a refusal.

## Steps

1. **Open the live ledger.** No delivery report exists, so it is admissible:
   `python3 <toolkit>/tools/round_close.py ledger-init --root . --facts <package facts>`.
   If it refuses, including on the O(0) open set, stop and ask; never edit the facts to fit.
2. **Record the spent, unadmitted launches** in a `## Deviations` section of that ledger,
   below the `| Iter |` table: per launch the wave, agent, worktree and branch, commit range,
   model and effort (the operator's Opus/max directive), native cost where measured, and
   "launched without admission or reservation after the refusal". Re-run the full
   `round_close.py package-preflight --ledger … --stages …`, then commit the ledger, stage table
   and O(0) snapshot through `lifecycle_gate_dispatch.py --execute --then-commit`.
3. **Measure what is integrated** with the integration-owned full gate, once, on the
   integrated tree: `round_evidence.py gate-run`. A writer's own `swift test` in its worktree
   (Writer B's 604/0) is not the verdict of record.
4. **Launch every later wave only through** `wave_driver.py prepare --execution-budget`
   (generated briefs, reservation, `declare`), then `round_evidence.py collect`. A wave-2 writer
   that was already launched by hand is handled like wave 1: recorded in step 2, not relaunched.
   A cardless helper resolves before launch with `launch_preconditions.py rung`; the operator's
   Opus/max directive enters as `--operator-pair claude-opus-5-5:max --reason <directive>` on a
   call carrying the effort, so the record names it instead of inheriting it.
5. **Decide before verification (operator).** Protected verification compares collected writer
   receipts with the attempted cards, so the hand-launched cards have no receipt and the
   verifier launch refuses. Options:
   - **A (recommended):** one admitted dispatch for those cards through `prepare`. Writers start
     from the integrated head, where the earlier changes already are, and confirm or finish each
     card's Definition of Done. Receipts are then real, and the earlier launches stay recorded
     as spent; cost adds, never resets.
   - **B:** re-scope the cycle and carry those cards forward as open work.

   The round bound, Goal package and earlier refusals are unchanged by either option.
