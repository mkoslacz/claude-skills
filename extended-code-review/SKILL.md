---
name: extended-code-review
description: >
  In-depth, multi-area code review of an entire project with an audit saved to file.
  Trigger when the user says: "extended code review", "full audit", "code review",
  "project audit", "review the project", "review the whole project",
  "przegląd kodu", "audyt projektu", "sprawdź projekt", "review całego projektu".
  The skill analyzes 24 areas covering quality, security, architecture, performance,
  error handling, observability, clean code, and more. The result is displayed
  to the user and saved in docs/audits/.
  Optional argument: comma-separated area numbers to review (e.g., "/extended-code-review 1,5,7,14").
  Defaults to all 24 areas.
---

# Extended Code Review

**Version display:** Read `version.txt` from this skill's repo root (resolve via this file's real path → parent dir → `version.txt`). Include `**Toolkit version:** {version}` in the report metadata. If version.txt is missing, skip silently.

Perform an in-depth review of this project. Analyze ALL source code — do not limit yourself to a handful of files. Read, grep, explore.

## PREPARATION

1. **Understand the project** — read README, CLAUDE.md, package.json / pyproject.toml / Cargo.toml / go.mod or equivalent.
2. **Read memory context** — follow "How to Read Memory" in `references/memory-schema.md` (relative to this skill). Focus on `feedback` memories (review style preferences, areas to skip or emphasize).
3. **Collect audit metadata** — run `git log -1 --format="%H %s" && git branch --show-current && date "+%Y-%m-%d %H:%M:%S"`. The branch is display context only, never V4 authority.
4. **Determine the audit version** — check `docs/audits/code-review-report-v*.md`. Save as `v(N+1)`. If none exist, start from `v1`.
5. **Establish V4 source identity before inspecting code** — obtain a real `project_id` / `project_key`, `repo_id` / `repo_key`, and a meaningful non-root `component`. Allocate new opaque `review_run_id` and `artifact_id` values for this run (for example `run_code_review_...` and `art_code_review_...`). Do not derive authority from an absolute path, branch, report version, `latest`, or an `artifact://` handle.
6. **Capture the V4 admission inputs** — run `python3 references/lineage-v4.py lint --root .` and retain its exact single `graph_heads` value (or `GENESIS` only when the graph is genuinely empty). Capture a canonical source snapshot under `.review-lineage/pending/`. When `docs/audits/` is declared generated report output rather than audited source, pass `--exclude docs/audits` so the new report cannot stale its own source snapshot; that exclusion must appear in the manifest. Never exclude audited source. If it is in-scope source, finalize the report first and capture the resulting tree instead.
   If the check exposes `MISSING_REF:integration.integration_proof_run_id`, stop before making this review a root material. Do not repair the old ledger, reuse its guide/attempt, or call ingress. Complete the separately confirmed legacy archive → fresh-root cutover from `references/lineage-v4.md`, then rerun this review from scratch on a new verified snapshot.
7. **Scan the entire codebase** — use `find`, `glob`, `grep` to build a complete picture.

---

## REVIEW AREAS

**Read the full 24-area checklist from `references/review-areas.md` (relative to this skill).** That file is the canonical source of what to review.

**Area filter:** If the user provided area numbers as argument (e.g., `1,5,7,14`) — review ONLY those areas. Skip all others. The report header must note "Partial review (areas: 1, 5, 7, 14)". If fewer than 5 areas are selected — review sequentially (no agent parallelization). If no argument — review all 24 areas as usual.

For each area: rate ✅ OK | ⚠️ needs improvement | ❌ problem. Provide location (file:line) and concrete fix.

**Key principles:**
- Apply rules **proportionally** to project size and maturity — don't demand enterprise patterns in a 200-line CLI tool
- Area 17 (Quality Feedback Loop) — apply proportionally per tier guidance in `references/quality-feedback-loop.md`
- Areas 18-24 (LLM/Agentic) — mark as N/A if the project has no AI components. Area 24 (Output Language) — also N/A if output is English-only

**Execution strategy:**
- **Projects with >10 source files:** launch parallel agents per area cluster to avoid context saturation. Suggested split: agent 1 (areas 1-4: quality, architecture, duplication, tests), agent 2 (areas 5-8: security, performance, errors, defensive), agent 3 (areas 9-13: readability, config, devops, observability, deps), agent 4 (areas 14-17: concurrency, data integrity, bloat, quality feedback loop), agent 5 (areas 18-24: LLM areas, if applicable). Each agent gets the full codebase context, its area checklist subset from `references/review-areas.md`, and returns findings in the standard `| # | Area | Severity | Location | Problem | Recommendation |` format.
- **Area 17 agent specifically:** must run quality scripts (if they exist) and report actual metrics (branch coverage %, mutation score %), not just verify config presence.
- **Smaller projects (<10 source files):** review sequentially — agent overhead exceeds benefit.

**Merging agent results:** After all agents complete, collect their findings and:
1. Deduplicate by location — if two agents flagged the same file:line from different area perspectives, merge into one finding with both areas noted.
2. Sort all findings by severity (critical → medium → low).
3. Assemble into the report format below.

