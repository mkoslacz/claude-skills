# Package B-15 Specification — Gate-command shell-operator guard, writer workstream-report gate, pre-close docs, Codex verifier floor & orchestration headroom

**Date:** 2026-12-14 23:35 CET
**Base:** `32716d7a` (`v16.12.90`, Package B-14)
**Branch:** `claude/b15-gate-command-writer-report-and-headroom-20261214`
**Worktree:** `/Users/botmateusz/workspaces/claude/claude-skills-b15`

## Scope (finalized by operator)

1. **`OP-01` (HIGH) — Refuse bare shell operators in `--gate-command` (`tools/wave_driver.py`, `tools/codex_wave.py`):**
   - Confirmed by `displayer-6f` and `plumbrule-guardian` on `16.12.89`: `wave_driver.py close-round --gate-command` parses via `shlex.split` and executes without a shell (and `codex_wave.py close --gate-command` parses via `argparse.REMAINDER` and executes without a shell). Bare shell control/redirection operators (`&&`, `||`, `;`, `|`, `>`, `>>`, `<`, `<<`, `&`, `2>&1`, `1>&2`) are passed as plain arguments to the first binary, letting `"node gen.js && npm test && npm run build"` exit `0` after `node gen.js` alone without running tests or build and recording `close-round` as `ok`.
   - Refuse any bare shell operator token in `--gate-command` up front (`WAVE_DRIVER_GATE_COMMAND` in `tools/wave_driver.py`, `CODEX_WAVE_GATE_COMMAND` in `tools/codex_wave.py`) unless explicitly wrapped in a shell command (`sh -c ...`, `bash -c ...`, `/bin/sh -c ...`, `/bin/bash -c ...`, `/usr/bin/env sh -c ...`, `/usr/bin/env bash -c ...`), with an actionable recovery hint naming `sh -c '...'`.

2. **`OP-02` (HIGH) — Require a structured workstream report from native Claude Workflow writers before `close-round` commits (`tools/wave_driver.py`):**
   - Reported by `abdiag-v017-claude` to `plumbrule-guardian` on `16.12.89`: a native Claude Workflow writer ended its turn early with a single status sentence (`"The jobs are still running; the monitors will notify me when they finish."`) with no card status lines and no `Terminal state: complete | blocked`. Because `retain_workflow_records` only checked `_workflow_transcript_complete` (any assistant text block + `stop_reason != "tool_use"`), `close-round` retained, committed, and captured the half-finished writer as `ok`.
   - Reuse `workflow_codex._executor_report_lines` when retaining/closing native Claude Workflow writers that carry declared cards (`launcher is None and not isinstance(executor, str)`) so an early-bail prose turn without card statuses and `Terminal state: complete | blocked` fails closed with `WAVE_DRIVER_WRITER_REPORT` before commit/capture, while preserving `_workflow_transcript_complete` for generic/non-writer roles and preserving existing blocked-worker recovery semantics.

3. **`OP-03` (MEDIUM) — Fix contradictory step 4 in `references/execution-cost-controls.md`:**
   - Reported by `displayer-6f` and reproduced by `plumbrule-guardian` on `16.12.89`: step 4 of the pre-close sequence (`references/execution-cost-controls.md:355-360`) instructs running `inner_redispatch.py --agent <agent> --reserve` `"once per agent"` before `wave_driver.py prepare`, whereas `wave_driver.py prepare` makes the single wave-batch reservation itself. Following step 4 literally wedges multi-agent wave launch with `dispatch already reserved` / `repeated planned work must retain its exact writer batch`.
   - Remove the contradictory pre-`prepare` `"once per agent"` reservation step from the numbered sequence, state clearly that `wave_driver.py prepare` owns the wave reservation (and `inner_redispatch.py --reserve` is only for direct/Codex paths that do not invoke `wave_driver.py prepare`), and renumber cleanly.

4. **`OP-04` (MEDIUM) — Codify Codex verifier floor without manual `--effort xhigh` uplift (`references/runtime-execution.md`):**
   - Observed across B-14 R1–R5 and Cheatboard R1–R7: `tools/protected_codex.py::protected_pair` already resolves Codex independent verification to `gpt-6.3-astra:high` for `standard/default`, `standard/promoted`, and `high/default`, reserving `gpt-6.3-astra:xhigh` strictly for `high/promoted`. Orchestrators repeatedly hardcoded `--model gpt-6.3-astra --effort xhigh` on CLI, causing 20–25 min runs and multi-round synthetic edge-case spirals; omitting `--model`/`--effort` in B-14 R5 resolved `gpt-6.3-astra:high` and closed cleanly in one pass.
   - Document `` `no-manual-verifier-uplift` `` in `references/runtime-execution.md` (and align any Codex verification invocation guidance) instructing Codex orchestrators launching `tools/codex_thread.py --task-class verification` to omit `--model`/`--effort` (or pass the exact floor resolved by `protected_pair`) rather than manually forcing `--effort xhigh` above the calibrated floor.

5. **`OP-05` (MEDIUM) — Reclaim orchestration code headroom (`<= 4,380,000 B` under unchanged `ORCHESTRATION_CODE_CAP_BYTES = 4_420_000`):**
   - At `v16.12.90` (`32716d7a`), orchestration code stands at `4,414,199 B / 4,420,000 B` — only `5,801 B` of headroom.
   - Perform disciplined subtractive cleanup across `tools/` and `references/*.py` (deduplicating repeated error/hint boilerplate, redundant wrappers, or dead helpers without removing any contracted feature, breaking any CLI/test contract, or lowering any coverage floor) so that **after `OP-01`..`OP-04` land**, `skill_payload_budget.py` measures orchestration code `<= 4,380,000 B` (`>= 40,000 B` headroom) with `ORCHESTRATION_CODE_CAP_BYTES == 4_420_000` unchanged.

## Explicitly excluded (verified by design)

- `displayer-6f`'s observation that `.plumbrule/tmp.noindex/waves/` lands in the primary checkout for linked worktrees is **excluded**: `tools/evidence_retention.py::work_root` and `tests/test_evidence_retention.py::test_linked_worktree_resolves_the_primary_work_root` (`v38 CR-02`) explicitly pin one shared work root under the primary checkout.

## Release and budget boundaries

- Keep all changes strictly on `claude/b15-gate-command-writer-report-and-headroom-20261214` (no merge to `main`, no `./install.sh`, no `version.txt` or `CHANGELOG.md` edit, no push, no tag).
- Keep every `SKILL.md <= 48,000 B`, zero `skill_payload_budget.py` warnings, and orchestration code `<= 4,380,000 B` (cap `4,420,000 B` untouched).
