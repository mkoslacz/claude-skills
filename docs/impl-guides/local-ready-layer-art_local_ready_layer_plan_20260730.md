# Implementation Guide — Local ready-layer execution

- **Source:** `docs/impl-guides/local-ready-layer-art_local_ready_layer_proposal_20260730.md`
- **Generated:** 2026-07-30
- **Severity filter:** N/A — operator capability proposal
- **Toolkit version:** 1.30.0

## Lineage

- **Project:** `project_claude_skills` / `github.com/mkoslacz/claude-skills`; initiative `N/A`
- **Planning run / guide artifact:** `run_local_ready_layer_plan_20260730` / `art_local_ready_layer_plan_20260730`
- **Based on:** source artifact `art_local_ready_layer_proposal_20260730` at `sha256:dcf111eeac833d789262ef0071f19c76e2b32ae4607a30d779be62e68852f8f5`, produced by `run_local_ready_layer_proposal_20260730`, at exact ref set `repo_claude_skills` / `toolkit` → `sha256:55bef93c05458f48934b3ecc1dedc2f95a27fa25bb9453b7d0f55c46740979dc`; graph frontier at planning preflight was `evt_cdf24e5b797fa2dfe998b3fd`.
- **Cases:** `case_ba9d276e4e3f6992c05a3ed8` and `case_23fda91e92d3b1cd6c1f01ed` — capability cases; each card below names exactly one.
- **Related deferred case:** `case_fa55c760cf997a1f79fd1ee1` remains in the immutable Flow guide and was deferred by an explicit outcome event because its UI-specific delivery requirement is not the selected local product scope.
- **Authority:** this immutable plan is not an attempt, implementation, integration, verification, deployment, UI presentation, or proof that a launched local command completed useful work.

## Semantic retrieval

- **Semantic summary:** execute the ready workstream layer locally through exact argv/worktree descriptors, retain only process-lifecycle facts outside the repository, and document the boundary so local execution is never confused with graph or delivery authority.
- **Delivery state:** planned — not implementation, verification, integration, or UI evidence.
- **Source provenance:** operator proposal at content-addressed worktree ref set `sha256:55bef93c05458f48934b3ecc1dedc2f95a27fa25bb9453b7d0f55c46740979dc`.
- **Retrieval terms:** local ready layer; local argv; isolated worktree; process receipt; all-start-before-wait; manifest digest; no graph write.

## Scope and evidence boundary

This guide adds repository-local process execution only. It accepts precompiled
planning data and explicit local command descriptors. Its receipt may say that
a process started, exited, failed, or was cancelled; it cannot say that a
worker made a correct change, that an attempt was integrated, that a user saw
anything, or that verification succeeded. `attempt_dispatch.py` remains the
separate authority for opening graph attempts and is not in this guide's scope.

The runner must never use a shell string or infer a command from guide prose.
It must launch exactly the compiled ready layer: no missing, extra, duplicate,
or serial-only descriptors. It must keep both descriptors and the receipt
outside the repository where required, and it must leave `.review-lineage`
untouched.

## New pattern introduced

| Pattern | Created by | Location | Used by |
|---|---|---|---|
| Local ready-layer process runner with process-only receipt | IMPL-1 | `start-impl/tools/local_ready_runner.py` | local operator execution after independent attempt dispatch |
| Local execution invocation contract | IMPL-2 | `references/start-impl-local-ready-runner.md` | `start-impl` procedure and command registry |

## Workstream A — Run each ready workstream locally before waiting

**Attempt:** attempt_local_ready_layer_a_20260730
**Hypothesis ID:** hyp_d45ac0cdd0266dc4 — sha256:d45ac0cdd0266dc4cea5ed3bf31bc8b745571c7e244a2195fdd57e05b86d0786
**Approach digest:** sha256:2b3f4e67008513cfe52d29043a825499202f468b4dc39de7fafdfee86c10a5cf

**Hypothesis:** A bounded local process runner that validates a compiled ready layer and starts each declared local command before waiting can execute lawful fan-out without a client host or a UI claim.
**Approach:** Accept one externally stored compiled manifest and one exact local launch descriptor per ready workstream; validate identity and ownership, start all argv commands with subprocess.Popen before any wait, then emit an out-of-repository local-process receipt that records only observed process outcomes.

