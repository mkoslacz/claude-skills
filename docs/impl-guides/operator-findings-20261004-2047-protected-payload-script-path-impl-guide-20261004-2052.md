# Implementation guide — protected-payload script-mode import path

**Toolkit version:** 15.4.1
**Source:** `docs/audits/operator-findings-20261004-2047-protected-payload-script-path.md`
**Generated:** 2026-10-04T20:52:48
**Severity filter:** medium
**Start profile:** default
**Acceptance sweep:** none

## Subject history and triage

Both source findings (`OP-01`, `OP-02`, each `medium`) clear the `medium` filter, and one card carries both. None is proposed for rejection, `landed` or discharge. The subject is the lazy `from tools import report_preflight` that `c2d4cb01` (2026-09-30) added to `protected_payload` without a script-mode root insertion. No earlier cycle named it: `grep -rln "No module named 'tools'" docs/` finds only this round's source report. So the attempted-cycle count is 0 and the paperwork-cycle count is 0, and neither convergence gate fires. The source report's B-03 sweep (E-05) found no other `tools/*.py` CLI with the defect, so no further card is owed.

## Requirement trace

| Card | Sources | Production caller and owner | Observable | Integration owner |
|---|---|---|---|---|
| IMPL-1 | `OP-01`, `OP-02` | `references/runtime-execution.md` `### Protected dispatch payload` → `python3 <resolved-toolkit>/tools/context_packet.py protected-payload` → `main` → `protected_payload`. On a three-token `/impl-verify` instruction this reaches the lazy `from tools import report_preflight` (line 1229) and then `report_preflight.chain_head_errors` → `tools.round_close`. The hunt-brief branch reaches `from tools.inner_redispatch import …` (line 1287). The owner is IMPL-1, through the module-level root insertion in `tools/context_packet.py`. | OP-01's reading (exit statuses `exit=0 exit=2`), plus OP-02's subprocess test passing and failing on revert | orchestrator:integration (integrated whole-tree gate, once) |

## Cards

### IMPL-1: Make the protected-payload script import its own package

**Source:** `docs/audits/operator-findings-20261004-2047-protected-payload-script-path.md#OP-01`, `#OP-02`
**Severity/Priority:** medium (OP-01), medium (OP-02)
**Workstream:** A — Script-mode import path
**Wave:** 1
**Reasoning tier:** standard
**Test baseline:** 4691 tests across 94 modules; `python3 tools/concurrent_test_run.py --depth full --timeout 3600`; measured at `6847e62e8b72d03bc84b9950877cbf160813d2a9` by the previous round's independent verifier, exit 1 with one pre-existing failure, `tests.test_asystent_historical_op16.AsystentHistoricalOP16Tests.test_exact_legacy_closure_acquires_fresh_bound_proof_without_new_implementation`, carried open as that round's `IV-01`. `323cd245` adds only that verification report. Modules: `tests.test_context_packet` 52 tests, unmeasured seconds.

#### Context

`tools/context_packet.py` is run as a script (`python3 <resolved-toolkit>/tools/context_packet.py protected-payload …`) by the route every protected verifier uses. Script mode puts `tools/`, not the repository root, on `sys.path`. On a three-token `/impl-verify` instruction, `protected_payload` reaches `from tools import report_preflight` at line 1229 and dies with `ModuleNotFoundError: No module named 'tools'`. A `hunt_brief` envelope dies the same way at line 1287. Its sibling CLIs avoid this with a module-level `if __package__ in {None, ""}: sys.path.insert(0, str(Path(__file__).resolve().parents[1]))`, as `tools/codex_thread.py:28-29`, `tools/inner_redispatch.py:23-24`, `tools/concurrent_test_run.py:45-48` and `tools/launch_preconditions.py:57-58` do. `context_packet.py` has none.

No test noticed because none runs the script. `test_protected_payload_cli_writes_payload_and_binding` calls `context_packet.main` in-process with a non-`/impl-verify` instruction. `tests/test_round_close.py`'s chain-head test calls `protected_payload` in-process.

#### Reading at guide time

