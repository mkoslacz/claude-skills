*plumbrule v12.0.1*

# Implementation guide — the unattended run: its contract, its tiers, and what it never measured

**Toolkit version:** 12.0.1
**Source:** `docs/audits/merged-review-v7.md`, `docs/audits/operator-findings-20260904-0840-continuous-mode.md`, `docs/audits/operator-findings-20260904-0932-tier-enforced-at-the-wave.md`, `docs/audits/operator-findings-20260904-1133-retrospective-blind-spots.md`
**Generated:** 2026-09-04 12:16:44 CEST
**Severity filter:** medium
**Start profile:** default
**Target:** /Users/botmateusz/workspaces/claude/claude-skills
**Base commit:** `c80cc7beaf9289e9ffae8320246659eab907885a`

## What this guide carries

All six active rows of `docs/audits/merged-review-v7.md` clear the `medium` floor — three `high`,
three `medium` — and all six become cards. The merge report is presentation only, so every card
binds to its **original** `path#finding-ID`, never to a merge row.

Nothing was proposed for rejection and nothing is proposed as `landed`: all six readings were
re-run verbatim at this guide's base and every one returns its emission value unchanged, so no
finding's work has already gone in by a direct commit.

**Subject-recurrence count (impl-guide Step 1.7).** Each of the four subjects was walked back
through its lineage:

- *The tier a plan assigns is never compared to the tier launched* (`…-0840#OP-01`,
  `…-0932#OP-01`). One prior cycle touched the neighbourhood: `IMPL-86` of the merged-review-v6
  round made tier an agent property so a wave can hold mixed tiers, and it converged — the plan
  measured in the overnight run resolved `economy`/`standard`/`high` correctly. A second,
  `merged-review-v5-impl-guide-20260901-1818.md` (the `## Step 2` rung card), gave a *cardless*
  fan-out agent a resolved rung, and it converged too. Neither named this subject: both are about
  what tier to resolve, none about whether the launch used it. **Zero prior cycles on this
  subject.** No gate.
- *A written contract for running unattended* (`…-0840#OP-02`). No prior cycle. The four
  terminators exist and are not this subject.
- *No skill owns adding scope to a running cycle* (`…-0840#OP-03`). No prior cycle.
- *Duration recorded beside a contention indicator* (`…-1133#OP-01`). One prior cycle built the
  **consumer** — `IMPL-66`..`IMPL-70` of `merged-review-v5-impl-guide-20260901-1151.md` created
  `references/tests-review-areas.md` and its per-test-economics section — and converged. The
  producer half, which this guide plans, was never named. **One prior cycle, adjacent subject.**
  No gate.
- *A lens that classifies a guard failure by structural class* (`…-1133#OP-02`). No prior cycle;
  the classification itself was produced this morning.

No arm of the recurrence gate fires, so no operator question is owed on it.

## Concurrent delivery hazard — read before `/start-impl`

`docs/impl-guides/merged-review-v6-impl-guide-20260903-2234-verify-report-20260904-0305-impl-guide-20260904-1204.md`
was committed twelve minutes before this guide, is still `planned`, and owns four files this guide
also owns:

| File | That guide's card | This guide's card |
|---|---|---|
| `tools/concurrent_test_run.py`, `tests/test_concurrent_test_run.py` | its `IMPL-1` | this guide's `IMPL-5` |
| `tests/test_runtime_execution_contract.py` | its `IMPL-4` | this guide's `IMPL-2` |
| `start-impl/SKILL.md` | its `IMPL-5` | this guide's `IMPL-2` |
| `CLAUDE.md` | its `IMPL-6` | this guide's `IMPL-4` |

A `- Blocked by:` declaration cannot cross a guide boundary, so the constraint is stated here
instead: **the two guides must not be executed concurrently.** Whichever runs second re-derives
its own file lists and its own recorded readings against the tree the first one left, and reports
any divergence in `## Deviations from plan` rather than assuming this guide's text still holds.

## Test baseline, and why it is not measured at this base

The newest recorded whole-tree measurement is `Ran 2506 tests in 333.4s across 51 modules (2
failed)` from `python3 tools/concurrent_test_run.py` with Node 22 on `PATH`, at
`8528e24c9442c741b95e441cfbc0e20930bab222` — **16 commits behind this guide's base**, and nine of
those commits changed test modules. It is recorded on every card as the last known figure and is
explicitly *not* a claim about this base. `/start-impl`'s `## BEFORE YOU START` step 4 re-measures
it at its own base; no card's Definition of Done is pinned to the number.

The two red modules are `tests.test_report_content_contract` and
`tests.test_gate_reader_scope_contract`, both red over defects of immutable artifacts, both
operator-reserved. **No card here widens or creates a baseline for either, and no card's Definition
of Done depends on either being green.**

---

## New Patterns This Guide Introduces

| Pattern | Created by | Location | Used by |
|---------|-----------|----------|---------|
| Matrix-free assigned-versus-launched tier comparison, and the per-agent resolution record it compares against | IMPL-1 | `tools/tier_honouring.py` | IMPL-2, IMPL-3 |
| A persisted gate-timing record: duration and a contention indicator sampled at the same moment | IMPL-5 | `tools/concurrent_test_run.py` and its JSON Lines log | IMPL-6 |
| The continuous-mode contract as one conditionally-cited reference rather than mandatory-path prose | IMPL-3 | `references/continuous-mode.md` | IMPL-4 |

**Note:** IMPL-1 creates the mechanism IMPL-2 enforces and IMPL-3 cites, so it runs alone in its
workstream in wave 1. IMPL-5 creates the record IMPL-6 consumes.

---

### IMPL-1: A matrix-free comparison of the tier a plan assigned against the tier an agent was launched at

**Source:** `docs/audits/operator-findings-20260904-0840-continuous-mode.md#OP-01`
**Severity/Priority:** high
**Workstream:** A — Tier honouring
**Wave:** 1
**Reasoning tier:** high
**Test baseline:** `Ran 2506 tests in 333.4s across 51 modules (2 failed)` — `python3 tools/concurrent_test_run.py` with Node 22 on `PATH`, recorded at `8528e24c9442c741b95e441cfbc0e20930bab222`, 16 commits behind this guide's base `c80cc7beaf9289e9ffae8320246659eab907885a`; re-measure at the executing base. The two red modules are `tests.test_report_content_contract` and `tests.test_gate_reader_scope_contract`, both operator-reserved and out of scope.

#### Context

A guide's execution plan resolves a tier per agent. The overnight run launched **23 of 23** agents
at one literal: twelve carried a plan-assigned tier (six `high`, four `high (resolved from
standard)`, two `standard`) and eleven — repair, report and verification agents — had no card and
so no tier was consulted at all. The machinery is not broken; nothing reads the two halves
together.

Both halves already exist and are already parsed, in two places that cannot see each other:

- The **launch record**. `tools/protected_runtime_record.py` reads each agent's `agent-*.jsonl`
  through `ClaudeNativeRecordAdapter` — `_records`, `_first_text`, `_nested`, `message.model` and
  the top-level `effort` — and exposes them as `accepted_model` / `accepted_effort` for verifier
  admission. That is a different purpose and it is the reason the reading is available.
- The **plan**. `tests/test_runtime_execution_contract.py` already parses agent lines and card
  metadata: `agent_entries_by_wave`, `REASONING_FIELD`, `single_named_value`, `TIER_WORDS`,
  `implementation_card_assignments`, `execution_plan_card_assignments`. It lives in a test module,
  so no tool can call it and no orchestrator can run it.

The hard constraint is that **there is no tier-to-model table to compare against, and building one
is forbidden**. `references/runtime-execution.md` `## Step 2` states the rule in its own words:
`high` maps to "the strongest generally available option", and "Enumerate the accepted values at
run time; do not carry a list in this file." A tool that hardcoded `high → <some model>/xhigh`
would be the duplicated matrix `CLAUDE.md` forbids, and it would go stale the first time the
adapter's options change. This card's whole design problem is comparing the two halves without
one.

#### Reading at guide time

