# Operator decisions — 16.9.0 part 3: closing the round by hand

**Generated:** 2026-10-29 03:50:00
**Source:** `docs/impl-guides/pragmatic-review-report-v31-impl-guide-20261028-2120-verify-report-20261029-0256.md` (commit `60dfed7f`).
- Mateusz, 2026-10-28, in session, for the same shape of partial in part 2: "dobra jak z palca da się łatwo zrobić tego impl 16 przez drobny dryf to z palca i landed bo już za długo".
- Mateusz, 2026-10-28, in session: "Część 3, potem release".
- Standing rules: "nie pytaj tylko działaj" and "Bez efektu produkcyjnego nie ma zmiany".

**Target:** `/Users/botmateusz/workspaces/claude/claude-skills-overhead-cuts`, branch `claude/delivery-overhead-cuts-20261013`, head `69d410e1c6087d0d12457b877052e1efe9ff3bfa`

## Context

The part 3 verification verified 7 of 8 cards. `IMPL-6` is `partial` only because its Definition of Done 1 test injects its refusal and does not discriminate the guide base. The verifier read v32 `CR-04`'s effect itself: the reading prints `0` (base `1`), and the production replay of the part 2 wave prints `admitted: 15 refused: []`. `IV-01` is a low-severity pipeline gap. IMPL-3 judges the corpus-sweep row only at a workstream's final commit, but the fix-stage brief never asked for that row. The decisions below follow the part 2 precedent (G-122, G-123): no repair round, a hand fix where code is owed, `discharged` for the partial card's sole Source, and `landed` for the IV.

## Decisions

| Decision | Question | Answer | Approved scope | Operator | Status |
|---|---|---|---|---|---|
| G-125 | How did wave 1 close when the base toolkit refused Agent 1? | Close-round run 1 used the base toolkit (`27c6bafe`). It admitted Agent 2 and refused Agent 1 under the per-card rules IMPL-3 to IMPL-6 delete. Run 2 used the toolkit at Agent 1's writer head `7703f54c`, with `--no-context-budget` after its own `context` step left the fixture modified. Run 3 used the integrated checkout at `1ae117ed`. Both later runs admitted both workstreams, and the final gate was 5809 tests with 0 failed. | Evidence only. These are self-found pipeline defects worked around and recorded under the frozen-wave-machinery decision (Q-05). The implementation report's Warnings carry the same account. | Mateusz (standing instruction; recommended option taken by the coordinator) | approved |
| G-126 | Close IMPL-6 without a repair round? | yes: `discharged` on IMPL-6, because the effect is measured and only test discrimination is missing | The first row below. | Mateusz (in session, 2026-10-28, precedent G-122) | approved |
| G-127 | Close IV-01 by hand? | yes: hand fix `da5c1cc7`, `landed` | The second row below. | Mateusz (in session, 2026-10-28, precedent G-123) | approved |
| G-128 | Run the closing outcome of part 3's two roots (v31, v32) before release? | no: release next, as for part 2 (G-124) | The verification's `## Effect readings` are the delivery evidence for 16.9.0. The two root outcomes stay owed and are not claimed achieved. | Mateusz (in session, 2026-10-28, quoted above) | approved |

## Finding decisions
| Finding | Decision | Confirmed by | Reason | Revisit when | Convergence evidence |
|---|---|---|---|---|---|
| `docs/audits/pragmatic-review-report-v32.md#CR-04` | discharged | Mateusz (G-126) | The subtraction landed and the independent verifier measured its effect at `70dc94c0a2811c31791de5ab229685e8a1150010`. The v32 CR-04 reading prints `0` where the base printed `1`. The production `_close_agent` replay of the part 2 wave prints `admitted: 15 refused: []`, and wave 1 of this round closed with both workstreams admitted whole. The card stays `partial` only because its own DoD 1 test does not discriminate the base. The operator declined a repair round to rewrite that test. | a delegated close admits or refuses part of a workstream again | `docs/impl-guides/pragmatic-review-report-v31-impl-guide-20261028-2120.md#IMPL-6` cannot converge |

| Finding | Decision | Confirmed by | Reason | Revisit when | Delivery commit | Read how | Value at decision |
|---|---|---|---|---|---|---|---|
| `docs/impl-guides/pragmatic-review-report-v31-impl-guide-20261028-2120-verify-report-20261029-0256.md#IV-01` | landed | Mateusz (G-127) | landed (G-127): when the workstream owes a corpus-sweep row (`_corpus_owed`), the fix-stage brief asks a committing fix stage to re-run `CORPUS_CHECK` at its own final commit. The integrator brief keeps its sentence, and close gains no check. | a fix-stage commit leaves a workstream refused for a corpus row measured before it | `da5c1cc7cf9c0b7f5d220a6d93a3a31189f66045` | From the repository root: `python3 -m unittest tests.test_workflow_codex.DelegatedStageTests.test_the_fix_stage_brief_re_measures_the_corpus_sweep_at_its_final_commit`. The observable is the exit status. With the fix-stage sentence removed from `tools/workflow_codex.py` `stages`, the same command exits 1 (`FAILED (failures=1)`). | exit 0, `OK` at `69d410e1c6087d0d12457b877052e1efe9ff3bfa` on 2026-10-29 |

## Handoff
- Source: `operator instruction in session, 2026-10-28`
- Scope: `docs/audits/pragmatic-review-report-v32.md#CR-04`, `docs/impl-guides/pragmatic-review-report-v31-impl-guide-20261028-2120-verify-report-20261029-0256.md#IV-01`
- State: `reviewed`
- Evidence: `69d410e1c6087d0d12457b877052e1efe9ff3bfa`
- Next: observe O(1), resume, release 16.9.0
