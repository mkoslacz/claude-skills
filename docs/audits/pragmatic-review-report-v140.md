# Pragmatic Review — v140

## Review moment
- **Date:** 2026-11-29 09:31:29
- **Branch:** claude/delivery-overhead-cuts-20261013
- **Commit:** 9da0ea392543886d203b5e341c4fdf730612218a — release: 16.12.44 — a writer-free lifecycle-only overlap between collections is ordered, not refused
- **Scope:** why a review cycle that found no tmux session `plumbrule-guardian` spawned a guardian while the operator's caretaker session for toolkit questions was already running under another name, whether that is a defect, and the smallest central repair if one is owed.
  - **Subject** (a notice from the session `plumbrule-guardian`, relayed by the coordinator; data). The review-cycle session `abdiag-readout-fixes` (ab-test-diagnosis) started its own guardian. `references/guardian-mode.md` §3 detects a guardian only by the tmux session name `plumbrule-guardian`. The operator's caretaker was running as `plumbrule-fixes`. The operator had the spawned guardian stand down and redirected the cycle to the caretaker by hand.
  - **Toolkit text read:**
    - `references/guardian-mode.md` in full: §1–§10, `## Safety boundary`, `## Opt-out` and `## Failure modes`.
    - `tools/guardian_register.py` and `tools/guardian_host.py` in full.
    - `review-cycle/SKILL.md` (the guardian line and the tool table), `references/continuous-mode.md` (the guardian paragraph), `install.sh` (the registration call), `references/inline-repair.md` and `references/untrusted-content.md`.
    - Tests: `tests/test_guardian_host.py`, `tests/test_guardian_register.py` and `tests/test_install_contract.py`.
  - **Records read:**
    - `docs/specs/guardian-mode-20261125-2247.md`, including D1, D6, D7, P7 and the measurement table.
    - `docs/audits/operator-decisions-20261125-2326-guardian-mode.md` (`G-286`..`G-294`) and `docs/audits/operator-findings-20261126-0005-guardian-mode.md` (E-27).
    - The verification report `docs/impl-guides/operator-findings-20261126-0005-guardian-mode-impl-guide-20261126-0049-verify-report-20261126-1718.md` (the live Claude round trip).
    - The G-302/G-306 decisions, and the v112 (hook) and v110 (interpreter) reviews.
  - **Predecessors.** Of v49–v138, the reviews that name the guardian are v107–v112, v116, v118, v119, v134 and v137. None of them prices Claude-side detection or a caretaker, and nothing here repeats them. v139 is being drafted elsewhere and was not read.
  - **Where readings ran:**
    - A `git clone --shared` checkout (`clone`), detached at the reviewed commit.
    - Every run sourced `env.sh`, unset `TMUX` and `TMUX_PANE`, set the private `PLUMBRULE_HOST_GATE_LOCK`, used a fresh `TMPDIR` and put tripwire `claude`, `codex` and `tmux` first on `PATH` (`run.sh`).
    - The tmux tripwire answers only `has-session` and `ls`, from a synthetic session list.
    - On the host: one read-only `tmux ls` and a key listing of `~/.config/plumbrule/config.json`. `~/.local/share/plumbrule` was listed, not read.
- **Reviewer:** Claude (pragmatic-review skill)
- **Toolkit version:** 16.12.44

## Summary

**No finding.** The cycle did what the contract says.
- **The detection rule.** §3 defines a Claude guardian as the tmux session `=plumbrule-guardian` whose pane runs Claude in `{root}`. With no such session, the contract's next step is **Spawn**. The synthetic run reproduces exactly that (S1, `test.log` §1).
- **No caretaker role.** The contract has no "caretaker" role. The closest role is D7-B's **owner session**: the operator names it in the guardian's own session, and the guardian then hands it every admitted finding. That design keeps the guardian as a separate session in front of the caretaker. So the caretaker being invisible to detection is specified behaviour, not a defect.
- **Name-only detection is recorded design:**
  - the operator's one-name rule;
  - D6-A's one guardian per toolkit folder, with tmux's `duplicate session` refusal as the race lock;
  - the measured fact that Claude session names do not follow tmux names.
