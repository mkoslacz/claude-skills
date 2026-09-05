*plumbrule v12.0.1*

# Workstream report — round 5, wave 2, Agent 3, Workstream C: child-thread provenance

Returned verbatim by the delegated Codex runtime (standalone codex-cli 0.153.4, **gpt-5.6-sol at ultra**, declared by `declare` as `resolved: gpt-5.6-sol/ultra from high/default` — the first declaration of the cycle written by the resolver), a daemon-hosted thread (`01a072e5-5b19-7802-9261-816f895268d3`, `turn/completed` after 2242.7 s, 18,844,292 tokens of which 18,347,520 cached input and 79,989 output). Branch **bind**, selected by the orchestrator's live child-thread observation handed to the writer. Its bytes are `W2` `a804598`. The ten socket-class errors it reports are the sandbox's; run outside it, eight assertions failed for one reason the writer could not see — the relocated fixture's socket path is measured unresolved while the client resolves it (`F-21`), repaired in `I2`.

```text
Workstream C: child-thread provenance — complete
Base: 87f0b0f2564412b67f17f7306784773e95f53f67
Commit: not committed — orchestrator integrates

IMPL-3: OK
  Branch wired: bind — from the observation handed to you
  Root cause/Fix: Live root 01a072bc-2ffe-75b1-ad76-78bda368e8b7 and child 01a072bc-72e2-7481-a4ef-1a80a5ef82ca proved parentThreadId, subAgent source and readable rollout paths. The single-rollout adapter could not attribute child bytes and prioritized the root session_id inside child rollouts. The fix records child manifests, validates lineage/path/source, reads each child’s own model/effort and terminal event at capture time, uses root spawn events when thread/list lags, and refuses unbound launches as DELEGATED_CHILDREN_UNREADABLE.
  Reading re-run: {'adapter_reads_child_threads': True, 'contract_documents_spawn_agent': True, 'contract_binds_child_evidence': False, 'control_adapter_read': True}
  DoD: 4/4 worker-owned | Tests: 10 new | Files: tools/protected_runtime_record.py, tools/codex_thread.py, tools/launch_preconditions.py, tests/test_protected_runtime_record.py, tests/test_codex_thread.py, tests/test_launch_preconditions.py

Summary: 1 implemented, 0 failed | Tests: +10 new
Gates: unittest exit 1 — Ran 98 tests in 16.786s, FAILED (errors=10); all 10 are the declared sandbox refusal `PermissionError: [Errno 1] Operation not permitted` at `FakeServer.__init__` → `self.listener.bind(str(self.path))`:
  tests.test_codex_thread.CodexThreadTests.test_cli_against_fake_daemon_records_argv_and_never_reads_user_config
  tests.test_codex_thread.CodexThreadTests.test_cli_missing_completion_exits_nonzero_within_bound
  tests.test_codex_thread.CodexThreadTests.test_drop_after_thread_start_never_reports_success
  tests.test_codex_thread.CodexThreadTests.test_failed_terminal_returns_nonzero
  tests.test_codex_thread.CodexThreadTests.test_fragmentation_ping_and_large_request_use_real_websocket_frames
  tests.test_codex_thread.CodexThreadTests.test_initialize_error_is_named_and_resolution_never_starts_a_thread
  tests.test_codex_thread.CodexThreadTests.test_invalid_upgrade_is_refused
  tests.test_codex_thread.CodexThreadTests.test_missing_completion_times_out_with_named_non_success
  tests.test_codex_thread.CodexThreadTests.test_ordered_websocket_sequence_pins_coordinates_and_locates_native_rollout
  tests.test_codex_thread.CodexThreadTests.test_read_only_resolution_selects_daemon_without_turn_or_config
  Focused non-socket tests: exit 0 — Ran 10 tests, OK
  ruff format --check: exit 0 — 207 files already formatted
  ruff check: exit 0 — All checks passed
  mypy: exit 0 — Success, 22 source files
  Left to integration: managed probe, whole-tree run, coverage floors, wave gate, commit and independent verification
Changed paths: tests/test_codex_thread.py, tests/test_launch_preconditions.py, tests/test_protected_runtime_record.py, tools/codex_thread.py, tools/launch_preconditions.py, tools/protected_runtime_record.py
Terminal state: complete
Workspace closeout: dirty as required — six owned modified paths, all unstaged; index empty; HEAD remains 87f0b0f2564412b67f17f7306784773e95f53f67
Deviations: none in card scope; tools/codex remains byte-unchanged because its imported codex_launcher_main now enforces the refusal
Blocked: session-memory receipt only — `patch rejected: writing outside of the project; rejected by user approval settings`; card implementation is not blocked
```
