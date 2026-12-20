# Terminal ledger — review-cycle-direct-change-20261219-2315

**Live register:** `docs/cycle-state/review-cycle-direct-change-20261219-2315-ledger-20261219-2319.md`
**Toolkit version:** 16.12.97
**State:** success — floor met
**Generated:** 2026-12-20 03:30 CET
**Rounds spent:** 1 of 5
**Goal doc:** `docs/impl-guides/rw-run-wave-readability-impl-guide-20261219-2315-goal.md`
**First guide:** `docs/impl-guides/rw-run-wave-readability-impl-guide-20261219-2315.md`
**Parent cycle:** `docs/impl-guides/review-cycle-direct-change-20261219-2315.md`
**Closing verification-chain head:** `docs/impl-guides/rw-run-wave-readability-impl-guide-20261219-2315-verify-report-20261220-0103.md`
**Closing outcome:** `docs/audits/outcome-review-operator-findings-20261219-2310-rw-run-wave-readability-20261220-0308.md`
**Replay:** `python3 tools/round_close.py resume --root . --guide docs/impl-guides/rw-run-wave-readability-impl-guide-20261219-2315.md --verification docs/impl-guides/rw-run-wave-readability-impl-guide-20261219-2315-verify-report-20261220-0103.md --ledger docs/cycle-state/review-cycle-direct-change-20261219-2315-ledger-20261219-2319.md --outcome docs/audits/outcome-review-operator-findings-20261219-2310-rw-run-wave-readability-20261220-0308.md` prints `"cycle_complete":true`

## Delivery boundary

All changes are on `claude/rw-run-wave-readability-20261219` only (HEAD `6f0ff4f68d14ef1bd2440b31f87db2fe069beaee` at ledger time). No merge to `main`, push, tag, release, `./install.sh`, `version.txt`, `CHANGELOG.md`, `CLAUDE.md` or `SKILL.md` change, guardian bridge contact or consumer-repository write took place: `git diff --name-only cabd91e7 HEAD` outside `docs/` lists only the eleven card and integration paths. Guardian mode was off for this toolkit target. The operator approved a minor release (source E-01); that release act follows this ledger separately and is not part of this cycle.

## Iteration ledger — one row per open-set observation

| Iter | Delivery round | Phase | O(n) digest + cardinality | exact left(n) | exact entered(n) | exact target subset | Current guide | Round cost | Progress | Gate | Terminator | Round bound |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 0 | 0 | package | `084e29ece9a4344cc5d4f5a40d442882ec1e6d96a6d2e6c0856ed650d19882ff` · 82 | — (first observation) | — (first observation) | `docs/audits/operator-findings-20261219-2310-rw-run-wave-readability.md#OP-01`, `docs/audits/operator-findings-20261219-2310-rw-run-wave-readability.md#OP-02`, `docs/audits/operator-findings-20261219-2310-rw-run-wave-readability.md#OP-03`, `docs/audits/operator-findings-20261219-2310-rw-run-wave-readability.md#OP-04` | `docs/impl-guides/rw-run-wave-readability-impl-guide-20261219-2315.md` | 0 | **ELI5:** cycle ledger opened; delivery round 1 of 5 not launched | none | none | 5 |
| 1 | 1 | verify clean | `206e948d01843725687c012906ddd03813456e732d970c20ddee0929de6cb089` · 78 | `docs/audits/operator-findings-20261219-2310-rw-run-wave-readability.md#OP-01`, `docs/audits/operator-findings-20261219-2310-rw-run-wave-readability.md#OP-02`, `docs/audits/operator-findings-20261219-2310-rw-run-wave-readability.md#OP-03`, `docs/audits/operator-findings-20261219-2310-rw-run-wave-readability.md#OP-04` | **empty** | **empty** | `docs/impl-guides/rw-run-wave-readability-impl-guide-20261219-2315.md` | 4 | **ELI5:** wave 1 of 1, 4 of 4 cards independently verified; 4 attempted; no round is running | PASS | none | 5 |
| 2 | 1 | outcome | `206e948d01843725687c012906ddd03813456e732d970c20ddee0929de6cb089` · 78 | **empty** | **empty** | **empty** | `docs/impl-guides/rw-run-wave-readability-impl-guide-20261219-2315.md` | 0 | **ELI5:** wave 1 of 1, 4 of 4 cards independently verified; 4 attempted; no round is running | PASS | success | 5 |

