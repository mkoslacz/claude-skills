# impl-guide optional-argument areas 01-09

On-demand detail for `impl-guide/SKILL.md` `## INPUT`. Read it when a run supplies the severity
filter, `--goal`, or `--runtime-profile promoted`; a run that supplies none of the three never needs
this file. It adds no argument and refuses none that the skill accepts — it states what each of the
three already means, one numbered rule per admitted value or prohibition.

## Severity filter (optional second argument)

1. `critical` — only ❌ critical findings become cards.
2. `medium` — ❌ critical + ⚠️ medium findings become cards.
3. `low` (default) — all findings become cards (existing behavior).

## `--goal` (optional flag, anywhere in the arguments)

4. In addition to the normal guide, emit a **goal handoff package** for Claude Code's built-in
   `/goal` command — so the implement → verify → re-plan loop runs autonomously until a verifiable
   end state.
5. It works with any source: a report path, `conversation`, or just a loose description in the chat.
6. It triggers **Step 7** of the procedure, which owns that package and is the only place it is
   written.

## `--runtime-profile promoted` (optional execution hint, anywhere in the arguments)

7. Record one guide-level `**Start profile:** promoted` when the operator explicitly asks to begin
   standard one rung up; otherwise record `default`. Keep it even with zero standard cards. Project
   the starting profile onto standard cards only.
8. Never derive it from severity, importance, complexity, architecture, or a previous failure. The
   runtime adapter handles failures independently.
9. Reject any other value. The guide records only the runtime-neutral profile; model selection stays
   in `references/runtime-execution.md`.
