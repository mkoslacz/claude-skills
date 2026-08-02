## BEFORE YOU START

### Lineage preflight — mandatory for every continued flow

Read `references/lineage-v4.md` (relative to this skill). This is the shared
anti-loop contract, not optional metadata, and all of it happens before reading
or changing code.

Run its **routing preflight** (`## Routing preflight`) first: on a missing base
the default is to bootstrap from here, out of what this invocation already has.
Resolve the guide's source report from its metadata; when that report exists and
is not yet in the graph, ingest it and register the guide (`### Partial start
from what the invocation has`), then open the attempt. Commission a new review
only when no report exists anywhere, and scope it to the area the guide
touches.

Resolve storage before resolving graph state. For a cut-over graph, explicitly
fetch/import the sidecar transaction namespace and validate its cutover marker
and imported bytes; for a pre-cutover graph, use only the complete readable
legacy source. A missing marker, partial import, unreadable transaction, or
ambiguous choice between the two stores is **BLOCKED**. Do not recover by
copying event files, writing Git refs, or treating the checkout's ordinary
branch refs as a ledger transport.

For a post-cutover guide or source artifact, resolve its finalized document
through the registered `document_ref_set` as well as its ID, digest, producing
run, and semantic `ref_set`. The document revision proves the immutable bytes;
the semantic ref set proves the code context. Neither may be replaced with a
path lookup, `HEAD`, or the other field.

Everything below governs a **continuation**: a run that claims an existing
guide, case, and attempt. A graphless root run is a different mode, not a
failed continuation — see `### Graphless root run` below.

#### The unit of an attempt

**An attempt is one coherent repair strategy — in practice one workstream.** Not
one per run, and not one per card. A run opens as many attempts as the round has
repair strategies, so everything in this preflight is **per attempt**: the IDs in
step 1, the graph-state read in step 2, the `attempt_started` append in step 4, the
progress append in step 5, and one entry each in the implementation report's
Lineage block.

`references/lineage-v4-artifacts.md` > `## Attempts, integration, and
verification` owns this definition and the exact bytes each attempt's
hypothesis, strategy, and evidence digests cover. Read the digest inputs there
and reproduce none of them here.

**The guide supplies the attempt statements; this skill does not author them.**
A guide written to `impl-guide/SKILL.md` > `## ATTEMPT GROUP HEADER FORMAT`
prints the `attempt_id`, hypothesis digest and statement, plus exactly one
kind-specific strategy digest and statement — Root cause for an all-defect
attempt or Approach for an all-capability attempt. Those are the values
`attempt_started` carries. Author an attempt header only where the round opens
an attempt the guide did not plan — a deferral attempt, or a retry whose changed
hypothesis is the whole point — and compute its hypothesis and applicable
strategy with the contract's digest inputs, never with a convention invented
here. Where an older guide published digests under a superseded convention, keep
using its published values for every attempt of that guide: one guide's attempts
must stay comparable to each other, and mixing conventions inside a run is the
defect, not the fix.

Neither of the other two units survives contact with the code:

- **One attempt for the whole run.** `attempt_progressed` carries a single
  `work_state` and `evidence_state` for the attempt and writes that state onto
  every case in its scope (`lineage/model.py`). One card ending `blocked`
  therefore marks every case in the run blocked, and `attempt_started` then
  refuses the next attempt that repeats the same `hypothesis_digest` **and**
  strategy digest (`root_cause_digest` for an all-defect attempt or
  `approach_digest` for an all-capability attempt) over any of those cases —
  `BLIND_RETRY_REQUIRES_NEW_HYPOTHESIS`. One failing card burns the hypothesis
  for every card that worked. Narrowing the retry's `case_ids` does not clear it:
  the case set is deliberately not digested.
- **One attempt per card.** The hypothesis and strategy digest describe a
  strategy, so a per-card hypothesis is a value no attempt can use. Cards that
  share a root cause or capability delivery approach belong in one attempt with
  all of their cases in its `case_ids`.

1. Require an exact `project_id` / `project_key`, `guide_artifact_id`, guide
   content digest, producing `guide_run_id`, selected duplicate-free `case_ids`,
   `attempt_id`, immutable `expected_head_set`, and `expected_graph_heads`.
   Collect these once **per attempt** (`#### The unit of an attempt`), not once
   per run: `case_ids` and `attempt_id` are that attempt's own. The
   selected cases may be a nonempty subset of the guide's immutable case scope;
   record the guide's declared case IDs and the scoped `project-cases` output
   rather than silently treating the subset as the whole guide. The guide path
   is a locator; IDs and refs are authority.
