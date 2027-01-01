# Code Review — 24 Areas

Shared reference for extended-code-review, redo-code-review, and latest-changes-review.
For each area: rate ✅ OK | ⚠️ needs improvement | ❌ problem. Provide location (file:line) and concrete fix.
- **Severity of a finding** = harm × whether it is reachable today. Harm that counts most: lost or wrong data, money, security, a false result someone acts on. ❌ critical: ordinary use today reaches that harm (an import silently drops orders). ⚠️ medium: it reaches a smaller or easily undone harm (a filter hides valid hits). 💡 low: the rest (untidy code, an input no run has met).
- **A latent case, or one of unknown frequency, is low.** Exception: it is medium when it would destroy stored data, lose money, breach security, or report a pass or a figure that is false. Say what makes it reachable. A grade that a check below states itself stays.

## Canonical cluster split

The parallel-execution split shared by the three review skills defaults to one agent per cluster:
`C1` covers areas `1, 2, 3, 9, 16` (structure, readability, complexity and bloat);
`C2` covers areas `5, 7, 8, 14, 15` (security, reliability, concurrency and data integrity);
`C3` covers areas `4, 6, 17` (performance, tests and the quality loop);
`C4` covers areas `10, 11, 12, 13` (configuration, DevOps, observability and dependencies);
and `C5` covers areas `18-24` (LLM/agentic).
A project with no AI components records `C5` as N/A and launches no C5 reviewer.
A modest AI component keeps one C5 reviewer when dispatching in parallel.
For extended and redo reviews, if the AI material exceeds roughly 150 KB across SKILL.md,
runbooks, templates and evals, or the repository is primarily prompts or skills with helper
tooling, dispatch two dedicated parallel reviewers at the C5 dispatch step:
`C5a` covers areas `18, 19, 20, 22` and `C5b` covers areas `21, 23, 24`.
Both receive the same C5-routed source set and original bytes. These names identify reviewer
assignments only. The canonical routes and FULL fallback still use C1 through C5.

## Code-lens source routing

This policy belongs only to extended, redo, and latest-changes code review. Vault review keeps its
own area files, and project discovery does not load a review checklist.

Before semantic review, inventory every selected source and retain one ephemeral row with
`source`, observed path/type/content signals, and a non-empty route drawn from `C1`–`C5` or
`FULL`. Multiple clusters are allowed. `FULL` means all five clusters, including an explicit N/A
decision where the project has no AI surface. The rows live only in the current run and its cost
evidence; never persist a routing registry, cache, manifest, or vendor matrix.

These rows are the route. A row is mechanical evidence about one source, never a semantic verdict,
and it never replaces the checklist coverage the cluster it names carries.

### The mechanical route plan

`tools/review_route_plan.py` is the one stateless, stdout-only planner shared by extended, redo,
and latest review. A protected caller supplies the exact current `expected_head`, complete
expected path set, per-source SHA-256, classification, and C1–C5/`FULL` assignment; the planner
recomputes the HEAD and every regular, contained source byte. `consumer` is `extended`, `redo`, or
`latest`; there is no `route` key, and a plan still carrying one is refused by name rather than
aliased to the surviving behaviour.

Its canonical JSON contains only source-to-cluster routes, digests, and byte accounting. It carries
no command, finding, clean/security, deduplication, root-cause, or lifecycle verdict. Every routed
consumer retains the complete original bytes for all `protected_reopen` paths, and the established
protected synthesis reopens them before it owns semantic meaning.

A structural error — an omitted or duplicate source, changed digest/head, retired route key,
malformed assignment, extra record, unsafe path, symlink, unreadable file, or unknown consumer —
**refuses** the plan. A refusal means the inventory is untrustworthy; only a row's classification
may expand it. The protected expected-path inventory remains independent; if invalid, incomplete,
or unavailable, the response is non-actionable rather than falsely partial.
A valid row classified `unknown`, `ambiguous`, or `sensitive` expands only that row to all five
clusters; safely covered rows keep their valid narrow assignments. `FULL` is losslessly C1 through
C5, never an omission.

