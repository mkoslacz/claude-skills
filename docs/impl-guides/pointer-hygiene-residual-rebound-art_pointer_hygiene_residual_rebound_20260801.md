# Implementation Guide — Pointer-hygiene residuals

- **Source:** `docs/impl-guides/pointer-hygiene-verify-art_pointer_hygiene_verify_20260801.md`
- **Generated:** 2026-08-01
- **Severity filter:** low — all actionable findings included
- **Toolkit version:** 4.1.0

## Lineage
- **Project:** `project_claude_skills` / `github.com/mkoslacz/claude-skills`; initiative N/A
- **Planning run / guide artifact:** `run_pointer_hygiene_residual_plan_20260801` / `art_pointer_hygiene_residual_plan_20260801`
- **Based on:** source artifact `art_pointer_hygiene_verify_20260801` at digest `sha256:209efae78524ffd269d72dc6290bc55f4d55bd2279efb58edd41b840e5eb0267`, produced by `run_pointer_hygiene_verify_20260801` at `repo_claude_skills` / `toolkit` → `git:f18a518362c033784c27f9b64274773225ea0734`, `git-tree:53cacf8b174633ce697ef43cdffbb2775088c35f`, `sha256:3a8fbe4035b52fcad7830bdfc6844a482f11b79ee15ff86afc0dc60d7b444e8b`; planning frontier `evt_pointer_hygiene_verify_commit_move_20260801`.
- **Cases:** `case_e8f390421d7c5e05c1e54646`, `case_69c773cd8bb6d6351d2fdbd5`, `case_ee05551e943e0c1d95e12270`, `case_49b303d82ab115f867de2cef`, `case_dcd7761e7a74e007475096ad`, `case_ef4193019fec2961d832741a`, `case_96ddedb7d42498a68e4e1ce2`, `case_d0f939e8037fe7bf240b1a6a`, `case_6466eac23827538e56bdf9dd`, `case_b682a5627519ddbfea070492`, `case_9792b010749ff86e26ed3ca7`, `case_6a0ad2525160fab2550c0bdb`, `case_d5194825ca1446d3eea8d4b6`, `case_4b3f286b56b7e8bacf040b6a`.
- **Authority:** this immutable plan is not an attempt, integration, verification, merge, deployment, or live proof.

## Semantic retrieval
- **Semantic summary:** Repair the fourteen residual pointer-hygiene defects independently observed after the lean cutover: typed Git failures, complete environment isolation, explicit ingress keys, closed terminal identities, mechanically bound record evidence, diff-derived reporting, and repository-wide prose/citation guards; the source verification closed the original fifteen cases but opened these follow-up obligations.
- **Delivery state:** planned — this guide is not implementation, verification, merge, or deployment evidence.
- **Source provenance:** `docs/impl-guides/pointer-hygiene-verify-art_pointer_hygiene_verify_20260801.md` at `git:f18a518362c033784c27f9b64274773225ea0734`.
- **Retrieval terms:** pointer-hygiene residuals; typed GitHeadError; ingress omitted versus empty; terminal skill identity; record-required evidence; diff-derived report attribution; heading citation integrity; deleted-symbol live surfaces

## Workstream A — Git source identity and status routing

**Attempt:** `attempt_ph_residual_git_20260801`
**Hypothesis ID:** `hyp_a319d7505a5bc2c3` — `sha256:a319d7505a5bc2c3a3a36a362cc28052743669c55e5fbde80f783f0b213aa8c4`
**Root cause digest:** `sha256:fa043297c716218559741b1dff4084f395d85f1598285cdbe24c6fd93495125d`

**Hypothesis:** Typed Git head failures and complete repository isolation will keep source identity failures on their intended status and repository boundary.

**Root cause:** Git source identity still encodes status in reason strings, duplicates repository checks at two seams, and strips only the environment variables named by the previous card.

### IMPL-4: Route Git failures by typed status

**Source:** pointer-hygiene verification report, finding 4
**Case ID:** `case_49b303d82ab115f867de2cef`
**Source artifact:** `art_pointer_hygiene_verify_20260801` at `git:f18a518362c033784c27f9b64274773225ea0734`
**Severity/Priority:** medium
**Workstream:** A — Git source identity and status routing
**Model:** opus

#### Context
`lineage/cli.py` classifies `GitHeadError` with a substring search for `DIRTY`, while `_git` now includes bounded external stderr in the reason. A host diagnostic can therefore change the protocol status.

