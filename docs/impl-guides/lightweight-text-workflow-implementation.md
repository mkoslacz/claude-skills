# Lightweight text workflow — implementation report

Date: 2026-08-02  
Branch: `codex/lightweight-text-pipeline`  
Pre-graph baseline: `2db77e3465bfda148cf7433a1cfa518ee8ce147e`  
Implementation commit: `f1f4cad`

## Result

The active review-lineage graph was replaced with one small Markdown contract backed by stable
finding/card IDs, exact document paths, Git history, and independent verification. The change
removes the runtime, live state directory, sidecar protocol, graph-specific tests, receipts,
generated manifests, and orchestration machinery from the active workflow.

The implementation deliberately preserved current `design-prototype` functionality. Its tools,
templates, and tests are unchanged; only obsolete graph/terminal handoff prose was removed from
its skill instructions.

## Implemented scope

- Added `references/review-lifecycle.md` as the complete cross-skill state contract.
- Restored review and implementation skills toward their pre-graph form, then added only the
  shared handoff block and stable-ID rules needed to connect reports.
- Rewrote `conversion-review`, `ux-review`, `legal-review`, `merge-reviews`, and `open-threads`
  to load detailed area references on demand instead of carrying orchestration instructions.
- Made `impl-guide`, `start-impl`, `impl-verify`, and `open-threads` auto-select only artifacts
  carrying the five-field lightweight handoff. Older artifacts remain readable but require an
  explicit path.
- Removed the active `.review-lineage/` state, the `lineage/` runtime, graph contracts, graph
  fixtures, graph tests, and graph-only orchestration tools.
- Simplified project documentation, CI contracts, and the skill-size check. The size policy is
  now a 30,000-byte target and a 50,000-byte hard cap with no waiver registry.
- Bumped the toolkit version to `5.0.0`.

## Cost change

- Skill instruction payload: 496,434 B → 235,416 B (`-52.6%`).
- Repository change: 238 files, 1,993 insertions, 84,298 deletions.
- Removed graph runtime: 16,577 lines, plus graph-specific tests and fixtures.
- Active lifecycle overhead: one 56-line shared reference and a five-field handoff in saved
  artifacts. There is no lifecycle runtime or mandatory state-generation command.

`design-prototype/SKILL.md` remains above the 30 KB target because its current feature contract
was explicitly preserved; it remains below the 50 KB hard cap.

## Recovery and compatibility boundary

- `.review-lineage-archive/20260731-v4/` remains tracked, unchanged, and inert as historical
  recovery material.
- Existing `refs/review-lineage/v4/transactions/*` remain in local Git as recovery refs. Nothing
  in the active workflow reads or writes them.
- Existing graph-era reports remain historical evidence. Without the new five-field handoff they
  cannot be silently auto-selected as current workflow state.
- No branch was merged, pushed, or deployed by this implementation.

## Verification

All checks passed after the reset:

- `python3 -m unittest discover -s tests -t .` — 22 tests.
- `python3 tools/skill_payload_budget.py`.
- `python3 -m ruff format --check .`.
- `python3 -m ruff check .`.
- `python3 -m mypy` — 2 source files.
- ShellCheck for every tracked shell script.
- `npm run test` in `design-prototype/tools` — 69 tests.
- `npm run test:coverage` in `design-prototype/tools`.
- `npm run format:check` in `design-prototype/tools`.
- `npm run lint` in `design-prototype/tools`.
- `./install.sh` — 18 repository skills linked for Claude Code and Codex.

## Deviations

The request was implemented without restoring the repository byte-for-byte to the pre-graph
commit. Current prototype functionality and useful post-baseline skill content were retained;
only graph coupling was removed. Historical archive data and local Git transaction refs were
also retained because they have no token/runtime cost in the active workflow and preserve a
recovery path.

## Handoff

- Source: `operator request`; `docs/audits/code-review-report-v9.md`
- Scope: active review → plan → implementation → verification workflow and graph-coupled skills
- State: `implemented`
- Evidence: `f1f4cad`; checks listed in this report
- Next: independent review of `f1f4cad`, or `none` if the branch is accepted as-is
