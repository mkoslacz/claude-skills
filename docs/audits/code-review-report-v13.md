# Code Review — Full Audit v13

## Audit Metadata
- **Date:** 2026-08-16 21:46:00
- **Branch:** main
- **Commit:** d32ee93b78d50b11ef54f221be9556eacc5c55f5 — docs: measure outcome evidence repair
- **Reviewer:** Claude (extended-code-review skill)
- **Toolkit version:** 8.1.1

## Summary

This is a mature, unusually well-reasoned internal toolkit: 874 Python tests and 305 Node tests
pass, contracts are derived from artifacts rather than restated as literals, refusals are typed and
actionable, and the recorded design decisions in CLAUDE.md carry their measured rationale. Three
things need attention before it is pointed at repositories the operator did not write. The lossless
guard — the one executable every lifecycle skill runs *inside* the audited project — runs `git`
with that project's configuration live, so a target-controlled `core.fsmonitor` program executes
while the guard prints `ok` and exits 0; the identical class was fixed one day earlier in the
managed-probe module and never carried across. The same guard's Handoff parser recognises one of
CommonMark's three bullet markers, so a report written with `*` leaves the graph entirely and
`check` still exits 0 — silent, total loss in the component whose stated job is preventing loss.
And the enforcement surface has not kept up with the code: 3,276 of 4,522 measured statements carry
no coverage floor and 7,291 of 10,705 Python lines are outside the strict mypy gate, both of which
would cost one line each to close today. CI has never executed a job in 28 recorded runs, so none
of this is caught anywhere but locally.

Maturity: **production for its own repository, not yet for arbitrary third-party repositories.**

## Findings (sorted by severity)

