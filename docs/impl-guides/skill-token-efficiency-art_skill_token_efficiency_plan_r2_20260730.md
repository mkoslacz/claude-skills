# Implementation Guide — Lossless local skill-token efficiency, corrected successor

- **Source:** `docs/impl-guides/skill-token-efficiency-art_skill_token_efficiency_proposal_20260730.md`
- **Generated:** 2026-07-30
- **Severity filter:** N/A — operator capability proposal
- **Toolkit version:** 1.30.0

## Lineage

- **Project:** `project_claude_skills` / `github.com/mkoslacz/claude-skills`; initiative `N/A`
- **Planning run / guide artifact:** `run_skill_token_efficiency_plan_r2_20260730` / `art_skill_token_efficiency_plan_r2_20260730`
- **Based on:** source artifact `art_skill_token_efficiency_proposal_20260730` at `sha256:c827d0127c53784b4e5269cbc36777ecdbb1fc280ce0ad36ee563dc74b4e9cac`, produced by `run_skill_token_efficiency_proposal_20260730`, at exact ref set `repo_claude_skills` / `toolkit` → `sha256:1170d00294824303894b975112442249b22c4a97f3707020ccd295261e8f39e6`; graph frontier at planning preflight was `evt_skill_token_efficiency_plan_artifact_20260730`.
- **Supersedes:** `art_skill_token_efficiency_plan_20260730`, which remains immutable and received no attempt because its rendered approach token did not equal the registered header digest.
- **Cases:** `case_cf8cf55d3d77ed246cebb0fd` and `case_94350212ede69330afd000f7` — capability cases; each card below names exactly one.
- **Authority:** this immutable plan is not an implementation, integration, verification, deployment, or a claim about client-side prompt tokenization or caching.

## Scope and evidence boundary

This guide changes only repository-owned local output behavior. “Lossless” means
that every compact result names an external byte-for-byte full payload and its
SHA-256 digest; it never means dropping facts, silently truncating output, or
replacing a caller's existing default full-JSON API. No card writes a lineage
event merely by producing an external evidence file, and no card calls a
network service.

## Workstream A — Preserve full graph reads outside stdout

**Attempt:** attempt_skill_token_efficiency_graph_20260730
**Hypothesis ID:** hyp_45db365b79a401de — sha256:45db365b79a401de59e32ee2bac679a62ed0bfa060f3558f9855f41121f81860
**Approach digest:** sha256:f50e4bdf6a0acbc7dc6af3011fb9f48089d75234bec81fc81fb0cbac71e580a1

**Hypothesis:** An opt-in compact graph-query transport can preserve every selected graph byte outside the repository while a bounded stdout receipt supplies the facts needed for routing.
**Approach:** Keep the project-cases default stdout unchanged; when an explicit external output path is supplied, atomically write the canonical full projection there, hash it, and emit only selection metadata and the immutable file receipt.

### IMPL-1: Retain complete graph facts without forcing them through stdout

**Source:** `docs/impl-guides/skill-token-efficiency-art_skill_token_efficiency_proposal_20260730.md#PROP-LOSSLESS-GRAPH-TRANSPORT`
**Case ID:** `case_cf8cf55d3d77ed246cebb0fd`
**Source artifact:** `art_skill_token_efficiency_proposal_20260730` at `sha256:c827d0127c53784b4e5269cbc36777ecdbb1fc280ce0ad36ee563dc74b4e9cac`
**Severity/Priority:** capability — no severity
**Workstream:** A — Preserve full graph reads outside stdout
**Model:** opus

#### Context

The default `project-cases` response is correct and full structure remains
needed for machine clients. It is excessive only where a model-facing caller
needs routing facts but must retain the full projection as audit evidence. This
card adds an opt-in transport without weakening that read path.

#### What to do

1. Extend `project-cases` with one explicit compact-transport option accepting
   an output path outside the repository. Without the option, retain the exact
   existing full-JSON stdout shape, ordering, exit status, and `--case-id`
   behavior.
2. In compact mode, calculate the same canonical UTF-8 projection that default
   mode emits, atomically write its exact bytes to the external path, hash those
   bytes, and print only a bounded JSON receipt with path, byte count, digest,
   selected-case count, and projection status. It must not embed case titles,
   attempts, observations, or nested history.
3. Fail closed before writing for a missing, in-repository, symlink-escaping,
   directory, or colliding output target. Do not write an event or mutate the
   graph.
