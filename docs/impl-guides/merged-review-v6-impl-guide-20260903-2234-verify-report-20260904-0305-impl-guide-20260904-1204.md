*plumbrule v12.0.1*

# Implementation guide — six of nine merged-review-v6 IV findings, re-measured before they were carded

**Toolkit version:** 12.0.1
**Source:** `docs/impl-guides/merged-review-v6-impl-guide-20260903-2234-verify-report-20260904-0305.md`
**Generated:** 2026-09-04 12:04:31 CEST
**Severity filter:** medium
**Start profile:** default
**Target:** /Users/botmateusz/workspaces/claude/claude-skills
**Base commit:** `c838fe002e0f0d70d65e359660fc079684f1cfef`

## What this guide carries

Six cards over the nine `IV-nn` rows of one verification report. The `medium` filter excludes
nothing — two rows are `❌ crit.` and seven are `⚠️ med.`, so every row clears it. Three rows
therefore reach this guide and get **no card here**, each for a stated reason, and every one of them
stays open in its source report:

| Row | Disposition here | Why |
|---|---|---|
| `IV-01` | **no card — operator gate** | its only two repairs are a recorded exception and a moved rule commit, both of which are the reserved-red decision `D1a` |
| `IV-02` | **no card — operator gate** | same class, `D1b`; and its second half was refused by the tree's own design after the finding was written |
| `IV-05` | **no card — same-guide repair** | the source itself says "Repair stays on this guide as `#IMPL-2`", the one `partial` card of the v6 guide |
| `IV-03`, `IV-04`, `IV-06`, `IV-07`, `IV-08`, `IV-09` | `IMPL-2`, `IMPL-3`, `IMPL-1`, `IMPL-4`, `IMPL-5`, `IMPL-6` | re-measured open at this base |

### Every finding was re-measured at this base before it was carded

Hours of delivery landed between the verification (`cbc3dec`, 2026-09-04 03:05) and this base
(`c838fe0`, 2026-09-04 12:04) — thirty-one commits, including a whole nine-card round on the staged
gate's scope. A finding that is closed and still carded wastes an agent, so every one of the nine
`Read how` cells was re-run verbatim at this base before any card was written. **None of the nine
closed.** Two moved, and both moved the wrong way:

| Row | Value at emission | Re-measured at this base | Verdict |
|---|---|---|---|
| `IV-01` | `module_exit=1`, `8` FAIL lines, `Ran 258 tests` | `module_exit=1`, **12** FAIL lines, `Ran 263 tests in 348.219s`, `FAILED (failures=12)` | open, **worsened** |
| `IV-02` | `15` | `15` | open, unchanged |
| `IV-03` | `survives_rename: True` | `survives_rename: True` | open, unchanged |
| `IV-04` | `mutated_exit=0` | `mutated_exit=0`, `Ran 12 tests`, `OK` | open, unchanged |
| `IV-05` | `5` call sites, v6 reading returns `9` | `5` call sites (`grep -c` reads `6`, one of them the `def`), `14` guide paths, `9` defects | open, unchanged |
| `IV-06` | `child_inherits_selector: True` | `child_inherits_selector: True` | open, unchanged |
| `IV-07` | `offset 32543 line 461` vs `recovery_block_line [604]` | `offset 32543 line 461` vs `recovery_block_line [604]` | open, unchanged |
| `IV-08` | `transcripts carrying a canonical receipt object: 0` | `0` | open, unchanged |
| `IV-09` | all seven terms `0`, `named: 0` | all seven terms `0`, `named: 0` | open, unchanged |

The `IV-01` reading was taken at `5452316f6af5172ec6930ac60cf50243cb2383f8`, the parent of this
base; `c838fe0` adds one merge projection under `docs/audits/` and no code. Every other reading was
taken at `c838fe0` or at `5452316`, and each is recorded on its own card.

`IV-01`'s worsening is the fact this guide is least able to act on and most needs to state: the two
reports the round committed contributed 8 failures, and the two reports committed **since** — the
`…-1818-impl-report-20260904-0424.md` and this very verification report — contributed 4 more. The
count rises once per report until the boundary moves, and moving it is `D1a`.

### `IV-07` is the one row whose own reading can never change

`IV-07` measures which occurrence of a word a recipe recorded inside a committed, immutable
verification report mutates. That text cannot be edited, so `offset 32543 line 461` is a permanent
reading and no card can move it. What a card *can* do is supply the thing whose absence made the
recipe pass for the wrong reason — a **negative control**, executed, showing the guard's assertion
is not satisfiable by the occurrence the recipe actually hit. `IMPL-4` is that, and nothing else:
the guard `IV-23` was about is already anchored and probe-verified (`#IMPL-21`, probe `P06`), and
the *class* is already refused prospectively by `c3667171f6724bea1cc8404543077eff85aba766`, whose
`proxy_declaration_defect` I ran against `IV-23`'s own cell at this base and which returns
`reaches its observable through a proxy without declaring it as 'proxy: {what it matches};
negative control: {named input} → {result}'`. The rule never sweeps the committed corpus, by its
author's stated decision, so it reaches that row not at all. The instance is what is left.

## The two operator gates this guide does not step around

`docs/audits/`-side lineage exists for both, and both are recorded as decisions waiting for the
operator. Neither is carded, and no card below widens a baseline for either module, creates one, or
depends on either being green.

**`IV-01` — `tests.test_report_content_contract`, 12 failures at this base.** Its two recommended
repairs are "record an exception for each class" and "scope each corpus rule at this report's
adding commit". Both are the same move: shift the rule boundary past artifacts that are immutable
and non-compliant. That is precisely the decision reserved as `D1a`, whose third option — run the
corpus rules in the staged gate restricted to the staged subject — already landed at
`4796eebabaff2905514bee9297adf986d84c6d56` and is what stops the *next* report shipping this way.
It does not clear the twelve that already shipped.

**`IV-02` — `tests.test_gate_reader_scope_contract`, 15 defects.** Its first recommendation is a
per-guide ceiling for the immutable v6 guide, which is a baseline: reserved as `D1b`. Its second —
"add `tests.test_gate_reader_scope_contract` to the `guide-goal-plan` staged role set" — was
**refused by the tree itself after the finding was written**. The module's own docstring now states
the refusal and its reason: "Deliberately absent from `tools/lifecycle_gate_dispatch.py`'s
`GATE_COMMANDS`: this module is not a gate reader, so `derive_staged_gate_plan` can never select it
and reddening it blocks no staged role — which is what lets the round that repairs it commit its
own guide, implementation report and verification report." Carding it would revert a reasoned
decision to unblock the round that repairs it. Both halves are the operator's.

**This guide is itself measured by that red module.** `tracked_guides_added_after` sweeps every
guide added after `cc38e98`, so this file joins the subject the moment it is committed. `IMPL-4`
scopes `tests/test_runtime_execution_contract.py`, a `markdown-runtime-reader` blocking the
`documentation`, `guide-goal-plan`, `implementation` and `verification` staged roles, and therefore
carries the `**Gate reader:**` field the coupling requires. Live check at this base:
`gate_reader_scope_defects` over this guide returns `[]`, so the count stays 15 and this guide adds
nothing to it.

## Subject cycle count — `impl-guide` Step 1.7, before any card was written

Four of the six cards (`IMPL-2`, `IMPL-3`, `IMPL-4`, and the negative-control half of `IMPL-5`)
share one subject: **assertions in this repository that pass without checking what they were
written to check.** It has consumed two prior cycles:

