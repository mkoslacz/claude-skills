# Pragmatic Review — v99

## Review moment
- **Date:** 2026-11-19 23:28:08
- **Branch:** claude/delivery-overhead-cuts-20261013
- **Commit:** 7fa97e1d930e6c52f6ff2503ced853c82b7581ef — fix(report-kit): a repair's signer brief lists only the cards its runs carry [v97 CR-03]
- **Scope:** one subject, taken under the standing G-162 route. The Spa.cz session reported it from the MR4 third-review cycle on 16.12.22 (branch `spa-mobile-api-mr4-review3`). The round-3 protected verifier (Workflow `wf_772b47a0-edf`, nonce `mr4r3-r3-verify-1795126610`) refused before admission on exact-path identity. `launch-verify` had written the guide and the implementation report into `source_tuple` as `docs/impl-guides/…`, while both files are committed under `docs/plumbrule/impl-guides/`.
  - **Code read:** `tools/wave_driver.py` (`launch_verify`, `guide_source_paths`, `build_protected_launch_bundle`, `launch_outcome`'s `identities`). `tools/context_packet.py` (`committed_artifact_path`, `_blob_at`, `protected_payload` and its post-admission read sentence). `tools/outcome_measurement_recovery.py` `_physical`. `tools/launch_preconditions.py` `assert_verifier_readiness`. `tools/protected_runtime_record.py` `_dispatch_binding_errors`. `tools/protected_codex.py` (the `/impl-verify` invocation reader). `tools/inner_redispatch.py` (the instruction-token hunt check). `references/finding_guard.py` `_canonical_artifact_path`. `references/artifact-roots.md`, `references/review-lifecycle.md` `## Artifact roots`, `references/worker-execution-protocol.md`, `references/inline-repair.md`, `impl-verify/SKILL.md` `## INPUT`. Reports v19, v21, v22 (CR-07), v94 to v97, `CHANGELOG.md` 16.8.1, 16.8.3 and 16.9.0.
  - **Consumer, read only:** `git cat-file`, `git ls-tree`, `git log` and `git show` on `/Users/botmateusz/workspaces/szallas-apps-master/spa/spacz_web_corp` at `6183e0612c`. The evidence run `spacz_web_corp-mr4-review3-20261119`, read only: rounds 1 to 3 `verify/launch*/` (`args.json`, `binding.json`, `launch-context.json`, `prompt.txt`), `launch-verify*.json`, the round-1 and round-2 verifier drafts, the round-3 `launch2/verifier/admission.json` and `state.json`, and the round-3 close-round `handover.md`. The refused verifier's own reply was not retained: `round-3/verify/launch/verifier/` is empty, and the Workflow journal is not readable here.
  - **Where readings ran:** one `git clone --shared` of the toolkit at `7fa97e1d` (`clone`). The new test ran at HEAD (§0), with the test hunk alone (§1), and with all of `fix.patch` (§2); two neighbouring launch-verify tests ran with `fix.patch` (§3), all in `test.log`. A second clone (`gate`) holds the staged draft. Fixtures were the tests' own temporary directories. Nothing was written to the toolkit checkout, the consumer repository or any evidence directory.
  - **Not repeated:** v19 CR-01 (Git reads of the tuple), v21 CR-02 (the bound-binding reader) and v22 CR-07 (`collect`'s verification path) each moved one reader of the same tuple to the physical path. They are cited below as history, not re-derived.
- **Reviewer:** Claude (pragmatic-review skill)
- **Toolkit version:** 16.12.22

## Summary

`launch-verify` carries two path forms for one artifact. It receives the physical paths from the caller, computes them
itself (`physical_guide`, `physical_report`), reads Git through them, hands them to `collect` and puts them in the
envelope. It then writes the canonical twins into `source_tuple` and the `/impl-verify` instruction, and the payload
tells the verifier to "open every exact original Markdown path in source_tuple … from the target checkout at
expected_base". In a `docs/plumbrule/` repository those canonical paths do not exist at `expected_base`. So the
verifier must infer the fold that `committed_artifact_path` performs, and nothing in its payload tells it to. Three of
the four MR4 launches inferred it; round-3 launch 1 refused. Every machine reader of the tuple already had to learn the
same translation (16.8.1, 16.8.3, 16.9.0). The smallest subtraction is to stop writing the second form: name the
physical path that `launch_verify` already holds, +4/−4 in one function. A legacy repository is byte-identical, because
there both forms are the same string. No mandatory-path text changes, so the context-budget cost is 0 B.

## Findings

| ID | Area | Severity | Location | Price | Breaks if removed | Recorded justification | Proposed subtraction |
|----|------|----------|----------|-------|-------------------|------------------------|----------------------|
| CR-01 | 6 | ⚠️ med. | `tools/wave_driver.py` `launch_verify`: the `sources` list (`canonical_guide`, `canonical_report`, and the `exclude` of `guide_source_paths`) and the `instruction=f"/impl-verify {canonical_guide} {canonical_report}"` keyword. Test home: `tests/test_wave_driver_2.py` `LaunchVerifyTests` | **One paid protected verifier (opus, high) refused before admission, and the consumer's fork stops on a second refusal.** The consumer passed the physical paths: every `launch-verify*.json` of the run records `guide: docs/plumbrule/impl-guides/…`, and the close-round handover names them too. `launch_verify` folds them with `_canonical_artifact_path`. The round-3 `launch2/launch-context.json` reads `instruction: /impl-verify docs/impl-guides/…-iv-impl-guide-20261119-2218.md docs/impl-guides/…-impl-report-20261119-2315.md`, and `source_paths` holds those two plus the physical `docs/plumbrule/impl-guides/…-verify-report-20261119-2205.md`. So one tuple mixes both forms. At `6183e0612c`, `git cat-file -e 6183e0612c:docs/impl-guides` exits 128: the consumer has no legacy root. The same 37,814 B `prompt.txt` names the guide twice canonically and twice physically (the envelope's `admitted_state_probe` command). Rounds 1 and 2 had the same canonical shape and proceeded only because each verifier wrote down the inference itself ("`context_packet.py committed_artifact_path()` maps them to the committed `docs/plumbrule/impl-guides/…` blobs, whose byte counts and SHA-256 equal the tuple's", round-2 draft). Round-3 launch 1 (`…1795126610`) refused, and its `verifier/` directory is empty. Launch 2 (`…1795126773`), the same payload shape, wrote `admission.json` at 23:21. The outcome is nondeterministic, and the payload, not the verifier, is what leaves it open. Reproduced: with the test hunk alone, the fixture's `launch-context.json` names `docs/impl-guides/…` in the instruction and in `source_paths[:2]`, and the list of tuple paths absent at `expected_base` is non-empty (`test.log` §1) | **Nothing.** Every reader of the tuple and the instruction either folds identity (`launch_preconditions.assert_verifier_readiness` through `_canonical_artifact_path`; the identity checks in `protected_codex` and `report_preflight`) or resolves through `committed_artifact_path`, which returns an existing exact path unchanged (`_blob_at`, `_dispatch_binding_errors`). `inner_redispatch`'s hunt check and `protected_codex`'s `PROTECTED_VERIFY_SOURCE_UNBOUND` compare instruction tokens with `source_paths` exactly, and both now carry the same strings. In a legacy repository `_physical` returns the canonical string itself, so the payload is byte-identical. Kept green with `fix.patch`: the existing `docs/plumbrule/` launch-verify test (its `collect` assertion intact), `test_launch_verify_collect_receives_physical_verification_with_attempt_context` and `test_launch_verify_writes_every_launch_input_and_the_dispatch_call` (§2, §3) | v19's `## Priced and kept` row: "The canonical `protected_dispatch.source_paths` and `/impl-verify` instruction, 0 B. Identity is what binding and admission compare; only the Git read needed the physical path." That is a reason with no measured failure behind it. Since then three more readers needed the physical path: the bound binding (v21 CR-02, 16.8.3), `collect` (v22 CR-07, 16.9.0), and now the verifier's own semantic read, which is a Git read of the exact path. `references/artifact-roots.md` already prescribes the physical form: "Skills that only read, route, or edit an existing artifact keep its exact path". `impl-verify/SKILL.md` requires "two mandatory exact paths" | **Delete the canonical twin from the verifier launch.** `sources` and the instruction name `physical_guide` and `physical_report`, which `launch_verify` already computes, and `guide_source_paths` excludes those same strings: `tools/wave_driver.py` +4/−4. Then delete the two canonical pins (`context["instruction"]`, `context["source_paths"][:2]`) from `test_launch_verify_reads_canonical_and_physical_paths_under_docs_plumbrule`, and pin the physical form in one new test with one `assertEqual`: `tests/test_wave_driver_2.py` +30/−10 (`fix.patch`). Rejected: (b), a sentence in the payload or in `references/worker-execution-protocol.md` (28,673 B, whose digest every worker brief binds as `protocol_sha256`) telling the verifier about the fold. That would add mandatory-path bytes to explain a second form this change removes. Also rejected: (c), the consumer passing physical paths. It already does, and `launch_verify` overrides it |

## Expected effects

| Finding | Observable | Read how | Value at emission |
|---|---|---|---|
| `docs/audits/pragmatic-review-report-v99.md#CR-01` | unittest's result line for the regression test. It moves the fixture's artifacts under `docs/plumbrule/impl-guides/`, runs `launch_verify` with the canonical arguments, and compares the instruction, `source_paths[:2]` and the list of tuple paths absent at `expected_base` with one `assertEqual` | `python3 -m unittest tests.test_wave_driver_2.LaunchVerifyTests.test_launch_verify_names_committed_paths_under_docs_plumbrule` from the repository root. The observable is unittest's own result line, an exact structural reading | At `7fa97e1d`: `FAILED (errors=1)`, because the test is absent (`test.log` §0). With only the test hunk: `FAILED (failures=1)`. The instruction reads `/impl-verify docs/impl-guides/fixture-impl-guide-20260907-1400.md …` against `docs/plumbrule/impl-guides/…`, and the absent list is non-empty against `[]` (§1). With all of `fix.patch`: `OK` (§2) |

## Questions answered

1. **Where the tuple is built, and whether the caller's paths pass through.**
   - **`launch_verify` rewrites them.** It folds `--guide` and `--report` with `guard._canonical_artifact_path`, then
     resolves the physical twins with `outcome_measurement_recovery._physical`. It uses the physical form for every Git
     read, for `collect`, and for the readiness and admitted-state steps. It uses the canonical form for `sources` and
     for `instruction`. `guide_source_paths` appends the guide's `Source` entries verbatim, which are physical in a
     `docs/plumbrule/` guide. That is why round 3's tuple mixes the two forms.
   - **The consumer passed physical paths.** All four `launch-verify*.json` record `guide: docs/plumbrule/impl-guides/…`.
     No argument the caller can give changes the emitted form; the pinned test drives both forms and expects canonical
     output from each.
   - **The refusal text was not retained.** `round-3/verify/launch/verifier/` is empty, and the Workflow journal is not
     readable from here. The consumer's account (exact-path identity) matches the payload. Its only path instruction is
     the post-admission sentence, and the canonical paths it names do not exist at `expected_base`.
   - **Rounds 1 and 2:** same canonical guide and report in the tuple (`binding.json`). Both verifiers recorded that they
     mapped them through `committed_artifact_path()`, then read the `docs/plumbrule/` blobs and matched the bytes and
     digests. Both committed reports name the physical paths in `Source:`, `Impl guide` and `Implementation report`.
     So the verifier already writes the physical form, and after the fix its instruction says the same thing.
   - **Round-3 launch 2** wrote `verifier/admission.json` (`direct-protected-admission-v2`, 23:21), so it got past the
     point where launch 1 stopped.
2. **The smallest change is (a).** It is applied at the source, not through `committed_artifact_path`.
   - **Why not `committed_artifact_path` in `launch_verify`.** `launch_verify` already holds the physical paths, from the
     same resolver family. Calling `committed_artifact_path` there would compute them a third time.
   - **What the toolkit's docs prescribe.** They prescribe the exact physical path (`artifact-roots.md`; `impl-verify`'s
     "two mandatory exact paths"). That is (c), which the consumer already does and which `launch_verify` overrides.
   - **Why not (b).** It costs mandatory-path bytes in the protected payload's protocol file to explain a second path
     form that (a) deletes.
   - **What (a) costs.** It changes no mandatory-path file, so the context-budget cost is 0 B, and no `SKILL.md` or
     reference moves.
