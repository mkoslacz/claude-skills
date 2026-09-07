*plumbrule v13.0.0*

# Implementation guide — the round-13 package: `design-prototype` leaves the repository, the wave boundary becomes `tools/wave_driver.py`, and every failure this cycle recorded gets its durable fix

**Toolkit version:** 13.0.0
**Source:** `docs/audits/operator-findings-20260907-1003-round-13-package.md`
**Source:** `docs/impl-guides/operator-findings-20260906-1952-round-12-package-impl-guide-20260906-2147-verify-report-20260907-0845.md`
**Generated:** 2026-09-07 11:27:00 CEST
**Severity filter:** medium
**Start profile:** default
**Goal doc:** `docs/impl-guides/operator-findings-20260904-2115-session-close-impl-guide-20260904-2155-goal.md`
**First guide:** `docs/impl-guides/operator-findings-20260904-2115-session-close-impl-guide-20260904-2155.md`
**Parent cycle:** `docs/impl-guides/review-cycle-delivery-20260904-2130.md`
**Target:** /Users/botmateusz/workspaces/claude/claude-skills
**Base commit:** `a21f687`

## Why this guide

Round 12 closed 61 refs and dropped the open set to 112. This package is what it left plus the extraction the operator booked on 2026-09-06 (`D-29`, `D9-A`). 24 cards, 11 agents, 2 waves. Nineteen cards cite this round's own source report; four cite the round-12 verification's `IV-01`..`IV-04`, which are carded here rather than left across a second boundary. Every reading below was executed at `a21f687` and every agent line is the union of its cards' files including each card's `New files`, unioned before any existence filter (`F-43`). Wave agents run only the modules their cards name (`D-17`); the whole tree runs once, at the result commit.

## Triage notes (Step 1)

All 24 refs clear the `medium` filter or are this cycle's own `IV` rows; every one becomes a card and no rejection, `landed` or `discharged` row is proposed. `OP-16` is `low` and is in by the specification's own explicit acceptance of it as a proposal, recorded there rather than inferred here. The seven cards the round-12 verification left `partial` or `failed` are **not** in this guide: they were repaired on their own guide before this package, exactly as `impl-verify`'s `Next:` line prescribes, and their implementation and verification reports are separate artifacts.

### Recurrence (Step 1.7) — attempted cycles per subject, from the lineage

- **`docs/audits/operator-findings-20260907-1003-round-13-package.md#OP-01`** — IMPL-1: first carding of this subject. **attempted = 0**.
- **`docs/audits/operator-findings-20260907-1003-round-13-package.md#OP-02`** — IMPL-2: first carding of this subject. **attempted = 0**.
- **`docs/audits/operator-findings-20260907-1003-round-13-package.md#OP-04`** — IMPL-3: first carding of this subject. **attempted = 0**.
- **`docs/audits/operator-findings-20260907-1003-round-13-package.md#OP-20`** — IMPL-4: first carding of this subject. **attempted = 0**.
- **`docs/impl-guides/operator-findings-20260906-1952-round-12-package-impl-guide-20260906-2147-verify-report-20260907-0845.md#IV-01`** — IMPL-5: emitted by the round-12 verification and carded in the next round without exception. **attempted = 0** as a card; its subject was produced by round 12's own delivery.
- **`docs/impl-guides/operator-findings-20260906-1952-round-12-package-impl-guide-20260906-2147-verify-report-20260907-0845.md#IV-03`** — IMPL-6: emitted by the round-12 verification and carded in the next round without exception. **attempted = 0** as a card; its subject was produced by round 12's own delivery.
- **`docs/audits/operator-findings-20260907-1003-round-13-package.md#OP-03`** — IMPL-7: first carding of this subject. **attempted = 0**.
- **`docs/audits/operator-findings-20260907-1003-round-13-package.md#OP-05`** — IMPL-8: first carding of this subject. **attempted = 0**.
- **`docs/audits/operator-findings-20260907-1003-round-13-package.md#OP-06`** — IMPL-9: first carding of this subject. **attempted = 0**.
- **`docs/audits/operator-findings-20260907-1003-round-13-package.md#OP-07`** — IMPL-10: first carding of this subject. **attempted = 0**.
- **`docs/audits/operator-findings-20260907-1003-round-13-package.md#OP-13`** — IMPL-11: first carding of this subject. **attempted = 0**.
- **`docs/audits/operator-findings-20260907-1003-round-13-package.md#OP-16`** — IMPL-12: first carding of this subject. **attempted = 0**.
- **`docs/audits/operator-findings-20260907-1003-round-13-package.md#OP-18`** — IMPL-13: first carding of this subject. **attempted = 0**.
- **`docs/audits/operator-findings-20260907-1003-round-13-package.md#OP-08`** — IMPL-14: first carding of this subject. **attempted = 0**.
- **`docs/audits/operator-findings-20260907-1003-round-13-package.md#OP-09`** — IMPL-15: first carding of this subject. **attempted = 0**.
- **`docs/audits/operator-findings-20260907-1003-round-13-package.md#OP-10`** — IMPL-16: first carding of this subject. **attempted = 0**.
- **`docs/audits/operator-findings-20260907-1003-round-13-package.md#OP-11`** — IMPL-17: first carding of this subject. **attempted = 0**.
- **`docs/audits/operator-findings-20260907-1003-round-13-package.md#OP-12`** — IMPL-18: first carding of this subject. **attempted = 0**.
- **`docs/audits/operator-findings-20260907-1003-round-13-package.md#OP-15`** — IMPL-19: first carding of this subject. **attempted = 0**.
- **`docs/audits/operator-findings-20260907-1003-round-13-package.md#OP-17`** — IMPL-20: first carding of this subject. **attempted = 0**.
- **`docs/audits/operator-findings-20260907-1003-round-13-package.md#OP-19`** — IMPL-21: first carding of this subject. **attempted = 0**.
- **`docs/impl-guides/operator-findings-20260906-1952-round-12-package-impl-guide-20260906-2147-verify-report-20260907-0845.md#IV-04`** — IMPL-22: emitted by the round-12 verification and carded in the next round without exception. **attempted = 0** as a card; its subject was produced by round 12's own delivery.
- **`docs/audits/operator-findings-20260907-1003-round-13-package.md#OP-14`** — IMPL-23: first carding of this subject. **attempted = 0**.
- **`docs/impl-guides/operator-findings-20260906-1952-round-12-package-impl-guide-20260906-2147-verify-report-20260907-0845.md#IV-02`** — IMPL-24: emitted by the round-12 verification and carded in the next round without exception. **attempted = 0** as a card; its subject was produced by round 12's own delivery.

### Tier (D-15)

Every card is `standard` except the agent carrying `OP-08`, which runs `high` for the written architectural reason `D-15` admits: `tools/wave_driver.py` is a new tool that drives Git, four existing tools, the harness launch input and the worktree reclamation from generated inputs and refuses on the first failing step — the shape whose defects cost this cycle six recorded failures. No other card is promoted; a repeat after a recorded `failed`/`partial` takes the contract's next rung, and none of these cards has one.

### Paperwork spinning (Step 1.8)

Not derived per subject: every card here is the first carding of its subject, so the gate's *what changed* half has nothing to read. The operator's decisions `D-29` and `D9-A` answer both gates for group A, and the failure register answers them for group B.

### Hazards for the writers

1. **Mandatory-path files.** `start-impl/SKILL.md`, `impl-guide/SKILL.md`, `references/runtime-execution.md`, `references/review-lifecycle.md` and `references/worker-execution-protocol.md` are on the mandatory path; the context-budget re-record is the integration writer's step. Add sentences, never paragraphs.
2. **The payload target moves in wave 1 and the whole of wave 2 depends on it.** With `design-prototype` gone, `start-impl/SKILL.md` (43,350 B) is the binding non-exempt skill and has 550 B under the current 43,900 B target. Wave 1's `OP-04` re-derives the target to 48,000 B; wave 2's cards add text to that same file. If a wave-2 writer sees `tools/skill_payload_budget.py` refuse, it means wave 1 did not land — stop and report `blocked`, never trim your own deliverable to fit.
3. **The `proceed` anchor tuple** in `tests/test_runtime_execution_contract.py` moves with any addition to `references/runtime-execution.md` before its anchor line; the agent that edits both re-derives it once, after its edits.
4. **Table cells.** No raw bar inside a Markdown table cell; alternations are tuples in code and words in prose.
5. **Targeted tests only.** Run the modules the card names and the modules the change reaches; never the whole suite. Modules above 200 s on this host (`tests.test_report_content_contract`, `tests.test_finding_guard`, `tests.test_runtime_execution_contract`, `tests.test_falsifiable_card_contract`, `tests.test_skill_behaviour`) go to the background with one blocking wait on a completion marker.
6. **A restarted agent** reads its worktree (`git status --short`, its own worker report) before it works.
7. **Never edit a committed report or guide.** Every `docs/audits/**` and `docs/impl-guides/**` artifact is immutable; a defect inside one is discharged by name in a reader, never by a rewrite.

---

### IMPL-1: `design-prototype/` is one skill in a 31-skill Markdown toolkit and carries 115 tracked files, a Node test suite, a coverage ratchet, an npm-audit pol

**Source:** docs/audits/operator-findings-20260907-1003-round-13-package.md#OP-01
**Severity/Priority:** high
**Workstream:** B — AGENTS.md, CLAUDE.md, README.md and 3 more
**Wave:** 1
**Reasoning tier:** standard
**Test baseline:** `Ran 3095 tests in 416.8s across 62 modules (0 failed)`, `python3 tools/concurrent_test_run.py`, measured at `a276ca2389565b7244d8501ed3757fa81a1c7e22`

#### Context

**`design-prototype/` is one skill in a 31-skill Markdown toolkit and carries 115 tracked files, a Node test suite, a coverage ratchet, an npm-audit policy, a Puppeteer browser dependency and a `.fig` pipeline — a second project inside the first (`D-29`, `D9-A`; E-01).** Its home now exists at `github.com/mkoslacz/design-prototype-skill`. Repair shape: the directory and its 115 tracked files leave this repository; `README.md` and `CLAUDE.md` name the split repository as its home; no tracked file outside `docs/` resolves a filesystem path under `design-prototype/` any more. Historical prose in an immutable report, and an illustrative table row naming the old skill as an example, are not reads and do not move.

#### Reading at guide time

`python3 -c "import subprocess,pathlib;n=len([x for x in subprocess.run(['git','ls-files','design-prototype'],capture_output=True,text=True).stdout.split() if x]);r=pathlib.Path('README.md').read_text();print({'tracked_files_under_design_prototype':n,'readme_names_the_split_repository':'design-prototype-skill' in r,'control_readme_read':len(r)>1000})"` — run from the repository root.

Value at emission: ``{'tracked_files_under_design_prototype': 115, 'readme_names_the_split_repository': False, 'control_readme_read': True}``

Proxy and control: proxy: a substring for the repository name; negative control: `version.txt` in place of `README.md`; negative control → ``{'tracked_files_under_design_prototype': 115, 'readme_names_the_split_repository': False, 'control_readme_read': False}``

#### What to do

**`design-prototype/` is one skill in a 31-skill Markdown toolkit and carries 115 tracked files, a Node test suite, a coverage ratchet, an npm-audit policy, a Puppeteer browser dependency and a `.fig` pipeline — a second project inside the first (`D-29`, `D9-A`; E-01).** Its home now exists at `github.com/mkoslacz/design-prototype-skill`. Repair shape: the directory and its 115 tracked files leave this repository; `README.md` and `CLAUDE.md` name the split repository as its home; no tracked file outside `docs/` resolves a filesystem path under `design-prototype/` any more. Historical prose in an immutable report, and an illustrative table row naming the old skill as an example, are not reads and do not move.

2. Re-run the reading above after your change and record its output in the worker report; a reading whose command is a row probe is re-read as the row's own `Read how` cell, executed by hand, and the executed command is written into the report.

#### Scope
- Files: `AGENTS.md`, `CLAUDE.md`, `README.md`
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
- Blocks: every workstream of wave 2

---

### IMPL-2: The published release gate is the only gate this repository has ever run — no `tests.yml` run has ever executed a job — and half of it is Node work be

**Source:** docs/audits/operator-findings-20260907-1003-round-13-package.md#OP-02
**Severity/Priority:** medium
**Workstream:** B — AGENTS.md, CLAUDE.md, README.md and 3 more
**Wave:** 1
**Reasoning tier:** standard
**Test baseline:** `Ran 3095 tests in 416.8s across 62 modules (0 failed)`, `python3 tools/concurrent_test_run.py`, measured at `a276ca2389565b7244d8501ed3757fa81a1c7e22`

#### Context

**The published release gate is the only gate this repository has ever run — no `tests.yml` run has ever executed a job — and half of it is Node work belonging to the extracted skill (E-02).** Repair shape: `npm ci`, the six-command `npm audit` evidence chain, `npm run test`, `npm run test:coverage`, `npm run format:check` and `npm run lint` leave the block together with their Node-22 preconditions, the browser-executable resolution and the two named time budgets; what remains is Python, ruff, mypy and shellcheck.

#### Reading at guide time

`python3 -c "import pathlib,re;c=pathlib.Path('CLAUDE.md').read_text();i=c.index('## Quality gates');j=c.index(chr(10)+'## ',i+5);b=c[i:j];print({'npm_commands_in_the_published_block':len(re.findall(r'^npm ',b,re.M)),'block_names_node_22':'Node 22' in b,'control_block_read':len(b)>1500})"` — run from the repository root.

Value at emission: ``{'npm_commands_in_the_published_block': 6, 'block_names_node_22': True, 'control_block_read': True}``

