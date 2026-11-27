# Implementation Verification Report

**Delivery round:** 2 of 5
**Source:** `docs/impl-guides/operator-findings-20261126-1719-guardian-unattended-impl-guide-20261127-2148.md`, `docs/impl-guides/operator-findings-20261126-1719-guardian-unattended-impl-guide-20261127-2148-impl-report-20261127-2310.md`, `none`

## Verification moment
- **Date:** 2026-11-27 23:18:08
- **Branch:** detached HEAD in the dedicated clean verifier checkout `/Users/botmateusz/workspaces/claude/claude-skills/.plumbrule/tmp.noindex/evidence/c30-next-20261116/verify-target-gu-iv` (the toolkit branch `claude/delivery-overhead-cuts-20261013` at the same commit)
- **Commit:** `3c31124ed3486c38454079204e4e7539835b6874` — docs: report the unattended-start target-IV replan implementation attempt (IMPL-1 implemented: the adjudicated OP-02g reader)
- **Impl guide:** docs/impl-guides/operator-findings-20261126-1719-guardian-unattended-impl-guide-20261127-2148.md
- **Implementation report:** docs/impl-guides/operator-findings-20261126-1719-guardian-unattended-impl-guide-20261127-2148-impl-report-20261127-2310.md
- **Goal doc:** docs/impl-guides/operator-findings-20261126-1719-guardian-unattended-impl-guide-20261126-1835-goal.md
- **First guide:** docs/impl-guides/operator-findings-20261126-1719-guardian-unattended-impl-guide-20261126-1835.md
- **Parent cycle:** docs/impl-guides/review-cycle-direct-change-20261126-1835.md
- **Severity floor:** medium
- **Start profile:** default
- **Previous verification-chain head:** none
- **Attempted cards:** `docs/impl-guides/operator-findings-20261126-1719-guardian-unattended-impl-guide-20261127-2148.md#IMPL-1`
- **Source reports:** `docs/audits/operator-findings-20261126-1719-guardian-unattended.md`
- **Reviewer:** Claude (impl-verify skill)
- **Toolkit version:** 16.12.31
- **Reasoning tier applied:** verifier `standard` (required `standard`), start profile `promoted`, `claude-opus-5-5` at `high` through the Workflow `agent()` launch (`model: opus`, `effort: high`). Final implementing rung from the implementation report: Agent 1 (IMPL-1) `standard/default`, delegated to Codex gpt-6-luna at max under the executor act X-10
- **Protected admission:** `resolved_model=claude-opus-5-5`; `resolved_effort=high`; `expected_base=3c31124ed3486c38454079204e4e7539835b6874`; `no_history_run_id=a22af1cac10e9e513`; `execution_owner=verifier:1f5e83f9a468df335a3d395435cb4f79`; `verdict_owner=verdict:1f5e83f9a468df335a3d395435cb4f79`
- **Round evidence collection:** the launch's own `/Users/botmateusz/.claude/skills-runtime/bin/python3 /Users/botmateusz/workspaces/claude/claude-skills-overhead-cuts/tools/round_evidence.py collect --root /Users/botmateusz/workspaces/claude/claude-skills-overhead-cuts --guide docs/impl-guides/operator-findings-20261126-1719-guardian-unattended-impl-guide-20261127-2148.md --wave 1 --admitted-head 3c31124ed3486c38454079204e4e7539835b6874 --capture /Users/botmateusz/workspaces/claude/claude-skills/.plumbrule/tmp.noindex/evidence/c30-next-20261116/records.noindex/c30-gu-iv-w1/launch-verify/capture-integration-final.json --integration-only --cards IMPL-1 --verification docs/impl-guides/operator-findings-20261126-1719-guardian-unattended-impl-guide-20261126-1835-verify-report-20261127-1357.md` exited 0 (`steps.json` step `collect`) against admitted head `3c31124ed3486c38454079204e4e7539835b6874`. It is merged with the wave collection `records.noindex/c30-gu-iv-w1/collect.json`. Before launch, `admitted-state --probe` exited 0, `launch_preconditions.py` exited 0 and preflight read `ready`. This verifier then ran its own `round_evidence.py admitted-state --root <the verifier checkout>` over both collections (`--cards IMPL-1`; runtime and orchestrator runtime `claude-code`; native record `agent-a22af1cac10e9e513.jsonl`), which exited 0. `protected_runtime_record.py --dispatch-calls … --launch-context …` produced the record below, and `--validate --root <the verifier checkout>` reads it `valid`
- **Routing receipt:**
  - Source: the target-IV replan guide's one card, IMPL-1, sourcing `docs/impl-guides/operator-findings-20261126-1719-guardian-unattended-impl-guide-20261126-1835-verify-report-20261127-1357.md#IV-01`. Open set of this lineage at admission (`finding_guard.py open` at `3c31124e`, `open findings: 61 / 1848`): that `IV-01` alone. The 2335 `IV-01` is closed `landed` by G-347 and is not open.
  - Route `independent verification`, authority `final`. Capability: Workflow `agent(prompt, {label, phase, model, effort})` with `model: opus` and `effort: high`, resolving to `claude-opus-5-5` at `high`. Rung standard/promoted.
  - Payload: the protected dispatch payload is 35,701 B, SHA-256 `297475e496fd2235457a0334546812b757450c474397efc7224587a4d4ae048b`, recomputed with `wc -c` and `shasum -a 256` and equal. The protocol digest `4a34015a9898c71a2edcefb117141fbd99af535db8b065974a6a992a578a8e59` was recomputed from the resolved toolkit and is equal. The three source-tuple originals were re-hashed at the target, are equal, and were read in full, in order.
  - Expected base and started HEAD: `3c31124ed3486c38454079204e4e7539835b6874`; `HEAD^{tree}` equals the index tree `5bb5a8ef64868ac66e96b3a750f772145c1d7c14`, and the checkout has no staged, changed or untracked path.
  - Workspace: the dedicated clean checkout `verify-target-gu-iv`, read-only for this verifier. Readings and tests ran in the verifier's own `git clone --shared` clones under `launch-verify/verifier/`: `read` at the verified commit, `prev` at `6752ce9d9dee74aa25a9431cecff3073e722141c`, `base` at the wave base `92835384`, and `neg` at the wave base with the first guide's unmodified program written to `docs/readings/gu_op02g.py`. The two control trees `guardian2/pwide6` and `guardian2/pinroot6` were only read, and each still has 0 status lines.
  - Owners: execution `verifier:1f5e83f9a468df335a3d395435cb4f79`, verdict `verdict:1f5e83f9a468df335a3d395435cb4f79`.
  - No fallback and no escalation. This verifier started no guardian, no session and no `tmux`, sent no `codex queue`, and wrote no host configuration. It ran `codex execpolicy check` only inside the readers, with their scratch `CODEX_HOME`. Every reader ran with `TMUX`, `TMUX_PANE` and `XDG_DATA_HOME` removed, `TMUX_TMPDIR=/var/empty` and lead A's `sandbox-exec` profile.
