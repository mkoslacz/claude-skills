# Implementation Guide — pipeline review

- **Source:** `docs/audits/pipeline-review-20260727.md`
- **Generated:** 2026-07-27
- **Severity filter:** low (all 22 findings: 6 critical, 10 medium, 6 low)
- **Toolkit version:** 1.16.0

## Lineage
- **Project:** `project_claude_skills` / `github.com/mkoslacz/claude-skills`; initiative N/A
- **Planning run / guide artifact:** `run_pipeline_planning_20260727` / `artifact_pipeline_plan_20260727`
- **Based on:** source artifact `artifact_pipeline_review_20260727`, produced by `run_pipeline_review_20260727`, at exact ref set `repo_claude_skills`/`toolkit` @ `sha256:55c312bb14ebf150303b7efa38e303707ce1402a606ae39883a9e3fccbd891df`
- **Cases:** all 22 opened by that review's ingest. Each card names exactly one.
- **Authority:** this immutable plan is not an attempt, integration, verification, merge, deployment, or live proof.

## Semantic retrieval
- **Semantic summary:** Twenty-two cards over the review-lineage admission surface and the four pipeline skills that write to it — a findings ingress that only admits at one frontier, a planner with no way to record what it observed, an undefined attempt unit, and a run whose last snapshot precedes its last write — planned as eight coherent repair strategies across three rounds.
- **Delivery state:** planned — this guide is not implementation, verification, merge, or deployment evidence.
- **Source provenance:** `docs/audits/pipeline-review-20260727.md` at `sha256:55c312bb14ebf150303b7efa38e303707ce1402a606ae39883a9e3fccbd891df`
- **Retrieval terms:** ingest-findings single-frontier window, heads carried into current refs, attempt unit is a repair strategy, snapshot after the last in-scope write, cherry-pick base verification, planner cannot record its own observations

---

## How this guide handles the two defects it is itself subject to

**Finding 10 — the hypothesis unit.** `impl-guide` emits a hypothesis per card;
`start-impl` opens attempts per strategy. Rather than emit twenty-two unusable
per-card digests, this guide emits **one hypothesis per attempt group**, and the
card list of each group is the attempt's case scope. That is the resolution
finding 10 asks for, applied here first so the guide is not an instance of the
defect it plans to fix.

**Finding 9 — the attempt unit.** Eight attempts, listed below. Grouping is by
coherent repair strategy, which is what `BLIND_RETRY_REQUIRES_NEW_HYPOTHESIS`
actually compares. Cards inside a group share a hypothesis legitimately because
they share a cause; cards across groups never do.

**Digest convention** (finding 6 is unfixed, so this is stated, not assumed):

```text
hypothesis_digest = sha256(canonical_json({"case_ids": <sorted group case ids>, "hypothesis": <the Hypothesis line, verbatim>}))
root_cause_digest = sha256(canonical_json({"case_ids": <sorted group case ids>, "root_cause":  <the Root cause line, verbatim>}))
hypothesis_id     = "hyp_" + hypothesis_digest.removeprefix("sha256:")[:16]
```

using `lineage.model.sha256`. Guide-local until the contract defines one.

## Attempt groups

| Attempt | Workstream | Cards | Hypothesis ID |
|---|---|---|---|
| `att_r3_carryforward_20260727` | A | IMPL-1 | `hyp_2aab0dc5d1bd7d2e` |
| `att_r3_cliflag_20260727` | B | IMPL-8 | `hyp_c369c304b60ca31b` |
| `att_r3_contractvocab_20260727` | C | IMPL-3, IMPL-6, IMPL-17 | `hyp_c7bba65b2cb45ae0` |
| `att_r3_attemptunit_20260727` | D | IMPL-9, IMPL-10, IMPL-11, IMPL-21 | `hyp_30b3cc7b6f2c7754` |
| `att_r3_guidehygiene_20260727` | E | IMPL-2, IMPL-4, IMPL-5, IMPL-7 | `hyp_18c34592a56d207f` |
| `att_r3_snapshothygiene_20260727` | F | IMPL-12, IMPL-13 | `hyp_22416ceb2f095fca` |
| `att_r3_mergepreconditions_20260727` | G | IMPL-14, IMPL-15 | `hyp_416040d1ebc7a1ec` |
| `att_r3_staleinstructions_20260727` | H | IMPL-16, IMPL-18, IMPL-19, IMPL-20, IMPL-22 | `hyp_8d85e081dc02d462` |

Card numbers match the source review's finding numbers exactly. There is no
IMPL-*n* without a finding *n*.

---

## Workstream A — findings ingress

