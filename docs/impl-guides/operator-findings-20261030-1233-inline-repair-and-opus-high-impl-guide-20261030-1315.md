# Implementation guide — 16.10.0: inline trivial repairs by the orchestrator, Opus 5.5 at `high` outside planning, and two Litoralul consumer defects

**Toolkit version:** 16.9.0
**Source:** `docs/audits/operator-findings-20261030-1233-inline-repair-and-opus-high.md`, `docs/audits/pragmatic-review-report-v33.md`
**Generated:** 2026-10-30 13:15 CET
**Severity filter:** low
**Start profile:** default
**Goal doc:** `docs/impl-guides/operator-findings-20261030-1233-inline-repair-and-opus-high-impl-guide-20261030-1315-goal.md`
**First guide:** `docs/impl-guides/operator-findings-20261030-1233-inline-repair-and-opus-high-impl-guide-20261030-1315.md`
**Parent cycle:** `docs/impl-guides/review-cycle-direct-change-20261030-1410.md`
**Acceptance sweep:** none

## Subject history and triage

Mateusz's mandate of 2026-10-30 opens 16.10.0: the orchestrator writes a one-line fix or one missing test that a verification, implementation or outcome review yields "sam na miejscu, a nie odpala od początku cały flow", under rules that keep quality, and "poza operator guide i impl guide … Opus 5.5 jest na high, a nie na max". The two ordered roots are `docs/audits/operator-findings-20261030-1233-inline-repair-and-opus-high.md` (`OP-01` inline repair, `OP-02` Opus 5.5 at `high` outside planning, `OP-03` planning at `max` on both variants; all medium) and `docs/audits/pragmatic-review-report-v33.md` (`CR-01` the `php -r` proxy, `CR-02` the ledger-citing accounting digest; both ⚠️ med.), admitted as root 2 by `/add-to-cycle` (`docs/audits/operator-decisions-20261030-1405-root1-choices-and-v33-admission.md#G-138`). The severity filter is `low`, so every finding clears it and each becomes one card. Card numbering follows the roots in order: IMPL-1..IMPL-3 plan `OP-01`..`OP-03`; IMPL-4 and IMPL-5 plan v33 `CR-01` and `CR-02`. No finding is a persisting recurrence of an open ref: `finding_guard.py open` at the guide base lists 61 refs, these five and 56 others, none on these subjects. This guide proposes nothing `rejected`, `discharged` or `landed` and writes no decision row; the decisions it relies on are already committed (`## Triage notes`). Root 1's proposal P1 is no card of its own: `#G-137` admits it as an approved criterion of IMPL-1.

Mateusz's standing directions are "nie pytaj tylko działaj", "Bez efektu produkcyjnego nie ma zmiany" and "czysto, szybko, oszczednie i jakosciowo": every card's Definition of Done ends in the production effect its finding's `Read how` measures at the round's result commit, and each card's new test fails against the guide base, so reverting the fix turns a named test red.

Evidence. Root 1's readings, scripts, controls and outputs are under `/Users/botmateusz/.local/share/plumbrule/delivery-evidence/c20-20261030/readings/root1/` (`SHA256SUMS` SHA-256 `f69488868073626e3cb1af9897a60b4d51542c40b8f25919228ad2d9399d95a3`), v33's under `/Users/botmateusz/.local/share/plumbrule/delivery-evidence/c20-20261030/v33/` (`SHA256SUMS` SHA-256 `e91b6ce91d9d22d122ac493426fca6faa741e3955e5ff48ab85c5ca675743739`); `shasum -a 256 -c SHA256SUMS` read every file `OK` in both at planning. Both were measured at `dd20807c5b15d361e691dfd11f933c84ac006ba0`; the guide base `667c1719a47422045763759d7e077bec48920889` adds only `docs/audits/` and `docs/specs/` files to it, so no reading was re-run. Root 1's specification, `docs/specs/inline-repair-and-opus-high-20261030-1233.md` (a readable record, not a lifecycle artifact), carries the measured cost table, the two placement answers and the conflicts C-01..C-03 the cards inherit.

Attempted cycles, derived per subject from the lineage (an attempted cycle wrote a card, executed it, recorded an outcome, and the subject still did not close):

| Subject | Earlier cycle that named it | Card ref and recorded outcome | Attempted |
|---|---|---|---|
| `OP-01`, an in-place repair closed by a bounded `landed` row | `5a5adbfa` built the `landed` closure (szallasappsource `IV-04`, `CLAUDE.md` `## Lifecycle`); `docs/audits/operator-decisions-20261023-1242-v9-native-close-repair-run.md#G-64` set the admission cut-off; the direct fixes of 16.7.0–16.9.0 closed by operator `landed` rows (E-04) | no card ever planned an inline route, a bound or a gate on a direct commit; the `landed` closure converged; fresh | 0 |
| `OP-02`, Opus 5.5 at `high` outside planning | `docs/impl-guides/operator-findings-20261014-0752-standard-writer-and-signer-effort-impl-guide-20261014-0756.md#IMPL-1` and `#IMPL-2` lowered the standard writer and the signer | both `verified` at `docs/impl-guides/operator-findings-20261014-0752-standard-writer-and-signer-effort-verify-report-20261014-1059.md` (converged); no card lowered the `high` row or the promoted Opus arm; fresh | 0 |
| `OP-03`, the planning owners at `max` | the same verification recorded the planning rung at Opus 5.5 `xhigh`, unchanged by that round | no card planned a planning effort; fresh | 0 |
| v33 `CR-01`, a `php -r` regular-expression reading | `c466267b` built the command heads and `c3667171` (2026-09-04) the proxy reader | converged; no card named PHP; fresh | 0 |
| v33 `CR-02`, an accounting proof citing the ledger | `1bd87c5e` (2026-10-02) added the HEAD comparison and `70b80d7e` its rehash test | converged; no fixture or card cited the ledger; fresh | 0 |

No subject reaches three attempted cycles or two attempted cycles each ending in a fresh finding, so the non-converging gate does not fire; every earlier cycle listed changed tool or test files, so no subject has a paperwork cycle.

Tiers. IMPL-2..IMPL-5 are `standard`: none repeats a card that recorded `failed` or `partial`, and none names an architectural change. IMPL-2 rewrites two calibration cells and the readers that pin them (the two-cell stand-in already moves every non-planning field, E-12), adds one ladder exclusion (`#G-133`) and one history read; IMPL-3 adds one planning note read by one resolver, the report drafter's precedent; IMPL-4 and IMPL-5 carry measured prototype diffs. IMPL-1 is `high` for one named reason that matches no other card: it changes the lifecycle closure contract. A `landed` row, which the guard today only resolves, gains a diff-reading bound that `references/finding_guard.py` enforces in every `open` and `check`, and the orchestrator gains a closure route that bypasses the guide → implementation → verification round; a defect in the guard half refuses lifecycle commits in this repository and in every consumer, or lets an unbounded direct commit close a finding, and the route's gate selection is a new judgment with only a partial precedent. Standard cards run on Codex Luna (the newest release the live catalogue offers) at `max` through the Claude Workflow delegated pipeline under the executor act `docs/audits/operator-decisions-20261030-1215-c20-cycle-delegation.md#X-07`; IMPL-1 runs natively on Claude.

