# Implementation Report — merged review v3 implementation guide 20260816-2154

## Summary

- **Source guide:** `docs/impl-guides/merged-review-v3-impl-guide-20260816-2154.md`
- **Source reports (ordered roots):** `docs/audits/latest-changes-review-20260816-2146.md`, `docs/audits/code-review-report-v13.md`
- **Entry projection:** `docs/audits/merged-review-v3.md`
- **Goal doc:** `docs/impl-guides/merged-review-v3-impl-guide-20260816-2154-goal.md`
- **First guide:** `docs/impl-guides/merged-review-v3-impl-guide-20260816-2154.md`
- **Parent cycle:** `docs/impl-guides/review-cycle-delivery-20260816-2154.md`
- **Severity floor:** medium
- **Start profile:** default
- **Invocation mode:** initial/full
- **Verification feedback:** none — initial/full attempt
- **Previous verification-chain head:** none
- **Newest prior implementation evidence:** none — initial/full attempt
- **Attempted card subset:** `docs/impl-guides/merged-review-v3-impl-guide-20260816-2154.md#{IMPL-01,IMPL-02,IMPL-03,IMPL-04,IMPL-05,IMPL-06,IMPL-07,IMPL-08,IMPL-09,IMPL-10,IMPL-11,IMPL-12,IMPL-13,IMPL-14,IMPL-15,IMPL-16,IMPL-17,IMPL-18,IMPL-19}`
- **Result commit:** `8fd689f0cb2f3f1062a7b6db508ea46d20047f46`
- **Toolkit version:** 8.1.1
- **Runtime and workspace mode:** Claude Code collaboration runtime; shared working directory with
  disjoint per-agent file ownership inside each guide execution wave, four waves serialized, then a
  sequential integration pass by the orchestrator. The launch call carried a per-agent `effort`
  parameter, so the effort coordinate resolved per card rather than collapsing to the orchestrator's
  session value; the multi-agent opt-in came from this cycle's active `run` directive.
- **Reasoning tier applied:**
  - IMPL-03 and IMPL-16 resolved `economy/default` to Haiku 4.5 at effort `low`.
  - IMPL-01, IMPL-02, IMPL-06, IMPL-09, IMPL-10, IMPL-11, IMPL-13, IMPL-14, IMPL-15, IMPL-17 and
    IMPL-18 resolved `standard/default` to Sonnet 5 at effort `xhigh`.
  - IMPL-04, IMPL-05, IMPL-07, IMPL-08, IMPL-12 and IMPL-19 resolved `high/default` to Opus 5 at
    effort `high`.
  - The sequential integration pass resolved to Opus 5 at the orchestrator's own session effort.
  - No card failed, degraded, mixed a profile, or needed a promoted retry, so the escalation ladder
    was never entered.
- **Agent bases:** every agent began from the recorded package baseline
  `6376c53` (`docs: plan production-repo readiness cycle from merged review v3`); waves 2–4 read the
  accumulated shared tree, and the integration pass read the combined result.
- **Baseline tests:** 874
- **Final tests:** 900 (+26 Python); Node 305 (301 pass, 4 skipped under Node 22)
- **Branch coverage (changed files):** `references/finding_guard.py` 93% (floor 91),
  `tools/*` 86% (floor 83), `references/scratch_workspace.py` 79% (new floor 78),
  `references/review-cycle-phase-contract.py` 85% (new floor 85).
- **Mutation score (changed files):** N/A — no Python mutation harness is configured. Every agent
  instead ran a non-inert revert probe on the guard it added: remove the guard, record the reddened
  set, restore, `cmp` the restore. Those sets are quoted per card below.
- **Managed-probe capacity evidence:** no managed production probe was allocated for this round. The
  probe-workspace cards are exercised by `tests/test_scratch_workspace_contract.py` and
  `tests/test_managed_probe_entrypoint_contract.py` against disposable repositories built in
  `setUp`, both green.
