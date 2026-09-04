*plumbrule v12.0.1*

# Decision register — review-cycle delivery 20260904-2130

**Cycle plan:** `docs/impl-guides/review-cycle-delivery-20260904-2130.md`
**Record rules:** append-only; written at the moment the deferral is taken; complete or not written
(an entry naming no operator question, or no re-test command, is refused at write time); empty is a
normal outcome. **Read back by the loop: yes** — every entry's re-test command runs at each round
boundary (`R8`), and an item whose precondition has become satisfiable is finished that round.
**`guide-me` threshold:** 6 entries (`R11`) — at six the walkthrough is emitted and the run continues.

Four of the five operator gates defer in continuous mode; the non-converging-subject gate stops.

| # | Gate / card ref | The exact question | Conservative default held while unanswered | Re-test command | Status |
|---|---|---|---|---|---|
| D-01 | `docs/audits/operator-findings-20260904-2115-session-close-what-is-not-yet-planned.md#OP-01` | Is delegated implementation permitted, and if so which sandbox value may a writing delegated launch pin? | **Answered in-chat by the operator on 2026-09-04 21:28**, verbatim: "Delegate card execution to Codex at every tier — /start-impl launches Codex for implementation and fix rounds. The orchestrating session keeps three things and delegates none: it authors every guide, it commits, and it verifies." and "Delegated implementation is not currently runnable and making it so is the cycle's first card." Held default before that answer would have been: no writing grant, no delegated implementation. | `python3 -c "import json,pathlib,re;allow=[a for a in json.loads(pathlib.Path('.claude/settings.json').read_text())['permissions']['allow'] if 'codex exec' in a];sb=[re.search(r'--sandbox (\S+?)\*?\)',a).group(1) for a in allow if '--sandbox' in a];print({'codex_grants':len(allow),'pinned_sandboxes':sb,'any_can_write':any(s!='read-only' for s in sb)})"` | answered — carded as the cycle's first card |
