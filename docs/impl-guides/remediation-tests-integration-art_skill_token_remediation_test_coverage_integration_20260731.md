# Integration receipt — Local remediation test coverage

- **Guide:** art_skill_token_remediation_test_coverage_plan_20260731 at sha256:068970eaf28b2806a8105cffcbb028dbb86131212d2f1f600642cd01b053a648.
- **Integration run / artifact:** run_skill_token_remediation_test_coverage_integration_20260731 / art_skill_token_remediation_test_coverage_integration_20260731.
- **Attempts:** attempt_skill_token_remediation_test_descriptor_20260731, attempt_skill_token_remediation_test_node_20260731.
- **Cases:** case_0b2978fe2f357ee691a32bd9, case_99adb6520fdb45cc131b6abe.
- **Base / expected ref:** sha256:6cb1af3a332e0f0df7481c7e1c3501c6284596c40139d570ce95aa1c804a53f7.
- **Integrated result ref:** sha256:afd0d1f71762992f72e28764f992902ef2f063f4b907293fffbd5bc6a399e930.
- **Operation:** local cherry-pick from two isolated worktrees, followed by a formatting/documentation commit.

## Integrated changes

- Root commit f0549f9 carries worker commit d018418 (preserved tag `impl-save/A-d01841872e1ec2ffe9a25344cbb8cf76d54eadb6`): a nested-target regression records every post-acceptance descriptor-relative `mkdir`, `open`, `lstat`, `link`, `unlink`, and `fsync`; a forced late directory-fsync failure leaves neither final output nor a temporary file.
- Root commit 4a85d65 carries worker commit 357b27e (preserved tag `impl-save/B-357b27e6094aa0397bc1622b99480a81b3694ce4`): malformed coverage output and evidence persistence failure retain evidence but never print a success receipt; a real package command independently verifies digest and byte count for both explicit and generated evidence paths without recursive coverage execution.
- Root commit 5cb38ab formats the test additions and records the durable regression boundary in `CLAUDE.md` and `docs/pipeline-notes.md`; no runtime contract changed in that commit.

## Local quality evidence

| Gate | Baseline | Final result |
|---|---:|---:|
| Full Python suite | 929 passed | 930 passed |
| Affected descriptor surface | n/a | 39 passed |
| Full Node suite | 56 passed | 59 passed |
| Affected Node coverage surface | n/a | 9 passed |
| Python static gates | n/a | Ruff format/check and mypy passed |
| Python branch coverage | 77.7% | 77.7%, above the configured 73% floor |
| Node static gates | n/a | Prettier check and ESLint passed |
| Node coverage wrapper | n/a | passed; receipt recorded 59 tests with externally retrievable transcript |

The full Python and Node baseline logs remain outside the repository under `/private/tmp`; all final gates were run locally against result ref `sha256:afd0d1f71762992f72e28764f992902ef2f063f4b907293fffbd5bc6a399e930`.

## Boundary

This receipt records local integration and quality facts only. It is not independent verification, deployment, release, network evidence, or a client-side token metric. Only a later `impl-verify` outcome may resolve these two regression cases, the two remediation cases, or the original capability cases.

## Findings

None.
