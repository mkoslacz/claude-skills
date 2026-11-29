# Pragmatic Review — v137

## Review moment
- **Date:** 2026-11-29 06:36:35
- **Branch:** claude/delivery-overhead-cuts-20261013
- **Commit:** 7b9fd3cbf1e67d2f904fa3c9ee1f2d34e9755dd6 — release: 16.12.42 — an admitted evidence-only repair reaches its final close
- **Scope:** the host state the test suite reaches through `close-round --final`'s `readings` step: the Claude model cache under `~/.claude/cache/model-catalog`, and through it `claude_models.refresh()`, its sleep and its real `claude -p`. Also the smallest central repair that keeps every test process off the host's agent CLIs and their caches. The `tests-review` lens `### 4. Host reproducibility` in `references/tests-review-areas.md` applies too.
  - **Subject.** The v136 reviewer's note (`docs/audits/pragmatic-review-report-v136.md`, `## What was not done`). There a tripwire logged `claude called -p --model claude-haiku-5-5 --max-turns 1 Reply with OK.`, and `tests.test_wave_driver_2` took 680 s against 81 s twenty minutes earlier.
  - **Toolkit text read:**
    - `tools/wave_driver.py`: `close_round`'s `readings` branch (lines 5610–5636) and `final_readings`.
    - `tools/claude_models.py`: `capture`, `validity`, `require_launch_margin`, `refresh` and `main`.
    - `tools/launch_preconditions.py` `resolved_codex_path` and `codex_home`.
    - `tools/terminal_owner.py`: its two `shutil.which("claude")` sites and `_claude_native_path`.
    - The `CLAUDE_CONFIG_DIR` readers in `tools/delegated_routing.py`, `tools/inner_redispatch.py` and `tools/guardian_register.py`.
    - `tests/__init__.py`, `tests/claude_model_fixture.py`, `tests/test_suite_entrypoint_contract.py`, and the three tests that start a host CLI on purpose.
    - `references/inline-repair.md` and `references/tests-review-areas.md` area 4.
  - **Predecessors read:**
    - v7 CR-04 (`b68d4e33`, which added the readings refresh and the wait) and v45 CR-02.
    - v65 CR-02 (the wait now prints `CLAUDE_MODEL_REFRESH_WAIT`) and v136.
    - None of v49–v136 carries this finding. v136 named it and left it to this lens.
  - **Where readings ran.**
    - A `git clone --shared` checkout under `…/c30-next-20261116/v137/clone`, detached at the reviewed commit. A second pristine clone, `…/v137/control`, held the controls (the patch minus one hunk, the test hunk alone).
    - Every run went through `run.sh`. It sourced `env.sh`, unset `TMUX` and `TMUX_PANE`, set the private `PLUMBRULE_HOST_GATE_LOCK` and used a fresh `TMPDIR` under the session scratchpad.
    - A tripwire `claude`/`codex` was first on `PATH`. Each logs its argv to `tripwire/calls.log` and exits 1.
    - The dynamic census (`probes/census.py`) also sent every in-process launch of a host CLI by absolute path to the tripwire, so no real `claude` or `codex` process was started.
    - The host-cache states were set by a throwaway `HOME` holding one cache-shaped fixture (`probes/fake_home.py`), with `GIT_CONFIG_GLOBAL` kept on the operator's file. No host configuration was written.
- **Reviewer:** Claude (pragmatic-review skill)
- **Toolkit version:** 16.12.42

## Summary

**The suite pays, on every run, for host state it has no use for.**
- `close_round`'s `readings` step runs `claude_models.require_launch_margin(claude_models.capture())` before the readings, and on any refusal runs `claude_models.refresh()` with the refusal suppressed.
- `capture()` with no catalogue reads `Path.home() / ".claude/cache/model-catalog"`.
- `refresh()` resolves `claude` on `PATH`. If the cache it reads is inside the 600 s launch margin, it sleeps until the cache goes stale. Then it runs `claude -p --model <economy arm> --max-turns 1 "Reply with OK."`.
- Two shipped tests reach this path with nothing isolated:
  - `tests.test_wave_driver_2.SelfClosingWaveTests.test_a_failed_card_and_a_dead_launcher_close_by_toolkit_commands_only` (one call);
  - `tests.test_wave_driver_routes.WaveDriverRouteTests.test_context_fixture_absence_auto_skips_and_explicit_conflict_refuses` (two calls).
