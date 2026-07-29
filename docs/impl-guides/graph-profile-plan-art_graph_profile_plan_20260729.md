# Implementation Guide — Lineage graph operation profiling

- **Source:** `docs/impl-guides/debt-and-capabilities-art_impl_20260729.md` — Finding 8
- **Generated:** 2026-07-29
- **Severity filter:** low — the one admitted efficiency finding is in scope
- **Toolkit version:** 1.28.0

## Lineage

- **Project:** `project_claude_skills` / `github.com/mkoslacz/claude-skills`; initiative `N/A`
- **Planning run / guide artifact:** `run_graph_profile_planning_20260729` / `art_graph_profile_plan_20260729`
- **Based on:** source artifact `art_impl_20260729` at
  `sha256:94c4ff66c058a4a5d10ad3e05e5d427750e7ae379b8ae5cdbd4f972e591b5012`,
  producing run `run_impl_20260729`, at exact source `ref_set`
  `repo_claude_skills` / `toolkit` →
  `sha256:2e4e33dc20fdbfee2d7c13d65086419c84cf317b8a083922d87fcce93f817baa`.
  That source ref is carried forward to the active graph; planning frontier at
  preflight was `evt_b8549f4558476105fc7a37b5`. This is one implementation
  report, not a merge.
- **Cases:** `case_bc794ebd44bd8ece0c109cd4` — `kind: defect`, open and
  unstarted. Every card below names this one source finding; the workstream is
  one diagnostic attempt against it.
- **Authority:** this immutable plan is not an attempt, integration,
  verification, merge, deployment, or live proof. It adds observability before
  choosing a performance repair; it must not claim the defect closed merely
  because a benchmark exists.

## Semantic retrieval

- **Semantic summary:** Finding 8 recorded that repeated full ledger reads,
  rather than projection CPU, dominated one implementation run. IMPL-11 has
  since removed the earlier per-event deep-copy term, so the historical
  412-event timings and the later 442-event improvement cannot decide the next
  optimization at today's 476-event graph. The toolkit has no reproducible
  operation inventory, fixture matrix, or phase-level measurements for the
  normal reader, writer, ingress, snapshot, and document-validation paths.
- **Delivery state:** planned — not implementation, verification, merge, or
  deployment evidence.
- **Source provenance:** Finding 8 in
  `docs/impl-guides/debt-and-capabilities-art_impl_20260729.md` at the source
  ref set above.
- **Retrieval terms:** lineage performance; full replay; graph operation
  census; ingress cost; artifact document scan; snapshot hashing; writer lock;
  phase-level benchmark

---

## New Patterns This Guide Introduces

| Pattern | Created by | Location | Used by |
|---------|------------|----------|---------|
| Derived normal-operation registry with an explicit recovery-only exclusion | IMPL-1 | `lineage/`, `tools/`, `tests/` | IMPL-2–IMPL-5 and future performance work |
| Disposable-ledger benchmark contract with structural, not millisecond, CI assertions | IMPL-2 | `lineage/`, `tools/`, `tests/` | IMPL-3–IMPL-5 |
| `lineage-profile/v1` report separating wall/CPU time, named stages, and function profiles | IMPL-3–IMPL-5 | `lineage/`, `tools/` | implementation report and the next admitted performance finding |

The profiler is an explicit diagnostic launcher, not a new ordinary graph
protocol command. Normal `references/lineage-v4.py` invocations must retain
their current stdout, writes, locking behaviour, and artifact semantics when
profiling is not requested.

---

## Workstream A — Make graph cost attributable before changing it

**Attempt:** `attempt_gp_a_lineage_profile`
**Hypothesis ID:** `hyp_d93c5e0ec02eff43` — `sha256:d93c5e0ec02eff433f0c6085d228c95c8e394e2e9ee920e6e25a982c8c305dfc`
**Root cause digest:** `sha256:8373941b3137630520b89fa9c981ac41ff5a932b908510f539071499b30a0844`

