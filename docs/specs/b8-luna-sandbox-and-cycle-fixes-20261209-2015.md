# Specification — Package B-8: Luna sandbox clearance, R7/R8/R9 closure, writer TMPDIR, and Claude economy Haiku-high

**Toolkit version:** 16.12.81 (drafted during Package B-7's `16.12.82` release; promote and measure baselines on the `16.12.82` release commit on `main`)
**Target:** `plumbrule` (`/Users/botmateusz/workspaces/claude/claude-skills`, executed in a dedicated worktree branched from the `16.12.82` release commit on `main`, with Codex Luna delegation)
**Input:** Operator review and decisions on 2026-12-09 following live runs of `ab-test-diagnosis` (`v0.12.0` on `16.12.81` with Codex Luna; `docs/learnings/session-learnings-20261209-2014-abdiag-v012-codex-luna.md`) and `plumbrule-b7` (`32ae4629`, `success` in 2/5 rounds, `OP-01..OP-10 achieved; no EFF`), plus Guardian intake notes in `.plumbrule/tmp.noindex/evidence/20261209-0228-reportkit-prevhead/intake-r5-dispatch-collision.md` (`R7` 2nd sighting, `R8`, `R9`, Codex Luna `FAILED` note). Operator approvals: core B-8 scope + `Haiku 5.5 at high`, `P1` (`writer_checks.py` `TMPDIR`), `R8` root-`evidence/*.json` admission, `P3` (`review_facts.py` `readability_outliers` cap), and `P2` deferred.
**Status:** finalized — all items approved by operator; waiting for `16.12.82` on `main` to promote into one immutable source report with fresh `16.12.82` baselines.

## Asked for

1. **Eliminate false Codex Luna `FAILED` cascades — sandbox-blocked checks, conditional `fix`, and clean-integrator clearance (`tools/wave_driver.py`, `tools/workflow_codex.py`, `tools/delegated_routing.py`, `references/runtime-execution.md`):**
   - **Observed defect (`ab-test-diagnosis` `v0.12.0`, R1 & R2):** Codex Luna self-declared `IMPL-n: FAILED` 5 times across 2 rounds strictly because of sandbox boundaries (worktree-internal `TMPDIR` refused by `scripts/test_readout.py`, headless Chrome DOM checks refused in `scripts/test_report_artifact.py`, loopback socket refused in `scripts/test_walkthrough_capture.py`, `$(...)` refused causing a hand-retyped reading). In 4 of 5 cases, the Claude Sonnet `fix` stage spun up and edited zero bytes because the integrator's clean-host clone already passed every test; even after clean host re-measurement and a green full gate, `close-round/handover.md` still recommended an in-round repair redispatch because `_delegated_unfixed_failed_cards()` only clears a `failed_cards` entry when a `Fixed-by:` commit exists.
   - **Acceptance conditions:**
     - Writer brief instructions (`tools/wave_driver.py`) explicitly state that checks blocked or failing strictly due to sandbox/host environment limits (repo-internal `TMPDIR` refusal, headless browser/display unavailable, loopback socket refused, shell command-substitution refused) are listed verbatim under `Pending integration checks` (never re-typed by hand) rather than causing `IMPL-n: FAILED` when every runnable check passed.
     - Integrator brief (`tools/workflow_codex.py`) requires the integrator to re-run in a clean host clone both `Pending integration checks` and every failing check the executor named for any `FAILED` card, ending with `REMEASUREMENT=PASS` only when every re-run check exited `0` and matched its expectation (and `REMEASUREMENT=FAIL` when any re-run check failed, could not be re-run, or the executor ended `blocked`).
     - In `workflow_codex.render_workflow`, `delegated_routing.stage_due`, and `wave_driver.py` `retain`: when the executor completed (not `blocked`) and the integrator returned `REMEASUREMENT=PASS` with zero non-zero `Exit` rows in `<prefix>.integration.md`, the `fix` stage is **skipped** (not launched and not marked missing by `retain` / `tier_honouring`). `fix` still launches whenever the integrator returns `REMEASUREMENT=FAIL` or the executor ended `blocked`.
     - In `wave_driver.py::_delegated_unfixed_failed_cards`: a delegated `FAILED` card whose executor was not `blocked` and whose integrator returned `REMEASUREMENT=PASS` with every `test` row for that card at `Exit == 0` in `<prefix>.integration.md` is treated as cleared and does **not** trigger a repair-redispatch recommendation in `close-round/handover.md`. Cards that remain failed in `.integration.md`, were `blocked`, or lack passing integrator rows still trigger repair redispatch as before.

2. **Avoid repo-internal `TMPDIR` in `tools/writer_checks.py` when an external temp directory is writable (`tools/writer_checks.py`):**
   - **Observed defect (`ab-test-diagnosis` `v0.12.0`, `IMPL-2` & `IMPL-6`):** `tools/writer_checks.py:747` unconditionally sets `check_env["TMPDIR"] = str(scratch)` inside `<worktree>/.plumbrule/tmp.noindex/scratch/writer`, which directly triggers `ab-test-diagnosis`'s guard refusing a `TMPDIR` inside the repository tree.
   - **Acceptance conditions:**
     - When preparing `check_env["TMPDIR"]`, `tools/writer_checks.py` probes whether an external temp directory outside the repository (e.g. a dedicated subdir under `/tmp` / `tempfile.gettempdir()`) is writable and uses it when available, falling back to the in-worktree `WRITER_SCRATCH_REL` only when the external directory cannot be written (e.g. strict sandbox).
     - Unit tests verify both the external-`TMPDIR` default (outside `worktree`) and the fallback to `WRITER_SCRATCH_REL` when the external location is unwritable.

3. **Close `R7` completely — prospective `unreached: {…}` enforcement before commit (`tools/report_preflight.py`, `references/finding_guard.py`, `tests/test_falsifiable_card_contract.py`):**
   - **Observed defect (`ab-test-diagnosis` `v0.12.0`, 5th `R7` sighting, `560bc2c` / `b873a8d`, `session-learnings` Entry 3):** Package B-7 (`OP-06`) moved `proxy_reading_defects` into `report_preflight.py` and `finding_guard.py`, but `negative_control_key_coverage_defects` (`UNREACHED_KEYS_CLAUSE`) stayed only inside `tests/test_falsifiable_card_contract.py`. A source report with declared `proxy:` / `negative control:` clauses whose controls left printed dict keys unmoved without `unreached: {…}` still committed cleanly, then tripped Class C `EFF-01` → Gate 1 `BLOCKED` in closing `outcome-review`.
   - **Acceptance conditions:**
     - Move `NEGATIVE_CONTROL_CLAUSE`, `UNREACHED_KEYS_CLAUSE`, `_literal_dicts`, `negative_control_key_coverage_defect`, and `negative_control_key_coverage_defects` from `tests/test_falsifiable_card_contract.py` into `tools/report_preflight.py` (having the test module import/reuse them without duplicating logic).
     - Enforce `negative_control_key_coverage_defects` prospectively for new/uncommitted source reports in both `tools/report_preflight.py::draft_errors()` and `references/finding_guard.py::_proxy_reading_errors()`, while keeping committed historical reports exempt.
     - A draft source report whose declared `negative control:` leaves one or more printed dict keys equal to `Value at emission` without naming them in `unreached: {…}` is refused by both `report_preflight.py` and `finding_guard.py check --root . --base HEAD`; adding `unreached: {…}` for those keys clears the refusal.

4. **Close `R8` — admit bounded `.json` retained evidence at `evidence/<name>.json` root (`references/finding_guard.py`):**
   - **Observed defect (`ab-test-diagnosis` `v0.12.0`):** `round_close.py observe --outcome-accounting` accepted a JSON file at `docs/cycle-state/evidence/<name>.json`, which `finding_guard.py` / `lifecycle_gate_dispatch.py` rejected at commit time (`no validator for retained program kind '.json'`, exit 2) because `_RETAINED_EVIDENCE_PATH` only matched `docs/(?:plumbrule/)?cycle-state/evidence/round-N/<file>`.
   - **Acceptance conditions:**
     - Extend `_RETAINED_EVIDENCE_PATH` in `references/finding_guard.py` to match bounded `.json` data files directly at `docs/(?:plumbrule/)?cycle-state/evidence/<name>.json` (alongside `evidence/round-N/<name>.(json|txt|md)`), passing them through the exact same `_classify_retained_evidence` JSON validator (size cap `_RETAINED_EVIDENCE_BYTES`, non-executable mode, no control bytes, no script syntax, valid finite JSON object/array, nesting depth ≤ 64).
     - Staging a valid outcome-accounting JSON at `docs/(?:plumbrule/)?cycle-state/evidence/<name>.json` classifies as `RETAINED_EVIDENCE` and passes `lifecycle_gate_dispatch`; malformed JSON, executable mode, oversized files, script content, and non-JSON/unknown extensions at root `evidence/` remain refused fail-closed.

5. **Close `R9` — `wave_driver.py launch-verify` default `--target` outside the source repository (`tools/wave_driver.py`):**
   - **Observed defect (`ab-test-diagnosis` `v0.12.0`):** `launch_verify` defaults `target = inputs.target or (out / "target")` (`tools/wave_driver.py:9628`), which lies inside the source repository and immediately fails its own guard (`WAVE_DRIVER_VERIFY: --target must be outside the source repository`).
   - **Acceptance conditions:**
     - When `--target` is omitted, `launch_verify` defaults to a deterministic path outside `root` under the system temp directory (e.g. `Path(tempfile.gettempdir()) / "plumbrule-verify" / <repo-slug>-<run-id>`), so `launch-verify` without `--target` provisions a clean checkout and succeeds without self-refusing.
     - Explicit `--target <path>` behavior is unchanged (accepted outside `root`, refused inside `root` with `WAVE_DRIVER_VERIFY`).

6. **Fix `tools/review_facts.py` plural layer directories and bound `readability_outliers` output (`tools/review_facts.py`):**
   - **Observed defects (B-7 code review + B-7 closing ledger `32ae4629`):**
     - `LAYERS` in `tools/review_facts.py` only checks singular names (`core`, `domain`, `service`, `model`), missing common plural directories (`services/`, `models/`, `domains/`).
     - `tools/review_facts.py --root .` emits ~346 KB of JSON on `plumbrule`, almost all uncapped `readability_outliers`, which both `extended-code-review` and `redo-code-review` hand to every review cluster brief (~2 MB repeated across 6 clusters).
   - **Acceptance conditions:**
     - `LAYERS` recognizes both singular and plural layer directory names (`core`, `domain`, `domains`, `service`, `services`, `model`, `models`), so an upward import from e.g. `services/auth.ts` or `models/user.py` into `ui/` or `cli/` is reported in `layer_imports`.
     - `readability_outliers` is sorted worst-first and capped to at most 50 entries (`READABILITY_OUTLIERS_LIMIT = 50`), accompanied by a `readability_outliers_total` integer recording the full uncapped count before truncation, so `python3 tools/review_facts.py --root .` stays compact (`< 64 KB` on `plumbrule`, down from ~346 KB) while preserving the worst offenders and exact total count.
     - `tools/review_facts.py` stays strictly `<= 12,000 B`.

7. **Calibrate Claude `economy` tier from `Haiku 5.5 at low` to `Haiku 5.5 at high` (`references/runtime-execution.md`, `tests/`):**
   - **Operator decision (2026-12-09):** Align Claude `economy` (`Haiku 5.5`) with GPT-6 `economy` (`Luna at high`). Live `~/.claude/cache/model-catalog` advertises `['low', 'medium', 'high', 'xhigh', 'max']` for `claude-haiku-5-5`; running Haiku at `high` improves instruction-following reliability at negligible cost compared to `low`.
   - **Acceptance conditions:**
     - `references/runtime-execution.md` (`## Advisory calibration`, `economy` row) changes `Haiku 5.5 at low (claude-haiku-5-5)` to `Haiku 5.5 at high (claude-haiku-5-5)`, keeping `Sonnet 5.5 at low (claude-sonnet-5-5; report drafter effort medium)` and its operator note intact, and adding a short dated operator reason line for Haiku `high`.
     - `tools/launch_preconditions.py rung` resolves Claude `economy` (`implementation` / `mechanical evidence gathering`) to `("claude-haiku-5-5", "high")`.
     - Contract and unit tests asserting the Claude `economy` calibration pair are updated to `high` with zero deleted tests.

8. **Budget and release boundaries (execution constraint):**
   - Do **not** raise `ORCHESTRATION_CODE_CAP_BYTES` (`4,324,000 B`; post-B-7 baseline is `4,314,328 B`, leaving **`9,672 B` headroom**) or `TARGET_BYTES` (`48,000 B`). Keep every `SKILL.md <= 48,000 B` with zero `skill_payload_budget.py` warnings and zero deleted tests.
   - Promote and execute B-8 **after** Package B-7 (`16.12.82`) is merged and released on `main`, inside a dedicated worktree `/Users/botmateusz/workspaces/claude/claude-skills-b8` with Codex Luna delegation (`X-04`).
   - During the B-8 cycle itself: no merge to `main`, no `./install.sh`, no `version.txt` / `CHANGELOG.md` / `CLAUDE.md - Version:` release bump, and no `git push` until operator release approval.

## Proposed (not asked for)

None remaining — `P1` and `P3` were accepted into `## Asked for`, and `P2` was deferred to `## Out of scope`.

## Open questions

None — all scope and calibration decisions are resolved; ready to promote on `16.12.82`.

## Out of scope

- **P2 (orchestration-code headroom compaction):** Deferred — B-8 fits cleanly within the existing `9,672 B` headroom (~3–5 KB estimated delta); keep B-8 focused and single-round, reclaim headroom separately later (e.g. via `/pragmatic-review` or legacy 3-stage cleanup).
- **Streaming per-workstream integrators (`session-learnings` Entry 2 from `ab-test-diagnosis`):** Rendering/launching each workstream's integrator immediately when its Codex Luna executor finishes (instead of waiting for the slowest executor in `run-wave`) is a worthwhile future B-9 optimization (saved 20–35 min in `ab-test-diagnosis` W1), kept out of B-8 to preserve small scope and tight byte budget.
- Removing historical 3-stage (`launcher`, `integrator`, `fix`) read/validation compatibility from `tools/workflow_codex.py` or deleting historical tests.
- Raising `ORCHESTRATION_CODE_CAP_BYTES` (`4,324,000 B`) or `TARGET_BYTES` (`48,000 B`).
- String/comment-aware lexing in `tools/review_facts.py::_braced()` or `BOOL` regex.
- Releasing B-7 (`16.12.82`) or B-8 (`version.txt`, `CHANGELOG.md`, `./install.sh`, `git push`).
