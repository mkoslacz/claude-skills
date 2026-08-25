# Code Review — Full Audit v15

## Audit Metadata
- **Date:** 2026-08-25 22:19:40
- **Branch:** main
- **Commit:** ed71c4889efa30f67ab4917beeef8599c4b9c848 — chore: session wrap-up [session-wrap-up]
- **Reviewer:** Claude (extended-code-review skill)
- **Toolkit version:** 11.0.0

## Summary

The engine is in good shape and the review found no defect in the lifecycle guard, the phase
contract, or the managed-probe workspace — the three places a failure would actually hurt a target
repository. Under Node 22 the published Python gate is **green: 1,729 tests across 38 modules, 0
failed**, with all four coverage floors met, and `ruff format`, `ruff check`, `mypy`, `shellcheck`,
the skill byte budget and the lossless guard all exit 0. Defensive coding is genuinely defensive:
both `while True` loops carry deadlines, the converter boundary declares explicit resource budgets,
and `_git`'s "no caller may touch `.returncode` without ruling out the `str` case" invariant is
enforced by an AST test rather than by prose.

What needs attention is not the code but the **loop that is supposed to check it**. CI has never run
these gates — every `tests.yml` run, including one from today, concludes `failure` in the same second
it starts with zero jobs — so the local block is the only enforcement, and the local block does not
say that its own first command requires Node 22. Below that sit four medium items in the same family:
a Firestore rule that validates thread anchors meticulously and message bodies not at all, a backlog
document describing a package that no longer exists, and a declared dev toolchain that is not the one
that actually ran this audit. Overall maturity: **production**, with a broken outer feedback loop.

## Findings (sorted by severity)