Proxy and control: proxy: a line-anchored regex for `npm ` and a substring, both inside the sliced block; negative control: the `## Conventions` section in place of `## Quality gates`; negative control → ``{'npm_commands_in_the_published_block': 0, 'block_names_node_22': False, 'control_block_read': True}``

#### What to do

**The published release gate is the only gate this repository has ever run — no `tests.yml` run has ever executed a job — and half of it is Node work belonging to the extracted skill (E-02).** Repair shape: `npm ci`, the six-command `npm audit` evidence chain, `npm run test`, `npm run test:coverage`, `npm run format:check` and `npm run lint` leave the block together with their Node-22 preconditions, the browser-executable resolution and the two named time budgets; what remains is Python, ruff, mypy and shellcheck.

2. Re-run the reading above after your change and record its output in the worker report; a reading whose command is a row probe is re-read as the row's own `Read how` cell, executed by hand, and the executed command is written into the report.

#### Scope
- Files: `CLAUDE.md`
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
- Blocks: every workstream of wave 2

---

### IMPL-3: `TARGET_EXEMPTIONS`'s single entry is `design-prototype`, and `stale_exemptions` fails the run on an entry whose skill has dropped back under the targ

**Source:** docs/audits/operator-findings-20260907-1003-round-13-package.md#OP-04
**Severity/Priority:** medium
**Workstream:** B — AGENTS.md, CLAUDE.md, README.md and 3 more
**Wave:** 1
**Reasoning tier:** standard
**Test baseline:** `Ran 3095 tests in 416.8s across 62 modules (0 failed)`, `python3 tools/concurrent_test_run.py`, measured at `a276ca2389565b7244d8501ed3757fa81a1c7e22`

#### Context

**`TARGET_EXEMPTIONS`'s single entry is `design-prototype`, and `stale_exemptions` fails the run on an entry whose skill has dropped back under the target — an entry whose skill no longer exists fails it too (E-04).** The recorded reason for the 43,900 B target is itself written around that entry: the number sits deliberately 42 B below the cliff where the exemption goes stale. Repair shape: the entry goes; the target is re-derived from the largest surviving skill and the derivation is recorded beside `TARGET_BYTES`, including the arithmetic for the number **not** taken and why; `tests.test_version_consistency` stays green.

#### Reading at guide time

`python3 -c "import sys,pathlib;sys.path.insert(0,'.');import tools.skill_payload_budget as B;sk=sorted(((p.stat().st_size,str(p)) for p in pathlib.Path('.').glob('*/SKILL.md')),reverse=True);print({'target_exemptions':len(B.TARGET_EXEMPTIONS),'exempt_names':sorted(B.TARGET_EXEMPTIONS),'target_bytes':B.TARGET_BYTES,'largest_skill':sk[0],'second_largest_skill':sk[1]})"` — run from the repository root.

Value at emission: ``{'target_exemptions': 1, 'exempt_names': ['design-prototype'], 'target_bytes': 43900, 'largest_skill': (43942, 'design-prototype/SKILL.md'), 'second_largest_skill': (43350, 'start-impl/SKILL.md')}``

Proxy and control: exact: the module's own constants and a filesystem size sort, no proxy

#### What to do

**`TARGET_EXEMPTIONS`'s single entry is `design-prototype`, and `stale_exemptions` fails the run on an entry whose skill has dropped back under the target — an entry whose skill no longer exists fails it too (E-04).** The recorded reason for the 43,900 B target is itself written around that entry: the number sits deliberately 42 B below the cliff where the exemption goes stale. Repair shape: the entry goes; the target is re-derived from the largest surviving skill and the derivation is recorded beside `TARGET_BYTES`, including the arithmetic for the number **not** taken and why; `tests.test_version_consistency` stays green.

2. Re-run the reading above after your change and record its output in the worker report; a reading whose command is a row probe is re-read as the row's own `Read how` cell, executed by hand, and the executed command is written into the report.

#### Scope
- Files: `CLAUDE.md`, `tests/test_skill_payload_budget.py`, `tests/test_version_consistency.py`, `tools/skill_payload_budget.py`
- New files: none
- Dependencies: none

#### Definition of Done
- [ ] The card's own reading returns its target after the change (the ref's `Read how` cell, re-read)
- [ ] `python3 -m unittest tests.test_skill_payload_budget tests.test_version_consistency` exits 0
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
- Blocks: every workstream of wave 2

---

### IMPL-4: `tools/round_close.py report` writes and stages the report before its gate runs, refuses to overwrite its own output, and validates none of the facts 

**Source:** docs/audits/operator-findings-20260907-1003-round-13-package.md#OP-20
**Severity/Priority:** medium
**Workstream:** C — test_round_close.py, round_close.py
**Wave:** 1
**Reasoning tier:** standard
**Test baseline:** `Ran 3095 tests in 416.8s across 62 modules (0 failed)`, `python3 tools/concurrent_test_run.py`, measured at `a276ca2389565b7244d8501ed3757fa81a1c7e22`

#### Context

**`tools/round_close.py report` writes and stages the report before its gate runs, refuses to overwrite its own output, and validates none of the facts file's pinned shapes first — so one wrong table header costs a full 90-second gate cycle and leaves a staged artifact that refuses the next attempt's plan (E-20, measured five times in one hour).** The repair round's report took five renders. Two of them failed for shape defects the tool could have refused in milliseconds: the `## Card walk` header must read `Change applied (old → new)` and an ASCII `to` makes `produced_section_violates` fail while naming neither the column nor the rule; the Handoff `- Source:` must equal the standalone `**Source:**`'s **guide alone**, not the whole standalone line. Two more failed because the previous refusal had already staged a file the tool then would not overwrite, so each retry needed a manual `git restore --staged` plus `rm` before it could start — and an untracked or staged foreign path refuses the dispatcher's whole plan, which is how the third attempt died. A fifth failed after the gate passed, because `--message-file` is read as an input the caller must have written and nothing says so. Repair shape: `report` validates the facts file against the template's pinned headers and the Handoff/Source equality **before** it writes anything, naming the offending cell and the rule; it writes to a temporary path and stages only after its gate passes; a refused run leaves the index exactly as it found it; and `--message-file` is refused up front when it does not exist. The five measured refusals are the fixture.

#### Reading at guide time

`python3 -c "import ast,pathlib;src=pathlib.Path('tools/round_close.py').read_text();t=ast.parse(src);fns={n.name for n in ast.walk(t) if isinstance(n,(ast.FunctionDef,ast.AsyncFunctionDef))};print({'report_command_validates_facts_before_writing':any('preflight' in f or 'validate_facts' in f for f in fns),'report_command_can_overwrite_its_own_output':'already exists' not in src,'a_refused_gate_unstages_what_it_staged':'restore' in src and 'staged' in src,'functions_read':len(fns)})"` — run from the repository root.

Value at emission: ``{'report_command_validates_facts_before_writing': False, 'report_command_can_overwrite_its_own_output': False, 'a_refused_gate_unstages_what_it_staged': False, 'functions_read': 28}``

Proxy and control: proxy: an AST function-name scan plus two literal substring probes over the tool's own source; negative control: the same scan over `tools/gate_depth.py`, which owns none of this behaviour; negative control → ``{'report_command_validates_facts_before_writing': False, 'report_command_can_overwrite_its_own_output': True, 'a_refused_gate_unstages_what_it_staged': False, 'functions_read': 12}``

#### What to do

**`tools/round_close.py report` writes and stages the report before its gate runs, refuses to overwrite its own output, and validates none of the facts file's pinned shapes first — so one wrong table header costs a full 90-second gate cycle and leaves a staged artifact that refuses the next attempt's plan (E-20, measured five times in one hour).** The repair round's report took five renders. Two of them failed for shape defects the tool could have refused in milliseconds: the `## Card walk` header must read `Change applied (old → new)` and an ASCII `to` makes `produced_section_violates` fail while naming neither the column nor the rule; the Handoff `- Source:` must equal the standalone `**Source:**`'s **guide alone**, not the whole standalone line. Two more failed because the previous refusal had already staged a file the tool then would not overwrite, so each retry needed a manual `git restore --staged` plus `rm` before it could start — and an untracked or staged foreign path refuses the dispatcher's whole plan, which is how the third attempt died. A fifth failed after the gate passed, because `--message-file` is read as an input the caller must have written and nothing says so. Repair shape: `report` validates the facts file against the template's pinned headers and the Handoff/Source equality **before** it writes anything, naming the offending cell and the rule; it writes to a temporary path and stages only after its gate passes; a refused run leaves the index exactly as it found it; and `--message-file` is refused up front when it does not exist. The five measured refusals are the fixture.

2. Re-run the reading above after your change and record its output in the worker report; a reading whose command is a row probe is re-read as the row's own `Read how` cell, executed by hand, and the executed command is written into the report.

#### Scope
- Files: `tests/test_round_close.py`, `tools/round_close.py`
- New files: none
- Dependencies: none

#### Definition of Done
- [ ] The card's own reading returns its target after the change (the ref's `Read how` cell, re-read)
- [ ] `python3 -m unittest tests.test_round_close` exits 0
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
- Blocks: every workstream of wave 2

---

### IMPL-5: The round's own stage-row commit wrote a 340-byte narrative `impl` cell into the file `IMPL-15` owns, and `IMPL-15`'s own new reader refuses it; the p

**Source:** docs/impl-guides/operator-findings-20260906-1952-round-12-package-impl-guide-20260906-2147-verify-report-20260907-0845.md#IV-01
**Severity/Priority:** ❌ crit.
**Workstream:** C — test_round_close.py, round_close.py
**Wave:** 1
**Reasoning tier:** standard
**Test baseline:** `Ran 3095 tests in 416.8s across 62 modules (0 failed)`, `python3 tools/concurrent_test_run.py`, measured at `a276ca2389565b7244d8501ed3757fa81a1c7e22`

#### Context

The round's own stage-row commit wrote a 340-byte narrative `impl` cell into the file `IMPL-15` owns, and `IMPL-15`'s own new reader refuses it; the published whole-tree gate was red at HEAD two commits after an implementation report recording `0 failed`. The close wrote the row after the gate it had already run. The one cell is repaired on the round-12 guide; **this card is the durable half only**.

#### Reading at guide time

`python3 -c "import pathlib,re;t=pathlib.Path('docs/impl-guides/operator-findings-20260906-1952-round-12-package-impl-guide-20260906-2147-verify-report-20260907-0845.md').read_text();m=re.search(r'^' + re.escape('| ' + chr(96) + 'docs/impl-guides/operator-findings-20260906-1952-round-12-package-impl-guide-20260906-2147-verify-report-20260907-0845.md#IV-01' + chr(96) + ' |') + r'(.*)$',t,re.M);cells=[c.strip() for c in m.group(1).strip().strip(chr(124)).split(chr(124))] if m else [];print({'effects_row_cells':len(cells),'source_row_present':bool(m)})"` — run from the repository root.

Value at emission: ``{'effects_row_cells': 3, 'source_row_present': True}``

#### What to do

Make `tools/round_close.py stage-row` run the module that reads the table before it commits the row, so a close can never redden the tree behind a green report.

2. Re-run the reading above after your change and record its output in the worker report; a reading whose command is a row probe is re-read as the row's own `Read how` cell, executed by hand, and the executed command is written into the report.

#### Scope
- Files: `tests/test_round_close.py`, `tools/round_close.py`
- New files: none
- Dependencies: none

#### Definition of Done
- [ ] The card's own reading returns its target after the change (the ref's `Read how` cell, re-read)
- [ ] `python3 -m unittest tests.test_round_close` exits 0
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
- Blocks: every workstream of wave 2

---

### IMPL-6: The implementation report's `## Card results` recorded `implemented` for `IMPL-41` and its evidence cell asserted the card was measurement-only with `

**Source:** docs/impl-guides/operator-findings-20260906-1952-round-12-package-impl-guide-20260906-2147-verify-report-20260907-0845.md#IV-03
**Severity/Priority:** ⚠️ med.
**Workstream:** C — test_round_close.py, round_close.py
**Wave:** 1
**Reasoning tier:** standard
**Test baseline:** `Ran 3095 tests in 416.8s across 62 modules (0 failed)`, `python3 tools/concurrent_test_run.py`, measured at `a276ca2389565b7244d8501ed3757fa81a1c7e22`

#### Context

The implementation report's `## Card results` recorded `implemented` for `IMPL-41` and its evidence cell asserted the card was measurement-only with `Scope Files: none`, while the guide's own `#### Scope` names a file and the card's writer recorded the DoD bullet as unmet with zero bytes changed. The report states a fact its own guide contradicts and closes a card its own writer left open.

#### Reading at guide time

`python3 -c "import pathlib,re;t=pathlib.Path('docs/impl-guides/operator-findings-20260906-1952-round-12-package-impl-guide-20260906-2147-verify-report-20260907-0845.md').read_text();m=re.search(r'^' + re.escape('| ' + chr(96) + 'docs/impl-guides/operator-findings-20260906-1952-round-12-package-impl-guide-20260906-2147-verify-report-20260907-0845.md#IV-03' + chr(96) + ' |') + r'(.*)$',t,re.M);cells=[c.strip() for c in m.group(1).strip().strip(chr(124)).split(chr(124))] if m else [];print({'effects_row_cells':len(cells),'source_row_present':bool(m)})"` — run from the repository root.

Value at emission: ``{'effects_row_cells': 3, 'source_row_present': True}``

#### What to do

Give `tools/round_close.py report` a reader that refuses a `## Card results` evidence cell asserting a `#### Scope` value the guide does not carry, naming the card and both values.

2. Re-run the reading above after your change and record its output in the worker report; a reading whose command is a row probe is re-read as the row's own `Read how` cell, executed by hand, and the executed command is written into the report.

