# Implementation Verification Report — the 1721 verification findings

## Verification moment
- **Date:** 2026-08-03 20:26:08
- **Branch:** `main`
- **Commit:** `e73814a` — docs: implementation report for the expected-effect round [IMPL-1..IMPL-9]
- **Impl guide:** `docs/impl-guides/code-review-report-v10-impl-guide-20260803-1430-verify-report-20260803-1721-impl-guide-20260803-1740.md`
- **Implementation report:** `docs/impl-guides/code-review-report-v10-impl-guide-20260803-1430-verify-report-20260803-1721-impl-guide-20260803-1740-impl-report-20260803-1833.md`
- **Source reports:** `docs/impl-guides/code-review-report-v10-impl-guide-20260803-1430-verify-report-20260803-1721.md` (IV-01..IV-03), `docs/audits/code-review-report-v10.md` (CR-33)
- **Reviewer:** Claude (impl-verify skill)
- **Toolkit version:** 5.8.0

**Session independence.** Fresh session; no implementation context. Every probe below was executed
here, not read from the implementation report.

**Verification tier.** `standard` cards verified at `high` — at or above the tier each card was
implemented at, per `references/runtime-execution.md`.

**Tree drift, stated rather than hidden.** The round committed at `b7d3d5a`/`031200c`. A concurrent
session landed a second, unrelated round (`ddb6831`..`e73814a`, the expected-effect round) while this
verification was in progress, taking the suite from 209 to 232 tests. Probes 1 and 2 were measured
against the pre-drift tree (209 tests) and probes 3 and 4 against the post-drift tree (232); every
one reproduced its predicted set exactly in both worlds. The drift touched no file in any card's
scope.

## Dashboard

| Metric | Value |
|--------|-------|
| Total cards | 3 |
| ✅ Implemented | 3 (100%) |
| ⚠️ Partial | 0 |
| ❌ Not implemented | 0 |
| 🔀 Differently than plan | 0 |
| 🗑️ No longer needed | 0 |
| Total DoD points | 15 |
| DoD points met | 15 (100%) |
| Tests required | 4 shapes (unit + integration, both workstreams) |
| Tests existing | 7 new (100%) |
| Tests passing | 232 / 232 |
| Branch coverage (changed files) | `references/finding_guard.py` 93% (floor 82) |
| Mutation score (changed files) | N/A — no mutation tooling; 4 hand-built probes reproduced instead |
| New findings (holistic audit) | 0 |

## Completion score: 100%

---

## Card verification

| Card | Outcome | Evidence |
|------|---------|----------|
| `docs/impl-guides/code-review-report-v10-impl-guide-20260803-1430-verify-report-20260803-1721-impl-guide-20260803-1740.md#IMPL-1` | verified | `b7d3d5a`; independently re-measured — whole-note anchored grep hits line 36, `frontmatter_block` emits 17 lines with zero `outcome:`; revert probe at `doctor.sh:190`/`:210` reddens exactly `test_required_field_in_body_but_not_frontmatter_fails` and `test_contract3_vault_exits_non_zero_and_reads_the_manifest_version` (2/209); `doctor.sh` byte-identical to `4a32a0b` |
| `docs/impl-guides/code-review-report-v10-impl-guide-20260803-1430-verify-report-20260803-1721-impl-guide-20260803-1740.md#IMPL-2` | verified | `b7d3d5a`; behaviour-only revert of `_default_base`/`main` reddens 3 tests while both preserved-path tests stay green; `python3 -m coverage report --include='references/finding_guard.py' --fail-under=82` → 93%; `mypy` strict green |
| `docs/impl-guides/code-review-report-v10-impl-guide-20260803-1430-verify-report-20260803-1721-impl-guide-20260803-1740.md#IMPL-3` | verified | `b7d3d5a`; dropping the subcommand from `_git`'s message reddens exactly 5 tests (4 new timeout tests + `test_handles_git_subprocess_timeout`); exit 1 asserted at CLI level for both invocation shapes |

`docs/audits/code-review-report-v10.md#CR-33` is closed by `IMPL-1`, which cites it as a second
`**Source:**`. Independent evidence: the frontmatter-scoped greps at `doctor.sh:190` and `:210` are
present and unchanged, no whole-file `grep -Eq "$pattern" "$note"` remains in the file, and PROBE 1
proves the scoping is load-bearing rather than incidental — reverting it reddens the suite. That is
exactly the observable CR-33 asked for.

---

## Per-card verification

### IMPL-1 — Make the frontmatter-boundary fixture actually exercise the rule ✅

**Status:** The fixture now matches the anchored pattern in the body and omits the field from
frontmatter, and the revert probe reproduces the exact two-test blast radius the guide predicted.

