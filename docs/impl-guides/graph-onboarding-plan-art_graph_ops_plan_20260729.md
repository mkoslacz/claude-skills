# Implementation Guide — Graph onboarding, review surfacing, and graph cost

- **Source:** `docs/impl-guides/graph-onboarding-cost-art_graph_ops_proposal_20260729.md`
- **Generated:** 2026-07-29
- **Severity filter:** n/a — a proposal has no severity model; all three items became cards
- **Toolkit version:** 1.25.0

## Lineage
- **Project:** `project_claude_skills` / `github.com/mkoslacz/claude-skills`; initiative `N/A`
- **Planning run / guide artifact:** `run_graph_ops_plan_20260729` / `art_graph_ops_plan_20260729`
- **Based on:** source artifact `art_graph_ops_proposal_20260729` at `sha256:bc55476b6afea637b6167152e7e166a3df4824c0878fdeb5db42cb9fa00b86f6`, producing run `run_graph_ops_proposal_20260729`, at exact `ref_set` `repo_claude_skills` / `toolkit` → `sha256:0c5c7b8714863b64dd565c25377682c2feb43b8f517ddcd81dadfbf7defef62f`; graph frontier at planning time `evt_43c53ac0f64d5cbf94fad0fa`. Not a merged review — one operator proposal, no audit.
- **Cases:** `case_a03b6a4f25ddec588ffa68e1`, `case_9f3cd8c345601c0abb2ffaf4`, `case_e7c67a66d7ad819c15c5ff10` — all `kind: capability`; each card below names exactly one; each workstream's attempt scope is the union of its cards' cases.
- **Authority:** this immutable plan is not an attempt, integration, verification, merge, deployment, or live proof.

## Semantic retrieval
- **Semantic summary:** Plans three things the operator asked for after this session's own commands took minutes: making the routing preflight a guarantee rather than something 10 of 17 skills happen to run, putting the graph's still-open cases into every review report so a review surfaces everything rather than only what it just found, and removing the per-event whole-state deep copy that accounts for 9,479,827 `copy.deepcopy` calls and 85% of a 434-event `load_graph`.
- **Delivery state:** planned — this guide is not implementation, verification, merge, or deployment evidence.
- **Source provenance:** `docs/impl-guides/graph-onboarding-cost-art_graph_ops_proposal_20260729.md` at ref set `sha256:0c5c7b87…`
- **Retrieval terms:** routing preflight coverage; transparent graph onboarding; review report carries open cases; load_graph quadratic clone; _clone_projection per event; measured graph command cost

---

## New Patterns This Guide Introduces

| Pattern | Created by | Location | Used by |
|---------|-----------|----------|---------|
| Every skill either runs the routing preflight or carries a stated one-line reason, asserted by test | IMPL-9 | all `*/SKILL.md`, `tests/` | IMPL-9 |
| An `## Open on the graph` section in review report formats | IMPL-10 | `extended-code-review/SKILL.md`, `redo-code-review/SKILL.md` | IMPL-10 |

**Note:** IMPL-11 is independent of both and may run first; it is the one card in
this guide that changes executable behaviour.

---

## Workstream F — The preflight is a mechanism, not a guarantee

**Attempt:** attempt_go_f_universal_preflight
**Hypothesis ID:** hyp_23b7b10adc3fa57a — sha256:23b7b10adc3fa57a263c9b72760a2681f7ab84dabc6b005a1e0d5f834ba953ef
**Approach digest:** sha256:79238ab450c0a5a8aaf033599a3ad9d20c50c8e151d693c4fd8ccc326c295d16

**Hypothesis:** Making the routing preflight something every skill either runs or explicitly declines in one line turns an existing mechanism into a guarantee the operator can rely on without knowing which state their repository is in.

**Approach:** Have each of the seven skills that does not run the preflight either run it or carry a one-line stated reason, and assert that division with a test over every SKILL.md.

### IMPL-9: Every skill onboards the repository or says in one line why it does not

**Source:** `art_graph_ops_proposal_20260729`#item 1
**Case ID:** `case_a03b6a4f25ddec588ffa68e1`
**Source artifact:** `art_graph_ops_proposal_20260729` at `sha256:bc55476b…`
**Severity/Priority:** n/a — capability
**Workstream:** F — The preflight is a mechanism, not a guarantee
**Model:** opus