3. **Consumer route if `launch2` also refuses.** See `recovery.md`. In short:
   - Do not edit `prompt.txt` or the agent prompt; both are bound by digest.
   - Retain the refusal text in the run directory.
   - Wait for the release that carries this fix.
   - Rerun the same `launch-verify` with a new `--run-nonce`, a fresh `--target` and `--out …/round-3/verify/launch3`.
   - Confirm that `launch3/launch-context.json` names `docs/plumbrule/impl-guides/…` in `instruction` before you
     start the Workflow.
   - The refused verifier wrote nothing to the repository, so nothing there needs repair.

## Priced and kept

| Subject | Price | Why it stays | Evidence |
|---|---|---|---|
| `context_packet.committed_artifact_path` and its four callers (`_blob_at`, `assert_verifier_readiness`, `_dispatch_binding_errors`, `inner_redispatch.protected_hunt`) | 20 lines plus 4 call sites; one extra `git cat-file -e` per tuple path | Committed bindings and launches from 16.8.1 to 16.12.22 carry canonical tuples, and `launch-outcome` still emits one. For an existing exact path the resolver is a no-op | v19, v21; CHANGELOG 16.8.1, 16.8.3 |
| `launch-outcome`'s canonical `identities` in its tuple and its `/outcome-review` instruction | Same two-form shape | No measured refusal: the `docs/plumbrule/` closing outcomes of SPA and Litoralul launched (16.8.3 O(6); 16.9.0) | CHANGELOG 16.8.3, 16.9.0 |
| `_canonical_artifact_path` identity folding in admission and preflight | One fold per comparison | Required: committed citations name either root (`review-lifecycle.md` `## Artifact roots`) | `references/finding_guard.py` docstring |
| The post-admission instruction to read every exact tuple path at `expected_base` | 301 B per payload | It is the verifier's semantic read, and after CR-01 it is true as written | `tools/context_packet.py` `protected_payload` |

