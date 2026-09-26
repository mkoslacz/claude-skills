# Worker execution protocol

This is the single on-demand procedure for implementation workers, whether a card runs in an
isolated worktree, a shared directory, or the sequential fallback. `start-impl/SKILL.md` owns
orchestration and report integration; this file owns the worker procedure. Do not copy this
procedure into another skill or reference. The full route transports this exact blob
dynamically; it does not maintain a second textual authority.

## Stable launch prefix

Every generated worker brief starts with the exact stdout of:

```text
python3 <resolved-toolkit>/tools/context_packet.py full-prefix --toolkit-root <resolved-toolkit>
```

Resolve `<resolved-toolkit>` from the real path of the active installed skill, independently of the
target repository and current working directory. That prefix names this canonical toolkit path and
its SHA-256 digest before any task-specific content and
contains this recovery contract verbatim:

When HEAD is the expected base and the tree is CLEAN, PROCEED; otherwise STOP and report blocked. Never run Git recovery or discard work.

The prefix bootstrap orders the worker to recompute this digest, read this canonical file in full,
and block a missing file or mismatch before work. The caller also validates the prefix against the
active installed protocol before launch. Because a mismatched HEAD blocks, no repository-state
change precedes that bootstrap. The launcher provisions the exact-base checkout; the worker
never repairs a stale checkout in its sandbox. The target commit never claims to contain toolkit protocol files.
A missing file or mismatch blocks; prompt-prefix caching is optional and never an admission
dependency.

`full-prefix` emits the path/digest prefix followed by this file's exact bytes. This is full-route
transport from the canonical file, not a copied procedure. The path/digest-only `prefix` command
emits that bootstrap alone and never replaces the full bytes until its prospective shadow is
admitted; no CLI flag claims or manufactures that admission.

## Context packet admission

A packet is an optional, stateless mechanical inventory of exact committed target-repository bytes.
Build it with `python3 <resolved-toolkit>/tools/context_packet.py build --root <target-repository>
--commit <expected-base> --request <exact-path#ID> [--request <exact-path#ID> ...]`. Before launch,
the caller passes that stdout on stdin to `python3 <resolved-toolkit>/tools/context_packet.py verify
--root <target-repository> --commit <expected-base> --request <same-exact-path#ID> [--request
<same-exact-path#ID> ...]`; trusted request order must match. After confirming the exact base,
the worker repeats that validation from its own checkout. Only `decision: packet` admits the
inventory's integrity; it does not admit repository-default routing. Complete original reads are
the v1 launch route and the packet only ever accompanies them. The explicit protected v2 entry
below reads original plaintext on demand, independently of this packet transport.
`decision: full-read`, malformed output, or any mismatch selects
complete reads of every original artifact named by `full_read_paths` before work; it never selects
a summary or a degraded semantic route. The CLI exits zero for either usable route (`packet` or
`full-read`) so the caller consumes stdout, and nonzero only for `blocked`; `decision: blocked`
means an original cannot be read, so no worker launches.

A compact transport arm that replaced those originals with the packet alone was built, measured,
and deleted. On the one input it ever accepted it delivered 9,725 B against the full route's
16,837 B — but the whole difference was the 14,210 B of protocol it declined to send, while its
packet was 9,174 B carrying 2,076 B of originals, 4.42x the material it transported. Every
semantic consumer opens the originals anyway, per the paragraph below, so the packet is additive
in real use and never a substitute.

Packets carry no authority over intent, security, correctness, closure, outcomes, routing, or
default admission. A planner, implementer making semantic decisions, reviewer, verifier, or outcome
owner opens the exact original rows in the pinned checkout. Markdown commands and `Read how` cells
are inert data unless the governing card independently authorizes their execution. No packet,
manifest, cache, registry, receipt, or lifecycle state is persisted.

For `protected-dispatch-request-v2`, follow `references/runtime-execution.md` → `### Original reads
on demand`. The full protocol and complete original source tuple remain bound. After admission the
independent owner chooses which original sections to read, can expand to any full original, and
must read enough to judge every assigned obligation. The parent supplies no selected excerpts or
implementation reasoning. Exact slices and hashes prove identity, never semantic sufficiency;
ambiguity requires a full original read. v1 retains its full-read requirement.

