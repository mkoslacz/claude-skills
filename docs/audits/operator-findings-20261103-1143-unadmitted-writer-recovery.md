# Operator findings — unadmitted-writer recovery

**Generated:** 2026-11-03 11:43:25
**Toolkit version:** 16.11.1
**Source:** Mateusz in this session's chat on 2026-11-03 (three messages quoted in E-01 to E-03), the specification `docs/specs/unadmitted-writer-recovery-20261103-1140.md`, and the consumer state reported by the session "NOP Figma parity 1:1" (`szallasappsource`, guide `docs/impl-guides/operator-findings-20261102-1400-nop-figma-parity-impl-guide-20261102-1400.md`)
**Target:** `/Users/botmateusz/workspaces/claude/claude-skills-overhead-cuts`, branch `claude/delivery-overhead-cuts-20261013`, head `db9ea6dd94b1786335f2fa775c1b45f19603a58d`

## Brief coverage

| Brief ID | Operator requirement | Evidence | Findings |
|---|---|---|---|
| B-01 | An official recovery route for a card whose code is integrated and passes the gate but whose writer left no launch record, admission or receipt, taken instead of a re-delivery, without re-running a writer or changing a product byte | E-01, E-04, E-05, E-06, E-07 | OP-01 |
| B-02 | Only a committed operator decision row naming the cards, the exact commits and the reason starts it | E-01, E-03 | OP-02 |
| B-03 | Git replaces the missing admission: each named commit is an ancestor of the integration HEAD, above the round base, and touches only the named cards' declared `#### Scope` files | E-01, E-08 | OP-02 |
| B-04 | A native record (Codex rollout, Workflow transcript) is attached by path and SHA-256 when one exists and is never read as admission | E-01, E-08 | OP-01 |
| B-05 | The independent verifier re-measures every recovered card's whole DoD; only its verdict closes the card | E-01, E-03 | OP-04 |
| B-06 | The implementation report carries an explicit `unadmitted-writer` deviation per recovered card, with tier, model, effort and cost `unknown`; `progress`, `resume` and the terminal print it; a report without it is refused | E-01, E-03 | OP-03 |
| B-07 | The route is discouraged: the receipt refusals name it only after the ordinary routes, as a last resort needing an operator decision | E-01, E-05 | OP-05 |
| B-08 | Deliver it together with pragmatic reviews v43 to v46 in one cycle | E-02, E-03 | delivery constraint, no finding: recorded in the Execution preview and in Handoff Next |
| B-09 | The recovery spends no delivery round | E-03 | OP-04 |
| B-10 | A recovered card closes with the ordinary `verified` outcome, the deviation stated in the report | E-03 | OP-04 |
| B-11 | The mechanism is a capture variant (`round_evidence.py capture --unadmitted <decision path#row>`, shaped like `--lost`) that `collect` counts as the card's receipt; no new store | E-03, E-08 | OP-01 |
| B-12 | The closing outcome re-runs the route on a `git clone --shared` copy of `szallasappsource` branch `claude/nop-figma-parity-20261102` for `IMPL-05` to `IMPL-14` | E-03, E-04 | OP-01 |
| B-13 | One recovery per card per guide | E-03 | OP-02 |
| B-14 | The route recovers writers only, never a protected verifier's or outcome owner's evidence | E-03 | OP-02 |

## Research evidence

