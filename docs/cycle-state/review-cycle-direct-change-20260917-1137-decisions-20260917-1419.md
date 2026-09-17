# Decision register — scoped outcome continuous continuation

**Cycle plan:** `docs/impl-guides/review-cycle-direct-change-20260917-1137.md`
**Goal doc:** `docs/impl-guides/scoped-outcome-impl-guide-20260917-1137-goal.md`
**First guide:** `docs/impl-guides/scoped-outcome-impl-guide-20260917-1137.md`
**Parent cycle:** `docs/impl-guides/review-cycle-direct-change-20260917-1137.md`
**Severity floor:** medium
**Start profile:** default
**Generated:** 2026-09-17 14:19:00
**Record rules:** append-only; complete rows written when observed; an empty register is distinct from a missing file. Existing frozen evidence is not rewritten.

**Read back by the loop:** yes — run each entry's exact re-test at every round boundary; append an answer/result instead of rewriting prior entries.
**Guide-me threshold:** 1 unresolved entry; emit the concrete walkthrough when independent feature work is ready or at the terminal step, continuing work that does not depend on the answer.

| # | Gate / card ref | The exact question | Conservative default held while unanswered | Re-test command | Status |
|---|---|---|---|---|---|
| D-01 | scope/policy decision: historical filename gate in `tests.test_lightweight_contract.RepeatableArtifactTests.test_no_tracked_path_component_exceeds_the_write_path_ceiling` | Which permissible treatment should resolve the immutable 234-byte historical artifact versus the unchanged 229-byte guard, after the scoped feature and fresh independent proofs are ready? Any explicit exception would change the gate policy and requires the operator's specific decision; continuing the cycle alone did not grant it. | Leave the historical report, ceiling, boundary and exemptions unchanged; keep the actual full-gate failure red; finish the six independent feature/proof cards and hold live cumulative-clean closing. | `python3 -m unittest tests.test_lightweight_contract.RepeatableArtifactTests.test_no_tracked_path_component_exceeds_the_write_path_ceiling` | open — deferred; no exception or policy edit authorized |

Exact subject: `docs/audits/outcome-review-operator-findings-20260830-1244-learning-ingest-impl-guide-20260830-1406-verify-report-20260830-2318-iv-guide-20260831-0002-verify-report-20260831-2049-iv-guide-20260831-2118-verify-report-20260831-2339-20260913-1203.md`; 234-byte basename, ceiling 229; unchanged blob `2b91ed23599bd3521d2b6a8f3329f18c813ac2ec`, adding commit `46c035599e078d66966c8193fefefa1ced35f1ee`. The two older August filenames already fall under the prior boundary; they are not new repair scope. Read-only investigation found no current general report writer whose repair removes this historical editor-suffix violation. That is an investigation result, not evidence that every possible faithful repair is impossible. No report is renamed and no expected-effect reading is silently retargeted.

The operator's resumed continuous instruction authorizes completion of useful in-scope work and the run-routing limitation recorded in the guide; it does not answer D-01. No finding-decision row, version bump or release action is inferred.

## D-01 operator answer — 2026-09-17

The operator explicitly answered the concrete single-identity proposal: “zatwierdzam wyjatek”. This authorizes only the exact historical path, adding commit and blob named above; it leaves the 229-byte ceiling, original ancestry boundary, other identities, four terminators, six gates and finding closure authorities unchanged. The implementation validates the latest addition, HEAD blob and stage-0 identity, with changed/removed/re-added identity controls. This is a gate-policy decision, not a finding-decision row and it closes no finding. Approval supersedes D-01's earlier unanswered status; test completion is recorded separately after execution.

D-01 re-test: the exact existing filename-ceiling test and both new identity controls completed with exit 0 (3 tests, 4.227 s), retained in `/tmp/scoped-outcome-continuation/filename-policy-tests.log`. This records test behavior; the independent verifier still owns the complete quality-gate verdict.