### IMPL-1: Execute a compiled ready layer with a local process receipt

**Source:** `docs/impl-guides/local-ready-layer-art_local_ready_layer_proposal_20260730.md#PROP-LOCAL-RUNNER`
**Case ID:** `case_ba9d276e4e3f6992c05a3ed8`
**Source artifact:** `art_local_ready_layer_proposal_20260730` at `sha256:dcf111eeac833d789262ef0071f19c76e2b32ae4607a30d779be62e68852f8f5`
**Severity/Priority:** capability — no severity
**Workstream:** A — Run each ready workstream locally before waiting
**Model:** opus

#### Context

`round_manifest.py` can prove the planned ready layer, but it deliberately
does not execute it. The selected local workflow needs an explicit runtime
boundary that can spawn known local argv commands without turning a plan or
stdout into delivery evidence.

#### What to do

1. Add `start-impl/tools/local_ready_runner.py` with one local CLI accepting
   `--root`, a manifest file, a launch-request file, and an out-of-repository
   receipt output. Rebuild the supplied manifest with `compile_round_manifest`
   or validate its canonical compiled shape, require its digest, and refuse
   a `plan_vs_derived` deviation.
2. Define a bounded JSON request with an explicit nonempty argv array and an
   absolute, distinct local worktree for every ready workstream. Require an
   exact bijection with `ready_layer`, forbid duplicates, extras, missing
   descriptors, shell-text commands, the repository root, and nested/shared
   worktrees. Do not discover a command, infer ownership, or create a
   worktree.
3. After all preflight and external-output checks complete, call `Popen` once
   for every descriptor before calling any `wait`/`communicate`/polling method.
   If spawning later descriptors fails, terminate and reap the earlier local
   children, record the observed cancellation/failure facts only where a
   receipt can lawfully exist, and return a nonzero status. If a child fails,
   terminate/reap remaining children; never label the round successful.
4. Write a new external JSON receipt only after the runner knows the observed
   local lifecycle. Include manifest/request identity, workstream ID, argv
   digest, worktree, start/exit/failure/cancellation facts, and overall local
   runner outcome. Exclude `.review-lineage`, handoff delivery, UI, agent
   reasoning, graph integration, verification, queue, and wait-time claims.

#### Scope

- Files: `start-impl/tools/local_ready_runner.py`,
  `start-impl/tools/execution_contract.py`,
  `tests/test_start_impl_local_ready_runner.py`
- New files: the runner and its focused tests
- Dependencies: standard library only; it consumes existing compiled manifests
- Must not change: `start-impl/tools/attempt_dispatch.py`, graph writers,
  quality-receipt identity, or UI/delivery semantics

#### Definition of Done

- [ ] The runner starts every and only ready-layer argv descriptor before any
      wait, based on a digest-checked compiled manifest.
- [ ] A mismatch, serial planning deviation, descriptor duplication/omission,
      shell string, unsafe/shared worktree, unsafe output, spawn failure, or
      child failure fails closed and never reports overall success.
- [ ] Spawn failure and child failure terminate/reap prior or remaining local
      children deterministically; no partial success is emitted.
- [ ] A successful receipt is created outside the repository and records only
      local process facts; the runner makes no graph or UI/delivery claim.
- [ ] Tests prove that the runner never writes `.review-lineage`.

#### Test scenarios

- **Unit:** Use injected fake local processes to prove all spawns occur before
  the first wait, and cover spawn failure, nonzero exit, termination, reaping,
  request/manifest mismatches, unsafe paths, and descriptor-bijection errors.
- **Integration:** Invoke the CLI with three harmless local argv fixtures,
  compare the external receipt to expected process-only facts, and assert the
  repository ledger bytes are unchanged.

#### Dependencies

- Blocked by: none
- Blocks: nothing

## Workstream B — Publish the local execution contract

**Attempt:** attempt_local_ready_layer_b_20260730
**Hypothesis ID:** hyp_290246c68250b44d — sha256:290246c68250b44dd555126957c7759f446a41640706bb78032aeafd91c953b6
**Approach digest:** sha256:832328aa91b5cfacf62357bee41a6744c99ff627e7df8e6fa371295f5750d845