Wave derivation. Agents are packed by component, then checked against the four relations Step 4 names:
- File ownership. IMPL-2 and IMPL-3 both change `references/runtime-execution.md`, `tests/test_launch_preconditions.py` and `tests/test_runtime_execution_contract.py`, so they share Agent 2, IMPL-2 first: IMPL-3's planning note sits on the cell IMPL-2 rewrites, and its tests read IMPL-2's table (`Blocked by`). IMPL-1 (Agent 1), IMPL-4 (Agent 3) and IMPL-5 (Agent 4) own files disjoint from each other and from Agent 2. Four components, four agents, one wave.
- Relation 1 (a card records a measurement over another card's bytes): no card states a byte count over a path a sibling rewrites. IMPL-1's byte caps bound only its own files (`review-cycle/SKILL.md`, `references/review-lifecycle.md`, `impl-verify/SKILL.md`, `outcome-review/SKILL.md`), and IMPL-2's and IMPL-3's bound only `references/runtime-execution.md`, which no other agent changes.
- Relation 2 (a card extends an artifact a sibling creates this round): IMPL-1 creates `references/inline-repair.md`, and no other card extends it.
- Relation 3 (a card's edit moves a value recorded elsewhere) was derived by running `CLAUDE.md`'s context-budget one-liner over every scoped tracked path at the guide base. `references/review-lifecycle.md` prints `[(16433, 'experience'), (17533, 'memory'), (21141, 'review'), (25016, 'delivery')]`, `references/runtime-execution.md` `[(21141, 'review'), (25016, 'delivery')]`, `impl-verify/SKILL.md` `[(25016, 'delivery')]`, `review-cycle/SKILL.md` `[(75681, 'delivery')]`, `outcome-review/SKILL.md` `[(84506, 'delivery')]` and `references/judgment-routing.md` `[(25163, 'delivery')]`; every other scoped path prints `[]`. IMPL-1 and Agent 2 both grow mandatory-path files of the same families; the context re-record is the integration writer's step (Step 4's exception), so it orders no wave. Under the 1.10 floor the families' real rooms are delivery 1,016 B, review 1,686 B, experience 1,523 B and memory 6,351 B (ceiling / 1.10 minus the recorded maximum, `tests/fixtures/skill-behaviour/context-budget.json`); the caps below (IMPL-1 at most 450 B on `references/review-lifecycle.md` plus `impl-verify/SKILL.md`, IMPL-2 and IMPL-3 together at most 450 B on `references/runtime-execution.md`) keep the combined growth inside every room, so no ceiling re-floor precedes the growth. `tools/skill_payload_budget.py` measures `review-cycle/SKILL.md` at 47,919 B against its 48,000 B target, 81 B of room, and only IMPL-1 grows it. No fixture under `tests/fixtures/` binds a byte count to any other scoped file.
- Relation 4 (a card whose subject exists only after a sibling's removal): none.
- No pair of Definition-of-Done claims is mutually unsatisfiable: `OP-02`'s reading runs `--part roles`, which excludes planning, and IMPL-3's DoD keeps that reading at its after-value while asserting planning at `max`.

Wall clock, for sizing only (no card is measured against it): the baseline run spent 972.5 s in `tests.test_terminal_owner`, 937.7 s in `tests.test_delivery_flow_e2e` and 771.2 s in `tests.test_wave_driver`, three of IMPL-2's modules, so Agent 2 is the wave's long pole.

The repository declares no whole-set acceptance command, so `**Acceptance sweep:**` is `none`; each card's own reading and tests are its measurement.

## Triage notes

Decisions this guide relies on, already committed and cited, never restated as decisions here:
- `docs/audits/operator-decisions-20261030-1215-c20-cycle-delegation.md#X-07`: economy and standard implementation in this session's invocation `claude-code:269d9f32-d4b4-4114-aecd-e7a6489eeda9` runs on Codex Luna (the newest release the live catalogue offers) at `max` through the Claude Workflow delegated pipeline; `high` stays native Claude; protected roles stay under the delegated capability floor.
- `docs/audits/operator-decisions-20261030-1405-root1-choices-and-v33-admission.md#G-129` (both sides of the G-64 cut-off, after it only what G-64 admits, never inside the three no-commit windows), `#G-130` (no severity exclusion), `#G-131` (one owner, `references/inline-repair.md`; `references/review-lifecycle.md`, `review-cycle/SKILL.md` and the verify/outcome skills cite it conditionally; no mandatory-path growth beyond a citation), `#G-132` (the guard's existing `landed` reader enforces the bound, triggered by the `Inline-repair:` trailer) and `#G-136` (an inline repair after the last closing outcome owes one closing-outcome pass): approved criteria of IMPL-1.
- `#G-137`: proposal P1, the inline route's targeted gate on integration-owner patches and operator-confirmed `landed` fixes without the bound, admitted as an approved criterion of IMPL-1; its selection reaches `tests.test_lightweight_contract`'s prose-assertion sweep from a touched test file and an importer's reader (`tests.test_integrator_brief_rows` from `tools/workflow_codex.py`).
- `#G-133` (a `standard`/`promoted` failure retries on the `high` row's within-row alternative, Fable 5.1 `xhigh`/`high`, never the pair that failed) and `#G-134` (no Opus 5.5 `max` verifier or outcome-owner admission; retained owners stay readable): approved criteria of IMPL-2.
- `#G-135` (both `planning` variants resolve Opus 5.5 `max`; no other route gains `max`): approved criterion of IMPL-3.
- `#G-138`: v33 admitted as this cycle's second root, planned in this guide.

Choices the sources left to the planner, taken here and not operator decisions:
- IMPL-1: the bound has one definition, in `references/finding_guard.py`; the guard's `landed` reader and the dispatcher's inline form both call it, so the commit route can never admit what the reader refuses.
- IMPL-1: the targeted gate's selection, derived from the staged paths by code (What to do, step 4), is `#G-137`'s text made concrete: the touched test modules, their reverse importers through test-module imports, `tests.test_lightweight_contract` for any touched `tests/` path, and the corpus sweeps narrowed to the touched paths.
- IMPL-1: the three no-commit windows stay an orchestrator instruction stated in `references/inline-repair.md` and pinned by a prose-contract test. No code reads a wave's or a protected owner's state; `CLAUDE.md` already keeps inline main-session ownership an instruction no executable checks. This is how the source's execution-preview check (3), "the orchestrator procedure's windows hold", is read.
- IMPL-1: `review-cycle/SKILL.md` gets its citation inside the 81 B its payload target leaves; the specification's "about 51 KB of room" is that file's context-budget room, not its payload room.
- IMPL-2: the terminal owner's retained read admits, at the owner's floor, the union of today's pairs and the pairs the contract committed at the guide base listed; it reads that contract from the toolkit's own history, as `tools/implementation_authorship.py` `_identity_contract` reads a recorded contract. That union is exactly `OP-02`'s retained after-value.
- IMPL-3: the planning effort is a note on the `high` row's Opus 5.5 arm that only the planning rung reads, the report drafter's precedent (`tools/implementation_authorship.py` `_drafter_arm`), as the source's "one way, left to the planner" proposes; a contract with no readable note refuses the planning rung by name.

Source assumptions carried into cards: root 1's A-01 (everything under `/Users/botmateusz/.local/share/plumbrule/delivery-evidence/c20-20261030/readings/root1/` stays byte-identical until the closing outcome; same for `/Users/botmateusz/.local/share/plumbrule/delivery-evidence/c20-20261030/v33/`), A-02 (the guard's bound does not depend on the finding's prefix, so an `IV-nn` or `EFF-nn` closure behaves as `OP-01`'s fixture does; IMPL-1 tests it), A-03 (after an inline repair touches a card's declared scope, a re-measurement verification pass reuses the earlier implementation report), A-04 (`OP-02`/`OP-03` read the tree's own cache-shaped model fixture) and A-05 (the terminal owner's `_launched_pair_allowed` is the one history read among the four floor sites).

## Open at planning

- IMPL-1's native writer resolves the guide base's `high` rung, Opus 5.5 `max`: IMPL-2's table reaches the tree only at this wave's close. Holding that writer at Opus 5.5 `high` would need a second wave (IMPL-1 after IMPL-2 integrates); this plan keeps one wave (`## Execution plan`).
- This cycle's protected verifier and its closing outcome owner launch after the final close, at a head carrying IMPL-2, whose admission admits Opus 5.5 at `high` only (`#G-134`): `launch-verify` and `launch-outcome` take `--model opus --effort high`. That launch is `OP-02`'s production observation. If IMPL-2 does not integrate, the head's admission is 16.9.0's and the launch takes the effort that admission admits.
- Litoralul's own `resume` with its original accounting (v33 `CR-02`) is a consumer production observation, read only in a fresh `git clone --shared` copy, never written.
- `CLAUDE.md`'s current-state and calibration lines that this batch makes stale are updated at the release step, after `CLAUDE.md`'s readers run.

New shared mechanisms (Step 5) are listed under `## New Patterns This Guide Introduces`.

Outside this guide's scope, and named so their absence is not read as completion: the 56 other refs `finding_guard.py open` lists at the guide base, none in this lineage; the roots' informational rows B-03, B-06, B-07 and B-08; v33's `## Priced and kept` rows and its dropped additive recommendations.

## Requirement trace

| Source | Production caller and owner | Observable | Integration owner |
|---|---|---|---|
| `docs/audits/operator-findings-20261030-1233-inline-repair-and-opus-high.md#OP-01` | the orchestrator stages an in-bound repair → `tools/lifecycle_gate_dispatch.py --commit-index --inline-repair` → the guard's bound and open-finding derivation → the targeted gate → `admitted_commit` with the `Inline-repair:` trailer; the closing decision report's `landed` row → `finding_guard.py open`/`check` → `analyze`'s `landed` loop → the bound; IMPL-1, Agent 1 | `OP-01` reading; the first in-bound IV/EFF of a cycle closing `landed` with no round (production observation) | Orchestrator integrator |
| `docs/audits/operator-findings-20261030-1233-inline-repair-and-opus-high.md#OP-02` | `references/runtime-execution.md` `## Advisory calibration` → `launch_preconditions.advisory_claude_column`/`judgment_pairs_at_or_above` → `protected_runtime_record._admit_judgment_pair` (`launch-verify`, and the `--preflight` step of `launch-verify` and `launch-outcome`), `wave_driver.resolve_launch_pair` (`prepare`), `launch_preconditions.py rung` (cardless roles), `implementation_authorship.resolve_route` (`report-kit`), `terminal_owner._resolved_pair`/`_launched_pair_allowed` (`round_close.py terminal`), `delegated_routing.validate_request` (a Claude retry); IMPL-2, Agent 2 | `OP-02` reading; this cycle's own `launch-verify`, `launch-outcome` and `report-kit` records (production observation) | Orchestrator integrator |
| `docs/audits/operator-findings-20261030-1233-inline-repair-and-opus-high.md#OP-03` | `launch_preconditions.py rung --task-class planning` → `resolve_cardless_rung` → the planning effort; the planning owners' launch per `references/judgment-routing.md`; IMPL-3, Agent 2 | `OP-03` reading; the next planning dispatch (production observation) | Orchestrator integrator |
| `docs/audits/pragmatic-review-report-v33.md#CR-01` | `tools/lifecycle_gate_dispatch.py` staged source sweep (`_with_staged_source_proxy_reader`) → `tests.test_falsifiable_card_contract` → `proxy_reading_defects` → `read_how_command` and `proxy_reading_reasons`; IMPL-4, Agent 3 | v33 `CR-01` reading | Orchestrator integrator |
| `docs/audits/pragmatic-review-report-v33.md#CR-02` | `round_close.py resume --ledger … --outcome-accounting …` → `resume_machine` → `_ClosingOutcomeReplay` → `_outcome_accounting`'s provenance comparison; IMPL-5, Agent 4 | v33 `CR-02` reading; Litoralul's own resume (production observation) | Orchestrator integrator |

## Cards

### IMPL-1: An in-bound IV/EFF fix is committed inline through a gated index-commit form and closed by a `landed` row the guard bounds

**Source:** `docs/audits/operator-findings-20261030-1233-inline-repair-and-opus-high.md#OP-01`
**Severity/Priority:** medium
**Workstream:** A — Inline repair route
**Wave:** 1
**Reasoning tier:** high
**Gate reader:** `tests/test_finding_guard_2.py`
**Test baseline:** `Ran 5811 tests in 2774.5s across 118 modules (0 failed)`, `python3 tools/concurrent_test_run.py`, measured at `dce77556d1d220d3d1902c6d211333820c86f9ae` (the 16.9.0 release gate, run under the host gate lock; log `/Users/botmateusz/.local/share/plumbrule/delivery-evidence/c20-20261030/baseline/release-gate2.log`, SHA-256 `94ef53197bf4c56815e16b2ccbdf3e15dee95461e18905a7018b5a34ada403af`); the guide base `667c1719a47422045763759d7e077bec48920889` differs from it in no file under `tools/`, `references/` or `tests/` (`git diff --stat dce77556 667c1719 -- tools references tests` prints nothing). Modules: `tests.test_finding_guard_2` 94.9 s, `tests.test_lifecycle_gate_dispatch` 302.5 s, `tests.test_finding_guard` 371.4 s; the seconds figures are retained only to size the run.

#### Context

`references/finding_guard.py`'s `analyze` resolves a `landed` row's `Delivery commit` (`<commit>^{commit}`) and strips the row when it does not resolve; it reads no diff and no trailer (`references/review-lifecycle.md` `## Finding decisions`, the `landed` bullet). `tools/lifecycle_gate_dispatch.py --commit-index` commits exactly the staged set with hooks disabled and no gate (`admitted_commit`). So a one-line fix or a single missing test that a verification (`IV-nn`) or an outcome review (`EFF-nn`) yields has two routes: a full replan round (3 h 45 min and 4 h 22 min measured) or a per-fix operator `landed` row over an ungated direct commit. Of 34 direct fixes in 16.7.0–16.9.0, 7 fit a one-line-or-one-test bound and none later broke a gate; 4 of the 27 larger ones did, each committed with no gate, and they cost one verifier's verdicts on 12 cards plus 43, 50 and 45 minutes of refused or failed runs (E-04..E-06). `#G-129`..`#G-132`, `#G-136` and `#G-137` approve the route: one owner, the existing `landed` reader enforcing the bound by the delivery commit's trailer, an inline form of the index-commit route that runs a targeted gate, and the same targeted gate without the bound on integration-owner patches and operator-confirmed `landed` fixes. This card's triage line names the architectural reason for `high` (`## Subject history and triage`).

Production observation, not a Definition-of-Done bullet: the first in-bound `IV-nn` or `EFF-nn` of a cycle closes `landed` with no guide and no round.

#### Reading at guide time

`docs/audits/operator-findings-20261030-1233-inline-repair-and-opus-high.md#OP-01` — Read how: `python3 -B /Users/botmateusz/.local/share/plumbrule/delivery-evidence/c20-20261030/readings/root1/inline_repair_landed.py references/finding_guard.py` — from the toolkit repository root, under the published gate's interpreter (`markdown_it` importable; otherwise the script exits 1 and prints no value). Script SHA-256 `3671903a575efc6fea076009eaa7cfb78fd2df814eb7a2eb247cd9eb3ee6ef56`. Each arm builds a fresh fixture repository: an operator-findings report whose `OP-01` names `pkg/mod.py`, the fix commit or commits, and a decision report with one `landed` row citing the fix. It then runs the measured guard's `open --root <fixture>`. An arm reads `closed` (exit 0, the ref absent from the open table's `Finding` column), `open` (exit 0, the ref present) or `refused` (non-zero exit). The reading is exact and structural: the exit status and the exact `Finding` cell. Negative controls: the same command with `--controls` → `control-no-decision=open; control-unresolvable=refused` at the emission head. Positive control: `controls/standin-inline-bound.diff` (66 lines added in the guard's `landed` loop) applied in a disposable clone → `line-fix=closed; missing-test=closed; over-bound=refused; foreign-file=refused; second-attempt=refused; operator=closed`

Value at emission: At `dd20807c`: `line-fix=closed; missing-test=closed; over-bound=closed; foreign-file=closed; second-attempt=closed; operator=closed`; after this finding: `line-fix=closed; missing-test=closed; over-bound=refused; foreign-file=refused; second-attempt=refused; operator=closed`

Recorded at emission by the root's drafter at `dd20807c5b15d361e691dfd11f933c84ac006ba0` in `/Users/botmateusz/.local/share/plumbrule/delivery-evidence/c20-20261030/readings/root1/out/op01-at-dd20807c.txt` (SHA-256 `78a49c0f7b307549c5923ad1f0997e66419104ced83e32df923b80e1d9c1cfc0`), its controls in `out/op01-controls-at-dd20807c.txt` (`3895c3bf05a0bf13c798694191a21c138e4f0e4d4928be65be3e9941be38d7d5`) and its positive control in `out/op01-positive-control.txt` (`18aafd813b4a17bb2e78af34d713d81d8ee779c1e12f4e72a3d90cf36a6e3615`), all pinned in `/Users/botmateusz/.local/share/plumbrule/delivery-evidence/c20-20261030/readings/root1/SHA256SUMS`, which reads every file `OK` at planning. The bytes the reading measures are unchanged at the guide base (`git diff --stat dd20807c 667c1719 -- tools references tests` prints nothing; only `docs/audits/` and `docs/specs/` changed), so the emission value is the guide-time value and the reading was not re-run.

#### What to do

1. Create `references/inline-repair.md`, the rule's one owner (`#G-131`), on demand and short. State each of these once:
   - Subjects: an open `IV-nn` or `EFF-nn` of the running cycle's chain, or a finding admitted into the running version under G-64; never a finding an active card plans.
   - The bound: one commit holding at most one changed file within 3 added and 3 removed lines that the finding's own `## Findings` row or `## Expected effects` row names, plus at most one test file whose change only adds lines, and nothing else; never a lifecycle artifact or a dependency manifest; one inline attempt per finding; the finding's published `Read how` is an executable command.
   - The commit: the inline form of the index-commit route (step 3), which runs the targeted gate (step 4) and writes the trailer `Inline-repair: <exact path#ID>`; the full gate still runs at the next close, verification and release.
   - The closure: an ordinary eight-cell `landed` row whose `Read how` is the finding's own reading (for a missing test, the new test's revert probe), whose `Value at decision` records the readings at `<commit>^` and at `<commit>`, which differ, and whose `Confirmed by` names the operator's standing authorization, `docs/audits/operator-findings-20261030-1233-inline-repair-and-opus-high.md#OP-01`. It is not a proposed decision row, so `review-cycle`'s first operator gate and the Goal condition's proposed-decision stop do not fire on it.
   - Independence: the orchestrator never marks a card `verified`; a fresh independent verification re-measures each card whose declared scope the commit touched; the closing outcome re-reads every inline `landed` row; an inline repair committed after the last closing outcome owes one closing-outcome pass over its row before the cycle completes (`#G-136`).
   - Placement (`#G-129`, `#G-130`): both sides of the G-64 cut-off, and after it only what G-64 already admits; never between a protected verifier's or outcome owner's start and its report commit, between a wave's prepare and its close, or during `close-round`; no severity exclusion.
   - Escalation: anything outside the bound, a second attempt, a failed gate, a reading that does not move, or any judgment call (a DoD reading, a scope choice) takes the full route.
   - P1 (`#G-137`), one sentence: integration-owner patches and operator-confirmed `landed` fixes take the same targeted gate, without the bound and without the trailer.
2. In `references/finding_guard.py`, give the bound one definition both callers use, and call it from `analyze`'s `landed` loop once the delivery commit resolves. A delivery commit with no `Inline-repair:` trailer keeps today's behaviour, the operator arm. A trailered one is refused and stripped — an error naming the row and the reason, then `_strip_decisions`, exactly as the unresolvable-commit branch does, so `open` and `check` refuse alike — when its trailer names another finding or more than one, its changed paths exceed the bound, a non-test path it changes is named by neither the finding's `## Findings` row nor its `## Expected effects` row, it changes a lifecycle artifact or a dependency manifest, or an earlier commit in its ancestry carries `Inline-repair:` for the same finding. Read every Git fact through the guard's own `_git`, so hooks and lazy fetch stay denied. Follow the pattern in `/Users/botmateusz/.local/share/plumbrule/delivery-evidence/c20-20261030/readings/root1/controls/standin-inline-bound.diff` (66 lines in the `landed` loop); it reads the finding's row by a line prefix and has no lifecycle-artifact or manifest refusal, so own the result, not the stand-in.
3. In `tools/lifecycle_gate_dispatch.py`, add the inline form of `--commit-index`: `--inline-repair <path#ID>` beside `--message-file` and the optional `--path` set. Before any commit it refuses unless the ref is open in the guard's own derivation and planned by no active card, the finding's `## Expected effects` row exists and its `Read how` cell holds a backticked command, the staged set read against HEAD meets the guard's bound, and the targeted gate of step 4 exits 0. It then commits through `admitted_commit` with `Inline-repair: <exact path#ID>` as the message's trailer and prints the `admitted-commit-v1` JSON with the ref. Add the P1 form (`#G-137`) as one more `--commit-index` option that runs the same targeted gate before the commit, with no bound and no trailer. Plain `--commit-index` stays exactly as it is: no gate, no trailer. A refusal leaves HEAD and the index unchanged.
4. Derive the targeted gate's module selection from the staged paths in code, never from a written module list: every staged `tests/test_*.py` module; every `tests/test_*.py` module that imports a staged Python module, directly or through test modules it imports (`tests.test_integrator_brief_rows` reaches `tools/workflow_codex.py` through `tests.test_workflow_codex`); `tests.test_lightweight_contract` whenever a staged path is under `tests/`, because its prose-assertion sweep (`ProseAssertionSubjectTests`) reads every test module; and the corpus sweeps of the `GATE_COMMANDS` readers, narrowed to the staged paths through the existing `LIFECYCLE_GATE_STAGED_PATHS` binding (`tests/gate_scope.py` `staged_subject_paths`). Follow the reverse-import walk of the retired `integration_modules` (`git show 0fd9cdd1^:tools/concurrent_test_run.py`), without its `wave` depth and its fixed `forced` set. Run the selection under the host gate lock, as the dispatcher's integration gates run, through `tools/concurrent_test_run.py --module …` or `python3 -m unittest`.
5. In `references/review-lifecycle.md`'s `landed` bullet, add one clause citing `references/inline-repair.md`: a delivery commit carrying `Inline-repair:` must also meet that bound, or the row is refused and stripped. Name the bound among the checks the paragraph after the bullets says the checker enforces. Keep every phrase `tests/test_finding_guard_2.py`'s `test_the_contract_states_the_landed_closure_and_its_reading` pins byte-identical.
6. Cite `references/inline-repair.md` conditionally, once in each of `review-cycle/SKILL.md`, `impl-verify/SKILL.md` and `outcome-review/SKILL.md` (`#G-131`). In `review-cycle/SKILL.md`, operator gate 1's "Only an operator-confirmed row closes a finding", which no test pins, is a place inside the 81 B its payload target leaves. In `impl-verify/SKILL.md`, an `Inline-repair:` commit that touched a card's declared scope re-opens that card for re-measurement like any scope change, and is no implementation evidence. In `outcome-review/SKILL.md`, an inline `landed` row is re-read like any `landed` row. Word each sentence with a condition word `tests/test_skill_behaviour.py`'s `mandatory_references` reads (`CONDITION_MARKERS`), so the reference joins no skill's mandatory path.
7. Add the tests below: guard behaviour beside `test_a_landed_row_closes_a_finding_no_card_ever_planned` in `tests/test_finding_guard_2.py`, reusing its `landed_root` fixture; the rule-text test there too, declared `@assertion_subject(PROSE_CONTRACT_SUBJECT)` because the text is its subject; dispatcher tests in `tests/test_lifecycle_gate_dispatch.py` on `CycleStateHookTests`' `checked_route` harness.

A check your sandbox refuses is a pending check through tools/writer_checks.py, never a card failure.

Before rewording any sentence, run `grep -rn` for it under `tests/`; a sentence a test outside this card's Scope pins stays byte-identical. Never edit `CLAUDE.md`, `tests/fixtures/skill-behaviour/context-budget.json` or `tests/test_skill_behaviour.py`: the integration writer re-records the context figures once, at the round's final integration, and the orchestrator updates `CLAUDE.md` at the release step.

#### Scope
- Files: `references/finding_guard.py`, `tools/lifecycle_gate_dispatch.py`, `references/review-lifecycle.md`, `review-cycle/SKILL.md`, `impl-verify/SKILL.md`, `outcome-review/SKILL.md`, `tests/test_finding_guard_2.py`, `tests/test_lifecycle_gate_dispatch.py`
- New files: `references/inline-repair.md`
- Dependencies: none

#### Definition of Done
- [ ] Guard tests show a trailered `landed` row closes for a one-line fix of the named file and for one added test, and is refused and stripped for an eight-line change, for one line of a file the finding does not name, for a second inline commit of the same finding, for a trailer naming another finding, and for a change to a lifecycle artifact or a dependency manifest; an untrailered eight-line `landed` row confirmed by the operator still closes; the same bound holds for an `IV-nn` and an `EFF-nn` ref (A-02). The refusing cases fail against the guide base `667c1719`.
- [ ] Dispatcher tests show `--commit-index --inline-repair <ref>` commits a staged in-bound change with exactly one `Inline-repair: <ref>` trailer, and refuses with HEAD and the index unchanged when the staged set exceeds the bound, when the ref is not open or an active card plans it, when the finding's `Read how` holds no backticked command, and when a selected module fails (a staged change that a selected reader fails is refused: the source's check 1). The P1 form commits after a passing targeted gate, refuses after a failing one, applies no bound and writes no trailer.
- [ ] A test shows the selection, given each commit's touched paths as literals, includes `tests.test_lightweight_contract` for `006ecb19` (`tests/test_launch_outcome_routes.py`, `tools/wave_driver.py`) and for `60cc4913` (`tests/test_delivery_flow_e2e.py`, `tests/test_launch_preconditions.py`), and `tests.test_integrator_brief_rows` for `da5c1cc7` (`tests/test_workflow_codex.py`, `tools/workflow_codex.py`): the reader that later failed on each (the source's check 2).
- [ ] A prose-contract test shows `references/inline-repair.md` states the bound, the three no-commit windows and the G-64 boundary (the source's check 3, read as an instruction).
- [ ] Plain `--commit-index` is unchanged: every existing `CycleStateHookTests` and `GateCommitTests` test passes unchanged, and so does every existing `landed` test of `tests.test_finding_guard_2`, among them `test_the_contract_states_the_landed_closure_and_its_reading`.
- [ ] `python3 tools/skill_payload_budget.py` exits 0 at the round's result commit with `review-cycle/SKILL.md` at most 48,000 B; this card adds at most 450 B to `references/review-lifecycle.md` and `impl-verify/SKILL.md` together (`wc -c` against the base); `references/inline-repair.md` is in no skill's `invocation_files` (`tests/test_skill_behaviour.py`).
- [ ] The corpus sweeps the gate commands declare pass at the round's result commit: `tests.test_falsifiable_card_contract`, `tests.test_finding_guard`, `tests.test_gate_reader_scope_contract`, `tests.test_goal_loop_contract`, `tests.test_lightweight_contract`, `tests.test_report_content_contract`, `tests.test_report_content_contract_2`, `tests.test_review_cycle_change_brief_contract` and `tests.test_runtime_execution_contract` (derived from the live census of `GATE_COMMANDS` modules declaring `corpus-sweep` tests at the guide base).
- [ ] Existing tests pass; the integrated whole-tree run and quality gates pass at the round's result commit.
- [ ] Production effect: `OP-01`'s reading, run from the toolkit repository root at the round's result commit under the published gate's interpreter, prints exactly `line-fix=closed; missing-test=closed; over-bound=refused; foreign-file=refused; second-attempt=refused; operator=closed`, and its `--controls` run prints `control-no-decision=open; control-unresolvable=refused`, as at emission.

#### Edge cases
- A `landed` row whose delivery commit carries no trailer is judged exactly as at the base: resolved, never bounded (the `operator` arm reads `closed`).
- An inline commit with no decision row closes nothing: the finding stays open (`control-no-decision=open`).
- A trailered commit whose test file also removes a line exceeds the bound and is refused.
- A binary or renamed path (a `numstat` cell that is not a number) exceeds the bound and is refused.
- A refusal by the inline form leaves no commit, no trailer and an unchanged index, so the full route starts from the same tree.
- The prose-assertion sweep is selected for a touched test file even though its own test is declared `whole-tree`; not testable beyond the selection test, and why: the selection is the claim, and the sweep's verdict on real bytes is the whole-tree gate's.

#### Test scenarios
- **Unit:** the bound over `numstat` rows `[1 1 pkg/mod.py]` (named) admits, `[8 8 pkg/mod.py]` refuses, `[1 1 pkg/other.py]` refuses as a foreign file, `[3 0 tests/test_mod.py]` alone admits, `[3 1 tests/test_mod.py]` refuses.
- **Integration:** a fixture repository's `finding_guard.py open` lists the finding after a trailered eight-line commit and its `landed` row, and does not list it after a trailered one-line commit and its row; `lifecycle_gate_dispatch.py --commit-index --inline-repair` over a staged one-line fix whose selected module fails exits non-zero with HEAD unchanged.

#### Dependencies
- Blocked by: none
- Blocks: nothing

### IMPL-2: Every Opus 5.5 route outside planning resolves or admits only `high`, and a retained owner stays readable

**Source:** `docs/audits/operator-findings-20261030-1233-inline-repair-and-opus-high.md#OP-02`
**Severity/Priority:** medium
**Workstream:** B — Opus effort routing
**Wave:** 1
**Reasoning tier:** standard
**Gate reader:** `tests/test_runtime_execution_contract.py`
**Test baseline:** `Ran 5811 tests in 2774.5s across 118 modules (0 failed)`, `python3 tools/concurrent_test_run.py`, measured at `dce77556d1d220d3d1902c6d211333820c86f9ae` (the 16.9.0 release gate, run under the host gate lock; log `/Users/botmateusz/.local/share/plumbrule/delivery-evidence/c20-20261030/baseline/release-gate2.log`, SHA-256 `94ef53197bf4c56815e16b2ccbdf3e15dee95461e18905a7018b5a34ada403af`); the guide base `667c1719a47422045763759d7e077bec48920889` differs from it in no file under `tools/`, `references/` or `tests/` (`git diff --stat dce77556 667c1719 -- tools references tests` prints nothing). Modules: `tests.test_terminal_owner` 972.5 s, `tests.test_delivery_flow_e2e` 937.7 s, `tests.test_wave_driver` 771.2 s, `tests.test_round_evidence` 380.1 s, `tests.test_workflow_codex` 276.0 s, `tests.test_runtime_execution_contract` 135.6 s, `tests.test_inner_redispatch` 97.6 s, `tests.test_launch_preconditions` 67.5 s, `tests.test_wave_driver_routes` 45.9 s, `tests.test_implementation_authorship` 44.8 s, `tests.test_protected_runtime_record` 36.1 s, `tests.test_measurement_corrections` 17.7 s, `tests.test_tier_honouring` 16.7 s, `tests.test_delegated_routing` 2.7 s; the seconds figures are retained only to size the run.

#### Context

`references/runtime-execution.md` `## Advisory calibration` lists Opus 5.5 at `max` on the `high` row and at `xhigh` on the `standard` row's promoted arm. Every Claude route reads that one table: `launch_preconditions.advisory_claude_column` and `judgment_pairs_at_or_above` feed `protected_runtime_record._admit_judgment_pair`, which admits an effort by equality (`floor_efforts`) for `launch-verify` and for the `--preflight` step of `launch-verify` and `launch-outcome`; `wave_driver.resolve_launch_pair` resolves a writer; `launch_preconditions.py rung` resolves semantic review, synthesis and the gate owner; `implementation_authorship.resolve_route("signer")` resolves the no-map signer floor; `terminal_owner._resolved_pair` resolves a new terminal owner. So at the base an Opus 5.5 `high` verifier or outcome owner is refused at either judged tier, and 16.9.0's part-3 verifier and closing outcome owner ran at `opus`/`max` (E-13). The two-cell stand-in moves every non-planning field to `high` (E-12) but also makes retained `xhigh`/`max` terminal owners `refused`, because `_launch_floor_pairs` reads today's table for a retained owner; and once the promoted arm is Opus `high`, `delegated_routing.validate_request` would retry a failed `standard`/`promoted` Claude card on the `high` row's first arm, the same Opus `high` pair (`#G-133`). The judgment-floor table stays `standard`/`promoted`, and the Fable 5.1 arm, every Codex rung, the report drafter and `report-kit`'s card-map signer (Sonnet 5.5 `high`) stay unchanged.

Production observation, not a Definition-of-Done bullet: this cycle's own `launch-verify`, `launch-outcome` and `report-kit` records carry no Opus effort other than `high`.

#### Reading at guide time

`docs/audits/operator-findings-20261030-1233-inline-repair-and-opus-high.md#OP-02` — Read how: `python3 -B /Users/botmateusz/.local/share/plumbrule/delivery-evidence/c20-20261030/readings/root1/opus_effort_routes.py references/runtime-execution.md --part roles` — from the toolkit repository root, under the published gate's interpreter. Script SHA-256 `3e3c2384759376e73be21525001e34858f84eade9f6fa62c5df576dee085826c`. Model evidence is the tree's own `tests/claude_model_fixture.write_cache` under a temporary `HOME`, with every effort offered. Each field is read from the tree's own code. **Cardless roles:** `tools/launch_preconditions.py rung` for `semantic review`, `synthesis/integration` and `gates --variant owner`. **Writers:** `tools/wave_driver.py` `resolve_launch_pair`. **Verifier and outcome owner:** every offered Opus effort through `tools/protected_runtime_record.py` `_admit_judgment_pair`, with the judgment context `launch-verify` builds (`judgment_tier_fields` over one card at judged tier `standard`, then `high`). **Signer:** `tools/implementation_authorship.py` `resolve_route("signer")` with no card map and with one. **Terminal owner:** `tools/terminal_owner.py` `_resolved_pair` and `_launched_pair_allowed`, for a `promoted` and a `default` package profile. The reading is exact and structural. Stand-in: `controls/standin-table-only.diff` (the two Opus cells set to `high`) applied in a disposable clone → every field at its after-value except `terminal retained opus (promoted): high=allowed xhigh=refused max=refused; terminal retained opus (default): high=allowed xhigh=refused max=refused`

Value at emission: At `dd20807c`: `other cardless: semantic-review=opus:xhigh synthesis=opus:xhigh gates-owner=opus:xhigh; writer: high-default=opus:max standard-promoted=opus:xhigh standard-default=sonnet:high; verifier/outcome admit (opus): judged-standard=[xhigh,max] judged-high=[max]; signer: floor=opus:xhigh card-map=sonnet:high; terminal new launch: promoted=opus:xhigh default=opus:max; terminal retained opus (promoted): high=refused xhigh=allowed max=allowed; terminal retained opus (default): high=refused xhigh=refused max=allowed`; after this finding: `other cardless: semantic-review=opus:high synthesis=opus:high gates-owner=opus:high; writer: high-default=opus:high standard-promoted=opus:high standard-default=sonnet:high; verifier/outcome admit (opus): judged-standard=[high] judged-high=[high]; signer: floor=opus:high card-map=sonnet:high; terminal new launch: promoted=opus:high default=opus:high; terminal retained opus (promoted): high=allowed xhigh=allowed max=allowed; terminal retained opus (default): high=allowed xhigh=refused max=allowed`

Recorded at emission by the root's drafter at `dd20807c5b15d361e691dfd11f933c84ac006ba0` in `/Users/botmateusz/.local/share/plumbrule/delivery-evidence/c20-20261030/readings/root1/out/op0x-roles-at-dd20807c.txt` (SHA-256 `8abe571699e29830c66818b2eae36d16138caa782c717958934676f7b583adf4`), and the table-only stand-in's output in `out/op0x-roles-standin-table-only.txt` (`6f320d1bc5ac8edc8da4ac1c65cf46abd77d7a8588b73e3944cdedf1dce5a24a`), both pinned in `/Users/botmateusz/.local/share/plumbrule/delivery-evidence/c20-20261030/readings/root1/SHA256SUMS`, which reads every file `OK` at planning. The bytes the reading measures are unchanged at the guide base (`git diff --stat dd20807c 667c1719 -- tools references tests` prints nothing; only `docs/audits/` and `docs/specs/` changed), so the emission value is the guide-time value and the reading was not re-run.

#### What to do

1. In `references/runtime-execution.md` `## Advisory calibration`, set the `high` row's Opus arm and the `standard` row's promoted arm to Opus 5.5 at `high`: the two cells `/Users/botmateusz/.local/share/plumbrule/delivery-evidence/c20-20261030/readings/root1/controls/standin-table-only.diff` changes. Rewrite the Claude half of the ordered-arrows bullet ("Both `standard` arrows are ordered…") so the promoted rung's sole retry is the `high` row's within-row alternative, Fable 5.1 `xhigh`/`high`, and the row-alternative sentence ("At `high`, that buys `Fable 5.1 xhigh/high` over `Opus 5.5 max`") names Opus 5.5 `high`. In Step 2's failure-ladder bullet, say that a next rung resolving the very pair that failed passes to its within-row alternative. Leave `## Independent judgment routing`'s floor table, the Fable 5.1 arm, every GPT-6 cell, the `economy` row and the report drafter's note byte-unchanged.
2. In `tools/delegated_routing.py` `validate_request`, make a `standard`/`promoted` Claude retry skip a next-tier arm whose pair equals the failed launch's pair, so a failed Opus 5.5 `high` retries only on Fable 5.1 (`#G-133`). The `high` branch already excludes the failed pair; `codex_retry` already admits only a differing pair and stays unchanged.
3. In `tools/terminal_owner.py`, keep `_resolved_pair` (a new launch) on today's table. Make the retained read, `_launch_floor_pairs` as `_launched_pair_allowed` uses it, admit at the owner's floor the union of today's pairs and the pairs the contract committed at the guide base `667c1719a47422045763759d7e077bec48920889` listed. Read that contract from the toolkit's own history (`git show <commit>:references/runtime-execution.md`), as `tools/implementation_authorship.py` `_identity_contract` reads a recorded contract, and pass it through the same `judgment_pairs_at_or_above`; an unreadable history refuses the retained owner by name, never admits it. Update the docstrings that say the retained floor is read from today's table.
4. In `tools/wave_driver.py`, change `_operator_pair`'s docstring example `claude-opus-5-5:max`, the census's one `tools/` line, to a combination the new column lists. Nothing else there changes: `launch-verify` and `launch-outcome` already require an explicit `--effort` and admit through `_admit_judgment_pair`, which reads the table.
5. Follow the census `/Users/botmateusz/.local/share/plumbrule/delivery-evidence/c20-20261030/readings/root1/out/opus-max-xhigh-pins.txt` (169 lines in 19 files at `dd20807c`, byte-identical at the base). Change a line only when its test fails under the new table or pins the table's own text (an advisory cell, the ladder bullet, a resolved writer, rung, signer floor, terminal or admission pair); a line that passes a pair as plain fixture data keeps its bytes. Two census files hold no route and are outside this card: the one line of the report-content reader module is a `resolves_a_tier` grammar case, and the claude-models module's lines are returned-model evidence, which reads no table. The committed historical fixtures under `tests/fixtures/asystent-round14/` keep their bytes (historical evidence is never rewritten). `tests/test_delivery_flow_e2e.py` passes `--model opus --effort max` to `launch-verify` and `launch-outcome` (E-14): move both to `--effort high`. `tests/test_wave_driver_routes.py`'s `launch_verify` helper defaults to `effort="max"` and its floor test expects `high` refused naming `claude-opus-5-5/max`: invert it, so `high` passes `preflight` and `max` is refused.
6. Add the tests below beside the ones they mirror: admission in `tests/test_protected_runtime_record.py`, the retained read in `tests/test_terminal_owner.py`, the retry in `tests/test_delegated_routing.py`.

A check your sandbox refuses is a pending check through tools/writer_checks.py, never a card failure.

Before rewording any sentence, run `grep -rn` for it under `tests/`; a sentence a test outside this card's Scope pins stays byte-identical. Never edit `CLAUDE.md`, `tests/fixtures/skill-behaviour/context-budget.json` or `tests/test_skill_behaviour.py`: the integration writer re-records the context figures once, at the round's final integration, and the orchestrator updates `CLAUDE.md` at the release step.

#### Scope
- Files: `references/runtime-execution.md`, `tools/delegated_routing.py`, `tools/terminal_owner.py`, `tools/wave_driver.py`, `tests/test_protected_runtime_record.py`, `tests/test_launch_preconditions.py`, `tests/test_wave_driver.py`, `tests/test_terminal_owner.py`, `tests/test_delegated_routing.py`, `tests/test_inner_redispatch.py`, `tests/test_runtime_execution_contract.py`, `tests/test_round_evidence.py`, `tests/test_workflow_codex.py`, `tests/test_implementation_authorship.py`, `tests/test_wave_driver_routes.py`, `tests/test_tier_honouring.py`, `tests/test_measurement_corrections.py`, `tests/test_delivery_flow_e2e.py`
- New files: none
- Dependencies: none
- Named by the source's Area cell and changed by no step: `tools/protected_runtime_record.py` (`_admit_judgment_pair` and `floor_efforts` admit by equality against the pairs the table lists, so the cells move them) and `tools/implementation_authorship.py` (`resolve_route("signer")` resolves the table's synthesis rung).

#### Definition of Done
- [ ] A test shows `_admit_judgment_pair`, with the judgment context `launch-verify` builds, admits Opus 5.5 `high` and refuses `xhigh` and `max` at judged `standard` and at judged `high`, and admits Fable 5.1 `xhigh` and `high` at judged `high`; the `high`-admitted case fails against the guide base `667c1719`.
- [ ] A test shows `terminal_owner._launched_pair_allowed` allows a retained Opus 5.5 `high`, `xhigh` and `max` owner at the `promoted` profile, allows `high` and `max` and refuses `xhigh` at the `default` profile, and `_resolved_pair` resolves Opus 5.5 `high` for both profiles; the retained-`high` case fails against the guide base.
- [ ] A test shows a `standard`/`promoted` Claude retry whose failed record is Opus 5.5 `high` is admitted only at Fable 5.1 `xhigh` or `high` and refused at Opus 5.5 `high`, and a `high`/`default` retry still refuses the failed pair; it fails against the guide base.
- [ ] `tests.test_wave_driver_routes`' `launch-verify` floor test passes `preflight` at `--effort high` and refuses `--effort max` naming the floor, and `tests.test_delivery_flow_e2e` passes with `--effort high` at its `launch-verify` and `launch-outcome` steps; both fail against the guide base.
- [ ] No byte under `tests/fixtures/asystent-round14/` changes; `git diff 667c1719 -- references/runtime-execution.md` changes no GPT-6 cell, no `economy` row and no line of `## Independent judgment routing`; IMPL-2 and IMPL-3 together add at most 450 B to `references/runtime-execution.md` (86,315 B at the base, `wc -c`).
- [ ] The corpus sweeps the gate commands declare pass at the round's result commit: `tests.test_falsifiable_card_contract`, `tests.test_finding_guard`, `tests.test_gate_reader_scope_contract`, `tests.test_goal_loop_contract`, `tests.test_lightweight_contract`, `tests.test_report_content_contract`, `tests.test_report_content_contract_2`, `tests.test_review_cycle_change_brief_contract` and `tests.test_runtime_execution_contract` (derived from the live census of `GATE_COMMANDS` modules declaring `corpus-sweep` tests at the guide base).
- [ ] Existing tests pass; the integrated whole-tree run and quality gates pass at the round's result commit.
- [ ] Production effect: `OP-02`'s reading, run from the toolkit repository root at the round's result commit under the published gate's interpreter, prints exactly `other cardless: semantic-review=opus:high synthesis=opus:high gates-owner=opus:high; writer: high-default=opus:high standard-promoted=opus:high standard-default=sonnet:high; verifier/outcome admit (opus): judged-standard=[high] judged-high=[high]; signer: floor=opus:high card-map=sonnet:high; terminal new launch: promoted=opus:high default=opus:high; terminal retained opus (promoted): high=allowed xhigh=allowed max=allowed; terminal retained opus (default): high=allowed xhigh=refused max=allowed`.

#### Edge cases
- A Fable 5.1 verifier at `xhigh` or `high` is admitted at judged `high` exactly as at the base.
- A Codex protected pair resolves and admits exactly as at the base: no GPT-6 cell moves.
- `report-kit`'s single-author signer with a card map still resolves Sonnet 5.5 `high` (`card-map=sonnet:high`).
- A retained owner whose history read fails is refused by name, not admitted on today's table alone.
- A `standard`/`default` Claude retry (Sonnet 5.5 `high`) still advances to the promoted arm, Opus 5.5 `high`, a different pair.

#### Test scenarios
- **Unit:** `judgment_pairs_at_or_above("claude-code", ("standard", "promoted"), <new contract>)` lists Opus 5.5 only at `high`; the same call over the base contract lists `xhigh` and `max`, and the retained read's union of the two admits all three at `promoted`.
- **Integration:** `wave_driver.py launch-verify --model opus --effort high` over the `tests/test_wave_driver_routes.py` fixture passes `preflight`; `--effort max` stops at `preflight` with a refusal naming the floor.

#### Dependencies
- Blocked by: none
- Blocks: IMPL-3

### IMPL-3: Both planning variants resolve Opus 5.5 at `max`, and no other route gains it

**Source:** `docs/audits/operator-findings-20261030-1233-inline-repair-and-opus-high.md#OP-03`
**Severity/Priority:** medium
**Workstream:** B — Opus effort routing
**Wave:** 1
**Reasoning tier:** standard
**Gate reader:** `tests/test_runtime_execution_contract.py`
**Test baseline:** `Ran 5811 tests in 2774.5s across 118 modules (0 failed)`, `python3 tools/concurrent_test_run.py`, measured at `dce77556d1d220d3d1902c6d211333820c86f9ae` (the 16.9.0 release gate, run under the host gate lock; log `/Users/botmateusz/.local/share/plumbrule/delivery-evidence/c20-20261030/baseline/release-gate2.log`, SHA-256 `94ef53197bf4c56815e16b2ccbdf3e15dee95461e18905a7018b5a34ada403af`); the guide base `667c1719a47422045763759d7e077bec48920889` differs from it in no file under `tools/`, `references/` or `tests/` (`git diff --stat dce77556 667c1719 -- tools references tests` prints nothing). Modules: `tests.test_launch_preconditions` 67.5 s, `tests.test_runtime_execution_contract` 135.6 s; the seconds figures are retained only to size the run.

#### Context

`planning` is the runtime action only `/operator-brief` and `/impl-guide` declare (E-15). `references/judgment-routing.md` gives both planning owners `launch_preconditions.py rung --task-class planning --variant default`, and `--variant high` for redesign. At the base the default variant resolves the `standard`/`promoted` rung, Opus 5.5 at `xhigh`, and only the redesign variant resolves `max`; once IMPL-2 sets both Opus cells to `high`, both variants resolve `high` (`planning: default=opus:high high=opus:high`, E-12). The operator keeps `max` for exactly these two owners (C-01, `#G-135`). `tools/implementation_authorship.py` `_drafter_arm` already reads a role-only effort note from one row of the column (`report drafter effort` on the `economy` row) that no other reader sees; the planning effort takes the same shape.

Production observation, not a Definition-of-Done bullet: this cycle's next planning dispatch carries `max`.

#### Reading at guide time

`docs/audits/operator-findings-20261030-1233-inline-repair-and-opus-high.md#OP-03` — Read how: `python3 -B /Users/botmateusz/.local/share/plumbrule/delivery-evidence/c20-20261030/readings/root1/opus_effort_routes.py references/runtime-execution.md --part planning` — from the toolkit repository root, under the published gate's interpreter. Same script and fixture evidence as OP-02. It runs the measured tree's `tools/launch_preconditions.py rung --task-class planning --runtime claude-code --selectors model,effort` with `--variant default`, then `--variant high`, and reads the `arguments` field of each JSON line. The reading is exact and structural. Stand-in: `controls/standin-table-only.diff` → `planning: default=opus:high high=opus:high`

Value at emission: At `dd20807c`: `planning: default=opus:xhigh high=opus:max`; after this finding: `planning: default=opus:max high=opus:max`

Recorded at emission by the root's drafter at `dd20807c5b15d361e691dfd11f933c84ac006ba0` in `/Users/botmateusz/.local/share/plumbrule/delivery-evidence/c20-20261030/readings/root1/out/op0x-planning-at-dd20807c.txt` (SHA-256 `d41460ecafa1b916ce3ca8b64bc4f6e1f3cbff7583d7e0391f277d8786fd3532`), and the table-only stand-in's output in `out/op0x-planning-standin-table-only.txt` (`052eb4f80a4fdcd8bd033637d2270b9dc1a1ceb41292e41a57ae3d027b2f237f`), both pinned in `/Users/botmateusz/.local/share/plumbrule/delivery-evidence/c20-20261030/readings/root1/SHA256SUMS`, which reads every file `OK` at planning. The bytes the reading measures are unchanged at the guide base (`git diff --stat dd20807c 667c1719 -- tools references tests` prints nothing; only `docs/audits/` and `docs/specs/` changed), so the emission value is the guide-time value and the reading was not re-run.

#### What to do

1. In `references/runtime-execution.md` `## Advisory calibration`, write the planning effort the way the report drafter's effort is written: a note inside the `high` row's Opus 5.5 arm parentheses, after its `at `high``, naming `planning effort `max``, and one `**Planning effort reason:**` line under the table beside `**Report drafter reason:**`, quoting the operator ("niech pozostanie max tylko dla tych dwóch przypadków", `#G-135`). Because the note follows the arm's `at `high``, `advisory_claude_column` keeps reading that arm's efforts as `high` and no other reader sees `max`.
2. In `tools/launch_preconditions.py` `resolve_cardless_rung`, when `task_class` is `planning` on the Claude route and neither `--operator-pair` nor `--alternative` is given, resolve the chosen variant's Opus 5.5 arm at the planning effort the note names, for `--variant default` and `--variant high` alike, through the same `claude_models.resolve` evidence path. Read the note the way `_drafter_arm` reads its own (one expression over the row, exactly one match required). A contract with no readable planning effort refuses the planning rung by name rather than resolving the arm's own `high`. No other task class and no Codex rung reads the note.
3. `references/judgment-routing.md` stays byte-unchanged: its planning command is the one that now resolves `max`.
4. Add the tests below to `tests/test_launch_preconditions.py`, and update any `tests/test_runtime_execution_contract.py` assertion that pins the `high` row's cell text.

A check your sandbox refuses is a pending check through tools/writer_checks.py, never a card failure.

Before rewording any sentence, run `grep -rn` for it under `tests/`; a sentence a test outside this card's Scope pins stays byte-identical. Never edit `CLAUDE.md`, `tests/fixtures/skill-behaviour/context-budget.json` or `tests/test_skill_behaviour.py`: the integration writer re-records the context figures once, at the round's final integration, and the orchestrator updates `CLAUDE.md` at the release step.

#### Scope
- Files: `references/runtime-execution.md`, `tools/launch_preconditions.py`, `tests/test_launch_preconditions.py`, `tests/test_runtime_execution_contract.py`
- New files: none
- Dependencies: none
- Named by the source's Area cell and changed by no step: `references/judgment-routing.md` (its `rung --task-class planning` command stays the planners' command and now resolves `max`)

