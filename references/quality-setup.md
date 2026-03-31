# Quality Tooling Setup — Install Commands Per Stack

Used by kickstart and learn-project. For runtime commands (running coverage/mutation on specific files during the feedback loop), see `references/quality-feedback-loop.md` > Scoped Commands Per Stack.

---

### TypeScript / JavaScript
```bash
# Tier 1
npm install -D vitest eslint prettier     # or jest
# Tier 2 (coverage)
# vitest has built-in coverage via @vitest/coverage-v8 or @vitest/coverage-istanbul
npm install -D @vitest/coverage-v8        # or jest --coverage (built-in)
# Tier 3 (mutation)
npm install -D @stryker-mutator/core @stryker-mutator/vitest-runner  # or jest-runner
```
Scripts: `test`, `test:coverage` (vitest --coverage with branch thresholds), `test:mutation` (stryker run), `lint`, `typecheck` (tsc --noEmit)

### Python
```bash
# Tier 1
pip install pytest ruff mypy
# Tier 2 (coverage)
pip install pytest-cov
# Tier 3 (mutation)
pip install mutmut
```
Scripts: `test`, `test-coverage` (pytest --cov --cov-branch --cov-fail-under), `test-mutation` (mutmut run), `lint`, `typecheck` (mypy)

### Go
```bash
# Tier 1: stdlib (go test, go vet, golangci-lint)
# Tier 2 (coverage): built-in (go test -cover)
# Tier 3 (mutation): ecosystem immature — see quality-feedback-loop.md tier 3 note
```
Scripts: `test`, `test-coverage` (go test -coverprofile -covermode=atomic), `lint` (golangci-lint), `typecheck` (go vet)

### Rust
```bash
# Tier 1: cargo test, clippy, rustfmt (stdlib)
# Tier 2 (coverage)
cargo install cargo-tarpaulin
# Tier 3 (mutation)
cargo install cargo-mutants
```
Scripts: `test`, `test-coverage` (cargo tarpaulin --branch), `test-mutation` (cargo mutants), `lint` (clippy + fmt --check)

### Java / Kotlin
```bash
# Tier 1: JUnit + Gradle/Maven build · checkstyle/ktlint
# Tier 2 (coverage): JaCoCo — branches+lines
# Tier 3 (mutation): PIT — runs only tests hitting mutated lines
```
Scoped commands:
```bash
# Coverage on specific classes (Gradle + JaCoCo)
./gradlew test jacocoTestReport -Ptests.include='**/billing/**'
# Mutation on specific classes (Gradle + PIT)
./gradlew pitest --targetClasses 'com.example.billing.*' --targetTests 'com.example.billing.*'
# Maven equivalents
mvn test jacoco:report -Dtest='com.example.billing.*'
mvn pitest:mutationCoverage -DtargetClasses='com.example.billing.*'
```
Scripts: `test`, `jacocoTestReport` (coverage), `pitest` (mutation), `lint` (checkstyle/ktlint)
