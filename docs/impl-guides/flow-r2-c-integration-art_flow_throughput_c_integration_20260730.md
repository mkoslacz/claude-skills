# Flow throughput C integration receipt

- **Guide:** `art_flow_throughput_plan_20260730_r2` (`sha256:92478cbff3a44bf7b1e39137204d386339f0584ef00510c14383796f7ce9e91f`)
- **Integration run / artifact:** `run_flow_throughput_c_integration_20260730` / `art_flow_throughput_c_integration_20260730`
- **Integrated attempt:** `attempt_flow_throughput_c_prompt_review_rebound_20260730`
- **Stranded predecessor retained:** `attempt_flow_throughput_c_prompt_review`
- **Case:** `case_b0165e680869319e81cd92d6`
- **Operation:** cherry-pick from the isolated worktree.
- **Expected ref set:** `sha256:de6258fbcda88450a4253d5f9501ec389809a2cd73289c5a5806ce0b7ec5591b`
- **Result ref set:** `sha256:0178fb174d80cec65e11c0247ded8ca7a116b889c26c6b21fbbcd7b70ffce0cf`

## Binding recovery

The original C attempt was implemented at an earlier graph head, then the
independent snapshot-metadata integration legitimately moved the frontier before
C could be integrated. The original attempt remains immutable and stranded as
the record of that work. This integration uses a new attempt bound at the
current head with exactly the same hypothesis and capability approach; it does
not claim a new strategy or rewrite history.

## Integrated changes

`fd993ab` introduces a deterministic skill-payload checker that discovers every
skill, measures raw and direct-reference payloads, inventories shared payloads,
and validates bounded exception records with an owner, maximum, expiry, and
remediation. Full and delta code-review surfaces now retain the checker result.

The persisted result is implementation evidence only. It does not verify the
capability or close the case; `impl-verify` retains that authority.

## Integration evidence

```text
python3 -m unittest discover -s tests -t .
Ran 822 tests
OK

python3 -m ruff format --check .
python3 -m ruff check .
python3 -m mypy
all clean

python3 -m unittest tests.test_skill_payload_budget
Ran 8 tests
OK

python3 tools/skill_payload_budget.py
exit 1 expected: the remaining start-impl hard-cap breach is owned by IMPL-7
```
