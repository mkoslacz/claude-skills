# Code Review — 23 Areas

Shared reference for extended-code-review, redo-code-review, and latest-changes-review.
For each area: rate ✅ OK | ⚠️ needs improvement | ❌ problem. Provide location (file:line) and concrete fix.

---

## Core Areas (1-17)

### 1. Code Quality & Clean Code
- Idiomatic usage, language/framework conventions
- Naming — do names reveal intent
- Dead code, commented-out code, contextless TODOs
- Comments explain "why", not "what"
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
- Test naming describes scenarios, test isolation
- Test pyramid proportions: many unit, fewer integration, fewest E2E
- Flag missing layers or inverted pyramid (ice cream cone)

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

### 7. Error Handling & Resilience
- Catching, logging, communicating errors
- Graceful degradation, retry logic, timeouts, circuit breakers
- Fail-fast with guard clauses
- Unified error hierarchy (no empty catch / silent failures)
- Error messages with context (what input, what operation, what state)

### 8. Defensive Coding — Loops, Freezes, Resource Exhaustion
- Every loop/recursion/retry: explicit stop condition + max iteration count + timeout
- Recursion depth bounded, async operations with timeouts
- Buffers/queues/collections with size limits (no unbounded growth)
- Graceful shutdown (SIGTERM handling), backpressure

### 9. Readability, Modularity & Maintainability
- Can a newcomer understand this in 15 minutes?
- Nesting max 2-3 levels, positive conditionals
- Clean interfaces: defined inputs/outputs, no unexpected side effects
- No boolean flag parameters, consistent return types
- Separation of I/O from logic (functional core, imperative shell)
- Public APIs with types/schemas/validation at boundaries

### 10. Configuration & Environments
- Hardcoded values vs env variables vs config files
- Dev/staging/prod differences handled
- Sensible defaults, configuration validation at startup (fail fast)

### 11. DevOps & Deployment
- CI/CD handles changes, reversible migrations
- Rollback plan, health checks, readiness/liveness probes
- API versioning / breaking changes
- **Versioning policy exists** — semver source defined (package.json / pyproject.toml / version.txt / etc.), version+SHA visible to the user (UI footer, --version flag, API header, /health endpoint — whatever fits the project type). Missing policy = medium for libraries/APIs/products, low for utility scripts/prototypes/internal tools. Policy exists but version not displayed anywhere = low finding

### 12. Observability
- Structured logging with context and correct levels (no passwords/tokens/PII)
- Metrics for key operations, end-to-end tracing
- Alerting — will someone know when something is down

### 13. Dependency Management
- Freshness (not outdated/deprecated/unmaintained)
- Lockfile exists and committed
- No phantom dependencies, license compatibility
- No heavy library for simple task, security audit (npm/pip audit)

### 14. Concurrency & Thread Safety
- Shared mutable state protected (mutex, lock, atomic)
- Race conditions, deadlocks (consistent lock ordering)
- No fire-and-forget promises without error handling
- Connection pools with limits

### 15. Data Integrity
- Validation at system boundaries
- DB schema consistency with code/types
- Reversible migrations, idempotent operations
- Related changes in one transaction

### 16. File Size & Bloat
- Files >500 LOC (excl. tests): assess split. >1000 LOC: red flag
- God classes/modules (20+ exports = signal)
- Functions >50 lines: flag and propose split
- Repo bloat (binaries, node_modules, build artifacts)
- Bundle size (full library imports vs tree-shakeable)

### 17. Quality Feedback Loop
Objective, tool-based quality signals — not LLM opinions. Apply proportionally to project size (see `references/quality-feedback-loop.md`).

**Tier 1 (every project — brak = high finding):**
- Tests runnable with one command
- Lint + format configured and enforced (pre-commit or CI)
- Type checking works (if typed language)
- Build passes

**Tier 2 (projects with meaningful business logic — no measurement at all = high, thresholds not configured = medium):**
- Branch coverage measured and reported
- Diff coverage gate on PR or pre-push

**Tier 3 (mature/production projects — brak = low/informational):**
- Mutation testing available (at least an optional script)
- Security audit (npm/pip audit, govulncheck)
- Bundle/binary size tracking
- CI pipeline with full quality gates

---

## LLM / Agentic Areas (18-23)

Mark as N/A if the project has no LLM/AI components.

### 18. Prompt Quality
- Instruction clarity, prompt structure (system/user/assistant, separators, XML tags)
- Few-shot examples (present, helpful, unbiased)
- No redundant/contradictory instructions
- Prompt injection defense (user input isolated from instructions)

### 19. Context Management
- Token budget consciously managed
- Truncation/summarization strategy
- Context prioritization (important info near the end)
- Prompt caching leveraged where possible

### 20. Routing & Orchestration
- Model/agent/skill selection logic readable
- Fallback chains for non-response/refusal
- Agent loops with iteration limits and stop conditions
- Complete context passed on handoff

### 21. Output Parsing & Validation
- Clearly defined response format (structured output)
- Resilient parsing (regex vs JSON vs XML)
- Output validated before downstream use
- Retry logic on malformed output with backoff
- Content filtering, safety checks, hallucination guardrails

### 22. LLM Costs & Efficiency
- Model selection proportional to task complexity
- Token efficiency in prompts
- Batching and response caching
- Cost observability per feature/user/pipeline

### 23. Evaluation & Response Quality
- Automated or manual evals exist
- Quality metrics (accuracy, relevance, format compliance)
- Regression testing for prompt changes
- Golden dataset of input/output pairs
