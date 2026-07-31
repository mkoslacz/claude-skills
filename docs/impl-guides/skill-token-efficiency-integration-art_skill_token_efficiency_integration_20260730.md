# Integration receipt — Lossless local skill-token efficiency

- **Guide:** `art_skill_token_efficiency_plan_r2_20260730` at `sha256:1b5ae69ab48c57fb8c0102ce6b2e5628cad86f46047b638bf6b80f9373c627ab`
- **Integration run / artifact:** `run_skill_token_efficiency_integration_20260730` / `art_skill_token_efficiency_integration_20260730`
- **Attempts:** `attempt_skill_token_efficiency_graph_20260730`, `attempt_skill_token_efficiency_quality_20260730`
- **Cases:** `case_cf8cf55d3d77ed246cebb0fd`, `case_94350212ede69330afd000f7`
- **Base / expected ref:** `sha256:1170d00294824303894b975112442249b22c4a97f3707020ccd295261e8f39e6`
- **Integrated result ref:** `sha256:b1a46cbc8719233e765b65266f30941b1aa2b19dd8181e7a8d72a3aa47b29d21`
- **Operation:** local cherry-pick from two isolated worktrees plus one mechanical formatter commit.

## Integrated changes

- `0356fe3` adds opt-in `project-cases --compact-output`: default stdout
  remains byte-identical; compact mode publishes a fresh, external,
  byte-exact projection and emits a bounded SHA-256 receipt. It rejects
  unsafe, in-repository, existing, and symlink destinations.
- `e674629` and `b439d3` make passing terminal router tests quiet while
  preserving assertion diagnostics, and make Node coverage retain complete raw
  child bytes in a fresh external evidence file before printing a bounded
  digest-backed result.

## Local quality evidence

| Gate | Result | External evidence |
|---|---|---|
| Affected Python surface: 292 tests | passed | `/private/tmp/skill-token-efficiency-python-affected.log`, 392 bytes, `sha256:cacd4e2480537a48cc612520941042cb6f85389a7b941d45d8b68839db1124de`; receipt `/private/tmp/skill-token-efficiency-python-quality-20260730.receipt.json` |
| Affected Node coverage ratchet | passed | `/private/tmp/skill-token-efficiency-node-affected.log`, 210 bytes, `sha256:dbd8f7f5abea6d185805eef9f5b2db42231b835229ff13b7cda6c0f7a74c8e81`; receipt `/private/tmp/skill-token-efficiency-node-quality-20260730.receipt.json` |
| Full Python suite | passed: 926 tests | package branch coverage: 77.6% |
| Python static gates | passed | Ruff format/check and mypy |
| Full Node suite / coverage / formatter / lint | passed: 56 tests | coverage output retained externally by the runner; Node formatter and lint passed |
| Terminal executable-quality ratchet | passed | 4 tests, 1 measured file |

## Boundary

This receipt records only local merge and quality facts. It is not independent
verification, deployment, release, client-side token telemetry, or proof that a
compact result was shown to a user. Only a later `impl-verify` outcome may set
either case to `verified_resolved`.

## Findings

None.

