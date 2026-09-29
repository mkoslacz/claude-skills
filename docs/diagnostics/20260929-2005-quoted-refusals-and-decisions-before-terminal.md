# Quoted refusals stay failures; a decision before the terminal closes its held IV

Branch `codex/toolkit-post-alpha-repair-20260929`, from `98561433`; order
`toolkit-post-alpha-repair-20260929-985`. This fixes two defects. An independent review of
`98561433` and of the finished Asystent alpha cycle reproduced both. The evidence stays outside the
repository and is quoted here rather than copied, from
`~/.local/share/plumbrule/delivery-evidence/toolkit-98561433-review/`:
- `writer-checks-quoted-refusal-repro.json`
- `writer-checks-review.json`
- `landed-resume-repro.json`
- `landed-resume-code-review.json`

## 1. A quoted EPERM is the check's own failure

**Measured failure.** This check exited 75 (pending) instead of 1:

```
writer_checks.py run --family permission-tests -- python3 -c \
  "raise AssertionError(\"expected '[Errno 1] Operation not permitted' but got 'OK'\")"
```

It recorded the traceback's source line as the refusal. It then skipped the next check of the same
family. The runner treated any output line containing the signature as a refusal. The existing
quote test used the bare phrase without `[Errno 1]`.

**What reads a refusal now.** `environment_refusal(output)` reads the structure a runtime prints an
error record in, never where the words appear.

- **CPython.**
  - It reads the record that ends a traceback printed from column 0. Inside an exception group, the
    gutter is lifted first. The record follows deeper-indented frames. Blank lines of a 3.13+
    multi-line statement are allowed.
  - That record counts when it is an `OSError` whose errno slot reads `[Errno 1]` and whose words
    are the kernel's `operation not permitted`. asyncio puts its own words before those.
  - For pytest, the line that opens an `E` group counts when it is such a record.
- **Node.** Only the runtime's own print of an error object counts:
  - the uncaught print: its header is the first line after the source excerpt's caret, and
    `Node.js v…` ends it;
  - an entry of `node --test`'s failing-tests summary (`test at …`, then `✖ …`);
  - a failing TAP point that is neither `TODO` nor `SKIP`. `node --test` writes TAP when piped on
    Node 22. A point's YAML diagnostics are never read for any other record.

  The object must also be one the runtime raised: stackless, or a first frame (for TAP, the first
  line of its `stack`) in Node's core. A stackless TAP point also needs libuv's message. It then
  counts when its own top-level `code`, read from its own property block, is `'EPERM'`. When it
  prints no `code`, it counts when its message is libuv's: `listen EPERM: …`, `EPERM: …, chown …`,
  `kill EPERM`, `connect EPERM <address>` or `spawn <file> EPERM`. Its own `[cause]:` is read the
  same way.
- **A check the sandbox refuses to start.** This is read from the `OSError` itself
  (`errno == EPERM`).

Everything else is the check's own result, with its exit code, and its family keeps running. A
refusal the output cannot show is still recorded with `refused`. The capability probe's reading of
`ps` output is unchanged.

**Corpus.** An independent review ran 45 real runs through `98561433` and through the final reader.
The real refusals came from the kernel, or from Seatbelt `deny network-bind` via `sandbox-exec`.

These pend in both:
- a plain `os.kill`;
- unittest: single test, `-v`, exception groups, a blank line in a statement;
- asyncio `start_server`, `http.server`;
- pytest default, `--tb=native`, bind;
- Node `chownSync`, `fs/promises`, callback chown, a `[cause]` chain;
- `node --test` spec and TAP on Node 26 and the Node 22 default (`chown`, `chownp`, callback);
- the uncaught `listen` with `Emitted 'error' event`;
- `node --test` listen on Node 22 and 26, and `npm test`.

A logged, handled EPERM before an unrelated failure also pends in both (see Limits).

These changed:
- **Now pend.** `kill EPERM` did not pend at `98561433`: directly, under `node --test` spec and
  TAP on Node 26, and under Node 22's default.
- **Now fail, as quotes should:**
  - a doctest `Expected:` refusal, directly and as a unittest DocTestSuite;
  - a unittest `assertMultiLineEqual` diff of one;
  - a multi-line source literal quoting one.
- **Now fail, as the test's own failure:** a `t.mock` that throws its own `code: 'EPERM'` object,
  under spec and TAP.
- **Now fail, conservatively.** mocha, vitest and jest print the error their own way. mocha's diff
  can print a quoted stack exactly as it prints a real one.

Node test code throwing a message that names EPERM, and assertion diffs, fail in both.

A third review added more probes. These fail on Node 22 and 26:
- quotes inside TAP `expected:` scalars, assertion messages, relayed test stdout and uncaught
  multi-line messages;
- fake objects that are thrown or passed to a callback, except a plain object carrying libuv's
  exact message (see Limits).

These real refusals pend:
- in `before` and `beforeEach` hooks, `describe` and subtests;
- in ESM and in workers;
- a sandboxed `listen` or IP `connect`.

