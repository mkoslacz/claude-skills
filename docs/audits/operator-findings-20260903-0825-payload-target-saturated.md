*plumbrule v12.0.1*

# Operator findings — the skill payload target is saturated and is dropping planned work

**Generated:** 2026-09-03 08:25:57 CEST
**Toolkit version:** 12.0.1
**Source:** operator measurement during the open round of `docs/impl-guides/merged-review-v5-impl-guide-20260901-1818.md`, re-run and re-derived here
**Target:** /Users/botmateusz/workspaces/claude/claude-skills

No card in the open guide plans this and no open finding covers it — the open table has zero hits
for payload, budget, `TARGET_BYTES` or skill size — so it is filed as its own finding rather than
folded into a card that does not own it.

**The counter rose while this finding was being written.** The first measurement of
`planned_cards_reverted_for_the_budget` read `3`; `IMPL-74` was reverted at `deba107` between that
pass and this one, taking it to `4`. That is the finding's strongest evidence and it is worth more
than the increment: the target is dropping planned work in real time, not in principle.

## Findings
| ID | Severity | Area | Finding |
|---|---|---|---|
| OP-01 | high | `tools/skill_payload_budget.py` `TARGET_BYTES` against the four delivery skills | **The 33,000 B payload target is saturated: four delivery skills sit within 13 bytes of it, one exactly on it, and four planned cards of the open round were implemented and then reverted solely because their text did not fit.** Measured: `{'skills_within_100B_of_target': 4, 'planned_cards_reverted_for_the_budget': 4, 'tightest': [(0, 'impl-verify'), (4, 'start-impl'), (6, 'impl-guide'), (13, 'review-cycle')]}`. The four reverts are `1296a2d` (`IMPL-45`, `impl-guide`, 210 B), `ecac415` (`IMPL-56`, `start-impl`, 194 B), `f9c2bc0` (`IMPL-59`, `start-impl`, 229 B) and `deba107` (`IMPL-74`, `start-impl`, 177 B); every one names the budget in its own message and none was reverted for a defect. A fifth card, `IMPL-73`, landed only by splitting its rule across two files, putting 78 B in the skill and 481 B in `references/worker-execution-protocol.md`. The saturation also has a second, quieter cost already measured three times this round: cards compress neighbouring prose to make room and break guards that read the removed words — `IMPL-57` (`never the spec's` → `not the spec's`), `IMPL-26` (`remains only` → `is only`, which pulled a contradiction regex's 80-character window onto the negated sentence it requires) and `IMPL-39` (`the previous attempt's **exact** path` → `… path`). Outcome: the target admits the work the round already planned, and no card is reverted for size alone. |

## Expected effects
| Finding | Observable | Read how | Value at emission |
|---|---|---|---|
| `docs/audits/operator-findings-20260903-0825-payload-target-saturated.md#OP-01` | how many non-exempt skills sit within 100 B of the payload target, and how many planned cards this repository has reverted naming the payload budget | `python3 -c "import sys,subprocess,pathlib,re;sys.path.insert(0,'.');from tools.skill_payload_budget import TARGET_BYTES,TARGET_EXEMPTIONS;sz={p.parent.name:p.stat().st_size for p in pathlib.Path('.').glob('*/SKILL.md') if p.parent.name not in TARGET_EXEMPTIONS};near=sorted((TARGET_BYTES-s,n) for n,s in sz.items() if TARGET_BYTES-s<=100);log=subprocess.run(['git','log','--format=%s','-n','400'],capture_output=True,text=True).stdout;print({'skills_within_100B_of_target':len(near),'planned_cards_reverted_for_the_budget':len(re.findall(r'^revert:.*payload budget.*$',log,re.M)),'tightest':near[:4]})"` — run from the repository root on a clean tracked tree | `{'skills_within_100B_of_target': 4, 'planned_cards_reverted_for_the_budget': 4, 'tightest': [(0, 'impl-verify'), (4, 'start-impl'), (6, 'impl-guide'), (13, 'review-cycle')]}` |

## Handoff
- Source: `operator measurement`, re-run at `deba107c5a23f11daba34f7b5be3b99d9c7111c0` returning the recorded value, and every derived figure re-derived here rather than carried
- Scope: `OP-01`
- State: `reviewed`
- Evidence: `deba107c5a23f11daba34f7b5be3b99d9c7111c0`. **The number is derived, not chosen.** This repository's own recorded rule beside `TARGET_BYTES` for the 30,000 → 33,000 raise is "largest × 1.10, rounded up to the next 1,000" (29,972 × 1.10 = 32,969.2 → 33,000). Applied unchanged it returns **37,000 from two independent inputs**: today's largest non-exempt skill (`impl-verify` 33,000 × 1.10 = 36,300 → 37,000) and the largest after the four restores land (`start-impl` 33,596 × 1.10 = 36,955.6 → 37,000). Both were re-computed here, not quoted. Affordability re-derived with the live binding-family command in `CLAUDE.md`: `start-impl`'s binding family is `delivery` at **9,224 B** of headroom, and the restores consume 600 B of it. `HARD_CAP_BYTES` stays 50,000. `TARGET_EXEMPTIONS` keeps its single entry: `design-prototype` is 43,942 B, which stays **above** 37,000, so the exemption does not go stale — checked rather than assumed, because the tool fails on a stale entry.
- Next: fix by direct commit raising `TARGET_BYTES` to 37,000 with the derivation recorded beside the constant, then re-implement `IMPL-45`, `IMPL-56`, `IMPL-59` and `IMPL-74` as ordinary cards of the open round. **A third raise should not use this formula.** The comment beside `TARGET_BYTES` already anticipated the limit — "a refactor of the delivery family remains available as its own finding and its own round" — and this is the second application. Raising it now is justified because the round is open and four implemented cards are waiting; applying it a third time would make an escape hatch into the routine. `IMPL-21`'s revert (`6daa953`) is deliberately **not** in scope: it names no budget and is a design decision about the probe grammar.