- The outcome never depends on the cache, because the refusal is suppressed. Only cost and time depend on it.
- The host decides the cost:
  - a cache with more than 600 s left costs nothing;
  - a cache inside the margin costs a sleep of up to 600 s, then three real headless calls;
  - a stale or absent cache costs three real headless calls at once.
- Measured at `7b9fd3cb`:
  - with 45 s left the two tests took 47 s and made 3 tripwire calls;
  - with a stale cache they took 3 s and made 3 calls (`test.log` §3).
- The same tests run in every full release gate.

**One finding, one root cause.**
- **CR-01 (⚠️ med.).** The suite's entry point isolates `git` and the host gate lock, but not the host's agent CLIs or Claude's config directory.
- The repair has four parts:
  1. `tests/__init__.py` puts refusing `claude`/`codex` stand-ins on `PATH`, after the `git` shim.
  2. It points `CLAUDE_CONFIG_DIR` at an empty directory.
  3. It makes the test process raise `RealAgentCLIRefused` (a `BaseException`) before it starts a host CLI by any spelling. A declared native probe admits one through `tests.native_agent_cli`.
  4. `claude_models.capture` honours `CLAUDE_CONFIG_DIR`, as `delegated_routing`, `inner_redispatch`, `terminal_owner` and `guardian_register` already do.
- Ten `Path.home` patches that existed only to point `claude_models` at a fixture now set `CLAUDE_CONFIG_DIR`. That is narrower than patching `Path.home` for the whole process.
- The three deliberate native probes take the host path through the declared admission.
- After the patch, the same two tests take 3–4 s in both cache states with 0 tripwire calls (`test.log` §4).

**Lens note.** This lens never adds, and the guard and the pins are additions. They come from the `tests-review` host-reproducibility lens, as the brief directs. The subtraction this row carries is the suite's reach into the host: a sleep and a paid call that no assertion reads.

## Findings

