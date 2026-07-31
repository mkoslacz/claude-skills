# Snapshot metadata integration receipt

- **Guide:** `art_snapshot_metadata_plan_20260730` (`sha256:f1976f40f325cf571088881e409cf1263c295ee8365446a4ac6d5309c29fccd0`)
- **Integration run / artifact:** `run_snapshot_metadata_integration_20260730` / `art_snapshot_metadata_integration_20260730`
- **Attempt:** `attempt_snapshot_metadata_defaults_20260730`
- **Case:** `case_6ba97a5237a4461f5dedccc5`
- **Operation:** cherry-pick from an isolated worktree.
- **Expected ref set:** `sha256:2d2c988d03886013cd466a6cdae234819cea26f1d49968908e0b80fa557a04e7`
- **Result ref set:** `sha256:de6258fbcda88450a4253d5f9501ec389809a2cd73289c5a5806ce0b7ec5591b`

## Integrated changes

`06a2621` makes `.DS_Store` a default exclusion for fresh snapshots at every
directory depth. Snapshot verification now reconstructs a manifest from its
own complete stored exclusion list, rather than appending defaults introduced
after that manifest was written. This preserves historic verification while
leaving ordinary `.gitignore`d files in scope unless an explicit policy excludes
them.

The persisted result is implementation evidence only. It does not verify the
capability or close the case; `impl-verify` retains that authority.

## Integration evidence

```text
python3 -m unittest tests.test_lineage_v4_validation tests.test_lineage_v4_routing_contract
Ran 364 tests
OK

python3 -m ruff format --check .
285 files already formatted

python3 -m ruff check .
All checks passed!

python3 -m mypy
Success: no issues found in 18 source files
```
