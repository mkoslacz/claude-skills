*plumbrule v12.0.1*

# Implementation guide — merged review v6, one waved chapter

**Toolkit version:** 12.0.1
**Source:** `docs/audits/merged-review-v6.md`
**Generated:** 2026-09-03 22:34:01 CEST
**Severity filter:** medium
**Start profile:** default
**Target:** /Users/botmateusz/workspaces/claude/claude-skills
**Base commit:** `de1c0601ebcba537155eb835f3136d59dcdb78b6`

## What this guide carries

One chapter, six waves, 32 cards over 44 exact source refs: the 5 `❌ crit.` and 33 `⚠️ med.` `IV`
rows of `docs/impl-guides/merged-review-v5-impl-guide-20260901-1818-verify-report-20260903-2044.md`,
and all 6 `OP` rows of the four operator-findings reports the projection carries. Every card names
its own exact `path#ID` refs; the projection row is never a source.

### What the severity filter excludes

The filter is `medium`, so six `💡 low` rows get no card and **stay open in their source report**:
`#IV-39`, `#IV-40`, `#IV-41`, `#IV-42`, `#IV-43`, `#IV-44`. Three of them (`#IV-41`, `#IV-42`,
`#IV-43`) belong to the 20-row `Green test that cannot be turned red` class below; they are excluded
by severity, not by merit, and `tests/test_guide_me_contract.py` and
`tests/test_tests_review_contract.py` are therefore owned by no card here. Raising the filter to
`low` is the only way to plan them, and that is an operator call.

### The dead-assertion class is merged, and no identity is lost

17 of the 44 planned refs carry the source's own `Type` cell `Green test that cannot be turned red`.
They are one root cause — an assertion is green and no mutation of its subject can redden it — with
17 separate anchors. They become **seven** cards, grouped by the mechanism that makes each
unfalsifiable, and every card lists every ref it addresses as its own `**Source:**` line:

| Card | Mechanism | Refs |
|---|---|---|
| `IMPL-9` | the fixture corpus cannot distinguish the mutation | `IV-27`, `IV-31`, `IV-38` |
| `IMPL-11` | a branch or fallback rung no test reaches | `IV-33`, `IV-34`, `IV-35`, `IV-36` |
| `IMPL-12` | the recorded reader reads a proxy, not the subject | `IV-22`, `IV-24` |
| `IMPL-17` | the reader is scoped to a line, or a disjunct is dead | `IV-28`, `IV-37` |
| `IMPL-21` | a presence assertion a second occurrence satisfies | `IV-23`, `IV-29`, `IV-30` |
| `IMPL-27` | a guard bound to a fixture key that was never written | `IV-25`, `IV-26` |
| `IMPL-29` | a DoD condition that was already false when its card started | `IV-32` |

## The wave axis used here, and why it is not tier

Waves are composed by **file-disjointness AND logic**, per
`docs/audits/operator-findings-20260903-2109-wave-axis-logic.md#OP-01`. Three relations file
ownership cannot see are derived for every pair before packing, and each is named on the wave that
carries it:

1. **A card's test READS a file it does not own** → the reading card takes a later wave than the
   writing card, so the reader runs against final text.
2. **A card RECORDS a measurement over another card's bytes** → it runs after *every* byte-changing
   sibling, never beside one.
3. **A card EXTENDS an artifact another card CREATES this round** → both share **one agent**. A
   later wave is wrong, because a later wave means committed and a committed lifecycle artifact is
   immutable.

Fail closed: a pair whose relation cannot be derived shares an agent or takes an ordered wave; it
never runs concurrently on the assumption that disjoint paths are enough.

**Tier is a per-agent property here, not the wave axis.** The current execution-plan reader
(`execution_plan_assignments` in `tests/test_runtime_execution_contract.py`) admits exactly one
`Reasoning` value per wave row and refuses an agent whose tier disagrees with it, so a mixed wave is
resolved to one tier with the uplift named beside it, rather than split into another wave. The
`…-1818` guide made tier the axis and paid 34 waves for 75 cards; this plan pays 6 for 32. `IMPL-1`
and `…-1905.md#IMPL-86` between them remove the need for that resolution.

## Triage notes

- **No finding was rejected and no `landed` row is proposed by this guide.** Every row the filter
  admits became a card. `IMPL-22` and `IMPL-24` *plan* the two `landed` rows that `#IV-01` and
  `#IV-12` ask for; writing them is delivery work with named mandatory cells, not a triage decision
  taken here. `impl-guide` writes no `## Finding decisions` row and none is written.
- **`#IV-02` is not re-triaged.** Its own recommendation frames it as an operator decision between
  executing `docs/impl-guides/merged-review-v5-impl-guide-20260901-1905.md#IMPL-86` and rejecting
  `docs/audits/operator-findings-20260901-1850-wave-axis-and-per-card-tier.md#OP-01`. The operator
  decided to execute. `IMPL-86` is **not re-planned or re-minted here**: it stays a card of its own
  guide, and Agent B executes it from that guide in wave 1 alongside `IMPL-1`, because both edit
  `impl-guide/SKILL.md` Step 4 — the logic half and the tier half of one repair. `IMPL-23` records
  the head decision.

### Cycle count — an operator gate that fired

`docs/audits/operator-findings-20260903-1405-staged-gate-runs-whole-modules.md#OP-01` (`IMPL-15`)
names a subject two earlier cycles already named, so the second arm of the repeat-subject gate
fires. Stated, not silently passed:

| Prior cycle | What it changed | What it emitted about the subject afterwards |
|---|---|---|
| `docs/audits/operator-findings-20260903-1318-report-sweep-cost.md` | nothing landed under its own identity | superseded — the `-1405` report says so in its own preamble |
| `docs/audits/operator-findings-20260903-1355-report-sweep-cost.md` | commit `e8beaf8` — the memoisation, `tests/test_report_content_contract.py` +196/-7 and `tools/lifecycle_gate_dispatch.py` +25 | still `unplanned … no guide` in the open set; `#IV-01` is the finding about that |

**Accumulated cost:** two cycles that each emitted a fresh finding, one of which shipped production
code that is still unclosed, and the operator's wait did not move — the `-1405` report measures the
memoisation as removing about 111 s of roughly 360 s while reducing no tests. What the count is
evidence of is that **the subject is not converging**, not that this cycle will land it. The third
arm does **not** fire: `e8beaf8` changed a tool and a test, not only this lineage's own reports.
The operator's standing instruction for this chapter names card A explicitly, so the card is
written; the count is recorded here so the cost is visible rather than emergent.

## New patterns this guide introduces

| Pattern | Created by | Location | Used by |
|---|---|---|---|
| Derived per-artifact / corpus / reader-control test classification, opted into by the test | IMPL-15 | `tests/test_report_content_contract.py`, `tools/lifecycle_gate_dispatch.py` | IMPL-15, IMPL-16, IMPL-17 |
| Three named logical wave relations, derivable and fail-closed | IMPL-1 | `impl-guide/SKILL.md` Step 4 | IMPL-1, IMPL-2, IMPL-3, `…-1905.md#IMPL-86` |
| A delegated runtime's returned values as a claim set requiring independent re-measurement | IMPL-18 | `references/runtime-execution.md` `## Delegated execution` | IMPL-18, IMPL-19, IMPL-20 |
| Gate execution bounded to once per artifact, with the orchestrator's integrated run as the verdict of record | IMPL-4 | `references/worker-execution-protocol.md`, `start-impl/SKILL.md` | IMPL-4, IMPL-5, IMPL-6 |
| One decisions/findings report of record per round, created once and extended in one agent | IMPL-22 | `docs/audits/operator-decisions-*.md`, `docs/audits/operator-findings-*.md` | IMPL-22, IMPL-23, IMPL-24, IMPL-26, IMPL-29 |

Cards creating these run before the cards using them; the execution plan reflects it.

---

### IMPL-1: Name the three logical wave relations in Step 4 and make each derivable

**Source:** `docs/audits/operator-findings-20260903-2109-wave-axis-logic.md#OP-01`
**Source:** `docs/audits/operator-findings-20260903-2109-wave-axis-logic.md#OP-02`
**Severity/Priority:** high
**Workstream:** B — Wave axis
**Wave:** 1
**Reasoning tier:** high
**Test baseline:** `Ran 2392 tests in 256.6s across 51 modules (2 failed)`, exit 1 — `python3 tools/concurrent_test_run.py` with Node 22 on `PATH`, measured at `16aa807d5b5ece70ec951d9e2f4432cb3509c095` and recorded in `docs/impl-guides/merged-review-v5-impl-guide-20260901-1818-verify-report-20260903-2044.md#IV-05`. `git diff --name-only 16aa807..de1c060` returns only `docs/` paths, so the figure still holds at this guide's base `de1c0601ebcba537155eb835f3136d59dcdb78b6`. The two red modules are `tests.test_dependency_contract` (host pin drift, planned as IMPL-13) and `tests.test_project_context_contract` (the `learn-project` breach, planned as IMPL-28).

#### Context
`impl-guide/SKILL.md:239` already says "Group the cards by file ownership **and dependencies**", so
the rule exists as prose and nothing derives it. Four collisions in the `-1818` round were invisible
to a file-ownership packer, and two of them cost integrator repairs (`bd6263d`, and the
`IMPL-53`/`IMPL-54` same-agent merge). A card that only rewrites that sentence changes nothing —
the source says so explicitly.

#### Reading at guide time
`Read how` (verbatim from the source report): `python3 -c "import re,pathlib;t=pathlib.Path('impl-guide/SKILL.md').read_text();s=t.split('### Step 4:')[1].split('### Step 5:')[0];f=lambda p:len(re.findall(p,s,re.I));print({'reads_a_file_it_does_not_own':f('does not own')+f('not its own'),'measures_a_siblings_bytes':f(r'measure[^.]{0,80}byte')+f(r'record[^.]{0,80}byte'),'extends_a_created_artifact':f(r'extend[^.]{0,90}creat'),'same_agent_packing_rule':f(r'same agent[^.]{0,120}extend')+f(r'extend[^.]{0,120}same agent')+f(r'same agent[^.]{0,120}immutab'),'fail_closed':f('fail clos')})"` — run from the repository root
`Value at emission:` `{'reads_a_file_it_does_not_own': 0, 'measures_a_siblings_bytes': 0, 'extends_a_created_artifact': 0, 'same_agent_packing_rule': 0, 'fail_closed': 0}`

`Read how` for `#OP-02` (verbatim): `python3 -c "import re,pathlib;t=pathlib.Path('impl-guide/SKILL.md').read_text();s=t.split('## EXECUTION PLAN')[1];f=lambda p:len(re.findall(p,s,re.I));print({'relation_fields':f('relation')+f('forced by')+f('ordered because')})"` — run from the repository root
`Value at emission:` `{'relation_fields': 0}`

#### What to do
1. In `impl-guide/SKILL.md` Step 4, name the three relations and state what each card already
   declares that lets a planner derive it — `- Files:`, the DoD, and `#### Test scenarios`.
2. State the two distinct consequences separately: *reads-a-file-it-does-not-own* and
   *measures-a-sibling's-bytes* order waves; *extends-an-artifact-a-sibling-creates* packs both
   cards into **one agent**, because a later wave means committed and committed means immutable.
3. State the fail-closed rule: an underivable pair shares an agent or takes an ordered wave.
4. In `## EXECUTION PLAN`, require the emitted plan to name, per ordered pair or shared agent,
   which relation forced it.
5. Add the contract assertions to `tests/test_runtime_execution_contract.py` beside the existing
   Step 4 and execution-plan readers.
Follow the pattern in: the existing Step 4 tier/profile rules and their assertions in the same
test module.

#### Scope
- Files: `impl-guide/SKILL.md`, `tests/test_runtime_execution_contract.py`
- New files: none
- Dependencies: none

#### Definition of Done
- [ ] The `#OP-01` reader above returns a non-zero count for all five keys.
- [ ] The `#OP-02` reader above returns a non-zero `relation_fields` count.
- [ ] Deleting the same-agent sentence for *extends-a-created-artifact* reddens
      `tests.test_runtime_execution_contract`; deleting the fail-closed sentence reddens it too.
- [ ] `python3 tools/skill_payload_budget.py` exits 0 with `impl-guide` under the 50,000-byte hard cap.
- [ ] Existing tests pass; new tests cover the change; `ruff format --check`, `ruff check`, `mypy` pass.

#### Edge cases
- A pair whose relation cannot be derived is packed into one agent or an ordered wave, never
  concurrently — the text states the disposition, not merely that the case exists.
- The *extends* relation never resolves to a later wave, in any wording of Step 4.
- Rewriting `:239`'s sentence alone leaves all five reader keys at 0, so it cannot satisfy this card.

#### Test scenarios
- **Unit:** with the same-agent packing sentence deleted from Step 4, the Step 4 contract test fails
  naming the missing relation; with it present it passes.
- **Integration:** `execution_plan_assignments` still parses this guide's own plan with zero
  defects after the template gains the relation field.

#### Dependencies
- Blocked by: none
- Blocks: IMPL-2, IMPL-3, IMPL-21

### IMPL-2: Refuse a plan whose dependency graph disagrees with its own wave order

**Source:** `docs/impl-guides/merged-review-v5-impl-guide-20260901-1818-verify-report-20260903-2044.md#IV-11`
**Severity/Priority:** ⚠️ med.
**Workstream:** B — Wave axis
**Wave:** 1
**Reasoning tier:** high
**Test baseline:** `Ran 2392 tests in 256.6s across 51 modules (2 failed)`, exit 1 — `python3 tools/concurrent_test_run.py` with Node 22 on `PATH`, measured at `16aa807d5b5ece70ec951d9e2f4432cb3509c095` and recorded in `docs/impl-guides/merged-review-v5-impl-guide-20260901-1818-verify-report-20260903-2044.md#IV-05`. `git diff --name-only 16aa807..de1c060` returns only `docs/` paths, so the figure still holds at this guide's base `de1c0601ebcba537155eb835f3136d59dcdb78b6`. The two red modules are `tests.test_dependency_contract` (host pin drift, planned as IMPL-13) and `tests.test_project_context_contract` (the `learn-project` breach, planned as IMPL-28).

#### Context
The `-1818` guide schedules a declared blocker in a later wave than the card it blocks on 20 distinct
edges (21 occurrences), with 11 further edges asymmetric between `- Blocked by:` and `- Blocks:`.
Three inversions were hand-corrected at launch; the other 17 shipped. A packer that reads only
`Blocked by:` cannot see `IMPL-83`'s `Blocks: IMPL-13`.

#### Reading at guide time
`Read how` (verbatim from the source report): `python3 -c "import re;t=open('docs/impl-guides/merged-review-v5-impl-guide-20260901-1818.md').read();parts=re.split(r'(?m)^### (IMPL-[0-9]+)',t)[1:];pairs=list(zip(parts[0::2],parts[1::2]));wave={c:int(m.group(1)) for c,b in pairs if (m:=re.search(r'[*][*]Wave:[*][*]\s*([0-9]+)',b))};blocked={c:(re.findall(r'IMPL-[0-9]+',m.group(1)) if (m:=re.search(r'- Blocked by:(.*)',b)) else []) for c,b in pairs};print(sum(1 for c,bs in blocked.items() for b in bs if b in wave and c in wave and wave[b]>wave[c]))"`
`Value at emission:` `21` inverted occurrences over 20 distinct edges

#### What to do
1. Extend the plan reader so it builds the dependency graph from **both** `- Blocked by:` and
   `- Blocks:`, and emits a defect for every edge whose blocker sits in a later wave and for every
   asymmetric pair.
2. State the refusal in `impl-guide/SKILL.md` Step 4 point 3, which already says to re-check the
   graph but names no reader.
Follow the pattern in: `guide_card_plan_assignments` and `guide_plan_baseline_failures` in
`tests/test_runtime_execution_contract.py`, which already reconcile cards against the plan and hold
known defects as a per-guide ceiling.

#### Scope
- Files: `impl-guide/SKILL.md`, `tests/test_runtime_execution_contract.py`
- New files: none
- Dependencies: none

#### Definition of Done
- [ ] The reader returns 21 inverted occurrences over 20 distinct edges for
      `docs/impl-guides/merged-review-v5-impl-guide-20260901-1818.md`, and 0 for this guide.
- [ ] The reader reports the 11 asymmetric `Blocked by:` / `Blocks:` edges of that same guide.
- [ ] Existing committed guides keep their recorded ceilings in
      `tests/fixtures/runtime-execution/guide-plan-defect-baseline.json`; no ceiling is raised to
      admit a live defect this card can see.
- [ ] Existing tests pass; new tests cover the change; lint and `mypy` pass.

#### Edge cases
- A card declaring `Blocks: IMPL-X` with `IMPL-X` in an earlier wave is a defect even when
  `IMPL-X`'s own `Blocked by:` omits it.
- `- Blocked by: none` and `- Blocks: nothing` produce no edge and no defect.
- A blocker and its blocked card in the **same** wave and the same agent is not an inversion.

#### Test scenarios
- **Unit:** a synthetic guide with one card at wave 2 declaring `Blocks: IMPL-9` where `IMPL-9` is
  at wave 1 produces exactly one inversion defect naming both IDs.
- **Integration:** run over every committed guide, the reader's live defect multiset stays within the
  recorded per-guide ceilings and this guide contributes none.

#### Dependencies
- Blocked by: IMPL-1
- Blocks: nothing

### IMPL-3: A reading that reports concurrent pairs later repaired together, and `unmeasurable` without tags

**Source:** `docs/audits/operator-findings-20260903-2109-wave-axis-logic.md#OP-03`
**Severity/Priority:** medium
**Workstream:** B — Wave axis
**Wave:** 1
**Reasoning tier:** high
**Test baseline:** `Ran 2392 tests in 256.6s across 51 modules (2 failed)`, exit 1 — `python3 tools/concurrent_test_run.py` with Node 22 on `PATH`, measured at `16aa807d5b5ece70ec951d9e2f4432cb3509c095` and recorded in `docs/impl-guides/merged-review-v5-impl-guide-20260901-1818-verify-report-20260903-2044.md#IV-05`. `git diff --name-only 16aa807..de1c060` returns only `docs/` paths, so the figure still holds at this guide's base `de1c0601ebcba537155eb835f3136d59dcdb78b6`. The two red modules are `tests.test_dependency_contract` (host pin drift, planned as IMPL-13) and `tests.test_project_context_contract` (the `learn-project` breach, planned as IMPL-28).

#### Context
The `-1818` round's `IMPL-53`/`IMPL-54` collision is recorded as an orchestrator packing error only
because a human noticed. Nothing derives it, so a packing error is invisible except as a repair
commit nobody attributes to it.

#### Reading at guide time
`Read how` (verbatim from the source report): `python3 -c "import pathlib,re;ps=list(pathlib.Path('.').glob('*/SKILL.md'))+list(pathlib.Path('references').glob('*.md'));f=lambda t,p:len(re.findall(p,t,re.I));print({'files_with_a_concurrent_pair_reading':sum(1 for p in ps if f(p.read_text(encoding='utf-8'),'scheduled concurrently')+f(p.read_text(encoding='utf-8'),'concurrent pair')+f(p.read_text(encoding='utf-8'),'repair commit touching both'))})"` — run from the repository root
`Value at emission:` `{'files_with_a_concurrent_pair_reading': 0}`

#### What to do
1. Add the round-completion reading to `outcome-review/SKILL.md`: report every pair of cards that
   ran concurrently in one wave and later required a repair commit touching both.
2. Make the absence of per-wave tags produce the word `unmeasurable`, naming the missing tags —
   never `0`, which reads as "no collisions".
3. Assert both branches in `tests/test_outcome_review_achieved_contract.py`.

#### Scope
- Files: `outcome-review/SKILL.md`, `tests/test_outcome_review_achieved_contract.py`
- New files: none
- Dependencies: none