**Hypothesis:** A deterministic, phase-level benchmark over every normal public graph operation and representative ledger shape will identify the read, validation, document, lock, write, and postflight stages that dominate before a performance repair is chosen.

**Root cause:** The lineage toolkit exposes only whole-command timings and has neither a derived inventory of normal graph operations nor reproducible stage-level fixtures, so repeated full replays and ingress work cannot be attributed to a concrete bottleneck.

### IMPL-1: Derive the routine-operation census and its measurement contract

**Source:** `art_impl_20260729`#finding 8
**Case ID:** `case_bc794ebd44bd8ece0c109cd4`
**Source artifact:** `art_impl_20260729` at `sha256:94c4ff66c058a4a5d10ad3e05e5d427750e7ae379b8ae5cdbd4f972e591b5012`
**Severity/Priority:** low — efficiency
**Workstream:** A — Make graph cost attributable before changing it
**Model:** opus

#### Context

`lineage-v4.py` exposes 21 subcommands, but “common” is currently an
assumption. The normal skills call `lint`, `resolve`, `project-cases`, snapshot
creation and verification, artifact proof, ordinary writers and the four
ingresses in different combinations. The recovery-only `init`/
`recover-init` and legacy-cutover commands are also public, but are not routine
pipeline work. Several apparently small operations are not small: `graph_heads`
loads the graph, a normal writer validates a CAS candidate before the atomic
write, and an ingress layers preflight and a full postflight lint around that.

#### What to do

1. Derive a checked registry from the current CLI dispatcher and actual
   `*/SKILL.md` command sites; do not hand-maintain a number of commands or
   assume a parser entry is routine.
2. Make the `routine` suite cover the normal pipeline surface, at minimum:
   baseline projection primitives (`load_graph`, `graph_heads`); snapshot create
   and verify; `lint`; `project-cases` for all cases and one case; every valid
   `resolve` flow; `verify-artifact`; `append`, `record-integration`,
   `register-artifact`, and `impl-verify-record`; and `ingest-review` (fresh
   root and existing root), `ingest-proposal`, both `ingest-findings` forms,
   and `ingest-merged-review`.
3. Give every registry entry a stable id, read/write classification, scenario,
   expected outcome, declared event delta, timed callable, and post-run
   validation. A future normal operation must make the coverage test fail until
   it is classified.
4. Place `init`, `recover-init`, and all legacy bootstrap/archive commands in
   an explicit `recovery` group with their reason, rather than silently
   omitting them. Do not turn rare destructive recovery into the routine
   benchmark or run it against the working ledger.
5. Define report stages before timing: event discovery/bytes/JSON/validation/
   replay; registered-document hash and Findings parsing; snapshot walk/hash;
   request checks; lock wait/CAS/candidate replay; atomic write/fsync; and
   ingress postflight/result projection. An inapplicable stage is explicitly
   absent, not reported as zero.

#### Scope

- Files: `lineage/`, `tools/`, `tests/`, developer-facing profiling usage docs
- New files: a profile registry/contract module and its test module; a thin
  explicit launcher if no existing non-protocol entrypoint fits
- Dependencies: none

#### Definition of Done

- [ ] The normal-operation set is derived from code and skill call sites, with
      the routine/recovery classification and any exclusion printed in the
      report
- [ ] A test fails if a normal dispatcher operation is not classified
- [ ] Each routine entry declares its scenario, expected status, mutation
      boundary, event delta, and stage set
- [ ] No ordinary CLI command gains profiling output or a new required flag
- [ ] The complete derived census is pasted into the implementation report
      **(record-required)**

#### Edge cases

- A new command may be public but recovery-only; the explicit recovery reason
  is valid, a missing registry entry is not.
- `resolve` varies materially by flow; one generic “resolve” sample is not
  coverage of root-review, merge-review, and normal continuation paths.

#### Test scenarios

- **Unit:** mutate the derived command set or classification and prove the
  coverage check fires **(record-required)**.
- **Integration:** invoke the launcher’s census-only mode and compare its
  routine/recovery partition to the current CLI help and skill call sites.

