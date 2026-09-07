*plumbrule v14.0.0*

# Implementation guide — the round-15 package: the admission refusal becomes a diagnosis, and rounds 12 to 14 finally close

**Toolkit version:** 14.0.0
**Source:** `docs/audits/operator-findings-20260907-1910-round-15-package.md`
**Source:** `docs/audits/operator-findings-20260907-1003-round-13-package.md`
**Source:** `docs/audits/operator-findings-20260907-1545-round-14-package.md`
**Source:** `docs/impl-guides/operator-findings-20260906-1952-round-12-package-impl-guide-20260906-2147-verify-report-20260907-0845.md`
**Source:** `docs/audits/outcome-review-operator-findings-20260907-1003-round-13-package-20260907-1500.md`
**Generated:** 2026-09-07 19:25:00 CEST
**Severity filter:** medium
**Start profile:** default
**Goal doc:** `docs/impl-guides/operator-findings-20260904-2115-session-close-impl-guide-20260904-2155-goal.md`
**First guide:** `docs/impl-guides/operator-findings-20260904-2115-session-close-impl-guide-20260904-2155.md`
**Parent cycle:** `docs/impl-guides/review-cycle-delivery-20260904-2130.md`
**Target:** /Users/botmateusz/workspaces/claude/claude-skills
**Base commit:** `d476cee`

## Why this guide

Rounds 13 and 14 delivered 55 cards, went green, and closed nothing: `round_evidence.py collect` refused both, after each guide was already immutable. 36 cards, 4 agents, one wave. **Four cards are new work** and carry this round's own findings — the unattended-cycle contract, the admission diagnosis, the blocked-round re-carding route, and `D3-D`. The other 32 are **record-only re-cards**: twenty from round 13's source report, seven from round 14's, four `IV` rows from round 12's verification, and one `EFF` deferral from round 13's outcome review. Their bytes are already in the tree and already measured; each card re-runs its own reading and changes nothing, so one admissible verification finally closes them. Every reading below was executed at `d476cee` and every agent line is the union of its cards' files including each card's `New files`, unioned before any existence filter (`F-43`). Wave agents run only the modules their cards name (`D-17`); the whole tree runs once, at the result commit.

## Triage notes (Step 1)

All 36 refs clear the `medium` filter, are this cycle's own `IV` rows, or are the `EFF` deferral round 13's outcome review emitted — the last two are carded here rather than left across a second boundary, which is the rule this cycle runs under. `R13-OP-16` is `low` and is in because it was already accepted as a proposal in round 13's own specification; re-carding it is not a fresh admission. No rejection, `landed` or `discharged` row is proposed: every re-carded finding's work is already delivered, so a decision row would say something false about who did it. Nothing here is a repair of a `partial` card — rounds 13 and 14 have no verified outcomes at all, which is the defect this round exists to clear.

### Recurrence (Step 1.7) — attempted cycles per subject, from the lineage

- **`docs/audits/operator-findings-20260907-1910-round-15-package.md#OP-01`** — IMPL-1: first carding of this subject. **attempted = 0**.
- **`docs/audits/operator-findings-20260907-1003-round-13-package.md#OP-02`** — IMPL-2: carded and delivered once already; that round's verification could not be admitted, so the subject has never been measured by a verifier. **attempted = 1**, and this carding is record-only: it re-reads rather than re-implements.
- **`docs/audits/operator-findings-20260907-1003-round-13-package.md#OP-06`** — IMPL-3: carded and delivered once already; that round's verification could not be admitted, so the subject has never been measured by a verifier. **attempted = 1**, and this carding is record-only: it re-reads rather than re-implements.
- **`docs/audits/operator-findings-20260907-1003-round-13-package.md#OP-10`** — IMPL-4: carded and delivered once already; that round's verification could not be admitted, so the subject has never been measured by a verifier. **attempted = 1**, and this carding is record-only: it re-reads rather than re-implements.
- **`docs/audits/operator-findings-20260907-1003-round-13-package.md#OP-14`** — IMPL-5: carded and delivered once already; that round's verification could not be admitted, so the subject has never been measured by a verifier. **attempted = 1**, and this carding is record-only: it re-reads rather than re-implements.
- **`docs/audits/operator-findings-20260907-1003-round-13-package.md#OP-18`** — IMPL-6: carded and delivered once already; that round's verification could not be admitted, so the subject has never been measured by a verifier. **attempted = 1**, and this carding is record-only: it re-reads rather than re-implements.
- **`docs/audits/operator-findings-20260907-1545-round-14-package.md#OP-02`** — IMPL-7: carded and delivered once already; that round's verification could not be admitted, so the subject has never been measured by a verifier. **attempted = 1**, and this carding is record-only: it re-reads rather than re-implements.
- **`docs/audits/operator-findings-20260907-1545-round-14-package.md#OP-06`** — IMPL-8: carded and delivered once already; that round's verification could not be admitted, so the subject has never been measured by a verifier. **attempted = 1**, and this carding is record-only: it re-reads rather than re-implements.
- **`docs/impl-guides/operator-findings-20260906-1952-round-12-package-impl-guide-20260906-2147-verify-report-20260907-0845.md#IV-02`** — IMPL-9: carded and delivered once already; that round's verification could not be admitted, so the subject has never been measured by a verifier. **attempted = 1**, and this carding is record-only: it re-reads rather than re-implements.
- **`docs/audits/operator-findings-20260907-1910-round-15-package.md#OP-02`** — IMPL-10: first carding of this subject. **attempted = 0**.
- **`docs/audits/operator-findings-20260907-1003-round-13-package.md#OP-04`** — IMPL-11: carded and delivered once already; that round's verification could not be admitted, so the subject has never been measured by a verifier. **attempted = 1**, and this carding is record-only: it re-reads rather than re-implements.
- **`docs/audits/operator-findings-20260907-1003-round-13-package.md#OP-08`** — IMPL-12: carded and delivered once already; that round's verification could not be admitted, so the subject has never been measured by a verifier. **attempted = 1**, and this carding is record-only: it re-reads rather than re-implements.
- **`docs/audits/operator-findings-20260907-1003-round-13-package.md#OP-12`** — IMPL-13: carded and delivered once already; that round's verification could not be admitted, so the subject has never been measured by a verifier. **attempted = 1**, and this carding is record-only: it re-reads rather than re-implements.
- **`docs/audits/operator-findings-20260907-1003-round-13-package.md#OP-16`** — IMPL-14: carded and delivered once already; that round's verification could not be admitted, so the subject has never been measured by a verifier. **attempted = 1**, and this carding is record-only: it re-reads rather than re-implements.
- **`docs/audits/operator-findings-20260907-1003-round-13-package.md#OP-20`** — IMPL-15: carded and delivered once already; that round's verification could not be admitted, so the subject has never been measured by a verifier. **attempted = 1**, and this carding is record-only: it re-reads rather than re-implements.
- **`docs/audits/operator-findings-20260907-1545-round-14-package.md#OP-04`** — IMPL-16: carded and delivered once already; that round's verification could not be admitted, so the subject has never been measured by a verifier. **attempted = 1**, and this carding is record-only: it re-reads rather than re-implements.
- **`docs/audits/outcome-review-operator-findings-20260907-1003-round-13-package-20260907-1500.md#EFF-01`** — IMPL-17: carded and delivered once already; that round's verification could not be admitted, so the subject has never been measured by a verifier. **attempted = 1**, and this carding is record-only: it re-reads rather than re-implements.
- **`docs/impl-guides/operator-findings-20260906-1952-round-12-package-impl-guide-20260906-2147-verify-report-20260907-0845.md#IV-04`** — IMPL-18: carded and delivered once already; that round's verification could not be admitted, so the subject has never been measured by a verifier. **attempted = 1**, and this carding is record-only: it re-reads rather than re-implements.
- **`docs/audits/operator-findings-20260907-1910-round-15-package.md#OP-03`** — IMPL-19: first carding of this subject. **attempted = 0**.
- **`docs/audits/operator-findings-20260907-1003-round-13-package.md#OP-01`** — IMPL-20: carded and delivered once already; that round's verification could not be admitted, so the subject has never been measured by a verifier. **attempted = 1**, and this carding is record-only: it re-reads rather than re-implements.
- **`docs/audits/operator-findings-20260907-1003-round-13-package.md#OP-05`** — IMPL-21: carded and delivered once already; that round's verification could not be admitted, so the subject has never been measured by a verifier. **attempted = 1**, and this carding is record-only: it re-reads rather than re-implements.
- **`docs/audits/operator-findings-20260907-1003-round-13-package.md#OP-09`** — IMPL-22: carded and delivered once already; that round's verification could not be admitted, so the subject has never been measured by a verifier. **attempted = 1**, and this carding is record-only: it re-reads rather than re-implements.
- **`docs/audits/operator-findings-20260907-1003-round-13-package.md#OP-13`** — IMPL-23: carded and delivered once already; that round's verification could not be admitted, so the subject has never been measured by a verifier. **attempted = 1**, and this carding is record-only: it re-reads rather than re-implements.
- **`docs/audits/operator-findings-20260907-1003-round-13-package.md#OP-17`** — IMPL-24: carded and delivered once already; that round's verification could not be admitted, so the subject has never been measured by a verifier. **attempted = 1**, and this carding is record-only: it re-reads rather than re-implements.
- **`docs/audits/operator-findings-20260907-1545-round-14-package.md#OP-01`** — IMPL-25: carded and delivered once already; that round's verification could not be admitted, so the subject has never been measured by a verifier. **attempted = 1**, and this carding is record-only: it re-reads rather than re-implements.
- **`docs/audits/operator-findings-20260907-1545-round-14-package.md#OP-05`** — IMPL-26: carded and delivered once already; that round's verification could not be admitted, so the subject has never been measured by a verifier. **attempted = 1**, and this carding is record-only: it re-reads rather than re-implements.
- **`docs/impl-guides/operator-findings-20260906-1952-round-12-package-impl-guide-20260906-2147-verify-report-20260907-0845.md#IV-01`** — IMPL-27: carded and delivered once already; that round's verification could not be admitted, so the subject has never been measured by a verifier. **attempted = 1**, and this carding is record-only: it re-reads rather than re-implements.
- **`docs/audits/operator-findings-20260907-1910-round-15-package.md#OP-04`** — IMPL-28: first carding of this subject. **attempted = 0**.
- **`docs/audits/operator-findings-20260907-1003-round-13-package.md#OP-03`** — IMPL-29: carded and delivered once already; that round's verification could not be admitted, so the subject has never been measured by a verifier. **attempted = 1**, and this carding is record-only: it re-reads rather than re-implements.
- **`docs/audits/operator-findings-20260907-1003-round-13-package.md#OP-07`** — IMPL-30: carded and delivered once already; that round's verification could not be admitted, so the subject has never been measured by a verifier. **attempted = 1**, and this carding is record-only: it re-reads rather than re-implements.
- **`docs/audits/operator-findings-20260907-1003-round-13-package.md#OP-11`** — IMPL-31: carded and delivered once already; that round's verification could not be admitted, so the subject has never been measured by a verifier. **attempted = 1**, and this carding is record-only: it re-reads rather than re-implements.
- **`docs/audits/operator-findings-20260907-1003-round-13-package.md#OP-15`** — IMPL-32: carded and delivered once already; that round's verification could not be admitted, so the subject has never been measured by a verifier. **attempted = 1**, and this carding is record-only: it re-reads rather than re-implements.
- **`docs/audits/operator-findings-20260907-1003-round-13-package.md#OP-19`** — IMPL-33: carded and delivered once already; that round's verification could not be admitted, so the subject has never been measured by a verifier. **attempted = 1**, and this carding is record-only: it re-reads rather than re-implements.
- **`docs/audits/operator-findings-20260907-1545-round-14-package.md#OP-03`** — IMPL-34: carded and delivered once already; that round's verification could not be admitted, so the subject has never been measured by a verifier. **attempted = 1**, and this carding is record-only: it re-reads rather than re-implements.
- **`docs/audits/operator-findings-20260907-1545-round-14-package.md#OP-07`** — IMPL-35: carded and delivered once already; that round's verification could not be admitted, so the subject has never been measured by a verifier. **attempted = 1**, and this carding is record-only: it re-reads rather than re-implements.
- **`docs/impl-guides/operator-findings-20260906-1952-round-12-package-impl-guide-20260906-2147-verify-report-20260907-0845.md#IV-03`** — IMPL-36: carded and delivered once already; that round's verification could not be admitted, so the subject has never been measured by a verifier. **attempted = 1**, and this carding is record-only: it re-reads rather than re-implements.

### Tier (D-15)

Standard by default. Three agents run `high` for the written architectural reason `D-15` admits. Workstream A carries `OP-01`, which states the boundary between what the toolkit performs and what an operator performs and is the contract every later round is measured against. Workstream B carries `OP-02`, which changes how a refusal behaves at three separate points in the admission path without weakening the guarantee it protects. Workstream D carries `OP-04`, which parallelises the guard's corpus derivation and must produce byte-identical output. Workstream C is `standard`: it adds documented prose and one reader. No card is promoted for a repeat after a recorded `failed`/`partial` — none of these has one.

### Paperwork spinning (Step 1.8)

Derived, and it is the reason this round exists. Thirty-two of these subjects were carded before and their work landed; what did not change is their **state**, because no verification could be admitted. That is the gate's *what changed* half answered exactly: the bytes changed, the graph did not. `OP-02` and `OP-03` are the durable fixes for that, and the thirty-two re-cards are the one-time cost of clearing what it already cost.

### Hazards for the writers

1. **Most of your cards change nothing.** A record-only card is satisfied by running its reading and pasting the output. It grants you no file. If a record-only reading is **not** at target, report that card `blocked — not at target` with the output and move on — do not repair it, and do not touch a file your `#### Scope` does not list. A writer that changes a byte no agent line admits is what blocked rounds 13 and 14.
2. **Mandatory-path files.** `review-cycle/SKILL.md`, `impl-guide/SKILL.md`, `references/runtime-execution.md` and `references/review-lifecycle.md` are on the mandatory path; the context-budget re-record is the integration writer's step. Add sentences, never paragraphs, and run `python3 tools/skill_payload_budget.py` if you touched any `*/SKILL.md`.
3. **The `proceed` anchor tuple** in `tests/test_runtime_execution_contract.py` moves with any addition to `references/runtime-execution.md` before its anchor line; the agent that edits both re-derives it once, after its edits.
4. **Table cells.** No raw bar inside a Markdown table cell; alternations are tuples in code and words in prose.
5. **Targeted tests only.** Run the modules the card names and the modules the change reaches; never the whole suite. Modules above 200 s on this host (`tests.test_report_content_contract`, `tests.test_finding_guard`, `tests.test_runtime_execution_contract`, `tests.test_falsifiable_card_contract`, `tests.test_skill_behaviour`) go to the background with one blocking wait on a completion marker.
6. **A restarted agent** reads its worktree (`git status --short`, its own worker report) before it works.
7. **Never edit a committed report or guide.** Every `docs/audits/**` and `docs/impl-guides/**` artifact is immutable; a defect inside one is discharged by name in a reader, never by a rewrite.

---

### IMPL-1: `review-cycle` is not an orchestrator; it is a checklist a human executes, and the operator's requirement is that it be unattended. Measured over this

**Source:** docs/audits/operator-findings-20260907-1910-round-15-package.md#OP-01
**Severity/Priority:** critical
**Workstream:** A — continuous-mode.md, SKILL.md, test_continuous_mode_contract.py
**Wave:** 1
**Reasoning tier:** high
**Test baseline:** `Ran 3117 tests in 189.7s across 56 modules (0 failed)`, `python3 tools/concurrent_test_run.py`, measured at `fd6b14ef289806b6752429ebb5d07f9f39c5e2d2`

#### Context

**`review-cycle` is not an orchestrator; it is a checklist a human executes, and the operator's requirement is that it be unattended.** Measured over this session, which ran four delivery rounds end to end: **1,685 lines of hand-written scratch were executed** — guide packing, guide rendering, brief rendering, launch-script rendering, per-writer commit messages, integration, pre-checks, report rendering — against the **19 tool modules** the toolkit ships, and **185,150 B of orchestration prose was hand-authored** to feed them: 88,792 B of `round_close.py report` facts files, 72,296 B of finding prose, 15,643 B of brief paragraphs, 8,668 B of verifier and outcome briefs. Fifteen failure rows and eight decision rows were written by hand across nine commits. `wave_driver.py` (round 13) took one slice of this and is the proof the rest is takeable: it closed six recorded failure rows by construction rather than by discipline. **The remaining steps are the ones that keep breaking**, and every failure this session recorded is one of them — `F-54` and `F-55` are hand packing, `F-56` hand rendering, `F-59` a tool that cannot write its own row, `F-61` a hand-run launch reporting the wrong effort, `F-62` a route with no repair form, `F-63` a hand-written probe whose result depends on its transport. Repair shape: `review-cycle` states the steps it owns and which tool performs each, every step a round takes is either a named tool invocation or a documented operator act, and no step is session scratch; the three findings below are the first three such steps and this card is the contract they are measured against. It does not ask for the whole cycle in one round — it asks that the boundary between tool and human stop being wherever the last session happened to leave it.

#### Reading at guide time

`python3 -c "import pathlib,re;s=pathlib.Path('review-cycle/SKILL.md').read_text();tools=sorted(p.name for p in pathlib.Path('tools').glob('*.py') if p.name!='__init__.py');named=[t for t in tools if t in s];print({'tools_shipped':len(tools),'tools_review_cycle_names':len(named),'skill_states_which_tool_owns_each_step':any(re.search('step[^.]{0,120}'+w,s,re.I) for w in ('tool','performed by')),'control_skill_read':len(s)>30000})"` — run from the repository root.

Value at emission: ``{'tools_shipped': 19, 'tools_review_cycle_names': 1, 'skill_states_which_tool_owns_each_step': False, 'control_skill_read': True}``

Proxy and control: proxy: a membership test of each shipped tool's filename in the skill's text plus a bounded regex; negative control: `references/version-display.md` in place of the skill, which names no tool; negative control → ``{'tools_shipped': 19, 'tools_review_cycle_names': 0, 'skill_states_which_tool_owns_each_step': False, 'control_skill_read': False}``

#### What to do

**`review-cycle` is not an orchestrator; it is a checklist a human executes, and the operator's requirement is that it be unattended.** Measured over this session, which ran four delivery rounds end to end: **1,685 lines of hand-written scratch were executed** — guide packing, guide rendering, brief rendering, launch-script rendering, per-writer commit messages, integration, pre-checks, report rendering — against the **19 tool modules** the toolkit ships, and **185,150 B of orchestration prose was hand-authored** to feed them: 88,792 B of `round_close.py report` facts files, 72,296 B of finding prose, 15,643 B of brief paragraphs, 8,668 B of verifier and outcome briefs. Fifteen failure rows and eight decision rows were written by hand across nine commits. `wave_driver.py` (round 13) took one slice of this and is the proof the rest is takeable: it closed six recorded failure rows by construction rather than by discipline. **The remaining steps are the ones that keep breaking**, and every failure this session recorded is one of them — `F-54` and `F-55` are hand packing, `F-56` hand rendering, `F-59` a tool that cannot write its own row, `F-61` a hand-run launch reporting the wrong effort, `F-62` a route with no repair form, `F-63` a hand-written probe whose result depends on its transport. Repair shape: `review-cycle` states the steps it owns and which tool performs each, every step a round takes is either a named tool invocation or a documented operator act, and no step is session scratch; the three findings below are the first three such steps and this card is the contract they are measured against. It does not ask for the whole cycle in one round — it asks that the boundary between tool and human stop being wherever the last session happened to leave it.

2. Re-run the reading above after your change and record its output in the worker report; a reading whose command is a row probe is re-read as the row's own `Read how` cell, executed by hand, and the executed command is written into the report.

#### Scope
- Files: `references/continuous-mode.md`, `review-cycle/SKILL.md`, `tests/test_continuous_mode_contract.py`
- New files: none
- Dependencies: none

#### Definition of Done
- [ ] The card's own reading returns its target after the change (the ref's `Read how` cell, re-read)
- [ ] `python3 -m unittest tests.test_continuous_mode_contract` exits 0
- [ ] Existing tests pass
- [ ] New tests cover the change
- [ ] Linting / CI passes

#### Edge cases
- The cited row is immutable; the repair lands in the files named above, never in the report that emitted it.
- A reading that already returns its target at the base commit makes this a record-only card: record it and change nothing.

#### Test scenarios
- **Unit:** the card's own reading before and after the change, and the modules the DoD names.

#### Dependencies
- Blocked by: none
- Blocks: nothing

---

### IMPL-2: Record-only re-card of OP-02: The published release gate is the only gate this repository has ever run — no `tests.yml` run has ever executed a job — 

