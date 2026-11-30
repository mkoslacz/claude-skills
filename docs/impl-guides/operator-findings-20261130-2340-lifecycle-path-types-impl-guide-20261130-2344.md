# Implementation guide — lifecycle path types: one owner, `tools/lifecycle_paths.py`, constructs `LifecycleRef` and `PhysicalPath` with one conversion each way (OP-01); `blob_at`, `history` and `read_artifact` take `path: PhysicalPath` and every lifecycle Git, history and content read in `tools/` routes through them, so mypy refuses a folded ref or bare `str` at a sink (OP-02); a code-owned census fails on a new unclassified sink, and `CLAUDE.md` names both (OP-03)

**Toolkit version:** 16.12.56
**Source:** `docs/audits/operator-findings-20261130-2340-lifecycle-path-types.md`
**Generated:** 2026-11-30 23:44 CET
**Severity filter:** medium
**Start profile:** default
**Goal doc:** `docs/impl-guides/operator-findings-20261130-2340-lifecycle-path-types-impl-guide-20261130-2344-goal.md`
**First guide:** `docs/impl-guides/operator-findings-20261130-2340-lifecycle-path-types-impl-guide-20261130-2344.md`
**Parent cycle:** `docs/impl-guides/review-cycle-direct-change-20261130-2344.md`
**Acceptance sweep:** none

## Subject history and triage

This guide plans the lifecycle-path-types package from one root, `docs/audits/operator-findings-20261130-2340-lifecycle-path-types.md`. Its three findings become eight cards in seven agents and three waves:
- `OP-01` → IMPL-1: the owner `tools/lifecycle_paths.py`, the two `NewType`s, the `finding_guard` loader, one conversion each way, the existing resolvers as thin callers, the 33 untyped folds routed through the typed `canonical_ref`, and the 14 annotations that surfaces (`G-418` (1), (2), (3)).
- `OP-02` → IMPL-2: the three typed sinks and the mypy misuse test (`G-418` (4), (5), (7)). Then IMPL-3 to IMPL-7, by file group: every lifecycle Git object, history and content read of `tools/` routes through the sinks, and the identity sides of the four instance comparisons hold `LifecycleRef`. The source allows this split ("the planner may split it by file group").
- `OP-03` → IMPL-8: `tests/test_lifecycle_path_census.py` with `lifecycle_sink_census` and `NOT_LIFECYCLE`, and the amended `CLAUDE.md` sentence (`G-418` (6), (7), (8)).

IMPL-1 and IMPL-2 are `high`: each triage line names a new shared mechanism every later card depends on — the owner and its types, then the typed sinks. IMPL-3 to IMPL-8 are `standard`. Under `docs/audits/operator-decisions-20261109-2150-x10-executor-act-16128.md#X-10`, `standard` runs on Codex Luna and `high` stays with Claude, so IMPL-1 and IMPL-2 share Agent 1 in wave 1, IMPL-3 to IMPL-7 take five parallel delegated agents in wave 2, and IMPL-8 takes wave 3 alone.

The decisions are recorded in three places:
- `docs/audits/operator-decisions-20261130-0909-structural-class-queue-and-iv01-carding.md#G-408` holds Mateusz's "D1-B"; this package is its item (1). Item (2), the layout-differential run, is a separate later cycle (`G-418-Q11`).
- `docs/audits/operator-decisions-20261130-2343-ptc-source-defaults.md` holds the coordinator's continuous-mode defaults `G-418-Q1` to `G-418-Q12` for Mateusz's review; the source's `G-DECISION` row carries the same twelve.
- `docs/audits/operator-decisions-20261109-2150-x10-executor-act-16128.md#X-10` sends economy and standard implementation to Codex Luna.

The floor is `medium`, all three findings are `medium`, and the source's own Handoff names this invocation.

**One card needs a decision.** IMPL-1 carries the question of how `review-cycle/SKILL.md`'s step table claims the new module. `tests.test_continuous_mode_contract.StepOwnershipTests.test_every_shipped_tool_is_claimed_by_a_step` asserts that the table claims every `tools/*.py` but `__init__.py`, so the module's own commit reddens it otherwise. The source counted no `SKILL.md` change (`E-14`), and the coordinator's brief says never to grow a `SKILL.md`. The coordinator answers it before wave 1 is prepared (`## Open at planning`).

The package stamp `2344` is the coordinator's: the parent cycle plan `docs/impl-guides/review-cycle-direct-change-20261130-2344.md` carries it, and the coordinator writes that plan after this guide. This planning run started after the coordinator's brief; its first reading ran at 23:46 CET. The planner wrote this guide and its Goal doc off-tree, and ran the staged gate and plan admission in a shared clone.

`python3 references/finding_guard.py open --root .` at the planning base prints `open findings: 63 / 1924` (`plan/runs/open-base.txt`). `OP-01` to `OP-03` are among them, all `unplanned`. Each open ref's own finding row was matched against the subject's keywords with `plan/lineage.py`: `canonical_ref`, `_canonical_artifact_path`, `artifact_file`, `_blob_at`, `committed_artifact_path`, `LifecycleRef`, `PhysicalPath`, `NewType`, `lifecycle_paths`, "physical path", "physical artifact", "folded", "alias fold", "artifact root", `docs/plumbrule`, layout `new`, `physical_open_census` and `identity_spelling_census` (`plan/runs/lineage-open.txt`). Three other open rows match, and only on `docs/plumbrule` or "artifact root":
- `docs/audits/operator-findings-20260908-1720-round-23-package.md#OP-04`, `docs/audits/outcome-review-operator-findings-20260908-1112-round-21-package-20260908-1655.md#EFF-03` and `docs/impl-guides/operator-findings-20260908-1112-round-21-package-impl-guide-20260908-1205-verify-report-20260908-1436.md#IV-02`.
- They concern the layout's writer side (where a new artifact is born), not the identity-versus-physical seam. So no card carries an extra recurrence Source.

The subject's lineage, walked before any card was written:
- The ten instance repairs (`E-03`: v19 CR-01 to v156 CR-02, 16.8.1 to 16.12.56) each closed the findings they named, and their verifications recorded the cards `verified`. Each is a converged cycle on its own instance; the class reappearing is this cycle's subject, not a retroactive failure of any of them.
- `docs/audits/pragmatic-review-report-v149.md#CR-01` and `-v150.md#CR-03` added `physical_open_census` and `identity_spelling_census`. Both converged. `E-12` measures that both missed v153 and v156 CR-02, which is this package's motivation and not an attempt on its subject.
- No earlier card typed the seam: `git grep -n NewType -- 'tools/*.py' 'references/*.py'` prints nothing at the planning base (`E-04`).

The convergence gate:
- **`OP-01`, the owner and its conversions.** Attempted count 0.
- **`OP-02`, the typed sinks.** Attempted count 0.
- **`OP-03`, the code-owned census.** Attempted count 0; the two hand-listed censuses are a different mechanism that converged.

Neither arm fires. The paperwork gate does not fire either: every earlier cycle on the neighbouring subjects changed tool or test files.

This guide proposes nothing `rejected`, `discharged` or `landed` and writes no decision row.

## Planning base and evidence

- **Base.** The planning base is `4f7e6ea158a0f2543dbb7c598e1b1505a73cb97d`, the register's commit. The source read `tools/` at `37cbd246`; `git diff --stat 37cbd246 4f7e6ea1` names three lifecycle documents only (the spec, the source and the register), so no `tools/` byte moved. Every source reading at the planning base prints its emission value byte for byte: `OP-01` 40 lines, `OP-02` 5, `OP-03` 114 (`plan/runs/readings-base.txt`, diffed against the source author's `readings/op01-head.out`, `op02-head.out` and `op03-head.out`).
- **Trees,** all `git clone --shared` clones under `/Users/botmateusz/workspaces/claude/claude-skills/.plumbrule/tmp.noindex/evidence/c30-next-20261116/ptc/`:
  - `pclone`, at the planning base. The staged gate and plan admission ran there over this guide and its Goal doc, staged. It is left in place.
  - `pbase`, at the planning base. Every base reading and the reader census ran there.
  - `pprobe`, the planning base with the automated typing probe `plan/probe_op01.py` applied.
  - `pstand`, the planner's stand-in, branch `standin`, commit `d1e3ea50`: the stand-in owner `plan/standin/lifecycle_paths.py` as `tools/lifecycle_paths.py`, the 33 folds routed through it, the step-table claim (+28 B), the amended `CLAUDE.md` sentence (+120 B), a minimal `tests/test_lifecycle_paths.py` with the mypy misuse test and a minimal census module carrying the source's stand-in table. The stand-ins are planning evidence, not deliverables; a writer may word and build everything differently.
- **How the readings ran.** `plan/` below is this planner's folder in that `ptc/` directory. Every command runs through `/bin/sh -c` from the tree's root, under the skills-runtime venv interpreter `/Users/botmateusz/.claude/skills-runtime/bin/python3` (Python 3.14.10, mypy 2.3.0) first on `PATH`, with `PYTHONPATH` and `VIRTUAL_ENV` unset (`scripts/env.sh`). `plan/readings.py` extracts each `Read how` command from the committed source report and runs it. The leads are `plan/leads/L1.cmd` to `L8.cmd`, each one line, generated from the classification table by `plan/leads.py`. Logs are in `plan/runs/`. Every run exited 0.
- **mypy at the planning base.** `python3 -m mypy` prints `Success: no issues found in 55 source files` (`plan/runs/mypy-base.txt`).
- **What typing the fold costs** (`plan/probe_op01.py`, `plan/runs/mypy-op01-probe.txt`). The probe writes the stand-in owner, makes `report_preflight._guard` and `round_close.canonical_ref` the owner's, and routes every `_canonical_artifact_path` reference in `tools/` through the typed `canonical_ref`. mypy then reports 14 errors in 2 files: the 12 of `E-09` in `tools/round_close.py` (5 `[index]`, 2 `[call-overload]`, 2 `[return-value]`, 2 `[arg-type]`, 1 `[assignment]`), and 2 `[index]` in `tools/round_evidence.py` at lines 2482 and 2488, where a `dict[LifecycleRef, …]` is indexed by a `str`. They are lost annotations, not new defects.
- **What the source's census population is** (`plan/census_broad.py`, `plan/runs/census-broad-base.txt`, `plan/classify.py`). The source's three shapes give 88 `path:function` keys and 113 sites. Twenty-four further Git object names spell the revision literally, `f"HEAD:{x}"` or the index's `f":{x}"`, which the source's shape (a) does not match. With them the census reads 93 keys and 136 sites. The planner classified every key (`## Census key classification at the planning base`): 2 resolvers that move into the owner, 39 lifecycle keys, 6 mixed keys and 46 non-lifecycle keys.
- **What a new `tools/` module trips** (the reader census below, run on `pstand`). `tests.test_continuous_mode_contract.StepOwnershipTests` requires the step claim (IMPL-1's decision). `tests.test_lifecycle_gate_dispatch.InstalledToolkitRecipeSweepTests` refuses a claim that strips `<resolved-toolkit>/` from a tracked executable: the stand-in's first byte-neutral attempt did exactly that and reddened it. With the claim appended to the open-set row `read open set and parked branches` as a semicolon and the module's path in a code span (+28 B, 47,764 → 47,792 B), every one of the 1,497 candidate reader methods passes, `python3 tools/context_budget_rerecord.py check --root .` prints `context budget: check OK; 0 files changed`, the `CLAUDE.md` context one-liner prints `(39443, 'delivery')` for `review-cycle/SKILL.md` (from `(39471, 'delivery')`) and `python3 tools/skill_payload_budget.py` exits 0.
- **The stand-in's readings** (`plan/runs/readings-stand.txt`). `OP-01` prints the 6 ad hoc resolvers the stand-in leaves (the owner line is gone), `OP-02` prints nothing, `OP-03` prints nothing with the source's stand-in table. mypy reports the probe's 14 errors. The stand-in misuse test passes and leaves no `.mypy_cache` in the tree.
- **The negative controls' exact texts** (`plan/runs/mypy-controls-stand.txt`, mypy on a throwaway module against the stand-in owner):
  - `Non-overlapping equality check (left operand type: "LifecycleRef", right operand type: "PhysicalPath")  [comparison-overlap]`;
  - `Invalid index type "PhysicalPath" for "dict[LifecycleRef, int]"; expected type "LifecycleRef"  [index]`;
  - `Non-overlapping container check (element type: "PhysicalPath", container item type: "LifecycleRef")  [comparison-overlap]`;
  - `Argument 2 to "read_artifact" has incompatible type "LifecycleRef"; expected "PhysicalPath"  [arg-type]`;
  - `Argument 3 to "history" has incompatible type "LifecycleRef"; expected "PhysicalPath"  [arg-type]`;
  - `Argument 3 to "blob_at" has incompatible type "str"; expected "PhysicalPath"  [arg-type]`.

  `PhysicalPath("…")` written outside the owner is not a mypy error: `OP-01`'s reading, not mypy, holds "only the owner constructs either type".
- **The migration leads work** (`plan/runs/probe-lead-control.txt`). On `pprobe`, `tools/terminal_recovery.py:_same_subject`'s `git show` was routed through `blob_at` and `committed_physical_path`: L7 then printed six keys instead of seven, and mypy added no error in that file. Handing the same site `canonical_ref(row["path"])` gave `tools/terminal_recovery.py:435: error: Argument 3 to "blob_at" has incompatible type "LifecycleRef"; expected "PhysicalPath"  [arg-type]`. The file was restored.
- **Census of readers.** Not the full suite.
  - `plan/methodmap.py` and `plan/methodmap_rc.py` walked every tracked `tests/*.py` with `ast` and listed the test methods that name `tools/`, a `*.py` glob, `CLAUDE.md`, `pyproject.toml`, `review-cycle`, a `SKILL.md`, `mypy` or the census module.
  - `plan/census.py` ran those 1,497 methods in-process under an audit hook, one process per module, at the planning base and again on `pstand`. The hook records every `open` of a `tools/*.py` file, `CLAUDE.md`, `pyproject.toml`, `tests/test_source_field_census.py` and `review-cycle/SKILL.md`, and every listing of `tools/` and `tests/`. Imports, `linecache` and child processes are not observed. Results: `plan/runs/census-base-all.jsonl`, `plan/runs/readers-by-file.json`.
  - Each card's Definition of Done names the classes measured opening its files, and the corpus sweeps among them (read from `tests/gate_scope.py`'s declarations). `tests.test_project_context_contract` opened no `CLAUDE.md` in-process and is named on the coordinator's instruction.
- **Context and size.** At the planning base the `CLAUDE.md` context one-liner prints `[]` for `CLAUDE.md` and for every `tools/*.py` and `tests/*.py` path a card changes, and `(39471, 'delivery')` for `review-cycle/SKILL.md`. `python3 tools/skill_payload_budget.py` reports `impl-guide` at 47,953 B against the 48,000 B target, and `review-cycle/SKILL.md` is 47,764 B. `CLAUDE.md` is 74,247 B; the stand-in sentence is +120 B.
- **Version.** The toolkit read `16.12.56` from `version.txt` at the start of this run, and that is the version recorded above.
- **Whole-tree baseline.** `Ran 6242 tests in 502.6s across 148 modules (0 failed)`: `python3 tools/concurrent_test_run.py`, the 16.12.56 release gate at `a01a0f652e64bf367fb0a4a7d6df9e411aa5d238` on this host (148 timing records at `jobs` 18, 6,242 tests, every `returncode` 0, `plan/runs/timings-a01a0f65.tsv`). Later commits are the release commit, the spec, this source and its register. They change gate inputs (`version.txt`, `CHANGELOG.md`, `CLAUDE.md`), so no run is reused. The round's own integrated whole-tree run, at its result commit, is its measurement. IMPL-1, IMPL-2 and IMPL-8 add tests, so the round's count rises.

## Triage notes

Decisions this guide relies on, never restated here as decisions:
- `docs/audits/operator-decisions-20261130-0909-structural-class-queue-and-iv01-carding.md#G-408`: "D1-B", item (1).
- `docs/audits/operator-decisions-20261130-2343-ptc-source-defaults.md`, `G-418-Q1` to `G-418-Q12`: the coordinator's continuous-mode defaults, for Mateusz's review. Q10 keeps both taint censuses, Q11 keeps item (2) out, Q12 sets the round bound 20, and Q5 leaves the written-versus-folded comparison a named residual (P1 not promoted).
- `docs/audits/operator-decisions-20261109-2150-x10-executor-act-16128.md#X-10`: economy and standard implementation under the invocation `claude-code:04987605-2793-42c9-8947-388e1b544925` runs on Codex Luna at its strongest accepted effort, through the Claude Workflow delegated pipeline; `high` stays with Claude.
- `docs/plumbrule/repo-conventions.md` does not exist in this repository. The owner goes to `tools/`, where `CLAUDE.md`'s structure keeps the toolkit's code, and the tests to `tests/`. IMPL-1's Context says why no existing module can own the types.

**Deviations from the source, with reasons.** None narrows a requirement:
1. **The census also matches object names with a literal revision.** `OP-03` (a) names `f"{rev}:{path}"`, and the source's reading matches it only with both parts formatted. Twenty-four Git object names in `tools/` spell the revision as `HEAD:` or the index's `:`. Five functions the source's shapes miss entirely read lifecycle artifacts this way, and four keys it does match read more of them: `wave_driver._initial_target_iv_feedback` reads the verification feedback at `HEAD`, the site 2403c9e9 repaired for v144. `OP-03`'s Class clause ("every Git object … site") covers them. So IMPL-8's census matches `f"HEAD:{x}"` and `f":{x}"` too, and IMPL-3, IMPL-4, IMPL-6 and IMPL-7 migrate the lifecycle ones. The source's narrow reading stays verbatim; its population is a subset, so its target 0 is reached either way.
2. **A `SKILL.md` edit the source did not count.** A new `tools/*.py` module must be claimed in `review-cycle/SKILL.md`'s step table (`## Planning base and evidence`). `E-14`'s "mandatory-path bytes: 0" is kept under IMPL-1's recommended answer A and becomes +28 B under B. That is IMPL-1's decision.
3. **`tests/test_source_field_census.py` joins IMPL-1's Scope.** `physical_open_census` derives a function whose `str` parameter reaches an unresolved path join as a path opener, and skips only the functions `PHYSICAL_RESOLVERS` names. The owner's resolvers fold and then join, so the census may flag them and every caller handing them an identity. The stand-in's factoring did not trip it, and a writer's may. IMPL-1 then adds the owner's two conversions to `PHYSICAL_RESOLVERS` with one reason each, and nothing else in that module changes. `G-418-Q10` keeps both censuses; it does not freeze their registry of resolvers.
4. **Six cards for `OP-02` instead of a guess at "about 29 functions".** The classification reads 41 keys that must route through the sinks (2 of them IMPL-1's resolvers) and 6 mixed keys. `A-01`'s provisional 29 counted Git-site functions only; the direct disk reads of lifecycle Markdown (`render_progress`, `resume_machine`, the `_refuse_*` guards, `close_round`, the `repair_*` readers) and the literal-`HEAD` reads are lifecycle too. `A-01` says a different split changes the size, not the outcome.
5. **The sinks' contract is fixed here, because five parallel cards depend on it.** `G-418` (4) names `blob_at(root, commit, path)`, `history(root, head, path)` and `read_artifact(root, path)` and no more. IMPL-2 gives them the argv, flags, decoding and error forms the existing sites use, so no migration changes runtime behaviour (`B-11`).
6. **Two residuals named beside `A-03`.** The three single-path sinks cannot carry a `cat-file --batch` read without multiplying its Git processes: `round_close._head_texts` reads the names it just listed in one batch, and `context_packet._exact_blob` is `_blob_at`'s fast path for an exact spelling that names a blob. `_head_texts`' key is classified with its reason, and `_exact_blob` is no census shape; neither can read a file other than the spelling Git holds. An object name built by concatenation instead of an f-string escapes the census, as an indirect open does; none exists at the planning base, and no card may introduce one.
7. **Planner additions that make `B-11` and the census checkable.** IMPL-1 pins each thin caller's four-state answer with characterization tests first, because the existing resolvers disagree on the both-roots state and no test pins it today. IMPL-8 refuses a stale `NOT_LIFECYCLE` key, so an exemption cannot outlive its reason.

**Choices the sources left to the planner, taken here and not operator decisions:**
1. **Three waves.**
   - Wave 1: Agent 1, native Claude at `high`, runs IMPL-1 then IMPL-2.
   - Wave 2: five delegated agents at `standard`, one card each, IMPL-3 to IMPL-7, on disjoint files.
   - Wave 3: one delegated agent at `standard`, IMPL-8.
   - The wave 1 → 2 boundary is forced by dependency, by file ownership and by the delegation scope (one agent cannot carry both runtimes). The wave 2 → 3 boundary is relation 1: IMPL-8's census measures every byte wave 2 rewrites.
2. **mypy stays green after every wave.** IMPL-1 ends at `python3 -m mypy` exit 0 by typing its 14 surfaced annotations, and IMPL-2's sinks have no caller yet. In wave 2 each card changes no parameter or return type of a function that a file outside its own card calls, so five worktrees that each type-check merge into a tree that type-checks. The functions each card must keep are listed in its What to do, measured by `plan/runs/` call-graph reading. A signature a card wants to change outside that rule is a plan defect it reports, never a cross-card edit.
3. **The four wave relations, derived:**
   - Relation 1: IMPL-8's census is a measurement over every `tools/*.py` byte IMPL-1 to IMPL-7 rewrite, so it takes wave 3, after every byte-changing sibling.
   - Relation 2: IMPL-2 extends `tools/lifecycle_paths.py` and `tests/test_lifecycle_paths.py`, which IMPL-1 creates. Neither is a lifecycle artifact, but they share one agent by file ownership anyway.
   - Relation 3, derived by running the readers that write recorded values: the new module moves `StepOwnershipTests`' claimed set (IMPL-1's decision) and may move `physical_open_census` (deviation 3). The step claim moves no context figure under either answer (measured). `CLAUDE.md`'s sentence moves no figure (`[]`). No card changes `pyproject.toml`, a fixture or a payload figure.
   - Relation 4: no card removes anything another card measures.