#### Dependencies

- Blocked by: none
- Blocks: IMPL-2, IMPL-3, IMPL-4, IMPL-5

---

### IMPL-2: Materialize realistic, deterministic graph shapes outside the working tree

**Source:** `art_impl_20260729`#finding 8
**Case ID:** `case_bc794ebd44bd8ece0c109cd4`
**Source artifact:** `art_impl_20260729` at `sha256:94c4ff66c058a4a5d10ad3e05e5d427750e7ae379b8ae5cdbd4f972e591b5012`
**Severity/Priority:** low — efficiency
**Workstream:** A — Make graph cost attributable before changing it
**Model:** opus

#### Context

Timing the active repository would conflate its changing graph, the operator’s
files, and host cache state; timing a tiny synthetic event chain would erase
the artifact, Findings-table, multirepo, branch, retry, and reconciliation work
that normal commands perform. Existing fixtures and `LedgerHarness` already
cover parts of these semantics, but document-heavy `lint` needs real registered
artifact bytes, not a stubbed projection.

#### What to do

1. Build deterministic templates in `TemporaryDirectory` from the existing V4
   fixture contracts and real artifact-writing helpers. Freeze construction IDs,
   refs, documents, and timestamps so the template digest is reproducible.
2. Provide at least these named shapes: a scalable linear routine history; a
   document-heavy graph with registered and case-opening artifacts; a wide
   case/attempt graph; branch/reconciliation; multirepo; and retry/regression.
   Publish each shape’s event, byte, artifact, case, observation, and attempt
   counts in the report.
3. Start every read sample from an immutable template and every write sample
   from a fresh copy of that template. Materialization, copying, and request
   construction are setup, never hidden inside the timed interval.
4. Refuse a writer benchmark on `--root .`. A comparison requested from a real
   checkout may first copy it into a disposable directory, but it must profile
   only that copy.
5. Validate after every sample: the template digest has not moved; a reader
   changed no event/document bytes; a writer changed only its disposable copy
   by the declared event delta; and the completed shape lints cleanly. The
   deliberately ambiguous phase of the branch fixture must be checked as
   `ambiguous` before reconciliation, then `complete` after it.

#### Scope

- Files: new profile harness/fixture support under `lineage/` or `tests/`,
  existing V4 fixtures where reusable, `tests/`
- New files: deterministic fixture builder and isolated-root support
- Dependencies: IMPL-1

#### Definition of Done

- [ ] Two materializations of every shape have identical normalized manifests
- [ ] Every routine registry entry runs through a real public API against at
      least one declared shape
- [ ] The document-heavy shape makes `lint` hash registered documents and parse
      at least one real Findings table
- [ ] Read and writer isolation are proved by before/after template digests and
      expected disposable-copy event deltas
- [ ] The shape inventory with exact counts/digests is pasted into the
      implementation report **(record-required)**

#### Edge cases

- A naive event builder can produce a graph that projects but does not exercise
  registered-document validation; this card fails in that state.
- A writer’s timestamp must be valid relative to its fixture parent; construction
  must not rely on the host wall clock or accidentally trigger clock-skew rules.

#### Test scenarios

- **Unit:** deterministic materialization and manifest comparison for each
  shape.
- **Integration:** a normal writer, an ingress, and `lint` run on fresh copies;
  the source template and working repository remain byte-identical.

#### Dependencies

- Blocked by: IMPL-1
- Blocks: IMPL-3, IMPL-4, IMPL-5

---

### IMPL-3: Profile projection, reader, snapshot, and artifact-proof paths by phase

**Source:** `art_impl_20260729`#finding 8
**Case ID:** `case_bc794ebd44bd8ece0c109cd4`
**Source artifact:** `art_impl_20260729` at `sha256:94c4ff66c058a4a5d10ad3e05e5d427750e7ae379b8ae5cdbd4f972e591b5012`
**Severity/Priority:** low — efficiency
**Workstream:** A — Make graph cost attributable before changing it
**Model:** opus

