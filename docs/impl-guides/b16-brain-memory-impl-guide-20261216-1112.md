# Implementation guide — B-16 shared memory, session checks and index refresh

**Toolkit version:** 16.12.92
**Source:** `docs/audits/operator-findings-20261216-1110-b16-brain-memory-vault-mcp-and-hygiene.md`
**Generated:** 2026-12-16 11:12:00 CET
**Severity filter:** low
**Start profile:** default
**Goal doc:** `docs/impl-guides/b16-brain-memory-impl-guide-20261216-1112-goal.md`
**First guide:** `docs/impl-guides/b16-brain-memory-impl-guide-20261216-1112.md`
**Parent cycle:** `docs/impl-guides/review-cycle-delivery-20261216-1111.md`
**Acceptance sweep:** none

## Triage notes

All three source rows are unplanned at `7bd5fa28c323a9071ae2f93ab5e295a2e6e59338`. The packet reader selected a full read because the source uses the singular heading `## Expected effect`. The three rows under that heading supply the exact commands and baseline cells below. The entire source was read and each command was replayed from the toolkit root. These probes are necessary but only cover part of the stated behaviour.

| Finding | Disposition | Tier rationale |
|---|---|---|
| OP-01, high | IMPL-1 adds an explicit HTTP profile across clients, setup and diagnostics. | Standard. The source fixes the URL trust boundary, accepted transports, client formats and compatibility requirements. The existing profile contract is extended, with fixture checks on both sides of each boundary. |
| OP-02, high | IMPL-2 validates newly written notes and manages the Claude event alongside startup. | Standard. The matcher, diagnostics, fail-open rule, installation lifecycle and ownership constraints are specified. |
| OP-03, medium | IMPL-3 adds deterministic Phase 1 refresh to the session CLI and doctor. | Standard. Existing frontmatter and drift readers supply the inputs. The source fixes the projection, ordering, trigger and atomic write. |

### Lineage and attempts

- The source is a new operator root. Each proposed capability has zero prior unsuccessful implementation attempts in this lineage, with no preceding paperwork cycle. No decision or ratification is pending.
- Related earlier work in `docs/impl-guides/round-29-flow-enforcement-impl-guide-20260910-0910.md#IMPL-6` delivered bounded retrieval and provenance checks. `docs/impl-guides/round-29-flow-enforcement-impl-guide-20260910-0910-verify-report-20260910-2029.md` recorded it as verified. `docs/audits/outcome-review-vault-review-report-v1-20260913-1202.md` emitted EFF-01 through EFF-03 on live drift, historical YAML and reuse. B-16's HTTP profile, post-write hook and refresh command were not attempted there. Leave those distinct live outcomes open.
- The prior whole-suite measurement comes from `docs/impl-guides/b15-gate-command-writer-report-and-headroom-verify-report-20261215-1035.md`. It sizes this run only. Report the new count, command, commit, exit status and any failing records separately.

### Boundaries for every card

Work only in `/Users/botmateusz/workspaces/claude/claude-skills-b16-brain-memory` on `codex/b16-brain-memory-vault-mcp-and-hygiene-20261216`. Start each shell in this run with `source .plumbrule/tmp.noindex/b16/env` or an equivalent isolated HOME, XDG paths, temporary directory and pinned Python runtime. Use temporary fixture homes, vaults, stub client CLIs and a controlled local HTTP fixture. Never change the real HOME, `~/.claude`, `~/.codex`, `~/.config/plumbrule`, the real vault, another checkout or the external MCP server. The host owns the isolated installer smoke test. No version or changelog edits, merge to main, tags, push or release.

Preserve unrelated changes, legacy profiles, backup and refusal behaviour, the exact `ALLOWED_STATES` mapping and every coverage floor. Retain all test obligations, updating version-specific expectations in lockstep with the templates. Keep the 4,420,000 B orchestration cap, the 48,000 B skill target and the 50,000 B hard cap unchanged. At the planning base `python3 tools/skill_payload_budget.py` measured 4,376,848 B of orchestration code. The live invocation scan puts both skills below the unchanged memory-family maximum held by `vault-review`. No recorded figure needs editing for the proposed changes.

