# Independent verification — proof-integrity end-to-end regression

- **Guide:** `art_proof_integrity_e2e_plan_r2_20260731`
- **Attempt:** `attempt_proof_integrity_e2e_r2_20260731`
- **Verification snapshot:** `sha256:5e2dd3f3b123c24f90ec4c607ffa7c2450a2bf7c5f05fc13abff20edfb426d5c`
- **Mode:** independent, local assessment completed on 2026-07-31

## Result

`case_b8a49c07b8be2a01608cf233` is resolved. The committed regression follows
real guide bytes through the actual dispatcher, guide-bound attempt writer,
v1 literal evidence and the integration consumer. It proves that a missing
marker and a matching-shape wrong digest leave graph state unchanged; it also
retains markerless legacy replay without literal evidence.

## Evidence

- focused execution-contract suite: 38 passed;
- full Python suite: 962 passed;
- Ruff format/check and mypy passed;
- V4 graph lint passed.

The test has no dispatcher or writer mock, and the integration receipt consumes
the canonical evidence digest produced by the real progress record.
