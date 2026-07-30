# Implementation Guide — Attempt header compatibility

- **Source:** `docs/impl-guides/attempt-header-art_attempt_header_compatibility_proposal_20260730.md`
- **Generated:** 2026-07-30
- **Severity filter:** N/A — operator capability proposal
- **Toolkit version:** 1.30.0

## Lineage

- **Project:** `project_claude_skills` / `github.com/mkoslacz/claude-skills`; initiative `N/A`
- **Planning run / guide artifact:** `run_attempt_header_compatibility_plan_20260730` / `art_attempt_header_compatibility_plan_20260730`
- **Based on:** source artifact `art_attempt_header_compatibility_proposal_20260730` at `sha256:38ee34a85a9e08c5936abbb3b0d5d2cd32bf6861399eaca28b9a24bdc143307f`, produced by `run_attempt_header_compatibility_proposal_20260730`, at exact ref set `repo_claude_skills` / `toolkit` → `sha256:9cedfbb05378aef67f5d24b75028d42a4a3033756c77611a7df75ae3eebef965`; graph frontier at planning preflight was `evt_e14e529e17410b9c93e1b99a`.
- **Cases:** `case_0d83003319a63256300084a5` and `case_720b8d25a7e620e4b13b7f0a` — capability cases; each card below names exactly one and the workstream attempt covers both.
- **Authority:** this immutable plan is not an attempt, implementation, integration, verification, merge, deployment, or proof that a host displayed a worker brief.

## Semantic retrieval

- **Semantic summary:** Restore strictly byte-bound dispatch for historical registered implementation guides by recognizing only their established Markdown presentation grammar, while retaining literal digest checks and preventing any worker brief from being written before its attempt is sealed in the graph.
- **Delivery state:** planned — not implementation, verification, integration, or delivery evidence.
- **Source provenance:** operator proposal at content-addressed worktree ref set `sha256:9cedfbb05378aef67f5d24b75028d42a4a3033756c77611a7df75ae3eebef965`.
- **Retrieval terms:** guide-bound attempt; legacy header grammar; raw-byte digest; Markdown code span; canonical hypothesis; sealed dispatch; external worker brief.

## Scope and refusal boundary

The compatibility layer is a presentation parser, not a migration of historic
strategy semantics. It may accept only the known code-span and immediate-next-line
layouts after raw-byte binding and independent canonical digest derivation. It
must not change a registered guide, accept a noncanonical digest convention, or
introduce a guide-to-sidecar mapping.

A pre-plan scan of the 121 registered workstream headers found that 84 have a
canonical semantic hypothesis/strategy once only the two historical presentation
forms are read. The other 37 have missing or genuinely noncanonical fields and
must remain refused. If one of those workstreams needs execution later, it needs
a new immutable guide through its own source-bound planning flow; this guide does
not authorize a mass reissue.

## New pattern introduced

| Pattern | Created by | Location | Used by |
|---|---|---|---|
| Strict dual presentation grammar for byte-bound attempt headers | IMPL-1 | `lineage/attempt_header.py` | `start-impl/tools/attempt_dispatch.py`, guide-bound attempt writer |

## Workstream A — Bound legacy header grammar and sealed dispatch

**Attempt:** attempt_attempt_header_compatibility_20260730
**Hypothesis ID:** hyp_677019ccc9c8a6a3 — sha256:677019ccc9c8a6a332f429b8b342c70dca8081db89b88424176f3dc9a9c24541
**Approach digest:** sha256:abaab52ea44babfb3a17a3dde824c1c802461b1a0b3dce5986d91435203f3c27

**Hypothesis:** A byte-bound parser that recognizes only the legacy code-span and adjacent-line layouts will admit the existing registered guide headers without accepting normalized or invented statements.
**Approach:** Extend the parser with exact legacy token and adjacency rules, then prove the accepted historical bytes and malformed near-misses in focused tests.

### IMPL-1: Parse only the established legacy header presentation grammar

**Source:** `docs/impl-guides/attempt-header-art_attempt_header_compatibility_proposal_20260730.md#PROP-1EB860A90FCA`
**Case ID:** `case_0d83003319a63256300084a5`
**Source artifact:** `art_attempt_header_compatibility_proposal_20260730` at `sha256:38ee34a85a9e08c5936abbb3b0d5d2cd32bf6861399eaca28b9a24bdc143307f`
**Severity/Priority:** capability — no severity
**Workstream:** A — Bound legacy header grammar and sealed dispatch
**Model:** opus

#### Context

`parse_bound_attempt_header` already provides the right authority boundary: it
reads one guide byte buffer, verifies its registered raw digest, and derives the
hypothesis ID and strategy digest. The historical Audit guide prints identifiers
and digests in Markdown code spans, while Flow revision 2 also uses an exact
adjacent-line form for a hypothesis or strategy digest. The new parser treats
that presentation as a different value and blocks the still-valid immutable
guides.

#### What to do

1. Keep raw-byte digest verification before parsing and keep every hypothesis,
   root-cause, and approach sentence literal. Add a small, explicit token parser
   that accepts either one bare token or exactly one complete Markdown code span
   for attempt IDs and digest values; never strip arbitrary Markdown or trim a
   statement.
