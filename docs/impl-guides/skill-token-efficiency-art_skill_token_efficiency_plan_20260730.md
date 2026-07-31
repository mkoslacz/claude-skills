# Implementation Guide — Lossless local skill-token efficiency

- **Source:** `docs/impl-guides/skill-token-efficiency-art_skill_token_efficiency_proposal_20260730.md`
- **Generated:** 2026-07-30
- **Severity filter:** N/A — operator capability proposal
- **Toolkit version:** 1.30.0

## Lineage

- **Project:** `project_claude_skills` / `github.com/mkoslacz/claude-skills`; initiative `N/A`
- **Planning run / guide artifact:** `run_skill_token_efficiency_plan_20260730` / `art_skill_token_efficiency_plan_20260730`
- **Based on:** source artifact `art_skill_token_efficiency_proposal_20260730` at `sha256:c827d0127c53784b4e5269cbc36777ecdbb1fc280ce0ad36ee563dc74b4e9cac`, produced by `run_skill_token_efficiency_proposal_20260730`, at exact ref set `repo_claude_skills` / `toolkit` → `sha256:1170d00294824303894b975112442249b22c4a97f3707020ccd295261e8f39e6`; graph frontier at planning preflight was `evt_8f86ad7cfea855bc20490a1e`.
- **Cases:** `case_cf8cf55d3d77ed246cebb0fd` and `case_94350212ede69330afd000f7` — capability cases; each card below names exactly one.
- **Authority:** this immutable plan is not an implementation, integration, verification, deployment, or a claim about client-side prompt tokenization or caching.

## Semantic retrieval

- **Semantic summary:** preserve complete local evidence outside the repository and expose only bounded, digest-backed summaries to model-facing flows and successful quality gates.
- **Delivery state:** planned — not implementation, integration, or verification evidence.
- **Source provenance:** operator proposal at content-addressed worktree ref set `sha256:1170d00294824303894b975112442249b22c4a97f3707020ccd295261e8f39e6`.
- **Retrieval terms:** compact graph query; byte-exact external payload; SHA-256 receipt; quiet passing test; Node coverage evidence.

## Scope and evidence boundary

This guide changes only repository-owned local output behavior. It does not
measure, suppress, or claim any client-side prompt tokenization, cache hit, or
inter-agent context reuse. “Lossless” means that every compact result names an
external byte-for-byte full payload and its SHA-256 digest; it never means
dropping facts, silently truncating output, or replacing a caller's existing
default full-JSON API.

No card writes a lineage event merely by producing an external evidence file.
No card calls a network service. A compact success summary is evidence of its
own local command only, not proof of an implementation attempt, graph
integration, verification, release, or user-visible delivery.

## New pattern introduced

| Pattern | Created by | Location | Used by |
|---|---|---|---|
| Opt-in compact graph-result transport | IMPL-1 | `lineage/cli.py` plus lineage instructions | model-facing, scoped graph reads that still retain exact full JSON |
| Digest-backed quiet quality evidence | IMPL-2 | terminal router test and Node coverage runner | local successful test/coverage gates |

## Workstream A — Preserve full graph reads outside stdout

**Attempt:** attempt_skill_token_efficiency_graph_20260730
**Hypothesis ID:** hyp_45db365b79a401de — sha256:45db365b79a401de59e32ee2bac679a62ed0bfa060f3558f9855f41121f81860
**Approach digest:** sha256:fc92e8ee2cc6d4038c4a229342dbea8027b3a28d8b827c48bd73392fe30cfa69

**Hypothesis:** An opt-in compact graph-query transport can preserve every selected graph byte outside the repository while a bounded stdout receipt supplies the facts needed for routing.
**Approach:** Keep `project-cases` default stdout unchanged; when an explicit external output path is supplied, atomically write the canonical full projection there, hash it, and emit only selection metadata and the immutable file receipt.

### IMPL-1: Retain complete graph facts without forcing them through stdout

