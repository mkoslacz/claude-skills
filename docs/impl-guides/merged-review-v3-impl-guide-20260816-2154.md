# Implementation Guide — merged review v3 (production-repo readiness)

**Toolkit version:** 8.1.1
**Source:** `docs/audits/merged-review-v3.md` (entry projection) — ordered original roots: `docs/audits/latest-changes-review-20260816-2146.md`, `docs/audits/code-review-report-v13.md`
**Generated:** 2026-08-16 21:54:00
**Severity filter:** medium
**Start profile:** default
**Goal doc:** `docs/impl-guides/merged-review-v3-impl-guide-20260816-2154-goal.md`
**First guide:** `docs/impl-guides/merged-review-v3-impl-guide-20260816-2154.md`
**Parent cycle:** `docs/impl-guides/review-cycle-delivery-20260816-2154.md`

## Triage notes

Eighteen source rows clear the `medium` filter; seventeen became cards. Two further `low` rows
(`CR-08`, `CR-09`) ride along as `IMPL-04` and `IMPL-03` because they touch the same file as
workstream A's filtered cards and would otherwise force a second pass over that module — nineteen
cards in total. One filtered row did not become a card:

- **`docs/audits/code-review-report-v13.md#CR-05` (CI has never created a job) is proposed for no
  card.** Its remediation is an account-level act — `gh auth refresh -h github.com -s user` and a
  billing decision on a private repository — that no card can carry and no agent may perform on the
  operator's behalf. It is **not** proposed as a rejection: the finding is real and the work is
  worth doing. It stays open, unproposed for closure, and is reported as open. **Operator gate 4:**
  do you want this cycle to stop for it, or to proceed with CR-05 left open outside card scope?
  This guide assumes the latter and the cycle plan records the floor accordingly.

Subject-recurrence count (Step 1.7), per subject that became a card:

| Subject | Prior cycles | What that cycle changed | What it emitted afterwards |
|---|---|---|---|
| Host-Git configuration insulation (`IMPL-01`) | 1 | `references/scratch_workspace.py` + its contract tests, via `docs/impl-guides/latest-changes-review-20260816-1601-impl-guide-20260816-1602.md` | closed `#LCR-01` at verify `…-1704`, outcome `…-1743`; the mitigation was never carried to `finding_guard.py` |
| Scope of the strict mypy gate (`IMPL-16`) | 1 | nothing — `docs/audits/code-review-report-v11.md#CR-13` was emitted 2026-08-04 and never carded | still open; its observable reads the same value today |
| Every other subject | 0 | — | — |

No arm of the recurrence gate fires: the maximum is one prior cycle, neither cycle-pair emitted a
fresh finding twice, and no cycle changed only this lineage's own artifacts.

`docs/audits/code-review-report-v11.md#CR-13` is **not** cited as a `Source:` of `IMPL-16`. It names
the same gate but a materially different scope (`tests/`, which surfaces 72 real errors); closing it
on this card would be a false closure. It remains open and unplanned.

## Cards

### IMPL-01: Insulate the lossless guard from the target repository's Git configuration

**Source:** `docs/audits/code-review-report-v13.md#CR-01`
**Severity/Priority:** ❌ critical
**Workstream:** A — lossless guard
**Reasoning tier:** standard

#### Context
`_git` in `references/finding_guard.py` builds `["git", "-C", root, *args]` and runs it with the
target repository's configuration fully live. `git status`/`diff`/`ls-files` honour
`core.fsmonitor`, which names an executable program, so running the mandated lossless check inside
an audited third-party project executes that project's chosen program as the operator — silently,
with exit 0. The identical class was fixed one day earlier in `references/scratch_workspace.py`,
which defines `_HOST_GIT_CONFIG = ("-c", "core.fsmonitor=false")` for exactly this reason.

#### What to do
1. Give `_git` the same insulation, matching the existing precedent rather than inventing a new one.
2. Do **not** blanket-strip `GIT_*` or global configuration here — `safe.directory` lives in global
   config and dropping it breaks legitimate cross-owner checkouts. Add only what is needed.
3. Add the missing hostile-configuration case to `tests/test_foreign_repo_gate.py`, which is the
   declared end-to-end guard for an external repository and today carries none. Follow the marker
   shape `tests/test_scratch_workspace_contract.py` already uses: configure a marker program in a
   disposable repository, run the guard against it, assert the marker never executed.

#### Scope
- Files: `references/finding_guard.py`, `tests/test_foreign_repo_gate.py`

#### Definition of Done
- [ ] The repro in `docs/audits/code-review-report-v13.md#CR-01`'s expected-effect row prints `not executed`
- [ ] A test in `tests/test_foreign_repo_gate.py` fails if the insulation is removed
- [ ] Full Python suite and full quality-gate block pass

#### Edge cases
- A target repository with no Git configuration at all, and one where `safe.directory` is required.

#### Test scenarios
- **Unit:** guard run against a repository configuring a marker fsmonitor — marker absent afterwards.
- **Integration:** existing foreign-repo gate cases still pass unchanged.

#### Dependencies
- Blocked by: none. Blocks: nothing.

---

### IMPL-02: Accept every CommonMark bullet marker in a Handoff

**Source:** `docs/audits/code-review-report-v13.md#CR-02`
**Severity/Priority:** ⚠️ medium
**Workstream:** A — lossless guard
**Reasoning tier:** standard

#### Context
`HANDOFF_ITEM` (`references/finding_guard.py:79`) accepts only the `-` bullet. CommonMark has three
markers and renders them identically, so a report whose Handoff uses `*` parses to an empty dict,
`Artifact.active` is False, and the whole artifact — findings included — is filtered out of the
graph. `_parse_handoff`'s diagnostic is gated on `if artifact.handoff and …`, so zero parsed fields
skips the warning that exists for a partial Handoff. This is the one place a hand-rolled line
scanner survived in a module whose premise is that Markdown is read by an implementation of
CommonMark.

