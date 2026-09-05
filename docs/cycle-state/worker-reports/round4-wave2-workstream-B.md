*plumbrule v12.0.1*

# Workstream report — round 4, wave 2, Workstream B

Returned verbatim by the delegated Codex runtime (standalone codex-cli 0.153.4, gpt-6-astra, xhigh). Every figure is a claim the orchestrator re-measured. `IMPL-4: FAILED` is the sandbox's verdict — `workspace-write` denies Unix-socket bind and connect, so no socket test ran on the writer's host — not the code's: the orchestrator's own live `--resolve` through the delivered client reached the daemon (`route: app-server`), and the one whole-tree failure that sandbox hid is recorded as `F-11`.

```text
Workstream B: the delegated launch — partial
Base: da3b8da3397bab805ded0c0f94ad038519b74f14
Commit: not committed — orchestrator integrates

IMPL-3: OK
  Root cause/Fix: PATH-dependent binary selection replaced with managed-standalone resolution; launcher records dispatched argv, binary and version before declaration.
  Launcher language and how it is gated: Python; tools/codex explicitly included in Ruff and mypy.
  DoD: 7/8; CI remains unmeasured | Tests: 9 new
  Files: tools/codex, tools/launch_preconditions.py, tools/round_evidence.py, tools/tier_honouring.py, .claude/settings.json, pyproject.toml, tests/test_lightweight_contract.py, tests/test_launch_preconditions.py, tests/test_tier_honouring.py
  Reading re-run: {'codex_installs_on_this_host': 2, 'grants_pinning_an_absolute_binary': 2, 'section_names_which_binary_to_launch': False, 'control_the_section_pins_a_sandbox': True}

IMPL-4: FAILED
  Root cause/Fix: Added daemon WebSocket client, pinned launch coordinates, bounded completion handling, rollout lookup and explicit route resolution.
  Live read-only check: no thread/list result. Connection refused before initialize:
  CODEX_DAEMON_UNAVAILABLE: /Users/botmateusz/.codex/app-server-control/app-server-control.sock: [Errno 1] Operation not permitted
  DoD: 4/8; socket integration and live observation remain unmeasured | Tests: 17 new
  Files: tools/codex_thread.py, tests/test_codex_thread.py, .claude/settings.json, tests/test_lightweight_contract.py

Summary: 1 implemented, 1 failed validation | Tests: +26 new

Gates:

- Requested five-module unittest command: exit 1; 219 tests, 10 errors, all `PermissionError` at fake-server `socket.bind()`. Remaining 209 passed.
- Additional `tests.test_codex_thread.BufferedWireTests`: exit 0; 4 tests passed.
- `python3 -m ruff format --check .`: exit 0; 205 files formatted.
- `python3 -m ruff check .`: exit 0.
- `python3 -m mypy`: exit 0; 21 source files.
- Shellcheck: not applicable; launcher is Python.
- Whole-tree run, wave gate, coverage, commit and independent verification: left to integration.

Changed paths:

```text
.claude/settings.json
pyproject.toml
tests/test_codex_thread.py
tests/test_launch_preconditions.py
tests/test_lightweight_contract.py
tests/test_tier_honouring.py
tools/codex
tools/codex_thread.py
tools/launch_preconditions.py
tools/round_evidence.py
tools/tier_honouring.py
```

Terminal state: blocked
Workspace closeout: retained with uncommitted changes; unchanged HEAD; empty index; changes confined to ownership.

Deviations:

- Recorded-argv admission applies to `declare --calls` and launcher dispatch; direct in-process `declare()` retains its existing low-level API.
- Launchers require `--launch-context` JSON naming `guide`, `wave`, `agent`, `record`, `catalogue`, `calls`, and `output`.
- Added buffered-wire tests after socket refusal. Socket tests were neither skipped nor rerun.
- Managed card-walk probes remain unexecuted.

Blocked: sandbox denies Unix socket bind/connect. No live thread or turn was started.

Local memory note was not written: `/Users/botmateusz/workspaces/obsidian/brain/AI/Sessions/` is outside writable roots, and approval policy is `never`.
```
