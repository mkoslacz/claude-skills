# Measurement corrections

A continuation, same-guide repair or replan keeps the original product requirement. A later independently verified
correction of its reader takes precedence over the rejected measurement instruction, never over
that requirement. Read the exact original card, correction card and verification on demand. Carry
only the adjudicated change; remaining DoD, edge cases and tests still apply. A new conflict needs
independent adjudication; the performer cannot select an easier reader or restore a rejected one.

When a guide inherits such a correction, record it in that guide's `## Measurement corrections`:

| Source | Original card | Adjudication | Correction card | Verification | Rejected reading | Adopted reading |
|---|---|---|---|---|---|---|
| exact unchanged finding ref | exact original card ref | exact IV ref ruling the reader defective | exact corrected card ref | exact independent verification report path | verbatim original reader excerpt | verbatim corrected reader excerpt |

`round_evidence.py plan-admission --root <repo> --guide <guide> --wave <N>` checks these rows with
`measurement_correction_errors`, also used by package preflight and launch declaration. It reuses
`finding_guard` identities/outcomes and protected-admission validation: evidence must be committed
unchanged, the original and successor must retain the same source, and the named report must
independently verify the correction card. That card must source the exact adjudicating IV; its row
must bind the unchanged source (an exact ref, or a legacy OP ID unambiguously resolved in that
report's sources). Both independent reports need valid protected admission. Reader excerpts bind the limited replacement to those
cards; a writer's claim or newer timestamp has no authority. Ordinary independent
review still checks that this measurement preserves the source requirement. These rows import no
card verdict and close no source finding; the successor needs its own current verification.

For example, comparing stable `module_status.data` instead of whole stdout may preserve a module
non-mutation requirement while allowing per-request metadata to vary. Reading `data.record.state`
instead of recursively finding any `state` may preserve record lifecycle checks while admitting a
legal `coverage.state`. Neither correction permits changing the requirement or declaring its
product effect achieved from the corrected probe alone.

## Create a correction during dirty-card repair

The independent verifier emits one binding per `Probe defect` before publishing its report:

## Reader adjudications

| Finding | Source | Card | Reader scope | Preserved acceptance |
|---|---|---|---|---|
| exact own IV ref | exact unchanged source finding ref | exact guide card ref | verbatim IV Location | source requirement; at_target; all other acceptance conjuncts |

`report_preflight` validates this table while the report is editable. The source must resolve in
the report's sources (its Goal's roots and a replan guide's Source; without a Goal, its Source
reports) and belong to that exact card; the IV must name the same card
and reader. The entire Findings Recommendation remains the adopted reading, including any surviving
product work. No order of identifiers in Problem grants permission.

Committed legacy reports need no rewrite. The compatibility reader uses the exact IV's
Expected effects row only when its Observable names one source ID and its Read how `--op` selector
names that ID, resolved uniquely across those sources and retained by the card.
An ambiguous or foreign source, missing effect or conflicting selector refuses. A filename or
mere mention of an OP is insufficient. New reports cannot use this compatibility route.

The inherited table above imports an **already verified** reader correction. It is not the admission
rule for creating a correction in the first place. When the current admitted independent verification
emits a `Probe defect` IV for a dirty card, repair that reader on the same card and in the next
ordinary delivery round. Do not wait for an IV replan or for a correction card that does not yet exist.
The performer cannot declare its own probe defective. The executable gate is
`RepairMeasurementCorrection` at `begin_implementation_attempt(measurement_corrections=...)` in
`review-cycle-phase-contract.py`; the ordinary dirty-card selection and round bound still apply.

Write a new, minute-stamped Markdown supplement beside the guide; commit it before launch. Never
append to the committed guide or rewrite the IV report, source, earlier outcomes or ledger rows.
Keep the supplement limited to this table and its exact guide/feedback explanation; place the table under the exact heading `## Repair measurement corrections`:

| Source | Card | Adjudication | Reader scope | Preserved acceptance |
|---|---|---|---|---|
| exact unchanged finding ref | exact current dirty card ref | exact current independent verify-report IV ref | verbatim Location cell of that IV | source requirement; at_target; all other acceptance conjuncts |

