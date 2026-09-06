*plumbrule v13.0.0*

# Implementation guide — the round-10 boundary package: one whole-tree per round, the wave-close text moved, prospective readers, pruning by rule, the dispatcher's pre-commit check, guide-me headings, the round-9 IVs and the nine refs worth a closer look

**Toolkit version:** 13.0.0
**Source:** `docs/audits/operator-findings-20260906-1336-round-10-boundary-package.md`
**Source:** `docs/impl-guides/delivery-chain-live-impl-guide-20260819-1109-verify-report-20260819-1707.md`
**Source:** `docs/impl-guides/operator-findings-20260906-0828-round-8-boundary-package-impl-guide-20260906-0836-verify-report-20260906-0948-impl-guide-20260906-1013-verify-report-20260906-1118.md`
**Source:** `docs/audits/outcome-review-operator-findings-20260905-1922-delegation-routing-and-admission-coverage-20260905-2357.md`
**Source:** `docs/impl-guides/merged-review-v4-impl-guide-20260831-1102-verify-report-20260831-1733.md`
**Source:** `docs/impl-guides/code-review-report-v12-impl-guide-20260805-1022-verify-report-20260805-1147-impl-guide-20260805-1152-verify-report-20260805-1301.md`
**Source:** `docs/impl-guides/code-review-report-v12-impl-guide-20260805-1022-verify-report-20260805-1147.md`
**Source:** `docs/audits/operator-findings-20260806-2119.md`
**Source:** `docs/audits/operator-findings-20260814-1404-probe-worktree-correction-and-bloat-proof.md`
**Source:** `docs/audits/operator-findings-20260827-1604-node-runtime-support.md`
**Source:** `docs/audits/tests-review-report-v1.md`
**Generated:** 2026-09-06 14:10:00 CEST
**Severity filter:** medium
**Start profile:** default
**Goal doc:** `docs/impl-guides/operator-findings-20260904-2115-session-close-impl-guide-20260904-2155-goal.md`
**First guide:** `docs/impl-guides/operator-findings-20260904-2115-session-close-impl-guide-20260904-2155.md`
**Parent cycle:** `docs/impl-guides/review-cycle-delivery-20260904-2130.md`
**Target:** /Users/botmateusz/workspaces/claude/claude-skills
**Base commit:** `37d2668`

## Why this guide, and what rounds 8 and 9 already proved

Rounds 8 and 9 verified every card of their packages under `D-15` (Sonnet on all but one card). This package carries the operator's own answers of 2026-09-06 12:05 (`D-20`..`D-27`): how a round measures itself, where the wave-close text lives, that the two reserved readers look only forward, that writer worktrees are pruned by rule, that the dispatcher checks its capture output before it commits, and that a walkthrough heading never looks pre-chosen — six findings of `operator-findings-20260906-1336-round-10-boundary-package.md` — plus the backlog rule `D1-B`: every open ref at or above `medium` emitted on 2026-09-05/06 that no decision closed (the round-9 `IV-01`/`IV-02`, the round-5 outcome review's `EFF-01`) the nine `worth a closer look` refs at or above `medium` of `docs/audits/open-threads-20260906-0451.md`, and the two findings of `docs/audits/tests-review-report-v1.md` the operator asked for beside this round (`D-27`). Twenty cards, nine agents, two waves; every card is `standard`: the subjects that recorded `partial` before are re-measured, not redesigned, so `D-15`'s exception is not taken.

## Triage notes (Step 1)

Twenty refs clear the `medium` filter; every one becomes a card. No rejection and no `landed` row is proposed here — the walkthrough's four closures were written in `docs/audits/operator-decisions-20260906-1201-round-9-walkthrough.md` before this guide. `…-1707.md#IV-02` (the unowned residue categories) is carded together with `OP-04`, whose pruning rule is that subject's owner.

### Recurrence (Step 1.7) — attempted cycles per subject, from the lineage

- **The round's own measurement (OP-01), the wave-close text (OP-02), pruning (OP-04, `…-1707#IV-02`), the dispatcher's capture (OP-05), the heading (OP-06).** Never carded. **attempted = 0** each.
- **The reserved readers (OP-03).** Never carded; red since 2026-09-04 by operator decision, now decided (`D-23`). **attempted = 0.**
- **Negative-control soundness (`…-1118#IV-01`) and the control-key sweep (`…-1118#IV-02`).** Round 9 converged its two IVs and each grew a fresh identity. **attempted = 0** for the new identities.
- **The round-5 `EFF-01` (`…-2357`).** Round 7's `IMPL-6` carried the effect and converged; the outcome row itself was never carded. **attempted = 0.**
- **The runner's `cpu_seconds` and the test-level axis (`tests-review-report-v1.md#CR-01`, `#CR-02`).** Emitted this round; never carded. **attempted = 0** each.
- **The revert-probe paragraph (`…-1707#IV-01`), the declared-commit template line (`…-1733#IV-01`).** Each carries one attempted cycle whose card stayed `partial` on that bullet (rounds of 2026-08-19 and 2026-08-31). **attempted = 1** each.
- **The `…-1152` implementation report (`…-1301#IV-09`), the fence rule (`…-1147#IV-05`), the refresh template test (`…-2119#OP-04`), the probe-worktree tests (`…-1404#OP-01`), the Node prose and gate (`…-1604#OP-02`, `#OP-03`).** Each has one earlier card recorded `partial` or `failed`; the snapshot re-ran their readings on 2026-09-06 and found the observable moved for three of them. **attempted = 1** each; all repeat as `standard` because their work is a measurement recorded, not a redesign (`D-15`).

### Paperwork spinning (Step 1.8)

No subject has two consecutive paperwork cycles.

### Three hazards for the writers

