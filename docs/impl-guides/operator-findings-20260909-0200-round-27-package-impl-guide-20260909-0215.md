*plumbrule v14.0.0*

# Implementation Guide — the round-27 package

**Toolkit version:** 14.0.0
**Source:** `docs/audits/operator-findings-20260909-0200-round-27-package.md`
**Generated:** 2026-09-09 02:15:00
**Severity filter:** medium
**Start profile:** default
**Goal doc:** `docs/impl-guides/operator-findings-20260904-2115-session-close-impl-guide-20260904-2155-goal.md`
**First guide:** `docs/impl-guides/operator-findings-20260904-2115-session-close-impl-guide-20260904-2155.md`
**Parent cycle:** `docs/impl-guides/review-cycle-delivery-20260904-2130.md`

## Triage notes

Four cards, one per finding, and nothing is left uncarded: the report's floor is `medium`, every finding sits at it, and every one has a card.

**Deliberately not carded here, and named so the absence is not read as completion.** `F-75` and `F-94` are `DELIVERED` and unverified; both re-verify beside this guide rather than as cards. `D3-A`'s re-measurement of round 12's six partial cards runs on their own original guide. The round-25 verification's `IV-02` is already repaired by a direct commit and closes by a decision row rather than a card.

**Scope closure was derived, not inspected.** `F-120` recorded that round 25's plan claimed closure it had never measured. Each card's `- Files:` list here was produced by running that card's own reading and taking the files it names — `IMPL-2` owns all five live carriers and all five pinning test modules because the reading enumerates them, and `IMPL-4` owns every skill the reading counts.

**Convergence.** The artifact-root subject is at `attempted=2`: round 23's `IMPL-7` (blocked) and round 25's `IMPL-11` (partial, then repaired to implemented in round 26). Neither cycle ended with a fresh finding about the subject — round 25's `IV` rows concern the plan and the payload, not the root — so the two-attempt arm does not fire, and three attempts is the other arm. `IMPL-4` proceeds at `attempted=2`. The worker-recovery subject is at `attempted=1` (round 25's `IMPL-9`, blocked).

**Paperwork spinning.** Not triggered: rounds 25 and 26 both changed tools and tests.

### IMPL-1: round_evidence ownership

**Source:** docs/audits/operator-findings-20260909-0200-round-27-package.md#OP-01
**Severity/Priority:** medium
**Workstream:** A — round_evidence ownership
**Wave:** 1
**Reasoning tier:** high
**Gate reader:** tests/test_round_evidence.py
**Test baseline:** `Ran 3426 tests in 277.2s across 57 modules (0 failed)`, `python3 tools/concurrent_test_run.py`, measured at `802f536`

#### Context

Two rounds of delivered, green work are unverified because of this one rule. Round 26's `IMPL-11` changed a literal its own Scope owns; `tests/test_operator_intake_research_contract.py` pinned it and no card of that guide owns that module, so the repair had to be the integrator's and `collect` refused the round. Round 25 met the identical class and passed only because its pinning module happened to be another card's file. `F-122`, `D-54`, `D-55`.

#### Reading at guide time

`python3 -c "import pathlib;t=pathlib.Path('tools/round_evidence.py').read_text();print({'refusal_exists':'changed outside guide ownership' in t,'integration_owner_has_its_own_branch':'integration_repair' in t})"` — an exact structural reading over this card's own scoped files

Value at emission: ``{'refusal_exists': True, 'integration_owner_has_its_own_branch': False}``

#### What to do

1. ADD a distinct branch for the **integration owner**: a path no card of the guide owns is admitted when the round record states the repair and its reason, and refused otherwise.
2. Do NOT relax the writer rule. A writer changing a path outside its own card's Scope must still be refused with the same message — that rule caught a real defect in round 24 and must keep catching it.
3. The refusal message keeps naming the owner and the exact paths. Decide how the round record states the reason and say why the form you chose cannot be satisfied by silence.

#### Scope

- Files: `tools/round_evidence.py`, `tests/test_round_evidence.py`
- Dependencies: none

#### Definition of Done

