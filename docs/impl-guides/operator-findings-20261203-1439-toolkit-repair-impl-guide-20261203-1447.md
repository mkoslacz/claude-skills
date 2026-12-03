# Implementation guide — the toolkit-repair route: one attempt-identity owner first, then the `toolkit-repair` skill, chain refusals that name their lawful next step under one census, the `Prior fix:` clause, two steering sentences, the consumer-replay and terminal-cell rule, and the route's first intake (OP-01..OP-07)

**Toolkit version:** 16.12.67
**Source:** `docs/audits/operator-findings-20261203-1439-toolkit-repair.md`
**Generated:** 2026-12-03 14:47 CET
**Severity filter:** low
**Start profile:** default
**Goal doc:** `docs/impl-guides/operator-findings-20261203-1439-toolkit-repair-impl-guide-20261203-1447-goal.md`
**First guide:** `docs/impl-guides/operator-findings-20261203-1439-toolkit-repair-impl-guide-20261203-1447.md`
**Parent cycle:** `docs/impl-guides/review-cycle-direct-change-20261203-1447.md`
**Acceptance sweep:** none

## Subject history and triage

This guide plans the seven findings of one root, `docs/audits/operator-findings-20261203-1439-toolkit-repair.md`, as 20 cards in six guide execution waves. `OP-01` and `OP-03` are `critical`; `OP-02`, `OP-04`, `OP-05`, `OP-06` and `OP-07` are `medium`. The severity filter is `low`, so every finding becomes cards:
- **`OP-01`, first in the queue (`G-435-Q3`).** IMPL-1 builds the owner. IMPL-2 to IMPL-5 route the census sites of four file groups through it. IMPL-6 adds the census, and IMPL-7 the attempt shape's chain cell. Waves 1 to 3 hold only these seven cards.
- **`OP-02`.** IMPL-8 adds the skill, its contract test, its fixtures and the three pointers.
- **`OP-03`.** IMPL-11 adds the `Next:` tail and the census. IMPL-14 to IMPL-17 sweep the six tool files, consumer hits first. IMPL-20 adds the refusal-route chain cell.
- **`OP-04`.** IMPL-9 adds the clause to the skill, the template and the reference, and IMPL-12 the reader.
- **`OP-05`.** IMPL-18 adds the two sentences. IMPL-20's cell runs the shape they steer.
- **`OP-06`.** IMPL-10 adds steps 2, 6 and 8 of the skill, and IMPL-13 the census rule.
- **`OP-07`.** IMPL-19 runs the skill's first intake.

A finding closes only when every card citing it verifies.

