# Implementation guide — 16.12.1: a report committed before its unadmitted-writer act is told the same-attempt successor route (pragmatic review v49)

**Toolkit version:** 16.12.0
**Source:** `docs/audits/pragmatic-review-report-v49.md`
**Generated:** 2026-11-04 00:12 CET
**Severity filter:** low
**Start profile:** default
**Goal doc:** `docs/impl-guides/pragmatic-review-report-v49-impl-guide-20261104-0045-goal.md`
**First guide:** `docs/impl-guides/pragmatic-review-report-v49-impl-guide-20261104-0045.md`
**Parent cycle:** `docs/impl-guides/review-cycle-delivery-20261104-0045.md`
**Acceptance sweep:** none

## Subject history and triage

This guide plans the 16.12.1 delivery: `docs/audits/pragmatic-review-report-v49.md` (`CR-01`, ⚠️ med.) alone. `docs/audits/operator-decisions-20261104-0040-v49-admission-and-release-authority.md#G-162` admits it as its own delivery in 16.12.1, released by the coordinator. The two 16.12.0 guides, `docs/impl-guides/operator-findings-20261103-1143-unadmitted-writer-recovery-impl-guide-20261103-1155.md` and `docs/impl-guides/pragmatic-review-report-v48-impl-guide-20261103-1910.md`, share no card with it. Both files this guide changes were last changed by `34ab8757` (`[IMPL-3]` of the first of them), which built `unadmitted_writer_errors` and its tests; that work is verified and integrated at the planning base (`git log -1 --format=%h -- <file>` prints `34ab8757` for each).

The package stamp `0045` is the coordinator's run identity, shared with the parent cycle plan the coordinator writes after this guide; it is not a clock reading. This planner wrote both files on 2026-11-04, starting at 00:05 CET.

The severity filter is `low`, the floor the coordinator set for this package and the one this session's cycles carry. G-162's Approved scope names `/impl-guide docs/audits/pragmatic-review-report-v49.md medium`. The source holds one finding, at ⚠️ med., so either filter plans the same card: IMPL-1 plans `CR-01`.

`python3 references/finding_guard.py open --root .` at the planning base lists 57 refs of 1,692 findings. `CR-01` is one of them, `unplanned` with no guide. None of the other 56 is a recurrence of this subject. A keyword pass over each open ref's own Findings row (`supersed`, `successor`, `committed report`, `deviation line`, `same-attempt`, `immutable report`, `refusal names`) matched two other rows. `docs/impl-guides/code-review-report-v11-impl-guide-20260804-1951-verify-report-20260804-2256-impl-guide-20260804-2305-verify-report-20260805-0116.md#IV-16` concerns unguarded prose in `references/review-lifecycle.md`, and `docs/impl-guides/code-review-report-v11-impl-guide-20260804-1951-verify-report-20260804-2256.md#IV-19` concerns review-skill templates: other subjects.

This guide proposes nothing `rejected`, `discharged` or `landed` and writes no decision row. The decisions it relies on are already committed (`## Triage notes`). No card waits for an operator decision.

Mateusz's standing direction is "Bez efektu produkcyjnego nie ma zmiany", and G-162 records "decyzje odkladaj na pozniej". IMPL-1's Definition of Done therefore ends in a production effect read at fixture level in this repository: `CR-01`'s reading, whose fixture is the production case, a report committed before its act. The test reads it through `unadmitted_writer_errors` and through `round_close.py preflight --role implementation`, the command `launch-verify`'s `before-verifier` step runs. The card's new tests fail against the planning base, so reverting the fix turns named tests red.

The production consumer is `szallasappsource`, branch `claude/nop-figma-parity-20261102`. Its predecessor report `docs/impl-guides/operator-findings-20261102-1400-nop-figma-parity-impl-guide-20261102-1400-impl-report-20261103-1251.md` (added at `cee5c3a`) predates its acts: the register `docs/audits/operator-decisions-20261103-1733-unadmitted-writer-recovery.md` was added at `f0c0363` and carries 13 `UW-` rows (`grep -c '^| UW-'`). At planning the consumer no longer waits on this fix. Its branch tip `8fc5fe1a4ec0453d642eb40bd5bbc821500fa6b0` (2026-11-03 23:55 CET, after v49 was written) adds the successor `…-impl-report-20261103-2350.md`. That successor supersedes the predecessor with the canonical sentence and carries 14 deviation lines, and 16.12.0's readers admit it (IMPL-1's Reading). IMPL-1 therefore changes what the next report committed before its act is told; v49's route is the one that consumer took.

