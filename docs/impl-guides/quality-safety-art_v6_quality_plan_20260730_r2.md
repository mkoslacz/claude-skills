# Implementation Guide — Quality and safety remediation

- **Source:** `docs/audits/code-review-report-v6.md`
- **Generated:** 2026-07-30
- **Severity filter:** low
- **Toolkit version:** 1.30.0

## Lineage

- **Project:** `project_claude_skills` / `github.com/mkoslacz/claude-skills`; initiative `N/A`
- **Planning run / guide artifact:** `run_v6_quality_plan_20260730_r2` / `art_v6_quality_plan_20260730_r2`
- **Based on:** `art_code_review_v6_20260729`, digest `sha256:d8e59b1166dd33f722c8483585003cbb5acc793e9f41e07f18a0f13cdf133fcf`, produced by `run_code_review_v6_20260729` at `repo:github.com/mkoslacz/claude-skills@sha256:c32bf41e266623179862aada33ea78c09d7086502aaebd76222269eec92702d8:docs/audits/code-review-report-v6.md`. The source ref is carried forward for resolver legality; this planning run and guide bind that exact source snapshot. Preflight frontier: `evt_v6_quality_plan_run_20260730`.
- **Cases:** `case_c0b5e342e8f94fc702dce79f`, `case_32ca312635d8e3f046f777dc`, `case_bb05d9b203f3bc7a2c37fec9`, `case_8668c371a6820a9a9247a129`, `case_3ac8c2bf8dfd6fe0fc564164`, `case_ebbebf98fa9b6292612f12af`, `case_a9a6c1e8d8921b899ea757df`, `case_754bf3f3f9b6110bbd7dc777`, `case_2b0a334315563bb5a6d71c49`, and `case_1c6c1fc2e37a901cc1f1a28a` — each card below names one case; each workstream attempt scope is the union of its cards.
- **Authority:** this immutable plan is not an attempt, integration, verification, merge, deployment, or live proof.

## Semantic retrieval

- **Semantic summary:** Plans a separate quality foundation, a secure declarative stakeholder-comments boundary, bounded tooling, deterministic lineage admission, scalable changelog collection, and a Polish operational-output contract for the ten open v6 code-review cases; it specifies repair and test work only, not implementation or verification evidence.
- **Delivery state:** planned — this guide is not implementation, verification, merge, or deployment evidence.
- **Source provenance:** `docs/audits/code-review-report-v6.md` is the immutable source document at `sha256:c32bf41e266623179862aada33ea78c09d7086502aaebd76222269eec92702d8`; the planning run and guide preserve that exact source ref while the resolver verifies its carried-forward authority on the current graph frontier.
- **Retrieval terms:** Firebase comment configuration, cross-runtime comment pagination, CI behavioral gates, bounded MCP protocol, lineage admission truthfulness, scalable changelog, Polish operational profile.

## New Patterns This Guide Introduces

| Pattern | Created by | Location | Used by |
|---------|------------|----------|---------|
| Cross-runtime tool quality lane | IMPL-2 and IMPL-3 | `pyproject.toml`, `.github/workflows/tests.yml`, `design-prototype/tools/package.json` | IMPL-1, IMPL-4, IMPL-5, IMPL-8, IMPL-9 |
| Declarative comments configuration | IMPL-1 | prototype-root comments configuration plus `design-prototype/tools/comments.js` and `design-prototype/templates/proto-comments.js` | IMPL-4 and every comments CLI/browser consumer |
| Polish operational-output profile | IMPL-10 | `references/polish-output-profile.md` | `brain-memory/SKILL.md`, `references/goal-loop.md`, policy regression tests |

## Planning observations

No additional defect was observed while resolving this guide. An initial unregistered guide registration was refused with `GUIDE_SOURCE_REF_MISMATCH` because a guide and its planning run must bind the exact source ref; no guide artifact or case state was appended by that refusal. This revision uses the source ref and a fresh preflight on the resulting frontier.

## Workstream A — Cross-runtime quality foundation

**Attempt:** `attempt_v6_quality_foundation_20260730`  
**Hypothesis ID:** `hyp_e1950ec8ed2041c4` — `sha256:e1950ec8ed2041c425ff85d9c017be05b609bcba39bf5d1e37a4ffaa72bc18da`  
**Root cause digest:** `sha256:3a656b0db9fb9aed99cad1c799a7093a1559b47ea07fc39a851ba367834e3ddc`

**Hypothesis:** A single enforced quality lane that formats Python mechanically, type-checks the evaluator, bounds its MCP stream, and tests every shipped Node and Bash seam will turn advisory checks into repeatable release gates.

**Root cause:** Python and Node/Bash delivery paths evolved as separate local utilities, so formatter, type, resource-boundary, and behavioral checks are absent from the single CI contract.

### IMPL-2: Make Python formatting and evaluator typing release gates

