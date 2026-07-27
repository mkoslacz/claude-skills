# Implementation Guide — V4 lineage: operator language and recovery state

- **Source:** explicit user feedback in the 2026-07-26 conversation; the detached implementation-verification report is technical evidence only, not a planning source.
- **Generated:** 2026-07-26
- **Severity filter:** low — this is a workflow and communication repair proposal, not a finding import.
- **Toolkit version:** 1.13.0
- **Planning mode:** conversation-origin / graphless proposal.

## Authority and boundary

This is deliberately **not** a V4 continuation. It does not register an artifact,
run, case, attempt, observation, merge, deployment, or `verified_resolved`
transition. It cannot revive an archived guide or its cases/attempts, and it must
not be passed to `/start-impl` as though it were an authoritative successor.

The detached verification report is admissible here only as an example of the
wording defect. It is not the source of a new plan. Before implementation starts,
create a fresh, current root review of this repository, ingest that review at a
stable snapshot, and generate a new V4-authoritative guide from its exact
artifact/run/case references. This proposal should then be treated as explicit
product requirements for that fresh review and guide.

## Semantic retrieval

- **Semantic summary:** make V4 lineage states understandable to an operator by separating historical assessment from active authority, naming the difference between an initialized graph and an ingested current root review, and exposing one safe recovery action without weakening provenance controls.
- **Delivery state:** planned — this file is neither implementation, verification, merge, deployment, nor live evidence.
- **Source provenance:** explicit Mateusz feedback in the current conversation; supporting technical examples are `impl-verify/SKILL.md`, `references/lineage-v4.md`, `lineage/legacy_bootstrap.py`, and `lineage/cli.py` at the repository state of 2026-07-26.
- **Retrieval terms:** V4 lineage operator language, detached historical assessment, initialized graph, current root review, V3 handoff note, verified resolved, safe recovery action.

## What the current terms must mean to a person

| Current technical phrase | Required plain-language meaning |
|---|---|
| `detached` | **Ocena archiwalna:** porównaliśmy wskazany stary plan z kodem i testami, ale wynik nie należy do bieżącego cyklu pracy projektu. |
| V3 receipt | **Notatka przekazania V3 we wspólnej pamięci:** krótki wskaźnik do artefaktu i jego granic dowodowych. Nie jest zdarzeniem V4, nie zamyka sprawy i nie uruchamia pracy. |
| no V4 events appended | Oficjalny repozytoryjny rejestr spraw i dowodów nie został zmieniony. |
| `verified_resolved` | Konkretna sprawa w aktywnym grafie została zamknięta po pełnej, zarejestrowanej weryfikacji. To nie jest synonim zielonych testów, merge’u, deployu ani produkcji. |
| no merge/deploy/live proof | Nie udowodniliśmy, że zmiana trafiła do `main`, została wdrożona ani działa na produkcji. |
| fresh current root review required | Potrzebny jest nowy przegląd bazowy aktualnego kodu, potem jego ingress do nowego grafu i dopiero wtedy nowy V4 guide. |

The mandatory summary for the present class of result is:

> **Ocena archiwalna:** sprawdziliśmy, czy stary plan odpowiada kodowi, który zbadaliśmy. Wynik nie zamyka żadnego bieżącego zgłoszenia, nie może być podstawą kolejnego planu i nie potwierdza merge’u, wdrożenia ani produkcji.

It must also say, when true:

> **Nowy graf jest zainicjalizowany, ale nie ma jeszcze aktualnego przeglądu bazowego.** Stary guide i jego cases są celowo w archiwum. To nie jest „brak roota” ani błąd do naprawienia przez odtwarzanie starych cases.

## Findings to address

