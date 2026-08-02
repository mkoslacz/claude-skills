# Lightweight review lifecycle

This is the only shared state contract for review → plan → implementation → verification.
It uses Markdown files and Git history. There is no event log, registry, sidecar, receipt,
central case database, or mandatory preflight command.

## Authority

- A report is identified by its exact repository-relative path and Git commit when committed.
- A finding is identified by `{report path}#{finding ID}`. IDs are stable inside that report
  (`CR-01`, `UX-03`, `CONV-02`, `LEG-04`, and so on).
- A guide names every source report and finding ID it covers. A card keeps its own stable
  `IMPL-nn` ID and lists the source finding IDs.
- An implementation report names the exact guide path, implemented card IDs, result commit,
  tests run, deviations, and skipped cards.
- A verification report names the exact guide and implementation report, then records one
  outcome per card: `verified`, `partial`, `failed`, or `not checked` with evidence.
- Only independent verification may call work resolved. A later review that does not observe
  a symptom records `not observed at this ref`; it does not prove resolution.

Git history makes these text artifacts immutable enough for the workflow: do not overwrite an
old report to change its meaning. Write the next version and link the previous one.

## Minimal handoff block

Every saved report, guide, implementation report, and verification report ends with:

```markdown
## Handoff
- Source: `docs/.../file.md` or `operator request`
- Scope: `CR-01, UX-03` or `IMPL-01, IMPL-02`
- State: `reviewed | planned | implemented | verified | partial | blocked`
- Evidence: exact commit and the strongest test/report reference, or `uncommitted`
- Next: one concrete next action, or `none`
```

Do not add hashes of report bytes, generated manifests, duplicate JSON, graph terminology, or
machine-local absolute paths. The handoff is for a human or the next agent, not another database.

## Selection and open work

- Prefer an explicit path from the user. If none was supplied, list plausible candidates and
  choose only when one is unambiguous from Git time, document metadata, and current branch.
- Never treat a filename containing `latest` as authority.
- Open work is derived when needed by following report → guide → implementation → verification
  links. An optional dated `docs/audits/open-threads-YYYYMMDD.md` is a disposable snapshot, not
  workflow state.
- Missing or contradictory links are reported as uncertainty. Do not manufacture history.

## Cost boundary

The lifecycle adds one short handoff block and exact IDs already useful in the documents. It
must not introduce a runtime package, repository-local state directory, Git ref namespace,
mandatory generated artifact, or test suite dedicated to lifecycle storage. If a future need
cannot be met by exact paths, stable IDs, Git history, and one independent verification report,
measure the failure first before adding machinery.
