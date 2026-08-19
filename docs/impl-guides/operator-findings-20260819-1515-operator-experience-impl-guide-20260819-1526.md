# Implementation guide — the operator-facing surface, shared memory, and the flow's ROI

**Toolkit version:** 9.0.0
**Source:** `docs/audits/operator-findings-20260819-1515-operator-experience.md`
**Generated:** 2026-08-19 15:26:00
**Severity filter:** low
**Start profile:** default
**Goal doc:** `docs/impl-guides/operator-findings-20260819-1515-operator-experience-impl-guide-20260819-1526-goal.md`
**First guide:** `docs/impl-guides/operator-findings-20260819-1515-operator-experience-impl-guide-20260819-1526.md`
**Parent cycle:** none — standalone goal

29 cards from 28 findings. `IMPL-01` … `IMPL-28` map one-to-one onto `OP-01` … `OP-28`; `IMPL-29`
is the batched fixture and inventory integration every new skill owes, held to the end deliberately
so the routing corpus is re-measured **once** instead of seven times.

## Triage notes

Every finding at or above the `low` filter became a card. No rejection and no `landed` row is
proposed: each finding's observable was run at emission and each still reads as the gap
(`## Expected effects` of the source report carries the values). No `## Finding decisions` row is
written by this guide.

**Subject recurrence (Step 1.7).** Counted before carding, one line per prior cycle that named the
same subject:

- `OP-25` (an aged finding has no state) — two prior cycles. The round that added `Emitted` and
  `Severity` columns to `finding_guard.py open` recorded the subject and deliberately declined to
  card it ("an age- or severity-based auto-close still needs its own measured failure, and this is
  the display that would make one visible"); it changed the tool and its tests, so it does not count
  toward the report-only arm. The 2026-08-19 hand triage
  (`docs/audits/operator-decisions-20260819-0940-delivery-chain-backlog.md`) closed 46 refs and
  emitted no finding about the subject. Neither cycle emitted a fresh finding about it, so the
  two-fresh-findings arm does not fire, and the two are not consecutive report-only cycles.
- `OP-28` (the payload target) — one prior cycle: the round that produced CLAUDE.md's
  trimming-versus-re-flooring ranking. It decided which answer to give for one file, not whether the
  target itself still fits the family.
- `OP-02`, `OP-14`, `OP-19` — one prior emission each, in the two adjacent reports of 2026-08-19
  (`#OP-10`/`#OP-11`, `#OP-15`, and the session-learnings pair). All three are still `unplanned`;
  none consumed a delivery cycle.
- Every other subject: zero prior cycles.

No arm of the recurrence gate fires. The count is recorded here so the next round can add to it
rather than re-deriving it.

## New skill integration checklist — read once, applied by every card that creates a skill

Seven cards create a skill directory (`IMPL-05`, `IMPL-07`, `IMPL-11`, `IMPL-13`, `IMPL-15`,
`IMPL-17`, `IMPL-21`). Each of them owns items 1–4 for its own directory and **must not touch
anything in items 5–8** — those belong to `IMPL-29`, once, for all seven.

1. `{skill}/SKILL.md` with YAML frontmatter carrying `name:` and `description:`; `name:` equals the
   directory name, as all 20 existing skills do.
2. The tracked symlink `{skill}/references -> ../references` (`ln -s ../references {skill}/references`);
   `install.sh` is glob-driven and needs no edit.
3. Exactly one citation of `references/version-display.md`, whose paragraph names this skill's own
   display target — both halves are swept by `tests/test_skill_behaviour.py`.
4. Any new `references/*.md` the skill adds must be cited by an active instruction, and every
   literal reference it names must exist.
5. `tests/fixtures/skill-behaviour/families.json` — family membership or `unassigned`, plus a
   `gaps` reason when it is not an evidence skill and a `routing_gaps` reason when it wins no brief.
6. `tests/fixtures/skill-behaviour/routing-briefs.json` — at least one brief per new skill, then the
   whole `measured` block re-derived **once**, including every existing `known_limit` measurement:
   a new description changes each shared token's document frequency, so ratios move on arithmetic
   alone for briefs nobody edited.
7. `tests/fixtures/skill-behaviour/context-budget.json` — only if a new skill becomes its family's
   maximum. `delivery` has 34 B of headroom and its maximum is asserted as a Python literal, so a
   delivery-family newcomer that outweighs `review-cycle` also needs a test edit and a remeasurement
   history entry whose component arithmetic sums.
8. `README.md` `## Skills`, `AGENTS.md` `## Skills`, `CLAUDE.md` `## Skill map` — region-scoped; a
   mention elsewhere in the file does not count.

**Staging.** Every class-wide sweep enumerates its subjects with `git ls-files`, so `git add` the
new directory **before** running any gate; an unstaged `SKILL.md` is invisible to them and a defect
inside it ships uncaught.

**Naming.** All seven directory names below are provisional. `IMPL-10` produces the naming proposal
that may rename them, and renaming is a separate operator-gated act — no card here renames anything.

## Card index

| Card | Finding | Subject |
|---|---|---|
| IMPL-01 | OP-01 | continuation route for an attempted guide with no Goal tuple |
| IMPL-02 | OP-02 | name the no-history dispatch where the orchestrator reads it |
| IMPL-03 | OP-03 | parent-run branch on both leaf terminal instructions |
| IMPL-04 | OP-04 | mid-flight continuation without a named path |
| IMPL-05 | OP-05 | `operator-brief` — the specification-authoring skill |
| IMPL-06 | OP-06 | one owner for the source-report contract |
| IMPL-07 | OP-07 | `toolkit-help` — documentation and answers |
| IMPL-08 | OP-08 | finding-class glossary in the lifecycle contract |
| IMPL-09 | OP-09 | per-skill purpose in README |
| IMPL-10 | OP-10 | naming and namespace proposal — proposal only |
| IMPL-11 | OP-11 | `guide-me` — decisions and operator-side work |
| IMPL-12 | OP-12 | the decision-needed card field |
| IMPL-13 | OP-13 | `handover` — WIP branch and next-session prompt |
| IMPL-14 | OP-14 | wrap-up stages by path and pushes on request |
| IMPL-15 | OP-15 | `pragmatic-review` — does this deserve to exist |
| IMPL-16 | OP-16 | reach the pillar from the code review |
| IMPL-17 | OP-17 | `progress-status` — one read-only table |
| IMPL-18 | OP-18 | wave and delivery round on disk |
| IMPL-19 | OP-19 | wrap-up learnings phase |
| IMPL-20 | OP-20 | the vault reaches the skills that already read memory |
| IMPL-21 | OP-21 | `memory-curate` — curation with a recorded trigger |
| IMPL-22 | OP-22 | a measurable rule for the evergreen files |
| IMPL-23 | OP-23 | the always-read cost figure |
| IMPL-24 | OP-24 | the wrap-up runs the note linter |
| IMPL-25 | OP-25 | a re-measurement step for an aged finding |
| IMPL-26 | OP-26 | a byte term in the cost estimate |
| IMPL-27 | OP-27 | the zero-downgrade verification decision |
| IMPL-28 | OP-28 | the payload target — raise it or refactor |
| IMPL-29 | OP-04, OP-05, OP-07, OP-11, OP-13, OP-15, OP-17, OP-21 | batched fixture and inventory integration |

---

### IMPL-01: Continuation route for an attempted guide with no Goal tuple

**Source:** `docs/audits/operator-findings-20260819-1515-operator-experience.md#OP-01`
**Severity/Priority:** ❌ crit.
**Workstream:** H — delivery contract
**Reasoning tier:** high

#### Context
Resume runs through `/impl-guide {guide} --goal`, which demands the five-value Goal identity.
`references/goal-loop.md`'s only migration route excludes any guide an implementation or
verification report already names, and ends `BLOCKED`. 56 of 70 committed guides carry no
`**Goal doc:**` row, so the operator's ordinary request — "continue closing this guide" — stops
before its first step for most real guides, and nothing warns that it will.

#### What to do
1. In `references/goal-loop.md`, beside the existing unattempted-package migration, add an
   **adopt-in-place** route for a guide that has attempted evidence and no Goal tuple: write the
   goal-doc and, when a parent is wanted, the cycle plan **against the existing guide** — no
   successor guide, so no competing card histories, which is the exact hazard the current refusal
   protects against. State the preconditions that make it safe (one unambiguous guide, its chain
   replayable, source refs and floor copied without reinterpretation) and what still ends `BLOCKED`
   (ambiguity, a disagreeing existing package, a second generation).
2. Add the matching bullet to `review-cycle/SKILL.md` `## Edge cases`, where an orchestrator reads
   it, naming the route and pointing at `goal-loop.md`.
3. Keep the existing successor-guide migration intact for the unattempted case; this is a second
   route, not a replacement.

#### Scope
- Files: `references/goal-loop.md`, `review-cycle/SKILL.md`
- New files: none

#### Definition of Done
- [ ] `references/goal-loop.md` names a non-`BLOCKED` continuation for an attempted guide with no Goal tuple, with its preconditions and its remaining refusals
- [ ] `review-cycle/SKILL.md` `## Edge cases` names that route
- [ ] The route mints no successor guide and edits no committed artifact
- [ ] `python3 references/finding_guard.py check --root . --base HEAD` passes
- [ ] Existing tests pass

#### Edge cases
- Two candidate guides for one chain — stays `BLOCKED`; adoption needs an unambiguous guide.
- An existing goal-doc that disagrees on floor, profile or roots — stays `BLOCKED`, unchanged.
- A guide whose chain cannot be replayed from committed evidence — stays `BLOCKED`.

#### Test scenarios
- **Unit:** the goal-loop contract test, if it asserts migration shapes, gains the adopted case.
- **Integration:** `tests/test_goal_loop_contract.py` stays green; the new route does not weaken the second-generation mismatch refusal.

#### Dependencies
- Blocked by: none
- Blocks: nothing

---

### IMPL-02: Name the no-history dispatch where the orchestrator reads it

**Source:** `docs/audits/operator-findings-20260819-1515-operator-experience.md#OP-02`
**Severity/Priority:** ❌ crit.
**Workstream:** H — delivery contract
**Reasoning tier:** high

#### Context
`review-cycle/SKILL.md` prints `Fresh session: yes` for verification, outcome and re-audit and
mentions "an unavailable independent executor" without citing the contract; `grep -c 'no-history'`
returns `0` there and in `references/runtime-execution.md`. The single normative sentence lives in
`references/goal-loop.md` under `## Outputs (two files + one string)` — a heading about package
emission — and `review-cycle` cites that file only for package creation, activation, condition and
ceiling. An orchestrator that never reads that far runs the verification inline and silently loses
the independence the whole flow rests on.

#### What to do
1. In `review-cycle/SKILL.md`, state that steps marked `Fresh session: yes` are executed by a
   launched no-history agent receiving only its exact invocation and paths,
   `references/untrusted-content.md`, and a ban on passing implementation reasoning — and cite
   `references/goal-loop.md` for the contract rather than restating it. Keep it to a sentence or
   two: this file has 53 B of headroom to its target, so pay for the pointer, not the copy.
2. In `references/runtime-execution.md`, add one clause to `## Single-agent sequential fallback`:
   the fallback covers implementation waves only and never `/impl-verify`, `/outcome-review` or
   `/redo-code-review`; where no independent executor exists, the run ends `BLOCKED`.

#### Scope
- Files: `review-cycle/SKILL.md`, `references/runtime-execution.md`

#### Definition of Done
- [ ] `grep -c "no-history" review-cycle/SKILL.md references/runtime-execution.md` returns a non-zero count for both
- [ ] The sequential fallback names the exclusion explicitly
- [ ] `review-cycle/SKILL.md` stays within the payload target, or `IMPL-28`'s recorded decision covers it
- [ ] `python3 tools/skill_payload_budget.py` passes
- [ ] Existing tests pass

#### Edge cases
- A runtime exposing no sub-agent call at all — the added clause must make `BLOCKED` the answer, not inline execution.
- The bytes added must not push the `delivery` family over its ceiling; measure before and after.

#### Test scenarios
- **Unit:** none required beyond the payload and context-budget gates.
- **Integration:** `tests/test_runtime_execution_contract.py` and `tests/test_skill_behaviour.py` stay green.

#### Dependencies
- Blocked by: none
- Blocks: nothing

---

### IMPL-03: Parent-run branch on both leaf terminal instructions

**Source:** `docs/audits/operator-findings-20260819-1515-operator-experience.md#OP-03`
**Severity/Priority:** ⚠️ med.
**Workstream:** B — delivery leaf skills
**Reasoning tier:** standard

#### Context
`start-impl`'s `## NEXT STEP` tells the runner to *suggest* the `/impl-verify` handoff in a fresh
session, and `impl-verify`'s fresh-session requirement says to *warn the user* and proceed when it
is not fresh. Under an active Review Cycle `run` the first is a stall and the second is the
independence weakening `references/goal-loop.md` forbids. `start-impl` already carries the shape to
copy in its opt-in clause about an active Review Cycle.

#### What to do
1. Add a conditional to `start-impl`'s `## NEXT STEP`: under an active parent `run`, return the
   handoff to the parent, which dispatches it; standalone behaviour is unchanged.
2. Change `impl-verify`'s "warn the user and proceed" into a refusal under an active parent `run`,
   keeping the warning for a standalone invocation.

#### Scope
- Files: `start-impl/SKILL.md`, `impl-verify/SKILL.md`

#### Definition of Done
- [ ] Both terminal sections branch on an active Review Cycle `run`
- [ ] `impl-verify` refuses rather than warns under a parent run
- [ ] Standalone behaviour is unchanged and still documented
- [ ] Existing tests pass

#### Edge cases
- A session that cannot tell whether it has a parent — default to the standalone wording; the parent supplies the signal, never inference.

#### Test scenarios
- **Integration:** `tests/test_launch_preconditions.py` and the skill behaviour sweep stay green.

#### Dependencies
- Blocked by: none
- Blocks: nothing

---

### IMPL-04: Mid-flight continuation without a named path

**Source:** `docs/audits/operator-findings-20260819-1515-operator-experience.md#OP-04`
**Severity/Priority:** 💡 low
**Workstream:** C — review-cycle small edits
**Reasoning tier:** standard

#### Context
The Mid-flight edge case is conditioned on "A named guide/report" and the entry-artifact default is
`none`, so "continue closing this per review cycle" — with the artifact being whatever the session
was just working on — has no measured contract saying it selects `delivery run`.

#### What to do
Extend the Mid-flight bullet in `review-cycle/SKILL.md` to cover an unnamed but unambiguous
in-session guide: resolve it explicitly, print what was resolved, and ask only when more than one
candidate exists. The matching routing brief is `IMPL-29`'s, not this card's.

#### Scope
- Files: `review-cycle/SKILL.md`

#### Definition of Done
- [ ] The Mid-flight bullet covers the path-free case and states the resolve-then-print rule
- [ ] Ambiguity still asks rather than guessing
- [ ] `python3 tools/skill_payload_budget.py` passes
- [ ] Existing tests pass

#### Edge cases
- Two guides touched in one session — ask; never pick by file time, which the skill already forbids as authority.

#### Test scenarios
- **Integration:** the routing sweep after `IMPL-29` adds the brief.

#### Dependencies
- Blocked by: none
- Blocks: IMPL-29 (its brief measures this wording)

---

### IMPL-05: `operator-brief` — the specification-authoring skill

**Source:** `docs/audits/operator-findings-20260819-1515-operator-experience.md#OP-05`
**Severity/Priority:** ⚠️ med.
**Workstream:** H — delivery contract
**Reasoning tier:** high

#### Context
Nothing produces a specification the operator can read before it becomes immutable, and nothing
authorises expanding a request with product judgement. The intake contract is a fidelity contract
with three standing prohibitions against going beyond the literal brief; the only occurrence of
"draft" in it is a prohibition on draft state. The operator wants a skill that takes an input,
expands it with product, technical and usability judgement like a product owner, and supports
reviewing, editing and discussing the result.

#### What to do
1. Create the skill (checklist items 1–4). It owns two things nothing else does:
   - **A reviewable specification that is not a lifecycle artifact.** Define where it lives and say
     plainly that it mints no identity, carries no `## Findings` table and creates no state the
     graph reads — otherwise it becomes the sidecar the intake contract forbids. Iteration on it is
     ordinary editing; only promotion to the operator-findings report is one-way.
   - **A labelled expansion mechanism.** Every proposed item is marked as proposed and separated
     from what the operator asked for, with a stated rule for how a proposal is accepted. The
     anti-invention prohibitions stay in force for everything not so labelled — expansion is
     visible and optional, never silent.
2. Own the authoring detail: the operator-findings template and the emission rules move here from
   `review-cycle` under `IMPL-06`. Cite `references/operator-intake-research.md` for the researched
   intake rather than restating its ledgers.
3. Define promotion: the specification becomes exactly one `docs/audits/operator-findings-*.md`
   with the canonical sections, then the ordinary lossless check and commit.

#### Scope
- Files: `operator-brief/SKILL.md`, `operator-brief/references` (symlink)
- New files: optionally one `references/*.md` if the authoring detail does not fit the target
- Dependencies: none

#### Definition of Done
- [ ] The skill exists with frontmatter, the references symlink and one version-display citation naming its target
- [ ] It defines a reviewable, editable specification state that is explicitly not a lifecycle artifact and adds no state store
- [ ] It defines labelled expansion and how a proposal is accepted, without repealing the fidelity prohibitions
- [ ] It defines promotion to exactly one operator-findings report
- [ ] It does not edit `tests/fixtures/**` — that is `IMPL-29`
- [ ] `git add operator-brief/` before running any gate

#### Edge cases
- An operator who wants no expansion — the labelled section is empty and says so.
- A specification the operator never promotes — it stays a specification; nothing in the graph refers to it.
- Two specifications for one target — allowed; only promotion is constrained.

#### Test scenarios
- **Unit:** the documented template, if it carries a `## Findings` heading, must also carry `## Expected effects` (swept automatically).
- **Integration:** `tests/test_lightweight_contract.py` template materialisation passes with the moved template.

#### Dependencies
- Blocked by: none
- Blocks: IMPL-06, IMPL-29

---

### IMPL-06: One owner for the source-report contract

**Source:** `docs/audits/operator-findings-20260819-1515-operator-experience.md#OP-06`
**Severity/Priority:** ⚠️ med.
**Workstream:** H — delivery contract
**Reasoning tier:** high

#### Context
`operator-findings-YYYYMMDD-HHMM` is spelled in five non-docs files, and the same three emission
rules are restated independently in four of them. The boundary is already written at the end of the
change-entry section: "dispatch, execution mode, safety, scope, and pause boundaries remain binding
here" — exactly what must stay in `review-cycle`.

#### What to do
1. Move the operator-findings paragraph and its fenced template out of `review-cycle/SKILL.md` into
   `operator-brief`, leaving a pointer. Keep dispatch, execution mode, safety, scope and the pause
   boundary in `review-cycle`.
2. Make `impl-guide`'s `conversation` route point at the new owner instead of restating the
   emission contract.
3. Turn the restatements in `references/review-cycle-change-entry.md` and
   `references/operator-intake-research.md` into pointers where they duplicate rather than add.
4. Update the three test sites that read the moved region: `direct_change_entry()` slices
   `review-cycle/SKILL.md` between the `### direct-change` heading and `## Termination`, two
   mutation probes pin exact strings inside it, and the fenced template is materialised through
   `TEMPLATE_SUBSTITUTIONS`. The template must land in the new skill, not vanish.

#### Scope
- Files: `review-cycle/SKILL.md`, `impl-guide/SKILL.md`, `references/review-cycle-change-entry.md`, `references/operator-intake-research.md`, `operator-brief/SKILL.md`, `tests/test_review_cycle_change_brief_contract.py`, `tests/test_lightweight_contract.py`

#### Definition of Done
- [ ] Exactly one non-docs file spells the operator-findings template; the others point at it
- [ ] `review-cycle` keeps dispatch, execution mode, safety, scope and the pause boundary
- [ ] The change-brief contract's sliced region and both mutation probes are updated to their new subjects, not deleted
- [ ] `TEMPLATE_SUBSTITUTIONS` still materialises the template at its new home
- [ ] `python3 tools/skill_payload_budget.py` passes and `review-cycle/SKILL.md` shrinks
- [ ] Full Python suite green

#### Edge cases
- A probe whose payload no longer exists in its file is a spec defect the runner refuses — re-target both probes deliberately.
- Removing bytes changes the `delivery` family measurement; re-measure rather than assume.

#### Test scenarios
- **Unit:** `tests/test_review_cycle_change_brief_contract.py` against the new region boundaries.
- **Integration:** `DocumentedTemplateTests` materialises the moved template to its fixture path.

#### Dependencies
- Blocked by: IMPL-05
- Blocks: nothing

---

### IMPL-07: `toolkit-help` — documentation and answers

**Source:** `docs/audits/operator-findings-20260819-1515-operator-experience.md#OP-07`
**Severity/Priority:** ⚠️ med.
**Workstream:** G — documentation skill
**Reasoning tier:** standard

#### Context
A question about the toolkit has no destination: the only line addressing one says a meta-question
"starts no delivery" and names nothing to answer it, so the operator gets improvisation from a
43,900 B agent-instruction file. The corpus needed is already uniform and cheap — 20 frontmatter
blocks carrying `name:` and `description:` total 14,512 B, and the skill map is 1,363 B.

#### What to do
1. Create the skill (checklist items 1–4). It answers three question shapes: which skills exist and
   what each does; which skill to use for a described task; and what a finding class, artifact or
   lifecycle word means.
2. **Derive, never restate.** Read the `name:`/`description:` frontmatter of `*/SKILL.md` at
   runtime and the glossary `IMPL-08` adds to the lifecycle contract. A fourth hand-maintained
   inventory would drift from the text that actually drives routing — say so in the skill.
3. Keep the mandatory path small: the derivation is a command the skill runs, not a reference it
   loads.
4. Add the forward pointer from `review-cycle`'s meta-question sentence — one clause, no more.

#### Scope
- Files: `toolkit-help/SKILL.md`, `toolkit-help/references` (symlink), `review-cycle/SKILL.md` (one clause)
- New files: none beyond the skill

#### Definition of Done
- [ ] The skill exists with frontmatter, symlink and version-display citation
- [ ] It derives skill purpose from frontmatter at runtime and restates no description
- [ ] It answers what OP, IV, EFF, CR, LCR and IMPL mean by reading the glossary rather than carrying a copy
- [ ] `review-cycle`'s meta-question line names a destination
- [ ] It does not edit `tests/fixtures/**`
- [ ] `git add toolkit-help/` before running any gate

#### Edge cases
- A skill added later — the derivation must pick it up with no edit here.
- The glossary not yet present — the skill degrades to naming where the vocabulary lives, never inventing a definition.

#### Test scenarios
- **Integration:** the reference-existence and version-display sweeps cover the new file automatically.

#### Dependencies
- Blocked by: none (works better after IMPL-08)
- Blocks: IMPL-29

---

### IMPL-08: Finding-class glossary in the lifecycle contract

**Source:** `docs/audits/operator-findings-20260819-1515-operator-experience.md#OP-08`
**Severity/Priority:** ⚠️ med.
**Workstream:** E — lifecycle glossary
**Reasoning tier:** standard

#### Context
`references/review-lifecycle.md` lists ten prefixes in `## Canonical rows` and expands none;
`grep -ric 'glossary'` over README, CLAUDE.md, AGENTS.md and that file returns `0`. `OP` is
inferable only from a filename pattern and `EFF` only from a section heading, while `BC-n` and
`HAND-nn` look like finding IDs and are not.

#### What to do
Turn the bare enumeration into a table: prefix, emitting skill, what it means in one clause, and
whether the guard tracks it. Include the two look-alikes with an explicit "not a finding identity"
note. Derive the tracked set from `FINDING_TOKEN` rather than typing it from memory.

#### Scope
- Files: `references/review-lifecycle.md`

#### Definition of Done
- [ ] Every prefix in `FINDING_TOKEN` has a row with an expansion and an emitting skill
- [ ] `IMPL` is shown as a card identity, not a finding class
- [ ] `BC-n` and `HAND-nn` are named as non-identities
- [ ] Added bytes measured against the families that read this file, and recorded
- [ ] Existing tests pass

#### Edge cases
- A class with no live rows (`VAULT-nn`) still gets a row — its emptiness is `IMPL-10`'s evidence, not a reason to omit it.
- The file is on several mandatory paths; measure the tightest family before and after.

#### Test scenarios
- **Integration:** context-budget ceilings hold for every family that reads this file.

#### Dependencies
- Blocked by: none
- Blocks: IMPL-07 (soft — it reads the glossary)

---

### IMPL-09: Per-skill purpose in README

**Source:** `docs/audits/operator-findings-20260819-1515-operator-experience.md#OP-09`
**Severity/Priority:** 💡 low
**Workstream:** F — README and card field
**Reasoning tier:** standard

#### Context
README's `## Skills` region is eight rows — a header and seven groups — for 20 skills, so it answers
"what order do I run them in" but not "which skill do I use for X". The per-skill clause exists only
in CLAUDE.md's skill map.

#### What to do
Give the region one row per skill carrying the responsibility clause CLAUDE.md already has, or
replace the group table with an explicit pointer to that map. Prefer the row form: README is the
document a newcomer opens.

#### Scope
- Files: `README.md`

#### Definition of Done
- [ ] The skills region carries per-skill purpose, or an explicit pointer to the map that does
- [ ] Every discovered skill still appears in the region (the inventory test is region-scoped)
- [ ] Existing tests pass

#### Edge cases
- New skills from this guide must appear too — `IMPL-29` owns that, so leave the region easy to extend.

#### Test scenarios
- **Integration:** `test_every_discovered_skill_is_named_in_each_documents_inventory_region`.

#### Dependencies
- Blocked by: none
- Blocks: nothing

---

### IMPL-10: Naming and namespace proposal — proposal only

**Source:** `docs/audits/operator-findings-20260819-1515-operator-experience.md#OP-10`
**Severity/Priority:** ⚠️ med.
**Workstream:** O — naming proposal
**Reasoning tier:** high

#### Context
The operator asked for a proposal and explicitly not an implementation. Four axes are measured in
the source report: flat installation by directory basename into two agent directories with no
plugin manifest; `impl` leading twice and trailing once while `review` is a suffix in nine skills, a
prefix in one and the only plural in another, over four incompatible groupings of which only the
test fixture is enforced; six live finding classes with an unused one, a colliding one, two code
reviews sharing a class while a third owns its own, and unruled abbreviation length; and four
different self-names for the package.

#### What to do
1. Write one proposal document under `docs/proposals/` — outside `docs/audits/` and
   `docs/impl-guides/` so the guard never parses it as lifecycle. No `## Findings` table, no
   Handoff, no finding IDs.
2. Cover the four axes with a recommendation and at least one rejected alternative each, and pick
   a package name with a short rationale. Verify current availability of any name proposed for
   publication against primary sources before recommending it — that is this card's own web step.
3. Carry a **blast-radius** section as a first-class part: 545 committed, immutable documents name
   slash invocations, so a rename is never retroactive; a finding-class prefix cannot be renamed at
   all without silently unparsing thousands of refs, because dropping it from `FINDING_TOKEN` stops
   them matching rather than erroring; and the parts one might fear are free — all 20 `references`
   symlinks share one relative blob and the settings allowlist names no skill.
4. Include the seven provisional names this guide introduces, and say what renaming each would cost
   given the fixtures and the three inventories.
5. Change nothing else. No rename, in code, fixtures or documents.

#### Scope
- Files: `docs/proposals/` (new directory), one proposal document
- New files: the proposal only

#### Definition of Done
- [ ] The proposal exists under `docs/proposals/`, carries no findings table and mints no identity
- [ ] All four axes carry a recommendation, a rejected alternative and the blast radius
- [ ] Availability of any proposed published name is checked against a primary source, with the reading and date recorded
- [ ] `git diff --name-only` shows no file renamed and no skill directory moved
- [ ] `python3 references/finding_guard.py check --root . --base HEAD` passes

#### Edge cases
- A recommendation that would break an immutable artifact must be marked unavailable rather than proposed with a caveat.
- If the proposal recommends a prefix, it must state what happens to a Codex install, which has no plugin namespace.

#### Test scenarios
- **Integration:** the guard must not treat the new directory as a lifecycle location.

#### Dependencies
- Blocked by: none
- Blocks: nothing (its adoption is a separate operator decision)

---

### IMPL-11: `guide-me` — decisions and operator-side work

**Source:** `docs/audits/operator-findings-20260819-1515-operator-experience.md#OP-11`
**Severity/Priority:** ⚠️ med.
**Workstream:** I — guide-me
**Reasoning tier:** high

#### Context
Four structures already list pending operator work — the five review-cycle gates, the frozen
`BlockedHandover` with its mandatory next action, the eight material intake gates, and every
artifact's `Next:` field — and none of them carries a consequence. The printed gate table has three
columns and no cell for what a decision affects or what each answer costs, and the decision row's
reason is recorded after the operator already chose. Nothing tells the assistant to complete the
doable half first: the only "act, do not merely suggest" rule is scoped to CLAUDE.md write-back.

#### What to do
1. Create the skill (checklist items 1–4). Its input is whatever the session already produced: a
   fired gate, a `BLOCKED` handover, an intake gate, a decision-needed card, or a plain list of
   items the assistant said were on the operator's side.
2. For every **decision**, output: what is being decided, why the assistant could not decide it
   (evidence missing, product choice, irreversible act, or authority), what it affects, and one
   line per option with its consequence — the column the gate table lacks.
3. For every **task on the operator's side**, do the doable half first and say what was done, then
   emit step-by-step instructions with the exact link, the exact text to paste and the exact command
   to run. The recorded worked example is `gh auth refresh -h github.com -s user`, which the
   repository has needed for weeks and no skill has ever emitted as a step.
4. Decide nothing on the operator's behalf, and write no decision row — that remains an operator
   confirmation the lifecycle already governs.

#### Scope
- Files: `guide-me/SKILL.md`, `guide-me/references` (symlink)

#### Definition of Done
- [ ] The skill exists with frontmatter, symlink and version-display citation
- [ ] Its output names, per decision, the context, why it was not taken, the blast radius and each option's consequence
- [ ] It performs the assistant-executable part before emitting instructions, and reports what it did
- [ ] Operator instructions carry exact links, paste-ready text and exact commands
- [ ] It writes no `## Finding decisions` row and closes nothing
- [ ] It does not edit `tests/fixtures/**`
- [ ] `git add guide-me/` before running any gate

#### Edge cases
- A "decision" that is really missing evidence — say so, and gather the evidence instead of asking.
- An operator-side task the assistant could do but must not (pushing, credentials, paying) — name the rule that forbids it rather than implying incapacity.
- Nothing pending — say that plainly; an empty result is a result.

#### Test scenarios
- **Integration:** the shared-rule sweeps cover the new file automatically.

#### Dependencies
- Blocked by: none (reads better after IMPL-12)
- Blocks: IMPL-29

---

### IMPL-12: The decision-needed card field

**Source:** `docs/audits/operator-findings-20260819-1515-operator-experience.md#OP-12`
**Severity/Priority:** 💡 low
**Workstream:** F — README and card field
**Reasoning tier:** standard

#### Context
Review-cycle gate 4 stops for "any card the guide marks as needing a decision" and tells the
orchestrator to copy its exact ref into the gate table, but `grep -c 'decision-needed'
impl-guide/SKILL.md` returns `0` and the card template has no such field. Guides that carried one
invented the marking.

#### What to do
Add an optional line to the card format — one field, with its meaning: the exact question the
operator must answer, and the fact that the card does not start until it is answered. Say that a
card carrying it fires gate 4.

#### Scope
- Files: `impl-guide/SKILL.md`

#### Definition of Done
- [ ] The card format defines the field and its meaning
- [ ] The field is optional and omitted by default
- [ ] `python3 tools/skill_payload_budget.py` passes
- [ ] Existing tests pass

#### Edge cases
- A card marked as needing a decision that also has a DoD — the DoD still applies once answered; the field gates the start, not the criteria.

#### Test scenarios
- **Integration:** the guide-template contract stays green.

#### Dependencies
- Blocked by: none
- Blocks: IMPL-11 (soft — it is guide-me's input contract)

---

### IMPL-13: `handover` — WIP branch and next-session prompt

**Source:** `docs/audits/operator-findings-20260819-1515-operator-experience.md#OP-13`
**Severity/Priority:** ⚠️ med.
**Workstream:** J — handover
**Reasoning tier:** high

#### Context
`session-wrap-up` already commits, derives the open set, writes the CLAUDE.md handoff section and
routes to the vault, but its only WIP handling is the question "commit as WIP, stash, or leave?",
`grep -rn 'WIP branch'` returns nothing, and the four `paste-ready` strings in the toolkit are the
Polish `/goal` condition and the vault bootstrap — none hands over work.

#### What to do
1. Create the skill (checklist items 1–4). It owns three things: parking unfinished work on a named
   WIP branch, emitting a paste-ready prompt that continues this session elsewhere, and the case of
   a second machine that already has the repository and only needs to pull.
2. **Do not duplicate `session-wrap-up`.** State the boundary in the skill: memory routing,
   CLAUDE.md updates and the allowlist stay there; handover is the git and prompt half. Where both
   could run, say which to run first.
3. Respect the push rules `IMPL-14` restores: stage by exact path, never commit a path this session
   did not write, and push only on explicit request — the whole point of this skill is pushing, so
   it must ask rather than inherit an unconditional push.
4. The emitted prompt carries what the receiving session cannot derive: the branch, the exact open
   refs, the current guide or artifact, what was in flight, and the local gate block with its Node
   22 precondition — CI has been red on every push since 2026-08-07, so a green check is not a truth
   source. Emit it in English, or amend the sentence that records the `/goal` condition as the only
   operator-facing exception; do not add a second exception silently.

#### Scope
- Files: `handover/SKILL.md`, `handover/references` (symlink)

#### Definition of Done
- [ ] The skill exists with frontmatter, symlink and version-display citation
- [ ] It defines the WIP branch naming and what goes on it
- [ ] It emits a paste-ready prompt carrying branch, open refs, in-flight artifact and the local gate block with its Node precondition
- [ ] It stages by exact path and pushes only on explicit request
- [ ] Its boundary against `session-wrap-up` is stated, including which runs first
- [ ] The language decision is explicit — English, or a recorded amendment of the single exception
- [ ] It does not edit `tests/fixtures/**`
- [ ] `git add handover/` before running any gate

#### Edge cases
- A dirty worktree shared with another session — stage only this session's paths; never `git add -A`.
- No remote, or no upstream — say so and stop rather than inventing one.
- Nothing unfinished — emit the prompt without a WIP branch.

#### Test scenarios
- **Integration:** the shared-rule sweeps; no gate asserts git behaviour, so the DoD is the contract.

#### Dependencies
- Blocked by: none (coherent with IMPL-14)
- Blocks: IMPL-29

---

### IMPL-14: Wrap-up stages by path and pushes on request

**Source:** `docs/audits/operator-findings-20260819-1515-operator-experience.md#OP-14`
**Severity/Priority:** ⚠️ med.
**Workstream:** D — session-wrap-up
**Reasoning tier:** standard

#### Context
The finalize block runs `git add CLAUDE.md docs/ .claude/settings.json`, commits, then `git push`
unconditionally, while `references/review-lifecycle.md` says "Do not push, merge, tag, or stage
unrelated work unless the user asked" and `references/baseline-allowlist.md` excludes `git push*`
from every tier as "visible to others". In a shared working tree the broad stage also sweeps another
session's uncommitted artifacts into a commit that is then published.

#### What to do
1. Replace the directory stage with exact paths this session wrote.
2. Make the push conditional on an explicit request, and say why in one clause, citing the two rules.
3. Add the shared-tree sentence: never commit a path this session did not write.

#### Scope
- Files: `session-wrap-up/SKILL.md`

#### Definition of Done
- [ ] The finalize block stages exact paths, not a directory
- [ ] The push is conditional and the condition is stated
- [ ] The shared-tree rule is present
- [ ] Existing tests pass

#### Edge cases
- Many artifacts in one session — enumerate them; a long list is correct, a directory is not.
- The operator asks to push — then push, and say what was pushed.

#### Test scenarios
- **Integration:** the skill behaviour sweep stays green.

#### Dependencies
- Blocked by: none
- Blocks: nothing

---

### IMPL-15: `pragmatic-review` — does this deserve to exist

**Source:** `docs/audits/operator-findings-20260819-1515-operator-experience.md#OP-15`
**Severity/Priority:** ⚠️ med.
**Workstream:** K — pragmatic review
**Reasoning tier:** high

#### Context
`grep -ci 'delete'` and `grep -ci 'should not exist'` over the canonical 24-area checklist both
return `0`: every existence-adjacent bullet constrains what gets written or flags an unreachable
line, and none licenses removing a reachable, well-tested module. Area 16's size bullet exempts test
files while tests are 4.12× the non-test Python here, and areas 4 and 17 score missing tests as high
and excess tests as nothing. The checklist is net additive.

#### What to do
1. Create the skill (checklist items 1–4) plus one areas reference it owns, so the pillar can be
   cited conditionally by `IMPL-16` without loading its whole body on the code review's mandatory
   path.
2. The subject is worth, not quality: does this module, guard, test, fixture or document earn its
   keep; is the effort proportional to the value; is the repository circling its own machinery;
   does a test test another test rather than the product; does an edge case occur in practice.
3. **Its own discipline is the rule it enforces.** This repository records a measured failure behind
   most of its meta-guards, so the skill must price a guard before calling it waste, must read the
   recorded justification first, and must never propose removing something whose measured failure is
   on record. A finding that cannot name what the thing costs and what removing it would break is
   not a finding.
4. Output is a report whose findings propose removal. No new lifecycle machinery is needed: the
   expected-effect contract already admits an existence observable through the revert probe, and a
   deletion-shaped finding has run the full loop before.
5. It never adds. A recommendation to write more code is out of scope by construction — say so.

#### Scope
- Files: `pragmatic-review/SKILL.md`, `pragmatic-review/references` (symlink), `references/pragmatic-review-areas.md`

#### Definition of Done
- [ ] The skill exists with frontmatter, symlink and version-display citation
- [ ] Its documented report template carries `## Findings` and `## Expected effects`
- [ ] Its findings propose removal and use existence observables, not line ranges
- [ ] It requires a cost reading and a breakage assessment before proposing removal, and forbids proposing removal where a measured failure is recorded
- [ ] It states that it never recommends addition
- [ ] It does not edit `tests/fixtures/**`
- [ ] `git add pragmatic-review/ references/pragmatic-review-areas.md` before running any gate

#### Edge cases
- A guard whose measured failure is recorded — out of scope for removal; the skill may still price it.
- A repository with no tests — the ratio question is not a licence to demand more; that is another skill's job.
- Deletion that would break an immutable artifact reference — refuse; immutability is not negotiable.

#### Test scenarios
- **Unit:** the findings/expected-effects template sweep.
- **Integration:** the reference-existence and citation-closure checks cover the new areas file.

#### Dependencies
- Blocked by: none
- Blocks: IMPL-16, IMPL-29

---

### IMPL-16: Reach the pillar from the code review

**Source:** `docs/audits/operator-findings-20260819-1515-operator-experience.md#OP-16`
**Severity/Priority:** ⚠️ med.
**Workstream:** K — pragmatic review
**Reasoning tier:** standard

#### Context
`extended-code-review` invokes nothing and CLAUDE.md names `review-cycle` as the sole bounded
orchestrator, so "called as a pillar" cannot mean invocation. Three legal forms remain, with
measured prices: an unconditional shared-reference citation costs the whole file's bytes against
3,337 B of family headroom; a conditional citation costs roughly its own sentence and has
precedent; a new area block lands on the mandatory path and would also break the canonical cluster
split three review skills share.

#### What to do
Cite `references/pragmatic-review-areas.md` from `extended-code-review/SKILL.md` **conditionally** —
the citing sentence carries the condition, so only its own bytes land on the mandatory path — and
record the choice and its measurement in the card's implementation notes. Choose another form only
if a measurement contradicts this one; do not add an area to the shared checklist.

#### Scope
- Files: `extended-code-review/SKILL.md`

#### Definition of Done
- [ ] `grep -ci "pragmatic" extended-code-review/SKILL.md` is non-zero
- [ ] The citation is conditional and the review family stays under its ceiling — measured before and after
- [ ] The canonical cluster split is unchanged
- [ ] Existing tests pass

#### Edge cases
- If the measurement shows the conditional form still breaches the ceiling, record the number and stop rather than raising the ceiling silently — that is `IMPL-28`'s question.

#### Test scenarios
- **Integration:** `ContextCostTests` for the `review` family.

#### Dependencies
- Blocked by: IMPL-15
- Blocks: nothing

---

### IMPL-17: `progress-status` — one read-only table

**Source:** `docs/audits/operator-findings-20260819-1515-operator-experience.md#OP-17`
**Severity/Priority:** ⚠️ med.
**Workstream:** L — progress status
**Reasoning tier:** high

#### Context
`start-impl` already mandates the exact table the operator wants — cards done of total, wave N of M
— but as a transcript print during an active run, and `review-cycle`'s ledger is reply-only until a
terminator writes it once. Nothing answers "where is this plan right now" from a fresh session.

#### What to do
1. Create the skill (checklist items 1–4). It derives, read-only, from committed artifacts: cards
   total from the guide's card headings, per-card outcome from the union of `## Card results` and
   `## Card verification` rows, repair-round depth from the verification-chain head field and the
   filename chain, and outcome-queue position from each outcome report's source and closing head
   against the goal-doc's roots.
2. **One fixed table, always the same columns**, with percentages, and the nesting the operator
   described: plan → wave/stage → repair round → outcome round → cards.
3. **Say what it cannot know.** Wave membership and `delivery_round` do not exist on disk until
   `IMPL-18` lands; until then those rows read as unavailable with the reason, never a guess. After
   `IMPL-18` they are derived from the new fields for artifacts that carry them, and remain
   unavailable for older ones.
4. Derive; never write state, and never add a second parser for something the guard already derives
   — prefer the guard's own output where it exists.

#### Scope
- Files: `progress-status/SKILL.md`, `progress-status/references` (symlink)

#### Definition of Done
- [ ] The skill exists with frontmatter, symlink and version-display citation
- [ ] One fixed table shape with percentages and the stated nesting
- [ ] Unavailable rows are labelled with the reason, never estimated
- [ ] It writes no state, no cache and no registry
- [ ] It does not edit `tests/fixtures/**`
- [ ] `git add progress-status/` before running any gate

#### Edge cases
- A guide with no implementation report yet — every card is `not attempted`, and the table says so.
- Several verification reports for one guide — outcomes union optimistically, as the lifecycle contract already specifies.
- A guide outside a Goal package — the outcome-queue denominator is unavailable; label it.

#### Test scenarios
- **Unit:** derivation against a guide with a known card count and a mixed outcome set.
- **Integration:** running it changes no file — verify with `git status` before and after.

#### Dependencies
- Blocked by: none (fuller after IMPL-18)
- Blocks: IMPL-29

---

### IMPL-18: Wave and delivery round on disk

**Source:** `docs/audits/operator-findings-20260819-1515-operator-experience.md#OP-18`
**Severity/Priority:** ⚠️ med.
**Workstream:** H — delivery contract
**Reasoning tier:** high

#### Context
No card in the corpus records its wave — the template defines `**Workstream:**` and no wave field —
and the wave table the template prescribes is emitted by 23 of 123 guides and by neither live guide.
`delivery_round` is an in-memory field rendered into the reply, and no report template carries it.
Two of the five numbers the operator asked for therefore do not exist on disk at all.

#### What to do
1. Add a mandatory `**Wave:**` field to the card format in `impl-guide/SKILL.md`, holding the guide
   execution wave the card belongs to. It duplicates nothing: the execution plan's shape varies, and
   the card is where identity already lives.
2. Add a `Delivery round: {N} of {bound}` line to the implementation-report template in
   `start-impl/SKILL.md` and the verification-report template in `impl-verify/SKILL.md`.
3. Consider a third `finding_guard.py` subcommand printing one row per `guide#IMPL-nn` with its
   union outcome — the function already computes those dicts and collapses them before printing. If
   it is added, `progress-status` consumes it instead of parsing Markdown again; if it is not,
   record why. Either way, do not create a second derivation.

#### Scope
- Files: `impl-guide/SKILL.md`, `start-impl/SKILL.md`, `impl-verify/SKILL.md`, optionally `references/finding_guard.py` and `tests/test_finding_guard.py`

#### Definition of Done
- [ ] The card format carries a mandatory wave field and the guide template shows it
- [ ] Both report templates carry a delivery-round line
- [ ] Existing committed artifacts are untouched; only new artifacts carry the fields
- [ ] If the subcommand is added it is covered by tests and prints per-card union outcomes; if not, the reason is recorded in the implementation report
- [ ] `python3 tools/skill_payload_budget.py` passes
- [ ] Full Python suite green

#### Edge cases
- A guide with one wave — the field still appears, holding `1`.
- A standalone `/start-impl` outside a Review Cycle — the round line says `none`, not a fabricated number.
- Coverage floors move if `finding_guard.py` grows; re-measure rather than lowering a floor.

#### Test scenarios
- **Unit:** the template contract for both report shapes.
- **Integration:** `tests/test_finding_guard.py` if the subcommand lands, including an in-process CLI assertion so the new entry point is not invisible to coverage.

#### Dependencies
- Blocked by: none
- Blocks: IMPL-17 (soft — it fills the unavailable rows)

---

### IMPL-19: Wrap-up learnings phase

**Source:** `docs/audits/operator-findings-20260819-1515-operator-experience.md#OP-19`
**Severity/Priority:** ⚠️ med.
**Workstream:** D — session-wrap-up
**Reasoning tier:** standard

#### Context
`grep -c 'session-learnings' session-wrap-up/SKILL.md` returns `0`, and the skill it would call is
itself still planned rather than built
(`docs/audits/operator-findings-20260819-1440-session-learnings-skills.md#OP-01`). Phase 3c is the
right precedent: resolve an external destination from config, write exactly one artifact, report
inline what was routed.

#### What to do
1. Add a phase immediately after 3c that produces the session-learnings artifact, with a matching
   line in the finalize summary and the artifact added to the exact-path staging `IMPL-14`
   introduces.
2. **Do not point at a skill that does not exist.** Either invoke it when present and skip silently
   when absent, or inline the mechanism the way Phase 1b inlines the guard. Prefer the graceful
   form; the learnings skill is planned in another report and may land later.
3. If the step is written as a genuine skill invocation, add the explicit second case to CLAUDE.md's
   "sole bounded orchestrator" sentence, naming `session-wrap-up` and its terminal, unlooped scope.
   Otherwise leave that sentence alone.

#### Scope
- Files: `session-wrap-up/SKILL.md`, optionally `CLAUDE.md`

#### Definition of Done
- [ ] A phase after 3c produces the learnings artifact
- [ ] The absent-skill case is handled explicitly, without a dangling reference
- [ ] The finalize summary names the output and the staging includes it
- [ ] If it invokes a skill, CLAUDE.md's orchestrator sentence carries the named second case
- [ ] Existing tests pass

#### Edge cases
- No configured destination — skip silently, exactly as 3c does for a missing vault.
- The learnings skill lands later — the phase must start using it with no edit here, or with one clearly marked line.

#### Test scenarios
- **Integration:** the literal-reference existence check must not fail on a skill that does not exist yet — this is why the graceful form is preferred.

#### Dependencies
- Blocked by: none
- Blocks: nothing

---

### IMPL-20: The vault reaches the skills that already read memory

**Source:** `docs/audits/operator-findings-20260819-1515-operator-experience.md#OP-20`
**Severity/Priority:** ❌ crit.
**Workstream:** M — memory
**Reasoning tier:** high

#### Context
Eleven skills cite `references/memory-schema.md` and read a 4,217 B Claude-local store; the vault —
46,927 B of always-read operating rules plus 2.03 MB of session knowledge — is named in two files.
Knowledge therefore does not accrue as skills run: the vault is written once at session end and read
only when an agent volunteers that the task concerns the operator. The working agreement's own
operating rules never reach the review skills whose findings they would shape.

#### What to do
1. Change the shared reference, not eleven skills: `references/memory-schema.md` is already on all
   eleven mandatory paths. Add a bounded vault step to its read procedure — resolve the vault from
   the brain-memory config exactly as `brain-memory` does, never guess or copy a path from another
   host, and read a **stated, bounded** slice rather than the whole corpus.
2. State the byte bound explicitly and measure what it adds to every family that reads this file.
   The `delivery` family has 34 B of headroom, so an unbounded addition here is not deliverable —
   this is the constraint that decides the design, and `IMPL-28` is where the budget question
   itself is answered.
3. Add one narrow write path for the durable outcome a run produces, routed to its canonical home
   the way `brain-memory` already defines. Do not turn every skill into a memory writer, and do not
   let the vault become a second lifecycle: nothing here closes a finding or mints an identity.
4. Skip silently when no vault is configured, exactly as the existing phases do.

#### Scope
- Files: `references/memory-schema.md`, `brain-memory/SKILL.md` (only if the write path needs a rule it does not already have)

#### Definition of Done
- [ ] More than two files can reach the vault, and the reach is through the shared reference rather than eleven edits
- [ ] The read is bounded, the bound is stated, and the added bytes are measured for every family reading the file
- [ ] No context-budget ceiling is breached, or the breach is recorded as input to `IMPL-28`
- [ ] The write path is narrow, routed, and mints no lifecycle identity
- [ ] Absent configuration is a silent skip
- [ ] Full Python suite green

#### Edge cases
- A machine with no vault — unchanged behaviour.
- A vault that is large or slow — the bound protects the caller; never read the whole corpus on a mandatory path.
- A skill whose family has no headroom — record the number; do not trim the memory rule to fit silently.

#### Test scenarios
- **Unit:** `tests/test_brain_memory_contract.py` if the resolution rule changes.
- **Integration:** `ContextCostTests` across all five families.

#### Dependencies
- Blocked by: none
- Blocks: nothing

---

### IMPL-21: `memory-curate` — curation with a recorded trigger

**Source:** `docs/audits/operator-findings-20260819-1515-operator-experience.md#OP-21`
**Severity/Priority:** ⚠️ med.
**Workstream:** M — memory
**Reasoning tier:** high

#### Context
`grep -c 'AI/Sessions' vault-review/SKILL.md` returns `0` — the only vault-auditing skill is scoped
to an OpenClaw bot vault and files its report in the bot workspace. The store has grown to 338 notes
and 2.03 MB in 32 days with no index, no ceiling and no review trigger; the manifest is a schema,
the vault map never mentions Sessions, and the documented retrieval procedure is a bare grep against
a corpus whose largest topic cluster is 47 notes. The 4 KB Claude-local store, by contrast, is
required to keep an index and stay under 20 entries.

#### What to do
1. Create the skill (checklist items 1–4), scoped to the configured vault's `AI/` folder.
2. It does four things: build or refresh an index of the session notes so retrieval stops being a
   bare grep; find duplicates and superseded content and propose consolidation; find contradictions
   and stale facts and route each to its canonical home; and report what it proposes.
3. **Deletion is proposed, never performed** unless the operator confirms in the same conversation.
   `brain-memory` forbids deletion outright today; this skill is the narrow, explicit exception and
   must say so, with the reason and the confirmation requirement, rather than quietly overriding it.
4. **Record the trigger policy** the operator asked about: explicit invocation, plus one bounded
   self-check on the existing write path that reports when curation is due and never curates by
   itself. A self-invoking curator that deletes is the one failure this store cannot recover from.

#### Scope
- Files: `memory-curate/SKILL.md`, `memory-curate/references` (symlink), and the trigger clause in `session-wrap-up/SKILL.md` or `brain-memory/SKILL.md`

#### Definition of Done
- [ ] The skill exists with frontmatter, symlink and version-display citation
- [ ] It produces or refreshes an index for the session notes
- [ ] It proposes consolidation, contradiction resolution and routing, with evidence per item
- [ ] Deletion requires explicit operator confirmation in the same conversation, and the exception to `brain-memory`'s prohibition is written down
- [ ] The trigger policy is recorded: explicit invocation plus a bounded due-check that never acts alone
- [ ] It never writes to `Drafts/`, `Quicknotes/` or `Dashboards/`
- [ ] It does not edit `tests/fixtures/**`
- [ ] `git add memory-curate/` before running any gate

#### Edge cases
- Two notes that contradict — surface both with their dates and route the decision; never pick silently.
- A note the manifest forbids editing — propose a superseding note, which the contract already supports.
- The vault may be watched by a bot — write deliberately, as the existing rules require.

#### Test scenarios
- **Unit:** none against the live vault; use a fixture vault, as `tests/fixtures/brain-memory` already does.
- **Integration:** the brain-memory contract tests stay green.

#### Dependencies
- Blocked by: none
- Blocks: IMPL-29

---

### IMPL-22: A measurable rule for the evergreen files

**Source:** `docs/audits/operator-findings-20260819-1515-operator-experience.md#OP-22`
**Severity/Priority:** ⚠️ med.
**Workstream:** M — memory
**Reasoning tier:** high

#### Context
`Current-State.md` carries four mutually inconsistent vintages and 24,025 of 54,241 bytes of
append-only release log retaining three superseded releases side by side; `Environment.md` carries
four date-stamped incident narratives on the read path meant for current infrastructure facts,
duplicating a session note. The skill's own rule — correct in place, do not append next to the stale
claim — is not being applied, and `grep -ci 'consolidat' brain-memory/SKILL.md` returns `0`, so no
procedure exists to apply it.

#### What to do
1. Decide between a per-fact structure (a folder of single-fact notes per evergreen subject) and an
   enforced consolidation rule on the current single files — **on the evidence, not preference**:
   the note corpus proves the per-note shape scales at 338 notes with zero dangling refs, and the
   evergreen files prove the single-file shape does not. Record the decision and its reason.
2. Whichever is chosen, give it a **measurable** rule, because "keep it current" has been the rule
   all along and produced this. Name what is measured — for example a per-fact date, a ceiling on
   historical content, or a rule that a superseded item is replaced rather than appended — and how
   the measurement is read.
3. Write the procedure into `brain-memory/SKILL.md` so the rule has a home, and let `IMPL-21` be the
   thing that applies it periodically.
4. Do not rewrite the vault's history as part of this card; producing the rule is the deliverable.

#### Scope
- Files: `brain-memory/SKILL.md`

#### Definition of Done
- [ ] The decision between per-fact structure and enforced consolidation is recorded with its reason
- [ ] The rule names what is measured and how the measurement is read
- [ ] `grep -ci "consolidat" brain-memory/SKILL.md` is non-zero
- [ ] No vault content is rewritten by this card
- [ ] Existing tests pass

#### Edge cases
- A fact with no date — the rule must say what happens rather than assuming one.
- A file that is legitimately long — size alone is not the measure; supersession and vintage are.

#### Test scenarios
- **Integration:** `tests/test_brain_memory_contract.py` stays green.

#### Dependencies
- Blocked by: none
- Blocks: nothing

---

### IMPL-23: The always-read cost figure

**Source:** `docs/audits/operator-findings-20260819-1515-operator-experience.md#OP-23`
**Severity/Priority:** 💡 low
**Workstream:** A — memory cost figure
**Reasoning tier:** economy

#### Context
`brain-memory/SKILL.md` tells every agent the always-read core is "~23 KB"; the two files it names
measure 46,927 B today. The figure was written when the skill was created and never remeasured — the
file that decides how much context to spend carries the stalest fact in it.

#### What to do
Either remeasure and state the current figure with the date it was measured, or replace the constant
with the command that derives it. Prefer the derived form: a constant here goes stale silently, and
this is the second time the toolkit has paid for exactly that.

#### Scope
- Files: `brain-memory/SKILL.md`

#### Definition of Done
- [ ] The always-read cost is either a dated remeasurement or a derivation
- [ ] `grep -c "~23 KB" brain-memory/SKILL.md` returns `0`
- [ ] Existing tests pass

#### Edge cases
- The figure differs per machine because the vault differs — that is an argument for the derived form; say so.

#### Test scenarios
- **Integration:** the skill behaviour sweep stays green.

#### Dependencies
- Blocked by: none
- Blocks: nothing

---

### IMPL-24: The wrap-up runs the note linter

**Source:** `docs/audits/operator-findings-20260819-1515-operator-experience.md#OP-24`
**Severity/Priority:** 💡 low
**Workstream:** D — session-wrap-up
**Reasoning tier:** standard

#### Context
`brain-memory/SKILL.md` tells the writer to check what it wrote with the read-only session-quality
check, but `grep -c 'session-quality' session-wrap-up/SKILL.md` returns `0`, and five post-cutover
notes in the live vault are missing the mandatory routing table it would have failed on.

#### What to do
Run the check in the same phase that writes the note, and report its result inline. A failure means
fix the note before finishing, not file a finding.

#### Scope
- Files: `session-wrap-up/SKILL.md`

#### Definition of Done
- [ ] The vault-writing phase names and runs the check
- [ ] Its result is reported inline
- [ ] A failure blocks finishing the phase until the note is fixed
- [ ] Existing tests pass

#### Edge cases
- The checker is absent on this machine — say so and continue; it is a check, not a gate on the vault.

#### Test scenarios
- **Integration:** `tests/test_brain_memory_setup_contract.py` stays green.

#### Dependencies
- Blocked by: none
- Blocks: nothing

---

### IMPL-25: A re-measurement step for an aged finding

**Source:** `docs/audits/operator-findings-20260819-1515-operator-experience.md#OP-25`
**Severity/Priority:** ❌ crit.
**Workstream:** N — lifecycle decay
**Reasoning tier:** high

#### Context
`grep -ci 'decay'` and `grep -ci 're-measure'` over the lifecycle contract both return `0`. The
measured failure the contract was waiting for now exists: the 2026-08-19 triage closed 46 of 70 refs
as `landed` because the defect no longer reproduced — 66% of that backlog, twelve criticals among
them, unlooked-at for two weeks — and the open set still carries 82 refs with no guide at a median
age of 14 days. The only escape today is a hand-run six-batch triage.

#### What to do
1. Add a defined **re-measurement** step to `references/review-lifecycle.md`: for a finding whose
   expected-effect observable can be read now, read it, and route the result — still reproducing
   means it is ordinary open work; no longer reproducing is the evidence a `landed` row already
   requires, with its commit, command and reading.
2. **Not an auto-close.** Nothing here closes a finding on age; closure stays a `verified` outcome
   or an operator-confirmed decision row, exactly as now. Say that explicitly, because the previous
   round declined the auto-close for good reasons that still hold.
3. Make it cheap and repeatable: an aged ref carries its own `Read how`, so the step is running a
   command the finding already published. Name where the step is invoked from — the natural home is
   the same place the open set is derived.

#### Scope
- Files: `references/review-lifecycle.md`

#### Definition of Done
- [ ] The contract names a re-measurement step, its input, and how each result routes
- [ ] It closes nothing by age and says so
- [ ] It reuses each finding's own published observable rather than inventing one
- [ ] The invocation point is named
- [ ] Added bytes measured against every family reading the file
- [ ] Full Python suite green

#### Edge cases
- A finding whose observable is inadmissible — the step reports that as a defect of the finding, which `outcome-review` already handles; it does not guess.
- A finding whose observable needs a manual reading — allowed, on the reproducibility bar the contract already sets.

#### Test scenarios
- **Integration:** `ContextCostTests`; the lifecycle file is on the tightest paths.

#### Dependencies
- Blocked by: none
- Blocks: nothing

---

### IMPL-26: A byte term in the cost estimate

**Source:** `docs/audits/operator-findings-20260819-1515-operator-experience.md#OP-26`
**Severity/Priority:** ⚠️ med.
**Workstream:** C — review-cycle small edits
**Reasoning tier:** standard

#### Context
`grep -ci 'bytes' review-cycle/SKILL.md` returns `0`, so a 174,468 B guide and an 8,000 B guide cost
the same in the estimate the operator approves. Nothing caps what the flow emits: the payload budget
caps instruction bytes and the context budget caps what an invocation reads, while the largest
tracked guide is 3.5× the hard cap that applies to a skill file.

#### What to do
1. Add a byte term to the printed cost estimate — at minimum the current guide's size and the
   mandatory context each dispatched session must read, both of which are measurable before
   implementation starts.
2. State a ceiling for emitted artifacts, or record an explicit decision not to have one. Either is
   acceptable; silence is not, because silence is what produced a 174 KB guide.

#### Scope
- Files: `review-cycle/SKILL.md`, optionally `tools/skill_payload_budget.py` if a ceiling is gated

#### Definition of Done
- [ ] The cost estimate carries a byte term with a stated derivation
- [ ] A ceiling for emitted artifacts exists, or the decision not to have one is recorded with its reason
- [ ] `python3 tools/skill_payload_budget.py` passes
- [ ] Existing tests pass

#### Edge cases
- A guide that does not exist yet at estimate time — the existing rule already defers that one value visibly; do the same for bytes.
- A gated ceiling would make an existing artifact illegal — committed artifacts are immutable, so any gate must apply to new artifacts only.

#### Test scenarios
- **Integration:** if a gate is added, it must pass on the current tree without editing a committed artifact.

#### Dependencies
- Blocked by: none
- Blocks: nothing

---

### IMPL-27: The zero-downgrade verification decision

**Source:** `docs/audits/operator-findings-20260819-1515-operator-experience.md#OP-27`
**Severity/Priority:** 💡 low
**Workstream:** B — delivery leaf skills
**Reasoning tier:** standard

#### Context
Verification reports are 130 files and 3,477,273 B — 32% of all documentation bytes, averaging
26,748 B — and roughly two thirds recorded no card downgrade at all. `outcome-review` faced this
question and deliberately kept the full report for an empty run; `impl-verify` never made the
decision — `grep -ci 'empty run' impl-verify/SKILL.md` returns `0`.

#### What to do
Make the decision explicitly in `impl-verify/SKILL.md`: either define a short form for a round with
no downgrade and no `IV-nn`, naming exactly what it still must carry (per-card rows, the gate
evidence, the Handoff), or record why the full form is worth its bytes, as `outcome-review` did. Do
not drop any measurement from the verification itself — this is about the report, not the work.

#### Scope
- Files: `impl-verify/SKILL.md`

#### Definition of Done
- [ ] The skill states either a short form with its mandatory content, or the reason the full form stays
- [ ] No measurement is removed from the verification procedure
- [ ] `python3 tools/skill_payload_budget.py` passes
- [ ] Existing tests pass

#### Edge cases
- A round with no downgrade but an emitted `IV-nn` — never short; the short form is for a clean round only.
- A short form must still let a later reader see what was checked; a report nobody can audit saves the wrong bytes.

#### Test scenarios
- **Integration:** the verification template contract stays green.

#### Dependencies
- Blocked by: none
- Blocks: nothing

---

### IMPL-28: The payload target — raise it or refactor

**Source:** `docs/audits/operator-findings-20260819-1515-operator-experience.md#OP-28`
**Severity/Priority:** ⚠️ med.
**Workstream:** P — integration
**Reasoning tier:** high
**Needs a decision:** yes — raise `TARGET_BYTES` with a recorded measurement, or refactor the delivery family so shared contract lives in shared references. This card assembles the evidence, states the recommendation, and stops for the operator's answer before changing policy.

#### Context
Four delivery skills sit inside 118 bytes of the 30,000 B target — `start-impl` 29,969 B,
`review-cycle` 29,947 B, `impl-verify` 29,902 B, `impl-guide` 29,882 B — and they are the only four
in that band. Four independent files converging on one limit within 0.4% is the limit deciding the
design, not four coincidences. The repository's own ranking puts moving detail off the mandatory
path ahead of recording a new ceiling, which is right when prose can shrink without losing a rule —
it was never meant to be applied four times to text that *is* the contract. The other answer already
has a mechanism: `TARGET_EXEMPTIONS` carries a reviewed entry whose reason opens with a live
re-measured byte figure, and the 50,000 B hard cap is separate and unwaivable.

#### What to do
1. Run last, after every other card in this guide has changed those files: the numbers this card
   decides on are the post-round ones.
2. Measure and print the four files, the target, the hard cap, and each one's headroom.
3. Recommend one of the two answers with its reason: raising the target (with the measurement that
   justifies it, in the form `TARGET_EXEMPTIONS` already uses) or refactoring the family so the
   shared delivery contract lives in shared references and each skill carries only its own part.
4. Put the recommendation to the operator and stop. When raising is chosen, implement it here and
   record the measurement. When refactoring is chosen, emit it as a new finding rather than doing it
   inside this guide — a family-wide refactor is its own round and would conflict with every card
   above.
5. The hard cap does not move either way.

#### Scope
- Files: `tools/skill_payload_budget.py`, and the three documented budget regions if the target changes
- New files: none

#### Definition of Done
- [ ] The four sizes, the target, the cap and the headroom are measured after all other cards and printed
- [ ] A recommendation with its reason is stated and put to the operator
- [ ] If raising is chosen: the constant moves, the measurement is recorded where the budget is defined, and the three documented copies stay byte-identical
- [ ] If refactoring is chosen: a new finding is emitted and nothing is refactored in this guide
- [ ] `HARD_CAP_BYTES` is unchanged
- [ ] `python3 tools/skill_payload_budget.py` passes and the full Python suite is green

#### Edge cases
- Another card's edits push a file over the target before this card runs — that is the evidence, not a failure; record it.
- The quality-gate block is mirrored in three documents and pinned byte-identical; changing a constant means changing all copies.

#### Test scenarios
- **Unit:** `tests/test_skill_payload_budget.py` against the chosen constant.
- **Integration:** `test_every_documented_gate_block_copy_is_identical` if any documented figure moves.

#### Dependencies
- Blocked by: every other card in this guide
- Blocks: nothing

---

### IMPL-29: Batched fixture and inventory integration

**Source:** `docs/audits/operator-findings-20260819-1515-operator-experience.md#OP-04`, `#OP-05`, `#OP-07`, `#OP-11`, `#OP-13`, `#OP-15`, `#OP-17`, `#OP-21`
**Severity/Priority:** ⚠️ med.
**Workstream:** P — integration
**Reasoning tier:** high

#### Context
Seven cards create a skill directory and one adds a routing contract. Every one of them owes a
family entry, a routing brief, possibly a context-budget key, and a row in three inventories — and
the routing `measured` block must be re-derived after *each* new description, because a new
description changes every shared token's document frequency and moves ratios for briefs nobody
edited. Paying that seven times is seven re-derivations of the same corpus; paying it once, at the
end, is one. This card is the reason the skill cards are forbidden to touch `tests/fixtures/**`.

#### What to do
1. Add every new skill to `families.json` — a family or `unassigned`, plus a `gaps` reason when it
   is not an evidence skill and a `routing_gaps` reason when it wins no brief.
2. Add at least one routing brief per new skill, plus the mid-flight continuation brief `IMPL-04`'s
   wording needs, each with `family`, `brief`, `language` and `expected`.
3. Re-derive the whole `measured` block **once**, including every existing `known_limit` measurement
   and every `allowances` reason. Do not adjust the ratio threshold to make a brief pass — a named
   allowance is the mechanism; a threshold change is not.
4. Update `context-budget.json` only where a new skill becomes its family's maximum. `delivery` has
   34 B of headroom and its maximum is asserted as a Python literal, so a delivery-family newcomer
   that outweighs `review-cycle` also needs that assertion updated and a remeasurement-history entry
   whose component arithmetic sums exactly.
5. Add every new skill to `README.md` `## Skills`, `AGENTS.md` `## Skills` and `CLAUDE.md`
   `## Skill map` — region-scoped, so a mention elsewhere does not count — and update CLAUDE.md's
   "20 discovered skills" prose, which no test guards.
6. Stage everything, then run **both** gate blocks whole: the full Python suite and the Node suite.
   The two read each other's files — a Python-only round has already shipped a reddened Node
   contract test, and the reverse — so a round gated in one language commits the other's breakage.
   Node 22 must be on `PATH` for both the nested coverage run and the reporter contract.

#### Scope
- Files: `tests/fixtures/skill-behaviour/families.json`, `tests/fixtures/skill-behaviour/routing-briefs.json`, `tests/fixtures/skill-behaviour/context-budget.json`, `tests/test_skill_behaviour.py` (only if a delivery maximum moves), `README.md`, `AGENTS.md`, `CLAUDE.md`

#### Definition of Done
- [ ] Every installed skill is declared in a family or explicitly unassigned
- [ ] Every new skill is the expected winner of at least one brief, or carries a `routing_gaps` reason
- [ ] The `measured` block equals a live re-derivation, including every `known_limit`
- [ ] No ratio threshold was changed; any drift is handled by a named allowance with its reason
- [ ] Family ceilings hold, and any new family maximum is recorded with its rationale
- [ ] All three inventory regions name every new skill, and the discovered-skill count in CLAUDE.md prose is current
- [ ] `python3 references/finding_guard.py check --root . --base HEAD` passes
- [ ] The full Python gate block **and** the full Node gate block are green on Node 22

#### Edge cases
- A new skill that wins no brief — legal, with a recorded `routing_gaps` reason; not a reason to weaken a brief.
- A new description that pushes an unrelated skill over the ratio threshold — expected arithmetic, fixed by a named allowance for that skill.
- A new family — it owes its own ceiling, its own Polish brief and its own paraphrase brief.

#### Test scenarios
- **Unit:** `RoutingTests`, `ContextCostTests`, `test_every_discovered_skill_is_named_in_each_documents_inventory_region`.
- **Integration:** both gate blocks, whole, in both languages.

#### Dependencies
- Blocked by: IMPL-04, IMPL-05, IMPL-07, IMPL-11, IMPL-13, IMPL-15, IMPL-17, IMPL-21
- Blocks: IMPL-28

---

## New Patterns This Guide Introduces

| Pattern | Created by | Location | Used by |
|---|---|---|---|
| A reviewable specification that is not a lifecycle artifact | IMPL-05 | `operator-brief/` | IMPL-06 |
| Labelled expansion — proposed content separated from what was asked | IMPL-05 | `operator-brief/` | IMPL-06 |
| Runtime derivation of skill purpose from frontmatter, never a copy | IMPL-07 | `toolkit-help/` | IMPL-29 |
| Finding-class glossary as the single vocabulary source | IMPL-08 | `references/review-lifecycle.md` | IMPL-07, IMPL-10 |
| Conditional pillar citation — reach without paying on the mandatory path | IMPL-16 | `extended-code-review/SKILL.md` | future pillars |
| Card wave field and report delivery-round line | IMPL-18 | `impl-guide`, `start-impl`, `impl-verify` | IMPL-17 |
| Bounded vault read on the shared memory path | IMPL-20 | `references/memory-schema.md` | every skill citing it |
| Proposal-only artifact outside the lifecycle directories | IMPL-10 | `docs/proposals/` | future proposals |
| Batched fixture re-measurement for a multi-skill round | IMPL-29 | `tests/fixtures/skill-behaviour/` | all seven new-skill cards |

Cards that create patterns run before the cards that use them; the execution plan reflects it.

## Execution plan

Runtime and workspace mode: resolved at execution time per `references/runtime-execution.md`.
Guide execution waves are composed by tier and start profile — one combination per wave, cheapest
first — then split by file ownership inside each wave. All waves remain inside this guide's initial
`/start-impl` attempt; no wave alone consumes or increments `delivery_round`. That attempt's fresh
verify completes one round; a dirty exact repair starts the next one, while outcome consumes none.
Each agent below owns exactly the files listed for it; no path is owned by two agents in the same
wave, and no agent line carries a tier range.

### Guide execution wave 1 — `economy` (parallel)
- **Agent 1 — Workstream A: memory cost figure** — IMPL-23 — files: `brain-memory/SKILL.md` — complexity: S — reasoning: economy

### Guide execution wave 2 — `standard` (parallel; after wave 1)
- **Agent 2 — Workstream B: delivery leaf skills** — IMPL-03, IMPL-27 — files: `start-impl/SKILL.md`, `impl-verify/SKILL.md` — complexity: S — reasoning: standard
- **Agent 3 — Workstream C: review-cycle edits and the help skill** — IMPL-04, IMPL-07, IMPL-26 — files: `review-cycle/SKILL.md`, `toolkit-help/*` — complexity: M — reasoning: standard
- **Agent 4 — Workstream D: session wrap-up** — IMPL-14, IMPL-19, IMPL-24 — files: `session-wrap-up/SKILL.md` — complexity: M — reasoning: standard
- **Agent 5 — Workstream E: lifecycle glossary** — IMPL-08 — files: `references/review-lifecycle.md` — complexity: S — reasoning: standard
- **Agent 6 — Workstream F: README and card field** — IMPL-09, IMPL-12 — files: `README.md`, `impl-guide/SKILL.md` — complexity: S — reasoning: standard

### Guide execution wave 3 — `high` (parallel; after wave 2)
- **Agent 7 — Workstream H: delivery contract and authoring owner** — IMPL-01, IMPL-02, IMPL-05, IMPL-06, IMPL-18 — files: `references/goal-loop.md`, `references/runtime-execution.md`, `review-cycle/SKILL.md`, `impl-guide/SKILL.md`, `start-impl/SKILL.md`, `impl-verify/SKILL.md`, `references/review-cycle-change-entry.md`, `references/operator-intake-research.md`, `operator-brief/*`, `references/finding_guard.py`, `tests/test_review_cycle_change_brief_contract.py`, `tests/test_lightweight_contract.py`, `tests/test_finding_guard.py` — complexity: XL — reasoning: high
- **Agent 8 — Workstream I: guide-me** — IMPL-11 — files: `guide-me/*` — complexity: M — reasoning: high
- **Agent 9 — Workstream J: handover** — IMPL-13 — files: `handover/*` — complexity: M — reasoning: high
- **Agent 10 — Workstream K: pragmatic review and its pillar** — IMPL-15, IMPL-16 — files: `pragmatic-review/*`, `references/pragmatic-review-areas.md`, `extended-code-review/SKILL.md` — complexity: L — reasoning: high
- **Agent 11 — Workstream L: progress status** — IMPL-17 — files: `progress-status/*` — complexity: L — reasoning: high
- **Agent 12 — Workstream M: shared memory** — IMPL-20, IMPL-21, IMPL-22 — files: `references/memory-schema.md`, `brain-memory/SKILL.md`, `memory-curate/*` — complexity: L — reasoning: high
- **Agent 13 — Workstream N: lifecycle decay** — IMPL-25 — files: `references/review-lifecycle.md` — complexity: M — reasoning: high
- **Agent 14 — Workstream O: naming proposal** — IMPL-10 — files: `docs/proposals/*` — complexity: L — reasoning: high

### Guide execution wave 4 (sequential) — Integration
- **Agent 15 — Workstream P: integration** — IMPL-29, then IMPL-28 — files: `tests/fixtures/skill-behaviour/*`, `tests/test_skill_behaviour.py`, `README.md`, `AGENTS.md`, `CLAUDE.md`, `tools/skill_payload_budget.py` — complexity: L — reasoning: high
- One re-derivation of the routing corpus for all seven new descriptions; then the payload-target decision measured on the post-round sizes; then both gate blocks whole, in both languages, on Node 22.

| Guide execution wave | Agents | Cards | Complexity | Reasoning | Start profile | Dependencies |
|---|---|---|---|---|---|---|
| 1 | 1 | 1 | S | economy | default | none |
| 2 | 5 | 11 | M | standard | default | wave 1 |
| 3 | 8 | 15 | XL | high | default | wave 2 |
| 4 | 1 sequential | 2 + integration | L | high | default | wave 3 |

Every wave is single-tier; no wave keeps a mixed bundle, so no uplift line is owed.

**Two ownership notes the executor must respect.** `review-cycle/SKILL.md`,
`references/review-lifecycle.md`, `impl-guide/SKILL.md`, `start-impl/SKILL.md`,
`impl-verify/SKILL.md` and `brain-memory/SKILL.md` are each edited in two different waves. That is
legal because waves are sequential, and illegal to collapse: moving any of those cards into a
neighbouring wave puts two agents in one file. And no card outside wave 4 may touch
`tests/fixtures/skill-behaviour/**` — the seven new-skill cards will therefore leave the routing and
family fixtures failing until `IMPL-29` runs, which is expected, stated, and the whole reason the
integration wave exists. A wave-2 or wave-3 agent runs the tests its own scope reaches and reports
the fixture-dependent failures as expected rather than as its own breakage.

## Handoff
- Source: `docs/audits/operator-findings-20260819-1515-operator-experience.md`
- Scope: `docs/audits/operator-findings-20260819-1515-operator-experience.md#{OP-01,OP-02,OP-03,OP-04,OP-05,OP-06,OP-07,OP-08,OP-09,OP-10,OP-11,OP-12,OP-13,OP-14,OP-15,OP-16,OP-17,OP-18,OP-19,OP-20,OP-21,OP-22,OP-23,OP-24,OP-25,OP-26,OP-27,OP-28}`
- State: `planned`
- Evidence: `uncommitted`
- Next: `/start-impl docs/impl-guides/operator-findings-20260819-1515-operator-experience-impl-guide-20260819-1526.md`
