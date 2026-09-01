# Specification — shared AI memory ROI improvement

**Toolkit version:** 12.0.1
**Target:** `/Users/botmateusz/workspaces/claude/claude-skills`, specifically
`brain-memory/`, `session-wrap-up/`, `memory-curate/`, `vault-review/`,
`brain-memory/setup/`, `references/memory-schema.md`, their contract tests, and the deployed
contracts under `/Users/botmateusz/workspaces/obsidian/brain/AI/`. The live vault is an acceptance
surface, not an authorized mutation target for this draft.
**Input:** Mateusz's request to turn the scoped shared-AI-memory ROI audit into an operator brief;
the explicit correction that only `AI/`, not the whole vault, is in scope;
`docs/audits/vault-review-report-v1.md` at commit
`5bd8129317e23b58cc3d542384527c92d8197380`; and the existing unpromoted MCP draft
`docs/specs/brain-memory-local-mcp-doctor-20260830-1121.md`.
**Status:** draft — not a lifecycle artifact; promotion writes the source report

## Asked for

1. Turn the completed `AI/`-only memory ROI analysis into a reviewable implementation
   specification before planning or coding. The specification must keep the scope limited to the
   shared agent-memory subsystem and expose the substantive repair choices, their acceptance
   conditions, costs, unresolved decisions, and exclusions so Mateusz can accept, drop, or defer
   them explicitly.

   Acceptance: this document covers every material repair theme from the audit without evaluating
   unrelated vault folders, does not silently treat recommendations as accepted requirements, and
   creates no lifecycle identity or implementation state.

## Proposed (not asked for)

1. **P1 — make session provenance a real trust boundary.** Add actual YAML parsing for new V3
   receipts and resolve repository-local report paths and peeled Git commits whenever the referenced
   repository is available. A receipt with unresolved evidence remains searchable but is visibly
   `unresolved`; it cannot be presented as proof of implementation, verification, merge, or deploy.
   Preserve append-only history: old malformed or false-state receipts are corrected through
   superseding records, never silently rewritten.

   Acceptance: fixtures cover malformed YAML, missing reports, fabricated/unreachable commit-shaped
   strings, valid local evidence, unavailable repositories, and superseded receipts; `doctor.sh`
   rejects new malformed records; retrieval/index output distinguishes valid, unresolved, and
   superseded evidence. The eight historical YAML failures remain historical evidence until a
   separately approved cleanup.

   **accept / drop / defer** — serves every agent that relies on delivery state; costs a real parser,
   repository-aware validation, fixtures, and an explicit offline/unavailable branch.

2. **P2 — add a scope-first `shared-agent-memory` profile to `vault-review`.** Resolve the operator's
   target and actual writer map before loading review areas, OpenClaw assumptions, full-vault scans,
   or protected semantic agents. Keep separate `shared-agent-memory`, `openclaw/full-vault`, and
   explicit-folder profiles. The shared-memory profile owns context bytes, receipt quality,
   read/write/reuse economics, provenance, supersession, index freshness, and the governing Codex /
   Claude skills and hooks.

   Acceptance: an `AI/`-only fixture completes without inspecting unrelated vault folders,
   requiring an OpenClaw workspace, or launching semantic agents because of the total vault note
   count. Its writer map names `brain-memory`, `session-wrap-up`, setup/hooks, and `memory-curate`.
   A full-vault OpenClaw invocation retains its existing coverage. A regression test proves explicit
   operator scope wins over the skill's default.

   **accept / drop / defer** — serves accurate, cheaper audits and directly addresses the scope
   failure observed in this session; costs a profile resolver, profile-specific preparation and
   coverage fixtures.

3. **P3 — replace the monolithic startup bundle with a compact universal core and task-selected
   modules.** Keep only rules that affect nearly every interaction in the always-read agreement.
   Route code, UI/design, vault/OpenClaw, people/company, and communication guidance through a short,
   deterministic selection table. Do not load Owner Profile for routine repository work. Replace
   the abrupt 40,000-byte headings-only fallback with bounded section-aware reading that states what
   was omitted.

   Acceptance: the common repository-task memory payload is at most 30,000 B; Working Agreement has
   at least 8,000 B headroom below every consumer's hard bound; tests measure the deployed hook /
   pointer payload rather than stale prose; representative code, people, design, and vault tasks load
   the required module and no unrelated owner-sensitive module.

   **accept / drop / defer** — serves token economy and rule reliability; costs core curation, a small
   routing contract, migration of existing sections, and cross-skill loading tests.

4. **P4 — replace full-index-first retrieval with a bounded, freshness-aware path.** Local lexical
   lookup remains the always-available default. A small deterministic projection exposes recent,
   active, overdue, and reverse-superseded entries; exact or semantic lookup then opens only the
   strongest notes and canonical artifacts. Any count/freshness mismatch bypasses the derived view
   and searches authoritative session files. The full historical index may remain archival but is
   never loaded wholesale by default.

   Acceptance: the default derived entrypoint is at most 20 KiB; a new receipt becomes discoverable
   without judgement-heavy curation; every superseded result has a reverse pointer or effective
   status; stale index fixtures fall back to local search; one lookup reads a bounded entrypoint and
   a bounded number of exact notes. No database, registry, graph store, or second authority is added.

   **accept / drop / defer** — serves recall freshness and token economy; costs a deterministic
   projection/refresh path, reverse-supersession derivation, migration tests, and index-reader changes.

