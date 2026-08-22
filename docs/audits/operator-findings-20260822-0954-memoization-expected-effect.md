# Operator findings — CR-06 memoization expected effect

**Toolkit version:** 10.0.0
**Generated:** 2026-08-22 10:21:48 +0200
**Source:** `docs/audits/outcome-review-code-review-report-v14-20260822-0944.md#EFF-01`; the
closed `docs/audits/code-review-report-v14.md#CR-06` remains immutable.
**Route:** effect-branch re-emission through its mutable behavioral test locus.

## Findings

| ID | Severity | Area | Finding |
|---|---|---|---|
| OP-01 | ⚠️ med. | Expected-effect observability | `CR-06`'s original expected-effect reader observes one decorator spelling rather than the memoization behavior it claims to measure. This successor records only the existing reader behavior: the unflagged route parses equal Markdown input twice, while the explicitly selected candidate parses it once. `full-no-cache-v2` and `full-staged-v2` remain the defaults. The candidate behavior is neither D2 admission nor permission for a default or role cutover, and this finding makes no operator-decision, cache-service, routing-store, or performance claim. |

## Expected effects

| Finding | Observable | Read how | Value at emission |
|---|---|---|---|
| `docs/audits/operator-findings-20260822-0954-memoization-expected-effect.md#OP-01` | `tests.test_finding_guard.MarkdownReaderCandidateDefaultTests.test_full_no_cache_is_the_actual_default_and_candidate_is_explicit` demonstrates that the `full-no-cache-v2` default parses equal input twice and only the explicitly selected candidate parses it once; `full-staged-v2` remains the staged default and neither behavior is a D2 or cutover claim. | `python3 -m unittest -v tests.test_finding_guard.MarkdownReaderCandidateDefaultTests.test_full_no_cache_is_the_actual_default_and_candidate_is_explicit` | `OK` — Ran 1 test; the default two-parse and explicit-candidate one-parse assertions passed. |

## Boundary

This report is a separately open successor finding. It is outside the target-card union of
`docs/impl-guides/outcome-review-code-review-report-v14-20260822-0944-impl-guide-20260822-0954.md#IMPL-01`.
Before any new guide plans `OP-01`, an ordinary operator scope decision is required. No immutable
report is changed and no D2 admission or cutover is claimed.

## Handoff

- Source: `docs/audits/outcome-review-code-review-report-v14-20260822-0944.md#EFF-01` and the named mutable behavior test
- Scope: `OP-01`
- State: reviewed
- Evidence: `93a44cda968074e6021728ce0651069d510f53b0`; `python3 -m unittest -v tests.test_finding_guard.MarkdownReaderCandidateDefaultTests.test_full_no_cache_is_the_actual_default_and_candidate_is_explicit` → `OK`
- Next: ordinary operator scope decision before any new guide plans `docs/audits/operator-findings-20260822-0954-memoization-expected-effect.md#OP-01`