`Read how` (copied verbatim from the source report; run from the repository root):

`python3 -c "import pathlib,re;ps=list(pathlib.Path('.').glob('*/SKILL.md'))+list(pathlib.Path('references').glob('*.md'))+list(pathlib.Path('tests').glob('*.py'));g=lambda p:p.read_text(encoding='utf-8',errors='ignore');pats=[r'tier[^.]{0,80}assigned[^.]{0,80}launch',r'tier[^.]{0,80}planned[^.]{0,80}resolved',r'assigned[^.]{0,80}tier[^.]{0,80}differs',r'planned[^.]{0,80}tier[^.]{0,80}matches'];h=[str(p) for p in ps if any(re.search(x,g(p),re.I) for x in pats)];print({'files_checking_assigned_tier_against_launch':len(h),'control_subprocess_docstring_excluded':'tests/test_scratch_workspace_contract.py' not in h})"`

`Value at emission`: `{'files_checking_assigned_tier_against_launch': 0, 'control_subprocess_docstring_excluded': True}`
— re-run verbatim at this guide's base and unchanged.

The proxy is regex co-occurrence, and it is weak in exactly the direction this card must not
exploit: prose describing the comparison satisfies it while nothing compares anything. The
Definition of Done below, not this reading, is what the card is judged on.

#### What to do

1. Create `tools/tier_honouring.py` as a pure reading: given one exact guide path and an explicit
   set of launch-record paths, return one row per launched agent — agent identity, its cards, the
   assigned tier and start profile, the resolved model, the resolved effort, and a verdict.
2. Reuse `tools/protected_runtime_record.py` for record parsing rather than writing a second
   `jsonl` reader. Where a helper it already has is private, widen it there and keep one parser;
   do not copy it.
3. Move the plan reading into the tool, and have `tests/test_runtime_execution_contract.py` keep
   using the shapes it already documents. Do not invent a third notation for an agent line.
4. **Two matrix-free comparisons, in this order:**
   - **Against a declared resolution.** The launcher records, per agent and *before* launch, the
     `(model, effort)` pair it resolved that agent's assigned tier to. The tool compares that
     declared pair against the launch record's own `message.model` and `effort`. A difference is a
     mismatch that names the agent, the assigned tier, the declared pair and the resolved pair.
     Define the record's schema here (name it, version it) so IMPL-2 has something exact to write.
   - **Against the plan's own distinctions, when no declaration exists.** A plan naming *k*
     distinct tiers across a set of agents whose launch records collapse to fewer than *k* distinct
     `(model, effort)` pairs is a mismatch, and so is any pair of agents carrying different assigned
     tiers and one identical resolved pair. This is the exact shape of the measured failure and
     needs no table at all.
5. Fail closed: a missing declaration, a record missing either coordinate, or an unreadable plan is
   a refusal that names what is missing. Absent evidence never reads as agreement.
6. Add a `report` mode over a completed round: one row per agent for every wave of one guide, plus
   the agreement and mismatch counts. That mode is the reading `…-0840#OP-01` asks for.
7. Launch-record inputs are explicit paths or one explicit directory. No discovery that guesses
   which records belong to which round.
8. Cover it in a new `tests/test_tier_honouring.py`.

Follow the pattern in: `tools/worker_terminal_record.py` for a wave-boundary tool that exits
non-zero naming the worker at fault, and `tools/gate_depth.py` for a reader that refuses an unknown
input by name.

#### Scope

- Files: `tools/protected_runtime_record.py`, `tests/test_protected_runtime_record.py`
- New files: `tools/tier_honouring.py`, `tests/test_tier_honouring.py`
- Dependencies: none

#### Definition of Done

- [ ] `python3 tools/tier_honouring.py report --guide <exact guide> --records <exact dir>` prints one
      row per launched agent carrying the assigned tier, the resolved model and the resolved effort,
      and exits 0 when every row agrees.
- [ ] Reconstructed as a fixture from the overnight round's shape — a plan naming three distinct
      tiers and records carrying one identical `(model, effort)` pair for every agent — the tool
      exits non-zero and names each mismatching agent, its assigned tier and both resolved
      coordinates.
- [ ] An agent with no card in the plan is reported as carrying no assigned tier: neither an
      agreement nor a mismatch, and never dropped from the output. Eleven of the twenty-three
      measured agents are that shape.
- [ ] The module names no vendor model string and no effort value, asserted by a test: the tier to
      coordinate mapping stays in `references/runtime-execution.md`, enumerated at run time.
- [ ] Existing tests pass; new tests cover the change; `python3 -m ruff check .`, `python3 -m ruff
      format --check .` and `python3 -m mypy` pass.

#### Edge cases

- A plan whose agents all carry one tier, launched at one pair, is agreement — the collapse rule
  fires only when the plan names two or more distinct tiers.
- A record carrying a model but no effort refuses and names `effort`; it never falls back to
  comparing the model alone.
- A launch record whose agent cannot be matched to any plan agent is reported as unmatched, and the
  run's verdict is a refusal rather than a silent partial comparison.
- A plan that deliberately resolves a mixed bundle upward, with its uplifted cards recorded, is not
  a mismatch: the assigned tier for that agent is the resolved one the plan states.

#### Test scenarios

- **Unit:** three agents assigned `economy`, `standard` and `high` whose records all read one
  identical pair produce three mismatch rows and a non-zero exit; the same three with three distinct
  pairs produce zero mismatch rows and exit 0.
- **Unit:** a declared resolution of `(A, e1)` against a launch record of `(A, e2)` fails and the
  message contains the agent, the assigned tier, `e1` and `e2`.
- **Unit:** a records directory with no declaration file exits non-zero with `no declared
  resolution` rather than exiting 0.
- **Integration:** `report` over a synthetic guide plus its record set prints one row per agent and
  a summary whose agreement and mismatch counts sum to the agent count.

#### Dependencies
- Blocked by: none
- Blocks: IMPL-2

---

### IMPL-2: Wave integration refuses a launch that ignores its own plan

**Source:** `docs/audits/operator-findings-20260904-0932-tier-enforced-at-the-wave.md#OP-01`
**Severity/Priority:** high
**Workstream:** A — Tier honouring
**Wave:** 2
**Reasoning tier:** standard
**Test baseline:** `Ran 2506 tests in 333.4s across 51 modules (2 failed)` — `python3 tools/concurrent_test_run.py` with Node 22 on `PATH`, recorded at `8528e24c9442c741b95e441cfbc0e20930bab222`, 16 commits behind this guide's base; re-measure at the executing base. The two operator-reserved red modules are out of scope.

#### Context

`…-0840#OP-01` asks for a reading over a completed round and a sentence in the orchestrating
skills. Its own sibling finding states why that is not enough, and the statement is a measurement
rather than an opinion: the tier was already written in three places — `impl-guide` resolved it,
`references/runtime-execution.md` `## Step 2` carries the rule, and the execution plan listed a tier
per agent — and a literal was typed anyway, twenty-three times. A fourth statement changes nothing,
and a report that arrives after the round cannot spend the tokens back. The cost is paid in both
directions at once: the same single literal overspent the strongest model on six mechanical cards
and under-powered the hardest ones.

The enforcement point already exists. `start-impl/SKILL.md` `### How to launch a guide execution
wave` step 6 already runs a **wave gate** as its own command, records its exit status separately,
and stops the wave on non-zero. This card adds a second command beside it and the declaration half
that makes the comparison meaningful.

**Budget, measured at this guide's base.** `start-impl/SKILL.md` is 36,298 B against
`tools/skill_payload_budget.py`'s 37,000 B target — **702 B of headroom**. The rule therefore lives
in `references/runtime-execution.md`, which is already on `start-impl`'s mandatory path; the SKILL
gets the command and the two sentences that bind it. If the text will not fit in the headroom, that
is a plan defect to report in `## Deviations from plan` — not a reason to move the target.

#### Reading at guide time

`Read how` (copied verbatim from the source report; run from the repository root):

