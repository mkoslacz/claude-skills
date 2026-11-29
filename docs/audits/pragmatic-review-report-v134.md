# Pragmatic Review — v134

## Review moment
- **Date:** 2026-11-29 02:23:17
- **Branch:** claude/delivery-overhead-cuts-20261013
- **Commit:** a0b94403e0de03dd6f99e40e72a32eaed683e95b — release: 16.12.39 — a replan-chain terminal derives its early gaps, and refused runs leave no residue
- **Scope:** why the 16.12.39 protected terminal owner, launched as a sandboxed Claude CLI child, cannot run its own recorded `read_source_command` ("env: /Users/botmateusz/.claude/skills-runtime/bin/python3: Operation not permitted", exit 126), and the smallest central repair that keeps the sandbox and the operator's settings unchanged.
  - **Subject.** On 16.12.39 the consumer cycle's terminal passed the v132 gap derivation and reached the protected owner. The owner ran the recorded `read_source_command` for the Goal file and the ledger, and both returned exit 126 with the line above. `dangerouslyDisableSandbox` is off for that session, and the consumer will not change any sandbox or permission setting. The coordinator's quote was treated as data.
  - **Toolkit text read:**
    - `tools/terminal_owner.py`: `_read_source_tokens`, `_read_source_command`, `_read_source_grant`, `_read_source_commands`, `_claude_sandbox_settings`, `_claude_argv`, `_launch_claude`, the collect-time launch-coordinate check (`argv != _claude_argv(...)`), and the `_launch` lines that write `read_source_command`.
    - `tools/round_close.py` `_python` (it returns `sys.executable`), and `tools/context_packet.py` `read_source` and its CLI arm.
    - `tests/test_terminal_bootstrap_sandbox.py` (the shipped Seatbelt projection `_profile`), and the fake CLI `tests.test_terminal_owner.TerminalOwnerTests.claude_fixture`.
    - `references/inline-repair.md` and `references/untrusted-content.md`.
  - **History read:**
    - `git log -S'round_close._python(),' -- tools/terminal_owner.py` and `git log -S'Path(python).parent.parent'` both return only `13caa70f` (2026-10-12, the on-demand reads IMPL-1). Its message names the reads, not the interpreter or the grant shape.
    - v49–v133 were searched for `read_source_command`, `read-source`, `allowRead`, `_read_source_grant`, "Operation not permitted", `sandbox-exec` and "Seatbelt". The hits are v82 (a collect grammar, CR-01), and v52, v54 and v116 (Codex and tmux sockets). None measures the owner's interpreter or its read grant.
    - Terminal ledgers and closures: the hook-and-interpreter cycle (`docs/cycle-state/review-cycle-delivery-20261127-0340-ledger-20261127-0434.md`, O(3) `d3f95e52`) and the unattended-guardian cycle (`docs/cycle-state/review-cycle-direct-change-20261126-1835-ledger-20261126-2049.md`, O(6) `cffe7897`) both end at floor met. Their Terminator cells read `none`, and `review-cycle/SKILL.md` says "no terminal is owed" there, so neither ran a terminal owner. Since `4a80224b` (2026-10-13), toolkit cycles end without a terminal, and the 2026-10-12 cycle that introduced the read grant ended without a terminal attestation (D-06 of `docs/cycle-state/review-cycle-direct-change-20261009-1137-decisions-20261009-1138.md`).
  - **Where readings ran.**
    - A single `git clone --shared` checkout under `…/c30-next-20261116/v134/clone`, detached at the reviewed commit. Each state (pristine, test hunks alone, the patch) was set with `git checkout a0b94403 -- .` and `git apply`.
    - Every run sourced `env.sh`, unset `TMUX` and `TMUX_PANE`, set the private `PLUMBRULE_HOST_GATE_LOCK`, had a fresh `TMPDIR` under the session scratchpad, and had a tripwire `claude`/`codex` first on `PATH` (`run.sh`). The tripwire logged no call.
    - No real `claude` or `codex` process was started. The CLI's Seatbelt shape was read from the installed `claude.exe` 2.1.332 with `strings` (§1.3). Sandboxed starts ran under `/usr/bin/sandbox-exec`, using the profile the shipped `TerminalBootstrapSandboxTests._profile` projects from the toolkit's own `--settings`.
    - Fixtures are temporary repositories (`probes/probe_v134_interp.py`, `probes/probe_v134_fixture.py`), and the latter is the shipped fake-CLI launch of `TerminalOnDemandDispatchTests`.
    - No content read here addressed the reviewer.
