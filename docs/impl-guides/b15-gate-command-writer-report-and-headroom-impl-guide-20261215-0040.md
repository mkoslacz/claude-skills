# Implementation guide — B-15 gate-command guard, writer report gate, pre-close sequence, Codex verifier floor and orchestration headroom

**Toolkit version:** 16.12.90
**Source:** `docs/audits/operator-findings-20261214-2335-b15-gate-command-writer-report-and-headroom.md`
**Generated:** 2026-12-15 00:40:00 CET
**Severity filter:** low
**Start profile:** default
**Goal doc:** `docs/impl-guides/b15-gate-command-writer-report-and-headroom-impl-guide-20261215-0040-goal.md`
**First guide:** `docs/impl-guides/b15-gate-command-writer-report-and-headroom-impl-guide-20261215-0040.md`
**Parent cycle:** `docs/impl-guides/review-cycle-delivery-20261215-0010.md`
**Acceptance sweep:** none

## Triage notes

All five findings clear the `low` floor. The specification is `docs/specs/b15-gate-command-writer-report-and-headroom-20261214-2335.md`. Its B-06 boundary applies to every writer. One initial attempt covers all five cards within 5 rounds and a two-observation stall window.

| Finding | Disposition | Route and reason |
|---|---|---|
| OP-01 | IMPL-1, bare shell operators refused in `--gate-command` | `standard/default`. The source fixes the token set, the admitted shell wrappers, both refusal codes and where the shared validator lives. Fixtures can observe every shape. |
| OP-02 | IMPL-2, native writer workstream report required before retention | `standard/default`. It reuses the existing report reader at one named call site. The refusal and the fixture behaviour are deterministic. |
| OP-03 | IMPL-3, contradictory per-agent reservation step removed | `standard/default`. One reference edit and one structural assertion. |
| OP-04 | IMPL-4, `no-manual-verifier-uplift` codified | `standard/default`. Verification-routing guidance never drops below `standard`. `protected_pair` stays unchanged. |
| OP-05 | IMPL-5, enumerated behaviour-preserving removals | `standard/default`. The removals are listed and measured on the card. It ends Agent 1's sequence because its reading measures bytes IMPL-1 and IMPL-2 write. |

### Lineage and attempts

At `e2d2159ca1f0f97b815819f70e168cc74a1f6836`, `python3 references/finding_guard.py open --root .` lists 83 open refs. The five source refs are `unplanned`. The exact context packet for the five refs built and verified, and the source and specification were still read in full. No other open ref asks for these changes.

- Gate-command shell operators have zero prior attempts. `--gate-command` was added for foreign targets, and no guide has carded operator refusal.
- The native writer report gate has zero prior attempts. `_worker_failures` reads the report only for blocked-worker recovery.
- The pre-close step 4 contradiction and the Codex verifier uplift each have zero prior attempts.
- Orchestration headroom has zero attempted cycles. The 2026-12-07 debloat cycle (`docs/audits/operator-findings-20261207-1741-debloat-rare-mechanisms.md`) closed every finding it named, so it converged and counts zero. The 4,420,000 B cap was set by an operator authorization recorded beside the constant.
- No subject has two consecutive paperwork cycles. No decision, ratification, rejection or `landed` proposal is pending.

### Common boundaries

Work only in `/Users/botmateusz/workspaces/claude/claude-skills-b15` on `claude/b15-gate-command-writer-report-and-headroom-20261214`. No merge to `main`, no `./install.sh`, no `version.txt` or `CHANGELOG.md` edit, no push, tag or release. Keep every `SKILL.md` at most 48,000 B with zero `python3 tools/skill_payload_budget.py` warnings. Bring orchestration code to at most 4,380,000 B while `ORCHESTRATION_CODE_CAP_BYTES` stays `4_420_000`. `tools/evidence_retention.py::work_root` and its primary-checkout contract (v38 CR-02) stay byte-identical.

Delete or weaken no test or assertion. A fixture may change only its input data. Lower no coverage floor and add no state store. Any new text matcher declares a finite shape list.

Residual risk, not carded: OP-01 admits every explicit shell invocation, so `sh -c 'npm test' && npm run build` passes. Its trailing tokens become the shell's positional parameters and the build never runs. A later finding may address it.

### Baseline and measurements

The published runner counted 7,434 tests across 195 modules with `tools/plumbrule-env python3 tools/host_gate_lock.py run --lock-class heavy -- python3 tools/concurrent_test_run.py` at `e2d2159ca1f0f97b815819f70e168cc74a1f6836`. It exited 1. The only failing records were in `tests.test_host_gate_lock`: `ERROR` `test_an_interrupted_waiter_leaves_the_holder_holding`, `ERROR` `test_fifo_survives_cancelled_and_dead_waiters_and_an_independent_light_gate` (both `TimeoutExpired` after 180 s) and `FAIL` `test_a_protected_gate_measurement_is_serialized_and_a_reading_is_not`. That run held the heavy lock around the whole suite. Integration compares its own failing-record set with this one and names every difference.

Each source command ran verbatim with exit 0 at that base and reproduced its emission value: OP-01 `False False`, OP-02 `False False`, OP-03 `True`, OP-04 `False`, OP-05 `True False`. `python3 tools/skill_payload_budget.py` reported a largest skill of 47,484 B (`impl-verify`) and orchestration code of 4,414,199 B against the 4,420,000 B cap. The review and delivery context families measured 194,515 B of 214,000 B and 240,536 B of 266,000 B.

A throwaway prototype of the OP-02 check ran in a scratch clone. It reddened 18 tests, all in `tests/test_wave_driver.py`, `tests/test_wave_driver_2.py` and `tests/test_wave_driver_routes.py`, through native-writer fixture replies such as `"completed"`. The other failures in that clone also reproduced without the prototype; they come from its scratch location (`DELEGATED_RUN_NOT_DURABLE`).

