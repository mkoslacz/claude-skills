# Cycle plan — delivery — merged-review-v5 Node gate target IV

**Toolkit version:** 12.0.1
**Generated:** 2026-09-02 10:23:21
**Parent cycle:** docs/impl-guides/review-cycle-delivery-20260902-1023.md
**Commit:** e71907ac492c1fb0f95341d7b06fcd9959c76922 — docs: re-compose the recovery waves by colouring the conflict graph [IMPL-1..7]
**Entry artifact:** docs/impl-guides/merged-review-v5-impl-guide-20260901-1244-verify-report-20260901-1551-impl-guide-20260901-1813-verify-report-20260901-2152-impl-guide-20260901-2232.md
**First guide:** docs/impl-guides/merged-review-v5-impl-guide-20260901-1244-verify-report-20260901-1551-impl-guide-20260901-1813-verify-report-20260901-2152-impl-guide-20260901-2232.md
**Goal doc:** none — not adopted; see `## Goal package and activation`
**Severity floor:** low
**Start profile:** default
**Execution mode:** run
**Loop driver:** direct phase driver
**Goal loop available:** no

## Scope

The operator named an exact committed implementation guide and asked for it to be driven to
completion. That is a `delivery` entry resumed from committed evidence, not a new planning request.

The named guide carries exactly one card, `IMPL-1`, over the single target `IV-nn` that
`docs/impl-guides/merged-review-v5-impl-guide-20260901-1244-verify-report-20260901-1551-impl-guide-20260901-1813-verify-report-20260901-2152.md`
emitted in its holistic regression audit. The guide is unattempted: no implementation report and no
verification report names it, its `State` is `planned`, and its `Next` is still a `/start-impl`.
This cycle's fixed target lineage is therefore that one ref and nothing else.

**Target lineage (1 ref, open at emission):**

| Card | Target source ref | Severity | State |
|---|---|---|---|
| `docs/impl-guides/merged-review-v5-impl-guide-20260901-1244-verify-report-20260901-1551-impl-guide-20260901-1813-verify-report-20260901-2152-impl-guide-20260901-2232.md#IMPL-1` | `docs/impl-guides/merged-review-v5-impl-guide-20260901-1244-verify-report-20260901-1551-impl-guide-20260901-1813-verify-report-20260901-2152.md#IV-01` | ❌ crit. | not attempted |

The ordered original root for outcome measurement is that same verification report; it is the
guide's sole `Source`. `docs/audits/merged-review-v5.md` belongs to an ancestor guide's root set and
is not a root of this cycle.

## The target finding does not reproduce, and that is recorded before any work starts

`references/review-lifecycle.md` → `### Re-measuring an aged ref` requires a target ref to be
re-measured with the finding's **own** published observable at the point the set is read, and this
cycle did that before planning anything. The readings below were taken at
`e71907ac492c1fb0f95341d7b06fcd9959c76922` on a clean tracked tree, Node 22 first on `PATH`.

| Observable | Value at emission | Value at this emission |
|---|---|---|
| `IV-01`'s own `Read how` — `node --test test/comments/panel-controls.test.js` under a 120 s wall bound | `rc=137 ok=1` | `rc=0 ok=6` |
| `cd design-prototype/tools && npm run test` | exit 1, `NODE_TEST_BUDGET_EXCEEDED` after 1,200,000 ms, stopping after `ok 96` | **rc 0**, `# tests 371 / # pass 366 / # fail 0 / # skipped 5`, 86.6 s wall |
| `cd design-prototype/tools && npm run test:coverage` | exit 1, `COVERAGE_CHILD_TIMEOUT` after 300,000 ms | **rc 0**, 21.5 s wall |
| `node --test test/comments/panel-controls.test.js`, unbounded | never completes | rc 0, `# tests 6 / # pass 6 / # skipped 0`, 32.1 s |

The five skipped tests in the full run are the Firestore-emulator cases at `ok 51`, `ok 72`, `ok 87`,
`ok 88` and `ok 89`. All four browser-backed `panel-controls` tests **executed** — `ok 98`, `ok 99`,
`ok 100`, `ok 101`, none carrying `# SKIP` — so the gate is not passing by skipping the work.

`IV-01`'s attributed cause is falsified, not merely unreproduced. The finding states that an
installed-but-unlaunchable Chrome never reaches the four `t.skip` guards and that each browser-backed
test therefore burns its full `BROWSER_TEST_TIMEOUT_MS` of 300,000 ms. On this host the default
selection launches, drives and closes: six of six tests pass in 32.1 s with zero skips and no
`CHROME_PATH` set.

A confound was found and is named rather than left implicit. The first re-measurement of the `Read
how` in this cycle returned `rc=137 ok=3` while `tools/concurrent_test_run.py` was running 47 worker
processes alongside five research agents, at load average 93; one browser test took 63,148 ms under
that load against roughly 8 s unloaded. `quality/run-node-tests.js` records its own sizing window as
"load average 6.6 at the start", and the two whole-command runs it was sized from were rc 0 at 139 s
and 246 s. Contention of that shape reproduces the reported symptom, and no evidence in the source
verification report establishes what the machine was doing when its reading was taken. That is an
alternative explanation consistent with every recorded number; it is **not** a measurement of that
session and this plan does not claim it as one.

