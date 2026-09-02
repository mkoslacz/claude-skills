*plumbrule v12.0.1*

# Implementation guide — stranded work recovery and plan integrity

**Toolkit version:** 12.0.1
**Source:** `docs/audits/operator-findings-20260823-2348-suite-speed-and-loop-guard.md`, `docs/audits/operator-findings-20260901-1043-flow-speed-gaps.md`, `docs/audits/operator-findings-20260901-1235-guide-header-enforcement.md`, `docs/audits/operator-findings-20260901-2238-lifecycle-artifact-naming.md`, `docs/audits/operator-findings-20260902-0734-replan-strands-dirty-cards.md`, `docs/audits/operator-findings-20260902-0830-plan-dry-run.md`, `docs/impl-guides/stranded-work-recovery-impl-guide-20260902-0849.md`
**Generated:** 2026-09-02 09:39:03 CEST
**Severity filter:** low
**Start profile:** default
**Target:** /Users/botmateusz/workspaces/claude/claude-skills
**Base commit:** `2762a9d`

## Why this guide replaces an earlier attempt

`docs/impl-guides/stranded-work-recovery-impl-guide-20260902-0849.md` carries the same seven cards and has zero attempted cards, so this is an ordinary second attempt — a new file linked to the first, never an edit of it. Only the execution plan changed. That attempt grouped cards **transitively** by shared files, so one agent inherited four unrelated subjects and fourteen files because three of them collided with each other; it also discarded the one genuine parallel opportunity in the set. Measured on the conflict graph: `IMPL-1` is disjoint from both `IMPL-4` and `IMPL-6`, while `IMPL-7` collides with all three. Colouring that graph instead of merging its components gives one card per agent, one coherent scope each, and one wave that really runs two agents at once.

## Why this guide exists

A verification left cards dirty *and* emitted target IVs. The contract routes an emitted IV through a replan, the replan moved the phase machine's single cursor, and nothing moves it back — 6 refusals close the route to a predecessor guide and 0 return the cursor. Three card identities on `docs/impl-guides/merged-review-v5-impl-guide-20260901-1244.md` are unreachable for good; their three source findings stayed open and are planned here under new IDs. The identities and their outcome history are the loss, and it is real.

Two of those three were already partly delivered and the cards record that rather than re-planning it: the gate-depth contract exists but no gate point selects a declared depth and its recall admission has never been run; the card template gained a baseline field nothing reads; and the guide-header wiring is done, so its card is a re-measurement. Four further cards close the classes this session exposed rather than its instances.

## The round this guide expects, including what happens after it

Waves run in order; each is implemented and integrated before the next begins. When every wave is done the guide takes one fresh independent `/impl-verify`, and only a clean cumulative verification permits `/outcome-review` — `merge-reviews/SKILL.md` states that bar, and a verification that emits an `IV-nn` has not met it.

**`/outcome-review` closes nothing.** It measures whether a closed finding's effect landed, and where it did not it emits an `EFF-nn`, which is new open work. An emitted `EFF-nn` **replaces only its own branch**: it takes its own replacement guide off its outcome report and enters the phase machine's `effect_queue` as its own `current_effect_source`. It does **not** join a wave of this guide, and planning it as one would be the same category error as planning a target IV as a same-guide repair.

That is why `IMPL-4` sits in wave 4 rather than last. An `EFF-nn` replan moves the cursor exactly as an IV replan does, so the first outcome review after this guide is the next place work could be stranded. With `IMPL-4` already in the tree the replan states its ordering constraint instead of silently abandoning whatever is still dirty.

---

### IMPL-1: Run the gate-depth recall admission and make an agent gate select a declared depth

**Source:** `docs/audits/operator-findings-20260823-2348-suite-speed-and-loop-guard.md#OP-11`
**Severity/Priority:** medium
**Wave:** 4
**Workstream:** D — gate depth admission
**Reasoning tier:** high
**Requires:** isolated workspace — every seeded arm mutates tracked source, so each runs in a managed mutation probe (`references/scratch_workspace.py`), which is macOS-only per `references/review-lifecycle.md#managed-mutation-probe-worktrees`
**Test baseline:** 1,920 tests, `python3 -c "import unittest;print(unittest.defaultTestLoader.discover('tests',top_level_dir='.').countTestCases())"`, measured at `46df1e9`; the whole-tree gate command is `python3 tools/concurrent_test_run.py`, whose `--depth` defaults to `full`

#### Context

Half of this finding is already delivered and must not be re-planned. `references/gate-depth.md` and `tools/gate_depth.py` exist and carry the three depth names, the fail-closed membership rule, the recall admission gate and the flaky demotion floor; `tools/concurrent_test_run.py:240` takes `--depth` defaulting to `full`; `references/worker-execution-protocol.md:156-158` and `start-impl/SKILL.md:223-224` cite the depths at the two gate points. The declaration half of the observable therefore moved from 0 members carrying a declared depth to 30 of the 83-member whole-repository universe — 18 at `fast`, 12 at `wave`, the remaining 17 Python modules and all 36 Node suites `full` by fail-closed default.

What has not landed is the half the finding's observable actually reads. Three measured gaps:

1. **No seeded-defect recall comparison exists anywhere in the tree.** The contract forbids any gate point defaulting shallower than `full` until one shows the candidate caught every defect `full` caught. The 2026-09-01 verification of the card that shipped the contract recorded exactly this and marked it `partial`; the only trace of the obligation in that round's evidence is one card-walk cell reading `cited, not covered`.
2. **Consequently no gate point runs a declared depth.** `--depth` occurs at three source sites in the whole tree: the runner's own argument and two lines inside `tests/test_gate_depth.py`. Every real gate passes `full` or nothing. The instruction a wave worker actually follows — `references/worker-execution-protocol.md:150-151`, "runs only what its own modules and declared file scope reach" — is a file-scope rule, a different selection principle from the declaration, and it reads nothing from `tools/gate_depth.py`. So an implementation agent's gate before it may report a card is still the whole 1,920-test suite or an ad-hoc scope subset, and the finding's observable has not moved at all.
3. **The shipped declaration asserts a measurement that is not in the tree.** `tools/gate_depth.py:22-24` states the memberships "are the quiet-machine profile's measured low-cost and middle-cost groups"; no per-module quiet-machine timing table exists in any tracked file. The claim in shipped code is currently unbacked.

Two structural facts make the outcome of the comparison predictable and are the reason this card plans the repair alongside the run. `fast` and `wave` are **disjoint**, not nested: 18 modules and 12 modules, intersection 0, `fast ⊄ wave`. An orchestrator running `--depth wave` at a wave boundary would therefore skip every module the worker's own gate ran, and would run 263 tests where `fast` runs 273. And `node_suites_for_depth` returns nothing below `full`, so neither shallow candidate is the whole-repository selection the finding requires — the finding names that miss explicitly ("a card scoped to one language has twice reddened the other's contract tests").

Planning the shallower selection without running the comparison would be planning a contract breach, so the recall run is the body of this card, not a follow-up.

#### Reading at guide time

Copied verbatim from `docs/audits/operator-findings-20260823-2348-suite-speed-and-loop-guard.md` `## Expected effects`, row `#OP-11`:

- **Read how:** `python3 -c "import unittest;print(unittest.defaultTestLoader.discover('tests',top_level_dir='.').countTestCases())"`
- **Value at emission:** 1,750 tests run per agent gate, 0 carrying a declared depth

Re-run at guide time, at `46df1e9`, clean tree — these are guide-time readings, not the emission value:

- Same command, guide-time value: **1920**. The count grew from 1,750; the number an agent's gate runs before it may report a card is unchanged in kind, because no gate point selects anything but `full`.
- Membership, `python3 -c "import sys,pathlib;sys.path.insert(0,'.');from tools.gate_depth import modules_for_depth,discover_node_suites;r=pathlib.Path('.');f=set(modules_for_depth('fast',r));w=set(modules_for_depth('wave',r));u=set(modules_for_depth('full',r));print(len(f),len(w),len(u),len(discover_node_suites(r)),len(f&w),f<=w)"` → `18 12 47 36 0 False` (fast 18, wave 12, Python universe 47, Node suites 36, intersection 0, `fast ⊆ wave` false).
- Tests per selection, `python3 -c "import sys,pathlib,unittest;sys.path.insert(0,'.');from tools.gate_depth import modules_for_depth;r=pathlib.Path('.');l=unittest.defaultTestLoader;print({d:sum(l.loadTestsFromName(m).countTestCases() for m in modules_for_depth(d,r)) for d in ('fast','wave','full')})"` → `{'fast': 273, 'wave': 263, 'full': 1920}`.
- Call sites, `grep -rn -- "--depth" tools references tests */SKILL.md` → three lines: `tools/concurrent_test_run.py:240` (the default), `tests/test_gate_depth.py:136`, `tests/test_gate_depth.py:146`. No skill, reference or gate point selects a shallower depth.
- Budget headroom for the files this card edits: `wc -c start-impl/SKILL.md` → `29033` against the 33,000 B target; the binding context-budget family for `start-impl/SKILL.md`, `references/worker-execution-protocol.md` and `references/gate-depth.md` is `delivery` with 10,767 B of headroom, derived live with the command in `CLAUDE.md` `## Gotchas`.
- Pre-existing red, so it is not mistaken for this card's regression: `python3 -m unittest tests.test_skill_behaviour.ContextCostTests` → `Ran 25 tests`, `FAILED (failures=10)`, all context-budget drift (e.g. `memory's live invocation maximum is 76359 B … records 76195 B`). `python3 tools/skill_payload_budget.py` exits `0`.

#### What to do

1. **Derive the quiet-machine budget the declaration already claims.** Time each of the 47 discovered Python modules once on an idle machine and record module, wall seconds, the idleness evidence and the measurement commit as a table in this round's implementation report. Then either keep the comment at `tools/gate_depth.py:22-24` because the table now backs it, or rewrite it to state what actually assigned the 30 shallow members. Cost admits nothing on its own — this step buys truthfulness of a shipped claim, not a depth.
2. **Build the seeded-defect corpus.** One row per seeded defect, each a single-line mutation of a tracked source file that a real card could plausibly introduce — never a syntax error. Span the repository the way a worker's card does: at least one seed in `references/*.py`, one in `tools/*.py`, one in an obligation the Markdown gate readers check, and at least one on the Node surface under `design-prototype/tools/`.
3. **Run the comparison per gate point, not once for the repository.** Control is `full`. The wave-worker candidate is whatever selection the protocol would tell a worker to run; the wave-boundary candidate is `python3 tools/concurrent_test_run.py --depth wave`. For every seed record which arm reddened and the exact assertion name in each. Run all arms inside managed probes pinned to the full SHA with restore verified after each arm. Follow the pattern in the falsifiability probe table of `docs/impl-guides/merged-review-v5-impl-guide-20260901-1244-verify-report-20260901-1551.md` and the spec fields of `tools/probe_runner.py` (`probe_id`, `target_path`, `payload_old`, `payload_new`, `command`) — the same shape the verification already used against `tools/gate_depth.py`.
4. **Repair the two causes the comparison exposes, then re-run the affected arm once.** Make the shallow selections cumulative so `modules_for_depth("wave")` returns `fast ∪ wave`; and decide the Node arm explicitly — either declare Node members at a shallow depth and re-run, or record that no shallow candidate is a whole-repository selection. Bound this to one re-run per gate point; if a miss survives it, that gate point keeps `full` and the report says why.
5. **Apply the verdict fail-closed.** A gate point moves shallower only where its table shows zero defects caught by `full` and missed by the candidate. Where it moves, replace the unrunnable scope sentence with the exact command at `references/worker-execution-protocol.md:150-155` and `start-impl/SKILL.md:223-224`, and record the new value of the finding's own reading. Where it does not, leave `full` and name the missed defect and the module that caught it. Independent verification stays `full`; do not touch `impl-verify/SKILL.md:157`.
6. **Store no verdict.** `references/gate-depth.md` gains at most a pointer to where the admission evidence lives. `tools/gate_depth.py` keeps reading nothing but its declaration — no admission record, cache, or gate-outcome store.

#### Scope
- Files: `tools/gate_depth.py`, `references/gate-depth.md`, `references/worker-execution-protocol.md`, `start-impl/SKILL.md`, `tests/test_gate_depth.py`
- New files: none
- Dependencies: none

#### Definition of Done
- [ ] This round's implementation report carries a recall table with one row per seeded defect: target path, `old`→`new`, the candidate command, the `full` command, each arm's red/green result and the asserting test name.
- [ ] It also carries the quiet-machine per-module timing table with its idleness evidence and measurement commit, and `tools/gate_depth.py`'s membership comment either cites it or no longer claims a measurement.
- [ ] Every gate point whose table shows one or more defects caught by `full` and missed by the candidate still defaults to `full`, and the report names each missed defect and the module that caught it.
- [ ] A gate point's default is shallower only where its table shows zero misses; where that happened, `references/worker-execution-protocol.md` item 6 and `start-impl/SKILL.md`'s wave step name a runnable `python3 tools/concurrent_test_run.py --depth <name>` instead of a scope description.
- [ ] The finding's own reading is re-run and recorded with the number of tests an agent's wave gate now runs and how many carry a declared depth.
- [ ] `modules_for_depth("wave", root)` contains every member of `modules_for_depth("fast", root)`, or the report records the measured reason a wave-boundary gate legitimately skips them.
- [ ] `tools/gate_depth.py` contains no code path that reads or writes a stored gate outcome, and no new file records an admission verdict the reader consumes.
- [ ] `python3 tools/skill_payload_budget.py` exits 0 and no skill moves from `ok` to `over-target`.
- [ ] The round's own report is staged (`git add`) before the seven Markdown gate reader modules that `grep -l tracked_markdown_records tests/*.py` names are run, and they are run once staged.
- [ ] `python3 references/finding_guard.py check --root . --base HEAD` exits 0; existing tests pass; new tests cover the change; linting passes.

#### Edge cases
- A candidate depth carrying zero Node members is refused at any gate point whose corpus contains a Node-side seeded defect, and the refusal row names both the defect and the Node suite that caught it under `full`. Never admitted on the Python arm alone.
- If the Node arm cannot execute on the host, every gate point stays `full` and the report records `refused — Node arm unavailable`; an unrunnable arm is a refusal, never an absence of evidence.
- `modules_for_depth("wave", ROOT)` not containing every member of `modules_for_depth("fast", ROOT)` produces at least one miss row in the wave-boundary table; after the cumulative repair that cause produces zero rows.
- A seeded defect that `full` itself does not catch is excluded from the recall denominator and recorded as a coverage-gap row; a candidate never earns parity from a defect nothing caught.
- A probe row whose restore is not verified byte-identical to the pinned SHA is void and re-run, not counted as a pass.
- Re-running the whole comparison on the unchanged tree yields the same per-gate-point verdict; no cache, admission record or routing state is created, so a second run reads exactly what the first read.
- The `ContextCostTests` failures are red before this card starts (10 at `46df1e9`, all context-budget drift, repair already planned elsewhere). This card widens nothing: if its edits move a binding family maximum, the report states the byte delta rather than leaving it inside that known drift.
- `#### Scope > Files` includes **none** of the seven Markdown gate reader modules (`test_falsifiable_card_contract`, `test_goal_loop_contract`, `test_finding_guard`, `test_review_cycle_change_brief_contract`, `test_lightweight_contract`, `test_report_content_contract`, `test_runtime_execution_contract`), so no edit here can redden a reader from its own module. The staged-report rerun in the DoD is still owed, because those readers consume `git ls-files` and this round's report is an input to them the moment it is staged — measuring before it exists on disk would let a defect inside the report itself ship.
- A sibling card in this guide adding a test module does not disturb these tables: an undeclared module resolves to `full` by fail-closed default. The membership reading is re-run after integration to confirm that, rather than assumed.

#### Test scenarios
- **Unit:** `modules_for_depth("wave", ROOT) ⊇ modules_for_depth("fast", ROOT)` — false on the current tree (18 and 12, intersection 0), true only after the cumulative repair; and `node_suites_for_depth("wave", ROOT) == []` asserted together with the sentence in `references/gate-depth.md` that a shallow depth is therefore not a whole-repository selection, so deleting that sentence reddens the test.
- **Unit:** a test reads the admitted depth named at each gate point in `references/worker-execution-protocol.md` and `start-impl/SKILL.md` and fails when a name shallower than `full` appears at a gate point the recorded recall table does not show as zero-miss; editing either file to a shallower name without a matching table row reddens it.
- **Integration:** for each row of the recorded recall table, re-seeding that mutation in a fresh managed probe at the pinned SHA reproduces the same red/green pair for the candidate and `full` commands, and the asserting test named in the row is the one that fails.
- **Integration:** `python3 tools/concurrent_test_run.py --depth <admitted name>` exits 0 on the clean tree, every executed module writes its own named shard so `missing_shards` stays empty, and it selects strictly fewer modules than `--depth full`.
- Not testable, and why: the quiet-machine timing table is a host measurement, not an invariant — a test asserting seconds would be flaky by construction on shared hardware. It is checked by its presence, its named measurement commit and its idleness evidence in the report, and re-derived rather than trusted, per the contract's own "budgets are re-derived on a quiet machine".

#### Dependencies
- Blocked by: none
- Blocks: nothing

### IMPL-2: Give the recorded test baseline a reader, and a live-wins rule when it disagrees

**Source:** `docs/audits/operator-findings-20260901-1043-flow-speed-gaps.md#OP-03`
**Severity/Priority:** medium
**Workstream:** B — Delivery baseline reuse
**Wave:** 2
**Reasoning tier:** standard
**Test baseline:** `python3 tools/concurrent_test_run.py` → `Ran 1920 tests in 244.8s across 47 modules (2 failed)`, recorded at `b2551e6` (carried verbatim from `docs/impl-guides/merged-review-v5-impl-guide-20260901-1244-verify-report-20260901-1551-impl-guide-20260901-1813-verify-report-20260901-2152-impl-guide-20260901-2232.md:30`); the two red modules are `tests.test_skill_behaviour` (owned by `docs/audits/operator-findings-20260831-1449-tests-review-and-delegated-execution.md#OP-01`) and `tests.test_dependency_contract` (`…-1043-flow-speed-gaps.md#OP-06`). Planning was read-only and re-measured neither lane. `b2551e6..46df1e9` is four commits touching `docs/` only — which is **not** grounds to carry the count forward, because `tracked_markdown_records()` makes `docs/` a live input to the Markdown gate readers. Re-measure at the attempt's starting HEAD before the first edit and treat that reading, not this row, as the baseline. This row is itself an instance of the mismatch class the card defines (`commit unreachable`).

#### Context

`impl-guide/SKILL.md`'s card template carries `**Test baseline:** {recorded whole-tree suite count, exact command, and commit measured at …}` and `start-impl/SKILL.md`'s `## BEFORE YOU START` step 4 already drops the unconditional pre-run in its favour. The writer half is therefore in place: at guide time the reading returns `card_baseline_fields` 1 (was 0) and `suite_run_orders` 3 (was 4).

`baseline_read_sites` is still 0. Two separate reasons, and both are real work:

1. **Nothing downstream of step 4 consumes the value.** `start-impl/SKILL.md:223` ("Run the full test suite to catch cross-workstream issues") and `references/worker-execution-protocol.md:151-153` (the integrator's one whole-suite run, and the fresh-verify clause "full test suite, the full quality-gate block") are all *after*-runs. Each needs a before-side to be a comparison at all, and none of them is told where that before-side comes from. The one place a before-value is written, `start-impl/SKILL.md:337` `- **Baseline tests:** {count before}`, is still 1 writer and 0 readers.
2. **Step 4's own wording is invisible to the observable, and its rule is incomplete.** It says "Read each selected card's recorded **Test baseline** … and record it as the comparison point" and stops there. It never says under what conditions the recorded number is allowed to *be* the comparison point. A baseline measured at commit `X` and read at an unrelated HEAD would be adopted silently, so a regression that arrived between `X` and HEAD is either attributed to this round's cards or hidden by them. That is strictly worse than the re-derivation the field replaced: re-deriving is wasteful, a silently stale override is wrong.

This card writes the reading half and the admission rule that makes reading safe.

#### Reading at guide time

`Read how` (verbatim from the source's `## Expected effects` row for this ref):

`python3 -c 'import re,pathlib;F=["impl-guide/SKILL.md","start-impl/SKILL.md","references/worker-execution-protocol.md"];N=lambda p:re.sub(r"\s+"," ",pathlib.Path(p).read_text());R=re.compile(chr(124).join(["Run the existing tests","Run the full test suite","the integrator runs that once","full test suite, the full quality-gate block"]));D=re.compile(chr(124).join(["recorded (?:test )?baseline","baseline recorded","(?:read#reuse#inherit#cite)[a-z]* the [a-z ]*baseline"]).replace("#",chr(124)),re.I);B=pathlib.Path(F[0]).read_text().split("## IMPLEMENTATION CARD FORMAT")[1].split(chr(96)*3)[1];C=re.findall(r"(?m)^\*\*([^*]+):\*\*",B);print({"suite_run_orders":sum(len(R.findall(N(f))) for f in F),"baseline_read_sites":sum(len(D.findall(N(f))) for f in F),"card_fields":len(C),"card_baseline_fields":len([x for x in C if re.search("baseline",x,re.I)]),"impl_report_baseline_write_cells":len(re.findall(r"(?m)^- \*\*Baseline[^*]*:\*\*",pathlib.Path(F[1]).read_text()))})' , run from the repository root`

`Value at emission` (verbatim):

`{'suite_run_orders': 4, 'baseline_read_sites': 0, 'card_fields': 8, 'card_baseline_fields': 0, 'impl_report_baseline_write_cells': 1} — exit 0, at `f83ebb8` with a clean tracked tree`

**Re-run at guide time** — the same command verbatim, from the repository root, at `46df1e9` with a clean tracked tree:

`{'suite_run_orders': 3, 'baseline_read_sites': 0, 'card_fields': 9, 'card_baseline_fields': 1, 'impl_report_baseline_write_cells': 1} — exit 0`

Two of the five cells moved since emission; `baseline_read_sites` did not.

#### What to do

1. **`start-impl/SKILL.md`, `## BEFORE YOU START` step 4 — add the admission rule.** Keep the two existing sentences byte-for-byte (`test_start_impl_reads_baselines_and_falls_back_for_legacy_guides` pins both, and the fallback for legacy guides is unchanged). Append, in wording that says "the recorded baseline":
   - The recorded baseline is admitted as the before-side **without a re-run** only when *both* hold: its exact command equals the whole-tree command this invocation would run, and its measurement commit is reachable from this attempt's starting HEAD (`git merge-base --is-ancestor {commit} HEAD`, exit 0).
   - If either fails, run the whole-tree command once at the starting HEAD and record **both** values with the mismatch class named — `command drift` or `commit unreachable`. The live value is the comparison point.
   - Invariant, stated as such: **a recorded baseline may only let a role skip a measurement; it never overrides one that was taken.** If a live run happens anyway and contradicts an admitted baseline, the live value still wins and the divergence goes to `## Deviations from plan` as a defect of the guide.
2. **`start-impl/SKILL.md`, wave-reconcile step 7 — name the before-side.** The full-suite run stays exactly as it is; add that its count is compared against the recorded baseline admitted in step 4, rather than against a separately derived before-value. Where no baseline was admitted, the before-side is recorded as unknown and never guessed.
3. **`start-impl/SKILL.md:337` — widen the placeholder only.** `- **Baseline tests:** {count before}` becomes a placeholder that asks for the admitted recorded baseline (count, exact command, measurement commit) or the live count with its mismatch class. The bolded key stays exactly `Baseline tests`.
4. **`references/worker-execution-protocol.md`, Step 4 item 6 — two different reads, said apart.** The integrator's one whole-suite run (`AFTER ALL CARDS`) reads the recorded baseline as its before-side under the same admission rule. The fresh `/impl-verify` reads it **only as a declared value to check its own result against** — its full suite and full quality-gate block still run whole, every time. Do not let an admitted baseline shorten the verification; that independence is the reason `suite_run_orders` must stay at 3.
5. **`tests/test_runtime_execution_contract.py` — pin each instruction** beside the existing baseline tests, including one assertion that runs the three regexes above over the three files and checks the counts.

Follow the pattern in: `tests/test_runtime_execution_contract.py:4987-5002` (`test_start_impl_reads_baselines_and_falls_back_for_legacy_guides`) — slice the named section out of the live `SKILL.md`, collapse whitespace, assert on the exact sentence.

#### Scope
- Files: `start-impl/SKILL.md`, `references/worker-execution-protocol.md`, `tests/test_runtime_execution_contract.py`
- New files: none
- Dependencies: none

#### Definition of Done
- [ ] `## BEFORE YOU START` step 4 keeps its two existing sentences unchanged and names exactly two admission conditions — command equality and reachability of the measurement commit from the starting HEAD — plus the "skip, never override" invariant.
- [ ] A non-admitted baseline forces one live run at the starting HEAD and requires both values and the mismatch class (`command drift` / `commit unreachable`) in the implementation report; an admitted baseline contradicted by a live run yields a `## Deviations from plan` entry with the live value winning.
- [ ] The wave-reconcile full-suite step names the admitted recorded baseline as its before-side, and the run itself is not removed or made conditional.
- [ ] `references/worker-execution-protocol.md` Step 4 item 6 has the integrator read the recorded baseline, and states that the fresh `/impl-verify` full run stays unconditional.
- [ ] The `## Summary` key stays exactly `Baseline tests`; only its placeholder changes; `tests/test_report_content_contract.py` is not edited.
- [ ] The `Read how` above, re-run verbatim from the repository root, returns `baseline_read_sites` ≥ 2, `suite_run_orders` 3, `card_fields` 9, `card_baseline_fields` 1, `impl_report_baseline_write_cells` 1, and the implementation report records the whole dict, not a summary of it.
- [ ] `python3 tools/skill_payload_budget.py` still reports `ok` for `start-impl`, and both edited files stay inside the `delivery` context-budget ceiling per the live derivation in `CLAUDE.md` `## Gotchas`.
- [ ] Existing tests pass, compared against the `**Test baseline:**` above under this card's own admission rule (that row is `commit unreachable`, so re-measure).
- [ ] New tests cover the change; the two existing baseline assertions still pass unmodified.
- [ ] `python3 -m ruff format --check .`, `python3 -m ruff check .` and `python3 -m mypy` pass. CI is independently red for a cause outside this card (`docs/audits/code-review-report-v15.md#CR-01`), so the local gate block is the check.

#### Edge cases
- **`tests/test_runtime_execution_contract.py` is one of the seven Markdown gate readers** that `grep -l tracked_markdown_records tests/*.py` names, and its `test_newest_tracked_guides_are_inside_the_composed_scope_and_match_template` judges *this round's own guide* once staged. So: make the edit, `git add` this guide and the implementation report by exact path, and only then run `python3 <resolved-toolkit>/tools/lifecycle_gate_dispatch.py --root <target-repository> --path <report> --execute`, which re-runs those readers over the staged tree. Measuring before staging reads a stale newest guide and passes vacuously. The claim: with the round's artifacts staged, the sweep validates this guide against the live execution-plan template and passes.
- A recorded baseline whose measurement commit is unreachable from the starting HEAD is **not** admitted, and the report carries both values — falsified if a run adopts a recorded count while its `git merge-base --is-ancestor` check exits non-zero.
- **A docs-only interval is not an admission ground.** The instruction names exactly two conditions and no diff-content exemption; a "the diff touches no code" escape hatch would be wrong here because `tracked_markdown_records()` makes `docs/` a live input to content gates. Falsified if a third, content-based condition appears in the text.
- `suite_run_orders` stays 3 after this card. The three remaining sites are all after-runs — the very measurements the baseline is the before-side of — so lowering the count further removes measurement, not duplication. Falsified if the count moves in either direction.
- `impl_report_baseline_write_cells` stays 1: this card adds a reader, not a second writer. Falsified by any new `- **Baseline…:**` cell in `start-impl/SKILL.md`.
- `card_fields` stays 9 and `card_baseline_fields` stays 1, because `impl-guide/SKILL.md` is outside this card's scope. Falsified if the card template gains or loses a metadata field.
- Not testable, and why: whether a *future* planner's recorded number is actually what the command returns at the commit it names cannot be checked from the plan — no artifact holds both. The live-wins invariant is the compensating control: it converts a wrong recorded value into a reported divergence instead of a silent override, and that invariant's presence is what the tests pin.

#### Test scenarios
- **Unit:** slice `## BEFORE YOU START` out of the live `start-impl/SKILL.md`, collapse whitespace, and assert it contains both admission conditions and the "skip … never override" invariant; rewriting the invariant to let a recorded baseline replace a taken measurement fails the assertion. A second unit test asserts the wave-reconcile step names the recorded baseline as its before-side, and a third asserts `references/worker-execution-protocol.md` item 6 both reads the baseline and keeps the fresh verification's full run unconditional; reverting either prose edit fails its own test.
- **Unit:** re-implement the finding's three regexes over the three named files and assert `baseline_read_sites >= 2`, `suite_run_orders == 3`, `card_fields == 9`, `card_baseline_fields == 1`, `impl_report_baseline_write_cells == 1`. Deleting one prose edit drops the first below 2; deleting a suite-run site to game the count fails the second.
- **Integration:** with this guide and the implementation report staged, `tools/lifecycle_gate_dispatch.py --path <report> --execute` runs the Markdown gate readers including the edited module, and the newest-tracked-guide sweep validates this guide against the live execution-plan template; a guide missing a lane cell fails that sweep and names the guide path.

#### Dependencies
- Blocked by: none
- Blocks: nothing

### IMPL-3: Confirm the guide-header sweep is wired, and make its corpus see a guide staged for its own commit

**Source:** `docs/audits/operator-findings-20260901-1235-guide-header-enforcement.md#OP-01`
**Severity/Priority:** medium
**Workstream:** C — guide-header gate scoping
**Wave:** 3
**Reasoning tier:** standard
**Test baseline:** `Ran 1920 tests in 244.8s across 47 modules (2 failed)` — `python3 tools/concurrent_test_run.py` with Node 22 on PATH, measured at `b2551e6f2b1931806a6fe9eaf13df2db79829ce1` and recorded in `docs/impl-guides/merged-review-v5-impl-guide-20260901-1244-verify-report-20260901-1551-impl-guide-20260901-1813-verify-report-20260901-2152.md`. The two red modules are pre-existing and outside this card: `tests.test_skill_behaviour` (context-budget drift, owned by `docs/audits/operator-findings-20260831-1449-tests-review-and-delegated-execution.md#OP-01`) and `tests.test_dependency_contract` (host toolchain pins, owned by `docs/audits/operator-findings-20260901-1043-flow-speed-gaps.md#OP-06`). `git diff --name-only b2551e6..HEAD` returns four paths, all under `docs/`, and no source or test file — so the figure still holds at the planning HEAD `46df1e9`. Planning ran read-only and re-measured nothing; re-measure before the first edit and treat that reading, not this row, as the baseline.

#### Context

**The substance this finding asked for is already delivered, and it was delivered on other findings' lineages — read the green reading as their work, not this card's.** The sweep landed as `05d2987` (`feat: enforce tracked guide headers [IMPL-77]`), was immediately parked by `4274a0c` (`fix: park the guide corpus sweep until it has a baseline [IV-01]`) because the existing corpus was not clean, and was unparked with its per-guide ceiling by `076a2db` (`feat: enforce guide baseline and newest plan anchor [IMPL-78, IMPL-79]`) — `IMPL-78`/`IMPL-79` are cards on `…-impl-guide-20260901-1813.md`, sourced from `…-verify-report-20260901-1551.md#IV-01` and `#IV-02`, not from `OP-01`. A verifier must not credit any of that to this card.

What exists at `46df1e9`: `RuntimeExecutionContractTests.test_every_post_rule_guide_satisfies_header_contract` is the one call site that feeds a tracked guide's own bytes to `guide_card_plan_assignments`. Its corpus is `tracked_guides_added_after(GUIDE_START_PROFILE_BOUNDARY_COMMIT, additions)` (`f2ee32e`), and `tests/fixtures/runtime-execution/guide-plan-defect-baseline.json` holds each already-defective guide's defect strings as a multiplicity ceiling read by `guide_plan_baseline_failures`. The module is the `markdown-runtime-reader` gate: `GateId.RUNTIME_READER` in `references/finding_guard.py` maps to `(_PYTHON, "-m", "unittest", "tests.test_runtime_execution_contract")` in `tools/lifecycle_gate_dispatch.py`, and `_ROLE_GATES[StagedRole.GUIDE_PACKAGE]` dispatches it. So a defective guide *does* now fail the same `guide-goal-plan` gate `OP-01` measured passing.

One thing genuinely remains, and it is the half `OP-01`'s own Outcome clause names — "before immutability closes over it". The staged-role planner reads the index (`git status --porcelain=v1 -z`), so staging a new guide selects `guide-goal-plan` and dispatches this reader. But the reader's corpus comes from `tracked_guide_additions()`, which is `git log --diff-filter=A --format=%H --name-only -z -- docs/impl-guides` — commit history only. A guide staged for its own commit appears in no commit, so it is not a subject; it becomes one on the *next* gate run, after it is committed and immutable. That ordering is a wedge, not a one-commit delay: an immutable guide cannot be edited to remove the defect, and it cannot be baselined either, because `guide_plan_baseline_fixture_errors` requires each fixture key's adding commit to be reachable from `measured_at_commit`, which `test_every_post_rule_guide_satisfies_header_contract` pins by equality to `GUIDE_PLAN_BASELINE_MEASURED_AT_COMMIT` (`7caa24a1df736bde07e37f52c1731486a9e38a2a`). The same module already carries the correct pattern for exactly this class, with a docstring stating the reason — `test_a_probe_table_written_since_head_carries_the_documented_columns` takes its subjects from `git diff --diff-filter=A HEAD` and `git ls-files --others`, "because those are the ones still editable when the gate runs".

Two of the three items this card was asked to consider are already covered and are **not** replanned here: the baseline cannot be silently widened (`test_guide_plan_baseline_fixture_guard_rejects_scope_and_ancestry_drift`, the pinned `measured_at_commit` equality, and `_json_object_without_duplicate_keys`), and a guide outside the baseline fails on any defect (`guide_plan_baseline_failures("g.md", ["a"], [])` returning one failure, asserted in `test_guide_plan_baseline_comparator_counts_multiplicity`).

#### Reading at guide time

`Read how`, copied verbatim from the source's `## Expected effects` row for this ref:

`python3 -c "import ast,re;P=chr(124);FN={'guide_card_plan_assignments','implementation_card_assignments','execution_plan_assignments'};S=re.compile(P.join(['read_text','ls-files','tracked_','iterdir','rglob','open\\(']));t=open('tests/test_runtime_execution_contract.py',encoding='utf-8').read();c=[n for n in ast.walk(ast.parse(t)) if isinstance(n,ast.Call) and isinstance(n.func,ast.Name) and n.func.id in FN and n.args];print({'checker_call_sites':len(c),'call_sites_reading_a_tracked_guide':sum(1 for n in c if S.search(ast.unparse(n.args[0])))})"`

`Value at emission`: `{'checker_call_sites': 14, 'call_sites_reading_a_tracked_guide': 0}`

**Additional guide-time reading — not the emission value.** Same command, re-run read-only at `46df1e9`, exit `0`: `{'checker_call_sites': 16, 'call_sites_reading_a_tracked_guide': 1}`. It prints one `SyntaxWarning: "\(" is an invalid escape sequence` to stderr and still exits `0`; that warning is the cell as written and is not a failure. The decisive axis moved `0 → 1`. Corroborating figures computed at the same commit, also read-only: the post-`f2ee32e` corpus is 40 guides, 23 carry at least one defect and all 23 are baseline keys, 17 are clean, and `trimmed_guide_plan_baseline` reports no stale ceiling — the baseline is exactly tight. The only live `guide has no single mandatory Start profile` defect is on `docs/impl-guides/merged-review-v5-impl-guide-20260901-1151.md`, the guide `OP-01` was written about, grandfathered at its recorded ceiling. `python3 -m unittest tests.test_runtime_execution_contract.RuntimeExecutionContractTests.<the five baseline tests>` and `…ExecutionPlanTierTests` are green at this commit (5 tests and 28 tests, both `OK`).

#### What to do

1. In `tests/test_runtime_execution_contract.py`, widen the guide-header sweep's subject derivation so a guide-shaped path **staged as new in the index** is a subject alongside the commit-history additions. Take the staged half from the index (the `A` records of `git status --porcelain=v1 -z`, or `git diff --diff-filter=A --name-only -z HEAD --`), filter it through `GUIDE_BASENAME` exactly as `tracked_guide_additions` does, and give a staged subject no adding commit. Follow the pattern already in this module: `test_a_probe_table_written_since_head_carries_the_documented_columns`.
2. Deliberately exclude untracked, unstaged paths — narrower than that precedent, for the stated reason that "staged" is what is about to become immutable while an unstaged draft is not. Record the divergence in the derivation's docstring so a later reader does not "fix" it back.
3. Keep the change in one derivation so `newest_tracked_guides` inherits it and `ExecutionPlanTierTests.test_newest_tracked_guides_are_inside_the_composed_scope_and_match_template` also sees a staged-new guide, rather than adding a second subject source.
4. Leave `guide_plan_baseline_fixture_errors` refusing a staged path as a fixture key — a staged subject has no adding commit, so it must report `has no adding commit`, and the pinned `measured_at_commit` equality assertion stays untouched.
5. Update the one `CLAUDE.md` sentence that describes the sweep ("The post-boundary guide-plan sweep holds known defects in `tests/fixtures/runtime-execution/guide-plan-defect-baseline.json` as a per-guide ceiling…") so it names the staged-new scope. Do not restate the mechanism anywhere else.

#### Scope

- Files: `tests/test_runtime_execution_contract.py`, `CLAUDE.md`
- New files: none
- Dependencies: none
- `CLAUDE.md` is a commonly contended file. If another wave-1 card also edits it, the two cards belong in the same workstream rather than in parallel agents.

#### Definition of Done

- [ ] The implementation report re-runs the finding's `Read how` verbatim at the result commit, records its output, and names the single tracked-guide call site (`RuntimeExecutionContractTests.test_every_post_rule_guide_satisfies_header_contract`) — the number alone is not the evidence.
- [ ] The report records, computed at that same commit and not copied from this card, the in-scope corpus size, how many guides carry at least one defect, that every one of those is a baseline key, and whether any recorded ceiling is stale.
- [ ] The report states explicitly that the sweep and its baseline were delivered by `IMPL-77` on the earlier `OP-01` guide and by `IMPL-78`/`IMPL-79` on `…-verify-report-20260901-1551.md#IV-01`/`#IV-02`, so the green reading is not credited to this card.
- [ ] A guide-shaped path staged as new in the index is a subject of `test_every_post_rule_guide_satisfies_header_contract` with recorded ceiling `[]`, so any single defect in it fails the module.
- [ ] An untracked, unstaged guide-shaped path under `docs/impl-guides/` is **not** a subject, and the derivation's docstring says why this is narrower than the probe-table precedent in the same module.
- [ ] `newest_tracked_guides` reads the same widened derivation, so the execution-plan anchor test also sees a staged-new guide; no second subject source is introduced.
- [ ] `guide_plan_baseline_fixture_errors` still reports `has no adding commit` for a fixture key that is only staged, and `GUIDE_PLAN_BASELINE_MEASURED_AT_COMMIT` is unchanged.
- [ ] The `CLAUDE.md` sweep sentence names the staged-new scope; no other file restates it.
- [ ] `python3 -m unittest tests.test_runtime_execution_contract` exits `0` with this round's own artifacts staged (`git add` first), per CLAUDE.md's staged-gate rule.
- [ ] `python3 tools/concurrent_test_run.py` under Node 22, compared module by module against the recorded **Test baseline**, shows no module that passed at the baseline now failing; the two modules already red at the baseline are named and excluded.
- [ ] `python3 references/finding_guard.py check --root . --base HEAD`, `python3 -m ruff format --check .`, `python3 -m ruff check .` and `python3 -m mypy` all exit `0`. CI is red on every push for a cause outside this card (`docs/audits/code-review-report-v15.md#CR-01`), so the local block is the gate — assert its own exit codes, do not read a neighbouring command's.

#### Edge cases

- A guide-shaped path recorded `A` in `git status --porcelain=v1 -z` and present in no commit is a sweep subject whose ceiling is `[]`; removing its `**Start profile:**` row makes the module fail naming that path and `guide has no single mandatory Start profile`. Before this card, the same staging leaves the module green.
- An untracked, unstaged guide-shaped path under `docs/impl-guides/` leaves `tests.test_runtime_execution_contract` at exit `0`, however defective it is.
- A staged-but-uncommitted path named as a key in `guide-plan-defect-baseline.json` produces a `guide_plan_baseline_fixture_errors` entry containing that path and `has no adding commit`; it is never silently accepted as a ceiling.
- `tests/test_runtime_execution_contract.py` is one of the seven Markdown gate reader modules — it is `GateId.RUNTIME_READER`, and `_ROLE_GATES` dispatches it for `GUIDE_PACKAGE`, `IMPLEMENTATION` **and** `VERIFICATION`, so reddening it blocks this round from committing its own implementation and verification reports. The round avoids that on two stated grounds, both falsifiable: (a) `GUIDE_BASENAME` is `-impl-guide-(\d{8})-(\d{4})\.md$`, which matches no `-impl-report-` or `-verify-report-` basename, so the only Markdown this round stages is never a subject — rename a staged report to a guide basename and the module must fail; and (b) this guide is committed under the `guide-goal-plan` role before implementation starts, entering the committed corpus with a zero ceiling, so `guide_card_plan_assignments` over it must already return `[]` — if it does not, the module is red before the first edit and the card cannot proceed.
- Editing `CLAUDE.md` cannot move any context-budget family maximum: `invocation_files()` is a skill's `SKILL.md` plus its mandatory `references/` files and never `CLAUDE.md`. A `tests.test_skill_behaviour` context-budget failure appearing after this card is therefore attributable elsewhere, not here.

#### Test scenarios

- **Unit:** the widened subject derivation, given an index listing one `A` guide-shaped path and one `A` non-guide path, returns exactly the guide-shaped one and reports no adding commit for it. Returning both, or neither, fails.
- **Unit:** the same derivation, given an untracked guide-shaped path and an empty index, returns an empty subject set. Returning the path fails.
- **Unit:** `guide_plan_baseline_failures(record, ["guide has no single mandatory Start profile"] * 2, [])` returns two-multiplicity-aware failures naming `record`; a staged guide missing the row cannot pass on an absent ceiling.
- **Unit:** `guide_plan_baseline_fixture_errors` with a baseline key that is in scope but has no entry in the additions mapping returns an error containing that key and `has no adding commit`.
- **Integration (managed mutation probe, `references/scratch_workspace.py`, macOS-only):** in a detached exact-SHA worktree, write a copy of a currently-clean post-boundary guide under a new guide-shaped basename with its `**Start profile:**` row deleted, stage it, and run `python3 -m unittest tests.test_runtime_execution_contract`. It must exit non-zero with a message naming that path and `guide has no single mandatory Start profile`; restore and confirm exit `0`. Off Darwin the route refuses before allocation and the implementation report records that refusal rather than a substituted check.
- **Integration:** with the round's own report staged, `python3 -m unittest tests.test_runtime_execution_contract` exits `0` — the claim that a `-impl-report-` basename is not a sweep subject, measured rather than assumed.

#### Dependencies

- Blocked by: none
- Blocks: nothing

### IMPL-4: Refuse a target-IV replan while the parent guide still has dirty cards, and make repair-before-replan reachable

**Source:** `docs/audits/operator-findings-20260902-0734-replan-strands-dirty-cards.md#OP-01`
**Severity/Priority:** critical
**Workstream:** E — phase-contract replan ordering
**Wave:** 4
**Reasoning tier:** high
**Test baseline:** 1,920 tests collected by `python3 -c "import unittest;print(unittest.defaultTestLoader.discover('tests', top_level_dir='.').countTestCases())"` at `46df1e9`. Collection only: the whole-tree gate `python3 tools/concurrent_test_run.py` was **not** run in this read-only planning pass because it writes coverage shards into the repository; `/start-impl` measures the run count with that command.

#### Context

`references/review-cycle-phase-contract.py` is a deliberately single-cursor machine. `accept_target_iv_guide` (line 4166) ends in `_reset_for_replanned_guide` (line 3889, called at line 4448), which sets `current_guide` to the new guide and clears `latest_measured_outcomes`, `cumulative_outcomes`, `_latest_implementation`, `verification_chain_head`, `latest_implementation_report` and `repair_cards`. After that reset, `begin_implementation_attempt`'s guide precondition (line 3855) refuses any attempt on the predecessor with `EvidenceViolation("implementation attempt belongs to another guide")`, and the finding's reader measures 6 refusals closing the route back against 0 routes that return the cursor.

The finding says "repairing before replanning admits cleanly". Read at `46df1e9`, that ordering is **not reachable** inside the verification that produces both conditions: the string `an open target IV requires its replanned guide` occurs **4** times, and those four occurrences close the entire repair loop while any target IV is open — `begin_implementation_attempt` (3850), `required_implementation_cards` (4073), `accept_implementation` (4474), and `accept_verification` (4585). So a verification that leaves a card `partial`/`failed`/`blocked` *and* emits an `IV-nn` has exactly one admissible move, the replan, and the replan destroys the dirty cards' identities. A bare refusal on the replan side would therefore deadlock against those four guards rather than order them.

Shape (a) is chosen over shape (b), and (b) is rejected on the state the reset destroys, not on taste: returning a cursor to a predecessor would require retaining a per-guide snapshot of `cumulative_outcomes`, `latest_measured_outcomes`, `_latest_implementation` and the pointers the reset nulls — a second lifecycle state store and a guide stack, which `CLAUDE.md`'s phase-contract boundary forbids ("no generic ancestry list, artifact discovery, or second lifecycle state store"). (b) also leaves the loss silent unless (a)'s warning is added anyway. (a) is a refusal plus a re-gating of four existing conditions, and it makes the abandonment impossible instead of recoverable.

The forcing half of the current invariant survives the re-gating: `enter_outcome` (line ~4694) independently refuses with `outcome is blocked while a target IV remains open`, so no relaxation here lets a run reach `OUTCOME`/`SUCCESS` carrying an unplanned IV.

Nothing states the ordering where the replan is proposed. `impl-verify/SKILL.md` offers "Selective repair required" and "New target IV planning required" as unordered alternatives (lines 524-527); the ordering regex below matches **0** times in that file and **0** in `references/review-lifecycle.md`.

#### Reading at guide time

`Read how`, copied verbatim from the source report's `## Expected effects` row for `docs/audits/operator-findings-20260902-0734-replan-strands-dirty-cards.md#OP-01`:

`python3 -c "import re;P=chr(124);t=open('references/review-cycle-phase-contract.py',encoding='utf-8').read();s=re.compile(P.join([r'implementation attempt belongs to another guide',r'continuation resume guide must not reuse a predecessor artifact',r'every IV/EFF replan requires a new exact guide',r'every target IV replan card must belong to its proposed guide',r'continuation resume cards must belong to the exact resume guide']));b=re.compile(P.join([r'current_guide\s*=\s*(?:predecessor'+P+r'previous'+P+r'parent)',r'restore_previous_guide',r'reenter_guide',r'resume_predecessor']),re.I);print({'refusals_closing_the_route_back_to_a_predecessor_guide':len(s.findall(t)),'routes_returning_the_cursor_to_a_predecessor_guide':len(b.findall(t))})"`

`Value at emission` (verbatim): `{'refusals_closing_the_route_back_to_a_predecessor_guide': 6, 'routes_returning_the_cursor_to_a_predecessor_guide': 0}`

**Guide-time re-run**, kept separate from the emission value: re-executed at `46df1e9` on a clean tree, exit `0`, output `{'refusals_closing_the_route_back_to_a_predecessor_guide': 6, 'routes_returning_the_cursor_to_a_predecessor_guide': 0}` — unchanged since emission.

That reading is admissible and self-contained, but it does **not** discriminate the shape this card chooses: (a) adds a refusal at the replan boundary and deliberately adds no route back, and its message is none of the five strings the first regex names, so the reading is expected to still print `6 / 0` after delivery. This card's success is measured by the readings in `#### Definition of Done`, each of which carries the value read at `46df1e9`.

#### What to do

1. In `references/review-cycle-phase-contract.py`, add one private helper — `_dirty_target_cards()` — returning the subset of `self.target_cards` whose `self.cumulative_outcomes` value is in `REPAIRABLE_OUTCOMES` (line 84). Key it on `cumulative_outcomes`, not `latest_measured_outcomes`: the optimistic union is what decides whether a card is still open work, and a card ever `verified` carries its later downgrade through the mandatory `IV-nn` row instead.
2. In `accept_target_iv_guide`, refuse before `_reset_for_replanned_guide` is reached when that set is non-empty. Raise `TransitionViolation` whose message states the ordering (repair the dirty cards on the current guide first, then replan) and lists every dirty card ref sorted — the message is the warning that does not exist today.
3. Re-gate the four `if self.open_target_ivs:` conditions at lines 3850, 4073, 4474 and 4585 to `if self.open_target_ivs and not self._dirty_target_cards():`, and reword each message to say the replan is required once no target card is dirty. This makes repair-first reachable; without it, step 2 deadlocks. Leave `enter_outcome`'s independent refusal untouched.
4. In `accept_verification`, before `self.open_target_ivs = dict(target_open_ivs)` (line ~4671), refuse when a target IV that was open on entry is absent from the new evidence's `target_open_ivs`. Without this, the repair round admitted by step 3 can silently empty the IV set and lose the mandated replan — the mirror image of the loss this card closes.
5. Put the ordering rule in `references/review-lifecycle.md` beside the existing dirty-card/IV rules, and rewrite `impl-verify/SKILL.md`'s "New target IV planning required" bullet **in place** so it names repair-first and cites that reference. `impl-verify/SKILL.md` measures 32,998 B against `tools/skill_payload_budget.py`'s 33,000 B target with no `TARGET_EXEMPTIONS` entry, so the rewrite must be net ≤ 0 B; the reference file's binding context-budget family is `review` with 8,008 B of headroom.
6. Invert the two existing tests at `tests/test_review_cycle_phase_contract.py:3209` and `:3271` — they pin "target-IV must replan before repair" and are now wrong. Rewrite them to assert admission with a comment naming this card and `#OP-01`; do not delete them.

Follow the pattern in: the existing typed refusals in `accept_target_iv_guide` (message strings raised as `EvidenceViolation`/`ScopeViolation` with the offending refs sorted into the text), and `select_repair_cards` (line 2761) for reading outcomes against `REPAIRABLE_OUTCOMES`.

#### Scope
- Files: `references/review-cycle-phase-contract.py`, `references/review-lifecycle.md`, `impl-verify/SKILL.md`, `tests/test_review_cycle_phase_contract.py`
- New files: none
- Dependencies: none

#### Definition of Done
- [ ] `python3 -c "import re;t=open('references/review-cycle-phase-contract.py',encoding='utf-8').read();print({'dirty_gated_iv_guards':len(re.findall(r'self\.open_target_ivs and not self\._dirty_target_cards\(\)',t)),'helper_uses':len(re.findall(r'_dirty_target_cards\(',t))})"` prints `dirty_gated_iv_guards` 4 and `helper_uses` at least 5 (read at `46df1e9`: `{'dirty_gated_iv_guards': 0, 'helper_uses': 0}`).
- [ ] `python3 -c "import re;t=open('references/review-cycle-phase-contract.py',encoding='utf-8').read();s=t[t.index('def accept_target_iv_guide'):t.index('def accept_implementation')];print(len(re.findall(r'REPAIRABLE_OUTCOMES', s)))"` prints at least 1 (read at `46df1e9`: `0`).
- [ ] **The loss is visible at replan time:** the refusal raised by `accept_target_iv_guide` contains the exact ref of every dirty target card, asserted by a test that constructs two dirty cards and matches both refs in the message text.
- [ ] `python3 -c "import re;o=re.compile(r'repair[^\n]{0,90}before[^\n]{0,60}replan|replan[^\n]{0,90}after[^\n]{0,60}repair',re.I);print(sum(len(o.findall(open(p,encoding='utf-8').read())) for p in ('impl-verify/SKILL.md','references/review-lifecycle.md')))"` prints at least 2, with at least one match in each file (read at `46df1e9`: `0` and `0`).
- [ ] `wc -c impl-verify/SKILL.md` is at most 32998 and `python3 tools/skill_payload_budget.py` exits 0.
- [ ] A verification whose evidence omits a target IV that was open on entry is refused, and `self.open_target_ivs` is unchanged after the refusal.
- [ ] `tests/test_review_cycle_phase_contract.py:3209` and `:3271` are inverted, not deleted, and each carries a comment naming this card and `#OP-01`.
- [ ] `python3 tools/concurrent_test_run.py` is green and the four coverage floors in `CLAUDE.md` exit 0; `python3 references/finding_guard.py check --root . --base HEAD`, `python3 -m ruff format --check .`, `python3 -m ruff check .` and `python3 -m mypy` all exit 0. CI is independently red on every push (`docs/audits/code-review-report-v15.md#CR-01`), so the local block is the gate.

#### Edge cases
- A card `verified` in an earlier round and `partial` in the newest one does **not** refuse the replan: the optimistic union keeps its `cumulative_outcomes` value at `verified`, and its downgrade is already carried by the mandatory `IV-nn` row.
- `not checked` is an abstention and never makes a card dirty at the replan boundary.
- The new refusal can never leave the machine with no admissible move: `accept_verification` skips `NOT_CHECKED` outcomes when updating `latest_measured_outcomes`, so a card that is cumulatively repairable is always still present there and is always selected by `select_repair_cards` — every card the refusal names is selectable by the repair it demands.
- With an open target IV and zero dirty cards, `begin_implementation_attempt` still refuses: `required_implementation_cards` returns the empty set while `attempted_cards` must be non-empty, so the replan remains the only move and the IV cannot be skipped.
- Re-gating the four guards does not let a run reach `OUTCOME` or `SUCCESS` with an open IV — `enter_outcome`'s own refusal is untouched and still fires.
- `#### Scope > Files` contains **no** member of the Markdown gate readers that `grep -l tracked_markdown_records tests/*.py` names (`test_falsifiable_card_contract.py`, `test_review_cycle_change_brief_contract.py`, `test_goal_loop_contract.py`, `test_finding_guard.py`, `test_lightweight_contract.py`, `test_runtime_execution_contract.py`, `test_report_content_contract.py`, plus the uncollectable `contract_support.py`). The card does change tracked Markdown those readers consume, so the round stages its own implementation and verification reports with `git add` and re-runs those modules **once staged**: `tracked_markdown_records()` reads `git ls-files`, and `REPORT_ROLE_NAME` matches `-impl-report-` and `-verify-report-` alike, so a report measured before it reaches the index is invisible to the gate that would have caught a defect inside it.
- Growing `impl-verify/SKILL.md` by even one byte reddens `tools/skill_payload_budget.py`; the file has 2 B of headroom and no exemption, so step 5 is a net-neutral rewrite and adding a `TARGET_EXEMPTIONS` entry is out of scope for this card.

#### Test scenarios
- **Unit:** `accept_target_iv_guide` called with otherwise-valid direct-only evidence, while two target cards carry `cumulative_outcomes` of `partial` and `failed`, raises `TransitionViolation`; the message contains both exact card refs. The identical call with both cards at `verified` returns normally and leaves `pointers.current_guide` equal to the new guide.
- **Unit:** `begin_implementation_attempt(guide=<current guide>, attempted_cards={<the dirty card>})` with one open target IV and one dirty card returns `None` and admits the next delivery round — the assertion the tests at `:3209` and `:3271` currently invert.
- **Unit:** `required_implementation_cards()` with an open target IV and one dirty card returns exactly that card's ref instead of raising; with an open target IV and no dirty card, `begin_implementation_attempt` still raises `TransitionViolation` and its message names the replan.
- **Unit:** `accept_verification` whose evidence's `target_open_ivs` omits an IV that was open on entry raises, and `self.open_target_ivs` compares equal to its pre-call value.
- **Integration:** a full sequence — verification leaving `IMPL-A` `partial` and emitting `IV-01` → `accept_target_iv_guide` refused → repair attempt on the same guide admitted → implementation accepted → verification re-carrying `IV-01` with `IMPL-A` `verified` → `accept_target_iv_guide` now admitted — ends with `pointers.current_guide` at the new guide and every parent target card at `verified` in `cumulative_outcomes` immediately before the reset, so the reset abandons no measured-dirty card.
- **Integration:** replaying that sequence with `enter_outcome` attempted at each step raises `outcome is blocked while a target IV remains open` every time until the replanned guide's own chain is clean.

#### Dependencies
- Blocked by: none
- Blocks: nothing

### IMPL-5: Refuse a verification-chain head on a machine that has spent no delivery round

**Source:** `docs/audits/operator-findings-20260902-0734-replan-strands-dirty-cards.md#OP-02`
**Severity/Priority:** medium
**Workstream:** A — phase-contract pointer integrity
**Wave:** 1
**Reasoning tier:** economy
**Test baseline:** `Ran 1920 tests in 244.8s across 47 modules (2 failed)` — `python3 tools/concurrent_test_run.py` with Node 22 on `PATH`, measured at `b2551e6f2b1931806a6fe9eaf13df2db79829ce1`. The two red modules are `tests.test_skill_behaviour` (×10, owned by `docs/audits/operator-findings-20260831-1449-tests-review-and-delegated-execution.md#OP-01`) and `tests.test_dependency_contract` (×1, host toolchain drift, owned by `docs/audits/operator-findings-20260901-1043-flow-speed-gaps.md#OP-06`); neither is this card's. The figure is **carried**, not re-measured: planning ran read-only. `git diff --name-only b2551e6..46df1e9` is four Markdown files under `docs/` and nothing else, so no Python changed — but seven `tracked_markdown_records` reader modules under `tests/` do read tracked Markdown, and two of those four files are new reports, so re-measure the whole tree before the first edit and treat that reading, not this row, as the baseline.

#### Context

`PhasePointers` (`references/review-cycle-phase-contract.py:1494`) is a plain in-memory value whose `__post_init__` (`:1519`) validates each pointer before the machine stores it. For `verification_chain_head` that validation is shape only: `_exact_markdown_path(..., marker="-verify-report-")` at `:1566-1571`, which asserts a canonical repository-relative `.md` path whose filename carries `-verify-report-`. Nothing relates the value to `current_guide`.

That gap is real but **latent**. Nothing in the toolkit constructs a machine this way today: measured across every `PhasePointers(...)` construction outside the module, **19** constructions exist and **0** seed `verification_chain_head`, `latest_implementation_report`, or `pending_implementation_attempt`. The ordinary entry points derive the head instead of accepting it — `accept_verification` sets it at `:4678` and `recover_pre_admission_block` at `:4565`, and both refuse evidence whose guide is not `current_guide` (`:4589`). This card closes a door nobody has walked through; it is not repairing a live breach, and the implementation report should not describe it as one.

The head still matters at admission, which is why the door is worth shutting: `begin_implementation_attempt` copies `self.pointers.verification_chain_head` into the admission as `verification_feedback` (`:3881`), and `accept_implementation` then requires the implementation evidence to name exactly that value. A seeded head therefore does not sit inert in a display row — it becomes the feedback an implementation report must cite, which is how OP-02's replay reached `delivery round 1 of 5` on a machine that had spent none.

**The check cannot resolve a report against the filesystem.** Measured on the module: **0** builtin `open(` calls, **0** `os.` attribute uses, **0** `subprocess` occurrences, and an import list that is entirely stdlib (`__future__`, `collections.abc`, `dataclasses`, `enum`, `hashlib`, `json`, `pathlib.PurePosixPath`, `re`, `unicodedata`, `types`, `typing`) — `PurePosixPath` is the pure variant precisely because it never touches disk. So the relation must be derivable from the seeded values alone.

**The relation is not name derivation, and the module says so twice.** `impl-verify/SKILL.md:303` does mandate `docs/impl-guides/{guide-name}-verify-report-YYYYMMDD-HHMM.md`, so `head.startswith(guide[:-3] + "-verify-report-")` is tempting. Reject it. The module's `FrozenPredecessorAttempt` docstring (`:1862`) states its oracle "rejects a pair that merely *looks* associated from its filename", and the constructor comment at `:3469` states terminal evidence "binds semantic artifact roles, never filename substrings" — a filename rule would contradict a boundary this module already argued. It is also false of legitimate heads: the live fixture `direct_origin_target_iv_subject` (`tests/test_review_cycle_phase_contract.py:584`) drives a genuine verification whose report is `docs/impl-guides/direct-origin-verify-report-20260809-0300.md` against `GUIDE = "docs/impl-guides/guide.md"` (`:29`), and a stem rule would refuse it. Worse, a name rule is weak where it works: an invented string that follows the convention passes, so it buys nothing a fabricator cannot type.

**The relation that is both derivable and stronger is temporal: a head implies a spent delivery round.** A head becomes non-`None` only through `accept_verification` or `recover_pre_admission_block`, both of which require `self._latest_implementation`, reachable only after `begin_implementation_attempt` called `_advance_delivery_round` (`:3884`) — so every derived head exists at `delivery_round >= 1`. And `DeliveryPhaseMachine.__init__` already refuses a construction whose round is not zero: `"a new delivery chain must enter its first guide from delivery_round zero"` (`:3420`), one of four sibling freshness refusals there (`:3408`, `:3410`, `:3414`, `:3420`). Composing the two yields exactly OP-02's outcome without I/O: at construction the round is pinned to 0, so refusing a head at round 0 refuses **every** seeded head, including one that does not belong to `current_guide`. `rehydrate_continuation` already carries this same clause verbatim for its bootstrap (`:3548-3556`, `"...must have no inherited implementation or verification chain state"`), so the shape is the module's own precedent, applied at one boundary and missing at the other.

This is a finding about the finding worth stating plainly: OP-02's Outcome asks that a head "that does not belong to the `current_guide`" be refused, and no I/O-free check can decide belonging. The clause proposed here refuses a strict superset — every head a construction did not earn — which satisfies the Outcome for the construction path while claiming nothing about report authenticity.

#### Reading at guide time

**`Read how` (copied verbatim from `docs/audits/operator-findings-20260902-0734-replan-strands-dirty-cards.md` `## Expected effects`, row `#OP-02`):**

```
python3 -c "import re;P=chr(124);t=open('references/review-cycle-phase-contract.py',encoding='utf-8').read();s=t[t.index('class PhasePointers'):t.index('def _replace_pointers')];r=re.compile(P.join([r'verification_chain_head[^\n]{0,80}current_guide',r'current_guide[^\n]{0,80}verification_chain_head',r'head[^\n]{0,60}verifie[sd][^\n]{0,60}guide']),re.I);m=re.compile(r'_exact_markdown_path\(\s*\n?\s*self\.verification_chain_head');print({'checks_relating_the_seeded_head_to_the_seeded_guide':len(r.findall(s)),'shape_only_checks_on_the_seeded_head':len(m.findall(s))})"
```

**`Value at emission` (copied verbatim):** `{'checks_relating_the_seeded_head_to_the_seeded_guide': 0, 'shape_only_checks_on_the_seeded_head': 1}`

**Guide-time re-run (this is a separate reading, not the emission value).** Same command, re-executed read-only at `46df1e97873a8cb88db706da8dee9c35dca34584`, exit `0`:
`{'checks_relating_the_seeded_head_to_the_seeded_guide': 0, 'shape_only_checks_on_the_seeded_head': 1}` — unchanged from emission. After this card the first number must read `1` or more.

**Additional guide-time reading — compatibility of a construction-time refusal.** Counts every `PhasePointers(...)` construction outside the module and how many seed bootstrap chain state:

```
python3 -c "import ast,pathlib;F={'verification_chain_head','latest_implementation_report','pending_implementation_attempt'};C=[n for p in pathlib.Path('.').rglob('*.py') if 'review-cycle-phase-contract' not in p.name for n in ast.walk(ast.parse(p.read_text(encoding='utf-8'))) if isinstance(n,ast.Call) and (n.func.attr if isinstance(n.func,ast.Attribute) else getattr(n.func,'id',None))=='PhasePointers'];print({'PhasePointers_constructions_outside_the_module':len(C),'those_seeding_bootstrap_chain_state':sum(1 for n in C if {k.arg for k in n.keywords}&F)})"
```

Value at `46df1e9`, exit `0`: `{'PhasePointers_constructions_outside_the_module': 19, 'those_seeding_bootstrap_chain_state': 0}`

**Additional guide-time reading — the module performs no I/O.**

```
python3 -c "import re;t=open('references/review-cycle-phase-contract.py',encoding='utf-8').read();I=[l for l in t.splitlines() if re.match(r'^(?:import [\w.]+|from [\w.]+ import )',l)];print({'builtin_open_calls':len(re.findall(r'(?<![A-Za-z0-9_.])open\(',t)),'os_attribute_uses':len(re.findall(r'\bos\.',t)),'subprocess_uses':t.count('subprocess'),'imports':I})"
```

Value at `46df1e9`, exit `0`: `{'builtin_open_calls': 0, 'os_attribute_uses': 0, 'subprocess_uses': 0, 'imports': ['from __future__ import annotations', 'from collections.abc import Mapping', 'from dataclasses import dataclass, field, replace', 'from enum import StrEnum', 'import hashlib', 'import json', 'from pathlib import PurePosixPath', 'import re', 'import unicodedata', 'from types import MappingProxyType', 'from typing import Any, cast']}`

#### What to do

1. In `references/review-cycle-phase-contract.py`, add one refusal to `PhasePointers.__post_init__`, immediately after the existing `verification_chain_head` shape check at `:1566-1571`: when `verification_chain_head is not None` and `delivery_round < 1`, raise `EvidenceViolation` with a message naming the spent delivery round (e.g. `"a verification chain head requires at least one spent delivery round"`). Give it a short comment stating why the round is the derivable stand-in for the guide relation: a head is only ever installed by a transition that already checked `evidence.guide == current_guide`, and every such transition has advanced the round first.
2. Put it in `__post_init__`, **not** in `_normalise_phase_pointers` and **not** in `__init__`. `__post_init__` is the one place every construction path reaches — direct construction, `dataclasses.replace`, and both normaliser boundaries — and the round condition is what makes it safe there. A clause that simply forbade a head would fire on `_install_delivery_round`'s own `replace(...)` at `:3672` and break `accept_verification`.
3. Leave the `pointers` setter (`:3330-3344`) alone. It is the module's declared test/setup seam ("Permit test/setup pointer replacement without replacing round state") and it preserves the machine's authoritative round, so a mid-flight machine at round ≥ 1 can still be handed a foreign head — the suite's mutation harness does exactly that at `tests/test_review_cycle_phase_contract.py:4370` to prove the `current_head` guard discriminates. Record that residual in the implementation report: this card closes construction, which is what OP-02 names, and does not close post-construction assignment.
4. Do not add a second copy of `rehydrate_continuation`'s bootstrap clause and do not reword it. If you factor a shared predicate out of the two sites — the module states that preference at `_exact_parent_cycle` (`:141-153`) — the message raised from `rehydrate_continuation` must still contain the substring `no inherited`, which `tests/test_review_cycle_phase_contract.py:1835` asserts.
5. Do not add a filename-derivation check. If a later round wants one, it needs its own measured failure against the two statements at `:1862` and `:3469`.
6. `latest_implementation_report` carries the same unchecked seeded shape (measured above: 0 live seeds). It is deliberately **out of scope** — OP-02 measures the head — so leave it and note the observation in the implementation report rather than widening this card.
7. Add tests to `tests/test_review_cycle_phase_contract.py`: one beside `test_pending_admission_carries_and_cannot_cross_the_round_bound` (`:1414`) for the `PhasePointers` refusal, one beside `test_machine_constructor_rejects_fake_pointers_and_freezes_a_copy` (`:6862`) for the constructor refusal.

Follow the pattern in: the four `__init__` freshness refusals at `:3405-3421` for wording, and `rehydrate_continuation`'s bootstrap clause at `:3548-3556` for the shape.

#### Scope

- Files: `references/review-cycle-phase-contract.py`, `tests/test_review_cycle_phase_contract.py`
- New files: none
- Dependencies: none

#### Definition of Done

- [ ] `PhasePointers.__post_init__` raises `EvidenceViolation` whenever `verification_chain_head is not None` and `delivery_round < 1`, added adjacent to the existing shape check at `references/review-cycle-phase-contract.py:1566-1571`.
- [ ] `DeliveryPhaseMachine(pointers=…)` with a seeded `verification_chain_head` is refused before any transition, asserted by a new test that constructs OP-02's replay shape (a head naming a different guide's verification).
- [ ] The refusal message names the spent delivery round, and a new test asserts on that substring rather than on the exception type alone.
- [ ] `rehydrate_continuation` still raises a message containing `no inherited` for a bootstrap seeding `latest_implementation_report`, and the clause exists in exactly one place per site — no duplicated copy.
- [ ] The card's own reading moves: `checks_relating_the_seeded_head_to_the_seeded_guide` reads `1` or more, `shape_only_checks_on_the_seeded_head` still reads `1`.
- [ ] `python3 tools/concurrent_test_run.py` shows no failing module beyond the two named in the re-measured baseline.
- [ ] `python3 -m coverage report --include='references/review-cycle-phase-contract.py' --fail-under=85` exits `0`.
- [ ] `python3 -m ruff format --check .`, `python3 -m ruff check .` and `python3 -m mypy` exit `0`.
- [ ] `python3 references/finding_guard.py check --root . --base HEAD` exits `0` with this round's report staged.

#### Edge cases

- Every head the machine derives exists at `delivery_round >= 1`, so a full `begin_implementation_attempt` → `accept_implementation` → `accept_verification` sequence still reaches `Phase.VERIFY_DIRTY` with `pointers.verification_chain_head` equal to the accepted report and raises no `EvidenceViolation`.
- `dataclasses.replace` re-runs `__post_init__` on every internal transition (`_install_delivery_round`, `:3672`), so the new clause is evaluated on each one; a clause worded without the round condition would refuse `accept_verification`'s own `_replace_pointers` at `:4678`.
- `recover_pre_admission_block` (`:4565`) installs a head on a machine whose round is already ≥ 1, so a blocked verifier's report is still accepted as the chain head after the change.
- The mutation harness at `tests/test_review_cycle_phase_contract.py:4370` installs `foreign_head` through the `pointers` setter on a machine at `delivery_round >= 1`; that install must still succeed, and the guard it probes must still discriminate.
- `replace(cycle_a_bootstrap(CONTRACT), verification_chain_head=<any head>)` now raises at the `replace` call rather than inside `rehydrate_continuation`, because a continuation bootstrap is pinned at `delivery_round == 0` (`:3546-3549`). No existing test seeds the head there — `:1840` seeds `latest_implementation_report` — but a future test that does must assert at the construction site.
- This card's `#### Scope > Files` is disjoint from the seven `tracked_markdown_records` reader modules under `tests/` (`tests/test_falsifiable_card_contract.py`, `test_goal_loop_contract.py`, `test_finding_guard.py`, `test_lightweight_contract.py`, `test_report_content_contract.py`, `test_review_cycle_change_brief_contract.py`, `test_runtime_execution_contract.py`; `tests/contract_support.py` is the eighth hit and is not collectable) — `tests/test_review_cycle_phase_contract.py` is not among them, so this card reddens no reader that gates its own report. The round-level rule still applies unchanged: stage the implementation and verification reports with `git add` before running those modules.
- Not testable, and why: whether the named head file exists on disk, or actually recorded a verification of `current_guide`. The module performs no filesystem access (0 builtin `open(`, 0 `os.`, 0 `subprocess`, stdlib-only imports including the pure `PurePosixPath`), so no test in this module can distinguish a genuine report path from an invented one. The clause bounds *when* a head may exist, never whether it is authentic, and the implementation report must say so rather than claiming a forgery-proof machine.

#### Test scenarios

- **Unit:** constructing `PhasePointers` with every other field valid, `delivery_round=0` and `verification_chain_head="docs/impl-guides/other-guide-verify-report-20260902-0800.md"` raises `EvidenceViolation` whose message matches the spent-delivery-round phrase; the identical construction with `verification_chain_head=None` succeeds. The test fails if either half inverts.
- **Unit:** the same pointers with `delivery_round=1` construct without raising, proving the clause is gated on the round and not on the head alone.
- **Unit:** `DeliveryPhaseMachine(pointers=<round-0 pointers seeding a foreign head>, target_cards=CARDS, target_findings=…, terminal_context=…)` raises `EvidenceViolation` and never reaches `Phase.IMPLEMENT`, so OP-02's replay machine — the one that reported `delivery round 1 of 5` after two spent rounds — cannot be built. The test fails if construction returns a machine.
- **Integration:** `direct_origin_target_iv_subject(CONTRACT)` still returns a subject whose `pointers.verification_chain_head` equals its `chain_head` and whose `pointers.delivery_round` is `1`, and the whole `tests.test_review_cycle_phase_contract` module stays green. The test fails if any derived head now raises.
- **Integration:** `rehydrate_continuation` with a bootstrap seeding `latest_implementation_report` still raises `EvidenceViolation` matching `no inherited`, so the existing bootstrap refusal is reachable from its own call site and was not absorbed or reworded.

#### Dependencies

- Blocked by: none
- Blocks: nothing

### IMPL-6: Replay a proposed multi-admission sequence against the phase machine before the guide is committed

**Source:** `docs/audits/operator-findings-20260902-0830-plan-dry-run.md#OP-01`
**Severity/Priority:** critical
**Workstream:** F — phase-machine contract
**Wave:** 5
**Reasoning tier:** high
**Test baseline:** 1920 test cases loaded whole-tree by `python3 -c "import unittest; print(unittest.defaultTestLoader.discover('tests', top_level_dir='.').countTestCases())"` at `92966d9`. The executing gate remains `python3 tools/concurrent_test_run.py`; it was not run at guide time because this planning session was read-only and the runner writes coverage shards into the tree, so the count is a load-time count and the implementer re-measures it by executing the runner.

#### Context

The phase machine admits one attempt at a time and is mandated as a per-attempt preflight, so a plan spanning several admissions is only ever tested one round in — after its earlier artifacts are committed and immutable. The reading below re-measures that at `92966d9`: **14** sites mandate `begin_implementation_attempt` before agents run, **0** check a proposed multi-round sequence before its artifacts exist.

The capability is already free, verified directly at `92966d9` rather than taken from the report: `references/review-cycle-phase-contract.py` imports only `__future__`, `collections.abc`, `dataclasses`, `enum`, `hashlib`, `json`, `pathlib`, `re`, `types`, `typing`, `unicodedata`; it contains no `os.`, no `subprocess`, no `glob(`, no `read_text`/`write_text`; its single textual `open(` is the substring inside `def invocation_interface_gate_open(` at line 1358 and is not a call; and all 8 `Path(` occurrences are `PurePosixPath(`, a pure path type that touches no filesystem. Its docstring already states it "accepts facts already read from those artifacts" and "has no serializer and writes no files". A proposed sequence can therefore be replayed in memory at planning time with zero side effects.

What exists today plans command *shapes*, not sequence legality. `plan_implementation_invocation` (line 1375) validates one route, one guide, and that each repair card belongs to that guide, then returns a string; `plan_verification_invocation` (line 1441) validates one report marker and one order comparison. Neither holds machine state, so neither can know that the *next* command in a six-command plan will hit `implementation attempt belongs to another guide` (line 3856) or `implementation attempt must equal the repair selection` (line 3876). Those are exactly the two defects the source finding paid for: three guides written and committed under a plan whose first command was then refused, and a card listed for repair that a verification had already marked `verified`.

`impl-guide/SKILL.md` Step 6 is the one place every guide passes through on its way to becoming immutable — save, lossless check, commit — and it is where a plan-level replay belongs, because it fires before the first artifact of the plan exists. `impl-guide` does not currently load the phase machine at all: `invocation_files('impl-guide')` returns `SKILL.md`, `memory-schema.md`, `operator-intake-research.md`, `review-lifecycle.md`, `runtime-execution.md`, `severity-mapping.md`, `untrusted-content.md`, `version-display.md` — no `prototype-delivery-phase-machine.md`. `review-cycle` does load it, and it is that reference (not `review-lifecycle.md`) that owns the delivery-round boundary and the existing preflight text at lines 84 and 183.

#### Reading at guide time

`Read how` (verbatim from the source finding's `## Expected effects` row):

`python3 -c "import glob,re;P=chr(124);d=sorted(glob.glob('references/*.md')+glob.glob('*/SKILL.md')+['CLAUDE.md']);m=re.compile(r'begin_implementation_attempt');y=re.compile(P.join([r'dry[- ]run the (?:plan'+P+r'sequence)',r'replay the (?:planned'+P+r'proposed)',r'simulate the (?:plan'+P+r'phase machine)',r'before (?:writing'+P+r'authoring) the guide[^.\n]{0,60}machine']),re.I);t=[open(f,encoding='utf-8').read() for f in d];print({'sites_mandating_the_per_attempt_preflight':sum(len(m.findall(x)) for x in t),'sites_checking_a_proposed_sequence_before_artifacts_exist':sum(len(y.findall(x)) for x in t)})"`