`docs/audits/operator-findings-20261004-2047-protected-payload-script-path.md#OP-01` — `d=$(mktemp -d) && git -C "$d" init -q && printf '# Guide\n' > "$d/g.md" && printf '# Report\n' > "$d/a.md" && printf '# Report\n**Source:** \140g.md\140, \140v.md\140\n' > "$d/b.md" && git -C "$d" add -A && git -C "$d" -c user.name=t -c user.email=t@t commit -qm f && for r in a.md b.md; do python3 -c "import json,sys;r,t,b,p=sys.argv[1:];json.dump({'protected_dispatch':{'schema':'protected-dispatch-request-v1','root':r,'toolkit_root':t,'expected_base':b,'source_paths':['g.md',p],'envelope':{'probe':p},'instruction':'/impl-verify g.md '+p}},sys.stdout)" "$d" "$PWD" "$(git -C "$d" rev-parse HEAD)" "$r" > "$d.json"; python3 tools/context_packet.py protected-payload --context "$d.json" --output "$d.txt" --binding-output "$d.bind" >/dev/null 2>&1; printf 'exit=%s ' "$?"; done; echo`

Value at emission: `exit=1 exit=1` at `323cd245`. Both runs end in `ModuleNotFoundError: No module named 'tools'`. The repaired tree reads `exit=0 exit=2`. A repair that skips the chain-head reader reads `exit=0 exit=0` (E-06).

`docs/audits/operator-findings-20261004-2047-protected-payload-script-path.md#OP-02` — `python3 -m unittest tests.test_context_packet.LosslessContextPacketTests.test_protected_payload_script_runs_an_impl_verify_instruction` passes. Then revert the module-level root insertion in `tools/context_packet.py` in a scratch worktree and re-run the same command. It must fail with `ModuleNotFoundError: No module named 'tools'` in its failure message.

Value at emission: no such test exists

#### What to do

1. In `tools/context_packet.py`, add the module-level script-mode root insertion after the imports, in the sibling CLIs' exact form, with a one-line comment saying why: script mode puts only `tools/` on `sys.path`, and the `/impl-verify` and hunt-brief routes import `tools.` lazily. Leave both lazy imports where they are. Do not catch `ImportError` around them. A skipped chain-head check is exactly the false pass OP-01's second exit status exists to expose.
2. In `tests/test_context_packet.py`, add `test_protected_payload_script_runs_an_impl_verify_instruction` to `LosslessContextPacketTests`. It commits a stamped guide (`docs/impl-guides/p-impl-guide-20260101-1000.md`), a well-formed implementation report naming `none` as its previous head, and a second report naming the first as its previous head. For each report it runs `[sys.executable, <toolkit>/tools/context_packet.py, "protected-payload", …]` as a real subprocess. The subprocess runs with `cwd` at the toolkit root and with every `PYTHONPATH` entry that is empty or resolves to the toolkit root removed, so an inherited path cannot mask the defect. The instruction is `/impl-verify <guide> <report>`.
3. Assert on exact values only, never `assertIn` on read text (`ProseAssertionSubjectTests`). The return code is 0 for the well-formed report, with its stderr as the failure message so a regression prints the traceback, and the payload's last line equals the instruction. The return code is 2 for the wrong-head report, its decision is `blocked`, and its first reason's code token is `PROTECTED_CHAIN_HEAD_INVALID`.

Follow the pattern in: `tools/codex_thread.py:28-29` (insertion), `tests/test_round_close.py` `test_no_verifier_payload_is_built_on_a_report_naming_another_head` (payload last-line and refusal shape), and `tests/test_lifecycle_gate_dispatch.py`'s `sys.executable` + `tools/<script>.py` argv.

#### Scope
- Files: `tools/context_packet.py`, `tests/test_context_packet.py`
- New files: none
- Dependencies: none

#### Definition of Done
- [ ] `docs/audits/operator-findings-20261004-2047-protected-payload-script-path.md#OP-01`'s reading, re-executed verbatim from the repository root with that root absent from `PYTHONPATH`, prints `exit=0 exit=2`.
- [ ] `docs/audits/operator-findings-20261004-2047-protected-payload-script-path.md#OP-02`: `python3 -m unittest tests.test_context_packet.LosslessContextPacketTests.test_protected_payload_script_runs_an_impl_verify_instruction` passes, and with the root insertion reverted (scratch worktree) it fails with `ModuleNotFoundError: No module named 'tools'` in its failure message.
- [ ] Re-running the B-03 census command from the source report's `E-05` row no longer lists `context_packet.py`, because its module-level insertion takes it out of the census's no-insertion filter. The census prints exactly the seven CLIs that import no first-party package, each with `[]` (at `323cd245` it printed `context_packet.py [1229, 1287]` as well).
- [ ] `tests.test_context_packet` and `tests.test_round_close` pass, and `tests.test_lightweight_contract.ProseAssertionSubjectTests` passes over the new test body.
- [ ] Existing tests pass
- [ ] New tests cover the change
- [ ] Local gate block passes (`ruff format --check`, `ruff check`, `mypy` over the two files included)

