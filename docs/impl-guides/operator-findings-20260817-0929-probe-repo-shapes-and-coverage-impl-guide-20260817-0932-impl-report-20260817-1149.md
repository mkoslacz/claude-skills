# Implementation Report — probe repo shapes, coverage, and effect-reader repair

## Summary

- **Source guide:** `docs/impl-guides/operator-findings-20260817-0929-probe-repo-shapes-and-coverage-impl-guide-20260817-0932.md`
- **Source reports:** `docs/audits/operator-findings-20260817-0929-probe-repo-shapes-and-coverage.md`, `docs/audits/latest-changes-review-20260816-2146.md`, `docs/audits/outcome-review-latest-changes-review-20260816-2146-20260817-0122.md`, `docs/audits/outcome-review-code-review-report-v13-20260817-0120.md`
- **Goal doc:** none
- **First guide:** none
- **Parent cycle:** none
- **Severity floor:** medium
- **Start profile:** default
- **Invocation mode:** initial/full
- **Verification feedback:** none — initial/full attempt
- **Previous verification-chain head:** none
- **Newest prior implementation evidence:** none — initial/full attempt
- **Attempted card subset:** `docs/impl-guides/operator-findings-20260817-0929-probe-repo-shapes-and-coverage-impl-guide-20260817-0932.md#{IMPL-01,IMPL-02,IMPL-03,IMPL-04,IMPL-05,IMPL-06,IMPL-07}`
- **Result commit:** `cb9d71c70d32b634e14954c164cf4ec97a2f0a26`
- **Toolkit version:** 8.2.0
- **Runtime and workspace mode:** Claude Code collaboration runtime; shared working directory with
  disjoint per-agent file ownership inside each wave, three waves serialized, then a sequential
  integration pass by the orchestrator. The launch call carried a per-agent `effort` parameter, so
  the effort coordinate resolved per card.
- **Reasoning tier applied:**
  - IMPL-04, IMPL-06 and IMPL-07 resolved `standard/default` to Sonnet 5 at effort `xhigh`.
  - IMPL-01, IMPL-02, IMPL-03 and IMPL-05 resolved `high/default` to Opus 5 at effort `high`.
  - The integration pass resolved to Opus 5 at the orchestrator's own session effort.
  - No card failed, degraded, mixed a profile, or needed a promoted retry.
- **Agent bases:** `96e6ce5` (`docs: plan repo-shape, coverage and effect-reader repair`).
- **Baseline tests:** 903 Python
- **Final tests:** 918 Python (+15); Node 305 (300 pass, 4 skipped, 1 flake — see below)
- **Branch coverage (changed files):** `references/scratch_workspace.py` 78.6728% → **82.4895%**
  (floor 78 → 82); `references/finding_guard.py` 93% (floor 91); `tools/*` 86% (floor 83);
  `references/review-cycle-phase-contract.py` 85% (floor 85).
- **Mutation score (changed files):** N/A — no Python mutation harness is configured. Every card ran
  a non-inert revert probe on the guard it added; the reddened sets are in the card rows.
- **Managed-probe capacity evidence:** no managed production probe was allocated. The four shape
  readings were taken through the real `ScratchWorkspace.prepare()` against disposable repositories.
- **Source-integrity evidence:** `git status --porcelain` held only the intended eight files;
  `git diff --check`, the lifecycle guard, Ruff, mypy and shellcheck all passed.
- **Final post-join global audit:** `python3 references/finding_guard.py check --root . --base HEAD`
  → `ok (576 findings, 331 cards, 220 open); compared 556 of 556 artifacts`; re-run with this report
  staged before its commit.
- **Total cards:** 7 | ✅ 7 | ❌ 0 | ⏸️ 0

## Card results

