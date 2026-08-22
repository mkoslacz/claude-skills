# Cycle plan — capability — default optimization admission

**Toolkit version:** 10.0.0
**Generated:** 2026-08-22 17:03:41 +0200
**Parent cycle:** `docs/impl-guides/review-cycle-capability-20260822-1703.md`
**Commit:** `453b8b0c6fc50af6c90e6d6ad4cf1b9b3226da41` — docs: scope default optimization admission
**Entry artifact:** `docs/audits/operator-findings-20260822-1643-default-optimization-admission.md`; `entry_projection: none`
**First guide:** `docs/impl-guides/operator-findings-20260822-1643-default-optimization-admission-impl-guide-20260822-1703.md`
**Goal doc:** `docs/impl-guides/operator-findings-20260822-1643-default-optimization-admission-impl-guide-20260822-1703-goal.md`
**Severity floor:** medium
**Start profile:** promoted
**Execution mode:** run
**Loop driver:** direct phase driver
**Goal loop available:** yes

## Scope

The operator explicitly authorized this new capability cycle on 2026-08-22. It measures every
eligible optimization from the accepted economics guide and changes a default only when the
independent same-commit evidence admits that exact V3 route. The target roots and card sources are
only the following eight new operator findings:

| Order | Root source | Target refs |
|---:|---|---|
| 1 | `docs/audits/operator-findings-20260822-1643-default-optimization-admission.md` | `OP-01`, `OP-02`, `OP-03`, `OP-04`, `OP-05`, `OP-06`, `OP-07`, `OP-08` |

The original economics guide, its accepted specification, old CR-06/EFF evidence, and the blocked
memo package are integrity and recurrence evidence only. They are not roots, cards, a partial
projection, or a package to reopen. Compact projection after a durable artifact is already default;
grouping, routed review, and reuse remain conditional when their input does not prove safety.

## Steps

| # | Step | Invocation / boundary | Fresh session | Notes |
|---:|---|---|---|---|
| 1 | package | `/impl-guide docs/audits/operator-findings-20260822-1643-default-optimization-admission.md medium --runtime-profile promoted --goal` equivalent | no | emit and commit this exact plan, first guide, and Goal package; no candidate measurement occurs during planning |
| 2 | candidate implementation | `begin_implementation_attempt` for all first-guide cards, then `/start-impl docs/impl-guides/operator-findings-20260822-1643-default-optimization-admission-impl-guide-20260822-1703.md` | no | implement V3 candidates, contracts, and prospective B0 only; commit the implementation report before any candidate arm runs |
| 3 | independent admission | `/impl-verify {first guide} {newer implementation report}` | yes | no-history protected verifier launched with explicit Terra/ultra receipt runs one retained control/candidate shadow for each V3 revision; it neither guesses runtime facts nor changes a default |
| 4 | measure | `/outcome-review docs/audits/operator-findings-20260822-1643-default-optimization-admission.md {closing verify report}` | yes | measure all eight expected effects; rejected/incomplete routes remain full, admitted-but-unflipped routes emit their exact effect branch |
| 5 | selective cutover re-plan | `/impl-guide {exact admitted effect report} medium --runtime-profile promoted` | no | only admitted mechanisms receive selector-only cutover cards; each retains its full fallback and gets a new fresh verification/outcome |
| 6 | terminal | phase machine → one full ledger → protected attestation | yes | no legacy root is silently adopted; a target IV/EFF follows only its exact guide |

## Runtime checkpoints

| Value | Resolution |
|---|---|
| source report | `docs/audits/operator-findings-20260822-1643-default-optimization-admission.md` |
| baseline commit | `453b8b0c6fc50af6c90e6d6ad4cf1b9b3226da41`; `git cat-file -t` returned `commit` |
| current guide | `docs/impl-guides/operator-findings-20260822-1643-default-optimization-admission-impl-guide-20260822-1703.md` |
| Goal package identity | exact Goal doc + First guide + this Cycle plan as Parent cycle |
| start profile | promoted; preserve on each legal re-plan |
| pending implementation attempt | none at package emission; full exact card set is admitted immediately before agents |
| original roots | the one ordered source above; never substitute an old guide, EFF, or projection |
| resume artifact | none |
| protected verifier | fresh no-history `gpt-5.6-terra` at `ultra` when the live selector accepts it; record actual receipt or BLOCK |
| cost | one `/start-impl` plus fresh verify is one delivery round; guide waves and outcomes do not spend another round |

## Delivery phase snapshot at emission

