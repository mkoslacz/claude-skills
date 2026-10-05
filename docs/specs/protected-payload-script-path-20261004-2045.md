# Specification — protected-payload script-mode import path

**Toolkit version:** 15.4.1
**Target:** `/Users/botmateusz/workspaces/claude/claude-skills`, base `323cd2458c77247e2c0a5604ea6c8535ce5bdcfd`
**Input:** Mateusz's request of 2026-10-04 (conversation): `python3 tools/context_packet.py
protected-payload --context <launch-context.json> --output <prompt.txt> --binding-output
<binding.json>`, run from the repository root with `protected_dispatch.instruction` equal to
`/impl-verify <guide> <impl-report>` (exactly three tokens), crashes at `tools/context_packet.py`
line 1229 (`from tools import report_preflight`) with `ModuleNotFoundError: No module named
'tools'`, because script mode puts `tools/` rather than the repository root on `sys.path`. The
workaround was `PYTHONPATH="<repo>:$PYTHONPATH"`. The route is the one
`references/runtime-execution.md` → `### Protected dispatch payload` documents for every protected
verifier.
**Status:** draft — not a lifecycle artifact; promotion writes the source report

## Asked for
1. The documented protected-payload CLI route no longer crashes when run as
   `python3 tools/context_packet.py` with an `/impl-verify <guide> <impl-report>` instruction and
   no repository root on `PYTHONPATH`. The fix follows the pattern other `tools/` modules already
   use: a module-level `if __package__ in {None, ""}: sys.path.insert(0, <repository root>)`.
   Acceptance: on a committed fixture target the CLI exits 0 for a well-formed report and exits 2
   with `PROTECTED_CHAIN_HEAD_INVALID` for a report naming the wrong previous head. The second
   reading proves the chain-head reader actually ran, rather than being skipped.
2. A test runs that CLI as a real subprocess with an `/impl-verify` instruction and asserts that it
   does not crash. Acceptance: the test passes with the fix and fails when the fix is reverted.
3. A check of whether any other `tools/*.py` CLI imports `tools.` lazily inside functions without
   that path setup. Acceptance: a reproducible census, with every other offender it finds fixed
   the same way.

## Proposed (not asked for)
1. P1 — a permanent contract test that runs the census of item 3 on every gate run. It would fail
   when any `tools/*.py` script with a `__main__` block imports `tools`, `references` or `tests`
   without the module-level root insertion. It catches the next such module before an operator
   does. · **accept / drop / defer** — this serves future maintainers. It costs one AST reader to
   maintain. A structural reader that recognises "the insertion" also risks false positives on a
   differently-spelled but correct setup. Unanswered: not promoted.

## Open questions
- None. The census at the base (item 3) finds `tools/context_packet.py` as the only script-mode CLI
  importing a first-party package without the insertion. Its only two such imports are lines 1229
  and 1287, and the module-level fix covers both.

## Out of scope
- `python3 -m tools.context_packet` and in-process callers, which already resolve `tools`.
- The duplicate-module property of script mode (`__main__` beside `tools.context_packet` once a
  lazily imported module imports `tools.context_packet`). Every other script-mode CLI here already
  has it. The only `context_packet` consumer on this path, `round_close`, catches its own
  `PacketRefused` copy.
- Any change to `references/runtime-execution.md`, whose documented command is correct once the
  CLI works.