1. `docs/impl-guides/merged-review-v5-impl-guide-20260901-1818-verify-report-20260903-2044.md#IV-23`
   → `#IMPL-21` of the v6 guide at `5f8e597`, which re-anchored
   `test_isolated_workspace_carries_the_agent_facing_recovery_block` to the recovery block's own
   sentence. It changed real executable code — a test module, not a report. What it emitted about
   the subject afterwards: three fresh findings, `IV-03`, `IV-04` and `IV-07`, which are three of
   the four cards here.
2. `docs/audits/operator-findings-20260904-0559-guards-that-look-alive.md#OP-01`..`#OP-03` →
   `c60e610` and `c366717`, which added the fourth wave relation and the proxy-declaration rule with
   its mandatory negative control. It changed real executable code. What it emitted about the
   subject afterwards: **nothing yet** — that round has no verification report at this base, so its
   emission set is empty rather than fresh.

None of the three arms fires. Arm 1 needs three or more prior cycles and there are two. Arm 2 needs
two prior cycles that **each** emitted a fresh finding, and cycle 2 emitted none. Arm 3 needs two
consecutive cycles that changed only this lineage's own reports, guides and ledger, and both cycles
changed test and reference code that no report of this lineage produces. The accumulated cost is
two delivery rounds, and the direction is convergent rather than circular: cycle 1 fixed one
instance, cycle 2 built the rule that refuses the class prospectively, and this round supplies the
three instances the prospective rule cannot reach because they were committed before it.

The remaining two cards have their own subjects, each with one prior cycle: `IV-06`'s selector
inheritance was flagged as prose by wave 2's worker of the v6 round and deliberately not fixed
(one cycle); `IV-08`'s receipt obligation was created by `#IMPL-6` of that same round and produced
zero receipts in it (one cycle). Neither is near a gate.

## No card in this guide makes a wall-clock claim

`tests.test_report_content_contract` alone took `348.219s` at this base against the `193.641s` the
verification recorded for a smaller test count on the same host, with no relevant code change
between them. Wall clock here is contention. Every Definition of Done below is written against
deterministic readings — exit codes, counts, and mutation-reddens-a-named-test — and the one card
that records seconds records them as a contention-dominated observation, never as a threshold.

## New Patterns This Guide Introduces

| Pattern | Created by | Location | Used by |
|---------|-----------|----------|---------|
| A recorded per-wave gate exit status that a reader refuses when absent, the way a missing worker record is refused | IMPL-5 | `references/worker-execution-protocol.md`, `start-impl/SKILL.md`, `tests/test_worker_terminal_record.py` | every future `/start-impl` round record |
| An executed negative control beside an anchored assertion — the input the assertion must **not** accept, asserted in the same module | IMPL-4 | `tests/test_runtime_execution_contract.py` | IMPL-2, IMPL-3 follow the same shape on their own assertions |

**Note:** `IMPL-4` is the worked instance of the negative-control shape; `IMPL-2` and `IMPL-3` apply
it to their own assertions and are file-disjoint from it, so all three run in wave 1.

---

### IMPL-1: The concurrent runner must not inherit a gate-scope selector into the whole-tree run

**Source:** `docs/impl-guides/merged-review-v6-impl-guide-20260903-2234-verify-report-20260904-0305.md#IV-06`
**Severity/Priority:** ⚠️ med.
**Workstream:** A — Whole-tree gate integrity
**Wave:** 1
**Reasoning tier:** standard
**Test baseline:** most recent whole-tree reading available is `Ran 2506 tests in 333.4s across 51 modules (2 failed)` — `python3 tools/concurrent_test_run.py` with Node 22 on `PATH`, recorded by the orchestrating session at `8528e24c9442c741b95e441cfbc0e20930bab222`. It was **not** re-measured at this base and is stale by nine landed cards and one module (`tests/` now holds 52 `test_*.py` modules against the 51 that reading names); wave 4 re-measures it. Two modules are red at this base for reasons no card here touches: `tests.test_report_content_contract` (12 failures, `IV-01`, reserved `D1a`) and `tests.test_gate_reader_scope_contract` (15 defects, `IV-02`, reserved `D1b`).

#### Context

`tools/concurrent_test_run.py:125-128` is the published Python gate's entry point, and its
`child_environment` returns `{**os.environ, "COVERAGE_FILE": …}`. `LIFECYCLE_GATE_SCOPE` is defined
by `tools/lifecycle_gate_dispatch.py` and read by `tests/gate_scope.py`'s `load_tests` factory,
which every one of the seven reader modules now installs, to select which declared class of test
runs. An operator who exported that variable in their shell would silently narrow the whole-tree
run — the one gate whose whole purpose is that it never narrows — and the runner would still print
a green summary over a smaller set, with every coverage floor read from a smaller dataset.

Latent, not live: nothing in the toolkit exports it today and the dispatcher sets it per child. The
blast radius grew since the finding was written — at emission one module read the selector, and at
this base seven do, because `#IMPL-1`..`#IMPL-8` of the gate-readers round shipped the shared
mechanism. The v6 round's wave-2 worker flagged this and deliberately left it, correctly, because
the file was outside that card's declared set.

#### Reading at guide time

`Read how` (copied verbatim from `#IV-06`, run from the repository root):

`python3 -c "import os,sys,pathlib;sys.path.insert(0,'.');os.environ['LIFECYCLE_GATE_SCOPE']='staged-artifact';import importlib;m=importlib.import_module('tools.concurrent_test_run');print('child_inherits_selector:', 'LIFECYCLE_GATE_SCOPE' in m.child_environment(pathlib.Path('.'),'tests.test_report_content_contract'))"`

`Value at emission`: `child_inherits_selector: True`.
Re-run verbatim at this base by the planner: `child_inherits_selector: True` — unchanged.

#### What to do

1. In `child_environment`, remove `LIFECYCLE_GATE_SCOPE` from the copied environment before the
   `COVERAGE_FILE` override is applied. Build the dict explicitly rather than returning a `{**…}`
   expression, so the removal is a statement a reader can see and a reviewer can delete to redden
   the test.
2. Say in the code, in one sentence, *why* it is removed: the whole-tree run is the one selection
   that must never be narrowed by ambient state, and this variable narrows by design when the
   dispatcher sets it per child.
3. Derive the name from `tools/lifecycle_gate_dispatch.py` rather than retyping the literal if the
   dispatcher already exposes it as a module-level constant; if it does not, retype it and say so
   in a comment, rather than inventing an export the dispatcher does not have.
4. Add the test to `tests/test_concurrent_test_run.py`: set the variable in the parent environment
   and assert the child's environment does not carry it, and assert in the same test that
   `COVERAGE_FILE` **is** carried, so a mutation that empties the whole dict cannot pass as this
   fix.

#### Scope

- Files: `tools/concurrent_test_run.py`, `tests/test_concurrent_test_run.py`
- New files: none
- Dependencies: none

#### Definition of Done

- [ ] With `LIFECYCLE_GATE_SCOPE` exported in the parent environment, the `#IV-06` reading above
      prints `child_inherits_selector: False`, and the exact command and its output are recorded in
      the implementation report.
- [ ] Deleting the removal line reddens a named test in `tests.test_concurrent_test_run`, shown by
      applying the deletion and recording which test names appear in the failure output.
- [ ] The same test proves the child still receives its own `COVERAGE_FILE` shard path, so an
      over-broad "return an empty environment" fix fails it.
