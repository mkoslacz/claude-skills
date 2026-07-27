# Out-of-pipeline code movement receipt — 1.21.0 change set

- **Recorded by:** `/impl-guide` routing preflight, 2026-07-27
- **Operation:** `manual_hotfix` — attemptless movement record
- **Toolkit version:** 1.21.0

## What this receipt is

The graph's `current_refs` stood at
`sha256:cc437f6797a3ebc648c0024484eb54319c08555da3f8f9e30d00640b63c00c3d`, the
head pinned by the v4 code review's ingress. A canonical snapshot of the working
tree at the active repository/component scope
(`repo_claude_skills` / `toolkit`, exclusions: defaults ∪ `docs/audits` ∪
`docs/impl-guides`) returned
`sha256:66f5ad57eb272cbe91a5e69cb4cd315198f5fa7a9a91ac5146d10209dd2fc184` and
verified `complete`. One graph head, tree ahead of the recorded head: the state
`### Out-of-pipeline code movement` in `references/lineage-v4.md` describes.

The disagreement was confirmed against the tree before this record was written,
not inferred from a `STALE_CODE_HEAD` string — `verify-snapshot` against the
review's own manifest returned two `SNAPSHOT_EXTRA` and fourteen
`SNAPSHOT_CHANGED` paths, so this is a real movement and not a stale request.

## What moved

The 1.21.0 change set — case `kind` (`defect` / `capability`), the
ingress-carried code head, and `proposal` ingress — landed on disk with no
integration recording it.

Added:

- `tests/test_lineage_v4_case_kind_and_head_carry.py`
- `tests/test_lineage_v4_proposal_ingress.py`

Changed:

- `lineage/model.py`, `lineage/ingress.py`, `lineage/resolver.py`,
  `lineage/cli.py`, `lineage/__init__.py`
- `tests/lineage_test_support.py`, `tests/test_lineage_v4_planner_contract.py`,
  `tests/test_lineage_v4_review_ingress.py`,
  `tests/test_lineage_v4_routing_contract.py`
- `references/lineage-v4.md`, `impl-guide/SKILL.md`
- `CLAUDE.md`, `CHANGELOG.md`, `version.txt` (1.19.0 → 1.21.0)

State of the tree at this ref: `python3 -m unittest discover -s tests -t .`
reports `Ran 354 tests … OK`.

## What this receipt does not claim

No repair, no closure, no attempt, no release, no deployment. `attempt_ids` and
`case_ids` are both empty. It records only that code arrived at a head the graph
can now describe, so that this planning run's guide binds to a revision the
graph holds and `/start-impl` opens its attempts on a current head.

The v4 code review's sixteen cases are untouched by this event. Every one of
them was re-confirmed present against this new ref while the plan was written;
that confirmation is evidence for the cards, not a change of case state.
