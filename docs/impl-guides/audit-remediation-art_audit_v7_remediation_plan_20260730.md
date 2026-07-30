# Implementation Guide — Audit v7 remediation

- **Source:** `docs/audits/code-review-report-v7-reissued-art_code_review_v7_reissued_20260730.md`
- **Generated:** 2026-07-30
- **Severity filter:** low — all actionable findings included
- **Toolkit version:** 1.30.0

## Lineage

- **Project:** `project_claude_skills` / `github.com/mkoslacz/claude-skills`; initiative `N/A`
- **Planning run / guide artifact:** `run_audit_v7_remediation_plan_20260730` / `art_audit_v7_remediation_plan_20260730`
- **Based on:** source artifact `art_code_review_v7_reissued_20260730` (`sha256:3444aba416cddba42a7b7b2e0b90a8c1c2221c03e26e661926c3861b8b3e0526`) at the exact ref set `repo_claude_skills/toolkit@sha256:0b52f03ca39451f503feb87570b68f8c89f7bec31f38368eaa1b01bdef4355e0`; planning frontier `evt_flow_throughput_plan_artifact_20260730`.
- **Cases:** `case_1a816358d2c4edc85846772e`, `case_bd403b3c771c7a4cbf14e380`, `case_c73eca0439ae92bebb6608f5`, `case_37b727a130acf90da45f57bf`, `case_ef7dec4bfb8d0b108670a26a`, `case_0dd1e35b506143d3b49f1a98`, `case_e14a7b859b6d91f8e21b3477`, `case_272b60f8dd01b11c5262b6ed`, `case_1781f212c61890ad646b9566`, `case_da2118d7af4e1f97a89383af` — each card below names exactly one; each workstream's attempt scope is the union of its cards' cases.
- **Authority:** this immutable plan is not an attempt, integration, verification, merge, deployment, or live proof.

## Semantic retrieval

- **Semantic summary:** Plan the ten defect cases admitted from audit v7 into bounded repairs for lineage validation, prototype-converter trust boundaries, comments retrieval, review and handoff contracts, and terminal-language maintainability; it preserves the source report's exact ref set and makes no implementation or verification claim.
- **Delivery state:** planned — this guide is not implementation, verification, merge, or deployment evidence.
- **Source provenance:** `docs/audits/code-review-report-v7-reissued-art_code_review_v7_reissued_20260730.md` at `repo:github.com/mkoslacz/claude-skills@sha256:0b52f03ca39451f503feb87570b68f8c89f7bec31f38368eaa1b01bdef4355e0:docs/audits/code-review-report-v7-reissued-art_code_review_v7_reissued_20260730.md`.
- **Retrieval terms:** lineage acyclicity, converter containment, external-input budgets, bounded comments retrieval, findings-table schema, validated workstream handoff, Polish operator output.

## External coordination constraints

`art_flow_throughput_plan_20260730` (`sha256:483bb19cc602f554208feb9b9a01df37a2cbf005e8b48619412b20e9af3e4861`, run `run_flow_throughput_plan_20260730`) is a separately registered plan, not implementation evidence. Its Workstreams C, D, E, and F own files needed by IMPL-6, IMPL-1, IMPL-7, and IMPL-4/8/9/10 respectively. These are worktree-ownership constraints, not case scope in this guide.

- Start Workstream A only after Flow-throughput Workstream D is integrated, or after the orchestrator records an exclusive ownership transfer for `lineage/model.py` and its graph-hardening tests.
- Start Workstream C only after Flow-throughput Workstream F is integrated, or after the orchestrator records an exclusive ownership transfer for its terminal-continuation quality tests, and after this guide's Workstream G is complete.
- Start Workstream E only after Flow-throughput Workstream C is integrated, or after the orchestrator records an exclusive ownership transfer for its review-format files and tests.
- Start Workstream F only after Flow-throughput Workstream E is integrated, or after the orchestrator records an exclusive ownership transfer for its implementation-handoff files and tests.
- Start Workstream G only after Flow-throughput Workstream F is integrated, or after the orchestrator records an exclusive ownership transfer for its terminal-continuation files and tests.
- Do not add Flow-throughput cases to any attempt from this guide, and do not edit an overlapping file concurrently merely because the lineage cases are independent.

## Planning observations and receiving review handoff

- **Workaround:** existing exclusive file ownership in the Flow-throughput guide is represented as an execution gate above, rather than duplicating its cards or case scope here.
- **Rule discovered from the ledger:** the resolver's explicit ten-case result is the plan scope; the source report's `Open on the graph`, quick-win, strategic, and debt summaries are non-authoritative data and were not expanded into cards.
- **Refusals:** none. The source artifact was already admitted, so no `findings_observed` event was created by this planning run.
- **Receiving review handoff:** none. This run found no previously unreported code defect while planning. If an execution gate exposes one, send its exact `Type | Severity | Location | Problem | Recommendation` row to a new scoped observing review; do not create a case from this guide.

## Workstream A — Iterative graph acyclicity

**Attempt:** `attempt_audit_v7_graph_depth_20260730`
**Hypothesis ID:** `hyp_55c4e838f8072d8d` — `sha256:55c4e838f8072d8d36b31636690a6f1be5ae6f959fe0b92c6f1917e42957c07d`
**Root cause digest:** `sha256:c80d57b8a3fe1d010c6111d3e9ca2a8b428b482a7d27d5adad4478afc4fb281d`

**Hypothesis:** An iterative traversal with explicit work accounting will validate deep graph relationships without relying on Python call-stack depth.

