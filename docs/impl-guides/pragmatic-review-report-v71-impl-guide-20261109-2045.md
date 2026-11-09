# Implementation guide — 16.12.8: a directory in a card Scope names no file, and a verifier re-measures only previously verified cards outside the attempted set (pragmatic reviews v71 and v72)

**Toolkit version:** 16.12.7
**Source:** `docs/audits/pragmatic-review-report-v71.md`, `docs/audits/pragmatic-review-report-v72.md`
**Generated:** 2026-11-09 21:15 CET
**Severity filter:** low
**Start profile:** default
**Goal doc:** `docs/impl-guides/pragmatic-review-report-v71-impl-guide-20261109-2045-goal.md`
**First guide:** `docs/impl-guides/pragmatic-review-report-v71-impl-guide-20261109-2045.md`
**Parent cycle:** `docs/impl-guides/review-cycle-delivery-20261109-2045.md`
**Acceptance sweep:** none

## Subject history and triage

This guide plans the 16.12.8 delivery. It covers two sources, in this root order:
- `docs/audits/pragmatic-review-report-v71.md`: `CR-01` (❌ crit.);
- `docs/audits/pragmatic-review-report-v72.md`: `CR-01` (❌ crit.).

`docs/audits/operator-decisions-20261109-2033-v71-v72-join-16128.md#G-203` admits both reviews into this one 16.12.8 guide, both findings carded, delivered, verified and released with closing outcomes. v71 `CR-01` takes the guide route after its refused inline attempt, and v72 `CR-01` joins because it changes two files, beyond the inline bound. The register is committed at the planning base.

The package stamp `2045` is the coordinator's run identity, shared with the parent cycle plan, which the coordinator writes after this guide. It is not a clock reading. This planner wrote this guide on 2026-11-09 from 20:45 CET.

The severity filter is `low`, the floor the coordinator set for this package. Both findings clear it, and each gets one card:
- IMPL-1 plans v71 `CR-01`;
- IMPL-2 plans v72 `CR-01`.

`python3 references/finding_guard.py open --root .` at the planning base lists 58 refs of 1,732 findings. The two findings of the two sources are two of them, each `unplanned` with `no guide`. None of the other 56 is a recurrence of a carded subject. Each of the 56 rows was read from its own report and matched case-insensitively against each subject's keywords:
- for v71 `CR-01`, `no_writer_commit`, `no writer commit`, `writer commit`, `measure-only`, `measure only`, `card_scope_paths`, `trailing slash`, `directory`, `file owner`, `owner`, `--final`, `close-round` and `blocked`;
- for v72 `CR-01`, `re-measur`, `remeasur`, `parked`, `not checked`, `accept_verification`, `invalid_remeasured`, `abstain`, `repair selection`, `most recently committed` and `selective`.

As a control, the scan finds each of the two new rows under its own keywords. Over the 56 rows it matched 14 rows, and none is on a carded subject:
- `owner`, `directory` or `blocked` matched twelve rows in other senses: scratch workspaces and probe runners (`docs/audits/code-review-report-v13.md#CR-11`, `docs/audits/latest-changes-review-20260816-2146.md#LCR-15`, `docs/audits/operator-findings-20261006-1112-probe-external-temporary-storage.md#OP-01` and `#OP-02`, `docs/impl-guides/code-review-report-v11-impl-guide-20260804-1951-verify-report-20260804-2256-impl-guide-20260804-2305-verify-report-20260805-0116.md#IV-14`, `docs/impl-guides/operator-findings-20260805-0802-impl-guide-20260805-0805-verify-report-20260805-1024.md#IV-13`), `collect`'s ownership boundary and writer union (`docs/audits/operator-findings-20260907-2340-round-16-package.md#OP-04`, `docs/audits/outcome-review-operator-findings-20261019-0412-delegation-readiness-and-cost-20261021-0338.md#EFF-03` and `#EFF-04`, `docs/impl-guides/merged-review-v6-impl-guide-20260903-2234-verify-report-20260904-0305.md#IV-08`), and the terminal owner (`docs/audits/operator-findings-20261008-1208-eff-branch-terminal-stop.md#OP-01` and `#OP-02`). None reads `no_writer_commit` or a card Scope.
- `re-measur` matched two rows in other senses: `docs/audits/outcome-review-operator-findings-20260908-2230-round-25-package-20260910-0746.md#EFF-01` (re-measuring an already repaired reader) and `docs/impl-guides/code-review-report-v11-impl-guide-20260804-1951-verify-report-20260804-2256-impl-guide-20260804-2305-verify-report-20260805-0116.md#IV-17` (re-measuring a launcher set). Neither names the verifier's selection of cards.

Before it became a card, each subject's lineage was walked through the finding rows in `docs/audits/` and `docs/impl-guides/` that name its mechanism, open or closed, and through `git log -S` on its text. No subject has an attempted cycle, so the convergence gate does not fire. No prior cycle was a paperwork cycle, so the paperwork gate does not fire either:
- v71 `CR-01`, the no-writer-commit stop reading a directory Scope entry as file ownership. `docs/audits/operator-findings-20261013-0618-delivery-overhead-cuts.md#OP-07` asked for the stop. It was carded as `docs/impl-guides/operator-findings-20261013-0618-delivery-overhead-cuts-impl-guide-20261013-0625.md#IMPL-7` and closed `verified` by `…-impl-guide-20261013-0625-verify-report-20261013-1046.md`: a converged cycle that changed `tools/wave_driver.py` and its tests. `docs/audits/pragmatic-review-report-v57.md#CR-01` narrowed it to `--final`. It was carded as `docs/impl-guides/pragmatic-review-report-v53-impl-guide-20261104-1215.md#IMPL-7`, closed `verified` by `…-impl-guide-20261104-1215-verify-report-20261105-0005.md`, and its closing outcome read `achieved` (`3f033d81`): converged, changing `tools/wave_driver.py`, its tests and `start-impl/SKILL.md`. Neither cycle named a directory entry. Two other lifecycle rows name the predicate only as context: `docs/audits/operator-findings-20261019-0412-delegation-readiness-and-cost.md#OP-31` (plan admission of a zero-file agent line, which the predicate already admits) and evidence row E-07 of `docs/audits/operator-findings-20261103-1143-unadmitted-writer-recovery.md`. Neither carded the directory reading. v71's own inline repair was refused by the targeted gate before any commit (G-203's context), so no card ran: not attempted. Attempted cycles: 0.
- v72 `CR-01`, the re-measure sentence's "not `verified`" clause. `git log -S"Re-measure a card when it is not"` over both skills prints one commit, `1ef3a0d1` (2026-08-06): the sentence was carded as `docs/impl-guides/operator-findings-20260806-1300-impl-guide-20260806-1517.md#IMPL-8` (one scope for a re-measurement pass, with the regression sweep exempted; Source `docs/audits/operator-findings-20260806-1433.md#OP-01`), which also added `ReMeasurementScopeGuardTests`, and closed `verified` by `…-impl-guide-20260806-1517-verify-report-20260806-1948.md`. That converged cycle met its own finding, before R6 parking and before `a72fa4a1` (2026-09-24) gave the contract its verified-only re-measured set, so it was no attempt at this divergence. `05e6d92b` (2026-08-30) re-wrapped the `impl-verify` copy onto one physical line, with no finding. No cycle carded the divergence. Attempted cycles: 0.

This guide proposes nothing `rejected`, `discharged` or `landed` and writes no decision row. The decisions it relies on are listed in `## Triage notes`. No card waits for an operator decision.

