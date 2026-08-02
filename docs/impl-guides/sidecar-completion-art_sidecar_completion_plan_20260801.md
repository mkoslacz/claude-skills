# Implementation Guide — Sidecar completion

- **Source:** `docs/impl-guides/self-movement-verify-art_lineage_self_movement_verify_20260801.md`
- **Generated:** 2026-08-01
- **Severity filter:** low — all 13 actionable findings plus the source report's `persists` observation for the existing continuity case are included
- **Toolkit version:** 4.1.0

## Lineage

- **Project:** `project_claude_skills` / `github.com/mkoslacz/claude-skills`; initiative N/A
- **Planning run / guide artifact:** `run_sidecar_completion_plan_20260801` / `art_sidecar_completion_plan_20260801`
- **Based on:** source artifact `art_lineage_self_movement_verify_20260801` at digest `sha256:78f95fec10579adc3b763d5c765cefcf3a96da7fe82ad2aa9640701cba53ee74`, produced by `run_lineage_self_movement_verify_20260801` at the graph-bound semantic ref `repo_claude_skills` / `toolkit` → `git:e68e7c34e457bd9ebd50e607139f9aefea10dd55`, `git-tree:9993a4338a5241748a61aa4a35ca79fe5464268c`, `sha256:b85ac31269d77618870f0f1532857588105b46a54cde9ea7fdd248016a650b4c`; planning frontier `evt_fe4c29dfba5b4dd4a95cf5d2`. The report text names `git:75a74f23562fb9d1d18d84708800c7101c6358d4`; the graph binding is authoritative for this continuation.
- **Document binding:** `evt_sidecar_completion_plan_artifact_20260801` binds `docs/impl-guides/sidecar-completion-art_sidecar_completion_plan_20260801.md` at the exact source revision produced by `evt_sidecar_completion_plan_settlement_20260801`; the immutable finalization receipt carries the result commit and event digest because this document cannot contain its own commit hash.
- **Pipeline settlement:** `evt_sidecar_completion_plan_settlement_20260801`; exact event digest and result ref set are in the atomic finalization receipt.
- **Cases:** `case_56c0f436bccea8738f86844f`, `case_47524970fd9fc79224200658`, `case_bddf05f472afc4a415d56d70`, `case_839ed0d62efb2e9c42929a2c`, `case_85cc7d9761269d97735397e3`, `case_498acc7540a436dcfe7484fd`, `case_6f1e5124c22560aa5f711445`, `case_0243bfd996152029c716e848`, `case_f0a60e3b381c01af80c726c5`, `case_291b88e4d7a0786e89142e32`, `case_2b0f4f0af329f6dc7f71714e`, `case_0421ac18ab12a17de400b1da`, `case_7a4bdc324dbeca8fd6595150`, `case_46af27ef65ad6c5af15469be`.
- **Authority:** this immutable plan is not an attempt, integration, verification, merge, deployment, or live proof. It completes the transport and operating circuit around the verified storage core; it does not authorize a storage-core rewrite or close any case.

## Semantic retrieval

- **Semantic summary:** Complete the verified Git-sidecar lineage design without replacing its healthy content-addressed core: add remote push transport and clone reconstruction, enforce one repository authority plane, make artifact checks revision-truthful, bound read cost, cover recovery and lifecycle commands, and capture the missing record evidence so the third continuity attempt tests the full circuit rather than repeating either prior strategy.
- **Delivery state:** planned — this guide is not implementation, verification, merge, or deployment evidence.
- **Source provenance:** `docs/impl-guides/self-movement-verify-art_lineage_self_movement_verify_20260801.md` at `git:4ca31da7616cd9e2bee06d99f52d4b3bf4539faf`; raw SHA-256 `78f95fec10579adc3b763d5c765cefcf3a96da7fe82ad2aa9640701cba53ee74`.
- **Retrieval terms:** sidecar push transport; fresh-clone reconstruction; single authority plane; revision-resolved document binding; batched git cat-file; cutover seal cache; captured record evidence; continuity circuit completion

## Workstream A — Portable transport and authority plane

**Attempt:** `attempt_sidecar_transport_authority_20260801`
**Hypothesis ID:** `hyp_d5888a9f519025b7` — `sha256:d5888a9f519025b7f0353684f0e520b90a744c2c1d729a6ab0c26d2202bf9531`
**Root cause digest:** `sha256:f3b04af571d33ab34cae109ba0472f2e7815c61918337c63f4b46a9b571b111a`

**Hypothesis:** Completing bidirectional transport and canonical repository-plane discovery around the existing sidecar will make graph authority portable and single-plane without replacing the verified storage core.

**Root cause:** The content-addressed sidecar core is sound, but transport is one-way and repository/worktree discovery still relies on assumptions that permit missing or displaced authority.

### IMPL-1: Add the publishing half of sidecar transport

**Source:** self-movement verification report, finding 1
**Case ID:** `case_56c0f436bccea8738f86844f`
**Source artifact:** `art_lineage_self_movement_verify_20260801` at `git:4ca31da7616cd9e2bee06d99f52d4b3bf4539faf`
**Severity/Priority:** critical
**Workstream:** A — Portable transport and authority plane
**Model:** opus

#### Context

The authoritative namespace exists only in the local Git common directory. `sidecar-fetch` cannot reconstruct anything from a remote that has never received the transaction refs, and a fresh clone with the cutover marker is therefore correctly hard-blocked.

