# Implementation Guide — code review v14, the Node quality gate, and chain-head lineage

**Toolkit version:** 8.2.0
**Source:** `docs/audits/code-review-report-v14.md`, `docs/audits/operator-findings-20260817-1717-node-gate-unbounded-wait.md`, `docs/impl-guides/operator-findings-20260817-0929-probe-repo-shapes-and-coverage-impl-guide-20260817-0932-verify-report-20260817-1247-impl-guide-20260817-1522-verify-report-20260817-1751.md`
**Generated:** 2026-08-17 22:09:28
**Severity filter:** medium
**Start profile:** default
**Goal doc:** `docs/impl-guides/code-review-report-v14-impl-guide-20260817-2209-goal.md`
**First guide:** `docs/impl-guides/code-review-report-v14-impl-guide-20260817-2209.md`
**Parent cycle:** `docs/impl-guides/review-cycle-delivery-20260817-2209.md`

## Scope and triage

Eleven cards from three ordered original source reports. There is no merge projection: the guide
carries the three exact roots directly, so `entry_projection` is `none` and each card cites its
original finding identity.

**Operator-selected below-floor inclusions.** The cycle floor is `medium`; `CR-05`, `CR-07` and
`CR-08` are `💡 low` and are carded on the operator's explicit instruction. They are planned work,
not floor work: the floor terminator is still met when no `⚠️ med.`/`❌ crit.` target ref is open.

**Operator-excluded row.** `docs/audits/code-review-report-v14.md#CR-06` (memoise `_read_markdown`)
clears the filter and is deliberately **not** carded — the operator judged it below the value
threshold. It is not a proposed rejection and gets no decision row: it stays open and is reported
as open. It also removes the file collision on `references/finding_guard.py` that `CR-01`'s research
warned about; `IMPL-01` owns that file alone.

### Subject-recurrence accounting (mandatory before carding)

Two subjects re-entered under fresh IDs. Both counts were walked from the source lineage, and both
are recorded here because a shrinking open set is not convergence evidence when the same subject
re-enters under a new ID.

**Subject B — a target repository's own Git configuration executes a program during the toolkit's
own Git invocations.** Two prior cycles:

| Cycle | What it changed | What it emitted about the subject afterwards |
|---|---|---|
| `docs/audits/latest-changes-review-20260816-1601.md#LCR-01` | centralised `_HOST_GIT_CONFIG` in `references/scratch_workspace.py`, closing `core.fsmonitor` on host `worktree add`/`reset --hard`/`clean` | the subject re-entered as `code-review-report-v13.md#CR-01`, same key, different module |
| `docs/audits/code-review-report-v13.md#CR-01` | prepended `-c core.fsmonitor=false` to `references/finding_guard.py::_git`; added the fsmonitor case to `tests/test_foreign_repo_gate.py`; its comment reasoned that nothing broader was worth closing | the subject re-entered as `code-review-report-v14.md#CR-01`, same module, different key |

**Subject A — a rule lives in repository prose and no code derives it from the artifact it
describes.** Three prior cycles:

| Cycle | What it changed | What it emitted about the subject afterwards |
|---|---|---|
| `docs/audits/code-review-report-v11.md#CR-26` | corrected `impl-verify/SKILL.md`'s narrow downgrade-set restatement; added `guard_outcome_vocabularies()` (`tests/test_skill_behaviour.py`), which AST-reads the guard's own vocabulary | the class persisted; nothing generalised |
| `docs/audits/code-review-report-v13.md#CR-06` | deleted the stale skill-payload byte figures from `CLAUDE.md`/`README.md` | emitted `…-2154-verify-report-20260817-0106.md#IV-01` — a stale *test name* in `CLAUDE.md` |
| the `IV-01` replan (`…-0118` guide, commit `7e50e46`) | added `test_every_documented_test_name_resolves_to_a_defined_test` (`tests/test_version_consistency.py`), both sides derived from the live tree | the subject re-entered twice: `code-review-report-v14.md#CR-04` and `…-1751.md#IV-01` |

Each of those three cycles closed its instance with a correctly-derived bespoke guard, and the class
returned under a new instance. **A fourth bespoke guard in the same shape is the move that has
already failed three times.** `IMPL-07` and `IMPL-08` are therefore scoped so that each derives its
subject set *from production or from the tracked corpus* and **floors** that derived set, so a shape
or a report the guard stops seeing fails closed instead of passing vacuously. That is the difference
between this round and the three before it, and it is the DoD each card is measured against.

Gate 5 (non-converging subject) fired on both subjects and was answered in advance by the operator's
own instruction in the launching turn: card the class for Subject B, card the guard for Subject A.
No card is written on a subject whose count the operator has not seen.

### What the research changed about the source recommendations

`CR-01`'s recommendation ("enumerate the drivers the target declares and neutralise them per
command") was refuted by measurement during planning and `IMPL-01` does **not** follow it. Three
execution routes survive that enumeration — a promisor repository's lazy fetch reaching
`core.sshCommand` and `remote.<name>.uploadpack`, and a submodule's own `filter.<d>.clean` that no
parent-level enumeration can see — and enumeration additionally introduces a correctness trap and
leaves a **measured false pass** live. `IMPL-01` closes the class structurally instead. The card
states this deviation and why; the finding's identity is unchanged.

---

### IMPL-01: Close the target-repository execution class in the lossless guard

**Source:** `docs/audits/code-review-report-v14.md#CR-01`
**Severity/Priority:** ❌ crit.
**Workstream:** G — foreign-repository execution surface
**Reasoning tier:** high

#### Context

Every lifecycle skill runs `references/finding_guard.py check --root .` **inside the audited
project**. All six of its Git call sites go through one helper, `_git(root, *args)`, which builds
`["git", *_HOST_GIT_CONFIG, "-C", str(root), *args]`. `_HOST_GIT_CONFIG` is
`("-c", "core.fsmonitor=false")` — one key — and the comment above it reasons that "This module only
ever reads a repository, so the executable hook is the one thing worth closing." That sentence is
the defect. v13 closed the `core.fsmonitor` instance; the class is open, and this is the third cycle
on it (see the recurrence table above).

Measured during planning, on this machine, against `3e5e1c3`:

- a repository-declared `filter.<d>.clean` runs during the guard's own `git status`/`git diff` —
  the program executes, the guard prints `ok` and exits 0;
- a `post-index-change` hook runs the same way, through **both** `core.hooksPath` and a plain
  `.git/hooks/post-index-change`. This mechanism is **not named in the finding text** and is a
  second live instance;
- in a partial-clone/promisor repository a missing blob makes the guard's own `git diff` perform a
  lazy fetch, which executes `core.sshCommand` and `remote.<name>.uploadpack`. Both survive full
  per-driver filter neutralisation;
- a submodule's own `filter.<d>.clean` executes and no top-level enumeration can see it;
- **a live false pass, in the same class and not named by the finding:** a clean filter with
  constant output on `docs/audits/*` makes the committed blob a constant string, so `_active_at_ref`
  (`git show <base>:<path>`) reads that constant, parses it as an artifact with no Handoff, decides
  it was "not active at base", and **skips the immutability guard**. A rewritten committed report
  then yields `finding guard: ok`, exit 0 — the exact scenario
  `test_rewriting_a_committed_report_is_refused` exists to catch. This is the guard's actual job
  being subverted by target configuration, and enumeration-and-neutralisation does not close it.

#### What to do

Close the surfaces structurally; refuse where the guard's own measurement would be
filter-dependent. Do not build an enumerate-and-override machine.

1. **Structural denial, no enumeration.** Extend `_HOST_GIT_CONFIG` with a `core.hooksPath` override
   pointing at the platform null device, and give `_git` an explicit environment carrying
   `GIT_NO_LAZY_FETCH=1`. Measured: the hooksPath value propagates into submodules through
   `GIT_CONFIG_PARAMETERS`, and `GIT_NO_LAZY_FETCH=1` closes the whole transport class without
   naming a single transport key. That is what makes this a class closure rather than two more
   instances.
2. **Refuse by path attribute, not by config name.** Before the first `diff`/`status`, ask
   `git check-attr` for the `filter` attribute over the guarded paths (measured: `check-attr`
   executes nothing, so it is safe to run first). If any guarded path resolves `filter` to anything
   other than unspecified/unset, **refuse the run**, naming the driver and the path. This refusal is
   mandatory, not an alternative to anything: it is the only element that closes the measured false
   pass above and the false `immutable` refusal that neutralisation would otherwise introduce.
   It does not lock anyone out — a global `filter.lfs.*` declaration does not attach to
   `docs/audits/**`, so an ordinary git-lfs machine is untouched by a path-scoped refusal where a
   config-scoped one would fail it.
