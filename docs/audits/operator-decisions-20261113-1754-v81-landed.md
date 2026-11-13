# Operator decisions — pragmatic review v81 CR-01 repaired inline and closed landed

**Generated:** 2026-11-13 17:54:00
**Source:** the standing instructions G-162 ("rob co potrzebne dla tamtej sesji przez pragmatic review, decyzje odkladaj na pozniej, a teraz rob co trzeba i wydawaj kolejne wersje") and G-175 ("zeby nie mnozyc releasow"); the consumer session `spa-24`'s report of 2026-11-13; the inline-repair authorization `docs/audits/operator-findings-20261030-1233-inline-repair-and-opus-high.md#OP-01`
**Target:** `/Users/botmateusz/workspaces/claude/claude-skills-overhead-cuts`, branch `claude/delivery-overhead-cuts-20261013`, head `c3c6573b51126ea84ea86a4f44d0f8ebbc1baba6`

## Context

`docs/audits/pragmatic-review-report-v81.md` CR-01 (❌ crit.): `round_evidence.plan_admission` read the plan with the same reader as `prepare` and `declare` but never refused an agent whose cards read empty or whose tier was not single, so the spa-24 guide's agent line with text after its card list was admitted while editable and refused by `prepare` once committed. `/add-to-cycle` read its conditions at this head: nothing staged, and no wave, close-round or protected owner of this repository in flight; 16.12.11 is released and its cycle complete. The fix is +3 lines in one tool file and one added test, inside `references/inline-repair.md`'s bound, committed with an `Inline-repair:` trailer after a passing targeted gate (`Ran 4428 tests in 3614.2s across 74 modules (0 failed)`). v81 Q1 to Q3 are deferred to the operator.

## Decisions

| Decision | Question | Answer | Approved scope | Operator | Status |
|---|---|---|---|---|---|
| G-226 | `/add-to-cycle` verdict and route for `docs/audits/pragmatic-review-report-v81.md#CR-01` | repaired inline and closed `landed`; released as 16.12.12 | The inline commit below and its `landed` row | Mateusz (standing instructions G-162 and G-175; inline-repair authorization `docs/audits/operator-findings-20261030-1233-inline-repair-and-opus-high.md#OP-01`) | approved |

## Finding decisions

| Finding | Decision | Confirmed by | Reason | Revisit when | Delivery commit | Read how | Value at decision |
|---|---|---|---|---|---|---|---|
| `docs/audits/pragmatic-review-report-v81.md#CR-01` | landed | Mateusz (standing instructions G-162 and G-175; inline-repair authorization `docs/audits/operator-findings-20261030-1233-inline-repair-and-opus-high.md#OP-01`) | landed (G-226): `plan_admission` refuses an agent line of the wave whose cards read empty or whose tier is not single, naming the line shape; `tests/test_round_evidence.py` gains `RoundEvidenceTests.test_the_dry_run_refuses_an_agent_line_prepare_cannot_read` | a committed guide that `plan-admission` admitted is refused by `prepare` for an unreadable agent line | `c3c6573b51126ea84ea86a4f44d0f8ebbc1baba6` | From the toolkit root under measurement: `python3 -c "import pathlib,subprocess,sys,tempfile;g=subprocess.run(['git','-C','/Users/botmateusz/workspaces/szallas-apps-master/spa/spacz_web_corp','show','ff85a2605f1aa455135433a08cf39bdd04372b8b:docs/plumbrule/impl-guides/operator-findings-20261113-1553-mr1-review-fixes-impl-guide-20261113-1600.md'],capture_output=True,check=True).stdout;t=tempfile.TemporaryDirectory();p=pathlib.Path(t.name,'guide.md');p.write_bytes(g);r=subprocess.run([sys.executable,'tools/round_evidence.py','plan-admission','--guide',str(p),'--wave','2'],capture_output=True,text=True);print(r.returncode,r.stderr.splitlines()[:1]);t.cleanup()"`. It runs the CLI on the committed guide blob and prints the integer exit status and the first stderr line, whole. This is an exact structural reading, not a substring match | At `c3c6573b51126ea84ea86a4f44d0f8ebbc1baba6^`: `0 []`. At `c3c6573b51126ea84ea86a4f44d0f8ebbc1baba6`: `1` and a first stderr line beginning `round evidence blocked: wave 2: Agent 3's plan line reads cards [] and tier 'high'` |

## Handoff
- Source: `docs/audits/pragmatic-review-report-v81.md`
- Scope: `docs/audits/pragmatic-review-report-v81.md#CR-01`
- State: `reviewed`
- Evidence: `c3c6573b51126ea84ea86a4f44d0f8ebbc1baba6`
- Next: `none`