#### Definition of Done
- [ ] A test shows `rung --task-class planning --runtime claude-code --selectors model,effort` resolves `claude-opus-5-5` at `max` with `--variant default` and with `--variant high`, while `rung --task-class 'semantic review'` resolves `claude-opus-5-5` at `high` under the same contract; the `--variant default` case fails against the guide base `667c1719`.
- [ ] A test shows the same contract with the planning note deleted refuses the planning rung with an error naming the planning effort, rather than resolving `high`.
- [ ] A test shows a Codex planning rung resolves exactly as at the base.
- [ ] `OP-02`'s reading still prints its after-value at the round's result commit (no other route gains `max`).
- [ ] The corpus sweeps the gate commands declare pass at the round's result commit: `tests.test_falsifiable_card_contract`, `tests.test_finding_guard`, `tests.test_gate_reader_scope_contract`, `tests.test_goal_loop_contract`, `tests.test_lightweight_contract`, `tests.test_report_content_contract`, `tests.test_report_content_contract_2`, `tests.test_review_cycle_change_brief_contract` and `tests.test_runtime_execution_contract` (derived from the live census of `GATE_COMMANDS` modules declaring `corpus-sweep` tests at the guide base).
- [ ] Existing tests pass; the integrated whole-tree run and quality gates pass at the round's result commit.
- [ ] Production effect: `OP-03`'s reading, run from the toolkit repository root at the round's result commit under the published gate's interpreter, prints exactly `planning: default=opus:max high=opus:max`.