**This changes no route, and the reason is a rule rather than a preference.**
`references/review-lifecycle.md` → `## Finding decisions` states that a rejection "closes only work
no active guide plans" and that `landed` "closes a finding no card planned"; `finding_guard.py`
enforces both (`:2147`, `:2227`). `IMPL-1` is a live card planning `IV-01`, so **no decision row of
any of the three words can close it**, and `landed` additionally requires a `Delivery commit` that
does not exist because no work was done. The single remaining closure is an independently `verified`
card. The cycle therefore runs its ordinary course, and the falsified premise is carried into the
implementation report's `## Deviations from plan` instead of into a decision nobody may write.

The card survives that correction on its own terms. Its change — proving a launch instead of testing
a path — is sound independently of whether this host is the broken one, its Definition of Done is
measurable either way, and its own edge cases already state the working-host claim explicitly: "A
host whose Chrome launches and closes inside the preflight bound runs all four browser-backed tests
to completion, and none of them is skipped." What does not survive is the guide's **urgency** claim,
that "until this lands, every delivery round pays the twenty-minute fail-closed kill". Measured
today the whole Node block costs 108.1 s, so that cost is not being paid and no other delivery is
waiting on this one.

## Goal package and activation

No Goal package is created or adopted, and this follows a committed fail-closed precedent on this
exact lineage rather than a preference.
`docs/impl-guides/review-cycle-delivery-20260901-1532.md` — the plan for chapter 1 of the guide this
chain descends from — records that adoption was refused because
`docs/impl-guides/merged-review-v5-impl-guide-20260901-1244-impl-report-20260901-1411.md` is already
committed and immutable carrying `Goal doc: none` and `Parent cycle: none`, and because
"`impl-verify`'s invocation contract fails closed unless the guide, the goal doc or parent plan, and
the implementation report agree byte-for-byte on that five-value tuple."

Every guide in this chain carries the same absence: `…-1244.md`, `…-1813.md` and the entry guide
`…-2232.md` each lack `**Goal doc:**`, `**First guide:**` and `**Parent cycle:**` rows entirely.
Minting a goal doc now would introduce a tuple the entry guide itself does not carry, against the
one contract the predecessor plan already measured as fail-closed. The loop is driven directly
through `references/prototype-delivery-phase-machine.md`. `Goal loop available: no`.

## Steps
| # | Step | Invocation | Fresh session | Notes |
|---|---|---|---|---|
| 1 | package | this plan, against the exact existing guide | no | executed; no goal-doc, per `## Goal package and activation` |
| 2 | implement | `begin_implementation_attempt` on the exact guide and `IMPL-1`, then `/start-impl docs/impl-guides/merged-review-v5-impl-guide-20260901-1244-verify-report-20260901-1551-impl-guide-20260901-1813-verify-report-20260901-2152-impl-guide-20260901-2232.md IMPL-1` | no | admission before agents; initial attempt, so no third argument |
| 3 | verify | `/impl-verify {this guide} {newer impl report}` | yes | protected independent admission; newer exact implementation evidence required |
| 4 | measure | `/outcome-review docs/impl-guides/merged-review-v5-impl-guide-20260901-1244-verify-report-20260901-1551-impl-guide-20260901-1813-verify-report-20260901-2152.md {closing chain head}` | yes | legal only after cumulative clean |
| 5 | re-plan if target work remains | `/impl-guide {newest exact *-verify-report-*.md} low` | no | only for an emitted target `IV-nn`; replaces the current guide and resumes at step 2 |

`{PROFILE}` is the empty suffix throughout: Start profile is `default`.

## Runtime checkpoints
| Value | Resolution |
|---|---|
| source report | `docs/impl-guides/merged-review-v5-impl-guide-20260901-1244-verify-report-20260901-1551-impl-guide-20260901-1813-verify-report-20260901-2152.md`, exact at emission |
| baseline commit | `e71907ac492c1fb0f95341d7b06fcd9959c76922`; `git cat-file -t` returned `commit` |
| current guide | the entry guide, exact at plan emission; replace after every re-plan |
| Goal package identity | none — direct phase driver, per `## Goal package and activation` |
| start profile | `default`; the sole card is `high`, so nothing carries a promoted projection |
| pending implementation attempt | admission printed before agents; `none` once its report is accepted |
| original roots | the single verification report named above; never a projection |
| resume artifact | the entry guide |
| resumed phase/evidence | `implement`; the guide is unattempted, so there is no chain to replay |
| cost | per executable `/start-impl` → fresh-verify attempt; both guide execution waves stay inside round 1 |
| invocation interface | open — named interface cards independently verified, phase tests green |

## Termination
| Element | Value | Where it comes from |
|---|---|---|
| progress measure | refs leaving the global open set between `O(n)` observations | this plan |
| stall window K | 2 | goal-loop default |
| round bound | 5 implementation → fresh-verify attempts, cycle-wide; no round spent at emission; block only before `/start-impl` attempt 6 | this plan |
| severity floor | low | the guide's `Severity filter: low` |
| subject recurrence | measured per entering ref from the first `O(n)` observation onward | `impl-guide` Step 1 |
| success | the one target card cumulatively `verified`, no open target `IV-nn`, all global gates complete, the single root measured by `/outcome-review` against the clean chain head, and a drained effect queue | this plan |