## Cards

### IMPL-1: Configure and diagnose the brain-vault Streamable HTTP profile

**Source:** `docs/audits/operator-findings-20261216-1110-b16-brain-memory-vault-mcp-and-hygiene.md#OP-01`
**Severity/Priority:** high
**Workstream:** A — memory setup and session hygiene
**Wave:** 1
**Reasoning tier:** standard
**Critical business path:** none — `docs/plumbrule/critical-paths.md` declares no running application
**Test baseline:** 7,451 tests across 195 modules, `python3 tools/concurrent_test_run.py` at `63910d3c0f7fb6a0c86db712e04d5de136db3ec2`, exit 0. Timings unmeasured.

#### Context

The profile reader normalizes two command-based transports. The installer uses a fixed server name, returns early for a stored namespace and constructs command arguments for both clients. Doctor's transport and semantic checks also assume command-based endpoints. A successful render alone would leave an existing installation on the old route.

#### Reading at guide time

`docs/audits/operator-findings-20261216-1110-b16-brain-memory-vault-mcp-and-hygiene.md#OP-01` — Read how: `python3 -c "import json,pathlib as P,subprocess,sys,tempfile;d=P.Path(tempfile.mkdtemp());okc=d/'ok.json';badc=d/'bad.json';okc.write_text(json.dumps({'brain_memory':{'schema_version':1,'vault_root':'/tmp','profile':'brain_vault_http','brain_vault_http':{'mcp_name':'brain-vault','url':'https://mac-mini-bot.tail59dda3.ts.net:8767/mcp','timeout':30}}}));badc.write_text(json.dumps({'brain_memory':{'schema_version':1,'vault_root':'/tmp','profile':'brain_vault_http','brain_vault_http':{'mcp_name':'brain-vault','url':'http://example.com:8767/mcp','timeout':30}}}));r1=subprocess.run([sys.executable,'brain-memory/setup/profile.py','render','--config',str(okc),'--client','claude'],capture_output=True,text=True);r2=subprocess.run([sys.executable,'brain-memory/setup/profile.py','render','--config',str(okc),'--client','codex'],capture_output=True,text=True);r3=subprocess.run([sys.executable,'brain-memory/setup/profile.py','resolve','--config',str(badc)],capture_output=True,text=True);t1='brain-vault' in P.Path('brain-memory/setup/templates/claude-session-start.sh').read_text(encoding='utf-8');t2='brain-vault' in P.Path('brain-memory/setup/templates/codex-session-start.sh').read_text(encoding='utf-8');t3='brain-vault' in P.Path('brain-memory/SKILL.md').read_text(encoding='utf-8');print(r1.returncode==0 and r2.returncode==0 and r3.returncode!=0 and t1 and t2 and t3)"` — from the toolkit root

Value at emission: `False` at `afff5538`; target: `True`

Planning replay at `7bd5fa28` printed `False` and exited 0.

#### What to do


1. Extend `brain-memory/setup/profile.py` with the explicit schema-v1 profile `brain_vault_http`. Require its URL, pin `mcp_name` to `brain-vault` by default, and validate an optional integer `timeout` from 5 through 120, default 30. Reject unexpected keys and mismatched endpoint blocks. Validate raw input before URL normalization. Use one profile selection for resolve, rendering, server lookup and `validate-file` for both clients.
2. In `brain-memory/setup/setup.sh` and `brain-memory/setup/lib.sh`, accept `--profile brain_vault_http --brain-vault-url <url>` and optional `--brain-vault-timeout <sec>`. Persist the selected profile and endpoint under `brain_memory`, including on explicit migration from a previous profile. Keep unrelated config, agent and interpreter settings. Validate before writing. Respect dry-run, the existing target-home restriction, backups and foreign entries. Register through the HTTP path for each selected client unless skipped. Re-read each registration and refuse conflicting entries under the selected name.
3. In `brain-memory/setup/doctor.sh` check local configuration and registrations without network access. Only `--network` enables a bounded read-only JSON-RPC handshake with the configured HTTP endpoint. Initialize, handle the server's session if supplied, and call `memory_status` via `tools/call`. Check the replies and report failed, malformed or timed-out probes separately from local vault health. Keep this route out of SSH, stdio and legacy query probes. Never infer or switch destinations.
4. Update both SessionStart templates, both managed pointer variants and `brain-memory/SKILL.md`, including the availability guidance. Name `brain-vault` as primary with `search_memory`, `read_memory_source`, `list_recent_sessions` and `memory_status`. Retain optional legacy `openclaw_memory` instructions, including its artifact-handle rule, local fallback, delegated silence, selective note gate and local receipt routing. Advance both startup markers together and align the pinned startup test. Preserve the shared numeric marker recognizer.
5. Exercise the profile and client file readers in `tests/test_brain_memory_contract.py` and the real setup and doctor routes in `tests/test_brain_memory_setup_contract.py`. Use the fixture HOME itself for registration and an alternate target only with MCP skipped.

