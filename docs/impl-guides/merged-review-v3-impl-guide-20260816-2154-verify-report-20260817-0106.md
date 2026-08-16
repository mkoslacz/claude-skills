# Implementation Verification Report

## Verification moment
- **Date:** 2026-08-17 01:06:03
- **Branch:** main
- **Commit:** `bfa1799f10cfdbe72cb6a7bc4325711eaa5274ca` — docs: record production-repo readiness implementation
- **Impl guide:** `docs/impl-guides/merged-review-v3-impl-guide-20260816-2154.md`
- **Implementation report:** `docs/impl-guides/merged-review-v3-impl-guide-20260816-2154-impl-report-20260817-0035.md`
- **Goal doc:** `docs/impl-guides/merged-review-v3-impl-guide-20260816-2154-goal.md`
- **First guide:** `docs/impl-guides/merged-review-v3-impl-guide-20260816-2154.md`
- **Parent cycle:** `docs/impl-guides/review-cycle-delivery-20260816-2154.md`
- **Severity floor:** medium
- **Start profile:** default
- **Previous verification-chain head:** none
- **Attempted cards:** `docs/impl-guides/merged-review-v3-impl-guide-20260816-2154.md#IMPL-01`, `#IMPL-02`, `#IMPL-03`, `#IMPL-04`, `#IMPL-05`, `#IMPL-06`, `#IMPL-07`, `#IMPL-08`, `#IMPL-09`, `#IMPL-10`, `#IMPL-11`, `#IMPL-12`, `#IMPL-13`, `#IMPL-14`, `#IMPL-15`, `#IMPL-16`, `#IMPL-17`, `#IMPL-18`, `#IMPL-19`
- **Source reports:** `docs/audits/latest-changes-review-20260816-2146.md`, `docs/audits/code-review-report-v13.md` (entry projection `docs/audits/merged-review-v3.md`)
- **Reviewer:** Claude (impl-verify skill)
- **Toolkit version:** 8.1.1
- **Reasoning tier applied:** verifier ran on **Claude Opus 5**. The launch call that started this
  verification carried no per-agent `effort` parameter, so the effort coordinate collapsed to the
  orchestrator's own session-wide value, which this process cannot read back. That half is therefore
  **unresolved by this process**, named rather than guessed; the model half is resolved independently
  as Opus 5. Final implementing rung recorded by the implementation report: Opus 5 at effort `high`
  (waves 3 and the integration pass); `standard` cards implemented on Sonnet 5 `xhigh`, `economy`
  cards on Haiku 4.5 `low`. The verifier's model half is therefore at or above every implementing
  rung; the effort half is stated as undetermined rather than claimed. `economy` was never used here.
- **Managed-probe capacity evidence:** limits `--max-live-owners 2`, `--max-managed-bytes 2000000000`,
  `--min-free-bytes 5000000000`. Conservative estimate/method (batch 2, verbatim from the JSON):
  `allocated_bytes 16044032`, `logical_bytes 13894070`, method `git ls-tree blob sizes rounded to
  filesystem allocation unit 4096, plus directory/.git overhead and declared Git LFS object sizes;
  repository line-ending config expands=False; CRLF worst case (every LF doubled) applied to 0 paths;
  $Id$ keyword worst case applied to 0 paths; 0 submodule entries counted as empty directories; live
  declared spec/overlay bytes, symlink targets, and parent directories rounded to filesystem
  allocation unit 4096`. Observed managed bytes: 0 before the first allocation and 0 after the final
  closeout (`audit` reports `allocated_bytes 0`, `managed_path_count 0`). Live-owner concurrency: 1
  at all times (serial batches). Refusals: two pre-allocation operator refusals of my own malformed
  invocations — `validation-error:ScratchWorkspaceSafetyError:spec and overlay paths must be declared
  exactly once` and `estimate-unavailable:invalid probe spec before allocation: … spec must be an
  object with a \`probes\` list` — both correct, both before any allocation. Result: both admitted
  batches ran to completion.
- **Managed-probe owner closeout:** `verifier:mrv3-20260817c` →
  `{"clean": true, "lease_absent": true, "path_absent": true, "proof_error": null,
  "registration_absent": true}`; `verifier:mrv3-20260817d` →
  `{"clean": true, "lease_absent": true, "path_absent": true, "proof_error": null,
  "registration_absent": true}`.
- **Source-integrity evidence:** a full snapshot was taken with the probe worktree live and again
  after closeout (`git status --porcelain`, `git rev-parse HEAD`, `git show-ref`, `git config --local
  --list`, `git worktree list`, `git ls-files -s | shasum -a 256`, summed tracked bytes, `ls .git`).
  The only differences are the expected ones: the released probe worktree left `git worktree list`
  and `.git/worktrees` disappeared, and my own untracked `.verify-probes/` scratch directory was
  removed. `HEAD`, refs, local Git configuration, the index digest and total tracked bytes are
  byte-identical before and after. The working tree is clean apart from this report.
- **Final post-join global audit:** `python3 references/scratch_workspace.py audit --repo
  /Users/botmateusz/workspaces/claude/claude-skills --assert-clean --json` → exit 0,
  `"managed_path_count": 0`, `"managed_registered_count": 0`, `"allocated_bytes": 0`,
  `"logical_bytes": 0`, `"violations": []`, `"private_object_stores": []`,
  `"registry_path_divergence": []`, `"duplicate_owners": []`.

## Dashboard

| Metric | Value |
|--------|-------|
| Total cards | 19 |
| ✅ Implemented | 19 (100%) |
| ⚠️ Partial | 0 (0%) |
| ❌ Not implemented | 0 (0%) |
| 🔀 Differently than plan | 1 (IMPL-15 — real guard exists under another name) |
| 🗑️ No longer needed | 0 |
| Total DoD points | 64 |
| DoD points met | 64 (100%) |
| Tests required | 16 cards name at least one new test |
| Tests existing | 16 (100%) — 26 new Python tests, 874 → 900 |
| Tests passing | 900 / 900 Python; 305 / 305 Node (301 pass, 4 skipped) |
| Branch coverage (changed files) | `references/finding_guard.py` 93%, `tools/*` 86%, `references/scratch_workspace.py` 79%, `references/review-cycle-phase-contract.py` 85% |
| Mutation score (changed files) | N/A — no mutation harness; 16 revert probes measured instead |
| New findings (holistic audit) | 1 (`IV-01`) |

## Completion score: 100%

(19 × 1.0 + 0 × 0.5) / (19 − 0) × 100 = 100%.

---

## Card verification

