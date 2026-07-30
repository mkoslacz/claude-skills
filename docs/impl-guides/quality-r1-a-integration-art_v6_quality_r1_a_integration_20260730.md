# Quality round 1A integration receipt

- **Guide:** `art_v6_quality_plan_20260730_r2` (`sha256:644923703445e530e5425f2f6b39b652e8da4618bc24b58804dec1ab38a411b1`)
- **Integration run / artifact:** `run_v6_quality_r1_a_integration_20260730` / `art_v6_quality_r1_a_integration_20260730`
- **Attempt:** `attempt_v6_quality_foundation_20260730`
- **Cases:** `case_32ca312635d8e3f046f777dc`, `case_bb05d9b203f3bc7a2c37fec9`, `case_2b0a334315563bb5a6d71c49`
- **Operation:** cherry-pick from the isolated foundation worktree, followed by a committed repository-wide snapshot convention update.
- **Expected ref set:** `sha256:207e1cd280dc340acf887d0ea4942becb0891e1e749dfb90f67b9873851c2795`
- **Result ref set:** `sha256:044437bbf5ad8c7f9857b543f1c9d04622caabe871cb17c17d0835782af4285d`

## Integrated changes

`faa9694` applies the required standalone Ruff formatting pass. `c430bc0`
adds the Python formatter/type gate, bounded retrieval-evaluator stdout, a
Node 22 tool-quality lane with native hermetic seam tests, and ShellCheck.
`585a897` records the needed `node_modules` snapshot exclusion: local `npm ci`
output is generated machine state while the package manifest and lockfile stay
in scope.

The evaluator now bounds pending stdout records (64) and individual protocol
lines (256 KiB), reads fixed-size chunks, wakes waiting requests deterministically
on a named protocol failure, and closes the child resources. The Node tests use
injected Firebase, browser and Git seams and do not contact external services.

## Integration evidence

The integration checkout produced:

```text
python3 -m unittest discover -s tests -t .
Ran 766 tests in 13.739s
OK (skipped=1)

python3 -m ruff format --check --cache-dir /private/tmp/quality-a-integration-ruff .
257 files already formatted

python3 -m ruff check --cache-dir /private/tmp/quality-a-integration-ruff .
All checks passed!

python3 -m mypy --cache-dir /private/tmp/quality-a-integration-mypy
Success: no issues found in 18 source files

python3 -m coverage run --branch -m unittest discover -s tests -t .
Ran 766 tests in 27.260s
OK (skipped=1)
TOTAL 78.3%

(cd design-prototype/tools && npm ci && npm run test && npm run format:check && npm run lint)
3 tests passed; Prettier and ESLint passed.

git ls-files -z -- '*.sh' | xargs -0 shellcheck --severity=error
exit 0
```

The persisted result is implementation evidence only. It does not verify the
underlying observations and does not close any case; `impl-verify` retains that
authority.
