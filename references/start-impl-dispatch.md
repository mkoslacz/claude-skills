### The tree the agents branch from

Worktree agents branch from the repository's **committed `HEAD`**. Two separate
failures follow from that one fact, and both are settled here, before any agent
launches.

After the lineage storage cutover, a sidecar transaction append does not alter
the source tree. That removes ledger-generated dirt, not the clean-base rule:
uncommitted code, documents, or legacy files are still real source inputs and
still block a worker base until handled explicitly. `.review-lineage/pending/`
remains caller staging and must be ignored rather than committed as ledger data.

**Uncommitted work on the paths a pick touches blocks the merge.**
`git cherry-pick` does not merge into a dirty path — it refuses outright
(`error: The following untracked working tree files would be overwritten by
merge`, then `Aborting`) and applies nothing. Dirt on paths no pick touches is
harmless, but you cannot know which paths those are until the agents have
committed, so the precondition to check now is a committed tree.
**Whether to commit is the operator's decision, not yours** — pending work on the
default branch may be someone else's, and committing it under this run's name is
a call they get to make. Report exactly what is uncommitted and ask. What is not
acceptable is proceeding quietly and discovering it at merge time, when the only
remaining route is the lossy fallback.

**Untracked files are invisible inside a worktree.** A new worktree materializes
the committed tree and nothing else. Compile the worker brief in the main
checkout before launch; never work around an unavailable guide or source report
by passing its path to a worker. The brief carries only the bounded card facts
that the worker needs, and the orchestrator retains the source material.

These two are one check in practice — list what is uncommitted, ask about
anything that is not this run's own input, and commit this run's inputs before
the first agent launches — but they fail in different places, and only the first
one is recoverable once it has happened.

## PARALLEL EXECUTION

**Follow the execution plan from the impl-guide.** If it says Round 1 has 3 parallel workstreams — launch 3 agents in parallel.

This entire reference is orchestration procedure. A worker receives only the
compiled brief described below, never this phase document or another phase.

### How to launch a round

For each round in the execution plan:

1. Build the complete guide DAG into a JSON request and compile it outside the
   repository:

   ```text
   python3 start-impl/tools/round_manifest.py --root . \
     --request /private/tmp/round-request.json \
     --output /private/tmp/round-manifest.json
   ```

   The request names every guide workstream and its dependencies, an
   orchestrator-asserted base, and caller-asserted `completed_workstreams` that
   routing preflight has already proved integrated. A request that names a
   registered guide binds it (`guide` + `guide_digest`); omitting the `guide`
   block entirely requires the explicit `legacy_v1: true` opt-out, or the
   compiler refuses with `guide_binding_required` — an omitted guide must never
   silently erase record obligations. Each record-evidence entry must carry its
   own captured output: byte-identical output under two record keys is refused
   as `duplicate_record_output`. Launch only the compiled
   `ready_layer`; it is compiler-derived from supplied planning inputs, not an
   attempt, lineage integration, graph write, host dispatch, queue, or wait fact.
2. **Open one attempt per workstream in the ready layer** — bind it by running
   steps 1–3 of `### Lineage preflight — mandatory for every continued flow`.
   Derive one event input from the selected registered guide header and append it
   before any agent launches:

   ```text
   python3 references/lineage-v4.py append --root . \
     --event /private/tmp/attempt-{workstream_id}.json \
     --expect {expected_graph_heads}
   ```

   The event input names the guide identity, selected case IDs, exact
   hypothesis/root-cause-or-approach fields, and one graph-approved clean
   head in all three ref-set fields. It carries the literal
   `evidence_digest_contract: attempt-progress/v1`; no worker input supplies,
   removes, or replaces that marker.
3. Compile the worker brief with `worker_brief.py` from that same immutable
   guide header and the recorded attempt facts. Send the compiler's **exact
   canonical JSON stdout** as the worker's implementation prompt. Refuse the
   run if the compiler does not emit it or its `launch_permitted` value is
   false. The round-manifest compiler resolves the registered guide artifact's
   effective document binding, reads only its immutable Git blob, checks its raw
   digest, and emits only selected-card Definition-of-Done checkbox obligations.
   It scans the immutable guide's other card markers solely to keep a collision
   key unchanged when a later dispatch selects a subset. It derives an explicit
   empty `record_required` set where no selected markers exist and reconciles
   every declared card/ordinal/text-fingerprint/key mapping before dispatch. A
   unique ordinal keeps the stable `guide_marker_dod_07` form; only a cross-card
   ordinal collision adds deterministic card/fingerprint identity to the key.
   Prose, fenced examples, and adjacent `orchestrator-only` or
   `orchestrator-confirms` markers are not record evidence. Pass the compiled
   manifest with `worker_brief.py --round-manifest`: that adapter re-resolves
   the effective binding, rechecks the bytes and derives both the selected
   cards' keys and `guide_record_required` itself. Without `--round-manifest`,
   the public brief CLI refuses either manual marker field. The same derived
   card/key pair then reaches handoff and the final report. These are bounded
   claim inputs, not prose the worker may invent. Do **not** append a guide path, source report,
   full phase section, feedback archive, or another prompt wrapper; those are
   orchestrator inputs, not worker payload. For the repository-local process route, open
   attempts first through this lifecycle route, then follow [the local ready
   runner](start-impl-local-ready-runner.md) with the already compiled manifest
   and one exact argv/worktree descriptor per ready workstream. The process
   route re-resolves and rechecks any source-bound guide bytes before launch.
   Its external receipt records local process facts only; it neither writes
   lineage nor substitutes for verification or user-facing delivery evidence.
