# Inherited measurement corrections

A continuation or replan keeps the original product requirement. A later independently verified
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
