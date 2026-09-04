# Tests Review — the six subjects a suite is measured on

Shared reference for `tests-review`. One file, not a numbered family: this skill states no
frontmatter area count, so its checklist has no split-file obligation and no tiling rule. Do not
rename this file to `tests-review-areas-NN-NN.md` — that name pulls it into
`review_area_families()` in `tests/test_skill_behaviour.py` and imposes contiguity, depth and
filename-range rules this checklist is deliberately outside of.

Every subject below asks one question about the **suite**, never about the code the suite covers.
For each: rate ✅ holds | ⚠️ weak | ❌ broken | N/A. Give the exact path or command that produced the
reading, and the concrete repair.

## The admission gate — read before writing any finding

A `CR-nn` row here is admissible only when all four of these are on it. A finding that cannot name
its reading is an opinion about a test suite, and this skill emits none.

1. **Measured reading.** A number or a literal command output, not an impression. Name the exact
   command you ran in the target repository and paste what it printed. "The unit tests look thin"
   is not a reading; `find . -name 'test_*.py' | wc -l` returning `3` is.
2. **Subject is the suite.** The defect must be a property of the tests, their configuration, or
   their cost. A bug in production code found while reading a test belongs to `/extended-code-review`
   or `/latest-changes-review`; name it in chat and drop it here.
3. **Repair that keeps the count.** The proposed change must not reduce what the suite asserts.
   Moving a test to a deeper lane, pinning a clock, or splitting a lane are repairs; deleting an
   assertion is not.
   A row whose only remedy is removal belongs to `/pragmatic-review`.
4. **Reproducible by a third party.** Someone with the target repository and this row must be able
   to re-run the reading and get the same value. A reading that depends on your session, your
   scratch directory, or a state you did not record is inadmissible.

## Three refusals

- **This lens never asks whether the code is correct.** Whether the implementation under test is
  sound, secure or fast is another skill's question. Finding a production bug through a test is a
  chat remark, not a `CR-nn` row.
- **This lens never proposes deleting coverage.** Excess tests, redundant fixtures and machinery
  that exists only about itself are `/pragmatic-review`'s subject, and its removal proposals go
  through their own report. Here, a test that costs too much is moved or repaired, never dropped.
- **This lens never runs a suite it was not asked to run.** Executing a target repository's tests is
  the operator's decision, taken per run. Where you did not run them, say so and read the
  configuration, the CI definition and the recorded history instead — a declared non-measurement is
  a legitimate result and is spelled `NOT MEASURED`, never guessed at.

## Subjects

### 1. Pyramid shape — what proportion of the suite asserts what

The one subject this file lands whole. The question is not "are there enough tests" — that is an
additive judgement the code-review lens already owns — but whether the **distribution** across
levels matches what the suite is asked to defend, and whether the repository can even tell.

- **Classify before counting.** Derive each test's level from something in the repository, not from
  its directory name alone: what it imports, what it starts, whether it opens a socket, a browser,
  a container or a database. Record the rule you used, because the counts mean nothing without it.
  A repository whose own configuration already declares levels (markers, tags, suites, projects,
  separate config files) has answered this; read that declaration and say you did.
- **Count each level and give the proportions.** Absolute counts plus percentages, with the exact
  command. Three numbers with no command behind them is the failure mode this bullet exists to stop.
- **Name the shape.** A pyramid has many fast isolated tests, fewer integrated ones, and fewest
  end-to-end. An **ice-cream cone** inverts it: the slowest, most brittle level carries the most
  assertions. A **dumbbell** has unit and e2e with nothing joining them, so no test ever exercises
  the wiring. An **hourglass** is the same defect stated the other way. Name which one you measured;
  "the pyramid is not ideal" names none of them.
- **Read the shape against the risk, not against an ideal ratio.** No proportion is universally
  correct. A library with no I/O legitimately has almost no integration tests; a thin service that
  is mostly wiring legitimately has few unit tests. The finding is a mismatch between where the
  assertions are and where the repository's own failures come from — read that from its issue
  history, its incident notes or its `git log`, and quote what you read.