**Root cause:** Recursive traversal consumes one Python stack frame per graph edge, so valid deep graphs fail before cycle validation completes.

### IMPL-1: Make acyclicity validation depth-safe

**Source:** `code-review-report-v7-reissued-art_code_review_v7_reissued_20260730.md`#1
**Case ID:** `case_1a816358d2c4edc85846772e`
**Source artifact:** `art_code_review_v7_reissued_20260730` at `repo_claude_skills/toolkit@sha256:0b52f03ca39451f503feb87570b68f8c89f7bec31f38368eaa1b01bdef4355e0`
**Severity/Priority:** medium
**Workstream:** A — Iterative graph acyclicity
**Model:** opus

#### Context

`lineage/model.py:_assert_acyclic` uses a nested recursive visitor for case and artifact relationships. A valid chain longer than Python's recursion budget fails with `RecursionError`, making acceptance depend on interpreter depth rather than a lineage rule.

#### What to do

1. Replace the recursive traversal with an iterative graph traversal that preserves the current cycle semantics and useful error context.
2. Add one explicit, documented graph-validation work budget at the validation boundary; its exhausted state must be a controlled validation result rather than a recursion failure. Derive and document the policy from the supported ledger workload instead of scattering per-call literals.
3. Preserve deterministic behavior for both case and artifact edges, including the current handling of disconnected components.

Follow the pattern in: existing canonical validation and error construction in `lineage/model.py`.

#### Scope

- Files: `lineage/model.py`, the focused lineage validation tests under `tests/`
- New files: none expected
- Dependencies: external ownership gate for Flow-throughput Workstream D

#### Definition of Done

- [ ] A valid chain beyond 1,100 edges validates without `RecursionError`.
- [ ] **(orchestrator-only)** Flow-throughput Workstream D is integrated, or the orchestrator records an exclusive transfer of `lineage/model.py` and its graph-hardening tests before this attempt starts.
- [ ] A cycle at comparable depth is rejected with the normal controlled lineage-validation error.
- [ ] Exhausting the declared work budget produces a deterministic, documented validation result.
- [ ] Existing case and artifact cycle tests retain their semantics.
- [ ] Existing tests pass.
- [ ] New tests cover deep valid, deep cyclic, disconnected, and exhausted-budget graphs.
- [ ] Python formatting, linting, typing, and the lineage linter pass.

#### Edge cases

- An empty graph, a self-loop, several disconnected components, and a cycle encountered after a long acyclic prefix.

#### Test scenarios

- **Unit:** construct synthetic case and artifact edge chains above the former recursion boundary; assert valid and cyclic outcomes separately.
- **Integration:** run the normal lineage resolver/linter path over an admissible ledger fixture without changing its results.

#### Dependencies

- Blocked by: external ownership gate for Flow-throughput Workstream D
- Blocks: nothing

## Workstream B — Converter trust boundary

**Attempt:** `attempt_audit_v7_converter_safety_20260730`
**Hypothesis ID:** `hyp_1569f9deaec53001` — `sha256:1569f9deaec53001765ecf3bae2a73e477e07d686c1eed86c1eaf9f33655ef03`
**Root cause digest:** `sha256:da4f095655ea6b970eb86cc4267e517529306ff4c151ca15b6eac7c60bbc3a57`

**Hypothesis:** A shared converter boundary will reject escaping paths and stop untrusted input before it can exceed declared resource or lifecycle limits.

**Root cause:** Direct converter commands treat manifest paths and external document structure as trusted, so they bypass the root and resource controls that only refresh currently applies.

### IMPL-2: Contain every direct converter path

**Source:** `code-review-report-v7-reissued-art_code_review_v7_reissued_20260730.md`#2
**Case ID:** `case_bd403b3c771c7a4cbf14e380`
**Source artifact:** `art_code_review_v7_reissued_20260730` at `repo_claude_skills/toolkit@sha256:0b52f03ca39451f503feb87570b68f8c89f7bec31f38368eaa1b01bdef4355e0`
**Severity/Priority:** medium
**Workstream:** B — Converter trust boundary
**Model:** opus

#### Context

`refresh.js:relativePath` already contains a root-containment pattern, but direct converters accept manifest-controlled `dumpDir`, `pagesDir`, and frame identifiers before I/O or process creation. A manifest can therefore escape the prototype root through `..`, absolute paths, or separators in an identifier.

#### What to do

1. Extract one shared safe-relative-path policy for direct converter inputs; make its contract explicit for path values and identifier values.
2. Route `dump-frames.js`, `generate-fig.js`, and the equivalent direct conversion paths through it before file creation, deletion, or child-process arguments are formed.
3. Reject absolute paths, traversal outside the declared root, and identifiers containing path separators with actionable errors; do not normalize an invalid value into a different target.

Follow the pattern in: `design-prototype/tools/refresh.js:relativePath` for containment intent, generalized once rather than copied.

#### Scope

- Files: `design-prototype/tools/dump-frames.js`, `generate-fig.js`, `refresh.js`, directly affected converter helpers, and focused Node tests
- New files: one shared path-policy helper only if an existing common tool module cannot own the contract
- Dependencies: none

#### Definition of Done