| ID | Area | Severity | Location | Problem | Recommendation |
|----|------|----------|----------|---------|----------------|
| CR-01 | 11, 17 | ❌ crit. | `.github/workflows/tests.yml:1` | The published gates have never run in CI. Re-measured this session: the newest 20 `tests.yml` runs conclude `failure`, 0 success; the latest (`2026-08-25T17:32:48Z`) has `created_at == updated_at`, `jobs.total_count: 0`, `latest_check_runs_count: 0`. The workflow YAML parses cleanly (`name: tests`, 2 jobs) and its record is `state: active`, so the file is not the cause. Because `git push` is excluded from every allowlist tier, the local block is the *only* enforcement of a toolkit that runs against other people's repositories. | Confirm the billing hypothesis the repo already records: run `gh auth refresh -h github.com -s user`, then `gh api /users/mkoslacz/settings/billing/actions`. If minutes are exhausted, raise the limit or move the workflow to a public repo. Until a `tests.yml` run reaches `total_count > 0`, treat green-local as the release gate and say so on release. |
| CR-02 | 5, 15 | ⚠️ med. | `design-prototype/templates/comments.rules:101-110` | Message documents get no server-side field allowlist and no size bound. `allow create` checks only parent status, author identity and `agent == false`; `allow update` adds no `affectedKeys().hasOnly(...)`. Threads, by contrast, validate `anchor` exhaustively through `validAnchor`/`boundedString` including `boundedString(anchor.text, 0, 4000)`. An authenticated reviewer posting straight to the Firestore REST API can therefore write arbitrary extra fields, a `body` up to Firestore's 1 MiB document limit, and a forged `createdAt` — which is the key `compareByTimestampThenId` (`design-prototype/templates/proto-comments.js:498`) sorts on, so forging it reorders every thread. | Give messages the same treatment threads already have: `request.resource.data.keys().hasOnly(['createdAt','author','body','agent'])` plus `hasAll`, `boundedString(request.resource.data.body, 1, 4000)`, and `request.resource.data.createdAt == request.time` on create. On update add `.diff(resource.data).affectedKeys().hasOnly(['body','updatedAt'])`. Extend `design-prototype/tools/test/comments/owner-rules.emulator.js` with the refusal cases. |
| CR-03 | 17, 11 | ⚠️ med. | `CLAUDE.md:233` | The published gate block's first command, `python3 tools/concurrent_test_run.py`, silently requires Node 22, but the block's only Node-22 notes sit ~27 lines lower beside the npm commands (`CLAUDE.md:260`, `:262`). Measured both ways this session: on the ambient Node 26, the block's first command fails `tests.test_design_prototype_product_contract` and `tests.test_prototype_delivery_handoff_contract` with `NODE_RUNTIME_WRONG_MAJOR`; with `/usr/local/opt/node@22/bin` on `PATH` the same command is 1,729 tests, 0 failed. The guard is correct — the instruction is incomplete, and it is the block that gets copy-pasted. | Add one comment line immediately above `python3 tools/concurrent_test_run.py`: `# Node 22 must be on PATH: this suite shells out to node and refuses any other major.` It must land byte-identically in all four copies (`CLAUDE.md:233`, `AGENTS.md:60`, `README.md:170`, `.github/workflows/tests.yml`) or `test_every_documented_gate_block_copy_is_identical` reddens. |
| CR-04 | 1, 9 | ⚠️ med. | `docs/tech-debt.md:8` | The backlog document is stale end to end. Line 8 instructs `python3 references/lineage-v4.py project-cases --root .` — that file does not exist. Its `## lineage/ internals` section (lines 11-34) documents `lineage/projection_handlers.py`, `lineage/cli.py` and `lineage/ingress.py`, but `git ls-files lineage/` returns **zero** tracked files; only a stale `__pycache__` remains on disk. Its `## Skills` section describes a `start-impl` incident template with fields "Reported changes" and "Time wasted" — none of those strings occurs in `start-impl/SKILL.md`. `session-wrap-up/SKILL.md:82` actively routes new overflow items into this file, so fresh sessions append to a document whose every executable instruction fails. | Delete the `## lineage/` section and the two lineage-dependent `## Skills` bullets, and replace the line-8 read instruction with `python3 references/finding_guard.py open --root .`. `docs/pipeline-notes.md` was correctly updated when the graph was removed; this file was missed in the same change. |
| CR-05 | 10, 13 | ⚠️ med. | `pyproject.toml:44` | Nothing checks that the toolchain running the gate is the toolchain the manifest pins, and right now it is not: `dev` pins `ruff==0.16.0` and `coverage==7.15.2`, while the environment that produced this audit resolves ruff 0.16.2 and coverage 7.15.4 (2 of 4 pins drifted; no venv active — `VIRTUAL_ENV` unset, interpreter `/usr/local/bin/python3`). CI installs the pins via `pip install -e ".[dev]"`, so "green locally" and "green in CI" are not the same measurement — formatter output and lint rule sets both move within a ruff patch range. `tests/test_dependency_contract.py` pins the *runtime* dependency surface meticulously and asserts nothing here. | Add a test beside the existing dependency contract that reads `[project.optional-dependencies].dev` and asserts `importlib.metadata.version(name) == pin` for each, skipping when the package is absent. That is ~10 lines and turns a silent divergence into a named failure — the same argument the module's own docstring already makes for markdown-it-py. |
| CR-06 | 1, 9 | 💡 low | `references/scratch_workspace.py:1648` | Dead branch: `if not child.is_symlink(): stack.append(Path(child.path))` / `else: stack.append(Path(child.path))` — both arms are byte-identical, the only such pair in the file (AST-derived count: 1). Behaviour is accidentally correct, because the `os.lstat` at the top of the loop does not follow symlinks and so refuses to descend, but the code asserts an intent it does not implement. Ruff's selected `SIM` rules do not flag it. | Collapse to a single `stack.append(Path(child.path))` and add one comment saying descent is stopped by `os.lstat`, not by this test — that is the fact the branch was reaching for. |
| CR-07 | 1 | 💡 low | `tests/test_dependency_contract.py:31` | The module docstring states the guard's `ImportError` message "still names the bare `pip` form" and that "the assertion below should grow a third publisher the moment it is corrected." Both conditions were met and neither was recorded: `references/finding_guard.py:40` names `python3 -m pip install markdown-it-py`, and the third publisher **is** asserted at `tests/test_dependency_contract.py:326-337`. The docstring now misdescribes the module's own coverage — in a file whose thesis is that an unchecked constant is the recurring defect shape. | Rewrite the final docstring paragraph to say all three publishers are read and compared, and name the guard message as the third. No code change. |
| CR-08 | 16 | 💡 low | `CLAUDE.md:450` | The recorded Medium-debt figure has drifted 219 lines: it says `design-prototype/tools/comments.js` is "currently ~1,403 LOC" (recorded `d953e46`, 2026-08-04); it is now 1,622. It also names the second-largest file — `design-prototype/templates/proto-comments.js` is 1,903 LOC and goes unmentioned. | Update the figure and add `proto-comments.js` to the same bullet, or drop the count and cite the measuring command so it cannot drift again. |
| CR-09 | 17 | 💡 low | `pyproject.toml:60` | `references/scratch_workspace.py` reports exactly **83%** against a floor of `--fail-under=83` — zero headroom, the only one of the four floors with none (guard 92/91, `tools/*` 89/83, phase contract 86/85). Any newly added uncovered branch in a 5,706-line module reddens the gate on the next commit. | Either raise coverage of the module's least-covered helpers to buy ~2 points of margin, or record deliberately that this floor is an equality and the next change to the file owns its own tests. Do not lower the floor. |
| CR-10 | 11, 13 | 💡 low | `.github/workflows/tests.yml:26` | `requires-python = ">=3.12"` claims 3.12, 3.13 and 3.14, but CI pins exactly one interpreter (`python-version: '3.12'`; distinct versions in the matrix: 1) and the development environment is 3.14 — which is also the version `tests/test_dependency_contract.py:58` records as the measurement baseline for the markdown-it surface. The declared support range has no version tested by both. | Add a `strategy.matrix.python-version: ['3.12', '3.14']` to the `markdown-toolkit` job, or narrow `requires-python` to what is actually tested. Blocked behind CR-01 in effect, since no matrix runs today. |