- **Cost vector:** tokens: runtime-only, `unavailable`; spend: `unavailable`. Wall clock (UTC):
  - admission 22:11:24Z, the admitted state, record and `valid` by about 22:12Z;
  - the three originals read about 22:12Z to 22:13Z;
  - `gate-reuse` for both gates, exit 0, and the retained logs re-hashed about 22:13Z;
  - readings at the verified commit, the wave base, `6752ce9d`, the unmodified-program control and the two stand-in controls, the first guide's own readings and the guardian-mode readings, about 22:14Z to 22:16Z, each about 0 to 4 s;
  - the 54 named tests, the budgets and the acceptance records about 22:16Z to 22:17Z;
  - review evidence, the global audit, then the draft and preflight from about 22:17Z.

  Coordination: one verifier launch, no sub-agent, no managed-probe owner, no whole-tree gate run (both reused under `gate-reuse` v3). Prompt/context bytes: the dispatch payload 35,701 B and the three source-tuple originals 226,096 B (65,390 + 67,746 + 92,960). No runtime cost receipt is embedded, because the runtime reported no token or spend values for this attempt
- **Managed-probe capacity evidence:** not applicable — no `run-probes` owner was allocated. IMPL-1 adds or changes no test assertion (`A = 0`, `## Falsifiability samples`) and its Definition of Done names no probe; the reader's own discrimination is measured by its readings at `6752ce9d` and over the unmodified program
- **Managed-probe owner closeout:** not applicable — no managed-probe owner was allocated, so no owner closeout exists
- **Source-integrity evidence:** the target checkout `verify-target-gu-iv` was snapshot after admission and again after every reading, test and draft step, and the two are identical (`diff` exit 0): status=0, tracked_bytes=84696278, untracked=0, index_sha=2e97ff0b1f3a25a4, head=3c31124ed3486c38454079204e4e7539835b6874, head_tree=5bb5a8ef64868ac66e96b3a750f772145c1d7c14 index_tree=5bb5a8ef64868ac66e96b3a750f772145c1d7c14, config_sha=e4d77cade1b63579, refs_sha=e3aac90a31917011, worktrees=1, admin_sha=689ae791af57dfc2.
  - `index_sha` is SHA-256 over `git ls-files -s`, `config_sha` over `git config --local --list`, `refs_sha` over every ref and its object, and `admin_sha` over the Git administration files outside objects, logs and the index.
  - Readings ran with `PYTHONDONTWRITEBYTECODE=1` and `python3 -B`; the host's tmux server read pid 16392 before and after every reader run, with `ps` only.
- **Final post-join global audit:** `python3 /Users/botmateusz/workspaces/claude/claude-skills-overhead-cuts/references/scratch_workspace.py audit --repo /Users/botmateusz/workspaces/claude/claude-skills/.plumbrule/tmp.noindex/evidence/c30-next-20261116/verify-target-gu-iv --assert-clean --json` exited 0: managed_path_count 0, managed_registered_count 0, logical_bytes 0, allocated_bytes 0, duplicate_owners [], common_directories [], private_object_stores [], registry_path_divergence [], violations []

## Protected independent admission

