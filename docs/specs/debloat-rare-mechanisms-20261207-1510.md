# Specification — debloat rare recovery and scoped-outcome mechanisms (P1, P3, P4)

**Toolkit version:** 16.12.76
**Target:** Plumbrule toolkit orchestration, phase contract, skill instructions, and test suite (`tools/`, `references/`, `*/SKILL.md`, `tests/`)
**Input:** Operator request (2026-12-07) to remove three rarely needed, high-maintenance/high-cost mechanisms (`P1: not-read-recovery`, `P3: observation_correction`, `P4: scoped outcome`) via a proper `/review-cycle` run, explicitly excluding `P2 (measurement_repair / supplement)` from this wave, without introducing new workflow deadlocks and while reclaiming orchestration-code headroom (currently `4,419,076 B / 4,420,000 B`, only `924 B` remaining) and local quality-gate runtime.
**Status:** draft — not a lifecycle artifact; promotion writes the source report

## Asked for

1. **Remove `not-read-recovery` (`P1`) and replace it with a simple fresh `/outcome-review` retry path:**
   - Remove `tools/outcome_measurement_recovery.py` (currently 1,940 lines / 73,575 B) and all active `not-read-recovery` hooks/subcommands/phase transitions across `tools/round_close.py`, `tools/wave_driver.py`, `references/review-cycle-phase-contract.py`, skill instructions, and its dedicated recovery test modules (~690 CPU-s in the local test gate).
   - **No-deadlock acceptance condition:** When an `/outcome-review` reports `not read` for an expected effect, the cycle must have a clear, simple, lawful path forward — once the missing precondition is satisfied, running a fresh `/outcome-review` (or handling it through the ordinary `EFF` / `BLOCKED` path) cleanly resolves it without any single-use claim/lock recovery state machine.

2. **Remove `observation_correction` (`P3`):**
   - Remove `tools/observation_correction.py` (currently 574 lines / 22,265 B) and its active `correct-observation` CLI subcommand, dispatch hooks, and tests across `tools/round_close.py`, `tools/inner_redispatch.py`, and `tests/`.
   - **No-deadlock acceptance condition:** Pre-write target-retention validation in `round_close.py observe` remains intact so malformed or empty-target observations are refused before commit; no append-only repair machinery is needed for new cycles.

3. **Remove active `scoped outcome` (`P4`, `--scoped` `/outcome-review`):**
   - Remove active `--scoped` admission, dispatch, concurrency, and replay machinery (`begin_scoped_outcome`, `finish_scoped_outcome`, `_replay_scoped_outcome`, `_replay_committed_scoped`, and their hooks across `tools/round_close.py`, `references/review-cycle-phase-contract.py`, `tools/inner_redispatch.py`, `tools/round_evidence.py`, `review-cycle/SKILL.md`, `outcome-review/SKILL.md`, `references/goal-loop.md`, `references/review-cycle-scheduling.md`, and `references/prototype-delivery-phase-machine.md`).
   - **Precondition:** Confirm active consumer cycle `shortcuts_cheatsheet` (currently running Round 6 + closing on `v16.12.76`) has reached `SUCCESS` before releasing P4 to main/install.
   - **No-deadlock acceptance condition:** Ordinary cumulative-clean closing `/outcome-review` handles all roots and effect branches in a single pass, with zero scoped-outcome replay/ordering refusals possible.

4. **Preserve historical repository readability and full local quality gate:**
   - All 2,075 already-committed historical lifecycle artifacts in this repository (`docs/audits/`, `docs/impl-guides/`, `docs/cycle-state/`) must continue to pass `python3 references/finding_guard.py check --root . --base HEAD` cleanly (keep only the minimum passive read-only tolerance if any committed historical file requires it, with zero live state-machine or CLI entrypoints).
   - All published local quality gates must pass (tests, all 5 coverage floors, `finding_guard`, `skill_payload_budget` with a substantial reduction in orchestration code bytes well below the `4,420,000 B` ceiling, `context_budget_rerecord.py check`, `ruff format --check .`, `ruff check .`, `mypy`).

## Proposed (not asked for)

1. **P1 (proposal)** — Lower the orchestration-code ceiling in `tools/skill_payload_budget.py` after the removals land (e.g., to post-removal bytes + ~5% headroom) so the reclaimed budget cannot silently creep back in · **accept / drop / defer** — serves long-term maintainability; costs one small constant update and test check.
2. **P2 (proposal)** — Re-measure and update `tests/fixtures/skill-behaviour/context-budget.json` via `tools/context_budget_rerecord.py apply --advance-provenance` after trimming removed-mechanism prose from `SKILL.md` and `references/` so mandatory invocation byte budgets reflect the savings · **accept / drop / defer** — serves smaller agent context windows; costs one clean rerecord commit.
3. **P3 (proposal)** — Add a focused behavioral regression test verifying that after `not read` during `/outcome-review`, a fresh `/outcome-review` cleanly completes without any `outcome_measurement_recovery` module · **accept / drop / defer** — directly proves the no-deadlock guarantee; costs ~30 lines in an existing outcome test module.

## Open questions

- **Timing of P4 (`scoped outcome`) release:** Has `/Users/botmateusz/workspaces/claude/shortcuts_cheatsheet` finished Round 6 + closing `SUCCESS` by the time implementation starts? If it is still running, implement and verify P1 + P3 first (or keep P4 on the branch and only merge/install `main` once Cheatboard closes).
- **Historical artifact tolerance:** If any of the 2,075 committed artifacts in `plumbrule`'s `docs/` contain legacy `## Observation correction` blocks, `not-read-recovery` records, or `scoped` outcome reports, confirm whether `finding_guard.py` should keep a minimal passive read-only parser for committed history only (recommended) while rejecting any new live invocation.

## Out of scope

- **P2 (`measurement_repair` / `supplement` / `references/measurement-corrections.md`):** Explicitly excluded from this cycle. It solves a real immutable-guide problem (a broken `Read how` command inside an immutable `impl-guide`); it will be evaluated separately after P1, P3, and P4 land.
- **Retained active mechanisms:** `global_gate_resumption`, `parked_cards` / `decision_closures`, and `evidence_only` stay intact.
- **Package B speed/friction items:** Direct IV closure inside repair verification, non-blocking R4/R5 CLI friction (`EXECUTOR_CHOICE_REQUIRED` on repair, `report-kit` retry idempotency, `round_evidence` first-replan context, `inner_redispatch` flags), `xhigh` vs `max` writer experiment on `gpt-6-luna`, and remaining `docs/audits/pragmatic-review-report-v167.md` (`CR-05..CR-12`) are queued for a later cycle after this de-bloating frees headroom.
