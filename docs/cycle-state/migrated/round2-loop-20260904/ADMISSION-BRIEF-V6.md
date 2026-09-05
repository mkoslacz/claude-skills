# Protected admission brief — merged-review-v6 verification

Derived and verified by the orchestrating session, 2026-09-04. Every value measured, not assumed.

## Writer half — already resolved, do not repeat the search

The implementation report was written and committed by a launched sub-agent (not the orchestrating
session, which carries no `agentId` and can never be an admitted writer — measured earlier tonight
against the Claude adapter, which returned `[]` for a main-session transcript).

- writer native record:
  `/Users/botmateusz/.claude/projects/-Users-botmateusz-workspaces-claude-claude-skills/27c61a6b-7bc5-4c5c-bc6a-07a2944d93a5/subagents/workflows/wf_c66a035a-e57/agent-aba3ad3fce63a68d5.jsonl`
- `owner`             : `aba3ad3fce63a68d5`
- `joined_at`         : `2026-09-03T23:46:53.028Z` (must be strictly BEFORE admission_started_at)
- `terminal_state`    : adapter-derived; expect `blocked` (last record is a `user` line). Valid.
- `final_head`        : `cbc3dec2d1d46eedcdda2a61a123a4b72084edcd`
- `workspace_closeout`: `clean` — that agent worked in the PRIMARY checkout, not a worktree, and
  `git status --porcelain` is empty at its commit. Nothing to close out.

## Verifier half — derive from YOUR OWN transcript

`~/.claude/projects/-Users-botmateusz-workspaces-claude-claude-skills/27c61a6b-7bc5-4c5c-bc6a-07a2944d93a5/subagents/workflows/<runId>/agent-<agentId>.jsonl`
- `accepted_model`   <- first `assistant` record's `message.model`
- `accepted_effort`  <- the TOP-LEVEL `effort` on that same record
- `no_history_run_id`<- top-level `agentId`
- `issued_at` / `admission_started_at` <- that record's `timestamp`
- `expected_base`    <- `git rev-parse HEAD`, which must still be `cbc3dec2d1d46eedcdda2a61a123a4b72084edcd`

## Proven working state file shape (rehearsed successfully earlier tonight)

```json
{
  "admission_started_at": "<YOUR issued_at>",
  "expected_base": "cbc3dec2d1d46eedcdda2a61a123a4b72084edcd",
  "no_history_run_id": "<YOUR agentId>",
  "verifier_resolved_model": "<YOUR message.model>",
  "verifier_resolved_effort": "<YOUR effort>",
  "execution_owner": "verifier:<your identity>",
  "verdict_owner": "verifier:<your identity>",
  "writers": [
    {"owner": "aba3ad3fce63a68d5", "final_head": "cbc3dec2d1d46eedcdda2a61a123a4b72084edcd", "workspace_closeout": "clean"}
  ]
}
```

Gotchas confirmed by rehearsal: `--state` carries ONLY these keys (adding `direct_launch_receipt`
is refused by design); `joined_at` and `terminal_state` are producer-filled, never supplied;
owners must not overlap the verifier identities; run `--validate` and require the literal `valid`
before writing the section; emit the produced bytes VERBATIM in one lower-case json fence.

## Package identity — copy verbatim
- **Guide:** `docs/impl-guides/merged-review-v6-impl-guide-20260903-2234.md` (32 cards)
- **Implementation report:** `docs/impl-guides/merged-review-v6-impl-guide-20260903-2234-impl-report-20260904-0152.md`
- **Previous verification-chain head:** `none` — first verification of this guide
- **Severity floor:** `medium` · **Start profile:** `default` · **Toolkit version:** read `version.txt`
