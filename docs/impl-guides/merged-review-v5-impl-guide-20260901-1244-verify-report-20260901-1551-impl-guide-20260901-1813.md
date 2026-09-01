*plumbrule v12.0.1*

# Implementation guide — chapter 1 target-IV repair

**Toolkit version:** 12.0.1
**Source:** `docs/impl-guides/merged-review-v5-impl-guide-20260901-1244-verify-report-20260901-1551.md`
**Generated:** 2026-09-01 18:13:21 CEST
**Severity filter:** low
**Start profile:** default
**Target:** /Users/botmateusz/workspaces/claude/claude-skills
**Base commit:** `62d804a`

## Why this guide exists

`docs/impl-guides/merged-review-v5-impl-guide-20260901-1244-verify-report-20260901-1551.md` verified chapter 1 of the flow-speed delivery and emitted two target `IV-nn` findings. `impl-verify/SKILL.md` routes an emitted target IV through `/impl-guide {exact-verify-report} low` — new finding lineage, not a same-guide repair — so this guide plans those two and nothing else. The two `partial` cards from that same verification, `IMPL-2` and `IMPL-7`, are **not** here: a dirty card row is repaired through the three-argument `/start-impl` form against the original guide, and doing that is a separate round.

`IV-01`'s repair strategy was decided by the operator: the sweep asserts **no new defects since a recorded baseline**, not zero defects. Two alternatives were weighed and rejected and this guide does not reopen them — narrowing the predicate to header rows only (drops 313 of 314 recorded defects, and `IV-02`'s own defect class with them), and repairing every guide (foreclosed for 19 of the 23 by the immutability of already-`verified` cards).

Between the verification and this guide the failing assertion was parked by direct commit `4274a0c`, because it had reddened `markdown-runtime-reader` and with it the `guide-goal-plan`, `implementation`, `verification` and `documentation` staged roles — this guide could not otherwise have been committed. The boundary constant and `tracked_guides_added_after` were kept for `IMPL-78` to build on. That deadlock is itself now a finding, `docs/audits/operator-findings-20260901-1754-gate-reader-deadlock.md#OP-01`, planned as `IMPL-85` in the next guide.

---

### IMPL-78: Hold the guide corpus sweep to a recorded per-guide defect baseline

