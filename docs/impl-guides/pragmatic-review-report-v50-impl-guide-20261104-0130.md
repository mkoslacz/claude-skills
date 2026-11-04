# Implementation guide — 16.12.2: the report-kit signer brief pins the facts schema a same-attempt successor renders from, a parking refusal names the register column it read, and the no-delivery hint states when its relaunch runs (pragmatic reviews v50 and v51)

**Toolkit version:** 16.12.0
**Source:** `docs/audits/pragmatic-review-report-v50.md`, `docs/audits/pragmatic-review-report-v51.md`
**Generated:** 2026-11-04 03:43 CET
**Severity filter:** low
**Start profile:** default
**Goal doc:** `docs/impl-guides/pragmatic-review-report-v50-impl-guide-20261104-0130-goal.md`
**First guide:** `docs/impl-guides/pragmatic-review-report-v50-impl-guide-20261104-0130.md`
**Parent cycle:** `docs/impl-guides/review-cycle-delivery-20261104-0130.md`
**Acceptance sweep:** none

## Subject history and triage

This guide plans the 16.12.2 delivery. It covers `docs/audits/pragmatic-review-report-v50.md` (`CR-01`, ⚠️ med.; `CR-02`, 💡 low) and `CR-02` of `docs/audits/pragmatic-review-report-v51.md` (⚠️ med.). `docs/audits/operator-decisions-20261104-0130-v50-v51-admission.md#G-164` admits those three as one delivery in 16.12.2, under the standing release authority of `docs/audits/operator-decisions-20261104-0040-v49-admission-and-release-authority.md#G-162`. The coordinator commits G-164 before this package. It replaces the earlier G-163 draft, which was never committed, and so does this guide replace the earlier single-source v50 plan stamped `0100`, which was never committed either. That plan's two cards stand here as IMPL-1 and IMPL-2, re-measured at this guide's planning base.

v51's `CR-01` (❌ crit.) clears the severity filter but gets no card. G-164 routes it to the coordinator's inline repair under `references/inline-repair.md`, closed by a `landed` row in G-164's register (`## Triage notes`). At the planning base it still reads open.

The 16.12.1 guide `docs/impl-guides/pragmatic-review-report-v49-impl-guide-20261104-0045.md` shares no card and no file with this one. Its IMPL-1 owns `tools/report_preflight.py` and `tests/test_report_content_contract.py`. At the planning base its writer commits `674470f0` and `82b35258` are on the branch, and no v49 implementation or verification report exists yet, so v49's delivery was still in flight while this guide was planned. This guide's three cards own `tools/report_kit.py`, `tests/test_report_kit.py`, `tools/round_evidence.py`, `tests/test_round_evidence.py`, `tools/workflow_codex.py` and `tests/test_workflow_codex.py`. IMPL-1's test reads `report_preflight.render_draft` and `report_preflight.SCHEMA`. `git diff 03f5bea3 1d681ebc -- tools/report_preflight.py` changes only `unadmitted_writer_errors`, so v49's work so far leaves both byte-identical. The two packages are complementary, as v50 says: v49's refusal names the `round_close.py draft` route, and v50's `CR-01` makes that route reachable for every report-kit signer.

The package stamp `0130` is the coordinator's run identity, shared with the parent cycle plan and G-164's register, which the coordinator writes after this guide. It is not a clock reading. This planner wrote both files on 2026-11-04, starting at 03:24 CET.

The severity filter is `low`, the floor the coordinator set for this package. All four findings of the two sources clear it. IMPL-1 plans v50 `CR-01`, IMPL-2 plans v50 `CR-02`, and IMPL-3 plans v51 `CR-02`. v51 `CR-01` is named in `## Triage notes`.

`python3 references/finding_guard.py open --root .` at the planning base, with both sources committed in the planning clone, lists 61 refs of 1,696 findings. The four findings of v50 and v51 are four of them, each `unplanned` with no guide. None of the other 57 is a recurrence of a carded subject. A keyword pass over each open ref's own Findings row matched one other row:
- the keywords for v50 `CR-01` were `report-kit`, `report_kit`, `signer brief`, `signer-brief`, `facts schema`, `mechanical-report`, `render_report`, `facts-signed`, `superseded report` and `v1 facts`;
- the keywords for v50 `CR-02` were `parked`, `parks nothing`, `gate / card ref`, `card ref`, `decision register`, `repair-preflight`, `register column` and `r6`;
- the keywords for v51 `CR-02` were `workflow_codex`, `no-delivery`, `no delivery`, `delegated_no_delivery`, `relaunch`, `--decisions`, `inner_redispatch`, `redispatch`, `repair execution budget` and `amend-request`;
- the one match is `docs/audits/pragmatic-review-report-v49.md#CR-01` (`render_report`, `facts-signed`, `superseded report`). That is the complementary subject named above, the refusal text of `unadmitted_writer_errors`, which v49's IMPL-1 plans. It is not the brief.

This guide proposes nothing `rejected`, `discharged` or `landed` and writes no decision row. The `landed` row for v51 `CR-01` is the coordinator's inline closure, which `references/inline-repair.md` says "is not a proposed decision row". The decisions this guide relies on are listed in `## Triage notes`. No card waits for an operator decision.

Mateusz's standing direction is "Bez efektu produkcyjnego nie ma zmiany". Each card's Definition of Done therefore ends in a production effect, read at fixture level in this repository through the source finding's own reading:
- IMPL-1's fixture is the brief `round_close.py report-kit` writes, through the same `report_kit.generate` that command calls. It also reads the renderer that `round_close.py draft` and the mechanical `round_close.py report` share.
- IMPL-2's fixture is a committed register headed `Gate or card ref`, the consumer's header, and the composed refusal that `round_evidence.py repair-preflight --parked` prints.
- IMPL-3's fixture is the Workflow script `render_workflow` writes for a delegated wave, run under Node with an executor that changed nothing. It returns the `DELEGATED_NO_DELIVERY` hint the orchestrator reads.

Each card's new or updated tests fail against the planning base, so reverting any fix turns named tests red.

The production consumer is `szallasappsource`. The sources record three things the consumer session "NOP Figma parity 1:1" reported against 16.12.0:
- its report author emitted v1 facts (`title`/`delivery_round`/`source`/`summary`/`cards`/`sections`, no `schema`/`role`), so it could not render the same-attempt successor it then owed (v50 `CR-01`);
- its decision register headed the card column `Gate or card ref` (v50 `CR-02`);
- in its round-2 repair, wave `r2-w5`'s IMPL-09 writer returned `DELEGATED_NO_DELIVERY`. The relaunch the `next` hint names was then refused twice, `INNER_REDISPATCH: repeated hunt/repair needs the next cycle; no extra launch in a spent pass` and `INNER_REDISPATCH BLOCKED: extra cycle 2 exceeds 1/1 spent` (v51 `CR-02`).

This planner did not read the consumer repository, and the sources' account is carried as data. Planning re-measured every toolkit-side claim the cards rely on (each card's `#### Reading at guide time`).

Planning base and evidence:
- The planning base is `1d681ebcfafdd6d9fca32f8ca9a4cd62592e5b85`, the closing outcome review of v48. Neither source is committed there yet. Their drafts were committed on top of it in the planning clone only, as `c18680f9eea12f5ccd6450248432029d6559cc90`, so that this guide's refs and gate resolve. v50's draft has SHA-256 `f5a41f7910df8dedd51c29dcaad6a3b1bb0af7983aafd955eedbe188ef051d81` and v51's has `f255926712d7b5e57fd34889de78fa75a8dd9950e53ed8cc0c7e483fb56b0663`. The coordinator commits the sources themselves.
- `git diff --quiet 22a578a5 1d681ebc -- <the six files>` exits 0, so the six files this guide changes are byte-identical to the 16.12.0 release `22a578a506b815719becdd048d62ad85383d4236`. `git diff --quiet 82b35258 1d681ebc -- tools tests references` exits 0, so the trees v51's reviewer measured at `82b35258551073113b528a50732a5a51be8b59db` are the planning base's. v50's reviewer measured at `54b70dc37a92a33fa8325491c4bdff8af65bd2c3`, and its four files are among the six.
- The whole-tree baseline is `03f5bea31262a46e730dcceb3c4563da3dc39841`. Since then, outside `docs/`, `CHANGELOG.md`, `CLAUDE.md` and `version.txt` changed (the 16.12.0 release), and so did v49's `tools/report_preflight.py` and `tests/test_report_content_contract.py` (`674470f0`, `82b35258`). `python3 tools/round_evidence.py gate-reuse --root . --measured 03f5bea31262a46e730dcceb3c4563da3dc39841 --head 1d681ebcfafdd6d9fca32f8ca9a4cd62592e5b85` exits 1 with `"reusable":false`. It names 23 changed gate inputs, those five files and 18 lifecycle paths, so the baseline record sizes the run and is not reused.
- v50's prototype `/Users/botmateusz/workspaces/claude/claude-skills/.plumbrule/tmp.noindex/evidence/c23-1612-20261103/v50/fix.patch` has SHA-256 `4459b733ce505262dcd36c15a7cea1927a123483fd008a3ede9e82aaf0469d83`, and `git apply --check` exits 0 at the planning base. `git apply --numstat` reads `tests/test_report_kit.py` +37/−0, `tests/test_round_evidence.py` +26/−3, `tools/report_kit.py` +3/−1 and `tools/round_evidence.py` +3/−3.
- v51's prototype `/Users/botmateusz/workspaces/claude/claude-skills/.plumbrule/tmp.noindex/evidence/c23-1612-20261103/v51/fix.patch` has SHA-256 `b9f0d4dfce1b06f1bed3074e8323fcd4d21137066c50a3b93110b831f9fa8c74`. Its `CR-02` hunks are `tests/test_workflow_codex.py` +9/−1 and `tools/workflow_codex.py` +1/−1, and `git apply --check --include` of those two paths exits 0 at the planning base. Its `CR-01` hunks, `tools/wave_driver.py` +3/−1 and `tests/test_wave_driver.py` +41/−0, belong to the coordinator's inline repair and to no card.
- Both prototypes are evidence for planning, not deliverables. The cards reuse their approach.
- Every planning reading ran under the published gate's interpreter (`PYTHONPATH=/Users/botmateusz/.claude/skills-runtime/lib/python3.14/site-packages`, `VIRTUAL_ENV` unset, Python 3.14.5, Node v22.22.3). The gate ran in a disposable `git clone --shared` of the planning base at `/Users/botmateusz/workspaces/claude/claude-skills/.plumbrule/tmp.noindex/evidence/c23-1612-20261103/v5051-plan/clone`. The readings that change the tree ran in a second disposable clone beside it, `…/v5051-plan/probe`. A signer and a protected verifier run against the repository, so nothing was written inside it and no whole suite ran. Every planning test ran by name, and the only whole modules run were the staged gate's Markdown readers over this guide and its Goal doc. Both clones are deleted after the guide's gate.

