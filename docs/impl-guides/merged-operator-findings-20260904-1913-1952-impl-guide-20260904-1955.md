*plumbrule v12.0.1*

# Implementation guide — how the loop runs, what it records, and who is allowed to do which part

**Toolkit version:** 12.0.1
**Source:** `docs/audits/operator-findings-20260904-1913-verifiers-have-no-cost-rule.md`, `docs/audits/operator-findings-20260904-1925-loop-state-lives-outside-the-repository.md`, `docs/audits/operator-findings-20260904-1952-delegation-has-no-role-split.md`
**Generated:** 2026-09-04 19:55:00 CEST
**Severity filter:** medium
**Start profile:** default
**Target:** /Users/botmateusz/workspaces/claude/claude-skills
**Base commit:** `8c43bdc`

## What this guide carries

Five findings across three source reports, all five clearing the `medium` floor — three `high`,
two `medium` — and all five becoming cards. They are one subject seen from three sides: what a
running cycle costs, what it writes down, and who is permitted to do which part of it. Nothing is
proposed for rejection and nothing as `landed`: every source reading re-run verbatim at this base
returns its emission value with every negative control passing.

**Subject-recurrence count (impl-guide Step 1.7).** Each subject was walked back through its
lineage. *A cost rule for verifiers* — no prior cycle; the rule exists for implementation workers in
`references/worker-execution-protocol.md` and was never extended. *Durable run state* — one prior
cycle, `merged-review-v7#IMPL-3`, which wrote the contract this guide now makes enforceable;
adjacent, not the same subject. *A role split for a delegated runtime* — no prior cycle;
`## Delegated execution` landed hours earlier and binds what comes back, never who may be asked.
**No arm of the recurrence gate fires**, so no operator question is owed on it.

## This guide is written by the orchestrator and executed by a delegated runtime

That split is the point of `IMPL-5` and it is applied to this guide itself: the orchestrating
session authored every card below and will verify the result; a delegated runtime executes them and
authors neither the plan nor its verification. The executing runtime's returned values are a **claim
set to re-measure**, per `references/runtime-execution.md` `## Delegated execution`, so no figure
it reports enters an artifact until the orchestrator has re-measured it locally.

## Test baseline

`Ran 2728 tests in 384.2s across 55 modules (2 failed)` from `python3 tools/concurrent_test_run.py`
with Node 22 on `PATH`, measured at `967cdedd5067c5550945951c7c55cec1700ae00f` with HEAD read
before and after the run and byte-identical on both sides. That commit is an ancestor of this
guide's base (`git merge-base --is-ancestor` exit 0) and the command is the one every `Full lane`
cell below records, so both admission conditions hold.

The two red modules are `tests.test_report_content_contract` (12 failures) and
`tests.test_gate_reader_scope_contract` (1), both red over defects of immutable committed
artifacts, both operator-reserved. **No card here widens or creates a baseline for either, and no
Definition of Done depends on either being green.**

---

## New Patterns This Guide Introduces

| Pattern | Created by | Location | Used by |
|---------|-----------|----------|---------|
| A cost rule stated to a verifier, and the narrowing gate named as the path for an artifact check | IMPL-1 | `impl-verify/SKILL.md` | IMPL-2 |
| A stated verification fan-out width, derived from the target repository's own slowest declared gate | IMPL-2 | `impl-verify/SKILL.md` | nothing yet |
| A directory that holds a running cycle's own state, distinct from committed lifecycle evidence | IMPL-4 | `docs/cycle-state/` and `references/continuous-mode.md` | IMPL-3 |
| A terminal refusal naming each absent durable record | IMPL-3 | `references/continuous-mode.md`, `review-cycle/SKILL.md` | nothing yet |
| A role split binding a delegated runtime to execution alone | IMPL-5 | `start-impl/SKILL.md`, `impl-guide/SKILL.md` | this guide's own execution |

**Note:** `IMPL-4` creates the directory `IMPL-3`'s refusal names, so they share one agent.
`IMPL-1`, `IMPL-2` and `IMPL-5` all write `impl-verify/SKILL.md` or `start-impl/SKILL.md`,
so they share the other.

---

### IMPL-1: Give a verifier the cost rule a worker already has, and name the narrowing gate

