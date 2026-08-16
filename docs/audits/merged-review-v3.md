# Merged Review v3

## Metadata

- **Toolkit version:** 8.1.1
- Sources (ordered):
  1. `docs/audits/latest-changes-review-20260816-2146.md` — audited ref `d32ee93b78d50b11ef54f221be9556eacc5c55f5`
  2. `docs/audits/code-review-report-v13.md` — audited ref `d32ee93b78d50b11ef54f221be9556eacc5c55f5`
- Native finding types present: `LCR`, `CR`
- Types not included: `PR`, `UX`, `CONV`, `LEG`, `VAULT`, `OP`, `IV`, `EFF`
- Coverage caveats: the three-day review is scoped to `4e07879~1..HEAD` and reviews areas 1, 4–8,
  11, 14–17 only; it did not re-review the `design-prototype` Node subtree. The full audit rated all
  24 areas but reports Node measurements taken under Node 26, so `npm run test:coverage` is
  recorded as fail-closed rather than measured. Neither source re-audited the `brain-memory`
  bootstrap or the prototype publishing templates.

## Summary

Twenty-nine active findings across two same-commit sources. One target-repository code-execution
path on the toolkit's most-run command, five permanent-wedge or terminator-laundering defects in the
last three days' work, and a cluster of enforcement gaps where the gate surface has not kept up with
the two largest modules. The measured good news carries forward unchanged: managed-probe disk
accounting, cleanup and owner isolation were measured directly and are sound.

## Legal stop-lines

None. Neither source is a legal review and no row asserts regulatory exposure.

## Finding projection

