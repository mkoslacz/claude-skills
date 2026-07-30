# Flow D + E integration receipt

- **Guide:** `art_flow_throughput_plan_20260730_r2`
  (`sha256:92478cbff3a44bf7b1e39137204d386339f0584ef00510c14383796f7ce9e91f`).
- **Integration run / artifact:** `run_flow_d_e_integration_20260730` /
  `art_flow_d_e_integration_20260730`.
- **Attempts:** `attempt_flow_throughput_d_graph_engine`,
  `attempt_flow_throughput_e_execution_kernel`.
- **Cases:** `case_e347bc10219320f377e70625`,
  `case_aeab0d883fe2f54de6ba2572`,
  `case_f084985a93c7bb4b920de346`, `case_96d4b4f230457b064407a486`.
- **Operation:** ordered cherry-pick from the two isolated worktrees.
- **Expected ref set:**
  `sha256:9cba3e707b6b7ccf201ee087554f943c00a8d5913c1d27e658aa243286862799`.
- **Result ref set:**
  `sha256:5559eb50f950d2a050866d977e5e9b0e684b1fff4fb14d59fa810d958aafabb0`.

## Atomic binding

Both attempts started from the same recorded frontier and their ownership
surfaces are disjoint: Flow D owns the lineage engine while Flow E owns the
execution-kernel contract. The root branch integrated Flow D first
(`c03da33` as `2e37b5b`) and then Flow E (`42df50e` as `309e60f`, hardened by
`5a90378` as `a21a53c`). The recorded result snapshot is the canonical
post-integration tree, not a claim that either capability is verified or
resolved.

## Integrated changes

Flow D implements IMPL-4 and IMPL-5. It interns canonical ref-set signatures,
memoizes carried-forward closure, reuses a single locked projection for normal
append validation, and adds a recoverable narrow verification batch without a
generic arbitrary-event transaction.

Flow E implements IMPL-6 and IMPL-7. It provides the quality-gate ladder and
round-manifest contract, phase-specific implementation references, compiled
minimal worker briefs, exact-base refusals, collision-safe preservation tags,
and hardened external-output creation. Its receipt and manifest data
distinguish caller assertions from repository-derived facts; neither creates
lineage or host-delivery evidence.

## Integration evidence

```text
python3 -m unittest discover -s tests -t . -q
OK

python3 -m ruff format --check .
python3 -m ruff check .
python3 -m mypy
all clean

python3 -B references/lineage-v4.py lint --root .
status complete

python3 tools/skill_payload_budget.py --root . --format text
PASS (start-impl kernel: 5,562 B; compiled brief: 4,400 B)

python3 -B references/lineage-v4.py verify-snapshot --root . \\
  --manifest .review-lineage/pending/run_flow_d_e_integration_20260730.snapshot.json
status complete (`sha256:5559…abb0`)
```

Independent code reviews of both integrated workstreams found no confirmed P0
or P1 issue. These checks remain implementation evidence only; later
`impl-verify` owns any case closure.