1. The current contract is technically safe but makes an operator infer the distinction between a historical report, V3 memory, V4 authority, closure, and release evidence.
2. `fresh root` is overloaded: it can describe the cutover that creates a new graph and the later current root review that populates it. This makes a valid, initialized graph sound missing or broken.
3. CLI/preflight output exposes low-level flags but no stable workflow stage or single authorized next action, so each skill can paraphrase it differently.
4. Detached delivery combines evaluation status with authority scope in labels such as `blocked-detached`, which obscures whether testing failed, the snapshot drifted, or the result is merely historical-only.
5. V3 wording makes a memory pointer sound like a second workflow ledger.
6. `lineage-v4.py snapshot` defines default exclusions for `.git` and `.review-lineage`, but the CLI passes a supplied `--exclude` list as a replacement, not an addition. The documented command adds `--exclude docs/audits`, so it accidentally loses both defaults and captures its own `.review-lineage/pending/<manifest>` file. Immediate verification returns `SNAPSHOT_EXTRA`; this is a contract defect, not source drift.
7. A fresh cutover may create an active graph before the current root review runs. If code changes in that gap, the graph remains empty (two initialization events, zero artifacts/runs/cases/attempts) but `ingest-review` rejects the new verified current snapshot with `STALE_CODE_HEAD:source_ref_set`. No legal integration exists because there is no attempt, case, or integration proof. Calling this merely “fresh root review required” hides an actual dead end.

---

### IMPL-1: Expose one canonical workflow-state model

**Source:** conversation finding 1–3
**Case ID:** assigned only by the future fresh root review
**Severity/Priority:** P1 — correctness of operator recovery
**Workstream:** A — lineage resolver and CLI
**Model:** opus

#### Context

`lineage/legacy_bootstrap.py` already determines whether a legacy guide is
eligible only for a detached assessment. `lineage/cli.py` exposes raw JSON, and
the skills translate it ad hoc. The existing safety fence must remain intact,
but the machine-readable answer needs a stable description of the workflow
stage and the one next action it authorizes.

#### What to do

1. Add a language-neutral state mapping in the lineage implementation, rather
   than embedding independent mappings in every skill.
2. Return `workflow_stage`, `authority_scope`, and
   `next_authorized_action` alongside existing raw reasons and exit codes.
3. Model, at minimum, these distinct states:
   - no active ledger;
   - incompatible pre-hardening ledger requiring archive → fresh-graph cutover;
   - active graph initialized but no current root review ingested;
   - normal active V4 continuation;
   - archived guide eligible only for a historical assessment;
   - snapshot drift after an assessment;
   - stale or ambiguous provenance.
4. Keep these fields descriptive only. They must not create authority, append
   an event, synthesize a case, import an attempt, or change an existing reason
   code or exit code.
5. Give the CLI a stable, documented way to emit the mapping so skills and
   external tools do not reverse-engineer it from prose.

#### Scope

- Files: `lineage/legacy_bootstrap.py`, `lineage/resolver.py`, `lineage/cli.py`, and any narrowly necessary shared type/helper.
- Tests: existing lineage fixture tests, especially legacy-bootstrap and resolver coverage.
- No changes to historical graph bytes, archive records, or vault entries.

#### Definition of Done

- [ ] Every listed state has a stable `workflow_stage`, `authority_scope`, and one `next_authorized_action`.
- [ ] Existing raw reasons, exit codes, and fail-closed decisions remain compatible.
- [ ] A graph initialized without an ingested review is named distinctly from a missing graph.
- [ ] A legacy guide remains historical-only and cannot acquire V4 write, plan, attempt, or closure authority.
- [ ] Regression fixtures cover every state and the no-reanimation boundary.

#### Test scenarios

- **Unit:** fixture matrices return the exact mapping for each stage.
- **Negative:** a detached legacy preflight still refuses V4 writes and cannot turn old cases/attempts into current objects.
- **Integration:** CLI output exposes both raw reasons and the canonical state mapping without changing resolver outcomes.

#### Dependencies

- Blocked by: none
- Blocks: IMPL-2, IMPL-3, IMPL-5

---

### IMPL-2: Make detached verification self-explaining

**Source:** conversation finding 1 and 4
**Case ID:** assigned only by the future fresh root review
**Severity/Priority:** P1 — operator comprehension
**Workstream:** B — implementation-verification output
**Model:** opus

