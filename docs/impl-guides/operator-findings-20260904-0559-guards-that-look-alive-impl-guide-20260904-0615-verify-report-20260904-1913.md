# Implementation Verification Report

## Verification moment
- **Commit:** `0ff5b5db48b754a31b93b61346ead3f5a61e30be` — report: six of the merged-review-v6 verification findings [IMPL-1..IMPL-6]
- **Missing admission coordinate:** `admitted_writer_owners`
- **Receipt-producing launch call:** `Workflow(script) -> agent(prompt, {model, effort})`
- **Protected admission:** `pre-admission-blocked-v1`

## Card verification

| Card | Outcome | Evidence |
|------|---------|----------|
| `docs/impl-guides/operator-findings-20260904-0559-guards-that-look-alive-impl-guide-20260904-0615.md#IMPL-1` | not checked | Admission facts unavailable. |
| `docs/impl-guides/operator-findings-20260904-0559-guards-that-look-alive-impl-guide-20260904-0615.md#IMPL-2` | not checked | Admission facts unavailable. |
| `docs/impl-guides/operator-findings-20260904-0559-guards-that-look-alive-impl-guide-20260904-0615.md#IMPL-3` | not checked | Admission facts unavailable. |

## Probe results

| Probe | Card | Target | Payload (old → new) | Command | Verdict | Reddened (set difference) |
|-------|------|--------|----------------------|---------|---------|---------------------------|

## Falsifiability samples

| Card | `A` | Sampled | Mutation (old → new) | Reddened (set difference) | Restored |
|------|-----|---------|----------------------|---------------------------|----------|
| `docs/impl-guides/operator-findings-20260904-0559-guards-that-look-alive-impl-guide-20260904-0615.md#IMPL-1` | not measured — pre-admission blocked | 0 — card walk forbidden before semantic verification | — | — | — |
| `docs/impl-guides/operator-findings-20260904-0559-guards-that-look-alive-impl-guide-20260904-0615.md#IMPL-2` | not measured — pre-admission blocked | 0 — card walk forbidden before semantic verification | — | — | — |
| `docs/impl-guides/operator-findings-20260904-0559-guards-that-look-alive-impl-guide-20260904-0615.md#IMPL-3` | not measured — pre-admission blocked | 0 — card walk forbidden before semantic verification | — | — | — |

## Handoff
- Source: `docs/impl-guides/operator-findings-20260904-0559-guards-that-look-alive-impl-guide-20260904-0615.md`, `docs/impl-guides/operator-findings-20260904-0559-guards-that-look-alive-impl-guide-20260904-0615-impl-report-20260904-1825.md`, `none`
- Scope: `docs/impl-guides/operator-findings-20260904-0559-guards-that-look-alive-impl-guide-20260904-0615.md#IMPL-1`, `docs/impl-guides/operator-findings-20260904-0559-guards-that-look-alive-impl-guide-20260904-0615.md#IMPL-2`, `docs/impl-guides/operator-findings-20260904-0559-guards-that-look-alive-impl-guide-20260904-0615.md#IMPL-3`
- State: `blocked`
- Evidence: `pre-admission-blocked-v1`
- Next: direct protected admission required
