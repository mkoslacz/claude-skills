# Implementation Report — target IV replan guide 20260817-0118

## Summary

- **Source guide:** `docs/impl-guides/merged-review-v3-impl-guide-20260816-2154-verify-report-20260817-0106-impl-guide-20260817-0118.md`
- **Source report:** `docs/impl-guides/merged-review-v3-impl-guide-20260816-2154-verify-report-20260817-0106.md`
- **Goal doc:** `docs/impl-guides/merged-review-v3-impl-guide-20260816-2154-goal.md`
- **First guide:** `docs/impl-guides/merged-review-v3-impl-guide-20260816-2154.md`
- **Parent cycle:** `docs/impl-guides/review-cycle-delivery-20260816-2154.md`
- **Severity floor:** medium
- **Start profile:** default
- **Invocation mode:** initial/full for this guide; delivery round 2 of the parent cycle
- **Verification feedback:** `…-verify-report-20260817-0106.md#IV-01`
- **Previous verification-chain head:** `docs/impl-guides/merged-review-v3-impl-guide-20260816-2154-verify-report-20260817-0106.md`
- **Newest prior implementation evidence:** `docs/impl-guides/merged-review-v3-impl-guide-20260816-2154-impl-report-20260817-0035.md`
- **Attempted card subset:** `docs/impl-guides/merged-review-v3-impl-guide-20260816-2154-verify-report-20260817-0106-impl-guide-20260817-0118.md#{IMPL-01}`
- **Result commit:** `7e50e46d178eb58e4e2aaa7578a8feb586e0102a`
- **Toolkit version:** 8.1.1
- **Runtime and workspace mode:** Claude Code collaboration runtime; shared working directory, one
  agent, one card, no wave parallelism. The launch call carried a per-agent `effort` parameter, so
  the effort coordinate resolved for this card rather than collapsing to the orchestrator's session
  value.
- **Reasoning tier applied:** IMPL-01 resolved `standard/default` to Sonnet 5 at effort `xhigh`. The
  card did not fail, degrade, mix a profile, or need a promoted retry, so the escalation ladder was
  never entered.
- **Agent bases:** `4de34d2` (`docs: measure production-repo readiness outcomes for both roots`).
- **Baseline tests:** 900
- **Final tests:** 903 (+3)
- **Branch coverage (changed files):** unchanged from round 1 — `references/finding_guard.py` 93%
  (floor 91), `tools/*` 86% (floor 83), `references/scratch_workspace.py` 79% (floor 78),
  `references/review-cycle-phase-contract.py` 85% (floor 85). This card changes no measured module.
- **Mutation score (changed files):** N/A — no Python mutation harness is configured. The card's
  guard was instead proven by a hand-measured revert probe, recorded below.
- **Managed-probe capacity evidence:** no managed probe was allocated for this card.
- **Managed-probe owner closeout:** not applicable.
- **Source-integrity evidence:** `git status --porcelain` showed only `CLAUDE.md` and
  `tests/test_version_consistency.py`; `git diff --name-only -- docs/` was empty, so no committed
  lifecycle artifact was edited.
- **Final post-join global audit:** `python3 references/finding_guard.py check --root . --base HEAD`
  → `ok (572 findings, 324 cards, 217 open); compared 551 of 551 artifacts`; re-run with this report
  staged before its commit.
- **Total cards:** 1 | ✅ 1 | ❌ 0 | ⏸️ 0

## Card results

| Card | Outcome | Evidence |
|---|---|---|
| `docs/impl-guides/merged-review-v3-impl-guide-20260816-2154-verify-report-20260817-0106-impl-guide-20260817-0118.md#IMPL-01` | implemented | `7e50e46`; `CLAUDE.md:483` now names `test_every_documented_gate_block_copy_is_identical`; the `IV-01` expected-effect command prints `[]` (was `['test_quality_gate_blocks_agree']`); `tests/test_version_consistency.py` gained a derived guard plus two non-vacuity fixtures, 13 tests OK; full suite 903 OK |

## Architectural changes

- `tests/test_version_consistency.py` now derives two sets and asserts one is contained in the other:
  every code-span `test_[a-z0-9_]+` identifier named in `CLAUDE.md`, `AGENTS.md` and `README.md`, and
  every `def test_*` defined under `tests/`. Only the three instruction filenames are listed; both
  identifier sets are derived, and the assertion is a set difference rather than a count — which is
  what CLAUDE.md's own rule about literal counts over computed subjects requires.

## Revert probe

Backed up `CLAUDE.md` (sha256 `d0c3b655…`), injected `` `test_this_does_not_exist` `` beside the
corrected line, ran `python3 -m unittest tests.test_version_consistency`.

- Baseline: 13 tests, OK.
- Probed: reddened set = `{test_every_documented_test_name_resolves_to_a_defined_test}`, exactly one
  of thirteen, with `instruction files name a test that resolves to nothing under tests/:
  test_this_does_not_exist`.
- Restore: `cmp` reported identical and the sha256 matched the pre-mutation value byte-for-byte;
  `git diff -- CLAUDE.md` afterwards showed only the intended one-line name correction.

## Deviations

None. Both of the card's edge cases were decided and the decisions recorded in the helpers'
docstrings: Node-side test names under `design-prototype/tools/test/` are out of scope by
construction, matching `IV-01`'s own `tests/`-only observable; and only code-span mentions are
subjects, matching the same command.

## Quality-gate evidence

```text
python3 -m unittest tests.test_version_consistency          → Ran 13 tests, OK
python3 -m unittest discover -s tests -t .                  → Ran 903 tests, OK (267 s)
python3 -m ruff format --check .                            → 126 files already formatted
python3 -m ruff check .                                     → All checks passed!
python3 -m mypy                                             → Success: no issues found in 6 source files
python3 tools/skill_payload_budget.py                       → rc=0
python3 references/finding_guard.py check --root . --base HEAD → ok (572 findings, 324 cards, 217 open)
```

## Handoff

- Source: `docs/impl-guides/merged-review-v3-impl-guide-20260816-2154-verify-report-20260817-0106-impl-guide-20260817-0118.md`
- Scope: `docs/impl-guides/merged-review-v3-impl-guide-20260816-2154-verify-report-20260817-0106-impl-guide-20260817-0118.md#IMPL-01`
- State: `implemented`
- Evidence: `7e50e46d178eb58e4e2aaa7578a8feb586e0102a`; 903 Python tests, documented gate block green
- Next: `/impl-verify docs/impl-guides/merged-review-v3-impl-guide-20260816-2154-verify-report-20260817-0106-impl-guide-20260817-0118.md docs/impl-guides/merged-review-v3-impl-guide-20260816-2154-verify-report-20260817-0106-impl-guide-20260817-0118-impl-report-20260817-0141.md`
