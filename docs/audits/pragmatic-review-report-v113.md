# Pragmatic Review — v113

## Review moment
- **Date:** 2026-11-27 01:44:26
- **Branch:** claude/delivery-overhead-cuts-20261013
- **Commit:** 75353a53e57248e86cb67abf9f8a5c0706dc877a — docs: reserve planned dispatch c30-cl-w1 for wave 1 of docs/impl-guides/operator-findings-20261126-2225-canonical-layout-impl-guide-20261127-0010.md
- **Scope:** the interpreter a delegated Codex writer's checks run under. Covered: `tools/wave_driver.py` `render_brief` (the `## Test scope` runner command), `tools/writer_checks.py` `run_check`, and `tools/workflow_codex.py` `executor_argv`, `run` and `stages`.
  - **The subject.** In wave `c30-cl-w1` of `docs/impl-guides/operator-findings-20261126-2225-canonical-layout-impl-guide-20261127-0010.md`, the wrapper ran on the recorded interpreter `/Users/botmateusz/.claude/skills-runtime/bin/python3` (`codex-A.launch.json` `interpreter`; receipt `WRAPPER-EXIT=0`, gpt-6-luna / max, workspace-write). Every writer command ran as `/bin/zsh -lc …`. There, `command -v python3` printed `/opt/homebrew/bin/python3`, which reported `{'markdown_it': False, 'coverage': False, 'VIRTUAL_ENV_set': False, 'PYTHONPATH_set': False}`. Ten of the writer's 11 non-zero commands failed on a missing module, and it declared IMPL-1..IMPL-4 `FAILED`. The Claude fix stage re-ran the 16 readings under the recorded interpreter, and all 16 passed (`codex-A.fix-return.txt`).
  - **Toolkit text read:**
    - `tools/wave_driver.py`: `render_brief`'s runner command, `validate_writer_call` and the prepare-time `round_evidence.py declare` call;
    - `tools/writer_checks.py`: `run_check`, `_now`, `record_refusal` and `main`;
    - `tools/workflow_codex.py`: `executor_argv`, `prepare_executor`, `read_spec`, `launch_wrapper`, `run`, `stages`, `completed` and `_bind_executor_record`;
    - `tools/workflow_codex.sh`;
    - `tools/delegated_routing.py`: the fix-stage condition, `_validate_retry_cards` and `terminal_card_statuses`;
    - `references/execution-cost-controls.md` `## Writer test scope`, and `references/inline-repair.md`.
  - **History read:**
    - `git log -S'str(toolkit / "tools" / "writer_checks.py")' -- tools/wave_driver.py` returns only `dd8f997d` ("fix: writers run only the checks their own sandbox can execute"). That commit wrote the bare `"python3"` and gives no reason for it.
    - `git log -S'allow_login_shell'` and `git log -S'path_helper'` return no commit about the writer's shell.
    - v49 to v112 were searched for `writer_checks`, `login shell`, `zsh -lc`, `path_helper`, `brew shellenv`, `allow_login_shell` and `shell_environment_policy`.
      - v52 and v58 match only on `writer_checks`. v52 is about the toolchain host rule; v58 prices `environment_refusal`'s EPERM-only reading.
      - v110 covers the toolkit's own child launches. v111 covers the wrapper's interpreter.
      - None of them reaches the writer's shell.
  - **Where readings ran.** Readings ran in fresh `git clone --shared` clones under `…/c30-next-20261116/v113/`.
    - `clone` is at the reviewed commit and holds `fix.patch`; `headkit` is at the same commit, unpatched.
    - The four Codex probes used the scratch `CODEX_HOME` `probes/ch1`, which holds only a copy of `auth.json`, with cwd `probes/cwd`, `TMUX`/`TMUX_PANE` dropped and gpt-6-luna at low effort.
    - The run directories under `records.noindex/` were only read.
    - Every reading is in `test.log` beside this report.
- **Reviewer:** Claude (pragmatic-review skill)
- **Toolkit version:** 16.12.28

## Summary