**Source:** `docs/audits/code-review-report-v6.md`#2 — CR-A17  
**Case ID:** `case_32ca312635d8e3f046f777dc`  
**Source artifact:** `art_code_review_v6_20260729` at `sha256:c32bf41e266623179862aada33ea78c09d7086502aaebd76222269eec92702d8`  
**Severity/Priority:** High  
**Workstream:** A — Cross-runtime quality foundation  
**Model:** opus

#### Context

The current configuration runs Ruff checks but not `ruff format --check`, and configured mypy excludes `brain-memory/setup/retrieval-eval.py` despite that evaluator already containing reported type errors. This lets a broad mechanical formatting drift and a typed operational path pass CI without an enforceable quality boundary.

#### What to do

1. Make a standalone mechanical formatting change before functional changes, then make the repository formatter check part of the normal Python quality gate.
2. Expand the configured mypy scope to include the retrieval evaluator without turning an intentionally scoped configuration into an accidental whole-repository type-check.
3. Repair the evaluator annotations and values needed for that declared scope, coordinating the queue/stream changes with IMPL-9 rather than suppressing errors.
4. Wire the formatter and configured mypy commands into the GitHub workflow and the documented local gate sequence, with caches kept outside the snapshot-bearing tree.

Follow the pattern in: `CLAUDE.md` “Environment & Setup” for cache-redirection and `pyproject.toml` for the authoritative tool configuration.

#### Scope

- Files: `pyproject.toml`, `.github/workflows/tests.yml`, `CLAUDE.md`, `brain-memory/setup/retrieval-eval.py`
- New files: none expected
- Dependencies: existing Ruff and mypy development dependencies only

#### Definition of Done

- [ ] A mechanical formatting commit precedes functional changes, and `ruff format --check .` is a required CI gate.
- [ ] The configured mypy scope includes `brain-memory/setup/retrieval-eval.py` and finishes without suppression of the reported evaluator errors.
- [ ] The workflow and documented local commands execute the same formatter and type-check boundaries with generated caches outside the repository snapshot.
- [ ] **(record-required)** Paste the final `ruff format --check .` and configured mypy outputs, including their exit status, into the implementation evidence.
- [ ] Existing Python tests pass.
- [ ] New or revised tests cover the evaluator behavior changed by the type-safe implementation.
- [ ] Linting and CI pass.

#### Edge cases

- Keep test-only type noise outside the configured production scope unless a separate policy deliberately changes that boundary.
- Do not treat a formatter cache or a whole-tree mypy invocation as proof for the configured gate.

#### Test scenarios

- **Unit:** Run the configured mypy command against the evaluator after the reported return, bytes/text, and process-stream annotation paths are repaired.
- **Integration:** Run the local Python gate sequence with redirected cache paths and verify CI invokes the same commands.

#### Dependencies

- Blocked by: none
- Blocks: IMPL-1, IMPL-3, IMPL-4, IMPL-5, IMPL-8, IMPL-9

### IMPL-3: Establish behavioral Node and Bash quality gates

**Source:** `docs/audits/code-review-report-v6.md`#3 — CR-A04  
**Case ID:** `case_bb05d9b203f3bc7a2c37fec9`  
**Source artifact:** `art_code_review_v6_20260729` at `sha256:c32bf41e266623179862aada33ea78c09d7086502aaebd76222269eec92702d8`  
**Severity/Priority:** Medium  
**Workstream:** A — Cross-runtime quality foundation  
**Model:** opus

#### Context

The workflow currently validates only Python. The shipped Node tools are operational code with Firebase, browser, process, and Git seams, while shell setup scripts have no syntax/style gate. Existing Python source-text assertions cannot establish that those runtime behaviors remain safe.

#### What to do

1. Add a reproducible Node 22 tool-quality lane under `design-prototype/tools`, with a committed lockfile, `npm ci`, native behavioral tests, formatter checks, and linter checks scoped to that tool package.
2. Expose narrow test seams in the Node tools only where needed to fake Firebase, browser/chrome spawning, and Git execution; tests must stay hermetic and must not call live Firebase, Chrome, or network services.
3. Extend CI to run the Node lane alongside the Python lane and to run ShellCheck across tracked shell entry points and generated-hook templates that are shipped by the repository.
4. Make the commands discoverable in the local quality documentation without installing tool-package dependencies at repository root.

Follow the pattern in: `design-prototype/tools/package.json` for the package boundary and `tests/` for isolated fixture-driven behavior tests.

#### Scope

- Files: `design-prototype/tools/package.json`, its lockfile, `.github/workflows/tests.yml`, `CLAUDE.md`, relevant Node tool modules
- New files: Node test files and test fixtures under the tool package
- Dependencies: Node development dependencies inside `design-prototype/tools` only; CI ShellCheck action/package as appropriate

#### Definition of Done