**Source:** docs/audits/operator-findings-20260907-1003-round-13-package.md#OP-02
**Severity/Priority:** medium
**Workstream:** A — continuous-mode.md, SKILL.md, test_continuous_mode_contract.py
**Wave:** 1
**Reasoning tier:** high
**Test baseline:** `Ran 3117 tests in 189.7s across 56 modules (0 failed)`, `python3 tools/concurrent_test_run.py`, measured at `fd6b14ef289806b6752429ebb5d07f9f39c5e2d2`

#### Context

**Delivered and measured in round 13, never closed, because that round's verification could not be admitted.** The bytes are in the tree and this round is the first that can be admitted, so this card re-measures the finding against the current tree and closes it on that reading.

**Record-only.** If the reading is at target, record it and change nothing — that is the expected outcome. If it is **not** at target, do not repair it here: this card's scope grants no file, so a repair would be work no agent line admits — the exact defect that blocked rounds 13 and 14. Report the card `blocked — not at target` with the reading pasted, and the orchestrator cards the repair in the next round.

**The published release gate is the only gate this repository has ever run — no `tests.yml` run has ever executed a job — and half of it is Node work belonging to the extracted skill (E-02).** Repair shape: `npm ci`, the six-command `npm audit` evidence chain, `npm run test`, `npm run test:coverage`, `npm run format:check` and `npm run lint` leave the block together with their Node-22 preconditions, the browser-executable resolution and the two named time budgets; what remains is Python, ruff, mypy and shellcheck.

#### Reading at guide time

`python3 -c "import pathlib,re;c=pathlib.Path('CLAUDE.md').read_text();i=c.index('## Quality gates');j=c.index(chr(10)+'## ',i+5);b=c[i:j];print({'npm_commands_in_the_published_block':len(re.findall(r'^npm ',b,re.M)),'block_names_node_22':'Node 22' in b,'control_block_read':len(b)>1500})"` — run from the repository root.

Value at emission: ``{'npm_commands_in_the_published_block': 0, 'block_names_node_22': False, 'control_block_read': True}``

Proxy and control: proxy: a line-anchored regex for `npm ` and a substring, both inside the sliced block; negative control: the `## Conventions` section in place of `## Quality gates`; negative control → ``{'npm_commands_in_the_published_block': 0, 'block_names_node_22': False, 'control_block_read': True}``

#### What to do

1. Re-run the finding's own `Read how` above against the current tree and paste its exact output into the worker report. Change no bytes. If the reading is not at target, report `blocked — not at target` with the output; do not edit any file.

2. Re-run the reading above after your change and record its output in the worker report; a reading whose command is a row probe is re-read as the row's own `Read how` cell, executed by hand, and the executed command is written into the report.

#### Scope
- Files: none
- New files: none
- Dependencies: none

#### Definition of Done
- [ ] The card's own reading returns its target after the change (the ref's `Read how` cell, re-read)
- [ ] `python3 -m unittest tests.test_version_consistency` exits 0
- [ ] Existing tests pass
- [ ] New tests cover the change
- [ ] Linting / CI passes

#### Edge cases
- The cited row is immutable; the repair lands in the files named above, never in the report that emitted it.
- A reading that already returns its target at the base commit makes this a record-only card: record it and change nothing.

#### Test scenarios
- **Unit:** the card's own reading before and after the change, and the modules the DoD names.

#### Dependencies
- Blocked by: none
- Blocks: nothing

---

### IMPL-3: Record-only re-card of OP-06: The prototype implementation package is evidence entering `/impl-guide`, and its only documented producer is the directo

**Source:** docs/audits/operator-findings-20260907-1003-round-13-package.md#OP-06
**Severity/Priority:** medium
**Workstream:** A — continuous-mode.md, SKILL.md, test_continuous_mode_contract.py
**Wave:** 1
**Reasoning tier:** high
**Test baseline:** `Ran 3117 tests in 189.7s across 56 modules (0 failed)`, `python3 tools/concurrent_test_run.py`, measured at `fd6b14ef289806b6752429ebb5d07f9f39c5e2d2`

#### Context

**Delivered and measured in round 13, never closed, because that round's verification could not be admitted.** The bytes are in the tree and this round is the first that can be admitted, so this card re-measures the finding against the current tree and closes it on that reading.

**Record-only.** If the reading is at target, record it and change nothing — that is the expected outcome. If it is **not** at target, do not repair it here: this card's scope grants no file, so a repair would be work no agent line admits — the exact defect that blocked rounds 13 and 14. Report the card `blocked — not at target` with the reading pasted, and the orchestrator cards the repair in the next round.

**The prototype implementation package is evidence entering `/impl-guide`, and its only documented producer is the directory that leaves (E-06).** Repair shape: `/impl-guide --package-root … --package …` still admits a validated `IMPLEMENTATION_READY` package; `references/prototype-implementation-package.md` says the packages now come from the split repository and names it, so the consumer half is intact and points outward instead of inward.

#### Reading at guide time

`python3 -c "import pathlib;r=pathlib.Path('references/prototype-implementation-package.md').read_text();g=pathlib.Path('impl-guide/SKILL.md').read_text();print({'package_reference_names_the_split_repository':'design-prototype-skill' in r,'impl_guide_keeps_the_package_route':'--package-root' in g,'control_reference_read':len(r)>2000})"` — run from the repository root.

Value at emission: ``{'package_reference_names_the_split_repository': True, 'impl_guide_keeps_the_package_route': True, 'control_reference_read': True}``

Proxy and control: proxy: two substrings; negative control: `version.txt` in place of the reference; negative control → ``{'package_reference_names_the_split_repository': False, 'impl_guide_keeps_the_package_route': True, 'control_reference_read': False}``

#### What to do

1. Re-run the finding's own `Read how` above against the current tree and paste its exact output into the worker report. Change no bytes. If the reading is not at target, report `blocked — not at target` with the output; do not edit any file.

2. Re-run the reading above after your change and record its output in the worker report; a reading whose command is a row probe is re-read as the row's own `Read how` cell, executed by hand, and the executed command is written into the report.

#### Scope
- Files: none
- New files: none
- Dependencies: none

#### Definition of Done
- [ ] The card's own reading returns its target after the change (the ref's `Read how` cell, re-read)
- [ ] `python3 -m unittest tests.test_version_consistency` exits 0
- [ ] Existing tests pass
- [ ] New tests cover the change
- [ ] Linting / CI passes

#### Edge cases
- The cited row is immutable; the repair lands in the files named above, never in the report that emitted it.
- A reading that already returns its target at the base commit makes this a record-only card: record it and change nothing.

#### Test scenarios
- **Unit:** the card's own reading before and after the change, and the modules the DoD names.

#### Dependencies
- Blocked by: none
- Blocks: nothing

---

### IMPL-4: Record-only re-card of OP-10: A `Value at emission` whose command exited non-zero or printed nothing is a refusal, and the renderer wrote it into a ca

**Source:** docs/audits/operator-findings-20260907-1003-round-13-package.md#OP-10
**Severity/Priority:** medium
**Workstream:** A — continuous-mode.md, SKILL.md, test_continuous_mode_contract.py
**Wave:** 1
**Reasoning tier:** high
**Test baseline:** `Ran 3117 tests in 189.7s across 56 modules (0 failed)`, `python3 tools/concurrent_test_run.py`, measured at `fd6b14ef289806b6752429ebb5d07f9f39c5e2d2`

#### Context

**Delivered and measured in round 13, never closed, because that round's verification could not be admitted.** The bytes are in the tree and this round is the first that can be admitted, so this card re-measures the finding against the current tree and closes it on that reading.

**Record-only.** If the reading is at target, record it and change nothing — that is the expected outcome. If it is **not** at target, do not repair it here: this card's scope grants no file, so a repair would be work no agent line admits — the exact defect that blocked rounds 13 and 14. Report the card `blocked — not at target` with the reading pasted, and the orchestrator cards the repair in the next round.

**A `Value at emission` whose command exited non-zero or printed nothing is a refusal, and the renderer wrote it into a card as if it were a value (`F-39`, E-10).** Two cards of the round-12 guide carry exactly that: `IMPL-53`'s cell reads ``(exit 1, no stdout)`` and its sibling's is empty, so the verifier had nothing to compare against and both had to be re-derived by hand. Repair shape: the renderer refuses a cell whose command exited non-zero or produced no stdout, naming the card and quoting the exit status; `references/review-lifecycle.md` states that a non-executing reading is a defect of the finding, not of the implementation; the two round-12 cards are the reader's fixtures.

#### Reading at guide time

`python3 -c "import pathlib,re;r=pathlib.Path('references/review-lifecycle.md').read_text();t=pathlib.Path('tests/test_falsifiable_card_contract.py').read_text();print({'lifecycle_says_a_non_executing_reading_is_a_refusal':any(re.search('Value at emission[^.]{0,300}'+w,r,re.S+re.I) for w in ('refusal','did not execute')),'a_reader_refuses_a_non_executing_value_cell':any(w in t for w in ('no stdout','exited non-zero')),'control_reference_read':len(r)>20000})"` — run from the repository root.

Value at emission: ``{'lifecycle_says_a_non_executing_reading_is_a_refusal': True, 'a_reader_refuses_a_non_executing_value_cell': True, 'control_reference_read': True}``

Proxy and control: proxy: a bounded regex over the rubric and a literal-alternation regex over the reader; negative control: `references/version-display.md` in place of the rubric; negative control → ``{'lifecycle_says_a_non_executing_reading_is_a_refusal': False, 'a_reader_refuses_a_non_executing_value_cell': False, 'control_reference_read': False}``

#### What to do

1. Re-run the finding's own `Read how` above against the current tree and paste its exact output into the worker report. Change no bytes. If the reading is not at target, report `blocked — not at target` with the output; do not edit any file.

2. Re-run the reading above after your change and record its output in the worker report; a reading whose command is a row probe is re-read as the row's own `Read how` cell, executed by hand, and the executed command is written into the report.

#### Scope
- Files: none
- New files: none
- Dependencies: none

#### Definition of Done
- [ ] The card's own reading returns its target after the change (the ref's `Read how` cell, re-read)
- [ ] `python3 -m unittest tests.test_version_consistency` exits 0
- [ ] Existing tests pass
- [ ] New tests cover the change
- [ ] Linting / CI passes

#### Edge cases
- The cited row is immutable; the repair lands in the files named above, never in the report that emitted it.
- A reading that already returns its target at the base commit makes this a record-only card: record it and change nothing.

#### Test scenarios
- **Unit:** the card's own reading before and after the change, and the modules the DoD names.

#### Dependencies
- Blocked by: none
- Blocks: nothing

---

### IMPL-5: Record-only re-card of OP-14: One post-rule implementation report carries fifteen `## Probe results` rows and not one of them is the canonical v1 payl

**Source:** docs/audits/operator-findings-20260907-1003-round-13-package.md#OP-14
**Severity/Priority:** medium
**Workstream:** A — continuous-mode.md, SKILL.md, test_continuous_mode_contract.py
**Wave:** 1
**Reasoning tier:** high
**Test baseline:** `Ran 3117 tests in 189.7s across 56 modules (0 failed)`, `python3 tools/concurrent_test_run.py`, measured at `fd6b14ef289806b6752429ebb5d07f9f39c5e2d2`

#### Context

**Delivered and measured in round 13, never closed, because that round's verification could not be admitted.** The bytes are in the tree and this round is the first that can be admitted, so this card re-measures the finding against the current tree and closes it on that reading.

**Record-only.** If the reading is at target, record it and change nothing — that is the expected outcome. If it is **not** at target, do not repair it here: this card's scope grants no file, so a repair would be work no agent line admits — the exact defect that blocked rounds 13 and 14. Report the card `blocked — not at target` with the reading pasted, and the orchestrator cards the repair in the next round.

**One post-rule implementation report carries fifteen `## Probe results` rows and not one of them is the canonical v1 payload, and the sweep that would catch it asserts over an empty set on a clean tree (E-14).** `docs/impl-guides/merged-review-v5-impl-guide-20260901-1818-impl-report-20260904-0424.md` was added at `fa057b88b4dd84e2b52fd61927abc6fd986907f2`, fifteen days after `PAYLOAD_EVIDENCE_RULE_COMMIT` `0345360d`. Eleven rows fail as `payload is absent or is not the canonical v1 representation` and four as `payload has an unmatched Markdown code delimiter`. This is not a legacy format: of 56 post-rule implementation reports exactly this one violates, while thirteen carry the canonical prefix — among them the same guide's next report, written twenty-one minutes later. It is invisible on a clean tree because `narrow_to_unsettled(post, settled_report_paths())` empties the corpus, and it **fails the gate in every future round that legitimately edits `references/finding_guard.py`, `tests/contract_support.py` or `tests/test_report_content_contract.py`** — met twice already. Repair shape, exactly the `EMPTY_PROBE_TABLE_PROSE_CLAIM_EXCEPTIONS` precedent: `NONCANONICAL_PAYLOAD_ROW_EXCEPTIONS` keyed by that exact path, recording the fifteen violation strings verbatim and the adding commit; a `payload_violations_discharged` predicate consumed at the one place the sweep asserts; a bijection test in the shape of `test_every_recorded_probe_waiver_still_names_a_live_defect` that fails on a stale entry, on an undischarged live violator, and on a recorded list that is not exactly the report's current one. **Never** a widened `decode_probe_payload`, a relaxed `report_payload_violations`, an edited report, or a moved rule commit.

#### Reading at guide time

`python3 -c "import sys;sys.path.insert(0,'.');import tests.test_report_content_contract_2 as M;import pathlib;p='docs/impl-guides/merged-review-v5-impl-guide-20260901-1818-impl-report-20260904-0424.md';v=M.report_payload_violations(pathlib.Path(p).read_text(),'implementation');d=getattr(M,'NONCANONICAL_PAYLOAD_ROW_EXCEPTIONS',{});print({'violating_rows':len(v),'discharged_by_name':p in d,'recorded_discharges':len(d)})"` — run from the repository root.

Value at emission: ``{'violating_rows': 15, 'discharged_by_name': True, 'recorded_discharges': 1}``

Proxy and control: exact: the shipped decoder run over the report's own bytes plus a dict membership, no proxy

#### What to do

1. Re-run the finding's own `Read how` above against the current tree and paste its exact output into the worker report. Change no bytes. If the reading is not at target, report `blocked — not at target` with the output; do not edit any file.

2. Re-run the reading above after your change and record its output in the worker report; a reading whose command is a row probe is re-read as the row's own `Read how` cell, executed by hand, and the executed command is written into the report.

#### Scope
- Files: none
- New files: none
- Dependencies: none

#### Definition of Done
- [ ] The card's own reading returns its target after the change (the ref's `Read how` cell, re-read)
- [ ] `python3 -m unittest tests.test_version_consistency` exits 0
- [ ] Existing tests pass
- [ ] New tests cover the change
- [ ] Linting / CI passes

#### Edge cases
- The cited row is immutable; the repair lands in the files named above, never in the report that emitted it.
- A reading that already returns its target at the base commit makes this a record-only card: record it and change nothing.

#### Test scenarios
- **Unit:** the card's own reading before and after the change, and the modules the DoD names.

#### Dependencies
- Blocked by: none
- Blocks: nothing

---

### IMPL-6: Record-only re-card of OP-18: A repair set that spans waves can be implemented, gated and shipped green, and then never verified: protected admission 

**Source:** docs/audits/operator-findings-20260907-1003-round-13-package.md#OP-18
**Severity/Priority:** critical
**Workstream:** A — continuous-mode.md, SKILL.md, test_continuous_mode_contract.py
**Wave:** 1
**Reasoning tier:** high
**Test baseline:** `Ran 3117 tests in 189.7s across 56 modules (0 failed)`, `python3 tools/concurrent_test_run.py`, measured at `fd6b14ef289806b6752429ebb5d07f9f39c5e2d2`

#### Context

**Delivered and measured in round 13, never closed, because that round's verification could not be admitted.** The bytes are in the tree and this round is the first that can be admitted, so this card re-measures the finding against the current tree and closes it on that reading.

**Record-only.** If the reading is at target, record it and change nothing — that is the expected outcome. If it is **not** at target, do not repair it here: this card's scope grants no file, so a repair would be work no agent line admits — the exact defect that blocked rounds 13 and 14. Report the card `blocked — not at target` with the reading pasted, and the orchestrator cards the repair in the next round.

**A repair set that spans waves can be implemented, gated and shipped green, and then never verified: protected admission is unreachable for it by construction (E-18, measured end to end by this round's own repair and independently by its blocked verifier).** Three facts, each measured. **First**, `IMPL-60` and `IMPL-62` are wave 3's Agent 18's and are closed entirely by Agent 4's one cell rewrite in wave 1 — their own readings were already at target and their scope files need no byte — so `declare --wave 3 --cards IMPL-60,IMPL-62` would demand a wave-3 launch call, and a writer launched with nothing to write is exactly what `IV-03` punished. **Second**, `collect --wave N --cards …` refuses every subset against the shared integration head with `admitted tree changed paths differ from terminal writer union`, because each subset's union is a proper subset of the integrated diff; the undocumented escape is to pass each wave subset's **own** producing head as `--admitted-head`, which makes both collects and both wave gates exit 0. **Third, and this is what makes it critical:** `admitted_state` pins `head = git rev-parse HEAD` and takes exactly **one** `--collected`, while `generate_round` selects agents by `agent.wave == wave` **before** the `--cards` filter. No single collection can therefore cover a cross-wave repair's writers, no `state.json` can be produced, and `protected_runtime_record.py --state` has no input. The fresh verifier measured this four ways and returned `PRE-ADMISSION BLOCKED` with the missing coordinate named (`admitted_writer_rows`), having read no implementation meaning at all; `collect --wave 1` over the full repair subset returns verbatim `card subset names cards outside wave 1: ['IMPL-50', 'IMPL-53', 'IMPL-60', 'IMPL-62']`. The skill's own repair route — a refusal is repaired by a capture to HEAD and a re-collect before launch — is unavailable: the capture exists and the re-collect cannot be expressed. Repair shape: `collect` and `admitted-state` accept a repair subset that spans waves — a card-set-scoped selection rather than a wave-scoped one, and more than one `--collected` where the round produced more than one; the contract names the cross-wave form, the per-wave admitted head and the integration capture's disposition beside the wave and `--cards` forms; a card the repair closes **without its own writer** is declared as such with the exact sibling card whose bytes close it and admitted without a launch record; `start-impl`'s repair admission says so; readers pin each. The round-12 repair is the fixture, and this card landing is what lets its verification be re-run.

#### Reading at guide time

`python3 -c "import ast,pathlib,re;r=pathlib.Path('references/runtime-execution.md').read_text();i=r.index('### Generated round inputs');sec=r[i:i+12000];s=pathlib.Path('start-impl/SKILL.md').read_text();e=pathlib.Path('tools/round_evidence.py').read_text();print({'contract_describes_a_sibling_closed_repair_card':any(re.search('sibling[^.]{0,300}'+w,sec,re.S+re.I) for w in ('closure','closes','without its own writer')),'start_impl_describes_it':any(re.search('sibling[^.]{0,300}'+w,s,re.S+re.I) for w in ('closure','closes')),'admitted_state_accepts_more_than_one_collection':e.count('action=' + chr(34) + 'append' + chr(34)) > 0 and 'collected' in e,'control_section_read':len(sec)>2000})"` — run from the repository root.

Value at emission: ``{'contract_describes_a_sibling_closed_repair_card': True, 'start_impl_describes_it': True, 'admitted_state_accepts_more_than_one_collection': True, 'control_section_read': True}``

Proxy and control: proxy: two bounded regexes over the contract section and the skill, plus an argparse-action probe over the tool; negative control: `references/version-display.md` in place of all three subjects; negative control → ``{'contract_describes_a_sibling_closed_repair_card': False, 'start_impl_describes_it': False, 'admitted_state_accepts_more_than_one_collection': False, 'control_section_read': False}``

#### What to do

1. Re-run the finding's own `Read how` above against the current tree and paste its exact output into the worker report. Change no bytes. If the reading is not at target, report `blocked — not at target` with the output; do not edit any file.

2. Re-run the reading above after your change and record its output in the worker report; a reading whose command is a row probe is re-read as the row's own `Read how` cell, executed by hand, and the executed command is written into the report.

#### Scope
- Files: none
- New files: none
- Dependencies: none

#### Definition of Done
- [ ] The card's own reading returns its target after the change (the ref's `Read how` cell, re-read)
- [ ] `python3 -m unittest tests.test_version_consistency` exits 0
- [ ] Existing tests pass
- [ ] New tests cover the change
- [ ] Linting / CI passes

#### Edge cases
- The cited row is immutable; the repair lands in the files named above, never in the report that emitted it.
- A reading that already returns its target at the base commit makes this a record-only card: record it and change nothing.

#### Test scenarios
- **Unit:** the card's own reading before and after the change, and the modules the DoD names.

#### Dependencies
- Blocked by: none
- Blocks: nothing

---

### IMPL-7: Record-only re-card of OP-02: A card whose subject only exists after a sibling card's removal cannot be measured in its own worktree, and the four wav