#### Context

Current evidence contains whole-command wall times: Finding 8 measured 412
events before the deep-copy repair, while the integration receipt measured the
post-repair graph at 442 events. Neither identifies today’s contribution from
event bytes, JSON/replay, document checking, snapshot traversal, case
projection, or flow-specific resolver work. A single `load_graph` timer is
therefore necessary but insufficient.

#### What to do

1. Implement opt-in stage collection for the read surface from IMPL-1:
   `load_graph`, `graph_heads`, `lint`, `project-cases` (all and one), every
   valid resolver flow, snapshot creation/verification, and artifact proof.
   Disabled instrumentation must have no observable protocol output or write
   side effect.
2. Record wall time with `perf_counter_ns`, CPU time with `process_time_ns`,
   and a separate one-run function profile. Never mix `cProfile` time into the
   timing samples.
3. Report named function counts/times for the actual cost seams — event loading,
   graph build/clone, registered-document checks/entry parsing, file digesting,
   snapshot traversal, and any equivalent seam chosen from current code — along
   with the stage totals and input byte/count metadata.
4. Use a fixed warmup and at least five measured samples per operation/shape;
   preserve raw samples and emit min, median, p95, and max. Name views
   `fresh-process` and `steady-process` only when that is what was run; do not
   claim “cold cache” without a portable cache-control mechanism. State
   `filesystem_cache: uncontrolled` when it is not controlled.
5. Keep measurement results out of the repository by default. The launcher
   prints one `lineage-profile/v1` JSON result; optional raw JSON and profile
   files require an explicit path outside the snapshot-tracked tree.

#### Scope

- Files: profile harness/instrumentation seam, explicit launcher, `tests/`,
  developer-facing profiling usage docs
- New files: report schema/serializer and read-path tests as needed
- Dependencies: IMPL-1, IMPL-2

#### Definition of Done

- [ ] The read suite emits a valid report for every routine read entry and
      every declared shape/variant
- [ ] Each report row names its stages, wall/CPU samples and aggregates,
      function-profile counts, exact input shape, interpreter/host metadata,
      source isolation, and cache boundary
- [ ] No unit test asserts a wall-clock budget; schema, coverage, and structural
      counters are asserted instead
- [ ] The existing linear clone-count regression guard remains, and branch/
      reconciliation behaviour has its own bounded structural assertion
- [ ] One fresh implementation-run JSON digest and the human-readable summary
      are pasted into the implementation report **(record-required)**

#### Edge cases

- A one-case `project-cases` query still replays the graph today; its result must
  not be represented as an indexed lookup.
- A resolver that returns an expected refusal/ambiguity is a valid measured
  operation only when the registry declares that status.

#### Test scenarios

- **Unit:** report schema and required stage/counter fields, using a deterministic
  clock seam rather than elapsed-time assertions.
- **Integration:** run the entire read suite twice; each run leaves its template
  unchanged and produces coverage-complete JSON.

#### Dependencies

- Blocked by: IMPL-1, IMPL-2
- Blocks: IMPL-5

---

### IMPL-4: Profile ordinary writers and every ingress without touching the live ledger

**Source:** `art_impl_20260729`#finding 8
**Case ID:** `case_bc794ebd44bd8ece0c109cd4`
**Source artifact:** `art_impl_20260729` at `sha256:94c4ff66c058a4a5d10ad3e05e5d427750e7ae379b8ae5cdbd4f972e591b5012`
**Severity/Priority:** low — efficiency
**Workstream:** A — Make graph cost attributable before changing it
**Model:** opus

#### Context

The current likely multiplier is not just linear replay. `append`-family
operations read heads and revalidate a candidate under their writer lock;
`register-artifact` and `record-integration` also hash receipt bytes; and the
ingresses combine preflight, append, document work, a full postflight lint, and
result projection. Measuring only the happy-path event write would hide exactly
the cost the operator experiences.

#### What to do