#### What to do
1. Give `GitHeadError` a canonical status or failure-kind field at every construction site in `lineage/git_head.py`.
2. Route `derive_git_source_ref_set` and every sibling catcher on that field; keep the human-readable reason independent from control flow.
3. Add positive and adversarial tests, including stderr containing `DIRTY` for a non-stale failure.

#### Scope
- Files: `lineage/git_head.py`, `lineage/cli.py`, Git-head test modules
- New files: none expected
- Dependencies: none

#### Definition of Done
- [ ] Every `GitHeadError` construction selects a canonical status from the existing CLI status vocabulary.
- [ ] No status decision inspects exception-message substrings.
- [ ] A host failure whose diagnostic contains `DIRTY` remains `unavailable`; a genuinely dirty tree remains `stale`.
- [ ] Tests cover every raise site or derive the complete raise-site inventory with a non-vacuity check.
- [ ] Existing tests, Ruff, mypy, and the configured coverage gate pass.

#### Edge cases
- Git timeout, missing executable, non-UTF-8 stderr, a dirty worktree, and a failed `rev-parse` must retain distinct reasons without changing their status class accidentally.

#### Test scenarios
- **Unit:** construct every typed failure and assert its status/reason pair.
- **Integration:** invoke the CLI through a patched Git subprocess whose stderr contains misleading status words.

#### Dependencies
- Blocked by: none
- Blocks: IMPL-2, IMPL-5, IMPL-1, IMPL-6, IMPL-10, IMPL-13, IMPL-14

### IMPL-8: Make ref-set component validation reachable and singular

**Source:** pointer-hygiene verification report, finding 8
**Case ID:** `case_d0f939e8037fe7bf240b1a6a`
**Source artifact:** `art_pointer_hygiene_verify_20260801` at `git:f18a518362c033784c27f9b64274773225ea0734`
**Severity/Priority:** low
**Workstream:** A — Git source identity and status routing
**Model:** opus

#### Context
`require_ref_set_matches_git` claims per-component comparison but ignores `component`, while ingress performs the same repository mismatch check earlier, making the function's new branch unreachable in production.

#### What to do
1. Choose one production seam for repository/component identity validation and remove the duplicate check from the other.
2. Thread `component` through the surviving boundary and compare the exact `(repo_id, component)` pair.
3. Align the docstring and tests with the actual ownership of the refusal.

#### Scope
- Files: `lineage/git_head.py`, `lineage/ingress.py`, affected ingress/Git-head tests
- New files: none
- Dependencies: none

#### Definition of Done
- [ ] Repository and component mismatches are enforced once on the live ingress path.
- [ ] Both same-SHA/foreign-repository and same-repository/foreign-component cases are refused.
- [ ] A positive control proves a matching pair reaches source-head comparison.
- [ ] The public docstring describes only behavior the production call path executes.
- [ ] Existing tests, Ruff, mypy, and the configured coverage gate pass.

#### Edge cases
- Monorepo components with the same commit and tree must remain distinct identities.

#### Test scenarios
- **Unit:** direct matcher tests for repository and component mismatches.
- **Integration:** ingest a report with a valid Git head but the wrong component.

#### Dependencies
- Blocked by: none
- Blocks: nothing

### IMPL-11: Strip the complete repository-selecting Git environment

**Source:** pointer-hygiene verification report, finding 11
**Case ID:** `case_9792b010749ff86e26ed3ca7`
**Source artifact:** `art_pointer_hygiene_verify_20260801` at `git:f18a518362c033784c27f9b64274773225ea0734`
**Severity/Priority:** low
**Workstream:** A — Git source identity and status routing
**Model:** opus

#### Context
The isolation helper strips four variables but leaves namespace, object-directory, ceiling-directory, and command-line config vectors that can still redirect repository or ref resolution.

#### What to do
1. Expand the isolation policy to cover fixed identity-bearing keys and dynamic `GIT_CONFIG_KEY_*` / `GIT_CONFIG_VALUE_*` families.
2. Keep unrelated host functionality such as `PATH`, locale, and user configuration unless it can select a different repository identity.
3. Derive a table-driven test inventory with positive controls for retained variables.

#### Scope
- Files: `lineage/git_head.py`, Git-head hardening tests
- New files: none
- Dependencies: none