## Additive recommendations found and dropped

- A sentence about the `docs/impl-guides/` to `docs/plumbrule/` fold in `references/worker-execution-protocol.md` or in the protected payload. CR-01 removes the second form instead.
- A `--physical-paths` option on `launch-verify`. The physical path is the only correct output, so an option adds a choice nobody should make.

## Inline fit

- **CR-01 does not fit the bound of `references/inline-repair.md`:**
  - `tools/wave_driver.py` is +4/−4, one line over in each direction. Leaving `exclude` canonical would make it +3/−3,
    but the exclusion would then no longer match the tuple's own strings.
  - The test file has to remove the two canonical pins (−10), and the bound admits a test change that only adds lines.
    So the fix cannot be inline in any size.
  - **Route:** P1's `--commit-index --targeted-gate`, if the operator confirms it as a `landed` fix (as v19 to v22
    were), or a one-card guide.
  - **Placement:** not inside a toolkit wave's prepare-to-close window, or while a protected owner is running.

## Open operator questions

None. Admission is the standing G-162/G-64 route.

## Handoff
- Source: `operator request`
- Scope: `CR-01`
- State: `reviewed`
- Evidence: `7fa97e1d930e6c52f6ff2503ced853c82b7581ef`
- Next: `/impl-guide docs/audits/pragmatic-review-report-v99.md`
