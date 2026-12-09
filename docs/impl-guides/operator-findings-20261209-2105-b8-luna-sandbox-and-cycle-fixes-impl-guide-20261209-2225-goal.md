# Goal — Package B-8: a delegated card failed only by its sandbox is cleared by a passing integrator re-measurement without a false `fix` or redispatch, writer checks run on an external `TMPDIR`, a consumer's narrowed gate refuses an unmoved, unnamed negative-control key prospectively (`R7`), a bounded root retained-evidence JSON passes the staged gate (`R8`), `launch-verify` defaults its target outside the repository (`R9`), the review facts packet reads plural layers and caps its outliers, and Claude `economy` runs Haiku 5.5 at `high` (OP-01..OP-07)

**Toolkit version:** 16.12.82
**Generated:** 2026-12-09 22:25:00
**Goal doc:** `docs/impl-guides/operator-findings-20261209-2105-b8-luna-sandbox-and-cycle-fixes-impl-guide-20261209-2225-goal.md`
**First guide:** `docs/impl-guides/operator-findings-20261209-2105-b8-luna-sandbox-and-cycle-fixes-impl-guide-20261209-2225.md`
**Parent cycle:** `docs/impl-guides/review-cycle-delivery-20261209-2225.md`
**Severity floor:** low
**Start profile:** default
**Round bound:** 5
**Review Cycle pipeline:** delivery
**Resume artifact:** none
**Source reports:** `docs/audits/operator-findings-20261209-2105-b8-luna-sandbox-and-cycle-fixes.md`

## Goal

A delegated card whose executor declared `FAILED` only because its sandbox refused a check pends that check, is re-measured by the integrator together with every failing check it named, and — when the executor was not `blocked`, the integrator ends `REMEASUREMENT=PASS` and every `test` row reads 0 — owes no `fix` stage, no retention or honouring refusal for the skipped stage and no repair redispatch, while a `blocked` executor, `REMEASUREMENT=FAIL` and historical three-stage runs keep their behaviour; `tools/writer_checks.py` gives every check a writable `TMPDIR` outside the repository, falling back to the in-worktree scratch only when none is writable; `tools/report_preflight.py` hosts the negative-control key reader the falsifiability tests re-export, and `draft_errors` for a new source report and `finding_guard.py check` refuse an unmoved, unnamed control key while every committed report stays admitted; a bounded `.json` file at the evidence root is retained evidence and a malformed one is refused; `launch-verify` without `--target` provisions its clone outside the repository; `tools/review_facts.py` reads `services`, `models` and `domains`, lists its 50 worst outliers worst-first with `readability_outliers_total`, and prints this repository's packet under 64 KB at no more than 12,000 B; and Claude `economy` runs Haiku 5.5 at `high` with a dated operator reason, the Sonnet arm and the report drafter's `medium` unchanged — all inside the unchanged 48,000 B skill target, 4,324,000 B orchestration-code cap and context-budget ceilings, with every published gate green. This cycle ends at `cycle_complete: true`.

The root is `docs/audits/operator-findings-20261209-2105-b8-luna-sandbox-and-cycle-fixes.md`, `OP-01` to `OP-07`.

The decisions, all recorded in the source's `## Brief coverage` and `## Gate decisions` (`G-DECISION` cleared):
- `B-01`..`B-07`: each finding's requested outcome and acceptance.
- `B-08`: everything stays on `claude/b8-luna-sandbox-and-cycle-fixes-20261209` in `/Users/botmateusz/workspaces/claude/claude-skills-b8`; no merge to `main`, no `./install.sh`, no `version.txt`, `CHANGELOG.md` or `CLAUDE.md` `- Version:` edit, no push; neither `ORCHESTRATION_CODE_CAP_BYTES` (4,324,000 B) nor `TARGET_BYTES` (48,000 B) nor any context-budget ceiling is raised; legacy three-stage compatibility holds; no `skill_payload_budget.py` warning; no test is deleted. `P2` stays deferred.
- `docs/audits/operator-decisions-20261209-2220-b8-codex-delegation.md#X-11`: economy and standard implementation under the invocation `claude-code:795bbf36-1405-43f3-bbff-e11825158c9d` runs on Codex Luna through the `v16.12.82` direct runner; `high` cards, integration, report signing, independent verification and outcome measurement stay with Claude.
- `G-426` (blocker mode) and `G-435` (consumer repositories are read only): no card or test reads, copies or changes a consumer repository.

