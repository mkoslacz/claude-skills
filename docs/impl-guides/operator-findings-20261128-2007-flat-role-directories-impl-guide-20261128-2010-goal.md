# Goal — 16.12.38: flat role directories — `tools/layout_census.py` reads one level below a role directory by a size trigger and a name-key trigger, `references/canonical-layout.md` judges a listed role directory and proposes its grouping (OP-01), and a writer adding a file to a listed directory records the tool's line as a deviation (OP-02)

**Toolkit version:** 16.12.37
**Generated:** 2026-11-28 20:10:00
**Goal doc:** `docs/impl-guides/operator-findings-20261128-2007-flat-role-directories-impl-guide-20261128-2010-goal.md`
**First guide:** `docs/impl-guides/operator-findings-20261128-2007-flat-role-directories-impl-guide-20261128-2010.md`
**Parent cycle:** `docs/impl-guides/review-cycle-direct-change-20261128-2010.md`
**Severity floor:** low
**Start profile:** default
**Round bound:** 10
**Review Cycle pipeline:** direct-change
**Resume artifact:** none
**Source reports:** `docs/audits/operator-findings-20261128-2007-flat-role-directories.md`

## Goal

16.12.38 reads the files inside one role directory, so a hundred views side by side in one directory become a reported departure with a proposed grouping, and a writer that adds a file there says so, and this cycle itself ends at `cycle_complete: true`:
- `tools/layout_census.py` reads `git ls-files` paths on stdin and lists, as JSON, each directory whose direct files are flat by either of two triggers: 20 or more direct files and no subdirectory, whatever the names (D5-A), or at least two name keys of three or more files each that cover at least half of the directory. A name key is read after the tool's role words are dropped from both ends of a stem (D6-A). It runs no Git, imports nothing from the toolkit and writes nothing, and `review-cycle/SKILL.md`'s step table claims it.
- `references/canonical-layout.md` `## Reading` pipes the census into the tool and judges a listed role directory against the maintainer's rule, else the declared structure, else the missing declaration. Its `## Recording` proposes one subdirectory per name key and a grouping by judgment, recorded as judgment, for the unkeyed files. It names no stack, URL or role word, and G-314's severity is unchanged.
- A writer whose new file puts it in a directory the tool lists by either trigger still uses its card's path, moves nothing, and records the tool's line under `## Deviations from plan`. `references/worker-execution-protocol.md` and `references/convention-fit.md` change by 0 B.
- The reference stays inside `learn-project`'s 68,000 B invocation budget, and no context figure is re-recorded.

The root is `docs/audits/operator-findings-20261128-2007-flat-role-directories.md` (`OP-01`, `OP-02`).

The decisions:
- `docs/audits/operator-decisions-20261128-2009-flat-role-directories.md#G-371` holds Mateusz's answers D4-A, D5-A at 20 and D6-A.
- `#G-372` holds the coordinator's promotion defaults in continuous mode, for his review, with P1 not promoted.
- G-162 and G-175 carry the release authority, and the coordinator's brief names this package's release 16.12.38.
- The delivery is delegated under `docs/audits/operator-decisions-20261109-2150-x10-executor-act-16128.md#X-10`.

No reading or test opens another repository: every one runs the tool over synthetic path lists.

## Business acceptance criteria

These are goal-level and immutable for the whole loop. They are NOT per-card DoD; impl-verify verifies per-card DoD, and these verify the emergent outcome.

Every "How to verify" cell runs at the closing verification-chain head, from the toolkit repository root, under the skills-runtime venv interpreter first on `PATH` with `PYTHONPATH` and `VIRTUAL_ENV` unset, and is compared with the values the first guide states:
- the source's readings are the exact `Read how` commands of its `## Expected effects` rows;
- the leads are the first guide's, run verbatim;
- the mutants are the six of the source's `E-12`, under `/Users/botmateusz/workspaces/claude/claude-skills/.plumbrule/tmp.noindex/evidence/c30-next-20261116/flat/`;
- "this cycle's commits" are the commits its implementation reports list.

