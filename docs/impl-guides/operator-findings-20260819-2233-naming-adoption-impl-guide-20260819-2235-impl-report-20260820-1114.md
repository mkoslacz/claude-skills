# Implementation Report — plumbrule naming adoption

## Summary

- **Source guide:** `docs/impl-guides/operator-findings-20260819-2233-naming-adoption-impl-guide-20260819-2235.md`
- **Source report:** `docs/audits/operator-findings-20260819-2233-naming-adoption.md`
- **Goal doc:** none
- **First guide:** none
- **Parent cycle:** none — standalone direct change
- **Severity floor:** low
- **Start profile:** default
- **Invocation mode:** initial/full
- **Verification feedback:** none — initial/full attempt
- **Previous verification-chain head:** none
- **Newest prior implementation evidence:** none — initial/full attempt
- **Attempted card subset:** `docs/impl-guides/operator-findings-20260819-2233-naming-adoption-impl-guide-20260819-2235.md#IMPL-01`, `docs/impl-guides/operator-findings-20260819-2233-naming-adoption-impl-guide-20260819-2235.md#IMPL-02`, `docs/impl-guides/operator-findings-20260819-2233-naming-adoption-impl-guide-20260819-2235.md#IMPL-03`
- **Result commit:** `f28404277d43b485932e7ef9f934cf215cfe1269`
- **Base:** `c54956337f03323f330be8f9c90f3eccfd499b08`
- **Toolkit version:** 10.0.0
- **Runtime and workspace mode:** Codex `collaboration.spawn_agent` launched Workstream B because it exposes a per-agent model and effort; the orchestrator kept Workstream A because `CLAUDE.md` and `AGENTS.md` are shared-document files reserved to it. The runtime offers no workspace isolation, so this was a shared working directory and only the orchestrator committed.
- **Reasoning tier applied:**
  - **Workstream A** (`docs/impl-guides/operator-findings-20260819-2233-naming-adoption-impl-guide-20260819-2235.md#IMPL-01`, `docs/impl-guides/operator-findings-20260819-2233-naming-adoption-impl-guide-20260819-2235.md#IMPL-03`) — tier `standard` → **GPT-5** primary Codex session. The primary-session effort value was not exposed by the runtime interface, so it is recorded as unavailable rather than inferred; this was orchestrator work, not an agent launch.
  - **Workstream B** (`docs/impl-guides/operator-findings-20260819-2233-naming-adoption-impl-guide-20260819-2235.md#IMPL-02`) — tier `high` → **gpt-5.6-sol** at effort **`ultra`**, per-agent through `collaboration.spawn_agent`.
  - No card was degraded, uplifted, or bundled across tiers.
- **Agent bases:** Workstream A began at `c54956337f03323f330be8f9c90f3eccfd499b08`; Workstream B reported that exact base. The shared checkout was clean and already at the expected base, so no recovery merge was needed.
- **Baseline tests:** Python 1203; Node 357 (353 pass / 0 fail / 4 skipped) at the verified `c54956337f03323f330be8f9c90f3eccfd499b08` handover base.
- **Final tests:** Python 1209 (+6); Node 357 (353 pass / 0 fail / 4 skipped, +0).
- **Branch coverage (changed files):** `references/finding_guard.py` 94%; other changed files are documentation or tests.
- **Mutation score (changed files):** N/A — no changed-file mutation-score quality script exists; observed mutations are recorded in `## Card walk`.
- **Managed-probe capacity evidence:** not applicable — this guide has no managed-probe owner or probe specification.
- **Managed-probe owner closeout:** not applicable.
- **Source-integrity evidence:** before staging this report at `f28404277d43b485932e7ef9f934cf215cfe1269`, `git worktree list --porcelain | grep -c '^worktree '` → 1 primary and 0 worktrees beyond it; `git tag -l 'impl-save/*' | wc -l` → 0 impl-save tags; `git branch --list 'worktree-wf_*' | wc -l` → 0 worktree-wf branches. `git status --porcelain=v1 -z | wc -c` → 0 status bytes, `git ls-files -s | wc -l` → 952 index entries, `git ls-files --others --exclude-standard -z | wc -c` → 0 untracked bytes, `git config --local --list | shasum -a 256` → `27d3e06bc3a3e94fd0973382fc8ffc79474325c8d94206cf7b64fe54f23be4f0`, and `git for-each-ref | wc -l` → 64 refs. No isolated workspace, stash, branch, tag, checkout, reset, or Git-administration change was made by either workstream.
- **Final post-join global audit:** not applicable — no managed workspace was allocated.
- **Total cards:** 3 | ✅ 3 | ❌ 0 | ⏸️ 0
- **Cards merged (shared root cause):** none.

