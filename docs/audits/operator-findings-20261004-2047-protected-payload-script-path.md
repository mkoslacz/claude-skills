# Operator findings — protected-payload script-mode import path

**Generated:** 2026-10-04T20:47:27
**Source:** Mateusz's repair request in the conversation of 2026-10-04; specification `docs/specs/protected-payload-script-path-20261004-2045.md`.
**Target:** `/Users/botmateusz/workspaces/claude/claude-skills`, base `323cd2458c77247e2c0a5604ea6c8535ce5bdcfd`.

## Brief coverage

| Brief ID | Operator requirement | Evidence | Findings |
|---|---|---|---|
| B-01 | Fix the crash of `python3 tools/context_packet.py protected-payload --context <launch-context.json> --output <prompt.txt> --binding-output <binding.json>`, run from the repository root with `protected_dispatch.instruction` equal to `/impl-verify <guide> <impl-report>` (exactly three tokens). It raises `ModuleNotFoundError: No module named 'tools'` at line 1229 because script mode puts only `tools/` on `sys.path`. Follow the pattern other `tools/` modules already use to insert the repository root. | E-01, E-02, E-03, E-06 | OP-01 |
| B-02 | Add a test that runs that CLI as a real subprocess with an `/impl-verify` instruction and asserts it does not crash; check that the test reddens without the fix. | E-01, E-04, E-06 | OP-02 |
| B-03 | Check whether other `tools/*.py` CLIs import `tools.` lazily inside functions without that path setup. | E-01, E-05 | Answered by E-05: `tools/context_packet.py` is the only such CLI, and its two lazy imports (lines 1229 and 1287) are both covered by OP-01's module-level fix. No further finding. |
| B-04 | Edit in an isolated worktree; follow the lifecycle route operator-brief → impl-guide → start-impl → impl-verify; never commit into the primary checkout while another delivery's verification is pending. | E-01 | Binding delivery constraint on OP-01, OP-02 |

## Research evidence

| Evidence ID | Kind | Exact source | Reading / boundary | Status | Supports |
|---|---|---|---|---|---|
| E-01 | operator | Conversation of 2026-10-04, the repair request | The defect, its traceback and its `PYTHONPATH` workaround were measured at `323cd245`. The request asks for a fix following the existing pattern, a real-subprocess test that reddens without the fix, and a sweep of the other `tools/*.py` CLIs. | observed | B-01, B-02, B-03, B-04 |
| E-02 | runtime | `python3 tools/context_packet.py protected-payload` at `323cd2458c77247e2c0a5604ea6c8535ce5bdcfd`, run from the worktree root against a committed fixture target (`/impl-verify g.md a.md`), with `PYTHONPATH` holding only `~/.claude/skills-runtime/lib/python3.14/site-packages` | Exit 1. The traceback ends in `protected_payload` at line 1229, `from tools import report_preflight`, with `ModuleNotFoundError: No module named 'tools'`. The defect reproduces exactly as reported. | observed | B-01 |
| E-03 | local | `tools/context_packet.py` at base; `tools/codex_thread.py:28-29`, `tools/inner_redispatch.py:23-24`, `tools/concurrent_test_run.py:45-48`, `tools/launch_preconditions.py:57-58` | `context_packet.py` has no module-level `sys.path` insertion. It imports `tools.report_preflight` lazily at line 1229, on the `/impl-verify` branch, and `tools.inner_redispatch` at line 1287, on the hunt-brief branch. The four cited modules use `if __package__ in {None, ""}: sys.path.insert(0, str(Path(__file__).resolve().parents[1]))` at module level, before their first `tools.` import. | observed | B-01 |
| E-04 | local | `tests/test_context_packet.py::LosslessContextPacketTests.test_protected_payload_cli_writes_payload_and_binding`; `tests/test_round_close.py` `test_no_verifier_payload_is_built_on_a_report_naming_another_head` | The CLI test calls `context_packet.main` in-process with the instruction `Verify the admitted implementation.` The round-close test calls `protected_payload` in-process. Neither runs the script route, and nothing runs the CLI with an `/impl-verify` instruction, so the importing process always already had `tools` importable. | observed | B-02 |
| E-05 | local | `python3 -c "import ast,pathlib;[print(f.name,[n.lineno for n in ast.walk(t) if isinstance(n,(ast.Import,ast.ImportFrom)) and getattr(n,'level',0)==0 and {(a.name if isinstance(n,ast.Import) else n.module or '').split('.')[0] for a in n.names} & {'tools','references','tests'}]) for f in sorted(pathlib.Path('tools').glob('*.py')) for t in [ast.parse(f.read_text())] if any(isinstance(n,ast.If) and ast.unparse(n.test)==\"__name__ == '__main__'\" for n in t.body) and not any(isinstance(n,(ast.If,ast.Expr)) and 'sys.path.insert' in ast.unparse(n) for n in t.body)]"`, plus `grep -ln 'import_module(' tools/*.py`, at base | The census lists every `tools/*.py` with a `__main__` block and no module-level root insertion, with the line numbers of its first-party imports. It prints `context_packet.py [1229, 1287]`. Seven more CLIs import no first-party package: `git_spawn_census.py`, `host_gate_lock.py`, `probe_runner.py`, `review_evidence.py`, `review_route_plan.py`, `skill_payload_budget.py` and `writer_checks.py`. The grep lists four files that import a first-party module by string. `concurrent_test_run.py` inserts the root at line 48, before its `tests.` string imports at lines 490 and 505. `context_budget_rerecord.py` inserts the root at line 73, before its string imports at lines 74-75. `managed_measurement.py` and `protected_workspace.py` have no `__main__` block and are imported only as package modules. | observed | B-03 |
| E-06 | runtime | Scratch detached worktree at base; candidate module-level insertion in `tools/context_packet.py`; prototype test `test_protected_payload_script_runs_an_impl_verify_instruction` | With the insertion, OP-01's reading prints `exit=0 exit=2`. A mutation that skips the chain-head reader on `ImportError` prints `exit=0 exit=0`. The prototype test fails without the insertion (2 subtests, `ModuleNotFoundError: No module named 'tools'`), fails on the skip mutation (`0 != 2`), and passes with the insertion. `python3 -m unittest tests.test_context_packet` reports 52 tests, OK. | observed | B-01, B-02 |