| ID | Area | Severity | Location | Price | Breaks if removed | Recorded justification | Proposed subtraction |
|----|------|----------|----------|-------|-------------------|------------------------|----------------------|
| CR-01 | 8 | ⚠️ med. | `tests/__init__.py`, the suite's single entry point, which isolates `git` (`install_developer_git_on_path`) and the host gate lock (`isolate_host_gate_lock`) but neither the host's agent CLIs nor Claude's config directory. The host reach is `tools/wave_driver.py` `close_round`, `readings` branch (`claude_models.require_launch_margin(claude_models.capture())` at line 5624, then `claude_models.refresh()` at 5627 under `suppress`), through `tools/claude_models.py` `capture` (`Path.home() / ".claude" / "cache" / "model-catalog"`, line 182) and `refresh` (`shutil.which("claude")` 465, `time.sleep(seconds_to_expiry)` 488, `claude -p … "Reply with OK."` 493–506). Test homes: `tests/test_wave_driver_2.py` `SelfClosingWaveTests`, `tests/test_wave_driver_routes.py` `WaveDriverRouteTests`, `tests/test_suite_entrypoint_contract.py` | **Paid on every run of two shipped tests, by the host's cache state.** Dynamic census at `7b9fd3cb` (`test.log` §2): `close_round` reached a host-cache `capture()` in exactly `SelfClosingWaveTests.test_a_failed_card_and_a_dead_launcher_close_by_toolkit_commands_only` (1 call) and `WaveDriverRouteTests.test_context_fixture_absence_auto_skips_and_explicit_conflict_refuses` (2 calls), over the seven modules that drive `close-round`. Reproduction on those two tests (§3): a host cache 45 s from stale gives 47 s and 3 tripwire calls `claude called -p --model claude-haiku-5-5 --max-turns 1 Reply with OK.`; a stale cache gives 3 s and the same 3 calls. With the real 600 s margin the sleep is up to 600 s: v136 measured `tests.test_wave_driver_2` at 680 s against 81 s. Each call is a real headless model call that is paid for when a logged-in `claude` is on `PATH`. A successful call also rewrites the host cache. On a host whose cache is fresh the cost is 0, so the gate's duration depends on when Claude Code last ran there. That is a named drift source under host reproducibility: **the suite reads `~/.claude/cache/model-catalog` and runs whatever `claude` `PATH` resolves**. Static census (§2): six tests drive a `--final` close with neither `readings` skipped nor `claude_models` patched; four of them stop before the readings | **Nothing a reader relies on.** No assertion reads the refresh: its refusal is suppressed. On the patch (§4–§6): the same two tests take 3–4 s in both cache states with 0 tripwire calls; `capture()` refuses `CLAUDE_MODEL_EVIDENCE_REQUIRED` against the suite's empty config dir; `refresh()` refuses at once with `CLAUDE_MODEL_REFRESH_FAILED: claude exited 1: PLUMBRULE_SUITE_AGENT_CLI_REFUSED: claude -p --model claude-haiku-5-5 --max-turns 1 Reply with OK.`, and no sleep. Production is unchanged for an operator without `CLAUDE_CONFIG_DIR`. The readings refresh and its wait stay (v7 CR-04). 26 modules re-run on the final patch (§6): 23 OK. The three native-probe modules fail exactly as at `7b9fd3cb` under the review tripwire (1 failure, 6 failures, 1 error, the same 8 tripwire calls), because the admitted host CLI is the tripwire there | **For the host reach: none, and the suite records the opposite intent.** `tests/claude_model_fixture.py`'s docstring reads "Cache-shaped Claude enumeration fixtures; no host catalogue dependency". `b68d4e33` (v7 CR-04) patched `claude_models.capture` in `CloseRoundTests.setUp` when it added the refresh, but not in the two other fixtures that reach it. `tests/test_terminal_owner.py` carries "An empty cache home: the absent runtime is named before any evidence is read, whatever catalogue the host running this test holds". **For the production path, kept:** the readings refresh and the margin wait (v7 CR-04: "five of the final close's 33 readings … recorded `CLAUDE_MODEL_EVIDENCE_REQUIRED: no fresh cache`"; v65 CR-02 made the wait print). **For the three host-CLI tests, kept:** they start no model task, and `CLAUDE.md` Gotchas records the native CLI smoke's start bound. Searched: `git log -S"claude_models.refresh()"` (only `b68d4e33`), `grep -l "model-catalog\|host catalogue\|claude -p"` over `docs/audits/pragmatic-review-report-v*.md` and `tests-review-report-v*.md` (v7, v45, v65 and v136; none files this) | **Survivor: the suite's own entry point owns the host boundary for agent CLIs, as it already does for `git`.** (1) `tests/__init__.py`: `host_agent_clis()` records every host `claude`/`codex` on the inherited `PATH`, plus Codex's standalone install. `install_agent_cli_stand_ins()` creates one directory of refusing `claude`/`codex` scripts (`PLUMBRULE_SUITE_AGENT_CLI_REFUSED: <name> <argv>`, exit 1). It is installed before the `git` shim, so `git` stays the leading entry, and a child that inherits it keeps it. It also holds the empty `claude-config` that `CLAUDE_CONFIG_DIR` names. `refuse_host_agent_clis()` wraps `Popen.__init__` and raises `RealAgentCLIRefused` for a host CLI by path, by name, as `executable` (keyword or third positional) and through a shell. `native_agent_cli(name)` admits the host's first CLI inside one `with` block. (2) `tools/claude_models.py` `capture`: the cache directory is `CLAUDE_CONFIG_DIR` or `~/.claude`, plus `cache/model-catalog` (+4 −1). (3) Ten `patch("tools.claude_models.Path.home", …)` sites (`test_claude_models` 1, `test_launch_preconditions` 1, `test_runtime_execution_contract` 1, `test_terminal_owner` 7) become `patch.dict(os.environ, {"CLAUDE_CONFIG_DIR": …/.claude})`. (4) The three deliberate host-CLI tests take their binary from `self.enterContext(tests.native_agent_cli(...))`. (5) Four pins in `SuiteAgentCLIGuardTests`. `fix-CR-01.patch` numstat: `138 0` `tests/__init__.py`, `127 0` `tests/test_suite_entrypoint_contract.py`, `4 1` `tools/claude_models.py`, `21 7` `tests/test_terminal_owner.py`, and seven files of at most 5 lines each. **Inline fit: no.** `inline_repair_bound` returns "it changes more than one file plus one added-only test file", and for `tools/claude_models.py` with its test alone "it changes tools/claude_models.py by more than 3 added or removed lines" (§8). The route is P1 (`--commit-index --targeted-gate`, an operator-confirmed `landed`) under a G-64 admission, or the full route |

