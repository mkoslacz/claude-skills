*plumbrule v12.0.1*

# Implementation guide — a delegated runtime that may write, and the gate that decides after a wave

**Toolkit version:** 12.0.1
**Source:** `docs/audits/operator-findings-20260904-2115-session-close-what-is-not-yet-planned.md`
**Generated:** 2026-09-04 21:55:00 CEST
**Severity filter:** medium
**Start profile:** default
**Goal doc:** `docs/impl-guides/operator-findings-20260904-2115-session-close-impl-guide-20260904-2155-goal.md`
**First guide:** `docs/impl-guides/operator-findings-20260904-2115-session-close-impl-guide-20260904-2155.md`
**Parent cycle:** `docs/impl-guides/review-cycle-delivery-20260904-2130.md`
**Target:** /Users/botmateusz/workspaces/claude/claude-skills
**Base commit:** `35b8b3d`

## What this guide carries, and what it deliberately does not

The source report emits four findings, all four clearing the `medium` floor — three `high`, one
`medium`. **Two become cards. Two do not, and the reason is measured rather than editorial.**

All four readings were re-run verbatim at this base and every one returns its emission value with
every negative control passing, so all four remain genuine open work:

| Finding | Re-run at `35b8b3d` | Emission value | Card |
|---|---|---|---|
| `#OP-01` | `{'codex_grants': 1, 'pinned_sandboxes': ['read-only'], 'any_can_write': False}` | identical | `IMPL-1` |
| `#OP-02` | `{'files_naming_the_whole_tree_run_as_deciding': 0, 'control_verdict_vocabulary_exists': True, 'scanned': 83}` | identical | `IMPL-2` |
| `#OP-03` | `{'iv_rows_emitted': 16, 'guides_planning_them': 3, 'verification_reports': 6}` | identical | none — see below |
| `#OP-04` | `{'tier_names_a_model': False, 'installation_states_tracked_count': False, 'control_the_tier_field_is_nonempty': True}` | identical | none — see below |

**`#OP-03` gets no card because its outcome is not implementation work.** Its stated outcome is
"one guide plans the 16, and the blocked four are either re-verified against work that has a writer
record or recorded as a decision that they cannot be." A guide is not a card; the parent Review
Cycle's own next planning step is what emits it, and `review-cycle/SKILL.md` already owns that
route ("Every open target IV also needs its own IV guide"). The blocked half is a decision: all
four blocked verifications were blocked by `tools/protected_runtime_record.py` refusing an empty
`admitted_writer_owners`, and no worker existed for that already-finished work, so "re-verify
against work that has a writer record" is not reachable for those four. It therefore stays **open
and reported as open**, with its own entry and re-test command in the parent cycle's decision
register.

**`#OP-04` gets no card because its own reading can never move.** It reads two fields of
`docs/impl-guides/merged-operator-findings-20260904-1913-1952-impl-guide-20260904-1955-impl-report-20260904-2020.md`,
a committed and therefore immutable artifact. A superseding implementation report is legal — it is
an addition rather than a rewrite, so `_active_at_ref` never marks it changed — but it is a
*different file*, and `#OP-04`'s `Read how` opens the original by exact path. No card can turn
`tier_names_a_model` `True`. Its two legal closures are an operator-confirmed decision row and
nothing else, so it is proposed as a decision and stays open until the operator answers.

## Subject recurrence (impl-guide Step 1.7) — the gate fires, and on all four subjects

Each subject was walked back through its lineage across `docs/audits/`, `docs/impl-guides/`,
`docs/learnings/`, `docs/specs/` and `git log`.

| Subject | Prior cycles | 3+ cycles | 2 cycles each emitting a fresh finding | 2 consecutive cycles changing only this lineage's own documents |
|---|---|---|---|---|
| delegated implementation and the write grant (`#OP-01`) | 5 | fires | fires | does not fire |
| quick gates versus the whole-tree run (`#OP-02`) | 3 | fires | fires | does not fire |
| unplanned `IV-nn` rows (`#OP-03`) | 6 | fires | fires | **fires** — `7adbfca`, `e384732`, `4508efe` are three consecutive commits each changing exactly one file, that cycle's own decisions report |
| an immutable committed artifact carrying defects (`#OP-04`) | 5 | fires | fires | **fires** — `4508efe` → `fa057b8`/`7f0ffe6` → `c80cc7b` |

