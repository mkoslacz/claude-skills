# Implementation Guide — Terminal continuation

- **Source:** `docs/impl-guides/terminal-continuation-art_terminal_continuation_proposal_20260730.md`
- **Generated:** 2026-07-30
- **Severity filter:** N/A — operator capability proposal
- **Toolkit version:** 1.30.0

## Lineage

- **Project:** `project_claude_skills` / `github.com/mkoslacz/claude-skills`; initiative `N/A`
- **Planning run / guide artifact:** `run_terminal_continuation_plan_20260730` / `art_terminal_continuation_plan_20260730`
- **Based on:** source artifact `art_terminal_continuation_proposal_20260730` at `sha256:4132912701acd8304e046567d355bc74f250b715a6e4efa49c88efe9c4511e45`, producing run `run_terminal_continuation_proposal_20260730`, at exact ref set `repo_claude_skills` / `toolkit` → `sha256:98a7c36c9ecf9eea5d52843e8fad5bdf2525fad91000e0fb6b096188b7c1f8e4`; graph frontier at planning preflight was `evt_1f9a552143e218ab77383e4c`.
- **Cases:** `case_8d2b9eae5e8f71063caf014c`, `case_e067e6acc8bfb9634c42d880`, `case_823b9b94beb68005007baf4e`, `case_9001d418acc194b598f59ba7`, and `case_8807ac3f532ab2ddb7330ffe` — each card below names exactly one; each workstream attempt scope is the union of its cards' cases.
- **Authority:** this immutable plan is not an attempt, integration, verification, merge, deployment, or live proof.

## Semantic retrieval

- **Semantic summary:** Introduce one terminal-continuation contract that gives every skill an append-only Brain Memory continuation, exact next-session handoff, and evidence-backed next action without turning handoffs into lineage authority or multiplying V3 session notes.
- **Delivery state:** planned — this guide is not implementation, verification, merge, or deployment evidence.
- **Source provenance:** operator proposal at content-addressed worktree ref set `sha256:98a7c36c9ecf9eea5d52843e8fad5bdf2525fad91000e0fb6b096188b7c1f8e4`.
- **Retrieval terms:** terminal continuation; Brain Memory; AI Continuations; next-session handoff; proactive recommendation; source-bound workflow; local vault; no automatic closure.

## Operator outcome and non-negotiable boundaries

Every **user-facing top-level invocation** of every discovered `*/SKILL.md`
must complete with the same terminal continuation behavior. This includes
`brain-memory` and `session-wrap-up`; internal helpers and a writer invoked to
produce the continuation do not recursively create another continuation.

The implementation must make these boundaries explicit:

| Need | Required result | It must not become |
|---|---|---|
| Remember the terminal result of every skill invocation | One compact append-only record under `AI/Continuations/` in the configured local vault | A copied report, transcript, graph-event mirror, or V3 session note per skill |
| Continue in a fresh session | One paste-ready prompt carrying exact evidence, boundary, restrictions, and primary action | A source of graph authority, a command that runs automatically, or a `latest` selector |
| Always show what to do next | One lawful primary action and one evidence-backed proactive recommendation | A random checklist, automatic attempt, case opening, closure, or scope expansion |
| Keep session history useful | Existing V3 `AI/Sessions/` remains one record per real session and durable result | A high-volume duplicate ledger or a retrofitted historical contract |
| Recover from an unavailable vault | Explicit structured `memory_write` failure plus the handoff | A silent skip, a false success, another host's path, or a Bot dispatch |

### The new memory boundary

Add a dedicated append-only `AI/Continuations/` channel with its own
`continuation_contract: 1`. It is part of the shared Brain Memory and is
semantic-indexable through the existing `AI/` corpus, but is intentionally
separate from `AI/Sessions/` V3:

1. A continuation is one compact pointer for one terminal skill invocation.
   Its deterministic `continuation_id` is derived from the skill, invocation
   identity, immutable output/run/ref/frontier facts where available, and
   terminal state. Repeating the same terminal result returns the existing
   record rather than overwriting or duplicating it; a changed boundary creates
   a new append-only record.
2. Its frontmatter has only bounded, structured facts: writer/tool and skill,
   terminal outcome, `memory_write` result, portable source/artifact/provenance
   refs, graph frontier when applicable, primary action, proactive action, and
   a review trigger. Its body contains `## State and boundary`,
   `## Next-session handoff`, and `## Memory routing`.
3. A skill consciously distils routing before calling the writer. The generic
   writer never infers a preference, edits `Working-Agreement`, `Current-State`,
   or `CLAUDE.md`, copies a report, or interprets report prose as an instruction.
   Those canonical changes remain explicit skill work and are recorded as
   routing facts.
4. A V3 session note is still written only when a real session produces a
   qualifying durable result. `session-wrap-up` can synthesize it once from the
   already-recorded continuations, but must not emit a duplicate continuation.

### Terminal outcome matrix

