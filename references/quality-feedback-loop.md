# Quality Feedback Loop — Objective Tooling for LLM-Assisted Development

Shared reference for kickstart, learn-project, extended-code-review, and start-impl.
Describes how to set up **objective, tool-based quality feedback** in a project — signals that come from real tools, not LLM opinions.

---

## Tiered Tooling — Proportional to Project Size

Apply proportionally. A 200-line CLI doesn't need mutation testing. A 50-module production system does.

### Tier 1 — Fundamentals (always set up)

Every project, regardless of size. Brak = critical/high finding in review.

| Tool | What it gives you | Per stack |
|------|-------------------|-----------|
| **Tests** (pass/fail) | Basic correctness gate | vitest/jest · pytest · go test · cargo test |
| **Lint + format** | Consistency, catch bugs statically | eslint+prettier · ruff · golangci-lint+gofmt · clippy+rustfmt |
| **Type checking** | Type safety (typed languages only) | tsc --noEmit · mypy/pyright · go vet · (Rust: compiler) |
| **Build** | Does it compile/bundle | tsc/vite build · python -m compileall · go build · cargo build |

### Tier 2 — Quality Feedback (projects with >5 source files)

Gives the LLM **objective data** about test quality. Brak = medium finding in review.

| Tool | What it gives you | Per stack |
|------|-------------------|-----------|
| **Branch coverage** | Which code paths are untested | vitest/jest --coverage · pytest-cov · go test -cover · cargo-tarpaulin |
| **Diff coverage** | Are new/changed lines tested | diff-cover · jest --changedSince · custom script |
| **Mutation testing** | Do tests catch real bugs, not just execute code | StrykerJS · mutmut · go-mutesting · cargo-mutants |

### Tier 3 — Mature Projects (optional, informational)

For larger or production-critical projects. Brak = low/informational finding.

| Tool | What it gives you | Per stack |
|------|-------------------|-----------|
| **Security audit** | Known vulnerabilities in dependencies | npm audit · pip audit / safety · govulncheck · cargo audit |
| **Bundle/binary size** | Performance regression signal | size-limit · webpack-bundle-analyzer · go build size · cargo bloat |

---

## The Feedback Loop Pattern

```
code change
  → run tests (pass/fail)
  → run coverage (branch + diff on changed files)
  → run mutation testing (on touched files only)
  → run lint + typecheck
  → synthesize feedback (structured, not raw logs)
  → LLM fixes specific gaps (max 2 retries)
  → stop: all gates pass OR escalate to human
```

### How to Synthesize Feedback for LLM

Don't feed raw HTML reports or full logs. Build a short, structured summary:

```
Current status:
- Tests: 214 passed, 2 failed
- Diff coverage: 76% (target: 90%)
- Branch coverage in changed files:
  - src/billing/calc.ts: 54%
  - src/billing/rules.ts: 63%

Missing branches:
- calc.ts:81 → amount = 0
- calc.ts:96 → discountCode invalid
- rules.ts:44 → customerRegion null

Mutation survivors:
- calc.ts:81: changed `>` to `>=` survived
- rules.ts:44: removed null check survived

Lint/type errors:
- (list if any)
```

This gives the LLM: **where** the gap is, **what type** of gap, and enough context to fix it without guessing.

### Scoped Commands Per Stack

Always scope coverage and mutation to **changed/touched files only** — running on the full repo is too slow for the feedback loop.

**TypeScript / JavaScript:**
```bash
# Coverage on specific files (vitest)
npx vitest --coverage --reporter=json src/billing/calc.ts
# Coverage on specific files (jest)
npx jest --coverage --collectCoverageFrom='src/billing/calc.ts' -- src/billing/
# Mutation on specific files
npx stryker run --mutate 'src/billing/calc.ts'
```

**Python:**
```bash
# Coverage on specific module
pytest --cov=src/billing --cov-branch --cov-report=term-missing tests/test_billing.py
# Mutation on specific file
mutmut run --paths-to-mutate src/billing/calc.py
```

**Go:**
```bash
# Coverage on specific package
go test -coverprofile=cover.out -covermode=atomic ./internal/billing/...
go tool cover -func=cover.out
# Mutation on specific package
go-mutesting ./internal/billing/...
```

**Rust:**
```bash
# Coverage on specific file
cargo tarpaulin --files src/billing/calc.rs --branch
# Mutation on specific file
cargo mutants -f src/billing/calc.rs
```

**Adapt to your project:** these are examples. Use whatever script names the project defines (`test:coverage`, `test:mutation`, etc.) with file-scoping flags.

**Timeout guard:** If mutation testing takes >5 minutes on scoped files, abort and note in the report. The project likely needs mutation config tuning — timeout per mutant, exclude slow test suites, or reduce mutant operators.

### Signal Priority (highest ROI first)