#### Edge cases
- `--operator-pair` and `--alternative` on the planning class read no note and behave exactly as at the base.
- A model evidence file that does not offer `max` for Opus 5.5 refuses the planning rung through `claude_models`' own refusal, never degrading to `high`.
- The `high` row's arm still lists `high` as its only effort for `resolve_launch_pair`, `judgment_pairs_at_or_above` and `_calibrated_rungs`.

#### Test scenarios
- **Unit:** `resolve_cardless_rung(<new contract>, task_class="planning", runtime="claude-code", selectors="model,effort", variant="default")["arguments"]` is `{"model": "claude-opus-5-5", "effort": "max"}`, and with the note removed from the contract the call raises a `ValueError` whose text names the planning effort.
- **Integration:** `python3 tools/launch_preconditions.py rung --task-class planning --variant high --runtime claude-code --selectors model,effort --catalogue <fixture>` prints a `cardless-rung-v1` line whose `arguments.effort` is `max`.

#### Dependencies
- Blocked by: IMPL-2
- Blocks: nothing

### IMPL-4: A `php -r` reading that calls `preg_*` is a proxy reading that must declare itself

**Source:** `docs/audits/pragmatic-review-report-v33.md#CR-01`
**Severity/Priority:** ⚠️ med.
**Workstream:** C — Proxy reader
**Wave:** 1
**Reasoning tier:** standard
**Gate reader:** `tests/test_falsifiable_card_contract.py`
**Test baseline:** `Ran 5811 tests in 2774.5s across 118 modules (0 failed)`, `python3 tools/concurrent_test_run.py`, measured at `dce77556d1d220d3d1902c6d211333820c86f9ae` (the 16.9.0 release gate, run under the host gate lock; log `/Users/botmateusz/.local/share/plumbrule/delivery-evidence/c20-20261030/baseline/release-gate2.log`, SHA-256 `94ef53197bf4c56815e16b2ccbdf3e15dee95461e18905a7018b5a34ada403af`); the guide base `667c1719a47422045763759d7e077bec48920889` differs from it in no file under `tools/`, `references/` or `tests/` (`git diff --stat dce77556 667c1719 -- tools references tests` prints nothing). Modules: `tests.test_falsifiable_card_contract` 30.1 s; the seconds figures are retained only to size the run.