## Expected effects

| Finding | Observable | Read how | Value at emission |
|---|---|---|---|
| `docs/audits/code-review-report-v15.md#CR-01` | `tests.yml` runs concluding `success` among the newest 20 | `gh api 'repos/:owner/:repo/actions/workflows/tests.yml/runs?per_page=20' --jq '[.workflow_runs[]\|select(.conclusion=="success")]\|length'` | 0 |
| `docs/audits/code-review-report-v15.md#CR-02` | message-body bound clauses in the rules template | `grep -c 'boundedString(request.resource.data.body' design-prototype/templates/comments.rules` | 0 |
| `docs/audits/code-review-report-v15.md#CR-03` | Node mentions inside the gate block above its first command | `sed -n '/^## Quality gates/,/^python3 tools\/concurrent_test_run.py$/p' CLAUDE.md \| grep -ci 'node'` | 0 |
| `docs/audits/code-review-report-v15.md#CR-04` | references to the deleted `lineage` package in the backlog doc | `grep -c 'lineage' docs/tech-debt.md` | 9 |
| `docs/audits/code-review-report-v15.md#CR-05` | declared `dev` pins whose installed version differs | `python3 -c "import tomllib,importlib.metadata as m;d=tomllib.load(open('pyproject.toml','rb'))['project']['optional-dependencies']['dev'];print(sum(1 for s in d for n,v in [s.split('==')] if m.version(n)!=v))"` | 2 |
| `docs/audits/code-review-report-v15.md#CR-06` | `if`/`else` pairs with byte-identical bodies, AST-derived | `python3 -c "import ast;t=ast.parse(open('references/scratch_workspace.py').read());print(sum(1 for n in ast.walk(t) if isinstance(n,ast.If) and n.orelse and ast.dump(ast.Module(body=n.body,type_ignores=[]))==ast.dump(ast.Module(body=n.orelse,type_ignores=[]))))"` | 1 |
| `docs/audits/code-review-report-v15.md#CR-07` | the stale claim in the module docstring | `grep -c 'deliberately not asserted' tests/test_dependency_contract.py` | 1 |
| `docs/audits/code-review-report-v15.md#CR-08` | line delta between the LOC `CLAUDE.md` records for `comments.js` and its actual LOC | `python3 -c "import re;rec=int(re.search(r'currently ~([\d,]+) LOC',open('CLAUDE.md').read()).group(1).replace(',',''));print(abs(sum(1 for _ in open('design-prototype/tools/comments.js'))-rec))"` | 219 |
| `docs/audits/code-review-report-v15.md#CR-09` | reported coverage of `scratch_workspace.py` against its 83% floor | with Node 22 on `PATH` run `python3 tools/concurrent_test_run.py`, then `python3 -m coverage report --include='references/scratch_workspace.py' \| tail -1 \| awk '{print $NF}'` | 83% |
| `docs/audits/code-review-report-v15.md#CR-10` | distinct Python versions the CI workflow sets up | `python3 -c "import yaml;d=yaml.safe_load(open('.github/workflows/tests.yml'));print(len({s['with']['python-version'] for j in d['jobs'].values() for s in j['steps'] if 'setup-python' in str(s.get('uses',''))}))"` | 1 |

