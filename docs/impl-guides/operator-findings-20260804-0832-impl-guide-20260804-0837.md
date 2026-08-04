# Implementation Guide — the cycle the toolkit composes but cannot run, and three gaps worth closing

**Source report:** `docs/audits/operator-findings-20260804-0832.md` (OP-01, OP-02)

**Also cited:** `docs/audits/operator-findings-20260803-2345.md` (OP-01), `docs/impl-guides/operator-findings-20260803-2125-impl-guide-20260803-2140-verify-report-20260804-0030.md` (IV-01, IV-02, IV-03, IV-05)

**Generated:** 2026-08-04 08:37
**Severity filter:** `low` — every open ref in scope is triaged; two are proposed rejections, one is blocked on a card in this guide.
**Toolkit version:** 5.9.0
**Base commit:** `9e0db68`

## What this guide delivers

The toolkit gains the one thing nineteen skills never gave it: a way to **run** the cycle they
compose. Today every transition is typed by hand, and this round's own ten open refs are the
evidence — nobody was driving the loop, so it stopped when the operator stopped.

Alongside it, three gaps that the last round's own verification found in the last round's own work,
and the probe machinery the operator watched being re-invented by hand.

The guide's centre of gravity is **not** the pipeline sequence, which is four arrows and obvious.
It is termination. "Until zero" is not reachable by construction: the 2140 round closed thirteen
cards and emitted seven new findings, so a naive loop diverges. Every card below that touches the
orchestrator is really about the bound.

## Scope

| Ref | Severity | This guide |
|---|---|---|
| `docs/audits/operator-findings-20260804-0832.md#OP-01` | ⚠️ med. | **cards** IMPL-1, IMPL-2 |
| `docs/audits/operator-findings-20260804-0832.md#OP-02` | ⚠️ med. | **card** IMPL-3 |
| `docs/audits/operator-findings-20260803-2345.md#OP-01` | ⚠️ med. | **card** IMPL-4 |
| `…-2140-verify-report-20260804-0030.md#IV-01` | ⚠️ med. | **card** IMPL-5 |
| `…-2140-verify-report-20260804-0030.md#IV-02` | 💡 low | **card** IMPL-6 |
| `…-2140-verify-report-20260804-0030.md#IV-03` | 💡 low | **card** IMPL-7 |
| `…-2140-verify-report-20260804-0030.md#IV-05` | 💡 low | **card** IMPL-8 |
| `…-2140-verify-report-20260804-0030.md#IV-04` | 💡 low | **proposed rejection — no card** |
| `…-2026.md#IV-01` | 💡 low | **proposed rejection — no card** (second time proposed) |
| `…-2053.md#IV-01` | ⚠️ med. | **no card — blocked on IMPL-3**, which is what makes closing it legal |

### Triage: the two proposed rejections

`impl-guide` never writes a `## Finding decisions` row itself. These are proposed to the operator in
this conversation; an unconfirmed proposal gets no row and no card, and the ref stays open.

**`…-2140-verify-report-20260804-0030.md#IV-04`** — the implementation report's `Reasoning tier
applied` table has no row for the integration workstream. Its own recommendation is *"in the next
round's implementation report, give the integration workstream its own row"* — a habit, not a change.
A card could only assert that a future artifact contains a row, which is the class
`outcome-review/SKILL.md` documents as a defect of the finding. The artifact it criticises is
immutable, so its literal subject can never change.

> | `docs/impl-guides/operator-findings-20260803-2125-impl-guide-20260803-2140-verify-report-20260804-0030.md#IV-04` | rejected | {operator} | The recommendation is a reporting habit for future rounds, not a change to any artifact. The report it names is committed and immutable, so its missing row can never be added; a card could only assert that some later report contains one. The habit is adopted: this guide's own integration card carries an explicit tier row. | an implementation report again omits a workstream's tier and the omission hides a tier that was actually resolved off-table |

**`…-2026.md#IV-01`** — proposed once already by the 2140 Guide B and never confirmed. Everything it
asked for shipped in `215988a`, the same commit that emitted it, at `CLAUDE.md:255-258`; the report
it criticises is immutable, so the recorded `37` can never become `33`.

> | `docs/impl-guides/operator-findings-20260803-1724-impl-guide-20260803-1741-verify-report-20260803-2026.md#IV-01` | rejected | {operator} | The recommendation shipped in `215988a` — the same commit that emitted the finding — as the standing set-difference rule with its 37→33 reconciliation. The report it names is an immutable committed artifact, so no further change to its subject is possible. | a probe result is recorded again as a raw failure total against a tree with known reds |

### The ref this guide deliberately leaves open

`…-2053.md#IV-01` cannot be rejected — measured: `ERROR: … a rejection closes only work no active
guide plans` — and cannot be verified, because the DoD bullet its remaining card misses names text
inside an immutable report. **IMPL-3 is what makes closing it legal.** It stays open until then, and
that is the mechanism working, not an oversight.

## Boundary

Binding, from both source reports:

- **No skill auto-invokes another.** `CLAUDE.md`'s "skills do not auto-invoke one another" stands.
  The orchestrator emits a plan the *harness* executes.
- **No unbounded loop.** A "until zero" with no stall condition and no round bound is the class
  `CLAUDE.md` warns about.
- **No third closure path.** `verified` and an operator-confirmed decision row remain the only two.
- **The no-override rule is not weakened** — any carve-out is narrower than the rule, operator-
  confirmed, and carries re-derivable evidence.
- **No persisted state** anywhere in this guide: no registry, event log, run history, or probe
  archive. `finding_guard.py open` is the only progress measurement.
- **`CHANGELOG.md` and `version.txt` are out of every card's scope** — one bump commit after.

---

## Workstream A — The cycle orchestrator

### IMPL-1: A skill that emits the cycle as a goal-loop plan instead of running it

**Source:** `docs/audits/operator-findings-20260804-0832.md#OP-01`
**Severity/Priority:** ⚠️ medium
**Workstream:** A — Orchestrator
**Reasoning tier:** high

#### Context

Nineteen skills, and the sequence that turns a review into verified, effect-measured work exists only
in the operator's head. Measured: `grep -rl 'outcome-review' --include=SKILL.md .` returns only
`outcome-review/SKILL.md` itself — no skill sequences it after verification. The one existing seam is
`impl-guide --goal`, which covers a single `implement → verify → re-plan` loop and reaches neither
`outcome-review` nor `redo-code-review`.

`impl-guide/references/goal-loop.md` already holds the procedure, templates and guardrail rationale
for emitting a `/goal` condition string. **Read it before writing anything** — this card extends that
mechanism to the whole cycle; it does not invent a second one.

#### What to do

1. Create `review-cycle/SKILL.md` (name it descriptively; no metaphors) that **emits a goal-loop
   handoff package and invokes no skill itself.** The harness is the invoker; the plan is an
   operator-authored artifact. State that boundary in the skill, with the reason.
2. Define exactly **two pipelines**, named and selectable by argument:
   - **`full`** — `review → impl-guide → start-impl → impl-verify → loop(impl-guide, start-impl,
     impl-verify) → outcome-review → loop(impl-guide, start-impl, impl-verify, outcome-review) →
     redo-code-review → loop(everything) → end`
   - **`delivery`** — `loop(impl-guide, start-impl, impl-verify, outcome-review)` only, entered from
     an existing guide or report.
   The `full` pipeline's first step takes whichever review skill the operator names; do not hardcode
   `extended-code-review`.
3. **Define termination, and treat this as the card's real deliverable.** Each loop iteration
   measures `python3 references/finding_guard.py open --root .`. Required elements:
   - **the progress measure** — the open count and the open *set*, not just the count, because a
     round that closes three and emits three is not progress;
   - **a stall condition** — K consecutive iterations with no ref leaving the open set ends the loop
     and reports, rather than iterating on a set that will not move;
   - **a round bound** — a hard maximum, stated, after which the loop stops and reports regardless;
   - **a severity floor** — an optional argument so a cycle can legitimately target "no medium or
     above" instead of literal zero, which is what makes the loop reachable at all;
   - **why zero is not the default terminator**: state the measured case — the 2140 round closed 13
     cards and emitted 7 new findings.
4. **Name every operator gate.** The loop stops and asks, never decides, for: a proposed rejection, a
   version bump, a scope change, and any card the guide marks as needing a decision. A gate that the
   loop passes silently is the failure mode this skill would otherwise introduce at scale.
5. **State the cost.** One `full` cycle is the most expensive thing in the toolkit. Give the operator
   a number to reason about — a per-iteration agent count and the bound's multiple — and require an
   explicit opt-in for `full`.
6. Carry the standard skill obligations: the repo-language policy, `references/version-display.md`
   **naming its display target on the citation** (`tests/test_skill_behaviour.py` sweeps every
   `SKILL.md` that cites it), and the untrusted-content boundary if the skill reads report text.
7. Create the `review-cycle/references -> ../references` symlink and run `./install.sh`.

#### Scope
- Files: `review-cycle/SKILL.md` (new), `review-cycle/references` (new symlink)
- New files: the skill directory
- Dependencies: read `impl-guide/references/goal-loop.md` first

#### Definition of Done
- [ ] The skill emits a plan and **invokes no other skill** — grep the file for an invocation of
      `impl-guide`/`start-impl`/`impl-verify` as an action rather than as a named step in emitted text
- [ ] Both pipelines are named and their steps enumerated; `full` reaches `redo-code-review` and
      `delivery` does not
- [ ] The termination contract carries all five elements of step 3, each stated, not implied
- [ ] The measured non-convergence case (13 closed, 7 emitted) appears as the reason zero is not the
      default terminator
- [ ] Every operator gate is enumerated and the skill says the loop stops rather than decides
- [ ] `review-cycle/references` resolves and `./install.sh` is idempotent afterwards
- [ ] `python3 tools/skill_payload_budget.py` exits 0 with no new exemption
- [ ] Full Python suite green; ruff green

