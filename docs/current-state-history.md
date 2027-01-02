# Current state history

This file holds the release notes and delivery history that `CLAUDE.md` `## Current state` carried until 16.12.26. `CHANGELOG.md` records every release.

- **16.12.0: an operator-decided recovery for an unadmitted writer, a single tier reader, and seven consumer texts**
  (operator-approved 2026-11-03; `docs/audits/operator-findings-20261103-1143-unadmitted-writer-recovery.md` and
  pragmatic reviews v43 to v46 in guide `…-unadmitted-writer-recovery-impl-guide-20261103-1155.md` (two rounds), v48 in
  guide `…-v48-impl-guide-20261103-1910.md` (one round), both verify clean; v47 repaired inline, `landed` by G-158;
  released before the closing outcomes, which stay owed under G-161). `round_evidence.py capture --unadmitted
  <decision path#row>` captures a card whose bytes are committed and gated but whose writer left no record, only
  behind a committed operator decision row naming the cards and commits (optional `Adopted paths`, G-157); the round
  base must reach the first parent of the act's first commit (G-159). The report carries an `unadmitted-writer`
  deviation, a recovery spends no round, and the recovered card closes by the ordinary verdict. `missing card receipts`
  names the ordinary routes first. `launch-verify` reads a card's judged tier from the execution plan's agent line
  (`judgment_tier_fields` through `tier.read_plan`), never from the card's `**Reasoning tier:**` line (v48). 16.12.1 (v49, G-162):
  for a report committed before its act, the missing-deviation refusal names the same-attempt successor route
  (`round_close.py draft` with a canonical `## Superseded report` section). A launched writer brief tells the writer, which has no conversation, to quote ask-and-wait
  text under `Deviations` and continue (v51 CR-01, inline, G-165). Every 16.12.0 closing outcome reads `achieved`. 16.12.2 (v50, v51 CR-02, G-164):
  report-kit's signer brief pins `mechanical-report-v1` facts, parking refusals name the register column they read, and
  the no-delivery relaunch hint says when inner redispatch admits it and what to do at the cap. 16.12.3 (v52, G-166):
  a delegated Codex writer runs a toolchain program the host file `~/.codex/rules/plumbrule-toolchain.rules` allows
  directly as the whole command, outside its seatbelt, and a refused generating command fails its card. 16.12.4 (v53 to
  v62, one guide, 17 cards verified): a closing outcome re-reads its root's inline-landed refs, the sweep frees
  committed-cited clean clones and their control chains, only a `--final` zero-byte wave stops, plan admission refuses
  two agents claiming one path, and `workflow_codex.py toolchain-rules` writes the Codex rules file. 16.12.5 (v63,
  v64): `resume` reads a declared `**Stall window:**` (Goal = parent plan, integer >= 2), `launch-verify` drops
  receiptless cards from an explicit `--cards`, `observe`'s contradiction refusal names its refs, and the e2e module
  has a `_2` shard. 16.12.6 (v65, v66): `prepare` re-prepares a never-launched native run at its
  reservation, `retain` reads a same-directory Workflow resume from its journal, and `claude_models.py refresh` names
  its wait before sleeping. 16.12.7 (v67, v68; v69, v70 inline): `launch-outcome` drops a target ref a
  committed decision closed, the delegated integrator and fix briefs name the `--commit-index` route, tier honouring
  reads `CODEX-EXIT` one token per line as the pipeline does, and the staged report readers sweep the bound target. 16.12.8
  (v71, v72; v73 integration repair): a directory-only Scope is no file owner for the `--final` no-writer-commit
  stop, a verifier re-measures outside the attempted set only a previously verified card whose scope changed, and five
  slow gate modules have `_2`/`_3` shards. 16.12.9 (v74 inline): a global-gate resumption act continues a stop on any
  verification of a guide, not only its first. 16.12.10 (v75 to v77): verification preflight asks resume's
  measurement-check question, the Evidence-cell reader dates a cell by its own commit, and closing reports replay in
  root order. 16.12.11 (v78, v79; v80 inline): prepare asks the writer budget-scope question before reserving, an
  orphaned planned reservation is relaunched free, close-round's gate no longer inherits the test package's
  environment, and the admission CLI binds the dispatch calls its launch context names. 16.12.12 (v81,
  v82 inline): plan admission refuses an agent line whose cards read empty or whose tier is not single, and
  terminal collect reads a reply that is exactly one json fence. 16.12.13 (v83 with its IV-01 repair, v84):
  the plan reader reads one operator-bound agent entry of an immutable guide by its digest, and the committed-report
  copy check reads object IDs only and never lazily fetches on a partial clone. 16.12.14 (v85, v86, v87 and
  the convention-fit findings): a first cycle in a repository with no toolkit history records a one-time inventory in
  `docs/plumbrule/repo-conventions.md`, `impl-verify` 2f checks convention fit and turns duplication into an IV, a
  below-floor IV stays visible without blocking, and changed-path diffs pass `--no-renames`. 16.12.15 (v88, v89):
  `launch-outcome` admits a P1 `landed` fix in its gap, the signer brief carries close-round's readings, and test
  temporary directories live in the excluded work root. 16.12.16 (v90): `launch-outcome`
  refuses a decision-closed target ref until `--observation` names its committed `O(n+1)`, and a worker blocks on a
  backgrounded command in the foreground. 16.12.17 (v91 inline): collect no longer counts
  an adopted path against its writer, so an adopted path another agent owns closes the wave. 16.12.18 (v92
  inline): `close-round` runs no writer step for an agent whose capture the caller passes. 16.12.19 (convention
  fit): `extended-code-review`, `latest-changes-review` and `redo-code-review` run the shared
  `references/convention-fit.md` check over the whole repository, and `pragmatic-review` area 6 reads a declared dependency;
  `capture --unadmitted` names both bases when it refuses `--expected-base` (v93 inline). 16.12.20 (v94):
  an IV replan's verification may name its guide's own Source, as an EFF replan's may, and `close-round`'s stage
  step skips a deletion the writer already staged. 16.12.21 (v95 inline): the proxy reader
  skips a `Value now` table, so a closing outcome is not charged for its source's undeclared readings. 16.12.22 (v96
  inline): `resume` without `--outcome` names the committed closing outcomes instead of asking to launch one. 16.12.23 (v97): the
  sweep reads citations on every worktree's branch, survives a path vanishing mid-walk, and a repair's signer brief
  lists only its cards; the IV replan next_action names
  its route (v98); launch-verify names a docs/plumbrule repository's physical paths (v99). 16.12.24 (v100): launch-outcome
  names them too. 16.12.25 (v101 inline): `report-author` names a draft with no card outcomes. 16.12.26 (v102 to v104,
  delegation cost): a target-IV replan is admitted at the staged gate, a closing outcome re-reads only lineage landed
  rows, a delegating Codex writer is one terminal writer, close-round commits its context re-record, and the delegated
  integrator stops re-measuring card readings. 16.12.27 (v105, review staleness, v106): a code
  review names its unreviewed range and the review-cycle terminator its staleness, area 16 puts every source over
  1,000 LOC in one finding, convention fit checks inline literals a token holds, and a vacuous scope-floor sweep goes. 16.12.28 (v107
  hotfix): an in-round implement observation no longer spends a guide's initial attempt in `inner_redispatch`. 16.12.29 (v117
  hotfix): `observe` refuses a new target subset naming a below-floor IV, and `observe --demote` returns one. 16.12.30
  (guardian mode, unattended guardian start, canonical layout, v108-v116, v118): a guardian session per toolkit
  root, install-time trust and one Codex rule, a stack-neutral layout check, and `resume` replays a re-measurement. 16.12.31
  (tests-review v4, behaviour-only tests, code-review v16): tests read one document per gate and no other
  repository, and a read-only `round_close` replay asks Git each immutable question once. 16.12.32
  (hotfix, pragmatic v119 and v120): a target-IV replan of a head carrying a below-floor IV is admitted, and two
  refusals name their next step. 16.12.33 (hotfix, pragmatic v121): a target-IV replan
  guide's implementation report is no longer read as a verification. 16.12.34 (pragmatic v119 CR-03):
  draft preflight and the staged gate share one Probe results payload codec. 16.12.35 (pragmatic v122 CR-01):
  a committed decision after a terminal stop keeps the stop resumable and attestable. 16.12.36: `pr-export` (D2-A),
  conventions up front (D1-A), and pragmatic v123/v124 CR-01 (post-stop outside refs; several Measurements rows per finding). 16.12.37 (hotfix,
  pragmatic v125/v126): a replan source IV decided after a stall keeps the stop; the Workflow-only launch route is stated. 16.12.38: flat role
  directories (D4-A/D5-A/D6-A) and pragmatic v127-v131 (terminal gaps, one probe run, kept verdicts, retried blocks, preflight card readers). 16.12.39 (hotfix,
  pragmatic v132): a replan-chain terminal derives its early gaps and refused runs leave no residue. 16.12.40 (pragmatic
  v133/v134): a kept-verdict act's gate commit enters the outcome gap; the terminal owner runs its read with the resolved interpreter. 16.12.41 (hotfix,
  pragmatic v135): the terminal owner is shown and bound each decision admitted after a stop. 16.12.42 (hotfix,
  pragmatic v136): an admitted evidence-only repair reaches its final close with no writer commit. 16.12.43 (pragmatic
  v137): no test can start a real claude or codex; the suite isolates Claude's config directory. 16.12.44 (hotfix,
  pragmatic v138): a writer-free lifecycle-only overlap between collections is ordered, not refused. 16.12.45 (pragmatic
  v139, v140): a repair round's final handover lists every wave's collection; the caretaker runs as plumbrule-guardian (G-388). 16.12.46 (pragmatic
  v141): the integration-repair adoption is named as the route for a product path outside an agent line. 16.12.47 (pragmatic
  v142, v143): new-layout package facts fold canonical refs; the unadmitted fixture starts no auto-maintenance. 16.12.48
  (finding-class cycle): findings, cards, writers and verifiers carry and sweep a finding's class. 16.12.49 (pragmatic
  v144-v146): one shared Source reader; discharge names every foreclosed card; template rows match headers. 16.12.50 (pragmatic
  v146/v147, D10-A): opt-in `round_close.py preflight --staged-gate` dry run, wired into every report producer. 16.12.51 (pragmatic
  v149): every cited lifecycle artifact opens through its resolved artifact root (layout `new`). 16.12.52 (pragmatic
  v148, D1-B): the P1 targeted gate runs every module for a staged non-.py path outside docs/ or an __init__.py. 16.12.53 (D8-A,
  v150-v152): the consumer-chain end-to-end matrix; a multi-wave final close reads every wave; any admitted decision
  releases a dirty card whose Sources it closed. 16.12.54 (v153):
  a target-IV replan the phase oracle would refuse is refused at its first dispatch. 16.12.55 (v155):
  resume derives each attempt's delivery round from the attempt chain, never from a report's label. 16.12.56 (v154, v156):
  admission points ask the phase oracle; protected Claude owners read originals on demand. 16.12.57 (G-408 item 1, v157):
  LifecycleRef and PhysicalPath are distinct types; one gap predicate for verify and outcome. 16.12.58 (hotfix, v159):
  one accepted Source reports set before commit; correct-source restates a verification. 16.12.59 (G-408 item 2):
  a layout-differential lane in full; First found by: on new class rows. 16.12.60 (v158):
  seven readers fold identities; KNOWN_DIFFERENTIAL empty. 16.12.61 (hotfix, v161):
  an in-artifact measurement reader joins no writer scope. 16.12.62 (hotfix, v162):
  one predicate per repair-round object; an operator grant continues a spent repair attempt. 16.12.63 (hotfix, v163):
  an attempt context is identified by its content, not its path. 16.12.64 (agy):
  the skills run under Antigravity at the operator's Google model mapping. 16.12.65 (G-423):
  critical business paths, a PR/Jira change summary, a running-app CI lane. 16.12.66 (OP-05):
  the change summary refuses exactly the placeholders its skeleton wrote. 16.12.67 (agy):
  full protected delivery under Antigravity, the host binding judgment admission after kill. 16.12.68 (toolkit-repair):
  one owner for toolkit defects, attempt identity and refusal routes, v164 CR-01..CR-04. 16.12.69 (v165):
  the szallas global-gate floor split, target-subset routes, within-collection gaps, writer scope. 16.12.70 (v166):
  class history, one reach owner, one gap deriver, attempt identity, DoD bullets marked and read. 16.12.71:
  anti-bloat guardrails (orchestration ceiling, closed hard-refusal invariants, subtractive repair triage),
  speed defaults (OP-01..OP-06), Cheatboard unblockers (v167 CR-01..CR-04), and in-memory guard speedups. 16.12.72:
  whole-class global-gate recovery card lifetime, parent spawn_agent native capability validation, and newest-line Luna fast tier. 16.12.73:
  scoped outcome prior-observation history order in `_replay_scoped_outcome`. 16.12.74:
  context-free internal oracle reads replay committed scoped outcomes across replan staging, dispatch preflight, and observation correction. 16.12.75:
  scoped outcome-review is now explicit opt-in only across `review-cycle`, `outcome-review`, `goal-loop`, and scheduling; default delivery waits for cumulative clean closing while retaining replay for active cycles. 16.12.76:
  `report-kit` embeds a live renderable `mechanical-report-v1` skeleton in `signer-brief.md`, single-author Codex Signers on `gpt-6-luna` resolve to `high` effort (retaining `max` acceptance for committed history and keeping writers on `max`), and `protected_gate_evidence` normalizes macOS `/var`/`/tmp` root aliases while refusing symlinks. 16.12.77:
  the rare-mechanism debloat deletes not-read outcome recovery, append-only observation correction and active scoped outcome (resume refuses legacy forms by name) and lowers the orchestration-code cap to 4,324,000 B; the gate-routing-wave speedup batches staged-artifact reader gates into one child, replays committed closing outcomes and covering accounting in context-free replan checks, resolves fast-tier Codex economy to Luna `high`, and admits stated single-agent tier uplift. 16.12.78:
  a repair verification closes a repaired card-bound IV through `## Resolved prior IVs`, 651 synthetic reader self-tests move to the whole-tree gate (staged gate 835 → 184 tests), five long-pole E2E modules split into six shards, and the stale Node 22 hints are removed. 16.12.79:
  the staged gate keeps only subject-dependent reader tests (184 → 67), a final close admits its own context re-record commits before readiness, its handover lists the whole post-close sequence, the three core delivery skills drop to ≤ 46,000 B, and review-cycle planning always runs in a fresh subagent. 16.12.80:
  judgment launches emit runnable Workflow scripts with a written pre-close sequence, code reviews consolidate root causes and inventory untested modules, the layout census fires at fifteen files (B-4); the guide readers return to the staged gate, preflight refuses a hidden protected admission, report-kit stops pre-answering signer values, close-round checks integration inputs up front, and non-blocking `low` friction queues as `backlog-intake` (B-5). 16.12.81:
  a delegated Claude→Codex wave runs its executors through the deterministic `workflow_codex.py run-wave` (no Haiku `launcher` stage): new specs carry `"runner": "direct"` and two stages `[integrator, fix]`, `prepare` writes a `DELEGATED_EXECUTOR_NOT_RUN` guard until the runner renders the script, `collect` and the wave close read `.out`/`.done` from disk (`direct-runner`), and retention, `stage_due`, session provenance (anchored on `integrator`) and tier honouring admit the two-stage shape while every historical three-stage refusal stays (B-6). 16.12.82:
  full code reviews run the stateless `tools/review_facts.py` facts packet once, `review_evidence.py` measures cross-stack suffixes, the layout census skips lifecycle documents and flags catch-all directories, proxy readings are refused prospectively by `draft_errors` and `finding_guard.py check`, dispatch holders are cycle-scoped, `reach-new` stays inside the declared `LANE`, native writers render fresh model evidence, and the pre-close sequence and planner pre-flight checks are written down (B-7). 16.12.83:
  a delegated writer reports a sandbox-refused check as a pending integration check instead of `FAILED`, a clean `REMEASUREMENT=PASS` skips the `fix` stage, writer checks prefer an external writable `TMPDIR`, the negative-control key-coverage reader is enforced prospectively, a root `docs/cycle-state/evidence/<name>.json` is retained evidence, `launch-verify` defaults its checkout outside the repository, `review_facts.py` caps `readability_outliers` at 50 and reads plural layer names, and Claude `economy` calibrates to Haiku 5.5 at `high` (B-8). 16.12.84:
  four orchestration modules shed 35 KB of historical comments and the `redo-code-review` path sheds 5.6 KB of prose, `review_facts.py` adds `import_cycles` (dotted names resolve only by tracked path), both full reviews cluster root causes and route import cycles to C1, negative controls may name a strict key subset `unreached`, `close-round --final` hands over the post-verification steps, `report-kit` refuses uncovered runs, and each writer worktree gets its own external `TMPDIR` (B-9, B-9b). 16.12.85:
  `review_facts.py` adds `perf_hotspots` from the stdlib-only `review_perf_facts.py` and is de-golfed within 16,000 B, the review clusters are bundled by subject with Area 6 reading the hotspots, `plan_facts.py` gives `impl-guide` a pre-flight packet, Step 4 packs `long-pole-first`, the integrator brief carries a scoped `revert-probe`, an identical negative control is refused prospectively, `launch-outcome` defaults its target and green gates print compact receipts, `impl-verify` sweeps `exhaust-all-defects`, and tier honouring rechecks a retry against its launched cards (B-10; OP-01 discharged after the IMPL-1 stall). 16.12.86:
  `resume` and `progress` read cycle membership from card `**Source:**` refs plus the cycle's roots, never from report paths a guide's prose names (pragmatic v170 CR-01, landed under G-456). 16.12.87:
  B11 calibrates model and effort by role, binds host evidence before protected verification, normalizes card IDs and reads historical recovery reports. Review facts recognize verification scripts. Foreign repositories supply their gate command. The signer can generate decisions from the draft. Swift probes track individual XCTest cases and heuristic cards declare supported shapes. All eight effects passed in the [closing review](audits/outcome-review-operator-findings-20261212-2030-b11-pareto-routing-and-codex-ergonomics-20261213-0337.md). 16.12.94:
  `stage-row` opens a guide's next stage round for a new implementation report whether or not the previous round was verified, so a pre-verify Global-gate resumption is recordable (pragmatic v171 CR-01, landed under G-457). 16.12.95:
  native writer collection reads completion from the accepted turn's own terminal event, so a same-turn item landing after `task_complete` no longer refuses (pragmatic v172 CR-01, landed under G-458). 16.12.96:
  a Workflow writer that ends its turn with `SubagentHandback` is retained, and the guardian admits Claude `auto` callers and launches in its configured `guardian.permission_mode`, `auto` by default (pragmatic v173 CR-01 and CR-02, landed under G-459 and G-460). 16.12.97:
  consolidated B-17 (300 s guardian idle wait, self-evidenced Option A/B chain-shape check, pre-verify-stopped progress display), RS run-state readability (effective `Round bound`, closed `LEDGER_TERMINATORS`, closing `Terminator` stage row, signer brief and entering-EFF route alignment), and B-18 subtractive simplification (deleted obsolete Claude `permissionMode` allowlist in `guardian_host._caller`, resolved `--records-root`/`--message-file` in `wave_driver`, deduplicated `## RESUME-nn` parsing into `global_gate_resumption`, and surfaced explicit multi-`Source` replan guide causes).
  16.13.0 (minor, operator-approved): run-wave readability — `wave_driver.py prepare` writes an
  `**in flight** — wave k of n launched · dispatch … · run …` stage row inside its reservation
  commit, `close-round` ends with a docs-only `… collected …` row, Claude writer briefs save their
  final report to `<run_dir>/reports/<agent>.md`, and the Codex wrapper copies `.out` there; both
  copies are non-authoritative and never read by collect, close or verification.
  16.13.1: `guardian_host.py` raises `RECEIVE_SECONDS` to `LIFETIME` (24 h) and Claude Code
  guardians run `receive --wait` in the background (`run_in_background: true`) and end their turn,
  eliminating idle 5-minute LLM wakeups while waking reactively on arrival.
  16.13.2: Package B-19 — uniform two-slot `inline-repair` bound (`<= 3` removed test lines) with
  an explicit pre-replan check (`OP-01`), `standard/promoted` planning variant strictly for
  low-only IV replans (`OP-02`), multi-wave run-dir derivation and deterministic `## Wave gate
  evidence` in `tools/report_kit.py` (`OP-03`), and orchestration-code headroom recovery to
  `4,383,254 B` (`OP-04`).
  16.13.3: Package B-20 — consumer-layout Python test discovery, sibling-import reach, and isolated
  non-`tests/` execution for inline repair (`OP-01`), one canonical guide-time reading reader in
  `tools/report_preflight.py` (with bold-parenthetical leads, fenced code blocks, and prospective
  enforcement in `references/finding_guard.py`, `OP-02`), plus `HostGateCase.setUp()` `SIGINT`
  restoration under backgrounded shell jobs (`bd2f1527`).
  16.13.4: Claude 5.6 calibration (`c2aaf60b`) — `references/runtime-execution.md` advisory
  calibration (`measured 2026-12-21`) and `Default orchestrator`, `handover/SKILL.md` start
  command, and `references/implementation-report-authorship.md` drafter note updated to
  `claude-opus-5-6` and `claude-sonnet-5-6` (Haiku stays `claude-haiku-5-5`), with retained
  pre-5.6 `default` terminal-owner floor compatibility in `tools/terminal_owner.py`.
  16.13.5: Package B-21 hotfix (`fdc04208`) — `tools/wave_driver.py` (`launch_verify`,
  `launch_outcome`, `validate_verify_call`) dispatches Workflow `agent()` with the envelope's
  resolved canonical Claude model ID (e.g. `claude-opus-5-6`) instead of the family alias (`opus`),
  removing the alias/envelope mismatch on new Claude releases (`OP-01`, `OP-02`, `CR-01`).
  16.13.6: consumer hotfix (`33a2824e`) — `references/finding_guard.py::_parse_not_read_recovery`
  reads a committed `not-read-recovery` report as history with or without the list marker and
  backticks on its Mode line (pragmatic v176 `CR-01`).
  16.13.7: consumer hotfix (`1dad4ce7`, `6d943071`) — `tools/context_packet.py::_document` refuses only a
  parsed HTML comment (pragmatic v177 `CR-01`), and `tools/round_close.py::_replay_outcome_group`
  admits a re-read inline-landed `IV-`/`EFF-` ref of the cycle's own reports (pragmatic v178 `CR-01`).
  16.13.8: native writer resume (`db1f89b5`) — `tools/wave_driver.py resume` continues an interrupted
  native Claude wave under its reserved dispatch, and `retain` keeps exactly one completed return per
  native writer (pragmatic v179, `OP-01`..`OP-04`; `IV-01`, low, stays open).
  16.13.9: consumer hotfix (`08cf8bcd`, `ad4f60a3`, `bcb36b03`, `6c43031c`) — `tools/round_close.py`
  replays a committed in-flight row naming the starting round, `observe` refuses a new one, and a controls
  table beside the measurements is another table (pragmatic v181 `CR-01`..`CR-04`; `CR-05` stays open).
  16.13.10: gate queue (`8649de54`) — `tools/round_evidence.py gate-run` without a class asks
  `tools/host_gate_lock.py::whole_gate_class`, where an unrecognised gate takes `medium`, and the classifier
  reads the string a shell runs (pragmatic v184 `CR-01`, v182 `CR-02`; v182 `CR-01` and `CR-03` stay open).
  16.13.11: observer removal (`0b1a33c4`, `22601b37`) — `--observer-json`, its line writers, parser and
  splitters left `references/finding_guard.py` and `tools/lifecycle_gate_dispatch.py` with no caller outside tests
  (pragmatic v183 `CR-01`). With it (`78fe772c`): `close-round --final` holds the host once for both gates
  (v186 `CR-01`), and `references/review-areas.md` states one severity scale (v185 `CR-01`).
  16.13.12: host queue and gate reuse (`f04d8564`) — `tools/concurrent_test_run.py::run_modules` holds the host's
  slots by how many modules run at once, and a pool no wider than one slot takes none (pragmatic v189 `CR-01`);
  `close-round --final` commits no stage-table row after its gates, so `gate-reuse` admits its run (v187 `CR-01`);
  a verifier that runs both gates itself starts them under one hold (v188 `CR-01`).
  16.13.13: source-repair P1 (`3910fe1d`..`b6e09ca1`) — `tools/guardian_host.py` recognises a guardian by marker, pane and
  stamp, passes open requests to a new one and answers `interim`; `tools/round_evidence.py::integration_gate` is the one
  reader of `.plumbrule/integration-gate.json`, and `tools/wave_driver.py::round_base` says at which commit a round began;
  the delivering session releases, and `toolkit-repair` starts from a diagnosis (`OP-01`..`OP-12`; `OP-10` rejected `G-478`,
  `OP-09` discharged `G-479`: a Codex final close still reads the gate at its own wave's base).
  16.13.14: source-repair lane Q (`90501b99`..`824c9fd3`) — text and tests only: `references/review-areas.md` area 14 follows
  the calls under a held lock, area 23 asks for an activation test, areas 17 and 20 for the full gate's status and one
  ceiling per agent run; `references/convention-fit.md` keeps toolkit ids out of the target's code and tests; example
  sweeps read the whole repository (`OP-01`..`OP-09`; `OP-03` rejected `G-491`).
  16.13.15: simpler shared memory (`77c263e1`..`4c6306e3`), an ordinary change without a cycle: `brain-memory/setup/session_quality.py`
  checks session contracts 3 and 4, the session index and its retrieval are gone, the managed block and the start hooks give
  each instruction once, rules are read from `AI/Rules/`, and the post-write hook starts the doctor from the installed skill.
  16.13.16: repairs 16.13.15 (`98528fbb`, `8c0d06ef`): format 4 notes need evidence and search phrases again, `repo:` references
  are resolved, a note older than the cutover is checked by its own format, `receipt_profile` leaves the skills.
  16.13.17: the closing path, part one of package P2 (guide `…-20261223-1212-closing-path-impl-guide-20261223-1240.md`, four
  rounds, nine of eleven cards verified; `IMPL-3` and `IMPL-7` repaired after the bound and checked apart, `G-492`):
  `tools/cycle_fold.py` is the one reader of a cycle's state for `resume`, `observe`, `progress` and the draft checks.
  `correct-head`, `correct-source` and the gate's `limit_seconds` (`G-478`) are gone. The phase machine still guards the
  launches; it leaves with part two, which also owes the closing outcome and both size limits (`G-482`).
  16.13.18: an ordinary change without a cycle: a fresh agent sorts audit findings before a plan (`tools/triage-run.sh`,
  `references/finding-triage.md`), a second model reads what it rejected, and a rejected finding stays open as a
  known limitation (`G-493`). Recorded text sizes give way to four live limits in `families.json`.
  16.13.19: part two (`G-482`): the phase machine, `round_close.py terminal` and its owner are gone; the launches,
  the closes and the closing outcome read `tools/cycle_fold.py`. Both size limits of `G-482` are met.
  16.13.20: a cycle takes fewer commands: `round_close.py open-cycle` opens it, `report-kit` fills the implementation report
  and its author signs it with `report_kit.py sign`, `wave_driver.py publish` does every step after an agent returns.
  The Workflow stage that waited for Codex (the "launcher") is gone.
  16.14.0: a second model of the other family reads the verified change beside the closing review (`tools/second_model.py`,
  off with `.plumbrule/second-model-off`); a green gate survives cycle documents the tests do not read, and one command
  that is both whole-tree gates is reused for both; the report author reads one evidence file of the round.
  16.14.1: `publish` reads where a second-model item went from its Disposition cell only.
  16.14.2: the second model starts at its own cycle's plan, history reads only entries that name the file (Git 2.56),
  and the suite runs to its end on GitHub.
  16.14.3: `publish` settles each item of the second model by its number, and an unclear answer is `INCOMPLETE`.
  16.14.4: a cut or short second-model answer is `INCOMPLETE`, an empty row settles nothing, and a copied plan starts its own history.
  16.14.5: `prepare` refuses the next wave of a repair while another one is open.
  16.15.0: one repair wave after a verification, inline repairs of 20 lines in two files, and fewer refusals where nothing can be lost.
  16.15.1: a card a writer reports as `BLOCKED` is a card not done, and a spent repair limit no longer stops the close.
  16.15.2: the repair limit follows the card, the prepared report is complete, and a green final close removes its clone.
  16.16.0: a card the operator declined and nobody started closes at once, and the small rest of a partial card is repaired in place, then verified.
  16.17.0: a repository may declare a comparison of its old and new version on real data, the verifier of a repair in place judges that commit instead of the round, and the operator may choose one Claude family once.
  16.17.1: six repairs: capitalised test files, the fresh check of a repaired finding, a rejected document no longer committed, the operator's limits for every agent, a shorter evidence record, and clearer messages.
  16.18.0: the operator can agree to a smaller repair before the first wave, and the planner asks such questions together.
  16.18.1: a stall counts completed delivery rounds, so lifting an operator gate no longer stops a cycle.
  16.19.0: Swift probes read the `xcrun` cache that `run-probes` fills once outside the fence, and the writers' check records may live outside `/tmp`.
  16.19.1: six repairs after a trial: `observe` paths, a gate snapshot in the writer's own second, a repeated repair path, `gap` without an extension, ready gate-evidence commands for the verifier, and `xcrun swift test` probes.

- **16.11.0: one project work root, a bounded wrap-up sweep, and four consumer repairs** (operator-approved 2026-11-01;
  pragmatic reviews v37, v38, v40, v41 and the 2026-11-01 learning ingest; guides `…-v38-impl-guide-20261101-0950.md`
  (two rounds) and `…-v40-impl-guide-20261102-0915.md` (one round), both verify clean, every closing outcome achieved).
  Every persistent worktree, clone, scratch directory, records root and new evidence run lands under
  `<primary checkout>/.plumbrule/tmp.noindex/`, resolved by `evidence_retention.py root` and excluded through the
  repository's `info/exclude`; the legacy `~/.local/share/plumbrule` roots are only read and pruned. Every cycle's
  terminator report ends with one yes/no `/session-wrap-up` question, and `/session-wrap-up` runs
  `evidence_retention.py sweep` dry, then applied; it keeps foreign, unattributed, held, dirty and borrowed-from
  checkouts, never touches another repository or branch pattern, and classifies in about a minute (a real dry sweep
  read 69.85 s, 52 min 29 s before). An executor act survives a context continuation; `launch-outcome` derives
  inline-repair gaps and reads a bare `Impl guide` field; `resume` replays a pre-verification observation by commit
  order and admits an observation on a replaced head's guide until the ledger names the replan guide (v41).
  The closing outcomes G-124 and G-128 left owed are closed by operator decision G-152. 16.11.1
  (`docs/audits/pragmatic-review-report-v42.md`, closed `landed` by G-154): the final `close-round` handover of a later
  wave's first attempt closed without `--collection` names the earlier waves whose `collect.json` to add and hands no
  `--cards`, so pass `close-round --final` the earlier collections with `--collection`, or add them to the handed
  `launch-verify` (CR-01); `launch-outcome` and `resume` ask only for `--guide`'s own waves' collections, since an IV
  replan's predecessor rounds are refused (CR-02).

- **16.10.0: inline repair and a lower effort rung outside planning** (operator-approved 2026-10-30;
  `docs/audits/operator-findings-20261030-1233-…` plus pragmatic review v33; guide `…-impl-guide-20261030-1315.md`,
  verify clean in two rounds, every closing outcome achieved). `references/inline-repair.md` owns the rule: the
  orchestrator commits a one-hunk IV/EFF fix or one missing test through `--commit-index --inline-repair` and closes
  it with a `landed` row. It never marks a card `verified`, and the closing outcome re-reads every inline row. The
  targeted gate follows file-path loaders, and the inline form refuses a staged Python file no test reaches.
  `resume`'s closing replay requires naming only a queued root or effect source, so the closing passes over inline
  rows no longer block `cycle_complete` (v36). Every route outside the two planning owners runs at `high` effort, the
  planning owners at `max`; `references/runtime-execution.md` `## Advisory calibration` owns the values.

- **16.9.0: consumer gaps, then subtraction** (pragmatic reviews v22 to v32; guides
  `docs/impl-guides/pragmatic-review-report-v22-impl-guide-20261027-1111.md`, `…-v23-impl-guide-20261028-0830.md` and
  `…-v31-impl-guide-20261028-2120.md`; every guide verify clean, the last closed by hand under G-125 to G-127). Part 1
  closed the consumer queue (G-105/G-106, SPA, asystent-2, szallasappsource). Part 2 cut per-wave overhead. A non-final
  `close-round` ends after `close`, with no per-wave clone and no integration lane. One standard/default author drafts
  and signs every implementation report. `launch-outcome` derives the lifecycle gaps between rounds, and each
  launch-verify final capture owner carries its head. Part 3 was subtraction only. Wave relation 1 is gone (four
  relations remain). A delegated workstream is admitted whole or refused whole, with its corpus-sweep row judged once
  at its final commit. The executor-FAILED refusal, `--remeasured-failure`, the per-card table-shape refusals and the
  pre-integration capture are deleted, and a partial admission no longer stops `--final`. Wave machinery is frozen
  after 16.9.0 unless a consumer reports a real failure (Q-05). The closing outcomes of part 2 (eight roots) and
  part 3 (v31, v32) were not run (G-124, G-128) and are closed by operator decision G-152, not claimed achieved. `inner_redispatch.protected_hunt` reads its
  source tuple through `committed_artifact_path`, so a `docs/plumbrule/` closing outcome launches (Litoralul).

- **Effort calibration** (operator-approved 2026-10-14;
  `docs/audits/operator-findings-20261014-0752-standard-writer-and-signer-effort.md` and its guide).
  The `standard` tier's default rung and a multi-card report signer's effort were lowered;
  `references/runtime-execution.md` → `## Advisory calibration` owns both values. The signer's
  effort is a note on the promoted rung that only `tools/implementation_authorship.py` reads, so the
  promoted rung, every judgment floor and the protected verifier keep their effort.
  `wave_driver.py prepare` reads only `CLAUDE_CODE_EFFORT_LEVEL` as a session effort override;
  `CLAUDE_EFFORT`, the session's own exported effort, is not read (16.1.1).

- **Consumer delivery gaps** (operator-approved 2026-10-14;
  `docs/audits/operator-findings-20261014-1827-consumer-delivery-gaps.md` and its guide).
  `wave_driver.py close` integrates every commit a delegated admission records, oldest first,
  not only the declared `--writer` heads; a close reruns after reclaim and after HEAD moved; a
  repeatable `--with-run RUN_ID` closes a mixed native-plus-delegated wave in one pass; and
  `launch-verify` refuses an `--integration-base` the last collection does not reach. Every new
  `IV-nn` row ends its Problem cell with `Reach: {class}; trigger: {input}; evidence: {source}`
  (`iv_reach_defects` in `tests/test_falsifiable_card_contract.py`, staged and prospective), and
  `impl-guide` triage proposes `rejected` for a `synthetic` or `none` IV no active card plans. A
  delegated run prepared before 16.2.0 cannot `resume` after it.

- **Delivery speed and quality** (16.3.0;
  `docs/audits/operator-findings-20261015-0015-delivery-speed-and-quality.md` and its guide).
  `wave_driver.py launch-outcome` assembles a closing outcome owner's protected launch after
  the committed `O(n)` observation, and `launch-verify` writes the strongest judged tier into
  the protected envelope. `close-round --final --gate-command <argv> --no-context-budget`
  closes a consumer repository's final wave on its own gate. `collect` lets the
  integration owner adopt a named writer's declared out-of-ownership path, recorded under
  `integration_adoption` (operator decision D9-A). The delegated pipeline reads executor
  statuses from the wrapper's `.out`: an executor-declared failure starts the fix stage (its
  `Fixed-by` requirement was deleted in 16.9.0). Close a delegated run prepared before 16.3.0 with the toolkit
  that prepared it.