- [ ] Every direct converter validates its manifest-derived destinations through the same containment policy before I/O or spawning.
- [ ] `../outside`, an absolute destination, `../pages`, and a frame ID such as `../x` are rejected without creating or addressing anything outside the prototype root.
- [ ] Valid nested relative destinations remain supported when they resolve inside the declared root.
- [ ] The policy's error shape is stable enough for CLI callers and tests to distinguish rejection from an ordinary conversion failure.
- [ ] Existing Node tests pass.
- [ ] New hermetic tests cover accepted, traversal, absolute, separator-bearing, and platform-separator inputs without invoking a real converter process.
- [ ] Node formatting and linting pass.

#### Edge cases

- Windows-style separators supplied on another platform, empty identifiers, symlink-like path components, and a path that starts inside but resolves outside the root.

#### Test scenarios

- **Unit:** feed the shared policy valid and invalid manifest values and identifiers; assert the resolved target or exact rejection class.
- **Integration:** inject filesystem and spawn seams into direct converters and prove invalid values never reach either seam.

#### Dependencies

- Blocked by: none
- Blocks: IMPL-4

### IMPL-3: Bound untrusted conversion input and output lifecycles

**Source:** `code-review-report-v7-reissued-art_code_review_v7_reissued_20260730.md`#3
**Case ID:** `case_c73eca0439ae92bebb6608f5`
**Source artifact:** `art_code_review_v7_reissued_20260730` at `repo_claude_skills/toolkit@sha256:0b52f03ca39451f503feb87570b68f8c89f7bec31f38368eaa1b01bdef4355e0`
**Severity/Priority:** medium
**Workstream:** B — Converter trust boundary
**Model:** opus

#### Context

`decode.js` accepts external `.fig` structure without input, decompression, node, depth, or traversal limits. `dump-dom.js` waits for fonts and page evaluation outside a bounded lifecycle, closes Chrome only on success, and writes final JSON directly. One hostile or stalled input can therefore consume unbounded resources, leak a browser, or leave partial output.

#### What to do

1. Establish one centrally named converter resource-budget contract for input bytes, decompressed output, graph nodes/depth/traversal, result size, and elapsed work; document the owner and operational rationale for each configured limit rather than introducing unrelated literals.
2. Apply the contract at streaming/decompression and DOM traversal boundaries, with deterministic rejection before an unbounded allocation or walk.
3. Make browser launch, font waiting, evaluation, and output promotion a bounded lifecycle: always close the browser, write to a temporary target, and atomically promote only a complete result.
4. Keep the existing successful conversion format stable unless a versioned compatibility decision is explicitly recorded.

Follow the pattern in: existing injected I/O and process seams in `design-prototype/tools/dump-frames.js`.

#### Scope

- Files: `design-prototype/tools/decode.js`, `dump-dom.js`, affected render/inspect helpers, shared converter policy helpers, and focused Node tests
- New files: a shared budget/lifecycle helper only when no current common module owns it
- Dependencies: none

#### Definition of Done

- [ ] Oversized, malformed, over-decompressed, over-deep, and over-wide input stops at a named budget boundary with a deterministic error.
- [ ] Font waiting and page evaluation cannot outlive the conversion deadline.
- [ ] A failing DOM dump closes the browser and leaves no promoted partial output; a successful dump promotes exactly one complete output.
- [ ] Existing valid fixtures still decode and render into the compatible expected form.
- [ ] Existing Node tests pass.
- [ ] New hostile and round-trip fixtures exercise every declared budget and the failure lifecycle without Chrome or a network service.
- [ ] Node formatting and linting pass.

#### Edge cases

- A compressed payload that expands late, a deeply nested valid-looking document, timeout during font readiness, timeout during evaluation, and failure during final promotion.

#### Test scenarios

- **Unit:** inject bounded streams, decompression output, DOM traversal, clock, browser, and filesystem seams; assert each boundary and cleanup path.
- **Integration:** run valid fixture decode/render/dump flows with fake dependencies and assert compatible output plus atomic promotion behavior.

#### Dependencies

- Blocked by: none
- Blocks: IMPL-4

## Workstream C — Executable quality and dependency policy

**Attempt:** `attempt_audit_v7_executable_quality_20260730`
**Hypothesis ID:** `hyp_5bad022ead07a7c1` — `sha256:5bad022ead07a7c1040dfe2b97da231ac64534082cb1c4af0a67873702de0a8b`
**Root cause digest:** `sha256:6a61afa4abcdbe39e6e405dfb1311a51626a7a2419350d738945cafa735b3cd3`

**Hypothesis:** Executable seams, hostile fixtures, and a CI audit policy will make conversion and dependency regressions observable before merge.

**Root cause:** The Node quality lane only checks a narrow existing test set and formatting, so conversion behavior and advisory changes have no enforced evidence boundary.

### IMPL-4: Put shipped executable behavior behind repeatable quality gates

**Source:** `code-review-report-v7-reissued-art_code_review_v7_reissued_20260730.md`#4
**Case ID:** `case_37b727a130acf90da45f57bf`
**Source artifact:** `art_code_review_v7_reissued_20260730` at `repo_claude_skills/toolkit@sha256:0b52f03ca39451f503feb87570b68f8c89f7bec31f38368eaa1b01bdef4355e0`
**Severity/Priority:** medium
**Workstream:** C — Executable quality and dependency policy
**Model:** opus

#### Context

The Node suite exercises comments, changelog, use cases, and frame queues, but not shipped conversion executables such as `decode`, `render`, `inspect`, `dump-dom`, and `generate-fig`. Existing changed-line coverage only governs `lineage/`; the terminal-continuation tooling has no equivalent executable evidence gate.

#### What to do