## Internal dispatch cost

| Guide | Feedback | Limit | Cycle | Kind | Wave | Agents | Dispatch | Cost event |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| docs/impl-guides/rw-run-wave-readability-impl-guide-20261219-2315.md | initial | 1 | 0 | planned | 1 | Agent 1,Agent 2 | rw-r1 | launch:b60da2367275ca516fd299373980138509da9dfa3cad0f3286f229bbea17e95d |

## Target proof

| Ref | Closed by | Outcome |
|---|---|---|
| `docs/audits/operator-findings-20261219-2310-rw-run-wave-readability.md#OP-01` | `docs/impl-guides/rw-run-wave-readability-impl-guide-20261219-2315-verify-report-20261220-0103.md` (`docs/impl-guides/rw-run-wave-readability-impl-guide-20261219-2315.md#IMPL-1` verified) | achieved in `docs/audits/outcome-review-operator-findings-20261219-2310-rw-run-wave-readability-20261220-0308.md` |
| `docs/audits/operator-findings-20261219-2310-rw-run-wave-readability.md#OP-02` | `docs/impl-guides/rw-run-wave-readability-impl-guide-20261219-2315-verify-report-20261220-0103.md` (`docs/impl-guides/rw-run-wave-readability-impl-guide-20261219-2315.md#IMPL-2` verified) | achieved in `docs/audits/outcome-review-operator-findings-20261219-2310-rw-run-wave-readability-20261220-0308.md` |
| `docs/audits/operator-findings-20261219-2310-rw-run-wave-readability.md#OP-03` | `docs/impl-guides/rw-run-wave-readability-impl-guide-20261219-2315-verify-report-20261220-0103.md` (`docs/impl-guides/rw-run-wave-readability-impl-guide-20261219-2315.md#IMPL-3` verified) | achieved in `docs/audits/outcome-review-operator-findings-20261219-2310-rw-run-wave-readability-20261220-0308.md` |
| `docs/audits/operator-findings-20261219-2310-rw-run-wave-readability.md#OP-04` | `docs/impl-guides/rw-run-wave-readability-impl-guide-20261219-2315-verify-report-20261220-0103.md` (`docs/impl-guides/rw-run-wave-readability-impl-guide-20261219-2315.md#IMPL-4` verified) | achieved in `docs/audits/outcome-review-operator-findings-20261219-2310-rw-run-wave-readability-20261220-0308.md` |

Global open set returned to the 78 pre-package legacy refs (digest `206e948d…cb089`); no ref outside the target lineage entered, and no IV or EFF was emitted. Re-read at ledger time: `python3 references/finding_guard.py open --root .` prints `open findings: 78 / 2156` with no row of the source report, and the replay above returns `open_set_digest` `206e948d…cb089`, `open_set_cardinality` 78, empty `open_target_ivs`, `effect_pending` and `outcome_pending`, `spent_rounds` 1 and `stop_reason` null.

## Report and register inventory

| Role | Path |
|---|---|
| source | `docs/audits/operator-findings-20261219-2310-rw-run-wave-readability.md` |
| specification | `docs/specs/rw-run-wave-readability-20261219-2230.md` |
| cycle plan | `docs/impl-guides/review-cycle-direct-change-20261219-2315.md` |
| goal doc | `docs/impl-guides/rw-run-wave-readability-impl-guide-20261219-2315-goal.md` |
| guide | `docs/impl-guides/rw-run-wave-readability-impl-guide-20261219-2315.md` |
| implementation (round 1) | `docs/impl-guides/rw-run-wave-readability-impl-guide-20261219-2315-impl-report-20261220-0045.md` |
| verification (round 1) | `docs/impl-guides/rw-run-wave-readability-impl-guide-20261219-2315-verify-report-20261220-0103.md` |
| closing outcome | `docs/audits/outcome-review-operator-findings-20261219-2310-rw-run-wave-readability-20261220-0308.md` |
| live ledger / stages | `docs/cycle-state/review-cycle-direct-change-20261219-2315-ledger-20261219-2319.md`, `docs/cycle-state/review-cycle-direct-change-20261219-2315-stages-20261219-2319.md` |

## Routing and admission