## Cards

### IMPL-1: Refuse bare shell operators in `--gate-command` on both final-close CLIs

**Source:** `docs/audits/operator-findings-20261214-2335-b15-gate-command-writer-report-and-headroom.md#OP-01`
**Severity/Priority:** high
**Workstream:** A — gate command, writer report and orchestration headroom
**Wave:** 1
**Reasoning tier:** standard
**Critical business path:** none — `docs/plumbrule/critical-paths.md`
**Test baseline:** 7,434 tests across 195 modules, `tools/plumbrule-env python3 tools/host_gate_lock.py run --lock-class heavy -- python3 tools/concurrent_test_run.py` at `e2d2159ca1f0f97b815819f70e168cc74a1f6836`, exit 1 with three `tests.test_host_gate_lock` records only. Timings unmeasured.

#### Context

`close-round --gate-command` parses with `type=shlex.split` in `tools/wave_driver.py`. `codex_wave.py close --gate-command` takes `nargs=argparse.REMAINDER` and passes it to `close_steps`. Neither runs a shell, so a bare `&&` becomes a literal argument of the first program. In `displayer-6f`, `node gen.js && npm test && npm run build` ran only `node gen.js`, exited 0 with a 34-byte log and closed `ok`.

#### Reading at guide time

`docs/audits/operator-findings-20261214-2335-b15-gate-command-writer-report-and-headroom.md#OP-01` — Read how: `python3 -c "import subprocess as S,sys;p1=S.run([sys.executable,'tools/wave_driver.py','close-round','1','r','--final','--gate-command','node gen.js && npm test'],capture_output=True,text=True);p2=S.run([sys.executable,'-c','import sys;sys.path.insert(0,\".\");from tools import codex_wave as C;C.close_steps(integration=True,final=True,target_gate=[\"node\",\"gen.js\",\"&&\",\"npm\",\"test\"])'],capture_output=True,text=True);p3=S.run([sys.executable,'-c','import sys;sys.path.insert(0,\".\");from tools import codex_wave as C;C.close_steps(integration=True,final=True,target_gate=[\"sh\",\"-c\",\"node gen.js && npm test\"])'],capture_output=True,text=True);parts=p1.stderr.strip().split(':',2);print(p1.returncode!=0 and len(parts)>1 and parts[1].strip()=='WAVE_DRIVER_GATE_COMMAND',p2.returncode!=0 and p3.returncode==0)"` — from the toolkit root

Value at emission: `False False` at `9fb91757`; target: `True True`

Reading subject: `tools/wave_driver.py` and `tools/codex_wave.py`.

#### What to do

1. In `tools/wave_driver.py` add one pure shared validator, `validate_gate_command`, beside `require_gate_command_for_root`. It returns the first bare operator token of a parsed argv, or nothing, and raises no code of its own. A bare operator is an argv element exactly equal to `&&`, `||`, `;`, `|`, `|&`, `&`, `>`, `>>`, `<`, `<<`, `<<<`, `2>&1`, `1>&2`, `&>` or `&>>`. An explicit shell invocation is admitted. Its first element is `sh`, `bash`, `zsh`, `/bin/sh`, `/bin/bash` or `/bin/zsh`, or `/usr/bin/env` followed by one of `sh`, `bash` or `zsh`. Option tokens follow up to the first one carrying `c`, either `-c` or a combined cluster such as `-lc` or `-ec`. An `o` in a cluster consumes the next token as its argument, as in `-euo pipefail -c`. Tokens from the script operand on are not scanned. An operator before that `-c` still refuses.
2. Make `close-round` refuse before `_records_root` provisions the waves root and before any clone or gate. Check right after argument parsing in `main` and again at the top of `close_round` for in-process callers. Raise `WaveDriverError` with `WAVE_DRIVER_GATE_COMMAND:` naming the token and the first program. End the message with a `next_step` route that re-runs `close-round` with `--gate-command "sh -c '<command && command>'"`, keeping `; ` and `. ` out of the route. The CLI then prints `wave driver: WAVE_DRIVER_GATE_COMMAND: …` and exits 2. Mention the `sh -c` wrapper in the `--gate-command` help text.
3. In `tools/codex_wave.py::close_steps` call the same validator on `target_gate` after the existing `--` strip. Raise `CodexWaveError` with `CODEX_WAVE_GATE_COMMAND:` and the same recovery naming `--gate-command sh -c '<command && command>'` as the last option. `main` already turns a `close_steps` error into `parser.error`. Never wrap argv in a shell implicitly.
4. Register the new wave-driver site as a `live` row keyed `(function, "WAVE_DRIVER_GATE_COMMAND:")` in `tests/refusal_routes_wave_driver.py`. Keep its message ending with the `next_step` tail that `tests/test_refusal_route_census.py` sweeps.
5. Add focused tests to `tests/test_wave_driver.py` or `tests/test_wave_driver_2.py` and to `tests/test_codex_wave.py`. Cover each shape listed under the Definition of Done through the real CLI entry points, including a stub gate that records whether it ran.

Reuse: `require_gate_command_for_root`, `next_step`, `_driver`, `close_steps` and the existing `--` strip in `codex_wave.main`. Neither CLI gets a second parser.

#### Scope

- Files: `tools/wave_driver.py`, `tools/codex_wave.py`, `tests/test_wave_driver.py`, `tests/test_wave_driver_2.py`, `tests/test_codex_wave.py`, `tests/refusal_routes_wave_driver.py`
- New files: none
- Dependencies: none added

#### Definition of Done

