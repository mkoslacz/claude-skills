# Draft report preflight

Read this when assembling or checking an editable lifecycle report.

Assemble an editable report or check one already authored before publication:

```text
python3 <resolved-toolkit>/tools/round_close.py draft --root <target> --facts <facts.json> --artifact-path <intended-report-path>
python3 <resolved-toolkit>/tools/round_close.py preflight --root <target> --draft <draft.md> --artifact-path <intended-report-path> --role <role>
python3 <resolved-toolkit>/tools/round_close.py preflight --root <target> --draft <draft.md> --artifact-path <intended-report-path> --role <role> --staged-gate
```

`draft` prints Markdown without writing/staging; `preflight` is read-only. The independent author
supplies all findings, readings, card outcomes and judgments. `tools/report_preflight.py` derives
repeated Source fields and Handoff Scope, isolates canonical admission/cost JSON, and binds the
cost receipt after the final text is assembled. It never launches a semantic role or executes
report commands. The existing `report` subcommand remains the publication path through the
staged-role dispatcher, accepting these facts as well as its original implementation-report API.

`mechanical-report-v1` facts name `role` (`implementation`, `verification`, `outcome`, `source` or
`decision`), `title`, the ordered `sources`, and an ordered `sections` object. A section is prose,
structured `fields`, or a table with `columns` and `rows`. `handoff` supplies only `State`,
`Evidence` and `Next`; Source and Scope are derived from the tuple and the report's own rows.
Verification facts also supply `source_reports`, the value the verifier payload's `Source reports:`
line names; for a raw draft, repeat `preflight --source-report <path>` with that tuple. Historical
provenance belongs in a separate field. With `--root`, preflight, publication and the staged gate
also judge a declared `Source reports` against `round_close.source_report_tuples`, the set `resume`
accepts: an EFF or target-IV replan guide's own Source, else the Goal's roots (v159 CR-01); a
supplied tuple never widens it (see `## Previous head and execution feedback`). Optional `admission` is the code-owned producer
object; optional `cost` supplies runtime inputs (`artifact_commit`, `events`, `local`, optional
`native`), never a hand-typed digest or cost total. The skill's report template still defines the
required semantic sections; assembly invents none.
Ordinary verification drafts require `## Global checks` with `Check | Outcome | Evidence` and all three
canonical checks (`full regression`, `quality gates`, `holistic audit`). The shared resume reader
validates `PASS`/`FAIL`/`NOT RUN`, recorded test/stage totals, exit status, audit completion and
contradictions while the report is editable. An invalid report is not a failed product gate.
Historical reports keep their bytes and use the evidence-backed legacy reader.
The canonical `pre-admission-blocked-v1` refusal is the narrow exception: the same
complete special-form validator runs in editable preflight and the staged publication gate.
Its only Source tuple is the canonical Handoff tuple; it cannot claim Global checks,
admission or probe results. The marker selects this grammar but never bypasses its checks.
Extra preamble, Verification moment fields or altered Handoff fields still refuse.
Publication records `not checked` and a blocked handoff; it neither closes a card nor
accepts the report as a completed independent verification.
Structured table cells containing a literal bar refuse rather than silently rewriting the
author's reading; use the existing Expected effects bar-free command rule.

Run preflight while the report is editable, before staging or asking an independent owner to judge
its content. Fix a mechanical refusal with the same author, then re-render and revalidate every
dependent digest. A source-binding or JSON-format correction alone does not require another
semantic launch. If a correction changes evidence, scope or a verdict, the independent owner must
reassess that change. Committed reports remain immutable; a later defect takes the ordinary
repair/IV/EFF route according to the current card outcomes. For new findings the author must still execute the exact Expected effects reading
and establish its discrimination under `references/review-lifecycle.md`; structural checks cannot
do that semantic work.