- A source with no supported assignment, or whose signals leave its assignment unknown, takes
  `FULL`; it is never omitted or assigned by price.
- Ambiguity involving security/authentication/authorization/secrets, data/schema/migration, or
  build/CI/deploy/lockfile concerns also takes `FULL`, even when one cheaper cluster looks likely.
- A semantic worker opens the exact sources in its row and its assigned checklist sections. The
  protected synthesis at the resolved judgment floor reopens cross-cluster hotspots and owns
  findings, clean/security meaning, deduplication, root-cause claims, and the final report; an
  inline synthesis must meet that floor or be delegated.
- An optional economy pass may collect only inventory, metrics, exact observations, and candidate
  prior IDs. It emits no finding, clean/security verdict, deduplication, root-cause conclusion, or
  lifecycle decision. If its stable-protocol plus evidence cost does not show a same-run saving,
  keep one protected review.

---

## Core Areas (1-17)

### 1. Code Quality & Clean Code
- Idiomatic usage, language/framework conventions
- Naming — do names reveal intent
- **Repository-language boundary:** repository-facing code, identifiers,
  comments, docstrings, documentation, reports, tests and commits are English;
  product-language UI/CLI copy, localizations and fixtures asserting them are
  exempt. Apply `references/repo-language-policy.md`; classify the reader and
  behavior, never a language scan alone, and do not turn existing content into
  a mass-translation backlog.
- Dead code (local `ruff`/`vulture`/`knip`/`periphery`/`deadcode`), commented-out code, contextless TODOs
- **Comments explain "why", not "what."** Per source file, read the comment-to-code
  ratio and the longest contiguous comment block against the target repository's own
  median and own distribution — never an absolute ratio:
  `python3 <resolved-toolkit>/tools/review_evidence.py measure --root . --base <base> --head <head>`
  emits every changed source file's `comment_to_code`, `longest_comment_block`,
  `changed_comment_block` (the longest block among the added or edited comment lines) and
  `parser` (`python-tokenize` reads comments apart from strings; any other syntax is
  labelled `line-prefix-approximation`) beside `repository_distribution` medians and
  p90 over every tracked source at `head`. A file with no code lines has no ratio and
  is excluded from the median — never a division by zero. For each changed file's
  `changed_comment_block` past that repository's own tail (twice its median block length),
  report whether it explains why or restates what; a restated-what block is reported
  with the named function it should become, and a genuine why block past the threshold
  is reported as legitimate, not as a defect. Each such verdict is one
  `comment_decisions` row of the report's `## Diff review evidence` record, with that
  block's own `start` and `lines`; the longest block of the file, when older, takes none.
- Style consistency, magic numbers extracted to constants
- SOLID principles (apply proportionally to complexity — don't force patterns on simple code)
- Functions: single responsibility, few arguments (max 3), keep short (see area 16 for size flags)
- DRY with Rule of Three (premature abstraction > duplication)
- YAGNI — no code written "for the future"
- Composition over inheritance, Law of Demeter

### 2. Architecture & Design
- Separation of concerns, coupling vs cohesion
- Design patterns — appropriate use, no over-engineering
- Dependency Rule — dependencies point inward, domain doesn't depend on infrastructure
- Consistent abstraction levels within functions
- System boundaries and API contract readability

### 3. Duplication & Shared Mechanisms
- Repeated code, logic, configuration
- Copy-paste vs proper abstraction (Rule of Three applies)

### 4. Tests & Coverage
- Critical paths covered, test quality (behavior vs implementation testing)
- Edge cases, error paths, boundary conditions
- Test naming describes scenarios, test isolation; test monolith >800-1000 lines
- Test pyramid proportions: many unit, fewer integration, fewest E2E
- Flag missing layers or inverted pyramid (ice cream cone)
- Per-test duration distribution: mean, median, p90 deviants, and the tests consuming 80% of wall clock
- `untested-module inventory`: `zero_test_mentions` (`module_test_map`) as one `Class:` finding sweeping each untested path

### 5. Security
- Input validation, sanitization, injection attacks
- Auth/authz — correct placement and granularity
- Secret management (hardcoded keys, .env, vault)
- Dependency vulnerabilities (known CVEs)
- Rate limiting, CORS, CSP, security headers
- Untrusted deserialization

### 6. Performance
- Computational complexity (O(n^2) where O(n) suffices)
- N+1 queries, missing caching, unnecessary re-rendering
- Bundle/payload size, lazy loading, pagination
- Memory leaks, unclosed connections, hot path optimization
- Read and confirm or dismiss every `perf_hotspots` row in `loop_io`, `nested_loops`,
  `serial_external_loops` and `wrappers`; this packet never replaces the checklist. Never rate
  this area ✅ without reading `perf_hotspots` and the test suite's own timings.
- Check sequential external-call loops (subprocess, network, LLM, `await`) that could be batched
  or run concurrently.
- Check repeated file reads, parsing, regex compilation or Git/DB calls inside loops for missing
  memoisation or caching; check `O(n²)` scans and unindexed lookups.
- Check hot-path and test-suite 80/20 bottlenecks, plus unnecessary indirection that costs runtime
  and comprehension. A performance finding's expected effect is a structural count (calls,
  subprocesses, file reads, loop nesting), never wall-clock seconds.

