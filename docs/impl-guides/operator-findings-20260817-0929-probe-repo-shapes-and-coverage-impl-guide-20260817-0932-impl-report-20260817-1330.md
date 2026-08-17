# Implementation Report — selective repair of IMPL-06

## Summary

- **Source guide:** `docs/impl-guides/operator-findings-20260817-0929-probe-repo-shapes-and-coverage-impl-guide-20260817-0932.md`
- **Source reports:** `docs/audits/operator-findings-20260817-0929-probe-repo-shapes-and-coverage.md`, `docs/audits/outcome-review-latest-changes-review-20260816-2146-20260817-0122.md`, `docs/audits/outcome-review-code-review-report-v13-20260817-0120.md`
- **Goal doc:** none
- **First guide:** none
- **Parent cycle:** none
- **Severity floor:** medium
- **Start profile:** default
- **Invocation mode:** selective repair
- **Verification feedback:** `docs/impl-guides/operator-findings-20260817-0929-probe-repo-shapes-and-coverage-impl-guide-20260817-0932-verify-report-20260817-1247.md` — `IV-01` (critical, downgrades `IMPL-06` to `partial`), `IV-02`, `IV-04`
- **Previous verification-chain head:** `docs/impl-guides/operator-findings-20260817-0929-probe-repo-shapes-and-coverage-impl-guide-20260817-0932-verify-report-20260817-1247.md`
- **Newest prior implementation evidence:** `docs/impl-guides/operator-findings-20260817-0929-probe-repo-shapes-and-coverage-impl-guide-20260817-0932-impl-report-20260817-1149.md`
- **Attempted card subset:** `docs/impl-guides/operator-findings-20260817-0929-probe-repo-shapes-and-coverage-impl-guide-20260817-0932.md#{IMPL-06}`
- **Result commit:** `5bb0b5da6a426fb9e48620da359555ad751c9a45`
- **Toolkit version:** 8.2.0
- **Runtime and workspace mode:** Claude Code collaboration runtime; shared working directory,
  orchestrator-owned sequential repair — no agent was launched, because the repair is three edits
  across two files and its evidence is a mutation probe the orchestrator had to run anyway.
- **Reasoning tier applied:** the repair resolved `high/default` to Opus 5 at the orchestrator's own
  session effort. No card was re-attempted at a higher rung, so the escalation ladder was not entered.
- **Agent bases:** `3af0776` (`docs: verify the repo-shape, coverage and effect-reader round`).
- **Baseline tests:** 918 with the verification report staged — **red**, `FAILED (failures=1)`.
- **Final tests:** 918 with the same report staged — **OK**.
- **Branch coverage (changed files):** unchanged; `references/scratch_workspace.py` 82% (floor 82),
  `references/finding_guard.py` 93% (floor 91), `tools/*` 86% (floor 83),
  `references/review-cycle-phase-contract.py` 85% (floor 85). The repair edits one docstring in the
  first module and one test module; neither moves a measured branch.
- **Mutation score (changed files):** N/A — no Python mutation harness is configured. The repaired
  guard was proven non-inert by a planted violating report, recorded below.
- **Source-integrity evidence:** `git status --porcelain` held only the two intended files;
  `git diff --check`, the lifecycle guard, Ruff, mypy and shellcheck all passed.
- **Final post-join global audit:** `python3 references/finding_guard.py check --root . --base HEAD`
  → `ok (580 findings, 331 cards, 219 open); compared 558 of 558 artifacts`; re-run with this report
  staged before its commit.
- **Total cards:** 1 attempted | ✅ 1 | ❌ 0 | ⏸️ 0. Cards not in the selection record `not checked`.

## Card results

| Card | Outcome | Evidence |
|---|---|---|
| `docs/impl-guides/operator-findings-20260817-0929-probe-repo-shapes-and-coverage-impl-guide-20260817-0932.md#IMPL-06` | implemented | `5bb0b5d`; the regression proof now asserts the violating rows are empty rather than the post-rule corpus; the predicate accepts single-digit bounds; the full suite with the emitting verification report staged moved `FAILED (failures=1)` → `Ran 918 tests, OK` |

Every other card of the guide is outside this selection and records `not checked`, which is an
abstention rather than a downgrade.

