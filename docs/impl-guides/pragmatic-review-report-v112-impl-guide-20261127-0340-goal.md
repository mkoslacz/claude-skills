# Goal — 16.12.29: the Codex guardian starts with Codex hooks disabled (v112 CR-02), and a delegated Codex writer's checks run on the interpreter prepare recorded (v113 CR-01)

**Toolkit version:** 16.12.28
**Generated:** 2026-11-27 04:40:00
**Goal doc:** `docs/impl-guides/pragmatic-review-report-v112-impl-guide-20261127-0340-goal.md`
**First guide:** `docs/impl-guides/pragmatic-review-report-v112-impl-guide-20261127-0340.md`
**Parent cycle:** `docs/impl-guides/review-cycle-delivery-20261127-0340.md`
**Severity floor:** medium
**Start profile:** default
**Round bound:** 5
**Review Cycle pipeline:** delivery
**Resume artifact:** none
**Source reports:** `docs/audits/pragmatic-review-report-v112.md`, `docs/audits/pragmatic-review-report-v113.md`

## Goal

16.12.29 ships with these properties, and this cycle itself ends at `cycle_complete: true`:
- **The guardian starts with hooks disabled.** The Codex guardian's spawn starts Codex with `--disable hooks` before its prompt, and the contract's §4 `spawn` row names the same two tokens. So no user-level Codex hook gates the guardian's detached pane behind a hook-review dialog, and the memory hook, whose payload the guardian's standing authorization excludes, does not run in it. The running guardian packages' readings of the contract keep their values. A live guardian spawned from a tree that carries the change shows it in its own process argv.
- **The writer's checks find the toolkit's interpreter.** A delegated Codex writer's check runner starts on the interpreter `prepare` recorded, and every check it starts finds that interpreter's directory first on `PATH`. So a bare `python3`, `ruff`, `mypy` or `coverage` under Codex's `/bin/zsh -lc` is the toolkit's own. No retained spec and no Codex configuration changes.

The roots, in order, are:
- `docs/audits/pragmatic-review-report-v112.md`: `CR-02`. `CR-01` was closed `landed` by `G-322`, and this root's closing outcome re-reads that row;
- `docs/audits/pragmatic-review-report-v113.md`: `CR-01`.

The decisions:
- `docs/audits/operator-decisions-20261127-0105-v112-hook-trust.md#G-323` is proposed, with Mateusz's answer pending. It makes `CR-02` a card, keeps `IV-01`'s cycle-launch half Mateusz's attended trust act, and admits no automatic trust.
- `docs/audits/operator-decisions-20261127-0225-v113-writer-interpreter.md#G-324` is proposed, with Mateusz's answer pending. It makes `CR-01` a card at the next 16.12.29 package boundary.
- `G-162` and `G-175` carry the release authority, and the coordinator's brief names this package's release 16.12.29.
- The delivery is delegated under `docs/audits/operator-decisions-20261109-2150-x10-executor-act-16128.md#X-10`.
- The first guide's IMPL-1 carries an operator decision on when its commit may land: its argv change makes the running unattended-start package's `OP-02g` `launcher` key read `False`.

## Business acceptance criteria

These are goal-level and immutable for the whole loop. They are NOT per-card DoD; impl-verify verifies per-card DoD, and these verify the emergent outcome.

Every "How to verify" cell runs at the closing verification-chain head unless it names a live run. It runs from the toolkit repository root, under the skills-runtime venv interpreter first on `PATH` with `PYTHONPATH` and `VIRTUAL_ENV` unset, with `TMUX` and `TMUX_PANE` dropped, and its result is compared with the values the first guide states:
- the source's readings are the exact `Read how` commands of its `## Expected effects` rows;
- the leads are the first guide's, run verbatim;
- "this cycle's commits" are the commits its implementation reports list.

BC-5 reads the whole-tree run of record at that head and starts no second one. BC-2 and BC-4 read live runs, which their owners record.

