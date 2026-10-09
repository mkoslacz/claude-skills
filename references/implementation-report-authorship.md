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

A fresh final synthesis/integration signer independently checks the cited evidence, corrects
transcription, and decides outcomes, deviations, warnings, and Handoff State. The signer must use a
separate launch in the same runtime family, meet at least the `standard/promoted` judgment floor,
and resolve at or above its declared rung. The signer is therefore stronger than the
evidence-only `economy/default` drafter. For Claude, the route also retains newest-in-family model
evidence.

The signer runs `report-author` with the exact draft and artifact path plus a decisions JSON that
binds its launch ID, the report digest, and every card outcome. Before signing, it runs report
preflight and the finding guard against the exact candidate. The `sign()` function computes
`report_sha256` from the report body after excluding the embedded `## Implementation report
authorship` section and `## Runtime cost receipt`, then adds a final newline before SHA-256. The
exclusions prevent a circular digest. Unsigned drafts and stale or incomplete decisions are refused
for publication. A committed signed report retains the contract and launch evidence under which it
was signed; later calibration edits do not rejudge that report.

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

1. **Mechanical launcher:** resolve the canonical newest economy model/effort; read no repository
   implementation. Copy the Codex brief byte-for-byte, start `tools/workflow_codex.sh` detached,
   repeat bounded waits until `.done`, and return stdout verbatim. Label the workstream, tier, and
   launcher model/effort.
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

The historical 2026-09-05 catalogue listed `gpt-6-astra` (the catalogue default), `gpt-5.6-sol`,
`gpt-5.6-terra`, `gpt-5.6-luna`, `gpt-5.5`, `gpt-5.4-mini`, and `gpt-5.3-codex-spark`.
It proves no current availability. Targets are `gpt-6-astra`, `gpt-6.1-sol`, `gpt-6-luna`;
resolve both coordinates against each dispatch's complete live `model/list`. An absent model or
effort is a named refusal, never a fallback.

The 2026-10-07 fresh app-server catalogue accepts `low`, `medium`, `high`, `xhigh`, `max`,
`ultra` for Astra and Sol 6.1; Luna accepts through `max`. Live enumeration remains authoritative.
The operator's standing implementation calibration is the table's Luna `max` start and Sol 6.1
retry/promoted rung. It grants no executor opt-in; the cycle act above does.

The GPT-6 column governs routes, never the catalogue-default label. Record the exact accepted
effort. Codex child `model` and `reasoning` selectors follow Step 2's live capability resolution;
the resolver, grants and evidence contract admit each child under `## Delegated execution`.

- Both `standard` arrows are ordered, never alternatives. Claude: default Sonnet 5.5 `xhigh` → sole
  retry Opus 5.5 `xhigh`; promoted starts on Opus 5.5 `xhigh` → sole retry high/Opus 5.5 `max`.
  Codex: default Luna → sole retry Sol 6.1 (also economy, advancing past the identical
  standard/default pair to standard/promoted); promoted starts on Sol 6.1 → sole retry high/Astra.
- GPT-6 effort values are read from the active Codex call or `model/list`; do not carry the 2026-09-05
  GPT-5.6 effort catalogue forward. Record the exact effort token used.
- A runtime exposing neither family follows the generic rule: strongest available option,
  degradation recorded.
- **Within a row, the first-listed combination is the default unless an ordered promoted rung is
  shown.** Pick another alternative only for a named reason and record it with the resolved
  combination. A prior `failed` attempt is evidence, not prediction: it selects the next calibrated
  rung described above. At `high`, that buys `Fable 5.1 xhigh/high` over `Opus 5.5 max`; for Sol it
  buys the strongest accepted effort only when the initial call was constrained below it. A Sol
  call already at the strongest accepted effort promotes to Astra at its strongest accepted
  effort, the `high` row's own next calibrated rung. A failure at the top/Astra rung stays failed.
  The only other route to either high-row alternative is a card genuinely architectural or
  structurally unusual, or carrying complexity a careful reading cannot dissolve — redesigning a
  guard or a lifecycle contract is the worked example; being important, depended on, or verifying
  someone else's work is not. A reason matching most of a guide execution wave's cards is evidence
  the reason is too loose, not that the wave is hard: record it and re-measure the wording. No named
  reason or profile → first-listed.
- **A launch call with a model selector but no effort selector** collapses each combination to its
  model. Step 2 governs the effort half; the default/profile/failure ladder still selects the model,
  and the missing effort is reported rather than silently repaired.
