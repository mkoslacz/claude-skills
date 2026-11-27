# Code Review — Partial Audit v16 (areas 6, 8): Git reads in `round_close` and its readers

## Audit Metadata
- **Date:** 2026-11-27 19:17:16
- **Branch:** claude/delivery-overhead-cuts-20261013 (read in `git clone --shared` checkouts detached at the same commit)
- **Commit:** da5538bdc37c3e242c58e1bc4ec8218a57657eba — chore(context): re-record the context figures the history-free test wording moved, pass 2
- **Reviewer:** Claude (extended-code-review skill)
- **Toolkit version:** 16.12.30
- **Partial review (areas: 6, 8).** Area 8 only where it bears on repeated subprocess work. Subject: `tools/round_close.py` and the modules its outcome, resume, terminal and observe paths call for Git: `tools/worker_terminal_record.py`, `tools/outcome_measurement_recovery.py`, `tools/protected_runtime_record.py`, `tools/context_packet.py`, `tools/terminal_owner.py`, and the `references/finding_guard.py` child that `round_close.open_refs` starts.
- **Cost vector:** one attempt, measured locally; tokens and spend `unavailable` (the runtime reported none). Wall clock 18:08–19:50, one session, no sub-agent launches, no handoffs, no retries. Prompt/context bytes `unavailable`.

## Measurement boundary
- **Operator request.** Mateusz, 2026-11-27: decision "D2-A" — review and fix how production `round_close` reads Git, because it is the long pole of the full gate and real review cycles pay the same cost. Release waits for this fix ("D1-B").
- **Host.** mac-mini-bot, Apple M5 Pro, 18 physical cores, macOS 27.2, `git` 2.54.0 (Apple Git-157), `python3` 3.14.10. Other sessions ran on the host throughout; the one-minute load was 1.3–38.
- **Trees.** Seven `git clone --shared` checkouts of this repository, all detached at `da5538bd`, under the evidence directory `rcgit/`: `base` (unmodified except for this staged report), `c01`–`c04` (one patch each) and `alt` (all four). Nothing was written in the source checkout, committed or pushed.
- **Environment.** Every Python run sourced the evidence `env.sh`, unset `TMUX`/`TMUX_PANE`, used a private `PLUMBRULE_HOST_GATE_LOCK` and a fresh `TMPDIR`. The full gate used a private timing-log copy seeded from the host's last 300 records, so nothing under `~/.local/state` was written.
- **Readers**, all out-of-tree in `rcgit/work/`:
  - `probe.py`: per test, wall clock; per `subprocess.Popen`, the argv shape, the exact argv+cwd for repeat detection, the three innermost and the outermost `tools/`/`references/` frames, and the time from construction to reap.
  - `cProfile` of the slowest test of each module, through the same harness.
  - `tools/git_spawn_census.py --module X --max-processes 1000000 --json` for the in-process `git_processes`. It ran with a counting `git` first on `PATH` (a `plumbrule-suite-git-count/` directory holding only a `git` symlink, so `tests/__init__.py` yields to it), which gave an any-depth count that also reaches the `finding_guard` children.
  - `pair.sh`: each patched tree and `base` started at the same second, the four modules in both trees at once, 8 processes.
  - `shadow.py`: CR-01's proof check, described under area 6.
  - `cr02_diff.py`, `cr03_case.py`, `cr04_case.py`: differential behaviour checks against `base`.
- **Not measured.** Patched-line coverage beyond the gate's five floors; no mutation run.

## Summary

The four slowest modules of the full gate at `da5538bd` spend most of their wall clock waiting on `git`, because production code asks Git the same questions over and over, one process per question. In the attribution run the four modules started 79,897 `git` processes in-process. Only 1,940 came from test setup; 77,957 came from production call sites. Inside one test, 93% of argv+cwd pairs were exact repeats: 19,558 of 21,045 in `tests.test_round_close_outcome_recovery_2`.

The repeats have one main cause. `round_close.resume_machine` is the hub every terminal, outcome-recovery and resume consumer goes through, and it replays committed history with no read scope. Each call re-reads the same full-SHA blobs, `log --follow` histories, `show --name-status` diffs, `merge-base` answers and dispatch-source blobs 4–8 times (CR-01). Three smaller sites each pay extra processes for one answer:
- `round_close._committed_text` pays three processes per artifact where two give the same answer (CR-02);
- `context_packet._blob_at` pays three where one does (CR-03);
- `outcome_measurement_recovery._physical` lists each candidate path of a source with its own `ls-tree` (CR-04).