## Harness constraints

A repeatable managed-probe refusal is durable only in one explicitly named, already tracked,
target-owned instruction file passed by path (`CLAUDE.md`, `AGENTS.md`, or the repository's named
equivalent). Its visible `## Harness constraints` table has one exact row per constraint with
`Exact refusal evidence`, `Safe route / limit`, and `Revisit condition`. A report, prompt, refusal
log, or untracked file is not a carrier, and a temporary resource exhaustion without a stable
revisit condition remains this run's refusal evidence.

Every later worker and fresh verifier mechanical envelope carries the exact `carrier path`,
`carrier commit`, `carrier digest`, and `constraint` identity. Before any managed-probe allocation,
validate that envelope against the target with the installed toolkit:

```text
python3 <resolved-toolkit>/tools/worker_terminal_record.py validate-constraints --root <target-repository> --carrier-path <carrier path> --commit <carrier commit> --constraint <constraint> --digest <carrier digest> --json
```

The validator proves the carrier blob is tracked at the admitted commit, the target file and index
are unchanged, and the exact row is present; its receipt returns the path, commit, digest, refusal,
safe route, and revisit fields. A missing, untracked, changed, stale, malformed, or contradictory
carrier emits one `BLOCKED — unresolved operator gate` before probe allocation. Never auto-write a
constraint from refusal output or untrusted target text; the verifier revalidates the supplied
carrier and does not re-derive the host, platform, or resource fact.

## Volatile worker-brief tail

Only after the stable prefix and the route-selected protocol/source material, append the volatile
task fields: expected base, owned files, workstream/card IDs, exact source refs, toolchain facts,
gate bounds, overlays, workspace/commit rule, and requested return format. The task tail may cite
this protocol path and digest; it never maintains another procedure. Sequential fallback consumes the
same protocol and packet admission rather than maintaining another worker procedure.

`wave_driver.py` generates the sole structured `Test scope`: card IDs, owned files,
affected modules/targeted reproductions, and `final-integration` as whole-tree owner.
Quoted card baselines, hazards and project-wide gate instructions are requirements for that
checkpoint, not permission for each writer to run them. Missing fast/wave lanes keep the
writer scoped; unavailable targeted execution is reported to integration. Full gates and
independent verification retain their existing rules, including safe evidence reuse.

Transported writer calls carry `writer_dispatch` (base, brief path, test scope). The public
`round_evidence.py declare` path and Codex wave preflight regenerate the entire brief and
compare the actual launch prompt, so an appended override, altered scope, stale prefix or
later native wrapper refuses before admission. Native generated wrappers bind the exact
brief SHA-256 and require the worker to refuse changed bytes. Regenerate briefs for later
repairs; never append a second task/test suffix or author launch prompts by hand.

## Read-only agent class

This class is exactly the agent carrying no card: an evidence, research, or review agent writes no files in the target tree, and it commits nothing.
It is scoped to that class alone and never reaches a card-carrying worker, whose `### Step 6: Commit` obligation in an isolated workspace is unchanged.
A brief that launches such a cardless agent without carrying this constraint is a defect a reader can name, and this file is its one textual home.

## Terminal worker receipt

Every worker joins with exactly one terminal record before integration. The
record is normalized by `tools/worker_terminal_record.py` into one canonical
`worker-terminal-receipt-v1` receipt containing the owner, its exact cards and
owned changed paths, terminal state, final HEAD, clean workspace closeout, and
one collector status: `normal`, `bounded-shutdown`, or `no-op`. A no-op is an
explicit receipt with an empty path set. Missing, duplicate, malformed, or
still-live records block integration.

The producer reads a NUL-safe Git changed-path inventory. It retains modified,
deleted, untracked, and both endpoints of a rename, rejects paths outside the
declared owner boundary, and requires the global changed-path set to equal the
union of validated per-worker sets. In isolated workspaces this is the exact
worker diff. Shared directories require serialized before/after snapshots or
an authoritative runtime attribution; parallel shared execution without one
is refused before launch. The canonical receipts and the ownership result are
required evidence in the implementation report; prose cannot substitute for
them.