4. **Launch one agent per ready workstream** using the Agent tool with
   `isolation: "worktree"`. Set the `model` parameter from the card's `Model`
   field (`opus` or `sonnet`), using the highest card model if mixed. The tool
   metadata selects model and worktree; the compiled brief is the complete
   implementation instruction.
5. Agents in the same ready layer run **in parallel**.
6. Wait for ALL agents in the layer to complete.
7. **Merge worktree results** (see Worktree merge protocol below). That protocol
   applies the round's cross-file deferrals, commits, appends one
   `attempt_progressed` per attempt, runs this flow's postflight `lint` in the
   one window that returns `complete`, and then appends one
   `integration_recorded` for the round — in that order, for the reasons it
   gives.
8. **Reconcile agent results:**
   - Read each agent's workstream report
   - Check for overlapping root causes between workstreams (two agents may have independently discovered the same underlying problem)
   - If overlap exists — reconcile before next round: keep the better abstraction, remove the duplicate
   - Run one affected-surface gate for the merged layer, save its log outside the
     repository, and create or exact-match-reuse its quality receipt with
     `start-impl/tools/quality_gate_receipt.py`. Do not run the global suite per
     layer; it belongs to finalization unless this receipt names a concrete
     cross-cutting reason.
9. Start the next round with this layer added to `completed_workstreams`.

#### When attempts come into existence

**Open a round's attempts after the previous round's integration, never before.**
Three rules in `lineage/model.py` compose into that ordering:

- `attempt_started` requires `base_ref_set == head_ref_set == expected_head_set`
  and that set to be the graph's recorded code head, or it raises
  `STALE_CODE_HEAD:attempt`.
- `integration_recorded` requires its own `expected_head_set` to be that same
  recorded head, **and** every attached attempt's `expected_head_set` to equal it
  — `INTEGRATION_ATTEMPT_HEAD_MISMATCH`.
- A recorded integration then advances the head to its `result_ref_set`.

So every attempt integrated together must have opened at the same head, and an
attempt opened before the previous round's integration is pinned to a head that
integration has already left. It starts cleanly and is refused at its own round's
integration, after its work is done — which is why this is an ordering rule and
not a preference.

The same equality also closes a window: any writer advancing the head between an
`attempt_started` and its round's integration strands every attempt open at that
moment, and no value then satisfies both halves of the gate. Relaxing it is not
the remedy — that would repeal the ordering rule above. Re-bind at the current
head instead, following the numbered procedure under `## A concurrent head move
strands every open attempt` in `references/lineage-v4-recovery.md`, and do not close out a
stranded attempt before its replacement has integrated.

#### Cross-file work an agent could not apply

Exclusive file ownership means a card can require text in a file another
workstream owns. The agent reports the exact sentence instead of writing it, and
the orchestrator applies it during the merge.

**The one edit an agent may make in a file it does not own is the one that
restores a build or an import its own change broke.** Reporting instead of
editing assumes the reporting workstream can still be green, and removing an API
makes that false: v5's workstream A dropped `append_event` from
`lineage/__init__.py`'s `__all__` and `tests/test_lineage_v4_merge.py`, owned by
workstream F, stopped importing. A could report and ship a commit whose suite
does not run, or edit a file it did not own; the ownership model sanctioned
neither. The rule is now:

- **Apply the minimal edit that restores the build or the import, and nothing
  else** — not the other card's work, not a rename that would read better, not a
  test its owner is writing. If the minimal edit is not obvious, this is not a
  collision but a bigger change, and `### Step 7: If the root cause is massive`
  applies.
- **Name it under `Ownership collision:` in the workstream report** — the file,
  the edit applied, and the failure that made reporting-without-editing
  impossible. The `Required sentences` line is unaffected and still carries what
  the merge must *add*; the collision line says what is already applied.
- **The trigger is build or import, never convenience.** A file that still
  compiles is reported and left alone. This is deliberately the narrowest opening
  the failure needs, and every other cross-file need goes through the report.

**What the merge does with a reported collision.** Re-check the region once every
pick of the round has landed: the owning workstream may have made the same edit,
so the pick either conflicts or duplicates it, and both resolve in the owner's
favour. Then re-run the suite — the collision edit was written against a tree
that did not yet hold the owner's commit. Two workstreams each reporting a
collision that names the other is a defect in the guide's workstream grouping,
not something the merge repairs; the merge is where it surfaces, because neither
agent could see the other, and it leaves as a row in `## Findings`. A collision
in a file **no** workstream owns is handled identically — there is simply no
owner's commit to re-check it against.