- Planning: one fresh no-history Claude planner at the planning rung (`claude-opus-5-5` / `xhigh`); orchestrator `claude-opus-5-5` (operator-chosen main session).
- Writers: admitted through `wave_driver.py prepare` → Workflow → `close-round --final`; two `claude-sonnet-5-5` / `high` writers (Agent 1 IMPL-1, IMPL-2, IMPL-3; Agent 2 IMPL-4) in detached isolated worktrees at the reservation commit `b0c0dcff`. No fallback, escalation, retry or internal redispatch (limit 1, used 0).
- Integration repairs (orchestrator, declared `--integration-path`/`--integration-repair`, test-only): `746a6314` (close pass 1) reads the writer commit at `HEAD~1` in `tests/test_with_run_chain_e2e.py`, a module IMPL-2's DoD names but its Scope omits; `71530ef2` (close pass 2) reconciled the joined writers in four test files with the reasons in `collect.json`, weakening no assertion. Result commit `71530ef248f2fbd15fdb4260bdb57cd7d16433c5`.
- Report signer: `claude-sonnet-5-5` / `high` (report-kit route).
- Verification and outcome: protected Workflow launches via `wave_driver.py launch-verify` / `launch-outcome`, `claude-opus-5-5` / `high`, admitted against the writer collections (verifier `verifier:rwr1v1` at `94c8d4f9`; outcome owner `outcome:rwr1o1` at `cd1ee2c8`).

## Facts that differ from the guide

- The round's own dispatch `rw-r1` was prepared by the pre-change `prepare`: no wave-start (`launched`) stage row was written, no `<run_dir>/reports/` exists in `rw-r1`, and neither writer brief carries the write-your-report line. The guide anticipated this.
- The guide expected this round's own `close-round` to run pre-change code and write no end row. Close pass 1 failed at `full-gate` (records in `tests.test_workflow_codex`, `tests.test_round_evidence` `ReceiptRoleCensusTests` and `tests.test_lightweight_contract` `ProseAssertionSubjectTests`); integration repair `71530ef2` fixed them. Pass 2 was a new process that loaded the changed `tools/wave_driver.py`, so it wrote the `wave 1 of 1 collected` row itself as the docs-only, stage-table-only commit `be97a6ff`, after the integration head.
- Because `be97a6ff` changed a gate input after the integration head, the verifier's `gate-reuse` refused and it reran both whole-tree gates at `94c8d4f9` (the cost source E-09 named, unchanged from a hand row).

## Regression and quality

| Run | Head | Tests | Result |
|---|---|---|---|
| planning baseline | `cabd91e7c737d937b35bcb74323043ef017e8281` | 7,517 / 196 modules | exit 0 |
| round 1 close-round pass 1 | `746a6314` | — | exit 1 at `full-gate` (writer/test reconciliation records, above) |
| round 1 close-round pass 2 (integration) | `71530ef248f2fbd15fdb4260bdb57cd7d16433c5` | 7,573 / 196 modules | full regression and quality gates exit 0 (runner 470.2 s) |
| verifier | `94c8d4f992b65d25ab9839adcda284584f97d22c` | 7,573 / 7,573 | PASS; quality gates 11/11; holistic audit PASS; 21 of 21 grounded managed mutations reddened |

Fifty-six tests added over the baseline, none removed; no test or coverage floor was weakened. At ledger time `python3 tools/skill_payload_budget.py` exits 0 with every skill `ok`: largest `review-cycle` 47,490 B ≤ 48,000 B, orchestration code 4,403,320 B ≤ 4,420,000 B.

## Business acceptance criteria

