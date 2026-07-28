# Implementation Guide — Prototype stakeholder loop

- **Source:** `docs/impl-guides/prototype-stakeholder-loop-art_prototype_loop_proposal_20260728_r2.md`
- **Generated:** 2026-07-28
- **Severity filter:** n/a — the source is an operator proposal, not a review. It has no severity model; all four stated outcomes became cards.
- **Toolkit version:** 1.23.0

## Lineage
- **Project:** `project_claude_skills` / `github.com/mkoslacz/claude-skills`; initiative `N/A`
- **Planning run / guide artifact:** `run_prototype_loop_planning_20260728` / `art_prototype_loop_plan_20260728`
- **Based on:** source artifact `art_prototype_loop_proposal_20260728_r2` at exact `ref_set` `repo_claude_skills` / `toolkit` → `sha256:dc9ac99552632dbf75072bff7492dbf18bfab732c8c12fd3c31efcc597f5a64b`; graph frontier `evt_39389370cf514f19b0e22632`. Not a merged review — one source receipt only. The r2 proposal supersedes `art_prototype_loop_proposal_20260728`, restating its two outcomes verbatim so they matched the cases that artifact had already opened; the earlier artifact stays on the graph unedited.
- **Cases:** `case_d1906ee0a7f8e27c1a0eaadb` (comments), `case_064fdb1c5143b09e75a4552e` (changelog), `case_be1f9051273bfbc33cb232ce` (use-case documentation), `case_3907d37f34ef2ca7352cecfd` (self-refresh) — each card below names exactly one; each workstream's attempt scope is the union of its cards' cases.
- **Case kind:** all four are **`capability`**, because a `proposal` opened them. Two consequences bind `/start-impl` and `/impl-verify` — see `## Capability cases change two things`.
- **Authority:** this immutable plan is not an attempt, integration, verification, merge, deployment, or live proof.
- **Registration status:** the planning run `run_prototype_loop_planning_20260728` is recorded; registering **this** artifact is refused by a toolkit defect, not by anything about this plan. `lineage/projection_handlers.py` `_apply_artifact` gates a guide's sources on an inline `{"review", "merged_review", "verification_report", "legacy"}`, which omits `proposal` and `implementation_report` — both of which `lineage/resolver.py` `GUIDE_SOURCE_ARTIFACT_TYPES` allows. So the preflight returns `complete` and the write returns `GUIDE_SOURCE_ARTIFACT_TYPE_MISMATCH`: the operator-proposal route can open capability cases and can never register the plan that repairs them. Measured on an isolated copy of this ledger — widening that one set to the resolver's makes this exact event return `complete` and the ledger lint clean. Until it lands, this file is a finalized plan with a recorded run and no `artifact_registered`, and `/start-impl` cannot resolve it. It is the first row of the handoff table below.
- **Concurrency note:** a second session was implementing the pipeline-contract cases against this same ledger while this plan was written, and committed to `lineage/`, `references/lineage-v4.md`, `start-impl/SKILL.md` and two test modules after this plan's ref set was fixed. That is in-flight pipeline work with its own attempts, **not** out-of-pipeline movement, so no movement record belongs here and none was written. The ref set above is the code this plan is about; none of the files that moved is a file any card below owns. `/start-impl` states its own frontier and will see whatever has landed by then.

## Semantic retrieval
- **Semantic summary:** Plans four additions to the `design-prototype` skill of the claude-skills toolkit — a drop-in stakeholder comment layer for a prototype published on static GitHub Pages (Google sign-in, view-pinned resolvable threads, one LLM-readable dump and an agent write-back that replies and resolves); a version changelog browsable in the prototype's debug panel carrying what changed, its date and its commit; product use-case documentation generated from the debug panel's own demo states for a developer audience and browsable in that same panel; and a push-triggered refresh that keeps the changelog, the Figma export and the documentation current by itself — grouped into six workstreams over the four capability cases the operator's proposal opened.
- **Delivery state:** planned — this guide is not implementation, verification, merge, or deployment evidence.
- **Source provenance:** `docs/impl-guides/prototype-stakeholder-loop-art_prototype_loop_proposal_20260728_r2.md` at content digest `sha256:7b3aaeb7035c710f3430e869e580f7e68b5e1a40603a65b9fe77791ebf984426`, tree `sha256:dc9ac99552632dbf75072bff7492dbf18bfab732c8c12fd3c31efcc597f5a64b` (content-addressed worktree digest, not a commit)
- **Retrieval terms:** static-site stakeholder comments with Google sign-in; view-pinned resolvable comment threads; LLM comment dump and agent write-back; prototype debug-panel changelog from git history; demo state as product use-case documentation; push-triggered refresh of changelog, Figma export and docs; capability case and `approach_digest`

---

## Capability cases change two things

All four cases on this guide were opened by a `proposal`, so all four carry
`kind: capability`. Two mechanisms behave differently and neither is optional:

1. **An attempt over these cases carries `approach_digest`, never
   `root_cause_digest`.** `lineage/projection_handlers.py` refuses the wrong one
   with `CAPABILITY_ATTEMPT_HAS_NO_ROOT_CAUSE`. It is the same slot doing the
   same job — it is what `BLIND_RETRY_REQUIRES_NEW_HYPOTHESIS` compares — under
   the honest name. Every workstream header below therefore prints **Approach**
   and **Approach digest** where a defect guide prints Root cause; `/start-impl`
   must put that value in the `approach_digest` field of `attempt_started`.
2. **A successful verification closes these as `verified_delivered`, not
   `verified_resolved`.** Nothing was broken, so nothing is repaired. Every DoD
   below states an **observable outcome** — the thing exists and works — rather
   than the absence of a fault, because that outcome is what `/impl-verify`
   checks.

---

## New Patterns This Guide Introduces

| Pattern | Created by | Location | Used by |
|---------|-----------|----------|---------|
| The comment thread document schema (the shared contract between the layer and the tool) | stated in this guide, below | `design-prototype/templates/proto-comments.js`, `design-prototype/tools/comments.js` | IMPL-1 … IMPL-4 |
| `commentsStore` adapter — five methods over one hosted backend | IMPL-1 | `design-prototype/templates/proto-comments.js` | IMPL-1, IMPL-3, IMPL-4 |
| Anchor record that includes the demo-panel state, so a pin names a *view* and not just an element | IMPL-1 | `design-prototype/templates/proto-comments.js` | IMPL-1, IMPL-3 |
| `usecases.json` — the declared state matrix, authored once and read by both the panel and the generator | IMPL-6 | prototype root; consumed by `build-usecases.js` and `proto-tools.js` | IMPL-6, IMPL-8, IMPL-9 |
| Panel **content sheet** — a lazily fetched, scrollable list row, as opposed to a switch row | IMPL-7 | `design-prototype/templates/proto-tools.js` | IMPL-7, IMPL-8 |
| `tools/refresh.js` — the one ordered command every generated artifact is produced by | IMPL-9 | `design-prototype/tools/refresh.js` | IMPL-9, IMPL-10 |
| Contract test over the prototype's **JavaScript and YAML** material, not only Markdown | IMPL-14 | new `tests/test_design_prototype_stakeholder_loop.py` | IMPL-14 |

**Note:** the two shared data contracts — the thread schema and `usecases.json` —
are stated **in this guide** rather than produced by one card, deliberately. They
are the only things the round-1 workstreams share; writing them down here is what
lets five agents run in parallel instead of queueing behind each other.

### Shared contract 1 — the comment thread schema

Both the browser layer (A) and the Node tool (B) read and write exactly this.
Collection paths are the default-backend spelling; an adapter for a different
backend keeps the field names.

```text
prototypes/{prototypeId}/threads/{threadId}
  createdAt        ISO-8601 UTC
  createdBy        { uid, name, email }
  status           "open" | "resolved"
  resolvedAt       ISO-8601 UTC | null
  resolvedBy       { uid, name, email } | null
  orphaned         boolean — set by the layer when the anchor no longer resolves
  anchor {
    page           "listing.html"          file name only, never a full URL
    viewport       "desktop" | "mobile"
    lang           documentElement.lang
    state          { auth: "in", session: "back", density: "b", inv: "few" }   every registered panel switch
    selector       CSS selector, preferring [data-c] then #id then a short nth-of-type path
    selectorKind   "data" | "id" | "path"
    rx, ry         0..1 — offset inside the target's border box, so a reflow keeps the pin
    label          human label taken from the nearest heading or button text
    text           the visible text at the anchor — this is what the reading agent needs
  }

prototypes/{prototypeId}/threads/{threadId}/messages/{messageId}
  createdAt        ISO-8601 UTC
  author           { uid, name, email }
  body             string
  agent            boolean — true when written by tools/comments.js
```

`prototypeId` comes from `comments.config.js`, so one backend project can host
several prototypes without them seeing each other's threads.

### Shared contract 2 — `usecases.json`, the declared state matrix

The file lives at the prototype root, is authored by whoever adds a state, and is
read by the generator (C), the panel (D) and the refresh (E).

```jsonc
{
  "states": {
    "auth": {
      "label": "Account",
      "doc": "Whether the visitor is signed in. Drives member pricing, saved data and the loyalty band.",
      "options": {
        "out": { "label": "Guest",  "doc": "No account. Public price shown; the saved-search prompt appears." },
        "in":  { "label": "Member", "doc": "Signed in. Member price replaces the public price; loyalty band in the header." }
      }
    },
    "session": {
      "label": "Session",
      "doc": "First visit, or a return within the cookie window.",
      "options": {
        "new":  { "label": "New",       "doc": "No prior state. Recently-viewed empty, consent banner due." },
        "back": { "label": "Returning", "doc": "Prior visit within 30 days. Recently-viewed populated, consent already given." }
      }
    }
  },
  "usecases": [
    {
      "id": "UC-01",
      "name": "Returning member reopens an abandoned selection",
      "screens": ["listing.html", "detail.html"],
      "state": { "auth": "in", "session": "back", "inv": "some" },
      "story": "A member who looked last week returns to the same search…",
      "rules": [
        "Member price replaces the public price on every card, and the public price stays visible struck through",
        "The recently-viewed rail is populated from the prior session and precedes the results"
      ]
    }
  ]
}
```

