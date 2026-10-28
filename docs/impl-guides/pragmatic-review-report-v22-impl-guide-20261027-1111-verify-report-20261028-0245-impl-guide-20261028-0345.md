# Implementation guide — close the 16.9.0 cycle's four target IVs: the census reader, the scoped-outcome contract drift and two consumer-orientation tests

**Toolkit version:** 16.8.3
**Source:** `docs/impl-guides/pragmatic-review-report-v22-impl-guide-20261027-1111-verify-report-20261028-0245.md`
**Generated:** 2026-10-28 03:45 CET
**Severity filter:** low
**Start profile:** default
**Goal doc:** `docs/impl-guides/pragmatic-review-report-v22-impl-guide-20261027-1111-goal.md`
**First guide:** `docs/impl-guides/pragmatic-review-report-v22-impl-guide-20261027-1111.md`
**Parent cycle:** `docs/impl-guides/review-cycle-delivery-20261027-1057.md`
**Acceptance sweep:** none

## Subject history and triage

This is the direct target-IV replan of the Review Cycle `docs/impl-guides/review-cycle-delivery-20261027-1057.md`, delivery attempt 3 of bound 5. At the guide base `f980c9c5c6ee89b49d3c144a800410ca511a3251`, `python3 tools/round_close.py resume --root . --guide docs/impl-guides/pragmatic-review-report-v22-impl-guide-20261027-1111.md --verification docs/impl-guides/pragmatic-review-report-v22-impl-guide-20261027-1111-verify-report-20261028-0245.md --ledger docs/cycle-state/review-cycle-delivery-20261027-1057-ledger-20261027-1135.md` exits 0 with `next_action` `target-IV replan required: admit a new guide sourcing this verification head`, `next_attempt` 3, `dirty` empty, and four `open_target_ivs`. The verification head `docs/impl-guides/pragmatic-review-report-v22-impl-guide-20261027-1111-verify-report-20261028-0245.md` emits its own `IV-01` and `IV-02` and carries, by their exact refs, `docs/impl-guides/pragmatic-review-report-v22-impl-guide-20261027-1111-verify-report-20261027-2257.md#IV-01` and `#IV-02`. `python3 references/finding_guard.py open --root .` lists exactly these four as `unplanned`. The severity filter is `low`, so all four clear it. Each becomes one card whose Source is that one IV; nothing else enters.

Triage of each IV:
- `…-2257.md#IV-01` (medium, `Reach: production`) is a probe defect on the first guide's `IMPL-17`. Its reader repair `docs/readings/cr17_census.py` was delivered in attempt 2 (`29c22128`, under the supplement `docs/impl-guides/pragmatic-review-report-v22-impl-guide-20261027-1111-measurement-repair-20261027-2331.md`). The head's `## Repair measurement verification` records it `checked`, and `git diff 10d6c8ee f980c9c5 -- docs/readings tools references tests` is empty, so the reader bytes are unchanged since that check. Under `references/measurement-corrections.md` and `references/historical-reader-adjudication.md` step 6, its own card in this replan closes it. The card is record-only, with Scope `Files: none` and the execution-plan files cell `none`, and its verifier needs a fresh positive reading at target plus a negative control off target (IMPL-1).
- `…-2257.md#IV-02` (low, `Reach: reachable`, `Source` holistic) is contract drift in three orchestrator references, so it is executable (IMPL-2).
- `…-0245.md#IV-01` and `#IV-02` (low) are missing tests, each one test in the consumer's `docs/plumbrule/` orientation and no product change (IMPL-3, IMPL-4). Both rows carry `Reach: none`. `impl-guide` Step 1 item 6 would propose `rejected` by default, with each row's declared trigger as `Revisit when`. The orchestrator's brief for this replan, relaying the cycle's direction, requires every open target IV to be carded, and the head's own Recommendation plans them as one test each. No operator-confirmed decision row exists for either, so this guide writes none and cards both. An operator who prefers the rejection can still record a `rejected` row for either before `/start-impl`; the card would then leave the plan.

Nothing is proposed `discharged` or `landed`, and this guide writes no decision row.

Attempted cycles, derived per subject (an attempted cycle wrote a card, executed it, recorded an outcome, and the subject still did not close):

| Subject | Earlier cycle that named it | Card ref and recorded outcome | Attempted |
|---|---|---|---|
| `…-2257.md#IV-01` the CR-17 census reading | 16.9.0 round 1 `docs/impl-guides/pragmatic-review-report-v22-impl-guide-20261027-1111.md#IMPL-17` | `partial` at `…-verify-report-20261027-2257.md` (this IV); round 2 delivered the adjudicated reader and recorded `verified` at `…-verify-report-20261028-0245.md`, closing `CR-17` (converged) | 0 |
| `…-2257.md#IV-02` the scoped-outcome sentences of three references | 16.9.0 round 1 `…-1111.md#IMPL-3` changed the phase contract, `outcome-review/SKILL.md` and `references/prototype-delivery-phase-machine.md` | `verified` at `…-2257.md`; these three references were never carded | 0 |
| `…-0245.md#IV-01` report-kit's guide-side canonicalisation test | 16.5.0 IMPL-11 (`1769792d`); 16.9.0 `…-1111.md#IMPL-9` | 16.5.0 `verified` (converged); `IMPL-9` `failed` at `…-2257.md`, then `verified` at `…-0245.md`, closing `CR-09` (converged); the missing consumer-orientation test is a fresh finding | 0 |
| `…-0245.md#IV-02` the brief's physical supplement path test | 16.9.0 `…-1111.md#IMPL-11` | `partial` at `…-2257.md`, then `verified` at `…-0245.md`, closing `CR-11` (converged); the missing consumer-orientation test is a fresh finding | 0 |

