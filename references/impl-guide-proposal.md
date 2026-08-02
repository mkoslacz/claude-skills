# `impl-guide` operator proposal — the operator states the work

On-demand companion to `impl-guide/SKILL.md`. Read it only when the invocation
carries **what to build** rather than a source document: a feature, a refactor,
a direction, an idea. The ordinary report-bound procedure needs none of it.

Use this whenever the invocation carries **what to build** rather than a source
document: a feature, a refactor, a direction, an idea. The operator does not
have to produce a review first, and must never be told to run one to get their
own idea onto the graph. Development is not a special case of repair.

**Do not ask for confirmation of the idea itself.** The operator said it; that
is the input. Ask only what you would ask about any card: a genuine ambiguity
that changes what gets built.

1. **Write it down, in the operator's terms.** Save
   `docs/impl-guides/{subject-slug}-{artifact_id}.md` (`### Artifact document
   names` in `references/lineage-v4-artifacts.md`) with a `# What to build` heading and one
   `## {outcome}` section per wanted thing, each stating the outcome in one
   sentence plus any constraint the operator gave. Add nothing they did not say —
   no severity, no area, no invented rationale, no scope you liked better. Where
   something is genuinely underspecified, write the assumption you are planning
   under as its own line so it is visible rather than buried in a card.
2. **Project each item.** One item per wanted outcome:

   ```text
   fingerprint = lineage.ingress.review_case_fingerprint(
       "impl-guide-proposal",
       {"kind": "capability", "outcome": <normalized-outcome-sentence>})
   producer_key = "PROP-{first-12-hex-of-fingerprint}"
   ```

   Normalize case and whitespace only. Restating one outcome in two phrasings
   opens two cases for one piece of work, so merge before ingress.
3. **Commit, finalize, ingest.** The ingress derives the source ref set from
   the checkout and refuses a dirty tree, so commit or stash first, then
   finalize the document's bytes:

   Before writing anything under `.review-lineage/pending/`, apply the [shared
   graph-hosting staging rule](lineage-v4.md#consumer-staging) to the
   repository's `.gitignore`; it prevents the staging file from causing
   `GIT_TREE_DIRTY`.

   ```text
   python3 references/lineage-v4.py ingest-proposal --root . \
     --request .review-lineage/pending/<artifact_id>.proposal-ingress.json \
     --artifact-file docs/impl-guides/<document>.md
   python3 references/lineage-v4.py lint --root .
   ```

   The request must state `project_id`, `project_key`, `repo_id`, `repo_key`,
   `component`, `proposal_run_id`, `artifact_id`, a portable `document_ref`, an
   `items` array of `{producer_key, fingerprint, title}` objects — **the key is
   `items`, not `findings`** — the exact `expected_graph_heads`, and
   `source_available` (including `source_available: true`). `recorded_at` is
   optional. The handler's required-presence boundary is pinned here for the
   documentation contract test:

   <!-- lineage-cli-required-keys: ingest-proposal = expected_graph_heads items source_available -->

   `items: []` is an explicit but invalid operator proposal and reaches
   `PROPOSAL_HAS_NO_ITEMS`; omitting `items`, `expected_graph_heads`, or
   `source_available` is instead `MISSING_REF:<key>` and appends nothing. A
   request naming the list `findings` is refused with
   `PROPOSAL_ITEMS_UNDER_WRONG_KEY:findings:items`, and any other unread key
   with `UNKNOWN_PROPOSAL_REQUEST_KEY:{key}`. The `expect` alias may stand in
   for the canonical `expected_graph_heads` spelling, but does not relax the
   stated-frontier requirement.
   The same failure handling as any ingress applies —
   including `STALE_CODE_HEAD:source_ref_set` on one head, which routes to
   `### Out-of-pipeline code movement` in `references/lineage-v4.md` and then
   repeats the ingress unchanged.

   **At `GENESIS` — when this ingest roots a brand-new graph — the request
   must also carry `bootstrap: {"source_kind": "proposal", "reason": <why>}`**
   (`## Partial-bootstrap ingress` in `references/lineage-v4-ingress.md`). A proposal
   observes no code at all, so the root it starts needs a marker stronger than
   the four report-based kinds carry — nothing forces this field, and an
   ingest that omits it produces a graph that looks exactly as healthy as a
   full review's. Declare it only here: `BOOTSTRAP_FLAG_REQUIRES_GENESIS`
   refuses it on a proposal joining an existing graph, where no marker applies.
4. **Plan on the cases it opened**, from Step 2 onward, exactly as for a review
   source. The receipt's `case_mapping` is the case authority; the document is
   the artifact those cases trace to.

**Why the document exists at all, given that the operator already said it.**
Not as a gate, and not as a review in disguise — it is the one requirement the
graph has always had and this route keeps: a case traces to immutable bytes
bound to an exact tree. Without it a case would rest on a sentence in a
transcript nobody can hash, `/impl-verify` would have nothing to check the built
thing against, and the case would not survive the session. Writing down what was
said costs one file and preserves all of that. It is the *audit* that was
optional, never the artifact.

**An item is a wanted capability, not a defect.** It has no root cause, and it
closes when the thing exists and works — so its DoD states the observable
outcome, and `/impl-verify` checks that outcome rather than the absence of a
fault. Do not invent a "problem" to make a proposal look like a finding.

**Boundary, unchanged.** The proposal is authored *before* the plan and is a
separate artifact from it. The guide still opens no case from its own cards, and
`guide` stays absent from `CASE_OPENING_ARTIFACT_TYPES`. If you are tempted to
skip step 1 and mint cases straight from the cards you are about to write, that
is the rejected option in `## WHERE THIS RUN'S OWN OBSERVATIONS GO`, not this one.

---