#### What to do
1. Widen the marker class to accept `-`, `*` and `+`.
2. Add a test asserting a `*`-bullet Handoff activates its artifact; without one the change is
   unguarded.
3. Optionally, error when a `## Handoff` heading yields zero recognised fields in a document that
   also carries a `## Findings` table. Three committed documents hold prose under that heading and
   must stay inactive — grandfather them with a self-invalidating waiver in the shape
   `NamedModelInReportsTests` already uses, or leave this half out.

#### Scope
- Files: `references/finding_guard.py`, `tests/test_finding_guard.py`

#### Definition of Done
- [ ] `parse_artifact` reports `active=True` for all three bullet markers
- [ ] `finding_guard.py check --root . --base HEAD` still reports the same finding/card/open counts as before the change (the widening must be inert on the committed corpus)
- [ ] A test fails if the marker class is narrowed back

#### Edge cases
- The three committed documents with prose under a `## Handoff` heading must remain inactive.

#### Test scenarios
- **Unit:** one fixture per marker, asserting `active`.
- **Integration:** full-corpus `check` counts unchanged.

#### Dependencies
- Blocked by: none. Blocks: nothing.

---

### IMPL-03: Route an unresolvable `git` through `_git`'s documented error channel

**Source:** `docs/audits/code-review-report-v13.md#CR-09`
**Severity/Priority:** 💡 low (carried as a free rider on workstream A)
**Workstream:** A — lossless guard
**Reasoning tier:** economy

#### Context
`_git`'s docstring promises a `CompletedProcess` or a timeout error *string* routed through the
normal error channel, and an AST test enforces that every call site handles the `str`. Only
`subprocess.TimeoutExpired` is caught, so a missing `git` binary escapes as a raw traceback ending
in `FileNotFoundError`. It fails closed with exit 1, so this is diagnosis rather than a bypass — and
it is what a first-run operator on a minimal container hits.

#### What to do
Catch `OSError` alongside `TimeoutExpired` and return the same `str` channel the timeout already
uses. Every call site already handles the `str` case, so no call site changes and the AST invariant
keeps holding.

#### Scope
- Files: `references/finding_guard.py`, `tests/test_finding_guard.py`

#### Definition of Done
- [ ] With `git` absent from `PATH`, the guard prints its own ERROR line and exits non-zero — no traceback
- [ ] The existing AST call-site invariant test still passes

#### Dependencies
- Blocked by: none. Blocks: nothing.

---

### IMPL-04: Stop paying for CommonMark inline tokenization the guard never reads

**Source:** `docs/audits/code-review-report-v13.md#CR-08`
**Severity/Priority:** 💡 low (carried; it is the one change in workstream A that needs design care)
**Workstream:** A — lossless guard
**Reasoning tier:** high

#### Context
`_read_markdown` runs the full core pipeline and consumes exactly one thing: the `map` of block
tokens in `QUOTED_BLOCKS`. The `inline` core rule therefore tokenizes every emphasis run, backtick
span and link in 540 artifacts and the result is discarded — measured 21.63 s vs 10.57 s with
`inline` disabled, byte-identical `(lines, quoted)` on all 540 files. The guard runs at every
lifecycle step and the artifact corpus never shrinks.

#### What to do
1. Leave `_COMMONMARK` exactly as it is. A test pins it against the library's `commonmark` preset by
   comparing active rule lists, and disabling a rule on it would correctly redden that assertion.
2. Add a second instance derived from the same preset with the `inline` core rule disabled, used
   only by `_read_markdown`.
3. Pin the equivalence with a corpus test asserting both instances produce identical
   `(lines, quoted)` over every tracked `*.md`. **This is the assertion that makes the change safe;
   it is not optional.**
4. Do not add a fence grammar or a fallback parser — CLAUDE.md fixes markdown-it-py's block tokens
   as the sole authority.

#### Scope
- Files: `references/finding_guard.py`, `tests/test_finding_guard.py`

#### Definition of Done
- [ ] `check --root . --base HEAD` reports identical counts before and after
- [ ] A corpus-equivalence test compares both instances over every tracked `*.md` and passes
- [ ] The existing preset-pinning test still passes unchanged

#### Edge cases
- An artifact whose only quoted region is an HTML block; an artifact with no fenced block at all.

#### Dependencies
- Blocked by: IMPL-01, IMPL-02, IMPL-03 (same file; run after them). Blocks: nothing.

---

### IMPL-05: Stop the child `PATH` prepend from shadowing the operator's interpreter

**Source:** `docs/audits/latest-changes-review-20260816-2146.md#LCR-01`
**Severity/Priority:** ❌ critical
**Workstream:** B — managed probe workspace
**Reasoning tier:** high
**Requires:** isolated workspace

#### Context
`_child_environment` prepends `Path(git_executable).parent` to the child `PATH` so a bare `git`
spawned by an interpreter avoids the `/usr/bin/git` xcrun shim. On a stock Xcode host that directory
is `/Applications/Xcode.app/Contents/Developer/usr/bin`, which also contains `python3` — 3.9.6 here,
against an operator interpreter of 3.14.5 — while `PYTHONPATH` is inherited unchanged. Every
documented `python3 -m unittest …` probe therefore crashes at import before collection and is
reported `refused / baseline-uncollected`, an error that blames the probe author. Measured through
the mandated CLI: bare `python3` → `refused`; `/usr/local/bin/python3` → `match, ran=1`. There are
502 `python3 -m unittest` probe commands in this repository's own guides.

#### What to do
1. Keep the reason the prepend exists — a bare `git` must resolve to the developer binary.
2. Narrow the mechanism so it cannot shadow anything else: create a child-local directory holding
   only a `git` symlink (or equivalent) to the already-resolved developer Git and prepend that,
   instead of the whole developer `bin`.
3. The child-local directory must sit inside the writable root the sandbox profile allows, and must
   be removed by the same teardown that removes the checkout.