| ID | Criterion (observable) | How to verify |
|----|------------------------|---------------|
| BC-1 | The Codex guardian's spawn argv carries `--disable hooks` before its prompt, the contract's §4 `spawn` row names the same two tokens, and the running guardian packages' readings of the contract keep their values (v112 `CR-02`, `G-323`). | v112 `CR-02`'s Read how prints `hooks`, where the planning base `f9ac65769df9361a15b645528ed287017ae895ec` prints `absent`. The first guide's IMPL-1 lead prints `[1] 1` (planning base `[0] 0`), and its negative control `[] 0`. `python3 -m unittest tests.test_guardian_host` prints `OK` (`Ran 8 tests`). The IMPL-2 contract lead of `docs/impl-guides/operator-findings-20261126-1719-guardian-unattended-impl-guide-20261126-1835.md`, run verbatim, prints `18 [] []`, and the IMPL-4 lead of `docs/impl-guides/operator-findings-20261126-0005-guardian-mode-impl-guide-20261126-0049.md` prints `1205 True []`. `python3 tools/context_budget_rerecord.py check --root .` prints `context budget: check OK; 0 files changed`. |
| BC-2 | A live Codex guardian spawned from a toolkit tree that carries IMPL-1 starts Codex with hooks disabled, and its pane shows no hook-review dialog (v112 `CR-02`, production effect). | Manual observation by the integration owner of the first live Codex guardian spawn whose `{root}` tree carries IMPL-1's commit. Under the first guide's answer (B), that is the unattended-start package's next live acceptance, step (b) of its Codex half. The owner records `ps -ww -o args= -p <pane pid>` of `plumbrule-guardian-codex`, the pane pid recorded at its spawn, which must carry `--disable hooks`. The owner also records each `tmux capture-pane -p -t '=plumbrule-guardian-codex:'` that run makes, and none may show `Hooks need review`. The closing owner reads that run's records. After Mateusz's hook trust every capture reads the same with or without IMPL-1, so the argv is the discriminating half. If no such spawn has run by this cycle's closing outcome, BC-2 waits for one. |
| BC-3 | A runner-started check's bare `python3` is the runner's own interpreter, even under a login shell that puts another `python3` first, and the generated brief starts the runner on prepare's interpreter (v113 `CR-01`, `G-324`). | v113 `CR-01`'s Read how prints `OK` (`Ran 2 tests`), where the planning base prints `FAILED (errors=1)`. The first guide's IMPL-2 lead prints `0 writer-check ran` (planning base `1 writer-check failed`), and its negative control `0 writer-check ran`. `python3 -m unittest tests.test_writer_checks` prints `OK` (`Ran 28 tests`). |
| BC-4 | The first delegated Codex writer prepared from the toolkit after IMPL-2's commit is handed a runner command on its launch spec's recorded interpreter, and none of its non-zero commands fails on a missing module (v113 `CR-01`, production effect). | With `R` set to the absolute path of that run's retained directory, and `A` to its agent letter when it is not `A`, run `python3 -c "import json,os,shlex;from pathlib import Path as P;r=P(os.environ['R']);a=os.environ.get('A','A');s=json.loads((r/('codex-'+a+'.launch.json')).read_text());b=(r/('codex-'+a+'.brief.txt')).read_text();w=b.split('Run each targeted check as',1)[1].split(chr(96))[1];e=[json.loads(l) for l in (r/('codex-'+a+'.events.jsonl')).read_text().splitlines() if l.startswith('{')];c=[i['item'] for i in e if i.get('type')=='item.completed' and (i.get('item') or {}).get('type')=='command_execution'];n=[x for x in c if x.get('exit_code')];print(shlex.split(w)[0]==s['interpreter'],len(c),len(n),sum('No module named' in (x.get('aggregated_output') or '') for x in n))"`. It must print `True` first and `0` last. proxy: the first backticked span after `Run each targeted check as` in the brief, and `No module named` as a substring of each non-zero command's output; negative control: the retained `records.noindex/c30-cl-w1` → `False 49 11 11`. The same reading prints `False 148 20 8` over `c30-gu-w1`, and `False 69 0 0` over `c30-cl-r2-w1`, whose writer was handed the absolute interpreter in its approved criteria. Over the first guide's stand-in, `hookint/plan/fixtures/bc4-positive`, it prints `True 69 0 0`. If no such run exists by this cycle's closing outcome, BC-4 waits for one. |
| BC-5 | The batch lands without regressions: no test is deleted or weakened, and the release gate stays green (integrity). | The whole-tree count at the closing head is not below the guide baseline's 6,103: `Ran 6103 tests` at `71b8102630deb713bf75ff3226e66c5036b8a7bd`, on this host. In that run of record these pass: `tests.test_guardian_host`, `tests.test_guardian_register`, `tests.test_install_contract`, `tests.test_writer_checks`, `tests.test_wave_driver`, `tests.test_codex_wave`, `tests.test_codex_native_flow`, `tests.test_delegated_pipeline_integrity`, `tests.test_workflow_codex`, `tests.test_inner_redispatch`, `tests.test_round_evidence`, `tests.test_skill_behaviour`, `tests.test_lightweight_contract`, `tests.test_runtime_execution_contract`, `tests.test_context_budget_rerecord`, `tests.test_version_consistency` and `tests.test_finding_guard`. Every command of `CLAUDE.md`'s published quality block exits 0 at that head, and `python3 references/finding_guard.py check --root . --base HEAD` exits 0. |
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
7. This cycle's pipeline is `delivery`: no closing re-audit is owed, and drained outcomes with green BC and gates reach the terminator. The first guide's IMPL-1 waits for its operator decision, and BC-2 and BC-4 read live runs after the cards' commits, so the closing outcome and Business-verify follow them.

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
Prowadź docs/impl-guides/pragmatic-review-report-v112-impl-guide-20261127-0340-goal.md według references/prototype-delivery-phase-machine.md i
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
