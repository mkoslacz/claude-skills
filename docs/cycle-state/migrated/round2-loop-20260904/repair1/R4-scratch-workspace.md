# R4-scratch-workspace — repair round 1

- **Guide:** `docs/impl-guides/merged-review-v5-impl-guide-20260901-1818.md`
- **Verification repaired against:** `docs/impl-guides/merged-review-v5-impl-guide-20260901-1818-verify-report-20260903-2044.md`
- **Base commit:** `51ef0356816d40529305eb813971adf33ca52c94`
- **Result commit:** `5056e37953cb0521ecb4203f31810acad2069fe1` (`git cat-file -e` passes; `git status --porcelain` empty)
- **Host:** macOS Darwin 24.6.0, `git version 2.50.1 (Apple Git-155)`
- **Probe route:** `python3 tools/probe_runner.py --spec <spec> --root . --json --timeout 1800`, isolated worktree
  `/Users/botmateusz/workspaces/claude/claude-skills/.claude/worktrees/wf_9c42ab6d-952-4`, exit 0,
  `success: true`. Raw JSON:
  `/private/tmp/claude-501/-Users-botmateusz-workspaces-claude-claude-skills/27c61a6b-7bc5-4c5c-bc6a-07a2944d93a5/scratchpad/probe-result.json`

---

## IMPL-22 — Make the managed-probe lifecycle finding's own reading runnable

### Bullet that was unmet

DoD 3: *"Each of the three fails when the behaviour it names is mutated in
`references/scratch_workspace.py` — serial reuse forced to allocate afresh, teardown's removal call
skipped, recovery widened to an unlocked row — **demonstrated with `tools/probe_runner.py` and
recorded in the implementation report**."*

The verification measured the behaviour half met (its own probes A, B, C) and the **recording half
absent**: the implementation report's `## Probe results` table had zero rows and `## Card walk`
carried no row for `IMPL-22`. Every other bullet was `verified` and is untouched.

### What I changed

**No file changed.** The unmet conjunct was evidentiary, not behavioural: the three named test
methods exist, the verbatim `Read how` runs green, and the three mutations do redden. Editing the
tests would have re-opened `verified` bullets (DoD 2 and DoD 4 pin the method names and forbid
renaming or removing any existing method). What was owed was an executed, recorded probe — that is
what this note and the workstream report supply.

### Mutations applied and measured

Spec: one probe per DoD-named mutation, `target_path` `references/scratch_workspace.py`,
`command` = the three named tests as one `python3 -m unittest` invocation.

| Probe | Mutation (byte-exact) | Predicted | **Measured reddened set** | Verdict |
|---|---|---|---|---|
| `IMPL22-A-serial-reuse` | `        if self._path is None:\n            return self._allocate(paths)\n` → `        if True:\n            return self._allocate(paths)\n` (`prepare()`) | `['test_serial_probes_reuse_one_workspace']` | `['test_serial_probes_reuse_one_workspace']` | `match` |
| `IMPL22-B-teardown-removal-skipped` | the `_remove_registered_path(\n    self.identity, self.managed_root, path, self.lease.to_reason()\n)` call in `close()` → `pass` | `['test_all_catchable_exit_paths_remove_owned_workspace', 'test_serial_probes_reuse_one_workspace']` | `['test_all_catchable_exit_paths_remove_owned_workspace', 'test_serial_probes_reuse_one_workspace']` | `match` |
| `IMPL22-C-recovery-widened` | `            or _lease_state(lease) != "stale"\n` → `            or False\n` (`recover_stale_workspaces`) | `['test_next_run_reaps_only_stale_marked_workspaces']` | `['test_next_run_reaps_only_stale_marked_workspaces']` | `match` |

