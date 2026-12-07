# Specification — debloat rare recovery and scoped-outcome mechanisms (P1, P3, P4)

**Toolkit version:** 16.12.76
**Target:** Plumbrule toolkit orchestration, phase contract, skill instructions, and test suite (`tools/`, `references/`, `*/SKILL.md`, `tests/`)
**Input:** Operator request (2026-12-07) to remove three rarely needed, high-maintenance/high-cost mechanisms (`P1: not-read-recovery`, `P3: observation_correction`, `P4: scoped outcome`) via a proper `/review-cycle` run, explicitly excluding `P2 (measurement_repair / supplement)` from this wave, without introducing new workflow deadlocks and while reclaiming orchestration-code headroom (currently `4,419,076 B / 4,420,000 B`, only `924 B` remaining) and local quality-gate runtime. Operator answers to the proposals and open questions: 2026-12-07 ~17:35 CET, this session.
**Status:** agreed — promoted to `docs/audits/operator-findings-20261207-1741-debloat-rare-mechanisms.md`

## Asked for

1. **Remove `not-read-recovery` (`P1`) and replace it with a simple fresh `/outcome-review` retry path:**
   - Remove `tools/outcome_measurement_recovery.py` (currently 1,940 lines / 73,575 B) and all active `not-read-recovery` hooks/subcommands/phase transitions across `tools/round_close.py`, `tools/wave_driver.py`, `references/review-cycle-phase-contract.py`, skill instructions, and its dedicated recovery test modules (~690 CPU-s in the local test gate).
   - **No-deadlock acceptance condition:** When an `/outcome-review` reports `not read` for an expected effect, the cycle must have a clear, simple, lawful path forward — once the missing precondition is satisfied, running a fresh `/outcome-review` (or handling it through the ordinary `EFF` / `BLOCKED` path) cleanly resolves it without any single-use claim/lock recovery state machine.
   - **Accepted proposal (was P3):** a focused behavioural regression test proves that after `not read` during `/outcome-review`, a fresh `/outcome-review` cleanly completes without any `outcome_measurement_recovery` module (about 30 lines in an existing outcome test module).

2. **Remove `observation_correction` (`P3`):**
   - Remove `tools/observation_correction.py` (currently 574 lines / 22,265 B) and its active `correct-observation` CLI subcommand, dispatch hooks, and tests across `tools/round_close.py`, `tools/inner_redispatch.py`, and `tests/`.
   - **No-deadlock acceptance condition:** Pre-write target-retention validation in `round_close.py observe` remains intact so malformed or empty-target observations are refused before commit; no append-only repair machinery is needed for new cycles.

3. **Remove active `scoped outcome` (`P4`, `--scoped` `/outcome-review`):**
   - Remove active `--scoped` admission, dispatch, concurrency, and replay machinery (`begin_scoped_outcome`, `finish_scoped_outcome`, `_replay_scoped_outcome`, `_replay_committed_scoped`, and their hooks across `tools/round_close.py`, `references/review-cycle-phase-contract.py`, `tools/inner_redispatch.py`, `tools/round_evidence.py`, `review-cycle/SKILL.md`, `outcome-review/SKILL.md`, `references/goal-loop.md`, `references/review-cycle-scheduling.md`, and `references/prototype-delivery-phase-machine.md`).
   - **Precondition:** Confirm active consumer cycle `shortcuts_cheatsheet` (running round seven on `v16.12.76` at 2026-12-07 17:30 CET, HEAD `c389fdb`) has reached `SUCCESS` before releasing to main/install.
   - **No-deadlock acceptance condition:** Ordinary cumulative-clean closing `/outcome-review` handles all roots and effect branches in a single pass, with zero scoped-outcome replay/ordering refusals possible.

4. **Preserve historical repository readability and full local quality gate:**
   - All 2,075 already-committed historical lifecycle artifacts in this repository (`docs/audits/`, `docs/impl-guides/`, `docs/cycle-state/`) must continue to pass `python3 references/finding_guard.py check --root . --base HEAD` cleanly (keep only the minimum passive read-only tolerance if any committed historical file requires it, with zero live state-machine or CLI entrypoints).
   - All published local quality gates must pass (tests, all 5 coverage floors, `finding_guard`, `skill_payload_budget` with a substantial reduction in orchestration code bytes well below the `4,420,000 B` ceiling, `context_budget_rerecord.py check`, `ruff format --check .`, `ruff check .`, `mypy`).

5. **Accepted proposal (was P1):** Lower the orchestration-code ceiling in `tools/skill_payload_budget.py` after the removals land (to post-removal bytes + ~5% headroom) so the reclaimed budget cannot silently creep back in.

## Decisions on the open questions (operator, 2026-12-07)

- **Timing of P4:** implement and verify P1, P3 and P4 together in one cycle on branch `claude/debloat-rare-mechanisms-20261207`. Do not merge to `main` or run `./install.sh` until the operator confirms `shortcuts_cheatsheet` reached `SUCCESS`.
- **Historical artifact tolerance:** no passive parser. The recovery and correction readers are removed outright. `finding_guard.py` keeps reading committed `Mode: scoped` outcome reports as ordinary outcome reports, as it does today. A `round_close.py resume` that meets a legacy observation-correction block or a committed scoped outcome refuses with a named reason rather than replaying it. Measured basis: this repository holds no committed recovery report and no ledger correction block, plus 2 committed scoped reports; the consumer holds 0 recovery reports, 1 correction block and 3 scoped reports. Install waits for the consumer's `SUCCESS`, after which nothing resumes that cycle.

## Proposed (not asked for)

None open — all three proposals were answered on 2026-12-07: P1 and P3 accepted (moved to Asked for), P2 dropped (moved to Out of scope).

## Open questions

None — both were answered on 2026-12-07 (see Decisions above).

## Out of scope

- **P2 (`measurement_repair` / `supplement` / `references/measurement-corrections.md`):** Explicitly excluded from this cycle. It solves a real immutable-guide problem (a broken `Read how` command inside an immutable `impl-guide`); it will be evaluated separately after P1, P3, and P4 land.
- **Proposal P2 (proactive re-record of `tests/fixtures/skill-behaviour/context-budget.json` via `context_budget_rerecord.py apply --advance-provenance`):** dropped by the operator on 2026-12-07. A re-record the published `context_budget_rerecord.py check` gate itself demands after the prose trims remains ordinary implementation work, not this proposal.
- **Verification-report `## Effect readings` reuse at closing:** not the scoped-outcome mechanism and not named in the request; it stays.
- **Retained active mechanisms:** `global_gate_resumption`, `parked_cards` / `decision_closures`, and `evidence_only` stay intact.
- **Package B speed/friction items:** Direct IV closure inside repair verification, non-blocking R4/R5 CLI friction (`EXECUTOR_CHOICE_REQUIRED` on repair, `report-kit` retry idempotency, `round_evidence` first-replan context, `inner_redispatch` flags), `xhigh` vs `max` writer experiment on `gpt-6-luna`, and remaining `docs/audits/pragmatic-review-report-v167.md` (`CR-05..CR-12`) are queued for a later cycle after this de-bloating frees headroom.