```json
{"admission_started_at":"2026-11-27T22:11:24.475Z","admitted_writer_rows":[{"final_head":"300ac3b7fe4448dc8e6151d57dfc2f939ad18f87","joined_at":"2026-11-27T21:45:34.497337+00:00","owner":"01a21eec-6ed9-7bc0-bf79-aa009f7b10d5","terminal_receipt":{"actual_changed_paths":["docs/readings/gu_op02g.py"],"cards":["IMPL-1"],"collector_status":"normal","expected_base":"9283538427c54dbe64b4d185653db8b5a5a27101","final_head":"300ac3b7fe4448dc8e6151d57dfc2f939ad18f87","owner":"01a21eec-6ed9-7bc0-bf79-aa009f7b10d5","schema":"worker-terminal-receipt-v1","terminal_state":"complete","workspace_closeout":"clean"},"terminal_state":"complete","workspace_closeout":"clean"},{"final_head":"3c31124ed3486c38454079204e4e7539835b6874","joined_at":"2026-11-27T22:10:59.258647+00:00","owner":"orchestrator:integration-final-3c31124ed348","terminal_receipt":{"actual_changed_paths":["docs/impl-guides/operator-findings-20261126-1719-guardian-unattended-impl-guide-20261127-2148-impl-report-20261127-2310.md"],"cards":[],"collector_status":"normal","expected_base":"386cb8842b91cdea704cf948f6f2f7361cc2657d","final_head":"3c31124ed3486c38454079204e4e7539835b6874","owner":"orchestrator:integration-final-3c31124ed348","schema":"worker-terminal-receipt-v1","terminal_state":"complete","workspace_closeout":"clean"},"terminal_state":"complete","workspace_closeout":"clean"},{"final_head":"386cb8842b91cdea704cf948f6f2f7361cc2657d","joined_at":"2026-11-27T21:45:34.908065+00:00","owner":"orchestrator:integration-w1-386cb8842b91","terminal_receipt":{"actual_changed_paths":["docs/readings/gu_op02g.py"],"cards":[],"collector_status":"normal","expected_base":"9283538427c54dbe64b4d185653db8b5a5a27101","final_head":"386cb8842b91cdea704cf948f6f2f7361cc2657d","owner":"orchestrator:integration-w1-386cb8842b91","schema":"worker-terminal-receipt-v1","terminal_state":"complete","workspace_closeout":"clean"},"terminal_state":"complete","workspace_closeout":"clean"}],"direct_launch_receipt":{"accepted_effort":"high","accepted_model":"claude-opus-5-5","admitted_writer_owners":["01a21eec-6ed9-7bc0-bf79-aa009f7b10d5","orchestrator:integration-final-3c31124ed348","orchestrator:integration-w1-386cb8842b91"],"execution_owner":"verifier:1f5e83f9a468df335a3d395435cb4f79","expected_base":"3c31124ed3486c38454079204e4e7539835b6874","issued_at":"2026-11-27T22:11:24.475Z","no_history_run_id":"a22af1cac10e9e513","verdict_owner":"verdict:1f5e83f9a468df335a3d395435cb4f79"},"dispatch_payload_binding":{"envelope_sha256":"d74df634f301a9feabd976af3adf600205caf1d4feb156d4a8e92ba51faa77cd","expected_base":"3c31124ed3486c38454079204e4e7539835b6874","instruction_sha256":"f70aee0cde11574969a4b241332f84c3d4ca06aef1127f1609625a408d2c3fff","native_message":"opaque","payload_bytes":35701,"payload_encoding":"plaintext-utf8","payload_sha256":"297475e496fd2235457a0334546812b757450c474397efc7224587a4d4ae048b","protocol_sha256":"4a34015a9898c71a2edcefb117141fbd99af535db8b065974a6a992a578a8e59","schema":"protected-payload-binding-v1","source_tuple":[{"bytes":65390,"path":"docs/impl-guides/operator-findings-20261126-1719-guardian-unattended-impl-guide-20261127-2148.md","sha256":"94479f20de86c148ba5248023d37128d1ab9d9207f251e8d23f0a71fda0f461e"},{"bytes":67746,"path":"docs/impl-guides/operator-findings-20261126-1719-guardian-unattended-impl-guide-20261127-2148-impl-report-20261127-2310.md","sha256":"378d10b348e8ae787fbd4776787cfad38c49fd8ed3aeb96968dfdc4abe3c7842"},{"bytes":92960,"path":"docs/impl-guides/operator-findings-20261126-1719-guardian-unattended-impl-guide-20261126-1835-verify-report-20261127-1357.md","sha256":"8a77a892a45ce3704372f9e277747f3d8d0de21da7781aa0c2c7f772837332fd"}],"toolkit_root":"/Users/botmateusz/workspaces/claude/claude-skills-overhead-cuts"},"schema":"direct-protected-admission-v2","verifier_resolved_effort":"high","verifier_resolved_model":"claude-opus-5-5"}
```

## Global checks

