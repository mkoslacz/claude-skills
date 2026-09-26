# Runtime execution adapter

Read this before any multi-agent launch, not only guide execution, or when a card declares a
capability requirement. A card states what the work *needs*; this file decides how the active runtime
*provides* it. The mapping rules here name no vendor model — model names age, and a stale list
silently downgrades work. The one deliberate exception is the dated advisory calibration table
below, which says when it was measured and never overrides what the runtime enumerates.

**Delivery-round boundary.** Runtime guide execution waves schedule one `/start-impl` attempt; they
never define or consume a Review Cycle `delivery_round` by themselves. That round is the whole
implementation attempt plus its fresh independent verify: the first attempt after a guide and each
dirty repair attempt count separately, while a clean outcome does not.

### Internal redispatch bound

A formal round also has a finite **internal redispatch limit**: default **1** additional
hunt→repair cycle per implementation attempt. The guide's final Execution plan may explicitly
set `**Internal redispatch limit:** 0` through `9`; omission on an existing guide means 1.
This counts additional whole-scope review/repair batches, including a repair without a hunt.
It excludes each planned wave's first dispatch, its declared integration checkpoint, and a
worker's ordinary local edit/test loop. A repeated planned wave/owner is a repair, never another
free planned wave. A cycle admits one hunt, then one repair dispatch per planned wave/owner,
and one integration checkpoint; another hunt or repeated repair starts the next cycle.

Before dispatch, supply `execution_budget` in the existing call/context; both wave CLIs accept
`--execution-budget <request.json>` with these exact fields:

```json
{"record":"docs/cycle-state/<existing-ledger>.md","feedback":"initial","kind":"planned","cycle":0,"dispatch":"attempt1-wave1"}
```

`feedback` is `initial` only before this guide's first verification, otherwise the same exact
verification head admitted by repair-preflight. `kind` is `planned`, `hunt`, `repair`, or
`integration`; extra cycles start at 1. The request is launch input, not a state store.
The existing committed cycle ledger (or the existing standalone execution report naming the
guide) owns the visible `## Internal dispatch cost` table. `tools/inner_redispatch.py` locks that
file, appends each reservation and stages only that record before launch; its event ID joins
the existing receipt's `launch` events. Resume compares both HEAD and index, so a restored file
cannot erase a reservation. Aborted reservations stay spent. Keep this section last and commit
it with the next existing execution checkpoint. Integration preserves only validated cost appends;
other pending changes still refuse. Never create a second ledger or remove
rows to make a new session, directory, dispatch ID, or edited limit regain budget.

`round_evidence.py declare` reserves actual writer batches; the native and Codex wave preparers
check before provisioning, and Codex checks before catalogue access. All transported writer launches require the record, including legacy standalone guides;
standalone execution uses its existing report naming the exact guide. A protected guide-based hunt also needs this request and consumes
one reservation; formal `/impl-verify` and `/outcome-review` retain their existing admission.
Native protected launch inventories carry the same metadata as `execution_context`;
`protected_runtime_record.preflight_and_launch` checks and reserves before invoking the transport.
For a native protected batch launched outside that callback, call `tools/inner_redispatch.py --root . --guide <guide> --wave <N>
--agent <whole-scope-batch-owner> --request <existing-launch-request> --reserve` before launching.
Never relaunch a reserved dispatch; report an aborted batch as spent.

At the cap, do not start another batch, raise the limit, or mint a package. Complete the
implementation evidence and hand off to formal independent verification when its existing
readiness checks pass. Otherwise return `BLOCKED`, naming the cap and the missing readiness
condition. A local test failure is evidence for that handoff, not permission for an extra
whole-scope dispatch. The delivery-round counter remains unchanged by this internal accounting.

## Task-class routing policy

Steps 1–2 resolve each class's route, authority, and capability. `evidence-only`, `advisory`, and
`final` are routing roles, not lifecycle states.

| Task class | Minimum route, authority, capability |
|---|---|
| planning | `standard/promoted`, `final`; `high` for architecture/security/lifecycle redesign. |
| implementation | card route, `advisory`; economy only for bounded mechanics; verification closes. |
| mechanical evidence gathering | `economy`, `evidence-only`; preserve exact input/command/output/exit. |
| semantic review | `standard/promoted`, `final`, domain-capable; seeded-defect miss requires fresh stronger review. |
| independent verification | `max(standard/promoted, strongest judged rung)`, `final`, never economy. |
| outcome measurement | `max(standard/promoted, strongest measured verification rung)`, `final`, never economy. |
| synthesis/integration | `standard/promoted`, `final`; preserve stronger parent/input. |
| gates | economy runner; `standard/promoted`, `final` owner; failure-preserving output. |

Never downshift a stronger parent/judged rung. Economy never signs `clean`, `verified`, `achieved`,
security, lifecycle closure, synthesis, or gate meaning. Duration/price never select a tier.
Missing protected freshness/independence/observation/competence/gate capacity means `BLOCKED`,
never downgrade; only equivalent mechanics may fall back.

## Cycle economics receipt and admission

Every launch/inline protected action records sources/assertions/seeded defects/open set,
actions/critical path; class, authority, neutral tier/profile/capability; actual call/model/effort,
workspace, expected/started HEAD, execution/verdict owners, fallback/escalation:

| Dimension | Value |
|---|---|
| tokens | Runtime uncached/cached input and output, or literal `unavailable`. |
| money | Runtime spend including cached pricing/retries, or literal `unavailable`; never estimate. |
| wall clock | Local timings/critical path; never a reasoning signal. |
| coordination | Local launches, handoffs, waits, retries. |

Always count installs/builds/suites/baselines/mutations/retries/readers/aborted actions,
prompt/context bytes, timings/exits. Missing telemetry erases none. Never score, omit retry, or route by price.

After the authoritative artifact is saved, staged-role checked, committed, and digest-read, invoke
`python3 <resolved-toolkit>/tools/durable_projection.py --root . --artifact <artifact-path> --commit
<artifact-commit>` for chat or a non-terminal Goal reply. It validates the embedded
`runtime-cost-receipt-v1` and derives the compact cost vector from native values and unique event
identities, including launches, retries, handoffs, and waits. Local wall-clock, coordination, and
prompt/context-byte values remain numeric and provenance-bearing; absent runtime token/spend
dimensions are omitted. A manual, stale, invented, undercounted, or overcounted vector refuses and
falls back to the full authoritative evidence.

Before optimization, B0 (no production-edit claim) fixes revision, same commit/defect, one closed
primary metric with **zero** primary noise as its primary noise rule, one code-owned semantic adapter,
and a written materiality tolerance for **every** reported cost dimension. A candidate must recover
same-run overhead: its total includes its own dynamic cost plus every candidate-attributed dynamic
overhead. Coordination is derived from local launches and actions, never typed as a convenient manual
zero. A default needs one controlled shadow per unchanged revision; repeat only after revision
change/operator decision. Post-result primary-metric/noise/tolerance selection refuses; changing the
semantic adapter after the result refuses too. A failed pilot/shadow keeps full route; one declared
and never run records `failed` — dormant by design, no candidate declared today.

The B1/B2 observations made before a durable B0 receipt are historical and inadmissible for
cutover. The former `candidate-memoized-v2` and `candidate-role-aware-v2` observations remain
historical rather than becoming evidence for a successor revision. Neither a legacy candidate, its
shadow, nor this implementation changes a default. Any later cutover is a distinct observed and
admitted transition backed by its own prospectively written same-commit receipt; until then
the single lossless reader and the single staged plan remain the only routes.

Running such an observation is an on-demand procedure, not part of any invocation: when a card
proposes replacing a default route with a cheaper candidate, read
`references/optimization-shadow-contract.md`, which owns what a prospective declaration freezes,
what an observation binds, and who may call a revision eligible. Skip it otherwise.

### Delegation cost baseline (none recorded as of 2026-09-03)

No delegation cost baseline exists: the A/B has never been run. It would be the same cards
implemented twice from one base commit, once by the orchestrating runtime and once by a delegated
execution runtime, in separate isolated workspaces, and it waits on one operator decision — whether
a second run's spend at one base commit is authorized. A table of recorded absences stood here and
was removed: a record carrying no data is not a baseline, and the guard now refuses one.

**Single sample, not an A/B.** One read-only `codex exec` probe answered three one-line questions in
118 s wall clock for 35,133 tokens, roughly 90 s of that an unrelated cache-warning detour taken
after the answer was already in hand. One executor, one trivial task, no second side: a single
observation, and it satisfies no reading that names a delta.

## Protected independent admission

`round_close.py terminal` admits a fresh single-turn protected read-only native owner for exact reports and task.
Its native result is required; `--collect` resumes it and cannot admit an implementation verifier.

Before `impl-verify`, `outcome-review`, or closing `redo-code-review` reads implementation meaning,
the protected verdict owner recomputes and reports this complete ephemeral envelope:

```text
task_class
route
authority
capability
reasoning_tier
required_reasoning_tier
start_profile
resolved_model
resolved_effort
workspace_mode
expected_base
started_head
recovered_head
canonical_cwd
worktree_git_dir
head
head_tree
index_tree
staged_paths
tracked_worktree_diff
untracked_paths
no_history_run_id
no_history_semantic_inputs
mechanical_launch_envelope
writer_terminal_evidence
execution_owner
verdict_owner
fallback
escalation
```