BC-5 reads the whole-tree run of record at that head and starts no second one.

| ID | Criterion (observable) | How to verify |
|----|------------------------|---------------|
| BC-1 | A review reads one level below a role directory: the tool lists a flat directory by size and by name keys and leaves the boundary cases unlisted, and the reference names the tool, judges a listed role directory and proposes its grouping, naming no role word (`OP-01`, `G-371` D4-A, D5-A, D6-A; `G-372` (1) to (10)). | `OP-01`'s Read how prints `{'flat': ['lib/views:keys+size'], 'grouped': [], 'small': [], 'one_feature': [], 'shared': [], 'no_prefix': [], 'unique_25': ['lib/views:size'], 'unique_19': [], 'unique_25_subdir': [], 'widget_prefix': ['lib/widgets:keys'], 'role_only': [], 'cited': True}`, where the planning base `9f07f7ebbfda1cb0313db93fd0421c264f8c168f` prints every fixture `'absent'` and `'cited': False`, and its negative control prints `'cited': False`. The first guide's IMPL-1 lead prints `'tool': True`, `'recording': True`, `'rows': 1`, `'size_constant': 20`, `'forbidden_imports': []`, `'reading_role_words': []` and the guide's `name_keys`, `role_words` and `entry` values (planning base `{'tool': False, 'recording': False, 'rows': 0}`), and its negative control prints `'reading_role_words': ['page']`. |
| BC-2 | A writer adding a file to a directory the tool lists by either trigger, with the new file included, records the tool's line under `## Deviations from plan`, and the writer's two instruction files are unchanged (`OP-02`, `G-371` D4-A, D5-A; `G-372` (11), (12)). | `OP-02`'s Read how prints `{'keys_without': [], 'keys_with_new_file': ['lib/views:keys'], 'size_without': [], 'size_with_new_file': ['lib/views:size'], 'clause': True}` (planning base every value `'absent'` and `'clause': False`), and its negative control prints `'clause': False`. The first guide's IMPL-2 lead prints `'references/worker-execution-protocol.md': 28834` and `'references/convention-fit.md': 5260`, as at the planning base. None of this cycle's commits changes `references/worker-execution-protocol.md` or `references/convention-fit.md`. |
| BC-3 | The readings and the tests are falsifiable: each one-change mutant of the tool changes a reading and fails the module (`OP-01`, `OP-02`, `G-371` D4-A's accepted risk). | In a scratch clone of the closing head, with each of `neg2size`, `neg2share`, `neg2norole`, `neg2nosize`, `neg2subdir` and `neg2roleself`'s `tools/layout_census.py` in place of the tool, `OP-01`'s Read how prints at least one fixture value that differs from BC-1's, and `python3 -m unittest tests.test_layout_census` fails; with the tool restored it passes. In the run of record `tests.test_layout_census` passes and `python3 -m coverage report --include='tools/*' --fail-under=83` exits 0. |
| BC-4 | The budgets hold and no context figure moves: `learn-project`'s invocation stays under 68,000 B, `review-cycle/SKILL.md` under its payload target, and nothing is re-recorded (`OP-01`, `OP-02`; the first guide's deviation 1). | The first guide's IMPL-2 lead prints `'references/canonical-layout.md'` at most 3,520 and `'learn_project_bytes'` below 68,000 (planning base 2,450 and 66,929). `python3 tools/skill_payload_budget.py` exits 0 with `review-cycle` at most 48,000 B, `TARGET_BYTES` 48,000 and `TARGET_EXEMPTIONS` empty. `python3 tools/context_budget_rerecord.py check --root .` prints `context budget: check OK; 0 files changed`. None of this cycle's commits changes `tests/fixtures/skill-behaviour/context-budget.json` or `LEARN_PROJECT_INVOCATION_BUDGET` in `tests/test_project_context_contract.py`. |
| BC-5 | The batch lands without regressions: no test is deleted or weakened, and the release gate stays green (integrity). | The whole-tree count at the closing head is not below the guide baseline's 6,045: `Ran 6045 tests` at `44ff90e3112716dbcff7aa23617443b71f2a803a`, on this host. In that run of record these pass: `tests.test_layout_census`, `tests.test_continuous_mode_contract`, `tests.test_project_context_contract`, `tests.test_skill_payload_budget`, `tests.test_context_budget_rerecord`, `tests.test_skill_behaviour`, `tests.test_lightweight_contract`, `tests.test_runtime_execution_contract`, `tests.test_falsifiable_card_contract`, `tests.test_finding_guard`, `tests.test_gate_reader_scope_contract`, `tests.test_goal_loop_contract`, `tests.test_review_cycle_change_brief_contract`, `tests.test_tests_review_contract`, `tests.test_lifecycle_gate_dispatch`, `tests.test_concurrent_test_run`, `tests.test_version_consistency` and `tests.test_report_content_contract_2`. Every command of `CLAUDE.md`'s published quality block exits 0 at that head, and `python3 references/finding_guard.py check --root . --base HEAD` exits 0. |
| BC-6 | This cycle reaches its own `floor met` terminator: its closing `resume` reports the cycle complete. | `python3 tools/round_close.py resume --root . --guide <current guide> --verification <closing chain head> --ledger <absolute live ledger path> --outcome <closing outcome>`, with its `--outcome-accounting` when it emits an EFF, prints `"cycle_complete": true` at the closing head. |