**Source:** docs/audits/operator-findings-20260907-1545-round-14-package.md#OP-02
**Severity/Priority:** medium
**Workstream:** A — continuous-mode.md, SKILL.md, test_continuous_mode_contract.py
**Wave:** 1
**Reasoning tier:** high
**Test baseline:** `Ran 3117 tests in 189.7s across 56 modules (0 failed)`, `python3 tools/concurrent_test_run.py`, measured at `fd6b14ef289806b6752429ebb5d07f9f39c5e2d2`

#### Context

**Delivered and measured in round 14, never closed, because that round's verification could not be admitted.** The bytes are in the tree and this round is the first that can be admitted, so this card re-measures the finding against the current tree and closes it on that reading.

**Record-only.** If the reading is at target, record it and change nothing — that is the expected outcome. If it is **not** at target, do not repair it here: this card's scope grants no file, so a repair would be work no agent line admits — the exact defect that blocked rounds 13 and 14. Report the card `blocked — not at target` with the reading pasted, and the orchestrator cards the repair in the next round.

**A card whose subject only exists after a sibling card's removal cannot be measured in its own worktree, and the four wave relations do not see it (`F-55`).** Round 13 packed `IMPL-1` (delete `design-prototype/`) beside `IMPL-7` and `IMPL-8` (correct every module that reads it) because their file sets are disjoint, which is the only relation the packer can see. In an isolated worktree the deletion has not happened, so both writers stopped at `DoD 4/5` and said so precisely — `not met tree-wide`, `cannot from files I own alone` — and eleven tests were red only at the integrated head, costing two extra repair launches inside one wave. The third relation already forces the *create* case into the same agent; the remove case is its mirror and needs the opposite answer, because a later wave is exactly what makes the subject exist. Repair shape: a **fifth wave relation** — a card whose subject only exists after a sibling card's removal takes a later wave — stated beside the four, derived by the same reader, with round 13's wave 1 as its fixture.

#### Reading at guide time

`python3 -c "import pathlib,re;g=pathlib.Path('impl-guide/SKILL.md').read_text();t=pathlib.Path('tests/test_runtime_execution_contract.py').read_text();i=g.find('### Step 4');sec=g[i:i+14000] if i>0 else '';print({'step_four_states_a_removal_relation':any(re.search('remov[^.]{0,200}'+w,sec,re.S+re.I) for w in ('later wave','subsequent wave')),'reader_derives_a_removal_relation':'removal' in t and 'relation' in t,'control_section_read':len(sec)>4000})"` — run from the repository root.

Value at emission: ``{'step_four_states_a_removal_relation': True, 'reader_derives_a_removal_relation': True, 'control_section_read': True}``

Proxy and control: proxy: a bounded regex over the sliced relation section and a substring over the reader; negative control: the skill's opening 8,000 bytes in place of the relation section; negative control → ``{'step_four_states_a_removal_relation': False, 'reader_derives_a_removal_relation': True, 'control_section_read': False}``

#### What to do

1. Re-run the finding's own `Read how` above against the current tree and paste its exact output into the worker report. Change no bytes. If the reading is not at target, report `blocked — not at target` with the output; do not edit any file.

2. Re-run the reading above after your change and record its output in the worker report; a reading whose command is a row probe is re-read as the row's own `Read how` cell, executed by hand, and the executed command is written into the report.

#### Scope
- Files: none
- New files: none
- Dependencies: none

#### Definition of Done
- [ ] The card's own reading returns its target after the change (the ref's `Read how` cell, re-read)
- [ ] `python3 -m unittest tests.test_version_consistency` exits 0
- [ ] Existing tests pass
- [ ] New tests cover the change
- [ ] Linting / CI passes

#### Edge cases
- The cited row is immutable; the repair lands in the files named above, never in the report that emitted it.
- A reading that already returns its target at the base commit makes this a record-only card: record it and change nothing.

#### Test scenarios
- **Unit:** the card's own reading before and after the change, and the modules the DoD names.

#### Dependencies
- Blocked by: none
- Blocks: nothing

---

### IMPL-8: Record-only re-card of OP-06: `round_close.py stage-row` builds a five-column row for a four-column register, so the tool the close is supposed to run

**Source:** docs/audits/operator-findings-20260907-1545-round-14-package.md#OP-06
**Severity/Priority:** high
**Workstream:** A — continuous-mode.md, SKILL.md, test_continuous_mode_contract.py
**Wave:** 1
**Reasoning tier:** high
**Test baseline:** `Ran 3117 tests in 189.7s across 56 modules (0 failed)`, `python3 tools/concurrent_test_run.py`, measured at `fd6b14ef289806b6752429ebb5d07f9f39c5e2d2`

#### Context

**Delivered and measured in round 14, never closed, because that round's verification could not be admitted.** The bytes are in the tree and this round is the first that can be admitted, so this card re-measures the finding against the current tree and closes it on that reading.

**Record-only.** If the reading is at target, record it and change nothing — that is the expected outcome. If it is **not** at target, do not repair it here: this card's scope grants no file, so a repair would be work no agent line admits — the exact defect that blocked rounds 13 and 14. Report the card `blocked — not at target` with the reading pasted, and the orchestrator cards the repair in the next round.

**`round_close.py stage-row` builds a five-column row for a four-column register, so the tool the close is supposed to run cannot write any row at all (`F-59`).** Round 12's `IMPL-15` removed the register's `Note` column (repairing `pragmatic-review-report-v2.md#CR-05`); `stage_row` still appends `(guide, implementation, verification, outcome, note)` with `--note` a required argument. Measured at round 13's close: `--note ""` returns `round close blocked: stage-row: the register's table has 4 columns, the row has 5`, and no value of `--note` makes it four. Two cards of one round, in two agents of one wave, one removing a column the other still writes — neither writer could have seen it, because each was correct in its own worktree. The bounded-status check the same round added is what surfaced it, by refusing a bare path first. Repair shape: `stage_row` derives its cells from the register's own header rather than a fixed tuple, `--note` goes with the column it named, and a fixture drives a four-column register end to end.

#### Reading at guide time

`python3 -c "import ast,pathlib;src=pathlib.Path('tools/round_close.py').read_text();t=ast.parse(src);fn=[n for n in ast.walk(t) if isinstance(n,ast.FunctionDef) and n.name=='stage_row'];args=[a.arg for a in fn[0].args.kwonlyargs] if fn else [];print({'stage_row_kwargs':args,'takes_a_note_column':'note' in args,'derives_cells_from_the_header':'STAGE_HEADER' in src and 'zip(' in src})"` — run from the repository root.

Value at emission: ``{'stage_row_kwargs': ['stages', 'guide', 'implementation', 'verification', 'outcome'], 'takes_a_note_column': False, 'derives_cells_from_the_header': True}``

Proxy and control: exact: an AST read of the function's own signature plus two substring probes over the module, no proxy

#### What to do

1. Re-run the finding's own `Read how` above against the current tree and paste its exact output into the worker report. Change no bytes. If the reading is not at target, report `blocked — not at target` with the output; do not edit any file.

2. Re-run the reading above after your change and record its output in the worker report; a reading whose command is a row probe is re-read as the row's own `Read how` cell, executed by hand, and the executed command is written into the report.

#### Scope
- Files: none
- New files: none
- Dependencies: none

#### Definition of Done
- [ ] The card's own reading returns its target after the change (the ref's `Read how` cell, re-read)
- [ ] `python3 -m unittest tests.test_version_consistency` exits 0
- [ ] Existing tests pass
- [ ] New tests cover the change
- [ ] Linting / CI passes

#### Edge cases
- The cited row is immutable; the repair lands in the files named above, never in the report that emitted it.
- A reading that already returns its target at the base commit makes this a record-only card: record it and change nothing.

#### Test scenarios
- **Unit:** the card's own reading before and after the change, and the modules the DoD names.

#### Dependencies
- Blocked by: none
- Blocks: nothing

---

### IMPL-9: Record-only re-card of IV-02: the IMPL-5 shard split moved 45 symbols named by committed artifacts into a sibling module with no re-export, breaking 4

**Source:** docs/impl-guides/operator-findings-20260906-1952-round-12-package-impl-guide-20260906-2147-verify-report-20260907-0845.md#IV-02
**Severity/Priority:** ⚠️ med.
**Workstream:** A — continuous-mode.md, SKILL.md, test_continuous_mode_contract.py
**Wave:** 1
**Reasoning tier:** high
**Test baseline:** `Ran 3117 tests in 189.7s across 56 modules (0 failed)`, `python3 tools/concurrent_test_run.py`, measured at `fd6b14ef289806b6752429ebb5d07f9f39c5e2d2`

#### Context

**Delivered and measured in round 13, never closed, because that round's verification could not be admitted.** The bytes are in the tree and this round is the first that can be admitted, so this card re-measures the finding against the current tree and closes it on that reading.

**Record-only.** If the reading is at target, record it and change nothing — that is the expected outcome. If it is **not** at target, do not repair it here: this card's scope grants no file, so a repair would be work no agent line admits — the exact defect that blocked rounds 13 and 14. Report the card `blocked — not at target` with the reading pasted, and the orchestrator cards the repair in the next round.

Emitted by round 12's verification and delivered in round 13.

#### Reading at guide time

`python3 -c "import pathlib,re;t=pathlib.Path('docs/impl-guides/operator-findings-20260906-1952-round-12-package-impl-guide-20260906-2147-verify-report-20260907-0845.md').read_text();m=re.search(r'^' + re.escape('| ' + chr(96) + 'docs/impl-guides/operator-findings-20260906-1952-round-12-package-impl-guide-20260906-2147-verify-report-20260907-0845.md#IV-02' + chr(96) + ' |') + r'(.*)$',t,re.M);cells=[c.strip() for c in m.group(1).strip().strip(chr(124)).split(chr(124))] if m else [];print({'effects_row_cells':len(cells),'source_row_present':bool(m)})"` — run from the repository root.

Value at emission: ``{'effects_row_cells': 3, 'source_row_present': True}``

#### What to do

1. Re-run the finding's own `Read how` above against the current tree and paste its exact output into the worker report. Change no bytes. If the reading is not at target, report `blocked — not at target` with the output; do not edit any file.

2. Re-run the reading above after your change and record its output in the worker report; a reading whose command is a row probe is re-read as the row's own `Read how` cell, executed by hand, and the executed command is written into the report.

#### Scope
- Files: none
- New files: none
- Dependencies: none

#### Definition of Done
- [ ] The card's own reading returns its target after the change (the ref's `Read how` cell, re-read)
- [ ] `python3 -m unittest tests.test_version_consistency` exits 0
- [ ] Existing tests pass
- [ ] New tests cover the change
- [ ] Linting / CI passes

#### Edge cases
- The cited row is immutable; the repair lands in the files named above, never in the report that emitted it.
- A reading that already returns its target at the base commit makes this a record-only card: record it and change nothing.

#### Test scenarios
- **Unit:** the card's own reading before and after the change, and the modules the DoD names.

#### Dependencies
- Blocked by: none
- Blocks: nothing

---

### IMPL-10: An admission refusal is a wall with no repair in it, and that inverts the toolkit's purpose: it stops implementation instead of easing it. Measured ov

**Source:** docs/audits/operator-findings-20260907-1910-round-15-package.md#OP-02
**Severity/Priority:** critical
**Workstream:** B — runtime-execution.md, test_round_evidence.py, round_evidence.py
**Wave:** 1
**Reasoning tier:** high
**Test baseline:** `Ran 3117 tests in 189.7s across 56 modules (0 failed)`, `python3 tools/concurrent_test_run.py`, measured at `fd6b14ef289806b6752429ebb5d07f9f39c5e2d2`

#### Context

**An admission refusal is a wall with no repair in it, and that inverts the toolkit's purpose: it stops implementation instead of easing it.** Measured over two consecutive rounds: 55 cards delivered, both trees green (3,102 then 3,117 tests, 0 failed), and **zero findings closed**, because `collect` refused with a one-line symptom — `writer 'x' changed outside guide ownership: [...]`, `admitted tree changed paths differ from terminal writer union` — that arrives after the guide is immutable, names no repair, and has no route onward. The guarantee the gate protects is worth keeping: a verdict must rest on evidence that every byte was produced by an admitted writer. What is wrong is the **shape** of the refusal, in three separable ways, and each has its own repair. **(a) Diagnose rather than refuse:** `collect` gains `--diagnose`, which on refusal emits a structured record naming the writer, the unadmitted paths, the cards whose instructions name them, and the exact minimal edit — which agent line, which `#### Scope` — that would admit them. **(b) Refuse where it is still repairable:** the cause is knowable at guide time, so a guide's own admission runs a dry-run collection over the plan alone, with no writers, and refuses the **guide** rather than the round. **(c) Write the feedback down:** every admission refusal appends its diagnosis to the run's failure register by the same route a human would, so the loop's own correction is recorded rather than remembered. None of the three weakens admission; all three move the refusal to where it can still be acted on.

#### Reading at guide time

`python3 -c "import ast,pathlib;src=pathlib.Path('tools/round_evidence.py').read_text();t=ast.parse(src);fns={n.name for n in ast.walk(t) if isinstance(n,ast.FunctionDef)};print({'collect_has_a_diagnose_mode':'--diagnose' in src,'refusal_names_a_repair':'minimal edit' in src or 'would admit' in src,'a_guide_time_dry_run_exists':any('dry_run' in f or 'plan_admission' in f for f in fns),'functions_read':len(fns)})"` — run from the repository root.

Value at emission: ``{'collect_has_a_diagnose_mode': False, 'refusal_names_a_repair': False, 'a_guide_time_dry_run_exists': False, 'functions_read': 17}``

Proxy and control: proxy: two literal substrings and an AST function-name scan over the tool's own source; negative control: the same scan over `tools/gate_depth.py`, which owns none of this; negative control → ``{'collect_has_a_diagnose_mode': False, 'refusal_names_a_repair': False, 'a_guide_time_dry_run_exists': False, 'functions_read': 12}``

#### What to do

**An admission refusal is a wall with no repair in it, and that inverts the toolkit's purpose: it stops implementation instead of easing it.** Measured over two consecutive rounds: 55 cards delivered, both trees green (3,102 then 3,117 tests, 0 failed), and **zero findings closed**, because `collect` refused with a one-line symptom — `writer 'x' changed outside guide ownership: [...]`, `admitted tree changed paths differ from terminal writer union` — that arrives after the guide is immutable, names no repair, and has no route onward. The guarantee the gate protects is worth keeping: a verdict must rest on evidence that every byte was produced by an admitted writer. What is wrong is the **shape** of the refusal, in three separable ways, and each has its own repair. **(a) Diagnose rather than refuse:** `collect` gains `--diagnose`, which on refusal emits a structured record naming the writer, the unadmitted paths, the cards whose instructions name them, and the exact minimal edit — which agent line, which `#### Scope` — that would admit them. **(b) Refuse where it is still repairable:** the cause is knowable at guide time, so a guide's own admission runs a dry-run collection over the plan alone, with no writers, and refuses the **guide** rather than the round. **(c) Write the feedback down:** every admission refusal appends its diagnosis to the run's failure register by the same route a human would, so the loop's own correction is recorded rather than remembered. None of the three weakens admission; all three move the refusal to where it can still be acted on.

2. Re-run the reading above after your change and record its output in the worker report; a reading whose command is a row probe is re-read as the row's own `Read how` cell, executed by hand, and the executed command is written into the report.

#### Scope
- Files: `references/runtime-execution.md`, `tests/test_round_evidence.py`, `tools/round_evidence.py`
- New files: none
- Dependencies: none

#### Definition of Done
- [ ] The card's own reading returns its target after the change (the ref's `Read how` cell, re-read)
- [ ] `python3 -m unittest tests.test_round_evidence` exits 0
- [ ] Existing tests pass
- [ ] New tests cover the change
- [ ] Linting / CI passes

#### Edge cases
- The cited row is immutable; the repair lands in the files named above, never in the report that emitted it.
- A reading that already returns its target at the base commit makes this a record-only card: record it and change nothing.

#### Test scenarios
- **Unit:** the card's own reading before and after the change, and the modules the DoD names.

#### Dependencies
- Blocked by: none
- Blocks: nothing

---

### IMPL-11: Record-only re-card of OP-04: `TARGET_EXEMPTIONS`'s single entry is `design-prototype`, and `stale_exemptions` fails the run on an entry whose skill h

**Source:** docs/audits/operator-findings-20260907-1003-round-13-package.md#OP-04
**Severity/Priority:** medium
**Workstream:** B — runtime-execution.md, test_round_evidence.py, round_evidence.py
**Wave:** 1
**Reasoning tier:** high
**Test baseline:** `Ran 3117 tests in 189.7s across 56 modules (0 failed)`, `python3 tools/concurrent_test_run.py`, measured at `fd6b14ef289806b6752429ebb5d07f9f39c5e2d2`

#### Context

**Delivered and measured in round 13, never closed, because that round's verification could not be admitted.** The bytes are in the tree and this round is the first that can be admitted, so this card re-measures the finding against the current tree and closes it on that reading.

**Record-only.** If the reading is at target, record it and change nothing — that is the expected outcome. If it is **not** at target, do not repair it here: this card's scope grants no file, so a repair would be work no agent line admits — the exact defect that blocked rounds 13 and 14. Report the card `blocked — not at target` with the reading pasted, and the orchestrator cards the repair in the next round.

**`TARGET_EXEMPTIONS`'s single entry is `design-prototype`, and `stale_exemptions` fails the run on an entry whose skill has dropped back under the target — an entry whose skill no longer exists fails it too (E-04).** The recorded reason for the 43,900 B target is itself written around that entry: the number sits deliberately 42 B below the cliff where the exemption goes stale. **The re-derivation is not cosmetic and this round needs it.** With the exemption's skill gone the largest surviving skill is `start-impl/SKILL.md` at 43,350 B, which leaves **550 B** of headroom — and two findings of this very package (`OP-08` and `OP-18`) add text to that same file, so a target left at 43,900 blocks them and would push a writer to trim its own deliverable to fit. Repair shape: the entry goes; the target is re-derived by the formula the file itself records — largest surviving skill x 1.10, rounded up to the next 1,000 B, so 43,350 x 1.10 = 47,685 → **48,000** — with the derivation, the alternative that was weighed (holding 43,900 and its 550 B) and the reason it was rejected recorded beside `TARGET_BYTES` where the previous two raises are. `HARD_CAP_BYTES` stays 50,000 with no waivers, and `tests.test_version_consistency` stays green because `CLAUDE.md`'s figure moves with it.

#### Reading at guide time

`python3 -c "import sys,pathlib;sys.path.insert(0,'.');import tools.skill_payload_budget as B;sk=sorted(((p.stat().st_size,str(p)) for p in pathlib.Path('.').glob('*/SKILL.md')),reverse=True);ne=[x for x in sk if x[1].split('/')[0] not in B.TARGET_EXEMPTIONS];print({'target_exemptions':len(B.TARGET_EXEMPTIONS),'exempt_names':sorted(B.TARGET_EXEMPTIONS),'target_bytes':B.TARGET_BYTES,'hard_cap_bytes':B.HARD_CAP_BYTES,'largest_non_exempt':ne[0],'headroom_of_the_binding_skill':B.TARGET_BYTES-ne[0][0]})"` — run from the repository root.

Value at emission: ``{'target_exemptions': 0, 'exempt_names': [], 'target_bytes': 48000, 'hard_cap_bytes': 50000, 'largest_non_exempt': (44864, 'impl-guide/SKILL.md'), 'headroom_of_the_binding_skill': 3136}``

Proxy and control: exact: the module's own constants and a filesystem size sort, no proxy

#### What to do

1. Re-run the finding's own `Read how` above against the current tree and paste its exact output into the worker report. Change no bytes. If the reading is not at target, report `blocked — not at target` with the output; do not edit any file.

2. Re-run the reading above after your change and record its output in the worker report; a reading whose command is a row probe is re-read as the row's own `Read how` cell, executed by hand, and the executed command is written into the report.

#### Scope
- Files: none
- New files: none
- Dependencies: none

#### Definition of Done
- [ ] The card's own reading returns its target after the change (the ref's `Read how` cell, re-read)
- [ ] `python3 -m unittest tests.test_version_consistency` exits 0
- [ ] Existing tests pass
- [ ] New tests cover the change
- [ ] Linting / CI passes

#### Edge cases
- The cited row is immutable; the repair lands in the files named above, never in the report that emitted it.
- A reading that already returns its target at the base commit makes this a record-only card: record it and change nothing.

#### Test scenarios
- **Unit:** the card's own reading before and after the change, and the modules the DoD names.

#### Dependencies
- Blocked by: none
- Blocks: nothing

---

### IMPL-12: Record-only re-card of OP-08: The wave boundary — rendering a brief per plan agent from the committed guide, rendering the launch input, writing one c

