# Claude economy launches: what the launch interface is shown to accept

Question: does the interface a card-wave executor actually uses, the Workflow tool's `agent()`,
accept the advisory table's `economy` model, Haiku 4.5, and what happens to its effort? A resolver's
output or another CLI's help does not answer this, so the answer below is read only from local
records the harness itself wrote. No paid model turn was started to produce it.

## Evidence

| Source | Read | Result |
|---|---|---|
| Workflow scripts `opx-waves-1-2-wf_29e57a6b-b41.js` (Claude Code 2.1.234) and `start-impl-merged-review-v3-wf_cc1c4a91-ba6.js` (2.1.229) | the `agent()` options | `model: 'haiku'`, with `effort: 'medium'` and `effort: 'low'` passed |
| Their subagent transcripts under `…/subagents/workflows/<run>/agent-*.jsonl`, plus three under an OpenClaw run on 2.1.222 | the first `assistant` record | `message.model` = `claude-haiku-4-5-20251001` in all seven; top-level `effort` absent in all seven |
| Control: the other ten transcripts of run `wf_29e57a6b-b41`, launched `model: 'sonnet', effort: 'xhigh'` | the same field | `claude-sonnet-5` with `effort` = `xhigh` in all ten, so the field is recorded when the model takes it |
| This session's Agent tool schema (Claude Code 2.1.283) | the `model` parameter | enumerates `sonnet`, `opus`, `haiku`, `fable`; the tool has no effort parameter |
| An Agent-tool subagent in an Asystent session (2.1.282) | its transcript | `claude-haiku-4-5-20251001`, `effort` absent |

## What this shows

- The Workflow `agent()` has run Haiku from the alias `haiku`, on Claude Code 2.1.222–2.1.234. It
  dropped an effort it was handed: nothing in the transcript records one, and the run did not
  fail.
- The transcript names the model with its dated snapshot, `claude-haiku-4-5-20251001`. The
  advisory table now names that identifier, so the declared model and the recorded one compare
  equal.
- The Agent tool's schema on the current client accepts `haiku` by enumeration.

## What it does not show

- No Workflow `agent()` launch with Haiku has been observed on the current client (2.1.283) or on
  any version after 2.1.234. A card wave on Haiku therefore rests on historical evidence, and its
  own launch record is the check: `tier_honouring` compares the declared
  `claude-haiku-4-5-20251001` with no effort against what the transcript records. An effort the
  runtime did apply is a `mismatch`, never agreement.
- Where an orchestrator cannot accept that, the table's second economy combination, Sonnet 5 at
  `low`, is the supported alternative: `wave_driver.py prepare --alternative economy=<reason>`
  launches it with an effort the Workflow schema enumerates, and records the reason with each
  call and declaration. It stays an economy launch, not an uplift to `standard` or `high`.
