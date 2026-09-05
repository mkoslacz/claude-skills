*plumbrule v12.0.1*

# Implementation guide — generate the evidence, pin the coordinates, name what the sandbox denies

**Toolkit version:** 12.0.1
**Source:** `docs/audits/operator-findings-20260905-1040-delegated-launch-resolves-nothing.md`
**Generated:** 2026-09-05 10:40:00 CEST
**Severity filter:** medium
**Start profile:** default
**Goal doc:** `docs/impl-guides/operator-findings-20260904-2115-session-close-impl-guide-20260904-2155-goal.md`
**First guide:** `docs/impl-guides/operator-findings-20260904-2115-session-close-impl-guide-20260904-2155.md`
**Parent cycle:** `docs/impl-guides/review-cycle-delivery-20260904-2130.md`
**Target:** /Users/botmateusz/workspaces/claude/claude-skills
**Base commit:** `db5e439`

## What this guide carries

All three source findings clear the `medium` floor — one `critical`, two `high` — and all three
become cards. Every reading was re-run verbatim at this base and returns its emission value with
every negative control passing.

**This guide finishes what round 2 started and corrects how round 2 was reported.** Round 2 repaired
the writer-row rule and its implementation report then claimed, in a `## Warnings` entry, that the
repaired rule refuses a writer that does not commit. **That claim is false.** The refusal came from a
hand-written record naming the expected base where the produced commit belonged; with the produced
commit named, the same gate exits 0. The report is committed and immutable, so the correction lives
in `docs/cycle-state/review-cycle-delivery-20260904-2130-failures-20260904-2130.md` `F-05` and in
this guide. `IMPL-1` removes the class of mistake rather than the instance.

## Subject recurrence (impl-guide Step 1.7)

- **Generated writer evidence** (`OP-01`): **one** prior cycle. `…-2255-writer-evidence-is-unreachable.md#OP-01` repaired the *rule* the evidence is checked against; nothing has ever addressed who *produces* the evidence. That cycle changed `references/runtime-execution.md`, `start-impl/SKILL.md`, three tools and four test modules — behaviour paths, not this lineage's own documents. No arm fires.
- **What a delegated launch resolves** (`OP-02`): **two** prior cycles — `…-20260831-1449#OP-03` established the argv-shaped grant, and `…-20260903-2154#OP-01` pinned the sandbox. Neither named the model or the effort, and neither emitted a fresh finding about them; the subject enters here for the first time as a *coordinate* question rather than a *permission* question. Arm 1 needs three; arm 2 needs two cycles that each emitted a fresh finding about **this** subject and neither did. No arm fires.
- **What the delegated sandbox denies** (`OP-03`): **no** prior cycle. First naming.

## Test baseline

`Ran 2746 tests in 277.1s across 55 modules (2 failed)` from `python3 tools/concurrent_test_run.py`
with Node 22 on `PATH`, measured at `3bb6811b922ba58d409245d62ed4f2e307975353`, an ancestor of this
guide's base (`git merge-base --is-ancestor 3bb6811 HEAD`, exit 0).

The two red modules are `tests.test_report_content_contract` and
`tests.test_gate_reader_scope_contract`, both red over defects of immutable committed artifacts,
both operator-reserved. **No card here widens, narrows or creates a baseline for either.**

---

## New Patterns This Guide Introduces

| Pattern | Created by | Location | Used by |
|---------|-----------|----------|---------|
| Round evidence generated from the guide, the launch and Git instead of typed by hand | IMPL-1 | `start-impl/SKILL.md`, `impl-verify/SKILL.md`, `tools/` | every later round |
| A delegated launch that pins its own model and effort and fails closed on an unreachable one | IMPL-2 | `references/runtime-execution.md`, `.claude/settings.json` | every later delegated round |
| The write sandbox's denials stated where a brief author reads them | IMPL-3 | `references/runtime-execution.md`, `start-impl/SKILL.md` | every later delegated brief |

---

### IMPL-1: Generate the round's writer evidence instead of typing it

**Source:** docs/audits/operator-findings-20260905-1040-delegated-launch-resolves-nothing.md#OP-01
**Severity/Priority:** critical
**Workstream:** A — round evidence
**Wave:** 1
**Reasoning tier:** high
**Test baseline:** `Ran 2746 tests in 277.1s across 55 modules (2 failed)`, `python3 tools/concurrent_test_run.py`, measured at `3bb6811b922ba58d409245d62ed4f2e307975353`

