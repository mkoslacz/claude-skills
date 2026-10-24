# Operator decisions — 16.7.0: pragmatic review v16 delivered without a card

**Generated:** 2026-10-24 13:59:00
**Source:** G-91 (`docs/audits/operator-decisions-20261024-1355-v16-routing.md`); Mateusz, 2026-10-24, verbatim: "No to popraw w toolkicie ustalona ścieżka pragmatic review i add to cycle"
**Target:** `/Users/botmateusz/workspaces/claude/claude-skills-overhead-cuts`, branch `claude/delivery-overhead-cuts-20261013`, head `3e29e346154b8da2f82662e6bf69343e74381f4b`

## Context

v16's patch landed as an integration-owner commit at `3e29e346154b8da2f82662e6bf69343e74381f4b` (`tools/codex_runtime.py`, `tools/launch_preconditions.py`, `tests/test_codex_runtime.py`); at that commit `tests.test_codex_runtime` and `tests.test_launch_preconditions` passed, ruff and mypy were clean. The row was read by v16's own `Read how` at `3e29e346154b8da2f82662e6bf69343e74381f4b` in a disposable `git clone --shared` (status empty afterwards); evidence `/Users/botmateusz/.local/share/plumbrule/delivery-evidence/c17-e2e-20261023/landed-out/v16-cr01.txt` and `v16-real.txt`.

## Decisions

| Decision | Question | Answer | Approved scope | Operator | Status |
|---|---|---|---|---|---|
| G-92 | Close pragmatic review v16's finding, delivered without a card? | yes, `landed` | The row below. | Mateusz (G-91) | approved |

## Finding decisions
| Finding | Decision | Confirmed by | Reason | Revisit when | Delivery commit | Read how | Value at decision |
|---|---|---|---|---|---|---|---|
| `docs/audits/pragmatic-review-report-v16.md#CR-01` | landed | Mateusz (G-91) | landed (G-91): the Codex launcher and server versions are compared as whole SemVer strings, prerelease and build included; the minimum check ranks a prerelease below its release | the reading prints `prerelease-equal … refused=CODEX_RUNTIME_CHANGED` or `control-prerelease-server … status=ready` again | `3e29e346154b8da2f82662e6bf69343e74381f4b` | `python3 -B /Users/botmateusz/.local/share/plumbrule/delivery-evidence/c17-e2e-20261023/readings/v16/prerelease_identity.py .` | `prerelease-equal … exit=0 status=ready server_version='codex-cli 0.162.0-alpha.2' model_list_requests=1`; `prerelease-dix … status=ready`; `build-equal … status=ready`; controls `prerelease-differs`, `release-server`, `prerelease-server` refused `CODEX_RUNTIME_CHANGED`; `prerelease-of-minimum` refused `DELEGATED_MODEL_UNREACHABLE`; `control-stable` ready — at `3e29e346154b8da2f82662e6bf69343e74381f4b`; on this host's ChatGPT.app bundle (`codex-cli 0.162.0-alpha.2`) `real_bundled_preflight.py` printed `exit=0 status=ready … models=9`, no model turn |

## Handoff
- Source: `operator instruction in session, 2026-10-24`
- Scope: `docs/audits/pragmatic-review-report-v16.md#CR-01`
- State: `reviewed`
- Evidence: `3e29e346154b8da2f82662e6bf69343e74381f4b`
- Next: `wave_driver.py launch-verify` for the first guide