The immutable `started_head` equals `expected_base`; a mismatch never reaches admission.
`recovered_head` remains the schema field for compatibility but equals the unchanged
`started_head == head == expected_base`, the mechanical `recovery_action` is `none`,
`head_tree == index_tree`, all three dirty-path sets are empty, and cwd/Git-dir identify the
physical checkout. The fresh
unique run's semantic inputs exactly equal the current package's ordered invocation and complete
ordered path tuple plus the untrusted-content rule and ban on implementation reasoning; a merely
nonempty, wrong-actor, or truncated tuple blocks. Its separate mechanical envelope carries base/recovery, routing,
owners, workspace, fallback, and escalation. Every duplicate-free writer of the pinned snapshot is terminal before
admission; repair elsewhere preserves scoped admission.
Class, route, final authority, subject capability, and rung are exact and at least
`standard/promoted` and `required_reasoning_tier`, which is derived as the maximum of that floor and
the authoritative judged/closing/seeded-defect-required rung. A direct fresh protected verifier may
also execute; evidence-only/economy execution or reuse instead requires a distinct protected
verdict owner. Missing/stale capability, freshness, independence, checkout, writer, rung, or
envelope evidence is `BLOCKED`, never abstention or degradation; unavailable observables are legal
only after admission. This derives no store, registry, sidecar, or cache.

### Generated round inputs

`tools/round_evidence.py` generates the existing gate inputs, never another state store. Keep its
JSON in the round's ephemeral evidence directory and embed admitted receipts in the report.

Before dispatch, `declare --guide <guide> --wave <N> --calls <calls.json> --output
<records>/tier-resolution.json` reads the original execution plan and the actual launch calls.
The calls file is a JSON array: each item carries `agent`, `runtime`, `record` (native record path),
and `argv` for Codex or `arguments` with explicit `model` and `effort` for a native agent call.
Codex calls also carry `catalogue`, the path to this dispatch's complete `model/list` response;
`declare` runs the version/model preflight before writing any declaration.
The launcher uses those exact arguments; no implementation-report value supplies a field.
The generator timestamps the exclusive file write itself; it never backdates a late declaration.

After each worker returns, run `python3 <resolved-toolkit>/tools/round_evidence.py capture
--root <worker-checkout> --expected-base <full SHA> --agent <plan agent> --runtime <runtime>
--record <native return>` and retain stdout as that worker's capture. The capture reads the native
terminal state plus Git and current bytes, including deletions, modes and untracked output. For
uncommitted output, the orchestrator commits those bytes and closes the worker workspace before
collection. For a committed writer, retain its own commit even after a cherry-pick.

The writer's producing commit is made in the writer's own workspace from the captured bytes, and
the orchestrator cherry-picks it onto the primary checkout; `collect` resolves `final_head` from
that clean workspace.
The first commit is byte-verbatim: delegated bytes are committed verbatim first as the writer's own
commit. Any defect found by the orchestrator's re-measurement belongs to a second integration-writer
commit with the round reports and is never folded into the writer commit. After the verbatim commit,
take a refreshed `retained-clean` capture and only then run `git worktree remove <worker-checkout>`;
the order matters because a capture stores Git object IDs rather than file bytes.

The orchestrator captures its own integration writer after committing reports, stage tables and
preserved worker reports: `python3 <resolved-toolkit>/tools/round_evidence.py capture --root .
--expected-base <HEAD recorded before these writes> --integration-owner orchestrator:integration`.
This terminal action requires a clean tree; a later write requires another capture. No path class
is exempt. Then run `python3 <resolved-toolkit>/tools/round_evidence.py collect --root . --guide
<guide> --wave <N> --capture <worker capture> --capture <integration capture> --admitted-head
<full SHA>`, repeating captures for every writer. It emits `manifest`, `terminal_records` and
`receipts`; extract the first two JSON values for the published worker gate and obtain its NUL-safe
inventory from `git diff --name-status --no-renames -z <wave base> <admitted HEAD> --`.
Each record retains its own base, proven downstream of the wave base. Collection resolves a
non-committing writer's `final_head` by exact captured paths and mode/type/object IDs in Git, never
by a typed guess. No change still emits a `no-op` receipt. The existing provenance validator checks
the complete writer union against admission; omitting the integration writer refuses.
An integration amendment to a writer-owned path is admissible only when the structurally marked
integration capture claims that path; the caller cannot obtain the role by choosing an owner name.
Collection also emits `writers`, the exact receipt-backed projection consumed by admission.