#### Definition of Done
- [ ] The reader above returns at least 1 for `files_with_a_concurrent_pair_reading`, and the file it
      counts carries an actual reading rather than the phrase alone.
- [ ] With the per-wave tags absent, the reading's own recorded output is `unmeasurable` naming the
      tags it wanted; a `0` in that state is a defect the test catches.
- [ ] Existing tests pass; new tests cover the change; lint and `mypy` pass.

#### Edge cases
- Tags present and no repair commit touching a concurrent pair reports `0 collisions`, which is a
  different string from `unmeasurable`.
- A repair commit touching two cards that ran in **different** waves is not reported.
- Deleting the `unmeasurable` branch reddens the contract test rather than silently degrading to `0`.

#### Test scenarios
- **Unit:** given a tagless round record, the reading returns `unmeasurable` and names the absent tags.
- **Integration:** given a fixture round with tags and one repair commit touching two same-wave
  cards, the reading names exactly that pair.

#### Dependencies
- Blocked by: IMPL-1
- Blocks: IMPL-17

### IMPL-4: Bound how many times an agent may re-run its own gates

**Source:** `docs/audits/operator-findings-20260903-1444-agents-reverify-in-a-loop.md#OP-01`
**Severity/Priority:** high
**Workstream:** C — Worker and report discipline
**Wave:** 1
**Reasoning tier:** high
**Test baseline:** `Ran 2392 tests in 256.6s across 51 modules (2 failed)`, exit 1 — `python3 tools/concurrent_test_run.py` with Node 22 on `PATH`, measured at `16aa807d5b5ece70ec951d9e2f4432cb3509c095` and recorded in `docs/impl-guides/merged-review-v5-impl-guide-20260901-1818-verify-report-20260903-2044.md#IV-05`. `git diff --name-only 16aa807..de1c060` returns only `docs/` paths, so the figure still holds at this guide's base `de1c0601ebcba537155eb835f3136d59dcdb78b6`. The two red modules are `tests.test_dependency_contract` (host pin drift, planned as IMPL-13) and `tests.test_project_context_contract` (the `learn-project` breach, planned as IMPL-28).

#### Context
The `-1818` round's implementation-report agent ran `tests.test_report_content_contract` 24 times and
`tools/lifecycle_gate_dispatch.py` 12 times — 36 runs of the repository's slowest module, measured at
864 s, 1,508 s and 1,711 s per run. The sampled results were `OK`: a re-verification loop confirming
an unchanged verdict, not a repair loop. `references/worker-execution-protocol.md` mentions gates 15
times and bounds repetition nowhere.

#### Reading at guide time
`Read how` (verbatim from the source report): `python3 -c "import re,pathlib;t=pathlib.Path('references/worker-execution-protocol.md').read_text(encoding='utf-8');print({'gate_mentions':len(re.findall(r'gate',t,re.I)),'repetition_bounds':len(re.findall(r'once per (?:card|artifact)|only once|do not re-?run',t,re.I))})"` — run from the repository root
`Value at emission:` `{'gate_mentions': 15, 'repetition_bounds': 0}`

#### What to do
1. In `references/worker-execution-protocol.md`, bound gate execution to **once per artifact at the
   end of the card**, and state that a re-run is admissible only after a change that could alter the
   result.
2. State that the orchestrator's run on the integrated tree is the **verdict of record**, so an
   agent's green run on its own worktree never is.
3. Mirror the bound in `start-impl/SKILL.md`'s gate instructions so a worker reading only the skill
   sees it.
4. Do **not** bound the breadth of a single pass. Five cards in that round broke guards in modules
   they did not own and the fix was agents running a module outside their named set; the bound is on
   repetition of an unchanged verdict only.

#### Scope
- Files: `references/worker-execution-protocol.md`, `start-impl/SKILL.md`, `tests/test_lightweight_contract.py`
- New files: none
- Dependencies: none

#### Definition of Done
- [ ] The reader above returns a non-zero `repetition_bounds`.
- [ ] Both files carry the verdict-of-record sentence, and a test asserts the pair rather than one copy.
- [ ] The protocol still permits a worker to run a module outside its named set in one pass; a test
      asserts that permission survives.
- [ ] Existing tests pass; new tests cover the change; lint and `mypy` pass.

#### Edge cases
- An agent that changed a file after its gate run may run the gate again; the text licenses exactly
  that and the test reads the licensing clause.
- Deleting the verdict-of-record sentence from either copy reddens the contract test.
- The bound never reads as "run fewer tests in one pass" — a mutation narrowing breadth reddens the
  permission assertion.

#### Test scenarios
- **Unit:** with the once-per-artifact clause removed from the protocol, the contract test fails and
  names the missing bound.
- **Integration:** `start-impl/SKILL.md` and `references/worker-execution-protocol.md` agree on the
  bound and the verdict-of-record sentence; changing one alone reddens the test.

#### Dependencies
- Blocked by: none
- Blocks: IMPL-30

### IMPL-5: Make the whole-tree reading a precondition of the implementation report

**Source:** `docs/impl-guides/merged-review-v5-impl-guide-20260901-1818-verify-report-20260903-2044.md#IV-05`
**Severity/Priority:** ❌ crit.
**Workstream:** C — Worker and report discipline
**Wave:** 1
**Reasoning tier:** high
**Test baseline:** `Ran 2392 tests in 256.6s across 51 modules (2 failed)`, exit 1 — `python3 tools/concurrent_test_run.py` with Node 22 on `PATH`, measured at `16aa807d5b5ece70ec951d9e2f4432cb3509c095` and recorded in `docs/impl-guides/merged-review-v5-impl-guide-20260901-1818-verify-report-20260903-2044.md#IV-05`. `git diff --name-only 16aa807..de1c060` returns only `docs/` paths, so the figure still holds at this guide's base `de1c0601ebcba537155eb835f3136d59dcdb78b6`. The two red modules are `tests.test_dependency_contract` (host pin drift, planned as IMPL-13) and `tests.test_project_context_contract` (the `learn-project` breach, planned as IMPL-28).

#### Context
An 82-file, +15,003/-500-line, 98-commit round shipped with `Final tests: unavailable` and four of
five coverage floors `unavailable`. `IMPL-66` DoD item 9 required that reading and `## Deviations
from plan` item 8 deferred it. Two regressions (`#IV-03`, `#IV-04`) shipped precisely because nobody
looked. A card can be deferred; a report precondition cannot.

#### Reading at guide time
`Read how` (verbatim from the source report): From the repository root, with `PYTHONPATH` left intact and `/usr/local/Cellar/node@22/22.22.3/bin` first on `PATH`, run `python3 tools/concurrent_test_run.py; echo suite_exit=$?` and read the trailing `Ran … across … modules` line together with that status.
`Value at emission:` `Ran 2392 tests in 256.6s across 51 modules (2 failed)`, `suite_exit=1` — the first such reading taken at or after the result commit

#### What to do
1. In `start-impl/SKILL.md`, move the whole-tree obligation out of any card's DoD and into the
   implementation report's own preconditions: the report is not admissible without a whole-tree
   reading taken at or after its declared result commit.
2. Require the **exact measurement commit** beside every baseline figure the report records.
3. Give it a reader: the report-content contract already parses implementation reports, so assert
   that a report whose reading names no measurement commit, or names one that is not an ancestor of
   the declared result commit, is refused.

#### Scope
- Files: `start-impl/SKILL.md`, `tests/test_report_content_contract.py`
- New files: none
- Dependencies: none

#### Definition of Done
- [ ] `start-impl/SKILL.md` states the precondition and the measurement-commit requirement, and a
      test asserts both sentences.
- [ ] A fixture implementation report recording `Final tests: unavailable` is refused by the reader
      with a message naming the missing whole-tree reading.
- [ ] A fixture report whose measurement commit is not an ancestor of its result commit is refused.
- [ ] Existing tests pass; new tests cover the change; lint and `mypy` pass.

#### Edge cases
- A report whose reading is red is still admissible — the precondition is that the reading exists and
  is dated, not that it is green.
- A baseline figure carried forward from an earlier round must name that round's commit; a figure
  with no commit is refused.
- Deleting the precondition sentence reddens the contract test rather than leaving the reader silent.

#### Test scenarios
- **Unit:** the reader refuses a report with `Final tests: unavailable` and accepts the same report
  once a dated whole-tree reading is added.
- **Integration:** every committed implementation report either satisfies the new precondition or is
  recorded as a known pre-existing gap with its ceiling, so the sweep does not retroactively fail.

#### Dependencies
- Blocked by: none
- Blocks: nothing

### IMPL-6: Give the worker-terminal-receipt obligation a reader that runs

**Source:** `docs/impl-guides/merged-review-v5-impl-guide-20260901-1818-verify-report-20260903-2044.md#IV-06`
**Severity/Priority:** ⚠️ med.
**Workstream:** C — Worker and report discipline
**Wave:** 1
**Reasoning tier:** high
**Test baseline:** `Ran 2392 tests in 256.6s across 51 modules (2 failed)`, exit 1 — `python3 tools/concurrent_test_run.py` with Node 22 on `PATH`, measured at `16aa807d5b5ece70ec951d9e2f4432cb3509c095` and recorded in `docs/impl-guides/merged-review-v5-impl-guide-20260901-1818-verify-report-20260903-2044.md#IV-05`. `git diff --name-only 16aa807..de1c060` returns only `docs/` paths, so the figure still holds at this guide's base `de1c0601ebcba537155eb835f3136d59dcdb78b6`. The two red modules are `tests.test_dependency_contract` (host pin drift, planned as IMPL-13) and `tests.test_project_context_contract` (the `learn-project` breach, planned as IMPL-28).

#### Context
`start-impl/SKILL.md` says one canonical `worker-terminal-receipt-v1` per worker must be collected
before cherry-pick, merge or report integration, and that missing or malformed records "stop the
wave". The `-1818` round ran roughly 38 waves and collected zero; the sweep over 91 preserved agent
records returned 0. `tools/worker_terminal_record.py` was delivered by that same round and never
invoked on a worker of it. A prose rule a 75-card delivery walks past reads as evidence to a later
reviewer.

#### Reading at guide time
`Read how` (verbatim from the source report): `python3 -c "import pathlib;q=chr(34);root=pathlib.Path('/Users/botmateusz/.claude/projects/-Users-botmateusz-workspaces-claude-claude-skills');key=q+'schema'+q;want='worker-terminal-receipt-v1';n=sum(1 for f in root.rglob('agent-*.jsonl') if want in f.read_text(errors='ignore') and key in f.read_text(errors='ignore'));print('transcripts carrying a canonical receipt object:',n)"`
`Value at emission:` `transcripts carrying a canonical receipt object: 0` over 691 preserved agent transcripts

#### What to do
Choose one and record which: either give the obligation a wave-gate invocation whose **exit status is
the wave's own result**, in the shape `IMPL-74` established for mandated gates, or downgrade the
sentence in `start-impl/SKILL.md` to what it actually is — an optional record with no enforcement.
Do not leave the current wording, which claims enforcement that does not exist.

#### Scope
- Files: `start-impl/SKILL.md`, `tools/worker_terminal_record.py`, `tests/test_worker_terminal_record.py`
- New files: none
- Dependencies: none

#### Definition of Done
- [ ] Either a wave gate exists whose non-zero exit stops the wave and a test proves a missing record
      produces that exit, or `start-impl/SKILL.md` no longer claims the wave stops — a test asserts
      whichever branch was taken, and the choice is recorded in `## Deviations from plan` if it
      differs from the source's first option.
- [ ] `tools/worker_terminal_record.py` is invoked at least once by the suite on a synthetic worker.
- [ ] Existing tests pass; new tests cover the change; lint and `mypy` pass.

#### Edge cases
- A duplicate record for one worker is refused with a message naming the worker, not silently deduped.
- A live (unterminated) record is refused; a terminated one is admitted.
- If the downgrade branch is taken, no remaining sentence in `start-impl/SKILL.md` says a missing
  record stops anything — a test greps for the claim and fails if it survives.

#### Test scenarios
- **Unit:** with one worker's record missing, the gate call exits non-zero and names that worker.
- **Integration:** a two-worker synthetic wave with both records present passes the gate and the
  wave proceeds; removing either record fails it.

#### Dependencies
- Blocked by: none
- Blocks: nothing

### IMPL-7: Restore the published `finding_guard.py` coverage floor

**Source:** `docs/impl-guides/merged-review-v5-impl-guide-20260901-1818-verify-report-20260903-2044.md#IV-03`
**Severity/Priority:** ❌ crit.
**Workstream:** D — Lossless guard and phase contract
**Wave:** 1
**Reasoning tier:** high
**Test baseline:** `Ran 2392 tests in 256.6s across 51 modules (2 failed)`, exit 1 — `python3 tools/concurrent_test_run.py` with Node 22 on `PATH`, measured at `16aa807d5b5ece70ec951d9e2f4432cb3509c095` and recorded in `docs/impl-guides/merged-review-v5-impl-guide-20260901-1818-verify-report-20260903-2044.md#IV-05`. `git diff --name-only 16aa807..de1c060` returns only `docs/` paths, so the figure still holds at this guide's base `de1c0601ebcba537155eb835f3136d59dcdb78b6`. The two red modules are `tests.test_dependency_contract` (host pin drift, planned as IMPL-13) and `tests.test_project_context_contract` (the `learn-project` breach, planned as IMPL-28).

#### Context
A published release-gate floor that passed at the round's base now fails: 92% and exit 0 at
`4836089`, 90% and exit 2 at `16aa807` (1545 statements, 123 missed, 654 branches, 66 partial). The
round added 236 lines to the module (`fb657b7`, `71c5911`), 32 of them uncovered. Lowering
`--fail-under` is not a repair.

#### Reading at guide time
`Read how` (verbatim from the source report): From the repository root, with the ambient `PYTHONPATH` left intact, run `python3 tools/concurrent_test_run.py > /tmp/run.log 2>&1; python3 -m coverage report --include='references/finding_guard.py' --fail-under=91; echo floor_exit=$?`.
`Value at emission:` `90%`, `floor_exit=2` at `16aa807`; `92%`, exit `0` at the round's declared base `4836089`

#### What to do
1. Cover the `_admit_deferred` fixpoint walk and the `_discover` deferred split with a fixture that
   carries an **actual retention path**, which is the cheapest real coverage available and is the
   same fixture `IMPL-8` needs.
2. Do not touch the published `--fail-under=91`.
Follow the pattern in: the existing `ClosedSideListingTests` fixtures in `tests/test_finding_guard.py`.

#### Scope
- Files: `references/finding_guard.py`, `tests/test_finding_guard.py`
- New files: fixture retention-path corpus under `tests/fixtures/` if one does not already exist
- Dependencies: none

#### Definition of Done
- [ ] `python3 -m coverage report --include='references/finding_guard.py' --fail-under=91` exits 0 on
      the combined dataset produced by `python3 tools/concurrent_test_run.py`.
- [ ] The added coverage comes from tests that exercise `_admit_deferred` and `_discover`'s deferred
      split, not from tests that merely import the module.
- [ ] Existing tests pass; lint and `mypy` pass.

#### Edge cases
- Deleting the `_admit_deferred` fixpoint loop reddens at least one new test, so the coverage is
  assertion-backed rather than execution-only.
- A retention path containing no closed cohort defers nothing and the test says so, rather than
  reporting a saving that did not happen.

#### Test scenarios
- **Unit:** with a fixture retention path holding one closed cohort, `_admit_deferred` reaches its
  fixpoint and the deferred set is non-empty; with the path absent it is empty.
- **Integration:** the whole-suite run through `tools/concurrent_test_run.py` produces a combined
  dataset on which this floor exits 0 while the other four floors still exit 0.

#### Dependencies
- Blocked by: none
- Blocks: nothing

### IMPL-8: Give the retention boundary a live subject, or remove it

**Source:** `docs/impl-guides/merged-review-v5-impl-guide-20260901-1818-verify-report-20260903-2044.md#IV-18`
**Severity/Priority:** ⚠️ med.
**Workstream:** D — Lossless guard and phase contract
**Wave:** 1
**Reasoning tier:** high
**Test baseline:** `Ran 2392 tests in 256.6s across 51 modules (2 failed)`, exit 1 — `python3 tools/concurrent_test_run.py` with Node 22 on `PATH`, measured at `16aa807d5b5ece70ec951d9e2f4432cb3509c095` and recorded in `docs/impl-guides/merged-review-v5-impl-guide-20260901-1818-verify-report-20260903-2044.md#IV-05`. `git diff --name-only 16aa807..de1c060` returns only `docs/` paths, so the figure still holds at this guide's base `de1c0601ebcba537155eb835f3136d59dcdb78b6`. The two red modules are `tests.test_dependency_contract` (host pin drift, planned as IMPL-13) and `tests.test_project_context_contract` (the `learn-project` breach, planned as IMPL-28).

#### Context
`IMPL-41` added a retention boundary to bound the lossless check's cost and it has no live subject:
`find docs -type d -name archive` returns nothing and the check still reports the whole immutable
corpus in scope. 244 added lines cannot execute, which is a large part of the coverage regression
`IMPL-7` repairs. Machinery whose subject does not exist is indistinguishable from dead code to
every reader after the author.

#### Reading at guide time
`Read how` (verbatim from the source report): From the repository root run `find docs -type d -name archive > /tmp/arch.txt; wc -l < /tmp/arch.txt` and `python3 references/finding_guard.py check --root . --base HEAD` and read the `N artifacts in scope, N Git-visible` clause.
`Value at emission:` `0` archive directories; `834 artifacts in scope, 834 Git-visible` — nothing deferred

#### What to do
Choose one and record which: either create the retention path the boundary reads and move one real,
closed cohort into it — which realises the cost saving and `IMPL-7`'s coverage in one move — or
remove `RETENTION_PART` and its deferred branches until there is something to defer.

#### Scope
- Files: `references/finding_guard.py`, `tests/test_finding_guard.py`, `docs/` retention path if the first branch is taken
- New files: the retention directory and its moved cohort, if the first branch is taken
- Dependencies: none

#### Definition of Done
- [ ] The reader above shows a non-zero archive count and `artifacts in scope` strictly below
      `Git-visible`, or `RETENTION_PART` no longer exists in `references/finding_guard.py`.
- [ ] `python3 references/finding_guard.py check --root . --base HEAD` exits 0 either way, and every
      moved artifact remains addressable — no ref resolving before the move fails after it.
- [ ] Existing tests pass; lint and `mypy` pass.

#### Edge cases
- Moving a cohort never removes a ref another artifact cites; the lossless check is the assertion.
- A retention path holding an artifact whose findings are still open is refused, not deferred.
- If the removal branch is taken, no test still asserts a deferral that cannot happen.

#### Test scenarios
- **Unit:** with one closed cohort under the retention path, `check` reports fewer artifacts in scope
  than Git-visible and names the deferred count.
- **Integration:** every ref in the moved cohort still resolves after the move, proven by `check`
  exiting 0.

#### Dependencies
- Blocked by: none
- Blocks: IMPL-7

### IMPL-9: Fixtures that cannot distinguish the mutation [MERGED — 3 refs]

**Source:** `docs/impl-guides/merged-review-v5-impl-guide-20260901-1818-verify-report-20260903-2044.md#IV-27`
**Source:** `docs/impl-guides/merged-review-v5-impl-guide-20260901-1818-verify-report-20260903-2044.md#IV-31`
**Source:** `docs/impl-guides/merged-review-v5-impl-guide-20260901-1818-verify-report-20260903-2044.md#IV-38`
**Severity/Priority:** ⚠️ med.
**Workstream:** D — Lossless guard and phase contract
**Wave:** 1
**Reasoning tier:** high
**Test baseline:** `Ran 2392 tests in 256.6s across 51 modules (2 failed)`, exit 1 — `python3 tools/concurrent_test_run.py` with Node 22 on `PATH`, measured at `16aa807d5b5ece70ec951d9e2f4432cb3509c095` and recorded in `docs/impl-guides/merged-review-v5-impl-guide-20260901-1818-verify-report-20260903-2044.md#IV-05`. `git diff --name-only 16aa807..de1c060` returns only `docs/` paths, so the figure still holds at this guide's base `de1c0601ebcba537155eb835f3136d59dcdb78b6`. The two red modules are `tests.test_dependency_contract` (host pin drift, planned as IMPL-13) and `tests.test_project_context_contract` (the `learn-project` breach, planned as IMPL-28).

