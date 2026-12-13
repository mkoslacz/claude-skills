# Specification — Package B-13: Subtractive simplification, Cheatboard unblockers, CPU slot pool, and cost/convergence discipline

**Toolkit version:** 16.12.88 (queued right after Package B-12 lands on `main`)
**Target:** `/Users/botmateusz/workspaces/claude/claude-skills` (consolidation + root-cause follow-up after B-11 and B-12)
**Input:**
- **B-12 live forensics (`claude/b12-ai-review-concurrency-and-cycle-fixes-20261213`, paused cleanly at `0da67ff6`, 8/9 cards verified, `7,333/7,333` tests PASS):**
  - `OP-08` grew to ~955 production lines (`tools/wave_driver.py` +782 → 12,812 lines; `tools/inner_redispatch.py` +173 → 2,471 lines), building an `ast.parse` + POSIX bitmask + traceback/Markdown interpreter that still failed Round 5 (`opendir(src/my folder): EPERM`, `opendir(2026): EPERM`, `from os import open, O_RDONLY`, macOS `O_SHLOCK`).
  - `OP-04` added ~180 lines of Python/Node/shell CLI-flag parsing (`_python_test_runner`, 35-flag `_NODE_FLAGS`/`_NODE_VALUE_OPTIONS`, `_shell_gate`) in `tools/host_gate_lock.py` (now 757 lines), which burned Rounds 2–4 and still funnels unknown repo wrapper scripts and 6-core suites into an exclusive 1-slot `heavy` lock on an 18-core host.
  - `OP-03` wired `--budget-amendment` into `round_close.py observe` and `resume`, but omitted `repair-preflight` — blocking B-12's own Round 6 immediately after operator budget approval (`0da67ff6`).
- **B-11 technical debt (`16.12.87`, `01853a6d`):**
  - `tools/terminal_owner.py` (`_launch_floor_pairs`, lines 1077–1111) shells out to `git show <hardcoded-sha>:references/runtime-execution.md` over a growing list of historical commits (`667c1719...`, `5d7fdacc...`).
- **Cheatboard (`shortcuts_cheatsheet`, `01a26c2a-33fa`) unblockers:**
  - Guardian forensic audit `pragmatic-review-report-v171.md#CR-01`: `_accept_verification` at `references/review-cycle-phase-contract.py:6435` rejects proven resolution of an already-admitted below-floor `IV-18`.
  - Terminal ledger `review-cycle-delivery-20261212-2232-ledger-20261213-0454.md`: `stop_reason: global gate`, `phase_at_stop: verify` (`SAME_HEAD_GATE_REFUSED` on `EFF-02` before any Round-2 verification report existed), which `tools/global_gate_resumption.py:132-175` cannot resume because it unconditionally requires a `Blocked verification` report.
- **Host & cost telemetry (2026-12-13):**
  - 18-core / 64 GB Mac mini sat at `48.94%` idle while 4 lightweight Python suites queued behind one single-core lock holder, and 6-core suites (`~1/3` host) still serialized exclusively.
  - `cpto_playbook` (`01a26ea9-c236`): `round_evidence.py gate-run` omitted `--python`, `protected_gate_evidence.py bind` accepted the incomplete record silently, and the downstream verifier later refused `gate-reuse` for 335 tests.
  - 93 Codex sessions on `16.12.87` (`$818` API-equivalent): `98.6%` went to `gpt-6.3-astra` (`$812`), driven by orchestrator `cached_input` (`$1.00/MTok` vs Sol `$0.20/MTok`) and over-classification of well-specified execution cards as `high`.
  - Repeated heuristic-parser & synthetic-IV non-convergence observed across `ab-test-diagnosis` (`OP-06`: 7 cycles, 240 lines of English-grammar regexes), `StreamDock`, `allegro_search`, B-10 (`OP-01`), and B-12 (`OP-04`, `OP-08`).
**Status:** draft — not a lifecycle artifact; promotion to `operator-findings` waits until Package B-12 merges to `main`

## Design principle for B-13

Every item fixes a proven root cause directly — **no new heuristic text/CLI parsers, no extra resumption `Kind`, no Git-history policy scanners, and no stacked prose tags.** Deleting B-12's AST/traceback `EPERM` parser (`OP-08`), B-12's CLI-flag tables (`OP-04`), and B-11's `git show` replay (`OP-01`) makes B-13 **net-negative in production orchestration LOC**.

