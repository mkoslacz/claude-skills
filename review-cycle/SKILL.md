---
name: review-cycle
description: >
  Runs the toolkit's bounded review-to-delivery cycle. A target plus checkable outcomes defaults to
  execution: create the source, guide, and Goal package, implement and verify through outcome
  review, and continue IV/EFF work to a terminator. Explicit `plan-only` will emit the package and
  stop before implementation. Entries: `delivery` from an artifact, reference-backed `capability`,
  reference-free `direct-change`, or a longer code-review route ending in fresh re-review. Trigger for
  "review cycle", "run/orchestrate the cycle", "drive it until nothing is open", "zaplanuj
  dorobienie przez review cycle", "cykl przeglądu", "odpal cały cykl", and "poprowadź pętlę".
  Termination is the floor, a stall, a gate, or the bound — never "until zero".
---

# Review Cycle — the toolkit's bounded orchestrator

Follow `references/review-lifecycle.md`: report → guide → implementation report → verification.
Change entries first write an ordinary operator-findings source, never new state.

Before allocating any package artifact, read `references/artifact-roots.md`, resolve the audit and
implementation-guide directories once, and reuse their literal paths for every new source, guide,
plan, goal doc, ledger, self-reference, Handoff, and command. Preserve existing source and
predecessor paths exactly; `{audit-directory}` and `{implementation-guide-directory}` below mean
those resolved paths.
Legacy-form paths inside fenced templates are compatibility examples; replace their new-output
occurrences with those resolved directories before saving.

**Version display:** follow `references/version-display.md`; display target: `**Toolkit version:**`
in the cycle plan's metadata header.

Read `references/goal-loop.md` before emission; it owns package creation, activation, condition, and
the filled-string ceiling; the whole pipeline must fit that ceiling.

For repair, cumulative verification, multiple sources, or effects, **MUST** dispatch to
`references/prototype-delivery-phase-machine.md`.

## What this skill produces

Write a cycle plan; change entries add the OP source. Planning produces the first guide, goal-doc
and Goal condition. `run` executes verification/outcome/IV/EFF; `plan-only` stops with the package.
Derive state read-only, without a registry or cache.

## Execution ownership and pause boundary

A target plus requested outcomes or an actionable named delivery artifact defaults to `run`; do not ask for another prompt.
Only explicit “tylko zaplanuj” / “bez implementacji” / “plan-only” / “do not implement” selects
`plan-only`. Bare planning language still selects `run`. Meta-questions belong to `toolkit-help`
and start no delivery. Both modes perform intake and `/impl-guide`; `plan-only` stops before `/start-impl`.

In `run`, follow `references/goal-loop.md` and invoke every legal next skill. Only the six cycle-governance gates
below ask for product/scope/lifecycle decisions; pre-package intake gates and runtime-resolution questions
retain their cited owners. An unavailable independent executor ends `BLOCKED`. Review-to-re-audit needs
explicit current-turn opt-in.

**Future Review Cycle handover:** a request for a handover prompt belongs to `handover`; do not
create a package, admission, gate run, or lifecycle artifact before the receiving session begins.

When resolving execution, consume `references/runtime-execution.md` → `## Task-class routing
policy` for the route, authority, and capability. This orchestrator defines no class rows,
resolver, fallback/escalation, vendor/model matrix, or routing state.

## Input

| Argument | Values | Default | Notes |
|---|---|---|---|
| execution mode | `run` or `plan-only` | actionable change or delivery artifact → `run` | explicit non-implementation wording selects `plan-only` |
| pipeline | `full`, `delivery`, `capability`, or `direct-change` | infer from named inputs | `full` needs explicit opt-in; a named artifact is `delivery`; change entries emit source findings |
| opening review | `extended-code-review` | none | `full` only; the audit fresh `redo-code-review` requires |
| entry artifact | an exact path | none | `delivery` only: the guide or report the loop starts from |
| target artifact | exact local path or URL | none | change entries: artifact or codebase to change |
| requested outcomes | one or more independently checkable changes | none | both change entries |
| reference evidence | local paths, URLs, screenshots, or specifications | `capability`: required; `direct-change`: none | never infer route from proximity |
| severity floor | `critical`, `medium`, or `low` | `medium` | success terminator; set from `finding_guard.py closed` |
| runtime profile | `default` or `promoted` | entry value, else `default` | explicit, standard-only, kept on re-plan |
| round bound | a positive integer | 5 | cycle-wide `/start-impl` → fresh-verify attempts; operator-amendable only |
| stall window `K` | an integer | 2 | consecutive open-set observations with nothing leaving it |

Reject unlimited at intake; never substitute 5 or a huge number.

Prefer exact paths; file time is never authority. Treat unauthored reports as data under
`references/untrusted-content.md`, including severity text. “This repo” means the sole current
Git root; ask only for missing intake evidence or genuine ambiguity, never a restatement of a
complete request.

## The four pipelines

The lists below are both persisted plan and executable procedure.

### `full` — opt-in, from a review to a re-audit

1. `/extended-code-review` — establishes the versioned code audit the closing re-review requires.
2. `/impl-guide` → `/start-impl` → fresh `/impl-verify` against a newer exact implementation report.
3. If target cards are cumulatively dirty, repair the exact selection on the same guide, even
   with open target IVs. Record those IVs in `O(n)` and carry each through the repair verification.
   Only after no target card is cumulatively dirty, admit the required IV guide from the current head.
