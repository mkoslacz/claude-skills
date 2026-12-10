# Goal — Package B-9b: a dotted absolute Python import in `tools/review_facts.py` `import_cycles` resolves only by its whole dotted path, never by a stem guess, and one verified card closes `OP-01`, B-9's `OP-03` and `IV-01`

**Toolkit version:** 16.12.83
**Generated:** 2026-12-10 16:10:00
**Goal doc:** `docs/impl-guides/operator-findings-20261210-1600-b9b-import-cycles-dotted-names-impl-guide-20261210-1610-goal.md`
**First guide:** `docs/impl-guides/operator-findings-20261210-1600-b9b-import-cycles-dotted-names-impl-guide-20261210-1610.md`
**Parent cycle:** `docs/impl-guides/review-cycle-delivery-20261210-1610.md`
**Severity floor:** low
**Start profile:** default
**Round bound:** 5
**Review Cycle pipeline:** delivery
**Resume artifact:** none
**Source reports:** `docs/audits/operator-findings-20261210-1600-b9b-import-cycles-dotted-names.md`

## Goal

`tools/review_facts.py`'s `import_cycles` stops guessing an edge from the last segment of a dotted absolute Python import that names no tracked file — the Django-shaped third-party app prints no cycle while the first-party `platform.core`/`platform.util` dotted cycle still resolves — with every requirement of B-9's `IMPL-3` kept (bare names by stem, standard-library and ambiguous imports adding no edge, JS/TS/Swift/Dart/Go/Rust edges unchanged), `OUTLIER_CAP` and `SORT_COLUMNS` named, every other packet section byte-identical, the file stdlib-only at or under 12,000 B, the accepted `src/`-layout trade-off recorded as a test, no test deleted and every published gate green, so that one independently `verified` card closes `OP-01`, `OP-03` and `IV-01`. This cycle ends at `cycle_complete: true`.

The root is `docs/audits/operator-findings-20261210-1600-b9b-import-cycles-dotted-names.md`, `OP-01`. The cycle's target findings are `OP-01` and the two carried recurrences of its subject, `docs/audits/operator-findings-20261210-0805-b9-headroom-root-cause-and-cycle-ergonomics.md#OP-03` and `docs/impl-guides/operator-findings-20261210-0805-b9-headroom-root-cause-and-cycle-ergonomics-impl-guide-20261210-0820-verify-report-20261210-1435.md#IV-01`, all three cited by the first guide's one card; `OP-03` and `IV-01` close by that card's verification, and their own readings are re-read by BC-2 and BC-3.

The decisions, all recorded in the source's `## Brief coverage` and `## Gate decisions` (`G-DECISION` cleared):
- `B-01` / `D1-A`: a new one-card cycle whose card's sources are `OP-01`, `OP-03` and `IV-01`; it implements the measured candidate; Luna implements, Opus verifies, and a verified card closes all three. Accepted trade-off: a dotted import in a `src/` layout (`import pkg.mod` with the file under `src/pkg/`) counts as unresolved instead of guessed (`C-01`).
- `B-02` / `D2-B`: release B-9 only after D1 resolves — no release act in this cycle. `B-03` / `D3-B`: no session wrap-up.
- `B-04`: everything stays on `claude/b9-headroom-root-cause-and-cycle-ergonomics-20261210` in `/Users/botmateusz/workspaces/claude/claude-skills-b9`; no merge to `main`, no `./install.sh`, no `version.txt`, `CHANGELOG.md` or `CLAUDE.md` `- Version:` edit, no push; neither `ORCHESTRATION_CODE_CAP_BYTES` (4,324,000 B) nor `TARGET_BYTES` (48,000 B) nor any family ceiling (review 214,000, delivery 266,000, experience 164,000, memory 123,000) is raised; no `skill_payload_budget.py` warning; no test is deleted.
- `docs/audits/operator-decisions-20261210-0815-b9-codex-delegation.md#X-12`: economy and standard implementation under the invocation `claude-code:93bdd680-c7fc-4365-8201-c6f1f958769b` runs on Codex Luna through the `v16.12.83` direct runner; `high` cards, integration, report signing, independent verification and outcome measurement stay with Claude.
- `G-426` (blocker mode) and `G-435` (consumer repositories are read only): no card or test reads, copies or changes a consumer repository.

## Business acceptance criteria

These are goal-level and immutable for the whole loop. They are NOT per-card DoD; impl-verify verifies per-card DoD, and these verify the emergent outcome.

How each "How to verify" cell runs:
- at the closing verification-chain head, from the toolkit repository root;
- through `tools/plumbrule-env` (or with `PYTHONPATH` and `VIRTUAL_ENV` unset and the skills-runtime interpreter, then `/opt/homebrew/bin`, first on `PATH`);
- compared with the values the first guide states.

Terms the cells use:
- **A finding's reading** is the exact `Read how` command of that finding's `## Expected effects` row in its own report; **`OP-01`'s class sweep** is the second command of `OP-01`'s `Read how` cell.
- **IMPL-1's "Label" reading** is the `reading:` command of the Definition-of-Done bullet with that bold label on `IMPL-1` in the first guide.
- **The planning base** is `721a68c94e08c14cb3fa862ac1f4b83dee716b50`; **the baseline run** is the B-9 round-3 final close's `python3 tools/concurrent_test_run.py` at `27501b78aadcf33348c1ace064249031abcabe7d`: 192 modules, 7,124 tests, 0 failed.

BC-8 and BC-9 read the whole-tree run of record at the closing head and start no second one.

