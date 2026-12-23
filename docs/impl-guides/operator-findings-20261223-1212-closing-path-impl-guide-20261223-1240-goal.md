# Goal — source-repair P2, wave W1: what the toolkit accepted it reads for ever

**Toolkit version:** 16.13.11
**Generated:** 2026-12-23 14:10:00 CET
**Goal doc:** `docs/impl-guides/operator-findings-20261223-1212-closing-path-impl-guide-20261223-1240-goal.md`
**First guide:** `docs/impl-guides/operator-findings-20261223-1212-closing-path-impl-guide-20261223-1240.md`
**Parent cycle:** `docs/impl-guides/review-cycle-direct-change-20261223-1240.md`
**Severity floor:** medium
**Start profile:** default
**Round bound:** 4
**Stall window:** 2
**Review Cycle pipeline:** direct-change
**Resume artifact:** none
**Source reports:** `docs/audits/operator-findings-20261223-1212-closing-path.md`

## Goal

A cycle that the toolkit accepted in its commits can always be read, continued and closed, and the toolkit says "complete" only when nothing is missing, lost or rewritten.

## Business acceptance criteria

These criteria stay fixed across every repair and replan. Read them at the closing verification head.

| ID | Criterion (observable) | How to verify |
|---|---|---|
| BC-1 | A finished cycle closes: a sound closing outcome passes its draft check and then reads complete, with a finding the operator rejected left out. A draft that leaves something owed is refused while it can be edited, and the refusal names the finding. | Re-run the OP-01 reading of the source and the two readings of review v182, and require their targets. |
| BC-2 | `resume` prints a state for every lawful committed history, a squash and an unrelated malformed report included, and lists every contradiction in one run. `resume`, `progress` and `observe` agree. | Re-run the OP-03 reading and require its target. Read the three-command test. |
| BC-3 | "Complete" is said only when nothing is missing, and what is missing has a name. A finished cycle whose stop was answered stays complete. | Re-run the OP-04 reading and require its target. Read the orchestrator's comparison in the implementation report: every changed verdict has a rule that explains it. |
| BC-4 | A deleted report, a rewritten measurement and a rewritten ledger row are found on every reading. `observe` never writes `success` over an open state. | Re-run the OP-05 and OP-06 readings and require their targets. |
| BC-5 | A verification draft that misses a card, an open IV or a downgrade is refused before its commit; a failing verification is still lawful. | Re-run the OP-02 reading and require its target. |
| BC-6 | No command form of a running cycle breaks, except the two correction commands, whose reports are now accepted. `resume` never prints a launch command that the launch check refuses. | Read the form test, the key test and the test of the waiting card. Run the hand-back commands of review v182 on the copy named in the guide. |
| BC-7 | One chain reader is left, and the code is smaller. The statement count of `tools/*.py` and `references/*.py` is below the 47,355 at the base (16.13.11), or, after a merge of `main`, below the count of the merged release. There is no new exemption list, date gate, version comparison or tolerance branch, and no consumer content. Every `SKILL.md` is at most 48,000 B and the code at most 4,420,000 B. The cycle makes no installation, version or changelog edit, tag, push or release. The full local gate block of `CLAUDE.md` is green, with unchanged coverage floors, in the verifier's run of record for the verified commit: the run that the verification report's Global checks name, either the verifier's own or one that `gate-reuse` admitted. | At the closing head, re-run the OP-08 reading and require its target, run `python3 tools/skill_payload_budget.py`, compare the cumulative diff with the base, and check that the branch is unpushed. For the gate block, cite the run of record with its commit, exit status and test count, and list the paths of `git diff --name-only <verified commit> HEAD`. Run the block again only if one of them is not a lifecycle artifact of this cycle (its verification and outcome reports, ledger, stage table, open-refs snapshots). The release gate runs the whole block on the final commit, outside this cycle. |