The per-cycle lines are recorded in the parent cycle's decision register rather than restated here.
**At least one arm fires on every subject, so the non-converging-subject gate is fired, not
waived.** `review-cycle/SKILL.md` `## Operator gates` and `references/continuous-mode.md`
`## Operator gates in continuous mode` both make this the one gate with no conservative default.
The operator's standing instruction for this run — delegate card execution to Codex at every tier,
make delegated implementation runnable as the cycle's first card, defer every operator decision and
keep working — is what this guide proceeds under, and the gate is recorded with its counts and its
cost in the decision register so the operator can stop the cycle on it.

The two subjects whose third arm fires are exactly the two that get no card here. That is the
gate's own finding acted on rather than argued with: the measured failure mode of `#OP-03` and
`#OP-04` is a further document about the backlog, and neither is given one.

## Test baseline

`Ran 2728 tests in 296.2s across 55 modules (2 failed)` from `python3 tools/concurrent_test_run.py`
with Node 22 on `PATH`, measured at `6a973ff1f7f0713beee2a9e495f2a8dab842aef9`. That commit is an
ancestor of this guide's base (`git merge-base --is-ancestor 6a973ff HEAD`, exit 0) and the command
is the one every `Full lane` cell below records, so both admission conditions hold.

The two red modules are `tests.test_report_content_contract` and `tests.test_gate_reader_scope_contract`,
both red over defects of immutable committed artifacts, both operator-reserved. **No card here
widens or creates a baseline for either, and no Definition of Done depends on either being green.**

---

## New Patterns This Guide Introduces

| Pattern | Created by | Location | Used by |
|---------|-----------|----------|---------|
| A delegated launch whose admissible sandbox is chosen by task class rather than pinned to one value | IMPL-1 | `references/runtime-execution.md`, `.claude/settings.json`, `tests/test_lightweight_contract.py` | every later delegated round |
| A stated rule that the delegated runtime never commits and the orchestrator commits on its behalf | IMPL-1 | `references/runtime-execution.md`, `start-impl/SKILL.md` | every later delegated round |
| The whole-tree run named as the deciding gate, with the quick gates named as a fast signal | IMPL-2 | `start-impl/SKILL.md`, `references/worker-execution-protocol.md` | every later integration |

---

### IMPL-1: A delegated implementation launch may write, and the grant, the contract and both readers say the same thing

**Source:** docs/audits/operator-findings-20260904-2115-session-close-what-is-not-yet-planned.md#OP-01
**Severity/Priority:** high
**Workstream:** A — the delegated-execution contract
**Wave:** 1
**Reasoning tier:** high
**Test baseline:** `Ran 2728 tests in 296.2s across 55 modules (2 failed)`, `python3 tools/concurrent_test_run.py`, measured at `6a973ff1f7f0713beee2a9e495f2a8dab842aef9`

#### Context

`.claude/settings.json` carries exactly one Codex grant and it pins `--sandbox read-only`, which
cannot edit a source file at all. `references/runtime-execution.md` `## Delegated execution`
describes how to treat what a delegated runtime returns, and the grant that would let one produce
anything is read-only. On 2026-09-04 a five-card round was nevertheless executed by a delegated
runtime, and only because a second grant pinning `workspace-write` was added and then reverted at
`eb15184`; `test_the_delegated_grant_pins_a_sandbox_and_carries_no_absolute_path` refuses that value
**by name** and `test_a_delegated_launch_omitting_the_pinned_sandbox_is_not_granted` requires
exactly one grant. So the toolkit's stated position and its practice disagree, and the disagreement
is what stops a delegated round from being runnable without editing a permission — which is the one
thing that must not be done to unblock a launch.

The same round measured why a writing delegated runtime still may not commit: a linked worktree's
`.git` is a pointer file, and its index lock resolves to
`<primary-checkout>/.git/worktrees/<name>/index.lock`, outside the directory `--sandbox
workspace-write` makes writable. `git add` therefore exits 128 by construction. The orchestrator
committing on the executor's behalf is the shape that was measured to work.

#### Reading at guide time

`python3 -c "import json,pathlib,re;allow=[a for a in json.loads(pathlib.Path('.claude/settings.json').read_text())['permissions']['allow'] if 'codex exec' in a];sb=[re.search(r'--sandbox (\S+?)\*?\)',a).group(1) for a in allow if '--sandbox' in a];print({'codex_grants':len(allow),'pinned_sandboxes':sb,'any_can_write':any(s!='read-only' for s in sb)})"` — run from the repository root.

