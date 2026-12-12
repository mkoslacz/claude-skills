# Specification — Package B-11: Pareto model/effort routing & Codex consumer ergonomics

**Toolkit version:** 16.12.86
**Target:** `/Users/botmateusz/workspaces/claude/claude-skills`, feature branch `claude/b11-pareto-routing-and-codex-ergonomics-20261212` from `5d7fdacc` (`v16.12.86`)
**Input:** Mateusz's 2026-12-12 review of five live Codex runs (`shortcuts_cheatsheet` v7, `StreamDock` v2 & review-cycle, `asystent-2`, `operating-system-brain`, `ab-test-diagnosis` v015) plus Artificial Analysis Intelligence/Cost/Time Pareto tables for GPT-6.x (`gpt-6.3-astra`, `gpt-6.2-sol`, `gpt-6.1-terra`, `gpt-6-luna`) and Claude 5.x (`claude-fable-5-2`, `claude-opus-5-5`, `claude-sonnet-5-5`, `claude-haiku-5-5`), verified against live `codex app-server` `model/list` (`codex-cli 0.177.3`) and `~/.claude/cache/model-catalog`.
**Status:** accepted by operator (2026-12-12) and promoted to `docs/audits/operator-findings-20261212-2030-b11-pareto-routing-and-codex-ergonomics.md`

## Asked for

1. **Pareto model & effort routing for Codex and Claude (`OP-01`)** — Replace the legacy "strongest accepted effort" rule and stale October calibration in `references/runtime-execution.md` and `tools/launch_preconditions.py` with explicit Pareto-optimal model/effort pairs confirmed live in `model/list` and `~/.claude/cache/model-catalog`:
   - **Codex (`codex-cli 0.177.3`):**
     - `economy` (plus cardless `coordination`, `research and drafting`, `probe`, mechanical evidence, signer): `gpt-6.1-terra` at `low` (index 29, $0.071, 1.3 min — dominates `gpt-6-luna:high` and `gpt-6-luna:max` on intelligence, cost, and time)
     - `standard/default` (well-planned implementation cards): `gpt-6.2-sol` at `low` (index 41, $0.18, 1.8 min — cheaper and 4.7x faster than `gpt-6-luna:max`, equal intelligence to `claude-sonnet-5-5:high`)
     - `standard/promoted` / retry: `gpt-6.2-sol` at `medium` (index 52, $0.41, 4.0 min)
     - `high/default` (`impl-verify`, `outcome-review`, `extended-code-review`, `synthesis`, `high` cards): `gpt-6.3-astra` at `high` (index 61, $1.95, 4.1 min)
     - `high/promoted` (`planning` / architecture / 1st escalation): `gpt-6.3-astra` at `xhigh` (index 62, $2.74, 5.6 min)
     - top retry rung (escalation from `high/promoted`): `gpt-6.3-astra` at `max` (index 64, $6.13, 12.5 min) — **never auto-select `persistent`** (index 63, $18.53, ~60 min anti-Pareto trap)
   - **Claude (`~/.claude/cache/model-catalog`):**
     - `economy`: `claude-haiku-5-5` at `medium` (report drafter keeps `claude-sonnet-5-5` at `medium`)
     - `standard/default`: `claude-sonnet-5-5` at `high`
     - `standard/promoted` / retry: `claude-fable-5-2` at `low` (index 54, $3.10, 5.6 min — dominates `claude-opus-5-5:high`)
     - `high/default`: `claude-fable-5-2` at `medium` (index 56, $3.80, 6.7 min)
     - `high/promoted` (`planning` and `high` retry): `claude-fable-5-2` at `high` (index 62, $9.08, 15.3 min — dominates `claude-opus-5-5:max` and `claude-fable-5-2:xhigh`; update `tools/launch_preconditions.py` planning-effort check accordingly; never auto-select `xhigh` or `max` on Fable 5.2)

2. **Pre-admission `same-HEAD` host gate evidence & read-only `gate-reuse` (`OP-02`)** — (a) Eliminate pointless round-1 `GLOBAL_GATE` stops (`D1-A`) in `review-cycle` when protected Codex verifiers run inside the macOS sandbox on repos whose full gate requires host-only tools (headless Chrome/Playwright, SwiftPM, Xcode, external volumes). Make `same-head-gate-before-verify` (`protected_gate_evidence.py snapshot` → host `gate-run` → `bind` on the exact post-report HEAD, bound into verifier admission before launch) an explicit pre-dispatch step in `review-cycle/SKILL.md` and `references/runtime-execution.md`. (b) Fix `tools/round_evidence.py::_python_identity` so `gate-reuse` works in read-only protected verifier shells without requiring a writable temporary directory (run `interpreter -B -P -c ...` from `/`, falling back to `TemporaryDirectory` only for pre-3.11 interpreters that reject `-P`; observed forcing a redundant 2,503-test rerun in `asystent-2` Round 3).

