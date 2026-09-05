# Implementation Verification Report

## Verification moment
- **Commit:** `bcfb948096b32407d00a53f8b3a418139737e021` — report: round 3 generates the round's evidence, and the generator refuses this round
- **Missing admission coordinate:** `admitted_writer_rows`
- **Receipt-producing launch call:** `Workflow(script) -> agent(prompt, {model, effort, isolation})`
- **Protected admission:** `pre-admission-blocked-v1`

## Card verification

| Card | Outcome | Evidence |
|------|---------|----------|
| `docs/impl-guides/operator-findings-20260905-1040-delegated-launch-impl-guide-20260905-1040.md#IMPL-1` | not checked | Admission facts unavailable. |
| `docs/impl-guides/operator-findings-20260905-1040-delegated-launch-impl-guide-20260905-1040.md#IMPL-2` | not checked | Admission facts unavailable. |
| `docs/impl-guides/operator-findings-20260905-1040-delegated-launch-impl-guide-20260905-1040.md#IMPL-3` | not checked | Admission facts unavailable. |

## Probe results

| Probe | Card | Target | Payload (old → new) | Command | Verdict | Reddened (set difference) |
|-------|------|--------|----------------------|---------|---------|---------------------------|

## Falsifiability samples

| Card | `A` | Sampled | Mutation (old → new) | Reddened (set difference) | Restored |
|------|-----|---------|----------------------|---------------------------|----------|
| `docs/impl-guides/operator-findings-20260905-1040-delegated-launch-impl-guide-20260905-1040.md#IMPL-1` | not measured — pre-admission blocked | 0 — card walk forbidden before semantic verification | — | — | — |
| `docs/impl-guides/operator-findings-20260905-1040-delegated-launch-impl-guide-20260905-1040.md#IMPL-2` | not measured — pre-admission blocked | 0 — card walk forbidden before semantic verification | — | — | — |
| `docs/impl-guides/operator-findings-20260905-1040-delegated-launch-impl-guide-20260905-1040.md#IMPL-3` | not measured — pre-admission blocked | 0 — card walk forbidden before semantic verification | — | — | — |

## Handoff
- Source: `docs/impl-guides/operator-findings-20260905-1040-delegated-launch-impl-guide-20260905-1040.md`, `docs/impl-guides/operator-findings-20260905-1040-delegated-launch-impl-guide-20260905-1040-impl-report-20260905-1145.md`, `none`
- Scope: `docs/impl-guides/operator-findings-20260905-1040-delegated-launch-impl-guide-20260905-1040.md#IMPL-1`, `docs/impl-guides/operator-findings-20260905-1040-delegated-launch-impl-guide-20260905-1040.md#IMPL-2`, `docs/impl-guides/operator-findings-20260905-1040-delegated-launch-impl-guide-20260905-1040.md#IMPL-3`
- State: `blocked`
- Evidence: `pre-admission-blocked-v1`
- Next: direct protected admission required