#### Scope
- Files: `tests/test_round_close.py`, `tools/round_close.py`
- New files: none
- Dependencies: none

#### Definition of Done
- [ ] The card's own reading returns its target after the change (the ref's `Read how` cell, re-read)
- [ ] `python3 -m unittest tests.test_round_close` exits 0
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
- Blocks: every workstream of wave 2

---

### IMPL-7: Every test module whose subject is a path under `design-prototype/` loses its subject with the extraction, and the spec's own count of five undercount

**Source:** docs/audits/operator-findings-20260907-1003-round-13-package.md#OP-03
**Severity/Priority:** medium
**Workstream:** E — node_runtime.py, test_design_prototype_implementation_spec_contract.py, test_design_prototype_product_contract.py and 10 more
**Wave:** 1
**Reasoning tier:** standard
**Test baseline:** `Ran 3095 tests in 416.8s across 62 modules (0 failed)`, `python3 tools/concurrent_test_run.py`, measured at `a276ca2389565b7244d8501ed3757fa81a1c7e22`

#### Context

**Every test module whose subject is a path under `design-prototype/` loses its subject with the extraction, and the spec's own count of five undercounts the set (E-03, measured here: fourteen modules resolve such a path).** The five the spec names are `test_design_prototype_implementation_spec_contract` (96 lines, 4 tests), `…_product_contract` (119, 5), `…_scaffold_contract` (179, 6), `…_stakeholder_loop` (581, 19) and `test_node_runtime_contract` (476, 24) — 1,451 lines and 58 tests exactly. **Two more lose their whole subject and are not in that count:** `test_prototype_refresh_workflow_contract` reads `design-prototype/templates/prototype-refresh.yml` (455 lines, 7 tests) and `test_npm_audit_workflow_contract` reads the `.github/workflows/tests.yml` steps that name `design-prototype/tools` (327 lines, 8 tests). **One is reduced, not deleted:** `test_prototype_delivery_handoff_contract` (977 lines, 19 tests) keeps every assertion about the package route `OP-06` preserves and loses only the ones resolving a local `design-prototype/` path. **Six survive with a fixture string to update** — `test_context_budget_rerecord`, `test_lifecycle_gate_dispatch`, `test_probe_runner`, `test_runtime_execution_contract`, `test_skill_behaviour`, `test_skill_payload_budget` and `test_version_consistency` name the directory in a fixture, an allowlist or a docstring rather than reading it. Repair shape: the seven leave with the helper `tests/node_runtime.py`; the eighth is reduced; the survivors' strings are corrected; the runner's module count drops by seven and every remaining module passes.

#### Reading at guide time

`python3 -c "import pathlib,re;ts=sorted(pathlib.Path('tests').glob('*.py'));hit=[p.name for p in ts if re.search(r'[\'\"]design-prototype[\'\"/]',p.read_text())];print({'test_modules_resolving_a_design_prototype_path':len(hit),'names':sorted(hit),'total_test_files':len(ts)})"` — run from the repository root.

Value at emission: ``{'test_modules_resolving_a_design_prototype_path': 14, 'names': ['test_context_budget_rerecord.py', 'test_design_prototype_implementation_spec_contract.py', 'test_design_prototype_product_contract.py', 'test_design_prototype_scaffold_contract.py', 'test_design_prototype_stakeholder_loop.py', 'test_lifecycle_gate_dispatch.py', 'test_node_runtime_contract.py', 'test_probe_runner.py', 'test_prototype_delivery_handoff_contract.py', 'test_prototype_refresh_workflow_contract.py', 'test_runtime_execution_contract.py', 'test_skill_behaviour.py', 'test_skill_payload_budget.py', 'test_version_consistency.py'], 'total_test_files': 67}``

Proxy and control: proxy: a regex for the directory name in a quoted or path position inside `tests/*.py`, which does not match the same name in prose; negative control: `references/` in place of `tests/`; negative control → ``{'test_modules_resolving_a_design_prototype_path': 0, 'names': [], 'total_test_files': 4}``

#### What to do

**Every test module whose subject is a path under `design-prototype/` loses its subject with the extraction, and the spec's own count of five undercounts the set (E-03, measured here: fourteen modules resolve such a path).** The five the spec names are `test_design_prototype_implementation_spec_contract` (96 lines, 4 tests), `…_product_contract` (119, 5), `…_scaffold_contract` (179, 6), `…_stakeholder_loop` (581, 19) and `test_node_runtime_contract` (476, 24) — 1,451 lines and 58 tests exactly. **Two more lose their whole subject and are not in that count:** `test_prototype_refresh_workflow_contract` reads `design-prototype/templates/prototype-refresh.yml` (455 lines, 7 tests) and `test_npm_audit_workflow_contract` reads the `.github/workflows/tests.yml` steps that name `design-prototype/tools` (327 lines, 8 tests). **One is reduced, not deleted:** `test_prototype_delivery_handoff_contract` (977 lines, 19 tests) keeps every assertion about the package route `OP-06` preserves and loses only the ones resolving a local `design-prototype/` path. **Six survive with a fixture string to update** — `test_context_budget_rerecord`, `test_lifecycle_gate_dispatch`, `test_probe_runner`, `test_runtime_execution_contract`, `test_skill_behaviour`, `test_skill_payload_budget` and `test_version_consistency` name the directory in a fixture, an allowlist or a docstring rather than reading it. Repair shape: the seven leave with the helper `tests/node_runtime.py`; the eighth is reduced; the survivors' strings are corrected; the runner's module count drops by seven and every remaining module passes.

2. Re-run the reading above after your change and record its output in the worker report; a reading whose command is a row probe is re-read as the row's own `Read how` cell, executed by hand, and the executed command is written into the report.

#### Scope
- Files: `tests/node_runtime.py`, `tests/test_design_prototype_implementation_spec_contract.py`, `tests/test_design_prototype_product_contract.py`, `tests/test_design_prototype_scaffold_contract.py`, `tests/test_design_prototype_stakeholder_loop.py`, `tests/test_lifecycle_gate_dispatch.py`, `tests/test_node_runtime_contract.py`, `tests/test_npm_audit_workflow_contract.py`, `tests/test_probe_runner.py`, `tests/test_prototype_delivery_handoff_contract.py`, `tests/test_prototype_refresh_workflow_contract.py`, `tools/gate_depth.py`, `tools/lifecycle_gate_dispatch.py`
- New files: none
- Dependencies: none

#### Definition of Done
- [ ] The card's own reading returns its target after the change (the ref's `Read how` cell, re-read)
- [ ] `python3 -m unittest tests.test_design_prototype_implementation_spec_contract tests.test_design_prototype_product_contract tests.test_design_prototype_scaffold_contract tests.test_design_prototype_stakeholder_loop tests.test_lifecycle_gate_dispatch tests.test_node_runtime_contract tests.test_npm_audit_workflow_contract tests.test_probe_runner tests.test_prototype_delivery_handoff_contract tests.test_prototype_refresh_workflow_contract` exits 0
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
- Blocks: every workstream of wave 2

---

### IMPL-8: The `design` context-budget family holds exactly one skill, `design-prototype`, with a 57,000 B ceiling against a 51,416 B measured maximum; when the 

**Source:** docs/audits/operator-findings-20260907-1003-round-13-package.md#OP-05
**Severity/Priority:** medium
**Workstream:** F — context-budget.json, families.json, routing-briefs.json and 2 more
**Wave:** 1
**Reasoning tier:** standard
**Test baseline:** `Ran 3095 tests in 416.8s across 62 modules (0 failed)`, `python3 tools/concurrent_test_run.py`, measured at `a276ca2389565b7244d8501ed3757fa81a1c7e22`

#### Context

**The `design` context-budget family holds exactly one skill, `design-prototype`, with a 57,000 B ceiling against a 51,416 B measured maximum; when the skill leaves, the family is a ceiling over an empty set (E-05).** Repair shape: the family goes from both fixtures; the remaining four keep their ceilings, their recorded re-measurement history and the `headroom_rule` floor unchanged; every reader that iterates the families passes over four instead of five.

#### Reading at guide time

`python3 -c "import json,pathlib;b=json.loads(pathlib.Path('tests/fixtures/skill-behaviour/context-budget.json').read_text())['families'];f=json.loads(pathlib.Path('tests/fixtures/skill-behaviour/families.json').read_text())['families'];print({'context_budget_families':sorted(b),'family_skill_counts':{k:len(v['skills']) for k,v in sorted(f.items())},'design_ceiling_bytes':b.get('design',{}).get('ceiling_bytes')})"` — run from the repository root.

Value at emission: ``{'context_budget_families': ['delivery', 'design', 'experience', 'memory', 'review'], 'family_skill_counts': {'delivery': 10, 'design': 1, 'experience': 4, 'memory': 5, 'review': 7}, 'design_ceiling_bytes': 57000}``

Proxy and control: exact: the two fixtures parsed as JSON, no proxy

#### What to do

**The `design` context-budget family holds exactly one skill, `design-prototype`, with a 57,000 B ceiling against a 51,416 B measured maximum; when the skill leaves, the family is a ceiling over an empty set (E-05).** Repair shape: the family goes from both fixtures; the remaining four keep their ceilings, their recorded re-measurement history and the `headroom_rule` floor unchanged; every reader that iterates the families passes over four instead of five.

2. Re-run the reading above after your change and record its output in the worker report; a reading whose command is a row probe is re-read as the row's own `Read how` cell, executed by hand, and the executed command is written into the report.

#### Scope
- Files: `tests/fixtures/skill-behaviour/context-budget.json`, `tests/fixtures/skill-behaviour/families.json`, `tests/fixtures/skill-behaviour/routing-briefs.json`, `tests/test_context_budget_rerecord.py`, `tests/test_skill_behaviour.py`
- New files: none
- Dependencies: none

#### Definition of Done
- [ ] The card's own reading returns its target after the change (the ref's `Read how` cell, re-read)
- [ ] `python3 -m unittest tests.test_context_budget_rerecord tests.test_skill_behaviour` exits 0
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
- Blocks: every workstream of wave 2

---

### IMPL-9: The prototype implementation package is evidence entering `/impl-guide`, and its only documented producer is the directory that leaves

**Source:** docs/audits/operator-findings-20260907-1003-round-13-package.md#OP-06
**Severity/Priority:** medium
**Workstream:** G — prototype-implementation-package.md
**Wave:** 1
**Reasoning tier:** standard
**Test baseline:** `Ran 3095 tests in 416.8s across 62 modules (0 failed)`, `python3 tools/concurrent_test_run.py`, measured at `a276ca2389565b7244d8501ed3757fa81a1c7e22`

#### Context

**The prototype implementation package is evidence entering `/impl-guide`, and its only documented producer is the directory that leaves (E-06).** Repair shape: `/impl-guide --package-root … --package …` still admits a validated `IMPLEMENTATION_READY` package; `references/prototype-implementation-package.md` says the packages now come from the split repository and names it, so the consumer half is intact and points outward instead of inward.

#### Reading at guide time

`python3 -c "import pathlib;r=pathlib.Path('references/prototype-implementation-package.md').read_text();g=pathlib.Path('impl-guide/SKILL.md').read_text();print({'package_reference_names_the_split_repository':'design-prototype-skill' in r,'impl_guide_keeps_the_package_route':'--package-root' in g,'control_reference_read':len(r)>2000})"` — run from the repository root.

Value at emission: ``{'package_reference_names_the_split_repository': False, 'impl_guide_keeps_the_package_route': True, 'control_reference_read': True}``

Proxy and control: proxy: two substrings; negative control: `version.txt` in place of the reference; negative control → ``{'package_reference_names_the_split_repository': False, 'impl_guide_keeps_the_package_route': True, 'control_reference_read': False}``

#### What to do

**The prototype implementation package is evidence entering `/impl-guide`, and its only documented producer is the directory that leaves (E-06).** Repair shape: `/impl-guide --package-root … --package …` still admits a validated `IMPLEMENTATION_READY` package; `references/prototype-implementation-package.md` says the packages now come from the split repository and names it, so the consumer half is intact and points outward instead of inward.

2. Re-run the reading above after your change and record its output in the worker report; a reading whose command is a row probe is re-read as the row's own `Read how` cell, executed by hand, and the executed command is written into the report.

#### Scope
- Files: `references/prototype-implementation-package.md`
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
- Blocks: every workstream of wave 2

---

### IMPL-10: The CI workflow runs 21 lines of Node steps against `design-prototype/tools` and Dependabot watches its npm manifest

**Source:** docs/audits/operator-findings-20260907-1003-round-13-package.md#OP-07
**Severity/Priority:** medium
**Workstream:** H — dependabot.yml, tests.yml
**Wave:** 1
**Reasoning tier:** standard
**Test baseline:** `Ran 3095 tests in 416.8s across 62 modules (0 failed)`, `python3 tools/concurrent_test_run.py`, measured at `a276ca2389565b7244d8501ed3757fa81a1c7e22`

#### Context

**The CI workflow runs 21 lines of Node steps against `design-prototype/tools` and Dependabot watches its npm manifest (E-07).** Neither survives the extraction, and a workflow step whose working directory does not exist fails the job rather than skipping it. Repair shape: both files stop naming the directory; the workflow keeps its Python half; `tests/test_ci_runs_the_lossless_guard`'s four approved `base=` values and its mutation cases stay intact and green over the edited file.

#### Reading at guide time

`python3 -c "import pathlib;w=pathlib.Path('.github/workflows/tests.yml').read_text();d=pathlib.Path('.github/dependabot.yml').read_text();print({'workflow_lines_naming_the_directory':sum(1 for l in w.splitlines() if 'design-prototype' in l),'dependabot_lines_naming_the_directory':sum(1 for l in d.splitlines() if 'design-prototype' in l),'control_workflow_read':len(w)>500})"` — run from the repository root.