- **An unclassifiable suite is the finding.** Where no rule separates the levels — one flat
  directory, no markers, no separate commands — the repository cannot separate its levels, cannot
  report, and cannot run a fast subset. That is a `CR-nn` row on its own, and its repair is the classification
  mechanism, not a ratio.
- **Check that the levels are actually reachable separately.** A declared level nobody can run
  alone is a label, not a level. Name the command per level, or record that none exists.
- **Repair shape:** introduce or fix the classification mechanism, then move assertions down a
  level where a cheaper test can hold the same guarantee — never by deleting the expensive one
  before the cheaper one is green.

### 2. Flakiness — does the same tree give the same verdict twice

- **Definition.** A test is **flaky** when it yields both outcomes across runs on one unchanged
  tree, with no code change between those runs. The unchanged-tree precondition is part of the
  definition and not advice: two different outcomes with a tracked-file change in between are two
  measurements of two trees, and that is not flakiness. State the tree you measured on — the exact
  commit, plus a clean working tree or the exact diff that was present for both runs.
- **Detection method.** Run the suite once. Take the **set of tests that went red**, and re-run
  exactly that set on the same tree. The rerun input is the red set and nothing else: a green test
  is never re-run to hunt for flakes, so detection costs what the failures cost rather than a
  multiple of the suite. Record the red set before the rerun, because the rerun's value is only
  readable against it.
- **Verdict.** A test that failed and then passes on rerun with **no code change between the two
  runs** is reported **flaky**, never reported fixed. A rerun pass is evidence of two outcomes on
  one tree, which is the definition; calling it fixed discards the only reading that was taken.
  A test red in both runs is a failure, not a flake, and leaves this subject.
- **Remedy.** For each flaky test propose both halves: quarantine it, or demote it to a deeper lane
  where its cost and its noise are paid less often — and name the **isolation defect** to repair,
  which is the actual finding. Shared mutable state, an unpinned clock or timezone, ordering
  dependence between tests, a real network or filesystem call, an unawaited task, and a fixed sleep
  standing in for a wait are the classes to look for. Quarantine without a named defect is a
  suppression, and this lens does not propose one.
- **Evidence beyond the rerun.** Where the target repository's CI history is reachable, read it for
  the same test showing both outcomes across runs and cite the runs. Where it is not reachable,
  report that absence by name — `CI history unreachable` with the reason — and still emit the
  verdict from the rerun evidence alone. CI history is corroboration, never a precondition of the
  verdict.
- **Non-detectability.** Where the target repository's runner cannot re-run a single test by
  identity, report that by name as a non-detectability of this subject. Do not approximate it by
  re-running the whole suite: that measures something else at a cost this lens has already refused.
  The repair is the ability to address one test, and that is the `CR-nn` row.

### 3. Per-test economics — what each assertion costs to hear

Read per-test durations from whatever the target repository's own runner already emits or already
persists — a `--durations` flag, a JUnit XML report, a JSON reporter, a CI timing artifact, or a
per-module timing record a runner writes to disk. This lens adds no selection behaviour to a runner
and it does not itself add timing instrumentation to a target repository; it reads a record that
already exists rather than manufacturing one.

- **Read a persisted record first, where one exists.** This toolkit's own gate runner is such a
  case: `python3 <resolved-toolkit>/tools/concurrent_test_run.py --timing-log <path>` appends one JSON Lines record per
  module, defaulting to `${XDG_STATE_HOME:-$HOME/.local/state}/plumbrule/gate-timings.jsonl`. Where a
  target repository's own runner persists an equivalent record, name its exact default path and the
  flag that writes it, and read it instead of asking an agent to re-measure a command that already ran.