#### What to do

1. Add one storage-owned `sidecar-push` operation that publishes only `refs/review-lineage/v4/transactions/*` to an explicitly named remote with create-only immutable semantics.
2. Make the command verify local transactions and the remote result before reporting success; a collision, rejected update, missing remote, or mismatching bytes must be a structured refusal.
3. Define the approved push/fetch contract once in `lineage/storage.py` and route the CLI plus all graph-touching documentation through it.
4. Add an integration fixture that creates a producer repository, publishes its real refs, clones without seeding the clone, fetches the namespace through the public command, and re-derives the same frontier.

#### Scope

- Files: `lineage/storage.py`, `lineage/cli.py`, `references/lineage-v4.md`, storage/CLI integration tests
- New files: none expected
- Dependencies: none

#### Definition of Done

- [ ] `sidecar-push --remote <declared-remote>` publishes every validated local transaction ref and no branch, tag, or unrelated ref.
- [ ] Publishing is create-only and idempotent; a same-name/different-object remote collision is refused without overwriting either side.
- [ ] A public CLI integration test proves producer push → clean clone → `sidecar-fetch` → `sidecar-status`/`lint` with the same graph frontier, without test-side ref seeding.
- [ ] **(record-required)** Paste captured output from the real repository's pre-push remote census, push receipt, post-push census, and a clean-clone reconstruction.
- [ ] Documentation names the exact approved transport in every place that currently refers to an undefined one.
- [ ] Existing tests, Ruff, mypy, configured coverage gates, and lineage lint pass.

#### Edge cases

- Empty namespace, partially published namespace, remote with a conflicting transaction name, retry after a network interruption, remote default branch with no lineage refs, and a local transaction that fails validation.

#### Test scenarios

- **Unit:** refspec construction, immutable collision classification, empty/idempotent publication, and remote verification.
- **Integration:** publish from one repository, reconstruct in a separately cloned repository, then compare transaction digests, events, and frontier.

#### Dependencies

- Blocked by: none
- Blocks: IMPL-2, IMPL-4, IMPL-7, IMPL-14

### IMPL-2: Resolve the storage plane through Git discovery

**Source:** self-movement verification report, finding 2
**Case ID:** `case_47524970fd9fc79224200658`
**Source artifact:** `art_lineage_self_movement_verify_20260801` at `git:4ca31da7616cd9e2bee06d99f52d4b3bf4539faf`
**Severity/Priority:** medium
**Workstream:** A — Portable transport and authority plane
**Model:** opus

#### Context

`Graph._sidecar_is_active` checks `root/.git` directly, while `sidecar-status` correctly discovers the Git common directory. Passing a repository subdirectory can therefore expose the sidecar through one oracle and `GENESIS` through another, allowing a second legacy ledger.

#### What to do

1. Replace filesystem-probe plane selection with the canonical Git-common-directory discovery used by the storage adapter.
2. Give all readers and writers one repository-root/plane resolver; a subdirectory inside an already-cut-over repository must resolve the same sidecar or fail with a single explicit root-scope error.
3. Remove or fence any legacy initialization path that can run after Git discovery proves the repository has active sidecar state.
4. Test the public CLI from the repository root, nested directories, and linked worktrees against one shared transaction set.

#### Scope

- Files: `lineage/model.py`, `lineage/storage.py`, repository discovery tests, sidecar integration tests
- New files: optional shared repository-plane resolver owned by storage
- Dependencies: IMPL-1

#### Definition of Done

- [ ] Root and nested-directory invocations resolve the same storage mode, transaction set, graph heads, and project identity.
- [ ] No writer invoked below the repository root can initialize or append a second `.review-lineage/v4/events` ledger.
- [ ] Non-Git paths and Git repositories without lineage state retain deterministic `unavailable`/`GENESIS` behaviour.
- [ ] A mutation test restoring the `root/.git` existence probe reproduces the second-plane failure.
- [ ] Existing tests and quality gates pass.

#### Edge cases

- Bare repositories, `.git` files in linked worktrees, symlinked invocation paths, a nested independent Git repository, and a monorepo component rooted below the checkout.

#### Test scenarios

- **Unit:** common-directory and repository-root derivation across supported Git layouts.
- **Integration:** run `sidecar-status`, `project-cases`, `lint`, and one refused writer from root and subdirectory; assert one authority plane.

#### Dependencies

- Blocked by: IMPL-1
- Blocks: IMPL-4, IMPL-14

### IMPL-3: Make linked-worktree ownership and displacement explicit

**Source:** self-movement verification report, finding 6
**Case ID:** `case_498acc7540a436dcfe7484fd`
**Source artifact:** `art_lineage_self_movement_verify_20260801` at `git:4ca31da7616cd9e2bee06d99f52d4b3bf4539faf`
**Severity/Priority:** medium
**Workstream:** A — Portable transport and authority plane
**Model:** opus

#### Context

Linked worktrees share the sidecar namespace, contrary to the current prose justification. A worker settlement can advance graph `current_refs` to a commit the primary checkout has not adopted, moving the stale-head boundary instead of eliminating it.

#### What to do

1. Replace the false isolation rationale with the actual shared-common-directory model.
2. Gate pipeline settlement and other sidecar writes on an explicit owner role: either the primary/orchestrator checkout writes, or a worker returns a bounded handoff that the owner validates and publishes.
3. Define the displaced-head result as a first-class refusal/recovery state if any sanctioned non-primary write remains; do not classify it as ordinary success.
4. Update worktree dispatch, settlement integration tests, and recovery guidance together.