### 7. Error Handling & Resilience
- Catching, logging, communicating errors
- Graceful degradation, retry logic, timeouts, circuit breakers
- Fail-fast with guard clauses
- Unified error hierarchy (no empty catch / silent failures)
- Error messages with context (what input, what operation, what state) — log/exception strings only; user-facing wording belongs to `/ux-review`, including a log string leaking into the UI

### 8. Defensive Coding — Loops, Freezes, Resource Exhaustion
- Every loop/recursion/retry: explicit stop condition + max iteration count + timeout
- Recursion depth bounded, async operations with timeouts
- Buffers/queues/collections with size limits (no unbounded growth)
- Graceful shutdown (SIGTERM handling), backpressure

### 9. Readability, Modularity & Maintainability
- Can a newcomer understand this in 15 minutes?
- `readability_outliers`: `max_nesting` >3, `param_count` >5, boolean flags, catch-all names; positive conditionals
- Clean interfaces: defined inputs/outputs, no unexpected side effects
- Consistent return types
- Separation of I/O from logic (functional core, imperative shell)
- Public APIs with types/schemas/validation at boundaries
- **Orienting documents (CLAUDE.md, README, docs/):** a line anchor, count, file size or duplicated passage that disagrees with the tree is a finding whose recommendation removes that content (name the symbol, drop the number); a test that reads repository Markdown is recommended only to bind a contract or safety table to code or configuration.

### 10. Configuration & Environments
- Hardcoded values vs env variables vs config files
- Dev/staging/prod differences handled
- Sensible defaults, configuration validation at startup (fail fast)
- Toolchain versions pinned exactly, not floored at a minimum — reproducible on another machine, lockfile actually used

### 11. DevOps & Deployment
- CI/CD handles changes, reversible migrations
- Rollback plan, health checks, readiness/liveness probes
- API versioning / breaking changes
- Versioning: a semver source, version and SHA visible to the user where the project type allows; then, if that source exists, a CHANGELOG.md whose latest entry matches the current version

### 12. Observability
- Structured logging with context and correct levels (no passwords/tokens/PII)
- Metrics for key operations, end-to-end tracing
- Alerting — will someone know when something is down
- Client-side failure reporting — uncaught exceptions, unhandled promise rejections and render failures swallowed by error boundaries reach a crash reporting tool (Sentry or equivalent), with a reference the user could quote attached; SDK initialized, release tagged, source maps uploaded, nothing dropped before it is sent

### 13. Dependency Management
- Freshness (not outdated/deprecated/unmaintained)
- Lockfile exists and committed
- No phantom dependencies, license compatibility
- No heavy library for simple task, installed dependency-audit tools

