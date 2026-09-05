*plumbrule v12.0.1*

# Implementation guide — the delegated launch resolves its pair from the contract's own table, a wave launches N agents, a child thread is evidence or is refused, and the commit path carries its own capture

**Toolkit version:** 12.0.1
**Source:** `docs/audits/operator-findings-20260905-1922-delegation-routing-and-admission-coverage.md`
**Generated:** 2026-09-05 19:30:00 CEST
**Severity filter:** medium
**Start profile:** default
**Goal doc:** `docs/impl-guides/operator-findings-20260904-2115-session-close-impl-guide-20260904-2155-goal.md`
**First guide:** `docs/impl-guides/operator-findings-20260904-2115-session-close-impl-guide-20260904-2155.md`
**Parent cycle:** `docs/impl-guides/review-cycle-delivery-20260904-2130.md`
**Target:** /Users/botmateusz/workspaces/claude/claude-skills
**Base commit:** `b1059de`

## Why this guide, and what round 4 already proved

Round 4 of the parent cycle landed the mechanisms a real round needs — the two-commit shape, generated
receipts, the daemon-hosted delegated thread, the re-recorded context budget — and its verification
was admitted and read for the first time in the cycle. Two things it did not repair are this guide's
subject. First, every delegated launch of rounds 2–4 pinned `gpt-6-astra` at `xhigh` for every `high`
card while `references/runtime-execution.md` `## Advisory calibration` routed `high` to Sol at its
strongest accepted effort and the account's live `model/list` exposed seven models; waves 4–5 launched
Sol/`ultra` by an orchestrator decision (`D-09`), not by any tool, and nothing in the toolkit could
have told the difference. Second, round 4's first verification was refused before admission because
the tool that committed the implementation report left that commit without the writer evidence the
contract demands (`F-19`), and every later commit needed the same manual capture. The operator asked
for both in their own words — model and effort chosen per card, agents given to Codex, and "that
blocked" not recurring — and `add-to-cycle` admitted them at the round-4 boundary.

The guide keeps the shape round 4 proved: code first, prose atomically with the readers that pin it,
the context-budget re-record as the integration writer's last write. It adds one rule round 4 paid
for four times: **grep the readers before amending anything a writer pinned** (`F-15`, `F-17`, the
`I5b`→`I5c` pair) — a reader that pins a recipe, a bold span or a field set byte-for-byte turns red on
a semantically correct edit, and the whole-tree is the only place that shows it.

## Triage notes (Step 1)

Five findings clear the `medium` filter; every one becomes a card. No rejection and no `landed` row
is proposed: nothing here was done as a direct commit, and nothing is judged not worth doing.

### Recurrence (Step 1.7) — attempted cycles per subject, from the lineage

- **Delegated launch coordinates (OP-01).** Round 3, `docs/impl-guides/operator-findings-20260905-1040-delegated-launch-impl-guide-20260905-1040.md#IMPL-2`: changed `.claude/settings.json`, `tools/launch_preconditions.py`, `references/runtime-execution.md`; recorded `implemented`, verification `pre-admission-blocked-v1`, card `not checked`; `…-1040.md#OP-02` still open. **Attempted, did not land** (blocked by a defect of the toolkit, cost paid) — 1. Round 4, `…-1330.md#IMPL-3` (the same launch subject, resolving the binary): `verified`; `…-1225.md#OP-04` stays open only through `IMPL-4`'s `partial`. A converged card, not a failed attempt — 0. **attempted = 1**; the gate does not fire.
- **Wave composition / parallel delegated agents (OP-02).** `docs/audits/operator-findings-20260902-2132-wave-composition.md#OP-01`, `#OP-02` are open with no guide; no cycle carded launching N delegated agents concurrently. **attempted = 0.**
- **Child-thread provenance (OP-03).** Never carded; the `multi_agent` feature was first read on 2026-09-05. **attempted = 0.**
- **Writer evidence for the round's own commits (OP-04, OP-05).** Round 2, `docs/impl-guides/operator-findings-20260904-2255-writer-evidence-impl-guide-20260904-2300.md#IMPL-1`, `#IMPL-2`: changed `tools/worker_terminal_record.py`, `tools/protected_runtime_record.py`, `start-impl/SKILL.md`, `impl-verify/SKILL.md`; `implemented`, verification blocked, cards `not checked`; `…-2255.md#OP-01`, `#OP-02` still open. **Attempted, did not land** — 1. Round 4, `…-1330.md#IMPL-1`, `#IMPL-6`: `verified`, and they closed `…-1225.md#OP-03`, `…-1855.md#IV-03`, `…-1901.md#IV-04`, `…-1900.md#IV-09` — a converged cycle; `F-19` is the wider subject growing a fresh finding after it closed — 0. **attempted = 1**; the gate does not fire.

### Paperwork spinning (Step 1.8)

Round 4 changed tools, tests and product files for every subject above (thirteen commits, eight of
them code); round 3 changed `tools/launch_preconditions.py` and its tests. No two consecutive cycles
of this lineage changed only lineage artifacts. The gate does not fire.

### Two hazards for the writers