3. **Re-measure the pathspec question before building anything else.** Planning research claimed a
   filter attached only to non-guarded paths still executes; the adversarial re-measurement did not
   reproduce it in six variants and traced the original reading to a fixture contaminated by
   `git add -A` running the filter before the probe. **Clear the marker after fixture setup, then
   re-measure.** Only if it genuinely reproduces do you add per-driver neutralisation
   (`references/scratch_workspace.py::_filter_neutralization_config` and `_declared_filter_name`
   are the shapes to copy, with full effective config and `returncode == 1` meaning "none
   declared"). If it does not reproduce, leave that machinery out entirely — it is what creates the
   correctness trap, it needs the unsafe-name refusal to be sound, and it still misses nested
   repositories.
4. **Nested repositories.** A gitlink under `docs/audits/**` or `docs/impl-guides/**` carries
   configuration no parent-level neutralisation can enumerate. Either refuse it by name, or state in
   the code why recursion is suppressed and pin that statement with a test.
5. **Replace the false comment.** The "the executable hook is the one thing worth closing" sentence
   must go. Its replacement says this is a standing hazard — new Git versions add new execution
   surfaces — which is *why* the design is deny-by-default plus refusal rather than a list.

Follow the pattern in: `references/scratch_workspace.py` (`_TRUSTED_MUTATION_CONFIG` for the
hooks-override shape, `_filter_neutralization_config` and `_declared_filter_name` only if step 3
reproduces).

#### Scope

- Files: `references/finding_guard.py`, `tests/test_foreign_repo_gate.py`
- New files: none
- Dependencies: none

Route every new Git call through `_git` so
`tests/test_finding_guard.py::test_every_git_call_site_is_isinstance_checked` keeps holding without
editing that test.

#### Definition of Done

- [ ] `_HOST_GIT_CONFIG` carries the hooks override and `_git` passes `GIT_NO_LAZY_FETCH=1`; a
      disposable-repository marker probe shows the program does **not** run for: a config-declared
      `filter.<d>.clean`, a default `.git/hooks/post-index-change`, a `core.hooksPath` hook, a
      promisor repo's `core.sshCommand`, and a submodule-owned `filter.<d>.clean`.
- [ ] The guard **refuses**, naming the driver and the path, when a guarded path carries a `filter`
      attribute. Exiting 0 on that input does not satisfy this bullet.
- [ ] The measured false pass is closed: a constant-output clean filter on `docs/audits/*` no longer
      lets a rewritten committed report read as `ok`/exit 0.
- [ ] The pathspec question is re-measured with the marker cleared after setup, and the result is
      recorded in the implementation report either way. Per-driver neutralisation is added **only**
      if it reproduces.
- [ ] Nested repositories under the guarded trees are refused by name, or the suppression is stated
      in code and pinned by a test.
- [ ] The "the executable hook is the one thing worth closing" sentence is gone and its replacement
      states the deny-by-default rationale.
- [ ] New cases live in `tests/test_foreign_repo_gate.py`, one per mechanism, plus both verdict
      cases (constant-filter rewrite must not pass; a legitimately filtered guarded path must produce
      a refusal naming the driver, never a bare immutability error).
- [ ] **Every new marker case forces an index refresh** (`sleep 1; touch <guarded file>`, or a
      content change). Measured: the fixture shape of
      `test_a_repository_configured_fsmonitor_never_executes` is commit-then-check, which works only
      because fsmonitor runs unconditionally — copied verbatim it leaves the filter and hook cases
      **green against unfixed code**.
- [ ] A revert probe is specified and its reddened **set difference** recorded by test name: revert
      `references/finding_guard.py` to `3e5e1c3` and run `python3 -m unittest tests.test_foreign_repo_gate`.
      A card that cannot show the reddened set has not proven the gate exists.
- [ ] This repository is unaffected: `python3 references/finding_guard.py check --root . --base HEAD`
      still reports the same finding/card/open counts and compares the same artifact total.
- [ ] Full Python gate block green with the round's artifacts staged.

#### Edge cases

- **Windows.** `references/finding_guard.py` is not platform-gated — it is the gate every skill runs
  everywhere. Verify the platform spelling of the null device works as a `core.hooksPath` value, or
  state in code what happens where it does not.
- **The new `git config`/`check-attr` call runs inside the hostile repository.** `git config` follows
  `include.path` to a path the target chooses (a FIFO, `/dev/zero`); the only bound is the helper's
  existing 60 s timeout, which surfaces as a wedged-gate error rather than a named refusal. Prefer
  `check-attr` (which needs no config enumeration) and say what the bound is.
- **A driver name Git accepts but `-c` cannot express** (`filter.pwn=x.clean`) must be refused by
  name, never silently passed through — this is why enumeration needs `_declared_filter_name`.

#### Test scenarios

- **Unit:** one marker case per execution mechanism listed in the DoD; each asserts the marker is
  absent **and** the guard's exit code, in the existing `ForeignRepositoryGateTests` shape
  (`self.git(...)`, `self.check()` via `sys.executable`, marker under `self.scratch`).
- **Integration:** the two verdict cases, and the unchanged-counts check on this repository.

#### Dependencies

- Blocked by: none
- Blocks: nothing

---

### IMPL-02: Correct the `ident` bound and measure it against a real checkout

**Source:** `docs/audits/code-review-report-v14.md#CR-02`
**Severity/Priority:** ⚠️ med.
**Workstream:** A — estimator bound and mutation config
**Reasoning tier:** standard

#### Context

`references/scratch_workspace.py::_ident_worst_case` returns `size + (size // 5) * 41` and its
docstring justifies that with "`$Id$` is five bytes and checks out as `$Id: <40 hex>$`, forty-one
bytes longer". Both halves are wrong. Measured against a real checkout: `$Id$` is **four** bytes and
Git writes `$Id: <40 hex> $` — 47 bytes, note the space before the closing `$` — so the expansion is
**43** bytes per occurrence. A keyword-dense 4,000-byte blob materialises as 47,000 bytes while the
bound returns 36,800, 22% under. The estimator's own docstring makes "never smaller than what lands
on disk" an explicit invariant, so this branch falsifies it, and an `ident` repository is then
refused *after* allocation with a capacity message naming the wrong cause.

#### What to do

1. Change the constant to `size + (size // 4) * 43` and correct both figures in the docstring,
   including the space before the closing `$`.
2. Add a bounds case to `tests/test_scratch_workspace_contract.py` beside
   `test_working_tree_encoding_is_bounded_instead_of_refused`, which is the sibling that already
   measures a bound against a real checkout.

Leave the `method` fragment `$Id$ keyword worst case applied to N paths` alone — it is already
correct, and a test asserting a changed fragment would be asserting a change this card must not make.

#### Scope

- Files: `references/scratch_workspace.py`, `tests/test_scratch_workspace_contract.py`
- New files: none
- Dependencies: none

#### Definition of Done

- [ ] `_ident_worst_case` returns `size + (size // 4) * 43` and its docstring states four bytes and
      forty-three bytes longer, matching the measured `$Id: <40 hex> $`.
- [ ] The new case declares `ident` on a keyword-dense path and asserts **per path** that
      `_ident_worst_case(blob_size) >= (path / name).stat().st_size` against the real checkout.
      An aggregate `estimate.allocated_bytes >= allocated` assertion **passes today** (4,096-byte
      allocation rounding) and does not satisfy this bullet.
- [ ] The same case declares a second path carrying `ident` together with `text eol=crlf` and asserts
      the composed bound against its on-disk size, so all three worst-case helpers are measured — the
      contract suite currently measures only `encoding` and `line_ending`.
- [ ] The case asserts the `$Id$ keyword worst case applied to N paths` fragment appears in
      `estimate.method`, and ends with the sibling's `audit_workspace(...).is_ok(assert_clean=True)`.
- [ ] Reverting the constant alone (back to `size + (size // 5) * 41`) reddens the new case;
      the reddened set is recorded.
- [ ] `python3 -m unittest tests.test_scratch_workspace_contract` is green and the module's coverage
      floor still passes.

#### Edge cases

- **The degenerate blob.** `_ident_worst_case(4)` returns 4 while the real checkout is 47. Say
  whether the new constant covers it and, if the floor division still under-bounds a blob smaller
  than one keyword, state that explicitly rather than leaving it implied.
- **Importing the production class directly raises** `managed allocation requires explicit
  max-live-owners, max-managed-bytes, and min-free-bytes limits` — use the module-local subclass
  injecting `_TEST_CAPACITY`, as the neighbours do.

#### Test scenarios

- **Unit:** per-path bound vs on-disk size for a keyword-dense blob and for the `ident`+`crlf`
  composition.
- **Integration:** the full contract module (~8 minutes — budget for it; a long run here is not a
  hang).

#### Dependencies

- Blocked by: none
- Blocks: `IMPL-04` (same two files; wave order resolves it)

---

### IMPL-03: Neutralise `submodule.recurse` on the materialising commands

**Source:** `docs/audits/code-review-report-v14.md#CR-05`
**Severity/Priority:** 💡 low
**Workstream:** A — estimator bound and mutation config
**Reasoning tier:** standard

#### Context

The estimator used to refuse submodules by name before allocating; the delta admits them, counting
each gitlink as one empty directory, and the ordinary case is correct. What was not carried across is
`submodule.recurse`, which Git honours for `reset --hard` — the materialising command the workspace
runs. `_TRUSTED_MUTATION_CONFIG` neutralises hooks and the attributes file and nothing else.

Reproduced on this Git version: a fixture repository with one submodule and repo-local
`submodule.recurse=true` fails `reset --hard` inside a linked worktree with `fatal: could not reset
submodule index`, exit 128 — **after** the checkout is already on disk. The same reset with
`-c submodule.recurse=false` added succeeds. So a named pre-allocation refusal becomes a
post-allocation fatal.

#### What to do

Add the `submodule.recurse=false` override pair to `_TRUSTED_MUTATION_CONFIG`, beside the hooks and
attributes overrides, with a comment naming the measured failure.

**Take the override branch, not the refusal branch.** The finding offers an alternative — read
`submodule.recurse` in the estimator and refuse by name before allocating — and that alternative is
strictly worse here: the override makes the reset *succeed*, so refusing would reject repositories
that now work. It would also add a genuinely refused shape that `IMPL-07`'s disposition list would
then have to claim, converting a same-file pin into a cross-workstream dependency. This card is
pinned to the override.

#### Scope

- Files: `references/scratch_workspace.py`, `tests/test_scratch_workspace_contract.py`
- New files: none
- Dependencies: none

Do not touch `_estimate_checkout_capacity`: a gitlink still materialises as an empty directory, so
no capacity accounting changes.

#### Definition of Done

- [ ] `_TRUSTED_MUTATION_CONFIG` carries the `submodule.recurse=false` pair with a comment naming the
      measured `fatal: could not reset submodule index`.
- [ ] Every existing assertion that pins a materialisation argv **prefix** is updated for the new
      length — the `command[:8]` slices become `[:10]`, and the `clean -ffdx` exact-equality tuple
      gains the new pair. No assertion is deleted to make the change pass.
- [ ] A new assertion checks the **derived key set** — that `submodule.recurse` is among the `-c`
      keys carried by every materialising command including `reset --hard` and `clean -ffdx` — never
      a literal length.
- [ ] No shared or target-repository Git configuration is written; the override is per-invocation
      `-c` only.
- [ ] `python3 -m unittest tests.test_scratch_workspace_contract` is green and the module's coverage
      floor still passes.

#### Edge cases

- The change is **length-sensitive**: three prefix slices and one full-equality tuple all move.
  Missing any one reddens the suite, and an agent running only its new test will not see it.

#### Test scenarios

- **Unit:** the derived-key assertion over the recorded `_run_git` argv.
- **Integration:** the full contract module, with the widened prefix assertions.

#### Dependencies

- Blocked by: none
- Blocks: `IMPL-04` (same two files; wave order resolves it)

---

### IMPL-04: Make the probe child's bound reach the process group it launched

**Source:** `docs/audits/code-review-report-v14.md#CR-03`
**Severity/Priority:** ⚠️ med.
**Workstream:** H — managed probe child process group
**Reasoning tier:** high

#### Context

The delta gave `ScratchWorkspace.run` a default bound, making the kill path reachable for the first
time. Enforcement is a plain `subprocess.run(..., timeout=…)`, which on expiry kills the **direct pid
only**. The module has zero process-group primitives; the child it launches — `tools/probe_runner.py`
— deliberately starts its own commands with `start_new_session=True` and has four. Reproduced
end-to-end during planning: after the bound fired and `run()` raised, one orphaned grandchild was
still alive.

The report says the teardown error is discarded rather than chained. Half of that is wrong and the
card must not "fix" the correct half: `raise ScratchWorkspaceError(...) from error` **does** chain
the `TimeoutExpired`. What is discarded is the **`close()` failure** — `contextlib.suppress(Exception)`
eats it, and `close()` latches `self._closed = True` before the registry transaction, so a suppressed
teardown failure permanently strands the lease while the operator reads the bound as cleanly enforced.

#### What to do

1. Launch the child with `start_new_session=True` and, on expiry, signal the child's **process
   group** — SIGTERM, a named grace constant, then SIGKILL — reaping the group with a bounded second
   drain **before** `close()` runs.
2. Stop suppressing the `close()` failure on the timeout path: surface it, chained into the raised
   error or named in its message.
3. Keep `run()`'s return contract: `_run_probes` and
   `tests/test_managed_probe_entrypoint_contract.py` read `returncode`, `stdout` and `stderr` on the
   non-timeout paths.

Follow the pattern in: `tools/probe_runner.py::_terminate` together with `_run`'s
`start_new_session=True` launch — the toolkit's only existing group kill. It already solves every
sub-problem here: own session on launch, SIGTERM then SIGKILL with a named grace constant,
`communicate(timeout=…)` after each signal as the reap, and a stream-close fallback for a process
wedged uninterruptibly. Copy its comment that `killpg` returns before the command has died.

#### Scope

- Files: `references/scratch_workspace.py`, `tests/test_scratch_workspace_contract.py`
- New files: none
- Dependencies: none

#### Definition of Done

- [ ] The child is launched in its own session and, on the bound expiring, the whole group receives
      SIGTERM then SIGKILL after a **named module-level grace constant**, and is reaped by a bounded
      drain before `close()` is called.
- [ ] The `except subprocess.TimeoutExpired` handler no longer swallows a `close()` failure; a leaked
      lease can never be reported as a cleanly enforced bound.
- [ ] A new behavioural test proves a grandchild started by the bounded child does not outlive the
      bound. It calls `prepare()` **outside** the bound clock, uses a bound of a few seconds, asserts
      the survivor set is empty via a bounded `os.killpg(group, 0)` poll in the shape of
      `tests/test_probe_runner.py::wait_for_the_group_to_die`, ends with
      `audit_workspace(...).is_ok(assert_clean=True)`, runs in under ~8 s, and leaves no stray
      process on either outcome.
- [ ] `test_every_module_subprocess_carries_an_explicit_bound` still asserts the invariant now that
      the module uses `Popen` (which takes no `timeout` kwarg): widen the AST guard to recognise a
      `Popen` bounded by a nearby `communicate(timeout=…)`. **Do not weaken it and do not exempt the
      call by line number.**
- [ ] `python3 -m unittest tests.test_scratch_workspace_contract` is green whole — not just the new
      test — and `--fail-under=83` on the module still passes with the new kill/grace branches
      actually exercised.

#### Edge cases

- **Naive `killpg` without a bounded second drain hangs.** Measured: a grandchild inheriting the
  capture pipes blocked the post-kill drain for the entire bound even though the child had already
  exited. Reap the group first, then drain with a timeout.
- **SIGTERM before SIGKILL is load-bearing, not politeness.** `probe_runner` starts its own commands
  with `start_new_session=True`, so those commands sit in a *different* process group; `killpg` on
  the child's group reaches them only via probe_runner's own SIGTERM handling. Do not shorten this to
  a bare SIGKILL. State the limit in code.
- **Timing flake.** Measured floors on this host: `prepare()` 1.42 s, plain Python child 2.11 s. A
  bound below the child's interpreter startup produces a green-looking test that never created a
  grandchild at all (observed three times during research). Keep the bound above startup and assert
  the grandchild actually existed.
- **Do not identify the grandchild by copying a system binary under a marker name** — macOS refuses
  to exec a copied platform binary and the child fails with rc 1, which reads as an unrelated bug.

#### Test scenarios

- **Unit:** the widened AST bound guard.
- **Integration:** the grandchild-survival test; the full contract module.

#### Dependencies

- Blocked by: `IMPL-02`, `IMPL-03` (same two files — start from the wave-1 tree, where the argv prefix
  slices are already widened and the `clean -ffdx` tuple already carries the submodule override)
- Blocks: nothing

---

### IMPL-05: Bound the nested coverage command and reap its process tree

**Source:** `docs/audits/operator-findings-20260817-1717-node-gate-unbounded-wait.md#OP-01`
**Severity/Priority:** ❌ critical
**Workstream:** E — nested Node gate bound
**Reasoning tier:** high

#### Context

`design-prototype/tools/test/quality/executable-quality.test.js::runCoveragePackageCommand` builds
`['--prefix', TOOLS_ROOT, 'run', 'test:coverage']` and calls `spawnSync` with three keys — no
`timeout`, no `killSignal`, no `detached` — while its calling test declares `{ timeout: 120000 }`.

The event-loop claim is confirmed empirically, not from documentation. Two tests in one scratch file,
both `{ timeout: 500 }`: the one whose body is a synchronous spawn **passed** at 5,082 ms with the
declared bound never firing; the one that awaited a timer **failed** at 503 ms with
`testTimeoutFailure`. A synchronous spawn starves the loop the runner's timer lives on. The nested
`npm run test:coverage` carries no bound of its own either. Measured once at 57 minutes.

**A bare `timeout:` option is not the fix.** Measured on Node v22.22.3: `spawnSync` with `timeout`
returns rather than throws (`error.code === 'ETIMEDOUT'`, `status === null`, `signal === 'SIGTERM'`)
and kills **only the direct child**. Against the real chain it left
`node --experimental-test-coverage --test` alive with PPID 1 — the exact process that was idle in the
57-minute tree. A bare timeout converts a hang into a leak.

#### What to do

1. Give `spawnSync` a **named module-level budget constant**, `timeout: <budget>`, and
   `detached: true`, plus an `ETIMEDOUT` branch that kills the whole process group
   (`process.kill(-result.pid, 'SIGKILL')`, swallowing `ESRCH`) **before** the existing
   `assert.equal(result.error, undefined, …)` line.
2. Make the bounded failure **named**: on expiry it must fail with a message carrying both the budget
   in ms and the fact that the group was killed — never a bare `spawnSync npm ETIMEDOUT`.
3. Give the helper an injectable command/args/timeout so the bound is testable without running the
   real two-minute nested suite. Follow the pattern in
   `design-prototype/tools/quality/run-node-coverage.js::run`, which already takes an `overrides`
   argument in exactly that shape. The two existing production call sites keep their signature.
4. Reconcile the misleading `{ timeout: 120000 }` on the calling test: remove it, or keep it with an
   inline comment stating that the runtime cannot enforce it against a synchronous spawn and naming
   the spawn budget as the real bound.

#### Scope

- Files: `design-prototype/tools/test/quality/executable-quality.test.js`
- New files: none
- Dependencies: none

Do not edit `design-prototype/tools/quality/run-node-coverage.js` — its own unbounded `spawn` is a
different file and deliberately out of scope for this card.

#### Definition of Done

- [ ] `runCoveragePackageCommand` passes a named budget constant as `timeout`, sets `detached: true`,
      and group-kills on `ETIMEDOUT` (swallowing `ESRCH`) before asserting on `result.error`.
- [ ] The expiry failure names the budget and the group kill.
- [ ] A new test in the same file drives the helper with a cheap sleeping command and a sub-second
      budget, asserts the named failure, and asserts the **grandchild** is dead
      (`process.kill(pid, 0)` throwing `ESRCH`). It completes in under 5 s.
- [ ] **The grandchild pid is captured with `$!`, never `$$`.** Inside `( … )` `sh` expands `$$` to
      the parent shell, and the test then passes for the wrong reason.
- [ ] A revert probe is recorded: with `detached: true` and the group kill removed but `timeout:`
      kept, the new test reddens on the grandchild assertion. The reddened set is recorded by name.
- [ ] Both language gate blocks are green: the full Python block, and — with Node 22 first on PATH —
      `timeout 900 npm run test`, `npm run format:check`, `npm run lint` from `design-prototype/tools`.

#### Edge cases

- **Sizing the bound too tightly converts the intermittent race into a hard failure.** The only
  unloaded measurement available is 119 s for the whole outer suite including two nested invocations;
  under contention a concurrent nested run was directly observed still going at 3 m 36 s. Choose the
  budget with that headroom and say why in a comment.
- **`detached: true` removes the child from the terminal's group**, so a Ctrl-C during the suite no
  longer reaches it. Group-kill on every exit path, not only on `ETIMEDOUT`, swallowing `ESRCH` (a
  group kill after a clean exit throws exactly that).
- **The failure path leaves the `design-prototype-node-coverage-*` temp directory** that
  `run-node-coverage.js` created. Do not pretend it is cleaned; say so.
- **Node 26 skips the subject test entirely** (`NODE_COVERAGE_RUNTIME_SUPPORTED` is exact-major-22),
  so a change can look tested while never having run. Select Node 22 first on PATH.

#### Test scenarios

- **Unit:** the injected-overrides bound test with the grandchild assertion.
- **Integration:** `timeout 900 npm run test` green with `# fail 0`.

#### Dependencies

- Blocked by: none
- Blocks: `IMPL-09` (which states the bound in the published gate block)

---

### IMPL-06: Record what the nested gate waits on, and bound the browser tests

**Source:** `docs/audits/operator-findings-20260817-1717-node-gate-unbounded-wait.md#OP-02`
**Severity/Priority:** ⚠️ medium
**Workstream:** F — nested gate diagnosis and browser-test bounds
**Reasoning tier:** standard

#### Context

The hang is intermittent, not deterministic. The requested outcome is to identify **what the nested
run waits on** and record it, so the fix addresses the wait rather than only capping it.

Planning measured the spine and refuted three hypotheses:

- **stdio/`maxBuffer` deadlock — refuted.** The real transcript is 84,326 B against the 1,048,576 B
  default, and an actual overflow does not hang: a probe returned in 492 ms with
  `{"signal":"SIGTERM","error":"ENOBUFS"}`.
- **`COVERAGE_INSTRUMENTED` recursion — refuted.** Under `--experimental-test-coverage --test` every
  runner child has `NODE_V8_COVERAGE` set (`execArgv` is `[]`), so nesting stops at exactly one
  level. Worth recording: the `process.execArgv.includes(...)` half of that guard is **dead** for
  runner children and the whole guard rests on the env half.
- **shared lock/port/temp path — refuted.** The evidence file is a fresh `mkdtemp` + `wx` open; the
  emulator ports are PID-derived and never reached by `node --test`; `panel-controls.test.js`
  binds an ephemeral port.

What the spine actually shows, captured at 332 s of a slow run: the operator's five-process tree plus
**the row their capture did not list** — `node test/comments/panel-controls.test.js`, the inner
runner's sole live child, everything at 0.0% CPU, with both nested hops parked in
`SyncProcessRunner::TryInitializeAndRunLoop → uv_run → uv__io_poll → kevent`. The browser-backed tests
have a `puppeteer.launch` bound and a CDP `protocolTimeout`, but declare **no test-level timeout** —
so a wait no CDP bound can see (an `after` hook, `server.close`, a stuck child) ends in silence.

#### What to do

1. Record the determination in `design-prototype/tools/README.md`, under the existing
   `## Node coverage evidence`, naming: that `npm run test` executes the full suite three times (once
   directly, twice through `runCoveragePackageCommand`); that both nested hops block their JS event
   loop in a synchronous spawn; that the innermost long pole is `test/comments/panel-controls.test.js`
   and what its existing bounds are; and both refuted hypotheses **with their measured numbers**.
2. Give each browser-backed test in `design-prototype/tools/test/comments/panel-controls.test.js` an
   explicit test-level `{ timeout: … }`, and state in the README why `node:test` *can* enforce a bound
   here and could not in `IMPL-05`'s case — these tests are async and never block the loop the
   runner's timer lives on.
3. Pin both from the artifacts themselves in a new
   `design-prototype/tools/test/quality/nested-gate-contract.test.js`.

Follow the pattern in: `design-prototype/tools/test/quality/readme-quality-floors.test.js` — the
Node side's only existing doc-content contract, and exactly the shape this pin needs.

#### Scope

- Files: `design-prototype/tools/README.md`,
  `design-prototype/tools/test/comments/panel-controls.test.js`
- New files: `design-prototype/tools/test/quality/nested-gate-contract.test.js`
- Dependencies: none

**Read but never write** `design-prototype/tools/test/quality/executable-quality.test.js` and
`design-prototype/tools/quality/run-node-coverage.js` — `IMPL-05` owns the first and the second is
out of scope this round. Note `design-prototype/tools/README.md` is **not** the repository-root
`README.md`; they are different files and do not collide.

#### Definition of Done

- [ ] The README subsection records the determination with every element listed above, including both
      refuted hypotheses and their measured numbers.
- [ ] Each browser-backed test declares an explicit test-level `{ timeout: … }`, chosen **above** the
      measured worst case (78,912 ms observed) with headroom — **no tighter than 300000** — and the
      README records that this is a **diagnostic ceiling, not a performance budget**.
- [ ] `nested-gate-contract.test.js` asserts both from the artifacts and pins the relationship as an
      **invariant** — browser-backed tests == tests declaring a test-level timeout — never a literal
      number.
- [ ] The determination is stated as *"the only unbounded waits in the measured spine, with the
      CPU-idle and stack signatures matching the capture"* — **never** as the proven cause of the
      57-minute instance. Five consecutive `timeout 900 npm run test` runs did not reproduce it
      (rc=0 at 400/160/141/120/111 s); that negative result is recorded as a result.
- [ ] The implementation report records the per-hop stdio table, the captured tree including the
      panel-controls row, the ranked determination, each refuted hypothesis with its refuting
      measurement, and the five reproduction attempts with timings.
- [ ] A revert probe is specified for the integrator: removing the README subsection, and removing the
      test-level timeouts, each redden the new contract test; the reddened set is recorded.
- [ ] `timeout 900 npm run test` from `design-prototype/tools` with Node 22 first on PATH returns
      rc=0 with `# fail 0`, run with the new files staged. **Both** language gate blocks are green.

#### Edge cases

- **A timeout too tight converts a load-sensitive test into a red gate** that reads as a product
  defect. One full gate run took 400 s under load.
- **The `protocolTimeout` reading requires `npm ci` first** — present it as a supporting reading, not
  as the card's gating observable.
- **Neither this card nor `IMPL-05` edits `quality/executable-quality-baseline.json`**:
  `node.minimum_tests` is a floor and `test/` is inventory-excluded. If a floor genuinely breaks, the
  integrator re-ratchets once at the wave boundary.

#### Test scenarios

- **Unit:** the new contract test's two invariants.
- **Integration:** the full Node block under `timeout 900`, plus the full Python block.

#### Dependencies

- Blocked by: none
- Blocks: nothing

---

### IMPL-07: Guard the binding instruction file's behavioural claims against production

**Source:** `docs/audits/code-review-report-v14.md#CR-04`
**Severity/Priority:** ⚠️ med.
**Workstream:** B — binding instruction docs, gate block and CI runtime
**Reasoning tier:** standard

#### Context

`CLAUDE.md`'s `## Current state` says custom filters, LFS smudge, `working-tree-encoding` and
`core.sparseCheckout` "still refuse by name", and that this is "the one upgrade path where an
operator must change something to keep a previously-'working' probe going". `CHANGELOG.md`'s
`[8.2.0] ### Changed` repeats it. Measured differentially at HEAD, **none of the four is refused**:
`filter` → neutralized, `working-tree-encoding` → bounded, `core.sparseCheckout` → admitted, and
additionally `* text=auto`, `core.autocrlf` and `ident` → bounded. Zero refusals. The text was
written in the release commit and falsified by the next commit of the same session. It actively
instructs an agent to modify an audited repository's Git configuration for no reason.

This is the fourth cycle on Subject A (see the recurrence table). The three previous cycles each
added a correctly-derived guard for the one claim they had just found. **This card must not add a
fourth guard of that shape.** The distinguishing requirement is below.

#### What to do

1. **Rewrite both passages to what the code does** — filters neutralised per command, encoding
   bounded, sparse admitted with the estimate documented as an upper bound and
   `ScratchWorkspace._assert_required_paths_materialized` named as what actually flags the real risk
   *after* allocation. Delete the upgrade-path sentence.
2. **Add the guard, and derive its subject set from production.** Production reads **eight** shapes:
   the five-element `checkout_attributes` tuple inside `_estimate_checkout_capacity`
   (`filter`, `text`, `eol`, `working-tree-encoding`, `ident`) plus the three keys the
   `_checkout_config_values` call sites read (`core.autocrlf`, `core.eol`, `core.sparseCheckout`).
   Read those names out of `references/scratch_workspace.py` **by AST**, the way
   `tests/test_skill_behaviour.py::guard_outcome_vocabularies()` already reads the guard's own
   vocabulary out of its source. Then require `CLAUDE.md` to carry one disposition claim per derived
   shape, and measure each shape's real disposition **differentially** against a control repository.
3. **Floor the derived set.** `assertGreaterEqual(len(shapes), 8)` with a message saying the parser
   or the constant has moved and the guard is reading nothing.

**This is the bullet the card exists for.** A guard that ties a hand-written doc list to a
hand-written fixture list is satisfied by deleting a matched pair from both, and shrinks silently
toward zero — that is "assert a literal list over a computed subject set", relocated from an
assertion into a fixture table. Deriving the names from production plus flooring the derived set is
what makes a ninth shape fail closed with *"production reads shape X; no instruction file claims
it"*. The proof that this matters is that the six-shape list the finding implies is **already wrong
at emission** — it omits `eol` and `core.eol`.

#### Scope

- Files: `CLAUDE.md`, `CHANGELOG.md`
- New files: `tests/test_binding_behaviour_claim_contract.py`
- Dependencies: none

**Do not write `references/scratch_workspace.py`.** Derive the shape names read-only by AST. A
production hoist would put this card in the same file as `IMPL-02`/`IMPL-03`/`IMPL-04` and buy
nothing the AST read does not already give.

#### Definition of Done

- [ ] No instruction file claims a refusal the estimator does not perform: the `refuse[sd]? by name`
      count across `CLAUDE.md`, `AGENTS.md`, `README.md` reads `0` (it reads `2` at emission).
- [ ] The upgrade-path sentence is deleted and the rewritten bullet names
      `_assert_required_paths_materialized` as what flags the sparse-checkout risk after allocation.
- [ ] `CLAUDE.md` carries one machine-readable disposition claim per shape, under **its own `###`
      heading** inside `## Current state`, and the guard **locates the section by heading before
      parsing**. A missing heading is a named failure, not an empty parse. (`## Current state` is the
      highest-churn narrative section in the file; a routine cleanup that sweeps loose sub-bullets
      would otherwise disarm the guard silently, because a subset assertion over an empty parse is
      vacuous.)
- [ ] The guard derives the shape names from `references/scratch_workspace.py` by AST, floors the
      derived set at 8, and fails closed naming any shape production reads that no instruction file
      claims **and** any claimed shape with no fixture recipe. No literal disposition verdict and no
      literal count appears in any assertion over a growable set.
- [ ] Each shape's disposition is classified **differentially** against a control repository —
      raises → refused, `neutralized_filters` non-empty → neutralized, larger than control →
      bounded, equal → admitted. **Never** classify by substring-matching `CheckoutEstimate.method`
      (measured to misclassify `core.autocrlf` and `* text=auto`) and **never** by absolute byte
      figures (that couples the guard to `IMPL-02`).
- [ ] The classifier's branch order is documented as a decision in its docstring: `neutralized` and
      `bounded` are **not disjoint** (measured: the `filter` shape satisfies both), so the doc word
      records precedence, not a fact about the estimator.
- [ ] Two non-vacuity companions exist: one plants a wrong disposition in each instruction file in
      turn under `subTest` and asserts the guard catches it; one asserts an all-matching fixture
      passes. Flipping the production classifier must redden them.
- [ ] The module comment states that the exception mechanism is **deliberately absent, not merely
      empty**, citing the stance already recorded above `LINE_RANGE_RULE_COMMIT` in
      `tests/test_report_content_contract.py`.
- [ ] `CHANGELOG.md` is corrected by a `### Fixed` bullet under **the round's new version section**;
      the released `[8.2.0]` body is **not** rewritten. No bullet in the new section claims a
      refusal the estimator does not perform. (The version bump this implies is **operator-approved**
      — see the cycle plan's gate table. Do not invent the number: the orchestrator fixes it at this
      wave's version-bump step against what actually landed, and `version.txt`, `CHANGELOG.md` and
      `CLAUDE.md`'s `- Version:` line must agree, as `tests/test_version_consistency.py` requires.)
- [ ] The new test file is staged (`git add`) before the full suite is re-run, and **both** language
      gate blocks are green — `CLAUDE.md` is read by Node-side contract tests.

#### Edge cases

- **`references/scratch_workspace.py` has a `sys.platform == "darwin"` branch**, but it sits in
  `_process_start_identity` (PID-reuse discrimination), not on the estimator path. The guard is
  portable in principle; it was verified only on Darwin. Do not assert portability as measured.
- **CLAUDE.md byte growth** feeds the context-budget family measurement; check `review`'s live
  headroom rather than trusting a recorded figure.

#### Test scenarios

- **Unit:** the AST-derived shape set, the floor, the bijection failures in both directions.
- **Integration:** the differential classification over disposable repositories; both gate blocks.

#### Dependencies

- Blocked by: `IMPL-09` (same workstream, ordered after it), and by wave order behind
  `IMPL-02`/`IMPL-03`/`IMPL-04` so the AST read sees the final production state
- Blocks: nothing

---

### IMPL-08: Guard the implementation report's chain-head cell

**Source:** `docs/impl-guides/operator-findings-20260817-0929-probe-repo-shapes-and-coverage-impl-guide-20260817-0932-verify-report-20260817-1247-impl-guide-20260817-1522-verify-report-20260817-1751.md#IV-01`
**Severity/Priority:** ⚠️ med.
**Workstream:** C — chain-head guard and report template
**Reasoning tier:** standard

#### Context

An implementation report's `Previous verification-chain head` must read `none` on a first pass, or
name a previous committed verification report **of the same guide**. `start-impl/SKILL.md` states it
from the authoring side ("the first pass records `none`"; for a repair it must equal the admitted
verification-chain head, which is itself validated as belonging to the current guide). Measured now:
of 62 tracked implementation reports, 26 carry the field and **5 violate the rule**. In four of the
five the named report is the one whose `IV` produced the guide — so this is a recurring convention,
not a typo: authors record cycle provenance in a cell the contract reserves for chain position.

Nothing detects it. `finding_guard.py` does not read the cell, and the only two tests that mention
the field assert `SKILL.md` template text, never report content. The contract is fail-closed, so the
undetected case is one where a verifier is required to block and does not.

**The contract decision this card makes:** the field means **same-guide chain position only**. Cycle
provenance already has homes (`Source report`, the guide's own `Source:`); it does not belong in this
cell. That is the reading `start-impl/SKILL.md` already implies, and the card makes it explicit.

#### What to do

1. Add `ChainHeadInImplementationReportsTests` to `tests/test_report_content_contract.py`, placed
   directly after `AbsoluteLineRangeInExpectedEffectsTests`, in that class's exact structure.
2. Make the template say what the contract means: `start-impl/SKILL.md`'s report-template bullet
   becomes `{exact verification-report path of this guide | `none`}`.

Follow the pattern in: `tests/test_report_content_contract.py::AbsoluteLineRangeInExpectedEffectsTests`
— subject set from `tracked_markdown_records()`, ancestry-derived pre-rule exclusion, floors rather
than equalities over the growable half, literal pins over the **frozen** half, and a `globals()`-swap
mutation probe through a fresh `unittest.TestResult()` with restore in `finally`.

#### Scope

- Files: `tests/test_report_content_contract.py`, `start-impl/SKILL.md`
- New files: none
- Dependencies: none

**Never edit a committed report.** The five violators are immutable; the repair is the template, the
guard, and future reports.

#### Definition of Done

- [ ] The new class derives its subject set from `tracked_markdown_records()`, narrowed by an
      `-impl-report-\d{8}-\d{4}\.md$` role-name regex **and** the `docs/impl-guides/` prefix, and
      **skips** (never fails) a report carrying no chain-head bullet.
- [ ] The boundary is a module constant `CHAIN_HEAD_RULE_COMMIT = "d3109e3"`, consumed through the
      existing `paths_added_before(...)`; **no second ancestry helper is added**, and `skipTest` fires
      when either that call or `tracked_markdown_records()` returns `None`. The module comment
      explains why this boundary differs from the neighbour's convention — it is tighter and
      equivalent for this subject set. (Verified: `d3109e3` is an ancestor of HEAD and leaves zero
      post-boundary tracked implementation reports; one commit earlier would strand an immutable
      violator post-boundary with **no legal repair**.)
- [ ] A prospective test asserts no post-boundary report violates the rule.
- [ ] A pre-rule regression proof asserts `assertGreaterEqual` against
      `PRE_RULE_CHAIN_HEAD_REPORT_FLOOR = 26` and `PRE_RULE_CHAIN_HEAD_VIOLATION_FLOOR = 5`, names at
      least one violator exactly via a `CHAIN_HEAD_MEASURED_REPORT` constant with `assertIn`, and
      asserts the post set's **violating dict** is `{}` — never that the post set itself is empty.
      Record beside the floor that of the 26 carrying reports, 17 read `none` and 9 name a path, so
      a reader knows what the floor is mostly made of.
- [ ] The measured report's own cell is pinned exactly (path and expected cell value), so a rename or
      move that leaves the counts unchanged still reddens — the shape
      `AbsoluteLineRangeInExpectedEffectsTests` already uses over its frozen report.
- [ ] A constructed both-directions test asserts the predicate on hand-built strings: `none` passes;
      a same-guide verify report passes; a different guide's verify report fails; the guide's own
      **parent** verify report (the measured four-of-five shape) fails.
- [ ] A mutation-visibility self-probe swaps the predicate's module global for a never-matching form,
      runs the pre-rule proof through a fresh `unittest.TestResult()`, asserts
      `not result.wasSuccessful()`, and restores in `finally`.
- [ ] The module comment states the exception mechanism is **deliberately absent, not merely empty**,
      citing the stance above `LINE_RANGE_RULE_COMMIT`.
- [ ] `start-impl/SKILL.md`'s template bullet reads `of this guide`, and
      `python3 tools/skill_payload_budget.py` exits 0. **Byte budget is hard:** the file is 29,982 B
      against a 30,000 B target with no exemption entry; the insertion is exactly +14 B, leaving 4 B.
      **No other prose, comment or example may be added to that file by any card this round.**
- [ ] `impl-verify/SKILL.md` is **not** touched — `tests/test_skill_behaviour.py` pins its template
      line byte-exactly.
- [ ] The soft-wrapped `first pass records\n`none`` sentence in `start-impl/SKILL.md` is preserved
      byte-for-byte, or `tests/test_lightweight_contract.py` is updated in this same card.
- [ ] `git diff --stat` for this card shows changes only to the two scoped files; no file under
      `docs/` is edited.
- [ ] `python3 -m unittest tests.test_report_content_contract tests.test_lightweight_contract
      tests.test_skill_behaviour` is green.

#### Edge cases

- **The post-rule subject set is empty today**, so the prospective assertion is vacuous on the
  committed tree and all non-vacuity comes from the frozen pre-corpus plus the mutation probe. State
  that, and state that **the first real post-rule subject is this round's own implementation report
  the moment it is staged** — `paths_added_before` sees only committed adds while
  `tracked_markdown_records()` reads `git ls-files`. That is the intended first bite, not an
  accident.
- **The same-guide relation is a filename-prefix proxy** and false-positives on a re-rooted chain
  (CLAUDE.md's own gotcha about component-length truncation forcing a short `operator-findings`
  restart). Prefer reading the named verification report's own `- **Impl guide:**` bullet — which
  `impl-verify/SKILL.md` mandates — as the authoritative same-guide check. If that is judged too
  costly, name the limitation and its escape route (a finding, never an edit to a committed report)
  in the module comment.
- **An existence check on the named path is vacuous** — all 9 named paths exist on disk. The prefix
  (or `Impl guide`) relation is the sole discriminator.

#### Test scenarios

- **Unit:** the constructed both-directions predicate test; the mutation probe.
- **Integration:** the prospective sweep and the pre-rule regression proof over the tracked corpus.

#### Dependencies

- Blocked by: none
- Blocks: nothing

---

### IMPL-09: Disclose the nested coverage run in the published gate block

**Source:** `docs/audits/operator-findings-20260817-1717-node-gate-unbounded-wait.md#OP-03`
**Severity/Priority:** ⚠️ medium
**Workstream:** B — binding instruction docs, gate block and CI runtime
**Reasoning tier:** standard

#### Context

The gate's behaviour depends on the Node major in a way the documented block does not state.
`NODE_COVERAGE_RUNTIME_SUPPORTED` requires major **exactly 22**, so on Node 26 the coverage-package
test skips and `npm run test` reports `300 pass / 5 skipped`; on Node 22 it runs and reports
`301 pass / 4 skipped`. CLAUDE.md mandates Node 22 for the block — so the documented configuration is
precisely the one that can hang, and the configuration that cannot is the one the docs tell operators
not to use. The word `nested` appears in none of the three copies.

#### What to do

Add one comment line **inside** the fence, immediately above `npm run test`, in all three documents,
stating that on Node 22 this command spawns a nested full-suite coverage run, that other majors skip
it, and what its bound is. Then assert it the way the existing Node-22 precondition line is asserted.

Follow the pattern in: `tests/test_version_consistency.py::NODE_22_COVERAGE_PRECONDITION` and its use
in `assert_documented_gate_contract` — a module-level constant holding the exact line, an `assertIn`
over every gate block, an ordering assertion via `block.index()`, and a removal mutation row.
A comment line inside the fence is the **proven-safe** shape; that precedent already lives there.

#### Scope

- Files: `CLAUDE.md`, `AGENTS.md`, `README.md`, `tests/test_version_consistency.py`
- New files: none
- Dependencies: none

The workflow copy needs no matching edit: `test_ci_runs_the_coverage_commands_the_docs_publish`
extracts only `^\s*run: (python -m coverage .*)$` lines and asserts each is a **substring** of the
CLAUDE.md fence, so added comment lines cannot break it.

#### Definition of Done

- [ ] All three fences carry one identical comment line immediately above `npm run test`, naming the
      nested full-suite coverage run, the Node-major dependency, and the bound `IMPL-05` gives it.
- [ ] `read_gate_blocks(ROOT)` still yields exactly **one** distinct value.
- [ ] `tests/test_version_consistency.py` asserts the new line the way `NODE_22_COVERAGE_PRECONDITION`
      is asserted: presence in every block, an ordering index assertion, and one removal mutation row
      that must raise `AssertionError`.
- [ ] `read_gate_blocks` is **not renamed and its signature is unchanged** — `IMPL-10` imports it as a
      shared reader with existing in-module consumers.
- [ ] `python3 -m unittest tests.test_version_consistency tests.test_lightweight_contract` is green
      and `python3 tools/skill_payload_budget.py` still exits 0 with the added CLAUDE.md bytes.

#### Edge cases

- **Byte identity is unforgiving.** The same line, same position, same backticks, wording and
  trailing period in all three. One character differs → `test_every_documented_gate_block_copy_is_identical`
  reddens.
- **The wording must not repeat a literal `assert_documented_gate_contract` already asserts** —
  notably the Node-22 precondition sentence or the string `npm run test:coverage` — or the
  `block.index()` ordering and `block.count(...) == 1` mutation assertions shift or fail.
- **The strings `/opt/homebrew` and `node@22/bin` are forbidden inside the fence.**

#### Test scenarios

- **Unit:** the three assertions mirroring the Node-22 precondition constant.
- **Integration:** byte-identity across the three fences; the workflow substring check still passing.

#### Dependencies

- Blocked by: `IMPL-05` (its bound is what this card publishes)
- Blocks: `IMPL-10`, `IMPL-07` (same workstream, ordered after this card)

---

### IMPL-10: Pin Node 22 for the Python suite's Node shell-outs

**Source:** `docs/audits/code-review-report-v14.md#CR-07`
**Severity/Priority:** 💡 low
**Workstream:** B — binding instruction docs, gate block and CI runtime
**Reasoning tier:** standard

#### Context

`.github/workflows/tests.yml` has exactly two jobs. `markdown-toolkit` — the one that runs the Python
suite — declares `actions/checkout@v4` and `actions/setup-python@v5` and **no** `setup-node`. Only
`prototype-tools` pins `node-version: '22'`. But the Python suite shells out to Node in four
subprocess sites across two files, reached by five tests. One of them is not even bare: it prepends
`/opt/homebrew/opt/node@22/bin` to `PATH`, a directory that does not exist on this machine, so the
prepend is a silent no-op and it too resolves ambient `node`. That test asserts `# pass 15` from TAP
output — reporter-contract-sensitive, which is exactly what CLAUDE.md says Node 26 changes.

#### What to do

1. Add `actions/setup-node@v4` with `node-version: '22'` to `markdown-toolkit`.
2. Make the precondition self-enforcing on the Python side: one shared helper that resolves Node,
   reads its major, and **skips** with a named code off major 22. Route all four call sites through
   it and delete the hardcoded Homebrew path.

Follow the pattern in: `design-prototype/tools/quality/run-node-coverage.js` — its module-level
required-major constant, its regex major parser returning null on garbage, its guard called before
any side effect with a named-code message, and its injection seam for testing.

**Skip, not fail.** A helper that hard-fails off major 22 turns this machine's currently-green suite
red (local `node` is v26 and both modules pass today). The CI pin plus the new workflow contract test
is what keeps the skip from being silent; the named code is what keeps it visible in summary noise.

#### Scope

- Files: `.github/workflows/tests.yml`, `tests/test_design_prototype_product_contract.py`,
  `tests/test_prototype_delivery_handoff_contract.py`, `tests/test_npm_audit_workflow_contract.py`
- New files: `tests/node_runtime.py`, `tests/test_node_runtime_contract.py`
- Dependencies: none

Keep the helper under `tests/` — placing it under `tools/` would drag it inside the 83 % `tools/*`
coverage floor.

#### Definition of Done

- [ ] `markdown-toolkit` declares `actions/setup-node@v4` with `node-version: '22'`, verified from a
      **parsed per-job steps map**, not a whole-file index.
- [ ] `tests/node_runtime.py` exports the required-major constant, a version parser and a resolver;
      the module name does not start with `test_` and its docstring says why.
- [ ] The resolver raises `unittest.SkipTest` — never a failure — with a **named code** when `node` is
      absent or off major 22, and returns the resolved executable otherwise.
- [ ] Neither Node-shelling Python module contains a `"node",` argv literal, and
      `tests/test_prototype_delivery_handoff_contract.py` no longer contains `/opt/homebrew/opt/node@22`.
- [ ] `tests/test_node_runtime_contract.py` covers the parser over `v22.1.0`, `v26.0.0`, `22`, `''`
      and garbage; the skip branch through the injected-version parameter; and the workflow per-job
      pin.
- [ ] **`tests/test_npm_audit_workflow_contract.py::test_prototype_coverage_runs_on_exact_node_22_after_audit_retention`
      is re-anchored inside the `prototype-tools` job slice.** It currently takes the **first**
      `actions/setup-node@v4` index in the whole file; adding one to `markdown-toolkit` leaves its
      four assertions passing while silently moving the anchor to the wrong job. Re-anchoring is a
      mandatory sub-task, not a cleanup.
- [ ] The documented quality-gate bash block is **not** touched by this card.
- [ ] Both language gate blocks are green with the round's new files staged.

#### Edge cases

- **A third support module for two callers.** `tests/support.py`'s docstring codifies a Rule of
  Three. If the implementer places the helper there instead, amending that docstring is mandatory,
  not optional.
- **A `uses:` step cannot break the gate-block comparison** — `WORKFLOW_RUN` extracts only
  `run: python -m coverage …` lines. Verified; no gate-block edit is implied.

#### Test scenarios

- **Unit:** the version parser table; the skip branch via injection.
- **Integration:** the per-job workflow pin; the re-anchored npm-audit assertion; both gate blocks.

#### Dependencies

- Blocked by: `IMPL-09` (same workstream, ordered after it)
- Blocks: `IMPL-07` (same workstream, ordered after this card)

---

### IMPL-11: Derive the coverage-floor inventory instead of publishing a literal

**Source:** `docs/audits/code-review-report-v14.md#CR-08`
**Severity/Priority:** 💡 low
**Workstream:** D — coverage-floor inventory guard
**Reasoning tier:** standard

#### Context

v13's `CR-03` is closed in its enforcement half — four floors, byte-identical across three documents,
matched in the workflow, all exiting 0. Its stated cause is not closed: the floored set is a
hand-written literal that no test derives from the measured module inventory.
`test_coverage_source_pins_tools_and_references` does **not** parse the gate block at all — it parses
`pyproject.toml` and asserts `tools` and `references` are in `[tool.coverage.run] source`. The gate
block *is* parsed, but only by `read_gate_blocks` in `tests/test_version_consistency.py`, whose three
consumers all treat it as opaque text. Nothing anywhere reconciles the `--include=` patterns against
what is on disk. Nothing is unfloored today — so this is latent, and it is the exact mechanism by
which `CR-03` became possible.

#### What to do

Add one test beside `test_mypy_files_pins_tools_and_references` that derives both sides — the
`--include=` pattern set from the gate block, and the module set from `[tool.coverage.run] source`
expanded on disk — and asserts the unmatched set is empty.

Follow the pattern in: `tests/test_lightweight_contract.py::test_coverage_source_pins_tools_and_references`
for placement and docstring shape (finding ID, what stayed green while the property was absent, why
the parse is structural), and the Node side's `INVENTORY_UNFLOORED` for the invariant's meaning.

#### Scope

- Files: `tests/test_lightweight_contract.py`
- New files: none
- Dependencies: none

Import `read_gate_blocks` from `tests/test_version_consistency.py` — it is a shared reader with
existing consumers. `IMPL-09` owns that file and is pinned not to rename it.

#### Definition of Done

- [ ] The new test derives the pattern set from the gate block and the module set from `pyproject.toml`
      expanded with a recursive glob, and asserts the set matched by **no** pattern is empty.
      **No integer literal appears in any assertion over either derived set.**
- [ ] The same test asserts the inventory is **non-empty** (a broken glob must fail, not pass by
      measuring nothing) and that every published pattern matches at least one module on disk (no
      stale floor pattern).
- [ ] A second test proves non-vacuity without touching the filesystem: the live pattern set against
      the live inventory extended with a synthetic module returns exactly that synthetic module; and
      with one per-file pattern removed, returns exactly the module that pattern floored. Both under
      `subTest`.
- [ ] **No exclusion list is introduced** — all measured modules are matched today, and adding one
      manufactures the blind spot this card exists to close. If the implementer nonetheless adds one,
      every entry must be asserted to still exist **and** still be unmatched, so a stale entry
      reddens.
- [ ] Only `tests/test_lightweight_contract.py` is modified. `CLAUDE.md`, `AGENTS.md`, `README.md`,
      `.github/workflows/tests.yml`, `pyproject.toml` and `tests/test_version_consistency.py` are
      **unchanged by this card** (other cards change several of them this round — do not assert
      round-level byte-identity).
- [ ] `python3 -m unittest tests.test_lightweight_contract` is green and the full Python gate block
      still exits 0.

#### Edge cases

- **Vacuity.** If the pattern regex or the source-dir lookup silently returns empty, the unfloored
  set is empty too and the test passes while measuring nothing. The non-empty-inventory and
  no-unused-pattern assertions are what close that; do not drop them.
- **Glob-semantics drift.** The test mirrors coverage's matcher with `fnmatch`; verified that `*`
  currently crosses `/` in both, so they agree for every pattern shape in the block today. A future
  `**` or character-class pattern needs re-checking — note that in the docstring rather than
  importing `coverage` (a dev-only dependency).
- **Do not add a subprocess call** — this module already takes ~37 s.

#### Test scenarios

- **Unit:** the derived-set assertion; the two non-vacuity subtests.
- **Integration:** the full lightweight-contract module.

#### Dependencies

- Blocked by: none
- Blocks: nothing

---

## New Patterns This Guide Introduces

| Pattern | Created by | Location | Used by |
|---------|-----------|----------|---------|
| Deny-by-default host Git configuration plus a path-attribute refusal | IMPL-01 | `references/finding_guard.py` | IMPL-01 |
| Production-derived, floored subject set for a binding-file behavioural claim | IMPL-07 | `tests/test_binding_behaviour_claim_contract.py` | IMPL-07 |
| Shared Node-major resolver for Python tests that shell into Node | IMPL-10 | `tests/node_runtime.py` | IMPL-10 |
| Injectable bound + process-group reap for a synchronous spawn | IMPL-05 | `design-prototype/tools/test/quality/executable-quality.test.js` | IMPL-05 |

**Note:** Cards that CREATE patterns must be implemented BEFORE cards that USE them. The execution
plan below reflects this.

---

## Execution plan

Runtime and workspace mode: resolved at execution time per `references/runtime-execution.md`.
Guide execution waves are composed by tier and start profile, then split by file ownership inside each
wave. All waves remain inside this guide's initial `/start-impl` attempt; no wave alone consumes or
increments `delivery_round`. That attempt's fresh verify completes one round; a dirty exact repair
starts the next one, while outcome consumes none. Each agent below owns exactly the files listed for
it; no path is owned by two agents, and no agent line carries a tier range.

**Wave order here is dependency-driven, not cost-driven.** Wave 3 is `standard` and follows a `high`
wave because `IMPL-09` cannot publish the bound `IMPL-05` creates until that bound exists, and
`IMPL-07`'s AST read of `references/scratch_workspace.py` must see the final state that
`IMPL-02`/`IMPL-03`/`IMPL-04` leave. Both are blocker relations, which take precedence over the
cheapest-first default.

### Guide execution wave 1 — `standard` (parallel)
- **Agent 1 — Workstream A: estimator bound and mutation config** — IMPL-02, IMPL-03 — files: `references/scratch_workspace.py`, `tests/test_scratch_workspace_contract.py` — complexity: S — reasoning: standard
- **Agent 2 — Workstream C: chain-head guard and report template** — IMPL-08 — files: `tests/test_report_content_contract.py`, `start-impl/SKILL.md` — complexity: M — reasoning: standard
- **Agent 3 — Workstream D: coverage-floor inventory guard** — IMPL-11 — files: `tests/test_lightweight_contract.py` — complexity: S — reasoning: standard
- **Agent 4 — Workstream F: nested gate diagnosis and browser-test bounds** — IMPL-06 — files: `design-prototype/tools/README.md`, `design-prototype/tools/test/comments/panel-controls.test.js`, `design-prototype/tools/test/quality/nested-gate-contract.test.js` — complexity: M — reasoning: standard

### Guide execution wave 2 — `high` (parallel; after wave 1)
- **Agent 5 — Workstream G: foreign-repository execution surface** — IMPL-01 — files: `references/finding_guard.py`, `tests/test_foreign_repo_gate.py` — complexity: L — reasoning: high
- **Agent 6 — Workstream H: managed probe child process group** — IMPL-04 — requires: Workstream A — files: `references/scratch_workspace.py`, `tests/test_scratch_workspace_contract.py` — complexity: M — reasoning: high
- **Agent 7 — Workstream E: nested Node gate bound** — IMPL-05 — files: `design-prototype/tools/test/quality/executable-quality.test.js` — complexity: M — reasoning: high

### Guide execution wave 3 — `standard` (sequential; after wave 2)
- **Agent 8 — Workstream B: binding instruction docs, gate block and CI runtime** — IMPL-09, IMPL-10, IMPL-07 **in that exact order** — requires: Workstream E (IMPL-05's bound), Workstream A and H (final estimator state) — files: `CLAUDE.md`, `AGENTS.md`, `README.md`, `CHANGELOG.md`, `.github/workflows/tests.yml`, `tests/test_version_consistency.py`, `tests/test_npm_audit_workflow_contract.py`, `tests/test_design_prototype_product_contract.py`, `tests/test_prototype_delivery_handoff_contract.py`, `tests/node_runtime.py`, `tests/test_node_runtime_contract.py`, `tests/test_binding_behaviour_claim_contract.py` — complexity: L — reasoning: standard

This workstream is **one sequential agent**, not three parallel ones: all three cards write
`CLAUDE.md` or `.github/workflows/tests.yml`. Verify `read_gate_blocks` still returns exactly one
distinct value **after each of the three cards**, not only at the end.

### Guide execution wave 4 (sequential) — Integration
- Integrate all workstreams, then run **both** documented quality-gate blocks whole over the joined
  tree — the Python block and the Node block — with every new file staged (`git add`). This is
  mandatory and is not satisfied by each agent having run its own card's gates: CLAUDE.md records
  this measured twice in one round, in both directions.
- Execute every card's revert probe as the integrator, not the author, and record each reddened set
  difference by name.
- Node 22 must be first on `PATH` (`/usr/local/opt/node@22/bin`); every Node suite invocation is
  wrapped as `timeout 900 npm run test`. The unbounded wait under study is the reason.

Every wave is single-tier, so no mixed-bundle line is owed.

| Guide execution wave | Agents | Cards | Complexity | Reasoning | Start profile | Dependencies |
|-------|--------|-------|------------|-----------|---------------|--------------|
| 1     | 4 | 5 | M | standard | default | none |
| 2     | 3 | 3 | L | high | default | wave 1 |
| 3     | 1 sequential | 3 | L | standard | default | wave 2 |
| 4     | 1 sequential | integration | M | high | default | wave 3 |

## Handoff
- Source: `docs/audits/code-review-report-v14.md`, `docs/audits/operator-findings-20260817-1717-node-gate-unbounded-wait.md`, `docs/impl-guides/operator-findings-20260817-0929-probe-repo-shapes-and-coverage-impl-guide-20260817-0932-verify-report-20260817-1247-impl-guide-20260817-1522-verify-report-20260817-1751.md`
- Scope: `docs/audits/code-review-report-v14.md#{CR-01,CR-02,CR-03,CR-04,CR-05,CR-07,CR-08}`, `docs/audits/operator-findings-20260817-1717-node-gate-unbounded-wait.md#{OP-01,OP-02,OP-03}`, `docs/impl-guides/operator-findings-20260817-0929-probe-repo-shapes-and-coverage-impl-guide-20260817-0932-verify-report-20260817-1247-impl-guide-20260817-1522-verify-report-20260817-1751.md#IV-01`
- State: `planned`
- Evidence: `3e5e1c3`; eleven card surfaces measured on disposable repositories and live suites during planning, with two adversarial re-measurements that refuted `CR-01`'s recommended approach and corrected `CR-04`'s shape set
- Next: `/start-impl docs/impl-guides/code-review-report-v14-impl-guide-20260817-2209.md`