**Attempt:** `att_r3_carryforward_20260727`
**Hypothesis ID:** `hyp_2aab0dc5d1bd7d2e` — `sha256:2aab0dc5d1bd7d2e879f3b90343b99303b86029f91c7370d1f81756cccd43475`
**Root cause digest:** `sha256:e32997cd12777e32dbd3d9c5e853a08cdea4a78bde1e827a49042b4db6de3755`

**Hypothesis:** The ledger already records every head move as expected_head_set to result_ref_set, so admission can decide currency by walking those edges instead of demanding equality; sharing heads_carried_into with both the ingress check and _apply_observation makes a report admissible for as long as its ref is genuinely carried into the current head.

**Root cause:** Currency was expressed as ref-set equality at two independent sites written before heads_carried_into existed, and the function added later for impl-verify was never propagated to them.

### IMPL-1: Admit findings whose ref set the head chain carries forward

**Source:** `docs/audits/pipeline-review-20260727.md`#1
**Case ID:** `case_9c23882cc1a5a775b6be0c59`
**Severity:** critical · **Workstream:** A · **Model:** opus

#### Context

`ingest_findings` (`lineage/ingress.py:323`) refuses when the artifact's own ref
set is not `current_refs`. An artifact is registered at the ref it observed and
every pipeline step moves the head, so the admission window is one frontier wide
— which defeats the stated purpose of the command. Demonstrated on this graph:
fifteen rows from `artifact_v3_impl_report_20260727_r2` at `sha256:0178023d…`
refused with `STALE_CODE_HEAD:artifact.ref_set`, while

```text
heads_carried_into(graph.head_moves, current_refs) → includes sha256:0178023d…
```

returns True. The chain `8a1d389e → 535dcf54 → 21604f70 → 12aade7a → 0178023d
→ 817dbaff → 21e3ba4d → 7ae66e02 → 55c312bb` is entirely carry-forward
operations and is already in the ledger.

The second gate is `_apply_observation` (`lineage/model.py:1124`), reached from
`_apply_case_operations` at `:841`. Fixing only the ingress leaves the model
refusing the same event.

#### What to do

1. Replace the equality test at both sites with the carry-forward test, using
   the existing `heads_carried_into` rather than a second implementation — its
   own docstring says two copies of this rule is how the contradiction it
   repairs got in.
2. Keep the refusal for a ref set that is **not** carried forward. `revert`,
   `rollback` and `override` are absent from `CARRY_FORWARD_OPERATIONS` and must
   stay absent.
3. Decide and state whether standalone `observation_recorded` relaxes too. The
   argument is the same; make it a written decision either way.

**Why this is safe on replay:** the change only widens what is accepted, so every
ledger that loads today still loads. A tightening would not have this property
and would need a different design.

#### Scope
- Files: `lineage/ingress.py`, `lineage/model.py`
- Tests: `tests/test_lineage_v4_findings_ingress.py`

#### Definition of Done
- [ ] A report registered at a ref the head chain carries into `current_refs` admits its findings; the case opens `open`
- [ ] A report at a ref reachable only through a `revert` is still refused, with the same error string
- [ ] Both gates are exercised — one test through `ingest_findings`, one through `load_graph` on a ledger containing such an event
- [ ] The real case is a test: admit `PROC-1…15` from `artifact_v3_impl_report_20260727_r2` at `sha256:1c407782…` in a fixture-shaped equivalent
- [ ] `python3 -m unittest discover -s tests -t .` passes (baseline: 164)

#### Dependencies
- Blocked by: none · Blocks: nothing (but unblocks `PROC-1…15` admission in practice)

---

## Workstream B — CLI vocabulary

**Attempt:** `att_r3_cliflag_20260727`
**Hypothesis ID:** `hyp_c369c304b60ca31b` — `sha256:c369c304b60ca31b25af60f52690717d93ab5121ac0d60c44f5bcff58fca4c9c`
**Root cause digest:** `sha256:264d038df7854d749a6c5d77f418e3a3e5f4b52bda95da9e5763d457f68d88fc`

**Hypothesis:** The flag name is the only place the CAS precondition is spelled differently from the rest of the system, so adding an alias and documenting the canonical spelling removes the mismatch without breaking any existing invocation.

**Root cause:** The CLI argument was named for brevity while the contract, request schema and error strings all standardised on expected_graph_heads, and nothing ever reconciled the two vocabularies.

### IMPL-8: Reconcile `--expect` with `expected_graph_heads`

**Source:** `docs/audits/pipeline-review-20260727.md`#8
**Case ID:** `case_b8c7aeeac886622583362a14`
**Severity:** low · **Workstream:** B · **Model:** sonnet

#### Context

`append`, `register-artifact` and `record-integration` take `--expect`. Every
contract sentence, request field and error string says `expected_graph_heads`.
Cost one failed invocation during the planning run that produced this guide.