## What the repair changed

**`IV-01` — the guard forbade the artifacts it exists to protect.** The proof ended in
`assertEqual(post, [])`, where `post` is every post-rule report carrying an `## Expected effects`
table. That is not the rule the card states; the rule is that no such report *pins an absolute line
range*. The post-rule set grows by every report a later round writes, so asserting it empty made the
next report illegal whatever it contained. It now filters `post` through the same predicate the
prospective sweep uses and asserts the violating mapping is empty, with the measured failure recorded
in a comment beside it.

**`IV-02` — the predicate required two digits on both bounds.** `sed -n 5,40p references/…` escaped it,
and a range at the head of a file is if anything more likely to be written than a four-digit one. The
digit count was never the property being detected; pointing at a line number instead of a symbol is.
Both alternatives now accept one or more digits.

**`IV-04` — a byte figure without its fixture.** `_filter_neutralization_config`'s docstring claimed
the ambient checkout wrote 40 bytes where every other artifact of this round records 43. The docstring
now carries 43 **and names the fixture** it was measured on — `a.txt filter=expando` with
`sed s/RAW/SMUDGED-XXXXXXXXXXXXXXXXXXXX/` against an 18-byte blob — because a byte figure whose fixture
is unstated cannot be re-measured by anyone, which is how the two numbers diverged in the first place.

## Mutation probe — the repaired guard is not inert

The risk in this repair is precisely that "assert the violating set is empty" is vacuously true when
nothing violates. Measured rather than assumed:

- Planted `docs/audits/zz-probe-violating.md`, a post-rule report whose single `Read how` cell is
  `` `sed -n 5,40p references/scratch_workspace.py` `` — deliberately the single-digit shape `IV-02`
  reported as escaping.
- Staged it and ran `python3 -m unittest tests.test_report_content_contract.AbsoluteLineRangeInExpectedEffectsTests`
  → `FAILED (failures=2)`, the prospective sweep naming the exact report and row
  (`report='docs/audits/zz-probe-violating.md', row=0`).
- Removed it from the index and from disk, re-ran → `Ran 5 tests, OK`; `git status` showed only the
  two intended files.

The probe proves both repairs at once: the guard reddens on a real violation, and it reddens on the
single-digit range that escaped before `IV-02` was fixed.

## Findings not addressed by this repair

`IV-03` (⚠️ medium) is untouched and stays open. The verification independently re-derived the
implementation's judgement rather than overturning it: all eight `_estimate_checkout_capacity`
refusal arms are unreachable through any public route, so this is a testability finding — it wants an
injectable Git-listing seam — not a coverage shortfall. It belongs to a later round with its own
guide, and nothing here weakens it.

## Quality-gate evidence

```text
python3 -m unittest discover -s tests -t .   (verification report staged) → Ran 918 tests, OK
python3 references/finding_guard.py check --root . --base HEAD → ok (580 findings, 331 cards, 219 open)
python3 tools/skill_payload_budget.py                          → rc=0
python3 -m ruff format --check .                               → 126 files already formatted
python3 -m ruff check .                                        → All checks passed!
python3 -m mypy                                                → Success: no issues found in 6 source files
```

The Node block was not re-run for this repair: it changes one Python docstring and one Python test
module, and no Node suite reads either. The round's own Node evidence stands at
`…-impl-report-20260817-1149.md` and was independently re-run twice by the verification.

## Handoff

- Source: `docs/impl-guides/operator-findings-20260817-0929-probe-repo-shapes-and-coverage-impl-guide-20260817-0932.md`
- Scope: `docs/impl-guides/operator-findings-20260817-0929-probe-repo-shapes-and-coverage-impl-guide-20260817-0932.md#IMPL-06`
- State: `implemented`
- Evidence: `5bb0b5da6a426fb9e48620da359555ad751c9a45`; 918 Python tests green with the emitting verification report staged, plus a planted-violation mutation probe
- Next: `/impl-verify docs/impl-guides/operator-findings-20260817-0929-probe-repo-shapes-and-coverage-impl-guide-20260817-0932.md docs/impl-guides/operator-findings-20260817-0929-probe-repo-shapes-and-coverage-impl-guide-20260817-0932-impl-report-20260817-1330.md`
