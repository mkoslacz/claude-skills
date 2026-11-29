# Pragmatic Review — v149

## Review moment
- **Date:** 2026-11-29 21:03:17
- **Branch:** claude/delivery-overhead-cuts-20261013 (reviewed in a detached clone)
- **Commit:** 82595fa823bc1c31c8ebedac31f1d84a3acd094f — release: 16.12.50 — opt-in staged-gate dry run, wired into every report producer
- **Scope:** one class in the 16.12.48 class form (`references/finding-class.md`, operator decision G-391, "fix classes, not instances").
  - **Subject.** Readers that take a lifecycle ref from the shared Source reader (`round_close.source_entries`), finding_guard's card reader (`_card_source_refs`, through `report_preflight._guide_cards`) or an alias-folding identity helper (`canonical_ref`, `_canonical_artifact_path`), and then open that ref as a physical path. `CLAUDE.md` names the rule they break: "Alias folding belongs to identity comparisons and open-set digests; Git reads use the uniquely resolved physical artifact path."
  - **Trigger.** A consumer session reported the 16.12.50 staged gate refusing every new guide in a layout-`new` repository whose card cites an IV under `docs/plumbrule/impl-guides/` (`references/artifact-roots.md`). The consumer's report was treated as a peer's claim set and reproduced on a synthetic repository. No consumer repository was read.
  - **Toolkit text read:**
    - `references/finding_guard.py` (`_canonical_artifact_path`, `_scan_refs`, `_card_source_refs`, `_discover`, `open`), `tools/report_preflight.py` (`_guide_cards`, `class_card_errors`), `tools/round_close.py` (`artifact_file`, `_committed_text`, `_blob_at`, `_history`, `_continued_initial_attempt`, `source_entries`), `tools/wave_driver.py` (`_initial_target_iv_feedback`, `prepare`), `tools/round_evidence.py` (`measurement_correction_errors`, `repair_measurement_corrections`), `tools/context_packet.py` (`committed_artifact_path`), `tools/outcome_measurement_recovery.py` (`_physical`, `_blob`), `tools/reader_adjudications.py`, `tools/lifecycle_gate_dispatch.py` (`GATE_COMMANDS`).
    - `tests/test_falsifiable_card_contract.py` (`StagedFindingClassTests`), `tests/test_source_field_census.py`, and commit `d38ed9b1` (v144 CR-01).
    - `references/artifact-roots.md`, `references/review-lifecycle.md` (`## Artifact roots`), `references/finding-class.md`, `references/inline-repair.md`, `references/untrusted-content.md`.
  - **Where readings ran.**
    - `…/c30-next-20261116/v149/clone`: a `git clone --shared` checkout detached at the reviewed commit, with the patch applied in the working tree.
    - `…/v149/base-clone`: a second clean clone at the reviewed commit, for the base readings.
    - Synthetic fixture repositories `…/v149/work/new` and `…/v149/work/legacy`, built by `…/v149/work/fixture.py`.
    - Each run sourced `env.sh`, unset `TMUX` and `TMUX_PANE`, set the private `PLUMBRULE_HOST_GATE_LOCK`, and used a fresh `TMPDIR` under the session scratchpad. Git was `2.54.0 (Apple Git-157)`, Python 3.14.10, ruff 0.16.2.
    - No real `claude` or `codex` was started. The readings are in `test.log` (R1–R11).
- **Reviewer:** Claude (pragmatic-review skill)
- **Toolkit version:** 16.12.50

## Summary

**A layout-`new` repository cannot pass the staged gate for a guide, implementation report or verification report whose card cites a `CR-`, `LCR-` or `IV-` finding.** Reproduced on a synthetic repository (R1c). The gate's own message:

> `docs/impl-guides/…-verify-report-….md is not a readable file under the target root`

It comes from `markdown-falsifiability-reader`. The legacy-layout control passes that gate (R1d).

**Cause.** Since `d38ed9b1`, `_guide_cards` hands back finding_guard's folded identity (`docs/impl-guides/…`). The staged reader opens that identity from disk as if it were a file. finding_guard itself never does this: it resolves the fold across both roots.

