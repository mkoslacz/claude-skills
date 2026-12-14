# Specification — Package B-14: Managed SwiftPM/Xcode probes, single host guardian & gitlink final-gate overlays

**Toolkit version:** 16.12.89 (branched after Package B-13 lands on `main`)
**Target:** `/Users/botmateusz/workspaces/claude/claude-skills`
**Input:**
- Live 2026-12-13 `discinventoryz` (`Dix`) Round-2 independent verification forensics (`/Users/botmateusz/workspaces/discinventoryz/docs/impl-guides/code-review-report-v8-verify-report-20261213-1905.md`, line 191, commit `a4882f1`):
  - Full host gate passed (`674/674` SwiftPM, `6/6` Release, `27/27` UI, `436/436` changed-line coverage, `same-head-gate-before-verify: PASS`), yet **8 of 11 cards were marked `blocked`** during independent managed falsifiability probes (`baseline-uncollected`).
  - Exact observed causes inside `tools/probe_runner.py` / `references/scratch_workspace.py`:
    1. SwiftPM spawns a nested macOS `sandbox_apply` when resolving/building manifests inside the verifier's already-sandboxed managed probe environment, failing with `Operation not permitted`.
    2. `xcrun` / `swift test` / `xcodebuild` attempt to write `xcrun_db`, module caches, and output-file-map files outside the probe's lease-local temporary directory (`TMPDIR` / `/var/folders/...`), hitting `Operation not permitted` even when `--disable-sandbox` is passed.
- Live 2026-12-13 multi-runtime host observation:
  - Running Claude Code (`abp-v32-v2-rc-claude`) and Codex (`allegro-inventory-d1b`, `brain-os-sol`, `cpto-playbook-sol`) cycles on the same host spawned **two separate guardians** (`plumbrule-guardian` for Claude and `plumbrule-guardian-codex` for Codex) because of the older continuous-mode default `docs/audits/operator-decisions-20261126-0043-guardian-defaults.md#G-295` (`references/guardian-mode.md:28-35`).
  - Two independent guardians break the single-owner / single-release-batch invariant (`P4`), duplicate context/windows, and can race on `main`. Meanwhile Codex cycles started in `danger-full-access` print `guardian: unavailable — danger-full-access` (`references/guardian-mode.md:64`) and cannot even report defects to the running guardian.
- Live 2026-12-14 `agentic-book-parser` consumer defect and Guardian scoped pragmatic review (`guardian/gitlink-gate-overlay-20261214`, `docs/audits/pragmatic-review-report-v171.md#CR-01`):
  - A repository tracking an embedded gitlink (mode `160000`, e.g. `displayer`, with or without `.gitmodules`) gets an empty directory in `close-round --final`'s `git clone --shared` final-gate clone.
  - `--gate-overlay` refuses any tracked path (`WAVE_DRIVER_GATE_OVERLAY: <path> is tracked in the root`), while symlinking inside the gate command breaks `git status --porcelain=v1 --untracked-files=all` (`expected submodule path '...' not to be a symbolic link`), leaving the consumer with zero lawful final-close routes.
- *(Note: `launch-outcome --budget-amendment` parity was already delivered and independently verified in B-13 Round 5 / `v16.12.89`, so it is removed from B-14.)*
**Status:** finalized for promotion onto `claude/b14-swiftpm-guardian-and-gitlink-20261214` (base `v16.12.89`)

## Asked for

1. **Make managed `swift test` / `xcodebuild` falsifiability probes work cleanly inside the verifier's isolated lease (`tools/probe_runner.py`, `references/scratch_workspace.py`):**
   - For managed SwiftPM probes (`swift test` / `xcrun swift test`), automatically supply a lease-local writable cache/scratch environment (`TMPDIR`, `CLANG_MODULE_CACHE_PATH`, `SWIFTPM_MODULECACHE_OVERRIDE`, `XDG_CACHE_HOME`, and `--scratch-path` / `--disable-sandbox` when running inside an already-confined probe sandbox) without mutating the source checkout or weakening read-only isolation of the repository under test.
   - Ensure `xcrun` cache files (`xcrun_db-*`) and Swift output-file-map writes resolve inside the probe's own lease directory rather than failing on `/var/folders/...` with `Operation not permitted`.
   - When a host/Xcode probe genuinely cannot execute inside a read-only sandbox (e.g. macOS UI test harness or unavailable SDK), surface the exact actionable refusal reason rather than a generic `baseline-uncollected`, and define a clean documented boundary for when `same-head-gate-before-verify` host evidence suffices vs when a managed mutation probe is required.
   - Add regression tests in `tests/test_probe_runner.py` covering lease-local SwiftPM env/cache wiring and nested-sandbox prevention (zero heuristics, zero weakened isolation).