- **Reviewer:** Claude (pragmatic-review skill)
- **Toolkit version:** 16.12.39

## Summary

**The read grant names the interpreter by the path the launcher was started as, and grants that path's grandparent. A venv's `bin/python3` is a link, so its real target lies outside every read the sandbox allows.**
- `_read_source_command` names `round_close._python()`, which is `sys.executable`. On this host that is `/Users/botmateusz/.claude/skills-runtime/bin/python3`. `_read_source_grant` then grants `Path(python).parent.parent`, which is `/Users/botmateusz/.claude/skills-runtime`.
- That name links through `python3.14` → `/opt/homebrew/opt/python@3.14/bin/python3.14` → `/opt/homebrew/Cellar/python@3.14/3.14.10/Frameworks/Python.framework/Versions/3.14/bin/python3.14`. The profile denies every read under `/` except `allowRead`, and no entry contains that target, so `execve` fails with EPERM.
- Projected onto Seatbelt, the toolkit's own settings reproduce the consumer's line byte for byte: "env: /Users/botmateusz/.claude/skills-runtime/bin/python3: Operation not permitted", exit 126 (§2 E1, §3 P0).
- The target and the toolkit grants are not the cause. With the interpreter named by its resolved path, the same projected profile runs the real `read-source` to a `full-read` (§3 P1).

**One finding, one root cause.**
- **CR-01 (⚠️ med.).** Name the interpreter by its resolved path. The grant then becomes that interpreter's own tree, which holds the executable, its framework library and its standard library. The read of the venv root goes, and the site-packages grant stays.
  - Size: `tools/terminal_owner.py` +3/−1 and `tests/test_terminal_owner_3.py` +74/−0, added only.
  - It fits the inline bound (`inline_repair_bound` returns `None`, §7) once it is admitted under G-64. Otherwise it takes P1 or the full route.

**The consumer has a route on 16.12.39 now** (Q5): start the terminal CLI on the resolved interpreter, with `PYTHONEXECUTABLE` naming that path and `PYTHONPATH` naming the venv's site-packages, in a fresh context. No sandbox or permission setting changes. The fake-CLI launch measured this (§3 R-b).

## Findings

