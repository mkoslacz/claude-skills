# Operator decisions — D8-A residual EFF-01 rejected until G-408 item 4; admission-parity sweep queued

**Generated:** 2026-11-30 19:29:29
**Source:** two answers from Mateusz in this session's chat on 2026-11-30. First, "tak, dopisz i kontynuuj" to the coordinator's proposal to queue an admission-parity class sweep after D8-A closes and before G-408 item (1). Second, "D1-A" to a /guide-me walkthrough asking how the residual EFF-01 of `docs/audits/outcome-review-outcome-review-operator-findings-20261129-2129-consumer-chain-e2e-20261130-1157-20261130-1916.md` closes. D1-A is a `rejected` row with a revisit at G-408 item 4. Not taken: D1-B, which plans G-408 item 4 now as this cycle's round 5, and D1-C, which leaves the finding open.
**Target:** `/Users/botmateusz/workspaces/claude/claude-skills-overhead-cuts`, branch `claude/delivery-overhead-cuts-20261013`, head `c06fe1cff3e6f9b30935bf97ee7e26090ec0eb45`

## Decisions

| Decision | Question | Answer | Approved scope | Operator | Status |
|---|---|---|---|---|---|
| G-413 | After three consumer-reported defects where an admission point accepted what the phase oracle later refused (pragmatic reviews v138, v142, v153), should one class sweep run, and when? | "tak, dopisz": yes, one admission-parity class sweep (pragmatic review v154): every admission point must accept exactly what the phase oracle accepts, by calling it or a predicate it shares, never by re-deriving; queued after D8-A closes and before G-408 item (1) | the v154 review, its P1 fix and release through the G-162 route | Mateusz ("tak, dopisz i kontynuuj", 2026-11-30) | approved |
| G-414 | How does `docs/audits/outcome-review-outcome-review-operator-findings-20261129-2129-consumer-chain-e2e-20261130-1157-20261130-1916.md#EFF-01` (the consumer-chain matrix module wall time: max 255 s against 150 s, added 1982 against 360 module-seconds, after the one-cell-per-module split) close? | "D1-A": rejected. Seven of the 12 matrix modules exceed 150 s, and six of those hold one test each, so further splitting has nothing left to split. The remaining lever is G-408 item 4 (chain-cell prefix state built once per layout), already queued in G-408's order | the `rejected` row below; the D8-A cycle then records its next observation and resume | Mateusz ("D1-A", 2026-11-30) | approved |

## Finding decisions

| Finding | Decision | Confirmed by | Reason | Revisit when |
|---|---|---|---|---|
| `docs/audits/outcome-review-outcome-review-operator-findings-20261129-2129-consumer-chain-e2e-20261130-1157-20261130-1916.md#EFF-01` | rejected | operator | G-414: the one-cell-per-module split (IMPL-1 of the 1219 guide, verified 87eebe9f) cut the slowest matrix module from 417 s to 255 s. Six of the seven modules above 150 s hold a single test, so no split remains; the residual (about 30 CPU-minutes per full gate) is accepted until the per-layout prefix state exists | G-408 item 4 (chain-cell prefix state built once per layout) lands, or Mateusz asks for the matrix to meet 150 s sooner |

## Handoff
- Source: `docs/audits/outcome-review-outcome-review-operator-findings-20261129-2129-consumer-chain-e2e-20261130-1157-20261130-1916.md`
- Scope: `docs/audits/outcome-review-outcome-review-operator-findings-20261129-2129-consumer-chain-e2e-20261130-1157-20261130-1916.md#EFF-01`
- State: `reviewed`
- Evidence: `c06fe1cff3e6f9b30935bf97ee7e26090ec0eb45`
- Next: `none`
