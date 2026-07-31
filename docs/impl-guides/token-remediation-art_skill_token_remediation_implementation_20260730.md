# Implementation Report — Local token-efficiency remediation

## Semantic retrieval

- **Semantic summary:** Fixed the two verification-discovered gaps in lossless local output: descriptor-anchored graph evidence publication and retrievable Node coverage receipts.
- **Delivery state:** implemented and integrated locally; independent verification remains pending.
- **Provenance:** guide art_skill_token_remediation_plan_20260730; attempts attempt_skill_token_remediation_graph_20260730 and attempt_skill_token_remediation_quality_20260730; integration evt_skill_token_remediation_integration_20260730.
- **Boundary:** no deployment, release, network audit, client-side tokenizer, or user-display fact is claimed.

## Summary

- **Source guide:** docs/impl-guides/token-remediation-art_skill_token_remediation_plan_20260730.md.
- **Source verification:** docs/impl-guides/token-efficiency-art_skill_token_efficiency_verify_20260730.md.
- **Cards:** 2 total | ✅ 2 | ❌ 0 | ⏸️ 0.
- **Source ref / result ref:** sha256:b1a46cbc8719233e765b65266f30941b1aa2b19dd8181e7a8d72a3aa47b29d21 → sha256:6cb1af3a332e0f0df7481c7e1c3501c6284596c40139d570ce95aa1c804a53f7.
- **Versioning:** no version or changelog change was part of this remediation.

## Results

| IMPL | Title | Status | Files changed | Evidence |
|---|---|---|---|---|
| IMPL-1 | Eliminate compact-output parent-directory races | ✅ | lineage/cli.py, tests/test_lineage_v4_projection.py, references/lineage-v4.md | All compact publication operations use retained no-follow directory descriptors; static symlink and injected parent-swap cases fail closed without a checkout artifact. |
| IMPL-2 | Name every retained Node coverage transcript | ✅ | design-prototype/tools/quality/run-node-coverage.js, its tests and README | Success emits a compact parseable receipt with the actual external path, count, digest, and byte count in explicit and generated-temporary modes. |

## Architectural changes

- Compact project-cases publication is now capability-based rather than path-reopened: the verified directory descriptor chain owns creation, temporary writes, hard-link publication, cleanup, and directory fsync. A changed parent link is a refusal, never a redirected write.
- Node coverage separates compact receipt from transcript bytes while retaining the actual evidence locator. The receipt schema is designed for direct parsing and its success line cannot occur on a child or persistence failure.

## Quality evidence

- Affected graph surface: 274 Python tests passed; external receipt and log at /private/tmp/skill-token-remediation-quality-1l4v9f/python.receipt.json and /private/tmp/skill-token-remediation-quality-1l4v9f/python-affected.log.
- Affected Node coverage: 56 tests passed; byte-exact external transcript digest sha256:73913f2b5aa211294856c77f64cd4a16f8db1d46fa69ca5bc9c23b9949e521aa and receipt at /private/tmp/skill-token-remediation-quality-1l4v9f/node.receipt.json.
- Full Python suite: 929 tests passed; lineage branch coverage 77.7%, above the configured 73 floor.
- Full Node suite: 56 tests passed; coverage passed in explicit and default-path modes.
- Ruff format/check, mypy, Prettier check, ESLint, and terminal continuation quality tests passed.

## Deviations from plan

None. The descriptor-chain implementation deliberately fails closed on platforms without both O_NOFOLLOW and O_DIRECTORY; an optional evidence transport must not restore a filesystem race for portability.

## Failed / skipped cards

None.

## Findings

None.

## Continuation facts

- **Commits:** d79d1eb, 878c2a6.
- **Protection tags preserved:** impl-save/A-1fed0ba924a7a71aba467dead19ad3231716c6ef; impl-save/B-2a93c05f1352da90c7039247c992da196e9bc032.
- **Attempts:** attempt_skill_token_remediation_graph_20260730, attempt_skill_token_remediation_quality_20260730.
- **State:** implemented / integrated / unverified. A separate impl-verify may resolve the remedial cases and then reassess the original capability cases.

# Lineage

- **Project:** project_claude_skills / github.com/mkoslacz/claude-skills.
- **Guide:** art_skill_token_remediation_plan_20260730 at sha256:a4257df7bbb4ae523092d30a0b6e4683b117d7350754bf6d77a6d6b7773cc249.
- **Integration receipt:** art_skill_token_remediation_integration_20260730 at sha256:bd8d18671cf98bafb6672c757652067a34e1c56b77ee925be72f226794590037.
- **Run / artifact:** run_skill_token_remediation_implementation_20260730 / art_skill_token_remediation_implementation_20260730.
- **Graph frontier before report finalization:** evt_skill_token_remediation_integration_20260730.