| Card | Outcome | Evidence |
|------|---------|----------|
| `docs/impl-guides/merged-review-v3-impl-guide-20260816-2154.md#IMPL-01` | verified | `bfa1799`; `CR-01` repro prints `not executed` (was `EXECUTED`); `PROBE-01` match — dropping `_HOST_GIT_CONFIG` reddens `test_a_repository_configured_fsmonitor_never_executes` |
| `docs/impl-guides/merged-review-v3-impl-guide-20260816-2154.md#IMPL-02` | verified | `bfa1799`; `CR-02` repro prints `- True / * True / + True` (was `- True / * False / + False`); the pre-change guard and the post-change guard both report `567 findings, 323 cards, 231 open; 547 of 547 artifacts` against the same tree, so the widening is inert; `PROBE-02` match |
| `docs/impl-guides/merged-review-v3-impl-guide-20260816-2154.md#IMPL-03` | verified | `bfa1799`; `CR-09` repro prints `ERROR: git not found (No such file or directory)` and exits non-zero (was a `FileNotFoundError` traceback); `PROBE-03` match |
| `docs/impl-guides/merged-review-v3-impl-guide-20260816-2154.md#IMPL-04` | verified | `bfa1799`; `_BLOCK_ONLY` serves `_read_markdown` while `_COMMONMARK` stays preset-pinned; `PROBE-08` reddens both `test_the_readers_parser_is_the_preset_without_the_inline_core_rule` and the corpus-equivalence test `test_both_parsers_read_every_tracked_document_identically`; `check` counts identical under both parsers |
| `docs/impl-guides/merged-review-v3-impl-guide-20260816-2154.md#IMPL-05` | verified | `bfa1799`; sixteen bare-`python3 -m unittest …` probe commands run through the mandated CLI all collected real counts (`ran=6/6`, `199/199`, `96/96`, `37/37`, `4/4`, `2/2`, `1/1`, `10/10`) — no `refused / baseline-uncollected` anywhere, which is DoD 1 measured end to end; mutation `M-10` (prepend the developer `bin` again) reddens `test_child_path_prepend_shadows_only_git`, restore verified by `cmp`; final `audit --assert-clean` clean |
| `docs/impl-guides/merged-review-v3-impl-guide-20260816-2154.md#IMPL-06` | verified | `bfa1799`; mutation `M-11b` (`if reclaim_missing:` → `if False:`) reddens `test_recovery_reclaims_a_stale_lease_whose_checkout_directory_is_gone` while `test_recovery_of_a_missing_path_still_preserves_every_ambiguous_lease` stays green, proving the reclaim did not widen; restore verified by `cmp`; `LCR-04`'s reader moved `NO TESTS RAN` → `OK` |
| `docs/impl-guides/merged-review-v3-impl-guide-20260816-2154.md#IMPL-07` | verified | `bfa1799`; `_restore_owner_directory_access(path)` sits **after** the `_registered_row` proof and before `clean -ffdx`, and a clean failure now falls through to `worktree unlock` + `remove --force` with the registered-row re-proof; `PROBE-12` reddens `test_teardown_survives_a_child_left_unwritable_directory` **and** `test_unwritable_repair_runs_only_after_the_registered_row_proof` |
| `docs/impl-guides/merged-review-v3-impl-guide-20260816-2154.md#IMPL-08` | verified | `bfa1799`; the `LCR-06` AST reader moved `5` → `0`; mutation `M-08` (delete one `timeout=GIT_PLUMBING_TIMEOUT_SECONDS,`) reddens `test_every_module_subprocess_carries_an_explicit_bound`, restore verified by `cmp`; `run-probes --timeout 1800` echoed back as `"child_timeout_seconds": 1800.0` in the live JSON |
| `docs/impl-guides/merged-review-v3-impl-guide-20260816-2154.md#IMPL-09` | verified | `bfa1799`; `LCR-07`'s reader moved `0` → `1`; `PROBE-13` match — removing the `FileNotFoundError` arm reddens `test_capacity_walk_treats_a_vanished_peer_entry_as_benign` |
| `docs/impl-guides/merged-review-v3-impl-guide-20260816-2154.md#IMPL-10` | verified | `bfa1799`; the post-allocation guard reads `own_allocated` from `_path_metadata(path)` while `max_managed_bytes`/`min_free_bytes` keep the root-wide totals; `PROBE-14` match — restoring the root-wide delta reddens `test_capacity_admission_charges_only_the_owners_own_checkout` |
| `docs/impl-guides/merged-review-v3-impl-guide-20260816-2154.md#IMPL-11` | verified | `bfa1799`; mutation `M-11c` (`except BaseException:` → `except Exception:` plus removing the early `self._path = path`) reddens `test_sigint_mid_allocation_releases_the_checkout_without_exit_cleanup`, restore verified by `cmp`; that test drives the interrupt inside `_allocate`, not through `__exit__` |
| `docs/impl-guides/merged-review-v3-impl-guide-20260816-2154.md#IMPL-12` | verified | `bfa1799`; `LCR-10`'s refusal count moved `13` → `12` with the composition changed, not just the count: `text`/`eol`/`ident`/`autocrlf`/`eol` refusals replaced by a CRLF worst-case bound, submodules skipped, and a **new** named `core.sparseCheckout` refusal added; mutation `M-12` (stop skipping `160000` entries) reddens `test_real_estimator_bounds_submodule_before_allocation`; `working-tree-encoding`, custom filters and LFS still refuse by name; the estimator's own conservativeness assertion (`estimate ≥ bytes on disk`) is in the admission test |
| `docs/impl-guides/merged-review-v3-impl-guide-20260816-2154.md#IMPL-13` | verified | `bfa1799`; all three documents state the boundary (`references/review-lifecycle.md:175`, `impl-verify/SKILL.md:53`, `start-impl/SKILL.md:256`); `LCR-11`'s reader moved `0` → `8`, exactly the 8 tests that failed on `ubuntu-latest`; `references/review-lifecycle.md` is 18,890 B before and after, so the `review` family's LIVE headroom is unchanged at 3,517 B and no ceiling was moved; `skill_payload_budget.py` and `tests/test_skill_behaviour.py` pass |
| `docs/impl-guides/merged-review-v3-impl-guide-20260816-2154.md#IMPL-14` | verified | `bfa1799`; `PROBE-15` match — `if probed_count < baseline_count:` → `if False:` reddens `test_a_mutation_that_shrinks_the_collected_set_is_refused_not_green`; the live evidence tables this verification produced print `ran=<probed>/<baseline>` on every row, which is DoD 2 read off a real run rather than a test |
| `docs/impl-guides/merged-review-v3-impl-guide-20260816-2154.md#IMPL-15` | verified | `bfa1799`; the two new floor lines are byte-identical in `CLAUDE.md:222-223`, `AGENTS.md:61-62`, `README.md:143-144` and `.github/workflows/tests.yml:37,39`; both commands pass at the recorded values (79% ≥ 78, 85% ≥ 85); `PROBE-16` match — deleting one copy's line reddens `test_every_documented_gate_block_copy_is_identical`. Recorded as 🔀: the DoD's `test_quality_gate_blocks_agree` does not exist under that name; the real guard is `tests.test_version_consistency.VersionConsistencyTests.test_every_documented_gate_block_copy_is_identical`, and `test_ci_runs_the_coverage_commands_the_docs_publish` also passes |
| `docs/impl-guides/merged-review-v3-impl-guide-20260816-2154.md#IMPL-16` | verified | `bfa1799`; `CR-04`'s reader moved `Success: no issues found in 4 source files` → `6 source files`; `mypy -v` confirms all three `references/*.py` are opened, hyphenated module included; `git grep -c "type: ignore"` over `references/` and `tools/` is empty at both the base and this commit, so nothing was silenced; `PROBE-07` match |
| `docs/impl-guides/merged-review-v3-impl-guide-20260816-2154.md#IMPL-17` | verified | `bfa1799`; `CR-06`'s reader moved `2` → `0`; no surviving statement in `CLAUDE.md` or `README.md` names an exemption count or a byte figure — both now name `tools/skill_payload_budget.py` (`TARGET_EXEMPTIONS`), which reports two entries, `design-prototype` 43,714 B and `vault-review` 30,166 B; the false `vault-review` gotcha is gone; `outcome-review/SKILL.md`'s present-tense figure became a past-tense emission record with the tool named as the live source |
| `docs/impl-guides/merged-review-v3-impl-guide-20260816-2154.md#IMPL-18` | verified | `bfa1799`; `LCR-02`'s reader moved `0` → `1`; `finish_outcome` opens with the terminal guard and `declare_success` refuses on `terminal_reason` before reading `phase`; `PROBE-05` match — removing the guard reddens `test_stalled_outcome_refuses_to_finish_and_cannot_launder_into_success` |
| `docs/impl-guides/merged-review-v3-impl-guide-20260816-2154.md#IMPL-19` | verified | `bfa1799`; `LCR-03`'s reader moved `1` → `2`; `PROBE-09` match — removing the six-line precondition reddens both `test_direct_origin_target_iv_refuses_an_unrelated_still_open_target_op` and `test_direct_origin_target_iv_guards_have_failure_oriented_mutations`; the carried and re-carried arms are untouched |