- [ ] `python3 -m coverage report --include='tools/*' --fail-under=83` exits 0 on the combined
      dataset, with the exit code asserted in the same command that produces it.
- [ ] No baseline is created or widened for `tests/test_report_content_contract.py` or
      `tests/test_gate_reader_scope_contract.py`, and neither file is edited.
- [ ] Existing tests pass; new tests cover the change; Ruff, mypy and the lossless guard are green.

#### Edge cases

- An environment that never had the variable set is returned unchanged apart from `COVERAGE_FILE`;
  removing an absent key raises nothing.
- A parent that sets the variable to the empty string is treated identically to one that sets it to
  `staged-artifact`: the key is absent from the child either way, because an empty value is still a
  value the reader would parse.
- `COVERAGE_FILE` is still the module's own shard path after the removal, so a lost shard is still
  reported by module name rather than as a lowered floor.

#### Test scenarios

- **Unit:** with `LIFECYCLE_GATE_SCOPE=staged-artifact` set in `os.environ`,
  `child_environment(root, module)` returns a mapping in which that key is absent and
  `COVERAGE_FILE` equals `shard_file(root, module)`; a build that copies `os.environ` wholesale
  fails on the first assertion and a build that returns `{}` fails on the second.
- **Integration:** the whole-tree entry point run with the variable exported selects the same module
  set and the same per-module test counts as a run without it — measured on one module rather than
  the whole tree, so the assertion is deterministic and cheap.

#### Dependencies

- Blocked by: none
- Blocks: nothing

---

### IMPL-2: The shipped-invocation assertion must not be satisfiable by a prefix of the flag it names

**Source:** `docs/impl-guides/merged-review-v6-impl-guide-20260903-2234-verify-report-20260904-0305.md#IV-03`
**Severity/Priority:** ⚠️ med.
**Workstream:** B — Wave-gate documentation reader
**Wave:** 1
**Reasoning tier:** economy
**Test baseline:** most recent whole-tree reading available is `Ran 2506 tests in 333.4s across 51 modules (2 failed)` — `python3 tools/concurrent_test_run.py` with Node 22 on `PATH`, recorded by the orchestrating session at `8528e24c9442c741b95e441cfbc0e20930bab222`, not re-measured at this base; wave 4 re-measures it. `tests.test_worker_terminal_record` itself was `20 tests OK` at `cbc3dec`.

#### Context

`tests/test_worker_terminal_record.py`, in `WaveGateIsDocumentedTests.test_step_six_names_the_shipped_invocation`, asserts
`"tools/worker_terminal_record.py --manifest" in collapsed`. `--manifest` is a proper prefix of
`--manifest-path`, so renaming the shipped flag in `start-impl/SKILL.md` leaves the assertion green
while the documented invocation no longer matches the CLI. The sibling loop in the same test already
checks the other four flags one by one and would catch a rename of any of them; only the first flag,
spliced into the executable-path string, is unguarded.

This is the same substring class `#IMPL-21` of the v6 round was written to remove, applied to a flag
name instead of a number, and it is one of three instances committed before
`c3667171f6724bea1cc8404543077eff85aba766` made a proxy reading declare itself.

#### Reading at guide time

`Read how` (copied verbatim from `#IV-03`, run from the repository root):

`python3 -c "import pathlib;t=pathlib.Path('start-impl/SKILL.md').read_text(encoding='utf-8');m=t.replace('tools/worker_terminal_record.py --manifest <ownership manifest>','tools/worker_terminal_record.py --manifest-path <ownership manifest>');print('survives_rename:', 'tools/worker_terminal_record.py --manifest' in ' '.join(m.split()))"`

`Value at emission`: `survives_rename: True`.
Re-run verbatim at this base by the planner: `survives_rename: True` — unchanged.

#### What to do

1. Anchor the first assertion to the flag as a whole token rather than as a prefix. Two shapes are
   acceptable and the card does not choose between them: assert the collapsed text contains
   `tools/worker_terminal_record.py --manifest <`, or fold `--manifest` into the flag loop the test
   already runs and assert the executable path separately.
2. Add the mutated form as a negative case in the same test class — construct the renamed text the
   way the finding's reading does, and assert the check the test performs is **not** satisfied by
   it. Without this the repair is unfalsifiable in exactly the way the original was.
3. Do not weaken the other four flag assertions, and do not change `start-impl/SKILL.md`; this card
   owns the reader, not the text it reads.

#### Scope

- Files: `tests/test_worker_terminal_record.py`
- New files: none
- Dependencies: none

#### Definition of Done

- [ ] The `#IV-03` reading above, re-run unchanged, is no longer the thing that decides the outcome:
      the module's own new negative case fails when the flag is renamed. Record the reading's output
      and the failing test name side by side in the implementation report.
- [ ] Applying the rename to `start-impl/SKILL.md` and running
      `python3 -m unittest tests.test_worker_terminal_record` exits non-zero and names
      `test_step_six_names_the_shipped_invocation` (or its successor) in the failure output; the
      file is restored with `git checkout --` afterwards.
- [ ] The four existing flag assertions still exist and still fail individually when their flag is
      renamed, shown for at least one of them.
- [ ] `python3 -m unittest tests.test_worker_terminal_record` exits 0 on the unmutated tree.
- [ ] No baseline is created or widened for `tests/test_report_content_contract.py` or
      `tests/test_gate_reader_scope_contract.py`, and neither file is edited.
- [ ] Existing tests pass; Ruff, mypy and the lossless guard are green.

#### Edge cases

- A future flag whose name is a prefix of another flag in the same invocation fails the new
  whole-token check rather than passing it, because the check anchors on the token boundary and not
  on the substring.
- Collapsing whitespace still normalizes a soft-wrapped invocation into one line, so a wrapped
  `start-impl/SKILL.md` still satisfies the assertion; a test that only matched the raw text would
  redden on reflow and this one must not.
- The assertion continues to fail when the executable path itself is renamed, not only when a flag
  is, so splitting path from flags does not lose the path check.

#### Test scenarios

- **Unit:** given the shipped text with `--manifest` renamed to `--manifest-path`, the predicate the
  test evaluates returns false; given the shipped text unchanged, it returns true. A prefix-based
  predicate returns true in both cases and fails this scenario.
- **Integration:** `python3 -m unittest tests.test_worker_terminal_record` run against a working tree
  whose `start-impl/SKILL.md` carries the renamed flag exits non-zero and names the assertion; run
  against the unmutated tree it exits 0.

#### Dependencies

- Blocked by: none
- Blocks: IMPL-5

---

### IMPL-3: The outcome-review reading block's own tagless output must be asserted, not only compiled

**Source:** `docs/impl-guides/merged-review-v6-impl-guide-20260903-2234-verify-report-20260904-0305.md#IV-04`
**Severity/Priority:** ⚠️ med.
**Workstream:** C — Outcome-review shipped recipe
**Wave:** 1
**Reasoning tier:** standard
**Test baseline:** most recent whole-tree reading available is `Ran 2506 tests in 333.4s across 51 modules (2 failed)` — `python3 tools/concurrent_test_run.py` with Node 22 on `PATH`, recorded by the orchestrating session at `8528e24c9442c741b95e441cfbc0e20930bab222`, not re-measured at this base; wave 4 re-measures it. `tests.test_outcome_review_achieved_contract` itself was `Ran 12 tests`, `OK` at this base.

#### Context

