# On-demand implementation report and delegation detail

Read this file only when a corresponding heading in `references/runtime-execution.md` points to
it. That reference remains the authority for routing, floors, and live coordinate resolution; this
file holds the longer procedures needed only for report authorship, Claude Workflow delegation, or
the delegated Codex CLI calibration.

## Implementation report authorship

An implementation report's input facts JSON carries the native author record under the
`authorship` key. `round_close.py report` embeds it as a single JSON fence under the report's
`## Implementation report authorship` section, using schema `implementation-report-authorship-v1`.
The embedded section is report content, not a separate state store.

### Draft and sign

The final author gathers the evidence from durable wave/workstream records, close-round's recorded
readings (the `required-readings.json` the signer already receives), gate logs, and Git; decides
identities, outcomes, deviations, warnings, and Handoff State; and signs the report. The author does
not clone the repository or re-run unit tests, DoD readings, or mutation probes — independent
re-measurement belongs to `/impl-verify`. Claude authors follow the standard/default or higher
judgment route. Codex signers launch with the exact economy pair while retaining their `final`
authority and outcome-derived tier/profile floor. Each author then passes `round_close.py preflight`
and `finding_guard.py check`.
For each attempted card, record its literal `Read how` command and full literal result measured at
the report's `Result` commit in that card's `Card results` Evidence cell or detailed `### IMPL-nn`
section. Before signing or committing the editable draft, run
`round_close.py preflight --required-readings <readings.json>`; the same readings list is required
by the signer below. The author's last preflight before returning adds `--staged-gate`, per
`references/report-draft-preflight.md`; the signer brief carries that step.

Run `round_close.py report-kit` after the final close. From the guide, run directories and collections
it fills every value the records hold into `facts-draft.json` and writes the single author's brief and
route-bound launch script. The author answers only the open values, in `judgment.json`, and runs
`report_kit.py sign`, which refuses an unanswered value, renders the report and runs its publication
gate. `wave_driver.py publish <report-kit directory>` then records the native launch, commits the report
and launches the verifier. The steps below are what those commands run.

Resolve the author before launch with
`round_close.py report-route --role signer --runtime claude-code|codex`. It resolves the canonical
pair through the existing route authority and returns the resolution to bind to that launch.

The author's report draft has no drafter record. Render it with
`round_close.py draft --facts <facts.json> --artifact-path <report path>`, and pass that draft as
`--report` to `report-kit` and `report-author` so the route and record use its card outcomes. The
author's `report-author` output replaces the draft facts' `authorship` value. `sign()` and the
report reader derive the one-author class from the signed report's bytes, never from a caller flag.
The one-author class uses at least the `standard/default` judgment floor; a lower route is refused
`REPORT_SIGNER_BELOW_FLOOR`. Codex's economy signer pair does not lower that tier/profile floor. A
route or record resolved without a readable outcome map keeps the runtime floor. Existing committed
reports with drafter and signer records continue to validate.

The signer runs `round_close.py report-author --role signer --resolution <resolution.json>
--native <launch-record> --draft <draft> --artifact-path <report path> --decisions
<decisions.json> --required-readings <readings.json>`. The required-reading list is defined in
`references/report-draft-preflight.md`. Its decisions JSON names `signer_run_id`, the signer launch's own run ID (the
`no_history_run_id` its native launch record yields), and `card_outcomes`, exactly the
card-to-outcome map the draft records. `report_sha256` may be omitted: `sign()` computes and binds
it, and a supplied value that differs is refused `REPORT_SIGNATURE_STALE`. Before signing,
`report-author` runs report preflight and the finding guard against the exact candidate. The digest
is the SHA-256 of the report with the embedded `## Implementation report authorship` section and
`## Runtime cost receipt` removed, the remaining text's trailing whitespace stripped, and one final
newline added; the exclusions prevent a circular digest. Publish with `round_close.py report` from
the same facts, the signer's `report-author` output replacing the drafter record under
`authorship`. Unsigned drafts and stale or incomplete decisions are refused for publication. A
committed signed report retains the contract and launch evidence under which it was signed; later
calibration edits do not rejudge that report. The signature's `contract` identity contains
`toolkit_commit` and `runtime_execution_sha256`. A report reader verifies the recorded digest
against `references/runtime-execution.md` at that commit. A head-correction successor is judged
against its signed predecessor's recorded contract; a consumer repository without the contract in
its own history uses the same verified signing identity. Invalid or unavailable identities refuse
as `REPORT_CONTRACT_IDENTITY`.

### Delegated workstream report fields

For a Claude Workflow delegated workstream, retain these four report fields:

1. The mechanical launcher's ID and observed model/effort; a direct run, which has none, names
   `direct-runner`.
2. The executor model and effort from its `.out` record.
3. Both `CODEX-EXIT` and `WRAPPER-EXIT`, with the executor's token usage.
4. The integrator table with its fresh per-card tests and resulting commit.

## Claude Workflow delegated pipeline

Claude→Codex uses `wave_driver.py prepare` and the cycle act, not `codex_wave.py`. Normal Workflow
progress, `/workflows`, results, and the journal track each pipeline. The launch instant and
`WORKFLOW_LAUNCH_INSTANT_REQUIRED` refusal are defined at
`references/runtime-execution.md` → `### Claude Workflow delegated pipeline`.
The launcher label is `impl:<workstream>:<tier>:codex-<model>-<effort>`; later Workflow stage labels
are `<role>:<workstream>:<tier>/<profile>`.

Name durable briefs, logs, markers, and tables in launch input; never use temporary storage. Codex
briefs omit Claude-only parameters. The pinned sandbox may deny a capability a check needs; the
Test scope runner leaves that check pending, and refusals are reported verbatim. The round record/report retain the four fields listed under
`### Delegated workstream report fields`. Other orchestrators keep their native/CLI paths.
On the host, `python3 <resolved-toolkit>/tools/workflow_codex.py toolchain-rules --program <name|path> …` writes
`${CODEX_HOME:-~/.codex}/rules/plumbrule-toolchain.rules` with one whole-program allow rule per declared program (G-173).

### Direct runner

A new delegated wave has no launcher: its stages are `integrator` and `fix`, and each executor spec
carries `"runner": "direct"`. `wave_driver.py prepare` writes `launch.workflow.js` as a guard that
throws `DELEGATED_EXECUTOR_NOT_RUN` and returns `executor_runner`, the exact command to run first.
A coordinator who launches the guard meets that refusal, and no stage starts.

`workflow_codex.py run-wave --run-dir <run_dir>` is that command, run as a background shell command
so no Claude turn waits. It captures Claude model evidence before it starts anything, then starts
every executor concurrently, except one whose `.started` or `.done` marker exists: a re-run
reattaches and launches nothing. Python waits, not a Claude stage; a wrapper that ended without
`.done` is published as a `CODEX-EXIT=NOT-COMPLETED` receipt with its digest. Each receipt is then
classified `ready`, `no_delivery` (an empty delivery whose report marks every card measure-only is
`ready`) or `failed`. A rollout binding failure names `workflow_codex.py rebind`, after which a
re-run renders again. The render is `launch.workflow.js` over every ready workstream, beside any
native writer in the launch input, with the model evidence read at render time: each `integrator`
starts on its own prompt, with no `.out` relayed, and `fix` follows a `blocked` executor, an
integrator `REMEASUREMENT=FAIL`, or an executor `FAILED` card the integrator's return does not
clear with `REMEASUREMENT=PASS`. Exit 0 renders, 1 reports a failed
workstream and 75 reports `--max-wait-seconds` expired with executors still running.

`workflow_codex.py collect` and wave close read `.out` and `.done` from disk and need no
`.launcher-return.txt`; a digest that no longer matches is `DELEGATED_RETURN_INCOMPLETE`, and close
records `launcher_model` as `direct-runner`. `wave_driver.py retain` keeps `integrator` and `fix`
transcripts only, and `stage_due` reads the published receipt where a launcher run reads its
launcher: no-delivery stages go to `not_run`, and a due stage without its transcript refuses
retention by name. A direct run's session proof is anchored on its `integrator` record, because
nothing else ran in the dispatching session: another session is `EXECUTOR_INVOCATION_MISMATCH`.
`workflow_codex.py resume` starts a direct run at `integrator`, and refuses `--from-role launcher`.
The launcher, `wait` and three-stage text in the sections around this one describes a run
prepared with a launcher, which retention, close and honouring still accept unchanged.

### Prepare and retain