## Business acceptance criteria

These are goal-level and immutable for the whole loop. They are NOT per-card DoD; impl-verify verifies per-card DoD, and these verify the emergent outcome.

How each "How to verify" cell runs:
- at the closing verification-chain head, from the toolkit repository root;
- through `tools/plumbrule-env` (or with `PYTHONPATH` and `VIRTUAL_ENV` unset and the skills-runtime interpreter, then `/opt/homebrew/bin`, first on `PATH`);
- compared with the values the first guide states.

Terms the cells use:
- **OP-nn's reading** is the exact `Read how` command of that finding's `## Expected effects` row.
- **IMPL-n's "Label" reading** is the `reading:` command of the Definition-of-Done bullet with that bold label on that card in the first guide.
- **The planning base** is `10a42c4f3693421d7d9a231a7e9b573d9d6bb505`; **the baseline run** is the coordinator's run of `python3 tools/concurrent_test_run.py` at that commit: 192 modules, 7,053 tests, 0 failed.

BC-9 and BC-10 read the whole-tree run of record at the closing head and start no second one.

| ID | Criterion (observable) | How to verify |
|----|------------------------|---------------|
| BC-1 | A delegated `FAILED` card whose executor was not `blocked`, whose integrator ended `REMEASUREMENT=PASS` and whose every `test` row reads 0 is cleared — no `fix`, no retention or honouring refusal for it, no repair redispatch — while `blocked`, `REMEASUREMENT=FAIL` and a failing or absent row keep both, sandbox-only checks pend verbatim, and historical three-stage runs are admitted unchanged (`OP-01`, B-01). | `OP-01`'s reading prints `True True True` (base `False True True`); IMPL-1's "New tests" and "The native redispatch and the generated reader kept" readings print `OK`. |
| BC-2 | Every writer check runs with `TMPDIR` outside the repository when an external directory is writable, and on the in-worktree scratch otherwise (`OP-02`, B-02). | `OP-02`'s reading prints `True True` (base `True False`); IMPL-2's "New tests" reading prints `OK`. |
| BC-3 | A new source report whose declared negative control leaves a printed key unmoved and unnamed is refused by `draft_errors` and by `finding_guard.py check`, the reader lives once in `tools/report_preflight.py`, and every committed report stays admitted (`OP-03`, B-03). | `OP-03`'s reading prints `True True True` (base `False False False`); IMPL-3's "Moved, not copied" reading prints `[] True`, its "History exempt" reading `True False` and its "New tests" reading `OK`; `python3 references/finding_guard.py check --root . --base HEAD` exits 0. |
| BC-4 | A bounded `.json` file directly under `docs/(plumbrule/)cycle-state/evidence/` plans as retained evidence, a malformed one is refused, and non-JSON and nested paths keep their roles (`OP-04`, B-04). | IMPL-4's "At target, corrected" reading prints `True True` (base `False False`); `OP-04`'s reading prints `True` as its second key (base `False`), its first key held by the `'retained_evidence'` spelling the first guide's base item 3 records; IMPL-4's "New tests" reading prints `OK`. |
| BC-5 | `launch-verify` without `--target` provisions its verifier clone outside the repository, one per run, and an explicit `--target` is handled as before (`OP-05`, B-05). | `OP-05`'s reading prints `True True` (base `False False`); IMPL-5's "New tests" and "The route test, updated in place" readings print `OK`. |
| BC-6 | The review facts packet reads plural layer directories, lists at most 50 outliers worst-first with their full count, prints under 64 KB on this repository, and both full reviews still name its sections (`OP-06`, B-06). | `OP-06`'s reading prints `True True True True True` (base `False False False False True`); IMPL-6's "New tests" and "Wiring kept" readings print `OK`. |
| BC-7 | Claude `economy` resolves to Haiku 5.5 at `high` with a dated operator reason, the Sonnet arm, the report drafter's `medium` and every other row unchanged, inside the `review` window (`OP-07`, B-07). | `OP-07`'s reading prints `True` (base `False`); IMPL-7's "Both arms and the dated note" reading prints `[('claude-haiku-5-5', ('high',)), ('claude-sonnet-5-5', ('low',))] True`, its "The parsed and pinned lines kept" reading `4 True`, and its "The review and delivery windows" reading `True True` then two equal integers of at most 18. |
| BC-8 | The release and scope boundaries hold: no release act, no raised cap or ceiling, nothing merged (B-08). | `git diff --name-only 10a42c4f3693421d7d9a231a7e9b573d9d6bb505 HEAD -- version.txt CHANGELOG.md` prints nothing; `git diff 10a42c4f3693421d7d9a231a7e9b573d9d6bb505 HEAD -- CLAUDE.md` changes no `- Version:` line; `python3 -c "import sys;sys.path.insert(0,'.');from tools import skill_payload_budget as b;print(b.ORCHESTRATION_CODE_CAP_BYTES,b.TARGET_BYTES)"` prints `4324000 48000`; `python3 -c "import json;d=json.load(open('tests/fixtures/skill-behaviour/context-budget.json'));print(sorted((k,v['ceiling_bytes']) for k,v in d['families'].items()))"` prints `[('delivery', 266000), ('experience', 164000), ('memory', 123000), ('review', 214000)]`; `git merge-base --is-ancestor HEAD main` exits non-zero. |
| BC-9 | Every published gate stays green at the closing head, and every skill, the round's code and the context windows stay inside their budgets (B-08). | `CLAUDE.md`'s published quality block exits 0 in the round's run of record: the whole-tree tests, the five coverage floors, `python3 references/finding_guard.py check --root . --base HEAD`, `python3 tools/skill_payload_budget.py` (exit 0, no `headroom:` line), `python3 -m ruff format --check .`, `python3 -m ruff check .`, `python3 -m mypy` and `shellcheck`; IMPL-3's "Budgets and caps" reading prints an integer of at most 8500 then `True 4324000 48000` and its "Skill payload" reading `0 0`; IMPL-7's "Context figures re-recorded" reading prints `context budget: check OK; 0 files changed`. |
| BC-10 | Integrity: no test is deleted or weakened and the test count does not drop (B-08, Guardrails). | In the run of record every module of the baseline run's 192 is present and the test count is at least 7,053 plus the tests the implementation reports list as added; every "No test deleted" reading of the first guide prints its base count and `0`; every "Lane census unchanged" reading prints `[]`; the implementation reports list no deleted test. |
| BC-11 | This cycle reaches its own terminator: its closing `resume` reports the cycle complete. | `python3 tools/round_close.py resume --root . --guide <current guide> --verification <closing chain head> --ledger <absolute live ledger path> --outcome <closing outcome>`, with its `--outcome-accounting` when an EFF was emitted, prints `"cycle_complete": true` at the closing head. |