1. **Pinned text.** `tests/test_lightweight_contract.py` pins the delegated grants' model token
   literally (`tokens[4:6] == ["--model", "gpt-6-astra"]`) and plants counter-examples with another
   model; `tests/test_runtime_execution_contract.py` pins contract sentences as exact fragments; the
   report-content module pins template field sets. A card that changes what these pin moves the
   reader in the same commit, or the whole-tree turns red and the integrator pays a second commit.
2. **The context budget.** `start-impl/SKILL.md`, `impl-verify/SKILL.md` and
   `references/runtime-execution.md` are mandatory-path files. Their byte deltas are the integration
   writer's to re-record with `python3 <resolved-toolkit>/tools/context_budget_rerecord.py apply`
   after the wave's `W` lands, never a writer's to type; `check` is red between `apply` and the commit
   that carries it, by design.

---

### IMPL-1: One resolver turns a card's tier into the pair the contract's table names, and the launch cannot disagree with it silently

**Source:** docs/audits/operator-findings-20260905-1922-delegation-routing-and-admission-coverage.md#OP-01
**Severity/Priority:** critical
**Workstream:** A — routing
**Wave:** 1
**Reasoning tier:** high
**Gate reader:** `tests/test_lightweight_contract.py`
**Test baseline:** `Ran 2855 tests in 626.9s across 58 modules (2 failed)`, `python3 tools/concurrent_test_run.py`, measured at `2e0a7aa473e23409431d5900fa638e36b665e9d0`

#### Context

`references/runtime-execution.md` `## Advisory calibration` is the one deliberate model-name
exception of the toolkit: `high` → Sol at its strongest accepted effort, `standard` → Luna → Terra
(default → promoted), `economy` → Luna; its `### Delegated Codex CLI calibration (measured
2026-09-05)` subsection now states the seven-model catalogue and defers to that table (round 4's
`IMPL-6`). Nothing executes it. `tools/tier_honouring.py` has `TIER_WORDS` and compares a declaration
with a launch record; `tools/launch_preconditions.py` `codex_preflight` validates whatever pair it is
handed against the catalogue; `tools/round_evidence.py` `declare` records the executed pair as
`declared_model`/`declared_effort` with no `resolution_reason`. So a hand-resolved pair agrees with
itself: rounds 2–4 launched `gpt-6-astra`/`xhigh` for `high` and every `tier_honouring` row read
`agree`. `.claude/settings.json` carries four delegated grants, all pinning `--model gpt-6-astra`, so
the routed models have no grant, and `tests/test_lightweight_contract.py` pins that literal.

#### Reading at guide time

`python3 -c "import json,pathlib,re;r=pathlib.Path('references/runtime-execution.md').read_text();t=pathlib.Path('tools/tier_honouring.py').read_text()+pathlib.Path('tools/launch_preconditions.py').read_text();a=json.loads(pathlib.Path('.claude/settings.json').read_text())['permissions']['allow'];g=[x for x in a if 'codex' in x and '--model' in x];print({'tools_resolve_a_tier_to_a_pair':any(('def resolve_'+n) in t for n in ('codex_pair','pair','tier')),'advisory_table_routes_high_to_sol':bool(re.search(r'.high. .[^\n]*Sol',r)),'distinct_models_pinned_by_grants':sorted({re.search(r'--model (\S+)',x).group(1) for x in g}),'control_grants_exist':len(a)>0})"` — run from the repository root.

Value at emission: `{'tools_resolve_a_tier_to_a_pair': False, 'advisory_table_routes_high_to_sol': True, 'distinct_models_pinned_by_grants': ['gpt-6-astra'], 'control_grants_exist': True}`

#### What to do

1. **`tools/launch_preconditions.py`: `resolve_codex_pair(tier, profile, catalogue)`.** Read the
   advisory table's GPT-5.6 column from `references/runtime-execution.md` by structure — the table
   rows under `## Advisory calibration`, the Codex column, the `default → promoted` arrows — and map
   Sol/Luna/Terra to the catalogue's `gpt-5.6-*` entries; "strongest accepted effort" is the last
   entry of that model's `supportedReasoningEfforts` in the catalogue handed in, never a literal.
   Return one `(model, effort)` pair or refuse by name (`DELEGATED_PAIR_UNRESOLVED`) when the table
   names a model the catalogue lacks. Keep `codex_preflight` as the validator of the resolved pair.
2. **A reader that pins the resolver to the table.** In `tests/test_launch_preconditions.py`, derive
   the expected pair for each tier from the table text and the seven-model fixture catalogue and
   assert the resolver returns it; mutate one table cell in a copy and assert the resolver moves with
   it — the table is the source, the resolver its reader, and the test refuses a second table.
3. **`declare` compares.** `tools/round_evidence.py` `declare` resolves the agent's assigned tier
   through the resolver and records `resolution_reason` as one of two exact shapes: `resolved: <pair>
   from <tier>/<profile>` when the executed pair equals the resolved one, or `degraded: <reason>` when
   the launch carries an explicit `--degradation-reason`; an executed pair that differs from the
   resolved one with no reason refuses the declaration by name (`DELEGATED_PAIR_DISAGREES`). Thread
   the optional reason through `tools/codex` and `tools/codex_thread.py` argv unchanged.