1. Add injectable seams where a shipped executable currently requires a real browser, process, filesystem, or external service, keeping production behavior intact.
2. Add hermetic Node fixture coverage for direct conversion and a Python test boundary for terminal-continuation tooling; cover normal, hostile, and cleanup paths introduced by this guide.
3. Extend CI with an executable-quality gate for the Node and terminal-continuation surfaces. Establish its threshold from a checked current baseline, keep the baseline and ratchet policy in repository configuration, and prevent a changed covered executable from silently lowering it.
4. Keep the suite runnable through the documented local commands without network, Chrome, or Firebase.

Follow the pattern in: `node:test` seams already used by `dump-frames.js` and `comments.js`, plus the repository's existing Python unittest lane.

#### Scope

- Files: `design-prototype/tools/package.json`, conversion-specific executable-quality tests, terminal-continuation quality tests only after Workstream G and the external gate, `.github/workflows/tests.yml`, and only the quality configuration required by the gate
- New files: deterministic fixtures or coverage configuration as required
- Dependencies: IMPL-2, IMPL-3

#### Definition of Done

- [ ] Every currently uncovered shipped conversion executable has a hermetic behavioral test seam and fixture covering its public path.
- [ ] **(orchestrator-only)** Flow-throughput Workstream F is integrated or its terminal-quality-test ownership is transferred, and this guide's Workstream G (IMPL-9 and IMPL-10) is merged before this card changes terminal-continuation quality tests.
- [ ] The CI gate measures the declared Node and terminal-continuation executable surfaces and rejects a changed surface that lowers its checked baseline.
- [ ] The baseline, scope, owner, and ratchet rule are recorded in versioned repository configuration; no unexplained percentage is introduced.
- [ ] Tests prove that no real browser, Firestore service, or network dependency is needed for local fixture runs.
- [ ] Existing tests pass.
- [ ] New tests cover normal conversion, malicious input rejection, resource cleanup, and terminal-continuation rendering/validation paths.
- [ ] Node and Python format, lint, type, and CI checks pass.

#### Edge cases

- A newly added executable, a changed executable outside a prior coverage list, a test seam accidentally falling through to a real dependency, and an intentionally excluded generated file.

#### Test scenarios

- **Unit:** execute each exposed converter with injected dependencies and assert output, rejection, and cleanup.
- **Integration:** run the documented Node and Python quality commands locally; in CI, verify the changed-surface coverage selection against fixture diffs.

#### Dependencies

- Blocked by: IMPL-2, IMPL-3, IMPL-9, IMPL-10, and the external ownership gate for Flow-throughput Workstream F
- Blocks: IMPL-8

### IMPL-8: Make dependency advisories an owned CI decision

**Source:** `code-review-report-v7-reissued-art_code_review_v7_reissued_20260730.md`#8
**Case ID:** `case_272b60f8dd01b11c5262b6ed`
**Source artifact:** `art_code_review_v7_reissued_20260730` at `repo_claude_skills/toolkit@sha256:0b52f03ca39451f503feb87570b68f8c89f7bec31f38368eaa1b01bdef4355e0`
**Severity/Priority:** medium
**Workstream:** C — Executable quality and dependency policy
**Model:** opus

#### Context

The current tool-quality workflow installs dependencies and runs tests, lint, and formatting, but has no audit policy. A clean local install reported eight moderate advisories, yet an offline planning environment cannot responsibly identify, accept, or remediate them.

#### What to do

1. Add a trusted-CI dependency-audit step whose machine-readable output is evaluated by a repository policy, not by ad hoc human reading of logs.
2. Define a bounded exception record for an advisory only when its identifier, affected package/path, reason, accountable owner, review date, and expiry are known; expired and unmatched exceptions must fail.
3. Use the first trusted audit result to choose remediation versus accepted exception. Do not pre-authorize the currently reported count or severity without those identifiers.
4. Keep the policy fixture-testable from normalized audit output so local tests remain network-independent.

Follow the pattern in: the existing `tool-quality` workflow as the single quality entry point.

#### Scope

- Files: `design-prototype/tools/package-lock.json`, `package.json`, `.github/workflows/tests.yml`, audit-policy configuration and fixtures, and focused Node/CI-policy tests
- New files: a versioned exception record and normalized audit fixtures if required
- Dependencies: IMPL-4

#### Definition of Done

- [ ] Trusted CI runs the dependency audit and fails every new advisory not covered by a current, matching exception or remediation.
- [ ] An exception record cannot omit the advisory identity, package/path, reason, owner, review date, or expiry; expiry causes a deterministic failure.
- [ ] **(orchestrator-only)** Run the first trusted-CI audit, retain its normalized output with the implementation evidence, and show that every present advisory is remediated or represented by an owned, expiring exception; do not substitute the offline planning count.
- [ ] Existing Node tests pass.
- [ ] New policy tests cover clean, accepted, expired, unmatched, and newly introduced advisory output without network access.
- [ ] Node formatting, linting, and CI checks pass.

#### Edge cases

- A transient audit-service failure, a lockfile change that introduces a new advisory, a package path that changes after an upgrade, and an exception that expires on the CI date.

#### Test scenarios

- **Unit:** evaluate normalized audit fixtures against the policy and assert accept/reject reason codes.
- **Integration:** run the workflow step in trusted CI with the locked dependency graph and preserve its machine-readable evidence.

#### Dependencies

- Blocked by: IMPL-4
- Blocks: nothing

## Workstream D — Bounded comment retrieval