`Value at emission` (verbatim): `{'sites_mandating_the_per_attempt_preflight': 14, 'sites_checking_a_proposed_sequence_before_artifacts_exist': 0}`

Guide-time re-run, 2026-09-02 at `92966d9`, exit `0`: `{'sites_mandating_the_per_attempt_preflight': 14, 'sites_checking_a_proposed_sequence_before_artifacts_exist': 0}` — unchanged from emission.

Note for the implementer: the second half of that reader matches only four phrasings (`dry-run the plan|sequence`, `replay the planned|proposed`, `simulate the plan|phase machine`, `before writing|authoring the guide … machine`, case-insensitive). Text that describes the replay in other words leaves the observable at `0` while the mechanism exists — a conforming change with a dead observable. Word the new section and the skill sentence so this reader counts them.

#### What to do

1. **Add the replay surface to `references/review-cycle-phase-contract.py`.** A `PlannedStepKind` `StrEnum` over the four transitions a multi-admission plan can contain (`begin_implementation_attempt`, `accept_implementation`, `accept_verification`, `accept_target_iv_guide`); a frozen `PlannedStep` carrying the kind plus the arguments that transition takes; a frozen `PlanDryRunRefusal`; and `dry_run_planned_sequence(*, machine: DeliveryPhaseMachine, steps: tuple[PlannedStep, ...]) -> PlanDryRunRefusal | None`. Follow the shape of the existing frozen evidence dataclasses and their `_normalise_*` rebuilders.