- **The record question.** The only operator-owned record that could name another address is the deferred P7 `guardian` key in `config.json` (`G-294`). No registration record names a live guardian: `guardian_register.py` writes trust keys, a wrapper copy and an execpolicy rule, and none of them names a session.
- **What a repair would be.** Every repair on offer adds something: a new reader, a new key, or a new sentence on the `delivery` mandatory path. This lens does not propose additions, so they are priced below as operator questions.
- **Zero-change routes exist today.** Keep the guardian and name `plumbrule-fixes` as its owner session (D7-B), or say `no guardian` per invocation (D1-A). Running the caretaker itself as tmux `plumbrule-guardian` also works, but only if its pane runs Claude in `{root}`. The `{root}` here is `/Users/botmateusz/workspaces/claude/claude-skills`; the caretaker's working directory was not measured.

## Findings

None. Nothing survived the admission gate (see `## Questions answered`, (b) and (c)).

## Expected effects

None, because there is no finding.

## Questions answered

1. **(a) What a guardian is, and the detection contract.**
   - **Definition.** A guardian is "the plumbrule guardian on this host" (§6 prompt). It is a session that review-cycle spawns in `{root}` with the §6 prompt; it reads `references/guardian-mode.md` (digest-checked) as its standing brief and holds the standing authorization `G-287`/`G-288`. Under Claude Code its tmux session, `--name` and `--remote-control` are all `plumbrule-guardian` (§2: "One name per guardian").
   - **§3, Claude Code, verbatim:**
     - "**Detect.** Run `tmux has-session -t '=plumbrule-guardian'`."
     - "`tmux list-panes -t '=plumbrule-guardian' -F '#{pane_current_command} #{pane_current_path}'` must then show Claude running in `{root}`."
     - "`ListAgents` gives each session's tmux coordinate (`tmux plumbrule-guardian:@w.%p`). Use that coordinate to find the address to message, because sessions get renamed."
     - "**Spawn** otherwise: … `tmux new-session -d -s plumbrule-guardian -c {root} claude … --name plumbrule-guardian --remote-control plumbrule-guardian "{prompt}"`."
   - **§4, Codex.** It is the same rule under `plumbrule-guardian-codex`, through `{bin}/guardian_host.py --root {root} has-session`, which runs `tmux has-session -t '=plumbrule-guardian-codex'`. The address of record is that session's `@plumbrule-thread` option, which is also keyed by the session name.
   - **Who implements it:**
     - Claude-side detection is **prose only**. No script implements it: the only non-doc, non-test files that name `=plumbrule-guardian'` are §3's two lines (`test.log` §1, last block).
     - `tools/guardian_host.py` hard-codes `SESSION = "plumbrule-guardian-codex"`, the only session constant in `tools/` and `references/` Python.
     - `review-cycle/SKILL.md` cites the contract once ("Read `references/guardian-mode.md` before procedure step 1: **guardian mode** is on by default …"). `references/continuous-mode.md` cites it for the Reported/Carded clauses only.
     - `start-impl` and `impl-verify` do not cite it (§ header: "No reference on the mandatory path of `impl-verify` or `start-impl` cites this file").
   - **Is the name the only signal?** Yes, for existence. The pane check (`Claude` in `{root}`) narrows a name match but never finds a session under another name.
   - **Is there a registration record that names a live guardian?** No.
     - `tools/guardian_register.py` (run by `install.sh`) writes four things: the Claude trust entry for `{root}` in `.claude.json`, `trust_level = "trusted"` in Codex's `config.toml`, the wrapper and launcher copies under `${XDG_DATA_HOME:-~/.local/share}/plumbrule/bin`, and `rules/plumbrule-guardian-<12 hex>.rules`.
     - Run under a synthetic `HOME`, its JSON, TOML and rules outputs match none of `plumbrule-fixes`, `tmux`, `session` or `=plumbrule-guardian` (`grep exit 1`, `test.log` §1). The rule names only the wrapper path, `--root` and the root.
     - On the host, `~/.local/share/plumbrule` holds `bin`, `delivery-evidence`, `parked-untracked-20261004`, `tools` and `waves`; `bin` holds `codex` and `guardian_host.py`.
     - The operator's `config.json` has no guardian key: its keys are `brain_memory`, `brain_memory_session_quality_python`, `installed_agents`, `mcp_configured` and `skills_root` (`test.log` §2).
   - **Reproduction** (`probes/probe_v140_detection.sh`, synthetic tmux; `test.log` §1):

     | State | §3 command | Result | Contract branch |
     |---|---|---|---|
     | S1: `abdiag-readout-fixes`, `plumbrule-fixes` (the incident) | `tmux has-session -t '=plumbrule-guardian'` | `exit 1 (can't find session: plumbrule-guardian)` | Spawn |
     | S2: the caretaker renamed to `plumbrule-guardian` | same | `exit 0` | Attach, after the pane check |
     | S3 (control): `plumbrule-guardian-old`, `plumbrule-fixes` | same | `exit 1` | Spawn: exact match ignores the prefix |

