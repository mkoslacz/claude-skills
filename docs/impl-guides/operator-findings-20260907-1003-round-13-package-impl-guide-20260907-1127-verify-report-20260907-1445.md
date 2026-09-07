# Implementation Verification Report

## Verification moment
- **Commit:** `e0ad89e780c52c36287f5bf4ea3fab6ac54f308d` — report: round 13 delivers all 24 cards — design-prototype leaves and the wave boundary becomes a tool
- **Missing admission coordinate:** `admitted_writer_rows`
- **Receipt-producing launch call:** `Workflow(script) -> agent(prompt, {model, effort})`
- **Protected admission:** `pre-admission-blocked-v1`

## Card verification

| Card | Outcome | Evidence |
|------|---------|----------|
| `docs/impl-guides/operator-findings-20260907-1003-round-13-package-impl-guide-20260907-1127.md#IMPL-1` | not checked | Admission facts unavailable. |
| `docs/impl-guides/operator-findings-20260907-1003-round-13-package-impl-guide-20260907-1127.md#IMPL-2` | not checked | Admission facts unavailable. |
| `docs/impl-guides/operator-findings-20260907-1003-round-13-package-impl-guide-20260907-1127.md#IMPL-3` | not checked | Admission facts unavailable. |
| `docs/impl-guides/operator-findings-20260907-1003-round-13-package-impl-guide-20260907-1127.md#IMPL-4` | not checked | Admission facts unavailable. |
| `docs/impl-guides/operator-findings-20260907-1003-round-13-package-impl-guide-20260907-1127.md#IMPL-5` | not checked | Admission facts unavailable. |
| `docs/impl-guides/operator-findings-20260907-1003-round-13-package-impl-guide-20260907-1127.md#IMPL-6` | not checked | Admission facts unavailable. |
| `docs/impl-guides/operator-findings-20260907-1003-round-13-package-impl-guide-20260907-1127.md#IMPL-7` | not checked | Admission facts unavailable. |
| `docs/impl-guides/operator-findings-20260907-1003-round-13-package-impl-guide-20260907-1127.md#IMPL-8` | not checked | Admission facts unavailable. |
| `docs/impl-guides/operator-findings-20260907-1003-round-13-package-impl-guide-20260907-1127.md#IMPL-9` | not checked | Admission facts unavailable. |
| `docs/impl-guides/operator-findings-20260907-1003-round-13-package-impl-guide-20260907-1127.md#IMPL-10` | not checked | Admission facts unavailable. |
| `docs/impl-guides/operator-findings-20260907-1003-round-13-package-impl-guide-20260907-1127.md#IMPL-11` | not checked | Admission facts unavailable. |
| `docs/impl-guides/operator-findings-20260907-1003-round-13-package-impl-guide-20260907-1127.md#IMPL-12` | not checked | Admission facts unavailable. |
| `docs/impl-guides/operator-findings-20260907-1003-round-13-package-impl-guide-20260907-1127.md#IMPL-13` | not checked | Admission facts unavailable. |
| `docs/impl-guides/operator-findings-20260907-1003-round-13-package-impl-guide-20260907-1127.md#IMPL-14` | not checked | Admission facts unavailable. |
| `docs/impl-guides/operator-findings-20260907-1003-round-13-package-impl-guide-20260907-1127.md#IMPL-15` | not checked | Admission facts unavailable. |
| `docs/impl-guides/operator-findings-20260907-1003-round-13-package-impl-guide-20260907-1127.md#IMPL-16` | not checked | Admission facts unavailable. |
| `docs/impl-guides/operator-findings-20260907-1003-round-13-package-impl-guide-20260907-1127.md#IMPL-17` | not checked | Admission facts unavailable. |
| `docs/impl-guides/operator-findings-20260907-1003-round-13-package-impl-guide-20260907-1127.md#IMPL-18` | not checked | Admission facts unavailable. |
| `docs/impl-guides/operator-findings-20260907-1003-round-13-package-impl-guide-20260907-1127.md#IMPL-19` | not checked | Admission facts unavailable. |
| `docs/impl-guides/operator-findings-20260907-1003-round-13-package-impl-guide-20260907-1127.md#IMPL-20` | not checked | Admission facts unavailable. |
| `docs/impl-guides/operator-findings-20260907-1003-round-13-package-impl-guide-20260907-1127.md#IMPL-21` | not checked | Admission facts unavailable. |
| `docs/impl-guides/operator-findings-20260907-1003-round-13-package-impl-guide-20260907-1127.md#IMPL-22` | not checked | Admission facts unavailable. |
| `docs/impl-guides/operator-findings-20260907-1003-round-13-package-impl-guide-20260907-1127.md#IMPL-23` | not checked | Admission facts unavailable. |
| `docs/impl-guides/operator-findings-20260907-1003-round-13-package-impl-guide-20260907-1127.md#IMPL-24` | not checked | Admission facts unavailable. |