2. **Declare the sequence in the machine's own typed evidence, and invent no second schema.** `PlannedStep`'s payload for an implementation step is an `ImplementationEvidence`, for a verification step a `VerificationEvidence`, for an IV replan a `TargetIVReplanEvidence`; only `begin_implementation_attempt` (which has no evidence class) carries loose `guide`/`attempted_cards`/`changed_declared_scope` fields. This is the answer to design decision 1: what is replayed is a **minimal declared sequence the planner emits**, not a derivation from artifacts — because at the moment of interest no artifact of the plan exists yet, so there is nothing to derive from. Deriving it would also be the wrong shape: it would only ever describe rounds already spent. Keeping the payloads as the existing evidence classes is what keeps this from becoming a second lifecycle state store — no new data model, no serializer, nothing written, and nothing reads the sequence after the replay returns.

3. **Do not seed state.** `dry_run_planned_sequence` takes exactly `machine` and `steps`. It has no parameter for a verification-chain head, a spent delivery round, a prior outcome, or an open IV, so it adds **zero** state-entry points: every starting state still arrives through `DeliveryPhaseMachine.__init__` and its `PhasePointers`, the same constructor a real run uses, with the same validation (`delivery_round` must be `0`, `outcome_pending` must equal `root_sources`, `effect_source` must be `None`). This is how the card avoids the hole IMPL-5 closes: whatever check IMPL-5 installs on a seeded `PhasePointers.verification_chain_head` governs the dry run identically, because there is no other door.

