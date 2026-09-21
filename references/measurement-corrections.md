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
must bind the unchanged source (an exact ref, or a legacy OP ID unambiguously resolved by that
report's Source reports tuple). Both independent reports need valid protected admission. Reader excerpts bind the limited replacement to those
cards; a writer's claim or merely newer timestamp supplies no authority. Ordinary independent
review still checks that this measurement preserves the source requirement. These rows import no
card verdict and close no source finding; the successor needs its own current verification.

For example, comparing stable `module_status.data` instead of whole stdout may preserve a module
non-mutation requirement while allowing per-request metadata to vary. Reading `data.record.state`
instead of recursively finding any `state` may preserve record lifecycle checks while admitting a
legal `coverage.state`. Neither correction permits changing the requirement or declaring its
product effect achieved from the corrected probe alone.

## Create a correction during dirty-card repair

The inherited table above imports an **already verified** reader correction. It is not the admission
rule for creating a correction in the first place. When the current admitted independent verification
emits a `Probe defect` IV for a dirty card, repair that reader on the same card and in the next
ordinary delivery round. Do not wait for an IV replan or for a correction card that does not yet exist.
The performer cannot declare its own probe defective. The executable gate is
`RepairMeasurementCorrection` at `begin_implementation_attempt(measurement_corrections=...)` in
`review-cycle-phase-contract.py`; the ordinary dirty-card selection and round bound still apply.

Write a new, minute-stamped Markdown supplement beside the guide; commit it before launch. Never
append to the committed guide or rewrite the IV report, source, earlier outcomes or ledger rows.
Keep the supplement limited to this table and its exact guide/feedback explanation:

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

Pass these validated rows as `RepairMeasurementCorrection(**row)` to the same machine restored by
`round_close.resume_machine`, then call `begin_implementation_attempt` with the exact dirty set and
`measurement_corrections=tuple(...)`. This spends only the normal next attempt. Every previously
verified card, source, target IV, verification head and historical round cost remains intact. The
machine refuses a stale head, missing admitted IV, unrelated card/source or weakened acceptance.
No earlier verified correction is required; the proof grants execution, not closure.

For `plan-admission`, `declare` and `collect`, pass the same
`--measurement-repairs <supplement> --verification <feedback>`. These commands derive a transient
ownership projection from the immutable guide: only the exact probe file at the start of the IV's
Location is added to the single agent already owning that card. No directory, product path, sibling
card or architecture change is admitted. The committed guide remains unchanged. Include the full
IV recommendation and preserved acceptance in that owner's task. Other missing product paths need
the ordinary explicit scope repair; this narrow supplement grants none of them.

The new implementation report records `- **Measurement repair supplement:** `<exact path>``.
The fresh protected independent verifier reads this supplement, the original source/card and the
adjudicating IV, checks the diff stays inside the adjudicated reader change, verifies `at_target`
and every other conjunct remain byte-identical, and measures positive and negative cases against
the unchanged product requirement. Record every admitted IV under the exact heading `## Repair measurement verification`:

| Adjudication | Outcome | Evidence |
|---|---|---|
| exact adjudicating IV ref | checked | result commit, reader-diff check, remaining acceptance readings and negative-control evidence |

`checked` means independently measured, not necessarily repaired or verified. Pass exactly these
IV refs as `VerificationEvidence.measurement_corrections_checked`; omission or extra refs refuses
the verification transition. Card outcomes still reflect **all** original acceptance conditions,
and the ordinary rule carries every target IV forward until its lifecycle work is independently
closed. Neither permission nor a corrected probe imports a verified card or closes an OP.

For the round-12 Asystent case, 0506 `#IV-01` permits IMPL-112's OP-50 reader correction,
`#IV-02` permits only IMPL-109's OP-54 `work` reader correction, and `#IV-03` permits IMPL-108's
OP-10 resolved-title reader correction. OP-54's `recalc=exit4` remains a real product failure against
`recalc=same_source_id`; changing its work census cannot verify the card. IMPL-113 stays verified,
and the next attempt still repairs all five dirty cards. The original seven-column inherited route still requires its own IV-sourced, independently verified
correction card; a same-guide repair does not manufacture that separate lineage.