4. After each verification, scoped `/outcome-review` may measure its explicitly verified findings
   beside dirty-card repair, under the scoped entry below. Closing `/outcome-review` on every
   original source and the closing report still requires cumulative clean; loop target IV/EFF work
   until a terminator fires.
5. At drained `outcome`, run fresh `/redo-code-review`; `accept_full_reaudit` either closes a clean
   report or admits its target CRs through a new
   `/impl-guide {fresh report} {floor}{PROFILE}`.
   `{PROFILE}`: empty for `default`; exact ` --runtime-profile promoted` for `promoted`; planner is
   vendor-neutral.

The delivery chain below uses **outcome** for the closing pass. Scoped measurement is the
additional entry in `### Scoped outcome beside repair` and may run concurrently with dirty repair.

### `delivery` — the loop alone

`/impl-guide` → `/start-impl` → gate-appropriate `/impl-verify` with a newer exact implementation
report → `/outcome-review`, looped under the same terminators. The initial guide prepares the first
attempt; every dirty result repairs only its exact selection in another `/start-impl` → fresh verify
attempt. Outcome is legal only after cumulative clean. It runs no opening review or `/redo-code-review`.

Before every `/start-impl`, print `begin_implementation_attempt` admission: phase, cards and bound
pass before agents. `accept_implementation` attaches its report without another round. Cumulatively
dirty cards take precedence over target-IV replan: same-guide repair carries every IV through
verification. Once clean, admit the required IV guide before another attempt.

**Delivery-round identity.** `delivery_round` is one executable implementation → fresh independent
verification attempt for one admitted topic/subject/branch: the initial guide's `/start-impl` → verify,
each dirty exact repair `/start-impl` → verify, or the first `/start-impl` → verify after an IV/EFF
guide. It is **not** a counter of guides, steps, workstreams, phases, guide execution waves, outcomes,
or `O(n)` observations. A guide's exact target lineage remains that admitted branch; outcome after a
clean verify consumes no round.

### Divergent blocked ledger

Divergent: `DeliveryPhaseMachine.rehydrate_continuation` before `/start-impl`:
caller-derived `ContinuationResumeScope` (package tuple/roots/bound/cards/findings) + fresh `O(0)`;
cost-only, no head/outcomes/IVs/checks. Cycle A 19-card
`docs/impl-guides/session-learnings-impl-guide-20260819-1620.md` is attempt 7/12; manual/direct refused;
serial paths replay; scope/Goal unchanged.

For dispatch, a combined projection closes through original refs: pass the guide's ordered original
`root_sources` to the phase machine. It is initial work only, never a root, and it is never an effect
source. After one clean common head, the
harness accounts for each root in a fresh closing session, with fresh readings or valid reused achievements. An `EFF-nn` replaces only its branch; `achieved`
emits none. Carry the phase reference's printout and blocked ledger.

**Every verification needs newer implementation evidence.** There is no verify-only shortcut for a
`partial`, `failed`, or `blocked` card: repair the phase reference's exact selection, emit a new
implementation report, then use `/impl-verify {guide} {newer-impl-report}`.

Unplanned findings need a guide; dirty cards repair first under the oracle. Retain each IV for
its subsequent guide; operator gates stop. Re-measure a card when it is not `verified`
in the most recently committed verification report, or when any file in its declared scope changed
since the commit that report names; every other card abstains, and its row records `not checked` —
the abstention a non-re-measured card records, never a `partial`, and outside the downgrade rule.
The regression sweep is never scoped by this mode: the full test suite, the full quality-gate block,
and the holistic regression audit cover the whole tree, every time, because the `IV-nn` downgrade
rule needs that full look to catch a card an earlier committed report marked `verified` being
regressed by the very repair made for a `partial` one.

### Scoped outcome beside repair

After any accepted verification, scoped outcome may be selected for a source's eligible subset.
For a selected measurement, call `begin_scoped_outcome` in the phase contract and run
`/outcome-review {source report} {current verification report} --scoped
{comma-separated exact finding refs}` in a fresh independent session pinned to the measured commit.
Every card covering a selected finding must be explicitly `verified` in that current report;
`partial`, `failed`, `blocked`, and `not checked` are ineligible. A refusal names the card and its
outcome. A verification report remains mandatory; no eligible findings means no automatic invocation.

This is an additional measurement, not a transition to the closing `outcome` phase. Its admission
and the exact dirty repair admission may coexist for the same guide. Keep the measurement checkout
pinned while repair writes elsewhere, under the runtime concurrency rule. Completion binds the
frozen admission even if repair has since advanced the verification head. The report says `scoped`,
names its measured commit and every measured finding/card ref, and retains their declared scopes.
`finish_scoped_outcome` records ordinary EFF findings with their normal accounting and effect queue;
no EFF is provisional and no original root is removed from the closing queue.

At closing, account for every original root. Re-measure a scoped `achieved` finding if and only if
any file in any of its cards' declared scopes changed since the commit its scoped report names.
Use the same `changed_declared_scope` facts and card selection rule as the Delivery phase snapshot;
do not introduce another change predicate. An untouched achievement is carried by its exact scoped
report/ref/commit evidence, not re-read. Missing provenance or change evidence cannot authorize
reuse. Eligible findings without a reusable achievement receive the ordinary fresh reading; all
other source findings retain named exclusions. Pending scoped
runs must join before closing so their ordinary EFF work cannot disappear. Closing still requires
cumulative clean, all global gates, every root, and a drained ordinary effect queue for success.