Planning base and evidence:
- The planning base is `36878d1226d935494c3b136fb22c034bbed5f843`, G-162's commit.
- `git diff --name-only 22a578a5 36878d12` prints three paths, all under `docs/audits/`. `git diff --quiet 22a578a5 36878d12 -- tools/report_preflight.py tests/test_report_content_contract.py` exits 0, so both files are byte-identical to what v49's reviewer measured at `22a578a506b815719becdd048d62ad85383d4236`.
- Since the whole-tree baseline's commit `03f5bea31262a46e730dcceb3c4563da3dc39841`, `git diff --quiet 03f5bea3 36878d12 -- tools references tests impl-guide start-impl impl-verify pyproject.toml` exits 0, and outside `docs/` only `CHANGELOG.md`, `CLAUDE.md` and `version.txt` changed (the 16.12.0 release). `python3 tools/round_evidence.py gate-reuse --root . --measured 03f5bea31262a46e730dcceb3c4563da3dc39841 --head HEAD` exits 1 at the planning base with `"reusable":false`. It names nine changed gate inputs, those three files and six lifecycle paths, so the baseline record sizes the run and is not reused.
- The prototype `/Users/botmateusz/workspaces/claude/claude-skills/.plumbrule/tmp.noindex/evidence/c23-1612-20261103/v49/fix.patch` has SHA-256 `9e601371a3c257492bdca1bd7006e97a5db8fd75ed59f95e7527307f52afb909`, and `git apply --check` exits 0 at the planning base. It is evidence for planning, not a deliverable. IMPL-1 reuses its approach and adds what its Context says it lacks.
- Every planning reading ran under the published gate's interpreter (`PYTHONPATH=/Users/botmateusz/.claude/skills-runtime/lib/python3.14/site-packages`, `VIRTUAL_ENV` unset) in a disposable `git clone --shared` of the planning base at `/Users/botmateusz/workspaces/claude/claude-skills/.plumbrule/tmp.noindex/evidence/c23-1612-20261103/v49-plan/clone`. The readings that change the tree ran in a second disposable clone beside it, `…/v49-plan/probe`. A protected outcome owner was running against the repository, so nothing was written inside it and no whole suite ran. Every planning test ran by name, and the only whole modules run were the staged gate's Markdown readers over this guide and its Goal doc.
- The consumer repository `/Users/botmateusz/workspaces/szallas-apps-master/szallasappsource` was only read, every Git command with `GIT_OPTIONAL_LOCKS=0`. Its readings ran in a third disposable clone, `…/v49-plan/consumer`. That clone is a `git clone --shared --no-checkout`, sparse checkout `/docs/`, LFS smudge off, detached at `8fc5fe1a`. At that commit the predecessor's SHA-256 is `1414f0d740ee0ad61a59cd4e6e3249838cfac55f0d5ed3efa679c938a693e26f`, the successor's `3b13545cad3bd75a3c874d170f8911449f9d1429c91d771ffeb4f284045b7552` and the act register's `2e958f83f2bcbb9f24eb48bf4b0f54d40fa4b94de79094fb740dd05b26d3c837`. All three clones are deleted after the guide's gate.

Attempted cycles, derived per subject from the lineage. An attempted cycle wrote a card for the subject, executed it, recorded an outcome, and the subject still did not close.

| Subject | Earlier cycle that named it | Card ref and recorded outcome | Attempted |
|---|---|---|---|
| `CR-01`, the `add exactly one deviation line` refusal naming no legal edit for a report committed before its act | `34ab8757` (2026-11-03, `[IMPL-3]` of `docs/impl-guides/operator-findings-20261103-1143-unadmitted-writer-recovery-impl-guide-20261103-1155.md`) built the refusal so that "each refusal names the exact line to add, or the line to remove". That guide's IMPL-4 edge case names how a same-attempt successor is read, not how it is written. Both cards are `verified` in `docs/impl-guides/operator-findings-20261103-1143-unadmitted-writer-recovery-impl-guide-20261103-1155-verify-report-20261103-1920.md`, and `docs/audits/outcome-review-operator-findings-20261103-1143-unadmitted-writer-recovery-20261103-2331.md` records `OP-03` and `OP-04` `achieved`. That cycle closed what it named, so it converged, and none of its cards named the committed-report case | not attempted: never carded | 0 |

The origin commit was read with `git log --format='%h %cs %s' -S'add exactly one deviation line' -- tools/ tests/`, which prints only `34ab8757`. The subject reaches neither three attempted cycles nor two attempted cycles that each ended with a fresh finding, so the non-converging gate does not fire. The earlier cycle changed tool and test files, so the subject has no paperwork cycle.

Tiers. IMPL-1 is `economy`.
- It changes one refusal text in one tool file and adds two tests in one test module: two files, with revert-checkable tests. The clause's words and every assertion are fixed by v49 and by this card, so no design choice is left open. That is the shape the first 16.12.0 guide tiered `economy` (its IMPL-6 and IMPL-9 to IMPL-13).
- It repeats no card that recorded `failed` or `partial`, and no triage line names an architectural reason.
- Under `#X-09`, `economy` runs on Codex Luna (the newest Luna release the live catalogue offers) at its strongest accepted effort, through the Claude Workflow delegated pipeline, the same pair `standard` would take. The verifier's judged tier is floored to `standard` by `judgment_tier_fields`. No card runs natively.