4. **No claim conflicts.** IMPL-1 claims the owner, the conversions and the folds. IMPL-2 claims the sinks. IMPL-3 to IMPL-7 claim disjoint key sets of one classification table. IMPL-8 claims the census over the remainder. On the stand-in, every reader holds with IMPL-1's and IMPL-2's names together.
5. **A per-card lead beside the source's reading.** `OP-02`'s reading reaches its target in wave 1 by IMPL-2's sinks, so IMPL-3 to IMPL-7 each also read a lead their own work moves: the census sites left in their own lifecycle keys, their mixed keys' residual kinds, and any census key in their files the table does not list.
6. **Scope floor, derived.** Each Area cell's paths are covered:
   - `OP-01`'s names `tools/lifecycle_paths.py` (new), `tools/round_close.py`, `tools/context_packet.py`, `tools/outcome_measurement_recovery.py`, `tools/reader_adjudications.py`, the nine fold files and `tests/test_lifecycle_paths.py` (new): IMPL-1.
   - `OP-02`'s names `tools/lifecycle_paths.py` and `tests/test_lifecycle_paths.py` (IMPL-2) and the functions of `round_close`, `context_packet`, `outcome_measurement_recovery`, `launch_preconditions`, `protected_runtime_record`, `report_preflight`, `reader_adjudications`, `round_evidence`, `wave_driver`, `durable_projection`, `terminal_owner`, `terminal_recovery`, `protected_codex` and `inner_redispatch` (IMPL-3 to IMPL-7). `tools/terminal_owner.py` is named by `_gate_blob`, which reads gate evidence JSON; it is classified not lifecycle, so no card changes that file. `tools/global_gate_resumption.py` and `tools/observation_correction.py` join IMPL-3 as callers of `_committed_blob` and `_history` (`E-10`).
   - `OP-03`'s names `tests/test_lifecycle_path_census.py` (new) and `CLAUDE.md`: IMPL-8.
   - Of the tracked `tests/*.py` that name a scoped path, only `tests/test_source_field_census.py` binds a value to the code (its resolver registry), so it joins IMPL-1. The others read live bytes and are named as readers.
7. **Gate reader.** No card scopes a module `GATE_COMMANDS` runs as a `markdown-*` reader, so no card carries `**Gate reader:**`.
8. **Whole-tree readers, named.** Each Definition of Done names every reader class the census measured opening its files, and the corpus sweeps whose live subject holds them. New tests compare exact values with `assertEqual`, and a text-presence assertion on `CLAUDE.md` declares `PROSE_CONTRACT_SUBJECT` (`CLAUDE.md`, gotcha "A behavioural test that reads fixture text is still checked as prose").
9. **No runtime change, checked where it runs.** `NewType` is erased. The 12 `CHAIN_MATRIX` cells and every other end-to-end module run at the round's result commit, one module per process, as regression checks: `tests.test_consumer_chain_e2e` and `_2` to `_10`, `tests.test_delivery_flow_e2e` and `_2` to `_6`, `tests.test_admission_parity_e2e` and `_2`, `_3`, `tests.test_replan_admission_e2e` and `_2`, `tests.test_repair_round_label_e2e` and `_2`, `tests.test_protected_on_demand_e2e` and `_2`, and `tests.test_foreign_repo_gate`.

Source assumptions carried into the cards:
- `A-01`: the classification is the planner's, with one reason per non-lifecycle key; the verifier reads it, and IMPL-8 carries it into `NOT_LIFECYCLE`.
- `A-02`: the misuse test costs a few seconds; IMPL-2 records its time from the run of record.
- `A-03`: indirect opens stay a named residual, with deviation 6's two.

## Open at planning

- **IMPL-1's decision.** The coordinator answers it before wave 1 is prepared, in the decision register, and the answer binds IMPL-1's DoD bullet on `review-cycle/SKILL.md`'s size.
- **The executor act's invocation.** `X-10` binds `claude-code:04987605-2793-42c9-8947-388e1b544925`, and this planning run's environment carries that session id. A delegated `prepare` under any other session id refuses `EXECUTOR_INVOCATION_MISMATCH`. The coordinator then needs a fresh executor act, or runs those agents natively at their tier.
- **The round bound.** 20, `G-418-Q12`; the parent plan's `**Budget decision:**` carries it.
- **No context re-record is owed** under either answer (measured). If a writer's text reaches a mandatory-path file anyway, the integration owner runs the two-pass re-record, and the writer records the move.
- **A toolkit defect a card exposes** stops that card `blocked`, naming it. A card does not repair code outside its own Scope, and never changes another card's file or signature.
- **The P1 targeted gate.** A P1 commit that stages a non-`.py` path outside `docs/` (`CLAUDE.md`, `review-cycle/SKILL.md`) runs every test module. Writers never commit, so this binds only the integration owner.
- **Delegated sandboxes.** A Codex `workspace-write` sandbox may refuse `ps`, a temporary mypy cache outside the worktree, or the end-to-end modules' Git children. A check the sandbox refuses is a pending check through `tools/writer_checks.py`, never a card failure, and the final close runs it.
- **A gate under load.** At the baseline, the slowest modules on this host were the consumer-chain shards (up to 300.4 s) and `tests.test_terminal_owner` (231.2 s), at `jobs` 18. A timeout or error under load is no card's failure: the gate owner reruns the whole-tree gate under the host lock on a quiet host and records the load beside the rerun.
- **The release step.** `version.txt`, `CHANGELOG.md` and `CLAUDE.md`'s `- Version:` line change once, after every card is verified and `CLAUDE.md`'s readers run (`G-162`, `G-175`). No card adds a skill, so `./install.sh` links nothing new.
- **Evidence retention.** Run no `evidence_retention.py prune --apply` or `sweep --apply` over `/Users/botmateusz/workspaces/claude/claude-skills/.plumbrule/tmp.noindex/evidence/c30-next-20261116` until the closing outcome is committed. Its `ptc/` folder holds this guide's planning evidence, the stand-ins and the probes the verifier may re-run.

Outside this guide's scope, and named so their absence is not read as completion:
- the other 60 refs `finding_guard.py open` lists at the planning base;
- `G-408` item (2), the layout-differential run (`G-418-Q11`);
- the specification's P1 (`WrittenRef`) and P2 (retiring the two taint censuses), unanswered and not promoted;
- the written-versus-folded comparison residual (`C-02`, `G-418-Q5`) and the residuals of `A-03` and deviation 6;
- `references/` and `tests/` as typing boundaries (`G-418-Q4`);
- any byte of a `SKILL.md` other than IMPL-1's step claim, and any mandatory-path reference.

## Requirement trace

| Source | Production caller and owner | Observable | Integration owner |
|---|---|---|---|
| `docs/audits/operator-findings-20261130-2340-lifecycle-path-types.md#OP-01` | Every `tools/` reader that folds a ref or resolves a file: `round_close.canonical_ref` and `artifact_file`, `round_close._blob_at`, `context_packet.committed_artifact_path`, `outcome_measurement_recovery._physical` and `reader_adjudications`' loader call the owner `tools/lifecycle_paths.py`; `report_preflight._guard` is the owner's loader. IMPL-1, Agent 1 | `OP-01`'s reading; lead L1; `python3 -m mypy` | Orchestrator integration owner |
| `docs/audits/operator-findings-20261130-2340-lifecycle-path-types.md#OP-02` | The CLIs `round_close.py`, `wave_driver.py`, `round_evidence.py`, `inner_redispatch.py`, `launch_preconditions.py`, `protected_runtime_record.py` and the readers they import reach Git and disk through `blob_at`, `history` and `read_artifact`. IMPL-2 (sinks, Agent 1); IMPL-3 to IMPL-7 (Agents 2 to 6) | `OP-02`'s reading; leads L2 to L7; the misuse test; `python3 -m mypy` | Orchestrator integration owner |
| `docs/audits/operator-findings-20261130-2340-lifecycle-path-types.md#OP-03` | The release gate, `python3 tools/concurrent_test_run.py` at depth `full`, runs `tests/test_lifecycle_path_census.py`. A session reads the amended `CLAUDE.md` sentence. IMPL-8, Agent 7 | `OP-03`'s reading; lead L8; the census test | Orchestrator integration owner |

No reading opens another repository, and no test reads one: every repository a test builds is synthetic, under a temporary directory it deletes.

## Census key classification at the planning base

Read with `plan/census_broad.py` at the planning base: the source's three shapes plus object names whose revision is `HEAD:` or the index's `:` (deviation 1), keyed by each site's outermost function. "Mixed" keys keep listed non-lifecycle sites after their lifecycle sites move; their residual kinds are what the card's lead must print. A writer who finds a key misclassified records it under `## Deviations from plan` and leaves the other card's file alone; IMPL-8 reconciles the table.

| Key (`path:function`) | Class | Card owning the file | Disposition |
|---|---|---|---|
| `tools/context_packet.py:committed_artifact_path` | resolver | IMPL-1 | its candidate probes move into the owner's committed resolution; target: no census site |
| `tools/outcome_measurement_recovery.py:_physical` | resolver | IMPL-1 | its candidate probes move into the owner's committed resolution; target: no census site |
| `tools/round_close.py:_committed_blob` | lifecycle | IMPL-3 | every census site reads through `blob_at`, `history` or `read_artifact`; target: no census site |
| `tools/round_close.py:_guide_segments` | lifecycle | IMPL-3 | every census site reads through `blob_at`, `history` or `read_artifact`; target: no census site |
| `tools/round_close.py:_history` | lifecycle | IMPL-3 | every census site reads through `blob_at`, `history` or `read_artifact`; target: no census site |
| `tools/round_close.py:_refuse_replan_forks` | lifecycle | IMPL-3 | every census site reads through `blob_at`, `history` or `read_artifact`; target: no census site |
| `tools/round_close.py:_refuse_successor_guide` | lifecycle | IMPL-3 | every census site reads through `blob_at`, `history` or `read_artifact`; target: no census site |
| `tools/round_close.py:_refuse_verification_successor` | lifecycle | IMPL-3 | every census site reads through `blob_at`, `history` or `read_artifact`; target: no census site |
| `tools/round_close.py:_report_texts` | lifecycle | IMPL-3 | every census site reads through `blob_at`, `history` or `read_artifact`; target: no census site |
| `tools/round_close.py:correction_predecessor` | lifecycle | IMPL-3 | every census site reads through `blob_at`, `history` or `read_artifact`; target: no census site |
| `tools/round_close.py:render_progress` | lifecycle | IMPL-3 | every census site reads through `blob_at`, `history` or `read_artifact`; target: no census site |
| `tools/round_close.py:report_author` | lifecycle | IMPL-3 | every census site reads through `blob_at`, `history` or `read_artifact`; target: no census site |
| `tools/round_close.py:resume_machine` | lifecycle | IMPL-3 | every census site reads through `blob_at`, `history` or `read_artifact`; target: no census site |
| `tools/global_gate_resumption.py:_check_kept_verdicts` | not lifecycle | IMPL-3 | checks the declared gate's own path (a gate module or command file) at a revision; not a lifecycle artifact |
| `tools/observation_correction.py:_blob` | not lifecycle | IMPL-3 | reads the observation ledger and its evidence JSON under `docs/cycle-state/`; never a folded root |
| `tools/round_close.py:_appended_registers` | not lifecycle | IMPL-3 | reads the cycle-state registers under `docs/cycle-state/` at HEAD, in the index and on disk; `finding_guard` folds no such root |
| `tools/round_close.py:_continued_initial_attempt` | not lifecycle | IMPL-3 | reads the live cycle-state ledger's committed versions (cutoff, history, result and head); `docs/cycle-state/` is never folded |
| `tools/round_close.py:_head_texts` | not lifecycle | IMPL-3 | lists tracked names by pattern with `ls-tree` and reads those printed names in one `cat-file --batch`; no ref enters the listing |
| `tools/round_close.py:_suspended` | not lifecycle | IMPL-3 | snapshots the pending cycle-state records an integration restores; no lifecycle artifact |
| `tools/wave_driver.py:_declared_gate_commits` | lifecycle | IMPL-4 | every census site reads through `blob_at`, `history` or `read_artifact`; target: no census site |
| `tools/wave_driver.py:close` | lifecycle | IMPL-4 | every census site reads through `blob_at`, `history` or `read_artifact`; target: no census site |
| `tools/wave_driver.py:final_readings` | lifecycle | IMPL-4 | every census site reads through `blob_at`, `history` or `read_artifact`; target: no census site |
| `tools/wave_driver.py:launch_outcome` | lifecycle | IMPL-4 | every census site reads through `blob_at`, `history` or `read_artifact`; target: no census site |
| `tools/wave_driver.py:launch_verify` | lifecycle | IMPL-4 | every census site reads through `blob_at`, `history` or `read_artifact`; target: no census site |
| `tools/wave_driver.py:_initial_target_iv_feedback` | mixed | IMPL-4 | lifecycle sites go into typed sinks; residual kinds ['object']: its remaining site reads the execution-budget record, the live cycle-state ledger, at HEAD; never folded |
| `tools/wave_driver.py:close_round` | mixed | IMPL-4 | lifecycle sites go into typed sinks; residual kinds ['object']: its remaining site builds the `{run}:{agent}` key of a writer receipt, not a Git object name |
| `tools/wave_driver.py:_attempt_earlier_runs` | not lifecycle | IMPL-4 | reads a run directory's launch input JSON |
| `tools/wave_driver.py:_attempt_writers` | not lifecycle | IMPL-4 | builds the `{run}:{owner}` key of a writer receipt, not a Git object name |
| `tools/wave_driver.py:_operator_pair` | not lifecycle | IMPL-4 | reads the toolkit's own `references/runtime-execution.md` |
| `tools/wave_driver.py:_pair_rungs` | not lifecycle | IMPL-4 | reads the toolkit's own `references/runtime-execution.md` |
| `tools/wave_driver.py:_tree_bytes` | not lifecycle | IMPL-4 | lists a whole commit's tree to size it; no pathspec |
| `tools/wave_driver.py:_unspent_reservation` | not lifecycle | IMPL-4 | reads the live cycle-state record or ledger under `docs/cycle-state/`, a root `finding_guard` never folds |
| `tools/wave_driver.py:prepare` | not lifecycle | IMPL-4 | reads the toolkit's own `references/runtime-execution.md` |
| `tools/wave_driver.py:retain_workflow_records` | not lifecycle | IMPL-4 | reads a run directory's launch input JSON |
| `tools/round_evidence.py:_unadmitted_register_blob` | lifecycle | IMPL-5 | every census site reads through `blob_at`, `history` or `read_artifact`; target: no census site |
| `tools/round_evidence.py:_unadmitted_writer_act` | lifecycle | IMPL-5 | every census site reads through `blob_at`, `history` or `read_artifact`; target: no census site |
| `tools/round_evidence.py:committed_parked_cards` | lifecycle | IMPL-5 | every census site reads through `blob_at`, `history` or `read_artifact`; target: no census site |
| `tools/round_evidence.py:full_gate_reuse` | lifecycle | IMPL-5 | every census site reads through `blob_at`, `history` or `read_artifact`; target: no census site |
| `tools/round_evidence.py:gap_collection` | lifecycle | IMPL-5 | every census site reads through `blob_at`, `history` or `read_artifact`; target: no census site |
| `tools/round_evidence.py:oracle_attempt_errors` | lifecycle | IMPL-5 | every census site reads through `blob_at`, `history` or `read_artifact`; target: no census site |
| `tools/round_evidence.py:parked_decision_entries` | lifecycle | IMPL-5 | every census site reads through `blob_at`, `history` or `read_artifact`; target: no census site |
| `tools/round_evidence.py:repair_dispatch_context` | lifecycle | IMPL-5 | every census site reads through `blob_at`, `history` or `read_artifact`; target: no census site |
| `tools/round_evidence.py:repair_feasibility` | lifecycle | IMPL-5 | every census site reads through `blob_at`, `history` or `read_artifact`; target: no census site |
| `tools/round_evidence.py:repair_measurement_corrections` | lifecycle | IMPL-5 | every census site reads through `blob_at`, `history` or `read_artifact`; target: no census site |
| `tools/round_evidence.py:_all_plan_ownership` | not lifecycle | IMPL-5 | builds the `{wave}:{agent}` ownership key, not a Git object name |
| `tools/round_evidence.py:_capture_unadmitted` | not lifecycle | IMPL-5 | builds the `{decision}:{agent}` capture key, not a Git object name |
| `tools/round_evidence.py:tree` | not lifecycle | IMPL-5 | lists a whole commit's tree; no pathspec |
| `tools/round_evidence.py:unadmitted_writer_acts` | not lifecycle | IMPL-5 | lists both audit roots by directory pathspec; the register reads go through `_unadmitted_register_blob` |
| `tools/context_packet.py:_blob_at` | lifecycle | IMPL-6 | every census site reads through `blob_at`, `history` or `read_artifact`; target: no census site |
| `tools/inner_redispatch.py:cycle_ledgers` | lifecycle | IMPL-6 | every census site reads through `blob_at`, `history` or `read_artifact`; target: no census site |
| `tools/inner_redispatch.py:eff_replan_feedback` | lifecycle | IMPL-6 | every census site reads through `blob_at`, `history` or `read_artifact`; target: no census site |
| `tools/inner_redispatch.py:protected_hunt` | lifecycle | IMPL-6 | every census site reads through `blob_at`, `history` or `read_artifact`; target: no census site |
| `tools/outcome_measurement_recovery.py:_blob` | lifecycle | IMPL-6 | every census site reads through `blob_at`, `history` or `read_artifact`; target: no census site |
| `tools/outcome_measurement_recovery.py:_validate_report` | lifecycle | IMPL-6 | every census site reads through `blob_at`, `history` or `read_artifact`; target: no census site |
| `tools/inner_redispatch.py:admit` | mixed | IMPL-6 | lifecycle sites go into typed sinks; residual kinds ['disk', 'object', 'object']: its remaining sites lock, read and compare the execution-budget record, the live cycle-state ledger, at HEAD, in the index and on disk |
| `tools/inner_redispatch.py:amend` | mixed | IMPL-6 | lifecycle sites go into typed sinks; residual kinds ['disk', 'object', 'object', 'object']: its remaining sites lock, read and compare the execution-budget record, the live cycle-state ledger, at HEAD, in the index and on disk |
| `tools/reader_adjudications.py:historical_adjudication_subject` | mixed | IMPL-6 | lifecycle sites go into typed sinks; residual kinds ['disk', 'object', 'object']: its remaining sites read the adjudicated reader module (a test or probe file) at HEAD and on disk |
| `tools/reader_adjudications.py:validate_historical_attestation` | mixed | IMPL-6 | lifecycle sites go into typed sinks; residual kinds ['object']: its remaining site hashes the adjudicated reader module (a test or probe file) at the head |
| `tools/inner_redispatch.py:_commit_reservation` | not lifecycle | IMPL-6 | reads the live cycle-state record or ledger under `docs/cycle-state/`, a root `finding_guard` never folds |
| `tools/inner_redispatch.py:reserved_at` | not lifecycle | IMPL-6 | reads the live cycle-state record or ledger under `docs/cycle-state/`, a root `finding_guard` never folds |
| `tools/inner_redispatch.py:validate_hunt_brief` | not lifecycle | IMPL-6 | checks that a hunt brief's `path@commit` evidence ref names an object; any repository file, existence only |
| `tools/outcome_measurement_recovery.py:_repair` | not lifecycle | IMPL-6 | reads the selected infrastructure file of a recorded repair; not a lifecycle artifact |
| `tools/outcome_measurement_recovery.py:_source_subject_uncached` | not lifecycle | IMPL-6 | lists every name at a commit; no ref or pathspec enters Git |
| `tools/durable_projection.py:_committed_artifact` | lifecycle | IMPL-7 | every census site reads through `blob_at`, `history` or `read_artifact`; target: no census site |
| `tools/implementation_authorship.py:_authorship_subject` | lifecycle | IMPL-7 | every census site reads through `blob_at`, `history` or `read_artifact`; target: no census site |
| `tools/launch_preconditions.py:assert_verifier_readiness` | lifecycle | IMPL-7 | every census site reads through `blob_at`, `history` or `read_artifact`; target: no census site |
| `tools/protected_codex.py:__init__` | lifecycle | IMPL-7 | every census site reads through `blob_at`, `history` or `read_artifact`; target: no census site |
| `tools/protected_runtime_record.py:_dispatch_binding_errors` | lifecycle | IMPL-7 | every census site reads through `blob_at`, `history` or `read_artifact`; target: no census site |
| `tools/report_preflight.py:verifier_readiness_errors` | lifecycle | IMPL-7 | every census site reads through `blob_at`, `history` or `read_artifact`; target: no census site |
| `tools/terminal_recovery.py:_same_subject` | lifecycle | IMPL-7 | every census site reads through `blob_at`, `history` or `read_artifact`; target: no census site |
| `tools/implementation_authorship.py:_identity_contract` | not lifecycle | IMPL-7 | reads the toolkit's own `references/runtime-execution.md` at a toolkit commit |
| `tools/implementation_authorship.py:resolve_route` | not lifecycle | IMPL-7 | builds a `{model}:{effort}` pair, not a Git object name |
| `tools/codex_native.py:admit_workspace` | not lifecycle | none | reads the live cycle-state record or ledger under `docs/cycle-state/`, a root `finding_guard` never folds |
| `tools/context_budget_rerecord.py:_budget_at_commit` | not lifecycle | none | reads the context-budget fixture at a commit |
| `tools/context_budget_rerecord.py:_installed_skills_at_commit` | not lifecycle | none | lists a commit's names to count installed skills |
| `tools/context_budget_rerecord.py:apply` | not lifecycle | none | reads the context-budget fixture and its rendered outputs |
| `tools/context_budget_rerecord.py:apply_with_provenance` | not lifecycle | none | reads the context-budget fixture |
| `tools/context_budget_rerecord.py:check` | not lifecycle | none | reads the rendered context-budget module |
| `tools/context_budget_rerecord.py:measure_commit` | not lifecycle | none | lists a commit's names for the pinned measurement inputs |
| `tools/lifecycle_gate_dispatch.py:_declared_integration_gate` | not lifecycle | none | lists the integration-gate declaration file |
| `tools/pr_export.py:_blob` | not lifecycle | none | reads any exported file of a private copy |
| `tools/pr_export.py:_tree_entry` | not lifecycle | none | lists any exported file of a private copy |
| `tools/protected_workspace.py:_dependency_overlays` | not lifecycle | none | lists a probe workspace's declared dependency overlays |
| `tools/reader_dependencies.py:_reader_repairs_at` | not lifecycle | none | checks reader modules (test or probe files) at a commit |
| `tools/review_evidence.py:_blob` | not lifecycle | none | reads any file of a reviewed diff |
| `tools/review_evidence.py:_tree_entries` | not lifecycle | none | lists a reviewed commit's whole tree |
| `tools/terminal_owner.py:_gate_blob` | not lifecycle | none | reads gate evidence JSON, never a lifecycle artifact |
| `tools/tier_honouring.py:_launch_call` | not lifecycle | none | reads a declaration's launch-calls JSON |
| `tools/tier_honouring.py:_session_effort_override` | not lifecycle | none | reads a declaration's launch input JSON |
| `tools/worker_terminal_record.py:_commit_tree` | not lifecycle | none | lists a writer commit's whole tree |
| `tools/worker_terminal_record.py:_regular_blob` | not lifecycle | none | checks the mode of any path a writer receipt names |
| `tools/worker_terminal_record.py:validate_harness_constraint` | not lifecycle | none | reads a managed-probe harness carrier file |
| `tools/workflow_codex.py:resume_workflow` | not lifecycle | none | reads a Workflow spec's calls JSON |

