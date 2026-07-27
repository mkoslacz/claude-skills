---
name: impl-guide
description: >
  Transforms a report (code review, product review, conversation findings) into
  an actionable implementation guide for Claude Code with parallel agent
  workstreams. Invoke when the user says: "impl guide", "implementation guide",
  "create implementation plan", "turn report into tasks", "prepare guide",
  "plan the implementation", "break this into agents".
  Argument: path to the report file OR "conversation" if findings are in the chat.
  Optional second argument: minimum severity filter — "critical", "medium", or "low" (default).
  Only findings at or above this severity become cards (e.g., "/impl-guide docs/audits/code-review-report-v3.md critical").
  Add the flag "--goal" to also emit a handoff package for Claude Code's /goal command
  so the implement → verify → re-plan loop runs autonomously until a verifiable end state
  (e.g., "/impl-guide --goal", "/impl-guide conversation --goal", "goal mode", "run in a loop", "pętla goal").
  Saves to docs/impl-guides/.
---

# Implementation Guide Generator

**Version display:** Read `version.txt` from this skill's repo root (resolve via this file's real path → parent dir → `version.txt`). Include `**Toolkit version:** {version}` in the guide metadata header. That `version.txt` is the toolkit's own file — never a signal about the target project, its maturity, or its graph. If the resolution fails, say so once and continue.

Take the source report and transform EVERY finding/proposal into an unambiguous implementation card for Claude Code, grouped into workstreams for parallel execution.

## GOVERNING PRINCIPLE

**Give direction, not code.** The executing agent is a competent mid-level developer. Tell them WHAT to do, WHERE to look, and WHAT PATTERNS to follow. Do NOT write the implementation for them — they'll read the code and figure out the details.

Good: "Add input validation to /users endpoint using the zod schema pattern from src/schemas/"
Bad: writing out the full 30-line schema in the card

## INPUT

Accepts an argument — the path to the source report:
- `docs/audits/code-review-report-v3.md`
- `docs/audits/product-review-report-v1.md`
- Or the word `conversation` — collect findings from the current chat

Optional second argument — minimum severity filter:
- `critical` — only ❌ critical findings become cards
- `medium` — ❌ critical + ⚠️ medium findings become cards
- `low` (default) — all findings become cards (existing behavior)

Optional flag — `--goal` (anywhere in the arguments):
- In addition to the normal guide, emit a **goal handoff package** for Claude Code's built-in `/goal` command — so the implement → verify → re-plan loop runs autonomously until a verifiable end state.
- Works with any source: a report path, `conversation`, or just a loose description in the chat.
- Triggers **Step 7** below. Follow `references/goal-loop.md` (relative to this skill) for the full procedure, templates, and guardrail rationale — it is the single source of truth.

For a **new, graphless root plan** only, a directory listing may show candidate
reports to the operator. It is discovery, never lineage authority. A continued
flow must provide one exact source artifact plus its immutable digest and the
lineage graph references below. A `merged_review` additionally requires its
complete raw source receipt set; do not select a report because it is newest,
has the highest version, or was returned by semantic search. If candidates
cannot be distinguished by exact provenance, return `ambiguous` and stop rather
than guessing.

## Lineage preflight — mandatory for every continued flow

Read `references/lineage-v4.md` (relative to this skill) before planning a
continuation. It defines the shared resolver, linter, graph schema, IDs, and
state boundaries.

Run its **routing preflight** (`## Routing preflight`) first: on a missing base
the default is to bootstrap from here, out of what this invocation already has.
When the report you were given is finalized and not yet in the graph, **that
report is the base** — snapshot and ingest it (`### Partial start from what the
invocation has`), then plan on the cases it opens. Commission a new review only
when no report exists, and scope it to what the request touches.

Everything below governs a **continuation**: a plan that claims an existing
source artifact and cases. A graphless root plan is a different mode, not a
failed continuation (`## Routing preflight`, *Graphless mode*): entered only
after the operator declines the route, it binds no case, appends no event, and
any `/start-impl` on it is a graphless root run too.

1. Locate the target repository's `.review-lineage/v4/events/`. A graphless
   report/guide is discovery or bootstrap material only: it is not authority
   for this continuation and this skill must not initialize a ledger or invent
   events from it. A new root is always a finalized, snapshot-verified artifact
   admitted through `ingest-review`: a root review, or one of the narrower
   sources under `### Partial-bootstrap ingress` in `references/lineage-v4.md`,
   which fixes each type's producer scheme and marks the root so every later
   invocation carries the warning. Import a historical root only as
   `history_incomplete: true`; do not mass-migrate reports.
   A ledger left in the incompatible pre-hardening V4 event-format version is
   not this historical-case bridge: preserve it unchanged and use only the
   read-only `legacy-bootstrap-preflight` plus explicit archive → fresh-root
   cutover in `references/lineage-v4.md`. Never turn its old guide, attempt,
   integration, or cases into a planning source or a bulk `history_incomplete`
   import.
   The sole post-cutover exception is `impl-verify`'s explicit detached,
   report-only historical assessment; its Markdown output is never an
   `impl-guide` source or graph authority.
