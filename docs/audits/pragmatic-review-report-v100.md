# Pragmatic Review — v100

## Review moment
- **Date:** 2026-11-20 09:58:05
- **Branch:** claude/delivery-overhead-cuts-20261013
- **Commit:** 7e19a13169433e9eacb7f2fd844a214ebd75f9b6 — release: 16.12.23 — the sweep keeps evidence cited on other worktrees' branches
- **Scope:** one subject, taken under the standing G-162 route. The Spa.cz session reported it from the MR4 third-review cycle on 16.12.23 (branch `spa-mobile-api-mr4-review3`, clean at `2052d6a3cb`; rounds 1 to 3 verified, `O(3)` empty). The closing outcome owner (Workflow `wf_14f8450f-f4d`, nonce `mr4r3-outcome-1795164924`) refused before reading anything. `launch-outcome` had written all three source-tuple paths and the `/outcome-review` instruction as `docs/audits/…` and `docs/impl-guides/…`, while the files are committed under `docs/plumbrule/`. v99 CR-01 (commit `8c0d6001`) removed the same fold from `launch_verify`; its `## Priced and kept` table kept `launch-outcome`'s canonical identities because no refusal was on record. One is now.
  - **Code read:** `tools/wave_driver.py` (`launch_outcome`: `identities`, the `physical_*` triple, `sources`, the `build_protected_launch_bundle` call; `launch_verify` after `8c0d6001`; the `launch-outcome` CLI parser). `tools/outcome_measurement_recovery.py` `_physical`. `references/finding_guard.py` `_canonical_artifact_path`. `tools/protected_codex.py` `AdmissionBroker.__init__` (the instruction reader). `tools/inner_redispatch.py` (the closing-outcome instruction check). `tools/context_packet.py` `protected_payload` (the post-admission read sentence). `references/inline-repair.md`. Report v99 and its `recovery.md`.
  - **Consumer, read only:** `git cat-file -e` and `git worktree list` on `/Users/botmateusz/workspaces/szallas-apps-master/spa/spacz_web_corp` at `2052d6a3cb`. The evidence run `spacz_web_corp-mr4-review3-20261119`, read only: `outcome/launch-outcome.json`, `outcome/launch/` (`launch-context.json`, `binding.json`, `args.json`, `inventory.json`, `01-observation.out`, the step argv in `launch-outcome.json`), `outcome/refusal-launch1.txt`, `outcome/outcome.workflow.js`, `outcome/nonce.txt`, and the `outcome/target` clone's remote and HEAD.
  - **Where readings ran:** one `git clone --shared` of the toolkit at `7e19a131` (`clone`). The new test ran at HEAD (§0), with the test hunk alone (§1), and with all of `fix.patch` (§2). Seven neighbouring `LaunchOutcomeTests` methods ran one at a time with `fix.patch` (§3). The pre-existing `docs/plumbrule/` launch-outcome test ran with the `tools/wave_driver.py` hunk alone (§4). All are in `test.log`. A second clone (`gate`) holds the staged draft. Fixtures were the tests' own temporary directories. Nothing was written to the toolkit checkout, the consumer repository or any evidence directory.
- **Reviewer:** Claude (pragmatic-review skill)
- **Toolkit version:** 16.12.23

## Summary

`launch-outcome` carries the same two path forms that v99 removed from `launch-verify`. It folds `--source`,
`--verification` and `--guide` with `_canonical_artifact_path`, resolves their physical twins with `_physical`, and uses
the physical form for every Git read, `collect`, `admitted-state` and the gap derivation. It then writes the canonical
form into `source_paths` and the `/outcome-review` instruction, which the outcome owner must open at `expected_base`. In a
`docs/plumbrule/` repository those paths do not exist, and this time the owner refused instead of inferring the fold. The
subtraction is to stop writing the second form: `sources` and the instruction name the physical triple the function
already holds, +2/−2 in one function. There is no exclusion list on this route. A legacy repository is byte-identical.
No mandatory-path text changes, so the context-budget cost is 0 B.

## Findings