#### Context

`read_how_command` in `tests/test_falsifiable_card_contract.py` recognises 20 command heads in `READ_HOW_COMMAND_HEADS` and treats every other leading word as a manual reading. `php` is not among them, so a `php -r` regular-expression reading skips both the syntax check and `proxy_reading_reasons`. Three distinct undeclared `preg_*` proxies passed Litoralul's staged gate, two came back as the class-C `EFF-01`, and that cost an EFF, an operator decision and the accounting step v33 `CR-02` then refused (v33 `CR-01`). The six structural `php` rows (autoload, reflection, `token_get_all`) are no proxies, so adding `php` to `PROXY_COMMAND_HEADS` would refuse them; the reader treats `git -S/-G` with one token rule instead, and `php -r` takes the same shape. The rule stays prospective: the reader runs only on a staged source report, so no committed row is swept.

#### Reading at guide time

`docs/audits/pragmatic-review-report-v33.md#CR-01` — Read how: `python3 -c "import sys;sys.path.insert(0,'.');from tests.test_falsifiable_card_contract import proxy_reading_defects as d;b=chr(124);t=chr(96);print(d(chr(10).join([b+' Finding '+b+' Read how '+b,b+' --- '+b+' --- '+b,b+' x.md#OP-01 '+b+' '+t+sys.argv[1]+t+' '+b])))" "php -r 'echo preg_match_all(\"/^interface /m\", file_get_contents(\"a.php\"));'"` — run from the repository root. It prints the list `proxy_reading_defects` returns for a one-row effects table whose `Read how` is the quoted `php -r` command, the shape of Litoralul's OP-01. It is an exact structural reading of the reader itself. Positive control: the same command in a checkout of `dd20807c` carrying `R33/cr01-php-preg-proxy.diff` → prints a one-element list naming x.md#OP-01 with the reason php -r calls preg_*