`outcome-review/SKILL.md` `### Step 6` ships a runnable Python block an operator pastes to count
concurrent-pair collisions in a round. `tests/test_outcome_review_achieved_contract.py` guards it
twice over, and neither guard sees its output. The `unmeasurable` guarantee is bound to the **prose**
sentence `TAGLESS_BRANCH` matches (line 124), while the block itself is reached through
`READING_BLOCK` (line 129), `compile()`d for syntax, and fragment-checked for `git`, `log`,
`### Guide execution wave` and `- **Agent ` — none of which is the block's output literal. The
module's own `round_completion_reading` helper is a separate Python re-implementation of the same
logic, so its assertions about `"0 collisions"` and `"1 collisions"` say nothing about the shipped
text.

Rewriting the block's `print("unmeasurable - no per-wave agent card tags")` to
`print("0 collisions")` — the exact defect `#IMPL-3` of the v6 guide exists to catch — leaves all 12
tests green. An operator running the shipped recipe would then read `0 collisions` where nothing was
measured, and conclude a round had no ownership collisions when the round had no tags to measure.

#### Reading at guide time

`Read how` (copied verbatim from `#IV-04`, run from the repository root):

`python3 -c "import pathlib;p=pathlib.Path('outcome-review/SKILL.md');t=p.read_text(encoding='utf-8');p.write_text(t.replace(chr(39)+'unmeasurable - no per-wave agent card tags'+chr(39), chr(39)+'0 collisions'+chr(39)), encoding='utf-8')" && python3 -m unittest tests.test_outcome_review_achieved_contract > /tmp/iv04.log 2>&1; echo mutated_exit=$?; git checkout -- outcome-review/SKILL.md`

`Value at emission`: `mutated_exit=0` — the module stays green with the shipped recipe rewritten to
print a measurement it did not take.
Re-run verbatim at this base by the planner: `mutated_exit=0`, `Ran 12 tests in 0.051s`, `OK`, and
`git status --short` clean after the restore — unchanged.

#### What to do

1. Assert the block's own tagless output literal where the block is read, not only where the prose
   is. The same string must be checked in both places: extend the fragment tuple in
   `test_the_skill_carries_an_executable_reading_not_only_the_phrase` with the exact output literal,
   or — the stronger route the finding also offers — execute the block's tagless branch against a
   fixture round record and assert what it prints.
2. Whichever route you take, add the negative control: apply the finding's own substitution to the
   skill text in-process and assert the check you added rejects it. A fragment membership test that
   is not shown to reject the mutated text is the same defect one level up.
3. Keep the existing prose assertion. The point of the finding is that the string must be checked in
   **both** places; replacing one with the other leaves the same hole facing the other way.
4. Do not edit `outcome-review/SKILL.md`. If the two places disagree on the literal today, that is a
   finding to report, not a text edit to make from this card.

#### Scope

- Files: `tests/test_outcome_review_achieved_contract.py`
- New files: none
- Dependencies: none

#### Definition of Done

- [ ] The `#IV-04` reading above, re-run unchanged, prints a non-zero `mutated_exit`, and the failure
      output names the assertion that caught it. Both are recorded in the implementation report, and
      `outcome-review/SKILL.md` is restored afterwards with `git status --short` shown clean.
- [ ] The prose assertion bound to `TAGLESS_BRANCH` still exists and still reddens when the prose
      sentence alone is changed, shown by applying that mutation separately.
- [ ] Deleting the new assertion returns `mutated_exit` to `0`, shown by applying the deletion — so
      the new assertion, not an incidental one, is what closes the finding.
- [ ] `python3 -m unittest tests.test_outcome_review_achieved_contract` exits 0 on the unmutated
      tree.
- [ ] No baseline is created or widened for `tests/test_report_content_contract.py` or
      `tests/test_gate_reader_scope_contract.py`, and neither file is edited.
- [ ] Existing tests pass; new tests cover the change; Ruff, mypy and the lossless guard are green.

#### Edge cases

- Changing the block's output to any string other than the recorded literal reddens, not only to
  `0 collisions`: the assertion is on the literal's presence, so every replacement fails it.
- The block remains `compile()`-checked, so a syntactically broken block still fails for its own
  reason rather than being masked by the new literal check.
- A whitespace-only reflow of the shipped block does not redden, because the literal is matched
  inside the extracted block text rather than against a fixed line.

#### Test scenarios

- **Unit:** the extracted `### Step 6` block text contains the exact tagless output literal; a block
  whose literal is replaced with `0 collisions` fails that assertion while still compiling.
- **Integration:** running the module against a working tree whose `outcome-review/SKILL.md` carries
  the substituted literal exits non-zero; against the unmutated tree it exits 0 with 12 or more
  tests.

#### Dependencies

- Blocked by: none
- Blocks: nothing

---

### IMPL-4: The recovery-block anchor needs the negative control its recorded recipe never had

**Source:** `docs/impl-guides/merged-review-v6-impl-guide-20260903-2234-verify-report-20260904-0305.md#IV-07`
**Severity/Priority:** ⚠️ med.
**Workstream:** D — Runtime recovery-block guard
**Wave:** 1
**Reasoning tier:** standard
**Gate reader:** `tests/test_runtime_execution_contract.py` — the `markdown-runtime-reader`, which blocks the `documentation`, `guide-goal-plan`, `implementation` and `verification` staged roles. Reddening it makes this guide, its implementation report and its verification report uncommittable, so the park route in `references/review-lifecycle.md` applies if it ever goes red inside this round.
**Test baseline:** most recent whole-tree reading available is `Ran 2506 tests in 333.4s across 51 modules (2 failed)` — `python3 tools/concurrent_test_run.py` with Node 22 on `PATH`, recorded by the orchestrating session at `8528e24c9442c741b95e441cfbc0e20930bab222`, not re-measured at this base; wave 4 re-measures it. `tests.test_runtime_execution_contract` itself was `204 tests OK` at `cbc3dec`.

#### Context

`#IV-23` of `docs/impl-guides/merged-review-v5-impl-guide-20260901-1818-verify-report-20260903-2044.md`
recorded its observable as a whole-file first-occurrence replace,
`t.replace('proceed','**halt**',1)`, over `references/runtime-execution.md`. The first lowercase
`proceed` in that file is at byte offset 32,543, **line 461** — a sentence in `## Step 2` about
single-tier launch calls — while the recovery block the finding is about is at line 604. The recipe
therefore mutates a sentence unrelated to the finding, and the non-zero status it returns comes from
an unrelated assertion. It does not fail loudly; it **passes for the wrong reason**, and a verifier
re-running it would conclude the guard works.

Two things are already true at this base and neither is what remains. The guard itself is fixed:
`#IMPL-21` of the v6 round anchored `test_isolated_workspace_carries_the_agent_facing_recovery_block`
to the sentence carrying `merge --ff-only`, and probe `P06` showed mutating
`report the new HEAD, and **proceed** —` reddens it. The class is refused prospectively:
`c3667171f6724bea1cc8404543077eff85aba766` requires a proxy reading to declare itself and name a
negative control, and running its `proxy_declaration_defect` against `#IV-23`'s own cell at this base
returns the defect. That rule never sweeps the committed corpus, by its author's stated decision, so
it reaches this row not at all.

What is missing is the half a negative control supplies: an executed demonstration that the anchored
assertion is **not** satisfiable by the occurrence the broken recipe actually hit. Nothing in the
tree asserts that, so the distinction between the two occurrences lives only in prose in an
immutable report.

