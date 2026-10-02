# Lossless lightweight review lifecycle

This is the shared contract for review → plan → implementation → verification. Markdown and Git
remain authoritative. A small checker derives a graph in memory; the repository stores no graph,
event log, registry, sidecar, receipt, generated manifest, or duplicate state.

## Guarantee and boundary

Once an actionable finding is committed in a report with a complete `## Handoff`, it must never
disappear silently:

- its identity is `{report path}#{stable ID}`;
- an omitted finding remains open rather than becoming resolved;
- every plan, attempt, and verification uses exact references;
- closure requires an independent `verified` outcome, an operator-confirmed decision row
  (see `## Finding decisions`), or the constrained `not read` recovery below;
- a committed lifecycle artifact is immutable — corrections create a new linked file.
  When it is itself the defect, see `references/committed-artifact-repair.md`.

This guarantees retention and routing of emitted findings. It cannot guarantee a reviewer detects
every defect first. It also excludes `HAND-nn` conversion-review handoff-gap identities:
carry-forward is reviewer procedure until a dropped row triggers guard-vocabulary work
(see `references/conversion-review-modes.md`).

`## Expected effects` and ordinary outcome Measurements add no closure. An unmet effect opens a
new finding rather than mutating an earlier outcome.

### Recovering an unavailable outcome

Only a committed `Mode: not-read-recovery` report validated by
`tools/outcome_measurement_recovery.py` may close the exact original `not read` EFF through a fresh
independent reading. The original protected failure, unchanged product and observable, relevant
external infrastructure repair, native applicable permission, fresh owner and actual valid broker
measurement are required. Ordinary outcomes and classes A/B/C gain no closure authority. A staged
report is checked but closes nothing until committed. Missing native evidence refuses validation.
When this exception applies, read `references/outcome-measurement-recovery.md`; canonical open/closed
reading, queue replay and terminal assessment use the same accepted proof. No card, implementation
attempt, replacement EFF, rewritten observation or budget reset is created.

## Action-rule enforcement

A rule governing an action the toolkit performs has exactly three dispositions:

1. it is enforced by an executable that fails closed;
2. its omission is detectable in the round record, and the missing record blocks the round; or
3. it is not enforced.

A prose-presence assertion is evidence only when the text itself is the subject — for example, a
pinned vocabulary or byte-exact contract wording — and declares `prose-contract` through
`tests/gate_scope.py`. An undeclared assertion is behavioural and must exercise the toolkit action;
the assertion cannot turn that action into enforcement by finding its instruction sentence.

This boundary is grounded in the six measured failure rows `F-35`, `F-98`, `F-101`, `F-103`,
`F-104`, and `F-105` in
`docs/cycle-state/review-cycle-delivery-20260904-2130-failures-20260904-2130.md`, plus the three
failed effects `EFF-01`, `EFF-02`, and `EFF-03` in
`docs/audits/outcome-review-operator-findings-20260908-1112-round-21-package-20260908-1655.md`.

## Artifact roots

A lifecycle artifact lives under one of two roots, and the checker resolves a cited path against
both. In a repository the toolkit **newly enters**, artifacts are born under `docs/plumbrule/` —
`docs/plumbrule/audits/`, `docs/plumbrule/impl-guides/` — so they stop sitting beside the project's
own documentation, where a reader who does not know the skillset cannot tell them apart. A
repository that **already carries** them under the bare `docs/audits/` and `docs/impl-guides/`
keeps them exactly where they are: every committed lifecycle artifact is immutable, and here that
meant 26,595 path citations across 900 frozen artifacts a physical move would have had to rewrite.

Neither root is rewritten and neither is preferred at read time. `docs/audits/x.md#OP-01` and
`docs/plumbrule/audits/x.md#OP-01` are the same identity, so a citation written before a
repository migrated still resolves after it. A repository carrying both roots is legal and both are
discovered; what is refused is the same basename under both, because one identity cannot be two
files.

Migration is opt-in and belongs to no skill: `python3 <resolved-toolkit>/references/finding_guard.py
migrate --root {target-repository}` is the only thing that moves a file, and it refuses the instant
a committed citation would be rewritten, naming the first one.

## Artifact names

A lifecycle artifact's basename is `{scope-stem}-{role}-YYYYMMDD-HHMM.md`. `{role}` is `impl-guide`,
`impl-report` or `verify-report`; `{scope-stem}` is the source artifact's basename with **every**
trailing `-{role}-YYYYMMDD-HHMM` group removed. The stem is therefore invariant across a lineage,
and a name stays bounded by `len(stem) + 28` however many rounds that lineage takes. A stem built
from the predecessor's whole name instead grows 25 to 28 bytes per round toward the filesystem's
255-byte ceiling, which two lineages here have already reached.