Use exactly one row per guide card. Allowed outcomes: `verified`, `partial`, `failed`,
`not checked`, `blocked`.

## Verification chain

- Report under test: `docs/impl-guides/merged-review-v3-impl-guide-20260816-2154-impl-report-20260817-0035.md`
- Previous verification-chain head: `none`
- New head: `docs/impl-guides/merged-review-v3-impl-guide-20260816-2154-verify-report-20260817-0106.md`
- Attempted set: all nineteen `docs/impl-guides/merged-review-v3-impl-guide-20260816-2154.md#IMPL-01…#IMPL-19`
- Re-measured set: the full attempted set (first pass — no previously verified card exists to abstain on)
- Cumulative verified set: all nineteen cards

### Invocation-contract validation

- The implementation report is committed at `bfa1799` (HEAD); its `Source:` and `## Handoff` name the exact guide; every `## Card results` ref belongs to that guide.
- Guide, goal doc and implementation report agree on the five-value Goal tuple: Goal doc `…-2154-goal.md`, First guide `…-2154.md`, Parent cycle `docs/impl-guides/review-cycle-delivery-20260816-2154.md`, Severity floor `medium`, Start profile `default`.
- The attempted-card set is explicit, duplicate-free, contains no card outside the guide, and equals all nineteen initial target cards (first pass).
- `Previous verification-chain head: none` is correct for a first pass.
- Git ancestry: guide commit `6376c53` (2026-08-16 21:59:36 +0200) is an ancestor of implementation-report commit `bfa1799` (2026-08-17 00:41:17 +0200); the result commit `8fd689f` sits between them. Order established by `git log`, not by filename or prose.

---

## Probe results