#### Context
Three green assertions share one mechanism: the fixture corpus supplies only inputs on which the
correct and the mutated expression agree, so the mutation reddens nothing. `IV-27` — the closure
triage's `len(set(dated))` equals `len(dated)` because the fixture has 2 closures on 2 distinct days.
`IV-31` — replacing the reconstruction with the snapshot's own open set is a tautology no snapshot
distinguishes, and `test_a_correct_digest_never_rescues_a_wrong_delta` never reaches it because the
delta check fires first. `IV-38` — the second `## Card verification` outcome vocabulary can drop
`not checked` and silently discard abstaining rows, indistinguishable from admitting them at zero
errors and an unchanged open set; and the `verification open` branch is unreachable because the
committed fixture round closed both cards `verified`.

#### Reading at guide time
`Read how` for `#IV-27` (verbatim): `python3 -c "import pathlib;p=pathlib.Path('references/finding_guard.py');t=p.read_text();p.write_text(t.replace('len(set(dated))','len(dated)'))" && python3 -m unittest tests.test_finding_guard; echo mutated_exit=$?; git checkout -- references/finding_guard.py`
`Value at emission:` `mutated_exit=0` — the module stays green under the mutation

`Read how` for `#IV-31` (verbatim): `python3 -c "import pathlib;p=pathlib.Path('references/review-cycle-phase-contract.py');t=p.read_text();p.write_text(t.replace('reconstructed = (stored_open - left) '+chr(124)+' entered','reconstructed = stored_open'))" && python3 -m unittest tests.test_review_cycle_phase_contract; echo mutated_exit=$?; git checkout -- references/review-cycle-phase-contract.py`
`Value at emission:` `mutated_exit=0` — 183 tests green with the comparison made tautological

`Read how` for `#IV-38` (verbatim): From the repository root run `python3 -m unittest tests.test_finding_guard; echo base_exit=$?`, then delete the literal `"not checked"` from the second `## Card verification` outcome vocabulary in `references/finding_guard.py`, re-run the same command and read the status, then restore with `git checkout -- references/finding_guard.py`.
`Value at emission:` `base_exit=0` and the same status after the deletion — the abstaining rows are silently dropped

#### What to do
1. `IV-27`: add one fixture row putting two closures on the same day, so the set and the list differ.
   The emission-side triage line has the same shape and the same gap; one row closes both sites.
2. `IV-31`: add a snapshot that is self-consistent while its `left`/`entered` do not reconstruct it
   from `O(n-1)`, so the delta check passes and only the digest comparison can fail.
3. `IV-38`: assert on the **parsed row count**, not only on the error count and the open set, so a
   dropped row is distinguishable from an admitted one; and add a fixture whose verification leaves a
   card open, making the `verification open` branch reachable.

#### Scope
- Files: `references/finding_guard.py`, `tests/test_finding_guard.py`, `references/review-cycle-phase-contract.py`, `tests/test_review_cycle_phase_contract.py`
- New files: none
- Dependencies: none

#### Definition of Done
- [ ] Each of the three `Read how` mutations above returns `mutated_exit` non-zero, or its stated
      status changes, after this card.
- [ ] The emission-side distinct-days site is covered by the same fixture row as the closure-side one.
- [ ] A fixture verification leaving a card open exists and the `verification open` branch executes.
- [ ] Existing tests pass; new tests cover the change; lint and `mypy` pass.

#### Edge cases
- Two closures on the same day produce a distinct-day count of 1 and a row count of 2; an assertion
  that reads only one of the two is still unfalsifiable and does not satisfy this card.
- A snapshot whose `left`/`entered` are internally consistent but do not reconstruct `O(n)` fails on
  the digest comparison and on nothing else.
- Removing `not checked` from **either** outcome vocabulary reddens the module, not only from the first.

#### Test scenarios
- **Unit:** with `len(set(dated))` replaced by `len(dated)`, `tests.test_finding_guard` fails naming
  the same-day fixture row.
- **Integration:** with the reconstruction replaced by the snapshot's own open set,
  `tests.test_review_cycle_phase_contract` fails on the digest comparison while the delta check passes.

#### Dependencies
- Blocked by: none
- Blocks: nothing

### IMPL-10: One `O(n)` form across the emitting skill and the phase machine

**Source:** `docs/impl-guides/merged-review-v5-impl-guide-20260901-1818-verify-report-20260903-2044.md#IV-17`
**Severity/Priority:** ⚠️ med.
**Workstream:** D — Lossless guard and phase contract
**Wave:** 1
**Reasoning tier:** high
**Test baseline:** `Ran 2392 tests in 256.6s across 51 modules (2 failed)`, exit 1 — `python3 tools/concurrent_test_run.py` with Node 22 on `PATH`, measured at `16aa807d5b5ece70ec951d9e2f4432cb3509c095` and recorded in `docs/impl-guides/merged-review-v5-impl-guide-20260901-1818-verify-report-20260903-2044.md#IV-05`. `git diff --name-only 16aa807..de1c060` returns only `docs/` paths, so the figure still holds at this guide's base `de1c0601ebcba537155eb835f3136d59dcdb78b6`. The two red modules are `tests.test_dependency_contract` (host pin drift, planned as IMPL-13) and `tests.test_project_context_contract` (the `learn-project` breach, planned as IMPL-28).

#### Context
`IMPL-40` changed the mandatory phase printout so `O(n)` is a SHA-256 digest plus cardinality and
left `review-cycle/SKILL.md` — the skill that actually emits it — instructing the opposite at `:208`
and `:456`. Only the phase-machine form is pinned by a test, so an agent following `review-cycle`
prints a form the oracle does not expect and no gate names the conflict.

#### Reading at guide time
`Read how` (verbatim from the source report): From the repository root run `grep -c cardinality review-cycle/SKILL.md; grep -n 'counts never' review-cycle/SKILL.md; grep -n 'cardinality' references/prototype-delivery-phase-machine.md`.
`Value at emission:` `0` occurrences of `cardinality` in `review-cycle/SKILL.md`, whose `:208` still says 'counts never replace them', against `references/prototype-delivery-phase-machine.md:52` and `:62` which require a digest plus cardinality

#### What to do
1. Update `review-cycle/SKILL.md`'s two sites to the digest-plus-cardinality form for `O(n)` **only**,
   keeping the exact-identity rule for `left(n)`, `entered(n)` and the target subset.
2. Add the same `cardinality` assertion against `review-cycle/SKILL.md` that already guards the
   phase machine, so the two cannot drift again.

#### Scope
- Files: `review-cycle/SKILL.md`, `tests/test_review_cycle_phase_contract.py`
- New files: none
- Dependencies: none

#### Definition of Done
- [ ] `grep -c cardinality review-cycle/SKILL.md` returns a non-zero count and the `counts never
      replace them` sentence no longer applies to `O(n)`.
- [ ] `left(n)`, `entered(n)` and the target subset still require exact identities; a mutation
      turning any of those three into a digest reddens the test.
- [ ] Existing tests pass; new tests cover the change; lint and `mypy` pass.

#### Edge cases
- Changing the phase machine's `O(n)` form without changing the skill reddens the new paired assertion.
- The iteration-ledger column heading at `:456` is part of the change; leaving it as `exact O(n)`
  keeps the contradiction and the test catches it.

#### Test scenarios
- **Unit:** with `review-cycle/SKILL.md` reverted to the exact-identity `O(n)` wording, the phase
  contract test fails naming the disagreement.
- **Integration:** the printout an agent following `review-cycle/SKILL.md` would emit matches the
  oracle in `tests/test_review_cycle_phase_contract.py`.

#### Dependencies
- Blocked by: none
- Blocks: nothing

### IMPL-11: Branches and fallback rungs no test reaches, in the probe machinery [MERGED — 4 refs]

**Source:** `docs/impl-guides/merged-review-v5-impl-guide-20260901-1818-verify-report-20260903-2044.md#IV-33`
**Source:** `docs/impl-guides/merged-review-v5-impl-guide-20260901-1818-verify-report-20260903-2044.md#IV-34`
**Source:** `docs/impl-guides/merged-review-v5-impl-guide-20260901-1818-verify-report-20260903-2044.md#IV-35`
**Source:** `docs/impl-guides/merged-review-v5-impl-guide-20260901-1818-verify-report-20260903-2044.md#IV-36`
**Severity/Priority:** ⚠️ med.
**Workstream:** E — Probe machinery
**Wave:** 1
**Reasoning tier:** high
**Test baseline:** `Ran 2392 tests in 256.6s across 51 modules (2 failed)`, exit 1 — `python3 tools/concurrent_test_run.py` with Node 22 on `PATH`, measured at `16aa807d5b5ece70ec951d9e2f4432cb3509c095` and recorded in `docs/impl-guides/merged-review-v5-impl-guide-20260901-1818-verify-report-20260903-2044.md#IV-05`. `git diff --name-only 16aa807..de1c060` returns only `docs/` paths, so the figure still holds at this guide's base `de1c0601ebcba537155eb835f3136d59dcdb78b6`. The two red modules are `tests.test_dependency_contract` (host pin drift, planned as IMPL-13) and `tests.test_project_context_contract` (the `learn-project` breach, planned as IMPL-28).

#### Context
Four assertions in the probe machinery share one mechanism: a branch or fallback rung ships correct
and no test reaches it, so removing it stays green. `IV-33` — the `if unsafe:` refusal and the
already-declared-as-spec exclusion in `_derive_diff_overlay_paths`. `IV-34` —
`_restore_owner_directory_access` is guarded only by a test in another card's scope, and `IMPL-22`'s
DoD names a single-token mutation that two independent guard terms mask. `IV-35` —
`_empty_parent_if_safe(root)` at the tail of `_remove_registered_path`, plus an `IMPL-23` DoD
mutation the delivery host cannot observe. `IV-36` — `temp_root_containment`'s documented `TMP` and
`TEMP` rungs, which every test sets together, so deleting both leaves 135 tests green.

#### Reading at guide time
`Read how` for `#IV-33` (verbatim): `python3 -c "import pathlib;p=pathlib.Path('references/scratch_workspace.py');t=p.read_text();p.write_text(t.replace('if unsafe:','if False:',1))" && python3 -m unittest tests.test_scratch_workspace_contract; echo mutated_exit=$?; git checkout -- references/scratch_workspace.py`
`Value at emission:` `mutated_exit=0` — the module stays green with the refusal neutered

`Read how` for `#IV-34` (verbatim): `python3 -c "import pathlib;p=pathlib.Path('references/scratch_workspace.py');t=p.read_text();p.write_text(t.replace('lease is None','False',1))" && python3 -m unittest tests.test_scratch_workspace_contract; echo mutated_exit=$?; git checkout -- references/scratch_workspace.py`
`Value at emission:` `mutated_exit=0` — the `issues` term short-circuits and the mutation reddens nothing

`Read how` for `#IV-35` (verbatim): `python3 -c "import pathlib;p=pathlib.Path('references/scratch_workspace.py');t=p.read_text();p.write_text(t.replace('_empty_parent_if_safe(root)','None',1))" && python3 -m unittest tests.test_scratch_workspace_contract; echo mutated_exit=$?; git checkout -- references/scratch_workspace.py`
`Value at emission:` `mutated_exit=0` — the tail call is unguarded within this card's four tests

`Read how` for `#IV-36` (verbatim): `python3 -c "import pathlib;p=pathlib.Path('tools/probe_runner.py');q=chr(34);t=p.read_text();p.write_text(t.replace('os.environ.get('+q+'TMP'+q+')','None',1).replace('os.environ.get('+q+'TEMP'+q+')','None',1))" && python3 -m unittest tests.test_probe_runner; echo mutated_exit=$?; git checkout -- tools/probe_runner.py`
`Value at emission:` `mutated_exit=0` — `Ran 135 tests in 95.591s`, `OK`, with both fallback rungs deleted

#### What to do
1. `IV-33`: add one spec declaring a path as both a spec and a diff-derived overlay, and one whose
   diff carries an unsafe path, so each branch is the only term that can change the result.
2. `IV-34`: point a test in this scope at `_restore_owner_directory_access`, and restate the
   recovery mutation as the **two-term** change it actually requires.
3. `IV-35`: give the parent-empty tail its own assertion, and rewrite the host-conditional mutation
   so the delivery host can observe it.
4. `IV-36`: add two cases that set exactly one variable each — `TMP` alone and `TEMP` alone.

#### Scope
- Files: `references/scratch_workspace.py`, `tests/test_scratch_workspace_contract.py`, `tools/probe_runner.py`, `tests/test_probe_runner.py`
- New files: none
- Dependencies: none

#### Definition of Done
- [ ] Each of the four `Read how` mutations above returns `mutated_exit` non-zero after this card.
- [ ] `python3 -m coverage report --include='references/scratch_workspace.py' --fail-under=83` and
      `--include='tools/*' --fail-under=83` both still exit 0 on the combined dataset.
- [ ] Existing tests pass; new tests cover the change; lint and `mypy` pass.

#### Edge cases
- With `TMPDIR` unset and `TMP` set, the containment root is `TMP`'s value and nothing else; the same
  holds for `TEMP` with the other two unset.
- Neutering `lease is None` alone still reddens, because the new assertion does not depend on the
  `issues` term short-circuiting.
- A path declared as a spec is excluded from the derived overlays exactly once; declaring it twice
  does not double-exclude and does not raise.

#### Test scenarios
- **Unit:** with only `TEMP` set, `temp_root_containment` returns that root; deleting the `TEMP`
  rung fails that one test and names it.
- **Integration:** `tests.test_scratch_workspace_contract` reddens under each of the three
  `scratch_workspace.py` mutations independently, with byte-identical restoration afterwards.

#### Dependencies
- Blocked by: none
- Blocks: nothing

### IMPL-12: Observables that read a proxy instead of their subject [MERGED — 2 refs]

**Source:** `docs/impl-guides/merged-review-v5-impl-guide-20260901-1818-verify-report-20260903-2044.md#IV-22`
**Source:** `docs/impl-guides/merged-review-v5-impl-guide-20260901-1818-verify-report-20260903-2044.md#IV-24`
**Severity/Priority:** ⚠️ med.
**Workstream:** F — Node runtime and recorded readers
**Wave:** 1
**Reasoning tier:** high
**Test baseline:** `Ran 2392 tests in 256.6s across 51 modules (2 failed)`, exit 1 — `python3 tools/concurrent_test_run.py` with Node 22 on `PATH`, measured at `16aa807d5b5ece70ec951d9e2f4432cb3509c095` and recorded in `docs/impl-guides/merged-review-v5-impl-guide-20260901-1818-verify-report-20260903-2044.md#IV-05`. `git diff --name-only 16aa807..de1c060` returns only `docs/` paths, so the figure still holds at this guide's base `de1c0601ebcba537155eb835f3136d59dcdb78b6`. The two red modules are `tests.test_dependency_contract` (host pin drift, planned as IMPL-13) and `tests.test_project_context_contract` (the `learn-project` breach, planned as IMPL-28).

#### Context
Two recorded readers do not read what they claim to. `IV-22` — `IMPL-12`'s published observable
slices on a heading string that commit `09cab31` renamed in `session-learnings/SKILL.md`, so the
reader now raises `ValueError`, and the same commit rewrote the assertion that would have caught the
rename. `IV-24` — the Node card's reader matches `REQUIRED_NODE_MAJOR[ :=]+(\d+)` against three
constant **definitions** and never `frozenset` membership, so narrowing `SUPPORTED_NODE_MAJORS` to
`[22, 24]` still reports `gate_accepts [22, 24, 26]` with 21 tests green; and converting the
unsupported-major `AssertionError` to `SkipTest` leaves the module printing `OK (skipped=3)`.

#### Reading at guide time
`Read how` for `#IV-22` (verbatim): From the repository root run the source report's recorded reader verbatim and read whether it returns an integer or raises: `python3 references/finding_guard.py open --root . 2>/dev/null > /tmp/open.txt; grep -c 'IMPL-12' /tmp/open.txt` locates the finding, then execute that finding's own `Read how` cell as written.
`Value at emission:` the recorded cell raises `ValueError` at `16aa807`; it returned a number at the round's base

`Read how` for `#IV-24` (verbatim): `python3 -c "import sys;sys.path.insert(0,'.');import tests.node_runtime as N;print('module holds:',sorted(N.SUPPORTED_NODE_MAJORS))"` and compare it with the card's own recorded `gate_accepts` reading.
`Value at emission:` reader reports `gate_accepts [22, 24, 26]`; under the mutation the module holds `[22, 24]` and the reader still reports `[22, 24, 26]` with 21 tests green

#### What to do
1. `IV-22`: re-anchor the reader on a **symbol** rather than a heading string, add the assertion the
   rename should have reddened in `tests/test_session_learnings_invocation_contract.py`, and record
   the corrected reading as a fresh expected effect — the committed one is immutable and cannot be
   repaired in place.
2. `IV-24`: make the reader read `SUPPORTED_NODE_MAJORS` itself, and add one test asserting the
   unsupported-major path **fails rather than skips** — placed outside the set that mutation skips.

#### Scope
- Files: `session-learnings/SKILL.md`, `tests/test_session_learnings_invocation_contract.py`, `tests/node_runtime.py`, `tests/test_node_runtime_contract.py`
- New files: none
- Dependencies: none

#### Definition of Done
- [ ] The re-anchored `IMPL-12` reader returns an integer at HEAD and keeps returning one after the
      heading is renamed again in a probe.
- [ ] Removing `CURRENT_RELEASE_REQUIRED_NODE_MAJOR` from `SUPPORTED_NODE_MAJORS` reddens
      `tests.test_node_runtime_contract`, and the reader's reported set equals
      `sorted(SUPPORTED_NODE_MAJORS)`.
- [ ] Converting the unsupported-major `AssertionError` to `unittest.SkipTest` reddens the module
      rather than printing `OK (skipped=3)`.
- [ ] Existing tests pass; new tests cover the change; lint and `mypy` pass.

#### Edge cases
- Renaming the `session-learnings` heading leaves the symbol-anchored reader returning the same
  number; renaming the symbol reddens the new assertion.
- The fail-not-skip test is itself outside the skipped set, so the mutation cannot silence it.
- The Node reader's reported set and `sorted(SUPPORTED_NODE_MAJORS)` are the same object of truth,
  not two values compared for equality by eye.

#### Test scenarios
- **Unit:** with the frozenset narrowed to `[22, 24]`, the reader reports `[22, 24]` and the contract
  test fails naming the missing major.
- **Integration:** a probe renaming the `session-learnings` heading leaves the corrected reader green
  and reddens the rename assertion.

#### Dependencies
- Blocked by: none
- Blocks: nothing

### IMPL-13: Reconcile the dev pins with the host, or waive the mismatch explicitly

**Source:** `docs/impl-guides/merged-review-v5-impl-guide-20260901-1818-verify-report-20260903-2044.md#IV-14`
**Severity/Priority:** ⚠️ med.
**Workstream:** G — Host pins
**Wave:** 1
**Reasoning tier:** high
**Test baseline:** `Ran 2392 tests in 256.6s across 51 modules (2 failed)`, exit 1 — `python3 tools/concurrent_test_run.py` with Node 22 on `PATH`, measured at `16aa807d5b5ece70ec951d9e2f4432cb3509c095` and recorded in `docs/impl-guides/merged-review-v5-impl-guide-20260901-1818-verify-report-20260903-2044.md#IV-05`. `git diff --name-only 16aa807..de1c060` returns only `docs/` paths, so the figure still holds at this guide's base `de1c0601ebcba537155eb835f3136d59dcdb78b6`. The two red modules are `tests.test_dependency_contract` (host pin drift, planned as IMPL-13) and `tests.test_project_context_contract` (the `learn-project` breach, planned as IMPL-28).