#### Reading at guide time

`Read how` (copied verbatim from `#IV-07`, run from the repository root):

`python3 -c "import pathlib;t=pathlib.Path('references/runtime-execution.md').read_text(encoding='utf-8');i=t.find('proceed');print('offset',i,'line',t[:i].count(chr(10))+1);print('recovery_block_line',[n for n,l in enumerate(t.splitlines(),1) if 'report the new HEAD, and **proceed**' in l])"`

`Value at emission`: `offset 32543 line 461` against `recovery_block_line [604]` — the recipe
mutates a `## Step 2` sentence, not the recovery block the finding is about.
Re-run verbatim at this base by the planner: `offset 32543 line 461`, `recovery_block_line [604]` —
unchanged, and unchangeable: it reads a recipe recorded in a committed, immutable report.

#### What to do

1. Add one test to `tests/test_runtime_execution_contract.py`, beside
   `test_isolated_workspace_carries_the_agent_facing_recovery_block`, that evaluates the **same
   predicate that test uses** against two constructed texts, in process, with no subprocess and no
   file write:
   - the shipped text with the *first* lowercase `proceed` replaced — the occurrence
     `t.replace('proceed','**halt**',1)` actually hits — which the predicate must still accept;
   - the shipped text with `report the new HEAD, and **proceed** —` replaced, which the predicate
     must reject.
2. Factor the predicate out of the existing test if it is inline today, so both tests evaluate one
   expression rather than two copies that can drift. Do not weaken or restate the existing test's
   assertions while doing so.
3. Record, in the new test's docstring, the two line numbers this card measured (461 and 604) and
   that they came from the finding's own reading — so a future reader can re-derive the distinction
   without opening an immutable report.
4. Do not edit `references/runtime-execution.md`. This card owns the reader; the text it reads is
   already correct and probe-verified.

#### Scope

- Files: `tests/test_runtime_execution_contract.py`
- New files: none
- Dependencies: none

#### Definition of Done

- [ ] A named test in `tests.test_runtime_execution_contract` asserts both directions — the first
      occurrence's mutation is accepted, the recovery-block sentence's mutation is rejected — and its
      name is recorded in the implementation report.
- [ ] Deleting either assertion from that test reddens the module, shown by applying each deletion
      separately and recording which assertion failed.
- [ ] Re-anchoring the production assertion back to a whole-block `\bproceed\b` search reddens the
      new test, shown by applying that change and recording the failure; the change is reverted
      afterwards.
- [ ] `python3 -m unittest tests.test_runtime_execution_contract` exits 0 on the unmutated tree, and
      its test count is recorded.
- [ ] `gate_reader_scope_defects` over this guide still returns `[]`, so this card's declared
      `**Gate reader:**` field remains reconciled with its scope.
- [ ] No baseline is created or widened for `tests/test_report_content_contract.py` or
      `tests/test_gate_reader_scope_contract.py`, and neither file is edited.
- [ ] Existing tests pass; new tests cover the change; Ruff, mypy and the lossless guard are green.

#### Edge cases

- If a future edit makes `report the new HEAD, and **proceed** —` the file's first lowercase
  `proceed`, the two constructed texts become the same text and the new test reddens rather than
  silently asserting one thing twice.
- The new test constructs its texts in memory; it never writes `references/runtime-execution.md`, so
  a failure leaves no dirty worktree for the next card in the wave.
- The existing test's four `git` command assertions are untouched and still fail individually when
  their command is removed.

#### Test scenarios

- **Unit:** the recovery-block predicate evaluated on the text whose first lowercase `proceed` is
  replaced returns accept; evaluated on the text whose `report the new HEAD, and **proceed** —` is
  replaced it returns reject. A whole-block `\bproceed\b` predicate returns accept in both cases and
  fails the second assertion.
- **Integration:** with the production assertion reverted to the whole-block search and the module
  run end to end, the run exits non-zero and names the new test — proving the new test, not the old
  one, is what carries the discrimination.

#### Dependencies

- Blocked by: none
- Blocks: nothing

---

### IMPL-5: A wave with no recorded gate exit status is refused, the way a missing worker record is

**Source:** `docs/impl-guides/merged-review-v6-impl-guide-20260903-2234-verify-report-20260904-0305.md#IV-08`
**Severity/Priority:** ⚠️ med.
**Workstream:** B — Wave-gate documentation reader
**Wave:** 2
**Reasoning tier:** high
**Test baseline:** most recent whole-tree reading available is `Ran 2506 tests in 333.4s across 51 modules (2 failed)` — `python3 tools/concurrent_test_run.py` with Node 22 on `PATH`, recorded by the orchestrating session at `8528e24c9442c741b95e441cfbc0e20930bab222`, not re-measured at this base; wave 4 re-measures it.

#### Context

`#IMPL-6` of the v6 round shipped the wave gate: `start-impl/SKILL.md` step 6 carries the exact
`tools/worker_terminal_record.py` invocation, says it is its own command and never chained, and says
its exit status is the wave's own result. The round that shipped it then produced **zero** canonical
`worker-terminal-receipt-v1` receipts for any of its own workers. No wave section of the round record
carries the gate's exit status, and the reader's own sweep over preserved agent transcripts still
returns `0`.

The consequence was stated in that round and not repaired: per-wave ownership was checked by
file-set comparison and is disjoint in fact, while the "global changed set equals the validated union
of per-worker sets" equality has no end-of-round recomputation for that round. A round that ships an
enforcement and then walks past it leaves exactly the prose-only obligation the finding was raised
about.

The gap is structural rather than a lapse: `start-impl/SKILL.md`'s report `## Summary` template has a
`**Worker terminal receipts:**` field and an `**Ownership result:**` field, and nothing refuses a
report that leaves them empty or omits them per wave. A missing worker *record* is refused by the CLI
by name; a missing *status* in the round record is refused by nothing.

**A hard byte constraint this card must respect.** `start-impl/SKILL.md` is 36,298 B at this base
against `tools/skill_payload_budget.py`'s 37,000 B target — **702 B of headroom** — and an
unexempted over-target skill exits the tool non-zero. It is also the maximum of the `delivery`
context family at 170,362 B. Put the mechanism's prose in
`references/worker-execution-protocol.md` (23,479 B, not payload-budgeted) and keep the
`start-impl/SKILL.md` change to the template field and one sentence.

#### Reading at guide time

`Read how` (copied verbatim from `#IV-08`, run from the repository root):

`python3 -c "import pathlib;q=chr(34);root=pathlib.Path('/Users/botmateusz/.claude/projects/-Users-botmateusz-workspaces-claude-claude-skills');key=q+'schema'+q;want='worker-terminal-receipt-v1';n=sum(1 for f in root.rglob('agent-*.jsonl') if want in f.read_text(errors='ignore') and key in f.read_text(errors='ignore'));print('transcripts carrying a canonical receipt object:',n)"`

`Value at emission`: `transcripts carrying a canonical receipt object: 0`.
Re-run verbatim at this base by the planner: `transcripts carrying a canonical receipt object: 0` —
unchanged. This reading is over transcripts outside the repository and is therefore **not** an
admissible Definition-of-Done bullet for this card; the DoD below is written against readings inside
the tree.

#### What to do

1. Give the round record a **per-wave** gate result. In `start-impl/SKILL.md`, add one field to the
   report shape that records, for each guide execution wave, the wave-gate command's exit status —
   in the same shape the existing `**Worker terminal receipts:**` field uses, and with the same
   `blocked` escape naming an exact reason when the gate could not run. Keep the addition under the
   702 B headroom named above.