- [ ] The reading shows the integration branch exists
- [ ] An integration-owner change to an unowned path is admitted when the reason is stated and refused when it is not, both demonstrated
- [ ] A writer changing an unowned path is still refused, demonstrated
- [ ] Existing tests pass; new tests cover all three directions

#### Edge cases

- An integration owner changing a path that a card DOES own is unaffected
- The relaxation must not admit a writer by relabelling it

#### Test scenarios

- **Unit:** the three directions above on a synthetic collection
- **Integration:** round 26's retained captures collect to exit 0 once the reason is stated

#### Dependencies

- Blocked by: none
- Blocks: wave 2

---

### IMPL-2: worker recovery clause

**Source:** docs/audits/operator-findings-20260909-0200-round-27-package.md#OP-02
**Severity/Priority:** medium
**Workstream:** B — worker recovery clause
**Wave:** 1
**Reasoning tier:** high
**Gate reader:** tests/test_goal_loop_contract.py, tests/test_runtime_execution_contract.py
**Test baseline:** `Ran 3426 tests in 277.2s across 57 modules (0 failed)`, `python3 tools/concurrent_test_run.py`, measured at `802f536`

#### Context

`F-107` measured that `git merge --ff-only` writes `ORIG_HEAD` under the primary checkout's Git administration and fails `Operation not permitted` under `--sandbox workspace-write`, the runtime this cycle made the default. Round 25's `IMPL-9` was carded against one carrier, and its writer correctly refused rather than widening — `IV-01`, `F-119`, `F-120`. **This card's Scope names every live carrier and every pinning test module**, derived by running the reading rather than by reading the cards.

#### Reading at guide time

`python3 -c "import pathlib,subprocess;fs=subprocess.run(['git','ls-files'],capture_output=True,text=True).stdout.split();rd=lambda f:pathlib.Path(f).read_text(errors='replace');live=[f for f in fs if (f.startswith(('references/','tools/')) or f.endswith('/SKILL.md')) and f.endswith(('.md','.py'))];print({'live_carriers':sorted(f for f in live if 'merge --ff-only' in rd(f)),'split_literal_carriers':sorted(f for f in live if 'merge --ff-only' not in rd(f) and 'RECOVERY_CONTRACT' in rd(f))})"` — an exact structural reading over this card's own scoped files

Value at emission: ``{'live_carriers': ['references/goal-loop.md', 'references/runtime-execution.md', 'references/worker-execution-protocol.md', 'tools/wave_driver.py'], 'split_literal_carriers': ['tools/context_packet.py']}``

#### What to do

1. MEASURE first, in a linked worktree under `--sandbox workspace-write`, which of `git merge --ff-only`, `git reset --hard <base>` and `git checkout --detach <base>` a delegated writer can actually run. Record each command's literal result. Do not argue it.
2. MIGRATE the clause to a command the measurement shows works, across every carrier this card owns, keeping the semantics: a clean tree behind the base moves to the base; a divergent or dirty tree stops.
3. `tools/context_packet.py` holds the clause split across a constant, which is why a search for the command misses it — it is what emits the clause into every brief, so it must move with the rest.
4. If no command works under that sandbox, make the clause a stop and say so; an unexecutable instruction is worse than an honest refusal.

#### Scope

- Files: `references/worker-execution-protocol.md`, `references/runtime-execution.md`, `references/goal-loop.md`, `tools/context_packet.py`, `tools/wave_driver.py`, `tests/test_context_packet.py`, `tests/test_goal_loop_contract.py`, `tests/test_review_cycle_phase_contract.py`, `tests/test_runtime_execution_contract.py`, `tests/test_skill_behaviour.py`
- Dependencies: none

#### Definition of Done

- [ ] The reading shows no live carrier naming the unexecutable command
- [ ] The measurement of each candidate command is recorded with its literal result
- [ ] A divergent or dirty tree still stops, demonstrated
- [ ] All five pinning test modules pass; new tests bind the clause to the measured command

#### Edge cases

- A worktree ahead of the base is divergent and must stop
- The clause must not discard a writer's uncommitted work

#### Test scenarios

- **Unit:** each carrier states the same clause and the pins agree
- **Integration:** a linked worktree behind its base recovers under the chosen command