`python3 references/finding_guard.py open --root .` at the planning base prints `open findings: 67 / 1960` (`plan/runs/open-base.txt`). The other 60 open refs' finding rows were matched against this root's subject words: attempt identity, cycle identity, budget cycle, `Next:`, lawful, admission parity, mirrored, `Prior fix`, `repair-preflight`, `NO_CHAIN_SHAPE`, `CHAIN_MATRIX`, replay, `toolkit-repair`, and the OP-07 symbols (`plan/lineage_open.py`, `plan/runs/lineage-open.txt`). Four rows matched one word each, and none is this subject:
- `OP-02` of `docs/audits/operator-findings-20261005-2313-recovery-partial-source-eligibility.md` (replay through resume fixtures);
- `OP-01` of `docs/audits/operator-findings-20261008-1208-eff-branch-terminal-stop.md` (a terminal stop's replay);
- `EFF-05` of `docs/audits/outcome-review-operator-findings-20261019-0412-delegation-readiness-and-cost-20261021-0338.md` (two reading defects);
- `IV-23` of the v11 code-review verification of 2026-08-05 (a coverage ratchet "mirrored" in four files).

So no card carries an extra recurrence `**Source:**`.

The subjects' lineage, walked before any card was written (one line per prior cycle that named the subject; `plan/runs/closed-base.txt`, `plan/runs/cards-base.txt`):

| Subject | Prior cycle | What it changed | What came after it about the subject | Card and recorded outcome |
|---|---|---|---|---|
| attempt identity (`OP-01`) | `docs/audits/operator-findings-20260808-2137-delivery-round-attempt-semantics.md` (2026-08-08) | the delivery-round attempt semantics of the phase contract | the class's consumer instances, from v65 | IMPL-01 and IMPL-03 of its guide `verified`; IMPL-02 `partial`, its `OP-02` `verified` by the 2026-08-08 23:10 carry-forward guide: converged |
| attempt identity | `docs/audits/pragmatic-review-report-v65.md` | one attempt-matching point | v78 | IMPL-1 to IMPL-3 of `docs/impl-guides/pragmatic-review-report-v65-impl-guide-20261105-1015.md` `verified`: converged |
| attempt identity | `docs/audits/pragmatic-review-report-v78.md` | one attempt-matching point | v107 | IMPL-1 to IMPL-4 of `docs/impl-guides/pragmatic-review-report-v78-impl-guide-20261111-2010.md` `verified`: converged |
| attempt identity | `docs/audits/pragmatic-review-report-v107.md` | a hotfix commit | v155 | not attempted: a direct commit closed `landed` (`docs/audits/operator-decisions-20261126-1840-v107-hotfix-landed.md`) |
| attempt identity | `docs/audits/pragmatic-review-report-v155.md` | the repair-round label | v162 | not attempted: `landed` (`docs/audits/operator-decisions-20261130-2135-v155-landed.md`) |
| attempt identity | `docs/audits/pragmatic-review-report-v162.md` | the repair-round admission points | v163 | not attempted: `landed` (`docs/audits/operator-decisions-20261202-1153-v162-landed.md`) |
| attempt identity | `docs/audits/pragmatic-review-report-v163.md` | the attempt-context comparison by content | this root (E-04, E-10) | not attempted: `landed` (`docs/audits/operator-decisions-20261202-1329-v163-landed.md`) |
| refusal route and parity (`OP-03`) | `docs/audits/pragmatic-review-report-v61.md` | plan-admission against prepare and declare | v75 | IMPL-1 to IMPL-17 of `docs/impl-guides/pragmatic-review-report-v53-impl-guide-20261104-1215.md`, which closed it, `verified`: converged |
| refusal route and parity | `docs/audits/pragmatic-review-report-v75.md` | draft preflight against observe | v81 | IMPL-1 to IMPL-5 of `docs/impl-guides/pragmatic-review-report-v75-impl-guide-20261111-0838.md` `verified`: converged |
| refusal route and parity | `docs/audits/pragmatic-review-report-v81.md` | plan-admission against prepare | v102 | not attempted: `landed` (`docs/audits/operator-decisions-20261113-1754-v81-landed.md`) |
| refusal route and parity | `docs/audits/pragmatic-review-report-v102.md` | a consumer delivery failure | v123 | IMPL-1 and IMPL-2 of `docs/impl-guides/pragmatic-review-report-v102-impl-guide-20261121-1200.md` `verified`: converged |
| refusal route and parity | `docs/audits/pragmatic-review-report-v123.md` | the snapshot-less newest-row check | v138 | not attempted: `landed` (`docs/audits/operator-decisions-20261128-1522-v123-cr01-landed.md`) |
| refusal route and parity | `docs/audits/pragmatic-review-report-v138.md` | evidence-only overlapping batches | v142 | not attempted: `landed` (`docs/audits/operator-decisions-20261129-0918-v138-landed.md`) |
| refusal route and parity | `docs/audits/pragmatic-review-report-v142.md` | alias folding at ledger-init and package-preflight | v144 | not attempted: `landed` (`docs/audits/operator-decisions-20261129-1107-v142-landed.md`) |
| refusal route and parity | `docs/audits/pragmatic-review-report-v144.md` | the `**Source:**` readers | v153 | not attempted: `landed` (`docs/audits/operator-decisions-20261129-1907-v144-landed.md`) |
| refusal route and parity | `docs/audits/pragmatic-review-report-v153.md` | replan admission | v154 | not attempted: `landed` (`docs/audits/operator-decisions-20261130-1604-v153-landed.md`) |
| refusal route and parity | `docs/audits/pragmatic-review-report-v154.md` | the admission-parity census (16.12.56) | v159 | not attempted: `landed` (`docs/audits/operator-decisions-20261130-2243-v154-landed.md`) |
| refusal route and parity | `docs/audits/pragmatic-review-report-v159.md` | `Source reports` admission and correction | v162 | not attempted: `landed` (`docs/audits/operator-decisions-20261201-1749-v159-landed.md`) |
| refusal route and parity | `docs/audits/pragmatic-review-report-v162.md` | the repair-round points' parity | this root (E-04, E-09, E-18) | not attempted: `landed` (`docs/audits/operator-decisions-20261202-1153-v162-landed.md`) |
| prior-fix relation (`OP-04`) | `docs/audits/pragmatic-review-report-v110.md` | its fix (later found to cause v134) | v134 | not attempted: `landed` (`docs/audits/operator-decisions-20261126-2043-v110-landed.md`) |
| prior-fix relation | `docs/audits/pragmatic-review-report-v134.md` | its fix, whose own history read missed v110 | this root (E-04) | not attempted: `landed` (`docs/audits/operator-decisions-20261129-0258-v134-landed.md`) |
| counted-identity steering (`OP-05`) | `docs/audits/pragmatic-review-report-v163.md` | a byte-identical second context made harmless (16.12.63) | the 2026-12-02 intake (E-16) | not attempted: `landed` |
| replay and terminal cell (`OP-06`) | `docs/audits/pragmatic-review-report-v83.md` | its fix, which left its reporter blocked | v153 | IMPL-1 of `docs/impl-guides/pragmatic-review-report-v83-impl-guide-20261113-2219.md` and of `…-20261114-0732.md` `verified`: converged |
| replay and terminal cell | `docs/audits/operator-findings-20261129-2129-consumer-chain-e2e.md` | the chain matrix and its census | the ten `NO_CHAIN_SHAPE` entries | its `OP-01` to `OP-03` `verified` by its guide's two verification reports: converged |
| replay and terminal cell | `docs/audits/pragmatic-review-report-v151.md` to `…-v163.md` | each a fix exempted in `NO_CHAIN_SHAPE` | G-435-Q1 | not attempted: each closed `landed` |
| delivery defects as prose (`OP-07`) | `docs/audits/operator-findings-20261009-1122-toolkit-defect-repair.md` | 38 findings, `verified`; its open items stayed prose | IMPL-8's symptom again (G-374), and IMPL-8 and IMPL-11 in this session | not attempted for the open items: no card carried them |
| delivery defects as prose | `docs/audits/pragmatic-review-report-v7.md` | `CR-04` added the readings refresh | v137 | not attempted: `landed` (`docs/audits/operator-decisions-20261023-1405-landed-rows-and-op-09-reading.md`) |
| delivery defects as prose | `docs/audits/pragmatic-review-report-v45.md` | `CR-02` reworded the model refusal | this root (E-23) | the cards of `docs/impl-guides/operator-findings-20261103-1143-unadmitted-writer-recovery-impl-guide-20261103-1155.md` that closed it `verified`: converged |
| delivery defects as prose | `docs/audits/pragmatic-review-report-v125.md` | the 2026-11-28 landing gate (G-374) | this session's recurrence (E-19) | not attempted: `landed` (`docs/audits/operator-decisions-20261128-1947-v125-cr01-cr03-landed.md`) |
| delivery defects as prose | `docs/audits/pragmatic-review-report-v137.md` | `CR-01` kept the readings refresh | this root (E-23) | not attempted: `landed` (`docs/audits/operator-decisions-20261129-0654-v137-landed.md`) |
| route owner (`OP-02`) | G-162 (2026-11-04), G-426 (2026-12-01), G-435-Q4 (2026-12-02) | decisions only | this root (B-01) | not attempted: no card |

**Convergence gate.** Every prior cycle above either closed the findings it named or carded nothing, so each subject's attempted count is 0, and the gate does not fire. **Paperwork gate.** Every listed cycle changed a tool, a test or a skill, so none is a paperwork cycle, and the gate does not fire.

This guide proposes nothing `rejected`, `discharged` or `landed` and writes no decision row. **No card needs a decision** (`## Open at planning`).

## Planning base and evidence

- **Base.** The planning base is `0edd972e5c7f35846134ccc9488b48c1b11164a1` on `claude/delivery-overhead-cuts-20261013`, where `version.txt` reads `16.12.67`. It is `b5cefbd5` (the 16.12.67 release) plus the source report and its register, `docs/audits/operator-decisions-20261203-1440-toolkit-repair-skill.md`. No tool, test, reference or skill differs from `b5cefbd5`.
- **Trees.** Each tree is a `git clone --shared` of the worktree under `/Users/botmateusz/workspaces/claude/claude-skills/.plumbrule/tmp.noindex/evidence/c30-next-20261116/trplan/`, detached at the planning base:
  - `pclone`: the staged gate and plan admission ran there, over this guide and its Goal doc staged. It is left in place.
  - `pbase`: every base reading, the open and closed sets, the card table and the context packet.
- **Planner folder.** `plan/` is the planner's folder, `…/trplan/plan/`.
- **Interpreter and environment.** Every command ran from the tree's root under the skills-runtime venv interpreter `/Users/botmateusz/.claude/skills-runtime/bin/python3` (Python 3.14.10), first on `PATH`. `PYTHONPATH` and `VIRTUAL_ENV` were unset (`scripts/env.sh`), `PYTHONDONTWRITEBYTECODE=1` was set, and `PLUMBRULE_HOST_GATE_LOCK` pointed at `…/trplan/private-host-gate.lock`.
- **Source cells.** `plan/cells.py` extracts each finding's `Read how` command from the committed source into `plan/op-0N-read-how.cmd`, each run through `/bin/sh -c`. It also copies each `Read how` and `Value at emission` cell into this guide byte for byte. The SHA-256 of each command file:
  - OP-01: `012c06198298e4d4aaf88100713a1dfc4b63c8808b94a593150eac5d471cd063`
  - OP-02: `cccb42b92d2e2109bc8797fe8a9ac4832fddbfb301d40c6028236b1c348f3d9e`
  - OP-03: `4dc94e3ca784e5314c34ac0eec0c812a3ab29e9490fe02bf1b598a4dc1707e8b`
  - OP-04: `39417bd8ded7428560ffabc1bd8d0033b24e64c701622c8395f3db912c082202`
  - OP-05: `d5a0b9ad66f1ae4556c12b6ee4d26021ed4d7b8a0e9dab858a06d887b73412fe`
  - OP-06: `3293ba1eb9037cbee11a6e1d61af24f5f2c8f00494ca8d283637c461c7fecdd1`
  - OP-07: `c2db7ea8223ee058a4b65c3819b7ae85693673bbe8f7dcb10ea9771ae3c8197c`

### What the base reads

1. **The seven source readings** each exit 0 at the planning base and print their emission population, line for line and in order (`plan/runs/base-op0N.out`): OP-01 57 lines, OP-02 7, OP-03 7, OP-04 3, OP-05 2, OP-06 2, OP-07 6.
2. **The routing reading.** The OP-01 owner and routing cards cannot move OP-01's reading, which counts function names until IMPL-6's census replaces it. Their own movement is read by this command, run from the toolkit root with the census files as arguments (`plan/routing-reading.cmd`, SHA-256 `a960ba8d5036de1e72d755acc6047f4fcba001f08dea7f06561228a699c920e0`):

   `python3 -c "import ast,sys;from pathlib import Path;W=('attempt','dispatch','cycle_identit','reservation','reserved','successor','superseded');R={'tools/report_kit.py':('generate',),'tools/round_close.py':('_guide_links','expected_previous_head'),'tools/round_evidence.py':('repair_preflight',),'tools/inner_redispatch.py':('_feedback_source','admit','amend'),'tools/report_preflight.py':('chain_head_errors',),'tools/wave_driver.py':('evidence_only_admission','_combined_round_cards')};O={'tools/codex_thread.py':('protected_dispatch_prompt',),'tools/protected_runtime_record.py':('dispatch_binding_status','_dispatch_binding_errors'),'tools/wave_driver.py':('publish_bound_dispatch','publish_agy_dispatch'),'tools/round_close.py':('_refuse_successor_guide','dispatcher_forwards_capture_owner'),'references/scratch_workspace.py':('allocation_attempted',)};S=[(k,n) for k in sys.argv[1:] for n in ast.walk(ast.parse(Path(k).read_text(encoding='utf-8'))) if isinstance(n,(ast.FunctionDef,ast.AsyncFunctionDef)) and (any(w in n.name for w in W) or n.name in R.get(k,())) and n.name not in O.get(k,())];C=lambda n:any(isinstance(x,ast.Name) and x.id=='attempt_identity' for x in ast.walk(n));r=[s for s in S if C(s[1])];print('routed',len(r),'of',len(S));[print(k+':'+str(n.lineno),n.name) for k,n in S if not C(n)]" <files>`

   It selects the same sites as OP-01's inline census, and a site counts as routed when its body holds a `Name` node `attempt_identity`, that is, a module-qualified call to the owner. It is a proxy for "calls the owner". Negative control: a stand-in function whose docstring alone names `attempt_identity` reads as not routed, and its sibling calling `attempt_identity.same_attempt` reads as routed (`plan/ctl/tools/x.py`: `routed 1 of 2`). At the planning base it prints `routed 0 of 57` over the nine census files (`plan/runs/base-routing-all.out`). Per card group:
   - `tools/round_close.py`: `routed 0 of 18`;
   - `tools/wave_driver.py`: `routed 0 of 12`;
   - `tools/inner_redispatch.py` and `tools/codex_wave.py`: `routed 0 of 12`;
   - `tools/round_evidence.py`, `tools/report_kit.py` and `tools/report_preflight.py`: `routed 0 of 9`;
   - `references/finding_guard.py` and `references/review-cycle-phase-contract.py`: `routed 0 of 6`.
3. **The raise census** (`plan/runs/op03-raise-census.txt`). The seven lifecycle files hold 1,135 raise sites without `Next:`, in 270 functions:
   - `tools/round_close.py`: 367 sites in 96 functions;
   - `tools/round_evidence.py`: 334 in 64;
   - `tools/wave_driver.py`: 240 in 68;
   - `tools/inner_redispatch.py`: 108 in 22;
   - `tools/report_preflight.py`: 60 in 15;
   - `tools/report_kit.py`: 23 in 4;
   - `references/review-cycle-phase-contract.py`: 3 in 1, its argument `TypeError`s.
4. **The cycle rule** (`plan/runs/base-cycle-rule.out`). `cycle_identity_error('repair', 2, 1, 9)` and `('repair', 1, 1, 9)` return `None`. `('repair', 3, 1, 9)`, `('repair', 0, 0, 9)` and `('repair', 8, 5, 9)` each return `INNER_REDISPATCH: extra passes must retain consecutive cycle identities`, which names no cycle.
5. **Context figures** (`plan/runs/base-context-oneliner.out`). The `CLAUDE.md` one-liner prints:
   - `(26081, 'delivery')` for `start-impl/SKILL.md`;
   - `(39444, 'delivery')` for `review-cycle/SKILL.md` and `references/guardian-mode.md`;
   - `(172538, 'delivery')` for `references/continuous-mode.md`;
   - `(142844, 'review')` for `pragmatic-review/SKILL.md`;
   - `(20025, 'review')` for `references/runtime-execution.md`;
   - `[]` for `references/execution-cost-controls.md`, `references/finding-class.md`, `references/inline-repair.md`, `tools/report_preflight.py` and `tools/round_close.py`.

   `wc -c` reads `review-cycle/SKILL.md` 47,791 B, `start-impl/SKILL.md` 47,549 B, `impl-guide/SKILL.md` 47,997 B, `impl-verify/SKILL.md` 47,328 B and `pragmatic-review/SKILL.md` 12,351 B, against the 48,000 B target. The delivery family's recorded maximum is 240,873 B (`impl-verify`) under its 266,000 B ceiling, and `tests/fixtures/skill-behaviour/context-budget.json` records 31 installed skills.
6. **The context packet.** `python3 tools/context_packet.py build --root . --commit 0edd972e5c7f35846134ccc9488b48c1b11164a1` with the seven requests exits 0, and `verify` with the same requests exits 0. Its decision is `full-read` and its `full_read_paths` is the source report (reason: an unsupported reference-style Markdown link in it). This planner read the source in full, beside both registers, the code and the tests.
7. **Whole-tree baseline.** The 16.12.67 release gate ran at `f204e94b89ddf1c012e4823b9a328f62be6e670a`: `Ran 6627 tests in 768.9s across 168 modules (0 failed)`, `python3 tools/concurrent_test_run.py`, on this host. Its 168 records in `~/.local/state/plumbrule/gate-timings.jsonl` are at `jobs` 18 and `depth` `full`, and every `returncode` is 0 (`plan/runs/baseline-modules.txt`). The commits after it change `CHANGELOG.md`, `CLAUDE.md`, `version.txt` and `docs/current-state-history.md` and add the two source artifacts. They are gate inputs, so no whole-tree run is reused across them.
8. **Placement.** `tests.artifact_layout.unplaced_modules` returns `[]`. The two existing census modules, `tests.test_lifecycle_path_census` and `tests.test_admission_parity_census`, are outside `lifecycle_test_population`. The chain end-to-end modules are inside it and placed in `NOT_IN_LANE`.

## Triage notes

Decisions this guide relies on, never restated here as decisions:
- `docs/audits/operator-decisions-20261203-1440-toolkit-repair-skill.md`:
  - `G-444-D1` the name;
  - `D2` the trigger includes defects met while delivering;
  - `D3` the consumer side stops the branch and reports it (P3, P4);
  - `D4` every chain refusal names its lawful next step, under a census, phased by consumer hits;
  - `D5` the replay runs every unprotected step (coordinator default);
  - `D6` the refusal-fix cell runs the lawful route to `cycle_complete`, with the refused variant as negative control;
  - `D7` the `delivery` family with a `gaps` reason;
  - `D8` `tools/attempt_identity.py`, claimed in an existing step-table row byte-neutrally;
  - `D9` one scoped pragmatic review files the 2026-10-09 open items;
  - `P17`, the coordinator default for admission parity.
- `docs/audits/operator-decisions-20261202-2020-g423-stall-and-consumer-defect-route.md`:
  - `G-435-Q1` (D1-A) every consumer-defect fix carries a cell to `cycle_complete` in both layouts, with no `NO_CHAIN_SHAPE` exemption;
  - `G-435-Q2` (D2-A) consumer repositories are read only;
  - `G-435-Q3` (D3-A) one attempt-identity module and its sweep, first;
  - `G-435-Q4` the dedicated skill;
  - `G-429-Q1` the byte-neutral step-table precedent.
- `docs/audits/operator-decisions-20261104-0040-v49-admission-and-release-authority.md#G-162`: a toolkit defect gets a pragmatic review, then admission, then a release.
- `docs/audits/operator-decisions-20261201-1920-ldr-cycle-and-consumer-queue.md`: `G-426` blocker mode, and `G-422-Q2` the byte-neutral step-table claim.
- `docs/audits/operator-decisions-20261201-2135-g423-source-defaults.md`: `G-428-Q13` nothing moves off a delivery skill's mandatory path, and `G-428-Q15` rules reach each role by code-owned inclusion and fail-closed readers.
- `docs/audits/operator-decisions-20261109-2150-x10-executor-act-16128.md#X-10`: economy and standard implementation goes to Codex Luna under the invocation `claude-code:04987605-2793-42c9-8947-388e1b544925`, and `high` stays with Claude.
- `docs/plumbrule/repo-conventions.md` does not exist. Two `tools/*.py` modules are created:
  - `tools/attempt_identity.py`, which `G-444-D8` names; no module owns the attempt identity today (E-10: 57 sites in nine files);
  - `tools/refusal_route.py` (choice 4 below).
- The planner was launched by a stage brief and does not read the vault; the cycle coordinator owns memory. The two auto-memory entries, `hotfix-blocker-mode` (`G-426`) and `consumer-repos-read-only` (`G-435`), are applied below.

**Tiers.** The tiers follow `impl-guide/SKILL.md`'s rules, and the brief's direction (`high` for OP-01 and OP-03) agrees with them:
- **`high` cards:**
  - IMPL-1 builds a new shared mechanism every OP-01 card depends on.
  - IMPL-2 to IMPL-5 each rewrite the attempt-identity contract across their modules.
  - IMPL-8 builds a new shared mechanism, the one owner of the toolkit-defect route, which IMPL-9, IMPL-10 and IMPL-19 extend or run.
  - IMPL-11 builds a new shared mechanism, the tail and census every sweep card uses.
  - IMPL-14 to IMPL-17 each rewrite the refusal contract across their module or modules.
  - IMPL-19 is a semantic-review action, which needs the `standard/promoted` judgment floor. `standard/default` does not meet it, and `X-10` would send `standard` to Codex Luna, below Codex's `high` floor.
- **`standard` cards:** IMPL-6, IMPL-7, IMPL-12, IMPL-13, IMPL-18 and IMPL-20 are mechanical work against a stated Definition of Done and an existing model: the census, the chain seam, the reader, the census rule, two sentences and the chain seam again.
- **Agent 8** carries IMPL-8 (`high`) with IMPL-9 and IMPL-10 (`standard`) and resolves to `high`, because relation 2 puts both in IMPL-8's agent.

**Choices the sources left to the planner, taken here and not operator decisions:**
1. **OP-01 in three waves, the precedent of 16.12.57.** `docs/impl-guides/operator-findings-20261130-2340-lifecycle-path-types-impl-guide-20261130-2344.md` built one owner in wave 1, routed the sites in parallel per file group in wave 2, and added the census in wave 3, because the census measures every byte wave 2 writes (relation 1). That class has had no consumer report since (E-04). This guide follows it:
   - IMPL-1 lifts the six canonical predicates into the owner and leaves them as thin callers with unchanged names and signatures.
   - IMPL-2 to IMPL-5 route the rest of their files' sites.
   - IMPL-6 classifies what stays outside, with its reasons read from the code.
   - `references/finding_guard.py` and `references/review-cycle-phase-contract.py` import only the standard library, so the owner calls them, never the reverse. Their six sites are classified, not routed (the phase oracle stays the oracle the owner calls, E-04).
2. **The routing reading** (`### What the base reads` item 2) is the owner and routing cards' own observable. OP-01's reading cannot move until IMPL-6's module replaces its inline census.
3. **OP-01 first.** `G-435-Q3` and the brief order the queue: waves 1 to 3 hold only OP-01's cards. Wave 4 is prepared only after wave 3 closes and the OP-01 integration checkpoint (`## Open at planning`) runs green. The source says "no other card of this report starts before OP-01's cards are verified", and its conflict `C-02` leaves the cycle structure to planning. One guide is one round, so its cards verify together; the checkpoint is the strongest reading available before then (deviation 1).
4. **`tools/refusal_route.py`.** The `Next: none at <version> — report it (toolkit-repair)` tail needs the toolkit's version at refusal time, and the six tool files share no module for it. So IMPL-11 composes the tail in one new module, which the census recognises. A new `tools/*.py` needs a step claim (`StepOwnershipTests`), which IMPL-11 makes byte-neutrally, as `G-422-Q2` did.
5. **OP-03's classifications live in per-file tables.** IMPL-14 to IMPL-17 sweep their files in parallel, and one table shared by four agents would break their disjoint ownership. So each sweep card creates its own file's table module, and IMPL-11's census reads each table by name. A table created by one card and extended by another would force both into one agent (relation 2), so every table has one creator.
6. **OP-03's whole sweep is planned, consumer hits first.** IMPL-11 records the sites consumers hit, and each sweep card takes its file's share of them before the rest. The brief bounds the sweep by the round bound. If the bound ends first, OP-03 stays open, and its reading names the files left (deviation 4).
7. **Two chain cells under `G-435-Q1`.** `OP-01`, `OP-03` and `OP-05` are first found by consumers, so each fix carries a cell to `terminal` in both layouts, with no exemption (D1-A, D6):
   - IMPL-7 runs the attempt shape of v163 and the 2026-12-02 intake through the owner.
   - IMPL-20 runs abdiag's refused cycle through the route its refusal now names, with the refused variant as negative control.
   - `OP-06` changes the census that enforces the rule, and its shape is a release citation, which IMPL-13's own tests run (deviation 2).
8. **OP-07's deliverable is the review and its admission** (the brief; `G-444-D9`). The admitted rows go through the `G-162` route under their own identities, never as this card's edits. The card's expected-effect bullet therefore requires each printed site to be carried by an open `CR` row of the review, or priced and kept. The uncovered cases stay open findings, the review's own rows. The closing outcome measures the source's full target (deviation 3; `## Open at planning`).
9. **Mixed waves run as two runs.** `wave_driver.py prepare` refuses one run that mixes native and delegated writers (`WAVE_DRIVER_MIXED_WAVE`). So waves 4, 5 and 6 each prepare a native run for their `high` agents and a delegated run for their `standard` agents, and close both with one `close-round … --with-run`. Tier stays an agent property; no wave is split by it.
10. **Tests outlive the sweep.** OP-03's sweep rewrites refusal texts later in this round. So tests written by OP-01's cards assert verdicts and refusal codes, never a refusal's whole text, and no sweep card edits a test module another card created this round.
11. **One `Prior fix:` grammar for two parallel cards.** IMPL-9 writes the clause into the template and the skill, and IMPL-12 makes the reader refuse its absence. Both implement the grammar in `## New Patterns This Guide Introduces`, and neither imports the other's text.

**Deviations from the source, with reasons.**
1. **Ordering.** The source's "no other card starts before OP-01's cards are verified" is planned as "after OP-01's cards are integrated and the OP-01 checkpoint is green". This is the brief's direction, and one guide verifies once (choice 3).
2. **Added cards.** IMPL-7 and IMPL-20 add chain cells that no `Area` cell names. They follow `G-435-Q1` (D1-A), which the brief makes binding (choice 7).
3. **OP-07's Definition of Done.** It is narrowed from the source's success check to the intake, with the uncovered sites left as the review's open rows (choice 8). The closing outcome still reads the source's own target.
4. **OP-03's sweep.** The whole sweep is carded, but the round bound may end it before the last file; then OP-03 stays open (choice 6).
5. **Paths no `Area` cell names.**
   - IMPL-9 adds one sentence to `references/finding-class.md`, the reference that owns the class and origin clauses, so the reader's new refusal is stated where a reviewer reads the rule (`G-428-Q15`).
   - IMPL-8 registers the new skill where every-skill sweeps read it: the inventories in `README.md`, `AGENTS.md` and `CLAUDE.md` (`tests.test_version_consistency`), and the writer classification in `tests/test_artifact_roots.py`.
6. **Table placement.** OP-03's classification sits in per-file table modules that the census module reads, rather than in one table inside the census module (choice 5).

Source assumptions carried into the cards:
- `A-01`: no reader checks a card citing an OP row (`C-01`). So each card names its finding's instances in `#### Scope` and runs the sweep in its Definition of Done by hand.
- `A-02`: the census covers the seven files. Refusals of the modules they call reach OP-07's review.
- `A-03`: the 2026-10-09 items are measured by the review, at its own head.
- `A-04`: the review prices the step-table claim.
- `A-05`: the inline censuses are proxies, which IMPL-6's and IMPL-11's modules replace.
- `A-06`: the lagging outcome signals are later evidence, never this package's closing criteria.

## Open at planning

- **No card needs a decision.** Every binding answer is in the registers. Each choice above is reported so that the verifier can hold the cards to it.
- **The round bound** is 20, the coordinator's, and the parent plan's `**Budget decision:**` carries it.
- **The OP-01 integration checkpoint.** After `close-round 3`, and before wave 4 is prepared, the integration owner runs the whole suite once: `python3 tools/concurrent_test_run.py`, under the host gate lock, at wave 3's integration commit.
  - It is OP-01's integration evidence under `G-435-Q3`, and the rest of the queue starts on a green owner.
  - It does not decide the round; the final close's full gate does, as `start-impl/SKILL.md` `### Step 4` requires.
  - Waves 1 to 3 move no context figure: IMPL-1's step-table claim is byte-neutral, and the rest is Python. So the checkpoint reads the recorded figures as they stand.
  - A red checkpoint stops the waves. The integration owner repairs it inside its declared boundary (`--integration-path`), or the round goes to its verifier with the failing records named.
- **The context re-record, at the final integration.** Wave 4 moves recorded context figures: `start-impl/SKILL.md`, `references/continuous-mode.md`, `references/guardian-mode.md` and `pragmatic-review/SKILL.md` grow, and a 32nd skill is installed. Waves 5 and 6 move none: IMPL-18 is byte-neutral, and the rest is Python, tests or `docs/`.
  - No whole-suite run happens between wave 4 and the final close. So the re-record runs once, at the final integration, as `start-impl/SKILL.md` `### Step 4` states: commit the inputs, run `python3 tools/context_budget_rerecord.py apply --advance-provenance`, commit its outputs and repeat the same command, then run `python3 tools/context_budget_rerecord.py check` before the full gate.
  - No writer runs it. A `tests.test_skill_behaviour` failure that names only recorded context figures is expected in a writer's own run from wave 4 on.
- **OP-07's rows and the closing outcome.**
  - **What the rule gives.** IMPL-19 commits the review mid-round. `/add-to-cycle` then selects `queue` (an empty index while the phase is `implement`), so the rows enter this cycle only at its round boundary. The closing outcome reads OP-07's source target, nothing printed. That target is reached only once the review's rows are delivered.
  - **The coordinator's choice:**
    - (a) deliver the rows through `G-162` as their own hotfix, under blocker mode (`G-426`), after wave 6 closes and before the final close. Their P1 commits are then adopted at `launch-verify` as declared integration repairs (`--integration-path P --integration-repair 'P=… <sha7>'`), and OP-07's effect is measured achieved.
    - (b) keep them queued until this cycle's boundary. IMPL-19 still verifies on the intake, and the closing outcome records OP-07's effect as not achieved, for the effect branch to carry.
  - **Recommended: (a).** It is the route the source names, and it lets this cycle reach `cycle_complete` without an effect branch. The cards are written so that either choice leaves them verifiable.
- **Byte-unchanged files.** `impl-guide/SKILL.md` (3 B under its target), `impl-verify/SKILL.md` and `references/runtime-execution.md` stay byte-unchanged. `review-cycle/SKILL.md` stays 47,791 B. A writer that finds a reason to touch one of them reports a deviation and changes nothing.
- **A toolkit defect a card exposes** stops that card `blocked`, naming the defect. From wave 4 on, it enters through `toolkit-repair`'s intake (IMPL-8). No card repairs anything outside its Scope.
- **The release step.** After every card is verified, `version.txt`, `CHANGELOG.md` and `CLAUDE.md`'s `- Version:` line change once, to 16.12.68, and `./install.sh` links `toolkit-repair` (`G-162`, `G-175`).
- **Evidence retention.** Run no `evidence_retention.py prune --apply` or `sweep --apply` over `/Users/botmateusz/workspaces/claude/claude-skills/.plumbrule/tmp.noindex/evidence/c30-next-20261116` until the closing outcome is committed.
- **Consumer repositories.** No card and no test reads, copies or changes one (`G-435-Q2`). IMPL-10 states the replay, and no card runs it.

**Outside this guide's scope, named so their absence is not read as completion:**
- the other 60 refs `finding_guard.py open` lists at the planning base;
- retroactive cells for the ten held `NO_CHAIN_SHAPE` exemptions;
- refusals outside the seven files, except those OP-07's review files;
- rewording when a refusal fires: OP-03 adds routes and classes, never conditions;
- a defect registry, ledger or index;
- the three candidates the source did not locate: the publication `printf`, `.writer-tmp` and the lightweight environment prefix.

## Requirement trace

| Source | Production caller and owner | Observable | Integration owner |
|---|---|---|---|
| `docs/audits/operator-findings-20261203-1439-toolkit-repair.md#OP-01` | `tools/attempt_identity.py` (IMPL-1), called by the census sites of `tools/round_close.py` (IMPL-2), `tools/wave_driver.py` (IMPL-3), `tools/inner_redispatch.py` and `tools/codex_wave.py` (IMPL-4), and `tools/round_evidence.py`, `tools/report_kit.py` and `tools/report_preflight.py` (IMPL-5). `attempt_identity_census` holds the rest (IMPL-6), and the attempt chain cells drive the routed code to `terminal` (IMPL-7). | `OP-01`'s reading; the routing reading; the census self-tests; the two cells | Orchestrator integration owner, with the OP-01 checkpoint after wave 3 |
| `docs/audits/operator-findings-20261203-1439-toolkit-repair.md#OP-02` | `toolkit-repair/SKILL.md` (IMPL-8). It is reached from `references/continuous-mode.md`, `references/guardian-mode.md` §8 and `start-impl/SKILL.md`'s `## Deviations from plan` rule, and pinned by `tests/test_toolkit_repair_contract.py`. | `OP-02`'s reading; `python3 tools/skill_payload_budget.py`; `tests.test_skill_behaviour` after the re-record | Orchestrator integration owner: the re-record at the final integration, and `./install.sh` at release |
| `docs/audits/operator-findings-20261203-1439-toolkit-repair.md#OP-03` | `tools/refusal_route.py` and `refusal_route_census` (IMPL-11), used by every raise of the seven files (IMPL-14 to IMPL-17). The refusal-route chain cells (IMPL-20) take the route a refusal names to `terminal`. | `OP-03`'s reading; the census self-tests; the two cells | Orchestrator integration owner |
| `docs/audits/operator-findings-20261203-1439-toolkit-repair.md#OP-04` | `finding_class_errors` (IMPL-12), called by the staged-source and staged-verification readers. The clause is in `pragmatic-review/SKILL.md`, `toolkit-repair/SKILL.md` and `references/finding-class.md` (IMPL-9). | `OP-04`'s reading; a staged consumer-origin row without the clause refused by the staged-source gate | Orchestrator integration owner |
| `docs/audits/operator-findings-20261203-1439-toolkit-repair.md#OP-05` | The two sentences (IMPL-18), read by a consumer in `start-impl/SKILL.md` and `references/execution-cost-controls.md`. The refusal-route cell (IMPL-20) runs the shape they steer. | `OP-05`'s reading; `python3 tools/skill_payload_budget.py` | Orchestrator integration owner |
| `docs/audits/operator-findings-20261203-1439-toolkit-repair.md#OP-06` | `unshaped_consumer_reports` (IMPL-13), called by `test_newest_release_section_is_shaped`; steps 2, 6 and 8 of the skill (IMPL-10) | `OP-06`'s reading | Orchestrator integration owner |
| `docs/audits/operator-findings-20261203-1439-toolkit-repair.md#OP-07` | The scoped `/pragmatic-review` run through `toolkit-repair`'s intake (IMPL-19), and `/add-to-cycle`'s verdict | IMPL-19's narrowed reading of `OP-07`; the review's dispositions; the closing outcome's full reading | Orchestrator: it commits the review, records the verdict, and makes the `G-162` choice |

## New Patterns This Guide Introduces

| Pattern | Created by | Location | Used by |
|---------|-----------|----------|---------|
| **The attempt identity.** One frozen five-component type: guide, execution feedback, reader supplement, attempt-context digest and attempted cards. It derives the delivery round, the budget cycle and the dispatch. Callers reach it module-qualified (`attempt_identity.<function>` after `from tools import attempt_identity`), so an AST census sees the call. A Workflow launch number, a run id or a report minute stamp never enters it. | IMPL-1 | `tools/attempt_identity.py` | IMPL-2 to IMPL-7 |
| **The attempt-identity census.** `attempt_identity_census(root)` returns each site outside the owner that derives or compares an attempt's identity, neither calls the owner nor is classified, as `path:line`. Its classification table maps `path:function` to a reason, a blank reason exempts nothing, and a stale key raises by name. | IMPL-6 | `tests/test_attempt_identity_census.py` | every later card that adds an attempt site |
| **The refusal-route tail.** A chain refusal's message ends with `Next: <exact command>` or `Next: none at <version> — report it (toolkit-repair)`, composed in one place, with the version read from the toolkit's `version.txt`. Each raise site is classified `live`, `mirrored`, `correctable` or `unreachable`. A refusal of committed lifecycle bytes is `mirrored` or `correctable`, and an `unreachable` site carries its reason. | IMPL-11 | `tools/refusal_route.py`; `tests/test_refusal_route_census.py` | IMPL-14 to IMPL-17, IMPL-20, and every new raise |
| **Per-file refusal-route tables.** One table module per lifecycle file holds that file's classifications and declares the file complete once swept. The census reads each by name and treats an absent module as an empty table. | IMPL-11 (the convention, and the phase contract's table); IMPL-14 to IMPL-17 (their own files' tables) | `tests/` | `refusal_route_census` |
| **The `Prior fix:` clause.** Each related fix is one clause: the words `Prior fix:`, the earlier finding's exact ref in backticks, an em dash, the relation letter, a colon and the quote that shows the relation. The letter is `a` (the fix did not fix), `b` (the fix introduced this defect) or `c` (a new instance the fix did not sweep). When no prior fix relates, the row carries exactly one clause: `Prior fix: none found —` followed by the census command that found none, in backticks. A `CR-`, `LCR-` or `IV-` row whose `First found by` word is `consumer` carries at least one clause. | IMPL-9 (template, skill, reference); IMPL-12 (reader) | `pragmatic-review/SKILL.md`, `toolkit-repair/SKILL.md`, `references/finding-class.md`, `tools/report_preflight.py` | IMPL-19, and every later consumer-origin finding |
| **The consumer-shape chain cell (D1-A, D6).** A `CHAIN_MATRIX` pair, legacy and new, runs a consumer's real shape to `terminal`. A refusal fix takes the route the refusal now names, and the refused variant stays the cell's negative control. | IMPL-7 and IMPL-20 (cells); IMPL-13 (the census rule that requires them) | `tests/test_consumer_chain_e2e.py` and their own modules | every later consumer-defect fix |
| **The toolkit-repair route.** Ten toolkit-side steps, each with its owner and stop condition; blocker mode; a consumer side of at most ten lines; and the hand-back. | IMPL-8, extended by IMPL-9 and IMPL-10 in the same agent | `toolkit-repair/SKILL.md` | IMPL-19, and every later toolkit defect |

**Note:** IMPL-1 creates the owner IMPL-2 to IMPL-7 use. IMPL-11 creates the tail and census IMPL-14 to IMPL-17 and IMPL-20 use. IMPL-8 creates the skill IMPL-9 and IMPL-10 extend in the same agent and IMPL-19 runs. The execution plan below orders them so.

## Cards

### IMPL-1: the attempt-identity owner — `tools/attempt_identity.py` holds one typed identity (guide, execution feedback, reader supplement, attempt-context digest, attempted cards) and derives the delivery round, the budget cycle and the dispatch; the six canonical predicates become thin callers, and one existing step-table row claims the module byte-neutrally

**Source:** `docs/audits/operator-findings-20261203-1439-toolkit-repair.md#OP-01`
**Severity/Priority:** critical
**Workstream:** A — the attempt-identity owner
**Wave:** 1
**Reasoning tier:** high
**Critical business path:** none — this repository's record declares no running application (`docs/plumbrule/critical-paths.md`)
**Test baseline:** `Ran 6627 tests in 768.9s across 168 modules (0 failed)`, `python3 tools/concurrent_test_run.py`, measured at `f204e94b89ddf1c012e4823b9a328f62be6e670a` on this host by the 16.12.67 release gate. The release commit `b5cefbd5` and the two source commits after it are gate inputs, so the round's own integrated whole-tree run, at its result commit, is its measurement. modules: `tests.test_inner_redispatch` 54.8 s (84 tests), `tests.test_attempt_context_identity_e2e` 283.2 s (2 tests), `tests.test_repair_round_label_e2e` 163.1 s (1 test), `tests.test_continuous_mode_contract` 0.8 s (56 tests). Read from `~/.local/state/plumbrule/gate-timings.jsonl` at `jobs` 18; the seconds figures are retained only to size the run.

#### Context

"Same attempt" is derived and compared by 57 functions in nine files, under eight different keys (E-10). Consumers met the class six times, and each fix covered one point (v65, v78, v107, v155, v162, v163). `G-435-Q3` asks for one owner and a sweep of every point, before the rest of the queue.

Six functions hold today's canonical rules:
- `round_evidence.attempt_context_digest`: the SHA-256 of the attempt context's canonical JSON, the v163 fix;
- `inner_redispatch.cycle_identity_error` and `inner_redispatch.replay_cycle_identities`: the budget cycle;
- `wave_driver.same_attempt` and `round_close._same_attempt`: the two same-attempt predicates;
- `round_close.attempt_rounds`: the delivery round.

The phase oracle (`begin_implementation_attempt`) and `finding_guard`'s attempted-card readers sit below every tool, importing only the standard library, so the owner calls them.

This card builds the owner and makes those six functions call it. IMPL-2 to IMPL-5 route the remaining sites of their files, and IMPL-6 classifies the rest and adds the census.

#### Reading at guide time

`docs/audits/operator-findings-20261203-1439-toolkit-repair.md#OP-01` — Read how: `python3 -c "import ast,sys,importlib.util as u;from pathlib import Path;sys.path.insert(0,'.');S='tests.test_attempt_identity_census';M=__import__(S,fromlist=['x']) if u.find_spec(S) else None;F=getattr(M,'attempt_identity_census',None);W=('attempt','dispatch','cycle_identit','reservation','reserved','successor','superseded');R={'tools/report_kit.py':('generate',),'tools/round_close.py':('_guide_links','expected_previous_head'),'tools/round_evidence.py':('repair_preflight',),'tools/inner_redispatch.py':('_feedback_source','admit','amend'),'tools/report_preflight.py':('chain_head_errors',),'tools/wave_driver.py':('evidence_only_admission','_combined_round_cards')};O={'tools/attempt_identity.py':0,'tools/lifecycle_gate_dispatch.py':0,'tools/codex_thread.py':('protected_dispatch_prompt',),'tools/protected_runtime_record.py':('dispatch_binding_status','_dispatch_binding_errors'),'tools/wave_driver.py':('publish_bound_dispatch','publish_agy_dispatch'),'tools/round_close.py':('_refuse_successor_guide','dispatcher_forwards_capture_owner'),'references/scratch_workspace.py':('allocation_attempted',)};T=[(p.as_posix(),ast.parse(p.read_text(encoding='utf-8'))) for p in sorted([*Path().glob('tools/*.py'),*Path().glob('references/*.py')])];L=F(Path('.')) if F else [k+':'+str(n.lineno) for k,t in T for n in ast.walk(t) if isinstance(n,(ast.FunctionDef,ast.AsyncFunctionDef)) and (any(w in n.name for w in W) or n.name in R.get(k,())) and not (k in O and (O[k]==0 or n.name in O[k]))];print(chr(10).join(L))"` — from the toolkit root; proxy: a function name holding `attempt`, `dispatch`, `cycle_identit`, `reservation`, `reserved`, `successor` or `superseded`, or one of twelve functions named by reading, stands in for "derives or compares an attempt's identity" until the census module replaces it; negative control: `dispatch_plan` of `tools/lifecycle_gate_dispatch.py`, a commit plan that uses the word in another sense → not printed (E-20). Positive control: a stand-in `tests/test_attempt_identity_census.py` whose `attempt_identity_census` returns `[]` → no output (E-20)

Value at emission: 57 instances: `references/finding_guard.py:2002`, `references/finding_guard.py:2705`, `references/finding_guard.py:2755`, `references/finding_guard.py:5167`, `references/review-cycle-phase-contract.py:2470`, `references/review-cycle-phase-contract.py:5092`, `tools/codex_wave.py:264`, `tools/inner_redispatch.py:396`, `tools/inner_redispatch.py:672`, `tools/inner_redispatch.py:696`, `tools/inner_redispatch.py:743`, `tools/inner_redispatch.py:790`, `tools/inner_redispatch.py:834`, `tools/inner_redispatch.py:1071`, `tools/inner_redispatch.py:1242`, `tools/inner_redispatch.py:1648`, `tools/inner_redispatch.py:1682`, `tools/inner_redispatch.py:449`, `tools/report_kit.py:310`, `tools/report_preflight.py:1502`, `tools/report_preflight.py:2899`, `tools/round_close.py:3061`, `tools/round_close.py:5374`, `tools/round_close.py:5392`, `tools/round_close.py:5413`, `tools/round_close.py:5639`, `tools/round_close.py:5728`, `tools/round_close.py:5754`, `tools/round_close.py:5796`, `tools/round_close.py:5811`, `tools/round_close.py:6148`, `tools/round_close.py:6218`, `tools/round_close.py:6321`, `tools/round_close.py:8301`, `tools/round_close.py:8543`, `tools/round_close.py:8623`, `tools/round_close.py:8658`, `tools/round_close.py:8795`, `tools/round_close.py:8874`, `tools/round_evidence.py:3028`, `tools/round_evidence.py:3181`, `tools/round_evidence.py:3199`, `tools/round_evidence.py:3230`, `tools/round_evidence.py:3344`, `tools/round_evidence.py:3361`, `tools/wave_driver.py:485`, `tools/wave_driver.py:972`, `tools/wave_driver.py:2576`, `tools/wave_driver.py:3705`, `tools/wave_driver.py:3723`, `tools/wave_driver.py:5312`, `tools/wave_driver.py:5332`, `tools/wave_driver.py:5396`, `tools/wave_driver.py:5537`, `tools/wave_driver.py:2888`, `tools/wave_driver.py:2916`, `tools/wave_driver.py:2979`; target: 0

The two lines above are the source cell and its value, verbatim. Re-run at the planning base, the reading prints the same 57 sites in the same order (`plan/runs/base-op01.out`). Its inline census counts function names and skips `tools/attempt_identity.py`, so it keeps printing 57 sites, at moved line numbers, until IMPL-6's `tests.test_attempt_identity_census` replaces it. This card does not move it, and its target, nothing printed, is IMPL-6's. This card's own movement is read by the routing reading (`### What the base reads` item 2), which prints `routed 0 of 57` at the planning base, and by its exact-value tests.

#### What to do

1. **The owner.** Create `tools/attempt_identity.py`.
   - **The identity.** It owns one frozen, typed identity of a delivery attempt with five components: the guide, the execution feedback, the reader supplement, the attempt-context digest, and the attempted cards as a sorted tuple. Build it from the exact inputs today's callers hold, and compare two identities in one function.
   - **The derivations.** From the identity, derive the delivery round, the budget cycle and the dispatch. The budget cycle keeps today's rule: a `planned` row reads cycle 0, an `integration` row the current cycle, and a `hunt` or `repair` row a cycle in {used, used + 1} and at least 1, never above the effective limit.
   - **What it calls.** The phase oracle stays the admission authority. Where an admission is read, the owner calls `begin_implementation_attempt` through the existing loader and never re-derives it. The attempted cards come from `finding_guard`'s `effective_attempted_cards`.
   - **What it excludes.** A Workflow launch number, a run id and a report minute stamp name records, not attempts (E-04). No function of the owner reads one.
2. **Lift, then delegate.** Move the logic of the six canonical functions into the owner, so that it returns exactly what they return at the planning base. Each of the six then calls the owner, module-qualified (`attempt_identity.<function>(…)` after `from tools import attempt_identity`), and keeps its name, signature and return values. `tests.test_inner_redispatch` and OP-07's reading call `tools.inner_redispatch.cycle_identity_error(kind, cycle, used, effective)` by name.
3. **No cycle.** The owner imports nothing from the four tool modules that call it.
4. **The step-table claim (`G-444-D8`).** Name `tools/attempt_identity.py` in one existing row of the step table under `review-cycle/SKILL.md`'s `## Which tool performs each step of a round`. The `render briefs; reserve cost` row is where the budget cycle and the dispatch are reserved. Offset the bytes inside the step table, so that the file stays 47,791 B, as `G-422-Q2` was met at 47,764 B. Write no new row.
5. **Tests.** Create `tests/test_attempt_identity.py`:
   - one table of exact cases per derivation, taken from the planning base's behaviour;
   - one test per thin caller, showing that it returns the owner's value for the same inputs.
   Assert verdicts and refusal codes (`INNER_REDISPATCH`), never a refusal's whole text: IMPL-17 appends a `Next:` tail to those texts later in this round. If the module enters `tests.artifact_layout.lifecycle_test_population`, place it in the `NOT_IN_LANE` table of `tests/artifact_layout.py` with `_OUTSIDE_THE_LANE`.

Reuse:
- `canonical_ref` and the typed sinks of `tools/lifecycle_paths.py` for every guide and report identity, never a second fold;
- `effective_attempted_cards` of `references/finding_guard.py`;
- the census shape stated in `tests/test_lifecycle_path_census.py`, which IMPL-6 follows.

A check your sandbox refuses is a pending check through `tools/writer_checks.py`, never a card failure.

#### Scope
- Files: `review-cycle/SKILL.md`, `tools/round_evidence.py`, `tools/inner_redispatch.py`, `tools/wave_driver.py`, `tools/round_close.py`, `tests/artifact_layout.py`
- New files: `tools/attempt_identity.py`, `tests/test_attempt_identity.py`
- Dependencies: none
- `OP-01`'s other `Area` paths, left to sibling cards:
  - `tools/report_kit.py` and `tools/report_preflight.py` (IMPL-5);
  - `tools/codex_wave.py` (IMPL-4);
  - `references/finding_guard.py` and `references/review-cycle-phase-contract.py`, which the owner calls and IMPL-6 classifies;
  - the census model `tests.test_lifecycle_path_census`, read only;
  - `tests.test_attempt_identity_census` (IMPL-6).
- `OP-01`'s instances in this card's files: the six canonical sites, `tools/round_evidence.py:3344`, `tools/inner_redispatch.py:672` and `:696`, `tools/wave_driver.py:5312`, `tools/round_close.py:6148` and `:8543`, at planning-base line numbers.
- Whole-tree readers this change reaches, run by name at integration:
  - `tests.test_attempt_identity`, whole;
  - `tests.test_inner_redispatch`, whole;
  - `tests.test_attempt_context_identity_e2e`, `tests.test_repair_round_label_e2e` and `tests.test_repair_round_label_e2e_2`, each whole;
  - `tests.test_continuous_mode_contract.StepOwnershipTests`;
  - `tests.test_lifecycle_path_census.LifecycleSinkCensusTests`;
  - `tests.test_artifact_layout`, whole;
  - `tests.test_lightweight_contract`, whole;
  - `tests.test_skill_payload_budget`, whole;
  - `tests.test_skill_behaviour`, whole: `review-cycle/SKILL.md` is on the delivery path, and a byte-neutral claim leaves its recorded figures unchanged.
  The OP-01 checkpoint after wave 3 runs the whole suite, which includes `tests.test_round_close`, `tests.test_round_close_2`, `tests.test_wave_driver`, `tests.test_wave_driver_2`, `tests.test_round_evidence` and `tests.test_admission_parity_e2e_4` to `_6`, each whole.

#### Definition of Done
- [ ] **Routed sites.** The routing reading over the nine census files prints `routed 6 of 57` at this card's integration commit, where the planning base prints `routed 0 of 57`. The six routed sites are the six canonical functions. If the card adds or removes a function whose name the census matches, its report row names it and the count follows.
- [ ] **The owner.** `tools/attempt_identity.py` defines one frozen identity type with exactly the five components of What to do step 1, and the delivery-round, budget-cycle and dispatch derivations. No function of it reads a Workflow launch number, a run id or a report minute stamp, and it imports none of `tools/round_close.py`, `tools/wave_driver.py`, `tools/inner_redispatch.py` or `tools/round_evidence.py`.
- [ ] **Same values.** At this card's integration commit, every case of `tests.test_attempt_identity` returns what the planning base returned:
  - the attempt-context digests of two byte-different, JSON-equal contexts are equal, and of two contexts of different content are different;
  - `cycle_identity_error('repair', 2, 1, 9)` and `('repair', 1, 1, 9)` return `None`;
  - `('repair', 3, 1, 9)`, `('repair', 0, 0, 9)`, `('planned', 1, 0, 9)` and `('integration', 2, 1, 9)` each return a refusal starting `INNER_REDISPATCH`;
  - `('repair', 2, 1, 1)` returns one starting `INNER_REDISPATCH BLOCKED`.
- [ ] **Unchanged names.** `tools.inner_redispatch.cycle_identity_error(kind, cycle, used, effective)` keeps its signature. OP-07's reading, run at this card's integration commit, still prints `tools/inner_redispatch.py`.
- [ ] **Step table.** `wc -c < review-cycle/SKILL.md` prints `47791`, one existing row names `tools/attempt_identity.py`, the table's row count is unchanged, and `tests.test_continuous_mode_contract.StepOwnershipTests` passes. `python3 tools/skill_payload_budget.py` exits 0.
- [ ] **End-to-end.** `tests.test_attempt_context_identity_e2e`, `tests.test_repair_round_label_e2e`, `tests.test_repair_round_label_e2e_2`, `tests.test_admission_parity_e2e_4`, `tests.test_admission_parity_e2e_5` and `tests.test_admission_parity_e2e_6` pass at the round's result commit.
- [ ] **Readers pass.** The whole-tree readers named in Scope pass at the round's result commit.
- [ ] **Assertion style.** New tests compare exact values with `assertEqual`.
- [ ] **Lint and types.** `python3 -m ruff format --check` and `python3 -m ruff check` exit 0 over the card's files, and `python3 -m mypy` exits 0.
- [ ] Existing tests pass.
- [ ] New tests cover the change.
- [ ] Local gate block passes.

#### Edge cases
- Two contexts at two paths with the same canonical JSON give one identity (v163). Two contexts of different content give two identities, and the comparison names both digests.
- A `hunt` or `repair` row at cycle 0 refuses, one at `used + 2` refuses, and a `planned` row at a non-zero cycle refuses, each exactly as at the planning base.
- Two waves of one attempt whose Workflow launch numbers differ have equal identities.
- Routing a caller through the owner adds no import cycle: importing `tools.attempt_identity` loads none of the four calling modules (an AST test over its imports).

#### Test scenarios
- **Unit:** the budget-cycle derivation over pair rows reading cycles 1, 1, 2 admits every row; rows reading 1, 3 refuse at the second. Changing the rule to {used, used + 2} reddens the second case.
- **Integration:** `tests.test_attempt_context_identity_e2e` passes with `round_evidence.attempt_context_digest` delegating to the owner. Replacing the owner's canonical-JSON digest with a digest of the path reddens it.

#### Dependencies
- Blocked by: none
- Blocks: IMPL-2, IMPL-3, IMPL-4, IMPL-5, IMPL-6, IMPL-7

### IMPL-2: `tools/round_close.py`'s attempt sites route through the owner — the implementation report's Source pair and successors, the attempt lineage, the expected previous head, the guide links, the continued initial attempt and the attempt feed call `attempt_identity`

**Source:** `docs/audits/operator-findings-20261203-1439-toolkit-repair.md#OP-01`
**Severity/Priority:** critical
**Workstream:** B — the round_close attempt sites
**Wave:** 2
**Reasoning tier:** high
**Requires:** isolated workspace
**Critical business path:** none — this repository's record declares no running application (`docs/plumbrule/critical-paths.md`)
**Test baseline:** `Ran 6627 tests in 768.9s across 168 modules (0 failed)`, `python3 tools/concurrent_test_run.py`, measured at `f204e94b89ddf1c012e4823b9a328f62be6e670a` on this host by the 16.12.67 release gate; the round's own integrated whole-tree run is its measurement. modules: `tests.test_round_close` 136.2 s (188 tests), `tests.test_round_close_2` 234.3 s (134 tests), `tests.test_admission_parity_e2e_6` 404.1 s (2 tests). Read from `~/.local/state/plumbrule/gate-timings.jsonl` at `jobs` 18; the seconds figures are retained only to size the run.

#### Context

`tools/round_close.py` holds 18 of the 57 census sites, at planning-base line numbers:
- `attempt_measurement_corrections` (3061);
- `_superseded_paragraphs` (5374), `superseded_report` (5392) and `_legacy_superseded_report` (5413);
- `_attempt_report` (5639), `_declared_successors` (5728), `attempt_lineage` (5754), `committed_successor` (5796) and `expected_previous_head` (5811);
- `attempt_rounds` (6148, routed by IMPL-1);
- `_guide_links` (6218) and `_refuse_verification_successor` (6321);
- `_continued_initial_attempt` (8301) and `_same_attempt` (8543, routed by IMPL-1);
- `_attempt_successors` (8623), `_implementation_attempt_reports` (8658), `_named_attempts` (8795) and `_attempt_feed` (8874).

They derive or compare the implementation report's Source pair and its successors, the delivery round and the attempted cards. v155, v159 and v162 each fixed one of these points.

#### Reading at guide time

`docs/audits/operator-findings-20261203-1439-toolkit-repair.md#OP-01` — Read how: `python3 -c "import ast,sys,importlib.util as u;from pathlib import Path;sys.path.insert(0,'.');S='tests.test_attempt_identity_census';M=__import__(S,fromlist=['x']) if u.find_spec(S) else None;F=getattr(M,'attempt_identity_census',None);W=('attempt','dispatch','cycle_identit','reservation','reserved','successor','superseded');R={'tools/report_kit.py':('generate',),'tools/round_close.py':('_guide_links','expected_previous_head'),'tools/round_evidence.py':('repair_preflight',),'tools/inner_redispatch.py':('_feedback_source','admit','amend'),'tools/report_preflight.py':('chain_head_errors',),'tools/wave_driver.py':('evidence_only_admission','_combined_round_cards')};O={'tools/attempt_identity.py':0,'tools/lifecycle_gate_dispatch.py':0,'tools/codex_thread.py':('protected_dispatch_prompt',),'tools/protected_runtime_record.py':('dispatch_binding_status','_dispatch_binding_errors'),'tools/wave_driver.py':('publish_bound_dispatch','publish_agy_dispatch'),'tools/round_close.py':('_refuse_successor_guide','dispatcher_forwards_capture_owner'),'references/scratch_workspace.py':('allocation_attempted',)};T=[(p.as_posix(),ast.parse(p.read_text(encoding='utf-8'))) for p in sorted([*Path().glob('tools/*.py'),*Path().glob('references/*.py')])];L=F(Path('.')) if F else [k+':'+str(n.lineno) for k,t in T for n in ast.walk(t) if isinstance(n,(ast.FunctionDef,ast.AsyncFunctionDef)) and (any(w in n.name for w in W) or n.name in R.get(k,())) and not (k in O and (O[k]==0 or n.name in O[k]))];print(chr(10).join(L))"` — from the toolkit root; proxy: a function name holding `attempt`, `dispatch`, `cycle_identit`, `reservation`, `reserved`, `successor` or `superseded`, or one of twelve functions named by reading, stands in for "derives or compares an attempt's identity" until the census module replaces it; negative control: `dispatch_plan` of `tools/lifecycle_gate_dispatch.py`, a commit plan that uses the word in another sense → not printed (E-20). Positive control: a stand-in `tests/test_attempt_identity_census.py` whose `attempt_identity_census` returns `[]` → no output (E-20)

Value at emission: 57 instances: `references/finding_guard.py:2002`, `references/finding_guard.py:2705`, `references/finding_guard.py:2755`, `references/finding_guard.py:5167`, `references/review-cycle-phase-contract.py:2470`, `references/review-cycle-phase-contract.py:5092`, `tools/codex_wave.py:264`, `tools/inner_redispatch.py:396`, `tools/inner_redispatch.py:672`, `tools/inner_redispatch.py:696`, `tools/inner_redispatch.py:743`, `tools/inner_redispatch.py:790`, `tools/inner_redispatch.py:834`, `tools/inner_redispatch.py:1071`, `tools/inner_redispatch.py:1242`, `tools/inner_redispatch.py:1648`, `tools/inner_redispatch.py:1682`, `tools/inner_redispatch.py:449`, `tools/report_kit.py:310`, `tools/report_preflight.py:1502`, `tools/report_preflight.py:2899`, `tools/round_close.py:3061`, `tools/round_close.py:5374`, `tools/round_close.py:5392`, `tools/round_close.py:5413`, `tools/round_close.py:5639`, `tools/round_close.py:5728`, `tools/round_close.py:5754`, `tools/round_close.py:5796`, `tools/round_close.py:5811`, `tools/round_close.py:6148`, `tools/round_close.py:6218`, `tools/round_close.py:6321`, `tools/round_close.py:8301`, `tools/round_close.py:8543`, `tools/round_close.py:8623`, `tools/round_close.py:8658`, `tools/round_close.py:8795`, `tools/round_close.py:8874`, `tools/round_evidence.py:3028`, `tools/round_evidence.py:3181`, `tools/round_evidence.py:3199`, `tools/round_evidence.py:3230`, `tools/round_evidence.py:3344`, `tools/round_evidence.py:3361`, `tools/wave_driver.py:485`, `tools/wave_driver.py:972`, `tools/wave_driver.py:2576`, `tools/wave_driver.py:3705`, `tools/wave_driver.py:3723`, `tools/wave_driver.py:5312`, `tools/wave_driver.py:5332`, `tools/wave_driver.py:5396`, `tools/wave_driver.py:5537`, `tools/wave_driver.py:2888`, `tools/wave_driver.py:2916`, `tools/wave_driver.py:2979`; target: 0

The two lines above are the source cell and its value, verbatim. Re-run at the planning base, the reading prints the 57 sites (`plan/runs/base-op01.out`), 18 of them in `tools/round_close.py`. This card does not move it: the inline census counts names, and its target is IMPL-6's. This card's own movement is the routing reading over `tools/round_close.py`, which prints `routed 0 of 18` at the planning base and `routed 2 of 18` after IMPL-1.

#### What to do

1. **Route.** In `tools/round_close.py`, every census site whose body derives or compares one of the identity's five components, the delivery round, the budget cycle or the dispatch gets that derivation replaced by a module-qualified call to the owner. Keep the planning base's behaviour exactly: same refusals, same codes, same outputs. Where a site compares two attempts, the owner's comparison decides.
2. **Leave the rest.** A site that uses a census word in another sense keeps its code as it is. Examples are a report's supersession paragraph and a measurement correction's text. IMPL-6 classifies such a site with a reason read from its code, and the card's report row names each one with one sentence.
3. **Tests.** Put new tests in `tests/test_round_close_2.py`, beside the module's existing attempt tests, never in `tests/test_attempt_identity.py` (IMPL-1 creates it this round). Assert verdicts and refusal codes, never a refusal's whole text, because IMPL-14 appends a `Next:` tail to these texts later in this round.

Reuse: the owner's identity, comparison and delivery-round derivation (IMPL-1); `canonical_ref` of `tools/lifecycle_paths.py`.

A check your sandbox refuses is a pending check through `tools/writer_checks.py`, never a card failure.

#### Scope
- Files: `tools/round_close.py`, `tests/test_round_close_2.py`
- New files: none
- Dependencies: none
- `OP-01`'s other `Area` paths, left to sibling cards: `tools/round_evidence.py`, `tools/report_kit.py` and `tools/report_preflight.py` (IMPL-5); `tools/wave_driver.py` (IMPL-3); `tools/inner_redispatch.py` and `tools/codex_wave.py` (IMPL-4); `references/finding_guard.py` and `references/review-cycle-phase-contract.py` (IMPL-6); `review-cycle/SKILL.md` (IMPL-1).
- Whole-tree readers this change reaches, run by name at integration:
  - `tests.test_round_close_2`, whole;
  - `tests.test_round_close.LedgerInitTests` and the classes its diff touches;
  - `tests.test_repair_round_label_e2e` and `tests.test_repair_round_label_e2e_2`, each whole;
  - `tests.test_admission_parity_e2e_6`, whole;
  - `tests.test_lifecycle_path_census.LifecycleSinkCensusTests`.
  The OP-01 checkpoint runs `tests.test_round_close`, `tests.test_terminal_owner`, `tests.test_consumer_chain_e2e` and `tests.test_source_reports_correction_e2e` whole.

#### Definition of Done
- [ ] **Routed sites.** The routing reading over `tools/round_close.py` prints `routed N of 18` at this card's integration commit, where IMPL-1's integration prints `routed 2 of 18`. Every site whose body derives or compares an attempt's guide, execution feedback, reader supplement, context digest, attempted cards, delivery round or Source pair is among the N. Each unrouted site is named, with one sentence of reason, in the card's report row.
- [ ] **Behaviour unchanged.** `tests.test_round_close`, `tests.test_round_close_2`, `tests.test_repair_round_label_e2e`, `tests.test_repair_round_label_e2e_2` and `tests.test_admission_parity_e2e_6` pass with no existing assertion changed.
- [ ] **Readers pass.** The whole-tree readers named in Scope pass at the round's result commit.
- [ ] **Assertion style.** New tests compare exact values with `assertEqual`.
- [ ] **Lint and types.** `python3 -m ruff format --check` and `python3 -m ruff check` exit 0 over the card's files, and `python3 -m mypy` exits 0.
- [ ] Existing tests pass.
- [ ] New tests cover the change.
- [ ] Local gate block passes.

#### Edge cases
- A verification report naming an implementation report at a second spelling of the same path resolves to one attempt through the owner, as `canonical_ref` folds it at the planning base.
- A repair report that carries the previous round's `Delivery round` label still resumes as the next round (v155's shape): `tests.test_repair_round_label_e2e` stays green.
- A committed report superseding the same implementation attempt still consumes no further round: the same-attempt comparison decides it, through the owner.

