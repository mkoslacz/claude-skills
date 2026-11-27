# Pragmatic Review — v112

## Review moment
- **Date:** 2026-11-27 00:17:37
- **Branch:** claude/delivery-overhead-cuts-20261013
- **Commit:** afaa15dd56e8a4c3b44922183e41392d16e66967 — docs: record G-312..G-318 and G-321 (canonical source layout: operator answers and the promotion defaults)
- **Scope:** an unattended Codex start that stopped at Codex's hook-review dialog. Covered: `brain-memory/setup/setup.sh` (the Codex hook writer and its `/hooks` reminder), `tools/guardian_register.py`, and `tools/guardian_host.py` `spawn`.
  - **The subject.** In live acceptance attempt 1 of `docs/impl-guides/operator-findings-20261126-1719-guardian-unattended-impl-guide-20261126-1835.md`, `plumbrule-acceptance-codex` (codex-cli 0.172.0) raised no folder-trust dialog. It stopped at "Hooks need review — 1 hook is new or changed. Hooks can run outside the sandbox after you trust them." The hook is `~/.codex/hooks.json` SessionStart → `~/.codex/hooks/brain-memory-codex-session-start.sh`. This run feeds the open target `docs/impl-guides/operator-findings-20261126-1719-guardian-unattended-impl-guide-20261126-1835-verify-report-20261126-2335.md#IV-01`.
  - **Toolkit text read:**
    - `brain-memory/setup/setup.sh`: `install_managed_script`, `render_codex_hooks`, `merge_codex_hooks`, `backup_once` and the closing notes;
    - `brain-memory/setup/doctor.sh:315`, `brain-memory/setup/README.md:164` and `brain-memory/setup/PROMPT-OTHER-MACHINE.md:60`;
    - `tools/guardian_register.py`, `tools/guardian_host.py` `_child_command`, and `tools/launch_preconditions.py` `codex_launcher_main`;
    - `references/guardian-mode.md` §4, `## Safety boundary` and `## Failure modes`;
    - the source report's `## Considered and excluded`, and `references/inline-repair.md`.
  - **History read:**
    - `git log -S'ręcznie zatwierdź hook przez /hooks'` and `git log -S'dangerously-bypass-hook-trust' -- brain-memory/` both return only `fc996608` (2026-07-18, "feat: add portable shared brain memory"). That commit wrote "Nie próbuj robić tego automatycznie i nigdy nie używaj `--dangerously-bypass-hook-trust`".
    - `git log -S'keeps_the_hooks_reminder'` returns `29e2561e` (CR-19, exit codes). It pins the reminder's presence on a first apply, not its repetition.
    - v49 to v111 were searched for `hooks.json`, `/hooks`, `hook trust`, `hook-review`, `disable hooks`, `features.hooks`, `CODEX_HOOKS` and `ręcznie zatwierdź`. None matches.
  - **Where readings ran.** Readings ran in fresh `git clone --shared` clones under `…/c30-next-20261116/v112/`. `clone` is at the reviewed commit and holds `fix.patch`; `headkit` is at the same commit, unpatched.
    - The Codex probes ran against scratch `CODEX_HOME`s `h1`..`h4`, with `HOME` set to `<home>/fakehome` and `TMUX`/`TMUX_PANE` dropped.
    - `~/.codex` was only read, and sqlite with `mode=ro`. No interactive Codex or Claude session was started.
    - Every reading is in `test.log` beside this report.
- **Reviewer:** Claude (pragmatic-review skill)
- **Toolkit version:** 16.12.28

## Summary

**The cause.** The dialog was not caused by setup rewriting the hook. On this host the hook was never trusted. `~/.codex/config.toml` and both of its backups hold no `hooks` line, and no `brain-memory-backup` of either hook file exists, so 18:44 was the hooks' first install (Q2).