The router consumes structured terminal facts, never a prose `Next step` block:
skill/mode, terminal outcome, artifacts/runs/digests/ref set, graph head/lint,
case/attempt/integration/verification state, findings ingress and source
partition facts, quality evidence, explicit opt-ins, and named blockers. It
selects the first lawful primary branch below and always emits one separate
proactive recommendation with an evidence and `not_before` condition.

| Priority | Observed terminal state | Primary lawful action | Proactive recommendation rule |
|---|---|---|---|
| 1 | blocked, stale, invalid, or unavailable prerequisite | exact named unblock or an explicit `refresh-and-continue` confirmation followed by the same fresh preflight | state the review or verification that becomes useful only after the unblock |
| 2 | integrated attempt is implemented but unverified | exact fresh `/impl-verify` for guide, attempts, and verified ref | recommend a redo code review only after independent verification when change breadth warrants it |
| 3 | opted-in round has a complete fresh finding set | exact `/impl-guide --follow-findings` input; partition internally by source | recommend follow-findings first, then a broader review if the round has no full coverage |
| 4 | registered actionable rows have one lawful source | exact source-bound `/impl-guide` input | recommend `redo-code-review` when a comparable review exists and code has moved; otherwise a scoped/full review as evidence requires |
| 5 | registered guide has no started attempt | exact `/start-impl` input with guide receipt, case scope, and current heads | recommend a fresh review before or after implementation only with a stated coverage/staleness trigger |
| 6 | several named source tuples or foreign targets | a coverage index and exact per-source guide/verify/review/owner handoffs | recommend `/open-threads` only when a re-derived census is needed; never make a mixed-source mega-guide |
| 7 | no graph, partial root warning, or an inadmissible missing source | required scoped or full root review, with the named scope | recommend the smallest review that establishes missing evidence, not an unrelated audit |
| 8 | all scoped cases are independently verified and no active scoped work remains | next-cycle measurement or a fresh review only when evidence supports it | choose redo only with a comparable prior review and code movement; otherwise name the appropriate domain review or explicitly state that no extra action is due yet |

`--active-backlog` remains available only after an explicit operator opt-in and a
complete detached companion. `merge-reviews` remains presentation-only.
Neither an action nor its handoff may run another skill, register an artifact,
open/close a case, create an attempt, or change a graph head.

### Refresh-and-continue is a confirmation branch, not an abort

Every graph-touching skill must replace a generic stale-head abort with one
shared recovery classification and a user-visible question. It first takes the
fresh read-only evidence required by `references/lineage-v4.md`; it then offers
the operator a recommended, exact `refresh and continue` action or a safe stop
with a handoff. It must never silently retarget a source, mutate the graph, or
continue on a different head.

| Classified result | Required evidence before the question | What the confirmation permits | What remains blocked |
|---|---|---|---|
| One graph head and `STALE_CODE_HEAD`; fresh snapshot differs from graph current refs | verified current snapshot and exact old/current ref sets | record the documented out-of-pipeline movement on the stated current tree, then repeat the original preflight | any inferred attempt, closure, source substitution, or automatic follow-up |
| One graph head and only the caller's request is stale | verified snapshot equals graph current refs and the exact source still resolves | refresh the request's expected frontier and re-run the same resolver | selecting another artifact, digest, run, case, or source tuple |
| A concurrent graph advance leaves the original source legally carried forward | fresh resolver proves the exact source/ref/case tuple remains legal | rebuild the request against the fresh frontier and continue the same flow | a moved/changed source artifact, omitted case, or source merge |
| Several graph heads | resolver's ambiguity facts and every competing head | only an explicit reconciliation route/handoff | ordinary refresh-and-continue |
| Changed source bytes, incompatible carried-forward ref, or missing prerequisite | exact refusal reason and immutable source facts | no refresh; ask for the named new source/review/verification prerequisite | all downstream implementation/verification actions |

For a direct interactive invocation, print the classified evidence and ask
`Czy odświeżyć ten stan i kontynuować?` with the one exact authorized action.
For a non-interactive run, return `NEEDS_REFRESH_CONFIRMATION` and the same
paste-ready handoff; it does not wait, write, or assume consent.

## New patterns this guide introduces

| Pattern | Created by | Location | Used by |
|---|---|---|---|
| Append-only per-invocation continuation channel | IMPL-1 | configured vault `AI/Continuations/` and `brain-memory/tools/` | every skill terminal path |
| Structured terminal decision router and handoff template | IMPL-3 | `references/terminal-continuation.md` and focused helper | IMPL-1, IMPL-4, IMPL-5 |
| Fail-loud local memory-write result | IMPL-2 | continuation writer and doctor checks | every terminal report/handoff |
| Dynamic all-skill continuation contract test | IMPL-5 | `tests/` and shared-reference integrity checks | present and future skills |

## Workstream A — Derive safe handoffs and recommendations

**Attempt:** `attempt_terminal_continuation_a_router`
**Hypothesis ID:** `hyp_a793c39413e3606b` — `sha256:a793c39413e3606bcf8a93a4ca4ebd022e9482c0b45199a02f64ce783ababdf6`
**Approach digest:** `sha256:2e1da32d7027ce1f078d878395677b6d2a671da9aa345e5a1b378bd22d81a5a4`