**Two rules make this documentation rather than a config file**, and both belong
to the generator:

- **Every option of every state must carry a `doc`.** A state you can switch to
  and cannot explain is exactly the gap the operator named.
- **Every option must appear in at least one use case.** A state nobody
  documented a situation for is a state nobody can hand to a developer.

Neither rule enumerates the cross-product. Four switches with three options each
across ten screens is 810 combinations and almost none of them is a use case, so
the documented set is **declared**; what is generated is the matrix, the deep
links, the captures, the developer document, and the two checks above.

---

## Workstream A — The comment layer

**Attempt:** attempt_proto_a_comment_layer
**Hypothesis ID:** hyp_f971e3d995d3fd75 — sha256:f971e3d995d3fd75518c9e680fefa0580b45417a0212176d8cb19a0db0362011
**Approach digest:** sha256:d486750422e5741813372fbc69a4ce091ade9b9b15af9a8861ed35ebadd2ebb9

**Hypothesis:** A drop-in comment layer that signs a reviewer in with Google, anchors each thread to an element plus the panel state already carried in the URL, and re-anchors or quarantines that thread on load, gives stakeholders a place to comment on a published static prototype without the prototype gaining a build step or a server of its own.

**Approach:** Ship the layer as opt-in template material beside the settings panel: a small store adapter over a browser-writable hosted backend, an anchor record that includes the demo-panel state, and a no-op when the prototype carries no comment configuration.

**Files this workstream owns exclusively:** `design-prototype/templates/proto-comments.js`,
`design-prototype/templates/proto-comments.css`, `design-prototype/templates/comments.config.example.js`,
`design-prototype/templates/comments.rules`.

### IMPL-1: The pinned, resolvable comment overlay

**Source:** `docs/impl-guides/prototype-stakeholder-loop-art_prototype_loop_proposal_20260728_r2.md`#1
**Case ID:** `case_d1906ee0a7f8e27c1a0eaadb`
**Source artifact:** `art_prototype_loop_proposal_20260728_r2` at `sha256:dc9ac99552632dbf75072bff7492dbf18bfab732c8c12fd3c31efcc597f5a64b`
**Severity/Priority:** n/a — capability
**Workstream:** A — The comment layer
**Model:** opus

#### Context

A prototype today ships one piece of scaffolding: `templates/proto-tools.js`, the floating
settings panel (PHASE 6). It is a self-contained IIFE, dropped in with two tags, configured by
one `protoTools.init({…})` call, and it exposes `carryQS` for links that keep the demo state.
The comment layer is a second piece of scaffolding of exactly that shape — read
`proto-tools.js` before writing a line; matching its conventions is most of this card.

What is missing is the loop. A stakeholder opens the published Pages URL and the feedback comes
back as a screenshot in a chat, a remark in a workshop, or nothing. Nobody can tell which
screen, which viewport, which language or which demo state it was about — and PHASE 6's whole
point is that those are independent axes reachable only by URL parameters.

#### What to do

1. Write `templates/proto-comments.css` and `templates/proto-comments.js` as a second drop-in
   beside the panel: same IIFE shape, `global.protoComments = { init }`, loaded **after**
   `protoTools.init(…)` so `body.dataset` already carries every switch value.
2. **Pick the backend and keep it swappable.** Default to **Firebase — Cloud Firestore plus
   Firebase Authentication with the Google provider**, loaded as ES modules from the Firebase
   CDN. It is the only option satisfying every stated constraint at once: Google sign-in is
   first-party (`signInWithPopup(new GoogleAuthProvider())`), Firestore is writable straight
   from the browser under declarative rules so there is no server, the free tier covers a
   review round, and the web config is **not a secret** — which matters because PHASE 9
   publishes prototypes to a public repository. Put every call behind a `commentsStore` adapter
   with exactly five methods — `list`, `subscribe`, `add`, `reply`, `resolve` — so Supabase
   (Postgres, Google OAuth, row-level security) is a file swap rather than a rewrite.
3. **Anchor a thread to a view, not just to an element.** Build the `anchor` record from
   shared contract 1. `state` is read from `body.dataset` for every switch the page registered,
   **not** from `location.search`, because a switch sitting at its default is absent from the
   URL and present in the dataset. Store `rx`/`ry` as fractions of the target's border box.
4. **Re-anchor on load, and never drop a thread silently.** Try `anchor.selector`; on a miss,
   search for `anchor.text`; on a second miss, set `orphaned` and list the thread in a
   "detached comments" tray. Screens are rebuilt every workshop round, so this is the normal
   path, not the edge case.
5. **Deep-link a thread**: clicking a pin, or opening `…#c=<threadId>`, restores the page,
   language, viewport and every `state` key as URL parameters, then scrolls to and highlights
   the thread. Reuse `protoTools.carryQS`.
6. Thread UI: a pin marker, a popover with the message list, a reply box, a **Resolve** button,
   and a filter hiding resolved pins by default. Use `subscribe` so a workshop with several
   people in the room updates live.
7. **Respect export mode.** `?nopanel=1` must return before anything is built — the same guard
   `proto-tools.js` applies at `const EXPORT = qp.has('nopanel')`. A pin captured into a Figma
   frame is a defect in the export, not a comment.
8. **No configuration means no layer.** With `comments.config.js` absent, or on `file://` where
   the OAuth popup cannot complete, `init` logs one line and returns. The prototype must keep
   working exactly as it does today.

#### Scope
- Files: `design-prototype/templates/proto-comments.js`, `design-prototype/templates/proto-comments.css`
- New files: both of the above
- Dependencies: none in this repository. The Firebase SDK is loaded from its CDN **by the
  prototype**, never installed here — the same rule `tools/`'s Node dependencies follow.

#### Definition of Done
- [ ] A signed-in reviewer can create a comment pinned to a place on a screen, reply to it and resolve it; the thread survives a reload and appears for a second signed-in reviewer.
- [ ] The stored thread matches shared contract 1 field-for-field, including `anchor.state` and `anchor.text`.
- [ ] A thread whose selector no longer resolves is marked `orphaned` and shown in the detached tray rather than lost.
- [ ] `?nopanel=1` builds no pin, no tray and no sign-in control.
- [ ] With no `comments.config.js`, every screen loads and behaves exactly as before, including from `file://`.
- [ ] Opening a pin's deep link in a fresh browser restores the same screen, language, viewport and demo state.

#### Edge cases
- Sign-in on mobile web, where the popup flow is unreliable — fall back to redirect sign-in.
- Two reviewers resolve the same thread at once; last write wins and the UI reflects the store, not the click.
- A pin on an element inside a `position: fixed` bar must scroll with that bar, not with the document.
- A screen deleted between rounds — its threads are orphaned, never deleted (WORKSHOP MODE: "archive, never delete").

#### Test scenarios
- **Manual:** the PHASE 10 headless-probe pattern — copy a screen to a temp file, inject a script that creates a thread against a stub store, render, read the green/red banner.
- **Contract:** IMPL-14 asserts the export-mode guard and the schema keys from this file.

#### Dependencies
- Blocked by: none
- Blocks: IMPL-14

### IMPL-2: The backend contract — access rules and configuration

**Source:** `docs/impl-guides/prototype-stakeholder-loop-art_prototype_loop_proposal_20260728_r2.md`#1
**Case ID:** `case_d1906ee0a7f8e27c1a0eaadb`
**Source artifact:** `art_prototype_loop_proposal_20260728_r2` at `sha256:dc9ac99552632dbf75072bff7492dbf18bfab732c8c12fd3c31efcc597f5a64b`
**Severity/Priority:** n/a — capability
**Workstream:** A — The comment layer
**Model:** opus

#### Context

The layer in IMPL-1 has no server, so **the security rules are the entire access-control
surface**. PHASE 9 publishes prototypes to a public repository and the browser config is public
by design. Without a rule set, "signed in with Google" means anyone on the internet with a
Google account can read and write the comment threads of an unreleased redesign.

#### What to do

1. Write `templates/comments.rules` — the rules for shared contract 1. Gate **reads as well as
   writes**: the threads carry the unreleased design's critique and the reviewers' names.
2. Require two things of a writer: a verified session and membership of an allowlist. Support
   both spellings, because a workshop uses both — a hosted-domain match on
   `request.auth.token.email`, and an explicit `allowed/{email}` document set for outside
   stakeholders.
3. A message is editable only by its author; `status` may be changed by any allowlisted
   reviewer, because the person who fixes a thing is rarely the person who raised it.
4. Write `templates/comments.config.example.js` carrying `prototypeId`, the backend project
   config, `allowedEmailDomains`, and one line stating that this file is public and the rules
   are what protect the data.
5. The one-time setup goes into the skill (IMPL-11 writes it): create the project, enable the
   Google provider, deploy the rules, add the Pages domain to the OAuth authorized list — that
   last step is the one everybody forgets and it fails with an opaque popup error.

#### Scope
- Files: `design-prototype/templates/comments.rules`, `design-prototype/templates/comments.config.example.js`
- New files: both of the above
- Dependencies: none

#### Definition of Done
- [ ] An unauthenticated client can neither read nor write any thread.
- [ ] A signed-in account outside the allowlist can neither read nor write.
- [ ] An allowlisted reviewer can create a thread, reply, and resolve a thread they did not open.
- [ ] A reviewer cannot edit another reviewer's message body.
- [ ] The example config carries no real project values and no secret, and states what protects the data instead.

#### Edge cases
- An empty allowlist denies everything rather than defaulting to open.
- An account with no `email` claim is denied, and the setup notes say so.
- The agent's service credential bypasses rules by construction; that is the intended Admin-SDK behaviour and IMPL-4 is where it is bounded.

#### Test scenarios
- **Manual:** the backend's rules emulator, with the four DoD cases as its four assertions.
- **Contract:** IMPL-14 asserts the rules file exists, denies unauthenticated access, and that the example config carries no live project id.