#### Definition of Done
- [ ] `GIT_NAMESPACE`, `GIT_CONFIG_COUNT`, matching config key/value families, `GIT_OBJECT_DIRECTORY`, `GIT_ALTERNATE_OBJECT_DIRECTORIES`, and `GIT_CEILING_DIRECTORIES` cannot affect source identity.
- [ ] Dynamic config families are removed without relying on a fixed maximum index.
- [ ] `HOME`, `PATH`, and unrelated variables survive the isolation helper.
- [ ] **(record-required)** Paste a table showing each injected vector, its attempted redirect, and the unchanged resolved repository/head.
- [ ] Existing tests, Ruff, mypy, and the configured coverage gate pass.

#### Edge cases
- Sparse dynamic config indices, an invalid `GIT_CONFIG_COUNT`, alternate object databases, and namespaces that hide the default branch.

#### Test scenarios
- **Unit:** environment filtering for fixed and prefixed keys.
- **Integration:** resolve the source head with each foreign identity vector injected.

#### Dependencies
- Blocked by: none
- Blocks: nothing

## Workstream B — Terminal continuation identity

**Attempt:** `attempt_ph_residual_terminal_20260801`
**Hypothesis ID:** `hyp_b15c87ff0d5c1ada` — `sha256:b15c87ff0d5c1ada9e0f80ad15c64d043b16b20d0c840225a59412c0dbb7ca6f`
**Root cause digest:** `sha256:7a95ede7a697dfe66766160ecf52def08e7793440638a5fbb19fdc75caaa9901`

**Hypothesis:** Separating literal skill identity from dynamic reference validation and pinning the discovered skill set will accept valid invocation keys without weakening selector checks.

**Root cause:** The terminal validator applies one token filter to identifiers and selectors while its coverage test proves only that discovery returned something.

### IMPL-3: Exempt invocation keys from reference-token filtering

**Source:** pointer-hygiene verification report, finding 3
**Case ID:** `case_ee05551e943e0c1d95e12270`
**Source artifact:** `art_pointer_hygiene_verify_20260801` at `git:f18a518362c033784c27f9b64274773225ea0734`
**Severity/Priority:** medium
**Workstream:** B — Terminal continuation identity
**Model:** opus

#### Context
`invocation_key` is an identifier, not a reference selector, but the validator rejects the natural `latest-changes-review-*` key.

#### What to do
1. Separate identifier validation from dynamic-reference validation instead of adding another field-specific exception with ambiguous semantics.
2. Preserve size, character, and injection boundaries for invocation keys.
3. Add a positive test using the natural latest-changes-review prefix and negative tests on actual reference fields.

#### Scope
- Files: `brain-memory/tools/terminal_continuation.py`, terminal continuation tests
- New files: none
- Dependencies: none

#### Definition of Done
- [ ] `latest-changes-review-<date>-<slug>` is accepted as an invocation key.
- [ ] `latest`, `HEAD`, branches, and path-only identities remain refused in reference-selecting fields.
- [ ] Identifier validation still rejects shell-shaped or out-of-contract values for independent reasons.
- [ ] Existing terminal continuation tests pass.

#### Edge cases
- The tokens `latest` and `HEAD` embedded in a longer opaque identifier versus supplied as a reference value.

#### Test scenarios
- **Unit:** invocation validation matrix for identity and selector fields.
- **Integration:** prepare and persist a continuation for `latest-changes-review` with its natural key.

#### Dependencies
- Blocked by: none
- Blocks: nothing

### IMPL-9: Validate skill identity against the discovered closed set

**Source:** pointer-hygiene verification report, finding 9
**Case ID:** `case_6466eac23827538e56bdf9dd`
**Source artifact:** `art_pointer_hygiene_verify_20260801` at `git:f18a518362c033784c27f9b64274773225ea0734`
**Severity/Priority:** low
**Workstream:** B — Terminal continuation identity
**Model:** sonnet

#### Context
The current total exemption accepts arbitrary literals such as `latest` or `HEAD` as skill names, and the discovery test passes when it finds any non-empty subset.

#### What to do
1. Validate `invocation.skill` against the same filesystem-derived skill inventory the adoption tests use.
2. Assert the exact derived count or exact set, not mere non-emptiness.
3. Keep the inventory derivation centralized so adding or removing a skill changes one source of truth.

#### Scope
- Files: terminal continuation validator and adoption tests
- New files: optional shared skill-discovery helper if no suitable owner exists
- Dependencies: none