4. Add a test that fails if any executable other than `git` becomes resolvable earlier than the
   operator's own `PATH` entry.

#### Scope
- Files: `references/scratch_workspace.py`, `tests/test_scratch_workspace_contract.py`

#### Definition of Done
- [ ] A probe whose command is bare `python3 -m unittest <a real test>` returns a real verdict (`match`/`mismatch`), not `refused / baseline-uncollected`
- [ ] A bare `git` inside the child still resolves to the developer binary, not the `/usr/bin` shim
- [ ] A test asserts that only `git` is shadowed
- [ ] `audit --repo . --assert-clean` is clean after the run

#### Edge cases
- A host where the developer directory contains no `python3` at all (the change must still be correct, just unobservable).
- An operator whose `PATH` already puts the developer directory first.

#### Test scenarios
- **Integration:** run `run-probes` end to end with a bare-`python3` probe command and assert the verdict.

#### Dependencies
- Blocked by: none. Blocks: nothing.

---

### IMPL-06: Reclaim a provably stale lease whose checkout directory is gone

**Source:** `docs/audits/latest-changes-review-20260816-2146.md#LCR-04`
**Severity/Priority:** ❌ critical
**Workstream:** B — managed probe workspace
**Reasoning tier:** standard
**Requires:** isolated workspace

#### Context
A registry row whose worktree directory no longer exists always carries `missing-or-symlinked-path`
(because `_path_has_symlink_component` returns True for a missing path), so
`_recover_stale_workspaces_locked` preserves it even when `_lease_state` proves the owner dead.
`_capacity_snapshot` then raises `unsupported managed registry state` for that row on every later
allocation, so one such row permanently refuses every future probe for that repository, by any
owner. `audit` is read-only and `git worktree prune` is contractually forbidden, so no documented
repair exists. Reachable by an ordinary temp reaper after a SIGKILL or a reboot.

#### What to do
When the **only** issue is a missing path and the lease is exact, typed, under this repository's own
managed root, and `_lease_state(lease) == "stale"`, unlock and remove that exact registry id.
Nothing on disk can be lost because the directory does not exist. Keep every other issue class
preserved exactly as today — this must not widen into a general sweeper, and must not touch a
foreign or unregistered row.

#### Scope
- Files: `references/scratch_workspace.py`, `tests/test_scratch_workspace_contract.py`

#### Definition of Done
- [ ] After removing a stale owner's checkout directory out of band, the next allocation for that repository succeeds and `audit --assert-clean` is clean
- [ ] A live peer's row, a foreign row, and a row whose lease is `unprovable` are all still preserved
- [ ] A test fails if the reclaim widens beyond the missing-path + stale combination

#### Edge cases
- A missing path whose lease is live (must be preserved). A missing path whose lease is unprovable (must be preserved).

#### Dependencies
- Blocked by: none. Blocks: nothing.

---

### IMPL-07: Make teardown of an owned checkout resilient instead of best-effort-then-abort

**Source:** `docs/audits/latest-changes-review-20260816-2146.md#LCR-05`
**Severity/Priority:** ❌ critical
**Workstream:** B — managed probe workspace
**Reasoning tier:** high
**Requires:** isolated workspace

#### Context
`_remove_registered_path` runs `git clean -ffdx` and `_run_git` raises on any non-zero exit, before
`worktree unlock` / `worktree remove --force` is ever attempted. `clean -ffdx` returns 1 when the
probe child left a directory the user cannot write — an ordinary outcome for an arbitrary project
test suite. `close()` has already latched `_closed = True`, stale recovery swallows the same
failure, and every subsequent probe for the repository is refused. Same permanent wedge as
`IMPL-06`, reachable with no external actor at all.

#### What to do
1. Before `clean -ffdx`, restore owner write/exec bits on directories inside the registered
   checkout. The path is already proven to be this owner's exact lease under the managed root and
   free of symlinked components by `_registered_row` / `_path_has_symlink_component` — do not
   perform this on any path that has not passed those proofs.
2. On a clean failure, still attempt `worktree unlock` + `worktree remove --force`, then re-verify
   with the existing registered-row proof and fail closed if a physical path remains.
3. Do not introduce broad recursive cleanup or `git worktree prune`; both are forbidden by
   `references/review-lifecycle.md`.

#### Scope
- Files: `references/scratch_workspace.py`, `tests/test_scratch_workspace_contract.py`

#### Definition of Done
- [ ] A child that leaves a `0500` directory containing a file no longer wedges the repository: teardown completes and the next allocation succeeds
- [ ] `audit --repo . --assert-clean` is clean afterwards
- [ ] A foreign or unregistered path is still never touched
- [ ] A test fails if the chmod step is applied before the registered-row proof

#### Edge cases
- A directory the operator genuinely cannot chmod (not owner) — must still fail closed with a named error.

#### Dependencies
- Blocked by: none. Blocks: nothing.

---

### IMPL-08: Bound every subprocess and the registry lock

**Source:** `docs/audits/latest-changes-review-20260816-2146.md#LCR-06`
**Severity/Priority:** ⚠️ medium
**Workstream:** B — managed probe workspace
**Reasoning tier:** high
**Requires:** isolated workspace

#### Context
Not one subprocess call in `references/scratch_workspace.py` carries a `timeout=`, and
`_registry_transaction` takes a bare blocking `fcntl.flock(LOCK_EX)`. Most git calls run inside that
lock, so one stuck git does not hang one probe — it hangs every other owner of that repository
indefinitely, including owners trying to `close()`, with no diagnostic. `references/finding_guard.py`
already bounds git at 60 s with a written rationale, and `tools/probe_runner.py` bounds each probe
command at 900 s with a written rationale; this module inherited neither.

#### What to do
1. Give `_run_git`/`_run_git_input` explicit bounds — a short one for plumbing queries, a larger,
   separately named one for `worktree add` / `reset --hard` / `clean`, each with a written rationale
   in the shape the two precedents already use. Convert `subprocess.TimeoutExpired` into a
   `ScratchWorkspaceError` so the caller emits a refusal instead of hanging.