Reuse: `normalize`, `_exact_keys`, `render`, `validate_entry`, `_codex_entry`, `profile_namespace`, `backup_once`, `check_registration`, `INIT_REQUEST` and `STATUS_REQUEST` exist. The setup tree has no HTTP profile. Keep transport-specific handling behind that profile.

#### Scope

- Files: `brain-memory/setup/profile.py`, `brain-memory/setup/lib.sh`, `brain-memory/setup/setup.sh`, `brain-memory/setup/doctor.sh`, `brain-memory/setup/templates/claude-session-start.sh`, `brain-memory/setup/templates/codex-session-start.sh`, `brain-memory/SKILL.md`, `tests/test_brain_memory_contract.py`, `tests/test_brain_memory_setup_contract.py`
- New files: none
- Pinned text: `dozwolone: local_stdio, remote_ssh`, `Brak jawnego profilu. Użyj --profile local_stdio albo --profile remote_ssh; transport nie jest zgadywany.`
- Dependencies: none added

#### Definition of Done

- [ ] reading: `python3 -c "import json,pathlib as P,subprocess,sys,tempfile;d=P.Path(tempfile.mkdtemp());okc=d/'ok.json';badc=d/'bad.json';okc.write_text(json.dumps({'brain_memory':{'schema_version':1,'vault_root':'/tmp','profile':'brain_vault_http','brain_vault_http':{'mcp_name':'brain-vault','url':'https://mac-mini-bot.tail59dda3.ts.net:8767/mcp','timeout':30}}}));badc.write_text(json.dumps({'brain_memory':{'schema_version':1,'vault_root':'/tmp','profile':'brain_vault_http','brain_vault_http':{'mcp_name':'brain-vault','url':'http://example.com:8767/mcp','timeout':30}}}));r1=subprocess.run([sys.executable,'brain-memory/setup/profile.py','render','--config',str(okc),'--client','claude'],capture_output=True,text=True);r2=subprocess.run([sys.executable,'brain-memory/setup/profile.py','render','--config',str(okc),'--client','codex'],capture_output=True,text=True);r3=subprocess.run([sys.executable,'brain-memory/setup/profile.py','resolve','--config',str(badc)],capture_output=True,text=True);t1='brain-vault' in P.Path('brain-memory/setup/templates/claude-session-start.sh').read_text(encoding='utf-8');t2='brain-vault' in P.Path('brain-memory/setup/templates/codex-session-start.sh').read_text(encoding='utf-8');t3='brain-vault' in P.Path('brain-memory/SKILL.md').read_text(encoding='utf-8');print(r1.returncode==0 and r2.returncode==0 and r3.returncode!=0 and t1 and t2 and t3)"` prints `True`.
- [ ] judgment: Supported shapes are HTTP on `127.0.0.1` or `localhost` with an explicit valid port and a path, and HTTPS with a host, optional valid port and a path. Test each form with an accepted and a rejected neighbour. Out-of-scope shapes are refused, including nonlocal HTTP, missing required host or port, malformed ports, other schemes, whitespace, controls, userinfo, query and fragment. Test explicit and default settings, name mismatches, timeout endpoints, out-of-range numbers, booleans and non-integers.
- [ ] judgment: Claude reads `mcpServers.brain-vault` with `type=http` and the exact URL. Codex reads `[mcp_servers.brain-vault]` with the exact URL. Both file validators catch drift and wrong transport. Dry-run writes nothing, skip persists config without registration, and applying twice preserves other registrations and backup semantics.
- [ ] judgment: The HTTP doctor's offline run has no network calls. The opted-in run reaches only the configured endpoint and performs the specified status check with a short timeout. Both startup outputs, pointers and the skill agree on all four tools. Both legacy profiles and all tests in `tests.test_brain_memory_contract` and `tests.test_brain_memory_setup_contract` pass.
- [ ] judgment: Pass the live corpus checks in `tests.test_gate_reader_scope_contract`, `tests.test_review_cycle_change_brief_contract` and `tests.test_lightweight_contract`, plus the complete local block at integration.