The ceiling a write actually gets is **229 bytes** per basename, not 255: an editor writes through
a `.tmp.<pid>.<hash>` sibling measured 26 bytes longer than the name it is writing, so `NAME_MAX`
255 minus that 26-byte sibling is the real limit and a 237-byte name already failed with
`ENAMETOOLONG` before reaching the filesystem. Before minting a chained name, subtract the hop it
is about to append from the room left: `-impl-guide-YYYYMMDD-HHMM.md` costs 25 bytes,
`-impl-report-YYYYMMDD-HHMM.md` 26, `-verify-report-YYYYMMDD-HHMM.md` 28. An agent whose stem
leaves less room than its own hop refuses to mint the name — the write would fail, and a name that
cannot be stored is not a shorter problem than a name that was never chosen. The deepest writable
tracked basename is 209 bytes, so `(229 - 209) // 25` leaves **0** further hops on that lineage:
the room is already gone, and the stem rule above is what recovers it. The two old names retain ancestry exemptions. An approved path/commit/blob exception is fixed in tests; no new names qualify.

Nothing reads ancestry out of a name: a path yields a role marker and a minute stamp, never a
lineage. Lineage is carried by `**Source:**` and `## Handoff` `Source:`, which is what the checker
parses, and those fields have no length limit. Committed names are never renamed; this rule is
forward-only.

Two artifacts of the same role and the same stem written in the same minute therefore produce the
same basename, where a chained stem sometimes differentiated them. The immutability guard refuses
the second rather than overwriting it; write the next minute.

## Canonical rows

Scoped EFF uses this lifecycle, never provisional status.

Every actionable source item occurs exactly once in one `## Findings` table. First cell is a
stable ID: `CR-nn`, `LCR-nn`, `PROD-nn`, `PR-nn`, `UX-nn`, `CONV-nn`, `LEG-nn`, `VAULT-nn`, `IV-nn`,
`OP-nn`, or `EFF-nn`. The table derives these expansions from `FINDING_TOKEN`
(`references/finding_guard.py`); details elsewhere create no identity. `IMPL-nn` and two
look-alikes below are not finding classes.

| Prefix | Expansion | Emitting skill | Guard-tracked |
|---|---|---|---|
| `CR-nn` | Code review | `extended-code-review`; `redo-code-review` reuses the same IDs | yes |
| `LCR-nn` | Latest-changes review | `latest-changes-review` | yes |
| `PROD-nn` | Product review | `product-review` | yes |
| `PR-nn` | Product review (legacy) | `product-review` | yes — permanent |
| `UX-nn` | UX review | `ux-review` | yes |
| `CONV-nn` | Conversion review | `conversion-review` | yes |
| `LEG-nn` | Legal review | `legal-review` | yes |
| `VAULT-nn` | Vault review | `vault-review` | yes — zero live rows anywhere today |
| `IV-nn` | Implementation verification | `impl-verify`, reopening a card an earlier committed report marked `verified` | yes — the sole `DOWNGRADE_PREFIX` |
| `OP-nn` | Operator finding | `impl-guide` via `references/operator-intake-research.md` (Review Cycle `capability`/`direct-change`, or conversational `impl-guide`) | yes |
| `EFF-nn` | Outcome-review effect | `outcome-review` — an expected effect that did not land | yes |
| `IMPL-nn` | Implementation card | `impl-guide`; consumed by `start-impl`/`impl-verify` | no — `CARD_TOKEN`, a card identity, not a finding |
| `BC-n` | Goal business-acceptance criterion | `impl-guide --goal` (`references/goal-loop.md`) | no — not a finding identity |
| `HAND-nn` | Conversion-review PROTOTYPE handoff gap | `conversion-review` (`references/conversion-review-modes.md`) | no — deliberately outside `FINDING_TOKEN`, no Scope requirement, no retention check |

Every implementation card starts with `### IMPL-nn:` and contains one or more exact sources:

```markdown
**Source:** `docs/audits/report.md#CR-01`, `#CR-02`
```

`` `#CR-02` `` takes the path of the full ref before it on that line, soft-wrapped or not; with
none there, or two different paths, it resolves to nothing.

An implementation report contains one compact row per attempted card:

```markdown
## Card results
| Card | Outcome | Evidence |
|---|---|---|
| `docs/impl-guides/guide.md#IMPL-01` | implemented | commit + test |
```

Allowed implementation outcomes: `implemented`, `failed`, `skipped`, `blocked`.
Until active at HEAD, even as a committed Handoff-less stub, its exact `Attempted card subset`
refs and Handoff Scope must equal these rows; then they are its attempted set.

An Evidence cell that quotes a mapping literal (a pasted reading, `{...}`) must name, in a backtick
span beside it, the same commit as the report's own `Result commit` label — `render_report` refuses
a cell that quotes one naming no commit or a different one, so a reading copied from an earlier
worktree can never ship unchallenged. Reader: `RoundCloseReportTests` in `tests/test_round_close.py`.
That cell must also close the literal it opens: a cell cut mid-reading is refused rather than
exempted, because truncation is the case where dating the reading matters most, and an elision is
written as one. Reader: `card_result_cell_termination_errors` in
`tests/test_report_content_contract.py`.

A report sentence that asserts the state of another lifecycle artifact is a checkable claim about
the tree the report is committed into, not prose, and must resolve there. Both halves are bound
separately, because they are two different artifacts: a failure-register row id the report claims
as registered must be carried by the run's own failure register under `docs/cycle-state/`, and a
path literal a `## Deviations from plan` entry attributes to the plan or guide must occur in the
guide the report names. The authority split is the one the staged role gate already uses — a
committed report is read against its own adding commit, a staged-new report against the live tree —
so a register that grew after the report was written can never launder the report's claim. Readers:
`register_claim_errors` and `deviation_guide_claim_errors` in
`tests/test_report_content_contract.py`.

