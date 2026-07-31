# Integration receipt — non-waivable start-impl kernel budget

- **Attempt:** `attempt_start_impl_kernel_guard_r2_20260731`
- **Case:** `case_b3950697f0ba9e5ae9611c8f`
- **Base ref:** `sha256:88292a66b79074bacc6ff75625b247dbfddf9afb958d8f80f8f28478f6339b75`
- **Result ref:** `sha256:5e2dd3f3b123c24f90ec4c607ffa7c2450a2bf7c5f05fc13abff20edfb426d5c`
- **Protected commit:** `6dacc3dd805b202d31be443193ce95b277fb46de`

The shared budget checker now owns the 35,000-byte raw execution-kernel ceiling
for `start-impl/SKILL.md`; generic 88,000-byte policy remains unchanged for
other skills. `start-impl` can no longer receive an overflow exception. A
kernel failure retains the real compiled brief measurement, so this policy does
not obtain a green result by dropping execution-payload evidence.

Current checked values are 7,743 raw kernel bytes and a 4,865-byte real
compiled brief. Focused tests cover a 35,001-byte synthetic kernel below the
generic cap and a forbidden 90,000-byte exception. Focused suite: 48 passed;
checker, full Python suite, Ruff format/check and mypy passed. This receipt is
local code evidence only and makes no claim about model tokenization or remote
execution.