- **Delivery close and Codex parity** (16.3.0;
  `docs/audits/operator-findings-20261015-1428-delivery-close-and-codex-parity.md` and its guide).
  `launch-verify` and `launch-outcome` share `build_protected_launch_bundle`, the Workflow
  `agent()` launch-call entry and the bound dispatch step; `launch-outcome`
  collects once per wave of the verified cards, writes `authority: final`, and with
  `--runtime codex --codex-catalogue <file>` writes a protected app-server outcome dispatch.
  `close-round` reports `partial` for a partial delegated admission, runs final readings through
  `/bin/sh -c`, and ran an `integration-lane` of the readers a wave can break before
  `full-gate` until 16.9.0. `codex_wave.py close` keeps a close journal and takes `--final --gate-command`. Writer
  briefs list the owned files, and a
  launcher waits `--seconds 50 --rounds 5` per call (16.6.0). A protected Codex verification refuses a
  missing or mismatched judged tier.

- **SPA consumer delivery gaps** (16.3.1;
  `docs/audits/operator-findings-20261016-0502-spa-consumer-delivery-gaps.md` and its guide). The managed probe
  runner admits PHPUnit and declared project scripts (`scenario_identity`/`scenario_count`), and a declared overlay
  may be a dependency directory (`dependency_overlays` on the protected bridge). The Codex judgment floor is
  `high/default` (`references/runtime-execution.md`). A retry may name a strict subset of its predecessor's failed cards, native runs included.
  `review_evidence.py` reads Git once per measurement and ignores comment markers in strings.

