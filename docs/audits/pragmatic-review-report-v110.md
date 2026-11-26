# Pragmatic Review — v110

## Review moment
- **Date:** 2026-11-26 20:21:46
- **Branch:** claude/delivery-overhead-cuts-20261013
- **Commit:** 48d9cb87d1bec36cabbd4b7ef03c48d85b37ee8e — docs: record G-306/G-307 (the guardian wrapper runs from an installed copy outside every Codex workspace)
- **Scope:** the child interpreter the toolkit starts, from one consumer report.
  - **The report.** It comes from session cr-v4-cycle on 16.12.28. `tools/round_close.py` `_python()` returns `str(Path(sys.executable).resolve())`. Under the `~/.claude/skills-runtime` venv, `.resolve()` follows `bin/python3` to the Homebrew base interpreter. So `round_close.py integrate` → `round_evidence.py capture` fails with `ModuleNotFoundError: No module named 'markdown_it'`, and `wave_driver close-round` stops at `close:integrate`. The workaround was to export the venv's `site-packages` as `PYTHONPATH`.
  - **Toolkit text read:**
    - `tools/round_close.py`: `_python`, its six callers and `run_step`;
    - `tools/codex_wave.py`: `prepare_wave`'s launch `argv` and `_run_tool`;
    - `tools/round_evidence.py`: `_recorded_path`, `_resolve_gate_name` and the launch-route argv check;
    - every `sys.executable` site in `tools/`, `references/` and `tests/`;
    - `references/inline-repair.md` and `references/finding_guard.py` `inline_repair_bound`.
  - **History read:**
    - `git log -S'str(Path(sys.executable).resolve())'`. It finds `6e026bdf`, `fd33313a` and `a25e9fc6` (2026-09-05/06), and none of them states a reason for `.resolve()`.
    - v49 to v109 searched for `sys.executable`, `_python()`, `base interpreter` and `skills-runtime`. Only v80 and v81 match, and only inside their recorded commands. Neither prices this.
    - `docs/impl-guides/operator-findings-20261008-2231-routing-binding-repair-impl-guide-20261008-2231-impl-report-20261009-0815.md` already diagnosed the same cause on 2026-10-09: "`round_close.py` starts `references/finding_guard.py` through `_python()`, which resolves `sys.executable` to `/usr/local/Cellar/python@3.14/…`". It was recorded as a deviation and never filed as a finding.
  - **Where readings ran.** Everything ran in fresh `git clone --shared` clones under `…/c30-next-20261116/v110/`:
    - `clone`, at the reviewed commit, holds `fix.patch` (unstaged until the final gate);
    - `head`, at the same commit, is reset between the partial-patch runs.
    - The throwaway venv is `scratch/venv`. It is a plain `python3.14 -m venv` with `include-system-site-packages = false`, and `markdown_it`, `mdurl` and `yaml` are copied into its `site-packages` only. It has the same shape as `skills-runtime` (R0).
    - Every repro ran under `env -i`, so `PYTHONPATH` and `VIRTUAL_ENV` were absent. Scripts are in `scripts/`, and every reading is in `test.log` beside this report.
- **Reviewer:** Claude (pragmatic-review skill)
- **Toolkit version:** 16.12.28

## Summary

**The defect.** Two ways of naming the child interpreter coexist. Twenty-six other launch sites pass `sys.executable` as given. Three sites pass `str(Path(sys.executable).resolve())` instead: `round_close.py` `_python()`, with six callers, and `codex_wave.py` in `prepare_wave`'s client argv and in `_run_tool`. `.resolve()` is the only difference, and it is what breaks. A venv is chosen by the path its interpreter is started through, a rule `tools/round_evidence.py` `_resolve_gate_name` already states. Resolving that path starts the base interpreter, which has none of the venv's packages.

**Reproduced.** In a plain venv with no `PYTHONPATH`, the reported route fails exactly as reported, and passes once `.resolve()` is dropped (R1a/R1b). `codex_wave`'s two sites fail the same way (R1c–R1e). The MacBook never showed it because its base interpreter could import the packages. In that shape the route exits 0 while its child runs outside the venv (R2).

**The fix.** It deletes the three `.resolve()` calls. That is 3 added and 3 removed source lines over two files, and it adds one TestCase. Split by file, each half fits the inline bound. No site that records an interpreter's identity is touched.

