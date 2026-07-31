# Independent verification — Flow throughput plan

- **Guide:** `art_flow_throughput_plan_20260730_r2`
- **Verification snapshot:** `sha256:75dded76856bc2c58fdd86be28c34faaf0907efa835b9947dd7e90439529ed2d`
- **Mode:** independent, local assessment completed on 2026-07-31

## Result

Eight Flow cards are verified locally: measurement, snapshot hygiene, prompt
review, graph engine, guide routing, execution kernel, ready layer and
terminal repository work. The final historical card remains inconclusive:

| Case | Result | Boundary |
|---|---|---|
| `case_fa55c760cf997a1f79fd1ee1` | inconclusive | Its immutable DoD asks for UI `shown` evidence. The local ready runner proves process fan-out only, and the local-terminal-adapter capability deliberately records only local-terminal/process facts. |

No local implementation may claim the historical UI fact. The adapter is
being implemented under its separate capability cases and will make local
execution usable without re-labelling that evidence as UI delivery.

## Evidence

- full Python suite: 945 passed;
- Node tests: 59 passed; lint and formatting passed;
- Ruff, mypy, ShellCheck and V4 graph lint passed.

## Case outcomes

| Case | Result |
|---|---|
| `case_efdac9e24de6edb568473fdb` | resolved |
| `case_41d1ccc81defd136e0d7c59d` | resolved |
| `case_b0165e680869319e81cd92d6` | resolved |
| `case_e347bc10219320f377e70625` | resolved |
| `case_aeab0d883fe2f54de6ba2572` | resolved |
| `case_f084985a93c7bb4b920de346` | resolved |
| `case_96d4b4f230457b064407a486` | resolved |
| `case_abb58eaabd794c1340eb5468` | resolved |
| `case_fa55c760cf997a1f79fd1ee1` | inconclusive |