Every report producer runs the last preflight before it returns a draft with `--staged-gate`,
the second command above (operator decision G-399). It clones `<target>` with
`git clone --shared` into a directory under `TMPDIR` at HEAD, stages the draft at its intended path
there and runs the staged-role dispatcher with `--execute`, so every reader the publication commit
runs reads the draft while it is still editable; `<target>` is not written. Each refusal names the
failing gate test. The dispatcher stops at its first failing gate, so a corrected draft can surface
the next one. A protected verifier, signer or outcome owner runs it before its run ends: its report
names the clean HEAD, so a refusal found only at commit costs the whole run. A protected owner sets
`TMPDIR` to the scratch directory its envelope names (`verifier_scratch`, `outcome_scratch`). The
signer's brief (`round_close.py report-kit`) carries the step; an unsigned implementation draft is
refused `REPORT_UNSIGNED_DRAFT` until `report-author --role signer` signs it, and the gate stops at
that reader.

Keep editable drafts outside a protected clean checkout until original reads finish. Retain raw
native receipts and gate logs once; pass their paths and compact diagnostics through orchestration
instead of printing entire reports or canonical JSON repeatedly. Use `durable_projection.py` for
the existing compact presentation. Neither compact output nor a clean preflight closes work.

## Native admission metadata

The protected admission tool returns `report_envelope`, the six complete backticked `key=value`
clauses derived from its native record. Copy that value verbatim into Verification moment's
Protected admission field. Facts-based `draft` generates the same field from `admission`.
Preflight and the staged reader bind all six identities to the unchanged JSON record.

For an editable report whose machine field alone was misformatted:

```text
python3 <resolved-toolkit>/tools/round_close.py admission-envelope --root <target> --draft <original.md> --admission <native-admission.json>
```

Retain the original and save stdout as a new external draft. The command requires the supplied
native object to equal the report's existing admission JSON; it replaces only the one machine
metadata line and preserves every other byte. Re-run preflight and the publication gates.
It refuses a cost-bound draft: bind admission metadata before generating a runtime cost receipt.
It neither repairs semantic evidence nor creates or replaces a receipt.

## Runtime cost receipt for an authored report

A report written from its skill's own template embeds the code-owned receipt while it is editable:

```text
python3 <resolved-toolkit>/tools/round_close.py cost-receipt --draft <draft.md> --artifact-path <intended-report-path> --cost <cost.json>
python3 <resolved-toolkit>/tools/round_close.py preflight --root <target> --draft <bound.md> --artifact-path <intended-report-path> --role <role> --require-cost-receipt --staged-gate
```

`cost.json` holds a facts draft's `cost` inputs: `artifact_commit` (the full HEAD the report
measures), `events` (a unique ID per launch, handoff, wait, retry and close of every attempt; a
relaunch or resume is a `retry`), `local` (`wall_clock_seconds`, `prompt_bytes`, `context_bytes`,
each `{value, provenance}` over all attempts) and optional `native` `tokens`/`money` only where the
runtime reported them for every attempt. `cost-receipt` prints the draft with one `## Runtime cost
receipt` section before `## Handoff`, coordination derived from event identities and the digest bound
after assembly; it writes nothing. Any later byte change must bind again. `--require-cost-receipt`
refuses a draft without a receipt by name; a malformed receipt is refused with its own defect.
Unmeasured local values or attempt events have no receipt form and no `unavailable` form: embed no
receipt, name the gap in the report's cost prose, and answer with the full report, the projection's
own fallback. A measured part of a run is never presented as the whole run's cost.

## Required readings

Before signing or committing an editable implementation draft, run
`round_close.py preflight --required-readings <readings.json>`. This check needs no admitted head or
writer collection. The JSON value is an explicit list of `{card, command, result}` objects, one for
each required reading: `card` is the exact guide path plus card ID, `command` is the card's literal
`Read how` command, and `result` is its complete literal result measured at the report's Result
commit. Put both strings in that card's `## Card results` Evidence cell or its detailed
`### IMPL-nn` section. An empty list means there are no recording obligations; it never means that
required readings were omitted.

`round_close.py report-author --role signer` also requires `--required-readings <readings.json>` and
checks the list against the draft before signing. Omitting it refuses with `REPORT_SIGNER_READINGS`.

## Before launching an independent verifier

Use the same preflight again after committing/capturing all report writers:

```text
python3 <resolved-toolkit>/tools/round_close.py preflight --root <target> --draft <implementation-report> --artifact-path <implementation-report> --role implementation --before-verifier <readiness.json>
```