**The class.** The exact sweep (R2c) finds **6 sites** that open a lifecycle identity as a written path instead of resolving it through the artifact-root mapping:
- the two staged-reader opens in `tests/test_falsifiable_card_contract.py`;
- the target-IV first-pass feedback read in `tools/wave_driver.py`;
- the continuation guide read in `tools/round_close.py`;
- the two Measurement-corrections loaders in `tools/round_evidence.py`. One of them is a hand-rolled one-way fallback, a second copy of the resolver.

It is one root cause, so it is one finding.

**CR-01 (❌ crit.)** routes all six through the resolver that already exists, `round_close.artifact_file` (`_committed_text` and `_blob_at` where the read is at a commit). It deletes the hand-rolled fallback, and pins the class with an AST census beside v144's Source census. It adds a layout-`new` regression test per affected route. **The cost is paid now:** the consumer's route is blocked. **Breakage is clean:** 15 targeted modules and lint are green on the patched clone (R7–R9).

**Lens note.** The patch adds a census and tests. That is the brief's direction, and this lens never proposes additions on its own. The subtraction is the second, hand-rolled path into the lifecycle tree (area 6), plus one duplicate resolver.

## Findings

| ID | Area | Severity | Location | Price | Breaks if removed | Recorded justification | Proposed subtraction |
|----|------|----------|----------|-------|-------------------|------------------------|----------------------|
| CR-01 | 6 | ❌ crit. | `tests/test_falsifiable_card_contract.py` `StagedFindingClassTests.guide_source_reports` opens each folded card ref through `read_target_file` (line 7900), and `report_guide` opens the report Source's guide as written (line 7922). `tools/wave_driver.py` `_initial_target_iv_feedback`: `git show HEAD:{feedback}`, with the guide's Source as written (line 1423). `tools/round_close.py` `_continued_initial_attempt`: `git show {original_head}:{guide}`, with the failed report's Source as written (line 8022). `tools/round_evidence.py` `measurement_correction_errors` opens and `git show`s each Measurement-corrections cell ref as written, with no fallback (line 2154). `repair_measurement_corrections`'s loader opens the written path first and falls back only legacy→new (line 2485). Class: every reader that takes a lifecycle ref from the shared Source or card readers or an identity helper opens it through the artifact-root resolver, never as the written path; sweep: `python3 -c "import sys;sys.path.insert(0,'.');from pathlib import Path;from tests.test_source_field_census import physical_open_census as c;[print(s) for s in c(Path('.'))]"`; instances: 6 | **Paid now, by every layout-`new` repository.** Any staged guide, implementation report or verification report whose cards cite a `CR-`, `LCR-` or `IV-` ref is refused by `markdown-falsifiability-reader` (R1c). A card citing a target IV owes that ref, so no guide wording avoids it. The other five sites fail whenever a ref is spelled in the other root's form. That is the form `finding_guard open` prints (R1e), and `CLAUDE.md` tells authors to enumerate Source refs with it. **Per site:** 1–28 lines; the sweep costs 3 s. The base sweep was measured by running the patch's census over the base tree (R2c), because the census lands with the patch | **Nothing.** Resolution is identity-preserving: `artifact_file` returns the one file under either root and refuses zero, two or an escaping path, as finding_guard's discovery does. A legacy-only repository resolves every path to itself (R1d and R5b match). A missing artifact is still refused with the same message (`test_a_new_layout_target_still_refuses_a_cited_artifact_it_lacks`). The two loaders lose a symlink pre-check that the lossless gate's `_discover` already makes ("symlinked artifact is not a guarded lifecycle document"). No `SKILL.md` or mandatory-path file changes (R6) | **For:** `CLAUDE.md` (Lifecycle): "Alias folding belongs to identity comparisons and open-set digests; Git reads use the uniquely resolved physical artifact path". `round_close.artifact_file`'s docstring: "never use aliases as Git paths". `references/review-lifecycle.md` `## Artifact roots`: "a citation written before a repository migrated still resolves after it". **Against:** none found. `d38ed9b1` (v144 CR-01) unified the Source *readers* and did not touch the openers. Searched: `git log -S artifact_file`, `git log -S committed_artifact_path`, `git grep -n "docs/plumbrule/" -- tools references tests`, `git show d38ed9b1`, and `CLAUDE.md` | **Subtract the hand-rolled path into the lifecycle tree: every site opens through the resolver.** (1) `read_target_file` reads `round_close.artifact_file(target, relative)`. Its absolute, `..` and backslash refusals and its message stay. (2) `_initial_target_iv_feedback` resolves the head with `artifact_file`, reads `HEAD:{physical}` and returns the physical path. (3) `_continued_initial_attempt` reads the guide with `_blob_at(root, original_head, canonical_ref(guide))`. (4) Both `round_evidence` loaders read `round_close._committed_text(root, path)`, which deletes `repair_measurement_corrections`'s one-way fallback. (5) `tests/test_source_field_census.py` gains `physical_open_census`, an AST census over `tools/`, `references/` and every staged gate reader module, with `PhysicalOpenCensusTests` (the live pin plus a planted-shape control). Pins: `StagedFindingClassTests.test_a_new_layout_target_opens_every_cited_artifact_under_its_root` (staged guide, implementation and verification report, each in both spellings), `…test_a_new_layout_target_still_refuses_a_cited_artifact_it_lacks`, `TargetIVReplanFirstPassTests.test_an_alias_source_resolves_the_physical_first_pass_feedback` and `MeasurementCorrectionTests.test_a_moved_artifact_root_still_reads_every_cited_artifact`. `fix-CR-01.patch` numstat: `127 6 tests/test_falsifiable_card_contract.py`, `13 0 tests/test_measurement_corrections.py`, `366 0 tests/test_source_field_census.py`, `7 3 tools/round_close.py`, `19 27 tools/round_evidence.py`, `10 1 tools/wave_driver.py`. **Inline fit: no** (R10: `inline_repair_bound` returns "it changes more than one file plus one added-only test file"). P1 route |