Value at emission: At `dd20807c`: `[]`, exit 0, because the row is classified as a manual reading (`R33/out/cr01-readhow-at-dd20807c.txt`). After this finding: prints a one-element list naming x.md#OP-01 with the reason php -r calls preg_*, a regular-expression match (`R33/out/cr01-readhow-fixed.txt`)

Recorded at emission by v33's reviewer at `dd20807c5b15d361e691dfd11f933c84ac006ba0` in `/Users/botmateusz/.local/share/plumbrule/delivery-evidence/c20-20261030/v33/out/cr01-readhow-at-dd20807c.txt` and, with the prototype applied, `/Users/botmateusz/.local/share/plumbrule/delivery-evidence/c20-20261030/v33/out/cr01-readhow-fixed.txt`, both pinned in `/Users/botmateusz/.local/share/plumbrule/delivery-evidence/c20-20261030/v33/SHA256SUMS`, which reads every file `OK` at planning. The reader's bytes are unchanged at the guide base (`git diff --stat dd20807c 667c1719 -- tests` prints nothing), so the emission value is the guide-time value and the reading was not re-run.

#### What to do

1. Add `php` to `READ_HOW_COMMAND_HEADS` in `tests/test_falsifiable_card_contract.py`, so a `php` reading gets the shlex syntax check every committed `php` row passes.
2. In `proxy_reading_reasons`, read a `php` argv whose `-r` payload calls a `preg_*` function (`(?i)\bpreg_\w+\s*\(`) as a regular-expression proxy, beside the `git -S/-G` token rule. Leave `PROXY_COMMAND_HEADS` unchanged, and add no other interpreter one-liner: v33 dropped `node -e`, `ruby -e` and `perl -e` for want of a measured escape.
3. Add `test_a_php_one_liner_calling_preg_is_a_proxy_reading` to `ProxyReadingDeclaresItselfTests`, declared `@gate_scope(WHOLE_TREE_SCOPE)` like its siblings: the consumer shape is named, the same row with a declared proxy passes, and a `token_get_all` reading is spared.
4. Follow the pattern in `/Users/botmateusz/.local/share/plumbrule/delivery-evidence/c20-20261030/v33/cr01-php-preg-proxy.diff` (+7 in the reader, +14 in the test).

