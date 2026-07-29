# Implementation Guide — Attempt hypothesis provenance

- **Source:** `docs/impl-guides/pc-process-verify-art_pd_pcp_verify_20260728.md`
- **Generated:** 2026-07-29
- **Severity filter:** low (the single finding became a card)
- **Toolkit version:** 1.24.0

## Lineage
- **Project:** `project_claude_skills` / `github.com/mkoslacz/claude-skills`; initiative `N/A`
- **Planning run / guide artifact:** `run_pcp_findings_plan_20260729` / `art_pcp_findings_plan_20260729`
- **Based on:** source artifact `art_pd_pcp_verify_20260728` at `sha256:a3bfe106bba6a261864d1cee5f99fdbecdd600581d47cc0fc94443bd1f488402`, producing run `run_pd_pcp_verify_20260728`, at exact `ref_set` `repo_claude_skills` / `toolkit` → `sha256:b68e01fb82d5d5c0424551bda5ad9a3d9b06e99d6e90a9b3d7faa917884a954e`; carried forward into `current_refs` `sha256:60c004f5…`. Not a merged review — one raw source receipt only.
- **Cases:** `case_f2fd8b33bf4217d8309b2f49` — admitted 2026-07-29 through `ingest-findings` against that artifact; the single card below names it; the workstream's attempt scope is exactly that case.
- **Authority:** this immutable plan is not an attempt, integration, verification, merge, deployment, or live proof.

## Semantic retrieval
- **Semantic summary:** Plans the one finding the pipeline-contract verification made about the graph rather than the code — an attempt whose recorded hypothesis fixes a strategy execution refuted, with the correction living in the contract, a code comment and a commit but nowhere the graph can be asked.
- **Delivery state:** planned — this guide is not implementation, verification, merge, or deployment evidence.
- **Source provenance:** `docs/impl-guides/pc-process-verify-art_pd_pcp_verify_20260728.md` at ref set `sha256:b68e01fb…`, committed at `5fc13e2`
- **Retrieval terms:** attempt hypothesis versus shipped route; attempt_progressed evidence digest; refuted strategy on the graph; one attempt one repair

---

## Workstream A — What the graph says was tried

**Attempt:** attempt_pcpf_a_route_change
**Hypothesis ID:** hyp_66c79f2b32576db5 — sha256:66c79f2b32576db5ab9817a001f3741553e95646f87e958504d2a54be84036ee
**Root cause digest:** sha256:3a4d8fb714e86eb127d720da63401fe656608f7ee81990e37fc2c7a0ad146776

**Hypothesis:** Require an attempt whose shipped strategy differs from its recorded hypothesis to say so in its own progress evidence, so the graph stops carrying a strategy that execution refuted.

**Root cause:** An attempt's hypothesis is fixed when the attempt opens and nothing records that the work went another way, so a refuted strategy stays on the graph as the description of what was done.

**Files this workstream owns exclusively:** `start-impl/SKILL.md`,
`references/lineage-v4.md`, `tests/test_lineage_v4_attempt_verify_reconcile.py`.

### IMPL-1: Record a route change in the attempt's own evidence

**Source:** `docs/impl-guides/pc-process-verify-art_pd_pcp_verify_20260728.md`#1
**Case ID:** `case_f2fd8b33bf4217d8309b2f49`
**Source artifact:** `art_pd_pcp_verify_20260728` at `sha256:b68e01fb…`
**Severity/Priority:** 💡 low
**Workstream:** A — What the graph says was tried
**Model:** opus

#### Context

`attempt_pcp_c_integration_window` carries `hyp_abb5ec59081005a9`, whose
statement is route 1: *let an integration bind an attempt whose opening head is
an ancestor of `current_refs` through the recorded head chain*. Route 1 was
implemented, run, and refuted by the suite — the equality it would have relaxed
is also the middle of the three rules `start-impl/SKILL.md` composes into "open a
round's attempts after the previous round's integration, never before". Route 2
shipped.

Every artifact a human reads records that: `references/lineage-v4.md` gained
`### A concurrent head move strands every open attempt`, `_apply_integration`
gained a seven-line comment, and the commit body of `99ef93a` states it. The
**graph** records none of it. The attempt is `implemented` and now
`verified_resolved`, and a reader resolving `hyp_abb5ec59081005a9` gets the
disproved strategy with no marker.

`attempt_progressed` already carries `evidence_digest`, defined over
`{"attempt_id", "work_state", "evidence"}` where `evidence` is *what was run and
what it showed*. A refuted route is exactly that. So the slot exists and nothing
requires it to be used this way.

#### What to do