2. Acquire the registry lock with a bounded `LOCK_EX | LOCK_NB` retry loop against a deadline, and
   fail closed with a named error identifying the holder rather than blocking forever.
3. Plumb an explicit timeout from the `run-probes` CLI into `ScratchWorkspace.run`.

#### Scope
- Files: `references/scratch_workspace.py`, `tests/test_scratch_workspace_contract.py`

#### Definition of Done
- [ ] The AST count of `subprocess.run`/`Popen` calls in the module without `timeout=` is 0
- [ ] A peer holding the registry lock past the deadline produces a named refusal, not an unbounded wait
- [ ] `run-probes --timeout` exists and reaches the child
- [ ] Each bound carries a written rationale beside it

#### Edge cases
- A legitimately slow `worktree add` on a large repository must not be killed by the plumbing bound.

#### Dependencies
- Blocked by: none. Blocks: nothing.

---

### IMPL-09: Treat a vanished entry during the capacity walk as benign

**Source:** `docs/audits/latest-changes-review-20260816-2146.md#LCR-07`
**Severity/Priority:** ⚠️ medium
**Workstream:** B — managed probe workspace
**Reasoning tier:** standard
**Requires:** isolated workspace

#### Context
`_capacity_snapshot` walks every live peer worktree and `_path_metadata` sets `failed=True` on a
single `os.lstat` ENOENT, which `_capacity_snapshot` escalates to a hard refusal. Peers mutate their
own checkout outside the registry lock (`reset --hard`, `clean -ffdx`, child writes under
`.scratch-child-tmp`), so a file vanishing mid-walk refuses an unrelated owner with
`unsupported-managed-state`. Measured: 4 refusals in 6 attempts under realistic peer churn. This
contradicts `references/review-lifecycle.md:163`, "Distinct owners may execute concurrently".

#### What to do
Distinguish `FileNotFoundError` during the walk — a benign concurrent delete, counted as zero and
skipped — from a real permission or IO failure, and set `failed` only for the latter on the owner's
own root. Do not weaken the refusal for an unreadable tree.

#### Scope
- Files: `references/scratch_workspace.py`, `tests/test_scratch_workspace_contract.py`

#### Definition of Done
- [ ] A peer actively creating and deleting files in its own checkout does not refuse another owner's allocation
- [ ] A genuinely unreadable directory on the owner's own root still refuses
- [ ] A test reproduces the concurrent-delete race deterministically

#### Dependencies
- Blocked by: none. Blocks: nothing.

---

### IMPL-10: Charge the post-allocation checkout guard to its own owner

**Source:** `docs/audits/latest-changes-review-20260816-2146.md#LCR-08`
**Severity/Priority:** ⚠️ medium
**Workstream:** B — managed probe workspace
**Reasoning tier:** standard
**Requires:** isolated workspace

#### Context
`actual_increment` is the delta of the **whole managed root**, compared against
`estimate.allocated_bytes`, which is this owner's checkout alone. Any byte a concurrent peer writes
during the allocation window is charged to this owner; the branch then removes the freshly created,
entirely valid checkout under the refusal name `checkout-exceeded-conservative-estimate`, which
asserts something demonstrably untrue.

#### What to do
Measure this owner's own checkout with `_path_metadata(path)` and compare that against the estimate.
Keep the root-wide totals only for the two checks that are genuinely global —
`after.allocated_bytes > limits.max_managed_bytes` and `free_after < limits.min_free_bytes`.

#### Scope
- Files: `references/scratch_workspace.py`, `tests/test_scratch_workspace_contract.py`

#### Definition of Done
- [ ] A peer writing megabytes into its own checkout during another owner's allocation no longer refuses or removes that owner's valid checkout
- [ ] The two global limits still fire on the root-wide totals
- [ ] A test reproduces the mischarge deterministically

#### Dependencies
- Blocked by: none. Blocks: nothing.

---

### IMPL-11: Release the checkout when allocation is interrupted

**Source:** `docs/audits/latest-changes-review-20260816-2146.md#LCR-09`
**Severity/Priority:** ⚠️ medium
**Workstream:** B — managed probe workspace
**Reasoning tier:** standard
**Requires:** isolated workspace

#### Context
`references/review-lifecycle.md:178` promises release on `SIGINT`. During `_allocate`, `self._path`
is still `None`, so the handler's `close()` is a no-op that also latches `_closed = True`, and
`KeyboardInterrupt` unwinds past the `except Exception:` that performs the exact removal. Ctrl-C
during `worktree add` leaks the full checkout — precisely the slow window on a large repository. The
`RuntimeError` path at the same point cleans up correctly; the signal path does not.

#### What to do
1. Widen the allocation guard to `except BaseException:` so the exact removal also runs for
   `KeyboardInterrupt` and `SystemExit`; keep the removal suppressed-and-reported as it is today.
2. Assign `self._path` as soon as `worktree add` has been verified, rather than after the whole
   transaction, so `close()` — including the handler's own call — has an exact path to release.

#### Scope
- Files: `references/scratch_workspace.py`, `tests/test_scratch_workspace_contract.py`

#### Definition of Done
- [ ] `SIGINT` delivered during allocation leaves `audit --assert-clean` clean
- [ ] A test drives the interrupt without relying on `__exit__` to do the cleanup

#### Edge cases
- An interrupt before `worktree add` has produced anything (nothing to release; must not error).

#### Dependencies
- Blocked by: none. Blocks: nothing.

---

### IMPL-12: Stop refusing ordinary production repositories before allocation

**Source:** `docs/audits/latest-changes-review-20260816-2146.md#LCR-10`
**Severity/Priority:** ⚠️ medium
**Workstream:** B — managed probe workspace
**Reasoning tier:** high
**Requires:** isolated workspace