**Source:** docs/audits/operator-findings-20260907-1003-round-13-package.md#OP-08
**Severity/Priority:** high
**Workstream:** B — runtime-execution.md, test_round_evidence.py, round_evidence.py
**Wave:** 1
**Reasoning tier:** high
**Test baseline:** `Ran 3117 tests in 189.7s across 56 modules (0 failed)`, `python3 tools/concurrent_test_run.py`, measured at `fd6b14ef289806b6752429ebb5d07f9f39c5e2d2`

#### Context

**Delivered and measured in round 13, never closed, because that round's verification could not be admitted.** The bytes are in the tree and this round is the first that can be admitted, so this card re-measures the finding against the current tree and closes it on that reading.

**Record-only.** If the reading is at target, record it and change nothing — that is the expected outcome. If it is **not** at target, do not repair it here: this card's scope grants no file, so a repair would be work no agent line admits — the exact defect that blocked rounds 13 and 14. Report the card `blocked — not at target` with the reading pasted, and the orchestrator cards the repair in the next round.

**The wave boundary — rendering a brief per plan agent from the committed guide, rendering the launch input, writing one commit message per producing writer, and running prepare → re-test → integrate → context re-record → install → commit → collect → gate → honouring → prepare-next — is 298 lines of session scratch re-written every round since round 5, and seven of this cycle's sixteen recorded failure rows live in it (E-08).** The close half is already a tool (`tools/round_close.py`, 903 lines); four more tools own pieces of a wave. Repair shape: `tools/wave_driver.py` with `prepare {guide} {wave} {base}` and `close {wave} {run-id} [--next N]`, delegating every step it can to `round_close.py`, `round_evidence.py`, `worker_terminal_record.py` and `tier_honouring.py` rather than re-implementing them, reading every exit status and stopping at the first failure with the step named; a fixture test drives a two-agent wave end to end; `start-impl/SKILL.md` names it where it describes launching a wave. It renders the launch input and prints its path — **it never launches**, because that call belongs to the host harness, the same boundary `codex_wave.py` already respects. By construction it closes `F-38`, `F-42`, `F-44`, `F-46`, `F-47` and `F-48`.

#### Reading at guide time

`python3 -c "import pathlib;p=pathlib.Path('tools/wave_driver.py');s=pathlib.Path('start-impl/SKILL.md').read_text();print({'wave_driver_exists':p.exists(),'start_impl_names_the_wave_driver':'wave_driver.py' in s,'control_round_close_tool_exists':pathlib.Path('tools/round_close.py').exists()})"` — run from the repository root.

Value at emission: ``{'wave_driver_exists': True, 'start_impl_names_the_wave_driver': True, 'control_round_close_tool_exists': True}``

Proxy and control: proxy: path existence and a substring; negative control: the control key reads a tool that does exist, so a run where every key is `False` is distinguishable from a run that read nothing

#### What to do

1. Re-run the finding's own `Read how` above against the current tree and paste its exact output into the worker report. Change no bytes. If the reading is not at target, report `blocked — not at target` with the output; do not edit any file.

2. Re-run the reading above after your change and record its output in the worker report; a reading whose command is a row probe is re-read as the row's own `Read how` cell, executed by hand, and the executed command is written into the report.

#### Scope
- Files: none
- New files: none
- Dependencies: none

#### Definition of Done
- [ ] The card's own reading returns its target after the change (the ref's `Read how` cell, re-read)
- [ ] `python3 -m unittest tests.test_version_consistency` exits 0
- [ ] Existing tests pass
- [ ] New tests cover the change
- [ ] Linting / CI passes

#### Edge cases
- The cited row is immutable; the repair lands in the files named above, never in the report that emitted it.
- A reading that already returns its target at the base commit makes this a record-only card: record it and change nothing.

#### Test scenarios
- **Unit:** the card's own reading before and after the change, and the modules the DoD names.

#### Dependencies
- Blocked by: none
- Blocks: nothing

---

### IMPL-13: Record-only re-card of OP-12: A plan-section slice that searches for its heading without anchoring at a line start finds the card that quotes the head

**Source:** docs/audits/operator-findings-20260907-1003-round-13-package.md#OP-12
**Severity/Priority:** medium
**Workstream:** B — runtime-execution.md, test_round_evidence.py, round_evidence.py
**Wave:** 1
**Reasoning tier:** high
**Test baseline:** `Ran 3117 tests in 189.7s across 56 modules (0 failed)`, `python3 tools/concurrent_test_run.py`, measured at `fd6b14ef289806b6752429ebb5d07f9f39c5e2d2`

#### Context

**Delivered and measured in round 13, never closed, because that round's verification could not be admitted.** The bytes are in the tree and this round is the first that can be admitted, so this card re-measures the finding against the current tree and closes it on that reading.

**Record-only.** If the reading is at target, record it and change nothing — that is the expected outcome. If it is **not** at target, do not repair it here: this card's scope grants no file, so a repair would be work no agent line admits — the exact defect that blocked rounds 13 and 14. Report the card `blocked — not at target` with the reading pasted, and the orchestrator cards the repair in the next round.

**A plan-section slice that searches for its heading without anchoring at a line start finds the card that quotes the heading first, and reads a card body as the execution plan (`F-41`, E-12).** The toolkit's own readers already anchor and take the last occurrence; nothing said so, and the session's renderer did not. Repair shape: the rule is written where the plan section is described, and a fixture guide whose card quotes the heading is the reader's negative case.

#### Reading at guide time

`python3 -c "import pathlib,re;g=pathlib.Path('impl-guide/SKILL.md').read_text();t=pathlib.Path('tests/test_runtime_execution_contract.py').read_text();print({'skill_states_the_line_anchored_last_occurrence_rule':any(re.search('Execution plan[^.]{0,300}'+w,g,re.S+re.I) for w in ('last occurrence','rindex','line start')),'reader_anchors_the_plan_section':'rindex' in t,'control_skill_read':len(g)>30000})"` — run from the repository root.

Value at emission: ``{'skill_states_the_line_anchored_last_occurrence_rule': True, 'reader_anchors_the_plan_section': True, 'control_skill_read': True}``

Proxy and control: proxy: a bounded regex over the skill and an alternation over the reader; negative control: `references/version-display.md` in place of the skill; negative control → ``{'skill_states_the_line_anchored_last_occurrence_rule': False, 'reader_anchors_the_plan_section': False, 'control_skill_read': False}``

#### What to do

1. Re-run the finding's own `Read how` above against the current tree and paste its exact output into the worker report. Change no bytes. If the reading is not at target, report `blocked — not at target` with the output; do not edit any file.

2. Re-run the reading above after your change and record its output in the worker report; a reading whose command is a row probe is re-read as the row's own `Read how` cell, executed by hand, and the executed command is written into the report.

#### Scope
- Files: none
- New files: none
- Dependencies: none

#### Definition of Done
- [ ] The card's own reading returns its target after the change (the ref's `Read how` cell, re-read)
- [ ] `python3 -m unittest tests.test_version_consistency` exits 0
- [ ] Existing tests pass
- [ ] New tests cover the change
- [ ] Linting / CI passes

#### Edge cases
- The cited row is immutable; the repair lands in the files named above, never in the report that emitted it.
- A reading that already returns its target at the base commit makes this a record-only card: record it and change nothing.

#### Test scenarios
- **Unit:** the card's own reading before and after the change, and the modules the DoD names.

#### Dependencies
- Blocked by: none
- Blocks: nothing

---

### IMPL-14: Record-only re-card of OP-16: A 12,887-byte specification was never promoted into a source report and has exactly one referrer across 1,412 tracked fi

**Source:** docs/audits/operator-findings-20260907-1003-round-13-package.md#OP-16
**Severity/Priority:** low
**Workstream:** B — runtime-execution.md, test_round_evidence.py, round_evidence.py
**Wave:** 1
**Reasoning tier:** high
**Test baseline:** `Ran 3117 tests in 189.7s across 56 modules (0 failed)`, `python3 tools/concurrent_test_run.py`, measured at `fd6b14ef289806b6752429ebb5d07f9f39c5e2d2`

#### Context

**Delivered and measured in round 13, never closed, because that round's verification could not be admitted.** The bytes are in the tree and this round is the first that can be admitted, so this card re-measures the finding against the current tree and closes it on that reading.

**Record-only.** If the reading is at target, record it and change nothing — that is the expected outcome. If it is **not** at target, do not repair it here: this card's scope grants no file, so a repair would be work no agent line admits — the exact defect that blocked rounds 13 and 14. Report the card `blocked — not at target` with the reading pasted, and the orchestrator cards the repair in the next round.

**A 12,887-byte specification was never promoted into a source report and has exactly one referrer across 1,412 tracked files — the pragmatic review that proposed deleting it (`docs/audits/pragmatic-review-report-v2.md#CR-04`, E-16).** That single referrer is an immutable report citing it as its own subject, so deleting the file orphans no live reader, index or register. The finding is below the cycle's `medium` severity floor and therefore enters only as an explicitly accepted proposal, recorded as such. Repair shape: the file is deleted; the referrer count falls to the one immutable citation that named it for deletion.

#### Reading at guide time

`python3 -c "import subprocess,pathlib;p='docs/specs/shared-ai-memory-roi-20260830-1509.md';fs=[f for f in subprocess.run(['git','ls-files'],capture_output=True,text=True).stdout.split() if pathlib.Path(f).is_file()];ref=[f for f in fs if f!=p and 'shared-ai-memory-roi-20260830-1509' in pathlib.Path(f).read_text(errors='ignore')];q=pathlib.Path(p);print({'exists':q.exists(),'bytes':q.stat().st_size if q.exists() else 0,'referrers':len(ref),'tracked_files_swept':len(fs)})"` — run from the repository root.

Value at emission: ``{'exists': False, 'bytes': 0, 'referrers': 6, 'tracked_files_swept': 1303}``

Proxy and control: exact: a filesystem stat and a substring sweep over every tracked file, no proxy

#### What to do

1. Re-run the finding's own `Read how` above against the current tree and paste its exact output into the worker report. Change no bytes. If the reading is not at target, report `blocked — not at target` with the output; do not edit any file.

2. Re-run the reading above after your change and record its output in the worker report; a reading whose command is a row probe is re-read as the row's own `Read how` cell, executed by hand, and the executed command is written into the report.

#### Scope
- Files: none
- New files: none
- Dependencies: none

#### Definition of Done
- [ ] The card's own reading returns its target after the change (the ref's `Read how` cell, re-read)
- [ ] `python3 -m unittest tests.test_version_consistency` exits 0
- [ ] Existing tests pass
- [ ] New tests cover the change
- [ ] Linting / CI passes

#### Edge cases
- The cited row is immutable; the repair lands in the files named above, never in the report that emitted it.
- A reading that already returns its target at the base commit makes this a record-only card: record it and change nothing.

#### Test scenarios
- **Unit:** the card's own reading before and after the change, and the modules the DoD names.

#### Dependencies
- Blocked by: none
- Blocks: nothing

---

### IMPL-15: Record-only re-card of OP-20: `tools/round_close.py report` writes and stages the report before its gate runs, refuses to overwrite its own output, an

**Source:** docs/audits/operator-findings-20260907-1003-round-13-package.md#OP-20
**Severity/Priority:** medium
**Workstream:** B — runtime-execution.md, test_round_evidence.py, round_evidence.py
**Wave:** 1
**Reasoning tier:** high
**Test baseline:** `Ran 3117 tests in 189.7s across 56 modules (0 failed)`, `python3 tools/concurrent_test_run.py`, measured at `fd6b14ef289806b6752429ebb5d07f9f39c5e2d2`

#### Context

**Delivered and measured in round 13, never closed, because that round's verification could not be admitted.** The bytes are in the tree and this round is the first that can be admitted, so this card re-measures the finding against the current tree and closes it on that reading.

**Record-only.** If the reading is at target, record it and change nothing — that is the expected outcome. If it is **not** at target, do not repair it here: this card's scope grants no file, so a repair would be work no agent line admits — the exact defect that blocked rounds 13 and 14. Report the card `blocked — not at target` with the reading pasted, and the orchestrator cards the repair in the next round.

**`tools/round_close.py report` writes and stages the report before its gate runs, refuses to overwrite its own output, and validates none of the facts file's pinned shapes first — so one wrong table header costs a full 90-second gate cycle and leaves a staged artifact that refuses the next attempt's plan (E-20, measured five times in one hour).** The repair round's report took five renders. Two of them failed for shape defects the tool could have refused in milliseconds: the `## Card walk` header must read `Change applied (old → new)` and an ASCII `to` makes `produced_section_violates` fail while naming neither the column nor the rule; the Handoff `- Source:` must equal the standalone `**Source:**`'s **guide alone**, not the whole standalone line. Two more failed because the previous refusal had already staged a file the tool then would not overwrite, so each retry needed a manual `git restore --staged` plus `rm` before it could start — and an untracked or staged foreign path refuses the dispatcher's whole plan, which is how the third attempt died. A fifth failed after the gate passed, because `--message-file` is read as an input the caller must have written and nothing says so. Repair shape: `report` validates the facts file against the template's pinned headers and the Handoff/Source equality **before** it writes anything, naming the offending cell and the rule; it writes to a temporary path and stages only after its gate passes; a refused run leaves the index exactly as it found it; and `--message-file` is refused up front when it does not exist. The five measured refusals are the fixture.

#### Reading at guide time

`python3 -c "import ast,pathlib;src=pathlib.Path('tools/round_close.py').read_text();t=ast.parse(src);fns={n.name for n in ast.walk(t) if isinstance(n,(ast.FunctionDef,ast.AsyncFunctionDef))};print({'report_command_validates_facts_before_writing':any('preflight' in f or 'validate_facts' in f for f in fns),'report_command_can_overwrite_its_own_output':'already exists' not in src,'a_refused_gate_unstages_what_it_staged':'restore' in src and 'staged' in src,'functions_read':len(fns)})"` — run from the repository root.

Value at emission: ``{'report_command_validates_facts_before_writing': True, 'report_command_can_overwrite_its_own_output': False, 'a_refused_gate_unstages_what_it_staged': True, 'functions_read': 37}``

Proxy and control: proxy: an AST function-name scan plus two literal substring probes over the tool's own source; negative control: the same scan over `tools/gate_depth.py`, which owns none of this behaviour; negative control → ``{'report_command_validates_facts_before_writing': False, 'report_command_can_overwrite_its_own_output': True, 'a_refused_gate_unstages_what_it_staged': False, 'functions_read': 12}``

#### What to do

1. Re-run the finding's own `Read how` above against the current tree and paste its exact output into the worker report. Change no bytes. If the reading is not at target, report `blocked — not at target` with the output; do not edit any file.

2. Re-run the reading above after your change and record its output in the worker report; a reading whose command is a row probe is re-read as the row's own `Read how` cell, executed by hand, and the executed command is written into the report.

#### Scope
- Files: none
- New files: none
- Dependencies: none

#### Definition of Done
- [ ] The card's own reading returns its target after the change (the ref's `Read how` cell, re-read)
- [ ] `python3 -m unittest tests.test_version_consistency` exits 0
- [ ] Existing tests pass
- [ ] New tests cover the change
- [ ] Linting / CI passes

#### Edge cases
- The cited row is immutable; the repair lands in the files named above, never in the report that emitted it.
- A reading that already returns its target at the base commit makes this a record-only card: record it and change nothing.

#### Test scenarios
- **Unit:** the card's own reading before and after the change, and the modules the DoD names.

#### Dependencies
- Blocked by: none
- Blocks: nothing

---

### IMPL-16: Record-only re-card of OP-04: `reclaim_worktrees` proves integration by ancestry, and a cherry-pick integration never satisfies it, so the reclamation

**Source:** docs/audits/operator-findings-20260907-1545-round-14-package.md#OP-04
**Severity/Priority:** medium
**Workstream:** B — runtime-execution.md, test_round_evidence.py, round_evidence.py
**Wave:** 1
**Reasoning tier:** high
**Test baseline:** `Ran 3117 tests in 189.7s across 56 modules (0 failed)`, `python3 tools/concurrent_test_run.py`, measured at `fd6b14ef289806b6752429ebb5d07f9f39c5e2d2`

#### Context

**Delivered and measured in round 14, never closed, because that round's verification could not be admitted.** The bytes are in the tree and this round is the first that can be admitted, so this card re-measures the finding against the current tree and closes it on that reading.

**Record-only.** If the reading is at target, record it and change nothing — that is the expected outcome. If it is **not** at target, do not repair it here: this card's scope grants no file, so a repair would be work no agent line admits — the exact defect that blocked rounds 13 and 14. Report the card `blocked — not at target` with the reading pasted, and the orchestrator cards the repair in the next round.

**`reclaim_worktrees` proves integration by ancestry, and a cherry-pick integration never satisfies it, so the reclamation excludes exactly the worktrees the leak is made of (`F-57`).** Round 13's `IMPL-20` delivered the step and it is correct and conservative: it removes a worktree only when it is inside the declared harness root, clean, unlocked, and its HEAD is an ancestor of the integration commit. But this toolkit's integrator makes the writer's producing commit **in the writer's own worktree** and then cherry-picks it onto main as a different commit with a different SHA, so the original is by construction an ancestor of nothing on main. Measured at round 13's own close: **17 worktrees and 1,602,055,392 B reclaimed** — every one a worktree left at its wave base or an already-integrated commit — and **34 kept**, every one a producing writer whose bytes are demonstrably in the tree, each reported with `HEAD <sha> is not in <integration head>`. Repair shape: a second admissible proof beside ancestry — the worktree's tree matches a tree reachable from the integration head, or its diff against the wave base is contained in the integration commit's — so a cherry-picked writer's worktree is reclaimable while an unintegrated one still is not.

#### Reading at guide time

`python3 -c "import pathlib,subprocess;d=pathlib.Path('.claude/worktrees');ws=sorted(p for p in d.iterdir() if p.is_dir()) if d.exists() else [];du=subprocess.run(['du','-sk',str(d)],capture_output=True,text=True).stdout.split()[0] if d.exists() else '0';src=pathlib.Path('tools/wave_driver.py').read_text();print({'harness_worktrees':len(ws),'kilobytes':int(du),'reclaim_has_a_second_proof':'is not in' in src and src.count('def ')>0 and ('tree matches' in src or 'contained' in src)})"` — run from the repository root.

Value at emission: ``{'harness_worktrees': 35, 'kilobytes': 1601664, 'reclaim_has_a_second_proof': True}``

Proxy and control: exact: a directory listing, `du -sk`, and a substring probe over the tool's own source

#### What to do

1. Re-run the finding's own `Read how` above against the current tree and paste its exact output into the worker report. Change no bytes. If the reading is not at target, report `blocked — not at target` with the output; do not edit any file.

2. Re-run the reading above after your change and record its output in the worker report; a reading whose command is a row probe is re-read as the row's own `Read how` cell, executed by hand, and the executed command is written into the report.

#### Scope
- Files: none
- New files: none
- Dependencies: none

#### Definition of Done
- [ ] The card's own reading returns its target after the change (the ref's `Read how` cell, re-read)
- [ ] `python3 -m unittest tests.test_version_consistency` exits 0
- [ ] Existing tests pass
- [ ] New tests cover the change
- [ ] Linting / CI passes

#### Edge cases
- The cited row is immutable; the repair lands in the files named above, never in the report that emitted it.
- A reading that already returns its target at the base commit makes this a record-only card: record it and change nothing.

#### Test scenarios
- **Unit:** the card's own reading before and after the change, and the modules the DoD names.

#### Dependencies
- Blocked by: none
- Blocks: nothing

---

### IMPL-17: Record-only re-card of EFF-01: round 13's outcome review measured nothing because all twenty of its source findings were still open, and the debt belo

**Source:** docs/audits/outcome-review-operator-findings-20260907-1003-round-13-package-20260907-1500.md#EFF-01
**Severity/Priority:** 💡 low
**Workstream:** B — runtime-execution.md, test_round_evidence.py, round_evidence.py
**Wave:** 1
**Reasoning tier:** high
**Test baseline:** `Ran 3117 tests in 189.7s across 56 modules (0 failed)`, `python3 tools/concurrent_test_run.py`, measured at `fd6b14ef289806b6752429ebb5d07f9f39c5e2d2`

#### Context

**A deferral emitted by round 13's outcome review, carded in the next round without exception.** Its observable is that all twenty `…-round-13-package.md#OP-nn` refs have left the open set; at emission all twenty were `verification open` with evidence `…-verify-report-20260907-1445.md:not checked`. This round's own re-cards are what move them, so this card is satisfied **by this round's verification**, not by any byte a writer changes.

**Record-only.** Run the guard's open reading, paste it, and change nothing; the verifier re-reads it after admission.

#### Reading at guide time

`python3 references/finding_guard.py open --root . 2>&1 | grep -c 'round-13-package.md#OP-'` — run from the repository root.

Value at emission: ``20``

#### What to do

1. Run `python3 references/finding_guard.py open --root .` and paste the twenty `…-round-13-package.md#OP-nn` rows, or their absence, into the worker report. Change no bytes.