4. **Grants.** In `.claude/settings.json`, one exact grant per routed model and route: `gpt-5.6-sol`,
   `gpt-5.6-luna`, `gpt-5.6-terra` beside `gpt-6-astra`, for both `tools/codex exec` and
   `python3 tools/codex_thread.py`, each pinning its sandbox as today. Never a wildcard model.
5. **The grant readers move with the grants.** `tests/test_lightweight_contract.py`: the delegated
   grant tests derive the admitted model set from the resolver's table reading (the four names) and
   assert every grant pins one of them; the planted counter-example uses a model outside that set.
   The negative case — a grant with a wildcard model, a grant omitting the sandbox — stays refused.

#### Scope
- Files: `tools/launch_preconditions.py`, `tools/round_evidence.py`, `tools/codex`, `tools/codex_thread.py`, `.claude/settings.json`, `tests/test_launch_preconditions.py`, `tests/test_round_evidence.py`, `tests/test_lightweight_contract.py`
- New files: none
- Dependencies: none

#### Definition of Done
- [ ] `resolve_codex_pair('high', 'default', <seven-model catalogue>)` returns `('gpt-5.6-sol', 'ultra')`, `('standard', 'default')` returns `('gpt-5.6-luna', 'max')`, `('standard', 'promoted')` returns `('gpt-5.6-terra', 'ultra')`, `('economy', 'default')` returns `('gpt-5.6-luna', 'max')`, each asserted by a test over a fixture catalogue whose efforts are read, not typed
- [ ] A test mutates one advisory-table cell in a copy of the contract and asserts the resolver's answer moves; a test asserts a table model absent from the catalogue refuses as `DELEGATED_PAIR_UNRESOLVED`
- [ ] `declare` writes `resolution_reason` in one of the two exact shapes; a launch whose executed pair differs from the resolved one and carries no `--degradation-reason` refuses as `DELEGATED_PAIR_DISAGREES` — three tests, one per branch
- [ ] `.claude/settings.json` carries exactly eight delegated grants (four models × two routes), every one pinning a model from the table set and a sandbox; the card's own reading returns `distinct_models_pinned_by_grants` of length 4 and `tools_resolve_a_tier_to_a_pair: True` with the control unchanged
- [ ] `python3 -m unittest tests.test_launch_preconditions tests.test_round_evidence tests.test_lightweight_contract tests.test_tier_honouring` exits 0
- [ ] `python3 -m ruff format --check .`, `python3 -m ruff check .` and `python3 -m mypy` exit 0
- [ ] Existing tests pass
- [ ] New tests cover the change
- [ ] Linting / CI passes

#### Edge cases
- A model the table names and the catalogue lacks refuses by name; it never falls back to the catalogue default.
- "Strongest accepted effort" is read from the catalogue entry at launch time, so a catalogue that drops `ultra` for Sol resolves to `max` without any code change — asserted by a fixture with a shortened effort list.
- A declaration whose executed pair matches the resolved one carries no `degraded:` text; a degraded launch records the reason verbatim and `tier_honouring` still reads `agree` on the executed pair, because the degradation is recorded, not hidden.
- A wildcard grant (`--model *`) is refused by the grant reader exactly as a missing sandbox is.

#### Test scenarios
- **Unit:** the resolver over the seven-model fixture returns the four pairs above; over a fixture without `gpt-5.6-sol` it raises `DELEGATED_PAIR_UNRESOLVED` naming Sol.
- **Unit:** `declare` with executed `gpt-6-astra`/`xhigh` for tier `high` and no reason refuses `DELEGATED_PAIR_DISAGREES`; with `--degradation-reason "grant absent for sol"` it records `degraded: grant absent for sol`.
- **Integration:** the grant readers accept the eight live grants and refuse a planted `--model another-model` grant.

#### Dependencies
- Blocked by: none
- Blocks: IMPL-2, IMPL-3

---

### IMPL-2: A guide execution wave launches its N agents concurrently, and the collection admits N+1 writers

**Source:** docs/audits/operator-findings-20260905-1922-delegation-routing-and-admission-coverage.md#OP-02
**Severity/Priority:** high
**Workstream:** B — the wave launcher and its contract
**Wave:** 3
**Reasoning tier:** high
**Gate reader:** `tests/test_runtime_execution_contract.py`
**Test baseline:** `Ran 2855 tests in 626.9s across 58 modules (2 failed)`, `python3 tools/concurrent_test_run.py`, measured at `2e0a7aa473e23409431d5900fa638e36b665e9d0`

#### Context

`tools/round_evidence.py collect` takes `--capture` repeatedly and the wave gate reads N receipts,
so the evidence side admits N writers today. The launch side does not: `tools/codex_thread.py` starts
one thread, round 4's launcher ran one agent per wave, and neither `start-impl/SKILL.md` nor
`references/runtime-execution.md` says how a wave's N agents are launched together — N pairs, N
worktrees, N launch contexts — and collected as N+1 captures. The guide-side plan already carries the
per-agent lines a wave needs.

#### Reading at guide time

`python3 -c "import pathlib,re;s=pathlib.Path('start-impl/SKILL.md').read_text();r=pathlib.Path('references/runtime-execution.md').read_text();t=pathlib.Path('tools/round_evidence.py').read_text();print({'start_impl_names_one_thread_or_worktree_per_agent':any(re.search(r'one (delegated )?'+w+' per agent',s) for w in ('thread','launch','worktree','workspace')),'contract_names_parallel_delegated_agents':bool(re.search(r'parallel[^\n]{0,120}delegated',r) or re.search(r'delegated[^\n]{0,120}parallel',r)),'collect_accepts_many_captures':bool(re.search(r'--capture.{0,40}append',t)),'control_start_impl_read':len(s)>0})"` — run from the repository root.

