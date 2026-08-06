# Goal — close the two verification rounds, and teach the loop its own short path

**Toolkit version:** 6.0.1
**Generated:** 2026-08-06 10:25:00
**First guide:** `docs/impl-guides/operator-findings-20260806-0750-impl-guide-20260806-0846-verify-report-20260806-0935-impl-guide-20260806-1025.md`

## Goal

Every finding the operator triaged into this round is closed by an independent `verified` outcome —
including the three whose repair already landed and were never planned — and the toolkit's own
`delivery` loop stops paying for a planning round it does not need.

## Business acceptance criteria

Goal-level and immutable for the whole loop. These are **not** per-card DoD; `impl-verify` covers
that. These verify the emergent outcome.

| ID | Criterion (observable) | How to verify |
|----|------------------------|---------------|
| BC-1 | None of the seven planned refs is still open | `python3 references/finding_guard.py open --root . \| grep -c -e 'verify-report-20260806-0935.md#IV-0[1234]' -e 'verify-report-20260806-1005.md#IV-0[67]' -e 'operator-findings-20260806-1019.md#OP-01'` → **0** (7 at emission). `IV-05` is deliberately outside this criterion — it is a proposed rejection awaiting operator confirmation, and it stays open until a `## Finding decisions` row exists |
| BC-2 | A reviewer can no longer blank every reviewer's comment overview by storing one malformed page | Deliver two threads through `layer.setThreads` — one `anchor.page: 'listing.html'`, one `anchor.page: 123` — against the real `templates/comments.html` script in a document shim, and count rendered `.rp-card` nodes: **2**, against **0** and a `TypeError` at emission |
| BC-3 | The probe-concurrency rule constrains the checkout rather than excusing a role, and the corrected clause is pinned by a test | `grep -c "implementing agent specifies and never runs" references/review-lifecycle.md` → **0** (1 at emission), and the new clause appears in `PROBE_CONCURRENCY_LABELS` in `tests/test_runtime_execution_contract.py`, occurring exactly once in the lifecycle file |
| BC-4 | A `delivery` loop whose only open work is convergeable `partial` cards re-measures instead of re-planning, and the boundary is stated in both skills | `grep -c "re-measur" impl-verify/SKILL.md review-cycle/SKILL.md` → **≥ 1 each** (0 and 0 at emission), and the new contract assertion in `tests/test_skill_behaviour.py` fails when either file states the branch without its boundary — demonstrated by reverting each half separately |
| BC-5 | Nothing regressed, and the widened guards are not paid for by weakened ones | `cd design-prototype/tools && npm test` ≥ 162 with 0 failures (161 at emission), `npm run lint`, `npm run format:check`, `npm run test:coverage` (`status: passed`) clean; repository suite ≥ 505 with `finding_guard.py` ≥ 91% and `tools/*` ≥ 83%; `python3 references/finding_guard.py check --root . --base HEAD` exits 0 |

## Loop playbook (what each turn does)

1. `/start-impl` on the current guide.
2. `/impl-verify` on the current guide — record completion %, open findings (crit/med/low).
3. **Business-verify** — run every BC above. This repository has no runnable UI, so BC-2 is a
   behavioural check through the Node suite and BC-1/3/4/5 are commands. Print a BC pass/fail table.
4. If open findings or unmet BC remain → `/impl-guide` (normal mode, **no** `--goal`) on the latest
   `*-verify-report-*.md` to generate the next iteration's cards. Then continue.

**The branch this round is building applies to this loop as soon as IMPL-7 lands.** If an iteration
ends with nothing open but `partial` cards that can still converge, step 4 is `/impl-verify` on the
**original** guide, not a new planning round. Until IMPL-7 lands, the loop runs step 4 unconditionally.

## Surface every turn (so the evaluator can judge)

The condition is checked from the transcript only — the evaluator runs no command and reads no file.
Anything not printed into the reply does not exist.

- Iteration number.
- `impl-verify` dashboard: completion %, findings crit/med/low.
- Weighted open findings = `3*crit + 2*med + 1*low`.
- The BC pass/fail table, all five rows.
- Node test count and repository test count, both compared to the previous iteration.

## Guardrails

- **Max iterations: 3** — measured, not the default 5. See `## The filename bound` below.
- **Filename bound (hard stop, checked at the start of every iteration).** Compute the length of the
  longest filename the iteration will write. If it exceeds **236 B**, stop with a `BLOCKED` summary
  naming a chain reset as the required action. Measured for this chain: iteration 1 writes at most
  140 B, iteration 2 at most 193 B, iteration 3 at most **246 B** — which the ordinary editor path
  cannot write, because it writes through a `<name>.tmp.<pid>.<hash>` sibling roughly 20 B longer
  against a 255 B component limit. Iteration 4's guide computes to 271 B and cannot be written by any
  means. So the loop has **two clean iterations**; a third requires re-entering from a short-named
  operator-findings report first.
- **Stall: 2** consecutive iterations in which no ref leaves the open set. The progress measure is
  the open **set** returned by `finding_guard.py open`, not its count — a round can close as much
  work as it opens. Print the set difference, not the total.
- **Regression:** a previously-passing test now failing, or a new critical finding introduced this
  iteration → stop.
- **No-progress:** `/start-impl` implemented 0 cards → stop.
- **Integrity:** never delete or weaken a test; neither test count may drop between iterations.
- **Probe isolation:** probes run from one runner, in a `git clone --local` checkout at the commit
  under test — never a worktree, whose `core.symlinks=false` checkout breaks every
  `{skill}/references` link. This is not optional decoration in this round: two of its cards are
  about that exact hazard, and it was measured destroying another session's uncommitted work.
- **Foreign uncommitted work:** `design-prototype/templates/comments.html` and
  `design-prototype/templates/proto-comments.js` carried another session's uncommitted changes when
  this goal was written. Confirm ownership before iteration 1. Never stash, revert or clean them to
  make a probe apply — a probe refused with `payload-absent` is a signal to stop and ask.
- **`IV-05` is not the loop's work.** It is a proposed rejection awaiting operator confirmation. The
  loop neither plans it nor writes a `## Finding decisions` row for it; only the operator's explicit
  confirmation, recorded in a `docs/audits/operator-decisions-YYYYMMDD-HHMM.md` report, closes it.

### The filename bound

Each lifecycle hop appends `-{role}-YYYYMMDD-HHMM` to the previous artifact's name: 25 B for a
guide, 26 B for an implementation report, 28 B for a verification report. This guide's own filename
is already **112 B** at hop 3 of its chain. Computed forward from it:

| Iteration | Guide | Implementation report | Verification report |
|---|---|---|---|
| 1 | 112 B | 138 B | 140 B |
| 2 | 165 B | 191 B | 193 B |
| 3 | 218 B | 244 B | **246 B** |
| 4 | **271 B** | 297 B | 299 B |

This is a measured filesystem limit, not a taste judgement: the 236 B threshold and the
`.tmp.<pid>.<hash>` sibling are both recorded in `CLAUDE.md` `## Gotchas`, where a verification report
already failed with `ENAMETOOLONG` on its first write. A round bound of 5 would put the loop into
unwritable territory twice over.

## Iteration ledger (append one row per turn)

| Iter | Cards ✅/❌ | Completion | Open crit/med/low | Weighted | Open-set difference | BC met | Longest filename this iteration | Regressions | Decision |
|------|-----------|------------|-------------------|----------|---------------------|--------|--------------------------------|-------------|----------|