**The cause.** Codex 0.172.0 runs every writer command in a login shell, `/bin/zsh -lc`. On this host, `/etc/zprofile` runs `path_helper` and `~/.zprofile` runs `brew shellenv`. Together they move an inherited PATH entry behind `/opt/homebrew/bin`. So the venv's `bin`, first in the PATH Codex was started with, ends up last, and `python3` is the Homebrew 3.14 base, without `markdown_it` or `coverage` (P1, C1). The host has no `~/.zshenv`, so `PYTHONPATH` plays no part here.

**The defect.** One delegated route uses two interpreters for one toolkit.
- The wrapper, the launcher's `wait`, the integrator's `collect` and commit, and the fix stage are all handed the recorded interpreter.
- The writer's check runner alone is told to start as a bare `python3`, from `render_brief`, and each check it runs looks up `python3` on that login PATH.
- Wave `c30-gu-w1` reached `markdown_it` no more than `c30-cl-w1` did. Its cards happened to need neither `markdown_it` nor `ruff`, and its writer pended the checks that did.

**The fix.** It drops the second lookup. The brief starts the runner on the recorded interpreter, and the runner puts that interpreter's directory first on each check's PATH. That is +6/−1 source lines over two files, plus tests (`fix.patch`). It works in a real Codex `workspace-write` login shell (C4), and it needs no Codex configuration, which every Codex-side option does (Q3). It is a card, not an inline repair.

## Findings

| ID | Area | Severity | Location | Price | Breaks if removed | Recorded justification | Proposed subtraction |
|----|------|----------|----------|-------|-------------------|------------------------|----------------------|
| CR-01 | 6 | ⚠️ med. | `tools/wave_driver.py` `render_brief`: the `## Test scope` runner command `shlex.join(["python3", str(toolkit / "tools" / "writer_checks.py"), "--ledger", …])`, and `tools/writer_checks.py` `run_check`'s `subprocess.run(list(command), …)`, which resolves a check's bare `python3` from the writer shell's PATH | **The cost is being paid now, on both Codex waves of this run.** **c30-cl-w1:** 10 of the writer's 11 non-zero commands failed on a missing module (W1). All four cards were declared `FAILED`, so no reader result came back from the writer. The fix stage was owed and spent 35 s and 10 tool calls on a re-run that found nothing to fix (W2). **c30-gu-w1:** the same `/opt/homebrew/opt/python@3.14/bin/python3.14` ran; 8 commands failed on a missing module. Six checks went to final integration because of the interpreter: `ruff` ×2, `mypy`, `coverage` and two `markdown_it` fixture families (its last.md `Pending integration checks`; a seventh, `shellcheck`, was absent from PATH). The cause is the shell, not the launcher: even with the venv `bin` first in Codex's own PATH, the writer's `python3` is Homebrew's (C1). | **Only which `python3` a runner-started check finds.** The runner's child PATH gains the recorded interpreter's directory first. For this toolkit that directory is the venv `bin`, so `python3`, `pip`, `ruff`, `mypy`, `coverage` and `markdown-it` resolve from it. A consumer check that relied on the login shell's `python3` or `ruff` would now get the toolkit's. That was not measured on any consumer. The toolchain host rule's `flutter`/`dart` run outside the runner, by v52, so they are unaffected. A Homebrew framework base interpreter's directory holds no `python3` (`ls /opt/homebrew/opt/python@3.14/bin/`), so for it nothing changes. The brief becomes interpreter-specific. `validate_writer_call` re-renders the brief and compares it byte for byte. A later `round_evidence.py declare` run under another interpreter path therefore refuses with `WRITER_TEST_SCOPE: brief differs …`. The prepare-time declare is still admitted, because it runs as prepare's own `sys.executable`. Six existing runner TestCases and the brief test pass with it (T1, 27 tests). | **None for the bare name.** `dd8f997d` wrote `"python3"` and states no reason. `writer_checks._now`'s comment, "this runs under whatever `python3` the writer's sandbox resolves, which the toolkit's own floor does not bind", is a compatibility note for the runner's own code, which stays true. It is not a measured failure that a bare name prevents. The same route already names the recorded interpreter everywhere else: `launcher_brief` for `launch`/`wait`, `stages` for `collect` and the fix stage's commit command, and `prepare_executor`: "The wrapper starts on this interpreter, never on whatever PATH finds." | **Collapse to the recorded interpreter.** `render_brief`'s `"python3",` becomes `sys.executable,` (+1/−1). This is prepare's own interpreter, the same value `prepare_executor` records as the wrapper's `interpreter`, and v111 CR-02's pre-exec import proves it loads `markdown_it` in the environment the writer inherits. `run_check` puts `os.path.dirname(sys.executable)` before the inherited PATH for each check (+5/−0). `tests/test_writer_checks.py` gains `RunnerInterpreterTests` (+31/−0). `tests/test_wave_driver.py`'s pinned runner list and regex follow the new command (+2/−6). **Inline fit: no.** There are two source files, and the `test_wave_driver.py` edit is not adds-only. `inline_repair_bound` refuses the whole patch, and it refuses the `writer_checks.py` half on its own at +5 (R-bound). Neither half moves the measured route alone (T3/T4, E0/E1). This is one card. |