### 14. Concurrency & Thread Safety
- **Calls made under a held lock:** start from each lock the code takes, whatever the syntax, and
  look at the calls made before it is released. Open each called function, down to the last one:
  helpers that log, draw or notify count, and for a stored callback find what was stored and open
  that too. A call into the standard library or a dependency ends the walk unless it calls back
  into the project. It is a deadlock when the same thread takes that lock again (taking a reentrant
  lock again is correct), or when two locks are taken in opposite orders. In the rating of this
  area write where the calls end, one entry per lock, not per place that takes it; a lock with no
  call under it needs no entry. A lock whose calls were not opened is "not followed", never called
  careful or safe.
- Observer, subscription, timer, resource cleanup; retain cycles
- Shared mutable state protected (mutex, lock, atomic)
- Race conditions
- No fire-and-forget promises without error handling
- Connection pools with limits

### 15. Data Integrity
- Validation at system boundaries
- DB schema consistency with code/types
- Reversible migrations, idempotent operations; persisted data backward-compatible
- Related changes in one transaction

### 16. File Size & Bloat
- `file_sizes`: >1000 LOC always, one finding; >500 LOC with 2+ responsibilities or a type of 20+ exports/members, else justified indivisible; test monoliths
- Functions >50 lines: split
- Uncompiled conditional targets/flags
- Repo bloat (binaries, node_modules, build artifacts)
- Bundle size (full library imports vs tree-shakeable)
- **Skill-driven repositories:** run `python3 <resolved-toolkit>/tools/skill_payload_budget.py`; use
  its raw-byte result rather than a hand-maintained inventory. A hard-cap breach
  is a finding even when the report still completes.

### 17. Quality Feedback Loop
Tool-based quality signals, no LLM opinions. Apply proportionally to size (see `references/quality-feedback-loop.md`).

**Tier 1 (every project — a missing tool is graded by the severity scale at the top of this file):**
- The project's full gate: its real exit status, or "not run" and the actual reason; a smaller command never stands for it. If none, say so
- Lint + format configured and enforced (pre-commit or CI)
- Type checking works (if typed language)
- Build passes

- **`area-17-local-toolkit-medium`:** For local/internal script toolkits, missing lint or format
  automation rates medium unless it actively masks correctness or data-integrity failures.

**Tier 2 (projects with meaningful business logic — no measurement at all = medium, thresholds not configured = medium):**
- Branch coverage measured and reported
- Diff coverage gate on PR or pre-push; `whole-repo coverage` (bottom ten)

**Tier 3 (mature/production projects — absence = low):**
- Mutation testing available (at least an optional script)
- Security audit (npm/pip audit, govulncheck)
- Bundle/binary size tracking
- Automated accessibility check (axe, eslint-plugin-jsx-a11y or equivalent) wired into CI — UI projects only
- CI pipeline with full quality gates

---

## LLM / Agentic Areas (18-24)

Mark as N/A if the project has no LLM/AI components.

### 18. Prompt Quality
- Instruction clarity, prompt structure (system/user/assistant, separators, XML tags)
- Few-shot examples (present, helpful, unbiased)
- No redundant/contradictory instructions
- **`cross-file-contradiction-matrix`:** Compare SKILL.md, runbooks, templates, reviewer briefs
  and external overrides. Exercise behavior with an absent reference, unavailable vault and
  unavailable MCP independently. Test framing and confirmation bias with inputs that change the
  implied answer. Hold the underlying evidence fixed and flag verdicts that follow the framing.
  For each conflicting instruction, record both locations, the triggering input, which rule
  takes precedence and the observed behavior when a dependency is missing.
- Prompt injection defense (user input isolated from instructions)
- **Instruction footprint:** inspect the raw skill size with
  `<resolved-toolkit>/tools/skill_payload_budget.py` and the references the skill actually requires.
- **Spec architecture (for multi-agent pipelines):**
  - Monolithic spec file read by N agents? → should be split (each agent reads only its section)
  - Shared rules (taxonomy, language, formatting) in one place or duplicated across prompts? → duplication = drift risk
  - Each prompt self-contained vs requiring runtime file reads? Self-contained = fewer failure modes + faster
  - If shared files exist: are they minimal and precise (<50 lines), or bloated catch-alls?