**How Codex keys trust.** Codex 0.172.0 stores trust in the user `config.toml` as `[hooks.state."<hooks.json path>:<event>:<group>:<handler>"] trusted_hash = "sha256:…"` (P2).
- The hash covers the hook's definition only. A new inode or mtime does not change it, and neither do a changed script byte or a re-serialized `hooks.json`. A changed `timeout` turns the hook `modified` (P3).
- setup already writes nothing when the content is unchanged: the same inode and mtime survive a second apply (P9).

**The subtractions.** Two things are paid for no benefit.
- setup's `/hooks` reminder prints on every Codex apply, including one that wrote no hook. That tells the operator to repeat a trust act that, as measured, persists (CR-01, +3/−1, inline-sized).
- The Codex guardian loads every user-level Codex hook and is gated on its trust in a pane nobody watches. Yet the only such hook injects memory instructions that the guardian's own standing authorization excludes (CR-02).

**What stays operator-side.** Codex offers a non-interactive trust route: the app-server's `hooks/list` and `config/batchWrite` (P2/P7). Using it would contradict the operator's own recorded rule. The next acceptance's Codex cycle launch is fixed by an immutable guide. So one manual trust on this host is what the next attempt needs (Q4).

## Findings

| ID | Area | Severity | Location | Price | Breaks if removed | Recorded justification | Proposed subtraction |
|----|------|----------|----------|-------|-------------------|------------------------|----------------------|
| CR-01 | 8 | 💡 low | `brain-memory/setup/setup.sh`: the closing `if [ "$HAS_CODEX" = true ]; then note "W Codexie otwórz nową interaktywną sesję i ręcznie zatwierdź hook przez /hooks."` | **One false instruction per Codex apply.** On a synthetic home, run through the contract test's own harness, a second `--apply` keeps both hook files' inode and mtime and prints neither "Zainstalowano hook" nor "Scalono hook Codexa" (P9). It still prints the `/hooks` reminder (T2). Codex keeps trust across exactly that case. A rewrite with identical bytes, a changed script byte and a re-serialized `hooks.json` all stay `trusted`; only a changed definition turns `modified` (P3). The reminder is what the operator acts on: it opens an interactive session for a re-trust that Codex would not ask for. It also seeds the reading the acceptance log recorded, "both rewritten 2026-11-26 18:44", as a cause. | **Nothing.** A first install and any merge that changes `hooks.json` still print it, because `merge_codex_hooks` sets the flag right after its `mv`. A script-only update prints nothing, which is correct because Codex does not re-ask for it (P3). `doctor.sh:315` still warns on every run that hook trust must be checked by hand. `test_codex_present_apply_exits_zero_and_keeps_the_hooks_reminder`, `test_foreign_home_second_apply_is_idempotent`, `test_successful_claude_only_apply_exits_zero` and the whole `BrainMemorySetupContractTests` class (24 tests) pass (T1/T3). | **None for the repetition.** `fc996608` added the reminder with the first setup and states no reason to repeat it. `29e2561e` (CR-19) made it an explicit `if` for the exit status only. | **Condition the reminder on a hook write.** `CODEX_HOOKS_WRITTEN=false` beside `HAS_CODEX=false`, `CODEX_HOOKS_WRITTEN=true` after `mv "$tmp" "$CODEX_HOOKS_FILE"`, and the closing `if` reads `[ "$CODEX_HOOKS_WRITTEN" = true ]` (+3/−1). `tests/test_brain_memory_setup_contract.py` gains `test_a_second_codex_apply_that_writes_no_hook_drops_the_hooks_reminder` (+18/−0). **Inline fit: bound yes.** `inline_repair_bound` returns `None` (T4). The subject clause still needs G-64 admission, because this row is neither an IV nor an EFF of the running chain. |
| CR-02 | 8 | ⚠️ med. | `tools/guardian_host.py` `_child_command` `spawn`: `[tmux, new-session, -d, -s, plumbrule-guardian-codex, -c, {root}, {bin}/codex, --model, …, --ask-for-approval, {approval}, {prompt}]`, and its row in `references/guardian-mode.md` §4 | **A startup gate on every guardian spawn, for a hook the guardian must not act on.** Codex runs every enabled user-level hook (`hooks` is `stable true` in `codex features list`). Trust is user-global: a hook trusted from one cwd reads `trusted` from another (P4). An untrusted or modified one stops the TUI at "Hooks need review" in a detached pane that nobody attaches to. `## Failure modes` "startup dialog" then prescribes `./install.sh` and `guardian_register.py`, which write only `projects.<root>.trust_level` and so cannot clear it. The hook's payload is 1,892 B of instructions (template text before the vault path is substituted, `wc -c`; the installed script is byte-equal to the template) to read the vault and write a session note. `## Safety boundary` lists "any change to the operator's settings, permissions, global instructions, memory or vault" as needing a fresh operator answer, so for the guardian the payload is cost only. | **Nothing the guardian uses.** `toolkit` tracks no `.codex/` project hooks (`git ls-files` returns 0). The only user hook is the brain-memory one, and `plugin_hooks` is `removed`. Under `-c features.hooks=false`, which is what `--disable hooks` means by `codex --help`, `hooks/list` returns no hooks, against one `untrusted` without it (P5), so nothing is left to review. `{bin}/codex` passes options through (`codex_launcher_main` parses only its own three flags). `--disable hooks` neither trusts nor bypasses: it does not run the unreviewed hook, so it is not the `--dangerously-bypass-hook-trust` that `fc996608` forbids. `## Safety boundary`'s "no bypassed hook" sits under "History is never rewritten" and concerns Git. | **None found.** `3c8b6e61`/`ad54cb44` (IMPL-2) wrote the argv. No record weighs Codex lifecycle hooks in the guardian. The source's `## Considered and excluded` does not name hook trust (`IV-01`). | **Condition the guardian's hook load on Codex itself.** The spawn argv gains `--disable`, `hooks` after the launcher (+2 lines in `tools/guardian_host.py`), and the §4 `spawn` row gains the same two tokens. `tests/test_guardian_host.py`'s exact spawn argv list changes too. **Inline fit: no.** The test edit is not added-only, and the contract row is a second changed file. This is a card. It removes the guardian's half of `IV-01` only. The TUI effect is inferred from `hooks/list`, and only the next live acceptance observes it. |

