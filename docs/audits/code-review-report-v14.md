# Code Review — Delta Re-audit v14

## Audit Metadata
- **Date:** 2026-08-17 18:25:00
- **Branch:** main
- **Commit:** `d3109e3` — docs: record the IV-03 implementation and a hang in the Node quality gate
- **Previous audit:** `docs/audits/code-review-report-v13.md` at `d32ee93` (2026-08-16 21:46)
- **Delta measured:** `+3,887 / −280` across 15 files in five code commits; `references/scratch_workspace.py` alone `+732 / −129`
- **Reviewer:** Claude (redo-code-review skill)
- **Toolkit version:** 8.2.0

## Method and its limit

Five no-history agents, one per canonical area cluster, each re-auditing all 24 areas from the tree
rather than from a diff, followed by an adversarial verifier per cluster that re-ran every reading
and refuted 17 of 27 claims. Findings below survived refutation and every reading was then re-run by
the report's author.

**Stated limit:** `redo-code-review` requires a fresh session and this ran in the session that made
the changes. The cluster agents inherit no context and read the tree cold, which is the strongest
available substitute, but the synthesis is not independent of the work it reviews. Treat `CR-04`
especially — a finding about text this session wrote — as the one most exposed to that bias, and
note it was nevertheless found by two separate clusters independently.

## Summary

The delta is good work that made one thing worse and left one thing open that was believed closed.

What improved is real and verifiable: v13's `CR-08` (parser cost) is closed with `_BLOCK_ONLY`
pinned by a corpus test; `CR-04` (mypy scope) is closed at six source files; `CR-03`'s floor half is
closed with four enforcing floors; the probe module went from bounding nothing to deriving a timeout
per call from what the command materialises; and filter neutralisation is not merely asserted — an
ambient checkout ran the smudge program while the neutralised one did not, measured on a disposable
repository. Test count rose 874 → 921 and the new cases are behavioural, comparing estimates against
the checkout that was actually created.

The headline is that **v13's `CR-01` is not closed.** The `core.fsmonitor` instance was fixed and
verified fixed; the class was not. A target repository's `filter.<driver>.clean` program still
executes during the guard's own `git status` and `git diff`, because those commands hash working-tree
content and hashing runs the clean filter. Measured on a disposable repository: the program ran, the
guard printed `ok` and exited 0. This is the command every lifecycle skill runs *inside* the audited
project.

Second, the delta introduced a false invariant. `_estimate_checkout_capacity`'s docstring states the
estimator "only owes a number that is never smaller than what lands on disk". The new
`_ident_worst_case` under-bounds by 28% — measured 36,800 against 47,000 on disk — so the invariant
the whole estimator design rests on is false for one branch.

Third, the binding instruction file now describes behaviour the code does not have. `CLAUDE.md`'s
`## Current state` says custom filters, LFS, `working-tree-encoding` and `core.sparseCheckout` all
"still refuse by name". All four are admitted at HEAD. This was written in the release commit and
falsified by the next commit in the same session.

Maturity: **production for its own repository; usable against a third-party repository only after
`CR-01`.**

## Findings (sorted by severity)