#### Context
`tests.test_dependency_contract` is red at the delivered commit: `ruff` pinned `0.16.0` against
`0.16.2` installed, `coverage` pinned `7.15.2` against `7.15.4`. That module is the declared
strongest test for `IMPL-44`, which the round recorded `implemented`, and both tools are steps of the
published release gate. `pyproject.toml` is untouched in `4836089..HEAD`, so the cause predates this
delivery — but the round labelled the module "operator-declared known-red" in prose and never
re-established it.

#### Reading at guide time
`Read how` (verbatim from the source report): From the repository root run `python3 -m unittest tests.test_dependency_contract; echo module_exit=$?` and read the `DEV_DEPENDENCY_MISMATCH` line together with that status.
`Value at emission:` `ruff is pinned to 0.16.0 but 0.16.2 is installed; coverage is pinned to 7.15.2 but 7.15.4 is installed`, `module_exit=1`

#### What to do
Choose one and record which: bring `pyproject.toml:42-44` to the versions actually installed on the
delivery host, or record a dated operator waiver with an explicit revisit condition that the module
itself reads. A label carried forward in prose is not admissible.

#### Scope
- Files: `pyproject.toml`, `tests/test_dependency_contract.py`
- New files: none
- Dependencies: none

#### Definition of Done
- [ ] `python3 -m unittest tests.test_dependency_contract` exits 0, or exits 0 because it reads a
      dated waiver with a revisit condition and a test asserts the waiver's shape.
- [ ] `python3 -m ruff --version` and `python3 -m coverage --version` agree with whatever the
      resolved state declares, read live rather than typed.
- [ ] Existing tests pass; lint and `mypy` pass.

#### Edge cases
- A waiver with no revisit condition is refused by the module, not admitted as a bare exception.
- An expired waiver reddens the module rather than silently continuing to pass.
- Changing the pin without changing the installed tool leaves the module red, which is the point.

#### Test scenarios
- **Unit:** a synthetic waiver missing its revisit condition is refused with a message naming the field.
- **Integration:** `tests.test_dependency_contract` leaves the two-red baseline, so the whole-tree
  run reports one failing module fewer than the recorded baseline.

#### Dependencies
- Blocked by: none
- Blocks: nothing

### IMPL-14: An expected-effect reading must be provably runnable, not only falsifiable

**Source:** `docs/impl-guides/merged-review-v5-impl-guide-20260901-1818-verify-report-20260903-2044.md#IV-16`
**Severity/Priority:** ⚠️ med.
**Workstream:** H — Lifecycle expected-effect contract
**Wave:** 1
**Reasoning tier:** high
**Test baseline:** `Ran 2392 tests in 256.6s across 51 modules (2 failed)`, exit 1 — `python3 tools/concurrent_test_run.py` with Node 22 on `PATH`, measured at `16aa807d5b5ece70ec951d9e2f4432cb3509c095` and recorded in `docs/impl-guides/merged-review-v5-impl-guide-20260901-1818-verify-report-20260903-2044.md#IV-05`. `git diff --name-only 16aa807..de1c060` returns only `docs/` paths, so the figure still holds at this guide's base `de1c0601ebcba537155eb835f3136d59dcdb78b6`. The two red modules are `tests.test_dependency_contract` (host pin drift, planned as IMPL-13) and `tests.test_project_context_contract` (the `learn-project` breach, planned as IMPL-28).

#### Context
A report committed by the `-1818` round carries a `Read how` that cannot run: a stray double quote
inside the fixture filename — `load_fixture('context-budget.json")')` — raises `FileNotFoundError`.
The report is immutable, so the row can never be repaired in place. `IMPL-28` added the rule that an
author must prove an expected-effect reading can return **another** value; it did not require the
reading to run at all, and one second of execution would have caught this.

#### Reading at guide time
`Read how` (verbatim from the source report): `python3 -c "import sys;sys.path.insert(0,'.');from tests.test_skill_behaviour import invocation_bytes,load_fixture;f=load_fixture('families.json')['families'];b=load_fixture('context-budget.json')['families'];print({n:round((b[n]['ceiling_bytes']-max(invocation_bytes(s) for s in p['skills']))/b[n]['ceiling_bytes'],3) for n,p in f.items()})"` — the corrected form — and compare it with the committed cell, which differs only by a stray `\"` inside the filename and raises `FileNotFoundError`.
`Value at emission:` the committed cell raises `FileNotFoundError`; the corrected form returns `{'review': 0.336, 'delivery': 0.357, 'experience': 0.132, 'design': 0.098, 'memory': 0.274}`

#### What to do
1. Extend `IMPL-28`'s obligation in `references/review-lifecycle.md` from "the reading can return
   another value" to "the reading **runs**, verbatim, before the report is committed".
2. Give it a reader in `tests/test_falsifiable_card_contract.py`: an `Expected effects` `Read how`
   cell that is an exact executable command must be syntactically executable — at minimum, quoting
   and bracket balance parse.
3. Carry the corrected reader forward on the finding that supersedes the committed one; do not
   attempt to edit the immutable row.

#### Scope
- Files: `references/review-lifecycle.md`, `tests/test_falsifiable_card_contract.py`
- New files: none
- Dependencies: none

#### Definition of Done
- [ ] `references/review-lifecycle.md` states the runs-at-all obligation and a test asserts that
      sentence.
- [ ] A fixture `Read how` cell carrying the stray-quote defect is refused by the reader, naming the
      unbalanced quote.
- [ ] A cell that is a named manual observation rather than a command is admitted unchanged.
- [ ] Existing tests pass; new tests cover the change; lint and `mypy` pass.

#### Edge cases
- A `Read how` whose command is well-formed but whose subject does not exist yet is admitted — the
  obligation is on the author's execution, not on the checker resolving paths.
- A manual-observation cell is never parsed as a command and never refused for quoting.
- Deleting the runs-at-all sentence reddens the contract test.

#### Test scenarios
- **Unit:** the reader refuses `load_fixture('context-budget.json")')` and admits
  `load_fixture('context-budget.json')`.
- **Integration:** every committed report's command-shaped `Read how` cells parse, or are recorded as
  known pre-existing defects with their ceiling so the sweep does not retroactively fail.

#### Dependencies
- Blocked by: none
- Blocks: nothing

### IMPL-15: Make the staged-role gate cost proportional to the staged artifact

**Source:** `docs/audits/operator-findings-20260903-1405-staged-gate-runs-whole-modules.md#OP-01`
**Severity/Priority:** high
**Workstream:** A — Staged gate and dispatcher scope
**Wave:** 2
**Reasoning tier:** high
**Test baseline:** `Ran 2392 tests in 256.6s across 51 modules (2 failed)`, exit 1 — `python3 tools/concurrent_test_run.py` with Node 22 on `PATH`, measured at `16aa807d5b5ece70ec951d9e2f4432cb3509c095` and recorded in `docs/impl-guides/merged-review-v5-impl-guide-20260901-1818-verify-report-20260903-2044.md#IV-05`. `git diff --name-only 16aa807..de1c060` returns only `docs/` paths, so the figure still holds at this guide's base `de1c0601ebcba537155eb835f3136d59dcdb78b6`. The two red modules are `tests.test_dependency_contract` (host pin drift, planned as IMPL-13) and `tests.test_project_context_contract` (the `learn-project` breach, planned as IMPL-28).

#### Context
`tools/lifecycle_gate_dispatch.py`'s `REPORT_READER` entry is
`(python3, -m, unittest, tests.test_report_content_contract)` — the whole module — and the goal,
lightweight and review-cycle reader entries have the same shape. Only the per-artifact class can say
anything about a newly staged file; the corpus sweeps and reader-mutation controls answer "is the
reader still honest", which is a property of the reader. Adding one guide pays for 229 committed
reports being re-read on every staged commit. Measured this round: staging one 8 KB source report
cost **661 s** of gate (finding reader 292.3 s, report reader 368.9 s), and a second such report cost
**176.3 s** for the report reader alone. Both are this round's own gate runs, not estimates.

#### Reading at guide time
`Read how` (verbatim from the source report): `python3 -c "import re,pathlib;src=pathlib.Path('tests/test_report_content_contract.py').read_text();tests=re.findall(r'(?m)^    def (test_\w+)',src);bodies=re.split(r'(?m)^    def test_\w+',src)[1:];sweep={n for n,b in zip(tests,bodies) if 'corpus' in b};mut={n for n,b in zip(tests,bodies) if 'mutat' in b.lower() or 'load_bearing' in n or 'would_have_failed' in n};print({'total':len(tests),'corpus_sweeps':len(sweep),'reader_controls':len(mut),'per_artifact':len(tests)-len(sweep|mut)})"` — run from the repository root
`Value at emission:` `{'total': 235, 'corpus_sweeps': 73, 'reader_controls': 45, 'per_artifact': 151}` at `dceef8734df10f67599ea6e6811557a993dc254d`

**Re-derived at this guide's base `de1c0601ebcba537155eb835f3136d59dcdb78b6`, by running the same
command: `{'total': 240, 'corpus_sweeps': 67, 'reader_controls': 34, 'per_artifact': 154}`.** The
recorded and the live values are each correct for their own commit. The drift is the point:
`e8beaf8` moved the corpus derivation behind an `lru_cache`d wrapper, so the substring heuristic
`'corpus' in body` stopped matching bodies that now call the cached wrapper under another name, and
**17 tests were silently reclassified INTO the per-artifact class** — the class this card exists to
keep small, and the dangerous direction. Do not carry `235 / 73 / 45 / 151` into the implementation
as current fact; state which commit any number belongs to.

#### What to do
1. Split the classes in `tests/test_report_content_contract.py`: per-artifact parsing checks run in
   the staged-role gate against the staged paths; corpus sweeps and reader-mutation controls run once
   per tree in `tools/concurrent_test_run.py`.
2. **Derive membership from something the test declares about itself** — a marker, a decorator, a
   base class, or an explicit registry the test opts into. A scan of the test body does **not**
   satisfy this: the drift above is that exact failure, measured live before this card was written,
   and it fails silently and toward the staged gate.
3. Assert that every test in the module lands in **exactly one** class, and that a test declaring
   nothing fails loudly rather than vanishing from both gates.
4. **Fail closed:** a test that cannot be classified runs in **BOTH** gates, never neither. Say that
   in the code and assert it.
5. Keep every check that reads the staged blob in the staged-role gate; do not move anything that
   reads the index out of it.
6. Do not touch the whole-block evidence-reuse decision recorded beside the dispatcher's invocation:
   reuse of a verdict between gates stays forbidden by
   `references/protected-delivery-evidence.md#whole-block-evidence-reuse`. This card reduces what one
   gate **runs**; it never makes one gate reuse another's result.
7. **What must not be lost:** the corpus sweeps and mutation controls are load-bearing. `IMPL-47`
   showed that removing one boundary reddens 41 subtests across 21 committed reports, and the
   pre-rule floors prove a reader has not been silently narrowed. Reading all 200 pre-boundary texts
   costs 0.002 s once the corpus is derived, so their cost is their **placement**, not the reading.
   Moving them is the fix; deleting them is not.

#### Scope
- Files: `tools/lifecycle_gate_dispatch.py`, `tests/test_report_content_contract.py`, `tests/test_lifecycle_gate_dispatch.py`
- New files: none
- Dependencies: none

#### Definition of Done
- [ ] Time the staged-role gate for one staged report before and after, on an otherwise idle host,
      and report both wall-clock numbers plus the test count each gate runs. If the saving is smaller
      than the classification predicts, say so in the implementation report.
- [ ] Every test in `tests/test_report_content_contract.py` declares its class through an opt-in the
      test itself carries; a test declaring nothing fails a dedicated assertion that names it.
- [ ] Removing a test's declaration puts it in **both** gates and reddens the exactly-one-class
      assertion — not neither gate, and not silence.
- [ ] `python3 tools/concurrent_test_run.py` runs the full module, so no check is lost from the tree.
- [ ] The staged-role dispatcher still runs every check that reads the staged blob; a probe moving one
      such check to the whole-tree gate reddens a test.
- [ ] Existing tests pass; new tests cover the change; lint and `mypy` pass.

#### Edge cases
- A new test added with no declaration reddens the exactly-one-class assertion by name, rather than
  defaulting into either gate.
- A test declared in both classes is a defect, not a licence to run twice.
- A refactor that renames the corpus helper does not move any test between classes, because
  membership is declared, not inferred from the body — the drift above is the falsifying case.
- The whole-tree gate's own test count does not fall: nothing is deleted, only relocated.

#### Test scenarios
- **Unit:** a synthetic test carrying no class declaration makes the exactly-one-class assertion fail
  with the test's own name in the message.
- **Integration:** with one report staged, the dispatcher runs only the per-artifact class and exits
  0; `python3 tools/concurrent_test_run.py` on the same tree still runs all 240 tests of the module.

#### Dependencies
- Blocked by: IMPL-3
- Blocks: IMPL-16, IMPL-17

### IMPL-16: Refuse a staged set that mixes lifecycle roles

**Source:** `docs/impl-guides/merged-review-v5-impl-guide-20260901-1818-verify-report-20260903-2044.md#IV-21`
**Severity/Priority:** ⚠️ med.
**Workstream:** A — Staged gate and dispatcher scope
**Wave:** 2
**Reasoning tier:** high
**Test baseline:** `Ran 2392 tests in 256.6s across 51 modules (2 failed)`, exit 1 — `python3 tools/concurrent_test_run.py` with Node 22 on `PATH`, measured at `16aa807d5b5ece70ec951d9e2f4432cb3509c095` and recorded in `docs/impl-guides/merged-review-v5-impl-guide-20260901-1818-verify-report-20260903-2044.md#IV-05`. `git diff --name-only 16aa807..de1c060` returns only `docs/` paths, so the figure still holds at this guide's base `de1c0601ebcba537155eb835f3136d59dcdb78b6`. The two red modules are `tests.test_dependency_contract` (host pin drift, planned as IMPL-13) and `tests.test_project_context_contract` (the `learn-project` breach, planned as IMPL-28).

#### Context
Commit `16aa807` carries `docs/audits/operator-findings-20260903-1444-agents-reverify-in-a-loop.md`
(+25) beside `docs/impl-guides/merged-review-v5-impl-report-20260903-1300.md` (+666) — a source report
and an implementation report of different lineages in one commit, against CLAUDE.md's own "staging no
unrelated work". The tree cannot be repaired; the convention needs a reader.

#### Reading at guide time
`Read how` (verbatim from the source report): From the repository root run `git show --stat --format= 16aa807`.
`Value at emission:` two paths in one commit — one `docs/audits/` source report and one `docs/impl-guides/` implementation report

#### What to do
Extend the staged-role dispatcher's existing refusal on a mixed staged set to cover this shape: a
staged set resolving to more than one lifecycle role is refused before any subprocess, with a message
naming each path and the role it resolved to.

#### Scope
- Files: `tools/lifecycle_gate_dispatch.py`, `tests/test_lifecycle_gate_dispatch.py`
- New files: none
- Dependencies: none

#### Definition of Done
- [ ] A staged set holding one `docs/audits/` source report and one `docs/impl-guides/`
      implementation report is refused, and the refusal names both paths and both roles.
- [ ] A staged set of two artifacts of the **same** role is still admitted, so the refusal is on role
      mixing rather than on cardinality.
- [ ] The refusal happens before any subprocess is spawned.
- [ ] Existing tests pass; new tests cover the change; lint and `mypy` pass.

#### Edge cases
- Any untracked path anywhere still refuses the plan first; this rule is additional, not a substitute.
- `--path` set-equal to the staged set remains mandatory; a mixed-role set is refused even when it is.
- A staged set of one path always resolves to one role and is never refused by this rule.

#### Test scenarios
- **Unit:** the dispatcher refuses a two-role staged set with a message containing both paths and
  their resolved roles, and spawns nothing.
- **Integration:** a same-role two-path staged set runs its gate and exits 0.

#### Dependencies
- Blocked by: IMPL-15
- Blocks: nothing

### IMPL-17: Readers scoped to a line, and a disjunct nothing exercises [MERGED — 2 refs]

**Source:** `docs/impl-guides/merged-review-v5-impl-guide-20260901-1818-verify-report-20260903-2044.md#IV-28`
**Source:** `docs/impl-guides/merged-review-v5-impl-guide-20260901-1818-verify-report-20260903-2044.md#IV-37`
**Severity/Priority:** ⚠️ med.
**Workstream:** A — Staged gate and dispatcher scope
**Wave:** 2
**Reasoning tier:** high
**Test baseline:** `Ran 2392 tests in 256.6s across 51 modules (2 failed)`, exit 1 — `python3 tools/concurrent_test_run.py` with Node 22 on `PATH`, measured at `16aa807d5b5ece70ec951d9e2f4432cb3509c095` and recorded in `docs/impl-guides/merged-review-v5-impl-guide-20260901-1818-verify-report-20260903-2044.md#IV-05`. `git diff --name-only 16aa807..de1c060` returns only `docs/` paths, so the figure still holds at this guide's base `de1c0601ebcba537155eb835f3136d59dcdb78b6`. The two red modules are `tests.test_dependency_contract` (host pin drift, planned as IMPL-13) and `tests.test_project_context_contract` (the `learn-project` breach, planned as IMPL-28).

#### Context
Two gate-module readers share one mechanism: the reader's window is narrower than the shape it
claims to cover, so the uncovered shape is invisible. `IV-28` — the `from_file` disjunct of
`if from_file or extended or pattern is None:` is dead against the suite, because the only `-f` case
leaves `pattern` `None` and the third disjunct admits it alone; the long `grep --file=p.txt` form
with an alternation pattern is asserted nowhere. `IV-37` — `unresolved_recipes` searches
`text[line_start:match.start()]` for an execution verb, so a soft-wrapped recipe in
`outcome-review/SKILL.md` (verb on one line, backticked module at the start of the next) is invisible
to it; only the hand-written three-carrier literal caught the mutation, which is the literal list the
card set out to replace. Ten target-relative recipes remain frozen in `UNRESOLVED_TOOLKIT_RECIPES`
and the implementation report does not disclose them.

#### Reading at guide time
`Read how` for `#IV-28` (verbatim): `python3 -c "import pathlib;p=pathlib.Path('tests/test_report_content_contract.py');t=p.read_text();p.write_text(t.replace('if from_file or extended or pattern is None:','if extended or pattern is None:'))" && python3 -m unittest tests.test_report_content_contract; echo mutated_exit=$?; git checkout -- tests/test_report_content_contract.py`
`Value at emission:` `mutated_exit=0` — the module stays green with the disjunct removed

`Read how` for `#IV-37` (verbatim): `python3 -c "import sys;sys.path.insert(0,'.');import tests.test_lifecycle_gate_dispatch as T;print('frozen:',len(T.UNRESOLVED_TOOLKIT_RECIPES))"` and re-run the card's own soft-wrap mutation against `outcome-review/SKILL.md`.
`Value at emission:` `frozen: 10`, and the soft-wrapped recipe is invisible to the derived sweep

#### What to do
1. `IV-28`: add a case using the long `--file=` form with a pattern operand present, so the
   `from_file` disjunct is the only term that can admit it.
2. `IV-37`: search the preceding **sentence** rather than the preceding line — a soft wrap is one line
   to CommonMark and two to a line-local reader — and disclose the ten frozen recipes as a named
   residue with a revisit condition.

#### Scope
- Files: `tests/test_report_content_contract.py`, `tests/test_lifecycle_gate_dispatch.py`
- New files: none
- Dependencies: none