3. **Card spelling normalization in `tools/report_kit.py` (`OP-03`)** — Normalize card IDs (`IMPL-1` ↔ `IMPL-01`) via `tier_honouring.normalise_card` in `verify_collections_cover_runs` and report-kit assembly so zero-padded guide headings and unpadded worker receipts no longer cause false refusals (observed in `asystent-2`).

4. **Read-only historical compatibility for committed `not-read-recovery` reports (`OP-04`)** — Restore minimal read-only parsing in `references/finding_guard.py` for already-committed historical `Mode: not-read-recovery` / `## Recovery evidence` outcome reports (observed in `asystent-2`'s `2026-10-05` report after `debloat` `e516b5db`), while continuing to refuse any *newly authored* recovery report added after `--base`.

5. **Recognize `verify*` test scripts in `tools/review_facts.py` (`OP-05`)** — Extend `TEST_NAME` in `tools/review_facts.py` so `verify-*.cjs` / `verify_*.py` scripts (observed in `StreamDock`) are classified as tests rather than production modules in `module_test_map.zero_test_mentions` and `file_sizes`.

6. **Consumer ergonomics `R11` and `R12` (`OP-06`)** — (a) `R11`: Add `require_gate_command_for_root` in `tools/wave_driver.py` and call it in `close-round` so foreign repositories lacking Plumbrule's own `tools/concurrent_test_run.py` / `tools/skill_payload_budget.py` refuse cleanly upfront naming `--gate-command` and `CLAUDE.md` `## Quality gates` instead of running Plumbrule's own hardcoded `QUALITY_GATE_COMMANDS`. (b) `R12`: Add a deterministic `signer-decisions` subcommand to `tools/report_kit.py` emitting the exact JSON object (`signer_run_id`, `report_sha256`, `card_outcomes`) required by `round_close.py report-author --role signer --decisions`.

7. **Swift runner allowlist in `tools/probe_runner.py` + wave worktree cleanup (`OP-07`)** — (a) Add `swift` and `xcrun` to `ALLOWED_COMMAND_NAMES` in `tools/probe_runner.py` with Swift XCTest collection/identity support so Swift consumer repos (`Cheatboard`, `Manager IDE Mac`) can run managed mutation probes. (b) Add the `wave-worktree-cleanup` rule in `start-impl/SKILL.md` (and verify `codex_wave.py` guidance) keeping wave writer worktrees under `.plumbrule/tmp.noindex/waves/` and removing clean merged worktrees at wave closeout.

8. **Finite-shape contract for heuristic / regex / NLP cards (`OP-08`)** — Grounded in two live 4-round `STALL` stops in 24 hours (`B-10` `OP-01` `tools/review_perf_facts.py` and `ab-test-diagnosis v015` `OP-06` `scripts/readout.py` deadline/date parser, which stalled at Round 4/5 after receiving 7 new synthetic English phrasings every round). Add `finite-shape-contract` to `impl-guide/SKILL.md` (cards implementing regex, text-matching, or NLP/heuristic detectors MUST declare a closed `Supported shapes` list and explicit `Out-of-scope shapes` pinned by tests in their DoD) and to `impl-verify/SKILL.md` (apply `exhaust-all-defects` within the declared boundary; record synthetic counterexamples outside declared shapes as low/advisory notes rather than `partial` verdicts that force non-converging repair loops).

## Proposed (not asked for)

None remaining — all P0, P1, and evening-cycle items (`OP-01`..`OP-08`) are approved and promoted; greenfield file-size reminders remain deferred out of scope.

## Open questions

None.

## Out of scope

- `R13` (partial initial round `--cards` state-machine redesign — explicitly dropped).
- Parked Guardian branches `v168` / `v169`.
- Re-introducing active `not-read-recovery` creation/execution machinery (only read-only compatibility for already-committed historical reports is in scope).
- Raising `ORCHESTRATION_CODE_CAP_BYTES` (`4,324,000 B`), `TARGET_BYTES` (`48,000 B`), or any family context ceiling; merging to `main`, bumping `version.txt`, editing `CHANGELOG.md`, running `./install.sh`, or pushing.