Value at emission: `{'codex_grants': 1, 'pinned_sandboxes': ['read-only'], 'any_can_write': False}`

#### What to do

1. **`.claude/settings.json`** — add a second Codex grant beside the existing one, in the same
   argv shape: `codex exec`, a working-directory flag pinning `.`, and `--sandbox workspace-write`.
   Do not remove the read-only grant: a probe or a question still uses it, and the two grants are
   what makes the task-class split checkable. No absolute path, and **no wildcard working
   directory** — the grant withdrawn at `eb15184` was `Bash(codex exec --cd * --sandbox
   workspace-write*)`, whose `--cd *` admits any directory on the host.
   **The sandbox value must be the last token before the trailing `*`.** This is not style: the
   finding's own `Read how` matches `--sandbox (\S+?)\*?\)`, so a grant spelled
   `--sandbox workspace-write --add-dir*)` makes that reading raise `AttributeError` rather than
   report a wider sandbox. A card whose fix breaks its own observable is worse than no card.
2. **`references/runtime-execution.md` `## Delegated execution`** — replace the single-value pin
   with a task-class rule: a delegated launch that only asks a question or runs a probe pins
   `--sandbox read-only`; a delegated launch that produces artifacts pins `--sandbox
   workspace-write`; `--sandbox danger-full-access` is admissible for neither. Keep every existing
   clause of the section byte-for-byte — the claim-set rule, the three claim-set bullets, and both
   measured corrections — because `delegated_execution_defects` reads each one separately.
   Add, in the same section, the rule the round measured: **a delegated runtime never commits**,
   because a linked worktree's index lock lives in the primary checkout outside the sandbox, and
   the orchestrating session commits on its behalf after re-measuring what came back.
3. **`tests/test_runtime_execution_contract.py`** — `DELEGATED_SANDBOX_PIN` follows the new
   sentence. In `test_the_delegated_launch_contract_pins_one_exact_sandbox_value` the blanket
   `assertNotIn` loop currently forbids the literal `--sandbox workspace-write` anywhere in
   `references/runtime-execution.md`; keep `danger-full-access` in that loop and replace the
   `workspace-write` arm with a positive assertion that the writing value is named together with
   the task class that may use it. Add one reader for the never-commits rule so deleting it reddens
   by name, in the same shape as the existing per-clause mutation assertions.
4. **`tests/test_lightweight_contract.py`** — `DELEGATED_PINNED_SANDBOX` is a scalar today and must
   become the admitted set. `test_the_delegated_grant_pins_a_sandbox_and_carries_no_absolute_path`
   asserts each grant's pinned value is in that set; `test_a_delegated_launch_omitting_the_pinned_sandbox_is_not_granted`
   currently asserts `len(granted) == 1` and must instead assert one grant per admitted value, each
   admitting its own pinned launch, each refusing a launch naming no sandbox, and each refusing a
   `danger-full-access` substitution. The `wider` negative control must still be a value no grant
   admits.
5. **`references/baseline-allowlist.md`** — its `## NOT included` Codex bullet claims the grant
   "pins one exact sandbox value (`--sandbox read-only` in this repository's own
   `.claude/settings.json`)". That sentence goes false. Keep both `## NOT included` bullets and
   their one-line reasons: `test_destructive_prefixes_are_parsed_from_every_not_included_bullet`
   pins the parsed-prefix count against the bullet count, and the bullet form is `- ` followed by a
   backtick.
6. **`start-impl/SKILL.md` `## Delegated execution`** — the sentence "Delegation remains permitted,
   and sandbox pinning is unchanged." is now false in its second half. State the task-class split
   in one clause and the orchestrator-commits rule in another. No test reads this prose today.
7. **`CLAUDE.md`** — the published bullet naming "the launch that pins its sandbox explicitly as
   `--sandbox read-only`" must follow.