## Expected effects

| Finding | Observable | Read how | Value at emission |
|---|---|---|---|
| `docs/audits/pragmatic-review-report-v149.md#CR-01` | sites that open a lifecycle identity as a written path instead of resolving its file | From the repository root run `python3 -c "import sys;sys.path.insert(0,'.');from pathlib import Path;from tests.test_source_field_census import physical_open_census as c;[print(s) for s in c(Path('.'))]"`; proxy: an AST taint census that follows values from the Source and card readers and the identity helpers (`REF_CALLS`, `.sources`, `.key`, `.ref_path`) through assignments into a path join, a file read, a `rev:path` object name, a `-- path` pathspec or a derived path opener, a `PHYSICAL_RESOLVERS` call ending the trail; negative control: the patched tree with only the `wave_driver` resolution reverted → `tools/wave_driver.py:1423` (R4f) | 6 instances: `tests/test_falsifiable_card_contract.py:7900`, `tests/test_falsifiable_card_contract.py:7922`, `tools/round_close.py:8022`, `tools/round_evidence.py:2154`, `tools/round_evidence.py:2485`, `tools/wave_driver.py:1423`; target: 0 |

## Questions answered

1. **(a) Reproduction on a synthetic layout-`new` repository** (`test.log` R1, R5).
   - **Fixture** (`work/fixture.py <dir> new|legacy`). A `git init` repository commits a chain: a pragmatic-review source with `CR-01`, a guide, an implementation report, and a verification report with `IMPL-1 partial` and an `IV-01` row. It then stages a target-IV replan guide whose card's Source is `` `…/pragmatic-review-report-v1-verify-report-20991201-1030.md#IV-01` ``. Layout `new` puts everything under `docs/plumbrule/`; the legacy control puts it under `docs/`. The lossless check passes on both: `finding guard: ok (2 findings, 2 cards, 2 open)`.
   - **Base, layout `new`** (R1c). `python3 tools/lifecycle_gate_dispatch.py --root …/work/new --path docs/plumbrule/impl-guides/pragmatic-review-report-v1-impl-guide-20991201-1040.md --execute` exits 1. `lossless` and `markdown-finding-reader` pass. `markdown-falsifiability-reader` fails:

     ```text
     FAIL: test_staged_guides_check_class_scope_and_missing_sources (tests.test_falsifiable_card_contract.StagedFindingClassTests.test_staged_guides_check_class_scope_and_missing_sources)
     'docs/plumbrule/impl-guides/pragmatic-review-report-v1-impl-guide-20991201-1040.md: docs/impl-guides/pragmatic-review-report-v1-verify-report-20991201-1030.md is not a readable file under the target root'
     -  'IMPL-1: cited source '
     -  'docs/impl-guides/pragmatic-review-report-v1-verify-report-20991201-1030.md '
     -  'is not readable']
     Ran 123 tests in 0.177s
     FAILED (failures=1, skipped=12)
     ```

   - **Base, legacy control** (R1d). The same staged guide under `docs/` passes `markdown-falsifiability-reader` (`Ran 123 tests … OK (skipped=12)`) and the four readers after it. The run stops at `markdown-runtime-reader`, on the fixture guide's missing planning template ("guide has no single mandatory Start profile", "execution plan has no wave assignment table"). That refusal does not depend on the layout.
   - **The fold is visible** (R1e). `finding_guard.py open --root …/work/new` prints the IV as `` `docs/impl-guides/pragmatic-review-report-v1-verify-report-20991201-1030.md#IV-01` `` for a file that exists only under `docs/plumbrule/`.
   - **Patched, layout `new`** (R5a, R5c). Byte-for-byte the legacy control's gate sequence: falsifiability `OK (skipped=12)` in 125 tests, then the same layout-independent planning refusal at `markdown-runtime-reader`.

