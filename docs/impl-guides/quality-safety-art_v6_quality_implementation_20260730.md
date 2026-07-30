# Implementation Report — Quality safety

## Semantic retrieval

- **Semantic summary:** The v6 quality plan is implemented across one cross-runtime quality lane, bounded Node tooling, deterministic lineage ingress, and a Polish operational-output contract; 776 Python tests, 21 hermetic Node tests, Ruff, mypy, coverage, and ShellCheck passed, while the result remains unverified and is not merged, pushed, or deployed.
- **Delivery state:** implemented.
- **Provenance:** guide `docs/impl-guides/quality-safety-art_v6_quality_plan_20260730_r2.md@sha256:644923703445e530e5425f2f6b39b652e8da4618bc24b58804dec1ab38a411b1`; changes `faa9694`, `c430bc0`, `4d16eff`, `aa348a4`, `d6e1573`, `2bbc90b`, `8284fe2`, `c67dabf`; verification Python/Node/ShellCheck commands recorded below.
- **Live/deployment boundary:** not merged, not pushed, not deployed.
- **Retrieval terms:** quality safety remediation; declarative comments configuration; bounded frame dumping; deterministic lineage ingress; Polish operational output; cross-runtime gates; unverified implementation.

## Summary

- **Source guide:** `docs/impl-guides/quality-safety-art_v6_quality_plan_20260730_r2.md`
- **Source report:** `docs/audits/code-review-report-v6.md`
- **Toolkit version:** 1.30.0
- **Baseline tests:** 761 (1 skipped)
- **Final tests:** 776 (1 skipped; +15)
- **Branch coverage (changed files):** 78.4%
- **Mutation score (changed files):** N/A — no mutation gate exists at quality tier 2.
- **Total cards:** 10 | ✅ 10 | ❌ 0 | ⏸️ 0
- **Cards merged (shared root cause):** IMPL-2/IMPL-3/IMPL-9 (one cross-runtime quality lane); IMPL-1/IMPL-4 (one comments boundary); IMPL-6/IMPL-7 (one deterministic ingress boundary).
- **Versioning:** no version or changelog change was made. The release decision is deferred until the jointly requested terminal-continuation guide reaches its final in-scope snapshot.

## Results

| IMPL | Title | Status | Root cause | Fix level | Files changed | New tests | Notes |
|------|-------|--------|------------|-----------|---------------|-----------|-------|
| IMPL-1 | Declarative comments configuration | ✅ | Executable checkout configuration crossed the credentialed CLI boundary. | shared mechanism | `comments.js`, `proto-comments.js`, JSON config/schema/examples, docs | config-contract Node tests | Removes `vm` and JavaScript/global compatibility paths; malformed JSON fails before credentials or Firebase. |
| IMPL-2 | Python formatting and evaluator typing gates | ✅ | Formatter and evaluator type checks were advisory. | shared mechanism | `pyproject.toml`, evaluator, formatted Python files | quality/runtime tests | Makes format/type checks release gates. |
| IMPL-3 | Behavioral Node and Bash gates | ✅ | Shipped Node/Bash utilities had no common CI contract. | shared mechanism | Node manifest/lock/config, workflow, tool seams | Node quality tests | Adds Node 22, Prettier, ESLint and ShellCheck coverage. |
| IMPL-4 | Paged comment threads and on-demand messages | ✅ | Both adapters eagerly fetched historical details. | shared mechanism | comments CLI/browser adapters | pagination Node tests | Stable `createdAt` + document-ID cursor, bounded detail work, summary-first browser. |
| IMPL-5 | Frame-dump validation and cleanup | ✅ | Unbounded input and child errors could escape queue cleanup. | inline+warning | `dump-frames.js`, README | frame-dump Node tests | Validates before directory/spawn and settles all completion races once. |
| IMPL-6 | Duplicate findings-header refusal | ✅ | Ambiguous normalized headers could make ingress nondeterministic. | shared mechanism | findings parser and tests | lineage tests | Refuses duplicate required headers before admission. |
| IMPL-7 | Persisted-ingress versus postflight truth | ✅ | Durable append and postflight health were conflated. | shared mechanism | ingress/reporting and tests | lineage tests | Reports persisted append independently from degraded postflight health. |
| IMPL-8 | Bounded changelog history/tag lookup | ✅ | History and tag work scaled with complete history and entry×tag calls. | inline+warning | `build-changelog.js` | changelog Node tests | Batches non-merge history and maps tag topology once. |
| IMPL-9 | Bounded retrieval-evaluator stdout | ✅ | MCP stdout could allocate without a declared bound. | shared mechanism | retrieval evaluator, typing, tests | evaluator tests | Caps output while preserving valid transcript semantics. |
| IMPL-10 | Polish operational-output profile | ✅ | Operational Polish had no enforceable shared boundary. | shared mechanism | profile reference, memory/goal-loop consumers, tests | policy tests | Pins Polish prose while preserving machine tokens verbatim. |

**Files changed by the round, claimed by no card:** `docs/impl-guides/baseline-movement-art_quality_terminal_baseline_move_20260730.md`, round integration receipts, `AGENTS.md`, `start-impl/SKILL.md`, and lineage support/test files carried in the committed implementation baseline; they are ledger/input support rather than an unclaimed quality repair.

## Architectural changes

- A tier-2 cross-runtime quality lane now has one reproducible Python, Node, and ShellCheck contract with caches outside the source tree.
- Comments configuration is an inert, schema-bound transport shared by the privileged CLI and browser adapter; paging and lazy detail loading follow one bounded access model.
- Frame dumping and changelog generation now expose testable seams around external processes and Git, so finite resource behavior is asserted without Chrome, Firebase, or a live repository.
- Ingress truthfulness and the Polish operational-output profile are explicit shared contracts, not incidental output behavior.

## Warnings

- The Firestore query contract orders by `createdAt` and document ID; deployers must retain the ordinary index support required by their Firebase project.
- The result is implementation evidence only. Every listed case remains open and unverified until a fresh `impl-verify` run records its distinct evidence.

## CLAUDE.md Changes Made

- Updated the quality-gate description and exact local tier-2 commands.
- Documented the durable design-prototype safety/boundedness convention for comments, frame dumping, and changelog work.

## Deviations from plan

- IMPL-1/IMPL-4 adds `comments.config.schema.json` as the canonical allowlist so the browser and CLI derive the same declarative contract rather than maintaining parallel field lists.
- IMPL-5's isolated worktree lacked Prettier/ESLint; the main checkout ran `npm ci`, formatted the two affected files, and repeated the Node gates before the result snapshot.
- Versioning is intentionally deferred to the final snapshot of the two user-requested guides; no release claim is made here.

## Failed / skipped cards

None.

## Findings

| # | Type | Severity | Location | Problem | Recommendation |
|---|------|----------|----------|---------|----------------|

## Follow-up

- Run `/impl-verify` with `docs/impl-guides/quality-safety-art_v6_quality_plan_20260730_r2.md`, all six attempt IDs, all ten case IDs, candidate ref `sha256:d0b56f06376d20267637b15b6f938e4ffc85f0938552c42b5dd4f261e14135da`, and frontier `evt_quality_r2_bcd_integration_20260730`.
- Run `/redo-code-review` after independent verification if a delta measurement against the v6 code review is needed.