#### Context

Admission is **reachable today**. Measured at `92ec746`: two receipts — `codex:A` for the twelve code
paths it produced at `3bb6811b922ba58d409245d62ed4f2e307975353`, and `orchestrator:integration` for
the eight documentation paths committed through `HEAD` — pass
`validate_writer_provenance(root, receipts, admitted_head=HEAD)` without raising. No rule needs
relaxing. What is missing is that neither delivery skill names an orchestrator-side writer at all,
while both name the gate that consumes one.

Because nothing generates the records, the orchestrator types them, and this cycle produced two
defects that are that and nothing else:

- the round-2 wave-gate record set `final_head` to the **expected base**, the pre-change semantics.
  The gate refused. The round then wrote that refusal into a committed implementation report as a
  `## Warnings` claim that the provenance fix rejects non-committing writers. With `final_head`
  naming `3bb6811…`, the produced commit, **the same gate exits 0**. The false claim is now
  permanent, because the report is immutable.
- a `tier-resolution-v1` record carried `declared_at: 2026-09-04T23:05:00+02:00` against a file
  written at `23:01:05` and a launch at `23:01:06`. The tool refused correctly. The value was
  corrected to the file's own mtime — not to a value that would pass — and the check then agreed.

Both records are derivable from things the orchestrator already has: the guide's execution plan, the
launch it made, and Git.

#### Reading at guide time

`python3 -c "import pathlib,re;s=pathlib.Path('start-impl/SKILL.md').read_text();v=pathlib.Path('impl-verify/SKILL.md').read_text();print({'skills_naming_worker_terminal_record':sum(1 for t in (s,v) if 'worker_terminal_record.py' in t),'skills_naming_an_integration_or_orchestrator_writer':sum(1 for t in (s,v) if re.search(r'orchestrator[^.]{0,60}writer|integration writer|its own terminal (evidence|receipt)',t,re.I)),'skills_naming_tier_resolution_v1':sum(1 for t in (s,v) if 'tier-resolution-v1' in t),'control_the_two_skills_were_read':len(s)>1000 and len(v)>1000})"` — run from the repository root. proxy: the alternation stands for the skill naming an orchestrator-side writer at all; negative control: `skills_naming_worker_terminal_record` must be 2, proving a zero on the other count is a missing rule rather than an unread file.

Value at emission: `{'skills_naming_worker_terminal_record': 2, 'skills_naming_an_integration_or_orchestrator_writer': 0, 'skills_naming_tier_resolution_v1': 1, 'control_the_two_skills_were_read': True}`

#### What to do

1. **Generate the three records.** From the guide's execution plan, the launch the orchestrator made,
   and Git, derive the ownership manifest, the terminal records, and the `tier-resolution-v1`
   record. A new tool under `tools/` is the natural home; whatever shape you choose must be callable
   before the wave gate and must take its facts from artifacts rather than from prose.
2. **The orchestrator is a writer of its own commits.** The receipt set must include an
   integration writer covering every path the orchestrator commits after the wave — the
   implementation report, the stage table, the preserved worker reports. `references/runtime-execution.md`
   already says "Report and stage-table commits need their own terminal evidence writers: no path
   class is exempt"; nothing builds them.
3. **`declared_at` comes from when the record was written**, never from a typed clock. A record the
   tool refuses because its own timestamp is wrong is a record nobody should be typing.
4. **`final_head` names the commit whose tree the writer produced.** For a writer that committed in
   its own worktree that is its commit; for a writer that left work uncommitted it is the commit the
   orchestrator made from that work. The generator resolves this; a human guessing it is what
   produced the false warning above.
5. **`start-impl/SKILL.md` and `impl-verify/SKILL.md`** say what is generated, when, and by what
   command, so the gate step stops being "run this" with no statement of what to hand it.
6. Re-record any context-budget family maximum your edits move, **once, after all edits are final**,
   from a live re-derivation, across the fixture, the `FLOW_SPEED_CONTEXT_REMEASUREMENT_HISTORY`
   mirror and the `CLAUDE.md` ledger sentence. Derive the families with the command `CLAUDE.md`
   `## Gotchas` publishes; both skills sit on such a path.

Follow the pattern in: `tools/worker_terminal_record.py`'s fail-closed refusal style, and
`tools/tier_honouring.py`'s documented record shape at `RESOLUTION_SCHEMA`.