---

## V4 REVIEW INGRESS — FINALIZED REPORT → DETACHED RECEIPT

The Markdown report and its V4 source evidence are deliberately separate. A
filename, report version, branch, path, or header is never planning authority.
The authority after a successful ingress is the immutable `review_ingested`
graph event and its detached CLI receipt.

1. **Capture and verify one source snapshot.** Use the identity and snapshot
   prepared above, for example:

   ```text
   python3 references/lineage-v4.py snapshot --root . \
     --repo-id <repo_id> --repo-key <repo_key> --component <component> \
     --output .review-lineage/pending/<artifact_id>.snapshot.json \
     --exclude docs/audits
   ```

   Include `--exclude docs/audits` only when that directory is explicitly
   generated, non-source report output. The manifest records the exclusion.
   Never use it to hide audited source; in that case capture the final
   in-scope tree instead. A changed or unavailable snapshot means this report
   is non-plannable — do not silently resnapshot a different tree after the
   findings have been written.

2. **Project each finding before rendering the table.** Every actionable code
   finding gets a producer-local key and a normalized projection. The rendered
   `#` column, its sort order, report version, timestamp, branch, and line
   number alone are not stable identities. Normalize semantic fields (case and
   whitespace), use sorted repository-relative locations without volatile
   host paths, and include the canonical review area plus the problem class.
   Compute:

   ```text
   fingerprint = lineage.ingress.review_case_fingerprint(
       "extended-code-review",
       {"kind": "code-finding", "area": <canonical-area-number>,
        "locations": <sorted-normalized-locations>, "problem": <normalized-problem>}
   )
   producer_key = "CR-A{area:02d}-{first-12-hex-of-fingerprint}"
   ```

   The same finding described in Details, Quick Wins, or Technical Debt keeps
   one `CR-...` key; do not create extra cases for those repeated prose
   sections. Merge duplicate projections before ingress. If a relationship to
   an existing but differently fingerprinted case is genuinely intended, name
   the exact prior case only through an explicit guided/human choice. Never
   guess, silently deduplicate, or collapse an ambiguous match.

3. **Finalize once.** Render a complete report with the static V4 header below
   and atomically write its final bytes to
   `docs/audits/code-review-report-v{N}.md`. Do not edit it again to insert a
   digest, frontier, or case IDs. This avoids a self-referential digest.

4. **Call the common ingress, not hand-authored events.** Create a request JSON
   with `project_id`, `project_key`, `repo_id`, `repo_key`, the new
   `review_run_id`, `artifact_id`, a portable immutable `document_ref`, every
   `{producer_key, fingerprint, title}` finding, and the exact
   `expected_graph_heads` captured above. `document_ref` may use the snapshot
   digest, for example
   `repo:<repo_key>@<snapshot_digest>:docs/audits/code-review-report-v{N}.md`.
   Then run:

   ```text
   python3 references/lineage-v4.py ingest-review --root . \
     --snapshot .review-lineage/pending/<artifact_id>.snapshot.json \
     --request .review-lineage/pending/<artifact_id>.review-ingress.json \
     --artifact-file docs/audits/code-review-report-v{N}.md
   python3 references/lineage-v4.py lint --root .
   ```

   This invokes `lineage.ingress.ingest_review(...)`, which binds the raw
   final report bytes, source snapshot, review run, artifact, cases, relations,
   and observations in one ingress event. Do not initialize a graph or append
   a partial event by hand.

5. **Keep the receipt detached and authoritative.** On `complete`, retain the
   CLI JSON result: `review_run_id`, `artifact_id`, `artifact_digest`,
   `source_ref_set`, `event_id`, `event_digest`, `graph_heads`, and
   `case_mapping`. Its mapping is the required retrieval table:

   | Producer key | Canonical case | Observation | Match |
   |---|---|---|---|
   | `CR-...` | `case_...` | `obs_...` | new / exact / related / regression |

   The operator may persist that CLI JSON under the already-excluded
   `.review-lineage/receipts/` directory for convenience, but the immutable
   graph event ID/digest — not the sidecar copy — is authority. Announce this
   report as a planning source only when ingress and postflight lint are both
   `complete`.

6. **Fail closed but keep the human report useful.** If source identity,
   snapshot, exact frontier, or external evidence is unavailable, treat the
   result as `source-unavailable` / **non-plannable**. Conceptually this is
   `source_available=false`: it appends no event, run, artifact, case, or
   observation. Do not force the CLI (which requires a snapshot), invent a
   repository ref, use `latest`, or treat an `artifact://` retrieval handle as
   identity. If ingress/lint returns `ambiguous`, `stale`, `unavailable`, or
   `invalid`, preserve the final report and detached failure result, label it
   non-plannable, and resolve the stated condition before a new review; do not
   retry against a different head under the old findings.