#### Edge cases
- A runtime with no goal loop at all: the skill still emits the plan as a readable artifact the
  operator drives by hand. Do not make the goal loop a precondition for the skill being useful.
- A cycle entered mid-flight (a guide already exists): `delivery` must accept that entry point
  without re-running a review.
- `redo-code-review`'s own instruction says it MUST analyze code from scratch and not rely on session
  context. A loop that feeds it the previous round's context breaks that skill's contract — the plan
  must hand it a fresh invocation, and say so.

#### Test scenarios
- **Unit:** IMPL-2's assertions over the new skill.
- **Integration:** full suite; payload budget; the skill-count and symlink contract tests.

#### Dependencies
- Blocked by: none
- Blocks: IMPL-2

---

### IMPL-2: Wire the twentieth skill into the fixtures that already sweep all of them

**Source:** `docs/audits/operator-findings-20260804-0832.md#OP-01`
**Severity/Priority:** ⚠️ medium
**Workstream:** A — Orchestrator
**Reasoning tier:** high

#### Context

Adding a skill is not a one-file change here. `tests/fixtures/skill-behaviour/families.json` assigns
every skill to a family or to `unassigned` with a reason; `routing-briefs.json` sweeps **every** skill
against every brief; `context-budget.json` records per-family maxima. The 19th skill,
`outcome-review`, is the worked precedent — read what `IMPL-5`/`IMPL-6` did for it in
`docs/impl-guides/operator-findings-20260803-1724-impl-guide-20260803-1741-impl-report-20260803-2009.md`.

This card is `high`, not mechanical, for one reason: **the routing sweep thresholds on a ratio to the
winner**, so a new description can push score-unchanged skills over 0.5 without any of their scores
moving. `CLAUDE.md` records the measured case — `outcome-review` keeping the word "fix" compressed one
brief's top score from 1.0 to 0.567 and pulled four unrelated skills over threshold. The fix is a
named `allowances` entry per skill, **never a threshold change**, and the first question about any new
claimant is whether it is a real overlap or just this compression.

#### What to do

1. Register the new skill in `families.json` — either in a family with its `evidence_skills` and
   `gaps`, or in `unassigned` **with a written reason**, as `kickstart` and `learn-project` are. Argue
   the choice: an orchestrator that emits no finding rows may genuinely belong in neither family.
2. Add routing coverage in `routing-briefs.json` following the `outcome-review` precedent: a direct
   brief, an optional Polish brief, and a paraphrase brief that deliberately avoids the skill's own
   description vocabulary.
3. **Re-measure the whole sweep and record what moved.** Any pre-existing brief whose ratios shift
   purely through document-frequency change gets a re-recorded note and, where a score-unchanged skill
   crosses threshold, a **named allowance with its reason** — not a threshold change, not a reworded
   brief. Distinguish a real overlap from ratio compression and say which each one is.
4. Update the skill-count expectations wherever the suite pins 19, and re-measure the context budget
   only if the new skill's family maximum actually moved — otherwise leave `context-budget.json` to
   the integration card, which owns the single re-record.

#### Scope
- Files: `tests/fixtures/skill-behaviour/families.json`, `tests/fixtures/skill-behaviour/routing-briefs.json`, `tests/test_skill_behaviour.py` (only if it pins a count)
- New files: none
- Dependencies: IMPL-1's skill must exist first

#### Definition of Done
- [ ] The new skill appears in `families.json`, in a family or in `unassigned` with a written reason
- [ ] Three routing briefs exist for it and it wins its own direct brief
- [ ] Every brief whose ratios moved is re-recorded with the reason; every new claimant is either a
      named allowance with a reason, or a recorded `known_limit` — **the claim threshold is unchanged**
- [ ] `grep -c 0.5 tests/fixtures/skill-behaviour/routing-briefs.json` is unchanged from `9e0db68`, or
      the change is explained and is not a threshold move
- [ ] Every place the suite counts skills reads 20, and the symlink contract test covers the new
      directory
- [ ] Full suite green; ruff green

#### Edge cases
- If the new description legitimately collides with `merge-reviews` or `open-threads` — both also
  operate over the graph — that is a real overlap, not compression. Say so and allow it explicitly.
- Do not run the symlink contract test from inside a worktree: `core.symlinks=false` materializes
  every `{skill}/references` link as a 13-byte file and the test fails 19 times for the wrong reason.

#### Test scenarios
- **Unit:** the routing sweep, the family accounting, the symlink contract.
- **Integration:** full suite; `python3 tools/skill_payload_budget.py`.

#### Dependencies
- Blocked by: IMPL-1
- Blocks: IMPL-9

---

## Workstream B — The lifecycle gaps

### IMPL-3: A finding whose planned work landed but cannot converge needs a legal closure

**Source:** `docs/audits/operator-findings-20260804-0832.md#OP-02`
**Severity/Priority:** ⚠️ medium
**Workstream:** B — Lifecycle
**Reasoning tier:** high

#### Context

Measured live, in the conversation that produced this guide:

```
ERROR: docs/audits/operator-decisions-20260804-0832.md: decision on …-2053.md#IV-01 conflicts
with …-2140.md#IMPL-1, …-2140.md#IMPL-4; a rejection closes only work no active guide plans
```

The ref cannot be rejected because a guide planned it, and cannot be verified because the DoD bullet
its remaining card misses names text in a committed, immutable report. It is permanently open through
no defect in the code. This is the shape the `## Expected effects` presence gate was invented to
avoid — an unconditional rule that deadlocks with no legal repair — reappearing in the closure
vocabulary instead of the parser.

#### What to do

1. **Do not weaken the no-override rule.** It is the only thing between the escape hatch and silent
   work-dropping, and the measured refusal above is it working correctly.
2. Name the second case precisely: an operator closing a ref whose planned work **already landed**
   and whose remaining card **cannot legally reach `verified`**. Both halves are required; either
   alone re-opens the hole the rule closes.
3. Give it an admissible form that carries its own evidence. The strong candidate: the row must cite
   the `verified` outcome already recorded for the finding's substantive card, and name the specific
   card that cannot converge and why. Then a later reader re-derives the closure instead of trusting
   it. Whether this is a second decision word or `rejected` plus a mandatory evidence cell is your
   call — argue it, and respect the boundary that no third closure *path* is created.
4. Implement the check in `_parse_decisions`, in the same error channel as every other lifecycle
   error, and update `references/review-lifecycle.md` so its enforcement split stays accurate — the
   split IMPL-2 of the 2140 round just made honest.
5. Extend `tests/test_finding_guard.py`: the new shape closes the finding; the same shape **without**
   the cited `verified` outcome is refused; and the plain no-override rule still refuses a rejection
   of work a guide plans with no such evidence.

#### Scope
- Files: `references/review-lifecycle.md`, `references/finding_guard.py`, `tests/test_finding_guard.py`
- New files: none
- Dependencies: shares `references/review-lifecycle.md` with IMPL-4 — land in one agent, in order

#### Definition of Done
- [ ] The no-override rule still refuses a rejection of planned work that carries no convergence
      evidence — asserted, not assumed
- [ ] The new form closes `…-2053.md#IV-01` specifically: write the row, run
      `python3 references/finding_guard.py check --root . --base HEAD`, and confirm `open` no longer
      lists it. **This is the card's own expected effect and its value at emission is `verification
      open`**
- [ ] `references/review-lifecycle.md`'s enforcement split names which half of the new rule the
      checker reads and which is the author's — the 2140 round's own lesson
- [ ] **Two-sided revert probe, specified byte-exactly for the integrator:** removing the carve-out
      refuses a legitimate closure, **and** removing its evidence requirement accepts an illegitimate
      one. One side alone leaves half the invariant untested
- [ ] Branch coverage of `references/finding_guard.py` stays at or above 82
- [ ] `references/review-lifecycle.md`'s byte delta measured against the `review` family's headroom
      (1,921 B at `9e0db68`); if it would breach, **stop and report**
- [ ] `mypy` strict green; full suite green; ruff green

#### Edge cases
- A finding with three cards where two are `verified` and one cannot converge: the rule is about the
  *substantive* card being verified, not about a count. Say which card the evidence must cite.
- A card that *could* converge but simply has not been re-verified yet must **not** qualify — that is
  ordinary open work, and admitting it would turn the carve-out into a general escape hatch.
- Do not let the carve-out apply to a finding no card ever addressed; that is the plain rejection path
  and it already works.

#### Test scenarios
- **Unit:** the accepted shape, the shape missing its evidence, the unchanged plain refusal.
- **Integration:** `check --root . --base HEAD` on the live tree; the open set re-derived.

#### Dependencies
- Blocked by: none
- Blocks: IMPL-4, IMPL-9

---

### IMPL-4: A probe gets a declared spec, a validating runner, and a recorded home

**Source:** `docs/audits/operator-findings-20260803-2345.md#OP-01`
**Severity/Priority:** ⚠️ medium
**Workstream:** B — Lifecycle
**Reasoning tier:** high

#### Context

Measured: `grep -rln 'probesSpecified\|probe spec\|revert probe' --include=SKILL.md . references/`
returns nothing; `grep -c probe start-impl/SKILL.md impl-verify/SKILL.md impl-guide/SKILL.md` returns
`0`, `0`, `0`. The only text naming a revert probe at all is `references/review-lifecycle.md:135`,
and it defines the admissible *form of an expected effect*, not a spec, a runner, or a result home.
`## Integrator probe execution` is a literal heading in three committed reports and in no skill.

The 2140 round's measured cost: of 18 probes, two specs were not executable as written (one carried a
trailing prose paragraph inside its payload; one described code its author had since revised), and
four more were reported unexecutable by the integrator's hand-written driver because its
instruction-line regex was case-sensitive. Six of eighteen turned on the driver rather than on the
invariant. And `PROBE-7A` was **vacuous** — green before the fix and after — caught by the adversarial
audit, not by execution, because nothing validates a payload against the artifact before it runs.

#### What to do