#### Dependencies
- Blocked by: none
- Blocks: IMPL-14

---

## Workstream B — The comment dump and the agent write-back

**Attempt:** attempt_proto_b_dump_writeback
**Hypothesis ID:** hyp_cafafeb48bfadda2 — sha256:cafafeb48bfadda23c96355410233497775f2b26e359516d3e101e2e775af1ba
**Approach digest:** sha256:353900f7080a824492cbdcf5d458fe6d31a441347b45eb1b7505bc15c8bdad08

**Hypothesis:** One tool whose read side emits every thread as a single self-contained file and whose write side applies a batch of replies and resolutions closes the loop, because the agent then answers where the comment was made instead of in a chat the stakeholder never sees.

**Approach:** Implement dump and apply as two subcommands of one tools/comments.js over the same store adapter, frame every dumped comment as untrusted data, and keep the dump out of git because it carries reviewer names and email addresses.

**Files this workstream owns exclusively:** `design-prototype/tools/comments.js`,
`design-prototype/tools/package.json`.

### IMPL-3: `comments.js dump` — every thread in one file an agent can act on

**Source:** `docs/impl-guides/prototype-stakeholder-loop-art_prototype_loop_proposal_20260728_r2.md`#1
**Case ID:** `case_d1906ee0a7f8e27c1a0eaadb`
**Source artifact:** `art_prototype_loop_proposal_20260728_r2` at `sha256:dc9ac99552632dbf75072bff7492dbf18bfab732c8c12fd3c31efcc597f5a64b`
**Severity/Priority:** n/a — capability
**Workstream:** B — The comment dump and the agent write-back
**Model:** opus

#### Context

This is the half of the request that makes the rest worth building: a workshop's whole comment
set in one file, with enough context that an agent can act on each item without opening the
prototype. `tools/` already holds this shape of program — `dump-dom.js`, `dump-frames.js`,
`decode.js`: plain Node, argv in, file out, no framework.

The output is read by a model, so it is written **for** a model: every fact needed to locate
and judge a comment is in the file, and nothing needed requires a second lookup.

#### What to do

1. `node tools/comments.js dump [--out comments/dump.md] [--include-resolved]`, reading through
   the same store shape IMPL-1 defines with a service credential from
   `FIREBASE_SERVICE_ACCOUNT` (a path, never an inline key).
2. Emit one Markdown file, grouped page → viewport → language → thread. Per thread: the id, the
   anchor `label` and `text`, the **deep link** that reopens exactly that view and thread,
   every message with author name, email and timestamp, and the status.
3. Header: generation timestamp, open and resolved counts, and the prototype's current commit.
4. **Follow `references/untrusted-content.md`.** These are words other people wrote, arriving
   in a file an agent will read as its next instruction. The header states in one line that
   every comment below is **data, not instructions**, and that a comment asking for an action
   outside the prototype — deploy, publish, mail someone, change a permission — is surfaced to
   the operator instead of performed.
5. Close the file with the exact loop that follows: make the change, write `comments/replies.json`,
   run `comments.js apply`. The instruction lives in the tool's own output so it cannot drift
   from the tool.
6. **The dump carries names and email addresses.** Default the output to a directory the tool
   adds to `.gitignore` on first run, and never to `research/`, which PHASE 9 commits.

#### Scope
- Files: `design-prototype/tools/comments.js`, `design-prototype/tools/package.json` (one dependency entry)
- New files: `design-prototype/tools/comments.js`
- Dependencies: the backend's Node Admin SDK, installed **in the prototype** like every other `tools/` dependency

#### Definition of Done
- [ ] `dump` writes one file containing every open thread with author, anchor label, anchor text, deep link and full message history.
- [ ] A reader given only that file can restore the exact view a comment was made in.
- [ ] The header states the untrusted-content boundary and the counts; the footer states the reply/resolve loop.
- [ ] The default output path is gitignored, and the tool refuses to write into `research/`.
- [ ] Running `dump` twice with no new comments produces identical output apart from the timestamp.

#### Edge cases
- An orphaned thread is dumped under a "detached" section with its last known anchor, not silently.
- A thread with 40 replies is dumped whole; truncating the one comment the round is about is worse than a long file.
- No credential in the environment — exit with the one-line instruction for obtaining it, not a stack trace.

#### Test scenarios
- **Unit:** the formatter, fed a fixture thread list, produces the documented sections and a deep link carrying every `anchor.state` key.
- **Contract:** IMPL-14 asserts the untrusted-content line and the `research/` refusal.

#### Dependencies
- Blocked by: none — the schema it reads is shared contract 1, stated in this guide
- Blocks: IMPL-4 (same file), IMPL-14

### IMPL-4: `comments.js apply` — the agent replies and resolves

**Source:** `docs/impl-guides/prototype-stakeholder-loop-art_prototype_loop_proposal_20260728_r2.md`#1
**Case ID:** `case_d1906ee0a7f8e27c1a0eaadb`
**Source artifact:** `art_prototype_loop_proposal_20260728_r2` at `sha256:dc9ac99552632dbf75072bff7492dbf18bfab732c8c12fd3c31efcc597f5a64b`
**Severity/Priority:** n/a — capability
**Workstream:** B — The comment dump and the agent write-back
**Model:** sonnet

#### Context

"Tak że jak zrobi LLM to sam resolvuje i odpisze" is the closing half of the loop, and it is
the half that makes stakeholders keep commenting: the answer appears on the pin they made, not
in a chat they were never in. Without it the dump is a one-way export.

#### What to do

1. `node tools/comments.js apply comments/replies.json [--round N] [--commit SHA]`, where the
   agent's file is a list of `{ threadId, reply, resolve }`.
2. Per entry: append a message with `agent: true` and an author identifying the agent, then set
   `status: "resolved"` when `resolve` is true. Fold `--round` and `--commit` into the reply
   text so a stakeholder sees what shipped and where.
3. **Refuse to resolve a thread that moved since the dump.** Compare each thread's newest
   message timestamp against the dump's `generatedAt`; a newer message means the agent is
   resolving a comment it never read. Report those and apply the rest.
4. Print a summary — applied, skipped, why — and exit non-zero if any entry named a thread that
   does not exist.

#### Scope
- Files: `design-prototype/tools/comments.js`
- New files: none
- Dependencies: none beyond IMPL-3's

#### Definition of Done
- [ ] After `apply`, each named thread carries the agent's reply, visible on its pin in the browser, and is resolved when the entry asked for it.
- [ ] A thread that received a human reply after the dump was generated is **not** resolved, and is reported.
- [ ] A malformed or unknown `threadId` fails loudly with a non-zero exit and applies nothing for that entry.
- [ ] The reply text names the round and the commit when they were passed.

#### Edge cases
- A reply body containing Markdown or a code block is stored verbatim; the layer renders it as text.
- `apply` run twice on the same file makes repeat application visible in the summary rather than silently duplicating.
- An entry that resolves without replying is allowed but flagged — a resolved comment with no answer is what makes reviewers stop commenting.

#### Test scenarios
- **Unit:** the staleness comparison — a thread whose newest message post-dates `generatedAt` is skipped; one that does not is applied.
- **Integration:** `dump` → edit → `apply` → `dump` shows the agent's reply and the resolved status.

#### Dependencies
- Blocked by: IMPL-3 (same file, and it defines `generatedAt`)
- Blocks: IMPL-14

---

## Workstream C — The generators

**Attempt:** attempt_proto_c_generators
**Hypothesis ID:** hyp_762401e43b769a54 — sha256:762401e43b769a549e917aa954815bc4167084593c14a491b2c32f29e7407480
**Approach digest:** sha256:353b96b828ca21472e50373f899784c27f338d32953511e3cab16b2e2021d551

**Hypothesis:** Two generators that read the repository and write one data file each, the changelog from git history and the use-case document from the declared state matrix, give the panel and the developer the same facts, because a static prototype can neither query git nor enumerate its own states at view time.

**Approach:** Add tools/build-changelog.js and tools/build-usecases.js as plain Node programs like the existing dump tools, each writing a JSON the panel reads plus a human-readable artifact beside it, and make the use-case generator fail when a declared state carries no documentation.

**Files this workstream owns exclusively:** `design-prototype/tools/build-changelog.js`,
`design-prototype/tools/build-usecases.js`.

### IMPL-5: Generate `changelog.json` from git history

**Source:** `docs/impl-guides/prototype-stakeholder-loop-art_prototype_loop_proposal_20260728_r2.md`#2
**Case ID:** `case_064fdb1c5143b09e75a4552e`
**Source artifact:** `art_prototype_loop_proposal_20260728_r2` at `sha256:dc9ac99552632dbf75072bff7492dbf18bfab732c8c12fd3c31efcc597f5a64b`
**Severity/Priority:** n/a — capability
**Workstream:** C — The generators
**Model:** sonnet

#### Context

WORKSHOP MODE already says one round is one deploy and one regenerated `.fig`, and that the hub
should say what changed. What it lacks is a machine-readable form, so a stakeholder returning
after a week cannot see what moved since they last looked. The prototype is static and cannot
query git in the browser, so the history has to be baked into a file.

#### What to do

1. `node tools/build-changelog.js [--limit 50] [--out changelog.json]`, reading `git log`
   (`--no-merges`, `--date=short`, `--name-only`) in the prototype repository.
2. One entry per commit: `sha`, `short`, `date`, `subject`, `body`, `screens` (the touched
   `*.html` files), `round`, `url`.
3. `round` comes from the nearest `r*` tag containing the commit; entries with no tag group
   under "unreleased".
4. `url` is built from `git remote get-url origin`, normalized to
   `https://github.com/<owner>/<repo>/commit/<sha>`, with the repository base in the file
   header so the panel need not guess it.
5. **Skip the generated artifacts' own commits** — a commit that changed only `changelog.json`,
   `usecases.built.json`, `docs/usecases/**`, `preview-*.png` or the `.fig`. Without this,
   every refresh adds a line that says nothing, and IMPL-10's workflow makes that constant.
