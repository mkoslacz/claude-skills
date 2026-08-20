# Implementation Verification Report

**Delivery round:** none — standalone delivery outside a Review Cycle

## Verification moment

- **Date:** 2026-08-20 12:04:14
- **Branch:** main
- **Commit:** `05b2c6a404a427ef72b51c3d08ca79cc763babbc` — docs: record plumbrule naming implementation [IMPL-01 IMPL-02 IMPL-03]
- **Impl guide:** `docs/impl-guides/operator-findings-20260819-2233-naming-adoption-impl-guide-20260819-2235.md`
- **Implementation report:** `docs/impl-guides/operator-findings-20260819-2233-naming-adoption-impl-guide-20260819-2235-impl-report-20260820-1114.md`
- **Goal doc:** none
- **First guide:** none
- **Parent cycle:** none — standalone direct change
- **Severity floor:** low
- **Start profile:** default
- **Previous verification-chain head:** none
- **Attempted cards:** `docs/impl-guides/operator-findings-20260819-2233-naming-adoption-impl-guide-20260819-2235.md#IMPL-01`, `docs/impl-guides/operator-findings-20260819-2233-naming-adoption-impl-guide-20260819-2235.md#IMPL-02`, `docs/impl-guides/operator-findings-20260819-2233-naming-adoption-impl-guide-20260819-2235.md#IMPL-03`
- **Source reports:** `docs/audits/operator-findings-20260819-2233-naming-adoption.md`
- **Reviewer:** Codex (impl-verify skill)
- **Toolkit version:** 10.0.0
- **Reasoning tier applied:** verifier tier `high`, start profile `default`, model
  `gpt-5.6-sol`, effort `ultra`, passed explicitly per agent rather than inherited. This is the
  strongest implementing rung recorded by the report under test: IMPL-02 used tier `high`, model
  `gpt-5.6-sol`, effort `ultra`; IMPL-01 and IMPL-03 used tier `standard` in the primary GPT-5
  session, whose effort coordinate the implementation runtime did not expose. Verification is
  therefore at least as strong as every implementing rung and does not guess the unavailable value.
- **Managed-probe capacity evidence:** one serial batch under owner
  `verifier:naming-adoption-20260820-0934`, admitted with `--max-live-owners 2`,
  `--max-managed-bytes 1000000000`, `--min-free-bytes 2000000000`, and `--timeout 1200`.
  Conservative estimate: `allocated_bytes 20197376`, `logical_bytes 17725205`, `lfs_bytes 0`.
  The admission method, verbatim, was `git ls-tree blob sizes rounded to filesystem allocation unit
  4096, plus directory/.git overhead; repository line-ending config expands=False; CRLF worst case
  (every LF doubled) applied to 0 paths; $Id$ keyword worst case applied to 0 paths;
  working-tree-encoding worst case (four bytes per code point plus a byte-order mark) applied to 0
  paths; 0 declared checkout filters neutralized per command (none), so every filtered path — a Git
  LFS pointer file included — materializes as its raw blob at exactly this size; sparse checkout
  enabled=False; 0 submodule entries counted as empty directories; live declared spec/overlay bytes,
  symlink targets, and parent directories rounded to filesystem allocation unit 4096`. Observed
  managed bytes were allocated `0` → `19726336`, logical `0` → `17764017`; free bytes were
  `12516265984` → `12496232448`. `live_owners_before` was `[]`, `live_owners_after` was
  `["verifier:naming-adoption-20260820-0934"]`, so concurrency was 1 of 2. Result:
  `admitted: true`, `refusal_reason: null`, `success: true`.
- **Managed-probe owner closeout:** `verifier:naming-adoption-20260820-0934` →
  `{"clean":true,"lease_absent":true,"path":"/private/var/folders/w8/wcgmrhfn2pbcm7rn88qv8vh40000gn/T/codex-managed-probe-worktrees-v1/e2d9a06f25cd6ba28978a35828b3d8a0e469ed232380806da90cc257c13d4c8e/verifier-329de6a5a23a8f5cebb177e5407f6890","path_absent":true,"proof_error":null,"registration_absent":true}`.
