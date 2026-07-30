# Flow throughput B integration receipt

- **Guide:** `art_flow_throughput_plan_20260730_r2` (`sha256:92478cbff3a44bf7b1e39137204d386339f0584ef00510c14383796f7ce9e91f`)
- **Integration run / artifact:** `run_flow_throughput_b_integration_20260730` / `art_flow_throughput_b_integration_20260730`
- **Integrated attempt:** `attempt_flow_throughput_b_snapshot_hygiene_rebound_20260730`
- **Earlier started attempt retained:** `attempt_flow_throughput_b_snapshot_hygiene`
- **Case:** `case_41d1ccc81defd136e0d7c59d`
- **Operation:** cherry-pick from the isolated worktree.
- **Expected ref set:** `sha256:0178fb174d80cec65e11c0247ded8ca7a116b889c26c6b21fbbcd7b70ffce0cf`
- **Result ref set:** `sha256:5707ff478362e7a4f7e014cb2d7ac35414c7b912588c10c8bb2933ea5277f7ec`

## Binding recovery

The first B attempt was opened before C's independent integration moved the
frontier and had not yet recorded progress. It remains immutable in the ledger.
The new attempt binds the identical hypothesis and capability approach at C's
result head; it neither changes the strategy nor creates a competing repair.

## Integrated changes

`4dfadf8` records mypy and Ruff caches as generated snapshot exclusions, so
routine quality tooling can no longer alter the source identity. It also adds a
purpose-bound reuse contract: a cached manifest can be reused only when its
complete normalized exclusion policy, exact digest, and stated purpose match;
a source mutation, policy mismatch, malformed cache record, or authority
boundary produces a fresh snapshot. Historical verification retains the
exclusions stored by each historical manifest rather than reinterpreting it
under current defaults.

The persisted result is implementation evidence only. It does not verify the
capability or close the case; `impl-verify` retains that authority.

## Integration evidence

```text
python3 -m unittest discover -s tests -t . -q
Ran 829 tests
OK

python3 -m unittest tests.test_lineage_v4_validation.SnapshotReuseContractTests -q
Ran 7 tests
OK

python3 -m ruff format --check .
python3 -m ruff check .
python3 -m mypy
all clean

python3 -B references/lineage-v4.py verify-snapshot --root . \
  --manifest .review-lineage/pending/run_flow_throughput_b_integration_20260730.snapshot.json
status complete (`sha256:5707…f7ec`)
```