- [ ] reading: `python3 -c "import subprocess as S,sys;p1=S.run([sys.executable,'tools/wave_driver.py','close-round','1','r','--final','--gate-command','node gen.js && npm test'],capture_output=True,text=True);p2=S.run([sys.executable,'-c','import sys;sys.path.insert(0,\".\");from tools import codex_wave as C;C.close_steps(integration=True,final=True,target_gate=[\"node\",\"gen.js\",\"&&\",\"npm\",\"test\"])'],capture_output=True,text=True);p3=S.run([sys.executable,'-c','import sys;sys.path.insert(0,\".\");from tools import codex_wave as C;C.close_steps(integration=True,final=True,target_gate=[\"sh\",\"-c\",\"node gen.js && npm test\"])'],capture_output=True,text=True);parts=p1.stderr.strip().split(':',2);print(p1.returncode!=0 and len(parts)>1 and parts[1].strip()=='WAVE_DRIVER_GATE_COMMAND',p2.returncode!=0 and p3.returncode==0)"` prints `True True`.
- [ ] judgment: Supported shapes, each with a positive and a negative test on both CLIs, are the 15 bare operator tokens above anywhere in a non-shell argv (refused), the six shell paths and three `/usr/bin/env` forms with `-c`, `-lc`, `-ec` and `-euo pipefail -c` (admitted), and an ordinary single command with no operator token (admitted). Out-of-scope shapes are admitted unchanged: operators glued inside a larger token (`test;`, `a&&b`, `>log`), operators inside a quoted script operand, tokens after an explicit shell's script operand, `env NAME=value sh -c …`, and other interpreters such as `python3 -c` or `node -e`.
- [ ] judgment: A refused `close-round` creates no run directory, waves root, clone, gate log or gate process. A refused `codex_wave.py close` runs no close phase. Both messages end with a recovery naming `sh -c '…'`, and an admitted `sh -c` gate still reaches the real target gate.
- [ ] judgment: `python3 -m unittest tests.test_wave_driver tests.test_wave_driver_2 tests.test_codex_wave tests.test_refusal_route_census` passes. Integration runs the published local block, including the declared corpus-sweep modules `tests.test_lightweight_contract`, `tests.test_finding_guard`, `tests.test_gate_reader_scope_contract`, `tests.test_runtime_execution_contract`, `tests.test_review_cycle_change_brief_contract`, `tests.test_report_content_contract`, `tests.test_report_content_contract_2`, `tests.test_report_content_contract_3`, `tests.test_round_evidence`, `tests.test_falsifiable_card_contract`, `tests.test_goal_loop_contract` and `tests.test_gate_scope`.

#### Edge cases

- An absent `--gate-command` keeps its current outcome: `WAVE_DRIVER_FOREIGN_GATE_COMMAND` on a foreign root, the implicit gate on the toolkit, and `CODEX_WAVE_FINAL` on `codex_wave.py`.
- `--gate-command "sh -c 'node gen.js && npm test'"` yields one script operand. It is admitted, and the gate output shows both commands ran.
- `/usr/bin/env node gen.js && npm test` and `bash > -c x` refuse. A quoted `'&&'` inside a single-command argument stays admitted.

#### Test scenarios

- **Unit:** Table-driven argv cases give the validator's exact token or `None`. Each refused shape has an admitted neighbour that differs by one token.
- **Integration:** `close-round --final --gate-command 'node gen.js && npm test'` on a fixture root exits 2 with the named refusal, and a stub-gate marker stays absent. `close --integration --final --gate-command node gen.js '&&' npm test` exits through `parser.error` with `CODEX_WAVE_GATE_COMMAND`. The integration owner checks OP-01's reading.

#### Dependencies

- Blocked by: none
- Blocks: IMPL-5

### IMPL-2: Require the workstream report of a native Claude Workflow writer before retention

**Source:** `docs/audits/operator-findings-20261214-2335-b15-gate-command-writer-report-and-headroom.md#OP-02`
**Severity/Priority:** high
**Workstream:** A — gate command, writer report and orchestration headroom
**Wave:** 1
**Reasoning tier:** standard
**Critical business path:** none — `docs/plumbrule/critical-paths.md`
**Test baseline:** 7,434 tests across 195 modules, `tools/plumbrule-env python3 tools/host_gate_lock.py run --lock-class heavy -- python3 tools/concurrent_test_run.py` at `e2d2159ca1f0f97b815819f70e168cc74a1f6836`, exit 1 with three `tests.test_host_gate_lock` records only. Timings unmeasured.

#### Context

In `retain_workflow_records`, the native branch (`launcher is None and not isinstance(executor, str)`) admits a writer by `_workflow_transcript_complete` alone: any text reply whose stop is not `tool_use`. In `abdiag-v017-claude`, the reply `The jobs are still running; the monitors will notify me when they finish.` was retained, committed and captured `ok`. The report grammar already has one reader, `workflow_codex._executor_report_lines`, used only by `_worker_failures`.

#### Reading at guide time

`docs/audits/operator-findings-20261214-2335-b15-gate-command-writer-report-and-headroom.md#OP-02` — Read how: `python3 -c "import ast,pathlib as P;tree=ast.parse(P.Path('tools/wave_driver.py').read_text(encoding='utf-8'));fns={n.name for n in ast.walk(tree) if isinstance(n,ast.FunctionDef) and any(isinstance(c,ast.Call) and isinstance(c.func,ast.Attribute) and c.func.attr=='_executor_report_lines' for c in ast.walk(n))};tokens={w for n in ast.walk(tree) if isinstance(n,ast.Constant) and isinstance(n.value,str) for w in n.value.replace(':',' ').split()};print(bool(fns-{'_worker_failures'}),{'WAVE_DRIVER_WRITER_REPORT'}.issubset(tokens))"` — from the toolkit root

Value at emission: `False False` at `9fb91757`; target: `True True`

Reading subject: `tools/wave_driver.py`.

#### What to do