**Source:** `docs/audits/operator-findings-20260904-1913-verifiers-have-no-cost-rule.md#OP-01`
**Severity/Priority:** high
**Workstream:** A — cost rules
**Wave:** 1
**Reasoning tier:** standard
**Test baseline:** `Ran 2728 tests in 384.2s across 55 modules (2 failed)` — `python3 tools/concurrent_test_run.py` with Node 22 on `PATH`, measured at `967cdedd5067c5550945951c7c55cec1700ae00f`, an ancestor of this base, HEAD unmoved across the run. The two operator-reserved red modules are out of scope.

#### Context

`references/worker-execution-protocol.md` tells an implementation worker "never the whole suite —
the integrator runs that once". `impl-verify/SKILL.md` says nothing of the kind, and neither file
points anyone at `tools/lifecycle_gate_dispatch.py` as the way to check **one artifact** without
running a module whole. The gate-reader split this repository shipped earlier the same day makes
that check cost 211 tests in roughly 40 s instead of 263; seven verifiers launched minutes later
measured artifacts by running modules whole, two concurrent `tests.test_report_content_contract`
among them, at a load average of 167.

The mention of the dispatcher already in `impl-verify/SKILL.md` is the report-staging step at the
end — "Stage this report by exact path, then run" — and is not the same instruction.

#### Reading at guide time

`Read how` (copied verbatim from the source; run from the repository root):

`python3 -c "import pathlib,re;impl=pathlib.Path('references/worker-execution-protocol.md').read_text();ver=pathlib.Path('impl-verify/SKILL.md').read_text();sti=pathlib.Path('start-impl/SKILL.md').read_text();pat=re.compile(r'never the whole suite',re.I);nar=re.compile(r'lifecycle_gate_dispatch',re.I);stage=re.compile(r'Stage this report by exact path',re.I);print({'worker_rule':len(pat.findall(impl)),'verifier_rule':len(pat.findall(ver)),'verifier_dispatcher_mentions':len(nar.findall(ver)),'control_rule_is_findable_where_it_exists':len(pat.findall(impl))>0,'control_verifier_mention_is_only_the_report_staging_step':len(stage.findall(ver))>0})"`

`Value at emission`: `{'worker_rule': 1, 'verifier_rule': 0, 'verifier_dispatcher_mentions': 1, 'control_rule_is_findable_where_it_exists': True, 'control_verifier_mention_is_only_the_report_staging_step': True}` — re-run verbatim at this base and unchanged.

#### What to do

1. In `impl-verify/SKILL.md`, state the cost rule in the verifier's own terms: a verifier re-measures
   what its cards touch and does not run the whole suite, because the orchestrator's reading at a
   named commit is the whole-tree evidence and is admitted the way a guide's baseline is.
2. In the same file, name `tools/lifecycle_gate_dispatch.py` as the path for checking **an
   artifact**, distinct from the report-staging step already there. Say what it buys, in this
   repository's own measured terms, without hard-coding a figure that will go stale.
3. Do not weaken the worker protocol's existing sentence and do not move it.

Follow the pattern in: `references/worker-execution-protocol.md`'s own wording, which states the
rule and names who runs the whole suite instead.

#### Scope
- Files: `impl-verify/SKILL.md`
- New files: none
- Dependencies: none

#### Definition of Done
- [ ] The source reading returns `verifier_rule` of at least 1, both controls still `True`.
- [ ] `verifier_dispatcher_mentions` is at least 2, and the added one is not the report-staging
      sentence — show this by deleting the added sentence and re-running, which must drop the count.
- [ ] `python3 tools/skill_payload_budget.py` exits 0 and `impl-verify` stays under target.
- [ ] Mutation: delete the added cost sentence; measure which tests turn red by name and record the
      measured set. **If none turn red, say so** — an unguarded sentence is reported, never counted
      as a pass.

#### Edge cases
- The figure "211 tests in ~40 s" is this repository's measurement of its own gate and belongs in a
  finding, not in a skill another repository reads. State the rule, not the number.
- `impl-verify/SKILL.md` is on a mandatory path; check the context-budget family after the edit.

#### Test scenarios
- **Unit:** the reading returns a non-zero `verifier_rule`.
- **Mutation:** the added sentence removed; measure and record.

#### Dependencies
- Blocked by: nothing
- Blocks: `IMPL-2`, which writes the same file

---

### IMPL-2: State a verification fan-out width, derived rather than chosen