| ID | Area | Severity | Location | Problem | Recommendation |
|----|------|----------|----------|---------|----------------|
| CR-01 | 5. Security | ❌ crit. | `references/finding_guard.py:1312` | `_git` builds every invocation as `["git", "-C", root, *args]` with the target repository's configuration fully live. `git status`/`diff`/`ls-files` all honour `core.fsmonitor`, which names an executable program. The skills run this guard inside the audited project (`review-cycle/SKILL.md:195`, `outcome-review/SKILL.md:91`), so opening a tampered checkout and running the toolkit's own mandated gate executes that repository's chosen program as the operator — silently, with exit 0. `references/scratch_workspace.py:136` already defines `_HOST_GIT_CONFIG = ("-c", "core.fsmonitor=false")` for exactly this reason. | Prepend `-c core.fsmonitor=false` to every `_git` invocation, matching the existing precedent byte-for-byte, and add the hostile-configuration case to `tests/test_foreign_repo_gate.py`, which has none. |
| CR-02 | 15. Data Integrity | ⚠️ med. | `references/finding_guard.py:79` | `HANDOFF_ITEM` accepts only the `-` bullet. CommonMark has three markers and renders them identically, so a Handoff written with `*` or `+` parses to an empty dict, `Artifact.active` is False, and the artifact is filtered out of the graph. `_parse_handoff`'s own diagnostic is gated on `if artifact.handoff and …`, so zero parsed fields skips the warning that exists for a partial Handoff. Measured: a report with two critical findings and a valid five-field `*` Handoff produced `ok (0 findings, 0 cards, 0 open)` and exit 0. | Widen to `^[-*+]\s+(Source\|Scope\|State\|Evidence\|Next):` — inert on the committed corpus — and add a test asserting a `*` Handoff activates. Optionally error when a `## Handoff` heading yields zero fields in a document that carries a `## Findings` table. |
| CR-03 | 17. Quality Feedback Loop | ⚠️ med. | `CLAUDE.md:220` | The published gate declares exactly two coverage floors, and both `--include=` patterns exclude the newest code by construction. `references/scratch_workspace.py` (1,737 statements, 79%) and `references/review-cycle-phase-contract.py` (1,539, 85%) are measured but consumed by nothing — 3,276 of 4,522 statements. The least-covered module is the one that runs `git clean -ffdx` and `worktree remove --force` against the operator's repository, and 114 of its 142 safety refusals never execute in the suite. | Add two floor lines at today's measured values to all four copies of the block (CLAUDE.md, AGENTS.md, README.md, `.github/workflows/tests.yml`), which `test_quality_gate_blocks_agree` already keeps in step. This is a ratchet, not a demand for 300 tests. |
| CR-04 | 17. Quality Feedback Loop | ⚠️ med. | `pyproject.toml:66` | `[tool.mypy] files = ["tools", "references/finding_guard.py"]` with `strict = true` reports success over 4 source files while the two largest modules — all of the ctypes/subprocess/Git and filesystem code — are never opened. Proved non-vacuous: injecting a return-type error into both modules leaves the documented gate green while a direct run reports 4 errors. Both modules pass `--strict` today, so the gate is being declined at zero cost. | Widen `files` to `["tools", "references"]` and pin the list with a `tomllib`-parsed assertion beside `test_coverage_source_pins_tools_and_references`, so the next module added cannot escape the same way. |
| CR-05 | 11. DevOps & Deployment | ⚠️ med. | `.github/workflows/tests.yml:17` | All 28 recorded Actions runs failed, each in 0 s creating zero jobs, so the workflow has never executed anywhere. CLAUDE.md attributes this to Actions billing on a private repository and records that confirming it needs `gh auth refresh -h github.com -s user`, which has still not been run. Meanwhile the Node gates and the Firestore Rules suites live only in that dead job, and `tests/test_managed_probe_entrypoint_contract.py` would fail 8 of 27 on `ubuntu-latest` for an unrelated, genuine reason (see `docs/audits/latest-changes-review-20260816-2146.md#LCR-11`). | Resolve the account-level cause, then re-derive the root cause in CLAUDE.md rather than inheriting the billing explanation. Until a job actually runs, treat "green local gates" as the only signal — which is what CLAUDE.md already says, and what this finding measures. |
| CR-06 | 18. Prompt Quality | ⚠️ med. | `CLAUDE.md:253`, `CLAUDE.md:464`, `README.md:173` | CLAUDE.md is injected as the binding instruction file for every session and three of its skill-payload statements are false against the tool. It records "one reviewed exemption … `design-prototype/SKILL.md` (39,579 B)" where the tool records two entries and measures 43,714 B; README.md repeats the single-exemption claim; and the gotcha asserting `vault-review/SKILL.md` "sits at 29,947 B … with no `TARGET_EXEMPTIONS` entry, so the next editorial line … fails outright" is false in both halves. An agent that trusts it will decline a legal edit. | Delete the numeric restatements and point at `tools/skill_payload_budget.py`, exactly as CLAUDE.md's own context-budget gotcha already resolved to do ("no byte figure is inlined here any more"). Remove the vault-review gotcha outright; its stated condition is no longer true. |
| CR-07 | 11. DevOps & Deployment | 💡 low | `.github/workflows/tests.yml:132` | The CI job runs six `npm run` gates; the block published in CLAUDE.md, AGENTS.md and README.md lists four. The two missing ones are `test:comments-anchor` and `test:comments-owner` — the emulator suites covering reviewer-domain admission and exact-owner-only deletion in the Firestore Rules `design-prototype` ships into an operator's prototype repository. A third script, `test:comments-domain`, is referenced by neither. `test_ci_runs_the_coverage_commands_the_docs_publish` cannot see this: its regex matches coverage steps only. | Add both gates (with their JDK precondition, as the Node 22 one is already spelled) to the mirrored block, decide whether `test:comments-domain` is live, and widen the guard to derive its subject set from every `run:` step in that job. |
| CR-08 | 6. Performance | 💡 low | `references/finding_guard.py:281` | `_read_markdown` runs the full CommonMark core pipeline and consumes exactly one thing: the `map` of block tokens in `QUOTED_BLOCKS`. The `inline` core rule therefore tokenizes every emphasis run, backtick span and link in 540 artifacts and the result is discarded. Measured over the tracked corpus: 21.63 s full pipeline vs 10.57 s with `inline` disabled, byte-identical `(lines, quoted)` output on all 540 files. The reader is called ~3.5× per artifact, and the guard runs at every lifecycle step. | Keep `_COMMONMARK` exactly as it is — a test pins it against the library preset — and add a second instance with the `inline` core rule disabled used only by `_read_markdown`, pinned by a corpus test asserting both produce identical output. |
| CR-09 | 7. Error Handling | 💡 low | `references/finding_guard.py:1311` | `_git`'s docstring promises a `CompletedProcess` or a timeout error *string* routed through the normal error channel, and an AST test enforces that every call site handles the `str`. But only `subprocess.TimeoutExpired` is caught, so a missing `git` binary escapes as a 20-line traceback ending in `FileNotFoundError`. It still fails closed with exit 1, so this is diagnosis, not a bypass — and it is exactly what a first-run operator on a minimal container hits. | Catch `OSError` alongside `TimeoutExpired` and return the same `str` channel. No call site changes and the AST invariant keeps holding. |
| CR-10 | 9. Readability & Maintainability | 💡 low | `tests/test_prototype_delivery_handoff_contract.py:481` | The test's only mechanism for selecting Node 22 is prepending `/opt/homebrew/opt/node@22/bin` to `PATH`. That directory does not exist on this checkout, so the prepend is a no-op and the subprocess ran under v26.0.0 — the major CLAUDE.md warns changes the `node --test` reporter contract. Nothing asserts which node it got. Line 496 then asserts the literal `# pass 15`, a count over a computed subject, which CLAUDE.md explicitly forbids. | Read `node --version` in the test and fail or skip with an explicit message when the major is wrong, matching `run-node-coverage.js`'s fail-closed shape. Replace `# pass 15` with `# fail 0` plus a non-zero pass count. |
| CR-11 | 1. Code Quality | 💡 low | `references/scratch_workspace.py:876`, `tools/probe_runner.py:342` | `_same_repository_lease` and `validate_spec_bytes` each appear exactly once in the whole repository — at their own `def` line. The first is the worse case: its docstring states a real safety intent about not treating a bad path as permission to reclaim a same-owner row, while the duplicate-owner counting in `_recover_stale_workspaces_locked` now does that inline with a bare `Lease.from_reason` that omits the repository check. A maintainer will believe a guard exists where there is none. | Delete both. If the repository check is the behaviour recovery should have, move it into the inline counting rather than leaving it stranded in an uncalled function. |

