# Integration receipt — re-bound start-impl kernel guard

- **Attempt:** `attempt_start_impl_kernel_guard_r3_20260731`
- **Case:** `case_b3950697f0ba9e5ae9611c8f`
- **Base ref:** `sha256:88292a66b79074bacc6ff75625b247dbfddf9afb958d8f80f8f28478f6339b75`
- **Result ref:** `sha256:5e2dd3f3b123c24f90ec4c607ffa7c2450a2bf7c5f05fc13abff20edfb426d5c`
- **Protected commit:** `6dacc3dd805b202d31be443193ce95b277fb46de`

This is the sanctioned current-head re-binding for the already-implemented
kernel guard. The r2 attempt and its registered but unused integration receipt
remain untouched after strict head ordering rejected their binding. This fresh
receipt attaches only the r3 attempt to the current head.

Fresh focused evidence: 48 tests passed; current raw kernel is 7,743 bytes
under the non-waivable 35,000-byte limit; the real compiled brief is 4,865
bytes; the 35,001-byte synthetic kernel and forbidden `start-impl` exception
remain rejecting regressions. No code, tag, historic event or generic budget
was changed by the re-bind.
