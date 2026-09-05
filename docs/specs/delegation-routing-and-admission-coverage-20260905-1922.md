# Specification — delegation routing and admission coverage

**Toolkit version:** 12.0.1
**Target:** /Users/botmateusz/workspaces/claude/claude-skills
**Input:** the operator's own words on 2026-09-05, in this conversation — (1) "napraw ten routing do codexa bo przecież jak się uruchamia cały flow w codexie to jakoś dobrze się routują typy modeli", (2) "popraw delegowanie do codexa bo na pewno się da wybrać model i effort i dać mu agentów", (3) "I co codex dzieli sobie na agenty o różnych modelach? Dobrze działa ta delegacja?", (4) on `F-19`: "czy naprawisz żeby ten blocked nie powtarzał się" — plus the cycle's own records: `docs/cycle-state/review-cycle-delivery-20260904-2130-decisions-20260904-2130.md` (`D-08`, `D-09`), `…-failures-20260904-2130.md` (`F-10`, `F-19`), `references/runtime-execution.md` `## Advisory calibration`, the live `model/list` of the account.
**Status:** draft — not a lifecycle artifact; promotion writes the source report

## Asked for
1. **Model and effort are chosen per card, not pinned once.** Acceptance: a code-owned resolver turns a card's tier and profile plus the account's live `model/list` into one `(model, effort)` pair that agrees with `references/runtime-execution.md` `## Advisory calibration`; `declare` refuses a launch whose pair is not the resolved one unless a recorded degradation reason names why; one exact grant exists per routed model. Read: the OP-01 reading returns a resolver, a declaration-against-table comparison and more than one pinned model.
2. **"Give it agents" — both readings the words carry, each independently checkable.** (a) A guide execution wave with N agents is launched as N concurrent delegated threads with N pairs, N worktrees and N launch contexts, and collected as N+1 captures; read: the OP-02 reading. (b) A delegated root may use Codex's in-session `multi_agent` children with their own pairs, and every child's bytes carry provenance the adapter can read — or the launch refuses the feature; read: the OP-03 reading.
3. **The pre-admission refusal of `F-19` does not recur.** Acceptance: the tool that commits a lifecycle artifact takes the integration capture for that commit itself (OP-04), and both delivery skills require `admitted-state` to pass against HEAD before any verifier is launched (OP-05).

## Proposed (not asked for)
1. **P1 — a `--model-list` mode in `tools/codex_thread.py`** that writes the complete catalogue the launch context needs. Why: round 4 fetched it with an ad-hoc script; a code-owned mode is testable. Cost: one subcommand and its fake-server test, about an hour. **defer** — the resolver in ask 1 must read the live catalogue anyway, so its card decides whether the read is a subcommand or a library call; recorded as an open question, not promoted as its own finding.

## Open questions
- Whether ask 2(b) is closed by **refusing** `multi_agent` on delegated launches or by **binding** child rollouts to the root's writer row. Both satisfy the acceptance condition; the guide chooses by what the daemon exposes (`parentThreadId`, `subAgent*` source kinds) once a child thread has been observed live. Until then the finding names both routes.
- Whether the cycle's round bound (5) is extended so this report's guide runs inside `docs/impl-guides/review-cycle-delivery-20260904-2130.md`, or a new cycle is opened for it. Operator decision, carried to `guide-me`.

## Out of scope
- Any change to `references/runtime-execution.md` `## Advisory calibration` itself — it is the source the resolver reads, not a subject here.
- Remote-control pairing of the Codex daemon (phone visibility): host state the toolkit does not own.
- The two operator-reserved red test modules and the residual `IV` rows of round 4's verification — other routes own them.
