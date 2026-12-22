# Operator decisions — the source-repair program is accepted; package P1 runs as one review cycle

**Generated:** 2026-12-22 21:33:56
**Source:** the operator, typed in the plumbrule-review session (tmux `plumbrule-review`) on 2026-12-22 and quoted from `docs/specs/source-repair-program-20261222-2140.md` `## Operator decisions`. This session did not hear the operator directly; the coordinating session carried the words and the delivery brief on the operator's direction.
**Target:** branch `claude/p1-unblock-and-repair-rules-20261222`, based on `0478d772ac815873f204565301a8b744e155f6e9` (16.13.7)

## Decisions

| Decision | Question | Answer | Approved scope | Operator | Status |
|---|---|---|---|---|---|
| G-466 | Scope, order, sessions and the 16.13.8 release of the source-repair program | "przekaz wydanie, akceptuje zakres i kolejnosc, uruchamiaj kolejne review cycle na te pakiety 1,2,3 i ten tor rownolegly jak uwazasz - w osobnych sesjach review cycle tmuxem. monitoruj je aby po zakonczeniu cyklu danego pakietu sprawdzic czy ok i uruchomic kolejny pakiet." | topics 1 to 18 of the specification with its five common rules. This package is topics 1 to 8 and "Repair rules"; P2, P3 and Q belong to other sessions | Mateusz, in the plumbrule-review session | approved |
| G-467 | How a small fix runs in its own session | "ad 1 zgodnie z rekomendacją" | a short brief and the inline-repair procedure, no full specification | Mateusz, in the plumbrule-review session | approved |

The five common rules G-466 accepts, from the specification:

1. No new features until P3 ends. Blocking consumer hotfixes and the running native-writer-resume delivery (16.13.8) are exempt.
2. P2 and P3 each end with fewer code statements in `tools/*.py` + `references/*.py` than they started with (AST statement count, not lines), and add no exemption list.
3. Before each release, the committed histories of the consumer repositories are replayed on copies, before and after. Every changed verdict is explained.
4. Weakening a protection against losing or rewriting committed review data always needs the operator's own answer.
5. Each root repair names the symptom patches it makes redundant and deletes them in the same package.

The cycle parameters of P1 come from the delivery brief, not from the operator's words: severity floor `medium`, round bound 5, a patch version released by this session only after the coordinating session's check.

This register closes no finding. Any other operator gate goes to the operator.