- **Source-integrity evidence:** the snapshots immediately before and after the managed batch were
  identical: `git status --porcelain` 0 bytes; HEAD
  `05b2c6a404a427ef72b51c3d08ca79cc763babbc`; tracked bytes `17721634`; untracked bytes `0`;
  index/tree digest `sha256:2e25ae834241672ef65045ef2ce9c94e6b93c94ef1290892f35a30cbe8522591`;
  local-config digest `sha256:450d828fec1c64d9d3350e92766ba4df6d12726a65ec3dfa14aef2174e165f53`;
  global-config digest `sha256:67abe9ea3e575898480ece15474ac1e4b66566a4d17f352780d522dbe9f4f380`;
  refs digest `sha256:08c7db8c73755b640cc815b7edf5c0c4438852ca04aaf29f2ae7504f4a13ea55`;
  Git-admin listing digest `sha256:b224a54d918ca544676581938e62fd0b4e838acd3a5a739f57bcae3d3ff041fb`;
  worktree-list digest `sha256:59e1c0cf631703bb7fa955ac1ed6e305e60d40d3dcf7ba08161b166055708d0c`;
  count-objects digest `sha256:0f744165bc94fa17275263770851a82ad9fc54b9c62a915c92586590524dd148`.
  The temporary `.probe-specs/naming-adoption-verifier-20260820.json` existed only between those
  readings and was removed; nothing was staged, and no source or Git administration changed.
- **Final post-join global audit:**
  `python3 /Users/botmateusz/workspaces/claude/claude-skills/references/scratch_workspace.py audit --repo /Users/botmateusz/workspaces/claude/claude-skills --assert-clean --json`
  exited 0 at `2026-08-20T10:05:51.180992+00:00` with `managed_registered_count: 0`,
  `managed_path_count: 0`, `logical_bytes: 0`, `allocated_bytes: 0`, `rows: []`,
  `duplicate_owners: []`, `private_object_stores: []`, `registry_path_divergence: []`, and
  `violations: []`.

`<resolved-toolkit>` is `/Users/botmateusz/workspaces/claude/claude-skills`, resolved from the
installed `impl-verify` skill's `references` target. The verifier began in a fresh delegated session
with no implementation history. The source tree was clean and already at the expected committed
base, so no recovery merge was necessary.

## Dashboard

| Metric | Value |
|--------|-------|
| Total cards | 3 |
| ✅ Implemented | 3 (100%) |
| ⚠️ Partial | 0 (0%) |
| ❌ Not implemented | 0 (0%) |
| 🔀 Differently than plan | 1 — IMPL-03 reaches the source goal with a fail-closed derived guard rather than the guide's impossible automatic rewrite of static Markdown |
| 🗑️ No longer needed | 0 |
| Total DoD points | 15 |
| DoD points met | 15 (100%) |
| Tests required | 6 documented scenarios |
| Tests existing | 6 (100%) |
| Tests passing | Python 1209 / 1209; Node 357 (353 pass / 0 fail / 4 skipped) |
| Falsifiability samples recorded | 3 of 3 walked cards; 6 independently executed mutations |
| Branch coverage (changed files) | `references/finding_guard.py` 94%; every other changed production artifact is Markdown/TOML, while the remaining changed Python files are tests |
| Mutation score (changed files) | N/A — no configured changed-file mutation scorer; the mandatory sample is 6 / 6 matches |
| New findings (holistic audit) | 0 |

## Completion score: 100%

Calculate: (3 implemented × 1.0 + 0 partial × 0.5) / (3 total − 0 no-longer-needed) × 100 =
100%. IMPL-03 is counted as implemented because its source objective and all five DoD points are
met; its detail section records the acceptable implementation difference rather than hiding it.

---

## Card verification