#### Context
`_estimate_checkout_capacity` carries thirteen hard refusals — `text`/`eol`/`working-tree-encoding`/
`ident` attributes, custom and `lfs` filters, submodule entries, repo-local `core.autocrlf`/
`core.eol` — and it sits on the only path to allocation. `* text=auto` is the single most common
`.gitattributes` line in existence, so the mandated probe route refuses on an enormous share of real
repositories. Separately, `core.sparseCheckout` is read by nothing while `git worktree add` copies
`info/sparse-checkout` into the new worktree, so the estimate is inflated by every excluded path
while the checkout materializes only the cone.

#### What to do
1. `text`/`eol`/`ident` and `core.autocrlf`/`core.eol` change materialized **size**, which is all
   the estimator needs. Bound them instead of refusing: use a conservative worst case (every LF
   becoming CRLF) for a `text`-affected blob. Keep refusing only what genuinely cannot be bounded —
   custom filters, LFS smudge, `working-tree-encoding`.
2. Skip `160000` submodule entries in the estimate; `git worktree add` does not populate them.
3. Read `core.sparseCheckout` in `_checkout_config_values`. Either refuse it by name with an
   actionable message, or intersect the listing with the effective patterns — decide and record
   which, in the card's implementation report.
4. The `method` string in `CheckoutEstimate` already carries the derivation; extend it so every new
   bound stays auditable.

#### Scope
- Files: `references/scratch_workspace.py`, `tests/test_scratch_workspace_contract.py`

#### Definition of Done
- [ ] A repository whose `.gitattributes` is `* text=auto` allocates and probes successfully
- [ ] A repository containing a submodule allocates successfully
- [ ] An LFS-smudged or `working-tree-encoding` path still refuses, by name
- [ ] `core.sparseCheckout` produces either a named refusal or a correct estimate — never a silently wrong one
- [ ] The recorded estimate remains conservative (≥ actual) in every case a test covers

#### Edge cases
- A repository mixing `text=auto` with a binary path; a sparse cone that excludes a probe target.

#### Dependencies
- Blocked by: none. Blocks: nothing.

---

### IMPL-13: State the macOS-only probe boundary where the operator reads it, and guard its suite

**Source:** `docs/audits/latest-changes-review-20260816-2146.md#LCR-11`
**Severity/Priority:** ⚠️ medium
**Workstream:** D — probe host documentation and entrypoint suite
**Reasoning tier:** standard

#### Context
`ScratchWorkspace.run()` resolves `/usr/bin/sandbox-exec` and `/usr/bin/xcode-select` before every
child, so the sole mandated probe entry point refuses on any non-Darwin host.
`references/review-lifecycle.md:176` says only that the boundary "is deliberately non-reentrant on
Darwin", which reads as a property of the boundary rather than "this route does not exist off
macOS". `tests/test_managed_probe_entrypoint_contract.py` carries no platform guard at all, so 8 of
its 27 tests fail on `ubuntu-latest` for a genuine reason, independent of the billing explanation
CLAUDE.md records for the standing CI red.

#### What to do
1. Add one line to `references/review-lifecycle.md`'s `## Managed mutation-probe worktrees` section
   and to the probe step text in `start-impl/SKILL.md` and `impl-verify/SKILL.md`: the managed child
   boundary is macOS-only, and on another host the route refuses before allocation and the card
   records that refusal.
2. Give `tests/test_managed_probe_entrypoint_contract.py` the platform contract its sibling
   `tests/test_scratch_workspace_contract.py` already has — a module-level guard that skips when
   `_child_sandbox_executable()` raises, or explicit non-Darwin branches asserting the pre-admission
   refusal.
3. A Linux backend is **out of scope for this card**. Do not add one.

#### Scope
- Files: `references/review-lifecycle.md`, `start-impl/SKILL.md`, `impl-verify/SKILL.md`, `tests/test_managed_probe_entrypoint_contract.py`, `tests/fixtures/skill-behaviour/context-budget.json`

#### Definition of Done
- [ ] All three documents state the boundary
- [ ] The entrypoint suite skips or asserts the pre-admission refusal on a non-Darwin host
- [ ] `python3 tools/skill_payload_budget.py` passes
- [ ] `tests/test_skill_behaviour.py` passes

#### Edge cases
**`references/review-lifecycle.md` is on the mandatory invocation path of the `review` family, whose
LIVE headroom measured 3,517 B at plan time.** Compute it again before writing, with
`python3 -c "import sys;sys.path.insert(0,'.');from tests.test_skill_behaviour import invocation_bytes, load_fixture;b=load_fixture('context-budget.json')['families']['review'];print(b['ceiling_bytes']-invocation_bytes('extended-code-review'))"`.
Keep the addition small enough to fit; if it does not fit, trim before re-flooring — CLAUDE.md ranks
"move detail off the mandatory path" ahead of "record a new ceiling", and one added sentence is not
the capability case that justifies moving a ceiling.

#### Dependencies
- Blocked by: none. Blocks: nothing.

---

### IMPL-14: Refuse a probe whose mutation shrank the collected test set

**Source:** `docs/audits/latest-changes-review-20260816-2146.md#LCR-12`
**Severity/Priority:** ⚠️ medium
**Workstream:** C — probe runner
**Reasoning tier:** standard

#### Context
`uncollected_reason` refuses a run with no `Ran N tests` line, `Ran 0 tests`, or an all-`_FailedTest`
run. A mutation that shrinks the collected set without erroring — deleting a test method, narrowing
a discovery pattern — leaves `ran > 0`, zero stand-ins and an empty reddened difference, so the
verdict is `green-control` and exit 0. `ran=ran_count(run.output)` records the probed run only; the
baseline's count is computed and thrown away, so 314 → 12 is invisible. This falsifies the module's
own claim that a green result means the assertion really did not move, and re-admits the vacuous
probe class `payload-inert` exists to refuse.