2. **(b) The class, exact sweep** (`test.log` R2, R3).
   - **Definition.** A *source* is a value from `REF_CALLS`: the Source reader (`source_entries`, `source_field`, `goal_source_roots`, `standalone_sources`, `_handoff_source`), finding_guard's card and ref readers (`_card_source_refs`, `_extract_refs`, `_scan_refs`, `_naming_mentions`, `effective_attempted_cards`, `open_refs`, `report_preflight._guide_cards`) and the identity helpers (`canonical_ref`, `_canonical_artifact_path`, `canonical_finding`, `finding_identity_aliases`). The attributes `.sources`, `.key` and `.ref_path` are sources too. A *sink* is a path join, a file read, a `rev:path` Git object name, a `-- path` pathspec, `parse_artifact`, or a function in the same file whose `str` parameter reaches a sink. `PHYSICAL_RESOLVERS` (`artifact_file`, `_committed_text`, `_blob_at`, `committed_artifact_path`, `_physical`, `_blob`, `_first_commit`) end a trail. `Artifact.path` and a chain segment's `physical` are physical by construction.
   - **Scope.** `tools/*.py`, `references/*.py` and the eleven test modules `GATE_COMMANDS` runs as staged gate readers.
   - **Base: 6 instances** (R2c).

     | Site | Reader | What it opens | Fails when |
     |---|---|---|---|
     | `tests/test_falsifiable_card_contract.py:7900` | `guide_source_reports` | `_guide_cards` refs, always folded | every layout-`new` class citation (the reported failure) |
     | `tests/test_falsifiable_card_contract.py:7922` | `report_guide` | the report's Source guide, as written | the guide is spelled in the other root's form |
     | `tools/wave_driver.py:1423` | `_initial_target_iv_feedback` | `HEAD:` + the guide's Source, as written | a replan guide written before a migration, or copied from `open` |
     | `tools/round_close.py:8022` | `_continued_initial_attempt` | `{original_head}:` + the failed report's Source, as written | same |
     | `tools/round_evidence.py:2154` | `measurement_correction_errors` | each corrections cell ref, as written, with no fallback | same (R4j: `[Errno 2]`) |
     | `tools/round_evidence.py:2485` | `repair_measurement_corrections` | written path first, then legacy→new only | a new-form spelling of a legacy file; a duplicate resolver either way |

   - **Out of the class, by reading.**
     - Every `PHYSICAL_RESOLVERS` caller: `inner_redispatch` through `committed_artifact_path`, the `resume` chain through `_committed_text`, `outcome_measurement_recovery` through `_blob`/`_physical`, `wave_driver.launch_outcome` through `_physical`, `report_preflight` through `artifact_file`, and `reader_adjudications.historical_adjudication_subject` through `_committed_text`.
     - `_adding_commit` callers in `resume_machine` pass `segment.physical` or paths `_committed_text` already resolved.
     - `reader_dependencies`' `cat-file -e {commit}:{reader}` names a reader code file, not a lifecycle artifact.
   - **Patched: 0 instances** (R3d). Each revert control moves the census back by its own line:
     - R4c: `read_target_file` reverted → `:7900` and `:7922`;
     - R4f: the `wave_driver` hunk reverted → `:1423`;
     - R4h2: the `round_close` hunk reverted → `:8022`;
     - R4k: the `measurement_correction_errors` loader reverted → `:2154` and `:2477`.