## Expected effects

| Finding | Observable | Read how | Value at emission |
|---|---|---|---|
| `docs/audits/pragmatic-review-report-v112.md#CR-01` | whether a second Codex `--apply` that writes no hook prints the `/hooks` reminder, with `.codex/hooks.json` state unchanged | From the repository root run `python3 -m unittest tests.test_brain_memory_setup_contract.BrainMemorySetupContractTests.test_a_second_codex_apply_that_writes_no_hook_drops_the_hooks_reminder`. This is an exact structural reading: unittest's own result line over a list equality of whole stdout lines and a tuple equality of the file's state | `FAILED (errors=1)` at `afaa15dd`, where the test is absent (T0). With the test alone, `setup.sh` at `afaa15dd`, it is FAIL: `['• W Codexie otwórz nową interaktywną ses[38 chars]ks.'] != []` (T2). With `fix.patch` it is `ok` (T1). |
| `docs/audits/pragmatic-review-report-v112.md#CR-02` | the token after `--disable` in the Codex guardian's spawn argv | From the repository root run `python3 -c "import sys;sys.path.insert(0,'.');from tools.guardian_host import _child_command as c;a=c('/r',['spawn','--model','m','--effort','high','--sandbox','workspace-write','--approval','on-request','p']);print(a[a.index('--disable')+1] if '--disable' in a else 'absent')"`. This is an exact structural reading: list membership and the next index of the argv the wrapper returns | `absent` at `afaa15dd` (T0b, T7) |

## Questions answered