#### What to do
1. Carry the baseline's `reported_test_count` into `measure` and compare it against the probed run's.
2. A probed count below the baseline's is a collection loss, not a measurement — refuse it with a
   named reason in the same family as the existing `baseline-uncollected`/`probed-uncollected`
   wording, or at minimum fail a `green_control` on it.
3. Record both counts in `Result` and print `ran=<probed>/<baseline>` in `report`, so the drop is
   visible in the evidence table rather than invisible.

#### Scope
- Files: `tools/probe_runner.py`, `tests/test_probe_runner.py`

#### Definition of Done
- [ ] A probe whose payload deletes a test method is refused, not reported `green-control`
- [ ] The evidence table prints both counts
- [ ] A legitimate probe that reddens tests without changing the collected count still reports `match`
- [ ] `coverage report --include='tools/*' --fail-under=83` still passes

#### Edge cases
- A baseline whose count is unparseable (already `baseline-uncollected`); a probe that legitimately adds tests.

#### Dependencies
- Blocked by: none. Blocks: nothing.

---

### IMPL-15: Floor the two largest modules in every published copy of the gate block

**Source:** `docs/audits/code-review-report-v13.md#CR-03`
**Severity/Priority:** ⚠️ medium
**Workstream:** E — published gates and instruction files
**Reasoning tier:** standard

#### Context
The published gate declares exactly two coverage floors, and both `--include=` patterns exclude the
newest code by construction. `references/scratch_workspace.py` (1,737 statements, 79%) and
`references/review-cycle-phase-contract.py` (1,539, 85%) are measured but consumed by nothing —
3,276 of 4,522 statements. The least-covered module is the one that runs `git clean -ffdx` and
`worktree remove --force` against the operator's repository.

#### What to do
1. Add two `coverage report --include=… --fail-under=N` lines at the values measured **after** the
   workstream A–C cards land — re-measure, do not copy 79/85 from this guide.
2. Apply the identical text to all four copies: `CLAUDE.md`, `AGENTS.md`, `README.md`, and the CI job
   in `.github/workflows/tests.yml`. `test_quality_gate_blocks_agree` requires the first three
   byte-identical and `test_ci_runs_the_coverage_commands_the_docs_publish` ties the fourth to them.
3. This is a ratchet, not a coverage-writing mandate. Do not raise the floor above the measured
   value.

#### Scope
- Files: `CLAUDE.md`, `AGENTS.md`, `README.md`, `.github/workflows/tests.yml`

#### Definition of Done
- [ ] Both new floor lines are present and identical in all four places
- [ ] Both commands pass at the recorded values
- [ ] `test_quality_gate_blocks_agree` and `test_ci_runs_the_coverage_commands_the_docs_publish` pass

#### Dependencies
- Blocked by: IMPL-04, IMPL-07, IMPL-08, IMPL-12 (their tests move the measured values). Blocks: nothing.

---

### IMPL-16: Open every `references/` module to the strict type gate

**Source:** `docs/audits/code-review-report-v13.md#CR-04`
**Severity/Priority:** ⚠️ medium
**Workstream:** E — published gates and instruction files
**Reasoning tier:** economy

#### Context
`[tool.mypy] files = ["tools", "references/finding_guard.py"]` with `strict = true` reports success
over 4 source files while the two largest modules — all the ctypes/subprocess/Git and filesystem
code — are never opened, and mypy's follow-imports does not reach them. Both pass `--strict` today
when checked directly, so the gate is being declined at zero cost. Unlike `[tool.coverage.run]
source`, which a test pins, nothing pins this list.

#### What to do
1. Widen `files` to cover `references/` as well as `tools`. `references/review-cycle-phase-contract.py`
   has a hyphenated name that cannot be a module path — verify how mypy resolves it and, if the
   directory form does not reach it, add an explicit entry rather than leaving it out silently.
2. Pin the resulting list with a `tomllib`-parsed assertion beside
   `test_coverage_source_pins_tools_and_references`, so the next module added to `references/` cannot
   escape the same way.

#### Scope
- Files: `pyproject.toml`, `tests/test_lightweight_contract.py`

#### Definition of Done
- [ ] `python3 -m mypy` opens every `.py` under `references/` and `tools/` and exits 0
- [ ] A test fails if a `references/` module is dropped from the list
- [ ] No `# type: ignore` is added to make this pass — if a real error appears, fix it or report the card `blocked` with the exact error

#### Dependencies
- Blocked by: none. Blocks: nothing.

---

### IMPL-17: Remove the skill-payload facts CLAUDE.md's own tool contradicts

**Source:** `docs/audits/code-review-report-v13.md#CR-06`
**Severity/Priority:** ⚠️ medium
**Workstream:** E — published gates and instruction files
**Reasoning tier:** standard

#### Context
CLAUDE.md is injected as the binding instruction file for every session, and three of its
skill-payload statements are false against `tools/skill_payload_budget.py`. It records "one reviewed
exemption … `design-prototype/SKILL.md` (39,579 B)" where the tool records two entries and measures
43,714 B; `README.md:173` repeats the single-exemption claim; and the gotcha asserting
`vault-review/SKILL.md` "sits at 29,947 B … with no `TARGET_EXEMPTIONS` entry, so the next editorial
line in that file fails outright" is false in both halves. An agent that trusts the last one will
decline a legal edit. CLAUDE.md's own context-budget gotcha already resolved this class the right
way: "no byte figure is inlined here any more".

#### What to do
1. Delete the numeric restatements in `CLAUDE.md` and `README.md` and name
   `tools/skill_payload_budget.py` as the source of the numbers instead of mirroring a fourth copy.
2. Remove the `vault-review` gotcha outright — its stated condition is no longer true.
3. Check `outcome-review/SKILL.md` for the same stale present-tense figure and correct it there too;
   the illustrative template rows may stay.