## Loop playbook (what each turn does)
1. A `delivery_round` is exactly one `/start-impl` implementation attempt plus its fresh independent
   verify. The initial guide prepares round 1; every dirty exact repair → fresh verify is the next
   round. Closing outcomes, guide execution waves, workstreams, phases, and `O(n)` observations
   do not consume a round; an IV/EFF guide spends one only at its first `/start-impl`. Before agents,
   `begin_implementation_attempt` admits that exact attempt and its cards; report acceptance spends none.
2. Derive the current in-memory state with `references/review-cycle-phase-contract.py`; execute only
   its legal next phase and persist its complete snapshot in the authoritative report/ledger. After
   that artifact is staged-role checked, committed, and digested, return only the eight-field compact
   projection. Replay a verification resume with its exact
   linked implementation report and prior chain rather than resetting it to `implement`.
   Every `/impl-guide` IV, EFF, or full re-plan copies this Goal doc, First guide, Parent cycle,
   severity floor, and Start profile onto the new guide. It includes `--runtime-profile promoted`
   only when this goal-doc records `promoted`; never infer it from a failure or the current model.
3. `implement` emits an exact implementation report. `verify` is legal only against a newer exact
   report, named as `/impl-verify`'s second argument.
4. Cumulatively dirty cards repair their exact selection on the same guide, even with target IVs.
   Record every IV in `O(n)` and carry it through repair verification. Only after no target card is
   cumulatively dirty, admit the required IV guide before another implementation attempt.
   Clean verification may enter closing outcome only with the current conformance branch's target
   OP/IV/EFF subset empty, complete global checks, and the supplied closing chain head.