`python3 -c "import pathlib,re;ps=list(pathlib.Path('.').glob('*/SKILL.md'))+list(pathlib.Path('references').glob('*.md'))+list(pathlib.Path('tests').glob('*.py'))+list(pathlib.Path('tools').glob('*.py'));g=lambda p:p.read_text(encoding='utf-8',errors='ignore');pats=[r'launch record[^.]{0,90}assigned',r'assigned tier[^.]{0,90}launch record',r'resolved model[^.]{0,90}differs[^.]{0,90}plan',r'plan[^.]{0,60}tier[^.]{0,60}differs[^.]{0,60}launched'];h=[str(p) for p in ps if any(re.search(x,g(p),re.I) for x in pats)];print({'files_comparing_launch_record_to_assigned_tier':len(h),'control_admission_producer_excluded':'tools/protected_runtime_record.py' not in h,'control_delegation_wave_test_excluded':'tests/test_runtime_execution_contract.py' not in h})"`

`Value at emission`: `{'files_comparing_launch_record_to_assigned_tier': 0, 'control_admission_producer_excluded': True, 'control_delegation_wave_test_excluded': True}`
— re-run verbatim at this guide's base and unchanged. Note that this card's own work will make both
named controls stop being excluded, because both files legitimately gain the vocabulary; the
observable is a count, and the controls' purpose was to prove the emission zero was real.

#### What to do

1. In `references/runtime-execution.md` `## Step 2 — map the reasoning tier`, add the rule that the
   plan's tier is the launch value rather than a suggestion, in three parts: the orchestrator
   **records** per agent, before launch, the `(model, effort)` it resolved that agent's assigned
   tier to, in the schema IMPL-1 defined; the wave boundary **compares** that record against the
   launch record; a difference **stops the wave**. Keep it matrix-free — the resolution is still
   enumerated at run time, and what is new is that it is written down and checked.
2. In `start-impl/SKILL.md` `### How to launch a guide execution wave`: step 2 gains the "record
   the resolution before launching" half, and step 6 gains `tools/tier_honouring.py` as its own
   command beside the existing wave gate, with its own recorded exit status. A compound command's
   status is not one, exactly as the existing gate already says.
3. Preserve both invariants the source states: a wave whose plan and launch agree integrates with
   no extra ceremony, and a plan that resolves a tier upward deliberately, with its reason
   recorded, is not a mismatch.
4. Add the assertions to `tests/test_runtime_execution_contract.py`.
5. **Re-record `tests/fixtures/skill-behaviour/context-budget.json`.**
   `references/runtime-execution.md` is on `redo-code-review`'s mandatory path (the `review`
   family maximum) and on `start-impl`'s (the `delivery` family maximum), and on the mandated
   delivery chain, so three recorded values move. Derive every figure by running the reader, never
   by arithmetic:
   `python3 -m unittest tests.test_skill_behaviour.ContextCostTests` names each stale figure, and
   `python3 -c "import sys;sys.path.insert(0,'.');from tests.test_skill_behaviour import mandated_delivery_round;print(mandated_delivery_round())"`
   prints the round figure to record. Add a new named `*_remeasurement` block in the family's own
   convention with its component deltas; do not edit a historical one.

Follow the pattern in: the existing wave gate in step 6 (its own command, its own exit status,
non-zero stops the wave) and the `cutover_remeasurement` block in `context-budget.json` for the
re-record shape.

#### Scope

- Files: `references/runtime-execution.md`, `start-impl/SKILL.md`, `tests/test_runtime_execution_contract.py`, `tests/fixtures/skill-behaviour/context-budget.json`
- New files: none
- Dependencies: none

#### Definition of Done

- [ ] A guide execution wave whose recorded resolution and launch records disagree for any agent
      stops, and the refusal names the agent, the assigned tier, and both resolved coordinates.
- [ ] A wave whose plan and launch agree integrates with no additional output beyond the recorded
      exit status.
- [ ] `python3 tools/skill_payload_budget.py` exits 0 and reports `start-impl` as `ok`.
- [ ] `python3 -m unittest tests.test_skill_behaviour.ContextCostTests` passes, with the `review`
      and `delivery` maxima and `mandated_delivery_round` re-recorded from a live re-derivation
      rather than from a projected delta.
- [ ] `start-impl/SKILL.md` still contains no occurrence of `tests-review-areas.md`
      (`tests.test_tests_review_contract.TestsReview…` asserts its absence, and this card must not
      redden it).
- [ ] Existing tests pass; new tests cover the change; ruff, ruff format and mypy pass.

#### Edge cases

- **The record is written before launch, never derived from the launch record afterwards.** A
  record built from the launch record compares a value with itself and always agrees — the "reading
  invariant under the property it names" class that `…-1133#OP-02` names. A test must fail if the
  declaration is produced from the record it is compared against.
- An agent the plan assigns no tier stops the wave rather than passing it: the eleven untiered
  agents of the measured round are exactly the population this rule exists for.
- A refusal that says only "tier mismatch" without the agent and both coordinates is a defect; the
  operator has to know which agent to relaunch.
- The rule does not fire on a plan that resolved a mixed bundle upward with its cards named: that
  agent's assigned tier is the resolved one.

#### Test scenarios

- **Unit:** the runtime reference states the record-before-launch, compare-at-the-boundary and
  stop-on-difference clauses, asserted by reading `## Step 2`, not by a substring anywhere in the
  file.
- **Unit:** `start-impl`'s step 6 names the tier command separately from the worker-terminal wave
  gate and requires its own recorded exit status; a version that chains them into one command fails.
- **Integration:** `ContextCostTests` is green on the delivered tree, and reverting only the
  fixture re-record reddens exactly the two family maxima and the mandated round.

#### Dependencies
- Blocked by: IMPL-1
- Blocks: IMPL-3

---

### IMPL-3: `review-cycle` gains a written continuous mode carrying the specification's fourteen requirements

**Source:** `docs/audits/operator-findings-20260904-0840-continuous-mode.md#OP-02`
**Severity/Priority:** high
**Workstream:** B — Continuous mode
**Wave:** 3
**Reasoning tier:** high
**Test baseline:** `Ran 2506 tests in 333.4s across 51 modules (2 failed)` — `python3 tools/concurrent_test_run.py` with Node 22 on `PATH`, recorded at `8528e24c9442c741b95e441cfbc0e20930bab222`, 16 commits behind this guide's base; re-measure at the executing base. The two operator-reserved red modules are out of scope.

#### Context

`review-cycle/SKILL.md` has four terminators and no contract for running unattended, so a 24-hour
run is whatever the driver remembers to do. Measured on the skill: `continuous` and `uninterrupted`
appear **0** times, `decision register` **0** times, while the terminator vocabulary is present. The
run that actually happened shows what the absence costs: `outcome-review` was planned and never ran
once (the newest in the repository is dated 2026-08-31 and all three of that night's guides owe
it); one guide was implemented and left with no implementation report and no verification; the
ledger was read after an implementation and returned `145 → 145` with `left(n)` empty, which is
indistinguishable from a stall and is not one, because findings close on verification rather than
implementation; and the decision register, the durable state and the parked-work read were all
improvised in a scratch directory.

The requirements are already written and already argued: `docs/specs/continuous-mode-and-tier-honouring-20260904-0811.md`
`## Asked for` carries fourteen numbered items, including the three open questions the operator
answered and all eight proposals the operator accepted. **Read that specification before writing
anything** — it is the readable record of what was asked for and what was answered, and this card
does not re-derive it.

The composition problem this card owes an answer to: `## Operator gates` today says all five gates
end the run `blocked`. Requirements 5, 6 and 7 say a decision is deferred and the run continues.
Those two cannot both be true as written, and resolving them is the design work here — not a
detail to leave to whoever drives.

**Payload budget, measured at this guide's base.** `review-cycle/SKILL.md` is 33,254 B against the
37,000 B target — 3,746 B of headroom. The fourteen requirements do not fit in it. The contract
therefore goes into a new `references/continuous-mode.md`, with a short `## Continuous mode`
section in the skill that names the mode, the decision register, and the reference. That section is
also what makes the finding's observable move.