The structure table in `tests/test_writer_checks.py` gives each condition a case on each side.

## 2. A committed decision closes a held target IV at the artifact that first omits it

**Measured failure.** Asystent `972aaaa`:
- Verification 1142 emitted `IV-01` against the still `partial` `IMPL-135`, and 1620 carried it.
- The operator's committed `landed` row (`35cc661`) closed it before the terminal.
- O(3), written in `5a11fdc`, recorded `IV-01` leaving.
- `finding_guard.analyze` admitted the decision, yet public `resume` exited 1: `ledger target
  subset must retain every still-open target ref`.

`_require_next_snapshot` required every held target IV whether or not O(n) listed it. The target
subset must lie inside O(n), so no ledger row could pass. The owner therefore ran the terminal in a
worktree at the pre-decision `e8f52f7` and cherry-picked its ledger. That was a workaround, not a
route.

**Mechanism.**

- **Evidence.** `TargetIVDecisionClosure` names:
  - one canonical held IV;
  - one canonical `docs/audits/` decision report that plays no other role;
  - its word (`landed`/`rejected`/`discharged`, exact);
  - the commit that first wrote the artifact omitting the IV.
- **Where it is accepted.** At the first transition whose artifact omits the IV:
  - an observation whose O(n) omits it (`record_iteration`);
  - a verification whose carry table omits it (`accept_verification`);
  - a replan guide that leaves it uncarded (`accept_target_iv_guide`).

  Each transition checks that its own artifact does omit the IV. Any other omission still refuses
  as before. A closure applied before a verification or replan is undone when that transition
  raises, so a refusal leaves the machine unchanged.
- **Effect.**
  - The IV stays in the cycle's lineage, and the decision report joins the terminal report
    inventory.
  - No card outcome, spent round or bound changes.
  - A later carry row of the IV neither reopens it nor accounts for a downgrade.
  - A head carry table written before the decision is read the same way.
  - The IV cannot re-enter the target lineage.
- **Source of the closures.** `round_close.resume_machine` builds them from committed Markdown:
  - It uses a decision row the canonical reader admitted.
  - It reads only from a lifecycle corpus identical to HEAD. Uncommitted, untracked and ignored
    Markdown, directory entries, and entries hidden from `git status` (skip-worktree,
    assume-unchanged) all refuse, because an uncommitted report can widen what the reader admits.
  - The report's HEAD bytes must equal its bytes at the commit that first wrote the omitting
    artifact.
- **That anchor commit.** It comes from history, never blame: `git log --follow -M100%
  --diff-merges=first-parent`, walked forward. A shallow clone refuses, and so does an artifact
  whose oldest entry is a move with an edit, instead of anchoring later than the real first write.
  - For an observation, it is the first commit whose ledger holds that O(n) row, read as any line
    opening `| n |`, so a version the register reader refuses still counts. A later edit of the row,
    even one that changes what it omits, does not move it.
  - For a verification or guide, it is the commit that added it, through an exact move and
    including one a merge brings in. A near-copy, such as a successor ledger, is never followed into
    its source.
- **What closes nothing.**
  - a decision committed after that point, or read from a shallow clone;
  - an uncommitted one;
  - one in an ignored directory;
  - one outside a decision root;
  - a malformed or conflicting one;
  - one rewritten after the anchor;
  - one for another ref.
- **Other entry points.** `repair-preflight` and the terminal owner reach the same state through
  `resume_machine`. The public `resume` JSON is unchanged, so stored repair-preflight contexts stay
  comparable.
- **Contract text.** `references/prototype-delivery-phase-machine.md` now states the exception
  beside the retention rule. The edit is byte-neutral: redundant clauses of the same file were
  tightened, so no mandatory-path context figure moved.

**Consumer, read only.** At `972aaaa`, in a scratch clone, public `resume` exits 0:
- `ledger_iteration` 3, 15 refs, `open_target_ivs []`;
- five cards `verified`, `IMPL-135` `partial` (dirty);
- 2 of 2 rounds, `next_attempt: null`, next action BOUND;
- in memory, the target lineage's only open ref is `OP-05`.

In memory, the one closure is `landed`. Its report is `docs/audits/operator-decisions-20260929-1702.md`,
written in `35cc661`, anchored at `5a11fdc`, the commit that first wrote O(3). `repair-preflight`
refuses as BOUND. An in-memory BOUND stop leaves only `OP-05` unresolved.

History is unchanged:
- `e8f52f7` still reads O(2) with `IV-01` open;
- `35cc661` (decided, not yet observed) still refuses on the O(n) digest;
- `5a11fdc` reads O(3).

The committed terminal ledger (`fad816d`, produced at `e8f52f7`) is immutable history and still
lists `IV-01`. Since `972aaaa`, another session committed `a68c41e`, `47618eb` and `d7e7f2e`. They
contain the OP-05 `discharged` decision and O(4), and read-only public `resume` there returns
O(4), 14 refs. Its later `cc1b24b` adds a new source report whose five OP refs no observation of
this terminal ledger records. `resume` there therefore refuses on the O(4) digest, which is the
existing rule for a ledger behind the reader. This repair wrote nothing to the consumer.