8. **The coordinated context-budget re-record.** `references/runtime-execution.md` sits on the
   `review` family's maximum carrier's mandatory path and on `delivery`'s; `start-impl/SKILL.md`
   sits on `delivery`'s. Growing either moves a recorded maximum that
   `test_the_recorded_family_maximum_matches_a_live_remeasure` asserts as a byte-exact **equality**,
   not a floor. Re-record from a live re-derivation: both families' `measured_max_bytes` and
   `flow_speed_remeasurement` fields in `tests/fixtures/skill-behaviour/context-budget.json`,
   `mandated_delivery_round`, the mirrored constants in
   `FLOW_SPEED_CONTEXT_REMEASUREMENT_HISTORY` in `tests/test_skill_behaviour.py`, and the `CLAUDE.md`
   "Current state" sentence that publishes both figures, which
   `context_ledger_defects` in `tests/test_version_consistency.py` checks for equality. **This is
   the miss that shipped last round**; it is a card bullet here rather than something an integrator
   is expected to remember.

Follow the pattern in: the existing per-clause readers in `delegated_execution_defects`
(`tests/test_runtime_execution_contract.py`), which mutate one clause at a time so hollowing out
any single clause reddens by name.

#### Scope
- Files: `.claude/settings.json`, `references/runtime-execution.md`, `references/baseline-allowlist.md`, `start-impl/SKILL.md`, `CLAUDE.md`, `tests/test_lightweight_contract.py`, `tests/test_runtime_execution_contract.py`, `tests/test_skill_behaviour.py`, `tests/fixtures/skill-behaviour/context-budget.json`
- New files: none
- Dependencies: none

#### Definition of Done
- [ ] The card's own reading above returns `codex_grants: 2` and `any_can_write: True`, with `read-only` still among the pinned sandboxes
- [ ] `grep -rn -- "--sandbox danger-full-access" references/ start-impl/ .claude/settings.json` names no admitted grant; the two `## NOT included` bullets in `references/baseline-allowlist.md` are intact
- [ ] `python3 -c "import sys;sys.path.insert(0,'.');from tests.test_runtime_execution_contract import delegated_execution_defects;from pathlib import Path;print(delegated_execution_defects(Path('references/runtime-execution.md').read_text()))"` prints `[]`
- [ ] `python3 -m unittest tests.test_lightweight_contract tests.test_runtime_execution_contract tests.test_skill_behaviour tests.test_version_consistency` exits 0
- [ ] `python3 tools/skill_payload_budget.py` exits 0
- [ ] Existing tests pass
- [ ] New tests cover the change
- [ ] Linting / CI passes

#### Edge cases
- A grant pinning `danger-full-access` is refused by the admitted set, not merely absent from `.claude/settings.json` — planting one in a copy of the allowlist reddens a test.
- A launch naming no `--sandbox` at all still falls outside every granted prefix and prompts; widening the admitted set does not make the flag optional.
- Deleting the never-commits rule from `references/runtime-execution.md` reddens a named reader rather than leaving the section silently shorter.
- Growing `references/runtime-execution.md` without re-recording the `review` family maximum reddens `test_the_recorded_family_maximum_matches_a_live_remeasure` with a byte figure, not a vague budget warning.

#### Test scenarios
- **Unit:** with the fixture allowlist carrying `Bash(codex exec --cd . --sandbox danger-full-access*)`, `test_the_delegated_grant_pins_a_sandbox_and_carries_no_absolute_path` fails naming that entry; with the two intended grants it passes.
- **Unit:** replacing the task-class sentence in `references/runtime-execution.md` with "chooses a sandbox" makes `delegated_execution_defects` return a non-empty list naming the missing pin.
- **Integration:** `python3 tools/concurrent_test_run.py` reports no failing module beyond the two operator-reserved ones recorded in the baseline above.

#### Dependencies
- Blocked by: none
- Blocks: IMPL-2

---

### IMPL-2: The whole-tree run is what decides after a wave, and the quick gates are a fast signal

**Source:** docs/audits/operator-findings-20260904-2115-session-close-what-is-not-yet-planned.md#OP-02
**Severity/Priority:** high
**Workstream:** A — the delegated-execution contract
**Wave:** 1
**Reasoning tier:** high
**Test baseline:** `Ran 2728 tests in 296.2s across 55 modules (2 failed)`, `python3 tools/concurrent_test_run.py`, measured at `6a973ff1f7f0713beee2a9e495f2a8dab842aef9`

#### Context

Measured at `c619a3d`: `finding_guard.py check`, `skill_payload_budget.py`, `ruff format --check`,
`ruff check` and `mypy` each exited **0**, while `python3 tools/concurrent_test_run.py` read **5
failing modules** against an expected 2. The three extra were a toolkit-executable path reached
through the target checkout, a stale context-budget maximum needing a seven-field coordinated
re-record, and a permission widening. None is exotic; all three are classes this repository already
guards, and none of the five quick gates reads any of them.