A check your sandbox refuses is a pending check through tools/writer_checks.py, never a card failure.

Before rewording any sentence, run `grep -rn` for it under `tests/`; a sentence a test outside this card's Scope pins stays byte-identical. Never edit `CLAUDE.md`, `tests/fixtures/skill-behaviour/context-budget.json` or `tests/test_skill_behaviour.py`: the integration writer re-records the context figures once, at the round's final integration, and the orchestrator updates `CLAUDE.md` at the release step.

#### Scope
- Files: `tests/test_falsifiable_card_contract.py`
- New files: none
- Dependencies: none

#### Definition of Done
- [ ] `ProxyReadingDeclaresItselfTests.test_a_php_one_liner_calling_preg_is_a_proxy_reading` exists and passes, and fails against the guide base's reader (`ValueError: not enough values to unpack (expected 1, got 0)`, v33's `cr01-test-unfixed.txt`).
- [ ] Every existing `tests.test_falsifiable_card_contract` test passes unchanged at the round's result commit.
- [ ] The corpus sweeps the gate commands declare pass at the round's result commit: `tests.test_falsifiable_card_contract`, `tests.test_finding_guard`, `tests.test_gate_reader_scope_contract`, `tests.test_goal_loop_contract`, `tests.test_lightweight_contract`, `tests.test_report_content_contract`, `tests.test_report_content_contract_2`, `tests.test_review_cycle_change_brief_contract` and `tests.test_runtime_execution_contract` (derived from the live census of `GATE_COMMANDS` modules declaring `corpus-sweep` tests at the guide base).
- [ ] Existing tests pass; the integrated whole-tree run and quality gates pass at the round's result commit.
- [ ] Production effect: v33 `CR-01`'s reading, run from the toolkit repository root at the round's result commit, prints a one-element list naming `x.md#OP-01` whose reason names `php -r` calling `preg_*`, a regular-expression match, as `/Users/botmateusz/.local/share/plumbrule/delivery-evidence/c20-20261030/v33/out/cr01-readhow-fixed.txt` records it.

#### Edge cases
- A `php -r` payload calling `token_get_all` or reflection yields no proxy reason.
- A `php -r` row that declares its proxy (`proxy: …; negative control: … → …`) yields no defect.
- A `php` argv whose last token is `-r`, with no payload, yields no reason and raises nothing.
- A `php -f script.php` reading yields no proxy reason.

#### Test scenarios
- **Unit:** `proxy_reading_defects` over a one-row effects table whose `Read how` is `` `php -r 'echo preg_match_all("/^interface /m", file_get_contents("src/A.php"));'` `` returns one defect naming `preg_`; the same row plus the declared suffix returns `[]`; the `token_get_all` row returns `[]`.
- **Integration:** not applicable beyond v33 `CR-01`'s reading, which runs the module's own `proxy_reading_defects` on the consumer's shape.

#### Dependencies
- Blocked by: none
- Blocks: nothing

### IMPL-5: An accounting proof citing the cycle ledger survives the observation that admitted it

**Source:** `docs/audits/pragmatic-review-report-v33.md#CR-02`
**Severity/Priority:** ⚠️ med.
**Workstream:** D — Ledger-bound accounting
**Wave:** 1
**Reasoning tier:** standard
**Test baseline:** `Ran 5811 tests in 2774.5s across 118 modules (0 failed)`, `python3 tools/concurrent_test_run.py`, measured at `dce77556d1d220d3d1902c6d211333820c86f9ae` (the 16.9.0 release gate, run under the host gate lock; log `/Users/botmateusz/.local/share/plumbrule/delivery-evidence/c20-20261030/baseline/release-gate2.log`, SHA-256 `94ef53197bf4c56815e16b2ccbdf3e15dee95461e18905a7018b5a34ada403af`); the guide base `667c1719a47422045763759d7e077bec48920889` differs from it in no file under `tools/`, `references/` or `tests/` (`git diff --stat dce77556 667c1719 -- tools references tests` prints nothing). Modules: `tests.test_round_close_effect_branch` 336.7 s, `tests.test_round_close_outcome_resume` 183.0 s; the seconds figures are retained only to size the run.

#### Context

`_outcome_accounting` in `tools/round_close.py` compares each provenance proof's `sha256` with the cited file's blob at HEAD (`_committed_text`). When the cited file is the cycle ledger, the observation that accepts the accounting appends to that same ledger, so `resume` refuses the same JSON at its next run with `round close blocked: resume/outcome: accounting provenance digest differs`; Litoralul had to re-hash its proof after each O(n) commit, against `references/continuous-mode.md` ("A later attempt does not rewrite an earlier EFF's accounting"). The ledger is append-only and its rows are first-write immutable (`_historical_outcome_snapshots`), so a digest a committed ledger version holds is still a fact about the cycle; every other cited path keeps the HEAD comparison, which `test_emitted_ref_provenance_cannot_be_repriced_or_rehashed` guards (v33 `CR-02`).

#### Reading at guide time

`docs/audits/pragmatic-review-report-v33.md#CR-02` — Read how: `python3 -m unittest tests.test_round_close_effect_branch.EffectBranchResumeTests.test_accounting_citing_the_ledger_survives_the_observation_it_admits` — run from the repository root. The observable is unittest's own result line and exit status, an exact structural reading. The test drives the real `observe` with a ledger-citing proof, commits the observation, runs `resume` with the same accounting, then checks that a digest no committed ledger version holds still refuses.

Value at emission: At `dd20807c`: exit 1, `FAILED (errors=1)`, because the test is absent (`R33/out/cr02-readhow-at-dd20807c.txt`). With only the diff's `tests/` half on `dd20807c`: exit 1, `FAILED (failures=1)`, `(1, 'round close blocked: resume/outcome: accounting provenance digest differs\n') != (0, '')` at the resume step (`R33/out/cr02-test-unfixed.txt`). After this finding: `OK` (`R33/out/cr02-test-fixed.txt`)

Recorded at emission by v33's reviewer at `dd20807c5b15d361e691dfd11f933c84ac006ba0` in `/Users/botmateusz/.local/share/plumbrule/delivery-evidence/c20-20261030/v33/out/cr02-readhow-at-dd20807c.txt`, `/Users/botmateusz/.local/share/plumbrule/delivery-evidence/c20-20261030/v33/out/cr02-test-unfixed.txt` and `/Users/botmateusz/.local/share/plumbrule/delivery-evidence/c20-20261030/v33/out/cr02-test-fixed.txt`, all pinned in `/Users/botmateusz/.local/share/plumbrule/delivery-evidence/c20-20261030/v33/SHA256SUMS`, which reads every file `OK` at planning. The measured bytes are unchanged at the guide base (`git diff --stat dd20807c 667c1719 -- tools tests` prints nothing), so the emission value is the guide-time value and the reading was not re-run.

#### What to do

1. In `tools/round_close.py`, thread the ledger path `resume_machine` already holds into `_ClosingOutcomeReplay` and on into `_outcome_accounting`. When a provenance proof names that ledger and its digest differs from HEAD's blob, accept it only when a committed version of the ledger on `_history(root, HEAD, ledger)` hashes to that digest; every other cited path keeps the HEAD comparison unchanged.
2. Add `test_accounting_citing_the_ledger_survives_the_observation_it_admits` to `EffectBranchResumeTests` in `tests/test_round_close_effect_branch.py`: the real `observe` with a ledger-citing proof exits 0, the observation is committed, `resume` with the same accounting exits 0, and a digest no committed ledger version holds still refuses.
3. Follow the pattern in `/Users/botmateusz/.local/share/plumbrule/delivery-evidence/c20-20261030/v33/cr02-ledger-provenance.diff` (+39/−5 in `tools/round_close.py`, mostly the threaded argument, and the test); `/Users/botmateusz/.local/share/plumbrule/delivery-evidence/c20-20261030/v33/scripts/repro_ledger_provenance.py` reproduces the refusal self-contained.

A check your sandbox refuses is a pending check through tools/writer_checks.py, never a card failure.

Before rewording any sentence, run `grep -rn` for it under `tests/`; a sentence a test outside this card's Scope pins stays byte-identical. Never edit `CLAUDE.md`, `tests/fixtures/skill-behaviour/context-budget.json` or `tests/test_skill_behaviour.py`: the integration writer re-records the context figures once, at the round's final integration, and the orchestrator updates `CLAUDE.md` at the release step.

#### Scope
- Files: `tools/round_close.py`, `tests/test_round_close_effect_branch.py`
- New files: none
- Dependencies: none

#### Definition of Done
- [ ] `EffectBranchResumeTests.test_accounting_citing_the_ledger_survives_the_observation_it_admits` exists and passes, and with only its `tests/` half applied to the guide base it fails at the resume step with `(1, 'round close blocked: resume/outcome: accounting provenance digest differs\n') != (0, '')`.
- [ ] `test_emitted_ref_provenance_cannot_be_repriced_or_rehashed` and every other `tests.test_round_close_effect_branch` and `tests.test_round_close_outcome_resume` test pass unchanged at the round's result commit.
- [ ] The corpus sweeps the gate commands declare pass at the round's result commit: `tests.test_falsifiable_card_contract`, `tests.test_finding_guard`, `tests.test_gate_reader_scope_contract`, `tests.test_goal_loop_contract`, `tests.test_lightweight_contract`, `tests.test_report_content_contract`, `tests.test_report_content_contract_2`, `tests.test_review_cycle_change_brief_contract` and `tests.test_runtime_execution_contract` (derived from the live census of `GATE_COMMANDS` modules declaring `corpus-sweep` tests at the guide base).
- [ ] Existing tests pass; the integrated whole-tree run and quality gates pass at the round's result commit.
- [ ] Production effect: v33 `CR-02`'s reading, run from the toolkit repository root at the round's result commit, exits 0 with `OK`.

