# Operator decisions — tests-review v3 CR-01 and CR-02 repaired inline and closed landed

**Generated:** 2026-11-27 00:04:28
**Source:** Mateusz's "D3-A" (G-311: a scoped tests-review now, its fixes into the next release), under the standing G-162 and G-175; continuous mode; for Mateusz's review
**Target:** `/Users/botmateusz/workspaces/claude/claude-skills-overhead-cuts`, branch `claude/delivery-overhead-cuts-20261013`, head `d9ec4ad48b0781c3d9bdd6140a9aa04b2d554aad`

## Decisions

| Decision | Question | Answer | Approved scope | Operator | Status |
|---|---|---|---|---|---|
| G-320 | Route for `docs/audits/tests-review-report-v3.md#CR-01` and `docs/audits/tests-review-report-v3.md#CR-02` (each one test file within 3/3 lines) | two inline repairs into the next release; CR-03 and CR-04 (low) stay open for the next round | the two commits below and their `landed` rows | coordinator under G-162 and G-311 in continuous mode; for Mateusz's review | approved |

## Finding decisions

| Finding | Decision | Confirmed by | Reason | Revisit when | Delivery commit | Read how | Value at decision |
|---|---|---|---|---|---|---|---|
| `docs/audits/tests-review-report-v3.md#CR-01` | landed | coordinator under G-311 (G-320) | landed (G-320): the CPU-burn child burns until its own CPU time reaches 0.3 s | the test again reddens on a quiet host | `fab376293b5f738152c68b29a5c4c54566209003` | From the repository root run `python3 -m unittest tests.test_concurrent_test_run.ChildRusageTests` three times — an exact structural reading: the exit statuses | At `fab376293b5f738152c68b29a5c4c54566209003^`: exits `1 1 1 `. At `fab376293b5f738152c68b29a5c4c54566209003`: exits `0 0 0 ` |
| `docs/audits/tests-review-report-v3.md#CR-02` | landed | coordinator under G-311 (G-320) | landed (G-320): the fixture `git()` helper raises with git's stderr | a fixture-Git red again carries only an exit status | `d9ec4ad48b0781c3d9bdd6140a9aa04b2d554aad` | From the repository root run `python3 -c $'import sys,tempfile\nfrom pathlib import Path\nsys.path.insert(0,".")\nimport tests.test_round_close as t\ntry:\n t.git(Path(tempfile.mkdtemp()),\'commit\',\'-qm\',\'x\')\n print("none")\nexcept Exception as e:\n print(type(e).__name__, "fatal:" in str(e))'`; proxy: substring `fatal:` in the raised message; negative control: the same command with `'init','-q'` -> `none` | At `d9ec4ad48b0781c3d9bdd6140a9aa04b2d554aad^`: `CalledProcessError False`. At `d9ec4ad48b0781c3d9bdd6140a9aa04b2d554aad`: `AssertionError True` |

## Handoff
- Source: `docs/audits/tests-review-report-v3.md`
- Scope: `docs/audits/tests-review-report-v3.md#CR-01`, `docs/audits/tests-review-report-v3.md#CR-02`
- State: `reviewed`
- Evidence: `d9ec4ad48b0781c3d9bdd6140a9aa04b2d554aad`
- Next: `none`
