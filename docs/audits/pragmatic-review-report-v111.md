# Pragmatic Review — v111

## Review moment
- **Date:** 2026-11-26 22:18:52
- **Branch:** claude/delivery-overhead-cuts-20261013
- **Commit:** 526ce6472154e5252136151da6802cd1c5d38b92 — docs: reserve planned dispatch c30-gu-w1 for wave 1 of docs/impl-guides/operator-findings-20261126-1719-guardian-unattended-impl-guide-20261126-1835.md
- **Scope:** `tools/workflow_codex.py` `run()` and `rebind()`, from one delegated wave that is still open.
  - **The subject.** Wave `c30-gu-w1`, Agent 1 (IMPL-1..IMPL-3), ran Codex gpt-6-luna at max from 20:52:53 to 22:02:41. Its receipt `codex-A.out` (SHA-256 `130c59d7…4099`, the digest in `codex-A.done`) reads `CODEX-EXIT=0`, one `turn.completed` usage line (22,773,166 input and 214,945 output tokens), `CODEX-DELIVERY` with 8 paths, `CODEX-MODEL/EFFORT=unavailable` and `WRAPPER-EXIT=1`. Its final text ends `ModuleNotFoundError: No module named 'markdown_it'`, and the Workflow threw `DELEGATED_EXECUTOR_FAILED`.
  - **The cause.** `prepare` recorded its own `sys.executable`, `/opt/homebrew/opt/python@3.14/bin/python3.14`, as the wrapper's `interpreter`. That interpreter had the packages only through an exported `PYTHONPATH`, and the launching agent's Bash does not carry it. `run()`'s imports before the exec are `tools.launch_preconditions` and `tools.codex_runtime`, and both import under that interpreter. The first import that needs `markdown_it` is `tools.codex_thread`, inside `_rollout`, after the paid exec (R7).
  - **Toolkit text read:**
    - `tools/workflow_codex.py`: `run`, `_bind_rollout`, `_rollout`, `_retryable_binding_error`, `rebind`, `_close_agent` and `close_receipts`;
    - `tools/wave_driver.py`: `close_round`, the delegated-capture step, `close`'s `integrate` and `collect` steps, `_oldest_and_newest_bases`, `operator_act_commits`, `_runs_prepared_after` and `_unspent_reservation`;
    - `tools/round_close.py` `integrate`;
    - `tools/round_evidence.py`: `capture`, `generate_round` and `integration_boundary`;
    - `tools/worker_terminal_record.py` `INTEGRATION_BOUNDARY`;
    - `references/inline-repair.md` and `references/finding_guard.py` `inline_repair_bound`.
  - **History read:**
    - `git log -S'ValueError: CODEX_RUNTIME_(?:DISCONNECTED|TIMEOUT)' -- tools/workflow_codex.py` returns `7de833b5` (2026-10-09, IMPL-13), which introduced `rebind` for "a finished executor became WRAPPER-EXIT=1". It names the two runtime codes and states no reason to exclude any other binding-stage failure.
    - v49 to v110 were searched for `rebind`. Only v54 and v104 match. Neither prices the admission. v110 is the `sys.executable` `.resolve()` repair, which kept the venv path the toolkit is started through. This run is the case where the toolkit was started through the base interpreter, which v110 does not cover.
  - **Where readings ran.** Readings ran in fresh `git clone --shared` clones under `…/c30-next-20261116/v111/`:
    - `clone` is at the reviewed commit and holds `fix.patch`;
    - `headkit` is at the same commit, unpatched.
    - `real/` holds scratch copies of the receipt, its digest, the events and the spec. Nothing was written into the toolkit checkout or the run directory, and no Codex, Claude or tmux process was started. Every reading is in `test.log` beside this report.
- **Reviewer:** Claude (pragmatic-review skill)
- **Toolkit version:** 16.12.28

## Summary

**The cost.** A failure in the binding stage after a successful exec throws away a paid executor run. Here that was 70 minutes and 22.8M input tokens, with the delivery intact in its worktree. The only exception is the two runtime codes `rebind` admits.

**The defect.** `rebind` exists for exactly this shape: exit 0, usage present, model and effort unavailable, wrapper 1, and the executor's text intact. Its admission regex reads only the last exception line. That line can be only one of two `ValueError` codes, so a binding stage that failed on its interpreter's imports is refused, although rebinding it under a working interpreter returns the same pair (R5/R6).

