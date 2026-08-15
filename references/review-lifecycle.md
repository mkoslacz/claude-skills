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
- only an independent `verified` outcome closes it, or an operator-confirmed decision row
  (see `## Finding decisions`);
- a committed lifecycle artifact is immutable — corrections create a new linked file.

This guarantees retention and routing of emitted findings. It cannot guarantee that a reviewer
detects every defect in the first place. It also does not cover `HAND-nn` conversion-review
handoff-gap identities — a documented exclusion, not a gap in the tracked-prefix guarantee above:
carry-forward there is reviewer procedure until a measurably dropped row triggers guard-vocabulary
work (see `references/conversion-review-modes.md`).

`## Expected effects` adds no closure: `verified` and a confirmed decision row remain the only two,
and an unmet effect opens a new finding rather than mutating an earlier outcome.

## Canonical rows

Every actionable source item occurs exactly once in one `## Findings` table. The first cell is a
stable ID: `CR-nn`, `LCR-nn`, `PR-nn`, `UX-nn`, `CONV-nn`, `LEG-nn`, `VAULT-nn`, `IV-nn`, `OP-nn`,
or `EFF-nn`. Details may follow elsewhere, but only this table creates finding identity.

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
in a cell that *is* that ref or ID by itself — any column, never a sentence containing it, and
never a row whose own ID is not `IV-nn`. The checker enforces it per card. `not checked` abstains
from the card and is not a downgrade.

A naming cell — the one the previous paragraph requires — may hold refs, IDs, and the punctuation
joining them only; no descriptive word. `holistic / IMPL-4` is prose, not a naming cell, by that
rule; write the bare ref (`IMPL-4`) instead so the row licenses cleanly. This is a decision, not a
gap: the rejection direction is fail-safe, and the alternative — naming the offending cell in a
refusal error — was considered and declined, because the rule is simpler to state than to detect
generically. Before that rule is applied, an HTML comment and a Markdown strikethrough span are
each stripped, marker and content together: an ID a rendered reader cannot see (`<!-- IMPL-01 -->`)
or one shown crossed out (`~~IMPL-01~~`) must not license reopening a `verified` card on the
strength of characters no reader is shown. A cell naming a card outside the stripped span still
licenses via that ref.

A merge or open-work snapshot creates no new finding. Its `## Finding projection` table puts every
original exact `path#ID` in the first cell exactly once; Handoff Scope contains the same refs.

## Finding decisions

A decision row is the only closure outside an independent `verified` outcome: for a finding the
operator decided against, or one whose work landed outside the cycle. Two closures, three words —
the vocabulary widens, the closure count does not. Rows live under exactly this heading in a `docs/audits/`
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
  report itself — unique per round and immutable — so the cell need not restate it. A decision
  confirmed outside a report-producing session (a verbal call, a ticket) is admissible on the bar
  `## Expected effects` already sets: reproducibility, not automation. No checker reads this cell's
  content, so that rule is yours, like `Revisit when` below — it only enforces that the cell is
  filled. A skill proposes decisions and never writes one itself; an unconfirmed decision stays
  open and is reported as open.
- `Revisit when` is the **fact** that reopens the finding, never a date: a trigger reopens on
  reality, an expiry forces re-litigation on a schedule. No checker separates them, so that rule is
  yours — it only enforces that the cell is filled.
- A rejection closes only work no active guide plans. Overriding a live card would turn the escape
  hatch into a silent way to drop planned work, so such a row is an error.
- `discharged` is that rule's one exception and is narrower than it: the finding's planned work
  already landed, and one remaining card cannot legally reach `verified` — a DoD naming text inside
  a committed, immutable report, say. It carries its evidence in a mandatory sixth cell,
  `Convergence evidence`, naming exactly two exact card refs: the `verified` card that carried the
  finding's substance and the card that cannot converge. The checker re-derives every structural
  half — both cards plan this finding, exactly one is `verified`, and every other card planning it
  is `verified` too, so a card that could still converge and merely awaits re-verification is
  ordinary open work and refused. A finding no guide plans takes `rejected`; that path already
  closes it. *Why* the named card cannot converge is the reason cell, and no checker reads it.
- `landed` closes a finding no card planned and nobody decided against: the work went in as a
  direct commit and the defect is measured gone. Three mandatory tail cells carry it —
  `Delivery commit`, exactly one commit the checker resolves in this repository; `Read how`, the
  command or named observation reading the finding's own observable; and `Value at decision`, what
  that reading produced. `rejected` closes work that was *not* done, so its reason is inherently a
  claim; `landed` closes work that *was*, so it must carry a reading a third party re-runs and
  `outcome-review` re-reads — the bar `## Expected effects` already sets. The checker resolves the
  commit and never runs the command: a report is data. It is no exception to the planned-work rule
  above; `discharged` remains the only one.
- A committed decision is never edited. Reopening mints a new finding identity in a later report,
  like any other correction.