`start-impl/SKILL.md:282` already draws a neighbouring distinction — "That integrated-tree run is
the **verdict of record**; an agent's green run on its own worktree never is" — and
`references/worker-execution-protocol.md` carries the same sentence, with
`gate_repetition_defects` reading both copies. That rule contrasts an *integrated tree* with a
*worker's worktree*. It never says the whole-tree **run** outranks the quick gate **set**, which is
precisely why the subject re-entered. Neither file names any of the five quick gates at all:
`grep -rn "ruff\|mypy\|finding_guard.py check\|concurrent_test_run" start-impl/SKILL.md references/worker-execution-protocol.md`
returns two lines, both `concurrent_test_run`. So this is an addition, not an edit of an existing
sentence about the quick gates.

#### Reading at guide time

`python3 -c "import pathlib,re;ps=sorted(list(pathlib.Path('.').glob('*/SKILL.md'))+list(pathlib.Path('references').glob('*.md')));g=lambda p:p.read_text(encoding='utf-8',errors='ignore');hits=[str(p) for p in ps if re.search(r'whole-tree[^.]{0,80}(decides|verdict)',g(p),re.I)];ctl=[str(p) for p in ps if re.search(r'verdict of record',g(p),re.I)];print({'files_naming_the_whole_tree_run_as_deciding':len(hits),'control_verdict_vocabulary_exists':len(ctl)>0,'scanned':len(ps)})"` — run from the repository root. proxy: the whole-tree/decides vocabulary stands for the rule; negative control: the existing `verdict of record` phrase must be found, proving a zero is absence rather than a vocabulary the repository never uses.

Value at emission: `{'files_naming_the_whole_tree_run_as_deciding': 0, 'control_verdict_vocabulary_exists': True, 'scanned': 83}`

#### What to do

1. **`start-impl/SKILL.md`, step 7 of `### How to launch a guide execution wave`** — state, beside
   the existing verdict-of-record sentence, that the whole-tree run is the gate that **decides** a
   wave, and that a green quick gate is a fast signal rather than a verdict. Name the five quick
   gates the repository actually runs, so a reader can tell which set is meant. Say what the
   measurement showed: five quick gates exited 0 while three modules were red, and only the
   whole-tree run found them.
2. **`references/worker-execution-protocol.md`** — carry the same rule in the same words, the way
   the verdict-of-record sentence is already carried in both files. `gate_repetition_defects` reads
   both copies of the existing rule; the new rule needs a reader of its own that does the same, so
   deleting the sentence from either file reddens.
3. **The reader** — add it to `tests/test_lightweight_contract.py` beside `GateRepetitionBoundTests`,
   reading both files rather than one. It must fail when the sentence is deleted from either copy,
   and it must fail when the sentence is present but names no quick gate, so a bare "the whole-tree
   run decides" cannot satisfy it.
4. Re-record the context-budget maxima if either file's growth moves one; `start-impl/SKILL.md` is
   the `delivery` family's maximum carrier. `references/worker-execution-protocol.md` is on no
   family maximum path — derive it rather than assuming, with the command
   `CLAUDE.md` `## Gotchas` publishes.

#### Scope
- Files: `start-impl/SKILL.md`, `references/worker-execution-protocol.md`, `tests/test_lightweight_contract.py`, `tests/fixtures/skill-behaviour/context-budget.json`, `tests/test_skill_behaviour.py`
- New files: none
- Dependencies: none

#### Definition of Done
- [ ] The card's own reading above returns `files_naming_the_whole_tree_run_as_deciding` of at least 2, with `control_verdict_vocabulary_exists` still `True`
- [ ] Deleting the new sentence from `start-impl/SKILL.md` alone makes the new reader fail, naming that file; deleting it from `references/worker-execution-protocol.md` alone does the same
- [ ] `python3 -m unittest tests.test_lightweight_contract tests.test_skill_behaviour tests.test_version_consistency` exits 0
- [ ] `python3 tools/skill_payload_budget.py` exits 0
- [ ] Existing tests pass
- [ ] New tests cover the change
- [ ] Linting / CI passes

