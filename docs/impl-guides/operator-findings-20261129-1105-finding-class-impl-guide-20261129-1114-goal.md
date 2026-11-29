# Goal — 16.12.48: finding class — a `CR-`, `LCR-` or `IV-` finding declares its class and its population sweep, its expected effect reads the population (OP-01), its card scopes every instance and its writer re-sweeps (OP-02), and its verifier re-sweeps with a planted sibling (OP-03)

**Toolkit version:** 16.12.46
**Generated:** 2026-11-29 11:14:00
**Goal doc:** `docs/impl-guides/operator-findings-20261129-1105-finding-class-impl-guide-20261129-1114-goal.md`
**First guide:** `docs/impl-guides/operator-findings-20261129-1105-finding-class-impl-guide-20261129-1114.md`
**Parent cycle:** `docs/impl-guides/review-cycle-direct-change-20261129-1114.md`
**Severity floor:** low
**Start profile:** default
**Round bound:** 5
**Review Cycle pipeline:** direct-change
**Resume artifact:** none
**Source reports:** `docs/audits/operator-findings-20261129-1105-finding-class.md`

## Goal

16.12.48 builds G-391's C into the skills for every repository: a finding names the class it breaks and the population it reads, so a repair of one instance no longer closes it, and this cycle itself ends at `cycle_complete: true`:
- A `CR-`, `LCR-` or `IV-` `## Findings` row declares exactly one reader-visible clause, `Class: {invariant}; sweep: `{command}`; instances: {N}` or `Class: singular — {reason}`, before `Reach:` in an `IV-` row. Its expected effect runs the sweep, and its `Value at emission` lists the `{N}` instances with a target of 0 or of named listed exceptions. `references/finding-class.md` owns the rule, `references/review-lifecycle.md` `## Expected effects` cites it in one sentence, and the six emitting templates' worked rows each pass the new reader (`OP-01`).
- A guide card sourcing a class finding scopes every listed instance's path and runs the sweep in its Definition of Done. The writer re-runs the sweep in worker Step 2, and the implementation report records `## Class sweeps`, where a value off target is reported (`OP-02`).
- `impl-verify` `#### 2g. Finding class` re-runs the sweep, plants one sibling in a managed probe worktree and records `## Class negative controls`. A card is `verified` only when the sweep meets its target and the sibling raises the count (`OP-03`).
- The sweep is data: no toolkit reader executes it. The rule is prospective, so the readers run on the staged subject only and no committed report is swept.
- `impl-guide/SKILL.md`, `start-impl/SKILL.md` and `review-cycle/SKILL.md` change by 0 B, `impl-verify/SKILL.md` stays under the 48,000 B payload target, and the owed context re-record lands in its two-pass route inside the ceilings in force at the closing head.

The root is `docs/audits/operator-findings-20261129-1105-finding-class.md` (`OP-01`, `OP-02`, `OP-03`).

The decisions:
- `docs/audits/operator-decisions-20261129-1048-fix-classes-not-instances.md#G-391` holds Mateusz's answer "D8-C, potem A, potem B".
- `docs/audits/operator-decisions-20261129-1113-finding-class.md#G-392` holds the coordinator's promotion defaults in continuous mode, for his review.
- The delivery ceiling question IMPL-1 carries as `**Decision needed:**` is answered by a decision row the coordinator records before wave 1; the first guide's `## Open at planning` names it.
- G-162 and G-175 carry the release authority, and the coordinator's brief names this package's release 16.12.48.
- The delivery is delegated under `docs/audits/operator-decisions-20261109-2150-x10-executor-act-16128.md#X-10`.

No reading or test opens another repository: every one builds synthetic reports in memory.

## Business acceptance criteria

These are goal-level and immutable for the whole loop. They are NOT per-card DoD; impl-verify verifies per-card DoD, and these verify the emergent outcome.

Every "How to verify" cell runs at the closing verification-chain head, from the toolkit repository root, under the skills-runtime venv interpreter first on `PATH` with `PYTHONPATH` and `VIRTUAL_ENV` unset, and is compared with the values the first guide states:
- the source's readings are the exact `Read how` commands of its `## Expected effects` rows;
- the leads are the first guide's, run verbatim;
- the mutants are the four of the source's `E-16`, under `/Users/botmateusz/workspaces/claude/claude-skills/.plumbrule/tmp.noindex/evidence/c30-next-20261116/cls/mutants/`;
- "this cycle's commits" are the commits its implementation reports list.

BC-6 reads the whole-tree run of record at that head and starts no second one.