**Source:** `docs/impl-guides/skill-token-efficiency-art_skill_token_efficiency_proposal_20260730.md#PROP-LOSSLESS-GRAPH-TRANSPORT`
**Case ID:** `case_cf8cf55d3d77ed246cebb0fd`
**Source artifact:** `art_skill_token_efficiency_proposal_20260730` at `sha256:c827d0127c53784b4e5269cbc36777ecdbb1fc280ce0ad36ee563dc74b4e9cac`
**Severity/Priority:** capability — no severity
**Workstream:** A — Preserve full graph reads outside stdout
**Model:** opus

#### Context

The default `project-cases` response is correct and its full structure is
needed for machine clients. It becomes excessively expensive only when a
model-facing caller needs a few routing facts while retaining the rest as an
audit artifact. The replacement must be opt-in and must not weaken the only
read path for full per-case history.

#### What to do

1. Extend `project-cases` with one explicit compact-transport option accepting
   an output path outside the repository. Without that option, retain the exact
   current full-JSON stdout shape, ordering, exit status, and `--case-id`
   behavior.
2. In compact mode, compute the same canonical full projection that default
   mode would emit, atomically write its exact UTF-8 bytes to the requested
   external file, calculate SHA-256 over those bytes, and print only a bounded
   JSON receipt. The receipt must identify the path, byte count, digest,
   selected-case count, and projection status; it must not embed cases,
   attempts, observations, or titles.
3. Fail closed before writing when the path is missing, unsafe, inside the
   repository, a symlink escape, a directory, or collides with an existing
   nonempty evidence file. Do not add a graph event, mutate the graph, or use
   an implicit temporary location.
4. Document the exact default/compact distinction in the lineage contract and
   direct `start-impl` and `impl-verify` model-facing read procedures to select
   case IDs and use compact transport when raw details are evidence rather than
   active reasoning input. Keep the source artifact, graph, and attempt
   authority boundaries unchanged.

#### Scope

- Files: `lineage/cli.py`, focused lineage projection/CLI tests,
  `references/lineage-v4.md`, `start-impl/SKILL.md`, `impl-verify/SKILL.md`,
  and `CLAUDE.md` only where the command inventory needs the new invocation.
- Dependencies: standard library and existing canonical graph projection only.
- Must not change: default `project-cases` JSON, projection semantics, graph
  writers, case status semantics, or any output unrelated to the opt-in mode.

#### Definition of Done

- [ ] Default `project-cases` output remains byte-for-byte compatible for the
      same graph and arguments.
- [ ] Compact mode's external file is byte-for-byte equal to default output for
      the same scoped query, and its reported digest and byte count match it.
- [ ] Compact stdout is bounded and contains no case title, observation,
      attempt, or nested history payload.
- [ ] Unsafe, in-repository, symlink-escaping, directory, and collision paths
      fail closed without a graph or evidence-file mutation.
- [ ] The relevant local skill procedures prescribe scoped compact reads where
      full payload must be retained but not placed in the active model context.

#### Test scenarios

- **Unit:** Build a fixture graph, compare default stdout bytes with the
  compact evidence file, assert the digest/byte count and absence of nested
  data in compact stdout.
- **Negative:** Cover omitted path, repository path, symlink escape, directory,
  and pre-existing-file rejection while asserting ledger bytes are unchanged.
- **Contract:** Lock the default CLI surface and the exact instruction links so
  future changes cannot silently turn compact mode into the new default.

#### Dependencies

- Blocked by: none
- Blocks: nothing

## Workstream B — Make passing quality gates quiet but inspectable

**Attempt:** attempt_skill_token_efficiency_quality_20260730
**Hypothesis ID:** hyp_d1f9d95ce0983e87 — sha256:d1f9d95ce0983e87aeb4b2197ca3890a1808fe5b58dceebe207d8015c9876727
**Approach digest:** sha256:7067d74086ff2b156c6a36ac5692255a7c0e6de149e0154e5ed6909959902f96

**Hypothesis:** Separating successful quality-gate presentation from retained raw evidence can remove repeated output noise without weakening assertions, coverage ratchets, or failure diagnostics.
**Approach:** Remove passing router-matrix debug printing while retaining it as assertion messages, and make the Node coverage wrapper persist its raw child transcript to an external evidence file before printing a bounded digest-backed result.

### IMPL-2: Keep full local test evidence while bounding successful output

