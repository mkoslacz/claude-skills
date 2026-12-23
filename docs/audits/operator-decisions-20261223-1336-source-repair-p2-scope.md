# Operator decisions — what package P2 may remove

**Generated:** 2026-12-23 13:36:00 CET
**Source:** the operator, in the tmux session `sessions-review` on 2026-12-23 at 13:30:36 CET (transcript row `35d7f535`, origin human), verbatim: "pytania projektu odchudzania plumbrule: zgodnie z rekomendacją, ale zróbmy też to czyszczenie starych form uzywanych przez asystenta". It answers the table "Moja rekomendacja do pytań projektu" in the assistant message `eec3936f` of the same session at 11:45:52 CET. The coordinating session relayed it; this session read both rows itself.
**Target:** package P2 of `docs/specs/source-repair-program-20261222-2140.md`

The table, verbatim: "Usunąć nieużywane lub zdublowane funkcje: wywołanie pełnego ponownego przeglądu, końcowe poświadczenie cyklu (7 użyć, ostatnie w październiku), spis paczek i historię rozmiarów | **tak**"; "Uznawać Twoją zapisaną zgodę bez powtarzania jej w komendzie | **tak**"; "Nie oceniać innych repozytoriów regułami stylu `plumbrule` | **tak**"; "Osłabić sprawdzanie, czy niezależna weryfikacja naprawdę się odbyła | **nie**: mały zysk, a to wykrywa raport napisany bez weryfikacji"; "Usunąć stare formy używane przez Asystenta i drobne dodatki | **później**: Asystent właśnie zaczął nowy cykl".

## Decisions

| Decision | Question | Answer | Approved scope | Operator | Status |
|---|---|---|---|---|---|
| G-480 | Which optional parts of the toolkit package P2 may remove or change | the recommendation, and the old forms used by asystent-2 now instead of later | **Removed:** the full re-audit call of the phase machine; the terminal attestation route; the packet inventory (build, verify, dependency closure); the history of the toolkit's own context figures; four reader-correction forms (historical adjudication, dependency tables, prerequisite guard, inherited corrections table). **Changed:** a committed budget approval or resumption act takes effect without being named on the command line; consumer repositories are not judged by the toolkit's own style tests. **Refused:** any weakening of the check that an independent verification took place, so a missing writer base commit stays refused. **Later:** the small extras (grouped probe evidence, sandbox-refusal parser, constraint validator, hunt dispatch, relaunch by abandonment, effect accounting file, plan dry run, `migrate`, first-found census, projection re-check, brief re-render) | Mateusz, in the sessions-review session | approved |

Committed documents that used a removed form stay readable. The ordinary `## Reader adjudications` table is not one of the four forms and stays.

This register closes no finding.
