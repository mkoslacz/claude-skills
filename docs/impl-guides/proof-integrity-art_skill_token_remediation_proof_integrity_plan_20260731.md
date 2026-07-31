# Implementation Guide — Proof-integrity remediation

- **Source:** `docs/impl-guides/remediation-tests-art_skill_token_remediation_test_coverage_verify_20260731.md`
- **Generated:** 2026-07-31
- **Severity filter:** medium
- **Toolkit version:** 1.30.0

## Lineage

- **Project:** `project_claude_skills` / `github.com/mkoslacz/claude-skills`; initiative N/A.
- **Planning run / guide artifact:** `run_skill_token_remediation_proof_integrity_plan_20260731` / `art_skill_token_remediation_proof_integrity_plan_20260731`.
- **Based on:** source artifact `art_skill_token_remediation_test_coverage_verify_20260731` at `sha256:b5ec845f44828bd8f9c2027b6cefb228ddaf49a3cb6563728a21daf29a6afd18`, run `run_skill_token_remediation_test_coverage_verify_20260731`, ref `repo_claude_skills` / `toolkit` → `sha256:afd0d1f71762992f72e28764f992902ef2f063f4b907293fffbd5bc6a399e930`; graph frontier `evt_e0103bfca816d5d820840045`.
- **Cases:** `case_0b2978fe2f357ee691a32bd9`, `case_b8a49c07b8be2a01608cf233`.
- **Authority:** this immutable plan is not an attempt, integration, verification, merge, deployment, or live proof.

## Semantic retrieval

- **Semantic summary:** Close the unproven descriptor-security seam and make future attempt-progress evidence cryptographically reproducible, while preserving every historical ledger event byte-for-byte.
- **Delivery state:** planned — this guide does not establish implementation, integration, verification, deployment, or user-facing delivery.
- **Source provenance:** exact local verification artifact and source ref above; no network, host, client, or deployment input is used.
- **Retrieval terms:** descriptor chain, `AT_FDCWD`, compact publication cleanup, attempt-progress evidence digest, backward-compatible event contract, guide-bound dispatch.

## Scope and safety boundary

This is a local, append-only remediation. It must not alter existing event files,
rewrite attempt history, manufacture verification, claim a network result, or
change the compact-output runtime behavior merely to make a test easier. The
new v1 evidence contract applies only when a newly written guide-bound attempt
is stamped by the dedicated writer; missing historical fields remain
legacy-compatible. Bootstrap
attempts in this guide begin before that producer support exists, but their
`attempt_progressed` payloads must still include a literal `evidence` statement
and use the documented digest formula exactly.

## Workstream A — Descriptor-chain proof

**Attempt:** `attempt_skill_token_remediation_descriptor_proof_20260731`
**Hypothesis ID:** `hyp_3ed6b22e07b91da2` — `sha256:3ed6b22e07b91da2f9eda96c545a3586eb120395a04e228cc16f29649cd8e024`
**Root cause digest:** `sha256:438c42ef9f8703dc6bb91e4a8fe02ec59e54a10fddb6a4c9547f4dcf02c32d3a`
**Hypothesis:** A descriptor-aware trace that maps every post-acceptance filesystem call to the retained directory chain will reject AT_FDCWD and pin all-operation cleanup semantics.
**Root cause:** The prior tracer proved only integer descriptors and omitted os.stat, so it could accept AT_FDCWD or an unrelated descriptor chain.

### IMPL-1: Make the compact-output descriptor regression proof complete

**Case ID:** `case_0b2978fe2f357ee691a32bd9`
**Source artifact:** `art_skill_token_remediation_test_coverage_verify_20260731` at `sha256:b5ec845f44828bd8f9c2027b6cefb228ddaf49a3cb6563728a21daf29a6afd18`
**Severity/Priority:** medium
**Workstream:** A — Descriptor-chain proof

#### Context