1. **Where Codex 0.172.0 records hook trust.** It is a config key, not sqlite.
   - **Key and hash.** `[hooks.state."<absolute hooks.json path>:session_start:<group index>:<handler index>"] trusted_hash = "sha256:<64 hex>"` lives in `$CODEX_HOME/config.toml` (P2). The binary also names `trusted_content_hash`, `enabled` and `HookStateToml`.
   - **What the hash covers.** The hash does not depend on where `hooks.json` lives: the host file copied to two other homes gives the same `sha256:9d1b9d08…adca` (P8). Naive canonical JSON forms do not reproduce it, so a direct TOML write cannot compute it.
   - **Host reading.** `state_5.sqlite` and `.codex-global-state.sqlite` have no hook or trust table, read with `mode=ro`.
   - **Non-interactive routes.**
     - The experimental app-server (`codex app-server --listen stdio://`) offers `hooks/list` (per-hook `key`, `currentHash`, `trustStatus` ∈ `managed`/`untrusted`/`trusted`/`modified`; P1) and `config/batchWrite`. An upsert of `hooks.state` with `{key: {trusted_hash: currentHash}}` makes `hooks/list` read `trusted` (P2). A trusted hook then runs under plain `codex exec`: "hook: SessionStart … Completed" (P7).
     - `--dangerously-bypass-hook-trust` runs enabled hooks without persisted trust for one invocation (P6).
     - `--disable hooks` / `-c features.hooks=false` loads none (P5).
     - There is no `codex hooks` subcommand (`codex --help`), and `codex exec --trust` saves project trust only.
     - Under `codex exec`, an untrusted hook is skipped silently, with no dialog and no `ran.log` (P6).
2. **Why "new or changed".**
   - **New.** No `hooks.state` entry has ever existed in `~/.codex/config.toml` or its two backups (`grep -c hooks` → 0, 0, 0).
   - **First install.** `backup_once` copies any existing file before replacing it, and no `hooks.json.brain-memory-backup-*` or script backup exists. So both files were first created at 18:44.
   - **"Or changed" is fixed text.** The dialog's "1 hook is new or changed." is a fixed string of the binary.
   - **Identical rewrites.** setup does not rewrite identical content: `cmp -s` returns early in both writers, and a second apply keeps inode and mtime (P9). Codex would not care if it did. It keys on the definition hash, so a new inode or mtime, a changed script byte, a mode change and a re-serialized `hooks.json` all stay `trusted` (P3).
   - **What does re-ask.** A changed `command`, `timeout`, `matcher` or `statusMessage` does. So does a new host, because the key holds the absolute path.
3. **The options, priced.**
   - **(a) Idempotent setup write.** Already true (P9), so it costs 0 lines. It cannot help, because Codex does not key on what it would preserve. What is left is the reminder that wrongly implies it does (CR-01).
   - **(b) Registration records Codex's hook trust.** A supported mechanism exists, but only through the experimental app-server: spawn `codex app-server`, read `hooks/list`, select the toolkit-owned handler by its exact command, and upsert its `trusted_hash`. That is an estimated 60–100 lines in `tools/guardian_register.py` plus tests; the estimate is not measured. A sandboxed writer can test it only with a real `codex` binary against synthetic `CODEX_HOME`s, as P2/P7 did.
     - **The recorded rule.** It contradicts the operator's own rule in `fc996608` ("Nie próbuj robić tego automatycznie"). It is also the shape the source's `## Considered and excluded` already refused for folder trust: the AppServer config writer would not be the only writer.
     - **The scope.** Trust covers only the command line, never the script's bytes (P3). Trusting automatically would let every later script rewrite run outside the sandbox unreviewed. Only an operator decision can admit it.
   - **(c) A per-session flag at the guardian spawn.** `--disable hooks` is supported. Two tokens in `tools/guardian_host.py`, the §4 row and one test edit (CR-02).
     - **What a writer can test.** A sandboxed writer can implement it and test it fully at argv level with no Codex start. `hooks/list` under the flag (P5) can be re-measured in a synthetic home.
     - **Its limit.** It cannot cover the acceptance's Codex **cycle** launch. That launch is written in the immutable guide's `## Live acceptance`, and a cycle coordinator is the session that should get the memory hook.
     - **The other flag.** `--dangerously-bypass-hook-trust` is forbidden by `fc996608` and runs the unreviewed hook, so it is not an option.
   - **(d) Contract text.**
     - **Where it goes.** One clause in `## Failure modes`: a hook-review dialog is an operator step, done once per hook definition change on each host, because trust persists across setup reruns (P3/P9). Plus a narrower CLAUDE.md line: "a new or definition-changed Codex hook needs manual trust once".
     - **Cost and test.** Text only, which a writer can land, and no test proves the operator act.
   - **Which one.** For the guardian, (c) via CR-02. For the next acceptance, (d) plus the one operator act in Q4. (b) only on an explicit operator decision.