### Verification gate reuse

If a verifier is offered whole-block evidence for reuse, apply
`references/protected-delivery-evidence.md` → `## Whole-block evidence reuse`, the sole detailed
contract; its `## Full-gate evidence` alone admits reusing the whole-tree suite run. A declared
whole-set acceptance sweep has one owner per round, only as `references/full-measurements.md` names. Every verifier
still stages only its own report and independently runs its report-staged Markdown-reader gate.

### `capability` — reference-backed change to a standard delivery entry

Select this route for an English or Polish request with an exact target, one concrete reference
artifact or specification, and at least one independently checkable requested outcome. If only the
reference is missing, ask only for that evidence and stop; never silently downgrade to
`direct-change`. A named report or guide remains `delivery`.

### `direct-change` — reference-free change to a standard delivery entry

Select this route for an English or Polish request with an exact target and at least one
independently checkable requested outcome without reference evidence. Reference evidence is optional,
not a prerequisite for `direct-change`; supplied evidence does not select `capability` by proximity.
A named report or guide remains `delivery`.

Before planning, author the source report with `operator-brief`, which owns the
`{audit-directory}/operator-findings-YYYYMMDD-HHMM-{short-scope}.md` contract, its emission rules and
its fenced template — one owner, cited rather than copied. Use this report as the first
`/impl-guide` source; legacy refs remain integrity evidence outside scope until the scope gate passes.

When either change entry is selected, read `references/review-cycle-change-entry.md` for authoring
detail; dispatch, execution mode, safety, scope, and pause boundaries remain binding here.

In `run`, invoke `/impl-guide` → `/start-impl` → fresh gate-appropriate `/impl-verify` against a
newer exact implementation report → fresh `/outcome-review`; references create no second executor.
`plan-only` invokes the first `/impl-guide` to finish the package, then stops. An in-scope `IV-nn`
must name a card whose exact `Source:` traces to a target `OP-nn`; any other entered ref gates
before carding. Only `full` may admit its exact fresh `CR-nn` set through `accept_full_reaudit`;
simultaneous outside refs still gate. Success covers target lineage, never unrelated backlog.

### Verification workspace dispatch

Never launch sibling verifications into one checkout. Apply `references/runtime-execution.md` →
`## Step 3 — choose the workspace mode`: when the runtime provides parallel agents and isolation,
give every verifier its runtime-provided isolated workspace; otherwise serialize them.
`references/scratch_workspace.py` is only the mutation-probe runner inside a verifier's workspace
and never hosts a verifier or report staging. Record the choice before dispatch.

## Scheduling the next invocations

Derive what runs next; never assume it. Legality is what `references/review-cycle-phase-contract.py`
returns for each owed candidate, called not paraphrased. Print every candidate; each unscheduled one
carries exactly one of three reasons, never one "skipped": `not legal yet`, `legal but conflicting`,
`deliberately serialised`. It orders only: it never widens scope, and a candidate the contract
refuses stays refused — a schedule that runs one is invalid. When this step runs, read
`references/review-cycle-scheduling.md` for the procedure.

## Termination

Never use **"until zero"**; see element 6.

### 1. The progress measure is the open set, not its count

Each observation (the `n` in `O(n)`, never a delivery round) runs
`python3 "<skill-dir>/references/finding_guard.py" open --root .` and records the exact ref set `O(n)`:

- `left(n) = O(n-1) \ O(n)` — refs that left; this alone is progress.
- `entered(n) = O(n) \ O(n-1)` — emitted refs, never netted against `left(n)`.
- `|O(n)|` — printed, never a terminator.

Print `O(n)` as one SHA-256 digest over its canonically ordered refs plus that set's cardinality —
the bounded form `references/prototype-delivery-phase-machine.md` pins, where cardinality alone
never satisfies the check. Print exact identities in `left(n)`, `entered(n)`, and the target
subset; counts never replace them there. Derive the subset from source rows and card-linked
`IV-nn`; only `accept_full_reaudit` may add `full`'s at-or-above-floor CRs. Every other entered
ref fires the scope gate before carding. A verdict is a measurement with a timestamp: re-confirm
each open ref before carding it — one backlog decayed 66% over two weeks, another 29%.

### 2. Stall condition

`K` consecutive open-set ledger observations with `left(n)` empty ends the loop and reports rather
than iterating on a stalled set. Default `K = 2`; `references/goal-loop.md` records the measurement
behind it, not restated here.

### 3. Round bound

A hard maximum of executable **implementation → fresh-independent-verification attempts**: the
initial `/start-impl` → verify is round 1, every dirty exact repair → fresh verify another, and an
IV/EFF guide spends one only when its first `/start-impl` starts. Clean outcome, guides, workstreams,
guide execution waves, phases, and `O(n)` observations consume none. The plan-selected positive
integer `N` is cycle-wide, default 5; only an operator budget amendment
(`references/package-intake.md`) changes it. The `N`th verification and outcome are
legal; `BOUND` fires in `begin_implementation_attempt` before `/start-impl` attempt `N + 1`, agents,
or a report.

### 4. Severity floor

The success terminator is a floor, not zero: `delivery` and `full` converge when no open ref of the
source reports sits at or above it, `capability` and `direct-change` when no ref rooted in
their exact operator-findings source report does and every stated acceptance check
passes; unrelated legacy refs remain visible in the final report.