#### Definition of Done
- [ ] Removing the `from_file` disjunct reddens `tests.test_report_content_contract`.
- [ ] The soft-wrapped recipe in `outcome-review/SKILL.md` is found by the derived sweep, and the
      hand-written three-carrier literal is no longer the only thing that catches it.
- [ ] The ten frozen `UNRESOLVED_TOOLKIT_RECIPES` entries are named in a residue list carrying a
      revisit condition a reader can check.
- [ ] Existing tests pass; new tests cover the change; lint and `mypy` pass.

#### Edge cases
- `grep -f patterns.txt CLAUDE.md` (short flag, filename consumed) is still admitted by the third
  disjunct alone, so the new case must use the long form to isolate the first.
- A recipe whose verb and module are on the same line is still found, so the sentence-scoped search
  is a widening and not a replacement.
- Reading past a sentence boundary into an unrelated preceding sentence produces a false positive the
  test catches.

#### Test scenarios
- **Unit:** `grep --file=p.txt 'a|b' CLAUDE.md` is admitted only when the `from_file` disjunct is
  present, and removing it fails exactly that case.
- **Integration:** the derived sweep over `outcome-review/SKILL.md` returns the soft-wrapped recipe
  with its line number, matching what the literal carrier list held.

#### Dependencies
- Blocked by: IMPL-15
- Blocks: nothing

### IMPL-18: A delegated runtime's returned values are a claim set, never evidence

**Source:** `docs/audits/operator-findings-20260903-2154-delegated-values-are-trusted.md#OP-01`
**Severity/Priority:** high
**Workstream:** I — Delegated execution
**Wave:** 2
**Reasoning tier:** high
**Test baseline:** `Ran 2392 tests in 256.6s across 51 modules (2 failed)`, exit 1 — `python3 tools/concurrent_test_run.py` with Node 22 on `PATH`, measured at `16aa807d5b5ece70ec951d9e2f4432cb3509c095` and recorded in `docs/impl-guides/merged-review-v5-impl-guide-20260901-1818-verify-report-20260903-2044.md#IV-05`. `git diff --name-only 16aa807..de1c060` returns only `docs/` paths, so the figure still holds at this guide's base `de1c0601ebcba537155eb835f3136d59dcdb78b6`. The two red modules are `tests.test_dependency_contract` (host pin drift, planned as IMPL-13) and `tests.test_project_context_contract` (the `learn-project` breach, planned as IMPL-28).

#### Context
A live read-only `codex exec` probe at `6a983f9` asked for three facts. Two came back correct
(`TESTFUNCS=240`, `SKILLS=30`); the third came back `VERSION=1.0.1` against a true `12.0.1`. The
failure is not the tool, the sandbox, git, or the data: the agent's **own first command already
printed `VERSION=12.0.1`**, it then ran `od -An -tx1 -c version.txt` whose hex row
`31 32 2e 30 2e 31` is unambiguous, misread the space-separated `-c` character row, and reported the
wrong value **in place of its own earlier correct one**. Exit status `0`, well-formed output in the
requested shape, nothing distinguishing the wrong field. `impl-verify` already carries the standing
form of the rule for implementation reports — "Treat the implementation report as a claim set to
re-measure, not current evidence" — and nothing says it for a delegated runtime.

#### Reading at guide time
`Read how` (verbatim from the source report): `python3 -c "import pathlib,re;ps=list(pathlib.Path('.').glob('*/SKILL.md'))+list(pathlib.Path('references').glob('*.md'));f=lambda t,p:len(re.findall(p,t,re.I));print({'files_requiring_independent_remeasure_of_delegated_values':sum(1 for p in ps if f(p.read_text(encoding='utf-8'),r'delegated[^.]{0,140}re-?measure')+f(p.read_text(encoding='utf-8'),r're-?measure[^.]{0,140}delegated'))})"` — run from the repository root
`Value at emission:` `{'files_requiring_independent_remeasure_of_delegated_values': 0}`

#### What to do
1. State in `references/runtime-execution.md` `## Delegated execution` that a delegated runtime's
   returned values are a **claim set**, never evidence, and that the orchestrator's own independent
   re-measurement is the admissible reading — the same standing `impl-verify` already gives an
   implementation report.
2. Keep it distinct from the launch-coordinate rule at `:725-730`, which `IMPL-15` already landed and
   which binds the **rung**, not the substance. This card adds nothing about model or effort.
3. Assert both the sentence and its separation from the coordinate rule in
   `tests/test_runtime_execution_contract.py`.

#### Scope
- Files: `references/runtime-execution.md`, `tests/test_runtime_execution_contract.py`
- New files: none
- Dependencies: none

#### Definition of Done
- [ ] The reader above returns at least 1.
- [ ] Deleting the claim-set sentence reddens `tests.test_runtime_execution_contract`; deleting the
      `:725-730` coordinate rule reddens a **different** test, so the two are separately guarded.
- [ ] `python3 tools/skill_payload_budget.py` exits 0 and no context-budget family ceiling is
      breached by the addition.
- [ ] Existing tests pass; new tests cover the change; lint and `mypy` pass.

#### Edge cases
- A delegated answer with exit status `0` and correct shape is still a claim set; the text says so in
  a sentence a test reads, so "it looked fine" is not an admissible reason to skip the re-measure.
- The rule names re-measurement of the **values**, not re-running the delegated task, so a cheap local
  command satisfies it.
- A card that delegates and records the returned value without a re-measure is a defect the contract
  names.

#### Test scenarios
- **Unit:** with the claim-set sentence removed, the contract test fails naming the missing
  obligation; the coordinate-rule test stays green.
- **Integration:** the reader above, run over the whole tracked corpus, counts at least the one file
  this card writes and no fewer after an unrelated edit elsewhere.

#### Dependencies
- Blocked by: none
- Blocks: IMPL-21

### IMPL-19: Pin an explicit `--sandbox` value and make the delegated grant repository-relative

**Source:** `docs/impl-guides/merged-review-v5-impl-guide-20260901-1818-verify-report-20260903-2044.md#IV-07`
**Severity/Priority:** ⚠️ med.
**Workstream:** I — Delegated execution
**Wave:** 2
**Reasoning tier:** high
**Test baseline:** `Ran 2392 tests in 256.6s across 51 modules (2 failed)`, exit 1 — `python3 tools/concurrent_test_run.py` with Node 22 on `PATH`, measured at `16aa807d5b5ece70ec951d9e2f4432cb3509c095` and recorded in `docs/impl-guides/merged-review-v5-impl-guide-20260901-1818-verify-report-20260903-2044.md#IV-05`. `git diff --name-only 16aa807..de1c060` returns only `docs/` paths, so the figure still holds at this guide's base `de1c0601ebcba537155eb835f3136d59dcdb78b6`. The two red modules are `tests.test_dependency_contract` (host pin drift, planned as IMPL-13) and `tests.test_project_context_contract` (the `learn-project` breach, planned as IMPL-28).

#### Context
`IMPL-16`'s safety argument refuses `--dangerously-bypass-approvals-and-sandbox` by name, and the
same round added the checked-in grant
`"Bash(codex exec --cd /Users/botmateusz/workspaces/claude/claude-skills*)"` at
`.claude/settings.json:74` — a trailing wildcard auto-approving an arbitrary delegated prompt with no
bypass flag anywhere. Neither `references/runtime-execution.md` nor any `*/SKILL.md` mentions
`--sandbox`. The grant also hardcodes one operator's absolute home directory into a distributed
toolkit.

**Two corrections from the live probe, which must be carried into the implementation:**
(a) `approval: never` and `sandbox: danger-full-access` are **not CLI defaults** as the round
recorded — they are set in the operator's own `~/.codex/config.toml`, so a fix that only refuses the
bypass flag changes nothing, because the config already grants it. (b) Passing `-s read-only` on the
invocation **does** override that config, proven in the probe transcript by
`zsh:1: operation not permitted: ps` and `tee: /dev/stderr: Operation not permitted`.

#### Reading at guide time
`Read how` (verbatim from the source report): From the repository root run `grep -n 'codex exec' .claude/settings.json` and `grep -rn -- '--sandbox' references/runtime-execution.md */SKILL.md; echo sandbox_hits=$?`.
`Value at emission:` the grant is `.claude/settings.json:74` `"Bash(codex exec --cd /Users/botmateusz/workspaces/claude/claude-skills*)"`; `sandbox_hits=1` — no occurrence anywhere in the contract or any skill

#### What to do
1. Pin an explicit sandbox value into the delegated-launch contract in
   `references/runtime-execution.md`, so a launch that omits it is not a conforming launch.
2. Pin the same value into the allowlist entry so the grant **cannot match** a launch that omits it,
   and replace the absolute home path with a repository-relative form.
3. Record the two probe corrections beside the contract, so a later reader does not repeat the
   CLI-defaults claim.
4. File the sandbox posture decision itself as an operator finding where the graph can see it —
   `IMPL-26` owns that report; hand it the question rather than writing a second copy here.

#### Scope
- Files: `references/runtime-execution.md`, `.claude/settings.json`, `references/baseline-allowlist.md`, `tests/test_lightweight_contract.py`
- New files: none
- Dependencies: none

#### Definition of Done
- [ ] `grep -rn -- '--sandbox' references/runtime-execution.md */SKILL.md` returns at least one hit,
      and the contract names one exact value rather than a list.
- [ ] `.claude/settings.json` carries no absolute `/Users/` path in the delegated grant, and a test
      asserts that absence.
- [ ] A launch string omitting the pinned sandbox value does not match the allowlist entry — asserted
      by a test that constructs both strings, not by inspection.
- [ ] Existing tests pass; new tests cover the change; lint and `mypy` pass.

#### Edge cases
- An invocation carrying `--dangerously-bypass-approvals-and-sandbox` still fails to match, but that
  is no longer the only protection — the pinned value is.
- A launch whose sandbox value differs from the pinned one is refused rather than silently admitted.
- The operator's `~/.codex/config.toml` is not read or modified by anything this card ships; the
  override is on the invocation.

#### Test scenarios
- **Unit:** the allowlist entry matches a launch carrying the pinned sandbox value and does not match
  the same launch with it removed.
- **Integration:** `grep -rn -- '--sandbox'` over the contract and every skill returns the pinned
  value, and the contract's own test reddens if the value is deleted.

#### Dependencies
- Blocked by: none
- Blocks: nothing

### IMPL-20: Make `unavailable` inadmissible in the delegation cost baseline

**Source:** `docs/impl-guides/merged-review-v5-impl-guide-20260901-1818-verify-report-20260903-2044.md#IV-10`
**Severity/Priority:** ⚠️ med.
**Workstream:** I — Delegated execution
**Wave:** 2
**Reasoning tier:** high
**Test baseline:** `Ran 2392 tests in 256.6s across 51 modules (2 failed)`, exit 1 — `python3 tools/concurrent_test_run.py` with Node 22 on `PATH`, measured at `16aa807d5b5ece70ec951d9e2f4432cb3509c095` and recorded in `docs/impl-guides/merged-review-v5-impl-guide-20260901-1818-verify-report-20260903-2044.md#IV-05`. `git diff --name-only 16aa807..de1c060` returns only `docs/` paths, so the figure still holds at this guide's base `de1c0601ebcba537155eb835f3136d59dcdb78b6`. The two red modules are `tests.test_dependency_contract` (host pin drift, planned as IMPL-13) and `tests.test_project_context_contract` (the `learn-project` breach, planned as IMPL-28).

#### Context
`IMPL-17` shipped a delegation cost baseline whose eight data cells all read `unavailable`, and the
guard the card added accepts it. `OP-05`'s recorded observable is only "the test asserting that a
delegation cost baseline is recorded and well-formed", which now exists — so `outcome-review` will
read `OP-05` as achieved against a record containing no data, while the finding's written DoD (one
guide execution wave run both ways at the same base commit) was never performed. The block is also
1,456 B of table-of-nothing on the mandatory invocation path of two families whose ceilings the same
round had to raise.

#### Reading at guide time
`Read how` (verbatim from the source report): `python3 -c "import pathlib;t=pathlib.Path('references/runtime-execution.md').read_text();i=t.index('Delegation cost baseline');s=t[i:t.index(chr(10)+'## ',i)];print('unavailable cells:',s.count('unavailable'))"` and `python3 -m unittest tests.test_runtime_execution_contract -k delegation_baseline; echo guard_exit=$?`.
`Value at emission:` 8 `unavailable` cells and `guard_exit=0` — the guard certifies the empty record

#### What to do
1. Make the guard **reject** an empty record rather than certify it: a baseline whose data cells are
   all `unavailable` is not a baseline.
2. Until the A/B run is authorized, replace the formatted table with a one-line statement that no
   baseline exists — the honest artifact, and 1,456 B off the mandatory path.
3. The probe supplies the first real numbers and they are **not** an A/B: 118 s wall clock and 35,133
   tokens for three one-line read-only facts, of which roughly 90 s went to an unrelated
   `git`/`xcodebuild` cache-warning detour after the answer was in hand. Record them as a
   single-sample observation, labelled as such, never as the A/B the finding's DoD asks for.
4. Re-file `OP-05`'s observable as the A/B delta itself rather than as the existence of a test;
   `IMPL-26` owns the report that carries operator-facing questions, and the authorization for the
   A/B run is one of them.

#### Scope
- Files: `references/runtime-execution.md`, `tests/test_runtime_execution_contract.py`
- New files: none
- Dependencies: none

#### Definition of Done
- [ ] The reader above reports 0 `unavailable` cells in the baseline block, and `guard_exit` is
      non-zero for a fixture record whose data cells are all `unavailable`.
- [ ] The block's byte size on the mandatory invocation path falls; the implementation report records
      the before and after figures with the commit each belongs to.
- [ ] The single-sample probe numbers appear labelled as a single sample, and no test reads them as
      an A/B baseline.
- [ ] Existing tests pass; new tests cover the change; lint and `mypy` pass.

#### Edge cases
- A record with seven real cells and one `unavailable` is refused too — the rule is that a data cell
  carries data, not that the majority do.
- A one-line "no baseline exists" statement is admitted by the guard and is not itself a baseline.
- The single-sample figures do not satisfy any DoD that names an A/B delta.

#### Test scenarios
- **Unit:** the guard refuses an all-`unavailable` fixture record naming the empty cells, and admits
  a record whose cells carry numbers.
- **Integration:** `references/runtime-execution.md` at HEAD contains no `unavailable` data cell in
  the baseline block, and the module's delegation-baseline tests pass.

#### Dependencies
- Blocked by: none
- Blocks: nothing

### IMPL-21: Presence assertions a second occurrence can satisfy [MERGED — 3 refs]

**Source:** `docs/impl-guides/merged-review-v5-impl-guide-20260901-1818-verify-report-20260903-2044.md#IV-23`
**Source:** `docs/impl-guides/merged-review-v5-impl-guide-20260901-1818-verify-report-20260903-2044.md#IV-29`
**Source:** `docs/impl-guides/merged-review-v5-impl-guide-20260901-1818-verify-report-20260903-2044.md#IV-30`
**Severity/Priority:** ⚠️ med.
**Workstream:** J — Document-wide presence assertions
**Wave:** 3
**Reasoning tier:** standard
**Test baseline:** `Ran 2392 tests in 256.6s across 51 modules (2 failed)`, exit 1 — `python3 tools/concurrent_test_run.py` with Node 22 on `PATH`, measured at `16aa807d5b5ece70ec951d9e2f4432cb3509c095` and recorded in `docs/impl-guides/merged-review-v5-impl-guide-20260901-1818-verify-report-20260903-2044.md#IV-05`. `git diff --name-only 16aa807..de1c060` returns only `docs/` paths, so the figure still holds at this guide's base `de1c0601ebcba537155eb835f3136d59dcdb78b6`. The two red modules are `tests.test_dependency_contract` (host pin drift, planned as IMPL-13) and `tests.test_project_context_contract` (the `learn-project` breach, planned as IMPL-28).

#### Context
Three assertions share one mechanism: a bare presence check over a whole block or document, which a
**second, unrelated occurrence** of the same token satisfies, so the sentence the guard exists to
protect can be destroyed without reddening anything. `IV-23` — `assertRegex(recovery, r'\bproceed\b')`
over the recovery block, where a second `proceed` lives in the HEAD-already-equal branch; flipping the
clean-ancestor branch to `**halt**` leaves 185 tests green, and that exact regression cost this
project up to 468,184 sub-agent tokens for zero cards, three times. `IV-29` —
`assertIn('skipped', directive)` over a paragraph whose own rationale clause contains `skipped`, so
the report-what-was-skipped obligation can be dropped entirely. `IV-30` — `assertIn(str(n), text)`
where `229` also occurs inside `(229 - 209) // 25`, and `test_each_minting_skill_states_its_own_hop_cost`
searches for `25`, which matches inside `255`, so deleting the hop-cost claim reddens nothing.

#### Reading at guide time
`Read how` for `#IV-23` (verbatim): `python3 -c "import pathlib;p=pathlib.Path('references/runtime-execution.md');t=p.read_text();p.write_text(t.replace('proceed','**halt**',1))" && python3 -m unittest tests.test_runtime_execution_contract; echo mutated_exit=$?; git checkout -- references/runtime-execution.md` and read `mutated_exit` — it must become non-zero for this finding to be closed.
`Value at emission:` `mutated_exit=0`, 185 tests green with the clean-ancestor branch telling the agent to halt

`Read how` for `#IV-29` (verbatim): From the repository root run `python3 -m unittest tests.test_brain_memory_contract -k over_bound_read; echo base_exit=$?`, then delete the directive's report-what-was-skipped sentence from `references/memory-schema.md`, re-run the same command, and read whether the status changes; restore with `git checkout -- references/memory-schema.md`.
`Value at emission:` `base_exit=0`; the same status after the sentence is deleted — the assertion is satisfied by the rationale clause alone

`Read how` for `#IV-30` (verbatim): From the repository root run `python3 -m unittest tests.test_naming_ceiling_contract; echo base_exit=$?`, then delete the hop-cost sentence from `impl-guide/SKILL.md`, re-run the same command and read the status, then restore with `git checkout -- impl-guide/SKILL.md`.
`Value at emission:` `base_exit=0` and the same status after the claim is deleted, because `25` still matches inside `255`

#### What to do
1. `IV-23`: anchor the assertion to the sentence containing `merge --ff-only`, so the clean-ancestor
   branch is the only text that can satisfy it.
2. `IV-29`: slice the directive's imperative clause first, then assert inside it, so the rationale
   cannot satisfy the guard on the obligation's behalf.
3. `IV-30`: anchor both readings on the sentence making the claim — match the claim's own phrasing, or
   slice the stating paragraph first — so a bare numeral elsewhere in the document cannot satisfy them.

#### Scope
- Files: `tests/test_runtime_execution_contract.py`, `tests/test_brain_memory_contract.py`, `references/memory-schema.md`, `tests/test_naming_ceiling_contract.py`
- New files: none
- Dependencies: none

#### Definition of Done
- [ ] Each of the three `Read how` mutations above changes its recorded status after this card:
      `mutated_exit` non-zero for `IV-23`, and a changed status for `IV-29` and `IV-30`.
- [ ] No assertion in the three modules matches a number inside a longer number: a probe replacing
      `255` with `2255` in `impl-guide/SKILL.md` does not accidentally satisfy the hop-cost check.
- [ ] Existing tests pass; new tests cover the change; lint and `mypy` pass.

#### Edge cases
- The recovery block's second, unrelated `proceed` still exists and no longer satisfies the guard.
- `references/review-lifecycle.md`'s arithmetic occurrence of `229` no longer satisfies the ceiling
  presence check.
- The `memory-schema` rationale clause keeps its wording; only the assertion's window narrows.

#### Test scenarios
- **Unit:** flipping the clean-ancestor branch to `**halt**` fails
  `tests.test_runtime_execution_contract` naming the ff-only sentence.
