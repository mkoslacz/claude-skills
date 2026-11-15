# Operator decisions — the v86 verification's IV-01 repaired and closed landed

**Generated:** 2026-11-15 22:36:00
**Source:** Mateusz's answer in this session's chat on 2026-11-15 through AskUserQuestion, quoted verbatim: "P1 landed (Recommended)" — the operator-confirmed fix through `--commit-index --targeted-gate` without the inline bound
**Target:** `/Users/botmateusz/workspaces/claude/claude-skills-overhead-cuts`, branch `claude/delivery-overhead-cuts-20261013`, head `e43e3044d2b16d842cf2085235b5f3510f93eb37`

## Decisions

| Decision | Question | Answer | Approved scope | Operator | Status |
|---|---|---|---|---|---|
| G-251 | Route and closure for `docs/impl-guides/pragmatic-review-report-v86-impl-guide-20261115-1059-verify-report-20261115-2140.md#IV-01` before the 16.12.14 release | an operator-confirmed fix committed through `--commit-index --targeted-gate` (no inline bound), closed `landed` | the commit below and its `landed` row | Mateusz ("P1 landed (Recommended)", 2026-11-15) | approved |

## Finding decisions

| Finding | Decision | Confirmed by | Reason | Revisit when | Delivery commit | Read how | Value at decision |
|---|---|---|---|---|---|---|---|
| `docs/impl-guides/pragmatic-review-report-v86-impl-guide-20261115-1059-verify-report-20261115-2140.md#IV-01` | landed | Mateusz ("P1 landed (Recommended)", 2026-11-15) | landed (G-251): verification draft preflight runs `round_close._verification_iv_severities`, so an `IV-nn` Severity cell outside critical, medium and low is refused by ref and cell before publication; `tests/test_report_preflight.py` gains `VerificationIVSeverityPreflightTests` | a committed verification report again carries an `IV-nn` Severity cell `resume` refuses | `e43e3044d2b16d842cf2085235b5f3510f93eb37` | From the toolkit root under measurement run `python3 -c "import subprocess,sys,tempfile,pathlib;b=chr(124);R='docs/impl-guides/pragmatic-review-report-v86-impl-guide-20261115-1059-verify-report-20261115-2140.md';t=pathlib.Path(R).read_text(encoding='utf-8');o=b+' IV-01 '+b+' Fail-late check '+b+' 💡 low '+b;assert t.count(o)==1;d=tempfile.TemporaryDirectory();p=pathlib.Path(d.name,'draft.md');p.write_text(t.replace(o,b+' IV-01 '+b+' Fail-late check '+b+' ⚠️ high '+b),encoding='utf-8');r=subprocess.run([sys.executable,'tools/round_close.py','preflight','--root','.','--draft',str(p),'--artifact-path',R,'--role','verification','--source-report','docs/audits/pragmatic-review-report-v86.md','--source-report','docs/audits/operator-findings-20261115-1059-convention-fit.md'],capture_output=True,text=True);d.cleanup();print(r.returncode,r.stdout.strip())"`; proxy: the IV-01 row is located by its exact first three cells only to build the input, the reading is preflight's exit status and JSON; negative control: the same command keeping `💡 low` with the `## Handoff` heading renamed → `1`, `mechanically_valid` false | At `e43e3044d2b16d842cf2085235b5f3510f93eb37^`: `0` with `"errors":[]` and `"mechanically_valid":true`. At `e43e3044d2b16d842cf2085235b5f3510f93eb37`: `1` with `"errors":["resume: docs/impl-guides/pragmatic-review-report-v86-impl-guide-20261115-1059-verify-report-20261115-2140.md#IV-01 Severity cell '⚠️ high' is not critical, medium or low"]` and `"mechanically_valid":false` |

## Handoff
- Source: `docs/impl-guides/pragmatic-review-report-v86-impl-guide-20261115-1059-verify-report-20261115-2140.md`
- Scope: `docs/impl-guides/pragmatic-review-report-v86-impl-guide-20261115-1059-verify-report-20261115-2140.md#IV-01`
- State: `reviewed`
- Evidence: `e43e3044d2b16d842cf2085235b5f3510f93eb37`
- Next: `none`
