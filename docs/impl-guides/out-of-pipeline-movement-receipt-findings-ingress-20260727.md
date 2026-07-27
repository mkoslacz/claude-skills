# Out-of-pipeline movement receipt — `ingest-findings` feature commits

- **Project:** `project_claude_skills` / `github.com/mkoslacz/claude-skills`
- **Run:** `run_movement_findings_ingress_20260727` (`integration`)
- **Operation:** `manual_hotfix`
- **Expected head set:** `repo_claude_skills`/`toolkit` @ `sha256:7ae66e02de5099fa96abf007ba6545a480c6f0d376c5d83e3c4937d419dc406f`
- **Result ref set:** `repo_claude_skills`/`toolkit` @ `sha256:55c312bb14ebf150303b7efa38e303707ce1402a606ae39883a9e3fccbd891df`
- **Attempts:** none. **Cases:** none.

## What moved the code

Two commits landed directly on `main` after the v3 verification pinned
`sha256:7ae66e02…`, neither of them through `/start-impl`:

- `d792d48` — the `ingest-findings` command: `lineage/ingress.py` (+129),
  `lineage/model.py` (+65), `lineage/cli.py` (+29), `lineage/__init__.py`,
  `impl-guide/SKILL.md`, `references/lineage-v4.md`, `CHANGELOG.md`, and a new
  `tests/test_lineage_v4_findings_ingress.py` (+184).
- `e5ff853` — one line in `CLAUDE.md` recording that a report's planning window
  closes when the head moves past it.

## Boundary

This record moves `current_refs` and asserts nothing else. It claims no repair,
names no case and carries no attempt, evidence, closure or release state. Where
any of the above carried work, the honest record is still this event **plus a
real attempt and verification afterwards** — this receipt does not stand in for
either.

## Snapshot scope

`--exclude docs/audits --exclude docs/impl-guides`, unioned with
`DEFAULT_EXCLUSIONS`. 110 entries, 0 bytecode. The same scope produced the
verified `sha256:7ae66e02…` at 109 entries; the single additional entry is
`tests/test_lineage_v4_findings_ingress.py`.