1. In the native branch of `tools/wave_driver.py::retain_workflow_records`, run the check after the writer transcript is selected and before the function writes any retained record. That keeps it ahead of every commit, capture and collection `close_round` performs. Read the selected transcript's final reply with `_workflow_final_reply` and `_workflow_text`, or `_extract_native_return_text`. Take the agent's declared cards from the run's launch declaration (`launch-input.json` `agents[].cards`), normalised as `_worker_failures` does.
2. When the declared card list is non-empty, call `workflow_codex._executor_report_lines(text, cards, require_complete=False)` and refuse with `WAVE_DRIVER_WRITER_REPORT` in three cases: the reader raises; a declared card has no status; no terminal state is returned. Name the agent and the missing part. End with a `next_step` route that re-runs `close-round <wave> <run-id> --workflow-dir <the Workflow directory after the writer returned its workstream report>`. Never route to `--skip retain`. Register the site as a `live` row in `tests/refusal_routes_wave_driver.py`.
3. Keep unchanged the body of `_workflow_transcript_complete`, the delegated, launcher and direct branches, `_worker_failures`, the blocked-worker recovery and the report grammar. A `Terminal state: blocked` report with its statuses retains and closes `blocked` as before.
4. Replace native-writer fixture replies that carry no report with a valid report for the declared cards. That includes the `"completed"` default of the `transcript` helper in `tests/test_wave_driver.py` and the replies in `tests/test_wave_driver_2.py` and `tests/test_wave_driver_routes.py`. Change no assertion. If another module's native-writer fixture also needs a report, list it as an integration repair in the implementation report.
5. Add regression tests for the early-bail sentence, a missing terminal state, a missing card status, a malformed status, a valid `complete` report, a `blocked` report and a zero-card writer. Drive at least one through the `close-round` CLI.

Reuse: `workflow_codex._executor_report_lines`, `_workflow_final_reply`, `tier.normalise_card`, `attempt_identity.record_value` and the existing `retain` routes. Add no second report grammar.

#### Scope

- Files: `tools/wave_driver.py`, `tests/test_wave_driver.py`, `tests/test_wave_driver_2.py`, `tests/test_wave_driver_routes.py`, `tests/refusal_routes_wave_driver.py`
- New files: none
- Dependencies: none added

#### Definition of Done

- [ ] reading: `python3 -c "import ast,pathlib as P;tree=ast.parse(P.Path('tools/wave_driver.py').read_text(encoding='utf-8'));fns={n.name for n in ast.walk(tree) if isinstance(n,ast.FunctionDef) and any(isinstance(c,ast.Call) and isinstance(c.func,ast.Attribute) and c.func.attr=='_executor_report_lines' for c in ast.walk(n))};tokens={w for n in ast.walk(tree) if isinstance(n,ast.Constant) and isinstance(n.value,str) for w in n.value.replace(':',' ').split()};print(bool(fns-{'_worker_failures'}),{'WAVE_DRIVER_WRITER_REPORT'}.issubset(tokens))"` prints `True True`.
- [ ] judgment: Supported shapes are what `_executor_report_lines` already reads: one `IMPL-n: OK` or `IMPL-n: FAILED` line per declared card, plus either `Terminal state: complete|blocked` or the workstream header that reader accepts. Each is pinned with an admitted and a refused case. Out-of-scope shapes are any second grammar, inference from prose, changes to the Codex executor report, and writers that declare no cards, which stay admitted as today.
- [ ] judgment: For the early-bail sentence, a missing terminal state, a missing status and a malformed status, `close-round` exits non-zero with `WAVE_DRIVER_WRITER_REPORT`. HEAD stays the same, no record is retained for that writer, and no capture or collection file is written. A `complete` report closes `ok`, and a `blocked` report keeps its existing blocked result and recovery.
- [ ] judgment: `python3 -m unittest tests.test_wave_driver tests.test_wave_driver_2 tests.test_wave_driver_routes tests.test_refusal_route_census` passes with no assertion removed. Integration runs the published local block, including the declared corpus-sweep modules named on IMPL-1.

#### Edge cases

- Harness `attachment` rows after the final reply never change which reply is checked; `_workflow_final_reply` decides.
- A report repeating a status verbatim in a summary block is one report. Two different statuses for one card refuse, exactly as the reader already does.
- A writer that returns the full report in a later attempt is admitted when `close-round` is re-run, without editing the run directory by hand.

#### Test scenarios

- **Unit:** Retention fixtures with the four refused replies assert the refusal code and an unchanged record path. Twin fixtures with a complete and a blocked report assert today's retained bytes.
- **Integration:** A one-agent native wave runs through `close-round` with the early-bail reply and is refused. HEAD and the collection state are unchanged. The same wave with the complete report closes `ok`. The integration owner checks OP-02's reading.

#### Dependencies

- Blocked by: none
- Blocks: IMPL-5

### IMPL-3: Remove the per-agent reservation step before `wave_driver.py prepare`

**Source:** `docs/audits/operator-findings-20261214-2335-b15-gate-command-writer-report-and-headroom.md#OP-03`
**Severity/Priority:** medium
**Workstream:** B — pre-close and verifier documentation
**Wave:** 1
**Reasoning tier:** standard
**Critical business path:** none — `docs/plumbrule/critical-paths.md`
**Test baseline:** 7,434 tests across 195 modules, `tools/plumbrule-env python3 tools/host_gate_lock.py run --lock-class heavy -- python3 tools/concurrent_test_run.py` at `e2d2159ca1f0f97b815819f70e168cc74a1f6836`, exit 1 with three `tests.test_host_gate_lock` records only. Timings unmeasured.

#### Context

Step 4 of `## Pre-close sequence` in `references/execution-cost-controls.md` reserves through `inner_redispatch.py --reserve` "once per agent" before step 5's `wave_driver.py prepare`. `prepare` reserves the whole wave's writer batch itself. In `displayer-6f`, following step 4 wedged the launch with `dispatch already reserved`.

