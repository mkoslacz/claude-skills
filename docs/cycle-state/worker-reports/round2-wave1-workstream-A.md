*plumbrule v12.0.1*

# Workstream report — round 2, wave 1, Workstream A

Returned verbatim by the **delegated Codex runtime** (`gpt-6-astra`, effort `xhigh`, `codex exec --cd . --sandbox workspace-write`). Every figure here is a **claim** the orchestrator re-measured before it entered any lifecycle artifact; the two extra failing modules this report names were re-run outside the sandbox and pass.

```text
Workstream A: writer evidence — blocked at full-tree acceptance; code changes delivered
Base: ace79f793c435a211f7d6af97602ad8e07bc72a9
Commit: not committed — orchestrator integrates

IMPL-1: Writer evidence a round can actually produce FAILED
  Reading chosen: A. Provenance admits isolated commits and cherry-picks. B was rejected because the documented commit sequence cannot preserve HEAD equality.
  Root cause/Fix: Replaced equality-only admission with terminal-receipt binding, Git ancestry, exact changed-path unions and produced-object checks. Later report commits require their own writer evidence. Published the barrier in start-impl.
  DoD: 8/9 — full-tree acceptance blocked | Tests: 8 new
  Files: references/runtime-execution.md, start-impl/SKILL.md, tools/protected_runtime_record.py, tools/worker_terminal_record.py, tests/test_protected_runtime_record.py, tests/test_worker_terminal_record.py, tests/test_runtime_execution_contract.py, tests/test_skill_behaviour.py, tests/fixtures/skill-behaviour/context-budget.json, CLAUDE.md
  Reading re-run: {'verification_reports': 189, 'blocked_on_writer_owners': 9, 'start_impl_states_the_writer_barrier': True, 'runtime_execution_states_the_writer_barrier': True, 'control_some_report_is_not_blocked': True}

IMPL-2: A mandatory gate says where it can read only half its subject FAILED
  Decision recorded: Fail the gate. The named half-pair outcome exits 1 because a model without effort cannot establish agreement with the assigned pair.
  Root cause/Fix: Added half-pair rows and counts, preserving absent effort as null. Neither coordinate remains refused/2; complete Codex pairs remain unchanged.
  DoD: 6/7 — full-tree acceptance blocked | Tests: 3 new
  Files: tools/tier_honouring.py, tests/test_tier_honouring.py
  Reading re-run: {'records': 1539, 'records_carrying_model': 545, 'records_carrying_effort': 0, 'tool_names_a_half_pair_runtime': True, 'control_records_were_found': True}

Summary: 0 implemented to full DoD, 2 failed acceptance; both code changes delivered | Tests: +11 new

Gates:
  Requested six-module unittest command: exit 0 — Ran 631 tests in 27.147s, OK.
  skill_payload_budget.py: exit 0 — total 544678 B; start-impl 39562 B.
  ruff format --check .: exit 0 — 200 files already formatted.
  ruff check .: exit 0 — All checks passed!
  mypy: exit 0 — Success: no issues found in 18 source files.
  concurrent_test_run.py: exit 1 — Ran 2746 tests in 288.0s across 55 modules (4 failed).
  Failing modules: tests.test_report_content_contract, tests.test_gate_reader_scope_contract, tests.test_scratch_workspace_contract, tests.test_managed_probe_entrypoint_contract.
  First two are operator-reserved. Last two encounter sandbox restrictions.
  Earlier full run: exit 1 — 2746 tests in 261.0s, 5 failed modules. Fixed the additional lifecycle_gate_dispatch failure by declaring the new test's gate scope.
  Post-fix runtime-contract + dispatcher tests: exit 0 — 267 tests, OK.
  Iteration runs: 6 targeted tests exit 0; 336 tests exit 1 with 2 failures; 631 tests exit 1 with 13 failures. Those defects were repaired.
  Scoped coverage report: exit 0 — protected_runtime_record 82%, worker_terminal_record 69%, tier_honouring 96%.
  Left to integration: wave gate, tier-honouring check, finding_guard.py check, installation, commit, integrated whole-tree verdict and independent verification.

Changed paths:
 M CLAUDE.md
 M references/runtime-execution.md
 M start-impl/SKILL.md
 M tests/fixtures/skill-behaviour/context-budget.json
 M tests/test_protected_runtime_record.py
 M tests/test_runtime_execution_contract.py
 M tests/test_skill_behaviour.py
 M tests/test_tier_honouring.py
 M tests/test_worker_terminal_record.py
 M tools/protected_runtime_record.py
 M tools/tier_honouring.py
 M tools/worker_terminal_record.py

Terminal state: blocked
Workspace closeout: twelve owned files intentionally remain uncommitted; HEAD unchanged.

Deviations:
  Context bookkeeping required correction after the first re-record omitted top-level maxima and the mandated-round totals. Final maxima: review 148906 B; delivery 178234 B. Ceilings unchanged.
  Pre-change code was exercised on the reconstructed ten-path round and refused with “worker 'writer-a' final HEAD differs from expected base” and “writer final HEAD differs from expected/admitted HEAD”.
  Managed Card walk coverage is not claimed.

Blocked:
  Full-tree acceptance: “generic child probes cannot nest the native filesystem-write boundary”; scratch tests also encounter “PermissionError: [Errno 1] Operation not permitted: 'ps'”.
  Probe diagnostic refused before allocation and reported clean owner closeout.
  Session note could not be written: the local vault is outside writable roots. Memory MCP requires approval, unavailable under policy never.
```