1. **The spec.** Declare a probe's shape where the sibling rubric already lives —
   `references/review-lifecycle.md`'s `## Expected effects` owns observable / read-how / value, and a
   probe spec is that same family, not a third home. Minimum fields: the target path, a byte-exact
   payload (delete, or old→new), the command, and the predicted reddened set. No prose inside the
   payload — that is one of the two measured failures.
2. **The runner.** A small tool (`tools/` is the existing home for repo-facing tooling) that
   **validates the payload against the current artifact before measuring** and refuses a stale or
   malformed one the way `finding_guard.py` refuses a malformed lifecycle row. That validation is the
   half that would have caught both unexecutable specs *and* made the case-sensitive-driver misses
   impossible. It must restore from a snapshot of the **working tree**, not from `HEAD` — the round
   is uncommitted while probes run — and verify the restore byte-for-byte.
3. **Catch the vacuous probe.** The runner must be able to tell "this probe changed nothing the
   assertion reads" from "this probe is expected to stay green". A probe predicting an empty reddened
   set is legitimate (`PROBE-7A` was meant to be one); a probe whose payload leaves the file
   byte-identical, or whose mutation does not alter what the named assertion matches, is not. Design
   the distinction and state it — this is the gap the revert probe itself cannot close.
4. **The recorded home.** Give the result a place in the templates rather than an invented heading:
   `start-impl`'s implementation-report and `impl-verify`'s verification-report templates already
   carry per-card outcome-plus-evidence rows. A probe result is that shape one level down. Retire
   `## Integrator probe execution` as an ad-hoc heading by giving it a real one.
5. Keep the whole thing **stateless**: validate at run time, write nothing that outlives the run. No
   probe archive, no registry.

#### Scope
- Files: `references/review-lifecycle.md`, `tools/` (new runner), `tests/` (its tests), `start-impl/SKILL.md`, `impl-verify/SKILL.md`
- New files: the runner and its test module
- Dependencies: shares `references/review-lifecycle.md` with IMPL-3 — land after it

#### Definition of Done
- [ ] A probe spec shape is declared in exactly one place, with byte-exact payload and predicted set
- [ ] The runner **refuses a payload not present verbatim in the target** and says so, before running
      anything — assert it against a deliberately stale payload
- [ ] The runner refuses or flags a payload that leaves the file byte-identical
- [ ] Restore is from a working-tree snapshot and is verified byte-for-byte; assert that a probe run
      leaves the tree unchanged
- [ ] **Replay the 2140 round's two unexecutable specs as fixtures** — the one with trailing prose and
      the one describing revised code — and assert the runner rejects both with a named reason. Their
      exact text is in `docs/impl-guides/…-2140-impl-report-20260803-2345.md`. A fixture invented
      instead of taken from the measured failures is the vacuous-guard class this card exists to close
- [ ] Both delivery templates name where a probe result is recorded; `grep -c probe` on them is ≥ 1
      where it was `0`
- [ ] `python3 -m coverage report --include='tools/*' --fail-under=47` still passes
- [ ] Every new non-test file has its floor entry if the coverage checker requires one
- [ ] Full suite green; ruff, mypy green

#### Edge cases
- A probe whose command is not the full suite (a scoped module run) must still report a set difference
  against **that command's** baseline, not the suite's — the 2140 ledger has one such row (`ran=94`).
- A tree with known red tests: the recorded result is the **set difference**, never the raw total.
  `CLAUDE.md` already carries this rule with its 37→33 case; cite it, do not restate it.
- Do not make the runner a required step for a card that specifies no probe. Most cards do not.

#### Test scenarios
- **Unit:** payload-not-found, payload-is-a-no-op, stale-payload, restore-verification, set difference.
- **Integration:** re-run one real probe from the 2140 ledger end to end and match its recorded set.

#### Dependencies
- Blocked by: IMPL-3
- Blocks: IMPL-9

---

## Workstream C — Guards over the last round's own additions

### IMPL-5: The launch-call enumeration is guarded, not just its obligation

**Source:** `docs/impl-guides/operator-findings-20260803-2125-impl-guide-20260803-2140-verify-report-20260804-0030.md#IV-01`
**Severity/Priority:** ⚠️ medium
**Workstream:** C — Guards
**Reasoning tier:** standard

#### Context

The 2140 round's headline addition — the sentence at `references/runtime-execution.md:20-22` naming
`Agent` and `Workflow` with their real parameter sets, the only place `Workflow` appears and `OP-02`'s
own measured observable — is unguarded. Measured by the verifier: deleting it drops
`grep -c Workflow` from `1` to `0` and leaves the suite at 247/247 green. Invariant C guards the
*obligation* to enumerate, not the enumeration, so an editorial pass silently restores the exact state
`OP-02` measured.

#### What to do

1. Add a structural half to `test_step_one_detects_a_tier_lever_per_launch_call`: assert Step 1 names
   **at least two** distinct launch calls, and that at least one is recorded as carrying **no**
   `effort` parameter.
2. Derive both from the section's own body. **Do not pin the host-specific call names** — the round
   rightly declined to, and a pinned vendor name is a guard that rots.