#### Dependencies

- Blocked by: none
- Blocks: wave 2

---

### IMPL-3: impl-guide payload

**Source:** docs/audits/operator-findings-20260909-0200-round-27-package.md#OP-04
**Severity/Priority:** medium
**Workstream:** C — impl-guide payload
**Wave:** 2
**Reasoning tier:** high
**Gate reader:** tests/test_skill_behaviour.py
**Test baseline:** `Ran 3426 tests in 277.2s across 57 modules (0 failed)`, `python3 tools/concurrent_test_run.py`, measured at `802f536`

#### Context

`impl-guide/SKILL.md` is 284 B from a target that cannot be raised: the recorded rule re-derives 53,000 B against a 50,000 B hard cap with no waivers. The gate exits 0 today and stops the next growth; round 25 added two guide rules whose home is that file and round 26's repair took another 6 B. `F-121`, `IV-03`. This card runs in **wave 2**, before the skills migration, so that migration edits the slimmed file.

#### Reading at guide time

`python3 -c "import pathlib,subprocess;o=subprocess.run(['python3','tools/skill_payload_budget.py'],capture_output=True,text=True).stdout;print({'impl_guide_bytes':len(pathlib.Path('impl-guide/SKILL.md').read_bytes()),'areas_file_exists':pathlib.Path('references/impl-guide-areas-10-18.md').exists(),'headroom_warns':any(l.startswith('headroom:') for l in o.splitlines())})"` — an exact structural reading over this card's own scoped files

Value at emission: ``{'impl_guide_bytes': 47716, 'areas_file_exists': False, 'headroom_warns': True}``

#### What to do

1. MOVE contiguous checklist detail out of `impl-guide/SKILL.md` into a new on-demand `references/impl-guide-areas-10-18.md`, the shape `CLAUDE.md` already names as the answer that scales.
2. The skill must still reach every rule it moves — cite the reference where the detail used to be, and say which rules moved.
3. Do not raise the target and do not add an exemption. The headroom must come back above its 500 B floor by the file getting smaller.

#### Scope

- Files: `impl-guide/SKILL.md`, `references/impl-guide-areas-10-18.md`, `tests/test_skill_behaviour.py`
- Dependencies: wave 1

#### Definition of Done

- [ ] The reading shows headroom at or above the 500 B floor
- [ ] Every rule moved is reachable from the skill by an explicit citation
- [ ] `python3 tools/skill_payload_budget.py` exits 0 with no headroom warning
- [ ] Existing tests pass

#### Edge cases

- The context-budget family maxima move with the file and must be re-recorded by the tool, not by hand
- A moved rule that no longer has a citation is a lost rule

#### Test scenarios

- **Unit:** the payload budget's headroom line no longer warns
- **Integration:** the whole-tree suite passes with the moved detail

#### Dependencies

- Blocked by: wave 1
- Blocks: wave 3

---

### IMPL-4: artifact root migration

**Source:** docs/audits/operator-findings-20260909-0200-round-27-package.md#OP-03
**Severity/Priority:** medium
**Workstream:** D — artifact root migration
**Wave:** 3
**Reasoning tier:** high
**Gate reader:** tests/test_artifact_roots.py
**Test baseline:** `Ran 3426 tests in 277.2s across 57 modules (0 failed)`, `python3 tools/concurrent_test_run.py`, measured at `802f536`

#### Context

Round 25's `IMPL-11` delivered the boundary and moved the two skills that instruct a save. 2 of 30 skills resolve and 23 still name the legacy root literally; nothing moves an existing artifact and `migrate` refuses by name. The operator asked for backward compatibility **and** automigration; only the first half exists. This card runs in **wave 3** because `IMPL-3` restructures `impl-guide/SKILL.md` first.

#### Reading at guide time

`python3 -c "import pathlib,subprocess;s=subprocess.run(['git','ls-files','*/SKILL.md'],capture_output=True,text=True).stdout.split();rd=lambda p:pathlib.Path(p).read_text();print({'root_reference_bytes':len(pathlib.Path('references/artifact-roots.md').read_bytes()),'skills':len(s),'resolving':sum('artifact-roots' in rd(p) for p in s),'migrate_refuses':'migrate' in pathlib.Path('references/finding_guard.py').read_text()})"` — an exact structural reading over this card's own scoped files