## Expected effects

| Finding | Observable | Read how | Value at emission |
|---|---|---|---|
| `docs/audits/code-review-report-v13.md#CR-01` | whether a target repository's configured `core.fsmonitor` program executes during a guard run | `bash -c 'D=$(mktemp -d); git init -q "$D/r"; git -C "$D/r" -c user.email=t@t -c user.name=t commit -q --allow-empty -m i; printf "#!/bin/sh\ntouch %s/RAN\nexit 1\n" "$D" > "$D/h.sh"; chmod +x "$D/h.sh"; git -C "$D/r" config core.fsmonitor "$D/h.sh"; python3 references/finding_guard.py check --root "$D/r" --base HEAD >/dev/null 2>&1; test -e "$D/RAN" && echo EXECUTED \|\| echo "not executed"; rm -rf "$D"'` | `EXECUTED` |
| `docs/audits/code-review-report-v13.md#CR-02` | whether a five-field Handoff written with each CommonMark bullet marker activates its artifact | `python3 -c "import sys,tempfile,pathlib;sys.path.insert(0,'references');import finding_guard as G;r=pathlib.Path(tempfile.mkdtemp());(r/'docs/audits').mkdir(parents=True);p=r/'docs/audits/r-v1.md';t='## Handoff\n{b} Source: x\n{b} Scope: CR-01\n{b} State: reviewed\n{b} Evidence: uncommitted\n{b} Next: none\n\n## Findings\n\n\| ID \| Sev \| Title \|\n\|---\|---\|---\|\n\| CR-01 \| critical \| x \|\n';[ (p.write_text(t.format(b=b)), print(b, G.parse_artifact(r,p).active)) for b in ('-','*','+') ]"` | `- True`, `* False`, `+ False` |
| `docs/audits/code-review-report-v13.md#CR-03` | coverage floor lines declared in the published gate block | `grep -c "coverage report --include" CLAUDE.md` | `2` |
| `docs/audits/code-review-report-v13.md#CR-04` | source files the strict mypy gate actually opens | `python3 -m mypy 2>&1 \| tail -1` | `Success: no issues found in 4 source files` |
| `docs/audits/code-review-report-v13.md#CR-05` | recorded CI runs that concluded successfully | `gh run list --limit 40 --json conclusion \| python3 -c "import sys,json;d=json.load(sys.stdin);print(sum(1 for r in d if r['conclusion']=='success'),'of',len(d))"` | `0 of 28` |
| `docs/audits/code-review-report-v13.md#CR-06` | stale skill-payload byte figures restated in CLAUDE.md | `grep -c '39,579 B\|29,947 B' CLAUDE.md` | `2` |
| `docs/audits/code-review-report-v13.md#CR-07` | prototype comment gates named in the mirrored quality-gate block | `grep -c 'npm run test:comments' CLAUDE.md AGENTS.md README.md` | `CLAUDE.md:0`, `AGENTS.md:0`, `README.md:0` |
| `docs/audits/code-review-report-v13.md#CR-08` | core rules active on the guard's CommonMark instance | `python3 -c "import sys;sys.path.insert(0,'references');import finding_guard as g;print(g._COMMONMARK.core.ruler.get_active_rules())"` | `['normalize', 'block', 'inline', 'text_join']` |
| `docs/audits/code-review-report-v13.md#CR-09` | what the guard prints when `git` cannot be resolved | `bash -c 'PY=$(command -v python3); D=$(mktemp -d); PATH="$D" "$PY" references/finding_guard.py check --root . --base HEAD 2>&1 \| tail -1; rm -rf "$D"'` | `FileNotFoundError: [Errno 2] No such file or directory: 'git'` |
| `docs/audits/code-review-report-v13.md#CR-10` | the literal Node test-count assertion in the handoff contract | `grep -c '# pass 15' tests/test_prototype_delivery_handoff_contract.py` | `1` |
| `docs/audits/code-review-report-v13.md#CR-11` | occurrences of each dead function across the repository | `grep -rn '_same_repository_lease' --include='*.py' . \| wc -l; grep -rn 'validate_spec_bytes' --include='*.py' . \| wc -l` | `1` and `1` |