| ID | Result | Evidence |
|---|---|---|
| BC-1 | pass | OP-01 reading `stage_table_in_reservation_commit` `True`, `impl_after_prepare` ``**in flight** — wave 1 of 2 launched · dispatch `rw-run-1` · run …/rw-run-1`` at `94c8d4f9` and fresh at `cd1ee2c8`; skip cases (no/foreign/dirty table, `done` impl, retried `prepare`, `--reserve`/hunt) commit the ledger alone with `prepare`'s outcome unchanged (`T7`..`T24`, VPROBE-06..VPROBE-10, VPROBE-27); IMPL-1 verified; outcome achieved |
| BC-2 | pass | OP-02 reading `impl_after_close` ``**in flight** — wave 1 of 2 collected · dispatch `rw-run-1` · run …`` fresh at `cd1ee2c8`; repeated close commits nothing, refused commit leaves table/HEAD/index clean (`T25`..`T30`, VPROBE-13..VPROBE-15, VPROBE-29..VPROBE-31); live: this round's close wrote the stage-table-only commit `be97a6ff`; IMPL-2 verified; outcome achieved |
| BC-3 | pass | Two-wave chain `test_two_waves_commit_four_stage_rows_in_order_and_the_final_close_is_ok` (launched, collected, launched, collected; final close `ok`) and `RoundCloseStageRowTests` (malformed cells, `done` → in-flight refused) re-run at ledger time: 19 tests OK; VPROBE-01..VPROBE-03 reddened the shape and move rules; the verifier's real chain ran through `launch-verify`, `observe`, `resume` and closing outcome |
| BC-4 | pass | OP-03 reading `{'reports_dir': True, 'brief_lacks_own_report_path': False}`, negative control `False` for the stand-in brief; each brief names only its own slug, the Codex brief none, `validate_writer_call` admits every call, closes ignore `reports/` (`T31`..`T35`, VPROBE-18..VPROBE-21, VPROBE-28); `WriterReportFileTests` and `WaveEndStageRowTests` re-run at ledger time: 6 tests OK; IMPL-3 verified; outcome achieved |
| BC-5 | pass | OP-04 reading `{'wrapper_exit': 0, 'out_published': True, 'report_copy': 'equal'}`; obstruction, gone-wrapper and `rebind` cases (`T36`..`T44`) pass in the verifier's whole-tree run; `-k report tests.test_workflow_codex` re-run at ledger time: 6 tests OK; IMPL-4 verified; outcome achieved |

### Measurement limits

BC rows are derived from the verification report's per-card readings and probes, the closing outcome's fresh readings, and the targeted tests re-run at ledger time at `6f0ff4f6`. IMPL-4's five managed mutations could not be grounded on this host (the probe worktree's run directory is refused as temporary); its acceptance rests on the OP-04 reading moving `absent` → `equal` and its named tests. Whether a live Claude writer lands its report file (source A-02) is an operator observation on the first live Claude wave after release, never a criterion of this loop. No consumer repository, release, installed skill or operator status line was exercised.

## Critical path and cost

Critical path (commit-time proxies where no native timing exists): source to plan 27m (`cabd91e7` 22:52 → `deabba22` 23:19 CET) · wave-1 writers 35m (reservation `b0c0dcff` 23:20 → writer commits 23:55) · close pass 2 full-gate 7.8m (runner 470.2 s) · verifier about 1,075 s.

Sessions: 1 source author, 1 planner, 2 writers, 1 report signer, 1 verifier, 1 outcome owner. Writer tokens are in the implementation report's cost vector (Agent 1 output 225,055; Agent 2 output 37,191); other roles' totals are in the native records; money unavailable.

## Follow-up outside this cycle

- Release: the operator's minor release (16.13.0, source E-01) follows this ledger; the implementation and verification reports suggest one `## Current state` line in `CLAUDE.md` for the per-wave stage rows and per-agent report files.
- Stage-table ordering recurred: `observe --terminator success` (`662c9fde`) closed the stage table with `outcome-review` still `**owed**`, and `6f0ff4f6` then appended the outcome `done` row with Terminator `none`, so the table's latest row reads `none` for a complete cycle. B-18 recorded the same ordering note; still not carded.
- Toolkit defect still present (outside target lineage, not carded): `references/finding_guard.py` `_is_zero_card_cycle_plan` recognises only `review-cycle-delivery-` plan names, so a `direct-change` terminal ledger carrying a `## Handoff` Scope is refused; this ledger therefore carries no Handoff, as the RS precedent. Route: `toolkit-repair`.
- Commit of the last `code-review-report-vN.md`: `docs/audits/code-review-report-v16.md` at `162e1ef9d5b1c4b533e611c61afad80aff3951cd` (`git log -- docs/audits/code-review-report-v16.md`, ancestor of HEAD); `git diff --shortstat 162e1ef9 HEAD`: 1122 files changed, 222490 insertions(+), 24182 deletions(-).

State: verified; closing outcome achieved for all four refs; `"cycle_complete":true`. Next: none — the operator-approved minor release act (version bump, merge, tag, push, install) remains outside this cycle.