#### Context

`impl-verify/SKILL.md` correctly fences a detached assessment, but its required
phrases read like an internal ledger log. The user needs to know first whether
the assessment ran, what it was allowed to prove, what it did not prove, and
the one safe recovery action.

#### What to do

1. Replace opaque combined delivery labels in user-facing output with two
   explicit axes:
   - **Stan oceny:** passed / partial / blocked;
   - **Zakres uprawnienia:** active V4 / historical-only.
2. Keep the technical delivery identifier for provenance, but place it after a
   mandatory Polish summary block:

   ```markdown
   ## Co to znaczy dla Ciebie
   - Stan oceny:
   - Co sprawdziliśmy:
   - Czego wynik nie oznacza:
   - Jedyny dozwolony następny krok:
   ```

3. Require the canonical definition of **ocena archiwalna** for every detached
   report and final chat handoff.
4. Explain snapshot drift separately: tests and observations can be valid for
   an earlier tree while being unusable as evidence for the current tree; this
   is not a claim that the code is bad.
5. Name `verified_resolved`, merge, deploy, and live proof as separate axes in
   one compact table. Do not remove the technical provenance section.

#### Scope

- Files: `impl-verify/SKILL.md`, `references/lineage-v4.md`.
- Tests: a documentation/contract test that validates mandatory wording and
  rejection of detached reports as `/impl-guide` or `/start-impl` inputs.

#### Definition of Done

- [ ] Every detached report has the plain-language block before ledger detail.
- [ ] No user-facing result calls an initialized-but-unreviewed graph a missing root.
- [ ] `blocked` explains the actual failing boundary; `historical-only` explains authority independently.
- [ ] The report says exactly what has not been proven: merge, deploy, and live behavior are never inferred from test evidence.
- [ ] The legacy guide cannot be silently redirected into planning or implementation.

#### Test scenarios

- **Contract:** inspect the required templates and examples for all four plain-language fields.
- **Negative:** detached wording never authorizes V4 write, planning, implementation, or closure.
- **Regression:** a stale snapshot message says why the evidence cannot bind the current tree.

#### Dependencies

- Blocked by: IMPL-1
- Blocks: IMPL-5

---

### IMPL-3: Publish one recovery decision table for all entry points

**Source:** conversation finding 2 and 3
**Case ID:** assigned only by the future fresh root review
**Severity/Priority:** P1 — consistent recovery path
**Workstream:** C — shared lineage documentation
**Model:** opus

#### Context

The same lifecycle appears in review, planning, implementation, verification,
and merge skills. Repeating individual prose interpretations causes wording
drift and makes an archive cutover sound like a graph failure.

#### What to do

1. Add one shared operator reference, for example
   `references/lineage-v4-operator-guide.md`, with this decision table:

   | What I see | What it means | Only authorized next action | Never do |
   |---|---|---|---|
   | No ledger | no authoritative workflow exists yet | snapshot → current root review → ingress | invent events from old reports |
   | Incompatible legacy ledger | preserve old bytes and create a new graph through the cutover | archive → initialize fresh graph → current root review | repair/import legacy cases in place |
   | Fresh graph, no current review | the graph is healthy but contains no current findings yet | stable snapshot → current root review → ingress | call it “no root” or revive old cases |
   | Archived guide | historical assessment only | detached assessment, or begin a current root review | use it as `/impl-guide` or `/start-impl` input |
   | Stale/ambiguous snapshot | evidence cannot bind the requested current state | refresh the exact snapshot/provenance | guess a newer report or ref |

2. Link every V4 entry-point skill to this one reference:
   `extended-code-review`, `redo-code-review`, `merge-reviews`, `impl-guide`,
   `start-impl`, and `impl-verify`, plus any producer skill that can establish
   a root review.
3. Use the exact recovery sentence for the present situation:

   `napraw aktualne problemy → stabilny snapshot → fresh current root review → ingress → nowy V4 guide`

4. Make the no-reanimation rule prominent in the table and all relevant paths.

#### Scope

