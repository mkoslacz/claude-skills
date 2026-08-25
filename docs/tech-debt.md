# Tech debt backlog

Low-impact and cosmetic items moved out of `CLAUDE.md` > Known Issues & Tech Debt
so that list stays at the ~10 things a fresh session actually needs. Nothing here
is a reviewed finding — these have never been observed by a review, so
`/impl-guide` cannot plan them until one does.

Read open work with `python3 references/finding_guard.py open --root .`,
never from this file.

## Skills

- **`session-wrap-up/SKILL.md` loaded via the skill system may show stale text
  until the symlink cache refreshes.** The file itself is correct — cosmetic
