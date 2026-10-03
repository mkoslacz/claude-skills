# Independent review: outcome measurement recovery

**Result: FAIL.** Reviewed immutable toolkit candidate `66bef9e2757d18a0e0c0117ca9b3a1be1c8b42fe` against baseline `7d95025327a7489d45c35d8a95b318d5e8a5b9fc` in the clean detached validation worktree. The reviewer authored none of the candidate production code or tests. No consumer command, validation, measurement, mutation or publication was performed. Every execution below concerns retained account-free synthetic repositories.

## Findings

### P1 — Protected launch does not repeat the public lifecycle eligibility check

`tools/outcome_measurement_recovery.py:940` validates structural source, original failure and operator evidence, but does not reconstruct the ledger, cycle phase or accounting. Only `prepare()` performs that reconstruction. The public launch path accepts an external context and calls `validate_context()`; its fresh broker repeats the same incomplete check. A caller-created context therefore bypasses the eligibility enforced by prepare, even with genuine native original failure, permission, current writer collection, fresh protected owner and actual broker tool events.

Two retained demonstrations establish the resulting inconsistency:

1. `probe_stall.py` / `stall-result.json`: the first attempted later-observation fixture has an **invalid retained ledger delta**. Both ordinary prepare and public resume refuse `ledger deltas differ from retained observation snapshots`. Rebuilding the launch context at the same clean HEAD nevertheless yields native protected dispatch exit 0, a collected achieved reading and additive publication `15bc0a7a5a98cf3bfd76e7d474ce813b2d98c0fe`. The canonical guard reports no errors and no open findings while public resume still refuses. This case is not claimed as a derived STALL.
2. `probe_derived_stop.py` / `derived-stop-result.json`: a second genuine unchanged O5 observation is committed after O4 and before the original closing reports. With every original report explicitly supplied, both public resume and prepare refuse `a stall stop cannot consume closing outcomes`. Manually assembling the ordinary external launch context still yields native protected dispatch exit 0, collection and achieved publication `a5d3b1278a764daa6a5f704435c322fb950dd8bb`; the canonical guard again reports no errors and no open findings, while resume preserves its STALL refusal. The sibling no-outcomes probe instead fails the canonical-set check because it omits committed reports, and is not used as STALL evidence.

These are two demonstrations of one missing admission boundary. Restore the same public phase, history and accounting eligibility at the actual protected launch/admission boundary, binding the unchanged accounting input. Keep committed report validation free from recursive guard/resume calls. A protected native verdict must not make a context that never passed cycle eligibility authoritative for canonical closure.

### P2 — A repair inside the consumer checkout is accepted as external

`tools/outcome_measurement_recovery.py:765` only compares root equality. A distinct Git repository at `consumer/.git/nested-infrastructure` satisfies the check despite being physically inside the consumer root. The public `prepare()` accepts its real commit, changed file and exact hashes. This does not meet the documented external-repair boundary and allows ignored nested infrastructure to escape the intended separation from the product checkout.

`probe_product_and_nested.py`, `product-and-nested-result.json` and `nested-accepted-context.json` retain the accepted request. Require path containment exclusion after resolving physical roots, using the established external-path policy. This control did not launch a recovery measurement or close a finding.

## Passed negative control

The same third fixture changes a real product input in `README.md` after clean conformance. Executing its tiny synthetic marker changes `marker=present` to `marker=absent`. Public prepare correctly refuses `product input changed since clean conformance: README.md`. This is a passing refusal, not a finding.

## Execution and evidence limits

The protected fixture substitutes the model process with an account-free native-protocol process and substitutes the final marker measurement/readiness. Production context capture, protected admission, current writer collection, native broker requests and responses, one-use permission policy, collection, report validation, canonical closure and public replay all execute. No fabricated tool outputs are supplied directly to the report validator. The ordinary public resume checks run as real subprocess commands; exact argv/stdout/stderr are retained in result JSON and adjacent logs.

The first two retained fixtures include real synthetic Git history, seven original roots, sixteen original refs, the O1 correction, excluded O2 and actual O4; the additional O5 is explicit. Their original outcome history is retained. The collected recovery reports record measurement cost 0.25 seconds and zero added implementation attempts. Public resume does not succeed in either negative fixture, so no successful terminal or complete happy-path validation is claimed.

The account-free runtime's original protected evidence directories remain referenced by the native contexts. `evidence-manifest.json` additionally inventories copied retained protected evidence, the external scripts, native files and result logs. Native originals and their referenced absolute paths remain the authority; copies do not authenticate themselves.

The full new module, guard/phase/resume integration, fixture/test code and dedicated contract were read. The supplied author test results are not represented as independent execution. Full achieved/off-target/unavailable and terminal controls are deferred to the corrected immutable candidate. No production source or test was edited during this review.
