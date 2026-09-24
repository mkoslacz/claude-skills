# Quality Feedback Loop — Objective Tooling for LLM-Assisted Development

Shared reference for kickstart, learn-project, extended-code-review, redo-code-review, latest-changes-review, impl-verify, and start-impl.
Describes how to set up **objective, tool-based quality feedback** in a project — signals that come from real tools, not LLM opinions.

> **TL;DR:** Tier 1 (tests, lint, build) — always. Tier 2 (branch coverage) — if meaningful business logic. Tier 3 (mutation, security, bundle size, a11y gate on UI projects) — mature projects only. Fast tier (<30s) runs per change, full tier (<10 min) runs pre-merge. Coverage is a soft gate — mutation score is the real quality signal. Fallback: mutation+coverage → coverage only → CI-only disclosure → skip.

---

## Tiered Tooling — Proportional to Project Size

Apply proportionally. A 200-line CLI doesn't need mutation testing. A 50-module production system does.

### Tier 1 — Fundamentals (always set up)

Every project, regardless of size. Brak = critical/high finding in review.

| Tool | What it gives you |
|------|-------------------|
| **Tests** (pass/fail) | Basic correctness gate |
| **Lint + format** | Consistency, catch bugs statically |
| **Type checking** | Type safety (typed languages only) |
| **Build** | Does it compile/bundle |

### Tier 2 — Coverage Feedback (projects with meaningful business logic)

When the project has business logic worth regression-testing — not just config files or thin wrappers. Brak = medium finding in review.

| Tool | What it gives you |
|------|-------------------|
| **Branch coverage** | Which code paths are untested |
| **Diff coverage** | Are new/changed lines tested |

### Tier 3 — Deep Quality (mature/production projects, optional)

Mutation testing is the strongest signal but expensive to run. Security and size tracking are complementary. Brak = low/informational finding.

| Tool | What it gives you |
|------|-------------------|
| **Mutation testing** | Do tests catch real bugs, not just execute code |
| **Security audit** | Known vulnerabilities in dependencies |
| **Bundle/binary size** | Performance regression signal |
| **Accessibility gate** (UI projects only) | Whether an a11y defect `/ux-review` found comes back |

> **Go mutation testing:** The ecosystem is immature — `go-mutesting` is abandoned (2020). `ooze` and `gremlins` exist but are experimental. Coverage (tier 2) is the pragmatic ceiling for most Go projects.

---

## Fallback Hierarchy

Before running the feedback loop, determine what's available and act accordingly:

1. **Mutation + coverage exist** → run both (tier 3 project)
2. **Only coverage exists** → run coverage, skip mutation, note "mutation not configured" in report
3. **Tests run in CI but cannot run here (`CI-only`)** → name the CI workflow file and job, disclose the local limit, claim no local test signal, and never file the ❌ critical no-test finding
4. **Neither exists** → skip quality gates entirely (tier 1 project)

`CI-only` can coexist with missing coverage: disclose the local limit instead of treating the suite as absent; the tooling branch still describes which deeper signals exist.

### No Tests Exist

If the project has zero tests (no test runner, no test files), quality gates can't run. This is distinct from "tests exist but coverage isn't configured" (tier 1).

A CI-only suite is a local-environment limit, never a "no test infrastructure" finding.

- **In kickstart / learn-project:** flag as critical gap; add test infrastructure setup as a priority
- **In start-impl:** the first card in the implementation should establish test infrastructure (runner, example test, CI hook) before any feature cards. Without this, no quality feedback loop is possible
- **In reviews:** flag as ❌ critical finding in Area 4 (Tests) — "no test infrastructure"

---

## Execution Ladder for Implementation Work

The same tool can be valid at different moments, but its scope is part of the
evidence. Start-impl and impl-verify use this one ladder:

1. Run targeted card tests in the worker that changed the card.
2. Run one affected-surface gate after the workstream or atomic round is merged.
3. Run cross-runtime or global gates only at finalization or at a declared
   cross-cutting boundary.

Coverage replaces an otherwise identical normal test command; do not run both
just to report two green lines. A workstream must not copy a global suite into
every card prompt. Record the exact command and result once in the implementation
report; reuse it only when code, dependencies, configuration, and environment are unchanged
(`references/protected-delivery-evidence.md` → `## Full-gate evidence`).

---

## The Feedback Loop Pattern

```
per-change (fast tier — target <30s):
  → unit tests (pass/fail)
  → lint + typecheck
  → coverage on changed files (branch + diff)    [tier 2+]
  → synthesize feedback (structured, not raw logs)
  → LLM fixes specific gaps (max 2 retries)
  → stop: fast gates pass OR escalate to human

pre-merge / final check (full tier — target <10 min):
  → full test suite (unit + integration + e2e)
  → full mutation run (if tier 3)
  → coverage on all changed files
  → stop: all gates pass OR block merge
```

**"Not raw logs" is about what reaches the model, not about what is kept.** The run's full output is still captured to a file outside the audited tree; the synthesis is what gets pasted into a prompt. Discarding the output rather than summarising it is what makes a one-in-seven failure unidentifiable.