Baseline for every probe: `Ran 3`, **zero** failing tests (`baseline: []`), so each reddened set is a
true set difference, not a raw total. Durations: A 9.09 s (`measured` baseline), B 3.04 s, C 4.00 s
(both `inherited` from A's baseline — same command, same target, restore verified between).

### Restore proof

`restore_verified: true` on all three probes; `git status --porcelain` empty after the run and again
after the commit; `references/scratch_workspace.py` is unmodified in the result commit
(`git show --stat 5056e37` lists only `tests/test_scratch_workspace_contract.py`).

### Deviation recorded

The DoD's literal third mutation is *"recovery widened to an **unlocked** row"*. That is not
achievable as a single-token change: an unlocked row is preserved by two independent terms of the
same guard (`lease is None` **and** a non-empty `issues` tuple), so neutering `lease is None` alone
short-circuits on the `issues` term and reddens nothing — the verification measured exactly that as
its probe E. `IMPL22-C` therefore applies the closest single-token widening that is one (recovery
admits a live lease), which reddens the same test and the same assertion
(`assertIn(fixture["unlocked"], report.preserved)`). This is already carried forward as `IV-34` in
the verification report; I have not acted on `IV-34` itself, which is replan work, not this bullet.

---

## IMPL-23 — Measure metadata-sensitive teardown against real Git, not a modelled refusal

### Bullet that was unmet

DoD 5: *"Reverting the `clean -ffdx` call in `_remove_registered_path` reddens the new unmocked test,
demonstrated with `tools/probe_runner.py`."* The verification measured this **false** on this host:
its probe A replaced exactly that call with `pass` and the test stayed green.

### Which option I took, and why

The parent offered two: a host-conditional form of the bullet, or an assertion only the pre-clean can
satisfy. **I established, by measurement, that the second option does not exist on this host**, and
then took the first.

`git worktree remove --force` has to delete a strict **superset** of what `git clean -ffdx` deletes —
the untracked content plus the tracked files, the gitfile and the checkout directory itself. So:

- any obstruction that stops the clean also stops the removal (the control goes red too, not just the
  mutant), and
- any obstruction that stops only the removal sits on content the clean never touches, so the clean
  cannot rescue it.

I measured that over eleven untracked shapes, planting each inside a real linked worktree and running
first `git clean -ffdx` and then, in a fresh worktree, `git worktree remove --force`
(`scratchpad/probe1.py`, `probe2.py`, `probe3.py`; Apple Git 2.50.1):

| Untracked shape | `git clean -ffdx` | `git worktree remove --force` |
|---|---|---|
| plain `.DS_Store` | removes | exit 0, gone |
| nested Git repository | removes | exit 0, gone |
| nested `.git` gitfile | removes | exit 0, gone |
| registered nested worktree | removes | exit 0, gone |
| unreadable empty directory (`0100`) | removes | exit 0, gone |
| owner-unwritable dir + file (`0500`) | **exit 1, left** | **exit 255, survived** |
| `uchg` file | **exit 1, left** | **exit 255, survived** |
| `uchg` directory | **exit 1, left** | **exit 255, survived** |
| `uappnd` directory | **exit 1, left** | **exit 255, survived** |
| Unix socket | exit 0, **left** | exit 0, gone |
| FIFO | exit 0, **left** | exit 0, gone |

There is no row where the clean succeeds and the removal fails. The four rows where the removal fails
are rows the clean fails on as well, so using any of them as a wedge reddens the control. The two
rows that separate the commands separate them the *wrong* way — the removal is the stronger command.
Hence no assertion added to this test can make `clean -ffdx → pass` observable on this host.

### What I changed

`tests/test_scratch_workspace_contract.py` — the docstring of
`test_real_git_teardown_removes_a_checkout_holding_host_metadata` now carries the host-conditional
form of the bullet plus the superset argument and the measured shape table's conclusion, so the
condition lives in the artifact the DoD points at rather than being re-derived by each verifier. No
assertion was added, deliberately: an assertion that is inert on every host this repository runs on
is the "narrower dead assertion" the bar forbids, and on a refusing host the existing assertions
already redden (the `close()` inside the test raises before any new assertion could run).

Diff: +20 / −1, docstring only. No test method renamed, removed or weakened; no `mock.patch` added;
`references/scratch_workspace.py` untouched.

### Mutation applied and measured

| Probe | Mutation (byte-exact) | Predicted | **Measured reddened set** | Verdict |
|---|---|---|---|---|
| `IMPL23-A-preclean-reverted` | `    try:\n        _run_git(path, [*_TRUSTED_MUTATION_CONFIG, "clean", "-ffdx"])\n    except ScratchWorkspaceSafetyError:\n` → `    try:\n        pass\n    except ScratchWorkspaceSafetyError:\n` | `[]`, declared green control | `[]` | `green-control` |

Command: the new unmocked test plus both modelled tests plus
`test_root_metadata_and_unregistered_sibling_remain_foreign`. Baseline `Ran 4`, zero failures —
which is also the test reading for my own change. `restore_verified: true`; total 6.35 s.

The empty set is a **measured** reading, declared in the spec as a green control (the runner refuses
an undeclared empty prediction), and the table above is why it is empty. The payload had to be
anchored on its surrounding `try:` / `except` lines: the bare call text also occurs at
`references/scratch_workspace.py:3596` as a substring, and the runner refuses `payload-ambiguous`.

### Restore proof

`restore_verified: true`; `git status --porcelain` empty after the probe run and after the commit;
`git show --stat 5056e37` lists exactly one file, `tests/test_scratch_workspace_contract.py`.

### Honest status of DoD 5

**Met in host-conditional form; not met as the unconditional claim it was written as.** The
condition is now stated in the test, and the measurement that fixes which side of it this host is on
is recorded above. `IV-35`'s first item asked for exactly this choice; its second item
(`_empty_parent_if_safe` unguarded by any of the four tests in this card's scope) is replan work I
did not touch.

### Option considered and not taken

Making the pre-clean load-bearing on every host is possible, but only in the product: have
`_remove_registered_path` prove the checkout carries no untracked content before it runs
`worktree remove --force`, so that reverting the clean fails the removal outright. That is new
behaviour in `references/scratch_workspace.py`, outside this card's declared file scope
(`tests/test_scratch_workspace_contract.py`), and it belongs to a replan rather than to a dirty-card
repair.