A finding with no admissible expected effect is a defect of the finding, per
`references/review-lifecycle.md`. No observable above is pinned to an absolute line range in a file
its fix will edit (`EFF-02` of the 2146 review); each is a symbol, a derived count, or an executable
behaviour.

## Details per Area

### 1. Code Quality & Clean Code — ⚠️
Idiom and naming are strong throughout, and comment density is unusually high in the right way —
comments state *why*, and several encode a measured failure that produced the rule. Two defects:
`CR-06` (a branch whose arms are identical) and `CR-07` (a docstring that describes coverage the
module has since gained). `CR-04` is the same class at document scale. No `TODO`/`FIXME`/`XXX`/`HACK`
markers exist in `references/`, `tools/` or `design-prototype/` beyond two occurrences inside string
literals. Repository-language boundary is clean: instructions and reports are English, with Polish
confined to `references/polish-output-profile.md` and the `tests/fixtures/brain-memory/` vault
fixtures that assert product-language behaviour.

### 2. Architecture & Design — ✅
The Markdown-authoritative design holds. `finding_guard.py` derives its graph in memory and persists
nothing; `review_route_plan.py` is stateless and stdout-only and explicitly disclaims semantic
authority; `converter-policy.js` is a single named policy boundary for path containment, resource
budgets and execution opt-in, so a new converter cannot invent a laxer variant. Ownership boundaries
between the review skills are stated and non-overlapping.

### 3. Duplication & Shared Mechanisms — ✅
The one deliberately duplicated artifact — the quality-gate block, in four files — is pinned
byte-identical by `test_every_documented_gate_block_copy_is_identical` plus a CI-side tie. Shared
rules live in `references/` reached through a per-skill `references -> ../references` symlink that
`install.sh` validates before linking anything.

### 4. Tests & Coverage — ✅
1,729 tests across 38 modules, 0 failed under Node 22; 78,029 test LOC against 35,004 source LOC
(2.23:1). Tests are overwhelmingly behavioural and contract-shaped: subject sets are derived (AST
walks, `tracked_markdown_records()`, `git ls-files`) rather than listed, floors are floors rather
than equalities, and `tests/test_foreign_repo_gate.py` covers the external-repository path
end-to-end. The two harness shapes (`run_guard` as a real subprocess, `run_guard_in_process` for
exit codes under a patched `subprocess.run`) are both retained for stated reasons.