## Expected effects

| Finding | Observable | Read how | Value at emission |
|---|---|---|---|
| `docs/audits/pragmatic-review-report-v137.md#CR-01` | whether a test process resolves `claude`/`codex` to refusing stand-ins in a child, refuses to start a host CLI by every spelling unless a declared native probe admits it, and has `claude_models.capture()` and `refresh()` ignore a host cache inside its launch margin, with no sleep and no host CLI | From the repository root run `python3 -m unittest tests.test_suite_entrypoint_contract.SuiteAgentCLIGuardTests`. This is an exact structural reading: unittest's own result line over `assertEqual` on a child's resolved directories and refusal lines, `assertRaises(tests.RealAgentCLIRefused)` on five spellings plus the admitted and readmitted run, and `assertRaisesRegex` on `capture()` and `refresh()` under a `HOME` holding a cache 60 s from stale, with `time.sleep` patched to fail. The "host" CLI is a temporary script declared to the guard, so the reading needs no installed `claude` or `codex` | At `7b9fd3cb`, where the class is absent, it is `FAILED (errors=1)` (F0). With the test hunk alone it is `FAILED (failures=1, errors=3)` (F2): three tests error because the guard's names do not exist, and the refresh test fails with "ModelRefusal not raised" because `capture()` read the `HOME` cache. With `fix-CR-01.patch` it is `OK` (F1). With the patch minus the `tools/claude_models.py` hunk it is `FAILED (failures=1)` (F3). With the patch minus the `refuse_host_agent_clis()` call it is `FAILED (failures=6)` (F4). With the patch minus the stand-ins it is `FAILED (failures=2)` (F5) |

## Questions answered

1. **(a) The path, and every test module that reaches it** (`test.log` §1–§3).
   - **Path:**
     - `close_round` → `elif name == "readings"`, unless `--skip readings=…`;
     - → `claude_models.require_launch_margin(claude_models.capture())`. `capture()` with no catalogue reads `Path.home()/.claude/cache/model-catalog/*.json` and returns the freshest unexpired cache, else refuses;
     - → on any `ModelRefusal`, `claude_models.refresh()` under `suppress(ModelRefusal)`;
     - → `shutil.which("claude")`, then `resolve_launch_pair("economy", "default")`, then `capture()` again;
     - → inside the 600 s margin, `time.sleep(seconds_to_expiry)`;
     - → `subprocess.run([claude, "-p", "--model", model, "--max-turns", "1", "Reply with OK."], timeout=45)`.
     - `close_round` is the only production caller of `refresh()` (`grep -rn "\.refresh()" tools references --include='*.py'`: one hit, `tools/wave_driver.py:5627`).
     - `codex_wave.py close --final` writes the same readings but never refreshes.
   - **Dynamic census** (`probes/census.py`). It recorded every `capture()` without a catalogue, every `refresh()` (made to refuse at once) and every `Popen` of `claude`/`codex`. It ran over the seven modules that drive `close-round`:
     - `test_wave_driver_2` (110 tests): 1 host capture, `SelfClosingWaveTests.test_a_failed_card_and_a_dead_launcher_close_by_toolkit_commands_only`;
     - `test_wave_driver_routes` (17): 2 host captures, `WaveDriverRouteTests.test_context_fixture_absence_auto_skips_and_explicit_conflict_refuses`;
     - `test_wave_driver` (180), `test_delivery_flow_e2e` (17), `test_delivery_flow_e2e_2` (4), `test_evidence_retention` (79) and `test_report_kit` (13): 0.
     - `CloseRoundTests` patches `claude_models.capture` in `setUp` (`b68d4e33`), so it does not reach the path while the host cache is fresh. v136's attribution to `CloseRoundTests` was the module, not the class.
     - Neither reaching fixture isolates `HOME` or the cache path.
   - **Static census.** Six test methods in those modules drive a `--final` close with neither `readings` skipped nor `claude_models` patched:
     - the two above;
     - `DelegatedAndSiblingCloseTests` ×2, `DeliveryFlowE2ETests.test_an_agent_the_caller_captured_runs_no_writer_step_in_close_round` and `DeliveryFlowSlowE2ETests.test_full_flow`. These four stop before the readings, as the dynamic census shows.
   - **The same reach outside `close-round`**, read with the same census:
     - `test_launch_preconditions.CardlessRungTests` makes 34 no-catalogue `capture()` calls, all under its own `Path.home` patch (the suite still passes with an empty `HOME`, §2);
     - the three deliberate host-CLI tests: `test_terminal_bootstrap_sandbox` (`claude --print`, empty input), `test_guardian_register` (`codex execpolicy check` ×6) and `test_protected_workspace` (`codex sandbox`). Each reached the tripwire.
     - No `Popen` of a host CLI by absolute path was seen in the 12 census modules. One such reach exists in the code: `resolved_codex_path` also tries `CODEX_HOME/packages/standalone/current/bin/codex`, which this host has.
   - **Tripwire reproduction** (§3, the two tests, `7b9fd3cb`):

     | host cache | elapsed | tripwire calls |
     |---|---|---|
     | 45 s from stale (inside the margin) | 47 s | 3 |
     | stale | 3 s | 3 |
     | fresh with > 600 s left (the live host cache during the census) | 82 s for the whole module | 0 |