- New file: `references/lineage-v4-operator-guide.md`.
- Files: the relevant `SKILL.md` files and `references/lineage-v4.md`.
- Tests: a content contract that every entry point links to the shared reference.

#### Definition of Done

- [ ] The six state categories above have a single canonical interpretation.
- [ ] Each gives exactly one authorized recovery action and an explicit prohibition.
- [ ] Every affected skill links to the shared table instead of maintaining divergent recovery prose.
- [ ] The present current-root path says not to import or revive archived cases/attempts.

#### Test scenarios

- **Documentation contract:** all listed entry-point skills link to the same reference.
- **Review:** human-readable examples distinguish initialized graph from missing graph and archive from active continuation.

#### Dependencies

- Blocked by: IMPL-1
- Blocks: IMPL-5

---

### IMPL-4: Name V3 as memory, not workflow authority

**Source:** conversation finding 1 and 5
**Case ID:** assigned only by the future fresh root review
**Severity/Priority:** P2 — provenance clarity
**Workstream:** D — memory and handoff wording
**Model:** sonnet

#### Context

The V3 receipt is intentionally a lightweight bridge in the shared memory, but
its short technical name looks like a V4 record or deployment receipt. The
contract itself must not be changed or retrofitted.

#### What to do

1. In user-facing instructions and report handoffs call it **notatka
   przekazania V3 we wspólnej pamięci** before optionally showing the technical
   identifier.
2. Add a compact comparison table:

   | | V3 notatka przekazania | V4 event |
   |---|---|---|
   | Purpose | memory pointer and provenance | repository-local workflow history |
   | Authority | none | governs a case/attempt/verification transition |
   | Does not do | change code, graph, release, or case outcome | replace deployment/live proof |

3. Apply the wording consistently in `brain-memory`, `session-wrap-up`, and
   top-level user documentation.
4. Preserve `session_contract: 3`, append-only behavior, direct local write
   rules, existing V3 files, and the ban on copying full reports into the vault.

#### Scope

- Files: `brain-memory/SKILL.md`, `session-wrap-up/SKILL.md`, `README.md`.
- No vault migration and no schema change.

#### Definition of Done

- [ ] The first user-facing mention explains V3 in plain Polish.
- [ ] V3 is never described as V4 authority, closure, merge evidence, deployment evidence, or live proof.
- [ ] Existing receipt semantics and historical files remain unchanged.

#### Test scenarios

- **Documentation contract:** the comparison table and prohibited inferences are present in all three sources.
- **Regression:** no required V3 contract term or direct-local receipt rule is removed.

#### Dependencies

- Blocked by: none
- Blocks: IMPL-5

---

### IMPL-5: Lock the language and recovery boundary with tests and examples

**Source:** conversation findings 1–7
**Case ID:** assigned only by the future fresh root review
**Severity/Priority:** P1 — regression prevention
**Workstream:** E — end-to-end documentation and contract verification
**Model:** opus

#### Context

The safety boundary is valuable only if later edits cannot reintroduce an
ambiguous workaround such as treating a detached report as planning authority
or calling a healthy initialized graph missing.

#### What to do

1. Add focused automated tests for the new state mapping, CLI output, and
   legacy-detached non-authority guarantees.
2. Add a lightweight docs-contract test that checks:
   - each affected entry point links to the shared decision table;
   - detached reports require the plain-language block;
   - V3 versus V4 wording is present;
   - no wording permits reviving archived cases/attempts.
3. Extend README with a small `What state am I in?` section and diagram:

   ```text
   old incompatible graph → archive → new active graph → current root review → normal V4 planning
   archived guide → detached historical assessment only
   ```

4. Add Polish examples for each state and document the exact difference between
   test evidence, V4 closure, integration, deploy, and live proof.
5. Update `CHANGELOG.md` with a user-visible explanation of the behavior
   change and its explicit no-authority boundary.

#### Scope

- Files: lineage tests, a new or existing skill-documentation contract test,
  `README.md`, `CHANGELOG.md`.