| Card | Outcome | Evidence |
|------|---------|----------|
| `docs/impl-guides/operator-findings-20260819-2233-naming-adoption-impl-guide-20260819-2235.md#IMPL-01` | verified | `f28404277d43b485932e7ef9f934cf215cfe1269`; four identity sources independently read as the singleton `plumbrule`, the predecessor-derived six version-display paths equal the live six, `git diff --name-status` contains no rename, targeted tests pass, and `PROBE-NAME-01` reddens the identity assertion |
| `docs/impl-guides/operator-findings-20260819-2233-naming-adoption-impl-guide-20260819-2235.md#IMPL-02` | verified | `f28404277d43b485932e7ef9f934cf215cfe1269`; the derived vocabulary contains both `PROD` and `PR`, both reader projections and the new producer agree, four mandatory-path families were re-measured, and `PROBE-VOCAB-01` through `PROBE-VOCAB-03` all redden the intended assertions |
| `docs/impl-guides/operator-findings-20260819-2233-naming-adoption-impl-guide-20260819-2235.md#IMPL-03` | verified | `f28404277d43b485932e7ef9f934cf215cfe1269`; all three documents expose exactly the five fixture families plus `unassigned`, their gate blocks remain identical, and `PROBE-GROUP-01` plus `PROBE-GROUP-02` prove both document drift and a disabled derived guard are visible. The static-document auto-projection edge was implemented differently, acceptably, as fail-closed drift detection |

## Verification chain

- Report under test: `docs/impl-guides/operator-findings-20260819-2233-naming-adoption-impl-guide-20260819-2235-impl-report-20260820-1114.md`
- Previous verification-chain head: none
- New head: `docs/impl-guides/operator-findings-20260819-2233-naming-adoption-impl-guide-20260819-2235-verify-report-20260820-1204.md`
- Attempted set: `docs/impl-guides/operator-findings-20260819-2233-naming-adoption-impl-guide-20260819-2235.md#IMPL-01`, `docs/impl-guides/operator-findings-20260819-2233-naming-adoption-impl-guide-20260819-2235.md#IMPL-02`, `docs/impl-guides/operator-findings-20260819-2233-naming-adoption-impl-guide-20260819-2235.md#IMPL-03`
- Re-measured set: IMPL-01, IMPL-02, IMPL-03 — the complete initial/full attempted set
- Cumulative verified set: IMPL-01, IMPL-02, IMPL-03

### Contract validation before measuring any card

- The implementation report is committed at
  `05b2c6a404a427ef72b51c3d08ca79cc763babbc`; its `Source guide`, Handoff `Source`, and every
  attempted-card reference name the exact guide argument.
- Its attempted-card set is explicit, duplicate-free, contains all three guide cards exactly once,
  and agrees with `Invocation mode: initial/full`.
- Its standalone Goal tuple is internally consistent: Goal doc `none`, First guide `none`, Parent
  cycle `none — standalone direct change`, Severity floor `low`, Start profile `default`.
- Git ancestry establishes order: guide commit
  `9956742a1028091c56e34ca9a4bcd6b95f1a9c15` precedes result commit
  `f28404277d43b485932e7ef9f934cf215cfe1269`, which precedes implementation-report commit
  `05b2c6a404a427ef72b51c3d08ca79cc763babbc`. The report's Base
  `c54956337f03323f330be8f9c90f3eccfd499b08` is the result commit's parent.
- No earlier verification report consumes this implementation report, and the chain head is
  correctly `none`.

---

## Probe results

All six rows are this verifier's independent managed executions against exact ref
`05b2c6a404a427ef72b51c3d08ca79cc763babbc`; none is copied from the implementation report. One
temporary spec held six unique targets and was removed after the runner closed the owner. Every
probe measured its baseline and probed halves, ran 1 / 1 selected test in each half, returned
`match`, and restored through the managed closeout. The `Command` cell repeats the exact invocation
used for every row so the report does not substitute an inner test command or an alias.

