*plumbrule v12.0.1*

# Implementation guide — raise the payload target to 43,900, deliberately below the cliff

**Toolkit version:** 12.0.1
**Source:** `docs/audits/operator-findings-20260904-1619-payload-target-blocks-work.md`
**Generated:** 2026-09-04 16:24:31 CEST
**Severity filter:** high
**Start profile:** default
**Target:** /Users/botmateusz/workspaces/claude/claude-skills
**Base commit:** `5bec20f`

## What this guide carries

`OP-01` only. `OP-02` clears the `high` floor at `medium` and is **deliberately not carried**: its
own outcome text says the extraction happens "in their own round", and the source's Handoff records
why — the raise must not be mistaken for the extraction, and bundling them would let one green run
report both as delivered. `OP-02` stays open and is the booked follow-up.

Nothing is proposed for rejection and nothing as `landed`: both source readings re-run verbatim at
this base return their emission values with both negative controls passing.

**Subject-recurrence count (impl-guide Step 1.7).** The subject is *the SKILL.md payload target*.
Walked back: it has been raised **twice** — 30,000 → 33,000 (`IMPL-28`, 2026-08-19) and 33,000 →
37,000 (2026-09-03, `operator-findings-20260903-0825-payload-target-saturated.md#OP-01`), plus one
`IV-19` re-record of the second raise's inputs. **Two prior cycles on this exact subject, both
converged, and the second one left a written instruction against a third.** The recurrence gate
therefore **fires**, and this is the operator question it owes — already answered, in the source
finding's own `OP-01`, by measuring the instruction rather than obeying or ignoring it. The card
below carries that answer into the record; it is not free to omit it.

## This guide must not run before `merged-review-v7` wave 4

`CLAUDE.md` is in this card's declared set **and** in the declared set of
`merged-review-v7-impl-guide-20260904-1216.md#IMPL-4`, which was still executing when this guide was
written. A `- Blocked by:` declaration cannot cross a guide boundary, so the constraint is stated
here: **wait for `IMPL-4` to land and integrate before starting.** `IMPL-4` also re-records
`tests/fixtures/skill-behaviour/context-budget.json`, which this card does not touch, so the two
never contend on that file — the collision is `CLAUDE.md` alone.

## Test baseline

`Ran 2506 tests in 333.4s across 51 modules (2 failed)` from `python3 tools/concurrent_test_run.py`
with Node 22 on `PATH`, at `8528e24c9442c741b95e441cfbc0e20930bab222` — well behind this base.
Recorded as the last known figure and explicitly not a claim about this base; `/start-impl`
re-measures it. No Definition of Done bullet is pinned to it.

The two red modules are `tests.test_report_content_contract` and
`tests.test_gate_reader_scope_contract`, both red over defects of immutable artifacts, both
operator-reserved. **This card widens or creates no baseline for either.**

---

### IMPL-1: Raise the target to 43,900 and record why that number and not the formula's

**Source:** `docs/audits/operator-findings-20260904-1619-payload-target-blocks-work.md#OP-01`
**Severity/Priority:** high
**Workstream:** A — payload target
**Wave:** 1
**Reasoning tier:** standard
**Test baseline:** `Ran 2506 tests in 333.4s across 51 modules (2 failed)` — `python3 tools/concurrent_test_run.py` with Node 22 on `PATH`, recorded at `8528e24c9442c741b95e441cfbc0e20930bab222`, well behind this guide's base; re-measure at the executing base. The two operator-reserved red modules are out of scope.

#### Context

`start-impl/SKILL.md` is 36,985 B against a 37,000 B target. Nothing in it is deletable, and the
remedy the tool records for this moment measures a different quantity. The source finding carries
the full measurement; this card carries the edit.

**The number is 43,900 and the reason is a cliff, not a preference.** `design-prototype/SKILL.md` is
43,942 B and is the single `TARGET_EXEMPTIONS` entry. `stale_exemptions` fails the run on
`item.bytes <= TARGET_BYTES`, so **any target at or above 43,942 makes that entry stale**, forces
its deletion, and makes `design-prototype` the binding non-exempt skill — the one file this
repository has recorded as unable to shrink, because two contract suites pin PHASE 0/6/9/11/12.
Its historical maximum is 44,021 B, so at 44,400 it would sit 379 B above a size it has already had.