The publisher already calls descriptor-relative `os.stat` in both the retained
directory-chain assertion and owned-file cleanup. The preceding test records
neither call and accepts any integer as a descriptor, leaving the security
claim unproved even though the implementation currently behaves correctly.

#### What to do

1. Strengthen the existing focused test in `tests/test_lineage_v4_projection.py`; use a fresh external output path with three missing nested parents before the final JSON name.
2. Arm tracing after the trusted anchor descriptor is accepted. Delegate to the real functions while recording `open`, `mkdir`, `lstat`, `stat`, `unlink`, `fsync`, and `link`.
3. Build descriptor provenance from actual successful `open` calls and real `fstat` identities: every post-acceptance pathname operation must name a retained descriptor descended from the accepted anchor, never `AT_FDCWD` (including a platform fallback sentinel), and never an unrelated integer. Temporary-file descriptors may be used only for their own file `fsync`.
4. Require every `stat`/`lstat` chain check and cleanup ownership check to be observed. Require `follow_symlinks=False` whenever the production interface supplies it; require both link descriptors to be the final retained parent.
5. Keep the forced final-parent `fsync` failure, then prove descriptor-bound cleanup leaves no final or temporary file and returns the existing structured unavailable result. Preserve the independent static-symlink and parent-swap tests.

#### Scope

- Files: `tests/test_lineage_v4_projection.py` only, unless a test-only helper is strictly necessary.
- Must not change: `lineage/cli.py` behavior, compact receipt schema, graph state, or external-output policy.

#### Definition of Done

- [ ] The test creates and observes exactly three post-acceptance nested directory creations.
- [ ] It records all seven filesystem operations, including both production `os.stat` paths.
- [ ] Every traced `dir_fd`, `src_dir_fd`, `dst_dir_fd`, and directory `fsync` is tied to the retained descriptor provenance and is not `AT_FDCWD`.
- [ ] The cleanup path remains deterministic, leaves no owned file, and preserves the current unavailable receipt.
- [ ] Focused projection tests and the full local Python suite pass.

#### Test scenarios

- **Unit:** normal descriptor walk, three missing directories, temporary publication, chain assertions, link, and final parent sync.
- **Negative:** forced final parent-directory sync failure proves final and temporary cleanup with descriptor-relative `stat` and `unlink`.
- **Regression:** existing static symlink and descriptor-acquisition swap tests remain green.

## Workstream B — Bound progress-evidence contract

**Attempt:** `attempt_skill_token_remediation_evidence_binding_20260731`
**Hypothesis ID:** `hyp_a5e3a63c1e2c6516` — `sha256:a5e3a63c1e2c6516694232b75571242a55492a4b5f6a4e42678f2fa2d6103583`
**Root cause digest:** `sha256:666642446f4c93b412e3b390cf49b53e98cfb25a438569be7e5336e4482cff77`
**Hypothesis:** A dedicated-writer v1 contract marker and projection-side digest recomputation will make new progress evidence reproducible without invalidating legacy events.
**Root cause:** Attempt progress validates only digest syntax, while the dedicated dispatch path does not stamp a contract version or carry the evidence text needed to recompute it.

### IMPL-2: Introduce an opt-in, guide-bound v1 evidence digest contract

**Case ID:** `case_b8a49c07b8be2a01608cf233`
**Source artifact:** `art_skill_token_remediation_test_coverage_verify_20260731` at `sha256:b5ec845f44828bd8f9c2027b6cefb228ddaf49a3cb6563728a21daf29a6afd18`
**Severity/Priority:** medium
**Workstream:** B — Bound progress-evidence contract

#### Context

`attempt_progressed` stores a syntactically valid digest and integration copies
that value, but neither operation proves the digest binds the attempt, work
state, and evidence text. Eighty historical events use legacy conventions, so
global retroactive validation would make the immutable ledger unreadable.

#### What to do