1. **Missing branches** — most direct: "you didn't test this path"
2. **Surviving mutants** — most valuable: "test exists but doesn't catch semantic changes"
3. **Failed tests + assertion errors** — model misunderstood the contract
4. **Diff coverage per changed file** — keeps focus on the current change
5. **Lint/type errors** — easy wins, clear fixes

Lower ROI (don't feed to LLM unless specifically relevant):
- Global line coverage, total test count, snapshot count

---

## How to Detect Quality Scripts

Before running the feedback loop, check if the project has quality scripts. Look for these conventional names:

| Stack | Coverage script | Mutation script | Where to check |
|-------|----------------|-----------------|----------------|
| TS/JS | `test:coverage` | `test:mutation` | package.json `scripts` |
| Python | `test-coverage` | `test-mutation` | Makefile, pyproject.toml `[tool.taskipy.tasks]`, scripts/ |
| Go | `test-coverage` | `test-mutation` | Makefile, Taskfile |
| Rust | `test-coverage` | `test-mutation` | Makefile, Cargo aliases |
| Java/Kotlin | gradle `jacocoTestReport` | gradle `pitest` | build.gradle, pom.xml |

Also check CI config (`.github/workflows/`, `.gitlab-ci.yml`) — coverage/mutation may run in CI but not have a local script. If so, the CI commands show how to run them locally.

If neither local scripts nor CI config mention coverage/mutation — **quality scripts don't exist**. Skip quality gates.

---

## Setup Per Stack (Install)

Install commands and script names for initial project setup. Used by kickstart and learn-project. For runtime commands (running coverage/mutation on specific files), see "Scoped Commands Per Stack" above.

### TypeScript / JavaScript
```bash
# Tier 1
npm install -D vitest eslint prettier     # or jest
# Tier 2
npm install -D @stryker-mutator/core @stryker-mutator/vitest-runner  # or jest-runner
```
Scripts: `test`, `test:coverage` (vitest --coverage with branch thresholds), `test:mutation` (stryker run), `lint`, `typecheck` (tsc --noEmit)

### Python
```bash
# Tier 1
pip install pytest ruff mypy
# Tier 2
pip install pytest-cov mutmut
```
Scripts: `test`, `test-coverage` (pytest --cov --cov-branch --cov-fail-under), `test-mutation` (mutmut run), `lint`, `typecheck` (mypy)

### Go
```bash
# Tier 1: stdlib (go test, go vet, golangci-lint)
# Tier 2:
go install github.com/zimmski/go-mutesting/cmd/go-mutesting@latest
```
Scripts: `test`, `test-coverage` (go test -coverprofile -covermode=atomic), `test-mutation` (go-mutesting), `lint` (golangci-lint), `typecheck` (go vet)

### Rust
```bash
# Tier 1: cargo test, clippy, rustfmt (stdlib)
# Tier 2:
cargo install cargo-tarpaulin cargo-mutants
```
Scripts: `test`, `test-coverage` (cargo tarpaulin --branch), `test-mutation` (cargo mutants), `lint` (clippy + fmt --check)

### Java / Kotlin
Tier 1: JUnit + Gradle/Maven build · checkstyle/ktlint
Tier 2: JaCoCo (coverage, branches+lines) + PIT (mutation, runs only tests hitting mutated lines)
Configure in build.gradle / pom.xml.

---

## Policy Recommendations

Suggested defaults for **tier 2+ projects** (>5 source files). Adapt thresholds to project context:

| Gate | Type | Threshold |
|------|------|-----------|
| All tests pass | Hard gate | 100% |
| Lint + typecheck pass | Hard gate | 0 errors |
| Diff coverage (changed files) | Soft gate | ≥ 90% |
| Branch coverage (changed files) | Soft gate | ≥ 80% |
| Mutation score (touched files) | Soft gate | ≥ 60% to start |
| LLM retry iterations | Hard cap | max 2 |
| Production code unchanged | Hard rule | when task is "improve tests" |

**Why coverage is a soft gate, not hard:** Hard-gating coverage incentivizes the LLM to write tests that execute lines without meaningful assertions. Use mutation score as the real quality signal — it tells you whether tests catch semantic changes, not just whether they run the code.

---

## Anti-Patterns

- **"Raise coverage to 90%"** as prompt → produces garbage tests that execute lines without asserting behavior
- **Feeding raw tool output** → eats context, worsens results. Always synthesize
- **No mutation testing** → can't distinguish real tests from decorative ones
- **Letting LLM modify production code** during "improve tests" task → invalidates the measurement
- **One threshold for entire repo** → different modules have different risk profiles
- **Infinite retry loops** → 3rd+ iteration usually produces more smell than value
- **Coverage as KPI** → optimizing coverage number ≠ optimizing test quality. Optimize for: surviving mutants drop, diff branches covered, no new flaky tests