**The fix.** It widens that one regex, and its stripping twin, by one alternative: `ModuleNotFoundError: No module named '<name>'`. That is +2/−2 lines. It also moves the binding's one failing import before the exec (+1/−0), so an interpreter without the dependency stops at `CODEX-EXIT=NOT-LAUNCHED` and spends no executor run. Both changes are in `tools/workflow_codex.py`, and each fits the inline bound on its own (R8). Landing either one mid-wave does not fit: the wave's own collection would refuse the source paths (Q3).

## Findings

| ID | Area | Severity | Location | Price | Breaks if removed | Recorded justification | Proposed subtraction |
|----|------|----------|----------|-------|-------------------|------------------------|----------------------|
| CR-01 | 2 | ❌ crit. | `tools/workflow_codex.py` `rebind`: the admission regex `(?:^\|\n)ValueError: CODEX_RUNTIME_(?:DISCONNECTED\|TIMEOUT): [^\n]+\Z` over the final text, and the identical `re.sub` that strips it | **The cost is being paid now.** Wave `c30-gu-w1`'s receipt `130c59d7…4099` has every field `rebind` checks except the final exception line, and `rebind` refuses it: "DELEGATED_REBIND_REFUSED: receipt is not a successful executor with only a binding failure" (R5, read on a scratch copy with the binding stubbed). The alternative is re-running the executor. The run being redone took 20:52:53 to 22:02:41 and used 22,773,166 input and 214,945 output tokens (receipt usage line). The binding itself succeeds under the venv interpreter: `_bind_rollout(spec, events)` returns `('gpt-6-luna', 'max')` there, as the coordinator measured, and `tools.codex_thread` imports there with rc 0 (R7). | **Nothing that the narrower admission protects.** With `EXIT=0` and `MODEL=unavailable`, every import `run()` makes after the exec is in `_rollout`. A `ModuleNotFoundError` in that last line can come only from the binding stage, because a failed pre-exec import publishes `CODEX-EXIT=NOT-LAUNCHED`, which stays refused. `rebind` still re-runs the full binding (thread id, native pair, `retain_writer_record`) before it publishes anything, and it keeps `.out.attempt1` and `.done.attempt1`. The negative controls stay refused with the receipt unchanged and no `.attempt1` written (R1): `ImportError: cannot import name …` (a code defect) and `KeyError: "No module named 'markdown_it'"` (another class carrying the same message). The four existing rebind and retry tests still pass. | **None for the exclusion.** `7de833b5` admitted the two runtime codes, the only binding failures then measured. It states no reason to refuse an import failure of the binding stage. | **Condition the rerun on the failure class, not on two literals.** Both regex literals become `(?:^\|\n)(?:ValueError: CODEX_RUNTIME_(?:DISCONNECTED\|TIMEOUT): [^\n]+\|ModuleNotFoundError: No module named '[^'\n]+')\Z` (+2/−2). `tests/test_workflow_codex.py` gains three tests (adds only): `test_rebind_admits_a_binding_stage_missing_module`, plus the two negative controls `test_rebind_refuses_a_near_miss_import_error` and `test_rebind_refuses_another_exception_class`. **Inline fit: yes.** `inline_repair_bound` returns `None` for +2/−2 in this file plus +65/−0 in the test file (R8). The subject clause still needs G-64 admission. |
| CR-02 | 8 | ⚠️ med. | `tools/workflow_codex.py` `run()`: the binding's `from tools.codex_thread import retain_writer_record` runs only inside `_rollout`, after `subprocess.run(spec["argv"])` | **A missing dependency costs one full executor run before it is noticed.** Under `env -i` with the recorded interpreter, `tools.launch_preconditions`, `tools.codex_runtime` and `tools.protected_runtime_record` import with rc 0, and `tools.codex_thread` exits 1 with "ModuleNotFoundError: No module named 'markdown_it'" (R7). So `run()` passes every pre-exec step, spends the run, and fails at binding. With `rebind` fixed (CR-01), the run is recoverable, but only through a manual rebind from a working interpreter. | **Nothing.** The import is idempotent, and `_rollout` keeps its own import. `test_a_missing_binding_dependency_refuses_before_the_exec` sets `tools.codex_thread` to `None` in `sys.modules`. With the hoisted import, the receipt reads `CODEX-EXIT=NOT-LAUNCHED` and the fixture's `exec-count` is absent. Without it, the test fails (R2/R3). The existing binding and retry tests pass (R1). | **None found.** `_rollout`'s function-local imports date from `7de833b5`, which states no reason for deferring them. | **Move the failure before the exec.** `run()`'s import block gains `from tools.codex_thread import retain_writer_record  # noqa: F401` (+1/−0). A refusal in `prepare` or `launcher_brief` was weighed and dropped, under Additive recommendations found and dropped. **Inline fit: yes.** +1/−0 in this file plus +23/−0 in the test file (R8). |