Value at emission: ``{'workflow_lines_naming_the_directory': 21, 'dependabot_lines_naming_the_directory': 1, 'control_workflow_read': True}``

Proxy and control: exact: a per-line substring count over the two tracked files, no proxy beyond the count itself

#### What to do

**The CI workflow runs 21 lines of Node steps against `design-prototype/tools` and Dependabot watches its npm manifest (E-07).** Neither survives the extraction, and a workflow step whose working directory does not exist fails the job rather than skipping it. Repair shape: both files stop naming the directory; the workflow keeps its Python half; `tests/test_ci_runs_the_lossless_guard`'s four approved `base=` values and its mutation cases stay intact and green over the edited file.

2. Re-run the reading above after your change and record its output in the worker report; a reading whose command is a row probe is re-read as the row's own `Read how` cell, executed by hand, and the executed command is written into the report.

#### Scope
- Files: `.github/dependabot.yml`, `.github/workflows/tests.yml`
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
- Blocks: every workstream of wave 2

---

### IMPL-11: Step 6's concurrent-pair recipe derives card ids from `git log --format=%B`, so a writer whose commit message cites a sibling agent's card reads as a 

**Source:** docs/audits/operator-findings-20260907-1003-round-13-package.md#OP-13
**Severity/Priority:** medium
**Workstream:** I — SKILL.md, test_outcome_review_achieved_contract.py
**Wave:** 1
**Reasoning tier:** standard
**Test baseline:** `Ran 3095 tests in 416.8s across 62 modules (0 failed)`, `python3 tools/concurrent_test_run.py`, measured at `a276ca2389565b7244d8501ed3757fa81a1c7e22`

#### Context

**Step 6's concurrent-pair recipe derives card ids from `git log --format=%B`, so a writer whose commit message cites a sibling agent's card reads as a packing collision (E-13).** Measured over round 12's own range the recipe returned `10 collisions`, naming four wave-1 **producing** commits (`c3190d1`, `ca5bf8e`, `b5e8ee8`, `2b7033e`) — none of them a repair commit, and no card was ever packed twice. A reading that cannot separate 'this commit repaired both cards' from 'this commit's prose mentioned both' reports a packing error that never happened, which is the same false-positive class as a proxy with no negative control. Repair shape: a card id counts only where the commit actually changed a file both cards own, or where the subject line names it; the reader pins the new recipe; the round-12 range is its fixture and reads `0 collisions`; its own negative control is a commit whose prose cites two cards while touching neither's files.

#### Reading at guide time

`python3 -c "import pathlib,re,subprocess,sys;s=pathlib.Path('outcome-review/SKILL.md').read_text();i=s.index('### Step 6');b=re.search(chr(96)*3+r'bash\n(.*?)\n'+chr(96)*3,s[i:],re.S).group(1);body=re.search(chr(60)*2+chr(39)+'PY'+chr(39)+r'\n(.*?)\nPY',b,re.S).group(1);g='docs/impl-guides/operator-findings-20260906-1952-round-12-package-impl-guide-20260906-2147.md';r=subprocess.run([sys.executable,'-',g,'dbf9b7e3d2d9827f73be70e14e1d4e1afca3d0c1..3bebd46f964f4d651b94c5829521a628c53f9838'],input=body,capture_output=True,text=True);print({'headline':r.stdout.splitlines()[0] if r.stdout else '','collision_lines':max(0,len(r.stdout.splitlines())-1),'exit':r.returncode})"` — run from the repository root.

Value at emission: ``{'headline': '10 collisions', 'collision_lines': 10, 'exit': 0}``

Proxy and control: exact: the reading extracts Step 6's own fenced recipe out of `outcome-review/SKILL.md` and executes it unmodified against the round-12 guide and the round's own commit range, so the subject measured is the shipped recipe itself; negative control → ``{'headline': '0 collisions', 'collision_lines': 0, 'exit': 0}``

#### What to do

**Step 6's concurrent-pair recipe derives card ids from `git log --format=%B`, so a writer whose commit message cites a sibling agent's card reads as a packing collision (E-13).** Measured over round 12's own range the recipe returned `10 collisions`, naming four wave-1 **producing** commits (`c3190d1`, `ca5bf8e`, `b5e8ee8`, `2b7033e`) — none of them a repair commit, and no card was ever packed twice. A reading that cannot separate 'this commit repaired both cards' from 'this commit's prose mentioned both' reports a packing error that never happened, which is the same false-positive class as a proxy with no negative control. Repair shape: a card id counts only where the commit actually changed a file both cards own, or where the subject line names it; the reader pins the new recipe; the round-12 range is its fixture and reads `0 collisions`; its own negative control is a commit whose prose cites two cards while touching neither's files.

2. Re-run the reading above after your change and record its output in the worker report; a reading whose command is a row probe is re-read as the row's own `Read how` cell, executed by hand, and the executed command is written into the report.

#### Scope
- Files: `outcome-review/SKILL.md`, `tests/test_outcome_review_achieved_contract.py`
- New files: none
- Dependencies: none

#### Definition of Done
- [ ] The card's own reading returns its target after the change (the ref's `Read how` cell, re-read)
- [ ] `python3 -m unittest tests.test_outcome_review_achieved_contract` exits 0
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
- Blocks: every workstream of wave 2

---

### IMPL-12: A 12,887-byte specification was never promoted into a source report and has exactly one referrer across 1,412 tracked files — the pragmatic review tha

**Source:** docs/audits/operator-findings-20260907-1003-round-13-package.md#OP-16
**Severity/Priority:** low
**Workstream:** J — shared-ai-memory-roi-20260830-1509.md
**Wave:** 1
**Reasoning tier:** standard
**Test baseline:** `Ran 3095 tests in 416.8s across 62 modules (0 failed)`, `python3 tools/concurrent_test_run.py`, measured at `a276ca2389565b7244d8501ed3757fa81a1c7e22`

#### Context

**A 12,887-byte specification was never promoted into a source report and has exactly one referrer across 1,412 tracked files — the pragmatic review that proposed deleting it (`docs/audits/pragmatic-review-report-v2.md#CR-04`, E-16).** That single referrer is an immutable report citing it as its own subject, so deleting the file orphans no live reader, index or register. The finding is below the cycle's `medium` severity floor and therefore enters only as an explicitly accepted proposal, recorded as such. Repair shape: the file is deleted; the referrer count falls to the one immutable citation that named it for deletion.

#### Reading at guide time

`python3 -c "import subprocess,pathlib;p='docs/specs/shared-ai-memory-roi-20260830-1509.md';fs=[f for f in subprocess.run(['git','ls-files'],capture_output=True,text=True).stdout.split() if pathlib.Path(f).is_file()];ref=[f for f in fs if f!=p and 'shared-ai-memory-roi-20260830-1509' in pathlib.Path(f).read_text(errors='ignore')];q=pathlib.Path(p);print({'exists':q.exists(),'bytes':q.stat().st_size if q.exists() else 0,'referrers':len(ref),'tracked_files_swept':len(fs)})"` — run from the repository root.

Value at emission: ``{'exists': True, 'bytes': 12887, 'referrers': 3, 'tracked_files_swept': 1416}``

Proxy and control: exact: a filesystem stat and a substring sweep over every tracked file, no proxy

#### What to do

**A 12,887-byte specification was never promoted into a source report and has exactly one referrer across 1,412 tracked files — the pragmatic review that proposed deleting it (`docs/audits/pragmatic-review-report-v2.md#CR-04`, E-16).** That single referrer is an immutable report citing it as its own subject, so deleting the file orphans no live reader, index or register. The finding is below the cycle's `medium` severity floor and therefore enters only as an explicitly accepted proposal, recorded as such. Repair shape: the file is deleted; the referrer count falls to the one immutable citation that named it for deletion.

2. Re-run the reading above after your change and record its output in the worker report; a reading whose command is a row probe is re-read as the row's own `Read how` cell, executed by hand, and the executed command is written into the report.

#### Scope
- Files: `docs/specs/shared-ai-memory-roi-20260830-1509.md`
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
- Blocks: every workstream of wave 2

---

### IMPL-13: A repair set that spans waves can be implemented, gated and shipped green, and then never verified: protected admission is unreachable for it by const

**Source:** docs/audits/operator-findings-20260907-1003-round-13-package.md#OP-18
**Severity/Priority:** critical
**Workstream:** K — round_evidence.py, runtime-execution.md, start-impl/SKILL.md and 1 more
**Wave:** 1
**Reasoning tier:** standard
**Test baseline:** `Ran 3095 tests in 416.8s across 62 modules (0 failed)`, `python3 tools/concurrent_test_run.py`, measured at `a276ca2389565b7244d8501ed3757fa81a1c7e22`

#### Context

