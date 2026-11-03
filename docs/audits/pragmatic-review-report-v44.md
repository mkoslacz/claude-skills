# Pragmatic Review — v44

## Review moment
- **Date:** 2026-11-03 09:20:31
- **Branch:** claude/delivery-overhead-cuts-20261013
- **Commit:** 31cca7e92b1488a9e87f5e80c8d77cd26baebbf1 — docs: pragmatic review v43 — three consumer-reported refusal and display texts
- **Scope:** `tools/evidence_retention.py` (`sweep`, its CLI and `close`), `tools/codex_wave.py` `prune_writers` as the sweep calls it, and `session-wrap-up/SKILL.md` `### Work root sweep`. Limited to six defects the session "Sweep szallas+asystent" reported on 16.11.1 after dry sweeps of 21 checkouts on the `szallas-apps-master` host (2026-11-02/03), with the dry-run JSON in `/private/tmp/claude-501/-Users-botmateusz-workspaces-szallas-apps-master/c1b0284b-3d76-4968-ac71-55360f46f9fe/scratchpad/dry/`
- **Reviewer:** Claude (pragmatic-review skill)
- **Toolkit version:** 16.11.1

## Summary

The sweep's retention rules did what they were written to do: every run they kept had a named reason, and nothing live was removed. Two defects are real and small. First, `--repo` does not choose the roots (read from code; the reporting session worked around it with `cd`), because they are fixed from the working directory when the module is imported. Second, a repository with no local `main` fails with a `git merge-base` error that does not name `--upstream`. The other four reports ask for new machinery: a lifecycle state for waves, a registry of consumer roots, a closure rule for Claude sessions and a frozen apply plan. Each would hold or delete bytes on a rule nobody has yet seen fail. The `--apply` race has no recorded loss, and the runbook already forbids sweeping while a wave is in flight. The largest honest subtraction is to drop the import-time working-directory input from the CLI.

## Findings

| ID | Area | Severity | Location | Price | Breaks if removed | Recorded justification | Proposed subtraction |
|----|------|----------|----------|-------|-------------------|------------------------|----------------------|
| CR-01 | 5 | ⚠️ med. | `tools/evidence_retention.py` `main`, `roots = args.root or DEFAULT_ROOTS` for `sweep`, `list` and `prune`, with `DEFAULT_ROOTS = _default_roots()` computed from `Path.cwd()` at import | Every `sweep --repo X` run outside X silently skips X's `.plumbrule/tmp.noindex/evidence` and `waves` and sweeps only the legacy roots. Read from code, not measured as a loss: the szallas session ran `sweep --repo .` inside each of its 21 checkouts, and its session note records the workaround "wejdź do X (`cd X`), bo inaczej sweep pominie work root X". `session-wrap-up/SKILL.md` documents exactly `sweep --repo <primary checkout>`, with no `cd` and no `--root`. The `sweep()` function has the same `DEFAULT_ROOTS` fallback | Nothing. `_default_roots(repo)` already takes the repository. The working directory only ever served as a stand-in for it | `a94b29c2` ("default roots name the project's evidence and waves roots first") added the cwd default before `sweep` and `--repo` existed. No record says the roots should follow the working directory rather than `--repo`; searched `git log -S'DEFAULT_ROOTS = _default_roots()'` | When `--repo` is given and `--root` is not, use `_default_roots(args.repo)` in `main` and in `sweep()`'s fallback; keep `DEFAULT_ROOTS` only for a call with neither. No new option |
| CR-02 | 5 | 💡 low | `tools/codex_wave.py` `_is_ancestor`, the refusal `CODEX_WAVE_PRUNE_ANCESTOR: git merge-base refused: …` as reached through `sweep --upstream main` | One failed sweep per repository whose default branch is not a local `main`. Measured on `mobile-api-review-20261006/litro-sym2023` (`origin/HEAD` is `refactor/mobile-api-symfony`): the sweep stopped with `CODEX_WAVE_PRUNE_ANCESTOR` from `git merge-base` (the session note: "`merge-base` na nieistniejącym refie rzuca `CODEX_WAVE_PRUNE_ANCESTOR`"), and the session found `--upstream origin/refactor/mobile-api-symfony` by reading the source. Three more checkouts on that host needed the same flag (`_status.txt`) | Nothing. The refusal is correct, because a missing upstream must not read as "unique, keep" or as "merged, remove". Only its text gains the option name | `c86d9a42` (`codex_wave.py close --prune`, 2026-09-06) wrote it for a round's own repository, where `main` exists; `sweep` reused it in 16.11.0 with a `main` default. Searched `git log -S'CODEX_WAVE_PRUNE_ANCESTOR'` | Append `; pass --upstream <the branch this repository's work merges into>` to that one message. Neither the default nor the check changes |

## Expected effects

| Finding | Observable | Read how | Value at emission |
|---|---|---|---|
| `docs/audits/pragmatic-review-report-v44.md#CR-01` | `sweep --repo X` with no `--root`, run from a working directory outside X, includes X's work-root `evidence` and `waves` directories in its `roots` | From the repository root: `python3 -m unittest tests.test_evidence_retention.EvidenceRetentionTests.test_sweep_without_root_reads_the_roots_of_its_repo_not_the_cwd`. The observable is the exit status of a test the card writes over the real CLI in a subprocess started outside the fixture repository | `FAILED (errors=1)` at `31cca7e92b1488a9e87f5e80c8d77cd26baebbf1`; the test is absent |
| `docs/audits/pragmatic-review-report-v44.md#CR-02` | `prune_writers` against an upstream ref that does not exist refuses with a message naming `--upstream` | From the repository root: `python3 -m unittest tests.test_codex_wave.CodexWavePruneTests.test_a_missing_upstream_ref_names_the_upstream_option`. The observable is the exit status of a test the card writes over a fixture repository without `main` | `FAILED (errors=1)` at `31cca7e92b1488a9e87f5e80c8d77cd26baebbf1`; the test is absent |