3. **(c) The class fix, one patch** (`test.log` R4, R7–R11).
   - **One resolver.** finding_guard has no standalone resolver: it resolves through its parsed artifacts' `path`. The shared one is `round_close.artifact_file` ("Resolve an identity to its physical file; never use aliases as Git paths"), which the patch reuses at every worktree read. `_committed_text` (the same, plus committed-unchanged) is reused for the two loaders, and `_blob_at` (the same mapping at a commit) for the continuation read.
   - **The census** is `physical_open_census`, beside v144's Source census in `tests/test_source_field_census.py`. `PhysicalOpenCensusTests.test_no_lifecycle_identity_is_opened_as_a_path` pins 0. `test_the_physical_census_sees_each_unresolved_shape` plants each shape and requires `[4, 7, 9, 17]`: a folded card ref joined to `root`, a `HEAD:{source}` object name, a `-- canonical_ref(...)` pathspec, and a call through a derived class-method opener. It also requires that a resolver-wrapping opener, `artifact_file(...)`, `_blob_at(..., canonical_ref(...))` and `artifact.path` stay silent.
   - **Layout-`new` route tests.**
     - Staged guide, staged implementation report, staged verification report: `StagedFindingClassTests.test_a_new_layout_target_opens_every_cited_artifact_under_its_root`, six subtests (each route in the physical and in the `open` spelling).
     - Missing file still refused: `…test_a_new_layout_target_still_refuses_a_cited_artifact_it_lacks`.
     - Prepare: `TargetIVReplanFirstPassTests.test_an_alias_source_resolves_the_physical_first_pass_feedback`.
     - Guide plan reader: `MeasurementCorrectionTests.test_a_moved_artifact_root_still_reads_every_cited_artifact`.
     - Resume/progress continuation: no route test; see `## What was not done`.
   - **Negative controls.** The patch reverted, tests kept:
     - R4b: `read_target_file` reverted. The staged-route test fails in every subtest with the reported message, `'docs/plumbrule/impl-guides/guide.md: docs/impl-guides/old-verify-report-20991231-2300.md is not a readable file under the target root'`.
     - R4e: the `wave_driver` hunk reverted. The prepare test fails, `'docs/plumbrule/impl-guides/old-impl-guid[42 chars]0.md' != None`.
     - R4j: the loader reverted. The corrections test fails, `["Measurement correction 1: [Errno 2] No s[465 chars]md'"] != []`.
     - After every control, the working tree diff equals `fix-CR-01.patch` again.

## Readings

- **Base:** R1 (fixtures, the two dispatcher runs, `open`), R2 (the class sweep over the base tree: 4 sites with module-level openers, 6 with nested loaders).
- **Patched:** R3 (sweep 0), R4 (revert controls), R5 (dispatcher on both fixtures), R6 (mandatory-path derivation: `[]` for all four non-test-only files), R7–R9 (targeted modules and lint), R10 (inline bound), R11 (`git apply --check` on a clean base clone).
- **Targeted tests** on the final patched tree (one process and a fresh `TMPDIR` each; counts in `test.log` R9):
  - `tests.test_falsifiable_card_contract`: 231 tests, `OK (skipped=6)`.
  - `tests.test_source_field_census`: 21, `OK`.
  - `tests.test_measurement_corrections`: 22, `OK`; `tests.test_historical_reader_corrections`: 9, `OK`.
  - `tests.test_round_evidence`: 234, `OK`.
  - `tests.test_round_close`: 187, `OK`; `tests.test_round_close_2`: 130, `OK`; `tests.test_round_close_outcome_resume`: 51, `OK`.
  - `tests.test_wave_driver`: 180, `OK`; `tests.test_wave_driver_2`: 112, `OK`; `tests.test_wave_driver_routes`: 19, `OK`.
  - `tests.test_inner_redispatch`: 80, `OK`; `tests.test_codex_wave`: 74, `OK`; `tests.test_git_spawn_census`: 42, `OK`.
  - `tests.test_lightweight_contract`: 130, `OK` (the prose-assertion sweep included).