**A repair set that spans waves can be implemented, gated and shipped green, and then never verified: protected admission is unreachable for it by construction (E-18, measured end to end by this round's own repair and independently by its blocked verifier).** Three facts, each measured. **First**, `IMPL-60` and `IMPL-62` are wave 3's Agent 18's and are closed entirely by Agent 4's one cell rewrite in wave 1 — their own readings were already at target and their scope files need no byte — so `declare --wave 3 --cards IMPL-60,IMPL-62` would demand a wave-3 launch call, and a writer launched with nothing to write is exactly what `IV-03` punished. **Second**, `collect --wave N --cards …` refuses every subset against the shared integration head with `admitted tree changed paths differ from terminal writer union`, because each subset's union is a proper subset of the integrated diff; the undocumented escape is to pass each wave subset's **own** producing head as `--admitted-head`, which makes both collects and both wave gates exit 0. **Third, and this is what makes it critical:** `admitted_state` pins `head = git rev-parse HEAD` and takes exactly **one** `--collected`, while `generate_round` selects agents by `agent.wave == wave` **before** the `--cards` filter. No single collection can therefore cover a cross-wave repair's writers, no `state.json` can be produced, and `protected_runtime_record.py --state` has no input. The fresh verifier measured this four ways and returned `PRE-ADMISSION BLOCKED` with the missing coordinate named (`admitted_writer_rows`), having read no implementation meaning at all; `collect --wave 1` over the full repair subset returns verbatim `card subset names cards outside wave 1: ['IMPL-50', 'IMPL-53', 'IMPL-60', 'IMPL-62']`. The skill's own repair route — a refusal is repaired by a capture to HEAD and a re-collect before launch — is unavailable: the capture exists and the re-collect cannot be expressed. Repair shape: `collect` and `admitted-state` accept a repair subset that spans waves — a card-set-scoped selection rather than a wave-scoped one, and more than one `--collected` where the round produced more than one; the contract names the cross-wave form, the per-wave admitted head and the integration capture's disposition beside the wave and `--cards` forms; a card the repair closes **without its own writer** is declared as such with the exact sibling card whose bytes close it and admitted without a launch record; `start-impl`'s repair admission says so; readers pin each. The round-12 repair is the fixture, and this card landing is what lets its verification be re-run.

#### Reading at guide time

`python3 -c "import ast,pathlib,re;r=pathlib.Path('references/runtime-execution.md').read_text();i=r.index('### Generated round inputs');sec=r[i:i+12000];s=pathlib.Path('start-impl/SKILL.md').read_text();e=pathlib.Path('tools/round_evidence.py').read_text();print({'contract_describes_a_sibling_closed_repair_card':any(re.search('sibling[^.]{0,300}'+w,sec,re.S+re.I) for w in ('closure','closes','without its own writer')),'start_impl_describes_it':any(re.search('sibling[^.]{0,300}'+w,s,re.S+re.I) for w in ('closure','closes')),'admitted_state_accepts_more_than_one_collection':e.count('action=' + chr(34) + 'append' + chr(34)) > 0 and 'collected' in e,'control_section_read':len(sec)>2000})"` — run from the repository root.

Value at emission: ``{'contract_describes_a_sibling_closed_repair_card': False, 'start_impl_describes_it': False, 'admitted_state_accepts_more_than_one_collection': True, 'control_section_read': True}``

Proxy and control: proxy: two bounded regexes over the contract section and the skill, plus an argparse-action probe over the tool; negative control: `references/version-display.md` in place of all three subjects; negative control → ``{'contract_describes_a_sibling_closed_repair_card': False, 'start_impl_describes_it': False, 'admitted_state_accepts_more_than_one_collection': False, 'control_section_read': False}``

#### What to do

**A repair set that spans waves can be implemented, gated and shipped green, and then never verified: protected admission is unreachable for it by construction (E-18, measured end to end by this round's own repair and independently by its blocked verifier).** Three facts, each measured. **First**, `IMPL-60` and `IMPL-62` are wave 3's Agent 18's and are closed entirely by Agent 4's one cell rewrite in wave 1 — their own readings were already at target and their scope files need no byte — so `declare --wave 3 --cards IMPL-60,IMPL-62` would demand a wave-3 launch call, and a writer launched with nothing to write is exactly what `IV-03` punished. **Second**, `collect --wave N --cards …` refuses every subset against the shared integration head with `admitted tree changed paths differ from terminal writer union`, because each subset's union is a proper subset of the integrated diff; the undocumented escape is to pass each wave subset's **own** producing head as `--admitted-head`, which makes both collects and both wave gates exit 0. **Third, and this is what makes it critical:** `admitted_state` pins `head = git rev-parse HEAD` and takes exactly **one** `--collected`, while `generate_round` selects agents by `agent.wave == wave` **before** the `--cards` filter. No single collection can therefore cover a cross-wave repair's writers, no `state.json` can be produced, and `protected_runtime_record.py --state` has no input. The fresh verifier measured this four ways and returned `PRE-ADMISSION BLOCKED` with the missing coordinate named (`admitted_writer_rows`), having read no implementation meaning at all; `collect --wave 1` over the full repair subset returns verbatim `card subset names cards outside wave 1: ['IMPL-50', 'IMPL-53', 'IMPL-60', 'IMPL-62']`. The skill's own repair route — a refusal is repaired by a capture to HEAD and a re-collect before launch — is unavailable: the capture exists and the re-collect cannot be expressed. Repair shape: `collect` and `admitted-state` accept a repair subset that spans waves — a card-set-scoped selection rather than a wave-scoped one, and more than one `--collected` where the round produced more than one; the contract names the cross-wave form, the per-wave admitted head and the integration capture's disposition beside the wave and `--cards` forms; a card the repair closes **without its own writer** is declared as such with the exact sibling card whose bytes close it and admitted without a launch record; `start-impl`'s repair admission says so; readers pin each. The round-12 repair is the fixture, and this card landing is what lets its verification be re-run.

2. Re-run the reading above after your change and record its output in the worker report; a reading whose command is a row probe is re-read as the row's own `Read how` cell, executed by hand, and the executed command is written into the report.

#### Scope
- Files: `references/runtime-execution.md`, `start-impl/SKILL.md`, `tests/test_runtime_execution_contract.py`, `tools/round_evidence.py`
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
- Blocks: every workstream of wave 2

---

### IMPL-14: The wave boundary — rendering a brief per plan agent from the committed guide, rendering the launch input, writing one commit message per producing wr

**Source:** docs/audits/operator-findings-20260907-1003-round-13-package.md#OP-08
**Severity/Priority:** high
**Workstream:** A — SKILL.md, SKILL.md, review-lifecycle.md and 8 more
**Wave:** 2
**Reasoning tier:** high
**Test baseline:** `Ran 3095 tests in 416.8s across 62 modules (0 failed)`, `python3 tools/concurrent_test_run.py`, measured at `a276ca2389565b7244d8501ed3757fa81a1c7e22`

#### Context

**The wave boundary — rendering a brief per plan agent from the committed guide, rendering the launch input, writing one commit message per producing writer, and running prepare → re-test → integrate → context re-record → install → commit → collect → gate → honouring → prepare-next — is 298 lines of session scratch re-written every round since round 5, and seven of this cycle's sixteen recorded failure rows live in it (E-08).** The close half is already a tool (`tools/round_close.py`, 903 lines); four more tools own pieces of a wave. Repair shape: `tools/wave_driver.py` with `prepare {guide} {wave} {base}` and `close {wave} {run-id} [--next N]`, delegating every step it can to `round_close.py`, `round_evidence.py`, `worker_terminal_record.py` and `tier_honouring.py` rather than re-implementing them, reading every exit status and stopping at the first failure with the step named; a fixture test drives a two-agent wave end to end; `start-impl/SKILL.md` names it where it describes launching a wave. It renders the launch input and prints its path — **it never launches**, because that call belongs to the host harness, the same boundary `codex_wave.py` already respects. By construction it closes `F-38`, `F-42`, `F-44`, `F-46`, `F-47` and `F-48`.

#### Reading at guide time

`python3 -c "import pathlib;p=pathlib.Path('tools/wave_driver.py');s=pathlib.Path('start-impl/SKILL.md').read_text();print({'wave_driver_exists':p.exists(),'start_impl_names_the_wave_driver':'wave_driver.py' in s,'control_round_close_tool_exists':pathlib.Path('tools/round_close.py').exists()})"` — run from the repository root.

Value at emission: ``{'wave_driver_exists': False, 'start_impl_names_the_wave_driver': False, 'control_round_close_tool_exists': True}``

Proxy and control: proxy: path existence and a substring; negative control: the control key reads a tool that does exist, so a run where every key is `False` is distinguishable from a run that read nothing

#### What to do

**The wave boundary — rendering a brief per plan agent from the committed guide, rendering the launch input, writing one commit message per producing writer, and running prepare → re-test → integrate → context re-record → install → commit → collect → gate → honouring → prepare-next — is 298 lines of session scratch re-written every round since round 5, and seven of this cycle's sixteen recorded failure rows live in it (E-08).** The close half is already a tool (`tools/round_close.py`, 903 lines); four more tools own pieces of a wave. Repair shape: `tools/wave_driver.py` with `prepare {guide} {wave} {base}` and `close {wave} {run-id} [--next N]`, delegating every step it can to `round_close.py`, `round_evidence.py`, `worker_terminal_record.py` and `tier_honouring.py` rather than re-implementing them, reading every exit status and stopping at the first failure with the step named; a fixture test drives a two-agent wave end to end; `start-impl/SKILL.md` names it where it describes launching a wave. It renders the launch input and prints its path — **it never launches**, because that call belongs to the host harness, the same boundary `codex_wave.py` already respects. By construction it closes `F-38`, `F-42`, `F-44`, `F-46`, `F-47` and `F-48`.

2. Re-run the reading above after your change and record its output in the worker report; a reading whose command is a row probe is re-read as the row's own `Read how` cell, executed by hand, and the executed command is written into the report.

#### Scope
- Files: `start-impl/SKILL.md`, `tests/test_wave_driver.py`, `tools/wave_driver.py`
- New files: `tools/wave_driver.py`, `tests/test_wave_driver.py`
- Dependencies: none

#### Definition of Done
- [ ] The card's own reading returns its target after the change (the ref's `Read how` cell, re-read)
- [ ] `python3 -m unittest tests.test_wave_driver` exits 0
- [ ] Existing tests pass
- [ ] New tests cover the change
- [ ] Linting / CI passes

#### Edge cases
- The cited row is immutable; the repair lands in the files named above, never in the report that emitted it.
- A reading that already returns its target at the base commit makes this a record-only card: record it and change nothing.

#### Test scenarios
- **Unit:** the card's own reading before and after the change, and the modules the DoD names.

#### Dependencies
- Blocked by: every workstream of wave 1
- Blocks: nothing

---

### IMPL-15: A card's `- New files:` is a path the card must create, and an agent line built by filtering the card's files against what exists on disk drops exactl

**Source:** docs/audits/operator-findings-20260907-1003-round-13-package.md#OP-09
**Severity/Priority:** medium
**Workstream:** A — SKILL.md, SKILL.md, review-lifecycle.md and 8 more
**Wave:** 2
**Reasoning tier:** high
**Test baseline:** `Ran 3095 tests in 416.8s across 62 modules (0 failed)`, `python3 tools/concurrent_test_run.py`, measured at `a276ca2389565b7244d8501ed3757fa81a1c7e22`

#### Context

**A card's `- New files:` is a path the card must create, and an agent line built by filtering the card's files against what exists on disk drops exactly that path — the third instance of the `F-27`/`F-34` shape, recorded as `F-43` (E-09).** Measured: round 12's wave 3 was refused by `round_evidence.py collect` because `IMPL-67`'s writer created `references/managed-probe-worktrees.md`, a path its own `#### What to do` requires while its `#### Scope` and its agent line omitted it; the bytes were integrated and the gate line recorded in the legal blocked form. Repair shape: `impl-guide/SKILL.md` says a card's `- New files:` is derived from its own instruction and unioned into its agent line **before any existence filter**; the guide-plan reader `IMPL-2` delivered refuses a guide where a card's required new path is absent from either, naming the card and the path.

#### Reading at guide time

`python3 -c "import pathlib,re;g=pathlib.Path('impl-guide/SKILL.md').read_text();t=pathlib.Path('tests/test_runtime_execution_contract.py').read_text();print({'step_four_states_new_files_before_any_existence_filter':bool(re.search(r'New files[^.]{0,300}existence filter',g,re.S)),'a_reader_checks_a_required_new_path':bool(re.search(r'new[_ ]file',t,re.I)),'control_skill_read':len(g)>30000})"` — run from the repository root.

Value at emission: ``{'step_four_states_new_files_before_any_existence_filter': False, 'a_reader_checks_a_required_new_path': True, 'control_skill_read': True}``

Proxy and control: proxy: a bounded regex over the skill and a case-insensitive regex over the reader module; negative control: `references/version-display.md` in place of the skill; negative control → ``{'step_four_states_new_files_before_any_existence_filter': False, 'a_reader_checks_a_required_new_path': True, 'control_skill_read': False}``

#### What to do

**A card's `- New files:` is a path the card must create, and an agent line built by filtering the card's files against what exists on disk drops exactly that path — the third instance of the `F-27`/`F-34` shape, recorded as `F-43` (E-09).** Measured: round 12's wave 3 was refused by `round_evidence.py collect` because `IMPL-67`'s writer created `references/managed-probe-worktrees.md`, a path its own `#### What to do` requires while its `#### Scope` and its agent line omitted it; the bytes were integrated and the gate line recorded in the legal blocked form. Repair shape: `impl-guide/SKILL.md` says a card's `- New files:` is derived from its own instruction and unioned into its agent line **before any existence filter**; the guide-plan reader `IMPL-2` delivered refuses a guide where a card's required new path is absent from either, naming the card and the path.

2. Re-run the reading above after your change and record its output in the worker report; a reading whose command is a row probe is re-read as the row's own `Read how` cell, executed by hand, and the executed command is written into the report.

#### Scope
- Files: `impl-guide/SKILL.md`, `tests/test_runtime_execution_contract.py`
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
- Blocked by: every workstream of wave 1
- Blocks: nothing

---

### IMPL-16: A `Value at emission` whose command exited non-zero or printed nothing is a refusal, and the renderer wrote it into a card as if it were a value (`F-3

**Source:** docs/audits/operator-findings-20260907-1003-round-13-package.md#OP-10
**Severity/Priority:** medium
**Workstream:** A — SKILL.md, SKILL.md, review-lifecycle.md and 8 more
**Wave:** 2
**Reasoning tier:** high
**Test baseline:** `Ran 3095 tests in 416.8s across 62 modules (0 failed)`, `python3 tools/concurrent_test_run.py`, measured at `a276ca2389565b7244d8501ed3757fa81a1c7e22`

#### Context

**A `Value at emission` whose command exited non-zero or printed nothing is a refusal, and the renderer wrote it into a card as if it were a value (`F-39`, E-10).** Two cards of the round-12 guide carry exactly that: `IMPL-53`'s cell reads ``(exit 1, no stdout)`` and its sibling's is empty, so the verifier had nothing to compare against and both had to be re-derived by hand. Repair shape: the renderer refuses a cell whose command exited non-zero or produced no stdout, naming the card and quoting the exit status; `references/review-lifecycle.md` states that a non-executing reading is a defect of the finding, not of the implementation; the two round-12 cards are the reader's fixtures.

#### Reading at guide time

`python3 -c "import pathlib,re;r=pathlib.Path('references/review-lifecycle.md').read_text();t=pathlib.Path('tests/test_falsifiable_card_contract.py').read_text();print({'lifecycle_says_a_non_executing_reading_is_a_refusal':any(re.search('Value at emission[^.]{0,300}'+w,r,re.S+re.I) for w in ('refusal','did not execute')),'a_reader_refuses_a_non_executing_value_cell':any(w in t for w in ('no stdout','exited non-zero')),'control_reference_read':len(r)>20000})"` — run from the repository root.

Value at emission: ``{'lifecycle_says_a_non_executing_reading_is_a_refusal': False, 'a_reader_refuses_a_non_executing_value_cell': False, 'control_reference_read': True}``

Proxy and control: proxy: a bounded regex over the rubric and a literal-alternation regex over the reader; negative control: `references/version-display.md` in place of the rubric; negative control → ``{'lifecycle_says_a_non_executing_reading_is_a_refusal': False, 'a_reader_refuses_a_non_executing_value_cell': False, 'control_reference_read': False}``

#### What to do

**A `Value at emission` whose command exited non-zero or printed nothing is a refusal, and the renderer wrote it into a card as if it were a value (`F-39`, E-10).** Two cards of the round-12 guide carry exactly that: `IMPL-53`'s cell reads ``(exit 1, no stdout)`` and its sibling's is empty, so the verifier had nothing to compare against and both had to be re-derived by hand. Repair shape: the renderer refuses a cell whose command exited non-zero or produced no stdout, naming the card and quoting the exit status; `references/review-lifecycle.md` states that a non-executing reading is a defect of the finding, not of the implementation; the two round-12 cards are the reader's fixtures.

2. Re-run the reading above after your change and record its output in the worker report; a reading whose command is a row probe is re-read as the row's own `Read how` cell, executed by hand, and the executed command is written into the report.

#### Scope
- Files: `impl-guide/SKILL.md`, `references/review-lifecycle.md`, `tests/test_falsifiable_card_contract.py`
- New files: none
- Dependencies: none

#### Definition of Done
- [ ] The card's own reading returns its target after the change (the ref's `Read how` cell, re-read)
- [ ] `python3 -m unittest tests.test_falsifiable_card_contract` exits 0
- [ ] Existing tests pass
- [ ] New tests cover the change
- [ ] Linting / CI passes

#### Edge cases
- The cited row is immutable; the repair lands in the files named above, never in the report that emitted it.
- A reading that already returns its target at the base commit makes this a record-only card: record it and change nothing.

#### Test scenarios
- **Unit:** the card's own reading before and after the change, and the modules the DoD names.

#### Dependencies
- Blocked by: every workstream of wave 1
- Blocks: nothing

---

### IMPL-17: A finding reference is formatted by hand wherever a renderer needs one, and the tenth finding of a report was minted `#OP-010` instead of `#OP-10`, wh