### 5. Security — ⚠️
Strong: no hardcoded secrets; every `subprocess.run` uses `shell=False` with an argv list and a
timeout; `_HOST_GIT_CONFIG` structurally overrides `core.hooksPath` to the null device and sets
`GIT_NO_LAZY_FETCH=1` on every Git call; `--end-of-options` guards operator-supplied revisions;
project-supplied execution in `refresh.js` needs a per-invocation opt-in that nothing inside the
untrusted prototype root can set; `describeUntrustedValue` escapes C0 **and** C1 controls before any
untrusted value reaches a terminal. The gap is `CR-02` — the message half of the Firestore rules is
the one input boundary in the design-prototype surface with no field allowlist and no size bound.
Prompt-injection defence is real and complete: all 29 skills cite `references/untrusted-content.md`.

### 6. Performance — ✅
`tools/concurrent_test_run.py` is the performance story and it is measured rather than asserted:
183.8 s here against a documented 400.08 s serial baseline. The converter boundary declares explicit
ceilings for input bytes, decompressed bytes, canvas chunks, graph nodes, graph depth, traversal
steps, viewport width, result bytes and three separate deadlines.

### 7. Error Handling & Resilience — ✅
Failures are named, not swallowed. `_git` routes timeout, `OSError` and `UnicodeDecodeError` through
one error channel, and the "no caller may touch `.returncode` without ruling out the `str` case"
invariant is enforced by an AST test over the module's own call sites. `resolve_node_22` separates
`NODE_RUNTIME_ABSENT` (skip) from `NODE_RUNTIME_WRONG_MAJOR` (fail) with greppable codes — the exact
mechanism that produced this audit's `CR-03` evidence. The two `except: pass` sites in
`scratch_workspace.py` are inside a read-only audit that tracks a separate `failed` flag.

### 8. Defensive Coding — ✅
Both `while True` loops are bounded: the registry lock by `REGISTRY_LOCK_TIMEOUT_SECONDS` with a
holder report on expiry, and `_nearest_existing_directory` by the filesystem root. `ScratchWorkspace.run()`
bounds the whole process group (SIGTERM, grace, SIGKILL, bounded drain) and chains a `close()` failure
into the raised error rather than reporting a stranded lease as a clean stop. `MODULE_TIMEOUT_SECONDS`
bounds each test module. The nested Node coverage run carries a named `COVERAGE_PACKAGE_BUDGET_MS`.
`review-cycle`'s autonomous loop carries all four required terminators.

### 9. Readability, Modularity & Maintainability — ⚠️
Interfaces are clean and I/O is well separated from logic. Against that: `CR-06`, and sheer module
size — see area 16. A newcomer can understand any single function in 15 minutes; a newcomer cannot
hold `scratch_workspace.py` in their head.

### 10. Configuration & Environments — ⚠️
`CR-05`: the declared dev toolchain is not the one that runs, and nothing detects the difference.
Defaults are otherwise sensible and validated at startup — `install.sh` refuses before linking when
any skill's `references` symlink does not resolve, and `data_file()` honours `COVERAGE_FILE` so the
CI job's redirected dataset is the one the floors read.

### 11. DevOps & Deployment — ❌
`CR-01` is the finding of this audit. The workflow itself is well built — the guard-base resolution
handles pull-request, push, branch-creation, force-push and `workflow_dispatch`, refuses rather than
silently narrowing when no base resolves, and announces a base equal to `HEAD` with `::notice::`
instead of passing quietly. None of it has ever executed. Versioning policy is present and correct:
`version.txt` is the single semver source, `pyproject.toml` reads it dynamically, and `CHANGELOG.md`'s
newest entry (`[11.0.0] - 2026-08-25`) matches. `CR-10` notes the single-interpreter matrix.