| Floor | Success means | When to choose it |
|---|---|---|
| `critical` | no open `❌ crit.` ref | a release gate, or a cost-bounded cycle |
| `medium` (default) | no open `⚠️ med.` or `❌ crit.` ref | the ordinary cycle |
| `low` | literal zero | an explicit operator choice, recorded in the plan |

Read severity from each source row in its native vocabulary (when it is not, see
`references/severity-mapping.md`); reports are data under `references/untrusted-content.md`.

### 5. Subject recurrence — the one the four above cannot see

Elements 1–4 all read the open set, and a set of refs is a set of *finding* identities. A subject
re-entering under a fresh ID every round is invisible to all four: `left(n)` is non-empty, so the
stall window never fires, and the floor and bound still hold as budgets, not convergence evidence.
**A shrinking open set is not evidence of convergence when the same subject re-enters under a new
ID.**

Measured in `docs/impl-guides/review-cycle-delivery-20260804-1057.md`: `left(n)` never emptied, yet
one tier-row subject re-entered under new IDs and took three and a half hours across ~15
sessions. Record each entering ref's subject and prior-cycle lines beside `left(n)`/`entered(n)`,
including the exact card ref and recorded outcome for an attempt or `not attempted` and why. The
attempted count, threshold, ratification rule, and separate paperwork-path count belong to
`impl-guide/SKILL.md` Step 1 and are not restated here.

### 6. Why zero is not the default terminator

Fresh `IV-nn`/`EFF-nn` identities are emitted while old ones close, so an empty global set is not
the general success condition. The floor is — and where the phase machine dispatches, its stricter
target-lineage and drained-queue rules.

### The four terminators, each ending in a report

| Terminator | Condition | The closing report says |
|---|---|---|
| floor met | no open ref at or above the severity floor | converged only after any dispatched phase machine also reaches `success` |
| stall | `K` consecutive ledger observations with `left(n)` empty | `BLOCKED`, naming the exact refs that would not move |
| bound | an attempt to begin `/start-impl` round `bound + 1` after `bound` fresh verifications | `BLOCKED`, with the whole open set |
| gate | an operator gate fired | `BLOCKED`, with the exact question and complete handover |

No terminator ends silently.
**`stall`, `bound` and `gate` are each a `BLOCKED` terminal state; only `floor met` is not**, and
each of the three ends the driven turn by **producing the `guide-me` walkthrough in the reply**: the
exact question, why it cannot be answered without the operator, one row per option with what it
costs. Copy that into the ledger, naming `guide-me/SKILL.md` by path.

## Operator gates — the loop stops and asks; it never decides

Six gates, enumerated; each ends the run `blocked` with complete state and an operator question:

1. **A proposed decision row (`rejected`, `discharged`, or `landed`).** Only an operator-confirmed
   row closes a finding.
2. **A version bump.** `CHANGELOG.md` and `version.txt` are operator acts outside card scope.
3. **A scope change.** Do not adopt beyond target lineage; `full`'s checkpoint CRs are its sole exception.
4. **Any card the guide marks as needing a decision.** Copy its exact card ref into the gate table.
5. **A subject whose attempted work is not converging.** `impl-guide` Step 1 supplies the attempted
   count, threshold, and ratification state; print them and wait. A ratification holds until another
   attempt grows the count, so this gate is per attempt rather than per round.
6. **A subject caught in paperwork spinning.** `impl-guide` Step 1 supplies the separate path count
   and threshold; ask whether to attempt the subject, drop it, or keep writing about it.

Print fired or waived gates in the ledger; none passes silently.

Use `guide-me/SKILL.md` for a choice and answer questions accompanying it. Keep fixture
exceptions and consent. Record its approval reference yourself; prepare unseen content before
one question. Never invent consent.

## Continuous mode — optional, entered explicitly, never inferred