#### Edge cases

- An existing legacy registration may coexist with the new name. A same-name foreign endpoint is refused without replacing it.
- A failed initialization cannot produce a positive status verdict or trigger a fallback transport.

#### Test scenarios

- **Unit:** Round-trip both client formats for loopback and Tailscale HTTPS. A mismatched URL or command transport fails validation even under the right name.
- **Integration:** Agent 1 follows setup through local doctor and the opt-in probe. Inspect both persisted client files, the fake server's method log, startup contexts inside and outside the vault, and the OP-01 reading.

#### Dependencies

- Blocked by: none
- Blocks: nothing

### IMPL-2: Return immediate session-quality feedback after Claude writes

**Source:** `docs/audits/operator-findings-20261216-1110-b16-brain-memory-vault-mcp-and-hygiene.md#OP-02`
**Severity/Priority:** high
**Workstream:** A — memory setup and session hygiene
**Wave:** 1
**Reasoning tier:** standard
**Critical business path:** none — `docs/plumbrule/critical-paths.md` declares no running application
**Test baseline:** 7,451 tests across 195 modules, `python3 tools/concurrent_test_run.py` at `63910d3c0f7fb6a0c86db712e04d5de136db3ec2`, exit 0. Timings unmeasured.

#### Context

SessionStart delivers guidance before an edit. The existing note-only doctor route checks one saved file without running general health checks. A separate event template belongs beside the two startup handlers in `brain-memory/setup/templates/` because it consumes a different stdin object and must return the PostToolUse event's JSON without startup text.

#### Reading at guide time

`docs/audits/operator-findings-20261216-1110-b16-brain-memory-vault-mcp-and-hygiene.md#OP-02` — Read how: `python3 -c "import os,pathlib as P,subprocess;p=P.Path('brain-memory/setup/templates/claude-session-post-write.sh');s=P.Path('brain-memory/setup/setup.sh').read_text(encoding='utf-8');c=P.Path('brain-memory/setup/templates/codex-session-start.sh').read_text(encoding='utf-8');r=subprocess.run([str(p)],input='{\"tool_input\":{\"file_path\":\"/tmp/other.md\"}}',text=True,capture_output=True) if p.is_file() and os.access(p,os.X_OK) else None;print(bool(r and r.returncode==0 and r.stdout=='' and 'PostToolUse' in s and '--session-quality' in c))"` — from the toolkit root

Value at emission: `False` at `afff5538`; target: `True`

Planning replay at `7bd5fa28` printed `False` and exited 0.

#### What to do