4. **Take ownership of the machine; do not copy it.** The function mutates the machine it is handed and the caller must pass a throwaway built for this purpose. Isolating by `copy.deepcopy(machine)` is not available: the module normalises evidence mappings to `MappingProxyType` (lines 223, 270, 287) and `copy.deepcopy` of a `mappingproxy` raises `TypeError: cannot pickle 'mappingproxy' object` — measured on this host at Python 3.14.5. State the ownership in the docstring.

5. **Report the refusal, not "something is wrong".** Wrap each step's call. On a `ContractViolation` subclass, return a `PlanDryRunRefusal` carrying the zero-based `step_index`, the `PlannedStepKind`, the exception class name, and `str(error)` verbatim, plus a `render()` that puts all four on one line. On a returned `BlockedHandover` (the round-bound stop at line 3833, which is a legal terminal transition and not an exception), return a refusal carrying the `StopReason` and the handover's `triggering_evidence` — a plan that runs out of rounds is still a plan the operator cannot execute. Stop at the first refusal and apply no later step. Never re-raise to the caller: the value is the exact refusal text, and a planner that must catch exceptions will eventually catch them too broadly.

6. **Give the rule an owner in `references/prototype-delivery-phase-machine.md`.** A new `## Plan dry run` section, adjacent to `## Delivery-round boundary` which already owns the per-attempt preflight text. It states: a plan declaring more than one admission declares its intended sequence and replays it before its first artifact is written; the only legal starting state is a machine built by the ordinary constructor from the exact `PhasePointers` the real run will use; the refusal format above; that the declared sequence is plan intent, read by nothing downstream, derived from by no checker, and never an admission authority — `begin_implementation_attempt` remains the sole admission; and that an admissible replay proves the sequence is admissible, not that the work is right.

