# Operator decisions — absolute-line-range guard repairs

**Generated:** 2026-08-17 13:50:00
**Source:** operator confirmation in session, 2026-08-17 — "Zgoda na landed"
**Target:** `/Users/botmateusz/workspaces/claude/claude-skills`

## Context

`IV-01` and `IV-02` were emitted by
`docs/impl-guides/operator-findings-20260817-0929-probe-repo-shapes-and-coverage-impl-guide-20260817-0932-verify-report-20260817-1247.md`
against the absolute-line-range guard added by `#IMPL-06` of the same round. `IV-01` was critical and
live: the guard's regression proof asserted the whole post-rule report corpus was empty rather than
the violating rows, so it forbade every future report — and reddened the suite on the very
verification report that reported it.

Both were repaired minutes later by a direct commit rather than by a card, because the defect blocked
committing any further lifecycle artifact. Neither is planned by any active card, so neither can
reach `verified`, and both would otherwise read `unplanned … no guide` indefinitely. That is exactly
the shape `landed` exists for.

`IV-03` and `IV-04` are **not** decided here. `IV-04` was repaired by the same commit but is planned
by no card either — it is left open deliberately rather than bundled, because its subject is a
docstring figure and the operator's confirmation named the two guard defects. `IV-03` is genuine
open work: eight `_estimate_checkout_capacity` refusal arms unreachable through any public route,
wanting an injectable Git-listing seam, and the verification independently confirmed that judgement
rather than overturning it.

Both readings below were run by the author of this report, at this commit, immediately before writing
it — not recalled from an earlier artifact.

## Finding decisions

| Finding | Decision | Confirmed by | Reason | Revisit when | Delivery commit | Read how | Value at decision |
|---|---|---|---|---|---|---|---|
| `docs/impl-guides/operator-findings-20260817-0929-probe-repo-shapes-and-coverage-impl-guide-20260817-0932-verify-report-20260817-1247.md#IV-01` | landed | operator | The guard's regression proof ended in `assertEqual(post, [])` over every post-rule report carrying an `## Expected effects` table, so a conforming report reddened it. It now filters that set through the same predicate the prospective sweep uses and asserts the violating mapping is empty. Repaired by direct commit because it blocked committing any further lifecycle artifact, and no card planned it. | a post-rule report that violates no rule reddens the report-content contract again | `5bb0b5da6a426fb9e48620da359555ad751c9a45` | from the repository root, build a fresh disposable subject, stage it, measure, then restore — one line, run as written: `python3 -c "import pathlib;p=chr(124);rows=['# conforming probe','','## Expected effects','',p.join(['','Finding','Observable','Read how','Value at emission','']),p.join(['','---','---','---','---','']),p.join(['','docs/audits/zz-conforming-probe.md#XX-01','a thing','run the toolkit test suite','none',''])];pathlib.Path('docs/audits/zz-conforming-probe.md').write_text(chr(10).join(rows)+chr(10))" && git add docs/audits/zz-conforming-probe.md && python3 -m unittest tests.test_report_content_contract.AbsoluteLineRangeInExpectedEffectsTests; git rm -q --cached docs/audits/zz-conforming-probe.md; rm -f docs/audits/zz-conforming-probe.md` | `Ran 5 tests in 3.389s` / `OK` — the conforming probe no longer reddens anything; the value at emission was `FAILED (failures=1)` |
| `docs/impl-guides/operator-findings-20260817-0929-probe-repo-shapes-and-coverage-impl-guide-20260817-0932-verify-report-20260817-1247.md#IV-02` | landed | operator | `pins_absolute_line_range` required two digits on both bounds, so `sed -n 5,40p references/scratch_workspace.py` and `5<=n<=40` escaped a guard whose whole point is that pointing at a line number instead of a symbol drifts. The digit count was never the property; both alternatives now accept one or more digits. Repaired by the same direct commit, and no card planned it. | a single-digit absolute line range is admitted by the predicate again | `5bb0b5da6a426fb9e48620da359555ad751c9a45` | from the repository root: `python3 -c "import sys;sys.path.insert(0,'.');from tests.test_report_content_contract import pins_absolute_line_range as p;lo,hi=5,40;print(p(f'sed -n {lo},{hi}p references/scratch_workspace.py'), p(f'{lo}<=n<={hi} in references/scratch_workspace.py'))"` | `True True` — both single-digit shapes are now classified as violations; the value at emission was `False False` |

## Non-inertness of the repair

A decision that closes a guard defect is worth no more than the guard it leaves behind, so the repair
was proven against a planted violation rather than assumed. A post-rule report whose single `Read how`
cell is `` `sed -n 5,40p references/scratch_workspace.py` `` — deliberately the single-digit shape
`IV-02` reported as escaping — was written, staged, and measured:
`FAILED (failures=2)`, the prospective sweep naming the exact report and row
(`report='docs/audits/zz-probe-violating.md', row=0`). Removed from the index and from disk, the
module returns `Ran 5 tests, OK` and `git status` shows nothing left behind. That probe exercises both
repairs at once: the guard reddens on a real violation, and it reddens on the range that escaped
before `IV-02` was fixed.

## Handoff

- Source: `operator confirmation in session, 2026-08-17`
- Scope: `docs/impl-guides/operator-findings-20260817-0929-probe-repo-shapes-and-coverage-impl-guide-20260817-0932-verify-report-20260817-1247.md#IV-01`, `docs/impl-guides/operator-findings-20260817-0929-probe-repo-shapes-and-coverage-impl-guide-20260817-0932-verify-report-20260817-1247.md#IV-02`
- State: `reviewed`
- Evidence: `5bb0b5da6a426fb9e48620da359555ad751c9a45`; both readings re-run at this commit by the author of this report, plus a planted-violation probe
- Next: none — these two refs are closed by decision; `IV-03` and `IV-04` remain open
