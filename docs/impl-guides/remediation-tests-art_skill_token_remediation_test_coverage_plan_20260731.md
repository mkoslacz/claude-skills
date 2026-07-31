# Implementation Guide — Local remediation regression tests

- **Source:** `docs/impl-guides/token-remediation-art_skill_token_remediation_verify_20260730.md`
- **Generated:** 2026-07-31
- **Severity filter:** low
- **Toolkit version:** 1.30.0

## Lineage

- **Project:** `project_claude_skills` / `github.com/mkoslacz/claude-skills`; initiative N/A.
- **Planning run / guide artifact:** `run_skill_token_remediation_test_coverage_plan_20260731` / `art_skill_token_remediation_test_coverage_plan_20260731`.
- **Based on:** source artifact `art_skill_token_remediation_verify_20260730` at `sha256:0ea2703b61e323e86acf4bdf11099897f570886537001c77dc847d7cbd4b0555`, ref `repo_claude_skills` / `toolkit` → `sha256:6cb1af3a332e0f0df7481c7e1c3501c6284596c40139d570ce95aa1c804a53f7`; graph frontier `evt_36f0a4ddf77ee84237b7b58b`.
- **Cases:** `case_0b2978fe2f357ee691a32bd9`, `case_99adb6520fdb45cc131b6abe` — each card below names exactly one test-coverage finding emitted by the independent remediation verification.
- **Authority:** this immutable plan is not an attempt, integration, verification, merge, deployment, or live proof.

## Semantic retrieval

- **Semantic summary:** Add the two missing local regression seams that prove descriptor-anchored compact publication and the Node coverage receipt’s negative and real-command behavior, so the already-correct remediation can be verified without changing its runtime contract.
- **Delivery state:** planned — this guide is not implementation, verification, merge, or deployment evidence.
- **Source provenance:** `docs/impl-guides/token-remediation-art_skill_token_remediation_verify_20260730.md` at the registered local snapshot `sha256:6cb1…53f7`.
- **Retrieval terms:** descriptor chain, compact publication, filesystem regression seam, Node coverage receipt, evidence persistence failure, local command integration.

## Scope and safety boundary

This round is test-only unless a minimal test seam is required to make an existing failure deterministic. It must preserve the current descriptor-safe publisher, coverage wrapper, package command names, evidence format, coverage floors, graph state, and all local-only boundaries. No card may claim a deployment, network audit, client rendering, or user-display result.

## Workstream A — Descriptor-operation regression proof

**Attempt:** `attempt_skill_token_remediation_test_descriptor_20260731`
**Hypothesis ID:** `hyp_65df81eff0511a87` — `sha256:65df81eff0511a874a3305a67d2786ef57bb75629ba77f659628cab067d90a2a`
**Root cause digest:** `sha256:57b8f48090e1050887bb697d2ed8642ed49f724a399ff4a72ad27a896f148560`
**Hypothesis:** A focused operation-recording test that wraps filesystem entry points without changing their semantics will prevent a future compact publisher from falling back to pathname-based post-acceptance operations.
**Root cause:** The existing parent-swap regression only records os.link, so the durable test proof omits mkdir, open, lstat, unlink, and fsync even though production code is descriptor-relative.

### IMPL-1: Prove every post-acceptance compact-output operation stays descriptor-relative

**Case ID:** `case_0b2978fe2f357ee691a32bd9`
**Source artifact:** `art_skill_token_remediation_verify_20260730` at `sha256:0ea2703b61e323e86acf4bdf11099897f570886537001c77dc847d7cbd4b0555`
**Severity/Priority:** medium
**Workstream:** A — Descriptor-operation regression proof
**Model:** opus

#### Context

The runtime implementation retains a no-follow directory descriptor chain, but its adversarial test observes only link-time behavior. A small behavior-preserving tracer must make a regression to `AT_FDCWD` or a fresh pathname traversal visible in an automated test.

#### What to do

1. Add one focused test beside the existing compact-output parent-swap test using a nested fresh external target, so the real path needs directory creation, temporary-file publication, final linking, and cleanup.
2. Arm recording only after `open_project_cases_compact_output` has returned its accepted descriptor context. Record and delegate `open`, `mkdir`, `lstat`, `stat`, `unlink`, `fsync`, and `link` without changing their semantics.
3. Force the final parent-directory `fsync` to fail after the file operation has occurred, exercising cleanup. Assert the structured failure and no final/temporary artifact while retaining the normal failure contract.
4. Assert that all recorded post-acceptance pathname-bearing calls are relative to a retained descriptor; the only initial anchor open may be absolute. Require the final parent descriptor for link, lstat, and cleanup; require safe `follow_symlinks=False` where the production call supplies it.

#### Scope

- Files: `tests/test_lineage_v4_projection.py` only, unless a minimal test seam is indispensable.
- Must not change: `lineage/cli.py` behavior, compact receipt schema, default `project-cases` output, graph writers, or documentation wording.

#### Definition of Done

- [ ] One deterministic nested-target test records every relevant post-acceptance filesystem operation.
- [ ] The test proves `mkdir`, `open`, `lstat`, `unlink`, `fsync`, and `link` are descriptor-relative; no recorded write/traversal falls back to a pathname or `AT_FDCWD`.
- [ ] The forced directory-fsync failure executes the cleanup path, leaves no final or temporary file, and returns the existing structured unavailable result.
- [ ] The existing static-symlink and parent-swap regressions remain intact and focused projection tests pass.