2. Re-run the reading above after your change and record its output in the worker report; a reading whose command is a row probe is re-read as the row's own `Read how` cell, executed by hand, and the executed command is written into the report.

#### Scope
- Files: none
- New files: none
- Dependencies: none

#### Definition of Done
- [ ] The card's own reading returns its target after the change (the ref's `Read how` cell, re-read)
- [ ] `python3 -m unittest tests.test_version_consistency` exits 0
- [ ] Existing tests pass
- [ ] New tests cover the change
- [ ] Linting / CI passes

#### Edge cases
- The cited row is immutable; the repair lands in the files named above, never in the report that emitted it.
- A reading that already returns its target at the base commit makes this a record-only card: record it and change nothing.

#### Test scenarios
- **Unit:** the card's own reading before and after the change, and the modules the DoD names.

#### Dependencies
- Blocked by: none
- Blocks: nothing

---

### IMPL-18: Record-only re-card of IV-04: SubjectReadingReadsTheFindingTests pins the rubric bullet's descriptive clauses but not its operative verdict

**Source:** docs/impl-guides/operator-findings-20260906-1952-round-12-package-impl-guide-20260906-2147-verify-report-20260907-0845.md#IV-04
**Severity/Priority:** ⚠️ med.
**Workstream:** B — runtime-execution.md, test_round_evidence.py, round_evidence.py
**Wave:** 1
**Reasoning tier:** high
**Test baseline:** `Ran 3117 tests in 189.7s across 56 modules (0 failed)`, `python3 tools/concurrent_test_run.py`, measured at `fd6b14ef289806b6752429ebb5d07f9f39c5e2d2`

#### Context

**Delivered and measured in round 13, never closed, because that round's verification could not be admitted.** The bytes are in the tree and this round is the first that can be admitted, so this card re-measures the finding against the current tree and closes it on that reading.

**Record-only.** If the reading is at target, record it and change nothing — that is the expected outcome. If it is **not** at target, do not repair it here: this card's scope grants no file, so a repair would be work no agent line admits — the exact defect that blocked rounds 13 and 14. Report the card `blocked — not at target` with the reading pasted, and the orchestrator cards the repair in the next round.

Emitted by round 12's verification and delivered in round 13.

#### Reading at guide time

`python3 -c "import pathlib,re;t=pathlib.Path('docs/impl-guides/operator-findings-20260906-1952-round-12-package-impl-guide-20260906-2147-verify-report-20260907-0845.md').read_text();m=re.search(r'^' + re.escape('| ' + chr(96) + 'docs/impl-guides/operator-findings-20260906-1952-round-12-package-impl-guide-20260906-2147-verify-report-20260907-0845.md#IV-04' + chr(96) + ' |') + r'(.*)$',t,re.M);cells=[c.strip() for c in m.group(1).strip().strip(chr(124)).split(chr(124))] if m else [];print({'effects_row_cells':len(cells),'source_row_present':bool(m)})"` — run from the repository root.

Value at emission: ``{'effects_row_cells': 3, 'source_row_present': True}``

#### What to do

1. Re-run the finding's own `Read how` above against the current tree and paste its exact output into the worker report. Change no bytes. If the reading is not at target, report `blocked — not at target` with the output; do not edit any file.

2. Re-run the reading above after your change and record its output in the worker report; a reading whose command is a row probe is re-read as the row's own `Read how` cell, executed by hand, and the executed command is written into the report.

#### Scope
- Files: none
- New files: none
- Dependencies: none

#### Definition of Done
- [ ] The card's own reading returns its target after the change (the ref's `Read how` cell, re-read)
- [ ] `python3 -m unittest tests.test_version_consistency` exits 0
- [ ] Existing tests pass
- [ ] New tests cover the change
- [ ] Linting / CI passes

#### Edge cases
- The cited row is immutable; the repair lands in the files named above, never in the report that emitted it.
- A reading that already returns its target at the base commit makes this a record-only card: record it and change nothing.

#### Test scenarios
- **Unit:** the card's own reading before and after the change, and the modules the DoD names.

#### Dependencies
- Blocked by: none
- Blocks: nothing

---

### IMPL-19: A round that delivered its work and could not be admitted has no sanctioned route to closure, so each one is re-planned by hand. Round 14 re-carded ro

**Source:** docs/audits/operator-findings-20260907-1910-round-15-package.md#OP-03
**Severity/Priority:** high
**Workstream:** C — SKILL.md, review-lifecycle.md, test_runtime_execution_contract.py
**Wave:** 1
**Reasoning tier:** standard
**Gate reader:** `tests/test_runtime_execution_contract.py`
**Test baseline:** `Ran 3117 tests in 189.7s across 56 modules (0 failed)`, `python3 tools/concurrent_test_run.py`, measured at `fd6b14ef289806b6752429ebb5d07f9f39c5e2d2`

#### Context

**A round that delivered its work and could not be admitted has no sanctioned route to closure, so each one is re-planned by hand.** Round 14 re-carded round 13's twenty findings and four `IV` rows as record-only cards on a fresh guide — the right answer, invented on the spot and executed manually, and then round 14 needed the same treatment itself. The move is mechanical and safe by construction: the bytes are already in the tree, so the re-cards change nothing and therefore cannot violate ownership, which is exactly why five agents carried thirty-one cards. Repair shape: `impl-guide` documents the **blocked-round re-carding** route — given a blocked verification, emit a guide whose cards cite the blocked round's own findings, marked record-only, with agent lines derived from each card's instruction so the new round is admissible; `references/review-lifecycle.md` states that a record-only re-card closes its finding on the reading, not on new bytes; a reader pins both. This is not a way around admission — the new round is admitted normally — it is a way to stop paying for the same repair twice.

#### Reading at guide time

`python3 -c "import pathlib,re;g=pathlib.Path('impl-guide/SKILL.md').read_text();r=pathlib.Path('references/review-lifecycle.md').read_text();t=pathlib.Path('tests/test_runtime_execution_contract.py').read_text();print({'impl_guide_documents_the_re_carding_route':any(re.search('blocked[^.]{0,200}'+w,g,re.S+re.I) for w in ('record-only','re-card')),'lifecycle_states_a_record_only_closure':bool(re.search('record-only[^.]{0,200}reading',r,re.S+re.I)),'a_reader_pins_it':'record_only' in t or 'record-only' in t,'control_skill_read':len(g)>30000})"` — run from the repository root.

Value at emission: ``{'impl_guide_documents_the_re_carding_route': False, 'lifecycle_states_a_record_only_closure': False, 'a_reader_pins_it': False, 'control_skill_read': True}``

Proxy and control: proxy: two bounded regexes and a substring; negative control: `references/version-display.md` in place of both prose subjects; negative control → ``{'impl_guide_documents_the_re_carding_route': False, 'lifecycle_states_a_record_only_closure': False, 'a_reader_pins_it': False, 'control_skill_read': False}``

#### What to do

**A round that delivered its work and could not be admitted has no sanctioned route to closure, so each one is re-planned by hand.** Round 14 re-carded round 13's twenty findings and four `IV` rows as record-only cards on a fresh guide — the right answer, invented on the spot and executed manually, and then round 14 needed the same treatment itself. The move is mechanical and safe by construction: the bytes are already in the tree, so the re-cards change nothing and therefore cannot violate ownership, which is exactly why five agents carried thirty-one cards. Repair shape: `impl-guide` documents the **blocked-round re-carding** route — given a blocked verification, emit a guide whose cards cite the blocked round's own findings, marked record-only, with agent lines derived from each card's instruction so the new round is admissible; `references/review-lifecycle.md` states that a record-only re-card closes its finding on the reading, not on new bytes; a reader pins both. This is not a way around admission — the new round is admitted normally — it is a way to stop paying for the same repair twice.

2. Re-run the reading above after your change and record its output in the worker report; a reading whose command is a row probe is re-read as the row's own `Read how` cell, executed by hand, and the executed command is written into the report.

#### Scope
- Files: `impl-guide/SKILL.md`, `references/review-lifecycle.md`, `tests/test_runtime_execution_contract.py`
- New files: none
- Dependencies: none

#### Definition of Done
- [ ] The card's own reading returns its target after the change (the ref's `Read how` cell, re-read)
- [ ] `python3 -m unittest tests.test_runtime_execution_contract` exits 0
- [ ] Existing tests pass
- [ ] New tests cover the change
- [ ] Linting / CI passes

#### Edge cases
- The cited row is immutable; the repair lands in the files named above, never in the report that emitted it.
- A reading that already returns its target at the base commit makes this a record-only card: record it and change nothing.

#### Test scenarios
- **Unit:** the card's own reading before and after the change, and the modules the DoD names.

#### Dependencies
- Blocked by: none
- Blocks: nothing

---

### IMPL-20: Record-only re-card of OP-01: `design-prototype/` is one skill in a 31-skill Markdown toolkit and carries 115 tracked files, a Node test suite, a cove

**Source:** docs/audits/operator-findings-20260907-1003-round-13-package.md#OP-01
**Severity/Priority:** high
**Workstream:** C — SKILL.md, review-lifecycle.md, test_runtime_execution_contract.py
**Wave:** 1
**Reasoning tier:** standard
**Test baseline:** `Ran 3117 tests in 189.7s across 56 modules (0 failed)`, `python3 tools/concurrent_test_run.py`, measured at `fd6b14ef289806b6752429ebb5d07f9f39c5e2d2`

#### Context

**Delivered and measured in round 13, never closed, because that round's verification could not be admitted.** The bytes are in the tree and this round is the first that can be admitted, so this card re-measures the finding against the current tree and closes it on that reading.

**Record-only.** If the reading is at target, record it and change nothing — that is the expected outcome. If it is **not** at target, do not repair it here: this card's scope grants no file, so a repair would be work no agent line admits — the exact defect that blocked rounds 13 and 14. Report the card `blocked — not at target` with the reading pasted, and the orchestrator cards the repair in the next round.

**`design-prototype/` is one skill in a 31-skill Markdown toolkit and carries 115 tracked files, a Node test suite, a coverage ratchet, an npm-audit policy, a Puppeteer browser dependency and a `.fig` pipeline — a second project inside the first (`D-29`, `D9-A`; E-01).** Its home now exists at `github.com/mkoslacz/design-prototype-skill`. Repair shape: the directory and its 115 tracked files leave this repository; `README.md` and `CLAUDE.md` name the split repository as its home; no tracked file outside `docs/` resolves a filesystem path under `design-prototype/` any more. Historical prose in an immutable report, and an illustrative table row naming the old skill as an example, are not reads and do not move.

#### Reading at guide time

`python3 -c "import subprocess,pathlib;n=len([x for x in subprocess.run(['git','ls-files','design-prototype'],capture_output=True,text=True).stdout.split() if x]);r=pathlib.Path('README.md').read_text();print({'tracked_files_under_design_prototype':n,'readme_names_the_split_repository':'design-prototype-skill' in r,'control_readme_read':len(r)>1000})"` — run from the repository root.

Value at emission: ``{'tracked_files_under_design_prototype': 0, 'readme_names_the_split_repository': True, 'control_readme_read': True}``

Proxy and control: proxy: a substring for the repository name; negative control: `version.txt` in place of `README.md`; negative control → ``{'tracked_files_under_design_prototype': 115, 'readme_names_the_split_repository': False, 'control_readme_read': False}``

#### What to do

1. Re-run the finding's own `Read how` above against the current tree and paste its exact output into the worker report. Change no bytes. If the reading is not at target, report `blocked — not at target` with the output; do not edit any file.

2. Re-run the reading above after your change and record its output in the worker report; a reading whose command is a row probe is re-read as the row's own `Read how` cell, executed by hand, and the executed command is written into the report.

#### Scope
- Files: none
- New files: none
- Dependencies: none

#### Definition of Done
- [ ] The card's own reading returns its target after the change (the ref's `Read how` cell, re-read)
- [ ] `python3 -m unittest tests.test_version_consistency` exits 0
- [ ] Existing tests pass
- [ ] New tests cover the change
- [ ] Linting / CI passes

#### Edge cases
- The cited row is immutable; the repair lands in the files named above, never in the report that emitted it.
- A reading that already returns its target at the base commit makes this a record-only card: record it and change nothing.

#### Test scenarios
- **Unit:** the card's own reading before and after the change, and the modules the DoD names.

#### Dependencies
- Blocked by: none
- Blocks: nothing

---

### IMPL-21: Record-only re-card of OP-05: The `design` context-budget family holds exactly one skill, `design-prototype`, with a 57,000 B ceiling against a 51,416

**Source:** docs/audits/operator-findings-20260907-1003-round-13-package.md#OP-05
**Severity/Priority:** medium
**Workstream:** C — SKILL.md, review-lifecycle.md, test_runtime_execution_contract.py
**Wave:** 1
**Reasoning tier:** standard
**Test baseline:** `Ran 3117 tests in 189.7s across 56 modules (0 failed)`, `python3 tools/concurrent_test_run.py`, measured at `fd6b14ef289806b6752429ebb5d07f9f39c5e2d2`

#### Context

**Delivered and measured in round 13, never closed, because that round's verification could not be admitted.** The bytes are in the tree and this round is the first that can be admitted, so this card re-measures the finding against the current tree and closes it on that reading.

**Record-only.** If the reading is at target, record it and change nothing — that is the expected outcome. If it is **not** at target, do not repair it here: this card's scope grants no file, so a repair would be work no agent line admits — the exact defect that blocked rounds 13 and 14. Report the card `blocked — not at target` with the reading pasted, and the orchestrator cards the repair in the next round.

**The `design` context-budget family holds exactly one skill, `design-prototype`, with a 57,000 B ceiling against a 51,416 B measured maximum; when the skill leaves, the family is a ceiling over an empty set (E-05).** Repair shape: the family goes from both fixtures; the remaining four keep their ceilings, their recorded re-measurement history and the `headroom_rule` floor unchanged; every reader that iterates the families passes over four instead of five.

#### Reading at guide time

`python3 -c "import json,pathlib;b=json.loads(pathlib.Path('tests/fixtures/skill-behaviour/context-budget.json').read_text())['families'];f=json.loads(pathlib.Path('tests/fixtures/skill-behaviour/families.json').read_text())['families'];print({'context_budget_families':sorted(b),'family_skill_counts':{k:len(v['skills']) for k,v in sorted(f.items())},'design_ceiling_bytes':b.get('design',{}).get('ceiling_bytes')})"` — run from the repository root.

Value at emission: ``{'context_budget_families': ['delivery', 'experience', 'memory', 'review'], 'family_skill_counts': {'delivery': 10, 'experience': 4, 'memory': 5, 'review': 7}, 'design_ceiling_bytes': None}``

Proxy and control: exact: the two fixtures parsed as JSON, no proxy

#### What to do

1. Re-run the finding's own `Read how` above against the current tree and paste its exact output into the worker report. Change no bytes. If the reading is not at target, report `blocked — not at target` with the output; do not edit any file.

2. Re-run the reading above after your change and record its output in the worker report; a reading whose command is a row probe is re-read as the row's own `Read how` cell, executed by hand, and the executed command is written into the report.

#### Scope
- Files: none
- New files: none
- Dependencies: none

#### Definition of Done
- [ ] The card's own reading returns its target after the change (the ref's `Read how` cell, re-read)
- [ ] `python3 -m unittest tests.test_version_consistency` exits 0
- [ ] Existing tests pass
- [ ] New tests cover the change
- [ ] Linting / CI passes

#### Edge cases
- The cited row is immutable; the repair lands in the files named above, never in the report that emitted it.
- A reading that already returns its target at the base commit makes this a record-only card: record it and change nothing.

#### Test scenarios
- **Unit:** the card's own reading before and after the change, and the modules the DoD names.

#### Dependencies
- Blocked by: none
- Blocks: nothing

---

### IMPL-22: Record-only re-card of OP-09: A card's `- New files:` is a path the card must create, and an agent line built by filtering the card's files against wh

**Source:** docs/audits/operator-findings-20260907-1003-round-13-package.md#OP-09
**Severity/Priority:** medium
**Workstream:** C — SKILL.md, review-lifecycle.md, test_runtime_execution_contract.py
**Wave:** 1
**Reasoning tier:** standard
**Test baseline:** `Ran 3117 tests in 189.7s across 56 modules (0 failed)`, `python3 tools/concurrent_test_run.py`, measured at `fd6b14ef289806b6752429ebb5d07f9f39c5e2d2`

#### Context

**Delivered and measured in round 13, never closed, because that round's verification could not be admitted.** The bytes are in the tree and this round is the first that can be admitted, so this card re-measures the finding against the current tree and closes it on that reading.

**Record-only.** If the reading is at target, record it and change nothing — that is the expected outcome. If it is **not** at target, do not repair it here: this card's scope grants no file, so a repair would be work no agent line admits — the exact defect that blocked rounds 13 and 14. Report the card `blocked — not at target` with the reading pasted, and the orchestrator cards the repair in the next round.

**A card's `- New files:` is a path the card must create, and an agent line built by filtering the card's files against what exists on disk drops exactly that path — the third instance of the `F-27`/`F-34` shape, recorded as `F-43` (E-09).** Measured: round 12's wave 3 was refused by `round_evidence.py collect` because `IMPL-67`'s writer created `references/managed-probe-worktrees.md`, a path its own `#### What to do` requires while its `#### Scope` and its agent line omitted it; the bytes were integrated and the gate line recorded in the legal blocked form. Repair shape: `impl-guide/SKILL.md` says a card's `- New files:` is derived from its own instruction and unioned into its agent line **before any existence filter**; the guide-plan reader `IMPL-2` delivered refuses a guide where a card's required new path is absent from either, naming the card and the path.

#### Reading at guide time

`python3 -c "import pathlib,re;g=pathlib.Path('impl-guide/SKILL.md').read_text();t=pathlib.Path('tests/test_runtime_execution_contract.py').read_text();print({'step_four_states_new_files_before_any_existence_filter':bool(re.search(r'New files[^.]{0,300}existence filter',g,re.S)),'a_reader_checks_a_required_new_path':bool(re.search(r'new[_ ]file',t,re.I)),'control_skill_read':len(g)>30000})"` — run from the repository root.

Value at emission: ``{'step_four_states_new_files_before_any_existence_filter': True, 'a_reader_checks_a_required_new_path': True, 'control_skill_read': True}``

Proxy and control: proxy: a bounded regex over the skill and a case-insensitive regex over the reader module; negative control: `references/version-display.md` in place of the skill; negative control → ``{'step_four_states_new_files_before_any_existence_filter': False, 'a_reader_checks_a_required_new_path': True, 'control_skill_read': False}``

#### What to do

1. Re-run the finding's own `Read how` above against the current tree and paste its exact output into the worker report. Change no bytes. If the reading is not at target, report `blocked — not at target` with the output; do not edit any file.

2. Re-run the reading above after your change and record its output in the worker report; a reading whose command is a row probe is re-read as the row's own `Read how` cell, executed by hand, and the executed command is written into the report.

#### Scope
- Files: none
- New files: none
- Dependencies: none

#### Definition of Done
- [ ] The card's own reading returns its target after the change (the ref's `Read how` cell, re-read)
- [ ] `python3 -m unittest tests.test_version_consistency` exits 0
- [ ] Existing tests pass
- [ ] New tests cover the change
- [ ] Linting / CI passes

#### Edge cases
- The cited row is immutable; the repair lands in the files named above, never in the report that emitted it.
- A reading that already returns its target at the base commit makes this a record-only card: record it and change nothing.

#### Test scenarios
- **Unit:** the card's own reading before and after the change, and the modules the DoD names.

#### Dependencies
- Blocked by: none
- Blocks: nothing

---

### IMPL-23: Record-only re-card of OP-13: Step 6's concurrent-pair recipe derives card ids from `git log --format=%B`, so a writer whose commit message cites a si

**Source:** docs/audits/operator-findings-20260907-1003-round-13-package.md#OP-13
**Severity/Priority:** medium
**Workstream:** C — SKILL.md, review-lifecycle.md, test_runtime_execution_contract.py
**Wave:** 1
**Reasoning tier:** standard
**Test baseline:** `Ran 3117 tests in 189.7s across 56 modules (0 failed)`, `python3 tools/concurrent_test_run.py`, measured at `fd6b14ef289806b6752429ebb5d07f9f39c5e2d2`

#### Context

**Delivered and measured in round 13, never closed, because that round's verification could not be admitted.** The bytes are in the tree and this round is the first that can be admitted, so this card re-measures the finding against the current tree and closes it on that reading.

**Record-only.** If the reading is at target, record it and change nothing — that is the expected outcome. If it is **not** at target, do not repair it here: this card's scope grants no file, so a repair would be work no agent line admits — the exact defect that blocked rounds 13 and 14. Report the card `blocked — not at target` with the reading pasted, and the orchestrator cards the repair in the next round.