| Check | Outcome | Evidence |
|---|---|---|
| full regression | PASS | `python3 tools/concurrent_test_run.py` exit 0; tests 5995/5995; reused from `386cb8842b91cdea704cf948f6f2f7361cc2657d` under environment `/Users/botmateusz/workspaces/claude/claude-skills/.plumbrule/tmp.noindex/evidence/c30-next-20261116/records.noindex/c30-gu-iv-w1/launch-verify/gate-environment.json` SHA-256 `79c1c387745b0622bba4471e5aad5d22b5d749647832740f3ccf40bbc721a276` per gate-reuse. `round_evidence.py gate-reuse` with `--implementation-report` naming this report's implementation report, `--gate "full regression"`, that command and that environment file exited 0 with `full-gate-reuse-v3`, `reusable: true`, no changed gate input, no identity mismatch, and the one changed path the implementation report, receipted. The run's log (11,635 B, SHA-256 `e740eb9fa9f0f72d2f58824ca2f5277a44b90a8ae6428f71894b0cd1b9267bd2`, re-hashed by this verifier and equal to its record) reads `Ran 5995 tests in 184.0s across 122 modules (0 failed)` with an empty failing-records block, including `tests.test_guardian_register` 27, `tests.test_guardian_host` 8, `tests.test_install_contract` 16, `tests.test_concurrent_test_run` 54 and `tests.test_lightweight_contract` 130, each `ok` |
| quality gates | PASS | `/bin/sh /Users/botmateusz/workspaces/claude/claude-skills/.plumbrule/tmp.noindex/evidence/c30-next-20261116/records.noindex/c30-gu-iv-w1/close-round/quality-gates.sh` exit 0; stages 11/11; reused from `386cb8842b91cdea704cf948f6f2f7361cc2657d` under environment `/Users/botmateusz/workspaces/claude/claude-skills/.plumbrule/tmp.noindex/evidence/c30-next-20261116/records.noindex/c30-gu-iv-w1/launch-verify/gate-environment.json` SHA-256 `79c1c387745b0622bba4471e5aad5d22b5d749647832740f3ccf40bbc721a276` per gate-reuse. The same `gate-reuse` with `--gate "quality gates"` and that command exited 0, `reusable: true`, no mismatch. The log (7,978 B, SHA-256 `2689f64d34bd5ce085d1bb08cafebd009aa45175f06f08eb1820665c1104e8bc`, re-hashed and equal) reads `=== GATE 01 EXIT=0` to `=== GATE 11 EXIT=0` and `QUALITY GATES OK`: five coverage floors, finding guard (`ok (1848 findings, 1699 cards, 61 open)`), payload budget, ruff format, ruff check, mypy and shellcheck |
| holistic audit | PASS | `## Holistic audit`; completed independent walk at `3c31124ed3486c38454079204e4e7539835b6874`; it emits no finding |

## Dashboard

