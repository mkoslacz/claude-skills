# Operator decisions — cl EFF-01 rejected: the fresh review found the layout departure as one combined finding

**Generated:** 2026-11-28 18:33:04
**Source:** Mateusz's answer "D3-A" in this session's chat on 2026-11-28 to a /guide-me walkthrough asking how EFF-01 of `docs/audits/outcome-review-operator-findings-20261126-2225-canonical-layout-20261128-1326.md` closes (D3-A: a `rejected` row, then the next observation and resume; D3-B, an EFF guide repairing `references/canonical-layout.md` plus a consumer re-review, not taken)
**Target:** `/Users/botmateusz/workspaces/claude/claude-skills-overhead-cuts`, branch `claude/delivery-overhead-cuts-20261013`, head `549c75b2a8ea5aeeb36ddf443c6514ba3baab3c6`

## Decisions

| Decision | Question | Answer | Approved scope | Operator | Status |
|---|---|---|---|---|---|
| G-370 | How does `docs/audits/outcome-review-operator-findings-20261126-2225-canonical-layout-20261128-1326.md#EFF-01` close: a `rejected` row, an EFF guide round, or left open? | "D3-A": rejected; the consumer's fresh whole-tree review (code-review-report-v5, committed 09e303ee in the NOP repository) raised the layout departure as one combined medium finding naming widgets/, theme/, screens/ and data/providers, while the closing acceptance (B-14) expected two separate findings, per-brand at medium and by-type views at low; the departure was found, so no repair round is spent | the `rejected` row below; the canonical-layout cycle then records O(4) and resume | Mateusz ("D3-A", 2026-11-28) | approved |

## Finding decisions

| Finding | Decision | Confirmed by | Reason | Revisit when |
|---|---|---|---|---|
| `docs/audits/outcome-review-operator-findings-20261126-2225-canonical-layout-20261128-1326.md#EFF-01` | rejected | operator | G-370: the closing acceptance's reading (`brand_medium` 0, `by_type_low` 0 over review v5) counts two findings by kind, but the review recorded the same departure once, combined, at medium; OP-01..OP-04 are achieved and the departure is reported | a fresh review of a canonical-layout consumer misses the layout departure, or Mateusz asks for one finding per departure kind |

## Handoff
- Source: `docs/audits/outcome-review-operator-findings-20261126-2225-canonical-layout-20261128-1326.md`
- Scope: `docs/audits/outcome-review-operator-findings-20261126-2225-canonical-layout-20261128-1326.md#EFF-01`
- State: `reviewed`
- Evidence: `549c75b2a8ea5aeeb36ddf443c6514ba3baab3c6`
- Next: `none`