## Findings

| ID | Area | Severity | Location | Price | Breaks if removed | Recorded justification | Proposed subtraction |
|----|------|----------|----------|-------|-------------------|------------------------|----------------------|
| CR-01 | 6 | ❌ crit. | `tools/round_close.py` `_python()`: `return str(Path(sys.executable).resolve())`, the interpreter for all six of its child steps (`integrate/commit`, `integrate/capture`, `report/gate`, `report/finding-guard`, `observe/open`, `progress/*`) | **The cost is being paid now, on the installed runtime.** cr-v4-cycle's `close-round` stopped at `close:integrate` and needed a `PYTHONPATH` workaround. The 2026-10-09 implementation report recorded the same cause at `observe/open`. Reproduced (R1a): under a plain venv with no `PYTHONPATH`, `round_close.py integrate --capture-output` exits 1 with "integrate/capture: exit 1 … ModuleNotFoundError: No module named 'markdown_it'", and no capture is written. The cost is invisible where the base interpreter has the packages: then the route exits 0, but its child is the base interpreter, and the probe sees 1 venv process instead of 2 (R2). | **Nothing.** With `return sys.executable`, the same route exits 0 and writes its capture (R1b), and the probe sees 2 venv processes (R2). `RoundCloseIntegrateTests` (20 tests) and `RoundCloseObserveTests` (9 tests) pass (R5). No reader compares `_python()`'s value: `git grep` finds no test that reads it, and `run_step` records nothing (R3). | **None found.** `git log -S` returns `a25e9fc6` only, the commit that introduced the round-close tool, and it states no reason. The toolkit's 26 other launch sites, 16 of them in `wave_driver.py`, pass `sys.executable` unresolved (R3). `round_evidence.py` states the opposite rule: "The located path is returned unresolved, because a virtual environment is chosen by the path an interpreter is started through, never by its real path." | **Delete `.resolve()`.** `_python()` becomes `return sys.executable` (+1/−1). The survivor is the unresolved form every other launcher uses. `tests/test_round_close.py` gains `VirtualEnvironmentChildTests` (adds only). Its integrate test runs the real `round_close.py integrate --capture-output` route as a subprocess from a fresh `--without-pip` venv. `PYTHONPATH` is filtered out, and a `.pth` probe counts the venv processes. **Inline fit: yes.** One file changes by 1/1, plus one added-only test file, and `inline_repair_bound` returns `None` (R7). The subject clause still needs G-64 admission. |
| CR-02 | 6 | ⚠️ med. | `tools/codex_wave.py`: `str(Path(sys.executable).resolve())` as the interpreter of `prepare_wave`'s `codex_thread.py` client argv and of `_run_tool`, which starts the `worker_terminal_record.py`, `tier_honouring.py` and `round_evidence.py` gates | **The same failure, on the Codex wave route.** No consumer report records it yet. Reproduced: under the plain venv, `_run_tool('round_evidence.py', ('--help',))` returns rc 1 with "ModuleNotFoundError: No module named 'markdown_it'" (R1c). `tools/codex_thread.py`, the client that the `prepare_wave` argv starts, exits 1 the same way under the resolved interpreter and 0 under the venv path (R1e). | **Nothing.** With `sys.executable`, `_run_tool` returns rc 0 (R1d). The recorded client argv stays absolute, which is the only property `round_evidence.py`'s launch-route check reads: `Path(argv[0]).is_absolute()` (R3). `CodexWaveTests` (19 tests, which prepare, record and declare that argv) and `CodexWaveCloseTests` (26 tests, through `_run_tool`) pass (R5). | **None found.** `git log -S` returns `6e026bdf` and `fd33313a`, and neither states a reason. The survivor and the stated rule are the same as for CR-01. | **Delete both `.resolve()` calls.** Each argv's first element becomes `sys.executable` (+2/−2). The same TestCase gains `test_a_codex_wave_gate_runs_in_the_venv_interpreter` (adds only): a venv child calls the real `_run_tool`, and the probe must see 2 venv processes. **Inline fit: yes.** One file changes by 2/2, plus one added-only test file (R7). The test reaches the `_run_tool` site. Only R1e reads the `prepare_wave` site. |

