*plumbrule v12.0.1*

# Operator decisions — the writer-evidence round

**Generated:** 2026-09-05 10:35:00 CEST
**Toolkit version:** 12.0.1
**Source:** operator confirmation in the `guide-me` walkthrough of the continuous cycle `docs/impl-guides/review-cycle-delivery-20260904-2130.md`, 2026-09-05
**Target:** /Users/botmateusz/workspaces/claude/claude-skills

One row. The operator answered `D2-A` of that walkthrough. The walkthrough's other authority
decision, `D3-A`, was answered **conditionally** — "only if I understood correctly and this closes
done-but-open" — and the condition does not hold: a decision on
`docs/audits/operator-findings-20260904-2115-session-close-what-is-not-yet-planned.md#OP-03` closes
that one ref and none of the **17** open refs whose only verification evidence is `not checked`.
Those 17 are closed by an admitted verification, which is what this round's guide builds. `#OP-03`
therefore stays open and is reported as open, and no row for it is written here.

## Finding decisions
| Finding | Decision | Confirmed by | Reason | Revisit when |
|---|---|---|---|---|
| `docs/audits/operator-findings-20260904-2115-session-close-what-is-not-yet-planned.md#OP-04` | rejected | operator | The finding's own `Read how` opens `docs/impl-guides/merged-operator-findings-20260904-1913-1952-impl-guide-20260904-1955-impl-report-20260904-2020.md` by exact path, and that file is committed and immutable. Re-run at this commit it returns `{'tier_names_a_model': False, 'installation_states_tracked_count': False, 'control_the_tier_field_is_nonempty': True}` and it can never return anything else: the `Installation` cell reads `not applicable`, which the predicate `tracked \d` cannot match, and a superseding report is a different file the reading never opens. Both stated outcomes of the finding were therefore unreachable, so the operator decided the two reader defects stand. No active guide plans this finding. | A future round changes the immutability rule for committed lifecycle artifacts, or an expected-effect reading is allowed to name a superseding artifact instead of the original. |

## Handoff
- Source: `operator confirmation, 2026-09-05 10:35`
- Scope: `docs/audits/operator-findings-20260904-2115-session-close-what-is-not-yet-planned.md#OP-04`
- State: `decided`
- Evidence: the reading above re-run verbatim at `92ec746`; `docs/cycle-state/review-cycle-delivery-20260904-2130-decisions-20260904-2130.md` entry `D-03` carries the same evidence and the conservative default that was held until this confirmation.
- Next: none — this row closes its finding.