7. **Mandate it at the save step in `impl-guide/SKILL.md` Step 6**, before save and the lossless check. This is the answer to design decision 2: it is the single funnel every guide passes through regardless of who composed the plan, and it is the last moment before the artifact is immutable. Write the mandate as a **conditional** sentence — one beginning `When …`, not `Read …` — so `mandatory_references` classifies the citation as conditional and `invocation_bytes('impl-guide')` does not absorb the 25,137 B of the reference. `review-cycle/SKILL.md` needs no edit: it already loads `references/prototype-delivery-phase-machine.md` on its mandatory path, so the new section reaches the orchestrator that composes multi-command plans, and its composed invocations are what `impl-guide` receives as the declared sequence.

8. **Pay the byte cost.** `impl-guide/SKILL.md` measures 32,982 B against the 33,000 B target — 18 B of headroom. The new sentence must be offset by removing at least its own length from that file, or `tools/skill_payload_budget.py` reports `target breach` and exits non-zero.

#### Scope

- Files: `references/review-cycle-phase-contract.py`, `references/prototype-delivery-phase-machine.md`, `impl-guide/SKILL.md`, `tests/test_review_cycle_phase_contract.py`
- New files: none
- Dependencies: none

#### Definition of Done

- [ ] `references/review-cycle-phase-contract.py` exports `PlannedStepKind`, `PlannedStep`, `PlanDryRunRefusal`, and `dry_run_planned_sequence(*, machine, steps)`, and still performs 0 I/O: no `os`/`subprocess`/`glob` import, no `open(` call, no `read_text`/`write_text`, and every `Path(` still `PurePosixPath(`.
- [ ] `dry_run_planned_sequence`'s keyword-only parameter set is exactly `{machine, steps}` — no chain-head, spent-round, outcome, or open-IV seed.
- [ ] A refusal carries the zero-based step index, the step kind, the exception class name, and `str(error)` unmodified; a `BlockedHandover` return becomes a refusal carrying its `StopReason` and `triggering_evidence`.
- [ ] `references/prototype-delivery-phase-machine.md` carries a `## Plan dry run` section stating the declaration rule, the single legal starting state, the refusal format, the "plan intent, not lifecycle state" boundary, and that admissibility is not correctness.
- [ ] `impl-guide/SKILL.md` Step 6 mandates the replay before save and lossless check, cites that section conditionally, and the file measures ≤ 33,000 B.
- [ ] `invocation_bytes('impl-guide')` remains 125,147 B (the new citation is conditional), leaving the `delivery` family under its 137,000 B ceiling.
- [ ] The source finding's own reader, re-run at the result commit, returns `sites_checking_a_proposed_sequence_before_artifacts_exist` ≥ 1 with `sites_mandating_the_per_attempt_preflight` ≥ 14.
- [ ] Existing tests pass under `python3 tools/concurrent_test_run.py`, and `python3 -m coverage report --include='references/review-cycle-phase-contract.py' --fail-under=85` plus `python3 tools/skill_payload_budget.py` exit `0`.
- [ ] New tests cover the change.
- [ ] The documented local gate block passes; CI is red for a separate open cause and is not evidence here.

#### Edge cases

