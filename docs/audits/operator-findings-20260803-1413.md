# Operator findings — tier-ordered rounds, superseding the "unavoidable bundle" wording

*claude-skills v5.6.0*

Supersedes `docs/audits/operator-findings-20260803-1410.md#OP-01`, written minutes earlier in the
same conversation. Its **Problem** column stands and is restated here unchanged; its **Fix** column
was wrong on one point and the correction changes what an implementer would build, so it needs its
own identity rather than a chat-only retraction.

The 1410 fix said a mixed-tier bundle should state its resolved tier "when a mixed bundle is
unavoidable". Operator challenge, 2026-08-03: a mixed bundle is never unavoidable — cards can always
be cascaded across rounds. Re-checked against the v10 guide and the challenge is correct, so the
escape clause is removed and replaced by the stronger rule below. A card planned from the 1410
wording would have built the weaker rule; both refs therefore stay open until one card closes them
together.

## Findings

| ID | Severity | File:Line | Problem | Fix |
|----|----------|-----------|---------|-----|
| OP-01 | ⚠️ | docs/impl-guides/code-review-report-v10-impl-guide-20260803-1211.md:1012,1023,1027 (pattern); references/runtime-execution.md:26; impl-guide/SKILL.md (Execution plan step) | The execution plan groups cards into agents by **file ownership only**, so one agent routinely carries cards of different reasoning tiers and the plan writes the mixture as a range — `reasoning: economy → high` (Agent 1), `economy → high → standard` (Agent 5), `standard (IMPL-6, IMPL-8), economy (IMPL-7)` (Agent 4). A range is not a resolvable tier: `runtime-execution.md` Step 2 maps *one* tier to *one* runtime setting and says nothing about a multi-tier agent, so the executor silently takes `max()` and every cheaper card in the bundle inherits the expensive model. Measured in the v10 medium round: of four cards planned `economy`, only IMPL-19 actually ran at `economy` (Haiku 4.5) because it was alone in Workstream F; IMPL-2 and IMPL-16 ran on Fable 5 (10× the economy rate, $10/$50 vs $1/$5) and IMPL-7 on Sonnet 5 (3×), purely through bundling. All four verified clean, so the uplift bought no measurable quality — it is recurring, silent, unrecorded cost, and it makes the `economy` tier largely unreachable for any repository whose file ownership does not happen to isolate its cheap cards. | **Tier is a round-assignment key, not an agent-composition detail.** File ownership constrains which cards may share a *round*; it never forces two tiers into one *agent*, because a card can always move to another round. So: (1) `impl-guide` composes rounds by tier first — the `economy` cards of a plan form their own round (usually one cheap sequential agent), then `standard`, then `high` — and only then splits each round by file ownership. Verified against v10: all four `economy` cards are `Blocked by: none` with pairwise-disjoint scopes, so a tier-ordered round 1 holding IMPL-2, IMPL-7, IMPL-16 and IMPL-19 satisfies every dependency in the graph; in both bundles where an `economy` card was uplifted it was the *blocker* the expensive card waited on, so the cheap-first ordering the graph already implied was the ordering the plan discarded. (2) A bare tier range in an agent line becomes a plan defect, not a notation — `impl-guide` may not emit one. (3) The cost that argues against a split is the **extra round boundary** (one more serialization point and one more orchestrator gate pass), never "the files forbid it"; when a plan keeps a mixed bundle it states that boundary cost and names the cards paying the uplift. Duplicated context is a weak counter-argument: a card split out of an expensive agent re-reads its context at the *cheap* model's input rate (Haiku $1 vs Fable $10 per MTok), so the duplication is paid in the cheap currency. (4) `references/runtime-execution.md` still needs the missing resolution rule for the case a plan knowingly keeps: a multi-tier agent runs at the strongest tier among its cards, and the implementation report records which cards were uplifted and what round boundary the split would have cost. |

## What changed against the 1410 finding

| | `operator-findings-20260803-1410.md#OP-01` | this finding |
|---|---|---|
| Framing | tier is a grouping key *alongside* file ownership | tier assigns **rounds**; file ownership then splits each round |
| Mixed bundle | acceptable "when unavoidable", with the resolved tier stated | never forced by files; keeping one is a costed choice against a round boundary |
| Evidence | three agent lines carry tier ranges | plus: all four v10 `economy` cards are `Blocked by: none` with disjoint scopes, and in both uplift cases the cheap card was the blocker |
| Residual rule | — | the adapter still needs the `max()` resolution rule for a knowingly-kept bundle |

## Evidence

- Guide execution plan, agent lines: `docs/impl-guides/code-review-report-v10-impl-guide-20260803-1211.md:1012` (`economy → high`), `:1023` (`standard … economy`), `:1027` (`economy → high → standard`).
- Dependency and scope of the four `economy` cards, read from the same guide: IMPL-2 (`Blocked by: none`; quality tree + baseline JSON + review-findings fixtures), IMPL-7 (`Blocked by: none`; `finding_guard.py`, `test_finding_guard.py`), IMPL-16 (`Blocked by: none`; `setup.sh` + its contract module), IMPL-19 (`Blocked by: none`; `render.js` + its seam test). Pairwise disjoint.
- IMPL-2 blocks IMPL-14 and IMPL-16 blocks IMPL-17 — in both uplifted bundles the cheap card runs first by the graph's own ordering.
- Tier resolution actually applied: the runtime exposed a model selector but no per-agent effort selector, so each agent collapsed to one model — A → Fable 5, D → Sonnet 5, E → Fable 5, F → Haiku 4.5 (`…-impl-report-20260803-1330.md`, Summary § "Reasoning tier applied").
- All four `economy`-planned cards are `verified` with independent revert-checks in `…-verify-report-20260803-1357.md`, so no quality argument justifies the uplift.
- Price ladder: `references/runtime-execution.md:62-66` — Fable 5 $10/$50, Opus 5 $5/$25, Sonnet 5 $3/$15, Haiku 4.5 $1/$5 per MTok.

## Boundary

Still a planning-and-adapter gap, not a defect in any implemented card, and not a reason to
downgrade a verification outcome. The tier vocabulary (`high | standard | economy`) and the
runtime-neutrality decision are unchanged. This finding does not claim tier-ordered rounds are free:
they cost one boundary per additional round, and a plan may still decide that boundary is not worth
paying — it just may no longer claim the files forced its hand.

## Handoff
- Source: `operator request`
- Scope: `OP-01`
- State: `reviewed`
- Evidence: `guide execution plan and card dependencies at 620285f; impl report at e40c487; verification at 25954e0; supersedes docs/audits/operator-findings-20260803-1410.md#OP-01, which stays open until one card closes both`
- Next: `/impl-guide docs/audits/operator-findings-20260803-1413.md`
