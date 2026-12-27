# Review Cycle — scheduling the next invocations

On-demand procedure for `review-cycle/SKILL.md` → `## Scheduling the next invocations`. Read it when
that step runs. It answers one question: of the work this cycle already owes, what may start now,
in what order, and why was everything else left out. It decides ordering only. It starts nothing,
closes nothing, and writes no artifact, cache, or state.

Guides compose *waves* by reasoning tier and file ownership; that is the intra-attempt question and
`impl-guide` owns it. This is the inter-invocation question: whether a whole `/start-impl`,
`/impl-verify` or `/outcome-review` may begin beside another.

## Inputs

| Input | Where it comes from |
|---|---|
| candidate invocations | the owed next action of every guide this cycle has in flight, plus any IV/EFF guide already admitted |
| launch eligibility | `round_close.py resume` and the admission of the named launch |
| declared card scopes | each candidate guide's own cards' `#### Scope` → `Files` and `New files` lines |
| work in flight | the invocations already running, with the declared scopes they hold |
| serialisation rule | `references/runtime-execution.md` → `## Cross-invocation concurrency` |

## Step 1 — enumerate candidates

Enumerate each guide's owed implementation/verification candidate. Write exact invocations.
Never invent work for a guide the
cycle has not admitted.

## Step 2 — check launch eligibility

Run `round_close.py resume` with the exact guide, verification head and live ledger. Use its
`next_action`, `repair_selection`, `repair_invocation` and open target refs. Use
`repair-preflight` to check a repair. For verification and outcome, note the inputs for
`launch-verify` or `launch-outcome`; call that tool only when dispatching the chosen candidate.
Mark a refused candidate `not legal yet`; quote the reason and name the tool that gave it.

## Step 3 — derive conflict from the declared card scopes

For writers or measurements sharing a mutable checkout, two candidates conflict when the union of
their cards' declared `Files` and `New files` paths
intersects, and a candidate conflicts with work in flight by the same test. Read the paths from the
guides; never infer them from a diff, a directory, or a recollection.

A conflict is an ordering fact, not a rejection: the conflicting candidate is ranked after the one
it collides with, and stays in the schedule.

## Step 4 — apply the serialisation rule

`references/runtime-execution.md` → `## Cross-invocation concurrency` separates tree/HEAD collision,
which isolation cures, from machine contention, which it does not. A candidate that is legal and
file-disjoint but whose gate block would run beside another gate block is still ordered behind it.

## Step 5 — print the schedule

One table, every candidate present, ranked candidates first. A candidate that is not scheduled
carries exactly one of three reasons. The three are distinct and are never collapsed into
one "skipped":

| Reason | Means | What happens to the candidate |
|---|---|---|
| `not legal yet` | resume or launch admission names a blocker | left out of this schedule; it returns when its evidence exists |
| `legal but conflicting` | a declared card scope overlaps a higher-ranked candidate or work in flight | kept, ranked later |
| `deliberately serialised` | legal and disjoint, but its gate block cannot share this machine | kept, ranked behind the running gate block |

Worked example — three candidates, one refused by the contract, one sharing a file with work in
flight, one clean:

| Rank | Candidate | Reason |
|---|---|---|
| 1 | `/impl-verify docs/impl-guides/a-guide.md docs/impl-guides/a-guide-impl-report-20260902-1200.md` | `deliberately serialised` — legal and disjoint; its gate block starts when the running one finishes |
| 2 | `/start-impl docs/impl-guides/b-guide.md IMPL-4` | `legal but conflicting` — its declared scope shares `references/runtime-execution.md` with rank 1 |
| — | `/start-impl docs/impl-guides/c-guide.md IMPL-9` | `not legal yet` — `round_evidence.py repair-preflight` reports that the exact card is outside the repair selection |

## Edge cases

- **Exactly one phase-legal candidate.** Print a one-row schedule. A single candidate is still a
  decision that was made, and an empty print hides it.
- **Zero phase-legal candidates.** Print the reason per rejected candidate. Never print an empty
  schedule with no explanation.
- **Two candidates sharing one declared path.** Both are
  `legal but conflicting`; the schedule orders them and drops neither.
- **A candidate the launch refuses.** It stays refused after scheduling. A schedule that runs one
  is invalid, whatever its rank would have been.
- **A candidate whose guide declares no card scopes.** Treat it as conflicting with everything until
  its guide declares them; an unread scope is not a disjoint one.

## Budget amendments and gate resumption

Read this section when a round continues under an operator budget amendment or a Global-gate
resumption act.

- **Budget amendment.** `observe`, `resume` and `repair-preflight` each take the same repeated
  `--budget-amendment` paths; `round_close.py repair-preflight` is `round_evidence.py
  repair-preflight` under one argument declaration. Check `budget_amendments`, `round_bound`,
  `stall_window` and `next_attempt` in resume JSON. The decisions preserve spent rounds and grant
  no launch.
- **Resumption after a failed verification.** An act is one `## RESUME-nn` section with `Status`
  `approved`, `Kind` `global-gate-resumption-v1`, `Scope`, `Guide`, `Round bound`, `Failed global
  checks`, `Operator message`, and `Blocked verification` and `Latest implementation`, each with its
  own `… commit` and `… SHA256` line. Scope `same guide; all unverified cards; no imported verdicts`
  re-evidences every unverified card; `same guide; dirty cards; verdicts kept for a gate declared
  after the stop` keeps the blocked report's verdicts. Commit it after the blocked report and pass
  it as `--global-gate-resumption`.
- **`pre-verify-global-gate-resumption`.** When the same-head host gate stops a round before any
  verification of the attempt, there is no blocked report to bind. The operator's
  `global-gate-resumption-v1` act then omits `Blocked verification`, or writes
  `none — pre-verify stop`, and binds the committed `Blocked terminal ledger` with its commit and
  SHA-256 beside `Latest implementation`. Use the hand-written
  stop below before a verification of the attempt is committed.
  Pass the act as `--global-gate-resumption` to `observe` for the stopped round's row, then to
  `resume` and `repair-preflight`. No verdict is imported, every earlier verified card is kept, and
  the next round re-evidences each unverified card; its reports name the unchanged head and the
  act. A spent bound needs a committed budget amendment first. A guide's first attempt records head
  `none`: `resume` and `repair-preflight` then take `--verification none`, or a replan's source
  head. The resumed round's writers reserve with the act as execution-budget `feedback`, a fresh
  attempt under the guide's limit, beside the stopped attempt's own `--verification`, if any.
  `prepare` records the act as the run's `resumes`, so `close-round --final` reads only the
  resumed round's runs; `prepare --verification none` reads as no `--verification`.

## Hand-written pre-verify stop

Commit a `*-terminal-ledger-YYYYMMDD-HHMM.md` handover with these five unindented lines outside
any fence. Use the actual implementation report, its prior verification head (or `none`), and
the failed checks in this order: full regression, quality gates, holistic audit. Record any
unadmitted writer ref, affected paths and reason beside the handover. Keep passing the live
register to resume.

```text
stop_reason: global gate
phase_at_stop: verify
latest_impl_report: docs/impl-guides/example-impl-report-20260101-1100.md
verification_chain_head: none
failed_global_checks: full regression, quality gates
```

Commit the approved act binding the exact ledger path, commit and SHA-256, with the same
failed checks and Latest implementation. Observe the stop with that act as described above.
For the example's first-attempt stop, continue with:

```bash
python3 <resolved-toolkit>/tools/round_close.py resume --root <repo> --guide <guide> --verification none --ledger <live-ledger> --global-gate-resumption <decision-path#RESUME-nn>
```