- `dry_run_planned_sequence` returns `None` for an admissible sequence and a `PlanDryRunRefusal` for the first inadmissible step; it never propagates a `ContractViolation` to its caller.
- A step whose guide differs from the machine's `current_guide` yields a refusal whose `message` is exactly `implementation attempt belongs to another guide` — not a paraphrase, not a wrapped message with a prefix.
- A step listing for repair a card the immediately preceding declared verification marked `verified` yields a refusal whose message begins `implementation attempt must equal the repair selection;` and names both the expected and the supplied sorted card lists.
- A sequence containing more admissions than `round_bound` yields a refusal carrying `StopReason.BOUND` and the handover's triggering evidence — not `None`, and not an exception.
- Replay halts at the first refusal: the machine's `phase` after a refusal at index *i* equals its phase before step *i* was attempted, and no step after *i* is applied.
- Prospective report paths replay without existing on disk: an otherwise admissible sequence whose `-impl-report-`/`-verify-report-` paths name no tracked file returns `None`, because `_exact_markdown_path` checks path *shape* only and the module opens nothing.
- Passing a live machine corrupts it: after an admissible replay the machine is no longer in its pre-replay phase and its spent delivery round has advanced. The contract is a caller-built throwaway, and a test asserting the post-replay mutation is what pins that contract. Isolation by `copy.deepcopy` is unavailable — deepcopy of a `MappingProxyType` raises `TypeError: cannot pickle 'mappingproxy' object`.
- Adding the citation to `impl-guide/SKILL.md` as an imperative `Read …` sentence rather than a conditional `When …` one raises `invocation_bytes('impl-guide')` from 125,147 B to 150,284 B and breaches the `delivery` family's 137,000 B ceiling. The conditional wording is load-bearing, not stylistic.
- **Gate-reader boundary.** `#### Scope > Files` deliberately includes **none** of the seven modules that read tracked Markdown through `tracked_markdown_records` (`tests/test_falsifiable_card_contract.py`, `tests/test_finding_guard.py`, `tests/test_goal_loop_contract.py`, `tests/test_lightweight_contract.py`, `tests/test_report_content_contract.py`, `tests/test_review_cycle_change_brief_contract.py`, `tests/test_runtime_execution_contract.py`). A content gate requiring committed guides to carry a declared sequence would live in one of them, and its first subject would be this round's own guide and reports — the deadlock the sibling finding `docs/audits/operator-findings-20260901-1754-gate-reader-deadlock.md#OP-01` measured. The card therefore pins the rule from `tests/test_review_cycle_phase_contract.py`, which already reads `references/prototype-delivery-phase-machine.md` directly and is not a tracked-Markdown reader. Two consequences the round must respect: the card changes no `## Execution plan` template header, because `tests/test_runtime_execution_contract.py` measures the newest stamped tracked guide against that header and this round's own guide becomes that newest guide the moment it is staged; and the guide-side enforcement stays an instruction pinned in the skill text, not a gate over committed guides. That is a real weakness of this card and is named as one — see the next bullet.
- An admissible replay proves the sequence is admissible, not that the planned work is right, and not that the guide will be obeyed. Not testable, and why: this is a bound on what the mechanism claims, not a behaviour of it — a test can only assert that `references/prototype-delivery-phase-machine.md` states the bound, which is the DoD bullet above, and cannot falsify the bound itself.

#### Test scenarios

- **Unit:** an admissible three-step sequence (`begin_implementation_attempt` → `accept_implementation` → `accept_verification`) against a machine built from ordinary `PhasePointers` returns `None`; the same sequence with the second attempt's guide replaced by another `docs/impl-guides/*.md` path returns a refusal with `step_index` equal to that step's index, kind `begin_implementation_attempt`, violation `EvidenceViolation`, and message exactly `implementation attempt belongs to another guide`.
- **Unit:** `inspect.signature(dry_run_planned_sequence).parameters` has exactly the keyword-only names `machine` and `steps`; passing `verification_chain_head=…` raises `TypeError`.
- **Unit:** a sequence with `round_bound + 1` admissions returns a refusal whose stop reason is `StopReason.BOUND` and whose message contains the handover's `delivery round bound reached:` triggering evidence; the return is not `None`.
- **Unit:** given a sequence refusing at index 1, the machine's `phase` after the call equals its phase before index 1 was attempted, and a probe step planted at index 2 leaves no trace (its guide never becomes `current_guide`).
- **Unit:** a repair attempt naming a card the preceding declared verification marked `verified` returns a refusal of type `ScopeViolation` whose message starts `implementation attempt must equal the repair selection;`.
- **Unit:** an AST scan of `references/review-cycle-phase-contract.py` after the change finds no import of `os`, `subprocess`, or `glob`, no `Call` to a bare `open`, and no `pathlib` name other than `PurePosixPath` — the same measurement recorded in `#### Context`, so a later I/O import fails this test rather than quietly making the module unreplayable.
- **Integration:** the measured session's failure, reconstructed — a six-command plan across three guides whose second `/start-impl` names the wrong guide — is refused by one `dry_run_planned_sequence` call, at the correct step index, using only paths that exist nowhere in the tree; and `references/prototype-delivery-phase-machine.md` contains a `## Plan dry run` heading while `impl-guide/SKILL.md` Step 6 cites it in a sentence `mandatory_references` classifies as conditional.
- **Integration:** at the result commit, `python3 tools/skill_payload_budget.py` exits `0` with `impl-guide` at or under 33,000 B, and the source finding's recorded reader prints `sites_checking_a_proposed_sequence_before_artifacts_exist` ≥ 1 alongside `sites_mandating_the_per_attempt_preflight` ≥ 14.

#### Dependencies

- Blocked by: none
- Blocks: nothing

This card edits `references/review-cycle-phase-contract.py`, the same file IMPL-4 (replan-strands fix) and IMPL-5 (seeded-chain-head check) edit, so it must share their workstream and run serially with them rather than as a parallel agent; it needs neither of them to have landed first, and it deliberately adds no state-entry point of its own so that IMPL-5's check governs a dry run whenever it lands.

### IMPL-7: Stop chaining lifecycle artifact names; mint from a bounded scope stem

**Source:** `docs/audits/operator-findings-20260901-2238-lifecycle-artifact-naming.md#OP-01`
**Severity/Priority:** medium
**Workstream:** G — artifact naming
**Wave:** 6
**Reasoning tier:** high
**Test baseline:** 1,920 tests collected at `92966d9` by `python3 -m unittest discover -s tests -t .` (loader count, no execution); the whole-tree command is `python3 tools/concurrent_test_run.py`. One pre-existing failure at that commit, named in `#### Edge cases` — it is not this card's to close.

#### Context

Three documents prescribe a lifecycle filename whose stem is the predecessor's entire name, so every round appends 25–28 bytes toward a hard 255-byte `NAME_MAX` to encode a lineage no reader parses. `impl-guide/SKILL.md:277` mints `{report-name-without-extension}-impl-guide-YYYYMMDD-HHMM.md`, `start-impl/SKILL.md:297` mints `{guide-name}-impl-report-YYYYMMDD-HHMM.md`, and `impl-verify/SKILL.md:303` mints `{guide-name}-verify-report-YYYYMMDD-HHMM.md`.

What the code actually reads out of a path is a **role marker**, never an ancestry: `references/review-cycle-phase-contract.py:1342/1415/1460` pass `marker="-verify-report-"` and `marker="-impl-report-"` to `_exact_markdown_path`, which at line 136 asserts only `marker not in path.name` — a substring test that says nothing about what precedes it. Lineage lives in `**Source:**` and `## Handoff` `Source:`, which is what `references/finding_guard.py` parses. So the chain buys nothing and costs everything.

The wall is already reached. `getconf NAME_MAX .` is 255; the two longest tracked basenames under `docs/impl-guides` are 237 B and 235 B, leaving 18 B and 20 B, against a cheapest hop of 25 B. `tests/test_lightweight_contract.py:2965` enforces a stricter 229 B (`NAME_MAX_BYTES 255` minus `EDITOR_SIBLING_BYTES 26`, the `.tmp.<pid>.<hash>` write sibling measured at the 237 B name that failed with `ENAMETOOLONG`), and 4 of 610 tracked basenames already have zero hops left under it.

Two byte budgets constrain how the fix may be written. `python3 tools/skill_payload_budget.py` reads `impl-guide` at 32,982 B and `impl-verify` at 32,998 B against a 33,000 B target with no waiver available (only `design-prototype` is exempt) — 18 B and 2 B of headroom. That is why the replacement placeholder must be **exactly as long as** the one it replaces and the rule's prose must live once in `references/review-lifecycle.md`, the shared contract all four affected skills already load, rather than three times in the skills.

The placeholder-chained lines are 11, in 5 files: `README.md` (3), `impl-guide/SKILL.md` (1), `impl-verify/SKILL.md` (4), `outcome-review/SKILL.md` (1), `start-impl/SKILL.md` (2). The finding's own reader counts only 3 documents because it matches four literals; a sweep over the placeholder shape is what makes the change structural instead of a literal-dodge.

#### Reading at guide time

**Copied verbatim from the source's `## Expected effects` row.**

*Read how:* `python3 -c "import glob,re;P=chr(124);d=sorted(glob.glob('references/*.md')+glob.glob('*/SKILL.md')+['CLAUDE.md']);c=sorted(glob.glob('references/*.py')+glob.glob('tools/*.py'));p=re.compile(P.join([r'\{report-name-without-extension\}-impl-guide',r'\{guide-name\}-verify-report',r'\{guide-name\}-impl-report',r'\{name\}-impl-report']),re.I);l=re.compile(P.join([r'split\(.-impl-guide-',r'rsplit\(.-verify-report-',r'parent_guide_from_name',r'chain_from_path',r'lineage.*basename']),re.I);print({'docs_prescribing_a_chained_stem':sum(1 for f in d if p.search(open(f,encoding='utf-8').read())),'code_sites_deriving_lineage_from_a_filename':sum(1 for f in c if l.search(open(f,encoding='utf-8').read()))})"`

*Value at emission:* `{'docs_prescribing_a_chained_stem': 3, 'code_sites_deriving_lineage_from_a_filename': 0}`

**Guide-time re-run**, same command, clean tree at `92966d9`: `{'docs_prescribing_a_chained_stem': 3, 'code_sites_deriving_lineage_from_a_filename': 0}` — unchanged, so the finding is live.

Additional guide-time readings, each licensing a number asserted in `#### Context`, all at `92966d9`:

- `getconf NAME_MAX .` → `255`
- `git ls-files docs/impl-guides ${PIPE} awk -F/ '{print length($NF), $NF}' ${PIPE} sort -rn ${PIPE} head -3` → `237`, `235`, `209` (with `PIPE=$(printf '\174')`)
- `python3 -c "print({r: len('-'+r+'-')+13 for r in ('impl-guide','impl-report','verify-report')})"` → `{'impl-guide': 25, 'impl-report': 26, 'verify-report': 28}`
- `python3 -c "import subprocess;C=229;n=[p.rsplit('/',1)[-1] for p in subprocess.run(['git','ls-files','docs/impl-guides'],capture_output=True,text=True).stdout.split()];print(sum(1 for b in n if len(b.encode())+25>C), len(n))"` → `4 610`
- `python3 tools/skill_payload_budget.py` → `impl-guide 32982 B ok`, `impl-verify 32998 B ok`, `start-impl 29033 B ok`, `outcome-review 27969 B ok`, `target: 33000 B ${PIPE} hard cap: 50000 B`, exempt: `design-prototype` only
- `python3 -c "import re,subprocess;p=re.compile(r'\{[^{}]*\}-(?:impl-guide${PIPE}impl-report${PIPE}verify-report)-');f=[r for r in subprocess.run(['git','ls-files','*.md'],capture_output=True,text=True).stdout.split() if not r.startswith(('docs/','tests/')) and r!='CHANGELOG.md'];h=[(r,i) for r in f for i,l in enumerate(open(r,encoding='utf-8'),1) if p.search(l)];print(len(h),sorted({r for r,_ in h}))"` → `11 ['README.md', 'impl-guide/SKILL.md', 'impl-verify/SKILL.md', 'outcome-review/SKILL.md', 'start-impl/SKILL.md']`
- `python3 -c "import sys;sys.path.insert(0,'.');from tests.test_skill_behaviour import invocation_bytes,load_fixture;f=load_fixture('families.json')['families']['delivery']['skills'];b=load_fixture('context-budget.json')['families']['delivery'];m=max(f,key=invocation_bytes);print(m,invocation_bytes(m),b['measured_max_bytes'],b['ceiling_bytes'])"` → `impl-verify 127781 127591 137000`

#### What to do

1. **Own the rule once, in `references/review-lifecycle.md`.** Add one short section stating: a lifecycle artifact's basename is `{scope-stem}-{role}-YYYYMMDD-HHMM.md`; `{role}` is `impl-guide`, `impl-report` or `verify-report`; `{scope-stem}` is the source artifact's basename with **every** trailing `-{role}-YYYYMMDD-HHMM` group removed, so the stem is invariant across a lineage and a name is bounded by `len(stem) + 28` however many rounds it takes; lineage is carried by `**Source:**` and `## Handoff` `Source:`, not by the name; committed names are never renamed.
2. **Swap the placeholder at all 11 sites**, using exactly `{scope-stem}` — 12 bytes, byte-identical to `{guide-name}`, 19 bytes shorter than `{report-name-without-extension}`, so `impl-verify` (2 B of headroom) and `impl-guide` (18 B) both stay inside the payload target with no prose added to either file. Sites: `impl-guide/SKILL.md:277`; `start-impl/SKILL.md:297` and `:465`; `impl-verify/SKILL.md:303`, `:502`, `:503`, `:504`; `outcome-review/SKILL.md:68`; `README.md:140`, `:141`, `:142`.
3. **Change nothing else in those save steps.** The role markers, the `YYYYMMDD-HHMM` stamp, the "minute stamp is the run's identity", the "previous attempt's exact path" sentence and the same-minute collision paragraph all stay — they are what existing readers and `tests/test_lightweight_contract.py`'s `test_repeatable_producers_document_a_minute_stamp` assert.
4. **Update `TEMPLATE_SUBSTITUTIONS`** at `tests/test_lightweight_contract.py:492`: the key `docs/impl-guides/{guide-name}-verify-report-YYYYMMDD-HHMM.md` must become the new placeholder text, or `fill()` leaves the template's `## Expected effects` rows pointing at a path the materialized fixture is not written to.
5. **Add the structural sweep** beside `test_no_active_instruction_names_a_fixed_output_path` in `tests/test_lightweight_contract.py`, over `tracked_instruction_markdown()`: fail when any `{…}` placeholder other than `{scope-stem}` sits immediately before `-impl-guide-`, `-impl-report-` or `-verify-report-`. Pair it with a non-vacuity control asserting the same predicate flags a synthetic `docs/impl-guides/{guide-name}-verify-report-20260101-0000.md`. A sweep over the shape, not over four literals, is what stops the chain being reintroduced under a new spelling.
6. **Add the survival assertions** in the same module, on literal names built the new way — no filesystem, no discovery: `_exact_markdown_path` (imported from `references/review-cycle-phase-contract.py`, which performs no I/O) admits `docs/impl-guides/plumbrule-naming-verify-report-20260902-1130.md` under `marker="-verify-report-"` and the `-impl-report-` equivalent; `finding_guard.REPORT_STAMP` yields `('2026','09','02')` on that name; the `-(?:impl-report|verify-report)-\d{8}-\d{4}\.md$` and `-impl-guide-(\d{8})-(\d{4})\.md$` shapes both match.
7. Do not rename, move or rewrite any committed artifact under `docs/`.

