*plumbrule v14.0.0*

# Operator findings — an operator decision that no closure word can execute

**Generated:** 2026-09-08 11:50:00
**Toolkit version:** 14.0.0
**Source:** the operator's answer `D2-B` of 2026-09-08, the refusal
`references/finding_guard.py` returned when that answer was written as a decision row, and the
failure rows `F-97` and `F-95`/`F-96` in
`docs/cycle-state/review-cycle-delivery-20260904-2130-failures-20260904-2130.md`
**Target:** /Users/botmateusz/workspaces/claude/claude-skills

This report exists because round 21's own source report was already committed and immutable when the
refusal below was measured. It is a second source for the same round's guide, not a re-plan.

## Findings

| ID | Severity | Area | Finding |
|---|---|---|---|
| OP-01 | medium | Lifecycle vocabulary | An operator decision to abandon a finding cannot be executed once that finding has been carded and never verified, because every closure word excludes it and the guides holding the abandoned cards are immutable. Measured on `docs/audits/operator-findings-20260901-1043-flow-speed-gaps.md#OP-10`: five cards across five committed guides plan it — `merged-review-v5-impl-guide-20260901-1151/1244/1818/1905` as `IMPL-41` and `operator-findings-20260906-1952-round-12-package-impl-guide-20260906-2147` as `IMPL-50` — and the outcomes their verifications recorded are `not checked`, `partial`, `blocked` and `failed`, with **no card ever `verified`**. The operator answered `D2-B` on 2026-09-08 that the work should not be done. Writing that answer as a decision row is refused by `references/finding_guard.py` with the message `a rejection closes only work no active guide plans`, naming all five cards. The other three words do not reach it either: `discharged` is documented in that module as the narrower exception for a finding whose **substantive card is independently `verified`**, and none here is; `landed` requires a resolvable `Delivery commit` for work that was in fact done, and this work was never done; `verified` requires a card to satisfy a Definition of Done the operator has decided must not be satisfied. A finding four rounds have carded and never closed is therefore held open in perpetuity by its own abandoned cards, and no operator answer can retire it. This is the same class of measured failure that authorised `landed` — the vocabulary clause requiring a new word to have its own measured failure first — and it is the next case that clause has produced. |

## Expected effects

| Finding | Observable | Read how | Value at emission |
|---|---|---|---|
| `docs/audits/operator-findings-20260908-1150-unclosable-finding.md#OP-01` | the number of committed guide cards planning the finding, the outcomes ever recorded for them, and whether any is `verified` | `python3 -c "import subprocess,re,pathlib;R='operator-findings-20260901-1043-flow-speed-gaps.md#OP-10';B=chr(124);Q=chr(96);NL=chr(10);W=('verified','partial','failed','blocked','not checked');rd=lambda g:pathlib.Path(g).read_text();gs=[g for g in subprocess.run(['git','ls-files','docs/impl-guides'],capture_output=True,text=True).stdout.split() if g.endswith('.md')];plan=[g for g in gs if 'verify-report' not in g and 'impl-report' not in g];nx=lambda t,i:t.find(NL+'### ',i+5) if t.find(NL+'### ',i+5)>0 else len(t);blocks=lambda t:[(m.group(1),t[m.start():nx(t,m.start())]) for m in re.finditer('^### (IMPL-'+chr(92)+'d+):',t,re.M)];pairs={(g,c) for g in plan for c,b in blocks(rd(g)) if R in b};ids={c for _g,c in pairs};outs={w for g in gs if 'verify-report' in g for c in ids for w in W if re.search(re.escape(c)+Q+'? '+re.escape(B)+' '+re.escape(w)+' '+re.escape(B),rd(g))};print({'planning_cards':len(pairs),'recorded_outcomes':sorted(outs),'ever_verified':'verified' in outs})"` | ``{'planning_cards': 5, 'recorded_outcomes': ['blocked', 'failed', 'not checked', 'partial'], 'ever_verified': False}`` |

## Handoff
- Source: the operator's answer `D2-B` of 2026-09-08 and `references/finding_guard.py`'s own refusal text
- Scope: `OP-01`
- State: `reviewed`
- Evidence: measured at `8be6cf52a984b3c910e5594ae00f0c15c4327526`; the refusal was produced by `python3 tools/lifecycle_gate_dispatch.py --root . --path docs/audits/operator-decisions-20260908-1145.md --execute` over a staged decision row naming this exact finding, and that draft was withdrawn rather than committed
- Next: `/impl-guide docs/audits/operator-findings-20260908-1150-unclosable-finding.md medium`
