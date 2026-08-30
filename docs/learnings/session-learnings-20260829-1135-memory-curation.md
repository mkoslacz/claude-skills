# Session learnings — memory curation execution

**Generated:** 2026-08-29 11:35:55 +0200  
**Toolkit version:** 12.0.1  
**Target repository:** `/Users/botmateusz/workspaces/obsidian/brain`  
**Toolkit repository:** `/Users/botmateusz/workspaces/claude/claude-skills`  
**Toolkit-root source:** config `/Users/botmateusz/.config/plumbrule/config.json`

## Evidence scope

| Class | Path | Bytes | Measurement command | Read status |
|---|---|---:|---|---|
| transcript | not supplied | n/a | no `--transcript` argument | no transcript claim |
| workflow-journal | not supplied | n/a | no `--workflow-journal` argument | no workflow claim |
| gate-log | not supplied | n/a | no `--gate-log` argument | no gate-history claim |
| repository evidence | `/Users/botmateusz/workspaces/obsidian/brain` | n/a | `git rev-parse --is-inside-work-tree` | not a Git repository |
| prior memory-curate receipt | `AI/Sessions/2026-08-29-1043-codex-memory-curate.md` | 4961 | `wc -c -- AI/Sessions/2026-08-29-1043-codex-memory-curate.md` | bounded `rg` only |
| brain-memory setup contract | `/Users/botmateusz/.codex/skills/brain-memory/setup/lib.sh` | 5232 | `wc -c -- /Users/botmateusz/.codex/skills/brain-memory/setup/lib.sh` | bounded `rg` only |
| brain-memory doctor | `/Users/botmateusz/.codex/skills/brain-memory/setup/doctor.sh` | 15980 | `wc -c -- /Users/botmateusz/.codex/skills/brain-memory/setup/doctor.sh` | bounded command execution |
| client configuration | `/Users/botmateusz/.codex/config.toml`, `/Users/botmateusz/.claude.json` | 4681 and 58829 | `wc -c -- /Users/botmateusz/.codex/config.toml /Users/botmateusz/.claude.json` | CLI status only |

## Lens results

| Lens | Result | Evidence command | Measured output | Interpretation |
|---|---|---|---|---|
| gate duplication | none observed in supplied evidence | `printf 'transcript=not-supplied\nworkflow-journal=not-supplied\ngate-log=not-supplied\n'` | all three evidence classes not supplied | No transcript or gate log was available to prove repeated gates, setup, or unchanged subjects. |
| stale dispatch base | none observed in supplied evidence | `git rev-parse --is-inside-work-tree 2>&1` | `fatal: not a git repository` | This vault has no Git dispatch base; no stale-base claim is admissible. |
| repeated research | one verification sequence, no admissible duplication | `codex mcp get openclaw_memory`; `claude mcp get openclaw_memory`; direct local JSON-RPC `initialize`, `memory_status`, `search_memory` | Codex `stdio`; Claude `Connected`; JSON-RPC all returned success | The checks used independent client and protocol paths, and the state changed during repair, so they are verification rather than waste. |
| serialization | none observed in supplied evidence | no `--transcript` or `--workflow-journal` input | no admissible sequence | No ordering or ownership claim can be made without the bounded session stream. |
| knowledge in prompts instead of skills | observed | `rg -n --max-count 20 'propozycje.*nie zostały zastosowane&#124;canonical_files: \[' AI/Sessions/2026-08-29-1043-codex-memory-curate.md` | 2 matching lines, including `canonical_files: []` and “propozycje ... nie zostały zastosowane” | The earlier curation run preserved actionable findings as prose and stopped before safe execution; the current turn needed an explicit operator continuation to apply them. |

## Repetition verdicts

| Repetition | Verdict | Evidence command | Numbers | Why this verdict |
|---|---|---|---:|---|
| MCP availability and health checked through client configuration and the local protocol | verification | `codex mcp get`; `claude mcp get`; local JSON-RPC | 3 checkpoints | They were independent observables and the protocol check could falsify the client configuration. The cache and index state also changed between checks. |
| Full gate or dependency setup repetition | verification | bounded evidence inventory above | 0 admissible repetitions | Missing transcript, workflow-journal, and gate-log evidence prevents calling any unseen repeat duplication. |

## Candidate learning entries

| Entry | Subject key | Affected surface | Evidence command | Measured value | Verdict | Candidate change | Observable | Read how | Value now |
|---|---|---|---|---|---|---|---|---|---|
| Entry 1 | `memory-curate.safe-actions` | `memory-curate` output contract and `AI/` canonical files | `rg -n --max-count 20 'propozycje.*nie zostały zastosowane&#124;canonical_files: \[' AI/Sessions/2026-08-29-1043-codex-memory-curate.md` | 2 gap markers in the prior receipt | verification | Add an explicit apply phase for safe duplicate merges, routing fixes, and stale-fact repairs, or emit a named operator gate before ending. | A run with actionable safe proposals ends with changed canonical files, a deleted exact duplicate, or an explicit unresolved gate. | `rg -n 'canonical_files:&#124;supersedes:&#124;Co zostało otwarte' AI/Sessions/*.md` plus the session-quality doctor | One extra turn was required to turn a useful report into a completed curation. |
| Entry 2 | `brain-memory.local-mcp` | `setup/lib.sh`, `setup/doctor.sh`, Codex and Claude MCP registration | `rg -n -C 4 'MCP_REMOTE_COMMAND&#124;OPENCLAW_MCP_DEFAULT_AGENT&#124;network-unverified&#124;mcp_configured' /Users/botmateusz/.codex/skills/brain-memory/setup/lib.sh /Users/botmateusz/.codex/skills/brain-memory/setup/doctor.sh /Users/botmateusz/.config/brain-memory/config.json` plus `doctor.sh --network` | 6 SSH-contract matches; 2 doctor MCP FAIL lines despite both client CLIs reporting local stdio Connected | verification | Model local stdio as a first-class transport in setup and doctor, while retaining SSH validation for a separate host. | A valid local configuration makes doctor report MCP OK and does not spawn stale SSH transport processes. | `codex mcp get openclaw_memory`; `claude mcp get openclaw_memory`; direct local JSON-RPC `memory_status` | Prevents a valid same-host MCP from being labeled unavailable and avoids repeated SSH diagnosis. |

## Empty lenses

- gate duplication — none observed in supplied evidence because no transcript or gate log was supplied.
- stale dispatch base — none observed in supplied evidence because the target is not a Git repository and no dispatch journal was supplied.
- serialization — none observed in supplied evidence because no transcript or workflow journal was supplied.