`round_evidence.py measurement-repair --root <repo> --guide <guide> --verification <feedback> --supplement <supplement>`
reads committed unchanged artifacts, validates the verifier's protected independent admission, binds
the original finding to its card and the IV, and requires the IV's exact reader scope. Its returned
`adopted_reading` is the **entire Recommendation cell** read from that IV; a performer cannot select an
easier replacement or omit its product-work caveat. Source/card/IV paths are canonicalized before
comparison. The IV must name a `Probe defect`; an unrelated IV or a worker's diagnosis grants no
permission. These facts authorize only the adjudicated reader change, not a new acceptance target.

Pass the validated rows as `RepairMeasurementCorrection(**row)` to the same machine rebuilt by
`round_close.resume_machine`, then call `begin_implementation_attempt` with its `repair_selection` and
`measurement_corrections=tuple(...)`. This spends only the normal next attempt. Every previously
verified card, source, target IV, verification head and historical round cost remains intact. The
machine refuses a stale head, missing admitted IV, unrelated card/source or weakened acceptance.
No earlier verified correction is required; the proof grants execution, not closure.
When the head carries original IV refs, that exact projection admits the same original identity.
The reader resolves it to the newest explicit occurrence in the committed predecessor chain and
returns both `finding_identity` and the actual `adjudication`, plus current `verification_head`.
The newest complete recommendation and scope apply; a caller cannot choose an older caveat-free row.