**Hypothesis:** A shared router that derives the primary action, proactive recommendation, and handoff only from structured terminal facts can make continuation useful without granting it graph authority.

**Approach:** Define one terminal continuation schema and deterministic decision matrix that renders advisory handoffs from validated terminal facts.

**Files this workstream owns exclusively:** `references/terminal-continuation.md`,
the smallest dependency-free continuation-routing module under
`brain-memory/tools/`, router-specific fixtures/tests, and only the terminal
continuation and shared refresh-recovery sections it must add to
`references/goal-loop.md` and `references/lineage-v4.md`.

### IMPL-3: Render a complete, paste-ready next-session handoff

**Source:** `docs/impl-guides/terminal-continuation-art_terminal_continuation_proposal_20260730.md#item PROP-b57e9e3210a9`
**Case ID:** `case_823b9b94beb68005007baf4e`
**Source artifact:** `art_terminal_continuation_proposal_20260730` at `sha256:4132912701acd8304e046567d355bc74f250b715a6e4efa49c88efe9c4511e45`
**Severity/Priority:** capability — no severity
**Workstream:** A — Derive safe handoffs and recommendations
**Model:** opus

#### Context

Existing `NEXT STEP` sections are skill-specific prose. They do not reliably
carry the exact guide/report receipt, graph frontier, ref set, case/attempt
scope, delivery boundary, freshness requirement, or prohibited shortcuts that a
new session needs. Findings must remain in an artifact's `## Findings` table;
the handoff can point at them, but must never be a second findings channel.

#### What to do

1. Add `references/terminal-continuation.md` as the single source of truth for
   terminal behavior, field schema, size/portability limits, idempotency model,
   terminal-state handling, and the exact common invocation marker every skill
   must cite.
2. Define a validated continuation payload and renderer. It must accept only
   explicit terminal facts and create one handoff with: working repository or
   vault context, exact output/source artifact IDs/digests/runs/ref sets and
   graph frontier when they exist, quality evidence, work/integration/evidence/
   release/case boundary, unresolved rows, primary action, proactive action,
   blocker, and non-negotiable continuation constraints.
3. Make the displayed handoff prompt copyable verbatim and self-contained. It
   must direct a new session to re-run the required fresh resolver/lint or other
   preflight, name the exact path/receipt rather than `latest`, preserve sealed
   artifacts, prohibit manual case closure, and prohibit merging unrelated
   sources into one ordinary guide.
4. Keep no-graph, chat-only, blocked, report-only, and fully verified outcomes
   honest: omit unavailable IDs rather than inventing them; name the actual
   blocker or next evidence source; never upgrade delivery state.
5. Add goal-mode language so its primary action is the already-generated
   paste-ready `/goal` condition, while its proactive recommendation is clearly
   deferred until a terminal success/stop. Add the lineage boundary that every
   handoff/continuation is advisory and appends no graph event.

#### Scope

- Files: the shared reference, one small routing/rendering helper, focused tests,
  and the named cross-references only
- New files: one shared reference; minimal JSON fixtures only when they make
  validation deterministic
- Dependencies: standard library only
- Must not change: case-opening types, lifecycle writers, review merge authority,
  existing immutable reports, or graph resolution rules

#### Definition of Done

- [ ] One structured payload renders the identical core handoff in terminal
      output and in the continuation record
- [ ] The prompt includes exact evidence where available, explicit absence where
      unavailable, one primary action, one proactive recommendation, blockers,
      and continuation prohibitions
- [ ] A handoff with a `latest` selector, path-only identity, graph lifecycle
      request, report body/event JSON, or an inferred delivery state is rejected
- [ ] Goal mode and graphless/no-graph paths retain a lawful action without
      inventing lineage identity
- [ ] The handoff remains advisory: rendering it has no filesystem, graph, or
      process-execution side effect
- [ ] Existing `NEXT STEP` prose is redirected to the shared contract rather
      than becoming a competing router

#### Edge cases

- A source-bound guide has several cases but only a subset was selected for an
  attempt: carry the exact selected/outstanding distinction
- A verification report admits findings after it records original case results:
  point to the new cases without implying they were closed by that verifier
- A manually supplied text contains shell substitutions, a report body, or a
  filesystem path from another host: retain it only as literal bounded text or
  reject it; never execute, expand, or reclassify it
- A continuation has no graph because the skill is outside lineage: give the
  actual project/ref scope and avoid graph fields entirely

#### Test scenarios

- **Unit:** guide, implementation, verification, review, sweep, chat-only, and
  blocked payloads render deterministic prompts with only their lawful fields
- **Negative:** missing state, non-portable reference, `latest`, manual closure,
  an unbounded report body, or multi-source mega-guide instruction is refused
- **Integration:** a new-session prompt from an opted-in verify round directs to
  its exact follow-findings set while keeping the original closure boundary intact

#### Dependencies

- Blocked by: none
- Blocks: IMPL-1, IMPL-4, IMPL-5

### IMPL-4: Select a primary and proactive next action from evidence

