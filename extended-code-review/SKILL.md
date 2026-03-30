---
name: extended-code-review
description: >
  In-depth, multi-area code review of an entire project with an audit saved to file.
  Trigger when the user says: "extended code review", "full audit", "code review",
  "project audit", "review the project", "review the whole project",
  "przegląd kodu", "audyt projektu", "sprawdź projekt", "review całego projektu".
  The skill analyzes 22 areas covering quality, security, architecture, performance,
  error handling, observability, clean code, and more. The result is displayed
  to the user and saved in docs/audits/.
---

# Extended Code Review

Perform an in-depth review of this project. Analyze ALL source code — do not limit yourself to a handful of files. Read, grep, explore.

## PREPARATION

Before starting the review:

1. **Understand the project** — read the README, CLAUDE.md, package.json / pyproject.toml / Cargo.toml / go.mod or equivalent. Understand the tech stack, directory structure, and project purpose.
2. **Collect audit metadata** — run `git log -1 --format="%H %s" && git branch --show-current && date "+%Y-%m-%d %H:%M:%S"` to obtain the commit SHA, branch, and date.
3. **Determine the audit version** — check whether `docs/audits/` exists. Find the highest version number in `code-review-report-v*.md` files. Save the new audit as `v(N+1)`. If there are no previous audits, start from `v1`.
4. **Scan the entire codebase** — use `find`, `glob`, `grep` to build a complete picture of the project. Do not rely on guesswork.

---

## REVIEW AREAS

For each area:
- Rate: ✅ OK | ⚠️ needs improvement | ❌ problem
- Provide the location (file, line, section)
- Propose a concrete fix

---

### 1. Code Quality & Clean Code

Evaluate with reasonable judgment — do not demand a separate class for a single function, and do not force a design pattern on a 20-line utility. Apply the principles proportionally to the complexity at hand.

- Idiomatic usage and language/framework conventions
- Naming (variables, functions, classes, files) — do names reveal intent (Uncle Bob: "Use Intention-Revealing Names")
- Dead code, commented-out code, TODOs without context
- Comments — present where needed (and absent where not). Good code is self-documenting — comments should explain "why", not "what"
- Style consistency across the entire project
- Magic numbers and strings — extracted to constants with descriptive names
- Formatting — consistent indentation, whitespace, import ordering
- **SRP (Single Responsibility Principle)** — each class/module has one reason to change. But: do not split into micro-classes when the logic is simple and cohesive.
- **OCP (Open/Closed Principle)** — extensibility without modifying existing code. Apply when there are realistic extension scenarios, not prophylactically.
- **LSP (Liskov Substitution)** — subtypes must be interchangeable with their base types.
- **ISP (Interface Segregation)** — small, specialized interfaces instead of a single "god interface".
- **DIP (Dependency Inversion)** — depend on abstractions, not on concretions. Apply where there is a real need for swappability or testability.
- **Functions** — short (~20 lines as a guideline, not a dogma), do one thing, one level of abstraction, few arguments (max 3; above that, consider an object).
- **Boy Scout Rule** — is the code left in a better state than it was found.
- **Law of Demeter** — do objects talk only to their direct neighbors (no chains like `a.b.c.d()`).
- **DRY with moderation** — duplication is bad, but premature abstraction is worse. Rule of Three.
- **YAGNI** — is there code written "for the future" that will never be used.
- **Composition over Inheritance** — are inheritance hierarchies too deep (max 2-3 levels).

### 2. Architecture & Design

- Separation of concerns
- Coupling vs cohesion between modules
- Design patterns — appropriate use, no over-engineering
- Scalability — will it withstand a 10x growth
- System boundaries — are API contracts readable
- Dependency Rule (Clean Architecture) — dependencies point inward; the domain does not depend on infrastructure
- Abstraction layer — is it consistent (no mixing abstraction levels in one function)

### 3. Duplication & Shared Mechanisms

- Repeated code, logic, configuration
- Extraction into shared utils / helpers / middleware
- Copy-paste vs proper abstraction — but apply the Rule of Three: do not abstract after the first repetition

### 4. Tests & Coverage

- Are the critical paths covered
- Test quality — behavior vs implementation testing
- Edge cases, error paths, boundary conditions
- Missing tests — point out what should be covered
- Code testability — is it easy to test in isolation
- Test names — do they describe the scenario, not the implementation
- Test isolation — do tests not depend on each other or on external state
- **Test pyramid** — evaluate proportions and gaps:
  - **Unit** — is pure business logic (utils, domain, calculations, transformations) covered by unit tests. Are tests fast (<1s), isolated, no I/O.
  - **Integration** — are interactions between modules, with the database, APIs, and the file system tested. Do tests verify contracts between layers.
  - **E2E** — are key user flows covered by end-to-end tests. Do E2E tests not duplicate what unit/integration tests cover (anti-pattern: ice cream cone).
  - **Proportions** — is the pyramid healthy (many unit, fewer integration, fewest E2E), or inverted (ice cream cone / hourglass). Flag if an entire layer is missing.