## New Patterns This Guide Introduces

| Pattern | Created by | Location | Used by |
|---------|-----------|----------|---------|
| `LifecycleRef` and `PhysicalPath`, constructed only by their owner; `canonical_ref`, `physical_path` and `committed_physical_path` as the one conversion each way, with a typed refusal that tells absent from ambiguous | IMPL-1 | `tools/lifecycle_paths.py` | every card |
| The `finding_guard` loader moved into the leaf and re-exported by `report_preflight` | IMPL-1 | `tools/lifecycle_paths.py` | every `tools/` module that reads the guard |
| `blob_at`, `history` and `read_artifact`, each `path: PhysicalPath`, reproducing the existing sites' argv, flags and decoding | IMPL-2 | `tools/lifecycle_paths.py` | IMPL-3 to IMPL-7 |
| A mypy misuse test under the quality block's interpreter and configuration, with a temporary cache | IMPL-2 | `tests/test_lifecycle_paths.py` | IMPL-8's negative control |
| `lifecycle_sink_census` with a code-owned `NOT_LIFECYCLE` table keyed by `path:function` | IMPL-8 | `tests/test_lifecycle_path_census.py` | the release gate; `CLAUDE.md` |

**Note:** IMPL-1 and IMPL-2 create the types, conversions and sinks in wave 1, before IMPL-3 to IMPL-7 route through them in wave 2 and IMPL-8 classifies the remainder in wave 3.

## Cards

### IMPL-1: the owner `tools/lifecycle_paths.py` — `LifecycleRef`, `PhysicalPath`, the `finding_guard` loader and one conversion each way; the existing resolvers become thin callers, the 33 untyped folds route through the typed `canonical_ref`, the 14 annotations it surfaces are typed, and the step table claims the module

**Source:** `docs/audits/operator-findings-20261130-2340-lifecycle-path-types.md#OP-01`
**Severity/Priority:** medium
**Workstream:** A — owner and typed sinks
**Wave:** 1
**Reasoning tier:** high
**Decision needed:** How does `review-cycle/SKILL.md`'s table `## Which tool performs each step of a round` claim `tools/lifecycle_paths.py`? `tests.test_continuous_mode_contract.StepOwnershipTests.test_every_shipped_tool_is_claimed_by_a_step` asserts the claimed set equals every `tools/*.py` but `__init__.py`, so the module's own commit reddens it without a claim. The source counted no `SKILL.md` change (`E-14`), and the coordinator's brief says never to grow a `SKILL.md`. **A (recommended):** byte-neutrally. The claim plus a compensating rewording inside `review-cycle/SKILL.md` keep it at 47,764 B; the rewording strips no `<resolved-toolkit>/` prefix from a tracked executable (`tests.test_lifecycle_gate_dispatch.InstalledToolkitRecipeSweepTests` reddened on the stand-in's first try) and changes no text a reader pins. If no such wording keeps every reader below green, the card falls back to B inside this round and records it under `## Deviations from plan`. Cost: a writer-chosen rewording of unrelated `SKILL.md` prose; no recorded figure moves. **B:** grow the file by the claim alone. Measured on the stand-in, a semicolon and the module's path in a code span appended to the row `read open set and parked branches` is +28 B (47,764 → 47,792 B, under the 48,000 B target); `python3 tools/context_budget_rerecord.py check --root .` still prints `context budget: check OK; 0 files changed`, `python3 tools/skill_payload_budget.py` exits 0, and all 241 reader methods pass. Cost: it contradicts the brief's rule and spends 28 B of the file's 236 B headroom. **C:** exempt the module in the test. Refused: it weakens a test (the Goal's integrity guardrail).
**Test baseline:** `Ran 6242 tests in 502.6s across 148 modules (0 failed)`, `python3 tools/concurrent_test_run.py`, measured at `a01a0f652e64bf367fb0a4a7d6df9e411aa5d238` on this host by the 16.12.56 release gate. Later commits are gate inputs, so the round's own integrated whole-tree run, at its result commit, is its measurement. modules: `tests.test_source_field_census` 17.0 s (24 tests), `tests.test_continuous_mode_contract` 0.8 s (56 tests), `tests.test_lifecycle_gate_dispatch` 66.3 s (125 tests), `tests.test_guardian_register` 2.5 s (27 tests), `tests.test_install_contract` 5.4 s (16 tests), `tests.test_skill_payload_budget` 0.3 s (31 tests), `tests.test_skill_behaviour` 11.5 s (293 tests), `tests.test_round_close` 143.3 s (187 tests), `tests.test_round_close_effect_branch` 110.9 s (23 tests), `tests.test_round_close_outcome_resume` 78.9 s (53 tests), `tests.test_context_packet` 19.9 s (56 tests), `tests.test_outcome_measurement_recovery_refusals` 103.7 s (25 tests), `tests.test_recovery_read_memo` 0.5 s (5 tests), `tests.test_reader_adjudications` 0.5 s (7 tests), `tests.test_report_preflight` 46.6 s (72 tests), `tests.test_wave_driver_2` 230.4 s (116 tests). Read from `~/.local/state/plumbrule/gate-timings.jsonl` at `jobs` 18; the seconds figures are retained only to size the run.

#### Context

A folded identity (`docs/impl-guides/x.md`) and a layout-`new` physical path (`docs/plumbrule/impl-guides/x.md`) are both `str`, and `tools/` reaches the fold through `report_preflight._guard()`, which returns `ModuleType`, so every fold is `Any` (`E-04` to `E-06`). The conversion is spread over five resolvers and a digest spelling that disagree on the edges (`E-06`, `E-08`):
- `round_close.artifact_file` resolves in the worktree, refuses unless exactly one of the identity's two spellings exists, and contains the result in the root;
- `round_close._blob_at` returns the first of the two spellings readable at a commit, else `None`;
- `context_packet.committed_artifact_path` lets the exact path win, then tries the other root, and returns the path unchanged when neither blob exists;
- `outcome_measurement_recovery._physical` lists `{path, identity, other root}` with one `ls-tree`, refuses a non-regular blob and refuses unless exactly one is present;
- `reader_adjudications.reader_adjudication_errors`' loader lets the exact path win, else tries the other root;
- `round_close:3123` spells identities under the toolkit root only to accept a legacy open-set digest.

No existing module can own the types (`G-418-Q1`, `C-04`): `finding_guard` reaches `tools/` as `ModuleType`, `tools/round_close.py` imports `context_packet`, and `references/artifact_roots.py` does not exist. Routing the 33 untyped folds through a typed `canonical_ref` surfaces 14 lost annotations in two files, and the new module trips the step table and may trip `physical_open_census` (`## Planning base and evidence`). `tools/launch_preconditions.py` is copied alone into the guardian's install (`tools/guardian_register.py` `COPY_FILES`), which is why it imports `tools` only inside functions.

#### Reading at guide time

`docs/audits/operator-findings-20261130-2340-lifecycle-path-types.md#OP-01` — Read how: `python3 -c "import ast;from pathlib import Path;O='tools/lifecycle_paths.py';K=('LifecycleRef','PhysicalPath');C=lambda n:isinstance(n,ast.Attribute) and n.attr=='_canonical_artifact_path' or isinstance(n,ast.Call) and isinstance(n.func,ast.Attribute) and n.func.attr=='replace' and [getattr(a,'value',None) for a in n.args[:2]]==['docs/','docs/plumbrule/'] or isinstance(n,ast.Call) and isinstance(n.func,ast.Name) and (n.func.id in K or n.func.id=='NewType' and getattr(n.args[0] if n.args else None,'value',None) in K);S=sorted({(p.as_posix(),n.lineno) for p in Path('tools').glob('*.py') if p.as_posix()!=O for n in ast.walk(ast.parse(p.read_text(encoding='utf-8'))) if C(n)});q=Path(O);T=ast.parse(q.read_text(encoding='utf-8')) if q.exists() else None;V={t.id for n in ast.walk(T) if isinstance(n,ast.Assign) and isinstance(n.value,ast.Call) and getattr(n.value.func,'id',None)=='NewType' for t in n.targets if isinstance(t,ast.Name) and [getattr(a,'value',None) for a in n.value.args]==[t.id,None]} if T else set();R={f.name:ast.unparse(f.returns) for f in ast.walk(T) if isinstance(f,ast.FunctionDef) and f.returns is not None} if T else {};[print(f'{r}:{l}') for r,l in S];(V==set(K) and R.get('canonical_ref')=='LifecycleRef' and R.get('physical_path')=='PhysicalPath' and R.get('committed_physical_path')=='PhysicalPath') or print(O)"` — from the toolkit root. An exact structural reading: an AST walk of `tools/*.py` matching attribute names, call names and literal argument values, plus the owner's own `NewType` assignments and return annotations. Positive control: the stand-in owner `…/ptc/readings/standin_lifecycle_paths.py` copied to `tools/lifecycle_paths.py` in a disposable clone of `37cbd246` → the 39 conversion sites without the `tools/lifecycle_paths.py` line. Negative control: that stand-in with `canonical_ref` returning `str` → the `tools/lifecycle_paths.py` line again (E-16)

Value at emission: 40 instances: `tools/context_packet.py:255`, `tools/implementation_authorship.py:723`, `tools/launch_preconditions.py:2035`, `tools/launch_preconditions.py:2037`, `tools/outcome_measurement_recovery.py:123`, `tools/protected_codex.py:142`, `tools/reader_adjudications.py:40`, `tools/reader_adjudications.py:222`, `tools/reader_adjudications.py:276`, `tools/reader_adjudications.py:516`, `tools/reader_adjudications.py:544`, `tools/reader_adjudications.py:618`, `tools/reader_dependencies.py:61`, `tools/reader_dependencies.py:184`, `tools/reader_dependencies.py:245`, `tools/report_preflight.py:749`, `tools/report_preflight.py:772`, `tools/report_preflight.py:838`, `tools/report_preflight.py:1012`, `tools/report_preflight.py:1418`, `tools/report_preflight.py:1580`, `tools/report_preflight.py:1712`, `tools/report_preflight.py:1718`, `tools/report_preflight.py:1778`, `tools/report_preflight.py:2601`, `tools/report_preflight.py:2810`, `tools/round_close.py:1325`, `tools/round_close.py:1333`, `tools/round_close.py:2187`, `tools/round_close.py:3123`, `tools/round_close.py:4747`, `tools/round_evidence.py:2083`, `tools/round_evidence.py:2295`, `tools/wave_driver.py:6845`, `tools/wave_driver.py:6846`, `tools/wave_driver.py:6985`, `tools/wave_driver.py:7880`, `tools/wave_driver.py:7904`, `tools/wave_driver.py:7918`, `tools/lifecycle_paths.py` at `37cbd246`; target: 0

The two lines above are the source cell and its value, verbatim, behind the ref and a `Read how:` label, so `close-round --final` runs the cell's command. Re-run at the planning base `4f7e6ea1`, it prints the same 40 lines; on the stand-in `d1e3ea50` it prints the 6 ad hoc resolvers the stand-in leaves (`plan/runs/readings-stand.txt`). This lead reads what the cell does not, and the final close runs it too:

`tools/lifecycle_paths.py` — From the repository root run `python3 -c "import ast,sys,importlib,importlib.util as u;from pathlib import Path;sys.path.insert(0,'.');F=('tools/context_packet.py','tools/outcome_measurement_recovery.py');R=('tools/context_packet.py:committed_artifact_path','tools/outcome_measurement_recovery.py:_physical');O=lambda n:isinstance(n,ast.JoinedStr) and (len(n.values)==3 and isinstance(n.values[0],ast.FormattedValue) and getattr(n.values[1],'value',None)==':' and isinstance(n.values[2],ast.FormattedValue) or len(n.values)==2 and getattr(n.values[0],'value',None) in ('HEAD:',':') and isinstance(n.values[1],ast.FormattedValue));K=lambda n:O(n) or isinstance(n,ast.Constant) and n.value in ('--follow','ls-tree');W=lambda t:{id(x):f.name for f in reversed([f for f in ast.walk(t) if isinstance(f,(ast.FunctionDef,ast.AsyncFunctionDef))]) for x in ast.walk(f)};S={r+':'+w.get(id(n),'<module>') for r in F for t in [ast.parse(Path(r).read_text(encoding='utf-8'))] for w in [W(t)] for n in ast.walk(t) if K(n)};h=u.find_spec('tools.lifecycle_paths') is not None;g=importlib.import_module('tools.report_preflight')._guard is importlib.import_module('tools.lifecycle_paths')._guard if h else 'absent';print({'resolver_sites':sorted(k for k in R if k in S),'guard_reexport':g,'skill_bytes':len(Path('review-cycle/SKILL.md').read_bytes())})"`. It prints three keys:
- `resolver_sites`: which of `context_packet.committed_artifact_path` and `outcome_measurement_recovery._physical` still hold a census site (an object name, `--follow` or `ls-tree`);
- `guard_reexport`: whether `report_preflight._guard` is the owner's loader, the same object;
- `skill_bytes`: the byte length of `review-cycle/SKILL.md`.

At the planning base it prints `{'resolver_sites': ['tools/context_packet.py:committed_artifact_path', 'tools/outcome_measurement_recovery.py:_physical'], 'guard_reexport': 'absent', 'skill_bytes': 47764}`. On the stand-in `d1e3ea50`, which re-exports the loader, keeps both resolvers and claims the module with +28 B, it prints `{'resolver_sites': ['tools/context_packet.py:committed_artifact_path', 'tools/outcome_measurement_recovery.py:_physical'], 'guard_reexport': True, 'skill_bytes': 47792}`. Every key is an exact structural reading (AST membership, object identity, a byte length).

#### What to do

1. **Create the leaf `tools/lifecycle_paths.py`.** It imports no `tools` module.
   - `LifecycleRef = NewType("LifecycleRef", str)`, the folded identity, and `PhysicalPath = NewType("PhysicalPath", str)`, the repository-relative POSIX path that exists on disk or in Git.
   - The `finding_guard` loader, moved from `report_preflight._guard` with its `lru_cache` and its module name `_draft_finding_guard`, so one module object serves every caller.
   - `canonical_ref(value: str) -> LifecycleRef`.
   - `physical_path(root, value) -> PhysicalPath` in the worktree and `committed_physical_path(root, commit, value) -> PhysicalPath` at a commit. The exact spelling comes first, then the identity's spelling under either root. Refuse an absent file, and refuse an ambiguous one (both roots carry the identity), with a typed refusal that tells the two apart and carries the owner-constructed candidates. A thin caller then keeps its own answer on each state without constructing a type.
   - Only this module constructs either type, with no escape hatch (`G-418-Q3`): a name Git printed passes through a resolver, where the exact path wins.
2. **One loader, one fold.** `report_preflight._guard` becomes the owner's loader, re-exported. `round_close.canonical_ref` returns `LifecycleRef` through the owner.
3. **Thin callers, signatures unchanged** (`G-418-Q2`):
   - `artifact_file` returns `root / physical_path(...)` as an absolute `Path`, with its containment refusal and its error text "artifact path … resolves to N files".
   - `round_close._blob_at` resolves through the owner and keeps returning `None` when the artifact is absent.
   - `context_packet.committed_artifact_path` keeps returning the path unchanged when neither blob exists.
   - `outcome_measurement_recovery._physical` keeps its one-listing lookup, its regular-blob refusal and both error texts. Its listing moves into the owner's committed resolution, so `_physical` holds no census site.
   - `reader_adjudications`' loader resolves through the owner, exact path first.
   - `round_close:3123`'s spelling becomes an owner helper used only for the legacy digest, whose bytes do not change.
4. **Write the characterization tests first.** For each thin caller, pin its current answer on the four states — exact spelling only, other root only, both roots, neither — in both layouts. They pass at the planning base before any resolver changes, and they pass unchanged after.
5. **Route the 33 untyped `_canonical_artifact_path` references** in `implementation_authorship`, `launch_preconditions`, `protected_codex`, `reader_adjudications`, `reader_dependencies`, `report_preflight`, `round_close`, `round_evidence` and `wave_driver` through the owner's typed `canonical_ref`. A site that binds a local name keeps it (`canonical = canonical_ref`). In `tools/launch_preconditions.py` the import stays inside the function.
6. **Type the 14 surfaced annotations:** the 12 of `E-09` in `tools/round_close.py`, and `tools/round_evidence.py`'s two `[index]` at 2482 and 2488. An identity-keyed container becomes `dict[LifecycleRef, …]` or `frozenset[LifecycleRef]`, and a `str` key that is an identity reaches it through `canonical_ref`. Never `cast`, never `# type: ignore`.
7. **Claim the module** in `review-cycle/SKILL.md`'s step table as the decision answers.
8. **Keep `physical_open_census` green.** If it returns a site in `tools/lifecycle_paths.py` or a caller of the owner's resolvers, add `physical_path` and `committed_physical_path` to `tests/test_source_field_census.py`'s `PHYSICAL_RESOLVERS` with one reason each. Change nothing else in that module (`G-418-Q10`).
9. **`tests/test_lifecycle_paths.py`** (new): unit tests in both layouts. `canonical_ref` folds both spellings; each resolver returns the exact spelling and the other root's; each refuses absent and ambiguous with the typed refusal; and the characterization tests of step 4.

Reuse:
- the loader: `grep -n "def _guard" tools/report_preflight.py` → hit, line 136.
- the resolvers: `grep -n "def artifact_file\|def _blob_at\|def canonical_ref" tools/round_close.py` → hits, lines 1323, 1328, 4748; `grep -n "def committed_artifact_path" tools/context_packet.py` → line 242; `grep -n "def _physical" tools/outcome_measurement_recovery.py` → line 119.
- the planner's stand-in `plan/standin/lifecycle_paths.py` and probe `plan/probe_op01.py`, evidence a writer may read.

Run each module by class, never a module of several hundred seconds whole.

#### Scope
- Files: `tools/round_close.py`, `tools/context_packet.py`, `tools/outcome_measurement_recovery.py`, `tools/reader_adjudications.py`, `tools/implementation_authorship.py`, `tools/launch_preconditions.py`, `tools/protected_codex.py`, `tools/reader_dependencies.py`, `tools/report_preflight.py`, `tools/round_evidence.py`, `tools/wave_driver.py`, `tests/test_source_field_census.py`, `review-cycle/SKILL.md`
- New files: `tools/lifecycle_paths.py`, `tests/test_lifecycle_paths.py`
- Dependencies: none

