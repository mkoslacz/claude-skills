# Integration receipt — audit V7 executable quality

- **Guide:** `art_audit_v7_remediation_plan_20260730` at `sha256:a490d2dcae713634ab72548686e2c4e8b150b38404799850e5bf81654ea2d992`.
- **Attempt:** `attempt_audit_v7_executable_quality_20260730`.
- **Cases:** `case_37b727a130acf90da45f57bf` and `case_272b60f8dd01b11c5262b6ed`.
- **Base ref set:** `repo_claude_skills` / `toolkit` → `sha256:dfb4d9026a508b5f34b2a569bd701e2a1541016bbd0742cd7cbdad33449d271b`.
- **Result ref set:** `repo_claude_skills` / `toolkit` → `sha256:1170d00294824303894b975112442249b22c4a97f3707020ccd295261e8f39e6`.
- **Integration run / artifact:** `run_audit_v7_executable_quality_integration_20260730` / `art_audit_v7_executable_quality_integration_20260730`.

## Integrated boundary

The converter executables now expose testable local seams while retaining their
CLI behavior. Hermetic fixtures exercise public success, hostile-input, cleanup,
and atomic-promotion paths without Chrome, Firebase, a browser, or a network.
The repository owns a versioned Node and terminal-tool coverage baseline and a
ratchet that rejects a declared executable surface below that baseline.

The dependency-audit policy validates normalized local input with an exact,
expiring exception identity: advisory, package, path, owner, review date,
expiry, and reason. It rejects malformed, new, expired, unmatched, and
unavailable evidence without requiring a registry connection.

## Evidence

- `dc6c59e` cherry-picks the isolated C implementation into the current branch.
- Full Python `unittest` passed 916 tests; Ruff format/check and mypy passed.
- The Node suite passed 52 tests; Node executable coverage ratchet, formatter,
  and lint passed. The terminal quality suite passed 3 tests and its coverage
  ratchet exceeded its recorded line and branch floors.
- The result snapshot was verified before this receipt is recorded.
- The start-impl postflight resolver completed while the attempt's base and
  result evidence were both current.

## Boundary still unverified

No real `npm audit` was run locally or in CI and no exception was invented. The
policy is executable and its fixture coverage is complete, but the first actual
registry audit and its resulting remediation-or-exception decision require a
separate authorized external invocation. This receipt therefore claims neither
that evidence nor independent verification or release.