Value at emission: `{'start_impl_names_one_thread_or_worktree_per_agent': False, 'contract_names_parallel_delegated_agents': False, 'collect_accepts_many_captures': True, 'control_start_impl_read': True}`

#### What to do

1. **`tools/codex_wave.py`.** One invocation launches every agent of one wave: it takes the guide,
   the wave number and the base commit, reads the wave's agent lines from the guide's execution plan
   (the same reader `tools/tier_honouring.py` uses), cuts one detached worktree per agent at the
   base, writes one launch context per agent (`calls`, `output`, `record` per agent), resolves each
   agent's pair through `IMPL-1`'s resolver against a catalogue it reads live once, preflights, and
   starts every daemon thread through `tools/codex_thread.py`'s `AppServer` before awaiting any.
   Each thread's `turn/completed` and rollout path land in that agent's record; a thread that ends
   without completion is that agent's `blocked`, never the wave's. No commit, no capture — the
   orchestrator captures and collects, as today.
2. **The contract sentence and the skill sentence.** `references/runtime-execution.md` `##
   Delegated execution` gains the rule that one wave's delegated agents launch concurrently, one
   thread and one worktree per agent, each with its own launch context, and are collected as N+1
   captures; `start-impl/SKILL.md` Step 6 names the launcher and the sentence. Pin both with a reader
   constant in `tests/test_runtime_execution_contract.py` in the style of
   `delegated_execution_defects`.
3. **A two-agent test.** Against the fake app-server of `tests/test_codex_thread.py`, launch a wave
   of two agents from a fixture guide and assert two threads started before either completed, two
   records exist, and the declaration carries two agents with their own pairs.

#### Scope
- Files: `start-impl/SKILL.md`, `references/runtime-execution.md`, `tests/test_runtime_execution_contract.py`
- New files: `tools/codex_wave.py`, `tests/test_codex_wave.py`
- Dependencies: none

#### Definition of Done
- [ ] `python3 tools/codex_wave.py --guide <guide> --wave N --base <sha>` launches every agent line of wave N concurrently and writes one record and one launch context per agent; a two-agent fake-server test asserts both `thread/start` calls precede either `turn/completed`
- [ ] The card's own reading returns `start_impl_names_one_thread_or_worktree_per_agent: True` and `contract_names_parallel_delegated_agents: True`, `collect_accepts_many_captures` unchanged
- [ ] `delegated_execution_defects(references/runtime-execution.md)` still returns `[]`, and a new reader returns a defect naming the file when the concurrency sentence is removed from either file
- [ ] `python3 -m unittest tests.test_codex_wave tests.test_codex_thread tests.test_runtime_execution_contract tests.test_lightweight_contract` exits 0
- [ ] `python3 tools/skill_payload_budget.py` exits 0
- [ ] Existing tests pass
- [ ] New tests cover the change
- [ ] Linting / CI passes

#### Edge cases
- A wave with one agent launches exactly as today's single thread; the launcher's two-agent path is the only new behaviour.
- One agent's thread ending without `turn/completed` leaves the other agents' records intact and marks only that agent `blocked` — asserted by a fake server that withholds one completion.
- The launcher never commits and never captures; a test asserts `git status` in the primary checkout is unchanged after a two-agent launch.
- Fixture tests create their temporary roots with `tempfile.TemporaryDirectory()` under the default temp root, never a hard-coded `/tmp`, so the managed probe sandbox can run them (the class of `…-verify-report-20260905-1840.md#IV-02`).

#### Test scenarios
- **Unit:** the agent-line reader over a fixture guide with two agents in wave 1 yields two `(agent, cards, tier)` tuples; over a wave with none it refuses by name.
- **Integration:** the two-agent launch against the fake server produces two rollout paths, two records and a declaration with two agents whose pairs differ when their tiers differ.

#### Dependencies
- Blocked by: IMPL-1, IMPL-3
- Blocks: nothing

---

### IMPL-3: A child thread's bytes carry a writer row, or the launch that could spawn it is refused

**Source:** docs/audits/operator-findings-20260905-1922-delegation-routing-and-admission-coverage.md#OP-03
**Source:** docs/impl-guides/operator-findings-20260905-1225-convergence-provenance-impl-guide-20260905-1330-verify-report-20260905-1840.md#IV-02
**Severity/Priority:** medium
**Workstream:** C — child-thread provenance
**Wave:** 2
**Reasoning tier:** high
**Test baseline:** `Ran 2855 tests in 626.9s across 58 modules (2 failed)`, `python3 tools/concurrent_test_run.py`, measured at `2e0a7aa473e23409431d5900fa638e36b665e9d0`

#### Context