1. **Mandatory-path files.** `start-impl/SKILL.md`, `references/runtime-execution.md`, `references/review-lifecycle.md` and `references/worker-execution-protocol.md` are on the mandatory path; the context-budget re-record is the integration writer's step. `IMPL-2` frees `start-impl`'s headroom; `IMPL-1`, `IMPL-11` and `IMPL-2` share that file inside one agent.
2. **The `proceed` anchor tuple** in `tests/test_runtime_execution_contract.py` moves with any addition to `references/runtime-execution.md` before line 629; `IMPL-2` and `IMPL-4` (same agent) re-derive it once, after both edits.
3. **Table cells.** No raw bar inside a Markdown table cell; alternations are tuples in code and words in prose. Wave agents run the modules their cards name and the modules their change reaches — never the whole suite (this guide's own `IMPL-1` is the rule).

---

### IMPL-1: A wave runs its cards' modules; the whole tree runs once, at the round's final integration

**Source:** docs/audits/operator-findings-20260906-1336-round-10-boundary-package.md#OP-01
**Severity/Priority:** medium
**Workstream:** A — the round's own measurement and the contract's prose
**Wave:** 1
**Reasoning tier:** standard
**Gate reader:** `tests/test_lightweight_contract.py`
**Test baseline:** `Ran 2976 tests in 587.7s across 59 modules (2 failed)`, `python3 tools/concurrent_test_run.py`, measured at `d385ed7d2d880d0d32ea368d5ee23945c5dd8507`

#### Context

Both `start-impl/SKILL.md` step 6 and `references/worker-execution-protocol.md` say "The whole-tree run is the gate that decides a wave", so a four-wave round paid five whole-tree runs (5–10 min each) before its verifier ran a sixth. The operator's rule (`D-17`, `D-27`): wave agents run targeted and module tests only, never the whole suite unless the card records a reason; the whole suite runs once when every wave of the round is integrated — for every target repository this toolkit works in.

#### Reading at guide time

`python3 -c "import pathlib;s=pathlib.Path('start-impl/SKILL.md').read_text();w=pathlib.Path('references/worker-execution-protocol.md').read_text();print({'start_impl_takes_the_whole_tree_once_at_the_final_integration':any(p in s for p in ('once, at the round','once at the round','once per round')),'wave_verdict_no_longer_whole_tree_per_wave':('The whole-tree run is the gate that decides a wave' not in s) and ('The whole-tree run is the gate that decides a wave' not in w),'control_start_impl_read':len(s)>40000})"` — run from the repository root.

Value at emission: ``{'start_impl_takes_the_whole_tree_once_at_the_final_integration': False, 'wave_verdict_no_longer_whole_tree_per_wave': False, 'control_start_impl_read': True}``

#### What to do

1. `start-impl/SKILL.md` step 6: a wave's verdict of record is the cards' named modules plus the wave gate; the whole-tree command runs once at the round's last integration commit (the result commit); a card that needs more records the reason in its own text and the wave report names it. Remove the sentence "The whole-tree run is the gate that decides a wave" and its `c619a3d` measurement from both files, replacing it with the once-per-round rule and the record-set block (round 7 `IMPL-3`) as the tool that attributes a late regression by diff.
2. `references/worker-execution-protocol.md`: the worker's half — run the modules the card names and the modules its change reaches, never the whole suite unless the card says so.
3. The implementation-report template's `Final tests` guidance says one whole-tree run per round, at the result commit.
4. `tests/test_lightweight_contract.py`: `gate_repetition_defects` (which reads both copies) pins the new sentences instead of the old one.

#### Scope
- Files: `start-impl/SKILL.md`, `references/worker-execution-protocol.md`, `tests/test_lightweight_contract.py`
- New files: none
- Dependencies: none

#### Definition of Done
- [ ] The card's own reading returns `start_impl_takes_the_whole_tree_once_at_the_final_integration: True` and `wave_verdict_no_longer_whole_tree_per_wave: True`, control unchanged
- [ ] `python3 -m unittest tests.test_lightweight_contract tests.test_runtime_execution_contract` exits 0
- [ ] `python3 tools/skill_payload_budget.py` exits 0
- [ ] Existing tests pass
- [ ] New tests cover the change
- [ ] Linting / CI passes

#### Edge cases
- A single-wave round runs the whole tree exactly once, at its only integration commit — the rule reads the same.
- The verifier's own whole-tree run is the verifier's business and is not counted here.

#### Test scenarios
- **Unit:** the reader over the edited files → no defect; over the old sentence → the defect named.

#### Dependencies
- Blocked by: none
- Blocks: nothing

---
### IMPL-2: The wave-close description moves to the contract, and `start-impl/SKILL.md` regains its headroom

**Source:** docs/audits/operator-findings-20260906-1336-round-10-boundary-package.md#OP-02
**Severity/Priority:** medium
**Workstream:** A — the round's own measurement and the contract's prose
**Wave:** 1
**Reasoning tier:** standard
**Gate reader:** `tests/test_runtime_execution_contract.py`
**Test baseline:** `Ran 2976 tests in 587.7s across 59 modules (2 failed)`, `python3 tools/concurrent_test_run.py`, measured at `d385ed7d2d880d0d32ea368d5ee23945c5dd8507`

#### Context

`start-impl/SKILL.md` is 43,814 B against a 43,900 B target because step 6 carries the `close` and `close --integration` invocations and their ordering (round 7 `IMPL-8` put them there for want of room in the contract). `references/runtime-execution.md` `### Generated round inputs` is where the generated-inputs steps live; adding there moves the `proceed` anchor tuple `test_recovery_block_proceed_anchor_rejects_the_wrong_iv23_occurrence` pins, which round 9's writer re-derived in the same card.

#### Reading at guide time

`python3 -c "import pathlib,re;s=pathlib.Path('start-impl/SKILL.md').read_bytes();t=pathlib.Path('tools/skill_payload_budget.py').read_text();m=re.search(r'TARGET_BYTES = ([0-9_]+)',t);target=int(m.group(1).replace('_',''));r=pathlib.Path('references/runtime-execution.md').read_text();print({'start_impl_headroom_over_1000_bytes':target-len(s)>1000,'runtime_execution_carries_the_close_integration_invocation':'close --integration' in r,'control_target_read':target>40000})"` — run from the repository root.

Value at emission: ``{'start_impl_headroom_over_1000_bytes': False, 'runtime_execution_carries_the_close_integration_invocation': False, 'control_target_read': True}``

#### What to do

1. Move the wave-close description (the two invocations, their order, the `retained-clean` rule) into `### Generated round inputs`; step 6 keeps one sentence naming them.
2. Re-derive the `proceed` anchor tuple in `tests/test_runtime_execution_contract.py` from the edited file and update the test's docstring readings.
3. `python3 tools/skill_payload_budget.py` exit 0 with `start-impl` more than 1,000 B under target; the context-budget re-record is the integration writer's step.

#### Scope
- Files: `start-impl/SKILL.md`, `references/runtime-execution.md`, `tests/test_runtime_execution_contract.py`
- New files: none
- Dependencies: none

#### Definition of Done
- [ ] The card's own reading returns `start_impl_headroom_over_1000_bytes: True` and `runtime_execution_carries_the_close_integration_invocation: True`, control unchanged
- [ ] `python3 -m unittest tests.test_runtime_execution_contract tests.test_lightweight_contract` exits 0
- [ ] `python3 tools/skill_payload_budget.py` exits 0
- [ ] Existing tests pass
- [ ] New tests cover the change
- [ ] Linting / CI passes

#### Edge cases
- `PARALLEL_DELEGATED_WAVE_SENTENCES` pins the launcher's recipe byte-for-byte; the close description is not that recipe and moves freely.
- Every pinned sentence of step 6 stays where its reader expects it.

#### Test scenarios
- **Unit:** the anchor tuple test green after re-derivation; the payload budget exit 0.

#### Dependencies
- Blocked by: none
- Blocks: nothing

---
### IMPL-3: The two reserved modules look only forward: rule commits move to the staged gate's coverage, pre-rule floors re-recorded

**Source:** docs/audits/operator-findings-20260906-1336-round-10-boundary-package.md#OP-03
**Severity/Priority:** medium
**Workstream:** B — the reserved readers
**Wave:** 1
**Reasoning tier:** standard
**Gate reader:** `tests/test_report_content_contract.py`
**Test baseline:** `Ran 2976 tests in 587.7s across 59 modules (2 failed)`, `python3 tools/concurrent_test_run.py`, measured at `d385ed7d2d880d0d32ea368d5ee23945c5dd8507`

#### Context

12 records are red on every whole-tree run, every subject a committed, immutable artifact of 2026-09-03/04 that violated a reader's rule when it was committed (before the staged-role gate ran that reader over new artifacts). `F-31` showed a committed-corpus reader cannot be satisfied by the staged gate. The operator's answer (`D5-A`): the readers become prospective — no baseline file, no rule widened.

#### Reading at guide time

`python3 -c "import subprocess;a=subprocess.run(['python3','-m','unittest','-q','tests.test_gate_reader_scope_contract'],capture_output=True,text=True);b=subprocess.run(['python3','-m','unittest','-q','tests.test_report_content_contract'],capture_output=True,text=True);print({'gate_reader_scope_module_green':a.returncode==0,'report_content_module_green':b.returncode==0,'control_both_modules_ran':('Ran ' in a.stderr) and ('Ran ' in b.stderr)})"` — run from the repository root.

Value at emission: ``{'gate_reader_scope_module_green': False, 'report_content_module_green': False, 'control_both_modules_ran': True}``

#### What to do

1. For every reader class in the two modules whose post-rule subject includes a committed violating artifact, derive the first commit at which `tools/lifecycle_gate_dispatch.py` (added `75fee1e`) ran that reader over every new artifact of its role, and move the class's rule commit there; the artifacts between the old and the new commit become pre-rule and are counted in the class's pre-rule floor (the load-bearing pattern the modules already use).
2. Record each moved commit and the artifacts it re-classifies in the class docstring, with the measurement.
3. Both modules exit 0; no `unittest.skip`, no ceiling file, no reader's rule text changed.

#### Scope
- Files: `tests/test_report_content_contract.py`, `tests/test_gate_reader_scope_contract.py`
- New files: none
- Dependencies: none

#### Definition of Done
- [ ] The card's own reading returns `gate_reader_scope_module_green: True` and `report_content_module_green: True`
- [ ] `python3 -m unittest tests.test_report_content_contract tests.test_gate_reader_scope_contract` exits 0
- [ ] The whole-tree `Failing records:` block at the round's result commit is empty
- [ ] Existing tests pass
- [ ] New tests cover the change
- [ ] Linting / CI passes

#### Edge cases
- A reader whose only violating subject is a report this round commits is not moved — the staged gate catches that report before commit.
- A pre-rule floor that would drop below its measured value is a sign the wrong commit was chosen; re-derive.

#### Test scenarios
- **Unit:** each moved class's own pre-rule and post-rule fixtures; the live sweeps green.

#### Dependencies
- Blocked by: none
- Blocks: nothing

---
### IMPL-4: Writer worktrees and harness branches are pruned by rule after the verification commit

**Source:** docs/audits/operator-findings-20260906-1336-round-10-boundary-package.md#OP-04
**Source:** docs/impl-guides/delivery-chain-live-impl-guide-20260819-1109-verify-report-20260819-1707.md#IV-02
**Severity/Priority:** medium
**Workstream:** A — the round's own measurement and the contract's prose
**Wave:** 1
**Reasoning tier:** standard
**Gate reader:** `tests/test_runtime_execution_contract.py`
**Test baseline:** `Ran 2976 tests in 587.7s across 59 modules (2 failed)`, `python3 tools/concurrent_test_run.py`, measured at `d385ed7d2d880d0d32ea368d5ee23945c5dd8507`

#### Context

48 worktrees and 91 `worktree-wf_*` branches had accumulated by round 9; all but one of each were ancestors of `main` or patch-equivalent to a commit on it (`git cherry`), and the operator pruned them by hand under `D8-A`. `…-1707.md#IV-02` measured the same gap a month earlier: `start-impl` counts three residue categories that no contract paragraph owns.

#### Reading at guide time

`python3 -c "import pathlib,re;r=pathlib.Path('references/runtime-execution.md').read_text();w=pathlib.Path('tools/codex_wave.py').read_text();print({'contract_names_the_pruning_rule':any(re.search(r'prun[^.]{0,240}'+w,r) for w in ('verification commit','patch-equivalent')),'close_tool_has_a_prune_step':'--prune' in w,'control_tool_read':'close' in w})"` — run from the repository root.

Value at emission: ``{'contract_names_the_pruning_rule': False, 'close_tool_has_a_prune_step': False, 'control_tool_read': True}``

#### What to do

1. `references/runtime-execution.md`: after the round's verification report is committed, a writer worktree or `worktree-wf_*` branch whose commit is an ancestor of `main` or patch-equivalent to one (`git cherry` prints no `+`) is removed; one whose commit is unique is kept and named in the round's registers; the three residue categories `start-impl`'s Source-integrity template counts are owned by this paragraph.
2. `tools/codex_wave.py close --prune --root <repo>` performs it — classify, remove, print what it kept — refusing to remove a dirty worktree.
3. A fixture test in `tests/test_codex_wave.py` with one equivalent and one unique worktree.

#### Scope
- Files: `references/runtime-execution.md`, `tools/codex_wave.py`, `tests/test_codex_wave.py`
- New files: none
- Dependencies: none

#### Definition of Done
- [ ] The card's own reading returns `contract_names_the_pruning_rule: True` and `close_tool_has_a_prune_step: True`, control unchanged
- [ ] `python3 -m unittest tests.test_codex_wave tests.test_runtime_execution_contract` exits 0
- [ ] `…-1707.md#IV-02`'s own reading (its `Read how`) returns its target value
- [ ] Existing tests pass
- [ ] New tests cover the change
- [ ] Linting / CI passes

#### Edge cases
- `--prune` never touches a worktree on a named branch (`wip/*`, `codex/*`, `feat/*`): parked deliveries are the ledger's business.
- A dirty worktree is reported, never removed.

#### Test scenarios
- **Unit:** equivalent → removed, unique → kept and printed, dirty → refused.

#### Dependencies
- Blocked by: none
- Blocks: nothing

---
### IMPL-5: The dispatcher refuses an existing capture output before it commits

**Source:** docs/audits/operator-findings-20260906-1336-round-10-boundary-package.md#OP-05
**Severity/Priority:** medium
**Workstream:** C — the dispatcher
**Wave:** 1
**Reasoning tier:** standard
**Gate reader:** `tests/test_lifecycle_gate_dispatch.py`
**Test baseline:** `Ran 2976 tests in 587.7s across 59 modules (2 failed)`, `python3 tools/concurrent_test_run.py`, measured at `d385ed7d2d880d0d32ea368d5ee23945c5dd8507`

#### Context

`_commit_gated_plan` commits, then opens the capture output exclusively (`x`); a stale file from a refused attempt left the round-8 report commit standing without its capture and the caller's failure branch deleted the committed report from the working tree (`F-32`).

#### Reading at guide time

`python3 -c "import pathlib;t=pathlib.Path('tools/lifecycle_gate_dispatch.py').read_text();i=t.index('def _commit_gated_plan');f=t[i:];j=f.index('capture failed after commit');print({'dispatcher_refuses_an_existing_capture_output_before_the_commit':('exists()' in f[:j]) and ('capture_output' in f[:j]),'control_post_commit_refusal_present':'capture failed after commit' in f})"` — run from the repository root.

Value at emission: ``{'dispatcher_refuses_an_existing_capture_output_before_the_commit': False, 'control_post_commit_refusal_present': True}``

#### What to do

1. Before the gate plan runs, when `--then-commit` names a `--capture-output` that exists, refuse with a named reason (`CAPTURE_OUTPUT_EXISTS: <path>`) and commit nothing.
2. Keep the post-commit `capture failed after commit` path for genuine failures.
3. Tests for both: the pre-commit refusal leaves HEAD unchanged; the post-commit path is reachable only with a fresh path.

#### Scope
- Files: `tools/lifecycle_gate_dispatch.py`, `tests/test_lifecycle_gate_dispatch.py`
- New files: none
- Dependencies: none

#### Definition of Done
- [ ] The card's own reading returns `dispatcher_refuses_an_existing_capture_output_before_the_commit: True`, control unchanged
- [ ] `python3 -m unittest tests.test_lifecycle_gate_dispatch` exits 0
- [ ] Existing tests pass
- [ ] New tests cover the change
- [ ] Linting / CI passes

#### Edge cases
- A `--capture-output` path whose parent does not exist is refused the same way, before the commit.

#### Test scenarios
- **Unit:** existing path → refused before commit; fresh path → committed and captured.

#### Dependencies
- Blocked by: none
- Blocks: nothing

---
### IMPL-6: A guide-me decision block is headed by its number alone

**Source:** docs/audits/operator-findings-20260906-1336-round-10-boundary-package.md#OP-06
**Severity/Priority:** medium
**Workstream:** D — the walkthrough skill
**Wave:** 1
**Reasoning tier:** standard
**Gate reader:** `tests/test_skill_behaviour.py`
**Test baseline:** `Ran 2976 tests in 587.7s across 59 modules (2 failed)`, `python3 tools/concurrent_test_run.py`, measured at `d385ed7d2d880d0d32ea368d5ee23945c5dd8507`

#### Context

The Step 4 template heads a block `### D1-A — what is being decided, in one line`, so every block reads as already decided (the operator: "wygląda jakby już była wybrana opcja A"). The codes belong in the `Code:` line and the table.

#### Reading at guide time

`python3 -c "import pathlib;g=pathlib.Path('guide-me/SKILL.md').read_text();print({'heading_template_carries_no_option_code':('### D1 — ' in g) and ('### D1-A — ' not in g),'control_skill_read':len(g)>5000})"` — run from the repository root.

Value at emission: ``{'heading_template_carries_no_option_code': False, 'control_skill_read': True}``

#### What to do

1. The template heading becomes `### D1 — what is being decided, in one line`; the `Code:` line and the table keep `D{n}-{letter}`; the parser text is unchanged.
2. A reader in `tests/test_skill_behaviour.py` pins the heading form (present) and the old form (absent).

#### Scope
- Files: `guide-me/SKILL.md`, `tests/test_skill_behaviour.py`
- New files: none
- Dependencies: none

#### Definition of Done
- [ ] The card's own reading returns `heading_template_carries_no_option_code: True`, control unchanged
- [ ] `python3 -m unittest tests.test_skill_behaviour` exits 0 apart from the context-budget figures the integration writer re-records
- [ ] `python3 tools/skill_payload_budget.py` exits 0
- [ ] Existing tests pass
- [ ] New tests cover the change
- [ ] Linting / CI passes

#### Edge cases
- `T-n` task headings are unchanged.

#### Test scenarios
- **Unit:** the reader over the edited skill → clean; over the old text → the heading named.

#### Dependencies
- Blocked by: none
- Blocks: nothing

---
### IMPL-7: A declared negative control reaches every key of its reading, and a reader says so

**Source:** docs/impl-guides/operator-findings-20260906-0828-round-8-boundary-package-impl-guide-20260906-0836-verify-report-20260906-0948-impl-guide-20260906-1013-verify-report-20260906-1118.md#IV-01
**Severity/Priority:** medium
**Workstream:** E — the effects rubric and its readers
**Wave:** 1
**Reasoning tier:** standard
**Gate reader:** `tests/test_falsifiable_card_contract.py`
**Test baseline:** `Ran 2976 tests in 587.7s across 59 modules (2 failed)`, `python3 tools/concurrent_test_run.py`, measured at `d385ed7d2d880d0d32ea368d5ee23945c5dd8507`

#### Context

A declared negative control can be vacuous in the same way `IV-02` showed a `control_…` key can, and nothing reads for it. `docs/impl-guides/operator-findings-20260906-0828-round-8-boundary-package-impl-guide-20260906-0836-verify-report-20260906-0948.md#IV-01` declares `negative control: tests/test_goal_loop_contract.py in place of the module -> {'sweep_admits_a_single_selection_lifecycle_glob': True, 'live_single_selection_sites': 0}`, but that substituted input reaches only the second key; the first is computed from a hard-coded source string and the shipped reader, so it cannot move with the substitution and moves with the repair instead. Measured here it now reads `False`, and `IMPL-1`'s DoD line "the declared negative control unchanged" was therefore unsatisfiable by construction and had to be adjudicated by hand — the exact cost `IV-02` was emitted to remove, one layer out. Round 9

#### Reading at guide time

`python3 -c "import ast,pathlib,re;r=pathlib.Path('references/review-lifecycle.md').read_text();t=ast.parse(pathlib.Path('tests/test_falsifiable_card_contract.py').read_text());fs=[n.name for n in t.body if isinstance(n,ast.FunctionDef) and 'negative_control' in n.name];print({'lifecycle_requires_a_declared_negative_control_to_reach_every_key':bool(re.search(r'negative control[^.]{0,400}every (printed )?key',r,re.I)),'module_level_negative_control_readers':fs})"` — run from the repository root.

Value at emission: ``{'lifecycle_requires_a_declared_negative_control_to_reach_every_key': False, 'module_level_negative_control_readers': []}``

#### What to do

1. `references/review-lifecycle.md`'s proxy rule: the declared negative control substitutes an input every key of the reading reads, or names the keys it does not reach.
2. `proxy_declaration_defect` (or a sibling) flags a declared control whose substituted input is read by fewer keys than the reading prints; the round-8 verification's `IV-01` row is the fixture it must flag; a control naming its unreached keys passes.

#### Scope
- Files: `references/review-lifecycle.md`, `tests/test_falsifiable_card_contract.py`
- New files: none
- Dependencies: none

#### Definition of Done
- [ ] The card's own reading (the IV's own cell) returns its target: `sweep_admits_a_single_selection_lifecycle_glob` stays `False` and the new reader flags the fixture
- [ ] `python3 -m unittest tests.test_falsifiable_card_contract` exits 0
- [ ] Existing tests pass
- [ ] New tests cover the change
- [ ] Linting / CI passes

