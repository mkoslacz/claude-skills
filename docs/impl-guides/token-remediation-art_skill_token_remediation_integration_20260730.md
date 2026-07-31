# Integration receipt — Local token-efficiency remediation

- **Guide:** art_skill_token_remediation_plan_20260730 at sha256:a4257df7bbb4ae523092d30a0b6e4683b117d7350754bf6d77a6d6b7773cc249.
- **Integration run / artifact:** run_skill_token_remediation_integration_20260730 / art_skill_token_remediation_integration_20260730.
- **Attempts:** attempt_skill_token_remediation_graph_20260730, attempt_skill_token_remediation_quality_20260730.
- **Cases:** case_9d813bdb714db5b314efc5f1, case_83d4d3ae2bd4565d0de6e1d1.
- **Base / expected ref:** sha256:b1a46cbc8719233e765b65266f30941b1aa2b19dd8181e7a8d72a3aa47b29d21.
- **Integrated result ref:** sha256:6cb1af3a332e0f0df7481c7e1c3501c6284596c40139d570ce95aa1c804a53f7.
- **Operation:** local cherry-pick from two isolated worktrees.

## Integrated changes

- Root commit d79d1eb, preserved worker tag impl-save/A-1fed0ba924a7a71aba467dead19ad3231716c6ef: compact graph publication now walks and retains no-follow directory descriptors, uses descriptor-relative create, link, cleanup, and fsync operations, and rejects a parent-directory symlink or deterministic swap without a checkout write.
- Root commit 878c2a6, preserved worker tag impl-save/B-2a93c05f1352da90c7039247c992da196e9bc032: the successful Node coverage result is one bounded JSON receipt with evidence_path, test count, digest, and byte count for explicit and generated temporary evidence paths.

## Local quality evidence

| Gate | Result | External evidence |
|---|---|---|
| Affected graph Python surface | 274 passed | /private/tmp/skill-token-remediation-quality-1l4v9f/python-affected.log, 374 bytes, sha256:2dbd3c86637ae3afbb802f7d665baff4c5d3318fad35772a7398070facba3bd2; receipt /private/tmp/skill-token-remediation-quality-1l4v9f/python.receipt.json |
| Affected Node coverage ratchet | 56 tests passed | /private/tmp/skill-token-remediation-quality-1l4v9f/node-affected.log, 431 bytes, sha256:b6b4501e816ed838f7c7a5e765a4052a47812db0c7c42cce763b986e7ff6b868; byte-exact transcript /private/tmp/skill-token-remediation-quality-1l4v9f/node-transcript.log; receipt /private/tmp/skill-token-remediation-quality-1l4v9f/node.receipt.json |
| Full Python suite | 929 passed | lineage branch coverage 77.7%, above the configured 73 floor |
| Python static gates | passed | Ruff format/check and mypy |
| Full Node suite | 56 passed | test coverage succeeded in explicit and default evidence modes |
| Node static gates | passed | Prettier check and ESLint |
| Terminal quality regression | 4 passed | router success path remains quiet |

## Boundary

This receipt records local merge and quality facts only. It is not independent verification, deployment, release, network evidence, or a client-side token metric. Only a later impl-verify outcome may resolve either remediation case or the original capability cases.

## Findings

None.