#### What to do

1. Add `--expected-heads` as an accepted alias on all three subcommands, keeping
   `--expect` working.
2. Make the help text name the canonical field.

#### Scope
- Files: `lineage/cli.py` · Tests: an existing CLI test module

#### Definition of Done
- [ ] Both spellings work on all three subcommands; passing both with different values is an error, not a silent pick
- [ ] Help text names `expected_graph_heads`
- [ ] `python3 -m unittest discover -s tests -t .` passes

#### Dependencies
- Blocked by: none · Blocks: nothing

---

## Workstream C — contract vocabulary

**Attempt:** `att_r3_contractvocab_20260727`
**Hypothesis ID:** `hyp_c7bba65b2cb45ae0` — `sha256:c7bba65b2cb45ae0668dc4c85019671519a059bfed7cad303ee0670d3aa3ceaa`
**Root cause digest:** `sha256:e819365af062be53f3b2d4ba253724ad05e3d4416bb0f848a87540cffe69cf06`

**Hypothesis:** Three admission rules are enforced by code and stated nowhere, so writing each one into the contract beside the mechanism it governs turns rules discoverable only by reading the model into rules a skill author can follow.

**Root cause:** The contract documents the shapes the graph stores but not the preconditions the writers enforce, so carrying a finding, digesting a hypothesis, and computing an integration's case scope are each defined only in Python.

### IMPL-3: Define what carrying a finding forward means

**Source:** #3 · **Case ID:** `case_6c9bf88a7070d0c09810cc66` · **Severity:** medium · **Model:** opus

#### Context
"Carry the findings into that run's output" is satisfiable by prose, while
`ingest-findings` reads only a findings table with the four normalized columns.
The v3 verification carried `PROC-1…15` in a `Next step` paragraph; the window
closed before anyone noticed.