| ID | Criterion (observable) | How to verify |
|----|------------------------|---------------|
| BC-1 | A dotted absolute Python import whose dotted path names no tracked file adds no edge — the Django-shaped `shop/` app prints no cycle — while the first-party `platform.core`/`platform.util` dotted cycle still resolves, the file stays at or under 12,000 B, and no dotted name reaches a last-segment stem lookup (`OP-01`, `D1-A`). | `OP-01`'s reading prints `True True True` (base `False True True`) and `OP-01`'s class sweep prints nothing (base `tools/review_facts.py:180`). |
| BC-2 | Every requirement B-9's `IMPL-3` established still holds: a bare import with a function-local back-edge forms its cycle and an acyclic module sits in none; `import os.path` and `import xml.etree` beside tracked `path.py`/`etree.py`, and `import json` beside a tracked `json.py`, add no edge; grouped Go imports and Rust `mod` cycles are unchanged (`OP-03`). | `OP-03`'s reading prints `True True True`; IMPL-1's "Counterexample families" reading prints `True True True True True True True` (base `True True False True True True False`); its "Existing facts tests" reading prints `OK`. |
| BC-3 | The review limit and sort columns stay named constants, with no integer slice bound inside a function of `tools/review_facts.py` (`IV-01`). | `IV-01`'s reading prints nothing; IMPL-1's "Named constants" reading prints `50 ('param_count', 'bool_flags') False`. |
| BC-4 | The accepted `src/`-layout trade-off is recorded and tested: a dotted import under `src/` adds no edge instead of a guessed one, and the third-party fixture is a test (`D1-A`, `C-01`). | IMPL-1's "New tests" reading prints `OK` (base `FAILED (errors=2)`), and the seventh key of its "Counterexample families" reading is `True`. |
| BC-5 | Every other packet section is byte-identical to the planning base over the same tree, and the tool stays stdlib-only (`OP-01`, B-9 `IMPL-3`). | IMPL-1's "Other packet sections unchanged" reading prints `True [] True`; its "Stdlib-only, inside its budget" reading prints `[] True`. |
| BC-6 | One verified card closes all three refs: none of `OP-01`, `OP-03` and `IV-01` is still open after the closing verification (`D1-A`). | `python3 -c "import subprocess as S,sys;o=S.run([sys.executable,'references/finding_guard.py','open','--root','.'],capture_output=True,text=True,check=True).stdout;print([r for r in ('docs/audits/operator-findings-20261210-1600-b9b-import-cycles-dotted-names.md#OP-01','docs/audits/operator-findings-20261210-0805-b9-headroom-root-cause-and-cycle-ergonomics.md#OP-03','docs/impl-guides/operator-findings-20261210-0805-b9-headroom-root-cause-and-cycle-ergonomics-impl-guide-20261210-0820-verify-report-20261210-1435.md#IV-01') if '`'+r+'`' in o])"` prints `[]`. |
| BC-7 | The release and scope boundaries hold: no release act, no raised cap or ceiling, nothing merged (`B-02`, `B-04`). | `git diff --name-only 721a68c94e08c14cb3fa862ac1f4b83dee716b50 HEAD -- version.txt CHANGELOG.md` prints nothing; `git diff 721a68c94e08c14cb3fa862ac1f4b83dee716b50 HEAD -- CLAUDE.md` changes no `- Version:` line; `python3 -c "import sys;sys.path.insert(0,'.');from tools import skill_payload_budget as b;print(b.ORCHESTRATION_CODE_CAP_BYTES,b.TARGET_BYTES)"` prints `4324000 48000`; `python3 -c "import json;d=json.load(open('tests/fixtures/skill-behaviour/context-budget.json'));print(sorted((k,v['ceiling_bytes']) for k,v in d['families'].items()))"` prints `[('delivery', 266000), ('experience', 164000), ('memory', 123000), ('review', 214000)]`; `git merge-base --is-ancestor HEAD main` exits non-zero. |
| BC-8 | Every published gate stays green at the closing head, and every skill and the round's code stay inside their budgets (`B-04`). | `CLAUDE.md`'s published quality block exits 0 in the round's run of record: the whole-tree tests, the five coverage floors, `python3 references/finding_guard.py check --root . --base HEAD`, `python3 tools/skill_payload_budget.py` (exit 0, no `headroom:` line), `python3 -m ruff format --check .`, `python3 -m ruff check .`, `python3 -m mypy` and `shellcheck`; IMPL-1's "Skill payload" reading prints `0 0`. |
| BC-9 | Integrity: no test is deleted or weakened and the test count does not drop (`B-04`, Guardrails). | In the run of record every module of the baseline run's 192 is present and the test count is at least 7,124 plus the tests the implementation reports list as added; IMPL-1's "No test deleted" reading prints `43 0` and its "Lane census unchanged" reading `[]`; the implementation reports list no deleted test. |
| BC-10 | This cycle reaches its own terminator: its closing `resume` reports the cycle complete. | `python3 tools/round_close.py resume --root . --guide <current guide> --verification <closing chain head> --ledger <absolute live ledger path> --outcome <closing outcome>`, with its `--outcome-accounting` when an EFF was emitted, prints `"cycle_complete": true` at the closing head. |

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
- Convergence: the first guide records `ratified at attempted=3` for this subject; an unclosed attempt here takes the count to 4 and fires the convergence gate again before any re-plan carries it.

## Iteration ledger (accumulated durably; emitted exactly once at a terminator)
`Iter` is an `O(n)` observation, not a `delivery_round`.
| Iter | Delivery round | Phase | Exact snapshot | BC met | Global gates | State |
|---|---|---|---|---|---|---|

## Goal condition

```text
Prowadź docs/impl-guides/operator-findings-20261210-1600-b9b-import-cycles-dotted-names-impl-guide-20261210-1610-goal.md według references/prototype-delivery-phase-machine.md i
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
Zapisz pass/fail BC-1..BC-10; nie osłabiaj testów.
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
