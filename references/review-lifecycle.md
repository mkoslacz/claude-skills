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
  When it is itself the defect, see `references/committed-artifact-repair.md`.

This guarantees retention and routing of emitted findings. It cannot guarantee a reviewer detects
every defect first. It also excludes `HAND-nn` conversion-review handoff-gap identities — an
exclusion: carry-forward is reviewer procedure until a dropped row triggers guard-vocabulary work
(see `references/conversion-review-modes.md`).

`## Expected effects` adds no closure: `verified` and a confirmed decision row remain the only two,
and an unmet effect opens a new finding rather than mutating an earlier outcome.

## Canonical rows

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
gap: the rejection direction is fail-safe, and naming the offending cell in a refusal error was
declined — the rule is simpler to state than to detect generically. Before that rule is applied, an
HTML comment and a Markdown strikethrough span are each stripped, marker and content together: an ID
a rendered reader cannot see (`<!-- IMPL-01 -->`) or one shown crossed out (`~~IMPL-01~~`) must not
license reopening a `verified` card on the strength of characters no reader is shown. A cell naming
a card outside the stripped span still licenses via that ref.

A merge or open-work snapshot creates no new finding. Its `## Finding projection` table puts every
original exact `path#ID` in the first cell exactly once; Handoff Scope contains the same refs.

## Durable evidence and compact projection

The complete immutable report or terminal ledger is authoritative. It retains every card/effect
row, detailed evidence, routing and protected-admission envelope, gate/probe result, and the four
independent cost dimensions. Runtime tokens and spend may be literal `unavailable`; local counts
and timings may not. Only after that artifact is saved, staged-role checked, committed, and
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

## Managed mutation-probe worktrees

A mutation probe has one sole generic entry point:

```text
python3 <resolved-toolkit>/references/scratch_workspace.py run-probes --repo <target-repository> --ref <exact-40-character-commit-sha> --owner <worker|integrator|verifier>:<identity> --spec <source-relative-spec-path> [--spec <path> ...] [--overlay <source-relative-path> ...] --max-live-owners <positive-integer> --max-managed-bytes <positive-integer> --min-free-bytes <positive-integer> --json
```

Resolve `<resolved-toolkit>` from the real path of the active installed skill, independently of
the target repository and current working directory. `--repo` names that target; specs and overlays
are validated target-repository-relative paths. Callers never construct the workspace, open its
low-level context, execute the child runner directly, or own a probe subprocess.

- Give every parallel agent a unique role-qualified `worker:<identity>` owner. Use a distinct
  `integrator:<identity>` for integrated-wave evidence and `verifier:<identity>` for fresh
  verification; never reuse one identity across agents. Distinct owners may execute concurrently.
  Each invocation retains its JSON admission, result, and exact owner-local closeout, which proves
  only its lease, registration, and deterministic path absent while preserving valid live peers.
- Supply all three positive capacity inputs explicitly. Admission counts live owners and records
  the limits, conservative estimate and method, free-space input, observed pre/post managed bytes,
  owner concurrency, and any refusal. It happens before managed-root creation and linked-worktree
  allocation; refusal never falls back to source execution or another checkout route. Do not claim
  a universal percentage or global zero while another valid owner is live.
- The helper creates only a linked worktree, materialised with per-command
  `git -c core.symlinks=true`; Git's registry and typed lock reason are the sole lease authority.
  Never invoke `git clone`, create a private object store, write shared Git configuration, or retain
  a marker, receipt, daemon, extra ref, sweeper, or parallel backend. Common Git administration is
  shared, so the child may not mutate configuration, refs, hooks, worktree administration, reflogs,
  or object maintenance. The boundary is macOS-only and deliberately non-reentrant on Darwin, and
  does not promise network or hostile-code confinement; off Darwin the route refuses before
  allocation and the card records that refusal.
- The owner releases its exact registered path on success, setup/child failure, exception,
  `SIGINT`, or `SIGTERM`. It Git-cleans only that checkout while its exact valid row is registered,
  revalidates before unlock/removal, and fails closed if a physical path remains. Unregistered
  children such as `.DS_Store` stay foreign. Never use broad recursive cleanup or `git worktree
  prune`; recover only an exact typed lease whose PID and process-start identity prove it dead.