#### Scope

- Files: `references/start-impl-dispatch.md`, `lineage/storage.py`, `lineage/settlement.py`, worktree/settlement tests
- New files: none expected
- Dependencies: IMPL-2

#### Definition of Done

- [ ] Worker worktrees cannot silently publish a settlement that leaves the orchestrator checkout behind graph `current_refs`.
- [ ] The chosen owner/handoff boundary is enforced in code and stated identically in dispatch and recovery documentation.
- [ ] A linked-worktree integration test covers authorized publication, unauthorized publication, and the displaced-head negative control.
- [ ] **(record-required)** Paste captured root/worktree ref sets and graph heads for all three controls.
- [ ] Existing tests and quality gates pass.

#### Edge cases

- Main checkout detached, multiple linked worktrees, worktree pruned after commit, orchestrator branch moved concurrently, and a worker that can read but not publish sidecar refs.

#### Test scenarios

- **Unit:** checkout-role classification and refusal mapping.
- **Integration:** worker commit and handoff to owner, plus direct worker publication refusal and concurrent owner movement.

#### Dependencies

- Blocked by: IMPL-2
- Blocks: IMPL-14

### IMPL-4: Use create-only fetch semantics for immutable transactions

**Source:** self-movement verification report, finding 9
**Case ID:** `case_f0a60e3b381c01af80c726c5`
**Source artifact:** `art_lineage_self_movement_verify_20260801` at `git:4ca31da7616cd9e2bee06d99f52d4b3bf4539faf`
**Severity/Priority:** low
**Workstream:** A — Portable transport and authority plane
**Model:** sonnet

#### Context

The forced fetch refspec allows a remote to replace a valid local binding before the subsequent read detects corruption. Content-addressed immutable refs require create-only convergence in both transport directions.

#### What to do

1. Remove the forced-update marker from the fetch refspec.
2. Map a local/remote name collision to a stable refusal that preserves the existing local object.
3. Share immutable-ref collision semantics with IMPL-1 so push and fetch cannot drift.

#### Scope

- Files: `lineage/storage.py`, fetch/push transport tests, transport contract prose
- New files: none
- Dependencies: IMPL-1

#### Definition of Done

- [ ] Fetch never overwrites an existing transaction ref.
- [ ] Same-name/same-object retries succeed idempotently; same-name/different-object retries fail and preserve local bytes.
- [ ] Tests inspect the local ref after refusal and prove it still names the original object.
- [ ] Existing tests and quality gates pass.

#### Edge cases

- Remote advertises a dangling object, partial fetch, same transaction reachable under another ref, and interrupted retry.

#### Test scenarios

- **Unit:** refspec and collision classification.
- **Integration:** conflicting remote/local immutable ref with byte-preservation assertion.

#### Dependencies

- Blocked by: IMPL-1
- Blocks: IMPL-14

## Workstream B — Runtime, recovery, and lifecycle coverage

**Attempt:** `attempt_sidecar_runtime_recovery_20260801`
**Hypothesis ID:** `hyp_081545449409802f` — `sha256:081545449409802fe34faef38a32993bc8fc0ee101d5602f292cc8bb3b8f32c7`
**Root cause digest:** `sha256:bcff3868e45a53eb77ace5715643fed6d16033388100eedce9c28a1416931aff`

**Hypothesis:** Batching immutable-object reads, caching the validated cutover seal per process, and exercising the real lifecycle commands will bound sidecar cost and make recovery behaviour observable.

**Root cause:** The sidecar runtime repeats Git and legacy-seal work per event while its cleanup, bootstrap recovery, CLI surface, and refusal inventory lack behavioural coverage.

### IMPL-5: Batch sidecar reads and cache the validated seal

**Source:** self-movement verification report, finding 5
**Case ID:** `case_85cc7d9761269d97735397e3`
**Source artifact:** `art_lineage_self_movement_verify_20260801` at `git:4ca31da7616cd9e2bee06d99f52d4b3bf4539faf`
**Severity/Priority:** medium
**Workstream:** B — Runtime, recovery, and lifecycle coverage
**Model:** opus

#### Context

One read launches roughly four Git processes per event and repeats the sealed 71-event legacy verification twice. The measured 3.74-second/434-process path grows linearly while live policy prose still cites the pre-cutover 173 ms baseline.

#### What to do

1. Read transaction/event objects through one bounded `git cat-file --batch` process per graph load, preserving exact-byte and digest checks.
2. Cache the validated cutover marker/imported legacy set only within the current process and invalidate it on every input that can change the proof; do not persist a bypass token.
3. Instrument tests to count Git child processes and compare results before and after batching.
4. Replace the stale performance rationale with measurements from the new path and a documented growth bound.

#### Scope

- Files: `lineage/storage.py`, `lineage/linter.py` only at its storage-call seam, performance/integration tests, relevant policy docstrings
- New files: optional batch-reader helper within the storage layer
- Dependencies: Workstream A complete

#### Definition of Done

- [ ] A 1000-event fixture uses a bounded number of Git children per graph load rather than one group per event.
- [ ] Batched reads preserve byte ordering, duplicate detection, missing-object refusals, transaction digests, and graph projection output.
- [ ] The legacy seal is verified once per process/input state and cannot be skipped after a marker or legacy-byte change.
- [ ] **(record-required)** Paste before/after wall-clock, child-process count, event count, and environment for 111-event and 1000-event fixtures.
- [ ] The policy docstring cites the new measurement and states its assumptions.
- [ ] Existing tests and quality gates pass.