#### Context
Measured over all 17 `*/SKILL.md`, case-insensitively: **10 run the routing
preflight**, 7 do not — `brain-memory`, `design-prototype`, `kickstart`,
`latest-changes-review`, `learn-project`, `legal-review`, `vault-review`. The
mechanism the operator asked for already exists and covers every state:
`## Routing preflight`, `### Partial start from what the invocation has`,
`### Partial-bootstrap ingress`, and the legacy archive-to-fresh-root cutover.
What is missing is universality and a stated guarantee — and two of the seven,
`legal-review` and `vault-review`, are already listed in `CLAUDE.md` as
unobserved debt for exactly this reason.

#### What to do
1. For each of the seven, decide **run it** or **state why not**, and write the
   decision into that skill.
2. `legal-review` and `vault-review` are the two the debt list names; they audit
   a running product and a foreign vault respectively — settle whether a repo
   they observe should be a graph node, and act on the answer rather than
   restating the question.
3. `kickstart` keeps its documented exception — an empty greenfield repository is
   `### The one state that cannot be routed` — stated in one line at the entry.
4. `learn-project` and `latest-changes-review`: state the reason in one line
   each; `latest-changes-review`'s runs-anytime-on-the-diff rule is already
   documented and needs only to be visible at the entry.
5. Add to `references/lineage-v4.md` one sentence making this the operator's
   guarantee: an unmanaged or outdated repository is onboarded by whichever skill
   is invoked, and a skill that does not do so says so where it is invoked.
6. Add a test over every `*/SKILL.md` asserting each file either cites the
   routing preflight or carries the stated-reason marker — an absence test over
   the whole set, not a check of the files you edited — plus a separate assertion
   that the matcher is not vacuously empty.

#### Scope
- Files: `brain-memory/SKILL.md`, `design-prototype/SKILL.md`,
  `kickstart/SKILL.md`, `latest-changes-review/SKILL.md`,
  `learn-project/SKILL.md`, `legal-review/SKILL.md`, `vault-review/SKILL.md`,
  `references/lineage-v4.md`, `tests/`
- New files: possibly one test module
- Dependencies: none

#### Definition of Done
- [ ] All 17 skills either cite the routing preflight or carry the stated-reason
      marker — proved by a scan whose output is pasted **(record-required)**
- [ ] The test derives the set from `*/SKILL.md` on disk and asserts no file is
      in neither category
- [ ] The matcher's non-vacuity is asserted separately
- [ ] `references/lineage-v4.md` states the guarantee in the operator's terms
- [ ] The four gates pass

#### Edge cases
- A skill whose subject is not a repository at all (`brain-memory` writes a
  vault) — the stated reason is the right answer, not a preflight.

#### Test scenarios
- **Unit:** the absence test over all `*/SKILL.md`.
- **Integration:** invoke one of the seven in a repository with no ledger and
  confirm the stated behaviour is what happens.

#### Dependencies
- Blocked by: none
- Blocks: nothing

---

## Workstream G — A review reports only what that run looked at

**Attempt:** attempt_go_g_review_surfaces_graph
**Hypothesis ID:** hyp_85917491de090987 — sha256:85917491de090987afff15261398034e155b263bbab8800bddc3e84042a09038
**Approach digest:** sha256:3b21b9acd5bddbe8ab9b6b62303f2c4757261978ff583ead774535194f92cec8

**Hypothesis:** A review report that carries the graph's still-open cases beside its own findings makes the report the one place everything surfaces, which is what a review is for.

**Approach:** Add an `## Open on the graph` section to the review and re-review report formats, derived from `project-cases` over the whole graph, and pin it with an exact-string test.

### IMPL-10: Review reports carry the graph's open threads

**Source:** `art_graph_ops_proposal_20260729`#item 2
**Case ID:** `case_9f3cd8c345601c0abb2ffaf4`
**Source artifact:** `art_graph_ops_proposal_20260729` at `sha256:bc55476b…`
**Severity/Priority:** n/a — capability
**Workstream:** G — A review reports only what that run looked at
**Model:** opus