- **Integration:** deleting the hop-cost sentence from `impl-guide/SKILL.md` fails
  `tests.test_naming_ceiling_contract`, and restoring it returns the module to green.

#### Dependencies
- Blocked by: IMPL-1, IMPL-14, IMPL-18
- Blocks: IMPL-28

### IMPL-22: Close the two `report-sweep-cost` findings with a `landed` decision row

**Source:** `docs/impl-guides/merged-review-v5-impl-guide-20260901-1818-verify-report-20260903-2044.md#IV-01`
**Severity/Priority:** ❌ crit.
**Workstream:** K — Ledger of record and the context-budget fixture
**Wave:** 4
**Reasoning tier:** high
**Test baseline:** `Ran 2392 tests in 256.6s across 51 modules (2 failed)`, exit 1 — `python3 tools/concurrent_test_run.py` with Node 22 on `PATH`, measured at `16aa807d5b5ece70ec951d9e2f4432cb3509c095` and recorded in `docs/impl-guides/merged-review-v5-impl-guide-20260901-1818-verify-report-20260903-2044.md#IV-05`. `git diff --name-only 16aa807..de1c060` returns only `docs/` paths, so the figure still holds at this guide's base `de1c0601ebcba537155eb835f3136d59dcdb78b6`. The two red modules are `tests.test_dependency_contract` (host pin drift, planned as IMPL-13) and `tests.test_project_context_contract` (the `learn-project` breach, planned as IMPL-28).

#### Context
`e8beaf8` ships production code and tests — `tests/test_report_content_contract.py` +196/-7 and
`tools/lifecycle_gate_dispatch.py` +25 — for
`docs/audits/operator-findings-20260903-1355-report-sweep-cost.md#OP-01` and `#OP-02`, both of which
`finding_guard.py open` still prints as `unplanned … no guide`. No card, guide, implementation report
or decision row covers a line of it. `landed` is the closure word for done work no card planned, and
this round used it once already, for the payload-target raise.

#### Reading at guide time
`Read how` (verbatim from the source report): From the repository root run `python3 references/finding_guard.py open --root . 2>/dev/null > /tmp/open.txt; grep -c report-sweep-cost /tmp/open.txt; grep -c 'no guide' /tmp/open.txt`; the first count must fall to `0` for this finding to be closed.
`Value at emission:` `2` rows for `report-sweep-cost`, both `unplanned … no guide`, at HEAD `16aa807`

#### What to do
1. Create `docs/audits/operator-decisions-YYYYMMDD-HHMM.md` — **this round's single decisions report
   of record**, with a complete Handoff. `IMPL-23`, `IMPL-24` and `IMPL-29` extend the same file; it is
   created once, in this agent.
2. Write one `landed` row per finding, in the shape `references/review-lifecycle.md` defines, with all
   three mandatory tail cells: a `Delivery commit` the checker **resolves** — `e8beaf8` — a `Read how`
   a third party can re-run, and a `Value at decision` you measure now rather than recall.
3. Do not retro-fit a card. The work is done; `landed` is the word for it, and it drops no planned work.

#### Scope
- Files: `docs/audits/operator-decisions-YYYYMMDD-HHMM.md`
- New files: that decisions report
- Dependencies: none

#### Definition of Done
- [ ] The reader above returns `0` rows for `report-sweep-cost`.
- [ ] Both rows carry a `Delivery commit` the checker resolves; `git cat-file -e e8beaf8` succeeds and
      the SHA is read from git, never typed from memory.
- [ ] `python3 references/finding_guard.py check --root . --base HEAD` exits 0 with the decisions
      report staged.
- [ ] Each `Read how` is run verbatim before the report is committed and its output recorded as
      `Value at decision`.

#### Edge cases
- A `landed` row whose `Delivery commit` does not resolve is refused; a seven-hex-character string
  alone is not a resolution.
- A `landed` row for a finding any active card plans is refused — neither of these two is planned here.
- The decisions report is created exactly once this round; a second file for the same round is a defect.

#### Test scenarios
- **Unit:** `finding_guard.py check` refuses a `landed` row missing any of the three tail cells,
  naming the missing cell.
- **Integration:** with the report staged, `python3 tools/lifecycle_gate_dispatch.py --root . --path
  <report> --execute` exits 0 and the open set loses exactly two rows.

#### Dependencies
- Blocked by: none
- Blocks: IMPL-23, IMPL-24, IMPL-26, IMPL-29

### IMPL-23: Record the guide-head decision between the two `merged-review-v5` guides

**Source:** `docs/impl-guides/merged-review-v5-impl-guide-20260901-1818-verify-report-20260903-2044.md#IV-02`
**Severity/Priority:** ❌ crit.
**Workstream:** K — Ledger of record and the context-budget fixture
**Wave:** 4
**Reasoning tier:** high
**Test baseline:** `Ran 2392 tests in 256.6s across 51 modules (2 failed)`, exit 1 — `python3 tools/concurrent_test_run.py` with Node 22 on `PATH`, measured at `16aa807d5b5ece70ec951d9e2f4432cb3509c095` and recorded in `docs/impl-guides/merged-review-v5-impl-guide-20260901-1818-verify-report-20260903-2044.md#IV-05`. `git diff --name-only 16aa807..de1c060` returns only `docs/` paths, so the figure still holds at this guide's base `de1c0601ebcba537155eb835f3136d59dcdb78b6`. The two red modules are `tests.test_dependency_contract` (host pin drift, planned as IMPL-13) and `tests.test_project_context_contract` (the `learn-project` breach, planned as IMPL-28).

#### Context
The `-1818` round ran the older of two `merged-review-v5` guides. `…-1905.md` was committed at
`ffab26f` after `dc65288` added `…-1818.md`, carries 76 `### IMPL-` headings against 75, and its extra
card `IMPL-86` is the only critical, not-attempted row in the whole open set. The delivered tree
carries two near-identical half-megabyte guides for one body of work and the newer one is entirely
unexecuted. The operator has decided: `IMPL-86` executes, from **its own guide**, in wave 1 of this
chapter, sharing Agent 1 with `IMPL-1`.

#### Reading at guide time
`Read how` (verbatim from the source report): From the repository root run `python3 references/finding_guard.py open --root . 2>/dev/null > /tmp/open.txt; grep 'not attempted' /tmp/open.txt > /tmp/na.txt; grep -c critical /tmp/na.txt`.
`Value at emission:` `1` — `operator-findings-20260901-1850-wave-axis-and-per-card-tier.md#OP-01`, planned as `…-1905.md#IMPL-86`

#### What to do
Add one decision row to the decisions report `IMPL-22` creates, naming `…-1905.md` as the head and
recording that `IMPL-86` was executed from that guide in wave 1 of this chapter. Do **not** re-plan,
re-mint or fold `IMPL-86` into this lineage: its guide root is `…-1905.md` and the direct-replan
provenance form does not admit a retro-graft.

#### Scope
- Files: `docs/audits/operator-decisions-YYYYMMDD-HHMM.md`
- New files: none — extends the file `IMPL-22` creates, in the same agent
- Dependencies: none

#### Definition of Done
- [ ] The reader above returns `0` critical not-attempted rows.
- [ ] No `### IMPL-86` heading exists in this guide, and no card here cites
      `operator-findings-20260901-1850-wave-axis-and-per-card-tier.md#OP-01` as a `**Source:**`.
- [ ] `python3 references/finding_guard.py check --root . --base HEAD` exits 0.

#### Edge cases
- The decision names one head; a row naming both guides as heads is a defect.
- Executing `IMPL-86` from `…-1905.md` leaves that guide's other 75 cards untouched and still open.
- A `rejected` row for the same `OP-01` would contradict the executed card and is refused.

#### Test scenarios
- **Unit:** `finding_guard.py` resolves the decision row's guide reference to `…-1905.md#IMPL-86` and
  errors if it names a card of this guide instead.
- **Integration:** after wave 1, the open set carries no critical not-attempted row.

#### Dependencies
- Blocked by: IMPL-22
- Blocks: nothing

### IMPL-24: Restate `headroom_rule` against the ceilings that exist, and close the raise

**Source:** `docs/impl-guides/merged-review-v5-impl-guide-20260901-1818-verify-report-20260903-2044.md#IV-12`
**Severity/Priority:** ⚠️ med.
**Workstream:** K — Ledger of record and the context-budget fixture
**Wave:** 4
**Reasoning tier:** high
**Test baseline:** `Ran 2392 tests in 256.6s across 51 modules (2 failed)`, exit 1 — `python3 tools/concurrent_test_run.py` with Node 22 on `PATH`, measured at `16aa807d5b5ece70ec951d9e2f4432cb3509c095` and recorded in `docs/impl-guides/merged-review-v5-impl-guide-20260901-1818-verify-report-20260903-2044.md#IV-05`. `git diff --name-only 16aa807..de1c060` returns only `docs/` paths, so the figure still holds at this guide's base `de1c0601ebcba537155eb835f3136d59dcdb78b6`. The two red modules are `tests.test_dependency_contract` (host pin drift, planned as IMPL-13) and `tests.test_project_context_contract` (the `learn-project` breach, planned as IMPL-28).

#### Context
Four context-family ceilings were raised mid-round by direct commit `3d8e8bf` with no card, guide or
decision row, while the round's cards were being measured against that same guard. The fixture's
`headroom_rule` still reads `ceiling = measured_max * 1.10, rounded up to the next 1,000 B` and four
of five ceilings now diverge from it by 6,000 to 74,000 B; only `design` obeys it. The replacement
derivation exists only inside an operator-findings report's `## Handoff`. The same round's
payload-target raise — an identical class of action — received a fully-formed `landed` row, so one
delivery closed the same shape two different ways.

#### Reading at guide time
`Read how` (verbatim from the source report): `python3 -c "import json;d=json.load(open('tests/fixtures/skill-behaviour/context-budget.json'));print({n:round(p['ceiling_bytes']/p['measured_max_bytes'],3) for n,p in d['families'].items()});print(d['headroom_rule'][:70])"`
`Value at emission:` `{'review': 1.506, 'delivery': 1.555, 'experience': 1.152, 'design': 1.109, 'memory': 1.377}` against a stated rule of 1.10

#### What to do
1. Either restate `headroom_rule` as the rule that actually produced these numbers, or re-derive the
   ceilings under the published rule. Record which, and why.
2. Add a `landed` row to the decisions report `IMPL-22` creates, closing
   `docs/audits/operator-findings-20260903-1121-context-ceilings-limit-capability.md#OP-01` with
   `3d8e8bf` as the `Delivery commit`, a re-runnable `Read how`, and a `Value at decision` measured now.

#### Scope
- Files: `tests/fixtures/skill-behaviour/context-budget.json`, `docs/audits/operator-decisions-YYYYMMDD-HHMM.md`
- New files: none
- Dependencies: none

#### Definition of Done
- [ ] Every family's `ceiling_bytes / measured_max_bytes` ratio satisfies the fixture's own stated
      `headroom_rule`, read from the fixture rather than from any document.
- [ ] The reader above no longer shows a family diverging from the stated rule.
- [ ] `git cat-file -e 3d8e8bf` succeeds and that SHA appears as the row's `Delivery commit`.
- [ ] `python3 -m unittest tests.test_skill_behaviour` passes; `finding_guard.py check` exits 0.

#### Edge cases
- Lowering a ceiling is legal only after the derivation that made it an equality is deleted first;
  this card states which direction it took and why.
- A restated rule that no family satisfies is a defect, not a restatement.
- The `landed` row is refused if `3d8e8bf` does not resolve.

#### Test scenarios
- **Unit:** a fixture family whose ratio violates the stated rule fails `tests.test_skill_behaviour`
  naming that family.
- **Integration:** the whole-tree run leaves `tests.test_skill_behaviour` green and the open set loses
  the context-ceilings row.

#### Dependencies
- Blocked by: IMPL-22
- Blocks: IMPL-31

### IMPL-25: Assert the flow-speed receipt's previous ceiling against the base commit's own fixture

**Source:** `docs/impl-guides/merged-review-v5-impl-guide-20260901-1818-verify-report-20260903-2044.md#IV-13`
**Severity/Priority:** ⚠️ med.
**Workstream:** K — Ledger of record and the context-budget fixture
**Wave:** 4
**Reasoning tier:** high
**Test baseline:** `Ran 2392 tests in 256.6s across 51 modules (2 failed)`, exit 1 — `python3 tools/concurrent_test_run.py` with Node 22 on `PATH`, measured at `16aa807d5b5ece70ec951d9e2f4432cb3509c095` and recorded in `docs/impl-guides/merged-review-v5-impl-guide-20260901-1818-verify-report-20260903-2044.md#IV-05`. `git diff --name-only 16aa807..de1c060` returns only `docs/` paths, so the figure still holds at this guide's base `de1c0601ebcba537155eb835f3136d59dcdb78b6`. The two red modules are `tests.test_dependency_contract` (host pin drift, planned as IMPL-13) and `tests.test_project_context_contract` (the `learn-project` breach, planned as IMPL-28).

#### Context
The round's remeasurement record carries wrong `previous_ceiling_bytes` for three of five families —
review 115,000, delivery 128,000, experience 130,000 against actual base ceilings of 124,000, 137,000,
144,000 — while `previous_measured_max_bytes` is correct in all five, which shows the max was read
from the base fixture and the ceiling was not.
`test_the_flow_speed_receipt_continues_the_v4_contracts_receipt` asserts the new record's
`previous_ceiling_bytes` equals the **previous record's** copy of it, never the ceiling in force, so
the chain copies an obsolete number forward indefinitely and the suite is green over the error. The
fixture's top-level provenance is stale too: `measured_at_commit` names a 2026-08-26 commit with "29
installed skills" while there are 30, and `current_remeasure` reads 2026-08-19.

#### Reading at guide time
`Read how` (verbatim from the source report): `python3 -c "import json,subprocess;live=json.load(open('tests/fixtures/skill-behaviour/context-budget.json'))['families'];base=json.loads(subprocess.run(['git','show','dc65288:tests/fixtures/skill-behaviour/context-budget.json'],capture_output=True,text=True).stdout)['families'];print({n:(p['flow_speed_remeasurement']['previous_ceiling_bytes'],base[n]['ceiling_bytes']) for n,p in live.items()})"`
`Value at emission:` `{'review': (115000, 124000), 'delivery': (128000, 137000), 'experience': (130000, 144000), 'design': (57000, 57000), 'memory': (85000, 85000)}`

#### What to do
1. Correct the three wrong `previous_ceiling_bytes` values.
2. Change the assertion to compare the receipt's `previous_ceiling_bytes` against the **base commit's
   own fixture**, read through git, not against the previous receipt's copy of it.
3. Refresh `measured_at_commit` and `current_remeasure` whenever any ceiling under them moves, and
   assert that coupling.
**Careful:** `"review": {` appears in several dicts in `tests/test_skill_behaviour.py`; a regex
walking from `"<family>": {` to the next `    },` hits `B0_CONTEXT_REMEASUREMENT_HISTORY` first and
silently rewrites recorded history. Slice the one constant you mean by index before substituting.

#### Scope
- Files: `tests/fixtures/skill-behaviour/context-budget.json`, `tests/test_skill_behaviour.py`
- New files: none
- Dependencies: none

#### Definition of Done
- [ ] The reader above returns five pairs whose two members are equal.
- [ ] Setting any family's `previous_ceiling_bytes` to the previous receipt's stale copy reddens
      `tests.test_skill_behaviour`.
- [ ] `measured_at_commit` resolves under `git cat-file -e` and its recorded skill count equals
      `len(glob('*/SKILL.md'))`.
- [ ] `test_retained_b0_b2_history_rejects_coordinated_predecessor_rewrite` and its six siblings pass.

#### Edge cases
- A family whose ceiling did not move has equal previous and current values and is still asserted.
- The retained B0/B2 history is not rewritten by this card; the guard that catches such a rewrite
  stays green.
- `measured_at_commit` pointing at a commit that does not resolve is a defect the test names.

#### Test scenarios
- **Unit:** with `review`'s `previous_ceiling_bytes` set back to 115,000, the assertion fails naming
  `review` and both numbers.
- **Integration:** the base fixture is read through `git show` at the recorded base commit, so the
  assertion holds without any network or working-tree state.

#### Dependencies
- Blocked by: IMPL-22
- Blocks: nothing

### IMPL-26: File the three open operator decisions where the finding graph can see them

**Source:** `docs/impl-guides/merged-review-v5-impl-guide-20260901-1818-verify-report-20260903-2044.md#IV-20`
**Severity/Priority:** ⚠️ med.
**Workstream:** K — Ledger of record and the context-budget fixture
**Wave:** 4
**Reasoning tier:** high
**Test baseline:** `Ran 2392 tests in 256.6s across 51 modules (2 failed)`, exit 1 — `python3 tools/concurrent_test_run.py` with Node 22 on `PATH`, measured at `16aa807d5b5ece70ec951d9e2f4432cb3509c095` and recorded in `docs/impl-guides/merged-review-v5-impl-guide-20260901-1818-verify-report-20260903-2044.md#IV-05`. `git diff --name-only 16aa807..de1c060` returns only `docs/` paths, so the figure still holds at this guide's base `de1c0601ebcba537155eb835f3136d59dcdb78b6`. The two red modules are `tests.test_dependency_contract` (host pin drift, planned as IMPL-13) and `tests.test_project_context_contract` (the `learn-project` breach, planned as IMPL-28).

#### Context
Three operator decisions the round needed were never answered and none appears on any card list a
later reader would consult; each is visible only inside a 666-line implementation report's deviation
list. Item 10: the billing read still returns `404` needing the `user` scope, so the Actions-billing
hypothesis for CI's redness stays unconfirmed and `gh auth refresh -h github.com -s user` remains
un-run. Item 9: `IMPL-17`'s question — which cards may be implemented twice, and whether the second
run's spend is authorized — never reached the operator, which is why the delegation baseline is empty.
Item 18: the `codex exec` sandbox posture. A pending operator decision buried in a deviation list is
indistinguishable from a decision nobody needed.

#### Reading at guide time
`Read how` (verbatim from the source report): From the repository root run `grep -rlc 'gh auth refresh' docs/audits/operator-findings-*.md docs/audits/operator-decisions-*.md; echo refresh_status=$?` and the same two commands with `danger-full-access` and `implemented twice` substituted for the pattern.
`Value at emission:` `1` operator artifact names `gh auth refresh`, `0` name `danger-full-access`, `0` name `implemented twice` — two of the three questions exist nowhere the finding graph can reach

#### What to do
Write the three as findings in one new `docs/audits/operator-findings-YYYYMMDD-HHMM.md`, in the shape
`operator-brief` owns, each carrying its question, its blast radius, and what each option costs or
forecloses. `IMPL-19` and `IMPL-20` hand this card the sandbox and A/B-authorization questions rather
than writing their own copies. Route the report through `/guide-me`; decide nothing here.

#### Scope
- Files: `docs/audits/operator-findings-YYYYMMDD-HHMM.md`
- New files: that operator-findings report
- Dependencies: none

#### Definition of Done
- [ ] The reader above returns a non-zero count for all three patterns.
- [ ] Each of the three rows carries an `## Expected effects` row whose `Read how` is executed
      verbatim before commit and whose output is the recorded `Value at emission`.
- [ ] `python3 references/finding_guard.py check --root . --base HEAD` exits 0 with the report staged.
- [ ] No option is chosen and no decision row is written by this card.

#### Edge cases
- A question restated without its options and their costs is a defect: the blast-radius and
  cost-per-option columns are what make it answerable.
- Filing a question the operator already answered elsewhere duplicates an identity; each of the three
  is checked against the open set first.
- The report is a source, never a decision; nothing here closes anything.

#### Test scenarios
- **Unit:** the report parses under the operator-findings contract with three `OP-nn` rows and a
  complete Handoff.
