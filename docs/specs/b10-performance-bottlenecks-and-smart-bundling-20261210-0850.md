# Specification — Package B-10: Target-code performance & complexity hunting, semantic C1–C4 review bundling, planner pre-flight, and cycle ergonomics

**Toolkit version:** 16.12.84 (on released `main` `7f269504`)
**Target:** `plumbrule` (`/Users/botmateusz/workspaces/claude/claude-skills-b10`, branch `claude/b10-performance-bundling-and-ergonomics-20261210`, with Codex Luna delegation)
**Input:** Operator requests and approvals on 2026-12-10 following review of B-6..B-9 (`16.12.84`, `7f269504`) and `ab-test-diagnosis` (`v0.12.0`, `v0.13.0`, `code-review-report-v2.md`): Option A approved (all P0/P1 + `P1`..`P4`, streaming integrators dropped to preserve the `1 wave = 1 journal` invariant): *"okej odpalaj, juz wydane"*.
**Status:** finalized — approved by operator (Option A); ready for promotion into one immutable source report on `16.12.84`.

## Asked for

1. **Target-code performance & unnecessary-complexity hunting in EVERY project (`tools/review_facts.py`, `references/review-areas.md`, `extended-code-review/SKILL.md`, `redo-code-review/SKILL.md`, `review-cycle/SKILL.md`):**
   - **Observed gap:** Area 6 (`Performance`) in `references/review-areas.md` currently has only 4 generic bullets and zero mechanical facts from `tools/review_facts.py`, so `code-review-report-v2.md` rated Area 6 ✅ on `ab-test-diagnosis` despite sequential subprocess/I/O loops, repeated YAML parsing, and a 303 s test suite. Meanwhile, unnecessary indirection, speculative wrappers, and hot-path bottlenecks are not systematically surfaced as first-class speedup targets in `review-cycle`.
   - **Acceptance conditions:**
     - Add a deterministic, read-only, stdlib-only `perf_hotspots` module (`tools/review_perf_facts.py`, imported by `tools/review_facts.py`) and **de-golf `tools/review_facts.py`** (replacing B-9's single-letter variables `p, t, n, d, b, c, r, s, v, k, x` and `P = PurePosixPath` with clear, readable Python identifiers and normal formatting, raising its self-cap from `12,000 B` to `16,000 B`) while detecting across Python/JS/TS/Swift/Dart/Go/Rust:
       1. **I/O, subprocess, network, or full-parse calls inside loops** (`subprocess.run`/`Popen`, `open(`, `read_text`, `json.loads`, `yaml.safe_load`, `re.compile`, `fetch(`, sequential `await` inside `for`/`while` loops).
       2. **Nested loops (`depth >= 2`)** flagging candidate `O(n²)` hot paths (capped worst-first like `readability_outliers` with a `_total` counter so output stays compact).
       3. **Sequential external-call loops** lacking concurrency primitives (`ThreadPoolExecutor`, `ProcessPoolExecutor`, `asyncio.gather`, `Promise.all`, `TaskGroup`) where work items are independent.
       4. **Unnecessary pass-through wrappers / dead indirection** (trivial single-statement forwarding functions/helpers with ≤1 call site adding complexity without enforcing an invariant).
     - Expand `references/review-areas.md` **Area 6 (Performance)** to consume `perf_hotspots` and explicitly require checking: (a) sequential I/O / subprocess / network / LLM calls that can be parallelized or batched; (b) repeated file reads, parsing, regex compilation, or git/DB calls inside loops (missing memoization/caching); (c) `O(n²)` scans and unindexed lookups; (d) hot-path and test-suite 80/20 bottlenecks; and (e) unnecessary abstraction layers / over-engineered indirection that hurt both runtime speed and comprehension. Never rate Area 6 ✅ without checking `perf_hotspots` and suite/runtime timings.
     - Require `extended-code-review` and `redo-code-review` to surface verified performance bottlenecks and unnecessary-complexity simplifications in `## Root-cause clusters` and `## Quick Wins`, using deterministic structural observables (e.g. call/subprocess/file-read/loop-nesting counts — never brittle wall-clock seconds in DoD!).
     - Ensure `review-cycle` (on `code-review` and `capability` routes) carries verified performance and simplification findings into delivery cards without downgrading or skipping them as "nice to have" when at or above the floor.
     - Add unit tests in `tests/test_review_facts.py` covering all four `perf_hotspots` detectors plus clean negative controls.

2. **Re-bundle canonical code-review clusters `C1`–`C4` for semantic cohesion and lower token duplication (`references/review-areas.md`, `extended-code-review/SKILL.md`, `redo-code-review/SKILL.md`, `latest-changes-review/SKILL.md`, contract tests):**
   - **Observed defect (`ab-test-diagnosis` v2 & `shortcuts_cheatsheet` v6):** Today, quality/readability/bloat are split across THREE agents (`C1` Area 1, `C3` Area 9, `C4` Area 16) and tests are split across TWO (`C1` Area 4, `C4` Area 17), causing 104 source files in `abdiag` v2 to generate 259 cluster file assignments (average 2.5× re-reads, 5× on giant `sensitive` files → 1.01M Opus tokens) and forcing synthesis to stitch fragmented findings together.
   - **Acceptance conditions:**
     - Keep canonical cluster identifiers `C1`–`C5` unchanged (preserving 100% `tools/review_route_plan.py` `review-route-plan-v3` compatibility) and redefine their area ranges in `references/review-areas.md` (`## Canonical cluster split`):
       - **C1 — Structure, Readability, Complexity & Bloat:** Areas `1, 2, 3, 9, 16` (receives `layout`, `file_sizes`, `naming_smells`, `readability_outliers`, `layer_imports`, `import_cycles` from `review_facts.py`).
       - **C2 — Security, Reliability, Concurrency & Data Integrity:** Areas `5, 7, 8, 14, 15`.
       - **C3 — Performance, Tests & Quality Loop:** Areas `4, 6, 17` (receives `module_test_map`, `perf_hotspots` from `review_facts.py`).
       - **C4 — Configuration, DevOps, Observability & Dependencies:** Areas `10, 11, 12, 13` (receives `conditional_and_scripts` from `review_facts.py`).
       - **C5 — LLM & Agentic (unchanged):** Areas `18-24` (N/A on projects without AI components).
     - Route `review_facts.py` sections **per cluster** (instead of handing every section to every cluster) in `extended-code-review/SKILL.md` and `redo-code-review/SKILL.md`.
     - Update all contract tests referencing the old `1-4 / 5-8 / 9-13 / 14-17` split with zero deleted tests and without breaching any context-family ceiling.

3. **Deterministic planner pre-flight packet (`tools/plan_facts.py`, `impl-guide/SKILL.md`, `references/execution-cost-controls.md`):**
   - **Observed bottleneck (`plumbrule` B-6: 54 min / 747k tokens; B-9: 22+ min / 438k tokens):** The `/impl-guide` planning subagent is now the single slowest step in `plumbrule` cycles, spending hundreds of tool calls manually `grep`/`sed`-scanning massive test files (`test_skill_behaviour.py`, `test_wave_driver_2.py`, `test_runtime_execution_contract.py`) to map source paths to test modules, budgets, and fixtures.
   - **Acceptance conditions:**
     - Create a compact, stateless, read-only, stdlib-only CLI `tools/plan_facts.py` (`python3 tools/plan_facts.py --root <repo> --source <source-report>`) that parses the source report's cited paths and prints one deterministic JSON packet containing:
       1. File existence, byte size, and line count for every cited path.
       2. Reachable test modules (`default` and `new` lane sets) via `tools/gate_depth.py::test_reach` (when applicable to the target repo, else filename/import matches).
       3. For skill-driven repos: live `skill_payload_budget.py` headroom (`orchestration_code_bytes`, `orchestration_headroom_bytes`, largest `SKILL.md` headroom) and family context headroom from `context-budget.json`.
       4. Existing test file names and top-level test class names touching those modules.
     - Wire `tools/plan_facts.py` into `impl-guide/SKILL.md` and `references/execution-cost-controls.md` (`## Planner pre-flight checks`) as the single Step-1 mechanical command before reading files.
     - Add unit tests in `tests/test_plan_facts.py`.

4. **Long-pole-first wave scheduling & critical-path reporting (`impl-guide/SKILL.md`, `review-cycle/SKILL.md`):**
   - **Observed gap:** `impl-guide` packs waves by file disjointness and dependencies without prioritizing heavy/slow workstreams first, and `review-cycle` round summaries omit a visible critical-path breakdown showing which stage dominated elapsed time.
   - **Acceptance conditions:**
     - Add an explicit **long-pole-first** wave-packing rule to `impl-guide/SKILL.md` Step 4: among independent workstreams, schedule the largest/heaviest workstream (most modified files / largest touched test surface) in Wave 1 (never delayed behind small trivial cards), packing smaller disjoint workstreams alongside it.
     - Add a concise one-line **Critical path** summary line to `review-cycle/SKILL.md`'s round report / terminal summary (e.g. `Critical path: planner Xm · wave-1 max Ym · full-gate Zm`, read from existing timestamps/receipts without adding any wall-clock gate).

5. **Early single-revert discrimination check by delegated integrators for explicit revert-probe cards (`tools/workflow_codex.py`):**
   - **Observed waste (`ab-test-diagnosis` `v0.13.0` R1–R4):** Guarded tests whose assertions could not redden on revert passed writer and integrator runs, surfacing only at `/impl-verify` and costing extra full repair rounds (`IMPL-6` in R1→R2, `IV-01` in R3→R4).
   - **Acceptance conditions:**
     - Update `tools/workflow_codex.py`'s integrator prompt so that **only when a card's Definition of Done explicitly names a revert/mutation probe**, the integrator runs one quick revert check in its disposable `git clone --shared` copy and records the revert row (`Exit != 0` expected) in `.integration.md` (keeping ordinary non-probe cards untouched so integration stays fast).
     - Add unit tests in `tests/test_workflow_codex.py` verifying the scoped revert-check instruction in the integrator prompt.

6. **Non-dict identical-control preflight check (`tools/report_preflight.py`, `references/finding_guard.py`):**
   - **Observed gap:** B-8 (`OP-03`) and B-9 (`OP-05`) catch dict-based negative controls that leave keys unmoved or uncovered, but a non-dict scalar/tuple reading (e.g. `Value at emission` = `True False`) whose declared `negative control:` records the exact same normalized result (`True False`) still passes preflight and triggers Class C `EFF-01` at closing `outcome-review`.
   - **Acceptance conditions:**
     - Extend `tools/report_preflight.py` (enforced prospectively alongside `proxy_reading_defects` and `negative_control_key_coverage_defects` in both `draft_errors(..., role="source")` and `references/finding_guard.py::_proxy_reading_errors`) to refuse a newly authored source row whose declared `negative control: {input} → {result}` records a result identical to `Value at emission` (normalized, non-dict as well as dict), keeping committed history exempt and keeping Gate 1 `BLOCKED` governance intact.
     - Add unit tests in `tests/test_report_preflight.py` and `tests/test_finding_guard.py`.

7. **B-9 forensic fixes — `launch-outcome` default `--target` outside the repo + compact CLI stdout (`tools/wave_driver.py`, `tools/round_close.py`, `tools/lifecycle_gate_dispatch.py`):**
   - **Observed defects (B-9 / B-9b transcript `93bdd680`):** (1) `wave_driver.py launch-outcome` (`L4940`–`L5022`) still has no default `--target` outside the repo (unlike `launch-verify`), forcing `--help` lookups and manual clean-checkout creation; (2) `round_close.py report` (`69.8 KB`, `L4778`), `lifecycle_gate_dispatch.py` (`46.7 KB`, `L4900`), and closing `observe`/`resume` (`37.3 KB`, `L5098`) dumped huge JSON/test blobs straight into orchestrator stdout, helping push context to `371,837` tokens.
   - **Acceptance conditions:**
     - In `tools/wave_driver.py::launch_outcome`: when `--target` is omitted, default to a deterministic path outside `root` (via `default_outcome_target(root, out)` under `evidence_retention.SHARE / "outcome"` matching `default_verify_target`) and provision the clean checkout automatically, while preserving explicit `--target` behavior.
     - Keep `round_close.py report` and `lifecycle_gate_dispatch.py --execute --then-commit` stdout compact on green runs (omitting giant embedded markdown/fact echoes and summarizing passed staged-gate unittest runs in compact lines while preserving full failure diagnostics on non-zero exit), preventing multi-ten-KB stdout dumps from bloating orchestrator context.
     - Add unit tests covering `launch-outcome` omitted `--target` and compact stdout on green `report` / `lifecycle_gate_dispatch` runs (preserving full failure diagnostics on red runs).

8. **Complete-defect sweep on `partial`/`failed` cards in `impl-verify/SKILL.md` (`P4`):**
   - **Observed waste (B-9 `IMPL-3` R1 → R2 → R3 → stall → B-9b):** When a card had multiple edge-case bugs, each verification round stopped after finding one defect (R1 Go/Rust, R2 stdlib-dotted, R3 third-party dotted — present since R1), turning a 1-round repair into a 3-round stall plus follow-up cycle.
   - **Acceptance conditions:**
     - Add one concise rule (~250 B) to `impl-verify/SKILL.md` requiring that when a card is `partial` or `failed`, the verifier finishes walking all remaining DoD criteria and boundary/edge cases on that card rather than stopping at the first defect, so one repair round receives the full defect list.
     - Keep `impl-verify/SKILL.md <= 48,000 B` (currently `46,173 B`) and add a contract test verifying the rule.

9. **Budget and release boundaries (execution constraint):**
   - Do **not** raise `ORCHESTRATION_CODE_CAP_BYTES` (`4,324,000 B`; post-B-9 baseline is `4,286,397 B`, **`37,603 B` headroom**), `TARGET_BYTES` (`48,000 B`), or any of the four context-family ceilings (`review 214,000` at `188,939 B`, `delivery 266,000`, `experience 164,000`, `memory 123,000`).
   - Execute B-10 inside `/Users/botmateusz/workspaces/claude/claude-skills-b10` branched from `v16.12.84` (`7f269504`) with Codex Luna delegation (`X-13`).
   - Also update the stale `CLAUDE.md` Gotchas line still claiming writer `TMPDIR` sits inside the worktree (obsoleted by B-8/B-9 `OP-08`).
   - Zero deleted tests; no release acts (`version.txt`, `CHANGELOG.md`, `./install.sh`, `git push`) during the B-10 cycle.

## Proposed (not asked for)

None remaining — `P1`..`P4` accepted, Option A confirmed.

## Open questions

None.

## Out of scope

- **Streaming per-workstream integrators in `tools/workflow_codex.py` (originally from `abdiag v0.12.0` `session-learnings` Entry 2):** Deliberately dropped (Option A) — splitting one wave into N separate `launch-<workstream>.workflow.js` scripts breaks Plumbrule's clean `1 wave = 1 journal = 1 --workflow-dir` invariant across `retain`, `tier_honouring`, and `close-round`, adding permanent dual-mode complexity to 720 KB of core orchestration code for wall-clock-only savings; wait until runtime Workflow supports native non-agent waiting inside one journal.
- Adding host-wall-clock pass/fail thresholds to `Definition of Done` (forbidden by `impl-guide/SKILL.md:511` — performance findings use deterministic structural/work-count observables: subprocess counts, file-read counts, loop nesting, query counts, payload bytes).
- Removing historical 3-stage (`launcher`, `integrator`, `fix`) compatibility or deleting historical tests.
- Raising `ORCHESTRATION_CODE_CAP_BYTES` (`4,324,000 B`), `TARGET_BYTES` (`48,000 B`), or any context-family ceiling.
- Releasing B-9 or B-10 (`version.txt`, `CHANGELOG.md`, `./install.sh`, `git push`).