3. Normalize with `" ".join(text.split())` before matching, as the file's other assertions do.

#### Scope
- Files: `tests/test_lightweight_contract.py`
- New files: none
- Dependencies: none

#### Definition of Done
- [ ] The assertion counts launch calls structurally rather than matching a fixed phrase
- [ ] No host-specific call name is pinned — grep the new assertion for `Workflow` and `Agent`
- [ ] **Revert probe, specified for the integrator:** deleting the enumeration sentence reddens the
      assertion by name. Its value at emission is 247/247 green
- [ ] The needle is whitespace-normalized
- [ ] Full suite green; ruff green

#### Edge cases
- A future runtime exposing exactly one launch call would make "at least two" false. Guard the *shape*
  the adapter requires — that each named call records whether it carries `effort` — rather than a
  count that a legitimate future runtime falsifies. If you keep a count, say why it is safe.

#### Test scenarios
- **Unit:** the extended assertion; the deletion probe specified, not run.
- **Integration:** full suite.

#### Dependencies
- Blocked by: none
- Blocks: IMPL-9

---

### IMPL-6: The escalation clause and the ladder must not answer the same question differently

**Source:** `docs/impl-guides/operator-findings-20260803-2125-impl-guide-20260803-2140-verify-report-20260804-0030.md#IV-02`
**Severity/Priority:** 💡 low
**Workstream:** C — Guards
**Reasoning tier:** standard

#### Context

`references/runtime-execution.md:93-95` says a failed card's step is the **next tier** while one
exists. `:131-134` says a prior `failed` outcome buys the within-row alternative "for the re-attempt
alone" — including in the `standard` row. So a failed `standard` card has two different answers, and
the `standard`-row half of the clause has no reachable case at all. Nothing tests either reading.

#### What to do

1. Scope the clause to the row where the ladder's step *is* within-row: a prior `failed` outcome buys
   the within-row alternative **at `high`**, where no further tier exists. Below `high`, the ladder's
   tier step is the re-attempt.
2. Extend `test_a_failed_card_escalates_one_step_and_the_report_records_it` with the scoping clause so
   the two rules cannot drift apart again.
3. Change nothing else about the ladder or the calibration table.

#### Scope
- Files: `references/runtime-execution.md`, `tests/test_lightweight_contract.py`
- New files: none
- Dependencies: shares `tests/test_lightweight_contract.py` with IMPL-5, IMPL-7, IMPL-8 — one agent

#### Definition of Done
- [ ] The two passages give one answer for a failed `standard` card; quote both in the implementation
      report
- [ ] The extended assertion covers the scoping clause
- [ ] **Revert probe specified:** removing the scoping clause reddens the assertion by name
- [ ] No vendor model name added outside `## Advisory calibration (measured …)`
- [ ] Full suite green; ruff green

#### Edge cases
- The `economy` row has a within-row alternative too. Decide explicitly whether the same scoping
  applies there and say which — leaving it ambiguous reproduces this finding one row down.

#### Test scenarios
- **Unit:** the extended ladder assertion.
- **Integration:** full suite.

#### Dependencies
- Blocked by: IMPL-5
- Blocks: IMPL-9

---

### IMPL-7: The round-announcement obligation gets a guard

**Source:** `docs/impl-guides/operator-findings-20260803-2125-impl-guide-20260803-2140-verify-report-20260804-0030.md#IV-03`
**Severity/Priority:** 💡 low
**Workstream:** C — Guards
**Reasoning tier:** standard

#### Context

The operator-directed round-announcement obligation (`start-impl/SKILL.md:78-81`) and the
round-boundary progress clause (`:228`) landed outside any card and nothing guards either: deleting
them leaves 247/247 green. They carry +340 B on the delivery family's mandatory path — 93% of the
367 B of headroom whose disappearance justified re-flooring that family's ceiling. An unguarded
addition paying a measured budget cost is the weakest possible combination.

#### What to do

1. Add one assertion in `tests/test_lightweight_contract.py` that `start-impl/SKILL.md` states the
   round's place before launching — cards done of total, round N of M, this round's card IDs — and
   reprints the progress line at every round boundary.
2. Derive the needle from the section body, normalized, as the round's other new assertions do.

#### Scope
- Files: `tests/test_lightweight_contract.py`
- New files: none
- Dependencies: shares the file with IMPL-5, IMPL-6, IMPL-8

#### Definition of Done
- [ ] One assertion covers both halves — the pre-launch announcement and the round-boundary reprint
- [ ] **Revert probe specified for each half separately.** A single probe covering both cannot show
      that either half alone is guarded
- [ ] The needle is whitespace-normalized and anchored on the section, not a line number
- [ ] Full suite green; ruff green

#### Edge cases
- Do not pin the exact progress-line format; the skill shows an example and a pinned example blocks
  legitimate editing. Pin that the obligation is stated, not how the line is punctuated.

#### Test scenarios
- **Unit:** the new assertion; two deletion probes specified.
- **Integration:** full suite.

