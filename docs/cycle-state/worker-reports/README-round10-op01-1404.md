IMPL-15 (`docs/audits/operator-findings-20260814-1404-probe-worktree-correction-and-bloat-proof.md#OP-01`) —
the card's own reading (the two named tests), re-run verbatim from the repository root,
2026-09-06.

Command:

```text
python3 -m unittest tests.test_scratch_workspace_contract.ScratchWorkspaceContractTests.test_worktree_preserves_functional_probe_contract tests.test_scratch_workspace_contract.ScratchWorkspaceContractTests.test_worktree_recovery_preserves_foreign_temp_data
```

Output:

```text
..
----------------------------------------------------------------------
Ran 2 tests in 4.918s

OK
```

This equals the recorded `Value at emission` (`OK`) and the card's own DoD ("`Ran 2 tests` and
`OK`") byte for byte.

**Adding commit for the two named tests:** `git log --diff-filter=A --format=%h -- <path>` on
`tests/test_scratch_workspace_contract.py` returns **two** hits from this repository's history —
`bc7bb3b` (`2026-08-14T17:34:20+02:00`, "feat: manage mutation probes with detached worktrees")
and `465a357` (`2026-08-14T14:39:06+02:00`, "wip(probes): preserve clone prototype for salvage").
`465a357` is **not an ancestor of `bc7bb3b`** (`git merge-base --is-ancestor 465a357 bc7bb3b` fails)
— it is an earlier, separate 1,168-line prototype the same file path was re-authored over, and its
own commit message says so explicitly: "Reference only; do not use this commit as the
implementation base... it still uses per-owner `--no-hardlinks` clones plus a JSON lease and does
not implement the corrected worktree bloat audit." Filtering `--diff-filter=A` to the two exact
test names with a pickaxe search resolves the ambiguity unambiguously:

```text
git log -S"def test_worktree_preserves_functional_probe_contract" --format="%h %cI %s" -- tests/test_scratch_workspace_contract.py
git log -S"def test_worktree_recovery_preserves_foreign_temp_data" --format="%h %cI %s" -- tests/test_scratch_workspace_contract.py
```

Both return exactly one hit each, the same commit: `bc7bb3b 2026-08-14T17:34:20+02:00 feat:
manage mutation probes with detached worktrees`. That commit message matches OP-01's own ask —
"Replace anonymous or managed full clones with one locked detached Git worktree per active owner" —
and the earlier `465a357` prototype (which used clones, not worktrees) does not contain either test
by name, confirming it is not the commit that added them.

**The commit that added the two named tests: `bc7bb3b`.**