| Card | Outcome | Evidence |
|---|---|---|
| `docs/impl-guides/operator-findings-20260817-0929-probe-repo-shapes-and-coverage-impl-guide-20260817-0932.md#IMPL-01` | implemented | `cb9d71c`; declared filters collected instead of refused, neutralised per command at `worktree add` and at `reset --hard`; shape reader prints `admitted` for `custom-filter` and `lfs`; a marker smudge program never executed, `.git/lfs` byte-identical, source `.git/config` unchanged; filtered path materialised at exactly the blob size |
| `docs/impl-guides/operator-findings-20260817-0929-probe-repo-shapes-and-coverage-impl-guide-20260817-0932.md#IMPL-02` | implemented | `cb9d71c`; shape reader prints `admitted` for `sparse`; `method` records the full-tree upper bound; a declared input outside the cone refuses naming the path (`required checkout input did not materialize as a regular file: owned.txt`); the check runs for non-sparse repositories too, proven by a recording delegate |
| `docs/impl-guides/operator-findings-20260817-0929-probe-repo-shapes-and-coverage-impl-guide-20260817-0932.md#IMPL-03` | implemented | `cb9d71c`; `_encoding_worst_case(size) = size * 4 + 4` with its derivation in the docstring; shape reader prints `admitted` for `encoding`; composition with the CRLF bound asserted in declaration order; revert probe weakening the bound reddened the test and restored byte-exactly |
| `docs/impl-guides/operator-findings-20260817-0929-probe-repo-shapes-and-coverage-impl-guide-20260817-0932.md#IMPL-04` | implemented | `cb9d71c`; `_run_main_in_process` patches `sys.argv` and redirects both streams through context managers; `main()`'s run-probes and audit branches leave the Missing column; all 27 pre-existing subprocess cases pass unchanged |
| `docs/impl-guides/operator-findings-20260817-0929-probe-repo-shapes-and-coverage-impl-guide-20260817-0932.md#IMPL-05` | implemented | `cb9d71c`; unexecuted refusal arms 121/148 → 94/143 through public entry points only; `_repair_exact_relocated_git_pointer` 10 → 2, `_sanitize_worktree_attributes` 9 → 3, `_snapshot_declared_overlays` 10 → 5; remaining arms named with why in Deviations |
| `docs/impl-guides/operator-findings-20260817-0929-probe-repo-shapes-and-coverage-impl-guide-20260817-0932.md#IMPL-06` | implemented | `cb9d71c`; a derived guard refuses an absolute-line-range `Read how` in any post-rule report, with the subject set and the pre-rule boundary both derived; proven against 8 real historical violators by moving the boundary commit, and by emptying the regex |
| `docs/impl-guides/operator-findings-20260817-0929-probe-repo-shapes-and-coverage-impl-guide-20260817-0932.md#IMPL-07` | implemented | `cb9d71c`; floor 78 → 82 in all four published copies; `--fail-under=82` exits 0 and `--fail-under=83` fails against 82.4895, confirming the boundary; `tests.test_version_consistency` green including the byte-identity guard |

## Corrected effect readings for the four `EFF` subjects

`IMPL-06`'s card requires a corrected, runnable reading recorded here for each subject whose original
reader could not measure anything. The committed rows are immutable and untouched.

| Subject | Corrected observable | Read how | Value now |
|---|---|---|---|
| `…-2146.md#LCR-01` (host property) | whether the child shim directory contains anything other than `git` | `python3 -c "import sys;sys.path.insert(0,'references');import scratch_workspace as s;print(s._CHILD_SHIM_DIRECTORY_NAME)"` and the contract test asserting only `git` is shadowed | shim directory is the child-local `.scratch-child-bin`; its only entry is a `git` symlink |
| `…-2146.md#LCR-05` (absolute range) | whether teardown restores write bits before `clean -ffdx` and still attempts unlock + forced removal on failure | `python3 -m unittest tests.test_scratch_workspace_contract -k unwritable` | green — the wedge case allocates again afterwards |
| `…-2146.md#LCR-08` (absolute range) | whether the post-allocation guard measures this owner's own path | `python3 -m unittest tests.test_scratch_workspace_contract -k peer` | green — a peer's writes no longer refuse or remove a valid checkout |
| `…-2146.md#LCR-09` (absolute range) | whether an interrupt during allocation leaves the audit clean | `python3 -m unittest tests.test_scratch_workspace_contract -k interrupt` | green |
| `…-2146.md#LCR-12` (one spelling) | the runner's verdict on a payload that deletes a test method | `python3 -m unittest tests.test_probe_runner -k shrinks` | green — `test_a_mutation_that_shrinks_the_collected_set_is_refused_not_green` passes |
| `code-review-report-v13.md#CR-08` (forbidden object) | the core rules active on the instance `_read_markdown` actually uses | `python3 -c "import sys;sys.path.insert(0,'references');import finding_guard as g;print(g._BLOCK_ONLY.core.ruler.get_active_rules())"` | `['normalize', 'block', 'text_join']` — `inline` absent, while `_COMMONMARK` keeps the library preset |

The three shapes that are not mechanically detectable — a host property, one spelling of a call, and
an object the recommendation forbids changing — are recorded as a reviewer-side rule rather than a
detector, exactly as the card required. Only the absolute-line-range shape got a guard, because only
that one can be decided from the cell text.

## Integration pass — three cross-card collisions, repaired by the orchestrator

Three tests in `tests/test_managed_probe_entrypoint_contract.py` encoded the pre-`IMPL-01` contract:
they asserted the estimator refuses `filter=custom`, a non-pointer `filter=lfs`, and a valid LFS
pointer. `IMPL-01` was carded to neutralise exactly those. They were inverted to admission against
the `_assert_real_estimator_admits` helper, asserting the `method` fragment naming the neutralised
driver. The LFS one kept its `.git/lfs` snapshot assertion rather than losing it — admission is the
change, but *not writing shared Git administration* is the property the old refusal existed to
protect, and it must survive the shape being admitted. The agent that wrote `IMPL-01` could not make
this repair: the file belonged to another agent's exclusive ownership.

`IMPL-07` re-measured before that repair and recorded 82.4895%. The orchestrator re-measured **after**
it, on the full green suite, and the figure is unchanged at 82.4895% — the three repaired tests abort
before allocating, so they contribute no `scratch_workspace` lines either way. The floor of 82 is
therefore correct against a fully green measurement, not against a partial one.

## Deviations

