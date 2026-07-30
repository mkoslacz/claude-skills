# Flow F + Audit A + Audit F integration receipt

- **Guides:** `art_flow_throughput_plan_20260730_r2`
  (`sha256:92478cbff3a44bf7b1e39137204d386339f0584ef00510c14383796f7ce9e91f`)
  and `art_audit_v7_remediation_plan_20260730`.
- **Integration run / artifact:** `run_flow_f_audit_a_audit_f_integration_20260730` /
  `art_flow_f_audit_a_audit_f_integration_20260730`.
- **Attempts:** `attempt_flow_throughput_f_terminal_repository`,
  `attempt_audit_v7_graph_depth_20260730`, and
  `attempt_audit_v7_handoff_contract_20260730`.
- **Cases:** `case_abb58eaabd794c1340eb5468`,
  `case_1a816358d2c4edc85846772e`, and
  `case_e14a7b859b6d91f8e21b3477`.
- **Operation:** ordered cherry-pick into a clean isolated integration worktree.
- **Expected ref set:**
  `sha256:5559eb50f950d2a050866d977e5e9b0e684b1fff4fb14d59fa810d958aafabb0`.
- **Result ref set:**
  `sha256:b22b42c84526d2e1f26e73ed6cccda6c1e53019a918e7b47fd5df3004e60ca2f`.

## Atomic binding

All three attempts started from the same recorded frontier. Flow F owns the
repository-only terminal continuation contract; Audit A owns graph validation;
Audit F owns the bounded handoff gate. Their code surfaces are disjoint except
for documented orchestration references. The primary checkout contained
unrelated, uncommitted changes while this integration was ready, so the
orchestrator preserved that checkout and assembled the candidates in a clean
isolated worktree. The result snapshot is derived from that clean integration
tree only.

## Integrated changes

Flow F implements Flow IMPL-8. Terminal continuation v2 binds an immutable
handoff digest, records local memory-write and delivery facts separately, keeps
v1 readable, and lets repository code report only `unobserved` or
`host_required`, never `shown`. The marker is uniformly adopted and setup
diagnostics dual-read v1/v2 records.

Audit A implements Audit IMPL-1. Graph acyclicity validation is iterative and
has an explicit bounded work budget with a documented rationale, so oversized
or adversarial relationship graphs fail deterministically rather than consuming
unbounded recursion or work.

Audit F implements Audit IMPL-7. The pre-merge gate derives its expectations
from a canonical worker brief, binds a handoff to that brief's digest, resolves
the complete changed-file list from a protection-tagged commit, and rejects
stale, widened, malformed, or unproven handoffs. Its Git inspection is
fail-closed: it accepts only the primary worktree's physical `.git` directory,
uses sterile environment and path resolution, disables replacement refs and
grafts, and preserves raw Unicode path spelling. Isolated worker worktrees
remain implementation locations; merge-gate evaluation runs from the primary
worktree.

## Integration evidence

```text
python3 -m unittest \
  tests.test_start_impl_execution_contract \
  tests.test_start_impl_handoff_contract \
  tests.test_terminal_continuation_router \
  tests.test_terminal_continuation_writer \
  tests.test_terminal_continuation_adoption \
  tests.test_shared_reference_integrity \
  tests.test_lineage_v4_validation -q
235 tests OK (1 skipped)

python3 -B references/lineage-v4.py verify-snapshot --root . \
  --manifest /private/tmp/flow-f-audit-a-audit-f-result-20260730.snapshot.json
status complete (`sha256:b22b…ca2f`)

python3 -B references/lineage-v4.py lint --root .
status complete
```

Independent reviews found and corrected the handoff gate's Git-boundary bypass
classes before integration. These checks are implementation evidence only;
later `impl-verify` owns case closure. Flow Workstream G remains external and
is not represented as a repository success by this receipt.