**Source:** `docs/impl-guides/merged-review-v5-impl-guide-20260901-1244-verify-report-20260901-1551.md#IV-01`
**Severity/Priority:** critical
**Workstream:** E — guide contract enforcement
**Wave:** 1
**Reasoning tier:** standard
**Test baseline:** `python3 tools/concurrent_test_run.py` — `Ran 1912 tests in 253.0s across 47 modules (3 failed)` at `1be48718b9aa2991d71a3c67f9285bbcce2b164e`, recorded in `docs/impl-guides/merged-review-v5-impl-guide-20260901-1244-verify-report-20260901-1551.md#regressions`. The three failing modules there are `tests.test_runtime_execution_contract` (23 failures — this card's subject), `tests.test_skill_behaviour` (10, context-budget drift already planned as `IMPL-72`) and `tests.test_dependency_contract` (1, host toolchain drift). Only documentation commits separate that commit from the planning HEAD `7caa24a1df736bde07e37f52c1731486a9e38a2a`.

#### Context
`IMPL-77` wired the guide-header checker to the real corpus: `test_every_post_rule_guide_satisfies_header_contract` (`tests/test_runtime_execution_contract.py:3422`) walks every path `tracked_guides_added_after(GUIDE_START_PROFILE_BOUNDARY_COMMIT)` (`:1600`, constant and its rationale comment at `:256`) returns and asserts `guide_card_plan_assignments(text)[2] == []` (`:993`, composing `implementation_card_assignments`, `execution_plan_assignments` and `execution_plan_card_assignments` at `:964`).

The wiring is right and the scoping is right; the assertion is not. The reading below measures 36 in-scope guides, 23 of them carrying defects, 23 subtest failures, and the test failing. Every one of those 23 guides is committed, and `tools/lifecycle_gate_dispatch.py`'s fail-stop Python block now starts with `tools/concurrent_test_run.py`, so from this HEAD every staged executable dispatch stops at its first command — for chapters 2 to 5, which have not run yet.

The operator has recorded the decision input for why repair is not the route: of those 23 guides, 19 carry a card marked `verified`, and `references/committed-artifact-repair.md:43` refuses a successor that restates already-verified cards ("competing card histories"), leaving 4 repairable. The decision taken is option B — **the sweep asserts no new defects since a recorded baseline, not zero defects**. Two options were weighed and rejected, and this card does not reopen them: narrowing the predicate to the mandatory-row half (it drops all but one of the recorded defects, and `IV-02`'s own defect class with them), and repairing every guide (foreclosed for 19 of the 23 by immutability).

#### Reading at guide time
- **Read how:** Run this from the repository root (`/Users/botmateusz/workspaces/claude/claude-skills`) on a clean tracked tree, with no arguments and nothing else running: `python3 -c "import sys,unittest;sys.path.insert(0,'.');from tests.test_runtime_execution_contract import tracked_guides_added_after as T, guide_card_plan_assignments as A, GUIDE_START_PROFILE_BOUNDARY_COMMIT as B, ROOT;g=T(B);bad=[q for q in g if A((ROOT/q).read_text(encoding='utf-8'))[2]];r=unittest.TextTestRunner(verbosity=0).run(unittest.defaultTestLoader.loadTestsFromName('tests.test_runtime_execution_contract.RuntimeExecutionContractTests.test_every_post_rule_guide_satisfies_header_contract'));print({'in_scope':len(g),'failing':len(bad),'subtest_failures':len(r.failures),'test_passed':r.wasSuccessful()})"`
- **Value at emission:** `{'in_scope': 36, 'failing': 23, 'subtest_failures': 23, 'test_passed': False}`

#### What to do
1. Record the baseline as a fixture, `tests/fixtures/runtime-execution/guide-plan-defect-baseline.json`, following the shape `tests/fixtures/skill-behaviour/families.json` already uses: `version`, `measured_at_commit`, `note`, and `guides`. `measured_at_commit` is the full SHA `7caa24a1df736bde07e37f52c1731486a9e38a2a` — the planning HEAD, which necessarily predates the commit that adds this guide. `guides` maps each in-scope guide path that carries defects to the exact defect strings `guide_card_plan_assignments(text)[2]` returns for it, in the order the checker returns them. Generate it, never hand-type it:
   `python3 -c "import sys,json;sys.path.insert(0,'.');from tests.test_runtime_execution_contract import tracked_guides_added_after as T, guide_card_plan_assignments as A, GUIDE_START_PROFILE_BOUNDARY_COMMIT as B, ROOT;print(json.dumps({q:A((ROOT/q).read_text(encoding='utf-8'))[2] for q in T(B) if A((ROOT/q).read_text(encoding='utf-8'))[2]},indent=2))"`
   Record no total and no per-guide count: a recorded total that anything asserts turns the ceiling back into an equality, and a count-only record cannot tell a repaired defect from a swapped one.
2. Rewrite the body of `test_every_post_rule_guide_satisfies_header_contract` — same class, same method name, so this card's own reading keeps resolving it — to compare live defects against the baseline, one `subTest` per guide as now. Put the comparison in a pure module-level helper (`guide_plan_baseline_failures(record, live, recorded) -> list[str]`) so every claim below is exercisable without Git: compare `collections.Counter` of live against `collections.Counter` of recorded, and emit one failure message per string whose live count exceeds its recorded count, naming the guide path and that exact string. A guide with no fixture entry is compared against an empty recorded list, which is what makes a post-baseline guide fail on any defect at all.
3. Guard the fixture in the same module, so the ceiling cannot be widened silently. Load it with a duplicate-key-refusing `object_pairs_hook` (copy the four-line `_json_object_without_duplicate_keys` idiom at `tests/test_skill_behaviour.py:1484`, reached through a `FIXTURES` constant like `:117`). Then assert: every fixture key is in the in-scope corpus, failing and naming any key that is not; and every fixture key's **adding commit** is reachable from `measured_at_commit`, failing and naming any key that is not. Expose the path-to-adding-commit map `tracked_guides_added_after` already builds internally (`:1600`) as its own helper so both callers share one `git log --diff-filter=A` walk, and test reachability with the existing `git_lines("rev-list", …)` idiom (`:1588`) the scope filter uses.
4. State and implement the trim, one way only. Add a pure helper `trimmed_guide_plan_baseline(baseline, live)` that intersects each guide's recorded strings with the strings that still occur and drops any entry left empty, and put the exact command that prints the trimmed fixture in the fixture's own `note`. Trimming is optional and never forced: a guide that loses defects, including all of them, does not fail the sweep. Once an entry is trimmed away, rule 2 holds that guide at zero.
5. Change nothing else: do not weaken the four fixture-driven unit tests that pin the defect strings, do not edit `GUIDE_START_PROFILE_BOUNDARY_COMMIT`, do not narrow or replace the `guide_card_plan_assignments(text)[2]` predicate, and do not modify any file under `docs/impl-guides/` that is already tracked.

Follow the pattern in: `tests/test_skill_behaviour.py`'s `FIXTURES` / `load_fixture` / `_json_object_without_duplicate_keys` trio (`:117`, `:1493`, `:1484`) for the fixture contract, and `tracked_guides_added_after` (`:1600`) for the ancestry filter this reuses rather than re-derives.

#### Scope
- Files: `tests/test_runtime_execution_contract.py`
- New files: `tests/fixtures/runtime-execution/guide-plan-defect-baseline.json`
- Dependencies: none

#### Definition of Done
- [ ] This card's `Read how` prints `'subtest_failures': 0` and `'test_passed': True`, with `'failing'` still `23` and `'in_scope'` at least `36` — the recorded debt is held, not repaired, and not hidden.
- [ ] The fixture names guide paths and exact defect strings; it records no total and no per-guide count, and nothing in the module asserts one.
- [ ] An in-scope guide with no fixture entry fails the sweep on any defect, with a message naming the guide and the defect string.
- [ ] A fixture key that is not in the in-scope corpus fails, naming the path; a fixture key whose adding commit is not reachable from `measured_at_commit` fails, naming the path.
- [ ] `measured_at_commit` that the repository cannot resolve is a failure naming it; only an absent Git work tree still reaches the existing `skipTest`.
- [ ] `python3 -m unittest tests.test_runtime_execution_contract` is green, and the module's other 134 tests are unchanged in name and count.
- [ ] `python3 tools/concurrent_test_run.py`'s failing-module set no longer contains `tests.test_runtime_execution_contract`; the two that remain are the recorded pre-existing ones named in the test baseline above.
- [ ] `git diff --name-only` over the round shows no modification to any already-tracked file under `docs/impl-guides/`.
- [ ] Existing tests pass; new tests cover the change; `ruff format --check`, `ruff check` and `mypy` pass.

#### Edge cases
- A guide whose live defect list is a strict subset of its recorded list passes the sweep — the baseline is a ceiling, and equality is never asserted.
- Replacing one recorded defect string with a different string, leaving the count identical, fails and names the unrecorded string; a count-equal swap does not clear the sweep.
- A guide added after `measured_at_commit` that carries a defect fails even if its defects are written into the fixture: the ancestry guard rejects that fixture entry itself, so a post-baseline guide cannot be laundered into the ceiling.
- The guide carrying this card is in scope from the commit that adds it and has no fixture entry, so the sweep requires zero defects from it; the same holds for the replanned guide `IV-02` calls for.
- A guide whose live defect list becomes empty does not fail; its entry stays legal until trimmed, and a trimmed entry cannot be restored without failing the ancestry guard.
- A fixture with the same guide path written twice is refused at load with `duplicate JSON key`, rather than silently taking the last ceiling.
- An empty in-scope corpus still fails on the existing `assertGreater(len(guides), 0, …)`; the baseline does not make a vacuous sweep passable.
- Not testable, and why: that the 19 verified-card guides are in fact permanently unrepairable. That is a policy in `references/committed-artifact-repair.md`, not an observable this suite reads. The fixture records the debt; it does not prove the debt must persist, which is why trimming exists.

#### Test scenarios
- **Unit:** `guide_plan_baseline_failures("g.md", ["a", "b"], ["a", "b", "c"])` returns `[]`; `guide_plan_baseline_failures("g.md", ["a", "z"], ["a", "b"])` returns exactly one message containing both `g.md` and `z`; `guide_plan_baseline_failures("g.md", ["a", "a"], ["a"])` returns exactly one message, so a repeated defect string cannot hide under a single recorded occurrence.
- **Unit:** `guide_plan_baseline_failures("g.md", ["a"], [])` returns one message — the empty-recorded path is what a post-baseline guide is compared against.
- **Unit:** `trimmed_guide_plan_baseline({"g": ["a", "b"]}, {"g": ["a"]})` returns `{"g": ["a"]}`, and `trimmed_guide_plan_baseline({"g": ["a"]}, {"g": []})` returns `{}`.
- **Unit:** the fixture guard, fed a synthetic baseline carrying the key `docs/impl-guides/not-a-tracked-guide-20260101-0000.md`, fails with a message naming that path; fed a key whose adding commit is not in the `rev-list` set of the recorded commit, it fails naming that path.
- **Unit:** the fixture loader raises `ValueError` mentioning `duplicate JSON key` on a two-line JSON object repeating one guide path.
- **Integration:** the card's own `Read how` run from a clean tree prints `'subtest_failures': 0, 'test_passed': True` while `'failing'` stays `23`, and deleting any single guide's entry from a scratch copy of the fixture and re-running the comparator over that guide's live defects returns one message per defect string that guide carries — proving the sweep reads the recorded strings rather than a count.

#### Dependencies
- Blocked by: none — the code this card edits landed and was verified as `IMPL-77` in chapter 1.
- Blocks: nothing formally; until it lands, every staged executable Python dispatch in chapters 2 to 5 stops at its first command.

### IMPL-79: Reissue this delivery's plan with a conforming wave-assignment table, and anchor the check to the guide actually being executed

**Source:** `docs/impl-guides/merged-review-v5-impl-guide-20260901-1244-verify-report-20260901-1551.md#IV-02`
**Severity/Priority:** medium
**Workstream:** E — guide contract enforcement
**Wave:** 1
**Reasoning tier:** standard
**Test baseline:** 1,912 tests collected at `7caa24a` by `PYTHONDONTWRITEBYTECODE=1 python3 -c "import sys,unittest;sys.path.insert(0,'.');s=unittest.defaultTestLoader.discover('tests',top_level_dir='.');c=lambda t:sum(map(c,t)) if isinstance(t,unittest.TestSuite) else 1;print(c(s),unittest.defaultTestLoader.errors)"` → `1912 []`. The whole-tree run is **red** at that commit — `test_every_post_rule_guide_satisfies_header_contract`, 23 subtest failures, `IV-01` — so "existing tests pass" is measured against the tree `IMPL-78` leaves behind, not against `7caa24a`.

#### Context
`docs/impl-guides/merged-review-v5-impl-guide-20260901-1244.md` writes its plan as per-chapter bullet lines (`- Guide execution wave — `economy` (1 cards, parallel): IMPL-4`) under `### Chapter N` headings. None of that shape is what the readers parse. `WAVE_HEADING` (`tests/test_runtime_execution_contract.py:647`) matches only `### Guide execution wave <number>`; `AGENT_ENTRY` (`:640`) and `AGENT_CARD_LIST` (`:653`) match only `- **Agent N — Workstream X: {name}** — IMPL-a, IMPL-b — …`; `execution_plan_assignments` (`:1791`) selects the wave table by its first header cell through `markdown_table` (`:1651`) and returns `execution plan has no wave assignment table` when there is none. `guide_card_plan_assignments` (`:993`) composes those with `execution_plan_card_assignments` (`:964`), which is what turns one missing table into one further defect per unassigned card. The reading below is that composed list for that guide.

That guide is committed and immutable, so its plan half can only be reissued as a new guide, never edited — and the reissued guide is the one this card is a card of. The artifact half of `IV-02` is therefore discharged at authoring time. What is *not* discharged is whether anything ever reads the new plan again. `IMPL-77` wired the corpus sweep `test_every_post_rule_guide_satisfies_header_contract` (`:3422`) over `tracked_guides_added_after(GUIDE_START_PROFILE_BOUNDARY_COMMIT)` (`:1600`, `:256`), and `IV-01`'s repair — `IMPL-78` — narrows the composed half of that predicate to guides added after a second, later boundary commit. A second boundary chosen after this delivery's own guide would drop the guide currently being executed out of the only check that reads it, and the plan would be conforming by assertion again, which is exactly the state `IV-02` names.

There is a second, narrower gap in the same place: `execution_plan_assignments` looks up only the `Guide execution wave`, `Reasoning` and `Start profile` columns, so a table carrying those three satisfies the composed reader while omitting the `Target repository`, `Fast lane`, `Wave lane` and `Full lane` columns that `impl-guide/SKILL.md:438` requires. Those columns are pinned in the *template* by `test_execution_plan_template_records_all_target_test_lanes` (`:4752`) and in no guide.

#### Reading at guide time
- **Read how:** `cd /Users/botmateusz/workspaces/claude/claude-skills && python3 -c "import sys;sys.path.insert(0,'.');from tests.test_runtime_execution_contract import guide_card_plan_assignments;from pathlib import Path;d=guide_card_plan_assignments(Path('docs/impl-guides/merged-review-v5-impl-guide-20260901-1244.md').read_text(encoding='utf-8'))[2];print(len(d), d[:1])"` — run from the repository root on a clean tracked tree
- **Value at emission:** `78 ['execution plan has no wave assignment table']`

#### What to do
1. Confirm, do not manufacture. Run the composed reader over **this delivery's own guide path** (the guide this card is in, not the `…-1244.md` path the reading above names) and record the returned list in the implementation report together with the exact path and the command. It must be `[]`. If it is not, this card fails: the repair is a reissued guide through `/impl-guide`, never an edit of a committed one — record the defect list and stop rather than touching the guide.
2. Add one anchor test to `ExecutionPlanTierTests` in `tests/test_runtime_execution_contract.py`. Select the newest tracked guide by the `-impl-guide-YYYYMMDD-HHMM.md` stamp in its own basename — never by a literal path, never by mtime or a clock. Where several tracked guides share the newest stamp, take all of them.
3. Assert that guide is a **member** of the composed-predicate scope `IMPL-78` introduces, and that `guide_card_plan_assignments(text)[2]` is `[]` for it. The membership half is the point of this card; emptiness alone is already the sweep's job and must not be re-implemented beside it.
4. Assert its wave-assignment table header equals the header parsed out of `impl-guide/SKILL.md`'s execution-plan template — reuse `execution_plan_template()` (`:4705`) and `markdown_table` — and that no row of that table carries an empty cell. Read the header from the template; never transcribe the column names into the test, or the next template change passes silently.
5. Change nothing `IMPL-78` owns: not the boundary constant, not the sweep's predicate, not the four fixture-driven pins. If the anchor is red because the second boundary excludes the newest guide, the repair belongs in that constant and this card records the reading instead of widening its own assertion.
6. In the implementation report, retire the finding's interim instruction: state that chapters 3 to 5 now read their wave composition from the plan, so the "treat each chapter's wave composition as operator-supplied" note `IV-02` prescribed no longer applies.

Follow the pattern in: `test_every_post_rule_guide_satisfies_header_contract` for the skip-without-a-work-tree shape and the `subTest`-per-guide reporting, and `test_execution_plan_template_records_all_target_test_lanes` for reading the template rather than restating it.

#### Scope
- Files: `tests/test_runtime_execution_contract.py`
- New files: none
- Dependencies: none

#### Definition of Done
- [ ] `guide_card_plan_assignments` over this delivery's own committed guide returns `[]`, recorded in the implementation report with the exact path and the command that produced it.
- [ ] Moving the composed-predicate boundary constant `IMPL-78` introduces to a commit that excludes the newest-by-stamp tracked guide makes the new anchor fail, naming that guide.
- [ ] Removing `Fast lane` from the newest guide's wave-table header in a scratch copy makes the anchor fail; the unmodified guide passes.
- [ ] An empty cell in any row of that table makes the anchor fail.
- [ ] `grep -n 'merged-review-v5' tests/test_runtime_execution_contract.py` finds nothing added by this card — the guide is selected by stamp, not by literal path.
- [ ] `test_every_post_rule_guide_satisfies_header_contract` and the fixture-driven pins `IMPL-77` added are byte-identical before and after this card.
- [ ] `python3 tools/concurrent_test_run.py` is green at the result commit, the four coverage floors exit 0, and `ruff format --check`, `ruff check` and `mypy` are clean.

#### Edge cases
- Two tracked guides sharing the newest minute stamp are **both** required to conform; a fixture pair where one conforms and the other omits the table is red, not green on the sorted-first one.
- With no Git work tree, `tracked_guides_added_after` returns `None` and the anchor skips with a named reason rather than failing — the same shape `test_every_post_rule_guide_satisfies_header_contract` already uses.
- A table carrying only `Guide execution wave | Agents | Cards | Complexity | Reasoning | Start profile | Dependencies` passes `guide_card_plan_assignments` and fails this card's header assertion. That divergence is the gap being closed, not a false positive.
- The immutable `…-1244.md` guide still returns 78 defects after this card lands, and the anchor never reddens on it: it is neither newest-by-stamp nor inside the composed scope once `IMPL-78`'s second boundary is in place.
- **The source's recorded observable cannot move.** Its `Read how` is pinned to `…-1244.md`, which is immutable, so the reading prints `78 ['execution plan has no wave assignment table']` after this card as before it. That is a property of the finding's expected effect, not of the implementation; the movable equivalent is the same reader over this delivery's own guide, which is why DoD item 1 records it explicitly. `outcome-review` measures the inadmissibility; this card neither closes nor rewrites it.
- Not testable, and why: that an **uncommitted** guide conforms. The corpus is derived from `git ls-files`/`git log`, so an untracked guide is invisible to every assertion here — the same blindness `CLAUDE.md` records for staged content gates. Nothing in this card can see a file the corpus does not contain.

#### Test scenarios
- **Unit:** given a fixture guide text whose wave-table header drops `Fast lane`, the header assertion fails and its message names the missing cell; with the full template header it passes.
- **Unit:** with the composed-predicate boundary temporarily bound to a commit that is a descendant of the newest guide's adding commit, the membership assertion fails naming that guide; restored to `IMPL-78`'s value it passes.
- **Unit:** a fixture corpus with two guides sharing the newest stamp, one conforming and one carrying no `### Guide execution wave <n>` heading, fails and names the non-conforming path.
- **Integration:** `python3 -m unittest tests.test_runtime_execution_contract` is green at the result commit with this delivery's guide committed, and the composed reader over that guide's exact path returns `[]`.

#### Dependencies
- Blocked by: IMPL-78 — the narrowed composed-predicate scope and its second boundary constant are IMPL-78's deliverable, and the whole-tree Python gate is red until it lands, so this card cannot measure a green baseline before it.
- Blocks: nothing — but chapters 3, 4 and 5 read their wave composition from the plan only because this card holds that plan inside the check.

---

## Execution plan

Resolve runtime and workspace mode per `references/runtime-execution.md`. Both cards own the same file and `IMPL-79` is blocked by `IMPL-78`, so they compose into one sequential agent rather than two parallel ones; no wave here is mixed-tier.

### Guide execution wave 1 — `standard` (sequential)
- **Agent 1 — Workstream E: guide contract enforcement** — IMPL-78, IMPL-79 — files: `tests/test_runtime_execution_contract.py`, `tests/fixtures/runtime-execution/*` — complexity: M — reasoning: standard

### Guide execution wave 2 (sequential) — Integration
- Verify both cards together, run the full gate block once, resolve conflicts

The lane cells below are fail-closed. This repository publishes its gate block in `CLAUDE.md` but declares no `fast` or `wave` lane, so each cell records the full lane and the reason, exactly as the contract requires of a missing declaration.

| Guide execution wave | Agents | Cards | Complexity | Reasoning | Start profile | Dependencies | Target repository | Fast lane | Wave lane | Full lane |
|-------|--------|-------|------------|-----------|---------------|---------------|--------------------|-----------|-----------|-----------|
| 1 | 1 | 2 | M | standard | default | none | `/Users/botmateusz/workspaces/claude/claude-skills` | `full — repository declares no fast lane` | `full — repository declares no wave lane` | `python3 tools/concurrent_test_run.py` |
| 2 | 1 | 0 | S | standard | default | wave 1 | `/Users/botmateusz/workspaces/claude/claude-skills` | `full — repository declares no fast lane` | `full — repository declares no wave lane` | `python3 tools/concurrent_test_run.py` |

## Handoff
- Source: `docs/impl-guides/merged-review-v5-impl-guide-20260901-1244-verify-report-20260901-1551.md`
- Scope: `docs/impl-guides/merged-review-v5-impl-guide-20260901-1244-verify-report-20260901-1551.md#{IV-01,IV-02}`
- State: `planned`
- Evidence: `62d804a` — two cards over the two target IVs that verification emitted; `IV-01`'s strategy is the operator's recorded decision; the failing assertion is parked at `4274a0c` so every Markdown gate reader is green and this guide can pass its own role gate
- Next: `/start-impl docs/impl-guides/merged-review-v5-impl-guide-20260901-1244-verify-report-20260901-1551-impl-guide-20260901-1813.md IMPL-78,IMPL-79`