## Expected effects

| Finding | Observable | Read how | Value at emission |
|---|---|---|---|
| `docs/audits/pragmatic-review-report-v113.md#CR-01` | whether a runner-started check's bare `python3` is the interpreter the runner was started on, with a different `python3` first on the inherited PATH, and whether the generated brief starts the runner on prepare's interpreter instead of a bare `python3` | From the repository root run `python3 -m unittest tests.test_writer_checks.RunnerInterpreterTests.test_a_checks_python3_is_the_runners_interpreter_not_the_login_paths tests.test_wave_driver.WriterTestScopeAdmissionTests.test_every_writer_is_handed_its_own_checks_ledger_and_pending_owner`. This is an exact structural reading: unittest's own result line over a tuple equality of the check's exit status and first output line, and a list equality of the brief's runner command | `FAILED (errors=1)` at `75353a53`, where the first test is absent (T0b). With the tests alone it is `FAILED (failures=2)`: `(0, 'login') != (0, 'runner')`, and the brief's `python3 …` runner (T2). With only one source half it is `FAILED (failures=1)` (T3, T4). With `fix.patch` it is `OK` (T1b). |

## Questions answered

1. **What the Codex child shell sees, and where it comes from.**
   - **The shell.** Every one of the 49 writer commands in `c30-cl-w1` and the 148 in `c30-gu-w1` is `/bin/zsh -lc …`: Codex's shell tool with a login shell. `shell_snapshot` is stable and on (H2). `~/.codex/config.toml` holds no `shell_environment_policy` and no `allow_login_shell` line (H1).
   - **The order.** A login zsh reads `/etc/zprofile` and then `~/.zprofile`. No `~/.zshenv` or `~/.zlogin` exists on this host (H1).
     - `path_helper` rebuilds PATH from `/etc/paths` and `/etc/paths.d`, then appends the inherited entries it has not already listed.
     - `brew shellenv zsh` then prepends `/opt/homebrew/bin:/opt/homebrew/sbin`, and the Codex installer line prepends `~/.local/bin`.
     - Started with `PATH=<venv>/bin:/opt/homebrew/bin:/usr/bin:/bin`, the login shell's PATH ends `…:/opt/homebrew/bin:/Users/botmateusz/.claude/skills-runtime/bin`, and `python3` is `/opt/homebrew/bin/python3` 3.14.10 without `markdown_it` (P1). A non-login `zsh -c` with the same PATH finds the venv `python3` (P1b).
   - **Inside Codex.** Probe C1 started `codex exec` with the venv `bin` first. The writer-shaped command printed a PATH that begins with Codex's own `codex-path`, then the login profile's toolchains (Flutter, Android, gcloud, `~/.local/bin`, Homebrew), and ends with the venv `bin`. Its `python3` is `/opt/homebrew/opt/python@3.14/bin/python3.14 3.14.10 False`. So the wrapper's environment does reach Codex, and the login shell then demotes it.
   - **`PYTHONPATH`.** `CLAUDE.md`'s "`~/.zshenv` resets `PYTHONPATH`" does not apply on mac-mini-bot, which has no `~/.zshenv`. The writer reported `PYTHONPATH` unset because the launcher's shell did not carry one; env.sh unsets it. PATH order alone decides here.