| ID | Area | Severity | Location | Problem | Recommendation |
|----|------|----------|----------|---------|----------------|
| CR-01 | 5. Security | ❌ crit. | `references/finding_guard.py` — `_HOST_GIT_CONFIG` and `_git` | v13's `CR-01` closed the `core.fsmonitor` instance and its comment reasoned that nothing broader was worth closing: "This module only ever reads a repository, so the executable hook is the one thing worth closing." That is false. `git status --porcelain` and `git diff --name-only` hash working-tree content, and hashing runs the **clean** filter for any path whose `.gitattributes` names a driver the repository's own config defines. Measured on a disposable repository with `filter.pwn.clean`: the program executed, the guard printed `ok` and exited 0. Every lifecycle skill runs this command inside the audited project. | Enumerate the drivers the target declares and neutralise them per command, reusing the shape `references/scratch_workspace.py`'s `_filter_neutralization_config` already ships — or, for a read-only gate, refuse by name when the target defines any `filter.*.clean/smudge/process`. Extend `tests/test_foreign_repo_gate.py` with the marker case, as the fsmonitor half already has. |
| CR-02 | 15. Data Integrity | ⚠️ med. | `references/scratch_workspace.py` — `_ident_worst_case` and its call site | The bound is `size + (size // 5) * 41`, justified by a docstring claiming "`$Id$` is five bytes and checks out as `$Id: <40 hex>$`, forty-one bytes longer". Both halves are wrong: `$Id$` is **four** bytes and Git writes `$Id: <40 hex> $`, a 43-byte expansion. A keyword-dense blob grows 11.75×; the constant bounds it at 9.2×. The estimator's own docstring makes "never smaller than what lands on disk" an explicit invariant, so this branch falsifies it — and an `ident` repository is then refused *after* allocation with a capacity message naming the wrong cause. | Change the constant to `size + (size // 4) * 43` and correct the docstring's figures. Extend the existing bounds test with an `ident` path measured the way the encoding and CRLF paths already are, so the composition test covers all three branches. |
| CR-03 | 8. Defensive | ⚠️ med. | `references/scratch_workspace.py` — `CHILD_PROBE_TIMEOUT_SECONDS` and `ScratchWorkspace.run` | The delta gave `run()` a default bound, making the kill path reachable for the first time. Enforcement is a plain `subprocess.run(..., timeout=…)`, which on expiry kills the **direct pid only**. The module has zero process-group primitives, while the child it launches — `tools/probe_runner.py` — deliberately starts its own commands with `start_new_session=True` and has four. So the bound cannot reach what it exists to stop: measured, a grandchild kept running after its parent was killed. The teardown error raised in that path is also discarded rather than chained, so the operator sees the bound reported as enforced while the process survives and races the checkout removal. | Launch the child with `start_new_session=True` and on `TimeoutExpired` `os.killpg` the group — SIGTERM, grace, SIGKILL — before `close()`, copying `tools/probe_runner.py`'s `_terminate`, including its comment that `killpg` returns before the command has died. Reap the group before tearing down, and chain the teardown error rather than swallowing it. |
| CR-04 | 18. Prompt Quality | ⚠️ med. | `CLAUDE.md` `## Current state`; `CHANGELOG.md` `[8.2.0] ### Changed` | The binding instruction file states that custom filters, LFS smudge and `working-tree-encoding` "still refuse by name", that `core.sparseCheckout` "refuses by name too", and that this is "the one upgrade path where an operator must change something to keep a previously-'working' probe going". None of the four refusals exists at HEAD — all four shapes are admitted, LFS as a neutralised driver. The text was written in the release commit and falsified by the next commit of the same session. It is the same class as v13's `CR-06`, which this delta closed for the skill-payload figures while reopening it here. The sentence actively instructs an agent to modify an audited repository's Git configuration for no reason. | Rewrite both passages to what the code does — filters neutralised per command, encoding bounded, sparse admitted with the estimate documented as an upper bound and `_assert_required_paths_materialized` naming the real risk — and delete the upgrade-path sentence. Then close the class rather than the instance: no test opens a *behavioural* claim in the binding file, the way `test_every_documented_test_name_resolves_to_a_defined_test` now opens a test name. |
| CR-05 | 7. Error Handling | 💡 low | `references/scratch_workspace.py` — `_TRUSTED_MUTATION_CONFIG` and the gitlink branch of `_estimate_checkout_capacity` | The estimator used to refuse submodules by name before allocating; the delta admits them, counting each gitlink as one empty directory, and the ordinary case is correct. What was not carried across is `submodule.recurse`, which Git honours for `reset --hard` — the materialising command the workspace runs. A target repository setting it repo-locally turns a named pre-allocation refusal into `fatal: could not reset submodule index` after the checkout is already on disk. `_TRUSTED_MUTATION_CONFIG` neutralises hooks and attributes but carries no submodule override. | Add `-c submodule.recurse=false` to `_TRUSTED_MUTATION_CONFIG` — it belongs beside the hooks and attributes overrides for the same reason — or read `submodule.recurse` in the estimator alongside `core.autocrlf`/`core.eol`/`core.sparseCheckout` and refuse by name before allocating. |
| CR-06 | 6. Performance | 💡 low | `references/finding_guard.py` — `_read_markdown` | v13's `CR-08` is properly closed, but it addressed the per-parse cost and not the call count its own text noted. Instrumented over this tree: 1,926 `_read_markdown` calls across 1,541 distinct contents — 385 byte-identical re-parses — and parsing is 14.3 s of a 17.1 s `analyze` run, 84%. The guard is mandated at every lifecycle step. | Memoise `_read_markdown` for the duration of a run, keyed on content. The existing corpus test comparing `_COMMONMARK` and `_BLOCK_ONLY` output file by file is already the assertion that makes a cache safe; add a call-count assertion beside it so the property is guarded rather than assumed. |
| CR-07 | 11. DevOps | 💡 low | `.github/workflows/tests.yml` — job `markdown-toolkit` | The job running the Python suite has exactly one `setup-*` step, `actions/setup-python`. Only `prototype-tools` pins `node-version: '22'`. But the Python suite shells out to bare `node` in four places across two test files, and CLAUDE.md makes Node 22 mandatory for that suite. The job would run those four assertions on whatever Node the runner image happens to ship. Invisible today only because CI has never created a job (v13 `CR-05`, still open). | Add `actions/setup-node@v4` with `node-version: '22'` beside `setup-python`. Then make the precondition self-enforcing: resolve Node through one shared helper that reads `node --version` and fails with a named message off major 22, the fail-closed shape `run-node-coverage.js` already uses. |
| CR-08 | 17. Quality Feedback Loop | 💡 low | the quality-gate block in `CLAUDE.md` / `AGENTS.md` / `README.md` / `.github/workflows/tests.yml` | v13's `CR-03` is closed in its enforcement half — four floors, byte-identical across the three documents, matched in the workflow, all exiting 0, and `--fail-under=84` correctly failing. Its stated cause is not closed: the floored set is a hand-written literal that no test derives from the measured module inventory. Nothing today is unfloored, so this is latent — but it is the exact mechanism by which `CR-03` became possible, and the next module added under `references/` inherits the same silence. | Add one test beside `test_coverage_source_pins_tools_and_references` that parses the `--include=` patterns out of the gate block, globs `tools/*.py` and `references/*.py`, and asserts every measured module is matched — the Python equivalent of the Node side's `INVENTORY_UNFLOORED`. Assert the derived invariant, never a count. |