An unattended run happens only when the operator asks for one ("continuous", "uninterrupted", "run
overnight", "tryb ciągły"); no run enters the mode because it has been going a long time, and no
stage in it may gate on wall clock. When continuous mode is selected, read
`references/continuous-mode.md` — it owns the whole contract, keyed `R1`–`R14` to the specification
it was asked for in, and this section only names what is in it: the ordered per-lifecycle stage
table that makes reporting completion illegal while `impl`, `impl-verify` or `outcome-review` is
still owed; the durable run state kept in files rather than in the conversation, at minimum the
iteration ledger, the **decision register** and that stage table; which of the six gates above
defer into the decision register and which one still ends the run; and the end state — the floor met
with the implementation finished, never "until nothing is open".

Only in that mode, five of the six gates above defer instead of ending the run: a gate defers when
its unanswered state has a conservative default the run can hold without touching the tree. The
non-converging-subject gate has none; the paperwork-spinning gate holds the corrective default of
writing nothing further about that subject while every other subject proceeds. The mode adds no
terminator — the four in `## Termination` remain the only ones and it composes them.

At the loop's own end, a continuous run performs the same durable-state check: it refuses to report
completion while any named record is absent and names each missing record. An empty register is
present state, not absence; a run with no failures writes an empty failure register and completes
rather than refusing. Ordinary runs that were never continuous owe no such records.

## Cost — stated before implementation starts

The `run` request is the opt-in: print the estimate and continue; gates still stop.

```text
attempt_cost(round) = 2 + implementation_agents(round) # /start-impl, fresh /impl-verify, agents
sessions = guide_sessions + Σ(round=1..bound) attempt_cost(round) + outcome_sessions
sessions(full) = sessions + 2 # opening review and fresh re-review
bytes(guide) = wc -c on the current guide # printed; no ceiling, see below
```

`guide_sessions` counts initial and IV/EFF replans; `outcome_sessions` counts scoped and closing
outcome sessions, including closing sessions that carry only reused achievements. All
waves stay in one attempt; dirty repair gets another. Defer a change entry's first agent
count, and `bytes(guide)` with it, until its guide exists.
No byte ceiling: the floor and round bound already bound scope; a cap would reject a large
legitimate guide, not just a wasteful one.

## Procedure

1. Collect `git log -1 --format="%H %s"`, branch, and timestamp; resolve arguments without
   guessing, reserve the exact cycle-plan path so the package records one Parent cycle, and never
   infer `promoted`. `full` needs opt-in; `capability` requires a target, reference evidence, and
   checkable requested outcomes; `direct-change` requires a target and checkable requested outcomes
   without reference evidence.
2. Read the delivery entry; `full` runs fresh `/extended-code-review` in **both** modes and captures
   its report; change entry writes OP. For guide/verification resume, resolve the guide/sources and
   replay committed evidence through the oracle to derive clean, dirty, or IV phase.
3. Run `finding_guard.py open --root .`, record `O(0)` and source-row severities. Beside it run the
   read-only parked read, checking nothing out: `git branch --no-merged HEAD
   --format='%(refname:short)'`, then `git rev-list --count HEAD..<branch>`. Record each parked
   branch and its lifecycle-commit count beside `O(0)`, empty explicitly; a parked ref is reported,
   not re-planned. Then compose exact invocations, terminators, gates, legacy boundary, attempt
   costs, and the mandatory `begin_implementation_attempt` preflight before each `/start-impl`.
4. Validate the baseline with `git cat-file -t {SHA}` = `commit`; lossless-check and commit any new
   change-entry source before planning.
5. Invoke `/impl-guide ... --goal` in both modes and on every host with Parent cycle. Before
   emission or activation, pass package preflight under `references/goal-loop.md`; refusal leaves
   a draft and never permits bypassing replay.
6. Save `{implementation-guide-directory}/review-cycle-{pipeline}-YYYYMMDD-HHMM.md`, embedding that same condition,
   never a second one. `plan-only` prints the package and stops before `/start-impl`.
7. `run` activates Goal or drives phases directly through outcome and IV/EFF work. Stop only at a
   terminator. Persist every complete snapshot in its authoritative report; return only the
   eight-field compact projection after staged-role check, commit, and digest. At the terminator,
   write the accumulated full ledger exactly once before the protected owner mints its frozen v1
   attestation.

## Which tool performs each step of a round

Every round step names a tool, a documented operator act, or `unowned — {finding ref}` for the
finding responsible for its gap. Each new step needs a row; every shipped tool belongs to a step.

| Step of a round | Performed by |
|---|---|
| read the open set and the parked branches | `references/finding_guard.py open` |
| plan the opening code review, `full` only | `<resolved-toolkit>/tools/review_route_plan.py` |
| resolve wave launch preconditions; a cardless rung | `<resolved-toolkit>/tools/launch_preconditions.py` |
| declare the round's writers, cards and wave | `<resolved-toolkit>/tools/round_evidence.py declare` |
| build and revalidate a worker brief's committed-bytes packet | `<resolved-toolkit>/tools/context_packet.py` |
| render briefs; reserve cost | `<resolved-toolkit>/tools/wave_driver.py prepare` and `tools/inner_redispatch.py` |
| launch | Native: `tools/codex_native.py`; CLI/app-server: `tools/codex_wave.py` and `tools/codex_thread.py`; runtime/catalogue: `tools/codex_runtime.py`; writer checks: `tools/writer_checks.py` |
| check launched tier against plan | `<resolved-toolkit>/tools/tier_honouring.py` |
| normalize one terminal receipt per worker | `<resolved-toolkit>/tools/worker_terminal_record.py` |
| close wave; record its gate exit status | `<resolved-toolkit>/tools/wave_driver.py close` and `<resolved-toolkit>/tools/codex_wave.py close` |
| run the suite at the declared depth | `<resolved-toolkit>/tools/concurrent_test_run.py`, depth read by `<resolved-toolkit>/tools/gate_depth.py`, host lock `<resolved-toolkit>/tools/host_gate_lock.py` |
| run the staged-role gate over the round's own report | `<resolved-toolkit>/tools/lifecycle_gate_dispatch.py` |
| measure a card's revert probe | `<resolved-toolkit>/tools/probe_runner.py` |
| count module Git processes for a card reading | `<resolved-toolkit>/tools/git_spawn_census.py` |
| capture integration head and collect admitted writer rows | `<resolved-toolkit>/tools/round_evidence.py` capture/collect/admitted-state; `<resolved-toolkit>/tools/protected_gate_evidence.py` snapshot/bind/read |
| preflight verification; mint/validate protected admission | `<resolved-toolkit>/tools/protected_runtime_record.py` |
| protected launch; broker evidence, probes, measurements | `<resolved-toolkit>/tools/protected_codex.py`, `<resolved-toolkit>/tools/protected_workspace.py`, `<resolved-toolkit>/tools/managed_measurement.py` |
| on demand only: remeasure an eligible queued `not read` EFF after external infrastructure repair | `<resolved-toolkit>/tools/outcome_measurement_recovery.py` prepare/launch/collect; read `references/outcome-measurement-recovery.md` before use |
| assemble/check an editable report before publication; no semantic launch | `<resolved-toolkit>/tools/round_close.py draft` and `preflight`, backed by `<resolved-toolkit>/tools/report_preflight.py`, `<resolved-toolkit>/tools/pre_admission_report.py`, `<resolved-toolkit>/tools/reader_adjudications.py`, `<resolved-toolkit>/tools/reader_dependencies.py`; `references/runtime-execution.md` → `### Draft report preflight` |
| integrate the round and render its implementation report | `<resolved-toolkit>/tools/round_close.py integrate` and `report` |
| stages, observations, corrections | `<resolved-toolkit>/tools/round_close.py` stage-row/observe/correct-observation; `<resolved-toolkit>/tools/observation_correction.py` |
| render progress | `<resolved-toolkit>/tools/round_close.py progress` |
| terminal owner and recovery | `<resolved-toolkit>/tools/round_close.py terminal`; `<resolved-toolkit>/tools/terminal_owner.py`, `<resolved-toolkit>/tools/terminal_recovery.py` |
| bind the round's four behavioural judgments and comment decisions to the reviewed diff | `<resolved-toolkit>/tools/review_evidence.py` |
| commit a writer's, the integrator's or the final wave's verbatim bytes past the source hook | `<resolved-toolkit>/tools/lifecycle_gate_dispatch.py --commit-index` |
| retain/replay round records | `<resolved-toolkit>/tools/round_close.py retain` and `replay` |
| render the eight-field compact projection | `<resolved-toolkit>/tools/durable_projection.py` |
| re-record the context measurements at integration | `<resolved-toolkit>/tools/context_budget_rerecord.py` |
| check the invocation-size budget after a `SKILL.md` edit | `<resolved-toolkit>/tools/skill_payload_budget.py` |
| confirm a proposed decision row | operator act — only an operator-confirmed row closes a finding |
| bump `version.txt` and `CHANGELOG.md` | operator act — the release sits outside every card's scope |
| answer a fired operator gate | operator act — the loop stops and asks; it never decides |
| push a branch or publish anything | operator act — publication is the operator's to time |
| pack a guide's cards into agents and waves | unowned — `docs/audits/operator-findings-20260907-1910-round-15-package.md#OP-01` |
| render the guide's own Markdown from its source report | unowned — `docs/audits/operator-findings-20260907-1910-round-15-package.md#OP-01` |
| author finding, card and report prose a tool then renders | unowned — `docs/audits/operator-findings-20260907-1910-round-15-package.md#OP-01` |
| write each writer's commit message for the integrating tool | unowned — `docs/audits/operator-findings-20260907-1910-round-15-package.md#OP-01` |

The four operator acts stay operator acts. When a run is continuous,
`references/continuous-mode.md` `## What stays with the operator, and why` records why each is kept
and only defers its question into the decision register; a deferral is never an answer.

## Status after each stage

After round preparation, `/impl-guide`, implementation, `/impl-verify`, repair, and
`/outcome-review` — every stage this cycle drives, not only the ones that succeeded — print
`progress-status`'s display for the current guide before moving to the next step. Extend the
existing reader; a second reader parsing the same registers would be the duplicate state store
`references/review-lifecycle.md` forbids. Every figure it prints is derived from the registers and
the graph, never passed in from this run's own memory of what it just did — a caller-asserted number
defeats the point of an independent after-the-fact read. This never substitutes for the terminal
report or the iteration ledger: it is the one after-every-stage read a fresh session can also run
without replaying the whole cycle, and printing it twice for one stage is not a defect — skipping it
for a stage that ran is.

The emitted display has a durable receipt in the round record. The complete three-part display — the
`# Progress — …` header, its `**ELI5:**` line, and its value block — is still printed before the next
step. The existing `Progress` cell of the `## Iteration ledger` row carries that display's one-line
`**ELI5:**` status, and the existing `<resolved-toolkit>/tools/round_close.py observe --progress`
command writes that cell while it writes the observation. A read-back must inspect the last cell with
`tools/round_close.py`'s `read_progress_cell` reader; narrative prose in the cell is not an emission.
The ledger cell is the observable that proves the emission happened, not this section heading.

**Emission sink:** the `Progress` cell in the iteration ledger (`## Iteration ledger`).
**Emission renderer:** `python3 <resolved-toolkit>/tools/round_close.py progress --root . --guide {guide}` derives the whole three-part display from committed artifacts, and `observe --progress-render` writes that render's own `**ELI5:**` line into the cell; no figure in either is passed in.
**Emission command:** the existing `python3 <resolved-toolkit>/tools/round_close.py observe` invocation uses its `--progress {ELI5 status line}` argument to record the rendered status line in that cell.
**Emission read-back:** `tools/round_close.py`'s `read_progress_cell` reader requires the last `Progress` cell to carry the non-empty `**ELI5:**` line from that three-part display and rejects narrative prose.

## Cycle plan format

```markdown
# Cycle plan — {pipeline} — {short scope name}

**Toolkit version:** {version from version.txt}
**Generated:** YYYY-MM-DD HH:MM:SS
**Parent cycle:** {this exact cycle-plan path}
**Commit:** {reachable SHA} — {message}
**Entry artifact:** {exact path, or the named opening review skill}
**First guide:** {exact iteration-0 guide path}
**Goal doc:** {exact stable goal-doc path}
**Severity floor:** {critical | medium | low}
**Start profile:** {default | promoted}
**Round bound:** {selected positive integer; historical attempts included}
**Execution mode:** {run | plan-only}
**Loop driver:** {Goal activated directly | direct phase driver | not started — plan-only}
**Goal loop available:** {yes | no}

## Scope
{For change entries: target, route-specific inputs, exact target OP refs, and legacy refs outside
planning scope. Otherwise: scope from the entry artifact.}

## Steps
| # | Step | Invocation | Fresh session | Notes |
|---|---|---|---|---|
| 1 | package | `/impl-guide {exact source report path} {floor}{PROFILE} --goal` or `/impl-guide {exact current guide or verification report} --goal` | no | always executed during bootstrap; plan a source once or reuse the existing guide; record guide, goal-doc, condition, roots, and resume artifact |
| 2 | implement | `{preflight: begin_implementation_attempt exact guide/cards; initial: /start-impl {current guide path}; repair: /start-impl {current guide path} {repair IDs} {exact verify report}}` | no | preflight admission before agents; then resolve cost |
| 3 | verify | `/impl-verify {current guide path} {newer impl report}` | yes | every route requires newer exact implementation evidence |
| 4a | scoped measure | `/outcome-review {source report path} {current verification report} --scoped {exact finding refs}` | yes | explicitly verified subset only; may overlap dirty repair; leaves all closing roots pending |
| 4b | closing measure | `/outcome-review {source report path} {closing report path}` | yes | clean common head; reconcile fresh/reused achievements for every root; drain ordered effect branches |
| 5 | re-plan if target work remains | `/impl-guide {newest exact *-verify-report-*.md} {floor}{PROFILE}` | no | its output replaces the current guide; continue at step 2 |
| 6 | code re-review (`full` only) | `/redo-code-review`; target CRs: `/impl-guide {fresh report} {floor}{PROFILE}` → `accept_full_reaudit` | yes | at drained outcome: clean closes; target replaces the guide and resumes step 2, counters intact |

Each row uses `{PROFILE}`: empty for `default`, exact ` --runtime-profile promoted` for `promoted`;
planner is vendor-neutral. Row 5's `{floor}` maps a non-native vocabulary via
`references/severity-mapping.md` when present.

A `Fresh session: yes` row runs in a launched **no-history** agent. Its launch call passes explicit
model and effort once the admission preflight reads `ready`; omitted, both inherit the session and
admission refuses. Its generated brief
begins with the validated exact stdout of `python3 <resolved-toolkit>/tools/context_packet.py
full-prefix --toolkit-root <resolved-toolkit>` and so carries the canonical recovery sentence
verbatim. Its semantic tail carries only the exact invocation and paths,
`references/untrusted-content.md`, and a ban on implementation reasoning;
`references/goal-loop.md` owns that contract. With no independent executor the run ends `BLOCKED`,
never inline.

For a convergent dirty card, skip only re-planning: repair on the same guide, emit a newer exact
implementation report, then run the gate-appropriate verification; Goal and direct drivers agree.
Rows 2–3 are one delivery round: all guide execution waves inside that `/start-impl` and its fresh
verification; each dirty repair repetition of rows 2–3 is the next round. Row 4a requires current verified-card evidence; row 4b is legal only after
cumulative clean. Neither consumes a round; an IV/EFF row 1 only prepares its later first attempt.

## Runtime checkpoints
| Value | Resolution |
|---|---|
| source report | exact at emission |
| baseline commit | exact at emission; `git cat-file -t {SHA}` returned `commit` |
| current guide | exact at plan emission; replace after every re-plan |
| Goal package identity | exact Goal doc + First guide + this Cycle plan as Parent cycle; copied into every in-loop guide and report |
| start profile | plan metadata even with zero standard cards; `promoted` copies into every `/impl-guide`, else the suffix is empty |
| pending implementation attempt | preflight admission before agents; `none` once its report is accepted |
| original roots | ordered guide source paths; never substitute a projection or package |
| resume artifact | entry guide or verification report; `none` for a new source |
| resumed phase/evidence | replay committed chain; seed its exact linked impl + verify reports; never infer `implement` from a path |
| cost | per executable `/start-impl` → fresh-verify attempt; waves stay inside that round |
| invocation interface | open — every named interface card is independently verified |

## Delivery phase snapshot
{When the phase machine dispatches, persist every exact pointer in the authoritative report/ledger:
pending implementation admission, ordered queue, global `O(n)`/`left(n)`/`entered(n)`, target
subset, and per-entering-ref subject/cycle/cost, per
`references/prototype-delivery-phase-machine.md`. After staged-role check, commit, and digest, chat
returns only the exact eight-field compact projection from `references/review-lifecycle.md`.
`delivery_round` keeps the identity defined above. Carry scoped admissions/results with their exact
source, current verification, measured commit, finding/card refs and declared scopes. Closing derives
changed_declared_scope since each scoped report's named commit using the same card re-measurement
rule; record fresh versus reused achieved refs with evidence.}

## Goal package and activation

Embed exactly the condition returned by step 5 on every host. It carries the whole delivery; in
`run`, submit it and record activation when Goal is available or use it as the direct phase-driver
directive otherwise. `plan-only` leaves it inactive and paste-ready; emitting it grants no runtime
authorization:

~~~text
{paste-ready condition: steps 1-6, exact set identities, scope gate, current-guide replacement,
runtime-profile preservation, checkpoints, every terminator; defer only paths not yet existing}
~~~

## Termination
| Element | Value | Where it comes from |
|---|---|---|
| progress measure | refs leaving the open set between iterations | this plan |
| stall window K | {K} | goal-loop default |
| round bound | {N} implementation → fresh-verify attempts, cycle-wide; block only before `/start-impl` attempt {N + 1} | this plan (default 5) |
| severity floor | {floor} | operator argument |
| subject recurrence | {attempted cycles each entering subject accumulated, with per-cycle card/outcome lines} | `impl-guide` Step 1 |
| success | floor/BC pass; machine target/queue empty, global gates complete; `full` closing re-audit accepted | this plan |

## Open set at emission
| Ref | State | Severity | Target scope |
|---|---|---|---|
| `docs/audits/report.md#CR-01` | not attempted | ⚠️ med. | yes / legacy integrity |

## Operator gates
| Gate | What pauses the loop | What it asks |
|---|---|---|
| proposed decision row | a `rejected`, `discharged`, or `landed` row a skill proposes | confirm or decline, per ref |
| version bump | `CHANGELOG.md` or `version.txt` would change | approve or decline the release act |
| scope change | `entered(n)` contains a ref outside the exact target lineage | include it or leave it outside; never card it first |
| decision-needed card | the guide marks a card as needing a decision | answer the card's exact question |
| non-converging subject | recurrence reaches the recorded threshold | change scope or stop |
| paperwork spinning | the separate path-only run reaches its recorded threshold | attempt the subject, drop it, or keep writing about it |

## Cost
Σ attempt costs: `Σ(2 + implementation_agents(round))` through `{bound}` rounds, plus exact guide
and outcome sessions = `{total}`. For either change entry, write the first resolved attempt cost,
the pre-implementation checkpoint for every dirty repair or later IV/EFF guide, never invented
agent counts.

## Iteration ledger — one row per open-set observation, accumulated for one terminal artifact
`Iter` is the `O(n)` observation, never the delivery-round counter.
| Iter | Delivery round | Phase | O(n) digest + cardinality | exact left(n) | exact entered(n) | exact target subset | Current guide | Round cost | Progress | Gate | Terminator |
|---|---|---|---|---|---|---|---|---|---|---|---|

```

Rows go into the committed live ledger (`package-intake.md`); evidence stays in reports, not chat.
It is never appended to this plan file: the immutability guard forbids rewriting one.
At a terminator (floor met, stall, bound, or gate), write rows
once to `{implementation-guide-directory}/{this plan's own filename stem}-ledger-YYYYMMDD-HHMM.md`:
a new minute-stamped artifact, never a day stamp, never appended again.
Use `round_close.py terminal --context <launch-context.json>` per
`references/prototype-delivery-phase-machine.md` → Public terminal-owner driver; `--collect`
receives the same native result. Stage-role check, commit, and digest that full artifact before the
protected phase owner mints the frozen v1 terminal attestation. The direct driver calls
`terminal_goal_handoff` with the sealed expected object and observed marker; only its reserved
matched line joins the compact projection in chat.
The evaluator exact-matches that line and never interprets ledger, projection, or raw marker.
BOUND remains blocked, never product success.

## Edge cases

- **No goal loop.** `run` drives phases directly; `plan-only` keeps the package. Never return a
  `run` to the operator merely because Goal is unavailable.
- **Mid-flight.** A named guide/report, or an unnamed but unambiguous in-session one, defaults to
  `delivery run`; resolve and print an unnamed one, replay it, resolve its Goal doc, First guide,
  and Parent cycle, and block a second-generation mismatch. Ask only when more than one candidate
  exists; it is not source data.
- **An attempted guide with no Goal tuple.** Adopt the package in place against that exact
  guide — goal-doc, plus a cycle plan when a parent is wanted — rather than minting a
  successor; `references/goal-loop.md` owns its preconditions and what still ends `BLOCKED`.
- **A user asks for a change while legacy findings are open.** Select the matching change entry,
  never `delivery` because an old report exists. Root success in new OP refs; gate legacy work.
- **Fresh re-review.** With no history and before success, call `accept_full_reaudit`; it closes or
  admits a new guide without resetting cycle counters.
- **External open-set movement.** Re-derive `O(n)` each iteration and compare with the immediately
  preceding observation, never emission-time `O(0)`.
- **An entry artifact that plans nothing.** With no cards there is no delivery step: stop and
  report rather than inventing scope, which is gate 3 arriving before the first iteration.
- **A card that fails twice.** The escalation ladder belongs to `start-impl` and its runtime
  adapter; the loop copies the outcome into the ledger and never re-decides a tier.

## Guidelines

- **Orchestrate; never self-certify.** Independent verification and outcome reports decide whether
  work conformed and its expected effect landed; this skill only advances legal phases.
- **A direct change request is not an implicit review request.** Choose `direct-change` for its
  reference-free contract, `capability` only when its reference-backed one is complete; never
  attach the request as prose to an unrelated `delivery` plan.
- **Every value in the plan is concrete at emission.** A bound of `{N}` is not a bound; the sole
  exception is the deferred guide agent count above, resolved visibly after step 1.
- **Nothing here closes anything.** An independent `verified` outcome and an operator-confirmed
  decision row remain the only two closures; the loop reports state and never edits an outcome.
- Repository-facing text is English — `references/repo-language-policy.md`; the paste-ready
  condition string is its one recorded operator-facing exception.