#### Edge cases
- A sentence naming the whole-tree run as deciding but listing no quick gate does not satisfy the reader — the finding is about the *contrast*, not about praising one command.
- The existing verdict-of-record sentence and its `gate_repetition_defects` reader must stay intact in both files; the new rule sits beside it, and removing either sentence must redden a different named test.
- The five quick gates named must be the ones the repository's own quality-gate block runs, not an invented list.
- `start-impl/SKILL.md:287-291` still tells the integrator to run a recorded `Fast lane` cell under the project-execution opt-in, five lines below where the new sentence lands, while `references/gate-depth.md` records that no gate point has earned a depth below `full`. The new sentence must not contradict that paragraph: a fast lane is a fast signal, which is exactly what the new rule calls it.

#### Test scenarios
- **Unit:** with the new sentence removed from `references/worker-execution-protocol.md` only, the new reader returns a non-empty defect list naming that file, while `gate_repetition_defects` stays empty.
- **Unit:** with the new sentence present but every quick-gate name stripped from it, the new reader still fails.
- **Integration:** `python3 tools/concurrent_test_run.py` reports no failing module beyond the two operator-reserved ones recorded in the baseline above.

#### Dependencies
- Blocked by: IMPL-1
- Blocks: nothing

---

## Execution plan

Resolve runtime and workspace mode per `references/runtime-execution.md`. Composed by file ownership
first: `IMPL-1` and `IMPL-2` both rewrite `start-impl/SKILL.md`, and both move the `delivery`
family's recorded maximum, whose re-record is one coordinated seven-field edit that must happen once
against final text. They are therefore one agent running a sequence, not two agents and not two
waves. All waves stay inside this guide's initial `/start-impl` attempt and do not consume
`delivery_round`; that attempt's fresh verify completes round 1.

**This guide is authored by the orchestrating session, executed by a delegated runtime, committed by
the orchestrating session, and verified independently.** That split is `IMPL-1`'s own rule applied
to the guide that establishes it, and it is the operator's standing instruction for this cycle.

### Guide execution wave 1 (sequential)
- Relation forced by: file ownership — both cards own `start-impl/SKILL.md`; and `records a measurement over another card's bytes` — both move the `delivery` family maximum recorded in `tests/fixtures/skill-behaviour/context-budget.json`
- **Agent 1 — Workstream A: the delegated-execution contract** — IMPL-1, IMPL-2 — files: `.claude/settings.json`, `references/runtime-execution.md`, `references/baseline-allowlist.md`, `references/worker-execution-protocol.md`, `start-impl/SKILL.md`, `CLAUDE.md`, `tests/test_lightweight_contract.py`, `tests/test_runtime_execution_contract.py`, `tests/test_skill_behaviour.py`, `tests/fixtures/skill-behaviour/context-budget.json` — complexity: L — reasoning: high

| Guide execution wave | Agents | Cards | Complexity | Reasoning | Start profile | Dependencies | Target repository | Fast lane | Wave lane | Full lane |
|-------|--------|-------|------------|-----------|---------------|---------------|--------------------|-----------|-----------|-----------|
| 1 | 1 | 2 | L | high | default | none | `/Users/botmateusz/workspaces/claude/claude-skills` | `full — references/gate-depth.md admits no gate point below full` | `full — references/gate-depth.md admits no gate point below full` | `python3 tools/concurrent_test_run.py` |

The three lane cells are the target repository's own declaration, read rather than invented:
`references/gate-depth.md` `## Admission and demotion` records that no gate point has earned a depth
below `full`, so both shallow lanes fall back to `full` with that reason.

## Handoff
- Source: `docs/audits/operator-findings-20260904-2115-session-close-what-is-not-yet-planned.md`
- Scope: `docs/audits/operator-findings-20260904-2115-session-close-what-is-not-yet-planned.md#OP-01`, `docs/audits/operator-findings-20260904-2115-session-close-what-is-not-yet-planned.md#OP-02`
- State: `planned`
- Evidence: `35b8b3d` — all four source readings re-run verbatim at that commit return their emission values with every negative control passing. `#OP-03` and `#OP-04` remain open and uncarded for the stated reasons and are recorded in `docs/cycle-state/review-cycle-delivery-20260904-2130-decisions-20260904-2130.md`.
- Next: `/start-impl docs/impl-guides/operator-findings-20260904-2115-session-close-impl-guide-20260904-2155.md`