## Expected effects

| Finding | Observable | Read how | Value at emission |
|---|---|---|---|
| `docs/audits/pragmatic-review-report-v110.md#CR-01` | whether `round_close.py integrate --capture-output`, started from a plain venv with `PYTHONPATH` removed, exits 0 with empty stderr, and starts its `round_evidence.py capture` child in that same venv (two distinct venv pids, one prefix) | From the repository root run `python3 -m unittest tests.test_round_close.VirtualEnvironmentChildTests.test_integrate_captures_through_the_venv_interpreter`. This is an exact structural reading: unittest's own result line over a tuple equality on the real subprocess's exit status and stderr, and an exact `(2, 1)` count from the probe | `FAILED (errors=1)` at `48d9cb87`, where the class is absent (R4e). With the test alone it is FAIL (R4b). With `tools/round_close.py`'s half of `fix.patch` it is `ok` (R4c), and with the whole patch it is `OK` (R4a). |
| `docs/audits/pragmatic-review-report-v110.md#CR-02` | whether `codex_wave._run_tool`, called from a plain venv with `PYTHONPATH` removed, starts its gate in that same venv and gets exit 0 | From the repository root run `python3 -m unittest tests.test_round_close.VirtualEnvironmentChildTests.test_a_codex_wave_gate_runs_in_the_venv_interpreter`. This is an exact structural reading, as above | `FAILED (errors=1)` at `48d9cb87` (R4e). With the test alone it is FAIL (R4b). With `tools/codex_wave.py`'s half of `fix.patch` it is `ok` (R4d), and with the whole patch it is `OK` (R4a). |

## Questions answered

1. **Reproduced, through real subprocesses with `PYTHONPATH` absent.**
   - **The venv.** It is not `--system-site-packages`. `scratch/venv/bin/python3 → python3.14 → /opt/homebrew/opt/python@3.14/bin/python3.14` realpaths to `…/Cellar/python@3.14/3.14.10/…/bin/python3.14`, the same chain as `~/.claude/skills-runtime/bin/python3`. `markdown_it` imports from the venv path and not from the realpath (R0).
   - **The reported route.** The command was `env -i … scratch/venv/bin/python3 tools/round_close.py integrate --root <fresh repo> --base <HEAD> --capture-output <file>`. At `48d9cb87` it exits 1 with "round close blocked: integrate/capture: exit 1: … No module named 'markdown_it'" (R1a). With the fix it exits 0 and writes the capture, `terminal_state: complete` (R1b).
   - **The MacBook shape.** With the deps exported to the base interpreter through `PYTHONPATH`, both kits exit 0. A `.pth` probe that logs every venv start counts 1 venv pid at HEAD and 2 with the fix (R2). So a green route proves nothing about which interpreter ran, and that is why the test counts venv starts instead of reading the exit status alone.
2. **Inventory.** `git grep` over `tools/`, `references/` and `tests/` at `48d9cb87` finds 8 resolution sites (R3).
   - **Launch only, the subject:**
     - `tools/round_close.py:180` (CR-01);
     - `tools/codex_wave.py:564`, `:1167` (CR-02). The `:564` argv is also recorded, and its reader checks only that it is absolute.
   - **Identity records, which stay resolved:**
     - `tools/round_evidence.py` `_recorded_path` (`real = Path(os.path.realpath(located))`), the gate-run's recorded interpreter. Its launch path stays unresolved by its own docstring.
     - `tests/test_round_evidence.py:8745`, which asserts that recorded identity.
     - `tests/test_scratch_workspace_contract.py:2002`, which compares interpreter realpaths in a probe child.
     - `tests/test_skill_behaviour.py:8552`, a fixture's `environment_selectors.python_executable` value.
   - **Not an interpreter resolution:**
     - `tools/codex_thread.py:1142` and `tests/test_launch_preconditions.py:3197` resolve `__file__` and leave `sys.executable` bare.
   - **No other spelling.** `os.path.realpath(sys.executable)` occurs only in the two tests above. No `sys._base_executable` or `base_prefix` is read anywhere. All the other launch sites pass `sys.executable` bare: `wave_driver.py` 16, `concurrent_test_run.py`, `scratch_workspace.py`, `protected_codex.py`, `protected_workspace.py`, `lifecycle_gate_dispatch.py` (`_PYTHON`), `context_budget_rerecord.py` and `codex_thread.py`.
