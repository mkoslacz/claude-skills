# Specification — a continuous review-cycle mode, and honouring the tier the guide assigns

**Toolkit version:** 12.0.1
**Target:** /Users/botmateusz/workspaces/claude/claude-skills
**Input:** operator, 2026-09-04, after an unattended overnight run: *"dołóż jako kartę"* (the tier
measurement) and *"dołóż jeszcze w ogóle tryb właśnie nocny czy raczej continous czy uninterrupted
work do /review-cycle jak w nocy, że pilnujesz żeby szły po kolei etapy i żeby nie utknęło i
deferujesz decyzję i odpowiednio gdy trzeba odkładasz i notujesz karty czekające na decyzje aby móc
robić dalej nie czekając na operatora … zaprojektuj to holistycznie, żeby moc robić 24h i więcej aż
do skutku deferujac jedynie to co czeka na decyzję operatora i na końcu robiąc guide me i ew jeśli
to samoistne coś odblokowało to kończąc dane karty."*
Supplied reference: `~/claude-evidence/round2-loop/` — the overnight run's own evidence.
**Status:** draft — not a lifecycle artifact; promotion writes the source report

## Asked for

1. **The tier measurement becomes a card.** The orchestrator launched **23 of 23** agents at
   `opus`/`high` through the whole overnight run, including two that the guide's own execution plan
   assigned `standard`. The tier machinery works — `IMPL-86` made tier an agent property and the v6
   plan correctly resolved `economy`/`standard`/`high` per agent — and nothing measures whether any
   caller uses it.
   *Acceptance condition:* a reading reports the assigned-versus-launched tier per agent, so a run
   that ignores its own plan is visible without anyone remembering to look.

2. **`/review-cycle` gains a continuous / uninterrupted mode** that can run 24 h and longer, until
   done, unattended.
   *Acceptance condition:* the mode is a written, checkable contract in the skill, not a habit of
   whoever is driving.

3. **Stages run in order and none is skipped.** Measured failure this round: `outcome-review` was
   planned and never ran once — the newest one in the repository is from 2026-08-31 — and two of the
   three delivered guides still owe their implementation report and verification.
   *Acceptance condition:* the mode tracks, per lifecycle, which stages are owed and cannot report
   completion while one is outstanding.

4. **It does not get stuck.** A terminator that actually fires, rather than "until zero", which is
   unreachable by construction.

5. **Operator decisions are deferred, not waited on.** When work needs a decision only the operator
   can make, it is recorded and the run continues with everything that does not depend on it.
   *Acceptance condition:* a durable register of pending decisions exists, and the run's progress is
   never blocked by an unanswered one.

6. **Cards that await a decision are parked and noted**, so the run keeps moving.

7. **Only what awaits an operator decision is deferred.** Everything else is finished.

8. **Parked work is re-tested, because some of it self-unblocks.** Measured this round: `IMPL-23`'s
   unmet bullet became closable the moment the implementation report cited `IMPL-86` — the reader
   went from 1 critical `not attempted` row to 0 with no new implementation at all.
   *Acceptance condition:* a parked item's precondition is re-read each round rather than assumed
   still blocking, and one that has become satisfiable is finished in that round.

9. **The run ends with `/guide-me`**, walking the operator through what is genuinely theirs.


10. **"Aż do skutku" is defined** (operator, 2026-09-04): the severity floor is met **with the
    implementation finished**, and every finding at or above that floor is closed through all three
    stages — `impl` → `impl-verify` → `outcome-review`. A floor met with findings that have only
    been implemented is not the end state.

11. **`guide-me` runs at the end when everything left is blocked**, and the assistant judges whether
    to emit it mid-run. Judged: **yes, but as a notification, never a wait.** A register that has
    crossed a threshold is exactly when one operator answer can unblock several cards; the run emits
    `guide-me`, does not block on the reply, and picks up any answer at the next round boundary.

12. **A parked item that self-unblocks after the final `guide-me` resumes the run** rather than
    ending it with a note.

13. **A new skill, `add-to-cycle`**, adds cards to a running cycle's scope at a moment that cannot
    damage the stage in flight by polluting the working tree. Measured relevance: the staged-role
    dispatcher refuses the whole plan on **any** untracked path anywhere, so a card file dropped in
    at the wrong moment stops an unrelated gate — this happened twice tonight, once to the
    orchestrator's own specification file, which a planning agent had to park with a digest and
    restore byte-identically before it could gate its guide.
    *Acceptance condition:* adding scope mid-cycle is refused, queued or admitted by a stated rule,
    never by the caller's judgement about whether now is a good moment.

14. **P1 through P8 are accepted** (operator, 2026-09-04) and move into this section as items of the
    request: ledger only after a verification; durable state outside the conversation; a decision
    register whose every entry carries its own re-test command; a no-silencing clause in the mode
    itself; the round's own artifacts are gate inputs; no stage gates on wall clock; the parked
    read uses the cherry-pick annotation; and the mode honours the tier the guide assigned.

