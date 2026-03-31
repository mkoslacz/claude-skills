# Quality Feedback Loop — Objective Tooling for LLM-Assisted Development

Shared reference for kickstart, learn-project, extended-code-review, redo-code-review, latest-changes-review, impl-verify, and start-impl.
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

### Tier 2 — Coverage Feedback (projects with >5 source files)

Gives the LLM **objective data** about which code paths are untested. Brak = medium finding in review.

| Tool | What it gives you | Per stack |
|------|-------------------|-----------|
| **Branch coverage** | Which code paths are untested | vitest/jest --coverage · pytest-cov · go test -cover · cargo-tarpaulin |
| **Diff coverage** | Are new/changed lines tested | diff-cover · jest --changedSince · custom script |

### Tier 3 — Deep Quality (mature/production projects, optional)

Mutation testing is the strongest signal but expensive to run and set up. Security and size tracking are complementary. Brak = low/informational finding.

| Tool | What it gives you | Per stack |
|------|-------------------|-----------|
| **Mutation testing** | Do tests catch real bugs, not just execute code | StrykerJS · mutmut · cargo-mutants · (Go: see note below) · PIT (Java/Kotlin) |
| **Security audit** | Known vulnerabilities in dependencies | npm audit · pip audit / safety · govulncheck · cargo audit |
| **Bundle/binary size** | Performance regression signal | size-limit · webpack-bundle-analyzer · go build size · cargo bloat |

> **Go mutation testing:** The ecosystem is immature — `go-mutesting` is abandoned (2020). `ooze` and `gremlins` exist but are experimental. Evaluate current state before committing to a tool. Coverage (tier 2) is the pragmatic ceiling for most Go projects.

---

## Fallback Hierarchy

Before running the feedback loop, determine what's available and act accordingly:

1. **Mutation + coverage exist** → run both (tier 3 project)
2. **Only coverage exists** → run coverage, skip mutation, note "mutation not configured" in report
3. **Neither exists** → skip quality gates entirely (tier 1 project)

---

## The Feedback Loop Pattern

```
per-change (fast tier — target <30s):
  → unit tests (pass/fail)
  → lint + typecheck
  → coverage on changed files (branch + diff)    [tier 2+]
  → mutation on changed files                    [tier 3 only, if configured]
  → synthesize feedback (structured, not raw logs)
  → LLM fixes specific gaps (max 2 retries)
  → stop: fast gates pass OR escalate to human

pre-merge / CI (full tier — target <10 min):
  → full test suite (unit + integration + e2e)
  → full mutation run (if tier 3)
  → stop: all gates pass OR block merge
```

If per-change run exceeds 1 minute — apply tiering and optimization (see "Test Suite Speed" below).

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

### Killing Surviving Mutants — Examples

A surviving mutant means the test executes the line but doesn't assert the semantics. Fix by asserting the **behavior change** the mutant introduces:

| Mutant | Survived because | Fix: assert that... |
|--------|-----------------|---------------------|
| `>` → `>=` in `if (amount > 0)` | Test never passes `amount = 0` | `calc(0)` returns the zero/error case, not the positive case |
| removed null check `if (x != null)` | Test never passes `x = null` | `fn(null)` throws / returns default, not NPE |
| `+` → `-` in `total = base + tax` | Test only checks non-zero result | `calc(100, 10)` equals exactly `110`, not just `> 0` |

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
# Mutation: ecosystem immature — see tier 3 note. If a tool is configured, use project scripts.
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

## Test Suite Speed — Tiering and Optimization

A slow test suite doesn't get run. Split early to keep the feedback loop usable.

**Trigger:** if running tests + coverage on changed files takes >1 minute, apply tiering.

| Tier | What's in it | Target | When to run |
|------|-------------|--------|-------------|
| **Fast** | Unit tests — no I/O, no DB, no network | <30s | Every code change (quality feedback loop) |
| **Full** | Integration, e2e, mutation | <10 min | Pre-merge / CI only |

The quality feedback loop in start-impl runs the **fast tier** after each card. The **full tier** runs once in the final check after all cards.

### If fast tier is still slow (>1 min)

Profile to find the culprits — one command per stack:
- **TS/JS (vitest):** `npx vitest run --reporter=verbose` — look at per-test timings in output
- **TS/JS (jest):** `npx jest --verbose 2>&1 | sort -t' ' -k3 -rn | head -20`
- **Python:** `pytest --durations=20`
- **Go:** `go test -v ./... 2>&1 | grep -E "^(PASS|FAIL|---)" | sort -rk3 | head -20`
- **Rust:** `cargo test -- --nocapture 2>&1 | grep " ok$" | sort -rk3 | head -20`

Identify the slowest 20% of tests. For each:
1. **Parallelize** — vitest threads, pytest-xdist `-n auto`, `go test -parallel N`
2. **Mock slow I/O** — replace real DB/network calls with in-memory doubles in unit tests
3. **Reduce fixture overhead** — shared setup (`beforeAll`) instead of per-test (`beforeEach`) where safe
4. **Move to full tier** — if a test genuinely requires real I/O, it belongs in integration, not unit

Max 2 optimization iterations. If fast tier still >1 min — accept and note in report.

**Hard rule:** never remove assertions to speed up a test. Speed gains from less coverage are not gains.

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

See `references/quality-setup.md` — install commands and script names per stack. Used by kickstart and learn-project only. For runtime commands (running coverage/mutation on specific files), see "Scoped Commands Per Stack" above.

---

## Policy Recommendations

Adapt thresholds to project context:

**Tier 2 (>5 source files):**

| Gate | Type | Threshold |
|------|------|-----------|
| All tests pass | Hard gate | 100% |
| Lint + typecheck pass | Hard gate | 0 errors |
| Diff coverage (changed files) | Soft gate | ≥ 90% |
| Branch coverage (changed files) | Soft gate | ≥ 80% |
| LLM retry iterations | Hard cap | max 2 |
| Production code unchanged | Hard rule | when task is "improve tests" |

**Tier 3 (mutation configured):**

| Gate | Type | Threshold |
|------|------|-----------|
| Mutation score (touched files) | Soft gate | ≥ 60% to start |

**Why coverage is a soft gate, not hard:** Hard-gating coverage incentivizes the LLM to write tests that execute lines without meaningful assertions. Use mutation score as the real quality signal — it tells you whether tests catch semantic changes, not just whether they run the code.

---

## Anti-Patterns

- **"Raise coverage to 90%"** as prompt → produces garbage tests that execute lines without asserting behavior
- **Feeding raw tool output** → eats context, worsens results. Always synthesize
- **No mutation testing in mature projects with existing coverage** → can't distinguish real tests from decorative ones
- **Letting LLM modify production code** during "improve tests" task → invalidates the measurement
- **One threshold for entire repo** → different modules have different risk profiles
- **Infinite retry loops** → 3rd+ iteration usually produces more smell than value
- **Coverage as KPI** → optimizing coverage number ≠ optimizing test quality. Optimize for: surviving mutants drop, diff branches covered, no new flaky tests