The temporary input contains `admitted_head` (the full current HEAD), `collection` (the existing
`round_evidence.py collect`/merged collection output), and the same explicit `required_readings`
list defined above. Derive it from each attempted card's exact `Read how` and DoD recording
obligations; retain the whole required stdout/row, including `at_target` when required. A skipped
card with no writer is not in the attempted-card receipt set and does not block readiness. Two
guards keep that label from hiding work: no collected writer may attribute changed bytes to a
skipped card, and the writers' common origin must be the attempt base (the commit that first wrote
the report's previous verification-chain head, or its guide on a first attempt) or earlier, or
descend from it with only lifecycle paths changed between them. Every attempted card still needs
its manifest-matched writer receipt. Presence is mechanical; truth and completeness against the
original cards remain the independent owner's judgment.

The existing `collection_reaches` proves the complete terminal writer union at that HEAD and,
given the report's attempted-card set, requires a manifest-matched receipt for every card.
Integration receipts cannot cover cards; a union that starts at the last wave cannot hide the
earlier waves' missing receipts. Selective repair requires only its attempted cards; legal no-op
and evidence admitted for reuse retain their own card receipts and Git provenance. Preflight
binds the exact report path and bytes to both HEAD and its own writer receipt.
The **Wave gate exit status:** has one entry per guide execution wave; `not attempted` is legal only
for a selective repair wave that carries cards none of which appear in the report's Card results,
and a cardless integration wave cannot use it. When the previous head's Reader adjudications name
an attempted card, record **Measurement repair supplement:** with its exact path or `none`; resume
reads that same field.
Only the Card results Evidence cell or visible card detail counts; unrelated tables and hidden
comments cannot supply a recording. Missing receipts or readings return local
diagnostics before semantic launch. Do not generate receipts from report prose. Keep the input
with the round's existing evidence if retained; it is not a new state store. The subsequent
protected admission still checks independence, runtime, ownership and native launch evidence.
For a protected `codex_thread.py` implementation verifier, set the launch context's
`before_verifier` to this existing readiness file. The dispatcher derives the current report
from its bound original source tuple and repeats the same check before starting a thread.

## Previous head and execution feedback

An implementation report's Source second member and its Summary `Previous verification-chain head`
name its own guide's verification-chain head: `none` while that guide has no verification — a
target-IV replan guide's first pass included — else the head a repair was admitted from, a
pre-admission-blocked verification included (its Handoff `- Source:` carries its lineage).
`Verification feedback` records the execution feedback the writers ran with
(`execution-cost-controls.md`): on a replan guide's first pass that is the replan source
verification, which is never the head.

`report_preflight.chain_head_errors` reads the guide's verifications committed at HEAD as `progress`
reads them (a staged one is not history; an unborn branch has none). More than one chain tip
refuses. Otherwise the first verification that names the report fixes its head — a re-measurement
names the report again after it and changes nothing — and before one does, the tip does, provided
the attempt is newer than it: an attempt no verification names, at or before the tip, is one the
chain moved past and refuses. A `## Superseded report` claim counts only once proven: a committed
report of the same guide and attempt that no other report, committed, written or staged, already
replaces, and a head correction only to the head this rule reads.
Every non-empty visible `## Superseded report` section in a draft or a report not committed at HEAD
contains exactly one sentence of the form
``This report supersedes `{path}` for the same delivery round and attempted card subset.``
It runs in `preflight --root` (draft, publication, `--before-verifier`), in the readiness check a
`codex_thread` verifier repeats, and in `context_packet.py protected-payload` for every
`/impl-verify <guide> <report>` payload, which each protected verifier route builds. Any other value
refuses before a report is written or a verifier starts.

A committed implementation report read from HEAD may use the legacy wording only when its visible
section names exactly one path of an earlier implementation report of the same guide, backticked or
bare, and the ordinary same-attempt, earlier-stamp and single-successor checks prove that
predecessor. This compatibility does not apply to drafts or uncommitted successors; strict reads
still refuse their non-canonical wording. Repository-wide scans ignore invalid legacy declarations
instead of refusing the scan.

A committed report that named a wrong head is corrected, never rewritten, by its same-attempt
successor:

```text
python3 <resolved-toolkit>/tools/round_close.py correct-head --root <target> --report <committed-implementation-report> --output <same-guide-report-name-with-a-later-stamp>
```