#### Reading at guide time

`docs/audits/operator-findings-20261214-2335-b15-gate-command-writer-report-and-headroom.md#OP-03` — Read how: `python3 -c "import pathlib as P;from markdown_it import MarkdownIt;t=P.Path('references/execution-cost-controls.md').read_text(encoding='utf-8');fences={tok.content.strip() for tok in MarkdownIt().parse(t) if tok.type=='fence'};print({'python3 <resolved-toolkit>/tools/inner_redispatch.py --root <target-repository> --guide <guide> --wave <N> --agent <agent> --request <request.json> --reserve'}.issubset(fences))"` — from the toolkit root

Value at emission: `True` at `9fb91757`; target: `False`

Reading subject: `references/execution-cost-controls.md`.

#### What to do

1. In `references/execution-cost-controls.md` `## Pre-close sequence`, delete step 4 and its fenced reservation command. Renumber `prepare`, the Workflow launch and `close-round --final` as steps 4, 5 and 6. Keep the intro's "once per wave from step 3 on" true.
2. In the new step 4, state that `wave_driver.py prepare` makes the wave's single batch reservation, and that `inner_redispatch.py --reserve` serves only direct or Codex routes that never call `wave_driver.py prepare`. Leave intact the paragraphs that already describe those routes: the `codex_wave.py` reservation and the native protected batch launched outside the callback.
3. Confirm that no other reference or skill repeats a pre-`prepare` per-agent reservation. At the base, `git grep -n -F "once per agent" -- . ':!docs'` returns only the deleted line.
4. In `tests/test_inner_redispatch.py`, beside `HuntDispatchContractTests`, add one structural assertion over the markdown-it fences of `## Pre-close sequence`. No fence holding `inner_redispatch.py` and `--reserve` precedes the `wave_driver.py prepare` fence, and the numbered steps run contiguously. Declare it with `assertion_subject(PROSE_CONTRACT_SUBJECT)`, and keep the removed phrase out of the test so the `git grep` reading below stays meaningful.

Reuse: the markdown-it fence reading of the source command and the section split `HuntDispatchContractTests` already uses.

#### Scope

- Files: `references/execution-cost-controls.md`, `tests/test_inner_redispatch.py`
- New files: none
- Dependencies: none added

#### Definition of Done

- [ ] reading: `python3 -c "import pathlib as P;from markdown_it import MarkdownIt;t=P.Path('references/execution-cost-controls.md').read_text(encoding='utf-8');fences={tok.content.strip() for tok in MarkdownIt().parse(t) if tok.type=='fence'};print({'python3 <resolved-toolkit>/tools/inner_redispatch.py --root <target-repository> --guide <guide> --wave <N> --agent <agent> --request <request.json> --reserve'}.issubset(fences))"` prints `False`.
- [ ] reading: `python3 -c "import subprocess as S;print(S.run(['git','grep','-n','-F','once per agent','--','.',':!docs'],capture_output=True,text=True).stdout.strip()=='')"` prints `True`.
- [ ] judgment: The sequence numbers 1 to 6 without a gap. Step 4 is `wave_driver.py prepare` and names its single batch reservation. The narrowed role of `inner_redispatch.py --reserve` is stated. The new assertion passes on the result and fails on the base text.
- [ ] judgment: `python3 -m unittest tests.test_inner_redispatch tests.test_plan_facts tests.test_continuous_mode_contract tests.test_runtime_execution_contract` passes. Integration runs the published local block, including the declared corpus-sweep modules named on IMPL-1.

#### Edge cases

- The `ledger-init` and `package-preflight` commands of steps 1 and 2 keep their order and text.
- The multi-wave `--collection` paragraph stays attached to the final close step after renumbering.

#### Test scenarios

- **Unit:** The new assertion run against the base section text fails on the reserve fence and passes on the edited text.
- **Integration:** not testable as a running flow here, because the reference is read by the coordinator. The source reading and `git grep` above stand in for it, and the integration owner re-runs both.

#### Dependencies

- Blocked by: none
- Blocks: nothing

### IMPL-4: Codify `no-manual-verifier-uplift` for Codex verification launches

**Source:** `docs/audits/operator-findings-20261214-2335-b15-gate-command-writer-report-and-headroom.md#OP-04`
**Severity/Priority:** medium
**Workstream:** B — pre-close and verifier documentation
**Wave:** 1
**Reasoning tier:** standard
**Gate reader:** `tests/test_runtime_execution_contract.py`
**Critical business path:** none — `docs/plumbrule/critical-paths.md`
**Test baseline:** 7,434 tests across 195 modules, `tools/plumbrule-env python3 tools/host_gate_lock.py run --lock-class heavy -- python3 tools/concurrent_test_run.py` at `e2d2159ca1f0f97b815819f70e168cc74a1f6836`, exit 1 with three `tests.test_host_gate_lock` records only. Timings unmeasured.

#### Context

`tools/protected_codex.py::protected_pair` resolves Codex independent verification to `gpt-6.3-astra:high` for `standard/default`, `standard/promoted` and `high/default`. It reserves `gpt-6.3-astra:xhigh` for `high/promoted`. `references/runtime-execution.md` never forbids a manual `--effort xhigh` on `tools/codex_thread.py --task-class verification`. B-14 rounds 1–4 forced it; round 5 omitted it, ran at `high` and verified in one pass.

#### Reading at guide time

`docs/audits/operator-findings-20261214-2335-b15-gate-command-writer-report-and-headroom.md#OP-04` — Read how: `python3 -c "import pathlib as P;from markdown_it import MarkdownIt;t=P.Path('references/runtime-execution.md').read_text(encoding='utf-8');C={c.content for tok in MarkdownIt().parse(t) if tok.type=='inline' and tok.children for c in tok.children if c.type=='code_inline'};print({'no-manual-verifier-uplift'}.issubset(C))"` — from the toolkit root

