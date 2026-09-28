# Claude economy launches: what the launch interface is shown to accept

Question: does the interface a card-wave executor actually uses — the Workflow tool's `agent()`, as
`tools/wave_driver.py render_launch_script` emits it — accept the advisory table's `economy` model,
Haiku 4.5, and what becomes of an effort? A resolver's output, another interface's schema or an old
transcript does not answer this for the current client, so one bounded smoke was run on it
(2026-09-29, one paid turn, one attempt), and the historical records are kept as history.

`~` below is `/Users/botmateusz`; `<projects>` is `~/.claude/projects`.

## Current client: one smoke through the generated wave call

| Item | Value |
|---|---|
| Client | `claude --version` → `2.1.283 (Claude Code)` |
| Launch script as generated | `~/.local/share/plumbrule/delivery-evidence/toolkit-haiku-workflow-smoke-20260929/launch.generated.workflow.js`, SHA-256 `4737d48b4e98f7206be3f3e384e774b6db7f234930100f97b5d73c6b6c3ba674` |
| Launch script as run | `…/toolkit-haiku-workflow-smoke-20260929/launch.workflow.js`, SHA-256 `cba74f42ea6e052182a7e567204f98d996f8bbc6b0676250ece0f55e271788a8`; the one difference is the removed `isolation: "worktree"` line, so no worktree or branch was added to the active checkout |
| Call | `agent(prompt, {label: "haiku-smoke", model: "haiku"})` — no `effort` key, exactly as the renderer omits it for an effortless arm; neutral prompt, no tools |
| Declaration, written before launch | `…/records/tier-resolution.json`, SHA-256 `51be328ca33ec53bacd38e377cff144b3b0a01ef085c24150f20058e92a8cefa`, `declared_at` `2026-09-28T22:25:14Z`, `claude-haiku-4-5-20251001` with effort `null` |
| Run | Workflow `wf_9ba606ca-2ea`, agent `ae8473a5c46bb1388`, result `OK`, 0 tool uses |
| Transcript | `<projects>/-Users-botmateusz-workspaces-claude-claude-skills/c6609ee8-b397-4596-a6d6-80836799b7cf/subagents/workflows/wf_9ba606ca-2ea/agent-ae8473a5c46bb1388.jsonl`, SHA-256 `56b534861ca9fd7fb98e43d0dd248c7bd2f79498bf4a343324e6014fbb395825`; first assistant record `2026-09-28T22:25:23.403Z`, `message.model` `claude-haiku-4-5-20251001`, version `2.1.283`; `effort` absent from all 14 records |
| Tier check | `python3 tools/tier_honouring.py check --guide …/haiku-smoke-guide.md --records …/records --resolution …/records/tier-resolution.json --wave 1 --json` on the byte-identical copy `…/records/haiku-smoke.jsonl` → exit 0, verdict `agree` (declared and recorded: Haiku, no effort); `tools/tier_honouring.py` as at `60f3bed` |

The full record is `…/toolkit-haiku-workflow-smoke-20260929/smoke.json`.

## History, kept as history

| Interface and client | Evidence | What it recorded |
|---|---|---|
| Workflow `agent()`, 2.1.234 | script `<projects>/-Users-botmateusz-workspaces-claude-claude-skills/62976c6f-bd5c-496e-8b30-a87ba1feb7a2/workflows/scripts/opx-waves-1-2-wf_29e57a6b-b41.js` (`d959b777…5702`) passed `model: 'haiku', effort: 'medium'`; transcripts `…/subagents/workflows/wf_29e57a6b-b41/agent-a8f2a011c74b55591.jsonl` (`c940b17e…55d5`) and `agent-ad7373fa68f5f0a43.jsonl` (`969f9b61…1237`) | `claude-haiku-4-5-20251001`, `effort` absent: the effort handed in was dropped and the run did not fail. Control: the same run's 10 Sonnet transcripts, launched at `effort: 'xhigh'`, record `xhigh` |
| Workflow `agent()`, 2.1.229 | script `<projects>/-Users-botmateusz-workspaces-claude-claude-skills/ef2b7d68-bb8e-48be-8038-0b5f0adfcb7b/workflows/scripts/start-impl-merged-review-v3-wf_cc1c4a91-ba6.js` (`b08eb9ad…ffc5`) passed `model: 'haiku', effort: 'low'`; transcripts `…/wf_cc1c4a91-ba6/agent-a87621fd3a48a8358.jsonl` (`805830b0…a77c`) and `agent-ae84741af2fafa70b.jsonl` (`e664e34e…a441`) | `claude-haiku-4-5-20251001`, `effort` absent |
| Workflow `agent()`, 2.1.222 | transcripts `<projects>/-Users-botmateusz--openclaw/6c54a5d9-ff8e-4bad-b785-dcc7771b42b0/subagents/workflows/wf_4af7390b-d9b/agent-a10bc0b52a61e12d8.jsonl` (`5435e735…2d03`), `agent-a7633d7ded3dfd199.jsonl` (`66dfc55f…2f19`), `agent-ae27d0bbd1c60bb38.jsonl` (`640cec62…d13b`); the launch script was not retained | `claude-haiku-4-5-20251001`, `effort` absent on the first assistant record; each run then ended in a synthetic `invalid_request` "Prompt is too long" API error, so it shows the model accepted, not a completed task; what effort was passed is unknown |
| Agent tool, 2.1.282 | transcript `<projects>/-Users-botmateusz-workspaces-asystent-2/12a89d76-ac6a-49a2-ba2f-4f9ff24ad655/subagents/agent-a5726978d9a7987c5.jsonl` (`de9e9c2f…09ea`), a built-in agent type | `claude-haiku-4-5-20251001`, `effort` absent. This session's Agent tool schema (2.1.283) enumerates `sonnet`, `opus`, `haiku`, `fable` and has no effort parameter |

## Behaviour per interface, and the rule

- **Workflow `agent()`**: 2.1.283 accepts `model: 'haiku'` with no effort and records none. 2.1.229
  and 2.1.234 dropped an effort they were handed. Only the no-effort call is shown on the current
  client.
- **Agent tool**: takes a model and never an effort; it accepts `haiku` by its enumerated schema.
- **Direct API**: the table's 2026-08-03 measurement recorded that sending an effort to Haiku
  errors. That was not re-measured here, and it is why the rule does not depend on what an
  interface does with one.
- **Rule**: the toolkit never sends an effort to Haiku. The advisory cell says so (`**no `effort`
  parameter; do not send effort**`), the renderer omits the key, and `tier_honouring` treats an
  effort recorded on Haiku as a mismatch. The table names the transcript identifier
  `claude-haiku-4-5-20251001`, so the declared and recorded models compare equal.
- **Supported alternative**: where an orchestrator cannot rely on Haiku through its launch
  interface, `wave_driver.py prepare --alternative economy=<reason>` launches the row's second
  combination, Sonnet 5 at `low`, and records the reason with each call and declaration. That stays
  an economy launch, not an uplift to `standard` or `high`.