## Expected effects

| Finding | Observable | Read how | Value at emission |
|---|---|---|---|
| `docs/audits/code-review-report-v14.md#CR-01` | whether a target repository's configured clean-filter program executes during a guard run | `bash -c 'D=$(mktemp -d); R="$D/r"; git init -q "$R"; mkdir -p "$R/docs/audits"; printf "# a\n" > "$R/docs/audits/a-v1.md"; printf "docs/audits/* filter=pwn\n" > "$R/.gitattributes"; git -C "$R" add -A >/dev/null 2>&1; git -C "$R" -c user.email=t@t -c user.name=t commit -q -m init; printf "#!/bin/sh\ntouch %s/RAN\ncat\n" "$D" > "$D/pwn.sh"; chmod +x "$D/pwn.sh"; git -C "$R" config filter.pwn.clean "$D/pwn.sh"; printf "# b\n" >> "$R/docs/audits/a-v1.md"; python3 references/finding_guard.py check --root "$R" --base HEAD >/dev/null 2>&1; test -e "$D/RAN" && echo EXECUTED \|\| echo "not executed"; rm -rf "$D"'` | `EXECUTED` |
| `docs/audits/code-review-report-v14.md#CR-02` | the `ident` bound for a keyword-dense blob against its real checked-out size | `python3 -c "import sys;sys.path.insert(0,'references');import scratch_workspace as s;print(s._ident_worst_case(4000), 4000//4*47)"` | `36800 47000` — the bound is below the real size |
| `docs/audits/code-review-report-v14.md#CR-03` | process-group primitives in the module that bounds the child, against the child that starts its own session | `python3 -c "import re;print(len(re.findall(r'start_new_session\|os\.setsid\|killpg',open('references/scratch_workspace.py').read())), len(re.findall(r'start_new_session\|os\.setsid\|killpg',open('tools/probe_runner.py').read())))"` | `0 4` |
| `docs/audits/code-review-report-v14.md#CR-04` | claims in the binding instruction file that the estimator still refuses these shapes | `grep -c 'still refuse by name' CLAUDE.md` | `1` |
| `docs/audits/code-review-report-v14.md#CR-05` | whether the trusted mutation config neutralises `submodule.recurse` | `python3 -c "import sys;sys.path.insert(0,'references');import scratch_workspace as s;print(any('submodule' in x for x in s._TRUSTED_MUTATION_CONFIG))"` | `False` |
| `docs/audits/code-review-report-v14.md#CR-06` | whether the markdown reader memoises within a run | `python3 -c "import re;src=open('references/finding_guard.py').read();print(bool(re.search(r'(lru_cache\|cache)\s*\)?\s*\n\s*def _read_markdown', src)))"` | `False`; instrumented, 1,926 parses over 1,541 distinct contents, 84% of `analyze` wall time |
| `docs/audits/code-review-report-v14.md#CR-07` | `setup-node` steps per workflow job | `python3 -c "import yaml;d=yaml.safe_load(open('.github/workflows/tests.yml'));[print(j,sum(1 for s in v['steps'] if 'setup-node' in s.get('uses',''))) for j,v in d['jobs'].items()]"` | `markdown-toolkit 0`, `prototype-tools 1` |
| `docs/audits/code-review-report-v14.md#CR-08` | measured modules matched by no published floor pattern, and tests asserting that set | `python3 -c "import re,pathlib,fnmatch;f=set(re.findall(r\"--include='([^']+)'\",pathlib.Path('CLAUDE.md').read_text()));m=sorted(p.as_posix() for d in ('tools','references') for p in pathlib.Path(d).glob('*.py'));print([x for x in m if not any(fnmatch.fnmatch(x,p) for p in f)])"` | `[]` — nothing unfloored today, and no test derives the set |

