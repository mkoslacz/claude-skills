# Specification — unadmitted-writer recovery

**Toolkit version:** 16.11.1
**Target:** `/Users/botmateusz/workspaces/claude/claude-skills-overhead-cuts` (the toolkit), branch `claude/delivery-overhead-cuts-20261013`, head `db9ea6dd94b1786335f2fa775c1b45f19603a58d`
**Input:** Mateusz in this session's chat on 2026-11-03: "To już któryś raz wraca w taki sposób, że właśnie wykonawca zapomni zrobić raportu jakichś kart, no i później jesteśmy zblokowani, więc może potrzebujemy jakiejś oficjalnej, odradzanej oczywiście ścieżki recovery." He answered the sketch below with "tak, napisz, bedziemy to robic razem z 43-46".
**Status:** accepted 2026-11-03 — promoted to `docs/audits/operator-findings-20261103-1143-unadmitted-writer-recovery.md`

## Why

A card's code can be integrated and green while its writer left no launch record, no admission and no receipt. Today that state has no exit. `round_evidence.py collect` refuses `missing card receipts: …`, and before-verifier readiness refuses the same. `references/execution-cost-controls.md` says "later command success cannot retroactively claim that its earlier launch passed admission". `references/report-draft-preflight.md` says "Missing historical native evidence cannot be invented". The only routes are a blocked verification followed by a same-guide repair that re-delivers the cards (`recover_pre_admission_block`), or a re-carding guide. Both spend a round and re-run writers over bytes that are already there. The first is also unlikely to finish when the writers are told to change nothing. `wave_driver.py` `no_writer_commit` treats an agent whose cards name files in `#### Scope` as a file owner. If every file owner of a wave produces nothing, `close-round` ends `wave N: blocked — no writer commit`, "with no gate, report or verification". Read from code on 2026-11-03, not run.

Measured occurrences:
- `szallasappsource`, guide `docs/impl-guides/operator-findings-20261102-1400-nop-figma-parity-impl-guide-20261102-1400.md`: the writers for `IMPL-05` to `IMPL-14` were launched with plain `codex exec` after `wave_driver.py prepare` refused (`EXECUTOR_CHOICE_SCOPE`, then `INNER_REDISPATCH`; the texts are fixed in v43). The code is integrated on `claude/nop-figma-parity-20261102` and passes the whole-tree gate. Round 1 of 5, not verified. The operator ruled out a blocked verify, a re-implementation round and a verification that only annotates the gap.
- `docs/audits/pragmatic-review-report-v42.md`: a final handover refused `missing card receipts` for an earlier wave's cards.
- The `szallas` neutral-backend cycle (vault `AI/Sessions/2026-10-27-1925-claude-szallas-neutral-backend-cycle.md`).

## Asked for

1. **An official recovery route for a card whose bytes are delivered but whose writer is unrecorded**, taken in place of a re-delivery. Acceptance: on a fixture repository where a card's commit was made outside `prepare`, the route takes the round from `missing card receipts` to an admitted verifier launch without re-running any writer and without changing a product byte.
2. **Only an operator decision row starts it.** The row names the cards, the exact commits that deliver them, and why no record exists. It lives in an ordinary `operator-decisions-*.md` register, the same place a `landed` row lives. Acceptance: with no committed row, or a row naming another card or commit, the route refuses before writing anything. An agent cannot start it by itself.
3. **Git replaces the missing admission, never a claim.** Every named commit must be an ancestor of the round's integration HEAD and above the round's base. Its diff must stay inside the named cards' declared `#### Scope` files. Acceptance: a commit outside the base..HEAD range, or one touching a file outside those scopes, is refused by name.
4. **A native record is attached by digest when one exists.** Examples are a Codex `rollout-*.jsonl` or a Workflow transcript. It is retained like `capture --lost`'s `partial_record`, by path and SHA-256, and never read as admission. Acceptance: the receipt carries the digest when a record is given and `none` when it is not. Neither case changes admission.
5. **The independent verifier re-measures every recovered card's whole DoD.** Recovery adds no reuse, and only that verifier's verdict can close the card. Acceptance: a recovered card with a failing DoD bullet gets an ordinary `partial` or `failed`.
6. **The report never says the launch was admitted.** The implementation report carries an explicit `unadmitted-writer` deviation per recovered card: the decision ref, the commits, the record digest or `none`. Tier, model, effort and cost are recorded `unknown`, never reconstructed. `progress`, `resume` and the terminal read the deviation and print it. Acceptance: those three show `unadmitted-writer` for each recovered card, and a report that drops the deviation is refused by its staged gate.
7. **The route is discouraged.** `missing card receipts` and the before-verifier refusal name the route only after the ordinary ones: capture the writer, declare a loss, repair. They call it a last resort that needs an operator decision. Acceptance: the refusal text names the ordinary routes before the recovery.
8. **It ships with pragmatic reviews v43 to v46 in one cycle.** Acceptance: the cycle's guide cards this request and every `CR-nn` of `docs/audits/pragmatic-review-report-v43.md`, `…-v44.md`, `…-v45.md` and `…-v46.md`.

9. **The recovery spends no delivery round.** The verification that follows is the round's ordinary attempt (decision 1: "1 nie").
10. **A recovered card closes with the ordinary `verified`**, and the deviation is stated in the report (decision 2: "2 verified").
11. **(was P1) The mechanism is a capture variant, not a new store:** `round_evidence.py capture --unadmitted <decision path#row>`, shaped like `--lost`, counted by `collect` as that card's receipt.
12. **(was P2) The consumer state is the acceptance test:** the closing outcome re-runs the route on a `git clone --shared` copy of `szallasappsource` branch `claude/nop-figma-parity-20261102`, for `IMPL-05` to `IMPL-14`.
13. **(was P3) One recovery per card per guide.**
14. **(was P4) The route recovers writers only**, never a protected verifier's or outcome owner's evidence.

## Proposed (not asked for)

None — P1 to P4 were accepted ("P1-P4 tak") and moved above.

## Open questions

None — decided by Mateusz on 2026-11-03: "1 nie, 2 verified, P1-P4 tak, promuj".

## Out of scope

- Admitting a launch after the fact. The deviation states that the launch was not admitted. It never replaces `inner_redispatch`'s reservation or `tier_honouring`.
- Recovering a card whose bytes are not committed. That is ordinary capture, or `--lost`.
- Changing `landed`. It stays a closure for a finding without a card.
- Automatic detection that offers the route. Only the operator's row starts it.