For `plan-admission`, `declare` and `collect`, pass the same
`--measurement-repairs <supplement> --verification <feedback>`. These commands derive a transient
ownership projection from the immutable guide: only the exact probe file at the start of the IV's
Location is added to the single agent already owning that card. No directory, product path, sibling
card or architecture change is admitted. The committed guide remains unchanged: a reader in a
lifecycle artifact (a guide's Read how) joins no writer, preflight lists it as `immutable_readers`,
and the verifier applies its IV Recommendation. Include the full
IV recommendation and preserved acceptance in that owner's task. Other missing product paths need
an `--integration-repair` adoption; this narrow supplement grants none of them.

The new implementation report records `- **Measurement repair supplement:** `<exact path>``.
The fresh protected independent verifier reads this supplement, the original source/card and the
adjudicating IV, checks the diff stays inside the adjudicated reader change, verifies `at_target`
and every other conjunct remain byte-identical, and measures positive and negative cases against
the unchanged product requirement. Record every admitted IV under the exact heading `## Repair measurement verification`:

| Adjudication | Outcome | Evidence |
|---|---|---|
| exact adjudicating IV ref | checked | result commit, reader-diff check, remaining acceptance readings and negative-control evidence |

`checked` means independently measured, not necessarily repaired or verified. Pass IV refs as
`VerificationEvidence.measurement_corrections_checked`; missing verified-card, dependency or
historical ones, and extras, refuse. Card outcomes still reflect **all** original acceptance conditions,
and the ordinary rule carries every target IV forward until its lifecycle work is independently
closed. Neither permission nor a corrected probe imports a verified card or closes an OP.

For the round-12 Asystent case, 0506 `#IV-01` permits IMPL-112's OP-50 reader correction,
`#IV-02` permits only IMPL-109's OP-54 `work` reader correction, and `#IV-03` permits IMPL-108's
OP-10 resolved-title reader correction. OP-54's `recalc=exit4` remains a real product failure against
`recalc=same_source_id`; changing its work census cannot verify the card. The original seven-column inherited route still requires its own IV-sourced, independently verified
correction card; a same-guide repair does not manufacture that separate lineage.

## A verified owner's reader is a prerequisite for a dirty card

The independent verifier may record `## Reader repair dependencies` with columns
`Adjudication | Required by | Source | Evidence`: exact current probe IV, dependent guide card,
that card's unchanged source finding, and measured evidence of the dependency. Draft validation
checks those bindings before publication. A performer cannot create this authority. For immutable
legacy reports the reader accepts only the explicit directional Recommendation sentence
`OP-n's product repair trades OP-x and OP-y again unless the reader corrections IV-a/IV-b are admitted first.`
The actual IDs must resolve to the same guide and each reader's independently bound source;
arbitrary co-occurrence of identifiers grants nothing.

The supplement copies the exact row under `## Repair measurement dependencies` (same columns),
alongside its ordinary correction row. The phase gate admits this only when the reader owner is
cumulatively verified and the dependent card is selected and dirty. It keeps the owner's verified
status, original source and full recommendation; only the reader file is projected into the
dependent card owner's scope. It imports no other product files or owner-card work. A reader owned
by another selected dirty card uses the ordinary correction route and its own writer. Both reader
changes must precede the behavior that depends on them; serialize overlapping file ownership.

Before dispatch, run `round_evidence.py repair-preflight --root <repo> --guide <guide>
--verification <head> --ledger <absolute-ledger-path> --supplement <supplement>
--cards <exact-dirty-IDs>`. This invokes public resume, preserves spent rounds, checks the bound,
validates corrections and known reader prerequisites, then runs normal attempt admission in memory.
It writes no state and launches nothing. `plan-admission` and `declare` also check prerequisites
when supplied the same `--verification` and `--measurement-repairs`; do not omit those arguments
for a repair. A refusal leaves the card open/blocked and must be resolved before launching its
worker, never reported as completed by a no-op worker.
Forward the repair's exact third positional feedback as `--verification <head>` to `codex_wave.py`
and `round_evidence.py declare`/`plan-admission`; add `--measurement-repairs <supplement>` when
readers are admitted. Retain both inputs on `codex_wave.py close` and its `--integration` pass so
collection reads the same reader ownership. Feedback feasibility runs before catalogue, worktrees
and workers. Initial card filtering supplies no repair head; never disguise a repair as that form.

Post-write `collect`/`close` revalidate admitted scope, corrections and phase, without requiring
pre-write reader evidence to remain green after the worker's own changes. They grant no new launch
or verdict. Every later launch checks current dependencies; fresh independent verification still
measures changed readers and affected behavior.

The fresh protected verifier adds `## Reader dependency verification`:

| Adjudication | Reader source | Required by | Affected source | Outcome | Evidence |
|---|---|---|---|---|---|
| exact admitted IV | exact reader source | exact dependent card | exact dependent source | checked | result commit; reader diff and unchanged acceptance; positive and negative readings of both reader and affected behavior |

These rows accompany `## Repair measurement verification`; both must exactly cover their admitted
sets. `VerificationEvidence.measurement_dependencies_checked` carries the validated dependency IVs.
An omitted, foreign or duplicate check refuses verification. The owner card remains `not checked`
in this attempt's full-card table: its cumulative verified outcome survives, while the narrow
reader and dependent behavior receive new independent measurements. No IV closes from this table.
For preserved 2258, IV-15/OP-05/IMPL-109 is such a dependency of OP-17/IMPL-108; IV-16/OP-28/IMPL-110
is the sibling dirty-card reader correction.

## Reuse an independently repaired reader without closing its IV

Open IV identity and unresolved execution dependency are separate facts. Before admitting the same
reader again, `reader_dependencies.current_reader_repairs` reads the current protected independent
verification chain's newest explicit `Repair measurement verification` rows per IV. A carry or
abstention retains earlier matching positive proof; a newer explicit failed or unproven row, dependency reading or red reader Expected effect masks it. `checked` alone, a carry row, a writer
claim or a green card supplies no success. Reusable evidence binds the exact adjudication, contains
an explicit `Positive:` observation **at target** and `Negative:` control **off target**, and names
the exact measured commit in Verification moment. A dependent reader also needs the matching
`Reader dependency verification` evidence with successful `Reader, positive:` / `Affected OP-n, positive:`
and discriminating negative controls for both. An affected-behavior proof shared by two reader
prerequisites must still bind its own exact reader source, required card and affected source to the
independent dependency adjudication; each reader also retains its own positive/negative proof. Keep the entire original recommendation and every
remaining acceptance condition; reader success imports no product closure.

The protected launch record must validate against that measured commit, which must be an ancestor
of HEAD. Any changed or newly added reader, fixture, product code, probe helper or configuration
invalidates reuse. The Evidence cell may declare ``Dependencies: `path`, `directory/`;`` for the complete independently
inspected footprint (product callers, helpers, fixtures and configuration); the exact reader is
always included, even under a documentation directory. This optional footprint narrows freshness,
never execution scope. Relative exact paths only: traversal, globs and absolute paths refuse reuse.
Without that declaration the legacy fallback conservatively invalidates on any change outside
known lifecycle/context/diagnostic documentation and root instruction/readme files. Documentation
beneath product reference/fixture paths remains material. Fresh independent evidence can restore reuse. Report rows and IV identities
stay immutable, and the canonical open set and delivery-round cost do not change.

## One attempt context, bounded worker selections

Retain the successful `repair-preflight` JSON as an ephemeral command input, then pass
`--attempt-context <json>` to `plan-admission`, `declare`, `collect` and `codex_wave` launch/close.
Each entry point re-runs the exact ledger/head preflight before dispatch. `--cards` is always the
explicit worker subset and must fit the full admitted attempt. Cross-worker reader prerequisites
are checked against `attempted_cards` from that validated context; another worker's card or file
never becomes this worker's scope. A missing repair `--cards`, altered/stale context, stale head or
BOUND refuses. This is a read-only projection of existing Markdown and ledger evidence, not a new
state registry. Do not use a broader card selection to bypass one worker's prerequisite check.
When verification collects the committed implementation report, its card scope comes from
that report. A decision card can join after the saved preflight or remain owed when omitted.

## An original closed requirement absent from recovery cards

A reader defect in the original Goal's acceptance can be corrected within that same delivery even
when no recovery card retains its source. Preserve the historical verified card and report. Obtain
an independent protected adjudication report on the **original guide/card**, with an exact
`Probe defect` IV and the ordinary explicit `Reader adjudications` binding. Its full recommendation
must limit the reader change and preserve the source requirement, `at_target` and all other
conjuncts. A diagnosis or a source ID mentioned in prose is insufficient.

The same committed supplement may contain this additional table (and may omit ordinary repair
rows when this is its only correction):

| Source | Original card | Closure | Adjudication | Owner | Reader scope | Preserved acceptance |
|---|---|---|---|---|---|---|
| exact original source ref | exact historical card ref | exact unchanged historical report verifying that card | exact new independent probe IV | one existing execution-plan Agent name | verbatim IV Location | source requirement; at_target; all other acceptance conjuncts |

`measurement-repair` resolves the source in the current Goal's original Source reports, proves it
belongs to the original card and is absent from recovery cards, validates the historical verified
row separately from the new protected adjudication, and binds the current Goal's exact path and byte digest. The owner is
an execution allocation only; it does not assert a fabricated relationship to a recovery card.
Only the exact reader file is added to that existing owner's scope, and that owner must participate
in the admitted attempt. No product paths, acceptance changes or new Goal package are imported.

The ordinary attempt and round bound still apply; this route grants no extra attempt. The fresh
protected verifier records the adjudication in `Repair measurement verification`, checks the
reader-only diff and unchanged predicate, and measures positive/negative controls against the
original requirement. Resume requires that fresh check. The historical closure remains history,
current card outcomes remain governed by their own acceptance, and no IV closes from permission
or this measurement row; its own card in the next target-IV replan closes the IV
(`references/historical-reader-adjudication.md` step 6). Diagnostic prose alone never authorizes
changing a reader.


### A legacy closure without protected admission

Historical `verified` records remain history even when their original report has no native receipt.
When acquiring fresh proof for that case, follow `references/historical-reader-adjudication.md`:
use the explicit read-only `/impl-verify --reader-adjudication` mode and public
`round_evidence.py historical-adjudication` preparation/check. It needs no new implementation report,
issues no card verdict and spends no attempt. Today's protected owner binds the exact original
source/card, unchanged closure digest, reader, current Goal and measured HEAD in a new attestation.
A malformed present receipt cannot use this compatibility route. The old closure is never rewritten.

The fresh standalone IV enters the ordinary open set; use existing `round_close.py observe` on a new
ledger copy to retain that entry at the same delivery-round cost before resume. Then the ordinary
supplement, `measurement-repair`, budget preflight, bounded owner dispatch and fresh correction
verification apply.