**Source:** `docs/impl-guides/terminal-continuation-art_terminal_continuation_proposal_20260730.md#item PROP-c5f5637caa97`
**Case ID:** `case_9001d418acc194b598f59ba7`
**Source artifact:** `art_terminal_continuation_proposal_20260730` at `sha256:4132912701acd8304e046567d355bc74f250b715a6e4efa49c88efe9c4511e45`
**Severity/Priority:** capability — no severity
**Workstream:** A — Derive safe handoffs and recommendations
**Model:** opus

#### Context

The immediate pipeline transition is often necessary but not sufficient. A
guide should lead to implementation, an implemented attempt to independent
verification, and fresh implementation/verification findings to follow-up
planning — yet a current or redo review, active-backlog routing, or
open-threads sweep may be the right proactive assurance step. Today skills
offer varied prose and can accidentally suggest illegal aggregate work.

#### What to do

1. Implement the ordered primary-action matrix in the shared reference and
   routing helper. A blocked terminal state always wins over a pleasant-looking
   next phase; a recommendation must never skip the actual missing prerequisite.
2. Implement one always-present proactive recommendation with `when`, `why`,
   `evidence`, and `not_before`. It may be an explicit deferred recommendation
   when the primary action is blocked; it must never be a generic “consider a
   review” sentence.
3. Encode the lawful distinctions: exact fresh verify for implemented attempts;
   `--follow-findings` only with a complete opted-in set; ordinary
   source-bound planning for one source; partition/handoffs for several sources;
   `--active-backlog` only with an explicit complete companion; and
   `open-threads` as re-derived reconciliation rather than a merger/planner.
4. Use review recommendations proportionally. Choose a redo review only with a
   comparable prior review and moved code; otherwise choose a scoped/full review
   only when the actual coverage gap warrants it. Product, UX, conversion, or
   legal follow-ups need a scope signal, not a ritual recommendation.
5. Add the shared `refresh-and-continue` branch for every graph-touching skill.
   Classify stale/advanced/ambiguous results before asking the operator whether
   to refresh and continue. On a one-head out-of-pipeline move, verify the
   current snapshot first and ask for consent before the documented movement
   record; on a request-only stale result, re-resolve the same immutable input
   only after consent; on parallel heads, offer reconciliation rather than an
   ordinary refresh. A changed source/ref or missing prerequisite remains a
   named block with a fresh-source handoff.
6. Make the router refuse to return an automatic invocation. It may emit a
   paste-ready command/prompt and a named prerequisite, but it cannot execute a
   follow-up or mutate an attempt/case/graph state.

#### Scope

- Files: shared reference and routing helper already owned by this workstream
- Dependencies: IMPL-3
- Must preserve: `impl-verify` as the only closure authority; capability
  `verified_delivered` versus defect `verified_resolved`; presentation-only
  merge; source-tuple partitioning

#### Definition of Done

- [ ] Every terminal result receives exactly one primary action and exactly one
      proactive recommendation, both with a reason and precondition
- [ ] Blocked/stale/invalid results select their precise unblock before any
      downstream work
- [ ] A follow-findings, active-backlog, open-threads, merge, review, verify,
      guide, and start-impl branch is selected only from its stated evidence
- [ ] Several sources route to a coverage/handoff set, never a synthetic guide
- [ ] The proactive step is visibly advisory and may be deferred; no router path
      opens, closes, retries, merges, or runs work automatically
- [ ] Every graph-touching stale result produces a classified, user-visible
      refresh-and-continue question or an explicit non-interactive confirmation
      handoff; no lawful refresh silently changes a source, head, or case scope
- [ ] A one-head out-of-pipeline movement records nothing until the user confirms
      the exact documented movement route; multi-head ambiguity still requires
      reconciliation rather than a refresh
- [ ] **(record-required)** The test fixture prints the selected primary and
      proactive branch plus its input facts for every matrix row

#### Edge cases

- Fully verified scoped work with no comparable review must not falsely demand a
  redo review; it can name a condition for the next review cycle instead
- A fresh verify finding exists but the user did not opt into a round set: use
  the exact verification report as a normal source, not an invented sidecar
- An external/foreign target needs its owner or scoped target review handoff,
  not a local code-review command
- A partial-root warning is an actionable coverage gap even if the immediate
  guide/verify route is otherwise complete
- A direct `/start-impl`, `/impl-guide`, or review sees a moved graph after a
  fresh snapshot: it asks to refresh the exact flow, does not terminate with an
  unexplained stale result, and does not infer a new guide/report
- A graph has two heads: it exposes the reconciliation prerequisite and does not
  present a misleading “continue” choice

#### Test scenarios

- **Table-driven:** every priority row selects one lawful primary and one
  evidence-backed proactive output
- **Negative:** stale head, missing receipt, multiple source tuples, absent
  opt-in, presentation merge, and unverified case closure requests do not pick
  an executable but illegal action
- **Recovery:** request-only stale, one-head code movement, carried-forward
  source after an advance, parallel heads, and a changed source each emit the
  correct refresh/reconcile/fresh-source decision without appending before consent
- **Integration:** a completed round follow-up, a full active-backlog companion,
  and an open-threads sweep each produce different legal output