#### Definition of Done
- [ ] Every discovered skill name is accepted and every non-discovered literal is refused.
- [ ] The test fails on an empty, partial, or unexpectedly expanded discovery set.
- [ ] Adding a new `*/SKILL.md` fixture demonstrates automatic admission through discovery rather than a hand-maintained list.
- [ ] Existing terminal continuation tests pass.

#### Edge cases
- Symlinked skill directories, non-skill directories, and names containing the word `latest` legitimately.

#### Test scenarios
- **Unit:** discovered-name allowlist and unknown-name refusal.
- **Integration:** end-to-end continuation preparation for every discovered skill.

#### Dependencies
- Blocked by: none
- Blocks: nothing

## Workstream C — Ingress request contract

**Attempt:** `attempt_ph_residual_ingress_20260801`
**Hypothesis ID:** `hyp_e2a0ed8919e60350` — `sha256:e2a0ed8919e603507fcc43e67d54469960f62a6155773a0e92b2e0a0e66f433e`
**Root cause digest:** `sha256:3595a9c06ee2ecf7b49eddd87010ba0d7f1b85b255c24f7e797aabd1042f8f8f`

**Hypothesis:** Making omission checks explicit at every ingress boundary and documenting the same required-key sets will preserve the omitted-versus-empty contract for all callers.

**Root cause:** Request defaults and recipe prose evolved separately, leaving one silent findings route and three undocumented mandatory keys.

### IMPL-2: Publish complete ingress required-key contracts

**Source:** pointer-hygiene verification report, finding 2
**Case ID:** `case_69c773cd8bb6d6351d2fdbd5`
**Source artifact:** `art_pointer_hygiene_verify_20260801` at `git:f18a518362c033784c27f9b64274773225ea0734`
**Severity/Priority:** medium
**Workstream:** C — Ingress request contract
**Model:** sonnet

#### Context
`source_available` is mandatory in three live request handlers, but the producer recipes do not say so; a caller following the docs receives exit 12.

#### What to do
1. Update `review-ingress`, `lineage-v4-ingress`, and `impl-guide-proposal` with the complete required-key set for their exact request shape.
2. State omitted-versus-explicit-empty semantics beside each list.
3. Pin the recipe lists to the handler inventory so prose and code cannot drift independently.

#### Scope
- Files: `references/review-ingress.md`, `references/lineage-v4-ingress.md`, `references/impl-guide-proposal.md`, contract tests
- New files: none expected
- Dependencies: IMPL-4

#### Definition of Done
- [ ] Every recipe names `source_available` and every other decision-bearing required key for its command.
- [ ] Explicit empty collections retain their documented meaning; omission is refused.
- [ ] A derived contract test compares documented required keys with the CLI guard inventory.
- [ ] Existing documentation contract tests pass.

#### Edge cases
- Proposal `items`, review `findings`, and merged-review source/presentation lists use distinct names and empty semantics.

#### Test scenarios
- **Unit:** parse each documented request-key block and compare it with the handler guard set.
- **Integration:** execute the recipe-minimal request for each ingress command.

#### Dependencies
- Blocked by: IMPL-4
- Blocks: IMPL-1, IMPL-6, IMPL-13

### IMPL-5: Require findings on the explicit-list route

**Source:** pointer-hygiene verification report, finding 5
**Case ID:** `case_dcd7761e7a74e007475096ad`
**Source artifact:** `art_pointer_hygiene_verify_20260801` at `git:f18a518362c033784c27f9b64274773225ea0734`
**Severity/Priority:** medium
**Workstream:** C — Ingress request contract
**Model:** sonnet

#### Context
`run_ingest_findings` without `--artifact-file` defaults omitted `findings` to `[]` and reports success. The existing intentional-default rationale is valid only for the artifact-file route.

#### What to do
1. Require `findings` before reading the default whenever `--artifact-file` is absent.
2. Preserve the mutually exclusive artifact-file route, where findings are derived and the key must be absent.
3. Narrow the inventory whitelist to that exact conditional route and test both branches through `cli_main`.

#### Scope
- Files: `lineage/cli.py`, `tests/test_lineage_v4_cli_flags.py`, findings-ingress tests
- New files: none
- Dependencies: IMPL-4