| ID | Area | Severity | Location | Price | Breaks if removed | Recorded justification | Proposed subtraction |
|----|------|----------|----------|-------|-------------------|------------------------|----------------------|
| CR-01 | 6 | ⚠️ med. | `tools/terminal_owner.py` `_read_source_command`: `_read_source_tokens(round_close._python(), …)` (line 1161 at `a0b94403`), whose interpreter `_read_source_grant` turns into the read `str(Path(python).parent.parent)` (line 1193), which `_claude_sandbox_settings` adds to `allowRead` under `"denyRead": ["/"]` (lines 1307, 1331). Test home: `tests/test_terminal_owner_3.py` | **Paid by every Claude terminal owner whose launcher interpreter is a link that points outside its own grandparent.** That covers every venv on this host, and also Homebrew's own `python3`, which reports `sys.executable` as `/opt/homebrew/opt/python@3.14/bin/python3.14` (§1.2, §2 E6, §3 R-a). The owner is launched and paid for, and then it cannot read one bound original. On the consumer it refused, after both reads it tried exited 126. With the shipped fixture and the toolkit's own `--settings` projected onto Seatbelt (P0, §3), the recorded read exits `126` with "env: /Users/botmateusz/.claude/skills-runtime/bin/python3: Operation not permitted". The unsandboxed control exits `0` with `full-read`. No `allowRead` entry contains the realpath (`[]`). Adding only the realpath's tree does not help (E2, still 126). Keeping the linked name needs that tree **plus** every symlink on the way, 4 more literals (E3, exit 0) | **Nothing a reader relies on.** The grant is re-rendered from its own tokens at collect, so a context that 16.12.39 launched still validates and collects. That covers the consumer's refused run and `test_a_retained_complete_reads_claude_context_stays_valid`. The resolved interpreter gets its packages from the command's own `PYTHONPATH=<site>`, which stays granted, so the venv's `pyvenv.cfg` is no longer needed. The read of the venv root (`bin/`, `lib/`, `pyvenv.cfg`) goes. The read of the interpreter's framework tree (`Versions/3.14`: `bin/`, `Python`, `lib/python3.14`, `Resources/Python.app`) comes in. Targeted modules all OK on the patch (§5): `test_terminal_owner_3` 45, `test_terminal_owner` 47, `test_terminal_owner_2` 11, `test_terminal_abort_recovery` 13, `test_terminal_effect_gate` 14, `ProseAssertionSubjectTests` 10, and three `TerminalBootstrapSandboxTests` (the real-CLI start was excluded) | **For naming `sys.executable` unresolved, and granting its grandparent: none.** It came with `13caa70f`, whose message gives no reason for either. **For the deny-by-default read boundary: the operator's on-demand terminal decision** (D-05 answer, A). It is kept here: nothing is widened beyond the one interpreter's own tree | **Survivor: the read boundary and every other grant.** Name the interpreter as `str(Path(round_close._python()).resolve())`. `_read_source_grant` then grants the resolved interpreter's tree, and every lookup stays inside it. `fix-CR-01.patch` numstat: `3 1` `tools/terminal_owner.py`; `74 0` `tests/test_terminal_owner_3.py` (new `ReadSourceInterpreterTests`, plus one macOS-only test in `TerminalOnDemandDispatchTests`). **Inline fit: yes by the bound.** `inline_repair_bound` returns `None`: one code file within 3/3 that this row names, and one added-only test file. It needs a G-64 admission (`docs/audits/operator-decisions-20261023-1242-v9-native-close-repair-run.md#G-64`) as its subject. Otherwise it takes P1 (`--commit-index --targeted-gate`) or the full route |

## Expected effects

| Finding | Observable | Read how | Value at emission |
|---|---|---|---|
| `docs/audits/pragmatic-review-report-v134.md#CR-01` | whether the read-source grant names an interpreter that its own reads contain, and whether the fake-CLI launch's recorded read starts inside its own projected sandbox | From the repository root run `python3 -m unittest tests.test_terminal_owner_3.ReadSourceInterpreterTests tests.test_terminal_owner_3.TerminalOnDemandDispatchTests.test_the_recorded_read_source_starts_inside_its_projected_sandbox`. This is an exact structural reading: unittest's own result line over `assertEqual` on the named interpreter and the reads that contain its target, and on the sandboxed read's exit status, stderr and decision | `FAILED (errors=2)` at `a0b94403`, where both tests are absent (F0). With the test hunks alone it is `FAILED (failures=2)` (F2). The interpreter named is the venv link, and the reads holding its target are `[]`. The sandboxed read returns `(126, 'env: /Users/botmateusz/.claude/skills-runtime/bin/python3: Operation not permitted\n', [])`. With `fix-CR-01.patch` it is `OK` (F1). Off macOS the second test is skipped, and the first one still discriminates |

## Questions answered