All four repairs keep behaviour byte-identical:
- Every refusal is still produced by the original read sequence.
- No memo caches HEAD, the index, the worktree or a ref.
- The one memo (CR-01) lives only inside a read-only operation and keys only on full object IDs.
- A shadow run of the whole suite re-read every memo hit and compared it: 42,477 hits over 5,995 tests, 0 mismatches, 0 Git writes inside an open scope.

With all four applied, the four slowest modules fell by 13–28% in wall clock against `base` started at the same moment: 136.1 → 103.2 s, 125.9 → 109.3 s, 120.0 → 86.1 s and 119.4 → 85.6 s. Their in-process `git` processes fell by 26–38%. The full gate with all four patches applied was run twice. The first run, at one-minute load up to 38, failed one test: `tests.test_round_evidence` `test_an_unadmitted_recovery_refuses_outside_its_decision_range_scope_and_role`. That test passed 3 of 3 runs alone and 3 of 3 runs of its whole module, in both `alt` and `base`, and it passed in the shadow run. The second run, at load 10–33, was green: `Ran 5995 tests in 229.6s across 122 modules (0 failed)`, with all five coverage floors met. The gate's wall clock did not fall against the 224.0 s baseline: that baseline is a different moment, the gate is CPU-bound, and other modules now set the long pole.

What remains is mostly HEAD and worktree questions, which no rule here lets a memo answer, and the `finding_guard` child that each `open_refs` call starts. Both are recorded under Technical Debt with the reason they are not repaired. Maturity: **production**.

## Findings (sorted by severity)

