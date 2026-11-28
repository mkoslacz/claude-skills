# Pragmatic Review — v125

## Review moment
- **Date:** 2026-11-28 19:25:58
- **Branch:** claude/delivery-overhead-cuts-20261013
- **Commit:** 14cd5cddf0b2e20c9b5eb2290b49577efcce09be — docs: O(4) of the conventions and PR export cycle — closing outcome recorded (OP-01..OP-03 achieved, no EFF)
- **Scope:** why a Claude Code `review-cycle` run whose writers, signer and verifier were launched through the plain Agent tool is refused only after implementation, and what the consumer's run surfaced along the way.
  - **Subject.** The consumer session `abdiag-restart-phase` reported it. The report was treated as data and reproduced here on synthetic fixtures.
    - The run was `direct-change` on Claude Code (Opus 5.5). `ledger-init` admitted delivery round 1 of 5 for IMPL-1..IMPL-5. Two writers ran under the Agent tool (Sonnet 5.5, effort high), not under `wave_driver.py prepare` and its `launch.workflow.js`. All five cards were implemented and the suite was green.
    - Blocker 1: the staged-role gate refused the implementation report with `REPORT_UNSIGNED_DRAFT: no recorded final signer`.
    - Blocker 2: `/impl-verify` ran in a fresh Agent (opus, high). `protected_runtime_record.py --preflight` returned `pre-admission-blocked-v1` with `missing_admission_coordinate: accepted_model` and `receipt_producing_launch_call: Agent(prompt)`, so every card was `not checked`.
    - Friction: the ledger-init facts JSON's card refs, the backticked Goal `**Source reports:**`, markdown-it-py and PyYAML.
    - During the review the coordinator reported that the consumer's HEAD moved twice: first to `ff0b7b1` (`38d25d5`: `scripts/readout.py`, `scripts/test_readout.py`; `ff0b7b1`: `CLAUDE.md`, `references/`, `state/_template.yaml`), then to `34032db` (`910ff4f`, `34032db`). These are code-only commits from operator-approved cold reviews. Nothing is pushed, and a third cold review is running. Route (d) is therefore written against the consumer's HEAD at the time of the re-run.
  - **Consumer evidence read (read-only).** The worktree `/Users/botmateusz/workspaces/claude/ab-test-diagnosis-worktrees/restart-phase-read` at `416ed94`:
    - `docs/cycle-state/evidence/round-1/unsigned-impl-report-draft.md`, `blocked-verify-attempt.md`, `workstream-A-report.md` and `workstream-B-report.md`;
    - `docs/cycle-state/review-cycle-direct-change-20261128-1825-ledger-20261128-1831.md`;
    - the guide, Goal and cycle plan those files cite;
    - `git log --oneline -12`, for the short commit IDs.
    Nothing was written, staged, committed or run there. `/Users/botmateusz/workspaces/szallas-apps-master` was not opened.
  - **Toolkit text read:**
    - `start-impl/SKILL.md` (`## Delegated execution`, `**Delivery-round boundary.**`, `## BEFORE YOU START`, `### How to launch a guide execution wave`);
    - `review-cycle/SKILL.md` (`### delivery`, `## Which tool performs each step of a round`);
    - `impl-verify/SKILL.md` `## FRESH SESSION REQUIREMENT`;
    - `references/runtime-execution.md` (Step 1, the runtime record map, `### Claude Workflow delegated pipeline`);
    - `references/implementation-report-authorship.md`, `references/package-intake.md`, `references/goal-loop.md`, `references/inline-repair.md`.
  - **Code read:**
    - `tools/implementation_authorship.py` (`errors`, `record_author`, `_validate_author`);
    - `tools/protected_runtime_record.py` (`preflight_launch`, `_NativeRecordAdapter`, `ClaudeNativeRecordAdapter`, `produce_record`);
    - `tools/wave_driver.py` (`render_launch_script`, `retain_workflow_records`, `no_writer_commit`, `workflow_agent_launch_call`, `prepare`'s budget admission);
    - `tools/report_kit.py`;
    - `tools/round_close.py` (`ledger_init`, `package_surfaces`, `_package_bootstrap`, `resume_machine`, `render_progress`);
    - `tools/round_evidence.py` (`_capture_unadmitted`, `_unadmitted_writer_act`, the collect ownership loop);
    - `tools/outcome_measurement_recovery.py`;
    - `references/review-cycle-phase-contract.py` `begin_implementation_attempt`.
  - **History read:**
    - `git log -S'carrying no effort parameter'` gives `cb7157e1` (2026-08-04, IMPL-5). That commit guards that the launch-call enumeration exists, and it pins the then-measured "`Agent` … **no** `effort`" claim (`docs/audits/operator-findings-20260803-1440.md#OP-02`).
    - `git log -S'_capture_unadmitted'` gives `a3f5eb3a`, whose source is `docs/audits/operator-findings-20261103-1143-unadmitted-writer-recovery.md`.
    - v49–v124 were searched for `bare \`Agent\``, `Agent tool`, `Agent(prompt)`, `**no** \`effort\``, `Source reports`, `target cards differ`, `BACKTICKED.findall` and `For Claude Workflow`.
      - v104 hit: it covered the verifier half of Blocker 2 only, judged it by design, and led to `impl-verify/SKILL.md:49` (G-276).
      - v94 hit, but on a verification report's Source reports tuple, which is a different reader.
      - Nothing duplicates CR-01..CR-03.
  - **Where readings ran.**
    - Every reading ran in a fresh `git clone --shared` checkout under `…/c30-next-20261116/v125/`, each detached at the reviewed commit:
      - `clone-f0` is pristine;
      - `clone-p0` applies one patch at a time;
      - `clone` holds all three patches.
    - Each run went through `run.sh`: it sources `env.sh`, unsets `TMUX` and `TMUX_PANE`, sets `PLUMBRULE_HOST_GATE_LOCK` to the private lock, and uses a fresh `TMPDIR`.
    - The fixtures are synthetic: the shipped `LedgerInitTests`, `NativeRecordRetentionTests` and `DeliveryFlowE2ETests`, plus probe-local transcripts.
    - Two key-name readings (no content) were taken of this host's own Claude Code transcripts for this toolkit session, to measure what a current Agent-tool transcript carries.
    - Every command and its output is in `test.log`.
    - No content read during this review addressed the reviewer.
- **Reviewer:** Claude (pragmatic-review skill)
- **Toolkit version:** 16.12.35

## Summary

**The toolkit binds route, but its Claude Code launch contract still sells a choice of call.** Every record a cycle reads is produced only by a Workflow run of a generated script:
- writers come from `wave_driver.py prepare`'s `launch.workflow.js`, which `close-round` retains through the Workflow journal;
- the signer comes from `report-kit`'s `signer.workflow.js`;
- the verifier comes from `launch-verify`'s `workflow-agent` inventory.

But `references/runtime-execution.md` Step 1 frames `Agent` against `Workflow` as a capability choice, and its only argument against `Agent` is "**no** `effort`". That claim is now false: this session's Agent tool takes `effort`, and its 2.1.332 transcript records top-level `effort` on every assistant record. `start-impl` then says "For Claude Workflow, render with … prepare", which reads as a condition, not a rule. So a session that chose `Agent` with an explicit model and effort followed the text and lost the round.

No toolkit process runs between `begin_implementation_attempt` and an Agent-tool launch. That makes the instruction the only pre-writer lever.
- **CR-01** replaces those two passages byte-for-byte (0 net bytes in two mandatory-path files, so there is no context re-record). It retires the refuted test marker and pins the claim with one behavioural test.
- **CR-02** collapses four copies of the Goal `Source reports` reader into one that takes the template's own bare form.
- **CR-03** makes the target-cards refusal name both sides, as its sibling already does.

The consumer's round 1 finishes through the existing, discouraged, operator-gated `capture --unadmitted` route. That route spends no round. Measured on a synthetic copy of the consumer's moved history, it reaches an admitted verifier launch whatever HEAD the cold reviews leave.

## Findings

| ID | Area | Severity | Location | Price | Breaks if removed | Recorded justification | Proposed subtraction |
|----|------|----------|----------|-------|-------------------|------------------------|----------------------|
| CR-01 | 8 | ⚠️ med. | `references/runtime-execution.md` Step 1, the Claude Code bullet ("`Agent` — per-agent `model` and workspace isolation, **no** `effort` — and `Workflow` …"); `start-impl/SKILL.md` `### How to launch a guide execution wave` ("For Claude Workflow, render with `…wave_driver.py prepare <guide> <N> <SHA>`. It writes each agent's brief and launch input; the host harness launches."). Test homes: `tests/test_runtime_execution_contract.py` `RuntimeExecutionContractTests.test_step_one_detects_a_tier_lever_per_launch_call`, `tests/test_wave_driver.py` `NativeRecordRetentionTests` | **Paid now by a running cycle.** At the consumer, round 1 (5 cards, two writers) is implemented and cannot be signed or verified. The reproductions are in `test.log` §1 and §2. An unsigned single-author report reads `['REPORT_UNSIGNED_DRAFT: no recorded final signer']`. `--preflight` on the consumer's call reads `{"handoff":{…"missing_admission_coordinate":"accepted_model","receipt_producing_launch_call":"Agent(prompt)","schema":"pre-admission-blocked-v1"…},"status":"blocked"}`. With explicit model and effort but no enumeration it reads the same coordinate with `CLAUDE_MODEL_EVIDENCE_REQUIRED`. Even with both fixed, the verifier's `produce_record` needs writer terminal rows. Those come only from `close-round`'s retained Workflow records (`retain_workflow_records` reads `journal.jsonl`), or from the last-resort `capture --unadmitted`. The writer half is the one that cannot be substituted. Recurrence: `docs/audits/operator-findings-20261103-1143-unadmitted-writer-recovery.md` E-04 (plain `codex exec` writers), v104 (bare `Agent` verifier), and this run. The stale half is measured: this session's Agent schema enumerates `effort` (`low`..`max`), and a 2.1.332 Agent-tool transcript carries top-level `effort: "high"` on 50 of 50 assistant records | **Nothing a reader relies on.** Both edits are byte-neutral: `references/runtime-execution.md` stays at 86,583 B and `start-impl/SKILL.md` at 47,549 B. `context_budget_rerecord.py check` reads "check OK; 0 files changed" and `skill_payload_budget.py` exits 0. The two-call enumeration that `cb7157e1` guards stays (`LAUNCH_CALL_NAME` still finds `Agent` and `Workflow`). Only its `NO_EFFORT_MARKER` assertion goes, because the claim it pinned is refuted. The test's own comment says it "pins the currently-shipped, currently-measured claim … not a permanent property". The marker becomes an absence assertion plus the route sentence. Every route, reader and refusal is unchanged | **For the enumeration:** `cb7157e1` (IMPL-5), kept. **For "Agent has no effort":** `operator-findings-20260803-1440.md#OP-02`, measured 2026-08 and refuted on 2026-11-28 (above). **For leaving the call a free choice on the cycle route:** none. `docs/impl-guides/merged-review-v5-impl-guide-20260901-1818-impl-report-20260904-0445.md` records the toolkit's own orchestrator choosing Workflow "because it is the only call … that records a per-agent `model` in a durable native record", and no skill text carries that reason | **Replace two conditional passages with the rule the readers already enforce** (0 net bytes each). Step 1: "`Agent` — per-agent `model`, `effort` and isolation — and `Workflow` — per-agent `model` and `effort`, needing multi-agent opt-in. A cycle launches writers, signer, and verifier only as Workflow runs of the scripts `wave_driver.py` and `report-kit` write." `start-impl`: "On Claude Code, render with `…prepare <guide> <N> <SHA>` and run its script with Workflow; `close-round` retains no bare `Agent` writer." Test changes: `RETIRED_NO_EFFORT_MARKER` is asserted absent, `CYCLE_LAUNCH_ROUTE` is asserted present, and a new behavioural pin `test_a_bare_agent_tool_transcript_is_no_workflow_writer_record` is added. `fix-CR-01.patch` numstat: `5 4` runtime-execution.md; `2 2` start-impl/SKILL.md; `9 6` test_runtime_execution_contract.py; `49 0` test_wave_driver.py. **Inline fit: no.** The subject is no running cycle's `IV`/`EFF`, and the bound reads "it changes more than one file plus one added-only test file" |
| CR-02 | 6 | 💡 low | `tools/round_close.py` `package_surfaces`, `resume_machine` and `render_progress`, each `BACKTICKED.findall(_field(goal, "Source reports"))`; `tools/outcome_measurement_recovery.py` `_source_subject_uncached`, its own backticked-then-comma fallback. Test home: `tests/test_round_close.py` `LedgerInitTests` | **Paid per new consumer package.** `references/goal-loop.md` writes `**Source reports:** {ordered exact root paths copied from the first guide}`. The guide header template (`impl-guide/SKILL.md:402`, `**Source:** {exact predecessor path or paths}`) is bare, and the consumer's guide is bare. Copied as told, the Goal is refused at `ledger-init` with `round close blocked: package: ordered source roots differ from Goal`, which names neither side (`test.log` §4, F4). The consumer found the backtick rule by trial and error. All 55 committed Goal docs here are backticked, so this repository never hits it | **Nothing.** Every backticked Goal reads as before, because backticks still win whenever present. The four call sites keep their own comparisons and messages. Recovery keeps `len(outcomes) == len(roots)` and the canonical-root check. The targeted modules pass (`test.log` §9) | **None for the stricter grammar.** Three readers in `round_close.py` hand-copied `BACKTICKED.findall`. The one in recovery (`162b0120`) already accepts both forms. `git log -S'ordered source roots differ from Goal'` names no failure the bare form caused | **One helper, `round_close.goal_source_roots(value)`:** backticked paths, else comma-separated bare paths. It is used at all four sites, and recovery's own 6-line copy is deleted. `fix-CR-02.patch` numstat: `14 4` round_close.py; `1 6` outcome_measurement_recovery.py; `33 0` test_round_close.py (one new test). **Inline fit: no** ("it changes more than one file plus one added-only test file") |
| CR-03 | 6 | 💡 low | `tools/round_close.py` `package_surfaces`, `raise RoundCloseError("package: target cards differ from current guide")`. Test home: `tests/test_round_close.py` `LedgerInitTests` | **Paid per new consumer package.** The facts JSON is hand-written, and no reference lists its keys. `package-intake.md` states only the `target_findings`/`target_open_refs` rule. A bare `IMPL-1` in `target_cards` reads `package: target cards differ from current guide`, which names nothing. Its sibling, which OP-31 (`operator-findings-20261009-1122-toolkit-defect-repair.md`) repaired, reads `… only in facts ['OP-01'], only in cards ['docs/audits/…#OP-01']`. That is the line that would have taught the consumer the `guide#IMPL-n` form (`test.log` §4, F1, F3). A bare `attempted_cards` entry already names itself (`'IMPL-1' is not one exact Markdown identity`) | **Nothing.** It is the same comparison, and only the message gains both differences, in the sibling's shape. No test pinned the old text (`grep` returns 0) | **None.** OP-31 fixed only the findings message. The cards message predates it | **Make the one refusal name what it compares**, in the sibling's exact form. `fix-CR-03.patch` numstat: `8 4` round_close.py; `20 0` test_round_close.py (one new test). **Inline fit: no** ("it changes tools/round_close.py by more than 3 added or removed lines") |

## Expected effects

| Finding | Observable | Read how | Value at emission |
|---|---|---|---|
| `docs/audits/pragmatic-review-report-v125.md#CR-01` | whether Step 1 drops the refuted "**no** `effort`" claim and names the cycle's Workflow-only launch route, and whether a bare Agent-tool writer transcript, launched with the generated prompt verbatim, is refused by `close-round`'s retention | From the repository root run `python3 -m unittest tests.test_runtime_execution_contract.RuntimeExecutionContractTests.test_step_one_detects_a_tier_lever_per_launch_call tests.test_wave_driver.NativeRecordRetentionTests.test_a_bare_agent_tool_transcript_is_no_workflow_writer_record`. This is an exact structural reading: unittest's own result line | `FAILED (errors=1)`, "Ran 2 tests", at `14cd5cdd` (the new test is absent). With the test hunks alone it is `FAILED (failures=1)`: "Regex matched: '**no** `effort`'". With `fix-CR-01.patch` it is `OK` |
| `docs/audits/pragmatic-review-report-v125.md#CR-02` | whether `ledger-init` opens a ledger for a Goal whose `**Source reports:**` is in the template's bare form, and what the shared helper returns for both spellings | `python3 -m unittest tests.test_round_close.LedgerInitTests.test_a_goal_whose_source_reports_are_bare_paths_opens_its_ledger`. This is an exact structural reading: unittest's result line over `assertEqual` on the exit code, the staged paths and the helper's tuples | `FAILED (errors=1)` at `14cd5cdd`. With the test hunk alone it is `FAILED (failures=1)`, with `(1, 'round close blocked: package: ordered source roots differ from Goal\n')`. With `fix-CR-02.patch` it is `OK` |
| `docs/audits/pragmatic-review-report-v125.md#CR-03` | the exact `ledger-init` refusal for a bare `IMPL-1` in `target_cards` | `python3 -m unittest tests.test_round_close.LedgerInitTests.test_a_target_card_that_is_not_a_guide_card_is_refused_by_name`. This is an exact structural reading: `assertEqual` on the whole stderr line | `FAILED (errors=1)` at `14cd5cdd`. With the test hunk alone it is `FAILED (failures=1)`, with stderr `round close blocked: package: target cards differ from current guide`. With `fix-CR-03.patch` it is `OK` |

## Questions answered

1. **(a) The supported route, and what reads what.**

   | Role | Launch the toolkit generates | Reader of the native record | Can a plain Agent-tool `subagents/agent-<id>.jsonl` qualify? |
   |---|---|---|---|
   | writers | `wave_driver.py prepare` writes `launch.workflow.js` (`render_launch_script`: `agent(entry.prompt, {label, model, effort, cwd})`) | `wave_driver.py close-round --workflow-dir` → `retain_workflow_records`, which binds each transcript by its first user record carrying the generated prompt and needs the Workflow `journal.jsonl` `result` events. Then `round_evidence.py collect` → `worker_terminal_record` receipts | **No.** A synthetic Agent-tool directory, with the generated prompt verbatim, explicit model and effort, and a meta sidecar, is refused `WAVE_DRIVER_RETAIN: unreadable …/journal.jsonl` and nothing is retained (the new pin). Mutation M1 tolerates a missing journal and the same transcripts are then retained. So the journal is the only barrier, and it is structural: Agent writes none. Its sidecar records `launchedWithDefaults`/`modelNotNamed`, which no reader consults. The only lawful substitute is `capture --unadmitted` (Q4) |
   | signer | `round_close.py report-kit` writes `signer-run/signer.workflow.js`; `report-route` resolves the pair | `round_close.py report-author --native` → `record_author` → `read_launch_coordinates` → `ClaudeNativeRecordAdapter._launch`: `message.model`, top-level `effort`, `runId`/`agentId`/`sessionId`, and the issuing record's `timestamp` | **Yes, today, by coordinates alone.** An Agent-tool-shaped transcript at the resolved pair (`claude-sonnet-5-5`/`high`) is `ADMITTED`. It is admitted with the sidecar's `launchedWithDefaults` true or false (`test.log` §3). The reader cannot tell an explicit selector from an inherited one, so this is not a safe route to recommend (see the dropped additions). The consumer's Blocker 1 was not this: its main session wrote the report and no signer was launched |
   | verifier | `wave_driver.py launch-verify` writes the protected inventory with the selected `workflow-agent` call (`agent(prompt, {label, phase, model, effort})`, explicit `parameters`, `proves`, `model_evidence`) | `protected_runtime_record.py --preflight` over that inventory, then `produce_record` with `admitted-state`: the same Claude adapter for the verifier's own record, plus writer rows from collected receipts | Coordinate-wise its transcript would read, but admission needs the writers' receipts, so Blocker 2 cannot be fixed without the writer half. A hand-named `Agent(prompt)` inventory is `blocked` on `accepted_model` (v104, by design) |

   **Is "use the generated Workflow scripts" stated on the Claude Code path?** Partly, and every statement is conditional or off-path:
   - `start-impl/SKILL.md:227` says "For Claude Workflow, render with … prepare". It is a condition on having chosen Workflow, and `:228` says "the host harness launches".
   - `references/runtime-execution.md:665-668` says "Every script `wave_driver.py prepare` generates … is launched with Workflow args". It sits under `### Claude Workflow delegated pipeline`, which `start-impl` sends a reader to only "For Codex delegation".
   - `references/runtime-execution.md:741-744` (Step 1) presents `Agent` and `Workflow` as a choice whose only cost is "**no** `effort`".
   - `impl-verify/SKILL.md:49` says "`wave_driver.py launch-verify` assembles it; bare `Agent(prompt)` lacks explicit `model`/`effort`". This implies an Agent call with both would do.
   - `review-cycle/SKILL.md:421` lists "render briefs; reserve cost | … `wave_driver.py prepare`", a row in a tool table with no rule.
   - `references/implementation-report-authorship.md:28-34` names `report-kit`'s route-bound script. It is an on-demand file.

   No sentence reached on this path says that a cycle's writers must run as a Workflow run of the generated script. CR-01 adds exactly that rule, by replacing the two passages that implied the opposite.
2. **(b) Where it can refuse.**
   - **`ledger-init`** is runtime-neutral by design. It reads facts, the package and Git, and it runs once per cycle, Codex cycles included. It has no runtime input. A check there would refuse nothing a later Agent launch does.
   - **`begin_implementation_attempt`** (`review-cycle-phase-contract.py:5065`) takes `guide`, `attempted_cards`, `changed_declared_scope`, `measurement_corrections` and `parked_cards`. It is an in-memory oracle with no launch input. A refusal there would need a new launch-route input, and the session could still launch `Agent` afterwards.
   - **`start-impl`** has no "Step 0". The earliest step is `## BEFORE YOU START` item 6 ("Run and print `begin_implementation_attempt` … before any agent launch"), and then `### How to launch`. Both are text. Today they carry the conditional "For Claude Workflow" and no refusal.
   - So no toolkit process runs between admission and an Agent-tool launch. On the Workflow route, `prepare` is the pre-writer process: it reserves the budget (`inner_redispatch.admit`) and refuses on stale model evidence and many other things. Making `prepare` unconditional on Claude Code is what turns this run's failure into a stop before any writer.

   | Option | Price | Keeps / breaks | Verdict |
   |---|---|---|---|
   | C0: do nothing | 0 bytes. Each occurrence costs one implemented round that cannot be signed or verified. Recovery then needs one operator decision, two unadmitted captures, one integration capture, and five permanent `tier unknown; model unknown; effort unknown; cost unknown` lines (Q4). Three recurrences so far (E-04 of 2026-11-03, v104, this run). The stale "no effort" claim actively invites the choice | keeps a false sentence on a mandatory path | refused |
   | **C1 = CR-01**: replace the Step 1 bullet and the `start-impl` sentence with the route rule | 0 net bytes in two mandatory-path files (no context re-record, as measured), tests +58/−6 | every reader and refusal unchanged; the enumeration guard kept | proposed |
   | C2: a launch-route check at `ledger-init` | about +10 lines plus a new runtime input on a runtime-neutral command | refuses Codex packages or needs an exemption; still no guard against a later Agent launch | rejected |
   | C3: `replay`/admission JSON names the next command (`wave_driver.py prepare <guide> 1 <HEAD>`) | about +5 lines of output | advisory only; an addition this lens does not make; CR-01's text already says it | rejected |
   | C4: `round_close.py draft`/`report-kit` refuses a report with no `prepare` run for its guide | about +15 lines | fires after implementation, the same moment as today's `REPORT_UNSIGNED_DRAFT`, so it moves nothing before the writers | rejected |
   | C5: make Agent-tool writers retainable (bind by prompt without a journal) | a new reader, more than 40 lines | an Agent transcript cannot show that its selectors were explicit (`launchedWithDefaults`), so it weakens the guarantee `prepare` gives | rejected |
3. **(c) The friction items** (`test.log` §4, §5):

   | Item | Measured reading | Kind | Finding |
   |---|---|---|---|
   | facts JSON card refs | a bare `IMPL-1` in `target_cards` → "package: target cards differ from current guide" (names nothing); bare `attempted_cards` → "'IMPL-1' is not one exact Markdown identity"; bare `target_findings` → names both sides (OP-31) | a real message defect, plus a documentation gap. The full key list is in no reference, and `package-intake.md` is on no context-budget path | CR-03 (the message). Documenting the keys is an addition and was dropped |
   | Goal `Source reports` backticks | template-form Goal → "package: ordered source roots differ from Goal"; with CR-02 → exit 0, ledger opened | a real defect: the template and the reader disagree, and four reader copies exist | CR-02 |
   | markdown-it-py | `python3 -S references/finding_guard.py open` → "finding guard: markdown-it-py is required … Install it with: python3 -m pip install markdown-it-py"; `install.sh:132-137` warns at install; `README.md:120`; `pyproject.toml:27` | documented, and the refusal names the fix | none |
   | PyYAML | `git grep` for a yaml import finds only `brain-memory/setup/session_quality.py` and its two tests; 11 delivery-path tools plus `finding_guard` import with `yaml` blocked | not a toolkit delivery dependency. The consumer's own `state/*.yaml` template parse is its project's | none |
4. **(d) Finishing the consumer's round 1 without fabricating a record.** Measured on a synthetic copy of the consumer's first-parent topology (round base, A, B, CLAUDE.md, two evidence commits, B again, then A and CLAUDE.md together), over the shipped `DeliveryFlowE2ETests` fixture with both agents in wave 1 (`probes/route_d_probe.py`, `test.log` §6):
   - **(i) Re-run through `prepare` over the same bytes.** At a base that already carries the code, the writers produce nothing. `no_writer_commit` then ends the wave `wave 1: blocked — no writer commit`, with "no gate, report or verification" (`NoWriterCommitTests` and `CloseRoundTests`, OK). At the guide's old base the writers re-implement, which is two more writer sessions plus the cold-review fixes again. Rejected.
   - **(ii) The documented operator act, `round_evidence.py capture --unadmitted <register>#<row>`** (`references/implementation-report-authorship.md`; source `operator-findings-20261103-1143-unadmitted-writer-recovery.md` B-01..B-14). Every variant reached `launch-verify` `status ok`:
     - R1: acts name each agent's first interval;
     - R2: two acts per agent;
     - R3: a re-cut of the commits;
     - **R4: each act names only its agent's card commit, and everything after it, up to the HEAD of the re-run, goes under one integration capture.**

     R4 is HEAD-independent. The cold-review commits are product bytes inside the agent lines' files, so the integration owner carries them. `CLAUDE.md` is declared through `--integration-path`/`--integration-repair`. The verifier re-measures every card at that HEAD, so it covers them.

     Negative control R5 (no act, everything under the integration owner): `collect` refuses with "captures do not cover the card subset exactly once".

     It spends no round. `test_an_unadmitted_recovery_spends_no_delivery_round_and_closes_verified` and `test_an_unadmitted_writer_recovery_reaches_an_admitted_verifier_launch` pass. The ledger's admitted attempt (round 1 of 5) is still pending, because the two evidence files are not lifecycle reports.
   - **(iii) A new attempt after a recorded abandonment.** The lifecycle has no abandonment primitive: `git grep -i abandon` over `tools/` and `references/` finds none outside conversion-review text. It would also need reverting the product commits and paying both writers again. Rejected.

   **Recommended: R4, with these commands.**

   **Before you start.** Wait until the third cold review has landed. Then HEAD must not move between step 3 and `launch-verify`. A later product commit means re-running steps 3–4 before the report.

   ```sh
   cd /Users/botmateusz/workspaces/claude/ab-test-diagnosis-worktrees/restart-phase-read   # clean tree
   T=<resolved-toolkit>
   G=docs/plumbrule/impl-guides/restart-phase-read-impl-guide-20261128-1827.md
   BASE=$(git log --diff-filter=A --format=%H -- "$G" | tail -1)   # round base: the commit that added the guide
   A=$(git rev-parse 016c11d); B=$(git rev-parse 4ce6802)           # the two Agent-tool writers' card commits
   ```

   1. **Operator act.** Mateusz approves and commits one register row per agent. The `Cards` cell takes bare IDs equal to that agent's plan line.

      ```text
      docs/plumbrule/audits/operator-decisions-YYYYMMDD-HHMM-round-1-unadmitted-writers.md
      | Decision | Guide | Cards | Commits | Reason | Operator | Status |
      |---|---|---|---|---|---|---|
      | UW-01 | <G> | IMPL-1, IMPL-2 | <A> | Workstream A ran under the plain Agent tool; no Workflow record exists | Mateusz | approved |
      | UW-02 | <G> | IMPL-3, IMPL-4, IMPL-5 | <B> | Workstream B ran under the plain Agent tool; no Workflow record exists | Mateusz | approved |
      ```

      Then set `R=<that path>`.
   2. **Captures.** `--record` is optional: it attaches the Agent transcript by path and SHA-256, and it is never read as admission.

      ```sh
      python3 $T/tools/round_evidence.py capture --root . --expected-base "$BASE" --agent "Agent 1" --runtime claude-code --unadmitted "$R#UW-01" [--record <agent-1 transcript>] > cap-a.json
      python3 $T/tools/round_evidence.py capture --root . --expected-base "$BASE" --agent "Agent 2" --runtime claude-code --unadmitted "$R#UW-02" [--record <agent-2 transcript>] > cap-b.json
      python3 $T/tools/round_evidence.py capture --root . --expected-base "$B" --integration-owner orchestrator:integration-w1 > cap-integration.json
      ```
   3. **Collect.** Run `git diff --name-only "$B" HEAD`. Add one `--integration-path P --integration-repair "P=<reason>"` pair for each path outside both agent lines' files and the lifecycle directories, `CLAUDE.md` at least.

      ```sh
      python3 $T/tools/round_evidence.py collect --root . --guide "$G" --wave 1 --capture cap-a.json --capture cap-b.json --capture cap-integration.json --admitted-head "$(git rev-parse HEAD)" --cards IMPL-1,IMPL-2,IMPL-3,IMPL-4,IMPL-5 --integration-path CLAUDE.md --integration-repair "CLAUDE.md=start-impl's CLAUDE.md update and the operator-approved cold-review fixes" > <records>/round-1-recovery/collect.json
      ```
   4. **Report.** Measure each card's literal `Read how` at HEAD into `readings.json` (`references/report-draft-preflight.md`). Then run `round_close.py draft --root . --facts facts.json --artifact-path <guide stem>-impl-report-<stamp>.md`.
      - Its `## Deviations from plan` carries one exact line per card. IMPL-1 and IMPL-2 use `UW-01` and `$A`; IMPL-3..IMPL-5 use `UW-02` and `$B`:

        ```text
        unadmitted-writer: IMPL-1 — launch not admitted; decision `<R>#UW-01`; commits `<A>`; native record none; tier unknown; model unknown; effort unknown; cost unknown
        ```

        Write `` native record `<sha256>` `` instead of `none` when `--record` was given.
      - Keep the Agent-tool deviation and the evidence-file paths as they are.
   5. **Signer, through the Workflow route.**

      ```sh
      python3 $T/tools/round_close.py report-kit --root . --guide "$G" --run-dir <records>/round-1-recovery --collection <records>/round-1-recovery/collect.json --output-dir <kit> --runtime claude-code --report <draft>
      python3 $T/tools/round_close.py report-route --role signer --runtime claude-code --report <draft> > resolution.json
      ```

      - Launch `<kit>/signer-run/signer.workflow.js` with the Workflow tool and args `{"launchedAt": <epoch ms>}`.
      - Run `report-author --role signer --resolution resolution.json --native <that Workflow transcript> --root . --draft <draft> --artifact-path <report> --decisions decisions.json --required-readings readings.json`.
      - Publish with `round_close.py report`, then stage it and run `lifecycle_gate_dispatch.py --root . --path <report> --execute`.
   6. **Verifier.** Capture and collect the report commit as an integration writer (base: the previous integration head).

      ```sh
      python3 $T/tools/wave_driver.py launch-verify --root . --guide "$G" --report <report> --head "$(git rev-parse HEAD)" --wave 1 --required-readings readings.json --collection <records>/round-1-recovery/collect.json --collection <report collection> --cards IMPL-1,IMPL-2,IMPL-3,IMPL-4,IMPL-5 --model <judgment model> --effort <effort> --run-nonce <nonce> --out <dir> --claude-catalogue <cache>
      ```

      Run its Workflow script, never a bare `Agent`. Then do `/impl-verify` in that fresh no-history launch.

   This is still round 1 of 5. If verification is clean, the closing outcome follows as usual.
5. **(e) Pinning tests** (synthetic only; `test.log` §7, §8). The F0, F2 and F1 readings for each pin are in `## Expected effects`; F2 means the patch's test hunks alone.
   - CR-01:
     - `tests.test_wave_driver.NativeRecordRetentionTests.test_a_bare_agent_tool_transcript_is_no_workflow_writer_record` (new). It is a pin of present behaviour and is green with the test hunks alone. Mutation M1 (tolerate a missing journal) reddens it with "WaveDriverError not raised".
     - `tests.test_runtime_execution_contract.RuntimeExecutionContractTests.test_step_one_detects_a_tier_lever_per_launch_call` (changed). It is red against the old text ("Regex matched: '**no** `effort`'") and green with the patch.
   - CR-02: `tests.test_round_close.LedgerInitTests.test_a_goal_whose_source_reports_are_bare_paths_opens_its_ledger` (new). It is red without the code. Mutation M2 (no bare fallback) reddens it.
   - CR-03: `tests.test_round_close.LedgerInitTests.test_a_target_card_that_is_not_a_guide_card_is_refused_by_name` (new). It is red without the code.

## Readings

- **Blockers 1 and 2 reproduced:** `test.log` §1 and §2.
- **(a):** §3 (`probes/agent_record_probe.py`).
- **(c):** §4 and §5 (`probes/friction_probe.py`).
- **(d):** §6 (`probes/route_d_probe.py`, R1–R5, the two shipped recovery tests, and the two `no writer commit` tests).
- **F0/F2/F1:** §7.
- **Mutations:** §8. After them the clone's diff was byte-identical to the three patches.
- **Targeted modules** (§9; all three patches; one process and a fresh `TMPDIR` per module):
  - `tests.test_round_close` 182;
  - `tests.test_round_close_2` 122;
  - `tests.test_wave_driver` 180;
  - `tests.test_resume_closures` 33;
  - `tests.test_outcome_measurement_recovery` 12, `_2` 4 and `_refusals` 25;
  - `tests.test_runtime_execution_contract` 316;
  - `tests.test_skill_behaviour` 293;
  - `tests.test_lightweight_contract` 130;
  - `tests.test_version_consistency` 32;
  - `tests.test_goal_loop_contract` 29.

  All are OK. The first pass, before the Step 1 test was migrated, failed exactly `test_step_one_detects_a_tier_lever_per_launch_call` and `LedgerInitTests.test_the_opened_ledger_commits_through_the_consumer_gate`, which runs the same reader through the staged gate. Both pass after the migration.
- **Lint and budgets** (§10):
  - `ruff format --check .` reads "330 files already formatted", after `ruff format` of the touched files;
  - `ruff check .` reads "All checks passed!";
  - `mypy` reads "Success: no issues found in 54 source files";
  - `skill_payload_budget.py` exits 0, with its existing headroom warning for `impl-guide`, which this review does not touch;
  - `context_budget_rerecord.py check --root .` reads "check OK; 0 files changed".
- **Inline bound:** §11.
- **Patches:** §12. Each applies alone at `14cd5cdd`, and the three together equal the clone's diff.

## Open operator questions

1. **Release CR-01..CR-03 as 16.12.36 hotfixes, through P1 or the full route?** None fits the inline bound. CR-01 alone removes the trap. CR-02 and CR-03 only spare a consumer some trial and error.
2. **Approve the two `UW-01`/`UW-02` rows for the consumer** (Q4)? The route is the toolkit's discouraged last resort. It records five `unknown` provenance lines permanently, and the verifier still re-measures every card at the HEAD of the re-run.
3. **Should the signer reader refuse a transcript whose sidecar says `launchedWithDefaults`?** The measured reading in §3 shows the reader admitting it. That is a guard to add, which this lens does not propose. It belongs to the code-review lens.

## Priced and kept

| Subject | Price | Why it stays | Evidence |
|---|---|---|---|
| `retain_workflow_records`' Workflow-journal requirement | one read per Workflow directory | it is the only thing that tells a generated Workflow writer from an Agent-tool look-alike; M1 shows the same transcripts retained without it | §8 |
| `capture --unadmitted` and its range, scope, repeat and protected-path refusals | about 250 lines | the recorded recovery route (`operator-findings-20261103-1143-unadmitted-writer-recovery.md`); R4 needs every check it makes, and R5 shows the refusal it rests on | §6 |
| `preflight_launch`'s `Agent(prompt)` stop | one branch | v104 judged it by design, and it stays | §2 |
| The `ledger-init`/`begin_implementation_attempt` runtime neutrality | 0 lines | a launch check there would refuse Codex cycles or need an exemption (C2) | Q2 |
| The `LAUNCH_CALL_NAME` two-call enumeration guard (`cb7157e1`) | one assertion | its recorded failure ("deleting it left the suite green") still applies; CR-01 keeps it | CR-01 |

## Additive recommendations found and dropped

- **A launch-route field in the `replay`/admission JSON** (C3). It is advisory output, and CR-01's text carries the rule.
- **A post-implementation `draft` refusal when no `prepare` run exists** (C4). It is an addition at the same moment as today's refusal.
- **Documenting the facts JSON key list in `references/package-intake.md`**, which is on no context-budget path. That is an addition. CR-03's message names the expected `guide#IMPL-n` form at the point of failure.
- **A sidecar (`launchedWithDefaults`) check in `record_author`.** That is a guard to add. Routed as open question 3.
- **Amending `impl-verify/SKILL.md:49`** ("bare `Agent(prompt)` lacks explicit `model`/`effort`"). After CR-01 it is consistent with Step 1's route rule, and editing a delivery-family maximum would owe a context re-record.

## Handoff
- Source: `operator request`
- Scope: `CR-01`, `CR-02`, `CR-03`
- State: `reviewed`
- Evidence: `14cd5cddf0b2e20c9b5eb2290b49577efcce09be`
- Next: `/impl-guide docs/audits/pragmatic-review-report-v125.md`