#### Definition of Done
- [ ] Omitted `findings` without `--artifact-file` returns `MISSING_REF:findings`, exit 12, and appends nothing.
- [ ] Explicit `findings: []` retains its current idempotent semantics.
- [ ] The artifact-file route continues to reject a simultaneous findings list and derives rows from finalized bytes.
- [ ] The default-site inventory has no unconditional whitelist for `run_ingest_findings/findings`.
- [ ] Existing tests, Ruff, mypy, and the configured coverage gate pass.

#### Edge cases
- Empty tables, already-admitted rows, invalid producer values, and both-input conflicts.

#### Test scenarios
- **Unit:** conditional inventory classification.
- **Integration:** all omitted/empty/derived combinations through the public CLI.

#### Dependencies
- Blocked by: IMPL-4
- Blocks: nothing

## Workstream D — Implementation evidence and attribution

**Attempt:** `attempt_ph_residual_evidence_20260801`
**Hypothesis ID:** `hyp_6c06c8140f0d0a8e` — `sha256:6c06c8140f0d0a8ea879e2d8a84b5ef063af916bc4ad8b5bc7e3699ceab6c67c`
**Root cause digest:** `sha256:de18ff7f634fedec8f1af80d0d1d2bd0e07764082e2bcea130c27bfe73d41955`

**Hypothesis:** Binding report claims to machine-derived diffs and fenced record evidence will stop implementation reports from passing unverifiable or misattributed completion claims.

**Root cause:** The execution gate checks record-required items conceptually but does not bind each checked item to captured output, and report attribution can still be assembled from card scope.

### IMPL-7: Mechanically bind record-required items to pasted evidence

**Source:** pointer-hygiene verification report, finding 7
**Case ID:** `case_96ddedb7d42498a68e4e1ce2`
**Source artifact:** `art_pointer_hygiene_verify_20260801` at `git:f18a518362c033784c27f9b64274773225ea0734`
**Severity/Priority:** low
**Workstream:** D — Implementation evidence and attribution
**Model:** opus

#### Context
Eight record-required conclusions were true but no record reached the registered implementation report; both agent and merge checks accepted bare checked boxes.

#### What to do
1. Give each record-required DoD item a stable report-local evidence key carried from guide compilation into the workstream report and final report.
2. Make agent completion and the merge gate reject a checked item unless the corresponding fenced output is present and non-empty.
3. Preserve negative results as valid evidence and distinguish them from missing records.

#### Scope
- Files: `start-impl/SKILL.md`, execution/dispatch/finalization references, compiler/report validation tools and tests
- New files: only if a shared evidence validator has no current owner
- Dependencies: none

#### Definition of Done
- [ ] Every record-required guide item maps to exactly one evidence record in the registered implementation report.
- [ ] A checked item with a conclusion but no fenced output is refused at both worker completion and merge finalization.
- [ ] Empty, duplicate, orphaned, and wrong-card evidence keys are refused.
- [ ] A recorded negative scan is accepted and survives into the final artifact unchanged.
- [ ] Mutation tests prove removal of either validation gate fails the suite.
- [ ] Existing tests and quality gates pass.

#### Edge cases
- Multiline output, Markdown fences inside captured text, multiple records on one card, and orchestrator-owned items that are not record-required.

#### Test scenarios
- **Unit:** evidence-key and fenced-block validator matrix.
- **Integration:** compile a guide with a record-required item, reject the bare conclusion, then accept and preserve its actual output.

#### Dependencies
- Blocked by: none
- Blocks: IMPL-1, IMPL-6, IMPL-13, IMPL-14

### IMPL-12: Derive report file attribution from attempt diffs

**Source:** pointer-hygiene verification report, finding 12
**Case ID:** `case_6a0ad2525160fab2550c0bdb`
**Source artifact:** `art_pointer_hygiene_verify_20260801` at `git:f18a518362c033784c27f9b64274773225ea0734`
**Severity/Priority:** low
**Workstream:** D — Implementation evidence and attribution
**Model:** opus

#### Context
Five result rows were populated from card scope rather than the actual attempt diffs, and a narrative overstated the guard's scan surface.

#### What to do
1. Generate each result row's files from the attempt base/result refs and reconcile them against card ownership.
2. Emit unclaimed changed files explicitly using the existing round-level slot.
3. Validate narrative scope claims against machine-readable guard inventories where a claim names a complete surface.

#### Scope
- Files: implementation finalization/report tooling, `references/start-impl-finalization.md`, relevant tests
- New files: optional report-derivation helper
- Dependencies: none