| Source finding | Native type | Area | Severity | Location | Problem/evidence | Recommendation |
|---|---|---|---|---|---|---|
| `docs/audits/code-review-report-v13.md#CR-01` | `[CR]` | 5. Security | ❌ crit. | `references/finding_guard.py:1312` | `_git` runs with the target repository's configuration live; a configured `core.fsmonitor` program executes while the guard prints `ok` and exits 0. Reproduced: marker executed. | Prepend `-c core.fsmonitor=false` to every `_git` invocation, matching `_HOST_GIT_CONFIG`; add the hostile-configuration case to `tests/test_foreign_repo_gate.py`. |
| `docs/audits/latest-changes-review-20260816-2146.md#LCR-01` | `[LCR]` | 5. Security | ❌ crit. | `references/scratch_workspace.py:3075` | The child `PATH` prepend shadows the operator's `python3` with the developer toolchain's 3.9.6 while inheriting a foreign `PYTHONPATH`; every documented `python3 -m unittest` probe is refused `baseline-uncollected`. Measured both ways. | Prepend a child-local directory containing only a `git` symlink, leaving interpreter resolution untouched. |
| `docs/audits/latest-changes-review-20260816-2146.md#LCR-02` | `[LCR]` | 15. Data Integrity | ❌ crit. | `references/review-cycle-phase-contract.py:3105` | `finish_outcome` has no terminal-phase guard; a `BLOCKED` machine resumes through `EFFECT_PLAN` and reaches `declare_success` with `terminal_reason` still `stall`. | Add the terminal guard the other transitions carry; make `declare_success` refuse when `terminal_reason is not None`. |
| `docs/audits/latest-changes-review-20260816-2146.md#LCR-03` | `[LCR]` | 15. Data Integrity | ❌ crit. | `references/review-cycle-phase-contract.py:2740` | The direct-origin replan arm resets `target_open_refs` to two refs without the precondition both sibling arms enforce; a still-open planned OP silently leaves the target subset and the run declares success. | Require `target_open_refs == exact_direct_origin_refs` before the reset; cover with a test reaching the arm with a second open OP. |
| `docs/audits/latest-changes-review-20260816-2146.md#LCR-04` | `[LCR]` | 14. Concurrency | ❌ crit. | `references/scratch_workspace.py:1213` | A stale lease whose checkout directory is missing is preserved forever and then refuses every future allocation for that repository, with no documented repair. | When the sole issue is a missing path and the lease is provably stale, unlock and remove that exact registry id. |
| `docs/audits/latest-changes-review-20260816-2146.md#LCR-05` | `[LCR]` | 8. Defensive | ❌ crit. | `references/scratch_workspace.py:1107` | `clean -ffdx` runs and raises before `unlock`/`remove --force`; one unwritable child directory permanently wedges probes for the whole repository. | Restore owner write bits on the validated checkout first, and on failure still attempt unlock + forced removal with the existing re-proof. |
| `docs/audits/code-review-report-v13.md#CR-02` | `[CR]` | 15. Data Integrity | ⚠️ med. | `references/finding_guard.py:79` | `HANDOFF_ITEM` accepts only `-`; a `*` or `+` Handoff drops the whole report from the graph and `check` exits 0. Measured across all three markers. | Widen to `^[-*+]`; add a test asserting a `*` Handoff activates. |
| `docs/audits/latest-changes-review-20260816-2146.md#LCR-06` | `[LCR]` | 8. Defensive | ⚠️ med. | `references/scratch_workspace.py:541`, `:568`, `:685`, `:3453` | No subprocess in the module carries a timeout and the registry lock is a bare blocking `flock(LOCK_EX)`; one stuck git hangs every owner of the repository. | Bound the git calls, acquire the lock with a bounded `LOCK_NB` retry failing closed, and plumb a timeout from `run-probes`. |
| `docs/audits/latest-changes-review-20260816-2146.md#LCR-07` | `[LCR]` | 14. Concurrency | ⚠️ med. | `references/scratch_workspace.py:2468`, `:1255` | Admission walks live peer worktrees and escalates any `lstat` error to a hard refusal, so normal peer activity refuses unrelated owners. Measured 4 of 6. | Treat `FileNotFoundError` as a benign concurrent delete; reserve refusal for permission/IO failures on the owner's own root. |
| `docs/audits/latest-changes-review-20260816-2146.md#LCR-08` | `[LCR]` | 15. Data Integrity | ⚠️ med. | `references/scratch_workspace.py:2870` | The post-allocation guard compares a root-wide delta against this owner's estimate, so a peer's writes tear down a valid checkout under a false refusal name. | Measure this owner's own path; keep root-wide totals only for the two genuinely global checks. |
| `docs/audits/latest-changes-review-20260816-2146.md#LCR-09` | `[LCR]` | 7. Errors | ⚠️ med. | `references/scratch_workspace.py:2904`, `:2930` | `SIGINT` during allocation escapes the `except Exception` cleanup and leaks the checkout, contradicting the documented release-on-SIGINT contract. | Widen to `except BaseException:` and assign `self._path` as soon as `worktree add` is verified. |
| `docs/audits/latest-changes-review-20260816-2146.md#LCR-10` | `[LCR]` | 10. Configuration | ⚠️ med. | `references/scratch_workspace.py:2369`, `:2271` | Thirteen hard refusals on the only path to allocation block ordinary production repositories (`* text=auto`, LFS, submodules); a shared `core.sparseCheckout` is read by nothing and silently truncates the checkout. | Bound what only changes materialized size, skip submodule entries, read `core.sparseCheckout`, and state every precondition where the command is given. |
| `docs/audits/latest-changes-review-20260816-2146.md#LCR-11` | `[LCR]` | 11. DevOps | ⚠️ med. | `references/scratch_workspace.py:134`, `tests/test_managed_probe_entrypoint_contract.py:1129` | The sole mandated probe entry point is macOS-only and says so nowhere an operator reads; its entrypoint suite has no platform guard, so 8 of 27 tests fail on `ubuntu-latest`. | Document the boundary in the lifecycle reference and both skills; add the `skipUnless` the sibling suite already has. |
| `docs/audits/latest-changes-review-20260816-2146.md#LCR-12` | `[LCR]` | 4. Tests | ⚠️ med. | `tools/probe_runner.py:1048` | A mutation that shrinks the collected set without erroring yields `green-control` and exit 0; the baseline's count is computed and discarded. | Carry the baseline count into `measure`, refuse a lower probed count, and print `ran=<probed>/<baseline>`. |
| `docs/audits/code-review-report-v13.md#CR-03` | `[CR]` | 17. Quality Feedback Loop | ⚠️ med. | `CLAUDE.md:220` | 3,276 of 4,522 measured statements carry no coverage floor; the least-covered module (79%) is the one running destructive Git verbs against the operator's repository. | Add two floor lines at today's measured values to all four mirrored copies. |
| `docs/audits/code-review-report-v13.md#CR-04` | `[CR]` | 17. Quality Feedback Loop | ⚠️ med. | `pyproject.toml:66` | Strict mypy opens 4 of 6 modules; the two largest — all the Git and filesystem code — are excluded and pass `--strict` today for free. | Widen `files` to `["tools", "references"]` and pin the list with a parsed assertion. |
| `docs/audits/code-review-report-v13.md#CR-05` | `[CR]` | 11. DevOps | ⚠️ med. | `.github/workflows/tests.yml:17` | All 28 recorded Actions runs failed in 0 s creating zero jobs; the workflow has never executed. Needs an account-level act (`gh auth refresh`, billing) outside card scope. | Operator decision: resolve the account-level cause, then re-derive the root cause in CLAUDE.md instead of inheriting the billing explanation. |
| `docs/audits/code-review-report-v13.md#CR-06` | `[CR]` | 18. Prompt Quality | ⚠️ med. | `CLAUDE.md:253`, `:464`, `README.md:173` | The binding instruction file publishes three skill-payload facts the tool contradicts, one of which will make an agent decline a legal edit. | Delete the numeric restatements, point at the tool, and remove the false gotcha. |
| `docs/audits/latest-changes-review-20260816-2146.md#LCR-13` | `[LCR]` | 11. DevOps | 💡 low | `references/scratch_workspace.py:631`, `:1334` | The wave-global `--assert-clean` gate is scoped to the calling process's `TMPDIR` and reports clean while a live worktree exists under another. | Make the repository's registry the audit subject and echo the resolved managed root in the `run-probes` JSON. |
| `docs/audits/latest-changes-review-20260816-2146.md#LCR-14` | `[LCR]` | 15. Data Integrity | 💡 low | `tools/probe_runner.py:954`, `:964`, `:985`, `:997` | Four refusals return from inside the mutation window asserting a tree state they never measured; on the direct route that tree is the operator's own. | Route every in-window exit through one helper that closes the window and runs `matches_snapshot`. |
| `docs/audits/latest-changes-review-20260816-2146.md#LCR-15` | `[LCR]` | 16. Bloat | 💡 low | `references/scratch_workspace.py:2761`, `:2660` | Per-worktree Git administration bytes are outside every estimate, limit, audit total and free-space device. | Add an index-sized term, measure the admin directory, and read free space for both filesystems. |
| `docs/audits/latest-changes-review-20260816-2146.md#LCR-16` | `[LCR]` | 9. Readability | 💡 low | `start-impl/SKILL.md:250`, `impl-verify/SKILL.md:44` | Uncommitted work reaches the checkout only through per-file `--overlay` leaves, and no skill says so; the first failure names the absent payload instead. | State the rule where the command is given and derive the list from the round's diff. |
| `docs/audits/latest-changes-review-20260816-2146.md#LCR-17` | `[LCR]` | 4. Tests | 💡 low | `references/scratch_workspace.py:2626` | The signal handler's body is unmeasured — deleting its `close()` leaves all 49 probe tests green. | Drive the handler without a context manager so the assertion can tell handler cleanup from `__exit__`. |
| `docs/audits/latest-changes-review-20260816-2146.md#LCR-18` | `[LCR]` | 4. Tests | 💡 low | `tests/test_managed_probe_entrypoint_contract.py:164` | The `run-probes` CLI is exercised only through real subprocesses, so it reads as dead code — the documented `probe_runner` lesson was not applied. | Add the in-process harness `run_guard_in_process` already models and size the floor against the corrected number. |
| `docs/audits/code-review-report-v13.md#CR-07` | `[CR]` | 11. DevOps | 💡 low | `.github/workflows/tests.yml:132` | The two Firestore Rules access-control suites live only in the dead CI job and appear in none of the three published gate blocks. | Add both to the mirrored block with their JDK precondition and widen the guard to derive its subject set from every `run:` step. |
| `docs/audits/code-review-report-v13.md#CR-08` | `[CR]` | 6. Performance | 💡 low | `references/finding_guard.py:281` | The guard runs full CommonMark inline tokenization it never reads: 21.63 s → 10.57 s with it disabled, byte-identical output over 540 artifacts. | Add a second CommonMark instance with the `inline` core rule disabled for `_read_markdown`, pinned by a corpus-equivalence test. |
| `docs/audits/code-review-report-v13.md#CR-09` | `[CR]` | 7. Errors | 💡 low | `references/finding_guard.py:1311` | A missing `git` binary escapes `_git`'s documented error channel as a raw traceback. | Catch `OSError` beside `TimeoutExpired` and return the same `str` channel. |
| `docs/audits/code-review-report-v13.md#CR-10` | `[CR]` | 9. Readability | 💡 low | `tests/test_prototype_delivery_handoff_contract.py:481` | Node 22 is pinned through a Homebrew path that does not exist, so the test ran under v26 and passed by luck; it also asserts the literal `# pass 15`. | Read `node --version` and fail or skip explicitly; replace the literal count with `# fail 0` plus a non-zero pass count. |
| `docs/audits/code-review-report-v13.md#CR-11` | `[CR]` | 1. Code Quality | 💡 low | `references/scratch_workspace.py:876`, `tools/probe_runner.py:342` | Two dead functions; one advertises a recovery safety rationale nothing implements. | Delete both; move the repository check into the inline counting if that is the intended behaviour. |