1. Add executable `brain-memory/setup/templates/claude-session-post-write.sh` with `# brain-memory-managed: v1`. Exit silently before any lookup for `PLUMBRULE_DELEGATED_SESSION=1`. Use jq to parse stdin and resolve the vault from the namespaced config, falling back to the legacy file when necessary. Limit work to a direct Markdown session note and exclude the manifest and index. Resolve the installed doctor through the configured `skills_root`. Missing inputs or dependencies exit quietly.
2. Run `bash "<skills_root>/brain-memory/setup/doctor.sh" --session-quality --note "<basename>"` for the selected note. On failure, return a single JSON object with `hookSpecificOutput.hookEventName` equal to `PostToolUse` and concise FAIL diagnostics in `hookSpecificOutput.additionalContext`. Use structured JSON escaping. Never edit the note, emit successful doctor chatter or exit nonzero.
3. Extend the managed script and settings flow in `brain-memory/setup/setup.sh` and `brain-memory/setup/lib.sh`. Merge exactly one Claude handler into `hooks.PostToolUse` with matcher `Write|Edit`. Preserve foreign matchers, sibling commands and unrelated keys. Verify installation, executable ownership and the actual handler in `brain-memory/setup/doctor.sh`. Remove only this managed handler and script alongside existing cleanup in `brain-memory/setup/uninstall.sh`. Preserve backups, idempotence, marker and malformed-file refusals.
4. Add one concise Polish instruction to `brain-memory/setup/templates/codex-session-start.sh` and the managed Codex pointer in setup. It requires `doctor.sh --session-quality --note <basename>` immediately after writing a session note. Explain the two clients' validation paths in `brain-memory/SKILL.md`. Leave `ALLOWED_STATES` exactly as supplied.
5. Exercise the installed handler in `tests/test_brain_memory_setup_contract.py`, including a working fixture `skills_root` and real valid and invalid v3 notes.

Reuse: `install_managed_script`, `render_claude_settings_hooks`, `merge_claude_settings`, `session_hook_is_present`, `strip_session_handler`, `check_script` and `remove_claude_handlers` supply the managed lifecycle. The two existing templates already demonstrate namespaced then legacy lookup. No post-write event template exists.

#### Scope

- Files: `brain-memory/setup/setup.sh`, `brain-memory/setup/doctor.sh`, `brain-memory/setup/uninstall.sh`, `brain-memory/setup/templates/codex-session-start.sh`, `brain-memory/SKILL.md`, `tests/test_brain_memory_setup_contract.py`, `brain-memory/setup/lib.sh`
- New files: `brain-memory/setup/templates/claude-session-post-write.sh`
- Dependencies: none added

#### Definition of Done

- [ ] reading: `python3 -c "import os,pathlib as P,subprocess;p=P.Path('brain-memory/setup/templates/claude-session-post-write.sh');s=P.Path('brain-memory/setup/setup.sh').read_text(encoding='utf-8');c=P.Path('brain-memory/setup/templates/codex-session-start.sh').read_text(encoding='utf-8');r=subprocess.run([str(p)],input='{\"tool_input\":{\"file_path\":\"/tmp/other.md\"}}',text=True,capture_output=True) if p.is_file() and os.access(p,os.X_OK) else None;print(bool(r and r.returncode==0 and r.stdout=='' and 'PostToolUse' in s and '--session-quality' in c))"` prints `True`.
- [ ] judgment: Supported shapes are a Write or Edit event with a string in `tool_input.file_path` or `tool_input.filePath` naming a direct `<vault_root>/AI/Sessions/*.md` note. Test both keys and events with matching and excluded paths. Out-of-scope shapes exit 0 silently before doctor, including malformed JSON, absent paths, nested paths, siblings, non-Markdown files, `__manifest.md` and `__index.md`. Delegated sessions and a missing doctor are silent.
- [ ] judgment: A valid note yields no output. An invalid note yields a single parseable PostToolUse object with actionable FAIL context. All outcomes preserve vault bytes and exit 0. Both Codex reminders supply the exact note check, without changing session eligibility or accepted states.
- [ ] judgment: Reapply leaves one handler, doctor detects a missing handler, and uninstall preserves foreign entries. Codex-only setup does not install a Claude hook. Pass `tests.test_brain_memory_setup_contract` and `tests.test_brain_memory_contract`.
- [ ] judgment: Pass the live corpus checks in `tests.test_gate_reader_scope_contract`, `tests.test_review_cycle_change_brief_contract` and `tests.test_lightweight_contract`, plus the complete local block at integration.

#### Edge cases

- A shared config with only `skills_root` still allows vault resolution through the legacy config. A path containing spaces remains a single doctor argument.
- A foreign command sharing the same matcher survives both reapply and uninstall. A pre-existing unmarked script at the managed path is never overwritten.

#### Test scenarios