### 12. Observability — ✅ (proportional)
For a local CLI toolkit there is no service to instrument, and the equivalent is done well: refusals
carry named codes, `finding_guard.py check` prints reach (`733 artifacts in scope, 733 Git-visible,
0 changed`) rather than a bare verdict, the suite runner prints per-module timings and names a lost
shard instead of dropping a floor, and the npm-audit gate preserves stdout, stderr and exit status as
uploaded artifacts.

### 13. Dependency Management — ⚠️
One runtime dependency, tightly reasoned, with an upper pin *and* an AST-derived surface test because
a pin alone cannot guard a private API. Lockfile committed; two `overrides` each carry a named
advisory and a stated removal condition. `CR-05` is the gap. `npm audit` could not be run in this
session — `design-prototype/tools/node_modules` is absent and installing it is not a review action;
the policy checker and its CI wiring were read instead and both fail closed on unavailable or invalid
input.

### 14. Concurrency & Thread Safety — ✅
`ThreadPoolExecutor` bounded at `os.cpu_count()`; each child gets its own `COVERAGE_FILE` shard, so
there is no shared mutable state to protect. The registry lock uses `flock` with a deadline, a
thread-local re-entrancy set, and unlock/close in `finally`. No fire-and-forget promises in the Node
tools.

### 15. Data Integrity — ⚠️
`CR-02`: validation at the Firestore boundary is thorough for thread anchors and absent for message
documents, including the forgeable `createdAt` that drives ordering. Elsewhere integrity is a strength
— the immutability guard uses `--no-renames` so a committed `git mv` stays visible as add+delete, and
`--diff-filter=AMDRT` includes typechange so a file→symlink swap cannot make an artifact's effective
content unguarded.

### 16. File Size & Bloat — ⚠️
`python3 tools/skill_payload_budget.py` exits 0: 463,864 B total, largest `design-prototype` at
43,942 B — over the 33,000 B target under a recorded, self-invalidating exemption, and under the
50,000 B hard cap. Source files past the >1000 LOC red flag: `references/scratch_workspace.py` 5,706,
`references/review-cycle-phase-contract.py` 5,258, `references/finding_guard.py` 3,797,
`tools/probe_runner.py` 2,822, `design-prototype/templates/proto-comments.js` 1,903,
`design-prototype/tools/comments.js` 1,622, `design-prototype/tools/product-contract.js` 1,246,
`tools/context_packet.py` 1,188. Five test modules exceed 6,000 LOC, topping out at
`tests/test_report_content_contract.py` 10,839. `CR-08` records the drift in what is written down
about this. No binaries or build artifacts are tracked.

### 17. Quality Feedback Loop — ⚠️
**Tier 1** — tests run from one command; lint, format and type checking are configured and all exit
0; there is no build to break. **Tier 2** — branch coverage is measured and gated at four floors, all
met (guard 92/91, `tools/*` 89/83, `scratch_workspace` 83/83, phase contract 86/85); `CR-09` notes the
one with no margin. **Tier 3** — mutation-style evidence exists in a stronger form than most projects
manage (`tools/probe_runner.py` runs revert probes and refuses a non-measurement on both the baseline
and probed sides); `npm audit` has a policy checker that fails closed; no UI, so no accessibility gate
is owed. The tier that fails is the last one: `CR-01`, a CI pipeline that has never executed, and
`CR-03`, an instruction block that omits its own precondition. This block answers whether a line ran,
never whether anything would notice if it stopped working — the repository says so itself, and the
probe runner is the honest answer to it.

### 18. Prompt Quality — ✅
Instructions are structured, non-contradictory and proportional. Prompt-injection defence is explicit
and universal: `references/untrusted-content.md` states the authorship test, requires a launched
sub-agent's brief to name the file (because context does not inherit), and makes an injection attempt
in a reviewed subject a reportable finding. All 29 skills cite it; all 29 cite
`references/version-display.md` with a named display target. Spec architecture is split rather than
monolithic — multi-area checklists live in contiguous on-demand `references/{skill}-areas-{NN}-{NN}.md`
files loaded only when those areas run.

