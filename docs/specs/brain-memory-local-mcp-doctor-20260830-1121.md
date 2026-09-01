# Specification — brain-memory dual-host MCP configuration and doctor accuracy

**Toolkit version:** 12.0.1
**Target:** `/Users/botmateusz/workspaces/claude/claude-skills` at
`92865cf518a3b49af216d1d9f04de08626066ff7`, primarily `brain-memory/SKILL.md`,
`brain-memory/setup/{lib.sh,setup.sh,doctor.sh,uninstall.sh,README.md,PROMPT-OTHER-MACHINE.md}`,
the setup templates, repository references that resolve the brain-memory config, and the
brain-memory setup contract tests. Host configuration files are evidence and future acceptance
targets only; this draft does not authorize editing them.
**Input:** the operator requests in this conversation, including the explicit confirmation that one
machine uses same-host local stdio while the other reaches the service through Tailscale/SSH, the
decision to colocate the machine-local brain-memory profile with the `skills_root` used by
`session-learnings`, and the instruction to change only this operator brief; the current
`session-learnings/SKILL.md` resolver contract and its contract tests; current read-only
measurements from
`brain-memory/setup/doctor.sh`, `brain-memory/setup/doctor.sh --network`, and
`brain-memory/setup/setup.sh --dry-run`; the installed Codex and Claude MCP entries; canonical
environment evidence in `AI/Environment.md` and
`AI/Sessions/2026-08-29-{1031-codex-plumbrule-session-learnings-config,1054-codex-plumbrule-config-audit,1138-codex-memory-curate-execution}.md`;
the current operator-owned `${XDG_CONFIG_HOME:-$HOME/.config}/plumbrule/config.json`; and
`docs/learnings/session-learnings-20260829-1135-memory-curation.md`
**Status:** draft — not a lifecycle artifact; promotion writes the source report

## Asked for

1. **Stop brain-memory's doctor from reporting the intended same-host local MCP configuration as
   invalid, and preserve an evidence-backed explanation of why it happens.**

   Observed root cause:

   - `/Users/botmateusz/.config/brain-memory/config.json` declares only
     `mcp_configured: true`; it carries no transport or endpoint profile.
   - Both installed clients use the intended local stdio process:
     `/usr/local/bin/python3
     /Users/botmateusz/.openclaw/workspace/python/openclaw_runtime/mcp/ssh_memory_server.py`, with
     `OPENCLAW_MCP_DEFAULT_AGENT=main`, `OPENCLAW_MCP_CANONICAL_AGENT=main`,
     `OPENCLAW_MCP_ARTIFACT_CORPORA=impl-guides,audits`, and a 150-second timeout.
   - `brain-memory/setup/lib.sh` accepts only the historical remote profile: `command=ssh`,
     `botmateusz@macbook-bot-mateusz`, the three SSH safety options, and a frozen remote command
     with `OPENCLAW_MCP_DEFAULT_AGENT=executor`. The Codex and Claude validators therefore reject
     every valid local-stdio entry by construction.
   - `brain-memory/setup/doctor.sh` consumes those SSH-only validators. On 2026-08-30 it returned
     exit 1 with exactly two MCP configuration failures, one for Codex and one for Claude, while
     all vault and hook checks passed.
   - `brain-memory/setup/doctor.sh --network` still returned exit 1 but printed the unrelated SSH
     route as healthy. It did not exercise the configured local endpoint.
   - `brain-memory/setup/setup.sh --vault
     /Users/botmateusz/workspaces/obsidian/brain --agents codex,claude --dry-run` returned exit 1 and
     called the installed local Codex MCP an incompatible existing entry. The drift therefore
     affects setup, validation, and diagnostics, not only one doctor message.

   Acceptance: with a fixture matching the installed local-stdio configuration above, the
   brain-memory setup contract recognizes both Codex and Claude entries, and the base doctor emits
   zero MCP configuration failures. A structurally different or incomplete local entry still fails
   closed. The current two-failure baseline is captured by an automated regression test rather than
   being repaired only on this host.

2. **Make the same brain-memory skill support the two real machine topologies and keep their
   machine-local profile in the same operator-owned config that already carries the
   `session-learnings` toolkit path.**

   Required topology and config boundary:

   - On the OpenClaw host, `openclaw_memory` runs as a local stdio subprocess. It must not traverse
     SSH or Tailscale to reach the same machine.
   - On the other machine, `openclaw_memory` runs through the existing strict SSH route over
     Tailscale to the OpenClaw host.
   - Both machines use the same skill implementation but keep different machine-local profiles in
     `${XDG_CONFIG_HOME:-$HOME/.config}/plumbrule/config.json`, the file whose existing
     `skills_root` is consumed by `session-learnings`.
   - The transport is selected explicitly from that local profile. The skill must not infer it from
     a hostname, username, vault path, Tailscale address, or whichever endpoint happens to respond.
   - The existing `${XDG_CONFIG_HOME:-$HOME/.config}/brain-memory/config.json` is not retained as a
     second authoritative source after migration. Until migration is implemented and verified, it
     remains live legacy input and must not be edited by this brief.

   Acceptance: two isolated fixture homes using the same checkout and the same config-file location
   can declare the two profiles independently. The local fixture renders and validates local stdio
   for both clients without invoking SSH; the remote fixture renders and validates strict SSH over
   Tailscale for both clients. Setup dry-run and doctor resolve the selected profile from the shared
   plumbrule config, preserve its existing `skills_root`, and reject missing, unknown, mixed, or
   cross-profile endpoint data with an actionable error. The session-learnings root resolver still
   returns the same checkout before and after the brain-memory namespace is added.