- **Read cost against the contention indicator recorded beside it, never against wall clock alone.**
  A duration with no contention indicator conflates cost with crowding: the same unchanged module on
  this host measured 292.3, 158.8, 101.5 and 111.5 seconds across four runs with no code change
  between them. Where the record carries a load average, CPU time, or another contention indicator
  sampled at the same moment, report the two together and never collapse them into one number.
- **Where no such record exists**, the lens says so by name and falls back to what this subject does
  without one — a `--durations` flag, a JUnit XML report, a JSON reporter, or a CI timing artifact.
  It never fabricates a persisted record to fill the gap.
- **Report all six outputs.** (1) The **mean** single-test duration. (2) The **median**. (3) The
  **deviants** — the tests that sit far off the distribution, named individually, with the rule you
  used to call them so (a percentile such as p90 or p80, or a multiple of that middle value;
  state which). (4) The tests that **hang or wait** — a fixed sleep, a retry loop, a poll, a timeout that
  is being reached rather than avoided. (5) The tests that are **slow by construction** — a browser,
  a container, a real database, a build — which are expensive legitimately and are a lane question,
  not a repair. (6) The **set of tests that makes up 80% of total wall clock** and the **set that
  makes up 90%**, reported as named test sets, not as a percentage of the test count.
- **Non-measurement.** Where no machine-readable per-test duration source exists, the lens names the
  absent source — the runner, the flag it lacks, the report it does not write — and reports this
  subject as unmeasurable. It never estimates, never extrapolates a per-test figure from a whole-run
  time, and never divides a module total by that module's test count: division-by-count is refused
  by name, because it manufactures a distribution out of one number. An invented figure is worse
  than a named non-measurement.
- **Repair shape:** make the runner emit per-test durations first, then repair the waits and the
  deviating tests. The 80% and 90% sets are what a lane split is argued from; they are not
  themselves a proposal to delete anything.

### 4. Host reproducibility — does the suite answer the same on another machine

The failure mode is a suite that is green for its author and red for everyone else, which reads to
the next person as a broken change rather than as a broken configuration. This subject is
**configuration**, not sandboxing.

- **Check 1 — pinned, not floored.** Every toolchain the suite needs must be pinned to an exact
  version, not floored at a minimum. A `>=` constraint, an unpinned base image tag, a `.nvmrc` that
  names a major only, or a `packageManager` field absent where the ecosystem honours one is a floor,
  and a floor is reported as unpinned. Two hosts satisfying the same floor with different versions
  is exactly the drift this check exists to find.
- **Check 2 — the lockfile is actually used.** A committed lockfile proves nothing about the run.
  Read the command the suite's own install step executes and decide whether it honours the lockfile
  or resolves afresh. An install command that bypasses the lockfile is a drift source even though
  the lockfile is present and current.
- **Check 3 — CI image and documented local toolchain agree.** Compare the versions the CI
  definition selects against the versions the repository's own documentation tells a developer to
  select. Where the repository has no CI at all, report this check as **not applicable** by name; a
  missing CI is not a silent pass.
- **Output shape.** The result is a list of **named drift sources**, each with its location: every
  unpinned or floored toolchain with the file and line that floors it, every install command that
  bypasses the lockfile with the file it lives in, and every CI-versus-local disagreement with both
  values. A summary verdict such as "reproducibility is weak" names no drift source and is not a
  reading.
- **Out of scope.** Network denial, timezone probing and locale probing are outside this subject. A
  run of this lens never proposes them as remedies; a suite that is not reproducible because it
  reaches the network is a finding about the unpinned dependency it reaches for, stated as
  configuration.

### 5. Lane assignment — which tests run when, and is that written down

- **Read the declared lanes first.** A **lane** is a moment the suite is run at: what a developer
  runs per change, what a pull request runs, what a scheduled run covers, what runs before
  production. Read the lanes the target repository actually declares — in its CI workflows, its test
  configuration, its scripts, and its own documentation — and report them in the repository's own
  names.
- **Report each test's assignment** against those declared lanes, and check each declared lane is
  separately runnable: name the command that runs it alone, or record that none exists.
