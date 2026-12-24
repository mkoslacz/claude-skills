# Operator decisions — P1 ends without the gate declaration in multi-wave Codex closes

**Generated:** 2026-12-23 19:36:48 CET
**Source:** the operator, answering in this delivery session (tmux `plumbrule-p1`) on 2026-12-23. The question, verbatim: "P1 stoi na ostatniej z 13 kart. Dla rund prowadzonych przez Claude waga bramki zawsze pochodzi sprzed początku rundy. Dla wielofalowych rund Codexa zamknięcie potrafi pominąć deklarację repozytorium i bramka dostaje złą wagę; wynik testów pozostaje prawdziwy. Dziś nikt z tego nie korzysta: żadne sprawdzone repozytorium konsumenta nie ma takiej deklaracji. Jak kończymy P1?" The chosen answer: "Zakończ P1 bez tego (Recommended)", described as: "Zapisuję Twoją decyzję, usuwam moją nieudaną poprawkę dla Codexa i opisuję ograniczenie. Tę część proponuję przenieść do P2, które i tak przebudowuje odczyt początku rundy." The other option was a fourth round.
**Target:** branch `claude/p1-unblock-and-repair-rules-20261222`

`G-479`. The coordinating session assigned the number and confirmed that P2's second wave takes the Codex half,
with the five cases of `docs/impl-guides/source-repair-p1-impl-guide-20261222-2230-verify-report-20261223-1916.md` as its tests.

What stays delivered: `close-round` reads the gate's class from before the round in every shape the third
verification tried. What is given up here: `tools/codex_wave.py` returns to the bytes of
`0cd9a189ae733beb8b2bff3111963535e1b1f2e5`, which the second verification measured. There a Codex final
close reads the declaration at its own wave's base, so an earlier wave of the same round can still change
the class.

## Finding decisions

| Finding | Decision | Confirmed by | Reason | Revisit when | Convergence evidence |
|---|---|---|---|---|---|
| `docs/audits/operator-findings-20261222-2140-source-repair-p1.md#OP-09` | discharged | the operator, in this delivery session on 2026-12-23 (G-479) | the one reader, the declared class and `close-round` are delivered and verified; the operator decided that P1 ends without the declaration in Codex closes of rounds with two or more waves, so IMPL-13 cannot reach `verified` here. P2 takes that part | a repository commits a gate declaration and closes multi-wave rounds with Codex before P2 delivers its part | `docs/impl-guides/source-repair-p1-impl-guide-20261222-2230.md#IMPL-7`, `docs/impl-guides/source-repair-p1-impl-guide-20261222-2230.md#IMPL-13` |

## Handoff
- Source: `docs/audits/operator-findings-20261222-2140-source-repair-p1.md`
- Scope: `docs/audits/operator-findings-20261222-2140-source-repair-p1.md#OP-09`
- State: `reviewed`
- Evidence: `87dc8c614f7f407e71c784ca20a69e3039942aa9`; `docs/impl-guides/source-repair-p1-impl-guide-20261222-2230-verify-report-20261223-1916.md`
- Next: `none`