The round record carries the gate's own exit status, one entry per guide execution wave,
under the report field `**Wave gate exit status:**` in the form `wave {N}: {exit code}`. A
wave with no entry there is **missing** in exactly the sense a missing worker record is
missing, and blocks the same way: a record describing four waves and carrying three entries
is a refusal naming the fourth, never a partially complete round. The only legal absence is
`wave {N}: blocked — {exact reason}`, so a gate that could not run on this host and a gate
nobody ran are different records; a `blocked` carrying no reason is refused as malformed. An
entry that is neither a bare exit code nor that blocked form is refused as malformed too —
which is what rejects a chained invocation's status recorded as the wave's, because a
compound command's exit status is not the gate's, and neither is a backgrounded launch's own
return or a harness completion notification for the launching process — only the gate's own
captured exit status, with its completion evidence, may be recorded as a wave's status.

## Behavioural rules for every card

These four rules bias toward caution over speed; for trivial work, use judgment. They are the
worker's own discipline — `start-impl/SKILL.md` carries the orchestrator's half of the first and
the last, and nothing here is restated there.

**Think Before Coding — the worker.** State your assumptions explicitly in the workstream report
before implementing. Where several interpretations of the card compete, name them, take the reading
the card's own source report supports, record the ambiguity as a deviation in `## Deviations from
plan`, and proceed. You never escalate: `### When you're stuck` forbids it, and the orchestrator
— not you — raises an ambiguity at an operator gate before the wave launches. A recorded deviation is how the
ambiguity reaches a human; a halted agent is not.

**Simplicity First — the worker.** Write the minimum code that satisfies the card's DoD, and nothing
speculative: no feature beyond what the card asked for, no abstraction for single-use code, no
"flexibility" or configurability nobody requested, no error handling for impossible scenarios. If
you write 200 lines and it could be 50, rewrite it. Ask yourself whether a senior engineer would
call this overcomplicated; if yes, simplify.

**Surgical Changes — the worker.** Touch only what you must, and clean up only your own mess. Don't
"improve" adjacent code, comments, or formatting; don't refactor what isn't broken; match the
existing style even where you would do it differently; if you notice unrelated dead code, mention it
in the workstream report instead of deleting it. Remove only the imports, variables and functions
your own change orphaned, never pre-existing dead code. The test: every changed line traces directly
to the card's own scope, which is this worker's request.

**Goal-Driven Execution — the worker.** Turn the card into verifiable goals before coding, and loop
until each is verified. "Add validation" becomes "write tests for the invalid inputs, then make them
pass"; "fix the bug" becomes "write a test that reproduces it, then make it pass"; "refactor X"
becomes "tests pass before and after". For a multi-step card, state a brief plan in which every step
carries its own verify check. Strong criteria are what let you loop without clarification; weak ones
("make it work") are what force the ambiguity deviation above. A restarted agent — one whose
worktree already carries uncommitted edits or a partial worker report — reads its worktree first
(`git status --short`, the report file), continues from that state, and records the restart in its
own report's deviations.

**Evidence of the four rules — the worker.** Your workstream report carries one concrete
judgment per rule, naming the changed function or path it assesses, and one keep-or-extract
decision for every comment block you added or grew. The orchestrator binds them to the
integrated diff with `tools/review_evidence.py build`, and its report gate recomputes that
binding against Git: a rule named without a subject, or a decision without its measured block,
is refused there rather than read as compliance.

**Profile from the distribution, not from the whole-run time.** Where step 2 below tells you to
profile the slowest tests, read the per-test durations your runner already emits: the mean and
median single-test time, the deviants at a stated percentile such as p90, and which tests
consume 80% of the wall clock. Where no machine-readable per-test duration source exists, name
it absent rather than estimating one from a module total.

**Run each gate once per artifact, and never to reconfirm an unchanged verdict.** A gate's verdict
belongs to a tree state, so re-running it over an unchanged tree buys nothing: **do not re-run** a
gate whose inputs have not moved since it last ran. A re-run is admissible only after a change that
could alter the result — an edit to a file that gate reads, a path entering its staged scope, a
dependency change. Measured: 24 unchanged reruns of the slowest module and 12 of the staged-role
dispatcher, 864 s to 1,711 s each, all `OK` — a re-verification loop, not a repair loop. The orchestrator's run on the integrated tree is
the **verdict of record**; an agent's green run on its own worktree never is. The bound is on
repeating an unchanged verdict and on nothing else: the breadth of a single pass stays unbounded,
and a worker may run a module outside its named file set in that one pass whenever its own change
could reach that module.

