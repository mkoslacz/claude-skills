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
| phase legality | `references/review-cycle-phase-contract.py`, called — never paraphrased |
| declared card scopes | each candidate guide's own cards' `#### Scope` → `Files` and `New files` lines |
| work in flight | the invocations already running, with the declared scopes they hold |
| serialisation rule | `references/runtime-execution.md` → `## Cross-invocation concurrency` |

## Step 1 — enumerate candidates

Enumerate each guide's owed implementation/verification candidate. Write exact invocations.
Never invent work for a guide the
cycle has not admitted.

## Step 2 — derive legality by calling the contract

Call the tools and the phase contract; do not restate their rules. For a guide with committed
reports, `round_close.py resume` reads what may run next (`phase`, `next_attempt`,
`repair_invocation`, `next_action`, and its open target refs), and `round_close.py repair-preflight`
admits or refuses a repair attempt. `/impl-verify` is legal on the newest implementation report when
`phase` reads `verify`. Where you call the contract directly, evaluate each candidate on its own
disposable replay or deep copy of the current machine. In particular, `enter_outcome`
and `begin_next_outcome` mutate admissions or queues: candidate evaluation must never call them on
the live machine. Apply the real admission to that machine only when dispatching the chosen action:

- `select_repair_cards` — the exact dirty card selection a repair attempt may carry.
- `plan_implementation_invocation` — whether a `/start-impl` is legal, and its exact form.
- `enter_outcome` and `begin_next_outcome` — cumulative-clean closing admission and complete root
  coverage.

A call that returns an invocation makes its candidate legal. A call that raises
`ContractViolation` — `EvidenceViolation`, `ScopeViolation`, or `TransitionViolation` — makes it
`not legal yet`, and the printed reason quotes that exception verbatim and names
`references/review-cycle-phase-contract.py` as the refuser. The scheduler never re-decides a
refusal, softens it, or schedules around it.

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
| `not legal yet` | the phase contract raised on it | left out of this schedule; it returns when its evidence exists |
| `legal but conflicting` | a declared card scope overlaps a higher-ranked candidate or work in flight | kept, ranked later |
| `deliberately serialised` | legal and disjoint, but its gate block cannot share this machine | kept, ranked behind the running gate block |

Worked example — three candidates, one refused by the contract, one sharing a file with work in
flight, one clean:

| Rank | Candidate | Reason |
|---|---|---|
| 1 | `/impl-verify docs/impl-guides/a-guide.md docs/impl-guides/a-guide-impl-report-20260902-1200.md` | `deliberately serialised` — legal and disjoint; its gate block starts when the running one finishes |
| 2 | `/start-impl docs/impl-guides/b-guide.md IMPL-4` | `legal but conflicting` — its declared scope shares `references/runtime-execution.md` with rank 1 |
| — | `/start-impl docs/impl-guides/c-guide.md IMPL-9` | `not legal yet` — `plan_implementation_invocation` raised `EvidenceViolation`, per `references/review-cycle-phase-contract.py` |

## Edge cases

- **Exactly one phase-legal candidate.** Print a one-row schedule. A single candidate is still a
  decision that was made, and an empty print hides it.
- **Zero phase-legal candidates.** Print the reason per rejected candidate. Never print an empty
  schedule with no explanation.
- **Two candidates sharing one declared path.** Both are
  `legal but conflicting`; the schedule orders them and drops neither.
- **A candidate the contract refuses.** It stays refused after scheduling. A schedule that runs one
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
- **`pre-verify-global-gate-resumption`.** When the same-head host gate stops a round before any
  verification of the attempt, there is no blocked report to bind. The operator's
  `global-gate-resumption-v1` act then omits `Blocked verification`, or writes
  `none — pre-verify stop`, and binds the committed `Blocked terminal ledger` with its commit and
  SHA-256 beside `Latest implementation`. The ledger's frozen handover must record
  `stop_reason: global gate`, `phase_at_stop: verify`, that implementation, its verification-chain
  head and the act's failed global checks, and no verification of the attempt may be committed.
  Pass the act as `--global-gate-resumption` to `observe` for the stopped round's row, then to
  `resume` and `repair-preflight`. No verdict is imported, every earlier verified card is kept, and
  the next round re-evidences each unverified card; its reports name the unchanged head and the
  act. A spent bound needs a committed budget amendment first. A guide's first attempt records head
  `none`: `resume` and `repair-preflight` then take `--verification none`, or a replan's source
  head. The resumed round's writers reserve with the act as execution-budget `feedback`, a fresh
  attempt under the guide's limit, beside the stopped attempt's own `--verification`, if any.
  `prepare` records the act as the run's `resumes`, so `close-round --final` reads only the
  resumed round's runs; `prepare --verification none` reads as no `--verification`.