- Must exercise IMPL-1 through IMPL-4 together.

#### Definition of Done

- [ ] All state mappings and documentation contracts pass in the normal local test command.
- [ ] README explains the two paths without requiring knowledge of `receipt`, `case`, or `detached`.
- [ ] Tests prove old guides/cases/attempts cannot be reanimated by any new recovery wording.
- [ ] Changelog explains that the improvement is observability and clarity, not a relaxation of V4 authority.

#### Test scenarios

- **Unit:** state map fixture per workflow stage.
- **Integration:** CLI plus detached preflight returns the same safe next action as the skill templates.
- **Negative:** assertion fails if any entry point reintroduces a planning path from a detached report.
- **Documentation:** render/read each Polish example as a stand-alone operator message.

#### Dependencies

- Blocked by: IMPL-1, IMPL-2, IMPL-3, IMPL-4, IMPL-6, IMPL-7
- Blocks: none

---

### IMPL-6: Make a V4 source snapshot valid immediately after its own capture

**Source:** conversation finding 6; reproduced on 2026-07-26 with
`SNAPSHOT_EXTRA:.review-lineage/pending/art_code_review_…snapshot.json`
**Case ID:** assigned only by the future fresh root review
**Severity/Priority:** P1 — a documented root-review path must be executable
**Workstream:** F — snapshot and ingress contract
**Model:** opus

#### Context

`lineage/snapshot.py` defines `DEFAULT_EXCLUSIONS = (".git", ".review-lineage")`.
The CLI's `--exclude` argument currently replaces that tuple when it calls
`create_snapshot`, rather than adding to it. The documented root-review command
therefore drops the V4 metadata exclusion as soon as it excludes generated
`docs/audits/`. Its own manifest becomes an extra in-scope entry. The failure
looks like source drift, but it is produced by the command itself.

#### What to do

1. Make CLI `--exclude` values **additive** to canonical defaults, never a
   replacement. A caller adding `docs/audits` must still get `.git` and
   `.review-lineage` excluded and recorded in the manifest.
2. Define `.review-lineage/pending/` and `.review-lineage/receipts/` as V4
   generated metadata beneath the already-canonical `.review-lineage`
   exclusion. Do not create a second, broad escape hatch for arbitrary output
   paths.
3. Update every producer skill that gives the snapshot command to show that
   `--exclude docs/audits` supplements the defaults, and require an immediate
   `verify-snapshot: complete` check.
4. Preserve the meaningful boundary: `docs/audits/` may be excluded only when
   it is generated report output, and no source directory may be hidden to
   obtain a green snapshot. Default exclusions must remain an explicit,
   documented policy; a project that declares V4 ledger bytes as audited source
   needs an explicit different workflow rather than a silent exception.
5. Replace technical failure wording with an actionable distinction:
   **"The snapshot command created untracked workflow metadata that was not
   declared generated output"** is a tool/configuration error; actual changed
   source remains **"the reviewed source changed after snapshot"**.

#### Scope

- Files: `lineage/snapshot.py`, `lineage/cli.py`, `references/lineage-v4.md`,
  `extended-code-review/SKILL.md`, and every V4 producer skill whose example
  writes under `.review-lineage/pending/`.
- Tests: snapshot/ingress fixtures plus documentation-command contract tests.
- No changes to historical graph bytes, active events, cases, or attempts.

#### Definition of Done

- [ ] The documented snapshot command followed by `verify-snapshot` is
  `complete` without any source change.
- [ ] Supplying `--exclude docs/audits` retains `.git` and `.review-lineage` in
  the manifest exclusion set.
- [ ] A generated manifest/request/receipt under the recognized staging
  directories does not invalidate its source snapshot.
- [ ] An unrelated new source file still returns `SNAPSHOT_EXTRA` and cannot
  be masked through an arbitrary `--exclude` value.
- [ ] A V4 event, case, or observation is never excluded as generated staging
  output.
- [ ] All relevant skills distinguish this self-produced-metadata failure from
  real source drift in plain language.

#### Test scenarios