#### Edge cases

- Missing object mid-batch, malformed object header, duplicate event path, process termination, marker change within one process, and concurrent new transaction publication.

#### Test scenarios

- **Unit:** batch protocol parser, cache key/invalidation, and error mapping.
- **Integration:** compare full projection and lint receipts between the existing fixture bytes and the batched reader under success and corruption.

#### Dependencies

- Blocked by: Workstream A
- Blocks: IMPL-6, IMPL-8, IMPL-9, IMPL-14

### IMPL-6: Cover the cutover seal as a first-class invariant

**Source:** self-movement verification report, finding 7
**Case ID:** `case_6f1e5124c22560aa5f711445`
**Source artifact:** `art_lineage_self_movement_verify_20260801` at `git:4ca31da7616cd9e2bee06d99f52d4b3bf4539faf`
**Severity/Priority:** low
**Workstream:** B — Runtime, recovery, and lifecycle coverage
**Model:** sonnet

#### Context

The cutover seal intentionally freezes the legacy event directory byte-for-byte, yet its central mismatch refusal is untested and the recovery consequence is not stated clearly.

#### What to do

1. Add behavioural tests for deletion, addition, byte mutation, rename, and stray non-event JSON under the sealed legacy directory.
2. Assert the exact `SIDECAR_CUTOVER_LEGACY_MISMATCH` boundary and prove no fallback or append occurs.
3. Document the byte-freeze rule and its operator-confirmed recovery route in the recovery companion.

#### Scope

- Files: sidecar storage tests, `references/lineage-v4-recovery.md`
- New files: none
- Dependencies: IMPL-5

#### Definition of Done

- [ ] Every mutation class returns the seal mismatch and leaves transaction refs unchanged.
- [ ] A byte-identical checkout remains readable after ordinary Git operations.
- [ ] Recovery documentation distinguishes a sealed-history mismatch from an orphan sidecar ref and from unreadable storage.
- [ ] Existing tests and quality gates pass.

#### Edge cases

- Filesystem metadata-only changes, line-ending conversion, ignored files, and a JSON file that is not a valid event.

#### Test scenarios

- **Unit:** seal-manifest comparison matrix.
- **Integration:** mutate a cut-over fixture, run every read surface, and verify identical refusal/no mutation.

#### Dependencies

- Blocked by: IMPL-5
- Blocks: IMPL-9, IMPL-14

### IMPL-7: Give `gc` bounded sidecar lifecycle ownership

**Source:** self-movement verification report, finding 8
**Case ID:** `case_0243bfd996152029c716e848`
**Source artifact:** `art_lineage_self_movement_verify_20260801` at `git:4ca31da7616cd9e2bee06d99f52d4b3bf4539faf`
**Severity/Priority:** low
**Workstream:** B — Runtime, recovery, and lifecycle coverage
**Model:** opus

#### Context

`gc` handles only caller staging. It cannot inventory orphaned/bad transaction refs and never ages settlement intents or receipts, leaving permanent poison and unbounded host-local metadata with no supported diagnosis.

#### What to do

1. Extend `gc` to inventory sidecar transaction refs and settlement intents/receipts without deleting graph authority by default.
2. Classify reachable, orphaned, unreadable, conflicting, stale-intent, and retained-receipt states in a deterministic report.
3. Put any bad-ref removal or receipt pruning behind an explicit operator-confirmed request naming exact immutable targets; never accept a namespace-wide wildcard.
4. Keep the default command read-only for transaction refs and safe/idempotent for expired host-local settlement metadata.

#### Scope

- Files: `lineage/cli.py`, `lineage/storage.py`, `lineage/settlement.py`, GC/recovery tests and documentation
- New files: optional lifecycle inventory helper
- Dependencies: Workstream A complete

#### Definition of Done

- [ ] Default `gc` reports exact sidecar/settlement counts and reasons without deleting a transaction ref.
- [ ] Stale intent/receipt cleanup has a documented retention rule, exact target list, and idempotent result.
- [ ] A bad immutable ref has a supported, operator-confirmed removal route that validates name, object, graph impact, and remote state first.
- [ ] **(orchestrator-only)** The orchestrator validates the inventory against the live repository sidecar and confirms no authoritative ref was removed.
- [ ] Existing tests and quality gates pass.

#### Edge cases

- Pending finalization after source commit, intent without receipt, receipt still needed for idempotent retry, remote-only ref, and a transaction containing one valid plus one invalid event.

#### Test scenarios

- **Unit:** lifecycle classification and retention-boundary matrix.
- **Integration:** fixture with live/orphan/bad refs and settlement metadata; dry run then exact approved cleanup.

#### Dependencies

- Blocked by: Workstream A
- Blocks: IMPL-9, IMPL-14

### IMPL-8: Test positive bootstrap-journal recovery on a Git root

**Source:** self-movement verification report, finding 10
**Case ID:** `case_291b88e4d7a0786e89142e32`
**Source artifact:** `art_lineage_self_movement_verify_20260801` at `git:4ca31da7616cd9e2bee06d99f52d4b3bf4539faf`
**Severity/Priority:** low
**Workstream:** B — Runtime, recovery, and lifecycle coverage
**Model:** sonnet

#### Context

