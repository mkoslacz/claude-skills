# Tests Review — the five subjects a suite is measured on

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
   Retiering a test, pinning a clock, or splitting a lane are repairs; deleting an assertion is not.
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
  through their own report. Here, a test that costs too much is retiered or repaired, never dropped.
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
  directory, no markers, no separate commands — the repository cannot tier, cannot report, and
  cannot run a fast subset. That is a `CR-nn` row on its own, and its repair is the classification
  mechanism, not a ratio.
- **Check that the levels are actually reachable separately.** A declared level nobody can run
  alone is a label, not a level. Name the command per level, or record that none exists.
- **Repair shape:** introduce or fix the classification mechanism, then move assertions down a
  level where a cheaper test can hold the same guarantee — never by deleting the expensive one
  before the cheaper one is green.

### 2. Flakiness — does the same tree give the same verdict twice

*Stub. Filled by the card that owns flakiness detection; the subject is a definition of flaky that a
run can decide, and detection by re-running only the tests that went red, never the whole suite.*

### 3. Per-test economics — what each assertion costs to hear

*Stub. Filled by the card that owns test economics; the subject is mean and median single-test time,
deviants, hangs and waits, and which percentage of the suite consumes 80% and 90% of the wall clock.*

### 4. Host reproducibility — does the suite answer the same on another machine

*Stub. Filled by the card that owns host independence; the subject is configuration pinned so the
same suite gives the same result on a different machine. This is reproducibility, not sandboxing.*

### 5. Lane assignment — which tests run when, and is that written down

*Stub. Filled by the card that owns tiering; the subject is whether the suite declares lanes —
module, pull request, nightly, pre-production — whether each lane is separately runnable, and
whether the assignment is documented rather than folklore.*
