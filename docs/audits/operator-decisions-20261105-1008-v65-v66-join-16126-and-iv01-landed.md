# Operator decisions — 16.12.6 admits pragmatic reviews v65 and v66; the c23-16125-w1 close route; 16.12.5 IV-01 closed landed

**Generated:** 2026-11-05 10:08:08
**Source:** Mateusz's direct messages in this session's chat, quoted verbatim: "rob co potrzebne dla tamtej sesji przez pragmatic review, decyzje odkladaj na pozniej, a teraz rob co trzeba i wydawaj kolejne wersje" (G-162), "zeby nie mnozyc releasow" (G-175), and, 2026-11-04 23:17, "ide spac, nie blokuj sie na decyzjach i odkladaj je na potem, nie blokuj sie na braku miejsca na dysku tylko czysc za pomoca prune z toolkitu lub sam rozsadnie, zgloszenia z innych sesji przepuszczaj przez pragmatic review i wrzucaj przez add to cycle"; the inline-repair authorization `docs/audits/operator-findings-20261030-1233-inline-repair-and-opus-high.md#OP-01`; the consumer report of the NOP Figma parity session, 2026-11-05 (data)
**Target:** `/Users/botmateusz/workspaces/claude/claude-skills-overhead-cuts`, branch `claude/delivery-overhead-cuts-20261013`, head `10664f3a997d64933213bb4bf4d265f4fc7ad815`

## Context

`docs/audits/pragmatic-review-report-v65.md` judges the consumer orchestrator `nop-parity-session2`'s round-4 notes: CR-01 (⚠️ med., a reserved but never-launched run cannot be prepared again) and CR-02 (💡 low, `claude_models.py refresh` sleeps up to 600 s without printing anything). `docs/audits/pragmatic-review-report-v66.md` CR-01 (❌ crit.) is this session's own defect: a Workflow-tool resume into its own directory leaves two complete transcripts of one stage, and `retain` refuses the wave. Both reviews arrived while 16.12.5's wave `c23-16125-w1` was between its prepare and its close, so neither could join the 16.12.5 guide. The 16.12.5 verification `docs/impl-guides/pragmatic-review-report-v63-impl-guide-20261105-0120-verify-report-20261105-0940.md` verified all four cards and emitted IV-01 (💡 low, missing test), which the inline-repair route closes below. `/add-to-cycle` read its conditions at this head: nothing staged, and no wave, close-round or protected owner in flight.

Under the overnight instruction the reviews' questions are not waited on. Each is answered below with the reviewer's proposal and is listed for the operator's morning review.

## Decisions

| Decision | Question | Answer | Approved scope | Operator | Status |
|---|---|---|---|---|---|
| G-196 | `/add-to-cycle` verdict for `docs/audits/pragmatic-review-report-v65.md` and `docs/audits/pragmatic-review-report-v66.md` | admit both into one 16.12.6 guide | v65 `CR-01`, v65 `CR-02` and v66 `CR-01` carded in one guide rooted in v65 and v66, delivered, verified and released as 16.12.6 under G-162 and G-175. v65 CR-02 joins the guide rather than an inline repair (v65 Q1), because the round is owed anyway; v65 CR-01 stays native-only (v65 Q2) and keeps the own-reservation boundary (v65 Q4), per the reviewer's proposals; all three are open to the operator's revision | Mateusz (G-162, G-175, the overnight instruction of 2026-11-04 23:17) | approved |
| G-197 | How the orchestrator closed wave `c23-16125-w1` after the outage (v66 Q1) | `retain` from a scratch toolkit at `df270cce` plus v66's `fix.patch` (sha256 `17ee29649bc0d8b1deebc7d8d722fda04b258efce8a57cb427d4def2c102eb1c`), then the branch toolkit's `close-round` with a declared `--skip retain=<reason>` | The one close of `c23-16125-w1` (result `16e4576405218823d2e99a120f11c5ef6a44c033`), disclosed as a deviation in its implementation report; no other wave. Taken by the orchestrator under the overnight instruction and listed for the operator's morning review | Mateusz (the overnight instruction of 2026-11-04 23:17) | approved |
| G-198 | Route for 16.12.5 verify-report `IV-01` | repaired inline and closed `landed` | The test commit below and its `landed` row; released with 16.12.5 | Mateusz (standing instructions G-162 and G-175; inline-repair authorization `docs/audits/operator-findings-20261030-1233-inline-repair-and-opus-high.md#OP-01`) | approved |

## Finding decisions

| Finding | Decision | Confirmed by | Reason | Revisit when | Delivery commit | Read how | Value at decision |
|---|---|---|---|---|---|---|---|
| `docs/impl-guides/pragmatic-review-report-v63-impl-guide-20261105-0120-verify-report-20261105-0940.md#IV-01` | landed | Mateusz (standing instructions G-162 and G-175; inline-repair authorization `docs/audits/operator-findings-20261030-1233-inline-repair-and-opus-high.md#OP-01`) | landed (G-198): `tests/test_observation_targets.py` gains `test_recorded_deltas_are_named_in_the_contradiction_refusal`, which drives `_resume_observations` with a recorded row whose entered ref is outside the set and whose left ref is still held, and compares the whole refusal with `assertEqual`; no production change | either clause of the `_resume_observations` contradiction refusal is mutated and `ObservationTargetAdmissionTests` stays green | `754e8d32afd7827be5f5e923412bbd7b678d6944` | From the repository root run `D=$(mktemp -d) && git clone -q --shared . "$D/c" && cd "$D/c" && python3 -c "b=chr(124);p=chr(116)+\"ools/round_close.py\";s=open(p).read();o1=\"sorted((target \"+b+\" entered) - current)\";o2=\"sorted(left & (current \"+b+\" entered))\";assert s.count(o1)==1 and s.count(o2)==1;open(p,\"w\").write(s.replace(o1,\"sorted(target - current)\").replace(o2,\"[]\"))" && python3 -m unittest tests.test_observation_targets.ObservationTargetAdmissionTests 2>/dev/null; echo "exit=$?"`. This is an exact structural reading: the unittest exit status after the two mutations, in a throwaway clone that leaves the checkout untouched | `exit=0` at `754e8d32afd7827be5f5e923412bbd7b678d6944^`; `exit=1` at `754e8d32afd7827be5f5e923412bbd7b678d6944` (2026-11-05) |

## Handoff
- Source: `docs/impl-guides/pragmatic-review-report-v63-impl-guide-20261105-0120-verify-report-20261105-0940.md`
- Scope: `docs/impl-guides/pragmatic-review-report-v63-impl-guide-20261105-0120-verify-report-20261105-0940.md#IV-01`
- State: `reviewed`
- Evidence: `10664f3a997d64933213bb4bf4d265f4fc7ad815`
- Next: `/impl-guide docs/audits/pragmatic-review-report-v65.md docs/audits/pragmatic-review-report-v66.md low --goal`