## Priced and kept

| Subject | Price | Why it stays | Evidence |
|---|---|---|---|
| `close`'s `cycle_complete: true` requirement and the `not-closed`/`active-state` hold (D3) | On the szallas host 39 of 54 legacy runs stay `not-closed`. Here, c17 (16.7.0, released by G-97 without a complete cycle) needed the tool's own `_mark_closed` called in-process on the operator's word on 2026-11-03 before `prune` freed 2.69 GB | The hold is the rule that keeps a live run from being pruned. A run whose cycle never completed is exactly the run the rule cannot tell from a live one; the operator closed c17 by decision, which is the right owner for that call | `CLAUDE.md` 16.7.0 (`tools/evidence_retention.py` "keeps every run a cycle still needs"); `AI/Current-State.md` 2026-11-03 |
| The `unattributed` hold in `sweep` (D3) | 24 runs on the szallas host | It applies only to `sweep`, the unattended wrap-up route, outside the work root. `list`/`prune --root <dir>` still classify such a run by its own reasons, so an operator who knows the owner has a route | `tools/evidence_retention.py` `sweep` (`not root.is_relative_to(work_root_path)`) |
| `--apply` reclassifying instead of applying the dry run (D6) | A process-held worktree whose holder exits between the dry run and `--apply` loses its `open-handle` reason | No loss is recorded. The hold set re-read at apply is fresher than a saved plan, which would itself go stale. `session-wrap-up/SKILL.md` already says "Never run the sweep while a wave of this repository is in flight … or while a protected owner runs" | dry-run `szallasappsource.json`: `nop-figma-parity-20261102` kept as `open-handle` |

## Additive recommendations found and dropped

- A closed state and a repository declaration written by every `close-round`, plus a migration for old waves (D3): new lifecycle state. `close` already closes a guide's waves runs when the cycle completes.
- A registry of consumer roots, or forcing every consumer tool to write under `root <kind>` (D4): new state and enforcement. Since 16.11.0 the toolkit's own runs land under the work root. `outputs/cycle-runs` and `evidence-20261008` are directories that consumer sessions chose, and `list`/`prune --root <dir>` reaches them when their children are runs.
- A "closed Claude session" rule for `/private/tmp/claude-501` (D5): that directory belongs to the harness, not to toolkit evidence. Pointing `--root` at it classifies sessions as runs they are not, and keeping all 40 is the safe answer.
- `--plan <dry.json>` or protecting worktrees named by an open cycle (D6): an addition. Kept above.
- Defaulting `--upstream` to `origin/HEAD` (D2): a resolution step whose answer differs per clone. CR-02 names the option instead.

## Handoff
- Source: `operator request`
- Scope: `CR-01`, `CR-02`
- State: `reviewed`
- Evidence: `31cca7e92b1488a9e87f5e80c8d77cd26baebbf1`
- Next: `/impl-guide docs/audits/pragmatic-review-report-v44.md low`