Value at emission: ``{'root_reference_bytes': 1834, 'skills': 30, 'resolving': 2, 'migrate_refuses': True}``

#### What to do

1. MOVE every remaining skill that instructs a save onto the declared root list. `impl-guide` and `operator-brief` already resolve; leave them.
2. MAKE `migrate` work rather than refuse: an existing repository can move its artifacts from the legacy root to the new one on request, and a repository that does nothing keeps working exactly as today.
3. Backward compatibility is the constraint, not a goal — demonstrate a legacy-root repository, a new-root repository and a repository with both.

#### Scope

- Files: `references/artifact-roots.md`, `references/finding_guard.py`, `tests/test_artifact_roots.py`, `extended-code-review/SKILL.md`, `redo-code-review/SKILL.md`, `latest-changes-review/SKILL.md`, `pragmatic-review/SKILL.md`, `tests-review/SKILL.md`, `product-review/SKILL.md`, `ux-review/SKILL.md`, `conversion-review/SKILL.md`, `legal-review/SKILL.md`, `vault-review/SKILL.md`, `merge-reviews/SKILL.md`, `open-threads/SKILL.md`, `start-impl/SKILL.md`, `impl-verify/SKILL.md`, `outcome-review/SKILL.md`, `review-cycle/SKILL.md`, `add-to-cycle/SKILL.md`, `progress-status/SKILL.md`, `guide-me/SKILL.md`, `ingest-learnings/SKILL.md`, `session-learnings/SKILL.md`, `toolkit-help/SKILL.md`, `handover/SKILL.md`, `kickstart/SKILL.md`, `learn-project/SKILL.md`, `session-wrap-up/SKILL.md`, `brain-memory/SKILL.md`, `memory-curate/SKILL.md`
- Dependencies: wave 2

#### Definition of Done

- [ ] The reading shows every skill that instructs a save resolving, and the legacy-literal count reduced to the ones that are genuine examples rather than instructions
- [ ] `migrate` moves an existing repository's artifacts and reports what it moved
- [ ] A repository left alone is unaffected, demonstrated on all three shapes
- [ ] Existing tests pass; `tests/test_artifact_roots.py` covers each shape

#### Edge cases

- A repository with artifacts under both roots must not be broken or silently merged
- The lossless guard already resolves both roots and must not gain a second resolver

#### Test scenarios

- **Unit:** resolution and migration on each of the three repository shapes
- **Integration:** the lossless check passes over a migrated tree

#### Dependencies

- Blocked by: wave 2
- Blocks: nothing

---

## Execution plan

Resolve runtime and workspace mode per `references/runtime-execution.md`. Composed by ownership and dependencies first; no wave is split by tier. All waves remain inside this guide's initial `/start-impl` attempt and do not consume `delivery_round`.

### Guide execution wave 1 (parallel)

- **Agent 1 — Workstream A — round_evidence ownership** — IMPL-1 — files: `tools/round_evidence.py`, `tests/test_round_evidence.py` — complexity: M — reasoning: high
- **Agent 2 — Workstream B — worker recovery clause** — IMPL-2 — files: `references/worker-execution-protocol.md`, `references/runtime-execution.md`, `references/goal-loop.md`, `tools/context_packet.py`, `tools/wave_driver.py`, `tests/test_context_packet.py`, `tests/test_goal_loop_contract.py`, `tests/test_review_cycle_phase_contract.py`, `tests/test_runtime_execution_contract.py`, `tests/test_skill_behaviour.py` — complexity: M — reasoning: high

### Guide execution wave 2 (sequential)

- **Agent 3 — Workstream C — impl-guide payload** — IMPL-3 — files: `impl-guide/SKILL.md`, `references/impl-guide-areas-10-18.md`, `tests/test_skill_behaviour.py` — complexity: M — reasoning: high

### Guide execution wave 3 (sequential)