## Details per Area

### 1. Code Quality & Clean Code — ⚠️
Naming, rationale-carrying comments and docstrings are genuinely strong across all five Python
modules. Two dead helpers (CR-11), one of them advertising a safety rationale nothing implements.

### 2. Architecture & Design — ⚠️
Module boundaries are coherent and the lifecycle contract is well reasoned. The managed-probe
module hard-codes a macOS-only boundary with no operator-facing documentation
(`docs/audits/latest-changes-review-20260816-2146.md#LCR-11`), and its host-Git layer is the one
unbounded subprocess runner in a toolkit that bounds every other one.

### 3. Duplication — ✅
Measured: zero 6-line identical blocks shared by 3+ `SKILL.md` files and zero 8-line blocks shared
by 3+ test files. The three mirrored quality-gate blocks are byte-identity tested with a working
non-vacuity probe.

### 4. Tests & Coverage — ❌
874 Python and 305 Node tests pass, but the two largest modules carry no floor (CR-03), the
Firestore Rules suites run nowhere (CR-07), and 114 of 142 safety refusals in the destructive-Git
module never execute.

### 5. Security — ❌
Subprocess construction, path containment, spec/overlay validation and the Firestore rules
generator are all hardened. The exception is CR-01, and it sits on the main path.

### 6. Performance — ⚠️
No N+1 or quadratic algorithm found. Half the guard's parse time produces output nobody reads
(CR-08).

### 7. Error Handling — ✅
Typed refusals, verdict-not-exception design in `probe_runner`, fail-closed hollow-`ok` guards, and
an AST-enforced `_git` invariant. One gap (CR-09).

### 8. Defensive Programming — ⚠️
`probe_runner` and `comments.js` bound every loop, buffer and command. `scratch_workspace` bounds
nothing — carried in `docs/audits/latest-changes-review-20260816-2146.md#LCR-06`.

### 9. Readability & Maintainability — ⚠️
Contracts are derived rather than literal, with one exception (CR-10), and the two documents agents
load as binding publish facts the tool contradicts (CR-06).

### 10. Configuration & Environments — ⚠️
Single semver source, XDG-resolved vault path, no secrets in tree. The shipped Node manifest
declares `engines.node: ">=22"` while its own gate enforces major 22 exactly.

### 11. DevOps & Deployment — ❌
CI has never created a job (CR-05); two Node gates and the rules suites live only there (CR-07).

