# Implementation Guide — Lossless local output remediation

- **Source:** docs/impl-guides/token-efficiency-art_skill_token_efficiency_verify_20260730.md
- **Generated:** 2026-07-31
- **Severity filter:** all verified gaps
- **Toolkit version:** 1.30.0

## Lineage

- **Project:** project_claude_skills / github.com/mkoslacz/claude-skills.
- **Planning run / guide artifact:** run_skill_token_remediation_plan_20260730 / art_skill_token_remediation_plan_20260730.
- **Based on:** verification artifact art_skill_token_efficiency_verify_20260730 at sha256:a8bb5cf77aa6cfa71ea71de2ebbeb9529500a630265f7c628664a9b4e3d483d3, produced by run_skill_token_efficiency_verify_20260730, at repo_claude_skills / toolkit → sha256:b1a46cbc8719233e765b65266f30941b1aa2b19dd8181e7a8d72a3aa47b29d21.
- **Cases:** case_9d813bdb714db5b314efc5f1 and case_83d4d3ae2bd4565d0de6e1d1 — defect cases related respectively to the original graph-transport and Node-evidence capability cases.
- **Authority:** this guide plans local remediation only. It does not verify, deploy, release, or claim any remote token metric.

## Scope and safety boundary

Both cards preserve lossless local evidence. The graph card must keep default project-cases output byte-compatible and prevent a caller-controlled filesystem race from inserting a projection into the checkout. The Node card must keep successful output compact while making every retained evidence file locatable, including the safe temporary default. Neither card changes graph case state, package command names, coverage floors, network policy, or release state.

## Workstream A — Anchor compact graph publication to safe directory descriptors

**Attempt:** attempt_skill_token_remediation_graph_20260730
**Hypothesis ID:** hyp_4e2593198e1d68e3 — sha256:4e2593198e1d68e3563004619e8fbc9346edf18e799f0de83a09d06200138071
**Root cause digest:** sha256:ff6292c32253dcb7a41cc091688c3adae3dd24817c5465423e93df5b14fd7545

**Hypothesis:** Anchoring every compact-output operation to no-follow directory descriptors prevents a parent-path swap from redirecting publication into the checkout.

**Root cause:** The publisher validates a resolved pathname but later re-traverses parent components by name.

### IMPL-1: Eliminate compact-output parent-directory races

**Source:** docs/impl-guides/token-efficiency-art_skill_token_efficiency_verify_20260730.md#1
**Case ID:** case_9d813bdb714db5b314efc5f1
**Source artifact:** art_skill_token_efficiency_verify_20260730 at sha256:a8bb5cf77aa6cfa71ea71de2ebbeb9529500a630265f7c628664a9b4e3d483d3
**Severity/Priority:** high
**Workstream:** A — Anchor compact graph publication to safe directory descriptors
**Model:** opus

#### Context

The first compact transport protects ordinary invalid, in-root, and existing targets, but it validates a resolved pathname before publishing through re-opened parent names. A concurrent filesystem actor can replace a parent directory with a symlink after preflight and redirect the result into the repository. This is a safety defect in a command that promises not to mutate its checkout.

#### What to do

1. Replace name-based post-validation publication with an absolute, component-by-component, no-follow directory-descriptor traversal. Create missing external parent directories only through that anchored traversal, or fail closed where the platform cannot provide the required primitive.
2. Create, write, fsync, link, unlink, and directory-fsync the temporary and final files only relative to the same verified parent descriptor. Preserve the new-file-only collision policy, canonical bytes, digest receipt, and default-output compatibility.
3. Reject an existing parent symlink, an external parent swapped to a symlink after descriptor acquisition, an in-root destination, a directory target, and a final-target collision without producing a final or temporary file in the checkout.
4. Update the lineage contract only where the strengthened no-follow parent guarantee changes caller expectations.

#### Scope

- Files: lineage/cli.py, tests/test_lineage_v4_projection.py, focused CLI/contract tests, and references/lineage-v4.md if behaviour wording changes.
- Must not change: default project-cases JSON and exit semantics; graph writers, graph state, the compact receipt schema, or the external-only evidence boundary.

#### Definition of Done

- [ ] Every filesystem operation after path acceptance is anchored to verified no-follow directory descriptors; no parent component is re-traversed by name.
- [ ] An existing parent symlink and a deterministic parent-swap race fail closed with no projection or temporary inode inside the checkout.
- [ ] External nested fresh targets still publish byte-identical canonical evidence atomically; collisions and write failures remain non-destructive.
- [ ] Default project-cases output and existing compact receipt fields remain compatible.
- [ ] Focused tests cover normal publication, static parent symlink, in-root target, final collision, and an injected parent-swap race.