An independent verification report contains one row for every card in the guide:

```markdown
## Card verification
| Card | Outcome | Evidence |
|---|---|---|
| `docs/impl-guides/guide.md#IMPL-01` | verified | commit + independent test |
```

Allowed verification outcomes: `verified`, `partial`, `failed`, `not checked`, `blocked`. Only
`verified` closes the linked finding at the evidenced ref. A later review saying `not observed at
this ref` does not close it.

A record-only re-card closes its finding on the reading, not on new bytes: its own `#### Reading
at guide time` re-run returning its target is the evidence, and the outcome is `verified` with no
linked commit — the bytes already reached the tree in the blocked round this one re-cards.

Closure is optimistic: outcomes union across reports, so one `verified` holds even when another
disagrees. A verification that downgrades a card an earlier committed report marked `verified` to
`failed`, `partial`, or `blocked` MUST emit an `IV-nn` finding whose row names the downgraded card
in a cell that *is* that ref or ID by itself — any column, never a sentence containing it, and
never a row whose own ID is not `IV-nn`. The checker enforces it per card. `not checked` abstains
from the card and is not a downgrade.

Dirty target cards require same-guide repair before IV replan. Each verification carries all open
target IVs by original exact ref in `## Carried target IVs` (`Finding | Card`) and Handoff Scope;
Findings and Expected effects contain only new issues. Carry creates no finding or closure.
Historical `Carried from` copies resolve only through exact predecessor refs with matching card,
type and location. Guard, planning, closure and resume retain these identities and provenance;
validate original ledger digests before canonical projection. IV replan evidence binds the current
head's carried refs in `TargetIVReplanEvidence.carried_target_ivs`; its cards cite those originals.

`Source=holistic` IVs keep their report/cycle identity, empty card binding and open status through
repair/replan. Carry `Card=holistic`; validate original and predecessor. They cannot cover
verified-card downgrades. Ordinary missing-card IVs refuse.

A naming cell may hold refs, IDs, and the punctuation joining them only; no descriptive word.
`holistic / IMPL-4` is prose, not a naming cell; write `IMPL-4`. This fail-safe rule deliberately does not diagnose the offending cell. Before
checking it, strip HTML comments and Markdown strikethrough spans with their content: hidden
`<!-- IMPL-01 -->` and crossed-out `~~IMPL-01~~` cannot license a downgrade. A visible card ref
outside those spans still licenses it.

### Inherited measurement corrections

When inheriting a corrected measurement, read `references/measurement-corrections.md` for exact
independent adjudication. Preserve the source requirement; import no verdict.

A merge or open-work snapshot creates no finding. Its `## Finding projection` table puts every
original exact `path#ID` in the first cell exactly once; Handoff Scope contains the same refs.

## Durable evidence and compact projection

The complete immutable report or terminal ledger is authoritative. It retains every card/effect
row, detailed evidence, routing and protected-admission envelope, gate/probe result, and the four
independent cost dimensions. Runtime tokens and spend may be literal `unavailable`; local counts
and timings may not: a local count is discharged by its number, never by naming the file that holds
it. Only after that artifact is saved, staged-role checked, committed, and
digest-read may chat or a non-terminal Goal turn emit exactly:

```text
artifact_path
artifact_commit
artifact_sha256
target_refs_and_counts
highest_severity_rows
gate_state
cost_vector
next_action
```

This projection only locates full evidence. It cannot mint a lifecycle/terminal outcome, truncate
the durable artifact, or change phase. Missing path/commit/digest or pre-save emission falls back to
the full output. Terminal output additionally requires the frozen v1 attestation from the phase
oracle and `references/prototype-delivery-phase-machine.md`.

The `cost_vector` is code-owned: after those same four steps, invoke
`python3 <resolved-toolkit>/tools/durable_projection.py --root . --artifact
<artifact-path> --commit <artifact-commit>`. The renderer validates the embedded
`runtime-cost-receipt-v1`, derives every cost value from its native fields and unique event
identities, and emits the eight fields above. A manual, stale, invented, or unreconciled vector is
refused and the full authoritative artifact is returned instead; missing runtime token or spend
dimensions are omitted, never guessed.

## Finding decisions

A decision row closes a finding the operator decided against, or one whose work landed outside
the cycle. Its three decision words do not grant ordinary outcome reports closure authority.
Rows live under exactly this heading in a `docs/audits/`
report; the checker refuses the section elsewhere. Handoff Scope lists every ref they decide:

```markdown
## Finding decisions
| Finding | Decision | Confirmed by | Reason | Revisit when |
|---|---|---|---|---|
| `docs/audits/review.md#CR-27` | rejected | operator | no third party runs the workflow | a third-party action enters the workflow |
```

- `rejected`, `discharged` and `landed` are the whole vocabulary. `duplicate`, `obsolete`,
  `deferred`, and severity-based auto-closes each need their own measured failure first.
- All five cells are mandatory, one decision per row, and the first cell is an exact `path#ID` ref —
  a bare ID collides across reports.
- `Confirmed by` names the operator; the conversation is the containing minute-stamped decision
  report itself, so the cell need not restate it. A decision
  confirmed outside a report-producing session (a verbal call, a ticket) is admissible on the bar
  `## Expected effects` already sets: reproducibility, not automation. No checker reads this cell's
  content, so that rule is yours, like `Revisit when` below — it only enforces that the cell is
  filled. A skill proposes decisions and never writes one itself; an unconfirmed decision stays
  open and is reported as open.
- `Revisit when` is the **fact** that reopens the finding, never a date: a trigger reopens on
  reality, an expiry forces re-litigation on a schedule. No checker separates them, so that rule is
  yours too.
- A rejection closes only work no active guide plans. Overriding a live card would turn the escape
  hatch into a silent way to drop planned work, so such a row is an error.
- **Abandoned planning is not active planning.** A finding every one of whose planning cards ran
  and stopped short of `verified` is closable by an operator decision, because nothing is still
  doing that work. The checker derives it and never reads it from the row: a guide planning the
  finding is superseded when another guide *planning that same finding* carries a strictly later
  minute stamp — the finding's own planning chain, never age, so a newer guide that does not plan it
  supersedes nothing and an unstamped guide neither supersedes nor is superseded — and every card
  that is not superseded must carry a `partial`, `failed` or `blocked` outcome. A card with no
  recorded outcome, or only `not checked`, is work in flight and keeps the finding open. A
  `verified` outcome anywhere disqualifies the finding outright: the verification already closed it
  and no decision row takes that back. This narrows the rule above rather than excepting it, so it
  reaches `landed` on the same terms; `discharged` remains the only declared exception. Measured on
  `docs/audits/operator-findings-20260908-1150-unclosable-finding.md#OP-01`, where five cards across
  five immutable guides held one finding open in perpetuity and every closure word refused it.
- `discharged` is that rule's one exception and is narrower than it: the finding's planned work
  already landed, and one remaining card cannot legally reach `verified` — a DoD naming text inside
  a committed, immutable report, say. It carries its evidence in a mandatory sixth cell,
  `Convergence evidence`, naming two exact card refs: the `verified` card that carried the
  finding's substance and the card that cannot converge. The checker re-derives every structural
  half — both cards plan this finding, exactly one is `verified`, and every other card planning it
  is `verified` too, so a card that could still converge and merely awaits re-verification is
  ordinary open work and refused. One ref is admissible in the **sole planning card** case alone:
  the graph itself shows the finding is planned by exactly one card and that card's own outcome is
  `partial`, both re-derived rather than read from the row; a second planning card, or a sole card
  that is `failed`, `blocked` or only ever `not checked`, keeps the two-ref rule and refuses the
  row. A finding no guide plans takes `rejected`; that path already
  closes it. *Why* the named card cannot converge is the reason cell, and no checker reads it.
- `landed` closes a finding no card planned and no contrary decision: the work went in as a direct commit and the defect is measured gone. Tail cells: `Delivery commit`, exactly one commit the checker resolves in this repository; `Read how`, command or named observation for the observable; `Value at decision`, result. `rejected` closes not-done work; `landed` closes done work, so it carries a reading a third party re-runs and `outcome-review` re-reads. The checker resolves the commit and never runs the command: a report is data. It is no exception to the planned-work rule above; `discharged` remains the only one. A reviewer who judges `landed` produces all three tail cells in the same pass, via `git log -S'<exact string>'` content search for a symbol the fix introduced or removed; it proves the commit differentially by `Read how` at `<commit>^` and `<commit>` with different values, reports `NOT-FOUND` if none, never a plausible wrong SHA. SHAs written into artifacts are read from Git, never typed: bare `git rev-parse --verify <40-hex>` exits 0 and echoes any well-formed 40-hex string, so a fabricated SHA is shape-valid; use peeled `^{commit}` resolution (`git cat-file -e <sha>^{commit}`).
- A committed decision is never edited. Reopening mints a new finding identity in a later report,
  like any other correction.

`open` stops listing a decided finding; the finding count is unchanged, because a decision closes
a finding rather than deleting it. The checker enforces the location, the ref shape, the five-cell
(six for `discharged`, eight for `landed`) and three-word vocabulary presence checks, the
no-override-of-a-planned-card rule — a row it refuses records no decision, so a refusal never
doubles as the closure it refuses — the discharge preconditions above, the `landed` commit
resolution, and the duplicate, dangling-ref, and Handoff rules every
other lifecycle row already obeys. It never reads what a filled cell says; each such carve-out is
stated at its own cell above.

