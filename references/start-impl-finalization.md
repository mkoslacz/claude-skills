## PROGRESS TRACKING

After completing each card (or merged group), print:

```
IMPL-3 + IMPL-7 (merged — same root cause): Add input validation ✅
  Root cause: no shared validation layer — each endpoint validated ad-hoc or not at all
  Fix: extracted src/middleware/validate.ts, created src/schemas/shared.ts, migrated 5 endpoints
  DoD: 3/3 met (IMPL-3), 2/2 met (IMPL-7)
  Tests: 4 new, all passing
  Files: src/middleware/validate.ts (new), src/schemas/shared.ts (new), 5 endpoint files
  Warning: same ad-hoc date parsing in 2 places (src/utils/date.ts, src/api/reports.ts)

Progress: 5/7 done | Round 1: 5/5 | Round 2: 0/2
✅ IMPL-1, IMPL-2, IMPL-4, IMPL-3+7
⏳ IMPL-5, IMPL-6
```

Status symbols:
- ✅ implemented, tests pass — **not verified, merged, deployed, or live-verified unless a distinct graph event proves that state**
- 🔄 in progress
- ⏳ waiting
- ❌ failed
- ⏸️ paused by user

## AFTER ALL CARDS

### The recorded Git ref follows the last in-scope write

**The clean-tree Git commit a run records must follow every in-scope write the
run makes.** `lineage/git_head.py` derives `head` from `git rev-parse HEAD`,
`tree` from `HEAD^{tree}`, and refuses a nonempty `git status --porcelain`; a
later write leaves the recorded ref describing a tree that does not contain it.

The lean root has no file-walking manifest or per-run exclusion union. Complete
every source-tree write that belongs in the round's result, commit it, and
derive `result_ref_set` only from that clean checkout. A sidecar ledger append
does not make the source tree dirty and is not an excuse to register uncommitted
report bytes. The artifact-specific lifecycle still follows
`### Artifact finalization order` in
`references/lineage-v4-artifacts.md`.

**The last round is ordered: merge → apply cross-file deferrals → final check →
update CLAUDE.md → version bump and changelog → complete every remaining
in-scope write → round commit → derive the clean result ref → perform the
artifact-finalization order.** A version change remains subject to the explicit
user decision in `### Version bump (if versioning policy exists)`.

### Final check

This is the **full tier** run — all tests including integration and e2e, plus every gate the step-6 quality tier line names. At tier 1 that is the test suite and nothing else, and that is a complete final check rather than a degraded one.

1. Run the full test suite (unit + integration + e2e). **Capture it the same way
   the baseline was captured** — step 6 of `### Read the plan and establish a
   baseline` states the rule, the destination and the retention, and it is the
   same suite under the same load, so an unreproducible failure here is exactly
   as unidentifiable from a summary line.
2. Run the linter on the entire project, where the tier line names one.
3. Compare test count: baseline vs final — the baseline capture is still on disk
   at this point, and the retention rule is what keeps it there until the report
   is written.
4. Verify no regressions — if tests that passed before now fail, fix them.
5. Run coverage and mutation on all files changed during this implementation round, for whichever of the two the tier line names. Record those summary metrics (branch coverage %, mutation score %) for the implementation report, and `N/A` for a gate this project does not have.

### Update CLAUDE.md (mandatory)

Update CLAUDE.md with what this implementation round produced. This is NOT optional — every implementation round changes the project in ways the next session must know about. Specifically:

- **Architecture** — new layers, middleware, shared mechanisms
- **Key Conventions** — new patterns that all future code should follow (e.g., "all input validation goes through src/middleware/validate.ts")
- **Module Template** — if the module pattern changed
- **Project Intelligence / Gotchas** — anything non-obvious about the new code
- **Root causes found** — if multiple cards shared a root cause, document the problem and fix pattern in Project Intelligence > Gotchas (e.g., "No shared validation layer existed — created src/middleware/validate.ts. All endpoint validation goes through it.")
- **Patterns extracted** — shared mechanisms (3+ occurrence rule) go in Key Conventions so future code uses them instead of reimplementing
- **Known Issues & Tech Debt** — close the loop:
  - **Keep** items addressed by implemented cards active/unverified; remove an
    item only after an exact `impl-verify` graph event records
    `verified_resolved`
  - **Add** 2-occurrence patterns not yet extracted (warnings) as low priority
  - **Add** failed cards (❌) as new issues if they represent real problems that need future attention