#### Edge cases
- A proof citing an evidence file edited after its digest was taken is still refused, because only the replayed ledger gets the history comparison.
- A ledger digest no committed version holds is refused with the same `accounting provenance digest differs` message.
- A proof citing the ledger whose digest equals HEAD's blob is accepted without a history read, as at the base.

#### Test scenarios
- **Unit:** `_outcome_accounting` given the ledger path and a proof naming that ledger at its previous committed digest accepts it; given another path at a stale digest it raises `RoundCloseError`.
- **Integration:** `round_close.py observe` then commit then `resume` over the `tests/test_round_close_effect_branch.py` fixture with a ledger-citing accounting exits 0 both times.

#### Dependencies
- Blocked by: none
- Blocks: nothing

## New Patterns This Guide Introduces

| Pattern | Created by | Location | Used by |
|---------|-----------|----------|---------|
| Inline repair: one bound read by the guard's `landed` reader and by the index-commit route's inline form, closed by a `landed` row carrying the `Inline-repair:` trailer | IMPL-1 | `references/inline-repair.md`, `references/finding_guard.py`, `tools/lifecycle_gate_dispatch.py` | IMPL-1; every later cycle's orchestrator |
| Targeted gate over staged paths (touched test modules, their reverse importers, the prose sweep for touched tests, narrowed corpus sweeps) | IMPL-1 | `tools/lifecycle_gate_dispatch.py` | IMPL-1's inline form and its P1 form |
| A role-only effort note in the advisory column, read by one rung | IMPL-3 (after the report drafter's note) | `references/runtime-execution.md`, `tools/launch_preconditions.py` | the `planning` task class |

**Note:** Cards that CREATE patterns must be implemented BEFORE cards that USE them. The execution plan below reflects this: each pattern's only user in this round is its own card.

## Execution plan

**Internal redispatch limit:** 1

Resolve runtime and workspace mode per `references/runtime-execution.md`. Compose by ownership and dependencies first, and split by tier/profile only when the launch call requires it. All waves remain inside this guide's initial `/start-impl` attempt and do not consume `delivery_round`. That attempt's fresh verify completes one round; a dirty exact repair starts the next one. Each agent owns its listed files, and no agent line carries a tier range.

This one wave mixes a native and three delegated agents, explicitly. Agent 1 is `high` and runs natively on Claude through the Workflow tool at the pair the guide base's table resolves for `high`/`default`, Opus 5.5 `max`, because IMPL-2's table reaches the tree only at this wave's close (`## Open at planning`). Agents 2, 3 and 4 are `standard` and run through the Claude Workflow delegated pipeline on Codex Luna (the newest release the live catalogue offers) at `max` under `docs/audits/operator-decisions-20261030-1215-c20-cycle-delegation.md#X-07`. `wave_driver.py prepare` refuses a delegated launch that also carries a native writer (`WAVE_DRIVER_MIXED_WAVE`), so the wave is prepared as two sibling runs from one cut, the native run with `--cards IMPL-1` and the delegated run with `--cards IMPL-2,IMPL-3,IMPL-4,IMPL-5`, and closed together by one `close-round --final` with `--with-run`. Within Agent 2, IMPL-2 runs before IMPL-3. No commit lands between the wave cut and its close.

### Guide execution wave 1 (parallel)
- Relation forced by: file ownership — Agent 2 is one agent because `references/runtime-execution.md`, `tests/test_launch_preconditions.py` and `tests/test_runtime_execution_contract.py` are each changed by IMPL-2 and IMPL-3
- Relation forced by: dependency — IMPL-3 follows IMPL-2 inside Agent 2: its planning note sits on the cell IMPL-2 rewrites
- **Agent 1 — Workstream A: Inline repair route** — IMPL-1 — files: `references/finding_guard.py`, `tools/lifecycle_gate_dispatch.py`, `references/review-lifecycle.md`, `review-cycle/SKILL.md`, `impl-verify/SKILL.md`, `outcome-review/SKILL.md`, `tests/test_finding_guard_2.py`, `tests/test_lifecycle_gate_dispatch.py`, `references/inline-repair.md` — complexity: XL — reasoning: high
- **Agent 2 — Workstream B: Opus effort routing** — IMPL-2, IMPL-3 — files: `references/runtime-execution.md`, `tools/delegated_routing.py`, `tools/terminal_owner.py`, `tools/wave_driver.py`, `tools/protected_runtime_record.py`, `tools/implementation_authorship.py`, `tools/launch_preconditions.py`, `references/judgment-routing.md`, `tests/test_protected_runtime_record.py`, `tests/test_launch_preconditions.py`, `tests/test_wave_driver.py`, `tests/test_terminal_owner.py`, `tests/test_delegated_routing.py`, `tests/test_inner_redispatch.py`, `tests/test_runtime_execution_contract.py`, `tests/test_round_evidence.py`, `tests/test_workflow_codex.py`, `tests/test_implementation_authorship.py`, `tests/test_wave_driver_routes.py`, `tests/test_tier_honouring.py`, `tests/test_measurement_corrections.py`, `tests/test_delivery_flow_e2e.py` — complexity: L — reasoning: standard
- **Agent 3 — Workstream C: Proxy reader** — IMPL-4 — files: `tests/test_falsifiable_card_contract.py` — complexity: S — reasoning: standard
- **Agent 4 — Workstream D: Ledger-bound accounting** — IMPL-5 — files: `tools/round_close.py`, `tests/test_round_close_effect_branch.py` — complexity: S — reasoning: standard

| Guide execution wave | Agents | Cards | Complexity | Reasoning | Start profile | Dependencies | Target repository | Fast lane | Wave lane | Full lane |
|---|---|---|---|---|---|---|---|---|---|---|
| 1 | 4 | 5 | XL | high, standard | default | none | `/Users/botmateusz/workspaces/claude/claude-skills-overhead-cuts` | `full — no shallower recall admission` | `full — no shallower recall admission` | `python3 tools/concurrent_test_run.py` |

Worker targeted commands: each card's own reading plus its own tests. Run a test class or method, or a fast module whole; never the whole suite. Concretely:
- IMPL-1: `python3 -m unittest tests.test_finding_guard_2` and `python3 -m unittest tests.test_lifecycle_gate_dispatch.CycleStateHookTests tests.test_lifecycle_gate_dispatch.GateCommitTests` plus the new classes; `python3 tools/skill_payload_budget.py`; `OP-01`'s reading and its `--controls` run once, after the card's last edit.
- IMPL-2: `python3 -m unittest tests.test_protected_runtime_record tests.test_launch_preconditions tests.test_delegated_routing tests.test_implementation_authorship tests.test_tier_honouring tests.test_measurement_corrections tests.test_wave_driver_routes tests.test_inner_redispatch tests.test_runtime_execution_contract`; the classes of `tests.test_terminal_owner`, `tests.test_wave_driver`, `tests.test_round_evidence` and `tests.test_workflow_codex` holding census lines; `tests.test_delivery_flow_e2e` once, after the card's last edit; then `OP-02`'s reading.
- IMPL-3: `python3 -m unittest tests.test_launch_preconditions tests.test_runtime_execution_contract`; then `OP-03`'s reading and `OP-02`'s reading.
- IMPL-4: `python3 -m unittest tests.test_falsifiable_card_contract`; then v33 `CR-01`'s reading.
- IMPL-5: `python3 -m unittest tests.test_round_close_effect_branch.EffectBranchResumeTests tests.test_round_close_outcome_resume`; then v33 `CR-02`'s reading.

Root 1's readings need the published gate's interpreter (`markdown_it` importable); run every reading once, serially, from a clean `git clone --shared` of the result, never in the primary checkout.

Runs and integration:
- The delegated run is named `c20-w1` and prepared with `--cards IMPL-2,IMPL-3,IMPL-4,IMPL-5 --executor-choice docs/audits/operator-decisions-20261030-1215-c20-cycle-delegation.md#X-07 --cycle-invocation claude-code:269d9f32-d4b4-4114-aecd-e7a6489eeda9 --orchestrator-runtime claude-code`; the native run is named `c20-w1n` and prepared with `--cards IMPL-1`. Both are cut from the same head and closed together by `close-round 1 c20-w1 --with-run c20-w1n --final`. The final integration owner is `orchestrator:integration-final`.
- After the writers are integrated and before the official gates run, the integration owner re-records the context figures IMPL-1 and Agent 2 move in `references/review-lifecycle.md`, `references/runtime-execution.md` and `impl-verify/SKILL.md` (families delivery, review, experience and memory). The first pass is `python3 tools/context_budget_rerecord.py apply --advance-provenance --allow-handover` and the second `python3 tools/context_budget_rerecord.py apply --advance-provenance`, as separate commits, per `CLAUDE.md`'s gotcha; until then a `tests.test_skill_behaviour` failure that names only recorded context figures is expected.
- The orchestrator then runs the integrated whole-tree gate once, at the round's final integration commit, under the host lock, with `ASYSTENT_REPRO_ROOT` set to the frozen clone `/Users/botmateusz/.local/share/plumbrule/delivery-evidence/c17-e2e-20261023/asystent-frozen-9118d6c0`.
- The protected verifier launches after that close, at a head carrying IMPL-2: `launch-verify --model opus --effort high` (`#G-134`; `## Open at planning`).
- `CLAUDE.md`'s current-state and calibration lines that this batch changes are updated at the release step, after `CLAUDE.md`'s readers run.

## Handoff
- Source: `docs/audits/operator-findings-20261030-1233-inline-repair-and-opus-high.md`, `docs/audits/pragmatic-review-report-v33.md`
- Scope: `docs/audits/operator-findings-20261030-1233-inline-repair-and-opus-high.md#OP-01`, `docs/audits/operator-findings-20261030-1233-inline-repair-and-opus-high.md#OP-02`, `docs/audits/operator-findings-20261030-1233-inline-repair-and-opus-high.md#OP-03`, `docs/audits/pragmatic-review-report-v33.md#CR-01`, `docs/audits/pragmatic-review-report-v33.md#CR-02`
- State: `planned`
- Evidence: `uncommitted`; planned at `667c1719a47422045763759d7e077bec48920889` (its `tools/`, `references/` and `tests/` trees equal the baseline `dce77556d1d220d3d1902c6d211333820c86f9ae` and the readings' emission head `dd20807c5b15d361e691dfd11f933c84ac006ba0`)
- Next: `/start-impl docs/impl-guides/operator-findings-20261030-1233-inline-repair-and-opus-high-impl-guide-20261030-1315.md`
