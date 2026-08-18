# Implementation Verification Report

## Verification moment
- **Date:** 2026-08-18 03:41:11
- **Branch:** main
- **Commit:** `0864f068a32740e8f4468f8edef46e2f2ba30498` — docs: record the v14, Node-gate and chain-head implementation
- **Impl guide:** `docs/impl-guides/code-review-report-v14-impl-guide-20260817-2209.md`
- **Implementation report:** `docs/impl-guides/code-review-report-v14-impl-guide-20260817-2209-impl-report-20260818-0249.md`
- **Goal doc:** `docs/impl-guides/code-review-report-v14-impl-guide-20260817-2209-goal.md`
- **First guide:** `docs/impl-guides/code-review-report-v14-impl-guide-20260817-2209.md`
- **Parent cycle:** `docs/impl-guides/review-cycle-delivery-20260817-2209.md`
- **Severity floor:** medium
- **Start profile:** default
- **Previous verification-chain head:** none
- **Attempted cards:** `docs/impl-guides/code-review-report-v14-impl-guide-20260817-2209.md#{IMPL-01,IMPL-02,IMPL-03,IMPL-04,IMPL-05,IMPL-06,IMPL-07,IMPL-08,IMPL-09,IMPL-10,IMPL-11}`
- **Source reports:** `docs/audits/code-review-report-v14.md`, `docs/audits/operator-findings-20260817-1717-node-gate-unbounded-wait.md`, `docs/impl-guides/operator-findings-20260817-0929-probe-repo-shapes-and-coverage-impl-guide-20260817-0932-verify-report-20260817-1247-impl-guide-20260817-1522-verify-report-20260817-1751.md`
- **Reviewer:** Claude (impl-verify skill)
- **Toolkit version:** 9.0.0
- **Reasoning tier applied:** the two halves are resolved independently, per `references/runtime-execution.md` and CLAUDE.md's off-scale branch. **Model half — resolved: Opus 5**, read from this session's own runtime identity. **Effort half — unresolved.** This verifier runs as a launched sub-agent; no effort parameter reading and no live enumeration of accepted effort values is reachable from inside it, so nothing is recorded here as a point on the effort scale. The unresolved half is **not** folded into the model half to make the row look complete, and no list of accepted effort values is added. The final implementing rungs recorded by the report under test are Sonnet 5 `xhigh` (waves 1 and 3, `standard`/`default`) and Opus 5 `xhigh` (wave 2, `high`); on the model coordinate this verification is therefore at least as strong as every card's final implementation rung, and it is nowhere `economy`. The degradation this leaves is stated rather than hidden: the effort coordinate is unproven, not proven equal.
- **Managed-probe capacity evidence:** limits `--max-live-owners 1 --max-managed-bytes 3000000000 --min-free-bytes 5000000000`; conservative estimate `allocated_bytes 16797696` / `logical_bytes 14584484` by method `git ls-tree blob sizes rounded to filesystem allocation unit 4096, plus directory/.git overhead; … 0 declared checkout filters neutralized per command (none) … sparse checkout enabled=False; 0 submodule entries counted as empty directories; live declared spec/overlay bytes, symlink targets, and parent directories rounded to filesystem allocation unit 4096`; observed managed allocated bytes before/after `0` → `16400384` (logical `0` → `14618955`); free bytes before/after `14823395328` → `14806822912`; live-owner concurrency before `[]`, after `["verifier:v14-round1-20260818"]` (max 1); result `admitted: true`, `allocation_created: true`, `success: true`, one spec, `returncode 0`. Two refusals preceded it and are recorded rather than smoothed away: `validation-error:ScratchWorkspaceSafetyError:spec and overlay paths must be declared exactly once` (the spec was additionally passed as `--overlay`), then `estimate-unavailable:invalid probe spec before allocation: … spec must be an object with a "probes" list`. Neither allocated.
- **Managed-probe owner closeout:** owner `verifier:v14-round1-20260818`; JSON closeout `{"clean": true, "lease_absent": true, "owner": "verifier:v14-round1-20260818", "path": "/private/var/folders/w8/wcgmrhfn2pbcm7rn88qv8vh40000gn/T/codex-managed-probe-worktrees-v1/e2d9a06f25cd6ba28978a35828b3d8a0e469ed232380806da90cc257c13d4c8e/verifier-0fcce70c2e42e6832f2e33065aa6aecf", "path_absent": true, "proof_error": null, "registration_absent": true}`.
- **Source-integrity evidence:** measured, not narrated. `git status --porcelain` was empty before the probe batch, empty after it, and empty again after every hand-measured mutation and restore (each restore additionally `cmp`-verified byte-identical); at hand-back the only path it lists is this report itself, staged (`A  docs/impl-guides/…-verify-report-20260818-0341.md`), which is required. No shared or local Git configuration was written, no hook installed, no object maintenance run, and no ref, branch, tag or worktree created or deleted by this verification; the temporary probe-spec directory it created outside the index (`.verify-probe-specs/`) was removed and the tree re-measured clean. Tracked bytes are unchanged apart from this added report, and the guard's own reading is stable: `python3 references/finding_guard.py check --root . --base HEAD` printed the identical `594 findings, 344 cards, 225 open; compared 572 of 572 artifacts` before and after the probe batch, and `595 findings, 344 cards, 216 open; compared 573 of 573 artifacts` once this report was staged. **What this verification did *not* create, and found already present, is `IV-01` below:** one live launch-runtime worktree, one `impl-save/*` tag and eight `worktree-wf_*` branches left by the implementation round, which the report under test states were removed.
- **Final post-join global audit:** `python3 /Users/botmateusz/workspaces/claude/claude-skills/impl-verify/references/scratch_workspace.py audit --repo /Users/botmateusz/workspaces/claude/claude-skills --assert-clean --json` → `{"allocated_bytes":0,"duplicate_owners":[],"logical_bytes":0,"managed_path_count":0,"managed_registered_count":0,"private_object_stores":[],"registry_path_divergence":[],"rows":[],"violations":[]}`, rc 0. Note the scope this audit has: it measures the **managed** probe root, and is structurally blind to the launch-runtime worktrees under `.claude/worktrees/` that `IV-01` reports.

## Dashboard

| Metric | Value |
|--------|-------|
| Total cards | 11 |
| ✅ Implemented | 10 (91%) |
| ⚠️ Partial | 1 (9%) |
| ❌ Not implemented | 0 (0%) |
| 🔀 Differently than plan | 1 (IMPL-07, accepted) |
| 🗑️ No longer needed | 0 |
| Total DoD points | 82 |
| DoD points met | 80 (98%) |
| Tests required | 11 (one `Test scenarios` block per card) |
| Tests existing | 11 (100%) |
| Tests passing | 1287 / 1287 executed, 0 failed, of 1291 collected (Python `Ran 981 tests` `OK` with zero skips; Node `# tests 310 / # pass 306 / # fail 0 / # skipped 4` — the four skips are the pre-existing Firestore/emulator cases, unchanged from the recorded baseline) |
| Branch coverage (changed files) | `references/finding_guard.py` 93%, `references/scratch_workspace.py` 84%, `tools/*` 86%, `references/review-cycle-phase-contract.py` 85% — all four floors rc 0 |
| Mutation score (changed files) | N/A — no mutation harness is configured; non-inertness measured by revert probes instead |
| New findings (holistic audit) | 1 |

## Completion score: 95%

Calculate: (10 * 1.0 + 1 * 0.5) / (11 - 0) * 100 = 95.45%.

---

## Card verification