It writes, and never stages or commits, the report byte for byte with only that head corrected
and a `## Superseded report` section naming the original. Resume, repair-preflight, progress and
the terminal read the attempt through that successor: the same cards, result commit, round, cost
and outcomes; no new round, no verified card. A second successor, one changing any other byte or
naming another head still refuses, and `correct-head` refuses an original already corrected
(committed, written or staged) or one the chain moved past.
Commit it through the target's own staged gate. The successor keeps the original's Handoff `Next`
byte for byte; a later verification is given the successor, which the original's refusal names.

A committed verification report whose only defect is a `Source reports` value resume refuses is
corrected the same way (v159 CR-02):

```text
python3 <resolved-toolkit>/tools/round_close.py correct-source --root <target> --report <committed-verification-report> --output <same-guide-verification-name-with-a-later-stamp>
```

It writes, and never stages or commits, the report byte for byte with only that line set to the
value `source_report_tuples` names first and a `## Superseded report` section naming the original.
Commit it through the staged gate, then rerun the refused `observe` and `resume` unchanged: the
original stays the attempt's verification (cards, verdicts, admission, round, cost and findings,
which keep its identity), and resume reads its `Source reports` from the correction alone. A
second correction, one changing any other byte, a value resume already accepts, or a resume
started from the correction refuses.

The operator-authorized INITIAL continuation in `execution-cost-controls.md` also publishes a
new minute-stamped implementation report with `## Superseded report` naming its exact failed
predecessor. Only this proven continuation may change the result commit within the same attempt:
the committed operator amendment must bind that predecessor's exact path and commit, preserve
the complete dispatch-cost prefix, and authorize a reservation contained in the new descendant
result. Source `(guide, none)`, attempted cards, delivery-round tuple and Goal-package identity
stay unchanged. No verification may precede the grant or successor publication. History readers
check the successor's first committed write, so later independent verification remains valid.
Preflight, progress and resume validate the same lineage and count its effective report once;
this adds no delivery round or new admission. Retain every original report and writer receipt,
collect the complete union, and run ordinary before-verifier readiness on the new report.

## Evidence-only repair

If a verifier confirmed the behavior but marked the card partial solely for missing recordings,
select that exact dirty card through same-guide repair admission with `repair-preflight --evidence-only`,
so its final `close-round` runs its gates and readings with no writer commit. Record
`evidence-only repair` in the new implementation report: exact previous report and verification
refs, omitted recording, its actual command/output and measurement commit, and the product diff
(`none` only when Git proves it). Preserve original authorship; attribute any remeasurement to
the new writer. No product edit or fictitious implementation commit is required. The admitted
repair still consumes its real implementation→verification attempt; it is not free progress.

Use a new minute-stamped report, retain historical reports unchanged, and collect the new report
writer with the same existing capture/collection path before preflight. Missing historical native
evidence cannot be invented: recover the actual receipt or obtain a newly attributed measurement
and the complete admission provenance. A pre-admission-blocked report is the feedback head of that
repair: `round_close.py resume` reads it and `repair-preflight` admits it. A fresh independent verifier checks the correction and
the card's unchanged requirements; only its verdict can close the card. If no card is dirty and
only an independent remeasurement is needed, use the existing remeasurement route instead of
claiming another implementation. Never infer repair scope from an open OP count or green probes.

## Committed admissions read as history

Preflight, publication, the producer, collection and verifier readiness validate an admission
strictly: every writer `final_head` tree is re-read. A reader of committed history (resume,
repair-preflight and terminal chain links, reader-evidence reuse, measurement corrections, a
committed historical attestation or closing outcome, a terminal ledger projection) passes
`CommittedReport` from `tools/worker_terminal_record.py`, and Git must prove it: the parsed bytes
are the one regular blob at that path in the resolved commit, the path was added once with those
bytes, the blob occurs in no other commit (no rewrite, copy or move), and the report carries the
record's canonical JSON. Every receipt field, base tree, base-to-admitted ancestry and the exact
admitted union are still checked; a writer head is re-read when reachable from that commit or
when its commit object is present. Only a writer whose commit object is absent (an isolated
writer's own commit, which no clone carries) is recorded, not re-read, and blob attribution skips
its paths. An unproven claim is the strict check, naming why. This context
never makes an admission fresh.