Value at emission: `False` at `9fb91757`; target: `True`

Reading subject: `references/runtime-execution.md`.

#### What to do

1. In `references/runtime-execution.md`, beside the existing `tools/codex_thread.py --task-class verification` guidance in `### Protected dispatch payload`, add one short paragraph naming the rule `no-manual-verifier-uplift` as a code span. A Codex orchestrator launching that command omits `--model` and `--effort` so `protected_pair` resolves the calibrated floor, or it passes exactly the resolved pair. It never passes `--effort xhigh` above that floor. `xhigh` stays for planning, `high/promoted` cards and the retry escalation Step 2 documents. Keep the paragraph compact: the file is on the review and delivery mandatory paths.
2. Add `("references/runtime-execution.md", "no-manual-verifier-uplift")` to the `(path, rule)` list of `test_the_three_cost_rules_live_in_their_owning_files_within_budget` in `tests/test_runtime_execution_contract.py`.
3. Leave `impl-verify/SKILL.md` unchanged. It sits at 47,484 B with 516 B of headroom, and the source makes its edit optional. Leave `tools/protected_codex.py` unchanged, as the source puts its floor logic out of scope.

Reuse: the existing named-rule code-span convention (`subfloor-orchestrator-delegation`) and its test.

#### Scope

- Files: `references/runtime-execution.md`, `tests/test_runtime_execution_contract.py`
- New files: none
- Dependencies: none added

#### Definition of Done

- [ ] reading: `python3 -c "import pathlib as P;from markdown_it import MarkdownIt;t=P.Path('references/runtime-execution.md').read_text(encoding='utf-8');C={c.content for tok in MarkdownIt().parse(t) if tok.type=='inline' and tok.children for c in tok.children if c.type=='code_inline'};print({'no-manual-verifier-uplift'}.issubset(C))"` prints `True`.
- [ ] judgment: The paragraph names `tools/codex_thread.py --task-class verification`, `protected_pair`, both floor pairs with their tier and profile rows, the omit-or-exact-pair rule and the reserved uses of `xhigh`. The extended test passes and fails when the code span is removed.
- [ ] judgment: `impl-verify/SKILL.md` and `tools/protected_codex.py` are byte-identical to the base. Every `SKILL.md` stays at most 48,000 B, and `python3 tools/skill_payload_budget.py` reports zero warnings.
- [ ] judgment: `python3 -m unittest tests.test_runtime_execution_contract tests.test_skill_payload_budget` passes. The integration owner re-records the context-budget figures this file moves. Integration then runs the published local block, including the declared corpus-sweep modules named on IMPL-1.

#### Edge cases

- The `### Advisory calibration` tables and their pinned cells stay byte-identical.
- The rule cites `protected_pair` rather than copying a model list that could go stale.

#### Test scenarios

- **Unit:** The extended named-rule test reddens when `no-manual-verifier-uplift` is not a code span in the file.
- **Integration:** not testable as a live Codex launch here. The integration owner re-runs the reading and the context-budget check on the joined tree.

#### Dependencies

- Blocked by: none
- Blocks: nothing

### IMPL-5: Reclaim orchestration headroom through enumerated behaviour-preserving removals

**Source:** `docs/audits/operator-findings-20261214-2335-b15-gate-command-writer-report-and-headroom.md#OP-05`
**Severity/Priority:** medium
**Workstream:** A — gate command, writer report and orchestration headroom
**Wave:** 1
**Reasoning tier:** standard
**Critical business path:** none — `docs/plumbrule/critical-paths.md`
**Test baseline:** 7,434 tests across 195 modules, `tools/plumbrule-env python3 tools/host_gate_lock.py run --lock-class heavy -- python3 tools/concurrent_test_run.py` at `e2d2159ca1f0f97b815819f70e168cc74a1f6836`, exit 1 with three `tests.test_host_gate_lock` records only. Timings unmeasured.

#### Context

Orchestration code measures 4,414,199 B against the 4,420,000 B cap. After IMPL-1 and IMPL-2 add their bytes, the tree must measure at most 4,380,000 B. That needs at least 34,199 B net plus whatever those two cards add, which is estimated at 4,000–6,000 B. Dead code is not available. An AST census found 30 functions (43,261 B) that no production code names, and tests reference every one of them. Removing them would mean deleting tests, which is forbidden. The removals below were simulated on copies of the base tree and formatted with `ruff format`.

| Item | Change | Files | Measured delta |
|---|---|---|---|
| R1 | Merge each whole-line `+ "; "` continuation into the string literal that ends the previous line. The runtime message stays identical and the census tail is unchanged. | `tools/wave_driver.py` (160 sites), `tools/round_evidence.py` (20 sites) | −3,348 B, −480 B |
| R2 | Move the four all-literal `_driver(...)` routes repeated at 33 `next_step(...)` sites into module constants beside `DRIVER`. This is the `ROUTE_*` and `NEXT_*` pattern of `round_evidence.py` and `round_close.py`. Every site keeps its literal `next_step(` tail. | `tools/wave_driver.py` | −6,083 B after R1 |
| R3 | Run one `python3 -m ruff format --config 'format.skip-magic-trailing-comma = true' tools references` pass. Every changed file stays AST-identical, and the default `ruff format --check` then reports it formatted. | 41 files under `tools/` and `references/` | −9,381 B after R1 and R2 |
| R4 | Compact narrative to the contract statement and its cited refs. Covers full-line comment blocks of at least 400 B and docstrings of at least 900 B, after the exclusions below. | pool: 75 comment blocks of 52,116 B and 63 docstrings of 91,999 B | at least 25,000 B planned |