Attempted cycles, derived per subject from the lineage. An attempted cycle wrote a card for the subject, executed it, recorded an outcome, and the subject still did not close.

| Subject | Earlier cycle that named it | Card ref and recorded outcome | Attempted |
|---|---|---|---|
| v50 `CR-01`, the report-kit signer brief naming no facts schema | `1769792d` (2026-10-20, `[IMPL-11]`) built `round_close.py report-kit` and the brief's Output sentence; `git log -S'exactly once.' -- tools/report_kit.py` prints only that commit, and its card names `schema` 0 times. `f7290695`, `7fef9634` (`[IMPL-9]`), `307a277e` (`[IMPL-13]`) and `dd2b8923` (`[IMPL-8]`) later changed the brief for card selection, the single author and the `--report` draft. `git log -S'mechanical-report-v1' -- tools/report_kit.py tests/test_report_kit.py` prints nothing. `docs/audits/pragmatic-review-report-v49.md`'s Summary states that the mechanical schema "is the shape the report-kit brief produces", the premise v50 corrects, and v49 cards only the refusal text | `docs/impl-guides/operator-findings-20261020-1434-self-closing-delivery-and-consumer-routes-impl-guide-20261020-1519.md#IMPL-11` is `verified` in its verification reports of 2026-10-21 02:54 and 14:54. `docs/impl-guides/pragmatic-review-report-v23-impl-guide-20261028-0830.md#IMPL-8` and `#IMPL-13` are `verified` in its verification report of 2026-10-28 19:51. Each closed what it named, so each converged, and none named the schema: not attempted, never carded | 0 |
| v50 `CR-02`, the three `parks nothing` refusals naming no register column | `2a3a54d2` (2026-10-09, `[IMPL-1, IMPL-2]`) built `parked_decision_entries` and its refusals; `git log -S'parks nothing' -- tools/ tests/` prints only that commit. `fda533f5` (`[IMPL-18]`) documented R6 with the exact header `Gate / card ref` | `docs/impl-guides/operator-findings-20261009-1122-toolkit-defect-repair-impl-guide-20261009-1137.md#IMPL-1` recorded `partial` three times (verification reports of 2026-10-10 01:43 and 07:53 and 2026-10-11 21:47) for `resume_machine` replaying a parked attempt, which is another subject, and then `verified` (2026-10-12 01:03). It closed what it named and never named the column: not attempted, never carded | 0 |
| v51 `CR-02`, the no-delivery `next` hint promising a relaunch unconditionally | `cbe54246` (2026-10-28, `[IMPL-10]`) added the hint for `docs/audits/pragmatic-review-report-v27.md#CR-01`; `git log -S'stopped for an operator answer' -- tools/ tests/` prints only that commit | `docs/impl-guides/pragmatic-review-report-v23-impl-guide-20261028-0830.md#IMPL-10` is `verified` in its verification report of 2026-10-28 19:51, and v27 `CR-01` is no longer open. That cycle closed what it named, so it converged. v51 records that its replay covered only a first-attempt wave, never the repair-attempt case: not attempted, never carded | 0 |

No subject reaches three attempted cycles, nor two attempted cycles that each ended with a fresh finding, so the non-converging gate does not fire. Every earlier cycle changed tool and test files, so no subject has a paperwork cycle.

Tiers. All three cards are `economy`.
- IMPL-1 changes one sentence of `_brief` in `tools/report_kit.py` and adds one test to `tests/test_report_kit.py`.
- IMPL-2 rewords three refusals in `tools/round_evidence.py`. In `tests/test_round_evidence.py` it adds one test and updates three expected strings.
- IMPL-3 replaces one string in `tools/workflow_codex.py` and the one expected string that pins it in `tests/test_workflow_codex.py`.
- Each card is two files with revert-checkable tests, and its source fixes every word and assertion, so no design choice is left open. That is the shape v49's IMPL-1 and the first 16.12.0 guide's IMPL-6 and IMPL-9 to IMPL-13 were tiered `economy`.
- No card repeats one that recorded `failed` or `partial`, and no triage line names an architectural reason.
- Under `#X-09`, `economy` runs on Codex Luna (the newest Luna release the live catalogue offers) at its strongest accepted effort, through the Claude Workflow delegated pipeline. That is the same pair `standard` would take. `judgment_tier_fields` (`tools/wave_driver.py`) floors an `economy` card's judged tier to `standard` for the verifier. No card runs natively.

Wave derivation. The three cards are checked against the four relations Step 4 names.
- File ownership gives three components and three agents:
  - Agent 1 owns `tools/report_kit.py` and `tests/test_report_kit.py`;
  - Agent 2 owns `tools/round_evidence.py` and `tests/test_round_evidence.py`;
  - Agent 3 owns `tools/workflow_codex.py` and `tests/test_workflow_codex.py`.
- The sets are disjoint, and no card's tests read what another card changes:
  - `git grep -l -e report_kit -e report-kit -e signer-brief -- tests` names `tests/test_delivery_flow_e2e.py`, `tests/test_report_kit.py` and `tests/test_round_close.py`.
  - `git grep -l -e parked_decision_entries -e 'parks nothing' -- tests` names `tests/test_review_cycle_phase_contract.py` (a comment) and `tests/test_round_evidence.py`.
  - `git grep -n -e 'stopped for an operator answer' -e 'under a repair execution budget' -- tools tests references '*/SKILL.md'` prints only `tools/workflow_codex.py:1144` and `tests/test_workflow_codex.py:2078`.