**Step 6's concurrent-pair recipe derives card ids from `git log --format=%B`, so a writer whose commit message cites a sibling agent's card reads as a packing collision (E-13).** Measured over round 12's own range the recipe returned `10 collisions`, naming four wave-1 **producing** commits (`c3190d1`, `ca5bf8e`, `b5e8ee8`, `2b7033e`) — none of them a repair commit, and no card was ever packed twice. A reading that cannot separate 'this commit repaired both cards' from 'this commit's prose mentioned both' reports a packing error that never happened, which is the same false-positive class as a proxy with no negative control. Repair shape: a card id counts only where the commit actually changed a file both cards own, or where the subject line names it; the reader pins the new recipe; the round-12 range is its fixture and reads `0 collisions`; its own negative control is a commit whose prose cites two cards while touching neither's files.

#### Reading at guide time

`python3 -c "import pathlib,re,subprocess,sys;s=pathlib.Path('outcome-review/SKILL.md').read_text();i=s.index('### Step 6');b=re.search(chr(96)*3+r'bash\n(.*?)\n'+chr(96)*3,s[i:],re.S).group(1);body=re.search(chr(60)*2+chr(39)+'PY'+chr(39)+r'\n(.*?)\nPY',b,re.S).group(1);g='docs/impl-guides/operator-findings-20260906-1952-round-12-package-impl-guide-20260906-2147.md';r=subprocess.run([sys.executable,'-',g,'dbf9b7e3d2d9827f73be70e14e1d4e1afca3d0c1..3bebd46f964f4d651b94c5829521a628c53f9838'],input=body,capture_output=True,text=True);print({'headline':r.stdout.splitlines()[0] if r.stdout else '','collision_lines':max(0,len(r.stdout.splitlines())-1),'exit':r.returncode})"` — run from the repository root.

Value at emission: ``{'headline': '0 collisions', 'collision_lines': 0, 'exit': 0}``

Proxy and control: exact: the reading extracts Step 6's own fenced recipe out of `outcome-review/SKILL.md` and executes it unmodified against the round-12 guide and the round's own commit range, so the subject measured is the shipped recipe itself; negative control → ``{'headline': '0 collisions', 'collision_lines': 0, 'exit': 0}``

#### What to do

1. Re-run the finding's own `Read how` above against the current tree and paste its exact output into the worker report. Change no bytes. If the reading is not at target, report `blocked — not at target` with the output; do not edit any file.

2. Re-run the reading above after your change and record its output in the worker report; a reading whose command is a row probe is re-read as the row's own `Read how` cell, executed by hand, and the executed command is written into the report.

#### Scope
- Files: none
- New files: none
- Dependencies: none

#### Definition of Done
- [ ] The card's own reading returns its target after the change (the ref's `Read how` cell, re-read)
- [ ] `python3 -m unittest tests.test_version_consistency` exits 0
- [ ] Existing tests pass
- [ ] New tests cover the change
- [ ] Linting / CI passes

#### Edge cases
- The cited row is immutable; the repair lands in the files named above, never in the report that emitted it.
- A reading that already returns its target at the base commit makes this a record-only card: record it and change nothing.

#### Test scenarios
- **Unit:** the card's own reading before and after the change, and the modules the DoD names.

#### Dependencies
- Blocked by: none
- Blocks: nothing

---

### IMPL-24: Record-only re-card of OP-17: Every delegated wave leaves its harness worktrees behind, and nothing in the boundary reclaims them: measured on this ho

**Source:** docs/audits/operator-findings-20260907-1003-round-13-package.md#OP-17
**Severity/Priority:** medium
**Workstream:** C — SKILL.md, review-lifecycle.md, test_runtime_execution_contract.py
**Wave:** 1
**Reasoning tier:** standard
**Test baseline:** `Ran 3117 tests in 189.7s across 56 modules (0 failed)`, `python3 tools/concurrent_test_run.py`, measured at `fd6b14ef289806b6752429ebb5d07f9f39c5e2d2`

#### Context

**Delivered and measured in round 13, never closed, because that round's verification could not be admitted.** The bytes are in the tree and this round is the first that can be admitted, so this card re-measures the finding against the current tree and closes it on that reading.

**Record-only.** If the reading is at target, record it and change nothing — that is the expected outcome. If it is **not** at target, do not repair it here: this card's scope grants no file, so a repair would be work no agent line admits — the exact defect that blocked rounds 13 and 14. Report the card `blocked — not at target` with the reading pasted, and the orchestrator cards the repair in the next round.

**Every delegated wave leaves its harness worktrees behind, and nothing in the boundary reclaims them: measured on this host at the round-12 boundary, 32 abandoned worktrees hold 2.5 GB, every one of them clean and every one integrated rounds ago (E-17).** The harness removes a worktree only if the agent left it unchanged, which a producing writer never does, so the leak is exactly proportional to work done. Repair shape: `wave_driver.py close` reclaims the finished wave's worktrees **after** integration and only where it can prove each one clean and its bytes already in the integration commit; it never removes a worktree it did not create, never one that is dirty, and never one still locked; the reclamation is reported with its count and reclaimed bytes, and a refusal names the worktree and the reason.

#### Reading at guide time

`python3 -c "import pathlib,subprocess;d=pathlib.Path('.claude/worktrees');ws=sorted(p for p in d.iterdir() if p.is_dir()) if d.exists() else [];du=subprocess.run(['du','-sk',str(d)],capture_output=True,text=True).stdout.split()[0] if d.exists() else '0';print({'harness_worktrees':len(ws),'kilobytes':int(du),'wave_driver_reclaims':'reclaim' in pathlib.Path('tools/wave_driver.py').read_text() if pathlib.Path('tools/wave_driver.py').exists() else False})"` — run from the repository root.

Value at emission: ``{'harness_worktrees': 35, 'kilobytes': 1601664, 'wave_driver_reclaims': True}``

Proxy and control: exact: a directory listing and `du -sk` over the harness worktree root; the third key is a substring over a file that does not yet exist, which reads `False` by construction

#### What to do

1. Re-run the finding's own `Read how` above against the current tree and paste its exact output into the worker report. Change no bytes. If the reading is not at target, report `blocked — not at target` with the output; do not edit any file.

2. Re-run the reading above after your change and record its output in the worker report; a reading whose command is a row probe is re-read as the row's own `Read how` cell, executed by hand, and the executed command is written into the report.

#### Scope
- Files: none
- New files: none
- Dependencies: none

#### Definition of Done
- [ ] The card's own reading returns its target after the change (the ref's `Read how` cell, re-read)
- [ ] `python3 -m unittest tests.test_version_consistency` exits 0
- [ ] Existing tests pass
- [ ] New tests cover the change
- [ ] Linting / CI passes

#### Edge cases
- The cited row is immutable; the repair lands in the files named above, never in the report that emitted it.
- A reading that already returns its target at the base commit makes this a record-only card: record it and change nothing.

#### Test scenarios
- **Unit:** the card's own reading before and after the change, and the modules the DoD names.

#### Dependencies
- Blocked by: none
- Blocks: nothing

---

### IMPL-25: Record-only re-card of OP-01: A card's `#### Scope` and its agent line must carry every path the card's own acceptance requires it to touch, including

**Source:** docs/audits/operator-findings-20260907-1545-round-14-package.md#OP-01
**Severity/Priority:** critical
**Workstream:** C — SKILL.md, review-lifecycle.md, test_runtime_execution_contract.py
**Wave:** 1
**Reasoning tier:** standard
**Test baseline:** `Ran 3117 tests in 189.7s across 56 modules (0 failed)`, `python3 tools/concurrent_test_run.py`, measured at `fd6b14ef289806b6752429ebb5d07f9f39c5e2d2`

#### Context

**Delivered and measured in round 14, never closed, because that round's verification could not be admitted.** The bytes are in the tree and this round is the first that can be admitted, so this card re-measures the finding against the current tree and closes it on that reading.

**Record-only.** If the reading is at target, record it and change nothing — that is the expected outcome. If it is **not** at target, do not repair it here: this card's scope grants no file, so a repair would be work no agent line admits — the exact defect that blocked rounds 13 and 14. Report the card `blocked — not at target` with the reading pasted, and the orchestrator cards the repair in the next round.

**A card's `#### Scope` and its agent line must carry every path the card's own acceptance requires it to touch, including a path it must REMOVE — and round 13 proved the removal half is missing, at the cost of the whole round's verification (`F-54`).** `IMPL-15` of round 13 delivered the create half: a card's `- New files:` is unioned into the agent line before any existence filter. The remove half has no rule and no reader. Measured: `IMPL-1` of the round-13 guide had `design-prototype/`'s deletion as its whole acceptance and named only the three documents it edits, so `round_evidence.py collect` refused its writer with `changed outside guide ownership: ['design-prototype/SKILL.md', … 115 paths]`, two of five wave gates are recorded blocked, and protected admission for the entire round is unreachable — 24 delivered cards closed nothing. The guide is immutable, so the round cannot be repaired; only re-planning it can. Repair shape: Step 4 states that a path a card's `#### What to do` requires it to delete is derived from that instruction and unioned into both the card's `#### Scope` and its agent line, exactly as `New files` already is; the guide-plan reader refuses a guide where a required removal path is absent from either, naming the card and the path; the round-13 guide is the fixture and it is flagged.

#### Reading at guide time

`python3 -c "import pathlib,re;g=pathlib.Path('impl-guide/SKILL.md').read_text();t=pathlib.Path('tests/test_runtime_execution_contract.py').read_text();print({'step_four_states_the_removal_union':any(re.search('delete[^.]{0,300}'+w,g,re.S+re.I) for w in ('agent line','existence filter')),'a_reader_checks_a_required_removal_path':any(w in t for w in ('required_removal','removal path','removed path')),'control_skill_read':len(g)>30000})"` — run from the repository root.

Value at emission: ``{'step_four_states_the_removal_union': True, 'a_reader_checks_a_required_removal_path': True, 'control_skill_read': True}``

Proxy and control: proxy: a bounded regex over the skill and a literal alternation over the reader; negative control: `references/version-display.md` in place of the skill; negative control → ``{'step_four_states_the_removal_union': False, 'a_reader_checks_a_required_removal_path': False, 'control_skill_read': False}``

#### What to do

1. Re-run the finding's own `Read how` above against the current tree and paste its exact output into the worker report. Change no bytes. If the reading is not at target, report `blocked — not at target` with the output; do not edit any file.

2. Re-run the reading above after your change and record its output in the worker report; a reading whose command is a row probe is re-read as the row's own `Read how` cell, executed by hand, and the executed command is written into the report.

#### Scope
- Files: none
- New files: none
- Dependencies: none

#### Definition of Done
- [ ] The card's own reading returns its target after the change (the ref's `Read how` cell, re-read)
- [ ] `python3 -m unittest tests.test_version_consistency` exits 0
- [ ] Existing tests pass
- [ ] New tests cover the change
- [ ] Linting / CI passes

#### Edge cases
- The cited row is immutable; the repair lands in the files named above, never in the report that emitted it.
- A reading that already returns its target at the base commit makes this a record-only card: record it and change nothing.

#### Test scenarios
- **Unit:** the card's own reading before and after the change, and the modules the DoD names.

#### Dependencies
- Blocked by: none
- Blocks: nothing

---

### IMPL-26: Record-only re-card of OP-05: `install.sh` links every tracked skill and never removes a link whose skill has left, so retiring a skill leaves an agen

**Source:** docs/audits/operator-findings-20260907-1545-round-14-package.md#OP-05
**Severity/Priority:** medium
**Workstream:** C — SKILL.md, review-lifecycle.md, test_runtime_execution_contract.py
**Wave:** 1
**Reasoning tier:** standard
**Test baseline:** `Ran 3117 tests in 189.7s across 56 modules (0 failed)`, `python3 tools/concurrent_test_run.py`, measured at `fd6b14ef289806b6752429ebb5d07f9f39c5e2d2`

#### Context

**Delivered and measured in round 14, never closed, because that round's verification could not be admitted.** The bytes are in the tree and this round is the first that can be admitted, so this card re-measures the finding against the current tree and closes it on that reading.

**Record-only.** If the reading is at target, record it and change nothing — that is the expected outcome. If it is **not** at target, do not repair it here: this card's scope grants no file, so a repair would be work no agent line admits — the exact defect that blocked rounds 13 and 14. Report the card `blocked — not at target` with the reading pasted, and the orchestrator cards the repair in the next round.

**`install.sh` links every tracked skill and never removes a link whose skill has left, so retiring a skill leaves an agent pointing at nothing while the installer reports success (`F-58`).** Measured after round 13's extraction: `~/.claude/skills/design-prototype` remained a symlink into the removed directory while `install.sh` printed `30 skill(s) linked` and `Done. 60 link(s) across 2 agent(s)` — 31 links existed. It compounded with a second residue: `git rm -r` removes tracked paths and nothing else, so `design-prototype/tools/node_modules/` survived at **518 MB in 37,776 files**, which kept the symlink's target resolvable and made the leak read as healthy under `test -e`. Both were found by the round's independent verifier as an observation outside its own scope, not by any gate, and both were removed by hand. Repair shape: `install.sh` prunes a link whose skill is no longer tracked and reports what it pruned beside what it linked; a reader pins that it does; the skill-removal instruction names the ignored output a `git rm -r` will not touch.

#### Reading at guide time

`python3 -c "import pathlib,re;s=pathlib.Path('install.sh').read_text();t=pathlib.Path('tests/test_lightweight_contract.py').read_text();loops=[l for l in s.splitlines() if l.strip().startswith('for ') and any(w in l for w in ('AGENT','agent_dir','target_dir'))];print({'installer_enumerates_the_agent_directory_for_stale_links':bool(loops),'loops_found':loops[:2],'installer_reports_what_it_pruned':'pruned' in s,'a_reader_pins_the_prune':'prune' in t,'control_installer_read':len(s)>1000})"` — run from the repository root.

Value at emission: ``{'installer_enumerates_the_agent_directory_for_stale_links': True, 'loops_found': ['  for entry in "$agent_dir"/*; do  # scan AGENT_DIR for retired skill links'], 'installer_reports_what_it_pruned': True, 'a_reader_pins_the_prune': True, 'control_installer_read': True}``

Proxy and control: proxy: a regex for a loop over the agent's own directory plus two literal substrings. A looser first draft probed for the word `prune` and matched an unrelated comment about replacing a dangling link for a skill that still exists — which is precisely the case the installer does handle and precisely not the case this finding is about; negative control → ``{'installer_enumerates_the_agent_directory_for_stale_links': False, 'loops_found': [], 'installer_reports_what_it_pruned': False, 'a_reader_pins_the_prune': False, 'control_installer_read': False}``

#### What to do

1. Re-run the finding's own `Read how` above against the current tree and paste its exact output into the worker report. Change no bytes. If the reading is not at target, report `blocked — not at target` with the output; do not edit any file.

2. Re-run the reading above after your change and record its output in the worker report; a reading whose command is a row probe is re-read as the row's own `Read how` cell, executed by hand, and the executed command is written into the report.

#### Scope
- Files: none
- New files: none
- Dependencies: none

#### Definition of Done
- [ ] The card's own reading returns its target after the change (the ref's `Read how` cell, re-read)
- [ ] `python3 -m unittest tests.test_version_consistency` exits 0
- [ ] Existing tests pass
- [ ] New tests cover the change
- [ ] Linting / CI passes

#### Edge cases
- The cited row is immutable; the repair lands in the files named above, never in the report that emitted it.
- A reading that already returns its target at the base commit makes this a record-only card: record it and change nothing.

#### Test scenarios
- **Unit:** the card's own reading before and after the change, and the modules the DoD names.

#### Dependencies
- Blocked by: none
- Blocks: nothing

---

### IMPL-27: Record-only re-card of IV-01: the round-12 stage-row commit wrote a narrative status cell into the file IMPL-15 owns, and IMPL-15's own new reader ref

**Source:** docs/impl-guides/operator-findings-20260906-1952-round-12-package-impl-guide-20260906-2147-verify-report-20260907-0845.md#IV-01
**Severity/Priority:** ❌ crit.
**Workstream:** C — SKILL.md, review-lifecycle.md, test_runtime_execution_contract.py
**Wave:** 1
**Reasoning tier:** standard
**Test baseline:** `Ran 3117 tests in 189.7s across 56 modules (0 failed)`, `python3 tools/concurrent_test_run.py`, measured at `fd6b14ef289806b6752429ebb5d07f9f39c5e2d2`

#### Context

**Delivered and measured in round 13, never closed, because that round's verification could not be admitted.** The bytes are in the tree and this round is the first that can be admitted, so this card re-measures the finding against the current tree and closes it on that reading.

**Record-only.** If the reading is at target, record it and change nothing — that is the expected outcome. If it is **not** at target, do not repair it here: this card's scope grants no file, so a repair would be work no agent line admits — the exact defect that blocked rounds 13 and 14. Report the card `blocked — not at target` with the reading pasted, and the orchestrator cards the repair in the next round.

Emitted by round 12's verification and delivered in round 13.

#### Reading at guide time

`python3 -c "import pathlib,re;t=pathlib.Path('docs/impl-guides/operator-findings-20260906-1952-round-12-package-impl-guide-20260906-2147-verify-report-20260907-0845.md').read_text();m=re.search(r'^' + re.escape('| ' + chr(96) + 'docs/impl-guides/operator-findings-20260906-1952-round-12-package-impl-guide-20260906-2147-verify-report-20260907-0845.md#IV-01' + chr(96) + ' |') + r'(.*)$',t,re.M);cells=[c.strip() for c in m.group(1).strip().strip(chr(124)).split(chr(124))] if m else [];print({'effects_row_cells':len(cells),'source_row_present':bool(m)})"` — run from the repository root.

Value at emission: ``{'effects_row_cells': 3, 'source_row_present': True}``

#### What to do

1. Re-run the finding's own `Read how` above against the current tree and paste its exact output into the worker report. Change no bytes. If the reading is not at target, report `blocked — not at target` with the output; do not edit any file.

2. Re-run the reading above after your change and record its output in the worker report; a reading whose command is a row probe is re-read as the row's own `Read how` cell, executed by hand, and the executed command is written into the report.

#### Scope
- Files: none
- New files: none
- Dependencies: none

#### Definition of Done
- [ ] The card's own reading returns its target after the change (the ref's `Read how` cell, re-read)
- [ ] `python3 -m unittest tests.test_version_consistency` exits 0
- [ ] Existing tests pass
- [ ] New tests cover the change
- [ ] Linting / CI passes

#### Edge cases
- The cited row is immutable; the repair lands in the files named above, never in the report that emitted it.
- A reading that already returns its target at the base commit makes this a record-only card: record it and change nothing.

#### Test scenarios
- **Unit:** the card's own reading before and after the change, and the modules the DoD names.

#### Dependencies
- Blocked by: none
- Blocks: nothing

---

### IMPL-28: `finding_guard.py check` spends about fifteen seconds re-parsing 950 Markdown artifacts on every run, single-threaded, and the operator asked for that

**Source:** docs/audits/operator-findings-20260907-1910-round-15-package.md#OP-04
**Severity/Priority:** medium
**Workstream:** D — finding_guard.py, test_finding_guard.py
**Wave:** 1
**Reasoning tier:** high
**Gate reader:** `tests/test_finding_guard.py`
**Test baseline:** `Ran 3117 tests in 189.7s across 56 modules (0 failed)`, `python3 tools/concurrent_test_run.py`, measured at `fd6b14ef289806b6752429ebb5d07f9f39c5e2d2`

#### Context

**`finding_guard.py check` spends about fifteen seconds re-parsing 950 Markdown artifacts on every run, single-threaded, and the operator asked for that cost attacked without touching the rule (`D3-D`).** The whole-corpus parse itself is not negotiable and the design records why in three independent places: there is no persisted graph by explicit choice, closure is an unordered union so any report may close any card, and referential integrity is global — a subset can prove a ref resolves but never that one dangles. Three separate attempts to narrow discovery were correctly refused, and `_discover`'s own retention boundary was removed because its operator instruction was refused by the immutability guard. What nobody measured is why reading 23.6 MB takes fifteen seconds. Profiled: `markdown_it` block tokenisation is **11.3 s of cumulative time**, `state_block.__init__` alone 4.76 s, over 953 files that are independent of one another; `Artifact` pickles to 350 B and round-trips equal, and this host has 12 cores. Repair shape: `analyze` parses the corpus across processes the way `tools/concurrent_test_run.py` already runs the suite, with a deterministic result order, a serial fallback where a pool cannot start, and byte-identical output — no exclusion, no cache, no manifest, no rule changed.

#### Reading at guide time

`python3 -c "import pathlib,sys,time;sys.path.insert(0,'.');import references.finding_guard as FG;src=pathlib.Path('references/finding_guard.py').read_text();t=time.time();FG.analyze(pathlib.Path('.'));e=time.time()-t;print({'analyze_seconds':round(e,1),'parses_across_processes':'ProcessPoolExecutor' in src or 'multiprocessing' in src,'artifacts':len(FG._discover(pathlib.Path('.'))[0])})"` — run from the repository root.