- **Unit:** A recording doctor receives the exact basename once for a direct note and zero calls for excluded inputs. Quotes and newlines in FAIL diagnostics still produce one valid JSON object.
- **Integration:** Agent 1 installs twice in a temporary home, checks doctor, drives the installed hook with valid and failing notes, inspects the Codex reminder and uninstalls. Compare the foreign settings and vault trees and rerun OP-02.

#### Dependencies

- Blocked by: none
- Blocks: nothing

### IMPL-3: Rebuild the Phase 1 index from note frontmatter

**Source:** `docs/audits/operator-findings-20261216-1110-b16-brain-memory-vault-mcp-and-hygiene.md#OP-03`
**Severity/Priority:** medium
**Workstream:** A — memory setup and session hygiene
**Wave:** 1
**Reasoning tier:** standard
**Critical business path:** none — `docs/plumbrule/critical-paths.md` declares no running application
**Test baseline:** 7,451 tests across 195 modules, `python3 tools/concurrent_test_run.py` at `63910d3c0f7fb6a0c86db712e04d5de136db3ec2`, exit 0. Timings unmeasured.

#### Context

The session CLI already has a safe YAML loader and a drift reader for bounded retrieval. The skill describes a derived index and recent slice. A refresh command can reuse those inputs without running validation, reading bodies or taking any curation decision.

#### Reading at guide time

`docs/audits/operator-findings-20261216-1110-b16-brain-memory-vault-mcp-and-hygiene.md#OP-03` — Read how: `python3 -c "import pathlib as P,subprocess,sys,tempfile;d=P.Path(tempfile.mkdtemp());s=d/'AI'/'Sessions';s.mkdir(parents=True);(s/'2026-12-16-0900-codex-ok.md').write_text('---\ntype: ai-session\nsession_contract: 3\ndate: 2026-12-16\ntopic: Test\nrecord_type: audit\ndelivery_state: not-applicable\nsemantic_summary: OK.\n---\n# T\n');(s/'2026-12-16-0901-codex-bad.md').write_text('---\nfoo: [unclosed\n---\n# B\n');r=subprocess.run([sys.executable,'brain-memory/setup/session_quality.py','refresh-index','--vault',str(d)],text=True,capture_output=True);idx=(s/'__index.md').read_text(encoding='utf-8') if (s/'__index.md').is_file() else '';doc=P.Path('brain-memory/setup/doctor.sh').read_text(encoding='utf-8');print(r.returncode==0 and 'kind: session-index' in idx and 'notes: 2' in idx and '## Nieprzypisane' in idx and '## Recent' in idx and '--refresh-index' in doc)"` — from the toolkit root

Value at emission: `False` at `afff5538`; target: `True`

Planning replay at `7bd5fa28` printed `False` and exited 0.

#### What to do


1. Add `refresh-index` to `brain-memory/setup/session_quality.py` with required `--vault <path>`, optional `--if-stale`, `--lag-threshold <int>` and `--recent-limit <int>` (both default 25), `--json` and `--dry-run`. Enumerate direct Markdown notes only. Exclude the manifest and the index. Parse only the frontmatter through the existing unique-key safe loader. Count malformed notes, expose their exact names in text and JSON, and keep their rows under `## Nieprzypisane`.
2. Compute lag from the total minus the existing index's declared `notes`. With `--if-stale`, skip writing only when an index exists and known lag is strictly below threshold. Build missing or unusable indexes. Dry-run never writes. Sort newest first by date and filename with a deterministic fallback. Choose the cluster by topic, first retrieval value, then slug prefix. Leave genuinely unassigned notes under `## Nieprzypisane`.
3. Render the existing Phase 1 columns from metadata alone, with safe single-line cells and no invented summaries. Append the bounded `## Recent` slice. Write the canonical frontmatter and publish only `AI/Sessions/__index.md` using an adjacent temporary file and `os.replace`, cleaning up on failure. Preserve every note. Keep retrieval read-only.
4. Expose `doctor.sh --refresh-index [--if-stale] [--dry-run]` in `brain-memory/setup/doctor.sh` through the resolved vault and configured `brain_memory_session_quality_python` interpreter. Keep it independent of registration and network checks. In `memory-curate/SKILL.md` make this the canonical standalone Phase 1 command. The CLI performs no Phases 2–6. Preserve the skill's separate terminal disposition.
5. Add behavioural fixtures in `tests/test_brain_memory_contract.py` and the skill contract in `tests/test_memory_curate_terminal_gate.py`. Keep the PyYAML import contract in `tests/test_dependency_contract.py` intact.