## Expected effects

| Finding | Observable | Read how | Value at emission |
|---|---|---|---|
| `docs/audits/pragmatic-review-report-v111.md#CR-01` | whether `rebind` republishes a receipt whose only failure is a binding-stage `ModuleNotFoundError` (pair bound, `WRAPPER-EXIT=0`, the exception line stripped, `.attempt1` holding the original bytes, one exec) | From the repository root run `python3 -m unittest tests.test_workflow_codex.WorkflowCodexTests.test_rebind_admits_a_binding_stage_missing_module`. This is an exact structural reading: unittest's own result line over tuple and byte equalities | `FAILED (errors=1)` at `526ce647`, where the test is absent (R0). With the test alone it is ERROR, refused by `DELEGATED_REBIND_REFUSED` (R2). With `fix.patch` it is `ok` (R1), and with CR-02's half alone it is still ERROR (R4). |
| `docs/audits/pragmatic-review-report-v111.md#CR-02` | whether `run()` publishes `CODEX-EXIT=NOT-LAUNCHED` without starting the executor when the binding's dependency cannot be imported | From the repository root run `python3 -m unittest tests.test_workflow_codex.WorkflowCodexTests.test_a_missing_binding_dependency_refuses_before_the_exec`. This is an exact structural reading: a tuple equality of the receipt's first line and the fixture's `exec-count` presence | `FAILED (errors=1)` at `526ce647`, where the test is absent (R0). With the test alone, and with CR-01's half alone, it is FAIL (R2/R3). With `fix.patch` it is `ok` (R1). |

## Questions answered

1. **The smallest `rebind` change.**
   - **What it admits.** It adds one alternative to the regex that admits the receipt and to the twin that strips it, `ModuleNotFoundError: No module named '[^'\n]+'`, anchored at `\Z`. Every other conjunct stays as it is: `EXIT=0`, `MODEL`/`EFFORT=unavailable`, exactly one usage line that parses as `turn.completed`, `WRAPPER-EXIT=1`, a digest that matches `.done`, and no `.attempt1` yet.
   - **Delivery is not read.** It does not tell the stages apart: `_delivery_paths` runs before `_bind_rollout` and imports nothing. Its emptiness is judged later by `_close_agent`'s `DELEGATED_NO_DELIVERY`, exactly as it is for the two runtime codes.
   - **What it does not admit.** `ImportError: cannot import name …` stays refused: it is a code mismatch, not an environment fault. Any other class stays refused even with the same message, and so does a pre-exec import failure (`NOT-LAUNCHED`).
   - **The real receipt.** On a scratch copy of it, with the binding stubbed, the unpatched `rebind` refuses with the bytes unchanged (R5). The patched one admits it, rewrites only the three header lines, strips the last line, and keeps `.attempt1` equal to `130c59d7…4099` (R6).
   - **Under the wrong interpreter.** If `rebind` itself runs under an interpreter without `markdown_it`, the import inside `_rollout` raises before anything is written, so it stays a refusal.