2. **(b) The smallest central repair, priced against "do nothing".**

   | Option | Price | Keeps / breaks | Verdict |
   |---|---|---|---|
   | D0: do nothing | 0 lines. Every full gate and every targeted run of the two modules pays by host state: 0, or up to 600 s plus 3 real `claude -p` calls (inside the margin), or 3 calls at once (stale cache). That is paid money on a logged-in host, a host-cache rewrite, a gate whose duration is unpredictable, and a 45 s call timeout per call when the network is slow. No test result changes, so nothing notices. | keeps everything; leaves the drift source | refused |
   | D1: patch `claude_models.capture` in `SelfClosingWaveTests` and `WaveDriverRouteTests`, as `CloseRoundTests` does | about +8 lines | closes the two measured tests only; the next fixture that reaches `--final` readings, or any test that runs a host `claude`/`codex`, repeats it; no guard | rejected |
   | D2: production: drop `require_launch_margin` from the readings step, so `refresh()` runs only with no fresh cache and then never sleeps | −1 call | removes up to 600 s of production wait too, but a stale host cache still makes the tests run `claude -p` at once, and a reading that enforces the margin itself (the report-kit class v7 measured) would record `CLAUDE_CATALOGUE_EXPIRING`; it reverses half of v7 CR-04 without a measurement | rejected (and outside this lens: production behaviour) |
   | D3: the readings step takes model evidence from the launch inputs | `close-round` has no `--claude-catalogue` input (`grep -n "claude-catalogue" tools/wave_driver.py`: `render`, `verifying`, `outcome` only), and the readings are guide commands that read the host cache themselves | an addition that would not stop the readings' own reads | rejected |
   | D4: `tests/__init__.py` sets `HOME` to a temporary directory | about +10 lines | also moves `git`'s global identity, a child's user site-packages, `evidence_retention.SHARE` and `codex_home`; too broad to verify without the whole-tree runner, which this brief forbids | rejected |
   | D5: refusing stand-ins on `PATH` only | about +25 lines | stops the paid call, but still reads the host cache and still sleeps up to 600 s inside the margin, because `refresh()` sleeps before it calls | rejected (CR-01 contains it) |
   | **CR-01**: stand-ins + empty `CLAUDE_CONFIG_DIR` + in-process refusal + `claude_models` honours `CLAUDE_CONFIG_DIR` | +306 −16 over 10 files (tests/ and `tools/claude_models.py` +4 −1) | 0 s of sleep, 0 host calls and 0 host-cache reads for `claude_models`; production unchanged without `CLAUDE_CONFIG_DIR`; three native probes admitted by declaration | proposed |

   - **Why `CLAUDE_CONFIG_DIR` and not a new variable.** It is Claude Code's own setting, and four toolkit readers already resolve `~/.claude` through it (`delegated_routing.py:464`, `inner_redispatch.py:348`, `terminal_owner.py:1407`, `guardian_register.py:79`). `claude_models` was the one reader that ignored it. A side effect: the suite's empty directory also isolates those four readers.
   - **Why the ten `Path.home` patches move.** With the suite's `CLAUDE_CONFIG_DIR` set, `capture()` no longer reads a patched `Path.home`. Before the move, 1 test in `test_claude_models` and 21 subtests in `test_launch_preconditions` failed (§6). `patch.dict(os.environ, {"CLAUDE_CONFIG_DIR": …})` points at the same fixture directory and leaves `Path.home` alone for every other reader in the process.