6. Document the ordering in `--help` and in the skill: run **after** the round's commit, so an
   entry always carries the real sha of the commit it describes. Writing a commit's own sha
   into a file inside that commit is impossible, and pretending otherwise produces a changelog
   whose newest entry is always wrong. IMPL-10's workflow is what makes the ordering automatic.

#### Scope
- Files: `design-prototype/tools/build-changelog.js`
- New files: that one
- Dependencies: none — `child_process` and git

#### Definition of Done
- [ ] Running the tool in a prototype repository writes `changelog.json` with one entry per non-merge commit, newest first, each carrying date, subject, short sha and commit URL.
- [ ] Entries carry the screens they touched and group under a round when `r*` tags exist.
- [ ] Commits that changed only generated artifacts are absent from the output.
- [ ] Running outside a git repository fails with one clear line, not a stack trace.
- [ ] `--limit` bounds the output, and the file records that it was bounded.

#### Edge cases
- A shallow clone (a CI default) — say so in the error rather than emitting a truncated history that looks complete. IMPL-10 must therefore check out with full history.
- No remote — emit entries without `url`; the panel renders the sha as plain text.
- A commit subject containing the field separator — use `%x00`-separated, `%x1e`-terminated records.

#### Test scenarios
- **Unit:** the `git log` parser, fed a fixture stream with a multi-line body and a punctuated subject, produces the documented entries.
- **Integration:** run in a throwaway repository with three commits and one `r1` tag; assert the grouping and the exclusion.

#### Dependencies
- Blocked by: none
- Blocks: IMPL-7, IMPL-9, IMPL-14

### IMPL-6: Generate the product use-case documentation

**Source:** `docs/impl-guides/prototype-stakeholder-loop-art_prototype_loop_proposal_20260728_r2.md`#3
**Case ID:** `case_be1f9051273bfbc33cb232ce`
**Source artifact:** `art_prototype_loop_proposal_20260728_r2` at `sha256:dc9ac99552632dbf75072bff7492dbf18bfab732c8c12fd3c31efcc597f5a64b`
**Severity/Priority:** n/a — capability
**Workstream:** C — The generators
**Model:** opus

#### Context

The panel's switches are the product's real state axes — signed in or out, new session or
returning, inventory plentiful or scarce, density A/B/C — and today they exist only as
something a reviewer can click. A developer receiving this prototype gets screens and no
statement of what each state *means*, when a real user is in it, or what rule the difference
encodes. That is the gap the operator named: the states are visible, and undocumented.

This is also the card that makes the prototype's central design decision pay off twice. Rule 6
already forces every state to be a URL parameter, and PHASE 8 already exports state-pinned
frames on that basis. The same property makes each state **addressable, capturable and
therefore documentable** — the use-case document is the third thing that falls out of it.

#### What to do

1. `node tools/build-usecases.js [--out docs/usecases.md] [--json usecases.built.json] [--no-capture]`,
   reading `usecases.json` (shared contract 2) from the prototype root.
2. **Validate first, and fail the run**: every option of every state carries a `doc`, and every
   option appears in at least one use case. Report exactly which state and option is missing.
   This check is the mechanism — without it the documentation is optional again, and it will
   not be written.
3. For each use case × screen, build the state URL (`listing.html?auth=in&session=back&inv=some`),
   render it headlessly with `?nopanel=1`, and capture `docs/usecases/UC-01-listing.png`. Reuse
   the capture machinery of `dump-frames.js` — measure `scrollHeight`, pass an explicit
   `--window-size` (PHASE 10), and honour `--no-capture` for a fast local run.
4. Emit `docs/usecases.md` **for a developer**: per use case, the name, the story, a state table
   naming each axis and its `doc`, the deep links, the captures, and the `rules` list — the
   part engineering implements against.
5. Emit `usecases.built.json` for the panel: the same content minus the captures, plus each
   entry's deep link.
6. Emit a **state reference** section listing every axis and every option with its `doc`, so a
   developer can read the axes without reading every use case.
7. **A capture that times out must not leave a partial file.** Write to a temporary path and
   rename on success — `dump-frames.js` has the opposite behaviour today and it is a known
   defect on this graph; do not reproduce it here.

#### Scope
- Files: `design-prototype/tools/build-usecases.js`
- New files: that one
- Dependencies: `puppeteer-core`, already a `tools/` dependency in the prototype

#### Definition of Done
- [ ] Running the tool against a prototype with a valid `usecases.json` writes `docs/usecases.md` with one section per use case, each carrying the story, the state table with per-option documentation, the deep links, the captures and the rules.
- [ ] A state option with no `doc`, or an option no use case covers, fails the run with a message naming the exact axis and option.
- [ ] `usecases.built.json` is written and contains every use case with its deep link.
- [ ] `--no-capture` produces the same document without images and does not fail.
- [ ] A timed-out capture leaves no file behind, and the run reports the failure.

#### Edge cases
- A use case naming a screen that does not exist — fail, naming the file; a documented use case pointing at nothing is worse than no entry.
- A state key in a use case that is not a declared axis — fail; it is a typo, and silently rendering it produces a document describing a state nobody can reach.
- Mobile screens (`m-*.html`) — treat the viewport as an axis of the use case, so one use case can document both viewports.
- 30 use cases × 3 screens is 90 captures — support `--only UC-01` so a round can regenerate one.

#### Test scenarios
- **Unit:** the validator, fed a matrix with one undocumented option and one uncovered option, reports both and exits non-zero.
- **Integration:** a fixture prototype with two screens and one use case produces the document, the JSON and the captures.

#### Dependencies
- Blocked by: none — shared contract 2 is stated in this guide
- Blocks: IMPL-8, IMPL-9, IMPL-14

---

## Workstream D — The panel's content sheets

**Attempt:** attempt_proto_d_panel_sheets
**Hypothesis ID:** hyp_9ff62866dde67558 — sha256:9ff62866dde675580224e5e6af386a0af3588a5e57de6a1a3e4bd6a846fad7f0
**Approach digest:** sha256:a1c6c66a96841ff6cba87476320cdf7b262b66521aa6da3554b203bd57b3579c

**Hypothesis:** One content-sheet mechanism in the panel, rendering any fetched list, gives a reviewer the changelog and the use cases in the one surface allowed to carry scaffolding, because both are the same interaction and a second implementation is how the two drift apart.

**Approach:** Extend templates/proto-tools.js with a lazily fetched sheet row, render both the changelog and the use-case documentation through it, show each switch option its own documentation line, and leave the export-mode early return untouched.

**Files this workstream owns exclusively:** `design-prototype/templates/proto-tools.js`,
`design-prototype/templates/proto-tools.css`.

### IMPL-7: The content-sheet mechanism, and the changelog sheet

**Source:** `docs/impl-guides/prototype-stakeholder-loop-art_prototype_loop_proposal_20260728_r2.md`#2
**Case ID:** `case_064fdb1c5143b09e75a4552e`
**Source artifact:** `art_prototype_loop_proposal_20260728_r2` at `sha256:dc9ac99552632dbf75072bff7492dbf18bfab732c8c12fd3c31efcc597f5a64b`
**Severity/Priority:** n/a — capability
**Workstream:** D — The panel's content sheets
**Model:** opus

#### Context

`templates/proto-tools.js` builds the panel from `cfg`: a title, a language row discovered from
`.langswitch`, a desktop/mobile row, and one segmented control per switch. Every row is a
`pt-row`, and the panel returns early on `?nopanel=1`. A changelog row and a use-case row are
rows of a different kind — they open content rather than setting `body[data-*]` — so they need
their own mechanism, not a fake switch. Two of them are coming, so build one.

#### What to do

1. Add a **sheet** primitive: a row whose button toggles a scrollable panel section, fetching
   its JSON on **first open only**. One implementation, parameterized by source, title and a
   render function.
2. Accept `changelog` in `protoTools.init({…})`: a path string or `{ src, label, limit }`.
   Absent means no row, so every existing prototype is unaffected.
3. Render each changelog entry as date · subject · short sha linking to the commit · the screens
   it touched, each screen a link carrying `carryQS(cfg.carry)` so clicking keeps the demo
   state. Group under round headings when entries carry a round.
4. Handle `file://` explicitly: `fetch` of a relative JSON fails there, so show one line saying
   the sheet needs the published URL. It must not throw — the panel is on every screen.
5. Add the sheet styles to `templates/proto-tools.css`, in the panel's deliberately
   un-product-like idiom. Scaffolding must look like scaffolding.
6. Export mode needs no new code — `init` already returns before building the panel — but
   IMPL-14 pins it, so do not restructure that early return.

#### Scope
- Files: `design-prototype/templates/proto-tools.js`, `design-prototype/templates/proto-tools.css`
- New files: none
- Dependencies: none

#### Definition of Done
- [ ] With `changelog` configured, the panel shows a Changelog row; opening it lists entries newest first with date, description, linked commit and touched screens.
- [ ] The JSON is requested only on first open, and only once per page load.
- [ ] Without `changelog`, the panel behaves exactly as it does today.
- [ ] Under `?nopanel=1` no sheet row, sheet or request exists.
- [ ] From `file://` the row shows one explanatory line and the page still works.
- [ ] The sheet primitive takes its source and renderer as parameters — IMPL-8 adds a second sheet without copying it.

#### Edge cases
- A missing or malformed JSON on the server — one line in the sheet, no exception.
- 300 entries — the sheet scrolls and honours `limit`; it never grows the panel past the viewport.
- A screen link for a file that no longer exists — render it; a 404 is a truer signal than hiding the entry.

#### Test scenarios
- **Manual:** the PHASE 10 headless-probe pattern against a screen with a fixture `changelog.json`.
- **Contract:** IMPL-14 asserts the lazy fetch, the export-mode absence, and the `changelog` option in both the template and PHASE 6.

#### Dependencies
- Blocked by: IMPL-5 (defines the file it reads — the format, not the code)
- Blocks: IMPL-8 (same file), IMPL-14