2. For a continuation, prepare a resolver request with `flow: impl-guide`,
   `project_id`, `project_key`, `expected_graph_heads`, `source_artifact_id`,
   `source_artifact_digest`, `source_run_id`, `source_ref_set`, and explicit
   active `case_ids`. When the source type is `merged_review`, also supply
   `merge_source_artifacts`: every raw source artifact ID/digest/run/ref set.
   The resolver returns the full `source_artifact_ids` set; use that exact set
   in the planning run, guide `based_on`, and guide `source_artifact_ids`.
3. Run the shared launcher: `python3 references/lineage-v4.py resolve --root . --request preflight.json`, then `... lint --root .`.
   Continue only when both return `complete`. `ambiguous`, `stale`,
   `unavailable`, or `invalid` is a BLOCKED result with its exact reason — never
   a prompt to use a newer report.
   One stale result has a route instead of a stop: `STALE_CODE_HEAD` on a
   ref-set field, with exactly one graph head, means the code moved outside the
   pipeline. Record it via `## Out-of-pipeline code movement` in
   `references/lineage-v4.md`, then re-run this preflight on the new frontier.
   Every other stale stays BLOCKED.
   If the resolver or linter returns `ROOT_BOOTSTRAPPED_FROM_PARTIAL_SOURCE`,
   surface it in one line with its source kind and recommend a full review: the
   root was admitted from material narrower than a review of the code, so debt
   nobody wrote into a findings table has no case on this graph.
4. Resolve duplicate / merged / split cases explicitly before planning. A case
   that is already `verified_resolved`, `accepted-risk`, or `deferred` is not a
   new card merely because a report describes a similar symptom.

## PROCEDURE

### Step 1: Parse the source report

1. Read the entire report.
2. List ALL findings/proposals with ID, severity/priority, area, description.
3. Discard purely informational findings (OK / no action needed).
4. If a severity filter was provided — discard findings below the threshold. Note the filter in the guide header (e.g., "Severity filter: medium — 💡 low findings excluded").
5. Map every actionable finding to one explicit `case_id`. A merged-report
   row with several canonical IDs expands to every listed case (possibly in a
   shared workstream); never collapse it into a synthetic case. Reuse the case
   only when its stable fingerprint and prior observations support it; otherwise
   open a new case or record `split`, `merged_into`, or `duplicate_of`. Do not
   infer identity from wording similarity alone.
6. **Open the missing cases through the source artifact, never from your own
   cards.** Where the source report's findings table names findings the graph
   holds no case for, admit them with `ingest-findings` — one atomic
   `findings_observed` event against that already-registered artifact, using
   the producer scheme its type owns in `### Partial-bootstrap ingress`. Run it
   **before** the planning preflight, so the plan names cases that exist rather
   than cases it is about to invent. It is idempotent: a report already admitted
   returns `FINDINGS_ALREADY_ADMITTED` and appends nothing. A `guide` is refused
   as a source by name — a card states intent nobody observed against code, and
   minting a case from one would reconstruct lineage from a plan.

### Step 2: Understand the project context

1. Read README, CLAUDE.md, directory structure.
2. Understand patterns and conventions — new changes must respect them.
3. Identify existing tests, CI/CD, linting — new code must pass through them.
4. Read memory context — follow "How to Read Memory" in `references/memory-schema.md` (relative to this skill). Focus on `feedback` memories (implementation preferences, scoping style, testing expectations) that should influence how cards are written and grouped.

### Step 3: Generate implementation cards

For each finding, create a card (format below). Proportionality matters:
- **Small fix** = 3-5 lines of description. Context + what to do + DoD.
- **Large feature** = more context, scope breakdown, architecture notes. But still direction, not dictation.

### Step 4: Group into workstreams

A workstream = cards that touch the same files/modules OR depend on each other.
Cards in DIFFERENT workstreams must be fully independent — parallel execution without merge conflicts.

### Step 5: Identify new patterns this guide will introduce

Scan all cards for changes creating NEW shared mechanisms, patterns, or architectural precedents:
- Cards creating new files in shared locations (middleware, utils, schemas)
- Cards establishing a convention multiple others will follow
- Cards changing the module template or architecture layers

Summarize these in the output (format below) so implementing agents know what architecture changes to expect and can implement foundations first.

