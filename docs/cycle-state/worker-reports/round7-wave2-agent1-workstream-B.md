*plumbrule v12.0.1*

# Workstream report — round 7, wave 2, Agent 1, Workstream B

Returned verbatim by the delegated writer on the **Claude harness** (`D-14`: the Codex account's usage limit, `F-25`; Workflow run `wf_39f4e9ca-9f5`, agent `aed96eae06bfe4708`, declared `claude-opus-5`/`xhigh` for tier `high`), one worktree each; its bytes are the producing commit `6f47d4a`, cherry-picked onto `main`. Its claims were re-measured by the orchestrator before the commit.

```text
All gates green at the final tree state. Writing the workstream report.

Workstream B: the probe form and the listing mode — complete
Base: edc6b628e6c96ad2af9d59502f75b8380bb715d4 (observed ad535d725f7b1cf7d554490ba93410717676c511, a clean ancestor; `git merge --ff-only edc6b628e6c96ad2af9d59502f75b8380bb715d4` → edc6b628e6c96ad2af9d59502f75b8380bb715d4; protocol digest recomputed after recovery, matches sha256:c3f0a88fd40ee35dc413f742d1d6c8e6d9bee976848da285d67d7832991214fd)
Commit: not committed — orchestrator integrates

IMPL-6: OK
  Root cause/Fix: `admitted-state` could only read the collection through a verifier's native record that does not exist before the launch it is supposed to precede; `admitted_probe` derives the collection half alone — head equality, projection, writer union, closeouts — records `probe` as both owners with no verifier coordinate, and both skills' pre-launch sentence now names `admitted-state --probe`.
  Reading re-run: `{'admitted_state_has_a_probe_form': True, 'both_skills_name_the_probe_form': True, 'both_skills_require_admission_before_launch': True, 'control_subcommand_found': True}`
  DoD: 7/7 | Tests: 5 new | Files: /Users/botmateusz/workspaces/claude/claude-skills/.claude/worktrees/wf_39f4e9ca-9f5-1/tools/round_evidence.py, /Users/botmateusz/workspaces/claude/claude-skills/.claude/worktrees/wf_39f4e9ca-9f5-1/tests/test_round_evidence.py, /Users/botmateusz/workspaces/claude/claude-skills/.claude/worktrees/wf_39f4e9ca-9f5-1/start-impl/SKILL.md, /Users/botmateusz/workspaces/claude/claude-skills/.claude/worktrees/wf_39f4e9ca-9f5-1/impl-verify/SKILL.md, /Users/botmateusz/workspaces/claude/claude-skills/.claude/worktrees/wf_39f4e9ca-9f5-1/tests/test_lightweight_contract.py
  DoD bullet 2 measured live on this repository, not only on a fixture: a real collection built from this checkout's own commits (writer HEAD~2→HEAD~1, integration HEAD~1→HEAD) gives `python3 tools/round_evidence.py admitted-state --probe --root . --collected <collection> --head edc6b628e6c96ad2af9d59502f75b8380bb715d4` exit **0**, printing `{'admission_kind': 'probe', 'canonical_cwd': …, 'execution_owner': 'probe', 'expected_base': 'edc6b628…', 'verdict_owner': 'probe', 'writers': ['codex:A', 'orchestrator:integration']}` with no verifier coordinate. Both stale directions refuse, exit **1**: a stale `--head` → `round evidence blocked: admitted head eee1e641… is not the checkout's HEAD edc6b628…`; a collection that stops short of HEAD → `round evidence blocked: admitted tree changed paths differ from terminal writer union`. Edge case measured: `python3 tools/protected_runtime_record.py --runtime claude --native <jsonl> --state <probe state>` → `BLOCKED: admitted repository state is missing admission_started_at`, exit **1**.

IMPL-12: OK
  Root cause/Fix: the client had no read-only listing, so round 4's live daemon check meant hand-written JSON-RPC; `--list-threads <sourceKind>[,…]` does `initialize` → `initialized` → `thread/list` (cursor-paged), prints one JSON line per row carrying `id`, `sourceKind`, `status.type` and `path`, starts no turn and reads no thread, resolves the probe pair and pins `--sandbox read-only`, and records its launch context like every other dispatch.
  Reading re-run: `{'client_has_a_read_only_thread_listing_mode': True, 'listing_reads_status_notLoaded': True, 'control_client_read': True}`
  DoD: 5/6 | Tests: 5 new | Files: /Users/botmateusz/workspaces/claude/claude-skills/.claude/worktrees/wf_39f4e9ca-9f5-1/tools/codex_thread.py, /Users/botmateusz/workspaces/claude/claude-skills/.claude/worktrees/wf_39f4e9ca-9f5-1/tests/test_codex_thread.py
  Unsatisfied bullet: the live `--list-threads exec` run recorded in the implementation report — the card assigns it to the orchestrator ("the card's DoD, not the writer's job") and this brief forbids starting a Codex session. Everything the writer owes is delivered and driven against the fake app-server, including the wire order `["initialize", "initialized", "thread/list"]` and `sourceKinds: ["exec"]`.

Gates: `python3 -m unittest tests.test_codex_thread` — exit **0**, `Ran 25 tests in 11.313s` / `OK`. `python3 -m unittest tests.test_round_evidence tests.test_lightweight_contract tests.test_lifecycle_gate_dispatch` — exit **0**, `Ran 193 tests in 46.285s` / `OK`. `python3 -m ruff format --check .` — exit **0**, `209 files already formatted`. `python3 -m ruff check .` — exit **0**, `All checks passed!`. `python3 -m mypy` — exit **0**, `Success: no issues found in 23 source files`. `python3 tools/skill_payload_budget.py` — exit **0**, `start-impl 43885 B ok`, `impl-verify 36129 B ok`, `target: 43900 B` (15 B of headroom left; IMPL-8 shares this file one wave later). Each gate was issued as its own command with its own captured exit status, never chained. An earlier three-module run was cut and re-run because a lint fix moved its input after it started.

Changed paths: /Users/botmateusz/workspaces/claude/claude-skills/.claude/worktrees/wf_39f4e9ca-9f5-1/impl-verify/SKILL.md, /Users/botmateusz/workspaces/claude/claude-skills/.claude/worktrees/wf_39f4e9ca-9f5-1/start-impl/SKILL.md, /Users/botmateusz/workspaces/claude/claude-skills/.claude/worktrees/wf_39f4e9ca-9f5-1/tests/test_codex_thread.py, /Users/botmateusz/workspaces/claude/claude-skills/.claude/worktrees/wf_39f4e9ca-9f5-1/tests/test_lightweight_contract.py, /Users/botmateusz/workspaces/claude/claude-skills/.claude/worktrees/wf_39f4e9ca-9f5-1/tests/test_round_evidence.py, /Users/botmateusz/workspaces/claude/claude-skills/.claude/worktrees/wf_39f4e9ca-9f5-1/tools/codex_thread.py, /Users/botmateusz/workspaces/claude/claude-skills/.claude/worktrees/wf_39f4e9ca-9f5-1/tools/round_evidence.py

Terminal state: complete

Workspace closeout:
```
 M impl-verify/SKILL.md
 M start-impl/SKILL.md
 M tests/test_codex_thread.py
 M tests/test_lightweight_contract.py
 M tests/test_round_evidence.py
 M tools/codex_thread.py
 M tools/round_evidence.py
```

Deviations:
1. **"admitted head equal" resolved to the checkout's HEAD.** Two readings competed: `--head` equal to an admitted head the collection records, or equal to the repository's own HEAD. `collect` records no admitted head in its output, and the card's own DoD invocation runs `--head <HEAD>` from the repository root, so the checkout reading is the one the card's source supports. Implemented as `admitted head {given} is not the checkout's HEAD {actual}`; it is what stops a probe being made to pass by naming yesterday's commit.
2. **The probe state's refusal names the missing coordinate, not the word `probe`.** The edge case says `protected_runtime_record.py --state` "refuses it by name". `tools/protected_runtime_record.py` is in neither the card's `#### Scope` nor my file ownership, so the refusal is the one that module already emits: `admitted repository state is missing admission_started_at`, exit 1, deterministic and before any admission. The state is marked — `admission_kind: "probe"` plus both owners `probe` — and carries none of the four verifier coordinates.
3. **Two-occurrence WARNING (protocol Step 3).** `thread/list` cursor pagination now exists twice in `tools/codex_thread.py`: `child_rollouts` and the new `list_threads`. Not extracted into a shared helper, because the two refuse under different names — `DELEGATED_CHILDREN_UNREADABLE` (pinned by `references/runtime-execution.md:437` and `tests/test_runtime_execution_contract.py:526`) versus `CODEX_DAEMON_PROTOCOL` — and a shared mechanism would have had to relocate that pinned refusal text, outside this card's scope and inside IMPL-4's subject one wave later. Flagged rather than done.
4. **`--list-threads` requires `--launch-context`**, and resolves the probe pair through `probe_launch_coordinates` before recording. This follows the card's "records its launch context like every mode": `record_launch` → `declare` needs a model/effort in the recorded argv, so the mode resolves them even though no turn starts and the daemon is never told a model. Consequence for the orchestrator's live run: its launch context needs an `economy`-tier agent bullet, or `declare` refuses `DELEGATED_PAIR_DISAGREES`.
5. **`--output` is optional for the probe form only.** The card's DoD invocation omits it and the state is printed to stdout regardless; the full form keeps `--output` and every other argument mandatory, enforced after parsing so a missing argument still exits 2.

Blocked: No card blocker
```