### 5. Security

- Input validation, sanitization, injection attacks
- Authentication and authorization — correct placement, correct granularity
- Secret management (hardcoded keys, .env, vault)
- Dependency vulnerabilities (known CVEs)
- Rate limiting, abuse prevention
- CORS, CSP, security headers (if web)
- Deserialization — is untrusted data deserialized without validation

### 6. Performance

- Computational complexity — O(n^2) where O(n) would suffice
- N+1 queries, missing caching, unnecessary re-rendering
- Bundle / payload / response size
- Lazy loading, pagination, debouncing
- Memory leaks, unclosed connections
- Hot paths — is the most frequently executed code optimized

### 7. Error Handling & Resilience

- Error handling — catching, logging, communicating
- Graceful degradation vs crash
- Retry logic, timeouts, circuit breakers
- Edge cases: null, empty data, race conditions, concurrent access
- **Fail-fast** — are errors detected as early as possible, close to the source. Guard clauses at the beginning of functions instead of deep ifs.
- **Unified error flows** — is there a consistent hierarchy of error classes/types (e.g. `AppError > ValidationError, NotFoundError, AuthError`). Are errors not lost by empty catch / `.catch(() => {})`.
- **Visible error logging** — does EVERY catch log the error with context (what, where, what data). Are there no silent failures.
- **Error messages** — are they useful for debugging (contain context: what input, what operation, what state).

### 8. Defensive Coding — Loops, Freezes, Resource Exhaustion

- **Loops** — does EVERY loop (while, recursion, retry, agent loop) have:
  - An explicit stop condition
  - A maximum iteration count (hard limit)
  - A timeout as an additional safeguard
- **Recursion** — is depth bounded. Is there a risk of stack overflow.
- **Infinite loading / UI freezes** — do async operations have timeouts. Do loading states have a fallback after N seconds.
- **Resource exhaustion** — do buffers, queues, and collections have size limits. Is there no unbounded growth.
- **Watchdogs** — do long-running processes have a hang-detection mechanism.
- **Graceful shutdown** — do processes/servers properly release resources on shutdown (SIGTERM handling).
- **Backpressure** — can the producer not flood the consumer faster than it can process.

### 9. Readability, Modularity & Maintainability

- Can a newcomer understand this code in 15 minutes?
- Documentation (README, ADRs, runbooks, inline docs)
- Consistency with the rest of the codebase
- Cognitive complexity — are functions/classes not doing too much
- Nesting depth — max 2-3 levels. Deeper means extract or early return.
- Positive conditionals — prefer `if (isValid)` over `if (!isNotInvalid)`
- **Clean interfaces** — do functions have clearly defined inputs and outputs. No side effects where they are not expected.
- **Parameters** — do functions not accept too many arguments. No boolean flags changing behavior (anti-pattern: `doThing(data, true, false, true)`).
- **Return types** — are they consistent (do not return `null` in one place, `undefined` in another, `false` in a third for "no data").
- **Composability** — can small functions be composed into a pipeline. Is the output of one a natural input for the next.
- **Separation of I/O from logic** — is business logic separated from side effects (network, disk, DB). Functional core, imperative shell.
- **Contracts** — do public module APIs have defined types / schemas / validation at boundaries.

### 10. Configuration & Environments

- Hardcoded values vs env variables vs config files
- Feature flags, toggles
- Dev/staging/prod differences — are they handled
- Sensible defaults, fail-safe on missing configuration
- Configuration validation at startup — fail fast if a required config is missing

### 11. DevOps & Deployment

- CI/CD — will the pipeline handle this change
- Migrations — are they reversible
- Rollback plan — can you roll back without downtime
- Health checks, readiness/liveness probes
- API versioning / breaking changes

### 12. Observability

- Logging — structured, with context, correct level (do not log passwords, tokens, PII)
- Metrics — are key operations measured
- Tracing — end-to-end request tracking
- Alerting — will someone find out when something goes down

### 13. Dependency Management

- **Freshness** — are dependencies not outdated / deprecated / unmaintained
- **Lockfile** — does it exist and is it committed (package-lock.json, yarn.lock, Gemfile.lock, etc.)
- **Phantom dependencies** — does the code not import packages that are not in dependencies
- **Licenses** — does no dependency have a license incompatible with the project (GPL in an MIT project, etc.)
- **Size** — has a heavy library not been added for a simple task (moment.js for a single date format)
- **Security** — `npm audit` / `pip audit` / equivalent — known CVEs in dependencies

### 14. Concurrency & Thread Safety

- Shared mutable state — is it protected (mutex, lock, atomic)
- Race conditions — are read-modify-write operations atomic
- Deadlocks — are locks acquired in a consistent order
- Async/await — are there no fire-and-forget promises without error handling
- Connection pools — properly managed, with limits

### 15. Data Integrity

- Validation at system boundaries (API input, message queue, file upload)
- Consistency of DB schemas with code / types
- Migrations — are they reversible, do they not lose data
- Idempotency — can operations be safely retried
- Transactionality — are related changes in one transaction