#### Definition of Done
- [ ] `OP-01`'s reading prints nothing at the round's result commit, where the planning base prints its 40 lines.
- [ ] Lead L1 prints at the round's result commit `'resolver_sites': []` and `'guard_reexport': True`, with `'skill_bytes': 47764` under answer A or 47,764 plus the claim's bytes under B (47792 for the measured claim). The planning base prints the value under `#### Reading at guide time`.
- [ ] `python3 -m mypy` exits 0. Negative control: a throwaway module outside the repository, checked from the repository root with `python3 -m mypy --config-file pyproject.toml --cache-dir <temporary directory> <module>`, is refused at `canonical_ref(v) == physical_path(r, v)` with `Non-overlapping equality check (left operand type: "LifecycleRef", right operand type: "PhysicalPath")  [comparison-overlap]`, and at a `dict[LifecycleRef, int]` indexed by a `PhysicalPath` with `Invalid index type "PhysicalPath" for "dict[LifecycleRef, int]"; expected type "LifecycleRef"  [index]`. The implementation report records both lines.
- [ ] The characterization tests pass at the planning base and at the result commit with the same expected values, for every thin caller, on all four states, in both layouts.
- [ ] Pinned texts and counts hold: `tests.test_round_close_effect_branch` and `tests.test_round_close_outcome_resume` ("resolves to 0 files"), `tests.test_wave_driver_2` ("source has missing or ambiguous physical identity: …"), `tests.test_recovery_read_memo.RecoveryReadMemoTests` (Git call counts) and `tests.test_context_packet`'s `_git` patches pass with every assertion they carry at the planning base.
- [ ] `tools/launch_preconditions.py` imports no `tools` module at module level. `tests.test_guardian_register.GuardianRegisterTests` and `tests.test_install_contract.InstallContractTests` pass.
- [ ] The step claim holds: `tests.test_continuous_mode_contract.StepOwnershipTests` and `tests.test_lifecycle_gate_dispatch.InstalledToolkitRecipeSweepTests` pass. `python3 tools/context_budget_rerecord.py check --root .` prints `context budget: check OK; 0 files changed`, and `python3 tools/skill_payload_budget.py` exits 0.
- [ ] The readers measured to open `review-cycle/SKILL.md` pass at the round's result commit: `tests.test_artifact_roots`: `ArtifactRootWriterContractTests`; `tests.test_continuous_mode_contract`: `OperatorGateCompositionTests`, `ProgressStatusDisplayTests`, `SkillPointerTests`, `StepOwnershipTests`; `tests.test_falsifiable_card_contract`: `RoutingPolicyProbeContractTests`, `TemplateTableShapeTests`, `TestCommandOutputReadingTests`; `tests.test_finding_guard`: `FindingGuardTests`; `tests.test_full_measurements_contract`: `AcceptanceSweepOwnershipTests`, `ExplicitLaunchSelectorTests`, `RoundBoundAmendmentTests`; `tests.test_goal_loop_contract`: `GoalConditionLengthContractTests`, `IndependentMeasurementRoutingTests`, `MechanicalTerminalAttestationTests`; `tests.test_guide_me_contract`: `GuideMeContractTests`; `tests.test_lifecycle_gate_dispatch`: `InstalledToolkitRecipeSweepTests`; `tests.test_lightweight_contract`: `DocumentedReportTemplateTests`, `HandoffTemplateContractTests`, `LightweightContractTests`, `ObservableProhibitionContractTests`, `TriageVerdictDecayContractTests`; `tests.test_project_context_contract`: `LearnProjectFanoutContractTests`; `tests.test_prototype_delivery_handoff_contract`: `ActiveMergeProjectionContractTests`; `tests.test_report_content_contract_2`: `IterationLedgerContractTests`, `ReviewCycleTerminationContractTests`, `SubjectRecurrenceContractTests`; `tests.test_review_cycle_change_brief_contract`: `HandoverExclusionContractTests`, `ReviewCycleChangeBriefContractTests`, `ReviewCycleRoutingConsumptionTests`, `ReviewCycleSchedulingContractTests`, `SourceAuthoringJudgmentRoutingTests`; `tests.test_review_cycle_phase_contract`: `ContractShapeTests`; `tests.test_runtime_execution_contract`: `ExecutionPlanTierTests`, `JudgmentRoutingContractTests`, `ManagedProbeWorkspaceContractTests`, `RuntimeExecutionContractTests`; `tests.test_skill_behaviour`: `AgentBriefBoundaryTests`, `AgentRecoveryBriefTests`, `ContextCostTests`, `DetachedLaunchBoundaryTests`, `ExpectedEffectWiringTests`, `HandoffInstructionHomeTests`, `HandoverIntentPrecedenceTests`, `OperatorFindingsEffectsObligationTests`, `PhaseOrderingInstructionsTests`, `ReMeasurementBranchTests`, `ReMeasurementScopeGuardTests`, `ReadOnlyAgentClassTests`, `ReferenceClassificationPinTests`, `ReviewClusterCoverageTests`, `ReviewCycleSeverityMappingCitationTests`, `RoutingTests`, `RuntimeActionConsumerTests`, `RuntimeExecutionBriefTests`, `SeverityMappingAccuracyTests`, `SharedRuleWiringTests`, `StandaloneMandatedGateRuleTests`, `TerminalBlockOperatorRoutingTests`, `UntrustedContentWiringTests`, `WholeBlockReuseBehaviourTests`; `tests.test_skill_payload_budget`: `HeadroomRuleTests`, `SkillDiscoveryCompletenessTests`, `SkillPayloadBudgetTests`, `TargetExemptionTests`; `tests.test_tests_review_contract`: `TestsReviewFlakeLensTests`, `TestsReviewLaneLensTests`.
- [ ] The corpus sweeps whose live subject holds `review-cycle/SKILL.md` pass at the round's result commit: `tests.test_falsifiable_card_contract`: `TestCommandOutputReadingTests`; `tests.test_finding_guard`: `FindingGuardTests`; `tests.test_lightweight_contract`: `DocumentedReportTemplateTests`, `HandoffTemplateContractTests`, `LightweightContractTests`, `ObservableProhibitionContractTests`; `tests.test_review_cycle_change_brief_contract`: `ReviewCycleChangeBriefContractTests`; `tests.test_runtime_execution_contract`: `ExecutionPlanTierTests`, `ManagedProbeWorkspaceContractTests`, `RuntimeExecutionContractTests`.
- [ ] The readers measured to open the card's `tools/` files or list `tools/` pass at the round's result commit: `tests.test_source_field_census`: `PhysicalOpenCensusTests`, `SourceFieldCensusTests`; `tests.test_admission_parity_census`: `AdmissionParityCensusTests`; `tests.test_codex_native_flow`: `NativeFlowTests.test_native_pairs_read_the_contract_of_the_named_toolkit`; `tests.test_concurrent_test_run`: `TimingLogTests`; `tests.test_finding_guard`: `AttemptedCardSubsetHistoryTests`; `tests.test_finding_prefix_census`: `FindingPrefixCensusTests`; `tests.test_protected_runtime_record`: `ProtectedRuntimeRecordTests.test_every_producer_call_site_is_classified_new_or_replay`; `tests.test_gate_scope`: `DiscoveryTests`; `tests.test_lightweight_contract`: `LightweightContractTests.test_coverage_floor_inventory_check_is_not_vacuous`, `LightweightContractTests.test_coverage_floor_inventory_is_derived_not_published`; `tests.test_probe_runner`: `InProcessCommandLineTests.test_a_refusal_renders_its_reason_in_the_table_and_returns_one`, `NodeTestInventoryTests.test_the_python_inventory_is_byte_identical_to_the_pre_node_algorithm`; `tests.test_lifecycle_gate_dispatch`: `RetiredRouteFlagTests`.
- [ ] The readers of a new test module and of `tests/test_source_field_census.py` pass at the round's result commit: `tests.test_lightweight_contract`: `ProseAssertionSubjectTests`, `LifecycleFixtureRoleTests` (a corpus sweep); `tests.test_falsifiable_card_contract`: `LifecycleGlobSelectorSweepTests`; `tests.test_gate_reader_scope_contract`: `MisdeclaredCorpusSweepTests`; `tests.test_lifecycle_gate_dispatch`: `CycleStateHookTests`, `TargetedGateModuleSelectionTests`; `tests.test_concurrent_test_run`: `DiscoveryTests`, `TimingLogTests`; `tests.test_version_consistency`: `VersionConsistencyTests.test_every_documented_test_name_resolves_to_a_defined_test`.
- [ ] No runtime change: the 12 `CHAIN_MATRIX` cells and the end-to-end modules of triage choice 9 pass at the round's result commit, one module per process.
- [ ] `python3 -m ruff format --check` and `python3 -m ruff check` over every Python file in the card's Scope exit 0.
- [ ] Existing tests pass.
- [ ] New tests cover the change.
- [ ] Local gate block passes.

#### Edge cases
- With both roots carrying an identity, each thin caller returns exactly what it returned at the planning base; the characterization tests are that claim, and `artifact_file`'s refusal text names 2 files.
- A layout-`new` identity whose file exists only under `docs/plumbrule/` resolves to that spelling in the worktree and at a commit, and `committed_artifact_path` returns the path unchanged when neither blob exists.
- `outcome_measurement_recovery._physical` refuses a symlink or other non-regular blob with "source must be a regular Git blob", as before.
- A module-level `from tools …` import in `tools/launch_preconditions.py` breaks the guardian's copied launcher; `tests.test_guardian_register.GuardianRegisterTests.test_installed_launcher_runs_the_stub_from_its_own_tree` fails on it.
- Two loaders would load two `finding_guard` module objects and split its classes' identity; L1's `guard_reexport` is `True` only for one.
- `round_close:3123`'s legacy digest accepts exactly the digests it accepted at the planning base; a ledger written before the fold still replays.

#### Test scenarios
- **Unit:** `physical_path(root, "docs/audits/x.md")` in a layout-`new` tree holding only `docs/plumbrule/audits/x.md` returns `"docs/plumbrule/audits/x.md"`; with both spellings present it raises the ambiguous refusal; with neither, the absent one. Returning the first candidate instead fails the second assertion.
- **Unit:** each thin caller's characterization table, four states by two layouts, matches the planning base's answers; dropping `committed_artifact_path`'s unchanged-path fallback fails the "neither" row.
- **Integration:** `OP-01`'s reading prints nothing, and `python3 -m mypy` exits 0 with every fold typed.

#### Dependencies
- Blocked by: none
- Blocks: IMPL-2, IMPL-3, IMPL-4, IMPL-5, IMPL-6, IMPL-7, IMPL-8

### IMPL-2: the typed sinks `blob_at`, `history` and `read_artifact`, each `path: PhysicalPath`, reproducing the argv, flags and decoding the existing sites use, and the mypy misuse test

**Source:** `docs/audits/operator-findings-20261130-2340-lifecycle-path-types.md#OP-02`
**Severity/Priority:** medium
**Workstream:** A — owner and typed sinks
**Wave:** 1
**Reasoning tier:** high
**Test baseline:** `Ran 6242 tests in 502.6s across 148 modules (0 failed)`, `python3 tools/concurrent_test_run.py`, measured at `a01a0f652e64bf367fb0a4a7d6df9e411aa5d238` on this host by the 16.12.56 release gate. Later commits are gate inputs, so the round's own integrated whole-tree run, at its result commit, is its measurement. modules: `tests.test_round_close` 143.3 s (187 tests), `tests.test_source_field_census` 17.0 s (24 tests), `tests.test_lightweight_contract` 14.3 s (130 tests). Read from `~/.local/state/plumbrule/gate-timings.jsonl` at `jobs` 18; the seconds figures are retained only to size the run.

#### Context

Every Git object, history and content read in `tools/` takes a plain `str`, so a folded or written ref reaches `git show`, `git log --follow` or `read_text` unrefused (`E-17`: seven of the ten instances). Typing just `round_close._committed_blob` and `_history` turns up 23 callers handing them a `str` (`E-10`). The sinks are the new shared mechanism IMPL-3 to IMPL-7 route through in parallel, so their contract is fixed here, once (deviation 5): `round_close._committed_blob` runs `git -C <root> show <rev>:<path>` and memoizes through `worker_terminal_record.scoped_read`, `round_close._history` runs `-c core.quotePath=false log --follow -M100% --diff-merges=first-parent --format=%x00%H --name-only <head> -- <path>` and returns `(commit, path at that commit)` oldest first, and the direct reads use `read_text()`, `read_text(encoding="utf-8")`, `read_text(encoding="utf-8", errors="replace")` and `read_bytes()`.

#### Reading at guide time

`docs/audits/operator-findings-20261130-2340-lifecycle-path-types.md#OP-02` — Read how: `python3 -c "import subprocess,sys,tempfile,os,re;d=tempfile.mkdtemp();m=os.path.join(d,'lifecycle_misuse.py');L=['from pathlib import Path','from tools.lifecycle_paths import blob_at,canonical_ref,history,physical_path,read_artifact','r=Path(\".\");i=canonical_ref(\"docs/plumbrule/audits/x.md\");p=physical_path(r,i)','history(r,\"HEAD\",i)','blob_at(r,\"HEAD\",i)','read_artifact(r,i)','history(r,\"HEAD\",\"docs/audits/x.md\")','print(i==p)','history(r,\"HEAD\",p);blob_at(r,\"HEAD\",p);read_artifact(r,p);print(i==canonical_ref(p))'];open(m,'w').write(chr(10).join(L)+chr(10));o=subprocess.run([sys.executable,'-m','mypy','--config-file','pyproject.toml','--cache-dir',os.path.join(d,'c'),m],capture_output=True,text=True).stdout;E={int(n):c for n,c in re.findall(r'lifecycle_misuse\.py:(\d+): error: .*\[([a-z-]+)\]',o)};W={4:('history <- LifecycleRef','arg-type'),5:('blob_at <- LifecycleRef','arg-type'),6:('read_artifact <- LifecycleRef','arg-type'),7:('history <- str','arg-type'),8:('LifecycleRef == PhysicalPath','comparison-overlap')};[print('tools/lifecycle_paths.py: accepted '+w) for n,(w,c) in W.items() if E.get(n)!=c];9 in E and print('tools/lifecycle_paths.py: refused the correct use')"` — from the toolkit root. While `tools/lifecycle_paths.py` is absent, `ignore_missing_imports` makes every misuse `Any` and accepted. Proxy: a regular expression over mypy's stdout, `lifecycle_misuse.py:{line}: error: … [{code}]`, which keeps only error lines carrying a bracketed code and compares each misuse line's code with the expected one; negative control: a mypy `note:` line plus an error line with no bracketed code → `{}` (nothing matched), executed at emission (E-16). Positive control: the stand-in owner as `tools/lifecycle_paths.py` in the control clone → no output; with its `history(path: str)` → `tools/lifecycle_paths.py: accepted history <- LifecycleRef` and `tools/lifecycle_paths.py: accepted history <- str` (E-11, E-16)

Value at emission: 5 instances: `tools/lifecycle_paths.py: accepted history <- LifecycleRef`, `tools/lifecycle_paths.py: accepted blob_at <- LifecycleRef`, `tools/lifecycle_paths.py: accepted read_artifact <- LifecycleRef`, `tools/lifecycle_paths.py: accepted history <- str`, `tools/lifecycle_paths.py: accepted LifecycleRef == PhysicalPath` at `37cbd246`; target: 0

The two lines above are the source cell and its value, verbatim, behind the ref and a `Read how:` label, so `close-round --final` runs the cell's command. Re-run at the planning base `4f7e6ea1`, it prints the same 5 lines; on the stand-in `d1e3ea50` it prints nothing. This lead reads what the cell does not, and the final close runs it too:

`tools/lifecycle_paths.py` — From the repository root run `python3 -c "import sys,subprocess as s,importlib,importlib.util as u;from pathlib import Path;sys.path.insert(0,'.');r=Path('.');P='docs/audits/operator-findings-20261130-2340-lifecycle-path-types.md';h=s.run(['git','rev-parse','HEAD'],capture_output=True,text=True).stdout.strip();m=importlib.import_module('tools.lifecycle_paths') if u.find_spec('tools.lifecycle_paths') else None;c=importlib.import_module('tools.round_close');p=m.physical_path(r,P) if m else None;print({'history':[tuple(e) for e in m.history(r,h,p)]==[tuple(e) for e in c._history(r,h,P)] if m else 'absent','blob':m.blob_at(r,h,p)==s.run(['git','show',h+':'+P],capture_output=True).stdout if m else 'absent','read':m.read_artifact(r,p)==(r/P).read_text(encoding='utf-8') if m else 'absent'})"`. It prints three keys, each comparing a sink with the read it replaces on this repository's own source report at `HEAD`:
- `history`: whether `history` returns exactly `round_close._history`'s pairs;
- `blob`: whether `blob_at` returns exactly `git show`'s bytes;
- `read`: whether `read_artifact` returns exactly `read_text(encoding="utf-8")`'s text.

At the planning base it prints `{'history': 'absent', 'blob': 'absent', 'read': 'absent'}`. On the stand-in `d1e3ea50`, whose `history` returns commits only, it prints `{'history': False, 'blob': True, 'read': True}`: that is the lead's negative control. Every key is an exact equality of returned values.

#### What to do

1. **`blob_at(root, commit, path: PhysicalPath) -> bytes`** in `tools/lifecycle_paths.py`: the bytes `git -C <root> show <commit>:<path>` prints, with that argv. A missing object raises a typed error carrying the exit status and stderr, so each wrapper keeps its own message.
2. **`history(root, head, path: PhysicalPath) -> list[tuple[str, PhysicalPath]]`:** `round_close._history`'s argv and output exactly. The path Git printed for each commit is the owner's to construct.
3. **`read_artifact(root, path: PhysicalPath, …)`:** the content read keeps each migrating site's decoding — `Path.read_text`'s universal newlines with the site's `encoding` and `errors`, and a bytes form for `read_bytes` sites. Type the forms precisely (overloads or two functions), so mypy still refuses a non-`PhysicalPath` in each.
4. **Memoization stays the caller's.** The leaf imports no `tools` module; a wrapper that memoizes through `scoped_read` today keeps doing so around the sink call.
5. **The misuse test** in `tests/test_lifecycle_paths.py`: write the `OP-02` reading's misuse lines to a temporary module and check it with `[sys.executable, "-m", "mypy", "--config-file", <repository>/pyproject.toml, "--cache-dir", <temporary directory>, <module>]` from the repository root — the quality block's interpreter and configuration. Assert each misuse line's code (`arg-type` at the four sink lines, `comparison-overlap` at the comparison) and no error on the correct-use line. Reverting one sink's annotation to `str` reddens it. It writes no cache into the repository.
6. **Unit tests for the sinks** in both layouts: `blob_at` equals `git show`'s bytes, `history` equals `round_close._history`'s pairs across an exact move between roots, `read_artifact` equals `read_text` on a file with `\r\n` line ends, and the bytes form equals `read_bytes`.

Reuse:
- the history argv: `grep -n "def _history" tools/round_close.py` → hit, line 4755.
- the blob argv and memo: `grep -n "def _committed_blob" tools/round_close.py` → hit, line 1962.
- the misuse lines: `OP-02`'s `Read how` cell, and the stand-in test `plan/standin/test_lifecycle_paths.py`.

#### Scope
- Files: `tools/lifecycle_paths.py`, `tests/test_lifecycle_paths.py`
- New files: none
- Dependencies: none

#### Definition of Done
- [ ] `OP-02`'s reading prints nothing at the round's result commit, where the planning base prints its 5 lines.
- [ ] Lead L2 prints at the round's result commit `{'history': True, 'blob': True, 'read': True}`. The planning base prints the value under `#### Reading at guide time`, and the stand-in's `'history': False` is its negative control.
- [ ] `python3 -m mypy` exits 0. Negative control: the misuse test itself, whose recorded refusals are `E-11`'s exact lines — `Argument 3 to "history" has incompatible type "LifecycleRef"; expected "PhysicalPath"  [arg-type]`, `Argument 3 to "blob_at" has incompatible type "LifecycleRef"; expected "PhysicalPath"  [arg-type]`, `Argument 3 to "history" has incompatible type "str"; expected "PhysicalPath"  [arg-type]` and `Non-overlapping equality check (left operand type: "LifecycleRef", right operand type: "PhysicalPath")  [comparison-overlap]` — and `Argument 2 to "read_artifact" has incompatible type "LifecycleRef"; expected "PhysicalPath"  [arg-type]`. On a disposable clone with `blob_at`'s parameter reverted to `path: str`, the misuse test fails naming the `blob_at` line.
- [ ] Run alone in a clone that holds no `.mypy_cache/`, the misuse test leaves none behind.
- [ ] The sink unit tests pass in both layouts; the `\r\n` case reads as `read_text` reads it.
- [ ] The readers of a new test module pass at the round's result commit: `tests.test_lightweight_contract`: `ProseAssertionSubjectTests`, `LifecycleFixtureRoleTests` (a corpus sweep); `tests.test_falsifiable_card_contract`: `LifecycleGlobSelectorSweepTests`; `tests.test_gate_reader_scope_contract`: `MisdeclaredCorpusSweepTests`; `tests.test_lifecycle_gate_dispatch`: `CycleStateHookTests`, `TargetedGateModuleSelectionTests`; `tests.test_concurrent_test_run`: `DiscoveryTests`, `TimingLogTests`; `tests.test_version_consistency`: `VersionConsistencyTests.test_every_documented_test_name_resolves_to_a_defined_test`; and the `tools/` readers of IMPL-1's list.
- [ ] `python3 -m ruff format --check tools/lifecycle_paths.py tests/test_lifecycle_paths.py` and `python3 -m ruff check tools/lifecycle_paths.py tests/test_lifecycle_paths.py` exit 0.
- [ ] Existing tests pass.
- [ ] New tests cover the change.
- [ ] Local gate block passes.

#### Edge cases
- `history` across an exact move from `docs/audits/` to `docs/plumbrule/audits/` returns both spellings in commit order, as `_history` does; a move with an edit is not followed, as before.
- `blob_at` on a path absent at that commit raises the typed error, never returns empty bytes.
- `read_artifact`'s text form turns `\r\n` into `\n` exactly where `read_text` did, and the bytes form does not.
- A `str` or `LifecycleRef` handed to any of the three sinks is a mypy error; `PhysicalPath(…)` written outside the owner is not, and `OP-01`'s reading holds that line.

#### Test scenarios
- **Unit:** the misuse module yields `{4: 'arg-type', 5: 'arg-type', 6: 'arg-type', 7: 'arg-type', 8: 'comparison-overlap'}` and nothing at line 9; with `history(path: str)` the codes at 4 and 7 disappear and the test fails.
- **Unit:** `history` and `round_close._history` return the same pairs for a file moved once between roots.
- **Integration:** `OP-02`'s reading prints nothing.

#### Dependencies
- Blocked by: IMPL-1
- Blocks: IMPL-3, IMPL-4, IMPL-5, IMPL-6, IMPL-7, IMPL-8

### IMPL-3: `round_close`'s lifecycle reads route through the typed sinks — `_committed_blob` and `_history` take `PhysicalPath` and their 23 callers convert through the owner, eleven lifecycle keys leave the census, and `package_surfaces`' identity sets hold `LifecycleRef`

**Source:** `docs/audits/operator-findings-20261130-2340-lifecycle-path-types.md#OP-02`
**Severity/Priority:** medium
**Workstream:** B — `round_close` cluster
**Wave:** 2
**Reasoning tier:** standard
**Test baseline:** `Ran 6242 tests in 502.6s across 148 modules (0 failed)`, `python3 tools/concurrent_test_run.py`, measured at `a01a0f652e64bf367fb0a4a7d6df9e411aa5d238` on this host by the 16.12.56 release gate. Later commits are gate inputs, so the round's own integrated whole-tree run, at its result commit, is its measurement. modules: `tests.test_round_close` 143.3 s (187 tests), `tests.test_round_close_2` 213.3 s (131 tests), `tests.test_resume_closures` 82.1 s (43 tests), `tests.test_round_close_outcome_resume` 78.9 s (53 tests), `tests.test_round_close_effect_branch` 110.9 s (23 tests), `tests.test_global_gate_resumption` 39.8 s (18 tests), `tests.test_observation_correction` 21.5 s (21 tests), `tests.test_observation_targets` 12.2 s (13 tests), `tests.test_wave_driver_2` 230.4 s (116 tests), `tests.test_source_field_census` 17.0 s (24 tests). Read from `~/.local/state/plumbrule/gate-timings.jsonl` at `jobs` 18; the seconds figures are retained only to size the run.

#### Context

`round_close` holds the toolkit's two most-used lifecycle sinks, `_committed_blob` and `_history`, and nine further lifecycle keys that read guides, reports and sources from disk or Git. Typing the two sinks alone surfaced 23 callers handing them a `str`: 20 in `round_close.py`, 2 in `global_gate_resumption.py`, 1 in `observation_correction.py` (`E-10`). Those two files call nothing else this card changes, so the three files type-check together. Four instances landed here or nearby: v142's package facts, v150's `git log --follow` of a folded head, and the identity sets of `package_surfaces` (`E-17`).

#### Reading at guide time

`docs/audits/operator-findings-20261130-2340-lifecycle-path-types.md#OP-02` — Read how: `python3 -c "import subprocess,sys,tempfile,os,re;d=tempfile.mkdtemp();m=os.path.join(d,'lifecycle_misuse.py');L=['from pathlib import Path','from tools.lifecycle_paths import blob_at,canonical_ref,history,physical_path,read_artifact','r=Path(\".\");i=canonical_ref(\"docs/plumbrule/audits/x.md\");p=physical_path(r,i)','history(r,\"HEAD\",i)','blob_at(r,\"HEAD\",i)','read_artifact(r,i)','history(r,\"HEAD\",\"docs/audits/x.md\")','print(i==p)','history(r,\"HEAD\",p);blob_at(r,\"HEAD\",p);read_artifact(r,p);print(i==canonical_ref(p))'];open(m,'w').write(chr(10).join(L)+chr(10));o=subprocess.run([sys.executable,'-m','mypy','--config-file','pyproject.toml','--cache-dir',os.path.join(d,'c'),m],capture_output=True,text=True).stdout;E={int(n):c for n,c in re.findall(r'lifecycle_misuse\.py:(\d+): error: .*\[([a-z-]+)\]',o)};W={4:('history <- LifecycleRef','arg-type'),5:('blob_at <- LifecycleRef','arg-type'),6:('read_artifact <- LifecycleRef','arg-type'),7:('history <- str','arg-type'),8:('LifecycleRef == PhysicalPath','comparison-overlap')};[print('tools/lifecycle_paths.py: accepted '+w) for n,(w,c) in W.items() if E.get(n)!=c];9 in E and print('tools/lifecycle_paths.py: refused the correct use')"` — from the toolkit root. While `tools/lifecycle_paths.py` is absent, `ignore_missing_imports` makes every misuse `Any` and accepted. Proxy: a regular expression over mypy's stdout, `lifecycle_misuse.py:{line}: error: … [{code}]`, which keeps only error lines carrying a bracketed code and compares each misuse line's code with the expected one; negative control: a mypy `note:` line plus an error line with no bracketed code → `{}` (nothing matched), executed at emission (E-16). Positive control: the stand-in owner as `tools/lifecycle_paths.py` in the control clone → no output; with its `history(path: str)` → `tools/lifecycle_paths.py: accepted history <- LifecycleRef` and `tools/lifecycle_paths.py: accepted history <- str` (E-11, E-16)