1. **(a) Where the owner is launched, and what its read names.**
   - **The launch.** `terminal_owner._launch` (the `if claude:` block) writes `read_source_command = _read_source_command(metadata["protected_dispatch"], context)` into the envelope. `_launch_claude` then starts `claude --print … --restricted --tools Read,Glob,Grep,Bash --allowedTools Bash(<bootstrap>)… Bash(<read> --source <path>)… --settings <_claude_sandbox_settings(request)> --permission-mode dontAsk --setting-sources ""`.
   - **The read.** `_read_source_tokens` gives `/usr/bin/env PATH=<git dir> PYTHONPATH=<site> PYTHONDONTWRITEBYTECODE=1 GIT_CONFIG_NOSYSTEM=1 GIT_ATTR_NOSYSTEM=1 GIT_CONFIG_GLOBAL=/dev/null <python> <toolkit>/tools/context_packet.py read-source --context <ctx> --payload-binding <binding>`.
     - `<python>` is `round_close._python()`, which is `sys.executable` of the process that runs `round_close.py terminal`.
     - `<site>` is `markdown_it`'s parent directory.
   - **Which interpreter.** Under the host's `env.sh` it is `/Users/botmateusz/.claude/skills-runtime/bin/python3`, the venv link (§1.2). Its realpath is `/opt/homebrew/Cellar/python@3.14/3.14.10/Frameworks/Python.framework/Versions/3.14/bin/python3.14`.
   - **What the profile allows.**
     - `denyRead: ["/"]`, and `allowRead` holds the target root, `<toolkit>/references`, the private scratch, both Git administration directories, the system directories (`/bin`, `/usr/bin`, `/usr/lib`, `/usr/share`, `/System/Library`, `/Library/Perl`, `/Library/Developer/CommandLineTools`), the devices, and the grant's own reads.
     - The grant's own reads are `[<venv root>, <site>, <script>, <ctx>, <binding>]`.
     - The CLI's own Seatbelt profile allows `process-exec` and grants reads by path (§1.3). So `execve` succeeds only when its image is readable, and here the realpath is not.
   - **The toolkit and the target are readable.** The read touches only the root (through Git), `context_packet.py`, the context, the binding and `<site>`. With the interpreter fixed, the same projected profile returns `full-read` (§3 P1).
   - **Did an earlier terminal succeed with this profile here?** None is recorded in a committed ledger.
     - The hook-and-interpreter and unattended-guardian closures end at floor met, with Terminator `none`, so no owner ran.
     - v82 records one Claude terminal owner on 16.12.11 (2026-11-13) that returned a valid verdict after 25 tool calls. The committed report names neither its interpreter nor whether any read-source call ran.
     - The host's interpreter changed afterwards. The venv links and `/opt/homebrew/opt/python@3.14` are dated 2026-11-26, and `/usr/local/bin/python3`, which committed outcome reviews record through 2026-11-10, no longer exists. That is an inference from file dates; it was not measured.
     - **What differs is the interpreter path, not a consumer root outside the toolkit.** The fixture root is a temporary repository outside the toolkit, and it reads fine (P1).