**Which instrument records that work depends only on when you notice it**,
because `allowed_transitions` maps
`implemented` to the empty set in `lineage/model.py`: an attempt that has already
recorded `implemented` refuses every further `attempt_progressed` with
`INVALID_WORK_STATE_TRANSITION`. Integration is not the deadline — `implemented`
is, and it comes first.

- **Noticed at merge time, before the raising attempt's `attempt_progressed`** —
  apply the sentence yourself, then append that attempt's progress. The work is
  recorded against the attempt that raised it, and no extra attempt exists. This
  is the preferred path, and the ordering below is what keeps you on it.
- **Noticed after that attempt recorded `implemented`** — open a **deferral
  attempt** at the end of the round: one attempt scoped to every case whose
  cross-file DoD was deferred, carrying its own hypothesis plus the applicable
  root cause or approach naming the deferral rather than the original repair.
  Opened before the round's `integration_recorded`, it joins that integration
  like any other attempt of the round; opened after, the head has already moved
  and it is simply the next round's first attempt (`#### When attempts come into
  existence`).

**So order the round: merge → apply cross-file deferrals → progress each attempt
→ integrate.** Every deferral applied before the progress append needs no
deferral attempt.

**Rejected alternative: hold an attempt's integration open until every DoD item
it raised is applied.** It removes the deferral attempt and conflicts with
parallel rounds: the round's integration is what advances the recorded code head,
and the next round's attempts cannot open until it lands. Blocking it on the
slowest cross-file item stalls every workstream of the next round behind one
sentence.

**An explicit external movement record never substitutes for the work.** The
attemptless `manual_hotfix` of `### Out-of-pipeline code movement` in
`references/lineage-v4.md` is allowed only after stale/recovery preflight proves
the movement external and the operator confirms it. It moves the head and
asserts nothing else — no hypothesis, no case scope, no DoD claim. It is never
an `observed` auto-carry and never replaces the writer's own
`pipeline_settlement`. Where such a record carried a repair, the honest ledger
is that event **plus** a real attempt over the same cases afterwards.

### Known dead ends in compiler evidence

A worker that is not told what already failed proposes it again and is refused at
the graph boundary. Encode this bounded data as `prior_attempt` entries in the
compiled brief's `relevant_evidence`, filling every field from the
`project-cases` response collected in step 8 of "Read the plan and establish a
baseline" — that response is the block's only source. Cap it at the three most
recent entries of each case's `attempts` list plus its `attempt_count` — the
worker needs the shape of what failed, not the archive. The compiler refuses a
`failed` or `reworked` execution branch without at least one such entry and
emits the non-retry safeguard itself.

```
Known dead ends — {case_id}: {attempt_count} prior attempts, yours is attempt {attempt_count + 1}
  {attempt_id} — hypothesis {hypothesis_id} ({hypothesis_digest})
    strategy digest: {root_cause_digest} (root cause for defect history; approach for capability history)
    ended: work_state {work_state}, evidence_state {evidence_state}
  [... at most three, most recent first]

Do not re-propose any hypothesis above. `attempt_started` refuses a new attempt
that repeats a prior attempt's `hypothesis_digest` AND matching strategy digest
(`root_cause_digest` for a defect or `approach_digest` for a capability) on the
same `guide_artifact_id` with an overlapping `case_ids` set, when that prior
attempt ended in work_state `blocked` or `abandoned`, or in evidence_state
`failed`, `flaky`, `environmental` or `inconclusive`. The error is
`BLIND_RETRY_REQUIRES_NEW_HYPOTHESIS`. `project-cases` returns either value
through its historic `{root_cause_digest}` key. A changed hypothesis or matching
strategy statement clears the guard; a newer code head or a narrower case scope
does not.
```

For a case with no prior attempts, emit no `prior_attempt` entry — no empty
block, no note that history is missing. Round 1 of a fresh case is silent by
design.

### The expected base in the compiler input

**A round in which any agent was not given and did not verify its expected base
is not a correct round.** This is a condition, not a recommendation: a stale
worktree is the normal case rather than the exception, and the block below is the
only thing that has ever caught it.

A worktree is not reliably created at the commit you are on, and the rate is a
**characteristic of the harness, not one round's anecdote**. Three independent
measurements, in three different runs:

- **3 of 3** agents stale — one round in `discinventoryz`, each eleven commits
  behind the declared base, including an agent launched many minutes after that
  commit.
- **5 of 6** agents stale — the previous run in the same repository, across three
  rounds and three different declared bases: **five were created 24 commits
  behind** and one was current.
- **9 of 9** agents stale — this toolkit's own v5 remediation: all eight round-1
  agents at one superseded commit and the round-2 agent at the round-1 base.

Every one of those seventeen agents recovered, and every one recovered for the
same reason: the expected base was in its prompt and it checked before writing.
An agent that cannot check implements against a tree that no longer exists and
produces a commit that cherry-picks cleanly onto contradictory code, which is the
failure mode where nothing looks wrong afterwards.