## Proposed (not asked for)

2. **P2 — make one shared profile contract render and validate both clients.** Define the complete
   local and remote profiles once in `brain-memory/setup/lib.sh` (or an equivalent single source),
   then have setup and doctor consume that contract. The local profile must retain canonical
   `main`, the final-artifact corpora, and the bounded timeout. The remote profile must retain strict
   host-key checking, batch mode, connection timeout, and canonical `main`; it must not revive the
   stale `executor` default. Unknown commands, arguments, or environment values continue to fail
   closed and are never overwritten automatically. Codex currently masks environment values in
   human-readable `mcp get` output, so the implementation must use an authoritative machine-readable
   source or the bounded client config; it must not treat masked variable names as proof of their
   values.
   **accept / drop / defer** — serves configuration safety and idempotent reruns; costs a modest
   refactor of shell helpers and client-specific parsing.

3. **P3 — split diagnostics into three named layers and follow the configured transport.** Keep the
   base doctor read-only and limited to static registration/profile validity. Add a bounded opt-in
   reachability check that performs MCP `initialize` plus `tools/list` against local stdio for the
   local profile and performs host-key/network/SSH preflight before the same protocol check for the
   remote profile. Keep the expensive backend/index readiness check separate and explicit; it may
   call `memory_status` or a search only when requested. Report registration invalid, transport
   unreachable, MCP protocol failure, and backend/index not ready as different outcomes. On
   2026-08-30 one real local readiness probe encountered `database is locked`, while a later
   read-only probe completed after about 99 seconds with `dirty=false` and
   `indexIdentity=valid`. That variable runtime state must never turn a valid static profile into a
   configuration failure or be hidden behind an unrelated SSH success.
   **accept / drop / defer** — serves operators who need to distinguish a bad file, a dead route,
   and a busy index; costs two explicit diagnostic modes, bounded subprocess/JSON-RPC handling, and
   a slower readiness command when invoked.

4. **P4 — add a transport matrix and round-trip tests before changing live setup.** Cover valid
   local and remote entries for Codex and Claude, malformed/partial variants, legacy boolean-only
   config, `skipped`, setup dry-run idempotence, and the guarantee that local mode never invokes
   SSH. Assert that setup's rendered entries are accepted by doctor's validators, both hook
   templates resolve the nested machine-local `vault_root`, `--target-home` and `XDG_CONFIG_HOME`
   remain isolated, uninstall preserves `skills_root`, and the session-learnings argument/config
   precedence plus marker checks do not regress. Update
   `brain-memory/SKILL.md`, `brain-memory/setup/README.md`, and `PROMPT-OTHER-MACHINE.md` so
   same-host local stdio and cross-host SSH are separate documented routes.
   **accept / drop / defer** — serves regression resistance and safe use on a second machine; costs
   new CLI stubs/fixtures and test maintenance, with no live-client mutation during tests.

5. **P5 — migrate into a namespaced shared config without giving brain-memory ownership of the
   whole file.** Store the brain-memory schema under a versioned `brain_memory` object beside
   `skills_root`. Keep the plumbrule file operator-owned: ordinary skill use must never create or
   repair it implicitly, while an explicit brain-memory setup `--apply` may update only its owned
   namespace. Use one shared path/schema resolver for all brain-memory consumers. Setup should merge
   that object atomically, preserve every unrelated key, keep mode `0600`, and make a bounded backup
   before changing an existing file. Legacy
   `.config/brain-memory/config.json` may be imported only through an explicit plan/apply migration;
   a disagreement between old and new sources must stop rather than choose silently. Keep a bounded
   legacy fallback with a visible warning until the new profile is verified; do not delete the old
   file merely because the new object was written. Removal should remove only the owned
   `brain_memory` object and never delete or recreate the shared plumbrule file. No private-key bytes
   or other secrets belong in the JSON.
   **accept / drop / defer** — serves safe coexistence with `session-learnings` and future toolkit
   settings; costs a config-schema migration, merge/unmerge logic, conflict fixtures, and a temporary
   legacy compatibility branch.

## Open questions

- None blocks review of this draft. The dual-host topology, explicit per-machine profile, and shared
  plumbrule config location are now requested scope rather than proposals. P2–P5 remain unaccepted
  technical/product expansions until the operator explicitly accepts, drops, or defers them. In
  particular, the draft does not choose the final JSON field schema or diagnostic command names on
  the operator's behalf.

## Out of scope

- Replacing the current local MCP with SSH or changing the canonical index from `main` back to
  `executor`, or replacing the other machine's SSH/Tailscale route with a local path. Each would
  contradict one of the two confirmed machine topologies or the canonical memory contract.
- Repairing today's SQLite `database is locked` condition or forcing a reindex. It is a separate
   runtime-health incident; this specification only requires the diagnostic surface to report it
   truthfully if P3 is accepted.
- Editing `/Users/botmateusz/.codex/config.toml`, `/Users/botmateusz/.claude.json`, or
  either machine's plumbrule/brain-memory config, changing installed skill links, or running setup
  with `--apply`. The operator explicitly limited this task to the editable brief.
- Storing private SSH keys, credentials, vault contents, or other secrets in the shared config.
- Promoting this draft to an operator-findings report, producing implementation cards, or changing
  code before the operator reviews the requested scope and the proposed expansions.
