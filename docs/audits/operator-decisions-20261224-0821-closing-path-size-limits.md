# Operator decisions — when the size figures of the closing path are judged

**Generated:** 2026-12-24 08:21:00 CET
**Source:** the operator, in a Claude Code session on 2026-12-24 at 08:19:46 CET (transcript row `00d339dc-000b-4773-abeb-7ccc3519403f`, origin human), verbatim: "4x tak". It answers the four recommendations in the assistant message `a7b93ff2-3e66-4299-9eb4-208cc25af16a` of the same session at 06:45:06 CET; the fourth reads, verbatim: "**plumbrule:** rozmiar kodu ocenić na końcu pakietu, z oboma progami." This session read both rows itself, and the two rows below.
**Target:** `docs/impl-guides/operator-findings-20261223-1212-closing-path-impl-guide-20261223-1240.md#IMPL-11`, one item of its Definition of Done; `BC-7` of the Goal document, its statement count only

**What the operator had been told about the question,** in the same session on 2026-12-24:

- Row `790d2de8-940b-404c-b71f-9bce75bcb47c`, 02:13:19 CET: "w zapisie zostaje, że pierwsza część nie osiągnęła celu, a na końcu kod ma być mniejszy niż w obecnym wydaniu. Jeśli nie będzie, pakiet nie przechodzi i pytanie wraca do Ciebie."
- Row `0b36f0b7-8779-4f2a-b946-ff5235db9323`, 02:13:28 CET: "Drugi próg dotyczy plików odtwarzania historii: tam też kod ma być na końcu mniejszy niż w obecnym wydaniu. Teraz jest o 66 instrukcji za duży." And, for a yes: "rozmiar oceniamy na końcu pakietu i oba progi muszą być wtedy spełnione. Jeśli nie będą, pakiet nie przechodzi i wracam do Ciebie."

## Decisions

| Decision | Question | Answer | Approved scope | Operator | Status |
|---|---|---|---|---|---|
| G-482 | Must W1 itself bring both statement figures below their limits | no; both limits are due at the end of package P2 | one item of IMPL-11 and the statement count of BC-7, as below; no limit is raised | Mateusz | approved |

**The item it changes, as the guide has it:** "judgment: The OP-08 reading prints a first figure below 47355, the one at the base, and a second one below 7282; the third stays 0. After a merge of `main` the first is compared with the merged release instead."

**Part one missed the target.** At `5a8c38007ffa3c018b1ff12934dabe49329e9cbc`: 47,711 statements, 61 too many to be below 47,651 (the merged release); replay files 7,347, 66 too many to be below 7,282.

**If the last wave of P2 does not reach both limits, P2 is not accepted and the question goes back to the operator.**

## Form, settled by the coordinating session

The operator was not asked about the points below. The coordinating session of the program settled them on 2026-12-24.

- **What the verifier reads for this item:** the verifier runs the OP-08 reading itself at the result commit. The third figure is 0. The first two equal what the implementation report states, and the report states each miss with its size against the limits, 47,651 and 7,282. A figure that differs, or a miss that the report leaves out, fails the item. Every other item of IMPL-11 stays as written.
- The expected effect of `docs/audits/operator-findings-20261223-1212-closing-path.md#OP-08` is not changed. The closing outcome reads it as written and classifies it itself. A figure at or above its limit is not `achieved`, so it needs an `EFF-nn` row.
- The cycle of W1 stays open while that effect is open: `resume` names it and does not say complete. The operator's answer does not speak about a release of W1 in that state. That release stays under the program's standing rules, after the committed outcome.
- Wave W2 of package P2 owns the open effect. A card of its guide names that `EFF-nn` as a Source, with the same reading and the same limits: below 47,651 and below 7,282. A later merge of `main` does not raise them.

This register closes no finding.