Simulated over `tests.test_skill_payload_budget`, `tests.test_version_consistency` and
`tests.test_tests_review_contract` — 124 tests, baseline 2 failures — by assigning
`spb.TARGET_BYTES` in process and reloading the modules:

| target | failures + errors | binding skill | exemption |
|---|---|---|---|
| 41,000 (the formula) | 5 | `start-impl` | intact |
| **43,900** | **5** | `start-impl` | **intact** |
| 44,400 | 11 | `design-prototype` | stale |
| 44,400, exemption emptied | 15 | `design-prototype` | deleted |

43,900 buys `start-impl` 6,915 B against 41,000's 4,015 B, for the same five-failure change-set.
The three extra failures over baseline are the three published mirrors disagreeing with the
constant — which is precisely what this card fixes.

#### Reading at guide time

`Read how` (copied verbatim from the source report; run from the repository root):

`python3 -c "import json,subprocess,sys;sys.path.insert(0,'.');import tools.skill_payload_budget as spb;d=json.loads(subprocess.run(['python3','tools/skill_payload_budget.py','--json'],capture_output=True,text=True).stdout);ex=set(spb.TARGET_EXEMPTIONS);ne=[m for m in d if m['skill'] not in ex];top=max(ne,key=lambda m:m['bytes']);alltop=max(d,key=lambda m:m['bytes']);print({'headroom_of_largest_non_exempt_bytes':spb.TARGET_BYTES-top['bytes'],'largest_non_exempt':top['skill'],'control_exempt_skill_is_not_the_subject':alltop['skill']!=top['skill'],'target_bytes':spb.TARGET_BYTES})"`

`Value at emission`: `{'headroom_of_largest_non_exempt_bytes': 15, 'largest_non_exempt': 'start-impl', 'control_exempt_skill_is_not_the_subject': True, 'target_bytes': 37000}`
— re-run verbatim at this guide's base and unchanged.

#### What to do