Mateusz's standing direction is "Bez efektu produkcyjnego nie ma zmiany". Each card's Definition of Done therefore ends in a production effect:
- IMPL-1's is twofold. v71's own reading runs the new test of the shipped `no_writer_commit` over the launch fixture with two directory-only cards. A replay then runs the shipped `no_writer_commit` over the consumer's wave-9 shape exactly as v71's R1 and R2 record it: one agent, `Agent 9`, carrying `IMPL-9`; the guide card `IMPL-09` whose Scope names only `docs/impl-guides/`; one capture with no produced entry. It prints `True True` at the planning base and `False True` with this card. The consumer's own wave-9 files are not read: this delivery never reads the consumer's repository or records, so the replay reads the shape v71 recorded instead.
- IMPL-2's is v72's own reading, the clause count in the two skills: `impl-verify/SKILL.md:1` and `review-cycle/SKILL.md:1` at the planning base, `:0` and `:0` with this card. A whitespace-normalised count beside it catches a phrase a re-wrap splits across two lines.

Each card's new tests that revert-check the fix fail against the planning base. So reverting either card's fix turns named tests red. One boundary passes at the planning base too and fails under a named mutation recorded in IMPL-1's Reading: a directory-only writer that committed still lifts the stop.

Planning base and evidence:
- The planning base is `943dc0e559703d67f622d528f668d7413d794393`, the G-203 register commit. Every planning reading of this guide ran there, in clones under `/Users/botmateusz/workspaces/claude/claude-skills/.plumbrule/tmp.noindex/evidence/c24-16128-20261109/v16128-plan/`. `clone` is the staged-gate clone, left in place. `probe`, a second clone of the same base, holds in its working tree the state the cards' planning readings ran against: IMPL-1's form of the fix with both of its tests, and IMPL-2's sentence and test edits (`git diff --stat` there reads 5 files, +81/−13). It is planning evidence, not a deliverable, and every reading it gave is recorded in the card that owns it, with its command, so a verifier re-runs it. The toolkit read `16.12.7` from `version.txt`, and that is the version recorded above.
- The reviewers' trees match the planning base where the cards read them. v71 measured at `1f09dc68` and v72 at `8fa4f8ad`. `git diff --quiet 1f09dc68 943dc0e5 -- tools tests references impl-verify review-cycle start-impl` exits 0, and so does the same command from `8fa4f8ad`. Since `1f09dc68` only the two reviews and the G-203 register were added.
- The v71 prototype is evidence for planning, not a deliverable: `/Users/botmateusz/workspaces/claude/claude-skills/.plumbrule/tmp.noindex/evidence/c24-16128-20261109/v16128-plan/v71-fix.patch`, SHA-256 `9cf91f69dc8cc77c8a3103a174a050a264a60b5154d41e8123a7bcf71c10a585`. `git apply --check` exits 0 at the planning base, and `git apply --numstat` reads `tests/test_wave_driver.py` +18/−0 and `tools/wave_driver.py` +2/−1. IMPL-1 keeps its test and replaces its code hunk (`## Triage notes`). v72 has no prototype: IMPL-2 states its exact replacement sentence.
- v71's inline attempt is carried as data, not as a card of this package. The targeted gate refused it only because two modules hit the 1,800 s module bound under load. Alone, both pass: `/Users/botmateusz/workspaces/claude/claude-skills/.plumbrule/tmp.noindex/evidence/c24-16128-20261109/v16128-plan/v71-rerun-timeouts.log` (SHA-256 `65f56648dc5f52308be5f3cddc776b51f22546dc85b3df113a2d8b82ea258c54`) reads `tests.test_outcome_measurement_recovery` 16 tests in 1,708.9 s and `tests.test_report_content_contract_2` 191 tests in 1,695.9 s, `Ran 207 tests in 1708.9s across 2 modules (0 failed)`. In the 16.12.7 release gate the same two modules took 1,054.3 s and 1,055.7 s (`~/.local/state/plumbrule/gate-timings.jsonl`, rows at `6b8f3347`). So the whole-tree gate of this round runs on a quiet host (`## Execution plan`).
- The whole-tree baseline is the 16.12.7 release gate, `Ran 5971 tests in 3096.5s across 119 modules (0 failed)` with the quality block OK, run by `python3 tools/concurrent_test_run.py` at `6b8f3347e5291a42be65517e21ae3c1161471555`. The coordinator's 16.12.7 notes record it. Its log, `release-gate-16127-full.log`, was archived with the c23 evidence root and was not re-read here. The timing log also records a 119-module, 5,971-test run at `4becae3ba4045ab0c4f48bf0fe8075524190c326` in which no module exited non-zero.
  - From `6b8f3347` to the planning base no path under `tests/`, `tools/` or `references/` changed. The later commits are the 16.12.7 release (`CHANGELOG.md`, `CLAUDE.md`, `version.txt`), the session wrap-up (`.claude/settings.json`) and lifecycle Markdown.
  - `python3 tools/round_evidence.py gate-reuse --root . --measured 6b8f3347e5291a42be65517e21ae3c1161471555 --head 943dc0e559703d67f622d528f668d7413d794393` exits 1 with `"reusable": false` and 25 changed gate inputs. So no run is reused at the planning base. The baseline sizes the run, and the round's own integrated whole-tree run, at its result commit, is its measurement.

## Triage notes

Decisions this guide relies on, never restated here as decisions:
- `docs/audits/operator-decisions-20261109-2033-v71-v72-join-16128.md#G-203`: v71 `CR-01` and v72 `CR-01` are carded in one guide rooted in v71 and v72, delivered, verified and released as 16.12.8 with closing outcomes. It rests on Mateusz's answer of 2026-11-09 and on the standing instructions G-162 and G-175, which it quotes.
- `docs/audits/operator-decisions-20261103-1150-c23-cycle-delegation-and-admission.md#X-09`: economy and standard implementation under the invocation `claude-code:42d256a2-f705-40ec-a846-7f6bfc36a6a5` runs on Codex Luna at its strongest accepted effort, through the Claude Workflow delegated pipeline. `high` stays native Claude, and protected roles stay under the delegated capability floor.

