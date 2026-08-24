# Operator decisions — five loop-guard findings whose repairs were replayed and did not hold

*claude-skills v10.0.0*

**Generated:** 2026-08-24 19:35:06 +0200
**Base:** `b6fcc5f`

`docs/audits/operator-findings-20260823-2348-suite-speed-and-loop-guard.md#OP-06`–`#OP-10` were
emitted earlier the same day as the loop-guard half of that report. A 23-agent investigation then
replayed fifteen candidate repairs — these five among the subjects tested — against the real
`eb20a11..1172a18` history that produced 55,258 insertions and enabled nothing. **Nine of the
fifteen were decorative, six harmful, and none would have prevented the outcome.** The operator
confirmed exactly the five rows below, in this conversation, on the condition that a row is written
only where the finding is measurably harmful or measurably does nothing. Each row states which of
the two it is.

No active guide plans any of the five — `finding_guard.py open` reports all twelve refs of that
report as `no guide` — so no rejection here drops planned work.

Four of the five share one shape, and it is a shape the toolkit already names as **a defect of the
finding rather than of the implementation**: `references/review-lifecycle.md:279-280` requires that
"New expected effects need a mutable post-emission locus; committed lifecycle artifacts are only
baseline, never the sole observable. Otherwise the finding is defective." Each of `#OP-06`, `#OP-07`,
`#OP-08` and `#OP-09` made its observable a count over committed, immutable artifacts, so its value
cannot fall by any legal action. `#OP-06`'s own re-run moved from `15 of 588` at emission to
`15 of 590` one day later — the denominator grew and the numerator cannot ever shrink. Writing cards
for these would reproduce the exact defect `#OP-06` itself exists to end.

The substance is not lost. `#OP-06`'s intent — a cost finding's effect must read a cost — survives
measurably in `docs/audits/operator-findings-20260824-1901-delivery-terminal-states.md#OP-02`, whose
observable is a count over a corpus that grows and can fall. `#OP-08`'s intent survives in the same
report's `#OP-01` and `#OP-03`, which delete options rather than adding predicates over commit
subjects. `#OP-10`'s subject is already published prose at `impl-guide/SKILL.md:168-182` and was
simply not followed.

## Finding decisions