Value at emission: 5 instances: `tools/lifecycle_paths.py: accepted history <- LifecycleRef`, `tools/lifecycle_paths.py: accepted blob_at <- LifecycleRef`, `tools/lifecycle_paths.py: accepted read_artifact <- LifecycleRef`, `tools/lifecycle_paths.py: accepted history <- str`, `tools/lifecycle_paths.py: accepted LifecycleRef == PhysicalPath` at `37cbd246`; target: 0

The two lines above are the source cell and its value, verbatim; IMPL-2 moves it to its target in wave 1, and this card keeps it there. This lead reads what this card moves, and the final close runs it too:

`tools/round_close.py` — From the repository root run `python3 -c "import ast;from pathlib import Path;F=('tools/global_gate_resumption.py', 'tools/observation_correction.py', 'tools/round_close.py');E=lambda ks:tuple('tools/'+k.split(':')[0]+'.py:'+k.split(':',1)[1] for k in ks);L=E(('round_close:_committed_blob','round_close:_guide_segments','round_close:_history','round_close:_refuse_replan_forks','round_close:_refuse_successor_guide','round_close:_refuse_verification_successor','round_close:_report_texts','round_close:correction_predecessor','round_close:render_progress','round_close:report_author','round_close:resume_machine'));M=E(());N=E(('global_gate_resumption:_check_kept_verdicts','observation_correction:_blob','round_close:_appended_registers','round_close:_continued_initial_attempt','round_close:_head_texts','round_close:_suspended'));O=lambda n:isinstance(n,ast.JoinedStr) and (len(n.values)==3 and isinstance(n.values[0],ast.FormattedValue) and getattr(n.values[1],'value',None)==':' and isinstance(n.values[2],ast.FormattedValue) or len(n.values)==2 and getattr(n.values[0],'value',None) in ('HEAD:',':') and isinstance(n.values[1],ast.FormattedValue));J=lambda t:isinstance(t,ast.BinOp) and isinstance(t.op,ast.Div) and not isinstance(t.right,ast.Constant);K=lambda n:'object' if O(n) else 'argv' if isinstance(n,ast.Constant) and n.value in ('--follow','ls-tree') else 'disk' if isinstance(n,ast.Call) and (isinstance(n.func,ast.Attribute) and n.func.attr in ('read_text','read_bytes','open') and J(n.func.value) or isinstance(n.func,ast.Name) and n.func.id=='open' and len(n.args)>0 and J(n.args[0])) else None;W=lambda t:{id(x):f.name for f in reversed([f for f in ast.walk(t) if isinstance(f,(ast.FunctionDef,ast.AsyncFunctionDef))]) for x in ast.walk(f)};S={};[S.setdefault(r+':'+w.get(id(n),'<module>'),[]).append(K(n)) for r in F for t in [ast.parse(Path(r).read_text(encoding='utf-8'))] for w in [W(t)] for n in ast.walk(t) if K(n)];print({'left':sorted(x for x in L if x in S),'mixed':{x:sorted(S.get(x,[])) for x in M},'unlisted':sorted(x for x in S if x not in L+M+N)})"`. It prints three keys over the card's three files, with the census shapes of IMPL-8 (deviation 1):
- `left`: the card's lifecycle keys that still hold a census site;
- `mixed`: each mixed key's remaining site kinds (this card has none);
- `unlisted`: any census key in the card's files that the classification table does not list.

At the planning base it prints `{'left': ['tools/round_close.py:_committed_blob', 'tools/round_close.py:_guide_segments', 'tools/round_close.py:_history', 'tools/round_close.py:_refuse_replan_forks', 'tools/round_close.py:_refuse_successor_guide', 'tools/round_close.py:_refuse_verification_successor', 'tools/round_close.py:_report_texts', 'tools/round_close.py:correction_predecessor', 'tools/round_close.py:render_progress', 'tools/round_close.py:report_author', 'tools/round_close.py:resume_machine'], 'mixed': {}, 'unlisted': []}`. Every key is an exact structural reading (AST shapes keyed by outermost function, and membership).

#### What to do

1. **The two sinks:** `_committed_blob(root, head, path: PhysicalPath, *, label)` reads through `blob_at`, and `_history(root, head, path: PhysicalPath)` through `history`. Each keeps its label, its safe-path refusal, its `RoundCloseError` texts and its `scoped_read` memo.
2. **Their 23 callers** in `round_close.py`, `global_gate_resumption.py` and `observation_correction.py` obtain a `PhysicalPath` through the owner — the worktree or the committed resolver, whichever matches where the path came from. The exact path wins, so a physical path passes unchanged. A cycle-state ledger or evidence path passes through a resolver the same way: it is never folded.
3. **The lifecycle keys** `_guide_segments`, `_refuse_replan_forks`, `_refuse_successor_guide`, `_refuse_verification_successor`, `_report_texts`, `render_progress`, `resume_machine`, `correction_predecessor` and `report_author` read through the typed sinks, with each site's own decoding (IMPL-2's forms).
4. **`package_surfaces`' identity sets** — the target cards, guide cards, target findings, card sources and source paths — hold `LifecycleRef`.
5. **Keep every signature another card's file calls:** `_adding_commit`, `_committed_text`, `artifact_file`, `canonical_ref`, `git`, `resume_machine`, `source_field`, `_visible_fields` and every other function a file outside this card calls. Where `_adding_commit` hands its `str` on toward `_history`, the conversion happens at that boundary through the owner, and `_first_write`'s texts ("resume: … has no committed history") stay.
6. **Leave the classified keys alone:** `_appended_registers`, `_continued_initial_attempt`, `_head_texts`, `_suspended`, `global_gate_resumption._check_kept_verdicts` and `observation_correction._blob` keep their sites. Their calls of `_committed_blob` and `_history` convert like any caller's.
7. **No escape:** no object name built by concatenation or `format`, no `cast` and no `# type: ignore` replaces a migrated site.

Reuse: `grep -n "_committed_blob(\|_history(" tools/round_close.py tools/global_gate_resumption.py tools/observation_correction.py` lists the call sites; `E-10`'s 23 lines are in `…/ptc/readings/mypy-physical-sinks.out`.

Run each module by class, never a module of several hundred seconds whole. A check your sandbox refuses is a pending check through `tools/writer_checks.py`, never a card failure.

#### Scope
- Files: `tools/round_close.py`, `tools/global_gate_resumption.py`, `tools/observation_correction.py`
- New files: none
- Dependencies: none

#### Definition of Done
- [ ] Lead L3 prints at the round's result commit `{'left': [], 'mixed': {}, 'unlisted': []}`, where the planning base prints the value under `#### Reading at guide time`.
- [ ] `OP-02`'s reading still prints nothing at the round's result commit.
- [ ] `python3 -m mypy` exits 0. Negative control, recorded in the implementation report: on a disposable clone of the result commit, one migrated `_committed_blob` call handed its site's `canonical_ref(…)` is refused with `Argument 3 to "_committed_blob" has incompatible type "LifecycleRef"; expected "PhysicalPath"  [arg-type]`, and a throwaway module calling `round_close._history(Path("."), "HEAD", "docs/audits/x.md")` is refused with `Argument 3 to "_history" has incompatible type "str"; expected "PhysicalPath"  [arg-type]`.
- [ ] No function a file outside this card calls changed its signature: `git diff <wave-2 base> -- tools/round_close.py` changes no `def` line of such a function.
- [ ] The texts the suite pins hold: `tests.test_wave_driver_2` ("has no committed history"), `tests.test_round_close_effect_branch` and `tests.test_round_close_outcome_resume` ("resolves to 0 files").
- [ ] `tests.test_round_close`, `tests.test_round_close_2`, `tests.test_resume_closures`, `tests.test_round_close_outcome_resume`, `tests.test_round_close_effect_branch`, `tests.test_global_gate_resumption`, `tests.test_observation_correction` and `tests.test_observation_targets` pass at the round's result commit, each by class.
- [ ] The `tools/` readers of IMPL-1's list pass at the round's result commit, `tests.test_source_field_census` among them.
- [ ] No runtime change: the 12 `CHAIN_MATRIX` cells and the end-to-end modules of triage choice 9 pass at the round's result commit, one module per process.
- [ ] `python3 -m ruff format --check` and `python3 -m ruff check` over the card's three files exit 0.
- [ ] Existing tests pass.
- [ ] No new runtime test is owed: the change is typing and routing only; the lead, mypy and the negative control cover it.
- [ ] Local gate block passes.

