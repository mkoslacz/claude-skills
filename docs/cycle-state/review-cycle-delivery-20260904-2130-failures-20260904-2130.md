*plumbrule v12.0.1*

# Failure register — review-cycle delivery 20260904-2130

**Cycle plan:** `docs/impl-guides/review-cycle-delivery-20260904-2130.md`
**What belongs here:** a guard failure observed reaching the loop — a check that passed while the
property it names did not hold. Each entry names the guard, the property it was meant to hold, the
reading that showed it silent, and the artifact or commit it was observed against.
**Record rules:** append-only; written at the moment of observation; complete or not written; empty
is a normal outcome, never a missing artifact. **Read back by the loop: no** — this is data only,
read by `session-learnings`' classification lens and by nothing that decides anything here.

| # | Guard | Property it was meant to hold | The reading that showed it silent | Observed against |
|---|---|---|---|---|
| F-01 | the orchestrator's own parked-delivery read at `O(0)` (`git branch --no-merged HEAD` refined by `R14/P7`) | that a branch whose unique commit introduces a path absent at `HEAD` is genuinely parked work | The first reading used `for f in $files` in zsh, which does not word-split an unquoted variable, so the whole newline-joined list was passed to `git cat-file -e "HEAD:$f"` as one path. Every file therefore read `ABSENT_AT_HEAD`, and the loop reported 14 branches as carrying unlanded work. The control that exposed it: `git cat-file -e HEAD:CLAUDE.md` returned exit 0 on its own. Re-read with `while IFS= read -r f`, **zero** files are absent at `HEAD`. | commit `fab9d73`, this cycle's `O(0)` observation |