**Source:** `docs/audits/operator-findings-20260904-1913-verifiers-have-no-cost-rule.md#OP-02`
**Severity/Priority:** medium
**Workstream:** A — cost rules
**Wave:** 1
**Reasoning tier:** standard
**Test baseline:** `Ran 2728 tests in 384.2s across 55 modules (2 failed)` — `python3 tools/concurrent_test_run.py` with Node 22 on `PATH`, measured at `967cdedd5067c5550945951c7c55cec1700ae00f`, an ancestor of this base. The two operator-reserved red modules are out of scope.

#### Context

Seven verifiers were launched at once because the admission rule wants one pinned base and separate
workflows interrupt each other — both true, and neither implies **seven**. On this host the same
unchanged module has measured **292.3, 158.8, 101.5 and 111.5 s** across four runs with no code
change between them; the variance is contention. Nothing in the corpus bounds the width.

#### Reading at guide time

`python3 -c "import pathlib,re;ps=sorted(list(pathlib.Path('.').glob('*/SKILL.md'))+list(pathlib.Path('references').glob('*.md')));g=lambda p:p.read_text(encoding='utf-8',errors='ignore');hits=[str(p) for p in ps if re.search(r'concurrent verifier',g(p),re.I) or re.search(r'verification (fan-out|width)',g(p),re.I)];ctl=[str(p) for p in ps if re.search(r'wave',g(p),re.I)];print({'files_bounding_verifier_concurrency':len(hits),'control_wave_vocabulary_is_present':len(ctl)>0,'files_scanned':len(ps)})"`

`Value at emission`: `{'files_bounding_verifier_concurrency': 0, 'control_wave_vocabulary_is_present': True, 'files_scanned': 83}` — `files_scanned` rises as this round adds references; only the first key is the subject.

#### What to do

1. In `impl-verify/SKILL.md`, state that a verification fan-out has a width, that the width is
   **derived from the target repository's own slowest declared gate** rather than from the harness
   concurrency cap, and that verifiers beyond the width run in a later group **at the same pinned
   base** so admission is unaffected.
2. Say why the obvious answer is wrong: one pinned base does not require one launch.
3. Ship no number. The derivation is the rule; a figure here would be this host's, not the reader's.

#### Scope
- Files: `impl-verify/SKILL.md`
- New files: none
- Dependencies: `IMPL-1` writes the same file

#### Definition of Done
- [ ] The reading returns `files_bounding_verifier_concurrency` of at least 1 with its control `True`.
- [ ] No integer width is hard-coded; show it by grepping the added text for a bare digit.
- [ ] `python3 tools/skill_payload_budget.py` exits 0.
- [ ] Mutation: delete the width sentence; measure which tests turn red by name, and report an empty
      set as an unguarded sentence rather than as a pass.

#### Edge cases
- A width of one is legal and is what a contended host deserves; the rule must not imply a minimum.
- The same base across groups is what keeps admission valid — say it, or the rule invites re-pinning.

#### Test scenarios
- **Unit:** the reading is non-zero.
- **Mutation:** width sentence removed; measure and record.

#### Dependencies
- Blocked by: `IMPL-1` (same file)
- Blocks: nothing

---

### IMPL-3: A continuous run may not report completion while its named records are absent

**Source:** `docs/audits/operator-findings-20260904-1925-loop-state-lives-outside-the-repository.md#OP-01`
**Severity/Priority:** high
**Workstream:** B — durable run state
**Wave:** 1
**Reasoning tier:** standard
**Test baseline:** `Ran 2728 tests in 384.2s across 55 modules (2 failed)` — `python3 tools/concurrent_test_run.py` with Node 22 on `PATH`, measured at `967cdedd5067c5550945951c7c55cec1700ae00f`, an ancestor of this base. The two operator-reserved red modules are out of scope.

#### Context

`references/continuous-mode.md` `## Durable run state` (**R14/P2**) is a good contract: state lives
in files so a context reset **resumes** a run rather than restarting it. One of its three records is
adopted — **11** ledgers exist, dated 2026-08-04 onward. The other two have never existed anywhere,
this run produced none of the three, and it wrote **76,182 B** of the same material into a directory
outside the repository. Two tests guard the contract's **prose**; none checks that a run produced a
record, so a continuous run can end with its entire durable state unreachable and every gate green.