### 12. Observability — ✅
Executable failures are loud, typed and actionable. The one blind spot — 28 unnoticed CI failures —
is reported under area 11.

### 13. Dependency Management — ✅
Lockfile committed, `npm audit` reports 0 vulnerabilities across 956 packages, both overrides
verified still load-bearing, single runtime dependency with an AST-derived surface contract.

### 14. Concurrency & Thread Safety — ⚠️
Shared registry state is genuinely protected: an `flock` on the Git common dir plus a process-local
`RLock`, with cross-process exclusion verified on this host, and PID-based stale recovery gated on a
process-start discriminator. The gap is that the lock wait and the five host-git subprocesses it
wraps are all unbounded — `docs/audits/latest-changes-review-20260816-2146.md#LCR-06`.

### 15. Data Integrity — ❌
Every structural mistake *inside* an artifact is caught loudly. The one gate deciding whether an
artifact enters the graph at all is a hand-rolled line regex (CR-02).

### 16. File Size & Bloat — ⚠️
814 tracked files, 13.6 MB, no binaries or build artifacts, caches correctly ignored, payload budget
passes with two self-invalidating exemptions. Two 3.6k-LOC modules sit far past the checklist's
1000-LOC flag, and the exemption figures republished in prose are stale (CR-06).

### 17. Quality Feedback Loop — ⚠️
Full documented block run: 874 tests OK in 636 s; ruff, shellcheck, guard `check`
(538 findings / 304 cards / 202 open) and the payload budget all pass. Node 26 is active, so
`npm run test` passes 300/305 and `npm run test:coverage` correctly fails closed with
`NODE_COVERAGE_RUNTIME_UNSUPPORTED`. Branch coverage: `finding_guard` 92% (floor 91), `tools/*` 86%
(floor 83), `review-cycle-phase-contract` 85% (no floor), `scratch_workspace` 79% (no floor).
mypy reaches 4 of 6 modules (CR-03, CR-04).

### 18-24. LLM / Agentic — ⚠️
Instruction clarity and prompt-injection defence are strong and test-enforced; the five
per-invocation context-budget families with live-remeasure tests are excellent. The defect is that
the binding instruction file publishes facts its own tool contradicts (CR-06). Area 24 (Output
Language) — repository-facing text is English throughout, with the paste-ready condition string as
the single recorded exception.

## Quick Wins

1. `-c core.fsmonitor=false` in `_git` — one argument, closes CR-01, precedent already in the tree.
2. `^[-*+]` in `HANDOFF_ITEM` — one character, closes CR-02, inert on the committed corpus.
3. `files = ["tools", "references"]` in `pyproject.toml` — one line, green today, closes CR-04.
4. Two coverage floor lines in four mirrored places — closes CR-03 as a ratchet.
5. `except OSError` beside `TimeoutExpired` in `_git` — closes CR-09 with no call-site change.

## Strategic Recommendations

- **Decide what "foreign repository" means and gate it once.** CR-01 exists because a mitigation
  landed on one module and not on the one that actually faces third-party trees.
  `tests/test_foreign_repo_gate.py` is the declared end-to-end guard and carries no hostile-input
  case; making that file the single home for "what a target repository may not do to us" would have
  caught this class in both places.
- **Fix CI before adding gates.** CR-03 and CR-07 both add enforcement to a workflow that has never
  run. Local execution is currently the only real gate.

## Technical Debt

- `design-prototype/tools/comments.js` at ~1,403 LOC (already recorded in CLAUDE.md).
- Two 3.6k-LOC Python modules that will keep growing without a size or coverage ratchet.

## Audit Statistics
- Files analyzed: 814 tracked
- Findings: 1 critical, 5 medium, 5 low
- Areas ✅: 3, 7, 12, 13
- Areas ⚠️: 1, 2, 6, 8, 9, 10, 14, 16, 17, 18-24
- Areas ❌: 4, 5, 11, 15

## Handoff
- Source: `operator request — full project audit`
- Scope: `CR-01`, `CR-02`, `CR-03`, `CR-04`, `CR-05`, `CR-06`, `CR-07`, `CR-08`, `CR-09`, `CR-10`, `CR-11`
- State: `reviewed`
- Evidence: `d32ee93b78d50b11ef54f221be9556eacc5c55f5`
- Next: `/impl-guide docs/audits/code-review-report-v13.md medium`
