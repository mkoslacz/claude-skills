# Specification — evidence cleanup: automatic closed marker and the waves root

**Toolkit version:** 16.6.0
**Target:** `/Users/botmateusz/workspaces/claude/claude-skills-overhead-cuts`, branch `claude/delivery-overhead-cuts-20261013`, head `97da76b9aa88b3c55d65e41cfdb37d164593ec15`; the roots `~/.local/share/plumbrule/delivery-evidence` and `~/.local/share/plumbrule/waves`
**Input:** G-73 (`docs/audits/operator-decisions-20261023-2115-proposals-at-planning.md`): Mateusz selected "Auto-marker w review-cycle" and "Także ~/.local/share/plumbrule/waves", which accepts root 2's P1 and P3 and declines P2. Root 2 is `docs/audits/operator-findings-20261023-1908-evidence-retention-cleanup.md`, with rules G-69..G-71.
**Status:** draft — not a lifecycle artifact; promotion writes the source report

## Asked for

1. **P1 — automatic closed marker.** When a Review Cycle ends, it writes `Evidence status: closed`
   into its evidence run's state file.
   - **Where a cycle ends in the toolkit:** `round_close.py resume` prints `"cycle_complete": true`
     at a clean verification chain with achieved closing outcomes. That is the field the Goal
     evaluator reads (`references/goal-loop.md`), and the `floor met` terminator in
     `review-cycle/SKILL.md` names it. The `stall`, `bound` and `gate` terminators end `BLOCKED` and
     can be resumed, so their evidence is still needed and must not be marked.
   - **Mechanism:**
     - `tools/evidence_retention.py close RUN --resume RECORD --repo REPO` writes the marker only from
       a `round-close-resume-v1` record whose `cycle_complete` is `true`. It refuses anything else and
       writes nothing.
     - It appends the line once to each top-level `STATE.md`/`RESUME*.md` that lacks it, and creates
       `STATE.md` when the run has neither.
     - The `floor met` row of `review-cycle/SKILL.md`'s terminators table names the command. That file
       has 122 B left under the 48,000 B target.
   - *Accepted when:* a fixture reads
     `complete=closed/prunable repeat=once no-state=created/prunable blocked=refused/unchanged
     wrong-schema=refused/unchanged malformed=refused/unchanged route=floor-met-only`.
2. **P3 — the waves root is covered.** `wave_driver.py`'s default records root is listed and pruned
   by the same command.
   - **Defaults:** `list` and `prune` read both roots by default. A given `--root`, which is
     repeatable, replaces the defaults, and each run entry names its root.
   - **What a wave run still needs:**
     - The wave run's collections and close-round records are read by `launch-verify` and
       `launch-outcome` until its cycle's closing outcome, so it is finished exactly when its cycle
       is.
     - A wave run names its cycle in its own `launch-input.json` (`root` and `guide`).
     - So the same `close` act also marks every run under the waves root whose `root` is the cycle's
       repository and whose `guide` is the record's `guide` or one of its `guide_chain` guides.
     - Every other wave run, including one with no `launch-input.json`, stays `not-closed`.
   - *Accepted when:* a fixture reads
     `defaults=2 listed=6/6 before=not-closed:5/5; close: exit=0 closed=wave1-cycle,wave2-cycle
     others-unchanged=True; after: wave1-cycle=prunable wave2-cycle=prunable
     wave1-other-cycle=keep[not-closed] wave1-foreign=keep[not-closed]
     legacy-no-input=keep[not-closed]; apply: exit=0 waves-removed=2/2 waves-record=ok
     registrations-left=0`.

Both compose with root 2's OP-01..OP-03. The positive-control stand-in also passes all three of
root 2's readings unchanged.

## Proposed (not asked for)

None. The operator chose from the proposals; nothing further is proposed.

## Open questions

Each question below was resolved by taking the recommended option under "nie pytaj tylko działaj".
The coordinator records each one as an operator-decision row.

- **Q1 — Does a cycle that ends `BLOCKED` (`stall`, `bound`, `gate`), or by an operator release
  decision without `cycle_complete` (as 16.6.0 did under G-67), get the marker automatically?**
  - *Taken:* no. Those cycles can be resumed or are operator-ended, and root 2's hand-written line
    still closes them.
- **Q2 — How does `close` know a wave run belongs to the cycle?**
  - *Taken:* by the run's own `launch-input.json` (`root` and `guide`) against the resume record's
    guides and `--repo`. The alternatives were rejected:
    - The orchestrator listing the run ids: it can forget one.
    - Moving `--records-root` into the evidence run: that leaves the existing 4.3 GB uncovered.

## Out of scope

- P2: a pointer file at the root, which was not taken.
- Changing `resume`'s read-only contract or its JSON.
- Changing where `wave_driver.py` writes runs.
- Closing the wave runs of cycles that already ended. For those, the operator writes the line by
  hand, as root 2 allows.