Work only in `/Users/botmateusz/workspaces/claude/claude-skills/.plumbrule/tmp.noindex/worktrees/p2-w1-closing-path` on `claude/p2-w1-closing-path-20261223`. Run every toolkit command and gate there through `tools/plumbrule-env`. Guardian is off for this toolkit target. The operator's messages `37d4f7e0` and `4f6f0202` of 2026-12-23, quoted in the source, are the approval; every other operator gate goes to the operator. No operator question is open: `docs/audits/operator-decisions-20261223-1336-source-repair-p2-scope.md#G-480` records what package P2 may remove, and this wave removes none of it. Launch writers only through `tools/wave_driver.py prepare` and the Workflow tool, and the verifier and outcome owner through this worktree's own `wave_driver.py launch-verify` and `launch-outcome`. Report any refusal they print verbatim.

## Loop playbook

1. The direct driver derives legal transitions from `references/prototype-delivery-phase-machine.md` and `references/review-cycle-phase-contract.py`. Committed replay comes before any launch. Admit the exact guide and cards through `begin_implementation_attempt` before any agent runs. Start with `/start-impl docs/impl-guides/operator-findings-20261223-1212-closing-path-impl-guide-20261223-1240.md`. All three waves stay inside that one attempt.
2. After integration and before the implementation report is signed, the orchestrator runs the guide's `## Orchestrator steps outside the repository`.
3. A newer implementation report is the second argument of `/impl-verify <guide> <exact-impl-report>`. Each implementation attempt plus its fresh verification spends one delivery round. Repair cumulatively dirty cards first, on the same guide, with `/start-impl <guide> <repair-IDs> <exact-verify-report>`. Carry all open IVs through verification.
4. Before replanning eligible IV/EFF work, consult `references/inline-repair.md`. A low finding inside its bound takes that route, not another round. For a required replan, invoke `/impl-guide <exact-report> medium` and replace the current guide. Every successor guide and report carries the goal doc, first guide, parent cycle, floor and default profile unchanged. Waves, outcomes, observations and guide creation spend no rounds.
5. `/outcome-review <current-source> <verification_chain_head>` is permitted only after cumulative clean verification, with current-branch target work empty and global checks complete. Measure the original root against the closing head, then drain the effect branches in order. An EFF replaces only its own branch, and an achieved outcome emits nothing. Every verification and outcome uses a freshly admitted no-history owner.
6. Business-verify every BC and record the full pass/fail table. Success requires empty target and effect queues, the root accounted for, and regression, quality and consistency checks that the verification report records as complete. BC-7 says when the gate block has to run again.

**This cycle reads itself with its own code.** From wave 1 on, `resume` in this worktree is the new reader. If it and the released toolkit disagree about this cycle, that is evidence about the change: record both, and let the judgment owner decide.

## Durable evidence and guardrails

Persist the exact phase snapshot, package identity, BC readings, test counts, gate results, role and admission evidence, cost, and global and target deltas in the authoritative reports and the live ledger. After the staged-role check, the commit and the digest, project only `artifact_path`, `artifact_commit`, `artifact_sha256`, `target_refs_and_counts`, `highest_severity_rows`, `gate_state`, `cost_vector` and `next_action`. The target counts cover the entire admitted lineage.

Round 4 may finish its verification and outcomes. Stop before attempt 5, or after two consecutive globally empty `left(n)` observations. Also stop on zero implemented cards, an incomplete gate, loss of independence, a weakened test, an unexplained test-count drop or an operator gate. Keep unrelated legacy refs, and refs that only a merge of `main` brings, visible outside planning.

At SUCCESS or BLOCKED, write the accumulated terminal ledger exactly once, check its staged role, commit it and record its digest. No protected terminal attestation was requested. Ordinary completion requires the exact `"cycle_complete":true` from `round_close.py resume`. BLOCKED ends the run with an immutable handover and never establishes success.

## Iteration ledger (accumulated durably and emitted once at termination)

`Iter` counts open-set observations independently of delivery rounds.

| Iter | Delivery round | Phase | Exact snapshot | BC met | Global gates | State |
|---|---|---|---|---|---|---|

## Goal condition