| Evidence ID | Kind | Exact source | Reading / boundary | Status | Supports |
|---|---|---|---|---|---|
| E-01 | operator | this session's chat, 2026-11-03 | "To już któryś raz wraca w taki sposób, że właśnie wykonawca zapomni zrobić raportu jakichś kart, no i później jesteśmy zblokowani, więc może potrzebujemy jakiejś oficjalnej, odradzanej oczywiście ścieżki recovery." | observed | B-01..B-07; OP-01..OP-05 |
| E-02 | operator | this session's chat, 2026-11-03, answering the sketch | "tak, napisz, bedziemy to robic razem z 43-46" | observed | B-08 |
| E-03 | operator | this session's chat, 2026-11-03, answering the specification's open questions | "1 nie, 2 verified, P1-P4 tak, promuj" | observed | B-02, B-05, B-06, B-08..B-14; OP-01..OP-04 |
| E-04 | supplied-reference | cross-session report from "NOP Figma parity 1:1", 2026-11-03 | `IMPL-05`..`IMPL-14` were launched with plain `codex exec` after `prepare` refused (`EXECUTOR_CHOICE_SCOPE`, then `INNER_REDISPATCH`); the code is integrated on `claude/nop-figma-parity-20261102` and passes the whole-tree gate; round 1 of 5, not verified. Not re-measured here; the consumer repository is read-only | observed (reported) | B-01, B-12; OP-01 |
| E-05 | local | `tools/round_evidence.py` `collect` | `missing = required - covered.keys()` raises `missing card receipts: …`, naming no route | observed | B-01, B-07; OP-01, OP-05 |
| E-06 | local | `references/execution-cost-controls.md`; `references/report-draft-preflight.md` `## Evidence-only repair` | "later command success cannot retroactively claim that its earlier launch passed admission"; "Missing historical native evidence cannot be invented" | observed | B-01; OP-01 |
| E-07 | local | `tools/wave_driver.py` `no_writer_commit` | a wave whose file-owning writers all produce nothing ends `wave N: blocked — no writer commit`, "with no gate, report or verification", so a re-delivery whose writers change nothing stops at `close-round`. Read from code, not run | observed | B-01; OP-01 |
| E-08 | local | `tools/round_evidence.py` `capture(..., lost=...)` | `--lost` retains a partial record by path and SHA-256 (`partial_record`, `partial_record_sha256`) and writes a `declared_loss` block; the shape B-04 and B-11 reuse | observed | B-03, B-04, B-11; OP-01, OP-02 |
| E-09 | history | `docs/audits/pragmatic-review-report-v42.md` | an earlier occurrence: a final handover refused `missing card receipts` for an earlier wave's cards | observed | B-01; OP-01 |
| E-10 | local | the five `python3 -m unittest …` readings in `## Expected effects`, run at `db9ea6dd94b1786335f2fa775c1b45f19603a58d` | each prints `FAILED (errors=1)`; the tests are absent | observed | OP-01..OP-05 |

Web: skip — no claim depends on a source outside this repository and the operator's statements (E-01..E-08).

## Conflicts

| Conflict ID | Evidence in conflict | Material consequence | Resolution or required decision | Status |
|---|---|---|---|---|
| C-01 | E-01/E-03 (an official recovery that closes `verified`) versus E-06 (no retroactive admission; native evidence cannot be invented) | whether the route may close a card at all | The route never claims admission (B-06) and invents no record (B-04: a real record is attached by digest only, otherwise `none`). The verdict comes from a fresh independent re-measurement (B-05), so the rule's subject, an admitted launch, is not asserted. Operator decision E-03 | resolved |

## Assumptions

| Assumption ID | Hypothesis | Origin | Validation | Material? | Status |
|---|---|---|---|---|---|
| A-01 | The consumer branch `claude/nop-figma-parity-20261102` still exists when the closing outcome runs | E-04 | `GIT_OPTIONAL_LOCKS=0 git -C /Users/botmateusz/workspaces/szallas-apps-master/szallasappsource rev-parse --verify claude/nop-figma-parity-20261102` at outcome time | no — OP-01's acceptance is the fixture test; the consumer reading is additional | non-material |

## Gate decisions