| ID | Criterion (observable) | How to verify |
|----|------------------------|---------------|
| BC-1 | A review or IV finding declares its class and reads its population, and the reader refuses each one-instance shape: no clause, a class effect reading one file, a count mismatch, no target, a singular claim without a reason, an unclassed `IV-` row and a hidden clause, while a class-wide row, named exceptions, a reasoned singular row and an `OP-` row pass (`OP-01`, `G-392` (1) to (5)). | `OP-01`'s Read how prints `{'instance_only': True, 'class_effect_one_instance': True, 'count_mismatch': True, 'no_target': True, 'class_wide': False, 'exceptions': False, 'singular': False, 'singular_no_reason': True, 'iv_unclassed': True, 'op_row': False, 'hidden_clause': True, 'unclassed_template_rows': 0, 'cited': True}`, where the planning base `d99eb3434bfa41ad9cda5733c6d852df6f8bc8d1` prints every fixture `'absent'`, `'unclassed_template_rows': 17` and `'cited': False`, and its two negative controls print `'cited': False` and `'unclassed_template_rows': 0`. The first guide's IMPL-1 lead prints `'reader': True`, `'claude_bullet': True`, `'iv_class_before_reach': [True, True, True]`, and for each of the six templates its planning-base row list with every row declared and `0` errors, every row of the five review templates in class form and at least one `impl-verify` row in class form (planning base `{'reader': False, 'claude_bullet': False, 'iv_class_before_reach': [False, False, False]}`); its negative control prints `'claude_bullet': False`. |
| BC-2 | A card sourcing a class finding scopes every instance and runs the sweep, and a writer that fixes one instance of three is refused unless it reports the rest (`OP-02`, `G-392` (6), (7)). | `OP-02`'s Read how prints `{'card_one_instance': True, 'card_no_sweep': True, 'card_class_wide': False, 'card_singular_source': False, 'impl_no_row': True, 'impl_one_fixed': True, 'impl_reported': False, 'impl_bad_outcome': True, 'impl_class_wide': False, 'cited': True}` (planning base every fixture `'absent'` and `'cited': False`), and its negative control prints `'cited': False`. The first guide's IMPL-2 lead prints `{'two_sources_one_scoped': ['r.md', 'x.md'], 'exceptions_at_target': [], 'exceptions_off_target': True, 'sweeps_header': True}`, and its negative control `'sweeps_header': False`. |
| BC-3 | A verifier re-sweeps with a planted sibling: a card fixing one instance of three, a sweep the sibling does not move, a control with no plant and a verified card with no control row are refused, and a `partial` card owes no row (`OP-03`, `G-392` (8)). | `OP-03`'s Read how prints `{'verified_no_control': True, 'verified_one_instance_fix': True, 'verified_no_flip': True, 'verified_no_plant': True, 'partial_one_instance_fix': False, 'verified_class_wide': False, 'cited': True}` (planning base every fixture `'absent'` and `'cited': False`), and its negative control prints `'cited': False`. The first guide's IMPL-3 lead prints `'exceptions_verified': []`, `'exceptions_zero_now': True`, `'order': True`, `'controls_header': True`, `'probe_reference': True` and `'impl_verify_bytes'` at most 48,000, and its negative control `'controls_header': False`. |
| BC-4 | The readings are falsifiable and the readers are tested: each of the four one-change mutants flips its own fixture, and the reader tests pin the source's fixtures by exact value (`OP-01` to `OP-03`, `E-16`). | In a scratch clone of the closing head, with each of `m1-no-effect-sweep`, `m2-no-scope`, `m3-no-flip` and `m4-no-target` in place of `tools/report_preflight.py`, the source's readings print `'class_effect_one_instance': False`, `'card_one_instance': False`, `'verified_no_flip': False` and `'verified_one_instance_fix': False` respectively, every other value unchanged. In the run of record the class tests of `tests.test_falsifiable_card_contract` pass and `python3 -m coverage report --include='tools/*' --fail-under=83` exits 0. |
| BC-5 | The budgets hold and the owed context re-record lands: three delivery skills unchanged, `impl-verify` under the payload target, every family maximum re-recorded under a ceiling that clears its headroom floor (`OP-01` to `OP-03`, `G-392` (6), (7), (12); IMPL-1's decision). | `python3 tools/skill_payload_budget.py` exits 0 with `TARGET_BYTES` 48,000 and `TARGET_EXEMPTIONS` empty. None of this cycle's commits changes `impl-guide/SKILL.md`, `start-impl/SKILL.md` or `review-cycle/SKILL.md`. `python3 tools/context_budget_rerecord.py check --root .` prints `context budget: check OK; 0 files changed`. The `CLAUDE.md` context one-liner prints `[]` for `references/finding-class.md`. Any `ceiling_bytes` this cycle's commits change is changed only by the commit the decision row IMPL-1's `**Decision needed:**` names. |
| BC-6 | The batch lands without regressions: no test is deleted or weakened, and the release gate stays green (integrity). | The whole-tree count at the closing head is not below the guide baseline's 6,098: `Ran 6098 tests` at `75fbad57951aff82940e38f4ab2d3c1bd0768ae1`, on this host. In that run of record these pass: `tests.test_falsifiable_card_contract`, `tests.test_artifact_roots`, `tests.test_skill_behaviour`, `tests.test_context_budget_rerecord`, `tests.test_skill_payload_budget`, `tests.test_version_consistency`, `tests.test_lightweight_contract`, `tests.test_runtime_execution_contract`, `tests.test_tests_review_contract`, `tests.test_report_preflight`, `tests.test_finding_guard`, `tests.test_gate_reader_scope_contract`, `tests.test_lifecycle_gate_dispatch`, `tests.test_round_evidence` and `tests.test_concurrent_test_run`. Every command of `CLAUDE.md`'s published quality block exits 0 at that head, and `python3 references/finding_guard.py check --root . --base HEAD` exits 0. |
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
Prowadź docs/impl-guides/operator-findings-20261129-1105-finding-class-impl-guide-20261129-1114-goal.md według references/prototype-delivery-phase-machine.md i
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