No subject reaches three attempted cycles, or two attempted cycles that each ended in a fresh finding, so the non-converging gate does not fire. Every listed cycle changed tool or test files, so no subject has a paperwork cycle (0 for each).

Tiers. Every card is `standard`. None repeats a card whose last recorded outcome is `failed` or `partial`: `IMPL-9`, `IMPL-11` and `IMPL-17` of the first guide are all `verified` at the head, and these cards add tests or prose for subjects those repairs closed. None names an architectural change. Standard cards run on Codex `gpt-6-luna` at `max` through the Claude Workflow delegated pipeline, under the executor act `docs/audits/operator-decisions-20261025-2155-c18-cycle-delegation.md#X-06` (economy and standard, invocation `claude-code:1258f657-43fe-4670-8028-1e2563a71196`). No card is `high`, so no wave mixes native and delegated writers.

Wave derivation. No card changes a file under `tools/` or `references/*.py`, and the four cards' paths are pairwise disjoint.
- Relation 1: IMPL-3's `tests/test_report_kit.py` and IMPL-4's `tests/test_wave_driver.py` import `tools/report_kit.py`, `tools/round_close.py` and `tools/wave_driver.py`, which no card changes. No test module these cards name reads `references/goal-loop.md`, `review-cycle/SKILL.md` or `references/prototype-implementation-package.md` (IMPL-2): `git grep -l` over `tests/` for those paths does not list either module.
- Relation 2: IMPL-2 states byte counts only over its own three files.
- Relation 3: no card creates an artifact.
- Relation 4: derived by running `CLAUDE.md`'s context-budget one-liner over every scoped tracked path. `references/goal-loop.md` and `review-cycle/SKILL.md` print `[(75650, 'delivery')]`. `references/prototype-implementation-package.md`, `tests/test_report_kit.py` and `tests/test_wave_driver.py` print `[]`. IMPL-2 shrinks two delivery mandatory-path files, so it moves recorded context figures. The re-record is the integration writer's step, not a card's (`impl-guide/SKILL.md` Step 4), so no card owns `tests/fixtures/skill-behaviour/context-budget.json`, `tests/test_skill_behaviour.py` or `CLAUDE.md`. `review-cycle/SKILL.md` is 47,922 B against the 48,000 B `SKILL.md` target, which is why IMPL-2 may not grow any file.
- Relation 5: no card's subject exists only after a sibling's removal.
- No pair of Definition-of-Done claims is mutually unsatisfiable.

All four cards run in one wave. IMPL-3 and IMPL-4 share one agent: they are one component, the `docs/plumbrule/` consumer-orientation fixtures that the head's `### New Patterns to Document` names, and one agent saves a second delegated pipeline. IMPL-1 is its own agent because its files cell must be exactly `none`.

The repository declares no whole-set acceptance command, so `**Acceptance sweep:**` stays `none`, as on the first guide. Every card's test baseline is the attempt-2 final close's whole-tree run at `284db2971fbbb516bf94cf2cbd9aae42ea4c5c4d`. `git diff --stat 284db297 f980c9c5 -- tools references tests docs/readings` is empty, so the guide base differs from that run only in lifecycle Markdown.

## Requirement trace

| Source | Production caller and owner | Observable | Integration owner |
|---|---|---|---|
| `docs/impl-guides/pragmatic-review-report-v22-impl-guide-20261027-1111-verify-report-20261027-2257.md#IV-01` | `docs/readings/cr17_census.py`, the adjudicated reader of `docs/audits/pragmatic-review-report-v22.md#CR-17`, run from the toolkit root over `tools/*.py` and `references/*.py`; IMPL-1, Agent 1 (record-only, no owned path) | the reader's exit status and last line at the result commit, plus its negative control | Orchestrator integrator |
| `docs/impl-guides/pragmatic-review-report-v22-impl-guide-20261027-1111-verify-report-20261027-2257.md#IV-02` | `references/goal-loop.md` step 4 and its condition template, `review-cycle/SKILL.md` `### Scoped outcome` and closing paragraphs, and `references/prototype-implementation-package.md` `## Combined delivery binding`, read by every Review Cycle orchestrator; IMPL-2, Agent 3 | IV-02's stale-line count and IMPL-2's structural reading | Orchestrator integrator, which also re-records the context figures |
| `docs/impl-guides/pragmatic-review-report-v22-impl-guide-20261027-1111-verify-report-20261028-0245.md#IV-01` | `round_close.py report-kit` calls `tools/report_kit.py` `generate`, which lists the attempt's cards in both briefs; IMPL-3, Agent 2 | IV-01's mutation reading | Orchestrator integrator |
| `docs/impl-guides/pragmatic-review-report-v22-impl-guide-20261027-1111-verify-report-20261028-0245.md#IV-02` | `wave_driver.py prepare` calls `tools/wave_driver.py` `render_brief`, which writes a repair writer's `- Supplement` line; IMPL-4, Agent 2 | IV-02's mutation reading | Orchestrator integrator |

## Cards

### IMPL-1: The adjudicated CR-17 census reader reads its target, recorded without a byte change