1. Benchmark `append`, `record-integration`, `register-artifact`, and
   `impl-verify-record`, plus every ingress variant from the registry, through
   their real public APIs on fresh disposable copies.
2. For each write report, separate setup from the timed call and attribute lock
   wait, head/CAS read, request/schema checks, candidate event load/replay,
   receipt/artifact hashing, atomic encode/write/fsync, postflight lint, and
   final projection. Report event-file and document byte deltas after validation.
3. Exercise both serial success and a declared contention/CAS-conflict scenario
   where the current contract supports it. A rejected competing writer is an
   expected outcome, not a reason to silently skip lock/CAS measurement.
4. Cover ingress bootstrap and existing-root review; proposal; request and
   document-driven findings; and multi-source merge with real, valid source
   receipts. Report which nested operations are intentionally repeated rather
   than calling every repeated graph load “waste”.
5. Keep all scratch directories, raw profiles, output JSON, locks, and Python
   caches outside the working tree. Assert the main root’s event heads and
   tracked bytes before and after the suite.

#### Scope

- Files: profile harness/instrumentation seam, explicit launcher, fixture
  support, `tests/`
- New files: write/ingress scenario support as needed
- Dependencies: IMPL-1, IMPL-2

#### Definition of Done

- [ ] Every normal writer and ingress registry entry has a successful,
      validated disposable-root measurement; declared conflict cases have their
      expected status
- [ ] The report attributes the full writer lifecycle rather than only the final
      file write
- [ ] Ingress reports expose preflight, append, document/receipt work,
      postflight lint, and result stages when those stages actually run
- [ ] The harness proves the live root did not gain an event, artifact mutation,
      cache, or output file
- [ ] One implementation-run JSON digest and write/ingress phase table are
      pasted into the implementation report **(record-required)**

#### Edge cases

- `ingest-findings --artifact-file` has a distinct document-read path; it is
  not interchangeable with a request carrying rows.
- A profile harness must never use an unchecked event writer as the operation
  being timed; such helpers may construct only a fixture’s known branch shape.

#### Test scenarios

- **Unit:** mutation boundaries and declared event deltas for every writer
  scenario.
- **Integration:** serial and conflict writer runs on copies, followed by lint;
  compare the original working root before and after.

#### Dependencies

- Blocked by: IMPL-1, IMPL-2
- Blocks: IMPL-5

---

### IMPL-5: Make the evidence reproducible and route the next optimization honestly

**Source:** `art_impl_20260729`#finding 8
**Case ID:** `case_bc794ebd44bd8ece0c109cd4`
**Source artifact:** `art_impl_20260729` at `sha256:94c4ff66c058a4a5d10ad3e05e5d427750e7ae379b8ae5cdbd4f972e591b5012`
**Severity/Priority:** low — efficiency
**Workstream:** A — Make graph cost attributable before changing it
**Model:** opus

#### Context

A benchmark that only prints one local number will rot as the append-only ledger
and hardware change; a benchmark that imposes a fixed millisecond threshold in
CI will be flaky. The useful durable output is a complete operation/shape
matrix, raw samples, stage/function attribution, and explicitly bounded
environmental context — enough to select a repair without pretending a result
from one laptop is a universal service-level objective.

#### What to do

1. Finalize and validate `lineage-profile/v1`: tool/source revision; Python,
   OS, architecture and CPU metadata; scenario version/digest; graph counts and
   bytes; operation/stage status; raw wall/CPU samples and aggregates;
   function-profile rows; isolation validation; and stated cache/comparability
   limits.
2. Add non-flaky tests that derive coverage, validate report shape, confirm every
   operation goes through its public API, and prove template/live-root isolation.
   Test required report fields and structural counters, never a runtime maximum.
3. Document one explicit invocation using `python3 -B` and cache/output paths
   outside the repository. State that invoking it never records a graph event,
   and that its write scenarios operate on copied roots only.
4. Run the whole routine matrix against the current checkout and paste the JSON
   digest, operation census, shape table, and phase summary into the immutable
   implementation report. Record the current graph size beside every headline
   timing so historical 412/442-event evidence is not silently compared to it.