- **Managed-probe owner closeout:** not applicable — test-only temporary roots close inside the test.
- **Source-integrity evidence:** `git status --porcelain` held only the intended changes at commit
  time; `git diff --check`, the lifecycle guard, Ruff, mypy and shellcheck all passed.
- **Final post-join global audit:** `python3 references/finding_guard.py check --root . --base HEAD`
  → `ok (567 findings, 323 cards, 231 open); compared 546 of 546 artifacts`; re-run with this report
  staged before its commit.
- **Total cards:** 19 | ✅ 19 | ❌ 0 | ⏸️ 0
- **Cards merged (shared root cause):** none. IMPL-01…04 share one module and IMPL-05…12 share
  another, but each retains its own source effect and its own regression evidence.

## Card results

| Card | Outcome | Evidence |
|---|---|---|
| `docs/impl-guides/merged-review-v3-impl-guide-20260816-2154.md#IMPL-01` | implemented | `8fd689f`; `_HOST_GIT_CONFIG` prepended to every `_git` argv; the CR-01 repro now prints `not executed` (was `EXECUTED`); new `test_a_repository_configured_fsmonitor_never_executes` reddens when the config is dropped |
| `docs/impl-guides/merged-review-v3-impl-guide-20260816-2154.md#IMPL-02` | implemented | `8fd689f`; `HANDOFF_ITEM` widened to `^[-*+]`; the CR-02 repro prints `- True / * True / + True`; full-corpus `check` counts byte-identical before and after, proving the widening inert |
| `docs/impl-guides/merged-review-v3-impl-guide-20260816-2154.md#IMPL-03` | implemented | `8fd689f`; `_git` catches `OSError` beside `TimeoutExpired`; with `git` absent the guard prints its own ERROR line and exits 1, no traceback; the AST call-site invariant still passes |
| `docs/impl-guides/merged-review-v3-impl-guide-20260816-2154.md#IMPL-04` | implemented | `8fd689f`; a second CommonMark instance with the `inline` core rule disabled serves `_read_markdown`; corpus-equivalence test compares both instances over every tracked `*.md`; the preset-pinning test is unchanged and green |
| `docs/impl-guides/merged-review-v3-impl-guide-20260816-2154.md#IMPL-05` | implemented | `8fd689f`; `_child_environment` prepends a child-local `.scratch-child-bin/` holding only a `git` symlink instead of the whole developer `bin`; a bare `python3` probe command now reaches the suite instead of refusing `baseline-uncollected` |
| `docs/impl-guides/merged-review-v3-impl-guide-20260816-2154.md#IMPL-06` | implemented | `8fd689f`; `_registered_missing_stale_row`/`_reclaim_missing_stale_path` unlock and force-remove a row whose sole defect is `missing-or-symlinked-path` and whose lease is provably stale; live, foreign and unprovable rows still preserved |
| `docs/impl-guides/merged-review-v3-impl-guide-20260816-2154.md#IMPL-07` | implemented | `8fd689f`; owner write bits restored on the already-proven checkout before `clean -ffdx`, and unlock + forced removal still attempted on a clean failure with the registered-row re-proof retained |
| `docs/impl-guides/merged-review-v3-impl-guide-20260816-2154.md#IMPL-08` | implemented | `8fd689f`; every `subprocess.run`/`Popen` in the module now carries a `timeout=` (AST count of unbounded calls: 5 → 0); the registry lock acquires with a bounded `LOCK_NB` retry that fails closed naming the holder; `run-probes --timeout` reaches the child |
| `docs/impl-guides/merged-review-v3-impl-guide-20260816-2154.md#IMPL-09` | implemented | `8fd689f`; `_path_metadata` counts a `FileNotFoundError` as a benign concurrent delete and reserves `failed` for permission/IO failures; a deterministic concurrent-delete test covers the race |
| `docs/impl-guides/merged-review-v3-impl-guide-20260816-2154.md#IMPL-10` | implemented | `8fd689f`; the post-allocation guard measures this owner's own path, while `max_managed_bytes` and `min_free_bytes` keep reading the root-wide totals; a peer-write test reproduces the former mischarge |
| `docs/impl-guides/merged-review-v3-impl-guide-20260816-2154.md#IMPL-11` | implemented | `8fd689f`; the allocation guard widened to `except BaseException:` and `self._path` assigned as soon as `worktree add` is verified; an interrupt-during-allocation test asserts `audit --assert-clean` afterwards |
| `docs/impl-guides/merged-review-v3-impl-guide-20260816-2154.md#IMPL-12` | implemented | `8fd689f`; text/`eol`/`autocrlf` transforms bounded by a CRLF worst case and submodule entries counted as empty directories, both recorded in the estimate `method`; `working-tree-encoding`, custom filters and LFS still refuse by name; `core.sparseCheckout` now refuses by name instead of estimating a tree that never exists |
| `docs/impl-guides/merged-review-v3-impl-guide-20260816-2154.md#IMPL-13` | implemented | `8fd689f`; the macOS-only child boundary is stated in `references/review-lifecycle.md`, `start-impl/SKILL.md` and `impl-verify/SKILL.md`, and the entrypoint suite carries the platform guard its sibling already had; payload budget and context-budget tests pass |
| `docs/impl-guides/merged-review-v3-impl-guide-20260816-2154.md#IMPL-14` | implemented | `8fd689f`; `Result` carries `baseline_ran`, a probed count below the baseline's is refused rather than reported `green-control`, and the evidence table prints `ran=<probed>/<baseline>` |
| `docs/impl-guides/merged-review-v3-impl-guide-20260816-2154.md#IMPL-15` | implemented | `8fd689f`; two floor lines added byte-identically to `CLAUDE.md`, `AGENTS.md`, `README.md` and `.github/workflows/tests.yml`; both pass at the re-measured values (78 and 85); the byte-identity guard was proven load-bearing by mutating one copy |
| `docs/impl-guides/merged-review-v3-impl-guide-20260816-2154.md#IMPL-16` | implemented | `8fd689f`; `[tool.mypy] files = ["tools", "references"]`; `python3 -m mypy` now reports `Success: no issues found in 6 source files` (was 4); a `tomllib`-parsed test pins the list |
| `docs/impl-guides/merged-review-v3-impl-guide-20260816-2154.md#IMPL-17` | implemented | `8fd689f`; the exemption count and byte figures removed from `CLAUDE.md` and `README.md` in favour of naming the tool, the false `vault-review` gotcha deleted, and `outcome-review/SKILL.md`'s stale present-tense figure corrected; `grep -c '39,579 B\|29,947 B' CLAUDE.md` → 0 |
| `docs/impl-guides/merged-review-v3-impl-guide-20260816-2154.md#IMPL-18` | implemented | `8fd689f`; `finish_outcome` opens with the terminal guard the other transitions carry and `declare_success` refuses whenever `terminal_reason` is set; a test reproduces the stall → `EFFECT_PLAN` → success path and asserts it is now impossible |
| `docs/impl-guides/merged-review-v3-impl-guide-20260816-2154.md#IMPL-19` | implemented | `8fd689f`; the direct-origin arm requires `target_open_refs == exact_direct_origin_refs`; removing the six-line guard reddens 4 tests including `test_direct_origin_target_iv_refuses_an_unrelated_still_open_target_op`, restore verified byte-exact by `cmp` |