- **Unit:** snapshot to `.review-lineage/pending/x.snapshot.json` with
  `--exclude docs/audits`, immediately verify it, and assert `complete` plus
  all three recorded exclusions.
- **Ingress:** create report/request metadata in the recognized directories;
  ingress still accepts the unchanged reviewed tree at the exact frontier.
- **Negative:** add a source file outside declared generated-output directories
  and assert `SNAPSHOT_EXTRA`; request an arbitrary source exclusion and assert
  rejection.
- **Documentation contract:** every copied command stays valid when pasted into
  a clean fixture.

#### Dependencies

- Blocked by: none
- Blocks: IMPL-5

---

### IMPL-7: Give an empty fresh graph one explicit baseline-advance path

**Source:** conversation finding 7; reproduced on 2026-07-27 by a verified
current root snapshot whose ingress returned `STALE_CODE_HEAD:source_ref_set`
against an active graph with exactly two initialization events and zero
workflow objects.
**Case ID:** assigned only by the future fresh root review
**Severity/Priority:** P1 — current root review must not dead-end after safe fixes
**Workstream:** G — fresh-root baseline transition
**Model:** opus

#### Context

The legacy cutover correctly activates a new graph at one exact current source
snapshot. If users then fix an independently authorized current issue before
the first root review, the initial refs become stale. `ingest-review` correctly
refuses to attach a new review to those old refs, but there is no legal event to
advance them: an integration requires cases, attempts, and an integration proof
that cannot exist before the first review. Reinitialization, archive revival,
manual event edits, or fabricated integration evidence would all violate the
authority model.

#### What to do

1. Add a read-only preflight that recognizes **only** this state: one complete
   active graph head, exact registered project/repository/component identity,
   exactly initialization events, and zero runs/artifacts/cases/attempts/
   observations. Return a stable workflow stage such as
   `empty_graph_baseline_stale` and one action code such as
   `advance_empty_root_baseline_then_review`.
2. Add a distinct confirmed writer (for example
   `root_baseline_advanced`) that records the old and verified new ref sets,
   snapshot digest, reason, actor confirmation, and expected graph frontier.
   It updates `current_refs` only for this empty-graph state; it must not alter
   immutable initialization bytes.
3. Make the transition one-time and fail closed if any review, case, attempt,
   artifact, observation, release, or parallel head exists. It is not a generic
   rebase, integration substitute, history repair, or way to reopen archives.
4. After a complete postflight, require a **new** snapshot and root review;
   never reuse the human report that was blocked at the older baseline.
5. Show the plain-language outcome in all producer skills:
   **"Graf jest zdrowy, ale pusty; kod zmienił się po jego inicjalizacji. Nie
   wolno reanimować archiwum ani udawać integracji. Najpierw jawnie przesuń
   baseline pustego grafu, potem wykonaj nowy root review."**

#### Scope

- Files: `lineage/model.py`, `lineage/resolver.py`, `lineage/cli.py`, linter
  and ingress/preflight helpers, `references/lineage-v4.md`, and all root-review
  producer skills.
- Tests: active-empty-graph fixtures, negative non-empty/parallel cases, and
  end-to-end root-review ingress after the transition.
- No archive import, no historical case/attempt mutation, no
  `verified_resolved`, and no deploy/live assertion.

#### Definition of Done

- [ ] The exact empty-but-stale state gets its own workflow stage and one
  authorized next action instead of a generic `fresh root required` message.
- [ ] An explicit baseline-advance receipt preserves the original initialization
  event and records old/new refs and confirmation.
- [ ] A non-empty graph, changed identity/scope, invalid snapshot, or parallel
  head cannot use the transition.
- [ ] The next current-root review ingests only a new snapshot after a complete
  baseline advance; its result opens current cases without reviving archived
  state.
- [ ] All other code-ref changes still require normal, case-scoped integration
  proof and cannot call this transition.

#### Test scenarios

- **Unit:** two-event graph + changed verified snapshot returns the specific
  preflight state; same graph with a run/case/attempt returns unavailable.