- **Integration:** `finding_guard.py open` prints three new rows, each `unplanned … no guide`, which is
  the correct state for a question awaiting an answer.

#### Dependencies
- Blocked by: IMPL-22
- Blocks: nothing

### IMPL-27: Bind the two context-budget guards that never bound [MERGED — 2 refs]

**Source:** `docs/impl-guides/merged-review-v5-impl-guide-20260901-1818-verify-report-20260903-2044.md#IV-25`
**Source:** `docs/impl-guides/merged-review-v5-impl-guide-20260901-1818-verify-report-20260903-2044.md#IV-26`
**Severity/Priority:** ⚠️ med.
**Workstream:** K — Ledger of record and the context-budget fixture
**Wave:** 4
**Reasoning tier:** high
**Test baseline:** `Ran 2392 tests in 256.6s across 51 modules (2 failed)`, exit 1 — `python3 tools/concurrent_test_run.py` with Node 22 on `PATH`, measured at `16aa807d5b5ece70ec951d9e2f4432cb3509c095` and recorded in `docs/impl-guides/merged-review-v5-impl-guide-20260901-1818-verify-report-20260903-2044.md#IV-05`. `git diff --name-only 16aa807..de1c060` returns only `docs/` paths, so the figure still holds at this guide's base `de1c0601ebcba537155eb835f3136d59dcdb78b6`. The two red modules are `tests.test_dependency_contract` (host pin drift, planned as IMPL-13) and `tests.test_project_context_contract` (the `learn-project` breach, planned as IMPL-28).

#### Context
Two guards over the same fixture are green because the fixture never got the edit their cards scoped.
`IV-25` — `IMPL-42`'s consuming test begins `if DELIVERY_ROUND_RECORD not in self.budget:
self.skipTest(...)` and is the module's one skipped result, because `mandated_delivery_round` was
never written; the fixture also still publishes the rationale `OP-11` contradicted. The verification
proved the guard is real by inserting four deliberately-wrong records, each of which reddened it.
`IV-26` — the delivered tree violates both of `IMPL-72`'s explicit prohibitions: four `ceiling_bytes`
moved where the DoD required zero, and the diff also changed all five
`latest_remeasurement_rationale` strings and the top-level `on_failure`.

#### Reading at guide time
`Read how` for `#IV-25` (verbatim): From the repository root run `python3 -m unittest tests.test_skill_behaviour > /tmp/sb.log 2>&1; tail -3 /tmp/sb.log` and read the `OK (skipped=N)` line, then `python3 -c "import json;print('mandated_delivery_round' in json.load(open('tests/fixtures/skill-behaviour/context-budget.json')))"`.
`Value at emission:` `OK (skipped=1)` — the skip is this guard — and `False` for the key it reads

`Read how` for `#IV-26` (verbatim): `python3 -c "import json,subprocess;live=json.load(open('tests/fixtures/skill-behaviour/context-budget.json'))['families'];base=json.loads(subprocess.run(['git','show','dc65288:tests/fixtures/skill-behaviour/context-budget.json'],capture_output=True,text=True).stdout)['families'];print(sum(1 for n in live if live[n]['ceiling_bytes'] != base[n]['ceiling_bytes']))"`
`Value at emission:` `4` — the card's DoD requires `0`

#### What to do
1. `IV-25`: make the one-file fixture edit `IMPL-42` scoped — drop the contradicted claim and add
   `mandated_delivery_round` with the chain, `chain_length` 4, `mandatory_path_bytes` 590434,
   `distinct_bytes` 292701 and a `no_ceiling_applies` statement. The guard then binds and the skip
   disappears.
2. `IV-26`: reconcile the card with the tree, not the tree with the card. The ceilings were raised
   deliberately by an operator decision (`IMPL-24` closes that raise), so record that `IMPL-72`'s
   prohibition was overtaken and re-derive its DoD against the post-raise fixture. `IMPL-72` cannot be
   closed `verified` while both its prohibitions are false; the record goes in the decisions report
   `IMPL-22` creates.

#### Scope
- Files: `tests/fixtures/skill-behaviour/context-budget.json`, `tests/test_skill_behaviour.py`, `docs/audits/operator-decisions-YYYYMMDD-HHMM.md`
- New files: none
- Dependencies: none

#### Definition of Done
- [ ] `tests.test_skill_behaviour` reports `OK` with `skipped=0`, and the `mandated_delivery_round`
      key is present.
- [ ] Each of the four deliberately-wrong records the verification used still reddens the guard.
- [ ] The contradicted per-skill rationale no longer appears in the fixture.
- [ ] The decisions report records that `IMPL-72`'s prohibition was overtaken, with the re-derived DoD.
- [ ] Existing tests pass; lint and `mypy` pass.

#### Edge cases
- Adding the key with a wrong `chain_length` reddens the guard; the guard is real and only its subject
  was missing.
- Recording the overtaking is not the same as closing `IMPL-72` `verified`; the record states which
  prohibition was overtaken and why.
- Re-deriving the DoD against the post-raise fixture does not itself move any ceiling.

#### Test scenarios
- **Unit:** with `mandated_delivery_round` present but `chain_length` set to 3, the guard fails naming
  the chain length.
- **Integration:** `python3 -m unittest tests.test_skill_behaviour` reports zero skips and the module
  stays green.

#### Dependencies
- Blocked by: IMPL-22, IMPL-24
- Blocks: IMPL-31

### IMPL-28: Bring `learn-project` back under its context budget

**Source:** `docs/impl-guides/merged-review-v5-impl-guide-20260901-1818-verify-report-20260903-2044.md#IV-04`
**Severity/Priority:** ❌ crit.
**Workstream:** K — Ledger of record and the context-budget fixture
**Wave:** 4
**Reasoning tier:** high
**Test baseline:** `Ran 2392 tests in 256.6s across 51 modules (2 failed)`, exit 1 — `python3 tools/concurrent_test_run.py` with Node 22 on `PATH`, measured at `16aa807d5b5ece70ec951d9e2f4432cb3509c095` and recorded in `docs/impl-guides/merged-review-v5-impl-guide-20260901-1818-verify-report-20260903-2044.md#IV-05`. `git diff --name-only 16aa807..de1c060` returns only `docs/` paths, so the figure still holds at this guide's base `de1c0601ebcba537155eb835f3136d59dcdb78b6`. The two red modules are `tests.test_dependency_contract` (host pin drift, planned as IMPL-13) and `tests.test_project_context_contract` (the `learn-project` breach, planned as IMPL-28).

#### Context
`invocation_bytes("learn-project")` went from 57,980 B at base `4836089` to 60,654 B at HEAD against
a 60,292 B budget, and `tests.test_project_context_contract` is red with
`AssertionError: 60654 not less than 60292`. `learn-project/SKILL.md` is byte-identical to base: the
whole breach comes from three shared references it transitively reads — `references/memory-schema.md`
+1,247 B, `references/quality-feedback-loop.md` +1,104 B, `references/baseline-allowlist.md` +323 B.
No card in the 75-card set named `learn-project`: a guard broken in a module no card owned.

#### Reading at guide time
`Read how` (verbatim from the source report): From the repository root run `python3 -c "import sys;sys.path.insert(0,'.');from tests.test_skill_behaviour import invocation_bytes;print(invocation_bytes('learn-project'))"` and then `python3 -m unittest tests.test_project_context_contract; echo module_exit=$?`.
`Value at emission:` `60654` with `module_exit=1` at `16aa807`; `57980` and a green module at `4836089`

#### What to do
Choose one and record which: trim the three shared references back under the assertion, move the added
material off `learn-project`'s mandatory path behind a condition, or re-record the assertion with the
rigour the context-budget fixture demands — a derivation, a recorded round, and a decision row in the
report `IMPL-22` creates. Do not raise the number silently.
**Note the ordering:** `IMPL-21` edits `references/memory-schema.md` in wave 3 and `IMPL-19` edits
`references/baseline-allowlist.md` in wave 2, so this card measures **after** both; re-derive the
byte figures at your own base rather than reusing the ones above.

#### Scope
- Files: `references/memory-schema.md`, `references/quality-feedback-loop.md`, `references/baseline-allowlist.md`, `tests/test_project_context_contract.py`, `docs/audits/operator-decisions-YYYYMMDD-HHMM.md`
- New files: none
- Dependencies: none

#### Definition of Done
- [ ] `python3 -m unittest tests.test_project_context_contract` exits 0.
- [ ] The reader above returns a figure below the assertion's budget, measured at this card's own
      commit and recorded with that commit.
- [ ] If the assertion was re-recorded rather than met, a decision row carries the derivation and the
      round; no number moves without one.
- [ ] Existing tests pass; lint and `mypy` pass.

#### Edge cases
- Trimming a reference must not remove a sentence another card's test asserts on — the wave order
  above exists for exactly that reason, and a trim that reddens `tests.test_brain_memory_contract` is
  the falsifying case.
- Moving material behind a condition removes it from the mandatory path only if `invocation_files`
  stops reaching it; the reader is the proof, not the intent.
- A silent budget raise reddens the decision-row assertion.

#### Test scenarios
- **Unit:** `invocation_bytes("learn-project")` is strictly below the recorded budget.
- **Integration:** the whole-tree run leaves `tests.test_project_context_contract` green, reducing the
  baseline's two red modules by one.

#### Dependencies
- Blocked by: IMPL-21, IMPL-22
- Blocks: IMPL-31

### IMPL-29: Restate the DoD condition that was already false when its card started

**Source:** `docs/impl-guides/merged-review-v5-impl-guide-20260901-1818-verify-report-20260903-2044.md#IV-32`
**Severity/Priority:** ⚠️ med.
**Workstream:** K — Ledger of record and the context-budget fixture
**Wave:** 4
**Reasoning tier:** high
**Test baseline:** `Ran 2392 tests in 256.6s across 51 modules (2 failed)`, exit 1 — `python3 tools/concurrent_test_run.py` with Node 22 on `PATH`, measured at `16aa807d5b5ece70ec951d9e2f4432cb3509c095` and recorded in `docs/impl-guides/merged-review-v5-impl-guide-20260901-1818-verify-report-20260903-2044.md#IV-05`. `git diff --name-only 16aa807..de1c060` returns only `docs/` paths, so the figure still holds at this guide's base `de1c0601ebcba537155eb835f3136d59dcdb78b6`. The two red modules are `tests.test_dependency_contract` (host pin drift, planned as IMPL-13) and `tests.test_project_context_contract` (the `learn-project` breach, planned as IMPL-28).

#### Context
`IMPL-9` DoD bullet 4's open-set half is inadmissible: the ref it requires to stay open was closed
`verified` by `merged-review-v5-impl-guide-20260901-1244#IMPL-1` before this guide's base commit, so
the condition could never have been satisfied at any point in the round. The implementation report's
`## Probe results` declares "No probe owed … a text-and-open-set assertion read by finding_guard.py
open" — a reason not to probe rather than a reading — so the open set was never read for this bullet.
A DoD condition false before the card starts cannot be evidence of anything.

#### Reading at guide time
`Read how` (verbatim from the source report): From the repository root run `python3 references/finding_guard.py open --root . 2>/dev/null > /tmp/open.txt; grep -c 'merged-review-v5-impl-guide-20260901-1244' /tmp/open.txt` and read the DoD bullet's named ref against that listing.
`Value at emission:` the named ref is absent from the open set — it was closed `verified` before this guide's base

#### What to do
The `-1818` guide is committed and immutable, so nothing is edited in place. Record the corrected
statement in the decisions report `IMPL-22` creates: name the bullet, say that its open-set half was
false at the guide's own base, and state the admissible replacement — either a ref open at that base
or the text half alone. Then add the general obligation where a future guide reads it: a DoD bullet
asserting a ref is open must be checked against the open set **at the guide's base**, and
`impl-guide` must not emit one that is already closed.

#### Scope
- Files: `docs/audits/operator-decisions-YYYYMMDD-HHMM.md`, `references/review-lifecycle.md`, `tests/test_falsifiable_card_contract.py`
- New files: none
- Dependencies: none

#### Definition of Done
- [ ] The decisions report names the bullet, the ref, and why the condition was unsatisfiable.
- [ ] `references/review-lifecycle.md` states the base-commit check for open-set DoD bullets, and a
      test asserts that sentence.
- [ ] A fixture card whose DoD names a ref closed at the guide's base is refused by the reader, naming
      the ref.
- [ ] `finding_guard.py check` exits 0; lint and `mypy` pass.

#### Edge cases
- A DoD bullet asserting a ref **closes** is unaffected; only the "stays open" shape is checked.
- A ref open at the base and closed by the card's own work satisfies the rule.
- Deleting the base-commit sentence reddens the contract test.

#### Test scenarios
- **Unit:** the reader refuses a fixture DoD naming an already-closed ref and admits one naming an
  open ref.
- **Integration:** this guide's own cards carry no open-set DoD bullet naming a ref closed at
  `de1c060`.

#### Dependencies
- Blocked by: IMPL-22, IMPL-14
- Blocks: nothing

### IMPL-30: One reader for the payload target and its derivation of record [MERGED — 2 refs]

**Source:** `docs/impl-guides/merged-review-v5-impl-guide-20260901-1818-verify-report-20260903-2044.md#IV-08`
**Source:** `docs/impl-guides/merged-review-v5-impl-guide-20260901-1818-verify-report-20260903-2044.md#IV-19`
**Severity/Priority:** ⚠️ med.
**Workstream:** L — Published numbers and their readers
**Wave:** 5
**Reasoning tier:** standard
**Test baseline:** `Ran 2392 tests in 256.6s across 51 modules (2 failed)`, exit 1 — `python3 tools/concurrent_test_run.py` with Node 22 on `PATH`, measured at `16aa807d5b5ece70ec951d9e2f4432cb3509c095` and recorded in `docs/impl-guides/merged-review-v5-impl-guide-20260901-1818-verify-report-20260903-2044.md#IV-05`. `git diff --name-only 16aa807..de1c060` returns only `docs/` paths, so the figure still holds at this guide's base `de1c0601ebcba537155eb835f3136d59dcdb78b6`. The two red modules are `tests.test_dependency_contract` (host pin drift, planned as IMPL-13) and `tests.test_project_context_contract` (the `learn-project` breach, planned as IMPL-28).

#### Context
One constant, two unread copies of its story. `IV-08` — `TARGET_BYTES` was raised 33,000 → 37,000 in
the enforcing tool and all three published copies still read `33,000 bytes`, so a reader following the
repository's own instruction files concludes the tree is red while the gate exits 0 with four skills
at or above the published figure. No test in `tests/` reads either published copy. `IV-19` — the
derivation recorded beside `TARGET_BYTES`, which the round's own `landed` row names as the derivation
of record, cites two figures the tree contradicts: `start-impl 34525 B` against a cited 33,596 B, and
delivery headroom 90,962 against a cited 9,224 B. The conclusion still holds; a third party cannot
reproduce either input.

#### Reading at guide time
`Read how` for `#IV-08` (verbatim): `python3 -c "import re,pathlib;print([ (p, re.findall(r'target is [0-9,]+ bytes'+chr(124)+r'target: [0-9,]+ bytes', pathlib.Path(p).read_text())) for p in ('CLAUDE.md','AGENTS.md','README.md')]);print([l.strip() for l in pathlib.Path('tools/skill_payload_budget.py').read_text().splitlines() if l.startswith('TARGET_BYTES')])"`
`Value at emission:` `[('CLAUDE.md', ['target: 33,000 bytes']), ('AGENTS.md', ['target: 33,000 bytes']), ('README.md', ['target is 33,000 bytes'])]` against `['TARGET_BYTES = 37_000']`

`Read how` for `#IV-19` (verbatim): `python3 tools/skill_payload_budget.py > /tmp/pb.txt; grep '^start-impl' /tmp/pb.txt` and `python3 -c "import sys;sys.path.insert(0,'.');from tests.test_skill_behaviour import invocation_bytes,load_fixture;f=load_fixture('families.json')['families'];b=load_fixture('context-budget.json')['families'];print(b['delivery']['ceiling_bytes']-max(invocation_bytes(s) for s in f['delivery']['skills']))"`
`Value at emission:` `start-impl 34525 B` against a cited 33,596 B, and delivery headroom `90962` against a cited 9,224 B

#### What to do
1. `IV-08`: derive the published figure in all three documents from `TARGET_BYTES`, or add one
   assertion in `tests/test_version_consistency.py` that the three documents and the constant agree.
   A number published in three hand-maintained copies with no reader is a guaranteed divergence.
2. `IV-19`: re-record the two cited inputs against the delivered tree, or derive them in the comment
   from the tool's own live reading rather than from figures typed at decision time. Re-measure both
   at **this card's** commit — waves 1 to 4 change several skills' bytes and the delivery family's
   headroom — and state which commit each number belongs to.

#### Scope
- Files: `CLAUDE.md`, `AGENTS.md`, `README.md`, `tools/skill_payload_budget.py`, `tests/test_version_consistency.py`
- New files: none
- Dependencies: none

#### Definition of Done
- [ ] The `#IV-08` reader returns the same figure from all three documents as `TARGET_BYTES` holds.
- [ ] Changing `TARGET_BYTES` without changing the three documents reddens
      `tests.test_version_consistency`.
- [ ] The derivation comment's two cited inputs reproduce under the `#IV-19` reader at this card's
      commit, and each carries that commit.
- [ ] `python3 tools/skill_payload_budget.py` exits 0 and no recorded exemption is stale.
- [ ] Existing tests pass; lint and `mypy` pass.

#### Edge cases
- A document stating the figure in prose that differs from the constant reddens the new assertion,
  whichever of the two is wrong.
- The hard cap of 50,000 bytes is untouched by this card and no waiver is added.
- Re-recording the derivation must not change `TARGET_BYTES` itself; the value stands, only its
  cited inputs are refreshed.

#### Test scenarios
- **Unit:** with `AGENTS.md` left at the old figure, `tests.test_version_consistency` fails naming
  that file and both numbers.
- **Integration:** `python3 tools/skill_payload_budget.py` and the three documents report the same
  target on the delivered tree.

#### Dependencies
- Blocked by: IMPL-4
- Blocks: nothing

### IMPL-31: Refresh the context-ceiling paragraph against the fixture, and bind it

**Source:** `docs/impl-guides/merged-review-v5-impl-guide-20260901-1818-verify-report-20260903-2044.md#IV-09`
**Severity/Priority:** ⚠️ med.
**Workstream:** L — Published numbers and their readers
**Wave:** 5
**Reasoning tier:** standard
**Test baseline:** `Ran 2392 tests in 256.6s across 51 modules (2 failed)`, exit 1 — `python3 tools/concurrent_test_run.py` with Node 22 on `PATH`, measured at `16aa807d5b5ece70ec951d9e2f4432cb3509c095` and recorded in `docs/impl-guides/merged-review-v5-impl-guide-20260901-1818-verify-report-20260903-2044.md#IV-05`. `git diff --name-only 16aa807..de1c060` returns only `docs/` paths, so the figure still holds at this guide's base `de1c0601ebcba537155eb835f3136d59dcdb78b6`. The two red modules are `tests.test_dependency_contract` (host pin drift, planned as IMPL-13) and `tests.test_project_context_contract` (the `learn-project` breach, planned as IMPL-28).

#### Context
`CLAUDE.md`'s `## Current state` asserts that mandatory per-invocation context **fell** to `review`
110,112 B and `delivery` 122,168 B and that both ceilings were **lowered** to 124,000 and 137,000.
The fixture carries `review` ceiling 214,000 with measured max 142,103 and `delivery` 255,000 with
164,038, so both live maxima exceed the ceilings `CLAUDE.md` publishes: a reader of the mandatory-read
instruction file concludes two families are in breach while the gate reports roughly a third of each
ceiling free. At the round's base the paragraph matched the fixture exactly, and `CLAUDE.md` was
edited in five other places in the same round, so this is an omission.