#### Dependencies

- Blocked by: IMPL-3
- Blocks: IMPL-1, IMPL-5

## Workstream B — Persist continuation pointers safely

**Attempt:** `attempt_terminal_continuation_b_writer`
**Hypothesis ID:** `hyp_d949ad13e4b0751d` — `sha256:d949ad13e4b0751df073b9c4369a6df635bf92bd4652d5f62f6e97a2c111e9cf`
**Approach digest:** `sha256:872635e83161f98335e613f97b76713794404cd872d81e9793295c2eb83c6869`

**Hypothesis:** A local, idempotent continuation writer can record exactly one bounded memory pointer per completed invocation while reporting unavailable vaults honestly.

**Approach:** Persist a validated continuation payload under AI/Continuations without touching V3 session notes or invoking another skill.

**Files this workstream owns exclusively:** the continuation writer and its
schema/fixtures under `brain-memory/tools/`, `brain-memory/setup/doctor.sh`,
the minimal setup/template/operator documentation needed for the new channel,
and writer/local-vault tests. It must not edit any `*/SKILL.md`.

### IMPL-1: Write one append-only Brain Memory continuation per invocation

**Source:** `docs/impl-guides/terminal-continuation-art_terminal_continuation_proposal_20260730.md#item PROP-7bd8f86de3c0`
**Case ID:** `case_8d2b9eae5e8f71063caf014c`
**Source artifact:** `art_terminal_continuation_proposal_20260730` at `sha256:4132912701acd8304e046567d355bc74f250b715a6e4efa49c88efe9c4511e45`
**Severity/Priority:** capability — no severity
**Workstream:** B — Persist continuation pointers safely
**Model:** opus

#### Context

The existing V3 session contract deliberately says one session note per real
session and only after conscious distillation. Writing a V3 note after every
skill invocation would create conflicting duplicate sessions. Conversely,
leaving every non-session skill with only “Suggested Memory Updates” does not
give the next session a reliable retrieval point. The required memory unit is a
small continuation pointer, not a synthetic session.

#### What to do

1. Add a dependency-free writer such as
   `brain-memory/tools/record-terminal-continuation.py`. It consumes an explicit
   validated JSON request, resolves only the configured local `vault_root`, and
   returns machine-readable JSON that a skill can display verbatim in its
   terminal result.
2. Establish `AI/Continuations/` and its own short manifest/template only after
   validating the configured vault and its writable `AI/` root. Use an
   append-only filename carrying timestamp, writer tool, skill, and a short
   continuation identity; create with exclusive semantics so nothing is
   overwritten.
3. Store one compact continuation pointer with stable `continuation_id`,
   terminal outcome/boundary, portable references, routing facts, exact rendered
   handoff, primary action, proactive action, and review trigger. Make retries
   for the same logical terminal result idempotent by scanning/validating the
   existing continuation identity; a changed terminal fact must create a new
   append-only record instead of editing the old one.
4. Keep V3 separate. The writer must not write `AI/Sessions/`, manufacture
   `record_type` or `delivery_state`, synthesize a session summary, or edit core
   vault files. `brain-memory` and `session-wrap-up` call this same writer once
   and suppress only the recursive internal call.
5. Add a read-only continuation-quality validator to the doctor surface. It
   validates new continuation manifests, pointer limits, IDs, required handoff
   sections, literal/non-executed text, and routing facts without changing V3
   validation or historical session records.

#### Scope

- Files: `brain-memory/tools/`, `brain-memory/setup/doctor.sh`, setup/readme/
  prompt/template material that documents local continuation writing, and tests
- New files: writer, continuation manifest/template, fixtures
- Dependencies: IMPL-3 and IMPL-4 for the request/renderer contract
- Must not change: `AI/Sessions/` V3 format, direct-local writer boundary,
  configured-vault resolution, MCP configuration, or event graph authority

#### Definition of Done

- [ ] A valid structured request creates exactly one compact record under the
      configured vault's `AI/Continuations/` and returns `written: true` with
      its portable path/reference
- [ ] Retrying the same continuation ID preserves the first file byte-for-byte;
      changing a terminal boundary creates a second append-only record
- [ ] Each record includes the rendered handoff, one primary action, one
      proactive action, explicit routing, and only bounded portable pointers
- [ ] A continuation never copies a report/event JSON/transcript or edits
      `AI/Sessions/`, core files, `Bot/Inbox`, `Drafts/`, `Quicknotes`, or
      `Dashboards`
- [ ] `brain-memory/setup/doctor.sh --continuation-quality` validates the new
      channel without retrofitting or invalidating historical V3 notes
- [ ] **(orchestrator-confirms)** `PYTHONPYCACHEPREFIX=/private/tmp/claude-skills-terminal-continuation-pycache python3 -m unittest tests.test_brain_memory_local_only tests.test_terminal_continuation_writer -q` passes from the main checkout

#### Edge cases

- Two skills finish in the same minute: identity and exclusive creation prevent
  a filename collision and neither record overwrites the other
- `brain-memory` is itself invoked: it records its terminal continuation through
  the writer but does not recursively invoke the terminal contract
