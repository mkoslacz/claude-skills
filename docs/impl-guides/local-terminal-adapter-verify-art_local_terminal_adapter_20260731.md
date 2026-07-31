# Independent verification — local terminal adapter

- **Guide:** `art_local_terminal_adapter_plan_20260731`
- **Verification snapshot:** `sha256:75dded76856bc2c58fdd86be28c34faaf0907efa835b9947dd7e90439529ed2d`

## Result

Both capability cards are verified locally.

| Case | Result | Evidence |
|---|---|---|
| `case_e16414c02471d2c29a1cd7d3` | resolved | Full prepared payload is re-derived, terminal controls fail closed, `render` emits byte-exact handoff bytes before a separate local-only receipt. |
| `case_60599644eb6a9b8b158f0153` | resolved | `run-ready` forwards only the declared argv to the existing runner; shared documentation and adoption tests preserve separate render/process receipts. |

## Boundaries verified

Neither mode writes `.review-lineage` or claims `shown`, UI delivery, host
observation, verification, release or deployment. A render receipt asserts
only a local terminal write; a ready-layer receipt remains process-only.

## Gates

- focused adapter/ready/router suite: 55 passed;
- full Python suite: 945 passed;
- Node suite: 59 passed; Node coverage, lint and format passed;
- Ruff format/check, mypy and V4 lint passed.
