# Operator decisions — agy admitted into the 16.12.64 release, repaired through the P1 route and closed landed

**Generated:** 2026-12-02 16:32:29
**Source:** the standing G-162 (a toolkit defect gets a pragmatic review, admission and a release) and Mateusz's continuous mode; coordinator defaults for Mateusz's review (route P1). Operator request in this session (Mateusz, 2026-12-02); source report authored by the implementation owner from the measured agy 1.5.22 install on mac-mini-bot.
**Target:** `/Users/botmateusz/workspaces/claude/claude-skills-hotfix-16164`, branch `claude/hotfix-16164-agy` (hotfix from main 03bbb8c7, 16.12.63), head `feeb49b00a8c8950a53170d8966659146e672296`

## Decisions

| Decision | Question | Answer | Approved scope | Operator | Status |
|---|---|---|---|---|---|
| G-436 | Route for `docs/audits/operator-findings-20261202-1549-antigravity-runtime.md#OP-01`, `docs/audits/operator-findings-20261202-1549-antigravity-runtime.md#OP-02` | admitted into the 16.12.64 release; outside `inline_repair_bound`, so the findings land through the P1 clause of `references/inline-repair.md` in one commit (`--commit-index --targeted-gate`, `Ran 6369 tests in 775.4s across 162 modules (0 failed)`) and close `landed` | the commit below and its `landed` rows | coordinator under G-162 and G-175 | approved |
| G-436-Q1 | Antigravity support: route and model mapping? | Mateusz 2026-12-02: opus->Neon, fable->Carbon, haiku->Hydrogen, sonnet->Neon one effort lower, efforts kept where the line offers them, Google models only; shipped through P1 as the 16.12.64 hotfix from main 03bbb8c7 before further changes; G-423 moves to 16.12.65 | this hotfix | Mateusz | approved |
| G-436-Q2 | Protected delivery under agy | Mateusz wants full functionality; this release refuses the protected steps with a named route, and the agy launch and record adapter is the next cycle (agy records: conversations/*.db, conversation_summaries.db; model and effort present in gen/executor metadata) | follow-up cycle | Mateusz | approved |

## Finding decisions

| Finding | Decision | Confirmed by | Reason | Revisit when | Delivery commit | Read how | Value at decision |
|---|---|---|---|---|---|---|---|
| `docs/audits/operator-findings-20261202-1549-antigravity-runtime.md#OP-01` | landed | coordinator under G-162 (G-436) | landed (G-436): tools/agy_models.py resolves every Claude family and effort to the operator's Google agy model, the adapter reference names the swarm launch and the protected boundary, and every protected step refuses antigravity with a named route before dispatch | agy offers a new model generation or effort, or the agy launch and record adapter lands | `feeb49b00a8c8950a53170d8966659146e672296` | `python3 -m unittest tests.test_agy_models` from the repository root; the observable is unittest's own result line, an exact structural reading | At `03bbb8c7` (16.12.63, before): `FAILED (errors=1)` (tests absent). At `feeb49b00a8c8950a53170d8966659146e672296`: `OK` (the P1 commit's targeted gate, `Ran 6369 tests in 775.4s across 162 modules (0 failed)`) |
| `docs/audits/operator-findings-20261202-1549-antigravity-runtime.md#OP-02` | landed | coordinator under G-162 (G-436) | landed (G-436): install.sh links every skill into ~/.gemini/config/skills when agy is present, idempotently, and uninstall.sh removes them | agy moves its global skills directory | `feeb49b00a8c8950a53170d8966659146e672296` | `python3 -m unittest tests.test_install_contract.AntigravityInstallTests` from the repository root; the observable is unittest's own result line, an exact structural reading | At `03bbb8c7` (16.12.63, before): `FAILED (errors=1)` (tests absent). At `feeb49b00a8c8950a53170d8966659146e672296`: `OK` (the P1 commit's targeted gate, `Ran 6369 tests in 775.4s across 162 modules (0 failed)`) |

## Handoff
- Source: `docs/audits/operator-findings-20261202-1549-antigravity-runtime.md`
- Scope: `docs/audits/operator-findings-20261202-1549-antigravity-runtime.md#OP-01`, `docs/audits/operator-findings-20261202-1549-antigravity-runtime.md#OP-02`
- State: `reviewed`
- Evidence: `feeb49b00a8c8950a53170d8966659146e672296`
- Next: `none`
