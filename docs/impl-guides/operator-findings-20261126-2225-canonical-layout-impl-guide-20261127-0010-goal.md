# Goal — 16.12.29: the source tree's layout, checked against its stack's own documentation — one conditional rule that convention fit applies (OP-01), the planner's new-file clause with its two-pass context re-record (OP-02), learn-project's layout record (OP-03) and kickstart's first directories (OP-04)

**Toolkit version:** 16.12.28
**Generated:** 2026-11-27 01:00:37
**Goal doc:** `docs/impl-guides/operator-findings-20261126-2225-canonical-layout-impl-guide-20261127-0010-goal.md`
**First guide:** `docs/impl-guides/operator-findings-20261126-2225-canonical-layout-impl-guide-20261127-0010.md`
**Parent cycle:** `docs/impl-guides/review-cycle-direct-change-20261127-0010.md`
**Severity floor:** low
**Start profile:** default
**Round bound:** 5
**Review Cycle pipeline:** direct-change
**Resume artifact:** none
**Source reports:** `docs/audits/operator-findings-20261126-2225-canonical-layout.md`

## Goal

16.12.29 checks a source tree's layout against the structure its stack's own documentation recommends, regardless of technology, in the reviews, in verification and in planning, and this cycle itself ends at `cycle_complete: true`:
- One conditional reference, `references/canonical-layout.md`, names no stack, URL, tree or directory vocabulary. It takes the rule from the stack's dependency manifests and its maintainer's published page, read on the web and failing by name when the page cannot be read. It censuses the tree with `git ls-files`, asks where a human finds the presentation layer, the data layer, shared against per-feature code and per-build-variant code, and records each unrecorded departure as one finding of the citing skill: medium when one of those four questions has no single answer, low otherwise.
- Convention fit applies it, so `extended-code-review`, `redo-code-review`, `latest-changes-review` and `impl-verify` 2f, and the partial reviews that inherit convention fit, reach it with no byte of their own.
- The planner places a card's new file by the rule in one conditional clause, whose two recorded `mandated_delivery_round` figures are re-recorded in a commit of their own. `learn-project` records the rule's source and the census, and `kickstart` derives a new project's first directories from its stack's documentation.
- After the release is installed, a fresh whole-tree review of the NOP Flutter tree raises the per-brand finding at medium and the by-type views finding at low.

The root is `docs/audits/operator-findings-20261126-2225-canonical-layout.md` (`OP-01` to `OP-04`).

The decisions:
- `docs/audits/operator-decisions-20261127-0005-canonical-layout.md#G-312` (network) and `#G-313` to `#G-318` (D1-A, D2-C, D3-A, D4-A, D5-A and D6-A) are Mateusz's answers.
- `#G-321` is the coordinator's set of recommended defaults in continuous mode, for his review: D3-A with the two-pass context re-record, P1's carve-out and P3 not promoted, and the closing reading counted as names-only.
- G-162 and G-175 carry the release authority, and the coordinator's brief names this package's release 16.12.29.
- The delivery is delegated under `docs/audits/operator-decisions-20261109-2150-x10-executor-act-16128.md#X-10`.

The NOP orchestrator runs the fresh review after the release, in its own session. This cycle reads that review's `## Findings` table and the tree's names, and opens no file under `app/lib`.

## Business acceptance criteria

These are goal-level and immutable for the whole loop. They are NOT per-card DoD; impl-verify verifies per-card DoD, and these verify the emergent outcome.

Every "How to verify" cell runs at the closing verification-chain head, from the toolkit repository root, under the skills-runtime venv interpreter first on `PATH` with `PYTHONPATH` and `VIRTUAL_ENV` unset, and is compared with the values the first guide states:
- the source's readings are the exact `Read how` commands of its `## Expected effects` rows, and its closing acceptance's reading and premise commands;
- the leads are the first guide's, run verbatim;
- "this cycle's commits" are the commits its implementation reports list.

BC-7 reads the whole-tree run of record at that head and starts no second one.

