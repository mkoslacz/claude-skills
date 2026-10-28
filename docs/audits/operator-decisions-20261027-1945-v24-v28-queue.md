# Operator decisions — 16.9.0: queue v24 to v28 beside v23, and one report author

**Generated:** 2026-10-27 19:45:00
**Source:** `docs/audits/pragmatic-review-report-v24.md`, `docs/audits/pragmatic-review-report-v25.md`, `docs/audits/pragmatic-review-report-v26.md`, `docs/audits/pragmatic-review-report-v27.md` and `docs/audits/pragmatic-review-report-v28.md`.
- Mateusz, in this session on 2026-10-27, on the Discweave prompt (v24): "Use a separate worktree and the review-cycle workflow. Delegate standard/lower work to Luna; preserve the required high independent judgment."
- On planning the second guide during wave 2: "no dobra ale to nie lepiej zaplanowac to juz do gotowego launchu waveów jak idzie teraz ta fala 2 z pierwszego doca?"
- On the szallasappsource findings A–E, relayed by that session: "dodaj do sesji plumbrule te znaleziska".
- On the report signer, after v28 recommended one standard author for every report and named the decisions it reverses: "Zgoda".
- Standing rule, carried verbatim in this session's launch prompt: "nie pytaj tylko działaj".

**Target:** `/Users/botmateusz/workspaces/claude/claude-skills-overhead-cuts`, branch `claude/delivery-overhead-cuts-20261013`

## Context

The 16.9.0 Review Cycle (`docs/impl-guides/review-cycle-delivery-20261027-1057.md`) is mid-cycle: after two delivery rounds of `docs/impl-guides/pragmatic-review-report-v22-impl-guide-20261027-1111.md`, all 19 cards are cumulatively verified, and `round_close.py resume` requires a target-IV replan (phase `verify dirty`, attempt 3 of 5). Q-01 (`docs/audits/operator-decisions-20261027-1335-v23-lane-reversal-and-queue.md#Q-01`) queued v23.

Five more reviews price toolkit defects for 16.9.0:
- v24, from the Discweave delivery;
- v25, from the Litoralul API consumer;
- v26, from this cycle's own wave 2 close;
- v27, from the szallasappsource findings A–E;
- v28, from the signer question asked in this session.

`/add-to-cycle` read an empty index and phase `implement`, so it selected **queue**, as for Q-01. A committed guide's card set is closed. All six reviews (v23 to v28) are therefore planned together as one second guide, admitted at the round boundary.

v28 `CR-01` reverses two recorded operator decisions, so G-118 records the operator's approval.

v23 `CR-03` keeps its replay guard, so its committed expected-effect reading will read the same value after the fix. G-117 settles in advance how the closing outcome reads that finding.

## Decisions

| Decision | Question | Answer | Approved scope | Operator | Status |
|---|---|---|---|---|---|
| Q-02 | When do v24 (`CR-01`, `CR-02`), v25 (`CR-01`, `CR-02`), v26 (`CR-01`), v27 (`CR-01`..`CR-03`) and v28 (`CR-01`) enter 16.9.0? | queued — admitted at the next round boundary of the 16.9.0 cycle, beside v23 (Q-01) | Re-test at each round boundary: `git diff --cached --name-only` prints nothing, and `round_close.py resume` for this cycle reports phase `success` or `blocked`. Then plan one guide with the ordered roots v23, v24, v25, v26, v27, v28 (`/impl-guide … low --goal`), delivered through cards (standard and economy cards under X-06), with independent verification and outcome. Until then the default holds: their scope stays outside the running guide. 16.9.0 is not released before they are delivered. | Mateusz (in session, 2026-10-27, quoted above) | approved |
| G-117 | How does the closing outcome read v23 `CR-03`, whose committed reading replays the kept guard? | Read the card's own re-measurement as the effect, and the unchanged guard reading as the kept guard | The effect of v23 `CR-03` is its card's re-measurement of `IMPL-16` at `5779aae6`, which prints `refusals: []` after the fix. The committed expected-effect reading replays the case with no re-measurement and still refuses; that unchanged value is the guard v23 keeps, not a missed effect. | Mateusz (standing instruction; recommended option taken by the coordinator, as G-107) | approved |
| G-118 | v28 `CR-01`: extend the single-author report class to every implementation report (one standard/default author drafts, decides and signs; no drafter launch and no promoted Opus signer)? | yes | `CR-01` as proposed. It reverses B-05 (2026-10-13, promoted Opus signer for multi-card and downgraded reports) and OP-02 (2026-10-14, the report signer at Opus high), and v23's kept two-card cap. Committed reports keep their drafter and signer records and keep validating. The protected verifier is unchanged. | Mateusz (in session, 2026-10-27, quoted above) | approved |

## Handoff
- Source: `operator instruction in session, 2026-10-27`
- Scope: none — this register closes no finding; Q-02 queues v24 to v28, G-117 fixes how one effect is read and G-118 approves the single-author proposal of v28
- State: `reviewed`
- Evidence: `f980c9c5c6ee89b49d3c144a800410ca511a3251`
- Next: deliver the target-IV replan of `docs/impl-guides/pragmatic-review-report-v22-impl-guide-20261027-1111-verify-report-20261028-0245.md`; at the round boundary, re-test Q-01 and Q-02