## Quick wins

1. `CR-01` — one added argument, precedent already in the tree.
2. `CR-02` — one character in a regex, inert on the committed corpus.
3. `CR-04` — one line in `pyproject.toml`, green today.
4. `CR-09` — one `except` clause, no call-site change.
5. `LCR-09` — one `except` clause plus one earlier assignment.

## Strategic recommendations

- Make `tests/test_foreign_repo_gate.py` the single home for "what a target repository may not do to
  us". `CR-01` exists because a mitigation landed on one module and not on the one facing third-party
  trees.
- Decide the host story for managed probes (`LCR-10`, `LCR-11`) before adding more probe surface:
  today the mandated route refuses on Linux and on the most common `.gitattributes` line in
  existence.
- Fix CI (`CR-05`) before adding gates to it (`CR-03`, `CR-07`); local execution is currently the
  only real gate.

## Invariants to protect

- Managed-probe disk accounting, exact-owner cleanup and duplicate-owner refusal, all measured
  directly at `d32ee93` and correct.
- `finding_guard`'s CommonMark authority: quoted regions come only from block tokens, with no
  second parser or fence grammar (`CR-08` must add an instance, never a scanner).
- The four-element termination contract and the five-round bound (`LCR-02`, `LCR-03` restore it
  rather than changing it).
