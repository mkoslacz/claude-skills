# Implementation Report — retain original-source closure through a direct target-IV replan

## Summary

- **Source guide:** `docs/impl-guides/operator-findings-20260809-0249-target-iv-origin-closure-impl-guide-20260809-0253.md`
- **Source report:** `docs/audits/operator-findings-20260809-0249-target-iv-origin-closure.md`
- **Invocation mode:** initial/full
- **Verification feedback:** `none — initial/full attempt`
- **Previous verification-chain head:** `none`
- **Newest prior implementation evidence:** `none — initial/full attempt`
- **Attempted card subset:** `docs/impl-guides/operator-findings-20260809-0249-target-iv-origin-closure-impl-guide-20260809-0253.md#IMPL-01`
- **Result commit:** `c47724f588f00920eaaa3c27ee4523cd62c1ba05` — `fix: retain source closure through target IV replan [IMPL-01]`
- **Toolkit version:** 7.2.0
- **Runtime and workspace mode:** Codex collaboration `spawn_agent`; shared working directory; one sequential workstream, so the orchestrator integrated and committed the result.
- **Reasoning tier applied:** Workstream A (`IMPL-01`) — `high`, resolved per agent to `gpt-5.6-sol` at `xhigh`; explicitly selected per-agent.
- **Agent bases:** Workstream A reported and used `c7460996bef0367fd19beb0e3cba652d3981c9c6`, matching the admitted base before any read or edit.
- **Baseline tests:** prior committed global baseline: Python 724/724; Node 302 total (298 passed, 4 intentional skips).
- **Final tests:** Python 728/728; Node 302 total (298 passed, 4 intentional skips); Node native coverage passed with receipt `sha256:28083bbc66a9ac9d0aa5914683bcc4e6d03f53bf6da2cf00460e053851debb5a`.
- **Branch coverage (changed executable files):** `references/review-cycle-phase-contract.py` 65% overall branch-aware coverage in the full regression measurement; configured floors remain `finding_guard.py` 93% and `tools/*` 89%.
- **Mutation score (changed files):** N/A — the repository has no configured mutation-score runner. Failure-oriented relation mutations cover the direct root, IV, original card, sole OP source, exact card sources, global-open membership, two-ref reset, and outcome refusal.
- **Total cards:** 1 | ✅ 1 | ❌ 0 | ⏸️ 0
- **Cards merged (shared root cause):** none.

## Card results

| Card | Outcome | Evidence |
|---|---|---|
| `docs/impl-guides/operator-findings-20260809-0249-target-iv-origin-closure-impl-guide-20260809-0253.md#IMPL-01` | implemented | `c47724f588f00920eaaa3c27ee4523cd62c1ba05`; phase-contract 58/58; finding-guard 184/184; full Python 728/728; Node 22 coverage receipt |

Fix level: shared lifecycle mechanism. The exact source bridge is available at the one target-IV
admission boundary rather than as a parallel state store or a generic ancestry API.

## Architectural changes

- `DirectTargetIVOriginProvenance` is a frozen, finite typed value for the sole case in which an
  emitted direct IV must retain the OP that caused it: one current dirty verification head, one IV,
  one active original guide card, and that card's sole OP source.
- The current dirty verification report remains the only guide root. The original OP is accepted
  only as caller-derived, typed transitive provenance and every repair card must cite exactly the
  IV and OP pair.
- Admission atomically resets the target findings and target-open subset to that exact pair. A
  verified later repair card can therefore close both Markdown identities, while partial, blocked,
  abstaining, or foreign cards close neither improperly.

## Warnings

None.

## CLAUDE.md Changes Made

- Added the finite direct-origin target-IV bridge to the lifecycle architecture so future guides do
  not reintroduce a generic ancestry mechanism, a second root, or a secondary state store.

## Deviations from plan

- Added `CLAUDE.md` to the card's four-file implementation list because the mandatory execution
  handoff requires reusable architecture to be recorded after each guide execution wave. The
  canonical behavioral specification remains in `references/prototype-delivery-phase-machine.md`.

## Failed / skipped cards

None.

## Phase snapshot and queue accounting

| Pointer / queue | Exact value after this implementation attempt |
|---|---|
| entry projection | `none` |
| ordered root sources | [`docs/audits/operator-findings-20260809-0249-target-iv-origin-closure.md`] |
| work source | `docs/audits/operator-findings-20260809-0249-target-iv-origin-closure.md` |
| effect source / current effect source | `none` / `none` |
| closure guide / current guide | `docs/impl-guides/operator-findings-20260809-0249-target-iv-origin-closure-impl-guide-20260809-0253.md` / same |
| latest implementation report | this report |
| verification-chain head | `none — first verification is pending` |
| pending implementation attempt | `none — accepted pre-start admission is attached to this result` |
| outcome pending | [`docs/audits/operator-findings-20260809-0249-target-iv-origin-closure.md`] |
| effect queue | `[]` |
| repair cards / invocation-interface cards | `[]` / `[]` |
| target open refs / target subset | [`docs/audits/operator-findings-20260809-0249-target-iv-origin-closure.md#OP-01`] / same |

- `O(n)=203`; `left(n)=[]`; `entered(n)=[]`. The target OP remains open only until fresh
  independent verification measures this implementation.
- The implementation attempt is subject `direct target-IV origin closure`, prior cycles/current-cycle
  cost `0/1`, and delivery round `1/5`. Guide execution waves, commits, and a clean outcome do not
  add a round.

| Entering ref | Subject | Prior cycles | Current-cycle cost | Delivery round |
|---|---|---:|---:|---:|
| none | no ref entered during implementation | 0 | 1 | 1/5 |

## Follow-up

The invocation-interface gate is open. In a fresh session, print and open:

```text
Implementation report under test: docs/impl-guides/operator-findings-20260809-0249-target-iv-origin-closure-impl-guide-20260809-0253-impl-report-20260809-0336.md
```

Then run:

```text
/impl-verify docs/impl-guides/operator-findings-20260809-0249-target-iv-origin-closure-impl-guide-20260809-0253.md docs/impl-guides/operator-findings-20260809-0249-target-iv-origin-closure-impl-guide-20260809-0253-impl-report-20260809-0336.md
```

## Handoff

- Source: `docs/impl-guides/operator-findings-20260809-0249-target-iv-origin-closure-impl-guide-20260809-0253.md`
- Scope: `docs/impl-guides/operator-findings-20260809-0249-target-iv-origin-closure-impl-guide-20260809-0253.md#IMPL-01`
- State: implemented
- Evidence: `c47724f588f00920eaaa3c27ee4523cd62c1ba05`; phase-contract and finding-guard suites; full Python and Node 22 gates.
- Next: fresh `/impl-verify docs/impl-guides/operator-findings-20260809-0249-target-iv-origin-closure-impl-guide-20260809-0253.md docs/impl-guides/operator-findings-20260809-0249-target-iv-origin-closure-impl-guide-20260809-0253-impl-report-20260809-0336.md`.