## Architectural changes

- The lossless guard now insulates itself from a target repository's Git configuration, using the
  same `core.fsmonitor=false` constant the managed-probe module already carried. The two modules that
  face third-party repositories now share one boundary rather than one having it and the other not.
- `_read_markdown` reads a second CommonMark instance with the `inline` core rule disabled. The
  library-preset pinning of `_COMMONMARK` is untouched, and a corpus-equivalence test over every
  tracked `*.md` is what makes the second instance safe.
- The managed probe child gets a child-local single-binary shim directory rather than the whole
  developer `bin` on its `PATH`. Only `git` is shadowed; the operator's own interpreter resolution is
  left alone.
- Checkout estimation moved from "refuse anything that transforms" to "bound what only changes
  materialized size, refuse only what Git metadata cannot bound". The estimate's `method` string
  carries each new bound, so the number stays auditable.
- Every subprocess in the managed-probe module is bounded, and the registry lock fails closed after a
  deadline instead of blocking forever.

## Integration pass — four cross-card collisions, all repaired by the orchestrator

Three tests in `tests/test_managed_probe_entrypoint_contract.py`
(`..._refuses_crlf_transform_...`, `..._refuses_autocrlf_config_...`, `..._refuses_submodule_...`)
encoded the pre-IMPL-12 contract: they asserted the estimator refuses exactly the shapes IMPL-12 was
carded to bound. They were inverted to `..._bounds_..._before_allocation` against a new
`_assert_real_estimator_admits` helper, which asserts admission, no refusal reason, the recorded
`method` fragment, and — the half that matters — that the estimate is never smaller than the bytes
the checkout actually put on disk. The agent that wrote IMPL-12 could not make this repair itself:
the file belonged to another agent's exclusive ownership.