- **Integration:** confirm baseline advance, lint, create a second snapshot,
  ingest a root review, and assert only new cases/observations exist.
- **Negative:** reject guessed old heads, missing confirmation, source drift,
  archive references, `verified_resolved`, and a generic integration payload.
- **Documentation:** every producer reports the plain-language safe action and
  explicitly prohibits reinitialization and archive reanimation.

#### Dependencies

- Blocked by: IMPL-1 for canonical state naming
- Blocks: IMPL-5

---

## New patterns this guide introduces

| Pattern | Created by | Location | Used by |
|---|---|---|---|
| Canonical workflow-state mapping | IMPL-1 | `lineage/` and CLI output | all V4 entry points |
| Plain-language assessment and authority axes | IMPL-2 | `impl-verify` output contract | detached reports and final handoffs |
| Shared recovery decision table | IMPL-3 | `references/lineage-v4-operator-guide.md` | all producer, plan, implementation, and verification skills |
| V3 memory versus V4 authority comparison | IMPL-4 | memory/handoff documentation | receipts and operator summaries |
| Generated V4 staging exclusion | IMPL-6 | `lineage/snapshot.py` and producer commands | snapshot, verification, and ingress |
| Empty-graph baseline advance | IMPL-7 | explicit V4 transition and preflight | first current root review after post-cutover drift |

## Execution plan

### Round 1 (parallel)

- **Agent 1 — Workstream A: lineage resolver and CLI** — IMPL-1 — files: `lineage/*`, tests — complexity: L — model: opus
- **Agent 2 — Workstream B: implementation-verification output** — IMPL-2 — files: `impl-verify/SKILL.md`, `references/lineage-v4.md` — complexity: M — model: opus
- **Agent 3 — Workstream D: memory and handoff wording** — IMPL-4 — files: `brain-memory/SKILL.md`, `session-wrap-up/SKILL.md`, `README.md` — complexity: S — model: sonnet
- **Agent 4 — Workstream F: snapshot and ingress contract** — IMPL-6 — files: `lineage/snapshot.py`, CLI, producer docs, tests — complexity: M — model: opus

### Round 2 (after IMPL-1)

- **Agent 6 — Workstream C: shared lineage documentation** — IMPL-3 — requires: IMPL-1 — complexity: M — model: opus
- **Agent 5 — Workstream G: fresh-root baseline transition** — IMPL-7 — requires: IMPL-1 — files: model, resolver, CLI, docs, tests — complexity: L — model: opus

### Round 3 (sequential) — integration

- **Agent 7 — Workstream E: contract verification** — IMPL-5 — requires: IMPL-1 through IMPL-4, IMPL-6, and IMPL-7 — complexity: M — model: opus

| Round | Agents | Cards | Complexity | Dependencies |
|---|---:|---|---|---|
| 1 | 4 parallel | IMPL-1, IMPL-2, IMPL-4, IMPL-6 | L/M/S/M | none |
| 2 | 2 parallel | IMPL-3, IMPL-7 | M/L | IMPL-1 |
| 3 | 1 | IMPL-5 | M | IMPL-1–4, IMPL-6–7 |

## Required fresh-root handoff

After this proposal is reviewed, the authoritative path is:

1. Stabilize the `claude-skills` worktree and create a new current root review.
2. If the active graph is empty but its bootstrap refs are stale, use only the
   new explicit empty-graph baseline-advance protocol; never reinitialize it or
   manufacture integration proof.
3. Bind a newly captured review to its exact snapshot using V4 ingress.
4. Generate a new immutable V4 guide from the exact review artifact, run, cases,
   and graph frontier; use this proposal as explicit requirements, not as a
   substitute for the review.
5. Only then run `/start-impl`; do not use an archived guide or a detached
   report as a shortcut.

The OpenClaw `pip.conf` containment fix, trusted local tool policy, and merge
conflicts are a separate repository workstream. They must be fixed and merged
before its own fresh current root review begins; they do not justify importing
or resuming its archived V4 cases or attempts.
