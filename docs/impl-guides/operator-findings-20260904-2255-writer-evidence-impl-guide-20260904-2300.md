*plumbrule v12.0.1*

# Implementation guide — make the writer evidence a round can actually produce admissible

**Toolkit version:** 12.0.1
**Source:** `docs/audits/operator-findings-20260904-2255-writer-evidence-is-unreachable.md`
**Generated:** 2026-09-04 23:00:00 CEST
**Severity filter:** medium
**Start profile:** default
**Goal doc:** `docs/impl-guides/operator-findings-20260904-2115-session-close-impl-guide-20260904-2155-goal.md`
**First guide:** `docs/impl-guides/operator-findings-20260904-2115-session-close-impl-guide-20260904-2155.md`
**Parent cycle:** `docs/impl-guides/review-cycle-delivery-20260904-2130.md`
**Target:** /Users/botmateusz/workspaces/claude/claude-skills
**Base commit:** `3b72b10`

## What this guide carries

Both findings of the source report clear the `medium` floor — one `critical`, one `high` — and both
become cards. Both readings were re-run verbatim at this base and return their emission values with
every negative control passing.

**This guide is the cycle's own unblocking.** Round 1 delivered two cards on a green whole tree and
its independent verification refused to measure either, because the writer evidence protected
admission requires cannot be produced by the route `start-impl` prescribes. Until that is repaired,
no verification in this repository can close a finding, and the cycle's open set cannot move —
`O(1)` was byte-identical to `O(0)`, which is stall observation 1 of 2.

## Subject recurrence (impl-guide Step 1.7)

The subject is **writer terminal evidence and the HEAD equality admission binds it to**. It has one
prior cycle: `docs/impl-guides/operator-findings-20260904-1408-failure-register-impl-guide-20260904-1435-impl-report-20260904-1805-verify-report-20260904-1855.md#IV-03`
measured the same equality for `tools/protected_runtime_record.py` on 2026-09-04 and named it
"structurally cannot hold for an isolated workspace delivery shape". That row is still
`unplanned … no guide`. **One prior cycle, and it changed no path at all** — the row was emitted and
never planned. No arm of the recurrence gate fires: not three cycles, not two cycles each emitting a
fresh finding, and not two consecutive cycles changing only this lineage's own documents. This is
the second time the subject is named and **the first time it is carded**.

## Test baseline

`Ran 2735 tests in 294.8s across 55 modules (2 failed)` from `python3 tools/concurrent_test_run.py`
with Node 22 on `PATH`, measured at `8669d926987c187e31c4e5b2557ca5e5c529aecf`. That commit is an
ancestor of this guide's base (`git merge-base --is-ancestor 8669d92 HEAD`, exit 0) and the command
is the one every `Full lane` cell below records.

The two red modules are `tests.test_report_content_contract` and
`tests.test_gate_reader_scope_contract`, both red over defects of immutable committed artifacts,
both operator-reserved. **No card here widens, narrows or creates a baseline for either**, and no
Definition of Done depends on either being green.

---

## New Patterns This Guide Introduces

| Pattern | Created by | Location | Used by |
|---------|-----------|----------|---------|
| Writer evidence that a real round can produce, and one stated route that produces it | IMPL-1 | `references/runtime-execution.md`, `tools/protected_runtime_record.py`, `tools/worker_terminal_record.py`, `start-impl/SKILL.md` | every later verification |
| A mandatory gate that names the runtimes on which it can read only half its subject | IMPL-2 | `tools/tier_honouring.py` | every later wave boundary |

---

### IMPL-1: Writer evidence a round can actually produce, and the route that produces it

**Source:** docs/audits/operator-findings-20260904-2255-writer-evidence-is-unreachable.md#OP-01
**Severity/Priority:** critical
**Workstream:** A — writer evidence
**Wave:** 1
**Reasoning tier:** high
**Test baseline:** `Ran 2735 tests in 294.8s across 55 modules (2 failed)`, `python3 tools/concurrent_test_run.py`, measured at `8669d926987c187e31c4e5b2557ca5e5c529aecf`

