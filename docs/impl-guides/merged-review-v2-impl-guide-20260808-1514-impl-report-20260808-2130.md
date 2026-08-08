# Implementation Report — merged-review-v2 IMPL-05 repair

## Summary

- **Source guide:** `docs/impl-guides/merged-review-v2-impl-guide-20260808-1514.md`
- **Source report:** `docs/audits/merged-review-v2.md`
- **Invocation mode:** `repair/gated` — `/start-impl docs/impl-guides/merged-review-v2-impl-guide-20260808-1514.md IMPL-05 docs/impl-guides/merged-review-v2-impl-guide-20260808-1514-verify-report-20260808-1916.md`
- **Verification feedback:** `docs/impl-guides/merged-review-v2-impl-guide-20260808-1514-verify-report-20260808-1916.md`
- **Previous verification-chain head:** `docs/impl-guides/merged-review-v2-impl-guide-20260808-1514-verify-report-20260808-1916.md`
- **Newest prior implementation evidence:** `docs/impl-guides/merged-review-v2-impl-guide-20260808-1514-impl-report-20260808-1859.md`
- **Attempted card subset:** `docs/impl-guides/merged-review-v2-impl-guide-20260808-1514.md#IMPL-05`
- **Result commit:** `cd7bd50ae4dd65ed064cef47eb64f36216d90995` — fix: require intake before conversational operator findings [IMPL-05]
- **Toolkit version:** 7.2.0
- **Runtime and workspace mode:** Codex collaboration runtime in a shared working directory; the repair was one sequential high-tier workstream, independently preflighted without changing the repair scope.
- **Reasoning tier applied:** `IMPL-05`: tier `high` → model `gpt-5.6-sol` at effort `high`, per-agent and not inherited. No tier degraded, no mixed bundle was retained, and no card resolved off-table.
- **Agent bases:** the repair was made against the blocked-chain feedback above; the result commit's direct parent is `eebdee037951c7068f47792b4f5ab6df92526128`. The commit contains only the repair files named below.
- **Baseline tests:** the blocked verification reported `IMPL-05=partial` because `impl-guide` did not require a dispatch to `references/operator-intake-research.md` before an OP. Its global failures were separately repaired and remain global verification gates.
- **Final tests:** `python3 -m unittest tests.test_operator_intake_research_contract -v` — 11 passing; independent read-only preflight repeated the same focused suite, including order and mutation checks, 11 passing.
- **Branch coverage (changed files):** N/A — this is a Markdown procedure and its Python contract test; no configured changed-module coverage floor applies.
- **Mutation score (changed files):** N/A — no repository mutation-score gate. The contract mutates the consumer dispatch, loose-description arm, intake-before-OP order, and open-gate stop; every mutation reddens.
- **Total cards:** 1 | ✅ 1 | ❌ 0 | ⏸️ 0
- **Cards merged (shared root cause):** none.

## Card results

| Card | Outcome | Evidence |
|---|---|---|
| `docs/impl-guides/merged-review-v2-impl-guide-20260808-1514.md#IMPL-05` | implemented | `cd7bd50ae4dd65ed064cef47eb64f36216d90995`; `tests.test_operator_intake_research_contract` 11/11; independent preflight confirms both `conversation` and loose-chat inputs stop before OP without cleared intake. |

## Architectural changes

`impl-guide` now normalizes a loose actionable chat description to `conversation` input and must
complete `references/operator-intake-research.md` before allocating an OP path, deriving a finding,
or writing an `OP-nn`. Exact existing reports, guides, and validated packages retain their dedicated
routes and are not re-researched. The repair adds no store, emitter, or alternate lifecycle path.

## Warnings

None. The fresh verification must still rerun the full regression, quality gates, and holistic audit
against this newer exact implementation evidence.

## CLAUDE.md Changes Made

None. This is a delivery-skill intake invariant already governed by the shared lifecycle references.

## Deviations from plan

None. The repair is confined to the partial card and its exact contract test.

## Failed / skipped cards

None.

## Follow-up

`Implementation report under test: docs/impl-guides/merged-review-v2-impl-guide-20260808-1514-impl-report-20260808-2130.md`

The invocation-interface cards are independently verified and their phase tests are green. In a
fresh verification session, run:

`/impl-verify docs/impl-guides/merged-review-v2-impl-guide-20260808-1514.md docs/impl-guides/merged-review-v2-impl-guide-20260808-1514-impl-report-20260808-2130.md`

The verification must measure `IMPL-05` and remeasure earlier verified cards only where their
declared scope has actually changed; all other cards are `not checked` abstentions whose prior
verified closure remains in the chain.

## Handoff

- Source: `docs/impl-guides/merged-review-v2-impl-guide-20260808-1514.md`
- Scope: `docs/impl-guides/merged-review-v2-impl-guide-20260808-1514.md#IMPL-05`
- State: implemented
- Evidence: `cd7bd50ae4dd65ed064cef47eb64f36216d90995`; `python3 -m unittest tests.test_operator_intake_research_contract -v`
- Next: print/open this exact implementation report, then run the gated `/impl-verify` command above in a fresh session.