2. There is no separate lifecycle preflight command: every rule a preflight
   layer once enforced is enforced at apply time by the projection handlers, so
   a bad frontier, scope or guide is refused by the append itself. The storage
   resolver above is still mandatory before that read. Read the graph's state
   with `flow: start-impl` in mind — `mode: create` or `mode: resume` — then run
   the shared `lint`. Continue only on `complete`.
3. `ambiguous`, `stale`, `unavailable`, or `invalid` means **BLOCKED**. Do not
   substitute a newer guide, use `HEAD`, or choose an attempt from a directory
   listing. Reconcile the graph/head conflict or ask for the missing immutable
   reference first.
   One stale result has a possible recovery route instead of an automatic
   continuation: `STALE_CODE_HEAD` on a ref-set field, with exactly one graph
   head, requires proof that the code moved **outside** the pipeline and an
   explicit confirmation before `manual_hotfix` can record it via
   `### Out-of-pipeline code movement` in `references/lineage-v4.md`. A reader
   must never auto-carry an `observed` checkout head. A same-invocation document
   commit uses its bounded `pipeline_settlement` during finalization, not this
   external route. Every other stale stays BLOCKED.
   If the resolver or linter returns `ROOT_BOOTSTRAPPED_FROM_PARTIAL_SOURCE`,
   surface it in one line with its source kind and recommend a full review: the
   root was admitted from material narrower than a review of the code, so debt
   nobody wrote into a findings table has no case on this graph.
4. For `mode: create`: append **one `attempt_started` per attempt** (`#### The
   unit of an attempt`) through the generic writer:

   ```text
   python3 references/lineage-v4.py append --root . \
     --event /absolute/path/to/attempt-started.json \
     --expect evt_exact_frontier
   ```

   The event envelope names `event_type: "attempt_started"`, the project,
   scope, and exact frontier. Its payload carries `attempt_id`,
   `guide_artifact_id`, selected `case_ids`, `hypothesis_id`,
   `hypothesis_digest`, exactly one of `root_cause_digest` or
   `approach_digest`, `evidence_digest_contract: "attempt-progress/v1"`, and
   equal `base_ref_set`, `head_ref_set`, and `expected_head_set`. `append`
   validates that lifecycle relation against the graph; `worker_brief.py`
   separately compiles the bounded worker payload and opens no event. For
   `mode: resume`, record the appropriate resume/progress event instead. Repeat
   steps 1–3 for each attempt before
   dispatching it: a round with three workstreams appends three
   `attempt_started` events, each with its own hypothesis and kind-specific
   strategy statement. Each attempt binds one explicit hypothesis plus a root
   cause or approach and one exact code head to one or more cases. A retry after
   a failed, flaky, environmental, or inconclusive result needs a changed
   hypothesis or matching strategy statement even when it narrows the case scope
   or starts from a newer code head; a blind repeat is invalid.
5. Every `attempt_progressed` event names one attempt, repeats that attempt's
   exact `case_ids` and includes `work_state`, registered `result_ref_set`,
   canonical `evidence_state`, and immutable `evidence_digest`. Only `unverified`
   is valid for `in_progress` / `implemented`; attempt progress cannot claim
   `verified`. For a v1 attempt it also carries non-empty literal `evidence`,
   and the graph refuses unless the digest is exactly the one formula in
   `references/lineage-v4.md`; do not canonicalize JSON a second time. Missing
   markers identify historical legacy events during replay only.

This skill may set only attempt work state (`implemented`, `blocked`, etc.). It
must never set a case to `verified_resolved`, `accepted-risk`, `deferred`, or
any release state.

### Graphless root run

This is the declined-route exception of `## Routing preflight`, not a co-equal
mode: the default on a missing base is to bootstrap from here and build up.
Enter it only after proposing the specific root review or `/impl-guide` and
having the operator decline, and say in the output that this is where you are.

A graphless root run may read the explicitly named guide and implement its
cards. It produces no attempt, appends no event, and binds no case, and its
result is not verification input — no cases, no closure, not an input to
planning.

Nothing above is weakened. A run that claims a continuation and supplies
partial IDs, a missing `attempt_id`, or any `ambiguous` / `stale` /
`unavailable` / `invalid` graph-check result is still **BLOCKED**; this mode is
for a run that never claimed a continuation, never a downgrade out of a failed
check. Where the repository has a graph but the named guide is graphless,
routing still runs first: `## Routing preflight` sends a request no case
matches back to the review that would observe it. Only once that route is
declined does this become a graphless root run against that guide, leaving the
repository's real cases untouched — state which applies before starting.