Value at emission: ``{'analyze_seconds': 12.8, 'parses_across_processes': False, 'artifacts': 954}``

Proxy and control: exact: the shipped derivation timed over the live corpus plus a substring probe for a process pool in its own source

#### What to do

**`finding_guard.py check` spends about fifteen seconds re-parsing 950 Markdown artifacts on every run, single-threaded, and the operator asked for that cost attacked without touching the rule (`D3-D`).** The whole-corpus parse itself is not negotiable and the design records why in three independent places: there is no persisted graph by explicit choice, closure is an unordered union so any report may close any card, and referential integrity is global — a subset can prove a ref resolves but never that one dangles. Three separate attempts to narrow discovery were correctly refused, and `_discover`'s own retention boundary was removed because its operator instruction was refused by the immutability guard. What nobody measured is why reading 23.6 MB takes fifteen seconds. Profiled: `markdown_it` block tokenisation is **11.3 s of cumulative time**, `state_block.__init__` alone 4.76 s, over 953 files that are independent of one another; `Artifact` pickles to 350 B and round-trips equal, and this host has 12 cores. Repair shape: `analyze` parses the corpus across processes the way `tools/concurrent_test_run.py` already runs the suite, with a deterministic result order, a serial fallback where a pool cannot start, and byte-identical output — no exclusion, no cache, no manifest, no rule changed.

2. Re-run the reading above after your change and record its output in the worker report; a reading whose command is a row probe is re-read as the row's own `Read how` cell, executed by hand, and the executed command is written into the report.

#### Scope
- Files: `references/finding_guard.py`, `tests/test_finding_guard.py`
- New files: none
- Dependencies: none

#### Definition of Done
- [ ] The card's own reading returns its target after the change (the ref's `Read how` cell, re-read)
- [ ] `python3 -m unittest tests.test_finding_guard` exits 0
- [ ] Existing tests pass
- [ ] New tests cover the change
- [ ] Linting / CI passes

#### Edge cases
- The cited row is immutable; the repair lands in the files named above, never in the report that emitted it.
- A reading that already returns its target at the base commit makes this a record-only card: record it and change nothing.

#### Test scenarios
- **Unit:** the card's own reading before and after the change, and the modules the DoD names.

#### Dependencies
- Blocked by: none
- Blocks: nothing

---

### IMPL-29: Record-only re-card of OP-03: Every test module whose subject is a path under `design-prototype/` loses its subject with the extraction, and the spec'

**Source:** docs/audits/operator-findings-20260907-1003-round-13-package.md#OP-03
**Severity/Priority:** medium
**Workstream:** D — finding_guard.py, test_finding_guard.py
**Wave:** 1
**Reasoning tier:** high
**Test baseline:** `Ran 3117 tests in 189.7s across 56 modules (0 failed)`, `python3 tools/concurrent_test_run.py`, measured at `fd6b14ef289806b6752429ebb5d07f9f39c5e2d2`

#### Context

**Delivered and measured in round 13, never closed, because that round's verification could not be admitted.** The bytes are in the tree and this round is the first that can be admitted, so this card re-measures the finding against the current tree and closes it on that reading.

**Record-only.** If the reading is at target, record it and change nothing — that is the expected outcome. If it is **not** at target, do not repair it here: this card's scope grants no file, so a repair would be work no agent line admits — the exact defect that blocked rounds 13 and 14. Report the card `blocked — not at target` with the reading pasted, and the orchestrator cards the repair in the next round.

**Every test module whose subject is a path under `design-prototype/` loses its subject with the extraction, and the spec's own count of five undercounts the set (E-03, measured here: fourteen modules resolve such a path).** The five the spec names are `test_design_prototype_implementation_spec_contract` (96 lines, 4 tests), `…_product_contract` (119, 5), `…_scaffold_contract` (179, 6), `…_stakeholder_loop` (581, 19) and `test_node_runtime_contract` (476, 24) — 1,451 lines and 58 tests exactly. **Two more lose their whole subject and are not in that count:** `test_prototype_refresh_workflow_contract` reads `design-prototype/templates/prototype-refresh.yml` (455 lines, 7 tests) and `test_npm_audit_workflow_contract` reads the `.github/workflows/tests.yml` steps that name `design-prototype/tools` (327 lines, 8 tests). **One is reduced, not deleted:** `test_prototype_delivery_handoff_contract` (977 lines, 19 tests) keeps every assertion about the package route `OP-06` preserves and loses only the ones resolving a local `design-prototype/` path. **Six survive with a fixture string to update** — `test_context_budget_rerecord`, `test_lifecycle_gate_dispatch`, `test_probe_runner`, `test_runtime_execution_contract`, `test_skill_behaviour`, `test_skill_payload_budget` and `test_version_consistency` name the directory in a fixture, an allowlist or a docstring rather than reading it. Repair shape: the seven leave with the helper `tests/node_runtime.py`; the eighth is reduced; the survivors' strings are corrected; the runner's module count drops by seven and every remaining module passes.

#### Reading at guide time

`python3 -c "import pathlib,re;ts=sorted(pathlib.Path('tests').glob('*.py'));hit=[p.name for p in ts if re.search(r'[\'\"]design-prototype[\'\"/]',p.read_text())];print({'test_modules_resolving_a_design_prototype_path':len(hit),'names':sorted(hit),'total_test_files':len(ts)})"` — run from the repository root.

Value at emission: ``{'test_modules_resolving_a_design_prototype_path': 1, 'names': ['test_skill_behaviour.py'], 'total_test_files': 60}``

Proxy and control: proxy: a regex for the directory name in a quoted or path position inside `tests/*.py`, which does not match the same name in prose; negative control: `references/` in place of `tests/`; negative control → ``{'test_modules_resolving_a_design_prototype_path': 0, 'names': [], 'total_test_files': 4}``

#### What to do

1. Re-run the finding's own `Read how` above against the current tree and paste its exact output into the worker report. Change no bytes. If the reading is not at target, report `blocked — not at target` with the output; do not edit any file.

2. Re-run the reading above after your change and record its output in the worker report; a reading whose command is a row probe is re-read as the row's own `Read how` cell, executed by hand, and the executed command is written into the report.

#### Scope
- Files: none
- New files: none
- Dependencies: none

#### Definition of Done
- [ ] The card's own reading returns its target after the change (the ref's `Read how` cell, re-read)
- [ ] `python3 -m unittest tests.test_version_consistency` exits 0
- [ ] Existing tests pass
- [ ] New tests cover the change
- [ ] Linting / CI passes

#### Edge cases
- The cited row is immutable; the repair lands in the files named above, never in the report that emitted it.
- A reading that already returns its target at the base commit makes this a record-only card: record it and change nothing.

#### Test scenarios
- **Unit:** the card's own reading before and after the change, and the modules the DoD names.

#### Dependencies
- Blocked by: none
- Blocks: nothing

---

### IMPL-30: Record-only re-card of OP-07: The CI workflow runs 21 lines of Node steps against `design-prototype/tools` and Dependabot watches its npm manifest

**Source:** docs/audits/operator-findings-20260907-1003-round-13-package.md#OP-07
**Severity/Priority:** medium
**Workstream:** D — finding_guard.py, test_finding_guard.py
**Wave:** 1
**Reasoning tier:** high
**Test baseline:** `Ran 3117 tests in 189.7s across 56 modules (0 failed)`, `python3 tools/concurrent_test_run.py`, measured at `fd6b14ef289806b6752429ebb5d07f9f39c5e2d2`

#### Context

**Delivered and measured in round 13, never closed, because that round's verification could not be admitted.** The bytes are in the tree and this round is the first that can be admitted, so this card re-measures the finding against the current tree and closes it on that reading.

**Record-only.** If the reading is at target, record it and change nothing — that is the expected outcome. If it is **not** at target, do not repair it here: this card's scope grants no file, so a repair would be work no agent line admits — the exact defect that blocked rounds 13 and 14. Report the card `blocked — not at target` with the reading pasted, and the orchestrator cards the repair in the next round.

**The CI workflow runs 21 lines of Node steps against `design-prototype/tools` and Dependabot watches its npm manifest (E-07).** Neither survives the extraction, and a workflow step whose working directory does not exist fails the job rather than skipping it. Repair shape: both files stop naming the directory; the workflow keeps its Python half; `tests/test_ci_runs_the_lossless_guard`'s four approved `base=` values and its mutation cases stay intact and green over the edited file.

#### Reading at guide time

`python3 -c "import pathlib;w=pathlib.Path('.github/workflows/tests.yml').read_text();d=pathlib.Path('.github/dependabot.yml').read_text();print({'workflow_lines_naming_the_directory':sum(1 for l in w.splitlines() if 'design-prototype' in l),'dependabot_lines_naming_the_directory':sum(1 for l in d.splitlines() if 'design-prototype' in l),'control_workflow_read':len(w)>500})"` — run from the repository root.

Value at emission: ``{'workflow_lines_naming_the_directory': 0, 'dependabot_lines_naming_the_directory': 0, 'control_workflow_read': True}``

Proxy and control: exact: a per-line substring count over the two tracked files, no proxy beyond the count itself

#### What to do

1. Re-run the finding's own `Read how` above against the current tree and paste its exact output into the worker report. Change no bytes. If the reading is not at target, report `blocked — not at target` with the output; do not edit any file.

2. Re-run the reading above after your change and record its output in the worker report; a reading whose command is a row probe is re-read as the row's own `Read how` cell, executed by hand, and the executed command is written into the report.

#### Scope
- Files: none
- New files: none
- Dependencies: none

#### Definition of Done
- [ ] The card's own reading returns its target after the change (the ref's `Read how` cell, re-read)
- [ ] `python3 -m unittest tests.test_version_consistency` exits 0
- [ ] Existing tests pass
- [ ] New tests cover the change
- [ ] Linting / CI passes

#### Edge cases
- The cited row is immutable; the repair lands in the files named above, never in the report that emitted it.
- A reading that already returns its target at the base commit makes this a record-only card: record it and change nothing.

#### Test scenarios
- **Unit:** the card's own reading before and after the change, and the modules the DoD names.

#### Dependencies
- Blocked by: none
- Blocks: nothing

---

### IMPL-31: Record-only re-card of OP-11: A finding reference is formatted by hand wherever a renderer needs one, and the tenth finding of a report was minted `#O

**Source:** docs/audits/operator-findings-20260907-1003-round-13-package.md#OP-11
**Severity/Priority:** medium
**Workstream:** D — finding_guard.py, test_finding_guard.py
**Wave:** 1
**Reasoning tier:** high
**Test baseline:** `Ran 3117 tests in 189.7s across 56 modules (0 failed)`, `python3 tools/concurrent_test_run.py`, measured at `fd6b14ef289806b6752429ebb5d07f9f39c5e2d2`

#### Context

**Delivered and measured in round 13, never closed, because that round's verification could not be admitted.** The bytes are in the tree and this round is the first that can be admitted, so this card re-measures the finding against the current tree and closes it on that reading.

**Record-only.** If the reading is at target, record it and change nothing — that is the expected outcome. If it is **not** at target, do not repair it here: this card's scope grants no file, so a repair would be work no agent line admits — the exact defect that blocked rounds 13 and 14. Report the card `blocked — not at target` with the reading pasted, and the orchestrator cards the repair in the next round.

**A finding reference is formatted by hand wherever a renderer needs one, and the tenth finding of a report was minted `#OP-010` instead of `#OP-10`, which cost a full guide re-render (`F-40`, E-11).** The three-digit ref never reached a committed artifact — it was caught during the render — so the corpus count is already `0` and the defect is a *shape nothing prevents*, not a live wrong reference. Repair shape: one helper mints `{report}#OP-{n:02d}` and every renderer calls it; a reader over the guide and audit corpus refuses a `#OP-0\d\d` shape, so a three-digit ref cannot reach a committed artifact at all; the corpus count stays `0` and now stays `0` for a reason.

#### Reading at guide time

`python3 -c "import re,pathlib;ts=sorted(pathlib.Path('tests').glob('test_*.py'))+sorted(pathlib.Path('tools').glob('*.py'));fs=sorted(pathlib.Path('docs/impl-guides').glob('*.md'))+sorted(pathlib.Path('docs/audits').glob('*.md'));bad=sorted({f.name for f in fs if re.search(r'#OP-0[0-9][0-9]',f.read_text(errors='ignore'))});mint=[p.name for p in ts if any(l.startswith('def ') and 'mint' in l for l in p.read_text().splitlines())];print({'a_reader_refuses_the_three_digit_shape':any('three-digit' in p.read_text() or 'three_digit' in p.read_text() for p in ts),'a_single_minting_helper_exists':bool(mint),'minting_helpers':mint,'lifecycle_artifacts_carrying_a_three_digit_op_ref':len(bad),'readers_swept':len(ts),'artifacts_swept':len(fs)})"` — run from the repository root.

Value at emission: ``{'a_reader_refuses_the_three_digit_shape': True, 'a_single_minting_helper_exists': True, 'minting_helpers': ['test_falsifiable_card_contract.py'], 'lifecycle_artifacts_carrying_a_three_digit_op_ref': 3, 'readers_swept': 76, 'artifacts_swept': 948}``

Proxy and control: proxy: a literal search for `three-digit` and `three_digit` in a reader body, a `def` line scan for `mint` that lists every name it matches, and a shape regex over the report and guide corpus. A looser first draft matched the unrelated helper `waiver_finding_reference` and reported a minting helper that does not exist; the tightened form and the list of names it matches are what is recorded here; negative control → ``{'a_reader_refuses_the_three_digit_shape': False, 'a_single_minting_helper_exists': False, 'minting_helpers': [], 'lifecycle_artifacts_carrying_a_three_digit_op_ref': 1, 'readers_swept': 0, 'artifacts_swept': 21}``

#### What to do

1. Re-run the finding's own `Read how` above against the current tree and paste its exact output into the worker report. Change no bytes. If the reading is not at target, report `blocked — not at target` with the output; do not edit any file.

2. Re-run the reading above after your change and record its output in the worker report; a reading whose command is a row probe is re-read as the row's own `Read how` cell, executed by hand, and the executed command is written into the report.

#### Scope
- Files: none
- New files: none
- Dependencies: none

#### Definition of Done
- [ ] The card's own reading returns its target after the change (the ref's `Read how` cell, re-read)
- [ ] `python3 -m unittest tests.test_version_consistency` exits 0
- [ ] Existing tests pass
- [ ] New tests cover the change
- [ ] Linting / CI passes

#### Edge cases
- The cited row is immutable; the repair lands in the files named above, never in the report that emitted it.
- A reading that already returns its target at the base commit makes this a record-only card: record it and change nothing.

#### Test scenarios
- **Unit:** the card's own reading before and after the change, and the modules the DoD names.

#### Dependencies
- Blocked by: none
- Blocks: nothing

---

### IMPL-32: Record-only re-card of OP-15: Nothing says a specification and its source report are two different commits, and the natural reading of one promotion p

**Source:** docs/audits/operator-findings-20260907-1003-round-13-package.md#OP-15
**Severity/Priority:** medium
**Workstream:** D — finding_guard.py, test_finding_guard.py
**Wave:** 1
**Reasoning tier:** high
**Test baseline:** `Ran 3117 tests in 189.7s across 56 modules (0 failed)`, `python3 tools/concurrent_test_run.py`, measured at `fd6b14ef289806b6752429ebb5d07f9f39c5e2d2`

#### Context

**Delivered and measured in round 13, never closed, because that round's verification could not be admitted.** The bytes are in the tree and this round is the first that can be admitted, so this card re-measures the finding against the current tree and closes it on that reading.

**Record-only.** If the reading is at target, record it and change nothing — that is the expected outcome. If it is **not** at target, do not repair it here: this card's scope grants no file, so a repair would be work no agent line admits — the exact defect that blocked rounds 13 and 14. Report the card `blocked — not at target` with the reading pasted, and the orchestrator cards the repair in the next round.

**Nothing says a specification and its source report are two different commits, and the natural reading of one promotion producing one commit is wrong (E-15, measured twice this cycle).** Staging `docs/specs/round-12-package-*.md` beside the report and running the staged-role dispatcher over both returns `{"disposition": "refused"}` with `parse_shape: non-lifecycle repository path` — correct behaviour, after both gates had already run. The ordering matters twice over: `add-to-cycle` warns that an untracked path anywhere refuses the whole plan, so the specification must be **committed before** the report is staged. Repair shape: `operator-brief/SKILL.md` states the two-commit route in one sentence at promotion; `references/review-lifecycle.md` `### Staged role gate` names the documentation-path disposition among the shapes it lists; a reader pins both. No code changes — the dispatcher already behaves correctly.

#### Reading at guide time

`python3 -c "import pathlib,re;o=pathlib.Path('operator-brief/SKILL.md').read_text();r=pathlib.Path('references/review-lifecycle.md').read_text();i=r.index('### Staged role gate');sec=r[i:i+6000];print({'operator_brief_states_the_two_commit_route':any(re.search('docs/specs[^.]{0,300}'+w,o,re.S+re.I) for w in ('separate commit','two commits','its own commit')),'staged_gate_names_the_documentation_path_disposition':'documentation path' in sec.lower(),'control_section_read':len(sec)>2000})"` — run from the repository root.

Value at emission: ``{'operator_brief_states_the_two_commit_route': True, 'staged_gate_names_the_documentation_path_disposition': True, 'control_section_read': True}``

Proxy and control: proxy: a bounded regex over the skill and a substring over the sliced gate section; negative control: `references/version-display.md` in place of the skill and the `## Lifecycle` heading slice in place of the gate section; negative control → ``{'operator_brief_states_the_two_commit_route': False, 'staged_gate_names_the_documentation_path_disposition': False, 'control_section_read': False}``

#### What to do

1. Re-run the finding's own `Read how` above against the current tree and paste its exact output into the worker report. Change no bytes. If the reading is not at target, report `blocked — not at target` with the output; do not edit any file.

2. Re-run the reading above after your change and record its output in the worker report; a reading whose command is a row probe is re-read as the row's own `Read how` cell, executed by hand, and the executed command is written into the report.

#### Scope
- Files: none
- New files: none
- Dependencies: none

#### Definition of Done
- [ ] The card's own reading returns its target after the change (the ref's `Read how` cell, re-read)
- [ ] `python3 -m unittest tests.test_version_consistency` exits 0
- [ ] Existing tests pass
- [ ] New tests cover the change
- [ ] Linting / CI passes

#### Edge cases
- The cited row is immutable; the repair lands in the files named above, never in the report that emitted it.
- A reading that already returns its target at the base commit makes this a record-only card: record it and change nothing.

#### Test scenarios
- **Unit:** the card's own reading before and after the change, and the modules the DoD names.

#### Dependencies
- Blocked by: none
- Blocks: nothing

---

### IMPL-33: Record-only re-card of OP-19: An expected effect whose `Read how` greps a harness transcript for a JSON key can never return anything but zero, becaus

**Source:** docs/audits/operator-findings-20260907-1003-round-13-package.md#OP-19
**Severity/Priority:** medium
**Workstream:** D — finding_guard.py, test_finding_guard.py
**Wave:** 1
**Reasoning tier:** high
**Test baseline:** `Ran 3117 tests in 189.7s across 56 modules (0 failed)`, `python3 tools/concurrent_test_run.py`, measured at `fd6b14ef289806b6752429ebb5d07f9f39c5e2d2`

#### Context

**Delivered and measured in round 13, never closed, because that round's verification could not be admitted.** The bytes are in the tree and this round is the first that can be admitted, so this card re-measures the finding against the current tree and closes it on that reading.

**Record-only.** If the reading is at target, record it and change nothing — that is the expected outcome. If it is **not** at target, do not repair it here: this card's scope grants no file, so a repair would be work no agent line admits — the exact defect that blocked rounds 13 and 14. Report the card `blocked — not at target` with the reading pasted, and the orchestrator cards the repair in the next round.