`wave_driver.py prepare --install-command <command|none>` copies the declared setup command to every
writer brief as `install_command`; setup failure blocks that writer, and `none` is an explicit no-op.
For a delegated Codex run, the repeatable `wave_driver.py prepare --codex-writable-root <dir>` flag
needs the cycle act; without it prepare refuses `EXECUTOR_CHOICE_REQUIRED`. `wave_driver.py`
carries each root in executor context, and `workflow_codex.py` passes it to Codex as
`sandbox_workspace_write.writable_roots`. A relative root, or one that contains or lies inside the
repository's Git common directory, is refused as `DELEGATED_WRITABLE_ROOT`. An install command
configured to use one package-manager cache under such a root, outside the writer worktrees, can
then share that cache across writers instead of a dependency copy per worktree (OP-09: about 1.4 GB
per worktree; a full disk killed a writer). The flag grants write access; it does not choose or
configure the cache.
The launch input records the launching session's observed `session_effort_override` when present:
the value of `CLAUDE_CODE_EFFORT_LEVEL`, the one override that replaces a requested effort.
`CLAUDE_EFFORT`, the session's own exported effort, replaces no requested effort and is not read.
Prepare refuses `WAVE_DRIVER_SESSION_EFFORT_BELOW_REQUEST` when the override is below a Claude
launch's requested effort, and `WAVE_DRIVER_SESSION_EFFORT_UNPROVEN` when the model evidence cannot
order the two efforts.
When an executor choice selects a delegated pipeline, `WAVE_DRIVER_MIXED_WAVE` refuses a run that
also contains native Claude writers; prepare the native and delegated cards in separate `--cards`
runs.
Omitting all three of `--executor-choice`, `--cycle-invocation` and `--orchestrator-runtime` prepares
a deliberate native writer, even for a card in an `economy+standard` act's scope (G-174): the act binds
the delegated dispatches, which cite it, and its scope never restricts native children of the current runtime.

On a native Claude launch, `wave_driver.py prepare` provisions one clean detached Git worktree per
writer at the exact launch base as `<run>/worktrees/<workstream>`. The native writer call names that
path as both `worktree` and `cwd`. The Workflow tool ignores `cwd` and resets the shell's directory
between calls (measured 2026-10-10), so the brief tells the writer to start every command with
`cd <worktree> && ` and check `git rev-parse --show-toplevel` against that worktree.
`claude_models.py refresh` makes one bounded, headless Claude call and captures the refreshed native
model-catalogue cache. If no fresh cache is available, capture refuses
`CLAUDE_MODEL_EVIDENCE_REQUIRED` and names both routes; run them from the installed toolkit as
`python3 <resolved-toolkit>/tools/claude_models.py refresh` or
`python3 <resolved-toolkit>/tools/claude_models.py record-probes --workflow-dir <dir>`.
`record-probes` derives probe rows from native assistant transcript fields and emits JSONL; it does
not infer model or effort from a brief. `wave_driver.py retain <run-id> --workflow-dir <dir>` binds
each transcript using its first user record that carries a generated prompt, then matches the brief
digest and retains the transcript; a missing or ambiguous completed match refuses retention. Repeat
`--workflow-dir` to include the original Workflow directory when a resume runs in another session.
A Workflow-tool resume into the same directory is read from its journal: a stage started again
under the same `key` after its earlier start ended is that stage's next attempt.
For a delegated pipeline, the starting launcher's transcript is the launcher record; a reattaching
launcher transcript is kept beside it. A resumed stage transcript replaces that stage's kept record,
preserving the earlier record as `<stem>.<role>.attempt-<n>.jsonl`; stages before the resumed stage
keep their existing record without needing a transcript in the new Workflow directory. Different
transcripts for one stage attempt still refuse. The starting launcher's transcript proves which
session started the wrapper. For a delegated pipeline, the end verdict comes from the launcher's
last attempt transcript, including a reattach, read with the generated pipeline's own launcher
checks, which `stage_due` reads too. When that attempt shows no delivery, each later stage without a transcript is listed in the returned
`not_run` field with reason `DELEGATED_NO_DELIVERY`, and a later stage that has one refuses
retention; an attempt that ends the pipeline with `DELEGATED_EXECUTOR_FAILED` lists them with that
reason the same way. Each such stage is judged by `stage_due` itself over the launcher record retain
keeps: a stage it still owes (after `workflow_codex.py rebind` republished a delivering receipt, or
once a resume was rendered through it) goes to the returned `owed` field with that reason instead, and
the records are still written. An incomplete launcher return ends nothing, so each later stage still
needs its one match.

### Wait, resume and attribution

The mechanical launcher resolves the canonical newest economy model/effort and reads no
implementation files. It copies the Codex brief byte-for-byte and starts `tools/workflow_codex.sh`.
It waits with `workflow_codex.py wait --spec <spec> [--seconds N]`; the parser defaults to 50
seconds, and `N` must satisfy `0 < N <= 60`. An out-of-range value refuses with
`DELEGATED_WAIT_BOUND`; exit 75 means the run is still incomplete when that bounded wait expires.
`--rounds N` defaults to 1 and must be positive, and `N × --seconds` must not exceed 540; the wait
repeats the bounded check up to N rounds and exits 75 only after every round expires.
After a delegated launch, the orchestrator runs `workflow_codex.py threads --spec <spec>` to open each worker's thread.
If the wrapper is gone while `.done` is absent, the wait returns a terminal stdout receipt with
`CODEX-EXIT=NOT-COMPLETED`. The Workflow launcher remains the visible waiter and returns the wait
command's complete stdout verbatim. If its turn ends before `CODEX-EXIT`, the generated launcher
reattaches to that same run and brief, bounded by its retry limit, and refuses when no complete
return is published; it does not start a second execution.