A dirty repair's declaration, collection and tier-honouring report take `--cards
IMPL-a,IMPL-b` beside the wave form, naming the exact card ids its admission used; `declare`,
`collect` and `tier_honouring report` each refuse a call set that covers neither the whole wave
nor that exact subset. A subset spanning more than one wave collects once per wave, each against
that wave's own producing head — the cross-wave form; a card whose sibling's bytes close it
without its own writer takes `collect`'s repeatable `--closed-by <card>=<sibling>` and needs no
capture, `declare`, or launch record of its own. `admitted-state`'s own repeatable `--collected`
then merges every wave's collection into one admission, validating their union against the
checkout's actual HEAD; a non-empty integration capture belongs to exactly one of them.
`admitted-state` requires `--guide`, plus `--cards` for a repair subset. Before verifier launch,
read `references/report-draft-preflight.md` for card coverage; writer freshness alone is insufficient.

**Wave close.** Close the wave with `python3 <resolved-toolkit>/tools/codex_wave.py close --guide
<guide> --wave <N> --base <wave base> --records <records dir> --worktrees <worktrees dir>
--message-file <one per plan-order agent>`: it captures each launched worktree, commits that
writer's captured bytes there, proves the commit's tree difference equals the capture, then
cherry-picks each onto the primary checkout — whose HEAD it requires to equal the wave base first.
After the orchestrator's own integration commit, re-run it as `close --integration
--integration-base <HEAD before those writes>`: it re-captures every writer, captures the
integrator, collects the N+1 above, then runs the wave gate and the tier-honouring check
`start-impl/SKILL.md` names next, refusing on the first non-zero exit and printing each receipt's
owner, head and state. It commits nothing else and keeps no state store.

**Round close.** After the wave gate, the orchestrator's own half of the round runs through
`python3 <resolved-toolkit>/tools/round_close.py`, in this order: `integrate` (cherry-pick each
writer's producing commit, commit the integrator's staged bytes from the message file, take the
integration capture through `round_evidence.py capture`), `report` (render the implementation report
from a JSON facts file into the template `start-impl/SKILL.md` publishes, stage it by exact path and
run the staged-role dispatcher with `--execute --then-commit`), `stage-row` (append the stage
table's row), `observe` (write the ledger's `O(n)` row — the digest of the sorted open refs, its
cardinality, and the left and entered lists against the previous observation), `retain` (copy the
round's generated inputs into the repository) and `replay` (rehydrate the phase machine over those
registers and print the admission). Each step is its own subprocess whose exit status is read; the
first failing step stops the run and is named, nothing is committed once a gate refused, and a step
already in the tree is reported done rather than repeated.

`retain --round N --from <records dir>` copies that round's small generated JSON and text —
captures, collections, declarations, receipts and gate lines — under
`docs/cycle-state/evidence/round-N/`, refusing a file above 256 KiB and any name resolving outside
the records directory. Those copies are evidence a verifier on another host reads, never a state
store the guard derives from: no ref resolves through them, and a round whose records directory is
gone is retained as an empty round carrying one line that says so.

Publication classifies only flat `docs/cycle-state/evidence/round-N/<name>.json|txt|md`
files (also under the existing `docs/plumbrule/` root) as retained evidence, with positive,
un-padded `N`. The staged blob must be a non-executable regular file, at most 256 KiB,
readable UTF-8 without unsafe control bytes; JSON must be an object or array with unique
keys, finite numbers and at most 64 nesting levels. Executable modes, script shebangs
(including BOM-prefixed ones), recognizable Python programs and common shell command
signatures retain the integration gate, even in `.txt` or `.md`. These conservative
signatures can also select integration for a retained source excerpt; no arbitrary prose
is evaluated to prove it inert. Invalid or unreadable candidate data refuses publication.
Unrecognized paths and extensions keep their normal gate class. This data-only class keeps all Markdown,
integrity and lifecycle readers without selecting the toolkit's Python/shell/Node integration
block. A real executable or configuration change in the same staged set still selects that
block. Retained bytes neither become lifecycle state nor authorize any command inside them.

Here `re-measured output` means the returned byte set after its claims were checked, not a
repaired set: commit delegated bytes verbatim first as the writer's own commit. A defect found by
that re-measurement is repaired only in a second integration-writer commit together with the round
reports, never folded into the writer commit. After the verbatim commit, refresh the capture to
record `retained-clean`, then run `git worktree remove <worker-checkout>`; a capture stores object
IDs, so closing the workspace before that commit exists is forbidden. Resolve the delegated route
with `python3 <resolved-toolkit>/tools/codex_thread.py --resolve`: use the daemon-hosted
`<resolved-toolkit>/tools/codex_thread.py` route when watchability is required, and its explicit
`tools/codex exec` fallback otherwise; never let a bare `codex` chosen from `PATH` stand in for
either route.

**Wave-close pruning.** Once the round's verification commit lands, `codex_wave.py close --prune
--root <target-repository>` removes writer-worktree residue by rule: a worktree beyond the primary
checkout, or a `worktree-wf_*` branch, whose commit is an ancestor of `main` or patch-equivalent to
a commit on it (`git cherry` prints no `+`) is removed; one whose commit is unique is kept and
named in the round's registers, never removed by rule. A dirty worktree is reported and left alone;
a worktree checked out on a `wip/*`, `codex/*`, or `feat/*` branch is never touched — a parked
delivery is the ledger's business, not this rule's. This paragraph, together with the
`impl-save/*` tag sweep in `## Isolated workspace`, owns all three residue categories
`start-impl`'s Source-integrity template counts: worktree count beyond the primary checkout,
`impl-save/*` tag count, and `worktree-wf_*` branch count.

### Draft report preflight

When assembling or checking an editable lifecycle report, read `references/report-draft-preflight.md`.

### Code-owned capability preflight

The protected route is admitted by `tools/protected_runtime_record.py::preflight_launch` before
the verifier launch call. Its input is the normalized inventory of calls visible in the current
runtime and one explicitly selected call. The selected call must prove, through its own accepted
parameters and native receipt, explicit `accepted_model`, `accepted_effort`, `no_history_run_id`,
`admitted_writer_owners`, and `writer_terminal_evidence`. A model default, inherited effort,
generic agent API, or prose assertion is not capability evidence. `preflight_and_launch` runs this
check once and invokes the launch only for a `ready` route; a missing coordinate returns one
`pre-admission-blocked-v1` handoff with the exact `Receipt-producing launch call` and leaves the
launch uncalled. Native Claude and Codex records are read by the module's adapters and are the
only producer input for the canonical receipt; a caller-supplied receipt object is rejected.
Its CLI, `python3 <resolved-toolkit>/tools/protected_runtime_record.py --preflight <inventory.json>
[--selected-call <id>]`, prints that result and exits 0 for `ready` and `blocked` alike: read `status`;
a malformed inventory exits 1. Write the inventory outside the checkout, one entry per callable launch:
`{"launch_calls": [{"id": "workflow-agent", "selected": true,
"command": "agent(prompt, {label, phase, model, effort})",
"parameters": {"model": "<resolved model>", "effort": "<resolved effort>"},
"proves": ["accepted_model", "accepted_effort", "no_history_run_id", "admitted_writer_owners",
"writer_terminal_evidence"]}]}`; a call without both parameters is `blocked`.

### Protected dispatch payload

The prompt a protected verifier receives is generated and bound, never transcribed. `python3
<resolved-toolkit>/tools/context_packet.py protected-payload --context <launch-context.json>
--output <prompt.txt> --binding-output <binding.json>` reads the launch context's
`protected_dispatch` request — schema `protected-dispatch-request-v1`: the target `root`,
`toolkit_root`, `expected_base`, the ordered `source_paths` tuple, the mechanical `envelope` and
the `instruction` — refuses a target checkout that is not clean at `expected_base`, and writes
the complete plaintext payload: the canonical full prefix, a JSON dispatch envelope naming each
source path with its byte count and digest, and the task, which directs the reviewer to open
every exact original after native admission. Beside it goes the `protected-payload-binding-v1`
record: payload byte count and SHA-256, envelope, instruction and protocol digests, the exact
source tuple, and `native_message: opaque`. A `--task-class verification` launch of
`tools/codex_thread.py` takes `--prompt-file <prompt.txt> --payload-binding <binding.json>`,
admits host and role before opening either, and immediately before the transport call
recomputes both from the same request: a truncated prefix, a duplicated, reordered or extra
source path, a file changed after preparation, a missing binding, or a binding that no longer
matches refuses by name and starts no thread, while the complete payload reaches exactly one
call and its binding is retained as `dispatch_payload_binding` in the launch record.
For an implementation verifier, supply `before_verifier: <readiness.json>` in launch context;
`references/report-draft-preflight.md` defines the mandatory pre-dispatch check.
`tools/protected_runtime_record.py --dispatch-calls <calls.json>` copies that binding into a
`direct-protected-admission-v2` record, and `--validate <record> --root <target>` re-reads every
source row at `expected_base`, refusing a stale byte count or digest; a
`direct-protected-admission-v1` record stays readable as `legacy-native-opaque` and gains no
binding claim. The runtime's own stored message is ciphertext to this toolkit: no plaintext is
reconstructed from it.

### Original reads on demand

When selecting or consuming protected-dispatch-request-v2, read `references/original-read-on-demand.md`.

### Direct protected-admission record

A direct protected admission retains one complete **Markdown** record in the verification report's
exact `## Protected independent admission` section; it is not a sidecar, cache, registry, or an
inferred session property:

```text
schema = direct-protected-admission-v1
verifier_resolved_model
verifier_resolved_effort
admission_started_at
direct_launch_receipt = {accepted_effort, accepted_model, admitted_writer_owners, execution_owner, expected_base, issued_at, no_history_run_id, verdict_owner}
admitted_writer_rows = [{owner, terminal_state, final_head, joined_at, workspace_closeout}, ...]
```

That section contains exactly one lower-case `json` fence holding one canonical compact object:
duplicate keys, another fence, or prose substituted for a field is `BLOCKED`. Its sorted top-level
keys are `admission_started_at`, `admitted_writer_rows`, `direct_launch_receipt`, `schema`,
`verifier_resolved_effort`, and `verifier_resolved_model`; `schema` is exactly
`direct-protected-admission-v1`. The receipt's sorted keys are `accepted_effort`, `accepted_model`,
`admitted_writer_owners`, `execution_owner`, `expected_base`, `issued_at`, `no_history_run_id`, and
`verdict_owner`; each writer row's sorted keys are `final_head`, `joined_at`, `owner`,
`terminal_state`, and `workspace_closeout`; provenance rows additionally carry `terminal_receipt`.

`direct_launch_receipt` is the verbatim code-owned receipt of the direct launch, not report prose or
an implementation report. It supplements, never narrows or replaces, the existing complete
`mechanical_launch_envelope`. Its `accepted_model` and `accepted_effort` equal the separate
verifier fields; its nonempty `admitted_writer_owners` is the sorted, duplicate-free complete set of
launched implementation/evidence writers. `admitted_writer_rows` are sorted uniquely by `owner` and
their owner set equals that receipt set exactly: no missing, extra, duplicate, or shared row can
stand in for another writer, and no writer may be the execution or verdict owner. `expected_base`
and every `final_head` are full lowercase 40-character commit SHAs; every row has terminal state
`complete` or `blocked`, an RFC 3339 `joined_at` strictly before `admission_started_at`, and clean
`workspace_closeout`. `final_head` is bound to the writer's own terminal receipt, not the
integrated commit's SHA. The embedded `terminal_receipt` is the wave gate's canonical
`worker-terminal-receipt-v1`, including its `expected_base`, owner, cards, exact
`actual_changed_paths`, final HEAD, terminal state, collector status and closeout. The row's
owner, final HEAD, state and closeout must equal that receipt. Git proves the writer's base
is an ancestor of its final HEAD and the receipt's paths exactly equal that commit's changes.

For provenance admission every writer supplies that receipt. The verifier's admitted HEAD
must descend from every writer base; the bases have a common earliest member. The diff from
that base to admission must equal the union of terminal writer paths, and every delivered
path's mode, type and object ID (including absence for deletion) must match a producing
writer. Cherry-picks preserve this proof. Report and stage-table commits need their own
terminal evidence writers: no path class is exempt. `produce_record` reads Git at the
admitted state's `canonical_cwd`; report validation runs in that target checkout. A missing
receipt or either provenance half failing blocks by name. Historical rows without a receipt
retain the narrower rule: their final HEAD must equal the admitted HEAD; they cannot be mixed
with provenance rows or establish cherry-pick provenance.

Turn the collection into the verifier's state only with `python3
<resolved-toolkit>/tools/round_evidence.py admitted-state --root <target-repository> --collected
<collection.json> --guide <guide> --runtime <verifier runtime> --orchestrator-runtime <host runtime> --native
<verifier record> --execution-owner <id> --verdict-owner <id> --output <state.json>`; the command
derives every writer row from `writers` and
the verifier coordinates from that native record. A collected row carrying its code-owned
`terminal_receipt` and capture-derived `joined_at` needs no native writer record, including the
integration writer. If native writer records are supplied, enumerate each file with one paired,
repeatable `--writer-runtime <runtime> --writer-native <path>`; their writer rows are unioned and a
duplicate owner refuses.

The existing `Protected admission` line carries exactly one parseable, backticked value for each of
`resolved_model`, `resolved_effort`, `expected_base`, `no_history_run_id`, `execution_owner`, and
`verdict_owner`. Those six values exactly equal the direct record/current complete envelope; its
code-owned RFC 3339 `issued_at` exactly equals `admission_started_at`. A prior or copied receipt is
not reusable.

Runtime record map (measured 2026-08-26), re-measured 2026-08-31 against one live record of each
kind. The runtime's own records win; revisit this table whenever a harness changes. The verifier's launch receipt and a
writer's terminal record need not be the same file: a handover whose writers ran in an earlier
session, or in the other runtime, reads each side with that runtime's own adapter.

| Runtime | Launch receipt | Writer terminal record |
|---|---|---|
| Claude Code | `~/.claude/projects/<slug>/<sessionId>/subagents/workflows/<runId>/agent-<id>.jsonl`: `message.model` and top-level `effort`, both only on an `assistant` record, whose own `timestamp` is the issue instant. `agentId` is the fresh per-launch run id; the `sessionId` beside it names the parent history a no-history run exists to exclude and is never that run id. | The same `agent-<id>.jsonl`. It carries no `result` record — its record types are `user`, `assistant` and `attachment` — so terminal evidence is its last record: an `assistant` record holding a `text` block with a `stop_reason` other than `tool_use` returned; anything else did not. `agentId` carries owner identity and that owner's first-record `timestamp` carries join time. |
| Codex | `$CODEX_HOME/sessions/<YYYY>/<MM>/<DD>/rollout-*-<threadId>.jsonl`: every coordinate sits under `payload`, never at the top level — the `session_meta` record's `payload.session_id` is the run id, and a `turn_context` record's `payload.collaboration_mode.settings.model` (also mirrored at `payload.model`) and `payload.effort` are the accepted pair, with that record's `timestamp` the issue instant. | The same rollout JSONL's last `event_msg` whose `payload.type` is `task_complete` or `turn_aborted`; `turn_aborted` marks a writer that did not complete. A rollout is one session, so its `payload.session_id` is also the writer identity and the `session_meta` record's `timestamp` carries join time. |

Launch the fresh verifier with explicit model and effort selectors accepted by that launch call, and
retain its launch receipt. Pass both even where the call makes them optional. A configuration
default, inherited session setting, implementation rung,
or prose assertion never proves either verifier coordinate. If the runtime cannot expose the accepted
model, effort, receipt, writer set, or any equality/timing/HEAD fact, the report is `BLOCKED` before
semantic verification; it does not infer or degrade the missing value.

A later R2 verifier cites immutable R1 B0 only as prior evidence; it never copies, re-seals, or
treats it as its direct-admission record.

### Pre-admission blocked disposition

Before semantics, unavailable direct facts permit only:

```markdown
- **Missing admission coordinate:** `{exact direct-record or direct_launch_receipt key}`
- **Receipt-producing launch call:** `{exact selected preflight launch call}`
- **Protected admission:** `pre-admission-blocked-v1`
```

The missing-coordinate field occurs exactly once and carries one non-blank, backticked top-level
direct-record or `direct_launch_receipt` key; the receipt-producing launch-call field occurs
exactly once and carries the selected preflight route, never free text or an unselected call. No
direct section/JSON; real 40-hex `Commit`. Only nonempty `Card verification` table, empty
`Probe results`, nonempty `Falsifiability samples`, and Handoff follow. Card Outcome is
`not checked`, while Handoff State is `blocked`; Evidence is `Admission facts unavailable.`;
samples use one canonical no-measurement row/card. No other heading/prose, `IV-nn`, nonempty
`Findings`, expected effect, or semantic verdict. This abstention does not close, reopen, or
partially complete a card. An ordinary, malformed, post-semantic, or unmarked `blocked` Card
outcome remains an IV-required downgrade.
Unmarked reports use direct record above.

Closing redo's pre-freeze semantic tuple contains only the current tree and review checklist; any
prior-audit path/content blocks until fresh findings freeze. Later comparison is a distinct
post-freeze input, never smuggled into the fresh review launch.

All implementation/evidence writers join in a terminal state before protected measurement begins.
After that writer barrier, global gates that read one checkout's tree/index run serially on that
same tree: no same-tree global gate overlaps a writer or another global gate. Their exact ordered
logs remain evidence; an economy runner still cannot own their meaning or final verdict.

No commit may land between the last writer's terminal event and admission if its changes are
unaccounted for by terminal writer provenance. Integration may change the SHA while preserving
the produced tree; a report commit requires its own evidence writer and terminal receipt.
Recover with a fresh implementation report from a writer and collect the missing provenance,
then revalidate the complete union against the new admitted HEAD; never edit a committed report.

That barrier is a precondition its caller checks, not only a prohibition the verifier discovers
once it is too late. The caller is the session about to commit — the orchestrator integrating a
wave, or any other session committing into the same checkout while a protected verification is
pending. Before committing, that caller checks whether a protected verification is pending on this
checkout and whether its writers have already reached their terminal state. When both hold and
the proposed tree lacks terminal writer provenance, it refuses the commit and waits for admission
to finish or collects the missing writer evidence before retrying. The precondition stands beside
that repair and does not replace it. Once protected measurement starts, the checkout stays frozen.

Every generated worker prompt's mechanical envelope carries this exact sentence verbatim:

```text
When HEAD is the expected base and the tree is CLEAN, PROCEED; otherwise STOP and report blocked. Never run Git recovery or discard work.
```

## Orchestrating runtime and execution runtime

Two runtimes, not one, and this file has until now described only the first. The **orchestrating
runtime** is the session that reads the guide, resolves every tier, dispatches the cards, integrates
the result and owns verification. The **execution runtime** is the agent process that actually
implements a card — the runtime a card is dispatched to. They are the same runtime by default and
need not be: an orchestrating session may have a card implemented by an agent it launches in another
runtime, `codex exec` being the one such executor measured on this toolkit today. Step 1 detects the
orchestrating runtime and nothing else.

Nothing here weakens the routing already in force. `## Task-class routing policy` gives
`implementation` `advisory` authority with "verification closes", and `## Protected independent
admission` keeps `execution_owner` and `verdict_owner` distinct. A delegated card is an
implementation card whose execution owner is another runtime; its verdict owner is untouched, and
verification still closes it here.

- **Delegation scope.** Enabling delegation selects exactly one of two scopes and no third: **all
  implementation tiers**, or **`economy` and `standard` only**. The second is the scope in force
  whenever the operator enables delegation without naming one. Delegation selects the executing
  process, never the rung: a card delegated under either scope resolves the same model and effort
  its tier calibrates to, through the same advisory rows below and the executing family's own
  column, so no scope demotes or promotes a card's tier in either direction. The floors above are
  untouched by the choice — the `independent verification` and `outcome measurement` rows of
  `## Task-class routing policy` still read `never economy` under both scopes.
- **Both coordinates still resolve per card.** Delegation changes where the model and the effort are
  applied, never how they are chosen: resolve both through Step 2's rules against the *same*
  advisory calibration rows below, read down the executing family's own column, and apply them as
  that runtime's own per-invocation model and effort selectors. Delegation adds no tier, no column
  and no second calibration table, and Step 2's degradation, retry-rung and missing-coordinate rules
  govern a delegated card exactly as they govern a locally executed one.
- **The choice lasts one invocation.** The execution runtime and the delegation scope in force are
  named explicitly in the dispatching turn and are never inherited — not from a guide, a Goal
  package, `Start profile`, a previous guide execution wave, or a Review Cycle `run` directive, which authorizes bounded multi-agent
  orchestration and never a change of executor. `Start profile` admits exactly `default` and
  `promoted` and carries Goal-package identity alongside the severity floor and the admitted HEAD,
  so the executor is never carried on it; a third value there corrupts package agreement on resume.
  Exactly like the per-turn multi-agent opt-in in Step 2, an executor chosen in one turn supplies
  nothing to the next, and a turn that names none delegates nothing.
- **The workspace mode is unchanged and still resolved by Step 3.** A delegated execution runtime
  works in the workspace the orchestrating runtime gives it — isolated, shared, or the sequential
  fallback — under that mode's own commit rule. It never runs in a managed mutation probe checkout:
  a probe is a bounded gate, not a place to implement a card.

## Delegated execution

A guide wave launches delegated agents in parallel with one thread per agent and one worktree per agent, each with its own launch context; collection then takes N+1 captures (N agents plus the orchestrator).

A delegated runtime's returned values are a **claim set to re-measure, never evidence**: the
orchestrator's own independent re-measurement is the admissible reading, the same standing
`impl-verify` gives an implementation report. This binds the substance of what comes back; the
delegated-card bullet under `## What the implementation report and verification report must record`
binds the rung, and neither stands in for the other.

- Exit status `0` and well-formed output in the requested shape are not admission. Measured: one
  read-only probe returned two of three facts correctly and `VERSION=1.0.1` against a true
  `12.0.1`, having printed the correct value itself one command earlier; nothing in the reply
  distinguished the wrong field.
- Re-measure the **values**, not the delegated task — a cheap local command satisfies this.
- A card recording a delegated return without that re-measure is a defect this contract names.

A conforming delegated launch pins its sandbox explicitly, and **the task class decides which
value is admissible**: a launch that only asks a question or runs a probe pins `--sandbox
read-only`; a launch that produces artifacts pins `--sandbox workspace-write`; the widest value,
`danger-full-access`, is admissible for neither. A launch omitting the value its own class pins is
not conforming, and `.claude/settings.json` carries one grant per admitted value, so such a launch
falls outside every granted prefix and prompts. Two corrections measured on
this host: `approval: never` and `sandbox: danger-full-access` are **not** CLI defaults but settings
in the operator's own `~/.codex/config.toml`, so refusing
`--dangerously-bypass-approvals-and-sandbox` by name buys nothing; and passing the pinned value on
the invocation **does** override that config, proven by `zsh:1: operation not permitted: ps` in the
probe transcript. Nothing here reads or modifies that config — the override is on the invocation,
and a wider posture is an operator decision filed where the graph can see it.

A probe — a question, a smoke turn, a child-thread check — is the `economy` task class, and it
resolves its pair through the resolver exactly as a card does, never from a literal model typed
into a recipe: `resolve_codex_pair('probe', 'default', <catalogue>)` is that resolution, and
`--task-class probe` on either launch route performs it and pins the read-only sandbox above.

A probe or a read-only listing launches with a probe context that names no guide wave: its
`task_class` is that probe class, its pair is resolved through the resolver above, and its call
is recorded with `provenance` naming the probe, no wave being declared because a probe has none.
A protected verifier uses a guide-less `verification` context: argv and context name
`orchestrator_runtime`; context also names `execution_runtime`. Before log/socket access, the
registry admits only same-family pairs. Calls use `provenance: verification`, with no agent, wave
or declaration. The terminal driver supports Claude CLI and Codex; its phase-machine contract
owns collection, timeout recovery and host-only gates.

**A delegated runtime never commits, and the orchestrating session commits on its behalf.** A
linked worktree's `.git` is a pointer file whose index lock resolves to
`<primary-checkout>/.git/worktrees/<name>/index.lock`, outside the directory `--sandbox
workspace-write` makes writable, so `git add` exits 128 by construction. The orchestrator commits
the returned work itself, after re-measuring it under the claim-set rule above.

A conforming delegated launch pins model and effort explicitly on the invocation with `--model`
and `-c model_reasoning_effort=<resolved effort>`; the operator's config supplies neither.
Resolve the card's neutral tier in Step 2 and the dated CLI calibration under Advisory calibration.
The live catalogue and tier mapping fix both coordinates; this is an explicit resolution, never
config inheritance. Where an in-session Codex multi-agent call exposes per-sub-task model and
reasoning selectors, resolve and record both for each child rather than inheriting a wave-wide pair.
A `multi_agent` child's rollout is a writer row of its own: it carries its own accepted pair, is
read by `parentThreadId` from the root thread, and a launch whose children cannot be read refuses
`DELEGATED_CHILDREN_UNREADABLE` before any child row is admitted.

The delegated route requires at least **codex-cli 0.153.3**, the first version measured working in
this cycle; 0.151.0 refused the resolved model. This is the tested floor, not a claim about untested
intermediate releases. Before launch, run `python3 <resolved-toolkit>/tools/launch_preconditions.py
codex-preflight --catalogue <current model-list.json> --model <resolved model> --effort <resolved
effort>`. It reads the installed CLI version and refuses an unreachable resolved model before
launch as `DELEGATED_MODEL_UNREACHABLE`, naming the model and installed version. Missing or
incomplete catalogue data and an unsupported effort refuse too. Obtain the catalogue in this
dispatch from the active account's `model/list`, collecting every page, with no cached settings
substitute; the API exposes available models and accepted efforts
([App Server model discovery](https://learn.chatgpt.com/docs/app-server#list-models-modellist)).
The generator's `declare` also enforces this preflight. Do not launch on a refusal.

**The launch resolves the executable it runs, and never lets `PATH` choose.** A delegated launch
names its own binary; a bare `codex` cannot resolve the executable.
This section names which Codex binary to launch: the installer-managed standalone, not the npm
shim. This host carries two installs — an npm
shim at `/usr/local/bin/codex` and the installer-managed standalone reached through
`${CODEX_HOME:-$HOME/.codex}/packages/standalone/current/bin/codex` — and which one a shell resolves
depends on whether that shell inherited the installer's `PATH` edit. Resolve the standalone under
`CODEX_HOME`, run the version preflight against **that same** executable rather than against whatever
`PATH` answers, and record the resolved absolute path and its `codex --version` in the round record
beside the model and the effort. The grant stays repository-relative: no allowlist entry may carry
one operator's absolute home path.

**A delegated `codex exec` run is invisible to the local app-server daemon, and the binary is not
the reason.** Measured 2026-09-05 against the running daemon: `codex exec` exposes no `--remote`,
`--listen` or `--sock`, so it never attaches; `thread/loaded/list` — "Thread ids for sessions
currently loaded in memory" — returned `[]` for an exec run; and `thread/list` excludes exec runs by
default, because `sourceKinds` "when omitted or empty, defaults to interactive sources" while an
exec run is recorded with `source: "exec"`. Re-querying with `sourceKinds: ["exec"]` returns those
entries as `status: notLoaded`. Pinning the standalone binary therefore changes the version floor
and reproducibility of the launch, and changes nothing about what the operator can watch.

**To make a delegated round watchable, the daemon must host the thread.** The control socket at
`${CODEX_HOME:-$HOME/.codex}/app-server-control/app-server-control.sock` speaks the app-server
JSON-RPC protocol over a WebSocket upgraded on path `/`; `codex app-server proxy` relays raw bytes
and performs no upgrade of its own, so a client that writes a bare JSON line to it is disconnected.
A registering launch is `initialize` → `initialized` → `thread/start` → `turn/start`, consuming
notifications until `turn/completed`. The shipped client admits only `read-only` and
`workspace-write` in `thread/start.sandbox`; `danger-full-access` is refused. The model and effort
are pinned as `thread/start.model` and `turn/start.effort` rather than inherited. Nothing about the
evidence contract changes: the thread writes the same rollout JSONL, with the same `session_meta`
and terminal `task_complete` the writer adapter already reads, and `thread/read` returns that exact
rollout's `path` so the record is located rather than searched for.

**The control socket is uid-gated and carries no token.** Any process running as the operator can
open it and start turns that spend the operator's account. A client the toolkit ships for this route
is granted with the same argv-shaped pin, one grant per admitted sandbox value, as the `codex exec`
launch it replaces; a wildcard grant on that client is the same exposure as a wildcard
`Bash(codex *)` and is refused for the same reason.

The grant pins the model literally before the sandbox; its sandbox value remains the last token
before the trailing `*`. The invocation appends the explicit effort selector after that granted
prefix. Changing model requires its own exact grant; a wildcard model cannot pin a coordinate.

`--sandbox workspace-write` forbids process inspection, so tests that invoke `ps` can be refused
by the harness independently of product correctness. Measured here:
`tests.test_scratch_workspace_contract` and `tests.test_managed_probe_entrypoint_contract` fail
with `PermissionError: [Errno 1] Operation not permitted: 'ps'`; this is an instance of the denial,
not a fixed list of exempt modules.
A delegated runtime does not take the whole-tree verdict; the orchestrator runs the integrated
whole-tree gate outside the delegated sandbox and owns its verdict.
When a delegated gate is unavailable, report the refusal and its cause and continue; never convert
an unavailable gate into a card outcome or silently ignore a failing gate. Report every command
actually run and its exit status; the claim-set rule still requires the orchestrator to re-measure
every returned value. Delegated briefs assign targeted tests the sandbox can execute and leave
the whole-tree command to the orchestrator.

### Delegated capability floor

What may be delegated is a **declared property of the runtime**, not of the dispatching turn. A
protected call declares host and execution separately; the registry maps only the existing
`claude`/`claude-code` aliases to one family, while `codex` stays its own. Protected work requires
the same family. Five capability clauses, and no sixth:

- **Implementation may be delegated to any registered runtime.**
- **Probes may be delegated to any registered runtime.**
- **Guide authoring never leaves the orchestrator's own runtime.**
- **Verification never leaves the orchestrator's own runtime.**
- **Review never leaves the orchestrator's own runtime.**

`RUNTIME_REGISTRY` in `tools/round_evidence.py` carries each runtime's adapter, family and routing
properties; `admit_capability` reads execution plus the declared host. An **unregistered** name
reaches no branch, and a cross-family protected call refuses before reading native evidence. Thus
Codex verification requires a Codex host; a Claude-hosted Codex delegation cannot gain it.

## Step 1 — detect the runtime

Step 1 answers the orchestrating half of the axis above and only that half: it identifies
the runtime **this** session is, never the execution runtime a card is dispatched to.

Inspect what this session actually exposes, in this order:

1. **Every call that launches a sub-agent** — not "the agent API": a session may expose several,
   with different parameter sets. Enumerate them and record, per call, whether it accepts a
   **workspace-isolation** parameter, a **per-agent model** selector, and a **per-agent
   reasoning-effort** selector, plus the values each accepts right now. The choice of call is itself
   a tier-resolution lever: the weaker call silently drops a coordinate from every tier in the
   guide execution wave, and a finer one may charge for the control it adds — an explicit user
   opt-in, a different execution model or failure mode — a cost to state and weigh, never to avoid
   silently.
   One worked example per runtime the Step 2 tier-mapping table enumerates follows. Verify every
   one of them against the live session, not these sentences; parameter sets change without
   notice. A short answer is not evidence that the enumeration was done — the length of the answer
   is decided by the runtime, never by how quickly this step is discharged.

   - Claude Code today exposes two: `Agent` — per-agent `model` and workspace isolation, **no**
     `effort` — and `Workflow` — per-agent `model` **and** `effort`, plus deterministic
     orchestration, gated on an explicit user opt-in to multi-agent orchestration. Both `agent()`
     options are optional there and inherit the session when omitted; a protected launch passes both.
   - Codex today exposes `multi_agent_v1__spawn_agent` — per-agent model and effort selectors, and
     no workspace-isolation parameter — whose terminations `multi_agent_v1__wait_agent` collects.
     Both names are measured in this repository rather than invented: they appear in the
     `docs/learnings/session-learnings-20260829-1450-travelio-rw.md` and
     `docs/learnings/session-learnings-20260829-1502-travelio-gate-report-chain.md`
     retrospectives, and in this delivery's chapter-1 implementation report
     `docs/impl-guides/merged-review-v5-impl-guide-20260901-1244-impl-report-20260901-1411.md`.
     That report also records the limit to carry across: the call did not expose the model the
     orchestrating session was itself running at, so the model half fell to that session's default
     and was written down as a resolution instead of being left unsaid.
   - any other runtime exposes its own equivalents, and this file names none of them: enumerate
     the session's callable tools, record the three selectors per call exactly as above, and name
     in the implementation report the call actually used.

   Naming a launch call does not reopen this file's opening rule against vendor model names. A
   model name is a **value this file hands the runtime**: a stale one is sent, resolves a card one
   rung below its calibrated combination, and the report still reads as compliant. A launch call
   name is only a **string the session matches its own live enumeration against**: step (1) stays
   the authority, a stale call name matches nothing, and the session falls back to enumerating
   rather than to a wrong answer.
2. **The install path this skill was loaded from** — `~/.claude/skills/…` or `~/.codex/skills/…`.
   Corroborating evidence only; a symlinked skill can be read from either.
3. **The repository's entry file** is not a runtime signal here. This toolkit ships both `CLAUDE.md`
   and `AGENTS.md`, so their presence proves nothing about who is running.

If detection stays ambiguous after (1), **ask the user one question** and record the answer in the
implementation report. Never guess a capability — a wrong guess is discovered only after agents
have written to the wrong place.

**A concluded absence asks the same question, not a shorter one.** A session that concludes that
this runtime exposes no launch call at all is not ambiguous, so it never reaches the branch above:
it asks that same one question **before** recording the conclusion, and quotes in the
implementation report the enumeration that returned nothing. The two branches are not the same
risk. An ambiguous detection is discovered by whoever acts on it; a wrong negative is never
discovered at all, because a silently serialized guide execution wave still finishes and still
reports success.

## Step 2 — map the reasoning tier

Cards carry `**Reasoning tier:** high | standard | economy`, never a model name. A tier resolves to
**two coordinates — a model and an effort — and both resolve per card**, because the calibration
table below specifies combinations, not models. Resolve them against the options the launch call
chosen in Step 1 offers **in this session**:

Every guide records `**Start profile:** default | promoted`, even with zero `standard` cards.
`promoted` starts every present or future standard card at the next ordered rung. Only a standard
card projects `**Starting profile:** promoted`; disagreement with the guide, use on another tier,
or inference from difficulty is invalid.

| Runtime | Where both coordinates are applied |
|---|---|
| Claude Code | the chosen launch call's per-agent model and reasoning-effort parameters, using the values that call accepts right now |
| Codex | the collaboration or agent API's per-agent model and reasoning-effort selectors, using the values they accept right now |
| any other | the equivalent per-agent selectors on its agent API |

A coordinate the chosen call cannot carry falls to the rules below, never to silence.

Rules:

- Enumerate the accepted values at run time; do not carry a list in this file.
- `high` maps to the strongest generally available option, `standard` to the default one.
- `economy` maps to a cheap-but-capable option and exists only for well-specified, tightly scoped
  work — exact DoD, ≤3 files, revert-checkable tests — where the guide's precision and independent
  verification carry the quality burden. Never use it for planning or verification cards; when
  uncertain, keep `standard`.
- **An implementation card resolves downward: to the lowest tier that its own Definition of Done
  and revert-checkable tests can carry**, not to the highest tier its subject matter suggests. The
  rule is scoped to implementation cards alone; a planning, verification or outcome-measurement
  card is governed by the clauses around it and stays outside this one's reach, so no card of those
  three classes ever resolves to `economy` through it. Starting low is safe here and nowhere else
  because the escalation ladder below is its recovery: an implementation card that fails advances
  one calibrated rung on the evidence of that failure, once, while a card that starts too high is
  recovered by nothing. Where the DoD is loose, the file count is open-ended, or no test reddens on
  a revert, the card has not earned the lower tier.
- A verification card resolves at a rung at least as strong as the final tier/profile/model/effort rung
  used to implement the card, and never at `economy`.
- A **mixed-tier agent** is a plan defect the planner is required not to emit (`impl-guide/SKILL.md`
  Step 4). A bundle a plan knowingly kept and said so runs at the strongest tier among its cards —
  the `max()` a bare tier range hides — and the implementation report names the uplifted cards and
  the guide-execution-wave boundary the split would have cost. This is the only home of that rule;
  planner and executor cite it.
- A mixed-start-profile agent is the same plan defect: one agent resolves to one tier/profile
  combination. Default and `promoted` standard cards are distinct pairs. With per-agent model and
  reasoning-effort selectors, those pairs use separate agents in the same guide execution wave.
  Only a call with one session-wide tier puts them in separate guide execution waves.
- A guide execution wave that mixes **delegated cards** with a card whose tier the delegation scope
  in force does not admit is that plan defect at wave scale, and it splits into separate waves or
  refuses. The `max()` uplift above cannot resolve it: that rule uplifts a bundle *within one
  executor*, and those two cards cannot share an executor at all — `## Orchestrating runtime and
  execution runtime` scopes the pairing. Under the default narrow scope the unadmitted tier is
  `high`; under the wide scope every implementation tier is admitted and no such pairing arises.
  Demoting the unadmitted card into the delegated executor is forbidden. Promoting a delegated card
  to the unadmitted card's tier to keep the bundle together is forbidden too. A wave carrying no
  delegated card reaches none of this rule and behaves exactly as the two bullets above.
- **Choosing between launch calls is part of the mapping.** Where the session offers both a call
  that carries a per-agent effort behind an explicit user opt-in to multi-agent orchestration and
  one that does not: the turn already carries the opt-in → use the finer call and resolve effort per
  card; no opt-in and the plan spans **more than one tier** → **stop and ask** for it, naming
  exactly which cards resolve off-table without it; no opt-in and the guide execution wave is single-tier →
  proceed on the simpler call and **ask for nothing**, because nothing is lost. The opt-in is per
  turn and is never carried over from a previous guide execution wave. An active Review Cycle
  `run` directive explicitly authorizing bounded multi-agent orchestration is part of every driven
  turn and supplies that turn's opt-in. Merely emitting a condition in `plan-only` or standalone
  goal mode never does; a later explicit operator activation is a new run request and supplies the
  opt-in from that point.
- **A call that accepts a per-agent effort resolves the effort from the card's tier, exactly as it
  resolves the model.** Never a model picked per card against an effort picked per guide execution wave.
- **An inherited effort is a resolution decision, not a degradation.** Where the chosen call carries
  no effort parameter, the orchestrating session's own effort *becomes* the effort half of every
  agent it launches, and the orchestrator picks that session's effort. **That effort is a live
  value** — the one the session is actually running at, which the orchestrator reports and never
  infers from a configuration file: `~/.claude/settings.json` and its equivalents record a default,
  and the one measured resolution read `high` there while the session was running at `max`. Where
  the live value cannot be observed directly, **ask the operator** before launching (*Where a
  mapping is genuinely unknown*, below). **An operator answer that is not a value the chosen
  call's effort parameter accepts is not a resolution**: it is recorded verbatim and named
  explicitly as **off-scale**, the effort half then resolves to the strongest available option
  with the degradation stated — the same treatment an unmappable tier already gets — and the
  model half is resolved and named independently; an off-scale answer is never folded into the
  model half to make the row look resolved. Run the session at the effort the strongest tier in the
  plan requires; otherwise every agent at or above that tier resolves one coordinate below its
  calibrated combination while the report still lists a compliant-looking model. **A coordinate the
  chosen call cannot carry stays missing and is recorded; it never licenses substituting a different
  model to restore an on-table pair** — the within-row default and the collapse rule under
  *Advisory calibration* govern the model half. It applies only to models that accept an effort —
  one that rejects `effort` never acquires an implied value from this rule.
- **A rung resolves per launched agent, from that agent's task class, whether or not a card names
  it.** Every rule above resolves the tier of a card; a review, research or evidence fan-out
  carries no card at all, and the orchestrator still owes each agent in it a resolution it
  performs **before launch** rather than an inherited default. Read the agent's class off
  `## Task-class routing policy` and resolve that row: a read-only enumeration or
  evidence-gathering agent is `mechanical evidence gathering`, so it resolves to `economy`,
  `evidence-only`. The rule keys on the task class and never on whether the agent mutates
  anything — a cardless agent whose class is `independent verification` or `outcome measurement`
  resolves above `economy` under those rows' standing "never economy" even though it writes
  nothing, and a cardless agent of any other class resolves from its own row rather than falling
  to `economy` because it happens to be read-only. Where the chosen launch call cannot carry a
  per-agent rung, the rung every such agent inherits is **recorded as a resolution** in the
  implementation report, exactly as the inherited effort one coordinate over already is; a
  silence there is the same defect. A protected verdict owner inherits neither coordinate.
- **One session-wide effort is a constraint to check, not a default to accept.** Before launching,
  confirm its single value can express every tier in the guide execution wave; a single-tier guide
  execution wave needs no check.
  When it cannot, name which cards resolve off-table and to what — running off-table is an outcome
  the orchestrator states, not a failure that stops the guide execution wave.
- A tier that cannot be mapped **degrades to the strongest available option** and the degradation is
  recorded in the implementation report. A missing tier never fails the guide execution wave. This
  clause governs implementation-wave tier mapping; the `BLOCKED` clause governs protected
  verdict admission.
- **A card that fails is re-attempted one calibrated rung up, once.** `economy` advances to
  `standard/default`; `standard/default` uses a same-tier promoted rung when the advisory declares
  one, otherwise `high`; `standard/promoted` advances to `high`; and `high` uses its within-row
  alternative when one exists. One step per card per guide execution wave, never a retry loop: a card that fails at
  the top stays `failed` and is reported exactly as today. A verification card's ladder starts at
  its final implementation rung (the verification-card rule above). The ladder answers
  *difficulty* only — a failure caused by a plan defect (a missing dependency, a wrong path) goes
  back to the guide, not up a tier. The implementation report names the failed attempt, the step
  taken, and the failure as the escalation reason in its `Reasoning tier applied` field.
- Where a mapping is genuinely unknown, resolve it at run time or ask. Do not invent a capability
  this repository cannot verify.
- **The plan's tier is the launch value, not a suggestion.** Before launching, the orchestrator
  records, per agent, the `(model, effort)` pair it resolved that agent's assigned tier to — the
  `tier-resolution-v1` record `tools/tier_honouring.py` defines. At the guide-execution-wave
  boundary, `tools/tier_honouring.py` compares that declared record against each agent's own launch
  record; a difference **stops the wave**, naming the agent, its assigned tier, and both resolved
  coordinates. A guide execution wave whose recorded resolution and launch records agree integrates
  with no additional ceremony, and a deliberately uplifted bundle whose reason is recorded (the
  mixed-tier-agent rule above) is not a mismatch: that agent's assigned tier is the resolved one.
  This stays matrix-free — the pair a tier resolves to is still enumerated at run time; what is new
  is that the resolution is written down before launch and checked after it.

Capability requirements work the same way. `**Requires:** isolated workspace` means the card's files
would otherwise be written by two agents at once; if the runtime cannot provide isolation, use the
shared-directory path below or move the card into its own guide execution wave — do not ignore it.

## Advisory calibration (measured 2026-08-03; model update 2026-09-22; profile and family routing updated 2026-09-24)

This advisory names models. Step 2's enumerated values always win: use the strongest match,
record degradation in the implementation report; revisit on new families.

Opus 5.5 needs client v2.1.280+. Use its ID below or pin
`ANTHROPIC_DEFAULT_OPUS_MODEL`; check the `opus` alias and native record against it.
Admission/mismatch rules apply. Explicit table efforts override the API default, `medium`.

| Tier | Claude family ($/MTok in/out) | GPT-6 family ($/MTok in/out) |
|---|---|---|
| `high` | Opus 5.5 at `max` ($4/$20; `claude-opus-5-5`) or Fable 5 at `xhigh`/`high` ($10/$50) | Sol at its strongest accepted effort (`default`; $2/$10) → Astra at its strongest accepted effort (`promoted`; $10/$50) |
| `standard` | Sonnet 5 at `xhigh` (`default`; $2/$10) → Opus 5.5 at `xhigh` (`promoted`) | Luna at its strongest accepted effort (`default`; $0.10/$0.50) → Sol at its strongest accepted effort (`promoted`; $2/$10) |
| `economy` | Haiku 4.5 ($1/$5) — **no `effort` parameter; sending one errors** — or Sonnet 5 at `low` | Luna at its strongest accepted effort ($0.10/$0.50) |

### Delegated Codex CLI calibration (historical catalogue measured 2026-09-05; GPT-6 routing updated 2026-09-24)

The historical measured `model/list` catalogue contained seven models: `gpt-6-astra` (the catalogue
default),
`gpt-5.6-sol`, `gpt-5.6-terra`, `gpt-5.6-luna`, `gpt-5.5`, `gpt-5.4-mini`, and
`gpt-5.3-codex-spark`. That snapshot measured `gpt-6-astra`, but predates the GPT-6 Sol and Luna
routes below; it does not establish their availability or accepted effort values in a later Codex
CLI session. The current target identifiers are `gpt-6-astra`, `gpt-6-sol`, and `gpt-6-luna`.
Resolve each selected model and effort against that dispatch's complete live `model/list`; an absent
model or effort is a named refusal, not a fallback.

Resolve the GPT-6 targets through the advisory table's GPT-6 column and Step 2's live enumeration:
`high` routes Sol → Astra, `standard` routes Luna → Sol, and `economy` routes to Luna. The
catalogue-default label on Astra does not override that table. The round record carries the exact
effort token accepted at launch. A Codex in-session multi-agent launch may expose child `model` and
`reasoning` selectors per sub-task; use those coordinates only through Step 2's live capability and
resolution rules, and the code-owned resolver, the grants and the evidence contract admit each
child on the binding `## Delegated execution` states.

- Both `standard` arrows are ordered, never alternatives. Claude: default Sonnet 5 `xhigh` → sole
  retry Opus 5.5 `xhigh`; promoted starts on Opus 5.5 `xhigh` → sole retry high/Opus 5.5 `max`.
  Codex: default Luna → sole retry Sol; promoted starts on Sol → sole retry high/Astra.
- GPT-6 effort values are read from the active Codex call or `model/list`; do not carry the 2026-09-05
  GPT-5.6 effort catalogue forward. Record the exact effort token used.
- A runtime exposing neither family follows the generic rule: strongest available option,
  degradation recorded.
- **Within a row, the first-listed combination is the default unless an ordered promoted rung is
  shown.** Pick another alternative only for a named reason and record it with the resolved
  combination. A prior `failed` attempt is evidence, not prediction: it selects the next calibrated
  rung described above. At `high`, that buys `Fable 5 xhigh/high` over `Opus 5.5 max`; for Sol it
  buys the strongest accepted effort only when the initial call was constrained below it. A Sol
  call already at the strongest accepted effort promotes to Astra at its strongest accepted
  effort, the `high` row's own next calibrated rung. A failure at the top/Astra rung stays failed.
  The only other
  route to either high-row alternative is a card genuinely architectural or structurally unusual,
  or carrying complexity a careful reading cannot dissolve — redesigning a guard or a lifecycle
  contract is the worked example; being important, depended on, or verifying someone else's work
  is not. A reason matching most of a guide execution wave's cards is evidence the reason is too
  loose, not that the wave is hard: record it and re-measure the wording. No named reason or
  profile → first-listed.
- **A launch call with a model selector but no effort selector** collapses each combination to its
  model. Step 2 governs the effort half; the default/profile/failure ladder still selects the model,
  and the missing effort is reported rather than silently repaired.

## Step 3 — choose the workspace mode

| Runtime provides | Mode | Who commits |
|---|---|---|
| parallel agents **and** workspace isolation | isolated workspace | each agent, then the orchestrator merges |
| parallel agents, no isolation | shared working directory | the orchestrator only |
| no parallel agents | single-agent sequential | the single agent |

**Never fake isolation.** An agent told it is isolated will commit, tag, reset, and clean — in a
shared tree that destroys the other agents' work. State the real mode in every agent prompt, and
record the mode used in the implementation report.

The mode decision binds every parallel dispatch, verification included. A verification's mandated
staged re-run makes that checkout's index its measurement state, so two `/impl-verify` agents never
share one checkout: give each an isolated workspace or run them sequentially. State that choice in
the dispatch brief.

A launched agent inherits none of the orchestrator's environment knowledge. Its brief carries how
to resolve the required toolchain on `PATH`, each mandated gate's measured wall clock, and any
explicit command bound needed above the harness default; otherwise the agent re-derives them
before running a gate. A bound-kill is not a gate failure.

## Isolated workspace

Each agent gets its own checkout, so agents may share file scope. The worktree must be provisioned at
the expected base before launch. A provisioning harness may otherwise cut it from a stale
remote tracking ref — measured at 30 of 54 agents in one session — while the guide names a newer
local commit. Because the delegated sandbox cannot update linked-worktree Git administration, that
mismatch is a provisioning defect the worker reports blocked, never a recovery it attempts.

Every agent prompt must carry the `## Mandatory HEAD precondition` block below and both verbatim
blocks of this section — first the exact-base stop rule, phrased for the agent that runs it, then the
isolated setup/commit rule:

That commit block is carried only for a harness-managed card worker. It is not carried for a
delegated execution runtime: that runtime never commits, even when its checkout is isolated.

> Report `git rev-parse HEAD` as your first action, before any work, then report
> `git status --porcelain`. **Proceed** only when HEAD equals the expected base and the status output
> is empty. Any mismatch — including a clean ancestor or a divergent/ahead HEAD — or a **dirty** tree
> **stops** and reports `blocked`; do not run a recovery command or discard work.

> A fresh worktree materializes tracked files only. Gitignored build inputs such as `node_modules`,
> virtualenvs, and caches do not come with it. The launch brief names the project's own install
> command; an install failure is a reported blocker. Never copy or symlink those directories from
> the source checkout.
>
> You are running in an isolated git worktree. When all your work is done you MUST commit it with
> `feat: {workstream summary} [{card IDs}]`. Then:
> 1. `git status` — the tree must be clean; if a hook rejected the commit, fix and retry.
> 2. `git rev-parse HEAD` — note the hash.
> 3. `git tag impl-save/{workstream-letter} HEAD` — worktree cleanup deletes branches but not tags,
>    so this keeps the commit reachable.
> 4. Report the hash under `Commit:`. Never report a hash while `git status` is dirty.

For delegated closeout, the orchestrator commits the returned bytes verbatim, takes the refreshed
`retained-clean` capture, and then runs `git worktree remove <worker-checkout>`; the delegated runtime
does not run the commit, tag, or removal steps itself.

That per-writer removal is the only reclamation the boundary had, and the harness removes a worktree
of its own accord only where the agent left it unchanged — which a producing writer never does — so
the leak is exactly proportional to work done: measured on this host at the round-12 boundary, 32
abandoned harness worktrees held 2.5 GB, every one of them clean and integrated rounds ago.
`tools/wave_driver.py close` reclaims the finished wave's worktrees in its own `reclaim` step,
**after** integration and never before, and only where it can prove each one is inside the declared
harness worktree root — so it never removes a worktree it did not create — clean by that worktree's
own `git status --porcelain`, carrying no `locked` line in `git worktree list --porcelain`, and with
its HEAD an ancestor of the integration commit, so its bytes are already integrated. The step reports
the count and the reclaimed bytes; every worktree it keeps is named with the exact reason it was kept.

On finish, timeout, or crash recover in order: tag `git tag -l "impl-save/*"` (survives cleanup),
a hash `git cat-file -t <hash>`, branch `git log <branch> --oneline`, then directory; otherwise
declare loss/reimplement.

Merge with `git cherry-pick impl-save/A` (or hash); resolve conflicts in card scope before the next
merge. After the wave, run its wave gate, commit `chore: merge guide-execution-wave {N} [{card IDs}]`,
then delete tags. Before the next wave sweep leftover tags: confirm each is merged or superseded,
then delete. Report loss with agent, workstream, cards, recovery, and wasted duration.

Never wait for the merge phase. The wave commit remains mandatory before the next guide execution wave starts.

## Shared working directory

The safe path for a runtime without isolation. It is **first-class, not degraded**: it front-loads
the file-ownership discipline that makes an isolated guide execution wave mergeable at all.

1. **Declare disjoint ownership before launch.** Every agent receives an explicit list of the files
   it owns. No path appears in two lists — checked by `tools/launch_preconditions.py`. Cards whose
   scopes cannot be split go to one agent or to different guide execution waves.
2. **Ownership is a hard boundary.** Each agent prompt states its list and forbids creating or
   modifying anything outside it, including tests and docs it is tempted to fix.
3. **Shared files stay with the orchestrator** — `version.txt`, `CHANGELOG.md`, `CLAUDE.md`,
   `AGENTS.md`, and anything else no single card owns.
4. **Agents do not commit, stash, checkout, branch, or reset.** They edit their own files, run only
   the checks scoped to their work, and report.
5. **The orchestrator integrates serially** in a stated order, running the gates between
   integrations, and makes every commit.

## Single-agent sequential fallback

A runtime with no agent API still executes the guide: one agent takes the workstreams in dependency
order, one card at a time. The implementation report must say the guide execution wave ran
sequentially, so a reviewer does not later read the absent parallelism as lost work.

It covers **implementation waves only**. It never covers `/impl-verify`, `/outcome-review`, or
`/redo-code-review`: each is an independent measurement executed by a launched no-history agent;
where the runtime exposes no such executor the run ends `BLOCKED` rather than measuring inline.

## Cross-invocation concurrency

Everything above scopes to the agents of one dispatch. This is the invocation level: whether a whole
`/start-impl`, `/impl-verify` or `/outcome-review` run may overlap another. Two independent
dimensions decide it and their remedies differ, so answering only one both forbids something safe
and permits something that corrupts a measurement.

**Tree/HEAD collision.** Never let a commit land on the branch a running measurement is reading, and
never let two writers share one checkout. A measurement is the tree and index it was pointed at; a
commit, stash, checkout or staged re-run underneath it changes what it measured, and the report then
describes a tree that never existed. Stated as the rule a dispatcher reads: **two measuring runs
never share one checkout**, because each report's mandated staged re-run makes that checkout's index
the measurement state, so each run would read the other's uncommitted report as part of its own
subject. **Remedy: isolation** — one checkout per invocation, pinned to its own commit, and the
collision cannot occur; serializing the two runs answers this dimension too, at the cost of wall
clock.

**Machine contention.** Never run two full gate blocks at once, whatever checkout each sits in. The
gate block saturates this host: the suites starve each other and a bounded command dies on its
budget rather than on a defect, so the second run fails naming a timeout instead of the code. Stated
as the rule a dispatcher reads: **two full gate blocks never run at once regardless of checkout** —
the cause is the host, not the tree. Measured: a Node gate run overlapped by a second block expired
against its own named budget — the constant and the wall clock it was sized from live beside
`NODE_TEST_BUDGET_MS` and `COVERAGE_PACKAGE_BUDGET_MS`, so read the figure there rather than from a
copy here that would go stale. **Isolation does not cure this** — a second worktree buys a second
tree, not a second machine. **Remedy: serialization** — let one gate block finish before the next
starts.

| Invocation pair | Tree/HEAD collision | Machine contention |
|---|---|---|
| implementation beside verification | safe in separate checkouts; unsafe in one, and no commit may land on the measured branch | unsafe while both gate blocks run — serialize them |
| two verifications | safe in separate checkouts; unsafe in one, where each staged re-run makes that index the measurement state | unsafe while both gate blocks run — serialize them |
| two independent guides' attempts | safe in separate checkouts; the phase contract still decides whether each is legal | unsafe while both gate blocks run — serialize them |
| outcome review beside anything | safe in separate pinned checkouts, including scoped repair overlap | safe: it runs no gate block |

Read it by dimension, not by row: a pair safe on the left and unsafe on the right may still overlap
up to the moment its gate blocks would run together. Per-agent isolation inside one wave belongs to
`## Isolated workspace` and is not restated here.

## Mandatory HEAD precondition

The expected base is common to every mode; when its workspace can be checked differs by mode.
Inside an isolated worktree the sandbox refuses command substitution (`$(…)`) and Git's
directory-redirection flag (`-C`), so every command handed to an agent is plain and single-purpose.

1. **Before launching work in any mode**, the orchestrator obtains the
   **expected base commit** as the verbatim stdout of `git rev-parse HEAD` in that dispatching turn,
   pastes it without re-typing or expanding an abbreviation, and proves it resolves with
   `git cat-file -e <expected base>^{commit}`. Bare `git rev-parse --verify <40-hex>` is not proof:
   it exits 0 and echoes a well-formed SHA even when that object does not exist. The resolution
   command may print Git's failure diagnostic; its exit status is authoritative. This step obtains
   the base commit and nothing else: which workspace can be checked against it, and when, is rule 2,
   which is where isolated work is answered.
2. For shared-directory or sequential work, the orchestrator verifies the existing workspace
   before launch. For isolated work, no agent workspace exists until launch; the agent's first
   action there is plain `git rev-parse HEAD`, run inside and reporting its own workspace rather
   than the shared checkout. `tools/launch_preconditions.py` enforces the existing-workspace path.
3. The worker proceeds only when its reported HEAD equals the expected base and
   `git status --porcelain` is empty. Any mismatch — a clean ancestor, divergent/ahead HEAD, or
   unresolved value — and any **dirty** tree **stops** and reports `blocked`. The worker runs no
   repository-state recovery command and discards no work; the orchestrator must provision a new
   exact-base checkout before retrying.

Why mandatory, not just detected: in the 2026-08-02 attempt two of three agents sat at
`8c86eae` — a lineage-era commit missing the guide and `references/finding_guard.py` — and noticed
only because they looked. On 2026-08-17 it recurred and three of four workstreams wasted 547,175
subagent tokens. The 2026-09-09 linked-worktree measurement pinned in
`tests/test_runtime_execution_contract.py` then showed every candidate state-changing command
refused on Git-administration locks under the delegated sandbox. Exact-base provisioning therefore
belongs before launch; a stale base produces plausible work against the wrong code and cannot be
repaired safely by the writer.

## What the implementation report and verification report must record

- the detected runtime, and how it was detected (or that the user was asked);
- which sub-agent launch call was used, and why, when the session offered more than one;
- the workspace mode actually used;
- the tier applied per workstream, resolved to a **named model and a named effort**, and whether
  that effort was per-agent or inherited — never the word "inherited" alone;
- any tier that degraded, any card that resolved off-table, and the cards uplifted by a
  knowingly-kept mixed bundle, each with what it resolved to;
- the HEAD each agent reported, and any mismatch and its resolution;
- for a **delegated card** — an implementation card whose execution owner is another runtime — the
  exact launch receipt and writer terminal record the `Runtime record map` above names for that
  execution runtime, cited by that map's row for the runtime, and the model and effort **that record
  actually carries**, never the pair the plan requested. A report naming the requested pair where
  the record carries another is a defect of the report, not of the implementation. Cite the row; do
  not restate the path it holds, which would become a second copy of the map ageing independently;
- a verification report additionally records the final implementing rung it read from the
  implementation report — tier, start profile, named model, and named effort — with `not stated`
  for each missing component; an unreadable rung is an abstention, not a failure.

## Admission refusal diagnosis

An admission refusal must leave with a repair in it. `collect` still refuses a writer whose bytes no
agent line admits — the guarantee is unchanged — but `--diagnose` makes it emit a
`collect-ownership-diagnosis-v1` record naming the writer, the unadmitted paths, the cards whose own
instructions name them, and the minimal edit that would admit them: which agent line's files cell,
and which card's `#### Scope`. This belongs with `### Generated round inputs` above; it is written
here because that section sits before an anchor `tests/test_runtime_execution_contract.py` pins by
character offset.

After the last card review/correction and before committing the guide, recompute ownership,
dependencies, agent lines and the execution table from final card scopes. For every agent wave,
run `python3 <resolved-toolkit>/tools/round_evidence.py plan-admission --guide <guide> --wave <N>`.
It reads the final plan alone and refuses a Scope path its own agent line omits. A later card edit
invalidates that read; `declare` repeats the same admission before resolving launch calls.
Repair the editable plan, never launch with revised cards and stale agent lines.

Both forms take `--failure-register <register> --observed-against <artifact or commit>` and append
the diagnosis as one row of the run's failure register, by the same append a human writes. The
register's rules in `references/continuous-mode.md` hold: append-only, and complete or not written —
an entry that cannot name all four of its fields is not written at all, and a refusal to write one
never masks the admission refusal it was recording.