2. In `references/worker-execution-protocol.md`, state the refusal: a wave whose record carries no
   gate exit status is refused the way a missing worker record is refused, and a `blocked` reason is
   the only legal absence. Say what a reader must find and what it must reject, in the vocabulary
   the protocol already uses for the missing/duplicate/still-live/malformed record classes.
3. Add the reader to `tests/test_worker_terminal_record.py`, beside `WaveGateIsDocumentedTests`: it
   parses the report shape the skill publishes and refuses a wave section with no status, admits one
   with a status, and admits one whose absence carries an exact `blocked` reason. Write the reader
   over the published template, not over a hand-typed copy of it, so a template edit moves the
   reader's subject.
4. Do **not** add a rule to `tests/test_report_content_contract.py`. That module is red at this base
   over immutable artifacts and reserved as `D1a`; adding a corpus rule there would widen a subject
   the operator has not yet decided.
5. Re-record every value this card's own edits move, derived by running the readers that write them
   rather than by arithmetic on the diff:
   - `tests/fixtures/skill-behaviour/context-budget.json` — `families.delivery.measured_max_bytes`
     (170,362 at this base, and `start-impl` is the family maximum) and
     `mandated_delivery_round.mandatory_path_bytes` / `distinct_bytes` (613,650 / 305,297 at this
     base), read live with `invocation_bytes` and `invocation_files`;
   - `CLAUDE.md`'s `## Current state` context-ledger sentence, which publishes the delivery maximum
     and its ceiling and is reconciled against that fixture by
     `test_the_context_ledger_agrees_with_the_budget_fixture`. Change the delivery figure only;
     leave the `review` figure and both ceilings untouched.
6. The finding's second half — running the gate retroactively over the v6 round's preserved
   transcripts — is **not** in this card's Definition of Done. Those transcripts are outside the
   repository and the round record they would amend is immutable. If you run it, record the result
   in the implementation report as an observation, and say plainly that it closes nothing.

#### Scope

- Files: `references/worker-execution-protocol.md`, `start-impl/SKILL.md`,
  `tests/test_worker_terminal_record.py`, `tests/fixtures/skill-behaviour/context-budget.json`,
  `CLAUDE.md`
- New files: none
- Dependencies: none

#### Definition of Done

- [ ] `python3 -m unittest tests.test_worker_terminal_record` exits 0, and a named new test refuses a
      wave record carrying no gate exit status; removing the refusal turns that test green, shown by
      applying the removal.
- [ ] The reader admits a `blocked` absence carrying an exact reason and refuses a bare empty one,
      each with its own test.
- [ ] `python3 tools/skill_payload_budget.py` exits 0 and reports `start-impl` as `ok`, with its new
      byte count recorded; the exit code is asserted in the same command that produces it.
- [ ] `python3 -m unittest tests.test_skill_behaviour` exits 0 with `skipped=0`, and the live
      readings behind the re-recorded fixture values are shown:
      `python3 -c "import sys;sys.path.insert(0,'.');from tests.test_skill_behaviour import invocation_bytes;print(invocation_bytes('start-impl'))"`
      equals the new `families.delivery.measured_max_bytes`.
- [ ] `python3 -m unittest tests.test_version_consistency` exits 0, so the `CLAUDE.md` ledger
      sentence agrees with the fixture; moving the fixture figure without the ledger reddens
      `test_the_context_ledger_agrees_with_the_budget_fixture`, shown by applying that mutation.
- [ ] No family ceiling is moved, and the four ceilings this card does not touch are shown unchanged
      in the implementation report.
- [ ] No baseline is created or widened for `tests/test_report_content_contract.py` or
      `tests/test_gate_reader_scope_contract.py`, and neither file is edited.
- [ ] Existing tests pass; new tests cover the change; Ruff, mypy and the lossless guard are green.

#### Edge cases

- A round with one wave records one status; a round with four waves records four, and a report
  carrying three for four waves is refused rather than accepted as partially complete.
- A wave whose gate genuinely could not run — an unsupported host, a missing transcript set — is
  admitted only through the `blocked` form with an exact reason, so "we skipped it" and "it could
  not run here" are not the same record.
- A compound command's status is still not the gate's status: the protocol text says so today and
  the new refusal must not accidentally admit a chained invocation's exit code as the wave's.
- `start-impl/SKILL.md` stays at or under 37,000 B, so the payload budget exits 0 without a new
  exemption entry.

#### Test scenarios

- **Unit:** the reader, given a round record whose wave section carries no gate exit status, returns
  one refusal naming that wave; given the same record with a status it returns none; given the same
  record with a `blocked` reason it returns none, and with a bare empty `blocked` it returns one.
- **Integration:** `tests.test_skill_behaviour` and `tests.test_version_consistency` both exit 0
  after the fixture and ledger are re-recorded, and reverting either one alone reddens a named test
  in the other's module — proving the two records are bound rather than independently edited.

#### Dependencies

- Blocked by: IMPL-2
- Blocks: IMPL-6

---

### IMPL-6: `CLAUDE.md` must carry the round's architectural changes, each with the reader that binds it

**Source:** `docs/impl-guides/merged-review-v6-impl-guide-20260903-2234-verify-report-20260904-0305.md#IV-09`
**Severity/Priority:** ⚠️ med.
**Workstream:** E — Project memory
**Wave:** 3
**Reasoning tier:** high
**Test baseline:** most recent whole-tree reading available is `Ran 2506 tests in 333.4s across 51 modules (2 failed)` — `python3 tools/concurrent_test_run.py` with Node 22 on `PATH`, recorded by the orchestrating session at `8528e24c9442c741b95e441cfbc0e20930bab222`, not re-measured at this base; wave 4 re-measures it.

#### Context

`start-impl/SKILL.md` makes a `CLAUDE.md` update mandatory after every guide execution wave, covering
new architecture, shared mechanisms and conventions. The v6 round changed `CLAUDE.md` only where
three cards required it — the payload target, the context ledger, and the `PYTHONPATH` precondition —
and wrote **none** of its new mechanisms into it. The next fresh session therefore inherits a project
memory that does not know the report gate is class-split, that a delegated runtime's returned values
are a claim set, or that gate re-runs are bounded to once per artifact.

The mechanisms are already written down, in the round's own implementation report under
`## Architectural changes`: nine bullets covering the three wave relations, tier as a per-agent
property, the derived per-artifact/corpus/reader-control test classification, the delegated-execution
claim set, gate execution bounded once per artifact with the orchestrator's run as the verdict of
record, the whole-tree reading as a report precondition, one decisions/findings report of record per
round, the removal of the retention boundary, and `successor_ceiling_commit`. This card moves them
into project memory; it does not re-derive them.

**A constraint the finding names that does not apply, measured rather than assumed.** The finding
says to keep the addition inside "the mandatory-path context budget the same file publishes".
`CLAUDE.md` is on **no** skill's mandatory invocation path — derived at this base by running
`invocation_files` over every skill of every family — so no context-budget ceiling bounds it and
`tools/skill_payload_budget.py` measures only `*/SKILL.md`. Do not shorten the addition to satisfy a
budget that does not exist; do keep it dense, because a project memory nobody finishes reading is
the failure mode that matters here.

#### Reading at guide time

`Read how` (copied verbatim from `#IV-09`, run from the repository root):