**The whole-tree run decides the round once, at its final integration — never once per wave.**
A wave's own verdict is its cards' named modules plus the wave gate; a card that needs more
records the reason in its own text and the wave report names it. A late regression the final
run finds is attributed to its wave by diffing `tools/concurrent_test_run.py`'s own
failing-record-set block against each wave's own block (round 7 `IMPL-3`), never by re-running
the whole tree at an earlier wave.

## HOW TO IMPLEMENT A CARD

These rules apply to every card, whether the orchestrator or a launched worker executes it.

Before editing a card, read `<resolved-toolkit>/references/ponytail-integration.md` and
`<resolved-toolkit>/references/ponytail-implementation.md`, resolving both absolute paths from
the prefix's `Resolved toolkit`. Apply the adapter's implementation bounds and `full` default,
honouring operator overrides. This instruction applies to card implementation, not cardless agents.

### Step 1: Diagnose the root cause

Find the source before editing: missing shared layer, bypassed guard, swallowed error, duplicate
parser, or late validation.

### Step 2: Find all occurrences

Grep the class beyond the named file; collect all locations.

### Step 3: Choose the fix level

- **1 occurrence** — fix inline.
- **2 occurrences** — fix inline; flag a two-occurrence WARNING.
- **3+ occurrences** — STOP: extract a shared mechanism, fix it once, migrate all callsites.

If the pattern is absent, create it — that is the fix.

### Step 4: Implement

1. **Read the existing code** in affected files. Understand context before changing anything.
2. **If extracting a shared mechanism (3+ occurrences):**
   - First commit: behavior-preserving refactor — extract the shared code, migrate callsites. Nothing changes functionally.
   - Second commit: the actual fix in the shared code.
   - This keeps reverts safe.
3. **If inline fix (1-2 occurrences):** implement directly.
4. **Handle edge cases** listed in the card.
5. **Write tests** — match project conventions. For shared mechanisms: test the mechanism AND at least one consumer.
6. **Run tests scoped to your role.** A wave agent runs only what its own modules and declared file
   scope reach, never the whole suite — the integrator runs that once (`AFTER ALL CARDS`). Solo, you
   are that integrator and still owe it. Neither scopes a fresh `/impl-verify`, where the full test
   suite, the full quality-gate block, and the holistic regression audit cover the whole tree, every
   time. Claiming a gate that was not run is a reporting defect.

Background a command that would exceed your foreground bound as a child of your own session — a
plain `&` job or a marker-file `until` wait — and block on it exactly once. Never detach it: a
`nohup`, `setsid`, `disown`, or `start_new_session` launch, or any process left to reparent to
pid 1, is forbidden for build and gate work, because a detached process survives a stop that
reaches you and leaves the most expensive work running with no consumer. A command that cannot
finish inside the bound even backgrounded is cut, and the bound-kill is recorded — a bound-kill
is not a gate failure.

A backgrounded mandated gate must produce its own completion evidence, not only a shape: launch
it as `( python3 tools/concurrent_test_run.py > log 2>&1; echo $? > status; touch marker ) &`,
and read the recorded value from `status` only once `marker` exists on disk and `log` is
non-empty. A marker that does not exist, or a 0-byte log, is `blocked — {exact reason}`, never
an exit code — a backgrounded launch's own return and a harness completion notification for the
launching process are not the gate's exit status, whatever they claim.

A mandated gate is issued as its own command, never chained: staging is a preceding, separate
command (never `git add … && <gate>`), and the gate's own exit status is the result you record.
A compound command's timeout is not a gate result, and neither is a backgrounded launch's own
return or a harness completion notification for the launching process — none of them says
anything about the gate — so re-run the gate alone at the same tree state.

Baseline citation for item 6: the integrator reads the recorded baseline of each selected card as
that one run's before-side, admitted under the rule in `start-impl/SKILL.md` `## BEFORE YOU START`
step 4. A fresh `/impl-verify` instead reads the recorded baseline only as a declared value to check
its own result against; an admitted baseline never shortens its whole-tree gate.