```text
Prowadź `docs/impl-guides/operator-findings-20261223-1212-closing-path-impl-guide-20261223-1240-goal.md` według references/prototype-delivery-phase-machine.md i references/review-cycle-phase-contract.py. Review Cycle `run` zezwala na pracę agentów w granicach tego pakietu. To tryb direct-change bez ponownego audytu kodu. Pozostań na gałęzi `claude/p2-w1-closing-path-20261223` i uruchamiaj narzędzia przez tools/plumbrule-env. Nie instaluj, nie wydawaj wersji, nie taguj i nie wysyłaj zmian. Main scalaj tylko na granicy fal, według przewodnika. Nie zapisuj niczego w repozytoriach konsumentów ani ich treści w tym repozytorium. Guardian pozostaje wyłączony.
Wyznacz legalną fazę. Zapisz w raporcie lub rejestrze pełny stan, BC, routing/admission, wyniki bramek i testów, koszt, O(n) jako skrót i liczność, dokładne left(n), entered(n) i target_subset. Obce wpisy pozostają poza zakresem. Po kontroli staged-role, commicie i obliczeniu skrótu zwracaj jedynie artifact_path, artifact_commit, artifact_sha256, target_refs_and_counts, highest_severity_rows, gate_state, cost_vector i next_action.
Przed /start-impl uzyskaj begin_implementation_attempt dla dokładnego przewodnika i kart. Dopiero wtedy uruchom agentów, wyłącznie przez tools/wave_driver.py prepare i Workflow. Zacznij od /start-impl docs/impl-guides/operator-findings-20261223-1212-closing-path-impl-guide-20261223-1240.md. Autorzy uruchamiają tylko testy celowane. Po integracji, a przed podpisaniem raportu, wykonaj kroki orkiestratora z przewodnika. Każdą próbę udokumentuj nowym raportem i wykonaj /impl-verify <guide> <exact-impl-report>. Najpierw napraw niezamknięte karty przez /start-impl <guide> <repair-IDs> <exact-verify-report>, zachowując wszystkie otwarte IV.
Przed przeplanowaniem IV/EFF sprawdź references/inline-repair.md. Dla pozostałych prac użyj /impl-guide <exact-report> medium. Zachowaj goal_doc, first_guide, parent_cycle, severity_floor=medium, start_profile=default i liczniki. Nie używaj --goal ponownie.
Po czystej weryfikacji, zamknięciu docelowych OP/CR/IV/EFF i przejściu wszystkich kontroli wykonaj /outcome-review <current-source> <verification_chain_head>. Obsłuż effect_queue w kolejności. EFF zastępuje tylko własną gałąź, achieved niczego nie emituje. Udokumentuj wynik każdego BC-1..BC-7.
Do każdego /impl-verify i /outcome-review uruchom niezależnego agenta bez historii przez wave_driver.py launch-verify lub launch-outcome z tego worktree; ich odmowę zgłoś dosłownie. Podaj jawnie model i wysiłek. Przekaż bez zmian wynik python3 <resolved-toolkit>/tools/context_packet.py full-prefix --toolkit-root <resolved-toolkit>, potem parametry z references/runtime-execution.md. Podaj tylko dokładne polecenie i ścieżki, references/untrusted-content.md oraz zakaz przekazywania rozumowania wykonawców.
Jedna próba /start-impl z niezależną weryfikacją zużywa jedną rundę. Po rundzie 4 wolno dokończyć pomiary. Zatrzymaj się przed próbą 5 lub po dwóch kolejnych pustych left(n), a także przy braku niezależnego wykonawcy, zerze wykonanych kart, niewyjaśnionym spadku liczby testów, osłabieniu testów, niepełnej kontroli albo bramce operatora. Wtedy zapisz BLOCKED i przekaż dokładny stan.
Sukces wymaga pustych target_open_refs i effect_queue, rozliczenia źródła bez nowego EFF, pozytywnych BC oraz kontroli zapisanych w raporcie weryfikacji. Pełnej bramki nie powtarzaj po weryfikacji, chyba że od zweryfikowanego commita zmienił się plik spoza artefaktów tego cyklu (BC-7). Zapisz pełny rejestr końcowy raz, sprawdź jego rolę, zatwierdź i oblicz skrót. Bez poświadczenia wystarczy dokładne `"cycle_complete":true` z round_close.py resume. BLOCKED kończy pracę bez sukcesu.
```