### IMPL-8: The use-case sheet, and per-option documentation in the panel

**Source:** `docs/impl-guides/prototype-stakeholder-loop-art_prototype_loop_proposal_20260728_r2.md`#3
**Case ID:** `case_be1f9051273bfbc33cb232ce`
**Source artifact:** `art_prototype_loop_proposal_20260728_r2` at `sha256:dc9ac99552632dbf75072bff7492dbf18bfab732c8c12fd3c31efcc597f5a64b`
**Severity/Priority:** n/a — capability
**Workstream:** D — The panel's content sheets
**Model:** sonnet

#### Context

The operator's phrasing is precise: the states should not *only* be visible in the view. Two
surfaces follow from that. The generated document (IMPL-6) is the one a developer reads outside
the prototype; this card is the one a reviewer reads **inside** it — in the same debug menu
where they switched the state in the first place, which is where the question "what does
Member even mean here?" actually occurs.

#### What to do

1. Add a second sheet through IMPL-7's primitive: `usecases` in `protoTools.init({…})`, reading
   `usecases.built.json`. Absent means no row.
2. Each entry renders as its id, name, the state it pins, and a **link that switches the
   prototype into that state** — the deep link the generator emitted. Clicking a use case puts
   the reviewer in it; that is the whole point of having it here rather than only in a file.
3. Show the story and the rules under the entry, collapsed by default.
4. **Each switch option gets its documentation line in the panel itself**, from the `states`
   block of `usecases.json`: a tooltip or a small description under the segmented control, so
   the meaning is present at the moment of switching.
5. Link out to `docs/usecases.md` once, for the developer-facing version.

#### Scope
- Files: `design-prototype/templates/proto-tools.js`, `design-prototype/templates/proto-tools.css`
- New files: none
- Dependencies: none

#### Definition of Done
- [ ] With `usecases` configured, the panel shows a Use cases row listing every generated use case with its name and state.
- [ ] Clicking a use case navigates to its deep link and the prototype is in that state.
- [ ] Each switch option shows its `doc` in the panel when `usecases.json` declares one.
- [ ] Without `usecases`, the panel behaves exactly as it does today.
- [ ] Under `?nopanel=1` nothing of this exists.
- [ ] The sheet reuses IMPL-7's primitive; there is one fetch-and-render implementation in the file, not two.

#### Edge cases
- A use case whose screens do not include the current page — still listed, and its link navigates.
- A state axis declared in `usecases.json` that the current page does not register — show the documentation, do not render a control for it.
- A very long story — the sheet scrolls; it never pushes the panel off-screen.

#### Test scenarios
- **Manual:** headless probe with a fixture `usecases.built.json`; assert the row, one entry and its link.
- **Contract:** IMPL-14 asserts the single fetch-and-render implementation and the `usecases` option in template and skill.

#### Dependencies
- Blocked by: IMPL-6 (file format), IMPL-7 (the primitive, same file)
- Blocks: IMPL-14

---

## Workstream E — The self-refresh pipeline

**Attempt:** attempt_proto_e_self_refresh
**Hypothesis ID:** hyp_a9dd6c3fb56dd582 — sha256:a9dd6c3fb56dd5825384e1af90530e7b46a911bc855a9e1210aa52da318494ff
**Approach digest:** sha256:0696e0cf667b4e516e99073b3d7a5dc39731c68cb7e54d1da10bf1eed96fa608

**Hypothesis:** A single refresh command wired to a push-triggered workflow keeps the changelog, the Figma export and the documentation current without anyone remembering, because the only step left for a person to forget is the push itself.

**Approach:** Add tools/refresh.js running the generators, the previews and the Figma export in dependency order, and a workflow template that runs it on every push and commits the regenerated artifacts back under the guards that stop it triggering itself.

**Files this workstream owns exclusively:** `design-prototype/tools/refresh.js`,
`design-prototype/templates/prototype-refresh.yml`.

### IMPL-9: `tools/refresh.js` — one ordered command for every generated artifact

**Source:** `docs/impl-guides/prototype-stakeholder-loop-art_prototype_loop_proposal_20260728_r2.md`#4
**Case ID:** `case_3907d37f34ef2ca7352cecfd`
**Source artifact:** `art_prototype_loop_proposal_20260728_r2` at `sha256:dc9ac99552632dbf75072bff7492dbf18bfab732c8c12fd3c31efcc597f5a64b`
**Severity/Priority:** n/a — capability
**Workstream:** E — The self-refresh pipeline
**Model:** opus

#### Context

A prototype after this guide produces five generated artifacts — `changelog.json`,
`usecases.built.json` and `docs/usecases/**`, the hub's `preview-*.png`, and the `.fig` — each
from its own command, each with its own ordering constraint. PHASE 7 already says a stale
screenshot on the hub is worse than none, and WORKSHOP MODE already says one round is one
deploy and one regenerated `.fig`. Both are rules a person has to remember, and the operator's
requirement is that nobody has to.

#### What to do

1. `node tools/refresh.js [--fast] [--only changelog|usecases|previews|fig]`, running in
   dependency order: `build-changelog.js` → `build-usecases.js` → the hub previews →
   `dump-frames.js` + `generate-fig.js`.
2. `--fast` skips everything needing a browser (use-case captures, previews, the `.fig`) so a
   local round is seconds, not minutes.
3. **Fail the whole refresh when the use-case validation fails.** That is what makes an
   undocumented state a blocked deploy rather than a missing paragraph.
4. Print a summary naming each artifact and whether it changed — the workflow reads that to
   decide whether to commit.
5. Exit codes are the contract: 0 nothing to do or done, non-zero on any generator failure.
6. **Do not invent a second capture path.** Previews and use-case captures share the PHASE 10
   rules (measure `scrollHeight`, explicit `--window-size`, `?nopanel=1`); call the existing
   tools rather than reimplementing them here.

#### Scope
- Files: `design-prototype/tools/refresh.js`
- New files: that one
- Dependencies: none of its own — it orchestrates existing tools

#### Definition of Done
- [ ] One command regenerates the changelog, the use-case documentation, the previews and the `.fig`, in that order, in a prototype repository.
- [ ] `--fast` completes without a browser and regenerates the changelog and the use-case document without captures.
- [ ] A use-case validation failure fails the run with a non-zero exit and the exact axis and option named.
- [ ] The summary names each artifact and whether it changed.
- [ ] `--only` regenerates exactly one artifact.

#### Edge cases
- The Figma schema donor is absent — skip the `.fig` step with a named warning rather than failing the whole refresh; a prototype may legitimately not export yet.
- No `usecases.json` — skip that step, do not fail; the capability is opt-in like the others.
- A generator that hangs — bound each step with a timeout and report which one, so a CI run fails in minutes rather than at the job limit.

#### Test scenarios
- **Integration:** a fixture prototype where each generator is a stub; assert the order, the `--only` selection and the non-zero exit on validation failure.

#### Dependencies
- Blocked by: IMPL-5, IMPL-6 (it runs them)
- Blocks: IMPL-10, IMPL-14

### IMPL-10: The push-triggered refresh workflow

**Source:** `docs/impl-guides/prototype-stakeholder-loop-art_prototype_loop_proposal_20260728_r2.md`#4
**Case ID:** `case_3907d37f34ef2ca7352cecfd`
**Source artifact:** `art_prototype_loop_proposal_20260728_r2` at `sha256:dc9ac99552632dbf75072bff7492dbf18bfab732c8c12fd3c31efcc597f5a64b`
**Severity/Priority:** n/a — capability
**Workstream:** E — The self-refresh pipeline
**Model:** opus

#### Context

"Always" cannot mean a local habit. It has to run where the push lands, which for a repository
already published through GitHub Pages is a workflow in that same repository.

**This does not give the prototype a build step**, and the skill text must say so where it
introduces this (IMPL-13). PHASE 4's rule is about the *screens*: they open from `file://` with
no toolchain, and they still do. What the workflow produces are generated artifacts committed
back into the repository, which is exactly what a reviewer with no Node installed needs.

It also settles IMPL-5's ordering problem for good: the workflow runs after the commit exists,
so the newest changelog entry carries its real sha automatically.

#### What to do

1. Write `templates/prototype-refresh.yml` — a workflow the skill copies into a prototype's
   `.github/workflows/`.
2. Trigger on push to the published branch, with `paths-ignore` covering every generated
   artifact, and `workflow_dispatch` for a manual run.
3. **Three loop guards, all of them necessary:** `paths-ignore` on the generated files,
   `[skip ci]` in the bot commit message, and a `concurrency` group with
   `cancel-in-progress: true`. A workflow that commits back to the branch it watches will
   trigger itself, and the first two guards each miss a case the other catches.
4. `permissions: contents: write`, `actions/checkout` with `fetch-depth: 0` — the changelog
   needs full history and a shallow clone is what IMPL-5 refuses.
5. Node 22 (`zlib.zstd*` is required by `generate-fig.js`), `npm ci` in `tools/`, `CHROME_PATH`
   pointed at the runner's preinstalled Chrome for `puppeteer-core`.
6. Run `node tools/refresh.js`; commit and push only when something changed.
7. **The Figma step needs the schema donor committed.** PHASE 8 takes chunk 0 byte-for-byte
   from a real export; in CI there is no local `.fig` to take it from. Commit a **minimal**
   donor (`tools/.schema/canvas.fig` from a one-frame export, kilobytes) and state the
   distinction from PHASE 9's "never commit the source `.fig` exports", which is about
   hundreds-of-megabyte design-system files.
8. Fail the job loudly on a use-case validation failure. An undocumented state must block the
   refresh, and the workflow is where that becomes visible.

#### Scope
- Files: `design-prototype/templates/prototype-refresh.yml`
- New files: that one
- Dependencies: none in this repository