#### Definition of Done
- [ ] Per-attempt file lists come from committed `git diff`, excluding only the documented graph-bookkeeping path.
- [ ] Files touched solely by another card never appear under the wrong card.
- [ ] Changed files claimed by no card remain visible in the report.
- [ ] A test reproduces the five-card misattribution shape and proves the corrected output.
- [ ] **(record-required)** Paste the derived per-attempt file matrix and its reconciliation against report rows.
- [ ] Existing tests and quality gates pass.

#### Edge cases
- Shared files, cross-file orchestrator edits, multi-round attempts, renames, deletions, and cherry-picked commits.

#### Test scenarios
- **Unit:** diff-to-card attribution and unclaimed-file reconciliation.
- **Integration:** build a synthetic multi-attempt report from real Git refs.

#### Dependencies
- Blocked by: none
- Blocks: IMPL-14

## Workstream E — Live prose and citation integrity

**Attempt:** `attempt_ph_residual_prose_20260801`
**Hypothesis ID:** `hyp_8a2e6e2d766e9fa7` — `sha256:8a2e6e2d766e9fa7e4b884a42936d68d516d2dc99efcf076dab7e547dce2c81a`
**Root cause digest:** `sha256:89f4178ec6c3b9f8569f65bc5f126d14985b61cd07b6eee81a2caa1b3248e3cb`

**Hypothesis:** A repository-wide live-prose inventory plus level-aware heading resolution will remove the remaining lean-cutover residue and prevent the same documentation classes from regrowing.

**Root cause:** The previous cleanup fixed enumerated sites, but its scan surface excluded skill files, CLAUDE.md, generated remnants, and most heading citations.

### IMPL-1: Replace the deleted merge command and widen the residue surface

**Source:** pointer-hygiene verification report, finding 1
**Case ID:** `case_e8f390421d7c5e05c1e54646`
**Source artifact:** `art_pointer_hygiene_verify_20260801` at `git:f18a518362c033784c27f9b64274773225ea0734`
**Severity/Priority:** medium
**Workstream:** E — Live prose and citation integrity
**Model:** opus

#### Context
`merge-reviews/SKILL.md` still invokes the deleted `verify-artifact` command, and the classifier already knows the token but does not scan top-level skill files or CLAUDE.md.

#### What to do
1. Rewrite merge finalization around the live `register-artifact` plus `lint` sequence.
2. Extend the classified live-prose surface to `*/SKILL.md` and `CLAUDE.md`, preserving the sealed archive/history exclusions.
3. Add anti-vacuity and per-surface mutation controls.

#### Scope
- Files: `merge-reviews/SKILL.md`, residue classifier tests, affected contract references
- New files: optional dedicated live-prose guard module/test
- Dependencies: IMPL-2, IMPL-7

#### Definition of Done
- [ ] The merge procedure contains only live CLI commands in their valid order.
- [ ] Every discovered skill file and CLAUDE.md participates in the deleted-symbol classification.
- [ ] The guard distinguishes executable/dead identifiers from legitimate ordinary prose.
- [ ] Mutation examples prove every included surface and every deleted-command pattern is enforced.
- [ ] Existing tests and quality gates pass.

#### Edge cases
- Historical changelog text, sealed events, code fences that intentionally document refusals, and ordinary uses of words such as “resolve”.

#### Test scenarios
- **Unit:** live-surface discovery and classified-token matrix.
- **Integration:** inject `verify-artifact` into a temporary skill and prove the guard fails.

#### Dependencies
- Blocked by: IMPL-2, IMPL-7
- Blocks: IMPL-13

### IMPL-6: Enforce level-aware Markdown heading citations

**Source:** pointer-hygiene verification report, finding 6
**Case ID:** `case_ef4193019fec2961d832741a`
**Source artifact:** `art_pointer_hygiene_verify_20260801` at `git:f18a518362c033784c27f9b64274773225ea0734`
**Severity/Priority:** low
**Workstream:** E — Live prose and citation integrity
**Model:** opus

#### Context
At least fifteen live citations name the wrong heading level or a truncated heading, and point fixes have no class-level guard.

#### What to do
1. Sweep backticked heading citations in `references/*.md` and `*/SKILL.md` against live headings, preserving exact level and text.
2. Add one parser-based integrity test that resolves file plus heading rather than using line numbers or substring coincidence.
3. Define explicit syntax for citations that intentionally name a section in another file.

