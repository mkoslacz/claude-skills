# Operator decisions — the 16.6.0 specification's proposals and open questions

**Generated:** 2026-10-22 09:11:57
**Source:** operator instruction in session, 2026-10-22 — Mateusz's standing instruction "nie pytaj tylko działaj" (take the recommended option at every gate and record it), his 2026-10-22 mandate quoted in `docs/audits/operator-decisions-20261022-0817-cycle-delegation-and-pipeline-findings.md`, and "czysto, szybko, oszczednie i jakosciowo"
**Target:** `/Users/botmateusz/workspaces/claude/claude-skills-overhead-cuts`, branch `claude/delivery-overhead-cuts-20261013`, head `7a9d980115f9561d31e9120852d5738f6d4e421e`

## Context

The specification `docs/specs/consumer-routes-and-pipeline-cuts-20261022-0930.md` (`7a9d9801`) labels four proposals and four open questions. operator-brief promotes only what the operator accepted, so each one is answered here, by the recommended option, before the source report `docs/audits/operator-findings-20261022-0930-consumer-routes-and-pipeline-cuts.md` is promoted. The consumer intake window closed with replies from asystent-2 and Litoralul and none from SPA; SPA's needs are its scope items 9–14.

## Decisions

| Decision | Question | Answer | Approved scope | Operator | Status |
|---|---|---|---|---|---|
| G-34 | P1: does close-round record its argv and a per-wave run count and keep an earlier run's record? | yes | Folded into OP-17; it is what makes scope item 15's own acceptance ("read from each run's count and argv") readable. No mandatory-path bytes. | Mateusz (standing instruction; recommended option) | approved |
| G-35 | P2: is a pipeline-only IV declared as a fifth `Reach:` class `pipeline`, or as a separate `subject:` clause? | the `pipeline` class | Folded into OP-20: one clause, one reader (`iv_reach_declaration_defect`); about 400 B on the delivery mandatory path. | Mateusz (standing instruction; recommended option) | approved |
| G-36 | P3 (consumer instructions document `.plumbrule/full-gate-boundary.json`) and P4 (close-round reuses a same-head exit-0 gate record rather than moving its old log aside) | deferred | Not promoted. P3 becomes a line of the 16.6.0 consumer instructions only if OP-23 lands; OP-18 keeps accepting either repair, so the implementer takes the smaller one. | Mateusz (standing instruction; recommended option) | approved |
| G-37 | Litoralul intake item 3b (redo a completed integrator stage) and item 6 (relayed decisions carry source and time): findings? | no | 3b carried no refusal text, so nothing names a gap to card; Litoralul is asked for it with the release note. Item 6 is orchestrator practice, not a toolkit rule; the decisions JSON format stays. | Mateusz (standing instruction; recommended option) | approved |
| G-38 | Does asystent-2's intake get a finding of its own? | no | Its four items already read their target at `be960ff5` (the source report's C-01, E-05): `finding_guard.py check` on asystent-2 exits 0 with both ERROR lines gone. `docs/audits/pragmatic-review-report-v5.md#CR-03`'s card keeps that check at exit 0 as its regression pin, and the release note asks asystent-2 to re-measure. | Mateusz (standing instruction; recommended option) | approved |
| G-39 | What are this cycle's guide roots, and what is wave 1? | three roots: the 0930 operator-findings report, `docs/audits/pragmatic-review-report-v4.md`, `docs/audits/pragmatic-review-report-v5.md`; wave 1 is the `launch-outcome` agent alone (OP-01, OP-02) | The v4 and v5 CR rows are cited by their own refs, never duplicated as OPs. After wave 1 closes, cycle B's closing `/outcome-review` (G-32) runs for both of its roots before any wave carrying v4 CR-01 or OP-03..OP-05. | Mateusz (standing instruction; session prompt ordering) | approved |

## Handoff
- Source: `operator instruction in session, 2026-10-22`
- Scope: none — this register decides no finding; it answers the specification's proposals and open questions before promotion
- State: `reviewed`
- Evidence: `7a9d980115f9561d31e9120852d5738f6d4e421e`
- Next: promote `docs/audits/operator-findings-20261022-0930-consumer-routes-and-pipeline-cuts.md`, then `/impl-guide` with its three roots and `--goal`