#### Edge cases
- An exact structural reading with no proxy declares no control and is exempt, as today.

#### Test scenarios
- **Unit:** the round-8 `IV-01` row → flagged; a control naming its unreached keys → clean.

#### Dependencies
- Blocked by: none
- Blocks: nothing

---
### IMPL-8: The control-key reader sweeps every tracked post-rule guide

**Source:** docs/impl-guides/operator-findings-20260906-0828-round-8-boundary-package-impl-guide-20260906-0836-verify-report-20260906-0948-impl-guide-20260906-1013-verify-report-20260906-1118.md#IV-02
**Severity/Priority:** medium
**Workstream:** E — the effects rubric and its readers
**Wave:** 1
**Reasoning tier:** standard
**Test baseline:** `Ran 2976 tests in 587.7s across 59 modules (2 failed)`, `python3 tools/concurrent_test_run.py`, measured at `d385ed7d2d880d0d32ea368d5ee23945c5dd8507`

#### Context

The control-key rule now exists in prose and in a reader, but the reader is pointed at nothing the rule governs. `control_key_scope_defects` has exactly three call sites, all inside `ControlKeyScopeTests` and all with subjects pinned in the module's own text: the round-8 guide by exact committed path, this round's guide by exact committed path, and one synthetic fixture card. Measured here, a run of `tests.test_falsifiable_card_contract` feeds the reader 3 subjects against 406 tracked implementation guides, and one of the three — `test_this_guides_own_cells_are_clean` — passes vacuously because this guide carries no `control`-prefixed key at all. So a guide written after this round that repeats round 8's echo shape reddens nothing, which is the failure `IV-02` named ("the next planner writes the same shape and the next verifier must decide case by case"). The card's own instruction 2 ask