#### Scope
- Files: affected skills/references and a Markdown citation integrity test
- New files: optional test helper for heading extraction
- Dependencies: IMPL-2, IMPL-7

#### Definition of Done
- [ ] All fifteen named citations resolve to one exact live heading with the correct level.
- [ ] The test scans all current skills and references and fails on wrong level, truncation, missing file, and ambiguity.
- [ ] False-positive controls cover code examples and non-citation backticks.
- [ ] A mutation test changes one heading level and demonstrates failure.
- [ ] Existing tests and quality gates pass.

#### Edge cases
- Duplicate heading text in one file, wrapped citations, inline links, and headings containing punctuation or code spans.

#### Test scenarios
- **Unit:** citation parser fixtures for valid and invalid shapes.
- **Integration:** repository-wide citation scan.

#### Dependencies
- Blocked by: IMPL-2, IMPL-7
- Blocks: nothing

### IMPL-10: Remove the deleted dispatch bytecode remnant

**Source:** pointer-hygiene verification report, finding 10
**Case ID:** `case_b682a5627519ddbfea070492`
**Source artifact:** `art_pointer_hygiene_verify_20260801` at `git:f18a518362c033784c27f9b64274773225ea0734`
**Severity/Priority:** low
**Workstream:** E — Live prose and citation integrity
**Model:** sonnet

#### Context
The ignored `start-impl/tools/__pycache__/attempt_dispatch.cpython-312.pyc` is the last on-disk executable remnant of the deleted dispatcher.

#### What to do
1. Remove the exact bytecode file.
2. Confirm no source, bytecode, or runnable entry point for `attempt_dispatch` remains outside sealed history.
3. Ensure normal test execution cannot recreate bytecode for a nonexistent module.

#### Scope
- Files: the exact ignored bytecode path and residue guard coverage
- New files: none
- Dependencies: IMPL-7

#### Definition of Done
- [ ] The exact bytecode file is absent.
- [ ] **(record-required)** Paste the classified filesystem scan proving no executable remnant remains outside excluded history.
- [ ] The regular test suite does not recreate the file.

#### Edge cases
- Other Python versions and cache tags under the same directory.

#### Test scenarios
- **Unit:** N/A for deleting ignored generated data.
- **Integration:** run the suite with redirected caches, then repeat the executable-remnant scan.

#### Dependencies
- Blocked by: IMPL-7
- Blocks: nothing

### IMPL-13: Remove the remaining deleted-symbol prose survivors

**Source:** pointer-hygiene verification report, finding 13
**Case ID:** `case_d5194825ca1446d3eea8d4b6`
**Source artifact:** `art_pointer_hygiene_verify_20260801` at `git:f18a518362c033784c27f9b64274773225ea0734`
**Severity/Priority:** low
**Workstream:** E — Live prose and citation integrity
**Model:** opus

#### Context
`open-threads/SKILL.md` still narrates the deleted resolve flow and CLAUDE.md still presents `create_snapshot` as a live premise; both sit outside the old guard surface.

#### What to do
1. Rewrite both sentences against the lean Git-bound and current CLI contracts.
2. Let IMPL-1's widened classifier own regression prevention instead of adding point assertions.
3. Scan the newly included surfaces for all other patterns in the same classifier before closing.

#### Scope
- Files: `open-threads/SKILL.md`, `CLAUDE.md`, residue guard tests
- New files: none
- Dependencies: IMPL-1, IMPL-2, IMPL-7

#### Definition of Done
- [ ] Both named survivors are removed or rewritten without a deleted command/symbol claim.
- [ ] **(record-required)** Paste the complete classified scan for every newly included live surface, including explicit zero counts.
- [ ] No point-specific allowlist hides either path.
- [ ] Existing tests and quality gates pass.

#### Edge cases
- Historical narrative that must remain available but belongs in excluded release history rather than live instructions.

#### Test scenarios
- **Unit:** mutation examples for both exact survivor classes.
- **Integration:** full live-prose scan after all workstream edits.

#### Dependencies
- Blocked by: IMPL-1, IMPL-2, IMPL-7
- Blocks: nothing

### IMPL-14: Restore the relocated gotcha exemplars

**Source:** pointer-hygiene verification report, finding 14
**Case ID:** `case_4b3f286b56b7e8bacf040b6a`
**Source artifact:** `art_pointer_hygiene_verify_20260801` at `git:f18a518362c033784c27f9b64274773225ea0734`
**Severity/Priority:** low
**Workstream:** E — Live prose and citation integrity
**Model:** sonnet

