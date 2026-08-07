# Operator findings — Review Cycle capability entry

**Toolkit version:** 7.1.1
**Generated:** 2026-08-07 12:35
**Source:** korekta Mateusza: prośba o nową capability względem referencji nie może zostać zamieniona w domykanie najbliższego legacy review.
**Target:** `review-cycle/SKILL.md` przy `HEAD`; lokalny worktree zawiera niezweryfikowaną kandydaturę zmiany.
**Reference scenario:** aktualizacja istniejącego prototypu względem nowego `design-prototype`, z wymaganiem zwykłego `/impl-guide` → `/start-impl` → `/impl-verify`.

## Findings

| ID | Severity | Area | Finding |
|---|---|---|---|
| OP-01 | medium | entry selection | Bazowy `review-cycle` przyjmuje wyłącznie `delivery` z istniejącym raportem/guide’em albo review-opening `full`. Gdy użytkownik wskazuje nową referencję i prosi o capability, procedura nie tworzy kanonicznej specyfikacji różnicy; najbliższy raport weryfikacyjny staje się wejściem i pętla domyka jego legacy findingi zamiast celu produktu. |
| OP-02 | medium | scope and convergence | Bazowy kontrakt mierzy globalny open set, lecz nie rozróżnia subjectów nowej capability od wcześniej otwartych refów. Bez targetowego source reportu, verified lineage i scope gate legacy backlog może zarówno rozszerzyć pracę, jak i fałszywie zablokować sukces celu capability. |
| OP-03 | medium | Goal handoff | Bazowy skill nie wymaga zapisania kompletnego condition string pod `## Goal handoff` ani jego emisji w odpowiedzi. Operator dostaje tabelę kroków, ale nie gotowy warunek `/goal`, który przenosi specyfikację, metryki, scope i terminatory przez standardowy cykl. |

## Expected effects

| Finding | Observable | Read how | Value at emission |
|---|---|---|---|
| `docs/audits/operator-findings-20260807-1235-review-cycle-capability-entry.md#OP-01` | skill ma wejście capability wymagające targetu, referencji i outcome, a następnie zapisuje capability-delta report jako source `/impl-guide` | przeczytaj Input, procedure i sekcję capability w `review-cycle/SKILL.md` | brak wejścia capability i brak capability-delta source reportu |
| `docs/audits/operator-findings-20260807-1235-review-cycle-capability-entry.md#OP-02` | globalne `O(n)` pozostaje widoczne, ale tylko OP z capability-delta i IV z ich exact lineage są planowane; pozostałe refy otwierają scope gate | prześledź rules progress, termination, gates i capability section w `review-cycle/SKILL.md` | globalny floor obejmuje wszystkie źródła; brak target lineage |
| `docs/audits/operator-findings-20260807-1235-review-cycle-capability-entry.md#OP-03` | plan zapisuje i czat emituje kompletny, mierzalny warunek `/goal` | przeczytaj What this skill emits, procedure step 11 i Cycle plan format | brak wymaganego `## Goal handoff` |

## Handoff

- Source: `operator correction 2026-08-07`
- Scope: `OP-01, OP-02, OP-03`
- State: `reviewed`
- Evidence: `HEAD baseline of review-cycle/SKILL.md; local candidate change is unverified`
- Next: `/impl-guide docs/audits/operator-findings-20260807-1235-review-cycle-capability-entry.md medium`