Choices the sources left to the planner, taken here and not operator decisions:
- **v71 `CR-01` keeps its target and its unchanged cases, and not the prototype's code form.** The prototype narrows `owners` to agents with a Scope entry that does not end in `/`. That also drops a directory-only writer from the lift rule. Measured with a two-agent sibling replay (`IMPL-1` Scope `docs/audits/`, `IMPL-2` Scope `src/b.py`): for a directory writer that committed beside an empty file owner, `no_writer_commit` returns `False` at the planning base and `True` with the prototype. v71's own `Breaks if removed` cell lists that case as unchanged ("A declared loss and one committing sibling still lift the stop"), and OP-07's record blocks only "a wave that produced no writer commit". So IMPL-1 keeps `owners` and the lift rule and adds the one condition the finding names: the stop holds only when some owner's Scope names a file. The two forms agree on the consumer's shape and on both readings of the prototype's test.
- **IMPL-1 adds one test to the prototype's one.** `test_a_directory_only_writer_that_committed_still_lifts_the_stop` pins the unchanged case above for a produced entry, a declared loss and a missing capture. It passes at the planning base and fails under the prototype's form. The prototype's test is kept verbatim, because its name is v71's observable.
- **v72 `CR-01` replaces the sentence rather than only deleting the clause.** Deleted alone, the clause leaves "Re-measure a card when any file in its declared scope changed since the commit that report names". There "that report" has no antecedent, and the sentence still tells a verifier to re-measure a parked card whose scope changed. The consumer's verifier gave both reasons for `IMPL-03` (v72 R2: "not verified at the previous head, and its Scope directories changed"). v72's `Breaks if removed` cell keeps "the `verified`-and-scope-changed half". So the new sentence drops the clause and states that half as the next paragraph and `accept_verification` state it: "Outside the attempted set, re-measure a previously `verified` card only when a file in its declared scope changed since the commit the latest committed verification report names; …". Its closing phrase no longer appears, so v72's reading moves.
- **IMPL-2 keeps both files byte-neutral, so no context re-record is owed.** Both files lie on the `delivery` family's mandatory path (`CLAUDE.md`'s context-budget one-liner, in its list form, prints `[(24393, 'delivery')]` for `impl-verify/SKILL.md` and `[(76032, 'delivery')]` for `review-cycle/SKILL.md`). Measured in a scratch clone, the bare deletion shrinks each file by 81 B. `python3 tools/context_budget_rerecord.py check --root .` then exits 1 with `delivery.measured_max_bytes: recorded 239607, live 239526`, `delivery: receipt does not equal live maximum`, and two moved `mandated_delivery_round` figures. That would need `CLAUDE.md`'s figure moved and CLAUDE.md's two-pass `--advance-provenance` re-record as separate commits. The new sentence has the old one's byte count (the text before `; every other card` is 177 B in both), so both files keep 46,251 B and 47,397 B, and the same command prints `context budget: check OK; 0 files changed`.
- **v72's R5 is incomplete, and IMPL-2 therefore owns a test.** R5 searched for the clause on one physical line and found `05e6d92b` and no test. `tests/test_skill_behaviour.py` `ReMeasurementScopeGuardTests.SCOPE_SENTENCE` pins the whole sentence, whitespace-normalised and split across Python string literals, since `1ef3a0d1`. With the skill files changed and that constant unchanged, `test_each_file_states_the_scope_half` reads `FAILED (failures=2)`, one failure per skill. So IMPL-2 updates the constant and its failure message, and adds one test that counts the deleted clause and the new sentence.
- **Tiers.** IMPL-1 is `economy`: two files, a one-condition change, an exact Definition of Done, two revert- or mutation-checked tests, and no design decision left to the writer. IMPL-2 is `standard`: it rewrites the independent verifier's selection rule, and verification-related work never goes below `standard`. Neither is `high`: neither repeats a card that recorded `failed` or `partial`, and neither adds a shared mechanism or rewrites a contract across modules. ❌ severity selects no tier. Under X-09 both writers run on Codex Luna. Each agent's integrator and fix stages run at that agent's tier (`workflow_codex.stages`). Since 16.12.7 those briefs name the `--commit-index` route, which removed the reason the 16.12.7 guide kept an economy-shaped card at `standard`.
- **Two agents in one wave.** File ownership makes two components. IMPL-1 owns `tools/wave_driver.py` and `tests/test_wave_driver.py`, and IMPL-2 owns `impl-verify/SKILL.md`, `review-cycle/SKILL.md` and `tests/test_skill_behaviour.py`. Each is its own agent, with its own tier, in wave 1.
- **The four wave relations, derived for the pair.**
  - Neither card records a byte count, payload size or headroom figure over a path the other rewrites. IMPL-2's byte counts are over its own two files.
  - Neither card extends an artifact the other creates: no card creates a file.
  - Neither card's edit moves a value recorded elsewhere. The context-budget one-liner, in its list form, prints `[]` for `tools/wave_driver.py`, `tests/test_wave_driver.py` and `tests/test_skill_behaviour.py`. With both cards' planned bytes applied in a scratch clone, `python3 tools/context_budget_rerecord.py check --root .` prints `context budget: check OK; 0 files changed`, and `python3 tools/skill_payload_budget.py` prints exactly the planning base's output. The one other recorded copy of the sentence, `SCOPE_SENTENCE`, is inside IMPL-2's Scope. `tests/fixtures/runtime-execution/guide-plan-defect-baseline.json` keys only committed guides.
  - Neither card's subject exists only after the other's removal.
- **No two cards' claims conflict.** IMPL-1's tests call `no_writer_commit` and `close-round` over the stub fixture and read no skill file. IMPL-2's tests read the two skill files and call no wave driver.

Source assumptions carried into the cards:
- IMPL-1: after the 16.12.8 release the consumer reruns `close-round 9 g3-w9 --final` with its original arguments (v71 Q1). That is the consumer's act on its own repository and is outside this cycle.
- IMPL-2: a protected verifier follows the re-measure rule its skill states. That is the verifier model's behaviour, which v72 read in one committed verification (R2) and no test can run. The phase contract's refusal (`invalid_remeasured`) stays as it is.

## Open at planning

- The coordinator commits this package, and prepares its wave, only with no other wave, close-round or protected owner in flight. If a commit changes any file a card owns before the wave is prepared, the writer starts from the then-current HEAD and re-runs its card's Reading before editing.
- The parent cycle plan `docs/impl-guides/review-cycle-delivery-20261109-2045.md` and this package's live ledger are the coordinator's, written after this guide. Neither exists at the planning base.
- X-09 binds the invocation `claude-code:42d256a2-f705-40ec-a846-7f6bfc36a6a5`. A delegated `prepare` under any other session id refuses `EXECUTOR_INVOCATION_MISMATCH`. The coordinator then needs a fresh executor act from the operator, or runs the two agents natively at their tiers. The plan below is otherwise unchanged.
- If an integrator stage commits nothing, `close-round` refuses at that agent's capture step. The integration owner then commits that workstream's bytes through `--commit-index` and records it as a deviation.
- Two modules of the whole-tree gate, `tests.test_report_content_contract_2` and `tests.test_outcome_measurement_recovery`, run between 1,054 s and 1,709 s against the 1,800 s module bound, depending on host load. A timeout under load is no card's failure. The gate owner reruns the whole-tree gate on a quiet host, and records the timeout beside the rerun.
- `CLAUDE.md`'s current-state lines, `version.txt` (16.12.8) and `CHANGELOG.md` change at the release step, after both cards are verified and `CLAUDE.md`'s readers run (G-162, G-203).