2. **(b) Static reproduction** (`test.log` §2–§3).
   - **E-series** (the toolkit's own grant and settings; only the named interpreter is started, with `-c`):

     | Run | Interpreter named | Reads containing its target | Sandboxed start |
     |---|---|---|---|
     | E1 | venv link (this host's `sys.executable`) | none | exit 126, the consumer's line |
     | E6 | `/opt/homebrew/opt/python@3.14/bin/python3.14` (Homebrew `python3`'s `sys.executable`) | none | exit 126 |
     | E2 | venv link, plus the realpath's tree | the tree | exit 126 (the links on the way are unreadable) |
     | E3 | venv link, plus the tree and 4 symlink literals | the tree | exit 0 |
     | E5 | the realpath (CR-01) | `…/Versions/3.14` | exit 0 |

     Every unsandboxed control exits 0.
   - **R-series** (the fake-CLI launch's own `read_source_command` and `--settings`, read inside the launch before collect):
     - **P0:** the sandboxed read exits `126` with "env: /Users/botmateusz/.claude/skills-runtime/bin/python3: Operation not permitted". Unsandboxed, it is exit `0` with `full-read`.
     - **R-a** (the pre-venv `/opt/homebrew/bin/python3` with `PYTHONPATH`): exit `126` with "env: /opt/homebrew/opt/python@3.14/bin/python3.14: Operation not permitted".
     - **R-b:** see Q5.
     - **P1:** exit `0` with `full-read`.
   - **The projection's limit.** `_profile` mirrors the CLI's file-read shape: `(deny default)`, `(allow process-exec)`, `(allow file-read* (literal "/"))` and `(allow file-read-metadata (vnode-type DIRECTORY))`, which are all present in `claude.exe` 2.1.332 (§1.3). It is still not the CLI's own rendering. If the real CLI canonicalized `allowRead` symlinks, E6 and R-a could pass there. E1 cannot, because the venv root is a real directory, and E5/P1 pass under either reading.
3. **(c) The smallest central repair.**

   | Option | Price | Keeps / breaks | Verdict |
   |---|---|---|---|
   | D0: do nothing | 0 lines; every Claude owner on a venv or Homebrew interpreter is paid for and then refuses (v82 measured one Opus owner run at 200 s and $2.25); the consumer must use the R-b environment for every terminal | keeps everything | refused |
   | A1: admit the realpath's tree in the profile, and keep the linked name | about +2 lines in `_read_source_grant` | still exit 126 (E2) | rejected |
   | A2: admit the tree plus every symlink on the way | a symlink walker of about 15 lines, run on the host at launch **and** at collect | exit 0 (E3). Collect re-renders `_claude_argv` from the host, so a `brew upgrade` between launch and collect would refuse with "altered Claude native launch coordinates"; grants 4 extra literals | rejected: larger and host-dependent at collect |
   | B0: an interpreter the profile already admits (`/Library/Developer/CommandLineTools/usr/bin/python3`) | 1 line | Python 3.9.6, while `requires-python` is `>=3.12`; `context_packet.py --help` fails with `TypeError: dataclass() got an unexpected keyword argument 'slots'` (§1.4) | rejected |
   | **B1 = CR-01**: name the resolved interpreter | `+3 −1` (one statement plus a two-line comment) | grant = that interpreter's own tree; retained contexts still collect; nothing widened | proposed |
   | C: a sandbox exclusion or `dangerouslyDisableSandbox` | settings | the brief forbids it, and `_validate_bootstrap` refuses `dangerouslyDisableSandbox` on a read | out of scope |

   **Not covered by B1:** a venv made with `--copies` has a real `bin/python3` whose standard library sits in the base prefix. B1 does not change that case, and it was not measured (no such venv exists on this host).
4. **(d) The pins** (`fix-CR-01.patch`, both new, in one added-only test file).
   - `tests.test_terminal_owner_3.ReadSourceInterpreterTests.test_a_linked_interpreter_is_named_by_its_resolved_path`. It is portable. A synthetic `venv/bin/python3` links to `base/bin/python3.99`, with `round_close._python` patched to the link. The test asserts that the command names the target and that exactly one grant read (`base`) contains it.
   - `tests.test_terminal_owner_3.TerminalOnDemandDispatchTests.test_the_recorded_read_source_starts_inside_its_projected_sandbox`. It is macOS-only and uses the fake CLI. Inside the launch, it runs the recorded read under `sandbox-exec` with the launch's own `--settings`, projected by `TerminalBootstrapSandboxTests._profile`, and asserts `(0, "", ["full-read"])`. The fake CLI runs its reads unsandboxed, which is why the boundary was never exercised. It discriminates wherever the test interpreter is such a link, as under `env.sh`.
   - **The revert probe:** F2 reddens both tests (§4).
5. **(e) The consumer's route.** Every command runs in the consumer's linked worktree, with `<tk>` the resolved toolkit. A launched context refuses a second launch ("context already launched; use terminal --collect"), so each route needs a **fresh** context, built as the refused one was, with new `calls`, `record` and output paths.
   - **On 16.12.39, now, with no settings change** (R-b, measured on the fixture only):
     ```text
     P=/opt/homebrew/Cellar/python@3.14/3.14.10/Frameworks/Python.framework/Versions/3.14/bin/python3.14
     env PYTHONEXECUTABLE=$P PYTHONPATH=/Users/botmateusz/.claude/skills-runtime/lib/python3.14/site-packages \
       $P <tk>/tools/round_close.py terminal --context <fresh ctx> --timeout 60
     ```
     Then run the same prefix with `--collect`.
     - `PYTHONEXECUTABLE` is needed. Started bare, the framework interpreter reports `sys.executable` as `/opt/homebrew/opt/python@3.14/bin/python3.14` (§1.2), and that name fails the same way (E6).
     - Python children of the terminal inherit both variables. They lose the venv but keep its packages through `PYTHONPATH`. Only the read-source start was measured under this environment, not the rest of the terminal path.
   - **After CR-01:** `python3 <tk>/tools/round_close.py terminal --context <fresh ctx> --timeout 60`, then `--collect`, from the ordinary `env.sh` shell (P1).
   - **Not determined:** whether the real CLI 2.1.332 adds a credential deny under `~/.claude` that also covers `<venv>/lib/python3.14/site-packages`. The site-packages grant is unchanged by CR-01, and the consumer's failure is the `execve`, not an import. If the first read after the fix instead fails with `No module named 'markdown_it'`, that is this case.

## Readings

- **Static:** `test.log` §1.
- **Probes:** E-series §2, R-series §3.
- **F0/F2/F1:** §4; see `## Expected effects`.
- **Targeted tests** (§5, on the patch; one process and a fresh `TMPDIR` per selection):
  - `tests.test_terminal_owner_3` 45, `tests.test_terminal_owner` 47 and `tests.test_terminal_owner_2` 11;
  - `tests.test_terminal_abort_recovery` 13 and `tests.test_terminal_effect_gate` 14;
  - `tests.test_lightweight_contract.ProseAssertionSubjectTests` 10;
  - three `tests.test_terminal_bootstrap_sandbox.TerminalBootstrapSandboxTests`, excluding `test_native_cli_reaches_empty_input_refusal_without_a_model_task`, which starts the real CLI.
  - All OK.
- **Lint** (§6, on the patch): `ruff format --check .` ("332 files already formatted"), `ruff check .` ("All checks passed!") and `python3 -m mypy` ("Success: no issues found in 55 source files"). All exit 0.
- **Inline bound:** §7.
- **Patch:** §8. It applies to `a0b94403` (`git apply --check`), and its SHA-256 is recorded there.

## What was not done

- **No real `claude` or `codex` process was started**, and no consumer file was read. The CLI's profile was read statically and projected through the shipped helper, so whether the real CLI canonicalizes `allowRead` symlinks is inferred (Q2), not measured.
- **The consumer's own refused context** was not read, so the exact interpreter it recorded is taken from the owner's quoted line.
- **The whole terminal path under the R-b environment** (gates, ledger commit) was not run, only the read-source start inside the fixture launch.
- **A `--copies` venv** was not measured (Q3).
- **The whole-tree runner** (brief) and the real-CLI test `test_native_cli_reaches_empty_input_refusal_without_a_model_task` were not run.

## Open operator questions

1. **Should CR-01 ship as a 16.12.39 hotfix through the inline route under a G-64 admission (it meets the bound), through P1, or through the full route?**
2. **Should the consumer use the R-b environment now, or wait for CR-01?** R-b's read-source start is measured on the fixture only.

## Priced and kept

| Subject | Price | Why it stays | Evidence |
|---|---|---|---|
| `"denyRead": ["/"]` with an explicit `allowRead` | every read outside the list is denied, the interpreter's included | the operator's on-demand terminal decision keeps the owner read-only and fenced, and CR-01 needs no exception to it | D-05 answer (A), `13caa70f` |
| The grant's `PYTHONPATH=<site>` read | one directory | it carries `markdown_it` to the resolved interpreter | §3 P1 |
| Re-rendering the grant from its own tokens at collect | one `shlex` round-trip | it refuses an edited grant, and it is why a 16.12.39 context still collects after CR-01 | `_read_source_grant` docstring |
| `_validate_bootstrap`'s refusal of `dangerouslyDisableSandbox` | one flag check | it is the reason no sandbox bypass exists as a route | `test_a_read_source_naming_another_context_binding_or_source_is_refused` |

## Additive recommendations found and dropped

- **A2's symlink walker.** It adds host-dependent grants to fix what one resolved name removes.
- **Running the fake CLI's reads under the projected profile in every fixture test.** That would add sandboxing to every launch test. The one macOS pin above covers the boundary.

## Handoff
- Source: `operator request`
- Scope: `CR-01`
- State: `reviewed`
- Evidence: `a0b94403e0de03dd6f99e40e72a32eaed683e95b`
- Next: `/impl-guide docs/audits/pragmatic-review-report-v134.md`