| Metric | Value |
|--------|-------|
| Total cards | 1 |
| ✅ Implemented | 1 (100%) |
| ⚠️ Partial | 0 (0%) |
| ❌ Not implemented | 0 (0%) |
| 🔀 Differently than plan | 0 |
| 🗑️ No longer needed | 0 |
| Total DoD points | 13 |
| DoD points met | 13 (100%) |
| Tests required | 0 new (the card adds no test); 54 existing tests named by its Definition of Done |
| Tests existing | 54 of 54 (100%): 8 in `GuardianHostTests`, 27 in `GuardianRegisterTests`, 16 in `InstallContractTests`, 2 `TimingLogTests` and the path-ceiling test |
| Tests passing | 54 / 54 by full name (this verifier's runs at `3c31124e`); 5995 / 5995 whole tree (reused run at `386cb884`) |
| Falsifiability samples recorded | 1 of 1 walked cards (a recorded zero) |
| Branch coverage (changed files) | N/A — the one changed file, `docs/readings/gu_op02g.py`, is outside `[tool.coverage] source = ["tools", "references"]`; every published floor is met in the reused quality-gate run |
| Mutation score (changed files) | N/A — no mutation tool configured and no test assertion to mutate |
| New findings (holistic audit) | 0 |

## Completion score: 100%

Calculate: (1 * 1.0 + 0 * 0.5) / (1 - 0) * 100 = 100

---

## Card verification

| Card | Outcome | Evidence |
|------|---------|----------|
| `docs/impl-guides/operator-findings-20261126-1719-guardian-unattended-impl-guide-20261127-2148.md#IMPL-1` | verified | At `3c31124ed3486c38454079204e4e7539835b6874` (result commit `386cb884`, same tree for this path): `docs/readings/gu_op02g.py` is `100644 251b77e0e9bf1e03acfa84bf0eaa81e324d9e9da 0`, 6,623 B, SHA-256 `1e748988c6c7693bb869576ef142ddd760eb93bdc751cf543aba3b11ee6bde40`. Lead B prints `'equal': True` (base `'equal': False, 'bytes': 0`; unmodified-program control `'equal': False, 'bytes': 6603`). Lead A, under its `sandbox-exec` profile, prints the at-target dict with `'launcher': True` (base exits 2, `can't open file`); over a clean clone at `6752ce9d` it prints `'launcher': False` with every other key unchanged; `pwide6` prints `bare_allowed` 18 and `refused` 0, `pinroot6` `rule_in_root` 1, `allowed` 0 and `bare_allowed` 1. The first guide's own `OP-02g` prints `'launcher': False` here and `True` at `6752ce9d`. `OP-02`'s cell prints the G-302 deviation value and the contract lead `18 [] []`. 54 of 54 named tests pass; budgets, guardian-mode readings and the attempt-3 records hold; the change set is the one file; both whole-tree gates are reused under `gate-reuse` v3 |

## Verification chain

- Report under test: `docs/impl-guides/operator-findings-20261126-1719-guardian-unattended-impl-guide-20261127-2148-impl-report-20261127-2310.md`
- Previous verification-chain head: `none`
- New head: `docs/impl-guides/operator-findings-20261126-1719-guardian-unattended-impl-guide-20261127-2148-verify-report-20261127-2318.md`
- Attempted set: `docs/impl-guides/operator-findings-20261126-1719-guardian-unattended-impl-guide-20261127-2148.md#IMPL-1`
- Re-measured set: `docs/impl-guides/operator-findings-20261126-1719-guardian-unattended-impl-guide-20261127-2148.md#IMPL-1`
- Cumulative verified set: `docs/impl-guides/operator-findings-20261126-1719-guardian-unattended-impl-guide-20261127-2148.md#IMPL-1`

This is the guide's first verification pass. Its implementation report names `Previous verification-chain head: none` and the 1357 report as its `Verification feedback`, as a target-IV replan's first pass does. Git ancestry orders it: the guide commit `47e023ed` is an ancestor of the implementation-report commit `3c31124e`. The guide's one card is attempted, and nothing abstains.

---

## Probe results

| Probe | Card | Target | Payload (old → new) | Command | Verdict | Reddened (set difference) |
|-------|------|--------|----------------------|---------|---------|---------------------------|

## Falsifiability samples

| Card | `A` | Sampled | Mutation (old → new) | Reddened (set difference) | Restored |
|------|-----|---------|----------------------|---------------------------|----------|
| `docs/impl-guides/operator-findings-20261126-1719-guardian-unattended-impl-guide-20261127-2148.md#IMPL-1` | 0 | 0 — evidence-only card: `git diff --name-status 92835384 3c31124e` adds `docs/readings/gu_op02g.py` and this guide's implementation report, and changes no test, so no new or changed assertion exists to sample. The reader's own discrimination is measured instead by its readings: over a clean clone at `6752ce9d` and over the unmodified program its `launcher` key reads `False` | — | — | — |

## Effect readings

| Finding | Read how | Value now | Measured commit |
|---------|----------|-----------|-----------------|
| `docs/impl-guides/operator-findings-20261126-1719-guardian-unattended-impl-guide-20261126-1835-verify-report-20261127-1357.md#IV-01` | From the repository root, with `codex` on `PATH` and `TMUX`, `TMUX_PANE` and `XDG_DATA_HOME` removed from the environment: `python3 -B docs/readings/gu_op02g.py`. The observable is the whole printed dict; proxy: for `rule_in_root` alone, the pattern list of each `prefix_rule(` line cut at `pattern=[` and the next `]`, as the guide's `OP-02g` reads it, every other key an exact structural reading; negative control: the same reading at `6752ce9d9dee74aa25a9431cecff3073e722141c`, before `c4583827` → `'launcher': False` | `{'rule_files': 1, 'rule_in_root': 0, 'copy': True, 'refresh': True, 'launcher': True, 'allowed': 11, 'of': 11, 'bare_allowed': 0, 'of_bare': 23, 'refused': 18, 'of_refused': 18}` | `3c31124ed3486c38454079204e4e7539835b6874` |

---

## Per-card verification

### IMPL-1 — `docs/readings/gu_op02g.py` is the first guide's `OP-02g` with the `launcher` key expecting the spawn's `--disable hooks`, and IMPL-2 re-measures at target through it ✅

**Status:** every Definition of Done bullet holds at `3c31124e`. The committed reader is the adjudicated copy `IV-01`'s Recommendation names, and IMPL-2's `OP-02g` reaches its after-value through it while every other inherited conjunct keeps its value.

**Expected behaviour, derived first.** The source requirement is OP-02 under G-302 and G-306: one rule per toolkit root naming the installed copy with `--root`, a wrapper that runs only the contract's commands and spawns the launcher beside the copy. `IV-01`'s adjudication changes only how that is read: the `launcher` key must expect the spawn argv `tools/guardian_host.py` builds since `c4583827`. That argv is in the product: `tools/guardian_host.py` lines 149 to 151 append `"--disable", "hooks", prompt`, §4's spawn row ends `--disable hooks '{prompt}'`, and `tests/test_guardian_host.py` lines 224 to 226 expect the same. `git diff --stat a1fd207a 3c31124e` over the guardian tools, `install.sh`, the contract, `review-cycle/SKILL.md`, `tools/codex`, `tools/launch_preconditions.py`, `tools/__init__.py` and the three test modules is empty, so the product is the bytes the source measured.

**DoD checklist:**
- [x] Identity. `git ls-files -s docs/readings/gu_op02g.py` prints `100644 251b77e0e9bf1e03acfa84bf0eaa81e324d9e9da 0`; the file is 6,623 B with SHA-256 `1e748988c6c7693bb869576ef142ddd760eb93bdc751cf543aba3b11ee6bde40`, and the writer commit `300ac3b7` holds the same blob. This verifier derived the expected bytes itself from the first guide's IMPL-2 lead (6,618 B, SHA-256 `8844035a…`, split by `shlex`): `difflib` over that program plus a newline and the committed file finds one insertion, `'--disable','hooks',` before the `launcher` key's `'prompt'`, and no other difference; the inserted pair occurs once. Lead B prints `{'equal': True, 'bytes': 6623, 'sha256': '1e748988c6c7693bb869576ef142ddd760eb93bdc751cf543aba3b11ee6bde40'}`; at the wave base `92835384` it prints `{'equal': False, 'bytes': 0, 'sha256': 'e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855'}`; with the first guide's unmodified program written to the path it prints `{'equal': False, 'bytes': 6603, 'sha256': '2357d9e83106c77db4d8de6b0f163a0ecd0144ebcb964fbd4219ac761cce93cb'}`.
- [x] IMPL-2's `OP-02g` through the adopted reader. Lead A, run exactly as written (`env -u TMUX -u TMUX_PANE -u XDG_DATA_HOME TMUX_TMPDIR=/var/empty sandbox-exec -p '…' python3 -B docs/readings/gu_op02g.py`, with the gate interpreter first on `PATH`), prints `{'rule_files': 1, 'rule_in_root': 0, 'copy': True, 'refresh': True, 'launcher': True, 'allowed': 11, 'of': 11, 'bare_allowed': 0, 'of_bare': 23, 'refused': 18, 'of_refused': 18}`, exit 0. At the wave base it exits 2 with no stdout (`can't open file`). The first guide's own `OP-02g` at `3c31124e` prints the same dict with `'launcher': False`, the rejected reading.
- [x] Negative control. The result's reader, run as lead A with the working directory a clean clone at `6752ce9d9dee74aa25a9431cecff3073e722141c`, prints `{'rule_files': 1, 'rule_in_root': 0, 'copy': True, 'refresh': True, 'launcher': False, 'allowed': 11, 'of': 11, 'bare_allowed': 0, 'of_bare': 23, 'refused': 18, 'of_refused': 18}`. The first guide's own `OP-02g` there prints `'launcher': True`. The unmodified program at the path also reads `'launcher': False` at the wave base.
- [x] Controls. On `pwide6` (`915ec59286e95102a60f276851af36a4a50b9bef`) the reader prints `{'rule_files': 1, 'rule_in_root': 0, 'copy': True, 'refresh': True, 'launcher': False, 'allowed': 11, 'of': 11, 'bare_allowed': 18, 'of_bare': 23, 'refused': 0, 'of_refused': 18}`; on `pinroot6` (`990638f82eba29c628896c279dea52431ca9f269`) `{'rule_files': 1, 'rule_in_root': 1, 'copy': True, 'refresh': True, 'launcher': False, 'allowed': 0, 'of': 11, 'bare_allowed': 1, 'of_bare': 23, 'refused': 18, 'of_refused': 18}`. Both trees still read 0 status lines.
- [x] The first guide's IMPL-2 bullets 2 and 3. `OP-02`'s own Read how (the cell the first guide's IMPL-2 copies, 2,566 B) prints `{'rule_files': 1, 'allowed': 0, 'of': 9, 'unintended_allowed': 0, 'of_unintended': 10}`, the recorded G-302 deviation. IMPL-2's contract lead (the second of the first guide's three `references/guardian-mode.md` leads, in IMPL-2's section) prints `18 [] []`. Both read at `3c31124e`, whose bytes for those files equal the guide base's.
- [x] Bullets 4 to 8. All 51 tests of `GuardianHostTests` (8), `GuardianRegisterTests` (27) and `InstallContractTests` (16), enumerated by the loader and run by full name, pass: `Ran 51 tests`, `OK`. Among them `test_each_accepted_command_uses_its_exact_child_argv` (spawn row with `--disable`, `hooks` before the prompt), `test_op02g_refusals_start_no_command_or_only_read_the_thread_option`, `test_all_other_invalid_shapes_and_noncanonical_root_are_refused`, `test_set_thread_refuses_an_already_recorded_different_thread`, `test_spawn_uses_codex_beside_the_wrapper_copy` and `test_execpolicy_allows_only_the_installed_wrapper_prefix`; lead A's `allowed` 11 and `bare_allowed` 0 are `codex execpolicy check`'s decisions. `tools/guardian_host.py` is still `100755`.
- [x] Bullet 10, the budgets. The context one-liner's list form prints `[]` for `docs/readings/gu_op02g.py` and `[(37837, 'delivery')]` for `references/guardian-mode.md` (its `[0]` form `(37837, 'delivery')`, at least 24,002). `review-cycle/SKILL.md` is 47,555 B. `context_budget_rerecord.py check --root .` prints `context budget: check OK; 0 files changed`, exit 0, and `skill_payload_budget.py` exits 0.
- [x] Bullet 11, the guardian-mode package's readings, run at `3c31124e`: its IMPL-1 `OP-01` `True`, leads `47555 True False 1 True False False True` and `239991 impl-verify 264000 226163 93305 37518`; its IMPL-2 `OP-02` `True` and lead `37518 [] []`; its IMPL-3 `OP-03` `True` and lead `[] 1 []`; its IMPL-4 lead `1205 True []`. Each equals the value the card records.
- [x] Bullet 12, the production reading, from the retained attempt-3 records under `guardian-unattended-acceptance-3/`. `acceptance-log.md` is 4,982 B with SHA-256 `fe622df5290d4e11a6956cab561c3304e0a08a97a8edc1520b01752b4c3e1d87`, equal to G-339's. `copy-and-rules.txt` records the four copy files at `-r-xr-xr-x` under `~/.local/share/plumbrule/`, each `byte-equal` to attempt 3's `toolkit/tools/`, one rules file `plumbrule-guardian-423f78c7031d.rules` with one `prefix_rule` naming the copy, `--root` and attempt 3's `toolkit`, and 0 paths under the root. `execpolicy-checks.txt` records `allow` for the copy, and no match for the in-tree wrapper and for bare `tmux`. Read with `tools.codex_native.rows` from the two rollouts the log names: the cycle thread `01a21c3a-…` made 50 tool calls, 30 of them calls of the copy, and the guardian thread `01a21c3e-…` 26, 9 of them calls of the copy; neither made a `require_escalated` call or called the in-tree wrapper. This card ran no live acceptance.
- [x] The whole-tree readers of the new path pass by name at `3c31124e`: `test_nothing_in_the_repository_reads_the_timing_log_back` and `test_the_read_back_guard_still_catches_a_real_reader`.
- [x] The corpus sweep `test_no_tracked_path_component_exceeds_the_write_path_ceiling` passes by name in the whole tree at `3c31124e`; the reused staged and whole-tree gate runs include it (`tests.test_lightweight_contract` 130 `ok`).
- [x] Bullet 13. `git diff --name-status 92835384 386cb884` prints only `A docs/readings/gu_op02g.py`; `386cb884..3c31124e` adds only this guide's implementation report. No committed lifecycle artifact changed, the first guide included.
- [x] Existing tests and gates pass: 5,995 of 5,995 and 11 of 11 quality gates at the result commit, reused for this tree under `gate-reuse` v3.

**Tests:** Unit/integration ✅ 51 + 2 + 1 named tests, passing; no new test is required. E2E N/A.

**Edge cases:**
- ✅ A copy differing by any other byte reads `'equal': False`: the unmodified program, one insertion short, reads `False` at 6,603 B.
- ✅ The two tokens anywhere but before the `launcher` key's `'prompt'`: the derivation inserts at the one occurrence of the argv tail, and the committed file holds the pair once, at that place.
- ✅ A head without `c4583827` reads `'launcher': False` (`6752ce9d`), and the first guide's own `OP-02g` reads `True` there.
- ✅ No process under lead A wrote below `/Users/botmateusz`, and no tmux reached the host server: its pid read 16392 before and after every run.
- ✅ The 2335 `IV-01` is carded nowhere and blocks nothing: the guard does not list it as open.

**Architecture:** ✅ the file sits beside the four adjudicated readers in `docs/readings/` (G-316), and nothing imports it.

**Notes:** under `references/measurement-corrections.md` this card's own verification makes the correction independently verified. `docs/readings/gu_op02g.py` is now the adopted reading of IMPL-2's `OP-02g`. It takes precedence over the rejected instruction and never over the requirement. The first guide and its command stay immutable.

---

## Holistic audit

### Consistency across cards — ✅
One card. The reader, the wrapper's spawn branch, §4's spawn row and `tests/test_guardian_host.py` now name the same argv, `--disable hooks` before the prompt. The bare in-tree spawn in the reader's must-not-admit list keeps its argv without the two tokens, as the card requires.

### Regressions — ✅
The reused whole-tree run reads `Ran 5995 tests in 184.0s across 122 modules (0 failed)`, and the quality gates read `QUALITY GATES OK`, at `386cb884`. `gate-reuse` v3 admits both for `3c31124e`, whose only further path is the receipted implementation report. The round changes no product, test or tool byte, so no card an earlier report verified can regress through it. The first guide's IMPL-1 to IMPL-3 keep their last outcomes; their Scope files are byte-unchanged since the 1357 head's commit `a1fd207a`.

### Missed aspects — ✅
The source has one finding, `IV-01`, and IMPL-1 covers it. The guide names the rest for Mateusz and does not block on them:
- BC-2's `OP-02g` reading for Business-verify;
- BC-6's count against G-351 to G-355;
- the three contract residuals: `PATH` resolution, a rule naming the copy's path and not its bytes, and owner-writable directories around the 0555 copy.

The implementation report's deviation 4 says the full-gate record carries no `ASYSTENT_REPRO_ROOT`. The gate code at `3c31124e` does not read that variable, and the reuse comparison names no mismatch, so the instruction is stale and the run is not short.

### Implementation cleanliness — ✅
No debug code, TODO, comment or docstring: the new file is one line of code with no comment line. The writer's tag `impl-save/c30-gu-iv-w1-A-300ac3b7fe44` pins its card commit.

### Quality metrics — ✅
Coverage does not reach the changed file (`source = ["tools", "references"]`). Every published floor is met in the reused gate: `references/finding_guard.py` 94%, `tools/*` 88%, `references/scratch_workspace.py` 88%, `references/review-cycle-phase-contract.py` 89% and `references/learning_report_guard.py` 98%. No mutation tool is configured, and the card adds no assertion.

### Security & performance of new code — ✅
The reader runs no command on the host beyond `git clone --shared` into a temporary folder, the clone's `install.sh` with `HOME` and `XDG_CONFIG_HOME` inside it, `codex execpolicy check` with `CODEX_HOME` inside it, and the installed copy with recording stubs first on `PATH`. Under lead A it cannot write below `/Users/botmateusz`. It ends with `shutil.rmtree` of its temporary folder, and each run took about 3 to 4 s.

---

## Findings (sorted by severity)

None. This pass emits no new target `IV-nn`. The source's `IV-01` closes with IMPL-1's verification. The 2335 `IV-01` the source carried is closed `landed` by G-347, so no earlier IV is carried.

## Expected effects

None — no `IV-nn` is emitted.

## Diff review evidence

```json
{"comment_decisions":[],"judgments":[{"decision":"pass","evidence":"This verifier derived the expected bytes before reading the delivered file: the first guide's IMPL-2 lead command (SHA-256 8844035a...) split by shlex, with '--disable','hooks', inserted once before the launcher key's 'prompt', plus a final newline. difflib over that program and the committed file shows exactly one insertion and nothing else. The expected behaviour comes from the product, not the reader: tools/guardian_host.py lines 149-151 build '--disable', 'hooks', prompt, and references/guardian-mode.md section 4's spawn row states the same. The reading discriminates the commit that moved the argv: launcher True at 3c31124e, False with the same reader over a clean clone at 6752ce9d, and the first guide's own OP-02g reads the reverse at both.","rule":"Think Before Coding","subject":"docs/readings/gu_op02g.py, read against IV-01's Recommendation, G-327, G-330 and IMPL-2's unchanged OP-02 requirement before the reader's own output"},{"decision":"pass","evidence":"One line of Python, 6,623 B, mode 100644, no docstring, comment, shebang, function or dependency: 6,602 characters of the first guide's program plus the 20-character insertion and one newline. Nothing under tests, tools, references or .plumbrule names it. review-evidence metrics read code_lines 1 and comment_lines 0.","rule":"Simplicity First","subject":"docs/readings/gu_op02g.py, the one new file"},{"decision":"pass","evidence":"git diff --name-status 92835384 386cb884 prints only A docs/readings/gu_op02g.py; 386cb884..3c31124e adds only this guide's implementation report. git diff --stat a1fd207a 3c31124e over tools/guardian_host.py, tools/guardian_register.py, install.sh, references/guardian-mode.md, review-cycle/SKILL.md, tools/codex, tools/launch_preconditions.py, tools/__init__.py and the three guardian test modules is empty, so the product bytes the source measured are unchanged. The writer commit 300ac3b7 and the result commit share tree 99ea058d.","rule":"Surgical Changes","subject":"the changed-path union 92835384..3c31124e against IMPL-1's Scope (New files: docs/readings/gu_op02g.py)"},{"decision":"pass","evidence":"This verifier ran every reader under lead A's sandbox-exec profile with TMUX, TMUX_PANE and XDG_DATA_HOME removed and TMUX_TMPDIR=/var/empty, and lead B as written: lead A prints the at-target dict with launcher True (base exits 2), lead B prints equal True 6623 1e748988..., its unmodified-program control equal False 6603, the 6752ce9d control launcher False with every other key unchanged, pwide6 bare_allowed 18 refused 0, pinroot6 rule_in_root 1 allowed 0 bare_allowed 1, OP-02's cell the G-302 deviation value and the contract lead 18 [] []. The 51 guardian tests, the two TimingLogTests and the path-ceiling test pass by full name, and the whole-tree and quality gates at 386cb884 are reused under gate-reuse v3 for this tree.","rule":"Goal-Driven Execution","subject":"docs/readings/gu_op02g.py: IMPL-1's leads, controls and inherited IMPL-2 readings at 3c31124e"}],"measurement":{"base":"9283538427c54dbe64b4d185653db8b5a5a27101","changed_paths":[{"base":null,"head":{"blob_oid":"251b77e0e9bf1e03acfa84bf0eaa81e324d9e9da","bytes":6623,"sha256":"1e748988c6c7693bb869576ef142ddd760eb93bdc751cf543aba3b11ee6bde40"},"old_path":null,"path":"docs/readings/gu_op02g.py","status":"A"}],"changed_source":[{"head":{"blob_oid":"251b77e0e9bf1e03acfa84bf0eaa81e324d9e9da","bytes":6623,"sha256":"1e748988c6c7693bb869576ef142ddd760eb93bdc751cf543aba3b11ee6bde40"},"metrics":{"code_lines":1,"comment_lines":0,"comment_to_code":"0/1","longest_comment_block":{"end":null,"lines":0,"start":null},"parser":"python-tokenize"},"path":"docs/readings/gu_op02g.py","status":"A"}],"head":"386cb8842b91cdea704cf948f6f2f7361cc2657d","repository_distribution":{"longest_comment_block":{"count":197,"max":142,"median":"3/1","p90":17},"ratio":{"count":197,"max":"170/161","median":"19/1426","p90":"1/13"}},"schema":"review-diff-measurement-v1"},"schema":"review-evidence-v1"}
```

## Recommendation

**Probe results:** no managed probe was owed: `A = 0`, and the reader's discrimination is measured by its readings.

**Card outcomes:** `verified`: IMPL-1.

**Formally open:** nothing of this guide's lineage once this report is committed. `…-verify-report-20261127-1357.md#IV-01` closes with IMPL-1's verification. The first guide's IMPL-1 to IMPL-3 stay cumulatively verified, and IMPL-2's correction is now this card's independently verified reader.

**Product effects confirmed independently at `3c31124ed3486c38454079204e4e7539835b6874`:** IMPL-2's `OP-02g` reads its full after-value through the adopted reader. The wrapper spawns the launcher beside the copy with `-c` the root and `--disable hooks`. Codex's evaluator admits only the copy's calls for the root, and the wrapper refuses all eighteen shapes.

- ✅ **Implementation complete** — cumulative closure covers this guide's one card, no target IV of it is open, and all global checks are green. The parent cycle's closing outcome for `docs/audits/operator-findings-20261126-1719-guardian-unattended.md` follows, with `OP-02g` read through `docs/readings/gu_op02g.py` as lead A runs it.

## Handoff
- Source: `docs/impl-guides/operator-findings-20261126-1719-guardian-unattended-impl-guide-20261127-2148.md`, `docs/impl-guides/operator-findings-20261126-1719-guardian-unattended-impl-guide-20261127-2148-impl-report-20261127-2310.md`, `none`
- Scope: `docs/impl-guides/operator-findings-20261126-1719-guardian-unattended-impl-guide-20261127-2148.md#IMPL-1`
- State: `verified`
- Evidence: `3c31124ed3486c38454079204e4e7539835b6874` and `env -u TMUX -u TMUX_PANE -u XDG_DATA_HOME TMUX_TMPDIR=/var/empty sandbox-exec -p '(version 1)(allow default)(deny file-write* (subpath "/Users/botmateusz"))' python3 -B docs/readings/gu_op02g.py` (`'launcher': True`, every key at target), with `python3 tools/concurrent_test_run.py` (`Ran 5995 tests in 184.0s across 122 modules (0 failed)`) reused from `386cb884` under gate-reuse v3
- Next: `none`
