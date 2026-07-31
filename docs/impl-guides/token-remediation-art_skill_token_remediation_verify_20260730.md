# Implementation Verification Report — Local token remediation

## Lineage

- **Project:** `project_claude_skills` / `github.com/mkoslacz/claude-skills`.
- **Guide / attempts / cases:** `art_skill_token_remediation_plan_20260730` / `attempt_skill_token_remediation_graph_20260730`, `attempt_skill_token_remediation_quality_20260730` / `case_9d813bdb714db5b314efc5f1`, `case_83d4d3ae2bd4565d0de6e1d1`; guide scope and covered scope are the same two cases; outstanding before verification: both.
- **Verification run / artifact:** `run_skill_token_remediation_verify_20260730` / `art_skill_token_remediation_verify_20260730`; its final digest is bound by the artifact registration event, not self-reported here.
- **Verified ref set:** `repo_claude_skills` / `toolkit` → `sha256:6cb1af3a332e0f0df7481c7e1c3501c6284596c40139d570ce95aa1c804a53f7`.
- **Graph frontier:** `evt_skill_token_remediation_implementation_artifact_20260730` before verification events.
- **Authority:** only this report's `verification_recorded` event may resolve the two covered cases; it is neither deployment nor live proof.

## Semantic retrieval

- **Semantic summary:** Fresh-context and independent local checks confirm the intended runtime behavior of descriptor-anchored compact publication and retrievable Node coverage receipts, but the guide's required durable regression coverage is incomplete and therefore neither defect case is closed.
- **Delivery state:** partial: no functional failure was reproduced, but the required automated evidence is incomplete and becomes two separately admitted test-coverage follow-ups.
- **Provenance:** guide `docs/impl-guides/token-remediation-art_skill_token_remediation_plan_20260730.md`; implementation report `docs/impl-guides/token-remediation-art_skill_token_remediation_implementation_20260730.md`; verification commands and outcomes below.
- **Live/deployment boundary:** local source and tests only; no deployment, release, network audit, client, or user-display state was checked.
- **Retrieval terms:** descriptor-safe compact output, parent symlink race, Node coverage receipt, evidence retrieval, negative regression tests, local verification.

## Verification moment

- **Date:** 2026-07-31 03:18 CEST.
- **Branch:** `codex/quality-terminal-implementation-20260730`.
- **Commit:** `d79d1eb2deb30d09e01d6bd2f568e871524e51d1` — `fix(lineage): anchor compact output publication [IMPL-1]`.
- **Impl guide:** `docs/impl-guides/token-remediation-art_skill_token_remediation_plan_20260730.md`.
- **Source verification:** `docs/impl-guides/token-efficiency-art_skill_token_efficiency_verify_20260730.md`.
- **Reviewer:** fresh-context local verifier plus a separate independent code-and-test review.
- **Toolkit version:** 1.30.0.

## Dashboard

| Metric | Value |
|--------|-------|
| Total cards | 2 |
| ✅ Implemented | 0 |
| ⚠️ Partial | 2 (100%) |
| ❌ Not implemented | 0 |
| Total DoD points | 10 |
| DoD points met | 9 (90%); one test-scenario requirement remains unpinned per card |
| Targeted Python tests | 274 / 274 passed |
| Full Python tests | 929 / 929 passed |
| Node tests | 56 / 56 passed |
| Explicit/default coverage receipts | passed; independently re-hashed |
| Branch coverage | 77.7% lineage coverage; configured floor 73% |
| Mutation score | N/A — no mutation gate is configured |
| New findings | 2 — missing descriptor-operation and Node negative/integration regression tests |

## Completion score: 75%

The score reflects the guide card DoDs and named test scenarios. The behavior is promising, but immutable closure requires durable automated evidence rather than successful manual probes.

---

## Per-card verification

### IMPL-1: Eliminate compact-output parent-directory races — ⚠️

**Status:** The implementation is a retained no-follow descriptor chain and manual/static checks support it, but the guide's descriptor-level test scenario does not yet instrument all post-acceptance operations.

**DoD checklist:**

- [x] Every post-acceptance operation is descriptor-relative — `lineage/cli.py` retains every directory descriptor and uses `dir_fd` for `lstat`, mkdir, open, link, unlink, and directory fsync.
- [x] Static parent symlink and deterministic swap fail closed with no checkout artifact — `tests/test_lineage_v4_projection.py` covers both paths, including cleanup through the retained descriptor.
- [x] Fresh nested external targets publish canonical bytes atomically; collisions and link failures remain non-destructive — focused projection tests pass.
- [x] Default `project-cases` JSON and the compact receipt schema remain compatible — default and compact external bytes were compared by the focused suite.
- [ ] The descriptor-level test scenario proves every post-acceptance operation is descriptor-relative — the injected swap test observes `os.link`, but does not instrument `open`, `mkdir`, `lstat`, `unlink`, and `fsync` together.

**Tests:**

- Python focused projection/routing suite: 274 passed.
- Full Python suite: 929 passed.
- The independent review re-ran the static-symlink and injected parent-swap cases; both returned a structured refusal and left no final or temporary checkout file. This validates the exercised routes but is not a substitute for the required all-operation regression seam.

**Edge cases:** Existing target collisions, directory targets, unsafe in-root paths, static symlinked parents, and a parent moved to a symlink immediately before publication all refuse without replacing caller data.

**Architecture:** ✅ The safety boundary is implemented at the filesystem capability layer, not through a second pathname check. The remaining gap is regression observability, not a contradictory code path.

