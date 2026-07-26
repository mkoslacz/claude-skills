# Code Review — Full Audit v2

## Audit Metadata

- **Date:** 2026-07-26
- **Branch:** `main` (dirty worktree; this report is scoped to the snapshot below, not to a branch)
- **Base commit:** `2db77e3465bfda148cf7433a1cfa518ee8ce147e` — `feat: merge-reviews merges all four review types, session-wrap-up routes to the shared vault`
- **Reviewer:** Codex, fresh root review using `extended-code-review`
- **Toolkit version:** `1.11.0`
- **Canonical source snapshot:** `sha256:8a1d389e8339ea8bffcf1e3420bec6bb0195874f93774703dafd580451ab09d5` (`tree:sha256:8a1d389e8339ea8bffcf1e3420bec6bb0195874f93774703dafd580451ab09d5`)
- **Snapshot scope:** `github.com/mkoslacz/claude-skills`, component `toolkit`; exclusions are `.git`, `.review-lineage`, `docs/audits`, and `docs/impl-guides`.

## V4 source lineage (detached ingress receipt)

- **Planned review run / artifact IDs:** `run_root_code_review_20260726_v2` / `artifact_root_code_review_20260726_v2`
- **Status at report finalization:** pending detached ingress
- **Authority after ingress:** only the dedicated `review_ingested` graph event and its detached receipt can bind the final report bytes, source snapshot, exact frontier, and producer-key-to-case mapping.
- **Immutability rule:** this Markdown must not be amended after it is hashed and ingested.

## Summary

The V4 bootstrap repair added a useful real graph model, canonical dirty-worktree snapshotting, producer ingress adapters, merge projections, attempt/verification/reconciliation paths, and broad local E2E coverage. The current implementation is not yet a safe planning authority: public generic writers can bypass the dedicated admission boundaries, and ingress loses the caller's exact CAS frontier after preflight. A malformed first review can also leave root events behind despite returning `appended: false`.

The most important follow-up is to make all privileged lifecycle transitions narrow, atomic adapters rather than merely documented conventions. The test suite is a strong base, but it needs negative E2E coverage for the authority boundaries it is intended to protect. Overall maturity for V4 is **growing**, not yet production-ready.

## Findings (sorted by severity)

| # | Area | Severity | Location | Problem | Recommendation |
|---|------|----------|----------|---------|----------------|
| 1 | 5 Security / 21 Output validation | ❌ crit. | `lineage/model.py:2068-2080`, `lineage/cli.py:159-162`, `lineage/cli.py:128-139` | Public generic `append` blocks only `verification_recorded`; it can hand-write root, review-ingress, merge-ingress, and artifact events. Public `init` can bootstrap a plan-capable ledger without a verified review snapshot. | Reserve `project_registered`, `repository_registered`, `review_ingested`, `review_merged`, and `artifact_registered` for narrow dedicated writers; remove or make bare `init` internal/recovery-only; test every generic CLI/API rejection. |
| 2 | 14 Concurrency & thread safety | ❌ crit. | `lineage/ingress.py:300-347`, `lineage/ingress.py:629-662` | Review and merge preflight check the requested frontier, then append against freshly reloaded heads. An intervening event is silently accepted instead of returning `stale`. | Carry the preflight-validated frontier into the append CAS, and make root initialization plus review ingress one locked/transactional admission path. Add deterministic race tests for review and merge. |
| 3 | 15 Data integrity | ❌ crit. | `lineage/ingress.py:303-321` | A non-empty malformed root finding list can call `init_ledger()` before semantic validation fails. The command returns `appended: false`, yet legal project/repository events remain. | Validate and prepare every case operation before any write, or journal init plus review receipt atomically. Assert malformed mappings, duplicate keys, and invalid related cases leave `GENESIS`. |
| 4 | 15 Data integrity | ⚠️ med. | `lineage/ingress.py:262-281`, `lineage/cli.py:173-189` | `expected_graph_heads` defaults to `GENESIS` in the public ingress signature instead of being an explicit caller assertion. | Require a non-empty explicit frontier everywhere and add a no-write test for an omitted field. |
| 5 | 5 Security / 15 Data integrity | ⚠️ med. | `lineage/ingress.py:144-160`, `lineage/ingress.py:171-179`, `lineage/model.py:423-435`, `lineage/model.py:473-475` | `document_ref` is only syntactically validated, and repo identity is not bound to the registered repository/source revision. A snapshot can be attributed to a different locator. | Introduce one canonical repository/locator parser; reject absolute repo keys and require locator repo + immutable revision to equal the admitted source ref set. |
| 6 | 5 Security / 21 Output validation | ⚠️ med. | `lineage/ingress.py:399-430`, `lineage/ingress.py:633-662`, `merge-reviews/SKILL.md:49-57` | Merge validates source receipt values already in the graph but never verifies the local bytes of source reports read for the merge. A changed raw report can be merged under an old declared digest. | Require a source-artifact file/proof map, verify each source artifact immediately before merge ingress, and add source-tampering-to-merge-blocked E2E coverage. |
| 7 | 7 Error handling / 15 Data integrity | ⚠️ med. | `lineage/snapshot.py:20`, `lineage/snapshot.py:57-67`, `lineage/cli.py:60-66` | Passing `--exclude docs/audits` replaces, rather than extends, mandatory `.git` and `.review-lineage` exclusions. All four documented review flows do this, so normal output can invalidate its own snapshot. | Always union validated caller exclusions with immutable defaults; add CLI E2E that creates pending/report output and still verifies the snapshot. Also exclude generated Python bytecode by default. |
| 8 | 7 Error handling | 💡 low | `lineage/cli.py:144-153` | Snapshot output is written directly. An invalid output target raises an unstructured traceback rather than a deterministic result, and a partial write is possible. | Write a temporary manifest and atomically replace the target; convert `OSError` to a structured unavailable/invalid CLI response and test it. |
| 9 | 9 Maintainability / 20 Routing | ⚠️ med. | `impl-guide/SKILL.md:134-143`, `start-impl/SKILL.md:415-421`, `impl-verify/SKILL.md:71-82` | Artifact finalization order is contradictory: one instruction registers before its required run exists, another records an artifact before final bytes exist, and verification omits byte binding. | State one executable order everywhere: preflight → finalize bytes → record run → register exact bytes on the next frontier → observations/closure → lint/resolver. Add an executable docs/CLI contract test. |

