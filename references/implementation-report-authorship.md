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

The evidence-only drafter assembles a complete draft from durable wave/workstream records,
integrator readings, gate logs, and Git. Identities, outcomes, and deviations remain proposals.
The drafter follows the calibrated report-only route and recorded operator reason, then passes
`round_close.py preflight` and `finding_guard.py check`.
For each attempted card, record its literal `Read how` command and full literal result measured at
the report's `Result` commit in that card's `Card results` Evidence cell or detailed `### IMPL-nn`
section. Before signing or committing the editable draft, run
`round_close.py preflight --required-readings <readings.json>`; the same readings list is required
by the signer below.

Run `round_close.py report-kit` to generate the drafter's and signer's briefs and route-bound launch scripts from the
guide, run directories, and collection files. Resolve each role before launch with `round_close.py report-route --role drafter|signer --runtime
claude-code|codex`. It resolves the canonical pair through the existing route authority and returns
the resolution to bind to that launch. After the native launch, `round_close.py report-author
--role drafter --resolution <resolution.json> --native <launch-record>` records its observed
coordinates; a drafter supplies no final decisions.

The draft handed to the signer must already embed that drafter record: put the drafter's
`report-author` output under the facts' `authorship` key and render the draft with
`round_close.py draft --facts <facts.json> --artifact-path <report path>`. A draft without it is
refused `REPORT_DRAFTER_REQUIRED`, unless it belongs to the single-author class below.

A fresh final synthesis/integration signer independently checks the cited evidence, corrects
transcription, and decides outcomes, deviations, warnings, and Handoff State. The signer must use a
separate launch in the same runtime family, meet at least the `standard/promoted` judgment floor,
and resolve at or above its declared rung. The signer is therefore stronger than the
evidence-only `economy/default` drafter. For Claude, the route also retains newest-in-family model
evidence. A Claude signer outside the single-author class resolves the promoted rung's model at the
contract's `report signer effort` (a note on the `standard` row that only report signing reads),
which is its floor: an Opus signer below that effort is refused `REPORT_SIGNER_BELOW_FLOOR`, and a
contract without the note keeps the rung's own effort.

One class has one author. A report whose own `card_outcomes` map holds one or two cards, every
one `implemented`, needs no drafter and only a `standard/default` signer, so one standard-tier
author signs it on either runtime: its draft embeds no drafter record, `report-author --role
signer` signs that draft and `round_close.py report` publishes the signer-only record. `sign()`
and the report reader derive the class from the signed report's bytes, never from a caller flag,
and `resolve_route` and `record_author` take the draft as `report` to resolve and record that
rung. A third card, any other outcome or an unreadable map keeps the drafter
(`REPORT_DRAFTER_REQUIRED`) and the `standard/promoted` signer floor (`REPORT_SIGNER_BELOW_FLOOR`),
and a route or record taken without `report` keeps that floor.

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

1. The mechanical launcher's ID and observed model/effort.
2. The executor model and effort from its `.out` record.
3. Both `CODEX-EXIT` and `WRAPPER-EXIT`, with the executor's token usage.
4. The integrator table with its fresh per-card readings and resulting commit.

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

The fresh integrator re-measures every card's tests and readings and commits the executor's bytes
per card, splitting a shared file by hunk. Its table is
`| Card | Kind | Command / reading | Exit | Observed | Commit | Measured at |`. `Measured at` is
the full commit inside `base..HEAD` where that test or reading was taken; it may be shared. `Commit`
names the card's own commit carrying its bytes (its executor commit, or a stage's fix commit for that
card), or `none — record-only` for an explicit measure-only card. The executor's card commits carry
`Executed-by: codex <model> <effort> (delegated)`; a commit holding only a stage's own bytes carries
that generated stage's `Fixed-by: <model> <effort> (delegated <stage> stage)` line, never both.
One fix-stage `Fixed-by` commit may credit every executor-failed card whose integration rows name
it, while shared executor `Executed-by` commits and failed cards without a `Fixed-by` row remain
refused. Every card needs its own test and reading rows. A `control` row records a negative control
as `| Card | control | <exact command> | <integer exit> | <observation> | <card commit or none> | <base or full commit inside base..HEAD> |`; it satisfies neither row requirement and never makes remeasurement fail. An unchanged worktree result is
`DELEGATED_NO_DELIVERY` and cannot be closed as delivered. The pipeline has three stages, launcher,
integrator and fix, and no reviewer: the integrator runs at the card's own resolved tier pair with
an explicit effort and ends its return with `REMEASUREMENT=PASS` or `REMEASUREMENT=FAIL`. The fix
stage, at that same pair, starts after an exact `REMEASUREMENT=FAIL` line or an executor-declared
`FAILED` card or `blocked` state; a passing re-measurement with no executor failure ends the
pipeline without it. `impl-verify` is the one review, and independent
verification owns closure.