- The integrator waits until every worker has joined or reached a terminal state, closes its own
  batch, verifies source status, tracked/untracked bytes, index, local/shared Git configuration,
  refs, and Git administration unchanged, then runs the read-only global gate:

  ```text
  python3 <resolved-toolkit>/references/scratch_workspace.py audit --repo <target-repository> --assert-clean --json
  ```

  A fresh verifier first establishes exclusive ownership, closes its verifier batch, repeats the
  source-integrity proof, and repeats this global gate. Implementation and verification reports
  retain the capacity inputs, estimate/method, observed bytes, concurrency, owner-local closeouts,
  refusal evidence if exercised, source-integrity proof, and final post-join audit.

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
  now and no comparison later.
- Four shapes are inadmissible whatever else they satisfy: an **absolute line range** in a file
  the fix edits, because the round's own edits move the code and the reader then returns a
  stale-but-identical value — a false pass indistinguishable from a real one; **one spelling of a
  call**, where the behaviour and not the spelling is the subject; a **whole-graph count** such as
  `open findings: N / M`, which moves with other work; and a literal `|` in any cell, which
  splits the row the reader sees — write `&#124;`.
- Where the observable is existence, not a quantity, the admissible form is the revert probe:
  `Observable` the named test, `Read how` revert the fix and confirm the test fails, `Value at
  emission` `no such test exists`.
- Spec: target, byte-exact payload, command and the predicted reddened test set. `Probe results`: use exact seven
  columns ordered; zero rows = no claim/evidence; prose claim fails. Rows claim;
  entity-blank cells fail. ``probe-payload:v1:<base64url>`` = unpadded base64url of UTF-8 JSON keys
  `after`, `before`, `new`, `old`, `target`. Target=decoded `target`; old/new=
  `before + old/new + after`. At commit: regular UTF-8 target; old unique in normalized text/bytes;
  change non-inert. Newlines and `|` round-trip. Prose/ellipses/flattening/ambiguity/
  spec/overlay refs fail. Runner restores; reports baseline difference.
- Specs batched into one probe run must target disjoint assertions: no two specs in the same
  invocation may predict the same reddened test. An attribution a batch leaves ambiguous — two
  specs' predicted sets overlap, or the reddened set does not resolve to a single spec — is settled
  by re-running each mutation alone, never by reasoning about which one caused it.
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

After a successful check, stage only new lifecycle artifacts and commit before handoff; a batch
may share a commit. No push, merge, tag or unrelated stage unless asked. If commits are forbidden,
report the result saved without the no-loss guarantee.

### Staged role gate

Stage exact paths (not `git add -A`), with no unstaged/untracked work, then run `python3
tools/lifecycle_gate_dispatch.py --root . --path <path> --execute` (repeat `--path`). The actual
default is `full-staged-v2`: every lifecycle-only staged plan runs the complete eight-reader
Markdown union; executable and mixed plans retain their integration/de-duplication behavior.
The explicit `--route candidate-role-aware-v3` arm derives role/superset plans from NUL-safe index
blobs and records rename/delete/typechange; it is shadow-only pending prospective D2 admission and
never cuts over by being run. `finding_guard.py` likewise defaults to `full-no-cache-v2`; only
explicit `--reader-route candidate-memoized-v3` exercises its process-local shadow cache. Retired
V2 candidate flags are rejected rather than aliased to a new observation revision.

Every plan includes `finding_guard.py check`. Candidate role plans use code-owned readers;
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

### V3 shadow-result handoff

`references/runtime-execution.md` → `### V3 prospective B0 shadow contract` is the sole policy
for a V3 observation. Before its candidate arm starts, the implementation report carries the frozen
prospective B0 declaration; it cannot call that candidate admitted or default. The declaration freezes
source/assertion/seed bytes and their hashes, routes, argv hashes, primary metric, and tolerances, but
not its impossible future report `head`. After that report commits, the later fresh protected verifier
binds observation `head` exactly to the report commit and recomputes its clean tree and deliberately
seeded distinct index before accepting the external result. Its seed is the runtime contract's
canonical ordered replace-manifest: the verifier re-reads every expected report-HEAD blob, verifies
the declared base hash, applies the exact staged bytes, and blocks any path/action/base mismatch.
It also re-extracts the closed primary metric from each producer-owned raw stream rather than trusting
a caller-supplied value. The verification report embeds that raw JSON and SHA-256, records its exact
cleanup, and checks the declaration-to-observation binding. This temporary transport creates no
repository artifact, lifecycle state, registry, sidecar, or cache. Until a separate admitted
selector-only guide changes one route, every table fallback in that contract remains the live default;
an economy collector cannot own the verdict or make that default claim.

