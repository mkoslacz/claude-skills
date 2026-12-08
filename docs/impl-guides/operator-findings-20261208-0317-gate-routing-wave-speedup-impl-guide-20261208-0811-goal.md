# Goal — gate routing and wave speedup: the staged-artifact readers run in one process, a staged replan after an effect replan is admitted from committed closing outcomes, fast-tier Codex auxiliary classes resolve `high`, and one sequential agent may state its uplift (OP-01..OP-04)

**Toolkit version:** 16.12.76
**Generated:** 2026-12-08 08:11:46
**Goal doc:** `docs/impl-guides/operator-findings-20261208-0317-gate-routing-wave-speedup-impl-guide-20261208-0811-goal.md`
**First guide:** `docs/impl-guides/operator-findings-20261208-0317-gate-routing-wave-speedup-impl-guide-20261208-0811.md`
**Parent cycle:** `docs/impl-guides/review-cycle-delivery-20261208-0811.md`
**Severity floor:** low
**Start profile:** default
**Round bound:** 5
**Review Cycle pipeline:** delivery
**Resume artifact:** none
**Source reports:** `docs/audits/operator-findings-20261208-0317-gate-routing-wave-speedup.md`

## Goal

The staged-artifact gate runs its reader gates in at most one Python process with every gate contract unchanged; a staged target-IV replan after an effect replan is admitted from the cycle's committed closing outcomes and retained accounting while absent or tampered accounting stays refused; fast-tier Codex auxiliary classes resolve Luna at `high` while `standard` writers keep `max`, the protected default floor stays `gpt-6.2-sol` at `ultra` and Claude Code routing is untouched; and a plan may keep one sequential agent with a stated uplift under narrowed Step 4 relations — all inside the unchanged 48,000 B skill target and 4,324,000 B orchestration-code cap, with every published gate green. This cycle ends at `cycle_complete: true`.

The root is `docs/audits/operator-findings-20261208-0317-gate-routing-wave-speedup.md`, `OP-01` to `OP-04`.

The decisions, all recorded in the source's `## Brief coverage` and `## Gate decisions` (`G-DECISION` cleared):
- `B-01`..`B-04`: each finding's requested outcome and acceptance; `E-01` records the routing decisions (Codex `gpt-6-luna` at `high` for auxiliary classes and `max` for `standard` writers, `gpt-6.2-sol` `ultra` as the default judgment floor, Claude unchanged).
- `B-05`: everything stays on `claude/gate-routing-wave-speedup-20261208`; no merge to `main`, no `./install.sh`, no `version.txt`, `CHANGELOG.md` or `CLAUDE.md` `- Version:` edit, no push; measurement repair (P2), `tools/claude_models.py` and the Claude columns of `references/runtime-execution.md` stay untouched; neither `ORCHESTRATION_CODE_CAP_BYTES` (4,324,000 B) nor `TARGET_BYTES` (48,000 B) is raised.
- `G-426` (blocker mode) and `G-435` (consumer repositories are read only): no card or test reads, copies or changes `/Users/botmateusz/workspaces/claude/shortcuts_cheatsheet`.

## Business acceptance criteria

These are goal-level and immutable for the whole loop. They are NOT per-card DoD; impl-verify verifies per-card DoD, and these verify the emergent outcome.

How each "How to verify" cell runs:
- at the closing verification-chain head, from the toolkit repository root;
- under the skills-runtime venv interpreter first on `PATH`, with `PYTHONPATH` and `VIRTUAL_ENV` unset;
- compared with the values the first guide states.

Terms the cells use:
- **OP-nn's reading** is the exact `Read how` command of that finding's `## Expected effects` row.
- **IMPL-n's reading** is the named `reading:` command of that card's Definition of Done in the first guide.
- **The planning base** is `7fd025d24e2e5a53f201266983b92ae8119af12b`; **the baseline run** is the debloat round-3 final close's 183 module records at `f7e0b4a21fbc2b95cc8f46a91f8f03711a10ef5b`: 6,828 tests, 0 failed.

BC-7 and BC-8 read the whole-tree run of record at the closing head and start no second one.

