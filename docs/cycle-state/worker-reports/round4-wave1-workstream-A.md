*plumbrule v12.0.1*

# Workstream report — round 4, wave 1, Workstream A

Returned verbatim by the delegated Codex runtime (standalone codex-cli 0.153.4, gpt-6-astra, xhigh). Every figure is a claim the orchestrator re-measured.

```text
Workstream A: provenance and admission — complete
Base: 896e199f38022f7e2f1c23686ab24b602c19d881
Commit: not committed — orchestrator integrates

IMPL-1: OK
  Root cause/Fix: Admit the verbatim writer commit plus a separately attributed integration commit without weakening blob equality. Persist captured objects, capture timestamps and closeout evidence; support mixed-runtime writer records and generated admitted-state.
  Line 254 after change:         if changed == entries:
  (Unchanged bytes; now line 269.)
  DoD: 10/12 checked locally; whole-tree/CI checks left to integration | Tests: 19 new | Files: tools/round_evidence.py, tools/worker_terminal_record.py, tools/protected_runtime_record.py, tests/test_round_evidence.py, tests/test_worker_terminal_record.py, tests/test_protected_runtime_record.py
  Reading re-run: {'resolve_requires_exact_equality': True, 'mentions_an_integrator_or_repair_writer': True, 'control_the_resolver_exists': True}

IMPL-2: OK
  Root cause/Fix: Bind staged evidence to blob OIDs. Add orchestrator-only --then-commit with an immediate plan/blob comparison and an index-only commit through the hardened Git runner.
  DoD: 5/8 checked locally; coverage, whole-tree and CI checks left to integration | Tests: 9 new | Files: references/finding_guard.py, tools/lifecycle_gate_dispatch.py, tests/test_finding_guard.py, tests/test_lifecycle_gate_dispatch.py
  Reading re-run: {'files_saying_stage_by_exact_path': 2, 'files_forbidding_a_commit_while_foreign_work_is_staged': 0, 'control_all_three_files_were_read': True}

Summary: 2 implemented, 0 failed | Tests: +28 new

Gates:
  python3 -m unittest tests.test_round_evidence tests.test_worker_terminal_record tests.test_protected_runtime_record tests.test_launch_preconditions tests.test_lifecycle_gate_dispatch tests.test_finding_guard
    Final exit 0: Ran 471 tests in 177.235s — OK.
    Initial exit 1: Ran 471 tests in 157.752s — one new fixture error, subsequently corrected.
  python3 -m ruff format --check .
    Exit 0: 202 files already formatted.
  python3 -m ruff check .
    Final exit 0: All checks passed! Initial exit 1: two B023 errors, corrected.
  python3 -m mypy
    Final exit 0: Success: no issues found in 19 source files. Initial exit 1: one optional-runtime type error, corrected.
  Whole-tree run, coverage floors, wave gate, commit and independent verification: left to integration.

Changed paths:
  references/finding_guard.py
  tests/test_finding_guard.py
  tests/test_lifecycle_gate_dispatch.py
  tests/test_protected_runtime_record.py
  tests/test_round_evidence.py
  tests/test_worker_terminal_record.py
  tools/lifecycle_gate_dispatch.py
  tools/protected_runtime_record.py
  tools/round_evidence.py
  tools/worker_terminal_record.py

Terminal state: complete
Workspace closeout: 10 owned paths modified; index empty; no untracked paths; HEAD unchanged; zero mandatory-path Markdown changes.

Deviations:
  Dirty pre-commit captures require a later live, clean workspace reading; a removed dirty workspace refuses. This reconciles capture-before-W with clean closeout.
  The pre-change two-commit fixture was measured against base code loaded in memory: ownership overlap refusal reproduced.
  Managed card-walk probes and independent verification were not run; delegated execution supplied scoped tests only.
  Unittest emitted no per-test duration distribution.
  Vault note not written: /Users/botmateusz/workspaces/obsidian/brain/AI/Sessions/ is outside sandbox writable roots. MCP search required approval unavailable under policy never.

Blocked: none for implementation.
```