2. **What is supposed to hand the writer the qualified interpreter, and why it did not reach this one.**
   - **The launch spec.** `prepare_executor` records `"interpreter": sys.executable`. `workflow_codex.sh` `exec`s that interpreter for the wrapper, and `run` starts `codex exec` with the wrapper's inherited environment (`subprocess.run(spec["argv"], …)` with no `env`). Nothing puts the interpreter in Codex's environment or argv, and C1 shows that putting it first in PATH would not survive the login shell.
   - **The brief.** `codex-A.brief.txt` (104,399 B, byte-equal to `.generated.txt`) names no interpreter. Its runner command is `` `python3 …/tools/writer_checks.py --ledger …` ``, which `render_brief` hard-codes. The guide's readings are `python3 -c …`, and the brief tells the writer to copy them verbatim.
   - **The runner.** `run_check` runs the argv it is given with the inherited environment, so `python3` and `env … python3` resolve through the login PATH.
   - **The asymmetry.** The fix-stage brief that `stages` wrote, `codex-A.fix.md`, names `/Users/botmateusz/.claude/skills-runtime/bin/python3` for its commit command. The Claude fix stage then re-ran the readings under that interpreter, and all 16 passed.
3. **The smallest change, priced.** Q3a–Q3c leave the toolkit's brief and runner as they are. Q3d is CR-01.

   | Option | Size | Effect (measured) | What else it moves | Built and tested by a sandboxed writer? |
   |---|---|---|---|---|
   | (a) The wrapper prepends the interpreter's `bin` to the Codex child's PATH | about 1–2 lines in `run`'s exec call | **Does not work alone.** The login shell moves the entry to the end (C1, the same PATH shape) | nothing | Built yes. The effect needs a live, authenticated `codex exec`, which `network_access=false` denies. |
   | (b) (a) plus `-c allow_login_shell=false` in `executor_argv` | about 4 lines, which ruff splits | **Works:** `/bin/zsh -c`, the venv `python3`, `True` (C2) | Every delegated writer loses the login profile's PATH entries: Flutter at `~/.local/share/szallas-toolchains/flutter-3.44.6/bin`, Android, gcloud, `~/.local/bin`, `/usr/local/bin` and `/opt/homebrew/sbin` (C1 against C2). It changes the recorded argv, and `read_spec` compares `spec["argv"]` with a fresh `executor_argv`, so every retained spec prepared before it refuses in `wait`, `status`, `collect` and `rebind`. | The argv yes; the effect only with a live Codex start. |
   | (c) `-c shell_environment_policy.set.PATH=<interpreter bin>:<PATH>` in `executor_argv` | about 3 lines | **Works:** the set PATH survives the login shell, and `python3` is the venv's (C3) | The same profile entries are lost, because the set value replaces the login PATH. It writes the coordinator's whole PATH into the recorded argv and the dispatch evidence, and it has the same retained-spec refusal as (b). | The same as (b). |
   | (d) **CR-01:** the brief names prepare's interpreter for the runner, and the runner puts that interpreter's directory first for its checks | +6/−1 source lines, +33/−6 test lines | **Works without any Codex setting:** inside a real Codex `workspace-write` login shell, the IMPL-4 lead prints the guide's planning-base `41104 False`, while the shell's own `python3` stays Homebrew's (C4). Outside Codex, E0 fails with `No module named 'markdown_it'` and E1 prints `41104 False`. With the venv `bin` absent from the inherited PATH, `python3 -m ruff` still resolves (E2). | The runner's checks see the toolkit interpreter's directory first, including in a consumer repository. The brief is bound to prepare's interpreter path (CR-01 Breaks). It also reaches a Claude writer, whose brief carries the same runner command. | **Yes, fully.** T1–T4 run in-process with no Codex, no network and no host path. |
   | (e) A brief sentence: "run every `python3` as `<interpreter>`" | 1 line | Not measured. It conflicts with the instruction to copy each reading verbatim, and no reader enforces it | nothing | Only as text. |