- [ ] CI provisions Node 22, runs `npm ci` in the tool package, and executes its test, lint, and formatter-check scripts.
- [ ] The Node tests use fakes for Firebase, browser/process, and Git seams; no test relies on credentials, a live Firestore project, a real Chrome process, or external network access.
- [ ] ShellCheck covers all tracked shipped `.sh` files and fails on a newly introduced shell defect.
- [ ] The quality lane is capable of hosting the regression tests required by IMPL-1, IMPL-4, IMPL-5, and IMPL-8.
- [ ] **(record-required)** Paste the local Node test, lint, formatter, and ShellCheck command outputs into the implementation evidence.
- [ ] Existing Python tests pass.
- [ ] New behavioral tests cover the initially selected tool seams.
- [ ] Linting and CI pass.

#### Edge cases

- Do not move third-party runtime dependencies into the repository root merely to make CI convenient.
- Preserve the documented Node ≥22 floor and make a missing lockfile an explicit failure rather than silently using a mutable install.

#### Test scenarios

- **Unit:** Import each testable seam with a fake dependency and assert that no real child process or external API is invoked.
- **Integration:** In CI, run the complete Node package command sequence from a clean install and a ShellCheck scan of the tracked shell paths.

#### Dependencies

- Blocked by: IMPL-2
- Blocks: IMPL-1, IMPL-4, IMPL-5, IMPL-8

### IMPL-9: Bound retrieval-evaluator stdout before allocation

**Source:** `docs/audits/code-review-report-v6.md`#9 — CR-A08  
**Case ID:** `case_2b0a334315563bb5a6d71c49`  
**Source artifact:** `art_code_review_v6_20260729` at `sha256:c32bf41e266623179862aada33ea78c09d7086502aaebd76222269eec92702d8`  
**Severity/Priority:** Low  
**Workstream:** A — Cross-runtime quality foundation  
**Model:** opus

#### Context

`brain-memory/setup/retrieval-eval.py` bounds stderr but accepts unlimited stdout lines into an unbounded queue, and its current line-reading path can allocate an oversized line before any policy applies. A malformed or noisy configured MCP can therefore consume evaluator memory instead of ending as a controlled protocol failure.

#### What to do

1. Define named, documented bounds for pending stdout records and for the bytes permitted in one protocol line.
2. Replace the unbounded line acquisition path with a bounded reader that detects an oversized line before retaining its complete contents.
3. On either bound breach, terminate the child, drain/join reader resources, and return a deterministic protocol-level failure that identifies the breached bound without exposing unbounded output.
4. Align the result typing with IMPL-2 and preserve valid MCP transcript semantics, including the existing bounded stderr behavior.

Follow the pattern in: the evaluator’s existing bounded stderr path and its process-cleanup/failure reporting conventions.

#### Scope

- Files: `brain-memory/setup/retrieval-eval.py` and its focused tests
- New files: focused fake-process or fake-stream fixtures if needed
- Dependencies: no new runtime packages

#### Definition of Done

- [ ] Both the pending stdout queue and an individual stdout protocol line have explicit finite bounds.
- [ ] Oversized or excessive stdout fails before retaining unbounded input, terminates the child, and reports a stable named protocol failure.
- [ ] Valid bounded stdout still reaches the existing evaluator outcome path unchanged.
- [ ] Regression tests cover a line above the byte limit, a queue above its limit, a normal transcript, and cleanup after each failure.
- [ ] Existing Python tests pass.
- [ ] New tests cover the change.
- [ ] Linting and CI pass.

#### Edge cases

- A newline exactly at the configured byte boundary must be decided and tested explicitly.
- The failure path must not deadlock while a second stream or child exit callback is still active.

#### Test scenarios

- **Unit:** Feed controlled byte chunks through the stdout reader and assert the limit is checked before a full oversized string is built.
- **Integration:** Drive the evaluator through a fake MCP child that exceeds each bound and verify a non-hanging, named failure plus cleanup.

#### Dependencies

- Blocked by: IMPL-2
- Blocks: nothing

## Workstream B — Declarative, bounded comments integration

**Attempt:** `attempt_v6_comments_boundary_20260730`  
**Hypothesis ID:** `hyp_ccdba245c786f840` — `sha256:ccdba245c786f84038db4fa1b4019fc2bd75e87d0c94ab947147ce4394696a23`  
**Root cause digest:** `sha256:f3b3c8dfc20be2ce7fd362e3295df15f9152ad55e94c072df623b3745d2c7a69`

**Hypothesis:** Replacing executable comment configuration with one declarative contract and loading threads incrementally through bounded reads removes code execution from the credentialed CLI while keeping browser and CLI stores interoperable.

**Root cause:** The shared comments integration treats checkout-controlled JavaScript as configuration and materializes all threads and messages eagerly in both execution environments.

### IMPL-1: Replace executable comments configuration with a declarative contract

**Source:** `docs/audits/code-review-report-v6.md`#1 — CR-A05  
**Case ID:** `case_c0b5e342e8f94fc702dce79f`  
**Source artifact:** `art_code_review_v6_20260729` at `sha256:c32bf41e266623179862aada33ea78c09d7086502aaebd76222269eec92702d8`  
**Severity/Priority:** High  
**Workstream:** B — Declarative, bounded comments integration  
**Model:** opus