### Node gate carry-forward

The Node repository-file subject set is `design-prototype/**` plus cited
`references/design-prototype-*.md`. Its sole outside-tree file reader is the template contract,
limited to those citations; audit time/data and runtime are separate live inputs.

Always rerun `npm ci`, live `npm audit --json`, `node quality/check-npm-audit.js`, `npm run test`,
and `npm run test:coverage`: audit/policy inputs can change without a repository diff, and
tests/coverage are runtime/load-sensitive. No aggregate Node verdict carries. Only deterministic
local `npm run format:check` and `npm run lint` are carry-forward eligible. First run successfully:

```text
git diff --name-only <verified-base> HEAD -- design-prototype/ 'references/design-prototype-*.md'
git diff --name-only -- design-prototype/ 'references/design-prototype-*.md'
git diff --cached --name-only -- design-prototype/ 'references/design-prototype-*.md'
git ls-files --others --exclude-standard -- design-prototype/ 'references/design-prototype-*.md'
```

All deterministic-command evidence fields are required:

```text
verified_base
head
canonical_cwd
worktree_git_dir
node_version
npm_version
platform
committed_subject_diff
tracked_subject_diff
staged_subject_paths
untracked_subject_paths
subject_comparison_statuses
started_at
ended_at
commands
log_path
```

Citation fields `directly_read`, `log_path`, and `log_sha256` bind the complete prior-log read.
Freshly compare commits, cwd/Git-dir, Node/npm/platform, and four zero-status empty results. `commands` must be the eligible
ordered set with unabridged stdout/stderr, zero exits, and start/end bounds. Any changed subject,
wrong runtime/checkout, partial log, nonzero, digest failure, or missing/mismatch reruns both
deterministic commands. This never carries Python or a report-staged reader.

The default remains ordinary `full-node-execution-v2`. A prospective-only
`candidate-node-reuse-v3` observation uses `tools/node_gate_evidence.py`, never a shell or a
caller-supplied command: it permits only `npm run format:check` then `npm run lint`. After protected
admission has supplied terminal-writer evidence, one evidence-only producer and exactly two sorted
named consumers run serially in the same checkout under one distinct `verdict_owner`. The tool binds
that supplied evidence; the fresh protected verifier independently proves workers terminal. A B0
seed request binds one exact non-empty staged path set/index plus matching staged and worktree bytes;
an absent, mismatched, or extra staged path refuses before Node. This is the candidate's one closed
exception to the preceding empty staged comparison, never permission for general dirty state. The tool creates one
outside-repository mode-0700 batch, an O_EXCL mode-0600 sentinel, one mode-0600 envelope, and two
ordered mode-0600 consumer claims. It recomputes the binding immediately before each fixed action,
before sealing complete, and before emitting reuse; a changed binding discards the candidate evidence
and runs the ordinary fixed pair. The protected coordinator's exclusive serialized-checkout admission
is the atomicity boundary: this ephemeral batch serializes this tool only and cannot lock arbitrary
external writers. Node setup/audit/test commands, Python, report readers, and probes remain
independent and always follow their own rules.

For `deterministic-node-reuse-v3`, `tools/optimization_shadow.py` accepts only the closed
`node-gate-evidence-v3` raw receipt. It derives exactly four control actions or two candidate
actions from the fixed argv records and the two ordered claims. Its canonical full action-plan argv
hash is prospective only — closed route, fixed argv, the two predeclared consumers, and batch protocol,
never HEAD/tree/index/runtime/output — while the observed binding fingerprint separately retains and
compares the actual staged set/index. It requires equal output and binding fingerprints across arms,
and refuses a caller counter or the old slim receipt shape. The batch creates no repository artifact
and cleanup refuses an unknown or partly consumed batch.

To derive all still-open work without writing state:

```bash
python3 "<skill-dir>/references/finding_guard.py" open --root .
```

The command scans only active Markdown artifacts under `docs/audits/` and `docs/impl-guides/`.
Legacy documents without the five-field Handoff remain readable but are outside automatic state;
when needed, import their actionable rows into a new `OP-nn` Findings report first.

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

## Selection and cost boundary

- Prefer paths. Auto-select complete five-field artifacts with one unambiguous candidate; `latest` and file time are never authority.
- Merge/open snapshots are presentation; cards reference original identities, not presentation rows.
- Add no daemon, dependency, repo state, Git namespace, transaction protocol, or generated artifact; add machinery only after a measured failure this checker cannot expose.