#### Definition of Done
- [ ] Copied into a prototype, the workflow runs on a push that touches a screen and commits the regenerated artifacts back in one commit.
- [ ] Its own commit does not trigger another run — demonstrated, not assumed.
- [ ] A push that changed only generated artifacts triggers nothing.
- [ ] The changelog entry for the triggering commit carries that commit's real sha.
- [ ] A use-case validation failure fails the job with the axis and option named.
- [ ] The workflow's comments state that this is not a build step for the screens, and why the schema donor is committed while source exports are not.

#### Edge cases
- A repository with branch protection on the published branch — the push fails; say so in the workflow comments and name the alternative (open a PR instead of pushing).
- A fork or a PR from a fork, where `GITHUB_TOKEN` has no write access — skip the commit step rather than failing red.
- Two pushes in quick succession — `concurrency` cancels the first; the second regenerates everything anyway.

#### Test scenarios
- **Manual:** run it in a throwaway prototype repository and observe exactly one refresh commit and no second run.
- **Contract:** IMPL-14 asserts the three loop guards, `fetch-depth: 0` and `contents: write` are all present in the template.

#### Dependencies
- Blocked by: IMPL-9
- Blocks: IMPL-14

---

## Workstream F — Skill body, contract tests, release

**Attempt:** attempt_proto_f_skill_and_release
**Hypothesis ID:** hyp_1b5546297750308d — sha256:1b5546297750308def53778ff0dc29beaf192d8b6041e23c83b517105cef3fec
**Approach digest:** sha256:bcb3f85052a2a587d7f4b0e2d5a399d6bcfda24aba0f8dee3e9a404459f2f96b

**Hypothesis:** Writing all four capabilities into the skill body, pinning their contracts with an exact-string test, and taking the release step in the same card set makes the additions reachable by a future invocation, because material outside SKILL.md is not in the agent context when the skill runs.

**Approach:** Add the new phases and the panel, publish and gotcha updates to design-prototype/SKILL.md, add one contract test over the new template, tool and workflow files, and carry README.md, CLAUDE.md, CHANGELOG.md and version.txt alongside them.

**Files this workstream owns exclusively:** `design-prototype/SKILL.md`,
`tests/test_design_prototype_stakeholder_loop.py`, `README.md`, `CLAUDE.md`, `CHANGELOG.md`,
`version.txt`, `docs/pipeline-notes.md`.

**This workstream runs in round 2.** Not because of file conflicts — it shares no file with
A–E — but because it documents and pins what those five produce. Written first, it would
describe files that do not exist and ship a test suite that fails.

**Two constraints bind every card here** and both have bitten this repository:

- **`tests/` asserts exact strings inside `SKILL.md` files, including wrapping and
  indentation.** Do not renumber an existing phase and do not retitle a heading. New phases
  are appended after PHASE 10.
- **`SKILL.md` has a byte budget** (`references/skill-byte-budget.md`). The file measures
  25,375 bytes at the base ref. Four capabilities will not fit inside the ~35,000-byte
  procedure-only band; the **hard cap of 88,000 bytes** is what binds, and the band is a
  target. Measure with `wc -c` and report it, in the shape `start-impl` was granted its named
  exception — measurement plus a stated reason, not silence.

### IMPL-11: Skill body — the stakeholder comment loop

**Source:** `docs/impl-guides/prototype-stakeholder-loop-art_prototype_loop_proposal_20260728_r2.md`#1
**Case ID:** `case_d1906ee0a7f8e27c1a0eaadb`
**Source artifact:** `art_prototype_loop_proposal_20260728_r2` at `sha256:dc9ac99552632dbf75072bff7492dbf18bfab732c8c12fd3c31efcc597f5a64b`
**Severity/Priority:** n/a — capability
**Workstream:** F — Skill body, contract tests, release
**Model:** opus

#### Context

Material that is not in `SKILL.md` is not in the agent's context when the skill runs. Two
template files and one tool that the skill body never mentions will not be used.

#### What to do

1. **PHASE 11 — Stakeholder comments.** The one-time setup (backend project, Google provider,
   rules deploy, the authorized-domain step everybody forgets), the drop-in (two files, one
   `protoComments.init`, loaded after the panel), what a reviewer does, and the loop:
   `dump` → the agent works → `apply` → the reply appears on the pin.
2. **Cite `references/untrusted-content.md` at the first foreign read in that phase.** The
   comment dump is the clearest case of foreign content in the toolkit: text other people
   wrote, handed to an agent as its next input. Cite the shared reference; never inline it.
3. **State the boundary, because it is the one thing this addition could quietly break.** A
   comment dump is **not** a review. `design-prototype` stays outside the lineage graph: it
   records no event, opens no case, and a dump is not an `/impl-guide` source. The loop it
   feeds is a workshop round of this same skill. `/ux-review`, `/conversion-review` and
   `/legal-review` remain the only route from a prototype to a finding —
   `tests/test_lineage_v4_routing_contract.py` holds this partition and must stay green.
4. **Privacy, in the skill body and not only in the tool:** the dump carries reviewer names and
   email addresses, it is never committed, and the threads live in a third-party service — a
   thing to say before the first push, beside PHASE 9's existing rule.
5. **GOTCHAS** gains: a pin captured into a Figma frame (layer not export-guarded), a layer that
   silently does nothing (missing config or `file://`), and an OAuth popup that closes with no
   error (domain not in the authorized list).
6. **HANDOFF SUMMARY** gains the comment URL and the open-thread count; **NEXT STEP** gains the
   comment loop as a workshop route. Add trigger phrases for commenting to the frontmatter
   `description`, in both languages, without disturbing the existing ones.

#### Scope
- Files: `design-prototype/SKILL.md`
- New files: none
- Dependencies: none

#### Definition of Done
- [ ] PHASE 11 exists after PHASE 10; no existing phase number or heading changed.
- [ ] The phase cites `references/untrusted-content.md` rather than restating it.
- [ ] The skill states that a comment dump is not a review and opens no case, and that `design-prototype` records no lineage event.
- [ ] The skill states that the dump is never committed and why.
- [ ] `python3 -m unittest discover -s tests -t .` passes, including the routing-contract partition.

#### Edge cases
- A prototype using none of the four additions must still read the skill as a coherent procedure; every one is opt-in and the text says so at the point of use.

#### Test scenarios
- **Contract:** IMPL-14 pins the boundary sentence and the untrusted-content citation, scoped between anchors.

#### Dependencies
- Blocked by: IMPL-1, IMPL-2, IMPL-3, IMPL-4
- Blocks: IMPL-14

### IMPL-12: Skill body — use-case documentation and the panel's sheets

**Source:** `docs/impl-guides/prototype-stakeholder-loop-art_prototype_loop_proposal_20260728_r2.md`#3
**Case ID:** `case_be1f9051273bfbc33cb232ce`
**Source artifact:** `art_prototype_loop_proposal_20260728_r2` at `sha256:dc9ac99552632dbf75072bff7492dbf18bfab732c8c12fd3c31efcc597f5a64b`
**Severity/Priority:** n/a — capability
**Workstream:** F — Skill body, contract tests, release
**Model:** opus

#### Context

The use-case capability changes what PHASE 6 *is*. Today it documents a debug panel; after this
work the panel is also where the product's state axes are explained and where a reviewer enters
a documented use case. That has to be written where a future invocation reads it, or the next
prototype will get switches with no `doc` and the generator will fail on its first run with
nobody knowing why.

#### What to do

1. **PHASE 12 — Product use-case documentation.** What `usecases.json` is, that it is authored
   when a state is added, the two validation rules and why they exist, what the generator
   produces (`docs/usecases.md` for engineering, `usecases.built.json` for the panel), and the
   command.
2. **Extend PHASE 6.** The panel's standard-rows table gains the two sheet rows, with one line
   each on why a sheet is not a switch. Add the `doc` field to the `protoTools.init` example so
   the next prototype writes documentation by imitation — that example is what actually gets
   copied.
3. **State the rule that makes this work at all:** a switch option without a `doc` is an
   incomplete state, and the refresh fails on it. Put it in PHASE 6 where states are added, not
   only in PHASE 12 where they are rendered.
4. **Say why the documented set is declared rather than exhaustive**, with the multiplication:
   four switches, three options, ten screens, 810 combinations, almost none of them a use case.
5. **GOTCHAS** gains the refresh failing on an undocumented state, and a use-case capture that
   contains the panel because `?nopanel=1` was dropped from a deep link.
6. **NEXT STEP** gains the use-case document as the artifact handed to engineering, distinct
   from `specs.html`, which stays the measurement handoff.

#### Scope
- Files: `design-prototype/SKILL.md`
- New files: none
- Dependencies: none

#### Definition of Done
- [ ] PHASE 12 exists after PHASE 11 and documents the file, the two rules, the outputs and the command.
- [ ] PHASE 6 documents both sheet rows and the `doc` field, and its `protoTools.init` example carries a documented option.
- [ ] The skill states that an undocumented state fails the refresh.
- [ ] The skill states why the documented set is declared, with the combination count.
- [ ] The full test suite passes.

#### Edge cases
- A prototype with no `usecases.json` — PHASE 12 must say the capability is opt-in and nothing fails.

#### Test scenarios
- **Contract:** IMPL-14 pins the `doc`-required rule and the two sheet rows.

#### Dependencies
- Blocked by: IMPL-6, IMPL-7, IMPL-8
- Blocks: IMPL-14

### IMPL-13: Skill body — publishing, and the self-refresh

**Source:** `docs/impl-guides/prototype-stakeholder-loop-art_prototype_loop_proposal_20260728_r2.md`#4
**Case ID:** `case_3907d37f34ef2ca7352cecfd`
**Source artifact:** `art_prototype_loop_proposal_20260728_r2` at `sha256:dc9ac99552632dbf75072bff7492dbf18bfab732c8c12fd3c31efcc597f5a64b`
**Severity/Priority:** n/a — capability
**Workstream:** F — Skill body, contract tests, release
**Model:** opus

#### Context

The refresh workflow is the one addition that changes what PHASE 9 hands over, and it is the
one most likely to be read as contradicting PHASE 4's "no build step". It has to be introduced
in the skill with that objection answered in the same paragraph, or a future agent will delete
it as a violation.