`tests/test_runtime_execution_contract.py::test_active_instructions_expose_no_lower_level_probe_route`
flagged `README.md` with `clone-route`. The check joined a whole document into one string and
flagged any document that mentioned `scratch_workspace.py` anywhere *and* carried an executable
`git clone` anywhere. IMPL-15's coverage-floor line — required byte-identical in three files — put
the module name in README's quality-gates section, 76 lines from the toolkit's own install command.
The guard was narrowed to one Markdown section at a time, and its load-bearing half proven in both
directions by two new assertions: a clone beside the probe subject is still `clone-route`; a clone in
an unrelated section is not. Narrowing the scope was the fix rather than rewording README, because
the co-occurrence is legitimate and document scope could not tell the two cases apart.

## Deviations

- **IMPL-02** left out the optional half of its item 3 (erroring on a zero-field `## Handoff` under a
  `## Findings` table, with a grandfather waiver for the three committed prose documents). The card
  states that half as optional and no DoD checkbox requires it.
- **IMPL-15** floored `references/scratch_workspace.py` at **78**, not the 79 the display rounds to:
  `--fail-under` compares the exact percentage and the measured value is 78.6728, so 79 fails. The
  card's instruction to re-measure rather than copy the guide's figure is what surfaced this.
- **IMPL-15**'s DoD names a test `test_quality_gate_blocks_agree`, which does not exist under that
  name. The real guard is
  `tests.test_version_consistency.VersionConsistencyTests.test_every_documented_gate_block_copy_is_identical`,
  and it was validated against that. `CLAUDE.md` carries the same stale name in its Gotchas section;
  correcting it is not in any card's scope and remains open.
- **IMPL-19** deliberately did not add the "consider an invariant assertion that a replan never
  shrinks `target_open_refs`" item as executable code. With the precondition in place all four arms
  preserve or grow the set, so a generic post-arm shrink check would be unreachable by any test —
  which this repository's "a test you add must be able to fail" convention forbids. The invariant is
  recorded as a comment on the arm instead.
- **IMPL-01** and several other agents scoped their own gate runs to the modules covering their
  files rather than the whole block, because other agents were concurrently editing other files in
  the same checkout. The full block was run once, by the integrator, over the combined tree — which
  is what caught all four collisions above.

## Quality-gate evidence (integration pass, combined tree)