| Probe | Card | Target | Payload (old → new) | Command | Verdict | Reddened (set difference) |
|-------|------|--------|----------------------|---------|---------|---------------------------|
| `PROBE-NAME-01` | `docs/impl-guides/operator-findings-20260819-2233-naming-adoption-impl-guide-20260819-2235.md#IMPL-01` | `README.md:1` | `# plumbrule` → `# stale-name` | `python3 /Users/botmateusz/workspaces/claude/claude-skills/references/scratch_workspace.py run-probes --repo /Users/botmateusz/workspaces/claude/claude-skills --ref 05b2c6a404a427ef72b51c3d08ca79cc763babbc --owner verifier:naming-adoption-20260820-0934 --spec .probe-specs/naming-adoption-verifier-20260820.json --max-live-owners 2 --max-managed-bytes 1000000000 --min-free-bytes 2000000000 --timeout 1200 --json` | match | `tests.test_version_consistency.VersionConsistencyTests.test_documents_and_project_have_one_package_identity` |
| `PROBE-VOCAB-01` | `docs/impl-guides/operator-findings-20260819-2233-naming-adoption-impl-guide-20260819-2235.md#IMPL-02` | `references/finding_guard.py:81` | `FINDING_TOKEN = r"(?:CR&#124;LCR&#124;PROD&#124;PR&#124;UX&#124;CONV&#124;LEG&#124;VAULT&#124;IV&#124;OP&#124;EFF)-\d+"` → `FINDING_TOKEN = r"(?:CR&#124;LCR&#124;PR&#124;UX&#124;CONV&#124;LEG&#124;VAULT&#124;IV&#124;OP&#124;EFF)-\d+"` | `python3 /Users/botmateusz/workspaces/claude/claude-skills/references/scratch_workspace.py run-probes --repo /Users/botmateusz/workspaces/claude/claude-skills --ref 05b2c6a404a427ef72b51c3d08ca79cc763babbc --owner verifier:naming-adoption-20260820-0934 --spec .probe-specs/naming-adoption-verifier-20260820.json --max-live-owners 2 --max-managed-bytes 1000000000 --min-free-bytes 2000000000 --timeout 1200 --json` | match | `tests.test_skill_behaviour.FindingVocabularyTests.test_product_prefix_migration_retains_the_legacy_prefix_permanently` |
| `PROBE-VOCAB-02` | `docs/impl-guides/operator-findings-20260819-2233-naming-adoption-impl-guide-20260819-2235.md#IMPL-02` | `references/finding_guard.py:81` | `FINDING_TOKEN = r"(?:CR&#124;LCR&#124;PROD&#124;PR&#124;UX&#124;CONV&#124;LEG&#124;VAULT&#124;IV&#124;OP&#124;EFF)-\d+"` → `FINDING_TOKEN = r"(?:CR&#124;LCR&#124;PROD&#124;UX&#124;CONV&#124;LEG&#124;VAULT&#124;IV&#124;OP&#124;EFF)-\d+"` | `python3 /Users/botmateusz/workspaces/claude/claude-skills/references/scratch_workspace.py run-probes --repo /Users/botmateusz/workspaces/claude/claude-skills --ref 05b2c6a404a427ef72b51c3d08ca79cc763babbc --owner verifier:naming-adoption-20260820-0934 --spec .probe-specs/naming-adoption-verifier-20260820.json --max-live-owners 2 --max-managed-bytes 1000000000 --min-free-bytes 2000000000 --timeout 1200 --json` | match | `tests.test_skill_behaviour.FindingVocabularyTests.test_a_legacy_product_ref_resolves_through_a_target_lifecycle_chain` |
| `PROBE-VOCAB-03` | `docs/impl-guides/operator-findings-20260819-2233-naming-adoption-impl-guide-20260819-2235.md#IMPL-02` | `product-review/SKILL.md:16-17` | `use stable \`PROD-nn\` IDs` → `use stable \`PR-nn\` IDs` | `python3 /Users/botmateusz/workspaces/claude/claude-skills/references/scratch_workspace.py run-probes --repo /Users/botmateusz/workspaces/claude/claude-skills --ref 05b2c6a404a427ef72b51c3d08ca79cc763babbc --owner verifier:naming-adoption-20260820-0934 --spec .probe-specs/naming-adoption-verifier-20260820.json --max-live-owners 2 --max-managed-bytes 1000000000 --min-free-bytes 2000000000 --timeout 1200 --json` | match | `tests.test_lightweight_contract.LightweightContractTests.test_product_review_emits_only_the_current_product_prefix` |
| `PROBE-GROUP-01` | `docs/impl-guides/operator-findings-20260819-2233-naming-adoption-impl-guide-20260819-2235.md#IMPL-03` | `README.md:19` | `&#124; unassigned &#124; \`kickstart\` &#124; bootstrap a new/empty project with structure and conventions ready for review-driven development &#124;` → `&#124; stale-group &#124; \`kickstart\` &#124; bootstrap a new/empty project with structure and conventions ready for review-driven development &#124;` | `python3 /Users/botmateusz/workspaces/claude/claude-skills/references/scratch_workspace.py run-probes --repo /Users/botmateusz/workspaces/claude/claude-skills --ref 05b2c6a404a427ef72b51c3d08ca79cc763babbc --owner verifier:naming-adoption-20260820-0934 --spec .probe-specs/naming-adoption-verifier-20260820.json --max-live-owners 2 --max-managed-bytes 1000000000 --min-free-bytes 2000000000 --timeout 1200 --json` | match | `tests.test_version_consistency.VersionConsistencyTests.test_every_documented_skill_group_is_derived_from_families_fixture` |
| `PROBE-GROUP-02` | `docs/impl-guides/operator-findings-20260819-2233-naming-adoption-impl-guide-20260819-2235.md#IMPL-03` | `tests/test_version_consistency.py:179` | `if documented_group_labels(root, document) != expected` → `if False` | `python3 /Users/botmateusz/workspaces/claude/claude-skills/references/scratch_workspace.py run-probes --repo /Users/botmateusz/workspaces/claude/claude-skills --ref 05b2c6a404a427ef72b51c3d08ca79cc763babbc --owner verifier:naming-adoption-20260820-0934 --spec .probe-specs/naming-adoption-verifier-20260820.json --max-live-owners 2 --max-managed-bytes 1000000000 --min-free-bytes 2000000000 --timeout 1200 --json` | match | `tests.test_version_consistency.VersionConsistencyTests.test_a_drifted_document_group_label_is_detected` |