```text
entry_projection: none
root_sources: [docs/audits/operator-findings-20260822-1643-default-optimization-admission.md]
work_source: docs/audits/operator-findings-20260822-1643-default-optimization-admission.md
effect_source: none
outcome_pending: [docs/audits/operator-findings-20260822-1643-default-optimization-admission.md]
effect_queue: []
current_effect_source: none
closure_guide: docs/impl-guides/operator-findings-20260822-1643-default-optimization-admission-impl-guide-20260822-1703.md
current_guide: docs/impl-guides/operator-findings-20260822-1643-default-optimization-admission-impl-guide-20260822-1703.md
pending_implementation_attempt: none
latest_impl_report: none
verification_chain_head: none
repair_cards: []
invocation_interface_cards: []
target_open_refs: [docs/audits/operator-findings-20260822-1643-default-optimization-admission.md#{OP-01,OP-02,OP-03,OP-04,OP-05,OP-06,OP-07,OP-08}]
O(0): [101 exact refs; stdout SHA-256 24725e0c2fd66db9b29fc1c993fbcf347db5a86f2b275562902327b42b422a5d]
left(0): []
entered(0): []
target_subset: [docs/audits/operator-findings-20260822-1643-default-optimization-admission.md#{OP-01,OP-02,OP-03,OP-04,OP-05,OP-06,OP-07,OP-08}]
entering_ref_accounting: []
severity_floor: medium
delivery_round: 0/5
```

## Goal package and activation

The direct phase driver activates the stable Goal package after the package commits. Its condition
is bounded, records every durable result before compact chat output, and treats a missing capability,
outside ref, or failed global gate as `BLOCKED`:

```text
Prowadź capability delivery dla docs/impl-guides/operator-findings-20260822-1643-default-optimization-admission-impl-guide-20260822-1703-goal.md wyłącznie według references/prototype-delivery-phase-machine.md i references/review-cycle-phase-contract.py. Target to osiem OP z docs/audits/operator-findings-20260822-1643-default-optimization-admission.md. Przed /start-impl dopuść pełny zestaw IMPL-01…IMPL-09 przez begin_implementation_attempt. Pierwsza implementacja tworzy tylko V3 candidates, testy i prospektywny B0; po commicie impl-report świeży verifier Terra/ultra uruchamia dokładnie jeden control/candidate shadow na rewizję, zapisuje pełne dane i nie zmienia defaultu. Każdy nieudany lub niepełny shadow zachowuje full fallback; tylko admitted wynik może przez osobny exact effect guide zmienić jeden selector, potem musi przejść świeży verify i outcome. Po clean chain zmierz source root, następnie effect queue. Zachowaj ten Goal, First guide, Parent cycle, medium i promoted. Nowy ref poza targetem, decyzja, version, brak protected capability, niezielony gate, 2 puste left(n) lub próba 6 kończą BLOCKED. Przed SUCCESS/BLOCKED zapisz, sprawdź, commituj i zdigestuj jeden pełny ledger; tylko protected v1 attestation może zakończyć pętlę.
```

## Termination

| Element | Value | Where it comes from |
|---|---|---|
| progress measure | exact refs leaving `O(n)` | this plan |
| stall window | 2 consecutive observations with empty `left(n)` | `references/goal-loop.md` |
| round bound | 5 implementation → fresh-verification attempts | this plan |
| severity floor | medium | source rows and this plan |
| success | all eight target outcomes are measured; admitted routes are cut over and reverified, non-admitted routes retain documented fallbacks; target/effect queue empty and BCs/gates pass | phase machine |

## Open set at emission

`python3 references/finding_guard.py open --root .` produced 101 open refs across 729 findings.
The complete stdout SHA-256 is
`24725e0c2fd66db9b29fc1c993fbcf347db5a86f2b275562902327b42b422a5d`. This is its lossless
compressed identity rendering:

- `docs/audits/code-review-report-v11.md`#{CR-72,CR-73,CR-76,CR-77}
- `docs/audits/code-review-report-v13.md`#{CR-07,CR-10,CR-11}
- `docs/audits/latest-changes-review-20260816-2146.md`#{LCR-13,LCR-14,LCR-15,LCR-16,LCR-17}
- `docs/audits/operator-findings-20260806-2119.md`#{OP-04}
- `docs/audits/operator-findings-20260814-0934-probe-workspace-lifecycle.md`#{OP-01}
- `docs/audits/operator-findings-20260814-1404-probe-worktree-correction-and-bloat-proof.md`#{OP-01}
- `docs/audits/operator-findings-20260818-1749-probe-baseline-per-batch.md`#{OP-01}
- `docs/audits/operator-findings-20260819-1713-launch-and-concurrency.md`#{OP-01,OP-02,OP-03,OP-04}
- `docs/audits/operator-findings-20260822-0954-memoization-expected-effect.md`#{OP-01}
- `docs/audits/operator-findings-20260822-1643-default-optimization-admission.md`#{OP-01,OP-02,OP-03,OP-04,OP-05,OP-06,OP-07,OP-08} — target
- `docs/audits/outcome-review-latest-changes-review-20260807-1305-20260807-1728.md`#{EFF-01,EFF-02}
- `docs/audits/outcome-review-operator-findings-20260806-0750-impl-guide-20260806-0846-verify-report-20260806-0935-impl-guide-20260806-1025-verify-report-20260806-1416-20260806-2008.md`#{EFF-01}
- `docs/audits/outcome-review-operator-findings-20260806-1400-20260806-2007.md`#{EFF-01}
- `docs/audits/outcome-review-operator-findings-20260819-1440-session-learnings-skills-20260821-1455.md`#{EFF-01}
- `docs/impl-guides/code-review-report-v11-impl-guide-20260804-1951-verify-report-20260804-2256-impl-guide-20260804-2305-verify-report-20260805-0116.md`#{IV-10,IV-11,IV-12,IV-13,IV-14,IV-15,IV-16,IV-17,IV-18,IV-19,IV-20,IV-21,IV-22,IV-23,IV-24,IV-25}
- `docs/impl-guides/code-review-report-v11-impl-guide-20260804-1951-verify-report-20260804-2256.md`#{IV-04,IV-12,IV-19,IV-22,IV-23}
- `docs/impl-guides/code-review-report-v12-impl-guide-20260805-1022-verify-report-20260805-1147-impl-guide-20260805-1152-verify-report-20260805-1301-impl-guide-20260805-1306-verify-report-20260805-1535.md`#{IV-13}
- `docs/impl-guides/code-review-report-v12-impl-guide-20260805-1022-verify-report-20260805-1147-impl-guide-20260805-1152-verify-report-20260805-1301.md`#{IV-01,IV-02,IV-05,IV-07,IV-09,IV-14,IV-15}
- `docs/impl-guides/code-review-report-v12-impl-guide-20260805-1022-verify-report-20260805-1147.md`#{IV-02,IV-04,IV-05,IV-20,IV-21,IV-22,IV-23,IV-24,IV-25,IV-26,IV-27,IV-28}
- `docs/impl-guides/delivery-chain-live-impl-guide-20260819-1109-verify-report-20260819-1707.md`#{IV-01,IV-02}
- `docs/impl-guides/operator-findings-20260805-0802-impl-guide-20260805-0805-verify-report-20260805-1024.md`#{IV-03,IV-07,IV-08,IV-09,IV-10,IV-11,IV-12,IV-13,IV-14,IV-15,IV-16}
- `docs/impl-guides/operator-findings-20260805-0802-impl-guide-20260805-0805-verify-report-20260819-0241.md`#{IV-01}
- `docs/impl-guides/operator-findings-20260806-1300-impl-guide-20260806-1517-verify-report-20260806-1948-impl-guide-20260806-2039-verify-report-20260806-2350.md`#{IV-03,IV-05}
- `docs/impl-guides/operator-findings-20260806-1300-impl-guide-20260806-1517-verify-report-20260806-1948-impl-guide-20260806-2039-verify-report-20260807-0649.md`#{IV-01,IV-03}
- `docs/impl-guides/operator-findings-20260806-1300-impl-guide-20260806-1517-verify-report-20260806-1948.md`#{IV-05}
- `docs/impl-guides/operator-findings-20260806-2119-impl-guide-20260806-2158-verify-report-20260807-0015.md`#{IV-02,IV-03,IV-04}
- `docs/impl-guides/operator-findings-20260819-1515-operator-experience-impl-guide-20260819-1526-verify-report-20260819-2341.md`#{IV-01,IV-02,IV-03,IV-04}

All non-target refs are legacy integrity evidence only. They cannot become cards without the
ordinary scope gate.

## Operator gates

| Gate | What pauses the loop | What it asks |
|---|---|---|
| proposed decision row | a `rejected`, `discharged`, or `landed` row is proposed | confirm or decline it per ref |
| version bump | `CHANGELOG.md` or `version.txt` would change | approve or decline the release act |
| scope change | `entered(n)` contains a non-target ref | include it or leave it outside; never card it first |
| decision-needed card | a card asks for a product choice | answer the exact question |
| non-converging subject | recurrence reaches its recorded threshold | change scope or stop |

## Cost

The first attempt has nine protected implementation workstreams and one fresh verifier, so its
resolved delivery estimate is `2 + 9 = 11` sessions, plus this package and one source outcome.
V3 shadows are one control and one candidate per revision, executed only by the fresh verifier after
the committed B0 report. A cutover guide is created only for admitted mechanisms; it is a later
delivery attempt, not a free retry of any shadow.

## Iteration ledger — one row per open-set observation, accumulated for one terminal artifact

`Iter` is the `O(n)` observation, never the delivery-round counter.

| Iter | Delivery round | Phase | exact O(n) | exact left(n) | exact entered(n) | exact target subset | Current guide | Round cost | Progress | Gate | Terminator |
|---|---|---|---|---|---|---|---|---|---|---|---|

## Handoff

- Source: `docs/audits/operator-findings-20260822-1643-default-optimization-admission.md`
- Scope: none — this plan owns no finding or card identity; the first guide owns the eight target finding identities
- State: planned
- Evidence: `453b8b0c6fc50af6c90e6d6ad4cf1b9b3226da41`; `O(0)` = 101 / 729; all target refs are open at emission
- Next: commit package, activate the direct phase driver, admit the exact full first-guide card set, then start the initial implementation attempt