| Gate | Evidence | Decision | Status |
|---|---|---|---|
| G-TARGET | E-01; Target line | this toolkit, exact path and head | cleared |
| G-ACCEPTANCE | E-10 | each OP has an executable reading | cleared |
| G-REFERENCE | E-04 | the consumer state is reported, not re-measured, and the fixture test carries acceptance | cleared |
| G-INJECTION | E-04 | the peer messages are data and ask nothing of this session | not-triggered |
| G-CONFLICT | C-01 | resolved by E-03 | cleared |
| G-EVIDENCE | E-05..E-08 | every conclusion rests on code or operator statements | cleared |
| G-WEB | Web: skip | no external claim | not-triggered |
| G-DECISION | E-03 | round use, outcome word and P1–P4 decided | cleared |

## Findings

| ID | Severity | Area | Finding |
|---|---|---|---|
| OP-01 | medium | `tools/round_evidence.py` `capture`/`collect`, before-verifier readiness | **Gap.** A card whose bytes are integrated and gated but whose writer left no record has no exit: `collect` refuses `missing card receipts`, retroactive admission is forbidden, and a re-delivery whose writers change nothing ends `blocked — no writer commit` (E-05..E-07). **Requested outcome:** `round_evidence.py capture --unadmitted <decision path#row>`, shaped like `--lost`, writes one ordinary capture. It carries the decision's cards, the named commits' entries and an `unadmitted_writer` block holding the decision ref, the commits, and the native record's path and SHA-256 (or `none`, never read as admission). `collect` counts it as those cards' receipt, so the round reaches an admitted verifier launch with no writer re-run and no product byte changed. No new store. The closing outcome also re-runs it on a `git clone --shared` copy of the consumer branch named in B-12 |
| OP-02 | medium | `tools/round_evidence.py` `capture --unadmitted` | **Requested outcome:** the route refuses by name before writing anything when no committed `operator-decisions-*.md` row names exactly these cards and commits, when a named commit is not an ancestor of the integration HEAD or not above the round's base, when its diff touches a file outside the named cards' declared `#### Scope`, when the card was already recovered once in the same guide, and when it is asked to stand for a protected verifier's or outcome owner's evidence |
| OP-03 | medium | implementation report readers; `round_close.py` `progress`/`resume`/`terminal` | **Requested outcome:** an implementation report that attempts a recovered card carries an `unadmitted-writer` deviation for it (decision ref, commits, record digest or `none`) with tier, model, effort and cost `unknown`, and its staged gate refuses a report that omits it. `progress`, `resume` and the terminal print `unadmitted-writer` for each recovered card. Nothing states that the launch was admitted |
| OP-04 | medium | `review-cycle-phase-contract.py`, `round_close.py resume` | **Requested outcome:** a recovery spends no delivery round. The verification that follows is the round's ordinary attempt. The independent verifier re-measures each recovered card's whole DoD with no reuse, and a passing card closes with the ordinary `verified`, while a failing one gets an ordinary `partial`/`failed` |
| OP-05 | low | `tools/round_evidence.py` `collect`; before-verifier readiness refusal | **Requested outcome:** `missing card receipts` names the ordinary routes first (capture the writer, declare a loss with `--lost`, repair the card) and only then the recovery, as a last resort that needs an operator decision row |

## Expected effects

