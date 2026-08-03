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
- only an independent `verified` outcome closes it, or an operator-confirmed `rejected` decision
  row (see `## Finding decisions`);
- a committed lifecycle artifact is immutable — corrections create a new linked file.

This guarantees retention and routing of emitted findings. It cannot guarantee that a reviewer
detects every defect in the first place. It also does not cover `HAND-nn` conversion-review
handoff-gap identities — a documented exclusion, not a gap in the tracked-prefix guarantee above:
carry-forward there is reviewer procedure until a measurably dropped row triggers guard-vocabulary
work (see `references/conversion-review-modes.md`).

## Canonical rows

Every actionable source item occurs exactly once in one `## Findings` table. The first cell is a
stable ID: `CR-nn`, `LCR-nn`, `PR-nn`, `UX-nn`, `CONV-nn`, `LEG-nn`, `VAULT-nn`, `IV-nn`, or
`OP-nn`. Details may follow elsewhere, but only this table creates finding identity.

Every implementation card starts with `### IMPL-nn:` and contains one or more exact sources:

```markdown
**Source:** `docs/audits/report.md#CR-01`
```

An implementation report contains one compact row per attempted card:

```markdown
## Card results
| Card | Outcome | Evidence |
|---|---|---|
| `docs/impl-guides/guide.md#IMPL-01` | implemented | commit + test |
```

Allowed implementation outcomes: `implemented`, `failed`, `skipped`, `blocked`.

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

Closure is optimistic: outcomes union across reports, so one `verified` holds even when another
disagrees. A verification that downgrades a card an earlier committed report marked `verified` to
`failed`, `partial`, or `blocked` MUST emit an `IV-nn` finding whose row names the downgraded card
(exact ref or bare ID, in any column); prose in `## Findings` creates no identity and never
counts. The checker enforces it per card. `not checked` abstains from the card and is not a
downgrade.

A merge or open-work snapshot creates no new finding. Its `## Finding projection` table puts every
original exact `path#ID` in the first cell exactly once; Handoff Scope contains the same refs.

## Finding decisions

A finding the operator decided against is closed by a decision row — the only closure outside an
independent `verified` outcome. Rows live under exactly this heading in a report under
`docs/audits/`, and Handoff Scope lists every ref they decide:

```markdown
## Finding decisions
| Finding | Decision | Confirmed by | Reason | Revisit when |
|---|---|---|---|---|
| `docs/audits/review.md#CR-27` | rejected | operator, session 2026-08-03 | no third party runs the workflow | a third-party action enters the workflow |
```

- `rejected` is the whole vocabulary. `duplicate`, `obsolete`, `deferred`, and severity-based
  auto-closes each need their own measured failure first.
- All five cells are mandatory, one decision per row, and the first cell is an exact `path#ID` ref —
  a bare ID collides across reports.
- `Confirmed by` names the operator and the conversation. A skill proposes rejections and never
  writes one itself; an unconfirmed rejection stays open and is reported as open.
- `Revisit when` is the **fact** that reopens the finding, never a date: a trigger reopens on
  reality, an expiry forces re-litigation on a schedule. No checker separates them, so that rule is
  yours — it only enforces that the cell is filled.
- A rejection closes only work no active guide plans. Overriding a live card would turn the escape
  hatch into a silent way to drop planned work, so such a row is an error.
- A committed decision is never edited. Reopening mints a new finding identity in a later report,
  like any other correction.

`open` stops listing a decided finding; the finding count is unchanged, because a rejection closes
a finding rather than deleting it. The checker enforces every rule above, plus the duplicate,
dangling-ref, and Handoff rules every other lifecycle row already obeys.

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

After a successful check, stage only the new lifecycle artifacts and commit them before declaring
the handoff durable. Several artifacts created in one operation may share one commit. Do not push,
merge, tag, or stage unrelated work unless the user asked. If the user explicitly forbids commits,
report that the result is saved but not covered by the no-loss guarantee.

To derive all still-open work without writing state:

```bash
python3 "<skill-dir>/references/finding_guard.py" open --root .
```

The command scans only active Markdown artifacts under `docs/audits/` and `docs/impl-guides/`.
Legacy documents without the five-field Handoff remain readable but are outside automatic state;
when needed, import their actionable rows into a new `OP-nn` Findings report first.

## Selection and cost boundary

- Prefer an explicit path. Automatic selection considers only complete five-field artifacts and
  only when one candidate is unambiguous. `latest` and file time are never authority.
- Merge reports and open-thread snapshots are presentation only. Cards reference original finding
  identities, not presentation row numbers.
- Do not persist the derived graph. Do not add a daemon, package dependency, repository-local state
  directory, Git ref namespace, transaction protocol, or generated artifact. Add machinery only
  after measuring a concrete failure this checker cannot expose.
