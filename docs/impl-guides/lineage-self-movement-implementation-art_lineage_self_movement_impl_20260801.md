# Implementation Report — Lineage self-movement

- **Guide:** `art_lineage_self_movement_plan_20260801`
- **Guide digest:** `sha256:b191b5e4d209869e2c9388ae1d86c17491cbd6c89591074a2ea9fe368aab97ea`
- **Date:** 2026-08-01
- **Toolkit version:** 4.1.0

## Lineage

- **Project:** `project_claude_skills` / `github.com/mkoslacz/claude-skills`
- **Case:** `case_46af27ef65ad6c5af15469be`
- **Implementation run / artifact:** `run_lineage_self_movement_impl_20260801` / `art_lineage_self_movement_impl_20260801`
- **Graph frontier before report finalization:** `evt_lineage_self_movement_recovery_integration_20260801`
- **Semantic implementation ref:** `git:02a40137c9c73899ae3b46cfffa8ddfa3eeedf5b`
- **Attempts:**
  - `attempt_lineage_self_movement_20260801` — `hyp_d4f68acb8e9fdab3` / `sha256:d4f68acb8e9fdab35a826905019e8ad2f75243af46f4befe235f987be499397b`; root cause `sha256:00564018dfb9ddae9d0bcb9640517edf70dcd545d445cc2f3fe5136f349b1a2f`; implemented and integrated by `evt_lineage_self_movement_integration_20260801` at `git:114ff18ae989ad4a01023b6cbb656b4ae244f0eb`.
  - `attempt_lineage_self_movement_recovery_20260801` — retry opened only after the full suite exposed the bootstrap-recovery regression; hypothesis `hyp_61e901bb920db439` / `sha256:61e901bb920db43961dff8a274b807a48ec4f79a898b190552ae1058c04bc29b`; root cause `sha256:dcbad0c6022d942a5c2c66831b39a21473434b1bb8a025a96bbdd20133b396c1`; implemented and integrated by `evt_lineage_self_movement_recovery_integration_20260801` at `git:02a40137c9c73899ae3b46cfffa8ddfa3eeedf5b`.
- **Closure boundary:** both attempts are implemented with unverified evidence. This report records no `verification_recorded` event and does not set the case to `verified_resolved`.

## Semantic retrieval

- **Semantic summary:** The V4 graph now keeps immutable event transactions in a repository-local Git-ref sidecar, so graph writes do not dirty the tracked checkout; a dedicated finalizer atomically binds an artifact run, its exact committed bytes, and the resulting graph ref.
- **Delivery state:** implemented and integrated; independently unverified.
- **Source provenance:** `art_lineage_self_movement_plan_20260801`, based on `art_lean_defect_repair_20260731`.
- **Retrieval terms:** Git-ref sidecar, pipeline settlement, self-generated stale head, cutover marker, direct finalization commit, external movement refusal.

## Result

The recursive write path was removed without creating a new automatic movement
exception:

- `lineage/storage.py` owns content-addressed sidecar transactions under
  `refs/review-lineage/v4/transactions/*`, byte-exact migration, cutover-marker
  validation, explicit fetch, collision handling, and Git-common-dir support.
- `lineage/settlement.py` owns one bounded final document commit. It accepts
  only the one direct, non-merge child of the prepared source ref and verifies
  its allow-listed paths plus bound document bytes.
- `lineage/model.py` and the CLI route document producers through atomic
  finalizers; generic writers cannot publish `pipeline_settlement` or a
  verification closure. Retry/recovery is fail-closed for both artifact and
  verification finalization chains.
- All graph-touching skills and shared references now use the same sidecar,
  cutover, fetch, and finalization boundary. Legacy event files are a
  byte-preserved import source only.
- `.gitattributes` preserves event bytes across an `autocrlf` clone.

## Cutover record

The real legacy graph was migrated before source integration, with no synthetic
case, attempt, integration, observation, or closure:

```text
legacy events:        71
transaction ref:      refs/review-lineage/v4/transactions/a291a38f6ab8af069dd1582baba72eb779b3f32f9a76560d418108bd190eeb45
transaction digest:   sha256:a291a38f6ab8af069dd1582baba72eb779b3f32f9a76560d418108bd190eeb45
cutover marker:       .review-lineage/v4/cutover.json
post-cutover lint:    complete, one frontier
```

The historical `f18a518 → 4228be6` movement was imported byte-for-byte because
it belongs to the legacy graph. It has no case, attempt, or evidence binding
for `case_46af27ef65ad6c5af15469be`; it is explicitly not cited as repair proof.

## DoD evidence

### Two-session no-self-movement reproduction

`tests.test_lineage_v4_e2e.LineageLeanEndToEndTests.test_full_lean_cycle_on_a_real_git_repository`
performs the complete first session on a real checkout: review admission,
committed guide settlement, attempt, implementation commit, integration, and
committed verification-report settlement. The next graph-touching session then
uses that settled ref and returns `complete` with no `manual_hotfix` event and
no refresh prompt. The test also asserts clean worktrees throughout.

The adversarial continuation in the same test commits an unrelated source file
between sessions. Its next preflight returns exactly:

```text
status: stale
reasons: [STALE_CODE_HEAD:source_ref_set]
```

It does not auto-carry the observed checkout ref.

### Storage, migration, and recovery controls

- `tests.test_lineage_v4_sidecar_integration` proves complete legacy migration,
  explicit remote namespace fetch, `autocrlf` clone byte preservation, equal
  graph heads/current refs/artifact receipts, true CAS refusal for a second
  writer, and a linked-worktree finalizer that leaves both worktrees clean.
- `tests.test_lineage_v4_sidecar_storage` proves raw-byte sidecar publication,
  marker mismatch refusal, old-journal preservation, generic-writer settlement
  refusal, pre-publication retry, post-publication retry, verification-chain
  retry, and altered-retry conflict refusal.
- `tests.test_lineage_pipeline_settlement` rejects a foreign empty commit and a
  foreign allow-listed document commit between the prepared base and final
  report; it also checks the Git-common-dir intent path for linked worktrees.

## Quality evidence

Quality tier: 2

```text
tests:    PYTHONPYCACHEPREFIX=/tmp/claude-skills-pycache-final python3 -m unittest discover -s tests -t .
lint:     PYTHONPYCACHEPREFIX=/tmp/claude-skills-pycache-final python3 -m ruff format --check --cache-dir /tmp/claude-skills-ruff-cache .
          PYTHONPYCACHEPREFIX=/tmp/claude-skills-pycache-final python3 -m ruff check --cache-dir /tmp/claude-skills-ruff-cache
          PYTHONPYCACHEPREFIX=/tmp/claude-skills-pycache-final MYPY_CACHE_DIR=/tmp/claude-skills-mypy-cache python3 -m mypy --cache-dir /tmp/claude-skills-mypy-cache
coverage: PYTHONPYCACHEPREFIX=/tmp/claude-skills-pycache-final COVERAGE_FILE=/tmp/claude-skills-lineage-self-movement.coverage python3 -m coverage run --branch -m unittest discover -s tests -t .
mutation: none
```

- Full Python suite: 923 passed.
- Branch coverage: 78.0% total (configured `fail_under=73`).
- Ruff format/check, mypy (17 source files), and ShellCheck: passed.
- `design-prototype/tools`: `npm ci`, 69 Node tests, Prettier, and ESLint: passed.
- `./install.sh`: 36 owned Codex/Claude skill symlinks relinked successfully.

## Handoff to independent `/impl-verify`

Verify the two attempts listed above against `git:02a40137c9c73899ae3b46cfffa8ddfa3eeedf5b`, not the earlier historical movement. Re-run the full quality tier, sidecar status, strict graph lint, exact document-byte checks, the two-session and external-movement controls, and the clone/CAS/worktree tests. Only that separate invocation may decide whether a `verification_recorded` event and a case closure are justified.