## Falsifiability samples

`A` is the static count of new assertion statements in each card's changed test surface over
`c54956337f03323f330be8f9c90f3eccfd499b08..f28404277d43b485932e7ef9f934cf215cfe1269`.
The required sample is `ceil(sqrt(A))`: 1, 3, and 2 respectively. Each selected assertion was
mutated once through the managed runner; no predicted name is substituted for the measured set
difference.

| Card | `A` | Sampled | Mutation (old → new) | Reddened (set difference) | Restored |
|------|-----|---------|----------------------|---------------------------|----------|
| `docs/impl-guides/operator-findings-20260819-2233-naming-adoption-impl-guide-20260819-2235.md#IMPL-01` | 1 | 1 — `test_documents_and_project_have_one_package_identity` | `README.md:1` `# plumbrule` → `# stale-name` | `test_documents_and_project_have_one_package_identity` | byte-identical |
| `docs/impl-guides/operator-findings-20260819-2233-naming-adoption-impl-guide-20260819-2235.md#IMPL-02` | 9 | 3 — legacy permanence, target-chain legacy resolution, current producer | remove `PROD` from `FINDING_TOKEN`; remove `PR` from `FINDING_TOKEN`; producer `PROD-nn` → `PR-nn` | `test_product_prefix_migration_retains_the_legacy_prefix_permanently`; `test_a_legacy_product_ref_resolves_through_a_target_lifecycle_chain`; `test_product_review_emits_only_the_current_product_prefix` | byte-identical |
| `docs/impl-guides/operator-findings-20260819-2233-naming-adoption-impl-guide-20260819-2235.md#IMPL-03` | 3 | 2 — live-document group equality and synthetic drift reader | README first inventory group `unassigned` → `stale-group`; derived-defect condition → `False` | `test_every_documented_skill_group_is_derived_from_families_fixture`; `test_a_drifted_document_group_label_is_detected` | byte-identical |