3. **(c) The pins** (`fix-CR-01.patch`; one new TestCase, `tests.test_suite_entrypoint_contract.SuiteAgentCLIGuardTests`).
   - `test_a_child_resolves_both_names_to_refusals_and_keeps_the_suite_config`: a `python3 -I` child that does not import `tests` resolves both names to the stand-in directory. Each exits 1 with `PLUMBRULE_SUITE_AGENT_CLI_REFUSED: <name> -p Reply with OK.`, and the child sees the suite's empty `claude-config`.
   - `test_this_process_refuses_a_host_cli_by_every_spelling`: a declared host script refuses by path, by name through `env`, as `executable=`, as the third positional, and through `shell=True`. `RealAgentCLIRefused` is not an `Exception`, so `suppress(ModelRefusal)` or `except Exception` cannot swallow it. A test's own `claude` stub still runs (negative control).
   - `test_a_declared_native_probe_admits_the_host_cli_only_inside_its_block`: `native_agent_cli("claude")` yields the host path and admits it, and refuses it again after the block.
   - `test_a_model_refresh_reads_no_host_catalogue_and_never_waits_for_it`: the repaired path. A `HOME` holds a cache 60 s from stale and `time.sleep` is patched to fail. `capture()` refuses `CLAUDE_MODEL_EVIDENCE_REQUIRED`, and `refresh()` refuses with the stand-in's line and does not sleep.
   - Each pin was shown to fail on its control (F2–F5, §5).

## Readings

- **Static:** `test.log` §1. **Census:** §2. **P0 and P1 reproduction:** §3 and §4. **F0–F5:** §5; see `## Expected effects`.
- **Targeted tests** on the final patch (§6; one process and a fresh `TMPDIR` per module):
  - OK: `test_suite_entrypoint_contract` 19, `test_claude_models` 28, `test_launch_preconditions` 133, `test_wave_driver_routes` 17, `test_delegated_routing` 26, `test_report_route_launch_margin` 5, `test_report_kit` 13, `test_inner_redispatch` 80, `test_implementation_authorship` 35, `test_runtime_execution_contract` 316, `test_git_spawn_census` 42, `test_concurrent_test_run` 54, `test_lightweight_contract` 130;
  - OK: `test_wave_driver_2` 110 (81 s), `test_terminal_owner` 47, `test_wave_driver` 180, `test_terminal_owner_2` 11, `test_host_gate_lock` 22, `test_terminal_owner_3` 47, `test_probe_runner` 169, `test_delivery_flow_e2e` 17, `test_evidence_retention` 79 and `test_delivery_flow_e2e_2` 4;
  - 0 tripwire calls across those 23 modules.
  - The native-probe modules read the same at `7b9fd3cb` and on the patch under the review tripwire: `test_terminal_bootstrap_sandbox` `FAILED (failures=1)`, `test_guardian_register` `FAILED (failures=6)`, `test_protected_workspace` `FAILED (errors=1)`, and the same 8 tripwire calls.
- **Lint** on the patch (§7): `ruff format --check .` ("332 files already formatted"), `ruff check .` ("All checks passed!") and `python3 -m mypy` ("Success: no issues found in 55 source files"). All exit 0.
- **Inline bound:** §8. **Patch application:** §9. **Staged gate:** §10. **Tripwire log:** end of `test.log`.

## What was not done