2. Add only the two established adjacent-line forms: a code-span hypothesis
   digest immediately following a code-span ID plus an em dash, and a
   code-span strategy digest immediately following its otherwise empty label.
   The next physical line must be the complete token, with no blank line,
   prefix, suffix, second token, or unrelated prose.
3. Retain canonical bare inline syntax as the preferred format for new guides.
   Validate every accepted form by independently deriving
   `sha256({"hypothesis": ...})`, `hyp_<first-16-hex>`, and the matching
   root-cause or approach digest; reject mixed strategy kinds, duplicate fields,
   noncanonical semantics, malformed wrapping, and byte mutation.
4. Keep generic `append` unable to emit `attempt_started`; accepted historical
   headers may reach the graph only through the existing dedicated writer under
   its append lock.

#### Scope

- Files: `lineage/attempt_header.py`, focused start-implementation and lineage
  contract tests
- New files: none unless a tiny immutable fixture is needed to make a negative
  grammar test self-contained
- Dependencies: standard library only
- Must not change: registered historical guide bytes, case identity, generic
  lifecycle writers, digest algorithm, or strategy semantics

#### Definition of Done

- [ ] The exact registered bytes for Audit workstream G and Flow revision 2
      workstream G parse to their already registered hypothesis IDs and digests.
- [ ] New canonical, bare one-line headers still parse without a compatibility
      branch changing their returned statements.
- [ ] Tampered guide bytes, a wrong ID or digest, mixed strategies, duplicate
      values, a blank or nonadjacent continuation, multiple code spans, and
      surrounding presentation text all fail closed.
- [ ] A sample from the known semantically noncanonical historical headers
      stays refused after presentation parsing; compatibility never becomes a
      legacy-digest bypass.
- [ ] **(orchestrator-confirms)** Generic `append` still refuses an
      `attempt_started` event and the dedicated writer accepts only a header
      whose raw bytes match the registered guide digest.

#### Test scenarios

- **Unit:** Parse canonical bare values, inline code spans, and each exact
  adjacent-line variant; assert returned text is literal and digest-derived.
- **Integration:** Parse the two immutable registered guide files at their
  registered digests; mutate an in-memory copy or use a mismatching expected
  digest and assert no event can be prepared.

#### Dependencies

- Blocked by: none
- Blocks: IMPL-2

### IMPL-2: Seal the attempt before exposing any worker brief

**Source:** `docs/impl-guides/attempt-header-art_attempt_header_compatibility_proposal_20260730.md#PROP-F13A98F885BE`
**Case ID:** `case_720b8d25a7e620e4b13b7f0a`
**Source artifact:** `art_attempt_header_compatibility_proposal_20260730` at `sha256:38ee34a85a9e08c5936abbb3b0d5d2cd32bf6861399eaca28b9a24bdc143307f`
**Severity/Priority:** capability — no severity
**Workstream:** A — Bound legacy header grammar and sealed dispatch
**Model:** opus

#### Context

The dispatch command promises to emit a worker brief only after recording its
guide-bound attempt, but its current CLI path writes `--output` before the
authoritative append. A stale frontier or guide refusal can therefore leave a
worker-visible instruction for an attempt that does not exist.

#### What to do

1. Preserve read-only request compilation and external-output path validation
   before the writer, but move the actual external file creation until after
   `append_guide_bound_attempt` has returned successfully.
2. Preserve the existing race-resistant external-output boundary and exact
   deterministic JSON on success. Do not change the structured brief, graph
   event, exit-status schema, or stdout content.
3. Make failures observationally atomic for `--output`: header, graph, and
   stale-head refusal must leave the requested destination absent and must not
   replace a pre-existing file.

#### Scope

- Files: `start-impl/tools/attempt_dispatch.py`, focused execution-contract
  tests
- New files: none
- Dependencies: IMPL-1's parser contract
- Must not change: output-directory safety checks, output location policy,
  graph writer authorization, or worker-brief schema

#### Definition of Done

- [ ] A refused append leaves no newly created `--output` file and does not
      modify a pre-existing destination.
- [ ] On a successful append, `--output` and stdout contain the same canonical
      worker brief after the attempt exists in the graph.
- [ ] Invalid output paths still fail before graph mutation and do not create a
      file.
- [ ] Existing dispatch validation, generic-writer refusal, and external-output
      race protections remain covered by focused tests.

#### Test scenarios

- **Unit:** Stub a writer refusal after successful preparation and assert the
  output path is untouched; assert a successful writer produces the exact JSON.
- **Integration:** Exercise the CLI with a real temporary ledger and external
  path for accepted and stale/refused attempts, then compare filesystem and
  stdout state.

#### Dependencies

- Blocked by: IMPL-1
- Blocks: nothing

## Execution plan

### Round 1

- **Agent 1 — Workstream A: Bound legacy header grammar and sealed dispatch** — IMPL-1, IMPL-2 — files: `lineage/attempt_header.py`, `start-impl/tools/attempt_dispatch.py`, focused tests — complexity: M — model: opus

### Round 2 — Integration

- Verify parser, dispatch, generic-writer boundary, and all affected real guide
  bytes together before continuing Audit G, Audit C, or Flow G.