### 19. Context Management
- Token budget consciously managed
- Truncation/summarization strategy
- Context prioritization (important info near the end)
- Prompt caching leveraged where possible
- **Dispatch evidence:** inspect the actual worker prompt or handoff at the call
  site. Do not infer a smaller worker prompt merely because Markdown was split.
- **Agent data flow audit (for multi-agent pipelines):**
  - For each agent: list files in Input section vs files actually referenced in prompt logic. "Ghost reads" (listed but unused) = wasted tokens
  - Orchestrator params vs step prompt params — do they match? (e.g., orchestrator passes OUTPUT_MAIN_PATH but prompt never uses it)
  - Does each agent read the minimum necessary? (e.g., validator doesn't need source book — model weights have it via title/author params)

### 20. Routing & Orchestration
- Model/agent/skill selection logic readable
- Fallback chains for non-response/refusal
- Agent loops with iteration limits and stop conditions; where the target starts agents or pays for calls, one total ceiling per run (agents or spend) and what happens at it.
- Complete context passed on handoff
- **`routing-collision-check`:** Use a decision table for every pair of declared routes. Check
  where their predicates overlap and verify that the explicit tie-breaker selects the intended
  route. A missing tie-breaker is a gap even when both routes have evals.
- Apply Area 21's `independent-auditor-check` when scripts miss semantic, framing or visual
  failures in high-stakes, multi-step or executive/rendered AI work.

### 21. Output Parsing & Validation
- Clearly defined response format (structured output)
- Resilient parsing (regex vs JSON vs XML)
- Output validated before downstream use
- Retry logic on malformed output with backoff
- Content filtering, safety checks, hallucination guardrails
- **`independent-auditor-check`:** For the work identified in Area 20, require zero parent
  history and direct inspection of the final artifact. Give the blind reader only the raw brief,
  the task question without an answer key and the final rendition. Require adversarial
  `attack_questions` beyond the author's evidence. FAIL blocks delivery. Set a hard limit of
  two to three rounds. Exempt simple deterministic one-shot tasks.

### 22. LLM Costs & Efficiency
- Model selection proportional to task complexity
- Token efficiency in prompts
- Batching and response caching
- Cost observability per feature/user/pipeline
- **Skill-dispatch cost:** treat raw skill bytes plus references actually loaded
  for the invocation as the cost signal; flag hard-cap breaches and duplicated
  mandatory payload.
- **Redundant reads across pipeline agents:** same file read by N agents where M < N actually use it. Trace orchestrator data flow to find waste
- **Oversized context:** agent reads 600-line file to extract 50 lines? → embed the relevant section or split the file

### 23. Evaluation & Response Quality
- **Activation, for skills or agents the host picks by their description (without any, N/A):** a
  repeatable test shows that a request in the user's own words, without the command name, starts the
  right one, and that a similar request not meant for it does not. A missing test is its own finding,
  separate from an uninstalled skill or a route with no eval: an eval that types the command shows
  that the skill runs, not that it starts. A skill meant to start only by its command is no gap.
- **`route-eval-coverage-matrix`:** Link each declared route to a runnable eval. List automated
  coverage separately from manual prompt packs, which cannot establish automated coverage.
  Audit grader falsifiability, drift from runbooks and duplication of deterministic validators.
- Quality metrics (accuracy, relevance, format compliance)
- Regression testing for prompt changes
- Golden dataset of input/output pairs

### 24. Output Language & Content Quality
- **Language rules explicit and enforceable:** if output is in a non-English language, do concrete rules say when English terms are allowed? (criteria, examples, whitelists)
- **Ponglish/Denglish/Franglais detection:** are validators checking for hybrid language patterns? (e.g., English roots with target-language endings, unnecessary English where native equivalent exists, calques)
- **Loanword policy:** is there a whitelist of accepted loanwords that don't need translation? Without one, agents either over-translate "startup" or leave "disruptive innovation" in Polish text
- **Validator coverage of language:** do fixer/validator agents have explicit language quality checks, or only format/structure checks?
- Mark as N/A if the project outputs only in the LLM's native language (English) or has no language constraints