```text
python3 -m coverage run --branch -m unittest discover -s tests -t .   → Ran 900 tests, OK (298 s)
python3 -m coverage report --include='references/finding_guard.py' --fail-under=91          → 93%, rc=0
python3 -m coverage report --include='tools/*' --fail-under=83                              → 86%, rc=0
python3 -m coverage report --include='references/scratch_workspace.py' --fail-under=78      → 79%, rc=0
python3 -m coverage report --include='references/review-cycle-phase-contract.py' --fail-under=85 → 85%, rc=0
python3 references/finding_guard.py check --root . --base HEAD → ok (567 findings, 323 cards, 231 open)
python3 tools/skill_payload_budget.py                          → rc=0
python3 -m ruff format --check .                               → 126 files already formatted
python3 -m ruff check .                                        → All checks passed!
python3 -m mypy                                                → Success: no issues found in 6 source files
shellcheck --severity=error (all tracked *.sh)                 → rc=0
node --version (selected for the Node block)                   → v22.22.3
npm run test                                                   → 305 tests, 301 pass, 0 fail, 4 skipped
npm run test:coverage                                          → status "passed", 305 tests, receipt emitted
npm run format:check                                           → All matched files use Prettier code style!
npm run lint                                                   → rc=0
node quality/check-npm-audit.js …                              → accepted 0 advisory paths, 0 approved exceptions
```

Both language blocks were run over the combined tree, not per card. That is what found the
Python-side collision a Node-only run would have missed and vice versa.

## Handoff

- Source: `docs/impl-guides/merged-review-v3-impl-guide-20260816-2154.md`
- Scope: `docs/impl-guides/merged-review-v3-impl-guide-20260816-2154.md#IMPL-01`, `docs/impl-guides/merged-review-v3-impl-guide-20260816-2154.md#IMPL-02`, `docs/impl-guides/merged-review-v3-impl-guide-20260816-2154.md#IMPL-03`, `docs/impl-guides/merged-review-v3-impl-guide-20260816-2154.md#IMPL-04`, `docs/impl-guides/merged-review-v3-impl-guide-20260816-2154.md#IMPL-05`, `docs/impl-guides/merged-review-v3-impl-guide-20260816-2154.md#IMPL-06`, `docs/impl-guides/merged-review-v3-impl-guide-20260816-2154.md#IMPL-07`, `docs/impl-guides/merged-review-v3-impl-guide-20260816-2154.md#IMPL-08`, `docs/impl-guides/merged-review-v3-impl-guide-20260816-2154.md#IMPL-09`, `docs/impl-guides/merged-review-v3-impl-guide-20260816-2154.md#IMPL-10`, `docs/impl-guides/merged-review-v3-impl-guide-20260816-2154.md#IMPL-11`, `docs/impl-guides/merged-review-v3-impl-guide-20260816-2154.md#IMPL-12`, `docs/impl-guides/merged-review-v3-impl-guide-20260816-2154.md#IMPL-13`, `docs/impl-guides/merged-review-v3-impl-guide-20260816-2154.md#IMPL-14`, `docs/impl-guides/merged-review-v3-impl-guide-20260816-2154.md#IMPL-15`, `docs/impl-guides/merged-review-v3-impl-guide-20260816-2154.md#IMPL-16`, `docs/impl-guides/merged-review-v3-impl-guide-20260816-2154.md#IMPL-17`, `docs/impl-guides/merged-review-v3-impl-guide-20260816-2154.md#IMPL-18`, `docs/impl-guides/merged-review-v3-impl-guide-20260816-2154.md#IMPL-19`
- State: `implemented`
- Evidence: `8fd689f0cb2f3f1062a7b6db508ea46d20047f46`; 900 Python tests, 305 Node tests, full documented gate block green in both languages
- Next: `/impl-verify docs/impl-guides/merged-review-v3-impl-guide-20260816-2154.md docs/impl-guides/merged-review-v3-impl-guide-20260816-2154-impl-report-20260817-0035.md`
