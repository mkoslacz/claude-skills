# Post-Report: Apply CLAUDE.md Updates

Shared procedure for review and verification skills. Run after saving the report.

## Procedure

After saving the report, **apply the "Suggested CLAUDE.md Updates" directly to CLAUDE.md** — do not leave them as suggestions only.

**Detail spills to `docs/pipeline-notes.md` by default.** This update is the
single largest recurring writer to CLAUDE.md — measured at 7,119 added bytes in
one round against 1,000-1,526 for an ordinary round — and it is what pushed the
file to 6 bytes under its cap. So the default is: write the detail to
`docs/pipeline-notes.md` (or the project's equivalent overflow document) and put
a **one-line pointer with a link** in CLAUDE.md. Keeping the detail inline is the
exception, taken only when a new session would act *wrongly* without it — a
critical open issue, a changed convention, a gotcha that costs a debugging
session. Everything else is a pointer. The byte budget, the 36,000-byte curation
target and the derivation behind both are in `references/claude-md-template.md`.

Check `wc -c CLAUDE.md` after applying. Over the curation target, curate in the
same commit — back to the target, not to the cap.

1. Read the current CLAUDE.md.
2. Apply Known Issues Updates — use the skill-specific rules for what counts as RESOLVED vs ADD (defined in each skill's report format).
3. Apply Project Intelligence Additions (merge into existing PI sub-sections).
4. Apply Tool & Workflow References.
5. Apply any skill-specific sub-sections from the report's "Suggested CLAUDE.md Updates" (e.g., Pattern Gaps, Conventions That Worked, Architecture Extensibility — whatever the skill's report format defines).
6. Commit CLAUDE.md changes together with the report.

The "Suggested CLAUDE.md Updates" section stays in the report as a **record of what was changed** — but the changes are applied immediately, not deferred to session-wrap-up.

**Do NOT touch memory** — memory suggestions stay as suggestions for session-wrap-up to harvest.

## Scope guard — a review of somebody else's product

**Apply this phase only when the implementation repo was confirmed in
PREPARATION and is the repo of the audited product.** Otherwise skip it
entirely, say so in chat, and leave the Suggested CLAUDE.md Updates section in
the report as a handoff — never edit the CLAUDE.md of an unrelated working
directory.

## A re-review never closes anything

A later review may say "not observed at this precise source ref" while retaining
prior evidence. Do not mark a finding `RESOLVED`, remove it, or write an
accepted-risk closure: only an exact valid `impl-verify` event may set
`verified_resolved` and authorize lifecycle cleanup, after which an explicitly
evidenced update may reflect that outcome.