## Details per Area

### 1. Code Quality & Clean Code — ⚠️

The core modules are readable and the new dedicated helpers communicate the intended lifecycle well. Findings 1–4 show that the authority boundary is not encoded consistently at the public API boundary, so the clean internal decomposition is not sufficient on its own.

### 2. Architecture & Design — ⚠️

The intended architecture is strong: immutable artifacts, an append-only graph, dedicated ingress, and a narrow verification writer. Finding 1 means that a generic escape hatch can reproduce privileged transitions, so the architectural boundary is presently advisory rather than enforced.

### 3. Duplication & Shared Mechanisms — ✅

Snapshot, artifact digest, graph, resolver, and ingress logic are centralized rather than copied into producer skills. The successor work should preserve this by putting repository/locator parsing and privileged-writer policy in one shared implementation.

### 4. Tests & Coverage — ⚠️

The suite includes meaningful V4 unit, integration, contract, and E2E paths for code/product/conversion/UX ingress, merge, subset attempts, partial verification, retry, regression, hash tampering, and reconciliation. It lacks the negative authority and concurrency tests named in findings 1–7; green happy-path tests do not prove those boundaries.

### 5. Security — ❌

There are no secrets or network exposure in scope, but V4's security model is its provenance boundary. Findings 1, 5, and 6 permit fabricated or misattributed authority claims and therefore are security problems for the graph's stated trust model.

### 6. Performance — ✅

The local graph and snapshot workload is proportionate to a repository-local tool. No evidence-backed hot-path or asymptotic regression was found in this review.

### 7. Error Handling & Resilience — ⚠️

The code has explicit status values and many fail-closed checks. Findings 3, 7, and 8 identify cases where a rejected workflow either leaves state behind or returns an unhelpful process failure, which should be made deterministic and no-write.

### 8. Defensive Coding — ✅

The reviewed V4 code validates shapes, IDs, digests, and event payloads at many boundaries. No unbounded retry, recursion, or resource-exhaustion issue was evidenced.

### 9. Readability, Modularity & Maintainability — ⚠️

The implementation is navigable, but the public lifecycle contract is spread across model helpers, CLI commands, and skill instructions. Finding 9 should turn the required ordering into one testable shared procedure rather than prose that can drift.

### 10. Configuration & Environments — ✅

Repository identity and component fields are explicit inputs. Finding 5 is an identity-binding bug, not a need for additional environment configuration.

### 11. DevOps & Deployment — ✅

The project has a version source and changelog, and the requested work remains local and uncommitted. There is no deploy or live-system claim to audit here.

### 12. Observability — ✅

The graph, linter, receipts, snapshots, and deterministic CLI JSON provide useful local auditability. Preserving the original CAS expectation (finding 2) will make that observability trustworthy under concurrency.

### 13. Dependency Management — ✅

The V4 implementation remains dependency-free and uses standard-library Python. No dependency issue was evidenced.

### 14. Concurrency & Thread Safety — ❌