Restoration is also proved for the batch as a whole: the pre/post status, HEAD, tracked and
untracked byte counts, index, configuration, refs, Git administration, object count, and worktree
list are identical; the owner closeout is clean and the final global audit is empty.

---

## Per-card verification

### IMPL-01 — One package name ✅

**Status:** Complete as planned.

**DoD checklist:**

- [x] The four public identities collapse to one — `README.md:1`, `AGENTS.md:1`, and
  `CLAUDE.md:1` are `# plumbrule`; `pyproject.toml:6` is `name = "plumbrule"`. The source
  observable independently returns `['plumbrule']`.
- [x] No skill directory, skill name, or finding class changed —
  `git diff --name-status c549563..f284042` contains 17 `M` entries and no add/delete/rename pair;
  `git diff --summary` reports no rename.
- [x] `python3 tools/skill_payload_budget.py` exits 0. The six predecessor-derived skill deltas are
  recorded and independently reproduced: `brain-memory` 20914 → 20910, `kickstart` 12663 → 12659,
  `learn-project` 19779 → 19775, `latest-changes-review` 9924 → 9920, `memory-curate` 7759 → 7755,
  and `session-wrap-up` 26420 → 26416 bytes; each is exactly −4 bytes.
- [x] Existing tests pass, including all 22 tests in `tests.test_version_consistency`; the complete
  Python suite passes 1209 / 1209.

**Tests:**

- Unit: ✅ `test_documents_and_project_have_one_package_identity` exists, passes, and
  `PROBE-NAME-01` proves a single stale H1 reddens it.
- Integration: ✅ `tests.test_version_consistency` passes unchanged; the full suite confirms the
  rename did not reach the synchronized version value.
- E2E: N/A — not required by the card.

**Edge cases:**

- ✅ The version-display set was derived from the predecessor, not hardcoded: the old query names
  exactly `brain-memory`, `kickstart`, `learn-project`, `latest-changes-review`, `memory-curate`, and
  `session-wrap-up`; the live old-name query is empty and the live `plumbrule v{version}` query
  returns those same six paths.
- ✅ Distribution metadata did not rename imports — `python3 -c 'import tools;
  print(tools.__name__)'` exits 0 and prints `tools`.
- ✅ Newcomer readability remains explicitly non-testable, exactly as the guide states; no test is
  presented as settling an aesthetic judgment.

**Architecture:** ✅ The distribution identity changed without changing the import package or any
directory. The six version-display copies remain projections of the one `version.txt` value through
`references/version-display.md`.

---

### IMPL-02 — PROD-nn beside PR-nn, and PR-nn forever ✅

**Status:** Complete as planned.

**DoD checklist:**

- [x] `references/finding_guard.py:81` derives both `PROD` and `PR`; the source observable returns
  the current prefix set followed by `True True`.
- [x] The permanent-retention reason is adjacent to the alternation at
  `references/finding_guard.py:78-80`, including external target repositories and the superset rule.
- [x] `references/review-lifecycle.md:31-41` and
  `references/conversion-review-modes.md:16` equal the guard-derived vocabulary;
  `FindingVocabularyTests` passes.
- [x] `product-review/SKILL.md:16-17` instructs new reports to emit stable `PROD-nn` IDs. No
  committed report changed: every changed audit/guide artifact is the new implementation report,
  not a historical product report.
- [x] `references/review-lifecycle.md` is 21887 bytes both before and after, a net delta of 0. Its
  four mandatory-path families were live-remeasured: review maximum `extended-code-review` 71578,
  delivery maximum `impl-verify` 102358, experience maximum `conversion-review` 120993, and memory
  maximum `vault-review` 72053 bytes. The design family does not read this reference. The recorded
  family maximum test passes against the live fixture.
