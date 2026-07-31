# Integration receipt — attempt header compatibility

- **Guide:** `art_attempt_header_compatibility_plan_20260730` at `sha256:deecd8ca34d34f15c96e0663390e876cf9d094c0a3e852f9579c7d38c8b236d8`.
- **Attempt:** `attempt_attempt_header_compatibility_20260730`.
- **Cases:** `case_0d83003319a63256300084a5`, `case_720b8d25a7e620e4b13b7f0a`.
- **Base ref set:** `repo_claude_skills` / `toolkit` → `sha256:b187bd8de114ebe56ef6d2a7fd34caf66eb5e85a55c5082a5a9e4c191d6118a7`.
- **Result ref set:** `repo_claude_skills` / `toolkit` → `sha256:55bef93c05458f48934b3ecc1dedc2f95a27fa25bb9453b7d0f55c46740979dc`.
- **Integration run / artifact:** `run_attempt_header_compatibility_integration_20260730` / `art_attempt_header_compatibility_integration_20260730`.

## Integrated boundary

The parser now recognizes only the pre-existing, byte-bound legacy presentation
forms: one complete code span for identifier/digest values, the exact inline or
immediately adjacent continuation form, and canonical bare headers for new
guides. It still derives every semantic digest independently from literal text;
it neither normalizes arbitrary Markdown nor changes a historical guide byte.

The dispatcher now writes an external worker brief only after its dedicated
guide-bound attempt writer succeeds. A rejected writer leaves an absent output
absent and leaves an existing output untouched, while valid output remains the
same canonical JSON as stdout.

This is a `manual_hotfix` integration only because the single ready workstream
was completed directly in the shared checkout rather than cherry-picked from a
worktree. It binds the already-open attempt, result snapshot, and evidence; it
does not characterize the repair as out-of-pipeline or verified.

## Evidence

- `afea4f5` adds the strict historical-token and adjacency grammar together
  with focused accepted, malformed, and production-writer boundary coverage.
- `299d575` preserves an existing external output and keeps its creation after
  the authoritative append.
- Focused gates passed: 35 dispatch tests and 108 affected-surface tests.
- The full `python3 -m unittest discover -s tests -t . -q` suite exited
  successfully on the result tree.
- `verify-snapshot` completed for
  `.review-lineage/pending/attempt-header-compatibility-result-20260730.snapshot.json`.
- The `start-impl` postflight resolve completed before this integration.

## Refusal boundary retained

Compatibility remains presentation-only. The known 37 historical headers with
missing or genuinely noncanonical semantic values remain refused; the change
does not create a legacy-digest bypass or mass-reissue authorization.

## Boundary still unverified

This receipt records implementation and integration only. It neither resolves
the two capability cases nor claims push, deployment, host display, or live
delivery; a separate `impl-verify` run retains that authority.