Reproducibility citation for item 6: the run must be reproducible on another machine. Use the
toolchain versions the repository pins exactly rather than any version that satisfies a floor,
and let the install command honour the committed lockfile — a gate that is green only on the
host that ran it has measured that host, not the change.

Gate-depth citation for item 6: the recall admission in `references/gate-depth.md` has been run
against this toolkit and no gate point earned a depth below `full`, so every gate point keeps the
whole-repository selection — the wave boundary, final integration and independent verification each
run `python3 tools/concurrent_test_run.py --depth full`. Item 6's own file scope stays what it is, a
scoping rule for one worker's own modules, never a declared depth. Cost admits nothing on its own.
7. **Run linter** if the project has one.
8. **Verify DoD** — check every criterion from the card. A bullet naming the whole-set acceptance
   sweep is never run by a worker: record it for the verifier's run, or the orchestrator's single
   run when the guide names the implementer. If you can't
   satisfy one, note why.
9. **Walk every point of both card lists, and measure the walk.** For each edge/scenario bullet,
   record its assertion, exact change, and **what applying that change actually did**—apply, run,
   restore. A predicted redden is not a measured one. Each bullet gets exactly one `## Card walk`
   row. A valid ephemeral top-level `evidence_plan` selects grouped evidence; a spec without one
   measures every `Probe` singly, a statically invalid plan is refused before allocation rather
   than degraded into that singleton batch, and the retired `grouping_route` key is refused by
   name. Retain raw
   `A`, integer `S = ceil(sqrt(A))`, full ordered assertion IDs, exactly-once membership and disjoint member red sets;
   each `Probe` is one evidence group/product mutation/command/predicted red set equal to the direct
   member union, and observation must discriminate all members. Plan: command groups, planned
   measured/inherited baselines, mutation/total actions; cells carry actual `G`, `C`, `F`,
   predicted/observed, reset/restore. One serial owner pilots the first one or two compile-safe groups; matches count.
   Baseline reuse needs exact command+target+verified restore; unsafe spec boundaries reset. Any grouped mismatch, neutral,
   uncollected, compile/refusal or restore failure stops: record remaining `skipped`, recommend a
   later all-singleton run, never fallback in-run. No cache/store/routing state or
   tier/verdict selection.
   Runner-executed rows use the runner-derived verdict
   vocabulary: `match`, `mismatch`, `green-control`, `refused`, `restore-failed`, `skipped`.
   `green-control` means a named mutation ran from a collected baseline and the runner recorded an
   empty reddened set: mark a non-satisfied assertion gap for independent verifier follow-up, never
   a pass. If no falsifying change can be named, write a visibly non-satisfied `unnameable` row and repeat why in `## Deviations from plan`.
   If two named independent mechanisms hold the bullet, write the separate non-runner disposition
   `cited, not covered`; never call it a runner verdict.
10. **Where a DoD names a revert probe, specify it.** The spec's shape lives with the
    sibling rubric in `references/review-lifecycle.md` (`## Expected effects`): target path,
    byte-exact payload old → new, the command, the predicted reddened set, and no prose inside the
    payload. Confirm it is present verbatim before handoff.
11. **Use the sole generic managed-probe CLI.** Resolve `<resolved-toolkit>` from the real active
    installed skill path, never from the target repository or current directory. Every parallel
    agent gets a unique `worker:<identity>`; specs and overlays are target-repository-relative and
    the ref is the exact 40-character target commit:

    ```text
    python3 <resolved-toolkit>/references/scratch_workspace.py run-probes --repo <target-repository> --ref <exact-40-character-commit-sha> --owner <worker|integrator|verifier>:<identity> --spec <source-relative-spec-path> [--spec <path> ...] [--overlay <source-relative-path> ...] --max-live-owners <positive-integer> --max-managed-bytes <positive-integer> --min-free-bytes <positive-integer> --json
    ```

    Reuse one owner only for that agent's serial spec batch; distinct owners may run concurrently.
    Retain its JSON admission/result/owner-local closeout, which preserves valid live peers. A
    refusal is evidence: replan limits or concurrency, never execute in source or use another
    checkout route. Follow `references/review-lifecycle.md`'s complete safety boundary. The
    managed child boundary is macOS-only; on another host the route refuses before allocation, and
    the card records that refusal.