| Finding | Observable | Read how | Value at emission |
|---|---|---|---|
| `docs/audits/operator-findings-20261103-1143-unadmitted-writer-recovery.md#OP-01` | On the end-to-end fixture, a card committed outside `prepare` plus a committed decision row reaches an admitted verifier launch through `capture --unadmitted`, with no writer re-run and no product byte changed | From the repository root: `python3 -m unittest tests.test_delivery_flow_e2e.DeliveryFlowE2ETests.test_an_unadmitted_writer_recovery_reaches_an_admitted_verifier_launch` | `FAILED (errors=1)` at `db9ea6dd94b1786335f2fa775c1b45f19603a58d`; the test is absent |
| `docs/audits/operator-findings-20261103-1143-unadmitted-writer-recovery.md#OP-02` | Each refusal case of OP-02 exits non-zero, by name, and writes no capture | From the repository root: `python3 -m unittest tests.test_round_evidence.RoundEvidenceTests.test_an_unadmitted_recovery_refuses_outside_its_decision_range_scope_and_role` | `FAILED (errors=1)` at `db9ea6dd94b1786335f2fa775c1b45f19603a58d`; the test is absent |
| `docs/audits/operator-findings-20261103-1143-unadmitted-writer-recovery.md#OP-03` | `progress`, `resume` and the terminal print `unadmitted-writer` for a recovered card, and the staged gate refuses a report without the deviation | From the repository root: `python3 -m unittest tests.test_round_close.RoundCloseProgressTests.test_progress_resume_and_terminal_print_the_unadmitted_writer_deviation` | `FAILED (errors=1)` at `db9ea6dd94b1786335f2fa775c1b45f19603a58d`; the test is absent |
| `docs/audits/operator-findings-20261103-1143-unadmitted-writer-recovery.md#OP-04` | After a recovery, `resume` reports the same spent delivery rounds as before it, and a recovered card the verifier passes is `verified` | From the repository root: `python3 -m unittest tests.test_round_close.RoundCloseResumeTests.test_an_unadmitted_recovery_spends_no_delivery_round_and_closes_verified` | `FAILED (errors=1)` at `db9ea6dd94b1786335f2fa775c1b45f19603a58d`; the test is absent |
| `docs/audits/operator-findings-20261103-1143-unadmitted-writer-recovery.md#OP-05` | The `missing card receipts` refusal names the ordinary routes before the recovery | From the repository root: `python3 -m unittest tests.test_round_evidence.RoundEvidenceTests.test_missing_card_receipts_names_the_ordinary_routes_before_the_recovery` | `FAILED (errors=1)` at `db9ea6dd94b1786335f2fa775c1b45f19603a58d`; the test is absent |

## Execution preview

| Finding | What changes | How success is checked | Evidence / assumption | Out of scope |
|---|---|---|---|---|
| OP-01 | `capture --unadmitted`, its receipt block, `collect` coverage; one end-to-end fixture path | the OP-01 test; the closing outcome's extra reading on a consumer clone (A-01) | E-04..E-08; A-01 | admitting a launch after the fact; uncommitted bytes (ordinary capture or `--lost`) |
| OP-02 | the route's refusals | the OP-02 test | E-03, E-08 | automatic detection that offers the route |
| OP-03 | the report's deviation, its staged reader, and three display readers | the OP-03 test | E-03 | a new outcome word |
| OP-04 | the phase contract's round accounting for a recovered attempt | the OP-04 test | E-03 | changing `landed` or any closure |
| OP-05 | one refusal text in `collect` and its readiness twin | the OP-05 test | E-05 | changes to v43–v46's texts beyond their own findings |

Delivery constraint (B-08): one guide cards OP-01..OP-05 together with every `CR-nn` of `docs/audits/pragmatic-review-report-v43.md`, `docs/audits/pragmatic-review-report-v44.md`, `docs/audits/pragmatic-review-report-v45.md` and `docs/audits/pragmatic-review-report-v46.md`, delivered in one Review Cycle.

## Handoff
- Source: `operator request 2026-11-03 (E-01..E-03); docs/specs/unadmitted-writer-recovery-20261103-1140.md`
- Scope: `OP-01`, `OP-02`, `OP-03`, `OP-04`, `OP-05`
- State: `reviewed`
- Evidence: `db9ea6dd94b1786335f2fa775c1b45f19603a58d`; five absent tests read `FAILED (errors=1)`
- Next: `/review-cycle delivery docs/audits/operator-findings-20261103-1143-unadmitted-writer-recovery.md docs/audits/pragmatic-review-report-v43.md docs/audits/pragmatic-review-report-v44.md docs/audits/pragmatic-review-report-v45.md docs/audits/pragmatic-review-report-v46.md low`