#### Context

`design-prototype/tools/comments.js` loads `comments.config.js` with `vm.runInNewContext` before it reads the Firebase service account. The template consumes a browser global from the same executable configuration contract. That means untrusted checkout content crosses a privileged process boundary as code instead of data.

#### What to do

1. Define one JSON/declarative comments configuration schema with explicit allowed fields, types, and required `prototypeId`/Firebase values.
2. Make the credentialed CLI parse and validate only that data contract; remove `vm` and every JavaScript-export/global fallback from its configuration path.
3. Update the browser/template integration to consume the same declarative values through an inert data transport or documented generated representation, without retaining an arbitrary-script compatibility path.
4. Update the example configuration and design-prototype documentation with a migration path, intentional invalid-config errors, and the existing opt-in/no-config behavior.
5. Add hermetic tests proving that a syntactically valid but malicious JavaScript payload is never evaluated and that valid declarative config continues to initialize the expected project/prototype values.

Follow the pattern in: `comments.config.example.js` only for the user-facing fields to preserve; use the JSON parsing and validation conventions already present in `comments.js` for data inputs.

#### Scope

- Files: `design-prototype/tools/comments.js`, `design-prototype/templates/proto-comments.js`, comments configuration example/template, `design-prototype/SKILL.md`, related tool documentation
- New files: declarative comments config example/schema and Node fixtures
- Dependencies: no new production packages

#### Definition of Done

- [ ] The privileged CLI never evaluates checkout-controlled configuration as JavaScript and no longer imports or uses `vm` for comments configuration.
- [ ] A single validated declarative schema is the source of truth for both browser and CLI configuration fields.
- [ ] Missing, malformed, unknown-field, and malicious legacy configuration follows a safe failure path without touching credentials or Firestore.
- [ ] The documented migration does not silently leave a browser user on the old executable configuration contract.
- [ ] Existing Python tests pass.
- [ ] New Node tests cover valid config, invalid schema, missing config, and a payload whose execution would be observable if evaluated.
- [ ] Linting and CI pass.

#### Edge cases

- Preserve the ordinary static-prototype experience when comments are not configured.
- Do not turn a credential, service-account path, or arbitrary nested object into browser-visible configuration.

#### Test scenarios

- **Unit:** Load valid and malformed declarative fixtures through the CLI parser and assert exact validation outcomes.
- **Integration:** Initialize the CLI/browser adapters with the same fixture and assert they derive the same prototype/Firebase identity without executing code.

#### Dependencies

- Blocked by: IMPL-3
- Blocks: IMPL-4

### IMPL-4: Page comment threads and load messages on demand

**Source:** `docs/audits/code-review-report-v6.md`#4 — CR-A06  
**Case ID:** `case_8668c371a6820a9a9247a129`  
**Source artifact:** `art_code_review_v6_20260729` at `sha256:c32bf41e266623179862aada33ea78c09d7086502aaebd76222269eec92702d8`  
**Severity/Priority:** Medium  
**Workstream:** B — Declarative, bounded comments integration  
**Model:** opus

#### Context

The CLI `createCommentsStore().list` reads every thread and then issues one message-subcollection read for every thread via an unbounded `Promise.all`. The browser `createFirebaseClient` repeats the pattern through `readThread` in both listing and subscription paths. Read volume, memory, and concurrent requests therefore grow with all comment history.

#### What to do

1. Define stable thread ordering and cursor-based page boundaries that avoid duplicate/gapped results when timestamps tie.
2. Make both stores fetch thread summaries by page and fetch message bodies only when a consumer needs a thread’s detail; preserve the public five-method store contract (`list`, `subscribe`, `add`, `reply`, `resolve`).
3. Bound all per-page message/detail work with a shared finite concurrency policy rather than all-thread `Promise.all`.
4. Keep CLI dump behavior complete and deterministically ordered by iterating pages safely, while the browser only materializes details requested by the visible/reviewed state.
5. Add fake-Firestore tests that assert page/cursor behavior, message-read timing, concurrency caps, subscription updates, and output ordering.

Follow the pattern in: `compareByTimestampThenId` in `comments.js` and the existing five-method adapter boundary in `proto-comments.js`.

#### Scope

- Files: `design-prototype/tools/comments.js`, `design-prototype/templates/proto-comments.js`, comments UI integration points
- New files: fake Firestore fixtures and Node behavior tests
- Dependencies: no new production packages

#### Definition of Done

- [ ] Thread list reads use a stable cursor/page contract and do not request every historical thread in one unbounded operation.
- [ ] Message subcollections are loaded on demand or in bounded page work; no list/subscription path issues one unconstrained concurrent fetch per historical thread.
- [ ] CLI dump retains complete, stable output semantics while operating through bounded pages.
- [ ] Browser subscription/update behavior remains correct when a thread changes while later pages have not been loaded.
- [ ] Existing Python tests pass.
- [ ] New Node tests prove the maximum concurrent detail reads, no eager historical message fetch during summary listing, cursor correctness for tied timestamps, and deterministic dump order.
- [ ] Linting and CI pass.