Wave derivation. The one card is checked against the four relations Step 4 names.
- File ownership gives one component and one agent: Agent 1 owns `tools/report_preflight.py` and `tests/test_report_content_contract.py`.
- Dependency: none.
- Relation 1 (a card records a measurement over another card's bytes): none. No Definition of Done states a byte count, payload size or headroom figure over a repository path.
- Relation 2 (a card extends an artifact a sibling creates this round): none. No card creates a tracked file.
- Relation 3 (a card's edit moves a value recorded elsewhere) was derived by running the readers that write and pin the values, at the planning base:
  - `CLAUDE.md`'s context-budget one-liner, in its list form, prints `[]` for both files. Neither lies on an invocation path, no `SKILL.md` changes, and no context re-record is owed.
  - The pinned text. `grep -rn 'add exactly one deviation line' --include='*.py' .` finds the refusal in `tools/report_preflight.py` and its one pin in `tests/test_report_content_contract.py` (`test_unadmitted_writer_reader_refuses_a_missing_deviation_line`), both inside the card's Scope. That test's report is never committed, so the bytes it pins do not move. No file under `tests/fixtures/` names `report_preflight`.
  - The tests whose values could move. `unadmitted_writer_errors` is called directly only from `tests/test_report_content_contract.py`. `implementation_readiness_errors` is called from `tests/test_report_preflight.py` and `tests/test_round_close.py`, and patched by name in `tests/test_round_evidence.py`. Of those callers only `RoundCloseProgressTests.test_progress_resume_and_terminal_print_the_unadmitted_writer_deviation` reads a committed report with its line removed, so the clause reaches it. It asserts the deviation line by substring and passes under the prototype, as do the two other recovery tests IMPL-1's Reading names. The `inspect.getsource` reads in `tests/test_report_preflight.py` and `tests/test_round_close_2.py` read `implementation_readiness_errors`, which IMPL-1 leaves byte-identical. The corpus sweep `test_every_post_rule_report_binds_unadmitted_writer_deviations` reads `[]` for every committed report and passes under the prototype.
- Relation 4 (a card whose subject exists only after a sibling's removal): none.
- No pair of Definition-of-Done claims is mutually unsatisfiable; the guide has one card.

One wave therefore holds the one card in one agent.

Wall clock, for sizing only (no card is measured against it). The baseline gate spent 545.3 s in `tests.test_report_content_contract` (208 tests), 94.7 s in `tests.test_report_preflight`, 331.8 s in `tests.test_round_close` and 962.6 s in `tests.test_delivery_flow_e2e`.

The repository declares no whole-set acceptance command, so `**Acceptance sweep:**` is `none`. The card's own readings and tests are its measurement.

## Triage notes

Decisions this guide relies on, already committed and cited, never restated here as decisions:
- `docs/audits/operator-decisions-20261104-0040-v49-admission-and-release-authority.md#G-162`: v49 is its own delivery in 16.12.1, planned, delivered, verified and released by the coordinator, and every other decision is deferred to the operator.
- `docs/audits/operator-decisions-20261103-1150-c23-cycle-delegation-and-admission.md#X-09`: economy and standard implementation under this session's invocation `claude-code:42d256a2-f705-40ec-a846-7f6bfc36a6a5` runs on Codex Luna at its strongest accepted effort, through the Claude Workflow delegated pipeline. `high` stays native Claude, and protected roles stay under the delegated capability floor.

Choices the source left to the planner, taken here and not operator decisions:
- **The command the operator meets, not only the function.** v49's reading calls the functions. The consumer met the refusal at `launch-verify`'s `before-verifier` step, which runs `round_close.py preflight --role implementation --before-verifier`. IMPL-1's first test also starts that preflight as a subprocess and asserts its `errors`. It runs without `--before-verifier`, which needs a collection readiness file the fixture does not have, and without that flag the same `draft_errors` route reaches `implementation_readiness_errors`. On the planning fixture that command exits 1 and prints exactly the unadmitted-writer refusals: with the clause under the prototype, without it at the base (IMPL-1's Reading). The mechanism is still v49's one clause; the test only reads it where it is met.
- **One clause per missing line, and the count is tested.** A report missing N lines gets N refusals, each self-contained and each ending in the clause, from the loop the reader already has. v49's observable has one card. The consumer's predecessor has 14 lines, and on its bytes the prototype names the route in all 14 (IMPL-1's Reading). IMPL-1's second test pins two lines of one act in one report, and the same bytes read at an uncommitted path, which the clause excludes.
- **v49's wording, its leading `; ` included.** The deviation line separates its own fields with `; `, so a reader could take the clause for part of the line. A successor that copied the whole tail as its line would carry no deviation line, because `UNADMITTED_WRITER_DEVIATION_LINE` full-matches only up to `cost unknown`. Its own draft preflight would then print the bare line, without the clause, since a draft is not committed history. That fails closed, so the wording stays as v49 proposes.
- **Only the `add` refusal changes.** v49 names only the `add exactly one deviation line` refusal. The three `remove …` refusals keep their bytes.

Source assumptions carried into the card: none.

## Open at planning

- G-162 and this guide's brief describe `szallasappsource` as waiting for this fix. At planning it has already committed its successor at `8fc5fe1`, which 16.12.0's readers admit (IMPL-1's Reading). The message G-162 names for after the release, sending the session "NOP Figma parity 1:1" the version and route, is the coordinator's act, and the route it would name is the one that session already took.
- A protected outcome owner was running against this repository while this guide was planned. The coordinator commits this package, and prepares its wave, only with no other wave, close-round or protected owner in flight (G-162). If a commit changes `tools/report_preflight.py` or `tests/test_report_content_contract.py` before the wave is prepared, the writer starts from the then-current HEAD and re-runs IMPL-1's Reading before editing.
- The 16.12.0 closing outcomes owed under `docs/audits/operator-decisions-20261103-2320-release-before-closing-outcomes.md#G-161` continue beside this package (G-162).
- `CLAUDE.md`'s current-state lines, `version.txt` (16.12.1) and `CHANGELOG.md` change at the release step, after IMPL-1 is verified and `CLAUDE.md`'s readers run (G-162).

Outside this guide's scope, and named so their absence is not read as completion:
- the 56 other refs `finding_guard.py open` lists at the planning base;
- every `## Priced and kept` row of v49 (`render_report`'s `names no template section` refusal, the template's sections, a `correct-deviations` command, and `correct-head`/`correct-supplement`) and its two dropped additive recommendations, so `references/report-draft-preflight.md` and `references/implementation-report-authorship.md` stay byte-identical;
- the three `remove …` refusals of `unadmitted_writer_errors`.

## Requirement trace

| Source | Production caller and owner | Observable | Integration owner |
|---|---|---|---|
| `docs/audits/pragmatic-review-report-v49.md#CR-01` | `report_preflight.unadmitted_writer_errors`, called by `implementation_readiness_errors`. That is reached from `round_close.py preflight --role implementation` (through `draft_errors`, and with `--before-verifier` also `verifier_readiness_errors`), which `wave_driver.py launch-verify`'s `before-verifier` step runs; from `round_close.py report` publication; and from `context_packet.py protected-payload` for every `/impl-verify` instruction (`PROTECTED_REPORT_NOT_READY`). IMPL-1, Agent 1 | `CR-01` reading, plus IMPL-1's second test, on IMPL-1's Definition of Done | Orchestrator integration owner |

## Cards

### IMPL-1: A report committed before its unadmitted-writer act is told the same-attempt successor route

**Source:** `docs/audits/pragmatic-review-report-v49.md#CR-01`
**Severity/Priority:** ⚠️ med.
**Workstream:** A — The committed-report refusal names its successor route
**Wave:** 1
**Reasoning tier:** economy
**Gate reader:** `tests/test_report_content_contract.py`
**Test baseline:** `Ran 5926 tests in 2506.9s across 118 modules (0 failed)`, `python3 tools/concurrent_test_run.py`, measured at `03f5bea31262a46e730dcceb3c4563da3dc39841` (v48's wave 1 run `c23-v48-w1`, final close; log `/Users/botmateusz/workspaces/claude/claude-skills/.plumbrule/tmp.noindex/evidence/c23-1612-20261103/records.noindex/c23-v48-w1/close-round/full-gate.log`, SHA-256 `1d6924e818164511ce7fa5fd280e3dd676e0ddf840b09f0ed0b981ecce02a596`, record `full-gate-run-v1` with exit 0). `gate-reuse` does not admit it at the planning base (exit 1, `"reusable":false`; `CHANGELOG.md`, `CLAUDE.md`, `version.txt` and six lifecycle paths changed), so the round's own integrated whole-tree run is its measurement. Modules: `tests.test_report_content_contract` 545.3 s, `tests.test_report_preflight` 94.7 s; the seconds figures are retained only to size the run.

#### Context

`report_preflight.unadmitted_writer_errors` in `tools/report_preflight.py` binds an implementation report's `## Deviations from plan` to the committed unadmitted-writer acts inside its attempt. For every card of such an act that the report attempts and gives no line, it returns `unadmitted writer: add exactly one deviation line: <line>`. `implementation_readiness_errors` calls it, so the refusal reaches draft preflight, `round_close.py report` publication, `launch-verify`'s `before-verifier` step and `context_packet.py protected-payload` for every `/impl-verify` instruction.

The refusal reads the same for a draft, which can take the line, and for a report active at HEAD, which cannot, because a committed lifecycle artifact is immutable. A `capture --unadmitted` act can be committed after the report it recovers, and that report then meets a refusal whose one instruction is an edit it may not make. v49 measured that the legal edit exists in 16.12.0: a same-attempt successor, the same facts rendered by `round_close.py draft` (`render_draft`) plus the line and a `## Superseded report` section with the canonical `This report supersedes …` sentence. `implementation_readiness_errors` reads that successor `[]`, `_same_attempt` accepts it, and once it is committed `attempt_lineage` returns the old report. Nothing names the route where the refusal is read. The function already reads whether the report is committed history (`guard._committed_history(root, artifact_path) is True`) to choose its attempted-card set, and the clause reads the same value.

v49's prototype carries the hunk and the first test. It lacks two things the steps below add: the assertion over the command `launch-verify` runs, and a report missing more than one line, which is the consumer's shape (its predecessor reads 14 refusals; Reading).

#### Reading at guide time

`docs/audits/pragmatic-review-report-v49.md#CR-01` — From the repository root: `python3 -m unittest tests.test_report_content_contract.ClaimResolutionBindingTests.test_a_report_committed_before_its_act_names_the_successor_route`. The observable is the exit status and result line of the test the card writes, an exact structural reading. Revert probe: with the `if committed` clause removed it fails `AssertionError: Lists differ`, because the refusal ends at the deviation line

Value at emission: At `22a578a506b815719becdd048d62ad85383d4236` the test is absent. With only the test added it reads `FAILED (failures=1)`, and with the prototype `OK` (`Ran 1 test`)

Re-run at the planning base `36878d12` in the planning probe clone: exit 1, `FAILED (errors=1)`, with `AttributeError: type object 'ClaimResolutionBindingTests' has no attribute 'test_a_report_committed_before_its_act_names_the_successor_route'`. With only the prototype's test half applied: exit 1, `FAILED (failures=1)`, with `AssertionError: Lists differ`, the first element ending in the clause and the second at `cost unknown`. With the whole prototype: exit 0, `OK` (`Ran 1 test`).

Planning probes, run in the probe clone under the same interpreter:
- The whole prototype, then `test_unadmitted_writer_reader_refuses_a_missing_deviation_line` and `test_every_post_rule_report_binds_unadmitted_writer_deviations` by name: exit 0, `Ran 2 tests`, `OK`.
- The prototype's clause appended unconditionally (`if committed` replaced by `if True`), then that test and the new one: exit 1, `FAILED (failures=1)`. The uncommitted-report test fails with `AssertionError: Lists differ` and the new test passes, so the two tests pin the two sides of the condition.
- The whole prototype, then the three out-of-Scope tests that reach the reader through a recovery, by name: `tests.test_round_close.RoundCloseProgressTests.test_progress_resume_and_terminal_print_the_unadmitted_writer_deviation`, `tests.test_round_close.RoundCloseResumeTests.test_an_unadmitted_recovery_spends_no_delivery_round_and_closes_verified` and `tests.test_delivery_flow_e2e.DeliveryFlowE2ETests.test_an_unadmitted_writer_recovery_reaches_an_admitted_verifier_launch`. Exit 0, `Ran 3 tests`, `OK`.
- A planning fixture in the consumer's shape: one approved act naming `IMPL-1, IMPL-2`, committed after a two-card report that `render_draft` rendered with no deviation.
  - Under the prototype, `unadmitted_writer_errors` returns two refusals, each ending in the clause, and the same bytes read at an uncommitted path return the two refusals without it.
  - `round_close.py preflight --root <fixture> --draft <fixture>/<report> --artifact-path <report> --role implementation` exits 1, with `errors` holding exactly those two refusals, each ending in the clause.
  - Over the planning base's `tools/report_preflight.py`, the same command exits 1 with the same two refusals, and neither names the route.
  - The successor with both lines and the section reads `implementation_readiness_errors` = `[]`, `_same_attempt` accepts it, and once committed, `attempt_lineage` returns the predecessor, at the base and under the prototype alike.

Consumer reading, run from the root of the consumer clone (`git clone --shared --no-checkout` of `/Users/botmateusz/workspaces/szallas-apps-master/szallasappsource`, sparse checkout `/docs/`, detached at `8fc5fe1a4ec0453d642eb40bd5bbc821500fa6b0`), with `GIT_OPTIONAL_LOCKS=0` and the toolkit checkout as its argument: `python3 -c 'import sys; from pathlib import Path; sys.path.insert(0, sys.argv[1]); from tools import report_preflight as p, round_close as r; s = "docs/impl-guides/operator-findings-20261102-1400-nop-figma-parity-impl-guide-20261102-1400-impl-report-20261103-"; o, n = s + "1251.md", s + "2350.md"; t = {x: Path(x).read_text(encoding="utf-8") for x in (o, n)}; e = p.unadmitted_writer_errors(t[o], root=Path("."), artifact_path=o); print(len(e), sum("is committed history, so carry the line" in x for x in e), p.implementation_readiness_errors(t[n], root=Path("."), artifact_path=n), r.attempt_lineage(Path("."), t[n], n))' <toolkit checkout>`. The second number is a substring count of the clause's opening words; IMPL-1's tests assert the exact refusals. With the planning base as toolkit it exits 0 and prints `14 0 [] ['docs/impl-guides/operator-findings-20261102-1400-nop-figma-parity-impl-guide-20261102-1400-impl-report-20261103-1251.md']`. The predecessor gets 14 refusals and none names the route. The successor reads `[]`, and its lineage is the predecessor. With the whole prototype it exits 0 and prints `14 14 [] ['docs/impl-guides/operator-findings-20261102-1400-nop-figma-parity-impl-guide-20261102-1400-impl-report-20261103-1251.md']`.

#### What to do

1. In `unadmitted_writer_errors` (`tools/report_preflight.py`), read `guard._committed_history(root, artifact_path) is True` once into a local value where the attempted-card set is built, and pass that value to `effective_attempted_cards`. The function makes no new Git call.
2. When that value is true, the `add exactly one deviation line` refusal appends this clause after its line, with the refused report's own path in both places: ``; `<path>` is committed history, so carry the line in its same-attempt successor: the same facts through `round_close.py draft` plus `## Superseded report` reading This report supersedes `<path>` for the same delivery round and attempted card subset.`` This is v49's wording. A report that is not committed history gets today's bytes. Every missing line's refusal carries the clause. Nothing else in the function changes: the early returns, the three `remove …` refusals and the order of the errors stay as they are.
3. Write `test_a_report_committed_before_its_act_names_the_successor_route` in `ClaimResolutionBindingTests` (`tests/test_report_content_contract.py`), the test v49's reading names. Declare it `@gate_scope(WHOLE_TREE_SCOPE)`, like `test_unadmitted_writer_reader_refuses_a_missing_deviation_line`, whose temporary Git fixture it follows. Commit, in order: a one-card guide, the card's bytes, an implementation report that `report_preflight.render_draft` renders from `mechanical-report-v1` facts with no deviation, and then the approved act. Then assert, each with `assertEqual`:
   - `unadmitted_writer_errors` over the committed report returns exactly one refusal: the deviation line, then step 2's clause naming that report;
   - `round_close.py preflight --root <fixture> --draft <fixture>/<report> --artifact-path <report> --role implementation`, started with `sys.executable` as a real subprocess the way `public_preflight` in `tests/test_report_preflight.py` starts it, exits 1, and its JSON `errors` list equals that one refusal;
   - the same facts with that line and a `Superseded report` section holding the canonical sentence, rendered by `render_draft` at a later-stamped report path, read `implementation_readiness_errors` = `[]`; once that successor is committed, `round_close.attempt_lineage` returns the committed report.
4. Write `test_each_missing_line_of_a_committed_report_names_the_successor_route` in the same class, declared the same way, over the same fixture shape with a two-card guide and one act whose `Cards` cell names `IMPL-1, IMPL-2`. Assert with `assertEqual`:
   - `unadmitted_writer_errors` over the committed report returns exactly two refusals, IMPL-1's and then IMPL-2's, each its own line followed by the clause naming that report;
   - over the same bytes read at an uncommitted path, it returns the same two lines without the clause.
   The two tests may share one fixture helper in the class.
5. Leave every other function byte-identical, `implementation_readiness_errors` included, along with `tools/round_close.py`, `references/report-draft-preflight.md` and `references/implementation-report-authorship.md`. v49 prices and keeps `render_report` and drops both documentation additions.

Follow the pattern in: `test_unadmitted_writer_reader_refuses_a_missing_deviation_line` for the fixture, and `public_preflight` in `tests/test_report_preflight.py` for the subprocess. The prototype `/Users/botmateusz/workspaces/claude/claude-skills/.plumbrule/tmp.noindex/evidence/c23-1612-20261103/v49/fix.patch` (SHA-256 `9e601371a3c257492bdca1bd7006e97a5db8fd75ed59f95e7527307f52afb909`) carries steps 1 and 2 and every assertion of step 3 except the subprocess one. It is evidence. The steps above are what the card delivers, and a writer that cannot read the prototype follows them.

A check your sandbox refuses is a pending check through `tools/writer_checks.py`, never a card failure.

Before rewording any sentence, run `grep -rn` for it under `tests/`. A sentence that a test outside this card's Scope pins stays byte-identical. Never edit `CLAUDE.md`, `tests/fixtures/skill-behaviour/context-budget.json` or `tests/test_skill_behaviour.py`.

#### Scope
- Files: `tools/report_preflight.py`, `tests/test_report_content_contract.py`
- New files: none
- Dependencies: none

#### Definition of Done
- [ ] `test_a_report_committed_before_its_act_names_the_successor_route` exists in `ClaimResolutionBindingTests` and passes. It asserts the three readings of step 3: one refusal from `unadmitted_writer_errors`, the same one refusal in the `errors` of `round_close.py preflight --role implementation` run as a subprocess that exits 1, and a successor that reads `implementation_readiness_errors` = `[]` and, once committed, an `attempt_lineage` naming the committed report. Against the planning base's `tools/report_preflight.py` it fails with `AssertionError: Lists differ`.
- [ ] `test_each_missing_line_of_a_committed_report_names_the_successor_route` exists in the same class and passes: two refusals, IMPL-1's then IMPL-2's, each ending in the clause naming the refused report, and the same two lines without it at an uncommitted path. Against the planning base's `tools/report_preflight.py` it fails.
- [ ] `test_unadmitted_writer_reader_refuses_a_missing_deviation_line` passes with its assertions byte-identical, and fails when the clause is appended to a report that is not committed history, so the two sides of the condition are both pinned.
- [ ] `tools/report_preflight.py` changes only inside `unadmitted_writer_errors`, which calls `guard._committed_history` once per call. The three `remove …` refusals keep their bytes.
- [ ] The corpus sweeps the gate commands declare pass at the round's result commit: `tests.test_falsifiable_card_contract`, `tests.test_finding_guard`, `tests.test_gate_reader_scope_contract`, `tests.test_goal_loop_contract`, `tests.test_lightweight_contract`, `tests.test_report_content_contract`, `tests.test_report_content_contract_2`, `tests.test_review_cycle_change_brief_contract` and `tests.test_runtime_execution_contract`. The list is derived from the live census of `GATE_COMMANDS` modules that declare `corpus-sweep` tests at the planning base. `test_every_post_rule_report_binds_unadmitted_writer_deviations`, one of them, reads `[]` for every committed implementation report.
- [ ] Existing tests pass; the integrated whole-tree run and quality gates pass at the round's result commit.
- [ ] Production effect: v49 `CR-01`'s reading, run from the toolkit repository root at the round's result commit under the published gate's interpreter, prints `OK`. Its fixture is the production case, a report committed before its act, read through the reader and through the command `launch-verify`'s `before-verifier` step runs.

#### Edge cases
- A report that is not committed history gets today's refusal bytes with no clause. That covers a draft, a staged-new report, and the same bytes read at an uncommitted path.
- A committed report missing N lines gets N refusals, each self-contained and each ending in the clause naming that report.
- A successor that copies a refusal's whole tail as its deviation line carries no parseable line, because `UNADMITTED_WRITER_DEVIATION_LINE` full-matches only up to `cost unknown`. Its own preflight then refuses it with the bare line and no clause.
- Not testable, and why: a Git that never answers makes `guard._committed_history` return an error string, which is not `True`, so no clause is appended. Reproducing it needs a wedged Git, and the value is read through the same `is True` the attempted-card set already uses.

#### Test scenarios
- **Unit:** over a one-card fixture whose report is committed before its act, `unadmitted_writer_errors` returns one refusal ending in the clause naming that report; with the clause removed the test fails `AssertionError: Lists differ`.
- **Unit:** over a two-card fixture with one act naming both cards, the committed report gets two refusals, IMPL-1's then IMPL-2's, each ending in the clause; the same bytes read at an uncommitted path get the two refusals without it.
- **Integration:** `round_close.py preflight --role implementation` over the one-card fixture's committed report exits 1 with `errors` equal to the one refusal. The successor rendered by `render_draft` with the line and the section reads `implementation_readiness_errors` = `[]`, and committed, `attempt_lineage` returns the old report.

#### Dependencies
- Blocked by: none
- Blocks: nothing

## Execution plan

**Internal redispatch limit:** 1

Resolve runtime and workspace mode per `references/runtime-execution.md`. Compose by ownership and dependencies first, and split by tier/profile only when the launch call requires it. All waves remain inside this guide's initial `/start-impl` attempt and do not consume `delivery_round`. That attempt's fresh verify completes one round; a dirty exact repair starts the next one. Each agent owns its listed files, and no agent line carries a tier range.

Wave 1 is the only wave, and its one agent is delegated. Agent 1 runs through the Claude Workflow delegated pipeline on Codex Luna (the newest release the live catalogue offers) at its strongest accepted effort, under `docs/audits/operator-decisions-20261103-1150-c23-cycle-delegation-and-admission.md#X-09`. No card needs an operator answer before the wave is prepared. The plan has no ordered wave pair and no shared agent, so no relation forced an ordering. No commit lands between the wave's cut and its close.

### Guide execution wave 1
- **Agent 1 — Workstream A: The committed-report refusal names its successor route** — IMPL-1 — files: `tools/report_preflight.py`, `tests/test_report_content_contract.py` — complexity: S — reasoning: economy

| Guide execution wave | Agents | Cards | Complexity | Reasoning | Start profile | Dependencies | Target repository | Fast lane | Wave lane | Full lane |
|---|---|---|---|---|---|---|---|---|---|---|
| 1 | 1 | 1 | S | economy | default | none | `/Users/botmateusz/workspaces/claude/claude-skills-overhead-cuts` | `full — no shallower recall admission` | `full — no shallower recall admission` | `python3 tools/concurrent_test_run.py` |

Worker targeted commands: the card's own reading plus its own tests. Run a test class or method, or a fast module whole; never the whole suite, and never a module of several hundred seconds whole. Concretely, for IMPL-1:
- the two new tests and `test_unadmitted_writer_reader_refuses_a_missing_deviation_line`, by name;
- then `tests.test_report_content_contract.ClaimResolutionBindingTests`, `tests.test_report_preflight`, `tests.test_lightweight_contract.ProseAssertionSubjectTests` and the three recovery tests IMPL-1's Reading names, by name;
- then `CR-01`'s reading.

Run every reading once, serially, from a clean `git clone --shared` of the result under this project's work root, never in the primary checkout. Run them under the published gate's interpreter (`PYTHONPATH=/Users/botmateusz/.claude/skills-runtime/lib/python3.14/site-packages`, `VIRTUAL_ENV` unset).

Runs and integration:
- Records root. This package keeps its runs under the coordinator's evidence root `/Users/botmateusz/workspaces/claude/claude-skills/.plumbrule/tmp.noindex/evidence/c23-1612-20261103`, which the 16.12.0 packages share. If it is absent, provision it with `python3 tools/evidence_retention.py root evidence c23-1612-20261103 --repo /Users/botmateusz/workspaces/claude/claude-skills`.
  - Every `prepare` and `close` passes `--records-root /Users/botmateusz/workspaces/claude/claude-skills/.plumbrule/tmp.noindex/evidence/c23-1612-20261103/records.noindex`.
  - Every delegated `prepare` passes `--executor-choice docs/audits/operator-decisions-20261103-1150-c23-cycle-delegation-and-admission.md#X-09 --cycle-invocation claude-code:42d256a2-f705-40ec-a846-7f6bfc36a6a5 --orchestrator-runtime claude-code`.
  - Run `tools/claude_models.py refresh` before `prepare`, `report-kit`, `launch-verify` and `launch-outcome`.
  - The shared root is closed once, with `evidence_retention.py close`, after the last package that shares it reaches `cycle_complete`, never while another is still open.
- Wave 1. The delegated run `c23-v49-w1` is prepared with `--cards IMPL-1` and closed by `close-round 1 c23-v49-w1 --final`, under the integration owner that `close-round` records.
- Context re-record. None is owed, because relation 3 derived no moved value. After the writer is integrated, the integration owner runs `python3 tools/context_budget_rerecord.py check --root .` once. If it prints anything other than `0 files changed`, that is a deviation, recorded and applied as its own commit with `apply --advance-provenance`.
- Whole-tree gate. The orchestrator runs the integrated whole-tree gate once, at the round's final integration commit, under the host lock, with `ASYSTENT_REPRO_ROOT=/Users/botmateusz/workspaces/claude/claude-skills/.plumbrule/tmp.noindex/evidence/c23-1612-20261103/records.noindex/c23-w1b/launch-verify/verifier/asystent-frozen-9118d6c0` (the frozen Asystent clone at `9118d6c`, which v48's gate also used) and `/usr/local/opt/node@22/bin` first on `PATH`.
- Before the verifier. With no wave, gate or protected owner in flight, the protected verifier launches: `launch-verify --model opus --effort high`.
- Closing outcome. The closing outcome owner of `docs/audits/pragmatic-review-report-v49.md` re-runs `CR-01`'s reading at the closing verification-chain head.
- Release step. Under G-162 the coordinator releases 16.12.1 after IMPL-1 is verified. `CLAUDE.md`'s current-state lines, `version.txt` and `CHANGELOG.md` change then, after `CLAUDE.md`'s readers run. Only once a release exists is the session "NOP Figma parity 1:1" sent the version.

## Handoff
- Source: `docs/audits/pragmatic-review-report-v49.md`
- Scope: `docs/audits/pragmatic-review-report-v49.md#CR-01`
- State: `planned`
- Evidence: `uncommitted`; planned at `36878d1226d935494c3b136fb22c034bbed5f843` (its `tools/`, `references/` and `tests/` trees equal the baseline `03f5bea31262a46e730dcceb3c4563da3dc39841`)
- Next: `/start-impl docs/impl-guides/pragmatic-review-report-v49-impl-guide-20261104-0045.md`
