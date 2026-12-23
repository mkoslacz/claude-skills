# Operator decisions — the gate time limit is rejected

**Generated:** 2026-12-23 17:33:11 CET
**Source:** the operator, typed in the tmux session `sessions-review` on 2026-12-23 at 09:36:37 CET (transcript row `37d4f7e0`, origin human), verbatim: "okej wobec tego skoordynuj to dzialanie tak, aby sesje plumbrule naprawily glowne problemy, zaczynajac od czekania, bo na tym najwiecej tracimy teraz w czasie. do tego do pozostalych sesji wyslij instrukcje aby zadzialac zgodnie z twoja rekomendacja z tabeli w celu optymalizacji i naprawy rzeczywistych casów i hardeningu, a zaprzestaniu niepotrzebnego puchniecia i latania teorii". It answers a plan whose first point reads "P1: dodaj klasyfikator i wytnij limit czasu bramki, bo nie znalazłem ani jednej zawieszonej. Potem wydaj." The operator accepted that plan, not the wording of the row below. This session read the transcript row itself; the coordinating session assigned the number and agreed to the wording.
**Target:** branch `claude/p1-unblock-and-repair-rules-20261222`

`G-478`. The earlier register `docs/audits/operator-decisions-20261223-1055-undeclared-gate-class.md` kept the
limit, because its card was delivered and not yet judged. Two independent verifications have since left
that card `partial`: a gate that ignores SIGTERM and starts a new child every 20 to 50 ms leaves one or
two alive. No such gate was ever seen.

The delivered code stays for now. Deleting it here would break the recorded reading of
`docs/audits/operator-findings-20261222-2140-source-repair-p1.md#OP-09`, which declares `limit_seconds`.
The source-repair program deletes it later.

## Finding decisions

| Finding | Decision | Confirmed by | Reason | Revisit when |
|---|---|---|---|---|
| `docs/audits/operator-findings-20261222-2140-source-repair-p1.md#OP-10` | rejected | Mateusz, in the sessions-review session on 2026-12-23 at 09:36:37 CET, by accepting a plan whose first point asks to cut the gate time limit (G-478) | the operator decided against this limit: no hung gate was ever found, and two rounds did not meet its promise for a gate that ignores SIGTERM and keeps starting processes. The delivered code stays until the source-repair program deletes it, because OP-09's recorded reading declares `limit_seconds` | a real gate hangs and holds its slots |

## Handoff
- Source: `docs/audits/operator-findings-20261222-2140-source-repair-p1.md`
- Scope: `docs/audits/operator-findings-20261222-2140-source-repair-p1.md#OP-10`
- State: `reviewed`
- Evidence: `74ceb8f61045d3d844906c62986c16055a5ac1be`; `docs/impl-guides/source-repair-p1-impl-guide-20261222-2230-verify-report-20261223-1726.md`
- Next: `none`