- **Codex rollout compression and recovery** (16.3.2;
  `docs/audits/operator-findings-20261019-1404-codex-rollout-compression-recovery.md` and its guide). Native
  Codex rollout readers fall back to the `.jsonl.zst` sibling, and a committed not-read recovery re-validates its
  launch against its retained toolkit.

- **Delegation, readiness and cost** (16.4.0;
  `docs/audits/operator-findings-20261019-0412-delegation-readiness-and-cost.md` and its guide; 23 of 29 cards
  verified, released without a repair round by operator decision G-09). Collection and protected launches derive
  provenance and coverage once, the wave gate admits a proven sequential re-delivery, a delegated relay that is
  unreadable or failing starts the fix stage, capacity is measured before any owner turn, and one consumer-derived
  readiness check runs before a paid verifier. Partial, carried to the next round: `IMPL-13`, `IMPL-14`, `IMPL-29`
  (defective source readings), `IMPL-20`, `IMPL-21` (a repository-wide successor scan) and `IMPL-28` (the v2
  same-head descriptor's documentation).

- **Self-closing delivery and consumer routes** (16.5.0;
  `docs/audits/operator-findings-20261020-1434-self-closing-delivery-and-consumer-routes.md` and its guide; 26 of
  28 cards verified, released during repair attempt 2 by operator decision G-26). A delegated wave closes itself:
  admission was per card and an integration lane ran after every wave until 16.9.0, and
  `close` no longer installs, prepares the next wave or re-tests (`--no-install`, `--next`, `--retest` and
  `--after-close` are gone). `round_close.py report-kit` writes both report roles' briefs and launch scripts,
  `launch-outcome`/`launch-verify` read Git through physical paths for a `docs/plumbrule/` root, a committed not-read
  recovery survives its pruned rollout, and a finding outside a running cycle is reported at its next observation,
  never refused (G-22). `finding_guard.py` reads a guide's legacy `### IMPL-01 — Title` / `- Source:` card grammar
  exactly or refuses it. Open: `IMPL-13` (repaired, unverified) and `IMPL-27`; a `GLOBAL_GATE` stop on a real
  failed gate still has no continuation, and `resume` binds `O(0)` to the current open set.

- **EFF decision closure and refused workstream** (16.8.0;
  `docs/audits/operator-findings-20261025-2217-eff-decision-closure-and-refused-workstream.md` and its guide; 3 of 3
  cards verified in round 1 of 5, every effect achieved, `cycle_complete: true`). A committed `rejected`, `discharged`
  or `landed` row closes a queued `EFF-nn` at the first observation that omits it, through the held target-IV
  decision-closure reader (`TargetIVDecisionClosure` admits `EFF-` refs). `close`/`close-round` without `--cards`
  drops a wholly refused delegated workstream's capture and admits the rest (`partial`). `receiptless_cards` exempts an
  uncollected `blocked` card as it does a `failed` one. Queued for 16.9.0: `launch-outcome` without `--collection`
  does not carry an integration-owner adoption (G-105), and the closing `observe --outcome` refuses while the outcome
  review is the HEAD commit (G-106). 16.8.1 (`docs/audits/pragmatic-review-report-v19.md`, closed `landed` by G-108):
  `assert_verifier_readiness` and `context_packet._blob_at` read the canonical protected source tuple through
  `context_packet.committed_artifact_path` (the exact path when committed, else its `docs/plumbrule/` twin), so a
  `docs/plumbrule/` repository passes `launch-verify`'s `preflight` and `payload`. 16.8.2
  (`docs/audits/pragmatic-review-report-v20.md`, closed `landed` by G-110): `READING_LEAD` also reads the committed
  `` `ref` — From the checkout root run `cmd` `` lead, so `final_readings` derives a consumer guide's required
  readings without a colon after the lead. 16.8.3 (`docs/audits/pragmatic-review-report-v21.md`, closed `landed` by
  G-112): an observation after a closing outcome admits that report's EFFs as entering refs under the scoped EFF's
  checks (the pre-observation closing replay is skipped only for a scoped report's EFF), and
  `_dispatch_binding_errors` reads the bound source tuple through `committed_artifact_path`. Queued for 16.9.0: an
  effect-replan guide rooted in a scoped outcome needs its predecessor head stated, and `scoped_scope_changes` must
  read each card's scope from its own guide.

- **End-to-end delivery-flow gate and evidence retention** (16.7.0;
  `docs/audits/operator-findings-20261023-1707-e2e-delivery-flow-gate.md`, `…-1908-evidence-retention-cleanup.md`,
  `docs/audits/pragmatic-review-report-v10.md`, `…-2127-evidence-cleanup-marker-and-waves-root.md` and their guide; 13 of 13
  cards verified at repair attempt 2, released by G-97). `tests/test_delivery_flow_e2e.py` drives a fixture repository
  through the real `wave_driver.py`/`round_close.py` flow and its rare paths and runs in the published gate (`full`). A
  card whose sole Source is discharged leaves the dirty set; a `not checked` card verified over an unchanged scope is
  scoped-eligible; `launch-outcome` derives captures from close-round records on every route, `--ledger` included.
  `tools/evidence_retention.py list|prune|close` keeps every run a cycle still needs (state files without
  `Evidence status: closed`, open handles, citations, unregenerable checkouts) for both the delivery-evidence and waves
  roots; use it instead of deleting an evidence root by hand. Mid-delivery defects v11..v17 closed `landed`; the Codex
  launcher/server identity compares whole SemVer, prereleases included (v16). The `EFF-nn` decision closure it lacked
  landed in 16.8.0.

- **Consumer routes and pipeline cuts** (16.6.0; `docs/audits/operator-findings-20261022-0930-consumer-routes-and-pipeline-cuts.md` and its guide; 31 of 32 cards
  verified, `IMPL-8` partial with OP-17 discharged by G-66, released by G-67 without a closing outcome). One
  `global-gate-resumption-v1` act continues a `GLOBAL_GATE` stop through `observe`, `resume` and `repair-preflight`.
  `prepare` commits the ledger reservation, so a wave closes in one `close-round` run with no hand commit; the last
  wave's lane is skipped. Delegated close attributes cards from the commit subject's `[IMPL-n]` list and admitted only
  the prefix before a refused card until 16.9.0, which admits a workstream whole or refuses it whole. `launch-verify` derives its inputs and exempts receiptless skipped/failed cards (and `blocked` ones since 16.8.0).
  Writers test only their cards and owned modules; the final gate measures the whole tree. Pipeline defects found
  mid-delivery go through `pragmatic-review` into the version being built (v6..v9, closed `landed` by G-65). Open:
  `resume` keeps a card dirty after its sole finding is discharged, and `launch-outcome` needs a capture per wave of a
  multi-run round; 16.7.0 starts with an end-to-end delivery-flow test as its release gate.

- **Delivery overhead cuts** (operator-approved 2026-10-13;
  `docs/audits/operator-findings-20261013-0618-delivery-overhead-cuts.md` and its guide). A Review
  Cycle ends at a clean verification chain plus achieved closing outcomes: `resume_machine`
  reconciles only the cycle's own refs (an open finding outside the cycle is reported, never
  refused) and owes no terminal; the protected terminal is an operator-requested attestation.
  `wave_driver.py close-round` closes a wave — retain, each writer's captures and `--commit-index`
  commit, the `close` steps, and with `--final` the official gates in a clean shared clone plus the
  cards' readings — and writes `close-round/handover.md` for the next round's fresh orchestrator
  session; `wave_driver.py launch-verify` assembles a protected verifier launch. A `--final` wave
  whose file-owning writers committed nothing ends `wave N: blocked — no writer commit` (exit 3). A writer
  walks only a card whose DoD names a probe. A one- or two-card report whose outcomes are all
  `implemented` admits a standard-tier signer (`report-route --report`). The delegated Codex
  pipeline is launcher, integrator and a fix stage that runs only on the integrator's
  `REMEASUREMENT=FAIL`.

- The asystent-2 repair aligns dirty-card-first instructions with the unchanged oracle, checks
  package/ownership admission early, carries independent measurement adjudications, and admits
  attributed evidence-only repair. Metadata successors retain exact predecessors and spent attempts
  without verdict import. See the [controlled proof](diagnostics/20260920-1728-asystent-cycle-repair.md)
  and `references/package-intake.md`. The actual asystent-2 draft still requires a finite approved
  budget, finalized metadata and a committed package before stock replay; simulation is not admission.

- A `rejected`/`landed` row conflicting with a planned card is now **stripped** from
  `artifact.decisions`, not merely errored. The comment on the discharge path below it already
  stated that rule ("a refusal never doubles as the closure it refuses"); the plain conflict path
  did not apply it. Latent rather than live — both CLI paths fail closed on the error — but fixed.

- **CI is red on every push and has been since at least 2026-08-07** (v7.1.1, v7.2.0, v7.3.0,
  v8.0.0, v9.0.0, v11.0.0). Re-measured 2026-08-25 (`docs/audits/code-review-report-v15.md#CR-01`):
  0 of the newest 20 runs succeeded, latest `2026-08-25T17:32:48Z`. The workflow **file** is
  eliminated as the cause — it parses cleanly under `yaml.safe_load` (`name: tests`, 2 jobs) and its
  record is `state: active`. Every recorded `tests.yml` run concludes `failure` in the same second it
  started, with jobs `total_count: 0` and the check suite's `latest_check_runs_count: 0`;
  check-runs for HEAD is 0. Workflow-scoped, 0 of the newest 40 `tests.yml` runs concluded
  success. **The operator confirmed on 2026-09-09 that Actions billing on this private repository
  is unpaid** (`D-61` in the cycle decision register). This is operator-confirmed cause, not an
  independently measured billing response. The published local gate block is the permanent release
  gate; the operator settled the Python-matrix and force-push-exemption questions on the same fact
  that no CI runs them. No authentication refresh, payment or visibility change is required or
  proposed. Re-read workflow state with the workflow-scoped `gh api
  repos/:owner/:repo/actions/workflows/tests.yml/runs`, never the whole-account `gh run list
  --limit 40 --json conclusion` — that command counts `Dependabot Updates` successes alongside
  `tests.yml` failures and reads 6 successes when `tests.yml` itself has 0. **Green local gates
  therefore do not imply green CI**; run the documented block locally before trusting a merge.

- The retention boundary is **removed** from `references/finding_guard.py`, not documented:
  `RETENTION_PART`, `_admit_deferred`, `_outbound_refs` and `_discover`'s deferred split are gone,
  because the boundary's own operator instruction — move a closed cohort under `archive/` — is
  refused by the module's own immutability guard and could never be carried out. There is no
  retained-out side. Reader:
  `test_the_retention_boundary_is_gone_and_nothing_is_deferred` in `tests/test_finding_guard.py`,
  which asserts the first two names are gone from the module and then that an artifact under
  `archive/` is parsed like any other and its findings reach `open`.

- `tests/test_report_content_contract.py` and `tests/test_gate_reader_scope_contract.py` are
  **prospective** (`D5-A`, round 10 `IMPL-3`): both readers stopped checking the 12 already-committed,
  immutable artifacts that predated the staged-role gate and now bind only new material — no
  baseline file, no rule widened. The whole tree went green with both readers passing at the round's
  result commit `5774972` (`Ran 3023 tests in 297.4s across 59 modules (0 failed)`). A new
  post-rule violation is not a future open decision: the staged-role gate (`### Staged role gate` in
  `references/review-lifecycle.md`) catches it over the report's own staged bytes before commit.