- [x] Existing tests pass: the focused vocabulary/producer run is green and the complete Python
  and Node blocks are green.

**Tests:**

- Unit: ✅ the derived-set, permanent-legacy, both reader-enumeration, and producer assertions exist
  and pass. `PROBE-VOCAB-01` and `PROBE-VOCAB-03` prove the current prefix and producer checks can
  fail.
- Integration: ✅ the repository guard exits 0 with 694 findings / 487 cards / 118 open. The live
  repository currently contains no `PR-nn` finding row, so `PROBE-VOCAB-02` uses the committed
  target-lifecycle fixture and proves removing `PR` breaks legacy resolution.
- E2E: N/A — not required by the card.

**Edge cases:**

- ✅ A committed or target-repository `PR-nn` row remains parseable. Both independent `PR` removal
  probes redden named compatibility assertions.
- ✅ An older external toolkit copy is covered by the same permanent-superset rule, asserted by
  `test_product_prefix_migration_retains_the_legacy_prefix_permanently`.
- ✅ `HAND-nn` remains outside `FINDING_TOKEN`; the named exclusion test passes in the focused and
  complete suites.

**Architecture:** ✅ The parser vocabulary remains the one machine source, with two guarded reader
projections. Producer output moved forward while parsing remained backward compatible; no immutable
record was migrated.

---

### IMPL-03 — One source for the group labels 🔀

**Status:** The source goal and every DoD point are complete. One edge-case mechanism is acceptably
different from the plan: static Markdown is not automatically generated, so a new fixture family
causes a named red guard until the three public inventories are deliberately updated.

**DoD checklist:**

- [x] Every group label in `README.md`, `AGENTS.md`, and `CLAUDE.md` is one of the five current
  `families.json` keys or `unassigned`.
- [x] The source observable reads 6 shown labels, 5 families, and the full five-family intersection
  `['delivery', 'design', 'experience', 'memory', 'review']`, replacing the old 2-of-8 overlap.
- [x] `test_every_documented_gate_block_copy_is_identical` passes; the diff touches inventory
  regions and leaves the mirrored gate blocks byte-identical across all four owners.
- [x] `fixture_group_labels()` derives the expected set from
  `tests/fixtures/skill-behaviour/families.json`; neither the reader nor the assertion lists five
  family names. `PROBE-GROUP-02` proves disabling the derived comparison reddens its regression test.
- [x] Existing tests pass, including both new group-label assertions and the complete gate blocks.

**Tests:**

- Unit: ✅ the live three-document equality assertion and the synthetic divergent-document reader
  both exist and pass. `PROBE-GROUP-01` and `PROBE-GROUP-02` independently prove both layers can
  fail.
- Integration: ✅ `test_every_documented_gate_block_copy_is_identical` passes in the focused and
  complete suites.
- E2E: N/A — not required by the card.

**Edge cases:**

- ✅ Unassigned skills stay visible: `kickstart`, `learn-project`, and `toolkit-help` appear under
  `unassigned` rather than disappearing from an inventory.
- 🔀 A future sixth family cannot appear in static Markdown without editing Markdown. The delivered
  behavior is the enforceable version of the source's single-authority goal: the fixture changes
  first, the derived guard names all three stale projections, and the gate remains red until they
  agree. No test hardcodes the number five. This is preferable to an unrequested document generator
  and is the same guarded-projection pattern the repository already uses for finding vocabulary.

**Architecture:** ✅ The fixture is authoritative and the documents are guarded projections. The
implementation adds no second vocabulary constant and no generator/state store.

---

## Holistic audit

### Consistency across cards — ✅

The three changes reinforce one vocabulary boundary: `plumbrule` is package identity only, skill
names remain unchanged, `PROD` is a new producer class while `PR` remains a parser compatibility
class, and fixture family names are public grouping labels rather than new skill names. No card
silently widens another card's rename scope. The guide's source report and its three expected-effect
observables all read the intended post-change state.

### Regressions — ✅

Every documented gate was run whole with Node 22 first on `PATH`; exit codes and failure blocks were
read from captured files.

