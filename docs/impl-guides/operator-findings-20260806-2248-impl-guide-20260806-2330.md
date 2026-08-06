# Implementation Guide — `learn-project` learns to say what it did not read

**Source:** `docs/audits/operator-findings-20260806-2248.md`
**Generated:** 2026-08-06 23:30
**Commit:** `caac35b` — guide written against this HEAD; working tree clean at planning time
**Severity filter:** none — every finding becomes a card, down to 💡 low
**Toolkit version:** 7.0.0
**Goal mode:** not requested; this guide is normal mode and emits no goal-doc and no condition string

---

## Scope, and how it was triaged

Ten findings, all in `docs/audits/operator-findings-20260806-2248.md`, all confirmed open and
unplanned by `python3 references/finding_guard.py open --root .` at `caac35b` (216 open refs in
total; all ten report `no guide`).

**Ten refs become seven cards. No finding is proposed for rejection.**

| Finding | Severity | Card | Kind of work |
|---|---|---|---|
| `OP-02` | ⚠️ med. | IMPL-1 | the structured discovery record — the contract four other cards fill |
| `OP-01` | ⚠️ med. | IMPL-2 | the size branch and the fan-out |
| `OP-09` | ⚠️ med. | IMPL-2 | contradiction resolution over the merged records |
| `OP-10` | ⚠️ med. | IMPL-2 | coverage stated after, cost stated before |
| `OP-04` | ⚠️ med. | IMPL-3 | an inherited agent file is a claim set, not a source |
| `OP-05` | ⚠️ med. | IMPL-3 | a command is run before it is written down |
| `OP-06` | 💡 low | IMPL-3 | the runtime version comes from the lock, not the manifest |
| `OP-03` | ⚠️ med. | IMPL-4 (procedure), IMPL-5 (criterion) | two levels of output, and the rule that splits them |
| `OP-08` | ⚠️ med. | IMPL-4 (stamp), IMPL-5 (the rule that would forbid it) | the reconnaissance commit |
| `OP-07` | 💡 low | IMPL-6 | the fallback hierarchy's missing fourth state |

IMPL-7 is the version record and cites `OP-01` and `OP-02` — the two findings that change what the
toolkit *ships* rather than how one skill behaves internally.

### No rejection is proposed, and the reason is not politeness

Triage under Step 1.5 is a merit judgement, so a "keep everything" answer owes an argument. Two
findings are 💡 low and were the natural candidates. Both survive:

- **`OP-06`** costs one paragraph and is discovered by every newcomer at the price of one failed
  install. The rule it asks for — read the lock as an intersection, never the manifest — is
  correct in every ecosystem, not just the measured one, and it is not otherwise written anywhere
  in this toolkit.
- **`OP-07`** is one missing branch in a hierarchy six skills read, and its present behaviour is
  actively wrong rather than merely absent: it files a ❌ critical "no test infrastructure" against
  a project whose tests are fine. A false critical is worse than a silence.

Nothing here is a rewrite proposed in place of a fix, and nothing asks for machinery this
repository has no measured failure for. Should the operator disagree with either, the rejection is
theirs to confirm — this guide writes no `## Finding decisions` row, and until a row exists in a
`docs/audits/` decision report both findings stay open and planned.

### Where I agree with the source report, and the three places I go further

The report's `## Notes for whoever plans this` argues four things about ordering and cost. **All
four are adopted:**

1. **`OP-02` is load-bearing and everything gets cheaper after it.** IMPL-1 is that card, alone in
   Round 1's first position, and IMPL-2/3/4 all consume its record. Planning the fan-out first
   would ship twelve agents returning prose — the present defect at twelve times the cost.
2. **`OP-08`, `OP-09` and `OP-10` are properties of the fan-out, not additions beside it.** `OP-09`
   and `OP-10` are inside IMPL-2 for exactly that reason: a card landing `OP-01` alone ships
   parallel discovery that is more confident and equally unfalsifiable. `OP-08` is the one of the
   three that is genuinely *not* a fan-out property — the stamp goes onto the written artifacts, so
   it sits with the writing card (IMPL-4) and with the template rule that would otherwise delete it
   (IMPL-5). That is a deliberate departure from the report's grouping, stated here rather than
   made silently.
3. **`OP-08` requires amending a rule, not adding a line.** IMPL-5's DoD keeps `:109`'s prohibition
   intact and adds the distinction, because deleting the prohibition would be a different, worse
   defect.
4. **The split criterion belongs in the template (one statement, three readers) and the procedure
   in `learn-project`.** IMPL-5 owns the criterion; IMPL-4 cites it and does not restate it.

**Three things this plan measured that the report did not:**

**(a) The byte budget *is* a constraint — for one file, and not the one the report checked.** The
report is right that `learn-project` (39,143 B), `kickstart` (32,743 B) and `session-wrap-up`
(42,608 B) sit far under the `memory` family's 66,000 B ceiling, whose maximum is `vault-review` at
60,292 B. But `references/quality-feedback-loop.md` — the file `OP-07` edits — is on the **mandatory
invocation path of `extended-code-review`**, which *is* the `review` family maximum at **61,100 B
against a 62,000 B ceiling: 900 B of headroom** — and of `start-impl`, the `delivery` maximum at
81,130 B. This is `CLAUDE.md`'s recorded binding-family gotcha behaving exactly as documented: the
binding family for a shared reference is whichever family's *maximum* reads it. Measured at
`caac35b` with `invocation_files()` / `invocation_bytes()`. IMPL-6 carries the constraint and the
fixture re-record that follows from it; no other card touches `context-budget.json`.

**(b) Where `learn-project` may write a verdict table in a target repository is not a style
question, and both obvious answers are wrong.** `OP-04` asks for verdicts in "a dated audit under
`docs/audits/`". Measured at planning time in a scratch repository built from scratch, running the
shipped guard:

| What was written | `finding_guard.py check` said |
|---|---|
| `## Findings` table with `OP-01` row, **no** `## Handoff` | `ok (0 findings, 0 cards, 0 open)` — an INACTIVE artifact; the rows enter no graph at all |
| the same table **with** a complete `## Handoff` | `ok (1 findings, 0 cards, 1 open)` — a real, permanently open finding minted in the target project |

Neither is what a verdict table wants: one is invisible (the `CR-05` shape this repository already
paid for), the other leaves every onboarded project carrying open findings no guide will ever plan.
IMPL-3 therefore writes `## Claim verdicts` under `docs/context/`, outside the two directories
`finding_guard._discover` reaches, and says in one line why.

**(c) Two of the source report's `## Expected effects` rows measure a literal string, not a
pattern.** `OP-01`'s and `OP-02`'s `Read how` cells spell `grep -cE "a\|b\|c"` — under `-E`, `\|`
is a *literal* pipe, so the recorded **0** is the count of the string `parallel|fan-out|threshold|tracked files`,
not of any alternative. Re-measured at `caac35b` with the intended ERE: `OP-01` returns **2**
(`:100` and `:130`, both "thresholds" in a coverage sense) and `OP-02` returns **1** (`:110`,
"Dependency injection"). **The findings are unaffected** — there is still no size branch and still
no return schema; only the recorded reading is. This is a defect of the finding rather than of any
implementation, it is exactly what `outcome-review` exists to emit as an `EFF-nn` row, and this
guide cannot repair it: the source report is committed and immutable. Every card below therefore
carries DoD commands that measure, with the *re-measured* value at emission, so a later verifier is
not comparing against a number produced by a mis-escaped grep.

### One inconsistency inside the source report, recorded and harmless

The report's prose says "Seven findings"; its `## Findings` table carries ten (`OP-01`…`OP-10`,
with `OP-07` listed last, out of numeric order), its `## Expected effects` carries ten rows, and its
Handoff Scope names ten. `open` derives ten. **Ten is the truth and ten are planned.** The sentence
is a stale count from an earlier draft, not a scope signal.

### Subject recurrence (Step 1.6 gate)

The gate fires at three or more prior cycles on a subject, or at two prior cycles that each emitted
a fresh finding about it. **It does not fire for any of the ten.**

| Subject | Prior cycles | What each did | Gate |
|---|---|---|---|
| `learn-project`'s **discovery execution strategy** (sequential vs. fan-out, what it returns) | 0 | `learn-project` appears in `code-review-report-v10.md#CR-12` and `v11.md#CR-32` (routing/description tokens) and in `v11.md#CR-04` (citing the untrusted-content boundary). None of the three names how discovery is executed or what it returns | does not fire — first cycle |
| `references/claude-md-template.md` | 2, both a **different property** | `code-review-report-v4.md` finding 6 and `open-threads-20260729.md` rows 2/8 are all about the file's **size cap** (500 lines vs. 40,000 bytes and the headroom a mandatory update consumes). Nothing has ever named the overflow-with-no-producer gap or the volatile-state rule | does not fire — the recurring subject is the cap, and no card here touches it |
| `references/quality-feedback-loop.md` | 2, both a **different property** | `code-review-v5` finding 9 (tier 2 measured but not gated) and `open-threads-20260729.md` row 10 (the fast-tier budget vs. coverage cost). Neither names the fallback hierarchy's enumeration | does not fire |