**The durable fix is not available to this toolkit.** It would be the harness
returning each worktree's actual base commit in the agent result, so the
orchestrator never has to trust an agent's self-report. The worktree's base is
assigned by the Claude Code harness, and nothing in this repository can set it or
read it back. What follows is the **mitigation**, and it is stated as one because
it is one — do not read it as the problem being solved.

Resolve the base once per round, after the previous round's integration has
advanced the head (`#### When attempts come into existence`), and bind its
commit and ref set through routing preflight before placing the assertion in each
compiled brief's `exact_base` field. The compiler validates that assertion's
shape and derives mandatory worker-local `verification` commands and report
field; it does not itself resolve lineage or snapshot authority. The worker sees
those facts, not this reference section. The following check is the field's
source contract with `{base}` filled in:

```
## Expected base commit — verify before writing anything
Your worktree MUST be based on {base}:

    git rev-parse HEAD
    test -z "$(git status --porcelain)" || { echo BASE_DIRTY; exit 1; }
    git merge-base --is-ancestor {base} HEAD && echo BASE_OK || { echo BASE_STALE; exit 1; }

Any `BASE_DIRTY` output stops the worker before it writes. If `BASE_STALE` and
you have no commits of your own, move to the base
non-destructively:

    git merge --ff-only {base}    # preferred — fails loudly instead of discarding
    git checkout {base}           # when the branch cannot fast-forward

Do not use `git reset --hard`: it discards work silently, and a sandboxed agent
may have it denied outright. Re-verify BASE_OK before touching a file, and report
the commit you actually started from as `Started from base` — it is a mandatory
field of your workstream report, not a note.
```

**`Started from base` and the orchestrator's pre-pick check are two halves of one
rule, not two instructions.** The agent states the base it built on; the
orchestrator tests the same fact from the other side with `git merge-base
--is-ancestor` before picking that commit (`**Before each pick, verify the
commit's base.**` in `### Worktree merge protocol`). Neither half is sufficient
alone: the check without the field leaves a refusal with no diagnosis, and the
field without the check is a self-report nothing tests. A report that omits the
field is incomplete — ask for it before picking, and treat its absence exactly
like a failed ancestry test.

**Memory does not follow an agent into a worktree.** `references/memory-schema.md`
keys the memory directory to the project path, and a worktree agent runs under a
different absolute path, so it resolves an empty directory and never sees the
anti-pattern that would have stopped it. Read the `feedback` memories yourself in
step 4 of "Before you start" and distil only the card-relevant, bounded facts
into the compiler's `relevant_evidence`; never hand an agent a memory path,
archive, or raw feedback text.

### Run permissions, policy boundaries, and the round gate

Three run-level rules the handoff states **before** dispatch, so consent is
collected once rather than discovered mid-flight:

- **Declared permissions.** The handoff names every host permission the round
  will need — the ledger append lock, `update-ref` in the sidecar transaction
  namespace, settlement metadata writes, and any operator-authorized action a
  card marks `**(operator-authorized)**`. An action outside the declared set is
  a stop, not an improvisation.
- **A policy boundary is routable.** When the executing environment's policy
  refuses a valid implementation slice despite operator consent, the round does
  not obfuscate, substitute a preflight for execution, or burn the hypothesis:
  it preserves the candidate unintegrated, names the refusal, and routes the
  slice to another authorized environment on the same fresh base — the operator
  supplies or approves the transferred capability explicitly.
- **A code-arrival integration needs the full gate.** A round records
  `integration_recorded` for arrived code only after the complete repository
  gate — full test suite, format, lint, and type check — not a targeted subset;
  a targeted gate is a worker-level signal, never integration evidence.

### The ledger rule in the compiler input

The worker worktree is not the orchestrator's ledger boundary, and this fails
quietly rather than emptily. After cutover, canonical events live in the
Git-ref sidecar, and a linked worktree shares that ref store — it holds the
orchestrator's identical transaction set, so the barrier is the write-ownership
gate and this rule, never the worktree's ignorance of the graph. Before
cutover, `.review-lineage/v4/events/` is either absent from the worktree or a
stale legacy copy. In neither case can a worker establish the graph that this
run is appending to. Measured on this toolkit's own run: two agents reported
`lint` → `complete` against a five-event ledger while the main checkout held
twenty-seven. Both answers were true about the file the agent read and worth
nothing as evidence about the graph, which is the failure mode where a check
reports success and has verified nothing.

Use the following rule as `ledger_prohibition.rule` in every compiled brief;
the compiler rejects `may_write: true`. This is source policy, not an additional
prompt wrapper:

```
## The lineage ledger is not yours
The canonical ledger is the orchestrator's imported Git-ref sidecar; any
`.review-lineage/v4/events/` directory is read-only legacy input and
`.review-lineage/pending/` is caller staging. Do not run
`python3 references/lineage-v4.py lint` / `append` / `register-artifact`, a
storage cutover/fetch/import operation, or any other graph command. Do not
inspect or write the sidecar refs directly, and do not treat a result from a
worktree as meaningful — a `complete` there says nothing about the ledger your
work will be recorded in. The orchestrator owns every graph append, storage
operation, and graph check.
Reading `lineage/*.py` as source is a different thing and is expected: it is how
you confirm what a command actually returns.
```

The orchestrator's own checks are unchanged and stay where they are: the
current-frontier inspection and `lint` of `### Lineage preflight — mandatory for
every continued flow`, and the `lint` in the artifact finalization order. All of
them run in the main checkout, against the explicitly imported sidecar and
validated cutover marker — or, before cutover, the complete validated legacy
source.

**A DoD item that names one of the forbidden commands is marked, not routed
around.** `/impl-guide` writes the marker — `**(orchestrator-only)**` or
`**(orchestrator-confirms)**`, defined at `## IMPLEMENTATION CARD FORMAT` in
`impl-guide/SKILL.md` — and this skill runs the marked items itself at
`**Run the DoD items only you can run.**` in `### Worktree merge protocol`. An
unmarked one reaches the agent regardless of what this block forbids, and the
agent's only remaining moves are to invent an equivalent or to ignore the card:
both happened in the v5 remediation round, and both passed only because the
orchestrator had been told to expect them. **When a guide hands you an unmarked
item of this class, add the marker to that card's bounded compiler instruction
before launch** — the guide is immutable, the worker brief is derived, and the
marker then reaches the agent and merge step alike.

**The "linter" of `## HOW TO IMPLEMENT A CARD` is the project's code linter, not
this one.** Both instructions reach the agent in the same prompt and the words
are one letter apart, so name the project's linter by its actual command when
the project has one.

### Worktree merge protocol

Each agent runs in an isolated worktree (`isolation: "worktree"`). To merge results back:

**CRITICAL: Worker commit rule.** `output_contract` is compiler-owned and
closed: a request supplies `workstream_id` plus only bounded
`additional_required` facts. The compiler emits the requirements below; do not
append this reference section as a second prompt or let a caller omit them:

> **IMPORTANT — Worktree commit rule:** You are running in an isolated git worktree.
> When you are DONE with all your work, you MUST commit all your changes with a
> descriptive message. Do NOT leave changes uncommitted. The commit message should
> follow the format: `feat: {workstream summary} [{card IDs}]`.
> After committing:
> 1. Run `git status` — confirm working tree is clean. If commit failed (pre-commit hook), fix and retry.
> 2. Run `git rev-parse HEAD` — note the commit hash.
> 3. **Create a non-overwriting tag to protect the commit from cleanup:**
>    `git tag "impl-save/{workstream-letter}-$(git rev-parse HEAD)" HEAD`
>    (e.g., `git tag "impl-save/A-$(git rev-parse HEAD)" HEAD`). If that derived
>    tag already exists, compare its commit with `HEAD`; reuse it only when equal,
>    otherwise stop and report the collision. Never use `git tag -f`.
> 4. Include the commit hash and protection tag in your workstream report.
> Do NOT report a commit hash if `git status` shows uncommitted changes.

**Why tags are critical:** Worktree auto-cleanup removes the worktree **and its branch**
even when the branch has commits ahead of main. This makes the commit a dangling object
that `git gc` will eventually delete. A lightweight tag anchors the commit — tags are
NOT removed by worktree cleanup or automatic round cleanup — so the orchestrator can
always cherry-pick it.

**Orchestrator validation — before merge:** When an agent completes, immediately check its workstream report for a `Commit:` line. Recovery priority order:
1. **Reported protection tag** — most reliable and survives worktree cleanup. A tag is a locator, never authority (`references/lineage-v4.md`, graph identity); confirm the tagged commit's date and parentage belong to this run before cherry-picking it.
2. **Commit hash** from report — `git cat-file -t <hash>` to verify it still exists.
3. **worktreeBranch** from agent result — may already be deleted by cleanup.
4. **worktreePath** from agent result — copy files if worktree dir still exists.
5. If nothing found → declare WORKTREE LOSS immediately (don't wait for the merge phase).

**Timeout / error recovery:** If an agent times out, crashes, or returns an error without a workstream report:
1. Check for tags: `git tag -l "impl-save/*"` — if the agent tagged before crashing, the commit is safe.
2. Check worktree branch: `git log worktree-agent-<id> --oneline` — salvage any commits found.
3. Partial progress is better than re-implementing from scratch.

**How to merge after agents complete:**

**Handoff record gate — before merge coordination.** Before an existing base
re-check or any cherry-pick, retain the exact canonical JSON emitted for the
worker in the orchestrator's private temporary directory and validate its final
handoff with:

```bash
python3 start-impl/tools/workstream_handoff.py \
  --repository /absolute/path/to/repository \
  --worker-brief /absolute/orchestrator-temp/canonical-worker-brief.json \
  --handoff /absolute/orchestrator-temp/worker-handoff.json \
  --protected-ref refs/tags/impl-save/F-<full-commit-hash>
```

The canonical brief is the only policy source: it binds the guide identity,
selected cards, card-level attribution ownership, exact base, cross-file
sentences, evidence kinds, record-required keys and exclusions. The worker never
supplies a second policy or a changed-file list. For each compiled record key,
the handoff must carry exactly one byte-preserved block in this form:

````markdown
<!-- start-impl-record-evidence: IMPL-N/record_key -->
```text
actual scan, measurement, reproduction, or negative result
```
````

Use a longer outer fence when captured output contains a Markdown fence. The
gate refuses an empty, duplicate, orphaned or wrong-card key, so a checked
conclusion cannot substitute for output. The gate checks only an explicit full
`impl-save` tag, verifies that its commit descends from the same brief base, and
derives the NUL-safe file list with `git diff --no-ext-diff --name-only -z
--no-renames`. It refuses malformed, stale, unknown-card, missing-evidence,
missing-record-evidence, out-of-scope, excluded or ordinary ownership-collision
handoffs with exit code 2. A documented minimal build/import restoration remains
the sole cross-file exception.

The gate is read-only: it does not merge, write a tag, write lineage or create a
receipt. It accepts only the supplied primary worktree with a physical,
non-symlink `.git` directory and no `commondir`; its Git reads strip inherited
`GIT_*` state, disable replacement objects and use a controlled `PATH`. A
refusal means do not pick: repair the handoff or re-run the workstream.

**Serial-base contamination is a named earlier diagnosis of the existing
ownership refusal, not a new control.** Before the ordinary ownership rule, the
gate counts the protected base-to-result range. If it spans more than one commit
and its real Git diff contains a path outside the compiler-bound workstream
ownership, the same foreign path the ordinary ownership check would reject is
reported first as `serial_base_contamination` and tells the worker to rebuild on
an isolated ref from the exact brief base. Do not reclassify that foreign path
as `unclaimed_files`: an unclaimed row is lawful only for a changed path inside
the workstream ownership but outside every selected card's attribution scope. A
valid, already-documented minimal build/import restoration is the sole
exception: the matrix lists its exact Git path in
`approved_restoration_files`, not in `unclaimed_files`, and the final report
keeps it visible as an ownership collision and deviation. A worker's own
multi-commit range remains lawful when every changed path stays within its bound
ownership.

**Before each pick, verify the commit's base.** This is the orchestrator's half
of the round-correctness condition stated in `### The expected base in the compiler
input`; the worker's half is the mandatory `Started from base` field, and a
report missing it fails this step as surely as a nonzero exit status. For every
agent commit, in the order you intend to pick them:

```bash
git merge-base --is-ancestor <expected-base> <agent-commit>
```

Exit status 0 means the agent built on the base you declared and the pick is
sound. Nonzero means it did not — its worktree was created somewhere else, so its
diff is against a tree that is not the one you are applying it to. **Do not pick
it.** The branch here is not "resolve the conflicts more carefully", because a
wrong-base commit is precisely the case that produces *no* conflicts: read the
`Started from base` the agent reported, and either rebase its commit onto the
expected base and re-run the suite, or re-run the workstream from a correct
worktree. Picking it unchecked is the one option that leaves nothing to notice
afterwards.

This test reads forwards — *is this commit a descendant of that base* — and the
agent commit has not been replayed yet, so its hash is still the one the agent
wrote. That is what makes it sound here and unsuitable for the patch-identity
inventory in `### Read the plan and establish a baseline`, step 7.

Primary path — cherry-pick from tag or commit hash:
```bash
# From the reported protection tag (most reliable):
git cherry-pick <reported-protection-tag>
# From raw commit hash:
git cherry-pick <commit-hash>
# From branch (if it survived cleanup):
git cherry-pick <commit-hash>..worktree-agent-<id>
```

If cherry-pick hits conflicts:
- For files within the agent's card scope → prefer the agent's version.
- For shared files both agents touched → reconcile manually, keeping the better abstraction.
- If conflict is complex (architectural disagreement between agents) → resolve before continuing to next agent's merge.

Fallback — copy from worktree path (if worktree dir still exists):
```bash
cp <worktree_path>/<changed_file> <main_path>/<changed_file>
```

**This fallback is lossy by construction.** `cp` overwrites; it runs no
three-way merge, so everything the main tree gained since the agent branched — an
earlier agent's cherry-pick in this same round, an operator edit, another
workstream's line in a shared file — is destroyed with no conflict marker and no
message. Use it only when the primary path is genuinely gone (no tag, no hash, no
branch), and never as a way around a cherry-pick that refused: a refusal means
the two versions actually disagree, and copying "resolves" that disagreement by
discarding one side unread. When you do use it, say so in the round merge summary
and diff the result before committing.

For agents with no recoverable changes (no tag, no hash, no branch, no worktree):
- The agent's work is lost. **Report this as a WORKTREE LOSS incident** (see below) and re-implement directly.

**After merging all agents in a round:**
1. **Apply the cross-file work the agents could only report** — the sentences a
   workstream needed in a file it did not own, collected from the workstream
   reports. Do it here, before the tests and the round commit, so the text is in
   the tree the result ref set pins. `#### Cross-file work an agent could not
   apply` says which instrument records it, and why doing it now is what keeps a
   deferral attempt unnecessary. **Then re-check every `Ownership collision:` the
   reports name** — those edits are already in the tree, applied in files their
   workstream does not own, and the same section says what re-checking one means.
2. **Run the DoD items only you can run.** Re-read every card of this round for
   items marked `**(orchestrator-only)**` or `**(orchestrator-confirms)**` and
   run each here, in the main checkout, against the real state. This is a step of
   yours rather than a line you read out of the workstream reports, because the
   worker was forbidden to run them (`### The ledger rule in the compiler input`) and no
   report can carry a result nobody produced. For an `**(orchestrator-confirms)**`
   item the agent's in-process half is in its report and is not the item; run the
   real check anyway. Record per card which marked items you ran and what each
   returned — that record is what `/impl-verify` reads at `#### 2b. DoD checklist`
   instead of an unchecked box with no owner.

   Two kinds do not run at this point. An item whose state **this round's own
   appends produce** — the ledger `lint`, the postflight `lint` — runs at the
   step below that produces it, and your record names that step. An item whose
   state **this run has none of** — a graphless root has no ledger at all — is
   recorded `not applicable` with that reason, and counts as neither met nor
   unmet. Marking an item never makes it unsatisfiable; it moves who satisfies it.
3. **Confirm every `**(record-required)**` DoD item closed with pasted output.**
   The accepted handoff record matrix must contain exactly one
   `record_evidence` block for every compiled card/key pair. Copy those blocks
   byte-for-byte into the final artifact; a checked box with no pasted scan
   result, measurement, reproduction, or explicit negative is not closed. A
   negative ("scanned X, found none") is output and satisfies this; a restated
   conclusion with no scan shown does not. A missing or empty block is already
   a refused handoff.
4. Run the one affected-surface gate selected by the quality ladder, save its
   complete log outside the repository, and create or exact-match-reuse the
   corresponding quality receipt. The full cross-runtime suite is finalization
   work unless this receipt names a concrete cross-cutting reason.
5. Commit the merged result as a round-level commit: `chore: merge round {N} [{card IDs}]`.
   **If this is the run's last round, do `## AFTER ALL CARDS`'s in-scope writes
   before this commit** — the final check, the mandatory CLAUDE.md update, and
   the version bump with its changelog entry — so the tree this commit records is
   the tree the integration pins. `### The recorded Git ref follows the last
   in-scope write` says which files those are and how to derive the list in
   another repository.
6. Retain every `impl-save/*` tag. It is a recovery anchor, even when its patch
   is already on `main`; deletion requires an explicit user decision after
   inspecting the inventory.
7. **Remove the round's worktrees.** For each path under `.claude/worktrees`, run
   `git worktree remove --force {path}`, then `git worktree prune` once. Do this
   only here, after the picks landed and their tags are retained: removing a
   worktree deletes its branch too, so a worktree removed before its commit is
   recovered leaves the tag as the only anchor. This step exists because
   worktrees otherwise accumulate across rounds; retain the tag until an
   explicit user decision makes its removal safe.
8. **The round commit is mandatory before starting the next round** — agents in round N+1 must work on a clean, committed baseline. Never start a new round with uncommitted merge results.
9. **Append one `attempt_progressed` per attempt**, before the integration and
   after the round commit its `result_ref_set` names. The integration reads each
   attempt's `result_ref_set` and latest `progress_evidence_digest` and refuses an
   attempt that is not `implemented`, so an attempt with no progress event cannot
   be integrated at all. An attempt whose workstream ended `blocked` or
   `abandoned` records that instead and is left out of the integration's
   `attempt_ids`.

   Every new guide-bound attempt has the dispatcher-stamped
   `evidence_digest_contract: attempt-progress/v1`. Its progress event must
   include a non-empty literal `evidence` statement and calculate
   `evidence_digest` once from `{attempt_id, work_state, evidence}` through the
   lineage helper. An absent marker is historical replay compatibility, not a
   way for a new writer to choose an unbound convention.

   **Where the shipped strategy differs from that attempt's own hypothesis, its
   last progress evidence must say so** — a clause opening `ROUTE CHANGE from the
   recorded hypothesis:` that names the rejected route and what refuted it: the
   failing test, the measurement, the rule it would have repealed. The
   hypothesis digest is immutable and is what the blind-retry guard compares, so
   the evidence is the only place the correction can land, and without it the
   graph keeps describing the attempt by a strategy that execution disproved
   (`## Attempts, integration, and verification` in
   `references/lineage-v4-artifacts.md`). Three things are fixed here rather than left to
   judgement. *Last* progress event, because that is the one the integration
   binds as `progress_evidence_digest` — an attempt appending only one has
   appended its last, so a route change settled before any progress event still
   has a carrier. *One clause per attempt*, because the attempt is the unit: a
   workstream whose cards moved for different reasons describes the attempt's
   route, not each card's. And *that opening phrase*, unabbreviated, because it
   has to be greppable across reports and has to name what the divergence is
   from — a reader who finds it knows which `hypothesis_id` to stop trusting.
   **Never open a second attempt for a route change**: one repair is one attempt,
   and splitting it makes `attempt_count` count routes instead of repairs. Print
   the clause verbatim in the report's Lineage block. A v1 graph stores its
   literal evidence with the bound digest; legacy progress stores only its
   historical digest, so the report remains its surviving text carrier.
10. **Run the postflight `lint` here, before the integration** — it is
   read-only and works at any frontier, so running it now puts its result in
   hand while this round's report is still editable. Record what it returned,
   warnings included.
11. Compute that union before you write anything: `case_ids` must equal it exactly
   — not a subset, not a superset (`INTEGRATION_CASE_SCOPE_MISMATCH`) — and the
   union is what the projection checks. The rule is in
   `## Attempts, integration, and verification`
   (`references/lineage-v4-artifacts.md`).
   Before appending `integration_recorded`, create an immutable integration
   `run_recorded` at the exact result ref set. The integration event must carry
   `case_ids` equal to the exact union of the attached attempts' case scopes,
   and (for every attached attempt) its exact implemented `result_ref_set` plus
   the latest `progress_evidence_digest`. Then append the event with `append`:
   an integration's `result_ref_set` is a git commit on a clean tree, itself the
   revision anyone can check out, so it needs no separate receipt document. Use
   `operation: merge` or
   `cherry_pick`, exact `expected_head_set`, `result_ref_set`, and affected
   attempts/cases. If the expected head no longer matches, append no integration
   event: record the competing heads and use `reconciliation_recorded` first.
   Manual hotfix, rebase, revert, rollback, and override are also named events
   with a reason; they must never disappear behind a rewritten branch.
12. A lost competing head is never recreated. Use the explicit
    `single_head_recovery` reconciliation mode only with the surviving parent
    snapshot, unavailable-head provenance, and an immutable recovery proof; it
    cannot alter refs or close cases.

### Worktree loss incident reporting

When an agent's worktree changes are lost (no worktreePath, no worktreeBranch, no branch in git), this is a **significant failure** that wastes compute and time. Report it prominently so the user is aware:

```
╔══════════════════════════════════════════════════════════════════╗
║  WORKTREE LOSS — agent work lost, must re-implement             ║
╠══════════════════════════════════════════════════════════════════╣
║  Agent: {agent_id}                                              ║
║  Workstream: {workstream letter + name}                         ║
║  Cards: {IMPL-N, IMPL-M}                                       ║
║  Reported changes: {summary of what agent said it did}          ║
║  Recovery: {cherry-pick from branch / copy from worktree /      ║
║            MUST RE-IMPLEMENT}                                   ║
║  Time wasted: {agent duration from result metadata}             ║
╚══════════════════════════════════════════════════════════════════╝
```

Print this **immediately** when detected — don't bury it in the reconciliation summary. The user needs to see which agents' work survived and which didn't.

After all agents in a round complete, print a round-level merge summary:

```
Round N merge results:
  Agent {id} (WS-A): cherry-picked {hash} ✅
  Agent {id} (WS-B): copied from worktree ✅
  Agent {id} (WS-C): WORKTREE LOSS — re-implementing ❌
```

### Workstream report format (returned by each agent)

A workstream report is a collection of per-card entries (same format as Progress Tracking below) plus a summary line:

```
Workstream {letter}: {name} — {status}
Commit: {git rev-parse HEAD hash}
Protection tag: {derived tag name, or an equal existing tag}
Started from base: {the commit the agent verified BASE_OK against}

{per-card entries — see PROGRESS TRACKING format}

Summary: {N}✅ {N}❌ | Tests: +{N} new | Coverage: {X%} | Mutation: {X%} (or N/A)
Required sentences for files I do not own: {exact text + target file, or none}
Ownership collision: {file I do not own + the minimal edit I applied + what it broke, or none}
Deviations: {list or none}
Blocked: {list or none}
```

The `Required sentences` line is not a courtesy note — it is the input the merge
applies, and applying it before the attempt's progress event is what keeps a
deferral attempt unnecessary (`#### Cross-file work an agent could not apply`).

`Ownership collision` is the one sanctioned exception to that line, and it is
narrow by construction: it records an edit **already applied** in a file this
workstream does not own, made only because the change broke that file's build or
import. It exists so the merge knows to re-check the region and re-run the suite.
A collision line that names no build or import failure is an ownership violation
wearing the exception's name, and the merge treats it as one.

`Started from base` is mandatory for the same kind of reason: it is the agent's
half of the round-correctness condition in `### The expected base in the compiler
input`, and the orchestrator's ancestry check is the other half.

### Single-workstream fallback

If the execution plan has only one workstream, or if the user asks — implement sequentially without spawning sub-agents.