#### Test scenarios
- **Unit:** `expected_previous_head` over a two-attempt chain returns the first attempt's verification head for the second attempt. Deriving the attempt from the report's minute stamp instead reddens it.
- **Integration:** `tests.test_admission_parity_e2e_6` (the operator-continued repair round) closes through resume. Routing `_continued_initial_attempt` through a comparison that ignores the attempted cards reddens it.

#### Dependencies
- Blocked by: IMPL-1
- Blocks: IMPL-6, IMPL-7

### IMPL-3: `tools/wave_driver.py`'s attempt sites route through the owner — reservations, the writer dispatch, the launch attempt, the attempt collections, earlier runs, evidence-only admission and the combined round cards call `attempt_identity`

**Source:** `docs/audits/operator-findings-20261203-1439-toolkit-repair.md#OP-01`
**Severity/Priority:** critical
**Workstream:** C — the wave_driver attempt sites
**Wave:** 2
**Reasoning tier:** high
**Requires:** isolated workspace
**Critical business path:** none — this repository's record declares no running application (`docs/plumbrule/critical-paths.md`)
**Test baseline:** `Ran 6627 tests in 768.9s across 168 modules (0 failed)`, `python3 tools/concurrent_test_run.py`, measured at `f204e94b89ddf1c012e4823b9a328f62be6e670a` on this host by the 16.12.67 release gate; the round's own integrated whole-tree run is its measurement. modules: `tests.test_wave_driver` 148.2 s (183 tests), `tests.test_wave_driver_2` 231.1 s (118 tests), `tests.test_wave_driver_routes` 24.4 s (19 tests). Read from `~/.local/state/plumbrule/gate-timings.jsonl` at `jobs` 18; the seconds figures are retained only to size the run.

#### Context

`tools/wave_driver.py` holds 12 of the 57 census sites, at planning-base line numbers:
- `_unspent_reservation` (485) and `writer_dispatch` (972);
- `_launch_attempt` (2576), `current_attempt` (2888), `attempts_at` (2916) and `unique_attempts` (2979);
- `evidence_only_admission` (3705) and `_attempt_writers` (3723);
- `same_attempt` (5312, routed by IMPL-1);
- `_attempt_collections` (5332), `_attempt_earlier_runs` (5396) and `_combined_round_cards` (5537).

Some of them read a Workflow launch number. E-04 names it a record, not an attempt, so IMPL-6 classifies those reads. v138 and v163 each fixed one of these points.

#### Reading at guide time

`docs/audits/operator-findings-20261203-1439-toolkit-repair.md#OP-01` — Read how: `python3 -c "import ast,sys,importlib.util as u;from pathlib import Path;sys.path.insert(0,'.');S='tests.test_attempt_identity_census';M=__import__(S,fromlist=['x']) if u.find_spec(S) else None;F=getattr(M,'attempt_identity_census',None);W=('attempt','dispatch','cycle_identit','reservation','reserved','successor','superseded');R={'tools/report_kit.py':('generate',),'tools/round_close.py':('_guide_links','expected_previous_head'),'tools/round_evidence.py':('repair_preflight',),'tools/inner_redispatch.py':('_feedback_source','admit','amend'),'tools/report_preflight.py':('chain_head_errors',),'tools/wave_driver.py':('evidence_only_admission','_combined_round_cards')};O={'tools/attempt_identity.py':0,'tools/lifecycle_gate_dispatch.py':0,'tools/codex_thread.py':('protected_dispatch_prompt',),'tools/protected_runtime_record.py':('dispatch_binding_status','_dispatch_binding_errors'),'tools/wave_driver.py':('publish_bound_dispatch','publish_agy_dispatch'),'tools/round_close.py':('_refuse_successor_guide','dispatcher_forwards_capture_owner'),'references/scratch_workspace.py':('allocation_attempted',)};T=[(p.as_posix(),ast.parse(p.read_text(encoding='utf-8'))) for p in sorted([*Path().glob('tools/*.py'),*Path().glob('references/*.py')])];L=F(Path('.')) if F else [k+':'+str(n.lineno) for k,t in T for n in ast.walk(t) if isinstance(n,(ast.FunctionDef,ast.AsyncFunctionDef)) and (any(w in n.name for w in W) or n.name in R.get(k,())) and not (k in O and (O[k]==0 or n.name in O[k]))];print(chr(10).join(L))"` — from the toolkit root; proxy: a function name holding `attempt`, `dispatch`, `cycle_identit`, `reservation`, `reserved`, `successor` or `superseded`, or one of twelve functions named by reading, stands in for "derives or compares an attempt's identity" until the census module replaces it; negative control: `dispatch_plan` of `tools/lifecycle_gate_dispatch.py`, a commit plan that uses the word in another sense → not printed (E-20). Positive control: a stand-in `tests/test_attempt_identity_census.py` whose `attempt_identity_census` returns `[]` → no output (E-20)

Value at emission: 57 instances: `references/finding_guard.py:2002`, `references/finding_guard.py:2705`, `references/finding_guard.py:2755`, `references/finding_guard.py:5167`, `references/review-cycle-phase-contract.py:2470`, `references/review-cycle-phase-contract.py:5092`, `tools/codex_wave.py:264`, `tools/inner_redispatch.py:396`, `tools/inner_redispatch.py:672`, `tools/inner_redispatch.py:696`, `tools/inner_redispatch.py:743`, `tools/inner_redispatch.py:790`, `tools/inner_redispatch.py:834`, `tools/inner_redispatch.py:1071`, `tools/inner_redispatch.py:1242`, `tools/inner_redispatch.py:1648`, `tools/inner_redispatch.py:1682`, `tools/inner_redispatch.py:449`, `tools/report_kit.py:310`, `tools/report_preflight.py:1502`, `tools/report_preflight.py:2899`, `tools/round_close.py:3061`, `tools/round_close.py:5374`, `tools/round_close.py:5392`, `tools/round_close.py:5413`, `tools/round_close.py:5639`, `tools/round_close.py:5728`, `tools/round_close.py:5754`, `tools/round_close.py:5796`, `tools/round_close.py:5811`, `tools/round_close.py:6148`, `tools/round_close.py:6218`, `tools/round_close.py:6321`, `tools/round_close.py:8301`, `tools/round_close.py:8543`, `tools/round_close.py:8623`, `tools/round_close.py:8658`, `tools/round_close.py:8795`, `tools/round_close.py:8874`, `tools/round_evidence.py:3028`, `tools/round_evidence.py:3181`, `tools/round_evidence.py:3199`, `tools/round_evidence.py:3230`, `tools/round_evidence.py:3344`, `tools/round_evidence.py:3361`, `tools/wave_driver.py:485`, `tools/wave_driver.py:972`, `tools/wave_driver.py:2576`, `tools/wave_driver.py:3705`, `tools/wave_driver.py:3723`, `tools/wave_driver.py:5312`, `tools/wave_driver.py:5332`, `tools/wave_driver.py:5396`, `tools/wave_driver.py:5537`, `tools/wave_driver.py:2888`, `tools/wave_driver.py:2916`, `tools/wave_driver.py:2979`; target: 0

The two lines above are the source cell and its value, verbatim. Re-run at the planning base, the reading prints the 57 sites (`plan/runs/base-op01.out`), 12 of them in `tools/wave_driver.py`. This card does not move it; its target is IMPL-6's. This card's own movement is the routing reading over `tools/wave_driver.py`, which prints `routed 0 of 12` at the planning base and `routed 1 of 12` after IMPL-1.

#### What to do

1. **Route.** In `tools/wave_driver.py`, every census site whose body derives or compares one of the identity's five components, the delivery round, the budget cycle or the dispatch calls the owner, module-qualified, for that derivation. Keep the planning base's behaviour: same refusals, same codes, same records written.
2. **Leave the rest.** A site that numbers a Workflow launch or a run keeps its code. It names a record (E-04), IMPL-6 classifies it, and the card's report row names it with one sentence.
3. **Tests.** Put new tests in `tests/test_wave_driver_2.py`, never in `tests/test_attempt_identity.py`. Assert verdicts and refusal codes, because IMPL-16 appends a `Next:` tail to these texts later in this round.

Reuse: the owner (IMPL-1); the context comparison IMPL-1 delegates to (`same_attempt`).

A check your sandbox refuses is a pending check through `tools/writer_checks.py`, never a card failure.

#### Scope
- Files: `tools/wave_driver.py`, `tests/test_wave_driver_2.py`
- New files: none
- Dependencies: none
- `OP-01`'s other `Area` paths, left to sibling cards: `tools/round_close.py` (IMPL-2); `tools/inner_redispatch.py` and `tools/codex_wave.py` (IMPL-4); `tools/round_evidence.py`, `tools/report_kit.py` and `tools/report_preflight.py` (IMPL-5); `references/finding_guard.py` and `references/review-cycle-phase-contract.py` (IMPL-6); `review-cycle/SKILL.md` (IMPL-1).
- Whole-tree readers this change reaches, run by name at integration:
  - `tests.test_wave_driver_2`, whole;
  - `tests.test_wave_driver_routes`, whole;
  - `tests.test_attempt_context_identity_e2e`, whole;
  - `tests.test_admission_parity_e2e_4`, whole;
  - `tests.test_lifecycle_path_census.LifecycleSinkCensusTests`.
  The OP-01 checkpoint runs `tests.test_wave_driver`, `tests.test_codex_wave` and `tests.test_delivery_flow_e2e` whole.

#### Definition of Done
- [ ] **Routed sites.** The routing reading over `tools/wave_driver.py` prints `routed N of 12` at this card's integration commit, where IMPL-1's integration prints `routed 1 of 12`. Every site whose body derives or compares an attempt's context digest, attempted cards, reservation or dispatch is among the N. Each unrouted site is named, with its reason, in the card's report row.
- [ ] **Behaviour unchanged.** `tests.test_wave_driver`, `tests.test_wave_driver_2`, `tests.test_wave_driver_routes`, `tests.test_attempt_context_identity_e2e` and `tests.test_admission_parity_e2e_4` pass with no existing assertion changed.
- [ ] **Readers pass.** The whole-tree readers named in Scope pass at the round's result commit.
- [ ] **Assertion style.** New tests compare exact values with `assertEqual`.
- [ ] **Lint and types.** `python3 -m ruff format --check` and `python3 -m ruff check` exit 0 over the card's files, and `python3 -m mypy` exits 0.
- [ ] Existing tests pass.
- [ ] New tests cover the change.
- [ ] Local gate block passes.