#### Reading at guide time

`Read how` (copied verbatim from the source report; run from the repository root):

`python3 -c "import re,pathlib;t=pathlib.Path('review-cycle/SKILL.md').read_text();f=lambda p:len(re.findall(p,t,re.I));print({'continuous_mode':f('continuous')+f('uninterrupted'),'decision_register':f('decision register'),'control_terminators_present':f('terminator')>0})"`

`Value at emission`: `{'continuous_mode': 0, 'decision_register': 0, 'control_terminators_present': True}`
— re-run verbatim at this guide's base and unchanged.

The proxy is a substring count, and it is the weakest reading in this guide: three words in a
heading satisfy it while no contract exists. **A change that only introduces the vocabulary is a
defect of this card**, and the Definition of Done below is what it is judged on.

#### What to do

1. Create `references/continuous-mode.md` and cite it from a new `## Continuous mode` section in
   `review-cycle/SKILL.md`. The mode is entered explicitly; it is never inferred from how long a
   run has been going.
2. Carry all fourteen `## Asked for` requirements as separately citable clauses, each checkable:
   1. **Tier honouring at launch** — the mode runs the wave-boundary comparison IMPL-2 landed and
      cites `tools/tier_honouring.py` by exact path. This is requirement 1 and proposal P8 joined.
   2. **The mode is a written contract**, not a habit of whoever is driving.
   3. **Ordered stages that cannot be skipped** — a per-lifecycle stage table naming which of
      `impl`, `impl-verify` and `outcome-review` each guide still owes; reporting completion while
      one is outstanding is illegal.
   4. **A terminator that fires.** The mode composes the four existing terminators and redefines
      none of them.
   5. **Operator decisions are deferred, not waited on** — recorded, and the run continues with
      everything that does not depend on the entry.
   6. **Cards awaiting a decision are parked and noted**, so the run keeps moving.
   7. **Only what awaits an operator decision is deferred**; everything else is finished.
   8. **Parked work is re-tested each round** — a parked item's precondition is re-read rather than
      assumed still blocking, and one that has become satisfiable is finished in that round.
      Measured: `IMPL-23`'s unmet bullet became closable the moment an implementation report cited
      `IMPL-86`, with no new implementation at all.
   9. **The run ends with `/guide-me`.**
   10. **The end state, in the operator's own words:** the severity floor met **with the
       implementation finished**, and every finding at or above that floor closed through all three
       stages — `impl`, `impl-verify` and `outcome-review`. A floor met with findings that have only
       been implemented is not the end state, and "until nothing is open" is explicitly not it.
   11. **`guide-me` may also fire mid-run**, when the register crosses a threshold, as a
       notification that never waits; the answer is picked up at the next round boundary.
   12. **A parked item that self-unblocks after the final `guide-me` resumes the run** rather than
       ending it with a note.
   13. **New scope enters only through the `add-to-cycle` route** IMPL-4 builds; state the boundary
       here and leave the rule to that skill.
   14. **P1 to P8:** the ledger observation is admissible only after a verification; durable run
       state lives in files outside the conversation; every decision-register entry carries its own
       re-test command; a no-silencing clause; the round's own artifacts are gate inputs, checked
       before they are committed; no stage gates on wall clock; the parked-delivery read uses the
       cherry-pick `-x` annotation rather than `merge-base`.
3. **Resolve the operator-gate composition explicitly.** For each of the five gates in
   `## Operator gates`, state whether continuous mode defers it into the register and continues, or
   still ends the run. A gate that needs only an operator *answer* is a candidate for deferral; a
   gate whose answer changes what the run may do to the tree is not. Write the decision and its
   reason; do not leave the reader to infer it.
4. **The no-silencing clause must not become stop-on-every-red.** It exists because three agents
   this round declined to widen a baseline that would have turned a red gate green. Two of the
   current reds are operator decisions the run is explicitly allowed to continue past, so the clause
   forbids *silencing*, not *continuing*.
5. **Do not edit the `### delivery` section's arrow sentences.** `mandated_delivery_chain()` in
   `tests/test_skill_behaviour.py` derives the mandated delivery chain from them, and a new arrow
   sentence naming another skill silently changes a recorded figure.
6. Cover the contract in a new `tests/test_continuous_mode_contract.py`, keyed on the
   specification's own numbering so a dropped requirement is named rather than counted.

Follow the pattern in: `references/gate-depth.md` for a conditionally-cited reference that owns one
contract, and `## Termination`'s six-element structure in `review-cycle/SKILL.md` for how a
multi-part rule is written there.

#### Scope

- Files: `review-cycle/SKILL.md`, `tests/fixtures/skill-behaviour/context-budget.json`
- New files: `references/continuous-mode.md`, `tests/test_continuous_mode_contract.py`
- Dependencies: none

#### Definition of Done

- [ ] The source reading returns a non-zero `continuous_mode` and a non-zero `decision_register`
      with `control_terminators_present: True`.
- [ ] All fourteen requirements are present as separately citable clauses, and
      `tests/test_continuous_mode_contract.py` fails naming the missing item when any one is
      removed. A test that only counts clauses does not satisfy this bullet.
- [ ] The end state is stated as the floor met with implementation finished and all three stages
      closed, and the reference says in words that it is not "until nothing is open".
- [ ] Every one of the five operator gates carries an explicit deferrable-or-stops decision with its
      reason.
- [ ] `python3 -c "import sys;sys.path.insert(0,'.');from tests.test_skill_behaviour import mandated_delivery_chain;print(mandated_delivery_chain())"`
      returns the same four skills it returns at this guide's base.
- [ ] `python3 tools/skill_payload_budget.py` exits 0 and reports `review-cycle` as `ok`.
- [ ] `python3 -m unittest tests.test_skill_behaviour.ContextCostTests` passes; if the `delivery`
      maximum or the mandated round moved, it is re-recorded here from a live re-derivation.
- [ ] Existing tests pass; new tests cover the change; ruff, ruff format and mypy pass.

#### Edge cases

- A fifth terminator is a defect: the mode composes the four that exist and redefines none.
- A clause that blocks the run on a `guide-me` reply is a defect — requirement 11 is a
  notification, never a wait.
- A decision-register entry with no re-test command is refused at write time; without it,
  requirement 8 is an intention with nothing to run.
- A stall observation taken after an implementation and before its verification is inadmissible:
  `145 → 145` with `left(n)` empty is what a successful implementation looks like, and a mode that
  counted it would terminate on its own success.
- Durable state that lives only in the conversation fails requirement 14: a context reset must
  resume the run rather than restart it.
- A clause that decides anything from elapsed time is a defect — the same unchanged module measured
  292.3, 158.8, 101.5 and 111.5 seconds on this host with no code change between the runs.

#### Test scenarios

- **Unit:** removing any one of the fourteen clauses from `references/continuous-mode.md` reddens
  the contract test with that requirement's number in the message.
- **Unit:** the reference states the end state with all three stage names; a version stating only
  `impl` and `impl-verify` fails.
- **Unit:** `review-cycle/SKILL.md` names the mode and the register and cites the reference, and its
  `### delivery` section is byte-identical to its state at the card's base.
- **Integration:** `mandated_delivery_chain()` returns the unchanged chain and `ContextCostTests` is
  green on the delivered tree.

#### Dependencies
- Blocked by: IMPL-2
- Blocks: IMPL-4

---

### IMPL-4: `add-to-cycle` — a stated rule for putting new scope into a running cycle

**Source:** `docs/audits/operator-findings-20260904-0840-continuous-mode.md#OP-03`
**Severity/Priority:** medium
**Workstream:** C — Mid-cycle scope
**Wave:** 4
**Reasoning tier:** high
**Test baseline:** `Ran 2506 tests in 333.4s across 51 modules (2 failed)` — `python3 tools/concurrent_test_run.py` with Node 22 on `PATH`, recorded at `8528e24c9442c741b95e441cfbc0e20930bab222`, 16 commits behind this guide's base; re-measure at the executing base. The two operator-reserved red modules are out of scope.