Success is scoped to the one target ref. The other 176 open refs remain reported and open; they are
not a success condition and adopting one would fire the scope gate.

## Open set at emission
`O(0)` holds 177 refs; `python3 references/finding_guard.py open --root .` prints them all, and its
first line reads `open findings: 177 / 879`. State distribution: 88 `verification open`, 75
`unplanned`, 14 `not attempted`. The target subset at emission is exactly one ref:

| Ref | State | Severity | Target scope |
|---|---|---|---|
| `docs/impl-guides/merged-review-v5-impl-guide-20260901-1244-verify-report-20260901-1551-impl-guide-20260901-1813-verify-report-20260901-2152.md#IV-01` | not attempted | ❌ crit. | yes |

Every other open ref is legacy integrity evidence outside this cycle's planning scope. Two of them
are recorded here because they were re-measured during this cycle's intake and a later reader would
otherwise re-derive them:

- `docs/impl-guides/merged-review-v5-impl-guide-20260901-1244-verify-report-20260901-1551.md#IV-02`
  is a **defective finding**, not work. Its sole observable reads a committed immutable guide, and
  re-running its exact `Read how` at this commit returns `78 ['execution plan has no wave assignment
  table']`, identical to its `Value at emission`. Its own recommendation forbids the only change
  that could move it ("never an edit"), so the reading can never move.
  `references/review-lifecycle.md:288` rules that inadmissible: "committed lifecycle artifacts are
  only baseline, never the sole observable. Otherwise the finding is defective and `outcome-review`
  reports it." No card is planned for it here.
- `docs/audits/operator-findings-20260902-0734-replan-strands-dirty-cards.md#OP-01` names three
  stranded card identities, not four: `…-1244.md#IMPL-2`, `#IMPL-7` and `#IMPL-77`. The string
  `IMPL-79` does not occur in that report, and
  `…-verify-report-20260901-2152-impl-guide-20260901-2232.md:15` asserts the opposite for it —
  "`IMPL-79`, which that verification left `partial`, stays with its own guide and its
  three-argument repair form." Whether the second replan stranded it too is an unmeasured extension
  of OP-01's mechanism, and this cycle neither plans it nor asserts it.

## Operator gates
| Gate | What pauses the loop | What it asks |
|---|---|---|
| proposed decision row | a `rejected`, `discharged`, or `landed` row a skill proposes | confirm or decline, per ref |
| version bump | `CHANGELOG.md` or `version.txt` would change | approve or decline the release act |
| scope change | `entered(n)` contains a ref outside the one-ref target lineage | include it or leave it outside; never card it first |
| decision-needed card | the guide marks a card as needing a decision | answer the card's exact question |
| non-converging subject | recurrence reaches the recorded threshold | decide whether to change scope or stop |

No gate fires at emission. The decayed target finding is expressly **not** a proposed decision row:
as recorded above, the guard refuses all three decision words while `IMPL-1` plans `IV-01`, so there
is nothing for the operator to confirm or decline and the loop does not stop to ask.

## Cost

No round is spent at emission.

- Round 1: `/start-impl` with one agent over one card, plus one fresh no-history verification.
  `attempt_cost(1) = 2 + 1 = 3` sessions.
- Each dirty repair round: `attempt_cost = 2 + implementation_agents(round)`; the agent count is
  resolved at the pre-implementation checkpoint from the exact repair selection, never invented here.
- Outcome: 1 fresh session for the single ordered original root, run only after cumulative clean.
- `bytes(guide)`: 15,442 B (`wc -c` on the entry guide). No byte ceiling applies.

Measured gate wall clocks at this commit, for the rounds that follow: `python3
tools/concurrent_test_run.py` 352.9 s under contention (1920 tests, 47 modules); `npm run test`
86.6 s; `npm run test:coverage` 21.5 s. Tokens and money are `unavailable` from this runtime.

## Iteration ledger — one row per open-set observation, accumulated for one terminal artifact
`Iter` is the `O(n)` observation, never the delivery-round counter. The accumulated rows are written
exactly once, at the terminator, to
`docs/impl-guides/review-cycle-delivery-20260902-1023-ledger-YYYYMMDD-HHMM.md`, and never appended
to this plan.

| Iter | Delivery round | Phase | exact O(n) | exact left(n) | exact entered(n) | exact target subset | Current guide | Round cost | Progress | Gate | Terminator |
|---|---|---|---|---|---|---|---|---|---|---|---|
| 0 | 0/5 | implement | 177 refs, enumerated by `finding_guard.py open --root .` at `e71907a` | — (emission) | — (emission) | the 1 ref above | `docs/impl-guides/merged-review-v5-impl-guide-20260901-1244-verify-report-20260901-1551-impl-guide-20260901-1813-verify-report-20260901-2152-impl-guide-20260901-2232.md` | none spent | baseline | none fired | none |