#### Edge cases

- A thread added at a page boundary or sharing its timestamp with another thread must be deterministic.
- Resolved threads and empty-message threads must retain their existing filtering/sorting semantics.

#### Test scenarios

- **Unit:** Use a fake collection with tied timestamps and more threads than one page to assert cursor and ordering behavior.
- **Integration:** Simulate a browser subscription and a CLI dump against paged fake Firestore data, recording read counts and peak concurrent message queries.

#### Dependencies

- Blocked by: IMPL-1
- Blocks: nothing

## Workstream C — Bounded frame dumping

**Attempt:** `attempt_v6_frame_dump_20260730`  
**Hypothesis ID:** `hyp_5b05eb46ac23c2ef` — `sha256:5b05eb46ac23c2ef8079e21d068561c0641df5129e00fa5d7c6aa139b011d840`  
**Root cause digest:** `sha256:5388dfdae06962bf902ef6276bea1a98685d08ffff1ef805c80f2bd68ca91f2d`

**Hypothesis:** Validating bounded frame-dump settings before spawn and treating child-process errors as cleanup-aware job failures keeps the queue finite under malformed settings and resource pressure.

**Root cause:** The frame dumper converts untrusted environment strings without a finite-integer guard and leaves the child error path outside its completion and cleanup protocol.

### IMPL-5: Validate and clean up frame-dump child jobs

**Source:** `docs/audits/code-review-report-v6.md`#5 — CR-A08  
**Case ID:** `case_3ac8c2bf8dfd6fe0fc564164`  
**Source artifact:** `art_code_review_v6_20260729` at `sha256:c32bf41e266623179862aada33ea78c09d7086502aaebd76222269eec92702d8`  
**Severity/Priority:** Medium  
**Workstream:** C — Bounded frame dumping  
**Model:** sonnet

#### Context

`design-prototype/tools/dump-frames.js` converts `JOBS` without validating a finite positive integer, so a nonnumeric value becomes `NaN` and defeats the scheduler comparison. It also does not route child-process `error` through the same timeout, completion, and temporary-resource cleanup path as normal exits.

#### What to do

1. Centralize parsing of `JOBS` and relevant timeout settings into an explicit finite, positive, capped configuration boundary before Chrome is spawned.
2. Reuse the repository’s existing positive-timeout validation style where it fits, but decide and document valid minimum/maximum values for frame dumping.
3. Route spawn errors, timeouts, close events, and cleanup through one settlement path that releases scheduler capacity exactly once and removes temporary artifacts.
4. Add hermetic tests using an injected/spied child-process seam so malformed environment values and spawn failures are tested without launching Chrome.

Follow the pattern in: `positiveTimeout` in `design-prototype/tools/refresh.js` for validated timeout input.

#### Scope

- Files: `design-prototype/tools/dump-frames.js` and its Node tests
- New files: fake child-process fixtures if needed
- Dependencies: no new production packages

#### Definition of Done

- [ ] Invalid, non-finite, zero, negative, and over-cap job/timeout values fail before a Chrome child is created.
- [ ] The configured concurrency is finite and never permits an unbounded spawn burst.
- [ ] Child `error`, timeout, and normal close settle a job once, release capacity once, and clean temporary resources.
- [ ] Existing Python tests pass.
- [ ] New Node tests cover invalid `JOBS`, invalid timeout, spawn `error`, timeout, and normal close without a real Chrome process.
- [ ] Linting and CI pass.

#### Edge cases

- A child error racing a close event must not double-clean or double-decrement the queue.
- A configuration failure must leave no browser or temporary directory to clean up.

#### Test scenarios

- **Unit:** Parse boundary values around each allowed numeric limit and assert no spawn call for invalid input.
- **Integration:** Drive a fake child through error/timeout/close races and verify bounded queue accounting plus cleanup observations.

#### Dependencies

- Blocked by: IMPL-3
- Blocks: nothing

## Workstream D — Scalable changelog generation

**Attempt:** `attempt_v6_changelog_scale_20260730`  
**Hypothesis ID:** `hyp_cf422489cd380e6c` — `sha256:cf422489cd380e6cf3b715f6d46d2362ae5c130e8869e060491d167bf5898647`  
**Root cause digest:** `sha256:4b13db12d8783a44c195b7d8e795fa9c1d3aea8cf705ad13a37d2a36d4906b58`

**Hypothesis:** Applying the changelog limit during batched history collection and deriving tag relationships once per run keeps output equivalent without work proportional to all history times all tags.

**Root cause:** The generator filters only after reading complete Git history and discovers nearest tags with repeated subprocess calls for each retained entry.

### IMPL-8: Batch changelog history and tag lookup