The recovery test writes `{}` and only proves that parsing is reached. It does not show that a real journaled genesis replays successfully through the sanctioned legacy/bootstrap path on a Git-backed repository.

#### What to do

1. Build a valid interrupted genesis journal through the production writer up to the crash boundary.
2. Resume it on a real Git root and assert exact event bytes, one legal project genesis, current refs, journal cleanup, and idempotent second recovery.
3. Keep the verification-batch journal fatal on the same root to prove the two recovery classes remain distinct.

#### Scope

- Files: `tests/test_lineage_v4_sidecar_storage.py`, recovery fixtures, minimal recovery code only if the real path fails
- New files: none expected
- Dependencies: IMPL-5

#### Definition of Done

- [ ] The test replays a production-shaped journal, not a hand-written `{}` placeholder.
- [ ] Recovered graph bytes and projection equal the uninterrupted control.
- [ ] A second recovery appends nothing and returns the documented completed state.
- [ ] Verification-batch journal behaviour remains fail-closed and separately asserted.
- [ ] Existing tests and quality gates pass.

#### Edge cases

- Crash before first event, after partial journal fsync, after transaction publication, and after cleanup but before caller receipt.

#### Test scenarios

- **Unit:** journal validation and idempotent recovery state transitions.
- **Integration:** interrupted root ingest in a temporary Git repository followed by public `recover`, `lint`, and `project-cases`.

#### Dependencies

- Blocked by: IMPL-5
- Blocks: IMPL-9, IMPL-14

### IMPL-9: Raise sidecar behavioural coverage to its blast radius

**Source:** self-movement verification report, finding 11
**Case ID:** `case_2b0f4f0af329f6dc7f71714e`
**Source artifact:** `art_lineage_self_movement_verify_20260801` at `git:4ca31da7616cd9e2bee06d99f52d4b3bf4539faf`
**Severity/Priority:** low
**Workstream:** B — Runtime, recovery, and lifecycle coverage
**Model:** opus

#### Context

Six public subcommands have no behavioural CLI tests, the live cutover marker writer is duplicated in tests, 37 of 43 `SIDECAR_*` refusals are unasserted, and mutation coverage does not guard the new modules.

#### What to do

1. Add CLI-level behavioural tests for every sidecar/finalization subcommand through the real parser and production writer.
2. Delete the duplicated marker builder and expose one narrow production helper that both the CLI and fixtures invoke.
3. Derive an inventory of the three-part `SIDECAR_*` refusal shape — producer, CLI mapping, assertion — and require every code to have all applicable parts.
4. Add mutation probes at the storage, settlement, and CLI boundaries, prioritizing create-only publication, seal verification, CAS, direct-child settlement, and recovery.

#### Scope

- Files: `tests/` sidecar/CLI/recovery suites, `lineage/cli.py`, production marker owner, mutation configuration
- New files: optional derived refusal-inventory test
- Dependencies: IMPL-5, IMPL-6, IMPL-7, IMPL-8

#### Definition of Done

- [ ] Every public sidecar/finalization command has success, refusal, exit-code, stdout-schema, and no-mutation assertions.
- [ ] No test re-implements cutover-marker bytes.
- [ ] The derived inventory accounts for all current `SIDECAR_*` codes and fails when a producer, mapping, or assertion is removed.
- [ ] Mutation probes kill deletions of the central transport, seal, CAS, settlement, and recovery guards.
- [ ] **(record-required)** Paste the generated command/error/mutation inventory with totals and explicit zero-gap counts.
- [ ] Existing tests, Ruff, mypy, configured coverage gates, and lineage lint pass.

#### Edge cases

- Error codes intentionally internal to storage, aliases that share an exit code, idempotent success, and commands unavailable before cutover.

#### Test scenarios

- **Unit:** derived inventory completeness and mutation controls.
- **Integration:** invoke all public commands against real temporary Git repositories in legacy, cut-over, incomplete, and corrupted states.

#### Dependencies

- Blocked by: IMPL-5, IMPL-6, IMPL-7, IMPL-8
- Blocks: IMPL-14

## Workstream C — Artifact truth and append-only correction

**Attempt:** `attempt_artifact_binding_truth_20260801`
**Hypothesis ID:** `hyp_d07e6a0af4661f6a` — `sha256:d07e6a0af4661f6ae8dc95e0b2c5173bd2b72c8c8da16c8a6a01812ec4044ac9`
**Root cause digest:** `sha256:3e89e643b4ee7f15b4d1c5bb8a6645535759c6470557a98efb58cb0c25de567f`

**Hypothesis:** Resolving document bytes at their bound revision and recording append-only binding corrections will make artifact-integrity claims truthful without rewriting immutable history.

**Root cause:** Artifact integrity currently trusts working-tree paths while legacy registrations carry invalid document revisions, and the contract lacks a governed correction record.

### IMPL-10: Resolve artifact integrity at `document_ref_set`

**Source:** self-movement verification report, finding 3
**Case ID:** `case_bddf05f472afc4a415d56d70`
**Source artifact:** `art_lineage_self_movement_verify_20260801` at `git:4ca31da7616cd9e2bee06d99f52d4b3bf4539faf`
**Severity/Priority:** medium
**Workstream:** C — Artifact truth and append-only correction
**Model:** opus

#### Context

The contract promises revision-resolved document verification, but `lint` hashes the working-tree path and ignores the locator revision. A later checkout can therefore make an invalid historic binding appear verified.