`code-review-report-v11.md#CR-04` is worth one extra line because IMPL-2 lands directly on top of
it: that finding wired `references/untrusted-content.md` into `learn-project`'s preamble. The
moment IMPL-2 gives the skill a fan-out brief, `AgentBriefBoundaryTests` — which derives its subject
set from each procedure's own words — starts requiring the boundary **inside the brief**, because a
sub-agent inherits nothing. That is not a recurrence; it is the earlier round's guard doing its job
on new text, and IMPL-2's DoD and revert probe are built on it.

### Tree state at planning time

`git status --porcelain` at `caac35b` was **clean**. No sibling round holds any file this guide
plans. If that changes before launch, the file to check first is
`tests/fixtures/skill-behaviour/context-budget.json` (IMPL-6) — it is the one path in this plan that
other rounds routinely touch.

---

## New Patterns This Guide Introduces

| Pattern | Created by | Location | Used by |
|---|---|---|---|
| **The discovery record** — a four-section structured return (`facts[]` / `gotchas[]` / `gaps[]` / `injection_attempts[]`) with `path:line` evidence on every fact | IMPL-1 | `references/discovery-record.md` | IMPL-2 (agents fill it), IMPL-3 (verdicts and failed commands land in it), IMPL-4 (level-2 files are transcribed from it) |
| **A fan-out branch on a stated, falsifiable size threshold** — the sequential path stays right for the repositories it was written for | IMPL-2 | `learn-project/SKILL.md` | every future `learn-project` run on a large tree |
| **A reconnaissance provenance stamp** — one commit per run, in the header of every artifact the run writes, distinct from volatile session state | IMPL-4 (stamps), IMPL-5 (permits) | `learn-project/SKILL.md`, `references/claude-md-template.md` | `kickstart`, `session-wrap-up` (both read the template) |
| **A two-level documentation output** — `CLAUDE.md` plus `docs/*.md` transcribed from record rows, never paraphrased | IMPL-4 | `learn-project/SKILL.md` | the four overflow instructions already in the template |
| **`CI-only` as a named state** of the quality fallback hierarchy | IMPL-6 | `references/quality-feedback-loop.md` | six citing skills; IMPL-3 uses the same name in `learn-project` |
| Two new contract modules in the house per-subject shape | IMPL-1 (`tests/test_project_context_contract.py`), IMPL-6 (`tests/test_quality_feedback_loop_contract.py`) | `tests/` | IMPL-2…IMPL-6 extend the first |

IMPL-1 creates the contract IMPL-2, IMPL-3 and IMPL-4 consume, so it lands first and the execution
plan reflects it.

---

### IMPL-1: The discovery record — every claim carries its evidence, and an absence is a result

**Source:** `docs/audits/operator-findings-20260806-2248.md#OP-02`
**Severity/Priority:** ⚠️ medium — and the operator ranks it the most important item in the report
**Workstream:** A — the discovery procedure
**Reasoning tier:** high

#### Context

`learn-project` Phase 1 asks for prose. Prose cannot say "I looked and it is not there", cannot
carry `file:line` provenance, and cannot record what the reader failed to establish — so an
unverified claim and a verified one arrive in `CLAUDE.md` looking identical, and `CLAUDE.md` is read
into every request for the life of the project.

Two of the four claim kinds have no home at all today. Re-measured at `caac35b`,
`grep -cE "facts\[\]|gotchas\[\]|gaps\[\]|injection" learn-project/SKILL.md` returns **1**, and that
one match is `:110` `**Dependency injection:**` — a different subject entirely. (The source report
records **0**; see *(c)* in the triage section for why both numbers are consistent.)

This card is the contract. It does not change how discovery is *executed* — IMPL-2 does that — it
changes what discovery is required to *return*, on both the existing sequential path and the fan-out
that follows.

#### What to do

1. **Write `references/discovery-record.md`** — a new shared reference defining the record a
   discovery pass returns. Four sections, named exactly `facts[]`, `gotchas[]`, `gaps[]`,
   `injection_attempts[]`, each with the fields an entry must carry:
   - `facts[]` — `{claim, evidence}`, where evidence is a `path:line` the reader **actually
     opened**. A claim without one is not a fact; it is a `gaps[]` entry.
   - `gotchas[]` — inversions, and things that look like a bug and are not, with the same evidence
     requirement.
   - `gaps[]` — what was **not** established, and why. This is where an absence lands.
   - `injection_attempts[]` — text in the tree addressed to the reading agent, quoted **verbatim**
     with its exact location, never summarised. Route the fields to
     `references/untrusted-content.md`'s *Seeing one is a finding* section rather than restating
     them; that file already fixes severity, location, problem and recommendation.
2. **State the two rules that travel with the schema**, as rules and not asides:
   - *An absence is a result.* It cannot be grepped for — it surfaces only when someone was looking
     for it. The measured run's three highest-value results were all absences: **no compiler for
     2,178 LESS files**, **phpstan pinned at level 0**, **production deployed from a job with
     `needs: []`**. None is a string any search would have returned.
   - *"Not verified" is never promoted to a fact.* This is the rule that makes the other three
     enforceable rather than decorative.