## Proposed (not asked for)

**All eight proposals were accepted by the operator on 2026-09-04 and moved into `## Asked for` as
item 14.** Nothing remains proposed. Their original numbering is kept there so the promoted report's
provenance stays readable.

### Superseded proposal text


1. **P1 — The ledger observation is only admissible after a verification.** Measured: the repair
   round's implementation moved the open set **145 → 145, `left(n)` = 0**, which reads exactly like
   a stall and is not one — findings close on verification, not on implementation. A mode that
   counts stall observations after implementation would terminate on its own success.
   **accept / drop / defer** — costs one rule; without it the stall counter is unsound.

2. **P2 — Durable run state outside the conversation.** The ledger, the decision register and the
   per-lifecycle stage table live in files, not in context, so a context reset or a fresh session
   resumes rather than restarts. This round kept them in `~/claude-evidence/round2-loop/` ad hoc and
   it worked; the mode should require it rather than rely on the driver's habit.
   **accept / drop / defer** — costs writing three files per round; without it a 24 h run cannot
   survive its own context.

3. **P3 — A decision register with a re-test predicate per entry.** Each parked item records not
   only *what* is blocked but the **exact command that decides whether it is still blocked**. That
   is what makes item 8 mechanical instead of a memory exercise.
   **accept / drop / defer** — costs one field per entry; without it "re-test parked cards" is a
   good intention with nothing to run.

4. **P4 — A no-silencing rule stated in the mode itself.** Three times this round an agent could
   have turned a red gate green by widening a baseline for defects in immutable artifacts, and three
   times it declined and recorded instead. That behaviour is currently a property of how the agents
   were briefed, not of the contract. In an unattended run it is the difference between a green
   dashboard and a true one.
   **accept / drop / defer** — costs one clause; without it the mode's own incentive is to silence,
   because a red gate looks like failure to whoever reads the morning summary.

5. **P5 — Every artifact the run writes is a gate input, checked before it is committed.** Measured:
   three lifecycle artifacts shipped with corpus defects this round because the corpus rules had
   just been moved off the staged path, and the integrator's own report was caught by the
   immutability guard when it tried to repair itself. The mode should state that a round's own
   output is a subject of its gates, not only its input.
   **accept / drop / defer** — costs a re-run per artifact; the alternative is permanent defects in
   immutable files, measured three times in one night.

6. **P6 — No stage may gate on wall clock.** The same unchanged module measured 292.3, 158.8, 101.5
   and 111.5 seconds across four runs on this host. A mode that decides anything from elapsed time
   decides it from host contention.
   **accept / drop / defer** — costs nothing; prevents a whole class of false attribution.

7. **P7 — The parked-delivery read uses the cherry-pick annotation, not `merge-base`.** Measured:
   21 branches read as "unmerged, 1 ahead" and all 21 were content-integrated; `git merge-base` says
   nothing useful after a cherry-pick, while the `-x` annotation is decisive.
   **accept / drop / defer** — costs one corrected command in the progress measure; without it the
   mode reports parked work that does not exist.

8. **P8 — The mode declares its own agent tiers from the guide's plan.** Directly connects item 1 to
   the mode: a continuous run launches many agents, and the measured default was to ignore the plan
   23 times out of 23. If the mode is where long runs are specified, it is where honouring the plan
   belongs.
   **accept / drop / defer** — costs the mode a dependency on item 1's reading; without it item 1 is
   a report nobody acts on.

## Open questions

All three were answered by the operator on 2026-09-04 and moved into `## Asked for` as items 10, 11
and 12. Retained below struck through for provenance.

- ~~**What is "aż do skutku" (until done) in a checkable form?**~~ Item 4 asks for a terminator that
  fires; items 2 and 7 ask for 24 h+ until done. The toolkit's existing terminators are a severity
  floor, a stall, a gate and a round bound. Is "done" the floor being met with the decision register
  non-empty, or something else? The mode cannot promise "until nothing is open" — measured
  unreachable, and this round closed 46 refs while opening 17.
- **Should the mode be allowed to run `guide-me` more than once** — for instance whenever the
  decision register grows past some size — or strictly once at the end as asked?
- **What happens when a parked item self-unblocks after the final `guide-me`?** Does the run reopen,
  or does it stop and say so?

## Out of scope

- Any disposition of the four decisions already pending in
  `~/claude-evidence/round2-loop/DECISIONS-FOR-OPERATOR.md`. This specification designs the register;
  it does not answer its entries.
- Changing what the existing four terminators mean. The mode composes them; it does not redefine
  them.
- The gate-reader scoping class (`…-0800-gate-readers-run-whole.md`) — already an independent
  source report with its own guide in flight.