#### Test scenarios

- **Unit:** Record the full normal publication chain after acceptance, including three nested mkdir calls and file/directory fsyncs.
- **Negative:** Force final directory fsync failure to prove cleanup’s `unlink` stays bound to the retained parent descriptor.
- **Regression:** Preserve the prior static-parent-symlink and swap-race tests as complementary evidence.

#### Dependencies

- Blocked by: none.
- Blocks: final verification of the descriptor remediation card.

## Workstream B — Node failure and real-command regression proof

**Attempt:** `attempt_skill_token_remediation_test_node_20260731`
**Hypothesis ID:** `hyp_0d39b827f7fcf687` — `sha256:0d39b827f7fcf68771a3d7e29f0969906bde21aae95b9b5b334a9ba48a16ed28`
**Root cause digest:** `sha256:33dc83c401308c6a318fb961512fdf4bc7152a3821bbe4712dd7cd9609da7f3d`
**Hypothesis:** Deterministic child and filesystem failure seams plus real local wrapper invocations in both evidence modes will lock in the coverage receipt’s failure and retrieval contract.
**Root cause:** The existing Node test suite mocks a successful child only, leaving malformed coverage, evidence persistence failure, and real explicit/default execution unpinned.

### IMPL-2: Pin Node coverage failures and both real evidence modes

**Case ID:** `case_99adb6520fdb45cc131b6abe`
**Source artifact:** `art_skill_token_remediation_verify_20260730` at `sha256:0ea2703b61e323e86acf4bdf11099897f570886537001c77dc847d7cbd4b0555`
**Severity/Priority:** medium
**Workstream:** B — Node failure and real-command regression proof
**Model:** opus

#### Context

The wrapper already saves evidence before declaring success and emits a retrievable receipt. Its focused suite currently proves only mocked success, while malformed coverage, persistence failure, and actual local explicit/default execution rely on manual checks.

#### What to do

1. Add deterministic isolated tests through the existing `runNodeCoverage` injection: a successful child returning malformed coverage text, and a real write followed by a temporarily patched `fs.fsyncSync` failure. Each must assert nonzero failure, the documented error code, no JSON success receipt, and intended retained raw-evidence behavior; restore the filesystem patch in `finally`.
2. Add local integration coverage that invokes the real coverage wrapper through its existing package command once with an explicit external evidence file and once with the default generated evidence path. Parse the last nonempty stdout line as the receipt because npm writes its command banner first.
3. Parse both real receipts, verify their named files exist outside the repository, and independently compare byte count and SHA-256 to the file bytes. Keep test destinations under the test temporary directory and clean only test-owned artifacts.
4. Keep tests hermetic: no network, no audit command, no mutation of package scripts or coverage thresholds. The real-command test must skip when the test process itself carries `--experimental-test-coverage`, preventing recursive coverage invocation. If reliable failure injection needs a narrowly scoped test seam, keep it internal to the wrapper and cover it directly.

#### Scope

- Files: `design-prototype/tools/test/quality/executable-quality.test.js`; add only the smallest helper/test seam required for deterministic failure injection.
- Must not change: npm script names, raw evidence contract, default evidence allocation policy, coverage baseline/ratchet, network policy, or README promises.

#### Definition of Done

- [ ] Focused tests deterministically cover malformed coverage and persistence failure, including failure code and absence of a success receipt.
- [ ] A real local package-command test covers explicit and default evidence modes without mocks.
- [ ] Both real receipts name external byte-exact evidence whose digest and byte count match an independent test-side hash.
- [ ] Existing unsafe-target and nonzero-child tests remain green; the complete Node suite passes.

#### Test scenarios

- **Unit:** Mock only the child/filesystem failure boundary necessary to induce malformed coverage and post-write persistence failure.
- **Negative:** Malformed test count and forced evidence fsync failure must be nonzero and never print a success receipt.
- **Integration:** Execute the local `test:coverage` package command with and without `--evidence-file`, then validate every published locator, digest, and byte count.

#### Dependencies

- Blocked by: none.
- Blocks: final verification of the Node-evidence remediation card.

## Execution plan

### Round 1 (parallel)

- **Agent 1 — Workstream A: Descriptor-operation regression proof** — IMPL-1 — files: `tests/test_lineage_v4_projection.py` — complexity: M — model: opus.
- **Agent 2 — Workstream B: Node failure and real-command regression proof** — IMPL-2 — files: `design-prototype/tools/test/quality/executable-quality.test.js` and a minimal test seam only if required — complexity: M — model: opus.

### Round 2 — Integration and verification

- Merge the non-overlapping tests, take a canonical local snapshot, run focused and full Python and Node gates, verify this guide independently, then re-verify the remediation guide and its two original capability cases on the carried-forward ref set.

## Next step facts and constraints

- Eligible implementation input: this guide’s finalized artifact receipt, the two exact cases above, and the one current graph head recorded at registration.
- Excluded: changing runtime behavior without a necessary deterministic test seam, closing a case without `impl-verify`, deployment/release assertions, and all network/client claims.
- Required completion evidence: targeted workstream tests, affected Python/Node gates, full local Python and Node suites, a new immutable snapshot and integration receipt, followed by independent verification.