## Expected effects

Every report emitting `## Findings` rows carries one row here per emitted row; a missing section, or
a finding without a row, is a defect of the report. A merge or open-work snapshot mints no finding,
so it carries none.

Check new source/IV/EFF drafts before publication with `references/runtime-execution.md` →
`### Draft report preflight`. Mechanical refusal leaves an editable draft with its author;
it does not launch outcome review or create another guide. Execute and assess the exact reading
under the rules below before committing: structural validity cannot prove admissibility.
A defect discovered after commitment still follows the ordinary IV/EFF and closure rules.

"No rows, no obligation" describes a report, not a template: an emitting skill's documented template
carries a worked findings row and its matching effects row.

```markdown
## Expected effects
| Finding | Observable | Read how | Value at emission |
|---|---|---|---|
| `docs/audits/review.md#CR-27` | `design-prototype/SKILL.md` mandatory invocation bytes | `python3 tools/skill_payload_budget.py` | 39,579 B |
```

- All four cells are mandatory. The first is an exact `path#ID` ref to a finding **in the same
  report**; a subject elsewhere dangles.
- Admissible means a third party with repository access can, **without re-reading the finding's
  prose**, follow `Read how`, get a value comparable to `Value at emission`, and decide from the two
  alone whether the effect landed. `"the code is correct"`, `"the issue is fixed"`, and any
  restatement of the recommendation are inadmissible: they name no observable, so there is no reading
  now and no comparison later.
- A `Read how` never reproduces the finding's defect standalone: it reads the observable from the
  finding's own subject — the exact path, symbol, or command the finding names — never from a
  command that returns the same value before and after a correct repair; a cell whose command names
  none of the finding's own paths or symbols is inadmissible. Measured in one round: a cell
  reproduced a CPU-timing defect with its own synthetic child process instead of ever opening the
  module it named, so it returned the same value before and after the correct repair landed.
- Four shapes are inadmissible whatever else they satisfy: an **absolute line range** in a file
  the fix edits, because the round's own edits move the code and the reader then returns a
  stale-but-identical value — a false pass indistinguishable from a real one; **one spelling of a
  call**, where the behaviour and not the spelling is the subject; a **whole-graph count** such as
  `open findings: N / M`, which moves with other work; and a literal `|` in any cell, which
  splits the row the reader sees — write `&#124;`. An alternation inside a `Read how` is written
  without a bar at all — a character class, a tuple, an `any(...)` — and never as `\|`, which
  reaches Python as a literal bar and makes the regex match that character instead of alternating.
- Where the observable is existence, not a quantity, the admissible form is the revert probe:
  `Observable` the named test, `Read how` revert the fix and confirm the test fails, `Value at
  emission` `no such test exists`. Consuming one is bounded by `Re-measuring an aged ref`.
- Before it is committed, a row's author **executes** the `Read how` and shows it **discriminates**:
  some tree exists, or existed, in which that exact command returns a value other than the one
  recorded. A reading nothing can move is inadmissible for the reason a whole-graph count is — it
  reads as a pass in every tree, so `outcome-review` catching it a round later is already the wrong
  side of the commit. For an existence observable the demonstration is the revert probe above:
  revert the fix, confirm the named test fails. For a manual reading, name who observed the other
  value. That execution is **verbatim** — the exact bytes of the cell, never a cleaned-up retyping —
  and its weaker half is that the reading **runs at all**: a cell that raises instead of returning,
  because a quote is unbalanced, a bracket unclosed, or a filename mistyped, is inadmissible however
  well it would otherwise discriminate. One second of execution catches that; nothing else does, and
  by the time `outcome-review` reads the row the report is immutable, so the broken reader can never
  be repaired in place — carry the corrected reader forward on the finding that supersedes it.
  Executing it is the author's obligation, not the checker's, and it adds no cell.
  That demonstration has a **forward half** the backward one never supplies: the author also names
  the tree the *repair* produces — the same command returns a value different from the recorded one
  once the repair lands, and the recorded one again if the repair is reverted. Two measured shapes
  fail exactly there. A reading that samples a set the repair legitimately **widens** reports the
  success as a failure: round 16's `IMPL-5` (F-80) read `False` *because* the repair worked. A
  reading whose key the card's own instruction **pins** cannot move at all: round 16's `IMPL-1`
  (F-81) counted a literal its own step ordered left in place, and read 1 before and 1 after. Such a
  row is inadmissible for the same reason a whole-graph count is — no correct repair moves it — and
  it adds no cell to the four-cell table either.
- A `Value at emission` whose command exited non-zero or printed nothing is a **refusal**, not a
  value: the cell records what the reading returned, so `(exit 1, no stdout)` or an empty cell
  leaves `outcome-review` nothing to compare against, and every later reader re-derives the
  value by hand. It is a defect of the finding, never of the implementation, and the renderer
  refuses such a cell — naming the card and quoting the exit status — so the reading is repaired
  before the report is committed rather than a round later, when the row is immutable.