Wave close writes each admitted workstream's receipt into its run's `close.json`. Its `commits` rows
carry `commit`, `card`, and `attribution`; `partial_result` carries `status` (`complete`, `partial`,
or `refused`) and the named workstream refusals. A shared `Fixed-by` commit has `card: null` and a
`cards` list naming every integration card that references it. If no delegated workstream is admitted, close
refuses before integration and preserves those reasons in `close.json`.

### Single-pass wave close

`wave_driver.py close` executes its ordered close steps in one pass: `integrate`, `reclaim`,
`context`, `commit`, `collect`, `gate`, and `honouring`.
Installation remains the release step's `./install.sh`.
`--cards` selects the exact card set; `--closed-by CARD=SIBLING`, `--integration-path PATH`, and
`--integration-repair PATH=REASON` preserve sibling closure and integration-path evidence for
collection. `reclaim` removes only clean, unlocked
worktrees proven to belong to the run and integrated at that HEAD, and records the reason for each
worktree it keeps. `honouring` calls `tier_honouring.py check` with the run's prepared
`tier-resolution.json`, writer records, wave and selected cards.
`round_close.py integrate --wave N` gives the wave integration capture the distinct default owner
`orchestrator:integration-wN`, so captures from multiple waves can be collected together.
`close-round --collection <earlier-wave-collect.json>` also records each first-parent operator
commit after the latest earlier integration head as `orchestrator:operator-act-<commit>`, with
that commit's exact changed paths in `operator-acts.json`; the handover carries earlier,
operator-act and current-wave collections in order.

`round_evidence.py capture --lost <reason>` records a declared writer loss only when its workspace
is clean at the expected base. It creates a blocked capture with no paths; collection normalizes
that bounded shutdown to a terminal receipt. Optional `--record` bytes are retained by digest and
are never interpreted as a writer return.

The close-step subtraction replacements are `test_the_final_close_re_records_context_without_installing` for `test_the_final_wave_re_records_the_context_and_installs`, and `test_close_refuses_install_skip_as_an_unknown_step` for `test_a_final_close_honours_a_declared_install_skip`; `test_operator_skip_wins_and_handover_names_next_prepare`, `test_close_refuses_removed_options`, and `test_close_round_refuses_removed_next_option` replace `test_operator_skip_wins_and_next_wave_keeps_prepare_live`, `test_prepare_next_renders_the_following_wave_and_never_launches`, and `test_close_round_after_the_last_wave_names_the_final_close`; `test_close_runs_without_a_retest_command_and_records_no_retest_step`, `test_close_refuses_removed_retest_option_and_skip`, and `test_nonfinal_close_round_supplies_only_context_and_commit_skips` replace `test_re_test_measures_the_integrated_head_not_the_wave_base`, `test_re_test_refuses_a_checkout_still_at_the_wave_base`, and `test_nonfinal_close_round_supplies_its_own_skips_and_runs_retest`. `test_close_integrates_after_an_out_of_band_documentation_commit` and `test_close_refuses_removed_after_close_option` replace `test_close_commands_keep_repeated_after_close_records_in_order`.

The reading replacement `test_close_round_final_records_empty_reading_and_continues` replaces `test_close_round_final_refuses_empty_reading_output`; the other reading replacements are `test_close_round_final_skip_readings_records_reason` and `test_close_round_readings_accept_three_leads`. `test_final_close_round_keeps_context_live_without_install` replaces `test_final_close_round_keeps_context_and_install_live`. The lane additions are `test_nonfinal_close_lane_failure_stops_before_the_next_wave` and `test_final_close_reuses_the_nonfinal_lane_at_the_same_head`. The delegated launch replacements are `test_codex_retry_admits_a_predecessor_without_a_sidecar_card_list`, `test_prepare_retry_uses_launch_input_scope_without_a_sidecar`, `test_retain_reads_a_died_wrapper_receipt_when_the_launcher_return_is_prose`, `test_launch_verify_reads_canonical_and_physical_paths_under_docs_plumbrule`, `test_launch_outcome_reads_canonical_and_physical_paths_under_docs_plumbrule`, `test_launch_outcome_refuses_collection_and_capture_before_every_step`, `test_launch_outcome_refuses_a_stale_model_cache_before_its_first_step`, and `test_a_failed_card_and_a_dead_launcher_close_by_toolkit_commands_only`. The same-session assertions remain in `test_a_top_level_codex_record_binds_through_its_launcher_workflow_record` and `test_the_executor_recheck_reads_the_launcher_record_session`.

## Delegated Codex CLI calibration

This continues `references/runtime-execution.md` → `### Delegated Codex CLI calibration`; the
advisory table, Step 2, `## Delegated routing authority` and `## Delegated execution` named here
are that file's.

The operator's standing implementation calibration is the table's Luna `max` start and Sol 6.1
retry/promoted rung. It grants no executor opt-in; the cycle's executor act under
`## Delegated routing authority` does.

The GPT-6 column governs routes, never the catalogue-default label. Record the exact accepted
effort. Codex child `model` and `reasoning` selectors follow Step 2's live capability resolution;
the resolver, grants and evidence contract admit each child under `## Delegated execution`.