1. Add one explicit, closed v1 marker — `attempt-progress/v1` — to every new guide-bound `attempt_started` event. `attempt_dispatch` stamps it rather than accepting it from a request, and `append_guide_bound_attempt` refuses a new write without it. A marker omitted from historical event bytes is the only legacy route; an explicit unknown or legacy spelling is refused.
2. Extract or expose one shared canonical SHA-256 helper without creating a `projection_handlers → model` import cycle. Preserve `lineage.model.sha256` compatibility for existing callers.
3. For an attempt carrying v1, require a non-empty literal `evidence` field on every `attempt_progressed` event and reject unless `evidence_digest == sha256({"attempt_id": attempt_id, "work_state": work_state, "evidence": evidence})`. Store the evidence statement with the progress record. Legacy attempts remain replayable and retain their prior syntax-only behavior.
4. Update `start-impl` so every future dedicated dispatch emits the v1 marker without changing the compact worker brief. Its progress-writing instructions must require the literal evidence and exact formula; never double-serialize canonical JSON.
5. Update the lineage reference to state the compatibility boundary and the exact wire contract. Do not mutate historical events or call legacy values verified.

#### Scope

- Expected files: `lineage/schema.py`, `lineage/model.py`, `lineage/projection_handlers.py`, `start-impl/tools/attempt_dispatch.py`, `start-impl/SKILL.md`, `references/lineage-v4.md`, `references/start-impl-dispatch.md`, `references/start-impl-finalization.md`, `references/start-impl-routing.md`, and focused tests.
- May add only the smallest shared helper needed to avoid an import cycle.
- Must not change: event envelope schema, historical event bytes, integration semantics, case closure authority, or external/network behavior.

#### Definition of Done

- [ ] A v1 guide-bound attempt receives the marker from the dedicated dispatcher; a caller cannot forge, omit, or replace it on a new write.
- [ ] Valid v1 progress with literal evidence is accepted and stored; changed evidence, missing evidence, or a mismatched digest is refused before graph mutation.
- [ ] Existing legacy fixtures and the current complete ledger replay/lint unchanged.
- [ ] The documented formula uses the one canonical helper exactly once and tests prove parity with `lineage.model.sha256`.
- [ ] Focused lineage/dispatch tests, complete Python suite, formatting, type checks, and graph lint pass.

#### Test scenarios

- **Unit:** valid v1 progress, altered work state/evidence/digest, missing evidence, and unknown contract spelling.
- **Compatibility:** existing historical fixtures remain readable without a marker; a fresh attempt through the dedicated writer is v1 even when its immutable guide predates this change.
- **Integration:** a real guide-byte digest reaches `attempt_dispatch`; its writer-stamped marker then permits only a projection-validated progress digest to reach integration.
- **Regression:** `project-cases`, full ledger lint, existing header parser fixtures, and worker-brief validation remain compatible.

## Execution plan

### Round 1 (parallel)

- **Agent 1 — Workstream A:** IMPL-1 — `tests/test_lineage_v4_projection.py` — complexity M.
- **Agent 2 — Workstream B:** IMPL-2 — lineage evidence-contract implementation, dispatch/docs, and focused tests — complexity L.

### Round 2 — Integration and verification

Merge the non-overlapping workstreams, create a new canonical local snapshot,
append one accurate progress evidence statement per attempt, record a single
integration receipt, then independently verify both cases on the carried-forward
ref set. The verification must distinguish the v1 guard from historical legacy
events and must not close a case from a report alone.

## Next step facts and constraints

- Eligible implementation input: this final guide, its registered receipt, the two exact cases, and the graph head current at dispatch.
- Required progress evidence for both bootstrap attempts: a literal `evidence` field and `lineage.model.sha256({"attempt_id": ..., "work_state": ..., "evidence": ...})`; the value must be calculated from that object once.
- Excluded: rewriting historical graph files, reopening the already verified Node case, network audits, UI/host claims, deployment, and release claims.
- Required completion evidence: focused tests per stream, full local Python gates, snapshot, integration receipt, graph lint, then independent `impl-verify`.