| ID | Area | Severity | Location | Problem | Recommendation |
|----|------|----------|----------|---------|----------------|
| CR-01 | 6, 8 | ⚠️ med. | `tools/round_close.py` `resume_machine` and its full-SHA readers `_committed_blob`, `_history`, `_first_write`, `_head_texts`, `_is_ancestor`; `tools/protected_runtime_record.py` `_dispatch_binding_errors`; `tools/worker_terminal_record.py` `_READ_MEMO` | **One read-only replay asks Git the same immutable questions 4–8 times.** `resume_machine` runs 14 times in `tests.test_round_close_outcome_recovery_2.…test_terminal_requires_fresh_independent_goal_assessment` and takes 44.2 of its 59.3 s (cProfile). Across the four slowest modules its readers made these calls (distinct argv+cwd per enclosing operation in brackets): `show <sha>:<path>` 13,167 (8,094 from `_committed_text`, 4,450 from `_row_commit`, 623 from `_blob_at`; 1,817 + 542 + 290); `_history`'s `log --follow -M100% … <sha> -- <path>` 4,232 (839); `_first_write`'s `show --name-status -M <sha>` 4,112 (670); `_dispatch_binding_errors`' `show <base>:<path>` 4,797 (1,479), plus its `committed_artifact_path` `cat-file -e` probes; `_head_texts`' `ls-tree` and `cat-file --batch` at a resolved HEAD SHA 3,074 (390); `_is_ancestor` 1,556 (588). Every revision in those argvs is a full 40-hex SHA, so every answer is fixed by immutable objects. The existing scoped memo `worker_terminal_record._READ_MEMO` is open only inside `outcome_measurement_recovery.validate_report`, and none of these readers consults it. | **Open the existing memo over each read-only replay and route the full-SHA reads through it** (`fix-CR-01.patch`). `worker_terminal_record` gains `read_scope()` and `scoped_read(key, read, keep)`. A nested scope reuses the outer memo, and the outermost one closes it, on an exception too. `scoped_read` stores only an answer `keep` accepts and never a read that raised, so a refusal is re-read and refuses in the same words. `@read_scope()` decorates `round_close.resume_machine` and `outcome_measurement_recovery._source_subject`. The six round_close sites and `_dispatch_binding_errors` take `scoped_read` only when `FULL_SHA` matches every revision; with any other argument they run exactly as before. **Why an answer cannot change inside a scope:** a scope is opened only by an operation that writes nothing to Git, so no object a read found can be pruned inside it and no auto-gc can start from it. Checked by grep: no `add`, `commit`, `update-ref`, `gc`, `reset` or `hash-object -w` in `outcome_measurement_recovery`, `protected_runtime_record`, `context_packet`, `worker_terminal_record` or `observation_correction`, and none on `resume_machine`'s AST call graph in `round_close`. Checked at runtime: 0 Git writes with a scope open over 5,995 tests. **Why the memo is never shared across operations:** `tests/test_terminal_owner.py` `test_a_committed_ledger_still_projects_after_its_writer_is_pruned` runs `gc --prune=now` between two consumers in one process. A process-wide memo would serve the absent-object path that test exists for from memory, so it was rejected. **Measured** against `base` started at the same moment, wall clock: rcor_2 144.98 → 126.70 s, terminal_owner 132.99 → 130.37 s, rcor 127.35 → 103.64 s, omr 126.83 → 103.54 s. `git_processes`: 21,045 → 16,107, 16,072 → 14,876, 20,409 → 15,091, 21,876 → 16,467 (3, 47, 5 and 12 tests in both trees). Size: 129 added and 26 removed lines in 4 files. |
| CR-02 | 6, 8 | 💡 low | `tools/round_close.py` `_committed_text` | **Every committed-artifact read starts two processes to learn HEAD and the path's status.** `_committed_text` runs `rev-parse HEAD`, then `show HEAD:<path>`, then `status --porcelain -- <path>`. Across the four modules that was 8,094 calls and 24,282 processes, the largest single site. HEAD and the worktree may change during the process, so neither read may be cached. | **Read both from one `git status --porcelain=v2 --branch --no-ahead-behind -- <path>`** (`fix-CR-02.patch`, new `_head_and_status`). Its `# branch.oid` header names HEAD's commit, and its non-`#` lines are the changed-path entries v1 prints. When status fails, or the oid is not a 40- or 64-hex SHA (an unborn branch prints `(initial)`), the original three reads run unchanged, so every refusal and its message are theirs. `cr02_diff.py` compared both forms over 52 cases: 17 repository states × 3 paths, plus an unborn branch. All 52 were equal. The states: clean, modified, staged, staged-then-reverted, deleted, `rm --cached`, renamed into place, untracked other, `status.showUntrackedFiles=no`, intent-to-add, detached, upstream set, ignored-but-tracked, mode change, merge conflict, `status.showStash`, SHA-256 object format. **Measured** against `base` started at the same moment, wall clock: rcor_2 157.62 → 153.98 s, terminal_owner 145.45 → 141.60 s, rcor 140.32 → 134.98 s, omr 139.73 → 134.93 s. `git_processes`: 21,045 → 18,982, 16,072 → 14,178, 20,409 → 18,338, 21,876 → 19,810. Size: 41 added and 3 removed lines, one file. |
| CR-03 | 6, 8 | 💡 low | `tools/context_packet.py` `_blob_at` (with `committed_artifact_path`) | **One committed blob costs three processes.** For a `docs/audits/` or `docs/impl-guides/` path, `_blob_at` runs three reads in the same sanitized environment: `cat-file -e <c>:<path>` (in `committed_artifact_path`), then `cat-file -t`, then `cat-file -p`. In the four modules that was 2,904 `-t`/`-p` calls plus their `-e` probes. Every protected launch reaches it through `protected_payload`. | **Serve an exact-path blob with one `cat-file --batch`** (`fix-CR-03.patch`, new `_exact_blob`). `_git` gains an optional `stdin`; with `None` the call is unchanged. When the batch header is exactly `<oid> blob <size>`, those bytes are what the three reads return. Anything else returns `None` and the original three reads run: a missing object, another type, a short read, or a path whose newline makes two requests. No memo is involved. `cr03_case.py` compared `base` and the patch over 55 cases, refusals included: all 55 equal. The cases are 11 paths × 5 revisions. Paths: blob, `docs/plumbrule/` fallback, space, empty, trailing newlines, binary, symlink, directory, missing, newline injection. Revisions: full SHA, tree SHA, `HEAD`, zero SHA, invalid name. **Measured** against `base` started at the same moment, wall clock: terminal_owner 132.05 → 127.75 s, rcor_2 144.58 → 142.62 s, the other two within 0.4 s. `git_processes`: terminal_owner 16,072 → 15,025, rcor_2 21,045 → 20,283. Size: 27 added and 1 removed line, one file. |
| CR-04 | 6, 8 | 💡 low | `tools/outcome_measurement_recovery.py` `_physical` | **Each recovery source lists its 2–3 candidate paths with one `ls-tree` each.** This bites in a cold process, which means every `finding_guard open` child and each new fixture repository. In one 1.37 s child, `_physical` paid 83 `ls-tree` calls for 42 sources (GIT_TRACE). In-process across the four modules: 1,687 calls, 1,450 of them distinct. | **List every candidate with one `ls-tree -z <commit> -- <candidates…>`** (`fix-CR-04.patch`). Entries are matched by exact name, in the same set order as before. If the listing names a path that was not asked for (a Unicode normalisation, for example), each candidate falls back to its own listing. A failing listing refuses with the same message, because `ls-tree` resolves the revision before the pathspecs. `cr04_case.py` compared `base` and the patch over 39 cases × 3 hash seeds: all 39 equal under every seed. The cases are 13 paths × 3 revisions. Paths: canonical, `docs/plumbrule/` only, both (ambiguous), directory, symlink, missing, NFC and NFD Unicode, glob characters, `:(glob)` magic. Revisions: full SHA, zero SHA, `HEAD`. **Measured** against `base` started at the same moment, wall clock: all four modules within ±1.3 s, which is noise. Any-depth `git`: rcor_2 25,097 → 24,394, rcor 21,817 → 21,430, omr 21,877 → 21,514. `git_processes`: rcor 20,409 → 20,233. Size: 17 added and 2 removed lines, one file. |