- **Lint** on the patched clone: `ruff format --check .` ("334 files already formatted"), `ruff check .` ("All checks passed!") and `python3 -m mypy` ("Success: no issues found in 55 source files"). All exit 0.
- **This report's staged gate** (R12–R15). With the patch unstaged in the clone, the dispatcher refuses before any gate runs ("unstaged path … would differ from the staged measurement"). With the patch parked outside the clone and only this report staged, `lossless`, `markdown-finding-reader`, `markdown-lightweight-reader`, `markdown-falsifiability-reader` and `markdown-report-reader` all pass, and the dispatcher exits 0.
- **One correction while measuring.** `tests.test_round_evidence.ReceiptRoleCensusTests` first classified the new census test as an unclassified live report reader, because `root.glob(pattern)` ran over a generated pattern tuple. The tuple was rewritten as literals, after which the census classifies nothing, and the module passes (R8, then R9).

## What was not done

- **The whole suite was not run**, because the brief forbids the whole-tree runner. The touched modules and the modules reaching the touched functions were run.
- **No end-to-end alias test for `_continued_initial_attempt`.** With the failed report's Source spelled as an alias, the route refuses earlier: `row[:2] == (guide, "initial")` compares the written spelling with the ledger's physical guide. That is the inverse class, an identity compared unfolded, and it belongs to a separate finding. The site is pinned by the census (R4h2) and by the unchanged `InitialContinuationTests`.
- **The fixture guide does not satisfy the runtime reader's planning template**, so neither dispatcher run exits 0. Both layouts stop at the same layout-independent refusal (R1d, R5a, R5c).
- **The census is static.** A ref routed through a callable parameter or a dictionary of paths is not followed. The planted control shows the shapes it does see.
- The consumer repositories were not read.

## Open operator questions

1. **Route.** `fix-CR-01.patch` does not fit `inline_repair_bound` (R10). Land it through the P1 route?
2. **The remaining duplicate resolvers** (`## Priced and kept`): collapse them onto `artifact_file`/`_blob_at` in a follow-up subtraction, or keep them?

## Priced and kept

| Subject | Price | Why it stays | Evidence |
|---|---|---|---|
| `context_packet.committed_artifact_path` | 20 lines; maps legacy→new at a commit, not new→legacy | correct for every identity it is handed (callers pass identities); collapsing it is a separate subtraction | base-clone AST line count; 25 resolver call sites across `tools/` |
| `outcome_measurement_recovery._physical` | 35 lines; one batched `ls-tree` per commit | correct, and batching is a recorded cost choice ("One listing answers every candidate") | its comment |
| `round_close._blob_at` | 8 lines | correct for an identity; the patch reuses it | R3d |
| `reader_adjudications.reader_adjudication_errors.load` | 15 lines; inline legacy→new fallback | handed over as a loader, not called with a reader's ref, so outside the sweep; a duplicate resolver | `tools/reader_adjudications.py:216` |
| Symlink pre-checks in the two `round_evidence` loaders | removed by the patch | `finding_guard._discover` refuses a symlinked artifact under both roots in the lossless gate that runs first | `references/finding_guard.py` `_discover` |

## Additive recommendations found and dropped

- **Teaching `round_close.artifact_file` to refuse symlinks itself.** The lossless gate already refuses them, and it would change every caller.
- **Running the whole staged-reader suite against a migrated copy of every fixture.** The four route tests and the census cover the class.

## Handoff
- Source: `operator request`
- Scope: `CR-01`
- State: `reviewed`
- Evidence: `82595fa823bc1c31c8ebedac31f1d84a3acd094f`
- Next: `/impl-guide docs/audits/pragmatic-review-report-v149.md`