- `python3 -m coverage run --branch -m unittest discover -s tests -t .` — 1209 tests in
  1252.494 seconds, `OK`, exit 0.
- Coverage floors — `references/finding_guard.py` 94% (floor 91), `tools/*` 89% (floor 83),
  `references/scratch_workspace.py` 84% (floor 83), and
  `references/review-cycle-phase-contract.py` 85% (floor 85), all exit 0.
- `python3 references/finding_guard.py check --root . --base HEAD` — exit 0, 694 findings / 487
  cards / 118 open, 644 artifacts in scope and Git-visible.
- `python3 tools/skill_payload_budget.py` — exit 0, total 424396 bytes, largest
  `design-prototype` 43942, target 33000, hard cap 50000.
- `python3 -m ruff format --check .`, `python3 -m ruff check .`, `python3 -m mypy`, and shellcheck
  over every tracked shell script — all exit 0.
- Node `v22.22.3`, npm `10.9.8`; `npm ci` and the normalized npm-audit policy check exit 0 with 0
  vulnerabilities.
- `npm run test` — 357 total, 353 pass / 0 fail / 4 skipped, exit 0.
- `npm run test:coverage` — passed receipt for 357 tests, evidence digest
  `sha256:c7ca261ef474ebe0c7288d20c83d2a1df65c4620369db5be98e55a69aca31c31`, exit 0.
- `npm run format:check` and `npm run lint` — exit 0.

### Missed aspects — ✅

None. OP-01's single public name, OP-02's current-plus-legacy product vocabulary, and OP-03's public
fixture vocabulary are all observable in the live artifact. The operator explicitly declined a
future skill-naming rule; this implementation does not reintroduce one. The guide's recorded 9.0.0
authoring version is historical metadata, while execution and verification correctly use the live
10.0.0 without changing `version.txt`.

### Interfaces and data flow — ✅

No endpoint, schema, dependency, import path, or executable API changed. The only parser expansion is
backward compatible. Document tables, version-display targets, and producer instructions are
guarded projections; `families.json`, `FINDING_TOKEN`, `version.txt`, and the package identity remain
their respective authorities.

## Findings (sorted by severity)

None. All three cards meet their DoD under independent measurement, all six sampled mutations
redden the intended assertion, every managed owner closed cleanly, and both complete quality-gate
blocks pass.

This report emits no `## Findings` rows, so it carries no `## Expected effects` section — per
`references/review-lifecycle.md`, the obligation binds a report to the rows it emits.

## Recommendation

✅ **Implementation complete** — cumulative closure covers IMPL-01, IMPL-02, and IMPL-03; no target
IV is open, and all global checks are green. The next independent lifecycle step is a fresh
`/redo-code-review`; after that result is handled, close the working session with `/session-wrap-up`.

## Handoff

- Source: `docs/impl-guides/operator-findings-20260819-2233-naming-adoption-impl-guide-20260819-2235.md`, `docs/impl-guides/operator-findings-20260819-2233-naming-adoption-impl-guide-20260819-2235-impl-report-20260820-1114.md`, Previous verification-chain head `none`
- Scope: `docs/impl-guides/operator-findings-20260819-2233-naming-adoption-impl-guide-20260819-2235.md#IMPL-01`, `docs/impl-guides/operator-findings-20260819-2233-naming-adoption-impl-guide-20260819-2235.md#IMPL-02`, `docs/impl-guides/operator-findings-20260819-2233-naming-adoption-impl-guide-20260819-2235.md#IMPL-03`
- State: `verified`
- Evidence: `f28404277d43b485932e7ef9f934cf215cfe1269`; independent full gates at verification commit `05b2c6a404a427ef72b51c3d08ca79cc763babbc` — Python 1209 / 1209, Node 357 (353 pass / 0 fail / 4 skipped), six managed mutation matches, coverage/guard/budget/format/lint/type/shell gates all green
- Next: `/redo-code-review` in a fresh session, then `/session-wrap-up`