1. `tools/skill_payload_budget.py:75` — `TARGET_BYTES = 37_000` becomes `TARGET_BYTES = 43_900`.
2. Add a **third dated entry** to the comment block that ends at line 74, in the shape the two
   existing entries already use — read them and follow their structure rather than this list.
   It must record, and none of these is optional:
   - **That the number is an operator decision taken against the measurement**, in those terms.
     The `30,000 -> 33,000` entry already describes itself that way; this is the same shape. Both
     formula inputs reproduce today and **both give 41,000** — record both commands and both
     results, then record that 43,900 was chosen instead and why.
   - **The answer to the standing objection on line 70** (*"the next occurrence should split the
     delivery family instead"*). Do not delete or soften that line — it is a record of what was
     believed then. State what was measured against it: it addresses the per-family context ceiling
     while this constraint is one file's length, `delivery` sits at 67.8% of its ceiling, and this
     repository already recorded that conflation as `IV-11` and guards it in `per_file_claim_defects`.
   - **The cliff at 43,942** and why the number sits below it.
   - **What did not move:** `HARD_CAP_BYTES` stays 50,000 with no waivers; `TARGET_EXEMPTIONS` keeps
     its single entry, and at 43,900 `design-prototype` at 43,942 B stays above target so it does
     not go stale — check that rather than assuming it.
   - **The booked follow-up:** `OP-02`, deferred to its own round, and that this raise does not
     discharge `docs/audits/operator-decisions-20260903-0839.md`'s committed `landed` row.
3. Update the three published mirrors, each of which also carries now-wrong provenance:
   - `CLAUDE.md:390` — `` `SKILL.md` target: 37,000 bytes, raised from 33,000 at commit `18ede85` ``
   - `AGENTS.md:112` — same sentence
   - `README.md:223` — `The skill-body target is 37,000 bytes — raised from 33,000 at commit `18ede85``
   The figure becomes 43,900 and the provenance must name the new prior value (37,000), this
   raise's own commit, and the `OP-01` source path. `test_every_gate_document_publishes_the_live_payload_target`
   reddens the instant the constant and any document disagree, so all four land in one commit.
4. **Edit no test.** All three modules derive from the constant and gain headroom; simulation
   confirms 5 failures at 43,900, exactly the 2 pre-existing plus the 3 mirrors. If any test needs
   editing, stop and report it as a plan defect — it would mean the simulation was wrong.

Follow the pattern in: the two existing dated entries in the same comment block, particularly the
second one's `IV-19 re-record` paragraph, which is how this repository records an input that no
longer reproduces.

#### Scope

- Files: `tools/skill_payload_budget.py`, `CLAUDE.md`, `AGENTS.md`, `README.md`
- New files: none
- Dependencies: `merged-review-v7-impl-guide-20260904-1216.md#IMPL-4` must have landed (`CLAUDE.md`)

#### Definition of Done

- [ ] The source reading returns `headroom_of_largest_non_exempt_bytes` of 6,915 with
      `largest_non_exempt` still `start-impl`, `control_exempt_skill_is_not_the_subject` `True`,
      and `target_bytes` 43,900.
- [ ] `python3 tools/skill_payload_budget.py` exits 0 and still reports `design-prototype` as
      `exempt-over-target` — the exemption did not go stale.
- [ ] `python3 -m unittest tests.test_skill_payload_budget tests.test_version_consistency tests.test_tests_review_contract`
      shows exactly the 2 pre-existing failures and no others, with no test file modified
      (`git diff --name-only` names no path under `tests/`).
- [ ] The comment block's new entry records all five items of step 2, and line 70's objection is
      still present and answered rather than deleted. Mutate the answer away and measure which
      tests redden — if none do, say so: it is an unguarded record, not a passing bullet.
- [ ] `python3 references/finding_guard.py check --root . --base HEAD` exits 0; `ruff format
      --check`, `ruff check` and `mypy` each pass, run once.

#### Edge cases

- **`start-impl` grew between this guide and execution.** Re-run the reading first. If the largest
  non-exempt skill is no longer `start-impl`, or is already above 43,900, stop and report — the
  number was derived from a tree that has moved.
- **`design-prototype` grew past 43,900.** Then the exemption is not stale but the file is over
  target with a recorded figure that no longer matches; `stale_exemptions`' second condition fires.
  Report it rather than editing the exemption reason, which is a separate reviewed record.
- **A test does need editing.** Stop. The simulation said none would; a disagreement means the
  simulation was wrong and the plan is defective, which is a report, not a repair.

#### Test scenarios

- **Unit:** the tool exits 0, reports `design-prototype` as exempt, and no skill is over target.
- **Unit:** all three published documents carry 43,900 inside their budget regions.
- **Mutation:** set one document's figure back to 37,000; measure the reddened set by name.
- **Mutation:** remove the new comment entry's answer to line 70; measure and report the reddened
  set, which is expected to be empty.

#### Dependencies

- Blocked by: `merged-review-v7#IMPL-4` — cross-guide, declared in prose above
- Blocks: nothing

---

## Execution plan

Resolve runtime and workspace mode per `references/runtime-execution.md`. One card, one wave, one
agent.

### Guide execution wave 1 (sequential)
- **Agent 1 — Workstream A: payload target** — IMPL-1 — files: `tools/skill_payload_budget.py`, `CLAUDE.md`, `AGENTS.md`, `README.md` — complexity: S — reasoning: standard

| Guide execution wave | Agents | Cards | Complexity | Reasoning | Start profile | Dependencies | Target repository | Fast lane | Wave lane | Full lane |
|-------|--------|-------|------------|-----------|---------------|---------------|--------------------|-----------|-----------|-----------|
| 1 | 1 | 1 | S | standard | default | `merged-review-v7` wave 4 (cross-guide) | `/Users/botmateusz/workspaces/claude/claude-skills` | `full — references/gate-depth.md admits no gate point below full` | `full — references/gate-depth.md admits no gate point below full` | `python3 tools/concurrent_test_run.py` |

The three lane cells are the target repository's own declaration, read rather than invented:
`references/gate-depth.md` `## Admission and demotion` records that the seeded-defect recall
comparison "has been run once for this repository, and no gate point earned a depth below `full`",
so both shallow lanes fall back to `full` with that reason. A recorded command stays inert data
unless `/start-impl` receives the per-invocation opt-in for project-supplied execution.

## Handoff
- Source: `docs/audits/operator-findings-20260904-1619-payload-target-blocks-work.md`
- Scope: `docs/audits/operator-findings-20260904-1619-payload-target-blocks-work.md#OP-01`
- State: `planned`
- Evidence: `5bec20f` — both source readings re-run verbatim at that commit return their emission values, both negative controls passing.
- Next: `/start-impl docs/impl-guides/operator-findings-20260904-1619-payload-target-impl-guide-20260904-1624.md` — **only after `merged-review-v7` wave 4 has landed**