- Derived contract guards: no literal counts over computed subject sets (`CR-10`).

## Merge notes

No disagreement between the two sources. They were produced from the same commit by independent
agent sets and overlap in three places, each retained as a distinct row because the root causes
differ: `CR-03` (no floor exists) versus `LCR-18` (the measurement itself understates); `CR-04`
(gate scope) versus `LCR-11` (host portability of the code the gate would cover); `CR-05` (CI never
runs) versus `LCR-11` (the suite would also fail if it did). `CR-05` is the only row whose
remediation is an operator act rather than a code change.

## Projection boundary

- Lifecycle role: presentation only; never a root or effect source; legal only as the initial entry
  projection/work source.
- Delivery provenance: retain the ordered original report paths and native refs in the downstream
  guide — `docs/audits/latest-changes-review-20260816-2146.md` then
  `docs/audits/code-review-report-v13.md`.
- Outcome provenance: only an original report, then its newest emitted effect report, may be
  measured.

## Handoff

- Source: `docs/audits/latest-changes-review-20260816-2146.md`, `docs/audits/code-review-report-v13.md`
- Scope: `docs/audits/latest-changes-review-20260816-2146.md#LCR-01`, `docs/audits/latest-changes-review-20260816-2146.md#LCR-02`, `docs/audits/latest-changes-review-20260816-2146.md#LCR-03`, `docs/audits/latest-changes-review-20260816-2146.md#LCR-04`, `docs/audits/latest-changes-review-20260816-2146.md#LCR-05`, `docs/audits/latest-changes-review-20260816-2146.md#LCR-06`, `docs/audits/latest-changes-review-20260816-2146.md#LCR-07`, `docs/audits/latest-changes-review-20260816-2146.md#LCR-08`, `docs/audits/latest-changes-review-20260816-2146.md#LCR-09`, `docs/audits/latest-changes-review-20260816-2146.md#LCR-10`, `docs/audits/latest-changes-review-20260816-2146.md#LCR-11`, `docs/audits/latest-changes-review-20260816-2146.md#LCR-12`, `docs/audits/latest-changes-review-20260816-2146.md#LCR-13`, `docs/audits/latest-changes-review-20260816-2146.md#LCR-14`, `docs/audits/latest-changes-review-20260816-2146.md#LCR-15`, `docs/audits/latest-changes-review-20260816-2146.md#LCR-16`, `docs/audits/latest-changes-review-20260816-2146.md#LCR-17`, `docs/audits/latest-changes-review-20260816-2146.md#LCR-18`, `docs/audits/code-review-report-v13.md#CR-01`, `docs/audits/code-review-report-v13.md#CR-02`, `docs/audits/code-review-report-v13.md#CR-03`, `docs/audits/code-review-report-v13.md#CR-04`, `docs/audits/code-review-report-v13.md#CR-05`, `docs/audits/code-review-report-v13.md#CR-06`, `docs/audits/code-review-report-v13.md#CR-07`, `docs/audits/code-review-report-v13.md#CR-08`, `docs/audits/code-review-report-v13.md#CR-09`, `docs/audits/code-review-report-v13.md#CR-10`, `docs/audits/code-review-report-v13.md#CR-11`
- State: `reviewed`
- Evidence: `7c1f8d68` — both sources committed at audited ref `d32ee93b78d50b11ef54f221be9556eacc5c55f5`
- Next: `/impl-guide docs/audits/merged-review-v3.md medium --goal`