## Expected effects

| Finding | Observable | Read how | Value at emission |
|---|---|---|---|
| `docs/audits/code-review-report-v16.md#CR-01` | `git` processes `tests.test_round_close_outcome_recovery_2` spawns, as the repository's census counts them | `python3 tools/git_spawn_census.py --module tests.test_round_close_outcome_recovery_2 --max-processes 1000000 --json`, field `git_processes` | 21045 at `da5538bd`; 16107 with `fix-CR-01.patch` alone; 13176 with all four patches (3 tests each) |
| `docs/audits/code-review-report-v16.md#CR-02` | `git` processes `tests.test_round_close_outcome_recovery` spawns, as the repository's census counts them | `python3 tools/git_spawn_census.py --module tests.test_round_close_outcome_recovery --max-processes 1000000 --json`, field `git_processes` | 20409 at `da5538bd`; 18338 with `fix-CR-02.patch` alone; 12434 with all four patches (5 tests each) |
| `docs/audits/code-review-report-v16.md#CR-03` | `git` processes `tests.test_terminal_owner` spawns, as the repository's census counts them | `python3 tools/git_spawn_census.py --module tests.test_terminal_owner --max-processes 1000000 --json`, field `git_processes` of the census record, the last stdout line (the module's fixtures print JSON lines before it) | 16072 at `da5538bd`; 15025 with `fix-CR-03.patch` alone; 11935 with all four patches (47 tests each) |
| `docs/audits/code-review-report-v16.md#CR-04` | `ls-tree` processes one `outcome_measurement_recovery._physical` call spawns for a source whose canonical path is under `docs/audits/` | `python3 -c "import subprocess,sys,tempfile;from pathlib import Path;sys.path.insert(0,'.');from unittest import mock;from tools import outcome_measurement_recovery as m;d=Path(tempfile.mkdtemp());g=lambda *a: subprocess.run(['git','-C',str(d),*a],check=True,capture_output=True,text=True).stdout.strip();g('init','-q');(d/'docs/audits').mkdir(parents=True);(d/'docs/audits/a.md').write_text('x');g('add','-A');g('-c','user.name=a','-c','user.email=a@b','commit','-qm','c');c=g('rev-parse','HEAD');run=subprocess.run;n=[0];f=lambda a,*p,**k: (n.__setitem__(0,n[0]+(a[3:4]==['ls-tree'])),run(a,*p,**k))[1];mock.patch.object(m.round_close.subprocess,'run',f).start();m._physical(d,c,'docs/audits/a.md');print(n[0])"` from the repository root | 2 at `da5538bd`; 1 with `fix-CR-04.patch` alone and with all four patches |

The three census rows run the named suite and read one structured field. The CR-04 row counts calls at one named seam by exact equality of the argv's subcommand position (`a[3:4]==['ls-tree']`), not by a substring of text. All four are exact structural readings, so none declares a proxy. Each was executed verbatim at emission in the unpatched tree, the single-patch tree and the all-patches tree, and returned the values above, so each discriminates in both directions.

## Details per Area

### 6. Performance — ⚠️

**Where the time goes before any patch.** Attribution run (`probe.py`) on `base`, load 5–8:

| Module | Wall (s) | Tests | `git` in-process, production / setup | Child wall of that `git` (s) | `python3` children (`finding_guard open`, staged gate) | Slowest test |
|---|---|---|---|---|---|---|
| `tests.test_round_close_outcome_recovery_2` | 145.0 | 3 | 20,853 / 192 | 98.5 | 40, 30.3 s | `test_terminal_requires_fresh_independent_goal_assessment` 56.6 s, 7,871 spawns |
| `tests.test_terminal_owner` | 131.1 | 47 | 15,167 / 905 | 68.6 | 209, 39.6 s (169 `finding_guard open`, 21 staged-gate dispatches) | `test_real_staged_role_gate_checks_the_external_terminal_ledger` 19.7 s, 572 spawns, most of it the real staged-gate child |
| `tests.test_round_close_outcome_recovery` | 124.2 | 5 | 20,126 / 283 | 95.5 | 41, 12.8 s | `test_off_target_keeps_same_effect_and_cannot_be_omitted` 28.1 s, 4,323 spawns |
| `tests.test_outcome_measurement_recovery` | 122.8 | 12 | 21,316 / 560 | 100.0 | 42, 4.3 s | `test_a_published_recovery_needs_neither_rollout_reader_nor_retained_toolkit` 22.7 s, 3,688 spawns |

"Setup" is a `git` spawn with no `tools/` or `references/` frame on its stack: the fixtures' own `init`, `add`, `commit` and `config`. A fixture step that calls a production route (`prepare`, `publish`, `collect`) counts as production, because production code is what runs. Setup is 1–6% of the spawns, so the cost is production's.

**The repeated questions, by production call site**, four modules together, `base`:

| Production site (innermost frames) | argv shape | Calls | Distinct per test | Distinct per enclosing operation | Child wall (s) | Answer depends on | Finding |
|---|---|---|---|---|---|---|---|
| `round_close._committed_text` → `_read_git` | `rev-parse HEAD` | 8,094 | 57 | 130 | 25.9 | HEAD, which moves | CR-02 |
| `round_close._committed_text` → `_committed_blob` | `show <sha>:<path>` | 8,094 | 1,026 | 1,817 | 30.8 | a full SHA | CR-01 |
| `round_close._committed_text` → `_read_git` | `status --porcelain -- <path>` | 8,094 | 717 | 1,817 | 34.7 | the worktree, which moves | CR-02 |
| `context_packet.committed_artifact_path` → `_git` | `cat-file -e <sha>:<path>` | 5,692 | 583 | 1,396 | 29.6 | a full SHA | CR-01 (inside a scope), CR-03 |
| `protected_runtime_record._dispatch_binding_errors` | `show <base>:<path>` | 4,797 | 525 | 1,479 | 18.4 | a full SHA | CR-01 |
| `round_close._row_commit` → `_committed_blob` | `show <sha>:ledger.md` | 4,450 | 189 | 542 | 16.5 | a full SHA | CR-01 |
| `round_close._history` → `_read_git` | `log --follow -M100% --diff-merges=first-parent --format=%x00%H --name-only <sha> -- <path>` | 4,232 | 557 | 839 | 23.4 | a full SHA (a full-history walk) | CR-01 |
| `round_close._first_write` → `_read_git` | `show --format= --name-status -M --diff-merges=first-parent <sha>` | 4,112 | 255 | 670 | 16.4 | a full SHA | CR-01 |
| `context_packet._blob_at` → `_git` | `cat-file -t`, then `cat-file -p` `<c>:<path>` | 2,904 | 1,170 | 1,170 | 14.9 | one blob, three processes | CR-03 |
| `round_close.git` (resume, history order) | `rev-parse HEAD` | 2,196 | 86 | 205 | 10.3 | HEAD, which moves | not repaired |
| `round_close._head_texts` | `rev-parse --verify -q HEAD^{commit}` | 1,925 | 162 | 260 | 7.9 | HEAD, which moves | not repaired |
| `round_close._head_texts` | `ls-tree -r -z --name-only <sha> -- <dirs>`, then `cat-file --batch` | 1,635 + 1,439 | — | 258 + 132 | 13.9 | a full SHA (the resolved HEAD) | CR-01 |
| `outcome_measurement_recovery._physical` → `round_close.git` | `ls-tree <sha> -- <one candidate>` | 1,687 | 1,450 | 1,505 | 8.9 | one listing per candidate | CR-04 |
| `round_close._is_ancestor` | `merge-base --is-ancestor <sha> <sha>` | 1,556 | 200 | 588 | 6.7 | a full SHA | CR-01 |