#### Scope
- Files: `start-impl/SKILL.md`, `impl-verify/SKILL.md`, `references/runtime-execution.md`, `tools/`, `tests/`, `tests/fixtures/skill-behaviour/context-budget.json`, `CLAUDE.md`
- New files: one generator under `tools/` and its test module, if that is the shape you choose
- Dependencies: none

#### Definition of Done
- [ ] The card's own reading returns `skills_naming_an_integration_or_orchestrator_writer: 2`, with `skills_naming_worker_terminal_record` still 2
- [ ] A test drives the generator over **this cycle's own round 2** — expected base `ace79f793c435a211f7d6af97602ad8e07bc72a9`, the delegated writer's produced commit `3bb6811b922ba58d409245d62ed4f2e307975353`, and the orchestrator's documentation commits after it — and asserts the produced receipt set passes `validate_writer_provenance` at that admitted head. It must fail if the integration writer is omitted.
- [ ] A test asserts a generated `tier-resolution-v1` record's `declared_at` is the record's own write time and that a record written after its launch is refused
- [ ] A test asserts `final_head` resolves to the produced commit for a writer that left its work uncommitted, and to the writer's own commit for one that committed
- [ ] `python3 -m unittest tests.test_worker_terminal_record tests.test_tier_honouring tests.test_skill_behaviour tests.test_version_consistency` exits 0
- [ ] `python3 tools/skill_payload_budget.py`, `python3 -m ruff format --check .`, `python3 -m ruff check .` and `python3 -m mypy` each exit 0
- [ ] Existing tests pass
- [ ] New tests cover the change
- [ ] Linting / CI passes

#### Edge cases
- Omitting the integration writer must make the admission test fail, not pass with a smaller union — that omission is the whole finding.
- A generator that reads its facts from the implementation report rather than from Git and the guide has reproduced the hand-typing problem in code; the facts come from artifacts a human did not author for this purpose.
- A wave with two or more writers still needs one receipt each, and the union must account for the delivered tree exactly.
- A writer that changed nothing is a `no-op` receipt, not an omitted one.

#### Test scenarios
- **Unit:** given round 2's real bases and commits, the generated receipt set passes `validate_writer_provenance` at the admitted head; with the integration writer removed from that set, it raises naming the unaccounted paths.
- **Unit:** a `tier-resolution-v1` record generated after its launch record's own timestamp is refused by `tools/tier_honouring.py`, and one generated before it agrees.
- **Integration:** `python3 tools/concurrent_test_run.py` reports no failing module beyond the two operator-reserved ones.

#### Dependencies
- Blocked by: none
- Blocks: IMPL-2

---

### IMPL-2: A delegated launch pins its own model and effort, and fails closed when it cannot reach them

**Source:** docs/audits/operator-findings-20260905-1040-delegated-launch-resolves-nothing.md#OP-02
**Severity/Priority:** high
**Workstream:** A — round evidence
**Wave:** 1
**Reasoning tier:** high
**Test baseline:** `Ran 2746 tests in 277.1s across 55 modules (2 failed)`, `python3 tools/concurrent_test_run.py`, measured at `3bb6811b922ba58d409245d62ed4f2e307975353`

#### Context

Round 2's card said `Reasoning tier: high`. The launch was
`codex exec --cd . --sandbox workspace-write --json -`. The coordinates it actually ran on —
`gpt-6-astra`, effort `xhigh` — are the two values in the operator's own `~/.codex/config.toml`.
**No file in `references/`, `*/SKILL.md` or `tools/` names any Codex model**, so the toolkit's
tier→coordinate resolution stops at the tier word for this runtime and the config supplies the rest.

That is the same class `## Delegated execution` already refuses one line away, for the sandbox: *"a
grant naming no sandbox inherits whatever `~/.codex/config.toml` sets"*. The reasoning was never
applied to the other two coordinates.

It also hollows out the tier check: `tools/tier_honouring.py` agreed on round 2 because a
declaration the orchestrator typed happened to match a config the orchestrator did not choose. An
agreement between two values neither of which came from the card's tier is not the plan being
honoured.