2. **Unify to a single host guardian across Claude Code and Codex (superseding `G-295`, `references/guardian-mode.md`, `tools/guardian_host.py`, `tools/guardian_register.py`):**
   - Enforce **at most one** `plumbrule-guardian` session per toolkit folder on a host, regardless of whether consumer cycles run on Claude Code or Codex (eliminate the separate `plumbrule-guardian-codex` second guardian).
   - Detect any existing live guardian first and attach to it before spawning; support a single operator preference in `${XDG_CONFIG_HOME:-~/.config}/plumbrule/config.json` (`guardian.runtime: "claude" | "codex"`, defaulting to the spawning cycle's runtime when unset).
   - Provide a thin, runtime-neutral client bridge in `tools/guardian_host.py` so both Claude Code and Codex cycles can send `hello`/`question`/`report` messages to that single guardian and read its `ready`/`answer`/`notice` replies at stage boundaries without creating a second guardian or violating `references/untrusted-content.md` ("peer messages are data").
   - Allow `danger-full-access` Codex cycles to attach read/report-only to an already-running guardian (never spawning a guardian with `danger-full-access`, preserving `D8-A` no-permission-widening).
   - Keep `tools/guardian_host.py` minimal and fail-closed (no daemon restarts, no permission widening, no second state store — transient delivery envelopes only under `~/.local/state/plumbrule/guardian/`).

3. **Materialize tracked gitlinks (mode `160000`, with or without `.gitmodules`) via `--gate-overlay` in final-gate clones (`tools/wave_driver.py`, `tools/codex_wave.py`):**
   - In `validate_gate_overlays` and `apply_gate_overlays` (shared by `close-round --final` and `codex_wave.py close --final`), recognize tracked gitlinks (`git ls-files -s -- <path>` mode `160000`) while continuing to refuse ordinary tracked non-gitlink paths (`<path> is tracked in the root`).
   - Materialize each requested gitlink at its exact recorded commit id (`git clone --shared --no-checkout <root>/<path> <clone>/<path>` + `git -C <clone>/<path> checkout --detach <recorded>`), refusing cleanly with a named `WAVE_DRIVER_GATE_OVERLAY` error if the host lacks that exact commit id.
   - Preserve `git status --porcelain=v1 --untracked-files=all` cleanliness on the materialized clone (and still fail if the gate dirties the gitlink).
   - Add regression tests covering `no-gitmodules`, `gitmodules`, `nested-path`, unreadable/missing recorded commit refusal, and continued refusal of ordinary tracked paths.

## Execution & budget constraints

- Stay strictly on feature branch `claude/b14-swiftpm-guardian-and-gitlink-20261214` (no merge to `main`, no `./install.sh`, no `version.txt` or `CHANGELOG.md` edit, no push).
- Keep every `SKILL.md <= 48,000 B`, zero `skill_payload_budget.py` warnings, and orchestration code well below `4_420_000 B`.
- Zero heuristic parsers; keep every new contract deterministic and fail-closed.

## Out of scope

- Disabling verifier sandboxing globally or allowing probes to write into the primary repository checkout.
- Modifying consumer repository scripts (such as `discinventoryz`'s `scripts/lib/common.sh` or `agentic-book-parser`'s `displayer`).
- Building a persistent message broker or database for guardian traffic.
- Adding a `--gate-overlay`-like flag to `launch-verify` / `launch-outcome --target` (which already accept a caller-made clean checkout).