4. Optionally, extend an existing contract test to assert that any `NN,NNN B` figure attributed to a
   skill in `CLAUDE.md` or a `SKILL.md` equals the live measurement, so the next drift is a red
   suite instead of a wrong instruction.

#### Scope
- Files: `CLAUDE.md`, `README.md`, `outcome-review/SKILL.md`

#### Definition of Done
- [ ] `grep -c '39,579 B\|29,947 B' CLAUDE.md` returns 0
- [ ] No statement in `CLAUDE.md` or `README.md` about exemption count or bytes contradicts `python3 tools/skill_payload_budget.py`
- [ ] `python3 tools/skill_payload_budget.py` and `tests/test_skill_behaviour.py` pass

#### Edge cases
`outcome-review/SKILL.md` is on a mandatory invocation path; re-measure its family headroom before
adding text. Removing text is always safe.

#### Dependencies
- Blocked by: none. Blocks: nothing. (Shares files with IMPL-15 — same workstream, sequential.)

---

### IMPL-18: Guard `finish_outcome` against a terminal machine

**Source:** `docs/audits/latest-changes-review-20260816-2146.md#LCR-02`
**Severity/Priority:** ❌ critical
**Workstream:** F — delivery phase contract
**Reasoning tier:** standard

#### Context
Every other public transition on `DeliveryPhaseMachine` refuses once the machine is terminal —
`record_iteration` opens with `if self.phase in {Phase.BLOCKED, Phase.SUCCESS}: raise
TransitionViolation(...)`, and the eleven other transitions are phase-gated. `finish_outcome` checks
only whether an outcome is running. Because `stop()` sets `Phase.BLOCKED` but leaves
`outcomes.current_source` set, an outcome already begun can be finished on a blocked machine, and an
emitted `EFF` ref then sets `Phase.EFFECT_PLAN`, overwriting the terminal phase. The run continues
to `declare_success`, which rejects only `Phase.BLOCKED` and by then sees `EFFECT_PLAN`. A fired
terminator is laundered into success, which makes every report the loop produces untrustworthy.

#### What to do
1. Add the same terminal guard the other transitions carry as the **first** statement of
   `finish_outcome`.
2. Harden defensively: make `declare_success` refuse whenever `self.terminal_reason is not None`, so
   no future path that mutates `phase` can launder a fired terminator.
3. There is no assertion for terminal re-entry anywhere in the contract suite — add one, and make it
   cover both halves.

#### Scope
- Files: `references/review-cycle-phase-contract.py`, `tests/test_review_cycle_phase_contract.py`

#### Definition of Done
- [ ] `finish_outcome` on a `BLOCKED` or `SUCCESS` machine raises `TransitionViolation`
- [ ] `declare_success` refuses when `terminal_reason` is set, whatever `phase` says
- [ ] A test reproduces the stall → `finish_outcome` → `EFFECT_PLAN` → `declare_success` path and asserts it is now impossible
- [ ] The existing contract suite passes unchanged

#### Edge cases
- An outcome legitimately running on a non-terminal machine must still finish normally.

#### Dependencies
- Blocked by: none. Blocks: nothing.

---

### IMPL-19: Give the direct-origin replan arm the precondition its siblings enforce

**Source:** `docs/audits/latest-changes-review-20260816-2146.md#LCR-03`
**Severity/Priority:** ❌ critical
**Workstream:** F — delivery phase contract
**Reasoning tier:** high

#### Context
`accept_target_iv_guide` initialises `next_target_open_refs = self.pointers.target_open_refs`, and
the direct-origin arm overwrites it with exactly `{direct_current_iv, origin_op}` before
`_reset_for_replanned_guide` writes it to both `target_open_refs` and `target_subset`. Unlike its two
sibling arms it never checks what was there beforehand: the direct-only arm raises `ScopeViolation`
unless `target_open_refs == target_ivs`, and the re-carried arm raises unless it is exactly the
four- or five-ref lineage. Worse, the direct-only arm's error text advertises the direct-origin route
as the retention mechanism — and that route retains one ref and discards the rest. A planned,
still-open OP silently leaves the target subset and the run then declares success.

#### What to do
1. Add the sibling precondition before the reset: require `self.pointers.target_open_refs` to equal
   the exact direct-origin ref set, so anything else must go through the carried route (which keeps
   `next_target_open_refs` unchanged) or be explicitly re-declared.
2. Cover it with a test that reaches the arm with a second still-open target OP and asserts the
   `ScopeViolation`.
3. Consider an invariant assertion that a replan never shrinks `target_open_refs` except through an
   arm that explicitly declares it — but do not weaken either sibling arm to get there.

#### Scope
- Files: `references/review-cycle-phase-contract.py`, `tests/test_review_cycle_phase_contract.py`

#### Definition of Done
- [ ] A direct-origin replan with an unrelated still-open target OP raises `ScopeViolation`
- [ ] A direct-origin replan whose IV and origin OP are the only open target refs still succeeds
- [ ] The carried and re-carried arms are unchanged and their tests still pass
- [ ] A test fails if the precondition is removed

#### Edge cases
- A direct-origin replan where the origin OP is already closed; a lineage with two IVs.

#### Dependencies
- Blocked by: IMPL-18 (same file; run after it). Blocks: nothing.

---

## New Patterns This Guide Introduces

| Pattern | Created by | Location | Used by |
|---------|-----------|----------|---------|
| Child-local single-binary shim directory for the probe child's `PATH` | IMPL-05 | `references/scratch_workspace.py` | IMPL-05 |
| Second CommonMark instance with `inline` disabled, pinned by corpus equivalence | IMPL-04 | `references/finding_guard.py` | IMPL-04 |
| Named, rationale-carrying subprocess bounds in the managed-probe module | IMPL-08 | `references/scratch_workspace.py` | IMPL-07, IMPL-08, IMPL-12 |

## Execution plan