### 19. Context Management — ✅
Token budget is managed as a measured contract, not an intention:
`tests/fixtures/skill-behaviour/context-budget.json` records a per-family ceiling and the live maximum
beneath it, and `test_the_recorded_family_maximum_matches_a_live_remeasure` compares the record against
a byte-exact remeasure. The 11.0.0 cutover **lowered** both ceilings (review 154,000 → 124,000; delivery
165,000 → 137,000) after deleting the derivation that had made a ceiling an equality — the right order.
Dispatch evidence is read at the call site rather than inferred from a Markdown split.

### 20. Routing & Orchestration — ✅
Skill selection is legible and the two invocation exceptions are named and justified — `review-cycle`
as the sole bounded orchestrator, `session-wrap-up`'s terminal unlooped call to `session-learnings`,
which needs no bound precisely because it cannot invoke twice. The autonomous loop's termination
contract has all four required elements (open **set** as the progress measure, stall condition, hard
round bound, optional severity floor), with "until zero" explicitly rejected as unreachable.
`references/runtime-execution.md` solely owns tier routing and the HEAD precondition; entrypoints stay
neutral pointers.

### 21. Output Parsing & Validation — ✅
`finding_guard.py` reads Markdown through a CommonMark implementation with **no fallback scanner** and
exits on its first line if the import fails — a deliberate refusal of two parsing paths.
`review_route_plan.py` validates schema, head, digests, containment, symlinks and consumer, and
**refuses** a structural error rather than expanding to the widest possible review. Untrusted values
echoed to a terminal are JSON-quoted and C1-escaped with a length ceiling.

### 22. LLM Costs & Efficiency — ✅
`tools/skill_payload_budget.py` gates raw per-file bytes; `tests/test_skill_behaviour.py` gates what a
single invocation actually costs, which is the measure that catches a skill passing the per-file target
while reading ~100 KB through area files. The 11.0.0 cutover cut mandatory per-invocation context
substantially (review 139,252 → 110,112 B; delivery 149,190 → 122,168 B) by deleting candidate mechanics
rather than accumulating them — including one packet measured at 4.42x the material it transported.

### 23. Evaluation & Response Quality — ✅
The contract suites are the eval harness, and they are unusually resistant to going inert: subject sets
are derived, waivers are self-invalidating, boundary commits are derived from ancestry rather than
listed, and `CLAUDE.md` enumerates four ways a guard could be defanged silently, all closed. Revert
probes require the integrator rather than the author to execute them, and the runner refuses a
non-measurement by name (`baseline-uncollected`, `probed-uncollected`) instead of reporting an empty
difference as a mismatch.

### 24. Output Language & Content Quality — ✅
`references/repo-language-policy.md` sets the rule by reader and behaviour rather than by language
scan, and explicitly refuses to turn existing content into a mass-translation backlog.
`references/polish-output-profile.md` carries the product-language profile. The boundary is enforceable
and enforced: `tests/test_brain_memory_contract.py` asserts against Polish-language vault fixtures.

## Quick Wins

Five changes, all small, ordered by value per minute:

1. **`CR-03`** — one comment line above `python3 tools/concurrent_test_run.py`, in all four copies.
   Costs minutes; removes the confusing red run every fresh clone currently gets.
2. **`CR-04`** — delete the dead `## lineage/` section and repoint the line-8 read instruction.
   `docs/pipeline-notes.md` already shows the correct text.
3. **`CR-06`** — collapse the identical branch and say what actually stops the descent.
4. **`CR-07`** — one docstring paragraph, no code.
5. **`CR-08`** — update the LOC figure or replace it with the command that measures it.

## Strategic Recommendations