Codex's `multi_agent` feature lets a root thread spawn children with their own `model` and
`reasoning` (`multi_agent_v1__spawn_agent`, `wait_agent`, `list_agents`); `references/runtime-execution.md:458`
documents it for the orchestrator. The daemon lists children under their own source kinds
(`subAgent`, `subAgentReview`, `subAgentCompact`, `subAgentThreadSpawn`, `subAgentOther`), and a
thread row carries `parentThreadId`. `tools/protected_runtime_record.py`'s codex adapter reads only
the root rollout, so a child's bytes would reach the tree with provenance nothing can read. Round 4
launched with the feature off by default and never observed a child; the operator asked for agents
with their own models, so the boundary must be decided, not left implicit. Separately,
`tests/test_codex_thread.py:215` hard-codes `dir="/tmp"` for its fixture root, which the managed
probe sandbox denies (`IV-02`), so the module cannot be falsifiability-sampled through the mandated
route.

#### Reading at guide time

`python3 -c "import pathlib,re;p=pathlib.Path('tools/protected_runtime_record.py').read_text();r=pathlib.Path('references/runtime-execution.md').read_text();print({'adapter_reads_child_threads':any(k in p for k in ('subAgent','spawn_agent','parentThreadId')),'contract_documents_spawn_agent':'spawn_agent' in r,'contract_binds_child_evidence':any(re.search(r'child[^\n]{0,100}'+w,r) for w in ('rollout','evidence','record')),'control_adapter_read':len(p)>0})"` — run from the repository root.

Value at emission: `{'adapter_reads_child_threads': False, 'contract_documents_spawn_agent': True, 'contract_binds_child_evidence': False, 'control_adapter_read': True}`

For the additional source, `…-1840.md#IV-02`'s reading is the probe route itself: the module's fixture root under `/tmp` is refused as `temp-root-contained:` by the managed probe sandbox; value at emission: 7 probes refused.

#### What to do

1. **Observe first, then bind or refuse.** Start one child from a delegated read-only root against
   the live daemon with `--enable multi_agent` (a one-line prompt asking the root to spawn one child
   that replies "ok"), then read `thread/read` on the child and `thread/list` filtered to the
   `subAgent*` kinds. Record what the child row carries (`parentThreadId`, `sourceKind`, `path`).
   That observation decides the branch; write it into the implementation report.
2. **Bind (when the child row names its parent).** The codex adapter reads child rollouts reachable
   from the root — `thread/list` over the `subAgent*` kinds filtered by `parentThreadId` = root, or the
   root rollout's own spawn events — and emits one writer row per child beside the root's, each with
   its own `accepted_model`/`accepted_effort`; `tools/codex_thread.py` records the children's thread
   ids and rollout paths in its result so `capture --record` can reach them.
3. **Refuse (when it does not).** `tools/codex` and `tools/codex_thread.py` refuse a launch argv that
   enables `multi_agent` by name (`DELEGATED_CHILDREN_UNREADABLE`), and admission
   (`tools/protected_runtime_record.py`) refuses a root whose rollout carries spawn events, so no
   child can write bytes nobody attributes. Both branches carry the same tests; only the observed
   branch is wired live.
4. **`IV-02`.** `tests/test_codex_thread.py` creates its fixture root with
   `tempfile.TemporaryDirectory()` under the default temp root; the Unix-socket path length stays
   under the platform limit (use a short prefix and assert the length).

#### Scope
- Files: `tools/protected_runtime_record.py`, `tools/codex_thread.py`, `tools/codex`, `tools/launch_preconditions.py`, `tests/test_protected_runtime_record.py`, `tests/test_codex_thread.py`, `tests/test_launch_preconditions.py`
- New files: none
- Dependencies: none

#### Definition of Done
- [ ] The implementation report records the live child observation: the child's `thread/read` row (or the exact refusal) with `parentThreadId`, `sourceKind` and `path`, and names the branch it selected
- [ ] Bind branch: a fixture root rollout with two children produces three writer rows with three distinct pairs, asserted in `tests/test_protected_runtime_record.py`; refuse branch: a launch argv carrying `--enable multi_agent` refuses as `DELEGATED_CHILDREN_UNREADABLE` and a root rollout with a spawn event refuses admission by name — both sets of tests exist, the live branch's tests run against the wired code
- [ ] The card's own reading returns `adapter_reads_child_threads: True` (bind) or a refusal test named `test_a_multi_agent_launch_is_refused_by_name` passes (refuse), `contract_documents_spawn_agent` unchanged
- [ ] `tests/test_codex_thread.py` no longer names `/tmp`; `python3 <resolved-toolkit>/references/scratch_workspace.py run-probes` over one spec of that module reports no `temp-root-contained:` refusal
- [ ] `python3 -m unittest tests.test_protected_runtime_record tests.test_codex_thread tests.test_launch_preconditions` exits 0
- [ ] Existing tests pass
- [ ] New tests cover the change
- [ ] Linting / CI passes

#### Edge cases
- A child that completes after its root is still that root's writer: the adapter reads children at capture time, not at `turn/completed`, so a late child is not lost — asserted with a fixture whose child rollout ends after the root's.
- A root with no children produces exactly the rows it produces today; the bind path adds nothing to a childless run.
- The refusal names the feature and the reason, never a bare exit code.
- The socket path of the relocated fixture root is shorter than 104 bytes (macOS `sun_path`), asserted in the fixture.