### Step 6: Save and display

1. Create `docs/impl-guides/` if needed.
2. Create a **new immutable guide artifact** on every run, named
   `{report-name-without-extension}-impl-guide-{artifact_id}.md`. Never overwrite
   a prior guide, including a rerun with the same source report.
3. Include `**Toolkit version:** {version}` in the guide's metadata header (alongside Source, Generated, Severity filter).
4. Put a compact `## Semantic retrieval` block immediately below the header. It must name the system and intended change, why it is planned, the source report/provenance, 3–8 discriminating retrieval terms, and the explicit delivery state `planned`. A guide is never evidence that implementation, verification, merge, or deployment happened.
5. Follow `### Artifact finalization order` in `references/lineage-v4.md`
   (relative to this skill), which is:

   preflight complete → finalize the bytes → record the run → register those exact bytes on the frontier the run left → append the events that resolve the artifact → lint → postflight resolve

   Here the run is a `run_recorded` planning event and the artifact is the
   guide, registered from its finalized file so its raw bytes are bound. Both
   carry the exact full source artifact set, ref set, digests, and graph
   frontier. For a merged source that set is the merged artifact
   **and every raw review artifact**, not only the merged Markdown.
   This skill creates a plan only: no attempt, integration, case closure, or
   release event belongs here.
6. Save and display only after the linter and postflight resolver at the end of
   that sequence both return `complete`.

### Step 7: Goal handoff package (only with `--goal`)

Skip this step entirely unless `--goal` was passed. When it was, **follow `references/goal-loop.md` (relative to this skill)** — it is the single source of truth for the procedure, templates, and guardrail rationale. In short:

1. **Confirm a verifiable end state.** Loose work descriptions are fine, but the success criterion must be concrete and checkable from a transcript. If it isn't derivable from the input, ask the user 1–2 questions to pin down acceptance criteria before generating anything.
2. **Extract goal-level business acceptance criteria** (BC-1…) — the emergent outcome, NOT per-card DoD (impl-verify already covers per-card DoD).
3. **Write a new immutable goal-doc revision**
   `docs/impl-guides/{name}-goal-{artifact_id}.md` (BC + loop playbook +
   guardrails) using the template in the reference. `goal_id` is stable, but a
   changed document is a new artifact with a supersession edge; never append a
   mutable iteration ledger to an older goal-doc.
4. **Emit the paste-ready `/goal` condition string** in a fenced block for the user to copy. It encodes the directive, the transcript-surfaced check, the guardrails, and the iteration bound — with success and every stop branch all framed as "condition met" so `/goal` terminates instead of looping forever.

Inside the loop, impl-guide runs in **normal mode** (no flag) on verify-reports — never re-extract BC; they live immutably in the goal-doc.
Its continuation input is the exact verify artifact/run/case references emitted
by the preceding turn, never an inferred report.

---

## IMPLEMENTATION CARD FORMAT

```markdown
### IMPL-{NR}: {Title}

**Source:** {report}#{finding number}
**Case ID:** {case_id}
**Hypothesis ID:** {hypothesis_id} — {immutable hypothesis / RCA digest}
**Source artifact:** {artifact_id} at {immutable ref}
**Severity/Priority:** {from report}
**Workstream:** {letter} — {workstream name}
**Model:** {opus OR sonnet}

#### Context
Why we're doing this. What exists now and why it's insufficient. Point to specific code.

#### What to do
Direction, not a diff:
1. [What to change/add/remove and in which module]
2. [...]
Follow the pattern in: [existing code that does something similar, if any]

#### Scope
- Files: `src/middleware/`, `src/api/`
- New files: [if needed — names only]
- Dependencies: [new packages if needed]

#### Definition of Done
- [ ] [Specific, verifiable criterion]
- [ ] Existing tests pass
- [ ] New tests cover the change
- [ ] Linting / CI passes

#### Edge cases
- [What happens when...]

#### Test scenarios
- **Unit:** [inputs, expected outputs]
- **Integration:** [module interactions to verify]

#### Dependencies
- Blocked by: [IMPL-X] OR none
- Blocks: [IMPL-Y] OR nothing
```

---

## GUIDE RETRIEVAL HEADER

Every generated guide starts with this compact, source-level retrieval contract.
It is deliberately in the artifact itself so a semantic index can find the
plan without requiring a duplicated session note.