**DoD checklist:**
- [x] Whole-note anchored grep succeeds **and** `frontmatter_block` emits no `outcome:` line — measured
      here: `grep -nE '^outcome: (done|partial|abandoned)$'` → `36:outcome: done`, exit 0; the
      `doctor.sh:147-153` awk emits 17 lines, `grep -c '^outcome:'` over them → 0, and the
      frontmatter-scoped anchored grep exits 1
- [x] Revert probe executed and recorded — reproduced here, exact set below
- [x] Every reddened test traceable to this fixture, none outside `tests/test_brain_memory_contract.py`
      — both reddened tests are in that module
- [x] The positive-direction test is falsifiable — `test_required_field_in_frontmatter_passes`; the
      `frontmatter_block` mutation reddens it (PROBE 2)
- [x] `brain-memory/setup/doctor.sh` byte-identical to `4a32a0b` — `git diff 4a32a0b HEAD --
      brain-memory/setup/doctor.sh` is empty
- [x] Full Python suite green; ShellCheck clean; `ruff format --check .` and `ruff check .` green

**Independent probe results:**

| # | Probe | Predicted by the implementation report | Measured here | Match |
|---|---|---|---|---|
| 1 | Restore `grep -Eq "$pattern" "$note"` at `doctor.sh:190` and `:210` | 2 failures, both named | `FAILED (failures=2)` / 209 — `test_required_field_in_body_but_not_frontmatter_fails`, `test_contract3_vault_exits_non_zero_and_reads_the_manifest_version` | ✅ exact |
| 2 | Insert `/^outcome:/ { next }` into `frontmatter_block` | 4 failures, all named | `FAILED (failures=4)` / 209 — `test_required_field_in_frontmatter_passes`, `test_valid_post_cutover_v3_note_passes`, `test_vault_on_contract_2_is_validated_against_2`, `test_contract3_vault_exits_non_zero_and_reads_the_manifest_version` | ✅ exact |

**Tests:**
- Unit: ✅ negative (`test_required_field_in_body_but_not_frontmatter_fails`) and positive
  (`test_required_field_in_frontmatter_passes`) both present and passing
- Integration: ✅ probes run against the full suite, not the module alone

**Edge cases:**
- ✅ Two-test blast radius predicted, measured, and **not** relaxed — the failing-set assertion in
  `test_contract3_vault_exits_non_zero_and_reads_the_manifest_version` is intact
- ✅ The rewritten body line sits at line 36, 17 lines below the closing `---`; confirmed by running
  `doctor.sh`'s own awk rather than by inspection

**Architecture:** ✅ Fixture and test only; production shell untouched.

### IMPL-2 — A wedged git must fail a bare `check`, not warn and pass ✅

**Status:** `_default_base` returns `(base, errors)`, `main` extends the error list and warns only
when `base is None and not base_errors`; the warn path is preserved and separately tested.

**DoD checklist:**
- [x] Bare `check` with `rev-parse` wedged prints an error naming the subcommand and exits 1 —
      `test_bare_check_fails_when_rev_parse_times_out` asserts exit 1 and
      `ERROR: git rev-parse timed out (60s)`, plus `assertNotIn("no Git HEAD to compare with")`,
      which is what makes the two paths mutually exclusive rather than merely both present
- [x] A genuinely non-Git root still warns and exits 0 —
      `test_bare_check_outside_a_work_tree_still_warns_and_passes`, green under PROBE 4
- [x] Branch coverage at or above 82 — measured **93%**
- [x] `mypy` strict green with no new `ignore`
- [x] Full suite green; ruff format/check green
- [x] `CLAUDE.md`'s `check --base` gotcha names the third case — "A *wedged* git is the third case
      and is an error, never 'no HEAD'", with the exact message and exit code

**Independent probe (PROBE 4, behaviour-only variant):** I reverted the *behaviour* while keeping the
tuple return shape, so the revert isolates the fix instead of also breaking the unit tests' unpack.
Reddens 3: `test_bare_check_fails_when_rev_parse_times_out`,
`test_bare_check_fails_when_the_head_lookup_times_out`,
`test_default_base_separates_a_timeout_from_an_absent_work_tree`. Both preserved-path tests stay
green, which is the result that distinguishes "the warn path is preserved" from "the warn path is
untested". The implementation report's variant also changed the signature and reported 2 failures +
2 errors; both variants prove the guard can fail, and the behaviour-only shape is the tighter one.

**Edge cases:**
- ✅ Both `_git` call sites covered — `test_bare_check_fails_when_the_head_lookup_times_out` wedges
  `--verify` specifically
- ✅ A non-zero `returncode` from a real git stays "no HEAD" — `if inside.returncode or
  inside.stdout.strip() != "true": return None, []` keeps the two cases apart at the branch level

**Architecture:** ✅ `_default_base` now matches `_changed_paths`' `(value, errors)` convention.

### IMPL-3 — Assert the timeout message's subcommand and its exit code ✅

**Status:** The assertion names `git diff timed out`; both invocation shapes assert exit 1 through
one in-process harness; `run_guard` is untouched.