### IMPL-2: Name every retained Node coverage transcript — ⚠️

**Status:** The runtime defect is fixed: successful explicit and default runs emit the real external `evidence_path`, digest, byte count, and test count only after evidence persistence. The card remains partial because two named negative scenarios are manually verified but not encoded as deterministic tests.

**DoD checklist:**

- [x] Explicit and default coverage runs emit one compact retrievable receipt — real local commands returned parsed receipts with external paths.
- [x] The named file is external and byte-exact — explicit receipt digest `sha256:64ecb812497c0f8ea7039f75802ff94a64f160e958104d4ad861754aa8091956` and 11,546 bytes were re-hashed independently; the default receipt was re-hashed too.
- [x] Failure, malformed coverage, unsafe targets, and persistence errors do not emit a success receipt at runtime — unsafe and nonzero-child routes are automated; malformed coverage and forced `fsync` failure were independently forced locally and returned `COVERAGE_REPORT_INVALID` / `EVIDENCE_OUTPUT_UNWRITABLE` with no success receipt.
- [x] `npm run test:coverage` remains unchanged and retains full local evidence — explicit and default commands both passed with 56 tests.
- [ ] Focused and integration tests cover every named path — `executable-quality.test.js` lacks isolated malformed-coverage and persistence-error cases, plus real command coverage for both explicit and default evidence modes.

**Tests:**

- Node executable-quality suite: 6 / 6 passed.
- Full Node suite: 56 / 56 passed.
- Explicit and default `npm run test:coverage` runs both passed and their saved bytes matched the published digest and size.
- Manual negative probes confirmed behavior for malformed coverage and forced evidence persistence failure, but manual probes do not replace durable regression tests; the existing explicit/default tests mock the child instead of exercising both real command modes.

**Edge cases:** ✅ Runtime behavior is correct for unsafe paths, child failure, malformed coverage, and persistence failure; ⚠️ only the latter two lack automated regression coverage.

**Architecture:** ✅ Receipt emission remains after durable persistence and does not replay raw success output.

---

## Holistic audit

### Consistency across cards — ✅

The compact graph transport and Node evidence transport both preserve full local evidence without forwarding raw bytes through success stdout. Their receipts carry only bounded locators and digests.

### Regressions — ✅

274 focused Python tests, 929 full Python tests, 56 full Node tests, both real coverage command modes, and the relevant format/lint/type gates passed. No package command, coverage floor, graph writer, or network behavior changed.

### Missed aspects — ⚠️

The graph implementation lacks an all-operation descriptor regression seam; the Node implementation lacks two failure seams and real-command coverage for both evidence modes. They are recorded below as two separate cases, and the original remediation cases remain open with inconclusive verification until those tests exist.

### Implementation cleanliness — ✅

No debug code, commented-out fallback, or unscoped compatibility change was found in the changed surfaces. The Node retrieval contract is documented in the tools README.

### Quality metrics — ✅

The full Python coverage report is 77.7%, above the configured 73% floor. Node's executable coverage ratchet passed; no mutation tool is configured.

### Security & performance of new code — ✅

The parent-swap route now fails through retained descriptors rather than opening a checkout path. Node success output is one bounded JSON receipt and the external transcript stays byte-exact.

---

## Findings

| # | Type | Severity | Source | Location | Problem | Recommendation |
|---|------|----------|--------|----------|---------|----------------|
| 1 | Missing test coverage | medium | IMPL-1 | tests/test_lineage_v4_projection.py | The parent-swap test observes descriptor-relative linking, but no deterministic seam proves that every post-acceptance open, mkdir, lstat, unlink, and fsync operation stays bound to the retained descriptor chain. | Add a focused operation-recording seam that exercises normal publication and failure cleanup, then asserts every post-acceptance filesystem call uses the verified directory descriptor. |
| 2 | Missing test coverage | medium | IMPL-2 | design-prototype/tools/test/quality/executable-quality.test.js | The Node coverage wrapper lacks deterministic malformed-coverage and evidence-persistence failure tests, and it does not run the real coverage command in both explicit and default evidence modes. | Add isolated failure seams and local command integration tests that assert nonzero failure/no success receipt plus byte-exact retrieval in both modes. |

## Case outcomes

| Case | Attempts | Observation | Evidence state | Case outcome | Reason / exact proof |
|------|----------|-------------|----------------|--------------|----------------------|
| `case_9d813bdb714db5b314efc5f1` | 1 | inconclusive | inconclusive | open | Runtime behavior and static inspection are favorable, but the guide explicitly requires a descriptor-level all-operation regression proof that does not yet exist. |
| `case_83d4d3ae2bd4565d0de6e1d1` | 1 | inconclusive | inconclusive | open | Both real evidence modes work, but the guide requires durable malformed/persistence and real-command tests that the suite does not yet contain. |

## Suggested CLAUDE.md Updates

None. The repository documentation already states the descriptor boundary and Node receipt retrieval contract; the outstanding item is an executable regression-test gap, not a new convention.

## Continuation facts

- **Exact verification scope:** `run_skill_token_remediation_verify_20260730` / `art_skill_token_remediation_verify_20260730`, two remediation attempts, two remediation cases, ref `sha256:6cb1…53f7`.
- **Finding state:** two new, separately admitted test-coverage cases; they require one narrow local test-only guide and verification, then a re-verification of this remediation guide.
- **Boundary:** no merge beyond the recorded local integration, no push, deployment, release, network audit, UI, or user-display claim.
