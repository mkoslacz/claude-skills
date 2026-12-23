# Operator decisions — an undeclared gate takes the classifier's class, not the whole pool

**Generated:** 2026-12-23 10:55:23 CET
**Source:** the operator, typed in the tmux session `sessions-review` on 2026-12-23 at 09:36:37 CET (transcript row `37d4f7e0`, origin human), verbatim: "okej wobec tego skoordynuj to dzialanie tak, aby sesje plumbrule naprawily glowne problemy, zaczynajac od czekania, bo na tym najwiecej tracimy teraz w czasie. do tego do pozostalych sesji wyslij instrukcje aby zadzialac zgodnie z twoja rekomendacja z tabeli w celu optymalizacji i naprawy rzeczywistych casów i hardeningu, a zaprzestaniu niepotrzebnego puchniecia i latania teorii". It answers a plan whose repair for the queue reads "repo bez deklaracji ma używać klasyfikatora, który już istnieje, a nieznane polecenie brać 2 z 6 miejsc", and whose first point reads "P1: dodaj klasyfikator i wytnij limit czasu bramki, bo nie znalazłem ani jednej zawieszonej. Potem wydaj." The coordinating session relayed it; this session read the transcript row itself.
**Target:** branch `claude/p1-unblock-and-repair-rules-20261222`

## Decisions

| Decision | Question | Answer | Approved scope | Operator | Status |
|---|---|---|---|---|---|
| G-473 | Which class a gate takes when the repository declares none | the existing classifier; an unrecognised command takes 2 of 6 slots | narrows topic 6's "Undeclared stays `heavy`" and the same clause of `docs/audits/operator-findings-20261222-2140-source-repair-p1.md#OP-09`: an undeclared command, a command that differs from the declared one, and a declaration without `lock_class` take the class the whole-gate classifier gives. The rest of OP-09 stands: one declaration, one reader, and the declared class and limit for the declared command | Mateusz, in the sessions-review session | approved |

The same plan asked to cut the gate time limit. It stays in this package: `#OP-10` is planned by an
active card that is already delivered, and a decision row cannot drop planned work. Removing it is a
separate change, not made here.

This register closes no finding.

This decision was first committed as `G-472` (`2551e849`), and the merge commit `18101307` names it so.
That number belongs to the v184 and v182 landed rows on `main`, so it was renumbered before release.