#### Context

New scope can only reach a running cycle by writing files into the working tree, and
`tools/lifecycle_gate_dispatch.py` refuses its **whole plan** on any untracked path anywhere — not
merely one in the staged set. So dropping a card file in at the wrong moment stops an unrelated
stage. That refusal fired twice in the overnight run; once it hit the orchestrator's own untracked
specification file, which a planning agent had to park with a SHA-256, gate its guide, and restore
byte-identically before it could commit.

Measured: **30** skills are installed and none is `add-to-cycle`. The specification asks for it by
name (item 13), and the finding's own observable is the existence of `add-to-cycle/SKILL.md`, so
this is a skill directory, not a paragraph somewhere else.

Adding the thirty-first skill is not free, and the cost is all in recorded figures rather than in
the skill text: `tests/fixtures/skill-behaviour/families.json` fails unless every installed skill is
in a family or explicitly unassigned; `routing-briefs.json` records a live measurement over *every*
installed skill's `description:` frontmatter, so a new description changes `false_claims` and
`strongest_competitor_ratio`; and `context-budget.json`'s `measured_at_commit` records how many
skills were installed and is checked against the live count.

#### Reading at guide time

`Read how` (copied verbatim from the source report; run from the repository root):

`python3 -c "import pathlib;print({'skills_total':len(list(pathlib.Path('.').glob('*/SKILL.md'))),'add_to_cycle_exists':pathlib.Path('add-to-cycle/SKILL.md').exists()})"`

`Value at emission`: `{'skills_total': 30, 'add_to_cycle_exists': False}` — re-run verbatim at this
guide's base and unchanged.

The proxy is a directory's existence, and the negative control is `skills_total`, which is non-zero,
so the `False` cannot come from a mis-rooted glob.

#### What to do

1. Create `add-to-cycle/` with a `SKILL.md` and the mandatory `references -> ../references`
   symlink, in the shape every other skill uses, including the `references/version-display.md`
   citation with its display target named on that citation.
2. **The rule is stated and tied to the stage in flight; it is never the caller's judgement about
   whether the tree looks safe.** Exactly three outcomes, each selected by a stated condition:
   - **admit** — the request is written into the cycle's ordinary source-report route now;
   - **queue** — the request is recorded in the running cycle's own durable state and admitted at
     the next round boundary;
   - **refuse** — naming the stage in flight and the exact condition that would admit it.
   A fourth outcome, or any outcome chosen because the tree "is probably fine", is a defect.
3. Derive the conditions from what actually refuses: the staged-role dispatcher's whole-plan refusal
   on any untracked path, and the phase the cycle is in per
   `references/review-cycle-phase-contract.py`. Queue and refusal both point at the durable state
   `references/continuous-mode.md` defines; this skill adds no second state store, registry,
   sidecar or event log.
4. Scope rows enter through the ordinary source report `operator-brief` owns. The skill mints no
   finding identity of its own and closes nothing.
5. Declare the skill in `tests/fixtures/skill-behaviour/families.json` — a family member with a
   non-empty `gaps` reason, or `unassigned` with its reason; record which and why in the fixture's
   own note, following the wording the existing entries use.
6. Re-record `tests/fixtures/skill-behaviour/routing-briefs.json`'s live `measured` block, and add
   the brief coverage the fixture's own rules require. Do not add a curated forbidden list: the
   false-claim assertion sweeps every skill outside a brief's expected set, and an acceptable
   secondary match is declared per brief in `allowances` with a non-empty reason.
7. Re-record `tests/fixtures/skill-behaviour/context-budget.json`'s `measured_at_commit` and
   `current_remeasure` for the new skill count. Both must name the **same** commit, and it must
   resolve — read it with `git rev-parse HEAD` and prove it with `git cat-file -e <sha>`; a commit
   typed from memory is refused by the provenance check by design.
8. Update `CLAUDE.md`: the skill-map row and the discovered-skill count.
9. Cover the skill's admission rule in a new `tests/test_add_to_cycle_contract.py`.

Follow the pattern in: `progress-status/SKILL.md` for a small delivery-family skill that starts
nothing and closes nothing, and `guide-me/SKILL.md` for one that hands work to the operator without
deciding for them.

#### Scope

- Files: `CLAUDE.md`, `tests/fixtures/skill-behaviour/families.json`, `tests/fixtures/skill-behaviour/routing-briefs.json`, `tests/fixtures/skill-behaviour/context-budget.json`
- New files: `add-to-cycle/SKILL.md`, `add-to-cycle/references` (symlink), `tests/test_add_to_cycle_contract.py`
- Dependencies: none

#### Definition of Done

- [ ] The source reading returns `{'skills_total': 31, 'add_to_cycle_exists': True}`.
- [ ] `./install.sh` completes without the broken-references error, so the new skill's `references`
      symlink resolves.
- [ ] The skill states the three outcomes and the condition selecting each, and
      `tests/test_add_to_cycle_contract.py` fails when an outcome loses its condition.
- [ ] `python3 -m unittest tests.test_skill_behaviour` passes: family accounting, routing-brief
      measurement and fixture provenance all re-recorded from live derivations.
- [ ] The commit named in `measured_at_commit` resolves — shown by `git cat-file -e` on the exact
      SHA written into the fixture, not by recognising it.
- [ ] `python3 tools/skill_payload_budget.py` exits 0.
- [ ] Existing tests pass; new tests cover the change; ruff, ruff format and mypy pass.

#### Edge cases

- A request arriving while a staged-role gate is mid-flight is refused, and the refusal names the
  stage and the exact condition that would admit it later.
- A queued request survives a context reset, because it lives in the run's durable state rather than
  in the conversation.
- The skill never writes an untracked file as a side effect of being asked a question: the thing it
  exists to prevent is a file appearing at the wrong moment.
- Outside a running cycle the skill says so and points at the ordinary source-report route rather
  than inventing a degenerate cycle.

#### Test scenarios

- **Unit:** each of the three outcomes is named together with its selecting condition; removing a
  condition reddens the contract test naming that outcome.
- **Unit:** the skill declares no registry, event log, sidecar or generated manifest — asserted
  against that vocabulary, since a second state store is what `references/review-lifecycle.md`
  forbids.
- **Integration:** with the new skill installed, `tests.test_skill_behaviour` is green, and
  reverting only the three fixture re-records reddens family accounting, the routing measurement and
  the provenance check respectively.

#### Dependencies
- Blocked by: IMPL-3
- Blocks: nothing

---

### IMPL-5: Persist each module's duration beside a contention indicator taken at the same moment

**Source:** `docs/audits/operator-findings-20260904-1133-retrospective-blind-spots.md#OP-01`
**Severity/Priority:** medium
**Workstream:** D — Retrospective blind spots
**Wave:** 1
**Reasoning tier:** economy
**Test baseline:** `Ran 2506 tests in 333.4s across 51 modules (2 failed)` — `python3 tools/concurrent_test_run.py` with Node 22 on `PATH`, recorded at `8528e24c9442c741b95e441cfbc0e20930bab222`, 16 commits behind this guide's base; re-measure at the executing base. The two operator-reserved red modules are out of scope.

#### Context

Every gate run already measures how long each module took. `tools/concurrent_test_run.py`'s
`run_module` brackets the child with `time.monotonic()`, stores the result on `ModuleResult.seconds`
and `report(results, elapsed)` prints a slowest-first table — to a terminal nobody keeps. Measured:
**7** tracked files time a command and **0** record a contention indicator. This session's own
agents ran 42 and 31 minutes each as single agents while nine agents together ran 18, and nobody can
now say which command was slow, because the numbers are gone.

**The naive fix is wrong and is not what this card plans.** Wall clock on this host is dominated by
contention: the same unchanged module measured **292.3, 158.8, 101.5 and 111.5 seconds** across four
dispatcher runs with no code change between them, and a 22-hour stale Android emulator was found
consuming a core through the first half of the night. This session twice attributed a timing
difference to code before withdrawing it. A duration log with no contention indicator records noise
and would earn its own place in this repository's catalogue of readings that mean nothing. The
duration is persisted **with** an indicator sampled at the same moment, or it is not persisted.

