# Managed Mutation-Probe Worktrees

Shared reference for `start-impl`, `impl-verify`, and `review-cycle` — the three skills that can
reach the probe entry point. Cited conditionally, so its bytes stay off the other 18 skills'
mandatory invocation path. Moved verbatim from `references/review-lifecycle.md`
(`## Managed mutation-probe worktrees`) by `docs/audits/pragmatic-review-report-v2.md#CR-02`.

## Managed mutation-probe worktrees

A mutation probe has one sole generic entry point:

```text
python3 <resolved-toolkit>/references/scratch_workspace.py run-probes --repo <target-repository> --ref <exact-40-character-commit-sha> --owner <worker|integrator|verifier>:<identity> --spec <source-relative-spec-path> [--spec <path> ...] [--overlay <source-relative-path> ...] --max-live-owners <positive-integer> --max-managed-bytes <positive-integer> --min-free-bytes <positive-integer> --json
```

Resolve `<resolved-toolkit>` from the real path of the active installed skill, independently of
the target repository and current working directory. `--repo` names that target; specs and overlays
are validated target-repository-relative paths. Callers never construct the workspace, open its
low-level context, execute the child runner directly, or own a probe subprocess.

Before a protected owner turn, the host calls `ProtectedWorkspace.capacity_readiness(limits,
dependency_overlays=())`. It measures the pinned checkout estimate, includes declared dependency
overlay bytes, and checks free space for `max_live_owners × estimate + min_free_bytes`. An
insufficient reserve refuses with `PROTECTED_CAPACITY_UNAVAILABLE`, naming the shortfall and the
additional free bytes required. An admitted result returns `estimate_bytes` and `free_bytes`.
The workspace pins capacity limits to `max_live_owners=1`, `max_managed_bytes=1,000,000,000`, and
`min_free_bytes=100,000,000` by default. The host may pin another set when it creates the
workspace; each model `run-probes` and `run-measurement` call must use that exact set.

A declared dependency-directory overlay is copied in full into the managed checkout and counted in
full before allocation. Its relative symlinks are copied only when their targets stay inside that
directory. Services required by a declared script probe are started and stopped by the orchestrator
outside the managed child; a detached service started by the script is outside the cleanup contract.

For a protected Codex verifier, the generated dispatch supplies the closed
`plumbrule_workspace` tool. Its `run-probes` action invokes this same managed helper
on the host with the admitted source, exact base and fresh verifier owner pinned by
the launcher. This is the supported bridge across Codex's globally read-only shell:
the model never receives source or shared Git write access, and the helper's child
still runs inside its own native boundary. Do not nest `sandbox-exec`, add a writable
source root or ask the operator to reconstruct the tool protocol. The host preserves
raw probe/cleanup evidence exclusively outside source; the model can only save a
separate report draft there. Admission evidence remains host-generated. Pre-dispatch
readiness exercises actual Codex write denials and the required host Git, process,
publication and managed-child capabilities; a missing capability refuses dispatch.
The verifier authors independent probe specifications with `spec_documents`, a mapping
of new source-relative paths to complete JSON text. The ordinary CLI exposes the same
mechanism as `--generated-specs <JSON-mapping-file>` alongside each declared `--spec`.
Generated paths cannot replace existing or pinned source paths; their exact bytes and
digests are recorded in the helper's evidence, capacity-measured, validated by the existing
probe validators and materialized only inside the managed checkout.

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
- Hard-link publication is supported inside the managed checkout, including its remapped temporary
  directory. The native profile permits a link source only inside that root and checks destination
  writes independently; the checkout's `.git` pointer remains protected. Links to or from the source
  repository, shared Git administration or other outside paths remain refused, including through
  symlinks. File cloning is still denied. The pre-allocation capability probe performs an actual
  contained hard link: `environment-hard-link-capability` means the environment could not establish
  that operation, no product test ran, and no product PASS/FAIL can be inferred. This qualifies the
  native sandbox operation, not every filesystem or fixture. Keep any test-specific unsupported
  storage/path refusal distinct from an application assertion failure, and retain the test's own
  baseline and mutation evidence. Do not repeat a refusal outside the runner to bypass containment.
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