## Card results

| Card | Outcome | Evidence |
|------|---------|----------|
| `docs/impl-guides/operator-findings-20260819-2233-naming-adoption-impl-guide-20260819-2235.md#IMPL-01` | implemented | `f28404277d43b485932e7ef9f934cf215cfe1269`; `tests.test_version_consistency` ran 22 tests, OK; the predecessor's live query resolved six version-display targets and all six now emit `plumbrule v{version}`. |
| `docs/impl-guides/operator-findings-20260819-2233-naming-adoption-impl-guide-20260819-2235.md#IMPL-02` | implemented | `f28404277d43b485932e7ef9f934cf215cfe1269`; `FindingVocabularyTests`, context-cost checks, and producer checks ran 16 tests, OK; `finding_guard.py check` stayed at 694 findings / 487 cards / 118 open. |
| `docs/impl-guides/operator-findings-20260819-2233-naming-adoption-impl-guide-20260819-2235.md#IMPL-03` | implemented | `f28404277d43b485932e7ef9f934cf215cfe1269`; `tests.test_version_consistency` derives all six shown group labels from `families.json` and catches a changed label by document. |

## Card walk

| Point | Card | Test | Change applied (old → new) | Applied result |
|-------|------|------|-----------------------------|----------------|
| `edge 1` — derive the version-display set live | `docs/impl-guides/operator-findings-20260819-2233-naming-adoption-impl-guide-20260819-2235.md#IMPL-01` | `git grep -l 'claude-skills v{version}' c54956337f03323f330be8f9c90f3eccfd499b08 -- '*/SKILL.md'` | six old version-display targets → the same six targets emitting `plumbrule v{version}` | `green-control` — the predecessor query returned six paths, the live old-name query returned none, and the live new-name query returned those same six paths. It is an execution-time derivation, not a persistent seventh-skill assertion. |
| `edge 2` — distribution metadata does not rename imports | `docs/impl-guides/operator-findings-20260819-2233-naming-adoption-impl-guide-20260819-2235.md#IMPL-01` | `python3 -c 'import tools; print(tools.__name__)'` | `pyproject.toml` `plumbrule` → `not-a-distribution` | `green-control` — `tools` still imported with exit 0 because distribution metadata and the `tools` package are independent mechanisms; restored byte-identical. |
| `edge 3` — newcomer readability | `docs/impl-guides/operator-findings-20260819-2233-naming-adoption-impl-guide-20260819-2235.md#IMPL-01` | none nameable | no executable mutation applied | `refused` — aesthetic readability has no falsifying assertion; recorded in `## Deviations from plan`. |
| `test Unit` — four self-names collapse | `docs/impl-guides/operator-findings-20260819-2233-naming-adoption-impl-guide-20260819-2235.md#IMPL-01` | `tests.test_version_consistency.VersionConsistencyTests.test_documents_and_project_have_one_package_identity` | `AGENTS.md` H1 `plumbrule` → `stale-name` | `match` — the named test reddened and named the divergent document; restored byte-identical. |
| `test Integration` — version synchronization stays independent | `docs/impl-guides/operator-findings-20260819-2233-naming-adoption-impl-guide-20260819-2235.md#IMPL-01` | `tests.test_version_consistency.VersionConsistencyTests.test_version_copies_agree_on_the_live_tree` | `README.md` H1 `plumbrule` → `renamed-only-for-control` | `green-control` — the version-only assertion stayed green with exit 0, while the separate identity assertion reddens the same kind of heading drift; restored byte-identical. |
| `edge 1` — legacy committed rows resolve | `docs/impl-guides/operator-findings-20260819-2233-naming-adoption-impl-guide-20260819-2235.md#IMPL-02` | `tests.test_skill_behaviour.FindingVocabularyTests.test_a_legacy_product_ref_resolves_through_a_target_lifecycle_chain` | remove `PR` from `FINDING_TOKEN` | `match` — the temporary target chain failed because its guide card no longer had an exact source finding reference; restored byte-identical. |
| `edge 2` — external legacy rows remain readable | `docs/impl-guides/operator-findings-20260819-2233-naming-adoption-impl-guide-20260819-2235.md#IMPL-02` | `tests.test_skill_behaviour.FindingVocabularyTests.test_product_prefix_migration_retains_the_legacy_prefix_permanently` | remove `PR` from `FINDING_TOKEN` | `match` — `PR` prefix and `PR-01` identifier subtests reddened; restored byte-identical. |
| `edge 3` — HAND remains outside the vocabulary | `docs/impl-guides/operator-findings-20260819-2233-naming-adoption-impl-guide-20260819-2235.md#IMPL-02` | `tests.test_skill_behaviour.FindingVocabularyTests.test_hand_nn_is_not_pulled_into_the_derived_vocabulary` | add `HAND` to `FINDING_TOKEN` | `match` — the exclusion assertion reddened; restored byte-identical. |
| `test Unit` — derived prefix and reader enumerations | `docs/impl-guides/operator-findings-20260819-2233-naming-adoption-impl-guide-20260819-2235.md#IMPL-02` | `test_product_prefix_migration_retains_the_legacy_prefix_permanently`, `test_review_lifecycle_enumerates_every_guard_accepted_prefix`, `test_conversion_review_modes_enumerates_every_guard_accepted_prefix` | separately remove `PROD` from the token, lifecycle stable-ID sentence, and conversion tracked list | `match` — current-prefix/id and each named enumeration assertion reddened; each file restored byte-identical. |
| `test Integration` — current corpus retains every ref | `docs/impl-guides/operator-findings-20260819-2233-naming-adoption-impl-guide-20260819-2235.md#IMPL-02` | `python3 references/finding_guard.py check --root . --base HEAD` | remove `PR` from `FINDING_TOKEN` | `green-control` — the tracked corpus remained 694 findings / 487 cards / 118 open because it has zero `PR-nn` finding rows; the target-lifecycle test above covers the legacy-resolution mechanism. |
| `edge 1` — unassigned skill remains visible | `docs/impl-guides/operator-findings-20260819-2233-naming-adoption-impl-guide-20260819-2235.md#IMPL-03` | `tests.test_version_consistency.VersionConsistencyTests.test_every_documented_skill_group_is_derived_from_families_fixture` | README group `unassigned` → `stale-group` | `match` — the named test reddened and isolated `README.md`; restored byte-identical. |
| `edge 2` — future sixth family | `docs/impl-guides/operator-findings-20260819-2233-naming-adoption-impl-guide-20260819-2235.md#IMPL-03` | none nameable | no mutation can make a static Markdown row appear without editing that document | `refused` — the guide's claimed automatic appearance is not implemented by any generator; the new guard detects fixture/document drift instead. Recorded in `## Deviations from plan`. |
| `test Unit` — shown labels derive from the fixture | `docs/impl-guides/operator-findings-20260819-2233-naming-adoption-impl-guide-20260819-2235.md#IMPL-03` | `tests.test_version_consistency.VersionConsistencyTests.test_a_drifted_document_group_label_is_detected` | one temporary inventory label → `not-a-fixture-group` | `match` — each divergent document was isolated by the derived-label defect reader. |
| `test Integration` — gate-block copies stay independent | `docs/impl-guides/operator-findings-20260819-2233-naming-adoption-impl-guide-20260819-2235.md#IMPL-03` | `tests.test_version_consistency.VersionConsistencyTests.test_every_documented_gate_block_copy_is_identical` | `README.md` H1 `plumbrule` → `renamed-only-for-control` | `green-control` — the gate-copy assertion stayed green with exit 0 because the inventory edit did not reach a quality-gate block; restored byte-identical. |