| Probe | Card | Target | Payload (old → new) | Command | Verdict | Reddened (set difference) |
|-------|------|--------|----------------------|---------|---------|---------------------------|
| `PROBE-01` | `docs/impl-guides/merged-review-v3-impl-guide-20260816-2154.md#IMPL-01` | `references/finding_guard.py:1375` | `["git", *_HOST_GIT_CONFIG, "-C", str(root), *args],` → `["git", "-C", str(root), *args],` | `python3 <resolved-toolkit>/references/scratch_workspace.py run-probes --repo /Users/botmateusz/workspaces/claude/claude-skills --ref bfa1799f10cfdbe72cb6a7bc4325711eaa5274ca --owner verifier:mrv3-20260817c --spec .verify-probes/specs.json --max-live-owners 2 --max-managed-bytes 2000000000 --min-free-bytes 5000000000 --timeout 1800 --json` | match | `test_a_repository_configured_fsmonitor_never_executes` (`ran=6/6`) |
| `PROBE-02` | `docs/impl-guides/merged-review-v3-impl-guide-20260816-2154.md#IMPL-02` | `references/finding_guard.py:83` | `^[-*+]` → `^-` in `HANDOFF_ITEM` | same command as `PROBE-01` | match | `test_every_commonmark_bullet_marker_activates_a_handoff` (`ran=199/199`) |
| `PROBE-03` | `docs/impl-guides/merged-review-v3-impl-guide-20260816-2154.md#IMPL-03` | `references/finding_guard.py:1383` | `except OSError as e: return …` → deleted | same command as `PROBE-01` | match | `test_check_fails_when_git_is_not_found` (`ran=199/199`) |
| `PROBE-04` | `docs/impl-guides/merged-review-v3-impl-guide-20260816-2154.md#IMPL-04` | `references/finding_guard.py:321` | `StateCore(content, _BLOCK_ONLY, {})` → `StateCore(content, _COMMONMARK, {})` | same command as `PROBE-01` | mismatch | ∅ (`ran=199/199`) — **my probe was wrong, not the guard**: lines 322–323 still read `_BLOCK_ONLY`, so the dependency was never removed, and the two instances are corpus-equivalent by construction. Superseded by `PROBE-08` |
| `PROBE-05` | `docs/impl-guides/merged-review-v3-impl-guide-20260816-2154.md#IMPL-18` | `references/review-cycle-phase-contract.py` (`finish_outcome`) | terminal guard deleted | same command as `PROBE-01` | match | `test_stalled_outcome_refuses_to_finish_and_cannot_launder_into_success` (`ran=96/96`) |
| `PROBE-06` | `docs/impl-guides/merged-review-v3-impl-guide-20260816-2154.md#IMPL-19` | `references/review-cycle-phase-contract.py:2725` | six-line direct-origin precondition deleted | same command as `PROBE-01` | mismatch | `test_direct_origin_target_iv_guards_have_failure_oriented_mutations`, `test_direct_origin_target_iv_refuses_an_unrelated_still_open_target_op` (`ran=96/96`) — a **superset** of the prediction; the guard is proven, only the prediction was incomplete. Re-run correctly as `PROBE-09` |
| `PROBE-07` | `docs/impl-guides/merged-review-v3-impl-guide-20260816-2154.md#IMPL-16` | `pyproject.toml:66` | `files = ["tools", "references"]` → `files = ["tools", "references/finding_guard.py"]` | same command as `PROBE-01` | match | `test_mypy_files_pins_tools_and_references` (`ran=37/37`) |
| `PROBE-08` | `docs/impl-guides/merged-review-v3-impl-guide-20260816-2154.md#IMPL-04` | `references/finding_guard.py:243` | `_disable_inline(_BLOCK_ONLY)` → deleted | `python3 <resolved-toolkit>/references/scratch_workspace.py run-probes --repo /Users/botmateusz/workspaces/claude/claude-skills --ref bfa1799f10cfdbe72cb6a7bc4325711eaa5274ca --owner verifier:mrv3-20260817d --spec .verify-probes/specs2.json --max-live-owners 2 --max-managed-bytes 2000000000 --min-free-bytes 5000000000 --timeout 1800 --json` | mismatch | `test_both_parsers_read_every_tracked_document_identically`, `test_the_readers_parser_is_the_preset_without_the_inline_core_rule` (`ran=4/4`) — superset of the prediction; both `IMPL-04` guards are load-bearing |
| `PROBE-09` | `docs/impl-guides/merged-review-v3-impl-guide-20260816-2154.md#IMPL-19` | `references/review-cycle-phase-contract.py:2725` | six-line direct-origin precondition deleted | same command as `PROBE-08` | match | `test_direct_origin_target_iv_guards_have_failure_oriented_mutations`, `test_direct_origin_target_iv_refuses_an_unrelated_still_open_target_op` (`ran=4/4`) |
| `PROBE-10` | `docs/impl-guides/merged-review-v3-impl-guide-20260816-2154.md#IMPL-05` | `references/scratch_workspace.py:3538` | `os.fspath(child_shims)` → `os.fspath(Path(git_executable).parent)` | same command as `PROBE-08` | mismatch | ∅ (`ran=1/1`) — **non-measurement, not an inert guard**: the predicted test allocates its own `ScratchWorkspace` and runs a child, and the managed boundary is deliberately non-reentrant, so it fails identically in both halves inside a probe child and the difference cancels. Re-measured by hand as `M-10` below |
| `PROBE-11` | `docs/impl-guides/merged-review-v3-impl-guide-20260816-2154.md#IMPL-06` | `references/scratch_workspace.py:1548` | `if reclaim_missing:` → `if False:` | same command as `PROBE-08` | mismatch | ∅ (`ran=1/1`) — same non-reentrancy cause, compounded by a `-k missing_path` selector that matches only the *preservation* test. Re-measured by hand as `M-11b` below |
| `PROBE-12` | `docs/impl-guides/merged-review-v3-impl-guide-20260816-2154.md#IMPL-07` | `references/scratch_workspace.py:1393` | `_restore_owner_directory_access(path)` → deleted | same command as `PROBE-08` | mismatch | `test_teardown_survives_a_child_left_unwritable_directory`, `test_unwritable_repair_runs_only_after_the_registered_row_proof` (`ran=2/2`) — superset of the prediction; guard proven |
| `PROBE-13` | `docs/impl-guides/merged-review-v3-impl-guide-20260816-2154.md#IMPL-09` | `references/scratch_workspace.py` (`_path_metadata`) | `except FileNotFoundError: continue` → deleted | same command as `PROBE-08` | match | `test_capacity_walk_treats_a_vanished_peer_entry_as_benign` (`ran=1/1`) |
| `PROBE-14` | `docs/impl-guides/merged-review-v3-impl-guide-20260816-2154.md#IMPL-10` | `references/scratch_workspace.py:3323` | `own_allocated > estimate.allocated_bytes` → `after.allocated_bytes - before.allocated_bytes > estimate.allocated_bytes` | same command as `PROBE-08` | match | `test_capacity_admission_charges_only_the_owners_own_checkout` (`ran=1/1`) |
| `PROBE-15` | `docs/impl-guides/merged-review-v3-impl-guide-20260816-2154.md#IMPL-14` | `tools/probe_runner.py:1051` | `if probed_count < baseline_count:` → `if False:` | same command as `PROBE-08` | match | `test_a_mutation_that_shrinks_the_collected_set_is_refused_not_green` (`ran=1/1`) |
| `PROBE-16` | `docs/impl-guides/merged-review-v3-impl-guide-20260816-2154.md#IMPL-15` | `AGENTS.md:61` | the `scratch_workspace.py --fail-under=78` floor line → deleted | same command as `PROBE-08` | match | `test_every_documented_gate_block_copy_is_identical` (`ran=10/10`) |

### Hand-measured probes (the managed route cannot host these)

`PROBE-10` and `PROBE-11` measured nothing because their predicted tests allocate a managed
workspace themselves, and `references/review-lifecycle.md` makes that boundary non-reentrant on
Darwin — inside a probe child both halves collapse identically and the set difference cancels. That
is the same class the runner refuses as `baseline-uncollected`, except the suite *did* collect, so
the runner cannot see it. Both were therefore re-measured by hand exactly as CLAUDE.md prescribes for
a probe the runner cannot validate: snapshot the file, apply the byte-exact payload, run the scoped
command, restore, verify the restore with `cmp`. Three further guards were measured the same way for
the same reason.

| Mutation | Card | Target | Payload (old → new) | Command | Baseline → probed | Restore |
|---|---|---|---|---|---|---|
| `M-10` | `#IMPL-05` | `references/scratch_workspace.py:3538` | `os.fspath(child_shims)` → `os.fspath(Path(git_executable).parent)` | `python3 -m unittest tests.test_scratch_workspace_contract -k shadows_only_git` | `OK` → `FAILED (failures=1)` | `cmp` clean |
| `M-11b` | `#IMPL-06` | `references/scratch_workspace.py:1548` | `if reclaim_missing:` → `if False:` | `python3 -m unittest tests.test_scratch_workspace_contract -k reclaims` (and `-k missing_path` as the negative control) | `OK` → `FAILED (failures=1)`; the `missing_path` preservation control stayed `OK` | `cmp` clean |
| `M-11c` | `#IMPL-11` | `references/scratch_workspace.py:3355` and the early `self._path = path` | `except BaseException:` → `except Exception:`, early assignment deleted | `python3 -m unittest tests.test_scratch_workspace_contract -k sigint_mid_allocation` | `OK` → `FAILED (failures=1)` | `cmp` clean |
| `M-08` | `#IMPL-08` | `references/scratch_workspace.py:967` | `timeout=GIT_PLUMBING_TIMEOUT_SECONDS,` → deleted | `python3 -m unittest tests.test_scratch_workspace_contract -k explicit_bound` | `OK` → `FAILED (failures=1)` | `cmp` clean |
| `M-12` | `#IMPL-12` | `references/scratch_workspace.py:2699` | the five-line `160000` submodule-skip block → deleted | `python3 -m unittest tests.test_managed_probe_entrypoint_contract -k bounds_submodule` | `OK` → `FAILED (errors=1)` | `cmp` clean |