#### Reading at guide time

`python3 -c "import sys,io,unittest,subprocess;sys.path.insert(0,'.');import tests.test_falsifiable_card_contract as m;seen=[];o=m.control_key_scope_defects;m.control_key_scope_defects=lambda b:(seen.append(tuple(c for c,_ in b)),o(b))[1];r=unittest.TextTestRunner(stream=io.StringIO(),verbosity=0).run(unittest.defaultTestLoader.loadTestsFromModule(m));n=len(subprocess.run(['git','ls-files','--','docs/impl-guides/*-impl-guide-*.md'],capture_output=True,text=True).stdout.split());print({'module_run_green':r.wasSuccessful(),'reader_subjects_during_the_run':len(seen),'tracked_implementation_guides':n})"` — run from the repository root.

Value at emission: ``{'module_run_green': True, 'reader_subjects_during_the_run': 3, 'tracked_implementation_guides': 407}``

#### What to do

1. `control_key_scope_defects` is applied by a sweep over every `docs/impl-guides/*-impl-guide-*.md` added after its rule commit (the round-9 guide's commit), with the round-8 guide read as a pre-rule fixture that must be flagged and every post-rule guide expected clean.
2. A fixture test: a post-rule guide repeating the echo shape reddens the sweep.

#### Scope
- Files: `tests/test_falsifiable_card_contract.py`
- New files: none
- Dependencies: none

#### Definition of Done
- [ ] The card's own reading (the IV's own cell) returns its target
- [ ] `python3 -m unittest tests.test_falsifiable_card_contract` exits 0
- [ ] Existing tests pass
- [ ] New tests cover the change
- [ ] Linting / CI passes

#### Edge cases
- The sweep reads guides as text; a guide with no `control`-named key is clean by construction.

#### Test scenarios
- **Unit:** the echo shape in a post-rule fixture → reddened; the live corpus → clean.

#### Dependencies
- Blocked by: none
- Blocks: nothing

---
### IMPL-9: The round-5 outcome review's `EFF-01` is read once more, bar-free, and recorded

**Source:** docs/audits/outcome-review-operator-findings-20260905-1922-delegation-routing-and-admission-coverage-20260905-2357.md#EFF-01
**Severity/Priority:** medium
**Workstream:** D — the walkthrough skill
**Wave:** 1
**Reasoning tier:** standard
**Test baseline:** `Ran 2976 tests in 587.7s across 59 modules (2 failed)`, `python3 tools/concurrent_test_run.py`, measured at `d385ed7d2d880d0d32ea368d5ee23945c5dd8507`

#### Context

The round-5 source report's `OP-05` row was split by four raw bars; the outcome review re-emitted its reading bar-free as `EFF-01` and round 7's `IMPL-6` carried the effect forward (the admission-before-launch sentence in both skills, verified). Nothing has re-read the re-emitted row since, so the ref stays open at `⚠️ med.`. This card's work is the reading, recorded where the verifier can re-run it.

#### Reading at guide time

`python3 -c "import pathlib,sys;sys.path.insert(0,'references');import finding_guard as G;from markdown_it import MarkdownIt;p=pathlib.Path('docs/audits/operator-findings-20260905-1922-delegation-routing-and-admission-coverage.md');t=p.read_text();md=MarkdownIt('commonmark').enable('table');cells=[x.content for x in md.parse('## Expected effects'+t.split('## Expected effects')[1].split('## Execution preview')[0]) if x.type=='inline'];i=[n for n,c in enumerate(cells) if c.count('#OP-05')][0];print({'op05_rendered_value_at_emission':cells[i+3],'guard_report_errors':G.parse_artifact(pathlib.Path('.'),p).errors})"` — run from the repository root.

Value at emission: ``{'op05_rendered_value_at_emission': 'prior to)[^.]{0,80}(launch', 'guard_report_errors': []}``

#### What to do

1. Run the `EFF-01` row's own `Read how` cell verbatim from the repository root and record the command and its output in `docs/cycle-state/worker-reports/README-round10-eff01.md` (one file, plain Markdown, no lifecycle heading).
2. Nothing else changes; the verifier re-runs the cell and closes the ref on the union.

#### Scope
- Files: `docs/cycle-state/worker-reports/README-round10-eff01.md`
- New files: none
- Dependencies: none

#### Definition of Done
- [ ] The card's own reading (the row's own cell) returns every key `True`
- [ ] The recorded file names the command and the output verbatim
- [ ] Existing tests pass
- [ ] New tests cover the change
- [ ] Linting / CI passes

#### Edge cases
- If the cell no longer runs, record the exact error and stop — a not-read is a result.

#### Test scenarios
- **Manual:** the recorded output equals a fresh run.

#### Dependencies
- Blocked by: none
- Blocks: nothing

---
### IMPL-10: The revert-probe paragraph of the lifecycle contract matches what `tools/probe_runner.py` refuses

**Source:** docs/impl-guides/delivery-chain-live-impl-guide-20260819-1109-verify-report-20260819-1707.md#IV-01
**Severity/Priority:** medium
**Workstream:** E — the effects rubric and its readers
**Wave:** 1
**Reasoning tier:** standard
**Test baseline:** `Ran 2976 tests in 587.7s across 59 modules (2 failed)`, `python3 tools/concurrent_test_run.py`, measured at `d385ed7d2d880d0d32ea368d5ee23945c5dd8507`

#### Context

The paragraph enumerates the spec defects `tools/probe_runner.py` refuses and closes with "all three were measured. `tools/probe_runner.py` refuses all three before measuring anything". `IMPL-17` added a fourth and distinct class — a command that may not be started, refused as `command-refused:` from inside `validate_probe_content` before any snapshot or write. Derived at HEAD: six refusal codes are reachable before any measurement (`command-refused`, `payload-absent`, `payload-ambiguous`, `payload-inert`, `predicted-test-unknown`, `undeclared-green-prediction`) against the three the paragraph names. This file is on the mandatory invocation path of fifteen skills, so a spec author is told the payload rules and not the command rule, and learns about the latter only when a probe they already wrote is refused. Workstream E flagged it and correctly did not edit a file another workstream owne

#### Reading at guide time

`python3 -c "import ast,pathlib,re;src=pathlib.Path('tools/probe_runner.py').read_text(encoding='utf-8');tree=ast.parse(src);seg=lambda n:ast.get_source_segment(src,next(x for x in ast.walk(tree) if isinstance(x,ast.FunctionDef) and x.name==n)) or '';codes=set(re.findall(r'\b([a-z]+(?:-[a-z]+)+):',seg('validate_probe_content')+seg('command_argv')));ref=pathlib.Path('references/review-lifecycle.md').read_text(encoding='utf-8');m=re.search(r'refuses all (\w+) before measuring anything',ref);print('reachable before measurement:',len(sorted(codes)),sorted(codes));print('paragraph accounts for:',m.group(1) if m else 'no count')"` — run from the repository root.

Value at emission: ``paragraph accounts for: no count``

#### What to do

1. Re-run the IV's own reading; where the paragraph enumerates spec defects `tools/probe_runner.py` no longer refuses (or refuses more), rewrite the paragraph to what the runner's source measures today.
2. A reader pins the paragraph to the runner's refusal names so they cannot drift again.