4. Document the default/compact distinction in the lineage contract and direct
   `start-impl` and `impl-verify` to use scoped compact reads when full details
   are retained evidence rather than active reasoning input.

#### Scope

- Files: `lineage/cli.py`, focused lineage projection/CLI tests,
  `references/lineage-v4.md`, `start-impl/SKILL.md`, `impl-verify/SKILL.md`,
  and `CLAUDE.md` only where command discovery needs it.
- Must not change: default `project-cases` JSON, graph projection semantics,
  graph writers, case states, or unrelated command output.

#### Definition of Done

- [ ] Default output is byte-compatible for the same graph and arguments.
- [ ] Compact evidence bytes equal default output for the same scoped query,
      and receipt digest and byte count match those bytes.
- [ ] Compact stdout is bounded and excludes nested case data.
- [ ] Unsafe targets fail closed without graph or evidence-file mutation.
- [ ] Local skill procedures prescribe scoped compact reads in the stated
      evidence-only situation.

#### Test scenarios

- **Unit:** Fixture graph comparison of default stdout and compact evidence,
  including digest, byte count, and bounded receipt assertions.
- **Negative:** Missing, in-repository, symlink-escaping, directory, and
  existing-file targets; ledger bytes remain unchanged.
- **Contract:** Default CLI and exact instruction links remain stable.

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

Passing router-matrix fixtures are already asserted but print their complete
facts. The Node wrapper needs a full child transcript for coverage parsing but
currently presents it on clean runs. Both can retain evidence without adding
repeated output.

#### What to do

1. Replace passing router-matrix fixture printing with assertion messages that
   retain the same canonical diagnostic only when an assertion fails. Add a
   focused regression test for successful zero-fixture stdout and existing
   branch assertions.
2. Give `run-node-coverage.js` a safe external evidence-file interface. It
   persists raw child stdout/stderr before parsing or deciding pass/fail,
   reports external path, byte count, and SHA-256 in a bounded result, supports
   a caller-chosen path outside the tool directory, and keeps a safe OS
   temporary default for the existing package command.
3. A successful coverage run prints only ratchet facts and receipt. A failed
   run retains full external evidence and returns a bounded actionable
   diagnostic with nonzero status. Invalid coverage, child failure, unsafe
   targets, and write errors all fail closed.
4. Document the interface in `design-prototype/tools/README.md` without
   changing package command names, coverage baselines, npm audit policy, or
   network behavior.

#### Scope

- Files: `tests/test_terminal_continuation_router.py`, focused terminal quality
  tests, `design-prototype/tools/quality/run-node-coverage.js`, its Node quality
  tests, and `design-prototype/tools/README.md`.
- Must not change: router decisions, fixture inputs, coverage baseline values,
  npm audit policy, package command names, or network behavior.

#### Definition of Done

- [ ] A passing router matrix emits no full fixture facts; failed assertions
      retain full corresponding diagnostics.
- [ ] A passing Node coverage run prints bounded digest-backed facts and keeps
      a byte-exact raw transcript outside the repository.
- [ ] Unsafe targets and failed writes/children remain nonzero and cannot emit
      a false pass receipt.
- [ ] `npm run test:coverage` still works with safe external default and an
      explicit safe path is supported.
- [ ] Focused Python/Node tests prove quietness, byte integrity, failure path,
      and unchanged ratchet enforcement.

#### Test scenarios

- **Unit:** Inject child output into the Node runner and check external bytes,
  digest, bounded stdout, path validation, write failure, and nonzero child.
- **Integration:** Run local coverage with a temporary external evidence path,
  re-hash it, and check the ratchet test count.
- **Regression:** Run selected router matrix subprocess with no success JSON;
  a deliberately invalid expected branch retains the diagnostic.

#### Dependencies

- Blocked by: none
- Blocks: nothing

## Execution plan

### Round 1 (parallel)

- **Agent 1 — Workstream A: Preserve full graph reads outside stdout** — IMPL-1 — lineage compact transport, focused tests, lineage and execution instructions — complexity: L — model: opus
- **Agent 2 — Workstream B: Make passing quality gates quiet but inspectable** — IMPL-2 — router test, Node coverage runner/tests, tooling README — complexity: M — model: opus

### Round 2 — Integration

- Merge the non-overlapping workstreams, compare compact graph evidence to
  default `project-cases`, run focused Python tests, then run full local Python
  and Node quality gates. Record only local test facts and exact external
  evidence-file receipts for independent verification.

