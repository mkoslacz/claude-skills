# Specification — Package B-12: AI/skill review depth, `host_gate_lock` concurrency, and cycle-blocker fixes

**Toolkit version:** 16.12.87 (branched from `01853a6d` `Release 16.12.87`)
**Target:** `/Users/botmateusz/workspaces/claude/claude-skills`, feature branch `claude/b12-ai-review-concurrency-and-cycle-fixes-20261213`
**Input:**
- Mateusz's 2026-12-12 review of `cpto_playbook` `code-review-report-v1.md`, `perfect-anything` auditor pattern, and live 2026-12-12 forensics of `tools/host_gate_lock.py` under 6+ concurrent Codex sessions (~90 min aggregate wait, 18 min wait for a 0.5 s targeted gate, FIFO starvation up to 22 min, and 3 `HOST_GATE_BUSY` verifier failures in `StreamDock`).
- Mateusz's 2026-12-13 review of Package B-11 (`Release 16.12.87`, `01853a6d`) and 2026-12-12/13 overnight Codex cycle forensics across 8 repositories (`operating-system-brain` `plumbrule-iv25.md`, `StreamDock` decision register `review-cycle-delivery-20261212-1421-decisions-20261213-0014.md`, `asystent-2` terminal ledger `review-cycle-capability-20261212-1438-ledger-20261213-0707.md`, `agentic-book-parser`, `ab-test-diagnosis`, `shortcuts_cheatsheet`, `allegro_search`, and B-11's own `session-learnings-20261213-0928-b11-verification.md`).
- Mateusz's 2026-12-13 directive: `"dodaj wszystko, P0 i P1, podsumuj co jest w b12, i pakuj do operator findings"`.
**Status:** accepted — ready for promotion to one `operator-findings` source report

## Asked for

1. **Re-base `ORCHESTRATION_CODE_CAP_BYTES` headroom (`tools/skill_payload_budget.py`) — P0:**
   - Package B-11 left only `1,944 B` under `ORCHESTRATION_CODE_CAP_BYTES = 4_324_000` (`4,322,056 / 4,324,000 B`), forcing docstring deletion across `launch_preconditions.py`, `probe_runner.py`, and `implementation_authorship.py`.
   - Raise `ORCHESTRATION_CODE_CAP_BYTES` from `4_324_000` to `4_420_000` with an explicit operator-decision comment recording the `01853a6d` measurement and rationale, while keeping `TARGET_BYTES = 48_000` and `HARD_CAP_BYTES = 50_000` unchanged.

2. **Fix `_naming_mentions` card-ID prefix-stripping bug (`references/finding_guard.py`) — P0:**
   - In `references/finding_guard.py::_naming_mentions`, `for bare in ANY_ID.findall(residue): residue = residue.replace(bare, " ")` strips `IMPL-2` from the prefix of `IMPL-20`, leaving stray `0` and returning `set()`, which blocked `operating-system-brain` (`IV-25`, `docs/testing/plumbrule-iv25.md`).
   - Replace substring replacement with token-level regex substitution (`residue = ANY_ID.sub(" ", residue)`) and add unit tests for `IMPL-2, IMPL-7, IMPL-8, IMPL-20` (both orders), `IMPL-2, IMPL-21`, and prose rejection.

3. **Operator-approved cycle budget amendment without mutating immutable `Goal doc` (`tools/round_close.py`, `review-cycle/SKILL.md`) — P0:**
   - In `StreamDock`, approving 5→10→15 rounds left round 6 physically blocked because `round_bound` lives in the immutable `Goal doc`, forcing `asystent-2` to maintain a private compatibility fork of Plumbrule.
   - Add `--budget-amendment <path>` (repeatable) support to `round_close.py resume` (and `observe` where it validates budget/round bounds) reading committed operator decision artifacts / decision registers (e.g. `docs/audits/operator-decisions-*.md` or `docs/cycle-state/*decisions*.md`) that explicitly bind the exact `Goal doc`, `First guide`, and `Cycle plan`, authorize a strictly increasing `New round bound` (and optional non-decreasing `New stall window >= 2`), and keep the `Goal doc`, `spent_rounds`, verified cards, and open target IVs intact. Refuse uncommitted, mismatched, decreasing, or malformed amendments by name. Document the exact command in `review-cycle/SKILL.md` (keeping `<= 48,000 B`).