The low-level writer has a local lock and CAS, but ingress discards the frontier it just validated. Finding 2 makes the higher-level API racy despite the correct primitive underneath.

### 15. Data Integrity — ❌

Findings 3–7 affect exact source identity, initial graph integrity, and artifact-byte provenance. These are the dominant risks because downstream planning and verification depend on them.

### 16. File Size & Bloat — ✅

The added modules and tests are focused, and no generated bytecode is present in the canonical snapshot. Default handling should nevertheless exclude generated bytecode (finding 7) so host artifacts do not contaminate future snapshots.

### 17. Quality Feedback Loop — ⚠️

The project has a runnable V4 test suite and E2E scenarios, which is a material improvement. Add the negative/E2E cases from this report and a single documented test command to turn the workflow claims into a durable quality gate.

### 18. Prompt Quality — ⚠️

The skills clearly communicate the desired V4 safety model, but their snapshot and artifact-order examples currently cannot all be executed safely (findings 7 and 9). Corrected examples should be copied from a tested canonical command sequence.

### 19. Context Management — ✅

The review, planning, implementation, and verification skills distinguish source authority from human-readable artifacts. No independent context-window or retrieval issue was evidenced.

### 20. Routing & Orchestration — ⚠️

The intended routing is explicit, including the restriction on `verified_resolved`. Contradictory ordering in the skills (finding 9) can route a user into an invalid sequence, so it requires a shared executable contract.

### 21. Output Parsing & Validation — ❌

The model validates event schema, but privileged event types can reach it through the generic writer and snapshot output failure is unstructured. Findings 1, 6, and 8 must be addressed before schema validation can be treated as a sufficient safety guarantee.

### 22. LLM Costs & Efficiency — ✅

The implementation uses deterministic local tooling for identity and provenance rather than asking an LLM to infer state. No cost or efficiency issue was found.

### 23. Evaluation & Response Quality — ⚠️

The new E2E test is a useful regression harness. It should become stronger by testing the rejected and concurrent cases rather than only valid lifecycle scenarios.

### 24. Output Language & Content Quality — N/A

Repository instructions and artifacts are intentionally English-first with Polish trigger/support text; no separate language-validation requirement applies to this local lineage model.

## Quick Wins

1. Make generic `append` reject every privileged producer/admission event and add negative CLI tests.
2. Pre-validate root review operations before creating any ledger state, with a `GENESIS` regression assertion.
3. Preserve the exact preflight frontier through ingress append and test an intervening event.
4. Change snapshot exclusions to immutable-defaults-plus-caller-additions and cover the documented `--exclude docs/audits` invocation.
5. Correct the three lifecycle skill sequences from one tested command template.

## Strategic Recommendations

Treat V4 admission as a small capability system: public generic transitions should be limited to ordinary lifecycle records, while every provenance-establishing transition has one dedicated writer that verifies all external evidence immediately before the CAS append. Keep an explicit test matrix for root ingress, merge ingress, artifact binding, verification closure, and reconciliation.

## Technical Debt

- Canonical repository locator parsing is currently duplicated conceptually between snapshot, ingress, model, and documentation.
- Output-manifest writing has no atomic/error-normalization abstraction.
- The current E2E harness proves broad happy-path interoperability but needs adversarial lifecycle coverage.

## Audit Statistics

- Files analyzed: 46 code, skill, reference, and V4-test files in the canonical snapshot
- Findings: 3 critical, 5 medium, 1 low
- Areas ✅: 3, 6, 8, 10, 11, 12, 13, 16, 19, 22
- Areas ⚠️: 1, 2, 4, 7, 9, 17, 18, 20, 23
- Areas ❌: 5, 14, 15, 21
- Areas N/A: 24

## Suggested CLAUDE.md Updates

### Known Issues Updates

- Add the V4 admission-boundary findings as open known issues until a later `impl-verify` records exact resolution. Do not mark any prior item resolved from this review.

### Audit Baseline

- Maturity: growing
- Findings: 3 critical, 5 medium, 1 low
- Strong areas: dependency-free model, deterministic identity primitives, broad lifecycle E2E base
- Areas needing attention: authority boundaries, atomic ingress, source-byte binding, and executable skill ordering

### Pattern Gaps to Document

- Every user-facing V4 command that creates authority must name its dedicated writer and required external proof; a generic event schema is never an alternative admission path.

### Architecture Clarifications

- State explicitly that a snapshot, report, and graph event are separate objects; only the verified dedicated ingress ties them together, under the exact captured CAS frontier.

## Suggested Memory Updates

No personal preference or user-feedback change was observed. Preserve only a compact delivery receipt with the canonical snapshot, authoritative successor artifact, test evidence, and explicit local/no-deploy boundary.