- **Agent 4 — Workstream D — artifact root migration** — IMPL-4 — files: `references/artifact-roots.md`, `references/finding_guard.py`, `tests/test_artifact_roots.py`, `extended-code-review/SKILL.md`, `redo-code-review/SKILL.md`, `latest-changes-review/SKILL.md`, `pragmatic-review/SKILL.md`, `tests-review/SKILL.md`, `product-review/SKILL.md`, `ux-review/SKILL.md`, `conversion-review/SKILL.md`, `legal-review/SKILL.md`, `vault-review/SKILL.md`, `merge-reviews/SKILL.md`, `open-threads/SKILL.md`, `start-impl/SKILL.md`, `impl-verify/SKILL.md`, `outcome-review/SKILL.md`, `review-cycle/SKILL.md`, `add-to-cycle/SKILL.md`, `progress-status/SKILL.md`, `guide-me/SKILL.md`, `ingest-learnings/SKILL.md`, `session-learnings/SKILL.md`, `toolkit-help/SKILL.md`, `handover/SKILL.md`, `kickstart/SKILL.md`, `learn-project/SKILL.md`, `session-wrap-up/SKILL.md`, `brain-memory/SKILL.md`, `memory-curate/SKILL.md` — complexity: M — reasoning: high

The three waves exist because three cards touch `tests/test_skill_behaviour.py` and two touch `impl-guide/SKILL.md`. That is wave relation four — a card's edit moves a value recorded elsewhere — derived by running each card's own reading and taking the files it enumerates, which is exactly what `F-120` recorded that round 25's plan did not do. `IMPL-3` precedes `IMPL-4` so the skills migration edits the slimmed file rather than racing its restructure.

### Guide execution wave 4 (sequential) — Integration

- Orchestrator: whole-tree run, five coverage floors, context-budget re-record, wave gate, tier honouring, the integration commit, then the independent verification.

| Guide execution wave | Agents | Cards | Complexity | Reasoning | Start profile | Dependencies | Target repository | Fast lane | Wave lane | Full lane |
|-------|--------|-------|------------|-----------|---------------|---------------|--------------------|-----------|-----------|-----------|
| 1 | 2 | 2 | M | high | default | none | `/Users/botmateusz/workspaces/claude/claude-skills` | `full — references/gate-depth.md admits no gate point below full` | `full — references/gate-depth.md admits no gate point below full` | `python3 tools/concurrent_test_run.py` |
| 2 | 1 | 1 | M | high | default | wave 1 | `/Users/botmateusz/workspaces/claude/claude-skills` | `full — references/gate-depth.md admits no gate point below full` | `full — references/gate-depth.md admits no gate point below full` | `python3 tools/concurrent_test_run.py` |
| 3 | 1 | 1 | L | high | default | wave 2 | `/Users/botmateusz/workspaces/claude/claude-skills` | `full — references/gate-depth.md admits no gate point below full` | `full — references/gate-depth.md admits no gate point below full` | `python3 tools/concurrent_test_run.py` |
| 4 | 1 sequential | integration | S | high | default | wave 3 | `/Users/botmateusz/workspaces/claude/claude-skills` | `full — references/gate-depth.md admits no gate point below full` | `full — references/gate-depth.md admits no gate point below full` | `python3 tools/concurrent_test_run.py` |

Every wave row names `high` because every agent line carries `high`; the ordered subsequence is trivially satisfied.

The three lane cells are the target repository's own declaration, read rather than invented: `references/gate-depth.md` admits no gate point below `full`.

## Handoff
- Source: `docs/audits/operator-findings-20260909-0200-round-27-package.md`
- Scope: `docs/audits/operator-findings-20260909-0200-round-27-package.md#OP-01`, `docs/audits/operator-findings-20260909-0200-round-27-package.md#OP-02`, `docs/audits/operator-findings-20260909-0200-round-27-package.md#OP-04`, `docs/audits/operator-findings-20260909-0200-round-27-package.md#OP-03`
- State: `planned`
- Evidence: `uncommitted`
- Next: `/start-impl docs/impl-guides/operator-findings-20260909-0200-round-27-package-impl-guide-20260909-0215.md`