**Source:** `docs/audits/code-review-report-v6.md`#8 — CR-A06  
**Case ID:** `case_754bf3f3f9b6110bbd7dc777`  
**Source artifact:** `art_code_review_v6_20260729` at `sha256:c32bf41e266623179862aada33ea78c09d7086502aaebd76222269eec92702d8`  
**Severity/Priority:** Medium  
**Workstream:** D — Scalable changelog generation  
**Model:** sonnet

#### Context

`design-prototype/tools/build-changelog.js` reads a complete `git log --name-only` before applying its requested limit, then can invoke Git repeatedly while looking for a round/tag relation for each retained entry. The public limit therefore does not bound the work that dominates repositories with long history or many tags.

#### What to do

1. Move history limiting into the collection strategy so the tool does not materialize irrelevant complete history solely to discard it later.
2. Obtain the tag/round information once per generation and derive each entry’s relationship from an in-memory mapping rather than a subprocess nested in the retained-entry loop.
3. Preserve the current user-visible selection semantics: non-merge filtering, generated-path exclusion, ordering, round grouping, and the unreleased/no-tag path.
4. Isolate the Git execution seam for fixture-driven tests, including an asserted subprocess-call budget that grows with the intended batches rather than retained entries times tags.

Follow the pattern in: the current `loadEntries` and `closestRound` responsibilities, keeping the public CLI/output contract intact.

#### Scope

- Files: `design-prototype/tools/build-changelog.js` and its Node tests
- New files: fake Git fixtures/runner if needed
- Dependencies: no new production packages

#### Definition of Done

- [ ] A requested limit bounds the history collection work rather than only a final in-memory slice.
- [ ] Tag/round discovery is batched once per generation and is not repeated per emitted entry.
- [ ] Fixture output remains equivalent for merges, excluded generated changes, empty histories, no tags, and several round tags.
- [ ] A regression test asserts the bounded Git-call strategy for a long synthetic history/tag set.
- [ ] Existing Python tests pass.
- [ ] New Node tests cover the change.
- [ ] Linting and CI pass.

#### Edge cases

- A retained commit may have only excluded file changes after filtering; it must not consume a visible entry incorrectly.
- Tags that do not match the round convention and a repository with no tags must retain the existing fallback behavior.

#### Test scenarios

- **Unit:** Run the entry-selection and tag-mapping logic against fake Git responses with a known command-call log.
- **Integration:** Generate a changelog from a synthetic long history and compare the ordered emitted records with the pre-existing semantics while checking the call budget.

#### Dependencies

- Blocked by: IMPL-3
- Blocks: nothing

## Workstream E — Deterministic lineage ingress

**Attempt:** `attempt_v6_ingress_truth_20260730`  
**Hypothesis ID:** `hyp_4985c40ca61773da` — `sha256:4985c40ca61773da22fcb6a32285b17b1e097222801a056519c96486d81df540`  
**Root cause digest:** `sha256:e2049e12a197a1f9f40163ff4aafc4009beb6e35171dcfa0b366b75aff17f69e`

**Hypothesis:** Rejecting ambiguous fingerprint headers at the shared parser and reporting postflight persistence separately from health makes ingress refusal and retry behavior deterministic across ingestion routes.

**Root cause:** The findings parser permits duplicate field names to overwrite cells, while post-append failures are collapsed into the same false result as an absent write.

### IMPL-6: Reject ambiguous duplicate findings headers

**Source:** `docs/audits/code-review-report-v6.md`#6 — CR-A21  
**Case ID:** `case_ebbebf98fa9b6292612f12af`  
**Source artifact:** `art_code_review_v6_20260729` at `sha256:c32bf41e266623179862aada33ea78c09d7086502aaebd76222269eec92702d8`  
**Severity/Priority:** Medium  
**Workstream:** E — Deterministic lineage ingress  
**Model:** opus

#### Context

`lineage/findings_table.py` maps duplicate headings by position and then builds a row dictionary where the later value overwrites the earlier one. Required fingerprint fields can consequently be read from different physical cells by different consumers, allowing a case title and fingerprint to describe different input.

#### What to do

1. Treat a duplicate normalized required findings header as unreadable input at the shared table parser boundary, before fingerprinting or any ingress write is possible.
2. Preserve valid non-ambiguous table parsing and give callers the canonical `FINDINGS_DOCUMENT_COLUMNS_UNREADABLE` refusal rather than a partial/rewritten row.
3. Confirm every `ingest-findings` caller inherits the refusal through the existing CLI/ingress path without opening a case or appending an event.
4. Add parser and end-to-end admission tests for duplicated `Problem` and every other fingerprinted required column.

Follow the pattern in: the existing `_column_positions`/`_read_rows` validation flow and the derived-findings admission fixtures.

#### Scope

- Files: `lineage/findings_table.py`, relevant `lineage/cli.py` propagation only if needed, and lineage validation tests
- New files: duplicate-header fixture documents if useful
- Dependencies: no new packages

#### Definition of Done