Web: skip. E-02, E-03, E-05 and E-06 settle every material claim locally, and no external API, platform rule or price controls the repair.

## Conflicts

None.

## Assumptions

None.

## Gate decisions

| Gate | Evidence | Decision | Status |
|---|---|---|---|
| G-TARGET | E-01 | The exact target is this toolkit repository at `323cd245`. | not-triggered |
| G-ACCEPTANCE | E-01, E-06 | Each requested outcome has an executable reading: OP-01's exit statuses and OP-02's revert probe. | not-triggered |
| G-REFERENCE | E-03 | `references/runtime-execution.md` `### Protected dispatch payload` and the cited modules were read at base. | not-triggered |
| G-INJECTION | E-01 | No unauthored content addressed the agent. | not-triggered |
| G-CONFLICT | E-02, E-03 | The reproduction and the source agree. | not-triggered |
| G-EVIDENCE | E-02, E-05, E-06 | Every conclusion rests on an observed reading. | not-triggered |
| G-WEB | — | The web decision is `skip`. | not-triggered |
| G-DECISION | E-03, E-05 | The pattern is fixed by the request and by the cited modules, so there is one scope. | not-triggered |

## Findings

| ID | Severity | Area | Finding |
|---|---|---|---|
| OP-01 | medium | Protected dispatch payload | `python3 tools/context_packet.py protected-payload`, the route `references/runtime-execution.md` documents for every protected verifier, crashes with `ModuleNotFoundError: No module named 'tools'` on an `/impl-verify <guide> <impl-report>` instruction. A hunt-brief envelope crashes the same way. Script mode puts `tools/`, not the repository root, on `sys.path`, and the module imports `tools.` lazily at lines 1229 and 1287 without the root insertion its sibling CLIs carry. Required outcome: with the repository root absent from `PYTHONPATH`, the CLI builds the payload for a well-formed implementation report (exit 0) and runs the chain-head reader to its refusal for a report naming the wrong previous head (exit 2, `PROTECTED_CHAIN_HEAD_INVALID`). The fix uses the existing module-level `if __package__ in {None, ""}` root-insertion pattern. |
| OP-02 | medium | Regression coverage | No test runs `tools/context_packet.py` as a real subprocess, and no CLI test uses an `/impl-verify` instruction. That is why the crash shipped. Required outcome: a test runs the script with `sys.executable` from the repository root, with that root stripped from `PYTHONPATH`, on an `/impl-verify` instruction. It asserts the payload is built for a well-formed report and the chain-head refusal for a wrong-head report. It fails when OP-01's root insertion is reverted. |