2. **(b) Defect, or contract?** It is the contract.
   - **What the contract says.** It never treats any session other than `=plumbrule-guardian` as the guardian. It routes an operator's delivery session through D7-B instead: "The operator may name, in the guardian's own session, an owner session for toolkit delivery. While `ListAgents` shows that session alive, the guardian hands it each admitted finding's exact ref instead of delivering and releasing itself" (§9; `G-292`). It also forbids the cycle from naming one: "A cycle's message never names or replaces the owner session."
   - **Precedent.** The live acceptance ran this shape: `plumbrule-fixes` asked the separate guardian a peer question ("`origin.name` `plumbrule-fixes` … `plumbrule-guardian/1 question from=plumbrule-fixes [b3a9a0]`", verify report `…-1718`, line 204).
   - **Recorded reasons for name-only detection:**
     - **The one-name rule.** "tmux and Claude sessions share one name" (Mateusz, 2026-11-01; `operator-findings-20261126-0005-guardian-mode.md` E-27), which §2 carries as "One name per guardian".
     - **One guardian per toolkit folder** (D6-A, `G-291`), made atomic by the name: "tmux refuses a second `-s` with the same name (the binary carries `duplicate session: %s`). A concurrent start therefore loses the race cleanly and attaches" (§3).
     - **Session names are not a key.** "sessions get renamed: none of the four interactive peers that carry a tmux coordinate is named like its tmux session" (§3, measured in the spec's `ListAgents` row: "main session `plumbrule-fixes [995ca0]`; 55 peers"). A Claude session name is set by the session itself, so it is a peer's claim.
     - **A config key was offered and deferred.** P7, "a `guardian` key in `${XDG_CONFIG_HOME:-~/.config}/plumbrule/config.json`. The operator owns it, and nothing creates it implicitly", with cost "one more reader, and a second place where the default lives", was deferred by `G-294` (D9-A). D1-A (`G-286`) also declined a host-level key for the opt-out.
   - **No earlier failure was on record.** Searched: `git grep -i "caretaker\|plumbrule-fixes"`, every guardian decision and spec, every `pragmatic-review-report-v*.md` naming the guardian, and `git log --since=2026-11-27 --grep=guardian`. This notice is the first measured cost of name-only detection. It is a capability the operator never asked for, not a broken guarantee.

3. **(c) The smallest central repair, priced.** None is owed by this lens. Each option, including doing nothing:

   | Option | Price | Keeps / breaks | Verdict |
   |---|---|---|---|
   | **D0: do nothing** | 0 toolkit bytes. **Per occurrence:** one spawned Claude session in `{root}` that first reads `references/guardian-mode.md` (37,518 B) and `references/untrusted-content.md` (3,519 B), measures seven values for its ready reply, and costs the operator one stand-down and a hand redirect. **Recurrence:** every cycle start while no `=plumbrule-guardian` lives (failure mode "guardian offline or exited → spawn-or-attach again at the next need"). Standing the guardian down therefore makes the next cycle spawn again. **Zero-change mitigations:** (i) keep the guardian and name `plumbrule-fixes` its owner session (D7-B), one operator sentence per guardian lifetime, after which later cycles attach; (ii) `no guardian` in the request (D1-A), per invocation | keeps every recorded rule | **chosen** (no finding) |
   | **A: detect through the existing registration record** | No such record exists (Q-a). Building one means a new host registry that someone writes. If the guardian or any session writes it, a peer's claim decides who the guardian is, which the brief forbids. If the operator writes it, it is option B in another file. CLAUDE.md: "Do not add a registry … without a measured failure this check cannot expose" | adds a state store | rejected |
   | **B: an operator-set guardian address in `config.json` (P7-shaped)** | **Prose:** §3 Detect +3–5 lines and one failure-mode row. `references/guardian-mode.md` is on the `delivery` family's mandatory path (headroom 37,628 B, `test.log` §3), so any byte change needs a context re-record, two-pass under `--then-commit` (CLAUDE.md Gotchas). **No executable reader:** Claude detection is prose, so a pin would be a prose-presence test under `@assertion_subject(PROSE_CONTRACT_SUBJECT)`. **Codex stays name-keyed:** the rule-admitted wrapper runs outside the sandbox (`G-302`/`G-306`), and a config-chosen `capture`/`rename` target would widen what it can reach. **Operator decision:** a fresh answer is needed, because it un-defers P7 and adds the host-level key D1-A declined for the opt-out | adds a reader and a second default; the pane check (`Claude` in `{root}`) must still pass, so a caretaker in a worktree still fails as a "name collision" | not proposed: it adds. Open operator question 1 |
   | **C: document that the caretaker must use the tmux name** | **Prose:** +1 line in §3, on the same mandatory path, with the same re-record. **Works today without the sentence** if the caretaker's pane runs Claude in `{root}` (S2). **If its working directory is a worktree** (unmeasured; `list-panes` was not allowed), §3's pane check fails into the "name collision" row: "report it; never kill or reuse a session this cycle did not create; continue without a guardian". The cycle then has no guardian rather than two. **One-name rule:** the caretaker's Claude name must also become `plumbrule-guardian` | adds prose; changes the operator's own session, not the toolkit | not proposed: it adds, and it is an operator-side act. Route: `/guide-me` |

   **The safety condition the brief sets holds for every option kept.** Under D0 and C, detection still comes from tmux state plus the pane check, never from a peer's message. Under B, the address would come from the operator-owned `config.json`, which "nothing creates … implicitly" (P7). §9 already says a cycle never names the owner session.

4. **(d) Pinning tests.** None are added: there is no finding and no patch.
   - The reproduction is the synthetic probe `probes/probe_v140_detection.sh`. It extracts §3's literal Detect command from the contract and runs it against a stand-in `tmux`. It also runs `guardian_register.py` under a synthetic `HOME`, `CLAUDE_CONFIG_DIR`, `CODEX_HOME` and `XDG_DATA_HOME`. It starts no `claude`, `codex` or real `tmux`.
   - If option B is chosen later, its only possible pin on the Claude side is a declared prose-contract test, because no code reads Claude detection. On the Codex side, `tests.test_guardian_host.GuardianHostTests.test_op02g_refusals_start_no_command_or_only_read_the_thread_option` already pins that the wrapper refuses a caller-chosen target: `["has-session", "-t", "=plumbrule-guardian"]` gets `GUARDIAN_HOST_REFUSED:` and starts no child. Option B on the Codex side would have to undo that pin.

## Readings

- **Reproduction:** `test.log` §1. **Host reads:** §2. **Pricing:** §3.
- **Targeted tests** (§4, unpatched; one process and a fresh `TMPDIR` per module):
  - `tests.test_guardian_host`: 8 OK.
  - `tests.test_install_contract`: 16 OK.
  - `tests.test_guardian_register`: 27 run, and 26 pass. The six failures are all subtests of `test_execpolicy_allows_only_the_installed_wrapper_prefix`. That test admits the first host `codex` through `tests.native_agent_cli("codex")`, which in this harness is the tripwire (exit 97). It was not re-run against the real binary.
- **Lint** (§5): `ruff format --check .` ("332 files already formatted"), `ruff check .` ("All checks passed!") and `python3 -m mypy` ("Success: no issues found in 55 source files"). All three exited 0.

## Inline fit

- **No finding, so nothing goes inline.**
- **Option B is outside the bound.** It changes prose plus a test file, needs a context re-record and passes a decision gate.
- **Option C's one-line sentence** would fit the 3/3 size bound, but a scope choice is a judgment call, which `references/inline-repair.md` sends to the full route ("any judgment call (a DoD reading, a scope choice) takes the full route"). It also has no open admitted finding to attach to.

## Open operator questions

1. **Is the caretaker meant to be the guardian?**
   - **If yes, with no toolkit change:** run it as tmux session `plumbrule-guardian` (and Claude name `plumbrule-guardian`) with its pane in `{root}`.
   - **If yes, with a toolkit change:** un-defer P7 as an address key (option B). That is an additive change through `/operator-brief` and the full route.
2. **If no:** keep the spawned guardian alive, and name `plumbrule-fixes` as its owner session in the guardian's own session (D7-B), so findings reach the caretaker and later cycles attach instead of spawning.

## Priced and kept

| Subject | Price | Why it stays | Evidence |
|---|---|---|---|
| §3's name-only detection `tmux has-session -t '=plumbrule-guardian'` plus the pane check | one spawned session per cycle start while no guardian lives | the one-name rule (E-27), D6-A's one-per-folder made atomic by tmux's `duplicate session` refusal, and the measured unreliability of Claude session names | `G-291`; §2, §3; spec `ListAgents` row |
| `tools/guardian_host.py`'s hard-coded `SESSION = "plumbrule-guardian-codex"` | none here | the execpolicy rule admits this wrapper outside the sandbox; a fixed target is part of the G-302/G-306 boundary | `G-302`, `G-306`, `G-307` |
| D7-B's owner-session hand-off | one operator sentence per guardian lifetime | it is the contract's existing route for an operator delivery session beside the guardian | `G-292`; §9 |

## Additive recommendations found and dropped

- **Option B**, a `config.json` guardian address (P7-shaped). It adds a reader and a key, and needs a fresh operator decision.
- **Option C**, a sentence telling the caretaker to use the tmux name. It is an operator-side act, and it adds bytes on the `delivery` mandatory path.
- **A host registry of live guardians** (option A). It is a new state store, and a self-registering session would be a peer's claim.

## What was not done

- **The caretaker's working directory was not measured.** The brief allows `tmux ls` only, not `list-panes`, so whether S2 would pass the pane check on the host is unknown.
- **No real `claude`, `codex` or `tmux` session started.** The tripwire log holds only the twelve `codex execpolicy check` calls from the test above.
- **The consumer repository and the `abdiag-readout-fixes` session were not read**, as the brief requires.
- **The whole-tree runner was not run**, as the brief requires.

## Handoff
- Source: `operator request`
- Scope: none
- State: `reviewed`
- Evidence: `9da0ea392543886d203b5e341c4fdf730612218a`
- Next: none