#### Context
Checked and absent. `extended-code-review/SKILL.md` contains no reference to
open cases, `project-cases`, or outstanding work. `redo-code-review/SKILL.md`
names `project-cases` once, at line 211, inside its post-report procedure — for
re-deriving `CLAUDE.md`, not for the report. The operator's point is that a
review exists to bring everything to the surface, and a report that omits what
the graph already holds open does the opposite.

#### What to do
1. Add an `## Open on the graph` section to both report formats, derived from
   `project-cases --root .` over the whole graph: every case not in an inactive
   outcome, with its kind, attempt count, evidence state and earliest
   observation.
2. Require it to be **derived at report time**, never carried from a previous
   report, and to say so.
3. State the boundary against `/open-threads`: this section reports; it admits
   nothing, triages nothing and closes nothing. Where an entry needs work, the
   route named is `/open-threads` or `/impl-guide`, not the review itself.
4. State what a review does when the graph is `ambiguous` or absent: report that
   as the section's content rather than omitting the section.
5. Pin both headings with exact-string tests, scoped between anchors, with the
   cross-reference asserted absent from the slice.

#### Scope
- Files: `extended-code-review/SKILL.md`, `redo-code-review/SKILL.md`, `tests/`
- New files: none
- Dependencies: none

#### Definition of Done
- [ ] Both report formats carry `## Open on the graph` with the derivation named
- [ ] "Derived at report time, never carried forward" stated as a refusal
- [ ] The boundary against `/open-threads` is stated in both
- [ ] The absent/ambiguous-graph behaviour is stated
- [ ] Exact-string tests scoped between anchors, with the cross-reference
      asserted absent from the slice; mutation-checked **(record-required)**
- [ ] `wc -c` on both files stays inside its band **(record-required)**
- [ ] The four gates pass

#### Edge cases
- A repository with no graph — the section says so and names the routing
  preflight, rather than being omitted.
- A very large open set — the section is a list, not a summary; truncating it
  silently would be the defect this card exists to remove, so any bound is
  stated with what it dropped.

#### Test scenarios
- **Unit:** scoped exact-string pins on both headings.
- **Integration:** the section derived against this repository's own graph.

#### Dependencies
- Blocked by: none
- Blocks: nothing

---

## Workstream H — Loading the graph is quadratic in ledger length

**Attempt:** attempt_go_h_load_graph_cost
**Hypothesis ID:** hyp_afb16f40990de164 — sha256:afb16f40990de164d9d53f22af716bf64ac9f6d285eb71e872cb8d502f9e8fe5
**Approach digest:** sha256:f14e158f6f3694301b7212daf44162c81ce7bc2246fb71494c8e3cddd27f31df

**Hypothesis:** Cloning the whole materialized state once per event is the quadratic term, so cloning only where a branch genuinely needs an independent projection removes it without changing what the graph computes.

**Approach:** Establish where `_clone_projection` is actually required, replace the per-event whole-state deep copy, and gate the result on a measured load time over the existing 434-event ledger with the test suite unchanged.

### IMPL-11: `load_graph` stops deep-copying the whole state once per event

**Source:** `art_graph_ops_proposal_20260729`#item 3
**Case ID:** `case_e7c67a66d7ad819c15c5ff10`
**Source artifact:** `art_graph_ops_proposal_20260729` at `sha256:bc55476b…`
**Severity/Priority:** n/a — capability
**Workstream:** H — Loading the graph is quadratic in ledger length
**Model:** opus

#### Context
Measured on this repository's ledger at 434 events:

| step | time |
|---|---|
| raw read of all 434 event files | 0.29 s |
| read + `json.loads` | 0.06 s |
| `check_registered_documents` over 82 documents | 0.42 s |
| `load_graph` | 33–82 s |

`cProfile`: **9,479,827 `copy.deepcopy` calls, 102 s of 120 s cumulative**,
against `build_graph`'s own 7.5 s tottime. `_clone_projection`
(`lineage/model.py`) is called **once per event — instrumented at exactly 434 —
and deep-copies the entire materialized state each time**, including
`event_ref_snapshots`, which ends at one ref set per event. The term is
quadratic in ledger length and the ledger only grows.

The cost is paid more than once per command: `_require_complete_postflight` runs
a full `lint` inside every ingress. `lineage/linter.py` still documents
`load_graph` at **1795 ms**, and its "criterion for revisiting is the ratio"
argument is stated against that figure.