Reuse: `_read_frontmatter(include_body=False)`, `UniqueKeySafeLoader`, `_parse_date`, `_index_status`, `_parser`, `main` and `brain_memory_session_quality_ready` already exist. Reuse the drift inputs without importing the retrieval freshness policy into the threshold check.

#### Scope

- Files: `brain-memory/setup/session_quality.py`, `brain-memory/setup/doctor.sh`, `memory-curate/SKILL.md`, `tests/test_brain_memory_contract.py`, `tests/test_memory_curate_terminal_gate.py`, `tests/test_dependency_contract.py`
- New files: none
- Dependencies: none added

#### Definition of Done

- [ ] reading: `python3 -c "import pathlib as P,subprocess,sys,tempfile;d=P.Path(tempfile.mkdtemp());s=d/'AI'/'Sessions';s.mkdir(parents=True);(s/'2026-12-16-0900-codex-ok.md').write_text('---\ntype: ai-session\nsession_contract: 3\ndate: 2026-12-16\ntopic: Test\nrecord_type: audit\ndelivery_state: not-applicable\nsemantic_summary: OK.\n---\n# T\n');(s/'2026-12-16-0901-codex-bad.md').write_text('---\nfoo: [unclosed\n---\n# B\n');r=subprocess.run([sys.executable,'brain-memory/setup/session_quality.py','refresh-index','--vault',str(d)],text=True,capture_output=True);idx=(s/'__index.md').read_text(encoding='utf-8') if (s/'__index.md').is_file() else '';doc=P.Path('brain-memory/setup/doctor.sh').read_text(encoding='utf-8');print(r.returncode==0 and 'kind: session-index' in idx and 'notes: 2' in idx and '## Nieprzypisane' in idx and '## Recent' in idx and '--refresh-index' in doc)"` prints `True`.
- [ ] judgment: Supported shapes include block and flow YAML mappings with topic, first retrieval item, slug fallback or no usable topic. Pin each fallback and its precedence with positive and negative fixtures. Out-of-scope shapes include broken YAML, unsafe constructors, duplicate keys and non-mappings. Report those paths explicitly and retain each affected note under `## Nieprzypisane`.
- [ ] judgment: The header records `kind: session-index`, `notes: <total>`, `generated: <YYYY-MM-DD>` and `generated_by: memory-curate`. Two notes in one cluster yield two rows, two clusters retain one row each, and a repeat on the same day produces identical bytes. Excluded files contribute zero. Recent contains the newest rows in deterministic order up to the configured limit.
- [ ] judgment: Missing index and lag 25 rebuild under the default stale check. Lag 24 skips. A custom threshold and recent limit change their respective outcomes. Dry-run, malformed-note reporting and failed replacement leave all source notes untouched. A failed replacement leaves the old index intact.
- [ ] judgment: The direct CLI and doctor agree on fixture output and use frontmatter alone. Pass `tests.test_brain_memory_contract`, `tests.test_brain_memory_setup_contract`, `tests.test_memory_curate_terminal_gate` and `tests.test_dependency_contract`.
- [ ] judgment: Pass the live corpus checks in `tests.test_gate_reader_scope_contract`, `tests.test_review_cycle_change_brief_contract` and `tests.test_lightweight_contract`, plus the complete local block at integration.

#### Edge cases

- A fixture containing only notes, without a manifest or existing index, still builds. A malformed note with a usable filename never escapes the unassigned section.
- A body-only change cannot affect index bytes on the same day. Embedded pipes or line breaks in metadata cannot create additional table rows or columns.

#### Test scenarios

- **Unit:** Use a failing body-read sentinel, tied dates, repeated topic values and a malformed YAML file. Verify exact row membership, ordering, count and diagnostics, including a retry after a failed atomic replacement.
- **Integration:** Agent 1 drives the CLI and the configured doctor against the same temporary vault. Compare repeated output and the full directory contents before and after stale, dry-run and forced refresh cases. Re-run OP-03.

