*plumbrule v12.0.1*

# Workstream report — round 5, wave 1, Agent 1, Workstream A: routing

Returned verbatim by the delegated Codex runtime (standalone codex-cli 0.153.4, **gpt-5.6-sol at ultra**, resolved from the contract's advisory table for `high`), one of two agents run **concurrently** as daemon-hosted threads (thread `01a072ba-7476-7cd3-9576-1d5aae9e93bc`, `turn/completed` after 2103.0 s, 18,665,585 tokens of which 18,119,040 cached input and 61,250 output). Its bytes are the producing commit `0f9c2c1` on `main`, cherry-picked from the writer's own worktree commit. Every figure is a claim the orchestrator re-measured; the round's implementation report carries the re-measurement.

```text
Workstream A: routing — complete
Base: 64075b7788389d44b5ad3ca12deb907050f19dff
Commit: not committed — orchestrator integrates

IMPL-1: OK
  Root cause/Fix: `declare` echoed the executed pair without resolving the contract table, while grants pinned Astra literally. Added structural tier/profile resolution, resolved-pair preflight, explicit degradation handling, silent-disagreement refusal, and eight table-derived model/route grants.
  Reading re-run: {'tools_resolve_a_tier_to_a_pair': True, 'advisory_table_routes_high_to_sol': True, 'distinct_models_pinned_by_grants': ['gpt-5.6-luna', 'gpt-5.6-sol', 'gpt-5.6-terra', 'gpt-6-astra'], 'control_grants_exist': True}
  DoD: 9/9 | Tests: 8 new | Files: .claude/settings.json, tools/codex, tools/codex_thread.py, tools/launch_preconditions.py, tools/round_evidence.py, tests/test_launch_preconditions.py, tests/test_round_evidence.py, tests/test_lightweight_contract.py

Summary: 1 implemented, 0 failed | Tests: +8 new
Gates: unittest exit 0 — 218 tests, OK; ruff format exit 0 — 207 files formatted; ruff check exit 0 — all checks passed; mypy exit 0 — 22 source files clean / left to integration: whole-tree, coverage floors, wave gate, commit, independent verification
Changed paths: .claude/settings.json, tests/test_launch_preconditions.py, tests/test_lightweight_contract.py, tests/test_round_evidence.py, tools/codex, tools/codex_thread.py, tools/launch_preconditions.py, tools/round_evidence.py
Terminal state: complete
Workspace closeout: HEAD unchanged; exactly eight owned paths modified and unstaged; index empty; no untracked files
Deviations: Grant sandbox mapping was under-specified; used Astra/read-only and Sol/Luna/Terra/workspace-write so routed implementation workers can write. WARNING: degradation transport has two executor adapters sharing `record_launch`.
Blocked: Session-memory receipt only, not IMPL-1 — writing `/Users/botmateusz/workspaces/obsidian/brain/AI/Sessions/2026-09-05-2033-codex-impl-1-delegation-routing.md` was rejected because it is outside the writable project.
```