#### Reading at guide time

`python3 -c "import pathlib;g=pathlib.Path('docs/impl-guides');art=lambda n:('-impl-guide-' in n or '-impl-report-' in n or '-verify-report-' in n);rec=lambda pat:[x.name for x in g.glob(pat) if not art(x.name)];led=rec('*-ledger-*.md');dec=rec('*-decision-register-*.md');fail=rec('*-failure-register-*.md');today=[n for n in led if '20260904' in n.split('-ledger-')[1]];print({'ledgers_all_runs':len(led),'ledgers_this_run':len(today),'decision_registers_ever':len(dec),'failure_registers_ever':len(fail),'control_lifecycle_artifacts_excluded':len([x for x in g.glob('*-failure-register-*.md')])>len(fail)})"`

`Value at emission`: `{'ledgers_all_runs': 11, 'ledgers_this_run': 0, 'decision_registers_ever': 0, 'failure_registers_ever': 0, 'control_lifecycle_artifacts_excluded': True}` — the path in this reading is `docs/impl-guides`; if `IMPL-4` moves the records, this reading moves with them and the card must say so.

#### What to do

1. In `references/continuous-mode.md`, state that the mode's terminal step **refuses to report
   completion** while any named record is absent, and that the refusal **names each missing one**
   rather than reporting a count.
2. In `review-cycle/SKILL.md`, make the same refusal reachable from the loop's own end.
3. State that an **empty** register is not an absent one: a run with no failures writes a register
   with no entries, and that is a completion, not a refusal.

#### Scope
- Files: `references/continuous-mode.md`, `review-cycle/SKILL.md`
- New files: none
- Dependencies: `IMPL-4` decides where the records live

#### Definition of Done
- [ ] `references/continuous-mode.md` states the terminal refusal and that it names each missing record.
- [ ] The empty-versus-absent distinction is stated in words.
- [ ] `python3 tools/skill_payload_budget.py` exits 0 and `review-cycle` stays under target.
- [ ] Mutation: remove the refusal clause; measure which tests turn red by name and record the set,
      reporting an empty set as unguarded rather than as a pass.

#### Edge cases
- A run that was never continuous owes no records; the refusal must not reach an ordinary run.
- A run interrupted before its first round has no records and no completion to report — the refusal
  is about reporting completion, never about existing.

#### Test scenarios
- **Unit:** the refusal and the empty-versus-absent sentence are both present.
- **Mutation:** refusal clause removed; measure and record.

#### Dependencies
- Blocked by: `IMPL-4` (same files, and it names the location)
- Blocks: nothing

---

### IMPL-4: A running cycle's own state gets a directory that is not the immutable-evidence one

**Source:** `docs/audits/operator-findings-20260904-1925-loop-state-lives-outside-the-repository.md#OP-02`
**Severity/Priority:** medium
**Workstream:** B — durable run state
**Wave:** 1
**Reasoning tier:** standard
**Test baseline:** `Ran 2728 tests in 384.2s across 55 modules (2 failed)` — `python3 tools/concurrent_test_run.py` with Node 22 on `PATH`, measured at `967cdedd5067c5550945951c7c55cec1700ae00f`, an ancestor of this base. The two operator-reserved red modules are out of scope.

#### Context

The records are named into `docs/impl-guides/`, which holds artifacts the immutability guard forbids
rewriting. A ledger, a decision register and a failure register are the opposite: live, appended
during a run, superseded by the next. `docs/` has **5** subdirectories and none is named for a
running cycle's state, so a file meant to grow sits beside files meant never to change.

#### Reading at guide time

`python3 -c "import pathlib,re;ds=sorted(p.name for p in pathlib.Path('docs').iterdir() if p.is_dir());loop=[d for d in ds if re.search(r'loop|cycle|run-state|incident',d,re.I)];print({'docs_subdirectories':len(ds),'named_for_live_loop_state':len(loop),'control_subdirectories_exist':len(ds)>0})"`

`Value at emission`: `{'docs_subdirectories': 5, 'named_for_live_loop_state': 0, 'control_subdirectories_exist': True}`

#### What to do

1. Create `docs/cycle-state/` and name it in `references/continuous-mode.md` `## Durable run state`
   as where the ledger, the decision register and the failure register live.
