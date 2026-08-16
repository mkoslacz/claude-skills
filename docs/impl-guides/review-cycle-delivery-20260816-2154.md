# Cycle plan — delivery — production-repo readiness from the three-day review and audit v13

**Toolkit version:** 8.1.1
**Generated:** 2026-08-16 21:54:00
**Parent cycle:** `docs/impl-guides/review-cycle-delivery-20260816-2154.md`
**Commit:** `bdd2892` — docs: project three-day review and audit v13 into merged review v3
**Entry artifact:** `docs/audits/merged-review-v3.md`
**First guide:** `docs/impl-guides/merged-review-v3-impl-guide-20260816-2154.md`
**Goal doc:** `docs/impl-guides/merged-review-v3-impl-guide-20260816-2154-goal.md`
**Severity floor:** medium
**Start profile:** default
**Execution mode:** run
**Loop driver:** direct phase driver
**Goal loop available:** no

## Scope

Ordered original roots: `docs/audits/latest-changes-review-20260816-2146.md`, then
`docs/audits/code-review-report-v13.md`. `docs/audits/merged-review-v3.md` is the initial entry
projection and work source only — never a root, never an effect source.

Target refs: the 18 rows of those two reports at or above `medium`. Seventeen are carded;
`docs/audits/code-review-report-v13.md#CR-05` is not, because its remediation is an account-level
operator act. It stays open, is reported as open, and is recorded here as a standing gate rather
than a card.

Legacy refs outside planning scope: the remaining 202 refs open before this cycle, including 86 from
`docs/audits/code-review-report-v11.md` — among them `#CR-13`, which names the same mypy gate as
`IMPL-16` at a materially different scope and is deliberately not closed by it.

## Steps

| # | Step | Invocation | Fresh session | Notes |
|---|---|---|---|---|
| 1 | package | `/impl-guide docs/audits/merged-review-v3.md medium --goal` | no | done — guide, goal-doc and condition emitted |
| 2 | implement | preflight `begin_implementation_attempt` on the 19 exact cards; then `/start-impl docs/impl-guides/merged-review-v3-impl-guide-20260816-2154.md` | no | five guide execution waves inside one attempt |
| 3 | verify | `/impl-verify {current guide} {newer impl report}` | yes | independent executor |
| 4 | measure | `/outcome-review {root} {closing report}` per ordered root | yes | only after cumulative clean |
| 5 | re-plan if target work remains | `/impl-guide {newest exact *-verify-report-*.md} medium` | no | replaces the current guide; continue at step 2 |

## Runtime checkpoints

| Value | Resolution |
|---|---|
| source reports | `docs/audits/latest-changes-review-20260816-2146.md`, `docs/audits/code-review-report-v13.md` |
| baseline commit | `bdd2892`; `git cat-file -t bdd2892` returned `commit` |
| current guide | `docs/impl-guides/merged-review-v3-impl-guide-20260816-2154.md` |
| Goal package identity | Goal doc + First guide + this plan as Parent cycle, copied into every in-loop artifact |
| start profile | `default`; no `--runtime-profile` suffix on any invocation |
| pending implementation attempt | round 1, 19 cards, admitted |
| original roots | ordered as above; the projection is never substituted |
| resume artifact | none — new source |
| cost | round 1 = 2 + 12 agents = 14 sessions; guide 1; outcome 2 |
| invocation interface | open |

## Runtime resolution

The orchestrator resolves per-agent effort through `Workflow`, which carries an `effort` parameter
per agent, so tier resolves per card rather than collapsing to a single session-wide value. The
multi-agent opt-in comes from this cycle's active `run` directive, per `references/runtime-execution.md`
Step 2. Session model: Opus 5. Tier mapping for this host, `default` profile: `standard` →
Sonnet 5 `xhigh`, `high` → Opus 5, `economy` → Haiku-class. Live enumeration wins over this note.

## Termination

| Element | Value | Where it comes from |
|---|---|---|
| progress measure | refs leaving the open set between observations | this plan |
| stall window K | 2 | goal-loop default |
| round bound | 5 implementation → fresh-verify attempts, cycle-wide | goal-loop default |
| severity floor | medium | operator argument |
| subject recurrence | fsmonitor insulation 1 cycle; mypy gate scope 1 cycle; all others 0 | guide Step 1 |
| success | no open ref of either root at or above medium except `CR-05`, and BC-1..BC-8 all read satisfied | this plan |