#### Scope
- Files: `references/review-lifecycle.md`, `tests/test_falsifiable_card_contract.py`
- New files: none
- Dependencies: none

#### Definition of Done
- [ ] The card's own reading (the IV's own cell) returns its target
- [ ] `python3 -m unittest tests.test_falsifiable_card_contract tests.test_probe_runner` exits 0 (whichever module owns the runner's tests)
- [ ] Existing tests pass
- [ ] New tests cover the change
- [ ] Linting / CI passes

#### Edge cases
- The runner's behaviour is the truth; the paragraph follows it, never the reverse.

#### Test scenarios
- **Unit:** the reader over the rewritten paragraph → clean; over the old → the stale name.

#### Dependencies
- Blocked by: none
- Blocks: nothing

---
### IMPL-11: The declared-commit template line of `start-impl/SKILL.md` is pinned by an assertion

**Source:** docs/impl-guides/merged-review-v4-impl-guide-20260831-1102-verify-report-20260831-1733.md#IV-01
**Severity/Priority:** medium
**Workstream:** A — the round's own measurement and the contract's prose
**Wave:** 1
**Reasoning tier:** standard
**Test baseline:** `Ran 2976 tests in 587.7s across 59 modules (2 failed)`, `python3 tools/concurrent_test_run.py`, measured at `d385ed7d2d880d0d32ea368d5ee23945c5dd8507`

#### Context

The delivered declared-commit template line is pinned by **no assertion anywhere in the suite**. Probe `V-09` removed its backticks — reproducing exactly the `OP-01` defect this round was raised to fix — and the reddened set over the whole 224-test `tests.test_skill_behaviour` module was **empty**. The sibling line in `impl-verify/SKILL.md` is pinned today only incidentally: `V-08` reddens four tests because that file happens to be the `delivery` family's byte maximum, so the guard is over its *size*, not its *content*, and it evaporates the moment another skill becomes the maximum. The card's own observable cannot substitute, because it disagrees with the real reader in both directions: it returns `true` for a half-backticked line `report_result_commit` refuses, and `false` for the bare line that reader now accepts.

#### Reading at guide time

`python3 -c "import pathlib;s=pathlib.Path('start-impl/SKILL.md').read_text();ts=list(pathlib.Path('tests').glob('test_*.py'));needle='Result commit:** '+chr(96)+'{SHA}'+chr(96);print({'template_line_present':needle in s,'template_line_pinned_by_an_assertion':any(needle in p.read_text() for p in ts),'control_skill_read':len(s)>40000})"` — run from the repository root.

Value at emission: ``{'template_line_present': True, 'template_line_pinned_by_an_assertion': False, 'control_skill_read': True}``

#### What to do

1. Add the assertion the IV names: a reader in `tests/test_lightweight_contract.py` pins the `- **Result commit:** ` template line of `start-impl/SKILL.md` exactly (backticks included), so the probe `V-09` shape reddens.
2. Record the reading.

#### Scope
- Files: `start-impl/SKILL.md`, `tests/test_lightweight_contract.py`
- New files: none
- Dependencies: none

#### Definition of Done
- [ ] The card's own reading returns `template_line_pinned_by_an_assertion: True`, control unchanged
- [ ] `python3 -m unittest tests.test_lightweight_contract` exits 0
- [ ] Existing tests pass
- [ ] New tests cover the change
- [ ] Linting / CI passes

#### Edge cases
- The line's exact bytes are the subject; a reflow is a defect.

#### Test scenarios
- **Unit:** the reader over the current line → clean; with the backticks removed → the line named.

#### Dependencies
- Blocked by: none
- Blocks: nothing

---
### IMPL-12: The `…-1152` guide gets the implementation report its round never wrote

**Source:** docs/impl-guides/code-review-report-v12-impl-guide-20260805-1022-verify-report-20260805-1147-impl-guide-20260805-1152-verify-report-20260805-1301.md#IV-09
**Severity/Priority:** medium
**Workstream:** H — historical delivery evidence
**Wave:** 2
**Reasoning tier:** standard
**Test baseline:** `Ran 2976 tests in 587.7s across 59 modules (2 failed)`, `python3 tools/concurrent_test_run.py`, measured at `d385ed7d2d880d0d32ea368d5ee23945c5dd8507`

#### Context

f68f131 changed only `references/finding_guard.py` and `tests/test_finding_guard.py`. No implementation report exists for the …-1152 guide, on disk or in git history, and the worktree is clean but for the pre-existing untracked `.review-lineage/`. The guide's Handoff still reads `State: planned` / `Evidence: uncommitted`. Two DoD items are report obligations and therefore cannot be met: IMPL-1 step 3 ("Say which you deleted and why — removing a test is the one edit that can silently weaken a suite, so it needs its reason recorded here") and step 4 ("Report your own number and say how you counted"). The commit message asserts both are satisfied "in the round's report", pointing at an artifact that does not exist — and the one deletion that DID weaken the suite (finding 2) is exactly what step 3 was written to catch.

#### Reading at guide time

`python3 -c "import pathlib;g=sorted(pathlib.Path('docs/impl-guides').glob('code-review-report-v12-impl-guide-20260805-1022-verify-report-20260805-1147-impl-guide-20260805-1152-impl-report-*.md'));print({'implementation_report_exists_for_the_1152_guide':len(g)>0,'control_guide_exists':pathlib.Path('docs/impl-guides/code-review-report-v12-impl-guide-20260805-1022-verify-report-20260805-1147-impl-guide-20260805-1152.md').exists()})"` — run from the repository root.

Value at emission: ``{'implementation_report_exists_for_the_1152_guide': True, 'control_guide_exists': True}``

#### What to do

1. The reading at guide time already finds an implementation report for the `…-1152` guide, so the IV's first ask is met by a report written after the IV was emitted. Record in `docs/cycle-state/worker-reports/README-round10-iv09-1301.md`: the report's path and adding commit (`git log --diff-filter=A --format=%h -- <path>`), and whether it carries the three deletions with the invariant each carried (quote the rows); if a deletion is missing, say which.
2. Nothing else changes; the verifier reads the record against the IV's own text.

#### Scope
- Files: `docs/cycle-state/worker-reports/README-round10-iv09-1301.md`
- New files: none
- Dependencies: none

#### Definition of Done
- [ ] The card's own reading returns `implementation_report_exists_for_the_1152_guide: True`
- [ ] The recorded file names the report, its adding commit and the three deletions
- [ ] Existing tests pass
- [ ] New tests cover the change
- [ ] Linting / CI passes

#### Edge cases
- If the report predates the IV, say so: the IV then measured a report that already existed and the record says which is older.

#### Test scenarios
- **Manual:** the recorded file against the report.

#### Dependencies
- Blocked by: none
- Blocks: nothing

---
### IMPL-13: A multi-token fence opener with no closer no longer resolves toward live in the guard

**Source:** docs/impl-guides/code-review-report-v12-impl-guide-20260805-1022-verify-report-20260805-1147.md#IV-05
**Severity/Priority:** medium
**Workstream:** I — the guard's fence rule
**Wave:** 1
**Reasoning tier:** standard
**Gate reader:** `tests/test_finding_guard.py`
**Test baseline:** `Ran 2976 tests in 587.7s across 59 modules (2 failed)`, `python3 tools/concurrent_test_run.py`, measured at `d385ed7d2d880d0d32ea368d5ee23945c5dd8507`

#### Context

A multi-token fence opener with NO matching closer still resolves toward live, so a document that quotes a `## Card verification` table inside ` ```markdown example ` and omits the closing fence closes real cards in silence. The code behaviour is not a regression — the old rule refused multi-token openers too — but the round's documentation is: CLAUDE.md now records this residual as "the cheaper failure — it would blank a file's tail and take its Handoff with it, which an author notices." That is the observable of the opposite decision. What actually happens is the reverse: nothing is blanked, the Handoff is read as REAL, the artifact is fully active, and a renderer shows the whole block as code so the author sees exactly what they intended. A future author reading CLAUDE.md is told the one remaining unsaf

#### Reading at guide time

`python3 -c "import pathlib;t=pathlib.Path('references/finding_guard.py').read_text();k=pathlib.Path('tests/test_finding_guard.py').read_text();print({'guard_names_an_unclosed_multi_token_fence':any(w in t for w in ('unclosed fence','no matching closer','without a closer')),'a_test_quotes_a_card_verification_table_inside_an_unclosed_fence':any(w in k for w in ('unclosed fence','unclosed_fence')),'control_opens_fence_present':'_opens_fence' in t})"` — run from the repository root.

Value at emission: ``{'guard_names_an_unclosed_multi_token_fence': True, 'a_test_quotes_a_card_verification_table_inside_an_unclosed_fence': True, 'control_opens_fence_present': False}``

#### What to do

1. The reading at guide time already finds the unclosed-fence case named in the guard and in a test, so first reproduce the IV's own fixture (a document whose `## Card verification` table sits inside a multi-token fence opener with no closer) and run the IV's own `open`/`check` reading over it; record what they print.
2. If the fixture still resolves toward live, fix `_opens_fence` rule 3 and add the fixture test; if it does not, record the commit that fixed it (`git log -S` on the case's name) and the test that pins it — the verifier closes the IV on the union either way.
3. The coverage floor for the guard stays above 91.

#### Scope
- Files: `references/finding_guard.py`, `tests/test_finding_guard.py`
- New files: none
- Dependencies: none

#### Definition of Done
- [ ] The card's own reading returns `guard_names_an_unclosed_multi_token_fence: True` and `a_test_quotes_a_card_verification_table_inside_an_unclosed_fence: True`, control unchanged
- [ ] `python3 -m unittest tests.test_finding_guard` exits 0; `python3 references/finding_guard.py check --root . --base HEAD` exits 0
- [ ] Existing tests pass
- [ ] New tests cover the change
- [ ] Linting / CI passes

#### Edge cases
- Every committed artifact must parse exactly as before: run `check` over the tree and diff the finding count.

#### Test scenarios
- **Unit:** the fixture → not live; every existing fixture unchanged.

#### Dependencies
- Blocked by: none
- Blocks: nothing

---
### IMPL-14: The prototype-refresh workflow template is read by a test — measured, then recorded

**Source:** docs/audits/operator-findings-20260806-2119.md#OP-04
**Severity/Priority:** medium
**Workstream:** H — historical delivery evidence
**Wave:** 2
**Reasoning tier:** standard
**Test baseline:** `Ran 2976 tests in 587.7s across 59 modules (2 failed)`, `python3 tools/concurrent_test_run.py`, measured at `d385ed7d2d880d0d32ea368d5ee23945c5dd8507`

#### Context

**Nothing in this repository reads the shipped workflow template, so its YAML is unparsed and a self-push can be reintroduced without reddening anything.** `grep -rln "prototype-refresh" tests/ design-prototype/tools/test/` returns exactly one file, `tests/test_design_prototype_stakeholder_loop.py`, which loads the template as text for unrelated assertions — no test parses it as YAML, and none asserts anything about its `permissions`, its jobs, or the absence of `git push`. A template that is copied verbatim into every generated prototype is the highest-reach artifact this skill ships and it is the one with no contract test. This is the shape `CLAUDE.md` records as "text that ships with no guard at all — the weakest shape and the easiest to miss because there is nothing to probe". After OP-01 lands the exposure inverts: the removed self-push is exactly the kind of change a later author r

#### Reading at guide time

`python3 -c "import pathlib;ts=[p.name for p in pathlib.Path('tests').glob('test_*.py') if 'prototype-refresh' in p.read_text()];print({'a_test_reads_the_refresh_workflow_template':len(ts)>0,'modules':ts})"` — run from the repository root.

Value at emission: ``{'a_test_reads_the_refresh_workflow_template': True, 'modules': ['test_design_prototype_stakeholder_loop.py', 'test_prototype_refresh_workflow_contract.py']}``

#### What to do

1. Run the card's reading: `tests/test_prototype_refresh_workflow_contract.py` is expected to read the template (`CLAUDE.md` says it is the first test that ever read it). Record the module names and what they parse in `docs/cycle-state/worker-reports/README-round10-op04-2119.md`.
2. If the reading returns no module, add the test the finding asked for — parse the YAML and assert no self-push — and record that instead.

#### Scope
- Files: `docs/cycle-state/worker-reports/README-round10-op04-2119.md`
- New files: none
- Dependencies: none

#### Definition of Done
- [ ] The card's own reading returns `a_test_reads_the_refresh_workflow_template: True`
- [ ] `python3 -m unittest tests.test_prototype_refresh_workflow_contract` exits 0
- [ ] Existing tests pass
- [ ] New tests cover the change
- [ ] Linting / CI passes

#### Edge cases
- The template is leaving with the design-prototype split (`D-19`); this card records the state, it does not move anything.

#### Test scenarios
- **Manual:** the recorded output equals a fresh run.

#### Dependencies
- Blocked by: none
- Blocks: nothing

---
### IMPL-15: The probe-worktree contract's two tests exist and pass — measured, then recorded

**Source:** docs/audits/operator-findings-20260814-1404-probe-worktree-correction-and-bloat-proof.md#OP-01
**Severity/Priority:** medium
**Workstream:** H — historical delivery evidence
**Wave:** 2
**Reasoning tier:** standard
**Test baseline:** `Ran 2976 tests in 587.7s across 59 modules (2 failed)`, `python3 tools/concurrent_test_run.py`, measured at `d385ed7d2d880d0d32ea368d5ee23945c5dd8507`

#### Context

The predecessor guide chooses an independent clone even though the required probe semantics are an isolated working tree at an exact ref. Its stated worktree blocker is only inherited `core.symlinks=false`; per-command `-c core.symlinks=true` preserves tracked symlinks in both checkout and reset. Replace anonymous or managed full clones with one locked detached Git worktree per active owner, reused serially and removed on every catchable exit. Recover only a dead, exact, toolkit-owned worktree whose identity is derived from Git's worktree registry and typed lock reason. Preserve the shared checkout, live or unprovable worktrees, every unregistered directory, all legacy `tmp.*/probe` and `claude-501` data, and all foreign changes.

#### Reading at guide time

`python3 -m unittest tests.test_scratch_workspace_contract.ScratchWorkspaceContractTests.test_worktree_preserves_functional_probe_contract tests.test_scratch_workspace_contract.ScratchWorkspaceContractTests.test_worktree_recovery_preserves_foreign_temp_data` — run from the repository root.

Value at emission: ``OK``

#### What to do

1. Run the finding's own reading (the two named tests). Record the command, the output and `git log --diff-filter=A -- tests/test_scratch_workspace_contract.py` filtered to the two test names (the commit that added them) in `docs/cycle-state/worker-reports/README-round10-op01-1404.md`.

#### Scope
- Files: `docs/cycle-state/worker-reports/README-round10-op01-1404.md`
- New files: none
- Dependencies: none

#### Definition of Done
- [ ] The card's own reading returns `Ran 2 tests` and `OK`
- [ ] The recorded file names the adding commit
- [ ] Existing tests pass
- [ ] New tests cover the change
- [ ] Linting / CI passes

#### Edge cases
- If a test fails, record the failure verbatim; the verifier decides.

#### Test scenarios
- **Manual:** the recorded output equals a fresh run.

#### Dependencies
- Blocked by: none
- Blocks: nothing

---
### IMPL-16: The Node-precondition cause reads the same, and true, on the mandatory path

**Source:** docs/audits/operator-findings-20260827-1604-node-runtime-support.md#OP-02
**Severity/Priority:** medium
**Workstream:** J — the Node runtime prose
**Wave:** 1
**Reasoning tier:** standard
**Test baseline:** `Ran 2976 tests in 587.7s across 59 modules (2 failed)`, `python3 tools/concurrent_test_run.py`, measured at `d385ed7d2d880d0d32ea368d5ee23945c5dd8507`

#### Context

The precondition's cause is recorded two different ways, and the copy on the mandatory path is the false one. `CLAUDE.md:648-649` — mirrored byte-identically into `AGENTS.md` and `README.md` — states that "Node 26 changes the `node --test` reporter contract". Measured, that is not what bites: `check-node-coverage.js:96` already strips `ℹ` or `#` and `:108` accepts either prefix, so both reporters parse. `design-prototype/tools/README.md:84-86` records the real mechanism — later V8 versions change branch counters — and measurement confirms it: four source files drift downward between Node 22 and 26, and 32 recorded floors sit at exactly zero margin with `build-changelog.js` landing precisely on its floor. A wrong cause on the file every skill invocation reads is what let the constraint stand unexamined, and it points a reader at a mechanism that would survive any change to the real one. O

#### Reading at guide time

`python3 -c "import re,subprocess as s;t=s.run(['git','grep','-h','-A2','-F','Node 22 is mandatory','--','CLAUDE.md'],capture_output=True,text=True).stdout;m=re.search(r'Node 26 changes ([^.]+)\.',' '.join(t.split()));print(m.group(1) if m else 'NOT-FOUND')"` — run from the repository root.

Value at emission: ``NOT-FOUND``

#### What to do

1. Run the finding's reading; make `CLAUDE.md`'s Node-precondition sentence say the measured cause (the one `design-prototype/tools/README.md` records) and nothing else; keep the two copies byte-identical where the finding says they were mirrored.
2. Record the reading.

#### Scope
- Files: `CLAUDE.md`, `design-prototype/tools/README.md`
- New files: none
- Dependencies: none

#### Definition of Done
- [ ] The card's own reading returns its target
- [ ] `python3 -m unittest tests.test_version_consistency` exits 0
- [ ] Existing tests pass
- [ ] New tests cover the change
- [ ] Linting / CI passes

#### Edge cases
- `CLAUDE.md` is also edited by the integration writer (the context-budget sentence); touch only the Node sentence.

#### Test scenarios
- **Manual:** the reading.

#### Dependencies
- Blocked by: none
- Blocks: nothing

---
### IMPL-17: The Node gate refuses an unsupported major by name instead of skipping

**Source:** docs/audits/operator-findings-20260827-1604-node-runtime-support.md#OP-03
**Severity/Priority:** medium
**Workstream:** J — the Node runtime prose
**Wave:** 1
**Reasoning tier:** standard
**Test baseline:** `Ran 2976 tests in 587.7s across 59 modules (2 failed)`, `python3 tools/concurrent_test_run.py`, measured at `d385ed7d2d880d0d32ea368d5ee23945c5dd8507`

#### Context

On any major other than 22 the Node gate **degrades silently instead of refusing**. `executable-quality.test.js:33` computes `NODE_COVERAGE_RUNTIME_SUPPORTED` as an `=== 22` equality and `:775` consumes it as `skip:`, so the nested full-suite coverage run is simply not performed. Measured like-for-like: `npm run test` exits 0 on both majors with `tests 359`, `fail 0`, but Node 22 reports `skipped 5` and Node 26 reports `skipped 6`. A contributor on an ordinary host therefore sees a green Node suite that never exercised the coverage path, and "green" means two different things depending on which `node` happened to be first on `PATH` — the same class of defect as a gate whose exit code is read from the wrong command. Outcome: an unsupported runtime is an explicit, named refusal or an explicitly reported non-measurement, never a silent skip inside an otherwise green run.

#### Reading at guide time

`python3 -c "import re;t=open('design-prototype/tools/test/quality/executable-quality.test.js',encoding='utf-8').read();print(len(re.findall(r'skip:[^\n]*RUNTIME_SUPPORTED',t)))"` — run from the repository root.

Value at emission: ``0``

#### What to do

1. Run the finding's reading (`skip:` sites keyed on `RUNTIME_SUPPORTED`); where a skip remains, make the gate exit `NODE_COVERAGE_RUNTIME_UNSUPPORTED` by name as `CLAUDE.md` already describes; if the reading is already at its target, record it.
2. `npm run test` under Node 22 exits 0.

#### Scope
- Files: `design-prototype/tools/test/quality/executable-quality.test.js`
- New files: none
- Dependencies: none

#### Definition of Done
- [ ] The card's own reading returns `0`
- [ ] `npm run test` (Node 22 on PATH) exits 0
- [ ] Existing tests pass
- [ ] New tests cover the change
- [ ] Linting / CI passes

#### Edge cases
- The file is leaving with the design-prototype split; a minimal change, recorded.

#### Test scenarios
- **Manual:** the reading and the Node run.

#### Dependencies
- Blocked by: none
- Blocks: nothing

---
### IMPL-18: The tests-review report of this round is admitted at the boundary — an orchestrator card, recorded here so the round's scope names it

**Source:** docs/audits/operator-findings-20260906-1336-round-10-boundary-package.md#OP-01
**Severity/Priority:** medium
**Workstream:** A — the round's own measurement and the contract's prose
**Wave:** 1
**Reasoning tier:** standard
**Test baseline:** `Ran 2976 tests in 587.7s across 59 modules (2 failed)`, `python3 tools/concurrent_test_run.py`, measured at `d385ed7d2d880d0d32ea368d5ee23945c5dd8507`

#### Context

The operator asked for `/tests-review` beside this round (`D-27`) so the next round can optimise the suite and the gates. A fresh agent runs it in its own worktree during wave 1; its report is cherry-picked and committed at the round-10 boundary by the orchestrator. This card is the orchestrator's own, executed by no delegated writer: its evidence is the stage-table note and the report's commit.

#### Reading at guide time

`python3 -c "import pathlib;print({'tests_review_reports':[p.name for p in sorted(pathlib.Path('docs/audits').glob('tests-review-report-v*.md'))]})"` — run from the repository root.

Value at emission: ``{'tests_review_reports': ['tests-review-report-v1.md']}``

#### What to do

1. Orchestrator only: when the tests-review agent returns, cherry-pick its report commit onto `main` through the staged-role dispatcher, record its path and commit in the stage register's note column, and cite the report as a source for round 11.

#### Scope
- Files: `docs/cycle-state/review-cycle-delivery-20260904-2130-stages-20260904-2130.md`
- New files: none
- Dependencies: none

#### Definition of Done
- [ ] `ls docs/audits/tests-review-report-v*.md` lists the new report at the round's boundary commit
- [ ] The stage register names it
- [ ] Existing tests pass
- [ ] New tests cover the change
- [ ] Linting / CI passes

#### Edge cases
- If the agent's report fails the gate, the orchestrator records the refusal and the report waits.

#### Test scenarios
- **Manual:** the dispatcher exit status.

#### Dependencies
- Blocked by: none
- Blocks: nothing

---
### IMPL-19: The runner's cpu_seconds measures the child, not the orchestrator

**Source:** docs/audits/tests-review-report-v1.md#CR-01
**Severity/Priority:** medium
**Workstream:** K — the runner's own measurement
**Wave:** 1
**Reasoning tier:** standard
**Gate reader:** `tests/test_concurrent_test_run.py`
**Test baseline:** `Ran 2976 tests in 587.7s across 59 modules (2 failed)`, `python3 tools/concurrent_test_run.py`, measured at `d385ed7d2d880d0d32ea368d5ee23945c5dd8507`

#### Context

`run_module` brackets `subprocess.run()` with `time.process_time()`, which is the orchestrator's own CPU time; a child burning ~20 CPU-seconds records `cpu_seconds` about 0.003 (a ~4,000x undercount), reproduced live by the tests review. The field exists because `operator-findings-20260904-1133-retrospective-blind-spots.md` asked for the reading it does not give.

#### Reading at guide time

`python3 -c "import time,subprocess,sys;cpu_before=time.process_time();subprocess.run([sys.executable,'-c','sum(i*i for i in range(60000000))'],check=False);cpu_after=time.process_time();print('cpu_seconds recorded for a real CPU-bound child:',round(cpu_after-cpu_before,4))"` — run from the repository root.

Value at emission: ``cpu_seconds recorded for a real CPU-bound child: 0.0025``

#### What to do

1. Measure the child's CPU with `resource.getrusage(resource.RUSAGE_CHILDREN)` deltas around the `subprocess.run()` (user plus system), and record it as `cpu_seconds`; keep wall-clock as it is.
2. A test drives the runner over a fixture module that burns CPU in the child and asserts `cpu_seconds` is within a factor of the burned time; the old bracketing is the negative fixture.

#### Scope
- Files: `tools/concurrent_test_run.py`, `tests/test_concurrent_test_run.py`
- New files: none
- Dependencies: none

#### Definition of Done
- [ ] The card's own reading (the finding's own cell) returns its target
- [ ] `python3 -m unittest tests.test_concurrent_test_run` exits 0
- [ ] Existing tests pass
- [ ] New tests cover the change
- [ ] Linting / CI passes

#### Edge cases
- A child that forks its own children is counted by RUSAGE_CHILDREN once they are reaped; document the bound.

#### Test scenarios
- **Unit:** the CPU-burning fixture → within the factor; the old reading → far below.

#### Dependencies
- Blocked by: none
- Blocks: nothing

---
### IMPL-20: A declared test-level axis separates unit tests from process-forking ones

**Source:** docs/audits/tests-review-report-v1.md#CR-02
**Severity/Priority:** medium
**Workstream:** K — the runner's own measurement
**Wave:** 1
**Reasoning tier:** standard
**Test baseline:** `Ran 2976 tests in 587.7s across 59 modules (2 failed)`, `python3 tools/concurrent_test_run.py`, measured at `d385ed7d2d880d0d32ea368d5ee23945c5dd8507`

#### Context

The only declared axis is the `fast`/`wave`/`full` cost tier, which by its own documentation is not an architecture signal and mixes levels within one tier; the review's reproducible classification reads unit 676 (22.7%), integration 1,807 (60.7%), e2e 493 (16.6%) of 2,976 tests, with no declaration behind it.

#### Reading at guide time

`python3 -c "import re,sys,unittest,pathlib;ROOT=pathlib.Path('.').resolve();T=ROOT/'tests';CALL=re.compile(r'subprocess\.\w+\(');ENTRY=('concurrent_test_run.py','finding_guard.py','lifecycle_gate_dispatch.py','scratch_workspace.py','run-probes','ScratchWorkspace(');level=lambda p:(lambda L:(lambda sites:'e2e' if any(any(tok in '\n'.join(L[i:i+12]) for tok in ENTRY) for i in sites) else ('integration' if (sites or 'tempfile.TemporaryDirectory' in '\n'.join(L) or 'tempfile.mkdtemp' in '\n'.join(L)) else 'unit'))([i for i,l in enumerate(L) if CALL.search(l)]))(p.read_text(encoding='utf-8',errors='replace').splitlines());rows=[(p.stem, level(p)) for p in sorted(T.glob('test_*.py'))];sys.path.insert(0,'.');ldr=unittest.TestLoader();counts={lvl: sum(ldr.loadTestsFromName('tests.'+stem).countTestCases() for stem,l in rows if l==lvl) for lvl in ('unit','integration','e2e')};g=sum(counts.values());print({k:(v,round(100*v/g,1)) for k,v in counts.items()}, 'total', g, 'modules', len(rows))"` — run from the repository root.

Value at emission: ``{'unit': (676, 22.7), 'integration': (1807, 60.7), 'e2e': (493, 16.6)} total 2976 modules 59``

#### What to do

1. Add a declared level marker beside `gate_scope` (`test_level("unit")`, `"integration"`, `"e2e"`) carried by a test or its `TestCase`, with the rule that an undeclared test reads as `integration` (never as unit) so an incomplete migration is safe.
2. The runner prints a level census per module beside its record block; a test pins the census reader.
3. Declare the level on the modules the review classified as e2e (the ones that fork a real process) — the census is the deliverable, a re-tiering is not.

#### Scope
- Files: `tests/gate_scope.py`, `tests/test_gate_scope.py`, `tools/concurrent_test_run.py`, `tests/test_concurrent_test_run.py`
- New files: none
- Dependencies: none

#### Definition of Done
- [ ] The card's own reading (the finding's own cell) returns its target
- [ ] `python3 -m unittest tests.test_gate_scope tests.test_concurrent_test_run` exits 0
- [ ] Existing tests pass
- [ ] New tests cover the change
- [ ] Linting / CI passes