**DoD checklist:**
- [x] The assertion names the subcommand — PROBE 3 reproduced here: mutating `_git`'s message to
      `"timed out (60s)"` reddens exactly 5 tests, `test_handles_git_subprocess_timeout` among them
- [x] Exit code 1 asserted at CLI level for both shapes — bare `check` with `rev-parse` wedged, and
      `check --base HEAD` with `diff` wedged
- [x] `run_guard`'s subprocess shape left alone — `tests/test_finding_guard.py:582-594` unchanged
- [x] Full suite green; coverage floors held; ruff and mypy green

**Edge cases:**
- ✅ `wedged_git` passes every non-git call through to the real `subprocess.run`
- ✅ `run_guard_in_process` restores `sys.argv` and redirects both streams through context managers,
  so no patched state leaks between tests

**Architecture:** ✅ Test-only; the harness is documented in `CLAUDE.md` Conventions with the reason
`run_guard` structurally cannot see a patched `subprocess.run`.

---

## Holistic audit

### Consistency across cards — ✅
The two workstreams have disjoint files. `_default_base` and `_changed_paths` now share one
`(value, errors)` convention rather than diverging. The implementation report flags the two-occurrence
pattern and correctly declines to extract a wrapper at two.

### Regressions — ✅
232/232 Python green. `finding_guard.py check --root . --base HEAD` → `ok (90 findings, 94 cards,
12 open)`. `ruff format --check .` (100 files), `ruff check .`, `mypy` strict (3 files),
`shellcheck --severity=error`, and `tools/skill_payload_budget.py` all green. No committed report was
downgraded, so no `IV-nn` regression row is owed.

### Missed aspects — ⚠️ (recorded, not a new finding)
`docs/impl-guides/…-1721.md#IV-04` remains `unplanned` and still lists in `finding_guard.py open`.
That is the guide's stated design, not an oversight: three `/impl-verify` runs on `…-1455.md`,
`…-1449.md`, `…-1441.md`, one fresh session each, in that order. They are still outstanding at
`e73814a`. IV-04 stays addressable at its existing identity, so this verification mints no duplicate.

### Implementation cleanliness — ✅
No debug code, no commented-out blocks, no untracked TODOs in the diff. `CLAUDE.md` was updated in the
same round with the third-case gotcha, the closed vacuous-guard instance, and the harness convention.

### Quality metrics — ✅
Branch coverage `references/finding_guard.py` **93%** against a floor of 82 — up from the 84% the
round inherited and above the 92% the implementation report recorded (the later round added margin).
`tools/*` 95% against a floor of 47; that 48-point window still ratchets nothing, unchanged by this
round and already carried forward as a warning.

### Security & performance of new code — ✅
No new inputs, endpoints, or unbounded loops. The 60-second `_git` timeout is unchanged; the change is
strictly about how its expiry is reported.

---

## Findings (sorted by severity)

None. All three cards satisfy their DoD under independent measurement, and all four adversarial probes
reproduce the implementation report's predictions exactly.

This report emits no `## Findings` rows, so it carries no `## Expected effects` section — per
`references/review-lifecycle.md`, the obligation binds a report to the rows it emits.

## Recommendation

✅ **Implementation complete** — all three cards verified, `CR-33` closed with independent evidence,
no critical findings. Iteration can be closed.

## Next step

`docs/impl-guides/…-1721.md#IV-04` is the only work this chain leaves open, and it is an operator
instruction rather than a card:

```bash
/impl-verify docs/impl-guides/code-review-report-v10-impl-guide-20260803-1455.md
```

then `…-1449.md`, then `…-1441.md`, one fresh session each.

## Handoff
- Source: `docs/impl-guides/code-review-report-v10-impl-guide-20260803-1430-verify-report-20260803-1721-impl-guide-20260803-1740.md`, `docs/impl-guides/code-review-report-v10-impl-guide-20260803-1430-verify-report-20260803-1721-impl-guide-20260803-1740-impl-report-20260803-1833.md`
- Scope: `docs/impl-guides/code-review-report-v10-impl-guide-20260803-1430-verify-report-20260803-1721-impl-guide-20260803-1740.md#IMPL-1`, `docs/impl-guides/code-review-report-v10-impl-guide-20260803-1430-verify-report-20260803-1721-impl-guide-20260803-1740.md#IMPL-2`, `docs/impl-guides/code-review-report-v10-impl-guide-20260803-1430-verify-report-20260803-1721-impl-guide-20260803-1740.md#IMPL-3`
- State: `verified`
- Evidence: `e73814a; 232/232 Python; four adversarial probes reproduced independently with exact predicted sets (2/209, 4/209, 5/232, 3/232); guard branch coverage 93% against floor 82; python3 -m coverage run --branch -m unittest discover -s tests -t .`
- Next: `none`