**Source:** `docs/impl-guides/skill-token-efficiency-art_skill_token_efficiency_proposal_20260730.md#PROP-COMPACT-QUALITY-EVIDENCE`
**Case ID:** `case_94350212ede69330afd000f7`
**Source artifact:** `art_skill_token_efficiency_proposal_20260730` at `sha256:c827d0127c53784b4e5269cbc36777ecdbb1fc280ce0ad36ee563dc74b4e9cac`
**Severity/Priority:** capability — no severity
**Workstream:** B — Make passing quality gates quiet but inspectable
**Model:** opus

#### Context

Passing router-matrix fixtures are already asserted yet currently print their
full nested facts. The Node coverage wrapper needs the complete child
transcript to parse a ratchet but forwards it to stdout even after a clean
result. Both paths can retain evidence without presenting all bytes every run.

#### What to do

1. Replace the router matrix's passing-test `print()` with an assertion message
   that carries the same canonical diagnostic only if an assertion fails. Add a
   focused regression test proving that a successful selected matrix test emits
   no fixture stdout and keeps all existing branch assertions.
2. Extend `design-prototype/tools/quality/run-node-coverage.js` with a safe
   external evidence-file interface. It must persist the complete raw child
   stdout/stderr bytes before parsing or deciding success/failure, report that
   file's path, byte count, and SHA-256 in its bounded result, and support a
   caller-chosen path outside the tool directory. A safe OS temporary default
   may support the existing package command, but an explicit path remains
   available and in-repository/symlink-escaping targets fail closed.
3. On success, print only the coverage-ratchet facts, evidence receipt, and no
   full child transcript. On failure, retain the full evidence file and emit a
   bounded actionable diagnostic while preserving the nonzero exit behavior.
   Do not mask an invalid coverage report, a child failure, or a write error.
4. Document the new coverage evidence command and receipt in
   `design-prototype/tools/README.md`; retain the existing quality baselines,
   npm audit policy, package command names, and no-network boundary.

#### Scope

- Files: `tests/test_terminal_continuation_router.py`, focused terminal
  continuation quality tests, `design-prototype/tools/quality/run-node-coverage.js`,
  its Node quality tests, and `design-prototype/tools/README.md`.
- Dependencies: standard library / Node built-ins only.
- Must not change: router decisions, test fixture inputs, coverage baseline
  values, npm audit policy, package command names, or network behavior.

#### Definition of Done

- [ ] A passing router matrix no longer prints its full facts, while a failed
      assertion still includes the complete corresponding diagnostic.
- [ ] A passing Node coverage gate prints a bounded digest-backed summary and
      retains a byte-exact raw child transcript outside the repository.
- [ ] An explicit unsafe evidence path fails closed; a write failure or child
      failure remains nonzero and leaves no false pass receipt.
- [ ] Existing `npm run test:coverage` continues to work with a safe external
      default, and callers can name their own safe external evidence file.
- [ ] Focused Python and Node tests lock success quietness, evidence-byte
      integrity, failure behavior, and unchanged coverage ratchet enforcement.

#### Test scenarios

- **Unit:** Exercise Node runner with injected child output; verify external
  bytes/digest, bounded stdout, explicit path validation, write failure, and
  nonzero child behavior.
- **Integration:** Run the actual local coverage command with a temporary
  external evidence file; re-hash it and assert the ratchet result and
  expected test count.
- **Regression:** Run the selected router matrix in a subprocess and assert it
  passes with no JSON fixture stdout; make one deliberately invalid expected
  branch prove the diagnostic remains present.

#### Dependencies

- Blocked by: none
- Blocks: nothing

## Execution plan

### Round 1 (parallel)

- **Agent 1 — Workstream A: Preserve full graph reads outside stdout** — IMPL-1 — files: lineage compact transport, focused projection/CLI tests, lineage and execution instructions — complexity: L — model: opus
- **Agent 2 — Workstream B: Make passing quality gates quiet but inspectable** — IMPL-2 — files: router test, Node coverage runner/tests, tooling README — complexity: M — model: opus

### Round 2 — Integration

- Merge the non-overlapping workstreams, compare the compact graph evidence
  bytes to default `project-cases`, run focused Python tests, then run the full
  local Python suite and Node quality gates. Record only local test facts and
  the exact evidence-file receipts for independent verification.