And the section states no minimum runtime version. This cycle measured what that costs: with
`codex-cli 0.151.0` installed, `codex exec` exited 1 with *"The 'gpt-6-astra' model requires a newer
version of Codex"*, and eight other model names each returned *"is not supported when using Codex
with a ChatGPT account"*. Delegated implementation was impossible for a reason two committed
artifacts attributed to the sandbox grant.

#### Reading at guide time

`python3 -c "import json,pathlib,re;allow=json.loads(pathlib.Path('.claude/settings.json').read_text())['permissions']['allow'];codex=[a for a in allow if 'codex exec' in a];r=pathlib.Path('references/runtime-execution.md').read_text();sec=r.split('## Delegated execution')[1].split(chr(10)+'## ')[0];print({'delegated_grants':len(codex),'grants_pinning_a_model_flag':sum(1 for a in codex if ' -m ' in a or '--model' in a),'section_names_a_model_or_effort_flag':bool(re.search(r'--model|model_reasoning_effort|--effort',sec)),'section_pins_the_sandbox':'--sandbox' in sec,'section_states_a_minimum_cli_version':bool(re.search(r'codex-cli\s+\d',sec)),'control_the_section_was_found':len(sec)>500})"` — run from the repository root. negative control: `section_pins_the_sandbox` and `control_the_section_was_found` must both be `True`, proving the `False` values are missing rules rather than a section the reading failed to find.

Value at emission: `{'delegated_grants': 2, 'grants_pinning_a_model_flag': 0, 'section_names_a_model_or_effort_flag': False, 'section_pins_the_sandbox': True, 'section_states_a_minimum_cli_version': False, 'control_the_section_was_found': True}`

#### What to do

1. **`references/runtime-execution.md` `## Delegated execution`** — a conforming delegated launch
   resolves the card's tier to an explicit model and an explicit effort and pins both **on the
   invocation**, exactly as it already pins the sandbox, so the operator's config supplies none of
   the three. Keep every existing clause of the section byte-for-byte: `delegated_execution_defects`
   reads each one separately.
2. **State how a tier resolves to a Codex coordinate.** The toolkit is vendor-neutral in a card and
   must stay so; the mapping belongs in the runtime adapter, beside the one that already exists for
   the other runtime. Where an account offers a single model, say that the effort is the coordinate
   the tier moves and the model is fixed by the account — that is a resolution, not an inheritance,
   and it is checkable.
3. **State the minimum runtime version** the delegated route needs, and make an unreachable resolved
   model a **named refusal before the launch**, not a 400 in a rollout. `codex-cli 0.151.0` against
   `gpt-6-astra` is the measured instance.
4. **`.claude/settings.json`** — if pinning the model on the invocation changes the argv shape, the
   grants follow. Keep the sandbox value the last token before the trailing `*`: the `OP-01` reading
   of the preceding source report matches `--sandbox (\S+?)\*?\)` and a flag appended after it makes
   that reading raise rather than report.
5. `tools/tier_honouring.py` compares a declaration against a launch record; with the coordinates
   pinned on the invocation, that comparison becomes meaningful rather than coincidental. Say so
   where the tool's own text explains what it is for.

#### Scope
- Files: `references/runtime-execution.md`, `.claude/settings.json`, `references/baseline-allowlist.md`, `tools/tier_honouring.py`, `tests/test_runtime_execution_contract.py`, `tests/test_lightweight_contract.py`, `tests/test_tier_honouring.py`, `tests/fixtures/skill-behaviour/context-budget.json`, `CLAUDE.md`
- New files: none
- Dependencies: none

#### Definition of Done
- [ ] The card's own reading returns `section_names_a_model_or_effort_flag: True` and `section_states_a_minimum_cli_version: True`, with both controls still `True`
- [ ] A test asserts the section states that a delegated launch pins model and effort on the invocation, and reddens when that clause is removed
- [ ] A test asserts a resolved model the installed runtime cannot reach is refused **before** the launch, naming the model and the version
- [ ] Any grant change keeps the sandbox value as the last token before the trailing `*`, verified by running the preceding source report's `OP-01` reading and getting a dict rather than an exception
- [ ] `python3 -m unittest tests.test_runtime_execution_contract tests.test_lightweight_contract tests.test_tier_honouring` exits 0
- [ ] Existing tests pass
- [ ] New tests cover the change
- [ ] Linting / CI passes