**No inert test was found.** Every guard this round claims to add reddens when its guarded code is
removed. `git status --porcelain` after all restores shows only this report.

---

## Per-card verification

### IMPL-1 — Insulate the lossless guard from the target repository's Git configuration ✅

**Status:** `_git` prepends `_HOST_GIT_CONFIG = ("-c", "core.fsmonitor=false")` to every argv, matching the precedent in `references/scratch_workspace.py` rather than inventing a second one.

**DoD checklist:**
- [x] `CR-01` repro prints `not executed` — re-run independently, `references/finding_guard.py:1375`
- [x] A test in `tests/test_foreign_repo_gate.py` fails if the insulation is removed — `PROBE-01`, `tests/test_foreign_repo_gate.py:240`
- [x] Full Python suite and full quality-gate block pass — see `## Holistic audit`

**Tests:** Unit ✅ 1/1 new; Integration ✅ the pre-existing foreign-repo cases still pass.
**Architecture:** ✅ no blanket `GIT_*` strip; `safe.directory` in global config is untouched.

### IMPL-2 — Accept every CommonMark bullet marker in a Handoff ✅

**DoD checklist:**
- [x] `parse_artifact` reports `active=True` for `-`, `*` and `+` — re-run, `references/finding_guard.py:83`
- [x] `check` counts unchanged — measured the strong way: the guard from the base commit and the guard at HEAD both report `567 findings, 323 cards, 231 open; 547 of 547 artifacts` over the identical tree
- [x] A test fails if the marker class is narrowed back — `PROBE-02`

**Notes:** the optional half of item 3 (erroring on a zero-field Handoff) was deliberately left out; the card marks it optional and no DoD box requires it. `_parse_handoff`'s diagnostic gap therefore still exists for a Handoff that parses zero fields — below this round's floor, not a defect of the card.

### IMPL-3 — Route an unresolvable `git` through `_git`'s documented error channel ✅

**DoD checklist:**
- [x] With `git` absent from `PATH` the guard prints `ERROR: git not found (No such file or directory)` and exits non-zero, no traceback — re-run
- [x] The AST call-site invariant test still passes — in the 900-test run; `PROBE-03` proves the new arm is guarded

### IMPL-4 — Stop paying for CommonMark inline tokenization the guard never reads ✅

**DoD checklist:**
- [x] `check` counts identical before and after — both parsers, same tree, same three numbers
- [x] A corpus-equivalence test compares both instances over every tracked `*.md` — `test_both_parsers_read_every_tracked_document_identically`, floored at >400 paths so it cannot pass on nothing
- [x] The existing preset-pinning test still passes unchanged — `_COMMONMARK` is untouched; `CR-08`'s reader still prints `['normalize', 'block', 'inline', 'text_join']` by design

**Notes:** `CR-08`'s recorded observable reads `_COMMONMARK`, which the card explicitly instructs *not* to change, so that value could not move whatever was implemented. That is a defect of the finding's expected effect, not of this card; `outcome-review` owns it.

### IMPL-5 — Stop the child `PATH` prepend from shadowing the operator's interpreter ✅

**DoD checklist:**
- [x] A bare `python3 -m unittest <real test>` probe returns a real verdict — sixteen such commands executed through the mandated CLI in this verification, every one collected (`ran=` non-zero on both halves); zero `baseline-uncollected`
- [x] A bare `git` inside the child still resolves to the developer binary — asserted inside `test_child_path_prepend_shadows_only_git` (`resolved_git == developer_git`, `!= /usr/bin/git`)
- [x] A test asserts that only `git` is shadowed — same test asserts `sorted(shims.iterdir()) == ["git"]`, `entries[0] == shims`, developer `bin` absent from `PATH`; proven load-bearing by `M-10`
- [x] `audit --repo . --assert-clean` clean after the run — final audit, exit 0, zero rows

**Notes:** `LCR-01`'s recorded observable measures the *host's* Xcode directory and still reads `True`. It always will: the fix narrows what is prepended, it cannot empty Apple's `bin`. Another expected-effect defect for `outcome-review`, not a signal about this card — the card's own DoD is the reading that moved.

### IMPL-6 — Reclaim a provably stale lease whose checkout directory is gone ✅

**DoD checklist:**
- [x] The next allocation succeeds after an out-of-band removal and `audit --assert-clean` is clean — `test_recovery_reclaims_a_stale_lease_whose_checkout_directory_is_gone`
- [x] Live peer, foreign, and `unprovable`-lease rows all still preserved — `test_recovery_of_a_missing_path_still_preserves_every_ambiguous_lease`, which stayed green under `M-11b` while the reclaim test reddened; that pairing is the non-widening proof
- [x] A test fails if the reclaim widens — the preservation test is exactly that test

### IMPL-7 — Make teardown of an owned checkout resilient ✅

**DoD checklist:**
- [x] A `0500` directory no longer wedges the repository — `test_teardown_survives_a_child_left_unwritable_directory`
- [x] `audit --assert-clean` clean afterwards — asserted in that test and in the final global audit
- [x] A foreign or unregistered path is still never touched — `_registered_row` proof precedes every mutation; `ScratchWorkspaceSafetyError` is re-raised rather than swallowed, only `ScratchWorkspaceError` from `clean` is carried
- [x] A test fails if the chmod step is applied before the registered-row proof — `test_unwritable_repair_runs_only_after_the_registered_row_proof`; `PROBE-12` reddened both

### IMPL-8 — Bound every subprocess and the registry lock ✅

**DoD checklist:**
- [x] AST count of unbounded `subprocess.run`/`Popen` is 0 — re-run, `5` → `0`
- [x] A peer holding the registry lock past the deadline produces a named refusal — bounded `LOCK_EX | LOCK_NB` retry against `REGISTRY_LOCK_TIMEOUT_SECONDS`, covered by `test_a_stuck_git_and_a_held_registry_lock_both_refuse_by_name`
- [x] `run-probes --timeout` exists and reaches the child — `--timeout 1800` echoed back as `"child_timeout_seconds": 1800.0` in this verification's own JSON
- [x] Each bound carries a written rationale — `GIT_PLUMBING_TIMEOUT_SECONDS` and its larger sibling each carry a paragraph in the shape the two precedents use