2. Keep everything else about the records: minute stamps, one file per record, append-only, the
   `{cycle plan stem}-{record}-YYYYMMDD-HHMM.md` shape. Only the directory changes.
3. State in one sentence why the directory exists — live state versus immutable evidence — so the
   distinction is visible from the path.
4. **Do not move the 11 existing ledgers.** They are committed artifacts of finished runs; a
   retroactive move rewrites history for no gain. Say that the new directory applies to runs from
   here on.
5. Add `docs/cycle-state/README.md` naming the three records and the rule, so the directory is not
   empty and explains itself.

#### Scope
- Files: `references/continuous-mode.md`
- New files: `docs/cycle-state/README.md`
- Dependencies: none; `IMPL-3` depends on this

#### Definition of Done
- [ ] The reading returns `named_for_live_loop_state` of at least 1 with its control `True`.
- [ ] `references/continuous-mode.md` names `docs/cycle-state/` and keeps the minute-stamp rule.
- [ ] The eleven existing ledgers are unmoved — show it with a count before and after.
- [ ] `python3 references/finding_guard.py check --root . --base HEAD` exits 0.
- [ ] Mutation: rename the directory in the contract without moving it on disk; measure which tests
      turn red by name and record the set, reporting an empty set as unguarded.

#### Edge cases
- A new empty directory is invisible to Git; the `README.md` is what makes it exist.
- `docs/cycle-state/` must not become a second lifecycle store — it holds live run state and no
  finding identity. Say so in the README.

#### Test scenarios
- **Unit:** the directory exists, is named in the contract, and the README names the three records.
- **Mutation:** contract renamed away from the directory; measure and record.

#### Dependencies
- Blocked by: nothing
- Blocks: `IMPL-3`

---

### IMPL-5: A delegated runtime executes cards and authors neither the plan nor its verification

**Source:** `docs/audits/operator-findings-20260904-1952-delegation-has-no-role-split.md#OP-01`
**Severity/Priority:** high
**Workstream:** C — delegation roles
**Wave:** 1
**Reasoning tier:** standard
**Test baseline:** `Ran 2728 tests in 384.2s across 55 modules (2 failed)` — `python3 tools/concurrent_test_run.py` with Node 22 on `PATH`, measured at `967cdedd5067c5550945951c7c55cec1700ae00f`, an ancestor of this base. The two operator-reserved red modules are out of scope.

#### Context

The string `delegat` appears **0** times in `start-impl/SKILL.md` and **0** times in
`impl-guide/SKILL.md`. `references/runtime-execution.md` `## Delegated execution` binds what a
delegated runtime **returns** — a claim set to re-measure — and says nothing about which part of the
cycle it may be handed. On 2026-09-04 an orchestrator wrote a launch giving an external runtime the
guide, the implementation and the report together; the operator stopped it and nothing in the
toolkit would have.

The separation already exists for launched sub-agents, where the worker protocol makes the
orchestrator's integrated run the verdict of record and an agent's own green run never one. This
card extends the same idea to a delegated external runtime.

#### Reading at guide time

`python3 -c "import pathlib,re;si=pathlib.Path('start-impl/SKILL.md').read_text();ig=pathlib.Path('impl-guide/SKILL.md').read_text();rt=pathlib.Path('references/runtime-execution.md').read_text();pat=re.compile(r'delegat',re.I);print({'start_impl_names_a_delegated_executor':len(pat.findall(si)),'impl_guide_names_a_delegated_executor':len(pat.findall(ig)),'control_delegation_is_named_in_the_runtime_reference':len(pat.findall(rt))>0})"`

`Value at emission`: `{'start_impl_names_a_delegated_executor': 0, 'impl_guide_names_a_delegated_executor': 0, 'control_delegation_is_named_in_the_runtime_reference': True}`

#### What to do

1. In `start-impl/SKILL.md`, state that a delegated runtime **executes cards** and does not author
   the guide it executes, and does not verify its own work; the orchestrating session authors the
   plan and an independent verification follows.
2. In `impl-guide/SKILL.md`, state that a guide is authored by the orchestrating session.
3. State that an implementation report recording delegated cards **names the runtime that executed
   them**, so a reader sees the split rather than inferring it.
4. Do not make this a rule against delegation, and do not touch the sandbox pinning — say so
   explicitly, because the nearest wrong reading is "delegation is unsafe".