#### Edge cases
- A card must still name no vendor model: the tier stays the card's vocabulary and the mapping stays in the adapter.
- An account offering exactly one model is a resolution whose model half is fixed and whose effort half still moves; writing that down is not the same as inheriting it.
- A minimum version stated but never checked is prose; the refusal is what the card delivers.
- Pinning a model must not silently widen the grant to any model: the granted prefix stays exact.

#### Test scenarios
- **Unit:** with the pin clause replaced by "chooses a model", the runtime-contract reader returns a non-empty defect list naming it.
- **Unit:** given a runtime version below the stated minimum and a resolved model that version cannot reach, the route refuses by name before any launch.
- **Integration:** `python3 tools/concurrent_test_run.py` reports no failing module beyond the two operator-reserved ones.

#### Dependencies
- Blocked by: IMPL-1
- Blocks: IMPL-3

---

### IMPL-3: Name what the write sandbox denies, and who takes the whole-tree verdict

**Source:** docs/audits/operator-findings-20260905-1040-delegated-launch-resolves-nothing.md#OP-03
**Severity/Priority:** high
**Workstream:** A — round evidence
**Wave:** 1
**Reasoning tier:** high
**Test baseline:** `Ran 2746 tests in 277.1s across 55 modules (2 failed)`, `python3 tools/concurrent_test_run.py`, measured at `3bb6811b922ba58d409245d62ed4f2e307975353`

#### Context

`--sandbox workspace-write` denies process inspection. Two of this repository's 55 modules —
`tests.test_scratch_workspace_contract` and `tests.test_managed_probe_entrypoint_contract` — fail
inside it with `PermissionError: [Errno 1] Operation not permitted: 'ps'`.

Round 2's delegated brief asked the runtime to run the whole-tree command. It read **4** failing
modules against an expected 2 and, correctly refusing to call that green, reported both its cards
`FAILED`. Re-measured outside the sandbox by the orchestrator, those two modules exit 0 —
`Ran 130 tests in 159.837s OK` — and the integrated run reads 2 failed, both operator-reserved.

The runtime's diagnosis was right and its verdict was wrong. The claim-set rule caught it, but only
because someone re-measured the right two modules. Nothing in the contract says the sandbox denies
this, so the next brief will ask for the same impossible reading.

#### Reading at guide time

`python3 -c "import pathlib,re;r=pathlib.Path('references/runtime-execution.md').read_text();s=pathlib.Path('start-impl/SKILL.md').read_text();print({'contract_names_what_the_write_sandbox_forbids':bool(re.search(r'workspace-write[^.]{0,160}(cannot|forbid|refus|block)',r+s,re.I)),'contract_names_ps_or_process_inspection':bool(re.search(r'\bps\b[^.]{0,60}(not permitted|denied|refus)|process inspection',r+s,re.I)),'contract_says_a_delegated_run_cannot_read_its_own_whole_tree':bool(re.search(r'delegated[^.]{0,160}whole-tree',r+s,re.I)),'control_the_write_sandbox_is_named_at_all':'workspace-write' in (r+s)})"` — run from the repository root. proxy: each alternation stands for the contract stating that rule somewhere in the two files; negative control: `control_the_write_sandbox_is_named_at_all` must be `True`.

Value at emission: `{'contract_names_what_the_write_sandbox_forbids': False, 'contract_names_ps_or_process_inspection': False, 'contract_says_a_delegated_run_cannot_read_its_own_whole_tree': False, 'control_the_write_sandbox_is_named_at_all': True}`

#### What to do

1. **`references/runtime-execution.md`** — state what `--sandbox workspace-write` denies, with the
   measured instance: process inspection, so a suite that shells out to `ps` fails inside it for a
   reason that is not a defect of the work. Name the two modules, because a brief author needs to
   know which readings are unavailable, not just that some are.
2. **The whole-tree verdict is the orchestrator's to take.** `start-impl/SKILL.md` already says the
   integrated run is the verdict of record and that the whole-tree run decides; extend that to the
   delegated case explicitly — a delegated runtime reports what it ran and the orchestrator takes
   the verdict, so a delegated round stops failing its own cards on a reading its sandbox forbids.
3. Say what a delegated runtime should do when a gate is unavailable to it: report the refusal and
   its cause and continue, rather than converting it into a card outcome. Round 2's runtime got the
   diagnosis right and the verdict wrong, and both halves are worth writing down.