4. **`host_gate_lock` concurrency, fairness, and automatic `heavy`/`light` routing (`tools/lifecycle_gate_dispatch.py`, `tools/protected_workspace.py`, `tools/round_evidence.py`, `tools/host_gate_lock.py`) — P0:**
   - **No global host lock for `--targeted-gate`:** in `tools/lifecycle_gate_dispatch.py::targeted_gate`, skip the global `host_gate_lock` for lightweight single/few-module `--targeted-gate` commits (aligning code with `tools/host_gate_lock.py:30` and eliminating 18-minute waits for 0.5 s targeted checks).
   - **Decouple lock wait bound from measurement timeout:** in `tools/protected_workspace.py`, pass `wait_seconds=max(float(timeout), host_gate_lock.DEFAULT_WAIT_SECONDS)` to `host_gate_lock.hold(...)` instead of `wait_seconds=float(timeout)`, stopping `HOST_GATE_BUSY` verifier aborts on 180–300 s suites.
   - **Fair FIFO acquisition & automatic `heavy`/`light` caller routing:** in `tools/host_gate_lock.py`, replace racy `sleep(1.0) + LOCK_NB` polling (which allowed newly arrived callers to jump ahead of 15-minute waiters) with fair FIFO queue/blocking acquisition, add `lock_class` (`"heavy"` default vs `"light"` on a separate lock file suffix) plus `classify_gate_command(command) -> Literal["heavy", "light"]` (routing multi-process/heavy full-tree commands such as `concurrent_test_run.py`, `mypy`, `pytest -n`, `xcodebuild`, `swift test`, or explicit `PLUMBRULE_HOST_GATE_CLASS=heavy` to `"heavy"`, and ordinary single-process consumer suites such as `node --test`, single-process `pytest`/`unittest`, or shell checks to `"light"`), and wire both `tools/round_evidence.py` (`gate-run`) and `tools/protected_workspace.py` to pass `lock_class=host_gate_lock.classify_gate_command(...)` automatically so lightweight consumer suites do not queue behind 15-minute Plumbrule runs while preserving single-writer safety for heavy runs.

5. **Deepen AI/skill review checklists, Area 17 severity calibration, and Independent Auditor & Blind Reader check (`references/review-areas.md`) — P0:**
   - **Area 18 (Prompt Quality):** require an explicit **cross-file contradiction matrix** (`SKILL.md` ↔ runbooks ↔ templates ↔ reviewer briefs ↔ external overrides), check **degraded behavior when external references/vault/MCP are absent**, and check **framing / confirmation bias**.
   - **Area 20 (Routing & Orchestration):** require a **routing-collision check** across every pair of declared routes in a decision table with explicit tie-breaker verification.
   - **Area 23 (Evaluation & Response Quality):** require a **`route × eval` coverage matrix**, an **audit of existing graders/rubrics** (falsifiable vs rubber-stamp criteria, drift against runbooks, duplication of deterministic validators), and explicit separation of automated evals from manual prompt packs.
   - **Area 20 / 21 (`independent-auditor-check`):** for high-stakes, multi-step, or rendered/executive AI deliverables where deterministic scripts cannot catch semantic, framing, or visual failures, audit: fresh isolation with zero parent history; final-artifact & blind-reader inspection (raw brief + task question without answer key + final rendered deliverable); adversarial disproving checks (`attack_questions`) outside the author's evidence list; blocking `FAIL` gate with hard round cap (2–3 rounds); and explicit anti-bloat proportionality exemption for simple/deterministic 1-shot skills.
   - **Area 17 (Quality Feedback Loop):** clarify that missing lint/format automation on a local/internal script toolkit is `medium` (not `high`) unless it actively masks correctness or data-integrity failures.

6. **Adaptive `C5a` / `C5b` cluster split for prompt-heavy repositories (`references/review-areas.md`, `extended-code-review/SKILL.md`, `redo-code-review/SKILL.md`) — P1:**
   - Keep `tools/review_route_plan.py`'s closed `C1`–`C5`/`FULL` schema unchanged and keep `C5` as `N/A` on pure non-AI codebases.
   - When a repository carries a substantial AI/skill layer (> ~150 KB of `SKILL.md`/runbooks/templates/evals, or primarily prompt/skill + helper tooling), split the `C5` reviewer dispatch into two dedicated reviewers over the `C5`-routed sources: **`C5a` (Areas 18, 19, 20, 22)** and **`C5b` (Areas 21, 23, 24)**.