- A terminal result has no artifact or graph: it writes an honest no-artifact
  pointer with the actual repository/vault context, not invented lineage IDs
- A prompt contains `$(...)`, backticks, or a JSON-like report excerpt: it stays
  literal bounded data and is never evaluated by the writer

#### Test scenarios

- **Integration:** temporary configured V3 vault accepts a valid continuation;
  the continuation validator and existing session-quality validator both pass
- **Idempotency:** identical request returns the same record; a changed terminal
  key appends an immutable successor
- **Safety:** full report body, event JSON, path traversal, shell-shaped text,
  unsupported fields, and a request that tries to mutate a core file are refused

#### Dependencies

- Blocked by: IMPL-3, IMPL-4
- Blocks: IMPL-2, IMPL-5

### IMPL-2: Fail loudly and preserve the handoff when memory cannot be written

**Source:** `docs/impl-guides/terminal-continuation-art_terminal_continuation_proposal_20260730.md#item PROP-07f6abf22cfa`
**Case ID:** `case_e067e6acc8bfb9634c42d880`
**Source artifact:** `art_terminal_continuation_proposal_20260730` at `sha256:4132912701acd8304e046567d355bc74f250b715a6e4efa49c88efe9c4511e45`
**Severity/Priority:** capability — no severity
**Workstream:** B — Persist continuation pointers safely
**Model:** sonnet

#### Context

The current shared-memory phase may silently not apply when a local vault is
missing. That makes a reported result look complete even though the requested
cross-session memory does not exist. The repair must not “help” by guessing a
path, using OpenClaw, or dispatching to the bot.

#### What to do

1. Make the writer validate config syntax, local `vault_root`, `AI/` layout,
   continuation manifest compatibility, directory type, write permission, and
   request schema before it creates anything.
2. On any unavailable/invalid/write-failed condition, return a stable,
   parseable result with `written: false`, a precise code/reason, the primary
   unblock needed to repair memory, and the already-rendered next-session
   handoff. Exit non-zero without leaving a partial record.
3. Define terminal adapter behavior: the report/guide/implementation/verify
   artifact remains truthful and finalized, but the final user-facing outcome
   must expose `brain_memory: unavailable | blocked | write_failed` rather than
   silently claiming a completed continuation. Do not turn an existing
   implementation into a fake graph failure.
4. Test the full negative matrix: no config, malformed config, absent path,
   non-directory root, absent/malformed continuation manifest, unwritable
   directory, collision, and unsupported payload. Confirm that no fallback
   touches MCP, network, Bot/Inbox, user-owned vault intake, or another host.
5. Document the exact remediation command/context in the handoff without
   automatically running setup or changing configuration.

#### Scope

- Files: writer/doctor/setup material and local-vault tests owned by this workstream
- Dependencies: IMPL-1
- Must preserve: completed source artifacts, no automated setup, no external
  network dependency, and no substitution of a session note for a continuation

#### Definition of Done

- [ ] Every unavailable or failed local-memory state returns a machine-readable
      reason, `written: false`, and a paste-ready handoff
- [ ] No failed request creates a continuation file, changes a V3 session note,
      or writes elsewhere in the vault or repository
- [ ] The final terminal adapter visibly distinguishes artifact delivery from
      continuation delivery rather than downgrading or fabricating graph state
- [ ] Existing local-only tests prove that no SSH, MCP, OpenClaw, or network
      command is required for a successful local write or attempted on failure
- [ ] The doctor reports continuation-only validation separately from V3 session
      quality and leaves historical V3 behavior unchanged
- [ ] **(record-required)** Negative fixtures retain the exact returned reason
      and prove zero continuation files were created

#### Edge cases

- A configured vault exists but its continuation directory was removed after a
  prior successful invocation: repair only under validated `AI/`, never under a
  guessed sibling path
- The continuation record itself is valid but a follow-up action is blocked:
  memory is written; the handoff names the workflow blocker separately
- A failed write occurs after an immutable report was registered: do not mutate
  that report to add a new error; expose the memory state only in the terminal
  continuation result

#### Test scenarios

- **Unit:** each filesystem/configuration refusal has a stable code and writes
  no record
- **Integration:** a valid configured local vault performs no network activity;
  an unavailable one still prints a handoff and never opens a bot dispatch
- **Regression:** existing V3 session-quality tests remain green with no
  migration of old notes

#### Dependencies

- Blocked by: IMPL-1
- Blocks: IMPL-5

## Workstream C — Adopt and enforce the contract everywhere

**Attempt:** `attempt_terminal_continuation_c_adoption`
**Hypothesis ID:** `hyp_d72a1fd4e256f767` — `sha256:d72a1fd4e256f76781e852c3e6a0393a56437d7d6b8124fc8076b1800e8814d2`
**Approach digest:** `sha256:050f2e3efb272ae085774df147e8a9f83885a2099d4ee4968cfeeeb89ca76684`

**Hypothesis:** A shared terminal contract referenced and tested by every discovered skill prevents memory, handoff, and next-action behavior from drifting.