#### Edge cases
- One repair attempt prepared as overlapping batches still reaches `launch-verify` (v138's shape): the attempt's waves compare through the owner, not through a launch number.
- One attempt's waves naming one repair-preflight result at two paths are one attempt, and two contexts of different content still refuse, naming both digests (v163).
- `evidence_only_admission` keeps reading the context's `launch_admitted` and `inputs.evidence_only` from its content, never from its path.

#### Test scenarios
- **Unit:** `_attempt_collections` for two waves of one attempt, whose contexts sit at two paths with equal content, returns both waves' collections. Comparing by resolved path instead reddens it.
- **Integration:** `tests.test_attempt_context_identity_e2e` admits the two-path attempt in both layouts, and its other-content control still refuses.

#### Dependencies
- Blocked by: IMPL-1
- Blocks: IMPL-6, IMPL-7

### IMPL-4: `tools/inner_redispatch.py`'s and `tools/codex_wave.py`'s attempt sites route through the owner — the pending attempt, the attempt feedback, `amend`, `admit`, the reservation commit and read, and the Codex reservation check call `attempt_identity`

**Source:** `docs/audits/operator-findings-20261203-1439-toolkit-repair.md#OP-01`
**Severity/Priority:** critical
**Workstream:** D — the reservation and budget-cycle sites
**Wave:** 2
**Reasoning tier:** high
**Requires:** isolated workspace
**Critical business path:** none — this repository's record declares no running application (`docs/plumbrule/critical-paths.md`)
**Test baseline:** `Ran 6627 tests in 768.9s across 168 modules (0 failed)`, `python3 tools/concurrent_test_run.py`, measured at `f204e94b89ddf1c012e4823b9a328f62be6e670a` on this host by the 16.12.67 release gate; the round's own integrated whole-tree run is its measurement. modules: `tests.test_inner_redispatch` 54.8 s (84 tests), `tests.test_codex_wave` 83.8 s (75 tests), `tests.test_admission_parity_e2e_5` 545.4 s (8 tests). Read from `~/.local/state/plumbrule/gate-timings.jsonl` at `jobs` 18; the seconds figures are retained only to size the run.

#### Context

`tools/inner_redispatch.py` holds 11 census sites and `tools/codex_wave.py` one, at planning-base line numbers:
- `_calls_carry_dispatch` (396) and `workflow_may_carry_dispatch` (449);
- `cycle_identity_error` (672) and `replay_cycle_identities` (696), both routed by IMPL-1;
- `_pending_attempt` (743), `_attempt_feedback` (790), `amend` (834) and `_feedback_source` (1071);
- `admit` (1242), `_commit_reservation` (1648) and `reserved_at` (1682);
- `codex_wave._require_reservation` (264).

They read the ledger's `(guide, feedback)` rows, which carry consecutive cycles, and the dispatch reservations. abdiag's third wave of one attempt tried cycles 1, then 3, and passed with 2 (E-04, E-16).

#### Reading at guide time

`docs/audits/operator-findings-20261203-1439-toolkit-repair.md#OP-01` — Read how: `python3 -c "import ast,sys,importlib.util as u;from pathlib import Path;sys.path.insert(0,'.');S='tests.test_attempt_identity_census';M=__import__(S,fromlist=['x']) if u.find_spec(S) else None;F=getattr(M,'attempt_identity_census',None);W=('attempt','dispatch','cycle_identit','reservation','reserved','successor','superseded');R={'tools/report_kit.py':('generate',),'tools/round_close.py':('_guide_links','expected_previous_head'),'tools/round_evidence.py':('repair_preflight',),'tools/inner_redispatch.py':('_feedback_source','admit','amend'),'tools/report_preflight.py':('chain_head_errors',),'tools/wave_driver.py':('evidence_only_admission','_combined_round_cards')};O={'tools/attempt_identity.py':0,'tools/lifecycle_gate_dispatch.py':0,'tools/codex_thread.py':('protected_dispatch_prompt',),'tools/protected_runtime_record.py':('dispatch_binding_status','_dispatch_binding_errors'),'tools/wave_driver.py':('publish_bound_dispatch','publish_agy_dispatch'),'tools/round_close.py':('_refuse_successor_guide','dispatcher_forwards_capture_owner'),'references/scratch_workspace.py':('allocation_attempted',)};T=[(p.as_posix(),ast.parse(p.read_text(encoding='utf-8'))) for p in sorted([*Path().glob('tools/*.py'),*Path().glob('references/*.py')])];L=F(Path('.')) if F else [k+':'+str(n.lineno) for k,t in T for n in ast.walk(t) if isinstance(n,(ast.FunctionDef,ast.AsyncFunctionDef)) and (any(w in n.name for w in W) or n.name in R.get(k,())) and not (k in O and (O[k]==0 or n.name in O[k]))];print(chr(10).join(L))"` — from the toolkit root; proxy: a function name holding `attempt`, `dispatch`, `cycle_identit`, `reservation`, `reserved`, `successor` or `superseded`, or one of twelve functions named by reading, stands in for "derives or compares an attempt's identity" until the census module replaces it; negative control: `dispatch_plan` of `tools/lifecycle_gate_dispatch.py`, a commit plan that uses the word in another sense → not printed (E-20). Positive control: a stand-in `tests/test_attempt_identity_census.py` whose `attempt_identity_census` returns `[]` → no output (E-20)

Value at emission: 57 instances: `references/finding_guard.py:2002`, `references/finding_guard.py:2705`, `references/finding_guard.py:2755`, `references/finding_guard.py:5167`, `references/review-cycle-phase-contract.py:2470`, `references/review-cycle-phase-contract.py:5092`, `tools/codex_wave.py:264`, `tools/inner_redispatch.py:396`, `tools/inner_redispatch.py:672`, `tools/inner_redispatch.py:696`, `tools/inner_redispatch.py:743`, `tools/inner_redispatch.py:790`, `tools/inner_redispatch.py:834`, `tools/inner_redispatch.py:1071`, `tools/inner_redispatch.py:1242`, `tools/inner_redispatch.py:1648`, `tools/inner_redispatch.py:1682`, `tools/inner_redispatch.py:449`, `tools/report_kit.py:310`, `tools/report_preflight.py:1502`, `tools/report_preflight.py:2899`, `tools/round_close.py:3061`, `tools/round_close.py:5374`, `tools/round_close.py:5392`, `tools/round_close.py:5413`, `tools/round_close.py:5639`, `tools/round_close.py:5728`, `tools/round_close.py:5754`, `tools/round_close.py:5796`, `tools/round_close.py:5811`, `tools/round_close.py:6148`, `tools/round_close.py:6218`, `tools/round_close.py:6321`, `tools/round_close.py:8301`, `tools/round_close.py:8543`, `tools/round_close.py:8623`, `tools/round_close.py:8658`, `tools/round_close.py:8795`, `tools/round_close.py:8874`, `tools/round_evidence.py:3028`, `tools/round_evidence.py:3181`, `tools/round_evidence.py:3199`, `tools/round_evidence.py:3230`, `tools/round_evidence.py:3344`, `tools/round_evidence.py:3361`, `tools/wave_driver.py:485`, `tools/wave_driver.py:972`, `tools/wave_driver.py:2576`, `tools/wave_driver.py:3705`, `tools/wave_driver.py:3723`, `tools/wave_driver.py:5312`, `tools/wave_driver.py:5332`, `tools/wave_driver.py:5396`, `tools/wave_driver.py:5537`, `tools/wave_driver.py:2888`, `tools/wave_driver.py:2916`, `tools/wave_driver.py:2979`; target: 0

The two lines above are the source cell and its value, verbatim. Re-run at the planning base, the reading prints the 57 sites (`plan/runs/base-op01.out`), 12 of them in these two files. This card does not move it; its target is IMPL-6's. This card's own movement is the routing reading over `tools/inner_redispatch.py tools/codex_wave.py`, which prints `routed 0 of 12` at the planning base and `routed 2 of 12` after IMPL-1.

#### What to do

1. **Route.** In `tools/inner_redispatch.py` and `tools/codex_wave.py`, every census site whose body derives the `(guide, feedback)` pair, the cycle a row reserves, or the dispatch one launch admits calls the owner, module-qualified, for it. `admit` and `amend` keep their ledger writes, their refusals and their order; only the identity they compute comes from the owner.
2. **Leave the rest.** `_calls_carry_dispatch` and `workflow_may_carry_dispatch` read whether a Workflow script carries a dispatch binding. If their bodies derive no attempt identity, they keep their code, IMPL-6 classifies them, and the card's report row names them with their reasons.
3. **Keep the name.** `cycle_identity_error(kind, cycle, used, effective)` keeps its name and signature. OP-07's reading and IMPL-17 call it by name.
4. **Tests.** Put new tests in `tests/test_inner_redispatch.py` and `tests/test_codex_wave.py`, never in `tests/test_attempt_identity.py`. Assert verdicts and refusal codes, because IMPL-17 appends a `Next:` tail to these texts later in this round.

Reuse: the owner's budget-cycle derivation (IMPL-1); the ledger readers `_rows` and `_amendments` as they are.

A check your sandbox refuses is a pending check through `tools/writer_checks.py`, never a card failure.

#### Scope
- Files: `tools/inner_redispatch.py`, `tools/codex_wave.py`, `tests/test_inner_redispatch.py`, `tests/test_codex_wave.py`
- New files: none
- Dependencies: none
- `OP-01`'s other `Area` paths, left to sibling cards: `tools/round_close.py` (IMPL-2); `tools/wave_driver.py` (IMPL-3); `tools/round_evidence.py`, `tools/report_kit.py` and `tools/report_preflight.py` (IMPL-5); `references/finding_guard.py` and `references/review-cycle-phase-contract.py` (IMPL-6); `review-cycle/SKILL.md` (IMPL-1).
- Whole-tree readers this change reaches, run by name at integration:
  - `tests.test_inner_redispatch`, whole;
  - `tests.test_codex_wave`, whole;
  - `tests.test_admission_parity_e2e_5`, whole;
  - `tests.test_lifecycle_path_census.LifecycleSinkCensusTests`.

#### Definition of Done
- [ ] **Routed sites.** The routing reading over `tools/inner_redispatch.py tools/codex_wave.py` prints `routed N of 12` at this card's integration commit, where IMPL-1's integration prints `routed 2 of 12`. Every site whose body derives the `(guide, feedback)` pair, a reserved cycle or a dispatch is among the N. Each unrouted site is named, with its reason, in the card's report row.
- [ ] **Behaviour unchanged.** The cycle rule's eight cases of `plan/runs/base-cycle-rule.out` return the same verdicts at this card's integration commit. `tests.test_inner_redispatch`, `tests.test_codex_wave` and `tests.test_admission_parity_e2e_5` pass with no existing assertion changed.
- [ ] **Readers pass.** The whole-tree readers named in Scope pass at the round's result commit.
- [ ] **Assertion style.** New tests compare exact values with `assertEqual`.
- [ ] **Lint and types.** `python3 -m ruff format --check` and `python3 -m ruff check` exit 0 over the card's files, and `python3 -m mypy` exits 0.
- [ ] Existing tests pass.
- [ ] New tests cover the change.
- [ ] Local gate block passes.

#### Edge cases
- Every wave of one attempt reserves that attempt's cycle, and the next attempt of the same pair takes the next integer, exactly as `replay_cycle_identities` admits at the planning base.
- An operator grant raises the effective limit and never the numbering: a grant row leaves `used` unchanged.
- A reservation row whose guide is spelled at a second path of the same artifact reserves the same pair (`canonical_ref`).

#### Test scenarios
- **Unit:** `admit` for three waves of one repair attempt at cycle 2 reserves three rows of cycle 2. Deriving the cycle from the wave number reddens the third.
- **Integration:** `tests.test_admission_parity_e2e_5`'s repair-round points read the oracle's admission through the owner, and its below-floor round still closes through resume.

#### Dependencies
- Blocked by: IMPL-1
- Blocks: IMPL-6, IMPL-7

### IMPL-5: `tools/round_evidence.py`'s, `tools/report_kit.py`'s and `tools/report_preflight.py`'s attempt sites route through the owner — `repair-preflight`, the oracle's dispatch reading, the repair dispatch context, report-kit's attempt selection and the chain-head reading call `attempt_identity`

**Source:** `docs/audits/operator-findings-20261203-1439-toolkit-repair.md#OP-01`
**Severity/Priority:** critical
**Workstream:** E — the preflight, report-kit and chain-head sites
**Wave:** 2
**Reasoning tier:** high
**Requires:** isolated workspace
**Critical business path:** none — this repository's record declares no running application (`docs/plumbrule/critical-paths.md`)
**Test baseline:** `Ran 6627 tests in 768.9s across 168 modules (0 failed)`, `python3 tools/concurrent_test_run.py`, measured at `f204e94b89ddf1c012e4823b9a328f62be6e670a` on this host by the 16.12.67 release gate; the round's own integrated whole-tree run is its measurement. modules: `tests.test_round_evidence` 142.8 s (235 tests), `tests.test_report_kit` 1.2 s (15 tests), `tests.test_report_preflight` 51.2 s (74 tests). Read from `~/.local/state/plumbrule/gate-timings.jsonl` at `jobs` 18; the seconds figures are retained only to size the run.

#### Context

These three files hold nine census sites, at planning-base line numbers:
- `round_evidence.repair_preflight` (3028), `_attempt_refs` (3181), `_oracle_dispatch_reading` (3199), `oracle_attempt_errors` (3230), `attempt_context_digest` (3344, routed by IMPL-1) and `repair_dispatch_context` (3361);
- `report_kit.generate` (310);
- `report_preflight.chain_head_errors` (1502) and `attempt_base_commit` (2899).

v163 found report-kit's `generate` comparing an attempt context by resolved path.

#### Reading at guide time

`docs/audits/operator-findings-20261203-1439-toolkit-repair.md#OP-01` — Read how: `python3 -c "import ast,sys,importlib.util as u;from pathlib import Path;sys.path.insert(0,'.');S='tests.test_attempt_identity_census';M=__import__(S,fromlist=['x']) if u.find_spec(S) else None;F=getattr(M,'attempt_identity_census',None);W=('attempt','dispatch','cycle_identit','reservation','reserved','successor','superseded');R={'tools/report_kit.py':('generate',),'tools/round_close.py':('_guide_links','expected_previous_head'),'tools/round_evidence.py':('repair_preflight',),'tools/inner_redispatch.py':('_feedback_source','admit','amend'),'tools/report_preflight.py':('chain_head_errors',),'tools/wave_driver.py':('evidence_only_admission','_combined_round_cards')};O={'tools/attempt_identity.py':0,'tools/lifecycle_gate_dispatch.py':0,'tools/codex_thread.py':('protected_dispatch_prompt',),'tools/protected_runtime_record.py':('dispatch_binding_status','_dispatch_binding_errors'),'tools/wave_driver.py':('publish_bound_dispatch','publish_agy_dispatch'),'tools/round_close.py':('_refuse_successor_guide','dispatcher_forwards_capture_owner'),'references/scratch_workspace.py':('allocation_attempted',)};T=[(p.as_posix(),ast.parse(p.read_text(encoding='utf-8'))) for p in sorted([*Path().glob('tools/*.py'),*Path().glob('references/*.py')])];L=F(Path('.')) if F else [k+':'+str(n.lineno) for k,t in T for n in ast.walk(t) if isinstance(n,(ast.FunctionDef,ast.AsyncFunctionDef)) and (any(w in n.name for w in W) or n.name in R.get(k,())) and not (k in O and (O[k]==0 or n.name in O[k]))];print(chr(10).join(L))"` — from the toolkit root; proxy: a function name holding `attempt`, `dispatch`, `cycle_identit`, `reservation`, `reserved`, `successor` or `superseded`, or one of twelve functions named by reading, stands in for "derives or compares an attempt's identity" until the census module replaces it; negative control: `dispatch_plan` of `tools/lifecycle_gate_dispatch.py`, a commit plan that uses the word in another sense → not printed (E-20). Positive control: a stand-in `tests/test_attempt_identity_census.py` whose `attempt_identity_census` returns `[]` → no output (E-20)

Value at emission: 57 instances: `references/finding_guard.py:2002`, `references/finding_guard.py:2705`, `references/finding_guard.py:2755`, `references/finding_guard.py:5167`, `references/review-cycle-phase-contract.py:2470`, `references/review-cycle-phase-contract.py:5092`, `tools/codex_wave.py:264`, `tools/inner_redispatch.py:396`, `tools/inner_redispatch.py:672`, `tools/inner_redispatch.py:696`, `tools/inner_redispatch.py:743`, `tools/inner_redispatch.py:790`, `tools/inner_redispatch.py:834`, `tools/inner_redispatch.py:1071`, `tools/inner_redispatch.py:1242`, `tools/inner_redispatch.py:1648`, `tools/inner_redispatch.py:1682`, `tools/inner_redispatch.py:449`, `tools/report_kit.py:310`, `tools/report_preflight.py:1502`, `tools/report_preflight.py:2899`, `tools/round_close.py:3061`, `tools/round_close.py:5374`, `tools/round_close.py:5392`, `tools/round_close.py:5413`, `tools/round_close.py:5639`, `tools/round_close.py:5728`, `tools/round_close.py:5754`, `tools/round_close.py:5796`, `tools/round_close.py:5811`, `tools/round_close.py:6148`, `tools/round_close.py:6218`, `tools/round_close.py:6321`, `tools/round_close.py:8301`, `tools/round_close.py:8543`, `tools/round_close.py:8623`, `tools/round_close.py:8658`, `tools/round_close.py:8795`, `tools/round_close.py:8874`, `tools/round_evidence.py:3028`, `tools/round_evidence.py:3181`, `tools/round_evidence.py:3199`, `tools/round_evidence.py:3230`, `tools/round_evidence.py:3344`, `tools/round_evidence.py:3361`, `tools/wave_driver.py:485`, `tools/wave_driver.py:972`, `tools/wave_driver.py:2576`, `tools/wave_driver.py:3705`, `tools/wave_driver.py:3723`, `tools/wave_driver.py:5312`, `tools/wave_driver.py:5332`, `tools/wave_driver.py:5396`, `tools/wave_driver.py:5537`, `tools/wave_driver.py:2888`, `tools/wave_driver.py:2916`, `tools/wave_driver.py:2979`; target: 0

The two lines above are the source cell and its value, verbatim. Re-run at the planning base, the reading prints the 57 sites (`plan/runs/base-op01.out`), nine of them in these three files. This card does not move it; its target is IMPL-6's. This card's own movement is the routing reading over `tools/round_evidence.py tools/report_kit.py tools/report_preflight.py`, which prints `routed 0 of 9` at the planning base and `routed 1 of 9` after IMPL-1.

#### What to do

1. **Route.** In `tools/round_evidence.py`, `tools/report_kit.py` and `tools/report_preflight.py`, every census site whose body derives or compares an attempt's identity calls the owner, module-qualified, for it. The sites are `repair-preflight`'s attempt, the dispatch context, report-kit's attempt selection, the chain head and the attempt's base commit. Behaviour stays the planning base's.
2. **Leave the rest.** A site that reads only the oracle's admission keeps calling the oracle. The owner calls the oracle too, so IMPL-6 classifies that site, and the card's report row names it with its reason.
3. **Tests.** Put new tests in `tests/test_round_evidence.py`, `tests/test_report_kit.py` and `tests/test_report_preflight.py`, never in `tests/test_attempt_identity.py`. Assert verdicts and refusal codes, because IMPL-15 and IMPL-17 append `Next:` tails to these texts later in this round.

Reuse: the owner's context digest and identity (IMPL-1); `chain_head_errors`' committed-verification reading as it is.

A check your sandbox refuses is a pending check through `tools/writer_checks.py`, never a card failure.

#### Scope
- Files: `tools/round_evidence.py`, `tools/report_kit.py`, `tools/report_preflight.py`, `tests/test_round_evidence.py`, `tests/test_report_kit.py`, `tests/test_report_preflight.py`
- New files: none
- Dependencies: none
- `OP-01`'s other `Area` paths, left to sibling cards: `tools/round_close.py` (IMPL-2); `tools/wave_driver.py` (IMPL-3); `tools/inner_redispatch.py` and `tools/codex_wave.py` (IMPL-4); `references/finding_guard.py` and `references/review-cycle-phase-contract.py` (IMPL-6); `review-cycle/SKILL.md` (IMPL-1).
- Whole-tree readers this change reaches, run by name at integration:
  - `tests.test_report_kit`, whole;
  - `tests.test_report_preflight`, whole;
  - `tests.test_round_evidence`, the classes its diff touches;
  - `tests.test_attempt_context_identity_e2e`, whole;
  - `tests.test_lifecycle_path_census.LifecycleSinkCensusTests`;
  - `tests.test_admission_parity_census`, whole.
  The OP-01 checkpoint runs `tests.test_round_evidence` whole.

#### Definition of Done
- [ ] **Routed sites.** The routing reading over `tools/round_evidence.py tools/report_kit.py tools/report_preflight.py` prints `routed N of 9` at this card's integration commit, where IMPL-1's integration prints `routed 1 of 9`. Every site whose body derives or compares an attempt's context, attempted cards or chain-head attempt is among the N. Each unrouted site is named, with its reason, in the card's report row.
- [ ] **Behaviour unchanged.** `tests.test_round_evidence`, `tests.test_report_kit`, `tests.test_report_preflight` and `tests.test_attempt_context_identity_e2e` pass with no existing assertion changed.
- [ ] **Readers pass.** The whole-tree readers named in Scope pass at the round's result commit.
- [ ] **Assertion style.** New tests compare exact values with `assertEqual`.
- [ ] **Lint and types.** `python3 -m ruff format --check` and `python3 -m ruff check` exit 0 over the card's files, and `python3 -m mypy` exits 0.
- [ ] Existing tests pass.
- [ ] New tests cover the change.
- [ ] Local gate block passes.

#### Edge cases
- report-kit given two waves of one attempt, whose contexts sit at two paths with one content, builds one report (v163).
- `chain_head_errors` still refuses a forked chain and an attempt the chain moved past, naming both, exactly as at the planning base.
- `repair-preflight` at a later head of the same attempt returns the same identity as at its first wave.

#### Test scenarios
- **Unit:** `report_kit.generate` given a context path that differs from another wave's, with equal content, selects one attempt. Comparing resolved paths reddens it.
- **Integration:** `tests.test_attempt_context_identity_e2e`'s report-kit and launch-verify steps admit the two-path attempt in both layouts.

#### Dependencies
- Blocked by: IMPL-1
- Blocks: IMPL-6, IMPL-7

### IMPL-6: the attempt-identity census — `tests/test_attempt_identity_census.py`'s `attempt_identity_census(root)` returns every site outside the owner that derives or compares an attempt's identity and neither calls the owner nor carries a classified reason, and refuses a stale key

**Source:** `docs/audits/operator-findings-20261203-1439-toolkit-repair.md#OP-01`
**Severity/Priority:** critical
**Workstream:** F — the attempt-identity census
**Wave:** 3
**Reasoning tier:** standard
**Requires:** isolated workspace
**Critical business path:** none — this repository's record declares no running application (`docs/plumbrule/critical-paths.md`)
**Test baseline:** `Ran 6627 tests in 768.9s across 168 modules (0 failed)`, `python3 tools/concurrent_test_run.py`, measured at `f204e94b89ddf1c012e4823b9a328f62be6e670a` on this host by the 16.12.67 release gate; the round's own integrated whole-tree run is its measurement. modules: `tests.test_lifecycle_path_census` 1.5 s (8 tests), `tests.test_admission_parity_census` 0.8 s (3 tests). Read from `~/.local/state/plumbrule/gate-timings.jsonl` at `jobs` 18; the seconds figures are retained only to size the run.

#### Context

After wave 2, every census site either calls the owner or keeps its code, with a reason named in its card's report row; this card reads each reason again from the code itself, because the report is written after the last wave. The folded-path class got this same shape in 16.12.57: one owner, and a census with a classified-exception table whose census returns unclassified sites as `path:line` (E-21). That class has had no consumer report since (E-04).

The sites outside the tools:
- `references/finding_guard.py`: `_parse_attempted_card_subset`, `_attempted_card_set_errors`, `effective_attempted_cards` and `_attempted_subset_errors`;
- `references/review-cycle-phase-contract.py`: `_normalise_frozen_predecessor_attempt` and `begin_implementation_attempt`.

Both modules import only the standard library, and the owner calls them.

#### Reading at guide time

`docs/audits/operator-findings-20261203-1439-toolkit-repair.md#OP-01` — Read how: `python3 -c "import ast,sys,importlib.util as u;from pathlib import Path;sys.path.insert(0,'.');S='tests.test_attempt_identity_census';M=__import__(S,fromlist=['x']) if u.find_spec(S) else None;F=getattr(M,'attempt_identity_census',None);W=('attempt','dispatch','cycle_identit','reservation','reserved','successor','superseded');R={'tools/report_kit.py':('generate',),'tools/round_close.py':('_guide_links','expected_previous_head'),'tools/round_evidence.py':('repair_preflight',),'tools/inner_redispatch.py':('_feedback_source','admit','amend'),'tools/report_preflight.py':('chain_head_errors',),'tools/wave_driver.py':('evidence_only_admission','_combined_round_cards')};O={'tools/attempt_identity.py':0,'tools/lifecycle_gate_dispatch.py':0,'tools/codex_thread.py':('protected_dispatch_prompt',),'tools/protected_runtime_record.py':('dispatch_binding_status','_dispatch_binding_errors'),'tools/wave_driver.py':('publish_bound_dispatch','publish_agy_dispatch'),'tools/round_close.py':('_refuse_successor_guide','dispatcher_forwards_capture_owner'),'references/scratch_workspace.py':('allocation_attempted',)};T=[(p.as_posix(),ast.parse(p.read_text(encoding='utf-8'))) for p in sorted([*Path().glob('tools/*.py'),*Path().glob('references/*.py')])];L=F(Path('.')) if F else [k+':'+str(n.lineno) for k,t in T for n in ast.walk(t) if isinstance(n,(ast.FunctionDef,ast.AsyncFunctionDef)) and (any(w in n.name for w in W) or n.name in R.get(k,())) and not (k in O and (O[k]==0 or n.name in O[k]))];print(chr(10).join(L))"` — from the toolkit root; proxy: a function name holding `attempt`, `dispatch`, `cycle_identit`, `reservation`, `reserved`, `successor` or `superseded`, or one of twelve functions named by reading, stands in for "derives or compares an attempt's identity" until the census module replaces it; negative control: `dispatch_plan` of `tools/lifecycle_gate_dispatch.py`, a commit plan that uses the word in another sense → not printed (E-20). Positive control: a stand-in `tests/test_attempt_identity_census.py` whose `attempt_identity_census` returns `[]` → no output (E-20)

Value at emission: 57 instances: `references/finding_guard.py:2002`, `references/finding_guard.py:2705`, `references/finding_guard.py:2755`, `references/finding_guard.py:5167`, `references/review-cycle-phase-contract.py:2470`, `references/review-cycle-phase-contract.py:5092`, `tools/codex_wave.py:264`, `tools/inner_redispatch.py:396`, `tools/inner_redispatch.py:672`, `tools/inner_redispatch.py:696`, `tools/inner_redispatch.py:743`, `tools/inner_redispatch.py:790`, `tools/inner_redispatch.py:834`, `tools/inner_redispatch.py:1071`, `tools/inner_redispatch.py:1242`, `tools/inner_redispatch.py:1648`, `tools/inner_redispatch.py:1682`, `tools/inner_redispatch.py:449`, `tools/report_kit.py:310`, `tools/report_preflight.py:1502`, `tools/report_preflight.py:2899`, `tools/round_close.py:3061`, `tools/round_close.py:5374`, `tools/round_close.py:5392`, `tools/round_close.py:5413`, `tools/round_close.py:5639`, `tools/round_close.py:5728`, `tools/round_close.py:5754`, `tools/round_close.py:5796`, `tools/round_close.py:5811`, `tools/round_close.py:6148`, `tools/round_close.py:6218`, `tools/round_close.py:6321`, `tools/round_close.py:8301`, `tools/round_close.py:8543`, `tools/round_close.py:8623`, `tools/round_close.py:8658`, `tools/round_close.py:8795`, `tools/round_close.py:8874`, `tools/round_evidence.py:3028`, `tools/round_evidence.py:3181`, `tools/round_evidence.py:3199`, `tools/round_evidence.py:3230`, `tools/round_evidence.py:3344`, `tools/round_evidence.py:3361`, `tools/wave_driver.py:485`, `tools/wave_driver.py:972`, `tools/wave_driver.py:2576`, `tools/wave_driver.py:3705`, `tools/wave_driver.py:3723`, `tools/wave_driver.py:5312`, `tools/wave_driver.py:5332`, `tools/wave_driver.py:5396`, `tools/wave_driver.py:5537`, `tools/wave_driver.py:2888`, `tools/wave_driver.py:2916`, `tools/wave_driver.py:2979`; target: 0

The two lines above are the source cell and its value, verbatim. Re-run at the planning base, the reading prints the 57 sites (`plan/runs/base-op01.out`). Once this card's `tests.test_attempt_identity_census` exists, the same command reads `attempt_identity_census` instead of its inline census. This card moves the reading to its target, nothing printed. The source's positive control, a stand-in census returning `[]`, also prints nothing, so this card's own self-tests carry the claim that the census finds what it should.

#### What to do

1. **The census.** Create `tests/test_attempt_identity_census.py` on the shape stated in `tests/test_lifecycle_path_census.py`. `attempt_identity_census(root) -> list[str]` returns, as `path:line`, every site outside `tools/attempt_identity.py` that derives or compares a delivery attempt's identity and neither calls the owner nor is classified.
2. **The population.** Take at least the source's inline census over `tools/*.py` and `references/*.py`: the seven name words, the twelve functions named by reading, minus the eleven used in another sense, as `OP-01`'s reading spells them. A site calls the owner when its body holds a `Name` node `attempt_identity`. A narrower population would be a narrowing. A wider one classifies what it adds.
3. **The table.** A table maps `path:function` to a reason, for every site that stays outside:
   - the phase oracle and `finding_guard`'s attempted-card readers, which the owner calls;
   - records that are not attempts: Workflow launch numbers, run ids and minute stamps;
   - every site IMPL-2 to IMPL-5 left unrouted, with its reason read from its code.
   A blank reason exempts nothing, and a stale key raises `ValueError` naming it.
4. **Self-tests.**
   - the whole tree returns `[]`;
   - a planted, unclassified `same_attempt_planted` in a temporary tree is returned;
   - a nested site maps to its outermost function;
   - a module-level site is found;
   - a site calling the owner is not returned;
   - a blank reason is returned;
   - a stale key is refused.
5. **Account for the 57.** Every site the source's inline census printed at the planning base calls the owner, is classified, or no longer exists. Name each vanished function, with the card that renamed or merged it, in the card's report row.
6. **Placement.** The module builds no Git fixture, so it should stay outside `tests.artifact_layout.lifecycle_test_population`, as its model does. If it enters, report it, and the integration owner places it under a declared `--integration-path`.

Reuse: the stated model's `_function_names`, `_raw_sites` and stale-key shape, copied for this census and never imported across modules.

A check your sandbox refuses is a pending check through `tools/writer_checks.py`, never a card failure.

#### Scope
- Files: none
- New files: `tests/test_attempt_identity_census.py`
- Dependencies: none
- `OP-01`'s `Area` paths, which this card reads and never changes:
  - `tools/round_close.py`, `tools/round_evidence.py`, `tools/wave_driver.py`, `tools/inner_redispatch.py`, `tools/report_kit.py`, `tools/report_preflight.py` and `tools/codex_wave.py` (IMPL-1 to IMPL-5);
  - `references/finding_guard.py` and `references/review-cycle-phase-contract.py`, classified here;
  - `review-cycle/SKILL.md` (IMPL-1);
  - the model `tests.test_lifecycle_path_census`.
- Whole-tree readers this change reaches, run by name at integration: `tests.test_attempt_identity_census`, whole; `tests.test_artifact_layout`, whole.

#### Definition of Done
- [ ] **OP-01's reading.** It prints nothing at this card's integration commit, where the planning base prints the 57 sites of its `Value at emission`: `attempt_identity_census(Path('.'))` returns `[]`.
- [ ] **Class sweep, by hand (`A-01`).** The census accounts for each of the 57 planning-base sites as owner-calling, classified or vanished. The card's report row lists them in three groups, with every classified site's reason.
- [ ] **Negative controls.** A planted `def same_attempt_planted(a, b): return a == b` in `tools/` of a temporary tree is returned as `tools/<file>:1`. The same function with a body holding `attempt_identity.same_attempt(a, b)` is not returned. A `CLASSIFIED` key naming a deleted function raises `ValueError` naming that key.
- [ ] **Readers pass.** The whole-tree readers named in Scope pass at the round's result commit.
- [ ] **Assertion style.** New tests compare exact values with `assertEqual`.
- [ ] **Lint and types.** `python3 -m ruff format --check` and `python3 -m ruff check` exit 0 over the card's files, and `python3 -m mypy` exits 0.
- [ ] Existing tests pass.
- [ ] New tests cover the change.
- [ ] Local gate block passes.

#### Edge cases
- A site whose only mention of `attempt_identity` is a docstring is returned: a docstring holds no `Name` node.
- `references/finding_guard.py`'s four attempted-card readers are classified, never routed: the checker imports only the standard library, so it can never call a tool.
- A function the census matches in a newly added `tools/*.py` is returned until it calls the owner or is classified: the population is derived, never listed.

#### Test scenarios
- **Unit:** a temporary tree with one owner-calling site, one classified site and one bare site returns exactly the bare site. Treating a docstring mention as a call reddens it.
- **Integration:** the whole repository returns `[]` at the round's result commit, and IMPL-14 to IMPL-17's later edits to the same files keep it `[]`.

#### Dependencies
- Blocked by: IMPL-1, IMPL-2, IMPL-3, IMPL-4, IMPL-5
- Blocks: IMPL-8, IMPL-11, IMPL-12, IMPL-13

### IMPL-7: the attempt shape runs to `terminal` — two `CHAIN_MATRIX` cells, legacy and new, drive abdiag's repair attempt (one `repair-preflight` result across its waves, one wave naming it at a second path) through the owner to `cycle_complete` and `terminal`, with other-content context as negative control

**Source:** `docs/audits/operator-findings-20261203-1439-toolkit-repair.md#OP-01`
**Severity/Priority:** critical
**Workstream:** G — the attempt chain cell
**Wave:** 3
**Reasoning tier:** standard
**Requires:** isolated workspace
**Critical business path:** none — this repository's record declares no running application (`docs/plumbrule/critical-paths.md`)
**Test baseline:** `Ran 6627 tests in 768.9s across 168 modules (0 failed)`, `python3 tools/concurrent_test_run.py`, measured at `f204e94b89ddf1c012e4823b9a328f62be6e670a` on this host by the 16.12.67 release gate; the round's own integrated whole-tree run is its measurement. modules: `tests.test_consumer_chain_e2e` 247.0 s (26 tests), `tests.test_attempt_context_identity_e2e` 283.2 s (2 tests), `tests.test_delivery_flow_e2e` 142.3 s (18 tests). Read from `~/.local/state/plumbrule/gate-timings.jsonl` at `jobs` 18; the seconds figures are retained only to size the run.

#### Context

`G-435-Q1` (D1-A) requires every consumer-defect fix to carry an end-to-end cell. The cell runs the consumer's real shape to `cycle_complete` in both layouts, with no `NO_CHAIN_SHAPE` exemption. `OP-01` is first found by consumers, and its latest instance, v163, sits in `NO_CHAIN_SHAPE` because its cell ends at `launch-verify`.

The shape is abdiag's repair attempt (v163; the 2026-12-02 intake). One attempt's waves are prepared from one `repair-preflight` result, and one wave names it at a second path with equal content. `tests/test_attempt_context_identity_e2e.py` runs it in both layouts only to `launch-verify`.

#### Reading at guide time

`docs/audits/operator-findings-20261203-1439-toolkit-repair.md#OP-01` — Read how: `python3 -c "import ast,sys,importlib.util as u;from pathlib import Path;sys.path.insert(0,'.');S='tests.test_attempt_identity_census';M=__import__(S,fromlist=['x']) if u.find_spec(S) else None;F=getattr(M,'attempt_identity_census',None);W=('attempt','dispatch','cycle_identit','reservation','reserved','successor','superseded');R={'tools/report_kit.py':('generate',),'tools/round_close.py':('_guide_links','expected_previous_head'),'tools/round_evidence.py':('repair_preflight',),'tools/inner_redispatch.py':('_feedback_source','admit','amend'),'tools/report_preflight.py':('chain_head_errors',),'tools/wave_driver.py':('evidence_only_admission','_combined_round_cards')};O={'tools/attempt_identity.py':0,'tools/lifecycle_gate_dispatch.py':0,'tools/codex_thread.py':('protected_dispatch_prompt',),'tools/protected_runtime_record.py':('dispatch_binding_status','_dispatch_binding_errors'),'tools/wave_driver.py':('publish_bound_dispatch','publish_agy_dispatch'),'tools/round_close.py':('_refuse_successor_guide','dispatcher_forwards_capture_owner'),'references/scratch_workspace.py':('allocation_attempted',)};T=[(p.as_posix(),ast.parse(p.read_text(encoding='utf-8'))) for p in sorted([*Path().glob('tools/*.py'),*Path().glob('references/*.py')])];L=F(Path('.')) if F else [k+':'+str(n.lineno) for k,t in T for n in ast.walk(t) if isinstance(n,(ast.FunctionDef,ast.AsyncFunctionDef)) and (any(w in n.name for w in W) or n.name in R.get(k,())) and not (k in O and (O[k]==0 or n.name in O[k]))];print(chr(10).join(L))"` — from the toolkit root; proxy: a function name holding `attempt`, `dispatch`, `cycle_identit`, `reservation`, `reserved`, `successor` or `superseded`, or one of twelve functions named by reading, stands in for "derives or compares an attempt's identity" until the census module replaces it; negative control: `dispatch_plan` of `tools/lifecycle_gate_dispatch.py`, a commit plan that uses the word in another sense → not printed (E-20). Positive control: a stand-in `tests/test_attempt_identity_census.py` whose `attempt_identity_census` returns `[]` → no output (E-20)

Value at emission: 57 instances: `references/finding_guard.py:2002`, `references/finding_guard.py:2705`, `references/finding_guard.py:2755`, `references/finding_guard.py:5167`, `references/review-cycle-phase-contract.py:2470`, `references/review-cycle-phase-contract.py:5092`, `tools/codex_wave.py:264`, `tools/inner_redispatch.py:396`, `tools/inner_redispatch.py:672`, `tools/inner_redispatch.py:696`, `tools/inner_redispatch.py:743`, `tools/inner_redispatch.py:790`, `tools/inner_redispatch.py:834`, `tools/inner_redispatch.py:1071`, `tools/inner_redispatch.py:1242`, `tools/inner_redispatch.py:1648`, `tools/inner_redispatch.py:1682`, `tools/inner_redispatch.py:449`, `tools/report_kit.py:310`, `tools/report_preflight.py:1502`, `tools/report_preflight.py:2899`, `tools/round_close.py:3061`, `tools/round_close.py:5374`, `tools/round_close.py:5392`, `tools/round_close.py:5413`, `tools/round_close.py:5639`, `tools/round_close.py:5728`, `tools/round_close.py:5754`, `tools/round_close.py:5796`, `tools/round_close.py:5811`, `tools/round_close.py:6148`, `tools/round_close.py:6218`, `tools/round_close.py:6321`, `tools/round_close.py:8301`, `tools/round_close.py:8543`, `tools/round_close.py:8623`, `tools/round_close.py:8658`, `tools/round_close.py:8795`, `tools/round_close.py:8874`, `tools/round_evidence.py:3028`, `tools/round_evidence.py:3181`, `tools/round_evidence.py:3199`, `tools/round_evidence.py:3230`, `tools/round_evidence.py:3344`, `tools/round_evidence.py:3361`, `tools/wave_driver.py:485`, `tools/wave_driver.py:972`, `tools/wave_driver.py:2576`, `tools/wave_driver.py:3705`, `tools/wave_driver.py:3723`, `tools/wave_driver.py:5312`, `tools/wave_driver.py:5332`, `tools/wave_driver.py:5396`, `tools/wave_driver.py:5537`, `tools/wave_driver.py:2888`, `tools/wave_driver.py:2916`, `tools/wave_driver.py:2979`; target: 0

The two lines above are the source cell and its value, verbatim. This card does not move the reading; its target is IMPL-6's. This card's own observable is `CHAIN_MATRIX` gaining two cells whose provenance is exactly `OP-01`'s ref, whose steps end at `terminal`, and whose modules pass: `python3 -c "import sys;sys.path.insert(0,'.');import tests.test_consumer_chain_e2e as m;R='docs/audits/operator-findings-20261203-1439-toolkit-repair.md#OP-01';print(len(m.CHAIN_MATRIX),sorted(c.layout for c in m.CHAIN_MATRIX if R in c.provenance))"` prints `14 []` at the planning base (`plan/runs/base-matrix-op01.out`). It prints `16 ['legacy', 'new']` once this card lands, unless another card of this round changes the matrix first. The exact ref matters: a substring `OP-01` already matches an older legacy cell, whose own ref prints `14 ['legacy']`.

#### What to do

1. **The cells.** Add two cells to `CHAIN_MATRIX` in `tests/test_consumer_chain_e2e.py`, one per layout. Both name the new shape `attempt-context`, their provenance is `docs/audits/operator-findings-20261203-1439-toolkit-repair.md#OP-01`, and their steps are `THROUGH_TERMINAL`'s. Each runs one delivery chain whose first verification leaves a card dirty, then one repair attempt of at least two waves:
   - every wave is prepared from the one `repair-preflight` JSON, and one wave names it at a second path with byte-identical content;
   - the attempt closes, reports and verifies as one attempt;
   - the closing outcome is measured, `resume` prints `"cycle_complete": true`, and `terminal` attests.
2. **The negative control.** Each cell's test also prepares the later wave from a context of other content. The earliest point that compares contexts refuses, naming both digests: v163's still-refused variant.
3. **The module.** Put the cells' tests in a new module, `tests/test_attempt_identity_chain_e2e.py`, built on the existing chain modules' seam (`DeliveryFlowFixture`, `run_toolkit_step` and `logged_chain_steps`). Split it by layout into a `_2` module only if one module would outlast the suite's longest module. Place each new module in the `NOT_IN_LANE` table of `tests/artifact_layout.py` with `_OUTSIDE_THE_LANE`.
4. **No exemption.** `NO_CHAIN_SHAPE` keeps exactly its ten keys (`G-435-Q1`).

Reuse: the seam of `tests.test_attempt_context_identity_e2e` for the two-path wave; the terminal steps of `tests.test_consumer_chain_e2e_7`.

A check your sandbox refuses is a pending check through `tools/writer_checks.py`, never a card failure. The end-to-end modules' Git children may be such a check, and the final close runs them.

#### Scope
- Files: `tests/test_consumer_chain_e2e.py`, `tests/artifact_layout.py`
- New files: `tests/test_attempt_identity_chain_e2e.py`
- Dependencies: none
- `OP-01`'s `Area` paths, which this card drives and never changes: `tools/attempt_identity.py`, `tools/round_close.py`, `tools/round_evidence.py`, `tools/wave_driver.py`, `tools/inner_redispatch.py`, `tools/report_kit.py`, `tools/report_preflight.py`, `tools/codex_wave.py`, `references/finding_guard.py`, `references/review-cycle-phase-contract.py` and `review-cycle/SKILL.md`; the model `tests.test_lifecycle_path_census`.
- Whole-tree readers this change reaches, run by name at integration:
  - `tests.test_attempt_identity_chain_e2e`, whole;
  - `tests.test_consumer_chain_e2e.UnshapedConsumerReportTests`;
  - the class of `tests.test_consumer_chain_e2e` that checks every matrix cell's module and steps;
  - `tests.test_artifact_layout`, whole, with `tests.artifact_layout.unplaced_modules(Path('.'))` returning `[]`.

#### Definition of Done
- [ ] **The cells.** The card's reading prints `16 ['legacy', 'new']` at this card's integration commit, where the planning base prints `14 []`. Both new cells' steps end at `terminal`, and both pass.
- [ ] **Terminal.** In each layout, the attempt's `resume` prints `"cycle_complete": true`, and the step log maps to `THROUGH_TERMINAL` exactly (`logged_chain_steps`).
- [ ] **Negative control.** In each layout, the other-content variant refuses at its earliest comparing point, naming both digests. Removing the comparison from that point reddens the control.
- [ ] **No exemption.** `sorted(NO_CHAIN_SHAPE)` is byte-identical to the planning base's ten keys.
- [ ] **Readers pass.** The whole-tree readers named in Scope pass at the round's result commit.
- [ ] **Assertion style.** New tests compare exact values with `assertEqual`.
- [ ] **Lint and types.** `python3 -m ruff format --check` and `python3 -m ruff check` exit 0 over the card's files, and `python3 -m mypy` exits 0.
- [ ] Existing tests pass.
- [ ] New tests cover the change.
- [ ] Local gate block passes.

#### Edge cases
- The two-path wave and the one-path wave report one implementation report naming one attempt: the cell fails if report-kit produces two.
- The attempt's later waves reserve the attempt's cycle, never a new one: the ledger rows of one attempt read one cycle.
- A cell whose last logged step is `launch-verify` fails its own step assertion, so the D1-A depth is checked by the cell, not only by the census.

#### Test scenarios
- **Unit:** not testable by a unit test, because the card adds an end-to-end shape; its two cells and their controls are the check.
- **Integration:** both layouts reach `"cycle_complete": true` through the owner, and reverting IMPL-1's content digest to a path comparison reddens the two-path wave in both.

#### Dependencies
- Blocked by: IMPL-1, IMPL-2, IMPL-3, IMPL-4, IMPL-5
- Blocks: IMPL-8, IMPL-11, IMPL-12, IMPL-13

### IMPL-8: the `toolkit-repair` skill — `toolkit-repair/SKILL.md` owns the toolkit-defect route (its rules, ten toolkit-side steps with owners and stop conditions, blocker mode, a consumer side of at most ten lines, the hand-back), joins the `delivery` family with a routing brief, and is reached from `references/continuous-mode.md`, `references/guardian-mode.md` §8 and `start-impl/SKILL.md`

**Source:** `docs/audits/operator-findings-20261203-1439-toolkit-repair.md#OP-02`
**Severity/Priority:** medium
**Workstream:** H — the toolkit-repair skill
**Wave:** 4
**Reasoning tier:** high
**Requires:** isolated workspace
**Critical business path:** none — this repository's record declares no running application (`docs/plumbrule/critical-paths.md`)
**Test baseline:** `Ran 6627 tests in 768.9s across 168 modules (0 failed)`, `python3 tools/concurrent_test_run.py`, measured at `f204e94b89ddf1c012e4823b9a328f62be6e670a` on this host by the 16.12.67 release gate; the round's own integrated whole-tree run is its measurement. modules: `tests.test_skill_behaviour` 11.1 s (296 tests), `tests.test_version_consistency` 0.4 s (32 tests), `tests.test_artifact_roots` 1.4 s (3 tests), `tests.test_lightweight_contract` 14.7 s (130 tests), `tests.test_continuous_mode_contract` 0.8 s (56 tests). Read from `~/.local/state/plumbrule/gate-timings.jsonl` at `jobs` 18; the seconds figures are retained only to size the run.

#### Context

No skill owns the route a toolkit defect takes. It lives in two places:
- the `G-162` precedent, in `references/guardian-mode.md` §8;
- four consumer-side clauses, in `references/continuous-mode.md` `## A toolkit refusal in a foreign repository`.

`G-426`, `G-435` D1–D3 and the class rule live only in registers and hotfix briefs (E-05..E-08). The continuous-mode clause "Routed around … or skips the step it blocks" invites improvised routes (E-15). They produced a deleted committed report (v130), a hand-restored guide (v161), guessed budget cycles, a shortened Goal and two escape `landed` rows (E-04).

`G-444-D1` names the skill, `D2` widens its trigger to defects met while delivering, `D3` fixes its consumer side, and `D7` places it in `delivery` with a `gaps` reason, as `add-to-cycle` is (E-22). A new skill is read by every test that sweeps `*/SKILL.md`. Among them, `tests.test_version_consistency` requires it in the inventories of `README.md` `## Skills`, `AGENTS.md` `## Skills` and `CLAUDE.md` `## Skill map`, and `tests.test_artifact_roots` requires it classified as a writer or a non-writer.

#### Reading at guide time

`docs/audits/operator-findings-20261203-1439-toolkit-repair.md#OP-02` — Read how: `python3 -c "import os,sys,json,unittest;from pathlib import Path;sys.path.insert(0,'.');S=Path('toolkit-repair/SKILL.md');K=S.read_text(encoding='utf-8') if S.is_file() else '';L=Path('toolkit-repair/references');J=lambda p:json.loads(Path('tests/fixtures/skill-behaviour/'+p).read_text(encoding='utf-8'));F=J('families.json')['families']['delivery'];Q=J('routing-briefs.json')['briefs'];r=unittest.TextTestRunner(stream=open(os.devnull,'w')).run(unittest.defaultTestLoader.loadTestsFromName('tests.test_toolkit_repair_contract'));C=Path('references/continuous-mode.md').read_text(encoding='utf-8');G=Path('references/guardian-mode.md').read_text(encoding='utf-8');H=G[G.find('### 8.'):G.find('### 9.')];I=Path('start-impl/SKILL.md').read_text(encoding='utf-8');[print(p) for p,c in (('toolkit-repair/SKILL.md',not ('name: toolkit-repair' in K[:300] and L.is_symlink() and os.readlink(L)=='../references')),('tests/test_toolkit_repair_contract.py',not (r.testsRun>0 and r.wasSuccessful())),('tests/fixtures/skill-behaviour/families.json',not ('toolkit-repair' in F['skills'] and 'toolkit-repair' in F['gaps'])),('tests/fixtures/skill-behaviour/routing-briefs.json',not any('toolkit-repair' in b.get('expected',[]) for b in Q)),('references/continuous-mode.md','skips the step it blocks' in C or 'toolkit-repair' not in C),('references/guardian-mode.md','toolkit-repair' not in H),('start-impl/SKILL.md','toolkit-repair' not in I)) if c]"` — from the toolkit root; the contract module is run with `unittest` and the two fixtures are read as JSON, which are exact readings; proxy: substrings stand in for the skill's frontmatter name and for the three pointers (`references/continuous-mode.md` whole, `references/guardian-mode.md` between its `### 8.` and `### 9.` headings, `start-impl/SKILL.md` whole); negative control: a stand-in `references/continuous-mode.md` whose "Routed around" clause drops "or skips the step it blocks" but names no `toolkit-repair` → `references/continuous-mode.md` still printed (E-20); unreached: {`toolkit-repair/SKILL.md`, `tests/test_toolkit_repair_contract.py`, `tests/fixtures/skill-behaviour/families.json`, `tests/fixtures/skill-behaviour/routing-briefs.json`, `references/guardian-mode.md`, `start-impl/SKILL.md`}. Positive control: stand-ins of all seven mechanisms → no output (E-20)

Value at emission: 7 instances: `toolkit-repair/SKILL.md`, `tests/test_toolkit_repair_contract.py`, `tests/fixtures/skill-behaviour/families.json`, `tests/fixtures/skill-behaviour/routing-briefs.json`, `references/continuous-mode.md`, `references/guardian-mode.md`, `start-impl/SKILL.md`; target: 0

The two lines above are the source cell and its value, verbatim. Re-run at the planning base, the reading prints the seven paths of its `Value at emission` (`plan/runs/base-op02.out`). This card moves it to its target, nothing printed: it delivers all seven mechanisms. The skill file and its contract test also carry IMPL-9's and IMPL-10's text in this same agent, so the target holds after all three cards.

#### What to do

1. **The skill.** Create `toolkit-repair/SKILL.md`, and make `toolkit-repair/references` a symlink to `../references`.
   - **Frontmatter.** `name: toolkit-repair` sits in its first 300 bytes. The `description` names its trigger (`G-444-D2`): a consumer session reporting a toolkit defect, or a toolkit defect met while delivering. It also names its Polish and English trigger phrases, and that it closes nothing and writes nothing in a consumer repository.
   - **Pointers.** It cites `references/version-display.md` with its display target (`**Toolkit version:**` of the intake record), and `references/untrusted-content.md` before the first read of a report.
   - **`## The rules this skill owns`.** Each rule appears once, with its register path: `G-162`; `G-426`'s two clauses; `G-435` D1-A, D2-A and D3-A; the class rule (`G-391`, `references/finding-class.md`); "integrators run the whole suite" (E-12); and `G-423` only where a repair leaves as a pull request.
   - **`## Toolkit side`.** The ten steps, in this order, each with its owner (a tool, a skill or an operator act) and the condition that stops it:
     1. intake: the report is acknowledged first and recorded as data, with its source, time, the five consumer-side facts and the route the consumer took;
     2. copy and reproduce;
     3. class census;
     4. a scoped `/pragmatic-review`;
     5. `/add-to-cycle`;
     6. the fix;
     7. the whole suite, run by whoever integrates the fix;
     8. the pre-release replay;
     9. the release;
     10. the hand-back.
     Steps 2, 6 and 8 carry IMPL-10's text, and step 3 IMPL-9's clause.
   - **`## Blocker mode`.** `G-426`'s two clauses. Before any wave, final close, full gate or verifier, it asks "is a hotfix in flight?".
   - **`## Consumer side`.** At most ten lines (P3, `G-444-D3`):
     - run the lawful command a refusal names;
     - when it names none, or the named one also refuses, stop that branch;
     - never delete, rewrite or hand-restore a committed lifecycle artifact;
     - never guess an identity: a budget cycle, an attempt context, a `Source` or a `Source reports` value;
     - never write a decision row only to escape;
     - send the toolkit version, the package, the HEAD, the exact command, its exit status and the refusal text to the guardian or the operator;
     - continue independent work, and resume only from the hand-back's commands.
   - **The hand-back (P12).** It carries the toolkit version; one line on what changed; the consumer's exact command sequence from its own HEAD; which of its committed artifacts stay valid; which correction route is lawful for it; and one reading that shows it worked.
   - **Closing sections.** `## What this skill never does` and `## Edge cases`. The skill adds no tool, registry, ledger or index.
2. **The family (P13, `G-444-D7`).**
   - In `tests/fixtures/skill-behaviour/families.json`, add `toolkit-repair` to `delivery`'s `skills` with a `gaps` reason in `add-to-cycle`'s shape: it emits no lifecycle artifact of its own, and routes a defect through `/pragmatic-review`'s report, `/add-to-cycle`'s verdict and the release.
   - In `tests/fixtures/skill-behaviour/routing-briefs.json`, add an English and a Polish brief expecting `toolkit-repair`, each against `pragmatic-review`, `add-to-cycle`, `review-cycle` and `toolkit-help`, with the matcher's measured scores in its note. No existing brief's expected winner changes.
3. **The registration.** Add one inventory row naming `toolkit-repair`, group `delivery`, to each of `README.md` `## Skills`, `AGENTS.md` `## Skills` and `CLAUDE.md` `## Skill map`, and add `toolkit-repair` to the `delivery` line of `AGENTS.md`'s family table. Classify it in `tests/test_artifact_roots.py`: it allocates no lifecycle artifact, so it joins `NON_WRITER_SKILLS`, unless its final text allocates one, in which case `WRITER_OUTPUTS` takes its template.
4. **The pointers.** Each keeps its meaning:
   - **`references/continuous-mode.md` (P4).** Keep "the run takes the refusal's own safe route where one is named", and replace "or skips the step it blocks" with "otherwise that branch stops and is reported under `toolkit-repair` (consumer side); work that does not depend on it continues". The "Carded" clause points to the skill for the procedure (P16).
   - **`references/guardian-mode.md` (P16).** Items 1–3 of §8 point to the skill for the procedure.
   - **`start-impl/SKILL.md` (P9).** The `## Deviations from plan` rule gains one sentence: "a toolkit defect met in this round names its `toolkit-repair` intake or finding ref".
5. **The contract test.** Create `tests/test_toolkit_repair_contract.py`. It pins the six sections, the ten steps in order with their owners and stop conditions, the register paths, the consumer side's line bound, and the three pointers. Text-presence assertions declare `PROSE_CONTRACT_SUBJECT` (`tests/gate_scope.py`), because the text is the subject.
6. **Budgets.** The skill stays below the 48,000 B target.
   - Its delivery invocation bytes, the skill plus the references it reads on its mandatory path, stay at or below the family's recorded maximum, 240,873 B, so the 266,000 B ceiling does not move. Cite a reference conditionally where the step does.
   - `start-impl/SKILL.md` grows by P9's sentence only, inside its 451 B of headroom.
   - Never edit `tests/fixtures/skill-behaviour/context-budget.json` or `tests/test_skill_behaviour.py`. The integration owner re-records the context figures once, at the final integration (`## Open at planning`). Until then, a `tests.test_skill_behaviour` failure naming only recorded context figures or the installed-skill count is expected.

Reuse:
- the section shapes of `add-to-cycle/SKILL.md`;
- the route texts named in `references/guardian-mode.md` §8 and `references/continuous-mode.md`, pointed to, never copied;
- `references/inline-repair.md`'s bound for P1 patches, cited.

Before rewording any sentence, run `grep -rn` for it under `tests/`; a sentence a test outside this card's Scope pins stays byte-identical. A check your sandbox refuses is a pending check through `tools/writer_checks.py`, never a card failure.

#### Scope
- Files: `tests/fixtures/skill-behaviour/families.json`, `tests/fixtures/skill-behaviour/routing-briefs.json`, `references/continuous-mode.md`, `references/guardian-mode.md`, `start-impl/SKILL.md`, `tests/test_artifact_roots.py`, `README.md`, `AGENTS.md`, `CLAUDE.md`
- New files: `toolkit-repair/SKILL.md`, `toolkit-repair/references`, `tests/test_toolkit_repair_contract.py`
- Dependencies: none
- `OP-02`'s instances, all seven in this card: `toolkit-repair/SKILL.md`, `tests/test_toolkit_repair_contract.py`, `tests/fixtures/skill-behaviour/families.json`, `tests/fixtures/skill-behaviour/routing-briefs.json`, `references/continuous-mode.md`, `references/guardian-mode.md`, `start-impl/SKILL.md`.
- Whole-tree readers this change reaches, run by name at integration (the tests that sweep `*/SKILL.md`, and those reading the changed files):
  - `tests.test_toolkit_repair_contract`, whole;
  - `tests.test_version_consistency`, whole;
  - `tests.test_artifact_roots`, whole;
  - `tests.test_skill_behaviour`, whole, expecting only context-figure failures until the re-record;
  - `tests.test_skill_payload_budget`, whole;
  - `tests.test_continuous_mode_contract`, whole;
  - `tests.test_add_to_cycle_contract`, whole;
  - `tests.test_foreign_repo_gate.ForeignRepositoryNonBlockingTests` and `ForeignRepositoryNonBlockingFixtureTests`;
  - `tests.test_lightweight_contract`, whole;
  - `tests.test_runtime_execution_contract`, whole;
  - `tests.test_falsifiable_card_contract.RoutingPolicyProbeContractTests`;
  - `tests.test_operator_intake_research_contract`, whole;
  - `tests.test_review_cycle_change_brief_contract`, whole;
  - `tests.test_tests_review_contract`, whole;
  - `tests.test_binding_behaviour_claim_contract`, whole;
  - `tests.test_context_budget_rerecord`, whole.

#### Definition of Done
- [ ] **OP-02's reading.** It prints nothing at this agent's integration commit, where the planning base prints the seven paths of its `Value at emission`.
- [ ] **Class sweep, by hand (`A-01`).** The reading above is the class sweep, and its target is 0.
- [ ] **The ten steps.** `tests.test_toolkit_repair_contract` reads, under `## Toolkit side`, the ten steps of What to do step 1 in that order, each naming an owner and a stop condition. Removing one step, or swapping two, reddens it.
- [ ] **The consumer side.** `## Consumer side` holds at most ten non-blank lines and names each of the seven acts of What to do step 1.
- [ ] **The pointer.** `references/continuous-mode.md` no longer contains "skips the step it blocks", and its "Routed around" clause still contains "the run takes the refusal's own safe route where one is named".
- [ ] **The routing.** The two new briefs route to `toolkit-repair` under the matcher's threshold rule, and every brief of the planning base routes as before.
- [ ] **The inventory.** `tests.test_version_consistency` passes with `toolkit-repair` in the three inventories under group `delivery`.
- [ ] **Budgets.** `python3 tools/skill_payload_budget.py` exits 0. `wc -c < start-impl/SKILL.md` is at most 48,000. The `CLAUDE.md` context one-liner over `toolkit-repair/SKILL.md` prints a `delivery` headroom of at least 25,127 B (266,000 − 240,873).
- [ ] **Unchanged files.** This agent's diff changes no byte of `review-cycle/SKILL.md`, `impl-guide/SKILL.md`, `impl-verify/SKILL.md` or `references/runtime-execution.md`, and adds no `tools/*.py`.
- [ ] **Readers pass.** The whole-tree readers named in Scope pass at the round's result commit, `tests.test_skill_behaviour` after the final integration's re-record.
- [ ] **Assertion style.** New tests compare exact values with `assertEqual`; text-presence assertions declare `PROSE_CONTRACT_SUBJECT`.
- [ ] **Lint and types.** `python3 -m ruff format --check` and `python3 -m ruff check` exit 0 over the card's files, and `python3 -m mypy` exits 0.
- [ ] Existing tests pass.
- [ ] New tests cover the change.
- [ ] Local gate block passes.

#### Edge cases
- A refusal that names a lawful command which also refuses stops the branch: the consumer side never lets a second guess follow a refused named route.
- A defect met while delivering, in the toolkit's own repository, takes the same ten steps as a consumer report (`G-444-D2`); only step 2's copy is the repository itself.
- With guardian mode off, continuous mode's "Reported" means the operator; with it on, the guardian. The pointer changes neither.
- Every rule appears once, so `G-162` written into two sections is a defect the contract test names.

#### Test scenarios
- **Unit:** the contract test reads the ten steps from the skill. Deleting step 8, the pre-release replay, reddens the step-order assertion and names it.
- **Integration:** `tests.test_version_consistency.VersionConsistencyTests.test_every_discovered_skill_is_named_in_each_documents_inventory_region` passes with the new skill. Removing the `README.md` row reddens it, naming `toolkit-repair`.

#### Dependencies
- Blocked by: IMPL-6, IMPL-7
- Blocks: IMPL-9, IMPL-10, IMPL-18, IMPL-19

### IMPL-9: the `Prior fix:` clause in prose — `toolkit-repair/SKILL.md`'s class census step reads the prior fixes of the class and writes the clause; `pragmatic-review/SKILL.md`'s findings template carries a worked consumer-origin row with it; `references/finding-class.md` states it

**Source:** `docs/audits/operator-findings-20261203-1439-toolkit-repair.md#OP-04`
**Severity/Priority:** medium
**Workstream:** H — the toolkit-repair skill
**Wave:** 4
**Reasoning tier:** high
**Requires:** isolated workspace
**Critical business path:** none — this repository's record declares no running application (`docs/plumbrule/critical-paths.md`)
**Test baseline:** `Ran 6627 tests in 768.9s across 168 modules (0 failed)`, `python3 tools/concurrent_test_run.py`, measured at `f204e94b89ddf1c012e4823b9a328f62be6e670a` on this host by the 16.12.67 release gate; the round's own integrated whole-tree run is its measurement. modules: `tests.test_falsifiable_card_contract` 5.7 s (239 tests), `tests.test_artifact_roots` 1.4 s (3 tests). Read from `~/.local/state/plumbrule/gate-timings.jsonl` at `jobs` 18; the seconds figures are retained only to size the run.

#### Context

The class rule checks only that a finding declares a class (E-08). No reader asks whether an earlier fix touched the same class. Of the 71 consumer reports:
- 64 were new instances of unswept classes, 16 of them recorded siblings of an earlier fix;
- 5 more were defects an earlier fix introduced.

v134's own history read missed that v110's fix caused it (E-04). This card writes the clause where reviewers write findings. IMPL-12, in parallel, makes `finding_class_errors` refuse its absence. Both follow the grammar in `## New Patterns This Guide Introduces`.

This card runs in Agent 8 after IMPL-8 (relation 2: it extends the skill and the contract test IMPL-8 creates this round). Its tier is the agent's resolved `high`; its own work is `standard`.

#### Reading at guide time

`docs/audits/operator-findings-20261203-1439-toolkit-repair.md#OP-04` — Read how: `python3 -c "import sys;from pathlib import Path;sys.path.insert(0,'.');from tools.report_preflight import finding_class_errors as f;B=chr(124);D=chr(96);N=chr(10);K=chr(58);w=lambda *c:B+B.join(c)+B+N;X='grep -n raise tools/x.py';T=lambda o:'## Findings'+N+w(' ID ',' Finding ')+w('---','---')+w(' CR-01 ',' a refusal names no route. First found by'+K+' '+o+'. Class'+K+' refusals name their route; sweep'+K+' '+D+X+D+'; instances'+K+' 1 ')+N+'## Expected effects'+N+w(' Finding ',' Observable ',' Read how ',' Value at emission ')+w('---','---','---','---')+w(' '+D+'docs/audits/x.md'+chr(35)+'CR-01'+D+' ',' raises ',' '+D+X+D+' ',' 1 instance'+K+' '+D+'tools/x.py'+K+'1'+D+'; target'+K+' 0 ');P=lambda p:Path(p).read_text(encoding='utf-8') if Path(p).is_file() else '';[print(p) for p,c in (('tools/report_preflight.py',f(T('consumer'))==[]),('pragmatic-review/SKILL.md','Prior fix'+K not in P('pragmatic-review/SKILL.md')),('toolkit-repair/SKILL.md','Prior fix'+K not in P('toolkit-repair/SKILL.md'))) if c]"` — from the toolkit root; the reader value is exact, the list `finding_class_errors` returns, and the same synthetic row with an unknown origin word returns one error at `b5cefbd5`, so the row reaches the reader; proxy: `Prior fix:` as a substring of the two skill files; negative control: a stand-in `pragmatic-review/SKILL.md` that adds "Before reviewing, read the prior fixes of the class." without the clause → `pragmatic-review/SKILL.md` still printed (E-20); unreached: {`tools/report_preflight.py`, `toolkit-repair/SKILL.md`}. Positive control: a stand-in reader refusing that row, with both skill texts carrying the clause → no output (E-20)

Value at emission: 3 instances: `tools/report_preflight.py`, `pragmatic-review/SKILL.md`, `toolkit-repair/SKILL.md`; target: 0

The two lines above are the source cell and its value, verbatim. Re-run at the planning base, the reading prints its three paths (`plan/runs/base-op04.out`). This card removes `pragmatic-review/SKILL.md` and `toolkit-repair/SKILL.md` from it. `tools/report_preflight.py` leaves with IMPL-12, whose reader the reading calls. The target, nothing printed, is reached by both cards together.

#### What to do

1. **The skill's class census step.** In `toolkit-repair/SKILL.md`'s step 3, before the scoped review, read the prior fixes of the class: the pragmatic reviews whose class clause or Scope names the same invariant, and `tools/first_found_by.py`'s attribution. Each new finding row then carries the `Prior fix:` clause in the guide's grammar, with the quote that shows the relation, or `Prior fix: none found —` with the census command that found none. A card citing such a finding scopes the prior fix's sites as well.
2. **The template.** In `pragmatic-review/SKILL.md`'s `## Findings` template, add one worked row whose `First found by` word is `consumer` and which carries the clause, in the guide's grammar, and one sentence stating the rule. The worked row passes IMPL-12's reader: the template sweep `tests.test_falsifiable_card_contract.FindingClassTemplateTests` runs `finding_class_errors` over it at the round's result commit.
3. **The reference.** In `references/finding-class.md` `## Declaration`, one sentence: a consumer-origin `CR-`, `LCR-` or `IV-` row also carries the clause, and the reader refuses it without one, prospectively.
4. **The contract test.** Extend `tests/test_toolkit_repair_contract.py` with the clause in step 3.

Reuse: the clause grammar in `## New Patterns This Guide Introduces`, implemented here as text and by IMPL-12 as a reader; neither card imports the other's bytes.

Before rewording any sentence, run `grep -rn` for it under `tests/`; a sentence a test outside this card's Scope pins stays byte-identical. A check your sandbox refuses is a pending check through `tools/writer_checks.py`, never a card failure.

#### Scope
- Files: `toolkit-repair/SKILL.md`, `tests/test_toolkit_repair_contract.py`, `pragmatic-review/SKILL.md`, `references/finding-class.md`
- New files: none
- Dependencies: none
- `OP-04`'s instances: `pragmatic-review/SKILL.md` and `toolkit-repair/SKILL.md`, in this card; `tools/report_preflight.py`, in IMPL-12. `OP-04`'s other `Area` path, the reader cases of `tests.test_falsifiable_card_contract`, is also IMPL-12's.
- Whole-tree readers this change reaches, run by name at integration:
  - `tests.test_toolkit_repair_contract`, whole;
  - `tests.test_falsifiable_card_contract.FindingClassTemplateTests` and `FindingClassDocumentationTests`;
  - `tests.test_artifact_roots`, whole;
  - `tests.test_lifecycle_gate_dispatch.TargetedGateModuleSelectionTests`;
  - `tests.test_skill_behaviour`, whole, expecting only context-figure failures until the re-record.

#### Definition of Done
- [ ] **OP-04's reading.** At this agent's integration commit, it no longer prints `pragmatic-review/SKILL.md` or `toolkit-repair/SKILL.md`, where the planning base prints both. With IMPL-12 integrated, it prints nothing, which is its target.
- [ ] **Class sweep, by hand (`A-01`).** The reading above is the sweep; this card's share of its instances is the two skill files.
- [ ] **The template.** The worked consumer-origin row passes `finding_class_errors` with IMPL-12's reader. The same row with its clause removed is refused, naming `Prior fix`.
- [ ] **The skill.** `tests.test_toolkit_repair_contract` finds the clause in step 3, before the step naming `/pragmatic-review`.
- [ ] **Budgets.** `python3 tools/skill_payload_budget.py` exits 0.
- [ ] **Readers pass.** The whole-tree readers named in Scope pass at the round's result commit.
- [ ] **Assertion style.** New tests compare exact values with `assertEqual`; text-presence assertions declare `PROSE_CONTRACT_SUBJECT`.
- [ ] **Lint and types.** `python3 -m ruff format --check` and `python3 -m ruff check` exit 0 over the card's files, and `python3 -m mypy` exits 0.
- [ ] Existing tests pass.
- [ ] New tests cover the change.
- [ ] Local gate block passes.

#### Edge cases
- A finding whose `First found by` word is `review` carries no clause and is not refused: the rule binds consumer-origin rows only.
- `Prior fix: none found` without a census command is refused by IMPL-12's reader, so the template never shows it bare.
- Two prior fixes of one class are two clauses on one row, each with its own relation letter.

#### Test scenarios
- **Unit:** the template's worked row passes the reader. Deleting its clause yields exactly one error naming `Prior fix`.
- **Integration:** `FindingClassTemplateTests` over every `*/SKILL.md` and `references/*.md` template passes at the round's result commit.

#### Dependencies
- Blocked by: IMPL-8
- Blocks: IMPL-19

### IMPL-10: the replay and the cell in prose — `toolkit-repair/SKILL.md`'s steps 2, 6 and 8 state the consumer copy (`consumer-copy`), the replay with shims that `exit 97`, and the chain cell to `terminal` in both layouts whose refused variant stays the negative control

**Source:** `docs/audits/operator-findings-20261203-1439-toolkit-repair.md#OP-06`
**Severity/Priority:** medium
**Workstream:** H — the toolkit-repair skill
**Wave:** 4
**Reasoning tier:** high
**Requires:** isolated workspace
**Critical business path:** none — this repository's record declares no running application (`docs/plumbrule/critical-paths.md`)
**Test baseline:** `Ran 6627 tests in 768.9s across 168 modules (0 failed)`, `python3 tools/concurrent_test_run.py`, measured at `f204e94b89ddf1c012e4823b9a328f62be6e670a` on this host by the 16.12.67 release gate; the round's own integrated whole-tree run is its measurement. modules: `tests.test_skill_behaviour` 11.1 s (296 tests). Read from `~/.local/state/plumbrule/gate-timings.jsonl` at `jobs` 18; the seconds figures are retained only to size the run.

#### Context

Consumer fixes shipped without the consumer's state being replayed, and without a cell that runs the consumer's shape to the end. None of the 9 consumer reviews v151–v163 read the consumer's state, and 33 of 64 briefs forbade it. Where a copy was used (v94, v95), it worked (E-04, E-18).

`G-435-Q2` (D2-A) allows the copy, and `G-444-D5` fixes the replay's depth. `G-435-Q1` (D1-A) and `G-444-D6` fix the cell. This card writes them into the skill's steps 2, 6 and 8. IMPL-13, in parallel, makes `unshaped_consumer_reports` enforce the cell.

This card runs in Agent 8 after IMPL-8 (relation 2). Its tier is the agent's resolved `high`; its own work is `standard`.

#### Reading at guide time

`docs/audits/operator-findings-20261203-1439-toolkit-repair.md#OP-06` — Read how: `python3 -c "import sys,tempfile,shutil;from pathlib import Path;sys.path.insert(0,'.');import tests.test_consumer_chain_e2e as m;f=m.unshaped_consumer_reports;R='docs/audits/pragmatic-review-report-v999.md';W=Path(tempfile.mkdtemp());(W/'docs/audits').mkdir(parents=True);(W/'CHANGELOG.md').write_text('## [16.12.99] - 2026-12-04'+chr(10)+chr(10)+'- a consumer fix ([v999]('+R+'))'+chr(10),encoding='utf-8');(W/R).write_text('# v999'+chr(10)+chr(10)+'- **Scope:** a defect a consumer session reported'+chr(10)+chr(10)+'## Summary'+chr(10),encoding='utf-8');m.NO_CHAIN_SHAPE[R]='stand-in exemption';a=f(W,'16.12.99',());del m.NO_CHAIN_SHAPE[R];c=next(x for x in m.CHAIN_MATRIX if x.layout=='legacy')._replace(steps=('package','prepare','close-round','report','launch-verify'),provenance=(R+'#CR-01',));b=f(W,'16.12.99',(c,));shutil.rmtree(W);S=Path('toolkit-repair/SKILL.md');K=S.read_text(encoding='utf-8') if S.is_file() else '';[print(p) for p,v in (('tests/test_consumer_chain_e2e.py',a==[] or b==[]),('toolkit-repair/SKILL.md',not all(s in K for s in ('consumer-copy','exit 97','refused variant')))) if v]"` — from the toolkit root; the reader values are exact, the lists `unshaped_consumer_reports` returns, and with no cell and no reason it returns the planted report, so the report reaches the reader; proxy: three substrings of `toolkit-repair/SKILL.md`; negative control: a stand-in skill naming `consumer-copy` and `exit 97` but no refused variant → `toolkit-repair/SKILL.md` still printed (E-20); unreached: {`tests/test_consumer_chain_e2e.py`}. Positive control: a stand-in `unshaped_consumer_reports` that honours only the ten held reasons and shapes a report only by cells in both layouts that reach `terminal`, with the skill text → no output, while a report with both layouts' cells to `terminal` is still accepted (E-20)

Value at emission: 2 instances: `tests/test_consumer_chain_e2e.py`, `toolkit-repair/SKILL.md`; target: 0

The two lines above are the source cell and its value, verbatim. Re-run at the planning base, the reading prints its two paths (`plan/runs/base-op06.out`). This card removes `toolkit-repair/SKILL.md` from it by naming `consumer-copy`, `exit 97` and the refused variant. `tests/test_consumer_chain_e2e.py` leaves with IMPL-13. The target, nothing printed, is reached by both cards together.

#### What to do

1. **Step 2, the copy.** Copy the consumer as a shared clone at its blocked HEAD, with a sparse `docs/` checkout, under `.plumbrule/tmp.noindex/evidence/<run>/consumer-copy`. Make a full local clone only when a step reads product files. The original is never written; no consumer project command or test runs; and `cfg/app.ini`, `cfg/sync.ini`, `.env` and other secrets are never read (`G-435-Q2`).
2. **Step 6, the cell.** The fix carries a `CHAIN_MATRIX` cell that drives the consumer's shape to `cycle_complete` and `terminal` in both layouts. When the fix is a refusal, the cell runs the lawful route the refusal now names, and the refused variant stays the cell's negative control, still refused (`G-444-D6`). There is no `NO_CHAIN_SHAPE` exemption (`G-435-Q1`).
3. **Step 8, the replay.**
   - **Setup.** Replay from a scratch clone of the patched toolkit, with `claude`, `codex`, `agy` and `tmux` shims that log their argv and `exit 97`.
   - **Depth.** Run from the blocked step to the last unprotected step (`G-444-D5`): `launch-verify` writes its inputs, no protected owner starts, and `resume` and `observe` are read on the committed bytes.
   - **Results.** Each exit status is recorded in the review's readings. A new refusal is a new intake before the release.
   - **Under blocker mode** (`G-426`), the replay runs at the release gate, not in the reviewer.
4. **The contract test.** Extend `tests/test_toolkit_repair_contract.py` to pin `consumer-copy`, `exit 97`, the refused variant, and the four never-read secrets.

Reuse: `references/managed-probe-worktrees.md` for the scratch clone's lifecycle, cited, not copied.

A check your sandbox refuses is a pending check through `tools/writer_checks.py`, never a card failure.

#### Scope
- Files: `toolkit-repair/SKILL.md`, `tests/test_toolkit_repair_contract.py`
- New files: none
- Dependencies: none
- `OP-06`'s instances: `toolkit-repair/SKILL.md`, in this card; `tests/test_consumer_chain_e2e.py`, in IMPL-13.
- Whole-tree readers this change reaches, run by name at integration: `tests.test_toolkit_repair_contract`, whole; `tests.test_skill_behaviour`, whole, expecting only context-figure failures until the re-record; `tests.test_lightweight_contract`, whole.

#### Definition of Done
- [ ] **OP-06's reading.** At this agent's integration commit, it no longer prints `toolkit-repair/SKILL.md`, where the planning base prints it. With IMPL-13 integrated, it prints nothing, which is its target.
- [ ] **Class sweep, by hand (`A-01`).** The reading above is the sweep; this card's share is the skill file.
- [ ] **The steps.** `tests.test_toolkit_repair_contract` finds `consumer-copy` in step 2, the refused variant in step 6, and `exit 97` with the unprotected-step stop in step 8. A stand-in skill naming `consumer-copy` and `exit 97` but no refused variant reddens it, as the source's negative control does for its reading.
- [ ] **Budgets.** `python3 tools/skill_payload_budget.py` exits 0.
- [ ] **Readers pass.** The whole-tree readers named in Scope pass at the round's result commit.
- [ ] **Assertion style.** Text-presence assertions declare `PROSE_CONTRACT_SUBJECT`.
- [ ] **Lint and types.** `python3 -m ruff format --check` and `python3 -m ruff check` exit 0 over the card's files, and `python3 -m mypy` exits 0.
- [ ] Existing tests pass.
- [ ] New tests cover the change.
- [ ] Local gate block passes.

#### Edge cases
- A replay that reaches a protected owner stops there and records the shim's 97, never a launch: the depth is "the last unprotected step".
- A copy that would need product files names the step that reads them; only then is a full local clone made.
- No test reads another repository: the replay is a pre-release probe, not a test (`G-435-Q2`).

#### Test scenarios
- **Unit:** the contract test fails on a stand-in without the refused variant, naming step 6.
- **Integration:** OP-06's reading, run with IMPL-13 integrated, prints nothing.

#### Dependencies
- Blocked by: IMPL-8
- Blocks: IMPL-19

### IMPL-11: the refusal-route census and the `Next:` tail — `tools/refusal_route.py` composes `Next: <exact command>` or `Next: none at <version> — report it (toolkit-repair)`; `tests/test_refusal_route_census.py`'s `refusal_route_census(root)` returns every raise site of the seven lifecycle files that neither ends with the tail nor carries a class, refuses a new unswept raise at once, and records the sites consumers hit

**Source:** `docs/audits/operator-findings-20261203-1439-toolkit-repair.md#OP-03`
**Severity/Priority:** critical
**Workstream:** I — the refusal-route census
**Wave:** 4
**Reasoning tier:** high
**Requires:** isolated workspace
**Critical business path:** none — this repository's record declares no running application (`docs/plumbrule/critical-paths.md`)
**Test baseline:** `Ran 6627 tests in 768.9s across 168 modules (0 failed)`, `python3 tools/concurrent_test_run.py`, measured at `f204e94b89ddf1c012e4823b9a328f62be6e670a` on this host by the 16.12.67 release gate; the round's own integrated whole-tree run is its measurement. modules: `tests.test_admission_parity_census` 0.8 s (3 tests), `tests.test_consumer_chain_e2e` 247.0 s (26 tests), `tests.test_continuous_mode_contract` 0.8 s (56 tests). Read from `~/.local/state/plumbrule/gate-timings.jsonl` at `jobs` 18; the seconds figures are retained only to size the run.

#### Context

None of the 1,135 raise sites of an `…Error`, `…Refusal` or `…Blocked` call in the seven lifecycle files carries `Next:` (E-09). Consumers guessed:
- v144 met three refusals for one bare `Source`;
- abdiag tried budget cycles 1, then 3, and passed with 2;
- v123's `resume` pointed at an `observe` that also refused.

A canonical step also admits work a later step refuses after an immutable commit, the class [parity]: v61, v75, v81, v102, v138, v142, v153, v159 and v162 (E-04, E-18).

`G-444-D4` rolls the rule out by consumer hits, and `P17` (coordinator default) adds the mirrored-or-correctable rule. The admission-parity census (`tests.test_admission_parity_census`, E-21) is the shape: a code-owned classification of every entry point.

This card builds the tail, the census and the rule. IMPL-14 to IMPL-17 sweep the six tool files.

#### Reading at guide time

`docs/audits/operator-findings-20261203-1439-toolkit-repair.md#OP-03` — Read how: `python3 -c "import ast,sys,importlib.util as u;from pathlib import Path;sys.path.insert(0,'.');S='tests.test_refusal_route_census';M=__import__(S,fromlist=['x']) if u.find_spec(S) else None;F=getattr(M,'refusal_route_census',None);C=('tools/round_close.py','tools/round_evidence.py','tools/wave_driver.py','tools/inner_redispatch.py','tools/report_kit.py','tools/report_preflight.py','references/review-cycle-phase-contract.py');E=('Error','Refusal','Blocked');G=lambda n:isinstance(n,ast.Raise) and isinstance(n.exc,ast.Call) and n.exc.args and (getattr(n.exc.func,'id',None) or getattr(n.exc.func,'attr','')).endswith(E);B=lambda p:[n.lineno for n in ast.walk(ast.parse(Path(p).read_text(encoding='utf-8'))) if G(n) and 'Next:' not in ast.unparse(n.exc.args[0])];L=sorted({s.split(':')[0] for s in F(Path('.'))}) if F else [p for p in C if B(p)];print(chr(10).join(L))"` — from the toolkit root; proxy: the source text of a raise's first argument stands in for its message, so a message built in a variable and raised later reads as naming nothing, until the census module replaces it; negative control: a stand-in `references/review-cycle-phase-contract.py` whose three raises end with `Next: none at 16.12.67 — report it (toolkit-repair)` → that file not printed (E-20); unreached: {`tools/round_close.py`, `tools/round_evidence.py`, `tools/wave_driver.py`, `tools/inner_redispatch.py`, `tools/report_kit.py`, `tools/report_preflight.py`}. Positive control: a stand-in census module whose `refusal_route_census` returns `[]` → no output (E-20)

Value at emission: 7 instances: `tools/round_close.py`, `tools/round_evidence.py`, `tools/wave_driver.py`, `tools/inner_redispatch.py`, `tools/report_kit.py`, `tools/report_preflight.py`, `references/review-cycle-phase-contract.py`; target: 0

The two lines above are the source cell and its value, verbatim. Re-run at the planning base, the reading prints the seven files (`plan/runs/base-op03.out`). Once this card's `tests.test_refusal_route_census` exists, the same command folds `refusal_route_census` to its files.
- This card removes `references/review-cycle-phase-contract.py` from the reading, by classifying its three argument `TypeError`s as `unreachable` with their reason.
- The six tool files leave with IMPL-14 to IMPL-17, and the target, nothing printed, is theirs.
- A pending site never counts as classified, so the reading stays honest while the sweep runs.

#### What to do

1. **The tail.** Create `tools/refusal_route.py`, the one place that composes the tail: `Next: <exact command>`, or `Next: none at <version> — report it (toolkit-repair)` with `<version>` read from the toolkit's own `version.txt`. A refusal's message ends with it.
2. **The step claim.** Name `tools/refusal_route.py` in one existing row of the step table under `review-cycle/SKILL.md`'s `## Which tool performs each step of a round`, for instance the `gate the round's report by staged role` row. Offset the bytes inside the table, so that the file stays 47,791 B (`G-422-Q2`).
3. **The census.** Create `tests/test_refusal_route_census.py` on the shape stated in `tests/test_admission_parity_census.py`. `refusal_route_census(root) -> list[str]` returns, as `path:line`, every raise of an `…Error`, `…Refusal` or `…Blocked` call in the seven files that neither ends with the tail nor carries a class. "Ends with the tail" means a literal ending, a call to `tools/refusal_route.py`, or a message variable the census resolves to one; that replaces the source text proxy (`A-05`).
4. **The classes.** `live` (it refuses state not yet committed, and its `Next:` suffices), `mirrored`, `correctable` and `unreachable`:
   - a refusal of committed lifecycle bytes is `mirrored` (the step that commits those bytes runs the same predicate first) or `correctable` (its `Next:` names a successor artifact, `correct-head`, `correct-observation`, `correct-source`, or a decision row with its authority);
   - a committed-bytes refusal that is neither fails the census, and is a card of the sweep, never an exemption;
   - an `unreachable` site carries its reason.
5. **The tables.** Classifications live in one module per lifecycle file, named `tests/refusal_routes_<stem>.py`:
   - each holds that file's classes keyed by function, or by function and message when one function's raises differ, and never by a bare line number;
   - each declares `COMPLETE = True` once its file is swept;
   - the census reads each table by name, and treats an absent module as an empty table;
   - this card creates only `tests/refusal_routes_review_cycle_phase_contract.py`, for the phase contract's three `TypeError`s, and declares it `COMPLETE`; IMPL-14 to IMPL-17 create theirs.
6. **The prospective rule.** The whole-tree test fails on any of:
   - an unswept site in a file whose table declares `COMPLETE`;
   - an unswept raise that was not unswept at this card's base: a new raise follows the rule at once;
   - a stale table key.
   Choose the base's keys so that unrelated line moves do not change them.
7. **The consumer-hit set.** Record, per file, the refusal sites consumers hit, each with the report that hit it, derived from that report's own Scope and sweep:
   - the in-census refusals of `OP-07`: `inner_redispatch`'s cycle refusal, and `round_close`'s `integrate/dirty`;
   - those of v61, v75, v81, v102, v123, v138, v142, v144, v153, v159 and v162;
   - abdiag's cycle numbering.
   IMPL-14 to IMPL-17 sweep these first.
8. **Placement.** If the module enters `tests.artifact_layout.lifecycle_test_population`, place it in the `NOT_IN_LANE` table of `tests/artifact_layout.py` with `_OUTSIDE_THE_LANE`.

Reuse: `CHAIN_STEPS` of `tests.test_consumer_chain_e2e`, read, never edited; the stated model's derived-population and known-class assertions.

A check your sandbox refuses is a pending check through `tools/writer_checks.py`, never a card failure.

#### Scope
- Files: `review-cycle/SKILL.md`, `tests/artifact_layout.py`
- New files: `tools/refusal_route.py`, `tests/test_refusal_route_census.py`, `tests/refusal_routes_review_cycle_phase_contract.py`
- Dependencies: none
- `OP-03`'s instances: `references/review-cycle-phase-contract.py`, classified here and never edited; `tools/round_close.py` (IMPL-14); `tools/round_evidence.py` (IMPL-15); `tools/wave_driver.py` (IMPL-16); `tools/inner_redispatch.py`, `tools/report_kit.py` and `tools/report_preflight.py` (IMPL-17). `OP-03`'s other `Area` path is the model `tests.test_admission_parity_census`, read only.
- Whole-tree readers this change reaches, run by name at integration:
  - `tests.test_refusal_route_census`, whole;
  - `tests.test_continuous_mode_contract.StepOwnershipTests`;
  - `tests.test_admission_parity_census`, whole;
  - `tests.test_lifecycle_path_census.LifecycleSinkCensusTests`;
  - `tests.test_artifact_layout`, whole;
  - `tests.test_skill_payload_budget`, whole;
  - `tests.test_skill_behaviour`, whole, on this agent's own tree, where the byte-neutral claim moves no recorded figure.

#### Definition of Done
- [ ] **OP-03's reading.** At this card's integration commit, it prints the six tool files and no longer `references/review-cycle-phase-contract.py`, where the planning base prints all seven.
- [ ] **Class sweep, by hand (`A-01`).** The reading above is the sweep; this card's share is the phase contract's three sites.
- [ ] **Negative controls.** In a temporary tree:
  - a planted `raise RoundCloseError("x")` in `tools/round_close.py` is returned;
  - the same raise ending with the tail is not returned;
  - with an `unreachable` reason it is not returned, and with a blank reason it is;
  - a `mirrored` or `correctable` key naming a deleted function raises, naming that key;
  - a new unswept raise in a file at its base count fails the whole-tree assertion, naming it.
- [ ] **The tail.** `tools/refusal_route.py` returns `Next: none at 16.12.67 — report it (toolkit-repair)` for no command at a tree whose `version.txt` reads `16.12.67`, and `Next: <command>` for a command.
- [ ] **Step table.** `wc -c < review-cycle/SKILL.md` prints `47791`, one existing row names `tools/refusal_route.py`, and `StepOwnershipTests` passes.
- [ ] **The consumer-hit set.** It names, for each listed report, at least one site and the report path, and each named site exists at this card's base.
- [ ] **Readers pass.** The whole-tree readers named in Scope pass at the round's result commit.
- [ ] **Assertion style.** New tests compare exact values with `assertEqual`.
- [ ] **Lint and types.** `python3 -m ruff format --check` and `python3 -m ruff check` exit 0 over the card's files, and `python3 -m mypy` exits 0.
- [ ] Existing tests pass.
- [ ] New tests cover the change.
- [ ] Local gate block passes.

#### Edge cases
- A message built in a variable and raised later is read through the variable's assignment, so a tail added there counts, and none added counts as none.
- A raise inside a function no chain step reaches is `unreachable` with its reason, never given a fabricated `Next:`.
- The tail names `toolkit-repair` only for the "none" form. A refusal with a lawful command never sends the consumer to report it.
- `tools/refusal_route.py` imports nothing from the seven files, so they can all import it.

#### Test scenarios
- **Unit:** a temporary tree with three planted raises (one tailed, one classified, one bare) returns exactly the bare one. Counting a `Next:` that sits mid-message as a tail reddens it.
- **Integration:** the whole tree passes the prospective rule at this card's integration commit: every pending site was pending at this card's base, and none is new.

#### Dependencies
- Blocked by: IMPL-6, IMPL-7
- Blocks: IMPL-14, IMPL-15, IMPL-16, IMPL-17, IMPL-20

### IMPL-12: the `Prior fix:` reader — `finding_class_errors` refuses a consumer-origin `CR-`, `LCR-` or `IV-` row with no `Prior fix:` clause, and `Prior fix: none found` without its census command, prospectively, with reader cases in `tests/test_falsifiable_card_contract.py`

**Source:** `docs/audits/operator-findings-20261203-1439-toolkit-repair.md#OP-04`
**Severity/Priority:** medium
**Workstream:** J — the Prior fix reader
**Wave:** 4
**Reasoning tier:** standard
**Requires:** isolated workspace
**Gate reader:** `tests/test_falsifiable_card_contract.py`
**Critical business path:** none — this repository's record declares no running application (`docs/plumbrule/critical-paths.md`)
**Test baseline:** `Ran 6627 tests in 768.9s across 168 modules (0 failed)`, `python3 tools/concurrent_test_run.py`, measured at `f204e94b89ddf1c012e4823b9a328f62be6e670a` on this host by the 16.12.67 release gate; the round's own integrated whole-tree run is its measurement. modules: `tests.test_falsifiable_card_contract` 5.7 s (239 tests), `tests.test_report_preflight` 51.2 s (74 tests). Read from `~/.local/state/plumbrule/gate-timings.jsonl` at `jobs` 18; the seconds figures are retained only to size the run.

#### Context

`finding_class_errors` in `tools/report_preflight.py` checks that a `CR-`, `LCR-` or `IV-` row declares its class and its origin. The staged-source and staged-verification readers already call it, on the staged subject only, so it never sweeps a committed report.

The source's reader is not deferred: a consumer-origin row without the clause is refused. The template sweep, `tests.test_falsifiable_card_contract.FindingClassTemplateTests`, runs the same reader over every worked row, IMPL-9's new one included. That row and this reader implement the one grammar in `## New Patterns This Guide Introduces`.

`tests/test_falsifiable_card_contract.py` is a gate reader of every staged role, so a red edit here blocks this round's own gates (`references/review-lifecycle.md` `#### A card can redden the reader that gates its own round`).

#### Reading at guide time

`docs/audits/operator-findings-20261203-1439-toolkit-repair.md#OP-04` — Read how: `python3 -c "import sys;from pathlib import Path;sys.path.insert(0,'.');from tools.report_preflight import finding_class_errors as f;B=chr(124);D=chr(96);N=chr(10);K=chr(58);w=lambda *c:B+B.join(c)+B+N;X='grep -n raise tools/x.py';T=lambda o:'## Findings'+N+w(' ID ',' Finding ')+w('---','---')+w(' CR-01 ',' a refusal names no route. First found by'+K+' '+o+'. Class'+K+' refusals name their route; sweep'+K+' '+D+X+D+'; instances'+K+' 1 ')+N+'## Expected effects'+N+w(' Finding ',' Observable ',' Read how ',' Value at emission ')+w('---','---','---','---')+w(' '+D+'docs/audits/x.md'+chr(35)+'CR-01'+D+' ',' raises ',' '+D+X+D+' ',' 1 instance'+K+' '+D+'tools/x.py'+K+'1'+D+'; target'+K+' 0 ');P=lambda p:Path(p).read_text(encoding='utf-8') if Path(p).is_file() else '';[print(p) for p,c in (('tools/report_preflight.py',f(T('consumer'))==[]),('pragmatic-review/SKILL.md','Prior fix'+K not in P('pragmatic-review/SKILL.md')),('toolkit-repair/SKILL.md','Prior fix'+K not in P('toolkit-repair/SKILL.md'))) if c]"` — from the toolkit root; the reader value is exact, the list `finding_class_errors` returns, and the same synthetic row with an unknown origin word returns one error at `b5cefbd5`, so the row reaches the reader; proxy: `Prior fix:` as a substring of the two skill files; negative control: a stand-in `pragmatic-review/SKILL.md` that adds "Before reviewing, read the prior fixes of the class." without the clause → `pragmatic-review/SKILL.md` still printed (E-20); unreached: {`tools/report_preflight.py`, `toolkit-repair/SKILL.md`}. Positive control: a stand-in reader refusing that row, with both skill texts carrying the clause → no output (E-20)

Value at emission: 3 instances: `tools/report_preflight.py`, `pragmatic-review/SKILL.md`, `toolkit-repair/SKILL.md`; target: 0

The two lines above are the source cell and its value, verbatim. Re-run at the planning base, the reading prints its three paths (`plan/runs/base-op04.out`). The reader value is exact: the synthetic, otherwise complete `CR-01` row with origin `consumer` and no clause returns `[]` at the planning base. This card removes `tools/report_preflight.py` from the reading by making that return an error. The two skill files leave with IMPL-9, and both cards together reach the target, nothing printed.

#### What to do

1. **The reader.** In `tools/report_preflight.py`, `finding_class_errors` adds two refusals:
   - a `CR-`, `LCR-` or `IV-` row whose `First found by` word is `consumer` and which carries no `Prior fix:` clause;
   - a `Prior fix: none found` clause with no backticked census command after it.
   Accept the clause in the guide's grammar: one or more ref-and-relation clauses, or exactly one `none found` clause. Leave every other row's result unchanged.
2. **Prospective.** The rule reads the staged subject and the documented templates only, as the class rule does. No committed report is swept, so v161's, v162's and v163's consumer rows stay as committed.
3. **Reader cases.** In `tests/test_falsifiable_card_contract.py`:
   - a consumer row without the clause gives one error naming `Prior fix`;
   - with a relation clause, none;
   - `none found` with a command, none, and without one, one error;
   - a `review` row without the clause, none;
   - an `IV-` row with origin `consumer` and no clause, one error, with the clause still before `Reach:`.

Reuse: `finding_classes`' existing row and clause parsing, extended, never duplicated.

A check your sandbox refuses is a pending check through `tools/writer_checks.py`, never a card failure.

#### Scope
- Files: `tools/report_preflight.py`, `tests/test_falsifiable_card_contract.py`
- New files: none
- Dependencies: none
- `OP-04`'s instances: `tools/report_preflight.py`, in this card; `pragmatic-review/SKILL.md` and `toolkit-repair/SKILL.md`, in IMPL-9.
- Whole-tree readers this change reaches, run by name at integration:
  - `tests.test_falsifiable_card_contract`, whole;
  - `tests.test_report_preflight`, whole;
  - `tests.test_report_content_contract`, `tests.test_report_content_contract_2` and `tests.test_report_content_contract_3`, each whole;
  - `tests.test_lifecycle_path_census.LifecycleSinkCensusTests`.

#### Definition of Done
- [ ] **OP-04's reading.** At this card's integration commit, it no longer prints `tools/report_preflight.py`, where the planning base prints it. With IMPL-9 integrated, it prints nothing, which is its target.
- [ ] **Class sweep, by hand (`A-01`).** The reading above is the sweep; this card's share is the reader.
- [ ] **The reader cases.** The five cases of What to do step 3 return their stated errors exactly.
- [ ] **Prospective.** The staged-source gate refuses a staged consumer-origin row without the clause. `tests.test_falsifiable_card_contract` passes over every committed report it reads, unchanged.
- [ ] **The template.** IMPL-9's worked row passes the reader, with both cards integrated.
- [ ] **Readers pass.** The whole-tree readers named in Scope pass at the round's result commit.
- [ ] **Assertion style.** New tests compare exact values with `assertEqual`.
- [ ] **Lint and types.** `python3 -m ruff format --check` and `python3 -m ruff check` exit 0 over the card's files, and `python3 -m mypy` exits 0.
- [ ] Existing tests pass.
- [ ] New tests cover the change.
- [ ] Local gate block passes.

#### Edge cases
- A clause hidden in an HTML comment or struck through declares nothing, as the class and origin clauses already read.
- An origin `consumer — v163` with an evidence suffix still selects the rule: the word decides, not the suffix.
- A row naming two origins is judged by the first its report states (`references/finding-class.md`).

#### Test scenarios
- **Unit:** the source's synthetic `CR-01` row with origin `consumer` returns one error. Removing the new check returns `[]` and reddens the test.
- **Integration:** staging a source report with a consumer row and no clause in a temporary clone makes the staged-source gate refuse it, naming the row.

#### Dependencies
- Blocked by: IMPL-6, IMPL-7
- Blocks: IMPL-17, IMPL-19

### IMPL-13: the terminal-cell census rule — `unshaped_consumer_reports` honours a `NO_CHAIN_SHAPE` reason only for the ten reports it holds at emission, and shapes a cited consumer report only by its cells in both layouts that reach `terminal`

**Source:** `docs/audits/operator-findings-20261203-1439-toolkit-repair.md#OP-06`
**Severity/Priority:** medium
**Workstream:** K — the terminal-cell census rule
**Wave:** 4
**Reasoning tier:** standard
**Requires:** isolated workspace
**Critical business path:** none — this repository's record declares no running application (`docs/plumbrule/critical-paths.md`)
**Test baseline:** `Ran 6627 tests in 768.9s across 168 modules (0 failed)`, `python3 tools/concurrent_test_run.py`, measured at `f204e94b89ddf1c012e4823b9a328f62be6e670a` on this host by the 16.12.67 release gate; the round's own integrated whole-tree run is its measurement. modules: `tests.test_consumer_chain_e2e` 247.0 s (26 tests). Read from `~/.local/state/plumbrule/gate-timings.jsonl` at `jobs` 18; the seconds figures are retained only to size the run.

#### Context

`unshaped_consumer_reports` reads the newest release's `CHANGELOG.md` section and returns each cited consumer report that has neither a matrix cell nor a `NO_CHAIN_SHAPE` reason. Today it does two things the source forbids (E-11):
- it honours any reason, even one planted for a new report;
- it accepts a single-layout cell that stops at `launch-verify`.

All ten `NO_CHAIN_SHAPE` entries (v151–v163) skip a cell to `terminal`, and `G-435-Q1` forbids a new one.

At the planning base, `CHAIN_MATRIX` cites v142 and v144 only through a cell in the `new` layout. So under the stricter rule, the historical assertions that release 16.12.47 is shaped change value. This card restates them to the new exact values, and adds no cell or exemption to make them pass.

#### Reading at guide time

`docs/audits/operator-findings-20261203-1439-toolkit-repair.md#OP-06` — Read how: `python3 -c "import sys,tempfile,shutil;from pathlib import Path;sys.path.insert(0,'.');import tests.test_consumer_chain_e2e as m;f=m.unshaped_consumer_reports;R='docs/audits/pragmatic-review-report-v999.md';W=Path(tempfile.mkdtemp());(W/'docs/audits').mkdir(parents=True);(W/'CHANGELOG.md').write_text('## [16.12.99] - 2026-12-04'+chr(10)+chr(10)+'- a consumer fix ([v999]('+R+'))'+chr(10),encoding='utf-8');(W/R).write_text('# v999'+chr(10)+chr(10)+'- **Scope:** a defect a consumer session reported'+chr(10)+chr(10)+'## Summary'+chr(10),encoding='utf-8');m.NO_CHAIN_SHAPE[R]='stand-in exemption';a=f(W,'16.12.99',());del m.NO_CHAIN_SHAPE[R];c=next(x for x in m.CHAIN_MATRIX if x.layout=='legacy')._replace(steps=('package','prepare','close-round','report','launch-verify'),provenance=(R+'#CR-01',));b=f(W,'16.12.99',(c,));shutil.rmtree(W);S=Path('toolkit-repair/SKILL.md');K=S.read_text(encoding='utf-8') if S.is_file() else '';[print(p) for p,v in (('tests/test_consumer_chain_e2e.py',a==[] or b==[]),('toolkit-repair/SKILL.md',not all(s in K for s in ('consumer-copy','exit 97','refused variant')))) if v]"` — from the toolkit root; the reader values are exact, the lists `unshaped_consumer_reports` returns, and with no cell and no reason it returns the planted report, so the report reaches the reader; proxy: three substrings of `toolkit-repair/SKILL.md`; negative control: a stand-in skill naming `consumer-copy` and `exit 97` but no refused variant → `toolkit-repair/SKILL.md` still printed (E-20); unreached: {`tests/test_consumer_chain_e2e.py`}. Positive control: a stand-in `unshaped_consumer_reports` that honours only the ten held reasons and shapes a report only by cells in both layouts that reach `terminal`, with the skill text → no output, while a report with both layouts' cells to `terminal` is still accepted (E-20)

Value at emission: 2 instances: `tests/test_consumer_chain_e2e.py`, `toolkit-repair/SKILL.md`; target: 0

The two lines above are the source cell and its value, verbatim. Re-run at the planning base, the reading prints its two paths (`plan/runs/base-op06.out`): the planted reason is honoured, and the single legacy cell to `launch-verify` is accepted. This card removes `tests/test_consumer_chain_e2e.py` from it: the planted reason no longer shapes, and the short cell no longer shapes. `toolkit-repair/SKILL.md` leaves with IMPL-10, and both cards together reach the target, nothing printed.

#### What to do

1. **Honour only the ten.** A `NO_CHAIN_SHAPE` reason counts only for the ten reports the dict holds at emission. Name them once, in a frozen set beside the dict, so a key added later is not honoured.
2. **Shape only by terminal cells in both layouts.** A cited consumer report is shaped only when the cells citing it include one per layout, `legacy` and `new`, each with steps ending at `terminal`.
3. **Restate the history.** Restate the exact values of `UnshapedConsumerReportTests`' historical assertions under the stricter rule. For instance, release 16.12.47 now names v142, whose only cell runs the `new` layout. Never add a cell or an exemption to keep an old value.
4. **Restate the fixtures.** Write the single-cell provenance tests (`citing_cell`, `test_bare_report_path_provenance_cites_it_for_every_matrix_cell`) as layout pairs reaching `terminal`, and keep a single-cell case as the negative control.
5. **The newest release.** `test_newest_release_section_is_shaped` passes on the newest section as it stands at this card's integration commit.

Reuse: `THROUGH_TERMINAL`, `CHAIN_MATRIX` and `_CONSUMER_LABEL` as they are.

A check your sandbox refuses is a pending check through `tools/writer_checks.py`, never a card failure; the end-to-end module's Git children may be one, and the final close runs it.

#### Scope
- Files: `tests/test_consumer_chain_e2e.py`
- New files: none
- Dependencies: none
- `OP-06`'s instances: `tests/test_consumer_chain_e2e.py`, in this card; `toolkit-repair/SKILL.md`, in IMPL-10.
- Whole-tree readers this change reaches, run by name at integration: `tests.test_consumer_chain_e2e.UnshapedConsumerReportTests`, and the class checking every matrix cell's module and steps; `tests.test_refusal_route_census`, whole (it reads `CHAIN_STEPS`). The final close runs `tests.test_consumer_chain_e2e` whole.

#### Definition of Done
- [ ] **OP-06's reading.** At this card's integration commit, it no longer prints `tests/test_consumer_chain_e2e.py`, where the planning base prints it. With IMPL-10 integrated, it prints nothing, which is its target.
- [ ] **Class sweep, by hand (`A-01`).** The reading above is the sweep; this card's share is the census rule.
- [ ] **The ten.** `sorted(NO_CHAIN_SHAPE)` is byte-identical to the planning base's ten keys, and a reason planted under an eleventh key leaves that report unshaped.
- [ ] **Both layouts.** A report cited by one `terminal` cell per layout is shaped. One cited by a single cell, or by two cells of one layout, or by any cell ending before `terminal`, is unshaped.
- [ ] **History.** Every restated historical assertion compares the exact list the stricter rule returns, and no `CHAIN_MATRIX` cell or `NO_CHAIN_SHAPE` key was added by this card.
- [ ] **Readers pass.** The whole-tree readers named in Scope pass at the round's result commit.
- [ ] **Assertion style.** New tests compare exact values with `assertEqual`.
- [ ] **Lint and types.** `python3 -m ruff format --check` and `python3 -m ruff check` exit 0 over the card's files, and `python3 -m mypy` exits 0.
- [ ] Existing tests pass.
- [ ] New tests cover the change.
- [ ] Local gate block passes.

#### Edge cases
- A report cited by a bare report path, with no `#ID`, is still cited, as at the planning base.
- A report whose labelled line says "no consumer" is not a consumer report, as at the planning base.
- A release section with no consumer report returns `[]` under both rules.

#### Test scenarios
- **Unit:** a synthetic release citing one consumer report with one legacy cell to `launch-verify` returns that report. Restoring the planning base's single-cell rule returns `[]` and reddens it.
- **Integration:** `test_newest_release_section_is_shaped` passes at the round's result commit, with IMPL-7's and IMPL-20's cells in the matrix.

#### Dependencies
- Blocked by: IMPL-6, IMPL-7
- Blocks: IMPL-20

### IMPL-14: `tools/round_close.py`'s refusals name their lawful next step — the consumer-hit refusals first (`integrate/dirty`, and the sites v75, v102, v123, v142, v144, v159 and v162 hit), then the rest of its 367 raise sites, each ending with the tail or classified, and its table declares the file complete

**Source:** `docs/audits/operator-findings-20261203-1439-toolkit-repair.md#OP-03`
**Severity/Priority:** critical
**Workstream:** L — the round_close refusal sweep
**Wave:** 5
**Reasoning tier:** high
**Requires:** isolated workspace
**Critical business path:** none — this repository's record declares no running application (`docs/plumbrule/critical-paths.md`)
**Test baseline:** `Ran 6627 tests in 768.9s across 168 modules (0 failed)`, `python3 tools/concurrent_test_run.py`, measured at `f204e94b89ddf1c012e4823b9a328f62be6e670a` on this host by the 16.12.67 release gate; the round's own integrated whole-tree run is its measurement. modules: `tests.test_round_close` 136.2 s (188 tests), `tests.test_round_close_2` 234.3 s (134 tests). Read from `~/.local/state/plumbrule/gate-timings.jsonl` at `jobs` 18; the seconds figures are retained only to size the run.

#### Context

`tools/round_close.py` holds 367 of the 1,135 raise sites, in 96 functions (`plan/runs/op03-raise-census.txt`). Among them are refusals consumers hit:
- the `integrate/dirty` refusal tells the integrator to "stage the integrator's other bytes afterwards", a step the working route does not take: a gap commit adopted at `launch-verify` (`OP-07`, E-14);
- v123's `resume` pointed at an `observe` that also refused;
- v75's draft preflight passed a verification that `observe` refused;
- v142's, v144's, v159's and v162's refusals of committed reports.

IMPL-11's consumer-hit set lists them by function, with the report that hit each. Its census reads this file's table, `tests/refusal_routes_round_close.py`, which this card creates.

#### Reading at guide time

`docs/audits/operator-findings-20261203-1439-toolkit-repair.md#OP-03` — Read how: `python3 -c "import ast,sys,importlib.util as u;from pathlib import Path;sys.path.insert(0,'.');S='tests.test_refusal_route_census';M=__import__(S,fromlist=['x']) if u.find_spec(S) else None;F=getattr(M,'refusal_route_census',None);C=('tools/round_close.py','tools/round_evidence.py','tools/wave_driver.py','tools/inner_redispatch.py','tools/report_kit.py','tools/report_preflight.py','references/review-cycle-phase-contract.py');E=('Error','Refusal','Blocked');G=lambda n:isinstance(n,ast.Raise) and isinstance(n.exc,ast.Call) and n.exc.args and (getattr(n.exc.func,'id',None) or getattr(n.exc.func,'attr','')).endswith(E);B=lambda p:[n.lineno for n in ast.walk(ast.parse(Path(p).read_text(encoding='utf-8'))) if G(n) and 'Next:' not in ast.unparse(n.exc.args[0])];L=sorted({s.split(':')[0] for s in F(Path('.'))}) if F else [p for p in C if B(p)];print(chr(10).join(L))"` — from the toolkit root; proxy: the source text of a raise's first argument stands in for its message, so a message built in a variable and raised later reads as naming nothing, until the census module replaces it; negative control: a stand-in `references/review-cycle-phase-contract.py` whose three raises end with `Next: none at 16.12.67 — report it (toolkit-repair)` → that file not printed (E-20); unreached: {`tools/round_close.py`, `tools/round_evidence.py`, `tools/wave_driver.py`, `tools/inner_redispatch.py`, `tools/report_kit.py`, `tools/report_preflight.py`}. Positive control: a stand-in census module whose `refusal_route_census` returns `[]` → no output (E-20)

Value at emission: 7 instances: `tools/round_close.py`, `tools/round_evidence.py`, `tools/wave_driver.py`, `tools/inner_redispatch.py`, `tools/report_kit.py`, `tools/report_preflight.py`, `references/review-cycle-phase-contract.py`; target: 0

The two lines above are the source cell and its value, verbatim. Re-run at the planning base, the reading prints the seven files (`plan/runs/base-op03.out`). After IMPL-11 it prints the six tool files, through `refusal_route_census`. This card removes `tools/round_close.py` from it. The target, nothing printed, is reached when IMPL-14 to IMPL-17 have all swept their files.

#### What to do

1. **Consumer hits first.** For each site IMPL-11's set lists in `tools/round_close.py`:
   - the message ends with the tail from `tools/refusal_route.py`, naming the exact lawful command;
   - a refusal of committed lifecycle bytes is classified `mirrored`, naming the committing step that runs the same predicate first, or `correctable`, with its `Next:` naming the correction (`correct-head`, `correct-observation`, `correct-source`, a successor artifact, or a decision row with its authority);
   - `integrate/dirty` names, in its tail, the gap commit adopted at `launch-verify` (`--integration-path P --integration-repair 'P=… <sha7>'`), in place of "stage the integrator's other bytes afterwards".
2. **Then the rest of the file.**
   - Each raise a chain step reaches (`CHAIN_STEPS`) ends with the tail: an exact command where a lawful route exists, the `none at <version>` form where none does.
   - A raise no consumer can meet is classified `unreachable`, with its reason.
   - A refusal of committed bytes that is neither `mirrored` nor `correctable` gets its mirror or its correction route, if both lie in this file. Otherwise the card's report row names it, with the card it owes. It is never classified away.
3. **Append, never reword.** The tail goes at the end of the message. The refusal's condition and its existing text stay, so a test reading the old text by substring or regex stays green. A test in this card's Files that compares a whole message is updated to the new whole message.
4. **The table.** Create `tests/refusal_routes_round_close.py`, holding this file's classes in IMPL-11's convention, and declare `COMPLETE = True` once no site is pending.
5. **Foreign tests.** A test outside this card's Files that compares one of its messages whole is named, by path, in the card's report row. The integration owner repairs it under a declared `--integration-path`.

Reuse: `tools/refusal_route.py`'s tail (IMPL-11); the existing correction subcommands of `tools/round_close.py`, named, never re-implemented.

A check your sandbox refuses is a pending check through `tools/writer_checks.py`, never a card failure.

#### Scope
- Files: `tools/round_close.py`, `tests/test_round_close.py`, `tests/test_round_close_2.py`
- New files: `tests/refusal_routes_round_close.py`
- Dependencies: none
- `OP-03`'s instances: `tools/round_close.py`, in this card; `tools/round_evidence.py` (IMPL-15); `tools/wave_driver.py` (IMPL-16); `tools/inner_redispatch.py`, `tools/report_kit.py` and `tools/report_preflight.py` (IMPL-17); `references/review-cycle-phase-contract.py` (IMPL-11). `OP-03`'s other `Area` path is the model `tests.test_admission_parity_census`, read only.
- Whole-tree readers this change reaches, run by name at integration:
  - `tests.test_refusal_route_census`, whole;
  - `tests.test_round_close` and `tests.test_round_close_2`, each whole;
  - `tests.test_admission_parity_census`, whole;
  - `tests.test_lifecycle_path_census.LifecycleSinkCensusTests`;
  - `tests.test_attempt_identity_census`, whole.
  The final close's whole-tree gate runs the end-to-end modules, the `test_terminal_owner*` modules and `tests.test_source_reports_correction_e2e` whole.

#### Definition of Done
- [ ] **OP-03's reading.** At this card's integration commit, it no longer prints `tools/round_close.py`, where IMPL-11's integration prints it.
- [ ] **Class sweep, by hand (`A-01`).** `refusal_route_census(Path('.'))` returns no `tools/round_close.py:` site, and `tests/refusal_routes_round_close.py` declares `COMPLETE = True`. The card's report row counts the file's sites as tailed, classified or owed.
- [ ] **Consumer hits.** Every site IMPL-11's set lists in this file ends with a tail naming an exact command. OP-07's reading no longer prints `tools/round_close.py`, because the `integrate/dirty` message no longer says "other bytes afterwards".
- [ ] **Committed bytes.** Every refusal of committed lifecycle bytes in this file is classified `mirrored` or `correctable`, or named in the card's report row with the card it owes.
- [ ] **Conditions unchanged.** Every existing test asserting when one of this file's refusals fires passes with its assertion on the condition unchanged.
- [ ] **Readers pass.** The whole-tree readers named in Scope pass at the round's result commit.
- [ ] **Assertion style.** New tests compare exact values with `assertEqual`.
- [ ] **Lint and types.** `python3 -m ruff format --check` and `python3 -m ruff check` exit 0 over the card's files, and `python3 -m mypy` exits 0.
- [ ] Existing tests pass.
- [ ] New tests cover the change.
- [ ] Local gate block passes.

#### Edge cases
- A refusal whose lawful route depends on the caller's state names the exact command with that state's placeholder spelled as the CLI spells it (`<verification report>`), never prose.
- The `integrate/dirty` refusal still fires on exactly the same pending bytes; only its route changes.
- A raise inside `argparse` error handling that a consumer never meets is `unreachable`, with its reason, never given a fabricated route.

#### Test scenarios
- **Unit:** `integrate` with an unrelated pending path refuses, and the message ends with `Next:` naming `--integration-repair`. Reverting the tail reddens the test.
- **Integration:** `tests.test_refusal_route_census` passes with this file `COMPLETE`. Removing one tail reddens it, naming that `path:line`.

#### Dependencies
- Blocked by: IMPL-11
- Blocks: IMPL-19

### IMPL-15: `tools/round_evidence.py`'s refusals name their lawful next step — the consumer-hit refusals first (plan-admission against `prepare` and `declare`, v61 and v81), then the rest of its 334 raise sites, each ending with the tail or classified, and its table declares the file complete

**Source:** `docs/audits/operator-findings-20261203-1439-toolkit-repair.md#OP-03`
**Severity/Priority:** critical
**Workstream:** M — the round_evidence refusal sweep
**Wave:** 5
**Reasoning tier:** high
**Requires:** isolated workspace
**Critical business path:** none — this repository's record declares no running application (`docs/plumbrule/critical-paths.md`)
**Test baseline:** `Ran 6627 tests in 768.9s across 168 modules (0 failed)`, `python3 tools/concurrent_test_run.py`, measured at `f204e94b89ddf1c012e4823b9a328f62be6e670a` on this host by the 16.12.67 release gate; the round's own integrated whole-tree run is its measurement. modules: `tests.test_round_evidence` 142.8 s (235 tests). Read from `~/.local/state/plumbrule/gate-timings.jsonl` at `jobs` 18; the seconds figures are retained only to size the run.

#### Context

`tools/round_evidence.py` holds 334 of the 1,135 raise sites, in 64 functions. They are 263 `RoundEvidenceError`, 64 `ValueError`, 3 `OwnershipRefusal`, 3 `HostGateRefusal` and one `FileExistsError` (`plan/runs/op03-raise-census.txt`).

Among them are the [parity] refusals v61 and v81 hit. Guide-time `plan-admission` admitted an agent line that `prepare` and `declare` then refused. IMPL-11's consumer-hit set lists them by function.

#### Reading at guide time

`docs/audits/operator-findings-20261203-1439-toolkit-repair.md#OP-03` — Read how: `python3 -c "import ast,sys,importlib.util as u;from pathlib import Path;sys.path.insert(0,'.');S='tests.test_refusal_route_census';M=__import__(S,fromlist=['x']) if u.find_spec(S) else None;F=getattr(M,'refusal_route_census',None);C=('tools/round_close.py','tools/round_evidence.py','tools/wave_driver.py','tools/inner_redispatch.py','tools/report_kit.py','tools/report_preflight.py','references/review-cycle-phase-contract.py');E=('Error','Refusal','Blocked');G=lambda n:isinstance(n,ast.Raise) and isinstance(n.exc,ast.Call) and n.exc.args and (getattr(n.exc.func,'id',None) or getattr(n.exc.func,'attr','')).endswith(E);B=lambda p:[n.lineno for n in ast.walk(ast.parse(Path(p).read_text(encoding='utf-8'))) if G(n) and 'Next:' not in ast.unparse(n.exc.args[0])];L=sorted({s.split(':')[0] for s in F(Path('.'))}) if F else [p for p in C if B(p)];print(chr(10).join(L))"` — from the toolkit root; proxy: the source text of a raise's first argument stands in for its message, so a message built in a variable and raised later reads as naming nothing, until the census module replaces it; negative control: a stand-in `references/review-cycle-phase-contract.py` whose three raises end with `Next: none at 16.12.67 — report it (toolkit-repair)` → that file not printed (E-20); unreached: {`tools/round_close.py`, `tools/round_evidence.py`, `tools/wave_driver.py`, `tools/inner_redispatch.py`, `tools/report_kit.py`, `tools/report_preflight.py`}. Positive control: a stand-in census module whose `refusal_route_census` returns `[]` → no output (E-20)

Value at emission: 7 instances: `tools/round_close.py`, `tools/round_evidence.py`, `tools/wave_driver.py`, `tools/inner_redispatch.py`, `tools/report_kit.py`, `tools/report_preflight.py`, `references/review-cycle-phase-contract.py`; target: 0

The two lines above are the source cell and its value, verbatim. Re-run at the planning base, the reading prints the seven files (`plan/runs/base-op03.out`). This card removes `tools/round_evidence.py` from it, and the target, nothing printed, is reached when IMPL-14 to IMPL-17 have all swept their files.

#### What to do

1. **Consumer hits first.** For each site IMPL-11's set lists in `tools/round_evidence.py`, the message ends with the tail naming the exact lawful command. A refusal of committed bytes is classified `mirrored` or `correctable`, as IMPL-14's step 1 states.
2. **Then the rest of the file**, by IMPL-14's step 2:
   - a `ValueError` or `FileExistsError` raised only on an argument or file misuse no chain step makes is `unreachable`, with its reason;
   - a host-gate refusal that names its lock already names its route, and ends with the tail too.
3. **Append, never reword**, as IMPL-14's step 3 states.
4. **The table.** Create `tests/refusal_routes_round_evidence.py`, and declare `COMPLETE = True` once no site is pending.
5. **Foreign tests**, as IMPL-14's step 5 states.

Reuse: `tools/refusal_route.py`'s tail (IMPL-11).

A check your sandbox refuses is a pending check through `tools/writer_checks.py`, never a card failure.

#### Scope
- Files: `tools/round_evidence.py`, `tests/test_round_evidence.py`
- New files: `tests/refusal_routes_round_evidence.py`
- Dependencies: none
- `OP-03`'s instances: `tools/round_evidence.py`, in this card; the other six files in IMPL-11, IMPL-14, IMPL-16 and IMPL-17. `OP-03`'s other `Area` path is the model `tests.test_admission_parity_census`, read only.
- Whole-tree readers this change reaches, run by name at integration:
  - `tests.test_refusal_route_census`, whole;
  - `tests.test_round_evidence`, whole;
  - `tests.test_admission_parity_census`, whole;
  - `tests.test_host_gate_lock`, whole;
  - `tests.test_attempt_identity_census`, whole.

#### Definition of Done
- [ ] **OP-03's reading.** At this card's integration commit, it no longer prints `tools/round_evidence.py`, where IMPL-11's integration prints it.
- [ ] **Class sweep, by hand (`A-01`).** `refusal_route_census(Path('.'))` returns no `tools/round_evidence.py:` site, and `tests/refusal_routes_round_evidence.py` declares `COMPLETE = True`. The card's report row counts the file's sites as tailed, classified or owed.
- [ ] **Consumer hits.** Every site IMPL-11's set lists in this file ends with a tail naming an exact command.
- [ ] **Committed bytes.** Every refusal of committed lifecycle bytes in this file is classified `mirrored` or `correctable`, or named in the card's report row with the card it owes.
- [ ] **Conditions unchanged.** Every existing test asserting when one of this file's refusals fires passes with its assertion on the condition unchanged.
- [ ] **Readers pass.** The whole-tree readers named in Scope pass at the round's result commit.
- [ ] **Assertion style.** New tests compare exact values with `assertEqual`.
- [ ] **Lint and types.** `python3 -m ruff format --check` and `python3 -m ruff check` exit 0 over the card's files, and `python3 -m mypy` exits 0.
- [ ] Existing tests pass.
- [ ] New tests cover the change.
- [ ] Local gate block passes.

#### Edge cases
- `plan-admission`'s ownership refusal names the guide edit that clears it while the guide is editable. That is its lawful route, and it ends with it.
- A refusal raised while the guide is already committed names its committed-artifact correction, never an edit of the guide.
- `HostGateRefusal`'s exit statuses 75, 78 and 130 are unchanged.

#### Test scenarios
- **Unit:** `plan-admission` on a guide whose agent line omits a scoped path refuses, ending with `Next:`. Removing the tail reddens the test.
- **Integration:** `tests.test_refusal_route_census` passes with this file `COMPLETE`.

#### Dependencies
- Blocked by: IMPL-11
- Blocks: IMPL-19

### IMPL-16: `tools/wave_driver.py`'s refusals name their lawful next step — the consumer-hit refusals first (the evidence-only batches of v138, the replan admission of v153, `prepare`'s v61, v81, v102, v144 and v159), then the rest of its 240 raise sites, each ending with the tail or classified, and its table declares the file complete

**Source:** `docs/audits/operator-findings-20261203-1439-toolkit-repair.md#OP-03`
**Severity/Priority:** critical
**Workstream:** N — the wave_driver refusal sweep
**Wave:** 5
**Reasoning tier:** high
**Requires:** isolated workspace
**Critical business path:** none — this repository's record declares no running application (`docs/plumbrule/critical-paths.md`)
**Test baseline:** `Ran 6627 tests in 768.9s across 168 modules (0 failed)`, `python3 tools/concurrent_test_run.py`, measured at `f204e94b89ddf1c012e4823b9a328f62be6e670a` on this host by the 16.12.67 release gate; the round's own integrated whole-tree run is its measurement. modules: `tests.test_wave_driver` 148.2 s (183 tests), `tests.test_wave_driver_2` 231.1 s (118 tests), `tests.test_wave_driver_routes` 24.4 s (19 tests). Read from `~/.local/state/plumbrule/gate-timings.jsonl` at `jobs` 18; the seconds figures are retained only to size the run.

#### Context

`tools/wave_driver.py` holds 240 of the 1,135 raise sites, in 68 functions: 231 `WaveDriverError`, 8 `ValueError` and one `InnerRedispatchError`. Among them are the refusals v138, v153, v61, v81, v102, v144 and v159 hit, which IMPL-11's consumer-hit set lists by function.

The final close's `readings` step, which refreshes Claude models with no runtime condition, is `OP-07`'s site. It is not a refusal, and this card leaves it to IMPL-19's review.

#### Reading at guide time

`docs/audits/operator-findings-20261203-1439-toolkit-repair.md#OP-03` — Read how: `python3 -c "import ast,sys,importlib.util as u;from pathlib import Path;sys.path.insert(0,'.');S='tests.test_refusal_route_census';M=__import__(S,fromlist=['x']) if u.find_spec(S) else None;F=getattr(M,'refusal_route_census',None);C=('tools/round_close.py','tools/round_evidence.py','tools/wave_driver.py','tools/inner_redispatch.py','tools/report_kit.py','tools/report_preflight.py','references/review-cycle-phase-contract.py');E=('Error','Refusal','Blocked');G=lambda n:isinstance(n,ast.Raise) and isinstance(n.exc,ast.Call) and n.exc.args and (getattr(n.exc.func,'id',None) or getattr(n.exc.func,'attr','')).endswith(E);B=lambda p:[n.lineno for n in ast.walk(ast.parse(Path(p).read_text(encoding='utf-8'))) if G(n) and 'Next:' not in ast.unparse(n.exc.args[0])];L=sorted({s.split(':')[0] for s in F(Path('.'))}) if F else [p for p in C if B(p)];print(chr(10).join(L))"` — from the toolkit root; proxy: the source text of a raise's first argument stands in for its message, so a message built in a variable and raised later reads as naming nothing, until the census module replaces it; negative control: a stand-in `references/review-cycle-phase-contract.py` whose three raises end with `Next: none at 16.12.67 — report it (toolkit-repair)` → that file not printed (E-20); unreached: {`tools/round_close.py`, `tools/round_evidence.py`, `tools/wave_driver.py`, `tools/inner_redispatch.py`, `tools/report_kit.py`, `tools/report_preflight.py`}. Positive control: a stand-in census module whose `refusal_route_census` returns `[]` → no output (E-20)

Value at emission: 7 instances: `tools/round_close.py`, `tools/round_evidence.py`, `tools/wave_driver.py`, `tools/inner_redispatch.py`, `tools/report_kit.py`, `tools/report_preflight.py`, `references/review-cycle-phase-contract.py`; target: 0

The two lines above are the source cell and its value, verbatim. Re-run at the planning base, the reading prints the seven files (`plan/runs/base-op03.out`). This card removes `tools/wave_driver.py` from it, and the target, nothing printed, is reached when IMPL-14 to IMPL-17 have all swept their files.

#### What to do

1. **Consumer hits first.** For each site IMPL-11's set lists in `tools/wave_driver.py`, the message ends with the tail naming the exact lawful command. A refusal of committed bytes is classified `mirrored` or `correctable`, as IMPL-14's step 1 states. `WAVE_DRIVER_MIXED_WAVE` already names its route ("prepare the native and the delegated cards as separate `--cards` runs"), and ends with it as its tail.
2. **Then the rest of the file**, by IMPL-14's step 2.
3. **Append, never reword**, as IMPL-14's step 3 states. The final close's `readings` branch keeps its code.
4. **The table.** Create `tests/refusal_routes_wave_driver.py`, and declare `COMPLETE = True` once no site is pending.
5. **Foreign tests**, as IMPL-14's step 5 states.

Reuse: `tools/refusal_route.py`'s tail (IMPL-11).

A check your sandbox refuses is a pending check through `tools/writer_checks.py`, never a card failure.

#### Scope
- Files: `tools/wave_driver.py`, `tests/test_wave_driver.py`, `tests/test_wave_driver_2.py`, `tests/test_wave_driver_routes.py`
- New files: `tests/refusal_routes_wave_driver.py`
- Dependencies: none
- `OP-03`'s instances: `tools/wave_driver.py`, in this card; the other six files in IMPL-11, IMPL-14, IMPL-15 and IMPL-17. `OP-03`'s other `Area` path is the model `tests.test_admission_parity_census`, read only.
- Whole-tree readers this change reaches, run by name at integration:
  - `tests.test_refusal_route_census`, whole;
  - `tests.test_wave_driver_routes`, whole;
  - `tests.test_wave_driver` and `tests.test_wave_driver_2`, the classes the diff touches;
  - `tests.test_admission_parity_census`, whole;
  - `tests.test_attempt_identity_census`, whole.
  The final close's whole-tree gate runs both `test_wave_driver` modules and the end-to-end modules whole.

#### Definition of Done
- [ ] **OP-03's reading.** At this card's integration commit, it no longer prints `tools/wave_driver.py`, where IMPL-11's integration prints it.
- [ ] **Class sweep, by hand (`A-01`).** `refusal_route_census(Path('.'))` returns no `tools/wave_driver.py:` site, and `tests/refusal_routes_wave_driver.py` declares `COMPLETE = True`. The card's report row counts the file's sites as tailed, classified or owed.
- [ ] **Consumer hits.** Every site IMPL-11's set lists in this file ends with a tail naming an exact command.
- [ ] **Committed bytes.** Every refusal of committed lifecycle bytes in this file is classified `mirrored` or `correctable`, or named in the card's report row with the card it owes.
- [ ] **Conditions unchanged.** Every existing test asserting when one of this file's refusals fires passes with its assertion on the condition unchanged, and OP-07's reading still prints `tools/wave_driver.py` (its `readings` site is IMPL-19's to file).
- [ ] **Readers pass.** The whole-tree readers named in Scope pass at the round's result commit.
- [ ] **Assertion style.** New tests compare exact values with `assertEqual`.
- [ ] **Lint and types.** `python3 -m ruff format --check` and `python3 -m ruff check` exit 0 over the card's files, and `python3 -m mypy` exits 0.
- [ ] Existing tests pass.
- [ ] New tests cover the change.
- [ ] Local gate block passes.

#### Edge cases
- A `launch-verify` refusal for a missing protected capability ends with the tail naming `protected_runtime_record.py --preflight`, its lawful check, never a lower model.
- `DELEGATED_RUN_EXISTS` names "choose a new run ID" as an exact `--run-id` argument form.
- The `InnerRedispatchError` raised here takes `tools/inner_redispatch.py`'s class and this file's tail; it is counted in this file.

#### Test scenarios
- **Unit:** `prepare` of a mixed native and delegated wave refuses, ending with `Next:` naming the two `--cards` runs. Removing the tail reddens the test.
- **Integration:** `tests.test_refusal_route_census` passes with this file `COMPLETE`.

#### Dependencies
- Blocked by: IMPL-11
- Blocks: IMPL-19

### IMPL-17: `tools/inner_redispatch.py`'s, `tools/report_preflight.py`'s and `tools/report_kit.py`'s refusals name their lawful next step — the consumer-hit refusals first (the cycle refusal names the used and the lawful cycle, abdiag's guesses; v144's bare `Source`; v75's and v159's preflight; v153; v163), then the rest of their 191 raise sites, and their tables declare the files complete

**Source:** `docs/audits/operator-findings-20261203-1439-toolkit-repair.md#OP-03`
**Severity/Priority:** critical
**Workstream:** O — the reservation, preflight and report-kit refusal sweep
**Wave:** 5
**Reasoning tier:** high
**Requires:** isolated workspace
**Critical business path:** none — this repository's record declares no running application (`docs/plumbrule/critical-paths.md`)
**Test baseline:** `Ran 6627 tests in 768.9s across 168 modules (0 failed)`, `python3 tools/concurrent_test_run.py`, measured at `f204e94b89ddf1c012e4823b9a328f62be6e670a` on this host by the 16.12.67 release gate; the round's own integrated whole-tree run is its measurement. modules: `tests.test_inner_redispatch` 54.8 s (84 tests), `tests.test_report_preflight` 51.2 s (74 tests), `tests.test_report_kit` 1.2 s (15 tests). Read from `~/.local/state/plumbrule/gate-timings.jsonl` at `jobs` 18; the seconds figures are retained only to size the run.

#### Context

These three files hold 191 raise sites: `tools/inner_redispatch.py` 108 in 22 functions, `tools/report_preflight.py` 60 in 15, and `tools/report_kit.py` 23 in 4.

The cycle refusal reads "INNER_REDISPATCH: extra passes must retain consecutive cycle identities" and names no cycle. abdiag's third wave of one attempt therefore tried 1, then 3, and passed with 2 (E-04, E-16). `cycle_identity_error('repair', 8, 5, 9)` returns that same text (`plan/runs/base-cycle-rule.out`). It is `OP-07`'s first site, and the source's OP-03 rollout takes it first.

v144 met three different refusals for one bare `Source`. v75 and v159 met preflight results that a later step refused, and v153 met a replan admission. IMPL-11's consumer-hit set lists them by function.

#### Reading at guide time

`docs/audits/operator-findings-20261203-1439-toolkit-repair.md#OP-03` — Read how: `python3 -c "import ast,sys,importlib.util as u;from pathlib import Path;sys.path.insert(0,'.');S='tests.test_refusal_route_census';M=__import__(S,fromlist=['x']) if u.find_spec(S) else None;F=getattr(M,'refusal_route_census',None);C=('tools/round_close.py','tools/round_evidence.py','tools/wave_driver.py','tools/inner_redispatch.py','tools/report_kit.py','tools/report_preflight.py','references/review-cycle-phase-contract.py');E=('Error','Refusal','Blocked');G=lambda n:isinstance(n,ast.Raise) and isinstance(n.exc,ast.Call) and n.exc.args and (getattr(n.exc.func,'id',None) or getattr(n.exc.func,'attr','')).endswith(E);B=lambda p:[n.lineno for n in ast.walk(ast.parse(Path(p).read_text(encoding='utf-8'))) if G(n) and 'Next:' not in ast.unparse(n.exc.args[0])];L=sorted({s.split(':')[0] for s in F(Path('.'))}) if F else [p for p in C if B(p)];print(chr(10).join(L))"` — from the toolkit root; proxy: the source text of a raise's first argument stands in for its message, so a message built in a variable and raised later reads as naming nothing, until the census module replaces it; negative control: a stand-in `references/review-cycle-phase-contract.py` whose three raises end with `Next: none at 16.12.67 — report it (toolkit-repair)` → that file not printed (E-20); unreached: {`tools/round_close.py`, `tools/round_evidence.py`, `tools/wave_driver.py`, `tools/inner_redispatch.py`, `tools/report_kit.py`, `tools/report_preflight.py`}. Positive control: a stand-in census module whose `refusal_route_census` returns `[]` → no output (E-20)

Value at emission: 7 instances: `tools/round_close.py`, `tools/round_evidence.py`, `tools/wave_driver.py`, `tools/inner_redispatch.py`, `tools/report_kit.py`, `tools/report_preflight.py`, `references/review-cycle-phase-contract.py`; target: 0

The two lines above are the source cell and its value, verbatim. Re-run at the planning base, the reading prints the seven files (`plan/runs/base-op03.out`). This card removes `tools/inner_redispatch.py`, `tools/report_kit.py` and `tools/report_preflight.py` from it. Its target, nothing printed, is reached when IMPL-14 to IMPL-17 have all swept their files.

#### What to do

1. **The cycle refusal first.** `cycle_identity_error(kind, cycle, used, effective)` keeps its name, signature and verdicts (IMPL-1). Its `hunt` and `repair` message names the requested cycle, the used cycle, and the lawful cycles: `used` for another wave of this attempt, `used + 1` for the next attempt of this pair. It ends with the tail naming the reservation command with the lawful cycle. Its `planned` and `integration` messages name their lawful cycle the same way.
2. **The other consumer hits.** For each site IMPL-11's set lists in the three files, the message ends with the tail naming the exact lawful command. A refusal of committed bytes is classified `mirrored` or `correctable`, as IMPL-14's step 1 states.
3. **Then the rest of the three files**, by IMPL-14's step 2.
4. **Append, never reword**, as IMPL-14's step 3 states. `finding_class_errors` (IMPL-12) returns error strings, not raises, and stays as IMPL-12 left it.
5. **The tables.** Create `tests/refusal_routes_inner_redispatch.py`, `tests/refusal_routes_report_preflight.py` and `tests/refusal_routes_report_kit.py`, each declaring `COMPLETE = True` once its file has no pending site.
6. **Foreign tests**, as IMPL-14's step 5 states.

Reuse: `tools/refusal_route.py`'s tail (IMPL-11); the owner's budget-cycle derivation (IMPL-1), which computes the lawful cycles named in the message.

A check your sandbox refuses is a pending check through `tools/writer_checks.py`, never a card failure.

#### Scope
- Files: `tools/inner_redispatch.py`, `tools/report_preflight.py`, `tools/report_kit.py`, `tests/test_inner_redispatch.py`, `tests/test_report_preflight.py`, `tests/test_report_kit.py`
- New files: `tests/refusal_routes_inner_redispatch.py`, `tests/refusal_routes_report_preflight.py`, `tests/refusal_routes_report_kit.py`
- Dependencies: none
- `OP-03`'s instances: `tools/inner_redispatch.py`, `tools/report_preflight.py` and `tools/report_kit.py`, in this card; the other four files in IMPL-11, IMPL-14, IMPL-15 and IMPL-16. `OP-03`'s other `Area` path is the model `tests.test_admission_parity_census`, read only.
- Whole-tree readers this change reaches, run by name at integration:
  - `tests.test_refusal_route_census`, whole;
  - `tests.test_inner_redispatch`, whole;
  - `tests.test_report_preflight`, whole;
  - `tests.test_report_kit`, whole;
  - `tests.test_admission_parity_census`, whole;
  - `tests.test_attempt_identity`, whole;
  - `tests.test_attempt_identity_census`, whole;
  - `tests.test_falsifiable_card_contract`, whole.

#### Definition of Done
- [ ] **OP-03's reading.** At this card's integration commit, it no longer prints `tools/inner_redispatch.py`, `tools/report_kit.py` or `tools/report_preflight.py`, where IMPL-11's integration prints all three.
- [ ] **Class sweep, by hand (`A-01`).** `refusal_route_census(Path('.'))` returns no site of the three files, and their three tables declare `COMPLETE = True`. The card's report row counts each file's sites as tailed, classified or owed.
- [ ] **The cycle refusal.** `cycle_identity_error('repair', 8, 5, 9)` returns a message containing `5` and `6` and ending with the tail. `('repair', 2, 1, 9)` still returns `None`. OP-07's reading no longer prints `tools/inner_redispatch.py`.
- [ ] **Consumer hits.** Every site IMPL-11's set lists in the three files ends with a tail naming an exact command.
- [ ] **Committed bytes.** Every refusal of committed lifecycle bytes in the three files is classified `mirrored` or `correctable`, or named in the card's report row with the card it owes.
- [ ] **Conditions unchanged.** The eight cycle-rule cases of `plan/runs/base-cycle-rule.out` keep their verdicts, and every existing test asserting when one of these refusals fires passes with its assertion on the condition unchanged.
- [ ] **Readers pass.** The whole-tree readers named in Scope pass at the round's result commit.
- [ ] **Assertion style.** New tests compare exact values with `assertEqual`.
- [ ] **Lint and types.** `python3 -m ruff format --check` and `python3 -m ruff check` exit 0 over the card's files, and `python3 -m mypy` exits 0.
- [ ] Existing tests pass.
- [ ] New tests cover the change.
- [ ] Local gate block passes.

#### Edge cases
- `cycle_identity_error('repair', 0, 0, 9)` names cycle 1 as lawful, never 0.
- The `INNER_REDISPATCH BLOCKED` message, which already carries a `Next:`, keeps it as its tail and gains no second one.
- A refusal of a bare `Source` names the exact field form the reader accepts, once, in all three places v144 met it.

#### Test scenarios
- **Unit:** `cycle_identity_error('repair', 3, 1, 9)` names 1 and 2 as lawful. A message naming only the used cycle reddens the test.
- **Integration:** `tests.test_refusal_route_census` passes with the three files `COMPLETE`, and `tests.test_inner_redispatch`'s ledger replays keep their verdicts.

#### Dependencies
- Blocked by: IMPL-11, IMPL-12
- Blocks: IMPL-19, IMPL-20

### IMPL-18: the two steering sentences — `start-impl/SKILL.md` runs `repair-preflight` once per attempt and passes the same JSON to every wave, close and `launch-verify` (byte-neutral); `references/execution-cost-controls.md` states how a repair cycle numbers the attempts of one `(guide, feedback)` pair

**Source:** `docs/audits/operator-findings-20261203-1439-toolkit-repair.md#OP-05`
**Severity/Priority:** medium
**Workstream:** P — the steering sentences
**Wave:** 5
**Reasoning tier:** standard
**Requires:** isolated workspace
**Critical business path:** none — this repository's record declares no running application (`docs/plumbrule/critical-paths.md`)
**Test baseline:** `Ran 6627 tests in 768.9s across 168 modules (0 failed)`, `python3 tools/concurrent_test_run.py`, measured at `f204e94b89ddf1c012e4823b9a328f62be6e670a` on this host by the 16.12.67 release gate; the round's own integrated whole-tree run is its measurement. modules: `tests.test_skill_behaviour` 11.1 s (296 tests), `tests.test_runtime_execution_contract` 8.7 s (317 tests), `tests.test_inner_redispatch` 54.8 s (84 tests). Read from `~/.local/state/plumbrule/gate-timings.jsonl` at `jobs` 18; the seconds figures are retained only to size the run.

#### Context

Two texts a consumer acts on leave a counted identity's rule unstated (E-16):
- `start-impl/SKILL.md` says "Run `repair-preflight` before workers and verified-owner dependencies", and "Retain the preflight JSON as `--attempt-context` through plan/launch/close when a prerequisite belongs to another worker". It never says a later wave of the same attempt reuses that result, so abdiag ran it again for wave 3 (v163).
- `references/execution-cost-controls.md` says "extra cycles start at 1", and not how the number moves. abdiag's third wave tried 1, then 3, and passed with 2.

The two sentences are 70 B and 121 B. P7's replacement is 172 B, so the swap itself saves 20 B. IMPL-8 adds P9's 84 B sentence to the same file in wave 4.

#### Reading at guide time

`docs/audits/operator-findings-20261203-1439-toolkit-repair.md#OP-05` — Read how: `python3 -c "from pathlib import Path;[print(p) for p,s in (('start-impl/SKILL.md','once per attempt, before its first wave'),('references/execution-cost-controls.md','numbers the attempts of one')) if s not in Path(p).read_text(encoding='utf-8')]"` — from the toolkit root; proxy: each sentence's distinctive phrase as a substring of its file; negative control: the same command with `impl-verify/SKILL.md` in place of both paths → `impl-verify/SKILL.md` printed twice (E-20). Positive control: both files carrying the P7 and P8 sentences → no output (E-20)

Value at emission: 2 instances: `start-impl/SKILL.md`, `references/execution-cost-controls.md`; target: 0

The two lines above are the source cell and its value, verbatim. Re-run at the planning base, the reading prints its two paths (`plan/runs/base-op05.out`). This card moves it to its target, nothing printed.

#### What to do

1. **`start-impl/SKILL.md` (P7).** In the paragraph after "If reader defects occur", replace the two sentences quoted in Context with exactly: "Run `repair-preflight` once per attempt, before its first wave, and pass that same JSON file as `--attempt-context` to every wave, close and `launch-verify` of the attempt." Place it so that the next sentence's "It revalidates the whole admitted attempt" still reads as said of that JSON. Every other sentence of the paragraph stays byte-identical.
2. **`references/execution-cost-controls.md` (P8).** After "extra cycles start at 1", add exactly: "A repair cycle numbers the attempts of one `(guide, feedback)` pair: every wave of one attempt reserves that attempt's cycle, the next attempt of the pair takes the next integer, and an operator grant raises the limit, not the numbering."
3. **No growth.** `start-impl/SKILL.md` adds no byte. Never edit `tests/fixtures/skill-behaviour/context-budget.json` or `tests/test_skill_behaviour.py`: the integration owner re-records the figures at the final integration.

Before rewording any sentence, run `grep -rn` for it under `tests/`; a sentence a test outside this card's Scope pins stays byte-identical. A check your sandbox refuses is a pending check through `tools/writer_checks.py`, never a card failure.

#### Scope
- Files: `start-impl/SKILL.md`, `references/execution-cost-controls.md`
- New files: none
- Dependencies: none
- `OP-05`'s instances, both in this card: `start-impl/SKILL.md` and `references/execution-cost-controls.md`.
- Whole-tree readers this change reaches, run by name at integration:
  - `tests.test_inner_redispatch.HuntDispatchContractTests`;
  - `tests.test_round_close.LedgerInitTests` and `LedgerInitInstructionTests`;
  - `tests.test_runtime_execution_contract`, whole;
  - `tests.test_skill_payload_budget`, whole;
  - `tests.test_lightweight_contract`, whole;
  - `tests.test_skill_behaviour`, whole, expecting only context-figure failures until the re-record.

#### Definition of Done
- [ ] **OP-05's reading.** It prints nothing at this card's integration commit, where the planning base prints its two paths.
- [ ] **Class sweep, by hand (`A-01`).** The reading above is the sweep, with target 0.
- [ ] **No growth.** `wc -c < start-impl/SKILL.md` at this card's integration commit is at most its value at wave 4's integration commit. Neither quoted old sentence remains in the file.
- [ ] **Budgets.** `python3 tools/skill_payload_budget.py` exits 0.
- [ ] **Readers pass.** The whole-tree readers named in Scope pass at the round's result commit, `tests.test_skill_behaviour` after the final integration's re-record.
- [ ] **Lint and types.** `python3 -m ruff format --check` and `python3 -m ruff check` exit 0, and `python3 -m mypy` exits 0.
- [ ] Existing tests pass.
- [ ] Local gate block passes.

#### Edge cases
- The P8 sentence states the rule `inner_redispatch` enforces at the planning base, {used, used + 1}: IMPL-17's cycle refusal and this sentence name the same lawful cycles.
- "an operator grant raises the limit, not the numbering" matches the ledger's amendment rows, which change the effective limit and never `used`.
- not testable beyond the reading and the byte count: the card changes two sentences of prose.

#### Test scenarios
- **Unit:** not testable by a unit test; the card adds no code, and OP-05's reading with the byte count is the check.
- **Integration:** `tests.test_runtime_execution_contract` passes with the new sentences on the delivery path.

#### Dependencies
- Blocked by: IMPL-8
- Blocks: IMPL-20

### IMPL-19: the route's first intake — one scoped `/pragmatic-review` in class form, run through `toolkit-repair`, gives the six measured defect sites, the step-table claim and the nine 2026-10-09 open items each exactly one disposition, and `/add-to-cycle`'s verdict on it is recorded

**Source:** `docs/audits/operator-findings-20261203-1439-toolkit-repair.md#OP-07`
**Severity/Priority:** medium
**Workstream:** Q — the first intake
**Wave:** 6
**Reasoning tier:** high
**Requires:** isolated workspace; the semantic-review judgment floor (`references/runtime-execution.md` `## Task-class routing policy` and `## Independent judgment routing`)
**Critical business path:** none — this repository's record declares no running application (`docs/plumbrule/critical-paths.md`)
**Test baseline:** `Ran 6627 tests in 768.9s across 168 modules (0 failed)`, `python3 tools/concurrent_test_run.py`, measured at `f204e94b89ddf1c012e4823b9a328f62be6e670a` on this host by the 16.12.67 release gate; the round's own integrated whole-tree run is its measurement. modules: `tests.test_falsifiable_card_contract` 5.7 s (239 tests), `tests.test_report_content_contract` 31.5 s (176 tests). Read from `~/.local/state/plumbrule/gate-timings.jsonl` at `jobs` 18; the seconds figures are retained only to size the run.

#### Context

Toolkit defects met while delivering were left as prose and came back (E-19). The 2026-10-09 implementation report's "Open items judged outside each card's Definition of Done" minted no identity. Its items:
- IMPL-1: resume replays without parked cards;
- IMPL-8: `REPORT_CONTRACT_IDENTITY`;
- IMPL-9 with IMPL-17: the close's one-pass re-record;
- IMPL-10: `retain` and the mixed wave;
- IMPL-11: the session-effort proof, and the target-relative model recipe;
- IMPL-12: the transfer register;
- IMPL-14: `Executed-by`;
- IMPL-15: partial-close writers;
- IMPL-16: the `abandons` overwrite.

IMPL-8 recurred in the 2026-11-28 landing gate (G-374), and IMPL-8 and IMPL-11 recurred in this session. This session's deliveries confirmed six sites (E-14):
- the cycle refusal (swept by IMPL-17);
- the model refusal's target-relative recipe;
- `integrate/dirty` (swept by IMPL-14);
- `contract_identity` admitting what `_identity_contract` refuses;
- the `readings` refresh under agy;
- `_reader_visible` masking an HTML comment inside an inline code span.

A seventh, the step-table claim every new tool forces, has no defect site to sweep (A-04). Earlier rows touch two of the sites: v7 `CR-04` and v137 `CR-01` for the `readings` refresh, and the 2026-10-09 `OP-34` and v45 `CR-02` for the model refusal (E-23).

`G-444-D9` routes all of them through one scoped review, and `G-444-D2` makes it `toolkit-repair`'s first intake. The rows are delivered through `G-162`, never as this card's edits (the brief; `## Open at planning`).

#### Reading at guide time

`docs/audits/operator-findings-20261203-1439-toolkit-repair.md#OP-07` — Read how: `python3 -c "import ast,sys;from pathlib import Path;sys.path.insert(0,'.');exec('def C(f,*a):\n try:\n  f(*a)\n except Exception as e:\n  return str(e)');from tools import inner_redispatch as i,claude_models as m,implementation_authorship as a;from references import finding_guard as g;exec('def K():\n a._identity_contract(a.contract_identity(chr(120)))');n=i.cycle_identity_error('repair',8,5,9) or '';e=C(m.capture,Path('/nonexistent/plumbrule-catalogue.json')) or '';Y=lambda p:ast.parse(Path(p).read_text(encoding='utf-8'));d=any(isinstance(x,ast.Raise) and isinstance(x.exc,ast.Call) and x.exc.args and all(s in ast.unparse(x.exc.args[0]) for s in ('integrate/dirty','other bytes afterwards')) for x in ast.walk(Y('tools/round_close.py')));r=[ast.unparse(x) for x in ast.walk(Y('tools/wave_driver.py')) if isinstance(x,ast.If) and isinstance(x.test,ast.Compare) and isinstance(x.test.left,ast.Name) and x.test.left.id=='name' and any(getattr(c,'value',None)=='readings' for c in x.test.comparators)];q=chr(96)+'<'+'!-- x --'+'>'+chr(96);s,v,_=g._reader_visible('a '+q+' b');[print(p) for p,c in (('tools/inner_redispatch.py',not ('5' in n and '6' in n)),('tools/claude_models.py','python3 tools/claude_models.py' in e),('tools/round_close.py',d),('tools/implementation_authorship.py',C(a.contract_identity,chr(120)) is None and C(K) is not None),('tools/wave_driver.py',any('refresh(' in b.split('elif ')[0] and not any(w in b.split('elif ')[0] for w in ('runtime','antigravity')) for b in r)),('references/finding_guard.py',v[0]!=s[0])) if c]"` — from the toolkit root; the contract and masking values are exact (whether a call raises; whether the visible line equals its source); proxy: substrings of the cycle refusal, the model refusal, the `integrate/dirty` message and the `readings` branch source; negative control: a stand-in `cycle_identity_error` message naming the used cycle 5 but not the lawful 6 → `tools/inner_redispatch.py` still printed (E-20); unreached: {`tools/claude_models.py`, `tools/round_close.py`, `tools/implementation_authorship.py`, `tools/wave_driver.py`, `references/finding_guard.py`}. Positive control: stand-ins fixing all six sites → no output (E-20)

Value at emission: 6 instances: `tools/inner_redispatch.py`, `tools/claude_models.py`, `tools/round_close.py`, `tools/implementation_authorship.py`, `tools/wave_driver.py`, `references/finding_guard.py`; target: 0

The two lines above are the source cell and its value, verbatim. Re-run at the planning base, the reading prints its six paths (`plan/runs/base-op07.out`). After wave 5 it should print four: IMPL-17 and IMPL-14 remove `tools/inner_redispatch.py` and `tools/round_close.py`. This card changes no code, so the reading does not move further. It writes the review under `docs/audits/`, and that review carries each remaining printed site as an open `CR` row, or prices and keeps it. The source's target, nothing printed, is reached when those rows are delivered through `G-162`, and the closing outcome measures it.

#### What to do

1. **Intake through the skill.** Run `toolkit-repair`'s toolkit side from step 1 to step 5 on this session's delivery defects: intake, reproduce (the toolkit's own repository is its copy), class census, the scoped `/pragmatic-review`, and `/add-to-cycle`.
2. **The review.** One `/pragmatic-review` in class form, scoped to exactly the six sites, the step-table claim and the nine items above. Measure each at the review's own HEAD (A-03). Give each exactly one disposition:
   - a class-form `CR` row, with `Class:`, its sweep and instances, `First found by: review`, and its expected effect with proxy and controls (`references/finding-class.md`); or
   - recorded as gone, with the reading that shows it, run at that HEAD; or
   - priced and kept, with its reason.
   A site and an item naming one defect may share one row.
3. **Relations.** The `readings` row records its relation to v7 `CR-04` and v137 `CR-01`, and the model-refusal row to the 2026-10-09 `OP-34` and v45 `CR-02`, each as a `Prior fix:` clause in the guide's grammar, with its quote.
4. **The report.** It is the next free `pragmatic-review-report-v{N}.md` under the resolved audit directory, at the review's HEAD (v164 at the planning base). Stage it by exact path and run its staged-role gate in the worktree. The orchestrator commits it.
5. **Admission.** After the commit, the orchestrator runs `/add-to-cycle` on the committed review and records its verdict with both readings, the index and the phase. A `queue` verdict is one entry of this run's decision register under `docs/cycle-state/`, carrying its re-test command. The `G-162` delivery of the rows is the orchestrator's choice in `## Open at planning`, never this card's work.
6. **No direct edits.** This card changes no file outside the review.

Reuse: `pragmatic-review/SKILL.md`'s template with IMPL-9's clause; IMPL-12's reader as the staged gate's check.

#### Scope
- Files: `docs/audits/`
- New files: `docs/audits/`
- Dependencies: none
- `OP-07`'s instances, measured and never changed by this card:
  - `tools/inner_redispatch.py` and `tools/round_close.py` (swept by IMPL-17 and IMPL-14);
  - `tools/claude_models.py`, `tools/implementation_authorship.py`, `tools/wave_driver.py` and `references/finding_guard.py`, filed by the review.
  `OP-07`'s other `Area` paths, `review-cycle/SKILL.md` and `tests.test_continuous_mode_contract` (`StepOwnershipTests`), are read only.
- Whole-tree readers this change reaches, run by name at integration: the staged-source gate's readers, through `python3 tools/lifecycle_gate_dispatch.py --root . --path <review> --execute`; `python3 references/finding_guard.py check --root . --base HEAD`.

#### Definition of Done
- [ ] **OP-07's reading (narrowed, deviation 3).** At this card's integration commit, every path it prints is carried by an open `CR` row of the review, among that row's emitted instances, or priced and kept by the review with its reason. No printed path is left without one of the two.
- [ ] **Class sweep, by hand (`A-01`).** The review accounts for each of OP-07's six planning-base instances as gone (with its reading), a `CR` row or priced and kept.
- [ ] **Dispositions.** Each of the six sites, the step-table claim and each of the nine items is named by exactly one disposition, counted in the review's own summary.
- [ ] **Relations.** The `readings` row names v7 `CR-04` and v137 `CR-01`, and the model-refusal row the 2026-10-09 `OP-34` and v45 `CR-02`, each in a `Prior fix:` clause that IMPL-12's reader admits.
- [ ] **The gate.** The staged-role gate admits the staged review before its commit, and `python3 references/finding_guard.py check --root . --base HEAD` exits 0 after it.
- [ ] **Admission.** `/add-to-cycle`'s verdict on the committed review is recorded with its two readings. A `queue` verdict has its decision-register entry and re-test command.
- [ ] **No other edit.** The card's diff is the review alone.
- [ ] Existing tests pass.
- [ ] Local gate block passes.

#### Edge cases
- An item gone at the review's HEAD is recorded with the reading that shows it gone, never left out: the scope is exactly its sixteen subjects.
- A row whose fix would need `references/runtime-execution.md` names that file's integration-commit hazard in its recommendation, so its later delivery does not meet the targeted gate's `REPORT_CONTRACT_IDENTITY` refusal.
- A `First found by: consumer` row would need a `Prior fix:` clause by IMPL-12's reader. These rows are found by review, so none is required, and the two relations are recorded anyway.

#### Test scenarios
- **Unit:** not testable by a unit test; the card writes a report. Its staged-role gate and OP-07's narrowed reading are the checks.
- **Integration:** `python3 tools/lifecycle_gate_dispatch.py --root . --path <review> --execute` exits 0 over the staged review in the worktree.

#### Dependencies
- Blocked by: IMPL-8, IMPL-9, IMPL-10, IMPL-12, IMPL-14, IMPL-15, IMPL-16, IMPL-17
- Blocks: nothing

### IMPL-20: the refusal route runs to `terminal` — two `CHAIN_MATRIX` cells, legacy and new, drive abdiag's repair attempt through the cycle refusal's named route (the refused cycle first, then the cycle its `Next:` names) to `cycle_complete` and `terminal`, with the refused variant as negative control

**Source:** `docs/audits/operator-findings-20261203-1439-toolkit-repair.md#OP-03`, `#OP-05`
**Severity/Priority:** critical
**Workstream:** R — the refusal-route chain cell
**Wave:** 6
**Reasoning tier:** standard
**Requires:** isolated workspace
**Critical business path:** none — this repository's record declares no running application (`docs/plumbrule/critical-paths.md`)
**Test baseline:** `Ran 6627 tests in 768.9s across 168 modules (0 failed)`, `python3 tools/concurrent_test_run.py`, measured at `f204e94b89ddf1c012e4823b9a328f62be6e670a` on this host by the 16.12.67 release gate; the round's own integrated whole-tree run is its measurement. modules: `tests.test_consumer_chain_e2e` 247.0 s (26 tests), `tests.test_inner_redispatch` 54.8 s (84 tests). Read from `~/.local/state/plumbrule/gate-timings.jsonl` at `jobs` 18; the seconds figures are retained only to size the run.

#### Context

`G-435-Q1` (D1-A) and `G-444-D6` give a refusal fix its cell. The consumer's shape runs through the lawful route the refusal now names, to `cycle_complete` and `terminal` in both layouts, and the refused variant stays the negative control.

`OP-03` and `OP-05` are first found by consumers, and abdiag's cycle guesses are both findings' shape (E-04, E-16). After IMPL-17, the cycle refusal names the used and the lawful cycles and ends with the tail. After IMPL-18, `start-impl/SKILL.md` and `references/execution-cost-controls.md` state the numbering.

#### Reading at guide time

`docs/audits/operator-findings-20261203-1439-toolkit-repair.md#OP-03` — Read how: `python3 -c "import ast,sys,importlib.util as u;from pathlib import Path;sys.path.insert(0,'.');S='tests.test_refusal_route_census';M=__import__(S,fromlist=['x']) if u.find_spec(S) else None;F=getattr(M,'refusal_route_census',None);C=('tools/round_close.py','tools/round_evidence.py','tools/wave_driver.py','tools/inner_redispatch.py','tools/report_kit.py','tools/report_preflight.py','references/review-cycle-phase-contract.py');E=('Error','Refusal','Blocked');G=lambda n:isinstance(n,ast.Raise) and isinstance(n.exc,ast.Call) and n.exc.args and (getattr(n.exc.func,'id',None) or getattr(n.exc.func,'attr','')).endswith(E);B=lambda p:[n.lineno for n in ast.walk(ast.parse(Path(p).read_text(encoding='utf-8'))) if G(n) and 'Next:' not in ast.unparse(n.exc.args[0])];L=sorted({s.split(':')[0] for s in F(Path('.'))}) if F else [p for p in C if B(p)];print(chr(10).join(L))"` — from the toolkit root; proxy: the source text of a raise's first argument stands in for its message, so a message built in a variable and raised later reads as naming nothing, until the census module replaces it; negative control: a stand-in `references/review-cycle-phase-contract.py` whose three raises end with `Next: none at 16.12.67 — report it (toolkit-repair)` → that file not printed (E-20); unreached: {`tools/round_close.py`, `tools/round_evidence.py`, `tools/wave_driver.py`, `tools/inner_redispatch.py`, `tools/report_kit.py`, `tools/report_preflight.py`}. Positive control: a stand-in census module whose `refusal_route_census` returns `[]` → no output (E-20)

Value at emission: 7 instances: `tools/round_close.py`, `tools/round_evidence.py`, `tools/wave_driver.py`, `tools/inner_redispatch.py`, `tools/report_kit.py`, `tools/report_preflight.py`, `references/review-cycle-phase-contract.py`; target: 0

`docs/audits/operator-findings-20261203-1439-toolkit-repair.md#OP-05` — Read how: `python3 -c "from pathlib import Path;[print(p) for p,s in (('start-impl/SKILL.md','once per attempt, before its first wave'),('references/execution-cost-controls.md','numbers the attempts of one')) if s not in Path(p).read_text(encoding='utf-8')]"` — from the toolkit root; proxy: each sentence's distinctive phrase as a substring of its file; negative control: the same command with `impl-verify/SKILL.md` in place of both paths → `impl-verify/SKILL.md` printed twice (E-20). Positive control: both files carrying the P7 and P8 sentences → no output (E-20)

Value at emission: 2 instances: `start-impl/SKILL.md`, `references/execution-cost-controls.md`; target: 0

The four lines above are the two source cells and their values, verbatim. This card moves neither reading: OP-03's target is IMPL-14 to IMPL-17's, and OP-05's is IMPL-18's. This card's own observable is `CHAIN_MATRIX` gaining two cells whose provenance holds exactly `OP-03`'s ref and whose steps end at `terminal`: `python3 -c "import sys;sys.path.insert(0,'.');import tests.test_consumer_chain_e2e as m;R='docs/audits/operator-findings-20261203-1439-toolkit-repair.md#OP-03';print(len(m.CHAIN_MATRIX),sorted(c.layout for c in m.CHAIN_MATRIX if R in c.provenance))"` prints `14 []` at the planning base (`plan/runs/base-matrix-op03.out`). It prints `18 ['legacy', 'new']` once IMPL-7's two cells and this card's two have landed.

#### What to do

1. **The cells.** Add two cells to `CHAIN_MATRIX` in `tests/test_consumer_chain_e2e.py`, one per layout. Both name the new shape `refusal-route`, their provenance is `docs/audits/operator-findings-20261203-1439-toolkit-repair.md#OP-03` and `#OP-05`, and their steps are `THROUGH_TERMINAL`'s. Each runs one delivery chain whose first verification leaves a card dirty, then one repair attempt of at least two waves:
   - every wave is prepared from the one `repair-preflight` JSON (P7);
   - a later wave first requests a cycle the ledger refuses: the refused variant;
   - then it reserves the cycle that refusal's `Next:` names;
   - the attempt closes, reports and verifies, the closing outcome is measured, `resume` prints `"cycle_complete": true`, and `terminal` attests.
2. **The negative control.** The refused variant stays refused in each layout, and its message names the used and the lawful cycles and ends with the tail.
3. **The module.** Put the cells' tests in a new module, `tests/test_refusal_route_chain_e2e.py`, on the existing chain seam. Split it by layout into a `_2` module only if one module would outlast the suite's longest module. Place each new module in the `NOT_IN_LANE` table of `tests/artifact_layout.py` with `_OUTSIDE_THE_LANE`.
4. **No exemption.** `NO_CHAIN_SHAPE` keeps exactly its ten keys (`G-435-Q1`).

Reuse: IMPL-7's attempt cells as the nearest seam; `tests.test_inner_redispatch`'s ledger fixtures for the reservation rows.

A check your sandbox refuses is a pending check through `tools/writer_checks.py`, never a card failure; the end-to-end modules' Git children may be one, and the final close runs them.

#### Scope
- Files: `tests/test_consumer_chain_e2e.py`, `tests/artifact_layout.py`
- New files: `tests/test_refusal_route_chain_e2e.py`
- Dependencies: none
- The instances of `OP-03` and `OP-05`, which this card drives and never changes:
  - `tools/inner_redispatch.py`, `tools/round_close.py`, `tools/round_evidence.py`, `tools/wave_driver.py`, `tools/report_kit.py`, `tools/report_preflight.py` and `references/review-cycle-phase-contract.py` (IMPL-11, IMPL-14 to IMPL-17);
  - `start-impl/SKILL.md` and `references/execution-cost-controls.md` (IMPL-18);
  - the model `tests.test_admission_parity_census`.
- Whole-tree readers this change reaches, run by name at integration:
  - `tests.test_refusal_route_chain_e2e`, whole;
  - `tests.test_consumer_chain_e2e.UnshapedConsumerReportTests`, and the class checking every matrix cell's module and steps;
  - `tests.test_artifact_layout`, whole, with `tests.artifact_layout.unplaced_modules(Path('.'))` returning `[]`.

#### Definition of Done
- [ ] **The cells.** The card's reading prints `18 ['legacy', 'new']` at the round's result commit, where the planning base prints `14 []`. Both new cells' steps end at `terminal`, and both pass.
- [ ] **Terminal.** In each layout, `resume` prints `"cycle_complete": true` and the step log maps to `THROUGH_TERMINAL` exactly.
- [ ] **Negative control.** In each layout, the refused variant refuses, naming the used and the lawful cycles, with its message ending in the tail. Reverting IMPL-17's cycle message reddens the control's message assertion.
- [ ] **No exemption.** `sorted(NO_CHAIN_SHAPE)` is byte-identical to the planning base's ten keys.
- [ ] **Readers pass.** The whole-tree readers named in Scope pass at the round's result commit.
- [ ] **Assertion style.** New tests compare exact values with `assertEqual`.
- [ ] **Lint and types.** `python3 -m ruff format --check` and `python3 -m ruff check` exit 0 over the card's files, and `python3 -m mypy` exits 0.
- [ ] Existing tests pass.
- [ ] New tests cover the change.
- [ ] Local gate block passes.

#### Edge cases
- The waves of one attempt reserve one cycle: the cell's ledger rows for the attempt read one cycle after the named route is taken.
- The cell takes the cycle the refusal names, never a guessed one. A cell reserving any other cycle fails its own assertion that it used the `Next:` value.
- A cell whose last logged step is before `terminal` fails its own step assertion.

#### Test scenarios
- **Unit:** not testable by a unit test, because the card adds an end-to-end shape; its two cells and their controls are the check.
- **Integration:** both layouts reach `"cycle_complete": true` through the named cycle, and the refused variant's message carries the used and the lawful cycles in both.

#### Dependencies
- Blocked by: IMPL-11, IMPL-13, IMPL-17, IMPL-18
- Blocks: nothing

## Execution plan

**Internal redispatch limit:** 1

Resolve runtime and workspace mode per `references/runtime-execution.md`. Compose by ownership and dependencies first, and split by tier/profile only when the launch call requires it. All waves remain inside this guide's initial `/start-impl` attempt and do not consume `delivery_round`. That attempt's fresh verify completes one round, and a dirty exact repair starts the next one. Each agent owns its listed files, and no agent line carries a tier range.

`high` agents run natively on Claude. `standard` agents are delegated to Codex Luna, the newest release the live catalogue offers, at its strongest accepted effort, through the Claude Workflow delegated pipeline, under `docs/audits/operator-decisions-20261109-2150-x10-executor-act-16128.md#X-10`. One run cannot mix the two (`WAVE_DRIVER_MIXED_WAVE`). So a wave holding both prepares one native run and one delegated run, and one `close-round … --with-run` closes them together. No card needs a decision.

### Guide execution wave 1 (sequential)
- **Agent 1 — Workstream A: the attempt-identity owner** — IMPL-1 — files: `review-cycle/SKILL.md`, `tools/round_evidence.py`, `tools/inner_redispatch.py`, `tools/wave_driver.py`, `tools/round_close.py`, `tests/artifact_layout.py`, `tools/attempt_identity.py`, `tests/test_attempt_identity.py` — complexity: L — reasoning: high

### Guide execution wave 2 (parallel; after wave 1)
- Relation forced by: dependency — IMPL-2 to IMPL-5 call IMPL-1's owner; file ownership — IMPL-1 rewrites `tools/round_close.py`, `tools/wave_driver.py`, `tools/inner_redispatch.py` and `tools/round_evidence.py`, which wave 2 rewrites
- **Agent 2 — Workstream B: the round_close attempt sites** — IMPL-2 — files: `tools/round_close.py`, `tests/test_round_close_2.py` — complexity: L — reasoning: high
- **Agent 3 — Workstream C: the wave_driver attempt sites** — IMPL-3 — files: `tools/wave_driver.py`, `tests/test_wave_driver_2.py` — complexity: M — reasoning: high
- **Agent 4 — Workstream D: the reservation and budget-cycle sites** — IMPL-4 — files: `tools/inner_redispatch.py`, `tools/codex_wave.py`, `tests/test_inner_redispatch.py`, `tests/test_codex_wave.py` — complexity: L — reasoning: high
- **Agent 5 — Workstream E: the preflight, report-kit and chain-head sites** — IMPL-5 — files: `tools/round_evidence.py`, `tools/report_kit.py`, `tools/report_preflight.py`, `tests/test_round_evidence.py`, `tests/test_report_kit.py`, `tests/test_report_preflight.py` — complexity: M — reasoning: high

The four agents own disjoint paths. The four relations between them:
- None records a measurement over another's bytes.
- None extends an artifact another creates; each writes its tests into its own file's modules, never into `tests/test_attempt_identity.py`.
- None moves a value recorded elsewhere: every changed path is a `tools/*.py` or its test module, and the `CLAUDE.md` one-liner prints `[]` for each.
- None removes anything another's subject needs.

Their one shared contract is IMPL-1's owner, which each calls and none changes.

### Guide execution wave 3 (parallel; after wave 2)
- Relation forced by: records a measurement over another card's bytes — IMPL-6's census measures every `tools/*.py` byte IMPL-1 to IMPL-5 rewrite; dependency — IMPL-7's cells drive the code IMPL-1 to IMPL-5 route
- **Agent 6 — Workstream F: the attempt-identity census** — IMPL-6 — files: `tests/test_attempt_identity_census.py` — complexity: M — reasoning: standard
- **Agent 7 — Workstream G: the attempt chain cell** — IMPL-7 — files: `tests/test_consumer_chain_e2e.py`, `tests/artifact_layout.py`, `tests/test_attempt_identity_chain_e2e.py` — complexity: L — reasoning: standard

Both agents are delegated, so wave 3 is one delegated run. Their paths are disjoint; IMPL-6's census module builds no Git fixture, so `tests/artifact_layout.py` is Agent 7's alone. After `close-round 3`, the OP-01 integration checkpoint runs (`## Open at planning`), and wave 4 is prepared only when it is green.

### Guide execution wave 4 (parallel; after wave 3)
- Relation forced by: dependency — `G-435-Q3` (D3-A): every OP-02..OP-07 card waits until OP-01's cards are integrated and the OP-01 checkpoint is green; file ownership — IMPL-11 rewrites `review-cycle/SKILL.md` after IMPL-1, IMPL-12 rewrites `tools/report_preflight.py` after IMPL-5, IMPL-13 rewrites `tests/test_consumer_chain_e2e.py` after IMPL-7, and IMPL-11 rewrites `tests/artifact_layout.py` after IMPL-7
- Relation forced by: extends an artifact a sibling creates — IMPL-9 and IMPL-10 extend `toolkit-repair/SKILL.md` and `tests/test_toolkit_repair_contract.py`, which IMPL-8 creates this round, so the three share Agent 8
- **Agent 8 — Workstream H: the toolkit-repair skill** — IMPL-8, IMPL-9, IMPL-10 — files: `tests/fixtures/skill-behaviour/families.json`, `tests/fixtures/skill-behaviour/routing-briefs.json`, `references/continuous-mode.md`, `references/guardian-mode.md`, `start-impl/SKILL.md`, `tests/test_artifact_roots.py`, `README.md`, `AGENTS.md`, `CLAUDE.md`, `toolkit-repair/SKILL.md`, `toolkit-repair/references`, `tests/test_toolkit_repair_contract.py`, `pragmatic-review/SKILL.md`, `references/finding-class.md` — complexity: L — reasoning: high (resolved from standard+high; IMPL-9 and IMPL-10 pay the uplift)
- **Agent 9 — Workstream I: the refusal-route census** — IMPL-11 — files: `review-cycle/SKILL.md`, `tests/artifact_layout.py`, `tools/refusal_route.py`, `tests/test_refusal_route_census.py`, `tests/refusal_routes_review_cycle_phase_contract.py` — complexity: L — reasoning: high
- **Agent 10 — Workstream J: the Prior fix reader** — IMPL-12 — files: `tools/report_preflight.py`, `tests/test_falsifiable_card_contract.py` — complexity: S — reasoning: standard
- **Agent 11 — Workstream K: the terminal-cell census rule** — IMPL-13 — files: `tests/test_consumer_chain_e2e.py` — complexity: M — reasoning: standard

Wave 4 keeps one mixed bundle. Agent 8 resolves to `high` (resolved from standard+high; IMPL-9 and IMPL-10 pay the uplift). Moving IMPL-9 and IMPL-10 into a later wave is not available: relation 2 puts a card that extends an artifact a sibling creates this round in that sibling's agent. So no extra wave boundary is traded for the uplift.

Wave 4 runs as two runs: a native run for Agents 8 and 9, and a delegated run for Agents 10 and 11. The four agents own disjoint paths. The four relations between them:
- None records a measurement over another's bytes.
- None extends an artifact another creates.
- Agent 8 moves recorded context figures: the four mandatory-path files and a 32nd installed skill. The integration owner re-records them once, at the final integration, and no other agent of the wave owns a figure's file.
- None removes anything another needs.

IMPL-9's template row and IMPL-12's reader share one grammar (`## New Patterns This Guide Introduces`), which each implements and neither imports.

### Guide execution wave 5 (parallel; after wave 4)
- Relation forced by: dependency — IMPL-14 to IMPL-17 use IMPL-11's tail, census, table convention and consumer-hit set; IMPL-17 follows IMPL-12's reader in `tools/report_preflight.py`
- Relation forced by: records a measurement over another card's bytes — IMPL-18's no-growth claim is measured over `start-impl/SKILL.md`, which IMPL-8 rewrites
- **Agent 12 — Workstream L: the round_close refusal sweep** — IMPL-14 — files: `tools/round_close.py`, `tests/test_round_close.py`, `tests/test_round_close_2.py`, `tests/refusal_routes_round_close.py` — complexity: XL — reasoning: high
- **Agent 13 — Workstream M: the round_evidence refusal sweep** — IMPL-15 — files: `tools/round_evidence.py`, `tests/test_round_evidence.py`, `tests/refusal_routes_round_evidence.py` — complexity: XL — reasoning: high
- **Agent 14 — Workstream N: the wave_driver refusal sweep** — IMPL-16 — files: `tools/wave_driver.py`, `tests/test_wave_driver.py`, `tests/test_wave_driver_2.py`, `tests/test_wave_driver_routes.py`, `tests/refusal_routes_wave_driver.py` — complexity: L — reasoning: high
- **Agent 15 — Workstream O: the reservation, preflight and report-kit refusal sweep** — IMPL-17 — files: `tools/inner_redispatch.py`, `tools/report_preflight.py`, `tools/report_kit.py`, `tests/test_inner_redispatch.py`, `tests/test_report_preflight.py`, `tests/test_report_kit.py`, `tests/refusal_routes_inner_redispatch.py`, `tests/refusal_routes_report_preflight.py`, `tests/refusal_routes_report_kit.py` — complexity: L — reasoning: high
- **Agent 16 — Workstream P: the steering sentences** — IMPL-18 — files: `start-impl/SKILL.md`, `references/execution-cost-controls.md` — complexity: S — reasoning: standard

Wave 5 runs as two runs: a native run for Agents 12 to 15, and a delegated run for Agent 16. The five agents own disjoint paths. The four relations between them:
- None records a measurement over another's bytes.
- None extends an artifact another creates: each sweep card creates its own table modules, and none edits the census module.
- None moves a recorded value: IMPL-18 adds no byte to `start-impl/SKILL.md`, and the rest is Python.
- None removes anything another needs.

A test one sweep card's tail breaks in a module another agent owns is named and repaired by the integration owner under a declared `--integration-path`.

### Guide execution wave 6 (parallel; after wave 5)
- Relation forced by: records a measurement over another card's bytes — IMPL-19's review measures `tools/round_close.py`, `tools/inner_redispatch.py`, `tools/wave_driver.py` and `tools/round_evidence.py`, which IMPL-14 to IMPL-17 rewrite; dependency — IMPL-19 runs IMPL-8 to IMPL-10's skill under IMPL-12's reader, and IMPL-20's cells take IMPL-17's named cycle with IMPL-18's numbering; file ownership — IMPL-20 rewrites `tests/test_consumer_chain_e2e.py` and `tests/artifact_layout.py` after IMPL-13 and IMPL-11
- **Agent 17 — Workstream Q: the first intake** — IMPL-19 — files: `docs/audits/` — complexity: M — reasoning: high
- **Agent 18 — Workstream R: the refusal-route chain cell** — IMPL-20 — files: `tests/test_consumer_chain_e2e.py`, `tests/artifact_layout.py`, `tests/test_refusal_route_chain_e2e.py` — complexity: L — reasoning: standard

Wave 6 runs as two runs: a native run for Agent 17, and a delegated run for Agent 18. Their paths are disjoint, and neither measures, extends, moves or removes anything of the other.

| Guide execution wave | Agents | Cards | Complexity | Reasoning | Start profile | Dependencies | Target repository | Fast lane | Wave lane | Full lane |
|---|---|---|---|---|---|---|---|---|---|---|
| 1 | 1 | 1 | L | high | default | none | `/Users/botmateusz/workspaces/claude/claude-skills-overhead-cuts` | `full — no shallower recall admission` | `full — no shallower recall admission` | `python3 tools/concurrent_test_run.py` |
| 2 | 4 | 4 | L | high | default | wave 1 | `/Users/botmateusz/workspaces/claude/claude-skills-overhead-cuts` | `full — no shallower recall admission` | `full — no shallower recall admission` | `python3 tools/concurrent_test_run.py` |
| 3 | 2 | 2 | L | standard | default | wave 2 | `/Users/botmateusz/workspaces/claude/claude-skills-overhead-cuts` | `full — no shallower recall admission` | `full — no shallower recall admission` | `python3 tools/concurrent_test_run.py` |
| 4 | 4 | 6 | L | high, standard | default | wave 3 | `/Users/botmateusz/workspaces/claude/claude-skills-overhead-cuts` | `full — no shallower recall admission` | `full — no shallower recall admission` | `python3 tools/concurrent_test_run.py` |
| 5 | 5 | 5 | XL | high, standard | default | wave 4 | `/Users/botmateusz/workspaces/claude/claude-skills-overhead-cuts` | `full — no shallower recall admission` | `full — no shallower recall admission` | `python3 tools/concurrent_test_run.py` |
| 6 | 2 | 2 | L | high, standard | default | wave 5 | `/Users/botmateusz/workspaces/claude/claude-skills-overhead-cuts` | `full — no shallower recall admission` | `full — no shallower recall admission` | `python3 tools/concurrent_test_run.py` |

**Worker targeted commands.** A worker runs its card's own reading and the tests that read its files, by module, class or method name, never as the whole suite:
- the card's source cell, in its own invocation, and the routing reading or the matrix reading its card names;
- the card's new test modules, whole;
- the whole-tree readers its Scope names, by name;
- the `CLAUDE.md` context one-liner over each scoped `references/*.md` and `*/SKILL.md`;
- `python3 -m ruff format --check`, `python3 -m ruff check` and `python3 -m mypy`.

**Not in a worker:**
- the whole suite;
- the `test_wave_driver*`, `test_round_close*`, `test_terminal_owner*`, `test_admission_parity_e2e*` and other end-to-end modules, each whole, unless its Scope names it whole;
- `python3 tools/context_budget_rerecord.py apply`, in any form;
- `./install.sh`;
- any other repository, a consumer repository included;
- a real `agy`, `claude` or `codex`, except the review owner's own `/pragmatic-review` (IMPL-19);
- any read or write under `~/.gemini`;
- any push or remote call.
The whole-tree gate runs everything else.

**Environment.** Run every reading from the repository root under the skills-runtime venv interpreter first on `PATH`, with `PYTHONPATH` and `VIRTUAL_ENV` unset, as `scripts/env.sh` sets them.

Runs and integration:
- **Records root.** Every `prepare` and `close-round` passes `--records-root /Users/botmateusz/workspaces/claude/claude-skills/.plumbrule/tmp.noindex/evidence/c30-next-20261116/records.noindex`. Run `tools/claude_models.py refresh` before `prepare`, `report-kit` and `launch-verify`.
- **Run IDs.**
  - Wave 1 is `c30-tr-w1` and wave 2 `c30-tr-w2`, both native.
  - Wave 3 is `c30-tr-w3`, delegated.
  - Waves 4, 5 and 6 each prepare a native run, `c30-tr-wN`, with their `high` cards, and a delegated run, `c30-tr-wNd`, with their `standard` cards.
  - Each wave is closed by `close-round N c30-tr-wN`, with `--with-run c30-tr-wNd` where a delegated run exists. The last is `close-round 6 c30-tr-w6 --with-run c30-tr-w6d --final`, under the integration owner `close-round` records.
- **Executor flags.** A native `prepare` passes no executor choice. A delegated `prepare` passes `--executor-choice docs/audits/operator-decisions-20261109-2150-x10-executor-act-16128.md#X-10 --cycle-invocation claude-code:04987605-2793-42c9-8947-388e1b544925 --orchestrator-runtime claude-code`. Under another session ID, a delegated `prepare` refuses `EXECUTOR_INVOCATION_MISMATCH`. The coordinator then needs a fresh executor act, or runs those agents natively at their tier.
- **The OP-01 checkpoint.** After wave 3, one whole-suite run, as `## Open at planning` states.
- **Blocker mode** (`G-426`). Before each wave, final close or verifier, check whether a hotfix is in flight; while one is, start none of them.
- **The re-record.** At the final integration, before the full gate, the two-pass context re-record runs, as `## Open at planning` states.
- **Whole-tree gate.** The final close's `full-gate` is the round's integrated whole-tree run, once, at the round's final integration commit, with the layout-differential lane included. It runs under the host gate lock on a quiet host, with `/usr/local/opt/node@22/bin` first on `PATH`.
- **Final readings.** `close-round --final` runs the seven source cells in its clean clone.
- **OP-07's rows.** The coordinator's `G-162` choice, as `## Open at planning` states, comes before the final close.
- **Report kit.** Run `round_close.py report-kit` at the round's final integration commit, with `--output-dir /Users/botmateusz/workspaces/claude/claude-skills/.plumbrule/tmp.noindex/evidence/c30-next-20261116/report-kit-tr` and every run directory.
- **Before the verifier.** With no wave, gate, hotfix or protected owner in flight, the protected verifier launches with explicit model and effort after `protected_runtime_record.py --preflight` reads `ready`. Its `IV-` rows carry `Class:` and the `First found by:` clause.
- **Release step.** Under `G-162` and `G-175`, the coordinator releases 16.12.68 once, after every card is verified, and `./install.sh` links `toolkit-repair`.
- **Closing outcome.** At the closing verification-chain head, the owner of `docs/audits/operator-findings-20261203-1439-toolkit-repair.md` re-runs the seven readings with their controls. Business-verify then reads the Goal doc's BC-1 to BC-9.

## Handoff
- Source: `docs/audits/operator-findings-20261203-1439-toolkit-repair.md`
- Scope: `docs/audits/operator-findings-20261203-1439-toolkit-repair.md#OP-01`, `docs/audits/operator-findings-20261203-1439-toolkit-repair.md#OP-02`, `docs/audits/operator-findings-20261203-1439-toolkit-repair.md#OP-03`, `docs/audits/operator-findings-20261203-1439-toolkit-repair.md#OP-04`, `docs/audits/operator-findings-20261203-1439-toolkit-repair.md#OP-05`, `docs/audits/operator-findings-20261203-1439-toolkit-repair.md#OP-06`, `docs/audits/operator-findings-20261203-1439-toolkit-repair.md#OP-07`
- State: `planned`
- Evidence: `uncommitted`; planned at `0edd972e5c7f35846134ccc9488b48c1b11164a1`, where every planning reading ran. Its staged gate and plan admission ran in a shared clone of it
- Next: `/start-impl docs/impl-guides/operator-findings-20261203-1439-toolkit-repair-impl-guide-20261203-1447.md`