- **`CR-01` is the only item that changes what this repository can promise.** Everything else is
  hygiene; this is the difference between a toolkit whose gates are enforced and one whose gates are
  a habit. It needs an operator with the `user` scope — it cannot be resolved from a session.
- **`CR-02`** is the one finding that would affect a third party rather than this repository. It is
  small (one `hasOnly`, one `boundedString`, one `request.time`) and the emulator test harness for it
  already exists.
- **`CR-05`** deserves the ~10-line test rather than a note, because it is precisely the shape this
  repository already refuses everywhere else: a declared constant nothing checks.

## Technical Debt

- The four Python modules above 2,800 LOC are the standing structural debt. They are single files
  because skills reach them by path through the `references` symlink, so a split needs a package with
  a stable entry point rather than a rename — real work, not urgent, and nothing currently breaks
  because of it.
- Five test modules above 6,000 LOC will get harder to navigate before they get harder to run; the
  `"review": {` slicing gotcha already recorded in `CLAUDE.md` is the first symptom.
- 95 findings are open in the graph, oldest 2026-08-04, including two criticals from 2026-08-14 on the
  probe-worktree lifecycle. Enumerate with `python3 references/finding_guard.py open --root .`.
- `CR-09`'s zero-margin floor will red the gate on the next uncovered branch in `scratch_workspace.py`.

## Audit Statistics
- Files analyzed: 295 routed sources (route plan `routed`, no refusals; C1 295, C2 60, C3 74, C4 172,
  C5 101). Excludes 29 install symlinks and the immutable `docs/audits`, `docs/impl-guides`,
  `docs/learnings` corpora.
- Findings: 1 critical, 4 medium, 5 low
- Areas ✅: 2, 3, 4, 6, 7, 8, 12, 14, 18, 19, 20, 21, 22, 23, 24
- Areas ⚠️: 1, 5, 9, 10, 13, 15, 16, 17
- Areas ❌: 11

## Suggested CLAUDE.md Updates

### Known Issues Updates
- Update the CI entry: re-measured 2026-08-25, still `failure`/0 jobs on the newest 20 `tests.yml`
  runs (latest `2026-08-25T17:32:48Z`). Add the newly eliminated hypothesis: the workflow YAML parses
  cleanly under `yaml.safe_load` (`name: tests`, 2 jobs) and its record is `state: active`, so an
  invalid workflow file is **not** the cause.
- Update the Medium-debt line per `CR-08`: `comments.js` is 1,622 LOC, and
  `design-prototype/templates/proto-comments.js` (1,903 LOC) belongs on the same bullet.
- Add: `docs/tech-debt.md` is stale against the deleted `lineage/` package (`CR-04`) until repaired.

### Pattern Gaps to Document
- **The gate block's Node-22 precondition applies to its first command, not only its npm half.** This
  is undocumented at the point of use and cost a red run this session. It belongs in the block itself,
  not only in a Gotcha 400 lines below.
- **A declared pin is not a measured pin.** `pyproject.toml`'s `dev` pins are exact and unverified at
  run time; the repository's own standard elsewhere is that a constant nothing checks is a defect.

### Architecture Clarifications
None. The lifecycle, routing and ownership boundaries were legible from the artifacts throughout.

## Suggested Memory Updates
None. No new user or feedback observation emerged that the existing five memories do not already
carry — this audit was run under, and confirms, `end-self-review-at-a-production-floor` and
`check-the-gate-not-a-neighbouring-command`.

## Handoff
- Source: `operator request`
- Scope: `CR-01`, `CR-02`, `CR-03`, `CR-04`, `CR-05`, `CR-06`, `CR-07`, `CR-08`, `CR-09`, `CR-10`
- State: `reviewed`
- Evidence: `ed71c4889efa30f67ab4917beeef8599c4b9c848`
- Next: `/impl-guide docs/audits/code-review-report-v15.md`