R1–R3 total −19,292 B (4,414,199 → 4,394,907 B). The R4 pool by file: `references/finding_guard.py` 57,122 B, `tools/probe_runner.py` 17,265 B, `tools/lifecycle_gate_dispatch.py` 11,202 B, `references/scratch_workspace.py` 6,652 B, `references/review-cycle-phase-contract.py` 5,884 B, `tools/tier_honouring.py` 5,128 B, `tools/wave_driver.py` 4,821 B, `tools/writer_checks.py` 3,815 B, `tools/git_spawn_census.py` 3,551 B, `tools/round_evidence.py` 3,466 B, `tools/concurrent_test_run.py` 3,448 B, and 21,761 B across 17 further files.

R4 excludes text that something reads:

- the `TARGET_BYTES` derivation comment in `tools/skill_payload_budget.py`, which `CLAUDE.md` names as the record;
- docstrings a test reads through `__doc__`: `references/finding_guard.py` `effective_attempted_cards` and `_swallowed_lifecycle`, the `tools/launch_preconditions.py` module and the `tools/lifecycle_gate_dispatch.py` module;
- functions a test reads through `inspect.getsource`: `tools/probe_runner.py` `validate_probe_content` and `command_argv`, `tools/round_close.py` `resume_machine` and `_guide_links`, `tools/report_preflight.py` `draft_errors` and `implementation_readiness_errors`, `tools/round_evidence.py` `integration_boundary`, and `tools/workflow_codex.py` `stages`;
- every module docstring that argparse prints whole (`description=__doc__`), and the slice argparse prints from any other.

#### Reading at guide time

`docs/audits/operator-findings-20261214-2335-b15-gate-command-writer-report-and-headroom.md#OP-05` — Read how: `python3 -c "import pathlib as P,sys;sys.path.insert(0,'.');from tools import skill_payload_budget as B;n=B.measure_orchestration_code(P.Path('.'));print(B.ORCHESTRATION_CODE_CAP_BYTES==4420000,n<=4380000)"` — from the toolkit root

Value at emission: `True False` at `9fb91757`; target: `True True`

Reading subject: `tools/skill_payload_budget.py` (`measure_orchestration_code` over every `.py` under `tools/` and `references/`).

#### What to do

1. Start after IMPL-1 and IMPL-2 are complete in this agent's worktree. Record `measure_orchestration_code` before each item and after it.
2. Apply R1 and R2 in `tools/wave_driver.py` and `tools/round_evidence.py`. Keep every refusal a `raise …Error(…)` whose message ends in a literal `next_step(...)` call, so `tests/test_refusal_route_census.py` still sweeps it. Never move a tail into a helper the census cannot see.
3. Apply R3 once and confirm per changed file that `ast.dump(ast.parse(...))` equals that of the file before R3. Then run the default `python3 -m ruff format --check .` and `python3 -m ruff check .`.
4. Apply R4 inside the listed pool only. Keep each block's contract sentences, every finding, decision and commit ref it cites, and every parameter or return statement. Remove narrative that restates measurements, history and rejected alternatives already recorded in those refs. If a test reddens on a compacted block, restore that block rather than editing the test.
5. Stop when the source reading prints `True True` with room for integration repairs. Report each item's measured delta and the per-file R4 delta.

Reuse: the existing route-constant pattern, the repository's `ruff` pin and `tools/skill_payload_budget.py`. No new tool, test helper or allowance.

#### Scope

- Files: `tools/`, `references/finding_guard.py`, `references/learning_report_guard.py`, `references/review-cycle-phase-contract.py`, `references/scratch_workspace.py`, `tests/test_skill_payload_budget.py`
- New files: none
- Dependencies: none added

#### Definition of Done

- [ ] reading: `python3 -c "import pathlib as P,sys;sys.path.insert(0,'.');from tools import skill_payload_budget as B;n=B.measure_orchestration_code(P.Path('.'));print(B.ORCHESTRATION_CODE_CAP_BYTES==4420000,n<=4380000)"` prints `True True` on the joined tree that holds IMPL-1 to IMPL-4.
- [ ] judgment: Every file only R3 or R4 touched is AST-identical to its pre-IMPL-5 bytes once docstring expressions are removed. In `tools/wave_driver.py` and `tools/round_evidence.py` the remaining AST differences are only R1 merges and R2 constant substitutions. A test renders representative R1 and R2 refusals byte-identically before and after.
- [ ] judgment: `ORCHESTRATION_CODE_CAP_BYTES` is `4_420_000`. No CLI option, refusal code, guard, test, assertion or coverage floor is removed or weakened, and the collected test count is at least the 7,434-test baseline plus the new tests. `tools/evidence_retention.py::work_root` is byte-identical. Every `SKILL.md` is at most 48,000 B, and `python3 tools/skill_payload_budget.py` exits 0 with zero warnings.
- [ ] judgment: `python3 -m ruff format --check .`, `python3 -m ruff check .`, `python3 -m mypy` and `python3 -m unittest tests.test_refusal_route_census tests.test_skill_payload_budget tests.test_attempt_identity_census` pass. Integration runs the published local block with every coverage floor, including the declared corpus-sweep modules named on IMPL-1.

#### Edge cases

- `DRIVER` is computed at import, and at the base no test patches it (`git grep` finds none), so R2 constants render the same strings as the inline calls.
- A file where R3 is not AST-identical is left out of R3. A block whose text a test, `CLAUDE.md`, a reference or argparse reads keeps its bytes.
- Line-number seeds such as `CLASS_HISTORY_SEEDS` read historical commits, not the live tree, so reformatting moves none of them.

#### Test scenarios

- **Unit:** A representative R1 site such as `WAVE_DRIVER_RETAIN: malformed launch artifacts` and every R2 route constant render exactly the base strings. The refusal-route census still classifies every wave-driver site as tailed.
- **Integration:** On the joined tree, `python3 tools/skill_payload_budget.py` prints an orchestration figure of at most 4,380,000 B against the unchanged cap. The integration owner checks the OP-05 reading together with the four other readings.