### IMPL-9 — Treat a vanished entry during the capacity walk as benign ✅

**DoD checklist:**
- [x] A peer creating and deleting files does not refuse another owner — `test_capacity_walk_treats_a_vanished_peer_entry_as_benign`, deterministic via a patched `lstat`
- [x] A genuinely unreadable directory still refuses — the `except OSError: failed = True` arm is retained on both the `lstat` and the `scandir` sides
- [x] A test reproduces the race deterministically — same test; `PROBE-13` proves it load-bearing

### IMPL-10 — Charge the post-allocation checkout guard to its own owner ✅

**DoD checklist:**
- [x] A peer writing megabytes no longer refuses this owner — `test_capacity_admission_charges_only_the_owners_own_checkout`
- [x] The two global limits still fire on root-wide totals — `after.allocated_bytes > limits.max_managed_bytes` and `free_after < limits.min_free_bytes` unchanged
- [x] A test reproduces the mischarge deterministically — `PROBE-14` match; `test_post_allocation_capacity_refusal_still_uses_root_wide_totals` guards the other half

### IMPL-11 — Release the checkout when allocation is interrupted ✅

**DoD checklist:**
- [x] `SIGINT` during allocation leaves `audit --assert-clean` clean — `test_sigint_mid_allocation_releases_the_checkout_without_exit_cleanup`
- [x] A test drives the interrupt without relying on `__exit__` — it patches `_materialize_overlay` to raise the signal *inside* `_allocate`, so release can only come from the widened guard or the handler's reentrant `close()`; `M-11c` reddens it

### IMPL-12 — Stop refusing ordinary production repositories before allocation ✅

**DoD checklist:**
- [x] `* text=auto` allocates and probes — `test_estimator_bounds_the_ordinary_production_repository_shapes` and `test_real_estimator_bounds_crlf_transform_before_allocation`
- [x] A repository containing a submodule allocates — same test asserts `vendor/submodule` materializes as a directory; `M-12` reddens when the skip is removed
- [x] LFS / `working-tree-encoding` still refuse by name — `test_estimator_still_refuses_only_the_unboundable_transforms`
- [x] `core.sparseCheckout` produces a named refusal — decided and recorded in the implementation report, as the card required; the refusal message names the config by name
- [x] The estimate remains conservative — asserted as `estimate.allocated_bytes >= bytes actually on disk`, and independently seen in this verification's own admission JSON (`16044032` estimated for a checkout that fits)

### IMPL-13 — State the macOS-only probe boundary, and guard its suite ✅

**DoD checklist:**
- [x] All three documents state the boundary — `references/review-lifecycle.md:175`, `impl-verify/SKILL.md:53`, `start-impl/SKILL.md:256`
- [x] The entrypoint suite skips on a non-Darwin host — a module-level `_sandbox_boundary_available()` probe plus 8 `skipUnless` decorators, exactly matching the 8 tests `LCR-11` measured as failing on `ubuntu-latest`
- [x] `skill_payload_budget.py` passes — rc 0
- [x] `tests/test_skill_behaviour.py` passes — inside the 900

**Notes:** the card's edge case was handled the way CLAUDE.md ranks it — trim, do not re-floor. `references/review-lifecycle.md` is **18,890 B at both `6376c53` and `bfa1799`**, the context-budget fixture is unmodified, and the `review` family's LIVE headroom re-measures at 3,517 B, identical to plan time. Two sentences were compressed to pay for the new one; both rules survive, if slightly more tersely.

### IMPL-14 — Refuse a probe whose mutation shrank the collected test set ✅

**DoD checklist:**
- [x] A payload that deletes a test method is refused, not `green-control` — `collection-shrunk:` reason; `PROBE-15`
- [x] The evidence table prints both counts — read off this verification's own sixteen probe rows, every one `ran=<probed>/<baseline>`
- [x] A legitimate probe that reddens without changing the count still reports `match` — eleven of my sixteen probes are exactly that case
- [x] `coverage report --include='tools/*' --fail-under=83` passes — 86%

### IMPL-15 — Floor the two largest modules in every published copy of the gate block 🔀

**DoD checklist:**
- [x] Both new floor lines present and identical in all four places — verified by reading all four
- [x] Both commands pass at the recorded values — 79% ≥ 78 and 85% ≥ 85, re-measured here
- [x] The byte-identity and CI guards pass — under their real names

**Notes (why 🔀):** the DoD names `test_quality_gate_blocks_agree`, which exists in no test file. The
real guard is `tests.test_version_consistency.VersionConsistencyTests.test_every_documented_gate_block_copy_is_identical`,
and `test_ci_runs_the_coverage_commands_the_docs_publish` exists as named. The goal is achieved and
the guard is proven load-bearing (`PROBE-16`), so this is "differently than plan", not a gap. The
stale name also sits in `CLAUDE.md`'s Gotchas at line 483 — see `IV-01`. The 78 rather than 79 floor
is correct: `--fail-under` compares the exact percentage and the measurement is 78.67.

### IMPL-16 — Open every `references/` module to the strict type gate ✅

**DoD checklist:**
- [x] `python3 -m mypy` opens every `.py` under `references/` and `tools/` and exits 0 — `mypy -v` lists all six sources including the hyphenated `references/review-cycle-phase-contract.py`, which the directory form does reach
- [x] A test fails if a `references/` module is dropped — `test_mypy_files_pins_tools_and_references`, `PROBE-07`
- [x] No `# type: ignore` added to make it pass — `git grep -c 'type: ignore'` over `references/` and `tools/` returns nothing at both `6376c53` and `bfa1799`; the eight new ones are all in `tests/`, which the gate does not open

### IMPL-17 — Remove the skill-payload facts CLAUDE.md's own tool contradicts ✅

**DoD checklist:**
- [x] `grep -c '39,579 B\|29,947 B' CLAUDE.md` → 0
- [x] No statement in `CLAUDE.md` or `README.md` about exemption count or bytes contradicts the tool — both now point at `tools/skill_payload_budget.py` (`TARGET_EXEMPTIONS`) instead of mirroring a fourth copy; the tool reports two exemptions, `design-prototype` 43,714 B and `vault-review` 30,166 B
- [x] `skill_payload_budget.py` and `tests/test_skill_behaviour.py` pass

**Notes:** item 4 (a contract test asserting every `NN,NNN B` figure equals the live measurement) was optional and not taken. The illustrative `39,579 B` rows in `outcome-review/SKILL.md`'s template stay, which the card permits; the prose figure became a past-tense emission record.

### IMPL-18 — Guard `finish_outcome` against a terminal machine ✅