**Mutation testing belongs in the full tier only** — even scoped to a few files, it typically takes 30-90 seconds minimum, which blows the fast tier budget. Run it once in the final check, not per-change.

**Always scope coverage and mutation to changed/touched files only** — running on the full repo is too slow for the feedback loop. Use file-scoping flags appropriate for the project's test runner.

If per-change run exceeds 1 minute — profile the slowest 20% of tests. Typical fixes: parallelize, mock slow I/O in unit tests, move genuinely slow tests to full tier. Max 2 optimization iterations; if still >1 min, accept and note in report. **Hard rule:** never remove assertions to speed up a test.

**Read the per-test duration distribution, not just the whole-run time.** The one-minute trigger
above is a whole-run threshold and answers a different question. Where the runner emits per-test
durations, report the mean and the median single-test time, the tests that deviate from the
distribution at a stated percentile (p90 or p80), and the test sets that consume 80% and 90% of
total wall clock. Where no machine-readable per-test duration source exists, name the absent source
and report the distribution as unmeasured — never estimate it, and never divide a module total by
its test count.

**A gate is only a gate if it is reproducible on another machine.** Before trusting a green run,
check that every toolchain the suite needs is pinned to an exact version rather than floored at a
minimum, that the install command the suite runs actually honours the lockfile rather than
resolving afresh, and that the CI image and the toolchain this repository documents locally agree.
A suite that is green on its author's host and red on a different host is a configuration defect,
not a broken change.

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

Mutation survivors (full tier only):
- calc.ts:81: changed `>` to `>=` survived
- rules.ts:44: removed null check survived

Lint/type errors:
- (list if any)
```

This gives the LLM: **where** the gap is, **what type** of gap, and enough context to fix it without guessing.

### Signal Priority (highest ROI first)

1. **Missing branches** — most direct: "you didn't test this path"
2. **Surviving mutants** — most valuable but full-tier only: "test exists but doesn't catch semantic changes"
3. **Failed tests + assertion errors** — model misunderstood the contract
4. **Diff coverage per changed file** — keeps focus on the current change
5. **Lint/type errors** — easy wins, clear fixes

Lower ROI (don't feed to LLM unless specifically relevant):
- Global line coverage, total test count, snapshot count

---

## How to Detect Quality Scripts

Check `package.json` scripts, `Makefile`, `pyproject.toml`, `build.gradle`, `Cargo.toml` aliases, and CI config (`.github/workflows/`, `.gitlab-ci.yml`) for coverage and mutation commands. If neither local scripts nor CI config mention coverage/mutation — **quality scripts don't exist**. Skip quality gates.

---

## Keep Generated Caches Outside the Audited Tree

Redirect lint, type-checker, coverage, and profiler caches outside the repository when practical. This keeps review diffs and `git status` clean. The exact flag and path depend on the project's tools and belong in that project's setup docs.

---

## Policy Guidance

Adapt thresholds to project context. These are starting points — set targets based on your project's baseline and aim for incremental improvement, not arbitrary numbers.

**Hard gates (always enforce):**

| Gate | Rule |
|------|------|
| All tests pass | 100% — no exceptions |
| Lint + typecheck pass | 0 errors |
| LLM retry iterations | max 2 per gap |
| Production code unchanged | when task is "improve tests" |

**Soft gates (adjust to project baseline):**

| Gate | Starting point | Rationale |
|------|---------------|-----------|
| Diff coverage (changed files) | ≥ 80-90% | New code should be well-tested; exact target depends on module risk |
| Branch coverage (changed files) | ≥ 70-80% | Lower than diff because existing code may have untested paths |
| Mutation score (full tier, touched files) | ≥ 60% | Mutation is harsh — 60% is a strong starting point |

**Why coverage is a soft gate, not hard:** Hard-gating coverage incentivizes writing tests that execute lines without meaningful assertions. Mutation score is the real quality signal — it tells you whether tests catch semantic changes, not just whether they run the code.

---

## Anti-Patterns

- **"Raise coverage to 90%"** as prompt → produces garbage tests that execute lines without asserting behavior
- **Feeding raw tool output** → eats context, worsens results. Always synthesize
- **No mutation testing in mature projects with existing coverage** → can't distinguish real tests from decorative ones
- **Letting LLM modify production code** during "improve tests" task → invalidates the measurement
- **One threshold for entire repo** → different modules have different risk profiles
- **Infinite retry loops** → 3rd+ iteration usually produces more smell than value
- **Coverage as KPI** → optimizing coverage number ≠ optimizing test quality. Optimize for: surviving mutants drop, diff branches covered, no new flaky tests
- **A path argument on an already-scoped type-checker/linter command** → overrides the project's configured file scope (e.g. a `files`/`include` setting) and surfaces out-of-scope pre-existing errors the gate excludes — a clean, correctly-scoped run reads as broken. Run the tool's documented bare form; a path argument is not a more-thorough version of it