**Source:** `docs/impl-guides/pragmatic-review-report-v22-impl-guide-20261027-1111-verify-report-20261027-2257.md#IV-01`
**Severity/Priority:** medium
**Workstream:** A — Census reader record
**Wave:** 1
**Reasoning tier:** standard
**Test baseline:** `Ran 5810 tests in 2273.4s across 118 modules (0 failed)`, `python3 tools/concurrent_test_run.py`, measured at `284db2971fbbb516bf94cf2cbd9aae42ea4c5c4d` (attempt 2's final close; log `/Users/botmateusz/.local/share/plumbrule/delivery-evidence/c19-20261027/records.noindex/attempt2-wave2/close-round/full-gate.log`, SHA-256 `a5dd7d1317b6c7ed93b3b2f79849dc59e10562ac38b277b20e36645f9184130a`). The guide's base `f980c9c5c6ee89b49d3c144a800410ca511a3251` differs from it only in lifecycle Markdown. Modules: unmeasured.

#### Context

**Record-only.** The verification `docs/impl-guides/pragmatic-review-report-v22-impl-guide-20261027-1111-verify-report-20261027-2257.md` found that the census reading `docs/impl-guides/pragmatic-review-report-v22-impl-guide-20261027-1111.md#IMPL-17` was given could not reach `disagreeing copies: 0`: it knew no exclusion, while `tests/test_finding_prefix_census.py` declares `IV` excluded from `tools/reader_adjudications.py` `SOURCE_ID`. Attempt 2 committed the adjudicated reader `docs/readings/cr17_census.py` (`29c22128`) under the measurement-repair supplement `docs/impl-guides/pragmatic-review-report-v22-impl-guide-20261027-1111-measurement-repair-20261027-2331.md`. The head `docs/impl-guides/pragmatic-review-report-v22-impl-guide-20261027-1111-verify-report-20261028-0245.md` records it `checked` under `## Repair measurement verification`, with positive and negative controls, and records `IMPL-17` `verified`. Its bytes have not changed since that check, so this card changes nothing. Its writer re-runs the reading and its negative control and commits no byte. Its independent verification is what closes the IV (`references/historical-reader-adjudication.md` step 6).

#### Reading at guide time

`docs/impl-guides/pragmatic-review-report-v22-impl-guide-20261027-1111-verify-report-20261027-2257.md#IV-01` — From the repository root: `python3 docs/readings/cr17_census.py .`. The observable is the exit status and the whole last line.

Value at emission: no such reader exists at `e9e37a5c` (`python3` exits 2, `can't open file`); the guide's census reader prints `DIFF tools/reader_adjudications.py:18 missing=['IV'] extra=[]` and `disagreeing copies: 1`, exit 1

Re-run by the planner at the guide base `f980c9c5c6ee89b49d3c144a800410ca511a3251`: exit 0, seven `OK` rows (`tools/reader_adjudications.py:18` among them), last line `disagreeing copies: 0`.

Negative control, off target and outside every card's scope: from the toolkit root, `python3 -c "import pathlib,shutil,subprocess,sys,tempfile;d=pathlib.Path(tempfile.mkdtemp())/'kit';subprocess.run(['git','clone','--shared','--quiet','.',str(d)],check=True);p=d/'tools/reader_adjudications.py';t=p.read_text(encoding='utf-8');u=t.replace('PROD','PQRD',1);assert u!=t;p.write_text(u,encoding='utf-8');r=subprocess.run([sys.executable,'docs/readings/cr17_census.py',str(d)],capture_output=True,text=True);shutil.rmtree(d.parent);print('exit='+str(r.returncode)+'; '+r.stdout.strip().splitlines()[-1])"`. It clones the committed tree, takes `PROD` out of `SOURCE_ID` there, and runs the reader over that clone. At the guide base it printed `exit=1; disagreeing copies: 1`.

#### What to do

1. Change no file. From a `git clone --shared` of the wave's base, run the reading and the negative control above and record both printed values in the implementation report.
2. If either value differs from the guide-base value above, stop. Report the card `blocked — not at target` with the printed value. Do not edit the reader: changing a reader needs a new independent adjudication, which is outside this card.

#### Scope
- Files: none
- New files: none
- Dependencies: none

#### Definition of Done
- [ ] At the round's result commit, `python3 docs/readings/cr17_census.py .` exits 0 and its last line is `disagreeing copies: 0` (the fresh positive reading at target).
- [ ] At the round's result commit, the negative-control command above prints `exit=1; disagreeing copies: 1`.
- [ ] `git diff --quiet f980c9c5c6ee89b49d3c144a800410ca511a3251 <result commit> -- docs/readings/cr17_census.py tools/reader_adjudications.py tests/test_finding_prefix_census.py` exits 0.
- [ ] `python3 -m unittest tests.test_finding_prefix_census` passes at the round's result commit.

#### Edge cases
- An unchanged reader over an unchanged tree prints the guide-base value. A different value means the tree moved, and the card reports `blocked — not at target` instead of editing.
- A `PROD` removed from `SOURCE_ID` is still reported: the negative control prints `disagreeing copies: 1`.

#### Test scenarios
- **Unit:** not testable by a new test, and why: the card changes no byte. `tests.test_finding_prefix_census` already pins the census rule; the reading and its negative control are the check.
- **Integration:** none.

#### Dependencies
- Blocked by: none
- Blocks: nothing

### IMPL-2: The three orchestrator references state the scoped-outcome contract the phase machine enforces

**Source:** `docs/impl-guides/pragmatic-review-report-v22-impl-guide-20261027-1111-verify-report-20261027-2257.md#IV-02`
**Severity/Priority:** low
**Workstream:** C — Scoped-outcome contract prose
**Wave:** 1
**Reasoning tier:** standard
**Test baseline:** `Ran 5810 tests in 2273.4s across 118 modules (0 failed)`, `python3 tools/concurrent_test_run.py`, measured at `284db2971fbbb516bf94cf2cbd9aae42ea4c5c4d` (attempt 2's final close; log `/Users/botmateusz/.local/share/plumbrule/delivery-evidence/c19-20261027/records.noindex/attempt2-wave2/close-round/full-gate.log`, SHA-256 `a5dd7d1317b6c7ed93b3b2f79849dc59e10562ac38b277b20e36645f9184130a`). The guide's base `f980c9c5c6ee89b49d3c144a800410ca511a3251` differs from it only in lifecycle Markdown. Modules: unmeasured.

#### Context

`docs/impl-guides/pragmatic-review-report-v22-impl-guide-20261027-1111.md#IMPL-3` retired the scoped-EFF branch. `references/prototype-delivery-phase-machine.md` `## Scoped outcome admission` now reads "`finish_scoped_outcome` reconciles the exact measured and achieved refs against the admission and opens no effect branch. The closing outcome freshly measures every non-achieved scoped finding." `outcome-review/SKILL.md` says "Scoped non-achievement stays in Measurements; closing re-measures it." Three references the Review Cycle orchestrator follows still state the old contract:
- `references/goal-loop.md` step 4 (lines 215 and 218: "adds ordinary EFF work without consuming any closing root", "Queued scoped EFF stays open for ordinary effect work … so every emitted EFF is retained") and its Polish condition template (line 298, "EFF zwykły");
- `review-cycle/SKILL.md`, lines 172–173 ("`finish_scoped_outcome` records ordinary EFF findings with their normal accounting and effect queue; no EFF is provisional") and line 182 ("so their ordinary EFF work cannot disappear");
- `references/prototype-implementation-package.md` line 177 ("its ordinary EFF work remains queued").

IV-02's reading counts the five phrase lines. Lines 172–173 of `review-cycle/SKILL.md` are the same drift in a sentence the phrase proxy misses: the IV's Recommendation restates that file's scoped-outcome sentences. The inherited requirement is `docs/audits/pragmatic-review-report-v22.md#CR-03`'s: a scoped report's non-achieved EFF opens no effect branch, and every instruction file states one contract.

#### Reading at guide time

`docs/impl-guides/pragmatic-review-report-v22-impl-guide-20261027-1111-verify-report-20261027-2257.md#IV-02` — From the repository root: `python3 -c "import pathlib;files=['references/goal-loop.md','review-cycle/SKILL.md','references/prototype-implementation-package.md'];phrases=('ordinary EFF work','ordinary effect work','EFF zwykły');print('stale scoped-EFF lines:',sum(any(p in line for p in phrases) for f in files for line in pathlib.Path(f).read_text(encoding='utf-8').splitlines()))"`. proxy: lines of the three files containing any of the three phrases; negative control: the same command with `files=['outcome-review/SKILL.md']`, the reference IMPL-3 restated → `stale scoped-EFF lines: 0`

Value at emission: `stale scoped-EFF lines: 5` at `e9e37a5c` (and at the guide base `6abbd5cd`)

Re-run by the planner at this guide's base `f980c9c5c6ee89b49d3c144a800410ca511a3251`: `stale scoped-EFF lines: 5`, and the negative control `stale scoped-EFF lines: 0`.

Structural reading of the restated contract and the byte budget: from the repository root, `python3 -c "import pathlib;fs=['references/goal-loop.md','review-cycle/SKILL.md','references/prototype-implementation-package.md'];t={f:' '.join(pathlib.Path(f).read_text(encoding='utf-8').split()) for f in fs};print('opens-no-effect-branch:',[t[f].count('opens no effect branch') for f in fs],'queue-sentence:',t['review-cycle/SKILL.md'].count('normal accounting and effect queue'),'bytes:',[pathlib.Path(f).stat().st_size for f in fs])"`. Proxy: whitespace-collapsed substring counts and file sizes. Negative control: the same counting expression over `fs=['references/prototype-delivery-phase-machine.md']`, which already states the contract, prints `opens-no-effect-branch: [1]`. At the guide base it printed `opens-no-effect-branch: [0, 0, 0] queue-sentence: 1 bytes: [25752, 47922, 10774]`.

#### What to do

1. In `references/goal-loop.md` step 4, restate the scoped sentences to the phase machine's contract: a scoped outcome binds the current report as its second argument, reconciles its measured and achieved refs, opens no effect branch and consumes no closing root. Replace "Queued scoped EFF stays open … every emitted EFF is retained" with: join pending scoped runs before entering closing, and the closing outcome's fresh reading owns every non-achieved scoped finding. In the Polish `## Condition-string template`, replace `EFF zwykły` with Polish wording saying that scoped opens no effect branch (for example `bez effect branch`). Keep the template under the 4000-character bound.
2. In `review-cycle/SKILL.md` `### Scoped outcome`, restate the `finish_scoped_outcome` sentence the same way: it reconciles the measured and achieved refs and opens no effect branch, and no original root leaves the closing queue. In the closing paragraph, say pending scoped runs join before closing so the closing outcome measures every non-achieved scoped finding, not "so their ordinary EFF work cannot disappear".
3. In `references/prototype-implementation-package.md` `## Combined delivery binding`, replace "its ordinary EFF work remains queued" with: it opens no effect branch, and the closing measurement owns its non-achieved findings.
4. Spend no more bytes than are removed: each file's byte count at the result is at most its guide-base count (25,752, 47,922 and 10,774 B).
5. Change no other sentence. Before rewording, run `grep -rn` under `tests/` for each sentence you touch and its neighbours. These sentences stay byte-identical:
   - `references/goal-loop.md`: "only after no target card is cumulatively dirty", "Każdy otwarty IV zachowaj w repair verify", "Re-plan przez /impl-guide kopiuje" and "osobny no-history agent z jawnym model+effort i validated";
   - `references/prototype-implementation-package.md`: "one clean common verification-chain head", "one fresh outcome measurement per original report" and "replaces only its own queued branch".

Never edit `CLAUDE.md` (its "ordinary scoped EFF findings remain queued work" belongs to the 16.9.0 release step), `tests/fixtures/skill-behaviour/context-budget.json`, `tests/test_skill_behaviour.py`, or any committed goal doc or cycle plan that embeds the old condition text. The orchestrator re-records the context figures once, at the round's final integration. Until then, a `tests.test_skill_behaviour` failure naming only recorded context figures is expected.

#### Scope
- Files: `references/goal-loop.md`, `review-cycle/SKILL.md`, `references/prototype-implementation-package.md`
- New files: none
- Dependencies: none

#### Definition of Done
- [ ] IV-02's reading prints `stale scoped-EFF lines: 0` at the round's result commit, and its negative control still prints `stale scoped-EFF lines: 0`.
- [ ] The structural reading prints `opens-no-effect-branch:` with every one of the three counts at least 1, `queue-sentence: 0`, and `bytes:` each at most `[25752, 47922, 10774]`, at the round's result commit.
- [ ] `tests.test_skill_behaviour.PhaseOrderingInstructionsTests`, `tests.test_prototype_delivery_handoff_contract`, `tests.test_full_measurements_contract` and `tests.test_goal_loop_contract` pass at the round's result commit. `tests.test_goal_loop_contract` includes `test_the_filled_condition_template_stays_under_the_bound`.
- [ ] `python3 tools/skill_payload_budget.py` exits 0 at the round's result commit.
- [ ] `tests.test_skill_behaviour` passes at the round's result commit after the integration owner's two-pass context re-record.
- [ ] The corpus sweeps the gate commands declare pass at the round's result commit: `tests.test_falsifiable_card_contract`, `tests.test_finding_guard`, `tests.test_gate_reader_scope_contract`, `tests.test_goal_loop_contract`, `tests.test_lightweight_contract`, `tests.test_report_content_contract`, `tests.test_report_content_contract_2`, `tests.test_review_cycle_change_brief_contract` and `tests.test_runtime_execution_contract`. The list is derived from the live census of `GATE_COMMANDS` modules declaring `corpus-sweep` tests at the guide base.
- [ ] Existing tests pass. The integrated whole-tree run and quality gates pass at the round's result commit, after the integration owner's context re-record, and the whole-tree count is not below the baseline's 5810.

#### Edge cases
- Every sentence a test under `tests/` pins in the three files is byte-identical after the change, including the seven named in What to do step 5.
- No file grows: `review-cycle/SKILL.md` stays under the 48,000 B `SKILL.md` target, and `tools/skill_payload_budget.py` exits 0.
- The condition template stays under 4000 characters, and committed goal docs that embed the earlier condition keep their bytes.

#### Test scenarios
- **Unit:** not testable by a new test, and why: the change restates prose that no executable reads. IV-02's reading, the structural reading and the named contract tests are the check.
- **Integration:** `tests.test_skill_behaviour`'s context budget accepts the delivery family's new figures after the integration re-record.

#### Dependencies
- Blocked by: none
- Blocks: nothing

### IMPL-3: A report-kit test in the consumer's orientation pins the guide-side canonicalisation

**Source:** `docs/impl-guides/pragmatic-review-report-v22-impl-guide-20261027-1111-verify-report-20261028-0245.md#IV-01`
**Severity/Priority:** low
**Workstream:** B — Consumer-orientation fixtures
**Wave:** 1
**Reasoning tier:** standard
**Test baseline:** `Ran 5810 tests in 2273.4s across 118 modules (0 failed)`, `python3 tools/concurrent_test_run.py`, measured at `284db2971fbbb516bf94cf2cbd9aae42ea4c5c4d` (attempt 2's final close; log `/Users/botmateusz/.local/share/plumbrule/delivery-evidence/c19-20261027/records.noindex/attempt2-wave2/close-round/full-gate.log`, SHA-256 `a5dd7d1317b6c7ed93b3b2f79849dc59e10562ac38b277b20e36645f9184130a`). The guide's base `f980c9c5c6ee89b49d3c144a800410ca511a3251` differs from it only in lifecycle Markdown. Modules: unmeasured.

#### Context

`docs/impl-guides/pragmatic-review-report-v22-impl-guide-20261027-1111.md#IMPL-9` made `tools/report_kit.py` `generate` compare `round_close.canonical_ref` on both sides of its card filter (lines 297–299). The only test of that repair, `tests/test_report_kit.py` `ReportKitTests.test_attempt_context_selects_its_cards_in_both_briefs`, puts the `docs/plumbrule/` alias on the attempt context and keeps the guide at `docs/impl-guides/fixture.md`. That is the reverse of asystent-2, whose guide sits under `docs/plumbrule/impl-guides/` while its attempt context names canonical `docs/impl-guides/…` cards. So removing the guide-side `round_close.canonical_ref(card)` leaves all eight tests green (reading below), while `docs/audits/pragmatic-review-report-v22.md#CR-09`'s consumer report-kit refuses again. The inherited requirement is CR-09's: report-kit lists exactly the attempt context's cards for a `docs/plumbrule/` consumer. No product change.

#### Reading at guide time

`docs/impl-guides/pragmatic-review-report-v22-impl-guide-20261027-1111-verify-report-20261028-0245.md#IV-01` — From the toolkit repository root: `python3 -c "import pathlib,shutil,subprocess,sys,tempfile;d=pathlib.Path(tempfile.mkdtemp())/'kit';subprocess.run(['git','clone','--shared','--quiet','.',str(d)],check=True);p=d/'tools/report_kit.py';t=p.read_text(encoding='utf-8');u=t.replace('if round_close.canonical_ref(card) in selected','if card in selected',1);assert u!=t;p.write_text(u,encoding='utf-8');r=subprocess.run([sys.executable,'-m','unittest','tests.test_report_kit'],cwd=d,capture_output=True);shutil.rmtree(d.parent);print('exit='+str(r.returncode))"`. It clones the committed tree into a fresh temporary directory, removes the guide-side `round_close.canonical_ref(card)` there, runs the report-kit tests and deletes the directory; the observable is the printed `exit=` line.

Value at emission: `exit=0` at `10d6c8eed2f85bc98fd5997dcc6ee3efceea645e` (all eight tests pass under the mutation; managed probe V2-IMPL9-X3 `green-control`); in a disposable clone carrying one committed consumer-shape case (a `docs/plumbrule/impl-guides/` guide, canonical context cards), which passes against the unmutated product, the same command prints `exit=1`

Re-run by the planner at this guide's base `f980c9c5c6ee89b49d3c144a800410ca511a3251`: `exit=0`. Unmutated, `python3 -m unittest tests.test_report_kit` ran 8 tests, `OK`. The reading clones the committed tree, so it reads the result only once the card's test is committed.

#### What to do

1. In `tests/test_report_kit.py` `ReportKitTests`, add one test in the consumer's shape. Write the guide under `docs/plumbrule/impl-guides/` (the class's `setUp` writes `docs/impl-guides/fixture.md`; write a second guide file in the test, or move it there). Have the attempt context name canonical `docs/impl-guides/…#IMPL-1` and `#IMPL-3`. Assert that both the drafter and the signer brief list exactly those two cards, by the guide's own heading paths, as the existing test reads its `## Card IDs` section. Follow the existing test's pattern: one context file, two run dirs, `report_kit.generate`.
2. Keep `test_attempt_context_selects_its_cards_in_both_briefs`, the reverse-orientation case, unchanged.
3. Change no product file. `tools/report_kit.py` stays byte-identical.

#### Scope
- Files: `tests/test_report_kit.py`
- New files: none
- Dependencies: none

#### Definition of Done
- [ ] IV-01's reading prints `exit=1` at the round's result commit (it printed `exit=0` at the guide base).
- [ ] `python3 -m unittest tests.test_report_kit` passes at the round's result commit with 9 tests, and the existing `ReportKitTests.test_attempt_context_selects_its_cards_in_both_briefs` is unchanged.
- [ ] `git diff --quiet f980c9c5c6ee89b49d3c144a800410ca511a3251 <result commit> -- tools/report_kit.py tools/round_close.py` exits 0.
- [ ] The corpus sweeps the gate commands declare pass at the round's result commit: `tests.test_falsifiable_card_contract`, `tests.test_finding_guard`, `tests.test_gate_reader_scope_contract`, `tests.test_goal_loop_contract`, `tests.test_lightweight_contract`, `tests.test_report_content_contract`, `tests.test_report_content_contract_2`, `tests.test_review_cycle_change_brief_contract` and `tests.test_runtime_execution_contract`.
- [ ] Existing tests pass. The integrated whole-tree run and quality gates pass at the round's result commit, and the whole-tree count is not below the baseline's 5810.

#### Edge cases
- In the new test, a guide under `docs/plumbrule/impl-guides/` with canonical `docs/impl-guides/…` context cards lists exactly the two context cards in both briefs, and lists none of the guide's other cards.
- The new test fails when `generate` compares the raw guide card id (`if card in selected`), which is IV-01's mutation.
- The new test compares the extracted card list with `assertEqual` and adds no `assertIn` over file text: the whole-tree gate counts a `read_text` plus a literal `assertIn` as a new prose assertion (`ProseAssertionSubjectTests`).

#### Test scenarios
- **Unit:** `report_kit.generate` over a `docs/plumbrule/impl-guides/` guide and a context naming `docs/impl-guides/…#IMPL-1` and `#IMPL-3` writes both briefs with exactly those two cards. With the guide-side canonicalisation removed, the same test fails.
- **Integration:** none beyond IV-01's reading, which runs the whole module against the mutated product.

#### Dependencies
- Blocked by: none
- Blocks: nothing

### IMPL-4: A repair-brief test in the consumer's orientation pins the physical supplement path

**Source:** `docs/impl-guides/pragmatic-review-report-v22-impl-guide-20261027-1111-verify-report-20261028-0245.md#IV-02`
**Severity/Priority:** low
**Workstream:** B — Consumer-orientation fixtures
**Wave:** 1
**Reasoning tier:** standard
**Test baseline:** `Ran 5810 tests in 2273.4s across 118 modules (0 failed)`, `python3 tools/concurrent_test_run.py`, measured at `284db2971fbbb516bf94cf2cbd9aae42ea4c5c4d` (attempt 2's final close; log `/Users/botmateusz/.local/share/plumbrule/delivery-evidence/c19-20261027/records.noindex/attempt2-wave2/close-round/full-gate.log`, SHA-256 `a5dd7d1317b6c7ed93b3b2f79849dc59e10562ac38b277b20e36645f9184130a`). The guide's base `f980c9c5c6ee89b49d3c144a800410ca511a3251` differs from it only in lifecycle Markdown. Modules: unmeasured.

#### Context

`docs/impl-guides/pragmatic-review-report-v22-impl-guide-20261027-1111.md#IMPL-11` made `tools/wave_driver.py` `render_brief` print the physical supplement path that `round_close._committed_text` resolves (lines 1173–1178). Its test, `tests/test_wave_driver.py` `DecisionsSlotTests.test_measurement_repair_supplement_is_card_scoped_and_digest_bound`, names the supplement by the `docs/plumbrule/` alias and commits it under `docs/impl-guides/`. That is the reverse of asystent-2, where the correction names the canonical `docs/impl-guides/…` path and the file is committed under `docs/plumbrule/impl-guides/`. So printing the canonical identity again keeps all ten `DecisionsSlotTests` green (reading below). The inherited requirement is `docs/audits/pragmatic-review-report-v22.md#CR-11`'s: the writer's brief names, once, a supplement path the writer can open in its own checkout, with its SHA-256 and reader scope. No product change.

#### Reading at guide time

`docs/impl-guides/pragmatic-review-report-v22-impl-guide-20261027-1111-verify-report-20261028-0245.md#IV-02` — From the toolkit repository root: `python3 -c "import pathlib,shutil,subprocess,sys,tempfile;d=pathlib.Path(tempfile.mkdtemp())/'kit';subprocess.run(['git','clone','--shared','--quiet','.',str(d)],check=True);p=d/'tools/wave_driver.py';t=p.read_text(encoding='utf-8');u=t.replace('{supplement_physical}','{round_close.canonical_ref(supplement_physical)}',1);assert u!=t;p.write_text(u,encoding='utf-8');r=subprocess.run([sys.executable,'-m','unittest','tests.test_wave_driver.DecisionsSlotTests'],cwd=d,capture_output=True);shutil.rmtree(d.parent);print('exit='+str(r.returncode))"`. It clones the committed tree into a fresh temporary directory, makes the supplement sentence print the canonical identity there, runs the repair-feedback tests and deletes the directory; the observable is the printed `exit=` line.

Value at emission: `exit=0` at `10d6c8eed2f85bc98fd5997dcc6ee3efceea645e` (all ten tests pass under the mutation; managed probe V2-IMPL11-X1 `green-control`); in a disposable clone carrying one committed consumer-orientation case (the existing case with the canonical and physical paths swapped), which passes against the unmutated product, the same command prints `exit=1`

Re-run by the planner at this guide's base `f980c9c5c6ee89b49d3c144a800410ca511a3251`: `exit=0`. Unmutated, `python3 -m unittest tests.test_wave_driver.DecisionsSlotTests` ran 10 tests, `OK`.

The Recommendation's second mutation, which prints the correction's own path: from the toolkit root, `python3 -c "import pathlib,shutil,subprocess,sys,tempfile;d=pathlib.Path(tempfile.mkdtemp())/'kit';subprocess.run(['git','clone','--shared','--quiet','.',str(d)],check=True);p=d/'tools/wave_driver.py';t=p.read_text(encoding='utf-8');u=t.replace('{supplement_physical}','{correction[\'supplement\']}',1);assert u!=t;p.write_text(u,encoding='utf-8');r=subprocess.run([sys.executable,'-m','unittest','tests.test_wave_driver.DecisionsSlotTests'],cwd=d,capture_output=True);shutil.rmtree(d.parent);print('exit='+str(r.returncode))"`. It printed `exit=1` at the guide base, because the existing case already catches that mutation.

#### What to do

1. In `tests/test_wave_driver.py` `DecisionsSlotTests`, add one test in the consumer's orientation. Start from `test_measurement_repair_supplement_is_card_scoped_and_digest_bound`, with the canonical and physical paths swapped: the correction names the canonical `docs/impl-guides/…-measurement-repair-….md` supplement, and the file is committed only under `docs/plumbrule/impl-guides/`. Assert that the rendered brief has exactly one `- Supplement` line, that this line names the `docs/plumbrule/` path, and that the named path exists in the fixture checkout.
2. Keep the existing case unchanged.
3. Change no product file. `tools/wave_driver.py` stays byte-identical.

#### Scope
- Files: `tests/test_wave_driver.py`
- New files: none
- Dependencies: none

#### Definition of Done
- [ ] IV-02's reading prints `exit=1` at the round's result commit (it printed `exit=0` at the guide base).
- [ ] The second-mutation command above, which prints the correction's own path, prints `exit=1` at the round's result commit.
- [ ] `python3 -m unittest tests.test_wave_driver.DecisionsSlotTests` passes at the round's result commit with 11 tests, and `test_measurement_repair_supplement_is_card_scoped_and_digest_bound` is unchanged.
- [ ] `git diff --quiet f980c9c5c6ee89b49d3c144a800410ca511a3251 <result commit> -- tools/wave_driver.py tools/round_close.py` exits 0.
- [ ] The corpus sweeps the gate commands declare pass at the round's result commit: `tests.test_falsifiable_card_contract`, `tests.test_finding_guard`, `tests.test_gate_reader_scope_contract`, `tests.test_goal_loop_contract`, `tests.test_lightweight_contract`, `tests.test_report_content_contract`, `tests.test_report_content_contract_2`, `tests.test_review_cycle_change_brief_contract` and `tests.test_runtime_execution_contract`.
- [ ] Existing tests pass. The integrated whole-tree run and quality gates pass at the round's result commit, and the whole-tree count is not below the baseline's 5810.

#### Edge cases
- A correction naming the canonical `docs/impl-guides/…` supplement, committed only under `docs/plumbrule/impl-guides/`, renders one `- Supplement` line. That line names the `docs/plumbrule/` path, and that path exists.
- The new test fails when the line prints `round_close.canonical_ref(supplement_physical)` (IV-02's mutation), and when it prints the correction's own path.
- The new test compares the exact `- Supplement` line, or the count of such lines, with `assertEqual`. It adds no literal `assertIn` over read file text (`ProseAssertionSubjectTests`).

#### Test scenarios
- **Unit:** `render_brief` over a repair correction naming `docs/impl-guides/…-measurement-repair-….md`, with the supplement committed under `docs/plumbrule/impl-guides/`, writes one `- Supplement` line naming the existing `docs/plumbrule/` path. Under either mutation, the same test fails.
- **Integration:** none beyond IV-02's reading, which runs the whole class against the mutated product.

#### Dependencies
- Blocked by: none
- Blocks: nothing

## Execution plan

**Internal redispatch limit:** 1

Resolve runtime and workspace mode per `references/runtime-execution.md`. Compose by ownership and dependencies first, and split by tier/profile only when the launch call requires it. All waves remain inside this guide's initial `/start-impl` attempt and do not consume `delivery_round`. That attempt's fresh verify completes one round; a dirty exact repair starts the next one. Each agent owns its listed files, and no agent line carries a tier range.

Every agent is `standard` and runs through the Claude Workflow delegated pipeline on Codex `gpt-6-luna` at `max`, under the executor act `docs/audits/operator-decisions-20261025-2155-c18-cycle-delegation.md#X-06`. No card is `high`, so no wave mixes native and delegated writers. Within an agent, cards run in the listed order. Agent 1 owns no path: its writer runs IMPL-1's readings from a `git clone --shared` of the wave's base, commits nothing, and leaves a capture only. No commit lands between the wave's cut and its close.

### Guide execution wave 1 (parallel)
- **Agent 1 — Workstream A: Census reader record** — IMPL-1 — files: none — complexity: S — reasoning: standard
- **Agent 2 — Workstream B: Consumer-orientation fixtures** — IMPL-3, IMPL-4 — files: `tests/test_report_kit.py`, `tests/test_wave_driver.py` — complexity: S — reasoning: standard
- **Agent 3 — Workstream C: Scoped-outcome contract prose** — IMPL-2 — files: `references/goal-loop.md`, `review-cycle/SKILL.md`, `references/prototype-implementation-package.md` — complexity: S — reasoning: standard

| Guide execution wave | Agents | Cards | Complexity | Reasoning | Start profile | Dependencies | Target repository | Fast lane | Wave lane | Full lane |
|---|---|---|---|---|---|---|---|---|---|---|
| 1 | 3 | 4 | S | standard | default | none | `/Users/botmateusz/workspaces/claude/claude-skills-overhead-cuts` | `full — no shallower recall admission` | `full — no shallower recall admission` | `python3 tools/concurrent_test_run.py` |

Worker targeted commands: each card's own readings plus its own tests. Run a test class or method, never a whole slow module. Concretely:
- IMPL-1: the reading and the negative control in its `#### Reading at guide time`, and `python3 -m unittest tests.test_finding_prefix_census`.
- IMPL-3: `python3 -m unittest tests.test_report_kit`. IV-01's reading runs once the test is committed, from the integrated result.
- IMPL-4: `python3 -m unittest tests.test_wave_driver.DecisionsSlotTests`. IV-02's reading and the second mutation run once the test is committed, from the integrated result.
- IMPL-2: IV-02's reading and the structural reading, `python3 tools/skill_payload_budget.py`, `python3 -m unittest tests.test_skill_behaviour.PhaseOrderingInstructionsTests tests.test_prototype_delivery_handoff_contract tests.test_full_measurements_contract`, and `python3 -m unittest tests.test_goal_loop_contract`.

Every mutation reading clones the committed tree into a fresh temporary directory. Each runs once, serially, from a `git clone --shared` of the result, never in the primary checkout.

Runs and integration:
- The run is named `attempt3-wave1`. It is prepared with `--executor-choice docs/audits/operator-decisions-20261025-2155-c18-cycle-delegation.md#X-06 --cycle-invocation claude-code:1258f657-43fe-4670-8028-1e2563a71196 --orchestrator-runtime claude-code`. The integration owner is `orchestrator:integration-final`.
- After the wave's writers are integrated, and before the official gates run, the integration owner re-records the context figures IMPL-2 moves. It runs `python3 tools/context_budget_rerecord.py apply --advance-provenance` in two passes, as separate commits, per `CLAUDE.md`'s gotcha. Until then, a `tests.test_skill_behaviour` failure that names only recorded context figures is expected.
- The orchestrator then runs the integrated whole-tree gate once, at the round's final integration commit, through `round_evidence.py gate-run`, under the host lock, with `ASYSTENT_REPRO_ROOT` set to the frozen clone `/Users/botmateusz/.local/share/plumbrule/delivery-evidence/c17-e2e-20261023/asystent-frozen-9118d6c0`.
- `CLAUDE.md`'s `## Lifecycle` "ordinary scoped EFF findings remain queued work" and its current-state lines are updated at the 16.9.0 release step, after `CLAUDE.md`'s readers run.

## Handoff
- Source: `docs/impl-guides/pragmatic-review-report-v22-impl-guide-20261027-1111-verify-report-20261028-0245.md`
- Scope: `docs/impl-guides/pragmatic-review-report-v22-impl-guide-20261027-1111-verify-report-20261027-2257.md#IV-01`, `docs/impl-guides/pragmatic-review-report-v22-impl-guide-20261027-1111-verify-report-20261027-2257.md#IV-02`, `docs/impl-guides/pragmatic-review-report-v22-impl-guide-20261027-1111-verify-report-20261028-0245.md#IV-01`, `docs/impl-guides/pragmatic-review-report-v22-impl-guide-20261027-1111-verify-report-20261028-0245.md#IV-02`
- State: `planned`
- Evidence: `uncommitted`; planned at `f980c9c5c6ee89b49d3c144a800410ca511a3251`, whose `tools/`, `references/`, `tests/` and `docs/readings/` trees equal `284db2971fbbb516bf94cf2cbd9aae42ea4c5c4d`; each reading re-run there reproduces the value recorded above
- Next: `/start-impl docs/impl-guides/pragmatic-review-report-v22-impl-guide-20261027-1111-verify-report-20261028-0245-impl-guide-20261028-0345.md`