- An observable that reaches its subject through a **harness transcript's raw bytes** is
  inadmissible: the transport stores every tool result as a JSON string and escapes the quotes
  inside it, so a `Read how` that greps `agent-*.jsonl` for a quoted JSON key measures the
  transport's quoting rather than the mechanism, and returns the same zero whether the mechanism is
  absent or shipped. Measured over 940 transcripts for one such cell: 0 carried the bare key it
  required, 223 carried it escaped, 263 carried the schema name — and the gate it was supposed
  to be reading had by then run four times for real, exit 0, with canonical receipts. The reading
  must run the mechanism, or read the artifact the mechanism writes.
- A `Read how` that reaches its observable through a **substring**, regex, first-occurrence or
  ordinal proxy **declares** in its own cell that it is one and carries a **negative control**: a
  named input the reading must not match, executed at emission with its result. Both ride in the
  `Read how` cell after the command, as `proxy: {what it matches}; negative control: {named input}
  → {result}`, so the row keeps its four cells. An exact structural reading — parsing a table,
  running a named suite, reading a structured field — is exempt from both, and a reader that
  demanded them of one would refuse rows that were never at risk. A negative control the reading
  *does* match is a defect of the row at emission, not a warning. Measured four times in one round,
  three of them invalidated by a sibling card of the finding's own guide: a classifier keyed on one
  word that a memoisation moved 17 tests across; a recipe that replaced the first occurrence in a
  file rather than the block it meant, and passed for the wrong reason from its own base; and two
  controls that counted a mention of a symbol as an instruction to use it. Each cost a later repair
  agent a full round, and each was cheap to catch at emission. The rule reaches no row committed
  before it landed. A declared negative control's substituted input reaches every printed key of
  the reading too; where the reading prints more than one key and the control does not move them
  all, the same clause names the unreached ones as `unreached: {key1, key2}`. `IV-01` of the
  round-8 verification's own control substituted a module only one of that reading's two keys ever
  referenced, and the row never said so — exactly the shape this sentence now catches.
- Spec: target, byte-exact payload, command and the predicted reddened test set. `Probe results`: use exact seven
  columns ordered; zero rows = no claim/evidence; prose claim fails. Rows claim;
  entity-blank cells fail. ``probe-payload:v1:<base64url>`` = unpadded base64url of UTF-8 JSON keys
  `after`, `before`, `new`, `old`, `target`. Target=decoded `target`; old/new=
  `before + old/new + after`. At commit: regular UTF-8 target; old unique in normalized text/bytes;
  change non-inert. Newlines and `|` round-trip. Prose/ellipses/flattening/ambiguity/
  spec/overlay refs fail. Runner restores; reports baseline difference.
- `tools/probe_runner.py` refuses all 6 before measuring anything, all reachable from
  `command_argv` and `validate_probe_content` alone — pure checks that run before any snapshot,
  write, or test start: `command-refused`, `payload-absent`, `payload-ambiguous`, `payload-inert`,
  `predicted-test-unknown`, `undeclared-green-prediction`. A code either function stops or starts
  naming moves this count and this list, never the other way round.
- An **incomplete prediction** — every predicted test reddened and further tests reddened with
  them — is amended and re-run inside the card, never reported as it stands: correct the spec's
  predicted set to the observed one, re-run the probe, and let the re-run's row be the one the
  implementation report's `Probe results` carries. The runner marks the overshoot
  `incomplete-prediction:` and names the extra members.
- A prediction naming an observable that did **not** redden is a mismatch and stays reported: it
  keeps its `mismatch` verdict in `Probe results` and its entry in `## Deviations from plan`, and
  is never amended into agreement — the prediction was wrong about what the assertion holds.
- Specs batched into one probe run must target disjoint assertions: no two specs in the same
  invocation may predict the same reddened test. An attribution a batch leaves ambiguous — two
  specs' predicted sets overlap, or the reddened set does not resolve to a single spec — is settled
  by re-running each mutation alone, never by reasoning about which one caused it.
- Mutation probes follow `references/managed-probe-worktrees.md`'s `## Managed mutation-probe
  worktrees` boundary; the shared working directory is never their mutable checkout. The helper's
  per-command symlink configuration keeps tracked links functional without changing shared Git
  configuration.
- `Read how` may name a manual observation when the observable lives outside the repository,
  provided it names what is read and by whom: the bar is reproducibility, not automation.
- New expected effects need a mutable post-emission locus; committed lifecycle artifacts are only baseline,
  never the sole observable. Otherwise the finding is defective and `outcome-review` reports it.

The checker enforces the shape above wherever the section is present, plus no duplicate subject and
one row per `## Findings` row. Admissibility is not machine-checkable; like `Revisit when`, that rule
is yours.

## Handoff

Every saved report, guide, implementation report, and verification report ends with exactly these
five fields:

```markdown
## Handoff
- Source: `operator request` or exact input paths
- Scope: exact IDs for a source report; exact `path#ID` refs for every downstream artifact
- State: `reviewed | planned | implemented | verified | partial | blocked`
- Evidence: exact commit and strongest test/report reference, or `uncommitted`
- Next: one concrete next action, or `none`
```

For a verification report that also emits `IV-nn` findings, Scope contains both exact card refs and
the bare `IV-nn` IDs. Scope must be complete; a severity filter changes what is planned, never what
exists in the source report.

To avoid repeating a long path, Scope may group IDs as
`` `docs/audits/report.md#{CR-01,CR-02,CR-07}` ``. The checker expands this only in memory.

## Mandatory lossless check

Resolve `references/finding_guard.py` relative to the active skill. After writing an artifact and
before delivering or committing it, run from the target repository:

```bash
python3 "<skill-dir>/references/finding_guard.py" check --root . --base HEAD
```

The dependency-free checker fails on incomplete scope, duplicate IDs, dangling references,
missing card outcomes, new lifecycle rows without Handoff, or edits/deletions of an already
committed lifecycle artifact. Fix the document; never bypass the failure.

After a successful check, stage only new lifecycle artifacts and commit before handoff; a batch
may share a commit. No push, merge, tag or unrelated stage unless asked. If commits are forbidden,
report the result saved without the no-loss guarantee.

### Staged role gate

Stage exact paths (not `git add -A`), with no unstaged/untracked work, then run `python3
<resolved-toolkit>/tools/lifecycle_gate_dispatch.py --root <target-repository> --path <path>
--execute` (repeat `--path`). The actual
plan is the only one and there is no route flag: every lifecycle-only staged plan derives the
complete eight-reader Markdown union from NUL-safe index blobs, recording rename/delete/typechange;
documentation-only plans classify non-lifecycle `.md` paths as `DOCUMENTATION`, take the full
Markdown-reader safe superset, and report `safe-superset`; executable and mixed plans retain their
integration/de-duplication behavior. `finding_guard.py`
likewise has one reader and no `--reader-route`. A retired route flag is rejected by name rather
than aliased to the surviving plan.

A **documentation path** is the disposition a mixed plan refuses: anything under `docs/` that is not
a lifecycle artifact, `docs/specs/` included. Staging a specification beside its own source report
returns `{"disposition": "refused"}` naming `parse_shape: non-lifecycle repository path`, which is
correct — the two carry different roles. A promotion is therefore two commits with the
specification committed first, since `add-to-cycle` refuses a whole plan while any untracked path
remains and an uncommitted specification would refuse the report's own gate too.

Commit exactly what this gate passed and nothing else: never commit while foreign or unrelated work is staged, and re-derive the plan immediately before committing, because a path added, removed or re-staged since the gate — an integrator repair to a writer's file included — is its own staged gate and its own commit.

A round's collection measures guide ownership for **every** writer, the integration writer included.
The integration writer's boundary has exactly **four** sources, and `integration_boundary` in
`tools/round_evidence.py` is where all four meet:

1. the union of that wave's agent-line files cells — the round's own admitted plan;
2. the round's own record — `docs/audits/`, `docs/cycle-state/` and `docs/impl-guides/`, the
   explicit `INTEGRATION_BOUNDARY` constant, which no card ever grants because no writer produces
   those paths;
3. the context re-record's own outputs, which `context_rerecord_targets()` **derives** from
   `tools/context_budget_rerecord.py`'s own `OUTPUTS` declaration instead of listing them here;
4. whatever else that round declares by exact path through the repeatable `--integration-path`
   argument of `round_evidence.py collect` — which widens the boundary **only** when that round's
   collection records it under `integration_declaration`. A retained collection that widened its
   boundary while recording no declaration is not admissible evidence of its own ownership result.

The third source is derived rather than listed because `start-impl` mandates the context-budget
re-record before the verdict run (`F-46`) and that re-record writes paths no agent line grants: a
boundary admitting neither them nor an explicit declaration blocks every round, which is what it did
the first time it ran. Deriving them from the writing tool's own declaration keeps the boundary
moving with that tool rather than going stale against it, and an unimportable tool widens nothing —
it refuses. Any path outside all four is refused by name, and the repair is to add it to an agent
line or to declare it, never to widen the constant: the property is that every byte in a round's
admitted diff was produced by a writer some card's agent line grants the path to, and an unnamed
writer exempted from the check is how identical bytes came to be refused under an agent's name and
admitted under `orchestrator:integration`. A correction that widens this boundary owes this
paragraph the same edit — round 16 added sources 3 and 4 to the code and left the text saying there
were two, which is the same defect the named constant exists to prevent.

Deriving a past round's declaration afterwards is not a substitute for that record, because the
third source above is deliberately live-derived from `tools/context_budget_rerecord.py`'s own
`OUTPUTS`: which paths a past round declared therefore changes whenever that tool changes. Measured
on round 16, whose capture was admitted with `--integration-path tests/test_codex_wave.py` and whose
retained collection carries the string `integration-path` zero times, the re-derivation under
today's declaration set returns exactly `['tests/test_codex_wave.py']` — an answer that moves with
the tool rather than with the round.