| Card | Outcome | Evidence |
|------|---------|----------|
| `docs/impl-guides/code-review-report-v14-impl-guide-20260817-2209.md#IMPL-01` | verified | `c04664b` at `0864f06`; the source report's own `CR-01` probe re-run by this verifier now prints `not executed` with a named refusal and exit 1 (was `EXECUTED`, exit 0); managed probe `PROBE-V1` reddens exactly the two hook cases; guard counts identical to the pre-change guard on this tree |
| `docs/impl-guides/code-review-report-v14-impl-guide-20260817-2209.md#IMPL-02` | verified | `0c9b2e4`; `_ident_worst_case` is `size + (size // 4) * 43` with the corrected docstring; `test_ident_keyword_expansion_is_bounded_instead_of_underestimated` asserts per path against the real checkout and the `ident`+`crlf` composition; green in the full suite |
| `docs/impl-guides/code-review-report-v14-impl-guide-20260817-2209.md#IMPL-03` | verified | `0c9b2e4`; `submodule.recurse=false` in `_TRUSTED_MUTATION_CONFIG` with the measured-failure comment; widened prefix slices plus a derived-key assertion over the recorded argv; no shared or target config written |
| `docs/impl-guides/code-review-report-v14-impl-guide-20260817-2209.md#IMPL-04` | verified | `0143712`; `Popen(start_new_session=True)` + `_kill_child_group` SIGTERM→`CHILD_TERMINATION_GRACE_SECONDS`→SIGKILL, bounded reap before `close()`, teardown failure surfaced; the AST bound guard is widened, not weakened; grandchild-survival and SIGTERM-deaf tests green |
| `docs/impl-guides/code-review-report-v14-impl-guide-20260817-2209.md#IMPL-05` | verified | `3a4adfa`; `COVERAGE_PACKAGE_BUDGET_MS = 300000`, `detached: true`, group kill swallowing `ESRCH` before the `result.error` assertion; the named-failure + dead-grandchild test is `ok 185` in this verifier's own `npm run test`; the misleading `{ timeout: 120000 }` is gone |
| `docs/impl-guides/code-review-report-v14-impl-guide-20260817-2209.md#IMPL-06` | partial | `28b08e8`; README determination, four bounded browser tests and `nested-gate-contract.test.js` all land and both of this verifier's own revert probes match — but the implementation report records **none** of the five evidence elements its DoD requires, and specified **no** revert probe for the integrator. See `### IMPL-06` |
| `docs/impl-guides/code-review-report-v14-impl-guide-20260817-2209.md#IMPL-07` | verified | `12d7433`; `refuse[sd]? by name` measured `0` across the three instruction files; eight shapes derived by AST and floored at 8; differential classification against a control repository; the one deviation (companion iterates shapes, not files) is accepted and reasoned below |
| `docs/impl-guides/code-review-report-v14-impl-guide-20260817-2209.md#IMPL-08` | verified | `0b4687a`; `ChainHeadInImplementationReportsTests` with boundary `d3109e3`, floors 26/5, exact pin of the measured violator's own cell, both-directions predicate test and `globals()`-swap mutation probe; `start-impl/SKILL.md` 29,996 B and `skill_payload_budget.py` rc 0; commit touches only the two scoped files |
| `docs/impl-guides/code-review-report-v14-impl-guide-20260817-2209.md#IMPL-09` | verified | `12d7433`; one byte-identical disclosure line immediately above `npm run test` in all three fences, naming the nested run, the Node-major dependency and the 300000 ms bound; presence + ordering + removal-mutation assertions added beside `NODE_22_COVERAGE_PRECONDITION`; `read_gate_blocks` still one distinct value |
| `docs/impl-guides/code-review-report-v14-impl-guide-20260817-2209.md#IMPL-10` | verified | `12d7433`; `actions/setup-node@v4` `node-version: '22'` on `markdown-toolkit`, read from a parsed per-job steps map; `tests/node_runtime.py` skips with named codes; no `"node",` literal and no `/opt/homebrew/opt/node@22` remains; the npm-audit anchor is re-scoped inside the `prototype-tools` slice |
| `docs/impl-guides/code-review-report-v14-impl-guide-20260817-2209.md#IMPL-11` | verified | `1370770`; both sides derived (gate-block `--include=` patterns, `pyproject.toml` source expanded on disk), unmatched set asserted empty with non-empty-inventory and no-unused-pattern guards, two non-vacuity subtests, no exclusion list, no integer literal over a derived set; commit touches only `tests/test_lightweight_contract.py` |

## Verification chain

- Report under test: `docs/impl-guides/code-review-report-v14-impl-guide-20260817-2209-impl-report-20260818-0249.md`
- Previous verification-chain head: `none`
- New head: `docs/impl-guides/code-review-report-v14-impl-guide-20260817-2209-verify-report-20260818-0341.md`
- Attempted set: `docs/impl-guides/code-review-report-v14-impl-guide-20260817-2209.md#{IMPL-01,IMPL-02,IMPL-03,IMPL-04,IMPL-05,IMPL-06,IMPL-07,IMPL-08,IMPL-09,IMPL-10,IMPL-11}`
- Re-measured set: the whole attempted set — this is the first pass, so every card is walked and no card abstains
- Cumulative verified set: `#{IMPL-01,IMPL-02,IMPL-03,IMPL-04,IMPL-05,IMPL-07,IMPL-08,IMPL-09,IMPL-10,IMPL-11}`

### Input validation

Every gate in `impl-verify/SKILL.md`'s invocation contract was measured, not assumed:

- the implementation report is committed at `0864f068a32740e8f4468f8edef46e2f2ba30498`; its `Source guide` and `## Handoff` name the exact guide argument, and all eleven `## Card results` refs belong to it;
- guide, Goal doc and implementation report agree on the five-value Goal tuple (Goal doc, First guide, Parent cycle, floor `medium`, profile `default`); the guide spells the floor `**Severity filter:**` and the other two `**Severity floor:**`, which is a label difference, not a value difference;
- the attempted-card set is explicit, has no duplicates, contains no card outside the guide, and equals all eleven initial target cards — correct for a first pass;
- it names `Previous verification-chain head: none`, and no verification report of this guide exists on disk (`git ls-files docs/impl-guides | grep v14` returns only the guide, the goal doc and this implementation report), so `none` is the true first-pass value;
- Git ancestry proves order rather than filenames: `git merge-base --is-ancestor d0a4ab0 0864f06` succeeds — the guide commit `d0a4ab0` (2026-08-17 22:49:56) is an ancestor of the implementation-report commit `0864f06` (2026-08-18 03:06:25).

---

## Probe results

