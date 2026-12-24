# Operator decisions — four low findings of lane Q repaired inline and closed landed

**Generated:** 2026-12-24 00:26:48 CET
**Source:** the operator's standing authorization for inline repairs, `docs/audits/operator-findings-20261030-1233-inline-repair-and-opus-high.md#OP-01`, by the procedure of `references/inline-repair.md`. The operator was not asked about these four rows
**Target:** branch `claude/q-consumer-quality-20261223`

Each repair is one commit with one text file, at most three lines added and three removed, and no change of size.
The four readings below read the text, not behaviour. In the scenario runs behaviour was already right for
three of these findings and mostly right for the gate, and it did not get worse on the repaired texts.

## Finding decisions

| Finding | Decision | Confirmed by | Reason | Revisit when | Delivery commit | Read how | Value at decision |
|---|---|---|---|---|---|---|---|
| `docs/audits/operator-findings-20261223-2215-consumer-quality-q.md#OP-05` | landed | the operator's standing authorization `docs/audits/operator-findings-20261030-1233-inline-repair-and-opus-high.md#OP-01` | inline repair: area 20 asks for one total ceiling of agents or spend per run, beside the limit of each loop | a review of an agentic target passes a run without a total ceiling | `8f2be94e82fc7f77f5e07de6342f8cd07832a194` | `python3 -c "import re;t=open('references/review-areas.md',encoding='utf-8').read();S=lambda n:re.search(r'(?ms)^### '+str(n)+r'\. .*?(?=^##)',t+'\n##')[0];print({n:sum(('total' in b or 'whole run' in b) and any(w in b for w in ('ceiling','limit','cap')) for b in S(n).lower().split('\n- ')[1:]) for n in (20,22)})"` — proxy: a check with "total" or "whole run" and "ceiling", "limit" or "cap"; negative control: the present check "Agent loops with iteration limits and stop conditions" → 0; positive control: "a total ceiling of agents or spend for the whole run" → 1 | At `8f2be94e82fc7f77f5e07de6342f8cd07832a194^`: `{20: 0, 22: 0}`. At `8f2be94e82fc7f77f5e07de6342f8cd07832a194`: `{20: 1, 22: 0}`. The commit's targeted gate read `Ran 13 tests in 1.873s

OK (skipped=12)` |
| `docs/audits/operator-findings-20261223-2215-consumer-quality-q.md#OP-07` | landed | the operator's standing authorization `docs/audits/operator-findings-20261030-1233-inline-repair-and-opus-high.md#OP-01` | inline repair: the card format asks for the cause, the one owner of the logic and what the card deletes | cards for repaired defects again leave out the cause, the owner or the deletion | `9d1b0c7d268d1a09fdc51e011f9feb40fed5d602` | `python3 -c "import re;t=open('impl-guide/SKILL.md',encoding='utf-8').read();c=t[t.index('### IMPL-{NR}'):];c=c[:c.index(chr(96)*3)];s=re.search(r'(?s)#### Context\n(.*?)#### Reading',c)[1]+re.search(r'(?s)#### What to do\n(.*?)#### Scope',c)[1];print(sum(bool(re.search(p,s,re.I)) for p in (r'\bcause\b',r'\bowner\b',r'\bdeletes?\b')),'of 3')"` — proxy: the words cause, owner and delete in the Context and What to do guidance; negative control: the present line "[What to change/add/remove and in which module]" → 0; positive control: "Cause: a second parser. Owner: read_parcels. Deletes: the copy." → 3 | At `9d1b0c7d268d1a09fdc51e011f9feb40fed5d602^`: `0 of 3`. At `9d1b0c7d268d1a09fdc51e011f9feb40fed5d602`: `3 of 3`. The commit's targeted gate read `Ran 13 tests in 1.432s

OK (skipped=12)` |
| `docs/audits/operator-findings-20261223-2215-consumer-quality-q.md#OP-08` | landed | the operator's standing authorization `docs/audits/operator-findings-20261030-1233-inline-repair-and-opus-high.md#OP-01` | inline repair: step 2g sends the verifier beyond the card's files for every repaired defect, `singular` or not | a verification passes a card while the same defect stands in another file | `e9d6f0fb34f227d4db82351b358393cb120ed173` | `python3 -c "import re;t=open('impl-verify/SKILL.md',encoding='utf-8').read();S=lambda n:re.search(r'(?ms)^#### '+n+r'\. .*?(?=^##)',t)[0];print({n:S(n).count('outside')+S(n).count('singular') for n in ('2a','2g')})"` — proxy: the words "outside" and "singular"; negative control: step 2f, on convention fit → 0; positive control: the key `2a`, whose text speaks of shapes "outside" a contract → 2 | At `e9d6f0fb34f227d4db82351b358393cb120ed173^`: `{'2a': 2, '2g': 0}`. At `e9d6f0fb34f227d4db82351b358393cb120ed173`: `{'2a': 2, '2g': 1}`. The commit's targeted gate read `Ran 13 tests in 1.462s

OK (skipped=12)` |
| `docs/audits/operator-findings-20261223-2255-full-gate-status-q.md#OP-01` | landed | the operator's standing authorization `docs/audits/operator-findings-20261030-1233-inline-repair-and-opus-high.md#OP-01` | inline repair: area 17 asks for the full gate's real exit status, or "not run" with the reason; a smaller command never stands for it | a review report is silent about the project's full gate | `eb098086fbb0a68f84f135d8573abf7c4ce5b08b` | `python3 -c "import re;t=open('references/review-areas.md',encoding='utf-8').read();s=' '.join(re.search(r'(?ms)^### 17\. .*?(?=^---)',t)[0].lower().split());print(sum(w in s for w in ('full gate','exit status','not run')),'of 3')"` — proxy: the phrases "full gate", "exit status" and "not run" in area 17; negative control: the area's present line "CI pipeline with full quality gates" → 0; positive control: "The project's full gate with its exit status, or \"not run\" and the reason" → 3 | At `eb098086fbb0a68f84f135d8573abf7c4ce5b08b^`: `0 of 3`. At `eb098086fbb0a68f84f135d8573abf7c4ce5b08b`: `3 of 3`. The commit's targeted gate read `Ran 13 tests in 1.694s

OK (skipped=12)` |

## Handoff
- Source: `docs/audits/operator-findings-20261223-2215-consumer-quality-q.md`, `docs/audits/operator-findings-20261223-2255-full-gate-status-q.md`
- Scope: `docs/audits/operator-findings-20261223-2215-consumer-quality-q.md#OP-05`, `docs/audits/operator-findings-20261223-2215-consumer-quality-q.md#OP-07`, `docs/audits/operator-findings-20261223-2215-consumer-quality-q.md#OP-08`, `docs/audits/operator-findings-20261223-2255-full-gate-status-q.md#OP-01`
- State: `reviewed`
- Evidence: `8f2be94e82fc7f77f5e07de6342f8cd07832a194`
- Next: `none`