## Loop playbook (what each turn does)
1. A `delivery_round` is exactly one `/start-impl` implementation attempt plus its fresh independent
   verify. The initial guide prepares round 1; every dirty exact repair → fresh verify is the next
   round. Scoped and closing outcomes, guide execution waves, workstreams, phases, and `O(n)` observations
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
   After verification, a fresh scoped outcome may measure findings whose every covering card the
   current report explicitly marks verified, concurrently with dirty repair. It binds that report
   as its second argument, reconciles the measured and achieved refs, opens no effect branch
   and consumes no closing root.
   Clean verification may enter closing outcome only with the current conformance branch's target
   OP/IV/EFF subset empty, complete global checks, and the supplied closing chain head. Join
   pending scoped runs before closing; the closing outcome's fresh reading owns every non-achieved
   scoped finding.
5. In a fresh session run `/outcome-review {current root or effect source} {closing chain head}`.
   Account for ordered original roots against that same head, then drain effect branches in order. An
   emitted EFF replaces only its branch head; achieved emits nothing. Re-measure scoped achieved
   refs iff declared card scope changed since their named commit, using
   the existing card rule. Otherwise carry exact scoped evidence; every original root is still accounted for.
6. Run **Business-verify** for every BC and persist the complete pass/fail table in the authoritative
   terminal ledger before success. The compact reply carries only its artifact/digest proof.
7. This cycle's pipeline is `direct-change`: no closing re-audit is owed, and drained outcomes with green BC and gates reach the terminator.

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
Prowadź docs/impl-guides/operator-findings-20261128-2007-flat-role-directories-impl-guide-20261128-2010-goal.md według references/prototype-delivery-phase-machine.md i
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
Scoped outcome po verify mierzy tylko refs z kartami jawnie verified w tym raporcie (drugi
argument), równolegle z repair; bez effect branch. Closing outcome dopiero po clean cumulative verify,
pustym target OP/IV/EFF bieżącej gałęzi i zielonych global gates.
Re-plan przez /impl-guide kopiuje goal_doc, first_guide, parent_cycle, severity_floor, start_profile;
--runtime-profile promoted tylko gdy start_profile=promoted.
Każdy original root/effect source rozlicz w świeżej sesji:
/outcome-review <current-source> <verification_chain_head> przeciw temu samemu head;
opróżniaj effect_queue kolejno: EFF zastępuje tylko własny branch head, achieved nic nie emituje.
Dołącz scoped runs; achieved mierz ponownie iff scope kart zmienił się od commita scoped reportu,
zwykłą regułą kart; resztę przenieś z dowodem. Zapisz pass/fail BC-1..BC-6; nie osłabiaj testów.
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