4. **Was the `FAILED` verdict harmful downstream? Not to integration, and not to closure. It cost one stage, and it left wrong statuses in the record's sidecar.**
   - **Integration.** The integrator ran `collect` with exit 0 (`failed_cards` IMPL-1..IMPL-4). It committed all four cards anyway (`84a14a98`, `2c25b51e`, `0464da2e`, `e78c8ef0`), wrote four `no-test-owed` rows with Exit `n/a`, and returned `REMEASUREMENT=PASS`.
   - **The fix stage.** `delegated_routing`'s fix condition (`any(status == "FAILED" …)`) and the Workflow script's `executorRequiresFix` started the fix stage. It re-ran the 16 readings, found nothing to fix and made no commit.
   - **Nothing pended.** The writer recorded its import failures as ordinary `ran … exit 1` events, so `writer_checks.py pending` printed `none`. Final integration was handed no command to re-run, and only the `FAILED` route re-measured anything before close.
   - **What does not read verdicts.**
     - `close.json`, `collect.json`, `calls.json` and `terminal-records.json` hold no `FAILED` (W2).
     - The worker terminal receipts read `terminal_state: complete`.
     - `close-round`'s full gate exited 0 at `9d642912`.
     - Independent verification reads the guide and the implementation report, not the executor's status lines.
   - **What does read them.** `_bind_executor_record` wrote `card_statuses` = `FAILED` ×4 into `records/agent1-workstream-A.meta.json`. Only `_validate_retry_cards` and `tier_honouring`'s record reads use them. So a routing retry of any of the four cards would be admitted as a retry of a failed card, although the cards were delivered and passed every reading.
   - **The report.** The integrator's "Unresolved claims" carry the four `FAILED` verdicts, so the implementation report has to explain them.

## Readings

- **H1/H2:** No `~/.zshenv` and no `~/.zlogin`. `~/.zprofile` is `brew shellenv zsh` plus the Codex installer's `~/.local/bin`, and `/etc/zprofile` evaluates `path_helper -s`. `config.toml` has 0 `shell_environment_policy`/`allow_login_shell` lines. In `codex features list`, `shell_snapshot` is stable `true` and `login_shell_package_path` is experimental `false`.
- **P1:** `env -i … PATH=<venv>/bin:/opt/homebrew/bin:/usr/bin:/bin /bin/zsh -lc` gives a PATH that ends `…/opt/homebrew/bin:/Users/botmateusz/.claude/skills-runtime/bin`, `/opt/homebrew/bin/python3`, and `ModuleNotFoundError: No module named 'markdown_it'`. **P1b:** `zsh -c` with the same PATH gives `/Users/botmateusz/.claude/skills-runtime/bin/python3`.
- **C1:** `codex exec` with default settings and the venv first runs `/bin/zsh -lc …`. Its PATH ends `…:/Users/botmateusz/.claude/skills-runtime/bin`, and it prints `/opt/homebrew/opt/python@3.14/bin/python3.14 3.14.10 False`.
- **C2:** `-c allow_login_shell=false` runs `/bin/zsh -c …` with PATH `codex-path:<arg0>:/Users/botmateusz/.claude/skills-runtime/bin:/opt/homebrew/bin:/usr/bin:/bin`, and prints `/Users/botmateusz/.claude/skills-runtime/bin/python3 3.14.10 True`.
- **C3:** `-c shell_environment_policy.set.PATH="<venv>/bin:…"`, with a launch PATH that lacks the venv, runs `/bin/zsh -lc …` with PATH `codex-path:/Users/botmateusz/.claude/skills-runtime/bin:/opt/homebrew/bin:/usr/bin:/bin`, and prints `… True`.
- **C4:** a default `codex exec` runs the patched runner command from `clone`. It prints `41104 False` and `writer-check ran: family layout-readings, 1 of 1 run(s) exited 0`, and the shell's own `python3` is `/opt/homebrew/opt/python@3.14/bin/python3.14`.
- **E0:** at `headkit`, the brief's command shape under `zsh -lc` gives `ModuleNotFoundError: No module named 'markdown_it'` and `writer-check failed: family layout-readings exited 1`. **E1:** at `clone`, the patched shape gives `41104 False` and `ran … exited 0`. **E2:** with the patched runner and a launch PATH of `/usr/bin:/bin`, `python3 -m ruff --version` gives `ruff 0.16.2`.
- **W1:** `c30-cl-w1` ran 49 commands, 11 non-zero, 10 of them on a missing module. `c30-gu-w1` ran 148 commands, 20 non-zero, 8 of them on a missing module.
- **W2:** The fix stage ran from 00:31:16 to 00:31:51 (UTC) with 10 tool uses. `grep -c FAILED` over `close.json`, `collect.json`, `calls.json` and `terminal-records.json` gives 0 each. The record sidecar's `card_statuses` are `FAILED` ×4.
- **T0b:** at `headkit`, the Expected-effects command gives `FAILED (errors=1)`.
- **T1:** with `fix.patch`, `RunnerInterpreterTests`, the brief test and the `KnownRefusalTests`, `ProbeTests`, `DiscoveredRefusalTests`, `RuntimeRecordTests`, `CommandLineTests` and `LedgerSafetyTests` classes give `Ran 27 tests … OK`. **T1b:** the Expected-effects command gives `OK`.
- **T2:** with the tests alone, both tests FAIL: `(0, 'login') != (0, 'runner')`, and `['python3 /Users/…'] != ['/Users/botmateusz/.claude/skills-runtime/…']`.
- **T3:** with the tests and only the `writer_checks.py` half, the brief test FAILs. **T4:** with the tests and only the `wave_driver.py` half, the runner test FAILs.
- **T5:** `tests.test_lightweight_contract.ProseAssertionSubjectTests` with the new test gives `Ran 10 tests … OK`.
- **R-bound:** `inline_repair_bound` refuses the whole patch ("more than one file plus one added-only test file"), the `writer_checks.py` half ("by more than 3 added or removed lines") and the `wave_driver.py` half (its test edit is not adds-only).
- **R-lint:** `ruff format --check` and `ruff check` are clean on the four changed files, and `mypy tools/writer_checks.py` reports "Success".