#### Dependencies
- Blocked by: IMPL-6
- Blocks: IMPL-9

---

### IMPL-8: Two rules added to make citations resolve are themselves guarded

**Source:** `docs/impl-guides/operator-findings-20260803-2125-impl-guide-20260803-2140-verify-report-20260804-0030.md#IV-05`
**Severity/Priority:** 💡 low
**Workstream:** C — Guards
**Reasoning tier:** standard

#### Context

Two rules the 2140 round added specifically to close dangling-citation gaps are unguarded:
`references/runtime-execution.md:240-242` (the verification-report record line, the text that makes
`impl-verify:162`'s citation resolve) and `start-impl/SKILL.md:217-218` (the failed-vs-impossible
ladder line). Deleting either leaves 247/247 green. The *heading* above the first is guarded —
reverting it reddens two tests — so the gap is precisely the list item, and deleting it restores
exactly the dangling attribution `IMPL-8` of that round was written to prevent.

#### What to do

1. Extend `test_the_report_records_both_coordinates_and_which_was_inherited` to assert the record
   section names the verification report's own line.
2. Add the failed-vs-impossible distinction to the `start-impl` assertions that already read that file.
3. Both needles normalized, both derived from section bodies.

#### Scope
- Files: `tests/test_lightweight_contract.py`
- New files: none
- Dependencies: shares the file with IMPL-5, IMPL-6, IMPL-7

#### Definition of Done
- [ ] Deleting the adapter's verification-report record line reddens a named test — **probe specified**
- [ ] Deleting `start-impl`'s failed-vs-impossible line reddens a named test — **probe specified**
- [ ] Neither assertion pins prose beyond what identifies the rule
- [ ] Full suite green; ruff green

#### Edge cases
- The record heading is already guarded; do not duplicate that assertion. The gap is the list item
  under it, and a guard on the heading passes on a file whose list is empty.

#### Test scenarios
- **Unit:** both extended assertions.
- **Integration:** full suite.

#### Dependencies
- Blocked by: IMPL-7
- Blocks: IMPL-9

---

## Workstream D — Integration

### IMPL-9: Round integration

**Source:** `docs/audits/operator-findings-20260804-0832.md#OP-01`
**Severity/Priority:** 💡 low
**Workstream:** D — Integration
**Reasoning tier:** standard

#### Context

This round adds a skill, changes the lifecycle contract, adds a tool, and grows three files on the
delivery family's mandatory path. `CLAUDE.md` schedules a **single** context-budget re-record after
every `SKILL.md` edit has landed. Measured headroom at `9e0db68`: delivery 78,000 B ceiling against
70,633 B — 7,367 B, freshly re-floored last round; review 56,000 against 54,079 — 1,921 B, which is
the tighter one and the one IMPL-3 and IMPL-4 both spend.

#### What to do

1. Re-measure every family with the suite's own `invocation_bytes()`. Never a hand estimate.
2. Re-record `tests/fixtures/skill-behaviour/context-budget.json` **only if a figure moved**, and
   extend the moved family's rationale. Raise no ceiling without a measured breach and the recorded
   `headroom_rule`.
3. Run the full gate block from `CLAUDE.md`, nothing skipped, and **state the Node block's status
   either way** — the 2140 round's Guide B lost a card to exactly this omission.
4. Execute every probe this guide's cards specified, serially, restoring between each, and record the
   exact reddened **set difference** for every one. **The probe belongs to the integrator.** Where
   IMPL-4's runner is available, use it — this round is its first real use.
5. Write `CLAUDE.md`: the twentieth skill in the skill map and the count, the cycle orchestrator's
   no-auto-invoke boundary, the closure carve-out from IMPL-3, and the probe spec/runner from IMPL-4.
6. Confirm `CHANGELOG.md` and `version.txt` are untouched by every card.

#### Scope
- Files: `tests/fixtures/skill-behaviour/context-budget.json`, `CLAUDE.md`
- New files: none
- Dependencies: every other card

#### Definition of Done
- [ ] All five family maxima re-measured live; `context-budget.json` re-recorded exactly once, or left
      untouched with the measurement showing nothing moved
- [ ] `python3 references/finding_guard.py check --root . --base HEAD` passes
- [ ] `python3 tools/skill_payload_budget.py` exits 0, no new exemption
- [ ] **The Node block's status is stated in the implementation report**, with the reason if it was
      not required
- [ ] Every card's probes executed by the integrator with their exact reddened sets recorded; any
      probe that failed to match its prediction reported rather than rounded
- [ ] `CLAUDE.md` records all four facts in step 5
- [ ] The implementation report's `Reasoning tier applied` table has a row for **this** workstream —
      the 2140 round's `IV-04`, adopted as a habit rather than carded
- [ ] `CHANGELOG.md` and `version.txt` untouched
- [ ] Full gate block green

#### Edge cases
- If IMPL-3 or IMPL-4 breached the `review` family's 1,921 B, the round stopped and reported at that
  card; do not silently absorb it here by raising a ceiling.
- The twentieth skill may become its family's maximum. Re-measure rather than assuming `start-impl`
  still is.

