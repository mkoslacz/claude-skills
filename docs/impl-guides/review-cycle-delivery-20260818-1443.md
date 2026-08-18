# Cycle plan — delivery — checker refs, dispatch contract, and the report-cell class

**Toolkit version:** 9.0.0
**Generated:** 2026-08-18 15:15:08
**Parent cycle:** `docs/impl-guides/review-cycle-delivery-20260818-1443.md`
**Commit:** `200da33892c892f2efdb75f672367e3a6b9dfb0b` — docs: record the abbreviated card-source ref as an operator finding
**Entry artifact:** `docs/audits/operator-findings-20260818-1335-card-source-shorthand.md`
**First guide:** `docs/impl-guides/operator-findings-20260818-1335-card-source-shorthand-impl-guide-20260818-1443.md`
**Goal doc:** `docs/impl-guides/operator-findings-20260818-1335-card-source-shorthand-impl-guide-20260818-1443-goal.md`
**Severity floor:** medium
**Start profile:** default
**Execution mode:** run
**Loop driver:** direct phase driver
**Goal loop available:** no

## Scope

Five ordered original source reports, all in the target lineage **from construction** — the lesson the
previous cycle's scope gate taught, where two operator-approved refs could not be admitted because
they entered after the lineage was fixed:

1. `docs/audits/operator-findings-20260818-1335-card-source-shorthand.md`
2. `docs/audits/operator-findings-20260817-2339-wave-dispatch-and-test-scoping.md`
3. `docs/audits/operator-findings-20260818-1310-report-cell-class.md`
4. `docs/audits/operator-findings-20260818-1510-duplicate-full-suite-runs.md`
5. `docs/impl-guides/code-review-report-v14-impl-guide-20260817-2209-verify-report-20260818-0341.md`

**Target subset — 8 refs:**

| Ref | Severity | Card |
|---|---|---|
| `docs/audits/operator-findings-20260818-1335-card-source-shorthand.md#OP-01` | ❌ crit. | IMPL-02 |
| `docs/audits/operator-findings-20260818-1335-card-source-shorthand.md#OP-02` | ⚠️ med. | IMPL-01 |
| `docs/audits/operator-findings-20260818-1335-card-source-shorthand.md#OP-03` | ⚠️ med. | IMPL-03 |
| `docs/audits/operator-findings-20260817-2339-wave-dispatch-and-test-scoping.md#OP-01` | ❌ critical | IMPL-04 |
| `docs/audits/operator-findings-20260817-2339-wave-dispatch-and-test-scoping.md#OP-02` | ⚠️ medium | IMPL-04 |
| `docs/audits/operator-findings-20260818-1310-report-cell-class.md#OP-01` | ⚠️ medium | IMPL-05 |
| `docs/audits/operator-findings-20260818-1510-duplicate-full-suite-runs.md#OP-01` | ⚠️ medium | IMPL-07 |
| `docs/impl-guides/code-review-report-v14-impl-guide-20260817-2209-verify-report-20260818-0341.md#IV-01` | ⚠️ med. | IMPL-06 |

The remaining **212 legacy refs** stay integrity evidence outside planning scope, including
`docs/audits/code-review-report-v14.md#CR-06`, which the operator deliberately never carded.

## Operator parameters recorded for this run

| Parameter | Value | Source |
|---|---|---|
| round bound | **8** (default is 5) | operator decision, 2026-08-18 |
| ceiling raises | permitted where justified, with four recorded justifications | operator decision, 2026-08-18 |
| decision on `OP-01` of the shorthand report | both cards, message first, then the parser | operator decision, 2026-08-18, against the adversarial recommendation to leave the parser alone |
| class versus cell | plan the class | operator decision, 2026-08-18 |

## Steps

| # | Step | Invocation | Fresh session | Notes |
|---|---|---|---|---|
| 1 | package | `/impl-guide docs/audits/operator-findings-20260818-1335-card-source-shorthand.md medium --goal` | no | executed during bootstrap; emitted this guide, the goal-doc and the condition across all five roots |
| 2 | implement | preflight `begin_implementation_attempt`, then `/start-impl {guide}`; repair: `/start-impl {guide} {repair IDs} {exact verify report}` | no | admission before agents |
| 3 | verify | `/impl-verify {guide} {newer impl report}` | yes | requires newer exact implementation evidence |
| 4 | measure | `/outcome-review {root} {closing chain head}` — five roots, in the recorded order | yes | after cumulative clean |
| 5 | re-plan if target work remains | `/impl-guide {newest exact *-verify-report-*.md} medium` | no | replaces the current guide; continue at step 2 |

`{PROFILE}` is empty on every row: Start profile is `default`.

## Runtime checkpoints