## Operator gates

| Gate | What pauses the loop | What it asks |
|---|---|---|
| decision-needed card | `docs/audits/code-review-report-v13.md#CR-05` needs an account-level act no card can perform | run `gh auth refresh -h github.com -s user` and decide on Actions billing for this private repository — or confirm the cycle proceeds with CR-05 left open |
| proposed decision row | any `rejected`, `discharged` or `landed` row a skill proposes | confirm or decline, per ref |
| version bump | `CHANGELOG.md` or `version.txt` would change | approve or decline the release act |
| scope change | `entered(n)` contains a ref outside the target lineage | include it or leave it outside |
| non-converging subject | recurrence reaches the recorded threshold | change scope or stop |

## Open set at emission

`O(0)` = 231 refs. Target subset (18):

| Ref | State | Severity | Target scope |
|---|---|---|---|
| `docs/audits/latest-changes-review-20260816-2146.md#LCR-01` | planned `IMPL-05` | ❌ crit. | yes |
| `docs/audits/latest-changes-review-20260816-2146.md#LCR-02` | planned `IMPL-18` | ❌ crit. | yes |
| `docs/audits/latest-changes-review-20260816-2146.md#LCR-03` | planned `IMPL-19` | ❌ crit. | yes |
| `docs/audits/latest-changes-review-20260816-2146.md#LCR-04` | planned `IMPL-06` | ❌ crit. | yes |
| `docs/audits/latest-changes-review-20260816-2146.md#LCR-05` | planned `IMPL-07` | ❌ crit. | yes |
| `docs/audits/latest-changes-review-20260816-2146.md#LCR-06` | planned `IMPL-08` | ⚠️ med. | yes |
| `docs/audits/latest-changes-review-20260816-2146.md#LCR-07` | planned `IMPL-09` | ⚠️ med. | yes |
| `docs/audits/latest-changes-review-20260816-2146.md#LCR-08` | planned `IMPL-10` | ⚠️ med. | yes |
| `docs/audits/latest-changes-review-20260816-2146.md#LCR-09` | planned `IMPL-11` | ⚠️ med. | yes |
| `docs/audits/latest-changes-review-20260816-2146.md#LCR-10` | planned `IMPL-12` | ⚠️ med. | yes |
| `docs/audits/latest-changes-review-20260816-2146.md#LCR-11` | planned `IMPL-13` | ⚠️ med. | yes |
| `docs/audits/latest-changes-review-20260816-2146.md#LCR-12` | planned `IMPL-14` | ⚠️ med. | yes |
| `docs/audits/code-review-report-v13.md#CR-01` | planned `IMPL-01` | ❌ crit. | yes |
| `docs/audits/code-review-report-v13.md#CR-02` | planned `IMPL-02` | ⚠️ med. | yes |
| `docs/audits/code-review-report-v13.md#CR-03` | planned `IMPL-15` | ⚠️ med. | yes |
| `docs/audits/code-review-report-v13.md#CR-04` | planned `IMPL-16` | ⚠️ med. | yes |
| `docs/audits/code-review-report-v13.md#CR-05` | not attempted — operator gate | ⚠️ med. | yes, gated |
| `docs/audits/code-review-report-v13.md#CR-06` | planned `IMPL-17` | ⚠️ med. | yes |

Two `low` rows ride along as cards for file-ownership reasons and are not part of the floor:
`docs/audits/code-review-report-v13.md#CR-08` (`IMPL-04`) and `#CR-09` (`IMPL-03`). The remaining ten
`low` rows of the two roots stay open by design.

## Cost

`Σ(2 + implementation_agents(round))` — round 1 = 14 sessions, plus 1 guide session and 2 outcome
sessions = 17 at minimum, rising by `2 + agents` per dirty repair round up to the bound of 5.

## Iteration ledger

Printed into the reply on every open-set observation and written once, at the terminator, to
`docs/impl-guides/review-cycle-delivery-20260816-2154-ledger-YYYYMMDD-HHMM.md`.

| Iter | Delivery round | Phase | exact O(n) | exact left(n) | exact entered(n) | exact target subset | Current guide | Round cost | Progress | Gate | Terminator |
|---|---|---|---|---|---|---|---|---|---|---|---|
