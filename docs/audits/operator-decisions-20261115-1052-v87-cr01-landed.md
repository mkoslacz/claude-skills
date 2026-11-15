# Operator decisions — v87 CR-01 repaired inline and closed landed

**Generated:** 2026-11-15 10:52:00
**Source:** `docs/audits/operator-decisions-20261115-1047-16-12-14-scope-and-repo-inventory.md#G-246` (Mateusz, "all-recommended", D5-A, 2026-11-15): v87 CR-01 by inline repair, closed `landed`
**Target:** `/Users/botmateusz/workspaces/claude/claude-skills-overhead-cuts`, branch `claude/delivery-overhead-cuts-20261013`, head `9885b6a016abd4f4b092dc4d124ab776d2e0cfa8`

## Decisions

| Decision | Question | Answer | Approved scope | Operator | Status |
|---|---|---|---|---|---|
| G-249 | Closure of `docs/audits/pragmatic-review-report-v87.md#CR-01` after its inline repair | repaired inline and closed `landed` | The inline commit below and its `landed` row | Mateusz (G-246; inline-repair authorization `docs/audits/operator-findings-20261030-1233-inline-repair-and-opus-high.md#OP-01`) | approved |

## Finding decisions

| Finding | Decision | Confirmed by | Reason | Revisit when | Delivery commit | Read how | Value at decision |
|---|---|---|---|---|---|---|---|
| `docs/audits/pragmatic-review-report-v87.md#CR-01` | landed | Mateusz (G-246; inline-repair authorization `docs/audits/operator-findings-20261030-1233-inline-repair-and-opus-high.md#OP-01`) | landed (G-249): `impl-guide` Step 2 items 1 and 2 now read the dependency manifest and make new code follow repo-wide conventions, not a module's own; byte-neutral on a mandatory path | a delivered guide again copies a changed module's own convention that the rest of the repository does not follow | `9885b6a016abd4f4b092dc4d124ab776d2e0cfa8` | From the toolkit root: `python3 -c 't=open("impl-guide/SKILL.md",encoding="utf-8").read();s=t.index("\n### Step 2: Understand the project context\n");e=t.index("\n### Step 3:",s);print([l for l in t[s:e].split("\n") if l[:3] in ("1. ","2. ")])'`; proxy: the lines of the Step 2 section, between its whole-line heading and the next `### Step 3:` heading located with `str.index`, whose first three characters are `1. ` or `2. `; negative control: the same command with `impl-verify/SKILL.md` in place of `impl-guide/SKILL.md` → `ValueError: substring not found`, exit 1 | At `9885b6a016abd4f4b092dc4d124ab776d2e0cfa8^`: `['1. Read README, CLAUDE.md, directory structure.', '2. Understand patterns and conventions — new changes must respect them.']`. At `9885b6a016abd4f4b092dc4d124ab776d2e0cfa8`: `['1. Read README, CLAUDE.md, dependency manifest, structure.', "2. New code follows repo-wide conventions, not a module's own."]` |

## Handoff
- Source: `docs/audits/pragmatic-review-report-v87.md`
- Scope: `docs/audits/pragmatic-review-report-v87.md#CR-01`
- State: `reviewed`
- Evidence: `9885b6a016abd4f4b092dc4d124ab776d2e0cfa8`
- Next: `none`