**DoD checklist:**
- [x] `finish_outcome` on a `BLOCKED`/`SUCCESS` machine raises `TransitionViolation` — first statement of the method
- [x] `declare_success` refuses when `terminal_reason` is set, whatever `phase` says — first statement, before the `phase` check
- [x] A test reproduces the stall → `finish_outcome` → `EFFECT_PLAN` → `declare_success` path and asserts it impossible — `test_stalled_outcome_refuses_to_finish_and_cannot_launder_into_success`; `PROBE-05`
- [x] The existing contract suite passes unchanged

### IMPL-19 — Give the direct-origin replan arm the precondition its siblings enforce ✅

**DoD checklist:**
- [x] A direct-origin replan with an unrelated still-open target OP raises `ScopeViolation`
- [x] A direct-origin replan whose IV and origin OP are the only open target refs still succeeds
- [x] The carried and re-carried arms are unchanged and their tests still pass
- [x] A test fails if the precondition is removed — `PROBE-09`, which reddens two tests including a meta-test asserting these guards *have* failure-oriented mutations

**Notes:** the "consider an invariant assertion" item was deliberately declined and recorded as a comment, on the stated ground that no test could make it fail. I agree with the reasoning and it is not a DoD box.

---

## Holistic audit

### Consistency across cards — ✅
Four cards touch `references/finding_guard.py` and eight touch `references/scratch_workspace.py`; no
two introduce competing mechanisms. The `core.fsmonitor=false` constant is now the single shared
boundary across both third-party-facing modules rather than a duplicated idea. The integration pass's
own repairs — inverting three pre-`IMPL-12` entrypoint assertions and narrowing the
`clone-route` guard to a Markdown section — are both visible in the tree, both carry tests in both
directions, and both are the right shape (the narrowing was proven load-bearing by two new
assertions rather than by rewording README).

### Regressions — ✅
`python3 -m coverage run --branch -m unittest discover -s tests -t .` → **Ran 900 tests, OK** (387 s).
Node block on `node v22.22.3`: `npm run test` → 305 tests, 301 pass, 0 fail, 4 skipped;
`npm run test:coverage` → receipt `"status":"passed"`, 305 tests. No previously verified behaviour
regressed, so no `IV-nn` downgrade row is owed. Both language blocks were run whole, by me, on the
combined tree — the failure mode CLAUDE.md records twice was specifically checked for.

### Missed aspects — ✅
Every source row below the `medium` floor (`CR-07`, `CR-08`†, `CR-09`†, `CR-10`, `CR-11`,
`LCR-13`…`LCR-18`) remains open and unplanned, exactly as the guide's triage states († two of them
were carried as free riders and are closed). `CR-05` (CI has never created a job) is the one
`medium` row deliberately left open as an account-level operator act; the guide records it as
operator gate 4 and this verification does not close it. It is still true: no card can perform
`gh auth refresh` or a billing decision. **Green local gates still do not imply green CI.**

### Implementation cleanliness — ✅
No `TODO`/`FIXME`/`breakpoint`/`pdb` added; every `print(` in the diff is inside a test fixture
script. No commented-out code left "for later" — the added comment mass is rationale attached to
guards, which this repository requires. No debug or WIP commit: the round is two commits, `8fd689f`
(code) and `bfa1799` (report). Documentation was updated in the same round (`CLAUDE.md`, `AGENTS.md`,
`README.md`, `references/review-lifecycle.md`, three `SKILL.md`s). No migrations.

One pre-existing oddity noticed and **not** attributed to this round: `_path_metadata`'s
`if not child.is_symlink(): stack.append(...) else: stack.append(...)` has two identical branches.
`git diff 6376c53 8fd689f` does not touch those lines, so it is older than this guide and out of
scope here.

### Quality metrics — ✅
One whole-suite run, under coverage, not two. Command exactly as published:
`python3 -m coverage run --branch -m unittest discover -s tests -t .` — no substitution, no dropped
selector, no environment difference. `Tests passing` is read off that run.

| Floor | Measured | Result |
|---|---|---|
| `references/finding_guard.py --fail-under=91` | 93% | rc 0 |
| `tools/* --fail-under=83` | 86% | rc 0 |
| `references/scratch_workspace.py --fail-under=78` | 79% | rc 0 |
| `references/review-cycle-phase-contract.py --fail-under=85` | 85% | rc 0 |

Identical to the implementation report's figures. No mutation harness is configured for Python;
sixteen managed revert probes plus five hand-measured mutations stand in its place, and none was
inert.

### Security & performance of new code — ✅
The round's net effect on the security surface is strongly positive: a target repository's
`core.fsmonitor` program no longer executes during the mandated lossless check; the probe child's
`PATH` prepend shadows exactly one binary instead of a whole directory; every subprocess is bounded
and the registry lock fails closed naming its holder. The two new destructive-adjacent paths —
`_reclaim_missing_stale_path` and `_restore_owner_directory_access` — both sit **after** the exact
registered-row proof, and both are guarded by a test that fails if the order is inverted. No
unbounded loop or retry was added: the lock retry is deadline-bounded, and the probe timeout is
plumbed from the CLI. `git worktree prune` and recursive cleanup remain absent, as the boundary
requires.

---

## Findings (sorted by severity)

| ID | Type | Severity | Source | Location | Problem | Recommendation |
|----|------|----------|--------|----------|---------|----------------|
| IV-01 | Stale fact in a binding instruction file | ⚠️ med. | IMPL-15 | `CLAUDE.md:483` | The Gotchas section states that `test_quality_gate_blocks_agree` requires the three published gate blocks byte-identical. No test of that name exists anywhere in the repository; the real guard is `tests.test_version_consistency.VersionConsistencyTests.test_every_documented_gate_block_copy_is_identical`. `CLAUDE.md` is injected as the binding instruction file for every session, so an agent told to run or reason about that guard grep-fails and may conclude the guard is absent — which is exactly the failure class `CR-06`/`IMPL-17` was carded for, in the same file, missed because `CR-06` scoped itself to byte figures. The implementation report names it and records it as open with nowhere to record it. | Replace the name in `CLAUDE.md:483` with the real one. The stale name is also in `docs/audits/code-review-report-v13.md#CR-03` and in the guide, both immutable — leave those. Consider extending `VersionConsistencyTests` to assert that every `test_[a-z_]+` identifier named in `CLAUDE.md`, `AGENTS.md` and `README.md` resolves to a test defined under `tests/`, which would make the next such drift a red suite instead of a wrong instruction. |

## Expected effects

