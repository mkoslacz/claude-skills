# Implementation guide — debloat, round 3: IV-01 re-measures at target with no byte through its committed reader, and the orchestration-code ceiling is re-derived by G-451's rule over the bytes at the round's result commit (target-IV replan of IV-01, IV-02)

**Toolkit version:** 16.12.76
**Source:** `docs/impl-guides/operator-findings-20261207-1741-debloat-rare-mechanisms-impl-guide-20261207-1815-verify-report-20261208-0006.md`
**Generated:** 2026-12-08 00:28 CET
**Severity filter:** low
**Start profile:** default
**Goal doc:** `docs/impl-guides/operator-findings-20261207-1741-debloat-rare-mechanisms-impl-guide-20261207-1815-goal.md`
**First guide:** `docs/impl-guides/operator-findings-20261207-1741-debloat-rare-mechanisms-impl-guide-20261207-1815.md`
**Parent cycle:** `docs/impl-guides/review-cycle-delivery-20261207-1750.md`
**Acceptance sweep:** none

## Subject history and triage

This is the direct target-IV replan of the Review Cycle `docs/impl-guides/review-cycle-delivery-20261207-1750.md`, for delivery round 3 of bound 5. It replaces `docs/impl-guides/operator-findings-20261207-1741-debloat-rare-mechanisms-impl-guide-20261207-1815.md` as the cycle's current guide, in the same Goal package. Its one source is the cycle's verification head, `docs/impl-guides/operator-findings-20261207-1741-debloat-rare-mechanisms-impl-guide-20261207-1815-verify-report-20261208-0006.md`. That head verified the first guide's IMPL-2 and IMPL-3, re-measured IMPL-1 and left IMPL-4 and IMPL-5 `not checked` (cumulative 5 of 5 verified), emitted one new IV and carries one open target IV by its original ref. Both declare `Class: singular` and `Reach: pipeline`:
- `docs/impl-guides/operator-findings-20261207-1741-debloat-rare-mechanisms-impl-guide-20261207-1815-verify-report-20261207-2249.md#IV-01` (⚠️ med., Probe defect, carried against the first guide's IMPL-2) → IMPL-1, record-only. IMPL-2's "Pre-write validation tests unchanged" reading byte-compared fifteen tests with `95affcb3` although the same card's step 3 changes one statement of one of them, so no implementation could print `15 True`. The committed supplement `docs/impl-guides/operator-findings-20261207-1741-debloat-rare-mechanisms-impl-guide-20261207-1815-measurement-repair-20261207-2259.md` (`fd7bf103`) admitted the IV's whole Recommendation as that bullet's reader for repair attempt 2; the round-2 writer committed `docs/readings/impl2_prewrite_tests.py` (`46425356`), and the 0006 head read it `15 True` at target and `15 False` off target, verified IMPL-2 under it and recorded `IV-01` `checked` under `## Repair measurement verification`.
- `docs/impl-guides/operator-findings-20261207-1741-debloat-rare-mechanisms-impl-guide-20261207-1815-verify-report-20261208-0006.md#IV-02` (💡 low, Regression, `Source: holistic`) → IMPL-2. Round 2's IMPL-3 helper grew `tools/round_close.py` by 950 B, so `measure_orchestration_code` reads 4,238,968 B, G-451's rule gives 4,324,000 B, and `ORCHESTRATION_CODE_CAP_BYTES` still reads 4,323,000 B: OP-05's reading prints ratio `1.0198`, below G-451's 1.02–1.03 band. The first guide's IMPL-4 gave that re-derivation to the integration owner after any later `tools/*.py` byte change, and nobody ran it.

The invocation was `/impl-guide docs/impl-guides/operator-findings-20261207-1741-debloat-rare-mechanisms-impl-guide-20261207-1815-verify-report-20261208-0006.md low`, the head's own Handoff `Next`, without `--goal`. So it is written as an IV re-plan: it copies the five identity values and the Acceptance sweep row, re-extracts no business criterion and writes no Goal doc (`## Goal package`).

At the guide base `4c16a719d9854d3203132e4977db53eaeb7ebc71`, `python3 tools/round_close.py resume --root . --guide docs/impl-guides/operator-findings-20261207-1741-debloat-rare-mechanisms-impl-guide-20261207-1815.md --verification docs/impl-guides/operator-findings-20261207-1741-debloat-rare-mechanisms-impl-guide-20261207-1815-verify-report-20261208-0006.md --ledger docs/cycle-state/review-cycle-delivery-20261207-1750-ledger-20261207-1843.md` exits 0 (`r3-plan/runs/resume-base.out`). It prints:
- `phase` `verify dirty` and `next_action` `target-IV replan required: commit a new guide sourcing this verification head, then prepare its first wave (resume with --guide <it> and this --verification reads its admission); package-preflight is new-package intake only`;
- `next_attempt` 3, `spent_rounds` 2, `round_bound` 5 and `budget_state` `available`;
- `dirty` empty, `repair_selection` empty, and `verified` the first guide's `IMPL-1` to `IMPL-5`;
- `open_target_ivs` exactly the two IVs above, `open_historical_ivs` and `open_below_floor_ivs` empty, `stop_reason` null, `cycle_complete` false, and `outcome_pending` the one root `docs/audits/operator-findings-20261207-1741-debloat-rare-mechanisms.md`.

`python3 references/finding_guard.py open --root .` at the guide base reads `open findings: 80 / 2016` (`r3-plan/runs/open-base.txt`). Of this lineage it lists exactly `IV-01` and `IV-02`, each `unplanned`, `no guide`; `OP-01` to `OP-05` are closed. The floor is `low`, so both clear the severity filter. Each of the 80 open rows was matched case-insensitively against `orchestration`, `ORCHESTRATION_CODE_CAP`, `skill_payload_budget`, `measure_orchestration_code`, `G-451`, `ceiling`, `impl2_prewrite`, `pre-write`, `prewrite`, `test_observation_targets`, `test_four_kinds_at_once`, `observation_correction` and `target_subset_route` (`r3-plan/open_keyword_match.py`). Besides the two IVs, three rows match one generic word each and name other subjects: `docs/audits/operator-findings-20261205-1416-speed-defaults-16171.md#OP-04` (`ceiling`; the final close's context re-record route), `docs/audits/pragmatic-review-report-v167.md#CR-09` (`ceiling`; `tools/delegated_routing.py`'s repository discovery) and `docs/impl-guides/code-review-report-v12-impl-guide-20260805-1022-verify-report-20260805-1147.md#IV-23` (`skill_payload_budget`; a `TARGET_EXEMPTIONS` reason assertion). So no card carries an extra recurrence Source, which the direct-only route would refuse anyway.

Triage of the two IVs, Step 1 item 6:
- Both declare `Reach: pipeline`, so item 6 proposes for each a decision row routing it to the next release's source report, `Revisit when` that release, and never a repair card. No operator is in this planning conversation and the coordinator's brief asks for no decision row, so the proposals are unconfirmed: no row is written, and a target-IV replan cards them instead. `resume` admits a direct-only replan only when its cards source every target IV of its head that no committed decision closed. IMPL-1 is record-only and changes no byte, so item 6's "never a repair card" holds for `IV-01`. IMPL-2 changes one constant: `IV-02`'s reading is off target at the base, so no record-only card can close it, and its card is the narrowest one that can. The proposals stand for Mateusz in `## Open at planning`.
- No `landed` row is proposed. `IV-01`'s work went in through the first guide's own IMPL-2 in round 2 (the supplement and writer commit `46425356`), verified with IMPL-2 by the 0006 head; the closure the lifecycle gives a carried target IV is this replan's card, independently verified. `IV-02`'s work has not been done: its reading is off target at the base.
- Each class still holds at the base. The first guide's one Definition-of-Done reading that byte-compares test functions with `ast.get_source_segment` is IMPL-2's bullet (its line 212), the reader `IV-01` adjudicated. `git grep` over `tools/*.py` and `references/*.py` finds one orchestration ceiling, `ORCHESTRATION_CODE_CAP_BYTES` at `tools/skill_payload_budget.py:164`; `HARD_CAP_BYTES` is the `SKILL.md` cap, another subject.

Attempted cycles on each subject, Step 1 item 7. An attempted cycle wrote a card for the subject, executed it and recorded an outcome, and the subject still did not close; convergence clears the count. The lines come from the two verification reports, the two implementation reports, the ledger's dispatch table and `git log` over the subjects' files.

| Subject | Earlier cycle that named or touched it | What it changed | Card ref and recorded outcome | Attempted |
|---|---|---|---|---|
| IV-01: IMPL-2's pre-write-tests reading, read so that only the product decides it | Round 1, wave `dbl-w2`, writer commit `6dce1c16` (Agent 2) | deleted `tools/observation_correction.py` and its test module, and changed `tools/round_close.py`, `tools/inner_redispatch.py`, prose and tests, `tests/test_observation_targets.py` among them | `docs/impl-guides/operator-findings-20261207-1741-debloat-rare-mechanisms-impl-guide-20261207-1815.md#IMPL-2` `partial` in the 2249 report, on its pre-write bullet, which emitted `IV-01` | 1 |
| IV-01 | Round 2, repair run `dbl-r2-w2`, the supplement `fd7bf103`, writer commit `46425356` | `docs/readings/impl2_prewrite_tests.py`, the adjudicated reader; no product byte | IMPL-2 `verified` in the 0006 report, whose `## Repair measurement verification` reads `IV-01` `checked`. The subject converged, which clears the count | 0 |
| IV-02: the orchestration ceiling under G-451 | Round 1, wave `dbl-w4`, writer commit `3c0b1512` (Agent 4) | `tools/skill_payload_budget.py`, the constant and its comment | `docs/impl-guides/operator-findings-20261207-1741-debloat-rare-mechanisms-impl-guide-20261207-1815.md#IMPL-4` `verified` in the 2249 report (`4323000 4238018 1.0201`). The subject converged, which clears the count | 0 |
| IV-02 | Round 2, repair run `dbl-r2-w3`, writer commit `f4c2769c` (integrated `543c0cfe`) | `tools/round_close.py` (+950 B, IMPL-3's helper) and a test; no card for this subject | not attempted: no card named the ceiling in round 2; the 0006 head's holistic audit emitted `IV-02` from the grown bytes. A fresh finding of a converged subject is the next cycle's attempt to count, not a failure of the one that closed | 0 |

Every attempted count is 0 at the guide base, so the non-converging gate does not fire. The paperwork gate reads what each prior cycle changed: rounds 1 and 2 each changed tool and test files, so no paperwork cycle precedes this round, and this round changes `tools/skill_payload_budget.py`, a tool file, so it is not one either.

This guide writes no decision row. No card waits for an operator decision.

## Planning base and evidence

- **Base.** The guide base is `4c16a719d9854d3203132e4977db53eaeb7ebc71` on `claude/debloat-rare-mechanisms-20261207`, the commit of the cycle's `O(2)` observation. The head was measured at `329198ff1878b7c23db42f5ee501f3e78ce5d790`. `git diff --name-status 329198ff 4c16a719` names only the head itself, the ledger and the ledger's `open-refs-2.json` evidence, and the same command from the round-2 result commit `543c0cfe` adds only the round-2 implementation report. So every product, test and reader byte the two IVs read is byte-identical to what the head verified. At the base, `docs/readings/impl2_prewrite_tests.py` (2,277 B) hashes to `268ad8c3c02cffc5c4bdb54cca626f31b889b8abeeec15e5f22f2fa9888ba37f` and `tools/round_close.py` (424,113 B) to `968c1d4d567812f771e3adaa8045366f9e0c8f43b9f7de20c8590f204350f180`, the head's own recorded head digests; `tests/test_observation_targets.py` (18,268 B, `1d32f696…`) is unchanged since `6dce1c16`, and `tools/skill_payload_budget.py` (22,240 B, `5dc999a9…`) since `3c0b1512`.
- **How the readings ran.** `r3-plan/` below is this planner's folder in the cycle's evidence root `/Users/botmateusz/workspaces/claude/claude-skills-debloat/.plumbrule/tmp.noindex/evidence/debloat-20261207/`. Every command ran through `/bin/sh -c` from the repository root under the skills-runtime venv interpreter `/Users/botmateusz/.claude/skills-runtime/bin/python3` (Python 3.14.10) first on `PATH`, with `PYTHONPATH` and `VIRTUAL_ENV` unset, `PYTHONDONTWRITEBYTECODE=1`, and `TMPDIR` outside every Git repository. The two IVs' Findings and Expected-effects cells were copied byte for byte from the committed reports into `r3-plan/cells.json`. The leads are `r3-plan/leads/L1.cmd` (377 B, SHA-256 `5962406b4b72b8d2c387c772d09f2c90d921fcbb23857c92999072b1359565f7`) and `r3-plan/leads/L2.cmd` (504 B, `1bc862e56d4de5a5414eae23a6adc93910ee69e232cc978c0c6c023d28b7751e`), each a Definition-of-Done line below, and the stand-in `r3-plan/leads/S1.cmd` (971 B, `2faf95fb88d8bd2f44c84322f3f95709c548fed2ae7e24e1f363743e59250a02`). Each mutates only its own `mktemp -d` `git clone --shared` clone; `git status --porcelain` of the worktree reads empty after every reading.
- **Readings at the guide base** (`r3-plan/runs/`):
  - `IV-01`'s source command exits 0 and prints `15 True`, its target, as the 0006 head read it at `329198ff`;
  - lead L1 prints `15 False`, and lead L2 prints `15 False`: each of the IV's two named mutations turns the reader false. The same clone of `4c16a719`, unmutated, prints `15 True`;
  - `python3 -m unittest tests.test_observation_targets` reads `Ran 17 tests` and `OK`;
  - `IV-02`'s source command exits 0 and prints `4323000 4238968 4324000`, the value at emission: the base is off target. `OP-05`'s reading prints `4323000 4238968 1.0198`;
  - stand-in S1, the repair applied in a disposable clone (`4_323_000` replaced by `4_324_000`), prints `4324000 4238968 4324000` and `4324000 4238968 1.0201`, `python3 tools/skill_payload_budget.py` exits 0, `git diff --numstat` reads `1	1	tools/skill_payload_budget.py`, and `tests.test_skill_payload_budget` reads `OK`. `4_323_000` and `4_324_000` have the same length, so the edit leaves `M` where it is and one derivation is a fixed point;
  - `python3 tools/skill_payload_budget.py` exits 0 and prints `orchestration code: 4238968 B | cap: 4323000 B`, beside its existing warning that `impl-guide/SKILL.md` leaves 109 B under the 48,000 B target; no card touches a `SKILL.md`. `python3 -m unittest tests.test_skill_payload_budget` reads `Ran 32 tests` and `OK`;
  - `git grep` outside `docs/` for the ceiling's value, in any of its spellings, finds only the constant's own line, and the only test naming the constant, `tests/test_skill_payload_budget.py:598`, reads it live.
- **Budgets,** at the guide base. `python3 tools/context_budget_rerecord.py check --root .` prints `context budget: check OK; 0 files changed`. `CLAUDE.md`'s binding-family command prints `[]` for `tools/skill_payload_budget.py` and for `docs/readings/impl2_prewrite_tests.py`: neither reaches a context-budget family. **No mandatory-path byte count and no recorded context figure moves.**
- **The context packet.** `python3 tools/context_packet.py build --root . --commit 4c16a719d9854d3203132e4977db53eaeb7ebc71` with the two IV requests exits 0 with decision `packet`, and `verify` with the same requests exits 0; its `full_read_paths` are the two verification reports. This planner read the 0006 head in full. From the 2249 report it read its Verification moment, Global checks, Dashboard, Card verification, Verification chain, Effect readings, the IMPL-2 to IMPL-5 per-card sections, Holistic audit, Findings, Reader adjudications, Expected effects, Recommendation and Handoff. It also read the supplement and the G-451 decision report in full; from the first guide its header, Subject history, Planning base, Triage notes, Open at planning, Requirement trace, IMPL-2, IMPL-4, IMPL-5 and `## Execution plan`; the round-2 implementation report's Summary; the Goal doc's identity rows, notes and BC table; the parent plan's identity rows, Scope, Steps, Runtime checkpoints, condition, Termination and Operator gates; and the ledger.
- **Planning route.** `python3 tools/launch_preconditions.py rung --task-class planning --variant default --runtime claude-code --selectors model,effort` resolves `"arguments": {"effort": "max", "model": "claude-opus-5-5"}`, authority `final` (`r3-plan/runs/planning-rung.out`). This planner ran on that pair.
- **This guide's own gates,** run on its final bytes, staged in this worktree:
  - `python3 tools/lifecycle_gate_dispatch.py --root . --path docs/impl-guides/operator-findings-20261207-1741-debloat-rare-mechanisms-impl-guide-20261208-0028.md --execute` exits 0 (`r3-plan/runs/gate-final.log`). Its plan is `exact`: it derives the role `guide-goal-plan` from the staged blob, its lossless check reads `finding guard: ok (2016 findings, 1824 cards, 80 open)`, and all seven Markdown readers it selects read `OK`: the finding, falsifiability, goal, lightweight, report, review-cycle and runtime readers, with 21, 131, 18, 79, 338, 37 and 209 tests. A first draft kept IMPL-2 `economy` in the same agent as IMPL-1, and the runtime reader refused it with `card IMPL-2 resolves ('economy', 'default'), but wave 1 agent resolves ('standard', 'default')` (`r3-plan/runs/gate-draft-1.log`), which is `## Triage notes` choice 3's reason;
  - `round_close.prospective_replan_errors`, the call the gate's replan reader makes, returns `[]`. The same `resume` run in-process over the staged bytes (`r3-plan/runs/prospective-resume.json`) prints `phase` `implement`, `next_action` `admitted target-IV replan: first attempt of the new guide`, `next_attempt` 3, `spent_rounds` 2 of `round_bound` 5, `budget_state` `available`, `launch_admitted` false, `open_target_ivs` empty and `stop_reason` null, and its `guide_chain` links this guide to the first guide through `source_verification`, the 0006 head;
  - `python3 tools/round_evidence.py plan-admission --root . --guide docs/impl-guides/operator-findings-20261207-1741-debloat-rare-mechanisms-impl-guide-20261208-0028.md --wave 1` exits 0 with `{"agents":["Agent 1"],"refusals":[],"schema":"guide-plan-admission-v1","wave":1}`, and the form with `--cards IMPL-1,IMPL-2` prints the same. The form `prepare` uses adds `--verification` and consults the phase oracle: over the staged guide it refuses, exit 1, `resume/committed-artifact: … is unavailable at 4c16a719…`, which this guide's own commit lifts;
  - `python3 references/finding_guard.py check --root . --base HEAD` exits 0, and `open` with this guide staged still reads `open findings: 80 / 2016`, listing `IV-01` planned by `IMPL-1` and `IV-02` by `IMPL-2`, each `not attempted`;
  - `wave_driver.final_readings`, the runner `close-round --final` uses, run over this guide in a disposable clone of the guide base with no card selection (`r3-plan/runs/final-readings-dry-run.json`), records nine rows in 5.8 s, each exit 0: IMPL-1's `15 True`, `15 False`, `15 False`, `0` and `(no stdout; exit 0)`, its target; IMPL-2's `4323000 4238968 4324000`, `4323000 4238968 1.0198`, `0` and `0`, and `(no stdout; exit 0)`, its base values before the edit. The clone reads no change afterwards beyond the copied guide.
- **Version.** The toolkit reads `16.12.76` from `version.txt` at the guide base, and that is the version recorded above.
- **Whole-tree baseline.** `Ran 6828 tests in 695.2s across 183 modules (0 failed)`: `python3 tools/concurrent_test_run.py` at `543c0cfedf9bdc280b4cb8e5928a64b01f670208` on this host, the round-2 final close (log `/Users/botmateusz/workspaces/claude/claude-skills/.plumbrule/tmp.noindex/waves/dbl-r2-w3/close-round/full-gate.log`, SHA-256 `5d59c38bd2ba4cda097be7a62a7f61dc07259dbcd7062d67e78680e23d4edeb7`, the same bytes the 0006 head re-hashed; failing-records block empty). `~/.local/state/plumbrule/gate-timings.jsonl` holds its 183 module rows at `jobs` 18 and depth `full`, 6,828 tests, every `returncode` 0. `python3 tools/round_evidence.py gate-reuse --root . --measured 543c0cfedf9bdc280b4cb8e5928a64b01f670208 --head HEAD` exits 1 with `"reusable": false`: the ledger and its `open-refs-2.json` evidence are changed gate inputs (`r3-plan/runs/gate-reuse-543c0cfe.json`). So no run is reused, and the round's own integrated whole-tree run, at its result commit, is its measurement. The round adds, removes and changes no test.

## Triage notes

Decisions this guide relies on, never restated here as decisions:
- `docs/audits/operator-decisions-20261207-1842-debloat-ceiling-margin.md#G-451`: the ceiling is the post-removal `measure_orchestration_code` bytes × 1.02, rounded up to the next 1,000 B, `-(-M*102//100000)*1000`; OP-05's ratio target becomes 1.02–1.03 with the ceiling below 4,420,000 B. IMPL-2 applies it unchanged.
- The first guide's `B-05` (reset the ceiling in the same delivery), `B-07` (no merge to `main`, `./install.sh`, version bump, `CHANGELOG.md` entry or push in this cycle), `B-08` (no passive legacy parser) and `B-09` (measurement repair, `## Effect readings` reuse, `global_gate_resumption`, `parked_cards` / `decision_closures` and `evidence_only` stay untouched). No card touches any of them.
- `E-11`: `impl-guide/SKILL.md` sits under its target with little headroom; no card touches a `SKILL.md`.
- `G-426` (blocker mode) and `G-435` (consumer repositories are read only), the two auto-memory entries `hotfix-blocker-mode` and `consumer-repos-read-only`: no card or reading opens `/Users/botmateusz/workspaces/claude/shortcuts_cheatsheet`.
- `docs/plumbrule/repo-conventions.md` does not exist in this repository. No card creates a module. The vault was not read: this planning stage runs from a Plumbrule stage brief, and the cycle coordinator owns memory.

**Deviations from the sources, with reasons.** None narrows a requirement:
1. **IMPL-1 is record-only.** `IV-01`'s Recommendation is a reader for a bullet of the immutable first guide: the supplement admitted it, the round-2 writer committed it, and the 0006 head applied it with its positive and negative halves. What remains is its closure. The lifecycle's form for a card that closes on its reading, not on new bytes, is the record-only card (`references/review-lifecycle.md`: its own `#### Reading at guide time` re-run returning its target is the evidence, with outcome `verified` and no linked commit). `references/historical-reader-adjudication.md` step 6 gives a direct-only target-IV replan the same card when an independent verification already checked the correction and the reader bytes are unchanged: Scope `Files: none`, and a verifier needing a fresh positive reading at target plus a negative control off target. `IV-01` is no historical adjudication (an ordinary verification emitted it against a dirty card of this guide's chain), so no historical provenance applies, but the card shape is the one step 6 names. The pragmatic-review v166 cycle's replan `docs/impl-guides/pragmatic-review-report-v166-impl-guide-20261205-1044.md` closed a carried Probe-defect IV the same way.
2. **`IV-01`'s negative controls are two mutations, not the emission tree.** The emission commit `e36dcc2f` carries no reader (`python3` exits 2), so it is no off-target tree for the adopted reading. Leads L1 and L2 run the IV's two named mutations — the typed-row route assertion losing ` --target-subset {self.iv}`, and the committed assertion becoming `assertIsNotNone` — each in its own disposable clone, as the 0006 head ran them. L1 reaches the half of the reader that byte-compares statements, L2 the half that checks the one masked statement. This adds readings.
3. **IMPL-2 reads two of the source's values, not one.** `IV-02`'s Read how gives the rule's equality; its Recommendation also keeps "G-451's requirement: a ceiling below 4,420,000 B with ratio between 1.02 and 1.03" and asks to "change nothing else". IMPL-2 therefore also reads OP-05's own Read how for the band and a `git diff --numstat` for the one changed line. This adds readings.
4. **No `## Measurement corrections` section.** That table imports an already-verified correction whose correction card sources the adjudicating IV (`references/measurement-corrections.md`). No card sourcing `IV-01` has verified yet; the first guide's IMPL-2 is verified and not re-carded, and IMPL-1 reads `IV-01`'s own Expected effect.
5. **IMPL-4 is not re-carded.** It stays cumulatively verified: the head abstained on it because its declared scope was unchanged, and `IV-02` (`Source: holistic`) binds no card. IMPL-2 inherits IMPL-4's requirement instead.

The cards inherit their requirements with their cardinality. IMPL-1 inherits the first guide's IMPL-2 pre-write bullet: fifteen tests compared with `95affcb3`, the one committed-row test excluded, one statement of `test_four_kinds_at_once_are_refused_with_one_route` masked and required to start `self.assertIsNone(` over `committed=True`; and OP-02's requirement, that `test_omitted_or_incomplete_subset_refuses_before_any_write` and `test_malformed_and_duplicate_target_arguments_refuse_before_any_write` keep their bytes and pass. IMPL-2 inherits IMPL-4's: one constant in one file equal to G-451's rule over `M` at the round's result commit, below 4,420,000 B with ratio 1.02–1.03, its comment stating the rule and citing OP-05 and G-451 and no measured byte figure.

**Choices the sources left to the planner, taken here and not operator decisions:**
1. **One agent, one wave.** IMPL-1 owns no path. One native writer carries both cards, IMPL-1 first and IMPL-2 last, so the round costs one writer launch and the ceiling is the round's last code edit.
2. **The four wave relations, derived for the pair:**
   - Relation 1: IMPL-2's Definition of Done states a byte count, `M` over `tools/*.py` and `references/*.py`; no sibling rewrites a path there, because IMPL-1 owns none. IMPL-1's states no byte count.
   - Relation 2: no card extends an artifact a sibling creates; no card creates one.
   - Relation 3, derived by running the readers that write the values: `context_budget_rerecord.py check` prints `0 files changed` at the base, and neither card's file reaches a context-budget family (the binding-family command prints `[]` for each). The ceiling's value is recorded nowhere else (`git grep` outside `docs/` finds only the constant's line), and the edit keeps the file's length, so no recorded `M` moves.
   - Relation 4: no card removes anything.
   - No claim conflict: IMPL-1's "No byte" reading names `docs/readings/impl2_prewrite_tests.py`, `tests/test_observation_targets.py` and `tools/round_close.py`, none of which IMPL-2 touches, and IMPL-2's readings read no path IMPL-1 could change. L1 and L2 mutate only their own disposable clones.
3. **Tiers.** IMPL-1 is `standard`: a re-measurement, verification-related work that never goes below `standard`; it repeats no failed or partial attempt (the subject converged in round 2) and creates no mechanism. IMPL-2 is `standard`, the default rung. It meets every `economy` condition — one constant in one file, an exact rule and exact readings, the existing test reads the constant live, no design decision left to the executor — and `economy` is permitted, never required. One agent resolves to one tier, and this repository's plan reader requires each card's tier to equal its agent's (a kept mixed bundle is refused as `card IMPL-2 resolves ('economy', 'default'), but wave 1 agent resolves ('standard', 'default')`). An `economy` IMPL-2 would therefore take a second agent in the same wave, which costs a second writer launch, brief, worktree, receipt and collection for a one-line edit. So both cards stay with one `standard` agent. The earlier card on IMPL-2's subject, IMPL-4, recorded `verified`, not `failed` or `partial`, so nothing buys `high`, and severity selects no tier.
4. **Scope floor, derived.** The IV table carries no `Area` column. `IV-01`'s Location names `docs/readings/impl2_prewrite_tests.py`, committed by the round-2 writer and unchanged; IMPL-1 is record-only with `Files: none`, which the floor reader skips by rule, and its readings read that file. `IV-02`'s Location names `tools/skill_payload_budget.py`'s `ORCHESTRATION_CODE_CAP_BYTES`, IMPL-2's one file. No tracked `tests/*.py` module asserts that file's bytes or the constant's value, so no test file joins the Scope.
5. **Gate reader.** No card scopes a `markdown-*` reader module, so no card carries `**Gate reader:**`.
6. **Pinned text.** No card changes a refusal, so no Scope carries a `- Pinned text:` line.
7. **Corpus sweeps.** No declared `corpus-sweep` reads `tools/skill_payload_budget.py`: their subjects are `*/SKILL.md`, `references/*.md` and lifecycle documents, so no sweep module is owed a Definition-of-Done line.
8. **No release step.** This guide changes none of `version.txt`, `CHANGELOG.md` and `CLAUDE.md` (`B-07`).

Source assumptions carried into the cards:
- The singular classes hold (`## Subject history and triage`).
- The bytes each reading reads are those the head verified (`## Planning base and evidence`, Base).

## Open at planning

- The coordinator commits this guide and prepares its wave only with no other wave, close-round or protected owner in flight, and no commit lands between the wave's cut and its close. If a commit changes `tools/*.py`, `references/*.py`, `docs/readings/impl2_prewrite_tests.py` or `tests/test_observation_targets.py` before the wave is prepared, the writer starts from the then-current HEAD, re-runs every reading of both cards and derives the ceiling from the bytes there; a reading of IMPL-1 off its target is reported `blocked — not at target`, and no byte is written for it.
- This guide's first dispatch is fed by its replan source (`references/execution-cost-controls.md`). Its execution budget names `"feedback"` as `docs/impl-guides/operator-findings-20261207-1741-debloat-rare-mechanisms-impl-guide-20261207-1815-verify-report-20261208-0006.md`, `"kind"` `planned` and `"cycle"` 0, and `prepare` passes `--verification` with the same path and `--cards IMPL-1,IMPL-2`. Its implementation report records `Previous verification-chain head` `none` and that report as its `Verification feedback`.
- **One writer, a record-only card and a one-line commit.** Agent 1 reports IMPL-1 with the status line `IMPL-1: OK — measure-only`, nothing after it, and delivers no path for it; the integrator records IMPL-1's Commit cell as `none — record-only`. IMPL-2 is the agent's one commit, one line of `tools/skill_payload_budget.py`. IMPL-1's `#### Context` opens with the record-only mark, so the no-writer-commit stop counts no owner for it.
- **For Mateusz, not blocking this round: the default proposals.** Both IVs are `Reach: pipeline`, which Step 1 item 6 proposes as decision rows routing each to the next release's source report, `Revisit when` that release. Unconfirmed, both are carded here, and the planner recommends carding: IMPL-1 costs readings and no byte, IMPL-2 one constant, and each closes its ref inside this package. A confirmed row before the wave would drop a card, and that goes through a decision report and a new admission, never through the writer.
- **The ceiling at the final integration.** Neither card touches a mandatory-path file, so the final close's `context` step should print `context budget: apply OK; 0 files changed`, and a context re-record writes no `tools/*.py` or `references/*.py` byte in any case. If an integration repair changes `tools/*.py` or `references/*.py` bytes after Agent 1's commit, the integration owner re-derives the constant by G-451's rule over the bytes at the final integration commit before committing it (`tools/skill_payload_budget.py` is in Agent 1's files cell, so inside the integration boundary), and `close-round --final` reads IMPL-2's readings at that commit.
- **No class rows are owed.** Both IVs declare `Class: singular`, so the implementation report owes no `## Class sweeps` row, and the verification owes no `## Class negative controls` row. Every `IV-nn` the verifier emits still declares its class and its `First found by:` clause before `Reach:`.
- **For Business-verify, not blocking this round.**
  - BC-5: after IMPL-2, `OP-05`'s reading prints a ratio inside G-451's band and the ceiling equals the answered rule's value; `python3 tools/skill_payload_budget.py` exits 0.
  - BC-7: its How-to-verify cell names the first guide's IMPL-2 pre-write reading as written, which is the reader `IV-01` adjudicated and prints `15 False` on every tree where that card's step 3 is done; the adopted reading, `python3 docs/readings/impl2_prewrite_tests.py`, prints `15 True`. Under `references/measurement-corrections.md` the independently checked correction takes precedence over the rejected instruction, never over the requirement. The Goal doc is immutable; how the closing session records BC-7's first reading is the coordinator's to state.
  - BC-10: the round adds, removes and changes no test, so the run of record keeps round 2's 6,828 tests across 183 modules.
- **No writer runs the whole suite.** The whole-tree gate runs every module. A timeout or an error under host load is no card's failure: the gate owner reruns the whole-tree gate under the host lock on a quiet host and records the load beside the rerun.
- **The closing outcome.** Once this guide's verification leaves the cycle cumulatively clean, the closing outcome accounts for `docs/audits/operator-findings-20261207-1741-debloat-rare-mechanisms.md` (`OP-01` to `OP-05`) against the one closing verification-chain head, in a fresh session. Business-verify then reads the Goal doc's BC-1 to BC-11.
- Keep `r3-plan/` in the cycle's evidence root until the closing outcome is committed; it holds this guide's planning evidence.

Outside this guide's scope, and named so their absence is not read as completion:
- the other 78 refs `finding_guard.py open` lists at the guide base, `docs/audits/operator-findings-20261005-2313-recovery-partial-source-eligibility.md#OP-01` and `#OP-02` among them (their subject is the recovery route the first guide's IMPL-1 removed; closing them needs an operator decision row, which this guide does not propose);
- `impl-guide/SKILL.md`'s 109 B of target headroom, which `python3 tools/skill_payload_budget.py` warns about and no card here changes;
- the round-2 report's and the 0006 head's suggested `CLAUDE.md` clarifications, which `B-07` keeps with the operator;
- any byte of `references/`, a `SKILL.md`, `CLAUDE.md`, any test module, any fixture, `version.txt`, `CHANGELOG.md`, the Goal doc or any committed lifecycle artifact.

## Requirement trace

| Source | Production caller and owner | Observable | Integration owner |
|---|---|---|---|
| `docs/impl-guides/operator-findings-20261207-1741-debloat-rare-mechanisms-impl-guide-20261207-1815-verify-report-20261207-2249.md#IV-01` | `observe` in `tools/round_close.py` refuses an omitted, incomplete, malformed or duplicate target subset before any write (`_validate_observation_targets`, `target_subset_route`), pinned by the seventeen tests of `tests/test_observation_targets.py`; `docs/readings/impl2_prewrite_tests.py` compares fifteen of them with `95affcb3`. Unchanged since the 0006 head verified IMPL-2. IMPL-1, Agent 1, record-only | the source reading; leads L1 and L2, its negative controls off target; the module run | Orchestrator integration owner, whose final close runs the reading, L1, L2 and the module in its clean clone; the verifier re-measures them |
| `docs/impl-guides/operator-findings-20261207-1741-debloat-rare-mechanisms-impl-guide-20261207-1815-verify-report-20261208-0006.md#IV-02` | `main()` of `tools/skill_payload_budget.py` compares `measure_orchestration_code(root)` with `ORCHESTRATION_CODE_CAP_BYTES` and exits 1 on a breach; it runs as `python3 tools/skill_payload_budget.py` in the published quality block, the dispatcher's `toolkit` gate and the final close's quality gates. IMPL-2, Agent 1, writes the constant | the source reading; `OP-05`'s reading; the budget gate's exit; the one-line diff | Orchestrator integration owner, who re-derives the constant after any later `tools/*.py` or `references/*.py` byte change and whose final close runs the readings; the verifier re-measures them |

No leg is outside the cards' readings or the final close. IMPL-1's write leg does not apply: it writes no byte, so its observable is read over the bytes the head verified, and the entry, call site and read legs are the ones the trace names. IMPL-2's write leg is the constant itself, and its read leg is the gate every published block runs.

## Cards

### IMPL-1: record-only re-measurement of IV-01 — IMPL-2's pre-write tests read `15 True` through the committed adjudicated reader at unchanged bytes, and `15 False` when either assertion the reader guards is changed

**Source:** `docs/impl-guides/operator-findings-20261207-1741-debloat-rare-mechanisms-impl-guide-20261207-1815-verify-report-20261207-2249.md#IV-01`
**Severity/Priority:** ⚠️ med.
**Workstream:** A — the target IVs
**Wave:** 1
**Reasoning tier:** standard
**Critical business path:** none — this repository's record declares no running application (`docs/plumbrule/critical-paths.md`)
**Test baseline:** `Ran 6828 tests in 695.2s across 183 modules (0 failed)`, `python3 tools/concurrent_test_run.py`, measured at `543c0cfedf9bdc280b4cb8e5928a64b01f670208` on this host, the round-2 final close. `gate-reuse` refuses it at the guide base, so the round's own integrated whole-tree run, at its result commit, is its measurement. modules: `tests.test_observation_targets` 10.2 s (17 tests). Read from `~/.local/state/plumbrule/gate-timings.jsonl` at `jobs` 18; the seconds figure is retained only to size the run.

#### Context

**Record-only.** The reading is at target over unchanged bytes: record it and change nothing.

`IV-01` was emitted by the round-1 verification against the first guide's IMPL-2, held at `partial` on its "Pre-write validation tests unchanged" bullet: that bullet byte-compares fifteen tests of `tests/test_observation_targets.py` with `95affcb3`, while the same card's step 3 changes the fourth body statement of `test_four_kinds_at_once_are_refused_with_one_route`, its committed-route assertion, so no implementation of the card could print `15 True`. The bullet is part of the immutable first guide, so no byte can be written for it. The committed supplement admitted the IV's whole Recommendation as that bullet's reader for repair attempt 2; the round-2 writer committed `docs/readings/impl2_prewrite_tests.py`, and the 0006 head verified IMPL-2 under it and recorded `IV-01` `checked` under `## Repair measurement verification`: `15 True` at target through the adopted reader and through its own stricter whole-function reading, and `15 False` off target under both of the IV's named mutations. The inherited requirement is IMPL-2's bullet with its cardinality, and OP-02's: the pre-write refusals keep their bytes and pass (`## Triage notes`). No byte of the reader, the test module or `tools/round_close.py` changed since the head measured them (`## Planning base and evidence`).

#### Reading at guide time

`docs/impl-guides/operator-findings-20261207-1741-debloat-rare-mechanisms-impl-guide-20261207-1815-verify-report-20261207-2249.md#IV-01` — From the repository root: `python3 docs/readings/impl2_prewrite_tests.py`. The observable is its whole printed line.

Value at emission: no such reader exists at `e36dcc2f` (`python3` exits 2, `can't open file`); IMPL-2's own reading prints `15 False`; a verifier prototype of the adjudicated reader prints `15 True` at `e36dcc2f`, and `15 False` both when the typed-row route assertion loses `--target-subset {self.iv}` and when the committed assertion becomes `assertIsNotNone`

The two lines above are the source cell and its value, verbatim, behind the ref, so `close-round --final` runs the command. Re-run at the guide base `4c16a719`, it prints `15 True`, exit 0 (`r3-plan/runs/`), as the 0006 head read it at `329198ff`. The emission commit carries no reader, so it is no off-target tree for this reading: its negative controls are leads L1 and L2, Definition-of-Done lines below, each run in its own disposable clone with one of the IV's two named mutations applied, and each prints `15 False` at the guide base. Exact reading: the reader's whole printed line, a count and a conjunction, with no substring or regular-expression match reading a value.

#### What to do

1. Change no file. This card owns no path, and the bytes already carry everything the reading reads.
2. Run the source command, leads L1 and L2, the module run and the `git diff --name-only` of the Definition of Done, each in its own invocation from the repository root at the agent's base, and record their printed lines with the base commit. Then report the card with the status line `IMPL-1: OK — measure-only`, nothing after it. A reading off its target leaves the card `blocked — not at target`, naming the reading and its value, and no byte is written. A sandbox that refuses a reading leaves it a pending check through `tools/writer_checks.py`, never a card failure; the final close runs it.

Reuse: `git ls-files docs/readings/impl2_prewrite_tests.py` → hit, the committed reader; `grep -n "def test_four_kinds_at_once_are_refused_with_one_route" tests/test_observation_targets.py` → hit, line 133, the test whose fourth statement the reader masks; `grep -n "def target_subset_route" tools/round_close.py` → hit, line 1867, the route that statement asserts.

#### Scope
- Files: none
- New files: none
- Dependencies: none
- `IV-01`'s Location names `docs/readings/impl2_prewrite_tests.py`, committed by the round-2 writer and unchanged since; this card reads it and owns no path.
- Whole-tree readers: none beyond the round's whole-tree gate; the card changes no byte.

#### Definition of Done
- [ ] **The adopted reading, at target.** reading: `python3 docs/readings/impl2_prewrite_tests.py` prints exactly `15 True` at the round's result commit, exit 0, as at the guide base.
- [ ] **Negative control off target: the typed-row route assertion.** reading: `d=$(mktemp -d) && git clone -q --shared . "$d/c" && cd "$d/c" && python3 -c "import pathlib;p=pathlib.Path('tests/test_observation_targets.py');s=p.read_text(encoding='utf-8');o=' --target-subset {self.op} --target-subset {self.iv}';assert s.count(o)==1;p.write_text(s.replace(o,' --target-subset {self.op}'),encoding='utf-8')" && python3 docs/readings/impl2_prewrite_tests.py` prints exactly `15 False` at the round's result commit, as at the guide base. In its own disposable clone, the typed-row route assertion of `test_four_kinds_at_once_are_refused_with_one_route` loses ` --target-subset {self.iv}`, a statement the reader byte-compares, and the conjunction turns false while the count stays fifteen.
- [ ] **Negative control off target: the committed assertion.** reading: `d=$(mktemp -d) && git clone -q --shared . "$d/c" && cd "$d/c" && python3 -c "import pathlib;p=pathlib.Path('tests/test_observation_targets.py');s=p.read_text(encoding='utf-8');n=chr(10);o='        self.assertIsNone('+n+'            subject.target_subset_route('+n+'                iteration=2,'+n+'                typed=frozenset({self.op}),'+n;assert s.count(o)==1;p.write_text(s.replace(o,o.replace('assertIsNone','assertIsNotNone')),encoding='utf-8')" && python3 docs/readings/impl2_prewrite_tests.py` prints exactly `15 False` at the round's result commit, as at the guide base. In its own disposable clone, the one statement the reader masks becomes `self.assertIsNotNone(`, and the conjunction turns false while the count stays fifteen.
- [ ] **OP-02's requirement, preserved.** reading: `python3 -m unittest tests.test_observation_targets >/dev/null 2>&1; echo $?` prints `0` at the round's result commit, as at the guide base (`Ran 17 tests`, `OK`), its run including `test_omitted_or_incomplete_subset_refuses_before_any_write`, `test_malformed_and_duplicate_target_arguments_refuse_before_any_write` and `test_four_kinds_at_once_are_refused_with_one_route`.
- [ ] **No byte.** reading: `git diff --name-only 4c16a719d9854d3203132e4977db53eaeb7ebc71 HEAD -- docs/readings/impl2_prewrite_tests.py tests/test_observation_targets.py tools/round_close.py` prints nothing at the round's result commit, exit 0, and the card's Commit cell reads `none — record-only`.
- [ ] **Existing tests.** judgment: the existing tests stay green; the round's integrated whole-tree run, at its result commit, is the reading of record.
- [ ] **New tests.** judgment: no new test is owed; the card changes no byte.
- [ ] **Local gate block.** judgment: `CLAUDE.md`'s published quality block passes at the round's result commit, run once by the integration owner.

#### Edge cases
- Each half of the reader is read: L1 changes a statement the reader byte-compares and L2 the one statement it masks, and each prints `15 False`, never `14` or a raised error.
- A tree where either quoted anchor of `test_four_kinds_at_once_are_refused_with_one_route` was rewritten makes L1 or L2 stop on its `assert` and print no `15` line, never a vacuous reading.
- L1 and L2 mutate only their own `mktemp -d` clones: the checkout they run from reads `git status --porcelain` empty afterwards.
- The first guide's IMPL-2 pre-write bullet as written still prints `15 False` at the result commit: it is the reader `IV-01` adjudicated, a bullet of the immutable first guide that no byte of this round changes, and no card here runs it as a reading.

#### Test scenarios
- **Unit:** not testable, and why: the card changes no byte, so no new unit test is owed; the module run is the seventeen existing tests, unchanged.
- **Integration:** at the result commit the source command prints `15 True`; in a disposable clone with either named mutation applied it prints `15 False`.

#### Dependencies
- Blocked by: none
- Blocks: nothing

### IMPL-2: the orchestration-code ceiling re-derived by G-451's rule over the bytes at the round's result commit — `ORCHESTRATION_CODE_CAP_BYTES` in `tools/skill_payload_budget.py` equals `-(-M*102//100000)*1000`, with its comment and every other byte unchanged

**Source:** `docs/impl-guides/operator-findings-20261207-1741-debloat-rare-mechanisms-impl-guide-20261207-1815-verify-report-20261208-0006.md#IV-02`
**Severity/Priority:** 💡 low
**Workstream:** A — the target IVs
**Wave:** 1
**Reasoning tier:** standard
**Critical business path:** none — this repository's record declares no running application (`docs/plumbrule/critical-paths.md`)
**Test baseline:** `Ran 6828 tests in 695.2s across 183 modules (0 failed)`, `python3 tools/concurrent_test_run.py`, measured at `543c0cfedf9bdc280b4cb8e5928a64b01f670208` on this host, the round-2 final close. `gate-reuse` refuses it at the guide base, so the round's own integrated whole-tree run, at its result commit, is its measurement. modules: `tests.test_skill_payload_budget` 0.5 s (32 tests). Read from `~/.local/state/plumbrule/gate-timings.jsonl` at `jobs` 18; the seconds figure is retained only to size the run.

#### Context

The first guide's IMPL-4 set `ORCHESTRATION_CODE_CAP_BYTES = 4_323_000` under `docs/audits/operator-decisions-20261207-1842-debloat-ceiling-margin.md#G-451` for `M` = 4,238,018 B and was verified in round 1. Round 2 changed `tools/round_close.py` (IMPL-3's `_refuse_scoped_outcomes`, +950 B), so `M` is 4,238,968 B at the guide base, the rule gives 4,324,000 B and OP-05's reading prints ratio `1.0198`, below the band G-451 approved. `IV-02` asks for the rule once more, over the bytes at the round's result commit, with the comment kept and nothing else changed. The comment above the constant already states the rule and cites OP-05 and G-451, and names no measured byte figure: its one number with a unit, `1,000 B`, is the rule's rounding step. `4_323_000` and `4_324_000` have the same length, so the edit leaves `M` unchanged and one derivation is a fixed point (`## Planning base and evidence`, stand-in S1). `tests/test_skill_payload_budget.py` pins no literal: it reads live bytes at or under the constant and a breach at live bytes minus one, so no test changes.

#### Reading at guide time

`docs/impl-guides/operator-findings-20261207-1741-debloat-rare-mechanisms-impl-guide-20261207-1815-verify-report-20261208-0006.md#IV-02` — Read how: `python3 -c "import sys,pathlib as P;sys.path.insert(0,'.');from tools import skill_payload_budget as b;x=b.measure_orchestration_code(P.Path('.').resolve());print(b.ORCHESTRATION_CODE_CAP_BYTES,x,-(-x*102//100000)*1000)"` — from the toolkit root

Value at emission: `4323000 4238968 4324000` at `329198ff1878b7c23db42f5ee501f3e78ce5d790`; target: the first integer equals the third

The two lines above are the source cell and its value, verbatim, behind the ref and a `Read how:` label, so `close-round --final` runs the command; it reads `ORCHESTRATION_CODE_CAP_BYTES` and `measure_orchestration_code` of `tools/skill_payload_budget.py`. Re-run at the guide base `4c16a719`, it prints `4323000 4238968 4324000`, exit 0, the value at emission: the base is off target. In a disposable clone with the repair applied (stand-in S1) it prints `4324000 4238968 4324000`, on target, and with the repair reverted it prints the value at emission again. Exact reading: three printed integers, with no substring or regular-expression match reading a value.

#### What to do

1. After IMPL-1's readings, which change no byte, measure `M` at the agent's base with `measure_orchestration_code` over the clean checkout: the source command's second integer.
2. Set `ORCHESTRATION_CODE_CAP_BYTES` in `tools/skill_payload_budget.py` to G-451's rule over that `M`, computed in integers as `-(-M*102//100000)*1000` (the source command's third integer, 4,324,000 for `M` = 4,238,968 at the guide base), in the file's existing `4_xxx_000` digit grouping. Keep the comment above it byte for byte: it states the rule and cites OP-05 and G-451, not a measured byte figure, so the measurement does not move with it. Change nothing else.
3. Re-run the source command after the edit; its first integer must equal its third. If `M` moved, derive once more.

Reuse: `grep -n "def measure_orchestration_code" tools/skill_payload_budget.py` → hit, line 214, the measurement; `grep -n "^ORCHESTRATION_CODE_CAP_BYTES" tools/skill_payload_budget.py` → hit, line 164, the constant; `grep -n "def test_orchestration_code_cap_measures_and_enforces_zero_net_growth" tests/test_skill_payload_budget.py` → hit, line 595, the test that reads it live.

A check your sandbox refuses is a pending check through `tools/writer_checks.py`, never a card failure.

#### Scope
- Files: `tools/skill_payload_budget.py`
- New files: none
- Dependencies: none
- `IV-02`'s Location names this file's `ORCHESTRATION_CODE_CAP_BYTES`. No tracked test asserts the file's bytes or the constant's value, so no test file changes.
- Whole-tree readers this change reaches, run by name: `tests.test_skill_payload_budget`.

#### Definition of Done
- [ ] **At target: the rule holds exactly.** reading: `python3 -c "import sys,pathlib as P;sys.path.insert(0,'.');from tools import skill_payload_budget as b;x=b.measure_orchestration_code(P.Path('.').resolve());print(b.ORCHESTRATION_CODE_CAP_BYTES,x,-(-x*102//100000)*1000)"` prints three integers whose first equals its third at the round's result commit; the guide base prints `4323000 4238968 4324000`.
- [ ] **G-451's band.** reading: `python3 -c "import sys,pathlib as P;sys.path.insert(0,'.');from tools import skill_payload_budget as b;x=b.measure_orchestration_code(P.Path('.').resolve());print(b.ORCHESTRATION_CODE_CAP_BYTES,x,round(b.ORCHESTRATION_CODE_CAP_BYTES/x,4))"` prints the ceiling, the measured bytes and their ratio at the round's result commit, the ceiling below `4420000` and the ratio between `1.02` and `1.03`; the guide base prints `4323000 4238968 1.0198`.
- [ ] **The budget gate passes.** reading: `python3 tools/skill_payload_budget.py >/dev/null 2>&1; echo $?; python3 -m unittest tests.test_skill_payload_budget >/dev/null 2>&1; echo $?` prints `0` and `0` at the round's result commit, as at the guide base.
- [ ] **One line changed, the constant's.** reading: `git diff --numstat 4c16a719d9854d3203132e4977db53eaeb7ebc71 HEAD -- tools/skill_payload_budget.py` prints `1`, `1` and `tools/skill_payload_budget.py`, tab-separated, at the round's result commit; the guide base prints nothing. With the first reading's equality, the one changed line is the constant's, so its comment keeps every byte and cites no measured byte figure.
- [ ] **Existing tests.** judgment: the round's integrated whole-tree run, at its result commit, is the reading of record.
- [ ] **New tests.** judgment: none owed; `test_orchestration_code_cap_measures_and_enforces_zero_net_growth` reads the constant live.
- [ ] **Lint and types.** judgment: `python3 -m ruff format --check`, `python3 -m ruff check` and `python3 -m mypy` exit 0.
- [ ] **Local gate block.** judgment: `CLAUDE.md`'s published quality block passes at the round's result commit, run once by the integration owner.

#### Edge cases
- A change to `tools/*.py` or `references/*.py` bytes after Agent 1's commit and before the round's final commit, an integration repair included, repeats the derivation before that final commit; the integration owner owns it, inside its boundary through Agent 1's files cell, and the final close reads this card's readings at the final integration commit.
- A constant one rule-step off (`4_323_000` or `4_325_000` at `M` = 4,238,968) leaves the first reading's first and third integers unequal.
- A comment edit beside the constant moves the `--numstat` reading to `2`, `2` or more.
- With the ceiling at the rule's value, one byte more than the ceiling makes `python3 tools/skill_payload_budget.py` exit 1 with `orchestration cap breach:`.

#### Test scenarios
- **Unit:** not testable beyond the existing test, and why: `test_orchestration_code_cap_measures_and_enforces_zero_net_growth` already fails when live bytes exceed the constant and when the constant drops below them.
- **Integration:** the first reading's equality at the final integration commit is the integration check; a constant one rule-step off breaks it.

#### Dependencies
- Blocked by: none
- Blocks: nothing

## Goal package

The Goal package is reused, not written. The Goal doc, `docs/impl-guides/operator-findings-20261207-1741-debloat-rare-mechanisms-impl-guide-20261207-1815-goal.md` (19,821 B, SHA-256 `48aa2031b1c6140177b9a2e9a129ad82a8003877c6b6a53668a6adb0c384ac8f`), and the parent plan (32,875 B, SHA-256 `f60693a2936336fd6f43dbd65f7bb4a5d6398f6eff777b47b90448e11349a29b`) carry the same five values as the first guide, its two implementation reports and its two verification reports: Goal doc, First guide, Parent cycle, Severity floor `low` and Start profile `default`, with Round bound 5 and 2 rounds spent. Both came in with the package commit `93b7adef`. The parent `run` keeps driving its condition through the direct phase driver. It is not re-emitted here, and its `--runtime-profile` suffix stays empty, because the Start profile is `default`.

## Execution plan

**Internal redispatch limit:** 1

Resolve runtime and workspace mode per `references/runtime-execution.md`. Compose by ownership and dependencies first, and split by tier/profile only when the launch call requires it. All waves remain inside this guide's initial `/start-impl` attempt and do not consume `delivery_round`. That attempt's fresh verify completes one round, round 3 of this cycle; a dirty exact repair starts the next one. Each agent owns its listed files, and no agent line carries a tier range.

Wave 1 is the only wave, and its one agent is a native Claude writer, as in rounds 1 and 2. IMPL-1 is record-only and owns no path, so the agent's files are IMPL-2's. The agent runs IMPL-1 first and IMPL-2 last, so the ceiling is derived after every other change of the round (`## Triage notes`, choices 1 and 2). No card needs an operator answer before the wave is prepared. No commit lands between the wave's cut and its close.

### Guide execution wave 1 (parallel)
- **Agent 1 — Workstream A: the target IVs** — IMPL-1, IMPL-2 — files: `tools/skill_payload_budget.py` — complexity: S — reasoning: standard

Both cards are `standard`, so the wave keeps no mixed bundle (`## Triage notes`, choice 3).

| Guide execution wave | Agents | Cards | Complexity | Reasoning | Start profile | Dependencies | Target repository | Fast lane | Wave lane | Full lane |
|---|---|---|---|---|---|---|---|---|---|---|
| 1 | 1 | 2 | S | standard | default | none | `/Users/botmateusz/workspaces/claude/claude-skills-debloat` | `full — no shallower recall admission` | `full — no shallower recall admission` | `python3 tools/concurrent_test_run.py` |

The lane cells are this repository's declaration (`references/gate-depth.md`, `tools/gate_depth.py`): no gate point defaults to a shallower depth, and no recall comparison has admitted a `fast` or `wave` selection, so both read `full`.

Worker targeted commands are the cards' own readings. Each reading runs in its own invocation, and each test module in its own process. Concretely, for Agent 1:
- IMPL-1: the source command, leads L1 and L2, the module run and the `git diff --name-only` of its Definition of Done;
- IMPL-2: the source command before and after the edit, `OP-05`'s reading, the budget-gate reading, the `git diff --numstat` of its Definition of Done, and `python3 -m ruff format --check tools/skill_payload_budget.py`, `python3 -m ruff check tools/skill_payload_budget.py` and `python3 -m mypy`.

Not in a worker: the whole suite; `python3 tools/context_budget_rerecord.py apply` in any form; `./install.sh`; any change to `version.txt` or `CHANGELOG.md`; any other repository, the consumer included; a real `agy`, `claude` or `codex`; any read or write under `~/.gemini`; any push or remote call.

Run every reading from the repository root under the skills-runtime venv interpreter first on `PATH`, with `PYTHONPATH` and `VIRTUAL_ENV` unset, as `scripts/env.sh` sets them, and with `TMPDIR` outside every Git repository. If a sandbox cannot run one, it is a pending check, and the final close runs it.

Runs and integration:
- The coordinator names the records root, run IDs and executor flags at `prepare`; this guide fixes none. The cycle's evidence root is `/Users/botmateusz/workspaces/claude/claude-skills-debloat/.plumbrule/tmp.noindex/evidence/debloat-20261207/`.
- **Blocker mode** (`G-426`). Before the wave, the final close or the verifier, check whether a hotfix is in flight; while one is, start none of them.
- Wave 1 is prepared with `--cards IMPL-1,IMPL-2`, `--verification docs/impl-guides/operator-findings-20261207-1741-debloat-rare-mechanisms-impl-guide-20261207-1815-verify-report-20261208-0006.md` and an `--execution-budget` naming `{"record":"docs/cycle-state/review-cycle-delivery-20261207-1750-ledger-20261207-1843.md","feedback":"docs/impl-guides/operator-findings-20261207-1741-debloat-rare-mechanisms-impl-guide-20261207-1815-verify-report-20261208-0006.md","kind":"planned","cycle":0,"dispatch":"<the run id>"}`, and closed by `close-round 1 <the run id> --final`, under the integration owner that `close-round` records.
- No context re-record is expected: no recorded value moves (`## Triage notes`, choice 2), so the final close's `context` step prints `context budget: apply OK; 0 files changed`, its `commit` step has nothing of its own to land, and one final close suffices. If it prints anything else, that is a deviation, re-recorded by `CLAUDE.md`'s two-pass route before the whole-tree gate.
- The ceiling is checked at the final integration commit, as `## Open at planning` states: any later `tools/*.py` or `references/*.py` byte change repeats IMPL-2's derivation before the final commit.
- Whole-tree gate. The final close's `full-gate` is the round's integrated whole-tree run, once, at the round's final integration commit, with the layout-differential lane included. It runs under the host gate lock on a quiet host, with `/usr/local/opt/node@22/bin` first on `PATH`.
- Final readings. `close-round --final` runs the cards' readings in its clean clone: each card's source command and every Definition-of-Done `reading:` of both cards.
- Before the verifier. With no wave, gate or protected owner in flight, the protected verifier launches with explicit model and effort after `protected_runtime_record.py --preflight` reads `ready`. Besides the cards' readings, it runs L1 and L2, `IV-01`'s negative controls off target, read-only and in its own scratch clones, and it may re-run the planner's `r3-plan/` leads, stand-in S1 included. Its `IV-` rows carry `Class:` and the `First found by:` clause.
- Closing outcome, at the closing verification-chain head. The one root is accounted for in a fresh session. Business-verify then reads the Goal doc's BC-1 to BC-11.

## Handoff
- Source: `docs/impl-guides/operator-findings-20261207-1741-debloat-rare-mechanisms-impl-guide-20261207-1815-verify-report-20261208-0006.md`
- Scope: `docs/impl-guides/operator-findings-20261207-1741-debloat-rare-mechanisms-impl-guide-20261207-1815-verify-report-20261207-2249.md#IV-01`, `docs/impl-guides/operator-findings-20261207-1741-debloat-rare-mechanisms-impl-guide-20261207-1815-verify-report-20261208-0006.md#IV-02`
- State: `planned`
- Evidence: `uncommitted`; planned at `4c16a719d9854d3203132e4977db53eaeb7ebc71`, where every planning reading ran. Its staged gate, plan admission and in-process resume admission ran on this guide staged in this worktree (`## Planning base and evidence`)
- Next: `/start-impl docs/impl-guides/operator-findings-20261207-1741-debloat-rare-mechanisms-impl-guide-20261208-0028.md`