#### Edge cases
- A launch context whose instruction is not exactly three `/impl-verify` tokens never reaches the lazy import, and its CLI result is byte-identical before and after the fix. The existing `test_protected_payload_cli_writes_payload_and_binding` keeps passing unchanged.
- An inherited `PYTHONPATH` naming the toolkit root, or an empty entry with `cwd` at the root, would mask the defect. The test removes both, so it fails on the unfixed tree even in a shell that exported the workaround.
- The insertion fires only in script mode (`__package__` empty). `python3 -m tools.context_packet` and in-process imports leave `sys.path` unchanged. Not testable as a separate assertion without asserting on `sys.path` internals; the existing in-process tests already import the module as `tools.context_packet` and pass unchanged.

#### Test scenarios
- **Unit:** none. The defect exists only across a process boundary.
- **Integration:** the subprocess test fails with `1 != 0` and a `ModuleNotFoundError: No module named 'tools'` traceback when the root insertion is removed. It fails with `0 != 2` when the chain-head check is skipped on `ImportError`, and passes with the insertion.

#### Dependencies
- Blocked by: none
- Blocks: nothing

## Execution plan

Resolve runtime and workspace mode per `references/runtime-execution.md`. Compose by ownership and dependencies first. The single card carries both findings because OP-02's test executes the file OP-01 changes (relation 1, a card's test reads a file it does not own), so the two cannot run as separate agents in one wave. The one agent is `standard`, and no wave splits by tier. All waves remain inside this guide's initial `/start-impl` attempt, and its fresh verify completes one round. The agent owns its listed files, and no agent line carries a tier range. Neither file is reached by any context-budget family (the CLAUDE.md family one-liner prints `reached by no family` for both), so no recorded value moves.

### Guide execution wave 1
- **Agent 1 — Workstream A: Script-mode import path** — IMPL-1 — files: `tools/context_packet.py`, `tests/test_context_packet.py` — complexity: S — reasoning: standard

### Guide execution wave 2 (sequential) — Integration
- Relation forced by: dependency — integration follows every card
- Integrate the writer's commit and run the integrated whole-tree gate once. The orchestrator owns the verdict run, and the agent runs only its named targeted classes.

| Guide execution wave | Agents | Cards | Complexity | Reasoning | Start profile | Dependencies | Target repository | Fast lane | Wave lane | Full lane |
|-------|--------|-------|------------|-----------|---------------|---------------|--------------------|-----------|-----------|-----------|
| 1 | 1 | 1 | S | standard | default | none | `/Users/botmateusz/workspaces/claude/claude-skills` | `full — no shallower recall admission` | `full — no shallower recall admission` | `python3 tools/concurrent_test_run.py` |
| 2 | 1 sequential | integration | S | standard | default | wave 1 | `/Users/botmateusz/workspaces/claude/claude-skills` | `full — no shallower recall admission` | `full — no shallower recall admission` | `python3 tools/concurrent_test_run.py` |

Worker targeted commands: the card's DoD names its modules. Run those named classes, never the whole suite, in the worker (one gate runner per round). The parent runs the integrated full gate once. Fresh verification owns its independent full gate, because this toolkit has no full-gate reuse boundary.

## Handoff
- Source: `docs/audits/operator-findings-20261004-2047-protected-payload-script-path.md`
- Scope: `docs/audits/operator-findings-20261004-2047-protected-payload-script-path.md#OP-01`, `docs/audits/operator-findings-20261004-2047-protected-payload-script-path.md#OP-02`
- State: `planned`
- Evidence: `16d7cc1ba775fc80b684f140f069af04122f8d32`; source report committed through the staged-role gate; baseline gate 4691 tests at `6847e62e`
- Next: `/start-impl docs/impl-guides/operator-findings-20261004-2047-protected-payload-script-path-impl-guide-20261004-2052.md`