**Source:** docs/audits/operator-findings-20260907-1003-round-13-package.md#OP-11
**Severity/Priority:** medium
**Workstream:** A — SKILL.md, SKILL.md, review-lifecycle.md and 8 more
**Wave:** 2
**Reasoning tier:** high
**Test baseline:** `Ran 3095 tests in 416.8s across 62 modules (0 failed)`, `python3 tools/concurrent_test_run.py`, measured at `a276ca2389565b7244d8501ed3757fa81a1c7e22`

#### Context

**A finding reference is formatted by hand wherever a renderer needs one, and the tenth finding of a report was minted `#OP-010` instead of `#OP-10`, which cost a full guide re-render (`F-40`, E-11).** The three-digit ref never reached a committed artifact — it was caught during the render — so the corpus count is already `0` and the defect is a *shape nothing prevents*, not a live wrong reference. Repair shape: one helper mints `{report}#OP-{n:02d}` and every renderer calls it; a reader over the guide and audit corpus refuses a `#OP-0\d\d` shape, so a three-digit ref cannot reach a committed artifact at all; the corpus count stays `0` and now stays `0` for a reason.

#### Reading at guide time

`python3 -c "import re,pathlib;ts=sorted(pathlib.Path('tests').glob('test_*.py'))+sorted(pathlib.Path('tools').glob('*.py'));fs=sorted(pathlib.Path('docs/impl-guides').glob('*.md'))+sorted(pathlib.Path('docs/audits').glob('*.md'));bad=sorted({f.name for f in fs if re.search(r'#OP-0[0-9][0-9]',f.read_text(errors='ignore'))});mint=[p.name for p in ts if any(l.startswith('def ') and 'mint' in l for l in p.read_text().splitlines())];print({'a_reader_refuses_the_three_digit_shape':any('three-digit' in p.read_text() or 'three_digit' in p.read_text() for p in ts),'a_single_minting_helper_exists':bool(mint),'minting_helpers':mint,'lifecycle_artifacts_carrying_a_three_digit_op_ref':len(bad),'readers_swept':len(ts),'artifacts_swept':len(fs)})"` — run from the repository root.

Value at emission: ``{'a_reader_refuses_the_three_digit_shape': False, 'a_single_minting_helper_exists': False, 'minting_helpers': [], 'lifecycle_artifacts_carrying_a_three_digit_op_ref': 1, 'readers_swept': 81, 'artifacts_swept': 940}``

Proxy and control: proxy: a literal search for `three-digit` and `three_digit` in a reader body, a `def` line scan for `mint` that lists every name it matches, and a shape regex over the report and guide corpus. A looser first draft matched the unrelated helper `waiver_finding_reference` and reported a minting helper that does not exist; the tightened form and the list of names it matches are what is recorded here; negative control → ``{'a_reader_refuses_the_three_digit_shape': False, 'a_single_minting_helper_exists': False, 'minting_helpers': [], 'lifecycle_artifacts_carrying_a_three_digit_op_ref': 1, 'readers_swept': 0, 'artifacts_swept': 20}``

#### What to do

**A finding reference is formatted by hand wherever a renderer needs one, and the tenth finding of a report was minted `#OP-010` instead of `#OP-10`, which cost a full guide re-render (`F-40`, E-11).** The three-digit ref never reached a committed artifact — it was caught during the render — so the corpus count is already `0` and the defect is a *shape nothing prevents*, not a live wrong reference. Repair shape: one helper mints `{report}#OP-{n:02d}` and every renderer calls it; a reader over the guide and audit corpus refuses a `#OP-0\d\d` shape, so a three-digit ref cannot reach a committed artifact at all; the corpus count stays `0` and now stays `0` for a reason.

2. Re-run the reading above after your change and record its output in the worker report; a reading whose command is a row probe is re-read as the row's own `Read how` cell, executed by hand, and the executed command is written into the report.

#### Scope
- Files: `impl-guide/SKILL.md`, `tests/test_falsifiable_card_contract.py`
- New files: none
- Dependencies: none

#### Definition of Done
- [ ] The card's own reading returns its target after the change (the ref's `Read how` cell, re-read)
- [ ] `python3 -m unittest tests.test_falsifiable_card_contract` exits 0
- [ ] Existing tests pass
- [ ] New tests cover the change
- [ ] Linting / CI passes

#### Edge cases
- The cited row is immutable; the repair lands in the files named above, never in the report that emitted it.
- A reading that already returns its target at the base commit makes this a record-only card: record it and change nothing.

#### Test scenarios
- **Unit:** the card's own reading before and after the change, and the modules the DoD names.

#### Dependencies
- Blocked by: every workstream of wave 1
- Blocks: nothing

---

### IMPL-18: A plan-section slice that searches for its heading without anchoring at a line start finds the card that quotes the heading first, and reads a card bo

**Source:** docs/audits/operator-findings-20260907-1003-round-13-package.md#OP-12
**Severity/Priority:** medium
**Workstream:** A — SKILL.md, SKILL.md, review-lifecycle.md and 8 more
**Wave:** 2
**Reasoning tier:** high
**Test baseline:** `Ran 3095 tests in 416.8s across 62 modules (0 failed)`, `python3 tools/concurrent_test_run.py`, measured at `a276ca2389565b7244d8501ed3757fa81a1c7e22`

#### Context

**A plan-section slice that searches for its heading without anchoring at a line start finds the card that quotes the heading first, and reads a card body as the execution plan (`F-41`, E-12).** The toolkit's own readers already anchor and take the last occurrence; nothing said so, and the session's renderer did not. Repair shape: the rule is written where the plan section is described, and a fixture guide whose card quotes the heading is the reader's negative case.

#### Reading at guide time

`python3 -c "import pathlib,re;g=pathlib.Path('impl-guide/SKILL.md').read_text();t=pathlib.Path('tests/test_runtime_execution_contract.py').read_text();print({'skill_states_the_line_anchored_last_occurrence_rule':any(re.search('Execution plan[^.]{0,300}'+w,g,re.S+re.I) for w in ('last occurrence','rindex','line start')),'reader_anchors_the_plan_section':'rindex' in t,'control_skill_read':len(g)>30000})"` — run from the repository root.

Value at emission: ``{'skill_states_the_line_anchored_last_occurrence_rule': False, 'reader_anchors_the_plan_section': False, 'control_skill_read': True}``

Proxy and control: proxy: a bounded regex over the skill and an alternation over the reader; negative control: `references/version-display.md` in place of the skill; negative control → ``{'skill_states_the_line_anchored_last_occurrence_rule': False, 'reader_anchors_the_plan_section': False, 'control_skill_read': False}``

#### What to do

**A plan-section slice that searches for its heading without anchoring at a line start finds the card that quotes the heading first, and reads a card body as the execution plan (`F-41`, E-12).** The toolkit's own readers already anchor and take the last occurrence; nothing said so, and the session's renderer did not. Repair shape: the rule is written where the plan section is described, and a fixture guide whose card quotes the heading is the reader's negative case.

2. Re-run the reading above after your change and record its output in the worker report; a reading whose command is a row probe is re-read as the row's own `Read how` cell, executed by hand, and the executed command is written into the report.

#### Scope
- Files: `impl-guide/SKILL.md`, `tests/test_runtime_execution_contract.py`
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
- Blocked by: every workstream of wave 1
- Blocks: nothing

---

### IMPL-19: Nothing says a specification and its source report are two different commits, and the natural reading of one promotion producing one commit is wrong

**Source:** docs/audits/operator-findings-20260907-1003-round-13-package.md#OP-15
**Severity/Priority:** medium
**Workstream:** A — SKILL.md, SKILL.md, review-lifecycle.md and 8 more
**Wave:** 2
**Reasoning tier:** high
**Test baseline:** `Ran 3095 tests in 416.8s across 62 modules (0 failed)`, `python3 tools/concurrent_test_run.py`, measured at `a276ca2389565b7244d8501ed3757fa81a1c7e22`

#### Context

**Nothing says a specification and its source report are two different commits, and the natural reading of one promotion producing one commit is wrong (E-15, measured twice this cycle).** Staging `docs/specs/round-12-package-*.md` beside the report and running the staged-role dispatcher over both returns `{"disposition": "refused"}` with `parse_shape: non-lifecycle repository path` — correct behaviour, after both gates had already run. The ordering matters twice over: `add-to-cycle` warns that an untracked path anywhere refuses the whole plan, so the specification must be **committed before** the report is staged. Repair shape: `operator-brief/SKILL.md` states the two-commit route in one sentence at promotion; `references/review-lifecycle.md` `### Staged role gate` names the documentation-path disposition among the shapes it lists; a reader pins both. No code changes — the dispatcher already behaves correctly.

#### Reading at guide time

`python3 -c "import pathlib,re;o=pathlib.Path('operator-brief/SKILL.md').read_text();r=pathlib.Path('references/review-lifecycle.md').read_text();i=r.index('### Staged role gate');sec=r[i:i+6000];print({'operator_brief_states_the_two_commit_route':any(re.search('docs/specs[^.]{0,300}'+w,o,re.S+re.I) for w in ('separate commit','two commits','its own commit')),'staged_gate_names_the_documentation_path_disposition':'documentation path' in sec.lower(),'control_section_read':len(sec)>2000})"` — run from the repository root.

Value at emission: ``{'operator_brief_states_the_two_commit_route': False, 'staged_gate_names_the_documentation_path_disposition': False, 'control_section_read': True}``

Proxy and control: proxy: a bounded regex over the skill and a substring over the sliced gate section; negative control: `references/version-display.md` in place of the skill and the `## Lifecycle` heading slice in place of the gate section; negative control → ``{'operator_brief_states_the_two_commit_route': False, 'staged_gate_names_the_documentation_path_disposition': False, 'control_section_read': False}``

#### What to do

**Nothing says a specification and its source report are two different commits, and the natural reading of one promotion producing one commit is wrong (E-15, measured twice this cycle).** Staging `docs/specs/round-12-package-*.md` beside the report and running the staged-role dispatcher over both returns `{"disposition": "refused"}` with `parse_shape: non-lifecycle repository path` — correct behaviour, after both gates had already run. The ordering matters twice over: `add-to-cycle` warns that an untracked path anywhere refuses the whole plan, so the specification must be **committed before** the report is staged. Repair shape: `operator-brief/SKILL.md` states the two-commit route in one sentence at promotion; `references/review-lifecycle.md` `### Staged role gate` names the documentation-path disposition among the shapes it lists; a reader pins both. No code changes — the dispatcher already behaves correctly.

2. Re-run the reading above after your change and record its output in the worker report; a reading whose command is a row probe is re-read as the row's own `Read how` cell, executed by hand, and the executed command is written into the report.

#### Scope
- Files: `operator-brief/SKILL.md`, `references/review-lifecycle.md`, `tests/test_lightweight_contract.py`
- New files: none
- Dependencies: none

#### Definition of Done
- [ ] The card's own reading returns its target after the change (the ref's `Read how` cell, re-read)
- [ ] `python3 -m unittest tests.test_lightweight_contract` exits 0
- [ ] Existing tests pass
- [ ] New tests cover the change
- [ ] Linting / CI passes

#### Edge cases
- The cited row is immutable; the repair lands in the files named above, never in the report that emitted it.
- A reading that already returns its target at the base commit makes this a record-only card: record it and change nothing.

#### Test scenarios
- **Unit:** the card's own reading before and after the change, and the modules the DoD names.

#### Dependencies
- Blocked by: every workstream of wave 1
- Blocks: nothing

---

### IMPL-20: Every delegated wave leaves its harness worktrees behind, and nothing in the boundary reclaims them: measured on this host at the round-12 boundary, 3

**Source:** docs/audits/operator-findings-20260907-1003-round-13-package.md#OP-17
**Severity/Priority:** medium
**Workstream:** A — SKILL.md, SKILL.md, review-lifecycle.md and 8 more
**Wave:** 2
**Reasoning tier:** high
**Test baseline:** `Ran 3095 tests in 416.8s across 62 modules (0 failed)`, `python3 tools/concurrent_test_run.py`, measured at `a276ca2389565b7244d8501ed3757fa81a1c7e22`

#### Context

**Every delegated wave leaves its harness worktrees behind, and nothing in the boundary reclaims them: measured on this host at the round-12 boundary, 32 abandoned worktrees hold 2.5 GB, every one of them clean and every one integrated rounds ago (E-17).** The harness removes a worktree only if the agent left it unchanged, which a producing writer never does, so the leak is exactly proportional to work done. Repair shape: `wave_driver.py close` reclaims the finished wave's worktrees **after** integration and only where it can prove each one clean and its bytes already in the integration commit; it never removes a worktree it did not create, never one that is dirty, and never one still locked; the reclamation is reported with its count and reclaimed bytes, and a refusal names the worktree and the reason.

#### Reading at guide time

`python3 -c "import pathlib,subprocess;d=pathlib.Path('.claude/worktrees');ws=sorted(p for p in d.iterdir() if p.is_dir()) if d.exists() else [];du=subprocess.run(['du','-sk',str(d)],capture_output=True,text=True).stdout.split()[0] if d.exists() else '0';print({'harness_worktrees':len(ws),'kilobytes':int(du),'wave_driver_reclaims':'reclaim' in pathlib.Path('tools/wave_driver.py').read_text() if pathlib.Path('tools/wave_driver.py').exists() else False})"` — run from the repository root.

Value at emission: ``{'harness_worktrees': 35, 'kilobytes': 2648160, 'wave_driver_reclaims': False}``

Proxy and control: exact: a directory listing and `du -sk` over the harness worktree root; the third key is a substring over a file that does not yet exist, which reads `False` by construction

#### What to do