- [ ] Any duplicate required fingerprint header is rejected as `FINDINGS_DOCUMENT_COLUMNS_UNREADABLE` before row normalization can overwrite a value.
- [ ] A valid table with unique required headers continues to produce the same normalized rows and fingerprints.
- [ ] `ingest-findings` on a duplicate-header artifact leaves the graph event and case counts unchanged.
- [ ] The linter/caller receives the canonical unreadable-columns result rather than a silently admitted case.
- [ ] Existing tests pass.
- [ ] New tests cover duplicates of each required header and the no-append/no-case admission invariant.
- [ ] Linting and CI pass.

#### Edge cases

- Normalization must catch headings that become equal only after the parser’s existing case/whitespace normalization.
- Duplicate optional columns must be handled deliberately and documented separately from required fingerprint fields.

#### Test scenarios

- **Unit:** Parse fixtures with each duplicated required heading and assert the exact refusal code.
- **Integration:** Invoke `ingest-findings` against a temporary graph, compare event/case counts before and after, and confirm no partial mapping is returned.

#### Dependencies

- Blocked by: none
- Blocks: nothing

### IMPL-7: Report persisted ingress separately from postflight health

**Source:** `docs/audits/code-review-report-v6.md`#7 — CR-A07  
**Case ID:** `case_a9a6c1e8d8921b899ea757df`  
**Source artifact:** `art_code_review_v6_20260729` at `sha256:c32bf41e266623179862aada33ea78c09d7086502aaebd76222269eec92702d8`  
**Severity/Priority:** Medium  
**Workstream:** E — Deterministic lineage ingress  
**Model:** opus

#### Context

Non-bootstrap ingress functions write an event and then run postflight lint. If that later health check fails, the current result can report `appended: false` even though the append is durable. A caller can then retry an already-persisted write because it received the same outcome shape as a true refusal.

#### What to do

1. Make the ingress result state whether the write persisted independently from whether postflight health completed, including the persisted event identity when it did.
2. Represent postflight degradation as a named, actionable health state/error without erasing the durable-write truth.
3. Apply the distinction consistently to non-bootstrap review, findings, and merged-review ingress routes.
4. Preserve bootstrap rollback semantics, where a write that is genuinely rolled back must still report no persistence.
5. Add fault-injection tests that fail lint after append, assert a truthful persisted outcome, and prove a retry does not duplicate the event/case.

Follow the pattern in: the non-bootstrap post-append branches in `lineage/ingress.py` and the existing append/CAS result contracts.

#### Scope

- Files: `lineage/ingress.py`, result/CLI serialization layers if needed, and lineage ingress tests
- New files: no production files expected; fault-injection fixtures as needed
- Dependencies: no new packages

#### Definition of Done

- [ ] After a durable non-bootstrap append, the result always reports persistence truthfully even if postflight lint is degraded.
- [ ] The postflight failure remains observable, named, and distinguishable from a refusal before append.
- [ ] Review, findings, and merged-review routes share the same truth/health semantics.
- [ ] Bootstrap rollback behavior remains distinguishable and reports no persisted event.
- [ ] Existing tests pass.
- [ ] New tests inject a post-append lint failure for each affected route, assert exactly one persisted event, and assert a safe retry cannot append a duplicate.
- [ ] Linting and CI pass.

#### Edge cases

- A process interrupted before append must not masquerade as a degraded-but-persisted outcome.
- A malformed result consumer must not be forced to infer persistence from a human-readable error string.

#### Test scenarios

- **Unit:** Patch the postflight linter to fail after a controlled append and assert the structured persistence/health fields.
- **Integration:** Retry each ingress command against the same temporary graph after injected postflight failure and verify graph counts/event identities remain stable.

#### Dependencies

- Blocked by: none
- Blocks: nothing

## Workstream F — Polish operational-output contract

**Attempt:** `attempt_v6_polish_output_20260730`  
**Hypothesis ID:** `hyp_965fc4a95fe1d742` — `sha256:965fc4a95fe1d7425dd7c907b9cbf54e0e028d7181b2e110d04d15fc31ab0a91`  
**Root cause digest:** `sha256:c557fe8522b5da4156a5702593b0c3cae55adff9c46f585b91f8a42a92e3159c`

**Hypothesis:** A shared Polish-output profile cited by the two Polish operational surfaces and pinned by a focused contract test will make language-quality boundaries repeatable without translating repository engineering prose.

**Root cause:** The toolkit has an English repository-language policy but only a generic instruction for intentional Polish operational output, so accepted and prohibited forms have no shared authority or regression guard.

### IMPL-10: Define and enforce the Polish operational-output profile

**Source:** `docs/audits/code-review-report-v6.md`#10 — CR-A24  
**Case ID:** `case_1c6c1fc2e37a901cc1f1a28a`  
**Source artifact:** `art_code_review_v6_20260729` at `sha256:c32bf41e266623179862aada33ea78c09d7086502aaebd76222269eec92702d8`  
**Severity/Priority:** Low  
**Workstream:** F — Polish operational-output contract  
**Model:** opus