"Distinct per enclosing operation" groups consecutive spawns under one instance of the outermost `tools/` frame: `codex_thread.main`, `outcome_measurement_recovery.prepare`/`collect`, `round_close.main`, `terminal_owner.launch`/`collect`. It is the floor any memo scoped to one operation can reach.

**What the profile says.** For `tests.test_round_close_outcome_recovery_2.…test_terminal_requires_fresh_independent_goal_assessment` (cProfile, 59.3 s):
- `resume_machine`: 14 calls, 44.2 s cumulative. Seven come through `terminal_owner._subject` (29.6 s) and seven through `outcome_measurement_recovery._replay_eligibility` (14.6 s).
- `open_refs`: 14 calls, 11.1 s, each one a `finding_guard.py open` child process.
- Other hot functions: `run_step` 747 calls, 15.6 s; `_read_step` 2,560 calls, 12.4 s; `_committed_text` 778 calls, 10.5 s; `validate_record` 371 calls, 9.7 s.

**Full-history walks repeated per artifact.** `_adding_commit` → `_first_write` → `_history` runs a full `log --follow` from the replay head for every artifact whose first write orders something. In that one test, that is 290 `_adding_commit` and 142 `_row_commit` calls for about 20 distinct (head, path) pairs per replay. With CR-01, each distinct walk runs once per scope.

**After all four patches**, same harness and modules:
- In-process `git`: 51,763, down from 79,897.
- Census any-depth: 16,393 / 14,134 / 13,547 / 13,574, down from 25,097 / 18,275 / 21,817 / 21,877.
- Paired wall clock against `base`: 136.06 → 103.20 s, 125.88 → 109.29 s, 120.00 → 86.12 s, 119.37 → 85.60 s.

**CR-01's proof, checked over the whole suite.** `shadow.py` replaced `scoped_read` in all three importing modules with a checking version. On every memo hit it ran the read again and compared returncode, stdout and stderr (or the value). It also counted every `git` write subcommand started while a scope was open. Over all 122 test modules of `alt`: 5,995 tests passed, 42,477 hits were re-read, 0 differed, and 0 writes happened inside a scope.

### 8. Defensive Coding — ✅ (scoped to repeated subprocess work)

The readers fail closed, and the repairs keep it that way:
- **CR-01.** A refusal is never stored. A `merge-base --is-ancestor` exit outside {0, 1} still raises, because only 0/1 answers are kept. An argument that is not a full SHA bypasses the memo.
- **CR-02, CR-03, CR-04.** Each keeps the original read sequence as its fallback, so the refusal text a caller or test matches comes from the same code.
- **The existing memo.** `_memoized_git_bytes` already stores failed reads too. That is sound only within an operation that writes nothing to Git, which is now the stated contract of `read_scope`.
- **Threads.** `scoped_read` takes one local reference to `_READ_MEMO` before use, so a scope another thread closes cannot raise inside it. `terminal_owner`'s only thread waits on a child process.

## Quick Wins
1. `fix-CR-02.patch`: one function, 52/52 equal in the differential check, −10% of `git` in `tests.test_round_close_outcome_recovery_2`.
2. `fix-CR-03.patch`: one function and no memo, 55/55 equal in the differential check. Each protected launch then reads each payload blob with one process.
3. `fix-CR-01.patch`: the largest saving, 23–26% of `git` per module alone. It reuses the existing scoped memo rather than adding a second one.

## Strategic Recommendations
- **The per-call cost of the `finding_guard open` child inside `open_refs`.** Not repaired here; see Technical Debt.

## Technical Debt
- **`round_close.open_refs` starts a fresh `finding_guard.py open` process on every replay.** That is 14 per rcor_2 test, and 40 children with 30.3 s of child wall per module. A heavy child spends about 1.3 s in 220–234 `git` calls of its own (GIT_TRACE). Most of those calls are distinct, because the process starts cold.
  - The answer depends on the working tree, so no memo may hold it.
  - Running it in-process would bypass the isolation the child gives, including tests' `run_step` patches.
  - CR-01 already cut one measured child from 234 to 220 `git` calls; CR-04 cuts each heavy child's `ls-tree` count by about half.
  - Revisit when a measured change gives a byte-identical in-process route.
- **HEAD and status questions remain the largest per-call cost.**
  - Even with CR-02, `_committed_text` pays one `status` per call (8,094), and `resume/head` runs `rev-parse HEAD` 2,196 times.
  - Answering them once per replay would cache moving state, which this review does not admit.
  - A replay that recorded one HEAD and refused when it moved would change behaviour under a concurrent commit. That is an operator decision, not a repair.