7. **Re-reviews add evidence; they never close it.** A rerun creates a new
   report, run, artifact, and observations while retaining prior evidence. If
   an earlier issue is absent, say only “not observed at this precise source
   ref”; do not call it fixed/resolved, delete its history, or emit
   `verified_resolved`. Only a valid `impl-verify` flow may make that case
   transition.

---

## RESULTS OUTPUT PROCEDURE

1. Create `docs/audits/` if it does not exist.
2. Build the complete report, including its static V4 source header, then
   atomically save its final bytes to `docs/audits/code-review-report-v{N}.md`.
3. Execute the detached V4 ingress procedure above before calling the report a
   planning source. Never rewrite the Markdown after hashing.
4. Display the full report and its detached receipt status to the user. If
   ingress is not complete, display it as `source-unavailable` / non-plannable.
5. Provide the report path and, only on a complete ingress, the exact artifact,
   run, case mapping, graph heads, and event digest from the receipt.

---

## RESPONSE FORMAT

```
# Code Review — Full Audit v{N}

## Audit Metadata
- **Date:** YYYY-MM-DD HH:MM:SS
- **Branch:** {branch name}
- **Commit:** {SHA} — {message}
- **Reviewer:** Claude (extended-code-review skill)
- **Toolkit version:** {version from version.txt}

## V4 source lineage (detached ingress receipt)
- **Planned review run / artifact IDs:** `{review_run_id}` / `{artifact_id}`
- **Status at report finalization:** pending detached ingress
- **Authority after ingress:** only the `review_ingested` graph event and its detached receipt bind the final content digest, canonical ref set, graph frontier, and producer-key → case/observation mapping.
- **Immutability rule:** never amend this Markdown after hashing to copy those values into it.

[If trustworthy source identity or a verified snapshot is unavailable, replace
this block with `Status: source-unavailable — non-plannable`; allocate no fake
V4 run/artifact/ref/case identity and do not call ingress.]

## Summary

3-5 sentences: what is good, what needs immediate attention, overall maturity assessment.

## Findings (sorted by severity)

| # | Area | Severity | Location | Problem | Recommendation |
|---|------|----------|----------|---------|----------------|
| 1 | ...  | ❌ crit. | file:line | ...    | ...            |
| 2 | ...  | ⚠️ med.  | file:line | ...    | ...            |
| 3 | ...  | 💡 low   | file:line | ...    | ...            |

## Details per Area

### 1. Code Quality & Clean Code — ✅/⚠️/❌
[details...]

### 2. Architecture & Design — ✅/⚠️/❌
[details...]

[...etc. for every area that has findings...]

## Quick Wins
3-5 changes to implement immediately with high impact.

## Strategic Recommendations
Larger changes requiring planning (refactor, migration, new tools).

## Technical Debt
Things that are not urgent now but will hurt in 3-6 months.

## Audit Statistics
- Files analyzed: N
- Findings: X critical, Y medium, Z low
- Areas ✅: [list]
- Areas ⚠️: [list]
- Areas ❌: [list]

## Suggested CLAUDE.md Updates
[Follow `references/suggested-updates-template.md` (relative to this skill) for shared sub-sections (Known Issues Updates, PI Additions, Tool & Workflow References). Add these audit-specific sub-sections:]

### Audit Baseline
- Maturity: {MVP / growing / production / mature}
- Findings: {X critical, Y medium, Z low}
- Areas OK / needing attention

### Pattern Gaps to Document
[Findings stemming from UNDOCUMENTED conventions — what Key Conventions should specify.]

### Architecture Clarifications
[If audit found architectural confusion — what to clarify in Architecture section.]

[Omit this section entirely if no updates are needed.]

## Suggested Memory Updates
[Follow `references/suggested-updates-template.md` (relative to this skill) for format and scope. Only user/feedback observations from this audit.]

[Omit this section entirely if nothing personal/feedback-worthy was discovered.]
```

---

## POST-REPORT: APPLY CLAUDE.md UPDATES

**Follow the procedure in `references/post-report-apply.md` (relative to this skill).** This review may add or annotate Known Issues, but it must never remove, mark `RESOLVED`, or call a case fixed. A later review may say “not observed at this precise source ref” while retaining prior evidence; only an exact valid `impl-verify` event may set `verified_resolved` and authorize lifecycle cleanup.

---

## TIPS FOR THE REVIEWER

- **Be specific** — "file X, line Y, change Z to W". Not "consider improving error handling".
- **Prioritize** — not everything is critical. Focus on what actually hurts.
- **Pragmatism** — a 20-line util doesn't need a Strategy pattern. Match requirements to project size.
- **Don't repeat** — same problem in 10 places? Mention once with a list of locations.
- **Acknowledge good things** — a review is not a list of complaints.

## NEXT STEP

If detached ingress and postflight lint are `complete`, suggest `/impl-guide` in a **new session** with the exact source artifact ID, digest, producing review run, source ref set, case IDs, and graph frontier from the receipt — never only this path. Otherwise the report is useful but non-plannable; resolve its explicit V4 block or run a fresh review before planning. If CLAUDE.md updates are suggested above, apply them via `/session-wrap-up` at the end of this session, or manually before the next session.