#### Test scenarios

- **Unit:** Inject descriptor-level filesystem operations to prove all post-validation writes use the verified parent descriptor.
- **Negative:** Existing parent symlink to root; external parent rename/symlink swap between acquisition and link; in-root path; existing file and directory targets.
- **Regression:** Compare default stdout and compact evidence bytes plus digest and receipt shape on the fixture graph.

#### Dependencies

- Blocked by: none
- Blocks: final verification of the original graph transport card

## Workstream B — Make default Node evidence retrievable

**Attempt:** attempt_skill_token_remediation_quality_20260730
**Hypothesis ID:** hyp_6f8a40805aed069c — sha256:6f8a40805aed069c168c455128883cc36cfdfd3d9f77812d1b1f1354e9e9e9bc
**Root cause digest:** sha256:819e1ff409cbb3439dba2fd164c1a09b012adbb2833d6ed5f6f7d886b18e8765

**Hypothesis:** Making the success receipt name the evidence file preserves bounded output while making the default retained transcript retrievable.

**Root cause:** The success formatter discards the generated evidence file path even though the default path is not known to the caller.

### IMPL-2: Name every retained Node coverage transcript

**Source:** docs/impl-guides/token-efficiency-art_skill_token_efficiency_verify_20260730.md#2
**Case ID:** case_83d4d3ae2bd4565d0de6e1d1
**Source artifact:** art_skill_token_efficiency_verify_20260730 at sha256:a8bb5cf77aa6cfa71ea71de2ebbeb9529500a630265f7c628664a9b4e3d483d3
**Severity/Priority:** medium
**Workstream:** B — Make default Node evidence retrievable
**Model:** opus

#### Context

The wrapper retains raw child bytes and correctly emits digest and size, but its default temporary destination is generated internally and hidden from the caller. The evidence is therefore lossless on disk yet not recoverable from the success receipt.

#### What to do

1. Make the bounded successful Node coverage receipt include the actual external evidence file path together with test count, SHA-256, and byte count for both a caller-selected path and the safe temporary default.
2. Preserve byte-exact external persistence before every pass/fail decision, the existing bounded failure-tail policy, nonzero failures, and the safe new-file/no-in-repository path validation.
3. Add tests that parse the receipt, locate the named file, compare its bytes and digest for both path modes, and prove failure does not emit a false success receipt.
4. Update the tooling README to state the stable retrieval contract without changing package scripts or audit/network policy.

#### Scope

- Files: design-prototype/tools/quality/run-node-coverage.js, design-prototype/tools/test/quality/executable-quality.test.js, and design-prototype/tools/README.md.
- Must not change: package command names, coverage baseline values, raw transcript bytes, Node test selection, npm audit policy, or network behaviour.

#### Definition of Done

- [ ] Successful explicit and default coverage runs print one compact receipt containing a retrievable external evidence path, test count, digest, and byte count.
- [ ] The named file exists outside the repository and is byte-exact with the captured child stdout plus stderr.
- [ ] Failure, malformed coverage, unsafe targets, and persistence errors remain nonzero and cannot print a success receipt.
- [ ] Existing npm run test:coverage works unchanged and still retains local full evidence.
- [ ] Focused Node tests cover receipt parsing and retrieval in both path modes, bounds, digest equality, and failure behaviour.

#### Test scenarios

- **Unit:** Capture deterministic child stdout/stderr and assert exact bytes, receipt fields, and named-file lookup for explicit and temporary paths.
- **Negative:** Unsafe target, persistence failure, malformed coverage, and nonzero child preserve failure semantics with no false pass line.
- **Integration:** Run npm run test:coverage with a supplied external destination, re-hash its file, and run it without a supplied destination to inspect the printed location.

#### Dependencies

- Blocked by: none
- Blocks: final verification of the original quality-evidence card

## Execution plan

### Round 1 (parallel)

- **Agent 1 — Workstream A:** IMPL-1 — descriptor-anchored graph publication and adversarial filesystem tests — complexity: M — model: opus.
- **Agent 2 — Workstream B:** IMPL-2 — retrievable compact Node receipt, tests, and README — complexity: S — model: opus.

### Round 2 — Integration and verification

- Merge both non-overlapping workstreams, take a canonical snapshot after all in-scope code changes, run focused and full local Python and Node gates, then independently verify this remedial guide.
- Re-verify the original two capability cases only after both remediation cards are verified on the carried-forward ref set.