- **`resume_machine` is replayed 14 times per terminal test**, once per `validate_context`, and each replay re-derives the whole history. Sharing work across those calls needs either a cross-operation cache, rejected under CR-01, or a change to the transport-boundary contract. Neither is proposed.
- **Test side.** No test was changed. tests-review v4 already records that the three `tests.test_round_close_outcome_recovery_2` tests each rebuild the same fixture and run the same `publish()`. Nothing measured here shows that setup is redundant to their assertions.

## Audit Statistics
- Files analyzed: 9 production modules — `tools/round_close.py`, `tools/worker_terminal_record.py`, `tools/outcome_measurement_recovery.py`, `tools/protected_runtime_record.py`, `tools/context_packet.py`, `tools/terminal_owner.py`, `tools/observation_correction.py`, `tools/codex_thread.py`, and `references/finding_guard.py` as a child process. The measured load was the 4 test modules plus `tests/outcome_recovery_fixture.py`.
- Findings: 0 critical, 1 medium, 3 low
- Areas ✅: 8 (scoped to repeated subprocess work)
- Areas ⚠️: 6
- Areas ❌: none

## End-to-end reading of the four repairs together

Both runs used `python3 tools/concurrent_test_run.py --timing-log <private seeded copy>` in `alt`, then the five coverage floors of `CLAUDE.md`. `alt`'s diff is byte-identical to `fix-CR-01.patch` … `fix-CR-04.patch` applied in order; each patch also applies cleanly alone to `da5538bd`.

| Reading | Baseline gate at `da5538bd` (trv5, not paired) | All four patches, run 1 | All four patches, run 2 |
|---|---|---|---|
| `Ran` line | `Ran 5995 tests in 224.0s across 122 modules (0 failed)` | `Ran 5995 tests in 214.1s across 122 modules (1 failed)` | `Ran 5995 tests in 229.6s across 122 modules (0 failed)` |
| One-minute load during the run | ~17 | 5.5–38.2 | 10.1–33.2 |
| `tests.test_round_close_outcome_recovery_2` | 224.0 s | 176.2 s | 185.8 s |
| `tests.test_terminal_owner` | 200.5 s | 195.0 s | 201.5 s |
| `tests.test_round_close_outcome_recovery` | 194.9 s | 142.2 s | 156.0 s |
| `tests.test_outcome_measurement_recovery` | 193.3 s | 142.1 s | 153.7 s |
| `tests.test_terminal_effect_branch` | 170.3 s | 108.6 s | 118.9 s |
| Coverage floors (guard 91, `tools/*` 83, scratch 83, phase contract 85, learning guard 95) | met | 94 / 88 / 88 / 89 / 98%, all met | 94 / 88 / 88 / 89 / 98%, all met |

- **Run 1's failure.** The run-1 failure is `tests.test_round_evidence` `test_an_unadmitted_recovery_refuses_outside_its_decision_range_scope_and_role`, subtest `unadopted path outside scope`. It ran at the highest load of the session. The test compares `git status --porcelain` and `git count-objects -v` before and after a refusal. It passed alone 3/3 in `alt` and 3/3 in `base`, then the whole module 3/3 in each, all six started at once. It also passed in the shadow run of all 122 modules. No path of the four patches was shown to reach it, and run 2 is green. It is reported, not explained.
- **Paired module readings.** The per-finding rows above are same-moment readings against `base`; the gate columns are not. The gate is CPU-bound (run 2: 1,481 s user + 1,616 s sys over 18 cores), so a cut in three of its modules shortens them without shortening the gate while `tests.test_terminal_owner` (201.5 s) and `tests.test_delivery_flow_e2e_2` (190.1 s) set the long pole.
- **Per patch, same moment, the four slowest modules** (wall clock s, `base` → patched):

| Patch | rcor_2 | terminal_owner | rcor | omr |
|---|---|---|---|---|
| `fix-CR-01.patch` | 144.98 → 126.70 | 132.99 → 130.37 | 127.35 → 103.64 | 126.83 → 103.54 |
| `fix-CR-02.patch` | 157.62 → 153.98 | 145.45 → 141.60 | 140.32 → 134.98 | 139.73 → 134.93 |
| `fix-CR-03.patch` | 144.58 → 142.62 | 132.05 → 127.75 | 126.89 → 126.52 | 126.44 → 126.06 |
| `fix-CR-04.patch` | 144.26 → 142.89 | 132.02 → 133.21 | 126.55 → 125.54 | 125.19 → 125.47 |
| all four | 136.06 → 103.20 | 125.88 → 109.29 | 120.00 → 86.12 | 119.37 → 85.60 |