#### Reading at guide time

`Read how` (copied verbatim from the source report; run from the repository root):

`python3 -c "import pathlib,re;ps=list(pathlib.Path('tools').glob('*.py'))+list(pathlib.Path('references').glob('*.py'))+list(pathlib.Path('tests').glob('*.py'));g=lambda p:p.read_text(encoding='utf-8',errors='ignore');timed=[str(p) for p in ps if re.search(r'perf_counter',g(p)) or re.search(r'monotonic',g(p))];rec=[str(p) for p in ps if re.search(r'getloadavg',g(p)) or re.search(r'process_time\(\)',g(p))];print({'files_timing_a_command':len(timed),'files_recording_a_contention_indicator':len(rec),'control_concurrent_test_run_times_but_does_not_persist':'tools/concurrent_test_run.py' in timed,'control_timeout_test_excluded':'tests/test_finding_guard.py' not in rec})"`

`Value at emission`: `{'files_timing_a_command': 7, 'files_recording_a_contention_indicator': 0, 'control_concurrent_test_run_times_but_does_not_persist': True, 'control_timeout_test_excluded': True}`
— re-run verbatim at this guide's base and unchanged.

#### What to do

1. In `tools/concurrent_test_run.py`, extend `ModuleResult` with contention fields and sample them
   in `run_module` **around the same child** the duration brackets: the one-minute load average
   immediately before the child starts and immediately after it returns
   (`os.getloadavg()[0]`), the child's own CPU time (user plus system) as a delta over the run,
   `os.cpu_count()`, and how many module children this runner had in flight when the module started.
2. Persist one JSON Lines record per module. The path is named by `--timing-log <path>`; its default
   is outside the repository, at `${XDG_STATE_HOME:-$HOME/.local/state}/plumbrule/gate-timings.jsonl`,
   following this repository's own rule about generated caches. Records append; a run never
   truncates the log.
3. **Never name the flag `--durations`.**
   `tests/test_tests_review_contract.py::test_this_card_adds_no_timing_instrumentation_to_the_runner`
   asserts that exact literal is absent from this runner. Reddening it here would make wave 1 red for
   a reason unrelated to this card.
4. Each record carries exactly: an ISO-8601 timestamp, the repository commit as read from
   `git rev-parse HEAD` (`unknown` when it cannot be read, never guessed), the `--depth` and `--jobs`
   in force, the module name, `seconds`, the test count, the return code, and the contention fields
   from step 1. Nothing else.
5. **The record is data, never a gate.** No code path reads it back to decide anything, and no
   threshold, budget or comparison is added over it. Proposal P6 of the specification is explicit:
   no stage gates on wall clock, because a mode that decides anything from elapsed time decides it
   from host contention.
6. A log that cannot be written warns on stderr and the run continues; the exit status stays a
   function of the test results alone.
7. Cover it in `tests/test_concurrent_test_run.py`.

Follow the pattern in: `ModuleResult` and `run_module`'s existing timeout branch, which already
returns a result with a partial duration rather than losing the module.

#### Scope

- Files: `tools/concurrent_test_run.py`, `tests/test_concurrent_test_run.py`
- New files: none
- Dependencies: none

#### Definition of Done

- [ ] The source reading returns `files_recording_a_contention_indicator` of at least 1, with
      `control_concurrent_test_run_times_but_does_not_persist: True` and
      `control_timeout_test_excluded: True`.
- [ ] A run with `--timing-log` writes exactly one JSON Lines record per module executed, and each
      record carries both a duration and at least one contention indicator sampled around the same
      child.
- [ ] The literal `--durations` does not occur in `tools/concurrent_test_run.py`.
- [ ] With the log path unwritable, the runner's exit status is identical to the same run with
      logging off, and the warning names the path.
- [ ] No code in the repository reads the log back; asserted, not asserted-by-absence-of-intent.
- [ ] Existing tests pass; new tests cover the change; ruff, ruff format and mypy pass.

#### Edge cases

- A platform without a load average records that field as absent and still writes the record; the
  record is never dropped because one indicator is unavailable.
- A module killed at the timeout still gets a record, carrying its partial duration and the same
  indicators, because the slowest runs are exactly the ones worth keeping.
- Two runs append rather than truncate, and their records are distinguishable by timestamp and
  commit.
- A threshold, budget or pass/fail comparison computed over the log is a defect of this card, not a
  bonus.

#### Test scenarios

- **Unit:** a run over two synthetic modules with `--timing-log` writes two records, and each parses
  as JSON carrying `seconds` plus a contention field.
- **Unit:** a run whose log path is a directory warns on stderr and returns the same exit status the
  same run returns with logging off.
- **Unit:** the runner source contains no `--durations`, so the tests-review assertion stays green.
- **Integration:** a second run appends, leaving the first run's records intact and readable.

#### Dependencies
- Blocked by: none
- Blocks: IMPL-6

---

### IMPL-6: The two named consumers read the persisted record instead of re-measuring

**Source:** `docs/audits/operator-findings-20260904-1133-retrospective-blind-spots.md#OP-01`
**Severity/Priority:** medium
**Workstream:** D — Retrospective blind spots
**Wave:** 3
**Reasoning tier:** standard
**Test baseline:** `Ran 2506 tests in 333.4s across 51 modules (2 failed)` — `python3 tools/concurrent_test_run.py` with Node 22 on `PATH`, recorded at `8528e24c9442c741b95e441cfbc0e20930bab222`, 16 commits behind this guide's base; re-measure at the executing base. The two operator-reserved red modules are out of scope.

#### Context

`…-1133#OP-01`'s outcome names its own two consumers: `tests-review`'s per-test-economics subject
and `session-learnings` should read the persisted record "instead of asking an agent to re-measure
what was already measured". IMPL-5 produces the record; without this card it is written and never
read, which is the same failure one step later.

`tests/test_tests_review_contract.py` currently asserts that the per-test-economics lens "reads what
a runner emits; it does not change a runner". IMPL-5 changes the runner, deliberately and on the
operator's request, so that assertion's premise has moved. It must be reconciled with the new
contract rather than deleted: the lens still adds no selection behaviour to the runner, and that half
is worth keeping.

#### Reading at guide time

`Read how` (copied verbatim from the source report; run from the repository root):

`python3 -c "import pathlib,re;ps=list(pathlib.Path('tools').glob('*.py'))+list(pathlib.Path('references').glob('*.py'))+list(pathlib.Path('tests').glob('*.py'));g=lambda p:p.read_text(encoding='utf-8',errors='ignore');timed=[str(p) for p in ps if re.search(r'perf_counter',g(p)) or re.search(r'monotonic',g(p))];rec=[str(p) for p in ps if re.search(r'getloadavg',g(p)) or re.search(r'process_time\(\)',g(p))];print({'files_timing_a_command':len(timed),'files_recording_a_contention_indicator':len(rec),'control_concurrent_test_run_times_but_does_not_persist':'tools/concurrent_test_run.py' in timed,'control_timeout_test_excluded':'tests/test_finding_guard.py' not in rec})"`

`Value at emission`: `{'files_timing_a_command': 7, 'files_recording_a_contention_indicator': 0, 'control_concurrent_test_run_times_but_does_not_persist': True, 'control_timeout_test_excluded': True}`
— this card shares its source finding with IMPL-5 and therefore its reading; IMPL-5 moves the
observable, and this card makes the record consumed.

#### What to do

1. In `references/tests-review-areas.md`'s per-test-economics subject: read the persisted record when
   it exists, naming the exact default path and the flag that writes it, and read cost **against the
   contention indicator recorded beside it** rather than against wall clock alone. State the reason
   in the reference itself — one unchanged module measured 292.3, 158.8, 101.5 and 111.5 seconds on
   this host — so a future reader cannot mistake a duration for a cost.
2. When no record exists, the lens says so and falls back to what it does today. It never fabricates
   a duration and never blocks on the record's absence.