4. **What the next live acceptance needs from Mateusz.** With no route the rules admit for the cycle launch, Mateusz does one thing, once on mac-mini-bot, before the next attempt.
   - **Trust the hook.** In an attended terminal, start `codex` in any folder; trust is user-global (P4). At "Hooks need review", choose "1. Review hooks", or type `/hooks` in a session. Check that the command is `/Users/botmateusz/.codex/hooks/brain-memory-codex-session-start.sh`, trust it, and quit.
   - **Read it back.** `grep -n -A1 'hooks.state' ~/.codex/config.toml` must print `[hooks.state."/Users/botmateusz/.codex/hooks.json:session_start:0:0"]` and `trusted_hash = "sha256:9d1b9d0878a132f352fe24d60011d812b62b4a8c843f63609cd99b51e8d1adca"` (P8 gives the definition's hash).
   - **How long it holds.** It holds across further setup runs until `render_codex_hooks` changes.
   - **Alternatively,** an operator decision that admits (b), or that names the dialog an operator step under (d).

## Readings

- **P1:** `h1`, a copy of the host hook re-pathed into the scratch home. `hooks/list` → `key …/h1/hooks.json:session_start:0:0`, `source user`, `currentHash sha256:e7d66cf3…93bb`, `trustStatus untrusted`.
- **P2:** `config/batchWrite` `{"keyPath":"hooks.state","mergeStrategy":"upsert","value":{key:{"trusted_hash":currentHash}}}` → `status ok`. `config.toml` then holds `[hooks.state."…:session_start:0:0"] trusted_hash = "sha256:e7d66cf3…"`, and `hooks/list` → `trusted`.
- **P3:** after P2: a rewrite with identical bytes (new inode 26073172→26073349, new mtime) → `trusted`; identical `hooks.json`, new inode → `trusted`; a script line appended → `trusted`; restored → `trusted`; mode 700→755 → `trusted`; `timeout` 5→6 → `modified` (hash `6ab7f664…`); compact re-serialization → `trusted`.
- **P4:** `h1`'s trust read from a second cwd → `['trusted']`.
- **P5:** `h2`, a marker hook. `hooks/list` → `[('hooks.json:session_start:0:0', True, 'untrusted')]`; with `-c features.hooks=false` → `[]`.
- **P6:** `h2` `codex exec` (no auth, rc 1 at the 401 after start). Untrusted: no `ran.log`, no hook line. With `--dangerously-bypass-hook-trust`: "warning: `--dangerously-bypass-hook-trust` is enabled…", "hook: SessionStart", "hook: SessionStart Completed", and `ran.log` written.
- **P7:** `h2` trusted through P2's route, then plain `codex exec`: "hook: SessionStart", "hook: SessionStart Completed", and `ran.log` written.
- **P8:** a byte-equal copy of host `~/.codex/hooks.json` in `h3`, and again in `h4/deeper`: both `untrusted`, `currentHash sha256:9d1b9d0878a132f352fe24d60011d812b62b4a8c843f63609cd99b51e8d1adca`.
- **P9:** `setup.sh --apply` twice through `BrainMemorySetupContractTests`'s harness. Apply 1 writes both files and prints the `/hooks` reminder. Apply 2 keeps `hooks.json` ino 26091371, mtime_ns 1795734869654444690, and the script's ino and mtime, prints no hook note, and still prints the reminder.
- **T0/T0b:** `headkit` at `afaa15dd`: CR-01's test `FAILED (errors=1)`, rc 1; CR-02's reading `absent`.
- **T1:** with `fix.patch`, 4 named tests → `Ran 4 tests … OK`, rc 0.
- **T2:** the revert probe, `setup.sh` at `afaa15dd` with the new test kept → FAIL `['• W Codexie otwórz nową interaktywną ses[38 chars]ks.'] != []`, rc 1.
- **T3:** the whole `BrainMemorySetupContractTests` with `fix.patch` → `Ran 24 tests … OK`.
- **T4:** `inline_repair_bound` over the fix's numstat (`3 1 brain-memory/setup/setup.sh`, `18 0 tests/test_brain_memory_setup_contract.py`) → `None`.
- **T5:** `tests.test_lightweight_contract.ProseAssertionSubjectTests` with the new test → `Ran 10 tests … OK`.
- **T6:** `ruff format --check`, `ruff check` and `shellcheck --severity=error` clean on the changed files.

## Open operator questions

1. **CR-01: inline or a card?** It fits the bound (T4). It is a subject of the inline route only after G-64 admits it into the running version through `/add-to-cycle`. Otherwise it becomes a card. This report does not choose.
2. **`IV-01`'s scope.** CR-02 removes the guardian's half. The cycle-launch half is either Mateusz's one trust act (Q4) or an operator decision that admits automated trust (b) over `fc996608`'s rule. Only he can make either call.

## Priced and kept

| Subject | Price | Why it stays | Evidence |
|---|---|---|---|
| `setup.sh`'s `cmp -s` early returns in `install_managed_script` and `merge_codex_hooks` | 4 lines each | Already the idempotent write that option (a) asks for. A second apply keeps inode and mtime. | P9 |
| `doctor.sh:315`'s unconditional hook-trust warning | 1 line per doctor run | The state is readable (P2), but only through the app-server; a key-presence grep would miss `modified`. It is the remaining reminder once CR-01 lands. | P1–P3 |
| The rule "never automatically, never `--dangerously-bypass-hook-trust`" (`PROMPT-OTHER-MACHINE.md:60`, `README.md:164`) | 2 lines | A recorded operator rule (`fc996608`). Trust covers only the command line, never the script's bytes, so the one human review is the only check on what runs outside the sandbox. | P3; `fc996608` |
| `tools/guardian_register.py` writing folder trust only | 0 lines changed | Hook trust needs Codex's own hash from the app-server and contradicts the recorded rule. Extending the routine is option (b), which needs an operator decision. | P2, P8; the source's `## Considered and excluded` |

## Additive recommendations found and dropped

- **A routine that writes Codex hook trust through `hooks/list` + `config/batchWrite` (option b).** Dropped here as an addition that also overrides a recorded operator rule. Routed to `IV-01`'s operator decision.
- **A `## Failure modes` row for the hook-review dialog, and a narrower CLAUDE.md "New Codex hooks" line (option d).** Dropped as additive text. Routed to `IV-01`'s guide.
- **Making `doctor.sh` read hook trust through the app-server.** Dropped: it adds a Codex app-server start to every doctor run.
- **`--disable hooks` on the acceptance's Codex cycle launch.** Dropped: that launch is in an immutable guide, and the cycle coordinator is the session meant to get the memory hook.

## Handoff
- Source: `operator request`
- Scope: `CR-01`, `CR-02`
- State: `reviewed`
- Evidence: `afaa15dd56e8a4c3b44922183e41392d16e66967`
- Next: `/impl-guide docs/audits/pragmatic-review-report-v112.md`