Follow the pattern in: `tests/test_lightweight_contract.py`'s existing `test_no_active_instruction_names_a_fixed_output_path` — same enumeration, same exclusion class, same non-vacuity discipline.

#### Scope
- Files: `references/review-lifecycle.md`, `impl-guide/SKILL.md`, `start-impl/SKILL.md`, `impl-verify/SKILL.md`, `outcome-review/SKILL.md`, `README.md`, `tests/test_lightweight_contract.py`
- New files: none
- Dependencies: none

#### Definition of Done
- [ ] The source's `Read how`, re-run unchanged, returns `{'docs_prescribing_a_chained_stem': 0, 'code_sites_deriving_lineage_from_a_filename': 0}`.
- [ ] The placeholder sweep one-liner from `#### Reading at guide time` returns `0 []`.
- [ ] `python3 tools/skill_payload_budget.py` exits 0 with no new `over-target` row; `impl-guide` ≤ 32,982 B and `impl-verify` ≤ 32,998 B.
- [ ] `references/review-lifecycle.md` carries the stem rule once, and no skill restates its definition.
- [ ] `python3 references/finding_guard.py check --root . --base HEAD` exits 0.
- [ ] The new sweep and its non-vacuity control both exist and the control fails the predicate.
- [ ] The implementation report records `invocation_bytes('impl-verify')` before and after, and the after value stays under the 137,000 B delivery ceiling.
- [ ] `python3 -m ruff format --check .`, `python3 -m ruff check .` and `python3 -m mypy` pass.
- [ ] No path under `docs/` is renamed or modified except this round's own new report.

#### Edge cases

- **All 11 placeholder-chained lines are gone and the sweep returns 0 over tracked active-instruction Markdown; the same predicate still returns non-zero for a synthetic `{guide-name}-verify-report-20260101-0000.md`.** Without the control the sweep passes vacuously if the enumeration breaks.
- **The three role markers survive as substrings.** `_exact_markdown_path("docs/impl-guides/plumbrule-naming-verify-report-20260902-1130.md", kind="x", marker="-verify-report-")` returns that path instead of raising `EvidenceViolation`, and the `-impl-report-` form does the same. A dropped marker would make every marker gate go *quiet*, not red — a vacuous pass, which is why this is asserted rather than assumed.
- **The stamp survives.** `REPORT_STAMP.search` on a new-rule basename yields `('2026','09','02')`; `-impl-guide-\d{8}-\d{4}\.md$` matches a new-rule guide name and `-(?:impl-report|verify-report)-\d{8}-\d{4}\.md$` matches a new-rule report name, so `tracked_guides_added_after` and `REPORT_ROLE_NAME` keep the same subject sets.
- **The same-minute collision is preserved, and slightly widened.** Two artifacts of the same role and the same stem written in the same minute now produce byte-identical basenames where the old chain sometimes differentiated them; the immutability guard refuses the second rather than overwriting, which is the accepted residual the save steps already state. `test_a_fixed_name_still_deadlocks_every_role` is the control that this refusal is real.
- **Nothing committed is renamed.** `git ls-files docs/impl-guides` returns the same 610 basenames after the change; the 237 B and 235 B components stay above the 229 B ceiling and stay exempt through Git ancestry against `PATH_COMPONENT_BOUNDARY_COMMIT`, not through a hand-typed list.
- **This card rescues no lineage and must not be read as doing so.** Under the old rule a successor to the 237 B verify report computes to 262 B and its write sibling to 288 B — unwritable, which is where those lineages stopped. Under the new rule a successor minted from the `code-review-report-v12` stem computes to 53 B; the card asserts nothing about whether that lineage should be continued, no DoD bullet depends on it, and no work here repairs an artifact already written. Forward-only means exactly that.
- **A human loses ancestry from `ls`, and the replacement is already load-bearing.** Two artifacts sharing a stem and role now differ only by stamp, so telling which verification head one descends from means opening it. Not testable as a claim about reading habits; the testable half is that every minted artifact still names its exact predecessor in `## Handoff` `Source:`, which `finding_guard.py check` already enforces and which is the only lineage any reader parses.
- **`tests/test_lightweight_contract.py` is one of the seven Markdown gate reader modules** (`grep -l tracked_markdown_records tests/*.py`). Two consequences. Its enumeration excludes `docs/` and `tests/`, so this round's own implementation and verification reports — both under `docs/impl-guides/` — are structurally outside the new sweep and cannot redden the gate that lets them be committed. And because `tracked_markdown_records()` is `git ls-files`, the round must `git add` its report **before** running the gate modules, or the content gates measure a tree the report is not in; both `-impl-report-` and `-verify-report-` names are subjects of `REPORT_ROLE_NAME`, so both reports owe that staged run.
- **The `TEMPLATE_SUBSTITUTIONS` key is coupled to the template text.** Renaming the placeholder in `impl-verify/SKILL.md`'s example effect rows without updating `tests/test_lightweight_contract.py:492` leaves the placeholder unresolved in the materialized fixture, and every row then reads as an effect claimed for another report's finding.
- **A pre-existing failure sits in this card's blast radius and is not this card's to close.** At `92966d9`, `tests.test_skill_behaviour.ContextCostTests.test_delivery_remeasurement_delta_matches_structured_component_arithmetic` already fails: live `invocation_bytes('impl-verify')` is 127,781 B against a recorded 127,591 B. Adding the stem section to `references/review-lifecycle.md` moves the live number again. The card records the before/after value and must **not** edit retained `DELIVERY_REMEASUREMENT_HISTORY` rows to make it green — attributing the pre-existing 190 B to this round would be fabricated arithmetic, and slicing that constant by a family regex is the recorded rewrite hazard.

#### Test scenarios

- **Unit:** the placeholder sweep over `tracked_instruction_markdown()` returns an empty violation list after the change; fed a synthetic document containing `docs/impl-guides/{guide-name}-verify-report-20260101-0000.md`, the same predicate returns exactly one violation naming that line. A change that renamed only the four literals the finding's reader knows, leaving another `{…}`-before-marker spelling in place, fails this.
- **Unit:** `_exact_markdown_path` admits `docs/impl-guides/plumbrule-naming-verify-report-20260902-1130.md` under `marker="-verify-report-"` and `docs/impl-guides/plumbrule-naming-impl-report-20260902-1130.md` under `marker="-impl-report-"`, and still raises `EvidenceViolation` for `docs/impl-guides/plumbrule-naming-20260902-1130.md` under either marker. A change that dropped a role marker from the prescribed shape fails the third assertion.
- **Unit:** `REPORT_STAMP.search("plumbrule-naming-verify-report-20260902-1130.md").groups() == ("2026","09","02")`, and both role-shape regexes match their new-rule names. A change that replaced the minute stamp fails here.
- **Unit:** `python3 tools/skill_payload_budget.py` exits 0 and reports `impl-verify` at no more than 32,998 B. A fix that explained the stem rule inside `impl-verify/SKILL.md` instead of the shared reference fails on the 2 B headroom.
- **Integration:** `python3 -m unittest tests.test_lightweight_contract` is green, including `test_repeatable_producers_document_a_minute_stamp` (the three suffix literals and the "previous attempt's exact path" sentence are still present in all three skills) and the documented-template materialization that consumes `TEMPLATE_SUBSTITUTIONS`. A placeholder rename that skipped line 492 fails the materialization.
- **Integration:** with the round's own report staged, `python3 references/finding_guard.py check --root . --base HEAD` exits 0 and the seven `tracked_markdown_records` modules report no new failure beyond the pre-existing `test_delivery_remeasurement_delta_matches_structured_component_arithmetic` mismatch, whose live/recorded pair the implementation report states before and after.

#### Dependencies
- Blocked by: none
- Blocks: nothing

---

## Execution plan

Resolve runtime and workspace mode per `references/runtime-execution.md`. Composition is by file ownership first and tier second. Every agent holds exactly one card, so every agent owns one coherent scope and no agent line carries a tier range. Waves 2 and 3 are both `standard` and separate only because `IMPL-2` and `IMPL-3` both write `tests/test_runtime_execution_contract.py`; waves 4 to 6 are all `high` and separate for the same reason, except wave 4, where `IMPL-1` and `IMPL-4` share no file and genuinely run at once.

`IMPL-5` runs first and alone: `IMPL-6`'s dry run must inherit whatever check `IMPL-5` installs on a seeded verification-chain head, or the replay becomes the fabrication route `IMPL-5` exists to close.

### Guide execution wave 1 — `economy` (1 agent)
- **Agent A — Workstream A: pointer integrity** — IMPL-5 — files: `references/review-cycle-phase-contract.py`, `tests/test_review_cycle_phase_contract.py` — complexity: M — reasoning: economy

### Guide execution wave 2 — `standard` (1 agent)
- **Agent B — Workstream B: baseline reuse** — IMPL-2 — files: `start-impl/SKILL.md`, `references/worker-execution-protocol.md`, `tests/test_runtime_execution_contract.py` — complexity: M — reasoning: standard

### Guide execution wave 3 — `standard` (1 agent)
- **Agent C — Workstream C: guide-header scoping** — IMPL-3 — files: `tests/test_runtime_execution_contract.py`, `CLAUDE.md` — complexity: M — reasoning: standard

### Guide execution wave 4 — `high` (2 agents, parallel)
- **Agent D — Workstream D: gate depth admission** — IMPL-1 — files: `tools/gate_depth.py`, `references/gate-depth.md`, `references/worker-execution-protocol.md`, `start-impl/SKILL.md`, `tests/test_gate_depth.py` — complexity: M — reasoning: high
- **Agent E — Workstream E: replan ordering** — IMPL-4 — files: `references/review-cycle-phase-contract.py`, `references/review-lifecycle.md`, `impl-verify/SKILL.md`, `tests/test_review_cycle_phase_contract.py` — complexity: M — reasoning: high

### Guide execution wave 5 — `high` (1 agent)
- **Agent F — Workstream F: plan dry run** — IMPL-6 — files: `references/review-cycle-phase-contract.py`, `references/prototype-delivery-phase-machine.md`, `impl-guide/SKILL.md`, `tests/test_review_cycle_phase_contract.py` — complexity: M — reasoning: high

### Guide execution wave 6 — `high` (1 agent)
- **Agent G — Workstream G: artifact naming** — IMPL-7 — files: `references/review-lifecycle.md`, `impl-guide/SKILL.md`, `start-impl/SKILL.md`, `impl-verify/SKILL.md`, `outcome-review/SKILL.md` and others — complexity: M — reasoning: high

### Guide execution wave 7 (sequential) — Integration
- Verify all changes together, run the full gate block once, resolve conflicts

The lane cells are fail-closed: this repository declares no `fast` or `wave` lane. `IMPL-1` is the card that would change that, and it may not until its recall admission has run.

| Guide execution wave | Agents | Cards | Complexity | Reasoning | Start profile | Dependencies | Target repository | Fast lane | Wave lane | Full lane |
|-------|--------|-------|------------|-----------|---------------|---------------|--------------------|-----------|-----------|-----------|
| 1 | 1 | 1 | M | economy | default | none | `/Users/botmateusz/workspaces/claude/claude-skills` | `full — repository declares no fast lane` | `full — repository declares no wave lane` | `python3 tools/concurrent_test_run.py` |
| 2 | 1 | 1 | M | standard | default | wave 1 | `/Users/botmateusz/workspaces/claude/claude-skills` | `full — repository declares no fast lane` | `full — repository declares no wave lane` | `python3 tools/concurrent_test_run.py` |
| 3 | 1 | 1 | M | standard | default | wave 2 | `/Users/botmateusz/workspaces/claude/claude-skills` | `full — repository declares no fast lane` | `full — repository declares no wave lane` | `python3 tools/concurrent_test_run.py` |
| 4 | 2 | 2 | M | high | default | wave 3 | `/Users/botmateusz/workspaces/claude/claude-skills` | `full — repository declares no fast lane` | `full — repository declares no wave lane` | `python3 tools/concurrent_test_run.py` |
| 5 | 1 | 1 | M | high | default | wave 4 | `/Users/botmateusz/workspaces/claude/claude-skills` | `full — repository declares no fast lane` | `full — repository declares no wave lane` | `python3 tools/concurrent_test_run.py` |
| 6 | 1 | 1 | M | high | default | wave 5 | `/Users/botmateusz/workspaces/claude/claude-skills` | `full — repository declares no fast lane` | `full — repository declares no wave lane` | `python3 tools/concurrent_test_run.py` |
| 7 | 1 | 0 | S | high | default | wave 6 | `/Users/botmateusz/workspaces/claude/claude-skills` | `full — repository declares no fast lane` | `full — repository declares no wave lane` | `python3 tools/concurrent_test_run.py` |

## Handoff
- Source: `docs/audits/operator-findings-20260823-2348-suite-speed-and-loop-guard.md`, `docs/audits/operator-findings-20260901-1043-flow-speed-gaps.md`, `docs/audits/operator-findings-20260901-1235-guide-header-enforcement.md`, `docs/audits/operator-findings-20260901-2238-lifecycle-artifact-naming.md`, `docs/audits/operator-findings-20260902-0734-replan-strands-dirty-cards.md`, `docs/audits/operator-findings-20260902-0830-plan-dry-run.md`, and `docs/impl-guides/stranded-work-recovery-impl-guide-20260902-0849.md` as the first attempt this file replaces
- Scope: `docs/audits/operator-findings-20260823-2348-suite-speed-and-loop-guard.md#OP-11`, `docs/audits/operator-findings-20260901-1043-flow-speed-gaps.md#OP-03`, `docs/audits/operator-findings-20260901-1235-guide-header-enforcement.md#OP-01`, `docs/audits/operator-findings-20260901-2238-lifecycle-artifact-naming.md#OP-01`, `docs/audits/operator-findings-20260902-0734-replan-strands-dirty-cards.md#{OP-01,OP-02}`, `docs/audits/operator-findings-20260902-0830-plan-dry-run.md#OP-01`
- State: `planned`
- Evidence: `2762a9d` — 7 cards over 7 distinct original refs across 6 source reports, unchanged from the first attempt; the execution plan is re-composed by colouring the file conflict graph rather than merging its components, giving one card per agent and one genuinely parallel wave; checked with `guide_card_plan_assignments` before commit
- Next: `/start-impl docs/impl-guides/stranded-work-recovery-impl-guide-20260902-0939.md IMPL-5`