**Attempt:** `attempt_audit_v7_comments_bounds_20260730`
**Hypothesis ID:** `hyp_20fdfa92165e373f` — `sha256:20fdfa92165e373f52e9958a5678c1353f96b5f90344ed0615bad3f264945af8`
**Root cause digest:** `sha256:d515cc7eb895d0d84b6e4663512dd929ee4c2eb5490dc400d3be21cbe48bc371`

**Hypothesis:** A bounded traversal contract with pagination, deadline, and explicit partial state will keep comment retrieval proportional to the operator’s chosen scope.

**Root cause:** The comment command limits concurrent detail fetches but has no limit on the total number of pages, messages, or elapsed work.

### IMPL-5: Bound comment-list traversal and represent partial results

**Source:** `code-review-report-v7-reissued-art_code_review_v7_reissued_20260730.md`#5
**Case ID:** `case_ef7dec4bfb8d0b108670a26a`
**Source artifact:** `art_code_review_v7_reissued_20260730` at `repo_claude_skills/toolkit@sha256:0b52f03ca39451f503feb87570b68f8c89f7bec31f38368eaa1b01bdef4355e0`
**Severity/Priority:** medium
**Workstream:** D — Bounded comment retrieval
**Model:** opus

#### Context

`comments.js:list` pages through every thread while `readThread` retrieves every message subcollection in full. Bounded concurrency prevents one fan-out pattern, but total pages, messages, memory use, and elapsed time remain unbounded.

#### What to do

1. Define one retrieval-scope contract covering thread count, message count, page work, deadline, and result accumulation; make defaults conservative and documented, with limits explicitly configurable by the operator.
2. Page message retrieval using the command's stable ordering, stop at a declared budget or deadline, and return a deterministic partial-result state with enough cursor/scope information to explain what was not retrieved.
3. Require an explicit exhaustive-export opt-in for unbounded traversal; never infer it from a large normal request.
4. Preserve current ordering and existing consumers' behavior for a fully completed result, while making incomplete output impossible to mistake for a complete export.

Follow the pattern in: the current stable thread pagination and injected Firebase seams in `design-prototype/tools/comments.js`.

#### Scope

- Files: `design-prototype/tools/comments.js` and focused comment-retrieval tests
- New files: deterministic pagination fixtures only if the existing test layout cannot own them
- Dependencies: none

#### Definition of Done

- [ ] Normal retrieval observes configured limits for threads, messages, pages, elapsed time, and buffered output.
- [ ] Message collections are paged using a stable cursor rather than read in full.
- [ ] A budget or deadline stop returns an explicit partial state, reason, and resume/scope information; it is not serialized as a complete export.
- [ ] Exhaustive retrieval requires an explicit operator opt-in and remains separately identifiable in output and logs.
- [ ] Existing Node tests pass.
- [ ] New hermetic tests cover page boundaries, message boundaries, deadline, empty threads, partial output, resume data, and exhaustive opt-in.
- [ ] Node formatting and linting pass.

#### Edge cases

- Equal `createdAt` values with document-ID tie breaks, a thread with no messages, a budget hit during a thread, and a deadline while details are in flight.

#### Test scenarios

- **Unit:** inject paged Firestore responses and a controllable clock; assert exact cursors, counts, partial markers, and ordering.
- **Integration:** execute `list` against a fake multi-page dataset and ensure no path makes an unbounded `.get()` call for messages.

#### Dependencies

- Blocked by: none
- Blocks: nothing

## Workstream E — Canonical review findings schema

**Attempt:** `attempt_audit_v7_review_schema_20260730`
**Hypothesis ID:** `hyp_18ecbc20cdfd36aa` — `sha256:18ecbc20cdfd36aad31a5de3d6237cc07fedb5d8dfd99922a34408ebabb93a27`
**Root cause digest:** `sha256:5d818c00208d8c6c851a40e1834c20959dec8b8374db42989ec0efccd3143b7d`

**Hypothesis:** One canonical findings-table template shared by full and delta reviews will make every future admitted report mechanically readable without weakening the parser.

**Root cause:** Review templates omit the required Type column while the parser correctly treats an Area-only table as ambiguous.

### IMPL-6: Align future full and delta review findings tables

**Source:** `code-review-report-v7-reissued-art_code_review_v7_reissued_20260730.md`#6
**Case ID:** `case_0dd1e35b506143d3b49f1a98`
**Source artifact:** `art_code_review_v7_reissued_20260730` at `repo_claude_skills/toolkit@sha256:0b52f03ca39451f503feb87570b68f8c89f7bec31f38368eaa1b01bdef4355e0`
**Severity/Priority:** medium
**Workstream:** E — Canonical review findings schema
**Model:** opus

#### Context

`lineage/findings_table.py` correctly refuses an Area-only table because it cannot infer the required finding type. The delta-review format prescribes that ambiguous shape, while full and delta reviews need future report-to-ingress and report-to-receipt parity.

#### What to do

1. Define and use one canonical future-review findings-table contract with explicit `Type`, `Severity`, `Location`, `Problem`, and `Recommendation` fields in both full and delta review entry points.
2. Make the review producer derive ingress/fingerprint inputs from that table and test the resulting artifact/receipt parity through the supported lineage path.
3. Keep `lineage/findings_table.py` strict and leave historical unreadable reports immutable; do not retrofit them or map `Area` to `Type` heuristically.
4. Keep `latest-changes-review` outside this graph-only contract unless a separately observed requirement changes its scope.

Follow the pattern in: `lineage/findings_table.py` parsing and the currently admitted review ingress contract.

#### Scope