2. **Prevention.** Not at `prepare`. No smaller probe exists there: the environment the launcher's Bash will have is not known at prepare, and v110 already keeps a venv path unresolved. The precise place is the wrapper itself. One hoisted import in `run()` (CR-02) makes the failure happen in the exact environment the wrapper runs in, before the paid exec. It costs +1 line and one in-process test.
3. **A mid-wave commit: no, not for the fix commit.** These are the code paths and what each compares.
   - **Unaffected:**
     - `close_round` reads the run's base from `launch-input.json` (`_launch_declaration`, `526ce647…`). `_oldest_and_newest_bases` (`tools/wave_driver.py:3412`) makes `newest_base` that same commit.
     - The delegated capture runs `round_evidence.py capture --root <worktree A> --expected-base 526ce647` (`tools/wave_driver.py` delegated-capture step). It reads only the writer worktree.
     - `_close_agent` (`tools/workflow_codex.py:1253`) lists `526ce647..HEAD` **in the worktree** and checks each commit's attribution.
     - The reservation is read only by `prepare` (`_unspent_reservation`, `tools/wave_driver.py:384`/`:1725`) and by `round_evidence`'s declaration, at the base. `close` never re-reads it.
     - `_runs_prepared_after` fires only for another run of the same guide.
   - **`round_close.integrate` admits it** (`tools/round_close.py:458`). It requires only `merge-base --is-ancestor 526ce647 HEAD`, which two extra commits satisfy. It then cherry-picks the writer commits onto the current HEAD. Their paths do not overlap the fix, so the pick does not conflict.
   - **The integration capture takes in the fix.** `close` passes `--capture-base newest_base` (`tools/wave_driver.py:3679`) to that capture, so `round_evidence.capture` diffs `526ce647`→HEAD (`git_changed_paths(root, base)`). Its `produced_entries` therefore hold the fix commit's `tools/workflow_codex.py` and `tests/test_workflow_codex.py` as well as the writer's bytes.
   - **`collect` refuses it.** In `generate_round` (`tools/round_evidence.py`, the integration-writer branch), a snapshot without an agent is checked against `integration_boundary(...)`. That is the wave's agent lines (Agent 1's 8 files), `INTEGRATION_BOUNDARY` (`tools/worker_terminal_record.py:44`: `docs/audits/`, `docs/cycle-state/`, `docs/impl-guides/` and their `docs/plumbrule/` twins) and the context re-record targets. Both source paths are outside it, so collect raises `OwnershipRefusal: writer 'orchestrator:integration…' changed outside guide ownership: ['tests/test_workflow_codex.py', 'tools/workflow_codex.py']`.
   - **The lifecycle-only commits would pass** the ownership check, because the report and the register sit under `docs/audits/` or `docs/cycle-state/`.
   - **The only code escape is wrong.** `close-round --integration-path P --integration-repair P=REASON` (`tools/wave_driver.py:8575`/`:8578`) would record the inline fix as this wave's integration repair. That is false attribution to IMPL-1..IMPL-3's round.
   - **Operator acts do not cover it.** `operator_act_commits` (`tools/wave_driver.py:4390`) captures only first-parent commits from an earlier collection's head **up to** a wave base, never above it.
   - **The procedure forbids it too.** `references/inline-repair.md` Placement says "Never … between a wave's prepare and its close, or during `close-round`".
   - **The sanctioned order:**
     1. With the branch untouched, run the fixed `rebind` from this clone under the venv interpreter: `cd <run dir> && ~/.claude/skills-runtime/bin/python3 <v111>/clone/tools/workflow_codex.py rebind --spec <run dir>/codex-A.launch.json`. The clone carries `fix.patch` (SHA-256 recorded in the Handoff). `rebind` writes only `.out`, `.done`, their `.attempt1` copies and the writer record.
     2. Resume the owed Workflow stages with the pinned 526ce647 toolkit (`tools/delegated_routing.py`: "the `fix` stage is owed when the retained executor …"; `tools/wave_driver.py:2895`).
     3. Run `wave_driver.py close-round 1 c30-gu-w1 --final`.
     4. Only after close, and outside any protected verifier's or outcome owner's window, land the report through `--execute --then-commit`, then CR-01 and CR-02 as two inline commits (`--commit-index --inline-repair docs/audits/pragmatic-review-report-v111.md#CR-0n`, after G-64 admission), then their `landed` rows.
4. **Inline fit.** `inline_repair_bound` returns `None` for each finding's half and for both together (R8).
   - Each is one inline attempt with one trailer, so they are two commits. Commit CR-01 first: it carries the `binding_raised` helper, and CR-02's test then adds only lines.
   - **Not run here.** The inline route's targeted gate would run every test module that imports `tools/workflow_codex.py`, including the whole `tests.test_workflow_codex*` and `tests.test_wave_driver*` modules. This run was not permitted to execute them. R1 covers only the eight named tests.

