*plumbrule v12.0.1*

# Workstream report — round 7, wave 1, Agent 3, Workstream C

Returned verbatim by the delegated writer on the **Claude harness** (`D-14`: the Codex account's usage limit, `F-25`; Workflow run `wf_c7bae37c-f22`, agent `a988e6c40e4b4d82b`, declared `claude-sonnet-5`/`xhigh` for tier `standard`), one worktree each; its bytes are the producing commit `7423961`, cherry-picked onto `main`. Its claims were re-measured by the orchestrator before the commit.

```text
Base was fast-forwarded correctly; the implementation is complete. Here is the final report.

**Workstream C: the dispatcher — complete**
**Base:** 850d8bc866b777468df3af0d2b086d93711d4351
**Commit:** not committed — orchestrator integrates

**IMPL-5: OK**
- Root cause/Fix: `_commit_gated_plan` opened `--capture-output` exclusively only *after* committing, so a stale file from a prior refused attempt surfaced the failure post-commit; added two pre-commit checks (`capture_output.exists()` → `CAPTURE_OUTPUT_EXISTS: <path>`, and `not capture_output.parent.is_dir()` → `CAPTURE_OUTPUT_PARENT_MISSING: <path>`) right after the `--capture-base` SHA check and before any git call, so both failure modes now refuse before the commit runs; the existing post-commit `capture failed after commit` exception path is untouched for genuine post-commit failures (e.g. `round_evidence.capture` raising, or a head mismatch).
- Reading re-run: `{'dispatcher_refuses_an_existing_capture_output_before_the_commit': True, 'control_post_commit_refusal_present': True}`
- DoD: 5/5 | Tests: 2 new | Files: `tools/lifecycle_gate_dispatch.py`, `tests/test_lifecycle_gate_dispatch.py`

**Gates:**
- `python3 -m unittest tests.test_lifecycle_gate_dispatch` → exit 0, `Ran 68 tests in 14.569s` `OK`
- `python3 -m ruff format --check .` → exit 0, `209 files already formatted`
- `python3 -m ruff check .` → exit 0, `All checks passed!`
- `python3 -m mypy` → exit 0, `Success: no issues found in 23 source files`
- `python3 tools/skill_payload_budget.py` — not run (no `*/SKILL.md` touched)

**Changed paths:** `tools/lifecycle_gate_dispatch.py`, `tests/test_lifecycle_gate_dispatch.py`
**Terminal state:** complete
**Workspace closeout:**
```
 M tests/test_lifecycle_gate_dispatch.py
 M tools/lifecycle_gate_dispatch.py
```
**Deviations:** none
**Blocked:** No card blocker
```