| Value | Resolution |
|---|---|
| baseline commit | `200da33892c892f2efdb75f672367e3a6b9dfb0b`; `git cat-file -t` returned `commit` |
| current guide | `docs/impl-guides/operator-findings-20260818-1335-card-source-shorthand-impl-guide-20260818-1443.md` |
| Goal package identity | Goal doc + First guide + this Cycle plan, copied into every in-loop guide and report |
| start profile | `default`; no `--runtime-profile` suffix is ever added |
| pending implementation attempt | none until the wave-1 preflight is admitted |
| original roots | the five ordered source paths above |
| resume artifact | none — a new source |
| invocation interface | open |

## Delivery phase snapshot

```text
entry_projection: none
root_sources: [operator-findings-20260818-1335-card-source-shorthand.md, operator-findings-20260817-2339-wave-dispatch-and-test-scoping.md, operator-findings-20260818-1310-report-cell-class.md, operator-findings-20260818-1510-duplicate-full-suite-runs.md, code-review-report-v14-impl-guide-20260817-2209-verify-report-20260818-0341.md]
work_source: docs/audits/operator-findings-20260818-1335-card-source-shorthand.md
effect_source: none
effect_queue: []
current_effect_source: none
closure_guide: docs/impl-guides/operator-findings-20260818-1335-card-source-shorthand-impl-guide-20260818-1443.md
current_guide: docs/impl-guides/operator-findings-20260818-1335-card-source-shorthand-impl-guide-20260818-1443.md
pending_implementation_attempt: none
latest_impl_report: none
verification_chain_head: none
repair_cards: []
invocation_interface_cards: []
target_open_refs: [the 8 refs tabulated under ## Scope]
severity_floor: medium
delivery_round: 0/8
```

## Termination

| Element | Value | Where it comes from |
|---|---|---|
| progress measure | refs leaving the open set between ledger observations | this plan |
| stall window K | 2 | goal-loop default |
| round bound | **8** implementation → fresh-verify attempts | operator decision |
| severity floor | medium | operator argument |
| success | no open target ref at or above medium, five roots measured, effect queue drained, both language blocks green, BC-1..BC-9 pass | this plan |

## Open set at emission

`O(0)` = 220 refs / 602 findings, derived with `python3 references/finding_guard.py open --root .`
at `200da33`. The eight target refs are tabulated under `## Scope`; the remaining 212 are the same
legacy set the previous cycle enumerated exactly in
`docs/impl-guides/review-cycle-delivery-20260817-2209.md#open-set-at-emission`, plus the two refs that
cycle closed and minus none.

## Operator gates

| Gate | What pauses the loop | What it asks |
|---|---|---|
| proposed decision row | a `rejected`, `discharged`, or `landed` row a skill proposes | confirm or decline, per ref |
| version bump | `CHANGELOG.md` or `version.txt` would change | approve or decline the release act |
| scope change | `entered(n)` contains a ref outside the 8-ref lineage | include it or leave it outside |
| decision-needed card | the guide marks a card as needing a decision | answer it — **`IMPL-03` carries one**: a fourth decision verb never ships without an operator decision |
| non-converging subject | recurrence reaches the recorded threshold | decide whether to change scope or stop |

**Already answered at planning:** the class-versus-cell gate (plan the class), the round bound (8),
ceiling raises (permitted with recorded justification), and the shorthand scope question (both cards,
message first). Recorded here so a later reader sees the decision, not just its consequence.

## Cost

```text
attempt_cost(1) = 2 + 7 agents = 9
guide_sessions   = 1
outcome_sessions = 5 (one per ordered root, each fresh)
```

Round 1 is `9`; the floor for a clean single-round delivery is `1 + 9 + 5 = 15` sessions. Later rounds
resolve their agent count at each dirty repair's pre-implementation checkpoint.

## Iteration ledger — printed into the reply as it runs

| Iter | Delivery round | Phase | exact O(n) | exact left(n) | exact entered(n) | exact target subset | Current guide | Round cost | Progress | Gate | Terminator |
|---|---|---|---|---|---|---|---|---|---|---|---|

Written once, at the terminator, to
`docs/impl-guides/review-cycle-delivery-20260818-1443-ledger-YYYYMMDD-HHMM.md`.

## Handoff
- Source: `docs/audits/operator-findings-20260818-1335-card-source-shorthand.md`, `docs/audits/operator-findings-20260817-2339-wave-dispatch-and-test-scoping.md`, `docs/audits/operator-findings-20260818-1310-report-cell-class.md`, `docs/audits/operator-findings-20260818-1510-duplicate-full-suite-runs.md`, `docs/impl-guides/code-review-report-v14-impl-guide-20260817-2209-verify-report-20260818-0341.md`
- Scope: none — this plan owns no finding or card identity; the eight target refs are carried by the first guide
- State: `planned`
- Evidence: `200da33`; `O(0)` = 220 open / 602 findings; two independent corpus sweeps agreeing the parser change alters no committed artifact; the byte cascade measured live at `review-cycle` 95,891 B against a 96,000 B ceiling
- Next: `/start-impl docs/impl-guides/operator-findings-20260818-1335-card-source-shorthand-impl-guide-20260818-1443.md`
