# Flow A + audit E atomic integration receipt

- **Guides:** `art_flow_throughput_plan_20260730_r2` (`sha256:92478cbff3a44bf7b1e39137204d386339f0584ef00510c14383796f7ce9e91f`) and `art_audit_v7_remediation_plan_20260730` (`sha256:a490d2dcae713634ab72548686e2c4e8b150b38404799850e5bf81654ea2d992`).
- **Integration run / artifact:** `run_flow_a_audit_e_integration_20260730` / `art_flow_a_audit_e_integration_20260730`.
- **Attempts:** `attempt_flow_throughput_a_measurement_rebound_20260730`, `attempt_audit_v7_review_schema_20260730`.
- **Retained immutable candidate:** `attempt_flow_throughput_a_measurement`.
- **Cases:** `case_efdac9e24de6edb568473fdb`, `case_0dd1e35b506143d3b49f1a98`.
- **Operation:** atomic cherry-pick from two disjoint isolated worktrees.
- **Expected ref set:** `sha256:5707ff478362e7a4f7e014cb2d7ac35414c7b912588c10c8bb2933ea5277f7ec`.
- **Result ref set:** `sha256:9cba3e707b6b7ccf201ee087554f943c00a8d5913c1d27e658aa243286862799`.

## Atomic binding

Both implementations began from the same recorded frontier and touch disjoint
ownership surfaces. Flow A's first candidate remains immutable after the
frontier moved; its rebound has the identical hypothesis and approach at the
recorded source frontier. Audit E remains bound to its original guide,
hypothesis, and root cause. This integration records the pair together, so
neither produces a partial cross-guide release state.

## Integrated changes

Flow A (`37a0a91`, corrected by `fb16518`) adds a real-shape throughput profile
with 61 moves: 58 carry moves and explicit `revert`, `rollback`, and `override`
barriers. The profile now collects executable model/resolver/schema counters
rather than relying on fixture metadata. It proves carry behavior before the
barrier, refuses a stale pre-barrier source afterward, and accepts a valid
post-barrier source.

Audit E (`9ea2262`) makes `Type` a required canonical column in full and delta
review findings. The ingress derives keys, fingerprints, and titles from the
final parsed table and keeps `Area` strict rather than silently substituting it
for `Type`. Fixtures exercise parser-to-fingerprint-to-receipt continuity.

The persisted result is implementation evidence only. It does not verify either
capability or close either case; `impl-verify` retains that authority.

## Integration evidence

```text
python3 -m unittest discover -s tests -t . -q
Ran 839 tests
OK

python3 -m unittest tests.test_review_findings_schema -q
Ran 13 tests
OK

python3 -m ruff format --check .
python3 -m ruff check .
python3 -m mypy
all clean

python3 -B references/lineage-v4.py lint --root .
status complete

python3 -B references/lineage-v4.py verify-snapshot --root . \\
  --manifest .review-lineage/pending/run_flow_a_audit_e_integration_20260730.snapshot.json
status complete (`sha256:9cba…2799`)
```
