# Pragmatic Review — v38

## Review moment
- **Date:** 2026-11-01 09:52:00
- **Branch:** claude/delivery-overhead-cuts-20261013
- **Commit:** 9f5e24fe564a4f66c36439efe1276667a7bab196 — docs: pragmatic review v37 — consumer reports and work-root cleanup prerequisites
- **Scope:** The operator's follow-up of 2026-11-01 to `docs/audits/pragmatic-review-report-v37.md`, which remains in force with its five findings. The follow-up asks for four things:
  1. Carry the remaining collected consumer report as a finding.
  2. Carry the operator's three requirements as findings rather than as routed additions.
  3. Bring the evidence roots into the project as well, designed sensibly as one ignored Plumbrule temporary directory.
  4. Delete the tests-review v3 and layered-gate branches.

  The operator carried out the last item on 2026-11-01:
  - local `wip/layered-gate-tests` was deleted; it was at `09ee49a551045951806a55278d0c2e79411a5c02`;
  - local and `origin` `codex/round12-toolkit-repairs` were deleted; they were at `5c1ed724be3a6683e807b1136da87aab51223fe8`;
  - their v37 `Priced and kept` row is therefore settled, and their findings are not admitted.
- **Lens note:** This lens never adds by construction. The operator directed that the three requirements be carried as findings, so each row below states its addition and prices it like any other row. Each row's proposed change is the cheapest measured shape: one root replaces many, one sentence, and one existing tool reused.
- **Reviewer:** Claude (pragmatic-review skill)
- **Toolkit version:** 16.10.0

## Summary

Toolkit-made checkouts and evidence currently live in at least five kinds of place outside any project:
- sibling directories of the repository;
- `/tmp`;
- two `~/.local/share/plumbrule` roots;
- worktrees registered from evidence directories;
- harness branches.

Nothing sweeps them, so they accumulate: 35 outside worktrees, 1.7 GB of sibling directories, 85 `/tmp` entries, and 18.1 GB of evidence. The cheapest shape that meets the operator's three requirements has three parts:
- One resolver puts every persistent checkout, clone, scratch directory and evidence run under `<primary checkout>/.plumbrule/tmp.noindex/`. The resolver keeps that directory out of Git through the repository's own `.git/info/exclude`, so no consumer repository gains a tracked change.
- `/session-wrap-up` sweeps that one directory with the existing `tools/evidence_retention.py`.
- `review-cycle` asks one yes/no question at its end, paid for by v37 `CR-04`.

Legacy roots are not migrated. Committed reports cite absolute paths inside them, so they are only read and pruned until empty. The remaining consumer report, the single-card-base provenance jump, becomes a low finding: its trigger on current code is narrower than reported and is not reproduced here.

## Findings

