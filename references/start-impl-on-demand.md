# start-impl on-demand detail

Detail moved out of `start-impl/SKILL.md` so that skill stays under its byte target while it carries
the rules that decide whether a run may proceed. Read it only for the section whose condition
`start-impl/SKILL.md` names; it adds no rule, route or gate.

## Progress display

Print this after completing each card (or merged group) and at every guide-execution-wave boundary:

```
IMPL-3 + IMPL-7 (merged — same root cause): Add input validation ✅
  Root cause/Fix: no shared layer → one validator, 5 consumers migrated
  DoD: 3/3 + 2/2 | Tests: 4 new, all passing | Files: exact paths
  Warning: same separate two-occurrence pattern at exact paths
  Walk: 5 bullets → 5 rows (2 match; 1 green-control gap; 1 cited, not covered; 1 unnameable) | 1 unnameable → deviations

Progress: 5/7 done | Wave 1: 5/5 | Wave 2: 0/2
✅ IMPL-1, IMPL-2, IMPL-4, IMPL-3+7
⏳ IMPL-5, IMPL-6
```

Status: ✅ implemented/tests pass; 🔄 in progress; ⏳ waiting; ❌ failed; ⏸️ user-paused.