### Read the plan and establish a baseline

1. **Read the guide in FULL.** Understand every card, the execution plan, workstream dependencies, and the overall scope.
2. **Read the source report** that the guide was generated from (code review, product review — path is in the guide metadata). You need the original context to understand WHY each finding exists, not just the card's summary.
3. **Read CLAUDE.md.** Understand project conventions, patterns, testing expectations. All code must fit in.
4. **Read memory context** — follow "How to Read Memory" in `references/memory-schema.md` (relative to this skill). Focus on `feedback` memories (implementation preferences, testing expectations).
5. **Read the execution plan.** Know which round you're in, how many agents to launch, which workstreams are parallel, which are blocked.
6. **Run existing tests and detect the quality tier — once, here.** Establish a
   green baseline, record the count, note pre-existing failures. In the same pass
   work out which quality tier this project actually has, following
   `## How to Detect Quality Scripts` in `references/quality-feedback-loop.md`
   (relative to this skill): tier 1 is tests, lint and build; tier 2 adds
   coverage; tier 3 adds mutation. Write the answer once, in this shape, and
   reuse it verbatim in the compiled worker `quality_plan`, `### Step 5: Quality
   feedback loop` and `### Final check`; none of them
   detects anything for itself:

   ```
   Quality tier: {1 | 2 | 3}
     tests:    {exact command, or `none`}
     lint:     {exact command, or `none`}
     coverage: {exact command, or `none`}
     mutation: {exact command, or `none`}
   A gate marked `none` is absent by fact, not by omission: do not install,
   configure or invent one to satisfy a step below.
   ```

   That last sentence is the part that costs something when it is missing. Step 5
   and the final check are both written for a project that has all three gates,
   so an orchestrator that skips this detection either hand-writes the exception
   into every worker brief or gets workers standing up a coverage setup nobody
   asked for. Measured on this toolkit's own repository — no `package.json`,
   `pyproject.toml`, `Makefile`, `.coveragerc` or `pytest.ini`, and one gate,
   `python3 -m unittest discover -s tests -t .` — the exception was written by
   hand into all seven worker briefs of a single round.

   **Capture every baseline run whole, into a file outside the audited tree.**
   Not the summary line: `unittest`'s tail reads `FAILED (errors=1)` and names no
   test, so a run that fails once and never again leaves nothing to investigate.
   Measured at the v5 baseline — one error in the first of seven runs, under load
   from a concurrent `ruff` and `mypy` (106 s against a normal 16 s), green in all
   six later runs including two deliberately put under the same load, and
   unidentifiable afterwards because only the summary had been kept.

   ```bash
   BASELINE_LOG="${TMPDIR:-/tmp}/impl-baseline-$(date +%Y%m%dT%H%M%S)-tests.log"
   {the exact tests command from the tier line} > "$BASELINE_LOG" 2>&1
   echo "exit $? → $BASELINE_LOG"
   ```

   `${TMPDIR:-/tmp}` rather than a path in the repository, for the reason the gate
   commands redirect their caches: source admission requires `git status
   --porcelain` to be clean. That status honors `.gitignore`, but an untracked
   capture without a matching rule dirties the tree and blocks the next admission.
   Write the path into the round's notes — an orchestrator who did not record it
   has the capture and cannot find it.

   **The bound is on how long a capture is kept, not on how much of it is
   written.** Delete the round's captures once the implementation report is
   finalized: they are diagnostic scratch, nothing on the graph references them,
   and they sit outside the tree so they expire with the scratch directory anyway.
   Do not cap the bytes instead. Truncation is the defect this rule exists to fix,
   and a capture is never read whole in the first place — `grep` the failure
   stanzas out of it, which costs the same at 40 KB and at 4 GB.

   **One re-run tells a blocked round from a flake; judgement does not.** Re-run
   the failing gate once, capturing to a second path. Fails again → **stop**: this
   is a blocked round rather than a flake. Report the failure with both capture
   paths and launch no agent. Green → **record and continue**: name the test, both
   paths, and the load the run was under, and carry it as a row in the
   implementation report's `## Findings` table (`### Collect the process findings
   before you finalize`).
7. **Inventory preserved `impl-save/*` tags.** Run `git tag -l "impl-save/*"`.
   Worktree cleanup never removes tags, so each one remains a recovery anchor
   until an operator explicitly decides otherwise. For each tag, read
   `git log -1 --format='%H %ci %s' {tag}` for its date and subject, then ask
   whether its patch **landed**:

   ```bash
   git cherry main {tag}
   ```

   Each line is one commit: `-` means its patch is already on `main`, `+` means
   it is not. Record both facts, retain every tag, and ask the user before any
   deletion. A `+` line is unrecovered work from a crashed run and requires
   recovery rather than cleanup.

   **Do not test this with `git merge-base --is-ancestor {tag} main`.** The merge
   protocol applies work with `git cherry-pick`, which mints a **new commit hash**
   for every commit it replays, so a tagged commit is not an ancestor of `main`
   even when its content merged perfectly. Measured on this toolkit's own run:
   all five surviving tags reported not-an-ancestor and patch-already-on-`main`.
   The ancestry test answers "is this commit on `main`"; the sweep is asking "did
   this work land", and only patch identity answers that. `git cherry` stays
   correct for a tag merged by fast-forward or by a true merge commit too, so it
   replaces the ancestry test here rather than supplementing it. The consequence
   of getting this backwards is not abstract: a tag can protect a commit whose
   patch is already on `main` even though its commit is not an ancestor.

   One residual, worth knowing rather than working around: a commit whose content
   was edited during conflict resolution has a different patch id and reports `+`.
   That is a false alarm in the safe direction — it asks for recovery review — and
   the date and subject you just read are what settle it.

   Do this before launching any agent; the recovery order below treats tags as
   locators only after this inventory.
8. **Collect prior attempt history for the scoped cases.** The graph records what
   already failed; nothing shows it to anyone. Ask the graph for it:

   ```bash
   python3 references/lineage-v4.py project-cases --root . --case-id {case_id}
   ```

   `--case-id` is repeatable, so one call covers every case in every attempt's
   `case_ids`. Per case the response carries `attempt_count` and an `attempts`
   list holding each prior attempt's `attempt_id`, `hypothesis_id`,
   `hypothesis_digest`, `root_cause_digest`, `work_state` and `evidence_state`
   — every field of the "known dead ends" block, and its only source. The
   projection keeps `root_cause_digest` as its historic strategy-slot key; for
   capability history that value is the recorded approach digest.

   When this answer would otherwise enter a bounded worker or agent transport, add
   `--compact-output /absolute/path/project-cases.json`. Verify the compact
   receipt's `content_digest`, then read the full projection from that external
   file; stdout deliberately carries only bounded selection metadata and the file
   receipt. The optional transport never writes the graph, and omitting it keeps
   the existing complete stdout JSON for an interactive read.

   **Do not read legacy event files or sidecar objects yourself.**
   `project-cases` is the graph's only read path for per-case history; it
   appends nothing and takes no writer lock, so it is safe against a live
   ledger, and hand-parsing rebuilds by eye a projection the model already
   materializes — including the ordering rule a reconciliation breaks.

   Three of its answers are **not** attempt history and must not be read as one:

   - `attempt_count: 0` with `NO_ATTEMPT_RECORDED` in `absent` is a real answer:
     nobody has attempted this case. Emit no `prior_attempt` evidence for it
     (`### Known dead ends in compiler evidence`).
   - `unavailable` with `MISSING_REF:case:{id}` means the ID is wrong, not that
     the case is fresh. Fix the ID before launching — the two are indistinguishable
     in a worker brief, and the wrong one launches a worker blind into a case
     that already has three dead ends.
   - `unavailable` from a missing ledger is the graphless root: skip this step
     and launch without the block, silently.

   Run it **before** appending this round's `attempt_started` events and
   everything it returns is prior history by construction — no filtering your own
   attempt back out of the response. The `attempts` list is in the order the
   attempts were opened (`lineage/model.py` appends to `cases[case_id]["attempts"]`
   as each `attempt_started` applies), so "most recent first" means reading it
   backwards.
9. **Scan for shared causes or approaches across cards.** Before launching
   anything, read all cards and look for cards that describe symptoms of the
   same underlying problem or the same delivery approach. If IMPL-3 ("add
   validation to /users") and IMPL-7 ("add validation to /orders") have the
   same root cause (no validation layer) — they should be implemented as ONE
   fix, not two. For capability cards, group the shared delivery approach rather
   than inventing a root cause. Note these merges for the workstream agents.
10. **Keep case scope exact.** A merged technical fix may address many cards only
    when they are all listed in the attempt's `case_ids`. Do not create a second
    attempt solely because the guide presents the same root cause twice.

When a selected subset leaves guide cases outstanding, carry those exact IDs in
the workstream handoff and implementation report. An implemented subset is
useful progress, but is never a completed guide or an implicit resolution of
the omitted cases.