3. In `session-learnings/SKILL.md`: the retrospective consumes the record instead of asking an agent
   to re-measure a command that already ran.
4. Reconcile `tests/test_tests_review_contract.py::test_this_card_adds_no_timing_instrumentation_to_the_runner`
   with the delivered contract. Keep the half that still holds — the lens adds no selection
   behaviour to the runner — and state what replaced the half that no longer does.
5. Add the matching assertion to `tests/test_session_learnings_invocation_contract.py`.
6. Do not mention `references/tests-review-areas.md` in `impl-guide/SKILL.md` or
   `start-impl/SKILL.md`: `test_this_card_leaves_the_delivery_skills_alone` asserts its absence there
   and this card must not redden it.

Follow the pattern in: the existing per-test-economics section's own wording about reading "whatever
the target repository's own runner already emits".

#### Scope

- Files: `references/tests-review-areas.md`, `session-learnings/SKILL.md`, `tests/test_tests_review_contract.py`, `tests/test_session_learnings_invocation_contract.py`
- New files: none
- Dependencies: none

#### Definition of Done

- [ ] The per-test-economics subject names the record's default path and the flag that writes it, and
      says that a duration is read against the contention indicator recorded beside it.
- [ ] `session-learnings` states that it consumes the record rather than re-measuring, and a test
      fails if that clause is removed.
- [ ] The absent-record fallback is stated, and a test covers it: no record means the lens says so,
      not that it invents one.
- [ ] `tests.test_tests_review_contract` and `tests.test_session_learnings_invocation_contract` are
      green, with the instrumentation assertion reconciled rather than deleted.
- [ ] `impl-guide/SKILL.md` and `start-impl/SKILL.md` still contain no occurrence of
      `tests-review-areas.md`.
- [ ] `python3 tools/skill_payload_budget.py` exits 0.
- [ ] Existing tests pass; new tests cover the change; ruff, ruff format and mypy pass.

#### Edge cases

- A record from a different repository commit is reported with that commit rather than silently
  compared against today's tree.
- A log containing a malformed line is reported as a malformed line and the remaining records are
  still read; one bad line never discards the file.
- The lens reports cost and crowding as two numbers; collapsing them into one score is a defect,
  because that is exactly the collapse the source forbids.

#### Test scenarios

- **Unit:** the reference names the default log path and the writing flag; a version naming only a
  duration fails.
- **Unit:** with no log present, the lens's stated behaviour is the fallback, asserted from the
  reference's own text.
- **Integration:** both consumer test modules are green on the delivered tree, and the delivery
  skills remain free of the `tests-review-areas.md` mention.

#### Dependencies
- Blocked by: IMPL-5
- Blocks: nothing

---

### IMPL-7: A retrospective lens that classifies the guard failures a session actually observed

**Source:** `docs/audits/operator-findings-20260904-1133-retrospective-blind-spots.md#OP-02`
**Severity/Priority:** medium
**Workstream:** D — Retrospective blind spots
**Wave:** 3
**Reasoning tier:** standard
**Test baseline:** `Ran 2506 tests in 333.4s across 51 modules (2 failed)` — `python3 tools/concurrent_test_run.py` with Node 22 on `PATH`, recorded at `8528e24c9442c741b95e441cfbc0e20930bab222`, 16 commits behind this guide's base; re-measure at the executing base. The two operator-reserved red modules are out of scope.

#### Context

Nine guard failures in one session were each met as a fresh surprise, because no lens classifies
them and the toolkit therefore cannot notice it is meeting the same shape repeatedly. Measured: **0**
skills or references classify a guard failure by structural class, while the falsifiability rule such
a lens would sit beside does exist.

The classification is already done and it paid immediately. Nine measured instances collapsed into
**three** classes with no residue:

- **uncovered subject** — the gate certifying an artifact never executes the rules governing it;
- **instance-wise enforcement of a population-wide property** — one member fixed by hand, the
  population never swept;
- **a reading invariant under the property it names** — the check returns the same verdict whether
  the property holds or not.

What it bought: the existing falsifiability discipline reaches the third class and **structurally
cannot** reach the first, because every assertion inside a mis-routed module is alive and no mutation
probe can find a routing hole. It also found instance nine inside the fix for the class, where a
class-closure card's seven Definition-of-Done bullets all check that a declaration is *present* and
none checks that it is *true*.

**What must not be built, in the source's own words.** This session's adversary returned `do not
build it` for a census over normative prose, and the reasoning applies here: a denominator of stated
rules is unstable, a rewording shrinks it and *improves* the score, and a number nobody acts on is
the failure being fixed rather than a fix. This card classifies failures **actually observed**, never
an inventory of rules that might have a guard.

#### Reading at guide time

`Read how` (copied verbatim from the source report; run from the repository root):

`python3 -c "import pathlib,re;ps=list(pathlib.Path('.').glob('*/SKILL.md'))+list(pathlib.Path('references').glob('*.md'));g=lambda p:p.read_text(encoding='utf-8',errors='ignore');pats=[r'uncovered subject',r'population-wide',r'invariant under',r'guard[^.]{0,40}failure class'];h=[str(p) for p in ps if any(re.search(x,g(p),re.I) for x in pats)];print({'skills_classifying_a_guard_failure':len(h),'control_falsifiability_rule_exists':any('negative control' in g(p) for p in ps)})"`

`Value at emission`: `{'skills_classifying_a_guard_failure': 0, 'control_falsifiability_rule_exists': True}`
— re-run verbatim at this guide's base and unchanged. The control expression reads the `negative control`
wording across the same file set and returns `True`, proving the glob reaches the files, so the zero
is real rather than a mis-rooted search.

The proxy is class vocabulary, and it is trivially satisfiable by pasting three phrases. **A change
that introduces the words without the lens is a defect of this card.**

#### What to do

1. In `session-learnings/SKILL.md`, add a lens that classifies **each guard failure the session
   actually observed** into a named class, with the three measured classes above as its starting
   vocabulary and each class stated with the shape that identifies it.
2. Record which class the session's own fixes belong to. A session that fixed instances of a class
   without sweeping the class is exactly the second class, and the lens should be able to say so
   about its own round.
3. State which classes the existing falsifiability discipline can and cannot reach, and why —
   including that a mutation probe cannot find a routing hole because every assertion in a mis-routed
   module is alive.
4. **Add an explicit residue arm.** A failure that fits none of the three is recorded as
   `unclassified` with its evidence, never forced into one. Three classes without residue was a
   measurement of nine instances, not a closed taxonomy, and a taxonomy with no residue arm is how a
   fourth shape becomes invisible.
5. **No census.** The lens counts observed failures. It never counts the population of stated rules,
   and it never reports a ratio of rules-with-guards to rules-stated. Any bullet or output that does
   is a defect of this card.
6. It emits no lifecycle finding and closes nothing, exactly as `session-learnings` already works.
7. Cover the lens in `tests/test_session_learnings_invocation_contract.py`.

Follow the pattern in: the existing lens structure in `session-learnings/SKILL.md` and its
`### Validated emission barrier`, which already keeps that skill outside the lifecycle graph.

#### Scope

- Files: `session-learnings/SKILL.md`, `tests/test_session_learnings_invocation_contract.py`
- New files: none
- Dependencies: none

#### Definition of Done

- [ ] The source reading returns `skills_classifying_a_guard_failure` of at least 1 with
      `control_falsifiability_rule_exists: True`.
- [ ] The lens names the three classes with their identifying shapes, the residue arm, and the reach
      statement; removing any one of the five reddens the contract test naming it.
- [ ] The lens records which class the session's own fixes belong to.
- [ ] No count, ratio or denominator over stated rules appears in the lens, asserted by a test.
- [ ] The skill still mints no finding identity, Handoff or closure, and
      `tests.test_session_learnings_invocation_contract` is green.
- [ ] `python3 tools/skill_payload_budget.py` exits 0.
- [ ] Existing tests pass; new tests cover the change; ruff, ruff format and mypy pass.

#### Edge cases

- A session with zero observed guard failures reports zero; that is a reading, not a defect, and the
  lens must not manufacture an instance to have something to classify.
