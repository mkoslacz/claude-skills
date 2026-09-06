*plumbrule v13.0.0*

# Operator findings — round-10 boundary package: one whole-tree per round, the wave-close text moved, prospective readers, pruning by rule, the dispatcher's pre-commit capture check, and guide-me headings

**Generated:** 2026-09-06 13:36:00 CEST
**Toolkit version:** 13.0.0
**Source:** the operator's guide-me answers of 2026-09-06 12:05 (`D1-B` "w tym wszystko co najmniej medium co wyniknęło z wczoraj i dzisiaj i wszystkie awarie cyklu", `D5-A`, `D6-A`, `D8-A`, the remark on headings, and the test-scope rule "agenci w falach powinni robić tylko celowane testy i modułowe, nigdy całość … przy integracji wszystkich fal danej rundy robisz cały zestaw testów"), recorded as `D-20`..`D-27` in `docs/cycle-state/review-cycle-delivery-20260904-2130-decisions-20260904-2130.md`; the failure register rows `F-31`, `F-32`; admitted by `add-to-cycle` at the phase machine's `blocked` reading (scope gate). Specification: `docs/specs/round-10-boundary-package-20260906-1336.md`.
**Target:** /Users/botmateusz/workspaces/claude/claude-skills

Rounds 8 and 9 delivered and verified every card of their packages. What remains for round 10 is the operator's own answers of 12:05: how a round measures itself (one whole-tree per round), where the wave-close text lives, that the two reserved readers look only forward, that writer worktrees are pruned by rule, that the dispatcher checks its capture output before it commits, and that a walkthrough heading never looks pre-chosen. Six findings; the round's other cards cite existing refs (the round-9 IVs, the round-5 outcome review's `EFF-01`, the nine `worth a closer look` refs) and mint nothing here.

## Brief coverage

| Brief ID | Operator requirement | Evidence | Findings |
|---|---|---|---|
| B-01 | "agenci w falach powinni robić tylko celowane testy i modułowe, nigdy całość … przy integracji wszystkich fal danej rundy robisz cały zestaw testów … dla każdego repo" (`D-17`, `D-27`) | E-01, E-02 | OP-01 |
| B-02 | `D6-A` — move the wave-close text out of `start-impl/SKILL.md` (`D-24`) | E-01, E-03 | OP-02 |
| B-03 | `D5-A` — the two reserved modules become prospective (`D-23`, closes `F-31`'s question) | E-01, E-04 | OP-03 |
| B-04 | `D8-A` — prune writer worktrees and harness branches by rule (`D-24`) | E-01, E-05 | OP-04 |
| B-05 | "wszystkie awarie cyklu" — `F-32`, the dispatcher's post-commit capture refusal | E-06 | OP-05 |
| B-06 | "wygląda jakby już była wybrana opcja A" — the walkthrough heading (`D-27`) | E-07 | OP-06 |

## Research evidence

| Evidence ID | Kind | Exact source | Reading / boundary | Status | Supports |
|---|---|---|---|---|---|
| E-01 | operator | this conversation, 2026-09-06 12:05 (the quotations in **Source**), recorded as `D-20`..`D-27` | the answers as worded | observed | B-01–B-04, B-06 |
| E-02 | local | `start-impl/SKILL.md` step 6 and `references/worker-execution-protocol.md`, read by the OP-01 cell | both carry "The whole-tree run is the gate that decides a wave"; round 7 ran the whole tree four times (5–10 min each) before the verifier's fifth | observed | OP-01 |
| E-03 | runtime | `tools/skill_payload_budget.py` and the OP-02 cell at emission | `start-impl` 43,814 B against 43,900 B (86 B headroom); `references/runtime-execution.md` carries no `close --integration` invocation | observed | OP-02 |
| E-04 | runtime | the OP-03 cell at emission; the round-9 whole-tree `Failing records:` block | both modules red: 11 records in `tests.test_report_content_contract`, 1 in `tests.test_gate_reader_scope_contract`, every subject a committed artifact; `F-31` showed the staged gate structurally cannot see a committed-corpus reader's offence | observed | OP-03 |
| E-05 | runtime | the pruning classification of 2026-09-06 (`scratchpad/round10/worktree-classes.txt`, `branch-classes.txt`) | 48 worktrees: 15 ancestors, 32 patch-equivalent (`git cherry`), 1 unique; 91 branches: 28 ancestors, 62 patch-equivalent, 1 unique; pruned by hand under `D8-A`; no rule performs it | observed | OP-04 |
| E-06 | register | `F-32`; `tools/lifecycle_gate_dispatch.py` `_commit_gated_plan`, read by the OP-05 cell | the capture output is opened exclusively after the commit; a stale file from a refused attempt made the commit stand without its capture | observed | OP-05 |
| E-07 | local | `guide-me/SKILL.md` line 93 (`### D1-A — what is being decided, in one line`), read by the OP-06 cell | the template heads a block with its first option's code | observed | OP-06 |

## Conflicts

None.

## Assumptions

| Assumption ID | Hypothesis | Origin | Validation | Material? | Status |
|---|---|---|---|---|---|
| A-01 | "nigdy całość (chyba że jest realny zapisany powód dla danego taska)" means the card records the reason in its own text and the wave's report names it | E-01 wording | the OP-01 card's sentence | no — the exception is recorded either way | non-material |
| A-02 | the reserved readers' forward boundary is the staged-role gate's coverage of their role, not a hand-picked commit | E-04; `F-31` | the OP-03 card measures the commit per reader class | no — the card records the commit it derives | non-material |

## Gate decisions

| Gate | Evidence | Decision | Status |
|---|---|---|---|
| `G-TARGET` | **Target** above | this repository | cleared |
| `G-ACCEPTANCE` | every `OP-nn` carries an executable `Read how` with its value at emission | independently checkable | cleared |
| `G-REFERENCE` | E-02–E-07 read at emission | nothing missing or stale | not-triggered |
| `G-INJECTION` | no read material addresses the agent | — | not-triggered |
| `G-CONFLICT` | none | — | not-triggered |
| `G-EVIDENCE` | every finding rests on observed rows | no prior carries a finding | cleared |
| `G-WEB` | `Web: skip` | no primary web source required | not-triggered |
| `G-DECISION` | A-01, A-02 non-material; every walkthrough decision recorded | no scope chosen by preference | cleared |

## Findings

| ID | Sev | Area | Finding |
|---|---|---|---|
| OP-01 | medium | `start-impl/SKILL.md` step 6, `references/worker-execution-protocol.md`, the implementation-report template's `Final tests` | **A round runs the whole test suite once per wave plus once in the verifier, so a four-wave round pays five whole-tree runs (E-02); the operator's rule is targeted and module tests in the waves and one whole-tree at the round's final integration, for every target repository (`D-17`).** Repair shape: the wave's verdict of record is the cards' named modules plus the wave gate; the whole-tree command runs once at the last integration commit unless a card records a reason; the sentence "The whole-tree run is the gate that decides a wave" leaves both files; `Final tests` names one run; the record-set block attributes a late regression; a reader pins the sentences. |
| OP-02 | medium | `start-impl/SKILL.md` step 6, `references/runtime-execution.md` `### Generated round inputs`, `tests/test_runtime_execution_contract.py` | **`start-impl/SKILL.md` sits 86 B under its payload target because the wave-close description lives there instead of in the contract (E-03).** Repair shape: the `close` and `close --integration` invocations and their ordering move to `### Generated round inputs`; step 6 keeps one sentence naming them; the `proceed` anchor tuple is re-derived in the same card; headroom exceeds 1,000 B. |
| OP-03 | high | `tests/test_report_content_contract.py`, `tests/test_gate_reader_scope_contract.py` — the reader classes whose subjects include committed violating artifacts | **Two modules are red on every run over immutable artifacts (12 records, E-04), so every `Final tests` reads "(2 failed)" and a new regression is visible only by diffing the record block (`F-31`).** Repair shape (`D5-A`): each such reader class moves its rule commit forward to the first commit at which the staged-role gate ran it over every new artifact of its role — a post-rule violation then cannot exist — and records the artifacts that became pre-rule in its pre-rule floor; no baseline file, no rule widened; both modules exit 0. |
| OP-04 | medium | `references/runtime-execution.md`, `tools/codex_wave.py`, `tests/test_codex_wave.py` | **Writer worktrees and harness branches accumulate with no rule (48 worktrees and 91 branches before this round, all but one pair equivalent to `main`, E-05).** Repair shape (`D8-A`): the contract says which are removed after the round's verification commit (ancestor or patch-equivalent) and which are kept (unique, named); `codex_wave.py close --prune` performs it and prints what it kept; a fixture test drives it. |
| OP-05 | medium | `tools/lifecycle_gate_dispatch.py` `_commit_gated_plan` | **The dispatcher commits first and opens its capture output second, so a stale capture file leaves the commit standing without its capture (`F-32`, E-06).** Repair shape: refuse with a named reason before the gate plan when the capture output exists; keep the post-commit refusal for genuine failures; a test for both. |
| OP-06 | medium | `guide-me/SKILL.md` Step 4 template | **A decision block's heading carries its first option's code (`### D1-A — …`), so every block reads as already decided (E-07).** Repair shape: the heading carries the decision number alone; codes stay in the `Code:` line and the table; the parser text is unchanged; a reader pins the heading form. |

## Expected effects

Every cell reaches its observable through substrings and bounded regexes over tracked files, or an exact run of the two modules; each proxy declares its negative control executed at emission. No cell carries a bar or a backtick character.

| Finding | Observable | Read how | Value at emission |
|---|---|---|---|
| `docs/audits/operator-findings-20260906-1336-round-10-boundary-package.md#OP-01` | whether `start-impl/SKILL.md` says the whole tree runs once at the round's final integration and whether the per-wave whole-tree sentence is gone from both files | ``python3 -c "import pathlib;s=pathlib.Path('start-impl/SKILL.md').read_text();w=pathlib.Path('references/worker-execution-protocol.md').read_text();print({'start_impl_takes_the_whole_tree_once_at_the_final_integration':any(p in s for p in ('once, at the round','once at the round','once per round')),'wave_verdict_no_longer_whole_tree_per_wave':('The whole-tree run is the gate that decides a wave' not in s) and ('The whole-tree run is the gate that decides a wave' not in w),'control_start_impl_read':len(s)>40000})"`` — proxy: substrings over the two files; negative control: `references/version-display.md` in place of `start-impl/SKILL.md` → ``{'start_impl_takes_the_whole_tree_once_at_the_final_integration': False, 'wave_verdict_no_longer_whole_tree_per_wave': True}`` (the first key) | ``{'start_impl_takes_the_whole_tree_once_at_the_final_integration': False, 'wave_verdict_no_longer_whole_tree_per_wave': False, 'control_start_impl_read': True}`` |
| `docs/audits/operator-findings-20260906-1336-round-10-boundary-package.md#OP-02` | whether `start-impl/SKILL.md` has more than 1,000 B of headroom under `TARGET_BYTES` and whether the contract carries the `close --integration` invocation | ``python3 -c "import pathlib,re;s=pathlib.Path('start-impl/SKILL.md').read_bytes();t=pathlib.Path('tools/skill_payload_budget.py').read_text();m=re.search(r'TARGET_BYTES = ([0-9_]+)',t);target=int(m.group(1).replace('_',''));r=pathlib.Path('references/runtime-execution.md').read_text();print({'start_impl_headroom_over_1000_bytes':target-len(s)>1000,'runtime_execution_carries_the_close_integration_invocation':'close --integration' in r,'control_target_read':target>40000})"`` — proxy: a byte count against the tool's own constant and a substring; negative control: `references/version-display.md` in place of the contract → ``{'runtime_execution_carries_the_close_integration_invocation': False}`` | ``{'start_impl_headroom_over_1000_bytes': False, 'runtime_execution_carries_the_close_integration_invocation': False, 'control_target_read': True}`` |
| `docs/audits/operator-findings-20260906-1336-round-10-boundary-package.md#OP-03` | whether the two reserved modules exit 0 | ``python3 -c "import subprocess;a=subprocess.run(['python3','-m','unittest','-q','tests.test_gate_reader_scope_contract'],capture_output=True,text=True);b=subprocess.run(['python3','-m','unittest','-q','tests.test_report_content_contract'],capture_output=True,text=True);print({'gate_reader_scope_module_green':a.returncode==0,'report_content_module_green':b.returncode==0,'control_both_modules_ran':('Ran ' in a.stderr) and ('Ran ' in b.stderr)})"`` — exact: the two modules run in-process, no proxy | ``{'gate_reader_scope_module_green': False, 'report_content_module_green': False, 'control_both_modules_ran': True}`` |
| `docs/audits/operator-findings-20260906-1336-round-10-boundary-package.md#OP-04` | whether the contract names the pruning rule beside the verification commit and whether the close tool has a `--prune` step | ``python3 -c "import pathlib,re;r=pathlib.Path('references/runtime-execution.md').read_text();w=pathlib.Path('tools/codex_wave.py').read_text();print({'contract_names_the_pruning_rule':any(re.search(r'prun[^.]{0,240}'+w,r) for w in ('verification commit','patch-equivalent')),'close_tool_has_a_prune_step':'--prune' in w,'control_tool_read':'close' in w})"`` — proxy: a bounded regex over the contract and a substring over the tool; negative control: `references/version-display.md` in place of both → ``{'contract_names_the_pruning_rule': False, 'close_tool_has_a_prune_step': False}`` | ``{'contract_names_the_pruning_rule': False, 'close_tool_has_a_prune_step': False, 'control_tool_read': True}`` |
| `docs/audits/operator-findings-20260906-1336-round-10-boundary-package.md#OP-05` | whether `_commit_gated_plan` checks the capture output's existence before the commit, against the post-commit refusal that exists today | ``python3 -c "import pathlib;t=pathlib.Path('tools/lifecycle_gate_dispatch.py').read_text();i=t.index('def _commit_gated_plan');f=t[i:];j=f.index('capture failed after commit');print({'dispatcher_refuses_an_existing_capture_output_before_the_commit':('exists()' in f[:j]) and ('capture_output' in f[:j]),'control_post_commit_refusal_present':'capture failed after commit' in f})"`` — proxy: substrings over the function's text before its post-commit refusal; negative control: `tools/tier_honouring.py` in place of the dispatcher → ``{'control_post_commit_refusal_present': False}`` | ``{'dispatcher_refuses_an_existing_capture_output_before_the_commit': False, 'control_post_commit_refusal_present': True}`` |
| `docs/audits/operator-findings-20260906-1336-round-10-boundary-package.md#OP-06` | whether the `guide-me` template heads a block with the decision number alone | ``python3 -c "import pathlib;g=pathlib.Path('guide-me/SKILL.md').read_text();print({'heading_template_carries_no_option_code':('### D1 — ' in g) and ('### D1-A — ' not in g),'control_skill_read':len(g)>5000})"`` — proxy: two substrings over the skill; negative control: `impl-verify/SKILL.md` in place of the skill → ``{'heading_template_carries_no_option_code': False}`` | ``{'heading_template_carries_no_option_code': False, 'control_skill_read': True}`` |

## Execution preview

| Finding | What changes | How success is checked | Evidence / assumption | Out of scope |
|---|---|---|---|---|
| OP-01 | two contract sentences, the report template's `Final tests`, a reader | the OP-01 keys turn `True`; the round-10 report names one whole-tree run | E-02; A-01 | the verifier's own whole-tree run |
| OP-02 | the wave-close text moves; the anchor tuple re-derived | the OP-02 keys turn `True` | E-03 | the payload target itself |
| OP-03 | rule commits moved forward per reader class; pre-rule floors re-recorded | the OP-03 keys turn `True`; the `Failing records:` block empty | E-04; A-02 | widening any rule; a baseline file |
| OP-04 | one contract paragraph; `close --prune`; a fixture test | the OP-04 keys turn `True` | E-05 | the unique worktree and branch kept by hand this round |
| OP-05 | one pre-commit check and its test | the OP-05 key turns `True`, control unchanged | E-06 | the capture format |
| OP-06 | the template heading; a reader | the OP-06 key turns `True` | E-07 | the parser |

## Handoff
- Source: `operator answers of 2026-09-06 12:05 (D-20..D-27), register rows F-31, F-32; admitted through add-to-cycle at the round-9 boundary; specification docs/specs/round-10-boundary-package-20260906-1336.md`
- Scope: `OP-01`, `OP-02`, `OP-03`, `OP-04`, `OP-05`, `OP-06`
- State: `reviewed`
- Evidence: `86218b877a5dce3b6ca98b7fb84985487129b7f3`; every reading and every negative control above executed at emission on that commit; the round-9 verification `docs/impl-guides/operator-findings-20260906-0828-round-8-boundary-package-impl-guide-20260906-0836-verify-report-20260906-0948-impl-guide-20260906-1013-verify-report-20260906-1118.md` (`8551dde`); the decision report `docs/audits/operator-decisions-20260906-1201-round-9-walkthrough.md` (`8c05401`); register rows `D-20`..`D-27` (`2bea1a6`) and `F-31`, `F-32`; the pruning classification and the design-prototype split recorded in `D-24`, `D-25`
- **What must not be built:** not a baseline file for the reserved modules; not a widened rule; not a per-wave whole-tree exception without a recorded reason; not an alias or translation anywhere; not an edit of any committed artifact.
- **What must not be lost:** the operator's test-scope rule applies to every target repository, not this one; the pruning rule keeps and names what is unique; `F-31` and `F-32` are the last uncarded failure-register rows.
- Next: `/impl-guide docs/audits/operator-findings-20260906-1336-round-10-boundary-package.md medium`