#### Reading at guide time
`Read how` (verbatim from the source report): `python3 -c "import sys;sys.path.insert(0,'.');from tests.test_skill_behaviour import invocation_bytes,load_fixture;f=load_fixture('families.json')['families'];b=load_fixture('context-budget.json')['families'];print({n:(b[n]['ceiling_bytes'],max(invocation_bytes(s) for s in p['skills'])) for n,p in f.items()})"` and `grep -n 'ceilings \*\*lowered\*\*' CLAUDE.md`.
`Value at emission:` live `{'review': (214000, 142103), 'delivery': (255000, 164038), 'experience': (154000, 133706), 'design': (57000, 51416), 'memory': (123000, 89347)}` against `CLAUDE.md:342`'s `both ceilings **lowered** (154,000 -> 124,000 and 165,000 -> 137,000)`

#### What to do
1. Refresh the paragraph against the fixture as it stands **after** waves 1 to 4, and record which
   commit moved the ceilings. Re-run the reader at this card's own commit; the figures above belong to
   `16aa807` and several cards since have changed skill bytes.
2. Bind it: the same assertion `IMPL-30` adds for the payload target closes this one, because both are
   hand-copied numbers with no reader.

#### Scope
- Files: `CLAUDE.md`, `tests/test_version_consistency.py`
- New files: none
- Dependencies: none

#### Definition of Done
- [ ] Every ceiling and measured maximum the paragraph publishes equals the fixture's own value, read
      live rather than typed.
- [ ] Changing a fixture ceiling without changing `CLAUDE.md` reddens `tests.test_version_consistency`.
- [ ] The paragraph names the commit that moved the ceilings, and that SHA resolves under
      `git cat-file -e`.
- [ ] Existing tests pass; lint and `mypy` pass.

#### Edge cases
- A paragraph that publishes a ceiling below its family's live maximum is a defect the new assertion
  catches, in either direction.
- The paragraph may summarise; every **number** in it is still bound.
- `IMPL-24` may have restated `headroom_rule`, so the paragraph's derivation sentence is refreshed too,
  not only its figures.

#### Test scenarios
- **Unit:** with `review`'s fixture ceiling changed and `CLAUDE.md` untouched, the assertion fails
  naming `review` and both values.
- **Integration:** the reader above and the paragraph agree on all five families at the delivered tree.

#### Dependencies
- Blocked by: IMPL-24, IMPL-27, IMPL-28
- Blocks: nothing

### IMPL-32: Make the PYTHONPATH precondition conditional in all three published copies

**Source:** `docs/impl-guides/merged-review-v5-impl-guide-20260901-1818-verify-report-20260903-2044.md#IV-15`
**Severity/Priority:** ⚠️ med.
**Workstream:** L — Published numbers and their readers
**Wave:** 5
**Reasoning tier:** standard
**Test baseline:** `Ran 2392 tests in 256.6s across 51 modules (2 failed)`, exit 1 — `python3 tools/concurrent_test_run.py` with Node 22 on `PATH`, measured at `16aa807d5b5ece70ec951d9e2f4432cb3509c095` and recorded in `docs/impl-guides/merged-review-v5-impl-guide-20260901-1818-verify-report-20260903-2044.md#IV-05`. `git diff --name-only 16aa807..de1c060` returns only `docs/` paths, so the figure still holds at this guide's base `de1c0601ebcba537155eb835f3136d59dcdb78b6`. The two red modules are `tests.test_dependency_contract` (host pin drift, planned as IMPL-13) and `tests.test_project_context_contract` (the `learn-project` breach, planned as IMPL-28).

#### Context
`IMPL-37` added "An inherited VIRTUAL_ENV or PYTHONPATH from another project silently swaps that
interpreter: clear both before running" to all three published copies of the quality-gate block. On
this host, following it makes the block's own lossless guard unrunnable: with the ambient `PYTHONPATH`
intact the check exits 0; with it cleared it refuses with `markdown-it-py is required and could not be
imported`, because the project `.venv` is empty and the ambient path supplies `markdown_it`,
`coverage`, `ruff` and `mypy`. The diagnosis is sound; the prescription is unconditional, and the
first operator to follow it gets a failure that reads like a code defect.

#### Reading at guide time
`Read how` (verbatim from the source report): From the repository root run `PYTHONPATH= python3 references/finding_guard.py check --root . --base HEAD; echo cleared_exit=$?` and then `python3 references/finding_guard.py check --root . --base HEAD; echo ambient_exit=$?`.
`Value at emission:` `cleared_exit` refuses with `markdown-it-py is required and could not be imported`; `ambient_exit=0` with `ok (899 findings, 889 cards, 188 open)`

#### What to do
Make the instruction conditional in all three copies: clear the inherited variables, then verify that
`python3 -c "import markdown_it, coverage"` still resolves, and restore the path if it does not. Same
warning, no trap. The three fences must stay byte-identical —
`test_every_documented_gate_block_copy_is_identical` already asserts that and is the guard to keep green.

#### Scope
- Files: `CLAUDE.md`, `AGENTS.md`, `README.md`
- New files: none
- Dependencies: none

#### Definition of Done
- [ ] All three copies carry the conditional form and remain byte-identical to each other.
- [ ] `test_every_documented_gate_block_copy_is_identical` passes.
- [ ] Following the published text literally on this host leaves
      `python3 references/finding_guard.py check --root . --base HEAD` runnable — verified by running
      the recorded restore step.
- [ ] Existing tests pass; lint and `mypy` pass.

#### Edge cases
- On a host where clearing the variables is safe, the added verify step passes and nothing is restored.
- Editing one copy alone reddens the identical-fences assertion.
- The warning about a swapped interpreter survives; only its unconditional imperative changes.

#### Test scenarios
- **Unit:** the three fences hash equal after the edit; changing one alone fails the assertion.
- **Integration:** running the published sequence verbatim on this host reaches an exit-0 lossless
  check rather than the `markdown-it-py` refusal.

#### Dependencies
- Blocked by: none
- Blocks: nothing

---

## Execution plan

Resolve runtime and workspace mode per `references/runtime-execution.md`. Composition is by
**file-disjointness and logic** — declared file ownership, the dependency graph, and the three
relations named at the top of this guide — and never by reasoning tier. All waves remain inside this
guide's initial `/start-impl` attempt and do not consume `delivery_round`; that attempt's fresh verify
completes one round, and a dirty exact repair starts the next. Each agent owns its listed files, and
no agent line carries a tier range.

The lane cells are fail-closed. This repository publishes its gate block in `CLAUDE.md` and declares
no `fast` or `wave` lane — `references/gate-depth.md` records that the seeded-defect recall comparison
was run once and no gate point earned a depth below `full` — so every row records the full lane and
the reason. A recorded command stays inert until `start-impl` receives the per-invocation opt-in for
project-supplied execution.

### Guide execution wave 1 — `high` (parallel)
- **Agent 1 — Workstream B: Wave axis** — IMPL-1, IMPL-2, IMPL-3 — files: `impl-guide/SKILL.md`, `outcome-review/SKILL.md`, `tests/test_runtime_execution_contract.py`, `tests/test_outcome_review_achieved_contract.py` — complexity: L — reasoning: high
- **Agent 2 — Workstream C: Worker and report discipline** — IMPL-4, IMPL-5, IMPL-6 — files: `references/worker-execution-protocol.md`, `start-impl/SKILL.md`, `tools/worker_terminal_record.py`, `tests/test_worker_terminal_record.py`, `tests/test_lightweight_contract.py`, `tests/test_report_content_contract.py` — complexity: M — reasoning: high
- **Agent 3 — Workstream D: Lossless guard and phase contract** — IMPL-7, IMPL-8, IMPL-9, IMPL-10 — files: `references/finding_guard.py`, `tests/test_finding_guard.py`, `references/review-cycle-phase-contract.py`, `tests/test_review_cycle_phase_contract.py`, `review-cycle/SKILL.md`, `references/prototype-delivery-phase-machine.md` — complexity: L — reasoning: high
- **Agent 4 — Workstream E: Probe machinery** — IMPL-11 — files: `references/scratch_workspace.py`, `tests/test_scratch_workspace_contract.py`, `tools/probe_runner.py`, `tests/test_probe_runner.py` — complexity: M — reasoning: high (resolved from standard; IMPL-11 pays the uplift)
- **Agent 5 — Workstream F: Node runtime and recorded readers** — IMPL-12 — files: `tests/node_runtime.py`, `tests/test_node_runtime_contract.py`, `session-learnings/SKILL.md`, `tests/test_session_learnings_invocation_contract.py` — complexity: M — reasoning: high (resolved from standard; IMPL-12 pays the uplift)
- **Agent 6 — Workstream G: Host pins** — IMPL-13 — files: `pyproject.toml`, `tests/test_dependency_contract.py` — complexity: S — reasoning: high (resolved from standard; IMPL-13 pays the uplift)
- **Agent 7 — Workstream H: Lifecycle expected-effect contract** — IMPL-14 — files: `references/review-lifecycle.md`, `tests/test_falsifiable_card_contract.py` — complexity: M — reasoning: high (resolved from standard; IMPL-14 pays the uplift)

**Agent 1 also executes `docs/impl-guides/merged-review-v5-impl-guide-20260901-1905.md#IMPL-86` from
that guide, in this wave, in this same agent.** `IMPL-86` is the tier half and `IMPL-1` is the logic
half of one repair to `impl-guide/SKILL.md` Step 4; neither re-plans the other and `IMPL-86` is not
re-minted here. Relation forced by: *both write the same section of the same file* — an ordered wave
would leave each half unaware of the other's text.

**Relations inside wave 1.** Agents 1 to 7 own disjoint paths, and no card in this wave reads a file
another wave-1 card writes, so no ordering is owed among them. `IMPL-7` is blocked by `IMPL-8` inside
Agent 3 because the coverage figure is measured over the retention fixture `IMPL-8` creates —
relation *records a measurement over another card's bytes*, satisfied by same-agent ordering rather
than a wave split.

### Guide execution wave 2 — `high` (parallel; after wave 1)
- **Agent 8 — Workstream A: Staged gate and dispatcher scope** — IMPL-15, IMPL-16, IMPL-17 — requires: Workstream B, Workstream C — files: `tools/lifecycle_gate_dispatch.py`, `tests/test_report_content_contract.py`, `tests/test_lifecycle_gate_dispatch.py` — complexity: L — reasoning: high
- **Agent 9 — Workstream I: Delegated execution** — IMPL-18, IMPL-19, IMPL-20 — requires: Workstream B — files: `references/runtime-execution.md`, `.claude/settings.json`, `references/baseline-allowlist.md`, `tests/test_runtime_execution_contract.py` — complexity: M — reasoning: high

**Relations forcing wave 2 after wave 1.** Agent 8 ← Agent 1: `IMPL-17`'s derived recipe sweep
**reads `outcome-review/SKILL.md`**, which `IMPL-3` writes — relation *a card's test reads a file it
does not own*, so the reader runs after the writer. Agent 8 ← Agent 2: `IMPL-15` reclassifies every
test in `tests/test_report_content_contract.py`, including the precondition tests `IMPL-5` adds —
plain file ownership. Agent 9 ← Agent 1: both own `tests/test_runtime_execution_contract.py` — plain
file ownership.

### Guide execution wave 3 — `standard` (after wave 2)
- **Agent 10 — Workstream J: Document-wide presence assertions** — IMPL-21 — requires: Workstream B, Workstream H, Workstream I — files: `tests/test_runtime_execution_contract.py`, `tests/test_brain_memory_contract.py`, `references/memory-schema.md`, `tests/test_naming_ceiling_contract.py` — complexity: M — reasoning: standard

**Relations forcing wave 3.** `IMPL-21`'s three assertions **read** `references/runtime-execution.md`
(Agent 9, wave 2), `impl-guide/SKILL.md` (Agent 1, wave 1) and `references/review-lifecycle.md`
(Agent 7, wave 1) — relation *a card's test reads a file it does not own*, three times. Anchoring an
assertion on a sentence those cards are still rewriting would pin the wrong sentence.

### Guide execution wave 4 — `high` (after wave 3)
- **Agent 11 — Workstream K: Ledger of record and the context-budget fixture** — IMPL-22, IMPL-23, IMPL-24, IMPL-25, IMPL-26, IMPL-27, IMPL-28, IMPL-29 — requires: Workstream A, Workstream B, Workstream C, Workstream D, Workstream E, Workstream F, Workstream G, Workstream H, Workstream I, Workstream J — files: `docs/audits/operator-decisions-YYYYMMDD-HHMM.md`, `docs/audits/operator-findings-YYYYMMDD-HHMM.md`, `tests/fixtures/skill-behaviour/context-budget.json`, `tests/test_skill_behaviour.py`, `tests/test_project_context_contract.py`, `references/memory-schema.md`, `references/quality-feedback-loop.md`, `references/baseline-allowlist.md`, `references/review-lifecycle.md`, `tests/test_falsifiable_card_contract.py` — complexity: L — reasoning: high

**Relations forcing wave 4, and forcing one agent.** *Extends an artifact a sibling creates this
round:* `IMPL-22` creates the round's single decisions report and `IMPL-23`, `IMPL-24`, `IMPL-27` and
`IMPL-29` each add a row to it. A later wave would be wrong, because a later wave means committed and
a committed lifecycle artifact is immutable — this is the `IMPL-53`/`IMPL-54` collision of the `-1818`
round, and the disposition is **one agent**. *Records a measurement over another card's bytes:*
`IMPL-25`, `IMPL-27` and `IMPL-28` record byte figures over files that waves 1 to 3 rewrite
(`start-impl/SKILL.md`, `impl-guide/SKILL.md`, `references/runtime-execution.md`,
`references/review-lifecycle.md`, `references/memory-schema.md`,
`references/baseline-allowlist.md`), so they run after **every** byte-changing sibling. `IMPL-28` and
`IMPL-21` both touch `references/memory-schema.md`, which is the same relation seen from the other
side.

### Guide execution wave 5 — `standard` (after wave 4)
- **Agent 12 — Workstream L: Published numbers and their readers** — IMPL-30, IMPL-31, IMPL-32 — requires: Workstream K — files: `CLAUDE.md`, `AGENTS.md`, `README.md`, `tools/skill_payload_budget.py`, `tests/test_version_consistency.py` — complexity: M — reasoning: standard

**Relations forcing wave 5.** Every card here **records a measurement over another card's bytes**:
`IMPL-30` republishes `TARGET_BYTES`'s derivation from `start-impl`'s live payload size and the
delivery family's live headroom, and `IMPL-31` republishes all five ceilings and measured maxima. Both
are only true after `IMPL-24`, `IMPL-27` and `IMPL-28` have settled the fixture, and after every skill
this chapter edits has its final bytes. This is precisely the collision integrator commit `bd6263d`
had to repair in the `-1818` round.

### Guide execution wave 6 (sequential; after wave 5) — Integration
- Verify all changes together on the integrated tree: the whole published gate block, the four
  coverage floors, the lossless check, and the staged-role dispatcher on each new artifact by exact
  path. Resolve conflicts. The orchestrator's run here is the verdict of record; no agent's green run
  on its own worktree replaces it.

**Cost accounting for the kept bundles.** Wave 1 knowingly keeps a mixed bundle and resolves to
`high`: `IMPL-11`, `IMPL-12`, `IMPL-13` and `IMPL-14` pay the uplift. Splitting them into their own
wave would have cost **one extra guide-execution-wave boundary** — one more serialization point and
one more orchestrator gate pass — for four small, well-specified cards, and the split may not be
justified by file ownership because those cards can move to ordered waves instead. Waves 3 and 5 are
single-tier and owe no such line. Six waves for 32 cards is the whole plan's serialization cost; the
`-1818` guide's tier-as-axis composition paid 34 waves for 75 and 14 h 20 min of wall clock.

| Guide execution wave | Agents | Cards | Complexity | Reasoning | Start profile | Dependencies | Target repository | Fast lane | Wave lane | Full lane |
|-------|--------|-------|------------|-----------|---------------|---------------|--------------------|-----------|-----------|-----------|
| 1 | 7 | 14 | L | high | default | none | `/Users/botmateusz/workspaces/claude/claude-skills` | `full — repository declares no fast lane` | `full — repository declares no wave lane` | `python3 tools/concurrent_test_run.py` |
| 2 | 2 | 6 | L | high | default | wave 1 | `/Users/botmateusz/workspaces/claude/claude-skills` | `full — repository declares no fast lane` | `full — repository declares no wave lane` | `python3 tools/concurrent_test_run.py` |
| 3 | 1 | 1 | M | standard | default | wave 2 | `/Users/botmateusz/workspaces/claude/claude-skills` | `full — repository declares no fast lane` | `full — repository declares no wave lane` | `python3 tools/concurrent_test_run.py` |
| 4 | 1 | 8 | L | high | default | wave 3 | `/Users/botmateusz/workspaces/claude/claude-skills` | `full — repository declares no fast lane` | `full — repository declares no wave lane` | `python3 tools/concurrent_test_run.py` |
| 5 | 1 | 3 | M | standard | default | wave 4 | `/Users/botmateusz/workspaces/claude/claude-skills` | `full — repository declares no fast lane` | `full — repository declares no wave lane` | `python3 tools/concurrent_test_run.py` |
| 6 | 1 sequential | integration | S | high | default | wave 5 | `/Users/botmateusz/workspaces/claude/claude-skills` | `full — repository declares no fast lane` | `full — repository declares no wave lane` | `python3 tools/concurrent_test_run.py` |

## Handoff
- Source: `docs/audits/merged-review-v6.md`
- Scope: `docs/impl-guides/merged-review-v5-impl-guide-20260901-1818-verify-report-20260903-2044.md#{IV-01,IV-02,IV-03,IV-04,IV-05,IV-06,IV-07,IV-08,IV-09,IV-10,IV-11,IV-12,IV-13,IV-14,IV-15,IV-16,IV-17,IV-18,IV-19,IV-20,IV-21,IV-22,IV-23,IV-24,IV-25,IV-26,IV-27,IV-28,IV-29,IV-30,IV-31,IV-32,IV-33,IV-34,IV-35,IV-36,IV-37,IV-38}`, `docs/audits/operator-findings-20260903-1405-staged-gate-runs-whole-modules.md#OP-01`, `docs/audits/operator-findings-20260903-1444-agents-reverify-in-a-loop.md#OP-01`, `docs/audits/operator-findings-20260903-2109-wave-axis-logic.md#{OP-01,OP-02,OP-03}`, `docs/audits/operator-findings-20260903-2154-delegated-values-are-trusted.md#OP-01`
- State: `planned`
- Evidence: `de1c0601ebcba537155eb835f3136d59dcdb78b6` — the base commit this guide is written against, read from `git rev-parse HEAD`. Every SHA in this guide resolves under `git cat-file -e`. `#IV-39`, `#IV-40`, `#IV-41`, `#IV-42`, `#IV-43` and `#IV-44` are `💡 low` and excluded by the `medium` filter; they stay open in their source report and are named in `## What this guide carries`. `docs/impl-guides/merged-review-v5-impl-guide-20260901-1905.md#IMPL-86` is executed by Agent 1 from its own guide and is deliberately not a card here. The 17 cards `docs/impl-guides/merged-review-v5-impl-guide-20260901-1818-verify-report-20260903-2044.md` measured `partial` — `IMPL-9`, `IMPL-12`, `IMPL-19`, `IMPL-22`, `IMPL-23`, `IMPL-26`, `IMPL-29`, `IMPL-30`, `IMPL-41`, `IMPL-42`, `IMPL-45`, `IMPL-50`, `IMPL-61`, `IMPL-72`, `IMPL-74`, `IMPL-75`, `IMPL-81` — stay on their own guide and reach `/start-impl` through its three-argument form; no card here plans them.
- Next: `/start-impl docs/impl-guides/merged-review-v6-impl-guide-20260903-2234.md`