## Ordinary protected measurements

For a protected Codex verifier, the generated `plumbrule_workspace` tool also offers
`action: run-measurement` after admission; a native Claude protected verifier has no
such tool and measures as `full-measurements.md` →
`## Fresh measurements from a protected verifier` states. Use `kind: reading`,
`acceptance`, or `gate` and `command` as the
exact ordinary argv; supply positive `max_live_owners`, `max_managed_bytes`,
`min_free_bytes`, `timeout` (seconds) and `max_output_bytes`. It uses the same
leased native boundary without probe specs or overlays, pins the admitted base
and native verifier identity. With no `capabilities` field, temporary files,
cache and build output stay in the disposable checkout, preserving the default
route. An ordinary measurement may explicitly request
`external-temporary-storage`; the Git lease then owns one deterministic sibling
temp directory under the managed root. The helper rejects symlinked or
Git-contained placement before the child starts, includes the complete resource
in capacity admission and audit, records its device/inode in that same Git lease,
and removes only that exact directory on normal teardown, rollback, and stale
recovery. A path collision stays foreign. A probe whose subject builds Git
repositories under the temporary root may request it too, with `run-probes
--capability external-temporary-storage`; capacity, audit and teardown follow
exactly as for ordinary measurements. Build
output may be untracked in the checkout; a change to tracked inputs or HEAD
invalidates the measurement.

`process-inspection` adds only the literal `/bin/ps` process-exec rule with
`(with no-sandbox)`, needed by the root-owned setuid system binary. The measured
caller and other executables retain the native filesystem profile. Evidence
records the requested capabilities, dynamic profile digest, exact ps rule,
placement proof and owner-resource closeout.

The host exclusively retains `protected-measurement-v1` evidence with the native
command, output and exit status, capacity admission, snapshot integrity and exact
owner closeout. Failure, timeout or the output bound remains visible; none is a
product PASS. Cleanup applies on success, failure and catchable signals. Capacity
limits govern allocation admission, not a live disk quota. Commands must keep
their children in the foreground and the managed process group; detached services
are outside this cleanup contract. This route does not run arbitrary host commands
or write source/shared Git. See `full-measurements.md` for measurement ownership and
reuse: ordinary evidence does not become a reusable full-gate record or acquire
synthetic test counters.

## SwiftPM and Xcode probes

`run-probes` hands the installed runner its exact checkout, Git lease and admitted
temporary root through a private launch channel. The runner checks the inherited
native write restrictions before using this handoff. Each Swift command gets new
lease-local temporary and module-cache directories. The Darwin temp selector makes
Foundation fall back to the supplied temporary directory on toolchains that honor
it. Managed SwiftPM defaults to its native build system, which writes build output
and generated output maps under the scratch path without an Xcode build service.
The default scratch directory lasts for the whole command chain, so a build can
feed a later test. Baseline and mutation get separate default directories. An
explicit build-system selection is preserved. Xcode receives lease-local derived
data. Before a batch with Swift commands, the host primes the Darwin xcrun cache
for both macOS SDK path spellings using the probe's `HOME`, including the
`xcodebuild` lookup. The native boundary denies cache writes. An explicit
`xcrun --no-cache` still requests a refresh.
An observed denial blocks the phase even if the command exits successfully or
prints terminal XCTest cases. A missing SDK, unsupported UI harness or denied
tool write carries the actual diagnostic and next step in the affected phase.

`same-head-gate-before-verify` evidence can cover the full regression and quality gates
when the record proves those gates ran in full on the verifier's exact measured HEAD
and meets the reuse requirements in `full-measurements.md`. A falsifiability claim
requires evidence of the managed baseline, mutation, discrimination and byte-for-byte
restoration. If a capability or SDK prevents any of these measurements, identify it
and record the mutation measurement as blocked. A passing host suite cannot establish
the managed mutation result.