| Finding | Decision | Confirmed by | Reason | Revisit when |
|---|---|---|---|---|
| `docs/audits/operator-findings-20260823-2348-suite-speed-and-loop-guard.md#OP-06` | rejected | Mateusz Koślacz | Does nothing, and is unfalsifiable by its own standard. Its observable counts existence-form rows across `docs/`, which is immutable, so the 15 offending rows can never change: measured `15 of 588` at emission and `15 of 590` one day later, the count rising only because the corpus grew. That violates `references/review-lifecycle.md:279-280` verbatim. Its load-bearing half is also a classification the emitting actor performs on itself — whether a finding "recommends reducing a cost" — so a corpus sweep cannot enforce it without the actor's own labelling. The intent survives with a mutable locus as `docs/audits/operator-findings-20260824-1901-delivery-terminal-states.md#OP-02`. | A post-boundary report records a cost-reducing recommendation whose expected effect is an existence check, **and** the new `#OP-02` contract fails to redden on it — showing the replacement misses what this one aimed at. |
| `docs/audits/operator-findings-20260823-2348-suite-speed-and-loop-guard.md#OP-07` | rejected | Mateusz Koślacz | Harmful, with a measured perverse incentive. Its in-cycle arm forbids an artifact whose last-modifying commit lies in the cycle's own range from entering that cycle as a review root — which makes the cycle's own output the least reviewable part of the tree for exactly as long as the cycle runs: the 2026-08-21..23 cycle touched 132 of 1,069 tracked files. It also interferes with `#OP-08`: jointly they make an in-cycle repair of the cycle's own output unclosable, forcing precisely the blocked-then-fresh-package loop the pair was meant to end. Its own observable is a constant over one immutable committed report. | A whole-project review is again scoped to a commit younger than one hour **and** its findings locate paths that same commit introduced, with no in-cycle repair blocked as a side effect. |
| `docs/audits/operator-findings-20260823-2348-suite-speed-and-loop-guard.md#OP-08` | rejected | Mateusz Koślacz | Does nothing as written, on two independent grounds, although its intent is sound. Its observable counts offenders inside a sliding `git log -200` window, so it self-satisfies by the passage of commits: two of its five offenders already sit 173 and 178 commits back, and roughly 27 further commits drop the count without any repair. Its test also cannot be written where it must fire — a history sweep sees only committed history, so it reddens after the offending commit exists, and this repository forbids rewriting history, leaving a permanently red test with no legal repair. It would have caught 6,450 of the round's 55,258 insertions (12%); the largest commit, `5a23b43` at +16,553, carried a card reference and would have passed. | A commit above the floor lands on a governed path with no lifecycle reference **and** an ancestry-gated formulation exists that reddens at authoring time rather than after the fact. |
| `docs/audits/operator-findings-20260823-2348-suite-speed-and-loop-guard.md#OP-09` | rejected | Mateusz Koślacz | Does nothing: replayed, it fires and changes nothing. The 2026-08-23 verification blocked its nine cards for **two independent reasons** recorded as separate bullets — the missing standalone `Source:` field, and a runtime that exposes neither the verifier's resolved model nor its effort — and this finding removes only the first. The earlier blocked round blocked on the same second coordinate with no `Source:` objection at all, so the surviving reason is the one that actually produced both 0% rounds. Its own observable is the constant 9, measured 9 at emission and 9 today. The real defect it gestures at is a contradiction inside one file, recorded as `C-01` of `…-20260824-1901-delivery-terminal-states.md` and left as its own decision. | The runtime-coordinate contradiction is resolved **and** a verification still blocks on an obligation whose introducing commit is not an ancestor of the artifact under test. |
| `docs/audits/operator-findings-20260823-2348-suite-speed-and-loop-guard.md#OP-10` | rejected | Mateusz Koślacz | Does nothing, because it lands in a function nothing calls: `record_iteration` and `EnteringRefAccounting` have zero production call sites outside the contract's own normaliser and its tests. It also contradicts itself — it demands a cross-cycle counter while forbidding any new state store, and the phase machine is instantiated fresh per cycle and carries no history, so nothing "the machine already carries" can supply the count. Its diagnosis is wrong at the root: every terminator in the window fired correctly and each fresh package carried a recorded operator authorization, so the bound was never within three rounds of firing. The rule it claims has no code counterpart is alive at `impl-guide/SKILL.md:168-182` and was simply not followed, making this a compliance defect rather than a dead-counter defect. Its test is the only one of the five that is cleanly writable and non-inert, which is why the rejection rests on the subject and not the enforcement. | The published prior-cycle count at `impl-guide/SKILL.md:168-182` is followed by a guide **and** a subject still re-enters a fourth cycle without a stop. |

## Handoff

- Source: `docs/audits/operator-findings-20260823-2348-suite-speed-and-loop-guard.md`, and the 23-agent replay of 2026-08-24 whose verdicts are recorded in `docs/audits/operator-findings-20260824-1901-delivery-terminal-states.md#E-01`
- Scope: `docs/audits/operator-findings-20260823-2348-suite-speed-and-loop-guard.md#OP-06`, `docs/audits/operator-findings-20260823-2348-suite-speed-and-loop-guard.md#OP-07`, `docs/audits/operator-findings-20260823-2348-suite-speed-and-loop-guard.md#OP-08`, `docs/audits/operator-findings-20260823-2348-suite-speed-and-loop-guard.md#OP-09`, `docs/audits/operator-findings-20260823-2348-suite-speed-and-loop-guard.md#OP-10`
- State: `reviewed`
- Evidence: `b6fcc5f`; all twelve refs of the decided report report `no guide` in `finding_guard.py open`, so no planned work is dropped; fifteen candidate repairs replayed against `eb20a11..1172a18` with nine decorative, six harmful and none preventive; `#OP-06` re-measured `15 of 588` → `15 of 590`, `#OP-09` re-measured 9 → 9
- Next: implement the surviving repairs through `/impl-guide docs/audits/operator-findings-20260824-1901-delivery-terminal-states.md medium --runtime-profile promoted --goal`