## Probe results

| Probe | Card | Target | Payload (old → new) | Command | Verdict | Reddened (set difference) |
|-------|------|--------|----------------------|---------|---------|---------------------------|

## Architectural changes

- The public skill inventories now derive their visible group vocabulary from `tests/fixtures/skill-behaviour/families.json`, guarded by a reader that never maintains a second label list.
- `FINDING_TOKEN` is explicitly a compatibility vocabulary: new product-review reports emit `PROD-nn`, while `PR-nn` remains parseable for legacy and external target repositories.

## Warnings

- The source guide records toolkit version 9.0.0; execution correctly retained the current 10.0.0 and did not change `version.txt`.

## CLAUDE.md Changes Made

- Replaced the public H1 with `plumbrule` and added the fixture-derived `Group` column to `## Skill map`; no quality-gate block changed.

## Deviations from plan

1. The newcomer-readability bullet is deliberately non-executable. It has a visible `refused` card-walk result instead of being presented as test coverage.
2. The guide says a future sixth family appears in static documents without an edit. No generator exists to do that. The delivered guard makes a fixture expansion redden until documentation is deliberately updated; it does not manufacture a row.
3. Removing `PR` did not redden the current repository-wide guard because this corpus has zero `PR-nn` finding rows. A temporary target lifecycle-chain regression now proves the required backward-compatibility behavior instead.
4. The primary Codex session did not expose a live effort value to the orchestration interface. The report names the model and records the missing effort rather than inventing a session default.
5. The guide's listed scopes named production/document files only. Three narrow test files were added because its Definition of Done explicitly requires the identity, producer, and fixture-derived regression guards; no unrelated path was changed.