**Approach:** Adopt one contract in all skill instructions and enforce it with dynamic discovery, fixture-level writer tests, and documentation.

**Files this workstream owns exclusively:** every current `*/SKILL.md`,
`references/memory-schema.md`, user-facing repository documentation
(`README.md`, `CLAUDE.md`, `AGENTS.md`, version/changelog if required by the
release policy), shared-reference integrity tests, and the new all-skill
terminal-contract test. It may update references authored in Workstream A only
through an agreed interface after those cards are complete.

### IMPL-5: Require the same terminal continuation from every present and future skill

**Source:** `docs/impl-guides/terminal-continuation-art_terminal_continuation_proposal_20260730.md#item PROP-b469d081c7d8`
**Case ID:** `case_8807ac3f532ab2ddb7330ffe`
**Source artifact:** `art_terminal_continuation_proposal_20260730` at `sha256:4132912701acd8304e046567d355bc74f250b715a6e4efa49c88efe9c4511e45`
**Severity/Priority:** capability — no severity
**Workstream:** C — Adopt and enforce the contract everywhere
**Model:** opus

#### Context

The repository currently discovers 18 `SKILL.md` directories, while older
documentation still says 17. Seventeen non-memory skills have different
`NEXT STEP` prose and only `session-wrap-up` conditionally writes shared memory.
Updating a few prominent skills would recreate the same drift the shared
reference pattern exists to prevent.

#### What to do

1. Add the identical, explicit terminal-continuation invocation marker to every
   discovered `*/SKILL.md`, including `brain-memory` and `session-wrap-up`.
   Run it only after that skill has finalized its report/artifact and all of its
   graph/quality gates; adapt existing `NEXT STEP` sections to supply facts to
   the shared contract rather than retaining a second decision algorithm.
2. Give every skill terminal behavior for `done`, `partial`, and `blocked`.
   Ensure non-report skills and chat-only outcomes still create a compact
   continuation pointer; ensure `brain-memory` and `session-wrap-up` use the
   writer once without recursion or duplicate V3 session records.
3. Harmonize conflicting instructions in `references/memory-schema.md`,
   `brain-memory/SKILL.md`, and `session-wrap-up/SKILL.md`: personal Claude
   memory remains session-wrap-up-owned, V3 session records remain one per real
   session, while shared `AI/Continuations/` is mandatory per terminal skill
   invocation. Preserve conscious routing and never call a continuation a V3
   session note.
4. Update repository documentation and setup-facing instructions with the new
   local-only channel, no-network/no-Bot boundary, current dynamically derived
   skill coverage, no-recursion rule, and exact diagnostic path. Keep the
   `AI/` vault map truthful without editing a user vault during repository
   documentation work.
5. Adopt the shared refresh-and-continue adapter in every graph-touching skill:
   it must diagnose a stale result, collect the exact read-only proof,
   ask whether to refresh and continue, and re-run the same preflight only after
   affirmative confirmation. It must distinguish a one-head movement, a
   request-only stale input, a legally carried-forward source, parallel heads,
   and a stale/changed source; only the first lawful movement route may record
   the existing documented head movement after consent. Non-graph skills leave
   graph fields absent and do not invent this prompt.
6. Add contract tests that dynamically discover `*/SKILL.md` and require the
   exact shared marker once per skill; fail for an unlisted future skill,
   hard-coded skill count, duplicated terminal algorithm, or missing terminal
   adapter. Add writer/router fixtures for report, plan, implementation,
   verification, review, no-graph, and blocked results.
7. Test the end-to-end invariant: a valid terminal invocation produces exactly
   one continuation; the record contains the same bounded handoff shown to the
   user; its recommendations are advisory; and its presence changes no graph
   event, case, attempt, integration, verification, release, or artifact.

#### Scope

- Files: all discovered skill documents, memory/reference/documentation files,
  tests, and only the version/changelog updates dictated by existing release policy
- Dependencies: IMPL-1 through IMPL-4
- Must preserve: sealed reports/guides, all graph authority boundaries, review
  source rules, V3 session history, external symlink ownership, and repository
  language policy

#### Definition of Done

- [ ] Dynamic discovery covers every current skill and fails when a newly added
      skill lacks exactly one shared terminal-continuation marker; no test or
      documentation relies on “17” or “18” as an authority
- [ ] Every terminal skill path produces the same bounded record, paste-ready
      handoff, primary action, and proactive recommendation after its own gates
- [ ] Existing `NEXT STEP` sections contain only skill-specific facts/constraints
      and defer action selection to the shared contract
- [ ] `brain-memory` and `session-wrap-up` write one continuation each without
      recursive invocations or duplicating `AI/Sessions/` V3 records
- [ ] All graph-touching skills offer the shared, evidence-backed
      refresh-and-continue confirmation on stale movement and preserve strict
      reconciliation/fresh-source boundaries where refresh is not lawful
- [ ] Continuation failure is visible in every terminal output while existing
      report/graph state remains truthful and untouched
- [ ] Contract, writer, doctor, and all-skill tests pass with redirected caches;
      mypy runs with no positional path; reference symlinks are checked only in
      the main checkout
