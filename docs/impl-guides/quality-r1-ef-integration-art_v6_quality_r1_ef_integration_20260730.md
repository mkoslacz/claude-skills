# Quality round 1E/F integration receipt

- **Guide:** `art_v6_quality_plan_20260730_r2` (`sha256:644923703445e530e5425f2f6b39b652e8da4618bc24b58804dec1ab38a411b1`)
- **Integration run / artifact:** `run_v6_quality_r1_ef_integration_20260730` / `art_v6_quality_r1_ef_integration_20260730`
- **Attempts:** `attempt_v6_ingress_truth_20260730`, `attempt_v6_polish_output_20260730`
- **Cases:** `case_ebbebf98fa9b6292612f12af`, `case_a9a6c1e8d8921b899ea757df`, `case_1c6c1fc2e37a901cc1f1a28a`
- **Operation:** cherry-pick from two isolated worktrees.
- **Expected ref set:** `sha256:044437bbf5ad8c7f9857b543f1c9d04622caabe871cb17c17d0835782af4285d`
- **Result ref set:** `sha256:52cbd68cea7efbebf92cb4f04f861a6d1ea185da49c26cc9ff07616500d42fc4`

## Integrated changes

`4d16eff` adds the shared Polish operational-output profile, a narrow policy
exception, active brain-memory and goal-loop consumers, and substantive language
contract tests. `aa348a4` makes the findings parser reject duplicate normalized
required headers before admission, and reports the persistence of non-bootstrap
ingress separately from postflight health for review, findings and merged-review
routes. Bootstrap rollback remains a non-persisted result.

The snapshot includes both implementations; generated `node_modules` remains
excluded by the round-1A repository convention while committed source, lockfile
and policy files remain in scope.

## Integration evidence

The integration checkout produced:

```text
python3 -m unittest discover -s tests -t .
Ran 775 tests in 15.764s
OK (skipped=1)

python3 -m ruff format --check --cache-dir /private/tmp/quality-r1-ef-ruff .
259 files already formatted

python3 -m ruff check --cache-dir /private/tmp/quality-r1-ef-ruff .
All checks passed!

python3 -m mypy --cache-dir /private/tmp/quality-r1-ef-mypy
Success: no issues found in 18 source files

python3 -m coverage run --branch -m unittest discover -s tests -t .
Ran 775 tests in 30.560s
OK (skipped=1)
TOTAL 78.4%

(cd design-prototype/tools && npm ci && npm run test && npm run format:check && npm run lint)
3 tests passed; Prettier and ESLint passed.

git ls-files -z -- '*.sh' | xargs -0 shellcheck --severity=error
exit 0
```

The persisted result is implementation evidence only. It does not verify the
underlying observations and does not close any case; `impl-verify` retains that
authority.