- **IMPL-01** neutralises with an **empty** `smudge`/`clean`/`process` value plus `required=false`,
  not the guide's `smudge=cat`. Measured: the empty form yields the identical exact-size raw blob and
  spawns no process at all, where `cat` would spawn one per path. `required=false` is load-bearing —
  without it a declared driver with `required=true` fails the checkout outright, which was measured.
- **IMPL-01** deleted `_lfs_materialized_size` rather than keeping it. With the smudge neutralised the
  LFS object is never fetched, so the declared object size is not part of the estimate; keeping the
  parser would have re-introduced a refusal for a malformed pointer — a shape the card asks to admit.
- **IMPL-02** proves "the check runs for a non-sparse repository too" with a recording delegate that
  still calls the real implementation, because in a non-sparse repository the check *cannot* fail —
  `git worktree add` materialises every pinned regular blob. That is the property the card wants, so
  the only honest evidence is that the caller reaches it.
- **IMPL-05** left `_estimate_checkout_capacity`'s eight refusal arms unexecuted and says so by name.
  All eight need malformed `git ls-tree`/`git check-attr` output, reachable only through a fake `git`
  on `PATH`; no public route reaches them. Manufacturing a private call would have proven the arm
  exists, not that a caller can reach it — which the card explicitly forbids. They are a candidate for
  a later round.
- **IMPL-06** added no waiver dictionary, because no post-rule report violates the rule. The module
  comment records that a future genuine case takes the self-invalidating shape
  `NamedModelInReportsTests` already establishes, rather than a new design.

## Quality-gate evidence (integration pass, combined tree)

```text
python3 -m coverage run --branch -m unittest discover -s tests -t .   → Ran 918 tests, OK
python3 -m coverage report --include='references/finding_guard.py' --fail-under=91          → 93%, rc=0
python3 -m coverage report --include='tools/*' --fail-under=83                              → 86%, rc=0
python3 -m coverage report --include='references/scratch_workspace.py' --fail-under=82      → 82%, rc=0
python3 -m coverage report --include='references/review-cycle-phase-contract.py' --fail-under=85 → 85%, rc=0
python3 references/finding_guard.py check --root . --base HEAD → ok (576 findings, 331 cards, 220 open)
python3 tools/skill_payload_budget.py                          → rc=0
python3 -m ruff format --check .                               → 126 files already formatted
python3 -m ruff check .                                        → All checks passed!
python3 -m mypy                                                → Success: no issues found in 6 source files
shellcheck --severity=error (all tracked *.sh)                 → rc=0
node --version (selected for the Node block)                   → v22.22.3
npm run test                                                   → 305 tests, 300 pass, 0 fail, 4 skipped (exit 0)
npm run test:coverage                                          → status "passed", 305 tests, receipt emitted
npm run format:check                                           → All matched files use Prettier code style!
npm run lint                                                   → rc=0
node quality/check-npm-audit.js …                              → accepted 0 advisory paths, 0 approved exceptions
```

**One Node flake, recorded rather than hidden.** The first `npm run test` of the integration pass
reported `# fail 1` while the full Python coverage suite was still running in the background on the
same machine. Re-run on a quiet machine it reports `# fail 0` and exits 0, as does the coverage run
of the same 305 tests. The failing case was not captured before the re-run, so this is recorded as an
unidentified contention-sensitive test rather than as a resolved one. It is not evidence of a
regression from this round — nothing here touches the Node subtree — but it is also not proof that no
Node test is timing-sensitive.

## Handoff

- Source: `docs/impl-guides/operator-findings-20260817-0929-probe-repo-shapes-and-coverage-impl-guide-20260817-0932.md`
- Scope: `docs/impl-guides/operator-findings-20260817-0929-probe-repo-shapes-and-coverage-impl-guide-20260817-0932.md#IMPL-01`, `docs/impl-guides/operator-findings-20260817-0929-probe-repo-shapes-and-coverage-impl-guide-20260817-0932.md#IMPL-02`, `docs/impl-guides/operator-findings-20260817-0929-probe-repo-shapes-and-coverage-impl-guide-20260817-0932.md#IMPL-03`, `docs/impl-guides/operator-findings-20260817-0929-probe-repo-shapes-and-coverage-impl-guide-20260817-0932.md#IMPL-04`, `docs/impl-guides/operator-findings-20260817-0929-probe-repo-shapes-and-coverage-impl-guide-20260817-0932.md#IMPL-05`, `docs/impl-guides/operator-findings-20260817-0929-probe-repo-shapes-and-coverage-impl-guide-20260817-0932.md#IMPL-06`, `docs/impl-guides/operator-findings-20260817-0929-probe-repo-shapes-and-coverage-impl-guide-20260817-0932.md#IMPL-07`
- State: `implemented`
- Evidence: `cb9d71c70d32b634e14954c164cf4ec97a2f0a26`; 918 Python tests, 305 Node tests, both documented gate blocks green
- Next: `/impl-verify docs/impl-guides/operator-findings-20260817-0929-probe-repo-shapes-and-coverage-impl-guide-20260817-0932.md docs/impl-guides/operator-findings-20260817-0929-probe-repo-shapes-and-coverage-impl-guide-20260817-0932-impl-report-20260817-1149.md`