### 16. File Size & Bloat

- **Giant files** — find files >500 lines of code (excluding tests) and assess whether they should be split. Files >1000 lines are almost always a red flag.
- **God classes / god modules** — does a single file not do everything. A file with 20+ exports/public functions is a signal.
- **Large functions** — functions >50 lines — flag with location and propose a split.
- **Repo bloat** — are there binaries, node_modules, build artifacts, or large assets in the repo that should be in LFS or a CDN.
- **Bundle size** (if frontend) — are entire libraries not imported for a single function (`import _ from 'lodash'` vs `import get from 'lodash/get'`).
- **Generated files** — are auto-generated files (protobuf, GraphQL codegen, migrations) not manually edited, and are they in .gitignore where appropriate.

---

## ADDITIONAL AREAS FOR LLM PIPELINES / AGENTIC SYSTEMS

If the project contains prompts, LLM chains, agents, or skills, also analyze the areas below. If the project has no LLM components, mark these sections as N/A.

### 17. Prompt Quality

- Instruction clarity — will the model receive an unambiguous task
- Prompt structure — system/user/assistant, separators, XML tags
- Few-shot examples — are they present, do they help, do they not introduce bias
- Redundant instructions — is the prompt not overloaded with contradictions
- Prompt injection defense — is user input isolated from instructions

### 18. Context Management

- Token budget — is the context window consciously managed
- Truncation/summarization strategy for long conversations
- Context prioritization — is the most important information near the end
- Context caching (prompt caching) — is it leveraged where possible

### 19. Routing & Orchestration

- Model / agent / skill selection logic — is it readable
- Fallback chains — what happens when the main model does not respond / refuses
- Agent loops — do they have iteration limits and stop conditions
- Handoff between agents — is context passed completely

### 20. Output Parsing & Validation

- Structured output — does the model have a clearly defined response format
- Parsing — regex vs JSON vs XML — is it resilient to format variations
- Validation — is the output checked before being used further in the pipeline
- Retry logic on malformed output — how many times, with what backoff
- Guardrails — content filtering, safety checks, hallucinations

### 21. LLM Costs & Efficiency

- Model selection — is an expensive model not used where a cheaper one would suffice
- Token efficiency — unnecessary tokens in prompts, verbose system prompts
- Batching — can requests be grouped
- Response caching — are repetitive queries not hitting the API every time
- Cost observability — are costs tracked per feature/user/pipeline

### 22. Evaluation & Response Quality

- Do evals exist (automated or manual)
- Quality metrics — accuracy, relevance, format compliance
- Regression testing — does a prompt change not break existing scenarios
- Golden dataset — is there a reference set of input/output pairs
- A/B testing — can prompt variants be compared

---

## RESULTS OUTPUT PROCEDURE

After completing the review:

1. Create the `docs/audits/` directory if it does not exist.
2. Save the full report to `docs/audits/code-review-report-v{N}.md` (where N is the next version number).
3. Display the full report to the user in chat.
4. At the end, provide the path to the saved file.

---

## RESPONSE FORMAT

The audit report must follow this structure:

```
# Code Review — Full Audit v{N}

## Audit Metadata
- **Date:** YYYY-MM-DD HH:MM:SS
- **Branch:** {branch name}
- **Commit:** {SHA} — {message}
- **Reviewer:** Claude (extended-code-review skill)

## Summary

3-5 sentences: what is good, what needs immediate attention, overall maturity assessment.

## Findings (sorted by severity)

| # | Area | Severity | Location | Problem | Recommendation |
|---|------|----------|----------|---------|----------------|
| 1 | ...  | ❌ crit. | file:line | ...    | ...            |
| 2 | ...  | ⚠️ med.  | file:line | ...    | ...            |
| 3 | ...  | 💡 low   | file:line | ...    | ...            |

## Details per Area

### 1. Code Quality & Clean Code — ✅/⚠️/❌
[details...]

### 2. Architecture & Design — ✅/⚠️/❌
[details...]

[...etc. for every area that has findings...]

## Quick Wins
3-5 changes to implement immediately with high impact.

## Strategic Recommendations
Larger changes requiring planning (refactor, migration, new tools).

## Technical Debt
Things that are not urgent now but will hurt in 3-6 months.

## Audit Statistics
- Files analyzed: N
- Findings: X critical, Y medium, Z low
- Areas ✅: [list]
- Areas ⚠️: [list]
- Areas ❌: [list]
```

---

## TIPS FOR THE REVIEWER

- **Be specific** — "file X, line Y, change Z to W". Do not write "consider improving error handling".
- **Prioritize** — not everything is critical. Focus on what actually hurts.
- **Pragmatism margin** — a 20-line util does not need a Strategy pattern. A one-off script does not need 100% test coverage. Match requirements to the size and maturity of the project.
- **Do not repeat yourself** — if the same problem appears in 10 places, mention it once with a list of locations.
- **Acknowledge good things** — if something is done well, say so. A review is not a list of complaints.
- **LLM sections (17-22)** — mark as N/A if the project has no LLM/AI components.