3. **The smallest change and its test.**
   - **The change.** `fix.patch` deletes the three `.resolve()` wrappers (`tools/round_close.py` +1/−1, `tools/codex_wave.py` +2/−2) and adds `VirtualEnvironmentChildTests` to `tests/test_round_close.py` (+116/−0).
   - **How the test works.** Each test builds a `--without-pip` venv from `sys.executable` and drops one `.pth` file into its `purelib`. That file holds the parent directories of the runner's own `markdown_it`, `mdurl` and `yaml` packages, plus one import line that appends `pid prefix` to a probe log whenever `PLUMBRULE_VENV_PROBE` is set. A base interpreter never reads that file. The child environment drops `PYTHONPATH`, `PYTHONHOME` and `VIRTUAL_ENV`.
   - **Why it counts pids.** On this host one framework Python start writes the probe twice, so the test counts distinct pids, not lines.
   - **It fails on the resolved form, per half** (R4b–R4d):
     - with the test alone, both tests FAIL;
     - with only `round_close.py` fixed, the integrate test passes and the codex test fails;
     - with only `codex_wave.py` fixed, the reverse.
   - **Other readings.** Both tests together take 0.5 s. Ruff format and check are clean. Single-file `mypy` gives 124 errors in 8 files both before and after the patch, with none in the added class or on the three changed lines (R6/R6b).

## Open operator questions

1. **Inline, or a card?** Each finding fits the bound on its own (R7). `fix.patch` as one commit does not: it changes two source files. Neither is a subject of the inline route yet: each needs G-64 admission into 16.12.28 through `/add-to-cycle`, and each commit must land outside a protected verifier's or outcome owner's start-to-commit window and outside `close-round`.
   - **Order.** The CR-01 commit carries the test class's helpers, and the CR-02 commit then adds only its one test method. Applying them in that order keeps both test changes adds-only.
   - **Not run here.** The inline route's targeted gate would run every test module importing `tools/round_close.py` or `tools/codex_wave.py`. That includes the whole `tests.test_round_close*`, `tests.test_wave_driver*` and `tests.test_codex_wave` modules, which this run was not permitted to execute. R5 covers only the four TestCases named there.
   - Without admission, these are two cards in the next guide. This report does not pick.

## Priced and kept

| Subject | Price | Why it stays | Evidence |
|---|---|---|---|
| `tools/round_evidence.py` `_recorded_path`, the realpath of a gate-run interpreter | 1 line (`real = Path(os.path.realpath(located))`) | It is an identity record, not a launch. A `full-gate-run-v1` record must name the binary that actually ran, and its launch path is already unresolved by its own docstring. | `CLAUDE.md` gate-reuse identity paragraph; R3 |
| `tests/test_round_evidence.py:8745`, `tests/test_scratch_workspace_contract.py:2002` and `tests/test_skill_behaviour.py:8552` | 3 lines | Each asserts or fixtures a recorded identity, not a child launch. Unresolving one would change what it measures. | R3 |
| Recorded `codex_wave` client argvs that already hold the resolved path | 0 lines | Committed or retained records stay valid: the reader checks only `is_absolute()`, which both forms satisfy. No history is rewritten. | `tools/round_evidence.py` launch-route check; R3 |

## Additive recommendations found and dropped

- **A census test forbidding `Path(sys.executable).resolve()` toolkit-wide.** Dropped. It is new gate surface, and the behavioural test already fails on the resolved form at both changed files.
- **A `CLAUDE.md` or `references/` sentence stating the venv-path rule.** Dropped. `round_evidence.py`'s docstring already states it, and the sentence would push both changes outside the inline bound.
- **Covering `prepare_wave`'s client argv with its own subprocess test.** Dropped. It would need a full wave fixture, and R1e reads that site's child directly.

## Handoff
- Source: `operator request`
- Scope: `CR-01`, `CR-02`
- State: `reviewed`
- Evidence: `48d9cb87d1bec36cabbd4b7ef03c48d85b37ee8e`
- Next: `/impl-guide docs/audits/pragmatic-review-report-v110.md`