## Probe results

| Probe | Card | Target | Payload (old → new) | Command | Verdict | Reddened (set difference) |
|-------|------|--------|----------------------|---------|---------|---------------------------|

## Falsifiability samples

| Card | `A` | Sampled | Mutation (old → new) | Reddened (set difference) | Restored |
|------|-----|---------|----------------------|---------------------------|----------|
| `docs/impl-guides/operator-findings-20260907-1003-round-13-package-impl-guide-20260907-1127.md#IMPL-1` | not measured — pre-admission blocked | 0 — card walk forbidden before semantic verification | — | — | — |
| `docs/impl-guides/operator-findings-20260907-1003-round-13-package-impl-guide-20260907-1127.md#IMPL-2` | not measured — pre-admission blocked | 0 — card walk forbidden before semantic verification | — | — | — |
| `docs/impl-guides/operator-findings-20260907-1003-round-13-package-impl-guide-20260907-1127.md#IMPL-3` | not measured — pre-admission blocked | 0 — card walk forbidden before semantic verification | — | — | — |
| `docs/impl-guides/operator-findings-20260907-1003-round-13-package-impl-guide-20260907-1127.md#IMPL-4` | not measured — pre-admission blocked | 0 — card walk forbidden before semantic verification | — | — | — |
| `docs/impl-guides/operator-findings-20260907-1003-round-13-package-impl-guide-20260907-1127.md#IMPL-5` | not measured — pre-admission blocked | 0 — card walk forbidden before semantic verification | — | — | — |
| `docs/impl-guides/operator-findings-20260907-1003-round-13-package-impl-guide-20260907-1127.md#IMPL-6` | not measured — pre-admission blocked | 0 — card walk forbidden before semantic verification | — | — | — |
| `docs/impl-guides/operator-findings-20260907-1003-round-13-package-impl-guide-20260907-1127.md#IMPL-7` | not measured — pre-admission blocked | 0 — card walk forbidden before semantic verification | — | — | — |
| `docs/impl-guides/operator-findings-20260907-1003-round-13-package-impl-guide-20260907-1127.md#IMPL-8` | not measured — pre-admission blocked | 0 — card walk forbidden before semantic verification | — | — | — |
| `docs/impl-guides/operator-findings-20260907-1003-round-13-package-impl-guide-20260907-1127.md#IMPL-9` | not measured — pre-admission blocked | 0 — card walk forbidden before semantic verification | — | — | — |
| `docs/impl-guides/operator-findings-20260907-1003-round-13-package-impl-guide-20260907-1127.md#IMPL-10` | not measured — pre-admission blocked | 0 — card walk forbidden before semantic verification | — | — | — |
| `docs/impl-guides/operator-findings-20260907-1003-round-13-package-impl-guide-20260907-1127.md#IMPL-11` | not measured — pre-admission blocked | 0 — card walk forbidden before semantic verification | — | — | — |
| `docs/impl-guides/operator-findings-20260907-1003-round-13-package-impl-guide-20260907-1127.md#IMPL-12` | not measured — pre-admission blocked | 0 — card walk forbidden before semantic verification | — | — | — |
| `docs/impl-guides/operator-findings-20260907-1003-round-13-package-impl-guide-20260907-1127.md#IMPL-13` | not measured — pre-admission blocked | 0 — card walk forbidden before semantic verification | — | — | — |
| `docs/impl-guides/operator-findings-20260907-1003-round-13-package-impl-guide-20260907-1127.md#IMPL-14` | not measured — pre-admission blocked | 0 — card walk forbidden before semantic verification | — | — | — |
| `docs/impl-guides/operator-findings-20260907-1003-round-13-package-impl-guide-20260907-1127.md#IMPL-15` | not measured — pre-admission blocked | 0 — card walk forbidden before semantic verification | — | — | — |
| `docs/impl-guides/operator-findings-20260907-1003-round-13-package-impl-guide-20260907-1127.md#IMPL-16` | not measured — pre-admission blocked | 0 — card walk forbidden before semantic verification | — | — | — |
| `docs/impl-guides/operator-findings-20260907-1003-round-13-package-impl-guide-20260907-1127.md#IMPL-17` | not measured — pre-admission blocked | 0 — card walk forbidden before semantic verification | — | — | — |
| `docs/impl-guides/operator-findings-20260907-1003-round-13-package-impl-guide-20260907-1127.md#IMPL-18` | not measured — pre-admission blocked | 0 — card walk forbidden before semantic verification | — | — | — |
| `docs/impl-guides/operator-findings-20260907-1003-round-13-package-impl-guide-20260907-1127.md#IMPL-19` | not measured — pre-admission blocked | 0 — card walk forbidden before semantic verification | — | — | — |
| `docs/impl-guides/operator-findings-20260907-1003-round-13-package-impl-guide-20260907-1127.md#IMPL-20` | not measured — pre-admission blocked | 0 — card walk forbidden before semantic verification | — | — | — |
| `docs/impl-guides/operator-findings-20260907-1003-round-13-package-impl-guide-20260907-1127.md#IMPL-21` | not measured — pre-admission blocked | 0 — card walk forbidden before semantic verification | — | — | — |
| `docs/impl-guides/operator-findings-20260907-1003-round-13-package-impl-guide-20260907-1127.md#IMPL-22` | not measured — pre-admission blocked | 0 — card walk forbidden before semantic verification | — | — | — |
| `docs/impl-guides/operator-findings-20260907-1003-round-13-package-impl-guide-20260907-1127.md#IMPL-23` | not measured — pre-admission blocked | 0 — card walk forbidden before semantic verification | — | — | — |
| `docs/impl-guides/operator-findings-20260907-1003-round-13-package-impl-guide-20260907-1127.md#IMPL-24` | not measured — pre-admission blocked | 0 — card walk forbidden before semantic verification | — | — | — |