## Asked for

1. **Admit proven resolution of below-floor IVs & propagate `--budget-amendment` through `repair-preflight` (`references/review-cycle-phase-contract.py`, `tools/round_close.py`):**
   - **Below-floor IV resolution (`v171 CR-01` / Cheatboard `IV-18`):** In `_accept_verification` (`references/review-cycle-phase-contract.py:6430-6451`), look up `evidence.resolved_target_ivs` across both open target IV bindings and admitted below-floor IV bindings (matching `_admitted_iv_cards`). Retire a proven resolved below-floor IV from held below-floor state while preserving exact original card binding, holistic-IV protection, and fresh `CardOutcome.VERIFIED` proof, without promoting below-floor IVs into target scope or weakening carry/downgrade/replan rules.
   - **Complete B-12 `OP-03` end-to-end:** Accept `--budget-amendment <path>` (repeatable) in `tools/round_close.py repair-preflight` and forward it to every internal `resume_machine` / replay call so an operator-approved budget increase actually admits Round `N+1` instead of succeeding in `observe`/`resume` and refusing at `repair-preflight`.
   - Add regression tests in `tests/test_review_cycle_phase_contract.py` and `tests/test_round_close.py` covering both Cheatboard's `IV-18` resolution and an approved `round_bound` amendment flowing through `observe` → `resume` → `repair-preflight`.

2. **Support pre-verification `GLOBAL_GATE` resumption inside the existing resumption act (`tools/global_gate_resumption.py`, `tools/round_close.py`, `references/review-cycle-phase-contract.py`, `review-cycle/SKILL.md`):**
   - Since `16.12.87` (`same-head-gate-before-verify`), a round can stop at `GLOBAL_GATE` (`SAME_HEAD_GATE_REFUSED`, `phase_at_stop: verify`) before any verification report exists for that attempt (Cheatboard Round 2 on `EFF-02`).
   - Instead of minting a fourth resumption `Kind`, extend the existing global-gate resumption act (`docs/(plumbrule/)?audits/operator-decisions-*.md#RESUME-nn`) so `Blocked verification` may be omitted (or explicitly `none — pre-verify stop`) **if and only if** the act binds:
     - the exact committed **`Blocked terminal ledger`** (plus commit & SHA-256, verified to record `stop_reason: global gate`, `phase_at_stop: verify`, and no fresh verification verdict for the blocked attempt),
     - the exact committed **`Latest implementation`** report (plus commit & SHA-256),
     - `Guide`, `Round bound`, `Failed global checks`, `Status: approved`, and `Operator message`.
   - Import zero verdicts from the failed pre-verify attempt, preserve all earlier verified verdicts prior to the blocked attempt, spend the next delivery round under the effective round bound (honouring `--budget-amendment`), and fail closed on forged, uncommitted, mutated, mismatched, or post-verify-ledger acts.
   - Document concisely in `review-cycle/SKILL.md` (keeping `<= 48,000 B`) and add replay + negative-control tests.

3. **Replace B-12 `OP-04`'s CLI-flag parser with a weighted CPU-aware `N`-slot host-gate pool (`tools/host_gate_lock.py`, `tools/round_evidence.py`, `tools/protected_workspace.py`):**
   - **Delete B-12 `OP-04`'s ~180-line CLI-flag parser** (`_python_test_runner`, `_NODE_FLAGS`, `_NODE_VALUE_OPTIONS`, `_node_test_runner`, `_shell_gate`) — do NOT inspect `Makefile` or wrapper script contents with regex heuristics either.
   - Replace the separate `heavy`/`light` lock files with **one bounded pool of `N` kernel-backed `flock` slot files** (`host-gate.slot-0.lock` .. `slot-(N-1).lock`), where `N = min(max(2, (os.cpu_count() or 4) // 3), 6)` by default (`6` slots on an 18-core Mac, configurable via `PLUMBRULE_HOST_GATE_SLOTS` bounded to `[1, 8]`):
     - **`light` (`weight = 1` slot):** single-process suites and ordinary repo check scripts (up to `N` concurrent, or running alongside `medium`).
     - **`medium` (`weight = 2` slots, ~1/3 host):** moderate multi-core suites (`swift test`, `xcodebuild`, `cargo test`, `go test`, `mypy`, `pytest -n 2..7`) — up to 3 concurrent on a 6-slot host, or 1 `medium` + 4 `light`.
     - **`heavy` (`weight = N` slots, exclusive):** whole-host saturators (`concurrent_test_run.py`, `pytest -n auto`/`logical`/`>= 8`, or explicit override).
   - **Minimal classification (~25 lines, zero flag tables):** explicit `--lock-class light|medium|heavy` or `PLUMBRULE_HOST_GATE_CLASS` wins; otherwise a tiny literal token check for known `heavy` and `medium` runners, defaulting ordinary commands/wrappers to `light`.
   - **Deadlock-free FIFO fairness:** reuse `_queued` FIFO tickets and acquire slots in canonical ascending index order so `heavy` (`N`-slot) and `medium` (`2`-slot) waiters never starve, and crashed/`SIGKILL`ed processes auto-release slots in the kernel.
   - Update `host_gate_lock.py status` to report `used/total` slots and active holders with class & weight; add concurrency, fairness, exclusive-`heavy`, and crash-recovery tests.

