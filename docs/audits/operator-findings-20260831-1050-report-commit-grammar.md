# Operator findings — report commit grammar

**Generated:** 2026-08-31 10:50:30 CEST
**Source:** operator instruction of 2026-08-31 to repair blocking toolkit contract defects through the ordinary source-report → guide → implement → verify route; measured at commit `07df05fab8488c2f5d913692e4e0d1cf80ce4e28` after `tests.test_report_content_contract` failed five times on two committed lifecycle reports
**Target:** `impl-verify/SKILL.md`, `start-impl/SKILL.md`, `tests/test_report_content_contract.py`

## Findings

| ID | Severity | Area | Finding |
|---|---|---|---|
| OP-01 | ❌ critical | report templates | `report_result_commit` in `tests/test_report_content_contract.py` matches the declared result commit only as a **backticked** full SHA (`\*\*{label}:?\*\*\s*` followed by `` `[0-9a-f]{40}` ``), and the established corpus follows that convention — e.g. `- **Commit:** ` + backticked SHA in the v11–v12 backlog verify reports. Both published report templates omit the backticks: `impl-verify/SKILL.md:321` shows `- **Commit:** {SHA} — {message}` and `start-impl/SKILL.md:315` shows `- **Result commit:** {SHA, or ...}`. An author following either template verbatim produces a report the reader refuses. Measured consequence: two consecutive rounds of this cycle did exactly that — `…-verify-report-20260830-2318.md` and `…-iv-guide-20260831-0002-impl-report-20260831-1016.md` both carry an unbackticked full SHA and both fail `test_every_git_derived_post_rule_probe_row_replays_at_its_report_commit` with `report must carry exactly one full 40-character 'Commit'; got 0`. The requested outcome is that each template publishes exactly the shape its own reader accepts, so following the template cannot produce a refused report. |
| OP-02 | ❌ critical | committed-artifact grammar | The two reports above are **committed lifecycle artifacts and therefore immutable**, so the corpus cannot be brought back to green by editing them, and every future full Python regression stays red on their account — which in turn fails the `quality gates` global check that `DeliveryPhaseMachine.accept_verification` requires, stopping any later verification of this package. `references/committed-artifact-repair.md` step 1 governs this exact case: an unreadable shape a still-safe, more permissive grammar could legitimately learn is a reader gap, and the fix is to teach the checker, never the artifact. An unbackticked full 40-character SHA on the `Commit`/`Result commit` line is unambiguous and safe to admit. The requested outcome is that `report_result_commit` accepts both the backticked and the bare full-SHA forms, with the same single-match strictness and no widening that would admit a short SHA, a second commit line, or a SHA inside prose. |

## Expected effects

| Finding | Observable | Read how | Value at emission |
|---|---|---|---|
| `docs/audits/operator-findings-20260831-1050-report-commit-grammar.md#OP-01` | whether each published report template shows the backticked full-SHA form its reader requires | From the repository root run `python3 -c 'import json,pathlib,re;t=pathlib.Path("impl-verify/SKILL.md").read_text(encoding="utf-8");s=pathlib.Path("start-impl/SKILL.md").read_text(encoding="utf-8");print(json.dumps({"impl_verify_commit_backticked":bool(re.search(r"^- \*\*Commit:\*\* `\{SHA\}",t,re.M)),"start_impl_result_commit_backticked":bool(re.search(r"\*\*Result commit:\*\* `",s))},sort_keys=True))'` and record the printed object. | `{"impl_verify_commit_backticked": false, "start_impl_result_commit_backticked": false}` |
| `docs/audits/operator-findings-20260831-1050-report-commit-grammar.md#OP-02` | the failure count of the report-content contract module over the committed corpus | From the repository root, with the pinned venv first on `PATH` and `PYTHONPATH` unset, run `python3 -m unittest tests.test_report_content_contract 2>&1 &#124; tail -3` and record the final summary line. | `FAILED (failures=5)` after `Ran 170 tests` |

## Handoff
- Source: `operator instruction 2026-08-31; impl-verify/SKILL.md:321; start-impl/SKILL.md:315; tests/test_report_content_contract.py::report_result_commit`
- Scope: `OP-01`, `OP-02`
- State: `reviewed`
- Evidence: `07df05fab8488c2f5d913692e4e0d1cf80ce4e28; tests.test_report_content_contract printed FAILED (failures=5) over Ran 170 tests, and the template reading above printed both booleans false at exit 0`
- Next: `/impl-guide docs/audits/operator-findings-20260831-1050-report-commit-grammar.md medium`
