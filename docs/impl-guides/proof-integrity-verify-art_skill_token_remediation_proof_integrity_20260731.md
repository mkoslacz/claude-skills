# Independent verification — proof-integrity remediation

- **Guide:** `art_skill_token_remediation_proof_integrity_plan_20260731`
- **Verification snapshot:** `sha256:75dded76856bc2c58fdd86be28c34faaf0907efa835b9947dd7e90439529ed2d`
- **Mode:** independent, local, read-only assessment completed on 2026-07-31

## Result

The descriptor proof (`case_0b2978fe2f357ee691a32bd9`) is verified. Its
three-parent fixture traces every post-acceptance descriptor-relative
operation, rejects `AT_FDCWD` and foreign descriptors, and covers cleanup.

The v1 evidence binding (`case_b8a49c07b8be2a01608cf233`) is functionally
correct but remains unresolved. The production path stamps
`attempt-progress/v1`, rejects explicit invalid/null contracts, binds literal
evidence to `sha256({attempt_id, work_state, evidence})`, and preserves
markerless legacy replay. An isolated real dispatcher → writer → integration
exercise passed, but the repository has no durable test for that complete path.

## Evidence

- focused descriptor, evidence-binding and dispatcher tests passed;
- full Python suite: 945 passed;
- Ruff format/check, mypy and V4 lint passed;
- snapshot verification passed;
- no code or graph state was changed by this assessment.

## Required correction

Add one committed end-to-end regression using real guide bytes, the actual
dispatcher, non-mocked guide-bound attempt writer, v1 progress and the
integration consumer. It must also prove that a missing marker and a
well-shaped but mismatched digest leave graph state unchanged, while legacy
markerless replay stays readable. This is completion work for the existing
case, not a duplicate finding.

## Case outcomes

| Case | Result |
|---|---|
| `case_0b2978fe2f357ee691a32bd9` | resolved by verification |
| `case_b8a49c07b8be2a01608cf233` | unresolved — durable real-path regression absent |
