# Outcome Review — code-review-report-v14

## Review moment

- **Date:** 2026-08-22 09:44:54 +0200
- **Branch:** `main`
- **Commit:** `356afd0ae939bb27c95883bbabba76605fa51d08` — docs: measure review quality outcomes
- **Source report:** `docs/audits/code-review-report-v14.md`
- **Closing report:** `docs/impl-guides/review-cycle-economics-direct-multi-root-impl-guide-20260821-2147-verify-report-20260822-0835.md`
- **Guide:** `docs/impl-guides/review-cycle-economics-direct-multi-root-impl-guide-20260821-2147.md` (from the closing report's Handoff)
- **Findings:** 8 in source — 1 measured, 7 excluded (closed by a separate prior verification: 7)
- **Reviewer:** Codex (outcome-review skill)
- **Toolkit version:** 10.0.0
- **Protected admission:** complete. `outcome measurement` / `high` route / final authority; fresh no-history, Git-observing protected verdict owner; required reasoning tier `high` from the supplied closing report's strongest closing rung; actual protected model/effort/rung `gpt-5.6-terra` / `high` / `high`; single-agent sequential workspace. Expected base, started HEAD, recovered HEAD, and current HEAD are `356afd0ae939bb27c95883bbabba76605fa51d08`; head and index trees are both `c81c9ab1b2119dc9ec8c77fd9d3a4aa6c4912903`; staged, tracked, and untracked path sets were empty before this report was written; canonical cwd `/Users/botmateusz/workspaces/claude/claude-skills`, Git dir `.git`.
- **Routing receipt:** source open-set run now reports `92 / 719`, with no `code-review-report-v14.md#CR-01` through `#CR-08` entry. No-history run `outcome_cr06:20260822-0944` received the ordered source report, closing report, and its Handoff-resolved guide, plus `references/untrusted-content.md` and the ban on implementation reasoning. Mechanical envelope: exact base/no recovery; outcome measurement final route; this protected reviewer is execution and verdict owner; single clean checkout; fallback `full-no-cache-v2` and `full-staged-v2`; escalation none. The worker snapshot showed all prior implementation/verification workers terminal; this reviewer was the sole writer and the checkout was clean.
- **Cost vector:** independent tokens unavailable; spend unavailable; wall clock 47 minutes of current reads, source command, global open-set derivation, and report/gate work; coordination one protected reviewer and no worker dispatches. Duration selected no tier.

## Measurements

| Finding | Class | Observable | Value at emission | Value now | Read how |
|---|---|---|---|---|---|
| `docs/audits/code-review-report-v14.md#CR-06` | C | whether the markdown reader memoises within a run | `False`; instrumented, 1,926 parses over 1,541 distinct contents, 84% of `analyze` wall time | `False` (verbatim source-command output; not a conformance reading) | `python3 -c "import re;src=open('references/finding_guard.py').read();print(bool(re.search(r'(lru_cache\|cache)\s*\)?\s*\n\s*def _read_markdown', src)))"` |

`CR-06` is class C. Its `Read how` observes one decorator/spelling adjacent to `_read_markdown`, while its subject is runtime memoization. The shared admissibility rubric makes one spelling of a call inadmissible. The command was re-run exactly as published, but its `False` does not decide the effect and no behavior test was substituted for it.

The supplied closing guide maps `CR-06` to `IMPL-03`, and the supplied closing report marks that exact card `verified`. Its D2 assessment remains a non-cutover: the memoized candidate's shadow was incomplete and the role-aware shadow exceeded the stated tolerance, so `full-no-cache-v2` and `full-staged-v2` remain the defaults.

## Excluded from measurement

| Finding | Reason | Evidence |
|---|---|---|
| `docs/audits/code-review-report-v14.md#CR-01` | closed by a separate v14 verification, not claimed by the supplied closing guide/report | `docs/impl-guides/code-review-report-v14-impl-guide-20260817-2209-verify-report-20260818-0341.md#IMPL-01` is `verified`; supplied guide's fixed source scope names only `CR-06` |
| `docs/audits/code-review-report-v14.md#CR-02` | closed by a separate v14 verification, not claimed by the supplied closing guide/report | `docs/impl-guides/code-review-report-v14-impl-guide-20260817-2209-verify-report-20260818-0341.md#IMPL-02` is `verified`; supplied guide's fixed source scope names only `CR-06` |
| `docs/audits/code-review-report-v14.md#CR-03` | closed by a separate v14 verification, not claimed by the supplied closing guide/report | `docs/impl-guides/code-review-report-v14-impl-guide-20260817-2209-verify-report-20260818-0341.md#IMPL-04` is `verified`; supplied guide's fixed source scope names only `CR-06` |
| `docs/audits/code-review-report-v14.md#CR-04` | closed by a separate v14 verification, not claimed by the supplied closing guide/report | `docs/impl-guides/code-review-report-v14-impl-guide-20260817-2209-verify-report-20260818-0341.md#IMPL-07` is `verified`; supplied guide's fixed source scope names only `CR-06` |
| `docs/audits/code-review-report-v14.md#CR-05` | closed by a separate v14 verification, not claimed by the supplied closing guide/report | `docs/impl-guides/code-review-report-v14-impl-guide-20260817-2209-verify-report-20260818-0341.md#IMPL-03` is `verified`; supplied guide's fixed source scope names only `CR-06` |
| `docs/audits/code-review-report-v14.md#CR-07` | closed by a separate v14 verification, not claimed by the supplied closing guide/report | `docs/impl-guides/code-review-report-v14-impl-guide-20260817-2209-verify-report-20260818-0341.md#IMPL-10` is `verified`; supplied guide's fixed source scope names only `CR-06` |
| `docs/audits/code-review-report-v14.md#CR-08` | closed by a separate v14 verification, not claimed by the supplied closing guide/report | `docs/impl-guides/code-review-report-v14-impl-guide-20260817-2209-verify-report-20260818-0341.md#IMPL-11` is `verified`; supplied guide's fixed source scope names only `CR-06` |

## Findings

| ID | Class | Severity | Closed finding | Card | Problem | Recommendation |
|---|---|---|---|---|---|---|
| EFF-01 | C | ⚠️ med. | `docs/audits/code-review-report-v14.md#CR-06` | `docs/impl-guides/review-cycle-economics-direct-multi-root-impl-guide-20260821-2147.md#IMPL-03` | The verified card implemented a candidate-only process-local reader, but the source finding's sole observable is a one-spelling decorator check. It cannot distinguish runtime memoization from a differently implemented or selected route, so the original expected effect is inadmissible. | Re-emit the subject with an admissible mutable-locus observable and a reproducible behavior reading, or record an operator `rejected` decision; do not retroactively edit `CR-06`. |

## Expected effects

| Finding | Observable | Read how | Value at emission |
|---|---|---|---|
| `docs/audits/outcome-review-code-review-report-v14-20260822-0944.md#EFF-01` | the source finding carries an admissible expected effect | re-run this skill's admissibility check | inadmissible |

## Next step

`/impl-guide docs/audits/outcome-review-code-review-report-v14-20260822-0944.md`

## Handoff

- Source: `docs/audits/code-review-report-v14.md`, `docs/impl-guides/review-cycle-economics-direct-multi-root-impl-guide-20260821-2147-verify-report-20260822-0835.md`
- Scope: `EFF-01`
- State: reviewed
- Evidence: `356afd0ae939bb27c95883bbabba76605fa51d08`; exact `CR-06` source `Read how` output `False`; global open-set derivation; supplied closing report's `IMPL-03` `verified` row
- Next: `/impl-guide docs/audits/outcome-review-code-review-report-v14-20260822-0944.md`