5. Route the resulting bottleneck as evidence, not an ad-hoc patch: if a
   concrete defect remains, write it in the implementation report’s `## Findings`
   table and admit it with `ingest-findings --artifact-file`; if the source
   defect persists after this diagnostic attempt, say so during `/impl-verify`.
   Do not rewrite this sealed guide or close `case_bc794ebd44bd8ece0c109cd4`
   from the profiler itself.

#### Scope

- Files: profile harness/launcher/docs, `tests/`, eventual implementation
  report only
- New files: none required beyond the prior cards
- Dependencies: IMPL-3, IMPL-4

#### Definition of Done

- [ ] `lineage-profile/v1` is documented, schema-tested, and emitted by a
      complete routine suite without writing to the working tree
- [ ] The full matrix has no unclassified normal operation and no unvalidated
      writer scenario
- [ ] The implementation report records exact graph shape, environment,
      operation coverage, raw-report digest, phase summary, and limitations
- [ ] Any follow-on optimization is admitted as a finding or remains an openly
      persistent defect; it is not smuggled into this guide
- [ ] The four cache-redirected quality gates from `CLAUDE.md` pass

#### Edge cases

- A profile can show a different dominant stage on another filesystem; that is
  evidence with an environment boundary, not grounds to discard the sample.
- Raw profile output can be large; it stays at an explicit external path while
  the implementation report records its digest and summary.

#### Test scenarios

- **Unit:** remove a required operation, report field, or isolation assertion
  and prove its corresponding test fails **(record-required)**.
- **Integration:** run the documented routine invocation, then show `git status`,
  graph heads, and `lint` unchanged for the real root.

#### Dependencies

- Blocked by: IMPL-3, IMPL-4
- Blocks: nothing

---

## Handoff — observations this planning run made about the pipeline

No separate finding is handed off from this planning run. The reconnaissance
only decomposed and rechecked the already admitted Finding 8 behind
`case_bc794ebd44bd8ece0c109cd4`; it did not observe a distinct defect whose
four finding cells could truthfully be reproduced in a scoped review. If the
implementation matrix exposes one, it belongs verbatim in that implementation
report’s `## Findings` table and is admitted from there — never retrofitted into
this immutable guide.

---

## Execution plan

### Round 1 (sequential)

- Workstream A — IMPL-1 → IMPL-2 → IMPL-3 and IMPL-4 → IMPL-5

The cards intentionally share one profiler contract, fixture set, output schema,
and isolated writer harness. Do not split them across independent worktrees:
that would create incompatible registries and make the measured matrix
non-comparable. IMPL-3 and IMPL-4 may be reviewed side by side only after
IMPL-1 and IMPL-2 have landed, with one owner resolving any shared
instrumentation/output changes before IMPL-5.

### Round 2 (sequential) — Integration

Run the routine matrix once on the integrated code, capture the required report
evidence, run the four cache-redirected gates, record the implementation
attempt/integration in the graph, and leave closure to `/impl-verify`. A
benchmark result is diagnostic evidence; it is never a self-authored closure.

## Handoff to the attempt writer

| Workstream | Attempt | Hypothesis ID | Hypothesis digest | Root cause digest | Cases |
|---|---|---|---|---|---|
| A | `attempt_gp_a_lineage_profile` | `hyp_d93c5e0ec02eff43` | `sha256:d93c5e0ec02eff433f0c6085d228c95c8e394e2e9ee920e6e25a982c8c305dfc` | `sha256:8373941b3137630520b89fa9c981ac41ff5a932b908510f539071499b30a0844` | `case_bc794ebd44bd8ece0c109cd4` |

The case is `kind: defect`, so its attempt carries `root_cause_digest`, never
`approach_digest`. Only a later `/impl-verify` may close it, and only as
`verified_resolved` if the original efficiency defect is actually no longer
observed; this profiling attempt can validly leave it open as `persists` or
`inconclusive`.
