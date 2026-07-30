# Integration receipt — quality optional-header correction

- **Guide:** `art_v6_quality_plan_20260730_r2` at `sha256:644923703445e530e5425f2f6b39b652e8da4618bc24b58804dec1ab38a411b1`
- **Attempt:** `attempt_quality_optional_header_correction_20260730`
- **Case:** `case_ebbebf98fa9b6292612f12af`
- **Base ref set:** `repo_claude_skills` / `toolkit` → `sha256:2ffb634ea9da943167028c6b1c18d3bca203b999b2f85b8f2de4b14ae4ca053c`
- **Result ref set:** `repo_claude_skills` / `toolkit` → `sha256:d4e31cf719dea9af1b8efd89ee0ef1d2708801a02d745b690644638b4ef45e77`

## Delivered boundary

The shared findings-table parser now rejects every duplicate normalized heading,
not only a duplicate required fingerprint heading. This makes the parser's
dictionary-shaped `FindingRow.cells` contract explicit: an optional duplicate
can no longer silently overwrite a prior physical cell. The canonical
`FINDINGS_DOCUMENT_COLUMNS_UNREADABLE` refusal occurs before any row, event, or
case is produced.

## Evidence

- A focused temporary-graph regression proves that `Notes` plus normalized
  duplicate `notes` is rejected without appending an event or opening a case.
- The full Python suite passed with 811 tests; branch coverage is 78.4%.
- Ruff format/lint and configured mypy passed; Node tests (21/21), Prettier,
  ESLint, ShellCheck, Bash syntax, and `git diff --check` passed.
- The final canonical snapshot verifies exactly at the stated result ref.

## Boundary still unverified

This integration records a corrective implementation only. It does not close
the defect case, alter the original guide, create a new finding, or claim a
release. The following `impl-verify` record remains the sole closure authority.