## Open operator questions

1. **CR-01 is a card.** It cannot be split into two inline repairs, because neither half moves the route's reading on its own (T3/T4). It cannot land during this wave either: a `close-round` is running, and `references/inline-repair.md` Placement forbids a commit between a wave's prepare and its close. The next guide decides.
2. **Consumer scope.** The runner would put the toolkit interpreter's directory first for a consumer repository's checks as well. No consumer check here depends on another `python3` or `ruff`, but none was measured. Limiting it to the toolkit's own guides would need a target-repository predicate that the runner does not have today. That would be an addition, and this report does not propose it.

## Priced and kept

| Subject | Price | Why it stays | Evidence |
|---|---|---|---|
| `writer_checks.environment_refusal` reading only EPERM records, so a `ModuleNotFoundError` is a check failure, not a pending check | 0 lines changed | v58 priced and kept it. A missing module is a fault of the writer's environment that the integrator can see. With CR-01, the qualified interpreter's modules are found, so the case stops arising for the toolkit's own checks. | v58 Q3; W1 |
| The login shell in Codex's shell tool | 0 lines | It is what gives consumer writers their profile toolchains (C1). Turning it off (Q3 b) or replacing PATH (Q3 c) trades one interpreter for those toolchains. | C1–C3 |
| `prepare_executor`'s recorded `interpreter` and `workflow_codex.sh`'s `exec` of it | 2 lines | It is the survivor of CR-01's collapse. v111 CR-02's pre-exec import already proves it in the writer's environment. | v111; `codex-A.launch.json` |
| `_bind_executor_record`'s `card_statuses` and the fix stage on `FAILED` | 0 lines changed | The designed recovery for a real `FAILED`. Here it was set off by a false one; CR-01 removes the cause and leaves the route alone. | Q4 |

## Additive recommendations found and dropped

- **A `CLAUDE.md` gotcha that a Codex `zsh -lc` puts `/opt/homebrew/bin` before an inherited venv.** Dropped as additive. CR-01's test is the executable form.
- **Making `writer_checks.environment_refusal` pend a `ModuleNotFoundError`.** Dropped. It is a new refusal class, and v58 refused the analogous `JAVA_HOME` one.
- **The wrapper exporting `PLUMBRULE_PYTHON` to Codex, read by the runner, so the brief stays interpreter-free.** Dropped. It is a second carrier of the interpreter, and whether Codex's shell keeps the variable was not measured here.
- **A target-repository predicate that limits the runner's PATH change to toolkit guides.** Dropped as additive (Open operator question 2).

## Handoff
- Source: `operator request`
- Scope: `CR-01`
- State: `reviewed`
- Evidence: `75353a53e57248e86cb67abf9f8a5c0706dc877a`
- Next: `/impl-guide docs/audits/pragmatic-review-report-v113.md`