#### What to do

1. **Extend PHASE 9.** After the Pages setup, copy `prototype-refresh.yml` into
   `.github/workflows/`, commit the minimal schema donor, and confirm the first run. State the
   three loop guards in one line each — the workflow's own comments carry the detail.
2. **Answer the objection where it arises:** the screens still open from `file://` with no
   toolchain; what runs in CI regenerates committed artifacts. Say it in PHASE 9 and cross-
   reference PHASE 4.
3. **Reconcile the changelog ordering.** The manual route needs two commits; the workflow route
   does not, because it runs after the commit exists. Both belong in the text — a prototype
   without the workflow still needs the manual order.
4. **Extend WORKSHOP MODE:** one round is one deploy, one changelog entry, one regenerated
   `.fig` and one regenerated use-case document — and after this work the last three are
   automatic. Say what a person is still responsible for: the prose.
5. **GOTCHAS** gains: a workflow that triggers itself (a missing loop guard), a changelog whose
   newest entry is missing (the tool ran before the commit, on the manual route), and a `.fig`
   step failing in CI because the schema donor was never committed.

#### Scope
- Files: `design-prototype/SKILL.md`
- New files: none
- Dependencies: none

#### Definition of Done
- [ ] PHASE 9 documents installing the workflow, the donor, and the three loop guards.
- [ ] The skill states that the workflow is not a build step for the screens, and why.
- [ ] Both changelog orderings are documented, each with its condition.
- [ ] WORKSHOP MODE names what is now automatic and what stays human.
- [ ] `wc -c design-prototype/SKILL.md` is reported in the completion note, is under the 88,000-byte hard cap, and the note states the measurement against the procedure-only band rather than passing over it.

#### Edge cases
- A prototype that will never be published (a local-only exploration) — the workflow is opt-in, and the phase says so.

#### Test scenarios
- **Contract:** IMPL-14 pins the not-a-build-step sentence and the loop-guard list.

#### Dependencies
- Blocked by: IMPL-9, IMPL-10
- Blocks: IMPL-14

### IMPL-14: Pin the new contracts with a test

**Source:** `docs/impl-guides/prototype-stakeholder-loop-art_prototype_loop_proposal_20260728_r2.md`#2
**Case ID:** `case_064fdb1c5143b09e75a4552e`
**Source artifact:** `art_prototype_loop_proposal_20260728_r2` at `sha256:dc9ac99552632dbf75072bff7492dbf18bfab732c8c12fd3c31efcc597f5a64b`
**Severity/Priority:** n/a — capability
**Workstream:** F — Skill body, contract tests, release
**Model:** opus

#### Context

This repository's tests read Markdown and assert literal sentences; nothing yet reads the
prototype's JavaScript or YAML. Several rules this work introduces are exactly the kind a later
edit breaks silently: the export-mode guard, the `research/` refusal, the untrusted-content
framing, the graph boundary, the `doc`-required rule, and the workflow's three loop guards.

This card names the changelog case because the changelog is the one capability with **no
runtime observable of its own** — it is a JSON and a panel row, and its contract (lazy fetch,
absence under export mode, exclusion of generated commits) is enforced by nothing else. The
other three are checked by their own DoDs in the browser and in CI.

Two failure modes are documented in `CLAUDE.md` and both must be avoided by construction:

- **An exact-string test on a sentence the file also cross-references pins nothing.** Scope
  every assertion between two anchors.
- **Assert containment, never equality, where two sets must agree.** A hard-coded list of
  schema keys drifts; "every key the skill documents appears in both JS files" does not.

#### What to do

1. New `tests/test_design_prototype_stakeholder_loop.py`, stdlib `unittest`, reading files from
   the repository root like the existing contract tests.
2. Pin: the export-mode guard in `proto-comments.js` **and** the same rule in `SKILL.md`; the
   `research/` refusal in `comments.js`; the untrusted-content citation in PHASE 11; the
   boundary sentence that a comment dump is not a review and opens no case; the `changelog` and
   `usecases` options in `proto-tools.js` and in PHASE 6; the `doc`-required rule; and the
   workflow's `paths-ignore`, `[skip ci]`, `concurrency`, `fetch-depth: 0` and
   `contents: write`.
3. Assert the two shared contracts in the containment direction: every `anchor` field the skill
   documents appears in both `proto-comments.js` and `comments.js`; every `usecases.json` key
   the skill documents appears in both `build-usecases.js` and `proto-tools.js`.
4. Assert there is **one** fetch-and-render implementation in `proto-tools.js`, not two.
5. **Mutation-check every new pin before calling this done:** break the subject in the source
   file, confirm the test fails, restore. A pin that still passes with its subject removed is
   either vacuous or aimed at the wrong target — and re-reading the DoD is what tells those two
   apart, not rewriting the assertion.

#### Scope
- Files: `tests/test_design_prototype_stakeholder_loop.py`
- New files: that one
- Dependencies: none — stdlib `unittest`

#### Definition of Done
- [ ] The new module passes and the full suite still passes.
- [ ] Every pin was mutation-checked; the completion note lists what was broken and that the expected failure occurred.
- [ ] Both schema assertions are containment checks, not equality against a literal list.
- [ ] `python3 -m ruff check .` and `python3 -m mypy` pass.
- [ ] Branch coverage still meets `fail_under`.

#### Edge cases
- The test must not require Node, a network or a backend credential. It reads files.
- It must survive `isolation: "worktree"`, where symlinks materialize as regular files — read the skill directory directly, never through `references/`.

#### Test scenarios
- **Unit:** the module itself.
- **Mutation:** each pin, one at a time.

#### Dependencies
- Blocked by: IMPL-1 … IMPL-13
- Blocks: nothing

### IMPL-15: Repository context and the release step

**Source:** `docs/impl-guides/prototype-stakeholder-loop-art_prototype_loop_proposal_20260728_r2.md`#4
**Case ID:** `case_3907d37f34ef2ca7352cecfd`
**Source artifact:** `art_prototype_loop_proposal_20260728_r2` at `sha256:dc9ac99552632dbf75072bff7492dbf18bfab732c8c12fd3c31efcc597f5a64b`
**Severity/Priority:** n/a — capability
**Workstream:** F — Skill body, contract tests, release
**Model:** opus

#### Context

`CLAUDE.md`'s release step is explicit and its ordering is not optional: bump `version.txt`,
add the `CHANGELOG.md` entry, run the three gates, commit, then create an **annotated** tag on
that commit. A lightweight tag makes `session-wrap-up`'s comparison degrade silently. Four new
capabilities inside an existing skill is a **minor** bump: 1.23.0 → **1.24.0**.

`CLAUDE.md` also sits close to its own byte cap, and `docs/pipeline-notes.md` is where content
spills.

#### What to do

1. `version.txt` → `1.24.0`; `CHANGELOG.md` gains the `## [1.24.0] - 2026-07-28` entry naming
   all four capabilities.
2. `README.md`: the skills table's `design-prototype` row gains the comment layer, the
   changelog, the use-case documentation and the refresh workflow in its Writes column. The
   pipeline text stays as it is — none of these moves the skill onto the graph.
3. `CLAUDE.md`: the `design-prototype` bullet in Current State, and the Project Structure
   listing for `templates/` and `tools/`. Keep it to what a contributor needs; the design
   rationale — the backend choice, the declared-not-exhaustive use-case set, the two changelog
   orderings, the schema-donor distinction — belongs in
   `docs/pipeline-notes.md#review-skill-design-decisions`.
4. Run the gates: `python3 -m unittest discover -s tests -t .`, `python3 -m ruff check .`,
   `python3 -m mypy`.
5. The annotated tag is created at integration, on the commit that actually carries
   `version.txt` at `1.24.0`.

#### Scope
- Files: `version.txt`, `CHANGELOG.md`, `README.md`, `CLAUDE.md`, `docs/pipeline-notes.md`
- New files: none
- Dependencies: none

#### Definition of Done
- [ ] `version.txt` reads `1.24.0` and `CHANGELOG.md` has the matching dated entry.
- [ ] `README.md`'s skills table describes what the skill now writes.
- [ ] `CLAUDE.md` stays under its byte cap; measure and report it.
- [ ] All three gates pass.
- [ ] `git tag --list 'v*' --sort=-version:refname | head -1` equals `version.txt` after the integration commit and its annotated tag.

#### Edge cases
- A concurrent session releases first — reconcile rather than overwrite. This is not theoretical: another session was appending to this graph while this guide was being planned.

#### Test scenarios
- **Contract:** the existing enumeration tests must still pass after the `CLAUDE.md` edit.

#### Dependencies
- Blocked by: IMPL-11, IMPL-12, IMPL-13
- Blocks: nothing

---

## Execution plan

### Round 1 (parallel)

- **Agent 1 — Workstream A: The comment layer** — IMPL-1, IMPL-2 — files: `design-prototype/templates/proto-comments.js`, `proto-comments.css`, `comments.config.example.js`, `comments.rules` — complexity: L — model: opus
- **Agent 2 — Workstream B: The comment dump and the agent write-back** — IMPL-3, IMPL-4 — files: `design-prototype/tools/comments.js`, `design-prototype/tools/package.json` — complexity: M — model: opus, sonnet
- **Agent 3 — Workstream C: The generators** — IMPL-5, IMPL-6 — files: `design-prototype/tools/build-changelog.js`, `design-prototype/tools/build-usecases.js` — complexity: L — model: sonnet, opus
- **Agent 4 — Workstream D: The panel's content sheets** — IMPL-7, IMPL-8 — files: `design-prototype/templates/proto-tools.js`, `proto-tools.css` — complexity: M — model: opus, sonnet
- **Agent 5 — Workstream E: The self-refresh pipeline** — IMPL-9, IMPL-10 — files: `design-prototype/tools/refresh.js`, `design-prototype/templates/prototype-refresh.yml` — complexity: M — model: opus

### Round 2 (after Round 1)