5. In a fresh session run `/outcome-review {current root or effect source} {closing chain head}`.
   Account for ordered original roots against that same head, then drain effect branches in order. An
   emitted EFF replaces only its branch head; achieved emits nothing.
6. Run **Business-verify** for every BC and persist the complete pass/fail table in the authoritative
   terminal ledger before success. The compact reply carries only its artifact/digest proof.
7. This cycle's pipeline is `delivery`: no closing re-audit is owed, and drained outcomes with green BC and gates reach the terminator.

## Durable turn evidence and compact transcript surface

- Persist the complete mandatory phase snapshot from
  `references/prototype-delivery-phase-machine.md`, all package identity, BC and test-count evidence,
  routing/admission facts, gate results, target deltas, and cost rows in the authoritative report or
  terminal ledger. Deleting any durable row is a defect even if the chat projection still contains
  its summary.
- A nonterminal reply contains exactly the eight fields owned by
  `references/review-lifecycle.md`: `artifact_path`, `artifact_commit`, `artifact_sha256`,
  `target_refs_and_counts`, `highest_severity_rows`, `gate_state`, `cost_vector`, and `next_action`.
  It cannot mint or replace lifecycle evidence.
- `target_refs_and_counts` reports cycle-wide total/open/closed counts from the immutable union of
  every admitted OP/IV/EFF/CR ref and the current open subset. It never shrinks to the active
  IV/EFF/re-review branch or drops the original roots.
- At SUCCESS or BLOCKED, write the accumulated full terminal ledger exactly once, stage-role check,
  commit, and digest it; the protected phase owner mints the frozen v1 terminal attestation only when
  the operator requests one, and a cycle that ends at `cycle_complete` owes none.
  The direct phase driver passes the sealed expected object and marker to `terminal_goal_handoff`;
  only its reserved matched line reaches the transcript. The cheap evaluator exact-matches that
  line and never judges prose, BC rows, snapshots, costs, projections, or raw markers.

## Guardrails
- Max delivery rounds: 5 executable implementation → fresh-verification attempts. The 5th may reach its
  cumulative-clean outcome; `begin_implementation_attempt` for attempt 6 is `BLOCKED` before agents or an
  implementation report.
- Stall: two consecutive open-set ledger observations with globally empty `left(n)` is `BLOCKED`.
- Regression: incomplete full regression, quality gates, or holistic audit is `BLOCKED`.
- No-progress: `/start-impl` implemented 0 cards → stop.
- Integrity: never delete or weaken tests; test count must not drop between iterations.
- Scope, recurrence, material-decision, and operator gates are `BLOCKED`, never success.

## Iteration ledger (accumulated durably; emitted exactly once at a terminator)
`Iter` is an `O(n)` observation, not a `delivery_round`.
| Iter | Delivery round | Phase | Exact snapshot | BC met | Global gates | State |
|---|---|---|---|---|---|---|

## Goal condition