- A failure matching two classes is recorded under both with its evidence rather than arbitrated into
  one.
- A classification that is merely *asserted* rather than shown against the observed instance repeats
  instance nine — the lens's own output must carry the evidence that puts each instance in its class.
- The lens never reopens, closes or downgrades a lifecycle outcome; a class that implies a finding is
  still an evidence-only observation.

#### Test scenarios

- **Unit:** each of the three class names and the residue arm is present with its identifying shape;
  removing the residue arm reddens the test with that word in the message.
- **Unit:** the reach statement names the class the existing discipline cannot reach and why; a
  version claiming full coverage fails.
- **Unit:** the lens's text contains no rules-with-guards ratio vocabulary, asserted directly.
- **Integration:** `tests.test_session_learnings_invocation_contract` is green and the skill still
  declares no Handoff, stable ID or closure vocabulary.

#### Dependencies
- Blocked by: none
- Blocks: nothing

---

## Execution plan

Resolve runtime and workspace mode per `references/runtime-execution.md`. Composed by ownership and
dependencies first; no wave here is split by tier, because the resolved launch call carries per-agent
model and reasoning-effort selectors. All waves remain inside this guide's initial `/start-impl`
attempt and do not consume `delivery_round`. That attempt's fresh verify completes one round; a dirty
exact repair starts the next one. Each agent owns its listed files, and no agent line carries a tier
range.

### Guide execution wave 1 (parallel)
- **Agent 1 — Workstream A: Tier honouring, the mechanism** — IMPL-1 — files: `tools/tier_honouring.py`, `tools/protected_runtime_record.py`, `tests/test_tier_honouring.py`, `tests/test_protected_runtime_record.py` — complexity: L — reasoning: high
- **Agent 2 — Workstream D: Gate-timing record** — IMPL-5 — files: `tools/concurrent_test_run.py`, `tests/test_concurrent_test_run.py` — complexity: S — reasoning: economy

### Guide execution wave 2 (after wave 1)
- Relation forced by: dependency — IMPL-2 wires the tool IMPL-1 creates and cites it by exact path
- **Agent 3 — Workstream A: Tier honouring, the refusal** — IMPL-2 — files: `references/runtime-execution.md`, `start-impl/SKILL.md`, `tests/test_runtime_execution_contract.py`, `tests/fixtures/skill-behaviour/context-budget.json` — complexity: M — reasoning: standard

### Guide execution wave 3 (parallel; after wave 2)
- Relation forced by: a card's edit moves a value recorded elsewhere — IMPL-2 and IMPL-3 both write `tests/fixtures/skill-behaviour/context-budget.json`, so they take an ordered wave; the same fixture is the measured precedent for this relation
- Relation forced by: a card's test reads a file it does not own — `tests/test_tests_review_contract.py`, which Agent 5 owns, asserts over `start-impl/SKILL.md`, which Agent 3 rewrites in wave 2
- **Agent 4 — Workstream B: Continuous mode** — IMPL-3 — files: `review-cycle/SKILL.md`, `references/continuous-mode.md`, `tests/test_continuous_mode_contract.py`, `tests/fixtures/skill-behaviour/context-budget.json` — complexity: XL — reasoning: high
- **Agent 5 — Workstream D: Consumers and the failure-class lens** — IMPL-6, IMPL-7 — files: `references/tests-review-areas.md`, `session-learnings/SKILL.md`, `tests/test_tests_review_contract.py`, `tests/test_session_learnings_invocation_contract.py` — complexity: M — reasoning: standard

### Guide execution wave 4 (after wave 3)
- Relation forced by: a card's edit moves a value recorded elsewhere — IMPL-4 rewrites `tests/fixtures/skill-behaviour/context-budget.json`'s provenance after IMPL-3's conditional re-record of the same file
- Relation forced by: dependency — IMPL-4 queues into the durable state IMPL-3 defines
- **Agent 6 — Workstream C: Mid-cycle scope** — IMPL-4 — files: `add-to-cycle/SKILL.md`, `CLAUDE.md`, `tests/fixtures/skill-behaviour/families.json`, `tests/fixtures/skill-behaviour/routing-briefs.json`, `tests/fixtures/skill-behaviour/context-budget.json`, `tests/test_add_to_cycle_contract.py` — complexity: L — reasoning: high

### Guide execution wave 5 (sequential) — Integration
- Relation forced by: dependency — integration runs after every card has landed
- Verify all changes together, run the whole tree, reconcile the three fixture re-records against one live derivation, and resolve conflicts

Agent 5 packs IMPL-6 and IMPL-7 into one agent because they own the same two documents and the same
two test modules; file ownership, not tier, is what binds them, and both resolve to the same tier so
no bundle is mixed. Every wave here is single-tier per agent, so no uplift line is owed.

| Guide execution wave | Agents | Cards | Complexity | Reasoning | Start profile | Dependencies | Target repository | Fast lane | Wave lane | Full lane |
|-------|--------|-------|------------|-----------|---------------|---------------|--------------------|-----------|-----------|-----------|
| 1 | 2 | 2 | M | high, economy | default | none | `/Users/botmateusz/workspaces/claude/claude-skills` | `full — references/gate-depth.md admits no gate point below full` | `full — references/gate-depth.md admits no gate point below full` | `python3 tools/concurrent_test_run.py` |
| 2 | 1 | 1 | M | standard | default | wave 1 | `/Users/botmateusz/workspaces/claude/claude-skills` | `full — references/gate-depth.md admits no gate point below full` | `full — references/gate-depth.md admits no gate point below full` | `python3 tools/concurrent_test_run.py` |
| 3 | 2 | 3 | XL | high, standard | default | wave 2 | `/Users/botmateusz/workspaces/claude/claude-skills` | `full — references/gate-depth.md admits no gate point below full` | `full — references/gate-depth.md admits no gate point below full` | `python3 tools/concurrent_test_run.py` |
| 4 | 1 | 1 | L | high | default | wave 3 | `/Users/botmateusz/workspaces/claude/claude-skills` | `full — references/gate-depth.md admits no gate point below full` | `full — references/gate-depth.md admits no gate point below full` | `python3 tools/concurrent_test_run.py` |
| 5 | 1 sequential | integration | S | high | default | wave 4 | `/Users/botmateusz/workspaces/claude/claude-skills` | `full — references/gate-depth.md admits no gate point below full` | `full — references/gate-depth.md admits no gate point below full` | `python3 tools/concurrent_test_run.py` |

The three lane cells are the target repository's own declaration, read rather than invented:
`references/gate-depth.md` `## Admission and demotion` records that the seeded-defect recall
comparison "has been run once for this repository, and no gate point earned a depth below `full`",
so both shallow lanes fall back to `full` with that reason. A recorded command stays inert data
unless `/start-impl` receives the per-invocation opt-in for project-supplied execution.

## Handoff
- Source: `docs/audits/merged-review-v7.md`, `docs/audits/operator-findings-20260904-0840-continuous-mode.md`, `docs/audits/operator-findings-20260904-0932-tier-enforced-at-the-wave.md`, `docs/audits/operator-findings-20260904-1133-retrospective-blind-spots.md`
- Scope: `docs/audits/operator-findings-20260904-0840-continuous-mode.md#OP-01`, `docs/audits/operator-findings-20260904-0840-continuous-mode.md#OP-02`, `docs/audits/operator-findings-20260904-0840-continuous-mode.md#OP-03`, `docs/audits/operator-findings-20260904-0932-tier-enforced-at-the-wave.md#OP-01`, `docs/audits/operator-findings-20260904-1133-retrospective-blind-spots.md#OP-01`, `docs/audits/operator-findings-20260904-1133-retrospective-blind-spots.md#OP-02`
- State: `planned`
- Evidence: `c80cc7beaf9289e9ffae8320246659eab907885a` — all six source readings re-run verbatim at that commit return their emission values unchanged, with every negative control passing.
- Next: `/start-impl docs/impl-guides/merged-review-v7-impl-guide-20260904-1216.md`
