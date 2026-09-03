# Implementation Verification Report

## Verification moment
- **Commit:** `aaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaa` — fixture
- **Missing admission coordinate:** `accepted_model`
- **Receipt-producing launch call:** `python3 tools/protected_runtime_record.py --preflight`
- **Protected admission:** `pre-admission-blocked-v1`

## Card verification

| Card | Outcome | Evidence |
|------|---------|----------|
| `docs/impl-guides/guide.md#IMPL-01` | not checked | Admission facts unavailable. |
| `docs/impl-guides/guide.md#IMPL-02` | not checked | Admission facts unavailable. |

## Probe results

| Probe | Card | Target | Payload (old → new) | Command | Verdict | Reddened (set difference) |
|-------|------|--------|----------------------|---------|---------|---------------------------|

## Falsifiability samples

| Card | `A` | Sampled | Mutation (old → new) | Reddened (set difference) | Restored |
|------|-----|---------|----------------------|---------------------------|----------|
| `docs/impl-guides/guide.md#IMPL-01` | not measured — pre-admission blocked | 0 — card walk forbidden before semantic verification | — | — | — |
| `docs/impl-guides/guide.md#IMPL-02` | not measured — pre-admission blocked | 0 — card walk forbidden before semantic verification | — | — | — |

## Handoff
- Source: `docs/impl-guides/guide.md`, `docs/impl-guides/impl.md`, `none`
- Scope: `docs/impl-guides/guide.md#IMPL-01`, `docs/impl-guides/guide.md#IMPL-02`
- State: `blocked`
- Evidence: `pre-admission-blocked-v1`
- Next: direct protected admission required