4. **Replace B-12 `OP-08`'s ~955-line AST/traceback `EPERM` parser with a deterministic sentinel protocol (`tools/wave_driver.py`, `tools/inner_redispatch.py`, `start-impl/SKILL.md`):**
   - **Also closes:** `docs/audits/operator-findings-20261213-0945-b12-ai-review-concurrency-and-cycle-fixes.md#OP-08` (cite as extra source in the resulting guide card).
   - **Delete B-12 `OP-08`'s free-text/AST/traceback parser** in `tools/wave_driver.py` (`_READ_OPERATION`, `_EPERM`, `_WRITE_OPERATION`, `_READ_FLAGS`, `_READ_MASK`, `_CALL_ERROR`, `_READ_ERRORS`, `_diagnostic_lines`, `_read_flags`, `_read_open_path`, `_direct_read`, `_python_writes`, `_read_denial`, and `import ast` if unused elsewhere) and trim the coupled bloat in `tools/inner_redispatch.py`.
   - **Deterministic ~30-line replacement (we control both worker prompt and coordinator):**
     - `WORKER_READ_PREFLIGHT` (and `start-impl/SKILL.md`) requires the worker: before card work, list owned directories and open existing inputs for reading; on `EPERM` (`Errno 1` / `Operation not permitted`), stop affected card work, report each affected card as `FAILED`, and emit one exact machine-readable line per denied path outside code fences: `SANDBOX_READ_EPERM: <repo-relative-path>`.
     - Coordinator parses that exact line (~10 lines, ignoring fenced blocks) and confirms the path is genuinely readable from the coordinator checkout via the existing clean `_coordinator_can_read(root, worktree, path)` (~20 lines).
     - Confirmed denials route only the affected cards to environment recovery without consuming the worker's independent code-repair retry allowance; unconfirmed paths, write errors, missing files, and ordinary test failures stay on the normal repair path.
   - Add crisp unit tests proving valid sentinel + coordinator-confirmed read → recovery (preserving logic retry), forged/fenced/unreadable-by-coordinator sentinel → normal repair, and mixed worker failure (1 EPERM + 1 logic failure) isolates recovery cleanly.

5. **Eliminate hardcoded `git show <sha>` historical floor replay (`tools/terminal_owner.py`, `tools/codex_native.py`, `tools/launch_preconditions.py` — B-11 `OP-01` cleanup):**
   - In `tools/terminal_owner.py` (`_launch_floor_pairs`, lines 1077–1111), remove the loop shelling out to `subprocess.run(["git", "show", f"{history_commit}:references/runtime-execution.md"])` over hardcoded commit SHAs (`667c1719...`, `5d7fdacc...`).
   - Record the active launch floor pairs (or resolved floor summary) directly in newly emitted owner/binding records at launch time, and keep one small frozen constant tuple of legacy floor pairs for pre-B-13 retained records so historical verification needs zero `git show` subprocesses and future model-table updates never append another hardcoded SHA.
   - Clean up any now-unnecessary `prefer_commit` / historical-blob lookup plumbing in `tools/codex_native.py` and `tools/launch_preconditions.py` while keeping all existing retained-record tests green.