#### What to do

1. Resolve repository document locators against the artifact's exact `document_ref_set` and read raw bytes from that Git revision.
2. Distinguish missing-at-bound-revision, digest mismatch, unavailable repository, and valid bytes in the integrity census.
3. Preserve legacy artifact behaviour only where the historical schema genuinely lacks `document_ref_set`; do not guess from `HEAD`.
4. Reuse the canonical locator/repository binding code rather than adding linter-only parsing.

#### Scope

- Files: `lineage/linter.py`, `lineage/locator.py`, linter/locator tests, `references/lineage-v4.md`
- New files: none expected
- Dependencies: none

#### Definition of Done

- [ ] Post-cutover artifacts are verified from committed bytes at their exact locator revision.
- [ ] Working-tree mutation cannot turn a bad historic binding into `verified` or a valid binding into `mutated`.
- [ ] The integrity census and warnings distinguish unavailable, missing-at-revision, digest mismatch, and verified states.
- [ ] A mutation test replacing the revision read with the working-tree path fails.
- [ ] Existing tests and quality gates pass.

#### Edge cases

- Document deleted later, path renamed later, artifact from another repository, legacy record without `document_ref_set`, and locator revision not locally available.

#### Test scenarios

- **Unit:** locator/ref-set/repository binding and status classification.
- **Integration:** register bytes at one commit, mutate/delete them later, and prove lint still evaluates the bound revision.

#### Dependencies

- Blocked by: none
- Blocks: IMPL-11, IMPL-14

### IMPL-11: Correct the eight invalid bindings without rewriting history

**Source:** self-movement verification report, finding 4
**Case ID:** `case_839ed0d62efb2e9c42929a2c`
**Source artifact:** `art_lineage_self_movement_verify_20260801` at `git:4ca31da7616cd9e2bee06d99f52d4b3bf4539faf`
**Severity/Priority:** medium
**Workstream:** C — Artifact truth and append-only correction
**Model:** opus

#### Context

Eight pre-finalizer registrations point to revisions where their documents do not exist. Editing those events is forbidden, while leaving them silently `verified` makes artifact provenance untrustworthy.

#### What to do

1. Add one append-only artifact-binding correction relation that names the original artifact, its invalid locator/ref set, the proven replacement document revision, raw content digest, reason, and correcting source evidence.
2. Require the correction writer to verify replacement bytes from Git, preserve the original event unchanged, and reject corrections that alter semantic `ref_set`, run identity, artifact type, or content digest.
3. Make projection/lint expose both original and effective document binding, with a visible corrected-history census rather than erasing the defect.
4. Inventory the eight affected artifacts, publish one dated correction batch through the dedicated writer, and pin the exact set in a regression test.

#### Scope

- Files: lineage schema/projection/model writer boundary, `lineage/linter.py`, locator/digest helpers, correction tests and artifact contract documentation
- New files: optional dedicated correction writer module if provenance checks do not fit an existing owner
- Dependencies: IMPL-10

#### Definition of Done

- [ ] All eight invalid bindings are named explicitly and corrected through append-only events; no original event byte changes.
- [ ] Each replacement locator resolves to the exact original content digest at a committed revision.
- [ ] Correction cannot change semantic source, artifact/run identity, type, or bytes.
- [ ] Lint reports the original invalid binding and the validated effective correction without claiming uncorrected history was valid.
- [ ] **(record-required)** Paste the eight-row before/after binding matrix with original ref, failure, correction event, effective ref, and verified digest.
- [ ] Tests refuse missing bytes, digest changes, cross-repository locators, duplicate/conflicting corrections, and correction cycles.
- [ ] Existing tests and quality gates pass.

#### Edge cases

- More than one candidate commit contains identical bytes, an artifact intentionally unavailable, later supersession, correction target later garbage-collected locally, and a legacy artifact without a portable locator.

#### Test scenarios

- **Unit:** correction-event validation and projection rules.
- **Integration:** replay the real eight-artifact shape, apply the correction batch, lint from another checkout, and compare effective bindings.

#### Dependencies

- Blocked by: IMPL-10
- Blocks: IMPL-14

### IMPL-12: Finish the `pipeline_settlement` contract record

**Source:** self-movement verification report, finding 12
**Case ID:** `case_0421ac18ab12a17de400b1da`
**Source artifact:** `art_lineage_self_movement_verify_20260801` at `git:4ca31da7616cd9e2bee06d99f52d4b3bf4539faf`
**Severity/Priority:** low
**Workstream:** C — Artifact truth and append-only correction
**Model:** sonnet

#### Context

`pipeline_settlement` is live in `CARRY_FORWARD_OPERATIONS`, but the constant lacks its rationale, the named operation inventory omits it, no test pins its carry semantics, and pipeline notes omit the design decision.

#### What to do

1. Add the local rationale beside `CARRY_FORWARD_OPERATIONS`, explicitly separating settlement from repair/integration evidence.
2. Add `pipeline_settlement` to the canonical named-operation inventory and update derived enumeration tests.
3. Pin carry-forward behaviour across settlement edges and document the decision in `docs/pipeline-notes.md`.

#### Scope

- Files: `lineage/schema.py`, `references/lineage-v4-artifacts.md`, `docs/pipeline-notes.md`, schema/routing/enumeration tests
- New files: none
- Dependencies: none

#### Definition of Done