#### Scope
- Files: `references/runtime-execution.md`, `start-impl/SKILL.md`, `tests/test_runtime_execution_contract.py`, `tests/fixtures/skill-behaviour/context-budget.json`, `tests/test_skill_behaviour.py`
- New files: none
- Dependencies: none

#### Definition of Done
- [ ] The card's own reading returns all three of `contract_names_what_the_write_sandbox_forbids`, `contract_names_ps_or_process_inspection` and `contract_says_a_delegated_run_cannot_read_its_own_whole_tree` as `True`, with the control still `True`
- [ ] A test reads each of the three rules separately, so removing any one reddens by name
- [ ] `python3 -m unittest tests.test_runtime_execution_contract tests.test_skill_behaviour` exits 0
- [ ] Existing tests pass
- [ ] New tests cover the change
- [ ] Linting / CI passes

#### Edge cases
- The two named modules are an instance, not the definition: a rule that only names them goes stale the moment a third module shells out to a denied syscall, so the rule states the denial and cites the instance.
- A delegated runtime that silently ignores a failing gate is worse than one that fails its cards; the rule must not license that.
- This card must not weaken the claim-set rule: the orchestrator still re-measures everything the runtime returns.

#### Test scenarios
- **Unit:** with the process-inspection sentence removed, the reader returns a defect naming it, while the other two rules stay green.
- **Unit:** with the whole-tree-verdict sentence removed, a different named defect appears.
- **Integration:** `python3 tools/concurrent_test_run.py` reports no failing module beyond the two operator-reserved ones.

#### Dependencies
- Blocked by: IMPL-2
- Blocks: nothing

---

## Execution plan

Resolve runtime and workspace mode per `references/runtime-execution.md`. Composed by file ownership
first: all three cards own `references/runtime-execution.md`, two own `start-impl/SKILL.md`, and
`IMPL-1` and `IMPL-3` both sit on context-budget family maxima whose re-record must happen once
against final text. They are one agent running a sequence, not three agents and not three waves.

**This guide is authored by the orchestrating session, executed by a delegated Codex runtime,
committed by the orchestrating session, and verified independently.** The delegated runtime does not
commit and does not take the whole-tree verdict — the second of those is `IMPL-3`'s own rule applied
to the guide that introduces it.

### Guide execution wave 1 (sequential)
- Relation forced by: file ownership — all three cards own `references/runtime-execution.md`; and `records a measurement over another card's bytes` — `IMPL-1` and `IMPL-3` both move context-budget family maxima recorded in `tests/fixtures/skill-behaviour/context-budget.json`
- **Agent 1 — Workstream A: round evidence** — IMPL-1, IMPL-2, IMPL-3 — files: `references/runtime-execution.md`, `references/baseline-allowlist.md`, `start-impl/SKILL.md`, `impl-verify/SKILL.md`, `.claude/settings.json`, `CLAUDE.md`, `tools/`, `tests/`, `tests/fixtures/skill-behaviour/context-budget.json` — complexity: XL — reasoning: high

| Guide execution wave | Agents | Cards | Complexity | Reasoning | Start profile | Dependencies | Target repository | Fast lane | Wave lane | Full lane |
|-------|--------|-------|------------|-----------|---------------|---------------|--------------------|-----------|-----------|-----------|
| 1 | 1 | 3 | XL | high | default | none | `/Users/botmateusz/workspaces/claude/claude-skills` | `full — references/gate-depth.md admits no gate point below full` | `full — references/gate-depth.md admits no gate point below full` | `python3 tools/concurrent_test_run.py` |

The three lane cells are the target repository's own declaration, read rather than invented:
`references/gate-depth.md` `## Admission and demotion` records that no gate point has earned a depth
below `full`, so both shallow lanes fall back to `full` with that reason.

## Handoff
- Source: `docs/audits/operator-findings-20260905-1040-delegated-launch-resolves-nothing.md`
- Scope: `docs/audits/operator-findings-20260905-1040-delegated-launch-resolves-nothing.md#OP-01`, `docs/audits/operator-findings-20260905-1040-delegated-launch-resolves-nothing.md#OP-02`, `docs/audits/operator-findings-20260905-1040-delegated-launch-resolves-nothing.md#OP-03`
- State: `planned`
- Evidence: `db5e439` — all three source readings re-run verbatim at that commit return their emission values with every negative control passing.
- Next: `/start-impl docs/impl-guides/operator-findings-20260905-1040-delegated-launch-impl-guide-20260905-1040.md`
