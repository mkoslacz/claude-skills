# Independent verification — start-impl kernel guard

- **Guide:** `art_start_impl_kernel_guard_plan_r3_20260731`
- **Attempt:** `attempt_start_impl_kernel_guard_r3_20260731`
- **Verification snapshot:** `sha256:5e2dd3f3b123c24f90ec4c607ffa7c2450a2bf7c5f05fc13abff20edfb426d5c`
- **Mode:** independent, local assessment completed on 2026-07-31

## Result

`case_b3950697f0ba9e5ae9611c8f` is resolved. `start-impl` now has an enforced
35,000-byte kernel limit, has no exemption path, retains a compiled brief when
the limit rejects a run, and reports the same measured facts in Markdown and
JSON. The current kernel is 7,743 bytes and a real brief is 4,865 bytes.

## Evidence

- focused payload/contract suite: 48 passed, including the 35,001-byte refusal
  and exception rejection;
- full Python suite: 962 passed;
- Ruff format/check, mypy and V4 graph lint passed.

The earlier r2 integration-head mismatch remains an immutable failed attempt;
r3 re-bound the same bounded change to the actual frontier before integration.