- [ ] The constant, named-operation inventory, artifact contract, and pipeline notes state one consistent rationale.
- [ ] A test proves settlement carries semantic source reachability but carries no attempt, case, evidence, repair, or release claim.
- [ ] Removing `pipeline_settlement` from the carry set or named inventory fails the suite.
- [ ] Existing tests and quality gates pass.

#### Edge cases

- Multiple consecutive document settlements, settlement after revert/rollback/override, and a source artifact several settlement edges behind current refs.

#### Test scenarios

- **Unit:** named-operation and carry-set membership.
- **Integration:** plan from a source carried through consecutive settlement edges while refusing a non-carrying edge.

#### Dependencies

- Blocked by: none
- Blocks: IMPL-14

## Workstream D — Captured record evidence

**Attempt:** `attempt_sidecar_evidence_capture_20260801`
**Hypothesis ID:** `hyp_a6950caaa544cbc3` — `sha256:a6950caaa544cbc3fd4408ad312568c09c702780435a8ab97fec7eb2d466c032`
**Root cause digest:** `sha256:ef6c45b03e70f83cb1ca9b6e16aba0a6ecfd2fa69e784c8cad4dd001880a9c23`

**Hypothesis:** Re-running every record-required control through the compiled evidence gate will bind sidecar claims to captured output instead of transcribed conclusions.

**Root cause:** The prior out-of-band round bypassed the record validator, so true conclusions were registered without the output required to prove them.

### IMPL-13: Reproduce and capture the two missing records

**Source:** self-movement verification report, finding 13
**Case ID:** `case_7a4bdc324dbeca8fd6595150`
**Source artifact:** `art_lineage_self_movement_verify_20260801` at `git:4ca31da7616cd9e2bee06d99f52d4b3bf4539faf`
**Severity/Priority:** low
**Workstream:** D — Captured record evidence
**Model:** sonnet

#### Context

The implementation report and evidence supplement contain fenced conclusions for the two original record-required controls, not captured command output. The current start-impl gate already knows how to reject that shape; this retry must use it instead of adding another mechanism.

#### What to do

1. Compile this guide through the normal start-impl evidence-key path and assign stable records to the two-session no-self-movement reproduction and the adversarial external-movement control.
2. Re-run both controls against the implementation produced by this guide and paste raw, bounded stdout/stderr plus exact ref sets into the registered implementation report.
3. Make the merge/finalization gate reject either checked record if the captured output is missing, transcribed, orphaned, or attached to the wrong card.

#### Scope

- Files: implementation evidence records and final report; existing compiler/validator only if it fails to enforce its documented contract
- New files: none expected
- Dependencies: none for compilation; final capture depends on Workstreams A–C

#### Definition of Done

- [ ] The implementation report carries one non-empty fenced record per required control under the compiler-issued evidence keys.
- [ ] Captured output includes exact source/graph heads, command status, and the absence or presence of the refresh boundary being tested.
- [ ] The positive control proves consecutive document-producing sessions complete with no `manual_hotfix` and no refresh question.
- [ ] The negative control proves unrelated movement still produces the documented dirty/stale recovery boundary.
- [ ] **(record-required)** Paste the validator receipt mapping each required evidence key to its captured block in the final report.
- [ ] Existing record-evidence tests and quality gates pass.

#### Edge cases

- ANSI output, multiline JSON, a command that exits nonzero by design, repeated control after prior refs exist, and evidence captured from a fixture rather than the named live scenario.

#### Test scenarios

- **Unit:** existing evidence validator rejects missing/transcribed/wrong-key blocks.
- **Integration:** run both controls end to end and preserve their exact output through report finalization.

#### Dependencies

- Blocked by: none for compilation; Workstreams A, B, C for final capture
- Blocks: IMPL-14

## Workstream E — Continuity-circuit completion

**Attempt:** `attempt_sidecar_circuit_completion_20260801`
**Hypothesis ID:** `hyp_07c1d8df777458f4` — `sha256:07c1d8df777458f4dd552c0862da1a11a79140be475c35bd96f66f359ffdf893`
**Root cause digest:** `sha256:16b79de91d5cdcb16642e8c10088a2b8d06564b14800f18c4c81bc1c2d0eb7b4`

**Hypothesis:** Completing the verified sidecar core with portable transport, a single repository authority plane, revision-truthful artifact checks, and captured end-to-end controls will close the continuity circuit without redesigning storage.

**Root cause:** The storage core passed cryptographic and CAS checks, but its transport, authority-oracle, document-truth, and proof circuit remain incomplete, so the original self-movement case persists at system boundaries.

### IMPL-14: Complete the third continuity attempt without rewriting the core

**Source:** self-movement verification report, case outcome `persists`
**Case ID:** `case_46af27ef65ad6c5af15469be`
**Source artifact:** `art_lineage_self_movement_verify_20260801` at `git:4ca31da7616cd9e2bee06d99f52d4b3bf4539faf`
**Severity/Priority:** critical systemic retry
**Workstream:** E — Continuity-circuit completion
**Model:** opus

#### Context

This is the third attempt for the original self-movement case. The first moved persistence into a Git sidecar and added same-invocation settlement; the second repaired bootstrap recovery. Both were implemented and independently verified as failed because the end-to-end circuit still lacks portable transport, a single plane oracle, truthful historic document checks, and captured acceptance evidence. Repeating either prior hypothesis is forbidden.

#### What to do