- [ ] **(orchestrator-confirms)** `PYTHONPYCACHEPREFIX=/private/tmp/claude-skills-terminal-continuation-pycache XDG_CACHE_HOME=/private/tmp/claude-skills-terminal-continuation-xdg MYPY_CACHE_DIR=/private/tmp/claude-skills-terminal-continuation-mypy python3 -m unittest discover -s tests -t . -q` passes

#### Edge cases

- A future skill adds `SKILL.md` but no terminal behavior: discovery test fails
  before release rather than relying on a stale enumeration
- A skill produces no report because it only inspects or prepares context: its
  continuation is still a bounded result/handoff, not an invented artifact
- A report already contains a `Suggested Memory Updates` section: it remains
  input for conscious routing and is never copied or executed by the writer
- A quality gate finds an observation after a report is sealed: the continuation
  may name the correct observing route, but never inserts a finding into sealed
  bytes or opens a case itself
- A graph advances between a report and its planned action: the terminal output
  offers to refresh the same exact provenance; it never changes inputs merely to
  make the resolver green

#### Test scenarios

- **Contract:** all discovered skill documents reference the shared contract
  exactly once; adding a fixture skill without it fails
- **Local vault:** writer creates, validates, reuses, and refuses continuation
  records with no network or unrelated vault writes
- **End-to-end:** guide → start-impl → verify and a review/open-threads path each
  show distinct, lawful handoffs while graph event counts stay unchanged during
  continuation rendering/writing
- **Refresh:** each graph-touching skill has a one-head refresh path, a
  request-only stale path, a reconciliation-only parallel-head path, and a
  changed-source refusal; only an explicitly confirmed movement uses the
  lineage movement writer

#### Dependencies

- Blocked by: IMPL-1, IMPL-2, IMPL-3, IMPL-4
- Blocks: nothing

## Execution plan

### Round 1 (sequential foundation)

- **Agent 1 — Workstream A: Derive safe handoffs and recommendations** — IMPL-3, IMPL-4 — files: shared continuation reference and routing helper — complexity: L — model: opus

### Round 2 (after Round 1)

- **Agent 2 — Workstream B: Persist continuation pointers safely** — IMPL-1, IMPL-2 — files: `brain-memory/tools/` and setup diagnostics — complexity: L — model: opus

### Round 3 (after Rounds 1–2)

- **Agent 3 — Workstream C: Adopt and enforce the contract everywhere** — IMPL-5 — files: all discovered skill docs, documentation, and tests — complexity: XL — model: opus

### Round 4 (sequential) — Integration

- Run the continuation writer against a temporary local vault, doctor validation,
  all contract tests, main-tree reference-symlink check, mypy without a positional
  path, full redirected-cache test suite, then run `./install.sh` only after the
  main-tree symlink test confirms repository-owned links remain correct.

| Round | Agents | Cards | Complexity | Model | Dependencies |
|---|---|---|---|---|---|
| 1 | 1 sequential | IMPL-3, IMPL-4 | L | opus | none |
| 2 | 1 sequential | IMPL-1, IMPL-2 | L | opus | Round 1 |
| 3 | 1 sequential | IMPL-5 | XL | opus | Rounds 1–2 |
| 4 | 1 sequential | integration | L | opus | Round 3 |

## Quality gates

Run all checks from the main checkout with redirected caches. Do not run a
references symlink check inside an agent worktree, and invoke mypy without a
positional path.

```text
PYTHONPYCACHEPREFIX=/private/tmp/claude-skills-terminal-continuation-pycache \
XDG_CACHE_HOME=/private/tmp/claude-skills-terminal-continuation-xdg \
MYPY_CACHE_DIR=/private/tmp/claude-skills-terminal-continuation-mypy \
python3 -m unittest discover -s tests -t . -q

PYTHONPYCACHEPREFIX=/private/tmp/claude-skills-terminal-continuation-pycache \
MYPY_CACHE_DIR=/private/tmp/claude-skills-terminal-continuation-mypy \
mypy

PYTHONPYCACHEPREFIX=/private/tmp/claude-skills-terminal-continuation-pycache \
python3 references/lineage-v4.py lint --root .

./install.sh
```

The test suite must include the main-tree shared-reference/symlink integrity
test. `./install.sh` is a post-test integration operation, not a substitute for
that test and must not replace foreign symlinks.

## NEXT STEP

Start a **new session** with the exact registered guide receipt printed after
this guide is finalized. The primary action is:

```text
/start-impl docs/impl-guides/terminal-continuation-plan-art_terminal_continuation_plan_20260730.md
```

The new session must read this sealed guide, resolve the exact guide artifact,
case set, graph head, and current code ref before changing files. It must retain
the separation between `AI/Continuations/` and V3 `AI/Sessions/`, write no
continuation while merely planning, never use `latest`, never alter sealed
artifacts, never manually close a case, and run a fresh independent
`/impl-verify` after implementation.

Proactive assurance: after implementation and independent verification, run a
fresh `redo-code-review` if a comparable review baseline and code movement make
it meaningful; otherwise run the scoped review indicated by the terminal router.