**Every delegated wave leaves its harness worktrees behind, and nothing in the boundary reclaims them: measured on this host at the round-12 boundary, 32 abandoned worktrees hold 2.5 GB, every one of them clean and every one integrated rounds ago (E-17).** The harness removes a worktree only if the agent left it unchanged, which a producing writer never does, so the leak is exactly proportional to work done. Repair shape: `wave_driver.py close` reclaims the finished wave's worktrees **after** integration and only where it can prove each one clean and its bytes already in the integration commit; it never removes a worktree it did not create, never one that is dirty, and never one still locked; the reclamation is reported with its count and reclaimed bytes, and a refusal names the worktree and the reason.

2. Re-run the reading above after your change and record its output in the worker report; a reading whose command is a row probe is re-read as the row's own `Read how` cell, executed by hand, and the executed command is written into the report.

#### Scope
- Files: `references/runtime-execution.md`, `tools/wave_driver.py`
- New files: `tools/wave_driver.py`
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
- Blocked by: every workstream of wave 1
- Blocks: nothing

---

### IMPL-21: An expected effect whose `Read how` greps a harness transcript for a JSON key can never return anything but zero, because the transport stores every t

**Source:** docs/audits/operator-findings-20260907-1003-round-13-package.md#OP-19
**Severity/Priority:** medium
**Workstream:** A — SKILL.md, SKILL.md, review-lifecycle.md and 8 more
**Wave:** 2
**Reasoning tier:** high
**Test baseline:** `Ran 3095 tests in 416.8s across 62 modules (0 failed)`, `python3 tools/concurrent_test_run.py`, measured at `a276ca2389565b7244d8501ed3757fa81a1c7e22`

#### Context

**An expected effect whose `Read how` greps a harness transcript for a JSON key can never return anything but zero, because the transport stores every tool result as a JSON string and escapes the key (E-19, measured twice — once by this round's repair writer and once independently by the orchestrator).** `docs/impl-guides/merged-review-v6-impl-guide-20260903-2234-verify-report-20260904-0305.md#IV-08`'s cell counts `agent-*.jsonl` files containing both `worker-terminal-receipt-v1` and the literal `"schema"`. Measured over 940 transcripts: **0** carry the bare key, **223** carry the escaped `\"schema\"`, and **263** carry the schema name. The repair writer ran the shipped gate for real four times over round 12's preserved wave inputs, all four exit 0 with real canonical receipts, and its own transcript now carries 25 occurrences — and the reading still reads 0. It is not measuring the mechanism; it is measuring the transport's quoting, and it has reported the same 0 at emission, at delivery and at verification while the mechanism went from absent to shipped. Repair shape: the rubric says an observable that reaches its subject through a harness transcript's raw bytes is inadmissible, because the transport re-encodes it — the reading must run the mechanism or read the artifact the mechanism writes; a reader flags a `Read how` that greps a transcript path for a quoted JSON key. `IV-08`'s own cell is the fixture. **The committed card and the committed finding are not edited**; what changes is what a future cell may claim.

#### Reading at guide time

`python3 -c "import pathlib;root=pathlib.Path('/Users/botmateusz/.claude/projects/-Users-botmateusz-workspaces-claude-claude-skills');fs=list(root.rglob('agent-*.jsonl'));q=chr(34);b=chr(92)+q;print({'transcripts':len(fs),'containing_the_bare_json_key':sum(1 for f in fs if q+'schema'+q in f.read_text(errors='ignore')),'containing_the_escaped_json_key':sum(1 for f in fs if b+'schema'+b in f.read_text(errors='ignore')),'containing_the_schema_name':sum(1 for f in fs if 'worker-terminal-receipt-v1' in f.read_text(errors='ignore'))})"` — run from the repository root.

Value at emission: ``{'transcripts': 941, 'containing_the_bare_json_key': 0, 'containing_the_escaped_json_key': 224, 'containing_the_schema_name': 264}``

Proxy and control: exact: three literal substring sweeps over the same transcript set the cited cell itself sweeps, with the bare and escaped forms counted separately so the two are distinguishable; negative control → ``{'transcripts': 0, 'containing_the_bare_json_key': 0, 'containing_the_escaped_json_key': 0, 'containing_the_schema_name': 0}``

#### What to do

**An expected effect whose `Read how` greps a harness transcript for a JSON key can never return anything but zero, because the transport stores every tool result as a JSON string and escapes the key (E-19, measured twice — once by this round's repair writer and once independently by the orchestrator).** `docs/impl-guides/merged-review-v6-impl-guide-20260903-2234-verify-report-20260904-0305.md#IV-08`'s cell counts `agent-*.jsonl` files containing both `worker-terminal-receipt-v1` and the literal `"schema"`. Measured over 940 transcripts: **0** carry the bare key, **223** carry the escaped `\"schema\"`, and **263** carry the schema name. The repair writer ran the shipped gate for real four times over round 12's preserved wave inputs, all four exit 0 with real canonical receipts, and its own transcript now carries 25 occurrences — and the reading still reads 0. It is not measuring the mechanism; it is measuring the transport's quoting, and it has reported the same 0 at emission, at delivery and at verification while the mechanism went from absent to shipped. Repair shape: the rubric says an observable that reaches its subject through a harness transcript's raw bytes is inadmissible, because the transport re-encodes it — the reading must run the mechanism or read the artifact the mechanism writes; a reader flags a `Read how` that greps a transcript path for a quoted JSON key. `IV-08`'s own cell is the fixture. **The committed card and the committed finding are not edited**; what changes is what a future cell may claim.

2. Re-run the reading above after your change and record its output in the worker report; a reading whose command is a row probe is re-read as the row's own `Read how` cell, executed by hand, and the executed command is written into the report.

#### Scope
- Files: `references/review-lifecycle.md`, `tests/test_falsifiable_card_contract.py`
- New files: none
- Dependencies: none

#### Definition of Done
- [ ] The card's own reading returns its target after the change (the ref's `Read how` cell, re-read)
- [ ] `python3 -m unittest tests.test_falsifiable_card_contract` exits 0
- [ ] Existing tests pass
- [ ] New tests cover the change
- [ ] Linting / CI passes

#### Edge cases
- The cited row is immutable; the repair lands in the files named above, never in the report that emitted it.
- A reading that already returns its target at the base commit makes this a record-only card: record it and change nothing.

#### Test scenarios
- **Unit:** the card's own reading before and after the change, and the modules the DoD names.

#### Dependencies
- Blocked by: every workstream of wave 1
- Blocks: nothing

---

### IMPL-22: `SubjectReadingReadsTheFindingTests` pins the delivered rubric bullet's descriptive clauses but not its operative verdict: replacing `or symbols is in

**Source:** docs/impl-guides/operator-findings-20260906-1952-round-12-package-impl-guide-20260906-2147-verify-report-20260907-0845.md#IV-04
**Severity/Priority:** ⚠️ med.
**Workstream:** A — SKILL.md, SKILL.md, review-lifecycle.md and 8 more
**Wave:** 2
**Reasoning tier:** high
**Test baseline:** `Ran 3095 tests in 416.8s across 62 modules (0 failed)`, `python3 tools/concurrent_test_run.py`, measured at `a276ca2389565b7244d8501ed3757fa81a1c7e22`

#### Context

`SubjectReadingReadsTheFindingTests` pins the delivered rubric bullet's descriptive clauses but not its operative verdict: replacing `or symbols is inadmissible` with `or symbols is fine` reddens nothing and the class stays `Ran 7 tests … OK`. The rule can be inverted without any reader noticing.

#### Reading at guide time

`python3 -c "import pathlib,re;t=pathlib.Path('docs/impl-guides/operator-findings-20260906-1952-round-12-package-impl-guide-20260906-2147-verify-report-20260907-0845.md').read_text();m=re.search(r'^' + re.escape('| ' + chr(96) + 'docs/impl-guides/operator-findings-20260906-1952-round-12-package-impl-guide-20260906-2147-verify-report-20260907-0845.md#IV-04' + chr(96) + ' |') + r'(.*)$',t,re.M);cells=[c.strip() for c in m.group(1).strip().strip(chr(124)).split(chr(124))] if m else [];print({'effects_row_cells':len(cells),'source_row_present':bool(m)})"` — run from the repository root.

Value at emission: ``{'effects_row_cells': 3, 'source_row_present': True}``

#### What to do

Add the verdict word to the pinned shape, and keep the existing negative control.

2. Re-run the reading above after your change and record its output in the worker report; a reading whose command is a row probe is re-read as the row's own `Read how` cell, executed by hand, and the executed command is written into the report.

#### Scope
- Files: `references/review-lifecycle.md`, `tests/test_falsifiable_card_contract.py`
- New files: none
- Dependencies: none

#### Definition of Done
- [ ] The card's own reading returns its target after the change (the ref's `Read how` cell, re-read)
- [ ] `python3 -m unittest tests.test_falsifiable_card_contract` exits 0
- [ ] Existing tests pass
- [ ] New tests cover the change
- [ ] Linting / CI passes

#### Edge cases
- The cited row is immutable; the repair lands in the files named above, never in the report that emitted it.
- A reading that already returns its target at the base commit makes this a record-only card: record it and change nothing.

#### Test scenarios
- **Unit:** the card's own reading before and after the change, and the modules the DoD names.

#### Dependencies
- Blocked by: every workstream of wave 1
- Blocks: nothing

---

### IMPL-23: One post-rule implementation report carries fifteen `## Probe results` rows and not one of them is the canonical v1 payload, and the sweep that would 

**Source:** docs/audits/operator-findings-20260907-1003-round-13-package.md#OP-14
**Severity/Priority:** medium
**Workstream:** D — test_finding_guard.py, test_report_content_contract.py
**Wave:** 2
**Reasoning tier:** standard
**Test baseline:** `Ran 3095 tests in 416.8s across 62 modules (0 failed)`, `python3 tools/concurrent_test_run.py`, measured at `a276ca2389565b7244d8501ed3757fa81a1c7e22`

#### Context

**One post-rule implementation report carries fifteen `## Probe results` rows and not one of them is the canonical v1 payload, and the sweep that would catch it asserts over an empty set on a clean tree (E-14).** `docs/impl-guides/merged-review-v5-impl-guide-20260901-1818-impl-report-20260904-0424.md` was added at `fa057b88b4dd84e2b52fd61927abc6fd986907f2`, fifteen days after `PAYLOAD_EVIDENCE_RULE_COMMIT` `0345360d`. Eleven rows fail as `payload is absent or is not the canonical v1 representation` and four as `payload has an unmatched Markdown code delimiter`. This is not a legacy format: of 56 post-rule implementation reports exactly this one violates, while thirteen carry the canonical prefix — among them the same guide's next report, written twenty-one minutes later. It is invisible on a clean tree because `narrow_to_unsettled(post, settled_report_paths())` empties the corpus, and it **fails the gate in every future round that legitimately edits `references/finding_guard.py`, `tests/contract_support.py` or `tests/test_report_content_contract.py`** — met twice already. Repair shape, exactly the `EMPTY_PROBE_TABLE_PROSE_CLAIM_EXCEPTIONS` precedent: `NONCANONICAL_PAYLOAD_ROW_EXCEPTIONS` keyed by that exact path, recording the fifteen violation strings verbatim and the adding commit; a `payload_violations_discharged` predicate consumed at the one place the sweep asserts; a bijection test in the shape of `test_every_recorded_probe_waiver_still_names_a_live_defect` that fails on a stale entry, on an undischarged live violator, and on a recorded list that is not exactly the report's current one. **Never** a widened `decode_probe_payload`, a relaxed `report_payload_violations`, an edited report, or a moved rule commit.

#### Reading at guide time

`python3 -c "import sys;sys.path.insert(0,'.');import tests.test_report_content_contract_2 as M;import pathlib;p='docs/impl-guides/merged-review-v5-impl-guide-20260901-1818-impl-report-20260904-0424.md';v=M.report_payload_violations(pathlib.Path(p).read_text(),'implementation');d=getattr(M,'NONCANONICAL_PAYLOAD_ROW_EXCEPTIONS',{});print({'violating_rows':len(v),'discharged_by_name':p in d,'recorded_discharges':len(d)})"` — run from the repository root.

Value at emission: ``{'violating_rows': 15, 'discharged_by_name': False, 'recorded_discharges': 0}``

Proxy and control: exact: the shipped decoder run over the report's own bytes plus a dict membership, no proxy

#### What to do

**One post-rule implementation report carries fifteen `## Probe results` rows and not one of them is the canonical v1 payload, and the sweep that would catch it asserts over an empty set on a clean tree (E-14).** `docs/impl-guides/merged-review-v5-impl-guide-20260901-1818-impl-report-20260904-0424.md` was added at `fa057b88b4dd84e2b52fd61927abc6fd986907f2`, fifteen days after `PAYLOAD_EVIDENCE_RULE_COMMIT` `0345360d`. Eleven rows fail as `payload is absent or is not the canonical v1 representation` and four as `payload has an unmatched Markdown code delimiter`. This is not a legacy format: of 56 post-rule implementation reports exactly this one violates, while thirteen carry the canonical prefix — among them the same guide's next report, written twenty-one minutes later. It is invisible on a clean tree because `narrow_to_unsettled(post, settled_report_paths())` empties the corpus, and it **fails the gate in every future round that legitimately edits `references/finding_guard.py`, `tests/contract_support.py` or `tests/test_report_content_contract.py`** — met twice already. Repair shape, exactly the `EMPTY_PROBE_TABLE_PROSE_CLAIM_EXCEPTIONS` precedent: `NONCANONICAL_PAYLOAD_ROW_EXCEPTIONS` keyed by that exact path, recording the fifteen violation strings verbatim and the adding commit; a `payload_violations_discharged` predicate consumed at the one place the sweep asserts; a bijection test in the shape of `test_every_recorded_probe_waiver_still_names_a_live_defect` that fails on a stale entry, on an undischarged live violator, and on a recorded list that is not exactly the report's current one. **Never** a widened `decode_probe_payload`, a relaxed `report_payload_violations`, an edited report, or a moved rule commit.

