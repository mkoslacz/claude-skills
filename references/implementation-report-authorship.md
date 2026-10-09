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

Resolve each role before launch with `round_close.py report-route --role drafter|signer --runtime
claude-code|codex`. It resolves the canonical pair through the existing route authority and returns
the resolution to bind to that launch. After the native launch, `round_close.py report-author
--role drafter --resolution <resolution.json> --native <launch-record>` records its observed
coordinates; a drafter supplies no final decisions.

The draft handed to the signer must already embed that drafter record: put the drafter's
`report-author` output under the facts' `authorship` key and render the draft with
`round_close.py draft --facts <facts.json> --artifact-path <report path>`. A draft without it is
refused `REPORT_DRAFTER_REQUIRED`.

A fresh final synthesis/integration signer independently checks the cited evidence, corrects
transcription, and decides outcomes, deviations, warnings, and Handoff State. The signer must use a
separate launch in the same runtime family, meet at least the `standard/promoted` judgment floor,
and resolve at or above its declared rung. The signer is therefore stronger than the
evidence-only `economy/default` drafter. For Claude, the route also retains newest-in-family model
evidence.

The signer runs `round_close.py report-author --role signer --resolution <resolution.json>
--native <launch-record> --draft <draft> --artifact-path <report path> --decisions
<decisions.json>`. Its decisions JSON names `signer_run_id`, the signer launch's own run ID (the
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
calibration edits do not rejudge that report.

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

1. **Mechanical launcher:** resolve the canonical newest economy model/effort; no implementation or
   repository reads. Copy the Codex brief byte-for-byte, start `tools/workflow_codex.sh` detached,
   repeat bounded waits until `.done`, and return stdout verbatim. Label: workstream, tier,
   executor model/effort.
2. **Wrapper:** pin `codex exec` model/effort, `workspace-write`, network/shared roots, the
   workstream worktree, stdin brief, `--json`, and last-message output. Retain the native rollout;
   write `.out` with `CODEX-EXIT`, `WRAPPER-EXIT`, observed model/effort, sandbox, usage, and final
   message, then write the digest to `.done`. Missing exit, marker, or matching return refuses
   collection/close with `DELEGATED_RETURN_INCOMPLETE`.
3. **Fresh synthesis/integration:** re-measure every card's tests/readings; commit per card or
   shared-file hunk with `Executed-by: codex <model> <effort> (delegated)`. Fresh semantic review
   and one fix pass preserve role/input floors. Independent verification owns closure.

Name durable briefs, logs, markers, and tables in launch input; never use temporary storage. Codex
briefs omit Claude-only parameters. The pinned sandbox permits tests; report refusals verbatim and
never skip them. The round record/report retain the four fields above. Other orchestrators keep
their native/CLI paths.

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