| ID | Area | Severity | Location | Price | Breaks if removed | Recorded justification | Proposed subtraction |
|----|------|----------|----------|-------|-------------------|------------------------|----------------------|
| CR-01 | 6 | 💡 low | `tools/worker_terminal_record.py` `_writer_provenance`, the branch that replaces the admitted base with `newest_card_base` when `lifecycle_apart(root, oldest_card_base, newest_card_base)` holds | **Reported by asystent-2 on 2026-10-30 21:44 (16.8.3, `b3d83e6`, I0b-1 attempt 3).** A wave with one card base plus an integration-only gap collection: `oldest_card_base == newest_card_base`, and `lifecycle_apart(x, x)` is vacuously `True` because the diff is empty and `all([])` holds. The base therefore jumps past the gap, and before-verifier refused with `admitted tree changed paths differ from terminal writer union`. At `9f5e24fe`, `lifecycle_apart(Path('.'), HEAD, HEAD)` still prints `True`. The same collection set passed on 16.9.0 (asystent-2, 2026-10-30 22:00), so the surviving trigger is a gap path that a later commit changes again. That trigger is not reproduced here. | Nothing. Same-commit `True` stays for `terminal_owner.py:1825` and `wave_driver.py:4751`, which need it. | none for the jump itself; `git log -S newest_card_base -- tools/worker_terminal_record.py` returns only `2c12019a` (2026-10-23, "sibling runs whose bases differ only by the round's own record close together"), whose case is two **different** bases | Replace the vacuous jump with `oldest_card_base != newest_card_base and lifecycle_apart(...)`, one condition at the caller. |
| CR-02 | 4 | ⚠️ med. | Persistent checkout and scratch sites outside any project. **Code:** `git worktree add` in `tools/wave_driver.py:337` and `tools/codex_wave.py:321`; `git clone --shared` in `tools/wave_driver.py:4258,5423`, `tools/codex_wave.py:1884` and `tools/round_evidence.py:4944`; process-outliving `mkdtemp` in `tools/protected_workspace.py:189` and `tools/codex_wave.py:2067`. **Prose:** the instructions that put consumer `git clone --shared` copies and agent scratch "into a temp dir". | **Measured on this repository's shared Git directory and host.** 35 of 73 registered worktrees lie outside the primary checkout. The 19 sibling directories `~/workspaces/claude/claude-skills-*` and `toolkit-*` hold 1.7 GB. `/tmp/plumbrule*` and `/tmp/asys*` hold 85 entries and 136 MB. asystent-2's 2026-11-01 note records `rm /tmp/asys-int-A.*` as blocked by permissions. The only in-project precedent is the harness's `.claude/worktrees/`: 37 registered, kept out of Git by the tracked `.gitignore` line "Claude Code agent worktrees are ephemeral harness state, never history". | Readers that walk the filesystem rather than Git: ruff respects ignore files, mypy reads only `files = ["tools", "references", "tools/codex"]`, `finding_guard` reads only the declared audit roots, and the runner discovers `tests/`. The next cycle confirms each with a nested clone present. `git clean -fdx` would now reach this state. | Operator requirement 2026-11-01 ("każde worktree, clone itp było tworzone w katalogu projektu (nie obok, nie w tempie)"). Kept outside by recorded constraint: auto-deleted `TemporaryDirectory` contexts, which leave no residue, plus `references/scratch_workspace.py`'s Unix-socket paths ("resolves to 56 B") and `tools/terminal_owner.py`'s `/tmp/claude-<uid>` CLI fallback. | Replace the scattered defaults with one resolver: `<dirname(git-common-dir)>/.plumbrule/tmp.noindex/<kind>/<owner>`, where kind is `worktrees`, `clones` or `scratch`. Resolving through the primary checkout gives every linked worktree one root. The resolver appends `/.plumbrule/tmp.noindex/` to `.git/info/exclude` once, idempotently. `.noindex` keeps Spotlight off, as the existing `records.noindex` does. Every site above calls the resolver, and the prose names it instead of a temp dir. |
| CR-03 | 4 | ⚠️ med. | `tools/evidence_retention.py` `SHARE`, `DEFAULT_ROOTS` and `DEFAULT_WAVES_ROOT`, plus the orchestrator convention that places a cycle's evidence root `E` under `~/.local/share/plumbrule/delivery-evidence/<cycle>/` | `du -sh` reads 15 GB in `delivery-evidence` and 3.1 GB in `waves`, held in one host-wide directory with no project owner. Evidence for this toolkit, asystent-2 and Litoralul is mixed in one place. Clones inside it are registered as worktrees of this repository: four under `c19-20261027/records.noindex/*/worktrees/`. | Committed reports cite absolute legacy evidence paths, for example v33's `R33 = …/delivery-evidence/c20-20261030/v33/`. Moving the legacy roots would turn those citations into dead paths, so they are not migrated. | Operator requirement 2026-11-01 ("repozytoria dowodów też do projektu … jako gitignore katalog temp plumbrule"). `CLAUDE.md`'s "Keep generated caches outside the repository when practical" is superseded for evidence by that decision. | New evidence and wave runs go to `<primary checkout>/.plumbrule/tmp.noindex/evidence/<cycle>/` and `…/waves/`, through the same resolver as `CR-02`. `DEFAULT_ROOTS` becomes the project root first, with the two legacy roots read and pruned only until empty. No copy or move of existing evidence. The `CLAUDE.md` sentence is narrowed to linter and type-checker caches. |
| CR-04 | 7 | 💡 low | `review-cycle/SKILL.md` `## Termination`, the terminator report | At `9f5e24fe`, `review-cycle/SKILL.md` contains `/session-wrap-up` 0 times. A finished cycle never offers it, and the 16.10.0 session wrote its vault note by hand after the release. The sentence costs about 150 B in a file 8 B under its target, so it depends on v37 `CR-04`. | Nothing | Operator requirement 2026-11-01 ("po końcu każdego cyklu proponować na tak/nie session wrap up") | One sentence in the terminator report: ask a yes/no question whose yes runs `/session-wrap-up`. No new state and no automatic run. |
| CR-05 | 4 | ⚠️ med. | `session-wrap-up/SKILL.md` | At `9f5e24fe`, `session-wrap-up/SKILL.md` contains `evidence_retention.py` 0 times. Nothing in a session's end removes what the session created. The residue measured in `CR-02`, `CR-03` and v37 `CR-03` accumulates for that reason. | Nothing. The sweep reuses `tools/evidence_retention.py`, whose retention rule already keeps every run that a cycle still needs: open state files, open handles, citations and unregenerable checkouts. | Operator requirement 2026-11-01 ("session wrap up sprawdzał te klony, tempy, worktree które już są niepotrzebne i je usuwał") | One step in `/session-wrap-up`:<br>1. Run `evidence_retention.py list`, then `prune`, over the project root from `CR-02` and `CR-03` and the legacy roots.<br>2. Run `git worktree prune`.<br>3. Remove clean worktrees of closed runs, and delete `worktree-wf_*` branches of closed runs. Keep and report anything dirty.<br><br>Never touch another branch pattern (for example `codex/spa-signer-override-20261015`), an untracked user file or a consumer repository. No new state store. |

