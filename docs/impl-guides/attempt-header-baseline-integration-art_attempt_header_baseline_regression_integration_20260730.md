# Integration receipt — attempt header baseline regression

- **Guide:** `art_attempt_header_baseline_regression_plan_20260730` at `sha256:77baf2b6ec86b698e5f0344a4ec3930d6d954110dc67f0931624b5d37b221913`.
- **Attempt:** `attempt_attempt_header_baseline_regression_20260730`.
- **Cases:** `case_70d98def184fc4748b431f57`, `case_d546047a2e3fd42115d39347`.
- **Base ref set:** `repo_claude_skills` / `toolkit` → `sha256:9cedfbb05378aef67f5d24b75028d42a4a3033756c77611a7df75ae3eebef965`.
- **Result ref set:** `repo_claude_skills` / `toolkit` → `sha256:b187bd8de114ebe56ef6d2a7fd34caf66eb5e85a55c5082a5a9e4c191d6118a7`.
- **Integration run / artifact:** `run_attempt_header_baseline_regression_integration_20260730` / `art_attempt_header_baseline_regression_integration_20260730`.

## Integrated boundary

The direct sequential workstream is now bound to one committed result snapshot,
without changing the existing guide-bound attempt writer. The fixture advances
its private causal cursor after every checked append, so subsequent disposable
synthetic attempts use the actual frontier rather than creating an unreconciled
multi-head fixture. The corresponding instructions now describe the dedicated
dispatcher and the current lineage module inventory literally.

This is a `manual_hotfix` integration only because the single ready workstream
was completed directly in the shared checkout rather than cherry-picked from a
worktree. It binds an already-open attempt, its result snapshot, and its
evidence; it is not an out-of-pipeline repair and it does not claim verification.

## Evidence

- Commit `5f9e716` (`fix(profile): retain fixture causal cursor`) changes only
  `lineage/profile_harness.py`, `CLAUDE.md`,
  `references/start-impl-routing.md`, and `references/start-impl-dispatch.md`.
- The targeted gate recorded for the attempt passed 269 tests.
- The prior full baseline recorded 4 errors and 4 failures; the fresh full
  `python3 -m unittest discover -s tests -t . -q` invocation exited successfully
  on the result tree.
- `verify-snapshot` completed for
  `.review-lineage/pending/attempt-header-baseline-regression-result-20260730.snapshot.json`.
- The `start-impl` postflight resolve completed before this integration.

## Boundary still unverified

This receipt records implementation and integration only. It neither resolves
the two capability cases nor claims push, deployment, or live delivery; a
separate `impl-verify` run retains that authority.