#### Edge cases
- No test moves between lanes: this card declares, it does not re-tier.

#### Test scenarios
- **Unit:** the marker on a TestCase and on a test; the undeclared default; the census output.

#### Dependencies
- Blocked by: none
- Blocks: nothing

---

## New Patterns This Guide Introduces

| Pattern | Created by | Location | Used by |
|---------|-----------|----------|---------|
| One whole-tree per round | IMPL-1 | `start-impl/SKILL.md`, `references/worker-execution-protocol.md` | every round in every target repository |
| Prospective reader boundaries at the staged gate's coverage | IMPL-3 | the two reserved modules | the whole-tree verdict |
| `close --prune` | IMPL-4 | `tools/codex_wave.py` | every round's close |
| Pre-commit capture check | IMPL-5 | `tools/lifecycle_gate_dispatch.py` | every `--then-commit` |

**Note:** Cards that CREATE patterns must be implemented BEFORE cards that USE them. The execution plan below reflects this.

---

## Execution plan

Resolve runtime and workspace mode per `references/runtime-execution.md`. Compose by ownership and
dependencies first; split by tier/profile only when the launch call requires it. All waves remain
inside this guide's initial `/start-impl` attempt and do not consume `delivery_round`. That
attempt's fresh verify completes one round; a dirty exact repair starts the next one. Each agent
owns its listed files, and no agent line carries a tier range.