- **`git` processes**, census `git_processes`, any-depth count in brackets:

| Tree | rcor_2 (3 tests) | terminal_owner (47) | rcor (5) | omr (12) |
|---|---|---|---|---|
| `base` | 21,045 (25,097) | 16,072 (18,275) | 20,409 (21,817) | 21,876 (21,877) |
| CR-01 | 16,107 (19,921) | 14,876 (17,079) | 15,091 (16,415) | 16,467 (16,468) |
| CR-02 | 18,982 (23,034) | 14,178 (16,381) | 18,338 (19,746) | 19,810 (19,811) |
| CR-03 | 20,283 (24,335) | 15,025 (17,224) | 19,999 (21,407) | 21,411 (21,412) |
| CR-04 | 20,939 (24,394) | 16,072 (18,275) | 20,233 (21,430) | 21,513 (21,514) |
| all four | 13,176 (16,393) | 11,935 (14,134) | 12,434 (13,547) | 13,573 (13,574) |

- **Targeted checks.** On every patched tree, `ruff format --check .`, `ruff check .` and `mypy` were clean: 327 files formatted, all checks passed, no issues in 53 source files. Each patch ran its four modules green in the paired runs. Each patch alone also ran the modules of the code it touches, all green: CR-01 `tests.test_worker_terminal_record`, `test_recovery_read_memo`, `test_protected_runtime_record`, `test_round_close`, `test_round_close_2` (456 tests); CR-02 `tests.test_round_close`, `test_round_close_2`, `test_global_gate_resumption`, `test_report_preflight`, `test_reader_adjudications` (373); CR-03 `tests.test_context_packet`, `test_codex_thread`, `test_launch_preconditions` (234); CR-04 `tests.test_outcome_measurement_recovery_2`, `test_outcome_measurement_recovery_refusals`, `test_round_close_outcome_recovery_3` (29). All four together ran all 122 modules green under the shadow checker.

## Diff review evidence

```json
{"comment_decisions":[],"judgments":[{"decision":"not-applicable","evidence":"This audit reviews the code at one commit for areas 6 and 8; it judged no diff, so base equals head and no changed path exists to judge.","rule":"Think Before Coding","subject":"partial review of tools/round_close.py Git reads at da5538bd"},{"decision":"not-applicable","evidence":"No change was under review; the simplicity of each proposed repair is argued in its finding row and patch, not in a reviewed diff.","rule":"Simplicity First","subject":"partial review of tools/round_close.py Git reads at da5538bd"},{"decision":"not-applicable","evidence":"The proposed patches live outside the repository as fix-CR-nn.patch files; nothing in the reviewed commit range changed.","rule":"Surgical Changes","subject":"partial review of tools/round_close.py Git reads at da5538bd"},{"decision":"not-applicable","evidence":"The goal is measured per finding by its census expected effect; an empty reviewed diff carries no execution to judge.","rule":"Goal-Driven Execution","subject":"partial review of tools/round_close.py Git reads at da5538bd"}],"measurement":{"base":"da5538bdc37c3e242c58e1bc4ec8218a57657eba","changed_paths":[],"changed_source":[],"head":"da5538bdc37c3e242c58e1bc4ec8218a57657eba","repository_distribution":{"longest_comment_block":{"count":196,"max":142,"median":"3/1","p90":17},"ratio":{"count":196,"max":"170/161","median":"11309/841340","p90":"1/13"}},"schema":"review-diff-measurement-v1"},"schema":"review-evidence-v1"}
```

## Suggested CLAUDE.md Updates

### Audit Baseline
- Maturity: production
- Findings: 0 critical, 1 medium, 3 low
- Areas OK: 8 (scoped); needing attention: 6

### Pattern Gaps to Document
- A Git read whose every revision is a full SHA may be memoized only inside `worker_terminal_record.read_scope()`, which only an operation that writes nothing to Git may open. Never memoize a read of HEAD, the index, the worktree or a ref. Never share a memo across operations: a test prunes objects between consumers in one process.

## Handoff
- Source: `operator request`
- Scope: `CR-01`, `CR-02`, `CR-03`, `CR-04`
- State: `reviewed`
- Evidence: `da5538bdc37c3e242c58e1bc4ec8218a57657eba`
- Next: `/impl-guide docs/audits/code-review-report-v16.md`