`python3 -c "import pathlib;t=pathlib.Path('CLAUDE.md').read_text(encoding='utf-8').lower();terms=['gate_scope','staged-artifact','wave relation','delegated execution','claim set','verdict of record','worker-terminal-receipt'];print({w:t.count(w) for w in terms});print('named:',sum(1 for w in terms if t.count(w)))"`

`Value at emission`: `{'gate_scope': 0, 'staged-artifact': 0, 'wave relation': 0, 'delegated
execution': 0, 'claim set': 0, 'verdict of record': 0, 'worker-terminal-receipt': 0}` and `named: 0`.
Re-run verbatim at this base by the planner: identical — all seven terms `0`, `named: 0`.

**This reading is a term-count proxy and this card must not be judged only on it.** Seven `sed`
insertions of seven words would move it to `named: 7` while teaching a fresh session nothing. The DoD
below therefore pairs it with a content obligation — every mechanism names the reader that binds it —
and the negative control is stated in the edge cases.

#### What to do

1. Read `## Architectural changes` in
   `docs/impl-guides/merged-review-v6-impl-guide-20260903-2234-impl-report-20260904-0152.md` and add
   each mechanism to `CLAUDE.md`, choosing between `## Conventions` and `## Current state` by whether
   the mechanism is a rule an author must follow or a fact about where the tree stands.
2. Give every mechanism the **reader that binds it** — the exact module, function or fixture a future
   session can run to check the claim is still true. A sentence with no reader is the kind of memory
   entry this round is trying to stop producing.
3. Include the mechanisms this guide's own round adds where they are already true at your base:
   `IMPL-1`'s whole-tree selector isolation and `IMPL-5`'s per-wave gate status, if wave 2 landed
   them before you run. Do not write a mechanism that is not in the tree you can read.
4. Do **not** touch the `## Current state` context-ledger sentence, its two figures, or the two
   ceilings — `IMPL-5` owns those and reconciles them against the fixture. Do not touch the published
   gate block; it is byte-identical across `CLAUDE.md`, `AGENTS.md` and `README.md` and
   `test_every_documented_gate_block_copy_is_identical` reads all three.
5. Do not add a mechanism about the two reserved-red modules beyond what is already recorded as an
   open operator decision; their disposition is not settled and memory must not read as if it were.

#### Scope

- Files: `CLAUDE.md`
- New files: none
- Dependencies: none

#### Definition of Done

- [ ] The `#IV-09` reading above returns `named: 7` and every term's count is at least 1, with the
      full dict recorded in the implementation report.
- [ ] Every mechanism added names a reader — module, function or fixture path — and the
      implementation report lists them as a table of mechanism to reader, so a third party can run
      any row.
- [ ] `python3 -m unittest tests.test_version_consistency` exits 0: the gate block stays
      byte-identical across the three documents, the published payload target stays one figure from
      all four sources, and the context ledger still agrees with the budget fixture.
- [ ] `python3 -m unittest tests.test_lightweight_contract` exits 0, so the coverage `--include=`
      patterns and the documented gate remain identical across the three documents.
- [ ] `python3 references/finding_guard.py check --root . --base HEAD` exits 0, with the exit code
      asserted in the same command.
- [ ] No baseline is created or widened for `tests/test_report_content_contract.py` or
      `tests/test_gate_reader_scope_contract.py`, and neither file is edited.
- [ ] Existing tests pass; Ruff, mypy and the lossless guard are green.

#### Edge cases

- Deleting any one added mechanism drops the `#IV-09` reading below `named: 7`, so no single sentence
  carries two terms as a way of paying for both with one line.
- Adding the seven terms as a bare word list moves the reading to `named: 7` and still fails this
  card: the mechanism-to-reader table is empty, which is the negative control the reading itself
  cannot express.
- The three-document gate block and the four-source payload target keep exactly the figures they
  carry today; a diff touching either is a defect of this card, not an improvement.

#### Test scenarios

- **Unit:** `test_the_context_ledger_agrees_with_the_budget_fixture` still passes after this card's
  edit, proving the addition did not disturb the ledger sentence; changing the ledger figure alone
  reddens it.
- **Integration:** `tests.test_version_consistency` and `tests.test_lightweight_contract` both exit 0
  after the edit, and mutating the `CLAUDE.md` copy of the gate block alone reddens a named test in
  the first — proving the three-document identity is still enforced over the edited file.

#### Dependencies

- Blocked by: IMPL-5
- Blocks: nothing

---

## Execution plan

Resolve runtime and workspace mode per `references/runtime-execution.md`. Composition is by
file-disjointness and logic — declared ownership, the dependency graph, and the four relations Step
4 names — and never by reasoning tier. All four waves remain inside this guide's initial
`/start-impl` attempt and do not consume `delivery_round`; that attempt's fresh verify completes one
round, and a dirty exact repair starts the next. Each agent owns its listed files, and no agent line
carries a tier range.

Wave 1 carries agents of three different tiers side by side. That is an agent property and never a
wave boundary: the resolved launch call selects model and effort per agent, so no wave here is split
by tier and no mixed-bundle line is owed — every agent line below is single-tier.

The lane cells are fail-closed: this repository publishes its gate block in `CLAUDE.md` and declares
no `fast` or `wave` lane — `references/gate-depth.md` records that the seeded-defect recall
comparison was run once and no gate point earned a depth below `full` — so every row records the
full lane and the reason. A recorded command stays inert until `start-impl` receives the
per-invocation opt-in for project-supplied execution.

**Relation 4, derived by running the readers rather than read off the cards' prose.** For each card's
declared file set I ran `invocation_files` over every skill of every family at this base:

- `IMPL-1`, `IMPL-2`, `IMPL-3`, `IMPL-4`, `IMPL-6` — `moves no family maximum and no
  mandated_delivery_round member`. None of `tools/concurrent_test_run.py`,
  `tests/test_concurrent_test_run.py`, `tests/test_worker_terminal_record.py`,
  `tests/test_outcome_review_achieved_contract.py`, `tests/test_runtime_execution_contract.py` or
  `CLAUDE.md` is on any skill's mandatory invocation path, so none of them can move
  `tests/fixtures/skill-behaviour/context-budget.json`.
- `IMPL-5` — `[('delivery', 'start-impl', 'references/worker-execution-protocol.md'), ('delivery',
  'start-impl', 'start-impl/SKILL.md')]`. `start-impl` is the `delivery` family maximum at 170,362 B
  and a member of the `mandated_delivery_round` chain, so `IMPL-5` owns
  `tests/fixtures/skill-behaviour/context-budget.json` and the `CLAUDE.md` ledger sentence that
  fixture is reconciled against. It is the only card that does.

That derivation is what puts `IMPL-6` in a later wave than `IMPL-5` rather than beside it: both write
`CLAUDE.md`, and `IMPL-5` must leave the ledger and the fixture agreeing before `IMPL-6` adds prose
around them.

**One ordering this guide cannot enforce, and the orchestrator must.**
`docs/impl-guides/merged-review-v6-impl-guide-20260903-2234.md#IMPL-2` is a dirty card repairing on
its own guide through the three-argument form, and its declared file is
`tests/test_runtime_execution_contract.py` — the file `IMPL-4` here owns. Run that repair to
completion, or run it after this guide's wave 1, but never concurrently with wave 1.