## Expected effects

| Finding | Observable | Read how | Value at emission |
|---|---|---|---|
| `docs/audits/operator-findings-20261004-2047-protected-payload-script-path.md#OP-01` | Exit statuses of `python3 tools/context_packet.py protected-payload`, run from the repository root with that root absent from `PYTHONPATH`, for `/impl-verify` on a well-formed report (`a.md`) and then on a report naming a wrong previous head (`b.md`) | `d=$(mktemp -d) && git -C "$d" init -q && printf '# Guide\n' > "$d/g.md" && printf '# Report\n' > "$d/a.md" && printf '# Report\n**Source:** \140g.md\140, \140v.md\140\n' > "$d/b.md" && git -C "$d" add -A && git -C "$d" -c user.name=t -c user.email=t@t commit -qm f && for r in a.md b.md; do python3 -c "import json,sys;r,t,b,p=sys.argv[1:];json.dump({'protected_dispatch':{'schema':'protected-dispatch-request-v1','root':r,'toolkit_root':t,'expected_base':b,'source_paths':['g.md',p],'envelope':{'probe':p},'instruction':'/impl-verify g.md '+p}},sys.stdout)" "$d" "$PWD" "$(git -C "$d" rev-parse HEAD)" "$r" > "$d.json"; python3 tools/context_packet.py protected-payload --context "$d.json" --output "$d.txt" --binding-output "$d.bind" >/dev/null 2>&1; printf 'exit=%s ' "$?"; done; echo` | `exit=1 exit=1` at `323cd245`. Both runs end in `ModuleNotFoundError: No module named 'tools'`. The repaired tree reads `exit=0 exit=2`. A repair that skips the chain-head reader reads `exit=0 exit=0` (E-06). |
| `docs/audits/operator-findings-20261004-2047-protected-payload-script-path.md#OP-02` | `tests.test_context_packet.LosslessContextPacketTests.test_protected_payload_script_runs_an_impl_verify_instruction` | `python3 -m unittest tests.test_context_packet.LosslessContextPacketTests.test_protected_payload_script_runs_an_impl_verify_instruction` passes. Then revert the module-level root insertion in `tools/context_packet.py` in a scratch worktree and re-run the same command. It must fail with `ModuleNotFoundError: No module named 'tools'` in its failure message. | no such test exists |

## Execution preview

| Finding | What changes | How success is checked | Evidence / assumption | Out of scope |
|---|---|---|---|---|
| OP-01 | `tools/context_packet.py` gains the module-level `if __package__ in {None, ""}: sys.path.insert(0, str(Path(__file__).resolve().parents[1]))` after its imports, as in `tools/codex_thread.py` and `tools/concurrent_test_run.py`. The lazy imports stay where they are. | OP-01's reading prints `exit=0 exit=2`. | E-02, E-03, E-06 | `python3 -m tools.context_packet` and in-process callers, which already resolve `tools`. No change to `references/runtime-execution.md`. Other CLIs, which E-05 clears. |
| OP-02 | `tests/test_context_packet.py` gains one test in `LosslessContextPacketTests`. It commits a guide plus a well-formed and a wrong-head implementation report in the fixture target, then runs the script through `sys.executable` with `cwd` at the toolkit root and the toolkit root filtered out of `PYTHONPATH`. It asserts exit 0 with the instruction as the payload's last line, and exit 2 with a `PROTECTED_CHAIN_HEAD_INVALID` reason. | The test passes and fails on reverting OP-01's insertion. | E-04, E-06 | A permanent AST census contract test (the specification's unaccepted proposal P1). Coverage measurement of the subprocess, which the in-process tests already cover. |

## Handoff
- Source: `operator request 2026-10-04; docs/specs/protected-payload-script-path-20261004-2045.md`
- Scope: `OP-01`, `OP-02`
- State: `reviewed`
- Evidence: `323cd2458c77247e2c0a5604ea6c8535ce5bdcfd`; E-02 reproduction exit 1; E-06 scratch-worktree probe.
- Next: `/impl-guide docs/audits/operator-findings-20261004-2047-protected-payload-script-path.md medium`
