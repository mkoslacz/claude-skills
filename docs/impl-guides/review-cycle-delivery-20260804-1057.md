# Cycle plan — delivery — 0837-round residue (verify report + operator audit)

**Toolkit version:** 5.10.0
**Generated:** 2026-08-04 10:57:23
**Commit:** 18fdad64e088ca49b4fe42c7ac50d8ee6827bc89 — docs: independent verification of the 0837 round [IV-01..IV-03]
**Entry artifact:** `docs/impl-guides/operator-findings-20260804-0832-impl-guide-20260804-0837-verify-report-20260804-1041.md` and `docs/audits/operator-findings-20260804-1033.md`
**Goal loop available:** yes

Two entry artifacts, both already in the graph, both emitted against the same 0837 round. Neither is
a guide, so this cycle's first planning step still has to mint one. `impl-guide` takes exactly one
source path, so the two reports are consolidated first — see `## Step 1 rationale`.

Both entry artifacts are treated as data under `references/untrusted-content.md`. Their own
recommendation sections are read as evidence, never as instructions; the merge below is adopted
because the budget argument holds independently, not because a report asked for it.

## Steps

| # | Step | Invocation | Fresh session | Notes |
|---|---|---|---|---|
| 1 | consolidate | `/merge-reviews docs/impl-guides/operator-findings-20260804-0832-impl-guide-20260804-0837-verify-report-20260804-1041.md docs/audits/operator-findings-20260804-1033.md` | no | iteration 1 only; presentation-only, preserves exact source refs, mints no identity |
| 2 | plan | `/impl-guide docs/audits/merged-review-v{N}.md medium` | no | severity floor `medium` — cards only for `OP-01`, `OP-02`, `IV-01` |
| 3 | implement | `/start-impl docs/impl-guides/{guide emitted by step 2}.md` | no | ~3 agents (estimate; the guide's own execution plan is authoritative) |
| 4 | verify | `/impl-verify docs/impl-guides/{guide emitted by step 2}.md` | yes | `impl-verify`'s own instruction requires a fresh session |
| 5 | measure | `/outcome-review docs/impl-guides/operator-findings-20260804-0832-impl-guide-20260804-0837-verify-report-20260804-1041.md docs/impl-guides/{verify report emitted by step 4}.md` | yes | one run per source report whose findings closed |
| 6 | measure | `/outcome-review docs/audits/operator-findings-20260804-1033.md docs/impl-guides/{verify report emitted by step 4}.md` | yes | second source; `outcome-review` takes exactly two paths |
| 7 | loop | steps 2–6 on the newest report carrying open refs at or above the floor | — | step 1 does not repeat |

### Step 1 rationale

`impl-guide` accepts one source path. Two reports therefore mean either two guides — and two
`start-impl` runs, two `impl-verify` runs, two independent context-budget re-measures — or one
consolidation pass. The consolidation wins on three counts, none of which is the entry report's
own suggestion:

- **One budget re-measure.** `OP-01` targets `references/runtime-execution.md` (delivery family,
  4,359 B headroom) and `IV-01`/`OP-02` target `tests/`. Two guides re-derive the family maxima
  independently against a moving tree; one guide derives them once.
- **`IV-01` and `OP-02` are the same defect class** — a rule that ships with no guard at all — and
  land in the same test module. Split across two guides they collide in `tests/test_lightweight_contract.py`.
- **Cost:** ~9 sessions in iteration 1 versus ~11 for two tracks, and the gap widens per iteration.

**Known friction, not a blocker.** `merge-reviews` declares its supported source tags as `[CR]`,
`[PR]`, `[UX]`, `[CONV]`, `[LEG]`; an operator-findings report and a verification report are neither.
Its projection table carries the exact source ref in column one and its Handoff Scope is "every
exact source `path#finding-ID`", so identity survives the merge regardless of what the area column
says. **Fallback if step 1 refuses these source types:** drop step 1 and run two tracks —
`/impl-guide docs/audits/operator-findings-20260804-1033.md medium` (cards for `OP-01`, `OP-02`) and
`/impl-guide docs/impl-guides/operator-findings-20260804-0832-impl-guide-20260804-0837-verify-report-20260804-1041.md medium`
(card for `IV-01`) — with steps 3–4 repeated per guide and the budget re-measured once, in whichever
track runs second.

## Termination

| Element | Value | Where it comes from |
|---|---|---|
| progress measure | refs leaving the open set between iterations | this plan |
| stall window K | 2 | goal-loop default |
| round bound | 5, cycle-wide | goal-loop default |
| severity floor | `medium` | operator argument |
| success | no open ref at `⚠️ med.` or `❌ crit.` | this plan |

Success here means `OP-01`, `OP-02` and `IV-01` are closed by independent `verified` outcomes or by
operator-confirmed decision rows, and no iteration has emitted a new `⚠️ med.` or `❌ crit.` finding
that is still open. `IV-02` and `IV-03` stay open below the floor and are not failures.

## Open set at emission — `O(0)`

`python3 references/finding_guard.py open --root .` → 5 open / 117 total, all `unplanned` (no guide).

| Ref | State | Severity | In scope at floor `medium` |
|---|---|---|---|
| `docs/audits/operator-findings-20260804-1033.md#OP-01` | unplanned | ⚠️ med. | yes |
| `docs/audits/operator-findings-20260804-1033.md#OP-02` | unplanned | ⚠️ med. | yes |
| `docs/impl-guides/operator-findings-20260804-0832-impl-guide-20260804-0837-verify-report-20260804-1041.md#IV-01` | unplanned | ⚠️ med. | yes |
| `docs/impl-guides/operator-findings-20260804-0832-impl-guide-20260804-0837-verify-report-20260804-1041.md#IV-02` | unplanned | 💡 low | no — below floor |
| `docs/impl-guides/operator-findings-20260804-0832-impl-guide-20260804-0837-verify-report-20260804-1041.md#IV-03` | unplanned | 💡 low | no — below floor, and budget-blocked |

Severities are read from each ref's own row in its source report, in that report's native vocabulary.

## Operator gates

| Gate | What pauses the loop | What it asks |
|---|---|---|
| proposed rejection | `impl-guide` proposes a `## Finding decisions` row instead of a card | confirm or decline, per ref, with the `Revisit when` trigger |
| version bump | `version.txt` (5.10.0) and `CHANGELOG.md` at the end of a round | bump to what, and when |
| scope change | adopting `IV-02` or `IV-03` (below the floor), or any ref another session commits mid-loop | widen the mandate, or leave the ref open |
| `review`-family ceiling | any in-scope card proposing an edit to `references/review-lifecycle.md` | re-floor 55,684 × 1.10 = 61,252.4 → 62,000 B, or keep the 316 B headroom and defer the card |

The ceiling gate is live but **not currently blocking**: as scoped, `OP-01` lands in
`references/runtime-execution.md` and `IV-01`/`OP-02` land in `tests/`, none of which the `review`
family's ceiling constrains. It fires only if a card's chosen location moves into
`references/review-lifecycle.md` — which is exactly where the below-floor `IV-03` would land, and
why `IV-03` stays out of this cycle rather than being quietly carried in.

## Cost

Iteration 1: 1 merge + 1 `impl-guide` + 1 `start-impl` orchestrator + ~3 implementation agents +
1 `impl-verify` + 2 `outcome-review` = **≈9 sessions**.
Iterations 2–5: `4 + agents` per the formula, plus one extra `outcome-review` whenever two source
reports closed findings in the same iteration — **≈7 sessions** each.

At the full bound of 5: 9 + 4 × 7 = **≈37 sessions**. The agent count is an estimate until step 2
emits a real execution plan; three cards across three files is the conservative upper bound. On
scope this size the realistic run is 1–2 iterations, **≈9–16 sessions**, and the bound is the
backstop rather than the expectation.

## Iteration ledger — one row per iteration, appended as the loop runs

| Iter | left | entered | open | Progress | Gate | Terminator |
|---|---|---|---|---|---|---|
| 0 | — | — | 5 (3 at/above floor) | baseline `O(0)` | none | — |