#### Scope
- Files: `start-impl/SKILL.md`, `impl-guide/SKILL.md`
- New files: none
- Dependencies: `IMPL-1` and `IMPL-2` write `impl-verify/SKILL.md`, a different file

#### Definition of Done
- [ ] The reading returns both counts at 1 or more, control still `True`.
- [ ] Both skills stay under the payload target; `python3 tools/skill_payload_budget.py` exits 0.
- [ ] The text says delegation remains permitted and the sandbox pinning is unchanged.
- [ ] Mutation: delete the role sentence from `start-impl/SKILL.md`; measure which tests turn red by
      name and record the set, reporting an empty set as unguarded rather than as a pass.

#### Edge cases
- A delegated runtime asked a **question** authors nothing; the rule is about producing artifacts.
- The orchestrator may implement a card itself — that is not delegation, and it costs the protected
  admission its writer evidence, which four verifications of this same day were blocked on. Mention
  the cost; do not forbid it.

#### Test scenarios
- **Unit:** both skills name a delegated executor and its role.
- **Mutation:** role sentence removed from one skill; measure and record.

#### Dependencies
- Blocked by: nothing
- Blocks: nothing

---

## Execution plan

Resolve runtime and workspace mode per `references/runtime-execution.md`. Composed by file
ownership: `IMPL-1`, `IMPL-2` and `IMPL-5` write the two delivery skills; `IMPL-3` and
`IMPL-4` write the continuous-mode contract and its directory. The two sets are disjoint.

**This guide is executed by a delegated runtime and verified by the orchestrating session that wrote
it**, which is `IMPL-5`'s own rule applied to itself.

### Guide execution wave 1 (parallel)
- **Agent 1 — Workstream A+C: cost rules and delegation roles** — IMPL-1, IMPL-2, IMPL-5 — files: `impl-verify/SKILL.md`, `start-impl/SKILL.md`, `impl-guide/SKILL.md` — complexity: M — reasoning: standard
- **Agent 2 — Workstream B: durable run state** — IMPL-4, IMPL-3 — files: `references/continuous-mode.md`, `review-cycle/SKILL.md`, `docs/cycle-state/README.md` — complexity: M — reasoning: standard

`IMPL-4` runs before `IMPL-3` inside Agent 2 because it creates the directory `IMPL-3`'s refusal
names — the same-agent packing relation, not a wave boundary.

| Guide execution wave | Agents | Cards | Complexity | Reasoning | Start profile | Dependencies | Target repository | Fast lane | Wave lane | Full lane |
|-------|--------|-------|------------|-----------|---------------|---------------|--------------------|-----------|-----------|-----------|
| 1 | 2 | 5 | M | standard, standard | default | none | `/Users/botmateusz/workspaces/claude/claude-skills` | `full — references/gate-depth.md admits no gate point below full` | `full — references/gate-depth.md admits no gate point below full` | `python3 tools/concurrent_test_run.py` |

The three lane cells are the target repository's own declaration, read rather than invented:
`references/gate-depth.md` `## Admission and demotion` records that the seeded-defect recall
comparison "has been run once for this repository, and no gate point earned a depth below `full`",
so both shallow lanes fall back to `full` with that reason.

## Handoff
- Source: `docs/audits/operator-findings-20260904-1913-verifiers-have-no-cost-rule.md`, `docs/audits/operator-findings-20260904-1925-loop-state-lives-outside-the-repository.md`, `docs/audits/operator-findings-20260904-1952-delegation-has-no-role-split.md`
- Scope: `docs/audits/operator-findings-20260904-1913-verifiers-have-no-cost-rule.md#OP-01`, `docs/audits/operator-findings-20260904-1913-verifiers-have-no-cost-rule.md#OP-02`, `docs/audits/operator-findings-20260904-1925-loop-state-lives-outside-the-repository.md#OP-01`, `docs/audits/operator-findings-20260904-1925-loop-state-lives-outside-the-repository.md#OP-02`, `docs/audits/operator-findings-20260904-1952-delegation-has-no-role-split.md#OP-01`
- State: `planned`
- Evidence: `8c43bdc` — all five source readings re-run verbatim at that commit return their emission values, every negative control passing.
- Next: `/start-impl docs/impl-guides/merged-operator-findings-20260904-1913-1952-impl-guide-20260904-1955.md`