- **No real `claude` or `codex` ran**, so the three native probes were not observed passing on the patch. Under the review tripwire they read the same as at `7b9fd3cb`. Their admission is pinned with a declared stand-in (`test_a_declared_native_probe_admits_the_host_cli_only_inside_its_block`).
- **Whether Claude Code writes its model catalogue under `CLAUDE_CONFIG_DIR` was not measured**, because that needs a real `claude`. For an operator without `CLAUDE_CONFIG_DIR`, `capture()` reads the same path as at 16.12.42. For one who sets it, `capture()` now follows the variable, as the four sibling readers do. If the CLI ignored the variable, that operator's `refresh()` would end `CLAUDE_MODEL_REFRESH_CAPTURE_FAILED` (open question 2).
- **The whole suite was not run**, because the brief forbids the whole-tree runner. 26 modules ran: every module the patch edits, every module that drives `close-round`, every reader of `CLAUDE_CONFIG_DIR` and every module that covers `tests/__init__.py`'s `Popen` wrapping. A module outside that set that runs a host CLI on purpose would now fail by name with `RealAgentCLIRefused`. That is the guard's intent, but it was not swept.
- **A child process that starts Codex's standalone install by absolute path** (`resolved_codex_path`'s `CODEX_HOME` candidate) is not refused. Children get only the `PATH` stand-ins. In-process it is refused, and no census module showed such a child. Isolating `CODEX_HOME` for the suite was not proposed: it is unmeasured and wider than this root cause.
- **The Codex close path** (`tools/codex_wave.py close --final`) never refreshes and was not changed.
- The consumer repositories were not read.

## Open operator questions

1. **Should the three deliberate host-CLI tests keep running by default** (declared admission, as proposed) **or only on an explicit opt-in?** As proposed, today's coverage is kept, including the native CLI smoke whose start bound `CLAUDE.md` records. None of the three starts a model task. An opt-in would make "no test starts a host agent CLI" literal, but every gate would lose those three readings.
2. **Does `claude_models` follow `CLAUDE_CONFIG_DIR` for operators too** (as proposed, matching the four sibling readers), **or should only the suite's value be honoured?** Nothing measured shows where the native CLI writes its cache under that variable.
3. **Should CR-01 ship as a 16.12.42 hotfix through P1 under a G-64 admission, or through the full route?** It is outside the inline bound.

## Priced and kept

| Subject | Price | Why it stays | Evidence |
|---|---|---|---|
| `close_round`'s readings refresh and `refresh()`'s margin wait | up to 600 s of production wait per final close whose cache is inside its last 10 min, plus one headless call | recorded measured failure: v7 CR-04 (5 of 33 readings recorded `CLAUDE_MODEL_EVIDENCE_REQUIRED` after the full gate; `refresh` could not renew a cache inside the margin). v65 CR-02 made the wait visible. CR-01 leaves production byte-identical without `CLAUDE_CONFIG_DIR` | `b68d4e33`; `docs/audits/pragmatic-review-report-v7.md#CR-04` |
| The three host-CLI tests (`claude --print` empty input, `codex execpolicy check`, `codex sandbox`) | three host processes per gate, no model task | they are the only readings of the native CLIs' own refusal and sandbox behaviour; `CLAUDE.md` Gotchas records the smoke's measured start bound. CR-01 keeps them behind a declared admission (open question 1) | `tests/test_terminal_bootstrap_sandbox.py`, `tests/test_guardian_register.py`, `tests/test_protected_workspace.py` |
| `CloseRoundTests.setUp`'s `patch.object(claude_models, "capture", …)` | 4 lines | no longer needed for isolation after CR-01, but it keeps the class's 31 test methods that pass `--final` on the no-refresh branch with the fixture's own evidence. Deleting it changes which branch those closes take, and that was not measured here | `b68d4e33` |

## Additive recommendations found and dropped

- **Isolating `CODEX_HOME` in `tests/__init__.py`.** It is unmeasured: no census module reached the standalone Codex from a child.
- **A `--claude-catalogue` input for `close-round`** (D3). It is an addition that would not cover the readings' own cache reads.
- **A suite-level log of stand-in calls, failing the run at exit.** That is new machinery. The in-process refusal already fails the reaching test by name.

## Handoff
- Source: `operator request`
- Scope: `CR-01`
- State: `reviewed`
- Evidence: `7b9fd3cbf1e67d2f904fa3c9ee1f2d34e9755dd6`
- Next: `/impl-guide docs/audits/pragmatic-review-report-v137.md`
