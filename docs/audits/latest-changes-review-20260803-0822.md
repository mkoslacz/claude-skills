# Latest Changes Review — full branch delta after the closure rounds

*claude-skills v5.3.0*

**Scope:** branch `codex/lightweight-text-pipeline` vs `main` — 25 commits, `f1f4cad..9dda5b3`:
the lightweight reset, the derived finding graph, three fix rounds each closed by independent
verification, and the narrow-regression-guard lesson. Requested focus: whether the derived graph
is a sound tracking mechanism, its ROI, design quality, and skill length. Supplemental to
`docs/audits/latest-changes-review-20260802-2214.md`, whose seven findings are all
independently verified closed and are not re-reviewed here.
**Diff size:** 280 files, +8,620/−84,355 lines net vs `main`
**Areas reviewed:** 1 (Quality), 4 (Tests), 7 (Error Handling), 9 (Readability), 16 (Bloat),
17 (Quality Feedback Loop)

## Findings

| ID | Severity | File:Line | Problem | Fix |
|----|----------|-----------|---------|-----|
| LCR-01 | ⚠️ | references/finding_guard.py:472 | `_silent_downgrades` exempts a changed report from the downgrade guard whenever `artifact.findings` is non-empty — any finding row of any kind. A verification report that downgrades two committed-`verified` cards but writes an `IV-nn` row for only one of them passes `check`, and the second regression closes silently under the optimistic union — the exact loss class the rule exists to prevent. The lifecycle contract says the finding must "carry the regression"; the guard only checks that one exists. This is the same narrow-guard-vs-invariant class the CLAUDE.md lesson records. | Instead of skipping when any findings exist, require each downgraded card ref (full `path#IMPL-nn` or bare `IMPL-nn`) to appear in the text of the downgrading report's `## Findings` section rows; error per missing card. Add a two-card fixture: downgrade both, emit an IV row for one, expect an error naming the uncovered card. |

## Verification performed

- All Python gates pass at `9dda5b3`: 94 unit tests (4.5 s), `finding_guard.py check --base HEAD`
  (0.18 s, 16 findings / 16 cards), `open` 0/16 open (0.07 s), payload budget (239,309 B total,
  largest `design-prototype` 38,729 B), ruff format/check, mypy.
- Adversarial probe: deleting a committed finding row (`…2214.md#LCR-04`) made `check` fail three
  independent ways — Scope mismatch, immutable-artifact violation, dangling card source — and exit 1.
- Benchmark against the graph era: the `main` (`c851c01`) suite runs 1,016 tests in 4 min 51 s on
  this machine; the branch suite runs 94 tests in 4.5 s (~65×). Instruction payload 496,434 B →
  239,309 B (−52%).
- CI base computation for multi-commit pushes (`.github/workflows/tests.yml:27-39`) handles the
  zero-SHA and unreachable-`before` fallbacks correctly with `fetch-depth: 0`.
- Today's fixed-path sweep derives its file list from `git ls-files -z` with a `>20` floor — the
  guard is derived from the invariant, consistent with the recorded lesson.
- `tests/test_skill_behaviour.py` states its evidence boundary explicitly (structural fitness, not
  output quality) and hardcodes no vocabulary; family context ceilings recompute from the tree.

## Summary

The branch replaces 84 k deleted lines of persisted-graph machinery with a ~600-line stdlib checker,
a 5.5 KB contract, and a 7.7 KB runtime adapter; every finding raised against it so far was closed by
independent verification, and the live ledger derives to 0/16 open. One ⚠️ remains: the downgrade
guard is coarser than the rule it enforces (LCR-01) — one more instance of the narrow-guard class the
repository has now hit three times.

⚠️ **Minor issues** — 1 item to consider. Proceed with awareness.

## Handoff
- Source: `operator request`
- Scope: `LCR-01`
- State: `reviewed`
- Evidence: `reviewed f1f4cad..9dda5b3 at 9dda5b3; all gates pass; adversarial guard probe and 65× suite benchmark performed`
- Next: `/impl-guide docs/audits/latest-changes-review-20260803-0822.md`