An interrupted delegated run, whether a Claude stage stopped while its executor runs or after it
published, is recovered by rerunning the same prepared `launch.workflow.js`; the `.started` and
`.done` markers make each launcher re-attach to its executor instead of starting a second one.
`workflow_codex.py status --spec <spec>` names each workstream's state first. `workflow_codex.py
resume` keeps its own purpose, re-rendering stages from fresh model evidence.

For an interrupted native Claude writer wave, stop the original Workflow, run
`wave_driver.py resume <run-id>`, launch the script it prints with the real `args.launchedAt`, and
name both the original and the new Workflow directory in `close-round`. The command refuses a
delegated, native Codex or Antigravity writer, a run that never launched or whose writers all
returned, a report its journal does not record, a missing or superseded reservation, a changed
brief, protocol, pair or session effort, a moved worktree or a change outside the writer's files,
and missing, expiring or no longer admitting model evidence, naming the route in each case.

The wrapper pins `codex exec` model/effort, `workspace-write`, network/shared roots, workstream
worktree, stdin brief, `--json`, and last-message output. It retains the native rollout and writes
`.out` with `CODEX-EXIT`, `WRAPPER-EXIT`, observed model/effort, sandbox, usage, and final message,
then writes the digest to `.done`. Missing exit, marker, or matching return refuses collection or
close with `DELEGATED_RETURN_INCOMPLETE`.

`workflow_codex.py rebind` repairs only a published successful executor whose native rollout binding
failed; it does not relaunch the executor. `workflow_codex.py resume` re-renders retained stages from
fresh Claude model evidence and compares their role, brief and model/effort route. A changed route,
including a resume that crosses a Claude model release, is refused as `DELEGATED_RESUME_ROUTE`; use
a successor run. `tools/tier_honouring.py check` refuses an unkept stage record as
`STAGE_RECORD_MISSING` unless the kept, readable delegated run shows that the stage never ran.

The fresh integrator runs every card's targeted tests and commits the executor's bytes per card,
splitting a shared file by hunk. Its table is
`| Card | Kind | Command / reason | Exit | Observed | Commit | Measured at |`. `Measured at` is
the full commit inside `base..HEAD` where that test was taken; it may be shared. `Commit` names the
card's own commit carrying its bytes (its executor commit, or a stage's fix commit for that card),
or `none — record-only` for an explicit measure-only card. The executor's card commits carry
`Executed-by: codex <model> <effort> (delegated)`; a commit holding only a stage's own bytes carries
that generated stage's `Fixed-by: <model> <effort> (delegated <stage> stage)` line, never both.
Every card needs its own `test` or `no-test-owed` row. Card readings belong to `close-round --final`,
which records each card's guide-time readings in `required-readings.json`, and to the independent
verifier, which re-measures every card. Only the fix stage's own rows may use a `control` row, in
the form `| Card | control | <exact command> | <integer exit> | <observation> | <card commit or none> | <base or full commit inside base..HEAD> |`; it satisfies neither row requirement and never makes remeasurement fail. An unchanged worktree result is
`DELEGATED_NO_DELIVERY` and cannot be closed as delivered. The pipeline has three stages, launcher,
integrator and fix, and no reviewer: the integrator runs at the card's own resolved tier pair with
an explicit effort, re-runs the pending checks and every failing check of a `FAILED` card, and ends
its return with `REMEASUREMENT=FAIL` when any re-run check exited non-zero, missed its card's
expectation or was not run, or the executor ended `blocked`, or `REMEASUREMENT=PASS` otherwise. The
fix stage, at that same pair, starts after a `blocked` executor, an exact `REMEASUREMENT=FAIL` line,
or an executor-declared `FAILED` card without `REMEASUREMENT=PASS`; a passing re-measurement ends
the pipeline without it, so a card that failed only at the sandbox is cleared and gets no
redispatch. `impl-verify` is the one review, and independent
verification owns closure.

Wave close writes each admitted workstream's receipt into its run's `close.json`. Its `commits` rows
carry `commit`, `card`, and `attribution`; `partial_result` carries `status` (`complete`, `partial`,
or `refused`) and the named workstream refusals. A shared `Fixed-by` commit has `card: null` and a
`cards` list naming every integration card that references it. If no delegated workstream is admitted, close
refuses before integration and preserves those reasons in `close.json`.

### Single-pass wave close

`wave_driver.py close` executes its ordered close steps in one pass: `integrate`, `reclaim`,
`commit`, `collect`, `gate`, and `honouring`.
Installation remains the release step's `./install.sh`.
`--cards` selects the exact card set; `--closed-by CARD=SIBLING`, `--integration-path PATH`, and
`--integration-repair PATH=REASON` preserve sibling closure and integration-path evidence for
collection. `reclaim` removes only clean, unlocked
worktrees proven to belong to the run and integrated at that HEAD, and records the reason for each
worktree it keeps. `honouring` calls `tier_honouring.py check` with the run's prepared
`tier-resolution.json`, writer records, wave and selected cards.
`round_close.py integrate --wave N` gives each wave integration capture the default owner
`orchestrator:integration-wN-<12 hex commit>`, so captures from separate commits can be collected together.
`close-round --collection <earlier-wave-collect.json>` also records each first-parent operator
commit after the latest earlier integration head as `orchestrator:operator-act-<commit>`, with
that commit's exact changed paths in `operator-acts.json`; the handover carries earlier,
operator-act and current-wave collections in order.

`round_evidence.py capture --lost <reason>` records a declared writer loss only when its workspace
is clean at the expected base. It creates a blocked capture with no paths; collection normalizes
that bounded shutdown to a terminal receipt. Optional `--record` bytes are retained by digest and
are never interpreted as a writer return.

`round_evidence.py capture --unadmitted <path#Decision>` is a last resort under a committed,
approved operator act naming the guide, cards and commits. The implementation report carries one
deviation line per recovered card in the exact shape under `## New Patterns This Guide Introduces`,
with tier, model, effort and cost recorded as `unknown`.

