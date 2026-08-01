# Implementation Guide — Lineage self-movement

- **Source:** `docs/impl-guides/lean-defect-repair-art_lean_defect_repair_20260731.md`
- **Generated:** 2026-08-01
- **Severity filter:** low — operator explicitly selected the existing case
- **Toolkit version:** 4.1.0

## Lineage
- **Project:** `project_claude_skills` / `github.com/mkoslacz/claude-skills`; initiative N/A
- **Planning run / guide artifact:** `run_lineage_self_movement_plan_20260801` / `art_lineage_self_movement_plan_20260801`
- **Based on:** source artifact `art_lean_defect_repair_20260731` at digest `sha256:70356f50d46df4c69655d3dc953c2842f1f8ea34a9264abc396d1a3af145cbaf`, produced by `run_lean_defect_repair_20260731` at `repo_claude_skills` / `toolkit` → `git:44833baddeced425d4853ba3cd9d455807dc6020`, `git-tree:2ad1f13ca7c3314d19a92541ce2ba7e1bda8edb4`, `sha256:58a6eb1cc1b4a10137bd49662047182a5ff91fc3c98c3f817396e380613d7d85`; planning frontier `evt_pointer_hygiene_verify_commit_move_20260801`.
- **Cases:** `case_46af27ef65ad6c5af15469be`.
- **Authority:** this immutable plan is not an attempt, integration, verification, merge, deployment, or live proof.

## Semantic retrieval
- **Semantic summary:** Remove the lineage pipeline's self-generated stale-head treadmill: persisting and committing a skill's own report and graph currently advances Git beyond `current_refs`, causing the next skill to demand operator approval for movement the operator did not make; the plan separates provenance persistence from the tracked source head while preserving real external-movement and concurrency refusals.
- **Delivery state:** planned — this guide is not implementation, verification, merge, or deployment evidence.
- **Source provenance:** `docs/impl-guides/lean-defect-repair-art_lean_defect_repair_20260731.md` at `git:44833baddeced425d4853ba3cd9d455807dc6020`.
- **Retrieval terms:** lineage self-movement; current_refs treadmill; pipeline-owned commit; non-self-referential ledger; stale-head confirmation; sidecar provenance; real code movement guard

## Workstream A — Non-self-referential lineage persistence

**Attempt:** `attempt_lineage_self_movement_20260801`
**Hypothesis ID:** `hyp_d4f68acb8e9fdab3` — `sha256:d4f68acb8e9fdab35a826905019e8ad2f75243af46f4befe235f987be499397b`
**Root cause digest:** `sha256:00564018dfb9ddae9d0bcb9640517edf70dcd545d445cc2f3fe5136f349b1a2f`

**Hypothesis:** Moving lineage persistence off the tracked source tree and settling each skill-owned artifact commit in the same invocation will eliminate self-generated stale-head prompts without weakening real code-movement checks.

**Root cause:** The graph stores its own events and artifacts in the repository whose Git head it tracks, so completing one pipeline step necessarily advances the checkout beyond current_refs and makes the next step treat pipeline output as unapproved external movement.

### IMPL-1: Break the graph-write → Git-head → graph-write recursion

**Source:** lean defect repair implementation report, finding 5; operator correction reproduced during this planning run
**Case ID:** `case_46af27ef65ad6c5af15469be`
**Source artifact:** `art_lean_defect_repair_20260731` at `git:44833baddeced425d4853ba3cd9d455807dc6020`
**Severity/Priority:** low in source; operator-elevated process priority
**Workstream:** A — Non-self-referential lineage persistence
**Model:** opus

#### Context
The defect reproduced again without any operator code change: `impl-verify` verified `f18a518`, then committed its own report, graph events, and CLAUDE.md update as `4228be6`; `/impl-guide` saw `current_refs=f18a518`, classified the skill-owned commit as out-of-pipeline movement, and required operator confirmation before it could plan. An attemptless movement event records the new commit but writing or committing that event creates the same shape again.

#### What to do
1. Redesign lineage persistence so append-only graph writes do not modify the target worktree or its tracked source HEAD. Prefer a repository-portable sidecar such as a dedicated namespaced Git ref or an equivalent `.git`-owned store; do not replace one host-only absolute path with another.
2. Reorder document-producing flows around a final committed artifact revision: finalize bytes, commit the skill-owned artifact/update set, then atomically register the run/artifact and settle `current_refs` to that exact commit in the non-worktree ledger.
3. Preserve the existing event schema, CAS/frontier semantics, crash recovery, linter guarantees, and exact document-byte binding. If storage identity must change, define an explicit cutover receipt and keep old `.review-lineage/v4/events` history readable and byte-preserved.
4. Restrict interactive `out-of-pipeline` confirmation to movement the active invocation cannot prove it produced. Skill-owned finalization must complete its own settlement; arbitrary hand edits, unrelated commits, competing graph heads, revert/rollback/override, and unverifiable ancestry must continue to stop or ask.
5. Update every graph-touching skill, installer/bootstrap path, repository discovery rule, backup/recovery procedure, and contract test from the single shared storage boundary rather than duplicating per-skill exceptions.