```text
Prowadź docs/impl-guides/operator-findings-20261209-2105-b8-luna-sandbox-and-cycle-fixes-impl-guide-20261209-2225-goal.md według references/prototype-delivery-phase-machine.md i
references/review-cycle-phase-contract.py. Review Cycle `run` lub jawna aktywacja przez operatora
zezwala na bounded multi-agent; samo wygenerowanie condition nie zezwala.
Wyznacz fazę; zapisz pełny snapshot, BC, routing/admission, gates, target delta i cost
w report/ledger. Po staged-role check, commit i digest wypisz compact projection:
artifact_path, artifact_commit, artifact_sha256, target_refs_and_counts,
highest_severity_rows, gate_state, cost_vector, next_action; bez authority.
Przed /start-impl: begin_implementation_attempt exact guide/cards; tylko admitted attempt uruchamia
agentów. Initial: /start-impl <guide>; repair: /start-impl <guide> <repair-IDs>
<exact-verify-report>. Verify wymaga nowszego reportu: /impl-verify <guide> <exact-impl-report>.
Najpierw napraw cumulatively dirty cards na tym samym guide; pełna regresja, gates i holistic audit.
Każdy otwarty IV zachowaj w repair verify. IV guide dopiero po domknięciu dirty cards.
Closing outcome dopiero po
clean cumulative verify, pustym target OP/IV/EFF bieżącej gałęzi i zielonych global gates.
Re-plan przez /impl-guide kopiuje goal_doc, first_guide, parent_cycle, severity_floor, start_profile;
--runtime-profile promoted tylko gdy start_profile=promoted.
Każdy original root/effect source rozlicz w świeżej sesji:
/outcome-review <current-source> <verification_chain_head> przeciw temu samemu head;
opróżniaj effect_queue kolejno: EFF zastępuje tylko własny branch head, achieved nic nie emituje.
Zapisz pass/fail BC-1..BC-11; nie osłabiaj testów.
Fresh /impl-verify, każdy /outcome-review i /redo-code-review: osobny no-history agent z jawnym model+effort i validated
exact stdout `python3 <resolved-toolkit>/tools/context_packet.py full-prefix --toolkit-root
<resolved-toolkit>` bez zmian, zgodnie z references/worker-execution-protocol.md → Stable launch prefix.
Potem complete mechanical
launch envelope z references/runtime-execution.md; semantic input tylko
exact invocation/paths, references/untrusted-content.md i zakaz implementation reasoning;
v2: owner wybiera read-source; v1 czyta pełne oryginały.
brak fresh execution kończy BLOCKED; brak protected capability kończy BLOCKED.
Gdy pipeline=full, pozostaw oracle w outcome: fresh /redo-code-review. Target CR:
/impl-guide <exact-redo-report> <severity_floor><PROFILE>; PROFILE="" dla start_profile=default;
PROFILE=" --runtime-profile promoted" dla start_profile=promoted; nie wpisuj nazwy modelu ani
dostawcy. accept_full_reaudit z nowym guide/report ledger zachowuje counters i wraca do implement.
Bez target CR zapisz checkpoint, dopiero wtedy state=success. SUKCES wymaga pustych
target_open_refs/effect_queue, zmierzonych roots, outcome bez EFF i zielonych gates/BC.
delivery_round = /start-impl→fresh verify próba; outcome/waves/workstreams/phases/O(n) nie liczą się.
begin_implementation_attempt dla próby 6 po 5-tym verify, dwa puste left(n),
proposed decision (rejected/discharged/landed)/version bump/scope change/decision-needed
card/non-converging subject/paperwork gate, niezielony gate lub zero kart: BLOCKED z immutable handoverem.
Przy SUCCESS/BLOCKED zapisz accumulated full terminal ledger dokładnie raz, staged-role check,
commit i digest; na żądanie operatora protected owner mintuje attestation; driver: terminal_goal_handoff(expected, marker, state).
Tylko jego exact matched line spełnia Goal; raw marker nie. BLOCKED nigdy nie pasuje do SUCCESS,
choć kończy Goal. Bez żądania wystarczy exact `"cycle_complete":true` z round_close.py resume.
```