6. **Record interpreter identity at the source & enable zero-quality-loss Codex cost discipline (`tools/round_evidence.py`, `tools/protected_gate_evidence.py`, `references/runtime-execution.md`, `references/execution-cost-controls.md`, `impl-guide/SKILL.md`, `review-cycle/SKILL.md`):**
   - **Auto-record `--python` in `gate-run` (`cpto_playbook` fix):** make `round_evidence.py gate-run` default its recorded Python interpreter identity to `sys.executable` when `--python` is omitted (still honouring explicit `--python`), and make `protected_gate_evidence.py bind` refuse early with an actionable message if a bound record has an empty interpreter/tool identity section when gate-reuse requires it — no language-guessing heuristics.
   - **Default Codex orchestrator on `gpt-6.2-sol:high` with delegated Astra judgment:** add an explicit Codex orchestrator route (`gpt-6.2-sol:high`, `$0.20/MTok` cached input — 5× cheaper than Astra's `$1.00/MTok`) in `references/runtime-execution.md` that automatically delegates `planning` (`impl-guide`), `verification` (`impl-verify`), `outcome-review`, and `synthesis` to fresh `gpt-6.3-astra` judgment children. Update the generated Codex launch/resume commands in `impl-guide/SKILL.md` (Step 7 `--goal` handoff), `review-cycle/SKILL.md`, and `handover/SKILL.md` to emit `-m gpt-6.2-sol -c model_reasoning_effort=high` by default (never bare `codex`, which silently falls back to `gpt-6.3-astra`). Verify with contract/resolver tests that a `gpt-6.2-sol:high` orchestrator is admitted cleanly with delegated Astra judgment owners.
   - **Writer `standard`-first discipline + compact orchestrator stdout:** keep ordinary well-specified implementation cards with deterministic tests at `standard` (`Sol:low`, auto-escalating on failure) even in core orchestration modules (reserving `high` / `Astra:high` strictly for open architectural, security, or state-machine design choices), and redirect verbose gate/test/diff output to scratch files in the orchestrator (`references/execution-cost-controls.md`). Keep all `SKILL.md <= 48,000 B`.

7. **One unified convergence rule: structured contracts over free-text heuristics & real-defect repair verification (`operator-brief/SKILL.md`, `impl-guide/SKILL.md`, `impl-verify/SKILL.md`, `references/review-lifecycle.md`):**
   - Place the full rule in `references/review-lifecycle.md` with brief 2–3 line pointers in the three skills (keeping every `SKILL.md <= 48,000 B`):
     - **Structured contracts over free-text heuristics:** when a requirement communicates state, status, or errors across a boundary we control, specify a structured field (JSON/YAML) or one literal sentinel line — never a free-text/CLI/traceback regex or AST parser. When parsing external text is genuinely unavoidable, `Supported shapes` must list finite literal patterns/tokens, never open-ended natural-language grammar categories.
     - **Repair-round verification focus (`round >= 2`):** verify every repaired defect, its defect class, and real regressions with full rigor, while capping newly invented synthetic edge-case observations *outside* the repaired defect and declared literal shapes (showing no `critical` failure, security vulnerability, or data loss) at `low` (advisory) rather than emitting fresh waves of `medium` IVs that block convergence. Keep full Round-1 verification strength and full rigor on regressions/security/data-loss in every round.

## Proposed (not asked for)

1. **P1 — Anonymized combined Cheatboard replay test (`tests/test_round_close.py`)** — single end-to-end test covering pre-verify `GLOBAL_GATE` stop → `RESUME-01` → repair verification resolving a below-floor `low` IV in a `medium`-floor cycle → clean `observe` + `resume` → `repair-preflight --budget-amendment` · **accept / drop / defer** — proves items 1 and 2 interoperate cleanly in ~45 test lines (outside the `orchestration code` cap).

## Open questions

- None blocking this draft; P1 above can be accepted or dropped when promoting B-13 after B-12 merges to `main`.

## Out of scope

- Changing `floor` semantics or promoting `low` IVs into `medium`-floor target scope.
- Allowing a pre-verification `GLOBAL_GATE` resumption without an explicit committed operator act (`RESUME-nn`) or importing unverified verdicts from a failed gate run.
- Adding Git-history stall scanners, 16 KB wrapper-script static analyzers, or new `Kind` enums.
- Merging or releasing B-12 / B-13 automatically without the operator's release command.