1. Treat Workstreams A–D as completion of the boundary around the healthy content-addressed/CAS core; do not replace the transaction model, cutover, or settlement design unless a new failing control proves that core itself is defective.
2. Run one acceptance matrix spanning local append, owner-worktree settlement, remote publication, clean-clone reconstruction, nested-root resolution, revision-bound lint, corrected historic receipts, and the unrelated-movement negative control.
3. Record the third attempt with the exact hypothesis/root-cause digests above, integrate only the completed circuit, and leave closure to a fresh `/impl-verify` session.
4. In the implementation report, distinguish storage-core proof from transport/authority/evidence proof and state push, merge, release, and deployment boundaries separately.

#### Scope

- Files: no independent source ownership; integration and proof across Workstreams A–D, implementation report, graph attempt/integration records
- New files: none beyond artifacts required by the completed workstreams
- Dependencies: IMPL-1 through IMPL-13

#### Definition of Done

- [ ] The new attempt uses `hyp_07c1d8df777458f4` and does not repeat either prior hypothesis or root-cause digest.
- [ ] Every acceptance-matrix row names exact input/output refs, command result, and responsible workstream.
- [ ] Fresh-clone reconstruction reaches the producer frontier solely through the approved transport; nested-root and worktree controls resolve one authority plane.
- [ ] Revision-bound lint exposes corrected and uncorrected historical bindings truthfully.
- [ ] The two record-required continuity controls contain captured output accepted by the evidence gate.
- [ ] **(orchestrator-confirms)** The orchestrator runs full tests, Ruff, mypy, configured coverage gates, installer checks, sidecar remote/clone controls, and lineage lint against the integrated result.
- [ ] The implementation report and graph remain `implemented/unverified`; no case is closed and no deployment or live claim is emitted.

#### Edge cases

- Remote unavailable after local integration, partial namespace publication, another writer advances the frontier, old invalid bindings cannot be recovered, a worker produces a commit the owner cannot reach, and the negative control leaves the checkout intentionally stale.

#### Test scenarios

- **Unit:** no new unit surface beyond the owning workstreams.
- **Integration:** the complete acceptance matrix on temporary producer/remote/clone repositories plus the real repository remote census.
- **Verification handoff:** fresh session receives exact guide, attempt, implementation artifact, integrated ref set, cases, and captured records; it does not infer closure from this run.

#### Dependencies

- Blocked by: IMPL-1 through IMPL-13
- Blocks: nothing

## New Patterns This Guide Introduces

| Pattern | Created by | Location | Used by |
|---------|------------|----------|---------|
| Bidirectional immutable sidecar transport | IMPL-1, IMPL-4 | `lineage/storage.py` and public CLI | every producing and consuming checkout |
| Canonical repository authority-plane resolver | IMPL-2, IMPL-3 | storage/model/worktree boundary | all sidecar readers, writers, and settlements |
| Batched immutable-object reader with process-local seal proof | IMPL-5 | sidecar storage adapter | lint, projection, ingress, finalization, and census reads |
| Append-only artifact-binding correction | IMPL-11 | lineage schema/projection/linter boundary | historical receipt repair and future integrity checks |
| Circuit-level continuity acceptance matrix | IMPL-14 | implementation report evidence | independent verification of the third attempt |

**Note:** implement and integrate the creating cards before any dependent card uses these patterns.

## Execution plan

### Round 1 (parallel foundations)

- **Agent 1 — Workstream A: Portable transport and authority plane** — IMPL-1 to IMPL-4 — files: sidecar transport, repository discovery, worktree settlement, transport tests/docs — complexity: XL — model: opus
- **Agent 2 — Workstream C: Artifact truth and append-only correction** — IMPL-10 to IMPL-12 — files: linter/locator, artifact correction projection, schema/contracts/tests — complexity: XL — model: opus
- **Agent 3 — Workstream D: Captured record evidence** — IMPL-13 compilation and evidence-key setup only — files: evidence record plan; no source ownership unless the existing validator refuses — complexity: S — model: sonnet

### Round 2 (after Workstream A)

- **Agent 4 — Workstream B: Runtime, recovery, and lifecycle coverage** — IMPL-5 to IMPL-9 — requires: Workstream A — files: sidecar batch reader, GC/recovery/CLI tests and docs — complexity: XL — model: opus

### Round 3 (sequential evidence capture)

- **Agent 3 — Workstream D completion** — run the two controls against integrated Workstreams A–C and attach the exact records — requires: Workstreams A, B, C — complexity: M — model: sonnet

### Round 4 (sequential circuit integration)

- **Agent 5 — Workstream E: Continuity-circuit completion** — IMPL-14 — requires: IMPL-1 through IMPL-13 — complexity: L — model: opus

### Round 5 (sequential quality and handoff)

- Reconcile shared files, run the complete acceptance matrix and quality gates, publish only the implementation report/attempt/integration state, then hand the exact third attempt to a fresh `/impl-verify` session. Do not close any case.

| Round | Agents | Cards | Complexity | Model | Dependencies |
|-------|--------|-------|------------|-------|--------------|
| 1 | 3 parallel | 8 plus evidence setup | XL | opus, sonnet | none |
| 2 | 1 | 5 | XL | opus | Workstream A |
| 3 | 1 | IMPL-13 evidence capture | M | sonnet | Workstreams A–C |
| 4 | 1 | 1 | L | opus | IMPL-1–IMPL-13 |
| 5 | 1 sequential | integration + handoff | L | opus | Rounds 1–4 |