## Readings

- **R0:** both new tests at `526ce647` (headkit): `FAILED (errors=1)`, rc 1 each (test absent).
- **R1:** with `fix.patch`, 8 named tests: the 4 new ones, plus `test_rebind_republishes_only_a_binding_failure_and_keeps_the_first_receipt`, `test_rebind_refuses_a_nonzero_codex_exit`, `test_rebind_copies_a_backslashed_final_message_and_survives_a_retry` and `test_a_transient_rollout_disconnect_is_retried_before_the_receipt`. Result `Ran 8 tests … OK`, rc 0, under `~/.claude/skills-runtime/bin/python3`.
- **R2:** tests only, with `tools/workflow_codex.py` at `526ce647`: the CR-01 test ERROR and the CR-02 test FAIL. The negative controls pass. rc 1.
- **R3:** with CR-01's half only: the CR-02 test FAIL. rc 1.
- **R4:** with CR-02's half only: the CR-01 test ERROR. rc 1.
- **R5:** the real receipt copy under the unpatched `rebind`: `DELEGATED_REBIND_REFUSED …`, with the bytes unchanged.
- **R6:** the real receipt copy under the patched `rebind`: `MODEL=gpt-6-luna`, `EFFORT=max` and `WRAPPER-EXIT=0`, the final text ending `Terminal state: complete.`, and `.attempt1` equal to the original `130c59d7…4099`.
- **R7:** `env -i` imports. The base interpreter has rc 0 for `launch_preconditions`, `codex_runtime` and `protected_runtime_record`, and rc 1 for `codex_thread` (`No module named 'markdown_it'`). The venv has rc 0 for all four.
- **R8:** `inline_repair_bound` returns `None` for CR-01 (+2/−2 and +65/−0), for CR-02 (+1/−0 and +23/−0) and for both together.
- **R9:** `ruff format --check` and `ruff check` are clean on both files. `mypy tools/workflow_codex.py` reports "Success: no issues found in 1 source file".

## Open operator questions

1. **Inline after close, or a card?** Each finding fits the bound (R8). Neither is a subject of the inline route until G-64 admits it into 16.12.28 through `/add-to-cycle`. Without that admission, they are two cards in the next guide. This report does not pick.
2. **Running the fixed `rebind` from an uncommitted clone during a pinned run.** That is the only order that recovers the wave without a commit above its base (Q3). It is a run of unreleased toolkit code against live run evidence. Its provenance is `fix.patch`'s SHA-256, and the `.attempt1` copies keep the original receipt. The operator chose this route ("D1-B"); this report records the order and does not run it.

## Priced and kept

| Subject | Price | Why it stays | Evidence |
|---|---|---|---|
| `rebind`'s remaining conjuncts (`EXIT=0`, one usage line, `WRAPPER-EXIT=1`, digest match, no prior `.attempt1`) | 0 lines changed | Together they mean the exec finished and only the wrapper's binding failed. Widening any of them would admit a run that did not finish. | R1 negative controls; `test_rebind_refuses_a_nonzero_codex_exit` |
| `_rollout`'s own function-local imports | 4 lines | Kept beside the hoisted import, so `rebind`, which calls `_bind_rollout` without `run()`, still imports what it needs. | R1 |
| `_bind_rollout`'s retry of only the two runtime codes | 0 lines | A missing module does not heal between attempts, so retrying it would only delay the receipt. | `_retryable_binding_error` |

## Additive recommendations found and dropped

- **A `prepare` probe that starts the recorded interpreter with `PYTHONPATH` removed and imports the runtime dependencies.** Dropped: the launcher's environment is not known at prepare, and CR-02 catches the same fault in the real environment for one line.
- **Admitting every `ImportError` in `rebind`.** Dropped: `cannot import name` is a code mismatch that a rebind under the same toolkit cannot heal.
- **Catching `ImportError` in `rebind` to rename a raw traceback `DELEGATED_REBIND_FAILED`.** Dropped: the raw traceback already writes nothing, and the extra line would push CR-01 past +2/−2.

## Handoff
- Source: `operator request`
- Scope: `CR-01`, `CR-02`
- State: `reviewed`
- Evidence: `526ce6472154e5252136151da6802cd1c5d38b92`
- Next: `/impl-guide docs/audits/pragmatic-review-report-v111.md`