#### What to do
1. Establish what `_clone_projection` is for by reading its callers, and which of
   them genuinely need a state independent of the parent's — the docstring says
   "without treating sibling events as ancestors", so the requirement is real
   but is unlikely to be *every* event.
2. Remove the per-event whole-state copy. Clone only where a branch requires it,
   or make the projection copy-on-write, whichever the callers support — decide
   from the code, not from this card.
3. Do not change what the graph computes. Every existing test must pass
   unmodified; a test changed to accommodate this card is the card failing.
4. Re-measure and replace the stale `1795 ms` figure in `lineage/linter.py` with
   the measured value, and state the measurement's ledger size beside it so the
   next reader can tell a rotted number from a current one.
5. Add a regression guard that fails on a re-introduced per-event whole-state
   copy — an assertion on the clone count relative to event count, not a wall
   clock, which would be flaky.

#### Scope
- Files: `lineage/model.py`, `lineage/linter.py`, `tests/`
- New files: possibly one test module
- Dependencies: none

#### Definition of Done
- [ ] `load_graph` over the existing 434-event ledger measured before and after,
      both numbers pasted **(record-required)**
- [ ] Every existing test passes **unmodified**
- [ ] A regression guard fails if the clone count returns to one per event
- [ ] The `1795 ms` figure in `lineage/linter.py` is replaced by a measured value
      carrying its ledger size
- [ ] Branch coverage stays at or above `fail_under=73`
- [ ] The four gates pass in their cache-redirected forms

#### Edge cases
- A divergent frontier — the one shape `_clone_projection`'s docstring names.
  Whatever replaces it must keep sibling branches independent; the existing
  divergence tests are the check.
- A ledger of one event — no clone needed at all.

#### Test scenarios
- **Unit:** the clone-count guard; the existing divergence and reconciliation
  suites unchanged.
- **Integration:** `lint --root .` on this repository, timed.

#### Dependencies
- Blocked by: none
- Blocks: nothing

---

## Execution plan

### Round 1 (parallel)
- Workstream H — IMPL-11 (start first; it is the only executable change and the
  only one whose result the other rounds' commands benefit from)
- Workstream F — IMPL-9
- Workstream G — IMPL-10

### Round 2 (sequential) — Integration
Shared with the other two guides of this session; see
`art_open_threads_plan_20260729`'s integration round.

**File ownership.** F owns the seven skills it names plus its own test module; G
owns `extended-code-review/SKILL.md` and `redo-code-review/SKILL.md`; H owns
`lineage/model.py` and `lineage/linter.py`. F and H both touch
`references/lineage-v4.md` and `lineage/linter.py` respectively at
non-overlapping sections — F writes only the guarantee sentence, H only the
measured figure.

## Handoff to the attempt writer

| Workstream | Attempt | Hypothesis ID | Hypothesis digest | Approach digest | Cases |
|---|---|---|---|---|---|
| F | `attempt_go_f_universal_preflight` | `hyp_23b7b10adc3fa57a` | `sha256:23b7b10adc3fa57a263c9b72760a2681f7ab84dabc6b005a1e0d5f834ba953ef` | `sha256:79238ab450c0a5a8aaf033599a3ad9d20c50c8e151d693c4fd8ccc326c295d16` | `case_a03b6a4f25ddec588ffa68e1` |
| G | `attempt_go_g_review_surfaces_graph` | `hyp_85917491de090987` | `sha256:85917491de090987afff15261398034e155b263bbab8800bddc3e84042a09038` | `sha256:3b21b9acd5bddbe8ab9b6b62303f2c4757261978ff583ead774535194f92cec8` | `case_9f3cd8c345601c0abb2ffaf4` |
| H | `attempt_go_h_load_graph_cost` | `hyp_afb16f40990de164` | `sha256:afb16f40990de164d9d53f22af716bf64ac9f6d285eb71e872cb8d502f9e8fe5` | `sha256:f14e158f6f3694301b7212daf44162c81ce7bc2246fb71494c8e3cddd27f31df` | `case_e7c67a66d7ad819c15c5ff10` |

All three cases are `kind: capability`, so each attempt carries `approach_digest`
and no `root_cause_digest`, and a successful verification closes them as
`verified_delivered`.