| Probe | Card | Target | Payload (old → new) | Command | Verdict | Reddened (set difference) |
|-------|------|--------|----------------------|---------|---------|---------------------------|
| `PROBE-V1` | `docs/impl-guides/code-review-report-v14-impl-guide-20260817-2209.md#IMPL-01` | `references/finding_guard.py` | the `"-c", f"core.hooksPath={os.devnull}",` pair removed from `_HOST_GIT_CONFIG` → `""` | `python3 /Users/botmateusz/workspaces/claude/claude-skills/impl-verify/references/scratch_workspace.py run-probes --repo /Users/botmateusz/workspaces/claude/claude-skills --ref 0864f068a32740e8f4468f8edef46e2f2ba30498 --owner verifier:v14-round1-20260818 --spec .verify-probe-specs/iv-hookspath.json --max-live-owners 1 --max-managed-bytes 3000000000 --min-free-bytes 5000000000 --timeout 900 --json` | match | `test_a_configured_hooks_path_hook_never_executes`, `test_a_default_post_index_change_hook_never_executes` (`ran=2/2`) |
| `PROBE-V2` | `docs/impl-guides/code-review-report-v14-impl-guide-20260817-2209.md#IMPL-06` | `design-prototype/tools/README.md` | the whole `### Nested full-suite run: what \`npm run test\` waits on` subsection → deleted | hand-measured (see below): `node --test test/quality/nested-gate-contract.test.js` from `design-prototype/tools` with `/usr/local/opt/node@22/bin` first on `PATH` | match | `README nested-run diagnosis names every required element of the determination`, `README states the determination is not the proven cause of the 57-minute instance` (baseline `# pass 4 / # fail 0` → `# pass 2 / # fail 2`) |
| `PROBE-V3` | `docs/impl-guides/code-review-report-v14-impl-guide-20260817-2209.md#IMPL-06` | `design-prototype/tools/test/comments/panel-controls.test.js` | one of the four `  { timeout: BROWSER_TEST_TIMEOUT_MS },` lines → deleted | hand-measured (see below): `node --test test/quality/nested-gate-contract.test.js` from `design-prototype/tools` with `/usr/local/opt/node@22/bin` first on `PATH` | match | `every browser-backed panel-controls test declares a test-level timeout, and no other test does` (baseline `# pass 4 / # fail 0` → `# pass 3 / # fail 1`) |

`PROBE-V1` ran through the sole managed CLI; its admission, result and owner closeout are in the metadata above. `PROBE-V2` and `PROBE-V3` are Node-side, which `tools/probe_runner.py` correctly refuses (`predicted-test-unknown` — it resolves predicted names only under `tests/`), so per CLAUDE.md they were measured by hand: baseline run first and recorded (`# pass 4 / # fail 0`), snapshot taken, byte-exact payload applied, command run, snapshot restored, and each restore `cmp`-verified byte-identical with `git status --porcelain` empty afterwards. **`PROBE-V2` and `PROBE-V3` are the revert probes `IMPL-06`'s DoD owed and the implementation report did not carry**; running them here proves the guard is non-inert but does not retro-fit the record the card required of that report.

The eight probes the implementation report records were **not** re-executed one by one; `PROBE-V1` is an independently authored mutation of the same card as `PROBE-G1`, chosen because it is decisive and cheap, and every card's shipped behaviour was re-measured directly instead (see each card below).

---

## Per-card verification

### IMPL-01 — Close the target-repository execution class in the lossless guard ✅

**Status:** the execution class is closed structurally and the two unclosable surfaces are refused by name; measured live, not read.

**DoD checklist:**
- [x] `_HOST_GIT_CONFIG` carries `core.hooksPath={os.devnull}` and `_git` passes `GIT_NO_LAZY_FETCH=1` via an explicit `env` — `references/finding_guard.py`; one marker test per mechanism exists and passes (`test_a_repository_configured_clean_filter_never_executes`, `test_a_default_post_index_change_hook_never_executes`, `test_a_configured_hooks_path_hook_never_executes`, `test_a_promisor_repository_never_executes_its_transport`, `test_a_submodule_owned_clean_filter_never_executes`)
- [x] The guard refuses naming the driver and the path — reproduced by this verifier with the source report's own `CR-01` probe, on a disposable repository, marker cleared and the guarded path made stat-dirty: output `ERROR: docs/audits/a-v1.md: guarded path declares the checkout filter 'pwn', …`, exit 1, marker `not executed`. At `3e5e1c3` the same probe printed `EXECUTED` with exit 0
- [x] The measured false pass is closed — `test_a_constant_filter_cannot_launder_a_rewritten_committed_report`, which first asserts the fixture really laundered the blob (`git show HEAD:… == "constant\n"`) so it cannot go inert
- [x] The pathspec question was re-measured with the marker cleared after setup and the result recorded — it **reproduces** when a guarded path is simultaneously stat-dirty, and the implementation report records that in `## Deviations from plan`; per-driver neutralisation was therefore added, which is exactly what the card made conditional on this reading. `test_a_clean_filter_on_unguarded_paths_never_executes` pins it and dirties both sides
- [x] Nested repositories are refused by name — `_nested_repositories` plus `test_a_nested_repository_under_a_guarded_tree_is_refused_by_name`
- [x] The "the executable hook is the one thing worth closing" sentence is gone from `references/finding_guard.py` (it survives only inside `docs/audits/code-review-report-v14.md`, which quotes it as evidence), replaced by an explicit deny-by-default rationale
- [x] New cases live in `tests/test_foreign_repo_gate.py`, one per mechanism, plus both verdict cases (`…_refused_by_driver_not_as_immutability` asserts `"immutable"` is *absent*, and `…_no_override_can_express_is_refused_by_name` covers `filter.pwn=x.clean`) — 6 → 30 tests
- [x] Every new marker case forces an index refresh — the `stat_dirty()` helper sleeps one second then touches, and its docstring states why; the promisor case uses a real content change instead, which is stronger
- [x] A revert probe is specified and its reddened set recorded — `PROBE-G1` in the implementation report, and independently `PROBE-V1` here
- [x] This repository is unaffected — the pre-change guard (`git show 3e5e1c3:references/finding_guard.py`) and the current one both print `finding guard: ok (594 findings, 344 cards, 225 open); compared 572 of 572 artifacts against the base` on this tree
- [x] Full Python gate block green with the round's artifacts tracked — see `### Regressions`

**Tests:** Unit ✅ per-mechanism marker cases and the in-process helper class (`ForeignRepositoryRefusalTests`, 14 tests, which exists specifically because a CLI exercised only through a real subprocess is invisible to coverage). Integration ✅ both verdict cases and the unchanged-counts check.

**Edge cases:**
- ✅ Windows — `os.devnull` is used rather than a hardcoded `/dev/null`, and the comment states what happens where the value is not a hook directory, plus why the refusals do not rest on that line
- ✅ Config enumeration inside a hostile repository — `check-attr` is preferred and runs before any hashing call; the `config --get-regexp` read states its bound is the helper's existing 60 s timeout and that the exposure is not new
- ✅ `filter.pwn=x.clean` — refused by name via `_UNSAFE_FILTER_NAME`, with a test

**Architecture:** ✅ every new Git call goes through `_git`, so `test_every_git_call_site_is_isinstance_checked` keeps holding unedited; all three new readers are listed in `_git`'s own call-site docstring.

**Notes:** the ordering is the load-bearing part and it is right: `rev-parse`/`ls-files`/`config`/`check-attr` (all non-executing) settle the refusals, and `guard_changes` returns before the first `diff`/`status`. One residual worth knowing rather than filing: `_declared_filter_drivers` reads *effective* config, so a developer's global `filter.lfs.*` produces per-call overrides — they ride only on the two calls scoped to `docs/audits`/`docs/impl-guides`, and a guarded path actually carrying the attribute is refused before they are used, so no verdict depends on them.

---

### IMPL-02 — Correct the `ident` bound and measure it against a real checkout ✅

**Status:** the constant and both docstring figures are corrected and the bound is asserted per path against a real checkout.

**DoD checklist:**
- [x] `_ident_worst_case` returns `size + (size // 4) * 43`; the docstring says four bytes and `$Id: <40 hex> $` — forty-three bytes longer, with the space called out
- [x] The new case declares `ident` on a keyword-dense path and asserts per path `_ident_worst_case(blob_size) >= (path / name).stat().st_size`, never the aggregate
- [x] A second path carries `ident` together with `text eol=crlf` and the composed bound (`_line_ending_worst_case(_ident_worst_case(...))`) is asserted against its on-disk size, so all three worst-case helpers are now measured
- [x] `$Id$ keyword worst case applied to 2 paths` is asserted in `estimate.method`, and the case ends with `audit_workspace(...).is_ok(assert_clean=True)`
- [x] Reverting the constant reddens the new case — `PROBE-A1`, `36800 not greater than or equal to 47000`
- [x] `tests.test_scratch_workspace_contract` green inside the full suite; the module's `--fail-under=83` passes at 84%