7. **Verifier `behavior-over-meta-iv` severity boundary & selective-repair IV-closure clarity (`impl-verify/SKILL.md`) — P1:**
   - Add a concise `` `behavior-over-meta-iv` `` rule to `impl-verify/SKILL.md` (keeping `<= 48,000 B`): omissions in auxiliary prose/declaration inventories (such as non-exhaustive caller/route tables) that demonstrate **no behavioral, contract, security, or data-integrity defect** are recorded at most as `low` (advisory), never `medium`/`partial` blocking a `medium`-floor cycle (preventing stalls like `asystent-2` Rounds 8–9 where 2,509/2,509 tests and all 21 original cards were green).
   - Clarify in `impl-verify/SKILL.md` that when a selective-repair round verifies a card whose measured fix already closes a carried same-guide `IV-*`, the report records exact closure/disposition evidence rather than leaving an already-remediated `IV-*` open across rounds (as observed with `IV-04` in `agentic-book-parser` and carried IVs in `StreamDock`).

8. **Worker sandbox `EPERM` preflight & distinct failure classification (`tools/wave_driver.py`, `start-impl/SKILL.md`) — P1:**
   - Add a `classify_worker_sandbox_eperm` / read-access preflight helper in `tools/wave_driver.py` and concise `` `worker-eperm-preflight` `` rule in `start-impl/SKILL.md` (keeping `<= 48,000 B`): detect macOS sandbox `EPERM` (`Operation not permitted`) on repo directories that the coordinator can read, classify it as an environment-sandbox refusal rather than a card-logic failure so it does not consume the ordinary logic-retry budget, and direct a clean recovery path (as hit by 6 writers in `asystent-2` Wave 3).

9. **B-11 code-review & retrospective polish (`review-cycle/SKILL.md`, `references/runtime-execution.md`, `tools/probe_runner.py`, `tools/round_evidence.py`) — P1:**
   - Remove the leaked `"B-11"` package label from `review-cycle/SKILL.md` (`L159`) and `references/runtime-execution.md` (`L367`) so `same-head-gate-before-verify` states a clean general rule.
   - Surface `_swift_test_reading(step.output).error` directly in `tools/probe_runner.py::uncollected_reason` (matching Node TAP's `node.error` diagnostic) instead of emitting a generic `"printed no Ran N tests line"` message.
   - Improve the `tools/round_close.py` (`L6331`) refusal when a replanned guide's first attempt is already committed (from `docs/learnings/session-learnings-20261213-0928-b11-verification.md` Entry 1) so it explicitly names the existing `round_gaps` / `merge_collections` evidence-reuse route in `tools/round_evidence.py`.

10. **Release, budget, and scope boundaries (execution constraint on all items):**
    - Stay strictly on feature branch `claude/b12-ai-review-concurrency-and-cycle-fixes-20261213`: no merge to `main`, no `./install.sh`, no `version.txt` or `CHANGELOG.md` edit, no push.
    - Keep every `SKILL.md` `<= 48,000 B` (`TARGET_BYTES`), zero `skill_payload_budget.py` warnings, zero deleted tests, and `orchestration code <= 4_420_000 B` (after `OP-01`).

## Proposed (not asked for)

None remaining — all P0 and P1 items above were explicitly accepted by Mateusz on 2026-12-13.

## Open questions

None.

## Out of scope

- Creating a separate static `prompt-review` / `skill-review` skill (rejected because real AI repos are prompt+code hybrids and cross-boundary findings are the highest-value outputs).
- Adding live LLM execution / model-vs-model benchmarking inside `extended-code-review`.
- Widening `tools/review_route_plan.py` beyond its closed `C1`–`C5`/`FULL` cluster schema (the `C5a`/`C5b` split lives solely in reviewer dispatch over `C5`-routed sources).
- Mutating committed `Goal doc` files in place (budget amendments must be separate committed operator decision artifacts).