`open` stops listing a decided finding; the finding count is unchanged, because a decision closes
a finding rather than deleting it. The checker enforces the location, the ref shape, the five-cell
(six for `discharged`, eight for `landed`) and three-word vocabulary presence checks, the
no-override-of-a-planned-card rule — a row it refuses records no decision, so a refusal never
doubles as the closure it refuses — the discharge preconditions above, the `landed` commit
resolution, and the duplicate, dangling-ref, and Handoff rules every
other lifecycle row already obeys. It never reads what a filled cell says: `Confirmed by` naming the
operator, `Revisit when` naming a fact rather than a date, and the reason a discharged card cannot
converge are all content, and all the author's.

## Managed mutation-probe worktrees

A mutation probe uses the single Git-native owner in
`references/scratch_workspace.py`, not an anonymous checkout. Construct
`ScratchWorkspace(repo, owner=..., ref=<full 40-character SHA>, owned_paths=...)` and enter an
owner context around its serial batch before entering an `operation(...)` only when the probe
actually mutates files. Resolving the SHA precedes allocation: the checkout is detached at that
exact commit, never at a moving branch or abbreviated ref. A standalone operation owns and closes
its own one-operation context; serial reuse requires the explicit owner batch context.

- Assign an explicit role-qualified owner: `worker:<identity>`, `integrator:<identity>`, or
  `verifier:<identity>`. One live owner has one path, reuses it serially across its batch, and
  distinct owners never share working files. A no-probe batch allocates nothing.
- The helper creates and resets only a linked worktree with per-command
  `git -c core.symlinks=true`; Git's worktree registry and the compact typed lock reason are the
  sole lease authority. Never invoke `git clone` (including local or no-hardlink variants) for a
  mutation probe, write Git configuration, retain a marker/receipt/daemon/ref, or retain a parallel
  checkout backend.
- Copy only declared relative owned files after the helper resets and cleans its own checkout.
  Reject absolute paths, `..`, `.git`, unsafe file types, and any source or target symlink
  traversal. Working files are isolated, but common Git administration is shared: child probes use
  argv only and may not mutate configuration, refs, hooks, worktree administration, reflogs, or
  object maintenance. `ScratchWorkspace.run()` applies the native filesystem-write boundary to every
  generic child and refuses before allocation when no such boundary is available. On Darwin that
  boundary is deliberately non-reentrant: a generic child already inside it cannot start a second
  `run()`. A nested repository is the motivating case: reusing the outer writable root would widen
  that inner repository's Git-administration authority. Its isolation is for Git-administration authority, not
  a promise to confine network or other hostile-code capabilities.
- The owner releases its exact registered path on success, setup/child failure, exception,
  `SIGINT`, or `SIGTERM`. It Git-cleans only that checkout while its exact valid row is registered,
  then revalidates the row before unlock and remove; if Git unregisters it but leaves the physical
  path, teardown fails closed and audit keeps the evidence. A direct child of the managed root with
  no registry row—including `.DS_Store`—remains foreign and outside teardown authority. Never use
  broad recursive temporary cleanup or `git worktree prune`. A later invocation may recover only a
  registered, valid, matching lease whose PID and process-start identity prove it dead; live,
  PID-reused, unprovable, malformed, unlocked, missing, symlinked, path-escaped, and foreign records
  remain for audit.
- `python3 references/scratch_workspace.py audit --repo . --assert-clean --json` is read-only
  closeout for integration and independent verification. It derives rows only from the Git registry
  and this repository's exact versioned managed prefix; it proves common-directory/object-store
  topology and residue without scanning or changing `tmp.*/probe`, `claude-501`, or any other
  unregistered/foreign temporary data.

## Expected effects

Every report emitting `## Findings` rows carries one row here per emitted row; a missing section, or
a finding without a row, is a defect of the report. A merge or open-work snapshot mints no finding,
so it carries none.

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
  now and no comparison later. `Value at emission` is what makes this structural rather than
  exhortative: a sentence of judgement cannot produce one.
- Where the observable is existence, not a quantity, the admissible form is the revert probe:
  `Observable` the named test, `Read how` revert the fix and confirm the test fails, `Value at
  emission` `no such test exists`.
- A revert probe is *specified*, never prose: the target path, a byte-exact payload (`old` → `new`,
  an empty `new` deleting it), the command, and the predicted reddened test set. Prose inside a
  payload, a payload not present verbatim in the target, and a mutation leaving the file
  byte-identical are each a defect of the spec — all three were measured. `tools/probe_runner.py`
  refuses all three before measuring anything, restores the working tree from a pre-run snapshot,
  and reports the reddened set as a difference against that same command's baseline. The author
  specifies; whoever integrates the round runs it.
- Mutation probes follow `## Managed mutation-probe worktrees`; the shared working directory is
  never their mutable checkout. The helper's per-command symlink configuration keeps tracked links
  functional without changing shared Git configuration.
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
