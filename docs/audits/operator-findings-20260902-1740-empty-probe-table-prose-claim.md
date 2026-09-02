*plumbrule v12.0.1*

# Operator findings — a latent report defect blocks every future change to the rule module

**Generated:** 2026-09-02 17:40:22 CEST
**Toolkit version:** 12.0.1
**Source:** operator decision during the chain-head repair, after changing the rule module correctly re-swept the whole report corpus and surfaced a defect no round had been able to see
**Target:** /Users/botmateusz/workspaces/claude/claude-skills

The reader counts corpus members against the reviewed discharge constant in both directions, so it
cannot pass by the constant being emptied and cannot pass by the corpus being narrowed.

## Findings
| ID | Severity | Area | Finding |
|---|---|---|---|
| OP-01 | medium | `tests/test_report_content_contract.py` — `report_payload_violations`' empty-table branch, against `settled_report_paths`' corpus narrowing | **One committed report claims probe evidence in prose over an empty `## Probe results` table, and because the corpus sweep narrows to reports added since the rule module last changed, that defect was invisible until a round changed the module — so it blocks every future rule-module change rather than only the round that found it.** Measured: `docs/impl-guides/operator-findings-20260830-1244-learning-ingest-impl-guide-20260830-1406-verify-report-20260830-2318-iv-guide-20260831-0002-impl-report-20260831-1016.md`, added at `a9527a2be51e0c517a60711323003c3198f4e0d6`, carries no `## Probe results` table at all while its line 330 reads "…reddened 5 tests", which `probe_evidence_claims` derives as the claim span `reddened`. `references/review-lifecycle.md` states the rule the report breaks — zero rows mean no claim and no evidence, and contrary prose fails. The report is committed and immutable, so it can never be repaired in place, and `rule_module_boundary` returns `None` for exactly the state in which a round edits the rule module, which is what makes the whole corpus a subject again and this one latent row fatal. The cost is not hypothetical: it blocked `docs/audits/operator-findings-20260902-1733-chain-head-filename-proxy.md#OP-01`'s repair, a change with no relationship to probes at all, and would block the next one identically. The neighbouring rules already ship the answer — `CHAIN_HEAD_EXCEPTIONS` with `chain_head_discharged`, and `PROBE_TABLE_EXCEPTIONS` for the column shape — a named per-report discharge whose recorded halves must equal the report's current values byte-for-byte, paired with a bijection test that refuses a stale entry and an undischarged claimant alike. This branch shipped without one. Outcome: an immutable report's empty-table prose claim is dischargeable by a reviewed, byte-bound entry, the discharge is refused the moment the report stops making that claim or a second report starts making one, and a change to the rule module is no longer hostage to a defect in an artifact nobody may edit. |

## Expected effects
| Finding | Observable | Read how | Value at emission |
|---|---|---|---|
| `docs/audits/operator-findings-20260902-1740-empty-probe-table-prose-claim.md#OP-01` | post-rule reports claiming probe evidence over an empty `## Probe results` table, counted against the reviewed discharge constant in both directions | `python3 -c "import sys;sys.path.insert(0,'.');import tests.test_report_content_contract as M;s=M.settled_report_paths();c=set();[c.add(r) for _p in (M.IMPLEMENTATION_REPORT_ROLE,M.VERIFICATION_REPORT_ROLE) for r,t in M.narrow_to_unsettled(M.tracked_report_corpus(M.PAYLOAD_EVIDENCE_RULE_COMMIT,role=_p)[0],s) if not M.probe_results_has_data_row(t) and M.claims_probe_evidence(t)];d=set(getattr(M,'EMPTY_PROBE_TABLE_PROSE_CLAIM_EXCEPTIONS',{}));print({'claimants_over_an_empty_table':len(c),'undischarged':len(c-d),'stale_discharges':len(d-c)})"` — run from the repository root on a clean tracked tree | `{'claimants_over_an_empty_table': 1, 'undischarged': 1, 'stale_discharges': 0}` |

## Handoff
- Source: `operator decision` — the operator chose to record the defect and add a narrow discharge, over leaving the cycle blocked or carrying a third permanently-red module
- Scope: `OP-01`
- State: `reviewed`
- Evidence: `322d5cd878955db424851965e78cc06fe906e2f5` — the claimant was surfaced by `python3 -m unittest tests.test_report_content_contract` failing `test_every_git_derived_post_rule_probe_row_replays_at_its_report_commit` with "report claims probe evidence but its Probe results table has no row" the moment the rule module became dirty, and by `M.settled_report_paths()` returning `None` in that state while `M.probe_evidence_claims` on that report returns `['reddened']` and `M.probe_results_has_data_row` returns `False`. The same report is unaffected at a clean HEAD, which is the narrowing this finding is about
- Next: `/impl-guide docs/audits/operator-findings-20260902-1740-empty-probe-table-prose-claim.md low`