Every plan includes `finding_guard.py check`. Staged role plans use code-owned readers;
executable takes full integration; mixed roles de-duplicate. Safe unknown/ambiguous input takes
full/superset; foreign/unsafe/unreadable input refuses before subprocess. `gate-plan` is
evidence-only. The dispatcher maps closed IDs to frozen argv with `shell=False`; Markdown
(including `Read how`) is inert data. For the prospective V3 observation only,
`finding_guard.py check --observer-json` appends one exact `optimization-observer-v3` JSON line
with the canonical parser-call count. `tools/lifecycle_gate_dispatch.py --execute --observer-json`
appends one exact tagged line only after its fixed subprocesses run, with ordered GateIds, each
frozen argv SHA-256, launched count, and exit codes. Those GateIds and hashes name only the
actually executed fail-stop prefix; the preceding plan JSON remains the separate record of the
complete planned gate set. A D2 collector may strip only that exact, schema-valid tagged line
with `split_optimization_observer_output` for the guard and
`split_executed_gate_observer_output` for the dispatcher before comparing semantic output; both
retain every other byte and refuse a duplicate, lookalike, or malformed tagged line.

#### A card can redden the reader that gates its own round

The `markdown-*` IDs in `tools/lifecycle_gate_dispatch.py`'s `GATE_COMMANDS` resolve to seven
tracked modules under `tests/`, so a gate reader is also an ordinary editable test module that a
card may change.
Reddening a gate reader blocks every staged role `references/finding_guard.py`'s `_ROLE_GATES` runs
it for. Measured: a corpus sweep reddened `markdown-runtime-reader`, and `guide-goal-plan`,
`implementation`, `verification` and `documentation` all became uncommittable — including the round
whose guide would have carried the repair.

The route out is a park, not a closure. Remove **only** the reddening assertion by direct commit,
cite the `IV-nn`/`OP-nn` ref in the message, leave a comment where the assertion was saying why it
is absent, and plan its restoration as its own card in the next guide. A park emits no decision row,
is not `landed`, and leaves the finding open. Never weaken or bypass the gate itself, and never edit
a committed artifact to escape it.

Plan-time, the overlap is declared rather than discovered: a card whose `#### Scope` names one of
those modules carries `**Gate reader:** <module paths>`, and
`tests/test_gate_reader_scope_contract.py` reconciles that field against the scope.

### Deriving still-open work

To derive all still-open work without writing state:

```bash
python3 "<skill-dir>/references/finding_guard.py" open --root .
```

The command scans only active Markdown artifacts under `docs/audits/` and `docs/impl-guides/`.
Legacy documents without the five-field Handoff remain readable but are outside automatic state;
when needed, import their actionable rows into a new `OP-nn` Findings report first.

A DoD bullet asserting that a ref **stays open** is checked against the open set derived at the
guide's own base commit, not at the moment someone reads it: a ref already closed there makes the
bullet unsatisfiable for the whole round, so `impl-guide` must not emit one and a card carrying one
is a defect of the plan rather than of the implementation. The bullet shape asserting that a ref
**closes** is unaffected.

### Re-measuring an aged ref

`open` derives what is still open, never whether it is still true: a ref decays when other work
removes the defect it names. Re-measure there, where the set is read — not on a schedule — using
the finding's **own** published observable: run the `Read how` of its `## Expected effects` row and
compare with `Value at emission`. Two routes, no third. Still reproducing is ordinary open work.
Gone is exactly the reading `landed` requires, so propose that row, carrying its commit, that same
`Read how`, and what the run just returned.

Nothing closes on age, and neither does this step: it yields evidence, and closure stays a
`verified` card or a confirmed decision row. An observable that cannot be read, or that
`## Expected effects` rules inadmissible, is a defect of the finding — report it as `outcome-review`
already does, and guess nothing.

A re-measure is **two stages**, and each is a different task class. Running the finding's
published `Read how` and preserving its exact command, output and exit is `mechanical evidence
gathering`. Comparing what came back with `Value at emission` to reach a verdict is `outcome
measurement`. `references/runtime-execution.md` `## Task-class routing policy` owns the route,
authority and capability of both classes; read them there, and copy no cell of that table into this
file.

Run an observable only when cheap; else record `needs execution` and stop. A `Read how` naming a
whole suite, a UI suite, a mutation probe or a revert probe is reported unread by default and takes
that disposition unless the per-turn operator opt-in of `references/runtime-execution.md`
`## Step 2 — map the reasoning tier` authorises running it. That is a disposition of the reading,
not a third verdict route, and unlike an observable that cannot be read it is no defect: the ref
stays open work. One pass needing expensive shared state has one producer establish it and the
rest consume it — a caller rule bound to that pass, never a stored result.
## Selection and cost boundary

- Prefer paths. Auto-select complete five-field artifacts with one unambiguous candidate; `latest` and file time are never authority.
- Merge/open snapshots are presentation; cards reference original identities, not presentation rows.
- Add no daemon, dependency, repo state, Git namespace, transaction protocol, or generated artifact; add machinery only after a measured failure this checker cannot expose.