| ID | Area | Severity | Location | Price | Breaks if removed | Recorded justification | Proposed subtraction |
|----|------|----------|----------|-------|-------------------|------------------------|----------------------|
| CR-01 | 6 | ⚠️ med. | `tools/wave_driver.py` `launch_outcome`: `sources = identities` and the `instruction=f"/outcome-review {identities[0]} {identities[1]}"` keyword of its `build_protected_launch_bundle` call. Test home: `tests/test_wave_driver_2.py` `LaunchOutcomeTests` | **One paid protected outcome owner (`claude-opus-5-5`, high) refused before reading anything: 59.1 s, 66,859 tokens, 11 tool calls (`refusal-launch1.txt`). The consumer's closing outcome, the cycle's last step, is blocked.** The consumer passed physical paths: `launch-outcome.json` records `source: docs/plumbrule/audits/…`, and `verification` and `guide` under `docs/plumbrule/impl-guides/`. `launch_outcome` folds them. `launch-context.json` `protected_dispatch.instruction` reads `/outcome-review docs/audits/…-mr4-deleted-account-getter.md docs/impl-guides/…-verify-report-20261120-0948.md`, and `protected_dispatch.source_paths` and `binding.json` `source_tuple[].path` hold the same three canonical paths. At `2052d6a3cb`, `git cat-file -e` exits 128 for `docs/audits`, `docs/impl-guides` and the canonical source path, and 0 for all three `docs/plumbrule/` paths. The owner's own text: "none of the three paths in the bound source tuple exists at the expected base … the path is part of the bound identity … So I did not swap in the matching paths myself." Earlier `docs/plumbrule/` closing outcomes proceeded only because their owners inferred the fold, the same nondeterminism v99 measured for the verifier. Reproduced: with the test hunk alone, the fixture's instruction reads `/outcome-review docs/audits/source.md docs/impl-guides/…` against the committed `docs/plumbrule/` paths (`test.log` §1) | **Nothing.** Every reader of the tuple either folds identity or resolves through `context_packet.committed_artifact_path`, which returns an existing exact path unchanged (`_blob_at`, `_dispatch_binding_errors`, `inner_redispatch`'s source loop). `inner_redispatch`'s closing-form check compares instruction token 2 with the `source_paths` strings, which now carry the same strings. `protected_codex.AdmissionBroker` reads `git show {head}:{guide_path}` only when the instruction starts with `/impl-verify`; an `/outcome-review` instruction never reaches it, and v99 already made that route's token physical. So the fix needs nothing there. The Codex outcome route uses the same `sources` and instruction, so the fix covers it. In a legacy repository `_physical` returns the canonical string itself, so the payload is byte-identical. Kept green with `fix.patch`: the existing `docs/plumbrule/` launch-outcome test (its `collect` assertion intact), the standalone, both Codex, both real-preflight, the shared-builder and the bare-`Impl guide` tests (§2, §3) | v99's `## Priced and kept` row: "`launch-outcome`'s canonical `identities` in its tuple and its `/outcome-review` instruction … No measured refusal: the `docs/plumbrule/` closing outcomes of SPA and Litoralul launched (16.8.3 O(6); 16.9.0)". That reason now has a measured refusal against it. v99 CR-01 (`8c0d6001`) already established that the semantic read is a Git read of the exact path. `references/artifact-roots.md` prescribes the exact physical path for a skill that reads an existing artifact | **Delete the canonical twin from the outcome launch.** `sources` becomes `[physical_source, physical_verification, physical_guide]` and the instruction names `physical_source` and `physical_verification`, which `launch_outcome` already computes: `tools/wave_driver.py` +2/−2. Then delete the two canonical pins (`context["instruction"]`, `context["source_paths"]`) from `test_launch_outcome_reads_canonical_and_physical_paths_under_docs_plumbrule`, which fail under the fix (§4). Pin the physical form, with `docs/audits` moved too, in one new test with one `assertEqual`: `tests/test_wave_driver_2.py` +35/−11 (`fix.patch`). Rejected: a payload sentence explaining the fold, for the same reason as v99 (b). Also rejected: the consumer passing physical paths, which it already does |

## Expected effects

| Finding | Observable | Read how | Value at emission |
|---|---|---|---|
| `docs/audits/pragmatic-review-report-v100.md#CR-01` | unittest's result line for the regression test. It moves the fixture's `docs/audits` and `docs/impl-guides` under `docs/plumbrule/`, runs `launch_outcome` with the canonical arguments, and compares the instruction, `source_paths` and the list of tuple paths absent at `expected_base` with one `assertEqual` | `python3 -m unittest tests.test_wave_driver_2.LaunchOutcomeTests.test_launch_outcome_names_committed_paths_under_docs_plumbrule` from the repository root. The observable is unittest's own result line, an exact structural reading | At `7e19a131`: `FAILED (errors=1)`, because the test is absent (`test.log` §0). With only the test hunk: `FAILED (failures=1)`; the instruction reads `/outcome-review docs/audits/source.md docs/impl-guides/…` against `docs/plumbrule/audits/source.md docs/plumbrule/impl-guides/…` (§1). With all of `fix.patch`: `OK` (§2) |

## Questions answered

1. **Where `launch_outcome` folds the paths.**
   - **Source tuple:** `sources = identities`, the three `_canonical_artifact_path` folds of `--source`,
     `--verification` and `--guide`, passed as `source_paths` to `build_protected_launch_bundle`.
   - **Instruction:** `/outcome-review {identities[0]} {identities[1]}` in the same call.
   - **Exclusion list:** none on this route. `launch_outcome` does not call `guide_source_paths`; its tuple is exactly
     the three inputs.
   - **Already physical:** the Git reads, `collect --guide`, `admitted-state --guide` and the gap derivation all use the
     `physical_*` triple. The fix uses the same triple.
   - **`tools/protected_codex.py`:** its `git show {head}:{guide_path}` sits inside the `/impl-verify` branch of
     `AdmissionBroker.__init__`, so the outcome token never feeds it, on Codex or Claude. v99 made the verify route's token
     physical. No measured failure, so no finding.
2. **Interim route on 16.12.23: none. Wait for the fix.** Every input form is folded before it reaches the tuple. A
   `docs/plumbrule/` path and its canonical twin produce the same canonical output; the pre-existing test drives both and
   pinned that. No flag changes `sources` or the instruction, and `--runtime codex` uses the same values. The prompt,
   the binding and the dispatch call are bound by digest, and the owner already refused a mismatch by name. So
   hand-editing is not a route either. The refused owner wrote nothing to the repository, so nothing there needs repair.
3. **Post-fix commands:** see `recovery.md`. The payload check reads `protected_dispatch.instruction` and
   `protected_dispatch.source_paths` in `launch-context.json`, and `source_tuple[].path` in `binding.json`.

## Priced and kept

| Subject | Price | Why it stays | Evidence |
|---|---|---|---|
| `identities` in `launch_outcome` (the canonical fold) | 3 folds per launch | Still needed: the uniqueness check and the two guide-binding comparisons compare identity, and committed citations name either root | `review-lifecycle.md` `## Artifact roots`; `_canonical_artifact_path` docstring |
| `context_packet.committed_artifact_path` and its callers | One extra `git cat-file -e` per tuple path | Committed bindings from 16.8.1 to 16.12.23 carry canonical tuples; for an existing exact path it is a no-op | v19, v21, v99 |
| `protected_codex`'s `/impl-verify`-only guide read | One `git show` per Codex verification | Reads the token v99 already made physical; never on the outcome route | `tools/protected_codex.py` `AdmissionBroker.__init__` |

## Additive recommendations found and dropped

- A sentence about the `docs/` to `docs/plumbrule/` fold in the protected payload or `references/worker-execution-protocol.md`. CR-01 removes the second form instead.
- A `--physical-paths` option on `launch-outcome`. The physical path is the only correct output.

## Inline fit

- **CR-01 does not fit the bound of `references/inline-repair.md`:**
  - `tools/wave_driver.py` is +2/−2, inside the 3/3 bound.
  - The test file has to remove the two canonical pins (−11 with the reshaped test), because they fail under the fix
    (`test.log` §4). The bound admits a test change that only adds lines, so the fix cannot be inline at any size.
  - **Route:** P1's `--commit-index --targeted-gate`, if the operator confirms it as a `landed` fix (as v99 CR-01 was,
    D1-A), or a one-card guide.
  - **Placement:** not inside a toolkit wave's prepare-to-close window, or while a protected owner is running.

## Open operator questions

None. Admission is the standing G-162/G-64 route.

## Handoff
- Source: `operator request`
- Scope: `CR-01`
- State: `reviewed`
- Evidence: `7e19a13169433e9eacb7f2fd844a214ebd75f9b6`
- Next: `/impl-guide docs/audits/pragmatic-review-report-v100.md`