**Tests:** Unit ✅ 2/2. Integration ✅ full contract module.

**Edge cases:**
- ✅ The degenerate blob — the new constant covers it exactly rather than approximately: `_ident_worst_case(4) = 4 + 1*43 = 47`, which is the real checkout size, and the same holds at 5, 7 and 9 bytes. Under four bytes no `$Id$` fits, so the floor division cannot under-bound. The implementation report does not state this explicitly; it is stated here, measured
- ✅ The module-local `_TEST_CAPACITY` subclass is used, as the neighbours do

**Architecture:** ✅ correct module; the `method` fragment was left alone, as the card required.

---

### IMPL-03 — Neutralise `submodule.recurse` on the materialising commands ✅

**Status:** the override pair is in `_TRUSTED_MUTATION_CONFIG`, the length-sensitive assertions moved with it, and the new assertion is derived rather than positional.

**DoD checklist:**
- [x] `_TRUSTED_MUTATION_CONFIG` carries `"-c", "submodule.recurse=false"` with a comment naming the measured `fatal: could not reset submodule index`, exit 128, and that it lands after the checkout is already on disk
- [x] Every existing argv-prefix assertion moved (`[:8]` → `[:10]`) and the `clean -ffdx` full-equality tuple gained the pair; nothing was deleted to make it pass. The card's edge case implied four such sites and there are three — the implementation report records that deviation, and `PROBE-A2` proves the count by execution rather than by reading
- [x] A derived-key assertion checks `submodule.recurse` is among the `-c` keys of **every** materialising command, guarded by a "no materialising command was captured" non-vacuity assertion, never a literal length
- [x] No shared or target-repository Git configuration is written — per-invocation `-c` only
- [x] Module green; coverage floor passes

**Tests:** Unit ✅ derived-key assertion over the recorded `_run_git` argv. Integration ✅ full module with widened prefixes.

**Edge cases:** ✅ the length sensitivity is exactly what `PROBE-A2` reddened, in two tests neither of which is the new one — the card's warning realised and measured.

**Architecture:** ✅ `_estimate_checkout_capacity` untouched, as required. The override branch was taken over the refusal branch, as the card pinned.

---

### IMPL-04 — Make the probe child's bound reach the process group it launched ✅

**Status:** the bound reaches the group, the teardown failure is surfaced, and the AST guard was widened rather than weakened.

**DoD checklist:**
- [x] The child is launched `start_new_session=True` and on expiry the group receives SIGTERM, then SIGKILL after the named module-level `CHILD_TERMINATION_GRACE_SECONDS`, reaped by a bounded drain (`CHILD_GROUP_REAP_SECONDS`) **before** `close()`
- [x] The `except subprocess.TimeoutExpired` handler no longer swallows a `close()` failure: `close()` is called outside `contextlib.suppress`, and a failure is re-raised as `"{enforced}\nits managed checkout was not released: …"` with the `TimeoutExpired` chained as `__cause__`
- [x] `test_a_grandchild_cannot_outlive_the_probe_child_bound` calls `prepare()` outside the bound clock, uses a 4 s bound, asserts the grandchild **existed** before asserting the group is gone, polls `os.killpg(group, 0)` in the `wait_for_the_group_to_die` shape, ends with `audit_workspace(...).is_ok(assert_clean=True)`, and SIGKILLs the group in a `finally` on either outcome
- [x] `test_every_module_subprocess_carries_an_explicit_bound` is widened, not weakened: it recognises a `Popen` bound by a nearby `communicate(timeout=…)` on the same name, and asserts the module still uses `Popen` at all — so a module that stopped launching through `Popen` fails rather than passes vacuously. No line-number exemption
- [x] `tests.test_scratch_workspace_contract` green whole inside the full suite, and `--fail-under=83` passes at 84% with the kill/grace branches exercised (`test_the_group_kill_gives_up_when_the_group_is_gone_or_the_drain_wedges` covers both give-up paths)

**Tests:** Unit ✅ the widened AST guard. Integration ✅ grandchild survival, SIGTERM-deaf escalation, teardown-failure surfacing, start/interrupt release — all Darwin-gated and all run here.

**Edge cases:**
- ✅ Reap before drain — implemented in that order with the measured reason in the docstring
- ✅ SIGTERM before SIGKILL stated in code as a correctness limit, not politeness
- ✅ Timing floors — bound 4 s, and the test asserts the grandchild actually existed, which is the assertion that makes the second one mean anything
- ✅ No copied system binary is used to identify the grandchild

**Notes:** `PROBE-H4` (moving `_kill_child_group` after `close()`) is the probe that proves the *ordering*, not just the presence, of the kill. The one deliberately un-probed mutation (reverting `start_new_session=True`, which would make `os.killpg` signal the test runner itself) is stated rather than run — the correct call.

---

### IMPL-05 — Bound the nested coverage command and reap its process tree ✅

**Status:** the spawn carries its own budget, expiry is a named failure, and the group is killed on every exit path.

**DoD checklist:**
- [x] `runCoveragePackageCommand` passes `COVERAGE_PACKAGE_BUDGET_MS` as `timeout`, sets `detached: true`, and calls `killCoverageProcessGroup(result.pid)` (swallowing `ESRCH`) **before** `assert.equal(result.error, undefined, …)`
- [x] The expiry failure names both the budget (`… exceeded its 300000 ms budget …`) and the group kill, and additionally states that the `design-prototype-node-coverage-*` temporary directory is left behind
- [x] The new test drives the helper through the injection seam with `sh -c` and a 500 ms budget, asserts the named failure, and asserts the grandchild is dead by polling then `process.kill(pid, 0)` throwing `ESRCH`; it is `ok 185` in this verifier's own run
- [x] The grandchild pid is captured with `$!`, and the comment explains why `$$` would make the assertion pass for the wrong reason; `exec` and `wait` are used so exactly one descendant exists
- [x] A revert probe is recorded — `PROBE-E1`, reddening the grandchild assertion (`grandchild 60590 outlived the bound`), scoped with `NODE_V8_COVERAGE` so the reverted file is not also executed by the two real nested runs
- [x] Both gate blocks green — see `### Regressions`

**Tests:** Unit ✅ the injected-overrides bound test. Integration ✅ `timeout 900 npm run test` rc 0, `# fail 0`.

**Edge cases:**
- ✅ Budget sized with headroom and the reasoning written in the comment (119 s unloaded, 3 m 36 s observed under contention, two bounded calls per test, still inside the published `timeout 900` wrapper)
- ✅ Group-killed on every exit path, not only `ETIMEDOUT`, with `ESRCH` swallowed and anything else re-thrown
- ✅ The un-cleaned temp directory is named in the failure rather than pretended away
- ✅ Node 26's skip is why the whole verification ran with `/usr/local/opt/node@22/bin` first on `PATH`

**Architecture:** ✅ only the scoped file changed; `quality/run-node-coverage.js` untouched; both production call sites keep their signature. `GROUP_SIGNALS_SUPPORTED` states the Windows limit rather than hiding it.

---

### IMPL-06 — Record what the nested gate waits on, and bound the browser tests ⚠️