Outside this guide's scope, and named so their absence is not read as completion:
- the 56 other refs `finding_guard.py open` lists at the planning base;
- every `## Priced and kept` row of the two sources. For v71: the stop itself, `WAVE_DRIVER_RERUN`'s refusal, the `INNER_REDISPATCH` reservation refusal, and the consumer's `--measure-only` proposal. For v72: `accept_verification`'s verified-only re-measured set, and the consumer's option of passing the parked set to the verifier;
- every dropped additive recommendation of the two;
- `start-impl/SKILL.md`'s sentence "A final wave with no commits ends `wave N: blocked — no writer commit`", which a measure-only final wave already did not meet before this guide. It lies on a mandatory path and no source asks for it;
- the consumer's rerun of its wave 9, and the cycle v72's consumer stopped by its register entry D-12 and already carried to a successor cycle (v72's dropped recommendations). Both live in the consumer's own repository.

So no card of this guide changes these files: `tools/round_evidence.py`, `tools/round_close.py`, `tools/report_preflight.py`, `tools/workflow_codex.py`, `references/review-cycle-phase-contract.py`, `references/continuous-mode.md`, `references/finding_guard.py`, `start-impl/SKILL.md`, `CLAUDE.md`, `tests/fixtures/skill-behaviour/context-budget.json`, `version.txt` and `CHANGELOG.md`.

## Requirement trace

| Source | Production caller and owner | Observable | Integration owner |
|---|---|---|---|
| `docs/audits/pragmatic-review-report-v71.md#CR-01` | `wave_driver.no_writer_commit`, which `wave_driver.close` calls as `blocked = inputs.final and no_writer_commit(combined_declared, inputs.captures, guide_text) and not delegated_writers`. `close_round` runs `close` for each wave with the writers' `capture-<agent>.json` files and the guide at the run base. A `True` on a `--final` wave ends `wave N: blocked — no writer commit` (exit 3) and writes the blocked handover. The predicate reads `round_evidence.card_sections` and `card_scope_paths`. IMPL-1, Agent 1 | v71 `CR-01` reading and the consumer-shape replay on IMPL-1's Definition of Done | Orchestrator integration owner |
| `docs/audits/pragmatic-review-report-v72.md#CR-01` | The re-measure sentence of `impl-verify/SKILL.md`, which the protected verifier that `wave_driver.py launch-verify` launches loads as its skill. It writes `## Card verification` rows, which `round_close.py observe` and `resume` read through `_remeasured_cards` into `accept_verification`. Its copy in `review-cycle/SKILL.md` ``### `delivery` — the loop alone`` is read by the cycle orchestrator. IMPL-2, Agent 2 | v72 `CR-01` reading and the whitespace-normalised count on IMPL-2's Definition of Done | Orchestrator integration owner |

Every leg of v71's finding is code, from the launch input, the captures and the guide's Scope lines to the predicate, `close` and the blocked handover. v72's finding changes text a model reads, and the code legs after it (`_remeasured_cards`, `accept_verification`) stay unchanged. Two legs are not code:
- the consumer's rerun of its wave-9 close after the release (IMPL-1), which is an act;
- a verifier model following the corrected rule (IMPL-2), which is the model's behaviour.

Each card's Edge cases names its own.

## Cards

### IMPL-1: `no_writer_commit` stops a final wave only when an owner's Scope names a file, so a wave whose owners name only directories closes

**Source:** `docs/audits/pragmatic-review-report-v71.md#CR-01`
**Severity/Priority:** ❌ crit.
**Workstream:** A — the no-writer-commit stop reads a directory entry as no file
**Wave:** 1
**Reasoning tier:** economy
**Test baseline:** `Ran 5971 tests in 3096.5s across 119 modules (0 failed)`, `python3 tools/concurrent_test_run.py`, measured at `6b8f3347e5291a42be65517e21ae3c1161471555`, the 16.12.7 release gate (quality block OK; its log was archived with the c23 evidence root and not re-read here). No path under `tests/`, `tools/` or `references/` changed from that commit to the planning base `943dc0e5`, but the later commits are gate inputs, so the round's own integrated whole-tree run, at its result commit, is its measurement. In that run `tests.test_wave_driver` took 792.9 s (278 tests) and `tests.test_lightweight_contract` 55.0 s (132 tests), read from `~/.local/state/plumbrule/gate-timings.jsonl`; the seconds figures are retained only to size the run.

#### Context

`tools/wave_driver.py` `no_writer_commit(declared, captures, guide)` decides whether `close` ends a `--final` wave `wave N: blocked — no writer commit` (exit 3), with no gate, collection, report or verification. It counts an agent as an owner when any of its cards' `#### Scope` names any path (`round_evidence.card_scope_paths`). It blocks when every owner has a readable capture and no owner produced an entry or declared a loss. A Scope entry ending in `/` names a directory: the boundary `impl-guide/SKILL.md` Step 3 prescribes for a card that creates a minute-stamped artifact, and the directory a reading card's report lands in. So a card that names only directories counts as a file owner, and a wave whose only card is a reading card ends blocked when that card, as intended, produces nothing.

v71 met this on a consumer. Wave 9 of its guide is one orchestrator-owned reading card, `IMPL-09`, whose Scope is ``Files: `docs/impl-guides/` ``. Its agent returned `complete` with no produced entry, `close-round 9 g3-w9 --final` ended `blocked`, and the two other routes are correctly refused (v71 R1 to R3). The consumer holds that round open until a release carries this card.

The OP-07 stop itself stays, with both of its narrowings: v57's `--final` condition and the delegated-writers condition in `close`.

#### Reading at guide time

`docs/audits/pragmatic-review-report-v71.md#CR-01` — Read how: From the repository root: `python3 -m unittest tests.test_wave_driver.NoWriterCommitTests.test_a_card_whose_scope_names_only_a_directory_is_no_owner` (exact structural reading: the test's exit status). Revert probe: with `tools/wave_driver.py` at `1f09dc68`, the same test reads `FAIL`, `Tuples differ: (False, True) != (True, True)`

Value at emission: At `1f09dc68` the test is absent. With the test added and `tools/wave_driver.py` at that commit: `FAILED (failures=1)`, `(False, True) != (True, True)` (R5). With `fix.patch`: the class `Ran 4 tests … OK` (R5). Production replay over the consumer's own wave-9 inputs: `True` at `1f09dc68`, `False` with the fix (R3)

The cell's own line leads with prose, so `close-round --final` would record it as a manual row and run nothing. These two leads carry the cell's command and the production-shape replay, so the final close runs both:

`tools/wave_driver.py` — From the repository root run `python3 -m unittest tests.test_wave_driver.NoWriterCommitTests.test_a_card_whose_scope_names_only_a_directory_is_no_owner`. This is an exact structural reading: the exit status of the test.

`tools/wave_driver.py` — From the repository root run `python3 -c "import json,pathlib as p,tempfile as t;from tools import wave_driver as w;b,n=chr(96),chr(10);g=n.join(['### IMPL-09: live side-by-side check','','#### Scope','- Files: '+b+'docs/impl-guides/'+b,'- New files: none in git (the images stay outside git)','','#### Definition of Done','- [ ] the reading is recorded']);d={'agents':[{'name':'Agent 9','cards':['IMPL-9']}],'cards':['IMPL-09']};T=t.TemporaryDirectory(prefix='v71-replay-');c=p.Path(T.name)/'capture-agent-9.json';c.write_text(json.dumps({'agent':'Agent 9','produced_entries':{},'committed':True,'terminal_state':'complete','declared_loss':None}));print(w.no_writer_commit(d,[c],g),w.no_writer_commit(d,[c],g.replace('docs/impl-guides/','docs/impl-guides/report.md')))"`. This is an exact structural reading: the shipped predicate's two return values. It replays `no_writer_commit` over the consumer's wave-9 shape exactly as v71's R1 and R2 record it: the launch input's one agent `Agent 9` carrying `IMPL-9`, the guide card `IMPL-09` whose Files line names only `docs/impl-guides/` and whose New files line names no path, and the agent's capture with no produced entry, `committed` true, `terminal_state` `complete` and no declared loss. The first value is that shape. The second is a control in which the same card names a file, `docs/impl-guides/report.md`, and it must read `True` in every tree. The reading writes one capture into a temporary directory that is removed at exit, and it reads nothing outside this repository. It contains no pipe character, no backtick, no dollar sign and no backslash.

Re-run at the planning base `943dc0e5`:
- the test as it stands: exit 1, `FAILED (errors=1)`, with `AttributeError: type object 'NoWriterCommitTests' has no attribute 'test_a_card_whose_scope_names_only_a_directory_is_no_owner'`;
- the test with the prototype's test hunk and the planning base's code: `FAILED (failures=1)`, with `Tuples differ: (False, True) != (True, True)`;
- the test with the prototype applied, and with this card's form of the fix: `OK`;
- the replay at the planning base: `True True`; with the prototype or with this card's form: `False True`, each under `/bin/sh -c`, with no `v71-replay-` directory left behind.

Planning checks, run under the published gate's interpreter in scratch clones of the planning base:
- A sibling replay gives two agents of the launch fixture's shape the Scopes `docs/audits/` (`IMPL-1`) and `src/b.py` (`IMPL-2`). For a directory writer that committed beside an empty file owner, both empty, and a file owner that committed, `no_writer_commit` returns `False, True, False` at the planning base, `True, True, False` with the prototype, and `False, True, False` with this card's form.
- The added test `test_a_directory_only_writer_that_committed_still_lifts_the_stop` reads `OK` at the planning base and with this card's form. With the prototype's form it reads `FAIL`, `Tuples differ: (False, False, False) != (True, True, True)`. The mutation was reverted afterwards.
- With this card's form and both tests: `NoWriterCommitTests` as a class reads `Ran 5 tests`, `OK`, and `CloseRoundTests.test_a_close_round_over_a_wave_without_a_writer_commit_ends_blocked` reads `OK`. `python3 -m ruff format --check` and `python3 -m ruff check` pass over both files, and `python3 -m mypy tools/wave_driver.py` reads `Success: no issues found in 1 source file`.
- Outside `docs/`, `git grep -l no_writer_commit` prints only `tools/wave_driver.py` and `tests/test_wave_driver.py`, and no test, reference or skill quotes its docstring. The context-budget one-liner, in its list form, prints `[]` for both files.

#### What to do

1. In `no_writer_commit` (`tools/wave_driver.py`), keep `owners` and the `produced` aggregation exactly as they are. Add one condition to the return: the stop holds only when at least one owner's card Scope names an entry that does not end in `/`, which is a file. A wave whose owners name only directories returns `False`. Add one sentence to the docstring saying that a Scope entry ending in `/` names a directory, not a file.
2. Do not narrow `owners` itself, which is the prototype's form. It stops a directory-only writer's produced entry, declared loss or missing capture from lifting the rule for a file-owning sibling (`#### Reading at guide time`).
3. Leave `card_scope_paths`, `card_sections`, `close`'s `blocked` expression, `NO_WRITER_COMMIT_EXIT`, `close_round` and its handover text byte-identical, and so every other reader of Scope paths (`plan_admission`, `round_close._changed_declared_scope`, collection ownership). Change no documentation.
4. In `tests/test_wave_driver.py` `NoWriterCommitTests`, add the prototype's test `test_a_card_whose_scope_names_only_a_directory_is_no_owner` unchanged: its name is v71's observable. Then add `test_a_directory_only_writer_that_committed_still_lifts_the_stop`. With `IMPL-1`'s Files replaced by `docs/impl-guides/` and `IMPL-2` keeping `src/b.py`, assert by `assertEqual` that `no_writer_commit` returns `(False, False, False)` for three capture sets: Agent 1 produced an entry and Agent 2 none; Agent 1 declared a loss and Agent 2 none; only Agent 2's capture.

Follow the pattern in: `test_a_wave_without_a_writer_commit_ends_blocked_before_integration` and the class helpers `captures`, `launch_input` and `guide_at_base`. The prototype `/Users/botmateusz/workspaces/claude/claude-skills/.plumbrule/tmp.noindex/evidence/c24-16128-20261109/v16128-plan/v71-fix.patch` (SHA-256 `9cf91f69dc8cc77c8a3103a174a050a264a60b5154d41e8123a7bcf71c10a585`) carries the first test verbatim in its `tests/test_wave_driver.py` hunk. Its `tools/wave_driver.py` hunk is the form step 2 rejects. It is evidence. The steps above are what the card delivers, and a writer that cannot read the prototype follows them.

A check your sandbox refuses is a pending check through `tools/writer_checks.py`, never a card failure. Never run `tests.test_wave_driver` whole: it took 792.9 s at the baseline. Run `NoWriterCommitTests` as a class and the named `CloseRoundTests` test by name.

Before rewording any sentence, run `grep -rn` for it under `tests/`. Never edit `CLAUDE.md`, `tests/fixtures/skill-behaviour/context-budget.json` or `tests/test_skill_behaviour.py`.

#### Scope
- Files: `tools/wave_driver.py`, `tests/test_wave_driver.py`
- New files: none
- Dependencies: none

#### Definition of Done
- [ ] `no_writer_commit` returns `False` whenever no owner's card Scope names an entry that does not end in `/`. In every other case it returns what it returns at the planning base: a wave whose file-owning writers all produced nothing still returns `True`, and an owner's produced entry, declared loss or missing capture, a directory-only owner's included, still returns `False`. `owners`, the `produced` aggregation and `close`'s `blocked` expression are unchanged.
- [ ] `test_a_card_whose_scope_names_only_a_directory_is_no_owner` exists in `NoWriterCommitTests` and passes, comparing `(False, True)` by `assertEqual`. With `tools/wave_driver.py` at the planning base it fails on `Tuples differ: (False, True) != (True, True)`.
- [ ] `test_a_directory_only_writer_that_committed_still_lifts_the_stop` exists in `NoWriterCommitTests` and passes, comparing `(False, False, False)` by `assertEqual`. It passes at the planning base, and under the prototype's form of the fix it fails on `Tuples differ: (False, False, False) != (True, True, True)`.
- [ ] Unchanged tests pass by name: `NoWriterCommitTests`' `test_a_wave_without_a_writer_commit_ends_blocked_before_integration`, `test_a_non_final_wave_without_a_writer_commit_still_collects` and `test_a_measure_only_card_does_not_block_its_wave`, and `tests.test_wave_driver.CloseRoundTests.test_a_close_round_over_a_wave_without_a_writer_commit_ends_blocked`. `NoWriterCommitTests` as a class reads `Ran 5 tests` and `OK`.
- [ ] The corpus sweeps the gate commands declare pass at the round's result commit: `tests.test_falsifiable_card_contract`, `tests.test_finding_guard`, `tests.test_gate_reader_scope_contract`, `tests.test_goal_loop_contract`, `tests.test_lightweight_contract`, `tests.test_report_content_contract`, `tests.test_report_content_contract_2`, `tests.test_review_cycle_change_brief_contract` and `tests.test_runtime_execution_contract`. The list is derived from the live census of `GATE_COMMANDS` modules that declare `corpus-sweep` tests at the planning base.
- [ ] Existing tests pass; the integrated whole-tree run and quality gates pass at the round's result commit.
- [ ] Production effect, at fixture level: v71 `CR-01`'s reading, run from the toolkit repository root at the round's result commit under the published gate's interpreter, prints `OK`. The test is absent at the planning base, and with the planning base's code it fails on `(False, True) != (True, True)`. Its subject is the shipped `no_writer_commit` over the launch fixture with both cards' Scopes set to a directory.
- [ ] Production effect, at the consumer's shape: this card's replay lead, run from the toolkit repository root at the round's result commit, prints `False True`. At the planning base it prints `True True`. Its subject is the shipped `no_writer_commit` over the launch input, capture and card Scope that v71's R1 and R2 record for the consumer's wave 9, and its control reads `True` in both trees.

#### Edge cases
- A final wave whose only owner names only `docs/impl-guides/` and produced nothing closes instead of stopping: the replay's first value and the first new test's first value read `False`.
- A directory-only card beside a file-owning card, both with no produced entry, still stops the wave: the first new test's second value reads `True`.
- A directory-only writer that produced an entry, declared a loss or left no capture still lifts the stop for a file-owning sibling that produced nothing: the second new test reads `(False, False, False)`, which the prototype's form turns into `(True, True, True)`.
- A card whose Scope names a file inside the directory is a file owner: the replay's control, `docs/impl-guides/report.md`, reads `True`.
- A non-final wave never stops, whatever its owners name: `test_a_non_final_wave_without_a_writer_commit_still_collects` passes unchanged, and `close` keeps `inputs.final` first in `blocked`.
- A measure-only card (``Files: none``) is no owner, as before: `test_a_measure_only_card_does_not_block_its_wave` passes unchanged.
- Not testable here, and why: the consumer's own rerun of `close-round 9 g3-w9 --final` after the release. It is the consumer's act on its own repository, which this delivery never reads, so the replay reads the shape v71 recorded instead.

#### Test scenarios
- **Unit:** over the launch fixture's guide with both cards' Files set to `docs/impl-guides/` and two captures with no produced entry, `no_writer_commit` returns `False`; with only `IMPL-1` set to the directory it returns `True`. With the planning base's code the pair reads `(True, True)`.
- **Unit:** with `IMPL-1` set to `docs/impl-guides/`, a produced entry, a declared loss or a missing capture for Agent 1 beside an empty Agent 2 each returns `False`. Narrowing `owners` to agents with a file entry makes all three return `True`.
- **Integration:** `close-round --final` over the fixture wave whose file-scoped writers committed nothing still exits `NO_WRITER_COMMIT_EXIT` with `wave 1: blocked — no writer commit` and calls neither `round_close.py integrate` nor `round_evidence.py gate-run`.
- **Integration:** the replay of the consumer's wave-9 shape prints `False True`; with the planning base's code it prints `True True`.

#### Dependencies
- Blocked by: none
- Blocks: nothing

### IMPL-2: Outside the attempted set a verifier re-measures only a previously verified card whose scope changed, in `impl-verify` and its `review-cycle` copy

**Source:** `docs/audits/pragmatic-review-report-v72.md#CR-01`
**Severity/Priority:** ❌ crit.
**Workstream:** B — one re-measure rule for the verifier and the phase contract
**Wave:** 1
**Reasoning tier:** standard
**Test baseline:** `Ran 5971 tests in 3096.5s across 119 modules (0 failed)`, `python3 tools/concurrent_test_run.py`, measured at `6b8f3347e5291a42be65517e21ae3c1161471555`, the 16.12.7 release gate (quality block OK; its log was archived with the c23 evidence root and not re-read here). No path under `tests/`, `tools/` or `references/` changed from that commit to the planning base `943dc0e5`, but the later commits are gate inputs, so the round's own integrated whole-tree run, at its result commit, is its measurement. In that run `tests.test_skill_behaviour` took 32.3 s (294 tests) and `tests.test_lightweight_contract` 55.0 s (132 tests), read from `~/.local/state/plumbrule/gate-timings.jsonl`; the seconds figures are retained only to size the run.

#### Context

`impl-verify/SKILL.md` opens its re-measure paragraph with "Re-measure a card when it is not `verified` in the most recently committed verification report, or when any file in its declared scope changed since the commit that report names; every other card abstains, …". `review-cycle/SKILL.md` ``### `delivery` — the loop alone`` carries the same sentence. The next `impl-verify` paragraph, the gated two-argument contract, makes the walk the attempted set plus a previously `verified` card only when a file in its declared scope changed. `references/review-cycle-phase-contract.py` `accept_verification` refuses any card measured outside the attempted selection that is not cumulatively `verified` (`invalid_remeasured`). The two rules disagree on one class: a dirty card left out of the repair selection, parked under `references/continuous-mode.md` `### R6` or closed by a committed decision.

v72 met this on a consumer. Its protected verifier re-measured the parked `IMPL-03` and recorded it under `Re-measured set`, and `round_close.py observe` refused the next observation with `re-measured cards must be cumulatively verified target cards outside the attempted selection`. The verification is immutable, so the cycle could not continue (v72 R1 to R4).

#### Reading at guide time

`docs/audits/pragmatic-review-report-v72.md#CR-01` — Read how: From the repository root: `grep -c "in the most recently committed verification report" impl-verify/SKILL.md review-cycle/SKILL.md`, proxy: lines containing the clause's closing phrase, which both copies keep on one physical line; negative control: `impl-guide/SKILL.md` -> `0` (exit 1)

Value at emission: `impl-verify/SKILL.md:1` and `review-cycle/SKILL.md:1` at `8fa4f8ad`

The cell's own line leads with prose, so `close-round --final` would record it as a manual row and run nothing. These two leads carry a whitespace-normalised form of the cell's count and the class that pins the new sentence, so the final close runs both:

`impl-verify/SKILL.md` — From the repository root run `python3 -c "import pathlib as p;c='in the most recently committed verification report';print({s:' '.join(p.Path(s).read_text(encoding='utf-8').split()).count(c) for s in ('impl-verify/SKILL.md','review-cycle/SKILL.md','impl-guide/SKILL.md')})"`. It counts the cell's phrase in each file's whitespace-normalised text, so a phrase that a re-wrap splits across two lines is still counted, and it prints one line and exits 0 in every tree. Proxy: occurrences of the clause's closing phrase in the normalised text. Negative control: `impl-guide/SKILL.md`, which never carried the phrase, reads `0` in every tree. It contains no pipe character, no backtick, no dollar sign and no backslash.

`tests/test_skill_behaviour.py` — From the repository root run `python3 -m unittest tests.test_skill_behaviour.ReMeasurementScopeGuardTests`. This is an exact structural reading: the exit status of the class, whose new test compares each skill's counts of the deleted clause and of the new sentence by `assertEqual`.

Re-run at the planning base `943dc0e5`:
- the cell's command: `impl-verify/SKILL.md:1` and `review-cycle/SKILL.md:1`, exit 0; its negative control `impl-guide/SKILL.md`: `0`, exit 1;
- the normalised lead: `{'impl-verify/SKILL.md': 1, 'review-cycle/SKILL.md': 1, 'impl-guide/SKILL.md': 0}`;
- `ReMeasurementScopeGuardTests` with `ReMeasurementBranchTests`: `Ran 6 tests`, `OK`.

With this card's edits applied in a scratch clone:
- the cell's command: `impl-verify/SKILL.md:0` and `review-cycle/SKILL.md:0`, exit 1; its negative control: `0`, exit 1;
- the normalised lead: `{'impl-verify/SKILL.md': 0, 'review-cycle/SKILL.md': 0, 'impl-guide/SKILL.md': 0}`;
- both classes: `Ran 7 tests`, `OK`. With the two skill files put back at the planning base and the test edits kept, the new test reads `FAIL`, `{'impl-verify': (0, 1), 'review-cycle': (0, 1)} != {'impl-verify': (1, 0), 'review-cycle': (1, 0)}`.

Planning checks, run under the published gate's interpreter in scratch clones of the planning base:
- With the skill files changed and `SCOPE_SENTENCE` not yet updated, `ReMeasurementScopeGuardTests.test_each_file_states_the_scope_half` reads `FAILED (failures=2)`, one failure for each skill: the class pins the whole sentence, whitespace-normalised. Under `tests/`, only that constant carries the sentence's words. `grep -rn "Re-measure a card when"` over `CLAUDE.md`, `AGENTS.md`, `README.md`, `docs/pipeline-notes.md`, `references/` and every `SKILL.md` prints only the two skill lines.
- The bare deletion shrinks the two files to 46,170 B and 47,316 B. `python3 tools/context_budget_rerecord.py check --root .` then exits 1 with four defects: `delivery.measured_max_bytes: recorded 239607, live 239526`, `delivery: receipt does not equal live maximum`, `mandated_delivery_round.mandatory_path_bytes: recorded 877469, live 877388` and `mandated_delivery_round.distinct_bytes: recorded 431640, live 431559`. With this card's sentence both files keep 46,251 B and 47,397 B. The same command prints `context budget: check OK; 0 files changed`, as at the planning base, and `python3 tools/skill_payload_budget.py` prints exactly the planning base's output.
- With this card's edits, `tests.test_skill_behaviour.ImplVerifyInvocationContractTests` and `tests.test_lightweight_contract.ProseAssertionSubjectTests` read `OK` (`Ran 20 tests`), and `ProseAssertionSubjectTests.test_the_live_post_rule_assertion_set_is_clean` reads `OK` over the added test. `python3 -m ruff format --check` and `python3 -m ruff check` pass over `tests/test_skill_behaviour.py`.

#### What to do

1. In `impl-verify/SKILL.md`, replace the re-measure paragraph's first sentence, "Re-measure a card when it is not `verified` in the most recently committed verification report, or when any file in its declared scope changed since the commit that report names; every other card abstains, and its row records `not checked` — the abstention a non-re-measured card records, never a `partial`, and outside the downgrade rule.", with exactly this sentence: "Outside the attempted set, re-measure a previously `verified` card only when a file in its declared scope changed since the commit the latest committed verification report names; every other card abstains, and its row records `not checked` — the abstention a non-re-measured card records, never a `partial`, and outside the downgrade rule." This deletes v72's clause "when it is not `verified` in the most recently committed verification report, or", and it states the half that stays the way the next paragraph and `accept_verification` state it. Re-wrap only the lines the sentence occupies, at no more than 100 columns. The new sentence has the old one's byte count, so the file stays 46,251 B.
2. Make the same replacement in `review-cycle/SKILL.md` ``### `delivery` — the loop alone``, where the sentence starts after "operator gates stop." on the same line. Keep "Unplanned findings need a guide; dirty cards repair first under the oracle. Retain each IV for its subsequent guide; operator gates stop." byte-identical. The file stays 47,397 B.
3. In `tests/test_skill_behaviour.py` `ReMeasurementScopeGuardTests`:
   - set `SCOPE_SENTENCE` to the new sentence, and update `test_each_file_states_the_scope_half`'s failure message so that it names the new selection rule;
   - add a constant `DELETED_CLAUSE` holding "when it is not `verified` in the most recently committed verification report, or";
   - add `test_neither_file_re_measures_an_unverified_card_outside_the_attempted_set`, declared `@assertion_subject(PROSE_CONTRACT_SUBJECT)` because the text is its subject. It compares by `assertEqual` `{"impl-verify": (0, 1), "review-cycle": (0, 1)}` with each skill's whitespace-normalised counts of `DELETED_CLAUSE` and `SCOPE_SENTENCE`.
4. Change no other sentence of either skill, and no code. `references/review-cycle-phase-contract.py`, `tools/round_close.py` and `tools/report_preflight.py` stay byte-identical, because the contract already states this rule. Never edit `CLAUDE.md`, `tests/fixtures/skill-behaviour/context-budget.json` or the `FLOW_SPEED_CONTEXT_REMEASUREMENT_HISTORY` literal in `tests/test_skill_behaviour.py`.

Follow the pattern in: `ReMeasurementScopeGuardTests.test_each_file_states_the_regression_exemption_half`, which reads each skill's whitespace-normalised text, and `test_the_verifier_is_never_told_both_to_skip_and_to_run_the_whole_suite`, which carries the `@assertion_subject(PROSE_CONTRACT_SUBJECT)` declaration.

A check your sandbox refuses is a pending check through `tools/writer_checks.py`, never a card failure. Never run `tests.test_skill_behaviour` whole; run the named classes. Check both skill files with `wc -c` before committing: a changed byte count moves the `delivery` family's recorded context figures, which this card may not re-record.

#### Scope
- Files: `impl-verify/SKILL.md`, `review-cycle/SKILL.md`, `tests/test_skill_behaviour.py`
- New files: none
- Dependencies: none

#### Definition of Done
- [ ] `impl-verify/SKILL.md` and `review-cycle/SKILL.md`, each whitespace-normalised, carry the new sentence once and the clause "when it is not `verified` in the most recently committed verification report, or" zero times. `wc -c` reads 46,251 B and 47,397 B, as at the planning base, and no line the card changes is longer than 100 columns.
- [ ] `ReMeasurementScopeGuardTests.SCOPE_SENTENCE` is the new sentence, and `test_neither_file_re_measures_an_unverified_card_outside_the_attempted_set` exists, is declared `prose-contract`, and passes by `assertEqual`. With the two skill files at the planning base it fails on `{'impl-verify': (0, 1), 'review-cycle': (0, 1)} != {'impl-verify': (1, 0), 'review-cycle': (1, 0)}`, and `test_each_file_states_the_scope_half` fails for both skills.
- [ ] Unchanged tests pass by name: `ReMeasurementScopeGuardTests`' other tests, `ReMeasurementBranchTests`, `ImplVerifyInvocationContractTests` and `tests.test_lightweight_contract.ProseAssertionSubjectTests`. `ReMeasurementScopeGuardTests` with `ReMeasurementBranchTests` reads `Ran 7 tests` and `OK`.
- [ ] No recorded figure moves: `python3 tools/context_budget_rerecord.py check --root .` prints `context budget: check OK; 0 files changed`, and `python3 tools/skill_payload_budget.py` reads 46251 B and 47397 B, `ok`, for `impl-verify` and `review-cycle`, as at the planning base.
- [ ] The corpus sweeps the gate commands declare pass at the round's result commit: `tests.test_falsifiable_card_contract`, `tests.test_finding_guard`, `tests.test_gate_reader_scope_contract`, `tests.test_goal_loop_contract`, `tests.test_lightweight_contract`, `tests.test_report_content_contract`, `tests.test_report_content_contract_2`, `tests.test_review_cycle_change_brief_contract` and `tests.test_runtime_execution_contract`. The list is derived from the live census of `GATE_COMMANDS` modules that declare `corpus-sweep` tests at the planning base.
- [ ] Existing tests pass; the integrated whole-tree run and quality gates pass at the round's result commit.
- [ ] Production effect: v72 `CR-01`'s reading, run from the toolkit repository root at the round's result commit, prints `impl-verify/SKILL.md:0` and `review-cycle/SKILL.md:0` and exits 1, and its negative control `impl-guide/SKILL.md` still prints `0`. At the planning base it prints `impl-verify/SKILL.md:1` and `review-cycle/SKILL.md:1`. This card's normalised lead prints `{'impl-verify/SKILL.md': 0, 'review-cycle/SKILL.md': 0, 'impl-guide/SKILL.md': 0}`, against `{'impl-verify/SKILL.md': 1, 'review-cycle/SKILL.md': 1, 'impl-guide/SKILL.md': 0}` at the planning base. Its subject is the re-measure rule that the protected verifier loads from `impl-verify/SKILL.md` and the cycle orchestrator reads from `review-cycle/SKILL.md`.

#### Edge cases
- A dirty card outside the attempted set, parked under R6 or closed by a committed decision, is told to abstain: neither skill states the deleted clause, and the stated rule re-measures only a previously `verified` card outside the attempted set. The new test pins both counts.
- A previously verified card whose declared scope changed is still re-measured beside the attempted set and keeps its real outcome: the new sentence states it, and the next paragraph and the regression-exemption sentence stay byte-identical (`test_each_file_states_the_regression_exemption_half` passes unchanged).
- The re-measurement pass on the original guide still measures a `partial` card, because that card is in the reused implementation report's attempted set, which the sentence leaves untouched.
- An `Inline-repair:` commit that touched a card's declared scope still re-measures that card like any scope change: the following sentence is byte-identical, and a scope change now re-measures only a previously verified card outside the attempted set.
- No recorded context figure moves: the context-budget reader reads `0 files changed` with both skills at their planning-base byte counts.
- Not testable here, and why: whether a protected verifier model now writes `not checked` for a parked card. That is the model's behaviour. A later verification of a cycle with a parked card shows it, and `accept_verification` still refuses the measurement when a verifier does not follow the rule.

#### Test scenarios
- **Unit:** each skill's whitespace-normalised text yields `(0, 1)` for the deleted clause and the new sentence; with the skill files at the planning base it yields `(1, 0)` for both skills.
- **Unit:** the new `SCOPE_SENTENCE` and the unchanged regression-exemption sentence are each found in both skills; the old sentence is found in neither.
- **Integration:** the context-budget reader over the edited tree prints `0 files changed`; over the bare deletion it exits 1 naming `delivery.measured_max_bytes` and the mandated delivery round's two figures.
- **Integration:** v72's reading prints `:0` for both skills with exit 1, and `:1` for both at the planning base.

#### Dependencies
- Blocked by: none
- Blocks: nothing

## Execution plan

**Internal redispatch limit:** 1

Resolve runtime and workspace mode per `references/runtime-execution.md`. Compose by ownership and dependencies first, and split by tier/profile only when the launch call requires it. All waves remain inside this guide's initial `/start-impl` attempt and do not consume `delivery_round`. That attempt's fresh verify completes one round; a dirty exact repair starts the next one. Each agent owns its listed files, and no agent line carries a tier range.

Wave 1 is the only wave, and both agents in it are delegated. Agents 1 and 2 run through the Claude Workflow delegated pipeline on Codex Luna (the newest release the live catalogue offers) at its strongest accepted effort, under `docs/audits/operator-decisions-20261103-1150-c23-cycle-delegation-and-admission.md#X-09`. Agent 1 is `economy` and Agent 2 is `standard`. The launch call carries a per-agent model and effort, so the two tiers share the wave, and each agent's integrator and fix stages run at its own tier. No card needs an operator answer before the wave is prepared. No commit lands between the wave's cut and its close.

### Guide execution wave 1 (parallel)
- Relation forced by: file ownership — the two components own disjoint files, so each is its own agent and both run in wave 1
- **Agent 1 — Workstream A: the no-writer-commit stop reads a directory entry as no file** — IMPL-1 — files: `tools/wave_driver.py`, `tests/test_wave_driver.py` — complexity: S — reasoning: economy
- **Agent 2 — Workstream B: one re-measure rule for the verifier and the phase contract** — IMPL-2 — files: `impl-verify/SKILL.md`, `review-cycle/SKILL.md`, `tests/test_skill_behaviour.py` — complexity: S — reasoning: standard

| Guide execution wave | Agents | Cards | Complexity | Reasoning | Start profile | Dependencies | Target repository | Fast lane | Wave lane | Full lane |
|---|---|---|---|---|---|---|---|---|---|---|
| 1 | 2 | 2 | S | economy, standard | default | none | `/Users/botmateusz/workspaces/claude/claude-skills-overhead-cuts` | `full — no shallower recall admission` | `full — no shallower recall admission` | `python3 tools/concurrent_test_run.py` |

Worker targeted commands: each card's own reading plus its own tests. Run a test class or method by name. Never run the whole suite, and never run a module of several hundred seconds whole. Concretely:
- IMPL-1: the two new tests by name, v71 `CR-01`'s reading among them. Then `NoWriterCommitTests` as a class, `tests.test_wave_driver.CloseRoundTests.test_a_close_round_over_a_wave_without_a_writer_commit_ends_blocked` by name, and the replay lead. Then `python3 -m ruff format --check` and `python3 -m ruff check` over `tools/wave_driver.py` and `tests/test_wave_driver.py`, and `python3 -m mypy tools/wave_driver.py`. Never `tests.test_wave_driver` whole.
- IMPL-2: `ReMeasurementScopeGuardTests` and `ReMeasurementBranchTests` as classes, v72 `CR-01`'s reading and this card's normalised lead, then `ImplVerifyInvocationContractTests` and `tests.test_lightweight_contract.ProseAssertionSubjectTests` as classes. Then `wc -c impl-verify/SKILL.md review-cycle/SKILL.md`, `python3 tools/context_budget_rerecord.py check --root .`, and ruff over `tests/test_skill_behaviour.py`. Never `tests.test_skill_behaviour` whole.

Run every reading once, serially, from a clean `git clone --shared` of the result under this project's work root, never in the primary checkout. Run them under the published gate's interpreter (`PYTHONPATH=/Users/botmateusz/.claude/skills-runtime/lib/python3.14/site-packages`, `VIRTUAL_ENV` unset), with `/usr/local/opt/node@22/bin` and `/usr/local/bin` on `PATH`. If a sandbox cannot run one, it is a pending check, and the final close runs it.

Runs and integration:
- Records root. This package keeps its runs under the coordinator's evidence root `/Users/botmateusz/workspaces/claude/claude-skills/.plumbrule/tmp.noindex/evidence/c24-16128-20261109`. If `records.noindex` is absent there, provision the root with `python3 tools/evidence_retention.py root evidence c24-16128-20261109 --repo /Users/botmateusz/workspaces/claude/claude-skills`.
  - Every `prepare` and `close` passes `--records-root /Users/botmateusz/workspaces/claude/claude-skills/.plumbrule/tmp.noindex/evidence/c24-16128-20261109/records.noindex`.
  - Every delegated `prepare` passes `--executor-choice docs/audits/operator-decisions-20261103-1150-c23-cycle-delegation-and-admission.md#X-09 --cycle-invocation claude-code:42d256a2-f705-40ec-a846-7f6bfc36a6a5 --orchestrator-runtime claude-code` (`## Open at planning` names the refusal under another session).
  - Run `tools/claude_models.py refresh` before `prepare`, `report-kit`, `launch-verify` and `launch-outcome`.
  - The root is closed once, with `evidence_retention.py close`, after this package reaches `cycle_complete`.
- Wave 1. The delegated run `c24-16128-w1` is prepared with `--cards IMPL-1,IMPL-2` and closed by `close-round 1 c24-16128-w1 --final`, under the integration owner that `close-round` records. If an integrator stage commits nothing, follow `## Open at planning`.
- Context re-record. None is owed, because relation 3 derived no moved value: with both cards' planned bytes applied, `python3 tools/context_budget_rerecord.py check --root .` prints `context budget: check OK; 0 files changed`. After the writers are integrated, the integration owner runs that command once. If it prints anything other than `0 files changed`, that is a deviation. The integration owner then re-records before the whole-tree gate, by CLAUDE.md's two-pass route, each pass its own commit: `python3 tools/context_budget_rerecord.py apply --advance-provenance` at a clean HEAD that carries the skill edits writes the interim outputs, which are committed. A second `apply --advance-provenance` then advances the provenance, which is committed too.
- Whole-tree gate. The orchestrator runs the integrated whole-tree gate once, at the round's final integration commit, under the host lock and on a quiet host (`## Open at planning`). It runs with `ASYSTENT_REPRO_ROOT=/Users/botmateusz/workspaces/claude/claude-skills/.plumbrule/tmp.noindex/evidence/c24-16128-20261109/asystent-frozen-9118d6c0` (the frozen Asystent clone at `9118d6c`) and with `/usr/local/opt/node@22/bin` first on `PATH`.
- Final readings. `close-round --final` runs each card's reading leads in its clean clone: v71 `CR-01`'s test and the consumer-shape replay for IMPL-1, and the normalised count and `ReMeasurementScopeGuardTests` for IMPL-2. Each source cell's own line leads with prose and is recorded as a manual row beside its leads.
- Report kit. Run this round's `round_close.py report-kit` from this repository at the round's final integration commit.
- Before the verifier. With no wave, gate or protected owner in flight, the protected verifier launches: `launch-verify --model opus --effort high`.
- Release step. Under G-162 and G-203 the coordinator releases 16.12.8 after both cards are verified. `CLAUDE.md`'s current-state lines, `version.txt` and `CHANGELOG.md` change at the release, after `CLAUDE.md`'s readers run.
- Closing outcomes, in root order, at the closing verification-chain head:
  - The owner of `docs/audits/pragmatic-review-report-v71.md` re-runs `CR-01`'s reading. Beside its verdict, it records the line IMPL-1's replay lead prints at the closing head (BC-3).
  - The owner of `docs/audits/pragmatic-review-report-v72.md` re-runs `CR-01`'s reading. Beside its verdict, it records the line IMPL-2's normalised lead prints at the closing head (BC-4).

## Handoff
- Source: `docs/audits/pragmatic-review-report-v71.md`, `docs/audits/pragmatic-review-report-v72.md`
- Scope: `docs/audits/pragmatic-review-report-v71.md#CR-01`, `docs/audits/pragmatic-review-report-v72.md#CR-01`
- State: `planned`
- Evidence: `uncommitted`; planned at `943dc0e559703d67f622d528f668d7413d794393`, where every planning reading ran. Its staged gate and plan admission ran there too
- Next: `/start-impl docs/impl-guides/pragmatic-review-report-v71-impl-guide-20261109-2045.md`