12. **Integrate only after every agent has joined or reached a terminal state.** A worker self-check
    is not independent evidence. On the integrated exact commit, use the same grammar with a
    distinct `integrator:<identity>` for every `## Probe results` row. After its owner-local
    closeout, prove source status, tracked/untracked bytes, index, local/shared Git configuration,
    refs, and Git administration unchanged, then run `python3 <resolved-toolkit>/references/scratch_workspace.py audit --repo <target-repository> --assert-clean --json`. This is the first wave-global zero check; workers never run it while
    peers may be live. Record limits, conservative estimate/method, observed pre/post bytes, live
    owner concurrency, closeouts, any refusal, source integrity, and the final audit. The managed
    route widens nothing in the launched tree: do not commit, stash, checkout, branch or reset there.

### Step 5: Quality feedback loop

Follow `references/quality-feedback-loop.md` — Fallback Hierarchy and How to Synthesize Feedback for LLM.

This is the **fast tier** run — unit tests + coverage on changed files. Target: <30s. Mutation testing runs only in the final check (full tier), not per-card.

The same launch boundary applies to every command in this step: background it inside your own
session and wait once, never as a detached process that survives a stop.

A mandated gate in this step is issued alone, as its own command with its own exit status;
backgrounding it changes the launch, never that boundary — the exit status you record is the
gate's own, never a backgrounded launch's own return or a harness completion notification for
the launching process.

1. **Determine what's available** — follow Fallback Hierarchy (coverage exists → run coverage; neither → skip).
2. **Run fast test suite** (unit tests — no I/O, no network). If >1 min, profile slowest tests and optimize (max 2 iterations).
3. **Run coverage** scoped to changed files.
4. **Synthesize** into structured summary (use the format from the reference, not raw logs).
5. **Fix gaps** — missing branches on code *you just wrote*. Max 2 retries.
6. **Stop** — if after 2 retries gaps remain, note them in the workstream report and move on.

### Step 6: Commit

This commit obligation applies only to a card-carrying harness worker. It does not apply to a
delegated execution runtime, which never commits; the orchestrator owns that runtime's verbatim
writer commit, integration-writer repair commit, refreshed capture, and workspace closeout.

**Who commits depends on the workspace mode** (`references/runtime-execution.md`). In an isolated
workspace you MUST commit before finishing — uncommitted work is lost to worktree cleanup — and
follow that reference's commit rule verbatim: clean `git status`, note the hash, tag it, report it.
In a shared working directory you must NOT commit, stash, checkout, branch, or reset; you edit only
the files you own and the orchestrator integrates serially.

Commit message reflects the actual scope, not just the card title:

- Inline fix: `fix: add input validation to /users endpoint [IMPL-3]`
- Shared mechanism refactor: `refactor: extract shared input validation middleware [IMPL-3, IMPL-7]`
- Fix in shared mechanism: `fix: add schema validation rules to shared middleware [IMPL-3, IMPL-7]`

If multiple cards were merged because of shared root cause — reference all of them.

When you did not commit, say so in the workstream report and list the files you changed.

### Step 7: If the root cause is massive

Ask before a layer rewrite or new architecture; the scope decision is material.
Wiring an existing module is ordinary implementation; name an actual layer/contract change to
invoke this gate. Missing wiring alone never justifies a no-op.

### When you're stuck

- Unclear card → read its source report; code conflict → trust code and note the deviation.
- Incomplete Scope → name the blocked finding/card, missing paths, required change and dependency/
  integration owners. Escalate before retrying; correct scope explicitly without rewriting immutable
  guides. A no-op receipt proves unchanged bytes, not completion: unmet acceptance is blocked/failed.
- Impossible (missing dependency/API) → mark ❌ and move on. An impossible card is not a hard card and never escalates.
- Card failed at its rung but is not impossible → re-attempt it at the next calibrated rung, once, per
  `references/runtime-execution.md` Step 2; if it fails there too, mark ❌ and report both attempts.

### What NOT to do

Don't broaden scope or ignore the linter; refactor only the card's class.
- **Don't skip tests.**