This prevents the next session from bypassing your shared mechanisms and going back to ad-hoc patterns.

### Version bump (if versioning policy exists)

Check CLAUDE.md for a Versioning section. If the project has a versioning policy:

1. **Assess the scope** of changes in this implementation round:
   - Breaking API/behavior changes → major bump
   - New features / significant additions → minor bump
   - Bug fixes / refactors only → patch bump
2. **Ask the user**: "This implementation round included {scope summary}. Bump version from {current} to {proposed}? (yes / different version / skip)"
3. If approved — bump the version in the manifest, update the display source if separate.
4. **Update CHANGELOG.md.** Read existing `CHANGELOG.md` (or create it if missing — use [Keep a Changelog](https://keepachangelog.com/) header). Add a new entry `## [{version}] - {YYYY-MM-DD}` with implemented changes categorized as Added / Changed / Fixed based on card nature. Derive entries from completed cards — reference card IDs or summarize the change. Only include completed cards (not failed/skipped). Include `CHANGELOG.md` in the bump commit.
5. Commit: `chore: bump version to {new version} [post-impl]`
6. If skipped — do not touch the changelog. Note in the implementation report that version was not bumped.

### Collect the process findings before you finalize

**Do this while the report is still editable — which is before it exists.**
`register-artifact` digests the finished file, so the report is immutable the
moment it is bound, and an observation arriving afterwards needs a whole
superseding artifact to reach anyone. That is not hypothetical: it is the route
the previous round of this toolkit actually had to take.

Collect from the run's first tool call, not by remembering at the end. A run is
the only observer of its own execution, and what is worth capturing is what cost
something at the time:

- **A stated convention that could not be reproduced** — a documented digest,
  command or format whose own definition does not produce the value it publishes.
- **A card that named one site and had two** — `### Step 2: Find all occurrences`
  found more than the card did.
- **A skill instruction whose check answers the wrong question** — it runs, it
  passes, and it was never evidence for the claim it sits under.
- **An agent that ended with nothing recoverable** — a crash, a stall, a worktree
  loss. Record what was lost, not only that something was.
- **A fix that introduced a second defect**, including one this run's own tests
  caught.
- **Anything this run had to invent** because no skill or contract stated it.

Then write each one as a row in this report's `## Findings` table, under the four
columns `**Producer keys and fingerprints**` pins in `## Partial-bootstrap
ingress` (`references/lineage-v4-ingress.md`). That table is the only part of this report
a later `ingest-findings` can read, so a process finding written into
`## Warnings`, `## Deviations from plan` or the summary reaches no case and is
lost at the same moment the bytes are bound. Rows there become cases like any
other finding, and `/impl-guide` can plan them.

**This run admits that table itself**, immediately after registering the report,
so a finding it observed does not wait for someone to remember — which is how
five of them once spent a day on the graph in no form:

```bash
python3 references/lineage-v4.py ingest-findings --root . \
  --request findings-request.json --artifact-file <the report just registered>
```

The request carries `project_id`, `project_key`, the `artifact_id` and
`artifact_digest` just registered, this run's `run_id`, `producer: start-impl`,
and `expected_graph_heads` — and **no `findings` key**. The rows come out of the
registered bytes through the same parser `lint`'s unadmitted-findings detector
uses, so nothing is transcribed and no fingerprint is composed by hand
(`### Reading the rows out of the registered document`,
`references/lineage-v4-ingress.md`). A report with no findings returns
`FINDINGS_DOCUMENT_HAS_NO_ROWS` and opens nothing; re-running returns
`FINDINGS_ALREADY_ADMITTED` and appends nothing. A row that continues another
producer's case is the one shape derivation cannot express — admit that one with
an explicit `findings` list naming its `related_case_ids`. This opens cases and
closes none: a case opened here has no attempt, and this skill may not verify.

Collecting writes no file, so this step sits outside `### The recorded Git ref
follows the last in-scope write` and does not move in the ordering that section
fixes. It has one deadline and it is the finalization below.

**This deadline and `### Artifact finalization order` do not contradict each
other, and this is the reconciliation.** That order ends `… → lint`, so its last
step runs after this report's bytes are bound and nothing it surfaces can reach
its `## Findings` table. Deliberate: it confirms the append that just happened,
while this step collects what the run observed **while executing** — every
category above is available long before the report exists. A defect only `lint`
can surface belongs to the next artifact with a findings table, which
`### Artifact finalization order` (`references/lineage-v4-artifacts.md`) names
and which this run must say out loud rather than let drop. And the postflight
`lint` is not in that position for this skill at all: `start-impl` runs it per
round, before that round's `integration_recorded`, so its result is already in
hand while this report is still editable
(`### Implementation report and lineage postflight`).

Measured on this toolkit's own run: eighteen such observations by the time this
section was written, each one something the run worked around rather than
something a reviewer could have found in the diff.

### Implementation report and lineage postflight

Before writing the report, collect the source-guide reference, actual change
commit(s), commands and outcomes used for verification, and the explicit
merge/push/deploy boundary. Do not infer a live result from a passing test or a
commit. If a ref is not immutable yet, say `worktree/uncommitted` rather than
inventing a SHA.

Create a new immutable report artifact on every run:
`docs/impl-guides/{subject-slug}-{artifact_id}.md`, following
`### Artifact document names` in `references/lineage-v4-artifacts.md` (relative to this
skill) — three words at most, naming what the run was about, never composed out
of the guide's filename. Do not overwrite the prior report. Follow
`### Artifact finalization order` in
`references/lineage-v4-artifacts.md` (relative to this skill), which is:

lint complete → finalize the bytes → commit the document source revision → verify document_ref_set and bytes at that commit → publish the same-invocation sidecar run + artifact binding + pipeline_settlement → append dependent lifecycle events only where the flow requires them → lint

Here the run is an implementation `run_recorded` record, the artifact is the
finished report bound to exact bytes at its committed portable `document_ref`,
and `pipeline_settlement` records the writer's own source commit in that same
sidecar invocation. The semantic `ref_set` remains the code state the run
implemented; `document_ref_set` is the distinct revision containing the report.
Write the whole summary before the source commit, never after it: the digest
covers immutable bytes another checkout can resolve. Do not substitute a
generic append, direct Git-ref write, `HEAD`, or an attemptless
`manual_hotfix` for this settlement.

**The order's last step is `lint`, and it is read-only.** `start-impl` runs it
per round, before that round's `integration_recorded`, so its result is already
in hand while this report is still editable — see step 10 of
`**After merging all agents in a round:**`. Record what it returned there.

The checks that close a `start-impl` run are the read-only pair that works at
any frontier: `lint`, and `project-cases` for the cases this run touched. Report
those as the postflight.

A passing linter proves graph integrity only; it does not make the attempt
verified or released.

```markdown
# Lineage
- **Project:** {project_id} / {project_key}
- **Guide:** {guide_artifact_id}; guide cases {guide_case_ids}; outstanding {outstanding_case_ids}
- **Graph frontier:** {event_id and digest}
- **Document binding:** {document_ref}; semantic {ref_set}; document bytes at {document_ref_set}
- **Pipeline settlement:** {event_id and digest}; source {document_ref_set}; or `none` with reason for a legacy pre-cutover artifact
- **Attempts:** one entry per attempt, in the order they were opened:
  - **Attempt:** {attempt_id}; attempt cases {case_ids}; hypothesis {hypothesis_id} ({hypothesis_digest}); {root cause {root_cause_digest} for an all-defect attempt | approach {approach_digest} for an all-capability attempt}
    **Base / expected / result refs:** {exact ref sets}
    **Work state:** {implemented | blocked | abandoned}; **integration state:** {candidate | merged | cherry-picked | ...}
    **Route change:** {the `ROUTE CHANGE from the recorded hypothesis:` clause of this attempt's last progress evidence, verbatim} | none
  - [... one such entry per attempt, including the deferral attempt if the round opened one]
- **Integrations:** one entry per `integration_recorded` that bound an attempt, in the order they were appended:
  - **Integration:** {event_id}; operation {merge | cherry_pick | rebase | revert | rollback | override}
    **Heads:** {expected_head_set} → {result_ref_set}
    **Attempts bound:** {attempt_ids}; **cases:** {case_ids} — the exact union of those attempts' scopes
    **Progress evidence:** {attempt_source_ref_sets} — each entry binds one attempt's result ref set and progress evidence digest
  - [... one such entry per integration, or `none` with reason if this run appended none]
- **External movement records:** one entry per explicitly confirmed attemptless `manual_hotfix` this run appended, or `none`:
  - **Movement:** {event_id}; **heads:** {expected_head_set} → {result_ref_set}; `attempt_ids` and `case_ids` both empty
    **Reason:** {external change that moved the code}; the event ID and result ref set above are the record.
  - [... one such entry per movement record]
- **Evidence/release boundary:** unverified; {not merged / merged but not deployed / not deployed}; never infer live state.
```

**The attempt list has one entry per attempt and never a merged one for the
round** (`#### The unit of an attempt`). Work state, integration state, the ref
triple and its hypothesis plus kind-specific strategy digest are attempt-level
in `lineage/model.py`, so a single run-level value would be a claim no event
carries — a round whose attempts ended differently prints different values and
says so.

**The route-change line is a reprint, not a summary.** A v1 graph stores the
literal evidence sentence beside its bound digest; historical markerless
progress stores only its digest, so this line is the only surviving text for
legacy evidence. Keep the slot when the answer is `none`, for the same reason
the movement list keeps its own: it distinguishes an attempt that shipped its
recorded strategy from one that forgot to say. What the
clause must contain, and why a route change never opens a second attempt, is
step 9 of `**After merging all agents in a round:**`.

**The integration list has one entry per event and records the event ID plus its
expected and result ref sets.** One integration binds several attempts, so that
record is neither attempt-level nor run-level. The progress-evidence entries
stay with the integration that consumes them, so a multi-round run does not
improvise one global proof. Measured on this toolkit's own run: eight attempts,
three integrations and four code heads reported under one label, as `Round 1 —
… Rounds 2–3 — …`.

**An external movement record gets its own list, not a row in the integration one.** Both
are `integration_recorded` events, but an attemptless `manual_hotfix` asserts no
repair — empty `attempt_ids`, empty `case_ids`, nothing bound — and printing it
among integrations that did bind attempts is the substitution
`### Out-of-pipeline code movement` (`references/lineage-v4.md`) exists to
prevent. Keep the slot when the answer is `none`: it is what distinguishes a run
that moved no code from a run that forgot to say.

### The Files changed column is derived from the diff, not from card scope

**Compute the `## Results` table's Files changed column from a real `git diff`,
never from what each card's own Scope section claims.** For worker-attributed
rows, the accepted `workstream_handoff.py` `file_attribution` matrix is the
only report input: the gate obtains its `changed_files` from the protected
committed Git diff (`git diff --no-ext-diff --name-only -z --no-renames`) and
reconciles that raw list against the card-level ownership which the compiler
bound into the worker brief. A report author does not supply a second file list.

For a round result, derive the committed source range from the recorded ref
sets. The `head` in each ref set is `git:<full SHA>`; the SHA after `git:` is a
Git revision, so `{base_sha}` and `{result_sha}` can be passed directly to `git
diff`. Read them from the result-set heads after removing the `git:` prefix.
Then run `git diff {base_sha}..{result_sha} --name-only -- .`. After cutover,
sidecar transactions do not appear in this source-tree diff. A file in the
committed `{base_sha}..{result_sha}` range is still a file the diff finds; leave
it in rather than special-casing it out.

The matrix has one `card_rows` entry for every selected card, including an empty
list when that card touched no committed file; `shared_files` names files
matching more than one card; and `unclaimed_files` retains every changed path
which matches no card **only after the gate has proved it lies inside the
workstream ownership**. More specifically, a file the diff contains that no
card's own Scope claims still appears in the table; it never makes an outside-workstream path
acceptable. `approved_restoration_files` is the separate, exact Git-path list
of already-validated minimal build/import restorations outside that ownership;
it is never folded into `unclaimed_files`. `excluded_graph_bookkeeping_files`
may contain only `.review-lineage` paths. Renames are represented by their old
and new paths because the Git derivation deliberately uses `--no-renames`;
deletions remain paths in the same matrix. Reprint these values rather than
collapsing them into a narrative claim.

**A file in `unclaimed_files` still appears in the report.** Put it in the Files
changed column of a row attributed `(round — no card claims this)` rather than
silently dropped, and in `Files changed by the round, claimed by no card`; do
not silently assign it to a nearby card. That gap is the signal for a sanctioned
cross-file edit (`Ownership collision:`, `#### Cross-file work an agent could
not apply`) or a scope omission.

**A file in `approved_restoration_files` is not a `(round — no card claims
this)` row.** Reprint it in the workstream's `Ownership collision:` record and
in `## Deviations from plan` with the validated minimal build/import edit and
the failure it restored. It stays visible precisely because it is outside the
worker's ordinary ownership, not because a nearby card acquired it.

### Record-required evidence is byte-preserved final-report input

For every row in the accepted handoff's `record_evidence`, copy the exact
`fenced_output` string into a `## Record-required evidence` section of the
implementation artifact. The compiler-bound card/key pair is the final report's
index; do not paraphrase, normalize whitespace, merge two records, or turn a
negative scan into a conclusion. A report with a checked record-required DoD
but without its corresponding accepted fenced block is incomplete and must not
be finalized.

Save the report body as:

```markdown
# Implementation Report — {guide name}

## Semantic retrieval
- **Semantic summary:** {one dense sentence: what changed, why, strongest verification evidence, and the merge/push/deploy boundary}
- **Delivery state:** {implemented | partial | blocked}. Do not call this report `verified`, `merged`, or `deployed` unless that distinct evidence is independently established; normally the fresh verification result belongs to `impl-verify`.
- **Provenance:** guide `{path}@{ref or worktree}`; changes `{commit(s) or worktree}`; verification `{exact commands and outcomes}`.
- **Live/deployment boundary:** {not merged / merged but not pushed / not deployed / live URL and proof}
- **Retrieval terms:** {3–8 meaningful phrases: system, change/card, outcome, decision/boundary, evidence term; never filenames or generic tags}

## Summary
- **Source guide:** {path}
- **Source report:** {path}
- **Toolkit version:** {version from version.txt}
- **Baseline tests:** {count before}
- **Final tests:** {count after} ({+N new})
- **Branch coverage (changed files):** {X%} (or N/A if no quality scripts)
- **Mutation score (changed files):** {X%} (or N/A if no quality scripts)
- **Total cards:** N | ✅ N | ❌ N | ⏸️ N
- **Cards merged (shared root cause):** {list of merged groups}

## Results

| IMPL | Title | Status | Root cause | Fix level | Files changed | New tests | Notes |
|------|-------|--------|------------|-----------|---------------|-----------|-------|

Fix level: inline (1 occ.) | inline+warning (2 occ.) | shared mechanism (3+ occ.)

**Files changed by the round, claimed by no card:** {list of paths, or `none`}

## Record-required evidence
[Exact `fenced_output` blocks from accepted workstream handoffs, one per
compiler-bound `IMPL-N/record_key`, byte-preserved; or `none` when the guide
compiled no record-required items.]

## Architectural changes
[Shared mechanisms introduced, patterns extracted, layers added/changed — with rationale]

## Warnings
[2-occurrence patterns that didn't trigger refactor yet — watch for growth]

## CLAUDE.md Changes Made
[What was updated in CLAUDE.md as part of the mandatory post-implementation update — sections modified, patterns added, conventions documented]

## Deviations from plan
[Cards where implementation differed from the guide — what and why]

## Failed / skipped cards
[Cards that couldn't be implemented — what and why]

## Findings

| # | Type | Severity | Location | Problem | Recommendation |
|---|------|----------|----------|---------|----------------|
| 1 | Process defect | medium | {file:line} | {what this run had to work around} | {what would remove it} |

## Suggested Memory Updates
[Follow `references/suggested-updates-template.md` (relative to this skill) for format and scope. Focus on implementation preferences and anti-patterns observed.]

[Omit this section if nothing personal was discovered.]

## Continuation facts
{guide/attempt/case/ref/frontier; quality evidence, blockers, and delivery state}
```

The `## Semantic retrieval` block is not a second report: it is the compact
index entry for the artifact itself. Keep every claim traceable to the Results
table, command output, or exact ref below.

Every finding this run wants to reach the graph belongs in `## Findings` and
nowhere else. Carrying a finding forward means writing it as a row there, under
the columns `**Producer keys and fingerprints**` pins in
`## Partial-bootstrap ingress` (`references/lineage-v4-ingress.md`); prose carries
nothing and a paraphrase opens a different case. `## Warnings`,
`## Deviations from plan` and `## Continuation facts` state no finding of their
own.

Every workstream report's `Ownership collision:` line — the file it does not
own, the minimal edit it applied, and the failure that made reporting without
editing impossible (`#### Cross-file work an agent could not apply`) — must
reach this report's `## Deviations from plan`, one bullet per collision naming
the same file and edit. The workstream report is discarded once its commit is
picked; `## Deviations from plan` is the artifact the graph binds, and it is
the only place a reader of the finished run can see that the edit happened at
all.

### Summary to user

`Cards: X/Y (✅ X, ❌ N, ⏸️ N); tests: N (+M); report:
docs/impl-guides/{subject-slug}-{artifact_id}.md; delivery:
{implemented | partial | blocked}.`
