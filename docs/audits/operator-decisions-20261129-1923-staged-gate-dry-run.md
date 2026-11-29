# Operator decisions — the staged-gate dry run is admitted and wired into every report producer

**Generated:** 2026-11-29 19:23:32
**Source:** Mateusz's answer "D10-A" in this session's chat on 2026-11-29 to a /guide-me walkthrough on `docs/audits/pragmatic-review-report-v146.md#CR-01` (D10-A: land `round_close.py preflight --staged-gate`, opt-in, and write it into the signer, verifier and outcome-owner procedures; D10-B move all 32 rules into `tools/report_preflight.py`; D10-C keep `docs/audits/operator-decisions-20261128-0803-v119-cr03-shared-payload-codec.md`)
**Target:** `/Users/botmateusz/workspaces/claude/claude-skills-overhead-cuts`, branch `claude/delivery-overhead-cuts-20261013`, head `fda5e6b6c0a56a138b14f854cc073865dba7ed83`

## Decisions

| Decision | Question | Answer | Approved scope | Operator | Status |
|---|---|---|---|---|---|
| G-399 | Does `docs/audits/pragmatic-review-report-v146.md#CR-01` re-open G-363's rejected verifier-run staged dispatcher in the form of an opt-in dry run in a disposable clone under TMPDIR? | "D10-A": yes; land the dry run (`round_close.py preflight --staged-gate`) and wire it into every report producer's procedure (signer brief, protected verifier payload, protected outcome payload, the producing skills' preflight step), superseding G-363's D2-B rejection for this form only | the v147 scoped review and its one patch (mechanism plus wiring), its P1 landing and the 16.12.50 release; G-363's shared payload codec stays | Mateusz ("D10-A", 2026-11-29) | approved |

## Handoff
- Source: `docs/audits/pragmatic-review-report-v146.md`
- Scope: none
- State: `reviewed`
- Evidence: `fda5e6b6c0a56a138b14f854cc073865dba7ed83`
- Next: `none`