### Guide execution wave 1 (parallel)
- **Agent 1 — Workstream A: the round's own measurement and the contract's prose** — IMPL-1, IMPL-2, IMPL-4, IMPL-11, IMPL-18 — files: `start-impl/SKILL.md`, `references/worker-execution-protocol.md`, `references/runtime-execution.md`, `tools/codex_wave.py`, `tests/test_codex_wave.py`, `tests/test_runtime_execution_contract.py`, `tests/test_lightweight_contract.py`, `docs/cycle-state/review-cycle-delivery-20260904-2130-stages-20260904-2130.md` — complexity: L — reasoning: standard
- **Agent 2 — Workstream B: the reserved readers** — IMPL-3 — files: `tests/test_report_content_contract.py`, `tests/test_gate_reader_scope_contract.py` — complexity: L — reasoning: standard
- **Agent 3 — Workstream C: the dispatcher** — IMPL-5 — files: `tools/lifecycle_gate_dispatch.py`, `tests/test_lifecycle_gate_dispatch.py` — complexity: M — reasoning: standard
- **Agent 4 — Workstream D: the walkthrough skill** — IMPL-6, IMPL-9 — files: `guide-me/SKILL.md`, `tests/test_skill_behaviour.py`, `docs/cycle-state/worker-reports/README-round10-eff01.md` — complexity: M — reasoning: standard
- **Agent 5 — Workstream E: the effects rubric and its readers** — IMPL-7, IMPL-8, IMPL-10 — files: `references/review-lifecycle.md`, `tests/test_falsifiable_card_contract.py` — complexity: L — reasoning: standard
- **Agent 6 — Workstream I: the guard's fence rule** — IMPL-13 — files: `references/finding_guard.py`, `tests/test_finding_guard.py` — complexity: M — reasoning: standard
- **Agent 7 — Workstream J: the Node runtime prose** — IMPL-16, IMPL-17 — files: `CLAUDE.md`, `design-prototype/tools/README.md`, `design-prototype/tools/test/quality/executable-quality.test.js` — complexity: M — reasoning: standard
- **Agent 8 — Workstream K: the runner's own measurement** — IMPL-19, IMPL-20 — files: `tools/concurrent_test_run.py`, `tests/test_concurrent_test_run.py`, `tests/gate_scope.py`, `tests/test_gate_scope.py` — complexity: M — reasoning: standard