### Guide execution wave 1 (parallel)
- **Agent 1 — Workstream A: Whole-tree gate integrity** — IMPL-1 — files: `tools/concurrent_test_run.py`, `tests/test_concurrent_test_run.py` — complexity: S — reasoning: standard
- **Agent 2 — Workstream B: Wave-gate documentation reader** — IMPL-2 — files: `tests/test_worker_terminal_record.py` — complexity: S — reasoning: economy
- **Agent 3 — Workstream C: Outcome-review shipped recipe** — IMPL-3 — files: `tests/test_outcome_review_achieved_contract.py` — complexity: S — reasoning: standard
- **Agent 4 — Workstream D: Runtime recovery-block guard** — IMPL-4 — files: `tests/test_runtime_execution_contract.py` — complexity: M — reasoning: standard

Four agents, four disjoint owned file sets, no shared path and no cross-declaration. Each card's
`#### Test scenarios` name only paths its own agent owns, so relation 1 forces nothing here; no DoD
below states a byte count over a sibling's file, so relation 2 forces nothing; no card creates an
artifact another extends, so relation 3 forces nothing; and the `invocation_files` derivation above
shows relation 4 forces nothing.

Why the tiers differ. `IMPL-2` is `economy`: one file, an exact anchoring instruction, a named
negative case, and a revert-checkable test — no design decision is left to the executor. `IMPL-1`
and `IMPL-3` are `standard`: each is small and self-contained, but each must choose a shape that
does not re-introduce the defect class it is closing, which is a judgement rather than a
transcription. `IMPL-4` is `standard` because it must factor a predicate out of a live test in the
repository's largest reader module without weakening the assertions around it.

### Guide execution wave 2 (sequential; after wave 1)
- Relation forced by: file ownership — `IMPL-5` writes `tests/test_worker_terminal_record.py`, which `IMPL-2` rewrites in wave 1
- **Agent 5 — Workstream B: Wave-gate record refusal** — IMPL-5 — files: `references/worker-execution-protocol.md`, `start-impl/SKILL.md`, `tests/test_worker_terminal_record.py`, `tests/fixtures/skill-behaviour/context-budget.json`, `CLAUDE.md` — complexity: L — reasoning: high

`IMPL-5` is `high`: five files, a new refusal in a shared protocol, a 702 B payload-budget headroom
it must not exceed, and two recorded values in two documents it must move together.

### Guide execution wave 3 (sequential; after wave 2)
- Relation forced by: a card's edit moves a value recorded elsewhere — `IMPL-5` re-records the delivery maximum in `tests/fixtures/skill-behaviour/context-budget.json` and in `CLAUDE.md`'s context ledger, and `IMPL-6` writes `CLAUDE.md`
- **Agent 6 — Workstream E: Project memory** — IMPL-6 — files: `CLAUDE.md` — complexity: M — reasoning: high

`IMPL-6` is `high` because the work is judgement end to end: nine mechanisms have to be stated
accurately, placed in the right section, and bound to a reader a stranger can run, in the file every
fresh session reads first. Its own reading is a term count that a bad implementation satisfies.

### Guide execution wave 4 (sequential; after wave 3) — Integration
- Relation forced by: dependency — the integrated tree is the only place the whole gate block, the five coverage floors and the staged-role dispatcher can be run as the verdict of record
- Verify all changes together: the whole published gate block, the five coverage floors, the lossless
  check, and the staged-role dispatcher on each new artifact by exact path. Re-measure the whole-tree
  baseline every card above records as stale and publish the new count. No agent's green run on its
  own worktree replaces the orchestrator's run here. `tests.test_report_content_contract` and
  `tests.test_gate_reader_scope_contract` stay red, no baseline is added for either, and the
  integration report states their counts rather than treating them as this round's regression.

| Guide execution wave | Agents | Cards | Complexity | Reasoning | Start profile | Dependencies | Target repository | Fast lane | Wave lane | Full lane |
|-------|--------|-------|------------|-----------|---------------|---------------|--------------------|-----------|-----------|-----------|
| 1 | 4 | 4 | M | standard, economy, standard, standard | default | none | `/Users/botmateusz/workspaces/claude/claude-skills` | `full — repository declares no fast lane` | `full — repository declares no wave lane` | `python3 tools/concurrent_test_run.py` |
| 2 | 1 | 1 | L | high | default | wave 1 | `/Users/botmateusz/workspaces/claude/claude-skills` | `full — repository declares no fast lane` | `full — repository declares no wave lane` | `python3 tools/concurrent_test_run.py` |
| 3 | 1 | 1 | M | high | default | wave 2 | `/Users/botmateusz/workspaces/claude/claude-skills` | `full — repository declares no fast lane` | `full — repository declares no wave lane` | `python3 tools/concurrent_test_run.py` |
| 4 | 1 sequential | integration | S | high | default | wave 3 | `/Users/botmateusz/workspaces/claude/claude-skills` | `full — repository declares no fast lane` | `full — repository declares no wave lane` | `python3 tools/concurrent_test_run.py` |

## Handoff
- Source: `docs/impl-guides/merged-review-v6-impl-guide-20260903-2234-verify-report-20260904-0305.md`
- Scope: `docs/impl-guides/merged-review-v6-impl-guide-20260903-2234-verify-report-20260904-0305.md#IV-03`, `docs/impl-guides/merged-review-v6-impl-guide-20260903-2234-verify-report-20260904-0305.md#IV-04`, `docs/impl-guides/merged-review-v6-impl-guide-20260903-2234-verify-report-20260904-0305.md#IV-06`, `docs/impl-guides/merged-review-v6-impl-guide-20260903-2234-verify-report-20260904-0305.md#IV-07`, `docs/impl-guides/merged-review-v6-impl-guide-20260903-2234-verify-report-20260904-0305.md#IV-08`, `docs/impl-guides/merged-review-v6-impl-guide-20260903-2234-verify-report-20260904-0305.md#IV-09`
- State: `planned`
- Evidence: `c838fe002e0f0d70d65e359660fc079684f1cfef` — the base commit this guide is written against, read from `git rev-parse HEAD`; every SHA here resolves under `git cat-file -e`. All nine source readings were re-run verbatim before any card was written and **none** closed; `IV-01` worsened from 8 to 12 failures and its re-measurement was taken at `5452316f6af5172ec6930ac60cf50243cb2383f8`, this base's parent, because the intervening commit adds only a merge projection under `docs/audits/`. The `medium` filter excludes no row of the source. `IV-01` and `IV-02` get no card: both reduce to the reserved-red operator decisions `D1a` and `D1b`, and `IV-02`'s second half was refused by `tests/test_gate_reader_scope_contract.py`'s own docstring after the finding was written. `IV-05` gets no card: its own text keeps the repair on `docs/impl-guides/merged-review-v6-impl-guide-20260903-2234.md#IMPL-2`, reached through the three-argument `/start-impl` form. The subject-recurrence gate does not fire — two prior cycles, the second with an empty emission set — and the count is recorded above. `tests.test_report_content_contract` (12 failures) and `tests.test_gate_reader_scope_contract` (15 defects) are red at this base over immutable artifacts; no card widens or creates a baseline for either, edits either, or depends on either being green. `gate_reader_scope_defects` over this guide returns `[]`. No card makes a wall-clock claim: the same module measured 193.641 s and 348.219 s on this host with no relevant change between the two runs.
- Next: `/start-impl docs/impl-guides/merged-review-v6-impl-guide-20260903-2234-verify-report-20260904-0305-impl-guide-20260904-1204.md`