1. State in `start-impl/SKILL.md` that when the shipped strategy differs from the
   attempt's own hypothesis, the final `attempt_progressed` evidence must say so
   — naming the rejected route and what refuted it.
2. State in `references/lineage-v4.md` that an attempt's `hypothesis_digest` is
   **what was tried**, not necessarily what shipped, and that the divergence
   lives in the progress evidence. Without that sentence a reader reasonably
   assumes the hypothesis describes the delivered work, which is the assumption
   this finding was made under.
3. **Do not mint a second attempt for a route change.** The work is one coherent
   repair, and `BLIND_RETRY_REQUIRES_NEW_HYPOTHESIS` exists to keep it that way —
   splitting it would make `attempt_count` count routes instead of repairs, which
   is the same reading error `### A concurrent head move strands every open
   attempt` already warns about for its re-bind pair.
4. Consider whether a machine-readable marker is worth buying, or whether the
   evidence sentence is enough. The evidence is free text by design; a structured
   field would be checkable but is a schema change to the most-appended event
   type. Decide, implement one, record the other's rejection with its reason.

#### Scope

- Files: `start-impl/SKILL.md`, `references/lineage-v4.md`; a schema change only
  if step 4 chooses it, in which case `lineage/schema.py` and
  `lineage/projection_handlers.py` come with it
- New files: none
- Dependencies: none

#### Definition of Done

- [ ] `start-impl/SKILL.md` requires the divergence in the final
      `attempt_progressed` evidence, naming the rejected route and what refuted it
- [ ] `references/lineage-v4.md` states that the hypothesis is what was tried,
      beside the digest-input rules where a reader meets it
- [ ] The rule explicitly refuses a second attempt for a route change, with the
      `attempt_count` reason
- [ ] Step 4's decision is implemented and the rejected option recorded with its
      reason, next to the code or contract that invites it
- [ ] Exact-string tests pin both sentences, scoped between anchors and
      mutation-checked; the pin asserts the restating cross-reference is **not**
      inside the scoped region
- [ ] `attempt_pcp_c_integration_window` is left exactly as it is — it is
      evidence, and no route may retroactively rewrite it
- [ ] **(orchestrator-confirms)** `lint --root .` complete on the real ledger,
      with no attempt's recorded state changed
- [ ] `python3 -m unittest discover -s tests -t .` passes; `ruff` and `mypy` clean

#### Edge cases

- A route change that happens *before* any `attempt_progressed` is appended —
  the rule must say which event carries it when there is only one
- A workstream whose cards diverge in different directions: the attempt is the
  unit, so the evidence describes the attempt's route, not each card's
- If step 4 chooses a schema field, every historical `attempt_progressed` lacks
  it — it must be optional and its absence must mean "no divergence recorded",
  never "no divergence happened"

#### Test scenarios

- **Unit:** the pinned sentences are present in both files and scoped
- **Unit:** the cross-reference is absent from the scoped region
- **Unit (mutation):** delete the refuse-a-second-attempt sentence → the test fails
- **Integration (if step 4 adds a field):** an `attempt_progressed` without it
  still validates, and one with it round-trips through the projection

#### Dependencies

- Blocked by: none
- Blocks: nothing

---

## Execution plan

### Round 1

- **Agent 1 — Workstream A: What the graph says was tried** — IMPL-1 — files: `start-impl/SKILL.md`, `references/lineage-v4.md`, `tests/test_lineage_v4_attempt_verify_reconcile.py` — complexity: M — model: opus

### Round 2 (sequential) — Integration

- Full suite, `ruff`, `mypy`, coverage against `fail_under=73`, and
  `python3 references/lineage-v4.py lint --root .`.

| Round | Agents | Cards | Complexity | Model | Dependencies |
|-------|--------|-------|------------|-------|--------------|
| 1     | 1 | 1 | M | opus | none |
| 2     | 1 sequential | integration | S | opus | Round 1 |

### File ownership map

| Workstream | Owns |
|---|---|
| A | `start-impl/SKILL.md`, `references/lineage-v4.md`, `tests/test_lineage_v4_attempt_verify_reconcile.py` |

**Cross-guide collision.** `start-impl/SKILL.md` is also edited by
`art_v5p_findings_plan_20260729`'s workstream A and `art_fg_plan_20260729`'s
workstream B; `references/lineage-v4.md` is also edited by
`art_fg_plan_20260729`'s workstream B. Run the three rounds sequentially rather
than concurrently.

---

## Handoff — observations this planning run made about the pipeline

Recorded once, in `art_fg_plan_20260729`'s handoff table, for the same reason
stated there: a reworded row opens a second case beside the one it meant to
continue.