### Guide execution wave 2 (sequential; after wave 1)
- Relation forced by: a card's artifact is read by files a sibling rewrites — `IMPL-12`'s new implementation report is gated by the readers `IMPL-3` moves in wave 1, so it is written against their final text; `IMPL-14` and `IMPL-15` record readings that wave 1 does not move and ride with it.
- **Agent 9 — Workstream H: historical delivery evidence** — IMPL-12, IMPL-14, IMPL-15 — requires: Workstream B — files: `docs/impl-guides/`, `docs/cycle-state/worker-reports/README-round10-op04-2119.md`, `docs/cycle-state/worker-reports/README-round10-op01-1404.md` — complexity: M — reasoning: standard

### Integration (after the last wave) — the integration writer
- Re-record the context budget (`python3 <resolved-toolkit>/tools/context_budget_rerecord.py apply`, then `check`), run `./install.sh`, take the whole-tree verdict once at the round's result commit (this guide's own `IMPL-1`) and diff its record-set block against the previous result commit's, cherry-pick the tests-review report (`IMPL-18`), and close each wave through `tools/codex_wave.py close` and `close --integration` when the wave ran on Codex.

| Guide execution wave | Agents | Cards | Complexity | Reasoning | Start profile | Dependencies | Target repository | Fast lane | Wave lane | Full lane |
|-------|--------|-------|------------|-----------|---------------|---------------|--------------------|-----------|-----------|-----------|
| 1 | 8 | 17 | L | standard | default | none | `/Users/botmateusz/workspaces/claude/claude-skills` | `full — references/gate-depth.md admits no gate point below full` | `full — references/gate-depth.md admits no gate point below full` | `python3 tools/concurrent_test_run.py` |
| 2 | 1 | 3 | M | standard | default | wave 1 | `/Users/botmateusz/workspaces/claude/claude-skills` | `full — references/gate-depth.md admits no gate point below full` | `full — references/gate-depth.md admits no gate point below full` | `python3 tools/concurrent_test_run.py` |

The three lane cells are the target repository's own declaration, read rather than invented:
`references/gate-depth.md` admits no gate point below `full` for this repository, so both shallower
lanes record `full` with that reason, and the full lane is the published runner.

## Handoff
- Source: `docs/audits/operator-findings-20260906-1336-round-10-boundary-package.md`
- Scope: `docs/audits/operator-findings-20260906-1336-round-10-boundary-package.md#OP-01`, `docs/audits/operator-findings-20260906-1336-round-10-boundary-package.md#OP-02`, `docs/audits/operator-findings-20260906-1336-round-10-boundary-package.md#OP-03`, `docs/audits/operator-findings-20260906-1336-round-10-boundary-package.md#OP-04`, `docs/impl-guides/delivery-chain-live-impl-guide-20260819-1109-verify-report-20260819-1707.md#IV-02`, `docs/audits/operator-findings-20260906-1336-round-10-boundary-package.md#OP-05`, `docs/audits/operator-findings-20260906-1336-round-10-boundary-package.md#OP-06`, `docs/impl-guides/operator-findings-20260906-0828-round-8-boundary-package-impl-guide-20260906-0836-verify-report-20260906-0948-impl-guide-20260906-1013-verify-report-20260906-1118.md#IV-01`, `docs/impl-guides/operator-findings-20260906-0828-round-8-boundary-package-impl-guide-20260906-0836-verify-report-20260906-0948-impl-guide-20260906-1013-verify-report-20260906-1118.md#IV-02`, `docs/audits/outcome-review-operator-findings-20260905-1922-delegation-routing-and-admission-coverage-20260905-2357.md#EFF-01`, `docs/impl-guides/delivery-chain-live-impl-guide-20260819-1109-verify-report-20260819-1707.md#IV-01`, `docs/impl-guides/merged-review-v4-impl-guide-20260831-1102-verify-report-20260831-1733.md#IV-01`, `docs/impl-guides/code-review-report-v12-impl-guide-20260805-1022-verify-report-20260805-1147-impl-guide-20260805-1152-verify-report-20260805-1301.md#IV-09`, `docs/impl-guides/code-review-report-v12-impl-guide-20260805-1022-verify-report-20260805-1147.md#IV-05`, `docs/audits/operator-findings-20260806-2119.md#OP-04`, `docs/audits/operator-findings-20260814-1404-probe-worktree-correction-and-bloat-proof.md#OP-01`, `docs/audits/operator-findings-20260827-1604-node-runtime-support.md#OP-02`, `docs/audits/operator-findings-20260827-1604-node-runtime-support.md#OP-03`, `docs/audits/tests-review-report-v1.md#CR-01`, `docs/audits/tests-review-report-v1.md#CR-02`
- State: `planned`
- Evidence: `uncommitted`
- Next: `/start-impl docs/impl-guides/operator-findings-20260906-1336-round-10-boundary-package-impl-guide-20260906-1410.md`