#### What to do
1. In `references/lineage-v4.md`, beside the producer-key scheme, state that
   carrying a finding forward means reproducing it as a **row** in the receiving
   artifact's findings table, and pin the column set `{type, severity, location,
   problem}`.
2. Say why paraphrasing is not carrying: the fingerprint changes, so a paraphrased
   row opens a duplicate case rather than the intended one.
3. Update the carry instructions in `start-impl/SKILL.md` and
   `impl-verify/SKILL.md` to point at that rule. **Workstream C owns
   `references/lineage-v4.md` and `impl-verify/SKILL.md`; the `start-impl` half is
   Workstream H's file — record the required sentence in your report.**

#### Scope
- Files: `references/lineage-v4.md`, `impl-verify/SKILL.md` · Tests: `tests/test_lineage_v4_routing_contract.py`

#### Definition of Done
- [ ] The rule and the column set appear once in the contract
- [ ] A contract test pins the column set
- [ ] The `start-impl` sentence is stated in the report for Workstream H, not applied here
- [ ] Suite passes

### IMPL-6: Define the digest inputs

**Source:** #6 · **Case ID:** `case_912cd9b660292ca51dd47997` · **Severity:** medium · **Model:** opus

#### Context
`evidence_digest`, `hypothesis_digest` and `root_cause_digest` are required and
immutable, and nothing says what bytes they cover. Two consecutive sessions
invented two conventions, so the values the anti-loop guard compares are not
comparable across them. This guide's own header states a third.

#### What to do
1. Define each digest's input in `references/lineage-v4.md` as canonical JSON over
   named fields, so it is reproducible from the guide's text rather than from a
   file whose path nobody records.
2. State the unit each one belongs to, consistent with IMPL-9's definition of an
   attempt.
3. If a named artifact type is the better answer, say so and scope it — but do not
   leave both options open.

#### Scope
- Files: `references/lineage-v4.md` · Tests: `tests/test_lineage_v4_routing_contract.py`

#### Definition of Done
- [ ] Each of the three digests has one stated input, reproducible by a reader with only the guide
- [ ] A contract test pins the definition
- [ ] The definition is consistent with IMPL-9's attempt unit — cross-check it explicitly
- [ ] Suite passes

### IMPL-17: State the integration `case_ids` union rule

**Source:** #17 · **Case ID:** `case_b0433bdebaa03bd2fba94f24` · **Severity:** medium · **Model:** sonnet

#### Context
`_apply_integration` requires `case_ids` to equal exactly the union of the
attached attempts' case scopes (`INTEGRATION_CASE_SCOPE_MISMATCH`). Neither the
skill nor the contract states it, and a run that authored its receipt before
computing the union put a claim its own event contradicts into an immutable
artifact.

#### What to do
1. State the rule in `references/lineage-v4.md` beside `integration_recorded`.
2. State the ordering it implies: compute the union first, then write the receipt
   that describes it. **The `start-impl` step is Workstream H's file — record the
   sentence in your report.**

#### Scope
- Files: `references/lineage-v4.md` · Tests: contract test

#### Definition of Done
- [ ] The rule and its ordering consequence appear in the contract
- [ ] The `start-impl` sentence is recorded for Workstream H
- [ ] Suite passes

---

## Workstream D — the attempt unit

**Attempt:** `att_r3_attemptunit_20260727`
**Hypothesis ID:** `hyp_30b3cc7b6f2c7754` — `sha256:30b3cc7b6f2c77549155deffc4a9bde38f664c99a3d70f1763b7a23fc25146b3`
**Root cause digest:** `sha256:e96f6a390e2200811b6d08fe86180d9f4e23abebbb7184321dc279809105c3fc`

**Hypothesis:** An attempt is one coherent repair strategy, and stating that single definition in both skills makes the per-card hypothesis, the anti-loop guard, the deferral shape and the round lifecycle consistent with each other rather than with three different implied units.

**Root cause:** No document ever defined what an attempt is a unit of, so impl-guide chose the card, start-impl chose the run, the model chose the strategy through its guard, and the round procedure omitted the lifecycle entirely.

**These four cards are one decision.** Implement them together or none of them —
splitting reproduces the disagreement they exist to remove.

### IMPL-9: State the unit of an attempt

**Source:** #9 · **Case ID:** `case_bcf32984fab665876684660f` · **Severity:** critical · **Model:** opus

#### Context
`start-impl/SKILL.md:62` names a single `attempt_id` and `:550`'s report template
carries one, while `BLIND_RETRY_REQUIRES_NEW_HYPOTHESIS` compares digests across
attempts sharing any case. One attempt over several unrelated cards lets one
failing card burn the hypothesis for every card that worked.

#### What to do
1. Define an attempt as one coherent repair strategy — in practice one workstream
   — and say so where the preflight is described.
2. Loop the preflight and the `attempt_started` append over the attempt set.
3. Make the report's Lineage block a list, one entry per attempt. (IMPL-18 makes
   the same block repeatable for integrations; coordinate — same file.)

#### Definition of Done
- [ ] The definition appears once and both the preflight and the append steps refer to it
- [ ] The report template's Lineage block is a list
- [ ] A contract test pins the definition sentence
- [ ] Suite passes

### IMPL-10: Make `impl-guide` emit hypotheses in that unit

**Source:** #10 · **Case ID:** `case_e4f26f80d681a7f1987a0c82` · **Severity:** critical · **Model:** opus

#### Context
`impl-guide/SKILL.md:219` emits `**Hypothesis ID:**` per card. Attempts are per
strategy. The units do not match, so a guide's per-card digests go unused. This
guide already emits per attempt group — use it as the worked example.

#### What to do
1. Move `Hypothesis ID` / root-cause digest from the card template to the
   workstream (attempt group) header.
2. State that a card's case is part of its group's case scope.
3. **`impl-guide/SKILL.md` is Workstream E's file in Round 2** — coordinate:
   either E applies this from your report, or this card moves to E's attempt.
   Decide before writing, and say which in the report.

#### Definition of Done
- [ ] The card template no longer carries a per-card hypothesis; the workstream header does
- [ ] The digest convention matches IMPL-6's definition
- [ ] A contract test pins the template shape
- [ ] Suite passes

### IMPL-11: Name the deferral attempt as a normal round shape

**Source:** #11 · **Case ID:** `case_31fe8a442e724b32ef624fbb` · **Severity:** critical · **Model:** opus

#### Context
Exclusive file ownership, mandatory round integration, and an empty
`allowed_transitions["implemented"]` combine so that once an attempt is
integrated its leftover cross-file DoD can never be recorded against it. A run
that hits this must invent a deferral attempt, as the v3 round did.

#### What to do
1. Name the deferral attempt in the round procedure: one attempt at the end of a
   round, scoped to every case whose cross-file DoD was deferred, with its own
   hypothesis.
2. State the alternative that was rejected and why — not integrating until every
   DoD item is applied conflicts with parallel rounds.
3. State that a movement record never substitutes for it.

#### Definition of Done
- [ ] The deferral attempt is a named step in the round procedure with its scoping rule
- [ ] The rejected alternative is recorded with its reason
- [ ] A contract test pins the step
- [ ] Suite passes

### IMPL-21: Put the attempt lifecycle into the round procedure

**Source:** #21 · **Case ID:** `case_04bff217d3ef50c9589d31c9` · **Severity:** low · **Model:** sonnet

#### Context
`attempt_started` requires `expected_head_set == current_refs` and round
integration advances `current_refs`, so a later round's attempts must be opened
after the previous round's integration. `attempt_started` appears only in the
preflight (`:95`); the round procedure never mentions it.

#### What to do
1. Add open → progress → integrate to "How to launch a round", stating the head
   precondition and why it forces the ordering.

#### Definition of Done
- [ ] The round procedure names when attempts come into existence and why
- [ ] Suite passes

#### Workstream D scope
- Files: `start-impl/SKILL.md`, and `impl-guide/SKILL.md` **only if** IMPL-10 is resolved into this attempt
- Tests: `tests/test_lineage_v4_routing_contract.py`

---

## Workstream E — planner hygiene

**Attempt:** `att_r3_guidehygiene_20260727`
**Hypothesis ID:** `hyp_18c34592a56d207f` — `sha256:18c34592a56d207fa8d4b5d92ceb8cd8dd1ac241a7476d01f56c2b275ff7b3e2`
**Root cause digest:** `sha256:1800ac29ba6333349590aaea987c18472eea95c85739d56937489ec485abfe70`

**Hypothesis:** impl-guide's own outputs and instructions are the defect surface here, so naming the observing run that must carry its process findings, shortening the artifact naming rule, sourcing the digest from the registration event and adding a collect-findings step fixes all four inside one file.

**Root cause:** impl-guide was specified as a pure planner, so every place where the planning run itself produces knowledge or identity was left to improvisation.

### IMPL-2: Give the planning run a route for what it observes

**Source:** #2 · **Case ID:** `case_43fa5aa63968f1b0fad34b0a` · **Severity:** critical · **Model:** opus

#### Context
A `guide` cannot open cases, correctly — a plan states intent nobody observed.
But `impl-guide` emits nothing else, so a defect the planning run demonstrates by
executing the pipeline has no route onto the graph. This guide exists only
because a scoped review was commissioned by hand to carry its predecessor's
findings.

#### What to do
1. Take the **skill-side** option: state in `impl-guide/SKILL.md` that process
   findings from a planning run are handed to a named observing run — the scoped
   review the routing preflight already authorizes — in findings-table structure.
2. State explicitly that the other option (a new observing artifact type for
   planning runs) was considered and why it was not taken: it would put a run
   that writes no code in the case-opening set, and the boundary that a plan is
   not an observation is the one thing this contract cannot afford to blur.
3. Do **not** touch `CASE_OPENING_ARTIFACT_TYPES`.

#### Definition of Done
- [ ] The skill names the receiving run and the required structure
- [ ] The rejected option and its reason are recorded
- [ ] `CASE_OPENING_ARTIFACT_TYPES` is unchanged — verifiable in the diff
- [ ] A contract test pins the instruction
- [ ] Suite passes

### IMPL-4: Shorten the guide naming rule

**Source:** #4 · **Case ID:** `case_cb2723e4bc74890dd1cce968` · **Severity:** medium · **Model:** sonnet

#### Context
`{report-name-without-extension}-impl-guide-{artifact_id}.md` on a chained source
produced a 130-character name containing `impl-guide` twice and two artifact IDs.

#### What to do
1. Change step 6.2 to name the guide from a short slug plus the artifact ID.
2. Say why: the ID is the authority and the source is already in the Lineage block.

#### Definition of Done
- [ ] The rule produces a name under ~60 characters for a chained source
- [ ] Existing guides are not renamed — they are registered at their paths
- [ ] Suite passes

### IMPL-5: Source the guide digest from its registration event

**Source:** #5 · **Case ID:** `case_03176fdcbc4bd2ca24179d28` · **Severity:** medium · **Model:** sonnet

#### Context
NEXT STEP asks the operator for the guide's content digest — a value the guide
cannot contain, since it is the digest of its own bytes.

#### What to do
1. Say the digest is read from the `artifact_registered` event.
2. Have step 6 print the digest after registering, so the operator has it without
   querying the ledger.

#### Definition of Done
- [ ] NEXT STEP no longer asks the guide to contain its own digest
- [ ] The skill prints the digest after registration
- [ ] Suite passes

### IMPL-7: Collect process findings before finalization

**Source:** #7 · **Case ID:** `case_5b52732d4fcdd34c0d8514a9` · **Severity:** low · **Model:** sonnet

#### Context
The guide is immutable the moment it is bound, and no step collects what the
planning run discovered — which is why the run that produced this guide needed a
superseding revision.

#### What to do
1. Add a collect-process-findings step before finalization, listing what to
   capture: workarounds, invented conventions, rules discovered from code, and
   any refusal the run had to reason about.

#### Definition of Done
- [ ] The step exists before finalization and names what to capture
- [ ] It points at IMPL-2's route for where those findings go
- [ ] Suite passes

#### Workstream E scope
- Files: `impl-guide/SKILL.md` · Tests: `tests/test_lineage_v4_routing_contract.py`

---

## Workstream F — snapshot and worktree hygiene

**Attempt:** `att_r3_snapshothygiene_20260727`
**Hypothesis ID:** `hyp_22416ceb2f095fca` — `sha256:22416ceb2f095fcaa4e3a4c848093557ed3efe5b6d54b0f8c356d0af36256732`
**Root cause digest:** `sha256:a890b79ae1e7f637bd28e1eab5fd3c32957a6781f692c32cc46f20f8c135eaff`

**Hypothesis:** The snapshot must be the last thing a run does to its own tree, so ordering the mandatory writes before it and removing the worktrees the run created makes the recorded head describe a tree that still exists.

**Root cause:** The skill's file-writing steps were ordered by narrative phase rather than by their effect on the audited tree, and worktree creation was specified without a matching teardown.

### IMPL-12: The last snapshot must follow the last in-scope write

**Source:** #12 · **Case ID:** `case_0534c4affce87fd8ffb6f2fe` · **Severity:** critical · **Model:** opus

#### Context
The integration snapshot happens inside the per-round merge protocol, while
`Update CLAUDE.md (mandatory)` (`:490`), the version bump and `CHANGELOG.md` all
come afterwards in `AFTER ALL CARDS` (`:478`) — all inside the audited tree.
Followed literally, the run's recorded head describes a tree that no longer
exists. This has now been demonstrated in two skills.

#### What to do
1. State the rule: the last snapshot of a run follows every in-scope file write.
2. List which files those are for `start-impl` — `CLAUDE.md`, `version.txt`,
   `CHANGELOG.md`, and the implementation report's own path if it is not excluded.
3. Reorder the steps so the rule is followed by construction, not by care.

#### Definition of Done
- [ ] The rule is stated and the file list is explicit
- [ ] The step order in the skill satisfies the rule without the operator reordering anything
- [ ] A contract test pins the rule sentence
- [ ] Suite passes

### IMPL-13: Remove worktrees after each round

**Source:** #13 · **Case ID:** `case_05d25a2a7ef6dc63ed06e08f` · **Severity:** medium · **Model:** sonnet

#### Context
`.claude/worktrees` is now in `DEFAULT_EXCLUSIONS`, so worktrees no longer poison
the snapshot — that half is fixed. The skill still never says to remove them, so
they accumulate across rounds.

#### What to do
1. Add worktree removal to the end of the round procedure, after tag anchoring
   has protected the commits.
2. Do **not** touch `DEFAULT_EXCLUSIONS` — the exclusion stays as defence in depth.

#### Definition of Done
- [ ] The round procedure removes worktrees after tags are confirmed
- [ ] `lineage/snapshot.py` is unchanged — verifiable in the diff
- [ ] Suite passes

#### Workstream F scope
- Files: `start-impl/SKILL.md` · Tests: `tests/test_lineage_v4_routing_contract.py`

---

## Workstream G — merge preconditions

**Attempt:** `att_r3_mergepreconditions_20260727`
**Hypothesis ID:** `hyp_416040d1ebc7a1ec` — `sha256:416040d1ebc7a1ecc18f8682d35fb789f4acf180ad6d5b2ab6bc72ef7cebfadb`
**Root cause digest:** `sha256:f3a59d0bfb1f222a4d0fb6ae53db95a7723e71e970291d4efd1417596e75ef8e`

**Hypothesis:** A cherry-pick is only sound against a known, committed base, so stating the committed-tree precondition and verifying each agent commit's ancestry before the pick turns two silent failure modes into checked ones.

**Root cause:** The merge protocol was written assuming the orchestrator's tree and the agents' bases are trivially correct, so neither the dirty-tree refusal nor a wrong-base worktree has any check.

### IMPL-14: State the committed-tree precondition

**Source:** #14 · **Case ID:** `case_13f27e7c06ff5aee3f1ca7e6` · **Severity:** medium · **Model:** sonnet

#### Context
`git cherry-pick` refuses outright when the working tree is dirty on the paths a
pick touches. `BEFORE YOU START` (`:40`) states no such precondition, and the
offered file-copy fallback has no three-way merge.

#### What to do
1. Put the precondition in `BEFORE YOU START`: the tree is committed, or the
   operator has decided what to do about it — committing someone else's pending
   work on the default branch is their call.
2. Mark the file-copy fallback lossy-by-construction when the main tree has
   uncommitted changes on the same paths.

#### Definition of Done
- [ ] The precondition is in `BEFORE YOU START` and names the operator decision
- [ ] The fallback carries its loss warning at the point of use
- [ ] Suite passes

### IMPL-15: Verify each agent commit's base before picking it

**Source:** #15 · **Case ID:** `case_c9a9f4d5cf52c63a3196ba75` · **Severity:** medium · **Model:** sonnet

#### Context
Agent worktrees can be created from a commit older than current `main`; the only
`git merge-base` use in the skill (`:142`) is the stale-tag sweep. An agent that
does not notice produces a commit that cherry-picks cleanly onto contradictory
code — the failure mode where nothing looks wrong afterwards.

#### What to do
1. State the expected base commit in every agent prompt and require the agent to
   verify it before writing.
2. Have the orchestrator run `git merge-base --is-ancestor <expected-base>
   <agent-commit>` before each cherry-pick, and say what to do when it fails.

#### Definition of Done
- [ ] The agent prompt template carries the expected base
- [ ] The ancestry check is a named step before the pick, with a failure branch
- [ ] Suite passes

#### Workstream G scope
- Files: `start-impl/SKILL.md` · Tests: `tests/test_lineage_v4_routing_contract.py`

---

## Workstream H — instructions the toolkit has outgrown

**Attempt:** `att_r3_staleinstructions_20260727`
**Hypothesis ID:** `hyp_8d85e081dc02d462` — `sha256:8d85e081dc02d4629451c85a6ff09018c78421e85331a190fe3a978313874e16`
**Root cause digest:** `sha256:4153ef9137a5db4726f8c5816375a6555ce9ba3165178baa1b32a508b4f1abdf`

**Hypothesis:** Five instructions describe a world the toolkit has moved past, so replacing each with the mechanism that now exists — project-cases, a repeatable lineage block, an orchestrator-only lint, a detected quality tier and a pre-finalization findings step — removes work that costs tokens and proves nothing.

**Root cause:** Each of these instructions was correct when written and none was revisited when the capability it predates arrived, so the skill accumulated guidance that contradicts its own tooling.

### IMPL-16: Replace hand-parsing the event log with `project-cases`

**Source:** #16 · **Case ID:** `case_cabf3a4071215114f860ae4d` · **Severity:** medium · **Model:** sonnet

`start-impl/SKILL.md:146` instructs reading `.review-lineage/v4/events` for prior
attempt history. `project-cases` returns exactly that, including `attempt_count`
and each attempt's digests and `evidence_state`. The same substitution is already
made in `impl-verify` and `goal-loop.md`.

**Do:** replace the instruction with `project-cases --root . --case-id {case_id}`.
**DoD:** the skill no longer instructs reading event files; the "known dead ends"
briefing sources every field from `project-cases`; suite passes.

### IMPL-18: Make the report Lineage block repeatable

**Source:** #18 · **Case ID:** `case_cc867b945c6465294ec650ba` · **Severity:** medium · **Model:** opus

The template (`:548-556`) holds one attempt, one ref triple and one integration
proof. A multi-round run has several of each, plus movement records, and must
improvise structure.

**Do:** make the block repeatable per attempt and per integration, and give the
movement record a named slot — it is a routing append any skill may make.
Coordinate with IMPL-9, which makes the attempt entry a list.
**DoD:** the template expresses a run with ≥2 attempts, ≥2 integrations and ≥1
movement without improvisation; a contract test pins the shape; suite passes.

### IMPL-19: Tell agents the ledger is not theirs

**Source:** #19 · **Case ID:** `case_8638b5049b00dd7932af88ef` · **Severity:** low · **Model:** sonnet

In a worktree the ledger is absent or a stale copy; agents have reported
`complete` against a ledger unrelated to the main checkout.

**Do:** state in the agent prompt template that `lint` is an orchestrator check
and the ledger in their worktree is not authoritative.
**DoD:** no agent-facing instruction runs the lineage `lint`; the orchestrator's
own check is unchanged; suite passes.

### IMPL-20: Detect the quality tier once

**Source:** #20 · **Case ID:** `case_2d22be039935b0ce82e73541` · **Severity:** low · **Model:** sonnet

The quality step mandates coverage, a latency target and profiling, and nothing
detects the available tier, so an orchestrator on a repository with none must
hand-write a do-not-invent-one paragraph into every agent prompt.

**Do:** detect the tier once in `BEFORE YOU START`, state it, and carry it into
the agent prompt template.
**DoD:** the tier is detected and stated once; the prompt template interpolates
it; a tier-1-only repository produces no per-prompt hand-written exception;
suite passes.

### IMPL-22: Collect process findings before finalizing the report

**Source:** #22 · **Case ID:** `case_bf6e6fb6ea6622c19039336c` · **Severity:** low · **Model:** sonnet

The report is immutable the moment it is bound, so anything learned afterwards
needs a superseding artifact.

**Do:** add a collect-process-findings step before finalization, listing what to
capture, and point it at IMPL-3's carry rule so the findings land as table rows.
**DoD:** the step exists before finalization; it names the required structure;
suite passes.

#### Workstream H scope
- Files: `start-impl/SKILL.md` · Tests: `tests/test_lineage_v4_routing_contract.py`
- **Also applies:** the `start-impl` sentences recorded by Workstream C (IMPL-3, IMPL-17). Read C's report before starting.

---

## Execution plan

### Round 1 (parallel — disjoint files)
- **Agent 1 — WS A: findings ingress** — IMPL-1 — `lineage/ingress.py`, `lineage/model.py`, `tests/test_lineage_v4_findings_ingress.py` — L — opus
- **Agent 2 — WS B: CLI vocabulary** — IMPL-8 — `lineage/cli.py` — S — sonnet
- **Agent 3 — WS C: contract vocabulary** — IMPL-3, IMPL-6, IMPL-17 — `references/lineage-v4.md`, `impl-verify/SKILL.md`, `tests/test_lineage_v4_routing_contract.py` — M — opus

### Round 2 (after Round 1 integration)
- **Agent 4 — WS D: the attempt unit** — IMPL-9, IMPL-10, IMPL-11, IMPL-21 — `start-impl/SKILL.md` (+ `impl-guide/SKILL.md` if IMPL-10 resolves here) — L — opus
- **Agent 5 — WS E: planner hygiene** — IMPL-2, IMPL-4, IMPL-5, IMPL-7 — `impl-guide/SKILL.md` — M — opus

**IMPL-10 spans D's and E's files.** Decide before launching Round 2 which
attempt owns it; do not let both agents edit `impl-guide/SKILL.md`. If neither
can own it cleanly, it becomes the round's deferral attempt (IMPL-11's own
mechanism — use it rather than improvising, which is the whole point of that
card).

### Round 3 (after Round 2 integration) — all on `start-impl/SKILL.md`
Three attempts, one agent, one file. They are separate attempts because they are
separate repair strategies, not because they are separate rounds.
- **Agent 6 — WS F: snapshot hygiene** — IMPL-12, IMPL-13 — M — opus
- **Agent 6 — WS G: merge preconditions** — IMPL-14, IMPL-15 — S — sonnet
- **Agent 6 — WS H: stale instructions** — IMPL-16, IMPL-18, IMPL-19, IMPL-20, IMPL-22 — M — opus

### Round 4 (sequential) — Integration
Full suite, `lint`, `./install.sh`, the 16 `references` symlink check, then
CLAUDE.md / `version.txt` / `CHANGELOG.md` **before** the final snapshot
(IMPL-12's own rule — follow it in the run that implements it), then the
integration record.

| Round | Agents | Cards | Attempts | Dependencies |
|-------|--------|-------|----------|--------------|
| 1 | 3 parallel | IMPL-1, 8, 3, 6, 17 | A, B, C | none |
| 2 | 2 parallel | IMPL-9, 10, 11, 21, 2, 4, 5, 7 | D, E | Round 1 |
| 3 | 1 | IMPL-12, 13, 14, 15, 16, 18, 19, 20, 22 | F, G, H | Round 2 |
| 4 | 1 sequential | integration | — | Round 3 |

---

## Relationship to the other open guide

`artifact_v3_verify_plan_20260727_r2` plans four different cases —
`case_90ded472…`, `case_fc74fd02…`, `case_8b8803ac…`, `case_8649476f…` — from the
v3 verification report. Those cases have **no observation from this review**, so
they cannot be planned here and are not duplicated. Both guides are live.
Run r2's four cards first: they are smaller, one is critical, and IMPL-1 here
changes the same `lineage/ingress.py` region that r2's IMPL-1 changes.

## Suggested Memory Updates

### Feedback

- **When the graph refuses to record something true, the fix is usually an
  artifact, not an argument.** Two sets of demonstrated defects had no case
  because the documents carrying them could not admit them — one stale, one a
  `guide`. The route was not to relax a rule or rationalise the refusal, but to
  produce the artifact type whose job is observing code. **Why:** the boundaries
  that make this ledger worth trusting are exactly the ones that feel like
  obstruction in the moment. **How to apply:** ask which artifact type is allowed
  to say this, then produce that artifact honestly — never reclassify a run to
  get past a gate.

## NEXT STEP

`/start-impl` in a **new session**, with guide artifact
`artifact_pipeline_plan_20260727`, run `run_pipeline_planning_20260727`, its
content digest read from the `artifact_registered` event, all 22 case IDs, and
the resolver's expected graph and code heads.