- **Report the two gaps separately.** (1) The **undeclared set**: every test that no declared lane
  claims, listed. A repository declaring exactly one lane still yields this set, and it is every
  test outside that lane. (2) **Documentation**: whether the assignment is written down anywhere a
  human or an agent can read, and where. A repository whose lanes exist in CI but are documented
  nowhere yields two readings — assignment present, documentation absent — never one collapsed
  verdict.
- **The refusal.** This lens ships **no lane taxonomy and no runtime threshold of its own**. It
  reads what the repository declares and reports against that. It never imposes `fast`/`wave`/`full`
  on a repository that declares different lanes, and it never proposes a seconds figure as the
  boundary between two lanes.
- **Vocabulary.** Say `lane` throughout. The word `tier` keeps its two existing meanings in this
  toolkit — a card's reasoning level and the tooling-maturity ladder — so no third one is minted
  here, and it is never a synonym for a lane.
- **Boundary.** This subject is a **review** of a target repository's declared lanes. It does not
  implement this toolkit's own gate depths and it does not add plan-time lane discovery to
  `impl-guide`; those are separate work, and a `CR-nn` row here never claims them.

### 6. Gate scope — can a gate that certifies one artifact narrow to it

A **gate** is any check the target repository declares as a precondition of accepting a change: a
hook, a CI step, a dispatcher entry, a documented command block. Some gates are about **one
artifact** — the file a change adds or edits — and launch a whole test module to certify it. This
subject asks, per such gate, whether the module it launches can restrict itself to that artifact or
runs whole every time. It is not subject 5 restated: that one reads *which lane* a test runs in,
this one reads *how much* a gate runs to answer a question about one file.

- **Derive the gate set from the target repository's own declaration.** Read what the target
  declares each gate runs — its dispatcher table, its workflow steps, its hook scripts, its
  documented gate block — and derive the set from that declaration, in the repository's own names.
  **A hand-written list of module names is the answer this subject exists to refuse.** A list is
  correct only for the gates that existed when someone typed it, so a gate added later is reported
  by a derived reading and is invisible to a listed one — and one gate repaired by hand then reads
  as the subject closing while its siblings still run whole. Record the command that produced the
  set; where no declaration can be derived, that inability is the reading and the missing
  declaration is the repair.
- **Report the two readings separately, never collapsed.** (1) The **unnarrowed set**: every
  declared gate whose module runs whole, with the number of tests each of those modules runs. (2)
  The **narrowing mechanism**, wherever one exists: whether a test's membership is **declared on the
  test itself** or **inferred** from something outside it — a name pattern, a directory, a heuristic
  over the source. An inferred membership silently reclassifies a test that is renamed or moved, so
  the two readings answer different questions and one collapsed verdict answers neither.
- **Give the count, not an impression.** What an unnarrowed gate runs is a number per gate; "it runs
  too much" is not a reading. Where the runner cannot report a module's test count without executing
  it, say so by name and read the declaration instead.
- **The refusal.** This lens ships **no narrowing mechanism, no scope vocabulary and no threshold of
  its own**. It never tells a repository what its selector, marker or class should be called, and it
  names no figure above which a gate is too wide. It **never proposes deleting a test to make a gate
  cheaper** either — that remedy belongs to `/pragmatic-review` under this file's second refusal.
  Here a wide gate is narrowed, and the suite asserts afterwards everything it asserted before.
- **No declared gates.** A target repository that declares none yields `N/A` with the command that
  found none — a declared non-measurement in the shape the third refusal requires, never an assumed
  absence.
- **Gates that run a whole suite by design.** Where no declared gate is about a single artifact, the
  unnarrowed set is empty and the reason is stated. That is a result, not a finding: a repository
  whose every gate certifies the whole tree has nothing to narrow to.
- **Boundary.** This subject is a **review** of a target repository's declared gates. It does not
  implement a narrowing mechanism for that repository, does not carry this toolkit's own gate scope
  into it, and a `CR-nn` row here never claims either.
