# Version Display

Shared procedure for every skill. Run it once, at the start of the run.

## Procedure

1. Read `version.txt` from this skill's repo root — resolve it via this
   file's real path → parent directory → that directory's parent (the repo
   root) → `version.txt`. This file sits inside `references/`, one level
   below the repo root, so reaching it takes two hops up — the same
   derivation `references/lineage-v4.py` uses:
   `Path(__file__).resolve().parents[1]`. The skill is reached through a
   symlink, so the real path is what finds the repo; the working directory is
   the *target* project and does not hold it.
2. Display the version at this skill's display target. Each skill names its own
   target on the line that cites this file.
3. If the resolution fails, say so once and continue. A missing version never
   blocks a run.

## What it is not

That `version.txt` is the **toolkit's** own file. It is never a signal about the
target project, its maturity, or its graph — the target's version, if it has
one, lives in the target's own manifest.