#### Dependencies

- Blocked by: IMPL-1, IMPL-2
- Blocks: nothing

## Execution plan

**Internal redispatch limit:** 1

Resolve selectors, execution workspace and writer receipts through `references/runtime-execution.md`. One parallel wave and its integration belong to the initial `/start-impl` attempt, and its fresh verification completes one delivery round. Each writer owns the union on its line. Both agents resolve to `standard`, so no tier uplift or mixed bundle is planned.

### Guide execution wave 1 (parallel)

- Relation forced by: file ownership — IMPL-1, IMPL-2 and IMPL-5 all write `tools/wave_driver.py` and its tests, so they share Agent 1 in the order IMPL-1, IMPL-2, IMPL-5.
- Relation forced by: records a measurement over another card's bytes — IMPL-5's OP-05 reading measures every `tools/` and `references/` Python byte that IMPL-1 and IMPL-2 write, so IMPL-5 ends Agent 1's sequence.
- Relation forced by: dependency — IMPL-5 is blocked by IMPL-1 and IMPL-2 inside that sequence. Agent 2 writes only `references/execution-cost-controls.md`, `references/runtime-execution.md` and two test modules. Those sit outside Agent 1's paths and outside the measured set. Between A and B no sibling extends another's artifact or depends on a removal, and their acceptance claims are compatible. The one recorded value Agent 2 moves is the context-budget figure for `references/runtime-execution.md`, which the integration writer re-records. Agent 1 is the long pole and starts in wave 1.
- **Agent 1 — Workstream A: gate command, writer report and orchestration headroom** — IMPL-1, IMPL-2, IMPL-5 — files: `tools/`, `tools/wave_driver.py`, `tools/codex_wave.py`, `references/finding_guard.py`, `references/learning_report_guard.py`, `references/review-cycle-phase-contract.py`, `references/scratch_workspace.py`, `tests/test_wave_driver.py`, `tests/test_wave_driver_2.py`, `tests/test_wave_driver_routes.py`, `tests/test_codex_wave.py`, `tests/refusal_routes_wave_driver.py`, `tests/test_skill_payload_budget.py` — complexity: L — reasoning: standard
- **Agent 2 — Workstream B: pre-close and verifier documentation** — IMPL-3, IMPL-4 — files: `references/execution-cost-controls.md`, `references/runtime-execution.md`, `tests/test_inner_redispatch.py`, `tests/test_runtime_execution_contract.py` — complexity: S — reasoning: standard

| Guide execution wave | Agents | Cards | Complexity | Reasoning | Start profile | Dependencies | Target repository | Fast lane | Wave lane | Full lane |
|---|---|---|---|---|---|---|---|---|---|---|
| 1 | 2 | 5 | L | standard | default | none | `/Users/botmateusz/workspaces/claude/claude-skills-b15` | `full — no shallower recall admission` | `full — no shallower recall admission` | `python3 tools/concurrent_test_run.py` |

The lanes follow `references/gate-depth.md` and the published `CLAUDE.md` block. Recorded project commands require the ordinary invocation opt-in. Writers retain their focused checks and the original source readings. Collect both receipts, verify the owned diffs and record the wave gate's actual exit status.

**Integration owner.** The integrator alone owns the generated outputs `tests/fixtures/skill-behaviour/context-budget.json`, `tests/test_skill_behaviour.py` and `CLAUDE.md`. `references/runtime-execution.md` is on the review and delivery mandatory paths. After the input commits, run `python3 tools/context_budget_rerecord.py apply --advance-provenance` before whole-tree tests. If an output commit is requested, commit just those generated outputs and repeat the command against the real commit. Require verified status and `python3 tools/context_budget_rerecord.py check` before the final output commit. Never edit generated figures by hand.

Run the five source readings on the joined tree and require, in OP order, `True True`, `True True`, `False`, `True` and `True True`. Re-check that IMPL-5 still holds 4,380,000 B after every integration repair. Reconcile the behavioural paths, the unchanged cap and limits, the test census and the absence of release actions. Run the entire published local block at full depth. Compare the failing-record set with the baseline set above and name every difference. A worker run cannot supply this integrated verdict.

**Before every independent verification.** Apply `same-head-gate-before-verify`. On the exact HEAD after the report and stage commits, snapshot all joined writers with `tools/protected_gate_evidence.py snapshot`. Run the complete published host block through `tools/round_evidence.py gate-run`, then bind the complete log and record with `tools/protected_gate_evidence.py bind`. Attach that descriptor before protected admission and require readiness. Repeat from the snapshot if HEAD changes. The independent verifier owns fresh falsifiability checks and the verdicts.

## Handoff

- Source: `docs/audits/operator-findings-20261214-2335-b15-gate-command-writer-report-and-headroom.md`
- Scope: `docs/audits/operator-findings-20261214-2335-b15-gate-command-writer-report-and-headroom.md#OP-01`, `docs/audits/operator-findings-20261214-2335-b15-gate-command-writer-report-and-headroom.md#OP-02`, `docs/audits/operator-findings-20261214-2335-b15-gate-command-writer-report-and-headroom.md#OP-03`, `docs/audits/operator-findings-20261214-2335-b15-gate-command-writer-report-and-headroom.md#OP-04`, `docs/audits/operator-findings-20261214-2335-b15-gate-command-writer-report-and-headroom.md#OP-05`
- State: `planned`
- Evidence: `uncommitted` at planning base `e2d2159ca1f0f97b815819f70e168cc74a1f6836`. All five source readings reproduced their stated baselines.
- Next: `/start-impl docs/impl-guides/b15-gate-command-writer-report-and-headroom-impl-guide-20261215-0040.md`