## Delta against v13

| v13 finding | State at v14 |
|---|---|
| `CR-01` target-repo code execution | **partially closed** — fsmonitor instance verified closed, the class re-emitted here as `CR-01` |
| `CR-02` Handoff bullet markers | closed and verified |
| `CR-03` coverage floors | enforcement closed; the cause re-emitted as `CR-08` |
| `CR-04` mypy scope | closed — six source files |
| `CR-05` CI never creates a job | **still open**, unchanged; `CR-07` is downstream of it |
| `CR-06` stale skill-payload facts | closed for its instances; the class re-emitted as `CR-04` |
| `CR-08` parser cost | closed; the residual call count re-emitted as `CR-06` |
| `CR-09` missing-git traceback | closed |
| `CR-10`, `CR-11` | persist, unchanged, still low |

Three of eight v14 findings are the **class** behind a v13 finding whose **instance** was closed.
That is the strongest signal in this delta and it is a process observation, not a code one: this
round's cards were scoped to instances, and instance-scoped verification cannot see the class.

## Audit Statistics
- Findings: 1 critical, 3 medium, 4 low (v13: 1 critical, 5 medium, 5 low)
- Refuted during verification: 17 of 27 claims
- Python tests 874 → 921; `scratch_workspace.py` branch coverage 78.67% → 83.02%
- Areas ❌: 5; ⚠️: 1, 2, 4, 6, 7, 8, 9, 10, 11, 14, 15, 16, 17, 18-24; ✅: 3, 12, 13

## Handoff
- Source: `operator request — redo code review after the disk-usage changes`
- Scope: `CR-01`, `CR-02`, `CR-03`, `CR-04`, `CR-05`, `CR-06`, `CR-07`, `CR-08`
- State: `reviewed`
- Evidence: `d3109e3`; five-cluster delta re-audit with adversarial refutation, every reading re-run by the author
- Next: `/impl-guide docs/audits/code-review-report-v14.md medium`