**Hypothesis:** One local invocation contract and matching instructions can make every ready workstream runnable from the repository without treating planning data, stdout, or a client UI as evidence of delivery.
**Approach:** Document the local ready-layer runner beside manifest and attempt dispatch, require one isolated local worktree and exact argv descriptor per ready workstream, and state the runner's strict non-authority over lineage, verification, handoff delivery, and UI rendering.

### IMPL-2: Document the local ready-layer runner and its limits

**Source:** `docs/impl-guides/local-ready-layer-art_local_ready_layer_proposal_20260730.md#PROP-LOCAL-PROCEDURE`
**Case ID:** `case_23fda91e92d3b1cd6c1f01ed`
**Source artifact:** `art_local_ready_layer_proposal_20260730` at `sha256:dcf111eeac833d789262ef0071f19c76e2b32ae4607a30d779be62e68852f8f5`
**Severity/Priority:** capability — no severity
**Workstream:** B — Publish the local execution contract
**Model:** opus

#### Context

The compact execution kernel already separates graph attempt dispatch from a
compiled manifest. Without one documented local invocation point, an operator
can accidentally treat a planned layer or terminal output as execution proof.

#### What to do

1. Add `references/start-impl-local-ready-runner.md` with the exact CLI,
   request/receipt schemas, preflight ordering, descriptor bijection,
   worktree-isolation rule, and all-start-before-wait behavior established by
   IMPL-1's frozen interface.
2. Link that reference from `start-impl/SKILL.md`,
   `references/start-impl-dispatch.md`, and
   `references/start-impl-round-manifest.md`; update `CLAUDE.md` command
   inventory only as needed to make the local CLI discoverable.
3. State literally that legal attempt opening remains separate, the local
   receipt is process-only and out of repository, and it proves neither graph
   mutation nor verification nor user-facing delivery. Keep the completion
   route and existing terminal contract unchanged.
4. Add a compact documentation contract test that validates all command,
   boundary, and reference links against the actual runner interface. It must
   reject stale command spelling or language that upgrades a process receipt
   into delivery evidence.

#### Scope

- Files: `references/start-impl-local-ready-runner.md`,
  `references/start-impl-dispatch.md`,
  `references/start-impl-round-manifest.md`, `start-impl/SKILL.md`,
  `CLAUDE.md`, `tests/test_start_impl_local_ready_runner_docs.py`
- New files: the local runner reference and documentation-contract test
- Dependencies: frozen IMPL-1 interface only; workstream B does not edit its
  runtime or test files
- Must not change: graph writers, attempt-dispatch semantics, terminal
  continuation rendering, version, or changelog

#### Definition of Done

- [ ] The documented command, flags, schema names, worktree rule, and receipt
      location exactly match the runner.
- [ ] The kernel and command registry make the local entrypoint discoverable
      without copying a full procedure into multiple documents.
- [ ] Documentation unambiguously separates attempts, local process facts,
      graph integration, verification, and user-facing delivery.
- [ ] A focused contract test fails on a stale command or a forbidden evidence
      claim and passes on the approved local procedure.

#### Test scenarios

- **Unit:** Inspect every designated instruction and command registry against
  stable runner literals; reject stale CLI spelling, missing reference, and a
  forbidden claim.
- **Integration:** Compile a small manifest and follow the documented local
  command using a harmless argv fixture; assert only a process receipt exists.

#### Dependencies

- Blocked by: none — it may be implemented in parallel against this frozen
  interface
- Blocks: nothing

## Execution plan

### Round 1 (parallel)

- **Agent 1 — Workstream A: Run each ready workstream locally before waiting** — IMPL-1 — files: local runner, execution contract, focused runner tests — complexity: L — model: opus
- **Agent 2 — Workstream B: Publish the local execution contract** — IMPL-2 — files: local reference, scoped execution docs, command registry, documentation contract test — complexity: M — model: opus

### Round 2 — Integration

- Merge the two non-overlapping workstreams, run local-runner and existing
  execution-contract tests, then run the full Python suite. Preserve the
  process-only receipt and no-graph-write boundary for later independent
  verification.
