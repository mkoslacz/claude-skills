# Pragmatic Review — v47

## Review moment
- **Date:** 2026-11-03 11:59:30
- **Branch:** claude/delivery-overhead-cuts-20261013
- **Commit:** d7179f7cecd3395f9e1aee9e4589ce2f7fabc8f9 — docs: 16.12.0 cycle — Codex delegation X-09 and the five-root admission G-155
- **Scope:** `brain-memory/setup/doctor.sh` line 5 (`SETUP_DIR`), line 157 (`TOOLKIT_ROOT`) and line 229 (`root` in `check_session_quality`, the caller of the provenance reader `session_quality.py validate --repo-root`). Limited to one defect that the session "plumbrule-1611-review-cycle" reported on 2026-11-03: through the installed skill symlink the toolkit root resolves to `~/.claude/skills`, so every `repo:claude-skills@…` provenance ref fails `repository-not-git`
- **Reviewer:** Claude (pragmatic-review skill)
- **Toolkit version:** 16.11.1

## Summary

The report is correct, and I re-measured both readings. `doctor.sh` resolves its own directory twice, in two modes. Line 5 uses a logical `pwd`, which keeps the symlinked path `~/.claude/skills/brain-memory/setup`. Lines 157 and 229 then `cd` to `$SETUP_DIR/../..`. Bash's default logical `cd` folds `..` as text before it resolves anything, so `pwd -P` runs too late and returns `~/.claude/skills`, which is not a Git repository. Making line 5 physical leaves one resolution mode, and both derivations then reach the checkout. The fix is one token, needs no new option, and fits the inline-repair bound. Run through the symlink, the prototype test fails before the fix and passes after it. The two test modules that reach `doctor.sh` stay green: 98 tests, `OK`.

## Findings

| ID | Area | Severity | Location | Price | Breaks if removed | Recorded justification | Proposed subtraction |
|----|------|----------|----------|-------|-------------------|------------------------|----------------------|
| CR-01 | 6 | 💡 low | `brain-memory/setup/doctor.sh` line 5, `SETUP_DIR="$(CDPATH= cd -- "$(dirname -- "${BASH_SOURCE[0]}")" && pwd)"`, read by `TOOLKIT_ROOT` (line 157) and by `check_session_quality`'s `root` (line 229) | One false `FAIL` measured 2026-11-03. `bash ~/.claude/skills/brain-memory/setup/doctor.sh --session-quality --note 2026-11-02-2130-claude-plumbrule-16111-wydanie.md` prints `FAIL … provenance repository-not-git: change:repo:claude-skills@0cec220d:tools/wave_driver.py` and exits 1. The same command through `/Users/botmateusz/workspaces/claude/claude-skills/brain-memory/setup/doctor.sh` exits 0, with `WARN sesje: provenance unresolved/partial: 1`. Every installed-path run fails each note that cites a toolkit commit. The documented routes avoid it only through a "this file's real path" instruction (`session-wrap-up/SKILL.md` step 4, `brain-memory/SKILL.md` `<resolved-toolkit>`), which the reporter's run did not follow | Nothing. `SETUP_DIR` is read by `. "$SETUP_DIR/lib.sh"`, `$SETUP_DIR/profile.py` and the two `../..` derivations, and each of them works the same on the physical path. `setup.sh:6` and `uninstall.sh:5` share the logical form but derive no `../..` | None for the logical mode. `620285f3` (2026-08-03, the `lib.sh` extraction) added line 5 with no stated reason. `0305e1a2` (2026-09-10, "validate memory YAML provenance") added lines 157 and 229 with `pwd -P`, so its intent was the physical checkout, which line 5 defeats. Searched `git log -S'pwd -P' -- brain-memory/setup/doctor.sh`, `git log -S'cd -- "$(dirname -- "${BASH_SOURCE[0]}")" && pwd)' -- brain-memory/setup/`, and `CLAUDE.md`/`docs/pipeline-notes.md` for `pwd -P`, logical paths or symlinks: no recorded failure that a logical `SETUP_DIR` guards against | Line 5's `pwd` becomes `pwd -P`, one token in one hunk. Lines 157 and 229 then resolve the checkout from either path. No new option, no other edit. Add the one test below, to the existing module that already runs `doctor.sh` |

## Expected effects

| Finding | Observable | Read how | Value at emission |
|---|---|---|---|
| `docs/audits/pragmatic-review-report-v47.md#CR-01` | `doctor.sh --session-quality --note`, run through a symlinked `skills/brain-memory -> <checkout>/brain-memory`, reads a `change:repo:claude-skills@<HEAD>:brain-memory/setup/doctor.sh` provenance ref against the checkout. It prints no `FAIL` line and exits 0 | From the repository root: `python3 -m unittest tests.test_brain_memory_contract.SessionQualityBehaviourTests.test_doctor_through_an_installed_skill_symlink_reads_the_toolkit_repository`. The observable is the exit status of a test the card writes over the real `doctor.sh`, run as a `bash` subprocess through the symlink with a throwaway `--target-home` config and vault. Its revert probe: with line 5's `pwd` restored, it fails on `FAIL sesja …: provenance repository-not-git` | `FAILED (errors=1)` at `d7179f7cecd3395f9e1aee9e4589ce2f7fabc8f9`; the test is absent |

## Priced and kept

| Subject | Price | Why it stays | Evidence |
|---|---|---|---|
| Line 229's `root=…` re-derivation, which duplicates `TOOLKIT_ROOT` (line 157) | One line; with line 5 physical the two give the same value | Removing it is a second hunk outside the reported defect and the inline bound. It is harmless once line 5 is physical | `grep -n 'pwd' brain-memory/setup/doctor.sh` → lines 5, 157, 229 |
| The logical `pwd` in `setup.sh:6` and `uninstall.sh:5` | One token each | Neither script derives `$SETUP_DIR/../..`, so the logical path changes no reading | `grep -n 'BASH_SOURCE\|\.\./\.\.' brain-memory/setup/setup.sh brain-memory/setup/uninstall.sh lib.sh` matches only the two `SETUP_DIR` lines |
| The "this file's real path" instruction in `session-wrap-up/SKILL.md` and `brain-memory/SKILL.md` | A clause on two mandatory-path files | After CR-01 it no longer carries `doctor.sh`, but other resolutions in the same skills still use it (Phase 1b's `finding_guard.py`), and editing a mandatory-path file moves the recorded context figures | `session-wrap-up/SKILL.md` lines 45, 262, 293 |

## Additive recommendations found and dropped

- A `--toolkit-root` option or a repository-root fallback inside `session_quality.py`: a new interface for a one-token resolution defect. The brief's candidate was "no new option", and it holds.
- A warning when `doctor.sh` is run through a symlink: new behaviour, made unnecessary by CR-01.

## Handoff
- Source: `operator request`
- Scope: `CR-01`
- State: `reviewed`
- Evidence: `d7179f7cecd3395f9e1aee9e4589ce2f7fabc8f9`
- Next: `/impl-guide docs/audits/pragmatic-review-report-v47.md low`