- Dependency: none.
- Relation 1 (a card records a measurement over another card's bytes): none. No Definition of Done states a byte count, payload size or headroom figure over a repository path.
- Relation 2 (a card extends an artifact a sibling creates this round): none. No card creates a tracked file.
- Relation 3 (a card's edit moves a value recorded elsewhere) was derived by running the readers that write and pin the values, at the planning base:
  - `CLAUDE.md`'s context-budget one-liner, in its list form, prints `[]` for each of the six files. None of them lies on an invocation path, no `SKILL.md` changes, and no context re-record is owed.
  - The pinned text:
    - `git grep -n -e 'Write only in the report-kit output directory' -e 'report section from the live implementation-report template' -- tools tests references '*/SKILL.md'` prints only `tools/report_kit.py:97` and `:98`, so no test pins the brief's sentence.
    - `git grep -n -e 'it names no single card' -e 'it carries no question' -e 'it carries no re-test command' -- tools references tests` finds the three refusals in `tools/round_evidence.py` and their one pin in `tests/test_round_evidence.py` (`test_repair_preflight_admits_an_attempt_omitting_exactly_its_parked_cards`), both inside IMPL-2's Scope.
    - The hint is pinned only by `test_an_executor_that_changed_nothing_names_the_decisions_relaunch`, inside IMPL-3's Scope (the grep above).
  - Look-alike text. `ParkedDecisionCardTests.test_an_unparked_dirty_card_still_cannot_be_omitted` in `tests/test_review_cycle_phase_contract.py` matches `carries no question` and `carries no re-test command` against the phase contract's own `a parking decision entry carries no {label}` in `references/review-cycle-phase-contract.py`, which no card changes. No file under `tests/fixtures/` names `report_kit`, `signer-brief`, `Gate / card ref`, `DELEGATED_NO_DELIVERY` or the hint.
  - The tests whose values could move:
    - `round_close.py report-kit` calls `report_kit.generate`. `tests/test_delivery_flow_e2e.py` runs it and reads the kit's route, never the brief's text, and every brief digest is computed from the brief it reads. `tests/test_round_close.py` reads a `report-kit-route-v1` route.
    - Only `repair_preflight` reads the reasons `parked_decision_entries` returns. `committed_parked_cards`, and `round_close.py`'s replay through it, read only the parked rows. Under the prototype, `RoundEvidenceTests.test_a_replay_reads_back_the_entries_parking_its_omitted_cards` passes.
    - The generated script's `status` is read by `tools/delegated_routing.py` and `tools/wave_driver.py`. No tool or reference reads its `next` field: `git grep -n -e '\["next"\]' -e 'get("next")' -- tools references` prints nothing. No tool records a digest of the rendered Workflow script under those names: `git grep -n -e workflow_sha256 -e script_sha256 -e workflow_digest -e script_digest -- tools` prints nothing. `WorkflowCodexTests.test_an_executor_that_changed_nothing_starts_no_later_stage` passes under the prototype.
    - The prose-assertion sweep `tests.test_lightweight_contract.ProseAssertionSubjectTests` passes under all three prototypes together (IMPL-1's new test reads generated text and is declared `prose-contract`).
  - v51's own `test.log` (SHA-256 `f4bd1d30f7218a1d3099878bba8b2aaa3fefe83f0a934913d54d2b467ea4dc5a`) records the reviewer's runs with both v51 fixes applied at `82b35258`, carried here as data. `tests.test_workflow_codex` read `Ran 62 tests` `OK`, `tests.test_codex_wave` `Ran 74 tests` `OK`, `tests.test_wave_driver_routes` `Ran 17 tests` `OK` and `tests.test_delivery_flow_e2e` `Ran 18 tests` `OK`. This planner ran none of those modules whole.
- Relation 4 (a card whose subject exists only after a sibling's removal): none.
- No pair of Definition-of-Done claims is mutually unsatisfiable, because each card's claims read only its own files' bytes.

One wave therefore holds all three cards, one agent each.

Wall clock, for sizing only (no card is measured against it). The baseline gate spent 3.1 s in `tests.test_report_kit` (10 tests), 318.6 s in `tests.test_round_evidence` (220 tests) and 225.3 s in `tests.test_workflow_codex` (62 tests).

The repository declares no whole-set acceptance command, so `**Acceptance sweep:**` is `none`. The cards' own readings and tests are their measurement.

## Triage notes

Decisions this guide relies on, never restated here as decisions:
- `docs/audits/operator-decisions-20261104-0130-v50-v51-admission.md#G-164`, which the coordinator commits before this package. It admits v50 and v51 `CR-02` as one delivery in 16.12.2, under G-162's standing release authority, and routes v51 `CR-01` to the inline repair. It replaces the earlier G-163 draft, which was never committed.
- `docs/audits/operator-decisions-20261104-0040-v49-admission-and-release-authority.md#G-162`: the coordinator releases 16.12.1 and later patch versions without asking again, and every other decision is deferred to the operator.
- `docs/audits/operator-decisions-20261103-1150-c23-cycle-delegation-and-admission.md#X-09`: economy and standard implementation under this session's invocation `claude-code:42d256a2-f705-40ec-a846-7f6bfc36a6a5` runs on Codex Luna at its strongest accepted effort, through the Claude Workflow delegated pipeline. `high` stays native Claude, and protected roles stay under the delegated capability floor.

**Deliberately not carded here, and named so the absence is not read as completion.** `docs/audits/pragmatic-review-report-v51.md#CR-01` (❌ crit.) takes the coordinator's inline repair under `references/inline-repair.md` instead of a card, as G-164 directs. The coordinator closes it with an ordinary `landed` row in G-164's register, `docs/audits/operator-decisions-20261104-0130-v50-v51-admission.md`. At the planning base it reads open. Its reading, `python3 -m unittest tests.test_wave_driver.WriterWaitBoundaryTests.test_a_writer_brief_continues_past_a_reports_handoff_instead_of_waiting`, exits 1 with `AttributeError: module 'tests.test_wave_driver' has no attribute 'WriterWaitBoundaryTests'`, and `finding_guard.py open` lists it `unplanned` with `no guide`. No card's Scope names `tools/wave_driver.py` or `tests/test_wave_driver.py`, so it stays a finding no active card plans, which is the inline route's subject rule. This guide writes no row for it.

Choices the sources left to the planner, taken here and not operator decisions:
- **Three agents in one wave.** The three carded findings share no file, function or test, so they are three components and three agents. The first 16.12.0 guide packed its independent cards the same way. If one delegated workstream is refused, the others stay admitted.
- **Only v51 `CR-01` takes the inline route.** v50 places its `CR-01` within `references/inline-repair.md`'s bound, but G-164 admits it as delivery work, and a finding an active card plans is no inline subject. v50 `CR-02` and v51 `CR-02` fall outside the bound, because each changes existing lines of its test file.
- **v50 `CR-01`: the schema stays a typed literal in the brief, bound by the test.** v50's third `## Priced and kept` row keeps the instruction in the brief and has the new test compare it with `report_preflight.SCHEMA`. A renamed schema then reddens the test instead of silently leaving the brief behind. Code that writes `"schema"` into the author's output, and a `report-author` refusal for v1 facts, stay out.
- **v51 `CR-02`: the source's sentence, and nothing else in the return.** The hint gains the condition and the cap route in v51's words, and `status`, `results` and the no-delivery condition keep their bytes. The sentence was checked against `tools/inner_redispatch.py` at planning (IMPL-3's Reading): in the state `### Internal redispatch bound` produces after a writer's one relaunch, every relaunch is refused, so "At the cap no relaunch is admitted" holds there.
- **The command the operator meets.**
  - `round_close.py report-kit` passes its arguments to `report_kit.generate`, so the brief IMPL-1's test reads is the brief that command writes.
  - `round_evidence.py repair-preflight --parked` prints `round evidence blocked: ` followed by `repair_preflight`'s message and exits 1: `RoundEvidenceError` subclasses `ValueError`, which the command's handler catches. The composed message IMPL-2's updated test pins whole is therefore the line the operator reads.
  - IMPL-3's test executes the generated script itself and reads the object it returns, the value the orchestrator reads.
  - No card adds a subprocess assertion.
- **Only the named sentence, the three named refusals and the one hint change.** Every other line of `_brief`, every other refusal of `parked_decision_entries`, and every other line of the script `render_workflow` writes keep their bytes. That includes the `no single entry … is committed` refusal, the conditions, their order and the parked rows.

Source assumptions carried into the cards:
- IMPL-1: a report author that reads the pinned sentence writes `mechanical-report-v1` facts. The seven `facts-signed.json` files this work root retains already do (IMPL-1's Reading). Whether a model follows an instruction is not testable here.
- IMPL-3: an orchestrator that reads the hint takes the route it names. The hint is display text, and that step is not testable here either.

## Open at planning

- v49's wave was in flight while this guide was planned. The coordinator commits this package, and prepares its wave, only after that wave closes, and only with no other wave, close-round or protected owner in flight. If a commit changes any of the six files before the wave is prepared, the writer starts from the then-current HEAD and re-runs its card's Reading before editing.
- The inline repair of v51 `CR-01` changes `tools/wave_driver.py` and `tests/test_wave_driver.py`, outside every card's Scope. Under `references/inline-repair.md` **Placement** it never lands between any wave's `prepare` and its close, v49's in-flight wave included, never during `close-round`, and never between a protected verifier's or outcome owner's start and its report commit. For this package that means before its wave is prepared or after its close. Landed before `prepare`, its sentence reaches this wave's own writer briefs, which `render_brief` renders.
- G-164, the parent cycle plan `docs/impl-guides/review-cycle-delivery-20261104-0130.md` and the live ledger are the coordinator's, written after this guide. None of them exists at the planning base.
- An observation outside both sources, for the coordinator to route. `inner_redispatch.admit` admits a `planned` cycle 0 relaunch for a writer batch that holds only a `repair` cycle 1 row under the same feedback. That is v51's own probe line `first=('repair', 1) relaunch planned 0: ADMITTED used=1 limit=1`, which v51's report does not mention, and IMPL-3's Reading repeats it. That state arises only when a wave's first dispatch was budgeted `repair` 1, not the `planned` 0 that `### Internal redispatch bound` gives a planned wave's first dispatch. No card plans it, and this guide mints no finding for it. Under the standing direction of 2026-10-22, a toolkit defect found mid-delivery goes to `pragmatic-review`.
- `CLAUDE.md`'s current-state lines, `version.txt` (16.12.2) and `CHANGELOG.md` change at the release step, after IMPL-1, IMPL-2 and IMPL-3 are verified and `CLAUDE.md`'s readers run (G-162). Only once a release exists is the session "NOP Figma parity 1:1" sent the version.

Outside this guide's scope, and named so their absence is not read as completion:
- the 57 other refs `finding_guard.py open` lists at the planning base;
- every `## Priced and kept` row of v50 and v51:
  - v50's `round_close.render_report` with `validate_facts_shapes`, a `Superseded report` allowance in `render_report`, and pinning the schema by code or by a `report-author` refusal;
  - v51's per-card extract of the verification report, the reservation refund, a `package-intake.md` amendment named in the hint, and `untrusted-content.md` step 3 for interactive readers;
  - so `tools/round_close.py`, `tools/report_preflight.py`, `tools/inner_redispatch.py` and `references/untrusted-content.md` stay byte-identical;
- every dropped additive recommendation of v50 and v51, so `references/continuous-mode.md`, `references/report-draft-preflight.md`, `references/implementation-report-authorship.md` and `references/execution-cost-controls.md` stay byte-identical, and no orchestrator-clarification `--decisions` line is written for later cards;
- the phase contract's own parking refusals in `references/review-cycle-phase-contract.py`.

## Requirement trace

| Source | Production caller and owner | Observable | Integration owner |
|---|---|---|---|
| `docs/audits/pragmatic-review-report-v50.md#CR-01` | `report_kit._brief`, called by `report_kit.generate`, which `round_close.py report-kit` runs to write `signer-brief.md` for every implementation report's author. The facts the brief pins render through `report_preflight.render_draft`, called by `round_close.py draft` and by `round_close.py report` for `mechanical-report-v1` facts. IMPL-1, Agent 1 | v50 `CR-01` reading, on IMPL-1's Definition of Done | Orchestrator integration owner |
| `docs/audits/pragmatic-review-report-v50.md#CR-02` | `round_evidence.parked_decision_entries`, called by `repair_preflight`, which `round_evidence.py repair-preflight --parked` runs. Its refusal reaches the operator as `round evidence blocked: …` with exit 1. IMPL-2, Agent 2 | v50 `CR-02` reading, on IMPL-2's Definition of Done | Orchestrator integration owner |
| `docs/audits/pragmatic-review-report-v51.md#CR-02` | `workflow_codex.render_workflow`, called by `wave_driver.render_launch_script` when `wave_driver.py prepare` renders a delegated wave's Workflow script, and by `workflow_codex.resume_workflow` for a resumed stage. The Claude Workflow tool runs that script. An executor that delivered nothing makes it return `DELEGATED_NO_DELIVERY` with the `next` hint the orchestrator reads. IMPL-3, Agent 3 | v51 `CR-02` reading, on IMPL-3's Definition of Done | Orchestrator integration owner |

One leg of v50 `CR-01` is a model reading an instruction: between the brief and the facts. IMPL-1 tests the instruction and the renderer on either side of that leg, and the leg itself is not testable (IMPL-1's Edge cases). v51 `CR-02`'s last leg, an orchestrator reading the hint, is display, and the same holds for it (IMPL-3's Edge cases).

## Cards

### IMPL-1: The report-kit signer brief pins the facts schema that renders a same-attempt successor section

**Source:** `docs/audits/pragmatic-review-report-v50.md#CR-01`
**Severity/Priority:** ⚠️ med.
**Workstream:** A — The signer brief names one facts schema
**Wave:** 1
**Reasoning tier:** economy
**Test baseline:** `Ran 5926 tests in 2506.9s across 118 modules (0 failed)`, `python3 tools/concurrent_test_run.py`, measured at `03f5bea31262a46e730dcceb3c4563da3dc39841` (v48's wave 1 run `c23-v48-w1`, final close; log `/Users/botmateusz/workspaces/claude/claude-skills/.plumbrule/tmp.noindex/evidence/c23-1612-20261103/records.noindex/c23-v48-w1/close-round/full-gate.log`, SHA-256 `1d6924e818164511ce7fa5fd280e3dd676e0ddf840b09f0ed0b981ecce02a596`, record `full-gate-run-v1` with exit 0). `gate-reuse` does not admit it at the planning base (exit 1, `"reusable":false`; `CHANGELOG.md`, `CLAUDE.md`, `version.txt`, v49's two files and 18 lifecycle paths changed), so the round's own integrated whole-tree run is its measurement. Modules: `tests.test_report_kit` 3.1 s; the seconds figure is retained only to size the run.

#### Context

`round_close.py report-kit` writes the brief that every implementation report's single author reads, through `_brief` in `tools/report_kit.py`. Its `## Output: facts-signed.json` section says only: "Write only in the report-kit output directory. Use every Summary label and report section from the live implementation-report template exactly once." It names no facts schema, and two exist:
- `mechanical-report-v1` facts (`"schema"`, `"role"`, `sources`, `sections`, `handoff`) render through `report_preflight.render_draft`. `round_close.py draft` calls it, and so does `round_close.py report` when the facts carry that schema. It renders any section the facts supply, a `## Superseded report` one included.
- v1 facts (`title`, `delivery_round`, `source`, `summary`, `cards`, `sections`) render only through `round_close.render_report`, from `round_close.py report`. It refuses every section the implementation-report template lacks, and the template has no `Superseded report`.

A v1 author therefore cannot render the same-attempt successor that v49's refusal routes it to. `draft` refuses its facts outright, and `render_report` refuses the section (Reading). The brief was born schema-less, and every author this work root retains wrote `mechanical-report-v1` facts by its own choice (Reading). The source records that the consumer's author wrote v1 facts and paid for a hand conversion.

#### Reading at guide time

`docs/audits/pragmatic-review-report-v50.md#CR-01` — From the repository root: `python3 -m unittest tests.test_report_kit.ReportKitTests.test_the_brief_pins_the_facts_schema_that_renders_a_successor_section`. The observable is that test's exit status and result line, an exact structural reading. Revert probe: with the brief sentence restored it fails `AssertionError: {'schema': 'mechanical-report-v1', 'role': 'implementation'} != {}`

Value at emission: At `54b70dc37a92a33fa8325491c4bdff8af65bd2c3` the test is absent. With only the test added it reads `FAILED (failures=1)`, and with the prototype `OK` (`Ran 1 test`)

Re-run in the planning probe clone at `c18680f9`, the planning base plus both sources:
- as it stands: exit 1, `FAILED (errors=1)`, with `AttributeError: type object 'ReportKitTests' has no attribute 'test_the_brief_pins_the_facts_schema_that_renders_a_successor_section'`;
- with only the prototype's `tests/test_report_kit.py` half applied: exit 1, `FAILED (failures=1)`, with `AssertionError: {'schema': 'mechanical-report-v1', 'role': 'implementation'} != {}`;
- with its `tools/report_kit.py` half added: exit 0, `OK` (`Ran 1 test`).

Planning probes, run under the same interpreter:
- With all three prototypes applied, `ReportKitTests.test_the_signer_brief_keeps_the_drafter_record` and `ReportKitTests.test_attempt_context_selects_its_cards_in_both_briefs`, run by name with `WorkflowCodexTests.test_an_executor_that_changed_nothing_starts_no_later_stage`, exit 0 with `Ran 3 tests` and `OK`. `python3 -m unittest tests.test_lightweight_contract.ProseAssertionSubjectTests` exits 0 with `Ran 10 tests` and `OK`. `python3 -m ruff format --check` and `python3 -m ruff check` over the six files pass, and so does `python3 -m mypy` over the three tool files (`Success: no issues found in 3 source files`).
- The consumer's two routes, at the planning base, over a fixture guide and v1 facts that carry every template label and section plus a `Superseded report` section:
  - `report_preflight.render_draft` raises `DraftError: expected mechanical-report-v1 and an explicit report role`;
  - `round_close.render_report` raises `RoundCloseError: report/facts: Superseded report names no template section`;
  - `round_close.template_shape` reads 12 sections from `start-impl/SKILL.md`, and `Superseded report` is not one of them;
  - the same section, in facts carrying `"schema": "mechanical-report-v1"` and `"role": "implementation"`, renders through `render_draft` as `## Superseded report`, a blank line and its sentence.
- `find /Users/botmateusz/workspaces/claude/claude-skills/.plumbrule/tmp.noindex/evidence -name facts-signed.json` finds seven files outside the planning clones, v49's `report-kit-v49` among them. `json.load` reads `"schema": "mechanical-report-v1"` and `"role": "implementation"` in each. `grep -c 'mechanical-report-v1'` prints `0` over each of the four retained briefs `report-kit/`, `report-kit-2/`, `report-kit-v48/` and `report-kit-v49/signer-brief.md` under `/Users/botmateusz/workspaces/claude/claude-skills/.plumbrule/tmp.noindex/evidence/c23-1612-20261103/`.

#### What to do

1. In `_brief` (`tools/report_kit.py`), replace the first sentence of the `## Output:` section, "Write only in the report-kit output directory.", with the source's sentence: "Write only in the report-kit output directory, as `mechanical-report-v1` facts (`"schema": "mechanical-report-v1"`, `"role": "implementation"`) that `round_close.py draft` renders." Keep the second sentence, "Use every Summary label and report section from the live implementation-report template exactly once.", and every other line of the brief byte-identical. Write the two pins as backticked `"key": "value"` pairs, the shape step 2's test reads.
2. Write `test_the_brief_pins_the_facts_schema_that_renders_a_successor_section` in `ReportKitTests` (`tests/test_report_kit.py`), the test v50's reading names. Declare it `@assertion_subject(PROSE_CONTRACT_SUBJECT)`, because it reads generated text. Generate a kit with `report_kit.generate` over the class fixture, then:
   - assert with `assertEqual` that the backticked `"schema"` and `"role"` pairs of its `signer-brief.md` equal `{"schema": round_close.report_preflight.SCHEMA, "role": "implementation"}`;
   - render with `report_preflight.render_draft` facts carrying exactly those pinned pairs, the sources `docs/impl-guides/fixture.md` and `none`, a `Summary` with empty `fields`, a `Superseded report` section holding a `This report supersedes …` sentence, and a handoff;
   - assert that the rendered draft carries `## Superseded report`, a blank line and that sentence.
3. Leave `tools/round_close.py`, `tools/report_preflight.py` and every reference byte-identical. v50 keeps `render_report` and its v1 API for callers that send v1 facts directly, and gives it no `Superseded report` allowance.

Follow the pattern in: `test_attempt_context_selects_its_cards_in_both_briefs`, which generates a kit and reads its `signer-brief.md`. The prototype `/Users/botmateusz/workspaces/claude/claude-skills/.plumbrule/tmp.noindex/evidence/c23-1612-20261103/v50/fix.patch` (SHA-256 `4459b733ce505262dcd36c15a7cea1927a123483fd008a3ede9e82aaf0469d83`) carries steps 1 and 2 in its `tools/report_kit.py` and `tests/test_report_kit.py` hunks. It is evidence. The steps above are what the card delivers, and a writer that cannot read the prototype follows them.

A check your sandbox refuses is a pending check through `tools/writer_checks.py`, never a card failure.

Before rewording any sentence, run `grep -rn` for it under `tests/`. A sentence that a test outside this card's Scope pins stays byte-identical. Never edit `CLAUDE.md`, `tests/fixtures/skill-behaviour/context-budget.json` or `tests/test_skill_behaviour.py`.

#### Scope
- Files: `tools/report_kit.py`, `tests/test_report_kit.py`
- New files: none
- Dependencies: none

#### Definition of Done
- [ ] The `## Output:` section of the brief `report_kit.generate` writes carries the source's sentence, naming `mechanical-report-v1`, the backticked pairs `"schema": "mechanical-report-v1"` and `"role": "implementation"`, and `round_close.py draft`. Every other line of `_brief`'s output is byte-identical to the planning base's.
- [ ] `test_the_brief_pins_the_facts_schema_that_renders_a_successor_section` exists in `ReportKitTests` and passes. It asserts with `assertEqual` that the brief's pinned pairs equal `{"schema": report_preflight.SCHEMA, "role": "implementation"}`, and that facts carrying those pairs plus a `Superseded report` section render that section through `render_draft`. Against the planning base's `tools/report_kit.py` it fails with `AssertionError: {'schema': 'mechanical-report-v1', 'role': 'implementation'} != {}`.
- [ ] `tests.test_report_kit` passes whole, its other tests with their assertions byte-identical, and `tests.test_lightweight_contract.ProseAssertionSubjectTests` passes.
- [ ] The corpus sweeps the gate commands declare pass at the round's result commit: `tests.test_falsifiable_card_contract`, `tests.test_finding_guard`, `tests.test_gate_reader_scope_contract`, `tests.test_goal_loop_contract`, `tests.test_lightweight_contract`, `tests.test_report_content_contract`, `tests.test_report_content_contract_2`, `tests.test_review_cycle_change_brief_contract` and `tests.test_runtime_execution_contract`. The list is derived from the live census of `GATE_COMMANDS` modules that declare `corpus-sweep` tests at the planning base.
- [ ] Existing tests pass; the integrated whole-tree run and quality gates pass at the round's result commit.
- [ ] Production effect: v50 `CR-01`'s reading, run from the toolkit repository root at the round's result commit under the published gate's interpreter, prints `OK`. Its fixture is the production case. It reads the schema that the brief `round_close.py report-kit` writes pins, and that schema's renderer, shared by `round_close.py draft` and the mechanical `round_close.py report`, keeping a same-attempt successor's `## Superseded report` section.

#### Edge cases
- A brief generated with `--report` names a draft and carries the same pinned sentence. The `## Output:` section is unconditional, and `test_the_signer_brief_keeps_the_drafter_record` compares both brief shapes line for line outside the draft lines.
- The new sentence carries no uppercase brace placeholder, so `generate` does not refuse the brief with `generated brief has an unfilled placeholder`.
- `round_close.py report` still renders v1 facts sent to it directly through `render_report`. The `render_report(` callers in `tests/test_round_close.py`, `tests/test_implementation_authorship.py` and `tests/test_delivery_flow_e2e.py` pass unchanged.
- A schema renamed in `report_preflight.SCHEMA` without the brief reddens the new test, because the brief types the literal and the test compares it with the constant.
- Not testable, and why: whether a report author that reads the pin then writes `mechanical-report-v1` facts. That is a model following an instruction. The card tests the instruction, and the renderer the instruction names.

#### Test scenarios
- **Unit:** the brief `report_kit.generate` writes over the class fixture pins exactly `{"schema": "mechanical-report-v1", "role": "implementation"}` in backticked pairs. With the planning base's sentence it pins nothing, and the test fails `AssertionError: {'schema': 'mechanical-report-v1', 'role': 'implementation'} != {}`.
- **Integration:** facts carrying the pinned pairs, the sources `docs/impl-guides/fixture.md` and `none`, a `Summary` with empty fields and a `Superseded report` section render through `report_preflight.render_draft` with that section and its sentence.

#### Dependencies
- Blocked by: none
- Blocks: nothing

### IMPL-2: A parking refusal names the decision-register column it read

**Source:** `docs/audits/pragmatic-review-report-v50.md#CR-02`
**Severity/Priority:** 💡 low
**Workstream:** B — The parking refusal names its column
**Wave:** 1
**Reasoning tier:** economy
**Test baseline:** `Ran 5926 tests in 2506.9s across 118 modules (0 failed)`, `python3 tools/concurrent_test_run.py`, measured at `03f5bea31262a46e730dcceb3c4563da3dc39841` (v48's wave 1 run `c23-v48-w1`, final close; log `/Users/botmateusz/workspaces/claude/claude-skills/.plumbrule/tmp.noindex/evidence/c23-1612-20261103/records.noindex/c23-v48-w1/close-round/full-gate.log`, SHA-256 `1d6924e818164511ce7fa5fd280e3dd676e0ddf840b09f0ed0b981ecce02a596`, record `full-gate-run-v1` with exit 0). `gate-reuse` does not admit it at the planning base (exit 1, `"reusable":false`; `CHANGELOG.md`, `CLAUDE.md`, `version.txt`, v49's two files and 18 lifecycle paths changed), so the round's own integrated whole-tree run is its measurement. Modules: `tests.test_round_evidence` 318.6 s; the seconds figure is retained only to size the run.

#### Context

`round_evidence.py repair-preflight --parked <register>#D-nn` parks a dirty card behind a committed decision-register entry, which `parked_decision_entries` in `tools/round_evidence.py` reads. It reads three columns by their exact headers: `Gate / card ref`, `The exact question` and `Re-test command`. An entry that fails one of them parks nothing, with one of three reasons: "it names no single card of <guide>", "it carries no question" or "it carries no re-test command". `repair_preflight` ends its refusal with that reason, and the command prints the refusal as `round evidence blocked: …` and exits 1.

None of the three reasons names the column it read. `references/continuous-mode.md` names the exact header `Gate / card ref` only in R6, at line 243. Its records table, at line 47, describes the field in prose as "the gate or card ref", which is the header the source records for the consumer's register (Reading). Under that header, `rows[0].get("Gate / card ref")` is `None`. The refusal then says the entry names no single card, which reads as a wrong card rather than a wrong header.

#### Reading at guide time

`docs/audits/pragmatic-review-report-v50.md#CR-02` — From the repository root: `python3 -m unittest tests.test_round_evidence.RoundEvidenceTests.test_a_parking_refusal_names_the_register_column_it_read tests.test_round_evidence.RoundEvidenceTests.test_repair_preflight_admits_an_attempt_omitting_exactly_its_parked_cards`. The observable is the exit status and result line, an exact structural reading (`assertEqual` on the returned tuple and on the whole refusal string). Revert probe: with the three old messages restored, both fail with `AssertionError`, because each reason ends `it names no single card of docs/impl-guides/guide.md`

Value at emission: At `54b70dc37a92a33fa8325491c4bdff8af65bd2c3` the first test is absent. With only the tests changed it reads `FAILED (failures=2)`, and with the prototype `OK` (`Ran 2 tests`)

Re-run in the planning probe clone at `c18680f9`, the planning base plus both sources:
- as it stands: exit 1, `FAILED (errors=1)`, with `AttributeError: type object 'RoundEvidenceTests' has no attribute 'test_a_parking_refusal_names_the_register_column_it_read'`; the second test passes;
- with only the prototype's `tests/test_round_evidence.py` half applied: exit 1, `FAILED (failures=2)`. The new test fails `AssertionError: Tuples differ`, its reason ending `it names no single card of docs/impl-guides/guide.md`, and the updated test fails at `D-03` with an `AssertionError` on the same ending;
- with its `tools/round_evidence.py` half added: exit 0, `OK` (`Ran 2 tests`).

Planning probes, under all three prototypes:
- Each refusal is pinned on its own. With only the question refusal restored to `it carries no question`, `test_repair_preflight_admits_an_attempt_omitting_exactly_its_parked_cards` fails at `D-06` (`FAILED (failures=1)`). With only the re-test refusal restored to `it carries no re-test command`, it fails at `D-04` (`FAILED (failures=1)`). That test's `assertEqual` sits outside its `subTest` block, so the first wrong reason ends the test, and it checks `D-03`, `D-04` and `D-06` in that order.
- `tests.test_round_evidence.RoundEvidenceTests.test_a_replay_reads_back_the_entries_parking_its_omitted_cards` and `tests.test_review_cycle_phase_contract.ParkedDecisionCardTests.test_an_unparked_dirty_card_still_cannot_be_omitted`, run by name: exit 0, `Ran 2 tests`, `OK`.
- `git grep -n 'Gate / card ref' -- ':!docs' ':!tests'` prints three lines: `references/continuous-mode.md:243` (R6), and `tools/round_evidence.py:2734` and `:2762`. Line 47 of `references/continuous-mode.md` reads "the gate or card ref, the exact question, the conservative default held while it is unanswered, and the entry's own re-test command".

#### What to do

1. In `parked_decision_entries` (`tools/round_evidence.py`), reword the three `parks nothing` reasons to name the exact column each one reads, in the source's words:
   - `it names no single card of {guide}` becomes `` no single card of {guide} in `Gate / card ref` ``;
   - `it carries no question` becomes `` no `The exact question` text ``;
   - `it carries no re-test command` becomes `` no `Re-test command` code span ``.
   Each keeps its `{reference} parks nothing: ` prefix. The conditions, their order, the `no single entry … is committed …` reason and the parked rows keep their bytes.
2. In `test_repair_preflight_admits_an_attempt_omitting_exactly_its_parked_cards` (`tests/test_round_evidence.py`), update the expected reasons of `D-03`, `D-04` and `D-06` to step 1's texts. Leave every other expectation of that test byte-identical.
3. Write `test_a_parking_refusal_names_the_register_column_it_read` in `RoundEvidenceTests`, the test v50's reading names. Commit a decision register whose header reads `| # | Gate or card ref | The exact question | Re-test command |` and whose `D-01` row names `<guide>#IMPL-2`, with a question and a code-spanned re-test command. Then assert with `assertEqual` that `parked_decision_entries` over `<register>#D-01` returns `` ([], ["<register>#D-01 parks nothing: no single card of <guide> in `Gate / card ref`"]) ``.
4. Leave `references/continuous-mode.md`, `references/review-cycle-phase-contract.py` and `tests/test_review_cycle_phase_contract.py` byte-identical. The source drops the records-table rewording, and the phase contract's own `a parking decision entry carries no …` refusals belong to another reader.

Follow the pattern in: the register fixture and `self.commit` of `test_repair_preflight_admits_an_attempt_omitting_exactly_its_parked_cards`. The prototype `/Users/botmateusz/workspaces/claude/claude-skills/.plumbrule/tmp.noindex/evidence/c23-1612-20261103/v50/fix.patch` (SHA-256 `4459b733ce505262dcd36c15a7cea1927a123483fd008a3ede9e82aaf0469d83`) carries steps 1 to 3 in its `tools/round_evidence.py` and `tests/test_round_evidence.py` hunks. It is evidence. The steps above are what the card delivers, and a writer that cannot read the prototype follows them.

A check your sandbox refuses is a pending check through `tools/writer_checks.py`, never a card failure.

Before rewording any sentence, run `grep -rn` for it under `tests/`. A sentence that a test outside this card's Scope pins stays byte-identical. Never edit `CLAUDE.md`, `tests/fixtures/skill-behaviour/context-budget.json` or `tests/test_skill_behaviour.py`.

#### Scope
- Files: `tools/round_evidence.py`, `tests/test_round_evidence.py`
- New files: none
- Dependencies: none

#### Definition of Done
- [ ] The three reasons of `parked_decision_entries` read step 1's texts, each after `<reference> parks nothing: `. The conditions, their order, the `no single entry … is committed …` reason and the parked rows are byte-identical to the planning base's.
- [ ] `test_a_parking_refusal_names_the_register_column_it_read` exists in `RoundEvidenceTests` and passes. A committed register headed `Gate or card ref` returns no parked row and exactly the one reason naming `Gate / card ref`, by `assertEqual` on the returned tuple. Against the planning base's `tools/round_evidence.py` it fails with `AssertionError`.
- [ ] `test_repair_preflight_admits_an_attempt_omitting_exactly_its_parked_cards` passes with its `D-03`, `D-04` and `D-06` reasons updated and every other expectation byte-identical. Against the planning base's `tools/round_evidence.py` it fails with `AssertionError`.
- [ ] `RoundEvidenceTests.test_a_replay_reads_back_the_entries_parking_its_omitted_cards` and `ParkedDecisionCardTests.test_an_unparked_dirty_card_still_cannot_be_omitted` pass unchanged.
- [ ] The corpus sweeps the gate commands declare pass at the round's result commit: `tests.test_falsifiable_card_contract`, `tests.test_finding_guard`, `tests.test_gate_reader_scope_contract`, `tests.test_goal_loop_contract`, `tests.test_lightweight_contract`, `tests.test_report_content_contract`, `tests.test_report_content_contract_2`, `tests.test_review_cycle_change_brief_contract` and `tests.test_runtime_execution_contract`. The list is derived from the live census of `GATE_COMMANDS` modules that declare `corpus-sweep` tests at the planning base.
- [ ] Existing tests pass; the integrated whole-tree run and quality gates pass at the round's result commit.
- [ ] Production effect: v50 `CR-02`'s reading, run from the toolkit repository root at the round's result commit under the published gate's interpreter, prints `OK`. Its fixture is the production case: a committed register headed as the consumer's was, refused with the exact column named. It also reads the refusal `round_evidence.py repair-preflight --parked` prints, ending in each new reason.

#### Edge cases
- A register headed exactly `Gate / card ref`, whose entry names one card of the guide with a question and a code-spanned re-test command, still parks that card. That is `D-02` of the updated test, and its parked row keeps its four keys.
- An entry that fails several columns gets one reason: the first failing one, in the order card, question, re-test command. The new test's register fills its question and re-test cells, so it gets only the card reason.
- Each reason names its own column. Another guide's card (`D-03`) gets `` in `Gate / card ref` ``. A blank question (`D-06`) gets `` no `The exact question` text ``. A re-test cell reading `none yet`, with no code span (`D-04`), gets `` no `Re-test command` code span ``.
- A replay of a committed parked attempt reads back the same parked rows. `committed_parked_cards` reads only the rows `parked_decision_entries` parks, never its reasons.

#### Test scenarios
- **Unit:** a committed register headed `| # | Gate or card ref | The exact question | Re-test command |`, whose `D-01` names `<guide>#IMPL-2`, makes `parked_decision_entries` return `` ([], ["<register>#D-01 parks nothing: no single card of <guide> in `Gate / card ref`"]) ``. With the planning base's reason the test fails `AssertionError: Tuples differ`.
- **Integration:** `repair_preflight` over the existing fixture's `D-03`, `D-04` and `D-06` refuses with `implementation attempt must equal the repair selection; …; <register>#D-nn parks nothing: <reason>`, where each reason is the new text naming its column.

#### Dependencies
- Blocked by: none
- Blocks: nothing

### IMPL-3: The no-delivery hint states when its relaunch is admitted and names the route at the cap

**Source:** `docs/audits/pragmatic-review-report-v51.md#CR-02`
**Severity/Priority:** ⚠️ med.
**Workstream:** C — The no-delivery hint states when its relaunch runs
**Wave:** 1
**Reasoning tier:** economy
**Test baseline:** `Ran 5926 tests in 2506.9s across 118 modules (0 failed)`, `python3 tools/concurrent_test_run.py`, measured at `03f5bea31262a46e730dcceb3c4563da3dc39841` (v48's wave 1 run `c23-v48-w1`, final close; log `/Users/botmateusz/workspaces/claude/claude-skills/.plumbrule/tmp.noindex/evidence/c23-1612-20261103/records.noindex/c23-v48-w1/close-round/full-gate.log`, SHA-256 `1d6924e818164511ce7fa5fd280e3dd676e0ddf840b09f0ed0b981ecce02a596`, record `full-gate-run-v1` with exit 0). `gate-reuse` does not admit it at the planning base (exit 1, `"reusable":false`; `CHANGELOG.md`, `CLAUDE.md`, `version.txt`, v49's two files and 18 lifecycle paths changed), so the round's own integrated whole-tree run is its measurement. Modules: `tests.test_workflow_codex` 225.3 s; the seconds figure is retained only to size the run.

#### Context

`wave_driver.py prepare` renders a delegated wave's Claude Workflow script through `render_launch_script`, which calls `render_workflow` in `tools/workflow_codex.py`. `workflow_codex.resume_workflow` renders the same script for a resumed stage. When the executor delivered no changed or untracked path and the wave is not wholly measure-only, the script returns `{status: 'DELEGATED_NO_DELIVERY', results, next}`. Code reads only `status`. The `next` string is what the orchestrator reads, and today it says, with no condition: "A writer that stopped for an operator answer is relaunched with wave_driver.py prepare <guide> <wave> <base> --cards <card> --decisions <json> under a repair execution budget."

`inner_redispatch.admit` grants that relaunch only while the wave owner still has a repair cycle under the internal redispatch limit, by default 1. After a writer's one relaunch, the ledger holds `planned` cycle 0 and then `repair` cycle 1, the state `### Internal redispatch bound` produces. In that state a relaunch at `repair` 1, `repair` 2 or `planned` 0 is refused, and the operator amendment `amend` refuses a repair attempt with `operator recovery extends only a pending initial attempt` (Reading). A writer that stops there, or in any repair dispatch at the cap, is sent to a route that cannot run. The source records that the consumer followed the hint and was refused twice with exactly those `repair` 1 and `repair` 2 messages.

The route that does run at the cap is in `references/execution-cost-controls.md`. "At the cap, do not start another batch": the card is reported undelivered and repaired in the next delivery round. Only a pending initial attempt can gain internal cycles, through an operator `inner_redispatch.py --amend-request` (`#### Explicit operator continuation`).

#### Reading at guide time

`docs/audits/pragmatic-review-report-v51.md#CR-02` — From the repository root: `python3 -m unittest tests.test_workflow_codex.WorkflowCodexTests.test_an_executor_that_changed_nothing_names_the_decisions_relaunch`. The observable is the exit status and result line, an exact structural reading (`assertEqual` on the whole string). Revert probe: with the old string restored, it fails `AssertionError: 'A wr[165 chars]udget.' != 'A wr[165 chars]udget while the internal redispatch limit leav[241 chars]ons.'`

Value at emission: At `82b35258551073113b528a50732a5a51be8b59db` the test asserts the old sentence and passes. With only its expectation updated it reads `FAILED (failures=1)`, and with the prototype `OK` (`Ran 1 test`)

Re-run in the planning probe clone at `c18680f9`, the planning base plus both sources:
- as it stands: exit 0, `OK` (`Ran 1 test`); the test asserts the old sentence;
- with only the prototype's `tests/test_workflow_codex.py` hunk applied: exit 1, `FAILED (failures=1)`, with `AssertionError: 'A wr[165 chars]udget.' != 'A wr[165 chars]udget while the internal redispatch limit leav[241 chars]ons.'`;
- with its `tools/workflow_codex.py` hunk added: exit 0, `OK` (`Ran 1 test`).

Planning probes, run under the same interpreter:
- The relaunch the hint names, against `inner_redispatch.admit` at the planning base. A probe script over the `tests.test_inner_redispatch.RedispatchFixture` fixture, under a committed verification feedback, reserves and commits the rows a wave owner holds, then asks for a relaunch at `repair` 1, `repair` 2 and `planned` 0 without reserving. It exits 0 (`Ran 4 tests`, `OK`), and the three states print:
  - holding `planned` 0, the planned first dispatch: `repair` 1 is `ADMITTED used=1 limit=1`; `repair` 2 is refused `INNER_REDISPATCH: extra passes must retain consecutive cycle identities`; `planned` 0 is refused `INNER_REDISPATCH: repeated planned work must be an explicit repair cycle`;
  - holding `planned` 0 and then `repair` 1, the contract's state at the cap: `repair` 1 is refused `INNER_REDISPATCH: repeated hunt/repair needs the next cycle; no extra launch in a spent pass`; `repair` 2 is refused `INNER_REDISPATCH BLOCKED: extra cycle 2 exceeds 1/1 spent; extra launch denied. …`; `planned` 0 is refused `INNER_REDISPATCH: repeated planned work must be an explicit repair cycle`;
  - holding only `repair` 1: `repair` 1 and `repair` 2 are refused with the two messages the consumer quotes, and `planned` 0 is `ADMITTED used=1 limit=1`. That is v51's own probe line, and `## Open at planning` carries it.
  - Its fourth test holds `planned` 0 and then `repair` 1 and asks `budget.amend` for one more cycle. It prints `REFUSED INNER_REDISPATCH: operator recovery extends only a pending initial attempt`.
- `git grep -n -e '\["next"\]' -e 'get("next")' -- tools references` prints nothing, so no tool or reference reads the returned `next`. `status` is read by `tools/delegated_routing.py` and `tools/wave_driver.py`.
- `InnerRedispatchTests.test_one_extra_hunt_repair_then_boundary_refuses_a_fresh_process` and `InnerRedispatchTests.test_cycle_identity_error_and_replay_measure_each_row` in `tests/test_inner_redispatch.py` already pin the `exceeds 1/1 spent` refusal, and the second also pins `repeated planned work must be an explicit repair cycle`. This card leaves both, and `tools/inner_redispatch.py`, byte-identical.
- With all three prototypes applied, `WorkflowCodexTests.test_an_executor_that_changed_nothing_starts_no_later_stage` passes by name (in the `Ran 3 tests`, `OK` run of IMPL-1's Reading), and so do `tests.test_lightweight_contract.ProseAssertionSubjectTests`, ruff and mypy over the card's two files.
- `git grep -n -e 'stopped for an operator answer' -e 'under a repair execution budget' -- tools tests references '*/SKILL.md'` prints two lines, `tools/workflow_codex.py:1144` and `tests/test_workflow_codex.py:2078`. The same grep over `CLAUDE.md`, `CHANGELOG.md` and `docs/pipeline-notes.md` prints nothing.

#### What to do

1. In `render_workflow` (`tools/workflow_codex.py`), replace the `next` string of the `DELEGATED_NO_DELIVERY` return with the source's sentence: "A writer that stopped for an operator answer is relaunched with wave_driver.py prepare <guide> <wave> <base> --cards <card> --decisions <json> under a repair execution budget while the internal redispatch limit leaves its wave owner a repair cycle. At the cap no relaunch is admitted (an initial attempt only after an operator inner_redispatch.py --amend-request): report the card undelivered and repair it in the next delivery round with the same --decisions." Keep `status: 'DELEGATED_NO_DELIVERY'`, `results`, the condition `delivery.length === 0 && !allMeasureOnly` and every other line of the generated script byte-identical. The sentence holds no single quote, so it stays one JavaScript string literal.
2. In `test_an_executor_that_changed_nothing_names_the_decisions_relaunch` (`tests/test_workflow_codex.py`), replace the one expected `next` string with step 1's sentence, asserted whole with `assertEqual`. Keep its `status` assertion and its `script.count(returned[0]["next"])` equal to 1 assertion byte-identical. A one-line comment naming v51 `CR-02` may precede the test body.
3. Leave `tools/inner_redispatch.py`, `tools/delegated_routing.py`, `tools/wave_driver.py`, `references/execution-cost-controls.md` and `references/package-intake.md` byte-identical. v51 adds no refund, no new amendment kind and no `package-intake.md` route to the hint (`## Priced and kept`).

Follow the pattern in: the test itself, which renders the script with `render_workflow`, runs it against an executor that changed nothing and reads the returned object. The prototype `/Users/botmateusz/workspaces/claude/claude-skills/.plumbrule/tmp.noindex/evidence/c23-1612-20261103/v51/fix.patch` (SHA-256 `b9f0d4dfce1b06f1bed3074e8323fcd4d21137066c50a3b93110b831f9fa8c74`) carries steps 1 and 2 in its `tools/workflow_codex.py` and `tests/test_workflow_codex.py` hunks. Its `tools/wave_driver.py` and `tests/test_wave_driver.py` hunks are v51 `CR-01`, the coordinator's inline repair, and are not this card's. It is evidence. The steps above are what the card delivers, and a writer that cannot read the prototype follows them.

A check your sandbox refuses is a pending check through `tools/writer_checks.py`, never a card failure.

Before rewording any sentence, run `grep -rn` for it under `tests/`. A sentence that a test outside this card's Scope pins stays byte-identical. Never edit `CLAUDE.md`, `tests/fixtures/skill-behaviour/context-budget.json` or `tests/test_skill_behaviour.py`.

#### Scope
- Files: `tools/workflow_codex.py`, `tests/test_workflow_codex.py`
- New files: none
- Dependencies: none

#### Definition of Done
- [ ] The generated Workflow's `DELEGATED_NO_DELIVERY` return carries exactly step 1's `next` sentence, and the sentence occurs once in the script. Its `status`, `results` and condition, and every other line `render_workflow` writes, are byte-identical to the planning base's.
- [ ] `test_an_executor_that_changed_nothing_names_the_decisions_relaunch` passes with its expected `next` string replaced by step 1's sentence (`assertEqual` on the whole string) and its other assertions byte-identical. Against the planning base's `tools/workflow_codex.py` it fails with `AssertionError: 'A wr[165 chars]udget.' != 'A wr[165 chars]udget while the internal redispatch limit leav[241 chars]ons.'`.
- [ ] `WorkflowCodexTests.test_an_executor_that_changed_nothing_starts_no_later_stage` passes unchanged, and `tests.test_lightweight_contract.ProseAssertionSubjectTests` passes.
- [ ] The corpus sweeps the gate commands declare pass at the round's result commit: `tests.test_falsifiable_card_contract`, `tests.test_finding_guard`, `tests.test_gate_reader_scope_contract`, `tests.test_goal_loop_contract`, `tests.test_lightweight_contract`, `tests.test_report_content_contract`, `tests.test_report_content_contract_2`, `tests.test_review_cycle_change_brief_contract` and `tests.test_runtime_execution_contract`. The list is derived from the live census of `GATE_COMMANDS` modules that declare `corpus-sweep` tests at the planning base.
- [ ] Existing tests pass; the integrated whole-tree run and quality gates pass at the round's result commit.
- [ ] Production effect: v51 `CR-02`'s reading, run from the toolkit repository root at the round's result commit under the published gate's interpreter, prints `OK`. Its fixture is the production case: the Workflow script `render_workflow` writes for a delegated wave, run under Node with an executor that changed nothing, returning the hint the orchestrator reads.

#### Edge cases
- `status` stays `DELEGATED_NO_DELIVERY`, so `tools/delegated_routing.py` and `tools/wave_driver.py`, which read it, see no change, and `test_an_executor_that_changed_nothing_starts_no_later_stage` still passes. No tool or reference reads `next`.
- The sentence holds no single quote, so the script still parses and returns. The reading's test runs the script, so a broken literal fails it.
- The sentence occurs once in the generated script; the test's `script.count` assertion fails on a second copy.
- The sentence's cap claim matches `inner_redispatch.admit`, which this card leaves byte-identical. In the contract's state at the cap, `planned` 0 then `repair` 1, a relaunch at `repair` 1, `repair` 2 or `planned` 0 is refused (Reading), and two existing `InnerRedispatchTests` pin the `exceeds 1/1 spent` and `repeated planned work` refusals.
- Not testable, and why: whether an orchestrator that reads the hint takes the route it names. That is a model following display text. The card tests the text and the script that returns it.

#### Test scenarios
- **Integration:** the script `render_workflow` writes, run against an executor that changed nothing, returns `status` `DELEGATED_NO_DELIVERY` and a `next` equal to step 1's sentence, which occurs once in the script. With the planning base's string the test fails `AssertionError: 'A wr[165 chars]udget.' != 'A wr[165 chars]udget while the internal redispatch limit leav[241 chars]ons.'`.

#### Dependencies
- Blocked by: none
- Blocks: nothing

## Execution plan

**Internal redispatch limit:** 1

Resolve runtime and workspace mode per `references/runtime-execution.md`. Compose by ownership and dependencies first, and split by tier/profile only when the launch call requires it. All waves remain inside this guide's initial `/start-impl` attempt and do not consume `delivery_round`. That attempt's fresh verify completes one round; a dirty exact repair starts the next one. Each agent owns its listed files, and no agent line carries a tier range.

Wave 1 is the only wave, and its three agents are delegated. Agents 1, 2 and 3 run through the Claude Workflow delegated pipeline on Codex Luna (the newest release the live catalogue offers) at its strongest accepted effort, under `docs/audits/operator-decisions-20261103-1150-c23-cycle-delegation-and-admission.md#X-09`. No card needs an operator answer before the wave is prepared. The plan has no ordered wave pair and no shared agent, so no relation forced an ordering. No commit lands between the wave's cut and its close.

### Guide execution wave 1 (parallel)
- **Agent 1 — Workstream A: The signer brief names one facts schema** — IMPL-1 — files: `tools/report_kit.py`, `tests/test_report_kit.py` — complexity: S — reasoning: economy
- **Agent 2 — Workstream B: The parking refusal names its column** — IMPL-2 — files: `tools/round_evidence.py`, `tests/test_round_evidence.py` — complexity: S — reasoning: economy
- **Agent 3 — Workstream C: The no-delivery hint states when its relaunch runs** — IMPL-3 — files: `tools/workflow_codex.py`, `tests/test_workflow_codex.py` — complexity: S — reasoning: economy

| Guide execution wave | Agents | Cards | Complexity | Reasoning | Start profile | Dependencies | Target repository | Fast lane | Wave lane | Full lane |
|---|---|---|---|---|---|---|---|---|---|---|
| 1 | 3 | 3 | S | economy | default | none | `/Users/botmateusz/workspaces/claude/claude-skills-overhead-cuts` | `full — no shallower recall admission` | `full — no shallower recall admission` | `python3 tools/concurrent_test_run.py` |

Worker targeted commands: each card's own reading plus its own tests. Run a test class or method, or a fast module whole. Never run the whole suite, and never run a module of several hundred seconds whole. Concretely:
- IMPL-1: the new test by name; then `tests.test_report_kit` whole and `tests.test_lightweight_contract.ProseAssertionSubjectTests`; then v50 `CR-01`'s reading.
- IMPL-2: the new test and the updated test, by name; then `tests.test_round_evidence.RoundEvidenceTests.test_a_replay_reads_back_the_entries_parking_its_omitted_cards` and `tests.test_review_cycle_phase_contract.ParkedDecisionCardTests.test_an_unparked_dirty_card_still_cannot_be_omitted`, by name; then v50 `CR-02`'s reading. Never `tests.test_round_evidence` whole.
- IMPL-3: the updated test by name; then `tests.test_workflow_codex.WorkflowCodexTests.test_an_executor_that_changed_nothing_starts_no_later_stage` by name and `tests.test_lightweight_contract.ProseAssertionSubjectTests`; then v51 `CR-02`'s reading. Never `tests.test_workflow_codex` whole.

Run every reading once, serially, from a clean `git clone --shared` of the result under this project's work root, never in the primary checkout. Run them under the published gate's interpreter (`PYTHONPATH=/Users/botmateusz/.claude/skills-runtime/lib/python3.14/site-packages`, `VIRTUAL_ENV` unset), with `/usr/local/opt/node@22/bin` first on `PATH` for IMPL-3's Node run.

Runs and integration:
- Records root. This package keeps its runs under the coordinator's evidence root `/Users/botmateusz/workspaces/claude/claude-skills/.plumbrule/tmp.noindex/evidence/c23-1612-20261103`, which the 16.12.0 and 16.12.1 packages share. If it is absent, provision it with `python3 tools/evidence_retention.py root evidence c23-1612-20261103 --repo /Users/botmateusz/workspaces/claude/claude-skills`.
  - Every `prepare` and `close` passes `--records-root /Users/botmateusz/workspaces/claude/claude-skills/.plumbrule/tmp.noindex/evidence/c23-1612-20261103/records.noindex`.
  - Every delegated `prepare` passes `--executor-choice docs/audits/operator-decisions-20261103-1150-c23-cycle-delegation-and-admission.md#X-09 --cycle-invocation claude-code:42d256a2-f705-40ec-a846-7f6bfc36a6a5 --orchestrator-runtime claude-code`.
  - Run `tools/claude_models.py refresh` before `prepare`, `report-kit`, `launch-verify` and `launch-outcome`.
  - The shared root is closed once, with `evidence_retention.py close`, after the last package that shares it reaches `cycle_complete`, never while another is still open.
- Wave 1. The delegated run `c23-v5051-w1` is prepared with `--cards IMPL-1,IMPL-2,IMPL-3` and closed by `close-round 1 c23-v5051-w1 --final`, under the integration owner that `close-round` records.
- Context re-record. None is owed, because relation 3 derived no moved value. After the writers are integrated, the integration owner runs `python3 tools/context_budget_rerecord.py check --root .` once. If it prints anything other than `0 files changed`, that is a deviation, recorded and applied as its own commit with `apply --advance-provenance`.
- Whole-tree gate. The orchestrator runs the integrated whole-tree gate once, at the round's final integration commit, under the host lock. It runs with `ASYSTENT_REPRO_ROOT=/Users/botmateusz/workspaces/claude/claude-skills/.plumbrule/tmp.noindex/evidence/c23-1612-20261103/records.noindex/c23-w1b/launch-verify/verifier/asystent-frozen-9118d6c0` (the frozen Asystent clone at `9118d6c`, which v48's gate used and v49's guide names) and with `/usr/local/opt/node@22/bin` first on `PATH`.
- Report kit. Run this round's `round_close.py report-kit` from this repository at the round's final integration commit. The brief it writes is then the first live one carrying IMPL-1's pin.
- Before the verifier. With no wave, gate or protected owner in flight, the protected verifier launches: `launch-verify --model opus --effort high`.
- Closing outcomes, in root order, at the closing verification-chain head:
  - The owner of `docs/audits/pragmatic-review-report-v50.md` re-runs `CR-01`'s and `CR-02`'s readings. Beside `CR-01`'s verdict, it records one live reading: the backticked `"schema"` and `"role"` pairs of this round's `signer-brief.md`, and the `schema` and `role` of the `facts-signed.json` its author returned.
  - The owner of `docs/audits/pragmatic-review-report-v51.md` re-runs `CR-02`'s reading and re-reads `CR-01`'s inline `landed` row, as `references/inline-repair.md` **Independence** requires. An inline repair committed after that closing outcome owes it one more pass over its row before the cycle completes.
- Release step. Under G-162 and G-164 the coordinator releases 16.12.2 after IMPL-1, IMPL-2 and IMPL-3 are verified and v51 `CR-01`'s `landed` row is committed. `CLAUDE.md`'s current-state lines, `version.txt` and `CHANGELOG.md` change then, after `CLAUDE.md`'s readers run. Only once a release exists is the session "NOP Figma parity 1:1" sent the version.

## Handoff
- Source: `docs/audits/pragmatic-review-report-v50.md`, `docs/audits/pragmatic-review-report-v51.md`
- Scope: `docs/audits/pragmatic-review-report-v50.md#CR-01`, `docs/audits/pragmatic-review-report-v50.md#CR-02`, `docs/audits/pragmatic-review-report-v51.md#CR-02`
- State: `planned`
- Evidence: `uncommitted`; planned at `1d681ebcfafdd6d9fca32f8ca9a4cd62592e5b85` (its `tools/`, `references/` and `tests/` trees equal v51's reviewed commit `82b35258551073113b528a50732a5a51be8b59db`)
- Next: `/start-impl docs/impl-guides/pragmatic-review-report-v50-impl-guide-20261104-0130.md`