| Finding | Observable | Read how | Value at emission |
|---|---|---|---|
| `docs/impl-guides/merged-review-v3-impl-guide-20260816-2154-verify-report-20260817-0106.md#IV-01` | the list of code-span `test_*` identifiers named in `CLAUDE.md` that resolve to no test defined under `tests/` | From the repository root of a clean checkout, run `python3 -c "import pathlib,re,subprocess;q=chr(96);names=set(re.findall(q+r'(test_[a-z0-9_]+)'+q, pathlib.Path('CLAUDE.md').read_text()));defined=set(re.findall(r'def (test_[a-z0-9_]+)', subprocess.run(['git','grep','-h','-E','def test_','--','tests/'],capture_output=True,text=True).stdout));print(sorted(names-defined))"` and read the printed list. | `['test_quality_gate_blocks_agree']` |

Every emitted IV's `Read how` cell is self-contained.

## Recommendation

- ⚠️ **New target IV planning required** — this report emitted `IV-01`. All nineteen guide cards are
  `verified`, every global check is green, and no card needs selective repair, so the guide itself is
  complete. Run `/impl-guide docs/impl-guides/merged-review-v3-impl-guide-20260816-2154-verify-report-20260817-0106.md medium`
  in-package, preserving the package's `medium` floor and `default` start profile.

## Suggested CLAUDE.md Updates

### Known Issues Updates
- **RESOLVED and removable:** the quality-gate block in `CLAUDE.md` now declares four coverage
  floors, not two; the paragraph describing the payload budget no longer restates byte figures.
  Nothing in Known Issues needs adding — no card failed and no regression was found.
- **ADD:** the `IV-01` correction above (`CLAUDE.md:483`).

### Pattern Clarifications
- **Gotchas → managed mutation probes:** add that the managed probe boundary is **non-reentrant**, so
  a probe whose predicted test itself allocates a `ScratchWorkspace` measures nothing — both halves
  collapse identically, the difference cancels, and the runner reports `mismatch` with an empty
  reddened set on a run that proved nothing. It is the same class as `baseline-uncollected` except
  the suite *did* collect, so the runner cannot refuse it. Measured here on `PROBE-10` and
  `PROBE-11`. The correct route is the hand-measured form (snapshot, byte-exact payload, scoped
  command, restore, `cmp`) — which is what this verification did.
- **Gotchas → probe predictions:** a prediction naming only the guard under test is frequently a
  *subset*. Three probes here (`PROBE-06`, `PROBE-08`, `PROBE-12`) reddened a superset because a
  companion meta-test or corpus test reads the same code. The guard is proven either way; only the
  prediction was wrong. Worth stating beside the existing "incomplete prediction" gotcha, which
  currently only covers the budget-test case.

### New Patterns to Document
- **Child-local single-binary shim directory** (`references/scratch_workspace.py`,
  `_CHILD_SHIM_DIRECTORY_NAME`): when a child must resolve one specific binary ahead of the
  operator's `PATH`, prepend a directory containing only a link to that binary — never the directory
  the binary happens to live in.
- **Two parser instances, pinned by corpus equivalence** (`references/finding_guard.py`,
  `_COMMONMARK` / `_BLOCK_ONLY`): keep the library-preset-pinned instance untouched and derive a
  second one, then assert the two agree over the whole tracked corpus rather than asserting the
  optimization is safe.

## Suggested Memory Updates

- **Verification preference observed:** an expected-effect observable that reads a *host* property
  (`LCR-01`) or a deliberately-unchanged constant (`CR-08`) cannot move however good the fix is.
  When one does not move, check whether the observable was ever capable of moving before treating it
  as a signal — and route the defect to `outcome-review` rather than reopening the card.

## Next step

Run `/impl-guide docs/impl-guides/merged-review-v3-impl-guide-20260816-2154-verify-report-20260817-0106.md medium`
in-package (Goal doc `docs/impl-guides/merged-review-v3-impl-guide-20260816-2154-goal.md`, Parent
cycle `docs/impl-guides/review-cycle-delivery-20260816-2154.md`, floor `medium`, start profile
`default`) to plan `IV-01`.

## Handoff
- Source: `docs/impl-guides/merged-review-v3-impl-guide-20260816-2154.md`, `docs/impl-guides/merged-review-v3-impl-guide-20260816-2154-impl-report-20260817-0035.md`, Previous verification-chain head `none`
- Scope: `docs/impl-guides/merged-review-v3-impl-guide-20260816-2154.md#IMPL-01`, `docs/impl-guides/merged-review-v3-impl-guide-20260816-2154.md#IMPL-02`, `docs/impl-guides/merged-review-v3-impl-guide-20260816-2154.md#IMPL-03`, `docs/impl-guides/merged-review-v3-impl-guide-20260816-2154.md#IMPL-04`, `docs/impl-guides/merged-review-v3-impl-guide-20260816-2154.md#IMPL-05`, `docs/impl-guides/merged-review-v3-impl-guide-20260816-2154.md#IMPL-06`, `docs/impl-guides/merged-review-v3-impl-guide-20260816-2154.md#IMPL-07`, `docs/impl-guides/merged-review-v3-impl-guide-20260816-2154.md#IMPL-08`, `docs/impl-guides/merged-review-v3-impl-guide-20260816-2154.md#IMPL-09`, `docs/impl-guides/merged-review-v3-impl-guide-20260816-2154.md#IMPL-10`, `docs/impl-guides/merged-review-v3-impl-guide-20260816-2154.md#IMPL-11`, `docs/impl-guides/merged-review-v3-impl-guide-20260816-2154.md#IMPL-12`, `docs/impl-guides/merged-review-v3-impl-guide-20260816-2154.md#IMPL-13`, `docs/impl-guides/merged-review-v3-impl-guide-20260816-2154.md#IMPL-14`, `docs/impl-guides/merged-review-v3-impl-guide-20260816-2154.md#IMPL-15`, `docs/impl-guides/merged-review-v3-impl-guide-20260816-2154.md#IMPL-16`, `docs/impl-guides/merged-review-v3-impl-guide-20260816-2154.md#IMPL-17`, `docs/impl-guides/merged-review-v3-impl-guide-20260816-2154.md#IMPL-18`, `docs/impl-guides/merged-review-v3-impl-guide-20260816-2154.md#IMPL-19`, IV-01
- State: `verified`
- Evidence: `bfa1799f10cfdbe72cb6a7bc4325711eaa5274ca`; `python3 -m coverage run --branch -m unittest discover -s tests -t .` → Ran 900 tests, OK; four coverage floors, `finding_guard.py check` (`ok (567 findings, 323 cards, 231 open); compared 547 of 547 artifacts`), payload budget, Ruff format/check, mypy (6 files), shellcheck, and the whole Node 22 block all green; 16 managed revert probes + 5 hand-measured mutations, no inert guard found
- Next: `/impl-guide docs/impl-guides/merged-review-v3-impl-guide-20260816-2154-verify-report-20260817-0106.md medium`