| ID | Criterion (observable) | How to verify |
|----|------------------------|---------------|
| BC-1 | The staged-artifact gate runs its consecutive reader gates in at most one Python process, in fail-stop gate order, with `GATE_COMMANDS`, the executed transcript, the observer line and the receipt unchanged and an injected runner still called once per gate (`OP-01`, B-01). | `OP-01`'s reading prints `True 8 1` or `True 8 0` (base `True 8 7`). IMPL-1's "Contract code unchanged" reading prints `6 True`; its "Batch, fail-stop and runner tests" and "An injected runner still sees one call per gate" readings each print `OK`. |
| BC-2 | A staged target-IV replan over an effect replan's verification is admitted from the cycle's committed closing outcomes and their one retained accounting, and absent or tampered accounting is still refused by name (`OP-02`, B-02). | `OP-02`'s reading prints `0 []` (base: one error). IMPL-2's "Absent accounting still refused, by name" and "Tampered accounting still refused" readings each print `1 False True` (base `1 True False`); its "The new tests" reading prints `OK`. |
| BC-3 | Fast-tier Codex `economy` resolves Luna at `high` on `native` and `cli`, `standard` keeps Luna at `max`, the cardless `coordination` and `research and drafting` rungs resolve `high`, default `standard` judgment stays `gpt-6.2-sol` at `ultra`, and an explicit `gpt-6.2-astra` at `ultra` is still admitted (`OP-03`, B-03). | `OP-03`'s reading prints `('gpt-6-luna', 'high') ('gpt-6-luna', 'max') ('gpt-6-luna', 'high') ('gpt-6-luna', 'max') ('gpt-6.2-sol', 'ultra') ('gpt-6.2-astra', 'ultra')`. IMPL-3's "Cardless auxiliary rungs" reading prints `('gpt-6-luna', 'high') ('gpt-6-luna', 'high') ('gpt-6-luna', 'high') ('gpt-6-luna', 'max')` (base: four `max` pairs). |
| BC-4 | Claude Code routing is unchanged: no Claude advisory or judgment cell, no `Claude:` clause of the retry ladder, and no byte of `tools/claude_models.py` or its tests (`OP-03`, B-05, E-07). | IMPL-3's "Claude routing unchanged" reading prints `5 True []`; `python3 -m unittest tests.test_claude_models` exits 0. |
| BC-5 | A guide may keep one sequential agent whose stated tier is the maximum over its cards with a `(resolved from …)` uplift, while a demotion, a bare range, an unexplained mismatch and an agent above that maximum stay refused; Step 4 defaults a linear dependent chain to one sequential agent and narrows Relations 1 and 4 to a concurrent sibling; `impl-guide/SKILL.md` stays at or under 48,000 B (`OP-04`, B-04). | `OP-04`'s reading prints `0 True` and a byte size of at most `48000` (base `1 True 47891`). IMPL-4's "Every other bundle shape still refused" reading prints `True True True True True`; its "The two Step 4 rules pinned" reading prints `OK`. |
| BC-6 | The release and scope boundaries hold: no release act, no raised ceiling, measurement repair untouched, nothing merged (B-05). | `git diff --name-only 7fd025d24e2e5a53f201266983b92ae8119af12b HEAD -- version.txt CHANGELOG.md tools/claude_models.py references/measurement-corrections.md` prints nothing; `python3 -c "import subprocess as S;print(sum(1 for l in S.run(['git','diff','7fd025d24e2e5a53f201266983b92ae8119af12b','HEAD','--','CLAUDE.md'],capture_output=True,text=True).stdout.splitlines() if l[:1] in '+-' and l[1:].startswith('- Version:')))"` prints `0`; `python3 -c "import sys;sys.path.insert(0,'.');from tools import skill_payload_budget as b;print(b.ORCHESTRATION_CODE_CAP_BYTES,b.TARGET_BYTES)"` prints `4324000 48000`; IMPL-2's "Measurement repair untouched" reading prints `6 True []`; `git merge-base --is-ancestor HEAD main` exits non-zero. |
| BC-7 | Every published gate stays green at the closing head (B-05, E-10). | `CLAUDE.md`'s published quality block exits 0 in the round's run of record: the whole-tree tests, the five coverage floors, `python3 references/finding_guard.py check --root . --base HEAD`, `python3 tools/skill_payload_budget.py` (orchestration code at most 4,324,000 B, every skill at most its target), `python3 -m ruff format --check .`, `python3 -m ruff check .`, `python3 -m mypy` and `shellcheck`; `python3 tools/context_budget_rerecord.py check` exits 0. |
| BC-8 | Integrity: no test is deleted or weakened and the test count does not drop (Guardrails). | In the run of record every module of the baseline run's 183 is present and the test count is at least 6,828 plus the tests the implementation reports list as added; the implementation reports list no deleted test, and each moved expectation names the new pair it asserts. |
| BC-9 | This cycle reaches its own terminator: its closing `resume` reports the cycle complete. | `python3 tools/round_close.py resume --root . --guide <current guide> --verification <closing chain head> --ledger <absolute live ledger path> --outcome <closing outcome>`, with its `--outcome-accounting` when an EFF was emitted, prints `"cycle_complete": true` at the closing head. |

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
Prowadź docs/impl-guides/operator-findings-20261208-0317-gate-routing-wave-speedup-impl-guide-20261208-0811-goal.md według references/prototype-delivery-phase-machine.md i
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
Zapisz pass/fail BC-1..BC-9; nie osłabiaj testów.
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
