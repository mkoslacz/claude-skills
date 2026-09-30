# A writer check pends only when a refusal is its only failure record

Branch `codex/toolkit-writer-result-repair-20260929`, from `8d48353a`; order
`toolkit-writer-result-final-20260929-8d`, message `dual-fix-20260929-toolkit`. This closes the
part of review finding T-01 that `8d48353a` left open. The evidence stays outside the repository
and is quoted here rather than copied, from
`~/.local/share/plumbrule/delivery-evidence/toolkit-8d48353a-review/`:
- `t01-residual-cli-repro.json` (the two public reproductions below);
- `t01-review.json` (the finding);
- `t01-public-cli-repro.json` (eight controls that already passed).

## Measured failure

Both runs go through the public `writer_checks.py run --family product-tests -- python3 -c …`,
followed by `print('CHECK DID RUN')` in the same family.

| Program | `8d48353a` | This change |
|---|---|---|
| A real kernel EPERM (`os.kill(1, 0)`) caught and printed with `traceback.print_exc()`, then an unrelated uncaught `AssertionError` | 75, `refusal`+`pending`; next check 75, not started | 1, `ran`; next check 0, `CHECK DID RUN` |
| One `AssertionError` whose multi-line message quotes a whole `PermissionError: [Errno 1]` traceback from column 0 | 75, `refusal`+`pending`; next check 75, not started | 1, `ran`; next check 0, `CHECK DID RUN` |

`environment_refusal` returned the first refusal-shaped record anywhere in the output. It never
asked whether the same output also recorded another failure. The `8d48353a` record listed both
cases as Limits ("First match wins", "Quoted traceback at column 0"). A Limit did not meet the
requirement: a real test failure stays a failure, and under uncertainty a check is not turned
into an environment refusal.

## Rule

A refusal is reported only when every record the reader reads is one; the first is recorded. At
each place the reader reads, a record that is not a refusal returns `None`. The check then keeps
its own result and exit code, and its family keeps running. The places:
- a CPython traceback record at column 0, behind an exception group's gutter too;
- a group member CPython never raised, which prints no traceback, read at its first line;
- pytest's `E`-group opener;
- Node's uncaught print;
- a `node --test` failing-tests entry (`test at …`, then `✖`/`⚠`);
- a failing TAP point.

**Not a record of its own.** Each case is taken from Node's own `formatTestReport` on Node 22.22.3
and 26.0.0, or from CPython 3.14 and pytest 9.1.1:
- a TODO or SKIP point or entry. In the summary this is a `# <reason>` that is not `EXPECTED
  FAILURE`, after Node's own duration: the last `(<ms>.<fraction>ms)` on the line;
- a progress row: unittest's bare `E`, and pytest's `E  [100%]`, `E [1/1]` or `E  530.1us`;
- a `subtestsFailed` TAP point, whose subtests are read as their own points;
- a `cancelledByParent` test that never started. In TAP that is `duration_ms: 0`. In the summary
  it is an entry with no duration of Node's own, whose body is Node's
  `'test did not finish before its parent and was cancelled'`;
- a nested group's own record, before its first `+-+` opener, notes included;
- the root of a chain inside a never-raised member. That member's own record is its last link,
  which is read, as outside a group.

Any other failing-tests entry is read through its body. So an entry whose title runs over
lines, starts on a new line, or holds a blank line counts as another failure.

`run_check`, the ledger, `--requires`, `refused`, pending for `final-integration` and family
isolation are unchanged. When a result is mixed and the reader reads both records, the result is
the observed failure with the check's own exit code, not pending. Pending means the check could
not run.

## Evidence

- **Public reproductions.** The table above comes from the review's exact programs, through the
  CLI, with a fresh ledger for each case.
- **Corpus A.** 79 real runs went through the `8d48353a` CLI and the final CLI: the 45-run corpus
  of the `8d48353a` repair, the eight review controls, the two reproductions, and mixed and
  retention probes. Real refusals come from the kernel, or from Seatbelt `deny network-bind`
  through `sandbox-exec`.
  - **67 unchanged.** Every refusal shape `8d48353a` lists still pends. So do `describe`,
    `before`, `beforeEach` and subtests under Node 22's default and Node 26 spec and TAP, ESM,
    workers on 22 and 26, an unawaited `listen` callback, and unittest with two refusals.
  - **12 changed, all from 75 to 1, family open.**
    - the two reproductions;
    - `ut-logged-handled`, the case `8d48353a` listed as a Limit;
    - `ut-multi-v`, which that corpus counted as pending but which is a mixed run: `1 != 2` beside
      a kernel refusal;
    - mixed unittest, pytest (long and `--tb=native`), and `node --test` on Node 26 spec and TAP
      and on Node 22's default;
    - the two Python chains (see Limits).