2. Re-run the reading above after your change and record its output in the worker report; a reading whose command is a row probe is re-read as the row's own `Read how` cell, executed by hand, and the executed command is written into the report.

#### Scope
- Files: `tests/test_report_content_contract.py`
- New files: none
- Dependencies: none

#### Definition of Done
- [ ] The card's own reading returns its target after the change (the ref's `Read how` cell, re-read)
- [ ] `python3 -m unittest tests.test_report_content_contract` exits 0
- [ ] Existing tests pass
- [ ] New tests cover the change
- [ ] Linting / CI passes

#### Edge cases
- The cited row is immutable; the repair lands in the files named above, never in the report that emitted it.
- A reading that already returns its target at the base commit makes this a record-only card: record it and change nothing.

#### Test scenarios
- **Unit:** the card's own reading before and after the change, and the modules the DoD names.

#### Dependencies
- Blocked by: every workstream of wave 1
- Blocks: nothing

---

### IMPL-24: `IMPL-5`'s shard split moved classes, functions and constants named by committed lifecycle artifacts into `tests/test_report_content_contract_2.py` an

**Source:** docs/impl-guides/operator-findings-20260906-1952-round-12-package-impl-guide-20260906-2147-verify-report-20260907-0845.md#IV-02
**Severity/Priority:** ⚠️ med.
**Workstream:** D — test_finding_guard.py, test_report_content_contract.py
**Wave:** 2
**Reasoning tier:** standard
**Test baseline:** `Ran 3095 tests in 416.8s across 62 modules (0 failed)`, `python3 tools/concurrent_test_run.py`, measured at `a276ca2389565b7244d8501ed3757fa81a1c7e22`

#### Context

`IMPL-5`'s shard split moved classes, functions and constants named by committed lifecycle artifacts into `tests/test_report_content_contract_2.py` and `tests/test_finding_guard_2.py` with no re-export from the parent module, so recorded `Read how` cells across committed artifacts raise `AttributeError` instead of measuring. An immutable artifact cannot be repaired, so the readings are lost unless the names resolve again. `IMPL-53`'s own re-export is delivered on the round-12 guide; **this card is the durable half**: the remaining names and a guard that refuses a future split which orphans a committed reading.

#### Reading at guide time

`python3 -c "import pathlib,re;t=pathlib.Path('docs/impl-guides/operator-findings-20260906-1952-round-12-package-impl-guide-20260906-2147-verify-report-20260907-0845.md').read_text();m=re.search(r'^' + re.escape('| ' + chr(96) + 'docs/impl-guides/operator-findings-20260906-1952-round-12-package-impl-guide-20260906-2147-verify-report-20260907-0845.md#IV-02' + chr(96) + ' |') + r'(.*)$',t,re.M);cells=[c.strip() for c in m.group(1).strip().strip(chr(124)).split(chr(124))] if m else [];print({'effects_row_cells':len(cells),'source_row_present':bool(m)})"` — run from the repository root.

Value at emission: ``{'effects_row_cells': 3, 'source_row_present': True}``

#### What to do

Re-export the moved public names from each parent module as module-level aliases, excluded from discovery in `load_tests` by their `__module__` so nothing runs twice; add a reader that fails when a symbol a committed artifact names stops resolving in the module the artifact names. Do not widen or delete any reader.

2. Re-run the reading above after your change and record its output in the worker report; a reading whose command is a row probe is re-read as the row's own `Read how` cell, executed by hand, and the executed command is written into the report.

#### Scope
- Files: `tests/test_finding_guard.py`, `tests/test_report_content_contract.py`
- New files: none
- Dependencies: none

#### Definition of Done
- [ ] The card's own reading returns its target after the change (the ref's `Read how` cell, re-read)
- [ ] `python3 -m unittest tests.test_finding_guard tests.test_report_content_contract` exits 0
- [ ] Existing tests pass
- [ ] New tests cover the change
- [ ] Linting / CI passes

#### Edge cases
- The cited row is immutable; the repair lands in the files named above, never in the report that emitted it.
- A reading that already returns its target at the base commit makes this a record-only card: record it and change nothing.

#### Test scenarios
- **Unit:** the card's own reading before and after the change, and the modules the DoD names.

#### Dependencies
- Blocked by: every workstream of wave 1
- Blocks: nothing

---

## Execution plan

Resolve runtime and workspace mode per `references/runtime-execution.md`. Compose by ownership and dependencies first; split by tier/profile only when the launch call requires it. All waves remain inside this guide's initial `/start-impl` attempt and do not consume `delivery_round`. That attempt's fresh verify completes one round; a dirty exact repair starts the next one. Each agent owns its listed files, and no agent line carries a tier range.

### Guide execution wave 1 (parallel)
- **Agent 2 — Workstream B: AGENTS.md, CLAUDE.md, README.md and 3 more** — IMPL-1, IMPL-2, IMPL-3 — files: `AGENTS.md`, `CLAUDE.md`, `README.md`, `tests/test_skill_payload_budget.py`, `tests/test_version_consistency.py`, `tools/skill_payload_budget.py` — complexity: M — reasoning: standard
- **Agent 3 — Workstream C: test_round_close.py, round_close.py** — IMPL-4, IMPL-5, IMPL-6 — files: `tests/test_round_close.py`, `tools/round_close.py` — complexity: M — reasoning: standard
- **Agent 5 — Workstream E: node_runtime.py, test_design_prototype_implementation_spec_contract.py, test_design_prototype_product_contract.py and 10 more** — IMPL-7 — files: `tests/node_runtime.py`, `tests/test_design_prototype_implementation_spec_contract.py`, `tests/test_design_prototype_product_contract.py`, `tests/test_design_prototype_scaffold_contract.py`, `tests/test_design_prototype_stakeholder_loop.py`, `tests/test_lifecycle_gate_dispatch.py`, `tests/test_node_runtime_contract.py`, `tests/test_npm_audit_workflow_contract.py`, `tests/test_probe_runner.py`, `tests/test_prototype_delivery_handoff_contract.py`, `tests/test_prototype_refresh_workflow_contract.py`, `tools/gate_depth.py`, `tools/lifecycle_gate_dispatch.py` — complexity: M — reasoning: standard
- **Agent 6 — Workstream F: context-budget.json, families.json, routing-briefs.json and 2 more** — IMPL-8 — files: `tests/fixtures/skill-behaviour/context-budget.json`, `tests/fixtures/skill-behaviour/families.json`, `tests/fixtures/skill-behaviour/routing-briefs.json`, `tests/test_context_budget_rerecord.py`, `tests/test_skill_behaviour.py` — complexity: M — reasoning: standard
- **Agent 7 — Workstream G: prototype-implementation-package.md** — IMPL-9 — files: `references/prototype-implementation-package.md` — complexity: M — reasoning: standard
- **Agent 8 — Workstream H: dependabot.yml, tests.yml** — IMPL-10 — files: `.github/dependabot.yml`, `.github/workflows/tests.yml` — complexity: M — reasoning: standard
- **Agent 9 — Workstream I: SKILL.md, test_outcome_review_achieved_contract.py** — IMPL-11 — files: `outcome-review/SKILL.md`, `tests/test_outcome_review_achieved_contract.py` — complexity: M — reasoning: standard
- **Agent 10 — Workstream J: shared-ai-memory-roi-20260830-1509.md** — IMPL-12 — files: `docs/specs/shared-ai-memory-roi-20260830-1509.md` — complexity: M — reasoning: standard
- **Agent 11 — Workstream K: round_evidence.py, runtime-execution.md, start-impl/SKILL.md and 1 more** — IMPL-13 — files: `references/runtime-execution.md`, `start-impl/SKILL.md`, `tests/test_runtime_execution_contract.py`, `tools/round_evidence.py` — complexity: M — reasoning: standard

### Guide execution wave 2 (parallel; after wave 1)
- Relation forced by: a card's edit moves a value recorded elsewhere — wave 1's `OP-04` re-derives `TARGET_BYTES` in `tools/skill_payload_budget.py`, and every wave-2 card that adds text to `start-impl/SKILL.md` or `impl-guide/SKILL.md` is measured against it
- **Agent 1 — Workstream A: SKILL.md, SKILL.md, review-lifecycle.md and 8 more** — IMPL-14, IMPL-15, IMPL-16, IMPL-17, IMPL-18, IMPL-19, IMPL-20, IMPL-21, IMPL-22 — requires: Workstream B, Workstream C, Workstream E, Workstream F, Workstream G, Workstream H, Workstream I, Workstream J, Workstream K — files: `impl-guide/SKILL.md`, `operator-brief/SKILL.md`, `references/review-lifecycle.md`, `references/runtime-execution.md`, `start-impl/SKILL.md`, `tests/test_falsifiable_card_contract.py`, `tests/test_lightweight_contract.py`, `tests/test_runtime_execution_contract.py`, `tests/test_wave_driver.py`, `tools/wave_driver.py` — complexity: L — reasoning: high
- **Agent 4 — Workstream D: test_finding_guard.py, test_report_content_contract.py** — IMPL-23, IMPL-24 — requires: Workstream B, Workstream C, Workstream E, Workstream F, Workstream G, Workstream H, Workstream I, Workstream J, Workstream K — files: `tests/test_finding_guard.py`, `tests/test_report_content_contract.py` — complexity: M — reasoning: standard

### Integration (after the last wave) — the integration writer
- Re-record the context budget (`python3 tools/context_budget_rerecord.py apply`, then `check`) **before** the verdict run, not after (`F-46`), run `./install.sh`, reclaim the round's own harness worktrees, take the whole-tree verdict once at the round's result commit and diff its record-set block against round 12's, retain this round's generated inputs under `docs/cycle-state/evidence/round-13/`, and write the implementation report from the wave facts with `python3 tools/round_close.py report`.

| Guide execution wave | Agents | Cards | Complexity | Reasoning | Start profile | Dependencies | Target repository | Fast lane | Wave lane | Full lane |
|-------|--------|-------|------------|-----------|---------------|---------------|--------------------|-----------|-----------|-----------|
| 1 | 9 | 13 | M | standard | default | none | `/Users/botmateusz/workspaces/claude/claude-skills` | `full — references/gate-depth.md admits no gate point below full` | `full — references/gate-depth.md admits no gate point below full` | `python3 tools/concurrent_test_run.py` |
| 2 | 2 | 11 | L | high, standard | default | wave 1 | `/Users/botmateusz/workspaces/claude/claude-skills` | `full — references/gate-depth.md admits no gate point below full` | `full — references/gate-depth.md admits no gate point below full` | `python3 tools/concurrent_test_run.py` |

The three lane cells are the target repository's own declaration, read rather than invented: `references/gate-depth.md` admits no gate point below `full` for this repository, so both shallower lanes record `full` with that reason, and the full lane is the published runner.

## Handoff
- Source: `docs/audits/operator-findings-20260907-1003-round-13-package.md`, `docs/impl-guides/operator-findings-20260906-1952-round-12-package-impl-guide-20260906-2147-verify-report-20260907-0845.md`
- Scope: `docs/audits/operator-findings-20260907-1003-round-13-package.md#OP-01`, `docs/audits/operator-findings-20260907-1003-round-13-package.md#OP-02`, `docs/audits/operator-findings-20260907-1003-round-13-package.md#OP-04`, `docs/audits/operator-findings-20260907-1003-round-13-package.md#OP-20`, `docs/impl-guides/operator-findings-20260906-1952-round-12-package-impl-guide-20260906-2147-verify-report-20260907-0845.md#IV-01`, `docs/impl-guides/operator-findings-20260906-1952-round-12-package-impl-guide-20260906-2147-verify-report-20260907-0845.md#IV-03`, `docs/audits/operator-findings-20260907-1003-round-13-package.md#OP-03`, `docs/audits/operator-findings-20260907-1003-round-13-package.md#OP-05`, `docs/audits/operator-findings-20260907-1003-round-13-package.md#OP-06`, `docs/audits/operator-findings-20260907-1003-round-13-package.md#OP-07`, `docs/audits/operator-findings-20260907-1003-round-13-package.md#OP-13`, `docs/audits/operator-findings-20260907-1003-round-13-package.md#OP-16`, `docs/audits/operator-findings-20260907-1003-round-13-package.md#OP-18`, `docs/audits/operator-findings-20260907-1003-round-13-package.md#OP-08`, `docs/audits/operator-findings-20260907-1003-round-13-package.md#OP-09`, `docs/audits/operator-findings-20260907-1003-round-13-package.md#OP-10`, `docs/audits/operator-findings-20260907-1003-round-13-package.md#OP-11`, `docs/audits/operator-findings-20260907-1003-round-13-package.md#OP-12`, `docs/audits/operator-findings-20260907-1003-round-13-package.md#OP-15`, `docs/audits/operator-findings-20260907-1003-round-13-package.md#OP-17`, `docs/audits/operator-findings-20260907-1003-round-13-package.md#OP-19`, `docs/impl-guides/operator-findings-20260906-1952-round-12-package-impl-guide-20260906-2147-verify-report-20260907-0845.md#IV-04`, `docs/audits/operator-findings-20260907-1003-round-13-package.md#OP-14`, `docs/impl-guides/operator-findings-20260906-1952-round-12-package-impl-guide-20260906-2147-verify-report-20260907-0845.md#IV-02`
- State: `planned`
- Evidence: `a21f6871a96fad5939a01d676dd793f9e0963b28`; every reading above executed at that commit, none refused
- Next: `/start-impl docs/impl-guides/operator-findings-20260907-1003-round-13-package-impl-guide-20260907-1127.md`