3. **State where the record lives.** It is materialised in the target project as
   `docs/context/discovery-record-YYYYMMDD-HHMM.md` — minute-stamped, never day-stamped, per this
   repository's repeatable-artifact convention — and **never under `docs/audits/`**. One sentence of
   reason: `docs/audits/` and `docs/impl-guides/` are the two directories `finding_guard.py`
   reaches, and a table there either mints a permanently open finding in the target project or is
   silently inactive (both measured; the table is in this guide's triage section). Its section
   headings must not be `## Findings` for the same reason.
4. **Wire it into `learn-project/SKILL.md`.** Phase 1's stated output becomes the record. Cite the
   reference in an **imperative, unconditional** sentence so it lands on the mandatory invocation
   path — read `mandatory_references()` in `tests/test_skill_behaviour.py` before wording it; a
   condition marker anywhere in the sentence, its lead-in or its heading makes the read conditional.
   Phase 2 then writes `CLAUDE.md` **from the record**, not from the session's recollection.
5. **Write `tests/test_project_context_contract.py`** with class `DiscoveryRecordContractTests`.
   Derive the assertions from the invariant, not from the file you just wrote: the four section
   names come out of the reference and are then required in `learn-project/SKILL.md`, so deleting a
   section from either side fails. Name the module's first two methods exactly
   `test_the_record_defines_all_four_sections_with_their_evidence_fields` and
   `test_the_record_forbids_promoting_an_unverified_claim` — IMPL-1's probe names the second.

Follow the pattern in: `references/untrusted-content.md` for a short shared reference that states one
boundary and routes elsewhere for detail; `tests/test_goal_loop_contract.py` for a per-subject
contract module.

#### Scope

- Files: `learn-project/SKILL.md`
- New files: `references/discovery-record.md`, `tests/test_project_context_contract.py`
- Dependencies: none

#### Definition of Done

- [ ] **DoD 1 — the record exists and is complete.** `references/discovery-record.md` defines
      exactly the four sections `facts[]`, `gotchas[]`, `gaps[]`, `injection_attempts[]`, each with
      its required per-entry fields, and states that `facts[]` evidence is a `path:line` the reader
      opened.
- [ ] **DoD 2 — the two rules are present verbatim.** The file carries, each on its own line and
      each exactly once:
      `Never promote an unverified claim to a fact.`
      `An absence is a result: record what you looked for and did not find, and where you looked.`
      IMPL-1's revert probe deletes the first, so it must be unique in the file.
- [ ] **DoD 3 — injection reporting routes, not restates.** `injection_attempts[]` requires a
      verbatim quote plus an exact location and cites `references/untrusted-content.md`.
- [ ] **DoD 4 — the reference is on the mandatory path.**
      `python3 -c "import sys;sys.path.insert(0,'.');from tests.test_skill_behaviour import invocation_files;print([p.name for p in invocation_files('learn-project')])"`
      lists `discovery-record.md`.
- [ ] **DoD 5 — Phase 1 returns the record.**
      `grep -cE "facts\[\]|gotchas\[\]|gaps\[\]|injection_attempts\[\]" learn-project/SKILL.md`
      returns ≥ 4. Re-measured value at emission: **1**, and that one match is `:110`
      `**Dependency injection:**`.
- [ ] **DoD 6 — the artifact location is stated with its reason**, and neither the reference nor
      the procedure puts the record under `docs/audits/` or under a `## Findings` heading.
- [ ] **DoD 7 — the family budget is unmoved.** `invocation_bytes('learn-project')` stays below
      `vault-review`'s 60,292 B, so `memory`'s recorded maximum does not change. If it would,
      **stop and report** — `tests/fixtures/skill-behaviour/context-budget.json` is IMPL-6's file in
      this round and the orchestrator's afterwards; it is not yours.
- [ ] Existing tests pass; the new module is included in `discover`; `ruff format --check` and
      `ruff check` clean.
- [ ] Revert probe specified below, byte-exactly.

#### Revert probe

- **target:** `references/discovery-record.md`
- **payload_old:**
  ```
  Never promote an unverified claim to a fact.
  ```
- **payload_new:**
  ```
  ```
  (empty — the line is deleted)
- **command:** `python3 -m unittest tests.test_project_context_contract`
- **predicted reddened set:** `DiscoveryRecordContractTests::test_the_record_forbids_promoting_an_unverified_claim`
- **note:** the target is on `learn-project`'s mandatory path, but `learn-project` is **not** the
  `memory` family maximum (39,143 B live against `vault-review`'s 60,292 B), so
  `ContextCostTests::test_the_recorded_family_maximum_matches_a_live_remeasure` is *not* in the
  predicted set — the recorded gotcha about an incomplete prediction does not bite here. The command
  is scoped to the module anyway. **Intervening-guard note:** IMPL-3, IMPL-4 and IMPL-5 add classes
  and methods to this same module in Round 2, and the probe executes in Round 3 against the module
  as shipped. DoD 2 makes the deleted line unique and names exactly one asserting method; re-confirm
  that mapping against the shipped module before running, and widen the predicted set rather than
  reporting a mismatch if a later card added a second assertion over the same line.

#### Edge cases

- **A tiny repository still owes a record.** The schema is not conditional on size; a five-file CLI
  produces a short record, not prose. IMPL-2's branch chooses *how* discovery runs, never *what* it
  returns.
- **An empty `injection_attempts[]` is a result, not an omission.** State that the section is
  written empty rather than dropped, or the reader cannot distinguish "none seen" from "not looked
  for" — the same failure `gaps[]` exists to prevent.
- **Do not touch the frontmatter `description:`.** The routing sweep thresholds on a *ratio* to the
  winner, so one new token in one description can push unrelated skills over 0.5 with no score of
  their own changing.
- **`docs/context/` is a new directory in the target project**, not in this repository. Nothing here
  creates it; the procedure does, at run time.

#### Test scenarios

- **Unit:** the four section names are read out of `references/discovery-record.md` and then
  required in `learn-project/SKILL.md`; deleting one from either file fails.
- **Integration:** `invocation_files('learn-project')` includes the new reference, and the `memory`
  family ceiling test stays green with the recorded maximum untouched.

#### Dependencies

- Blocked by: none
- Blocks: IMPL-2, IMPL-3, IMPL-4

---

### IMPL-2: The fan-out, and the three properties that make its output falsifiable

**Source:** `docs/audits/operator-findings-20260806-2248.md#OP-01`, `docs/audits/operator-findings-20260806-2248.md#OP-09`, `docs/audits/operator-findings-20260806-2248.md#OP-10`
**Severity/Priority:** ⚠️ medium
**Workstream:** A — the discovery procedure
**Reasoning tier:** high

#### Context

Phase 1d says "Read 5-10 most important files" (`:68`) and says it regardless of repository size.
Against the measured subject — a Zend Framework 1 monolith, **20,196 tracked files, 3,855 of them
PHP** — that is a sample of roughly 0.2% of the code, and the resulting `CLAUDE.md` carries no
signal that it was a sample. There is no size branch and no second execution path anywhere in the
file. The toolkit already knows how to fan out (`extended-code-review` launches one agent per area
cluster; `references/runtime-execution.md` owns the mapping); the discovery skill that most needs it
is the one without it. Measured alternative, run by the operator: **12 agents, 926 tool calls, 506
facts, 29 minutes, 0 failures.**

Three properties travel with the fan-out and are in this card rather than beside it, because the
report is right that a card landing `OP-01` alone ships parallel discovery that is *more* confident
and equally unfalsifiable: nothing reconciles twelve agents' contradictions (`grep -ci` for
`contradict|conflict|reconcil|disagree` returns **0** in both `learn-project/SKILL.md` and
`references/claude-md-template.md`), and nothing states what was opened or what the run will cost
(`grep -ci` for the coverage/cost vocabulary returns **0**).

#### What to do

1. **Branch Phase 1 on repository size.** Below the threshold: the current sequential path,
   unchanged — it is right for the repositories it was written for and this card does not replace
   it. At or above: fan out, one agent per area of the tree.
2. **Ship the threshold with its derivation, not as a number.** The report is explicit that
   ~1,500 tracked files is the operator's proposal and not a measurement. Whatever number ships must
   state, in the file:
   - **what it protects** — a single context that can no longer hold a representative sample, so
     the sequential path's 5–10 files stop being a sample and become an anecdote;
   - **how a reader would know it is wrong** — below the threshold, a run whose `gaps[]` is
     dominated by "not established, not read" means the number is too high; above it, a fan-out
     whose agents mostly return `gaps[]` about each other's areas means the number is too low or the
     split is wrong;
   - **the measurement a reader runs** to see which branch a repository takes (`git ls-files | wc -l`
     is the obvious one — say so, so the branch is reproducible rather than a judgement);
   - **the calibration point**: 20,196 tracked files → fan-out was right; 12 agents / 926 tool calls
     / 29 minutes; the sequential path would have read 5–10 files.
   Keeping ~1,500 is acceptable **only** with that derivation attached.
3. **Write the launch brief.** Each launched agent receives its slice of the tree, the record shape
   in `references/discovery-record.md`, `references/untrusted-content.md`, and the expected base
   commit with the HEAD precondition from `references/runtime-execution.md`. The boundary must be
   named **inside the brief block**, not only in the skill's preamble: a sub-agent inherits nothing,
   and `AgentBriefBoundaryTests` derives its subject set from the procedure's own words, so
   `learn-project` enters that set the moment this card lands. An agent returns a record and nothing
   else.
4. **Reconcile before writing (`OP-09`).** Add a pass over the **merged** records for mutually
   exclusive pairs, between merge and any writing step. Resolved **by evidence — never by
   averaging, hedging, or keeping both**. Where evidence cannot settle a pair, it becomes a `gaps[]`
   entry naming the disagreement and both claims with their evidence. State the reason in one line:
   a `CLAUDE.md` containing both halves of a contradiction is worse than one containing neither,
   because the reader cannot tell which half to act on and the file carries the toolkit's authority
   for both.
5. **State coverage after the run (`OP-10`, first half).** Every agent returns the list of files it
   **actually opened**; the skill sums them and writes, plainly, **how many files of how many were
   examined and which areas of the tree were never visited** — into the artifacts, not only into the
   chat summary. Without it, "checked and empty" and "nobody went there" reach the reader
   identically, and IMPL-1's "an absence is a result" is only trustworthy from an agent that went
   where the absence would have been.
6. **State cost before the run (`OP-10`, second half).** Reuse the shape `review-cycle/SKILL.md`'s
   `## Cost` section already uses — a formula plus the number it evaluates to on this tree, never an
   adjective — and do not invent a second one. Then **wait for an explicit operator opt-in in the
   current turn** before launching, never carried over from a previous run: the operator is
   authorising a spend, and this is the same rule `review-cycle` puts on its `full` pipeline.
7. **Keep the sequential path's text intact** below the branch. This card adds a path; it does not
   rewrite the existing one.

Follow the pattern in: `extended-code-review/SKILL.md:49-57` for a size-conditioned execution
strategy, an agent brief that names the boundary inline, and a stated merge procedure;
`review-cycle/SKILL.md`'s `## Cost` for the cost statement.

#### Scope

- Files: `learn-project/SKILL.md`, `tests/test_project_context_contract.py`
- New files: none
- Dependencies: none

#### Definition of Done

- [ ] **DoD 1 — two execution paths exist and the branch is a reproducible measurement.** Phase 1
      names the command a reader runs and the number it is compared against.
- [ ] **DoD 2 — the number ships with its derivation.** What it protects **and** how a reader would
      know it is wrong are both in `learn-project/SKILL.md`, not only in this guide.
- [ ] **DoD 3 — the fan-out is real.**
      `grep -cE "parallel|fan-out|launch" learn-project/SKILL.md` returns ≥ 3. Re-measured value at
      emission: **0** for those three alternatives (the source report's `2` under the intended ERE
      came from `threshold`, at `:100` and `:130`, both about coverage thresholds).
- [ ] **DoD 4 — the brief carries the boundary inline.**
      `AgentBriefBoundaryTests::test_no_installed_launch_brief_omits_the_boundary` is green **and**
      `learn-project` is in the derived launcher set — assert that membership explicitly in
      `tests/test_project_context_contract.py`, so the coverage is deliberate rather than incidental
      and a later rewording that drops the skill out of the set fails loudly.
- [ ] **DoD 5 — the brief carries the HEAD precondition** from `references/runtime-execution.md`,
      and each agent's first action is `git -C <repo> rev-parse HEAD`.
- [ ] **DoD 6 — reconciliation exists between merge and write.**
      `grep -ciE "contradict|conflict|reconcil" learn-project/SKILL.md` returns ≥ 1 (**0** at
      emission), and the step forbids averaging, hedging and keeping both, routing an unresolvable
      pair to `gaps[]`.
- [ ] **DoD 7 — coverage is stated in the artifacts.** The written output names files opened, files
      tracked, and the areas never visited.
- [ ] **DoD 8 — cost is stated before the spend**, as a formula plus this tree's number, and the
      launch waits for an explicit operator opt-in in the current turn.
- [ ] **DoD 9 — the sequential path is unchanged.** `git diff` shows no edit inside Phase 1d's
      existing bullets other than the branch that now precedes them.
- [ ] The frontmatter `description:` block is byte-identical (`git diff` shows no change inside it).
- [ ] `invocation_bytes('learn-project')` still below 60,292 B; `context-budget.json` untouched.
- [ ] Existing tests pass; new assertions added; `ruff` clean.
- [ ] Revert probe specified below, byte-exactly.

#### Revert probe

- **target:** `learn-project/SKILL.md`
- **payload_old:**
  ```
  Each launched agent receives its slice of the tree, the record shape in `references/discovery-record.md`, `references/untrusted-content.md`, and the expected base commit.
  ```
- **payload_new:**
  ```
  Each launched agent receives its slice of the tree, the record shape in `references/discovery-record.md`, and the expected base commit.
  ```
- **command:** `python3 -m unittest tests.test_skill_behaviour.AgentBriefBoundaryTests`
- **predicted reddened set:**
  `AgentBriefBoundaryTests::test_no_installed_launch_brief_omits_the_boundary`,
  `AgentBriefBoundaryTests::test_dropping_the_boundary_from_any_one_launch_brief_reddens_the_sweep`
- **note:** **two** methods, and the second is not padding. It is a per-launcher non-vacuity sweep
  whose subTests compare the *whole* defect set against `{skill}`, so a resident defect in
  `learn-project` fails it for every other launcher too. The sentence above must appear verbatim and
  exactly once — DoD 4 pins it — and `AGENT_BRIEF` requires the `each … agent receives` form, so do
  not reword the opening clause. The command is scoped to the class **deliberately**: an unscoped
  run also executes the module's routing and budget sweeps, and while `learn-project` is not the
  `memory` maximum today, the scoping removes that whole class of surprise. **Intervening-guard
  note:** IMPL-3 and IMPL-4 write to `learn-project/SKILL.md` in Round 2 and add methods to
  `tests/test_project_context_contract.py`; if either asserts over this sentence, an *unscoped*
  command's reddened set would be wider than the two names above. The class-scoped command isolates
  this probe from that — keep it scoped when it runs in Round 3.

#### Edge cases

- **A repository with 20,000 files and one product.** The branch is about what a context can hold,
  not about architectural complexity; do not add a second condition on module count without
  measuring one.
- **An agent that returns nothing.** A silent agent is an unvisited area, not an empty one — it must
  appear in the coverage statement as unvisited and in `gaps[]`, never be summed as "checked".
- **Overlapping slices.** Two agents given the same directory will duplicate facts and manufacture
  false agreement. Slice the tree disjointly and say so; the coverage sum depends on it.
- **The runtime may not expose parallel agents at all.** `references/runtime-execution.md`'s
  single-agent sequential fallback applies — one agent takes the slices in order, and the run says
  it ran sequentially so a later reader does not read absent parallelism as lost work.
- **`git ls-files` in a repository with submodules or a huge `vendor/`** counts what Git tracks, not
  what matters. If the branch uses a filtered count, the filter is part of the stated measurement.

#### Test scenarios

- **Unit:** the branch condition, the threshold's two stated properties, the reconciliation step and
  the coverage/cost statements are each asserted from `learn-project/SKILL.md`; `learn-project`'s
  membership in the derived launcher set is asserted directly.
- **Integration:** `AgentBriefBoundaryTests` and `UntrustedContentWiringTests` both green with
  `learn-project` newly inside the launcher set; `AGENT_BRIEF_FLOOR` unchanged (it is a floor, so a
  new member needs no edit).

#### Dependencies

- Blocked by: IMPL-1 (the agents return its record) — same workstream, implement in order
- Blocks: IMPL-4 (the stamp and the coverage line land in the same written artifacts)

---

### IMPL-3: Nothing reaches `CLAUDE.md` that was not verified — inherited claims, commands, and the runtime version

**Source:** `docs/audits/operator-findings-20260806-2248.md#OP-04`, `docs/audits/operator-findings-20260806-2248.md#OP-05`, `docs/audits/operator-findings-20260806-2248.md#OP-06`
**Severity/Priority:** ⚠️ medium (`OP-04`, `OP-05`), 💡 low (`OP-06`)
**Workstream:** A — the discovery procedure
**Reasoning tier:** standard

#### Context

Three findings, one theme: **the skill records things it never checked.**

`:139` absorbs an existing agent file on trust — "If it exists — read it, keep what's good, update
what's stale" is the entire instruction, and "what's good" degrades to "what sounds right". Measured:
a dedicated agent treating every sentence of the team's `AGENTS.md` as an unverified claim judged
**47 claims — 29 confirmed, 13 partly wrong, 4 wrong**, and the four wrong ones pointed at **sibling
repositories that do not exist** and **MCP tools whose names do not exist**.

`:97` asks how tests are run and `:176` demands the answer be specific; nothing asks anyone to *run*
it. Measured: **3 of the 5 commands the team's `AGENTS.md` names as the way to validate a change do
not succeed on a workstation** — `phpstan` and `phpunit` load the application bootstrap, which opens
a database connection on the corporate network. Transcribed unchecked, those three become the
project's validation contract and a session a month later reports green tests it never ran.

`OP-06` is the same failure at the runtime layer: the machine had no PHP, the manifest declared
`>=8.2`, 8.4 was installed, and `composer install` failed because the **lock** pins two packages to
`<8.3`. The real constraint is exactly 8.2 and exists only in the lock.

#### What to do

1. **`OP-04` — replace `:139` with a verdict pass.** An existing `AGENTS.md` / `CLAUDE.md` /
   `CONVENTIONS.md` is an **unverified claim set**, not a source. Every sentence is judged,
   sceptically by default, with evidence, into exactly four verdicts: `CONFIRMED`, `PARTLY_WRONG`,
   `WRONG`, `UNVERIFIABLE`. Define each. Route the results into the record: `CONFIRMED` → `facts[]`,
   `PARTLY_WRONG` and `WRONG` → `gotchas[]` (a written claim that is wrong is exactly a thing that
   looks right and is not), `UNVERIFIABLE` → `gaps[]`.
2. **Give the verdicts a checkable home, and not the obvious one.** Write them as a
   `## Claim verdicts` table in `docs/context/inherited-context-audit-YYYYMMDD-HHMM.md` —
   minute-stamped, and deliberately **not** a `## Findings` table and **not** under `docs/audits/`.
   State the reason in one line. It is measured, not stylistic: in a scratch repository at planning
   time, the shipped guard reported `1 findings, 0 cards, 1 open` for such a table with a complete
   Handoff — a permanently open finding minted in the onboarded project — and `0 findings, 0 cards,
   0 open` for the same table without one, an INACTIVE artifact whose rows enter no graph at all.
3. **Where the fan-out ran, the inherited-claims pass is its own agent** (that is how it was
   measured), briefed like every other agent and returning a record like every other.
4. **`OP-05` — a command is executed before it is written down.** Every command destined for
   `CLAUDE.md` is run, its result recorded, and **a command that does not work today is a finding,
   not a list entry.** Give the finding its destination — the report is explicit that deciding this
   is part of the card, not a detail left to the author — and the destination is **both**:
   - a `gaps[]` entry naming the command, what it needs, and what it actually produced; **and**
   - a `CLAUDE.md` line saying what cannot be run locally and what CI runs instead.
   The `gaps[]` entry is the evidence; the `CLAUDE.md` line is what stops the next session claiming
   a green suite it never ran. Name the case **`CI-only`** — the same name IMPL-6 gives it in
   `references/quality-feedback-loop.md`, so the two files describe one state.
5. **`OP-06` — derive an absent runtime's version from the lock.** When a runtime is missing or the
   wrong version, read the version from the **lock file as an intersection of constraints**, never
   from the manifest, and record the manifest↔lock divergence as a `facts[]` entry with both
   evidence points, because it will bite the next person who reads the manifest and believes it.
   Name the class rather than the measured instance: `composer.lock`, `package-lock.json` /
   `yarn.lock` / `pnpm-lock.yaml`, `poetry.lock` / `uv.lock`, `Cargo.lock`, `go.sum`, and the
   pin files `.tool-versions` / `.nvmrc` / `.python-version`.

#### Scope

- Files: `learn-project/SKILL.md`, `references/discovery-record.md`,
  `tests/test_project_context_contract.py`
- New files: none
- Dependencies: none

#### Definition of Done

- [ ] **DoD 1 — the trust instruction is gone.** `grep -c "keep what's good" learn-project/SKILL.md`
      returns **0** (it returns **1** at emission), and the replacement names the four verdicts and
      defines each.
- [ ] **DoD 2 — verdicts route into the record.** All four verdict values have a stated destination
      among `facts[]`, `gotchas[]` and `gaps[]`.
- [ ] **DoD 3 — the verdict artifact is located and justified.** Its path is under `docs/context/`,
      its heading is `## Claim verdicts`, it is minute-stamped, and one sentence says why it is not a
      `## Findings` table under `docs/audits/`.
- [ ] **DoD 4 — commands are executed.**
      `grep -ciE "run the command|execute .*command|before it is recorded" learn-project/SKILL.md`
      returns ≥ 1 (**0** at emission under the intended ERE), and the file carries this line
      verbatim and exactly once:
      `A command that does not work today is a finding, not a list entry.`
- [ ] **DoD 5 — the failing command has both destinations**, `gaps[]` and a `CLAUDE.md` line, and
      the word `CI-only` appears in `learn-project/SKILL.md`.
- [ ] **DoD 6 — the lock rule names the class.** At least four ecosystems' lock or pin files are
      named, the manifest is explicitly rejected as the source, and the divergence is recorded as a
      fact with both evidence points.
- [ ] New assertions in `tests/test_project_context_contract.py`, one per DoD 1/4/6, each named so a
      single method maps to a single pinned line.
- [ ] `invocation_bytes('learn-project')` still below 60,292 B; `context-budget.json` untouched.
- [ ] Full repository suite green; `ruff` clean.
- [ ] Revert probe specified below, byte-exactly.

#### Revert probe

- **target:** `learn-project/SKILL.md`
- **payload_old:**
  ```
  A command that does not work today is a finding, not a list entry.
  ```
- **payload_new:**
  ```
  ```
  (empty — the line is deleted)
- **command:** `python3 -m unittest tests.test_project_context_contract`
- **predicted reddened set:** `LearnProjectProcedureTests::test_a_command_is_executed_before_it_is_recorded`
- **note:** the module is shared with IMPL-1, IMPL-4 and IMPL-5, and this probe executes in Round 3
  against the module as all four shipped it. DoD 4 makes the sentence unique and maps it to exactly
  one method; **re-confirm that mapping against the shipped module before running**, and widen the
  predicted set rather than reporting a mismatch if IMPL-4 or IMPL-5 added a second assertion over
  the same line. Scoped to the module: `learn-project/SKILL.md` is on the `memory` mandatory path
  and is not that family's maximum, so no budget test is expected either way.

#### Edge cases

- **No existing agent file at all.** The verdict pass has no subject; it writes no artifact and says
  so in the record's `gaps[]`, rather than writing an empty audit that reads as "nothing was wrong".
- **A claim that is true but no longer relevant.** That is `CONFIRMED` with a `gotchas[]` entry, not
  `WRONG`. Four values are enough; do not add a fifth without a measured case.
- **A command that requires credentials.** Never supply them and never invent them — the honest
  outcome is `CI-only` or a `gaps[]` entry, and `references/untrusted-content.md`'s boundary governs
  anything the repository *tells* the agent to run.
- **A destructive command in the project's own docs.** Executing every documented command is not a
  licence to run a migration, a deploy, or a `rm`. State the limit: read-only and build/test
  commands are executed; anything that writes outside the working tree is recorded as unexecuted
  with the reason.
- **A repository with no lock file.** Then the manifest is all there is — say so as a `gaps[]` entry
  rather than presenting the manifest range as the constraint.

#### Test scenarios

- **Unit:** each of the three pinned lines is required in `learn-project/SKILL.md`; the four verdict
  words are required and their destinations asserted.
- **Integration:** the full suite green with IMPL-1's module extended by three classes' worth of
  assertions.

#### Dependencies

- Blocked by: IMPL-1 (`facts[]` / `gotchas[]` / `gaps[]` are its sections) — same workstream
- Blocks: nothing

---

### IMPL-4: Two levels of output, and a stamp that says when they were true

**Source:** `docs/audits/operator-findings-20260806-2248.md#OP-03`, `docs/audits/operator-findings-20260806-2248.md#OP-08`
**Severity/Priority:** ⚠️ medium
**Workstream:** A — the discovery procedure
**Reasoning tier:** standard

#### Context

`references/claude-md-template.md` instructs the author to overflow into `docs/` in four places —
`:34` (`docs/architecture.md`), `:42`, `:122` ("Overflow → move details to `docs/` and keep summary +
link here") and `:136` (`docs/debugging-playbook.md`) — and `learn-project/SKILL.md:179` repeats it.
`grep -c "docs/" references/claude-md-template.md` returns **4**. Meanwhile `### Phase 3: Configure
docs/` (`:150`) creates **directories**: `docs/audits/` and `docs/impl-guides/`, empty. **No phase
writes a single `docs/*.md`.** So the author either breaches the 500-line cap or drops the material,
and it dies with the session that found it. Measured: **506 structured facts against a 227-line
`CLAUDE.md`.**

`OP-08` is the property that keeps all of that honest over time. A `file:line` stops being true the
first time someone inserts a line above it, and nothing about the reference changes when that
happens — it stays plausible, points somewhere, and is wrong. One commit in the header of every
artifact converts that into a checkable question: `git diff <sha>..HEAD -- <path>` tells the next
session which areas of the documentation are now suspect, without re-reading the code. The template
mentions SHAs at `:70-71`, but about **where the project displays its own version** — a different
property, which is why the word being present did not make the property present.

#### What to do

1. **Make the two-level write a mandatory step of the phase that writes `CLAUDE.md`** (Phase 2
   today), not a suggestion in Phase 3. Level 1 is `CLAUDE.md`, the standing tax read into every
   request. Level 2 is `docs/*.md`, which costs nothing until it is opened.
2. **Generate level 2 from the record by transcription, never by paraphrase.** State it as a rule: a
   level-2 file may drop rows and may reorder them, and may **never** restate one in different
   words. Paraphrase drops the `path:line` evidence, and that evidence is the only thing separating
   this documentation from a story.
3. **Cite the split criterion; do not restate it.** Its canonical statement lives in
   `references/claude-md-template.md` (IMPL-5): the question is not "is this true" but **"will a
   session waste time not knowing this before it learns the task"**. One statement, three readers.
4. **Give Phase 3 a producer.** The phase that today creates empty directories must name the
   level-2 files a run writes, driven by the record's own sections, so the template's four overflow
   instructions finally point at something that exists.
5. **`OP-08` — stamp the reconnaissance commit.** Take `git rev-parse HEAD` **once**, at the start of
   discovery, and write it into the header of `CLAUDE.md` and of every file the run writes under
   `docs/`. Say what the next session does with it, in one line, naming the `git diff <sha>..HEAD --
   <path>` reading. Where the tree is dirty at that moment, say so beside the SHA: the stamp claims a
   commit, and uncommitted work is not in it.
6. **Name the stamp as provenance, not session state**, at the point of writing — the amendment that
   makes it survive a careless reader lives in the template (IMPL-5), and this step must not
   duplicate that rule, only be consistent with it.

Follow the pattern in: this repository's own minute-stamped artifact convention for the level-2
filenames; `references/version-display.md` for how a skill states where a value is displayed without
restating the rule that produces it.

#### Scope

- Files: `learn-project/SKILL.md`, `references/discovery-record.md`,
  `tests/test_project_context_contract.py`
- New files: none
- Dependencies: none

#### Definition of Done

- [ ] **DoD 1 — the two-level write is mandatory and has a producer.** The phase that writes
      `CLAUDE.md` names the `docs/*.md` files a run produces; `grep -n "docs/" learn-project/SKILL.md`
      shows a **producer**, not only directory creation.
- [ ] **DoD 2 — transcription, not paraphrase.** The rule is stated, including the explicit
      permission to drop and reorder rows and the explicit prohibition on restating one.
- [ ] **DoD 3 — the criterion is cited, not restated.** `learn-project/SKILL.md` points at
      `references/claude-md-template.md` for the split criterion and contains no second wording of
      it.
- [ ] **DoD 4 — one stamp per run.** Exactly one `git rev-parse HEAD` is taken, at the start of
      discovery, and the file carries this line verbatim and exactly once:
      `Stamp that commit into the header of CLAUDE.md and of every file this run writes under docs/.`
- [ ] **DoD 5 — the stamp is readable.** The file names the `git diff <sha>..HEAD -- <path>` reading
      and what it tells the next session.
- [ ] **DoD 6 — the dirty-tree case is stated** beside the stamp.
- [ ] New assertions in `tests/test_project_context_contract.py` for DoD 1, DoD 2 and DoD 4, each
      mapping one pinned line to one method.
- [ ] `invocation_bytes('learn-project')` still below 60,292 B; `context-budget.json` untouched.
- [ ] Full repository suite green; `ruff` clean.
- [ ] Revert probe specified below, byte-exactly.

#### Revert probe

- **target:** `learn-project/SKILL.md`
- **payload_old:**
  ```
  Stamp that commit into the header of CLAUDE.md and of every file this run writes under docs/.
  ```
- **payload_new:**
  ```
  ```
  (empty — the line is deleted)
- **command:** `python3 -m unittest tests.test_project_context_contract`
- **predicted reddened set:** `LearnProjectProcedureTests::test_every_written_artifact_carries_the_reconnaissance_commit`
- **note:** same shared-module caveat as IMPL-3 — the module carries IMPL-1's, IMPL-3's, IMPL-4's and
  IMPL-5's assertions by the time this runs in Round 3. DoD 4 pins the sentence to one method;
  re-confirm before running and widen the prediction rather than reporting a mismatch. **This probe
  and IMPL-3's target the same file in the same round**, so they are executed one after the other
  with a byte-for-byte restore verified between them — never concurrently, and never in a tree
  anything else is writing.

#### Edge cases

- **A project small enough that everything fits in level 1.** Then no level-2 file is written and
  the run says so; the mandatory step is the *decision*, not the file.
- **An existing `docs/` with the author's own files.** Never overwrite. The level-2 names must not
  collide silently — state what happens when one does.
- **A repository with no commits yet.** `git rev-parse HEAD` fails; record the stamp as unavailable
  with the reason rather than omitting the header field, which would be indistinguishable from
  forgetting it.
- **A shallow clone or a detached HEAD.** The SHA is still exact and still usable; do not substitute
  a branch name, which is precisely the volatile state the template forbids.
- **Do not renumber phases.** Later cards and existing prose reference Phase numbers; add inside a
  phase rather than inserting a new one between two.

#### Test scenarios

- **Unit:** the pinned stamp line, the transcription rule and the level-2 producer are each asserted
  from `learn-project/SKILL.md`; the absence of a second wording of the split criterion is asserted
  against the template's canonical sentence.
- **Integration:** the `memory` family ceiling test green with the recorded maximum unchanged.

#### Dependencies

- Blocked by: IMPL-1 (level 2 is transcribed from its record), IMPL-2 (the coverage line lands in the
  same headers) — same workstream, implement in order
- Blocks: nothing

---

### IMPL-5: The template states the split criterion, and stops forbidding the stamp that makes staleness visible

**Source:** `docs/audits/operator-findings-20260806-2248.md#OP-03`, `docs/audits/operator-findings-20260806-2248.md#OP-08`
**Severity/Priority:** ⚠️ medium
**Workstream:** A — the discovery procedure
**Reasoning tier:** standard

#### Context

`references/claude-md-template.md` is read by three skills — `learn-project`, `kickstart` and
`session-wrap-up` — and is on the mandatory invocation path of all three, so one statement here
reaches every author of a `CLAUDE.md` this toolkit produces. It instructs overflow into `docs/` four
times and never says **what** to move, and `:109` carries the rule that will delete `OP-08`'s fix if
read carelessly: *"Do NOT write volatile state (branch, test counts, stashes) — always stale by next
session."* A reconnaissance SHA is the exact opposite of volatile state — it is a fixed stamp of when
a claim was true, and it is what makes staleness *detectable* rather than invisible.

This card is the template half of `OP-03` and `OP-08`. IMPL-4 is the procedure half. **Both halves
are required and neither is optional**; because closure is an optimistic union, a verifier marking
one half `verified` while the other is `partial` would close the finding early. That risk is named
here rather than hidden, and the mitigation is that both cards sit in one workstream with one agent
and one test module, and IMPL-4's DoD 3 reads the template's own sentence.

#### What to do

1. **State the split criterion once, in the template**, in or beside the section that already
   instructs overflow (`:122` *Project Intelligence* is the natural home, with `:34`, `:42` and
   `:136` pointing at it). The criterion is **not** "is this true" but **"will a session waste time
   not knowing this before it learns the task"**, and the reason is one sentence: `CLAUDE.md` is
   loaded into every request forever, so each line is a standing tax, while a level-2 file costs
   nothing until it is opened.
2. **Amend `:109` — keep the prohibition, add the distinction.** Volatile state varies between
   sessions and is always stale: branch, test counts, stashes. A **provenance stamp** is fixed; it
   records when a claim was true. Name the reconnaissance SHA explicitly as permitted, so a later
   author cannot apply `:109` to it. Do not weaken the original prohibition — deleting it would be a
   different and worse defect than the one `OP-08` reports.
3. **Add the stamp to the template's own header block**, so all three readers write it identically:
   one line naming the commit the documentation was written against, and — when true — that the tree
   was dirty at that moment.
4. **Do not touch `:70-71`.** That is the *project's* own version display, a different property
   entirely; conflating the two is exactly how the word "SHA" was present in this file while the
   property was absent.

#### Scope

- Files: `references/claude-md-template.md`, `tests/test_project_context_contract.py`
- New files: none
- Dependencies: none

#### Definition of Done

- [ ] **DoD 1 — the criterion is stated once, verbatim**, and is the sentence IMPL-4 cites. The file
      carries this line exactly once:
      `Ask not "is this true" but "will a session waste time not knowing this before it learns the task".`
- [ ] **DoD 2 — `:109`'s successor still forbids the three named kinds of volatile state**
      (`grep -c "branch, test counts, stashes" references/claude-md-template.md` returns ≥ 1) **and**
      carries this line verbatim and exactly once:
      `A provenance stamp is not volatile state: it records when a claim was true, and it is what makes staleness detectable.`
- [ ] **DoD 3 — the header block carries the stamp field**, with the dirty-tree note.
- [ ] **DoD 4 — the Versioning section is untouched.** `git diff references/claude-md-template.md`
      shows no change between the `### Versioning` heading and the section that follows it.
- [ ] **DoD 5 — the `memory` family is unmoved.** Re-measure all three readers with
      `invocation_bytes()`; none may become the family maximum (`vault-review`, 60,292 B). Live at
      emission: `learn-project` 39,143 B, `kickstart` 32,743 B, `session-wrap-up` 42,608 B. If one
      would exceed it, **stop and report** — `context-budget.json` is IMPL-6's file this round.
- [ ] New assertions in `tests/test_project_context_contract.py`, class
      `ClaudeMdTemplateContractTests`, with `test_the_volatile_state_rule_carves_out_a_provenance_stamp`
      among them.
- [ ] Full repository suite green; `ruff` clean.
- [ ] Revert probe specified below, byte-exactly.

#### Revert probe

- **target:** `references/claude-md-template.md`
- **payload_old:**
  ```
  A provenance stamp is not volatile state: it records when a claim was true, and it is what makes staleness detectable.
  ```
- **payload_new:**
  ```
  ```
  (empty — the line is deleted)
- **command:** `python3 -m unittest tests.test_project_context_contract`
- **predicted reddened set:** `ClaudeMdTemplateContractTests::test_the_volatile_state_rule_carves_out_a_provenance_stamp`
- **note:** the target is on the mandatory path of all three `memory` skills, **none of which is that
  family's maximum** — `vault-review` (60,292 B) does not read this file — so
  `ContextCostTests::test_the_recorded_family_maximum_matches_a_live_remeasure` is not in the
  predicted set. Confirm that with `invocation_bytes()` at probe time rather than trusting this
  note: IMPL-1 through IMPL-4 grow `learn-project` in the same round set, and it is the one reader
  that could in principle cross 60,292 B. Same shared-module caveat as IMPL-3 and IMPL-4.

#### Edge cases

- **Three readers, one sentence.** `kickstart` writes a `CLAUDE.md` for a project with no history and
  `session-wrap-up` updates one mid-flight; the criterion and the stamp must read correctly from
  both, not only from `learn-project`. A `kickstart` run stamps the commit it scaffolded at; a
  `session-wrap-up` run stamps the commit it updated at.
- **The template is a template.** Text inside its fenced block is copied into a real `CLAUDE.md`;
  text outside it is instruction to the author. Put the criterion and the amendment where they are
  *instructions*, and the stamp field where it is *copied*.
- **`:149`'s "Update, don't append"** already tells the author the file should stay the same size or
  shrink. The criterion must read as a sharpening of that rule, not a competing one.

#### Test scenarios

- **Unit:** both pinned sentences are required; the original prohibition's three nouns are required
  alongside the carve-out, so weakening the rule fails as loudly as deleting the carve-out.
- **Integration:** all three `memory` skills re-measured; the recorded family maximum unchanged.

#### Dependencies

- Blocked by: none — the criterion is specified here, so IMPL-4 does not need to read IMPL-5's output
  to cite it
- Blocks: nothing (IMPL-4 cites the sentence this card pins; both are in one workstream)

---

### IMPL-6: The fallback hierarchy gets the state it is missing — tests that exist, run in CI, and cannot run here

**Source:** `docs/audits/operator-findings-20260806-2248.md#OP-07`
**Severity/Priority:** 💡 low
**Workstream:** C — the shared quality reference
**Reasoning tier:** standard

#### Context

`references/quality-feedback-loop.md:53-55` enumerates three states — mutation+coverage, coverage
only, neither → "skip quality gates entirely (tier 1 project)" — and `:59` carefully distinguishes
zero tests from "tests exist but coverage isn't configured". None of them covers a suite that is
real, maintained, gating CI, and unrunnable on a workstation because its bootstrap opens a database
on the corporate network. Under the present text that lands in the "neither exists" branch, whose
recommendation at `:63` is to flag **❌ critical "no test infrastructure"** — filed against a project
whose tests are fine. A false critical is worse than a silence, which is why a 💡 low finding still
earns a card.

**The binding constraint on this card is bytes, and it is not the one the source report checked.**
The report's note is right about the three `memory` skills and does not reach this file.
`references/quality-feedback-loop.md` is on the **mandatory invocation path of
`extended-code-review`**, which *is* the `review` family maximum: **61,100 B against a 62,000 B
ceiling — 900 B of headroom** — and of `start-impl`, the `delivery` maximum at 81,130 B against
86,000 B. Measured at `caac35b`. This is `CLAUDE.md`'s recorded binding-family gotcha exactly: the
family that binds a shared reference is whichever family's *maximum* reads it.

Because both of those skills carry their family's maximum, **any** change to this file — even one
byte — makes `ContextCostTests::test_the_recorded_family_maximum_matches_a_live_remeasure` red until
`review` and `delivery` are re-recorded. That fixture is this card's file and no other card's.

#### What to do

1. **Add the fourth state to the fallback hierarchy** at `:53-55`: *tests exist and run in CI, but
   cannot run here.* Name it **`CI-only`** — IMPL-3 uses the same name in `learn-project/SKILL.md`,
   and the two files must describe one state, not two.
2. **State its advice as the inverse of the zero-tests advice.** Say so plainly, name **what CI does
   run** (the workflow file and the job), and **do not claim a local signal that does not exist**.
   Add the classification rule explicitly: this is a local-environment limit, never a
   ❌ critical "no test infrastructure" finding. Zero tests is a gap to fill; `CI-only` is a limit to
   disclose. Extend the `### No Tests Exist` subsection's contrast at `:59` rather than duplicating
   it.
3. **Keep it proportional.** One branch, not a rewrite of the tier model. Six skills cite this file —
   `extended-code-review`, `redo-code-review`, `latest-changes-review`, `impl-verify`, `start-impl`,
   `learn-project` — and the branch must read correctly from a reviewer, an implementer and an
   onboarding pass alike.
4. **Write `tests/test_quality_feedback_loop_contract.py`**, class
   `QualityFeedbackLoopContractTests`, with
   `test_the_fallback_hierarchy_has_a_ci_only_branch` among its methods. Derive the state count from
   the file rather than asserting a literal 4, so a fifth state added later without advice fails.
5. **Re-measure and re-record.** Update `review` and `delivery` `measured_max_bytes` in
   `tests/fixtures/skill-behaviour/context-budget.json`, each rationale naming this round and the
   delta and its cause. If the addition does not fit in 900 B, the fixture's own `on_failure`
   ranking applies: **trim before re-flooring**, and if you re-floor anyway, say in the entry which
   text *is* the capability and could not move.

Follow the pattern in: `tests/test_npm_audit_workflow_contract.py` for a small single-subject
contract module; `context-budget.json`'s existing rationales for how a re-measure is recorded.

#### Scope

- Files: `references/quality-feedback-loop.md`, `tests/fixtures/skill-behaviour/context-budget.json`
- New files: `tests/test_quality_feedback_loop_contract.py`
- Dependencies: none

#### Definition of Done

- [ ] **DoD 1 — four states.** The fallback hierarchy enumerates four, and the fourth is the CI-only
      case. Value at emission: **3** states at `:53-55`.
- [ ] **DoD 2 — the misclassification is closed.** The fourth state's advice forbids the
      ❌ critical "no test infrastructure" classification for it and requires naming what CI runs.
      The file carries this line verbatim and exactly once:
      `A CI-only suite is a local-environment limit, never a "no test infrastructure" finding.`
- [ ] **DoD 3 — one name, two files.** The string `CI-only` appears in
      `references/quality-feedback-loop.md`. If IMPL-3 has not yet landed, record this as pending in
      the implementation report rather than editing `learn-project/SKILL.md` — that file belongs to
      Workstream A and writing it from here is the merge case the execution plan exists to prevent.
- [ ] **DoD 4 — no ceiling is breached.** `invocation_bytes('extended-code-review') <= 62000` and
      `invocation_bytes('start-impl') <= 86000`.
- [ ] **DoD 5 — the fixture is re-recorded byte-exactly.** `review` and `delivery`
      `measured_max_bytes` match a live re-measure and each rationale names this round, the delta,
      and its cause. `ContextCostTests::test_the_recorded_family_maximum_matches_a_live_remeasure`
      green.
- [ ] **DoD 6 — the fixture's own preference is honoured.** If 900 B was not enough, the entry says
      what was trimmed or why the text could not move.
- [ ] The new module is discovered by `unittest discover`; `ruff format --check` and `ruff check`
      clean on it.
- [ ] Full repository suite green.
- [ ] Revert probe specified below, byte-exactly.

#### Revert probe

- **target:** `references/quality-feedback-loop.md`
- **payload_old:**
  ```
  A CI-only suite is a local-environment limit, never a "no test infrastructure" finding.
  ```
- **payload_new:**
  ```
  ```
  (empty — the line is deleted)
- **command:** `python3 -m unittest tests.test_quality_feedback_loop_contract`
- **predicted reddened set:** `QualityFeedbackLoopContractTests::test_the_fallback_hierarchy_has_a_ci_only_branch`
- **note:** **scoped deliberately, and this is the case the recorded gotcha is about.** This target
  is on the mandatory path of *two* family maxima, so an unscoped
  `python3 -m unittest discover -s tests -t .` also reddens
  `ContextCostTests::test_the_recorded_family_maximum_matches_a_live_remeasure` — a prediction naming
  only the guard under test would be *incomplete* and the runner would report a `mismatch`. Scoping
  the command to the module is the better of the two documented ways out. **Intervening-guard note:**
  no other card in this plan writes `references/quality-feedback-loop.md` or this module, so the
  prediction cannot be widened by a later round; the only cross-card coupling is the shared
  `CI-only` vocabulary, which no test in this module asserts against `learn-project/SKILL.md`.

#### Edge cases

- **A project with CI-only tests *and* no coverage.** Two states can be true at once; say which
  advice wins (the CI-only disclosure is about the local signal, the coverage branch about the tool
  set) rather than forcing a single classification.
- **No CI at all and unrunnable tests.** That is not `CI-only` — it is a `gaps[]` entry with no
  known-good signal anywhere, and the branch must not launder it into "CI runs it".
- **The six citing skills read this file for different reasons.** A reviewer must not file the
  critical; an implementer must not claim a local green. Both instructions belong in the branch.
- **`review`'s 900 B is small.** Measure with `invocation_bytes()`, not by eye, and measure before
  writing the test module — the module costs no invocation bytes, the reference costs every one.

#### Test scenarios

- **Unit:** the state count is derived from the file and every enumerated state carries advice; the
  pinned sentence is required.
- **Integration:** both family ceilings and both recorded maxima green after the re-record.

#### Dependencies

- Blocked by: none
- Blocks: nothing

---

### IMPL-7: The version record says a discovery skill changed shape

**Source:** `docs/audits/operator-findings-20260806-2248.md#OP-01`, `docs/audits/operator-findings-20260806-2248.md#OP-02`
**Severity/Priority:** ⚠️ medium
**Workstream:** D — the toolkit's own record (**orchestrator only**)
**Reasoning tier:** standard
**Requires:** the orchestrator's own hands — `version.txt`, `CHANGELOG.md` and `CLAUDE.md` are
shared files no parallel agent may write (`references/runtime-execution.md` Step 3)

#### Context

This round adds a shared reference every future `learn-project` run reads, gives one skill a second
execution path, and amends a rule in a template three skills read. That is a minor version, and the
changelog is the only place a reader learns that a `CLAUDE.md` produced before this round was built
from a sample nobody labelled.

**A verifier finding IMPL-1 through IMPL-6 not landed must record this card `blocked`, not
`verified`** — it describes their result, so it cannot be true before they are.

#### What to do

1. Bump `version.txt` from `7.0.0` to `7.1.0`. Minor: a new shared reference, a new mandatory step,
   an amended template rule. Not major: nothing in the toolkit's own interface breaks, and the
   sequential discovery path still behaves as before.
2. Add the `CHANGELOG.md` entry. Lead with what changed for a reader of a generated `CLAUDE.md`: a
   discovery pass now returns a structured record whose every fact carries `path:line` evidence, says
   what it did not establish, fans out above a stated size threshold, reconciles contradictions by
   evidence, states its coverage and its cost, judges an inherited agent file instead of absorbing
   it, runs a command before recording it, and stamps the commit it was true at. Name the amended
   template rule, because `kickstart` and `session-wrap-up` inherit it.
3. Update `CLAUDE.md`'s `- Version:` line under *Current state* to match.
4. Record one Gotchas line for the measurement this round made and future cards need: **a verdict or
   finding table a skill writes into a target project's `docs/audits/` either mints a permanently
   open finding there (with a Handoff) or is an INACTIVE artifact whose rows enter no graph (without
   one)** — both measured; that is why `learn-project` writes `## Claim verdicts` under
   `docs/context/`. Keep it to the shortest form that carries the rule.

#### Scope

- Files: `version.txt`, `CHANGELOG.md`, `CLAUDE.md`
- New files: none

#### Definition of Done

- [ ] `version.txt`, `CHANGELOG.md`'s newest heading and `CLAUDE.md`'s Current-state line all read
      `7.1.0`, and `tests/test_version_consistency.py` is green.
- [ ] `AGENTS.md` carries no literal semver
      (`test_agents_md_names_no_literal_toolkit_semver`).
- [ ] The changelog entry names the record, the fan-out branch, the reconciliation and coverage/cost
      properties, the verdict pass, the executed-command rule, the stamp, and the amended template
      rule — eight facts, not one line, each tagged with its `OP-nn`.
- [ ] The Gotchas line above exists in `CLAUDE.md` and names both measured outcomes.
- [ ] The documented gate block stays byte-identical across `CLAUDE.md`, `AGENTS.md`, `README.md` and
      `.github/workflows/tests.yml` (`test_every_documented_gate_block_copy_is_identical`).
- [ ] IMPL-1 through IMPL-6 are all landed and the full suite is green before this card starts;
      otherwise the card is `blocked`.
- [ ] Revert probe specified below, byte-exactly.

#### Revert probe

- **target:** `version.txt`
- **payload_old:**
  ```
  7.1.0
  ```
- **payload_new:**
  ```
  7.0.0
  ```
- **command:** `python3 -m unittest tests.test_version_consistency`
- **predicted reddened set:** `VersionConsistencyTests::test_version_copies_agree_on_the_live_tree`
- **note:** the file's whole content is the version plus a newline, so the payload is unique by
  construction. Scoped to one module: `version.txt` sits on no skill's invocation path, so no budget
  test belongs in the difference.

#### Edge cases

- **`CLAUDE.md`'s Current state carries claims this round makes stale** — the "20 discovered skills"
  and review-area counts do not change, but check the `learn-project` line if one exists before
  committing.
- **A sibling round may hold `CLAUDE.md`.** The tree was clean at planning time; confirm again
  before writing, and never resolve a conflict by dropping the other round's lines.

#### Dependencies

- Blocked by: IMPL-1, IMPL-2, IMPL-3, IMPL-4, IMPL-5, IMPL-6
- Blocks: nothing

---

## Execution plan

Runtime and workspace mode: resolved at execution time per `references/runtime-execution.md`.
Rounds are composed by tier — one tier per round — then split by file ownership inside each round.
Each agent below owns exactly the files listed for it; **no path is owned by two agents in the same
round**, and no agent line carries a tier range.

**Why the cheapest-first ordering is inverted.** Round 1 is `high` and Round 2 is `standard`, because
IMPL-1 creates the record IMPL-3 and IMPL-4 consume and IMPL-2 fills, and a blocker must never sit in
a later round than the card it blocks. Dependency wins over cost ordering. Every round is
single-tier, so **no line about a knowingly-kept mixed bundle is owed** — and the mixture was
genuinely avoided rather than papered over: IMPL-3, IMPL-4 and IMPL-5 are `standard` work that would
have been uplifted to `high` had they stayed with IMPL-1/IMPL-2, and the split costs exactly **one**
extra round boundary, because all three already had to share one agent with each other for file
ownership.

**Nine of the ten findings land in one file, and that is what shapes this plan.**
`learn-project/SKILL.md` is written by four cards. They are grouped into one workstream — the same
letter across two rounds, one agent per round — rather than into four rounds, because two agents
holding that file in one round is the merge case an execution plan exists to prevent, and four
serial rounds would cost three boundaries to buy nothing.

**The launch call is itself a tier lever, checked before Round 1 rather than assumed.** This plan
spans **two** tiers, so per `references/runtime-execution.md` Step 2, a session without an explicit
user opt-in to multi-agent orchestration must **stop and ask** for it, naming that every Round 2 card
resolves its effort off-table without it. The opt-in is per turn and is never carried over from a
previous round.

**Probes are specified in Rounds 1 and 2 and executed in Round 3**, serialised, in an isolated
`git clone --local` at the round's commit — never a worktree, whose `core.symlinks=false` checkout
breaks every `{skill}/references` link here. Four of the seven probes name methods in one module
that four cards write; each of those notes carries the re-confirm instruction, and the reddened
**set difference** against each command's own baseline is what gets recorded, never a raw total.

### Round 1 — `high` (single agent)

- **Agent 1 — Workstream A: the discovery contract and the fan-out** — IMPL-1, IMPL-2 — files:
  `learn-project/SKILL.md`, `references/discovery-record.md` (new),
  `tests/test_project_context_contract.py` (new) — complexity: L — reasoning: high

Round 1 is one agent because both cards write `learn-project/SKILL.md` and IMPL-2 consumes IMPL-1's
record. There is no second workstream that could run beside it without holding a file this one owns.

### Round 2 — `standard` (parallel; after Round 1)

- **Agent 2 — Workstream A: verification, output levels, and the template** — IMPL-3, IMPL-4, IMPL-5
  — requires: Round 1 — files: `learn-project/SKILL.md`, `references/discovery-record.md`,
  `references/claude-md-template.md`, `tests/test_project_context_contract.py` — complexity: L —
  reasoning: standard
- **Agent 3 — Workstream C: the shared quality reference** — IMPL-6 — files:
  `references/quality-feedback-loop.md`, `tests/test_quality_feedback_loop_contract.py` (new),
  `tests/fixtures/skill-behaviour/context-budget.json` — complexity: S — reasoning: standard

The two agents' file lists are disjoint. Agent 2 carries IMPL-5 — a different file from the rest of
its workstream — because the alternative is a third agent holding `tests/test_project_context_contract.py`
concurrently with Agent 2, which is the same merge case one file to the left.

**Agent 3 owns `tests/fixtures/skill-behaviour/context-budget.json` alone.** Agent 2's DoDs forbid
touching it and require `invocation_bytes('learn-project')` to stay below `vault-review`'s 60,292 B
so the `memory` maximum does not move. If Agent 2 finds it would, it stops and reports rather than
editing the fixture.

### Round 3 (sequential) — Integration, IMPL-7, and the probes

- **IMPL-7** — the orchestrator's own card — files: `version.txt`, `CHANGELOG.md`, `CLAUDE.md` —
  complexity: S — reasoning: standard
- Execute all seven specified probes, serialised, each with a byte-for-byte restore verified before
  the next begins. `tools/probe_runner.py` validates all seven — every predicted name resolves under
  `tests/` — and refuses a `payload-absent`, inert, or ambiguous payload before measuring. Where a
  card shipped a pinned sentence with different bytes, **re-specify the payload against the shipped
  file rather than forcing it through**; inventing a matching string is how a vacuous probe ships.
- Re-measure every family with `invocation_bytes()` after both Round 2 agents land, and reconcile
  against `context-budget.json`. Agent 3 owns that record, but the reconciliation is a gate-time
  fact — if the figure moved from what Agent 3 recorded, name the cause in the implementation report.
- Run the full gate block from `CLAUDE.md`, **with the round's new artifacts staged** (`git add`).
  `NamedModelInReportsTests` reads `git ls-files`, so an unstaged implementation report is invisible
  to the content-level gate meant to check it.
- `python3 references/finding_guard.py check --root . --base HEAD` last, with everything staged.

| Round | Agents | Cards | Complexity | Reasoning | Dependencies |
|-------|--------|-------|------------|-----------|--------------|
| 1     | 1 | 2 | L | high | none |
| 2     | 2 | 4 | L | standard | Round 1 |
| 3     | 1 sequential | IMPL-7 + integration + 7 probes | M | standard | Round 2 |

### File ownership, checked pairwise across every round

| File | IMPL-1 (R1) | IMPL-2 (R1) | IMPL-3 (R2) | IMPL-4 (R2) | IMPL-5 (R2) | IMPL-6 (R2) | IMPL-7 (R3) |
|---|---|---|---|---|---|---|---|
| `learn-project/SKILL.md` | owns | owns | owns | owns | — | — | — |
| `references/discovery-record.md` | owns (new) | — | owns | owns | — | — | — |
| `references/claude-md-template.md` | — | — | — | reads | owns | — | — |
| `references/quality-feedback-loop.md` | — | — | — | — | — | owns | — |
| `tests/test_project_context_contract.py` | owns (new) | owns | owns | owns | owns | — | — |
| `tests/test_quality_feedback_loop_contract.py` | — | — | — | — | — | owns (new) | — |
| `tests/fixtures/skill-behaviour/context-budget.json` | — | — | — | — | — | owns | — |
| `version.txt`, `CHANGELOG.md`, `CLAUDE.md` | — | — | — | — | — | — | owns |

Read the table by **agent**, which is what ownership binds: Round 1's four "owns" cells belong to
Agent 1; Round 2's belong to Agent 2 except the `IMPL-6` column, which is Agent 3. **No path is held
by two agents in any round.** IMPL-4 *reads* `references/claude-md-template.md` to cite the sentence
IMPL-5 pins; reading is not ownership, and both cards are in the same agent, so even that is
sequential.

## Handoff
- Source: `docs/audits/operator-findings-20260806-2248.md`
- Scope: `docs/audits/operator-findings-20260806-2248.md#{OP-01,OP-02,OP-03,OP-04,OP-05,OP-06,OP-07,OP-08,OP-09,OP-10}`
- State: `planned`
- Evidence: `caac35b` — `python3 references/finding_guard.py open --root .` lists all ten refs as open and unplanned (216 open in total); guide written against that commit, staged, full suite run with it staged, and checked with `python3 references/finding_guard.py check --root . --base HEAD`; working tree clean at planning time. Byte measurements taken live with `invocation_files()` / `invocation_bytes()`: `extended-code-review` 61,100 B against a 62,000 B `review` ceiling (900 B headroom, the binding constraint on `OP-07`), `learn-project` 39,143 B and `vault-review` 60,292 B against the 66,000 B `memory` ceiling. Target-repository artifact placement measured in a scratch repository with the shipped guard: a `## Findings` table under `docs/audits/` reports `1 findings, 0 cards, 1 open` with a Handoff and `0 findings, 0 cards, 0 open` without one
- Next: `/start-impl docs/impl-guides/operator-findings-20260806-2248-impl-guide-20260806-2330.md` in a **new session**
