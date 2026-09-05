# Implementation Verification Report

## Verification moment
- **Commit:** `c0246c6457ff44f872fff0a2cf6ecff266258ca2` — chore: stage table records round 4 as delivered and its verification as owed
- **Protected admission:** `pre-admission-blocked-v1`
- **Missing admission coordinate:** `admitted_writer_rows`
- **Receipt-producing launch call:** `Workflow(script) -> agent(prompt, {model, effort})`

## Card verification

| Card | Outcome | Evidence |
|------|---------|----------|
| `docs/impl-guides/operator-findings-20260905-1225-convergence-provenance-impl-guide-20260905-1330.md#IMPL-1` | not checked | Admission facts unavailable. |
| `docs/impl-guides/operator-findings-20260905-1225-convergence-provenance-impl-guide-20260905-1330.md#IMPL-2` | not checked | Admission facts unavailable. |
| `docs/impl-guides/operator-findings-20260905-1225-convergence-provenance-impl-guide-20260905-1330.md#IMPL-3` | not checked | Admission facts unavailable. |
| `docs/impl-guides/operator-findings-20260905-1225-convergence-provenance-impl-guide-20260905-1330.md#IMPL-4` | not checked | Admission facts unavailable. |
| `docs/impl-guides/operator-findings-20260905-1225-convergence-provenance-impl-guide-20260905-1330.md#IMPL-5` | not checked | Admission facts unavailable. |
| `docs/impl-guides/operator-findings-20260905-1225-convergence-provenance-impl-guide-20260905-1330.md#IMPL-6` | not checked | Admission facts unavailable. |
| `docs/impl-guides/operator-findings-20260905-1225-convergence-provenance-impl-guide-20260905-1330.md#IMPL-7` | not checked | Admission facts unavailable. |
| `docs/impl-guides/operator-findings-20260905-1225-convergence-provenance-impl-guide-20260905-1330.md#IMPL-8` | not checked | Admission facts unavailable. |

## Probe results

| Probe | Card | Target | Payload (old → new) | Command | Verdict | Reddened (set difference) |
|-------|------|--------|----------------------|---------|---------|---------------------------|

## Falsifiability samples

| Card | `A` | Sampled | Mutation (old → new) | Reddened (set difference) | Restored |
|------|-----|---------|----------------------|---------------------------|----------|
| `docs/impl-guides/operator-findings-20260905-1225-convergence-provenance-impl-guide-20260905-1330.md#IMPL-1` | not measured — pre-admission blocked | 0 — card walk forbidden before semantic verification | — | — | — |
| `docs/impl-guides/operator-findings-20260905-1225-convergence-provenance-impl-guide-20260905-1330.md#IMPL-2` | not measured — pre-admission blocked | 0 — card walk forbidden before semantic verification | — | — | — |
| `docs/impl-guides/operator-findings-20260905-1225-convergence-provenance-impl-guide-20260905-1330.md#IMPL-3` | not measured — pre-admission blocked | 0 — card walk forbidden before semantic verification | — | — | — |
| `docs/impl-guides/operator-findings-20260905-1225-convergence-provenance-impl-guide-20260905-1330.md#IMPL-4` | not measured — pre-admission blocked | 0 — card walk forbidden before semantic verification | — | — | — |
| `docs/impl-guides/operator-findings-20260905-1225-convergence-provenance-impl-guide-20260905-1330.md#IMPL-5` | not measured — pre-admission blocked | 0 — card walk forbidden before semantic verification | — | — | — |
| `docs/impl-guides/operator-findings-20260905-1225-convergence-provenance-impl-guide-20260905-1330.md#IMPL-6` | not measured — pre-admission blocked | 0 — card walk forbidden before semantic verification | — | — | — |
| `docs/impl-guides/operator-findings-20260905-1225-convergence-provenance-impl-guide-20260905-1330.md#IMPL-7` | not measured — pre-admission blocked | 0 — card walk forbidden before semantic verification | — | — | — |
| `docs/impl-guides/operator-findings-20260905-1225-convergence-provenance-impl-guide-20260905-1330.md#IMPL-8` | not measured — pre-admission blocked | 0 — card walk forbidden before semantic verification | — | — | — |

## Handoff
- Source: `docs/impl-guides/operator-findings-20260905-1225-convergence-provenance-impl-guide-20260905-1330.md`, `docs/impl-guides/operator-findings-20260905-1225-convergence-provenance-impl-guide-20260905-1330-impl-report-20260905-1736.md`, `none`
- Scope: `docs/impl-guides/operator-findings-20260905-1225-convergence-provenance-impl-guide-20260905-1330.md#IMPL-1`, `docs/impl-guides/operator-findings-20260905-1225-convergence-provenance-impl-guide-20260905-1330.md#IMPL-2`, `docs/impl-guides/operator-findings-20260905-1225-convergence-provenance-impl-guide-20260905-1330.md#IMPL-3`, `docs/impl-guides/operator-findings-20260905-1225-convergence-provenance-impl-guide-20260905-1330.md#IMPL-4`, `docs/impl-guides/operator-findings-20260905-1225-convergence-provenance-impl-guide-20260905-1330.md#IMPL-5`, `docs/impl-guides/operator-findings-20260905-1225-convergence-provenance-impl-guide-20260905-1330.md#IMPL-6`, `docs/impl-guides/operator-findings-20260905-1225-convergence-provenance-impl-guide-20260905-1330.md#IMPL-7`, `docs/impl-guides/operator-findings-20260905-1225-convergence-provenance-impl-guide-20260905-1330.md#IMPL-8`
- State: `blocked`
- Evidence: `pre-admission-blocked-v1`
- Next: direct protected admission required