#### Test scenarios
- **Unit:** the adapter over a root rollout plus two child rollouts yields three rows; over the same root without children yields one.
- **Unit:** `tools/codex` with `--enable multi_agent` in argv exits nonzero naming `DELEGATED_CHILDREN_UNREADABLE` on the refuse branch.
- **Integration:** the relocated `CodexThreadTests` fixture runs green inside a managed probe worktree.

#### Dependencies
- Blocked by: IMPL-1
- Blocks: IMPL-2

---

### IMPL-4: The dispatcher's commit carries its own writer evidence

**Source:** docs/audits/operator-findings-20260905-1922-delegation-routing-and-admission-coverage.md#OP-04
**Severity/Priority:** high
**Workstream:** D — admission coverage, code
**Wave:** 1
**Reasoning tier:** high
**Test baseline:** `Ran 2855 tests in 626.9s across 58 modules (2 failed)`, `python3 tools/concurrent_test_run.py`, measured at `2e0a7aa473e23409431d5900fa638e36b665e9d0`

#### Context

`tools/lifecycle_gate_dispatch.py --then-commit` commits exactly the gated index
(`_commit_gated_plan`) and stops. The contract round 4 landed says every commit between a writer's
base and the admitted head needs a terminal evidence writer, report and stage-table commits included.
Round 4's first verification was refused for exactly that: `admitted tree changed paths differ from
terminal writer union`, one path outside the union — the implementation report the dispatcher had
just committed (`F-19`). The orchestrator repaired it by hand, `python3 tools/round_evidence.py
capture --root . --expected-base <W> --integration-owner orchestrator:integration`, after that
commit and after every later one. A rule the toolkit enforces must be one the toolkit performs.

#### Reading at guide time

`python3 -c "import pathlib;t=pathlib.Path('tools/lifecycle_gate_dispatch.py').read_text();i=t.index('def _commit_gated_plan');body=t[i:i+3000];print({'then_commit_takes_a_capture':('round_evidence' in body) or ('capture' in body),'then_commit_exists':'--then-commit' in t,'control_dispatcher_read':len(t)>0})"` — run from the repository root.

Value at emission: `{'then_commit_takes_a_capture': False, 'then_commit_exists': True, 'control_dispatcher_read': True}`

#### What to do

1. **`--then-commit` takes the capture.** After `_commit_gated_plan` succeeds, the dispatcher runs
   `round_evidence.capture` in-process with `--integration-owner orchestrator:integration` and an
   expected base it is handed: a new required companion flag `--capture-base <full sha>` (the wave's
   `W`, or the previous admitted head) and `--capture-output <path>`. The capture's `observed_head`
   must equal the commit it just made; otherwise the dispatcher reports the commit and the failed
   capture separately and exits nonzero — the commit is real, the success is not.
2. **The capture is part of the plan's success.** `_plan_json` (or its successor) records the capture
   path and the resolved commit; a `--then-commit` invocation without `--capture-base` refuses before
   committing, in the same voice as the existing `--then-commit requires --path and --message-file`
   refusal.
3. **Readers.** `tests/test_lifecycle_gate_dispatch.py`: a test commits a staged fixture artifact
   through `--then-commit --capture-base <base>` and asserts a capture exists whose `observed_head`
   is the new commit and whose entries are exactly the committed paths; a test asserts the refusal
   without `--capture-base`; a test asserts a capture whose head differs from the commit makes the
   dispatcher exit nonzero while the commit exists.

#### Scope
- Files: `tools/lifecycle_gate_dispatch.py`, `tests/test_lifecycle_gate_dispatch.py`
- New files: none
- Dependencies: none

#### Definition of Done
- [ ] `--then-commit` without `--capture-base` refuses before committing, naming both flags; with it, a capture file exists after the commit whose `observed_head` equals `git rev-parse HEAD` and whose `produced_entries` equal the committed paths — asserted over a fixture repository
- [ ] A capture whose `observed_head` differs from the commit exits nonzero with the commit retained and the mismatch named
- [ ] The card's own reading returns `then_commit_takes_a_capture: True`, `then_commit_exists` unchanged
- [ ] `python3 -m unittest tests.test_lifecycle_gate_dispatch tests.test_round_evidence` exits 0 and the `tools/*` coverage floor still passes on the combined whole-tree dataset
- [ ] Existing tests pass
- [ ] New tests cover the change
- [ ] Linting / CI passes

#### Edge cases
- The gate's own semantics are unchanged: a refused plan commits nothing and captures nothing.
- A capture that fails after a successful commit is reported as two facts, never folded into one exit code — asserted by a test that makes `capture` refuse.
- The plain `git commit` the orchestrator still uses for cycle-state files is outside this card; `IMPL-5`'s pre-launch check is what catches a commit that bypassed the dispatcher.

#### Test scenarios
- **Unit:** the flag parser refuses `--then-commit --message-file m` without `--capture-base`.
- **Integration:** over a fixture repository with one staged Markdown artifact, `--execute --then-commit --message-file m --capture-base <HEAD> --capture-output c.json` leaves one new commit and `c.json` with `observed_head` equal to it.

#### Dependencies
- Blocked by: none
- Blocks: nothing

---

### IMPL-5: No verifier is launched before admission has been proven against HEAD

**Source:** docs/audits/operator-findings-20260905-1922-delegation-routing-and-admission-coverage.md#OP-05
**Severity/Priority:** medium
**Workstream:** B — the wave launcher and its contract
**Wave:** 3
**Reasoning tier:** high
**Gate reader:** `tests/test_lightweight_contract.py`
**Test baseline:** `Ran 2855 tests in 626.9s across 58 modules (2 failed)`, `python3 tools/concurrent_test_run.py`, measured at `2e0a7aa473e23409431d5900fa638e36b665e9d0`

#### Context

`python3 tools/round_evidence.py admitted-state --root . --collected <collection> --runtime … --native …`
derives the admissible state in a second and refuses with the exact text a verifier would later
report. Neither `start-impl/SKILL.md` nor `impl-verify/SKILL.md` requires the orchestrator to run it
against the current HEAD before launching a verifier, so round 4's first attempt spent a fresh
`claude-opus-5`/`xhigh` session (239 k tokens, 12 minutes) to read a refusal the orchestrator could
have read for free.

#### Reading at guide time

`python3 -c "import pathlib,re;v=pathlib.Path('impl-verify/SKILL.md').read_text();s=pathlib.Path('start-impl/SKILL.md').read_text();f=lambda t:bool(re.search(r'admitted-state[^.]{0,200}(before|prior to)[^.]{0,80}(launch|verifier)',t,re.I) or re.search(r'(before|prior to)[^.]{0,80}(launch|verifier)[^.]{0,200}admitted-state',t,re.I));print({'impl_verify_requires_admission_before_launch':f(v),'start_impl_requires_admission_before_launch':f(s),'control_both_read':len(v)>0 and len(s)>0})"` — run from the repository root.

Value at emission: `{'impl_verify_requires_admission_before_launch': False, 'start_impl_requires_admission_before_launch': False, 'control_both_read': True}`

#### What to do

1. One sentence, identical in both skills, placed where each names the verifier launch:
   `start-impl/SKILL.md` at the report step's hand-off to verification and `impl-verify/SKILL.md`
   `## Protected independent admission`: before any verifier is launched, the orchestrator runs
   `admitted-state` against the current HEAD with the round's collection and it must exit 0; a
   refusal is repaired (a capture to HEAD, a re-collect) before the launch, never discovered by the
   verifier. Name the command with its `<resolved-toolkit>/` prefix — the recipe sweep in
   `tests/test_lifecycle_gate_dispatch.py` refuses a bare `tools/…` path.
2. A reader in `tests/test_lightweight_contract.py` in the style of `gate_repetition_defects`: it reads
   both files and returns a defect naming the file when the sentence is absent from either.

#### Scope
- Files: `start-impl/SKILL.md`, `impl-verify/SKILL.md`, `tests/test_lightweight_contract.py`
- New files: none
- Dependencies: none

#### Definition of Done
- [ ] The card's own reading returns `impl_verify_requires_admission_before_launch: True` and `start_impl_requires_admission_before_launch: True`, control unchanged
- [ ] A reader returns `[]` on both files and a defect naming the file when the sentence is removed from either
- [ ] `InstalledToolkitRecipeSweepTests` in `tests/test_lifecycle_gate_dispatch.py` stays green — the new recipe carries `<resolved-toolkit>/`
- [ ] `python3 -m unittest tests.test_lightweight_contract tests.test_lifecycle_gate_dispatch` exits 0 and `python3 tools/skill_payload_budget.py` exits 0
- [ ] Existing tests pass
- [ ] New tests cover the change
- [ ] Linting / CI passes

#### Edge cases
- The sentence is one sentence in both files, byte-identical apart from the surrounding paragraph; the reader compares the sentence, not the paragraph.
- Both skills stay under the 43,900 B payload target after the addition — the byte delta is the integration writer's to re-record.

#### Test scenarios
- **Unit:** the reader over both files returns `[]`; over a copy of `start-impl/SKILL.md` with the sentence deleted returns one defect naming that file.

#### Dependencies
- Blocked by: none
- Blocks: nothing

---

## New Patterns This Guide Introduces

| Pattern | Created by | Location | Used by |
|---------|-----------|----------|---------|
| Tier → pair resolver read from the advisory table | IMPL-1 | `tools/launch_preconditions.py` | IMPL-1 (`declare`), IMPL-2 (`codex_wave.py`) |
| Concurrent wave launcher over the daemon client | IMPL-2 | `tools/codex_wave.py` | `start-impl` Step 6 |
| Commit-with-capture on the staged-role dispatcher | IMPL-4 | `tools/lifecycle_gate_dispatch.py` | every report, guide and decision commit |

**Note:** Cards that CREATE patterns must be implemented BEFORE cards that USE them. The execution plan below reflects this.

---

## Execution plan

Resolve runtime and workspace mode per `references/runtime-execution.md`. Compose by ownership and
dependencies first; split by tier/profile only when the launch call requires it. All waves remain
inside this guide's initial `/start-impl` attempt and do not consume `delivery_round`. That
attempt's fresh verify completes one round; a dirty exact repair starts the next one. Each agent
owns its listed files, and no agent line carries a tier range.

### Guide execution wave 1 (parallel)
- **Agent 1 — Workstream A: routing** — IMPL-1 — files: `tools/launch_preconditions.py`, `tools/round_evidence.py`, `tools/codex`, `tools/codex_thread.py`, `.claude/settings.json`, `tests/test_launch_preconditions.py`, `tests/test_round_evidence.py`, `tests/test_lightweight_contract.py` — complexity: L — reasoning: high
- **Agent 2 — Workstream D: admission coverage, code** — IMPL-4 — files: `tools/lifecycle_gate_dispatch.py`, `tests/test_lifecycle_gate_dispatch.py` — complexity: M — reasoning: high

### Guide execution wave 2 (sequential; after wave 1)
- Relation forced by: a card's test reads a file it does not own — `IMPL-3`'s `tests/test_codex_thread.py` exercises `tools/codex_thread.py` and `tools/launch_preconditions.py`, which `IMPL-1` rewrites in wave 1 (the degradation flag), so `IMPL-3` runs against their final text; dependency — `IMPL-1` blocks `IMPL-3`.
- **Agent 3 — Workstream C: child-thread provenance** — IMPL-3 — requires: Workstream A — files: `tools/protected_runtime_record.py`, `tools/codex_thread.py`, `tools/codex`, `tools/launch_preconditions.py`, `tests/test_protected_runtime_record.py`, `tests/test_codex_thread.py`, `tests/test_launch_preconditions.py` — complexity: M — reasoning: high

### Guide execution wave 3 (sequential; after wave 2)
- Relation forced by: dependency — `IMPL-2`'s launcher resolves each agent's pair through `IMPL-1`'s resolver and imports `tools/codex_thread.py`'s client, which `IMPL-3` finishes in wave 2; a card's test reads a file it does not own — `tests/test_codex_wave.py` drives that client; file ownership — `IMPL-2` and `IMPL-5` both write `start-impl/SKILL.md`, so they share one agent.
- **Agent 4 — Workstream B: the wave launcher and its contract** — IMPL-2, IMPL-5 — requires: Workstream A, Workstream C — files: `tools/codex_wave.py`, `tests/test_codex_wave.py`, `start-impl/SKILL.md`, `impl-verify/SKILL.md`, `references/runtime-execution.md`, `tests/test_runtime_execution_contract.py`, `tests/test_lightweight_contract.py` — complexity: L — reasoning: high
- Tier note: `IMPL-5` would qualify for `standard` on its own (three files, one sentence and a reader); it runs at `high` because it shares `start-impl/SKILL.md` with `IMPL-2` and therefore one agent, and a bundle resolves to one tier. Splitting it would cost a fourth wave boundary for a three-file prose card.

### Integration (after wave 3) — the integration writer
- Re-record the context budget (`python3 <resolved-toolkit>/tools/context_budget_rerecord.py apply`, then `check`), run `./install.sh`, take the whole-tree verdict, and capture each wave's `W` and `I` as round 4 did; until `IMPL-4` is executed, take the integration capture by hand after every report, stage-table and decision commit, and run `admitted-state` against HEAD before launching the verifier.

| Guide execution wave | Agents | Cards | Complexity | Reasoning | Start profile | Dependencies | Target repository | Fast lane | Wave lane | Full lane |
|-------|--------|-------|------------|-----------|---------------|---------------|--------------------|-----------|-----------|-----------|
| 1 | 2 | 2 | L | high | default | none | `/Users/botmateusz/workspaces/claude/claude-skills` | `full — references/gate-depth.md admits no gate point below full` | `full — references/gate-depth.md admits no gate point below full` | `python3 tools/concurrent_test_run.py` |
| 2 | 1 | 1 | M | high | default | wave 1 | `/Users/botmateusz/workspaces/claude/claude-skills` | `full — references/gate-depth.md admits no gate point below full` | `full — references/gate-depth.md admits no gate point below full` | `python3 tools/concurrent_test_run.py` |
| 3 | 1 | 2 | L | high | default | wave 2 | `/Users/botmateusz/workspaces/claude/claude-skills` | `full — references/gate-depth.md admits no gate point below full` | `full — references/gate-depth.md admits no gate point below full` | `python3 tools/concurrent_test_run.py` |

The three lane cells are the target repository's own declaration, read rather than invented:
`references/gate-depth.md` admits no gate point below `full` for this repository, so both shallower
lanes record `full` with that reason, and the full lane is the published runner.

## Handoff
- Source: `docs/audits/operator-findings-20260905-1922-delegation-routing-and-admission-coverage.md`
- Scope: `docs/audits/operator-findings-20260905-1922-delegation-routing-and-admission-coverage.md#OP-01`, `docs/audits/operator-findings-20260905-1922-delegation-routing-and-admission-coverage.md#OP-02`, `docs/audits/operator-findings-20260905-1922-delegation-routing-and-admission-coverage.md#OP-03`, `docs/audits/operator-findings-20260905-1922-delegation-routing-and-admission-coverage.md#OP-04`, `docs/audits/operator-findings-20260905-1922-delegation-routing-and-admission-coverage.md#OP-05`, `docs/impl-guides/operator-findings-20260905-1225-convergence-provenance-impl-guide-20260905-1330-verify-report-20260905-1840.md#IV-02`
- State: `planned`
- Evidence: `uncommitted`
- Next: `/start-impl docs/impl-guides/operator-findings-20260905-1922-delegation-routing-and-admission-coverage-impl-guide-20260905-1930.md`