## 3. A wait interrupted while it announces itself

The first full gate on this change failed one unchanged test:
`test_host_gate_lock.BoundAndReleaseTests.test_an_interrupted_waiter_leaves_the_holder_holding`.
Its last stderr line read `host gate lock: true was interrupted` where the test expects
`HOST_GATE_INTERRUPTED:`. The exit status, 130, was right both times.

`_wait` announced the wait before entering its `try`. A SIGINT that landed while that line was
still being written, just after the watcher had read it, escaped to `main`'s generic handler. Under
ten busy processes the test failed 1 run in 40.

The announcement now sits inside the `try`. After that change the test failed 0 runs in 80 under
the same load, and all 22 lock tests pass. This is the one change to `98561433`'s host-gate-lock
repair.

## Evidence

**New tests, final tree.**
- `tests.test_writer_checks`: 21 tests, including the structure table's subtests.
- `TargetIVDecisionClosureTests`: 22.
- `LandedTargetIVResumeTests`: 29, through the public `observe` and `resume`.
- `TerminalOwnerLandedDecisionTests`: 2, through the public `terminal` and the account-free owner
  transport.

All pass. At `98561433`, every repair case in these classes fails or errors. The only cases that
pass there are the retention controls: a real refusal still pends, and an omission without a
decision still refuses.

**Module runs.**
- Phase-contract module: 253 tests.
- The resume, observe and replan classes of `test_round_close` and `test_iv_identity`.
- The prose and context readers of the edited reference: change-brief, handoff, goal-loop,
  `test_skill_behaviour`, `test_version_consistency`, `test_lightweight_contract`.

**Static checks.** ruff format, ruff check, mypy and the skill payload budget all exit 0. The
mandatory-path reference stays at 42,410 B.

**Mutation checks.** Single mutations of each requirement-bearing condition were run against the
new classes. Every condition a review found unguarded now has a killing test. These include:
- the history walk (`--reverse`, `-M100%`, `--diff-merges`, `core.quotePath`);
- the shallow and hidden-entry refusals;
- the first-write rename refusal;
- Node's print contexts and TAP stack rule;
- the Python strerror and gutter rules;
- the contract's release, restore and exactness checks.

**Consumer, read only.** The values under section 2, measured at the final tree in scratch clones.
`git status` was unchanged.

**Review.** Three independent adversarial review rounds ran on frozen patches: 5, 5 and 3
reviewers, with mutation liveness. Their confirmed findings were repaired with regressions, and
the rest are listed under Limits.

**Gate.** This commit was written by `tools/lifecycle_gate_dispatch.py --execute --then-commit`.
That route commits only after the staged plan's gates exit 0 (the first run refused on the race in
section 3): lossless, python-integration (the published block, under the host gate lock),
shell-integration and node-integration.

## Limits

- **Other print shapes.** A real refusal printed in a shape these runtimes do not own is reported
  as the check's failure. That covers:
  - mocha, vitest and jest;
  - a logger's one-liner and other runtimes;
  - a line-prefixing workspace runner (`pnpm -r`, turbo, lerna);
  - `node --test` on Node 22 relaying a test file's module-scope crash as `# ` TAP comments;
  - a refusal that Node wraps, such as `AggregateError [EPERM]` from `localhost`, which resolves to
    two addresses;
  - a `cause` chain under TAP, which never prints the cause.

  That is the conservative direction, and the writer records such a refusal with `refused`.
- **A plain object that copies libuv's message.** A test that throws or passes a plain object with
  `code: 'EPERM'` and a message identical to libuv's prints, under TAP, exactly like a stackless
  callback refusal, and it pends.
- **Tests that raise EPERM themselves.** A test that raises its own `PermissionError(errno.EPERM,
  os.strerror(errno.EPERM))`, as this repository's simulated sandbox does, still pends. It cannot be
  told apart from the kernel's.
- **First match wins.** The first refusal record anywhere is used. A logged, handled EPERM before an
  unrelated failure pends that failure, as it did before.
- **Quoted traceback at column 0.** An exception message that quotes a whole traceback at column 0
  is still read as one, as it was before.
- **Decision before its observation.** A decision recorded before its observation leaves the ledger
  behind the reader. `resume` refuses on the O(n) digest until an observation records the IV
  leaving, as before.
- **Uncommitted Markdown.** While a closure is replayed, uncommitted lifecycle Markdown refuses the
  replay by name.
- **History.** `git log --follow` tracks one path for the whole walk. A row first written on a
  merged side branch, before a rename on the main line, is not seen.
- **Found by review, predating this change, and not reached through `resume`:**
  - `recover_pre_admission_block` empties the held set without a closure.
  - `record_iteration` commits an observation before `stop()` validates its handover.
