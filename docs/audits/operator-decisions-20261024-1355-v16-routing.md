# Operator decisions — 16.7.0 cycle: routing pragmatic review v16 into this release

**Generated:** 2026-10-24 13:55:00
**Source:** Mateusz, 2026-10-24 in this session (`claude-code:7bc9d4b7-c8e0-487e-95a8-e850291067ab`), verbatim: "No to popraw w toolkicie ustalona ścieżka pragmatic review i add to cycle"; the DIX consumer's diagnostic handoff (data) `mkoslacz/discinventoryz` `wip/20260826-1303-treemap-delivery` at `c35d3cc5`, `docs/validation/plumbrule-protected-runtime-feedback-20261024.md`; `docs/audits/pragmatic-review-report-v16.md`
**Target:** `/Users/botmateusz/workspaces/claude/claude-skills-overhead-cuts`, branch `claude/delivery-overhead-cuts-20261013`, head `38d4ef03`

## Context

DIX's protected Codex preflight at toolkit `2f08c8cc` refused `CODEX_RUNTIME_CHANGED: server version differs from launcher` for the ChatGPT.app-bundled `codex-cli 0.163.0-alpha.11.2`. Pragmatic review v16 confirmed the cause in `tools/codex_runtime.py`: the server-side version capture keeps only `X.Y.Z`, so a prerelease never equals its own launcher, and a release launcher beside a prerelease server was wrongly admitted; `tools/launch_preconditions.py`'s minimum check refused every prerelease as well. The sandboxed `CODEX_RUNTIME_DISCONNECTED` is a correct environment refusal. No card of this cycle's first guide owns these files. The first guide's implementation report is committed (`40a89cdc`) and the protected verification has not launched.

## Decisions

| Decision | Question | Answer | Approved scope | Operator | Status |
|---|---|---|---|---|---|
| G-91 | How does pragmatic review v16's finding enter 16.7.0? | by one integration-owner commit before the protected verification, closed `landed` at that commit | `docs/audits/pragmatic-review-report-v16.md#CR-01`: v16's patch (`tools/codex_runtime.py`, `tools/launch_preconditions.py`, `tests/test_codex_runtime.py`) — one whole-SemVer pattern for both readers, whole-string equality kept, a prerelease ranked below its own release at the minimum check, unpinned selection still skipping prereleases — is committed by the integration owner through `lifecycle_gate_dispatch.py --commit-index` after the implementation report and before `launch-verify`, which names its three paths with `--integration-path` and `--integration-repair`. It closes by a `landed` row whose reading is v16's own `Read how` at that commit. | Mateusz (quoted above) | approved |

## Handoff
- Source: `operator instruction in session, 2026-10-24`
- Scope: none — this register decides no finding; G-91 routes v16's finding into this cycle's delivery
- State: `reviewed`
- Evidence: `38d4ef03`; `/Users/botmateusz/.local/share/plumbrule/delivery-evidence/c17-e2e-20261023/readings/v16/`
- Next: `lifecycle_gate_dispatch.py --commit-index` for v16's patch