- Files: `extended-code-review/SKILL.md`, `redo-code-review/SKILL.md`, review-format fixtures and parser/receipt parity tests
- New files: shared template/fixture only if the existing review references cannot be the canonical owner
- Dependencies: external ownership gate for Flow-throughput Workstream C

#### Definition of Done

- [ ] **(orchestrator-only)** Flow-throughput Workstream C is integrated, or the orchestrator records an exclusive transfer of the overlapping review-format files and tests before this attempt starts.
- [ ] Both future graph review templates emit the same explicit required findings fields.
- [ ] A representative full report and delta report parse into the expected finding values and produce matching ingress/fingerprint/receipt evidence.
- [ ] The parser still rejects an ambiguous Area-only table.
- [ ] Historical unreadable reports are neither rewritten nor used as parser compatibility fixtures.
- [ ] Existing tests pass.
- [ ] New tests cover full/delta parity, missing Type rejection, and receipt mapping.
- [ ] Documentation, Python formatting, linting, typing, and lineage linter pass.

#### Edge cases

- A blank findings table, a finding with a multi-area location, a missing required cell, and an old report with the superseded Area-only schema.

#### Test scenarios

- **Unit:** parse canonical full and delta fixtures; reject missing/ambiguous fields with stable diagnostics.
- **Integration:** admit fixture reports through the supported ingress path and compare table-derived fingerprint and receipt fields.

#### Dependencies

- Blocked by: external ownership gate for Flow-throughput Workstream C
- Blocks: nothing

## Workstream F — Validated implementation handoffs

**Attempt:** `attempt_audit_v7_handoff_contract_20260730`
**Hypothesis ID:** `hyp_7d9ab6314777daf7` — `sha256:7d9ab6314777daf73d4c5fbedcc3f582ba5e8a7417413cf7c1e03a17da42439d`
**Root cause digest:** `sha256:531e69a250951218db7e2fa70b2bee842154b301a2cca017b6b506df4ffa17c3`

**Hypothesis:** A versioned bounded handoff plus validator will reject reports that cannot prove their card, file, base, and ownership claims before orchestration consumes them.

**Root cause:** Free-form Markdown handoffs have no machine-checkable schema or adversarial fixtures, so malformed and out-of-scope claims reach merge coordination.

### IMPL-7: Validate bounded workstream handoffs before merge coordination

**Source:** `code-review-report-v7-reissued-art_code_review_v7_reissued_20260730.md`#7
**Case ID:** `case_e14a7b859b6d91f8e21b3477`
**Source artifact:** `art_code_review_v7_reissued_20260730` at `repo_claude_skills/toolkit@sha256:0b52f03ca39451f503feb87570b68f8c89f7bec31f38368eaa1b01bdef4355e0`
**Severity/Priority:** medium
**Workstream:** F — Validated implementation handoffs
**Model:** opus

#### Context

`start-impl/SKILL.md` relies on free-form Markdown handoffs. The current process cannot mechanically prove that reported cards, files, cross-file changes, base evidence, ownership claims, and out-of-scope statements correspond to the assigned workstream.

#### What to do

1. Specify a versioned, bounded structural handoff record with only the fields needed by the current orchestration contract: guide/card identities, base evidence, owned and cross-file scope, ownership result, required evidence, and declared exclusions.
2. Add a validator that compares the record to the guide and active ownership policy before a workstream result can enter merge coordination.
3. Reject malformed, stale-base, unknown-card, undeclared-file, missing cross-file, ownership-collision, and out-of-scope records with field-level retry guidance; do not silently repair them.
4. Preserve `BASE_OK` and the existing ownership rules as the authoritative policy rather than introducing a parallel merge protocol.

Follow the pattern in: current `start-impl` base and ownership evidence requirements.

#### Scope

- Files: `start-impl/SKILL.md`, only the handoff validator/fixtures/tests needed by the existing implementation workflow, and any directly coupled `impl-verify` contract tests
- New files: versioned handoff schema, validator, and deterministic fixtures as required
- Dependencies: external ownership gate for Flow-throughput Workstream E

#### Definition of Done

- [ ] **(orchestrator-only)** Flow-throughput Workstream E is integrated, or the orchestrator records an exclusive transfer of the overlapping handoff files and tests before this attempt starts.
- [ ] A handoff has a versioned bounded structure and validates its guide/card IDs, base proof, file scope, cross-file changes, owner claim, evidence, and exclusions.
- [ ] The orchestrator rejects invalid input before merge coordination and returns actionable retry diagnostics without mutating the report.
- [ ] `BASE_OK` and the current ownership policy remain the single source of truth.
- [ ] Existing tests pass.
- [ ] New deterministic fixtures cover valid, malformed, stale, unknown-card, out-of-scope, collision, and missing-evidence handoffs.
- [ ] Skill contract checks, Python formatting, linting, typing, and lineage linter pass.

#### Edge cases

- A valid card with an undeclared generated file, a stale base after another workstream merge, a cross-file fix without an ownership record, and a retry that changes only the invalid field.

#### Test scenarios

- **Unit:** validate each fixture and assert exact accepted/rejected state plus diagnostics.
- **Integration:** feed an accepted record through the existing worktree merge preparation and prove the same guide/ownership constraints are used.

#### Dependencies

- Blocked by: external ownership gate for Flow-throughput Workstream E
- Blocks: nothing

## Workstream G — Terminal continuation maintainability and Polish output