#### Dependencies

- Blocked by: none
- Blocks: nothing

## Execution plan

**Internal redispatch limit:** 1

Use the shared working directory with explicit per-agent selectors per `references/runtime-execution.md`. The writer may edit only the paths below, runs focused tests and reports without staging or committing. The coordinator owns integration and commits. This is one initial admission. Its fresh verification completes one delivery round. A dirty exact repair starts another.

### Guide execution wave 1 (sequential)

- Relation forced by: file ownership — all three cards edit `brain-memory/setup/doctor.sh`. IMPL-1 and IMPL-2 also share setup, library, startup guidance and setup tests. IMPL-1 and IMPL-3 share the memory contracts. Agent 1 handles IMPL-1, IMPL-2 and IMPL-3 in that order. No pair extends a sibling-created artifact, depends on a removal, or forces a competing recorded-value update. The three acceptance claims can hold together.
- **Agent 1 — Workstream A: memory setup and session hygiene** — IMPL-1, IMPL-2, IMPL-3 — files: `brain-memory/setup/profile.py`, `brain-memory/setup/lib.sh`, `brain-memory/setup/setup.sh`, `brain-memory/setup/doctor.sh`, `brain-memory/setup/templates/claude-session-start.sh`, `brain-memory/setup/templates/codex-session-start.sh`, `brain-memory/SKILL.md`, `tests/test_brain_memory_contract.py`, `tests/test_brain_memory_setup_contract.py`, `brain-memory/setup/templates/claude-session-post-write.sh`, `brain-memory/setup/uninstall.sh`, `brain-memory/setup/session_quality.py`, `memory-curate/SKILL.md`, `tests/test_memory_curate_terminal_gate.py`, `tests/test_dependency_contract.py` — complexity: L — reasoning: standard

| Guide execution wave | Agents | Cards | Complexity | Reasoning | Start profile | Dependencies | Target repository | Fast lane | Wave lane | Full lane |
|---|---|---|---|---|---|---|---|---|---|---|
| 1 | 1 | 3 | L | standard | default | none | `/Users/botmateusz/workspaces/claude/claude-skills-b16-brain-memory` | `full — no shallower recall admission` | `full — no shallower recall admission` | `python3 tools/concurrent_test_run.py` |

The lanes follow `references/gate-depth.md` and the published local block. Project commands require the ordinary invocation opt-in. The coordinator checks the writer's path ownership, reruns the three readings on the joined tree and requires three `True` results. Require all modules matching `tests/test_brain_memory*.py` and `tests/test_memory_curate*.py` to pass, including the three existing modules covered by `python3 -m unittest tests.test_brain_memory_contract tests.test_brain_memory_setup_contract tests.test_memory_curate_terminal_gate`. Run the full published local block in `CLAUDE.md` including coverage, lossless check, payload budgets, formatting, lint, typing and shell checks. Require every stage green, no test-count drop and no weakened assertion.

After implementation evidence is committed, bind fresh same-HEAD host gate evidence before protected independent verification. Follow `references/full-measurements.md`. The independent owner checks the actual workflows, negative controls and acceptance criteria. No fixture result proves live installation, deployment or any change to the live vault.

## Handoff

- Source: `docs/audits/operator-findings-20261216-1110-b16-brain-memory-vault-mcp-and-hygiene.md`
- Scope: `docs/audits/operator-findings-20261216-1110-b16-brain-memory-vault-mcp-and-hygiene.md#OP-01`, `docs/audits/operator-findings-20261216-1110-b16-brain-memory-vault-mcp-and-hygiene.md#OP-02`, `docs/audits/operator-findings-20261216-1110-b16-brain-memory-vault-mcp-and-hygiene.md#OP-03`
- State: `planned`
- Evidence: `uncommitted` at planning base `7bd5fa28c323a9071ae2f93ab5e295a2e6e59338`. All three source readings reproduced their stated baselines.
- Next: `/start-impl docs/impl-guides/b16-brain-memory-impl-guide-20261216-1112.md`