#### Context

The repository policy correctly keeps repository-facing artifacts in English, but `brain-memory/SKILL.md` and `references/goal-loop.md` intentionally generate Polish operational material with only a generic language instruction. There is no shared authority for preserved IDs, accepted technical terms, prohibited hybrid wording, or a test that would catch a regression in that boundary.

#### What to do

1. Add a concise English-authored shared profile for intentional Polish operational output, with Polish examples where the rule requires them.
2. Define the boundary between Polish operator-facing text and English repository-facing content; preserve code identifiers, paths, commands, artifact IDs, and exact status values verbatim.
3. State accepted technical loanwords/terms, prohibited hybrid/calque patterns, and a practical review rule that does not demand mass translation of repository material.
4. Cite the profile from the brain-memory write instruction and the goal-loop condition template, then update the repository-language policy to point to the separate operational exception without weakening its English default.
5. Extend the language-policy test so it verifies the profile’s substantive anchors and each intended consumer, rather than letting a citation alone satisfy the contract.

Follow the pattern in: `references/repo-language-policy.md` section-boundary tests and `tests/test_repo_language_policy.py` helper that excludes a cross-reference from satisfying its own assertion.

#### Scope

- Files: `references/polish-output-profile.md`, `brain-memory/SKILL.md`, `references/goal-loop.md`, `references/repo-language-policy.md`, `tests/test_repo_language_policy.py`
- New files: `references/polish-output-profile.md`
- Dependencies: no new packages

#### Definition of Done

- [ ] The shared profile makes explicit, testable decisions for preserved identifiers, accepted technical vocabulary, prohibited hybrid/calque forms, and the repository/operational boundary.
- [ ] Brain-memory and goal-loop cite and apply the same profile at their Polish-output instructions.
- [ ] The English repository-facing default remains intact and no bulk translation is implied.
- [ ] The regression test proves substantive profile content and consumer coverage, not mere citation presence.
- [ ] Existing tests pass.
- [ ] New tests cover the profile contract.
- [ ] Linting and CI pass.

#### Edge cases

- A Polish user-facing string in a product test is not the same thing as an operational session record.
- English product names, commands, identifiers, opaque lineage IDs, and exact machine status values must remain stable even inside Polish prose.

#### Test scenarios

- **Unit:** Assert the profile’s required sections/phrases through normalized semantic checks that exclude its own cross-reference.
- **Integration:** Read both consumer instructions and confirm they reference the profile while the repository-language default still scopes engineering artifacts to English.

#### Dependencies

- Blocked by: none
- Blocks: nothing

## Execution plan

### Round 1 (parallel)

- **Agent 1 — Workstream A: Cross-runtime quality foundation** — IMPL-2, IMPL-3, IMPL-9 — files: `pyproject.toml`, `.github/workflows/tests.yml`, `brain-memory/setup/retrieval-eval.py`, `design-prototype/tools/*` — complexity: L — model: opus
- **Agent 2 — Workstream E: Deterministic lineage ingress** — IMPL-6, IMPL-7 — files: `lineage/findings_table.py`, `lineage/ingress.py`, lineage tests — complexity: M — model: opus
- **Agent 3 — Workstream F: Polish operational-output contract** — IMPL-10 — files: `references/*`, `brain-memory/SKILL.md`, language-policy test — complexity: M — model: opus

### Round 2 (after Round 1)

- **Agent 4 — Workstream B: Declarative, bounded comments integration** — IMPL-1, IMPL-4 — requires: Workstream A — complexity: L — model: opus
- **Agent 5 — Workstream C: Bounded frame dumping** — IMPL-5 — requires: Workstream A — complexity: M — model: sonnet
- **Agent 6 — Workstream D: Scalable changelog generation** — IMPL-8 — requires: Workstream A — complexity: M — model: sonnet

### Round 3 (sequential) — Integration

Verify the merged quality gates and all Python/Node/Bash suites together; resolve tool-package and workflow conflicts; re-run the lineage linter from the integration checkout; preserve every implementation report and record evidence before handoff to `/impl-verify`.

| Round | Agents | Cards | Complexity | Model | Dependencies |
|-------|--------|-------|------------|-------|--------------|
| 1 | 3 parallel | IMPL-2, IMPL-3, IMPL-6, IMPL-7, IMPL-9, IMPL-10 | L / M | opus | none |
| 2 | 3 parallel | IMPL-1, IMPL-4, IMPL-5, IMPL-8 | L / M | opus, sonnet | Workstream A |
| 3 | 1 sequential | integration | M | opus | Rounds 1 and 2 |

## Next step

Review this guide, then start a fresh `/start-impl` session with `art_v6_quality_plan_20260730_r2`, its content digest from the future `artifact_registered` receipt, these ten exact case IDs, and the resolver’s current graph/code heads. This planning guide is not itself authority to implement, merge, or verify a case.