#### Edge cases
- A resume over a layout-`new` chain reads every report through its physical spelling; a folded head handed to `_history` is now a mypy error, which is v150's shape.
- `_history` across an exact root migration returns both spellings, as before.
- A cycle-state ledger path converts through the committed resolver unchanged, because no root folds it.
- `scoped_read` still answers a repeated full-SHA read from its memo.
- Not testable inside the cycle, and why: whether a later consumer-reported defect of this class lands is later evidence (the source's note under `## Expected effects`).

#### Test scenarios
- **Integration:** `resume` on a layout-`new` fixture chain prints the same JSON as at the planning base.
- **Integration:** the negative control's mutated call is refused by mypy, and the unmutated tree exits 0.

#### Dependencies
- Blocked by: IMPL-1, IMPL-2
- Blocks: IMPL-8

### IMPL-4: `wave_driver`'s lifecycle reads route through the typed sinks — `launch_verify`, `launch_outcome`, `close`, `final_readings`, `_declared_gate_commits`, the guide reads of `close_round` and the feedback read of `_initial_target_iv_feedback`; `launch_verify`'s identity comparisons hold `LifecycleRef`

**Source:** `docs/audits/operator-findings-20261130-2340-lifecycle-path-types.md#OP-02`
**Severity/Priority:** medium
**Workstream:** C — `wave_driver`
**Wave:** 2
**Reasoning tier:** standard
**Test baseline:** `Ran 6242 tests in 502.6s across 148 modules (0 failed)`, `python3 tools/concurrent_test_run.py`, measured at `a01a0f652e64bf367fb0a4a7d6df9e411aa5d238` on this host by the 16.12.56 release gate. Later commits are gate inputs, so the round's own integrated whole-tree run, at its result commit, is its measurement. modules: `tests.test_wave_driver` 146.3 s (181 tests), `tests.test_wave_driver_2` 230.4 s (116 tests), `tests.test_wave_driver_routes` 22.1 s (19 tests), `tests.test_launch_outcome_routes` 27.8 s (18 tests), `tests.test_source_field_census` 17.0 s (24 tests). Read from `~/.local/state/plumbrule/gate-timings.jsonl` at `jobs` 18; the seconds figures are retained only to size the run.

#### Context

`launch_verify` and `launch_outcome` fold the physical guide and report into the protected source tuple and read them at the head (v99 CR-01, v100 CR-01, `E-17`). `_initial_target_iv_feedback` reads the verification feedback at `HEAD` through `f"HEAD:{feedback}"`, the site 2403c9e9 repaired for v144, which the source's shape (a) does not match (deviation 1). `close_round` reads the guide three times from disk; its fourth site builds a writer receipt's `{run}:{agent}` key. Nothing outside `wave_driver.py` calls a function this card changes.

#### Reading at guide time

`docs/audits/operator-findings-20261130-2340-lifecycle-path-types.md#OP-02` — Read how: `python3 -c "import subprocess,sys,tempfile,os,re;d=tempfile.mkdtemp();m=os.path.join(d,'lifecycle_misuse.py');L=['from pathlib import Path','from tools.lifecycle_paths import blob_at,canonical_ref,history,physical_path,read_artifact','r=Path(\".\");i=canonical_ref(\"docs/plumbrule/audits/x.md\");p=physical_path(r,i)','history(r,\"HEAD\",i)','blob_at(r,\"HEAD\",i)','read_artifact(r,i)','history(r,\"HEAD\",\"docs/audits/x.md\")','print(i==p)','history(r,\"HEAD\",p);blob_at(r,\"HEAD\",p);read_artifact(r,p);print(i==canonical_ref(p))'];open(m,'w').write(chr(10).join(L)+chr(10));o=subprocess.run([sys.executable,'-m','mypy','--config-file','pyproject.toml','--cache-dir',os.path.join(d,'c'),m],capture_output=True,text=True).stdout;E={int(n):c for n,c in re.findall(r'lifecycle_misuse\.py:(\d+): error: .*\[([a-z-]+)\]',o)};W={4:('history <- LifecycleRef','arg-type'),5:('blob_at <- LifecycleRef','arg-type'),6:('read_artifact <- LifecycleRef','arg-type'),7:('history <- str','arg-type'),8:('LifecycleRef == PhysicalPath','comparison-overlap')};[print('tools/lifecycle_paths.py: accepted '+w) for n,(w,c) in W.items() if E.get(n)!=c];9 in E and print('tools/lifecycle_paths.py: refused the correct use')"` — from the toolkit root. While `tools/lifecycle_paths.py` is absent, `ignore_missing_imports` makes every misuse `Any` and accepted. Proxy: a regular expression over mypy's stdout, `lifecycle_misuse.py:{line}: error: … [{code}]`, which keeps only error lines carrying a bracketed code and compares each misuse line's code with the expected one; negative control: a mypy `note:` line plus an error line with no bracketed code → `{}` (nothing matched), executed at emission (E-16). Positive control: the stand-in owner as `tools/lifecycle_paths.py` in the control clone → no output; with its `history(path: str)` → `tools/lifecycle_paths.py: accepted history <- LifecycleRef` and `tools/lifecycle_paths.py: accepted history <- str` (E-11, E-16)

Value at emission: 5 instances: `tools/lifecycle_paths.py: accepted history <- LifecycleRef`, `tools/lifecycle_paths.py: accepted blob_at <- LifecycleRef`, `tools/lifecycle_paths.py: accepted read_artifact <- LifecycleRef`, `tools/lifecycle_paths.py: accepted history <- str`, `tools/lifecycle_paths.py: accepted LifecycleRef == PhysicalPath` at `37cbd246`; target: 0

The two lines above are the source cell and its value, verbatim; IMPL-2 moves it to its target in wave 1, and this card keeps it there. This lead reads what this card moves, and the final close runs it too:

`tools/wave_driver.py` — From the repository root run `python3 -c "import ast;from pathlib import Path;F=('tools/wave_driver.py',);E=lambda ks:tuple('tools/'+k.split(':')[0]+'.py:'+k.split(':',1)[1] for k in ks);L=E(('wave_driver:_declared_gate_commits','wave_driver:close','wave_driver:final_readings','wave_driver:launch_outcome','wave_driver:launch_verify'));M=E(('wave_driver:_initial_target_iv_feedback','wave_driver:close_round'));N=E(('wave_driver:_attempt_earlier_runs','wave_driver:_attempt_writers','wave_driver:_operator_pair','wave_driver:_pair_rungs','wave_driver:_tree_bytes','wave_driver:_unspent_reservation','wave_driver:prepare','wave_driver:retain_workflow_records'));O=lambda n:isinstance(n,ast.JoinedStr) and (len(n.values)==3 and isinstance(n.values[0],ast.FormattedValue) and getattr(n.values[1],'value',None)==':' and isinstance(n.values[2],ast.FormattedValue) or len(n.values)==2 and getattr(n.values[0],'value',None) in ('HEAD:',':') and isinstance(n.values[1],ast.FormattedValue));J=lambda t:isinstance(t,ast.BinOp) and isinstance(t.op,ast.Div) and not isinstance(t.right,ast.Constant);K=lambda n:'object' if O(n) else 'argv' if isinstance(n,ast.Constant) and n.value in ('--follow','ls-tree') else 'disk' if isinstance(n,ast.Call) and (isinstance(n.func,ast.Attribute) and n.func.attr in ('read_text','read_bytes','open') and J(n.func.value) or isinstance(n.func,ast.Name) and n.func.id=='open' and len(n.args)>0 and J(n.args[0])) else None;W=lambda t:{id(x):f.name for f in reversed([f for f in ast.walk(t) if isinstance(f,(ast.FunctionDef,ast.AsyncFunctionDef))]) for x in ast.walk(f)};S={};[S.setdefault(r+':'+w.get(id(n),'<module>'),[]).append(K(n)) for r in F for t in [ast.parse(Path(r).read_text(encoding='utf-8'))] for w in [W(t)] for n in ast.walk(t) if K(n)];print({'left':sorted(x for x in L if x in S),'mixed':{x:sorted(S.get(x,[])) for x in M},'unlisted':sorted(x for x in S if x not in L+M+N)})"`. It prints `left`, `mixed` and `unlisted` over `tools/wave_driver.py`, as IMPL-3's lead does over its files.

At the planning base it prints `{'left': ['tools/wave_driver.py:_declared_gate_commits', 'tools/wave_driver.py:close', 'tools/wave_driver.py:final_readings', 'tools/wave_driver.py:launch_outcome', 'tools/wave_driver.py:launch_verify'], 'mixed': {'tools/wave_driver.py:_initial_target_iv_feedback': ['object', 'object'], 'tools/wave_driver.py:close_round': ['disk', 'disk', 'disk', 'object']}, 'unlisted': []}`. Every key is an exact structural reading.

#### What to do

1. **The lifecycle keys** `launch_verify`, `launch_outcome`, `close`, `final_readings` and `_declared_gate_commits` read through `blob_at` and `read_artifact`. Each site obtains its `PhysicalPath` through the owner's committed or worktree resolver; `final_readings` resolves in its clean clone.
2. **The mixed keys:** `close_round`'s three guide reads and `_initial_target_iv_feedback`'s feedback read move into the sinks. `close_round`'s `{run}:{agent}` key and `_initial_target_iv_feedback`'s read of the execution-budget record (the live cycle-state ledger) stay.
3. **`launch_verify`'s identity comparisons** — the canonical guide and report against the bound tuple — hold `LifecycleRef` on both sides.
4. **Keep every signature another file calls.** No function this card changes is called outside `wave_driver.py` at the planning base; keep it so.
5. **Leave the classified keys alone:** `_attempt_earlier_runs`, `_attempt_writers`, `_operator_pair`, `_pair_rungs`, `prepare`, `retain_workflow_records`, `_tree_bytes` and `_unspent_reservation`.
6. **No escape:** no concatenated object name, no `cast`, no `# type: ignore`.

Run each module by class, never a module of several hundred seconds whole. A check your sandbox refuses is a pending check through `tools/writer_checks.py`, never a card failure.

#### Scope
- Files: `tools/wave_driver.py`
- New files: none
- Dependencies: none

#### Definition of Done
- [ ] Lead L4 prints at the round's result commit `{'left': [], 'mixed': {'tools/wave_driver.py:_initial_target_iv_feedback': ['object'], 'tools/wave_driver.py:close_round': ['object']}, 'unlisted': []}`, where the planning base prints the value under `#### Reading at guide time`.
- [ ] `OP-02`'s reading still prints nothing at the round's result commit.
- [ ] `python3 -m mypy` exits 0. Negative control, recorded in the implementation report: on a disposable clone of the result commit, one migrated `launch_verify` read handed its `canonical_ref(…)` is refused with `Argument 3 to "blob_at" has incompatible type "LifecycleRef"; expected "PhysicalPath"  [arg-type]`, and comparing that site's `LifecycleRef` with the read's `PhysicalPath` is refused with `Non-overlapping equality check (left operand type: "LifecycleRef", right operand type: "PhysicalPath")  [comparison-overlap]`.
- [ ] `tests.test_wave_driver`, `tests.test_wave_driver_2`, `tests.test_wave_driver_routes` and `tests.test_launch_outcome_routes` pass at the round's result commit, each by class.
- [ ] The `tools/` readers of IMPL-1's list pass at the round's result commit.
- [ ] No runtime change: the 12 `CHAIN_MATRIX` cells and the end-to-end modules of triage choice 9 pass at the round's result commit, one module per process.
- [ ] `python3 -m ruff format --check tools/wave_driver.py` and `python3 -m ruff check tools/wave_driver.py` exit 0.
- [ ] Existing tests pass.
- [ ] No new runtime test is owed: the change is typing and routing only; the lead, mypy and the negative control cover it.
- [ ] Local gate block passes.

#### Edge cases
- `launch_verify` on a layout-`new` guide binds the physical report and guide bytes it bound at the planning base; the protected source tuple keeps canonical identities.
- `_initial_target_iv_feedback` resolves a feedback head spelled in either root, as 2403c9e9 made it do, and still returns `None` for a feedback it refused before.
- `final_readings` reads the guide in the clean clone, never in the primary checkout.

#### Test scenarios
- **Integration:** `launch_verify` and `launch_outcome` on the layout-`new` consumer-chain cells produce the same launch inputs as at the planning base.
- **Integration:** the negative control's mutated read is refused by mypy, and the unmutated tree exits 0.

#### Dependencies
- Blocked by: IMPL-1, IMPL-2
- Blocks: IMPL-8

### IMPL-5: `round_evidence`'s lifecycle reads route through the typed sinks — the repair, parked-decision, gap, full-gate and unadmitted-writer readers

**Source:** `docs/audits/operator-findings-20261130-2340-lifecycle-path-types.md#OP-02`
**Severity/Priority:** medium
**Workstream:** D — `round_evidence`
**Wave:** 2
**Reasoning tier:** standard
**Test baseline:** `Ran 6242 tests in 502.6s across 148 modules (0 failed)`, `python3 tools/concurrent_test_run.py`, measured at `a01a0f652e64bf367fb0a4a7d6df9e411aa5d238` on this host by the 16.12.56 release gate. Later commits are gate inputs, so the round's own integrated whole-tree run, at its result commit, is its measurement. modules: `tests.test_round_evidence` 157.3 s (234 tests), `tests.test_measurement_corrections` 10.6 s (22 tests), `tests.test_historical_reader_corrections` 8.3 s (9 tests), `tests.test_launch_outcome_routes` 27.8 s (18 tests), `tests.test_source_field_census` 17.0 s (24 tests). Read from `~/.local/state/plumbrule/gate-timings.jsonl` at `jobs` 18; the seconds figures are retained only to size the run.

#### Context

Ten `round_evidence` functions read a guide, a measurement-correction artifact, a decision register or an implementation report by a `str` path: `repair_measurement_corrections` (2403c9e9 widened its one-way fallback), `parked_decision_entries`, `committed_parked_cards`, `gap_collection`, `full_gate_reuse`, `oracle_attempt_errors`, `repair_dispatch_context`, `repair_feasibility`, `_unadmitted_register_blob` and `_unadmitted_writer_act`. Four of them are called from other cards' files, so their signatures stay.

#### Reading at guide time

`docs/audits/operator-findings-20261130-2340-lifecycle-path-types.md#OP-02` — Read how: `python3 -c "import subprocess,sys,tempfile,os,re;d=tempfile.mkdtemp();m=os.path.join(d,'lifecycle_misuse.py');L=['from pathlib import Path','from tools.lifecycle_paths import blob_at,canonical_ref,history,physical_path,read_artifact','r=Path(\".\");i=canonical_ref(\"docs/plumbrule/audits/x.md\");p=physical_path(r,i)','history(r,\"HEAD\",i)','blob_at(r,\"HEAD\",i)','read_artifact(r,i)','history(r,\"HEAD\",\"docs/audits/x.md\")','print(i==p)','history(r,\"HEAD\",p);blob_at(r,\"HEAD\",p);read_artifact(r,p);print(i==canonical_ref(p))'];open(m,'w').write(chr(10).join(L)+chr(10));o=subprocess.run([sys.executable,'-m','mypy','--config-file','pyproject.toml','--cache-dir',os.path.join(d,'c'),m],capture_output=True,text=True).stdout;E={int(n):c for n,c in re.findall(r'lifecycle_misuse\.py:(\d+): error: .*\[([a-z-]+)\]',o)};W={4:('history <- LifecycleRef','arg-type'),5:('blob_at <- LifecycleRef','arg-type'),6:('read_artifact <- LifecycleRef','arg-type'),7:('history <- str','arg-type'),8:('LifecycleRef == PhysicalPath','comparison-overlap')};[print('tools/lifecycle_paths.py: accepted '+w) for n,(w,c) in W.items() if E.get(n)!=c];9 in E and print('tools/lifecycle_paths.py: refused the correct use')"` — from the toolkit root. While `tools/lifecycle_paths.py` is absent, `ignore_missing_imports` makes every misuse `Any` and accepted. Proxy: a regular expression over mypy's stdout, `lifecycle_misuse.py:{line}: error: … [{code}]`, which keeps only error lines carrying a bracketed code and compares each misuse line's code with the expected one; negative control: a mypy `note:` line plus an error line with no bracketed code → `{}` (nothing matched), executed at emission (E-16). Positive control: the stand-in owner as `tools/lifecycle_paths.py` in the control clone → no output; with its `history(path: str)` → `tools/lifecycle_paths.py: accepted history <- LifecycleRef` and `tools/lifecycle_paths.py: accepted history <- str` (E-11, E-16)

Value at emission: 5 instances: `tools/lifecycle_paths.py: accepted history <- LifecycleRef`, `tools/lifecycle_paths.py: accepted blob_at <- LifecycleRef`, `tools/lifecycle_paths.py: accepted read_artifact <- LifecycleRef`, `tools/lifecycle_paths.py: accepted history <- str`, `tools/lifecycle_paths.py: accepted LifecycleRef == PhysicalPath` at `37cbd246`; target: 0

The two lines above are the source cell and its value, verbatim; IMPL-2 moves it to its target in wave 1, and this card keeps it there. This lead reads what this card moves, and the final close runs it too:

`tools/round_evidence.py` — From the repository root run `python3 -c "import ast;from pathlib import Path;F=('tools/round_evidence.py',);E=lambda ks:tuple('tools/'+k.split(':')[0]+'.py:'+k.split(':',1)[1] for k in ks);L=E(('round_evidence:_unadmitted_register_blob','round_evidence:_unadmitted_writer_act','round_evidence:committed_parked_cards','round_evidence:full_gate_reuse','round_evidence:gap_collection','round_evidence:oracle_attempt_errors','round_evidence:parked_decision_entries','round_evidence:repair_dispatch_context','round_evidence:repair_feasibility','round_evidence:repair_measurement_corrections'));M=E(());N=E(('round_evidence:_all_plan_ownership','round_evidence:_capture_unadmitted','round_evidence:tree','round_evidence:unadmitted_writer_acts'));O=lambda n:isinstance(n,ast.JoinedStr) and (len(n.values)==3 and isinstance(n.values[0],ast.FormattedValue) and getattr(n.values[1],'value',None)==':' and isinstance(n.values[2],ast.FormattedValue) or len(n.values)==2 and getattr(n.values[0],'value',None) in ('HEAD:',':') and isinstance(n.values[1],ast.FormattedValue));J=lambda t:isinstance(t,ast.BinOp) and isinstance(t.op,ast.Div) and not isinstance(t.right,ast.Constant);K=lambda n:'object' if O(n) else 'argv' if isinstance(n,ast.Constant) and n.value in ('--follow','ls-tree') else 'disk' if isinstance(n,ast.Call) and (isinstance(n.func,ast.Attribute) and n.func.attr in ('read_text','read_bytes','open') and J(n.func.value) or isinstance(n.func,ast.Name) and n.func.id=='open' and len(n.args)>0 and J(n.args[0])) else None;W=lambda t:{id(x):f.name for f in reversed([f for f in ast.walk(t) if isinstance(f,(ast.FunctionDef,ast.AsyncFunctionDef))]) for x in ast.walk(f)};S={};[S.setdefault(r+':'+w.get(id(n),'<module>'),[]).append(K(n)) for r in F for t in [ast.parse(Path(r).read_text(encoding='utf-8'))] for w in [W(t)] for n in ast.walk(t) if K(n)];print({'left':sorted(x for x in L if x in S),'mixed':{x:sorted(S.get(x,[])) for x in M},'unlisted':sorted(x for x in S if x not in L+M+N)})"`. It prints `left`, `mixed` and `unlisted` over `tools/round_evidence.py`, as IMPL-3's lead does over its files.

At the planning base it prints `{'left': ['tools/round_evidence.py:_unadmitted_register_blob', 'tools/round_evidence.py:_unadmitted_writer_act', 'tools/round_evidence.py:committed_parked_cards', 'tools/round_evidence.py:full_gate_reuse', 'tools/round_evidence.py:gap_collection', 'tools/round_evidence.py:oracle_attempt_errors', 'tools/round_evidence.py:parked_decision_entries', 'tools/round_evidence.py:repair_dispatch_context', 'tools/round_evidence.py:repair_feasibility', 'tools/round_evidence.py:repair_measurement_corrections'], 'mixed': {}, 'unlisted': []}`. Every key is an exact structural reading.

#### What to do

1. **The ten lifecycle keys** read through `blob_at` and `read_artifact`, each site resolving its `PhysicalPath` through the owner. `_unadmitted_register_blob` keeps its `lru_cache` over the same arguments.
2. **Keep the signatures other cards' files call:** `repair_measurement_corrections` (from `round_close` and `wave_driver`), `committed_parked_cards` (`round_close`), `gap_collection` (`wave_driver`), `full_gate_reuse` (`report_preflight`), `git`, and every other function a file outside this card calls.
3. **Leave the classified keys alone:** `tree`, `_all_plan_ownership`, `_capture_unadmitted` and `unadmitted_writer_acts`, whose listing of both audit roots feeds `_unadmitted_register_blob`.
4. **No escape:** no concatenated object name, no `cast`, no `# type: ignore`.

Run each module by class, never a module of several hundred seconds whole. A check your sandbox refuses is a pending check through `tools/writer_checks.py`, never a card failure.

#### Scope
- Files: `tools/round_evidence.py`
- New files: none
- Dependencies: none

#### Definition of Done
- [ ] Lead L5 prints at the round's result commit `{'left': [], 'mixed': {}, 'unlisted': []}`, where the planning base prints the value under `#### Reading at guide time`.
- [ ] `OP-02`'s reading still prints nothing at the round's result commit.
- [ ] `python3 -m mypy` exits 0. Negative control, recorded in the implementation report: on a disposable clone of the result commit, one migrated `repair_measurement_corrections` read handed its `canonical_ref(…)` is refused with `Argument 3 to "blob_at" has incompatible type "LifecycleRef"; expected "PhysicalPath"  [arg-type]`.
- [ ] No function a file outside this card calls changed its signature.
- [ ] `tests.test_round_evidence`, `tests.test_measurement_corrections`, `tests.test_historical_reader_corrections` and `tests.test_launch_outcome_routes` pass at the round's result commit, each by class.
- [ ] The `tools/` readers of IMPL-1's list pass at the round's result commit.
- [ ] No runtime change: the 12 `CHAIN_MATRIX` cells and the end-to-end modules of triage choice 9 pass at the round's result commit, one module per process.
- [ ] `python3 -m ruff format --check tools/round_evidence.py` and `python3 -m ruff check tools/round_evidence.py` exit 0.
- [ ] Existing tests pass.
- [ ] No new runtime test is owed: the change is typing and routing only; the lead, mypy and the negative control cover it.
- [ ] Local gate block passes.

#### Edge cases
- `repair_measurement_corrections` resolves a supplement and its additions under either root, as 2403c9e9 made it do; the legacy-decision `decision-supplement` chain cells stay green.
- `full_gate_reuse` reads the implementation report at the run's head, never at the working tree.
- `_unadmitted_writer_act` still refuses a register whose working bytes differ from `HEAD`.

#### Test scenarios
- **Integration:** the `decision-supplement` and `scoped-outcome` chain cells in both layouts pass as at the planning base.
- **Integration:** the negative control's mutated read is refused by mypy, and the unmutated tree exits 0.

#### Dependencies
- Blocked by: IMPL-1, IMPL-2
- Blocks: IMPL-8

### IMPL-6: the readers and recovery route through the typed sinks — `context_packet._blob_at` and `read_source`, `inner_redispatch`'s plan, feedback, guide and hunt reads, `reader_adjudications`' artifact reads and `outcome_measurement_recovery`'s source and report reads; `cycle_ledgers` and `read_source` compare `LifecycleRef`

**Source:** `docs/audits/operator-findings-20261130-2340-lifecycle-path-types.md#OP-02`
**Severity/Priority:** medium
**Workstream:** E — readers and recovery
**Wave:** 2
**Reasoning tier:** standard
**Test baseline:** `Ran 6242 tests in 502.6s across 148 modules (0 failed)`, `python3 tools/concurrent_test_run.py`, measured at `a01a0f652e64bf367fb0a4a7d6df9e411aa5d238` on this host by the 16.12.56 release gate. Later commits are gate inputs, so the round's own integrated whole-tree run, at its result commit, is its measurement. modules: `tests.test_inner_redispatch` 43.8 s (81 tests), `tests.test_reader_adjudications` 0.5 s (7 tests), `tests.test_reader_dependencies` 0.9 s (10 tests), `tests.test_historical_reader_corrections` 8.3 s (9 tests), `tests.test_outcome_measurement_recovery` 178.3 s (12 tests), `tests.test_outcome_measurement_recovery_2` 115.4 s (4 tests), `tests.test_outcome_measurement_recovery_refusals` 103.7 s (25 tests), `tests.test_recovery_read_memo` 0.5 s (5 tests), `tests.test_context_packet` 19.9 s (56 tests), `tests.test_source_field_census` 17.0 s (24 tests). Read from `~/.local/state/plumbrule/gate-timings.jsonl` at `jobs` 18; the seconds figures are retained only to size the run.

#### Context

Two instance comparisons live here: `inner_redispatch.cycle_ledgers` compared the written cycle plan with the folded parent (v153) and `context_packet.read_source` compared a Source ref with the bound tuple across roots (v156 CR-02, `E-17`). `inner_redispatch.admit` and `amend` read the guide, the feedback and the parent plan at `HEAD` beside their lock-and-compare of the execution-budget record. `reader_adjudications` reads lifecycle artifacts and, beside them, the adjudicated reader module. `outcome_measurement_recovery._blob` and `_validate_report` read the recovered source and report. IMPL-1 already moved `committed_artifact_path`'s and `_physical`'s probes into the owner.

#### Reading at guide time

`docs/audits/operator-findings-20261130-2340-lifecycle-path-types.md#OP-02` — Read how: `python3 -c "import subprocess,sys,tempfile,os,re;d=tempfile.mkdtemp();m=os.path.join(d,'lifecycle_misuse.py');L=['from pathlib import Path','from tools.lifecycle_paths import blob_at,canonical_ref,history,physical_path,read_artifact','r=Path(\".\");i=canonical_ref(\"docs/plumbrule/audits/x.md\");p=physical_path(r,i)','history(r,\"HEAD\",i)','blob_at(r,\"HEAD\",i)','read_artifact(r,i)','history(r,\"HEAD\",\"docs/audits/x.md\")','print(i==p)','history(r,\"HEAD\",p);blob_at(r,\"HEAD\",p);read_artifact(r,p);print(i==canonical_ref(p))'];open(m,'w').write(chr(10).join(L)+chr(10));o=subprocess.run([sys.executable,'-m','mypy','--config-file','pyproject.toml','--cache-dir',os.path.join(d,'c'),m],capture_output=True,text=True).stdout;E={int(n):c for n,c in re.findall(r'lifecycle_misuse\.py:(\d+): error: .*\[([a-z-]+)\]',o)};W={4:('history <- LifecycleRef','arg-type'),5:('blob_at <- LifecycleRef','arg-type'),6:('read_artifact <- LifecycleRef','arg-type'),7:('history <- str','arg-type'),8:('LifecycleRef == PhysicalPath','comparison-overlap')};[print('tools/lifecycle_paths.py: accepted '+w) for n,(w,c) in W.items() if E.get(n)!=c];9 in E and print('tools/lifecycle_paths.py: refused the correct use')"` — from the toolkit root. While `tools/lifecycle_paths.py` is absent, `ignore_missing_imports` makes every misuse `Any` and accepted. Proxy: a regular expression over mypy's stdout, `lifecycle_misuse.py:{line}: error: … [{code}]`, which keeps only error lines carrying a bracketed code and compares each misuse line's code with the expected one; negative control: a mypy `note:` line plus an error line with no bracketed code → `{}` (nothing matched), executed at emission (E-16). Positive control: the stand-in owner as `tools/lifecycle_paths.py` in the control clone → no output; with its `history(path: str)` → `tools/lifecycle_paths.py: accepted history <- LifecycleRef` and `tools/lifecycle_paths.py: accepted history <- str` (E-11, E-16)

Value at emission: 5 instances: `tools/lifecycle_paths.py: accepted history <- LifecycleRef`, `tools/lifecycle_paths.py: accepted blob_at <- LifecycleRef`, `tools/lifecycle_paths.py: accepted read_artifact <- LifecycleRef`, `tools/lifecycle_paths.py: accepted history <- str`, `tools/lifecycle_paths.py: accepted LifecycleRef == PhysicalPath` at `37cbd246`; target: 0

The two lines above are the source cell and its value, verbatim; IMPL-2 moves it to its target in wave 1, and this card keeps it there. This lead reads what this card moves, and the final close runs it too:

`tools/inner_redispatch.py` — From the repository root run `python3 -c "import ast;from pathlib import Path;F=('tools/context_packet.py', 'tools/inner_redispatch.py', 'tools/outcome_measurement_recovery.py', 'tools/reader_adjudications.py');E=lambda ks:tuple('tools/'+k.split(':')[0]+'.py:'+k.split(':',1)[1] for k in ks);L=E(('context_packet:_blob_at','context_packet:committed_artifact_path','inner_redispatch:cycle_ledgers','inner_redispatch:eff_replan_feedback','inner_redispatch:protected_hunt','outcome_measurement_recovery:_blob','outcome_measurement_recovery:_physical','outcome_measurement_recovery:_validate_report'));M=E(('inner_redispatch:admit','inner_redispatch:amend','reader_adjudications:historical_adjudication_subject','reader_adjudications:validate_historical_attestation'));N=E(('inner_redispatch:_commit_reservation','inner_redispatch:reserved_at','inner_redispatch:validate_hunt_brief','outcome_measurement_recovery:_repair','outcome_measurement_recovery:_source_subject_uncached'));O=lambda n:isinstance(n,ast.JoinedStr) and (len(n.values)==3 and isinstance(n.values[0],ast.FormattedValue) and getattr(n.values[1],'value',None)==':' and isinstance(n.values[2],ast.FormattedValue) or len(n.values)==2 and getattr(n.values[0],'value',None) in ('HEAD:',':') and isinstance(n.values[1],ast.FormattedValue));J=lambda t:isinstance(t,ast.BinOp) and isinstance(t.op,ast.Div) and not isinstance(t.right,ast.Constant);K=lambda n:'object' if O(n) else 'argv' if isinstance(n,ast.Constant) and n.value in ('--follow','ls-tree') else 'disk' if isinstance(n,ast.Call) and (isinstance(n.func,ast.Attribute) and n.func.attr in ('read_text','read_bytes','open') and J(n.func.value) or isinstance(n.func,ast.Name) and n.func.id=='open' and len(n.args)>0 and J(n.args[0])) else None;W=lambda t:{id(x):f.name for f in reversed([f for f in ast.walk(t) if isinstance(f,(ast.FunctionDef,ast.AsyncFunctionDef))]) for x in ast.walk(f)};S={};[S.setdefault(r+':'+w.get(id(n),'<module>'),[]).append(K(n)) for r in F for t in [ast.parse(Path(r).read_text(encoding='utf-8'))] for w in [W(t)] for n in ast.walk(t) if K(n)];print({'left':sorted(x for x in L if x in S),'mixed':{x:sorted(S.get(x,[])) for x in M},'unlisted':sorted(x for x in S if x not in L+M+N)})"`. It prints `left`, `mixed` and `unlisted` over the card's four files, as IMPL-3's lead does over its files; `left` also holds IMPL-1's two resolvers, which must stay empty.

At the planning base it prints `{'left': ['tools/context_packet.py:_blob_at', 'tools/context_packet.py:committed_artifact_path', 'tools/inner_redispatch.py:cycle_ledgers', 'tools/inner_redispatch.py:eff_replan_feedback', 'tools/inner_redispatch.py:protected_hunt', 'tools/outcome_measurement_recovery.py:_blob', 'tools/outcome_measurement_recovery.py:_physical', 'tools/outcome_measurement_recovery.py:_validate_report'], 'mixed': {'tools/inner_redispatch.py:admit': ['disk', 'object', 'object', 'object', 'object', 'object', 'object'], 'tools/inner_redispatch.py:amend': ['disk', 'object', 'object', 'object', 'object'], 'tools/reader_adjudications.py:historical_adjudication_subject': ['disk', 'object', 'object', 'object'], 'tools/reader_adjudications.py:validate_historical_attestation': ['disk', 'object', 'object', 'object']}, 'unlisted': []}`. Every key is an exact structural reading.

#### What to do

1. **The lifecycle keys** `context_packet._blob_at`, `inner_redispatch.cycle_ledgers`, `eff_replan_feedback` and `protected_hunt`, and `outcome_measurement_recovery._blob` and `_validate_report`, read through the typed sinks. `context_packet._blob_at` keeps its one `cat-file --batch` fast path for an exact blob, and its refusal texts.
2. **The mixed keys:**
   - `inner_redispatch.admit`'s feedback, parent-plan and guide reads at `HEAD`, and `amend`'s guide read, move into the sinks. Their lock-and-compare of the execution-budget record stays.
   - `reader_adjudications.historical_adjudication_subject`'s artifact read and `validate_historical_attestation`'s three reads of the measured row's artifact move into the sinks. Their reads and hash of the adjudicated reader module stay.
3. **The two identity comparisons hold `LifecycleRef`:** `cycle_ledgers`' written ledger parent against the parent, and `read_source`'s Source ref against the bound tuple.
4. **Keep every signature another card's file calls:** `cycle_ledgers` (from `round_close` and `round_evidence`), `eff_replan_feedback` (`round_evidence`), `protected_hunt` (`launch_preconditions`), `validate_historical_attestation` and `historical_adjudication_subject` (`round_evidence`), `_physical` (`wave_driver`), every `context_packet` function, and every other function a file outside this card calls.
5. **Leave the classified keys alone:** `_commit_reservation`, `reserved_at`, `validate_hunt_brief`, `_repair` and `_source_subject_uncached`.
6. **No escape:** no concatenated object name, no `cast`, no `# type: ignore`.

Run each module by class, never a module of several hundred seconds whole. A check your sandbox refuses is a pending check through `tools/writer_checks.py`, never a card failure.

#### Scope
- Files: `tools/context_packet.py`, `tools/inner_redispatch.py`, `tools/outcome_measurement_recovery.py`, `tools/reader_adjudications.py`
- New files: none
- Dependencies: none

#### Definition of Done
- [ ] Lead L6 prints at the round's result commit `{'left': [], 'mixed': {'tools/inner_redispatch.py:admit': ['disk', 'object', 'object'], 'tools/inner_redispatch.py:amend': ['disk', 'object', 'object', 'object'], 'tools/reader_adjudications.py:historical_adjudication_subject': ['disk', 'object', 'object'], 'tools/reader_adjudications.py:validate_historical_attestation': ['object']}, 'unlisted': []}`, where the planning base prints the value under `#### Reading at guide time`.
- [ ] `OP-02`'s reading still prints nothing at the round's result commit.
- [ ] `python3 -m mypy` exits 0. Negative control, recorded in the implementation report: on a disposable clone of the result commit, `cycle_ledgers`' comparison with its parent replaced by the plan's `PhysicalPath` is refused with `Non-overlapping equality check (left operand type: "LifecycleRef", right operand type: "PhysicalPath")  [comparison-overlap]`, and one migrated `outcome_measurement_recovery._blob` read handed its `canonical_ref(…)` is refused with `Argument 3 to "blob_at" has incompatible type "LifecycleRef"; expected "PhysicalPath"  [arg-type]`.
- [ ] No function a file outside this card calls changed its signature.
- [ ] `tests.test_inner_redispatch`, `tests.test_reader_adjudications`, `tests.test_reader_dependencies`, `tests.test_historical_reader_corrections`, `tests.test_outcome_measurement_recovery`, `tests.test_outcome_measurement_recovery_2`, `tests.test_outcome_measurement_recovery_refusals`, `tests.test_recovery_read_memo` and `tests.test_context_packet` pass at the round's result commit, each by class.
- [ ] The `tools/` readers of IMPL-1's list pass at the round's result commit.
- [ ] No runtime change: the 12 `CHAIN_MATRIX` cells and the end-to-end modules of triage choice 9 pass at the round's result commit, one module per process.
- [ ] `python3 -m ruff format --check` and `python3 -m ruff check` over the card's four files exit 0.
- [ ] Existing tests pass.
- [ ] No new runtime test is owed: the change is typing and routing only; the lead, mypy and the negative control cover it.
- [ ] Local gate block passes.

#### Edge cases
- `cycle_ledgers` finds a layout-`new` plan whose ledger names its parent in either spelling, as v153's repair made it do.
- `read_source` admits a card selector whose Source names the root differently from the bound tuple, as v156 CR-02's repair made it do.
- `tests.test_recovery_read_memo`'s Git call counts hold: a migrated read adds no Git process inside a validation scope.

#### Test scenarios
- **Integration:** `context_packet.py read-source` with a layout-`new` card selector returns the same packet as at the planning base.
- **Integration:** the negative control's mutated comparison and read are refused by mypy, and the unmutated tree exits 0.

#### Dependencies
- Blocked by: IMPL-1, IMPL-2
- Blocks: IMPL-8

### IMPL-7: the protected and admission readers route through the typed sinks — `assert_verifier_readiness`, `_dispatch_binding_errors`, `verifier_readiness_errors`, `AdmissionBroker.__init__`, `_same_subject`, `_committed_artifact` and `_authorship_subject`

**Source:** `docs/audits/operator-findings-20261130-2340-lifecycle-path-types.md#OP-02`
**Severity/Priority:** medium
**Workstream:** F — protected and admission readers
**Wave:** 2
**Reasoning tier:** standard
**Test baseline:** `Ran 6242 tests in 502.6s across 148 modules (0 failed)`, `python3 tools/concurrent_test_run.py`, measured at `a01a0f652e64bf367fb0a4a7d6df9e411aa5d238` on this host by the 16.12.56 release gate. Later commits are gate inputs, so the round's own integrated whole-tree run, at its result commit, is its measurement. modules: `tests.test_launch_preconditions` 23.0 s (133 tests), `tests.test_protected_runtime_record` 11.5 s (79 tests), `tests.test_report_preflight` 46.6 s (72 tests), `tests.test_protected_codex_guards` 2.4 s (8 tests), `tests.test_protected_codex_flow` 30.5 s (26 tests), `tests.test_terminal_abort_recovery` 100.9 s (13 tests), `tests.test_durable_projection` 5.0 s (23 tests), `tests.test_implementation_authorship` 16.5 s (35 tests), `tests.test_guardian_register` 2.5 s (27 tests), `tests.test_install_contract` 5.4 s (16 tests), `tests.test_source_field_census` 17.0 s (24 tests). Read from `~/.local/state/plumbrule/gate-timings.jsonl` at `jobs` 18; the seconds figures are retained only to size the run.

#### Context

Seven functions in seven files each read one lifecycle artifact by a `str` path at a protected boundary: the before-verifier readiness checks, the dispatch binding, the admission broker's guide and report, terminal recovery's bound originals, the durable projection's artifact and the authorship subject's prior report. `tools/launch_preconditions.py` is copied alone into the guardian's install, so it imports `tools` only inside functions. On the planning probe, routing `terminal_recovery._same_subject`'s read through `blob_at` and `committed_physical_path` dropped its key from L7 and added no mypy error (`## Planning base and evidence`).

#### Reading at guide time

`docs/audits/operator-findings-20261130-2340-lifecycle-path-types.md#OP-02` — Read how: `python3 -c "import subprocess,sys,tempfile,os,re;d=tempfile.mkdtemp();m=os.path.join(d,'lifecycle_misuse.py');L=['from pathlib import Path','from tools.lifecycle_paths import blob_at,canonical_ref,history,physical_path,read_artifact','r=Path(\".\");i=canonical_ref(\"docs/plumbrule/audits/x.md\");p=physical_path(r,i)','history(r,\"HEAD\",i)','blob_at(r,\"HEAD\",i)','read_artifact(r,i)','history(r,\"HEAD\",\"docs/audits/x.md\")','print(i==p)','history(r,\"HEAD\",p);blob_at(r,\"HEAD\",p);read_artifact(r,p);print(i==canonical_ref(p))'];open(m,'w').write(chr(10).join(L)+chr(10));o=subprocess.run([sys.executable,'-m','mypy','--config-file','pyproject.toml','--cache-dir',os.path.join(d,'c'),m],capture_output=True,text=True).stdout;E={int(n):c for n,c in re.findall(r'lifecycle_misuse\.py:(\d+): error: .*\[([a-z-]+)\]',o)};W={4:('history <- LifecycleRef','arg-type'),5:('blob_at <- LifecycleRef','arg-type'),6:('read_artifact <- LifecycleRef','arg-type'),7:('history <- str','arg-type'),8:('LifecycleRef == PhysicalPath','comparison-overlap')};[print('tools/lifecycle_paths.py: accepted '+w) for n,(w,c) in W.items() if E.get(n)!=c];9 in E and print('tools/lifecycle_paths.py: refused the correct use')"` — from the toolkit root. While `tools/lifecycle_paths.py` is absent, `ignore_missing_imports` makes every misuse `Any` and accepted. Proxy: a regular expression over mypy's stdout, `lifecycle_misuse.py:{line}: error: … [{code}]`, which keeps only error lines carrying a bracketed code and compares each misuse line's code with the expected one; negative control: a mypy `note:` line plus an error line with no bracketed code → `{}` (nothing matched), executed at emission (E-16). Positive control: the stand-in owner as `tools/lifecycle_paths.py` in the control clone → no output; with its `history(path: str)` → `tools/lifecycle_paths.py: accepted history <- LifecycleRef` and `tools/lifecycle_paths.py: accepted history <- str` (E-11, E-16)

Value at emission: 5 instances: `tools/lifecycle_paths.py: accepted history <- LifecycleRef`, `tools/lifecycle_paths.py: accepted blob_at <- LifecycleRef`, `tools/lifecycle_paths.py: accepted read_artifact <- LifecycleRef`, `tools/lifecycle_paths.py: accepted history <- str`, `tools/lifecycle_paths.py: accepted LifecycleRef == PhysicalPath` at `37cbd246`; target: 0

The two lines above are the source cell and its value, verbatim; IMPL-2 moves it to its target in wave 1, and this card keeps it there. This lead reads what this card moves, and the final close runs it too:

`tools/report_preflight.py` — From the repository root run `python3 -c "import ast;from pathlib import Path;F=('tools/durable_projection.py', 'tools/implementation_authorship.py', 'tools/launch_preconditions.py', 'tools/protected_codex.py', 'tools/protected_runtime_record.py', 'tools/report_preflight.py', 'tools/terminal_recovery.py');E=lambda ks:tuple('tools/'+k.split(':')[0]+'.py:'+k.split(':',1)[1] for k in ks);L=E(('durable_projection:_committed_artifact','implementation_authorship:_authorship_subject','launch_preconditions:assert_verifier_readiness','protected_codex:__init__','protected_runtime_record:_dispatch_binding_errors','report_preflight:verifier_readiness_errors','terminal_recovery:_same_subject'));M=E(());N=E(('implementation_authorship:_identity_contract','implementation_authorship:resolve_route'));O=lambda n:isinstance(n,ast.JoinedStr) and (len(n.values)==3 and isinstance(n.values[0],ast.FormattedValue) and getattr(n.values[1],'value',None)==':' and isinstance(n.values[2],ast.FormattedValue) or len(n.values)==2 and getattr(n.values[0],'value',None) in ('HEAD:',':') and isinstance(n.values[1],ast.FormattedValue));J=lambda t:isinstance(t,ast.BinOp) and isinstance(t.op,ast.Div) and not isinstance(t.right,ast.Constant);K=lambda n:'object' if O(n) else 'argv' if isinstance(n,ast.Constant) and n.value in ('--follow','ls-tree') else 'disk' if isinstance(n,ast.Call) and (isinstance(n.func,ast.Attribute) and n.func.attr in ('read_text','read_bytes','open') and J(n.func.value) or isinstance(n.func,ast.Name) and n.func.id=='open' and len(n.args)>0 and J(n.args[0])) else None;W=lambda t:{id(x):f.name for f in reversed([f for f in ast.walk(t) if isinstance(f,(ast.FunctionDef,ast.AsyncFunctionDef))]) for x in ast.walk(f)};S={};[S.setdefault(r+':'+w.get(id(n),'<module>'),[]).append(K(n)) for r in F for t in [ast.parse(Path(r).read_text(encoding='utf-8'))] for w in [W(t)] for n in ast.walk(t) if K(n)];print({'left':sorted(x for x in L if x in S),'mixed':{x:sorted(S.get(x,[])) for x in M},'unlisted':sorted(x for x in S if x not in L+M+N)})"`. It prints `left`, `mixed` and `unlisted` over the card's seven files, as IMPL-3's lead does over its files.

At the planning base it prints `{'left': ['tools/durable_projection.py:_committed_artifact', 'tools/implementation_authorship.py:_authorship_subject', 'tools/launch_preconditions.py:assert_verifier_readiness', 'tools/protected_codex.py:__init__', 'tools/protected_runtime_record.py:_dispatch_binding_errors', 'tools/report_preflight.py:verifier_readiness_errors', 'tools/terminal_recovery.py:_same_subject'], 'mixed': {}, 'unlisted': []}`. On the planning probe with `_same_subject` routed through the sinks it printed the six others. Every key is an exact structural reading.

#### What to do

1. **The seven lifecycle keys** read through `blob_at` and `read_artifact`, each resolving its `PhysicalPath` through the owner's committed or worktree resolver. Each keeps its refusal texts and exit behaviour.
2. **`tools/launch_preconditions.py`** imports `tools.lifecycle_paths` inside the function, never at module level.
3. **Keep every signature another file calls:** `verifier_readiness_errors` (from `launch_preconditions` and `round_close`), `assert_verifier_readiness` (`codex_thread`, `protected_codex`, `protected_runtime_record`), `_dispatch_binding_errors` (`codex_thread`), and every other function a file outside this card calls.
4. **Leave the classified keys alone:** `implementation_authorship._identity_contract` and `resolve_route`.
5. **No escape:** no concatenated object name, no `cast`, no `# type: ignore`.

Run each module by class, never a module of several hundred seconds whole. A check your sandbox refuses is a pending check through `tools/writer_checks.py`, never a card failure.

#### Scope
- Files: `tools/launch_preconditions.py`, `tools/protected_runtime_record.py`, `tools/report_preflight.py`, `tools/protected_codex.py`, `tools/terminal_recovery.py`, `tools/durable_projection.py`, `tools/implementation_authorship.py`
- New files: none
- Dependencies: none

#### Definition of Done
- [ ] Lead L7 prints at the round's result commit `{'left': [], 'mixed': {}, 'unlisted': []}`, where the planning base prints the value under `#### Reading at guide time`.
- [ ] `OP-02`'s reading still prints nothing at the round's result commit.
- [ ] `python3 -m mypy` exits 0. Negative control, recorded in the implementation report: on a disposable clone of the result commit, `terminal_recovery._same_subject`'s read handed `canonical_ref(row["path"])` is refused with `Argument 3 to "blob_at" has incompatible type "LifecycleRef"; expected "PhysicalPath"  [arg-type]`, the planning probe's exact line.
- [ ] No function a file outside this card calls changed its signature, and `tools/launch_preconditions.py` imports no `tools` module at module level.
- [ ] `tests.test_launch_preconditions`, `tests.test_protected_runtime_record`, `tests.test_report_preflight`, `tests.test_protected_codex_guards`, `tests.test_protected_codex_flow`, `tests.test_terminal_abort_recovery`, `tests.test_durable_projection`, `tests.test_implementation_authorship`, `tests.test_guardian_register` and `tests.test_install_contract` pass at the round's result commit, each by class.
- [ ] The `tools/` readers of IMPL-1's list pass at the round's result commit.
- [ ] No runtime change: the 12 `CHAIN_MATRIX` cells and the end-to-end modules of triage choice 9 pass at the round's result commit, one module per process.
- [ ] `python3 -m ruff format --check` and `python3 -m ruff check` over the card's seven files exit 0.
- [ ] Existing tests pass.
- [ ] No new runtime test is owed: the change is typing and routing only; the lead, mypy and the negative control cover it.
- [ ] Local gate block passes.

#### Edge cases
- A protected source tuple carrying canonical identities binds, in a layout-`new` repository, the bytes of the physical file, as before.
- `terminal_recovery._same_subject` still refuses when a bound original's hash or size changed.
- The guardian's copied launcher still runs from its own tree with only `tools/__init__.py` beside it.

#### Test scenarios
- **Integration:** `launch_preconditions.py`'s before-verifier readiness admits the same layout-`new` implementation report it admitted at the planning base.
- **Integration:** the negative control's mutated read is refused by mypy, and the unmutated tree exits 0.

#### Dependencies
- Blocked by: IMPL-1, IMPL-2
- Blocks: IMPL-8

### IMPL-8: the code-owned census `tests/test_lifecycle_path_census.py` — `lifecycle_sink_census` over the source's shapes and literal-revision object names, a `NOT_LIFECYCLE` table with one reason per key that refuses a stale key, planted-sibling self-tests — and the `CLAUDE.md` sentence names the owner and the census

**Source:** `docs/audits/operator-findings-20261130-2340-lifecycle-path-types.md#OP-03`
**Severity/Priority:** medium
**Workstream:** G — census and rule
**Wave:** 3
**Reasoning tier:** standard
**Test baseline:** `Ran 6242 tests in 502.6s across 148 modules (0 failed)`, `python3 tools/concurrent_test_run.py`, measured at `a01a0f652e64bf367fb0a4a7d6df9e411aa5d238` on this host by the 16.12.56 release gate. Later commits are gate inputs, so the round's own integrated whole-tree run, at its result commit, is its measurement. modules: `tests.test_version_consistency` 0.5 s (32 tests), `tests.test_project_context_contract` 0.6 s (23 tests), `tests.test_binding_behaviour_claim_contract` 2.7 s (12 tests), `tests.test_lightweight_contract` 14.3 s (130 tests), `tests.test_falsifiable_card_contract` 5.7 s (231 tests), `tests.test_finding_guard` 45.2 s (178 tests), `tests.test_runtime_execution_contract` 8.5 s (317 tests), `tests.test_skill_behaviour` 11.5 s (293 tests), `tests.test_report_content_contract_2` 20.2 s (113 tests), `tests.test_review_cycle_change_brief_contract` 0.7 s (42 tests), `tests.test_tests_review_contract` 0.6 s (83 tests), `tests.test_source_field_census` 17.0 s (24 tests). Read from `~/.local/state/plumbrule/gate-timings.jsonl` at `jobs` 18; the seconds figures are retained only to size the run.

#### Context

The rule is `CLAUDE.md` prose since `288cd96e` (`E-04`), and the two censuses that read it are taint trackers keyed on hand-kept lists; both stay `[]` with the v153 and v156 repairs reverted (`E-12`). Nothing fails when a new Git or disk read of a lifecycle path appears outside a typed sink. After wave 2 the census population is the classified remainder: the 46 non-lifecycle keys and the 6 mixed keys' residuals of `## Census key classification at the planning base`, read again at this card's base.

#### Reading at guide time

`docs/audits/operator-findings-20261130-2340-lifecycle-path-types.md#OP-03` — Read how: `python3 -c "import ast,sys,importlib.util as u;from pathlib import Path;sys.path.insert(0,'.');B='tests.test_lifecycle_path_census';N=getattr(__import__(B,fromlist=['x']),'NOT_LIFECYCLE',{}) if u.find_spec(B) else {};O='tools/lifecycle_paths.py';F=lambda n:isinstance(n,ast.JoinedStr) and len(n.values)==3 and isinstance(n.values[0],ast.FormattedValue) and getattr(n.values[1],'value',None)==':' and isinstance(n.values[2],ast.FormattedValue);G=lambda n:isinstance(n,ast.Constant) and n.value in ('--follow','ls-tree');J=lambda t:isinstance(t,ast.BinOp) and isinstance(t.op,ast.Div) and not isinstance(t.right,ast.Constant);D=lambda n:isinstance(n,ast.Call) and (isinstance(n.func,ast.Attribute) and n.func.attr in ('read_text','read_bytes','open') and J(n.func.value) or isinstance(n.func,ast.Name) and n.func.id=='open' and len(n.args)>0 and J(n.args[0]));W=lambda t:{id(x):f.name for f in reversed([f for f in ast.walk(t) if isinstance(f,(ast.FunctionDef,ast.AsyncFunctionDef))]) for x in ast.walk(f)};P=[(p.as_posix(),ast.parse(p.read_text(encoding='utf-8'))) for p in sorted(Path('tools').glob('*.py')) if p.as_posix()!=O];S=sorted({(r,n.lineno) for r,t in P for w in [W(t)] for n in ast.walk(t) if (F(n) or G(n) or D(n)) and r+':'+w.get(id(n),'<module>') not in N});q=Path(O);T=ast.parse(q.read_text(encoding='utf-8')) if q.exists() else None;A={f.name:[ast.unparse(a.annotation) for a in f.args.args if a.arg=='path' and a.annotation is not None] for f in ast.walk(T) if isinstance(f,ast.FunctionDef)} if T else {};[print(f'{r}:{l}') for r,l in S];all(A.get(k)==['PhysicalPath'] for k in ('blob_at','history','read_artifact')) or print(O)"` — from the toolkit root. An exact structural reading: an AST walk of `tools/*.py` keyed by each site's outermost enclosing function, with table membership and parameter annotations read as AST values. Positive control: in the control clone, the stand-in owner plus a stand-in `tests/test_lifecycle_path_census.py` classifying all 88 HEAD keys (`…/ptc/readings/standin_census.py`) → no output. Negative controls on that tree: a planted `tools/_planted.py` returning `f"{commit}:{path}"` → `tools/_planted.py:2`; the stand-in's `blob_at` with `path: str` → `tools/lifecycle_paths.py` (E-16)

Value at emission: 114 instances: `tools/codex_native.py:261`, `tools/context_budget_rerecord.py:145`, `tools/context_budget_rerecord.py:404`, `tools/context_budget_rerecord.py:436`, `tools/context_budget_rerecord.py:549`, `tools/context_budget_rerecord.py:722`, `tools/context_budget_rerecord.py:764`, `tools/context_budget_rerecord.py:814`, `tools/context_budget_rerecord.py:869`, `tools/context_packet.py:253`, `tools/context_packet.py:257`, `tools/context_packet.py:290`, `tools/durable_projection.py:146`, `tools/durable_projection.py:150`, `tools/global_gate_resumption.py:199`, `tools/implementation_authorship.py:190`, `tools/implementation_authorship.py:258`, `tools/inner_redispatch.py:899`, `tools/inner_redispatch.py:1045`, `tools/inner_redispatch.py:1050`, `tools/inner_redispatch.py:1289`, `tools/inner_redispatch.py:1558`, `tools/inner_redispatch.py:1598`, `tools/inner_redispatch.py:1602`, `tools/inner_redispatch.py:1793`, `tools/launch_preconditions.py:2010`, `tools/lifecycle_gate_dispatch.py:1049`, `tools/observation_correction.py:38`, `tools/outcome_measurement_recovery.py:111`, `tools/outcome_measurement_recovery.py:127`, `tools/outcome_measurement_recovery.py:141`, `tools/outcome_measurement_recovery.py:529`, `tools/outcome_measurement_recovery.py:854`, `tools/outcome_measurement_recovery.py:1650`, `tools/pr_export.py:118`, `tools/pr_export.py:237`, `tools/protected_codex.py:133`, `tools/protected_codex.py:135`, `tools/protected_runtime_record.py:307`, `tools/protected_workspace.py:604`, `tools/reader_adjudications.py:530`, `tools/reader_adjudications.py:548`, `tools/reader_adjudications.py:549`, `tools/reader_adjudications.py:636`, `tools/reader_adjudications.py:696`, `tools/reader_dependencies.py:602`, `tools/reader_dependencies.py:633`, `tools/report_preflight.py:2666`, `tools/review_evidence.py:111`, `tools/review_evidence.py:115`, `tools/round_close.py:358`, `tools/round_close.py:403`, `tools/round_close.py:411`, `tools/round_close.py:1966`, `tools/round_close.py:2371`, `tools/round_close.py:4770`, `tools/round_close.py:5478`, `tools/round_close.py:6076`, `tools/round_close.py:6196`, `tools/round_close.py:6227`, `tools/round_close.py:6282`, `tools/round_close.py:7526`, `tools/round_close.py:8013`, `tools/round_close.py:8063`, `tools/round_close.py:8121`, `tools/round_close.py:8201`, `tools/round_close.py:8216`, `tools/round_close.py:8895`, `tools/round_close.py:9065`, `tools/round_evidence.py:110`, `tools/round_evidence.py:1434`, `tools/round_evidence.py:1550`, `tools/round_evidence.py:1739`, `tools/round_evidence.py:1829`, `tools/round_evidence.py:1873`, `tools/round_evidence.py:2327`, `tools/round_evidence.py:2740`, `tools/round_evidence.py:2830`, `tools/round_evidence.py:2911`, `tools/round_evidence.py:3139`, `tools/round_evidence.py:3337`, `tools/round_evidence.py:4767`, `tools/round_evidence.py:5782`, `tools/terminal_owner.py:100`, `tools/terminal_recovery.py:433`, `tools/tier_honouring.py:842`, `tools/tier_honouring.py:1037`, `tools/wave_driver.py:269`, `tools/wave_driver.py:457`, `tools/wave_driver.py:1714`, `tools/wave_driver.py:1735`, `tools/wave_driver.py:2434`, `tools/wave_driver.py:3462`, `tools/wave_driver.py:3535`, `tools/wave_driver.py:4792`, `tools/wave_driver.py:5078`, `tools/wave_driver.py:5574`, `tools/wave_driver.py:5922`, `tools/wave_driver.py:6203`, `tools/wave_driver.py:6259`, `tools/wave_driver.py:6876`, `tools/wave_driver.py:6917`, `tools/wave_driver.py:6918`, `tools/wave_driver.py:7618`, `tools/wave_driver.py:7890`, `tools/wave_driver.py:7891`, `tools/wave_driver.py:7892`, `tools/wave_driver.py:9018`, `tools/wave_driver.py:9056`, `tools/worker_terminal_record.py:357`, `tools/worker_terminal_record.py:631`, `tools/worker_terminal_record.py:708`, `tools/workflow_codex.py:1870`, `tools/lifecycle_paths.py` at `37cbd246`; target: 0

The two lines above are the source cell and its value, verbatim, behind the ref and a `Read how:` label, so `close-round --final` runs the cell's command. Re-run at the planning base `4f7e6ea1`, it prints the same 114 lines; on the stand-in `d1e3ea50` with the source's stand-in table it prints nothing. This lead reads what the cell does not, and the final close runs it too:

`tests/test_lifecycle_path_census.py` — From the repository root run `python3 -c "import sys,importlib,importlib.util as u;from pathlib import Path;sys.path.insert(0,'.');B='tests.test_lifecycle_path_census';m=importlib.import_module(B) if u.find_spec(B) else None;N=dict(getattr(m,'NOT_LIFECYCLE',{})) if m else {};f=getattr(m,'lifecycle_sink_census',None);print({'census':f(Path('.')) if f else 'absent','table':len(N),'blank_reasons':sorted(k for k,v in N.items() if not str(v).strip()),'owner_in_table':sorted(k for k in N if k.startswith('tools/lifecycle_paths.py:'))})"`. It prints four keys:
- `census`: `lifecycle_sink_census` over the live tree;
- `table`: the number of `NOT_LIFECYCLE` keys;
- `blank_reasons`: the keys whose reason is blank;
- `owner_in_table`: the keys that exempt a function of the owner itself.

At the planning base it prints `{'census': 'absent', 'table': 0, 'blank_reasons': [], 'owner_in_table': []}`. On the stand-in `d1e3ea50`, whose census matches the source's shape (a) only, it prints `{'census': [], 'table': 88, 'blank_reasons': [], 'owner_in_table': []}`. Every key is an exact structural reading of the module's own values.

#### What to do

1. **`tests/test_lifecycle_path_census.py`** (new):
   - `lifecycle_sink_census(root) -> list[str]` returns every `path:line` in `tools/*.py` outside `tools/lifecycle_paths.py` that is a Git object name — `f"{rev}:{path}"`, or `f"HEAD:{path}"` or the index's `f":{path}"` (deviation 1) — a `--follow` or `ls-tree` argv constant, or a `read_text`, `read_bytes` or `open` of a `root / x` join with a non-constant right side, and whose outermost enclosing function's `path:function` is not a `NOT_LIFECYCLE` key. It also returns `tools/lifecycle_paths.py` while `blob_at`, `history` or `read_artifact` lacks `path: PhysicalPath`. It reads the table at call time.
   - `NOT_LIFECYCLE: dict[str, str]`, one non-blank reason per key, from the classification table's non-lifecycle reasons and the mixed keys' residual reasons, re-read at this card's base. A key whose function holds a lifecycle read is never added; report it as a defect of the wave-2 card that owns the file.
   - A whole-tree test asserts `lifecycle_sink_census(ROOT) == []`.
   - The census refuses a stale key — one whose function no longer holds a census site — so an exemption cannot outlive its reason.
   - Self-tests on a temporary tree: a planted `git show` site in a new function is returned; a planted `f"HEAD:{ref}"` site is returned; the owner's `blob_at` with `path: str` returns the owner; a blank reason and a stale key are refused.
2. **`CLAUDE.md`:** the Lifecycle sentence "Alias folding belongs to identity comparisons and open-set digests; Git reads use the uniquely resolved physical artifact path" is amended in place to name `tools/lifecycle_paths.py` and the census (`G-418-Q8`). Change no other line. The figure lines and `- Version:` belong to the release step. The stand-in's sentence is +120 B; name no `test_…` code span that is not a defined test.

Reuse:
- the census shapes: `OP-03`'s `Read how` cell, and `plan/census_broad.py`.
- the classification and reasons: `## Census key classification at the planning base`, and `plan/classify.py`.
- the sentence: `grep -n "Alias folding belongs" CLAUDE.md` → hit, line 110.

A check your sandbox refuses is a pending check through `tools/writer_checks.py`, never a card failure.

#### Scope
- Files: `CLAUDE.md`
- New files: `tests/test_lifecycle_path_census.py`
- Dependencies: none

#### Definition of Done
- [ ] `OP-03`'s reading prints nothing at the round's result commit, where the planning base prints its 114 lines.
- [ ] Lead L8 prints at the round's result commit `'census': []`, `'blank_reasons': []` and `'owner_in_table': []`, with `table` equal to the number of keys the census needs at that commit. The planning base prints the value under `#### Reading at guide time`.
- [ ] The census test and its self-tests pass. On a disposable clone of the result commit, reverting `blob_at`'s annotation to `path: str` makes the census return `tools/lifecycle_paths.py`, and a planted `tools/_planted.py` returning `f"{commit}:{path}"` makes it return `tools/_planted.py:2`, `E-16`'s two controls.
- [ ] `python3 -m mypy` exits 0, and `OP-02`'s reading still prints nothing: the misuse module is still refused with `E-11`'s recorded lines.
- [ ] `CLAUDE.md` names `tools/lifecycle_paths.py` and `tests/test_lifecycle_path_census.py` in the amended sentence. The `CLAUDE.md` context one-liner prints `[]` for `CLAUDE.md`, and `python3 tools/context_budget_rerecord.py check --root .` prints `context budget: check OK; 0 files changed`.
- [ ] The `CLAUDE.md` readers pass at the round's result commit: `tests.test_version_consistency`: `VersionConsistencyTests`; `tests.test_project_context_contract`: every class; `tests.test_binding_behaviour_claim_contract`: `BindingBehaviourClaimTests`; `tests.test_falsifiable_card_contract`: `FindingClassDocumentationTests`; `tests.test_finding_guard`: `FindingGuardTests`, `GateScopeDeclarationTests`; `tests.test_lightweight_contract`: `LightweightContractTests`, `ReportStagingBulletTests`; `tests.test_report_content_contract_2`: `SubjectRecurrenceContractTests`; `tests.test_review_cycle_change_brief_contract`: `ReviewCycleChangeBriefContractTests`; `tests.test_runtime_execution_contract`: `ExecutionPlanTierTests`, `ManagedProbeWorkspaceContractTests`, `RuntimeExecutionContractTests`, `TaskClassRoutingPolicyTests`; `tests.test_skill_behaviour`: `ByteLiteralCaseTests`, `ContextBudgetGotchaTests`, `ContextCostTests`, `NamingCellGotchaTests`; `tests.test_tests_review_contract`: `InstallationTests`.
- [ ] The corpus sweeps whose live subject holds `CLAUDE.md` pass at the round's result commit: `tests.test_finding_guard`: `FindingGuardTests.test_every_tracked_artifact_agrees_with_the_rendered_document`; `tests.test_lightweight_contract`: `LightweightContractTests.test_every_reference_is_cited_by_an_active_instruction`; `tests.test_review_cycle_change_brief_contract`: `ReviewCycleChangeBriefContractTests.test_the_source_report_template_has_exactly_one_non_docs_owner`; `tests.test_runtime_execution_contract`: `ExecutionPlanTierTests.test_the_effort_rule_has_exactly_one_home`, `ExecutionPlanTierTests.test_the_uplift_rule_has_exactly_one_home`, `ManagedProbeWorkspaceContractTests.test_active_instructions_expose_no_lower_level_probe_route`, `ManagedProbeWorkspaceContractTests.test_every_documented_managed_route_uses_the_fixed_grammar`, `ManagedProbeWorkspaceContractTests.test_no_active_instruction_contains_an_executable_clone_route`.
- [ ] The readers of a new test module pass at the round's result commit: `tests.test_lightweight_contract`: `ProseAssertionSubjectTests`, `LifecycleFixtureRoleTests` (a corpus sweep); `tests.test_falsifiable_card_contract`: `LifecycleGlobSelectorSweepTests`; `tests.test_gate_reader_scope_contract`: `MisdeclaredCorpusSweepTests`; `tests.test_lifecycle_gate_dispatch`: `CycleStateHookTests`, `TargetedGateModuleSelectionTests`; `tests.test_concurrent_test_run`: `DiscoveryTests`, `TimingLogTests`; `tests.test_probe_runner`: `InProcessCommandLineTests`, `NodeTestInventoryTests`.
- [ ] The new tests compare exact values with `assertEqual`. Any text-presence assertion on `CLAUDE.md` declares `PROSE_CONTRACT_SUBJECT`, so `ProseAssertionSubjectTests.test_the_live_post_rule_assertion_set_is_clean` passes.
- [ ] `tests/test_lifecycle_path_census.py` declares no `gate_scope`; `tools.gate_depth.members_for_depth('full', root)` includes it. No card commit changes `references/gate-depth.md` or `tools/gate_depth.py`.
- [ ] `python3 -m ruff format --check tests/test_lifecycle_path_census.py` and `python3 -m ruff check tests/test_lifecycle_path_census.py` exit 0.
- [ ] Existing tests pass.
- [ ] New tests cover the change.
- [ ] Local gate block passes.

#### Edge cases
- A `NOT_LIFECYCLE` key whose reason is blank exempts nothing, and the test names it.
- A key whose function no longer holds a census site is stale, and the test names it.
- A module-level site keys as `path:<module>`.
- `f"HEAD:{ref}"` and `f":{ref}"` are object names; `f"verifier:{nonce}"` and `f"sha256:{digest}"` are not, and the census returns neither.
- Not testable inside the cycle, and why: whether a later consumer-reported defect of this class still lands is later evidence (the source's note under `## Expected effects`).

#### Test scenarios
- **Unit:** a temporary tree with `tools/a.py` holding `def f(c, p): return f"{c}:{p}"` returns `['tools/a.py:1']`; adding `tools/a.py:f` to the table returns `[]`; removing the site with the key kept is refused as stale.
- **Unit:** the owner with `def blob_at(root, commit, path: str)` returns `['tools/lifecycle_paths.py']`.
- **Integration:** `OP-03`'s reading prints nothing, and the census test passes, at the round's result commit.

#### Dependencies
- Blocked by: IMPL-1, IMPL-2, IMPL-3, IMPL-4, IMPL-5, IMPL-6, IMPL-7
- Blocks: nothing

## Execution plan

**Internal redispatch limit:** 1

Resolve runtime and workspace mode per `references/runtime-execution.md`. Compose by ownership and dependencies first, and split by tier/profile only when the launch call requires it. All waves remain inside this guide's initial `/start-impl` attempt and do not consume `delivery_round`. That attempt's fresh verify completes one round; a dirty exact repair starts the next one. Each agent owns its listed files, and no agent line carries a tier range.

Wave 1's one agent runs natively on Claude at `high`, because `X-10` keeps `high` with Claude. Waves 2 and 3 are delegated: their agents run through the Claude Workflow delegated pipeline on Codex Luna, the newest release the live catalogue offers, at its strongest accepted effort, under `docs/audits/operator-decisions-20261109-2150-x10-executor-act-16128.md#X-10`. They are `standard`, and their integrator and fix stages run at that tier. Agent 1 writes IMPL-1, then IMPL-2. IMPL-1's decision is answered before wave 1 is prepared. Each wave's integrated commit type-checks: `python3 -m mypy` exits 0 at every wave close. No commit lands between a wave's cut and its close.

### Guide execution wave 1 (sequential)
- **Agent 1 — Workstream A: owner and typed sinks** — IMPL-1, IMPL-2 — files: `tools/lifecycle_paths.py`, `tests/test_lifecycle_paths.py`, `tools/round_close.py`, `tools/context_packet.py`, `tools/outcome_measurement_recovery.py`, `tools/reader_adjudications.py`, `tools/implementation_authorship.py`, `tools/launch_preconditions.py`, `tools/protected_codex.py`, `tools/reader_dependencies.py`, `tools/report_preflight.py`, `tools/round_evidence.py`, `tools/wave_driver.py`, `tests/test_source_field_census.py`, `review-cycle/SKILL.md` — complexity: L — reasoning: high

### Guide execution wave 2 (parallel; after wave 1)
- Relation forced by: dependency — IMPL-3 to IMPL-7 require IMPL-1's types and conversions and IMPL-2's sinks, and they cannot share Agent 1, because `X-10` delegates `standard` and keeps `high` with Claude
- Relation forced by: file ownership — wave 1 rewrites `tools/round_close.py`, `tools/context_packet.py`, `tools/outcome_measurement_recovery.py`, `tools/reader_adjudications.py`, `tools/implementation_authorship.py`, `tools/launch_preconditions.py`, `tools/protected_codex.py`, `tools/report_preflight.py`, `tools/round_evidence.py` and `tools/wave_driver.py`, which wave 2 rewrites
- **Agent 2 — Workstream B: round_close cluster** — IMPL-3 — files: `tools/round_close.py`, `tools/global_gate_resumption.py`, `tools/observation_correction.py` — complexity: L — reasoning: standard
- **Agent 3 — Workstream C: wave_driver** — IMPL-4 — files: `tools/wave_driver.py` — complexity: M — reasoning: standard
- **Agent 4 — Workstream D: round_evidence** — IMPL-5 — files: `tools/round_evidence.py` — complexity: M — reasoning: standard
- **Agent 5 — Workstream E: readers and recovery** — IMPL-6 — files: `tools/context_packet.py`, `tools/inner_redispatch.py`, `tools/outcome_measurement_recovery.py`, `tools/reader_adjudications.py` — complexity: M — reasoning: standard
- **Agent 6 — Workstream F: protected and admission readers** — IMPL-7 — files: `tools/launch_preconditions.py`, `tools/protected_runtime_record.py`, `tools/report_preflight.py`, `tools/protected_codex.py`, `tools/terminal_recovery.py`, `tools/durable_projection.py`, `tools/implementation_authorship.py` — complexity: M — reasoning: standard

### Guide execution wave 3 (sequential; after wave 2)
- Relation forced by: records a measurement over another card's bytes — IMPL-8's census and `NOT_LIFECYCLE` table measure every `tools/*.py` byte IMPL-1 to IMPL-7 rewrite
- Relation forced by: dependency — IMPL-8 classifies the remainder IMPL-3 to IMPL-7 leave
- **Agent 7 — Workstream G: census and rule** — IMPL-8 — files: `CLAUDE.md`, `tests/test_lifecycle_path_census.py` — complexity: M — reasoning: standard

| Guide execution wave | Agents | Cards | Complexity | Reasoning | Start profile | Dependencies | Target repository | Fast lane | Wave lane | Full lane |
|---|---|---|---|---|---|---|---|---|---|---|
| 1 | 1 | 2 | L | high | default | none | `/Users/botmateusz/workspaces/claude/claude-skills-overhead-cuts` | `full — no shallower recall admission` | `full — no shallower recall admission` | `python3 tools/concurrent_test_run.py` |
| 2 | 5 | 5 | L | standard | default | wave 1 | `/Users/botmateusz/workspaces/claude/claude-skills-overhead-cuts` | `full — no shallower recall admission` | `full — no shallower recall admission` | `python3 tools/concurrent_test_run.py` |
| 3 | 1 | 1 | M | standard | default | wave 2 | `/Users/botmateusz/workspaces/claude/claude-skills-overhead-cuts` | `full — no shallower recall admission` | `full — no shallower recall admission` | `python3 tools/concurrent_test_run.py` |

Worker targeted commands are each card's own readings plus the tests that read its files. Run a test class or method by name. Never run the whole suite, and never run a module of several hundred seconds whole. Concretely:
- **After IMPL-1, in Agent 1:**
  - `OP-01`'s cell and lead L1, each in its own invocation; `python3 -m mypy` and the negative control;
  - the characterization and unit tests of `tests/test_lifecycle_paths.py`;
  - the readers and sweeps of its Definition of Done by class or test name;
  - the 12 `CHAIN_MATRIX` cells by name, one module per process;
  - `python3 -m ruff format --check` and `python3 -m ruff check` over its Python files.
- **After IMPL-2, in Agent 1:** `OP-02`'s cell and lead L2; the misuse and sink tests; `python3 -m mypy`; the misuse test once more on a disposable clone with `blob_at(path: str)`.
- **After IMPL-3 to IMPL-7, each in its own agent:** its lead, `OP-02`'s cell, `python3 -m mypy` and its negative control on a disposable clone; its named test modules by class; the `tools/` readers of IMPL-1's list; ruff over its files. The end-to-end cells run where the sandbox admits them; otherwise they are pending checks.
- **After IMPL-8, in Agent 7:** `OP-03`'s cell and lead L8; the census test and its self-tests; the two `E-16` controls on a disposable clone; the `CLAUDE.md` context one-liner for `CLAUDE.md` and `python3 tools/context_budget_rerecord.py check --root .`; the readers and sweeps of its Definition of Done by class or test name.
- **Not in a worker:**
  - the whole suite;
  - `tests.test_skill_behaviour`, `tests.test_runtime_execution_contract`, `tests.test_lightweight_contract`, `tests.test_version_consistency`, `tests.test_project_context_contract`, `tests.test_finding_guard` and `tests.test_lifecycle_gate_dispatch`, each whole;
  - `tests.test_delivery_flow_e2e*`, `tests.test_wave_driver*`, `tests.test_report_content_contract*`, `tests.test_round_evidence*`, `tests.test_round_close*` and `tests.test_review_cycle_phase_contract*`, each whole;
  - `python3 tools/context_budget_rerecord.py apply`, in any form;
  - `./install.sh`, any other repository, a real `claude` or `codex`, and any push or remote call.

  The whole-tree gate runs them.

Run every reading from the repository root under the skills-runtime venv interpreter first on `PATH`, with `PYTHONPATH` and `VIRTUAL_ENV` unset, as `scripts/env.sh` sets them. A test or probe that runs mypy uses `python3 -m mypy` with `--config-file pyproject.toml` and a temporary `--cache-dir`, never a cache in the repository. If a sandbox cannot run a check, it is a pending check, and the final close runs it.

Runs and integration:
- **Records root.** This package keeps its runs under the coordinator's evidence root `/Users/botmateusz/workspaces/claude/claude-skills/.plumbrule/tmp.noindex/evidence/c30-next-20261116`.
  - Every `prepare` and `close-round` passes `--records-root /Users/botmateusz/workspaces/claude/claude-skills/.plumbrule/tmp.noindex/evidence/c30-next-20261116/records.noindex`.
  - Wave 1's native `prepare` passes no executor choice. Waves 2 and 3's delegated `prepare` passes `--executor-choice docs/audits/operator-decisions-20261109-2150-x10-executor-act-16128.md#X-10 --cycle-invocation claude-code:04987605-2793-42c9-8947-388e1b544925 --orchestrator-runtime claude-code`. `## Open at planning` names the refusal under another session.
  - Run `tools/claude_models.py refresh` before `prepare`, `report-kit`, `launch-verify` and `launch-outcome`.
  - The root is closed once, with `evidence_retention.py close`, after this package reaches `cycle_complete` and its closing outcome is committed.
- **Before wave 1.** The coordinator records IMPL-1's decision (`## Open at planning`).
- **Wave 1.** The run `c30-ptc-w1` is prepared with `--cards IMPL-1,IMPL-2` and closed by `close-round 1 c30-ptc-w1`, under the integration owner `close-round` records. Its close checks `python3 -m mypy` exit 0 at the integrated commit.
- **Wave 2.** The delegated run `c30-ptc-w2` is prepared with `--cards IMPL-3,IMPL-4,IMPL-5,IMPL-6,IMPL-7` and closed by `close-round 2 c30-ptc-w2`. Its close checks `python3 -m mypy` exit 0 at the integrated commit; a red merge of individually green agents is a plan defect the integration owner reports, naming the signature that crossed cards.
  - If an integrator stage commits nothing, `close-round` refuses at the agent's capture step. The integration owner then commits the workstream's bytes through `--commit-index` and records it as a deviation.
  - If a Claude stage is interrupted, rerun the same prepared `launch.workflow.js`, the Workflow tool's resume of the same run.
- **Wave 3.** The delegated run `c30-ptc-w3` is prepared with `--cards IMPL-8` and closed by `close-round 3 c30-ptc-w3 --final`.
- **Context.** None is owed. The final close's `context` step prints `context budget: apply OK; 0 files changed`, and anything else stops the close for the coordinator.
- **Whole-tree gate.** The final close's `full-gate` is the round's integrated whole-tree run, once, at the round's final integration commit. It runs under the host gate lock on a quiet host (`## Open at planning`), with `/usr/local/opt/node@22/bin` first on `PATH`.
- **Final readings.** `close-round --final` runs the cards' readings in its clean clone:
  - IMPL-1: `OP-01`'s command and lead L1;
  - IMPL-2: `OP-02`'s command and lead L2;
  - IMPL-3 to IMPL-7: `OP-02`'s command and leads L3 to L7;
  - IMPL-8: `OP-03`'s command and lead L8.
- **Report kit.** Run this round's `round_close.py report-kit` from this repository at the round's final integration commit. Pass `--output-dir /Users/botmateusz/workspaces/claude/claude-skills/.plumbrule/tmp.noindex/evidence/c30-next-20261116/report-kit-ptc` and the run directories `records.noindex/c30-ptc-w1`, `records.noindex/c30-ptc-w2` and `records.noindex/c30-ptc-w3`. The report records every card's negative control line and the misuse test's seconds from the run of record.
- **Before the verifier.** With no wave, gate or protected owner in flight, the protected verifier launches: `launch-verify --model opus --effort high`, with the `--integration-path`/`--integration-repair` pairs the final close's handover carries. The verifier re-runs the negative controls in its own scratch clone, and may re-run `plan/probe_op01.py` and the leads, read-only.
- **Release step.** Under `G-162` and `G-175` the coordinator releases once, after every card is verified. `version.txt`, `CHANGELOG.md` and `CLAUDE.md`'s `- Version:` line change at the release, after `CLAUDE.md`'s readers run.
- **Closing outcome,** at the closing verification-chain head. The owner of `docs/audits/operator-findings-20261130-2340-lifecycle-path-types.md` re-runs `OP-01` to `OP-03`'s readings with their controls. Business-verify then reads the Goal doc's BC-1 to BC-7.

## Handoff
- Source: `docs/audits/operator-findings-20261130-2340-lifecycle-path-types.md`
- Scope: `docs/audits/operator-findings-20261130-2340-lifecycle-path-types.md#OP-01`, `docs/audits/operator-findings-20261130-2340-lifecycle-path-types.md#OP-02`, `docs/audits/operator-findings-20261130-2340-lifecycle-path-types.md#OP-03`
- State: `planned`
- Evidence: `uncommitted`; planned at `4f7e6ea158a0f2543dbb7c598e1b1505a73cb97d`, where every planning reading ran. Its staged gate and plan admission ran in a shared clone of it
- Next: `/start-impl docs/impl-guides/operator-findings-20261130-2340-lifecycle-path-types-impl-guide-20261130-2344.md`
