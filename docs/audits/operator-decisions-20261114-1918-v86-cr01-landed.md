# Operator decisions — v86 CR-01 repaired inline and closed landed

**Generated:** 2026-11-14 19:18:00
**Source:** `docs/audits/operator-decisions-20261114-1911-v86-questions.md#G-238` (Mateusz, "all-recommended", D1-A, 2026-11-14): v86 CR-01 by inline repair, closed `landed`
**Target:** `/Users/botmateusz/workspaces/claude/claude-skills-overhead-cuts`, branch `claude/delivery-overhead-cuts-20261013`, head `b1e33e3b9ffbc4cd8c979bd9ec313bea625d98e8`

## Decisions

| Decision | Question | Answer | Approved scope | Operator | Status |
|---|---|---|---|---|---|
| G-243 | Closure of `docs/audits/pragmatic-review-report-v86.md#CR-01` after its inline repair | repaired inline and closed `landed` | The inline commit below and its `landed` row | Mateusz (G-238; inline-repair authorization `docs/audits/operator-findings-20261030-1233-inline-repair-and-opus-high.md#OP-01`) | approved |

## Finding decisions

| Finding | Decision | Confirmed by | Reason | Revisit when | Delivery commit | Read how | Value at decision |
|---|---|---|---|---|---|---|---|
| `docs/audits/pragmatic-review-report-v86.md#CR-01` | landed | Mateusz (G-238; inline-repair authorization `docs/audits/operator-findings-20261030-1233-inline-repair-and-opus-high.md#OP-01`) | landed (G-243): the card template's optional `Follow the pattern in:` line is replaced by `Reuse: [existing symbol each new value/helper uses; search → hit/none]`, byte-neutral on a mandatory path | a delivered card again adds a value or helper the target repository already has, with no recorded reuse search | `b1e33e3b9ffbc4cd8c979bd9ec313bea625d98e8` | From the toolkit root: `python3 -c "t=open('impl-guide/SKILL.md',encoding='utf-8').read();b=t[t.index('\n## IMPLEMENTATION CARD FORMAT\n'):];w=b.index('\n#### What to do\n');print(repr(b[w+1:b.index('\n#### Scope\n',w)]))"`; proxy: the first `#### What to do` heading line after the `## IMPLEMENTATION CARD FORMAT` heading line, located with `str.index`; negative control: the same command with `impl-verify/SKILL.md` in place of `impl-guide/SKILL.md` → `ValueError: substring not found`, exit 1 | At `b1e33e3b9ffbc4cd8c979bd9ec313bea625d98e8^`: `'#### What to do\nDirection, not a diff:\n1. [What to change/add/remove and in which module]\n2. [...]\nFollow the pattern in: [existing code that does something similar, if any]\n'`. At `b1e33e3b9ffbc4cd8c979bd9ec313bea625d98e8`: `` '#### What to do\nDirection, not a diff:\n1. [What to change/add/remove and in which module]\n2. [...]\nReuse: [existing symbol each new value/helper uses; `search` → hit/none]\n' `` |

## Handoff
- Source: `docs/audits/pragmatic-review-report-v86.md`
- Scope: `docs/audits/pragmatic-review-report-v86.md#CR-01`
- State: `reviewed`
- Evidence: `b1e33e3b9ffbc4cd8c979bd9ec313bea625d98e8`
- Next: `none`