- **Three independent review rounds.** Each finding was reproduced by a separate verifier.
  - **Round 1** used four lenses on the first patch (`writer_checks.py` sha256 `77187a7d…`):
    masking, lost refusal, exemptions, and code/tests/docs. 17 confirmed, 2 refuted.
  - **Round 2** used three lenses on the second (`3e4fbe5f…`): new exemptions, new records, and
    this record. 17 confirmed, 2 refuted.
  - **Round 3** used two lenses on the delta that answered round 2 (`5717025a…`). 7 confirmed.
  - **Fixed:**
    - a never-raised group member, including a quote of a nested member's opener;
    - a `cancelledByParent` test that had started;
    - pytest progress rows (`-q`, count and times) read as records;
    - unreadable summary entries: a directive after the duration, a title over two lines or
      starting on one, a location with a space, a title holding `# TODO`;
    - a todo's reason read as a failure;
    - title text read as Node's duration, a todo reason or a never-started test: a duration and a
      reason in the title, a blank line in it, or a cancelled child titled `… (200ms)`;
    - a ProcessPool member's remote cause read as a record;
    - a never-raised member whose chain was not read at all;
    - a never-raised nested group with a note read as a failure;
    - an `error:` key without a value crashing the reader;
    - a missing root guard;
    - first-refusal pinning at all six sites;
    - misstatements in this record and in `CLAUDE.md`.
  - **Removed:** round 1's pairing of a test file's `'test failed'` entry with the refused print
    before it. Round 2 showed that adjacency cannot say whose process printed (see Limits).
  - **Recorded below:** everything else.
- **Corpora B, C and D.** These are the reviewers' own probes: 58 from round 1, 38 from round 2
  and 26 from round 3. They were run through `8d48353a`, all three reviewed patches and this
  change. Every in-scope finding now reads as required. Corpus A reads identically on all four
  patches.
- **Tests.** `tests.test_writer_checks` has 25 tests (21 at `8d48353a`). The structure table
  has 96 rows (47), and every new condition has a row on each side. All pass.
  - At `8d48353a`, 38 cases fail, exactly the new failure-side cases. The retention rows pass on
    all versions.
  - At the round-1 patch, 18 cases fail; at round 2, 11; at round 3, 7.
- **Mutations.** 40 single mutations were all killed, each against a green baseline. They
  cover every new `return None`, each exemption and its narrowing, every entry form, and
  last-refusal-wins at all six sites. Two conditions whose mutants survived were removed as
  redundant rather than pinned.
- **Static checks.** ruff format, ruff check and mypy exit 0.
- **Gate.** This commit was written by `tools/lifecycle_gate_dispatch.py --execute
  --then-commit`, which commits only after the staged plan's gates exit 0 under the host gate
  lock.

## Limits

- **A failure that prints no record.** It stays invisible, and beside a refusal the output still
  pends, as at `8d48353a`. Alone it fails. This covers:
  - a plain `print` or `sys.exit` message, and a logger line;
  - mocha, vitest and jest;
  - pytest's `pytrace=False`, `XPASS(strict)` and doctest `DocTestFailure`;
  - unittest's unexpected success;
  - node:test's "asynchronous activity after the test ended";
  - a node:test entry without a `test at` line, which is a test built by `eval`.

  Reading each runner's tally would be the per-framework parser this order excludes. Pending is
  never a pass: `final-integration` runs the check outside the sandbox.
- **Test titles.** A title can hold the same text Node prints around it. This change reads Node's
  own shapes as tightly as the output allows: the last decimal duration, the cancellation text
  directly under a line without a duration, and the directive after the duration. A title that
  forges all of them still decides its own entry. The TAP reading of the same run uses
  structured keys and is not affected.
- **A quote only such a message carries.** A bare-printed message (`print`, `sys.exit`, a
  logger, `pytrace=False`) can quote a whole refusal traceback. It then pends even with nothing
  refused, because it prints exactly like a real refusal printed that way. The `8d48353a` Limit
  "Quoted traceback at column 0" is therefore narrowed, not gone: a quote inside an exception the
  reader reads now fails. Quotes of CPython's own group and chain lines inside a never-raised
  member are also not told apart.
- **Chains and wrappers.**
  - CPython prints each link of a chain as its own record. So a refusal chained into another
    exception now reports the check's failure; at `8d48353a` the first link won. This covers
    `raise … from`, and an exception raised while handling the refusal (urllib and requests wrap
    a refused `connect` this way).
  - Node's `[cause]` keeps the reading `8d48353a` retained. That includes a product error that
    attaches a handled refusal as its cause.
  - A user-built `ExceptionGroup` whose only member is a caught refusal pends. So does a group of
    such groups.
  - A never-raised member that wraps a refusal in a chain fails, as `raise … from` does outside
    a group.
  - The writer records such a refusal with `refused`.
- **Conservative failures that were pending at `8d48353a`.**
  - Any other traceback printed beside a refusal: a logged, unrelated handled exception, a
    finaliser's `Exception ignored in`, a thread's excepthook, or tracebacks that concurrent
    writers interleave. The last can change the verdict between runs of one program.
  - A group of more than 15 members, where CPython leaves the rest unprinted.
  - A never-raised nested group whose own record does not end `(N sub-exceptions)`, which
    happens when it is an `ExceptionGroup` subclass with its own `__str__`.
  - On Node 26, a todo suite whose hook is refused. Node 26 fails the run for a todo suite, while
    the reader skips todo entries. This also failed at `8d48353a`. The converse can hide a
    failure: a todo suite's product failure beside a refusal pends.
  - A started test cancelled because its refused parent ended.
  - A refusal at a test file's module scope. `node --test` then reports the file itself as
    `'test failed'`. A helper process's refused print, just before the entry of a file that
    exited for a product reason, looks the same. Under TAP the file's own print is relayed as
    `# ` comments.

  The writer records a known refusal of this kind with `refused`.
- **Unchanged.** A test that raises its own `PermissionError(errno.EPERM, os.strerror(errno.EPERM))`
  still pends. The other Limits of the `8d48353a` record stand, apart from the two this change
  removes or narrows.