## Handoff
- Source: `docs/impl-guides/operator-findings-20260907-1003-round-13-package-impl-guide-20260907-1127.md`, `docs/impl-guides/operator-findings-20260907-1003-round-13-package-impl-guide-20260907-1127-impl-report-20260907-1434.md`, `none`
- Scope: `docs/impl-guides/operator-findings-20260907-1003-round-13-package-impl-guide-20260907-1127.md#IMPL-1`, `docs/impl-guides/operator-findings-20260907-1003-round-13-package-impl-guide-20260907-1127.md#IMPL-2`, `docs/impl-guides/operator-findings-20260907-1003-round-13-package-impl-guide-20260907-1127.md#IMPL-3`, `docs/impl-guides/operator-findings-20260907-1003-round-13-package-impl-guide-20260907-1127.md#IMPL-4`, `docs/impl-guides/operator-findings-20260907-1003-round-13-package-impl-guide-20260907-1127.md#IMPL-5`, `docs/impl-guides/operator-findings-20260907-1003-round-13-package-impl-guide-20260907-1127.md#IMPL-6`, `docs/impl-guides/operator-findings-20260907-1003-round-13-package-impl-guide-20260907-1127.md#IMPL-7`, `docs/impl-guides/operator-findings-20260907-1003-round-13-package-impl-guide-20260907-1127.md#IMPL-8`, `docs/impl-guides/operator-findings-20260907-1003-round-13-package-impl-guide-20260907-1127.md#IMPL-9`, `docs/impl-guides/operator-findings-20260907-1003-round-13-package-impl-guide-20260907-1127.md#IMPL-10`, `docs/impl-guides/operator-findings-20260907-1003-round-13-package-impl-guide-20260907-1127.md#IMPL-11`, `docs/impl-guides/operator-findings-20260907-1003-round-13-package-impl-guide-20260907-1127.md#IMPL-12`, `docs/impl-guides/operator-findings-20260907-1003-round-13-package-impl-guide-20260907-1127.md#IMPL-13`, `docs/impl-guides/operator-findings-20260907-1003-round-13-package-impl-guide-20260907-1127.md#IMPL-14`, `docs/impl-guides/operator-findings-20260907-1003-round-13-package-impl-guide-20260907-1127.md#IMPL-15`, `docs/impl-guides/operator-findings-20260907-1003-round-13-package-impl-guide-20260907-1127.md#IMPL-16`, `docs/impl-guides/operator-findings-20260907-1003-round-13-package-impl-guide-20260907-1127.md#IMPL-17`, `docs/impl-guides/operator-findings-20260907-1003-round-13-package-impl-guide-20260907-1127.md#IMPL-18`, `docs/impl-guides/operator-findings-20260907-1003-round-13-package-impl-guide-20260907-1127.md#IMPL-19`, `docs/impl-guides/operator-findings-20260907-1003-round-13-package-impl-guide-20260907-1127.md#IMPL-20`, `docs/impl-guides/operator-findings-20260907-1003-round-13-package-impl-guide-20260907-1127.md#IMPL-21`, `docs/impl-guides/operator-findings-20260907-1003-round-13-package-impl-guide-20260907-1127.md#IMPL-22`, `docs/impl-guides/operator-findings-20260907-1003-round-13-package-impl-guide-20260907-1127.md#IMPL-23`, `docs/impl-guides/operator-findings-20260907-1003-round-13-package-impl-guide-20260907-1127.md#IMPL-24`
- State: `blocked`
- Evidence: `pre-admission-blocked-v1`
- Next: direct protected admission required