## Failed / skipped cards

None. All three admitted cards are implemented.

## Follow-up

- **Verify next:** in a fresh no-history session run `/impl-verify docs/impl-guides/operator-findings-20260819-2233-naming-adoption-impl-guide-20260819-2235.md docs/impl-guides/operator-findings-20260819-2233-naming-adoption-impl-guide-20260819-2235-impl-report-20260820-1114.md` using those exact paths.

## Handoff

- Source: `docs/impl-guides/operator-findings-20260819-2233-naming-adoption-impl-guide-20260819-2235.md`
- Scope: `docs/impl-guides/operator-findings-20260819-2233-naming-adoption-impl-guide-20260819-2235.md#IMPL-01`, `docs/impl-guides/operator-findings-20260819-2233-naming-adoption-impl-guide-20260819-2235.md#IMPL-02`, `docs/impl-guides/operator-findings-20260819-2233-naming-adoption-impl-guide-20260819-2235.md#IMPL-03`
- State: `implemented`
- Evidence: `f28404277d43b485932e7ef9f934cf215cfe1269`; Python 1209, OK under Node 22.22.3; `npm run test` 357 tests (353 pass / 0 fail / 4 skipped), native Node coverage receipt passed, and all formatter/lint/guard gates green.
- Next: `/impl-verify docs/impl-guides/operator-findings-20260819-2233-naming-adoption-impl-guide-20260819-2235.md docs/impl-guides/operator-findings-20260819-2233-naming-adoption-impl-guide-20260819-2235-impl-report-20260820-1114.md`