#### Scope
- Files: lineage storage/model/writers, Git-head and locator seams, graph launcher/CLI, routing and artifact-finalization references, graph-touching skill contracts, setup/install paths, migration and end-to-end tests
- New files: a single shared sidecar-storage adapter and explicit migration/cutover support as required by the chosen design
- Dependencies: none

#### Definition of Done
- [ ] Writing a run, artifact registration, finding admission, verification batch, or movement record does not dirty the target worktree and does not advance its source Git HEAD.
- [ ] A document-producing skill can finalize and commit its own report/guide plus project update, settle the graph to that exact clean commit in the same invocation, and terminate with `current_refs` equal to the checkout without a follow-up movement event.
- [ ] **(record-required)** Paste an end-to-end two-session reproduction: complete a report-producing skill, start the next graph-touching skill without any operator edit, and show `lint=complete`, matching ref sets, zero `manual_hotfix` movement, and zero refresh question.
- [ ] **(record-required)** Paste the adversarial control: make an unrelated code commit or hand edit between skills and show that the next flow still returns the documented stale/dirty recovery boundary rather than auto-carrying it.
- [ ] Existing graphs have an explicit, idempotent migration/cutover path; old events remain byte-identical and no synthetic case, attempt, integration, or closure is invented.
- [ ] CAS, concurrent writers, crash recovery, divergent heads, revert/rollback/override, artifact-byte mutation, and repository/component identity retain fail-closed tests.
- [ ] A clean clone plus the documented lineage-ref fetch/import procedure reconstructs the same graph frontier and artifact receipts without a machine-local absolute path.
- [ ] The ordinary full test suite, Ruff format/check, mypy, configured coverage gates, installer tests, and lineage lint pass.

#### Edge cases
- A skill writes both executable Markdown (`SKILL.md`) and a report; a run ends after registration but before settlement; a second writer advances the sidecar frontier; the source commit is amended; the graph ref exists remotely but not locally; an old checkout contains only tracked `.review-lineage/v4/events`; a repository is used through a worktree.

#### Test scenarios
- **Unit:** storage adapter path/ref resolution, atomic publication, CAS, migration idempotency, and classification of skill-owned versus external movement.
- **Integration:** review → committed report/graph settlement → impl-guide, and impl-guide → committed guide/graph settlement → start-impl, both with no self-generated movement prompt.
- **Recovery:** interruption before and after source commit, sidecar append, and frontier publication; each resumes or refuses with one deterministic route.

#### Dependencies
- Blocked by: none
- Blocks: nothing

## New Patterns This Guide Introduces

| Pattern | Created by | Location | Used by |
|---------|------------|----------|---------|
| Non-worktree lineage persistence | IMPL-1 | shared lineage storage adapter | all graph readers/writers and recovery |
| Same-invocation artifact settlement | IMPL-1 | artifact finalization contract | every document-producing graph skill |
| Proven pipeline-owned movement boundary | IMPL-1 | shared routing/head verifier | refresh confirmation and stale-head recovery |

## Planning-run observations

| Type | Severity | Location | Problem | Recommendation |
|------|----------|----------|---------|----------------|
| Refusal reproduced | medium | `/impl-guide` routing preflight after `4228be6` | The previous skill's own commit caused the next skill to require operator confirmation despite no operator change. The approved movement appended two events and proved the existing case remains operationally active. | Implement IMPL-1; do not add another per-skill exemption or suppress the refresh question without removing the recursive persistence cause. |

## Execution plan

### Round 1 (sequential foundation)
- **Agent 1 — Workstream A: Non-self-referential lineage persistence** — IMPL-1 — files: shared lineage storage, writers, contracts and tests — complexity: XL — model: opus

### Round 2 (sequential) — Migration and integration
- Exercise the real repository cutover on a disposable clone/fixture, run cross-surface gates, verify two-session no-prompt behavior and the external-movement negative control, then integrate only after every recovery path is reproducible.

| Round | Agents | Cards | Complexity | Model | Dependencies |
|-------|--------|-------|------------|-------|--------------|
| 1 | 1 | 1 | XL | opus | none |
| 2 | 1 sequential | migration + integration | L | opus | Round 1 |