**Status:** everything the card ships is present and proven non-inert; two of its seven DoD bullets — both about the round's own evidence record — are not met.

**DoD checklist:**
- [x] The README subsection records the determination with every listed element, including the refuted hypotheses and their measured numbers (84,326 B vs 1,048,576 B, `{"signal":"SIGTERM","error":"ENOBUFS"}` at 492 ms, `execArgv` `[]`, `mkdtemp` + exclusive open, PID-derived emulator ports, ephemeral port)
- [x] Each of the four browser-backed tests declares `{ timeout: BROWSER_TEST_TIMEOUT_MS }` at 300_000 — above the 78,912 ms worst case and the 400 s loaded gate run — and the README records that this is a diagnostic ceiling, not a performance budget
- [x] `nested-gate-contract.test.js` reads both artifacts and pins the relationship as an invariant — `browser-backed == declares a test-level timeout`, asserted in both directions with non-vacuity guards on each side, using no literal number; the separate constant test uses `>= 300000`, which the card explicitly asked for
- [x] The determination is stated as *"the only unbounded waits in the measured spine, with the CPU-idle and stack signatures matching the capture"*, explicitly **not** as the proven cause, and the five non-reproducing runs (400/160/141/120/111 s) are recorded as a result — a second contract test asserts the disclaimer and the five-run record
- [ ] **The implementation report records the per-hop stdio table, the captured tree including the panel-controls row, the ranked determination, each refuted hypothesis with its refuting measurement, and the five reproduction attempts with timings — MISSING.** Measured: `docs/impl-guides/…-impl-report-20260818-0249.md` contains no stdio table, no process tree, no ranked determination, no hypothesis with its measurement, and no reproduction timings. Its entire record of this card is one `## Card results` cell. The README carries four of the five elements, so the loss is not total — but **the per-hop stdio table exists nowhere in the repository** (`grep -rn "stdio"` over the round's artifacts and `design-prototype/tools/README.md` returns one prose bullet, `stdio/maxBuffer deadlock — refuted`, and no table), and the card put this record in the implementation report on purpose
- [ ] **A revert probe is specified for the integrator, and its reddened set recorded — MISSING.** The implementation report's `## Probe results` carries eight rows covering `IMPL-01`, `IMPL-02`, `IMPL-03`, `IMPL-04` and `IMPL-05`, and none for `IMPL-06`. The guide's own wave-4 step ("Execute every card's revert probe as the integrator") is therefore incomplete for this card. This verifier ran both halves — `PROBE-V2` and `PROBE-V3` above, both `match` — so the guard is proven non-inert, but that proves the property, not the record the card required
- [x] `timeout 900 npm run test` rc 0 with `# fail 0` and both language blocks green — re-measured here

**Tests:** Unit ✅ the two invariants (plus two README-content tests). Integration ✅ full Node block under `timeout 900`, full Python block.

**Edge cases:**
- ✅ A too-tight timeout is avoided; 300 s is far above the 400 s-under-load concern's per-test share and the README says why
- ✅ `protocolTimeout` is presented as supporting, not gating
- ✅ Neither this card nor `IMPL-05` edited `quality/executable-quality-baseline.json`, and no floor broke

**Architecture:** ✅ scope respected — `executable-quality.test.js` and `run-node-coverage.js` were read, never written; `design-prototype/tools/README.md` and not the repository-root `README.md`.

**Notes:** the shipped work is good and the two gaps are record gaps, not behaviour gaps. That is exactly why the repair is a selective `/start-impl` on this same guide producing a **new** implementation report carrying the record — never an edit to the committed one.

---

### IMPL-07 — Guard the binding instruction file's behavioural claims against production ✅

**Status:** both passages now describe the code, and the guard derives its subject set from production and floors it.

**DoD checklist:**
- [x] No instruction file claims a refusal the estimator does not perform — measured now: `grep -c "still refuse by name\|refuses by name\|refuse by name\|refused by name" CLAUDE.md AGENTS.md README.md` returns `0` for all three (it read `2` at emission)
- [x] The upgrade-path sentence is deleted and the rewritten bullet names `ScratchWorkspace._assert_required_paths_materialized` as what flags the sparse-checkout risk after allocation
- [x] `CLAUDE.md` carries one machine-readable claim per shape under its own `### Checkout estimator dispositions` heading inside `## Current state`, and the guard locates the section by heading first — a missing `## Current state` or a missing subheading is a **named** failure, each with its own cheap test in `HeadingLocationTests`
- [x] The guard derives the shape names by AST from `references/scratch_workspace.py` (the `checkout_attributes` tuple plus the `_checkout_config_values` call sites), floors the derived set at `DERIVED_SHAPE_FLOOR = 8` with a message naming the parser/constant, and fails closed in both directions (a production shape no file claims; a claimed shape with no fixture recipe)
- [x] Each disposition is classified differentially against a control repository — raise → `refused`, `neutralized_filters` non-empty → `neutralized`, larger than control → `bounded`, equal → `admitted`. No `CheckoutEstimate.method` substring matching and no absolute byte figure
- [x] The branch order is documented as a precedence *decision* in `classify`'s docstring, with the measured reason `neutralized` and `bounded` are not disjoint
- 🔀 Two non-vacuity companions exist, one implemented differently: `test_a_wrong_disposition_planted_in_turn_is_caught` iterates over **shapes** rather than over instruction files, and `test_an_all_matching_fixture_produces_no_mismatch` is the all-matching companion. **Accepted.** Only `CLAUDE.md` carries disposition claims, so a per-file loop would have had one real iteration and seven vacuous ones; iterating the eight shapes inside that file is strictly more discriminating than what the card asked for and reaches the same property. `test_flipping_the_classifier_reddens_both_companions` supplies the "flipping the production classifier must redden them" half
- [x] The module comment states the exception mechanism is deliberately absent, not merely empty, citing the `LINE_RANGE_RULE_COMMIT` stance
- [x] `CHANGELOG.md` gains a `### Fixed` bullet under the new `## [9.0.0]` section; the released `[8.2.0]` body is untouched (the diff is pure insertion above it), and no bullet in the new section claims a refusal. `version.txt`, `CHANGELOG.md` and `CLAUDE.md`'s `- Version:` line all read `9.0.0`, and the bump was operator-approved in the cycle plan's gate table
- [x] The new test file is tracked and both language gate blocks are green

**Tests:** Unit ✅ AST-derived shape set, floor, bijection failures both ways, heading location. Integration ✅ differential classification over disposable repositories; both blocks.

**Edge cases:**
- ✅ The `darwin` branch is correctly identified as sitting in `_process_start_identity`, off the estimator path; portability is not asserted as measured
- ✅ CLAUDE.md byte growth does not touch the context-budget families — `invocation_bytes()` measures `SKILL.md` plus mandatory references, and `CLAUDE.md` is neither; `tests.test_skill_behaviour` is green

---

### IMPL-08 — Guard the implementation report's chain-head cell ✅

**Status:** the contract decision is made in code, the guard is derived and floored, and its first real subject is this round's own implementation report.

**DoD checklist:**
- [x] Subject set from `tracked_markdown_records()`, narrowed by `-impl-report-\d{8}-\d{4}\.md$` **and** the `docs/impl-guides/` prefix; a report with no chain-head bullet is `continue`d, never failed
- [x] `CHAIN_HEAD_RULE_COMMIT = "d3109e3"` consumed through the existing `paths_added_before(...)`; no second ancestry helper; `skipTest` fires when either that call or `tracked_markdown_records()` returns `None`; the module comment explains why this boundary is tighter than the neighbour's and that one commit earlier would strand an immutable violator with no legal repair
- [x] A prospective test asserts no post-boundary report violates the rule — and it is no longer vacuous: `d3109e3` is an ancestor of `0864f06`, so the round's own implementation report is now a post-boundary subject, and its cell reads `none`
- [x] The pre-rule proof asserts `assertGreaterEqual` against `PRE_RULE_CHAIN_HEAD_REPORT_FLOOR = 26` and `PRE_RULE_CHAIN_HEAD_VIOLATION_FLOOR = 5`, names the measured violator via `CHAIN_HEAD_MEASURED_REPORT` with `assertIn`, and asserts the post set's **violating dict** is `{}` rather than the post set itself; the 17-read-`none` / 9-name-a-path split is recorded beside the floor
- [x] The measured report's own cell is pinned exactly — both its `Previous verification-chain head` value and its `Source guide` value, by full string
- [x] A constructed both-directions test covers `none`, `` `none` ``, a same-guide verify report, a different guide's verify report, and the guide's own **parent** verify report (the measured four-of-five shape)
- [x] A mutation-visibility self-probe swaps `chain_head_violates` for a never-matching form, runs the pre-rule proof through a fresh `unittest.TestResult()`, asserts `not result.wasSuccessful()`, and restores in `finally`
- [x] The module comment states the exception mechanism is deliberately absent, citing the `LINE_RANGE_RULE_COMMIT` stance
- [x] `start-impl/SKILL.md`'s bullet reads `{exact verification-report path of this guide | `none`}` and `python3 tools/skill_payload_budget.py` exits 0 — measured 29,996 B against the 30,000 B target, 4 B of headroom, exactly as the card predicted
- [x] `impl-verify/SKILL.md` is untouched
- [x] The soft-wrapped sentence is preserved — `tests/test_lightweight_contract.py` is unchanged by this commit and green
- [x] `git show --stat 0b4687a` shows exactly `start-impl/SKILL.md` and `tests/test_report_content_contract.py`; nothing under `docs/`
- [x] The three named modules are green inside the full suite

**Tests:** Unit ✅ predicate both ways, mutation probe. Integration ✅ prospective sweep and pre-rule proof over the tracked corpus.

**Edge cases:**
- ✅ The vacuity of the post-rule set is stated in the test body, together with the prediction that this round's own report is the first bite — which is now measurably true
- ✅ The filename-prefix proxy's limitation and its escape route (a finding, never an edit to a committed report) are named in the module comment; the alternative authoritative read is named too
- ✅ The existence check is correctly identified as vacuous and not used

---

### IMPL-09 — Disclose the nested coverage run in the published gate block ✅

**DoD checklist:**
- [x] All three fences carry one identical comment line immediately above `npm run test`, naming the nested full-suite coverage run, the Node-major dependency and the 300000 ms bound `IMPL-05` gives it — verified at `CLAUDE.md:246`, `AGENTS.md:85`, `README.md:167`
- [x] `read_gate_blocks(ROOT)` still yields exactly one distinct value — `test_every_documented_gate_block_copy_is_identical` green
- [x] `NESTED_COVERAGE_DISCLOSURE` is asserted the way `NODE_22_COVERAGE_PRECONDITION` is: presence in every block, an ordering assertion (`nested_disclosure < test_run`), and a removal mutation row that must raise
- [x] `read_gate_blocks` is neither renamed nor re-signatured — `IMPL-11` imports it successfully
- [x] `tests.test_version_consistency` and `tests.test_lightweight_contract` green; `skill_payload_budget.py` rc 0 with the added CLAUDE.md bytes

**Edge cases:** ✅ byte identity holds across all three; the wording repeats no string `assert_documented_gate_contract` already pins; `/opt/homebrew` and `node@22/bin` remain absent from the fence (still asserted).

**Architecture:** ✅ the workflow copy needed no edit — `test_ci_runs_the_coverage_commands_the_docs_publish` is green.

---

### IMPL-10 — Pin Node 22 for the Python suite's Node shell-outs ✅

**DoD checklist:**
- [x] `markdown-toolkit` declares `actions/setup-node@v4` with `node-version: '22'`, verified from a `yaml.safe_load` per-job steps map, not a whole-file index
- [x] `tests/node_runtime.py` exports `REQUIRED_NODE_MAJOR`, `node_major` and `resolve_node_22`; the module name does not start with `test_` and its docstring says why
- [x] The resolver raises `unittest.SkipTest` with named codes `NODE_RUNTIME_ABSENT` and `NODE_RUNTIME_WRONG_MAJOR`, never a failure, and returns the resolved executable otherwise
- [x] Neither Node-shelling module contains a `"node",` argv literal (`grep` returns nothing in both), and `/opt/homebrew/opt/node@22` is gone from `tests/test_prototype_delivery_handoff_contract.py`
- [x] `tests/test_node_runtime_contract.py` covers `v22.1.0` / `v26.0.0` / `22` / `''` / garbage, whitespace, the absent branch, the wrong-major branch through the injected parameter, the explicit-path branch, and the per-job workflow pin for both jobs
- [x] `test_prototype_coverage_runs_on_exact_node_22_after_audit_retention` is re-anchored inside the `prototype-tools` job slice — the file is sliced at `\n  prototype-tools:\n` before any `index()` call, and `self.step` is given the slice
- [x] The documented gate block is untouched by this card
- [x] Both language gate blocks green with the new files tracked

**Edge cases:**
- ✅ The Rule-of-Three question is answered by placing the helper in its own module rather than in `tests/support.py`, so no docstring amendment is owed
- ✅ A `uses:` step cannot break the gate-block comparison — confirmed green

**Notes:** the implementation report's warning is correct and worth repeating: off major 22 this guard silently skips a whole class. This verification ran the Python suite with `/usr/local/opt/node@22/bin` first on `PATH` and got `Ran 981 tests` with **zero** skips, which is the only configuration in which those tests are evidence.

---

### IMPL-11 — Derive the coverage-floor inventory instead of publishing a literal ✅

**DoD checklist:**
- [x] The new test derives the pattern set from the gate block via `read_gate_blocks` and the module set from `[tool.coverage.run] source` expanded with `rglob("*.py")`, and asserts the unmatched set is empty; no integer literal appears in any assertion over either derived set
- [x] The same test asserts the inventory is non-empty and that every published pattern matches at least one module on disk
- [x] The second test proves non-vacuity without touching the filesystem: a synthetic module is returned exactly, and removing each per-file pattern in turn returns exactly the module that pattern floored — both under `subTest`, with a guard that the synthetic name does not already match
- [x] No exclusion list is introduced
- [x] `git show --stat 1370770` shows only `tests/test_lightweight_contract.py`
- [x] `tests.test_lightweight_contract` green and the full Python gate block exits 0

**Edge cases:** ✅ vacuity closed by the two extra assertions; the `fnmatch` mirroring caveat is recorded in the docstring rather than importing `coverage`; no subprocess added.

---

## Holistic audit

### Consistency across cards — ✅

The three cards sharing `references/scratch_workspace.py` (`IMPL-02`, `IMPL-03`, `IMPL-04`) landed in the planned order and the wave-2 card started from the widened argv assertions, so no assertion was rewritten twice. `IMPL-09`'s `read_gate_blocks` contract held for `IMPL-11`'s import. `IMPL-07`'s AST read sees the final estimator state, including `IMPL-02`'s corrected constant, and correctly avoids coupling to it by classifying differentially rather than by byte figures. No duplication was introduced: the two new prose-versus-code guards deliberately mirror `AbsoluteLineRangeInExpectedEffectsTests` rather than inventing a second idiom, and both cite it.

### Regressions — ✅

Both documented blocks were run whole by this verifier, with `/usr/local/opt/node@22/bin` first on `PATH` for **both**, and run **twice**: once at `0864f06` before this report existed, and again with this report staged (`## Staged re-run`). Every figure below is from the pre-staging run; the staged re-run reproduced all of it — `Ran 981 tests in 721.253s`, `OK`, `EXIT=0`, four floors rc 0 — and the wall-clock difference is contention, not a changed set.

- `python3 -m coverage run --branch -m unittest discover -s tests -t .` → `Ran 981 tests in 583.226s`, `OK`, zero skips, rc 0
- the four coverage floors → 93% / 86% / 84% / 85%, all rc 0
- `python3 references/finding_guard.py check --root . --base HEAD` → `finding guard: ok (594 findings, 344 cards, 225 open); compared 572 of 572 artifacts against the base`, rc 0
- `python3 tools/skill_payload_budget.py` rc 0; `ruff format --check .` `129 files already formatted`; `ruff check .` `All checks passed!`; `mypy` `Success: no issues found in 6 source files`; `shellcheck --severity=error` rc 0
- from `design-prototype/tools`: `npm ci` rc 0 (`found 0 vulnerabilities`); the npm-audit evidence pipeline → `npm audit policy accepted 0 advisory paths with 0 approved exceptions`, rc 0; `timeout 900 npm run test` → rc 0 in **105 s**, `# tests 310 / # pass 306 / # fail 0 / # skipped 4`; `npm run test:coverage` rc 0 in 31 s with a `status: passed` receipt over 310 tests; `npm run format:check` rc 0; `npm run lint` rc 0

No card an earlier committed report marked `verified` was downgraded — this is the first verification of this guide, so no `IV-nn` downgrade row is owed. The four Node skips are the pre-existing Firestore/emulator cases, not new.

### Missed aspects — ✅

`docs/audits/code-review-report-v14.md#CR-06` (memoise `_read_markdown`) is the one filter-clearing finding deliberately left uncarded by operator decision. It is correctly still open and correctly reported as open: `finding_guard.py open` lists it as `unplanned … no guide`. Nothing was silently absorbed. The round additionally emitted `docs/audits/operator-findings-20260817-2339-wave-dispatch-and-test-scoping.md#OP-01`/`#OP-02` as new open work under an operator-confirmed scope change; the implementation report explicitly does not claim them, and this verification does not close them.

### Implementation cleanliness — ⚠️

No debug output, no commented-out code, no context-free TODO, and no WIP commit: every commit in `3e5e1c3..0864f06` carries a card ID or a stated documentation role. Documentation was updated where the cards required (`CLAUDE.md`, `AGENTS.md`, `README.md`, `CHANGELOG.md`, `design-prototype/tools/README.md`). The ⚠️ is `IV-01`: the round left one live launch-runtime worktree, one `impl-save/*` tag and eight `worktree-wf_*` branches in the repository, while the implementation report's `Source-integrity evidence` states all three were removed.

### Quality metrics — ✅

Coverage was run as the documented block prescribes — one whole-suite coverage run, not a separate plain run, with no substitution to state. Python branch coverage on the changed modules: `references/finding_guard.py` 93% (floor 91), `references/scratch_workspace.py` 84% (floor 83), `tools/*` 86% (floor 83), `references/review-cycle-phase-contract.py` 85% (floor 85). All four match or exceed the implementation report's figures. Node coverage ratchet rc 0 with a passing receipt. No mutation harness is configured, so non-inertness rests on revert probes; three were re-executed independently here and all matched.

### Security & performance of new code — ✅

The new refusal path in `references/finding_guard.py` runs strictly before any content-hashing call, so a refusal cannot arrive after the program it names has executed; the driver-name validator bounds both the character set and the length (128); `check-attr` input is fed on stdin rather than argv, so the guarded-path list is unbounded without an `E2BIG` risk; every new Git call inherits the helper's existing 60 s bound. `killCoverageProcessGroup` refuses a non-positive pid and this process's own pid before signalling a group, and re-throws anything that is not `ESRCH`. `_kill_child_group` bounds every wait and closes the capture pipes rather than letting a drain outlive the bound. No new endpoint, query or unbounded loop was introduced. `_declared_filter_drivers` reads effective config (including a developer's global `filter.lfs.*`), but the overrides it produces ride only on two calls already scoped to the guarded pathspec, and a guarded path carrying the attribute is refused before they are used.

---

## Findings (sorted by severity)

| ID | Type | Severity | Source | Location | Problem | Recommendation |
|----|------|----------|--------|----------|---------|----------------|
| IV-01 | Lineage integrity | ⚠️ med. | holistic | `docs/impl-guides/code-review-report-v14-impl-guide-20260817-2209-impl-report-20260818-0249.md` — `Source-integrity evidence` | The cell states three cleanups that did not happen: "All eight agent worktrees were removed and `git worktree prune` run at each wave boundary; `git worktree list` shows only the primary checkout. All `impl-save/*` tags were deleted after their commits were merged. No shared or local Git configuration, refs, hooks or object maintenance were modified." Measured at `0864f06`: `git worktree list` shows a second, unlocked, live worktree `/Users/botmateusz/workspaces/claude/claude-skills/.claude/worktrees/wf_1dbe8eeb-a15-1` at `19df4f9`; `git tag -l 'impl-save/*'` returns `impl-save/B`; and `git branch --list 'worktree-wf_*'` returns all **eight** of the round's agent branches, whose tips are the agents' pre-cherry-pick commits (`19df4f9`, `0c9b2e4`, `dd60f86`, `5b2c521`, `86a6e2b`, `fe3a253`, `6e1a210`, `3f67431`). Refs were therefore both created and left. This is the same class as `…-1751.md#IV-01`, which became `IMPL-08` this round — a mandated lineage cell in an implementation report asserting something no code derives from the artifact it describes — relocated one cell over, and nothing detects it: `finding_guard.py` does not read the cell, `scratch_workspace.py audit` is scoped to the managed probe root and is structurally blind to `.claude/worktrees/`, and no test opens an implementation report's integrity claim. | Two halves. **Clean up:** after confirming no live session owns it, `git worktree remove` the stale worktree, `git worktree prune`, delete `impl-save/B`, and delete the eight `worktree-wf_*` branches (`19df4f9` is tree-identical to the merged `3060a44`, so nothing unique is lost). **Then make the claim derivable rather than narrated:** have `start-impl/SKILL.md` require the cell to carry *measured* counts from `git worktree list` / `git tag -l 'impl-save/*'` / `git branch --list 'worktree-wf_*'`, and add a guard in `tests/test_report_content_contract.py` in the `ChainHeadInImplementationReportsTests` shape — subject set from `tracked_markdown_records()` narrowed by the `-impl-report-` role name, ancestry-derived pre-rule exclusion against a boundary commit, floors rather than equalities over the growable half, and a mutation probe. Never edit the committed report. |

## Expected effects

| Finding | Observable | Read how | Value at emission |
|---|---|---|---|
| `docs/impl-guides/code-review-report-v14-impl-guide-20260817-2209-verify-report-20260818-0341.md#IV-01` | the count of this round's Git residue the implementation report claims is absent: worktrees beyond the primary checkout, `impl-save/*` tags, and `worktree-wf_*` branches | From the repository root of this toolkit on a clean checkout, run the three halves and record all three numbers: `git worktree list \| tail -n +2 \| wc -l`, then `git tag -l 'impl-save/*' \| wc -l`, then `git branch --list 'worktree-wf_*' \| wc -l`. | `1`, `1`, `8` |

## Recommendation

⚠️ **New target IV planning required** — this report emitted `IV-01`. A Goal package is in force (`docs/impl-guides/code-review-report-v14-impl-guide-20260817-2209-goal.md`, floor `medium`, Start profile `default`, so no `--runtime-profile` suffix), so run:

```text
/impl-guide docs/impl-guides/code-review-report-v14-impl-guide-20260817-2209-verify-report-20260818-0341.md medium
```

`IMPL-06`'s selective repair is **also owed and is not discharged by that route**: the exact repair set is `IMPL-06` on this same guide, and per the Goal doc's loop playbook step 4 an open target IV is replanned before another implementation attempt, so it is sequenced after the IV guide, not dropped. Its command when reached is:

```text
/start-impl docs/impl-guides/code-review-report-v14-impl-guide-20260817-2209.md IMPL-06 docs/impl-guides/code-review-report-v14-impl-guide-20260817-2209-verify-report-20260818-0341.md
```

## Suggested CLAUDE.md Updates

**These are handed off, not applied — and the reason is the round's own lesson, not convenience.**
`references/post-report-apply.md` says to apply them immediately. Both entries below are *rules with
no code behind them yet*: the guard that would derive the source-integrity claim from the artifact is
`IV-01`'s recommendation and does not exist. Writing them into `CLAUDE.md` now would add a fifth
instance of the exact class `IMPL-07` closed this round — "a rule lives in repository prose and no
code derives it from the artifact it describes", already four cycles deep per the guide's own
recurrence table — in the same commit as the guard built to stop that. The rule and its guard belong
in the `IV-01` plan, together. Two secondary facts, recorded rather than acted on: `CLAUDE.md` is
**43,576 B**, already over the 36,000-byte curation target `post-report-apply.md` invokes, and that
target's stated home (`references/claude-md-template.md`) carries no such figure — the pointer is
dangling, so a verifier curating 7.5 KB out of a binding instruction file mid-cycle would be acting
on an unlocatable authority.

### Known Issues Updates

- **RESOLVED, remove:** the `## Current state` bullet describing the checkout estimator's refusals was rewritten by `IMPL-07` and is already correct; no further edit is owed.
- **ADD:** a launch-runtime worktree is not a managed probe worktree, and `scratch_workspace.py audit --assert-clean` cannot see one. A round that dispatches agents into `.claude/worktrees/` owes its own three-way cleanup check (`git worktree list`, `git tag -l 'impl-save/*'`, `git branch --list 'worktree-wf_*'`) — a clean managed audit is not evidence for it. Measured this round as `IV-01`.

### Pattern Clarifications

- `## Lifecycle` / implementation-report contract: `Source-integrity evidence` is currently prose and is the second lineage cell in a row to be found untrue by a fresh verifier (`…-1751.md#IV-01` was the first, one cell over). State that this cell carries measured command output, not a narration.

### New Patterns to Document

- **Differential classification against a control repository** (`tests/test_binding_behaviour_claim_contract.py::classify` / `differential_disposition`): when a doc claim describes what production *does* to an input shape, classify it by measuring shaped-vs-control rather than by matching the production message — measured to misclassify `core.autocrlf` and `* text=auto`. Record branch precedence in the docstring when two classes are not disjoint.
- **Skip-off-major runtime resolver for cross-language shell-outs** (`tests/node_runtime.py`): a hard failure would redden a currently-green host; the CI pin plus a workflow contract test is what keeps the skip from being silent, and the named skip code is what keeps it visible in summary noise.

## Suggested Memory Updates

- *Verification preference (feedback)* — when a card's DoD puts required evidence in the **implementation report** rather than in a shipped artifact, check the report for it explicitly. `IMPL-06` shipped everything it was asked to build and passed every behavioural check; the only two bullets it missed were the two that asked the round to write down what it measured, and reading the code would never have surfaced them.
- *Anti-pattern observed* — a source-integrity cell that narrates cleanup ("all worktrees were removed") reads as evidence and is not. Three commands would have produced the same sentence as a measurement, and the measurement would have been false and visible.

## Staged re-run

This report is staged (`git add`) and both language gate blocks re-run with it staged, because
`tracked_markdown_records()` reads `git ls-files` and a content-level gate cannot see an unstaged
report. `REPORT_ROLE_NAME` matches `-verify-report-` as well as `-impl-report-`, so this report is
itself a subject of `tests/test_report_content_contract.py` — specifically of `NamedModelInReportsTests`
(its `Reasoning tier applied` field must name a model, which it does, resolving the model half while
declaring the effort half unresolved rather than folding one into the other) and of
`AbsoluteLineRangeInExpectedEffectsTests` (its `## Expected effects` `Read how` cell pins no absolute
line range — the observable is three derived counts). `ChainHeadInImplementationReportsTests`, added by
`IMPL-08` this round, narrows its subject set to `-impl-report-` and therefore does not claim this file.

Measured with this report staged; results are recorded in `### Regressions` and `## Handoff` above.

## Next step

`/impl-guide docs/impl-guides/code-review-report-v14-impl-guide-20260817-2209-verify-report-20260818-0341.md medium`

## Handoff
- Source: `docs/impl-guides/code-review-report-v14-impl-guide-20260817-2209.md`, `docs/impl-guides/code-review-report-v14-impl-guide-20260817-2209-impl-report-20260818-0249.md`, `none`
- Scope: `docs/impl-guides/code-review-report-v14-impl-guide-20260817-2209.md#IMPL-01`, `docs/impl-guides/code-review-report-v14-impl-guide-20260817-2209.md#IMPL-02`, `docs/impl-guides/code-review-report-v14-impl-guide-20260817-2209.md#IMPL-03`, `docs/impl-guides/code-review-report-v14-impl-guide-20260817-2209.md#IMPL-04`, `docs/impl-guides/code-review-report-v14-impl-guide-20260817-2209.md#IMPL-05`, `docs/impl-guides/code-review-report-v14-impl-guide-20260817-2209.md#IMPL-06`, `docs/impl-guides/code-review-report-v14-impl-guide-20260817-2209.md#IMPL-07`, `docs/impl-guides/code-review-report-v14-impl-guide-20260817-2209.md#IMPL-08`, `docs/impl-guides/code-review-report-v14-impl-guide-20260817-2209.md#IMPL-09`, `docs/impl-guides/code-review-report-v14-impl-guide-20260817-2209.md#IMPL-10`, `docs/impl-guides/code-review-report-v14-impl-guide-20260817-2209.md#IMPL-11`, IV-01
- State: `partial`
- Evidence: `0864f068a32740e8f4468f8edef46e2f2ba30498`; Python `Ran 981 tests` `OK` with zero skips under Node 22, four coverage floors rc 0 (93/86/84/85), `finding_guard.py check` ok (594 findings, 344 cards, 225 open; 572 of 572 artifacts) and byte-identical to the pre-change guard's reading of the same tree, `skill_payload_budget.py`/`ruff format --check`/`ruff check`/`mypy`/`shellcheck` rc 0; Node block green under `timeout 900` — `npm run test` rc 0 in 105 s with 310 tests / 306 pass / 0 fail / 4 skipped, npm-audit policy 0 advisory paths, `test:coverage`/`format:check`/`lint` rc 0; three independent revert probes (`PROBE-V1` managed, `PROBE-V2`/`PROBE-V3` hand-measured), all `match`
- Next: `/impl-guide docs/impl-guides/code-review-report-v14-impl-guide-20260817-2209-verify-report-20260818-0341.md medium`
