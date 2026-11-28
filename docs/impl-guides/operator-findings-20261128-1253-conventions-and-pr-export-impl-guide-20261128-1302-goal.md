# Goal — 16.12.36: convention fit up front and a clean PR export — the writer reads convention fit before it writes (OP-01), `impl-verify` reads readability per card as convention fit's check 4 (OP-02), both with one two-pass context re-record, and a `pr-export` skill with its `tools/pr_export.py` (OP-03)

**Toolkit version:** 16.12.35
**Generated:** 2026-11-28 13:02:00
**Goal doc:** `docs/impl-guides/operator-findings-20261128-1253-conventions-and-pr-export-impl-guide-20261128-1302-goal.md`
**First guide:** `docs/impl-guides/operator-findings-20261128-1253-conventions-and-pr-export-impl-guide-20261128-1302.md`
**Parent cycle:** `docs/impl-guides/review-cycle-direct-change-20261128-1302.md`
**Severity floor:** low
**Start profile:** default
**Round bound:** 5
**Review Cycle pipeline:** direct-change
**Resume artifact:** none
**Source reports:** `docs/audits/operator-findings-20261128-1253-conventions-and-pr-export.md`

## Goal

16.12.36 holds a card's new code to convention fit before and after it is written, judges readability per card, and exports a private copy's product work onto a clean local branch for a company PR, and this cycle itself ends at `cycle_complete: true`:
- Every writer brief's `### Step 4: Implement` sends a writer whose card adds code to `references/convention-fit.md` before it writes, through the exact bytes `tools/context_packet.py full-prefix` sends, and convention fit's opening names the writer. `start-impl/SKILL.md` is unchanged.
- Convention fit's check 4, **Readability**, asks for names that state a domain role, a name for every new literal whose meaning its site does not state, and one shared constant for one value with one meaning at three or more sites, with `0`, `1`, `-1`, empty values, literals named at their site, a test's own values and localised copy exempt. `impl-verify` 2f runs every check of the file, so each miss is an `IV-nn` of Type `Convention fit`, and the reviews that cite convention fit reach check 4 through the same file.
- `/pr-export` runs `tools/pr_export.py`. Its `plan` prints the Plumbrule-owned paths it cuts, derived from the toolkit's own readers, the product paths it keeps and the leaks it finds, and writes nothing. Its `build` refuses a tool-marked branch name, an existing branch, a leaking message and a base that is not an ancestor, and otherwise writes one squashed local branch through a temporary index. `--update` appends a fast-forward commit. The tool touches no checkout, index, current branch or remote, and the skill runs the push and `gh pr create` only on the operator's command, never with force.
- The context figures the first two move, and the 31st installed skill, are re-recorded by the two-pass route in commits of their own.

The root is `docs/audits/operator-findings-20261128-1253-conventions-and-pr-export.md` (`OP-01` to `OP-03`).

The decisions:
- `docs/audits/operator-decisions-20261128-1300-conventions-and-pr-export.md#G-365` (D1-A) and `#G-366` (D2-A) are Mateusz's answers.
- `#G-367` is the coordinator's thirteen promotion defaults in continuous mode, for his review, with P1 to P6 not promoted.
- G-162 and G-175 carry the release authority, and the coordinator's brief names this package's release 16.12.36.
- The delivery is delegated under `docs/audits/operator-decisions-20261109-2150-x10-executor-act-16128.md#X-10`.

No reading opens a consumer repository: `OP-03`'s reading and its tests build synthetic repositories under temporary directories.

## Business acceptance criteria

These are goal-level and immutable for the whole loop. They are NOT per-card DoD; impl-verify verifies per-card DoD, and these verify the emergent outcome.

Every "How to verify" cell runs at the closing verification-chain head, from the toolkit repository root, under the skills-runtime venv interpreter first on `PATH` with `PYTHONPATH` and `VIRTUAL_ENV` unset, and is compared with the values the first guide states:
- the source's readings are the exact `Read how` commands of its `## Expected effects` rows;
- the leads are the first guide's, run verbatim;
- "this cycle's commits" are the commits its implementation reports list.

BC-6 reads the whole-tree run of record at that head and starts no second one.

