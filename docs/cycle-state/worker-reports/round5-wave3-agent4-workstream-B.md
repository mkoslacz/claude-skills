*plumbrule v12.0.1*

# Workstream report — round 5, wave 3, Agent 4, Workstream B: the wave launcher and its contract

Returned verbatim by the delegated Codex runtime (standalone codex-cli 0.153.4, **gpt-5.6-sol at ultra**, declared by `declare` as `resolved: gpt-5.6-sol/ultra from high/default`), a daemon-hosted thread (`01a0730c-83a0-7391-b92f-fb9f616b8929`, `turn/completed` after 2430.3 s, 16,227,016 tokens of which 15,750,144 cached input and 78,899 output). Its bytes are the producing commit `fa6c60a` in its own worktree, on `main` as `W3` `6e026bd`. The twelve socket-class refusals it reports are the sandbox's (`socket.bind` → `PermissionError`); the same four modules run outside it read `Ran 339 tests … OK`, and both readings the source report owns for `IMPL-2` and `IMPL-5` return every key `True` at `W3`. The "V3 memory note" it could not write is not a card artifact and nothing is owed for it: the orchestrating session writes the session note.

```text
Workstream B: the wave launcher and its contract — complete
Base: e6966575f7670bba9b3843798d0a2522f00047f9
Commit: not committed — orchestrator integrates

IMPL-2: OK
  Root cause/Fix: Single-agent launch recording could not declare a complete multi-agent wave. Added one shared declaration, live catalogue read, detached worktree/context/record per agent, full-prefix brief admission, and concurrent AppServer turns with isolated blocked outcomes.
  Reading re-run: {'start_impl_names_one_thread_or_worktree_per_agent': True, 'contract_names_parallel_delegated_agents': True, 'collect_accepts_many_captures': True, 'control_start_impl_read': True}
  DoD: 7/7 | Tests: 8 new | Files: tools/codex_wave.py, tests/test_codex_wave.py, start-impl/SKILL.md, references/runtime-execution.md, tests/test_runtime_execution_contract.py

IMPL-5: OK
  Root cause/Fix: Verifier hand-offs did not require admitted-state against current HEAD. Added the byte-identical pre-launch rule to both skills and a mutation-sensitive reader.
  Reading re-run: {'impl_verify_requires_admission_before_launch': True, 'start_impl_requires_admission_before_launch': True, 'control_both_read': True}
  DoD: 4/4 | Tests: 2 new | Files: start-impl/SKILL.md, impl-verify/SKILL.md, tests/test_lightweight_contract.py

Summary: 2 implemented, 0 failed | Tests: +10 new
Gates: unittest exit 1 — 405 run, 0 failures, 12 expected AF_UNIX errors; skill_payload_budget exit 0 — start-impl 43,877 B; ruff format exit 0 — 209 files formatted; ruff check exit 0; mypy exit 0 — 23 source files / left to integration: socket-capable and whole-tree runs, context-budget re-record, coverage floors, wave gate, commit, independent verification
Changed paths: tools/codex_wave.py, tests/test_codex_wave.py, start-impl/SKILL.md, impl-verify/SKILL.md, references/runtime-execution.md, tests/test_runtime_execution_contract.py, tests/test_lightweight_contract.py
Terminal state: complete
Workspace closeout: HEAD unchanged; dirty and unstaged with exactly five modified and two untracked owned paths; index empty; no commit
Deviations: none
Blocked: No card blocker. Each socket test below was refused at socket.bind with exact evidence PermissionError: [Errno 1] Operation not permitted: tests.test_codex_wave.CodexWaveTests.test_missing_completion_blocks_only_that_agent_and_keeps_peer_record; tests.test_codex_wave.CodexWaveTests.test_two_agents_start_before_either_completes_and_keep_separate_artifacts; tests.test_codex_thread.CodexThreadTests.test_cli_against_fake_daemon_records_argv_and_never_reads_user_config; test_cli_missing_completion_exits_nonzero_within_bound; test_drop_after_thread_start_never_reports_success; test_failed_terminal_returns_nonzero; test_fragmentation_ping_and_large_request_use_real_websocket_frames; test_initialize_error_is_named_and_resolution_never_starts_a_thread; test_invalid_upgrade_is_refused; test_missing_completion_times_out_with_named_non_success; test_ordered_websocket_sequence_pins_coordinates_and_locates_native_rollout; test_read_only_resolution_selects_daemon_without_turn_or_config. The required V3 memory note could not be written: patch rejected: writing outside of the project; rejected by user approval settings. Memory curation is due: 522 notes versus 469 indexed, lag 53.
```