**An expected effect whose `Read how` greps a harness transcript for a JSON key can never return anything but zero, because the transport stores every tool result as a JSON string and escapes the key (E-19, measured twice — once by this round's repair writer and once independently by the orchestrator).** `docs/impl-guides/merged-review-v6-impl-guide-20260903-2234-verify-report-20260904-0305.md#IV-08`'s cell counts `agent-*.jsonl` files containing both `worker-terminal-receipt-v1` and the literal `"schema"`. Measured over 940 transcripts: **0** carry the bare key, **223** carry the escaped `\"schema\"`, and **263** carry the schema name. The repair writer ran the shipped gate for real four times over round 12's preserved wave inputs, all four exit 0 with real canonical receipts, and its own transcript now carries 25 occurrences — and the reading still reads 0. It is not measuring the mechanism; it is measuring the transport's quoting, and it has reported the same 0 at emission, at delivery and at verification while the mechanism went from absent to shipped. Repair shape: the rubric says an observable that reaches its subject through a harness transcript's raw bytes is inadmissible, because the transport re-encodes it — the reading must run the mechanism or read the artifact the mechanism writes; a reader flags a `Read how` that greps a transcript path for a quoted JSON key. `IV-08`'s own cell is the fixture. **The committed card and the committed finding are not edited**; what changes is what a future cell may claim.

#### Reading at guide time

`python3 -c "import pathlib;root=pathlib.Path('/Users/botmateusz/.claude/projects/-Users-botmateusz-workspaces-claude-claude-skills');fs=list(root.rglob('agent-*.jsonl'));q=chr(34);b=chr(92)+q;print({'transcripts':len(fs),'containing_the_bare_json_key':sum(1 for f in fs if q+'schema'+q in f.read_text(errors='ignore')),'containing_the_escaped_json_key':sum(1 for f in fs if b+'schema'+b in f.read_text(errors='ignore')),'containing_the_schema_name':sum(1 for f in fs if 'worker-terminal-receipt-v1' in f.read_text(errors='ignore'))})"` — run from the repository root.

Value at emission: ``{'transcripts': 960, 'containing_the_bare_json_key': 0, 'containing_the_escaped_json_key': 234, 'containing_the_schema_name': 283}``

Proxy and control: exact: three literal substring sweeps over the same transcript set the cited cell itself sweeps, with the bare and escaped forms counted separately so the two are distinguishable; negative control → ``{'transcripts': 0, 'containing_the_bare_json_key': 0, 'containing_the_escaped_json_key': 0, 'containing_the_schema_name': 0}``

#### What to do

1. Re-run the finding's own `Read how` above against the current tree and paste its exact output into the worker report. Change no bytes. If the reading is not at target, report `blocked — not at target` with the output; do not edit any file.

2. Re-run the reading above after your change and record its output in the worker report; a reading whose command is a row probe is re-read as the row's own `Read how` cell, executed by hand, and the executed command is written into the report.

#### Scope
- Files: none
- New files: none
- Dependencies: none

#### Definition of Done
- [ ] The card's own reading returns its target after the change (the ref's `Read how` cell, re-read)
- [ ] `python3 -m unittest tests.test_version_consistency` exits 0
- [ ] Existing tests pass
- [ ] New tests cover the change
- [ ] Linting / CI passes

#### Edge cases
- The cited row is immutable; the repair lands in the files named above, never in the report that emitted it.
- A reading that already returns its target at the base commit makes this a record-only card: record it and change nothing.

#### Test scenarios
- **Unit:** the card's own reading before and after the change, and the modules the DoD names.

#### Dependencies
- Blocked by: none
- Blocks: nothing

---

### IMPL-34: Record-only re-card of OP-03: The guide renderer has never emitted `Gate reader:`, and the reader that would refuse a guide for it is deliberately out

**Source:** docs/audits/operator-findings-20260907-1545-round-14-package.md#OP-03
**Severity/Priority:** high
**Workstream:** D — finding_guard.py, test_finding_guard.py
**Wave:** 1
**Reasoning tier:** high
**Test baseline:** `Ran 3117 tests in 189.7s across 56 modules (0 failed)`, `python3 tools/concurrent_test_run.py`, measured at `fd6b14ef289806b6752429ebb5d07f9f39c5e2d2`

#### Context

**Delivered and measured in round 14, never closed, because that round's verification could not be admitted.** The bytes are in the tree and this round is the first that can be admitted, so this card re-measures the finding against the current tree and closes it on that reading.

**Record-only.** If the reading is at target, record it and change nothing — that is the expected outcome. If it is **not** at target, do not repair it here: this card's scope grants no file, so a repair would be work no agent line admits — the exact defect that blocked rounds 13 and 14. Report the card `blocked — not at target` with the reading pasted, and the orchestrator cards the repair in the next round.

**The guide renderer has never emitted `**Gate reader:**`, and the reader that would refuse a guide for it is deliberately outside the gate that admits a guide — so the defect reaches a committed, immutable artifact every time (`F-56`).** Three occurrences of one shape: `merged-review-v6-…-2234.md` carries 15, `…-round-12-package-impl-guide-20260906-2147.md` carries 32, `…-round-13-package-impl-guide-20260907-1127.md` carries 10 — each in proportion to how many of its cards name a gate reader. All three are recorded in `GATE_READER_SCOPE_DEFECT_CEILING` because a committed guide has no legal repair. The second half is what makes it structural: `tests/test_gate_reader_scope_contract.py` is absent from `GATE_COMMANDS` by its own docstring's design, so `derive_staged_gate_plan` can never select it and the staged-role dispatcher that admits a guide never runs the one reader that would refuse it. Same class as `F-46` and `IV-01` — a gate input measured after its own gate — except the artifact is immutable by the time anyone looks. Repair shape: the card header carries `**Gate reader:**` for every card whose `#### Scope` names one, and a guide's own admission runs that reader before the commit, without making the module a gate whose reddening blocks an unrelated staged role.

#### Reading at guide time

`python3 -c "import sys;sys.path.insert(0,'.');import tests.test_gate_reader_scope_contract as M;from tools import lifecycle_gate_dispatch as D;mods=set();[mods.update(str(x) for x in getattr(c,'argv',()) ) for c in D.GATE_COMMANDS.values()];print({'guides_at_a_recorded_ceiling':len(M.GATE_READER_SCOPE_DEFECT_CEILING),'total_recorded_defects':sum(M.GATE_READER_SCOPE_DEFECT_CEILING.values()),'guide_gate_runs_the_reader':any('gate_reader_scope' in m for m in mods)})"` — run from the repository root.

Value at emission: ``{'guides_at_a_recorded_ceiling': 3, 'total_recorded_defects': 60, 'guide_gate_runs_the_reader': True}``

Proxy and control: exact: the module's own ceiling dict and the dispatcher's own command table, no proxy

#### What to do

1. Re-run the finding's own `Read how` above against the current tree and paste its exact output into the worker report. Change no bytes. If the reading is not at target, report `blocked — not at target` with the output; do not edit any file.

2. Re-run the reading above after your change and record its output in the worker report; a reading whose command is a row probe is re-read as the row's own `Read how` cell, executed by hand, and the executed command is written into the report.

#### Scope
- Files: none
- New files: none
- Dependencies: none

#### Definition of Done
- [ ] The card's own reading returns its target after the change (the ref's `Read how` cell, re-read)
- [ ] `python3 -m unittest tests.test_version_consistency` exits 0
- [ ] Existing tests pass
- [ ] New tests cover the change
- [ ] Linting / CI passes

#### Edge cases
- The cited row is immutable; the repair lands in the files named above, never in the report that emitted it.
- A reading that already returns its target at the base commit makes this a record-only card: record it and change nothing.

#### Test scenarios
- **Unit:** the card's own reading before and after the change, and the modules the DoD names.

#### Dependencies
- Blocked by: none
- Blocks: nothing

---

### IMPL-35: Record-only re-card of OP-07: The toolkit cannot bump its own version: the rule compares every committed report against the LIVE `version.txt` rather 

**Source:** docs/audits/operator-findings-20260907-1545-round-14-package.md#OP-07
**Severity/Priority:** high
**Workstream:** D — finding_guard.py, test_finding_guard.py
**Wave:** 1
**Reasoning tier:** high
**Test baseline:** `Ran 3117 tests in 189.7s across 56 modules (0 failed)`, `python3 tools/concurrent_test_run.py`, measured at `fd6b14ef289806b6752429ebb5d07f9f39c5e2d2`

#### Context

**Delivered and measured in round 14, never closed, because that round's verification could not be admitted.** The bytes are in the tree and this round is the first that can be admitted, so this card re-measures the finding against the current tree and closes it on that reading.

**Record-only.** If the reading is at target, record it and change nothing — that is the expected outcome. If it is **not** at target, do not repair it here: this card's scope grants no file, so a repair would be work no agent line admits — the exact defect that blocked rounds 13 and 14. Report the card `blocked — not at target` with the reading pasted, and the orchestrator cards the repair in the next round.

**The toolkit cannot bump its own version: the rule compares every committed report against the LIVE `version.txt` rather than against the version at that report's own adding commit, so a bump reddens every earlier report permanently (`F-60`).** A committed report is immutable and cannot be edited to say a number that did not exist when it was written. Measured directly: the operator authorised `14.0.0` for the removal of a whole skill — breaking by semver and by `review-cycle/SKILL.md`'s own version-bump gate — and `version.txt` `13.0.0` → `14.0.0` plus the matching `CLAUDE.md` figure and a `CHANGELOG.md` entry produced exactly three failures, one per post-rule implementation report (`…-0649.md`, `…-1057.md`, `…-1434.md`). `tests.test_version_consistency` stayed green, because it checks the figure agrees across the three gate documents, which it did. **This is why a removed skill shipped under an unchanged major.** Repair shape: `toolkit_version_errors` takes the version at the report's own adding commit — `git show <adding commit>:version.txt`, and `paths_added_before` already walks adding commits for this module — falling back to the tree version only for a staged-new report that has none; the three reports above are the fixture, and the bump the operator already authorised lands behind the corrected gate.

#### Reading at guide time

`python3 -c "import inspect,sys;sys.path.insert(0,'.');import tests.test_report_content_contract as M;src=inspect.getsource(M.toolkit_version_errors);print({'reads_the_live_tree_version':'_tree_toolkit_version' in src,'reads_the_reports_own_commit':'git show' in src or 'adding' in src,'tree_version':M._tree_toolkit_version()})"` — run from the repository root.

Value at emission: ``{'reads_the_live_tree_version': True, 'reads_the_reports_own_commit': True, 'tree_version': '14.0.0'}``

Proxy and control: exact: the shipped function's own source read through `inspect`, no proxy

#### What to do

1. Re-run the finding's own `Read how` above against the current tree and paste its exact output into the worker report. Change no bytes. If the reading is not at target, report `blocked — not at target` with the output; do not edit any file.

2. Re-run the reading above after your change and record its output in the worker report; a reading whose command is a row probe is re-read as the row's own `Read how` cell, executed by hand, and the executed command is written into the report.

#### Scope
- Files: none
- New files: none
- Dependencies: none

#### Definition of Done
- [ ] The card's own reading returns its target after the change (the ref's `Read how` cell, re-read)
- [ ] `python3 -m unittest tests.test_version_consistency` exits 0
- [ ] Existing tests pass
- [ ] New tests cover the change
- [ ] Linting / CI passes

#### Edge cases
- The cited row is immutable; the repair lands in the files named above, never in the report that emitted it.
- A reading that already returns its target at the base commit makes this a record-only card: record it and change nothing.

#### Test scenarios
- **Unit:** the card's own reading before and after the change, and the modules the DoD names.

#### Dependencies
- Blocked by: none
- Blocks: nothing

---

### IMPL-36: Record-only re-card of IV-03: the round-12 implementation report records implemented for IMPL-41 while asserting it is measurement-only, against its o

**Source:** docs/impl-guides/operator-findings-20260906-1952-round-12-package-impl-guide-20260906-2147-verify-report-20260907-0845.md#IV-03
**Severity/Priority:** ⚠️ med.
**Workstream:** D — finding_guard.py, test_finding_guard.py
**Wave:** 1
**Reasoning tier:** high
**Test baseline:** `Ran 3117 tests in 189.7s across 56 modules (0 failed)`, `python3 tools/concurrent_test_run.py`, measured at `fd6b14ef289806b6752429ebb5d07f9f39c5e2d2`

#### Context

**Delivered and measured in round 13, never closed, because that round's verification could not be admitted.** The bytes are in the tree and this round is the first that can be admitted, so this card re-measures the finding against the current tree and closes it on that reading.

**Record-only.** If the reading is at target, record it and change nothing — that is the expected outcome. If it is **not** at target, do not repair it here: this card's scope grants no file, so a repair would be work no agent line admits — the exact defect that blocked rounds 13 and 14. Report the card `blocked — not at target` with the reading pasted, and the orchestrator cards the repair in the next round.

Emitted by round 12's verification and delivered in round 13.

#### Reading at guide time

`python3 -c "import pathlib,re;t=pathlib.Path('docs/impl-guides/operator-findings-20260906-1952-round-12-package-impl-guide-20260906-2147-verify-report-20260907-0845.md').read_text();m=re.search(r'^' + re.escape('| ' + chr(96) + 'docs/impl-guides/operator-findings-20260906-1952-round-12-package-impl-guide-20260906-2147-verify-report-20260907-0845.md#IV-03' + chr(96) + ' |') + r'(.*)$',t,re.M);cells=[c.strip() for c in m.group(1).strip().strip(chr(124)).split(chr(124))] if m else [];print({'effects_row_cells':len(cells),'source_row_present':bool(m)})"` — run from the repository root.

Value at emission: ``{'effects_row_cells': 3, 'source_row_present': True}``

#### What to do

1. Re-run the finding's own `Read how` above against the current tree and paste its exact output into the worker report. Change no bytes. If the reading is not at target, report `blocked — not at target` with the output; do not edit any file.

2. Re-run the reading above after your change and record its output in the worker report; a reading whose command is a row probe is re-read as the row's own `Read how` cell, executed by hand, and the executed command is written into the report.

#### Scope
- Files: none
- New files: none
- Dependencies: none

#### Definition of Done
- [ ] The card's own reading returns its target after the change (the ref's `Read how` cell, re-read)
- [ ] `python3 -m unittest tests.test_version_consistency` exits 0
- [ ] Existing tests pass
- [ ] New tests cover the change
- [ ] Linting / CI passes

#### Edge cases
- The cited row is immutable; the repair lands in the files named above, never in the report that emitted it.
- A reading that already returns its target at the base commit makes this a record-only card: record it and change nothing.

#### Test scenarios
- **Unit:** the card's own reading before and after the change, and the modules the DoD names.

#### Dependencies
- Blocked by: none
- Blocks: nothing

---

## Execution plan

Resolve runtime and workspace mode per `references/runtime-execution.md`. Compose by ownership and dependencies first; split by tier/profile only when the launch call requires it. All waves remain inside this guide's initial `/start-impl` attempt and do not consume `delivery_round`. That attempt's fresh verify completes one round; a dirty exact repair starts the next one. Each agent owns its listed files, and no agent line carries a tier range.

### Guide execution wave 1 (parallel)
- **Agent 1 — Workstream A: continuous-mode.md, SKILL.md, test_continuous_mode_contract.py** — IMPL-1, IMPL-2, IMPL-3, IMPL-4, IMPL-5, IMPL-6, IMPL-7, IMPL-8, IMPL-9 — files: `references/continuous-mode.md`, `review-cycle/SKILL.md`, `tests/test_continuous_mode_contract.py` — complexity: L — reasoning: high
- **Agent 2 — Workstream B: runtime-execution.md, test_round_evidence.py, round_evidence.py** — IMPL-10, IMPL-11, IMPL-12, IMPL-13, IMPL-14, IMPL-15, IMPL-16, IMPL-17, IMPL-18 — files: `references/runtime-execution.md`, `tests/test_round_evidence.py`, `tools/round_evidence.py` — complexity: L — reasoning: high
- **Agent 3 — Workstream C: SKILL.md, review-lifecycle.md, test_runtime_execution_contract.py** — IMPL-19, IMPL-20, IMPL-21, IMPL-22, IMPL-23, IMPL-24, IMPL-25, IMPL-26, IMPL-27 — files: `impl-guide/SKILL.md`, `references/review-lifecycle.md`, `tests/test_runtime_execution_contract.py` — complexity: L — reasoning: standard
- **Agent 4 — Workstream D: finding_guard.py, test_finding_guard.py** — IMPL-28, IMPL-29, IMPL-30, IMPL-31, IMPL-32, IMPL-33, IMPL-34, IMPL-35, IMPL-36 — files: `references/finding_guard.py`, `tests/test_finding_guard.py` — complexity: L — reasoning: high

### Integration (after the last wave) — the integration writer
- Re-record the context budget (`python3 tools/context_budget_rerecord.py apply`, then `check`) **before** the verdict run, not after (`F-46`), run `./install.sh`, reclaim the round's own harness worktrees, take the whole-tree verdict once at the round's result commit and diff its record-set block against round 14's, retain this round's generated inputs under `docs/cycle-state/evidence/round-15/`, and write the implementation report from the wave facts with `python3 tools/round_close.py report`.

| Guide execution wave | Agents | Cards | Complexity | Reasoning | Start profile | Dependencies | Target repository | Fast lane | Wave lane | Full lane |
|-------|--------|-------|------------|-----------|---------------|---------------|--------------------|-----------|-----------|-----------|
| 1 | 4 | 36 | L | high, standard | default | none | `/Users/botmateusz/workspaces/claude/claude-skills` | `full — references/gate-depth.md admits no gate point below full` | `full — references/gate-depth.md admits no gate point below full` | `python3 tools/concurrent_test_run.py` |

The three lane cells are the target repository's own declaration, read rather than invented: `references/gate-depth.md` admits no gate point below `full` for this repository, so both shallower lanes record `full` with that reason, and the full lane is the published runner.

## Handoff
- Source: `docs/audits/operator-findings-20260907-1910-round-15-package.md`, `docs/audits/operator-findings-20260907-1003-round-13-package.md`, `docs/audits/operator-findings-20260907-1545-round-14-package.md`, `docs/impl-guides/operator-findings-20260906-1952-round-12-package-impl-guide-20260906-2147-verify-report-20260907-0845.md`, `docs/audits/outcome-review-operator-findings-20260907-1003-round-13-package-20260907-1500.md`
- Scope: `docs/audits/operator-findings-20260907-1910-round-15-package.md#OP-01`, `docs/audits/operator-findings-20260907-1003-round-13-package.md#OP-02`, `docs/audits/operator-findings-20260907-1003-round-13-package.md#OP-06`, `docs/audits/operator-findings-20260907-1003-round-13-package.md#OP-10`, `docs/audits/operator-findings-20260907-1003-round-13-package.md#OP-14`, `docs/audits/operator-findings-20260907-1003-round-13-package.md#OP-18`, `docs/audits/operator-findings-20260907-1545-round-14-package.md#OP-02`, `docs/audits/operator-findings-20260907-1545-round-14-package.md#OP-06`, `docs/impl-guides/operator-findings-20260906-1952-round-12-package-impl-guide-20260906-2147-verify-report-20260907-0845.md#IV-02`, `docs/audits/operator-findings-20260907-1910-round-15-package.md#OP-02`, `docs/audits/operator-findings-20260907-1003-round-13-package.md#OP-04`, `docs/audits/operator-findings-20260907-1003-round-13-package.md#OP-08`, `docs/audits/operator-findings-20260907-1003-round-13-package.md#OP-12`, `docs/audits/operator-findings-20260907-1003-round-13-package.md#OP-16`, `docs/audits/operator-findings-20260907-1003-round-13-package.md#OP-20`, `docs/audits/operator-findings-20260907-1545-round-14-package.md#OP-04`, `docs/audits/outcome-review-operator-findings-20260907-1003-round-13-package-20260907-1500.md#EFF-01`, `docs/impl-guides/operator-findings-20260906-1952-round-12-package-impl-guide-20260906-2147-verify-report-20260907-0845.md#IV-04`, `docs/audits/operator-findings-20260907-1910-round-15-package.md#OP-03`, `docs/audits/operator-findings-20260907-1003-round-13-package.md#OP-01`, `docs/audits/operator-findings-20260907-1003-round-13-package.md#OP-05`, `docs/audits/operator-findings-20260907-1003-round-13-package.md#OP-09`, `docs/audits/operator-findings-20260907-1003-round-13-package.md#OP-13`, `docs/audits/operator-findings-20260907-1003-round-13-package.md#OP-17`, `docs/audits/operator-findings-20260907-1545-round-14-package.md#OP-01`, `docs/audits/operator-findings-20260907-1545-round-14-package.md#OP-05`, `docs/impl-guides/operator-findings-20260906-1952-round-12-package-impl-guide-20260906-2147-verify-report-20260907-0845.md#IV-01`, `docs/audits/operator-findings-20260907-1910-round-15-package.md#OP-04`, `docs/audits/operator-findings-20260907-1003-round-13-package.md#OP-03`, `docs/audits/operator-findings-20260907-1003-round-13-package.md#OP-07`, `docs/audits/operator-findings-20260907-1003-round-13-package.md#OP-11`, `docs/audits/operator-findings-20260907-1003-round-13-package.md#OP-15`, `docs/audits/operator-findings-20260907-1003-round-13-package.md#OP-19`, `docs/audits/operator-findings-20260907-1545-round-14-package.md#OP-03`, `docs/audits/operator-findings-20260907-1545-round-14-package.md#OP-07`, `docs/impl-guides/operator-findings-20260906-1952-round-12-package-impl-guide-20260906-2147-verify-report-20260907-0845.md#IV-03`
- State: `planned`
- Evidence: `d476cee3133e6cb9e86c71f1732848fbf05865ab`; every reading above executed at that commit, none refused
- Next: `/start-impl docs/impl-guides/operator-findings-20260907-1910-round-15-package-impl-guide-20260907-1925.md`