### A product path outside the agent line

A dirty card whose remaining change lies in a product path its agent line's files cell does not
admit keeps the committed guide and takes an `--integration-repair` adoption, the route
`references/measurement-corrections.md` leaves to it. Ownership is an exact path or a `dir/` prefix
of the path's current name, so a file a sibling card moved out of a Scope directory is outside too;
a recorded rename maps nothing. `plan-admission` and `declare` compare the card's `#### Scope` with
its agent line only, so they admit the launch without seeing the path. Name the path and its reason
to the writer through `prepare --decisions`. The `collect`, `close` or `close-round` that collects
that writer refuses its bytes until each such path is passed as `--integration-path P
--integration-repair P=REASON`; the collection then records writer, agent, path and reason under
`integration_adoption`, and the implementation report lists each adopted path as a deviation. A
change that needs another card or layer takes a target-IV replan whose card's Scope names it.

An orchestrator integration commit between two waves is adopted the same way by the next close and
`launch-verify`: each non-lifecycle path of its own diff takes `--integration-path P
--integration-repair P=REASON` whose REASON names that commit by at least 7 hex digits.
`launch-verify` and `launch-outcome` apply the same rule to the gap: such a commit is admitted
when that adoption, a `landed` row, a kept act's
declared gate commit or an admitted `Inline-repair:` trailer covers it, and refused otherwise.

## Delegated Codex CLI calibration

This continues `references/runtime-execution.md` → `### Delegated Codex CLI calibration`; the
advisory table, Step 2, `## Delegated routing authority` and `## Delegated execution` named here
are that file's.

Use `gpt-6.1-terra:low` for economy, coordination, research and drafting, probe,
mechanical evidence and signer. Standard uses `gpt-6.2-sol:low` and `gpt-6.2-sol:medium`
in profile order. High uses `gpt-6.3-astra:high` and `gpt-6.3-astra:xhigh`. The retry
`gpt-6.3-astra:max` needs a failed high/promoted predecessor and exact card-scope proof.
It keeps high/promoted metadata and carries its retry record.
These pairs grant no executor opt-in; the cycle's executor act under `## Delegated routing
authority` does. Service-tier overrides remain independent of reasoning effort.

Already committed launches and signer records continue to resolve through their recorded
calibration. The scoped Claude report drafter remains Sonnet 5.6 `medium` for reliable transcription;
its reason and approval remain in `references/runtime-execution.md`.

The GPT-6 column governs routes, never the catalogue-default label. Record the exact accepted
effort. Codex child `model` and `reasoning` selectors follow Step 2's live capability resolution;
the resolver, grants and evidence contract admit each child under `## Delegated execution`.