#### Test scenarios
- **Unit:** `ContextCostTests`, `tests/test_skill_payload_budget.py`.
- **Integration:** the complete gate block, in order, from a clean tree.

#### Dependencies
- Blocked by: IMPL-1..IMPL-8
- Blocks: nothing

---

## New Patterns This Guide Introduces

| Pattern | Created by | Location | Used by |
|---------|-----------|----------|---------|
| Cycle orchestration by emitted plan — a skill that sequences skills without invoking them | IMPL-1 | `review-cycle/SKILL.md` | the goal loop; every future multi-skill workflow |
| Loop termination by open-set delta plus a stall condition and a round bound | IMPL-1 | `review-cycle/SKILL.md` | any future autonomous loop in this toolkit |
| Convergence-evidenced closure — a decision row that must cite the `verified` outcome it rests on | IMPL-3 | `references/review-lifecycle.md`, `references/finding_guard.py` | every future deadlocked ref |
| Probe spec + validating runner — a payload checked against the artifact before it is measured | IMPL-4 | `references/review-lifecycle.md`, `tools/` | every round's integrator |

---

## Execution plan

Runtime and workspace mode: resolved at execution time per `references/runtime-execution.md`.
**Worktree isolation is not used** — a `core.symlinks=false` checkout materializes every
`{skill}/references` symlink as a 13-byte file and reddens the symlink contract, now 20 times.

Rounds are composed by tier, cheapest first, then split by file ownership. Round 1 runs two
workstreams in parallel on disjoint file sets: the new skill lives entirely under `review-cycle/` plus
two fixtures, while the lifecycle work stays in `references/` and `tests/`. IMPL-1 and IMPL-2 are one
agent on purpose — a tree carrying a twentieth skill with no `families.json` entry is red between
them, so splitting them across agents would hand a red tree to a concurrent workstream.

### Round 1 — `high` (two agents, parallel)
- **Agent 1 — Workstream A: Orchestrator** — IMPL-1, IMPL-2 (in that order) — files:
  `review-cycle/SKILL.md`, `review-cycle/references`, `tests/fixtures/skill-behaviour/families.json`,
  `tests/fixtures/skill-behaviour/routing-briefs.json` — complexity: L — reasoning: high
- **Agent 2 — Workstream B: Lifecycle** — IMPL-3, IMPL-4 (in that order) — files:
  `references/review-lifecycle.md`, `references/finding_guard.py`, `tests/test_finding_guard.py`,
  `tools/*` (new), `start-impl/SKILL.md`, `impl-verify/SKILL.md` — complexity: L — reasoning: high

### Round 2 — `standard` (single agent; after Round 1)
- **Agent 3 — Workstream C: Guards** — IMPL-5, IMPL-6, IMPL-7, IMPL-8 (in that order) — files:
  `tests/test_lightweight_contract.py`, `references/runtime-execution.md` — complexity: M —
  reasoning: standard

### Round 3 — `standard` (single agent; after Round 2)
- **Agent 4 — Workstream D: Integration** — IMPL-9 — files:
  `tests/fixtures/skill-behaviour/context-budget.json`, `CLAUDE.md` — complexity: M —
  reasoning: standard

### Round 4 (sequential) — Verification handoff
- Full gate block, then `/impl-verify` on this guide in a fresh session.

Every round is single-tier; no round keeps a mixed bundle, so no uplift line is owed.

| Round | Agents | Cards | Complexity | Reasoning | Dependencies |
|-------|--------|-------|------------|-----------|--------------|
| 1 | 2 | IMPL-1..4 | L | high | none |
| 2 | 1 | IMPL-5..8 | M | standard | Round 1 |
| 3 | 1 | IMPL-9 | M | standard | Round 2 |
| 4 | 1 sequential | verification handoff | S | standard | Round 3 |

## Handoff
- Source: `docs/audits/operator-findings-20260804-0832.md`
- Scope: `docs/audits/operator-findings-20260804-0832.md#OP-01`, `docs/audits/operator-findings-20260804-0832.md#OP-02`, `docs/audits/operator-findings-20260803-2345.md#OP-01`, `docs/impl-guides/operator-findings-20260803-2125-impl-guide-20260803-2140-verify-report-20260804-0030.md#IV-01`, `docs/impl-guides/operator-findings-20260803-2125-impl-guide-20260803-2140-verify-report-20260804-0030.md#IV-02`, `docs/impl-guides/operator-findings-20260803-2125-impl-guide-20260803-2140-verify-report-20260804-0030.md#IV-03`, `docs/impl-guides/operator-findings-20260803-2125-impl-guide-20260803-2140-verify-report-20260804-0030.md#IV-05`
- State: `planned`
- Evidence: `uncommitted; base 9e0db68; OP-02 measured live (the checker refused the directed rejection); two rejections proposed and unconfirmed, so IV-04 and …-2026.md#IV-01 stay open; baseline Ran 247 tests ... OK`
- Next: `/start-impl docs/impl-guides/operator-findings-20260804-0832-impl-guide-20260804-0837.md`