**Attempt:** `attempt_audit_v7_terminal_contract_20260730`
**Hypothesis ID:** `hyp_e19b0374f1fb83f7` — `sha256:e19b0374f1fb83f761ec42d00ea622b7de66568d521037db6682d609030f4ebf`
**Root cause digest:** `sha256:5733cadb97c15faaeb364c83a7585243093c27a487e5f79043a6abcfb429064c`

**Hypothesis:** Section-level validation, small route handlers, and rendered-language snapshots will keep terminal continuation changes reviewable and profile-compliant.

**Root cause:** The terminal contract concentrates validation and routing in monolithic functions while tests assert policy presence rather than the Polish text actually rendered.

### IMPL-9: Decompose terminal continuation validation and routing

**Source:** `code-review-report-v7-reissued-art_code_review_v7_reissued_20260730.md`#9
**Case ID:** `case_1781f212c61890ad646b9566`
**Source artifact:** `art_code_review_v7_reissued_20260730` at `repo_claude_skills/toolkit@sha256:0b52f03ca39451f503feb87570b68f8c89f7bec31f38368eaa1b01bdef4355e0`
**Severity/Priority:** low
**Workstream:** G — Terminal continuation maintainability and Polish output
**Model:** opus

#### Context

`brain-memory/tools/terminal_continuation.py` concentrates hundreds of lines of validation in `validate_terminal_facts` and routing in `route_terminal`. It is difficult to change a section safely without re-reading unrelated policy branches.

#### What to do

1. Split validation by the existing factual sections and make the top-level validator compose those focused validators without changing accepted payload semantics.
2. Replace monolithic routing branches with small route handlers or a decision table whose ordering, freshness boundary, and no-side-effect property remain explicit.
3. Keep `prepare_terminal_continuation` deterministic and preserve literal machine tokens, record shape, and writer boundary.
4. Add focused regression tests for each validation section and each route outcome before changing operator-facing language in IMPL-10.

Follow the pattern in: the current pure preparation function and its router/writer test suite.

#### Scope

- Files: `brain-memory/tools/terminal_continuation.py` and directly affected terminal-continuation tests; exclude `start-impl/SKILL.md`, every `*/SKILL.md`, terminal markers, and unrelated references from this card
- New files: focused validator/route modules only if that is the clearest way to keep imports and public entry points stable
- Dependencies: external ownership gate for Flow-throughput Workstream F

#### Definition of Done

- [ ] **(orchestrator-only)** Flow-throughput Workstream F is integrated, or the orchestrator records an exclusive transfer of the overlapping terminal files and tests before this attempt starts.
- [ ] Each existing terminal-facts section is validated by a focused unit with stable diagnostics, while top-level validation preserves the current contract.
- [ ] Route selection is represented by small explicit handlers or a decision table and remains pure until the separate writer invocation.
- [ ] Existing prepared-payload, freshness, recovery, and writer-boundary behavior remains deterministic.
- [ ] Existing tests pass.
- [ ] New tests cover valid/invalid data for each section, every route outcome, and no-write preparation.
- [ ] Python formatting, linting, typing, and terminal-continuation checks pass.

#### Edge cases

- Several invalid sections in one request, an unknown route state, a recovered one-head graph, and a preparation result that must not write memory.

#### Test scenarios

- **Unit:** validate each section independently and assert composed diagnostics; select route handlers from fixed fact fixtures.
- **Integration:** prepare a complete terminal continuation, compare stable fields to the pre-refactor fixture, then invoke the separate writer once.

#### Dependencies

- Blocked by: external ownership gate for Flow-throughput Workstream F
- Blocks: IMPL-10

### IMPL-10: Test the rendered Polish terminal contract

**Source:** `code-review-report-v7-reissued-art_code_review_v7_reissued_20260730.md`#10
**Case ID:** `case_da2118d7af4e1f97a89383af`
**Source artifact:** `art_code_review_v7_reissued_20260730` at `repo_claude_skills/toolkit@sha256:0b52f03ca39451f503feb87570b68f8c89f7bec31f38368eaa1b01bdef4355e0`
**Severity/Priority:** low
**Workstream:** G — Terminal continuation maintainability and Polish output
**Model:** opus

#### Context

The Polish output profile asks for natural Polish prose, yet rendered terminal handoffs and goal conditions include hybrids such as `bounded payload`, `graphu`, `sealed artifacts`, and `attempcie`. Existing tests verify policy text is present, not the prose users actually receive.

#### What to do

1. Replace hybrid prose in terminal-continuation rendering and the goal-loop reference with natural Polish terms, while retaining a deliberately documented whitelist for literal protocol identifiers and commands.
2. Make `references/polish-output-profile.md` state the rendering rule and whitelist clearly enough for a test to distinguish prose from required machine tokens.
3. Add snapshot or exact-render tests for representative generic handoff, guide handoff, and goal-condition output; assert natural Polish surrounding the required literal tokens.
4. Do not translate IDs, commands, artifact names, digests, or other literal protocol values.

Follow the pattern in: `brain-memory/tools/record-terminal-continuation.py:_generic_handoff` and the existing Polish-output profile.

#### Scope

- Files: `brain-memory/tools/record-terminal-continuation.py`, `references/goal-loop.md`, `references/polish-output-profile.md`, terminal output tests, and only the rendering helpers needed by those tests
- New files: stable rendered-output fixtures if current tests cannot own snapshots
- Dependencies: IMPL-9 and external ownership gate for Flow-throughput Workstream F

#### Definition of Done