| ID | Criterion (observable) | How to verify |
|----|------------------------|---------------|
| BC-1 | Convention fit judges a tree's layout against the structure its stack's documentation recommends, through one conditional, stack-neutral reference, and the four callers reach it with no byte of their own (`OP-01`, `G-312`, `G-314`, `G-316`, `G-317`). | `OP-01`'s Read how prints a non-empty `'sections'` list, `'urls': 0` and `'cited': True`, where the planning base `afaa15dd56e8a4c3b44922183e41392d16e66967` prints `{'sections': [], 'urls': 0, 'cited': False}`, and its negative control prints `{'sections': [], 'urls': 1, 'cited': False}`. The first guide's IMPL-1 lead prints `True True 0` (planning base `False False 0`), and its negative control `False False 1`. The `CLAUDE.md` context one-liner prints `[]` for `references/canonical-layout.md` and for `references/convention-fit.md`. None of this cycle's commits changes `extended-code-review/SKILL.md`, `redo-code-review/SKILL.md`, `latest-changes-review/SKILL.md`, `impl-verify/SKILL.md` or `references/review-areas.md`. |
| BC-2 | The planner places a card's new file by the rule, through one conditional clause in Step 2 item 5, and `impl-guide/SKILL.md` keeps inside its payload target (`OP-02`, `G-315`, `G-316`). | `OP-02`'s Read how prints `True` (planning base `False`), and its negative control `False`. The first guide's IMPL-2 lead prints `<b> True` with `b` at most 48,000 (planning base `47889 False`). `python3 tools/skill_payload_budget.py` exits 0 with `TARGET_BYTES` 48,000 and `TARGET_EXEMPTIONS` empty. None of this cycle's commits changes `references/worker-execution-protocol.md` or `start-impl/SKILL.md`. |
| BC-3 | `learn-project` records the layout rule's source and the census, inside its invocation budget (`OP-03`, `G-318`). | `OP-03`'s Read how prints `True` (planning base `False`), and its negative control `False`. The first guide's IMPL-3 lead prints `<b> True` with `b` below 68,000 (planning base `64332 False`). `python3 -m unittest tests.test_project_context_contract.LearnProjectFanoutContractTests` prints `OK`. |
| BC-4 | `kickstart` derives a new project's first directories from its stack's documented structure (`OP-04`, `G-318`). | `OP-04`'s Read how prints `True` (planning base `False`), and its negative control `False`. The first guide's IMPL-4 lead prints `<b> True` (planning base `41104 False`). |
| BC-5 | The clause's context re-record lands as its own commit, and every recorded context figure matches the tree (`OP-02`, `G-321`). | `python3 tools/context_budget_rerecord.py check --root .` prints `context budget: check OK; 0 files changed`. Each of this cycle's commits that changes `tests/fixtures/skill-behaviour/context-budget.json` changes no other path and follows a commit of this cycle that changes `impl-guide/SKILL.md`; the first round lands exactly one. Together they move only `mandated_delivery_round`'s `mandatory_path_bytes` and `distinct_bytes`, each by the clause's net bytes (878,074 → 878,138 and 432,245 → 432,309 with the source's +64 B). In the run of record `tests.test_skill_behaviour.ContextCostTests` and `tests.test_context_budget_rerecord.ContextBudgetRerecordTests` pass. |
| BC-6 | After the release carrying `OP-01` is installed, a fresh whole-tree review of the NOP tree raises one medium finding that per-flavour and per-brand code has no single home, naming `domain/`, `screens/` and `theme/`, and one low finding that the views are organised by type in `screens/` and `widgets/`, against the documented `ui/<feature_name>/`, each citing the documentation's URL and access date (B-14, `G-318`, `G-321`). | First the source's premise command, names only, at the reviewed head: it must print a `scattered` set that holds `domain`, `screens` and `theme`, and `'ui': 0`. At planning it printed `{'scattered': {'domain': 2, 'screens': 1, 'theme': 5, 'widgets': 2}, 'screens': 178, 'widgets': 121, 'ui': 0}` at `6055e428`. If it does not, the criterion has lost its premise and goes back to the operator instead of failing. Then the source's closing reading, from the toolkit root at the closing head with `R` set to the absolute path of the NOP session's fresh `/extended-code-review` or `/redo-code-review` report of `app/lib` at the head of `nop-figma-parity-20261102`, prints both values at least 1. With `R` unset it prints `{'brand_medium': 0, 'by_type_low': 0}`. On the first guide's stand-in it prints `{'brand_medium': 1, 'by_type_low': 1}` for `measure/fixtures/p6-positive.md` and zeros for `p6-swapped.md` and `p6-no-source.md`. The NOP orchestrator relays the report's path and the printed line, and the closing owner may re-run it read-only, opening the report's `## Findings` table and no file under `app/lib`. |
| BC-7 | The batch lands without regressions: no test is deleted or weakened, and the release gate stays green (integrity). | The whole-tree count at the closing head is not below the guide baseline's 6,098: `Ran 6098 tests` at `ad036337fd44aa07b4e73071bd0b50764fc4c5da`, on this host. In that run of record these pass: `tests.test_skill_behaviour`, `tests.test_lightweight_contract`, `tests.test_runtime_execution_contract`, `tests.test_project_context_contract`, `tests.test_skill_payload_budget`, `tests.test_context_budget_rerecord`, `tests.test_version_consistency`, `tests.test_artifact_roots`, `tests.test_falsifiable_card_contract`, `tests.test_gate_reader_scope_contract`, `tests.test_goal_loop_contract`, `tests.test_review_cycle_change_brief_contract`, `tests.test_review_cycle_phase_contract`, `tests.test_tests_review_contract`, `tests.test_report_content_contract_2`, `tests.test_finding_guard`, `tests.test_lifecycle_gate_dispatch` and `tests.test_round_evidence`. Every command of `CLAUDE.md`'s published quality block exits 0 at that head, and `python3 references/finding_guard.py check --root . --base HEAD` exits 0. |
| BC-8 | This cycle reaches its own `floor met` terminator: its closing `resume` reports the cycle complete. | `python3 tools/round_close.py resume --root . --guide <current guide> --verification <closing chain head> --ledger <absolute live ledger path> --outcome <closing outcome>`, with its `--outcome-accounting` when it emits an EFF, prints `"cycle_complete": true` at the closing head. |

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
7. This cycle's pipeline is `direct-change`: no closing re-audit is owed, and drained outcomes with green BC and gates reach the terminator. BC-6 needs the release carrying `OP-01` installed and the NOP session's fresh review, so the closing outcome and Business-verify follow them.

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
Prowadź docs/impl-guides/operator-findings-20261126-2225-canonical-layout-impl-guide-20261127-0010-goal.md według references/prototype-delivery-phase-machine.md i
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
zwykłą regułą kart; resztę przenieś z dowodem. Zapisz pass/fail BC-1..BC-8; nie osłabiaj testów.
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