#### Context
The pipeline-notes curation preserved the rules but dropped three concrete test pointers that make the rules reproducible.

#### What to do
1. Restore the `test_lineage_v4_artifact_names.py` exemplar, the `test_lineage_lean_invariants.py` containment-direction exemplar, and the four fail-open scalar sites count in their relocated entries.
2. Use symbols or stable test names instead of volatile line numbers.
3. Add or extend a curation contract test so future moves preserve both rule and exemplar.

#### Scope
- Files: `docs/pipeline-notes.md`, curation/enumeration tests
- New files: none
- Dependencies: IMPL-7, IMPL-12

#### Definition of Done
- [ ] All three exemplars are restored at the canonical relocated entries.
- [ ] Every pointer resolves to a live file and stable test/symbol.
- [ ] The guard fails if a rule survives but its concrete exemplar is removed.
- [ ] Existing tests and quality gates pass.

#### Edge cases
- Renamed tests and examples intentionally superseded by stronger coverage.

#### Test scenarios
- **Unit:** curation block contains rule plus resolvable exemplar.
- **Integration:** repository documentation link/pointer check.

#### Dependencies
- Blocked by: IMPL-7, IMPL-12
- Blocks: nothing

## New Patterns This Guide Introduces

| Pattern | Created by | Location | Used by |
|---------|------------|----------|---------|
| Typed Git-head failure status | IMPL-4 | `lineage/git_head.py` | every CLI/ingress Git failure router |
| Closed discovered skill identity set | IMPL-9 | terminal continuation validation | continuation preparation and adoption tests |
| Record-evidence key binding | IMPL-7 | start-impl compiler/report contract | worker completion, merge gate, final report |
| Level-aware heading citation integrity | IMPL-6 | repository documentation tests | `references/*.md`, `*/SKILL.md` |
| Derived ingress key contract | IMPL-2 | ingress documentation contract tests | review, proposal, findings, and merge recipes |

## Planning-run observations

| Type | Severity | Location | Problem | Recommendation |
|------|----------|----------|---------|----------------|
| Workaround | informational | guide source partition | The operator-selected self-movement defect is already `case_46af27ef65ad6c5af15469be`, but its authoritative observation belongs to `art_lean_defect_repair_20260731` at a different ref set. The one-source guide invariant correctly refuses placing it in this artifact. | Keep that case in the separate `art_lineage_self_movement_plan_20260801` guide; do not duplicate or paraphrase it into a new case. |

## Execution plan

### Round 1 (parallel)
- **Agent 1 — Workstream A: Git source identity and status routing** — IMPL-4, IMPL-8, IMPL-11 — files: `lineage/git_head.py`, `lineage/ingress.py`, `lineage/cli.py`, Git-head tests — complexity: L — model: opus
- **Agent 2 — Workstream B: Terminal continuation identity** — IMPL-3, IMPL-9 — files: `brain-memory/tools/terminal_continuation.py`, terminal tests — complexity: M — model: opus
- **Agent 3 — Workstream D: Implementation evidence and attribution** — IMPL-7, IMPL-12 — files: start-impl execution/finalization surfaces and tests — complexity: L — model: opus

### Round 2 (after Workstream A)
- **Agent 4 — Workstream C: Ingress request contract** — IMPL-2, IMPL-5 — requires: Workstream A — files: `lineage/cli.py`, ingress recipes and tests — complexity: M — model: opus

### Round 3 (after Workstreams A, C, and D)
- **Agent 5 — Workstream E: Live prose and citation integrity** — IMPL-1, IMPL-6, IMPL-10, IMPL-13, IMPL-14 — requires: Workstreams A, C, D — files: live skills/references, CLAUDE.md, pipeline notes, residue/citation tests — complexity: L — model: opus

### Round 4 (sequential) — Integration
- Reconcile shared documentation/test surfaces, run the full offline suite, Ruff format/check, mypy, branch coverage and lineage lint, and verify every record-required output is present in the implementation report.

| Round | Agents | Cards | Complexity | Model | Dependencies |
|-------|--------|-------|------------|-------|--------------|
| 1 | 3 parallel | 7 | L | opus | none |
| 2 | 1 | 2 | M | opus | Workstream A |
| 3 | 1 | 5 | L | opus | Workstreams A, C, D |
| 4 | 1 sequential | integration | M | opus | Rounds 1–3 |