Runtime and workspace mode: resolved at execution time per `references/runtime-execution.md`.
Guide execution waves are composed by tier and start profile — one combination per wave, cheapest
first — then split by file ownership inside each wave. All waves remain inside this guide's initial
`/start-impl` attempt; no wave alone consumes or increments `delivery_round`. That attempt's fresh
verify completes one round; a dirty exact repair starts the next one, while outcome consumes none.
Each agent below owns exactly the files listed for it; no path is owned by two agents, and no agent
line carries a tier range.

### Guide execution wave 1 — `economy` (parallel)
- **Agent 1 — Workstream A: lossless guard** — IMPL-03 — files: `references/finding_guard.py`, `tests/test_finding_guard.py` — complexity: S — reasoning: economy
- **Agent 2 — Workstream E: type gate** — IMPL-16 — files: `pyproject.toml`, `tests/test_lightweight_contract.py` — complexity: S — reasoning: economy

### Guide execution wave 2 — `standard` (parallel; after wave 1)
- **Agent 3 — Workstream A: lossless guard** — IMPL-01, IMPL-02 — files: `references/finding_guard.py`, `tests/test_finding_guard.py`, `tests/test_foreign_repo_gate.py` — complexity: M — reasoning: standard
- **Agent 4 — Workstream B: probe workspace (bounded fixes)** — IMPL-06, IMPL-09, IMPL-10, IMPL-11 — requires: isolated workspace — files: `references/scratch_workspace.py`, `tests/test_scratch_workspace_contract.py` — complexity: M — reasoning: standard
- **Agent 5 — Workstream C: probe runner** — IMPL-14 — files: `tools/probe_runner.py`, `tests/test_probe_runner.py` — complexity: M — reasoning: standard
- **Agent 6 — Workstream D: probe host documentation** — IMPL-13 — files: `references/review-lifecycle.md`, `start-impl/SKILL.md`, `impl-verify/SKILL.md`, `tests/test_managed_probe_entrypoint_contract.py`, `tests/fixtures/skill-behaviour/context-budget.json` — complexity: S — reasoning: standard
- **Agent 7 — Workstream E: instruction files** — IMPL-17 — files: `CLAUDE.md`, `README.md`, `outcome-review/SKILL.md` — complexity: S — reasoning: standard
- **Agent 8 — Workstream F: delivery phase contract** — IMPL-18 — files: `references/review-cycle-phase-contract.py`, `tests/test_review_cycle_phase_contract.py` — complexity: S — reasoning: standard

### Guide execution wave 3 — `high` (parallel; after wave 2)
- **Agent 9 — Workstream A: parser cost** — IMPL-04 — files: `references/finding_guard.py`, `tests/test_finding_guard.py` — complexity: M — reasoning: high
- **Agent 10 — Workstream B: probe workspace (boundary and estimator)** — IMPL-05, IMPL-07, IMPL-08, IMPL-12 — requires: isolated workspace — files: `references/scratch_workspace.py`, `tests/test_scratch_workspace_contract.py` — complexity: L — reasoning: high
- **Agent 11 — Workstream F: delivery phase contract** — IMPL-19 — files: `references/review-cycle-phase-contract.py`, `tests/test_review_cycle_phase_contract.py` — complexity: M — reasoning: high

### Guide execution wave 4 — `standard` (sequential; after wave 3)
- **Agent 12 — Workstream E: coverage ratchet** — IMPL-15 — files: `CLAUDE.md`, `AGENTS.md`, `README.md`, `.github/workflows/tests.yml` — complexity: S — reasoning: standard — must re-measure after waves 1–3

### Guide execution wave 5 (sequential) — Integration
- Full Python suite **and** the full Node block. An agent that runs only its own language's gates
  misses what it broke: the two suites read each other's files, and this has cost a whole extra
  integration pass in this repository before.
- Full quality-gate block, `finding_guard.py check`, staged-report re-run.

| Guide execution wave | Agents | Cards | Complexity | Reasoning | Start profile | Dependencies |
|-------|--------|-------|------------|-----------|---------------|--------------|
| 1 | 2 | 2 | S | economy | default | none |
| 2 | 6 | 10 | M | standard | default | wave 1 |
| 3 | 3 | 6 | L | high | default | wave 2 |
| 4 | 1 | 1 | S | standard | default | wave 3 |
| 5 | 1 sequential | integration | M | high | default | wave 4 |

Every wave is single-tier; no mixed bundle is kept, so no boundary-cost line is owed.

## Handoff
- Source: `docs/audits/merged-review-v3.md`
- Scope: `docs/audits/latest-changes-review-20260816-2146.md#LCR-01`, `docs/audits/latest-changes-review-20260816-2146.md#LCR-02`, `docs/audits/latest-changes-review-20260816-2146.md#LCR-03`, `docs/audits/latest-changes-review-20260816-2146.md#LCR-04`, `docs/audits/latest-changes-review-20260816-2146.md#LCR-05`, `docs/audits/latest-changes-review-20260816-2146.md#LCR-06`, `docs/audits/latest-changes-review-20260816-2146.md#LCR-07`, `docs/audits/latest-changes-review-20260816-2146.md#LCR-08`, `docs/audits/latest-changes-review-20260816-2146.md#LCR-09`, `docs/audits/latest-changes-review-20260816-2146.md#LCR-10`, `docs/audits/latest-changes-review-20260816-2146.md#LCR-11`, `docs/audits/latest-changes-review-20260816-2146.md#LCR-12`, `docs/audits/code-review-report-v13.md#CR-01`, `docs/audits/code-review-report-v13.md#CR-02`, `docs/audits/code-review-report-v13.md#CR-03`, `docs/audits/code-review-report-v13.md#CR-04`, `docs/audits/code-review-report-v13.md#CR-06`, `docs/audits/code-review-report-v13.md#CR-08`, `docs/audits/code-review-report-v13.md#CR-09`
- State: `planned`
- Evidence: `bdd2892` — sources and projection committed
- Next: `/start-impl docs/impl-guides/merged-review-v3-impl-guide-20260816-2154.md`