- [ ] Operator-facing prose in representative terminal and goal outputs is natural Polish and contains no unapproved hybrid/calque form.
- [ ] A narrow whitelist preserves only literal protocol tokens that must remain unchanged; ordinary prose cannot use it as an escape hatch.
- [ ] Snapshot or exact-render tests exercise generic handoff, guide handoff, and goal conditions against the profile.
- [ ] IDs, command literals, artifact IDs, case IDs, and digests remain byte-for-byte stable.
- [ ] Existing tests pass.
- [ ] New tests fail on the known hybrid forms and pass on the corrected rendering.
- [ ] Reference, Python formatting, linting, typing, and terminal-continuation checks pass.

#### Edge cases

- A Polish sentence adjacent to a literal `/goal` command, plural forms around a case ID, a profile whitelist token inside prose, and an empty optional handoff section.

#### Test scenarios

- **Unit:** render each output variant from fixed facts and assert expected Polish fragments and invariant literal tokens.
- **Integration:** prepare then record a representative terminal continuation and compare its user-facing handoff to the approved snapshot.

#### Dependencies

- Blocked by: IMPL-9 and external ownership gate for Flow-throughput Workstream F
- Blocks: nothing

## New Patterns This Guide Introduces

| Pattern | Created by | Location | Used by |
|---------|------------|----------|---------|
| Depth-safe graph validation with explicit work accounting | IMPL-1 | lineage validation boundary | IMPL-1 |
| Shared converter trust and resource boundary | IMPL-2, IMPL-3 | prototype conversion tools | IMPL-2, IMPL-3, IMPL-4 |
| Executable-quality baseline and ratchet | IMPL-4 | Node, terminal tooling, CI | IMPL-4, IMPL-8 |
| Bounded retrieval result contract | IMPL-5 | comments command | IMPL-5 |
| Canonical graph-review findings table | IMPL-6 | full and delta review producers | IMPL-6 |
| Versioned validated workstream handoff | IMPL-7 | implementation orchestration | IMPL-7 |
| Sectional terminal routing and rendered-language snapshots | IMPL-9, IMPL-10 | terminal continuation and goal prose | IMPL-9, IMPL-10 |

## Execution plan

### Round 1 (parallel)

- **Agent 1 — Workstream B: Converter trust boundary** — IMPL-2, IMPL-3 — files: direct converter modules, shared converter policies, dedicated conversion tests — complexity: L — model: opus
- **Agent 2 — Workstream D: Bounded comment retrieval** — IMPL-5 — files: `design-prototype/tools/comments.js`, focused tests — complexity: M — model: opus

### Round 2 (after the named external ownership gate, parallel where its individual gate is satisfied)

- **Agent 3 — Workstream A: Iterative graph acyclicity** — IMPL-1 — requires: Flow-throughput Workstream D integrated or exclusive ownership transfer — complexity: M — model: opus
- **Agent 5 — Workstream E: Canonical review findings schema** — IMPL-6 — requires: Flow-throughput Workstream C integrated or exclusive ownership transfer — complexity: M — model: opus
- **Agent 6 — Workstream F: Validated implementation handoffs** — IMPL-7 — requires: Flow-throughput Workstream E integrated or exclusive ownership transfer — complexity: L — model: opus
- **Agent 7 — Workstream G: Terminal continuation maintainability and Polish output** — IMPL-9, IMPL-10 — requires: Flow-throughput Workstream F integrated or exclusive ownership transfer; execute IMPL-9 before IMPL-10 — complexity: L — model: opus

### Round 3 (after Round 1 and Workstream G)

- **Agent 8 — Workstream C: Executable quality and dependency policy** — IMPL-4, IMPL-8 — requires: IMPL-2 and IMPL-3 complete, Workstream G merged, plus Flow-throughput Workstream F integrated or exclusive transfer for terminal quality tests; execute IMPL-4 before IMPL-8 — complexity: L — model: opus

### Round 4 (sequential) — Integration

1. Confirm every external ownership gate and merge the completed workstreams without widening their assigned file scopes.
2. Run the repository's documented Python unittest, Ruff format/check, mypy, Python coverage, Node `npm ci && npm run test && npm run format:check && npm run lint`, and ShellCheck gates; run trusted-CI audit evidence for IMPL-8.
3. Run `python3 -B references/lineage-v4.py lint --root .`, preserve required records, and send the completed attempts to `impl-verify` rather than treating this plan as closure evidence.

| Round | Agents | Cards | Complexity | Model | Dependencies |
|-------|--------|-------|------------|-------|--------------|
| 1 | 2 parallel | IMPL-2, IMPL-3, IMPL-5 | L / M | opus | no shared files |
| 2 | up to 4 parallel | IMPL-1, IMPL-6, IMPL-7, IMPL-9–10 | M / M / L / L | opus | individual Flow-throughput ownership gates |
| 3 | 1 | IMPL-4, IMPL-8 | L | opus | Workstream B, Workstream G, and Flow-throughput Workstream F |
| 4 | 1 sequential | integration and evidence | L | opus | every completed workstream and required trusted-CI record |

## Next step facts and constraints

- The eligible normal-mode implementation input is guide artifact `art_audit_v7_remediation_plan_20260730`, once its `artifact_registered` event supplies the immutable content digest and both this guide and its source report are committed to a branch visible to worker worktrees.
- The selected case set is exactly the ten case IDs in the Lineage block; no Flow-throughput case is in scope.
- Excluded: `--goal`, opening cases from this guide, beginning an attempt before its external ownership gate, and treating a plan as verification or release evidence.
- Required implementation evidence includes each card's focused tests, full integration gates, the trusted-CI audit record for IMPL-8, and later independent `impl-verify` evidence.