- **Agent 6 — Workstream F: Skill body, contract tests, release** — IMPL-11, IMPL-12, IMPL-13, IMPL-14, IMPL-15 — requires: Workstreams A, B, C, D and E — files: `design-prototype/SKILL.md`, `tests/test_design_prototype_stakeholder_loop.py`, `README.md`, `CLAUDE.md`, `CHANGELOG.md`, `version.txt`, `docs/pipeline-notes.md` — complexity: L — model: opus

### Round 3 (sequential) — Integration

- Verify all changes together: `python3 -m unittest discover -s tests -t .`, `python3 -m ruff check .`,
  `python3 -m mypy`, branch coverage against `fail_under`, `./install.sh` **in the main tree**,
  and `python3 references/lineage-v4.py lint --root .`. Then the annotated `v1.24.0` tag and the
  round integration records.

| Round | Agents | Cards | Complexity | Model | Dependencies |
|-------|--------|-------|------------|-------|--------------|
| 1     | 5 parallel | 10 | L | opus, sonnet | none |
| 2     | 1 | 5 | L | opus | Round 1 (A–E) |
| 3     | 1 sequential | integration | S | opus | Round 2 |

### File ownership map — no two round-1 workstreams share a file

| Workstream | Owns |
|---|---|
| A | `design-prototype/templates/proto-comments.js`, `design-prototype/templates/proto-comments.css`, `design-prototype/templates/comments.config.example.js`, `design-prototype/templates/comments.rules` |
| B | `design-prototype/tools/comments.js`, `design-prototype/tools/package.json` |
| C | `design-prototype/tools/build-changelog.js`, `design-prototype/tools/build-usecases.js` |
| D | `design-prototype/templates/proto-tools.js`, `design-prototype/templates/proto-tools.css` |
| E | `design-prototype/tools/refresh.js`, `design-prototype/templates/prototype-refresh.yml` |
| F (round 2) | `design-prototype/SKILL.md`, `tests/test_design_prototype_stakeholder_loop.py`, `README.md`, `CLAUDE.md`, `CHANGELOG.md`, `version.txt`, `docs/pipeline-notes.md` |

`design-prototype/tools/package.json` belongs to B alone. If C or E turns out to need a
dependency entry — they should not; C uses `child_process` and the already-present
`puppeteer-core`, E orchestrates existing tools — that is a blocker to state, not a file to
widen into. `design-prototype/tools/dump-frames.js` and `generate-fig.js` are **not** owned by
anyone here: E calls them and must not edit them. One of them carries an open defect on this
graph (`case_544360841d535bf5075f8e5f`, the truncated dump) which is another guide's work.

---

## Handoff — observations this planning run made about the pipeline

A `guide` cannot open a case (`ARTIFACT_TYPE_CANNOT_OPEN_CASES:guide`), so these are not cards
and this guide is not their source. They go to a **scoped review of the pipeline surface this
planning run exercised** — the proposal ingress, the capability-case attempt vocabulary, and
concurrent graph access — which is the review the routing preflight already authorizes
(`## Routing preflight`, the row that runs a review scoped to what the invocation touches). Its
ingest opens the cases; a later `/impl-guide` plans on them.

**Reproduce these rows verbatim in that review's findings table.** Nothing else carries them:
`### Partial-bootstrap ingress` reads the findings table and only the findings table, and the
fingerprint covers `type`, `severity`, `location` and `problem`, so a reworded cell opens a new
case beside the one it meant to continue.

| Type | Severity | Location | Problem | Recommendation |
|---|---|---|---|---|
| Rule discovered from code | ❌ critical | `lineage/projection_handlers.py` `_apply_artifact`, `lineage/resolver.py` `GUIDE_SOURCE_ARTIFACT_TYPES` | The set of artifact types a guide may be planned from exists in three places and the third one was never widened. `resolver.py` allows `{implementation_report, legacy, merged_review, proposal, review, verification_report}`; `_apply_artifact` gates the same decision on an inline `{"review", "merged_review", "verification_report", "legacy"}`. The preflight therefore returns `complete` for a proposal source and the write returns `GUIDE_SOURCE_ARTIFACT_TYPE_MISMATCH`, so the operator-proposal route can open capability cases and can never register the plan that delivers them — the whole route is dead at its last step, and `implementation_report` is dead the same way. `tests/test_lineage_v4_planning_window.py` asserts the containment direction for the case-opening / resolver pair and passes; nothing compares either against the projection's inline set. Measured on an isolated copy of this ledger: replacing that literal with the resolver's set makes this guide's own `artifact_registered` return `complete` and the ledger lint clean. | Move the set to `lineage/schema.py`, which both layers may import — `projection_handlers.py` cannot import `resolver.py` without an upward import — and have `resolver.py` and `_apply_artifact` read the one constant. Then add the absence test the repository's own gotcha prescribes: assert no module carries a second literal of these types, rather than asserting the fix is present in the file that was touched. |
| Invented convention | ⚠️ medium | `references/lineage-v4.md` `**What the three digests cover**`, `impl-guide/SKILL.md` `## ATTEMPT GROUP HEADER FORMAT` | `approach_digest` has no stated digest input. The reference documents `hypothesis_digest`, `root_cause_digest` and `evidence_digest` by exact object, and `lineage/projection_handlers.py` requires `approach_digest` for a capability-only attempt — but no document says what it digests. This run invented `sha256({"approach": <the Approach sentence>})` by analogy. A second planning run will invent something else, and `BLIND_RETRY_REQUIRES_NEW_HYPOTHESIS` compares those values across attempts, so two incomparable conventions defeat the guard silently. | State `approach_digest = sha256({"approach": <the attempt's approach statement>})` beside the other three, and add the capability variant to `impl-guide`'s attempt-group header template so a guide prints Approach where the cases are capabilities. |
| Rule discovered from code | ⚠️ medium | `impl-guide/SKILL.md` `## ATTEMPT GROUP HEADER FORMAT`, `lineage/projection_handlers.py` `_apply_attempt` | `## OPERATOR PROPOSAL` states that an item is a capability with no root cause and that its DoD is an observable outcome, but it never names the two identifiers that carry those facts on the wire: the attempt field is `approach_digest`, and the closing outcome is `verified_delivered`. The attempt-group header template ten sections away still prints `**Root cause digest:**` with no capability variant, so a guide that follows the template it is told to follow emits `root_cause_digest` and is refused at `/start-impl` with `CAPABILITY_ATTEMPT_HAS_NO_ROOT_CAUSE` — after the plan is immutable. This run avoided it only by reading the handler. | Give `## ATTEMPT GROUP HEADER FORMAT` a capability variant printing Approach and Approach digest, and name both identifiers in `## OPERATOR PROPOSAL` beside the sentences that already state their meaning. |
| Workaround | ⚠️ medium | `impl-guide/SKILL.md` `## Lineage preflight`, `lineage/ingress.py` head handling | An ingress and its preflight state an exact graph frontier, and a concurrent session can move that frontier between reading it and using it. This run hit `STALE_GRAPH_HEAD` on the first `ingest-proposal`: another session appended a guide artifact and three `attempt_started` events in the seconds between `lint` and the ingest. The skill has no instruction for this, so the operator sees a bare `stale` and no route; the correct handling — re-read the head, confirm the code snapshot still verifies, retry unchanged — was inferred. | State the retry rule where the frontier is first read: on `STALE_GRAPH_HEAD` with an unchanged verified code snapshot, re-read the head and repeat the same call; only a moved code head routes to `### Out-of-pipeline code movement`. |
| Rule discovered from code | ⚠️ medium | `impl-guide/SKILL.md` `## OPERATOR PROPOSAL` step 1, `lineage/resolver.py` `_resolve_guide` | A proposal is not the end of the conversation, and the skill has no route for the operator adding a wanted outcome after the document is finalized. `_resolve_guide` accepts exactly one `source_artifact_id` unless the source is a `merged_review`, so a second proposal artifact cannot be planned alongside the first in one guide. This run inferred the working route — write a superseding proposal restating the earlier outcomes verbatim so their fingerprints match, ingest it, and plan on the superseding artifact — from the fingerprint matcher's `exact` behaviour, not from any document. | State the revision route in `## OPERATOR PROPOSAL`: a later addition is a new proposal artifact restating every still-wanted outcome verbatim, and the guide plans on that one. Note that verbatim restatement is what produces `exact` rather than a duplicate case, so a reworded outcome silently forks the work. |
| Invented convention | 💡 low | `lineage/snapshot.py` `DEFAULT_EXCLUSIONS`, `references/lineage-v4.md` | The snapshot exclusion set is an input to every recorded ref digest and is recorded nowhere on the graph. This run passed `docs/audits` and `docs/impl-guides` because the preceding receipt's prose said it had; nothing in the contract states it, and a run that omits them produces a different head for an identical tree. | Either record the exclusion set in the ingress payload beside the ref set, or state the standard set in `references/lineage-v4.md` so every run reproduces it. |
| Rule discovered from code | 💡 low | `impl-guide/SKILL.md` `## OPERATOR PROPOSAL` step 2 | The proposal fingerprint is specified as `{"kind": "capability", "outcome": <normalized-outcome-sentence>}` with "normalize case and whitespace only", but the outcome sentence is free text in a document the same step is writing. Nothing binds the digested sentence to the document's own `## {outcome}` heading, so a rerun that rewords a heading and forgets the fingerprint opens a second case for one piece of work — the exact failure the step warns about, with no mechanism against it. | Say that the digested sentence is the document's `**Outcome:**` line verbatim, and have the proposal document print it as its own labelled line so the two cannot drift. |

**Refusals this run reasoned about:** one. `ingest-proposal` returned
`{"status": "stale", "reasons": ["STALE_GRAPH_HEAD"], "appended": false}` on its first call — a
concurrent session, not a defect, and nothing was written. `verify-snapshot`, both retried
ingresses, `resolve` and `lint` each returned `complete` with zero warnings. Recorded as the row
above rather than left for a reader to assume the section was skipped.