5. **P5 — define one root-task receipt with thin and durable forms.** Child agents return evidence
   to the root task and do not write independent session receipts. A routine completion or simple
   blocked attempt uses a thin record containing outcome, boundary, up to three strongest refs, and
   routing. Decisions, releases, substantial investigations, canonical updates, and material blind
   alleys use the durable V3 form. Full finding lists, report bodies, test streams, and repeated retry
   narratives stay in their authoritative artifacts.

   Acceptance: the contract defines root-task ownership and deterministic thin/durable eligibility;
   hooks, both skills, setup docs, README, other-machine prompt, and both vault manifests state the
   same policy; one sweep test prevents drift. Over a representative cohort, receipt median and p90
   bytes fall by at least 50% without reducing the later-citation rate or losing any sampled material
   decision, delivery boundary, or blind alley.

   **accept / drop / defer** — serves future agents by improving signal density while preserving one
   audit bridge per user task; costs schema/template changes, a migration-free compatibility reader,
   linter budgets, and cohort measurement.

6. **P6 — reuse the existing dual-host MCP brief instead of specifying the same repair twice.** The
   MCP portion of this programme should consume
   `docs/specs/brain-memory-local-mcp-doctor-20260830-1121.md` after Mateusz resolves its proposals.
   This brief adds only the integration boundary: local lexical retrieval must remain functional
   when semantic MCP is missing, slow, locked, or unhealthy, and semantic readiness must not block
   session startup or receipt writing.

   Acceptance: no parallel MCP schema or duplicate implementation cards are created from this
   document; the accepted MCP brief supplies the transport/configuration work; shared-memory tests
   prove timeout/failure falls back to local retrieval without changing a valid profile into a
   configuration error.

   **accept / drop / defer** — serves lifecycle clarity and avoids duplicate implementation; costs
   coordination with the existing draft and an integration test at the boundary between retrieval
   policy and MCP health.

7. **P7 — measure whether memory changes later work, not only whether its fields exist.** Add
   optional evidence-only reuse metadata when an agent can name the prior ref and the concrete
   effect on its decision, implementation, or avoided repetition. Do not require filler. Maintain a
   fixed benchmark built from real prior mistakes and current canonical answers; report retrieval
   rank/freshness, superseded-result safety, later-citation rate, lesson promotion, blind-alley reuse,
   and overdue-review closure by cohort.

   Acceptance: a versioned benchmark contains at least 20 representative questions; at least 90%
   return the current canonical answer in the top three and no superseded answer is presented as
   current; metrics separate “searched”, “source opened”, and “work changed”; records with no actual
   reuse carry no synthetic reuse claim.

   **accept / drop / defer** — serves continuous improvement and future ROI decisions; costs benchmark
   maintenance, lightweight optional schema, aggregation logic, and protection against metric gaming.

8. **P8 — perform live-vault repair only after repository behavior is independently verified.** Make
   a bounded backup, then emit superseding corrections for malformed or materially false historical
   receipts and decide the fate of the retired `AI/Continuations/` lane after proving no reader still
   depends on it. Do not bulk-normalize append-only history or rewrite old V2 records into V3.

   Acceptance: the backup is named and restorable; cleanup has an explicit file list and dry-run;
   every changed historical assertion is preserved through a superseding note; active readers and
   links remain valid; no watcher-triggering live change occurs before separate operator approval.

   **accept / drop / defer** — serves corpus integrity after root causes are fixed; costs a separately
   approved maintenance window, backup storage, watcher coordination, and manual review of historical
   evidence.

## Open questions

- **Receipt policy:** should the retained invariant be exactly one thin-or-durable receipt for every
  top-level user task, or should purely routine tasks produce no receipt? P5 currently proposes the
  unconditional root-task receipt because that matches the installed operator instruction, but the
  audit found contradictory documentation and evidence alone cannot choose the product policy.
- **Live-vault boundary:** should P8 be a separate delivery after repository changes are verified
  (recommended), or part of the same implementation package with an explicit operator gate? The
  answer changes backup, watcher, rollback, and verification ownership.
- **Lifecycle route:** `docs/audits/vault-review-report-v1.md` already owns eight immutable `VAULT`
  identities. Promoting this draft into a new operator-findings report would duplicate the same open
  work. Recommended route: use this draft to accept/drop/defer scope, keep the existing audit as the
  sole source, and run `/impl-guide` against that report with the accepted subset. If Mateusz instead
  wants a new operator-findings source, he must explicitly choose that duplication and its closure
  strategy before promotion.
- **Proposal decisions:** P1–P8 remain unaccepted until Mateusz explicitly accepts, drops, or defers
  each one. Silence does not move any proposal into requested scope.

## Out of scope

- Reviewing or changing vault folders outside `AI/`, including mail, chat, people, task-board,
  dashboards, briefs, or OpenClaw-generated intelligence.
- Implementing code, running setup with `--apply`, changing live Codex/Claude MCP registrations, or
  mutating the live vault during this specification turn.
- Adding a graph database, registry, sidecar, daemon, transcript summarizer, automatic transcript
  writeback, or any second lifecycle/knowledge authority.
- Loading Owner Profile or sensitive people/company context into routine code sessions merely to
  improve recall metrics.
- Bulk rewriting append-only session history, silently deleting invalid notes, or treating a session
  receipt as repository/live proof.
- Re-specifying the detailed dual-host MCP schema already present in
  `docs/specs/brain-memory-local-mcp-doctor-20260830-1121.md`.
- Promoting this draft, minting lifecycle identities, creating an implementation guide, or starting
  implementation before Mateusz resolves the open questions and proposal decisions.