| ID | Criterion (observable) | How to verify |
|----|------------------------|---------------|
| BC-1 | Every writer brief sends a writer whose card adds code to convention fit before it writes, through the protocol bytes `full-prefix` sends, and convention fit's opening names the writer (`OP-01`, `G-365`, `G-367` (1)). | `OP-01`'s Read how prints `True`, where the planning base `d9984a99300a07e58af04ae21680da0bfc641ff3` prints `False`, and its negative control prints `False`. The first guide's IMPL-1 lead prints `True <b>` (planning base `False 28673`), and its negative control `False <b>`. None of this cycle's commits changes `start-impl/SKILL.md`, `tools/wave_driver.py` or `tools/context_packet.py`. |
| BC-2 | `impl-verify` judges readability per card through convention fit's check 4, and 2f runs every check of the file without growing `impl-verify`'s path (`OP-02`, `G-365`, `G-367` (3), (4)). | `OP-02`'s Read how prints `{'checks': ['Conventions.', 'Existing code.', 'Existing mechanism.', 'Readability.'], '2f_cites_file': True, '2f_enumerates_three': False}` (planning base three labels and `'2f_enumerates_three': True`), and its negative control prints `'checks': []`. The first guide's IMPL-2 lead prints its five booleans `True` and `'impl_verify_bytes'` below 46,642 (planning base every boolean `False`, 46,642). `python3 tools/skill_payload_budget.py` exits 0 with `TARGET_BYTES` 48,000 and `TARGET_EXEMPTIONS` empty. None of this cycle's commits changes `references/review-areas.md`, `pragmatic-review/SKILL.md`, `references/pragmatic-review-areas.md`, `extended-code-review/SKILL.md`, `redo-code-review/SKILL.md` or `latest-changes-review/SKILL.md`. |
| BC-3 | `tools/pr_export.py` cuts exactly the Plumbrule-owned paths, keeps the product document under `docs/audits/`, warns on the leaking comment, refuses a marked branch name and a leaking message, builds a branch holding only product files, and leaves the private branch untouched (`OP-03`, `G-366`, `G-367` (5) to (10)). | `OP-03`'s Read how prints exactly its after-this-finding value, where the planning base prints its emission value with `'tool': False`. Re-run on the first guide's stand-in clone with `measure/neg_handlist.py` in place of the tool it drops `docs/audits/security-audit-2025.md` from `kept` and `branch_tree`, and with `measure/neg_nomarker.py` it prints `'marker_refused': False`. The first guide's IMPL-3 lead L4 prints `0 True True` (planning base `None False False`), and its negative control `1 False False`. In the run of record `tests.test_pr_export` passes, and `python3 -m coverage report --include=tools/pr_export.py` reads at least 83 % on its combined dataset. `grep -c -E "'(push|fetch|pull|remote)'" tools/pr_export.py` prints `0`. |
| BC-4 | `pr-export` is installed as the 31st skill, registered in every inventory the readers read, and its description claims no other skill's routing brief (`OP-03`, `G-367` (11), (12)). | The first guide's IMPL-3 lead L3 prints `{'link': '../references', 'skills': 31, 'unassigned': True, 'maps': [True, True, True], 'count': True, 'step_row': True}` (planning base `{'link': None, 'skills': 30, 'unassigned': False, 'maps': [False, False, False], 'count': False, 'step_row': False}`), and its negative control prints `'unassigned': False`. In the run of record `tests.test_skill_behaviour.RoutingTests`, `tests.test_skill_behaviour.UntrustedContentWiringTests`, `tests.test_artifact_roots`, `tests.test_finding_prefix_census`, `tests.test_continuous_mode_contract` and `tests.test_version_consistency` pass. `git diff d9984a99300a07e58af04ae21680da0bfc641ff3 HEAD -- tests/fixtures/skill-behaviour/routing-briefs.json` changes no `brief` string and no `claim_threshold`, and adds no `allowances` entry naming `pr-export`. |
| BC-5 | The context figures the cards move are re-recorded in commits of their own, and every recorded context figure matches the tree (`OP-01`, `OP-02`, `OP-03`, `G-367` (2), (12)). | `python3 tools/context_budget_rerecord.py check --root .` prints `context budget: check OK; 0 files changed`. Each of this cycle's commits that changes `tests/fixtures/skill-behaviour/context-budget.json` changes no path outside `CLAUDE.md`, that fixture and `tests/test_skill_behaviour.py`, and follows a commit of this cycle that changes `impl-verify/SKILL.md`; the first round lands exactly two. Together they move `delivery.measured_max_bytes` to `impl-verify`'s live invocation bytes (239,991 → 239,951 B with the source's −40 B), `mandated_delivery_round`'s `mandatory_path_bytes` and `distinct_bytes` by the two cards' net bytes (878,110 → 878,231 and 432,302 → 432,423 with the source's +161 B and −40 B), and `measured_at_commit` to 31 installed skills. In the run of record `tests.test_skill_behaviour.ContextCostTests` and `tests.test_context_budget_rerecord.ContextBudgetRerecordTests` pass. |
| BC-6 | The batch lands without regressions: no test is deleted or weakened, and the release gate stays green (integrity). | The whole-tree count at the closing head is not below the guide baseline's 6,010: `Ran 6010 tests` at `41700d8cf03fa4bea433b129d0ec62fa397a1ae9`, on this host. In that run of record these pass: `tests.test_skill_behaviour`, `tests.test_lightweight_contract`, `tests.test_runtime_execution_contract`, `tests.test_skill_payload_budget`, `tests.test_context_budget_rerecord`, `tests.test_version_consistency`, `tests.test_artifact_roots`, `tests.test_finding_prefix_census`, `tests.test_continuous_mode_contract`, `tests.test_pr_export`, `tests.test_falsifiable_card_contract`, `tests.test_gate_reader_scope_contract`, `tests.test_goal_loop_contract`, `tests.test_review_cycle_change_brief_contract`, `tests.test_review_cycle_phase_contract`, `tests.test_tests_review_contract`, `tests.test_report_content_contract_2`, `tests.test_finding_guard`, `tests.test_lifecycle_gate_dispatch` and `tests.test_round_evidence`. Every command of `CLAUDE.md`'s published quality block exits 0 at that head, and `python3 references/finding_guard.py check --root . --base HEAD` exits 0. |
| BC-7 | This cycle reaches its own `floor met` terminator: its closing `resume` reports the cycle complete. | `python3 tools/round_close.py resume --root . --guide <current guide> --verification <closing chain head> --ledger <absolute live ledger path> --outcome <closing outcome>`, with its `--outcome-accounting` when it emits an EFF, prints `"cycle_complete": true` at the closing head. |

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
Prowadź docs/impl-guides/operator-findings-20261128-1253-conventions-and-pr-export-impl-guide-20261128-1302-goal.md według references/prototype-delivery-phase-machine.md i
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
zwykłą regułą kart; resztę przenieś z dowodem. Zapisz pass/fail BC-1..BC-7; nie osłabiaj testów.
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
