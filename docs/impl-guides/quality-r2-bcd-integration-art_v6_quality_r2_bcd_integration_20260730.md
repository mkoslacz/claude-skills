# Quality round 2 B/C/D integration receipt

- **Guide:** `art_v6_quality_plan_20260730_r2` (`sha256:644923703445e530e5425f2f6b39b652e8da4618bc24b58804dec1ab38a411b1`)
- **Integration run / artifact:** `run_v6_quality_r2_bcd_integration_20260730` / `art_v6_quality_r2_bcd_integration_20260730`
- **Attempts:** `attempt_v6_comments_boundary_20260730`, `attempt_v6_frame_dump_20260730`, `attempt_v6_changelog_scale_20260730`
- **Cases:** `case_c0b5e342e8f94fc702dce79f`, `case_8668c371a6820a9a9247a129`, `case_3ac8c2bf8dfd6fe0fc564164`, `case_754bf3f3f9b6110bbd7dc777`
- **Operation:** cherry-pick from three isolated worktrees.
- **Expected ref set:** `sha256:52cbd68cea7efbebf92cb4f04f861a6d1ea185da49c26cc9ff07616500d42fc4`
- **Result ref set:** `sha256:d0b56f06376d20267637b15b6f938e4ffc85f0938552c42b5dd4f261e14135da`

## Integrated changes

`8284fe2` replaces executable comments configuration with the shared
`comments.config.json` and `comments.config.schema.json` boundary in both the
credentialed CLI and browser. It rejects malformed or malicious bytes before
credentials/Firebase, pages threads by `createdAt` plus document ID, bounds
detail reads, and keeps browser summaries and later-page cursors stable across
subscription updates.

`d6e1573` and the formatting follow-up `c67dabf` validate finite, capped frame
dump settings before any directory or child process work. Every child-process
completion path settles once and cleans its temporary output. `2bbc90b` bounds
changelog history collection and maps round tags through one injected Git
topology pass instead of per-entry subprocess calls.

The persisted result is implementation evidence only. It does not verify the
underlying observations and does not close any case; `impl-verify` retains that
authority.

## Integration evidence

The integration checkout produced:

```text
python3 -m unittest discover -s tests -t .
Ran 776 tests in 12.883s
OK (skipped=1)

python3 -m ruff format --check .
260 files already formatted

python3 -m ruff check .
All checks passed!

python3 -m mypy
Success: no issues found in 18 source files

python3 -m coverage run --branch -m unittest discover -s tests -t .
Ran 776 tests in 27.421s
OK (skipped=1)
TOTAL 78.4%

(cd design-prototype/tools && npm ci && npm run test && npm run format:check && npm run lint)
21 tests passed; Prettier and ESLint passed.

git ls-files -z -- '*.sh' | xargs -0 shellcheck --severity=error
exit 0
```