```markdown
# Implementation Guide — {name}

- **Source:** `{source report path}`
- **Generated:** YYYY-MM-DD
- **Severity filter:** {critical | medium | low}
- **Toolkit version:** {version}

## Lineage
- **Project:** `{project_id}` / `{project_key}`; initiative `{initiative_id or N/A}`
- **Planning run / guide artifact:** `{run_id}` / `{artifact_id}`; content `{sha256}`
- **Based on:** source artifacts `{source_artifact_ids}` at exact `{ref_set}`; graph frontier `{event_id}`. For a merged review, include the merged artifact and every raw source receipt.
- **Cases:** `{case_id}` ... — each card below has one explicit case and hypothesis ID.
- **Authority:** this immutable plan is not an attempt, integration, verification, merge, deployment, or live proof.

## Semantic retrieval
- **Semantic summary:** {one dense sentence: system, intended change, why, strongest source evidence, and planning boundary}
- **Delivery state:** planned — this guide is not implementation, verification, merge, or deployment evidence.
- **Source provenance:** `{source report path}` at `{commit/ref if known; otherwise explicitly state worktree/uncommitted}`
- **Retrieval terms:** {3–8 meaningful phrases: system, component/card, intended outcome, decision/boundary, evidence term; never filenames or generic tags}
```

Keep this block factual. Do not invent a commit, a test result, or a live state
that has not happened yet.

---

## New Patterns This Guide Introduces

| Pattern | Created by | Location | Used by |
|---------|-----------|----------|---------|
| {e.g., Shared validation middleware} | IMPL-3 | src/middleware/validate.ts | IMPL-3, IMPL-7 |

**Note:** Cards that CREATE patterns must be implemented BEFORE cards that USE them. The execution plan below reflects this.

[Omit this section if no new patterns are introduced.]

---

## EXECUTION PLAN (at the end of the guide)

```markdown
## Execution plan

### Round 1 (parallel)
- **Agent 1 — Workstream A: {name}** — IMPL-1, IMPL-4, IMPL-7 — files: `src/auth/*` — complexity: M — model: opus
- **Agent 2 — Workstream B: {name}** — IMPL-2, IMPL-5 — files: `src/api/*` — complexity: S — model: sonnet

### Round 2 (after Round 1)
- **Agent 3 — Workstream C: {name}** — IMPL-3, IMPL-6 — requires: Workstream A — complexity: S — model: sonnet

### Round 3 (sequential) — Integration
- Verify all changes together, integration + e2e tests, resolve conflicts

| Round | Agents | Cards | Complexity | Model | Dependencies |
|-------|--------|-------|------------|-------|--------------|
| 1     | 2 parallel | 5 | M | opus, sonnet | none |
| 2     | 1 | 2 | S | sonnet | Round 1 |
| 3     | 1 sequential | integration | S | opus | Round 2 |
```

---

## MODEL ASSIGNMENT

Each card gets a `Model` field — `opus` or `sonnet`. This controls which model the executing agent uses in start-impl. The orchestrator always runs on the session model (typically opus).

**Assign `sonnet` when ALL of these are true:**
- Card touches ≤3 files
- Complexity is S or M
- The change follows an existing pattern (add endpoint like existing ones, add field, rename, move)
- No cross-module reasoning needed — the card is self-contained

**Assign `opus` when ANY of these is true:**
- Card touches >3 files or multiple modules
- Complexity is L or XL
- Refactoring, architectural change, or new shared mechanism
- Card creates a pattern others depend on (listed in "New Patterns This Guide Introduces")
- Cross-cutting concern (auth, error handling, middleware) affecting multiple layers

**Default: `opus`** — when uncertain, prefer the stronger model. The cost difference is worth it for correctness.

## GUIDELINES

- **Direction > code.** The agent is competent. Point to directories, modules, patterns. Don't write the code for them.
- **Small fix = short card.** Don't turn a one-liner into an epic.
- **Workstreams must be TRULY independent.** Same file = same workstream. Merge conflicts between agents are a disaster.
- **Estimate complexity, not time.** S/M/L/XL.
- **DoD must be verifiable.** "Code is cleaner" is not a DoD. "All endpoints return consistent error format" is.
- **No `latest` authority.** A listing or semantic retrieval may help locate a
  candidate only for a new root; every continuation names an immutable graph
  artifact and exact ref set.

## NEXT STEP

**Normal mode:** Suggest `/start-impl` in a **new session** with this exact guide
artifact ID, its content digest, selected case IDs, and the resolver's expected
graph/code heads. Fresh context = agent reads the code without assumptions from
the planning phase. The user should review the guide and execution plan first —
remove or reprioritize cards only through a new immutable guide revision.

**Goal mode (`--goal`):** Tell the user to review the goal-doc and acceptance criteria, then **paste the emitted condition string after `/goal`** to start the autonomous loop. `/goal` becomes the orchestrator — it re-runs start-impl → impl-verify → business-verify → impl-guide each turn until the condition (success or a guardrail stop) is met. No `/start-impl` step needed first; the loop's iteration 1 runs it.