#### Context

`references/runtime-execution.md:191-193` requires every `admitted_writer_rows` entry's `final_head`
to equal both the receipt `expected_base` **and the verifier's admitted HEAD**. `:251-254` states
the consequence in the file's own words: *"No commit may land between the last writer's terminal
event and admission: it becomes the admitted HEAD, but no admitted writer row can then satisfy the
required HEAD equality."*

`start-impl/SKILL.md` mandates two commits after the writer's terminal event — the wave commit
("The wave must be committed before the next one starts") and the report commit ("staged-role
checked and committed") — and **states that barrier nowhere**. The isolated-worktree route makes it
worse than an ordering problem: integration is a cherry-pick, which mints a new SHA, so the writer's
head can never equal the integrated head under any ordering at all.

The same equality is enforced at an earlier boundary by `tools/worker_terminal_record.py:581`. On
this cycle's round 1 it refused the wave gate — `worker 'worker:A' final HEAD differs from expected
base` — while that worker's commit's parent *was* exactly the expected base and its ten changed
paths were exactly its ten owned paths. Nothing was wrong with the work; the gate cannot express
what the work was.

Nine of 189 committed verification reports are `pre-admission-blocked-v1` on
`admitted_writer_owners`, the oldest from 2026-08-30.

#### Reading at guide time

`python3 -c "import pathlib,re;vs=sorted(pathlib.Path('docs/impl-guides').glob('*verify-report-*.md'));txt={p:p.read_text() for p in vs};blocked=[p.name for p in vs if 'pre-admission-blocked-v1' in txt[p] and 'admitted_writer_owners' in txt[p]];s=pathlib.Path('start-impl/SKILL.md').read_text();r=pathlib.Path('references/runtime-execution.md').read_text();print({'verification_reports':len(vs),'blocked_on_writer_owners':len(blocked),'start_impl_states_the_writer_barrier':bool(re.search(r'No commit may land between the last writer',s)),'runtime_execution_states_the_writer_barrier':bool(re.search(r'No commit may land between the last writer',r)),'control_some_report_is_not_blocked':len(blocked)<len(vs)})"` — run from the repository root. proxy: the literal `No commit may land between the last writer` stands for the barrier being stated in that file; negative control: `runtime_execution_states_the_writer_barrier` must be `True`, proving a `False` on the other file is absence rather than a phrase this repository never uses.

Value at emission: `{'verification_reports': 189, 'blocked_on_writer_owners': 9, 'start_impl_states_the_writer_barrier': False, 'runtime_execution_states_the_writer_barrier': True, 'control_some_report_is_not_blocked': True}`

#### What to do

**This card has two admissible readings and you choose exactly one, on evidence, not on taste.**
Both are legitimate; write down in your workstream report which you chose and why the other was
rejected.

- **Reading A — admission binds what the writer produced, not the SHA it produced it at.** A writer
  row names a commit whose *tree* the writer produced, proven by that worker's own terminal receipt
  (owner, changed-path set, base). The HEAD equality becomes a provenance check: the admitted HEAD
  must be reachable from the writer's base and its tree must be accounted for by the union of the
  admitted writers' changed paths. This keeps the guarantee the equality exists for — a writer row
  still cannot name an arbitrary commit — while admitting a cherry-pick and an orchestrator-side
  commit, which is how every round in this repository actually lands.
- **Reading B — the contract names one workspace mode in which the equality is reachable**, and
  `start-impl` routes to it, states the barrier, and refuses to commit while a protected
  verification is pending on the checkout. Reading B is only admissible if you can name the mode and
  demonstrate a round in it; if every mode this toolkit documents makes the equality unreachable,
  Reading B is not available and you must say so.

Whichever you choose:

1. **`references/runtime-execution.md`** — the writer-row rule and the barrier paragraph must end up
   consistent with each other and with what a round can do. Do not delete the barrier; it exists
   because a later commit really does make the evidence meaningless. If you take Reading A, the rule
   changes from SHA identity to provenance and the barrier paragraph is re-stated in those terms.
2. **`tools/protected_runtime_record.py`** — the check at `produce_record`'s writer-row validation
   follows the rule, and its refusal message names which half failed.
3. **`tools/worker_terminal_record.py`** — the wave gate at `:581` enforces the same equality at the
   earlier boundary and must move with it, or the wave gate keeps refusing what admission would now
   accept.
4. **`start-impl/SKILL.md`** — it must state the barrier it is asking the orchestrator to respect.
   Today it names neither the barrier nor the consequence, so an integrator violates it without ever
   having been told it exists.
5. If any file you change sits on a context-budget family's maximum carrier's mandatory path,
   re-record that family **once, after all edits are final**, from a live re-derivation, across the
   fixture, the `FLOW_SPEED_CONTEXT_REMEASUREMENT_HISTORY` mirror and the `CLAUDE.md` ledger
   sentence. Derive the families with the command `CLAUDE.md` `## Gotchas` publishes; never assume
   which family a file belongs to.

Follow the pattern in: the existing per-clause readers in `delegated_execution_defects`
(`tests/test_runtime_execution_contract.py`) for contract text, and the existing fail-closed
refusal style of `tools/worker_terminal_record.py` for code.

#### Scope
- Files: `references/runtime-execution.md`, `start-impl/SKILL.md`, `tools/protected_runtime_record.py`, `tools/worker_terminal_record.py`, `tests/test_protected_runtime_record.py`, `tests/test_worker_terminal_record.py`, `tests/test_runtime_execution_contract.py`, `tests/test_skill_behaviour.py`, `tests/fixtures/skill-behaviour/context-budget.json`, `CLAUDE.md`
- New files: none
- Dependencies: none

#### Definition of Done
- [ ] A test constructs **the exact shape this cycle's round 1 produced** — a worker that committed in an isolated worktree at a head whose parent is the expected base, an orchestrator that cherry-picked it to a different SHA, and a later report commit — and asserts that the wave gate emits a receipt and that `produce_record` admits it. That test must fail on the pre-change code.
- [ ] A second test asserts the guarantee is **not** given away: a writer row naming a commit the writer did not produce is still refused, by name.
- [ ] The card's own reading returns `start_impl_states_the_writer_barrier: True`, with `blocked_on_writer_owners` unchanged at 9 — the nine committed reports are immutable and this card does not touch them
- [ ] `python3 -m unittest tests.test_protected_runtime_record tests.test_worker_terminal_record tests.test_runtime_execution_contract tests.test_skill_behaviour tests.test_version_consistency` exits 0
- [ ] `python3 tools/skill_payload_budget.py` exits 0
- [ ] `python3 -m ruff format --check .`, `python3 -m ruff check .` and `python3 -m mypy` each exit 0
- [ ] Existing tests pass
- [ ] New tests cover the change
- [ ] Linting / CI passes

#### Edge cases
- A writer row naming a commit whose tree no admitted writer produced is refused — the fix admits provenance, never any commit.
- Deleting the barrier paragraph from `references/runtime-execution.md` reddens a named test rather than leaving the section quietly shorter.
- The nine already-blocked verification reports are committed and immutable: this card changes none of them and their count does not move.
- A wave with two or more writers still requires the union of their changed paths to account for the delivered tree; a single-writer fix that silently assumes one writer is a defect.

#### Test scenarios
- **Unit:** with a writer record whose `final_head` is the worker's own worktree commit and an expected base that is that commit's parent, the wave gate emits one canonical `worker-terminal-receipt-v1` and exits 0; on the pre-change code the same input exits 1 naming the worker.
- **Unit:** with a writer record naming a commit unreachable from the expected base, the gate still exits non-zero and the message names the row.
- **Integration:** `python3 tools/concurrent_test_run.py` reports no failing module beyond the two operator-reserved ones recorded in the baseline above.

#### Dependencies
- Blocked by: none
- Blocks: IMPL-2

---

### IMPL-2: A mandatory gate says where it can read only half its subject

**Source:** docs/audits/operator-findings-20260904-2255-writer-evidence-is-unreachable.md#OP-02
**Severity/Priority:** high
**Workstream:** A — writer evidence
**Wave:** 1
**Reasoning tier:** high
**Test baseline:** `Ran 2735 tests in 294.8s across 55 modules (2 failed)`, `python3 tools/concurrent_test_run.py`, measured at `8669d926987c187e31c4e5b2557ca5e5c529aecf`

#### Context

`references/continuous-mode.md` `R1` and `R14/P8` make `tools/tier_honouring.py check` non-optional
at every wave boundary, because the measured default was to ignore the plan 23 times out of 23. Its
Claude adapter reads `model` and `effort` from the runtime's own launch record. The harness's
record for a Workflow subagent is `agent-<id>.meta.json`, and across **1,539** such records this
harness has written, `model` appears in **545** and `effort` in **0**.

So on the one runtime this toolkit is executed on, the check returns `refused` — not `agree`, not
`mismatch`. A `refused` verdict does not stop a wave, so a gate a reference calls non-optional
silently returns nothing, every time, and nothing anywhere says so.

This card does not put a field in the harness's record: that file is written outside this
repository and no card here can reach it.

#### Reading at guide time

`python3 -c "import json,pathlib,collections,re;recs=sorted(pathlib.Path('/Users/botmateusz/.claude/projects').rglob('subagents/workflows/*/agent-*.meta.json'));c=collections.Counter();[c.update(json.loads(p.read_text()).keys()) for p in recs];t=pathlib.Path('tools/tier_honouring.py').read_text();print({'records':len(recs),'records_carrying_model':c['model'],'records_carrying_effort':c['effort'],'tool_names_a_half_pair_runtime':bool(re.search(r'compare only half|half the pair|states no effort.{0,80}runtime',t)),'control_records_were_found':len(recs)>0})"` — run from the repository root. This reading crosses the repository boundary on purpose; the two counts grow with every session and the claim is the **zero**. proxy: the alternation `compare only half|half the pair|states no effort…runtime` stands for the tool naming the half-pair case in its own text; negative control: `records_carrying_model` must be non-zero, proving `records_carrying_effort: 0` is a missing field rather than an unreadable record set.

Value at emission: `{'records': 1539, 'records_carrying_model': 545, 'records_carrying_effort': 0, 'tool_names_a_half_pair_runtime': False, 'control_records_were_found': True}`

#### What to do

1. **`tools/tier_honouring.py`** — make the half-pair case a named, first-class outcome rather than
   an undifferentiated `refused`. A row whose record carries the model and not the effort is
   reporting something quite different from a record that could not be read at all, and an operator
   reading the gate's output must be able to tell them apart. State it in the module's own text so
   the reading above can find it.
2. Decide, and record in your workstream report, whether a half-pair comparison should **fail** the
   gate or **report**: the tier is a pair, and half of it agreeing is not the plan being honoured.
   Whatever you choose, the exit status and the printed row must agree with each other and with what
   `references/continuous-mode.md` `R1` says the gate is for.
3. Do **not** invent an effort value, do not read the effort from the orchestrator's session, and do
   not fall back to a default — a coordinate that is absent is absent, and guessing it is exactly the
   silent-agreement failure `R1` exists to catch.

#### Scope
- Files: `tools/tier_honouring.py`, `tests/test_tier_honouring.py`
- New files: none
- Dependencies: none

#### Definition of Done
- [ ] The card's own reading returns `tool_names_a_half_pair_runtime: True`, with `records_carrying_effort` still `0` and `records_carrying_model` still non-zero
- [ ] A test drives the tool with a record carrying a model and no effort and asserts the named half-pair outcome, distinct from an unreadable record
- [ ] A test asserts that no default or inferred effort is substituted anywhere on that path
- [ ] `python3 -m unittest tests.test_tier_honouring` exits 0
- [ ] Existing tests pass
- [ ] New tests cover the change
- [ ] Linting / CI passes

#### Edge cases
- A record carrying neither coordinate is still distinct from one carrying the model alone; collapsing the two into one outcome loses the finding.
- The Codex adapter reads both coordinates from a rollout, so a change here must not alter what a Codex record resolves to — that path is not the one this card is about.
- A half-pair outcome that silently exits 0 is the failure this card exists to fix, not a fix.

#### Test scenarios
- **Unit:** given a resolution declaring `high`/`opus`/`xhigh` and a record carrying `model` only, the tool's row names the half-pair outcome and its exit status matches the decision recorded in the report.
- **Unit:** given a record carrying neither coordinate, the row is a different outcome than the half-pair one.
- **Integration:** `python3 tools/concurrent_test_run.py` reports no failing module beyond the two operator-reserved ones.

#### Dependencies
- Blocked by: IMPL-1
- Blocks: nothing

---

## Execution plan

Resolve runtime and workspace mode per `references/runtime-execution.md`. Composed by file ownership
first: both cards own tooling on the protected-admission path and `IMPL-1` may move a context-budget
family maximum whose re-record must happen once, against final text. They are one agent running a
sequence, not two agents and not two waves.

**This guide is authored by the orchestrating session, executed by a delegated Codex runtime,
committed by the orchestrating session, and verified independently.** The delegated runtime does not
commit: `references/runtime-execution.md` `## Delegated execution` now states that rule and its
reason, landed by this cycle's own `IMPL-1` of the preceding guide.

### Guide execution wave 1 (sequential)
- Relation forced by: file ownership — `IMPL-1` owns `tools/protected_runtime_record.py`, whose `read_launch_coordinates` is the reader `IMPL-2`'s tool calls; and `records a measurement over another card's bytes` — `IMPL-1` may move the `review` and `delivery` family maxima recorded in `tests/fixtures/skill-behaviour/context-budget.json`
- **Agent 1 — Workstream A: writer evidence** — IMPL-1, IMPL-2 — files: `references/runtime-execution.md`, `start-impl/SKILL.md`, `tools/protected_runtime_record.py`, `tools/worker_terminal_record.py`, `tools/tier_honouring.py`, `CLAUDE.md`, `tests/test_protected_runtime_record.py`, `tests/test_worker_terminal_record.py`, `tests/test_tier_honouring.py`, `tests/test_runtime_execution_contract.py`, `tests/test_skill_behaviour.py`, `tests/fixtures/skill-behaviour/context-budget.json` — complexity: L — reasoning: high

| Guide execution wave | Agents | Cards | Complexity | Reasoning | Start profile | Dependencies | Target repository | Fast lane | Wave lane | Full lane |
|-------|--------|-------|------------|-----------|---------------|---------------|--------------------|-----------|-----------|-----------|
| 1 | 1 | 2 | L | high | default | none | `/Users/botmateusz/workspaces/claude/claude-skills` | `full — references/gate-depth.md admits no gate point below full` | `full — references/gate-depth.md admits no gate point below full` | `python3 tools/concurrent_test_run.py` |

The three lane cells are the target repository's own declaration, read rather than invented:
`references/gate-depth.md` `## Admission and demotion` records that no gate point has earned a depth
below `full`, so both shallow lanes fall back to `full` with that reason.

## Handoff
- Source: `docs/audits/operator-findings-20260904-2255-writer-evidence-is-unreachable.md`
- Scope: `docs/audits/operator-findings-20260904-2255-writer-evidence-is-unreachable.md#OP-01`, `docs/audits/operator-findings-20260904-2255-writer-evidence-is-unreachable.md#OP-02`
- State: `planned`
- Evidence: `3b72b10` — both source readings re-run verbatim at that commit return their emission values with every negative control passing.
- Next: `/start-impl docs/impl-guides/operator-findings-20260904-2255-writer-evidence-impl-guide-20260904-2300.md`