## Expected effects

| Finding | Observable | Read how | Value at emission |
|---|---|---|---|
| `docs/audits/pragmatic-review-report-v38.md#CR-01` | Whether a wave with one card base and an older integration-only gap collection keeps the gap's base in writer provenance | `python3 -m unittest tests.test_worker_terminal_record.NetZeroWriterUnionTests.test_one_card_base_keeps_the_gap_collection_base` — run from the repository root. The observable is unittest's own result line, an exact structural reading. | At `9f5e24fe`: `FAILED (errors=1)`, because the test is absent. |
| `docs/audits/pragmatic-review-report-v38.md#CR-02` | Whether every persistent worktree, clone and scratch directory the toolkit creates lands under `<primary checkout>/.plumbrule/tmp.noindex/`, and whether that directory is excluded through `.git/info/exclude` | `python3 -m unittest tests.test_wave_driver.WorkRootTests.test_persistent_checkouts_land_under_the_project_work_root` — run from the repository root. The observable is unittest's own result line, an exact structural reading. | At `9f5e24fe`: `FAILED (errors=1)`, because the test is absent. |
| `docs/audits/pragmatic-review-report-v38.md#CR-03` | The evidence roots `evidence_retention` reads by default | `python3 -c "import sys;sys.path.insert(0,'.');from tools import evidence_retention as e;print([str(p) for p in e.DEFAULT_ROOTS])"` — run from the repository root; an exact structural reading of the tuple. | At `9f5e24fe`: `['/Users/botmateusz/.local/share/plumbrule/delivery-evidence', '/Users/botmateusz/.local/share/plumbrule/waves']` |
| `docs/audits/pragmatic-review-report-v38.md#CR-04` | Occurrences of `/session-wrap-up` in `review-cycle/SKILL.md` | `python3 -c "import pathlib,sys;print(pathlib.Path(sys.argv[1]).read_text().count('/session-wrap-up'))" review-cycle/SKILL.md` — run from the repository root. proxy: the literal substring `/session-wrap-up` anywhere in the file; negative control: `impl-guide/SKILL.md` → 0 (executed) | At `9f5e24fe`: `0` |
| `docs/audits/pragmatic-review-report-v38.md#CR-05` | Occurrences of `evidence_retention.py` in `session-wrap-up/SKILL.md` | `python3 -c "import pathlib,sys;print(pathlib.Path(sys.argv[1]).read_text().count('evidence_retention.py'))" session-wrap-up/SKILL.md` — run from the repository root. proxy: the literal substring `evidence_retention.py` anywhere in the file; negative control: `impl-guide/SKILL.md` → 0 (executed) | At `9f5e24fe`: `0` |

## Priced and kept

| Subject | Price | Why it stays | Evidence |
|---|---|---|---|
| The legacy evidence roots `~/.local/share/plumbrule/delivery-evidence` and `waves` | 18.1 GB | Committed reports cite absolute paths inside them, and a move would leave those citations dead. They shrink only through `evidence_retention.py prune` as cycles close. | v33's `R33` path; `du -sh` |
| Auto-deleted temporaries and the two bound `/tmp` sites | see v37 `Priced and kept` | They leave no residue, or their location is fixed by a socket-length or CLI constraint. | v37 |
| A tracked `.gitignore` line instead of `.git/info/exclude` | One tracked line per repository | Not chosen. It would modify every consumer repository's tracked files, and `info/exclude` covers every worktree of one repository without any commit. | `git rev-parse --git-common-dir` resolves one `info/exclude` for all worktrees |

## Additive recommendations found and dropped

none. At the operator's direction, the three requirements are carried as `CR-02` to `CR-05` instead of being dropped.

## Handoff
- Source: `operator request 2026-11-01 (follow-up to docs/audits/pragmatic-review-report-v37.md); asystent-2 report 2026-10-30`
- Scope: `CR-01`, `CR-02`, `CR-03`, `CR-04`, `CR-05`
- State: `reviewed`
- Evidence: `9f5e24fe564a4f66c36439efe1276667a7bab196`
- Next: in a new session, `/review-cycle` delivery over `docs/audits/pragmatic-review-report-v37.md` and `docs/audits/pragmatic-review-report-v38.md`, then `/impl-guide`
