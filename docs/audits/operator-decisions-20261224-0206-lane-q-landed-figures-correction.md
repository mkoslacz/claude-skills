# Operator decisions — correction: the test figures in the four inline `landed` rows of lane Q

**Generated:** 2026-12-24 02:06:23 CET
**Source:** the signer of the round 1 implementation report, who compared the rows with the coordinator's records; the four gate logs `inline-op07.log`, `inline-op08.log`, `inline-gate01.log` and `inline-op05.log`, kept in the evidence directory of lane Q
**Target:** `docs/audits/operator-decisions-20261224-0026-lane-q-inline-landed.md` (committed in `4babfa1c`)

Each row of that register ends with "The commit's targeted gate read `Ran 13 tests …`". That is the last and
smallest of five runs in each log: a script of the delivery session took the wrong line. A committed
register is not edited, so this file corrects it. The first run of each gate reads:

| Commit | Finding | First run of the commit's targeted gate |
|---|---|---|
| `9d1b0c7d` | OP-07 | `Ran 7700 tests in 716.7s across 197 modules (0 failed)` |
| `e9d6f0fb` | OP-08 | `Ran 7700 tests in 712.6s across 197 modules (0 failed)` |
| `eb098086` | full-gate OP-01 | `Ran 7700 tests in 734.9s across 197 modules (0 failed)` |
| `8f2be94e` | OP-05 | `Ran 7700 tests in 848.7s across 197 modules (0 failed)` |

The four decisions, their readings and their commits do not change.

This file closes no finding and records no new decision.
