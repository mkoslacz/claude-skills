# Implementation guide — protected delivery under Antigravity (`agy`): a toolkit-rendered swarm launch plan with writer collection before `kill`, an `antigravity` native record adapter, a `gemini-4-neon-xhigh` judgment floor at four enforcement places, every protected entry point wired to them, and an end-to-end delivery cell in both layouts (OP-01..OP-04)

**Toolkit version:** 16.12.65
**Source:** `docs/audits/operator-findings-20261202-2109-antigravity-delivery.md`
**Generated:** 2026-12-02 22:02 CET
**Severity filter:** low
**Start profile:** default
**Goal doc:** `docs/impl-guides/operator-findings-20261202-2109-antigravity-delivery-impl-guide-20261202-2202-goal.md`
**First guide:** `docs/impl-guides/operator-findings-20261202-2109-antigravity-delivery-impl-guide-20261202-2202.md`
**Parent cycle:** `docs/impl-guides/review-cycle-direct-change-20261202-2202.md`
**Acceptance sweep:** none

## Subject history and triage

This guide plans the four findings of one root, `docs/audits/operator-findings-20261202-2109-antigravity-delivery.md` (`OP-01`..`OP-04`, all `medium`), as six cards in five guide execution waves. The severity filter is `low`, so every finding becomes cards. `OP-01`, `OP-02` and `OP-03` take one card each. `OP-04` takes three cards: the writer-wave and signing steps (IMPL-4), the verifier, outcome-owner and terminal-owner steps (IMPL-5), and the end-to-end cell with the live acceptance (IMPL-6). Each of these cards cites `OP-04`, so `OP-04` closes only when all three verify. `python3 references/finding_guard.py open --root .` at the planning base prints `open findings: 64 / 1949` (`plan/runs/open-base.txt`). Each open ref's finding row was matched against the subject's words (antigravity, agy, gemini, swarm, judgment floor, protected step). Only this root's four refs match (`plan/runs/lineage-open.txt`), so no card carries an extra recurrence Source.

The subject's lineage, walked before any card was written:
- **16.12.64, `docs/audits/operator-findings-20261202-1549-antigravity-runtime.md`.** `OP-01` and `OP-02` landed by `G-436` (`docs/audits/operator-decisions-20261202-1632-agy-landed.md`, delivery commit `b5a8f263`). That release changed `tools/agy_models.py` (the operator model mapping and `PROTECTED_STEPS`), the five entry points' refusals, `references/antigravity-runtime.md` and `install.sh`. Protected delivery under agy was **deferred by decision** (`G-436-Q2`: "this release refuses the protected steps with a named route, and the agy launch and record adapter is the next cycle"). No card for protected delivery was written or executed, so the release is `not attempted` on this subject and counts zero.
- **This root.** It is the deferred next cycle, and it has no guide yet.

**Convergence gate.** Zero attempted cycles carry this subject, so the gate does not fire. **Paperwork gate.** The one prior cycle changed tools and tests, so it is not a paperwork cycle, and the gate does not fire.

This guide proposes nothing `rejected`, `discharged` or `landed` and writes no decision row. **No card needs a decision** (`## Open at planning`).

## Planning base and evidence

- **Base.** The planning base is `a5201df5567332abaf1ef908b476837b904d43cc`, where `version.txt` reads `16.12.65`. The release commit `4315e8b8` (16.12.66) landed on top while this guide was planned. It changes only `version.txt`, `CHANGELOG.md`, `CLAUDE.md` and `docs/current-state-history.md`, so no reading below moves, but it is a gate input and no whole-tree run is reused across it.
- **Trees.** Each tree is a `git clone --shared` under `/Users/botmateusz/workspaces/claude/claude-skills/.plumbrule/tmp.noindex/evidence/c30-next-20261116/agyfull/`, at the planning base:
  - `pclone`: the staged gate and plan admission ran there, over this guide and its Goal doc staged. It is left in place.
  - `pbase`: every base reading, the open set and the context packet.
  - `pstand`: the planner's stand-ins, restored after each run. They are evidence only, and every writer may build differently.
- **Planner folder.** `plan/` is the planner's folder, `…/agyfull/plan/`.
- **Interpreter and environment.** Every command ran from the tree's root under the skills-runtime venv interpreter `/Users/botmateusz/.claude/skills-runtime/bin/python3` (Python 3.14.10), first on `PATH`. `PYTHONPATH` and `VIRTUAL_ENV` were unset (`scripts/env.sh`), `PYTHONDONTWRITEBYTECODE=1` was set, and `PLUMBRULE_HOST_GATE_LOCK` pointed at `…/agyfull/private-host-gate.lock`.
- **Source cells.** `plan/cells.py` extracts each finding's `Read how` command from the committed source into `plan/op-0N-read-how.cmd`, each run through `/bin/sh -c`. It also copies each `Read how` and `Value at emission` cell into this guide byte for byte (`plan/cells.json`). The SHA-256 of each command file:
  - OP-01: `8472370c252d243e91a315987dc0bae23e8d0ae6c828b6f4b7bd3245340aefab`
  - OP-02: `d1075415c559f005d8f0296fe2a8768c0da219e803bcc7f80437d4bbd711e11b`
  - OP-03: `f50455b28701cc95b3e581638032d683597ed02e0db807a76660fb17ef565a52`
  - OP-04: `bccff6c251b75591af2ed11d2667fd4c9239011bfebb28e4f88dd3fbbb3962d5`
- **Record copies (`plan/records/`).** The measured agy records are copied read-only out of `~/.gemini/antigravity-cli`. Nothing was written there.
  - From the coordinator `c2a58e46-…` (E-11) and from `3e2b77c8-…` (E-10): `brain/<cid>/.system_generated/{logs/transcript_full.jsonl, swarm/*, subagents/*}`.
  - From the members `18de7577-…` (alpha, `share`), `1839b997-…` (beta, `inherit`) and `8ebae71b-…` (reviewer, E-10): `brain/<cid>/.system_generated/logs/transcript_full.jsonl`.
  - Each conversation's `conversations/<cid>.db`.
  - The five `conversation_summaries` rows, exported read-only to `conversation_summaries-rows.json`. The whole summaries database was not kept, because it carries unrelated conversations.
  - `plan/records-manifest.sha256` lists all 20 files. Cards derive their fixtures from these copies, never from `~/.gemini`.

### What the base reads

1. **The four source readings** each print their emission value at the planning base (`plan/runs/base-op0N.out`), exit 0:
   - OP-01: `1 0 1`
   - OP-02: `1 0 1 / claude claude-code codex`
   - OP-03: `1 0 1 / None`
   - OP-04: `1 0 1 / launch-verify outcome-owner report-signing terminal-owner writer-wave`
2. **The records carry the four proofs.** `plan/proofs.py` applies OP-02's four proofs to the record copies (`plan/runs/base-proofs-e11.out`, `base-proofs-e10.out`).
   - Results: alpha, beta and reviewer each read authorship, model, unaltered return and single terminal writer `true`. Their efforts read `low`, `medium` and `high` from the ID suffix, and their workspaces `share`, `inherit` and `inherit`.
   - The terminal post is followed in the same planner response by `swarm_wait` and by no other tool call. In alpha's step 6, for example, `tool_calls` is `post_message`, then `swarm_wait`.
   - `plan/runs/base-executor-metadata.out` decodes field `10.1.28` of each `<cid>.db`'s `executor_metadata` with `pbraw.py`. Each value equals that member's `applied_model`, and every `steps` row carries `status` 3.
   - The coordinator transcript holds each `swarm add` call's arguments (`name`, `model`, `workspace`, `brief`) and its result `{"status":"added","name","model","model_display_name","conversation_id","note"}`. The result names no workspace. The workspace is read from the call and from `members.json` `workspace_mode`.
3. **A registry entry alone breaks one reader class and one test** (`pstand`, `plan/standin_registry.py`). An `antigravity` adapter with no reader behind it, plus a `RUNTIME_REGISTRY` row, was run against 11 reader modules, 845 tests (`plan/runs/stand-registry-readers.out`). It reddens exactly 37 tests, all in `tests.test_tier_honouring`.
   - Cause: `TierHonouringFixture.RUNTIME = native_runtimes()[0]`, and `antigravity` now sorts first.
   - `tests.test_round_evidence.RuntimeRegistryTests` fails one assertion, `runtime_family in {'claude', 'codex'}` (`plan/runs/stand-registry-round-evidence.out`).
4. **The floor row and its resolver must change together** (`pstand`, `plan/standin_floor.py`).
   - At the base, `resolve_judgment_route` refuses any table row it does not know. It also requires the table to name exactly `claude-code` and `codex`. So a row added alone refuses every judgment route.
   - The stand-in has a resolver that admits `antigravity` and still requires `claude-code` and `codex`, plus the row `` | `antigravity` | `high` | `default` | ``. With it, OP-03's reading prints `1 0 1 / ('high', 'default')` (`plan/runs/stand-floor-resolver.out`). `codex` stays `('high', 'default')`, and `claude-code` `standard`/`promoted` stays `('standard', 'promoted')`.
   - The historical contract at `ac83fe0d` still resolves `claude-code`, and refuses `antigravity` with `JUDGMENT_ROUTE_UNRESOLVED`. The stand-in passes `tests.test_runtime_execution_contract`, `tests.test_launch_preconditions`, `tests.test_implementation_authorship`, `tests.test_tier_honouring` and `tests.test_protected_runtime_record`: `Ran 653 tests`, OK (`plan/runs/stand-floor-readers.out`).
5. **The row moves recorded context figures** (`plan/runs/stand-row-skill-behaviour.out`). With the row in `references/runtime-execution.md`, `tests.test_skill_behaviour` fails 8 `ContextCostTests` checks, in the families `review`, `delivery` and `memory`, until the figures are re-recorded. The `CLAUDE.md` one-liner prints `(20064, 'review')` for that file, so the row fits under every ceiling (`plan/runs/base-context-oneliner.out`).
   - The one-liner prints `[]` for `tools/agy_models.py`, `tools/protected_runtime_record.py`, `tools/launch_preconditions.py` and `references/antigravity-runtime.md`.
   - It prints `(39444, 'delivery')` for `review-cycle/SKILL.md`, which no card touches.
6. **The context packet.** `python3 tools/context_packet.py build --root . --commit a5201df5567332abaf1ef908b476837b904d43cc` exits 0 with the four requests, and `verify` with the same requests exits 0. Its `full_read_paths` is the source report, which this planner read in full beside the decision register, the code and the records.
7. **Whole-tree baseline.** The 16.12.66 release gate ran at the planning base: `Ran 6484 tests in 749.1s across 163 modules (0 failed)`, `python3 tools/concurrent_test_run.py`, at `a5201df5567332abaf1ef908b476837b904d43cc`, on this host. Its 163 records in `~/.local/state/plumbrule/gate-timings.jsonl` are at `jobs` 18 and `depth` `full`, and every `returncode` is 0.

**Negative controls of the planning readings.** `resolve_judgment_route('codex','high','default')` returns `('high', 'default')` at the base and on the stand-in. The registry stand-in leaves `tests.test_protected_runtime_record` and `tests.test_agy_models` green, so the 37 errors are the fixture's runtime choice and not an adapter defect.

## Triage notes

Decisions this guide relies on, never restated here as decisions:
- `docs/audits/operator-decisions-20261202-2201-op05-and-antigravity-delivery.md`:
  - `G-440-Q1`: the agy coordinator executes a toolkit-generated swarm launch plan, and headless `agy -p` children and ACP stay out.
  - `G-440-Q2`: a writer's `share` work is collected before `kill` and lands through the orchestrator's existing commit route.
  - `G-440-Q3`: a judgment role refuses by name when `gemini-4-neon-xhigh` is unavailable, and never steps below it.
  - `G-440-Q4`: only `gemini-4-neon-xhigh` owns planning, review and verdicts. Neon high, Carbon, Hydrogen and every `claude-*` ID agy lists are refused.
  - `G-441`: the live acceptance runs unattended with `--dangerously-skip-permissions`, only on a sample repository under `.plumbrule/tmp.noindex/`, and the verifier owns it.
- `docs/audits/operator-decisions-20261202-2020-g423-stall-and-consumer-defect-route.md#G-435-Q1`: every new end-to-end cell runs to `cycle_complete` in both layouts, with no `NO_CHAIN_SHAPE` exemption.
- `docs/audits/operator-decisions-20261201-2135-g423-source-defaults.md`:
  - `G-428-Q13`: nothing moves off a delivery skill's mandatory path.
  - `G-428-Q15`: rules reach each role by code-owned inclusion and fail-closed readers.
- `docs/audits/operator-decisions-20261109-2150-x10-executor-act-16128.md#X-10`: economy and standard implementation goes to Codex Luna, and `high` stays with Claude. Every card here is `high`, so every agent runs natively on Claude.
- `docs/audits/operator-decisions-20261202-1632-agy-landed.md#G-436-Q1`: the operator model mapping in `tools/agy_models.py`. No card changes it, and the `table` output stays byte-identical.
- `docs/plumbrule/repo-conventions.md` does not exist. No `tools/*.py` module is created (choice 2 below).
- The planner was launched by a stage brief and does not read the vault. The cycle coordinator owns memory.

**The route, as the cards build it.** The coordinator runs the five protected roles in one agy session, through one toolkit route:
1. **Plan.** At each protected entry point, the toolkit writes an `agy-swarm-launch-plan-v1` into the run directory, instead of a Workflow script or a refusal. The plan lists the exact `swarm{action:"add", name, brief, model, workspace}` calls. The brief is the existing code-owned brief, handed by path and SHA-256. Writers get `share`, and every other role gets `inherit`.
2. **Execute.** The agy coordinator executes the calls.
3. **Collect the writer heads, before `kill`.** For each `share` writer, the toolkit carries the writer's work into the writer worktree that `prepare` provisioned, so close-round integrates it exactly as it integrates a Claude writer's worktree.
4. **Retain, after `kill`.** The toolkit copies and hashes each member's records into an `agy-swarm-collection-v1` record.
5. **Admit.** The `antigravity` adapter reads that record, checks the four proofs, and returns the coordinates and writer rows that admission and close already consume.
6. **Floor the judgment roles.** The verifier, the outcome owner and the terminal owner resolve to the `antigravity` judgment floor, `gemini-4-neon-xhigh`, in the shared ladder.

**Deviations from the source, with reasons.**
1. **`OP-04` is three cards.** The finding's requested outcome covers five entry points and an end-to-end cell. The planner split it by entry point: IMPL-4 takes the writer wave and signing, IMPL-5 takes the verifier, the outcome owner and the terminal owner, and IMPL-6 takes the end-to-end cell and the live acceptance. One agent cannot hold all of it, and the parts share `tools/wave_driver.py`, so they run in ordered waves. Each card removes exactly the `PROTECTED_STEPS` keys whose launch and proof it wires, as `OP-04` requires.
2. **"It replays agy records captured from a live run."** A live run's brief digests, conversation IDs and commits cannot match the test's synthetic repository. So the end-to-end cell renders each role's records from the measured files of E-10 and E-11, committed as IMPL-2's fixtures, with the same keys, nesting, order and field types, and with values bound to the cell's own plan. The live run's own records are exercised by the verifier's live acceptance (IMPL-6, `G-441`), which starts real agy members on a sample repository.
3. **The add result names no workspace** (planning evidence 2). `OP-01` says "a plan whose `add` result names a different model or workspace … refuses that role by name". The workspace is therefore checked against the coordinator's own recorded `swarm add` call and `members.json` `workspace_mode`. The model and the `conversation_id` are checked against the result.
4. **Writers keep the commit-nothing rule.** The existing code-owned writer brief (`wave_driver.brief_instruction`) says "Follow its … commit-nothing rule" (`G-428-Q15`). The collection before `kill` therefore accepts two states:
   - uncommitted changes in the `share` worktree, which are carried byte for byte into the provisioned worktree;
   - a commit on the member's own swarm branch, for which the provisioned worktree is moved to that head.
   In both cases the provisioned worktree's tree equals the `share` worktree's tree before `kill`, and close-round's existing route commits or integrates it. This is how the work "lands through the orchestrator's existing commit route" (`G-440-Q2`), and no agy member ever writes the integration branch.

**Choices the sources left to the planner, taken here and not operator decisions:**
1. **The floor row lives in `references/runtime-execution.md`, as `OP-03` asks.** The table is the one place `resolve_judgment_route` reads, and splitting the floor across two files would give the resolver two sources and break the retained-contract reading. The cost is measured and planned for:
   - **One integration commit.** The row and its resolver must land in one commit (planning evidence 4). That commit stages `references/runtime-execution.md`, which the dispatcher's targeted gate cannot admit (the end-to-end signing cells compare the staged contract with the HEAD contract identity, `REPORT_CONTRACT_IDENTITY`). So wave 2's integration owner lands all of IMPL-3's paths in one commit through `python3 tools/lifecycle_gate_dispatch.py --commit-index --message-file`.
   - **The re-record, immediately after.** The integration owner then runs the two-pass context re-record as separate commits, right after that commit and not at the final close. The reason is measured: the row reddens 8 `tests.test_skill_behaviour` checks (planning evidence 5), and waves 3 and 4 stage `references/antigravity-runtime.md`, a non-`.py` path outside `docs/`. `runs_every_test_module` then runs every module in their gated commits, so a deferred re-record would refuse both waves.
   - **The final close measures.** The final close's full gate measures both.
2. **No new `tools/*.py` module.** The launch plan and collection go into `tools/agy_models.py`, which the `launch pairs` step of `review-cycle/SKILL.md` already claims. The adapter goes into `tools/protected_runtime_record.py`, beside the Claude and Codex adapters. Every `tools/*.py` needs a step claim (`StepOwnershipTests`), so a new module would add bytes to `review-cycle/SKILL.md`, a delivery mandatory-path file (`G-428-Q13`). No card changes that file.
3. **One schema between IMPL-1 and IMPL-2.** The two cards run in parallel. The collection record IMPL-1 writes and IMPL-2 reads is this guide's schema (`## New Patterns This Guide Introduces`), not either card's code. Each implements it from that table, and neither imports the other's new symbols. IMPL-4 is the first card that runs one into the other, and IMPL-5 holds the schema name to one definition.
4. **A member's terminal post is `@coordinator [done] …` or `@coordinator [blocked] …`, exactly once.** `OP-02`'s fourth proof names `[done]`. The toolkit's writer rows carry `complete` and `blocked`, so a blocked agy writer needs an admissible record too. Both words map to those states, and any second terminal post refuses.
5. **The judgment pair under agy is `('gemini-4-neon-xhigh', 'xhigh')`.** The ID carries its effort (E-13), so the effort half is the ID's suffix read through `tools/agy_models.py`'s line vocabulary, and the model half is the whole ID. Every rung at or above the `antigravity` floor resolves to the one ID `agy_models.resolve("opus", "max", listing)` produces. An `agy models` listing without it yields no pair, and the caller refuses naming the floor (`G-440-Q3`).
6. **The `antigravity` catalogue is a saved `agy models` listing.** It is the text file `tools/agy_models.py resolve --models-file` already reads. It is named on the call or the launch context, as a Codex catalogue is.
7. **`codex_wave.py` under an agy orchestrator refuses by its own name.** It names the swarm route instead of dispatching Codex writers from an agy session. That cross-runtime route was not requested, and the source keeps headless launchers out of scope. The refusal no longer reads `PROTECTED_STEPS` (IMPL-4).
8. **One agent per wave, all `high`, native on Claude.** No card qualifies for `standard`, because each one's triage names an architectural change:
   - IMPL-1 builds the launch plan and collection mechanism every agy protected step depends on.
   - IMPL-2 builds a new native record format reader that admission depends on.
   - IMPL-3 rewrites the judgment-floor contract across four modules.
   - IMPL-4 and IMPL-5 rewrite each protected entry point's runtime contract.
   - IMPL-6 builds a new end-to-end seam for a third runtime.
   `X-10` keeps `high` with Claude, so `prepare` passes no executor choice.
9. **Fixture homes.** IMPL-2 owns `tests/fixtures/agy/`, derived from `plan/records/` with conversation content reduced to the fields read. A `<cid>.db` is represented by the bytes of the rows read (`executor_metadata`, `steps.status`), and the test builds a temporary SQLite file from them. IMPL-1's tests carry the few coordinator `add` rows they need inline, copied from `plan/records/`, so the two parallel cards share no fixture path.

Source assumptions carried into the cards:
- `A-01`: drift becomes a refusal. The collection records the agy version, and the adapter refuses a missing file, an unknown key or a disagreeing duplicate by name.
- `A-02`: a refused `add` yields no record and so no proof.
- `A-04`: digests are bound at collection and re-read at admission.

## Open at planning

- **No card needs a decision.** Every binding answer is already in the register (`G-440-Q1`..`Q4`, `G-441`). Each choice above is reported here so that the verifier can hold the cards to it.
- **The round bound** is 20, the coordinator's. The parent plan's `**Budget decision:**` carries it.
- **Integration order across waves:**
  - **Wave 1.** The close commits IMPL-1's and IMPL-2's paths through the ordinary gated route.
  - **Wave 2.** `references/runtime-execution.md` makes the targeted gate unusable, so the integration owner commits all of IMPL-3's paths in one `--commit-index --message-file` commit. Then it runs the two-pass context re-record as two separate commits (`python3 tools/context_budget_rerecord.py apply`, then `apply --advance-provenance`, as `CLAUDE.md`'s gotcha states). No writer runs the re-record.
  - **Waves 3 to 5.** They use the ordinary gated route.
  - **The final close.** Its full gate measures every wave's commits.
- **No `SKILL.md` changes.** `review-cycle/SKILL.md`, `start-impl/SKILL.md`, `impl-verify/SKILL.md` and `references/judgment-routing.md` stay byte-unchanged, so nothing moves on a delivery mandatory path except the one row. A writer that finds a reason to touch one of them reports a deviation and changes nothing.
- **A toolkit defect a card exposes** stops that card `blocked`, naming the defect. No card repairs anything outside its Scope.
- **The release step.** After every card is verified, `version.txt`, `CHANGELOG.md` and `CLAUDE.md`'s `- Version:` line change once, to 16.12.67 (`G-162`, `G-175`). No skill is added, so `./install.sh` links nothing new.
- **Evidence retention.** Run no `evidence_retention.py prune --apply` or `sweep --apply` over `/Users/botmateusz/workspaces/claude/claude-skills/.plumbrule/tmp.noindex/evidence/c30-next-20261116` until the closing outcome is committed. Its `agyfull/` folder holds this guide's evidence, the record copies the fixtures derive from, and the stand-ins the verifier may re-run.
- **`~/.gemini`.** No test reads or writes it. Only the verifier's live acceptance writes there: agy's own records of that run, as `B-09` allows. No card changes `~/.gemini/config/skills`.

**Outside this guide's scope, named so their absence is not read as completion:**
- the other 60 refs `finding_guard.py open` lists at the planning base;
- a headless `agy -p` or ACP launcher;
- an agy member committing to the integration branch;
- reading `thinking_level`;
- any consumer repository.

## Requirement trace

| Source | Production caller and owner | Observable | Integration owner |
|---|---|---|---|
| `docs/audits/operator-findings-20261202-2109-antigravity-delivery.md#OP-01` | The plan renderer, `collect-heads` and `retain` in `tools/agy_models.py` (IMPL-1). They are called by `wave_driver.py prepare`/close-round and by `round_close.py report-kit` (IMPL-4), and by `wave_driver.py launch-verify`/`launch-outcome` and `round_close.py terminal` (IMPL-5). The coordinator executes the rendered calls. | `OP-01`'s reading; IMPL-1's exact-value tests; IMPL-4's and IMPL-5's route tests | Orchestrator integration owner |
| `docs/audits/operator-findings-20261202-2109-antigravity-delivery.md#OP-02` | `AntigravityNativeRecordAdapter` in `ADAPTERS` and the `RUNTIME_REGISTRY` row (IMPL-2). It is read by `round_evidence.py collect`/close-round writer admission and report signing (IMPL-4), and by `protected_runtime_record.py --runtime antigravity`, `preflight` and the terminal owner (IMPL-5). | `OP-02`'s reading; IMPL-2's proof and refusal tests | Orchestrator integration owner |
| `docs/audits/operator-findings-20261202-2109-antigravity-delivery.md#OP-03` | The `antigravity` row, `resolve_judgment_route`, `judgment_pairs_at_or_above`, `_admit_judgment_pair`, `_require_judgment_floor`, the plan's `judgment_model` and the terminal owner's floor reading (IMPL-3). The entry points that call them are wired by IMPL-4 and IMPL-5. | `OP-03`'s reading; IMPL-3's floor tests; IMPL-5's entry-point floor tests | Orchestrator integration owner |
| `docs/audits/operator-findings-20261202-2109-antigravity-delivery.md#OP-04` | Each entry point's agy route with its `PROTECTED_STEPS` key removed: IMPL-4 handles `writer-wave` and `report-signing`, IMPL-5 handles `launch-verify`, `outcome-owner` and `terminal-owner`. `tests/test_agy_delivery_e2e.py` drives them to `cycle_complete` in both layouts (IMPL-6). The verifier runs the live `/review-cycle` under agy. | `OP-04`'s reading; the two `CHAIN_MATRIX` cells; the live acceptance's `"cycle_complete": true` | Orchestrator integration owner; the verifier owns the live run (`G-441`) |

## New Patterns This Guide Introduces

| Pattern | Created by | Location | Used by |
|---------|-----------|----------|---------|
| `agy-swarm-launch-plan-v1`: one JSON per protected role and run. It holds `schema`, `role` (`writer`, `signer`, `verifier`, `outcome-owner`, `terminal-owner`), `run`, `base` (full SHA), `listing_sha256` (the `agy models` listing checked against) and `members[]`. Each member carries `name`, `model` (an agy ID), `workspace` (`share` for writers, `inherit` otherwise), `brief` {`path`, `sha256`}, `add_brief` (the exact board brief text), `add_brief_sha256`, the Claude pair and tier it was translated from, and `call` (the exact `swarm{action:"add", …}` text, which states the operator-model exception). | IMPL-1 | `tools/agy_models.py` | IMPL-3 (floor at the judgment roles), IMPL-4, IMPL-5, IMPL-6 |
| `agy-swarm-collection-v1`: one JSON per member, written by `retain` after `kill`. It holds `schema`, `agy_version`, `plan` {`path`, `sha256`}, `coordinator` (conversation ID) and `member` {`name`, `conversation_id`, `workspace_mode`, `applied_model`, `add_brief_sha256`}. It also holds `head` (a writer's collected tree and head, or `null` for `inherit`), `retained_root`, and `retained` (each retained file's path relative to `retained_root`, mapped to its SHA-256). The retained files are the coordinator's `swarm/members.json`, `swarm/board.jsonl`, `swarm/swarm.json`, `subagents/<cid>.json` and `logs/transcript_full.jsonl`, the member's `logs/transcript_full.jsonl` and `<cid>.db`, and the member's and coordinator's `conversation_summaries` rows exported as JSON. | IMPL-1 writes, IMPL-2 reads | `tools/agy_models.py`; `tools/protected_runtime_record.py` | IMPL-4, IMPL-5, IMPL-6 |
| A third native adapter: the protocol's `read`, `read_verifier`, `read_writers` and `launch_coordinates` over a collection record. Writer rows are keyed by the member's `conversation_id`, as a Claude writer's are by `agentId`. | IMPL-2 | `tools/protected_runtime_record.py` | IMPL-4, IMPL-5, IMPL-6 |
| A third runtime in the judgment ladder, whose rung is one agy ID filtered by a live `agy models` listing. A contract without its row still resolves the other two runtimes. | IMPL-3 | `tools/launch_preconditions.py` | IMPL-1's `judgment_model`, IMPL-5 |

**Note:** IMPL-1 and IMPL-2 create the patterns IMPL-3..IMPL-6 use, and they run first. The schema rows above are the interface the two wave-1 cards share.

## Cards

### IMPL-1: the swarm launch plan and its collection — `tools/agy_models.py` renders one `agy-swarm-launch-plan-v1` per protected role, refuses a mismatched or missing `add` by name, carries each `share` writer's work into its provisioned worktree before `kill`, and retains each member's records as an `agy-swarm-collection-v1` after it

**Source:** `docs/audits/operator-findings-20261202-2109-antigravity-delivery.md#OP-01`
**Severity/Priority:** medium
**Workstream:** A — the swarm launch plan
**Wave:** 1
**Reasoning tier:** high
**Requires:** isolated workspace
**Critical business path:** none — this repository's record declares no running application (`docs/plumbrule/critical-paths.md`)
**Test baseline:** `Ran 6484 tests in 749.1s across 163 modules (0 failed)`, `python3 tools/concurrent_test_run.py`, measured at `a5201df5567332abaf1ef908b476837b904d43cc` on this host by the 16.12.66 release gate. The release commit `4315e8b8` after it is a gate input, so the round's own integrated whole-tree run, at its result commit, is its measurement. modules: `tests.test_agy_models` 0.8 s (16 tests), `tests.test_artifact_layout` 11.8 s (20 tests), `tests.test_lightweight_contract` 14.2 s (130 tests). Read from `~/.local/state/plumbrule/gate-timings.jsonl` at `jobs` 18; the seconds figures are retained only to size the run.

#### Context

Under agy no protected role can be launched (E-04). The swarm skill offers the launch: `swarm{action:"add", name, brief, model, workspace}` (E-09), and a coordinator carries out pinned-model, workspace-isolated adds (E-11).

`kill` deletes a `share` member's worktree and branch, and leaves its commit unreachable (E-17). So the toolkit must take the writer's work before `kill`, and it must read the records after `kill`, when `members.json` reads `KILLED` (E-16).

`tools/agy_models.py` today owns the operator mapping (`resolve`, `live_ids`, `table`) and the refusal. `wave_driver.prepare` already provisions one detached worktree per writer at the exact base (`_provision_worktree`, `_worktree_name`). Close-round already integrates a writer's worktree whether the work is uncommitted or a stacked commit (`test_native_uncommitted`, `test_native_stacked` in `tests/test_delivery_flow_e2e.py`).

Planning evidence 2 records the coordinator's `add` call and result shape. This card builds the mechanism; IMPL-4 and IMPL-5 call it from the entry points.

#### Reading at guide time

`docs/audits/operator-findings-20261202-2109-antigravity-delivery.md#OP-01` — Read how: `python3 -c "import sys,unittest;sys.path.insert(0,'.');r=unittest.TextTestRunner(stream=open('/dev/null','w')).run(unittest.defaultTestLoader.loadTestsFromName('tests.test_agy_launch'));print(r.testsRun,len(r.failures),len(r.errors))"` — from the toolkit root; an exact structural reading of unittest's own result

Value at emission: `1 0 1` at `a1fd28ef`: the module is absent, so the loader's one failed test counts as an error (E-22)

The two lines above are the source cell and its value, verbatim. Re-run at the planning base, the reading prints `1 0 1` (`plan/runs/base-op01.out`). The card moves all three values to `N 0 0` with `N` ≥ 1 by creating `tests.test_agy_launch`. Its target is `N 0 0`. A stand-in module that skips every test prints `N 0 0` too, so the card's exact-value tests in the Definition of Done carry the claim, and the reading only shows that they run green.

#### What to do

1. **The plan.** In `tools/agy_models.py`, render one `agy-swarm-launch-plan-v1` (New Patterns) for a protected role, from the members its caller hands it. Each member arrives with its name, its Claude pair and tier, its brief path and SHA-256, and its workspace kind.
   - **Writer model.** Each writer's model is `resolve(<claude model>, <effort>, listing)`, the existing function, checked against the saved `agy models` listing. An absent ID refuses by name with the existing `AGY_MODEL_ABSENT`.
   - **Judgment model.** The verifier, the outcome owner and the terminal owner take their model from one function, `judgment_model(listing)`. In this card it returns `resolve("opus", "max", listing)`, which is `gemini-4-neon-xhigh`, refusing by name when the listing lacks it. IMPL-3 routes it through the floor.
   - **Signer model.** The signer's model is the pair its caller resolved, translated once.
   - **`add_brief`.** It is the exact text the board will carry. Use the existing code-owned `brief_instruction(path, digest, native=True)` text, plus two sentences: the terminal protocol (post `@coordinator [done] …` or `@coordinator [blocked] …` exactly once, then wait) and the operator-model exception ("The operator asked for this model").
   - **`add_brief_sha256` and `call`.** `add_brief_sha256` is the SHA-256 of `add_brief`. `call` is the exact `swarm{action:"add", name, brief, model, workspace}` text.
   - **Workspace.** A writer's `workspace` is `share`. Every other role's is `inherit`.
2. **`add` checks.** Read each planned member's `swarm add` call and its result from the coordinator's own `logs/transcript_full.jsonl`. The call is a `PLANNER_RESPONSE` `tool_calls` entry, and the result is the next `GENERIC` row's JSON (planning evidence 2). Refuse that role by name in these cases:
   - the call is missing;
   - its `name`, `model`, `workspace` or `brief` differs from the plan;
   - the result's `status` is not `added`, or its `model` differs from the plan;
   - the result carries no `conversation_id`;
   - `members.json` disagrees on `applied_model` or `workspace_mode`.
3. **`collect-heads`, before `kill`.** For each `share` writer, read `members.json` `workspace` and check that it is a worktree of the integration repository, at or descending from the plan's `base`.
   - **Uncommitted work.** If the member left its work uncommitted, carry the tracked edits, deletions and untracked files byte for byte into the writer's provisioned worktree.
   - **Committed work.** If the member committed on its own swarm branch, move the provisioned worktree, detached, to that head.
   - **Refusals.** Refuse by name a head that does not descend from `base`, or both a commit and uncommitted changes, or a member already `KILLED`.
   - **Record.** Record the collected tree hash and head. Create no branch and no hidden ref: the provisioned worktree's own `HEAD` keeps a collected commit reachable after agy deletes its branch.
4. **`retain`, after `kill`.**
   - Refuse a member whose `members.json` `phase` is not `KILLED`, and a `share` writer whose heads were not collected.
   - Copy the files the collection schema names into the run's records directory. Export the member's and the coordinator's `conversation_summaries` rows read-only as JSON; never copy the database.
   - Hash every file, record `agy --version`, and write the `agy-swarm-collection-v1`.
5. **CLI.** Add the subcommands `plan`, `collect-heads` and `retain`. `--records-root` defaults to `~/.gemini/antigravity-cli`, and a test always passes a temporary directory. Keep `resolve`, `table` and every existing output byte-identical.
6. **`references/antigravity-runtime.md`, `## Launch call`.** State the route in this order:
   - the toolkit renders the plan;
   - the coordinator executes its calls in order;
   - `collect-heads` runs before any `kill`;
   - `retain` runs after `kill`.
   Leave `## Protected-step boundary` as it is; IMPL-4 and IMPL-5 shrink it.
7. **`tests/test_agy_launch.py`.** Write exact-value tests for the Definition of Done. The `add` rows the tests need are carried inline, copied from `plan/records/` (the coordinator `c2a58e46-…` steps 1 and 3). Use a temporary Git repository in which a `git worktree add -b swarm-alpha-<hex>` stands in for agy's `share` worktree. If the module enters `tests.artifact_layout.lifecycle_test_population`, place it in `NOT_IN_LANE` with `_OUTSIDE_THE_LANE`.

Reuse:
- `resolve`, `live_ids` and `LINE_EFFORTS` in `tools/agy_models.py`;
- `brief_instruction` and the worktree layout of `prepare` in `tools/wave_driver.py`, imported and never copied;
- the decoder idea of `…/agyfull/pbraw.py`, which this card does not need (IMPL-2 reads the database).

#### Scope
- Files: `tools/agy_models.py`, `references/antigravity-runtime.md`, `tests/artifact_layout.py`
- New files: `tests/test_agy_launch.py`
- Dependencies: none
- Whole-tree readers this change reaches, run by name at integration:
  - `tests.test_agy_models`, whole;
  - `tests.test_artifact_layout`, whole, with `tests.artifact_layout.unplaced_modules(Path('.'))` returning `[]`;
  - `tests.test_lightweight_contract`, whole;
  - `tests.test_lifecycle_path_census.LifecycleSinkCensusTests`;
  - `tests.test_continuous_mode_contract.StepOwnershipTests`.

#### Definition of Done
- [ ] `OP-01`'s reading prints `N 0 0` with `N` ≥ 1 at the round's result commit, where the planning base prints `1 0 1`.
- [ ] **Roles.** For a two-writer wave, the plan holds exactly two members with `workspace` `share`. Each carries the model `resolve` gives its Claude pair against the recorded 2026-12-02 listing: `standard` → `gemini-4-neon-medium`, `high` → `gemini-4-neon-high`. The signer, verifier, outcome-owner and terminal-owner plans each hold exactly one member with `workspace` `inherit`, and the three judgment plans carry `gemini-4-neon-xhigh`.
- [ ] **Brief binding.** Each member's `add_brief` contains its brief path and that brief's SHA-256. `add_brief_sha256` is the SHA-256 of `add_brief`. Its `call` names the same `name`, `model`, `workspace` and brief, and states the operator-model exception.
- [ ] **`add` refusals.** Each of the five `add` refusals in What to do step 2 is one test, and each refuses only its role and names it.
- [ ] **Unlisted model.** A listing without the needed ID refuses before any plan is written, naming the line and effort.
- [ ] **Uncommitted collection.** For a stand-in `share` worktree with uncommitted work, `collect-heads` makes the provisioned worktree's tree hash equal the `share` worktree's tree hash.
- [ ] **Committed collection.** For a stand-in with a commit, the provisioned worktree's `HEAD` equals that commit. After the stand-in worktree and branch are deleted (agy's `kill`), `git cat-file -t <commit>` prints `commit` and `git fsck --unreachable` does not list it.
- [ ] **`collect-heads` refusals.** A non-descendant head, both a commit and uncommitted changes, or a killed member each refuse by name.
- [ ] **`retain`.** It refuses before `kill`. After `kill`, it writes a collection record whose `retained` digests equal the SHA-256 of each retained file. It never copies `conversation_summaries.db`, and only two summaries rows reach the export.
- [ ] **Unchanged outputs.** `python3 tools/agy_models.py table` prints the same 21 lines as at the planning base, and `tests.test_agy_models` passes unchanged.
- [ ] **Unchanged files.** `review-cycle/SKILL.md` is byte-unchanged from the planning base, and no new `tools/*.py` exists. The `CLAUDE.md` context one-liner still prints `[]` for `tools/agy_models.py` and `references/antigravity-runtime.md`.
- [ ] **Readers pass.** The whole-tree readers named in Scope pass at the round's result commit.
- [ ] **Assertion style.** New tests compare exact values with `assertEqual`. A text-presence assertion on `references/antigravity-runtime.md` declares `PROSE_CONTRACT_SUBJECT`.
- [ ] **Lint and types.** `python3 -m ruff format --check` and `python3 -m ruff check` exit 0 over the card's files, and `python3 -m mypy` exits 0.
- [ ] Existing tests pass.
- [ ] New tests cover the change.
- [ ] Local gate block passes.

#### Edge cases
- A `share` writer that added an untracked file has that file in its provisioned worktree, byte for byte.
- A writer that deleted a tracked file has it deleted in its provisioned worktree.
- A `share` worktree that is not a worktree of the integration repository refuses by name: its commit would not be in this object store.
- A plan for a role with zero members refuses by name. An empty swarm launches nothing and proves nothing.
- `retain` run twice for the same member writes no second record: the first one's digests are final.
- A plan rendered at a listing that later loses the ID is not re-checked here. IMPL-3's admission reads the listing the launch recorded.

#### Test scenarios
- **Unit:** two writers at `standard` and `high` give plan models `gemini-4-neon-medium` and `gemini-4-neon-high` and workspaces `share`, `share`. Mapping `standard` to Neon `high` reddens the first.
- **Unit:** an `add` result model `gemini-4-neon-low` for a planned `gemini-4-neon-medium` refuses only that member, naming it and both models.
- **Integration:** in a temporary repository, a stand-in `share` worktree commits, `collect-heads` moves the provisioned worktree, and the stand-in is removed with its branch. The commit is still an object, and close-round's input (the provisioned worktree) holds it.

#### Dependencies
- Blocked by: none
- Blocks: IMPL-3, IMPL-4, IMPL-5, IMPL-6

### IMPL-2: the `antigravity` native record adapter — `AntigravityNativeRecordAdapter` in `ADAPTERS` and `RUNTIME_REGISTRY` reads an `agy-swarm-collection-v1`, proves authorship, model/effort, unaltered return and a single terminal writer, and refuses every disagreement by name

**Source:** `docs/audits/operator-findings-20261202-2109-antigravity-delivery.md#OP-02`
**Severity/Priority:** medium
**Workstream:** B — the agy record adapter
**Wave:** 1
**Reasoning tier:** high
**Requires:** isolated workspace
**Critical business path:** none — this repository's record declares no running application (`docs/plumbrule/critical-paths.md`)
**Test baseline:** `Ran 6484 tests in 749.1s across 163 modules (0 failed)`, `python3 tools/concurrent_test_run.py`, measured at `a5201df5567332abaf1ef908b476837b904d43cc` on this host by the 16.12.66 release gate; the round's own integrated whole-tree run is its measurement. modules: `tests.test_protected_runtime_record` 11.6 s (79 tests), `tests.test_tier_honouring` 5.5 s (89 tests), `tests.test_round_evidence` 138.7 s (234 tests). Read from `~/.local/state/plumbrule/gate-timings.jsonl` at `jobs` 18; the seconds figures are retained only to size the run.

#### Context

`ADAPTERS` registers `claude`, `claude-code` and `codex` only (E-05), so no protected tool can admit `antigravity`. Yet agy writes every record the four proofs need (E-12..E-16).

`plan/proofs.py` applies all four proofs to the copied records and they hold for alpha, beta and reviewer (planning evidence 2). The measured nuances:
- The terminal post is followed only by `swarm_wait`, in the same planner response.
- The `add` result names no workspace.
- The effort exists only in the ID suffix and label; `thinking_level` is the safety monitor's setting (C-02).

`RUNTIME_REGISTRY` in `tools/round_evidence.py` is hand-written, and its docstring says a new runtime is "a native adapter plus one row". Registering a runtime moves `native_runtimes()[0]`, which `TierHonouringFixture` uses as its runtime: 37 errors (planning evidence 3). `RuntimeRegistryTests` also pins the runtime family set: 1 failure.

Some `RuntimeEntry` reads branch two ways, for example `runtime_family == "codex"` with Claude otherwise, or `pair_source == "arguments"` with `argv` otherwise. A third value would silently take another runtime's branch. Examples are in `tools/round_evidence.py` (`launch_pair`'s `pair_source` branch and the `runtime_family` reads near 3707, 4199 and 4272) and in `tools/delegated_routing.py` (the `catalogue_probe` read near 860).

#### Reading at guide time

`docs/audits/operator-findings-20261202-2109-antigravity-delivery.md#OP-02` — Read how: `python3 -c "import sys,unittest;sys.path.insert(0,'.');r=unittest.TextTestRunner(stream=open('/dev/null','w')).run(unittest.defaultTestLoader.loadTestsFromName('tests.test_agy_native_records'));from tools.protected_runtime_record import native_runtimes as n;print(r.testsRun,len(r.failures),len(r.errors),'/',' '.join(n()))"` — from the toolkit root; unittest's own result and the registry's own sorted names

Value at emission: `1 0 1 / claude claude-code codex` at `a1fd28ef` (E-22)

The two lines above are the source cell and its value, verbatim. Re-run at the planning base, the reading prints `1 0 1 / claude claude-code codex` (`plan/runs/base-op02.out`). The card moves the test triple to `N 0 0` and the registry half to `antigravity claude claude-code codex`. Its target is `N 0 0 / antigravity claude claude-code codex`. The second half is the card's own `ADAPTERS` key, so it is no control. The proofs are carried by the exact-value tests below.

#### What to do

1. **The adapter.** In `tools/protected_runtime_record.py`, add `AntigravityNativeRecordAdapter(_NativeRecordAdapter)`, runtime `antigravity`, label `Antigravity`. Its native path is an `agy-swarm-collection-v1` (New Patterns). Implement the schema from that table, and import no new symbol from `tools/agy_models.py`, because IMPL-1 writes it in the same wave.
   - Re-hash every retained file.
   - Refuse by name: an unknown schema, an unknown or missing key, a missing file, and a digest mismatch.
2. **The four proofs.** Each disagreement refuses by name.
   - **Authorship.** The member's summaries row has `parent_conversation_id` equal to the record's `coordinator`, `nesting_depth` 1 and `agent_name` equal to the member. Its step-1 `SYSTEM_MESSAGE` names `sender=<coordinator>` and carries the board brief verbatim, with "recorded on the board as #<seq> for @<name>". Exactly one board row of `kind` `brief` addresses `@<name> `, and the SHA-256 of its text after that prefix equals `member.add_brief_sha256`.
   - **Model and effort.** The model is one value, agreed by all of these: `members.json` `applied_model`, `desired_model`, every `PLANNER_RESPONSE` `model`, and `executor_metadata` field `10.1.28`. Read that field with a schema-less protobuf read of that field only, as a cross-check. The effort is the ID's suffix, admitted only when the ID is `gemini-4-<line>-<effort>` with `<effort>` in that line's offered levels (`agy_models.LINE_EFFORTS`, read-only). A `claude-*` or `gemini-pro-orchestrator*` ID refuses. Never read `thinking_level`.
   - **Unaltered return.** The member made exactly one terminal `post_message`, and exactly one board row is by that agent. The two texts are equal byte for byte. Never read the coordinator's reply or its `read_board` output.
   - **Single terminal writer.** The terminal post begins `@coordinator [done]` or `@coordinator [blocked]`. After it there is no tool call except `swarm_wait`. `members.json` reads `phase` `KILLED` and `killed` `true`, `subagents/<cid>.json` reads `SUBAGENT_STATE_KILLED`, and the summaries row reads `killed` 1.
3. **Returned values.**
   - `accepted_model` is the agreed ID, and `accepted_effort` is its suffix.
   - `no_history_run_id` is the member's `conversation_id`, and `issued_at` is the member's first step's `created_at`.
   - A writer row has `owner` = `conversation_id`, `joined_at` = the terminal post's `created_at`, and `terminal_state` `complete` (`[done]`) or `blocked` (`[blocked]`), in the existing writer-row shape.
   - `calibrated_tier` and `launch_calibration` keep the base class's "no route".
4. **Registration.** Add `"antigravity"` to `ADAPTERS` and one `RuntimeEntry` to `RUNTIME_REGISTRY`.
   - Values: `runtime_family` `antigravity`, `pair_source` `swarm`, `catalogue_probe` `agy models`, `label` `Antigravity`.
   - `advisory_section` is the Step 1 pointer that `references/runtime-execution.md` already carries: ``Under `agy`, read: `references/antigravity-runtime.md` ``.
   - `capabilities` are the ones the measured route proves.
   - Every branch on `runtime_family` or `pair_source` in `tools/round_evidence.py` and `tools/delegated_routing.py` either names `antigravity`/`swarm` or refuses it by name. None takes another runtime's branch.
5. **Reader fixes the registration forces** (relation 3, measured):
   - `TierHonouringFixture` names the runtime its records are written in, the Claude alias, instead of `native_runtimes()[0]`.
   - `RuntimeRegistryTests.test_every_entry_declares_the_properties_a_launch_reads` admits the `antigravity` family and the `swarm` pair source by name. Every other property it reads stays as strict.
6. **Fixtures, `tests/fixtures/agy/`.** Derive them from `plan/records/`.
   - The cases: the E-11 coordinator with alpha (`share`) and beta (`inherit`), and the E-10 coordinator with reviewer.
   - Reduce conversation content to the fields read.
   - A `<cid>.db` is carried as the bytes of the `executor_metadata` and `steps` rows read, and the test builds a temporary SQLite file from them.
   - No fixture path component exceeds the 229-byte ceiling.
7. **`tests/test_agy_native_records.py`.** Write exact-value tests for the Definition of Done. Each refusal is planted in a temporary copy of a fixture, never in the committed fixture. The module builds no Git fixture, so it stays outside `tests.artifact_layout.lifecycle_test_population`.

Reuse:
- `_NativeRecordAdapter._read` and its coordinate order;
- `_merge_writers`;
- `ProtectedAdmissionError`;
- the decoding approach of `…/agyfull/pbraw.py`, for one field only.

#### Scope
- Files: `tools/protected_runtime_record.py`, `tools/round_evidence.py`, `tools/delegated_routing.py`, `tests/test_tier_honouring.py`, `tests/test_round_evidence.py`
- New files: `tests/test_agy_native_records.py`, `tests/fixtures/agy/`
- Dependencies: none
- Whole-tree readers this change reaches, run by name at integration:
  - `tests.test_protected_runtime_record`, whole;
  - `tests.test_tier_honouring`, whole;
  - `tests.test_round_evidence.RuntimeRegistryTests`;
  - `tests.test_agy_models`, whole;
  - `tests.test_admission_parity_census`, whole;
  - `tests.test_runtime_execution_contract`, whole;
  - `tests.test_launch_preconditions`, whole;
  - `tests.test_delegated_routing`, whole;
  - `tests.test_wave_driver_routes`, whole;
  - `tests.test_report_content_contract_2`, whole;
  - `tests.test_lifecycle_path_census.LifecycleSinkCensusTests`;
  - `tests.test_lightweight_contract`, whole;
  - `tests.test_artifact_layout`, whole.

#### Definition of Done
- [ ] `OP-02`'s reading prints `N 0 0 / antigravity claude claude-code codex` with `N` ≥ 1 at the round's result commit, where the planning base prints `1 0 1 / claude claude-code codex`.
- [ ] **Fixtures admit.** `read` on each of the three fixture members returns:
  - alpha: model `gemini-4-neon-low`, effort `low`, run ID `18de7577-5d22-4cee-b6f5-dad1b0100590`, and one writer row with `terminal_state` `complete`;
  - beta: model `gemini-4-neon-medium`, effort `medium`;
  - reviewer: model `gemini-4-neon-high`, effort `high`.
  `read_verifier` returns exactly the four verifier coordinates, and `read_writers` returns exactly the writers.
- [ ] **Authorship refusals.** Each refuses by name: a different parent, a step-1 sender that is not the coordinator, a board brief whose digest differs from `add_brief_sha256`, two brief rows for one member, and a missing brief row.
- [ ] **Model refusals.** Each refuses by name: one `PLANNER_RESPONSE` with another model, a `10.1.28` value that differs, `applied_model` ≠ `desired_model`, a `claude-opus-5-5-high` ID, and a `gemini-pro-orchestrator-neon` ID. No code path of the adapter reads `thinking_level`: `grep -n thinking_level tools/protected_runtime_record.py` prints nothing.
- [ ] **Return refusals.** Each refuses by name: a board return differing by one byte from the member's post, a second post by the member, and a missing board row.
- [ ] **Terminal refusals.** Each refuses by name: a member not `KILLED`, a tool call other than `swarm_wait` after the terminal post, two terminal posts, and a post with neither `[done]` nor `[blocked]`.
- [ ] **Blocked writer.** A `[blocked]` post yields `terminal_state` `blocked`.
- [ ] **Collection refusals.** Each refuses by name: a retained file changed by one byte after collection, an unknown schema, and an unknown key.
- [ ] **Registry.** `native_runtimes()` returns `('antigravity', 'claude', 'claude-code', 'codex')`. `round_evidence.registered_runtime('antigravity').runtime_family` is `antigravity`. Every `RUNTIME_REGISTRY` branch named in What to do step 4 has a test proving that `antigravity` takes its own branch or a named refusal.
- [ ] **`tests.test_tier_honouring` passes whole**, with its fixture naming the Claude alias. **`RuntimeRegistryTests` passes**, with only the family and pair-source sets widened.
- [ ] **Unchanged files.** `tools/agy_models.py`, `review-cycle/SKILL.md` and `references/runtime-execution.md` are byte-unchanged from the planning base.
- [ ] **Readers pass.** The whole-tree readers named in Scope pass at the round's result commit.
- [ ] **Assertion style.** New tests compare exact values with `assertEqual`.
- [ ] **Lint and types.** `python3 -m ruff format --check` and `python3 -m ruff check` exit 0 over the card's files, and `python3 -m mypy` exits 0.
- [ ] Existing tests pass.
- [ ] New tests cover the change.
- [ ] Local gate block passes.

#### Edge cases
- A member that never posted refuses as "no terminal post", not as a model disagreement.
- An `inherit` member's collection record with `head` `null` is admitted as a verifier. A writer row needs a `share` member.
- A collection whose retained summaries export holds a third row refuses: only the member's and the coordinator's rows are read.
- `claude` and `claude-code` adapters and their tests are untouched: the Claude and Codex fixtures of `tests.test_protected_runtime_record` give the same results.
- A board brief with a trailing newline that the member's step 1 lacks refuses: the comparison is byte-exact, with no normalisation.

#### Test scenarios
- **Unit:** `read` on alpha → `{'accepted_model': 'gemini-4-neon-low', 'accepted_effort': 'low', …}`. Reading the effort from the label `Gemini 4 Neon (Low)` instead would not redden this, so a second case plants a label of `(High)` with the ID `low` and expects effort `low`.
- **Unit:** the board return for alpha altered in one character → a refusal naming "unaltered return" and the member.
- **Integration:** `round_evidence.registered_runtime('antigravity')` and `protected_runtime_record.read_launch_coordinates('antigravity', <collection>)` both resolve through the registry, with no literal runtime comparison.

#### Dependencies
- Blocked by: none
- Blocks: IMPL-4, IMPL-5, IMPL-6

### IMPL-3: the `antigravity` judgment floor — one `references/runtime-execution.md` row (`high`/`default`) resolved to `gemini-4-neon-xhigh` against a live `agy models` listing, and enforced at preflight, at a new admission, before a plan's `swarm add`, and in the terminal owner's reading

**Source:** `docs/audits/operator-findings-20261202-2109-antigravity-delivery.md#OP-03`
**Severity/Priority:** medium
**Workstream:** C — the agy judgment floor
**Wave:** 2
**Reasoning tier:** high
**Critical business path:** none — this repository's record declares no running application (`docs/plumbrule/critical-paths.md`)
**Test baseline:** `Ran 6484 tests in 749.1s across 163 modules (0 failed)`, `python3 tools/concurrent_test_run.py`, measured at `a5201df5567332abaf1ef908b476837b904d43cc` on this host by the 16.12.66 release gate; the round's own integrated whole-tree run is its measurement. modules: `tests.test_launch_preconditions` 22.5 s (133 tests), `tests.test_terminal_owner` 225.6 s (47 tests), `tests.test_skill_behaviour` 11.3 s (296 tests). Read from `~/.local/state/plumbrule/gate-timings.jsonl` at `jobs` 18; the seconds figures are retained only to size the run.

#### Context

`resolve_judgment_route('antigravity', …)` raises `JUDGMENT_ROUTE_UNRESOLVED` (E-06): the table in `## Independent judgment routing` names `claude-code` and `codex` only. `resolve_judgment_route` also requires the table to name exactly those two, so the row and the resolver must change together (planning evidence 4).

The floor is enforced in these places today (E-07):
- `_admit_judgment_pair` (preflight);
- `_require_judgment_floor` (a new admission);
- `protected_codex.protected_pair`;
- the terminal owner's `_launched_pair_allowed`/`_launch_floor_pairs`.

The terminal owner reads a runtime two ways: `_floor_runtime` and `_resolved_pair` map every non-Codex family to `claude-code`, so an `antigravity` owner would be judged on Claude's ladder.

`implementation_authorship._signer_floor` resolves the route under a report's retained contract. So a contract without the new row must keep resolving `claude-code` and `codex`, as the stand-in measured.

`G-440-Q3` and `G-440-Q4` fix the floor's content: only `gemini-4-neon-xhigh`, refused by name when unlisted.

#### Reading at guide time

`docs/audits/operator-findings-20261202-2109-antigravity-delivery.md#OP-03` — Read how: `python3 -c "import sys,unittest;sys.path.insert(0,'.');exec('def C(f,*a):\n try:\n  return f(*a)\n except Exception:\n  return None');r=unittest.TextTestRunner(stream=open('/dev/null','w')).run(unittest.defaultTestLoader.loadTestsFromName('tests.test_agy_judgment_floor'));from tools.launch_preconditions import resolve_judgment_route as j;print(r.testsRun,len(r.failures),len(r.errors),'/',C(j,'antigravity','high','default'))"` — from the toolkit root; unittest's own result and the resolver's own return value

Value at emission: `1 0 1 / None` at `a1fd28ef`: the resolver raises `JUDGMENT_ROUTE_UNRESOLVED`; for `codex` the same call returns `('high', 'default')` (E-06, E-22)

The two lines above are the source cell and its value, verbatim. Re-run at the planning base, the reading prints `1 0 1 / None` (`plan/runs/base-op03.out`). The card moves the triple to `N 0 0` and the resolver half to `('high', 'default')`, which the stand-in prints (`plan/runs/stand-floor-resolver.out`). Its target is `N 0 0 / ('high', 'default')`. The negative control is the same call for `codex`, which stays `('high', 'default')` at the base and on the stand-in, outside this card's movement. The four enforcement places are carried by the exact-value tests below.

#### What to do

1. **The row and the resolver, together.**
   - Add one row to `## Independent judgment routing` in `references/runtime-execution.md`: `` | `antigravity` | `high` | `default` | ``.
   - Make `resolve_judgment_route` accept `antigravity` while still requiring `claude-code` and `codex`. A contract without the `antigravity` row resolves those two exactly as before, and refuses `antigravity` by name.
   - `_calibrated_profile` leaves an `antigravity` profile as asked.
   - No other byte of `references/runtime-execution.md` changes.
2. **The ladder.** `judgment_pairs_at_or_above('antigravity', floor, contract, catalogue=<listing>)` returns `[('gemini-4-neon-xhigh', 'xhigh')]` when the listing offers that ID, for every rung at or above the floor.
   - The listing is the text of a saved `agy models` output, read through `agy_models.live_ids`.
   - The ID comes from `agy_models.resolve("opus", "max", listing)`.
   - An absent ID returns `[]`, and the caller refuses naming the floor (`G-440-Q3`).
   - A missing listing refuses by name, as a Codex ladder without its catalogue does.
3. **Preflight and admission.** In `tools/protected_runtime_record.py`:
   - `_admit_judgment_pair` reads an `antigravity` call's or context's `catalogue` as that listing. It admits only a pair the ladder returns, and refuses Neon high, every Carbon and Hydrogen ID, and every `claude-*` ID agy lists (`G-440-Q4`).
   - `_require_judgment_floor` requires that catalogue for a new `antigravity` admission and applies the same membership.
   - `floor_efforts` treats an `antigravity` rung as an exact pair.
   - The `ANTIGRAVITY_PROTECTED_STEP` refusals stay in place; IMPL-5 removes them.
4. **Before the `swarm add`.** Route IMPL-1's `judgment_model(listing)` in `tools/agy_models.py` through that ladder at today's `antigravity` floor. A judgment-role plan for a listing without the floor ID, or for a requested model below it, refuses before any plan file is written.
5. **The terminal owner.** In `tools/terminal_owner.py`:
   - `_floor_runtime` and `_resolved_pair` name `antigravity` explicitly, and no family falls through to Claude.
   - A new agy terminal owner resolves to the floor ID.
   - `_launched_pair_allowed` reads a retained `antigravity` owner at the floor it launched under, through the same ladder and the listing its launch recorded.
   - `_launch_floor_pairs`'s historical contract `667c1719…` has no `antigravity` row, so the current floor is read there, and the retained reading stays as it is for `claude-code` and `codex`.
6. **`references/antigravity-runtime.md`, `## Step 2 under Antigravity`.** Add one sentence: planning, review and verdict owners resolve to the floor `gemini-4-neon-xhigh` only, refused by name when unlisted.
7. **`tests/test_agy_judgment_floor.py`.** Write exact-value tests at each of the four places, calling the functions each place uses. IMPL-5 adds the entry-point-level tests once the refusals go.

Reuse:
- `JUDGMENT_LADDER`, `judgment_strength`, `_markdown_cells`, `floor_efforts`, `_floor_listing`;
- `agy_models.resolve` and `agy_models.live_ids`;
- `LIVE_LISTING` in `tests/test_agy_models.py`, as the recorded listing.

#### Scope
- Files: `tools/launch_preconditions.py`, `tools/protected_runtime_record.py`, `tools/terminal_owner.py`, `tools/agy_models.py`, `references/runtime-execution.md`, `references/antigravity-runtime.md`
- New files: `tests/test_agy_judgment_floor.py`
- Dependencies: none
- Whole-tree readers this change reaches, run by name at integration:
  - `tests.test_launch_preconditions`, whole;
  - `tests.test_protected_runtime_record`, whole;
  - `tests.test_runtime_execution_contract`, whole;
  - `tests.test_implementation_authorship`, whole;
  - `tests.test_tier_honouring`, whole;
  - `tests.test_delegated_routing`, whole;
  - `tests.test_protected_codex_guards`, whole;
  - `tests.test_protected_codex_flow`, whole;
  - `tests.test_terminal_owner.TerminalOwnerTests`;
  - `tests.test_agy_models`, whole;
  - `tests.test_agy_launch`, whole;
  - `tests.test_skill_behaviour.ContextCostTests`, after the integration owner's re-record;
  - `tests.test_lightweight_contract`, whole.

#### Definition of Done
- [ ] `OP-03`'s reading prints `N 0 0 / ('high', 'default')` with `N` ≥ 1 at the round's result commit, where the planning base prints `1 0 1 / None`.
- [ ] **Routes.**
  - `resolve_judgment_route('antigravity', 'standard', 'promoted')` returns `('high', 'default')`.
  - `resolve_judgment_route('codex', 'high', 'default')` returns `('high', 'default')`.
  - `resolve_judgment_route('claude-code', 'standard', 'promoted')` returns `('standard', 'promoted')`.
  - Under the historical contract at `ac83fe0d087a945a6fe96ba6f4a0c1573eb563ef`, `claude-code` still returns `('standard', 'promoted')`, and `antigravity` raises `JUDGMENT_ROUTE_UNRESOLVED`.
- [ ] **The ladder.** With the recorded listing, `judgment_pairs_at_or_above('antigravity', ('high', 'default'), contract, catalogue=listing)` equals `[('gemini-4-neon-xhigh', 'xhigh')]`. With the listing minus that row, it equals `[]`, and the preflight refusal names the floor `high/default`.
- [ ] **Refused owners.** At preflight (`_admit_judgment_pair`) and at a new admission (`_require_judgment_floor`), each of these is refused with the pair named:
  - `gemini-4-neon-high`/`high`;
  - `gemini-4-carbon-high`/`high`;
  - `gemini-4-hydrogen-xhigh`/`xhigh`;
  - `claude-opus-5-5-high`/`high`.
  `gemini-4-neon-xhigh`/`xhigh` is admitted at both.
- [ ] **Before the add.** A judgment-role plan refuses before writing a file: at a listing without `gemini-4-neon-xhigh`, and for a requested `gemini-4-neon-high`.
- [ ] **The terminal owner.** For an `antigravity` context, `_floor_runtime` returns `antigravity`, and `_launched_pair_allowed` admits `('gemini-4-neon-xhigh', 'xhigh')` and refuses `('gemini-4-neon-high', 'high')`. The existing Claude and Codex terminal-owner floor tests keep their results.
- [ ] **One changed line.** `git diff a5201df5567332abaf1ef908b476837b904d43cc -- references/runtime-execution.md` shows exactly one added line, the row, and no removed line.
- [ ] **Unchanged outputs.** `python3 tools/agy_models.py table` prints the same 21 lines as at the planning base.
- [ ] **Readers pass.** The whole-tree readers named in Scope pass at the round's result commit. `tests.test_skill_behaviour` passes after the integration owner's two-pass re-record, which no writer runs.
- [ ] **Assertion style.** New tests compare exact values with `assertEqual`.
- [ ] **Lint and types.** `python3 -m ruff format --check` and `python3 -m ruff check` exit 0 over the card's files, and `python3 -m mypy` exits 0.
- [ ] Existing tests pass.
- [ ] New tests cover the change.
- [ ] Local gate block passes.

#### Edge cases
- A listing that offers `gemini-4-neon-xhigh` only under another label still admits it: membership is by the first tab field (`live_ids`), never the label.
- A listing with a header line and no tab rows is a listing without the ID, and refuses naming the floor. It is not unreadable.
- An `antigravity` launch context naming a Codex `model/list` file as its catalogue refuses by name. It is not an `agy models` listing.
- The `standard`/`default` input still floors up to `('high', 'default')` for `antigravity`. It is never refused as "no rung".

#### Test scenarios
- **Unit:** `judgment_pairs_at_or_above` for `antigravity` with the full recorded listing → exactly one pair. Removing `gemini-4-neon-xhigh` from the listing → `[]`. Falling back to `gemini-4-neon-high` reddens the second case.
- **Unit:** each of the four refused owner pairs at both places → a refusal naming the pair and `high/default`.
- **Integration:** a terminal-owner context with `execution_runtime` `antigravity` reads its floor through `_floor_runtime`. Mapping it to `claude-code` reddens the test.

#### Dependencies
- Blocked by: IMPL-1
- Blocks: IMPL-4, IMPL-5, IMPL-6

### IMPL-4: the agy route at the writer wave and at report signing — `wave_driver.py prepare` and close-round, and `round_close.py report-kit`/`report-route`, run through the swarm plan, the collection and the adapter, and `writer-wave` and `report-signing` leave `PROTECTED_STEPS`

**Source:** `docs/audits/operator-findings-20261202-2109-antigravity-delivery.md#OP-04`
**Severity/Priority:** medium
**Workstream:** D — the agy writer and signer route
**Wave:** 3
**Reasoning tier:** high
**Critical business path:** none — this repository's record declares no running application (`docs/plumbrule/critical-paths.md`)
**Test baseline:** `Ran 6484 tests in 749.1s across 163 modules (0 failed)`, `python3 tools/concurrent_test_run.py`, measured at `a5201df5567332abaf1ef908b476837b904d43cc` on this host by the 16.12.66 release gate; the round's own integrated whole-tree run is its measurement. modules: `tests.test_wave_driver` 147.5 s (183 tests), `tests.test_wave_driver_2` 235.1 s (118 tests), `tests.test_codex_wave` 81.9 s (75 tests), `tests.test_report_kit` 1.2 s (15 tests). Read from `~/.local/state/plumbrule/gate-timings.jsonl` at `jobs` 18; the seconds figures are retained only to size the run.

#### Context

`wave_driver.py prepare --orchestrator-runtime antigravity`, `codex_wave.py --orchestrator-runtime antigravity` and `round_close.py report-kit`/`report-route --runtime antigravity` refuse before dispatch, with `ANTIGRAVITY_PROTECTED_STEP` (`PROTECTED_STEPS` keys `writer-wave` and `report-signing`).

`prepare`'s `--orchestrator-runtime` today belongs to the delegated Codex pipeline, together with `--executor-choice` and `--cycle-invocation`. Report routes resolve a drafter and a signer through `implementation_authorship.resolve_route`. The signer is floored by `_signer_floor`, through `resolve_judgment_route` (IMPL-3 gives it an `antigravity` row).

After waves 1 and 2, the plan, the collection, the adapter and the floor exist. Nothing calls them from these entry points yet. `OP-04` requires each key to leave only together with the launch and proof that admit its step.

#### Reading at guide time

`docs/audits/operator-findings-20261202-2109-antigravity-delivery.md#OP-04` — Read how: `python3 -c "import sys,unittest;sys.path.insert(0,'.');r=unittest.TextTestRunner(stream=open('/dev/null','w')).run(unittest.defaultTestLoader.loadTestsFromName('tests.test_agy_delivery_e2e'));import tools.agy_models as m;print(r.testsRun,len(r.failures),len(r.errors),'/',' '.join(sorted(getattr(m,'PROTECTED_STEPS',{}))) or 'none')"` — from the toolkit root; unittest's own result and the module's own key set

Value at emission: `1 0 1 / launch-verify outcome-owner report-signing terminal-owner writer-wave` at `a1fd28ef` (E-04, E-22)

The two lines above are the source cell and its value, verbatim. Re-run at the planning base, the reading prints `1 0 1 / launch-verify outcome-owner report-signing terminal-owner writer-wave` (`plan/runs/base-op04.out`). This card moves the key half to `launch-verify outcome-owner terminal-owner`, by removing `report-signing` and `writer-wave`. It leaves the test triple at `1 0 1`, because `tests.test_agy_delivery_e2e` is IMPL-6's. `OP-04`'s target, `N 0 0 / none`, is reached by IMPL-5 and IMPL-6. This card's own movement is read by its route tests and by the key half.

#### What to do

1. **The writer wave.** `wave_driver.py prepare --orchestrator-runtime antigravity`, without an executor choice, is the agy writer route.
   - **What it renders.** It renders every brief exactly as for a Claude writer: same `render_brief`, same code-owned inclusion, same provisioned worktree. In place of the Workflow launch script, it writes the IMPL-1 plan with role `writer`.
   - **Models.** Each writer's model is the card tier's Claude pair (Step 2 and the advisory calibration, `claude_models` evidence as today) translated once through `agy_models.resolve` against a saved `agy models` listing passed by a new `--agy-models` path.
   - **No mixing.** The delegated Codex pipeline's three flags stay one choice, and passing them with `antigravity` refuses by name.
2. **Close-round.** For an agy run:
   - read each writer's collection record through the adapter (`read_writers`), at the same place the Claude route reads retained Workflow transcripts;
   - integrate the provisioned worktrees `collect-heads` filled, through close-round's existing commit route;
   - refuse by name a writer without a collection record, and a collection whose `head` tree differs from its provisioned worktree's tree.
   `tools/round_evidence.py`'s collect/admitted-state route takes the `antigravity` adapter through `registered_runtime`, never through a literal.
3. **Report signing.**
   - `round_close.py report-route --runtime antigravity` resolves each role exactly as under `claude-code`, then translates the pair once. The signer's floor resolves through `resolve_judgment_route('antigravity', …)`, so outside the single-author class it is `gemini-4-neon-xhigh`.
   - `report-kit --runtime antigravity` writes an IMPL-1 plan with role `signer` (and a drafter member where the Claude route has one) in place of the Workflow script.
   - `round_close.py report` admits the signer's collection record through the adapter.
   - `REPORT_CONTRACT_IDENTITY` binds the runtime contract exactly as for the other runtimes.
4. **`codex_wave.py`.** Under `--orchestrator-runtime antigravity` it refuses by its own name, naming `wave_driver.py prepare --orchestrator-runtime antigravity` as the agy writer route. It no longer calls `protected_step_refusal`.
5. **Remove the keys.** Delete `writer-wave` and `report-signing` from `PROTECTED_STEPS`. Delete their uses at `wave_driver.main`'s `PROTECTED_STEP_BY_COMMAND` (`prepare`) and at `round_close.main`. Delete the two rows from `references/antigravity-runtime.md` `## Protected-step boundary`, and add one line naming the route those steps now take.
6. **Tests.**
   - In `tests/test_agy_models.py`, replace `ProtectedStepRefusalTests.test_writer_wave_prepare`, `test_codex_writer_wave` and `test_report_kit_and_report_route` with tests of the route that now admits those steps. This replacement is `OP-04`'s requirement, not a weakening.
   - Keep the other six tests of `ProtectedStepRefusalTests` unchanged.
   - Put the route tests in `tests/test_agy_routes.py`, and place it in `tests/artifact_layout.py` `NOT_IN_LANE` with `_OUTSIDE_THE_LANE` when it enters the population.

Reuse:
- `render_brief`, `brief_instruction`, `_provision_worktree` and close-round's native uncommitted and stacked routes;
- `implementation_authorship.resolve_route`;
- IMPL-1's plan, `collect-heads` and `retain`;
- IMPL-2's adapter, through `registered_runtime`;
- IMPL-3's floor.
The collection schema name gets its single definition in IMPL-5 (its step 6). This card adds no second definition.

#### Scope
- Files: `tools/wave_driver.py`, `tools/codex_wave.py`, `tools/round_close.py`, `tools/implementation_authorship.py`, `tools/report_kit.py`, `tools/round_evidence.py`, `tools/agy_models.py`, `references/antigravity-runtime.md`, `tests/test_agy_models.py`, `tests/artifact_layout.py`
- New files: `tests/test_agy_routes.py`
- Dependencies: none
- Whole-tree readers this change reaches, run by name at integration:
  - `tests.test_agy_models`, `tests.test_agy_launch`, `tests.test_agy_native_records` and `tests.test_agy_judgment_floor`, each whole;
  - `tests.test_wave_driver_routes`, whole;
  - `tests.test_report_kit`, whole;
  - `tests.test_report_route_launch_margin`, whole;
  - `tests.test_implementation_authorship`, whole;
  - `tests.test_codex_wave`, whole;
  - `tests.test_delegated_routing`, whole;
  - `tests.test_runtime_execution_contract`, whole;
  - `tests.test_lifecycle_path_census.LifecycleSinkCensusTests`;
  - `tests.test_continuous_mode_contract.StepOwnershipTests`;
  - `tests.test_artifact_layout`, whole;
  - `tests.test_lightweight_contract`, whole.
  The final close's whole-tree gate runs `tests.test_wave_driver`, `tests.test_wave_driver_2`, `tests.test_round_close` and `tests.test_round_close_2` whole. The integrator runs at least the classes the card's diff touches.

#### Definition of Done
- [ ] `OP-04`'s reading prints `1 0 1 / launch-verify outcome-owner terminal-owner` at this card's integration commit, where the planning base prints `1 0 1 / launch-verify outcome-owner report-signing terminal-owner writer-wave`.
- [ ] **The writer plan.** `prepare --orchestrator-runtime antigravity --agy-models <recorded listing>` on a two-agent wave writes no Workflow script. It writes one IMPL-1 plan whose two members carry the briefs `prepare` rendered: the same path and SHA-256 as a `claude-code` prepare of the same wave and base. The models are those `resolve` gives each agent's tier, and the workspaces are `share`.
- [ ] **No mixing.** `--orchestrator-runtime antigravity` with `--executor-choice` refuses by name.
- [ ] **Close-round.** For an agy run with collection records for both writers (built from IMPL-2's fixtures and bound to this plan), close-round integrates the provisioned worktrees, with writer rows from `read_writers`. Close-round refuses by name if one record is missing, and if one `head` tree differs from its worktree.
- [ ] **Signing.** `report-route --role signer --runtime antigravity` resolves `gemini-4-neon-xhigh` outside the single-author class. `report-kit --runtime antigravity` writes a signer plan. `report` admits a signer collection record and refuses a tampered one by name.
- [ ] **`codex_wave`.** `codex_wave.py --orchestrator-runtime antigravity` exits non-zero with its own refusal naming the agy writer route, and its stderr contains no `ANTIGRAVITY_PROTECTED_STEP`.
- [ ] **Keys.** `sorted(agy_models.PROTECTED_STEPS)` equals `['launch-verify', 'outcome-owner', 'terminal-owner']`. The other six tests of `ProtectedStepRefusalTests` in `tests/test_agy_models.py` pass unchanged.
- [ ] **Unchanged files.** `review-cycle/SKILL.md`, `start-impl/SKILL.md` and `references/runtime-execution.md` are byte-unchanged from IMPL-3's integration commit.
- [ ] **Readers pass.** The whole-tree readers named in Scope pass at the round's result commit.
- [ ] **Assertion style.** New tests compare exact values with `assertEqual`.
- [ ] **Lint and types.** `python3 -m ruff format --check` and `python3 -m ruff check` exit 0 over the card's files, and `python3 -m mypy` exits 0.
- [ ] Existing tests pass.
- [ ] New tests cover the change.
- [ ] Local gate block passes.

#### Edge cases
- A Claude-runtime `prepare` of the same wave writes the same Workflow script it wrote at the planning base: the agy branch adds no byte to the Claude route.
- An agy wave whose listing lacks one writer's ID refuses before any worktree is provisioned, so a refused prepare leaves nothing to reclaim.
- A writer collection whose member posted `[blocked]` closes as a blocked writer, exactly as a blocked Claude writer does.
- `report-route --role drafter --runtime antigravity` resolves the drafter's Claude pair (`Report drafter reason`) and translates it. It is never floored to the judgment ID.

#### Test scenarios
- **Unit:** the agy writer plan's brief SHA-256 equals the Claude route's for the same agent. A second rendering path for agy briefs would redden this.
- **Integration:** prepare → stand-in `collect-heads` and `retain` from fixtures → close-round integrates two writers. Deleting one collection record reddens the test with the refusal naming that writer.

#### Dependencies
- Blocked by: IMPL-1, IMPL-2, IMPL-3
- Blocks: IMPL-5, IMPL-6

### IMPL-5: the agy route at the verifier, the outcome owner and the terminal owner — `launch-verify`, `protected_runtime_record.py --runtime antigravity` and `--preflight`, `launch-outcome` and `round_close.py terminal` launch through the plan at the floor and admit through the adapter, and `PROTECTED_STEPS` is gone

**Source:** `docs/audits/operator-findings-20261202-2109-antigravity-delivery.md#OP-04`
**Severity/Priority:** medium
**Workstream:** E — the agy judgment-role route
**Wave:** 4
**Reasoning tier:** high
**Critical business path:** none — this repository's record declares no running application (`docs/plumbrule/critical-paths.md`)
**Test baseline:** `Ran 6484 tests in 749.1s across 163 modules (0 failed)`, `python3 tools/concurrent_test_run.py`, measured at `a5201df5567332abaf1ef908b476837b904d43cc` on this host by the 16.12.66 release gate; the round's own integrated whole-tree run is its measurement. modules: `tests.test_protected_runtime_record` 11.6 s (79 tests), `tests.test_terminal_owner` 225.6 s (47 tests), `tests.test_terminal_owner_2` 114.0 s (11 tests), `tests.test_terminal_owner_3` 175.9 s (47 tests). Read from `~/.local/state/plumbrule/gate-timings.jsonl` at `jobs` 18; the seconds figures are retained only to size the run.

#### Context

Three protected steps still refuse `antigravity` after IMPL-4:
- `launch-verify`, in `wave_driver.py launch-verify`, in `protected_runtime_record._cli` and in `preflight_launch`;
- `outcome-owner`, in `wave_driver.py launch-outcome --runtime antigravity`;
- `terminal-owner`, in `terminal_owner._launch`, reached by `round_close.py terminal`.

`round_close.py terminal` is already two-phase: a launch, then `--collect`. The verifier and the outcome owner are launched from a bundle `launch-verify`/`launch-outcome` build, and admitted by `produce_record`, which floors a new admission.

After waves 1 to 3, the plan, the collection, the adapter, the floor and the writer route exist. Some terminal-owner branches still read a runtime two ways (near 2191 and 2301: `runtime_family == "claude"`/`"codex"`).

#### Reading at guide time

`docs/audits/operator-findings-20261202-2109-antigravity-delivery.md#OP-04` — Read how: `python3 -c "import sys,unittest;sys.path.insert(0,'.');r=unittest.TextTestRunner(stream=open('/dev/null','w')).run(unittest.defaultTestLoader.loadTestsFromName('tests.test_agy_delivery_e2e'));import tools.agy_models as m;print(r.testsRun,len(r.failures),len(r.errors),'/',' '.join(sorted(getattr(m,'PROTECTED_STEPS',{}))) or 'none')"` — from the toolkit root; unittest's own result and the module's own key set

Value at emission: `1 0 1 / launch-verify outcome-owner report-signing terminal-owner writer-wave` at `a1fd28ef` (E-04, E-22)

The two lines above are the source cell and its value, verbatim. Re-run at the planning base, the reading prints `1 0 1 / launch-verify outcome-owner report-signing terminal-owner writer-wave` (`plan/runs/base-op04.out`). After IMPL-4 it prints `1 0 1 / launch-verify outcome-owner terminal-owner`. This card moves the key half to `none`, by removing the last three keys and with them `PROTECTED_STEPS` and `protected_step_refusal`. It leaves the triple at `1 0 1` for IMPL-6.

#### What to do

1. **The verifier.**
   - `wave_driver.py launch-verify --orchestrator-runtime antigravity` builds the same protected bundle and dispatch payload as today, through the same code-owned `protected_payload` inclusion. In place of the Workflow agent call, it writes an IMPL-1 plan with role `verifier` at the floor ID (IMPL-3), and it passes the `agy models` listing as the launch's catalogue.
   - `protected_runtime_record.py --runtime antigravity --native <collection record>` and `--preflight` on an `antigravity` call admit through the adapter and the floor. The `ANTIGRAVITY_PROTECTED_STEP` branch in `preflight_launch` and `_cli` goes.
   - `--runtime` choices come from `ADAPTERS` alone, with no added literal.
2. **The outcome owner.** `wave_driver.py launch-outcome --runtime antigravity` does the same with role `outcome-owner`.
3. **The terminal owner.**
   - `round_close.py terminal --context` with `orchestrator_runtime` `antigravity` writes an IMPL-1 plan with role `terminal-owner` at the floor, in place of launching a CLI child.
   - `--collect` reads the member's collection record through the adapter's `read_verifier` and IMPL-3's retained-floor reading.
   - Every `runtime_family` branch in `tools/terminal_owner.py` names `antigravity` or refuses it by name.
4. **Remove the keys.** Delete `launch-verify`, `outcome-owner` and `terminal-owner` from `PROTECTED_STEPS`. Delete `PROTECTED_STEPS`, `protected_step_refusal`, `PROTECTED_STEP_BY_COMMAND` and every call of them.
5. **`references/antigravity-runtime.md`.** `## Protected-step boundary` becomes the route each protected step takes under agy: the plan, the coordinator's calls, `collect-heads` before `kill` and `retain` after it, admission by the adapter, and the floor for the judgment roles. No refusal row remains.
6. **One schema name.** The adapter imports the collection schema name from `tools/agy_models.py`, so the name has exactly one definition.
7. **Tests.**
   - In `tests/test_agy_models.py`, replace the five remaining refusal tests of `ProtectedStepRefusalTests` (`test_launch_verify`, `test_launch_outcome`, `test_protected_verifier_admission`, `test_protected_verifier_preflight`, `test_terminal_owner`) with route tests of these steps, and delete `test_other_runtimes_are_not_refused`, whose subject is gone. This replacement is `OP-04`'s requirement, not a weakening.
   - Add the entry-point-level floor tests to `tests/test_agy_judgment_floor.py`: `preflight_launch` and `_cli` on an `antigravity` call at and below the floor.
   - Add the route tests to `tests/test_agy_routes.py`.

Reuse:
- `build_protected_launch_bundle`, `publish_bound_dispatch` and `validate_verify_call`;
- `produce_record` and `preflight_launch`;
- terminal-owner `--collect`;
- IMPL-1..IMPL-4.

#### Scope
- Files: `tools/wave_driver.py`, `tools/protected_runtime_record.py`, `tools/terminal_owner.py`, `tools/round_close.py`, `tools/agy_models.py`, `references/antigravity-runtime.md`, `tests/test_agy_models.py`, `tests/test_agy_routes.py`, `tests/test_agy_judgment_floor.py`, `tests/artifact_layout.py`
- New files: none
- Dependencies: none
- Whole-tree readers this change reaches, run by name at integration:
  - `tests.test_agy_models`, `tests.test_agy_launch`, `tests.test_agy_native_records`, `tests.test_agy_judgment_floor` and `tests.test_agy_routes`, each whole;
  - `tests.test_protected_runtime_record`, whole;
  - `tests.test_admission_parity_census`, whole;
  - `tests.test_runtime_execution_contract`, whole;
  - `tests.test_report_content_contract_2`, whole;
  - `tests.test_launch_preconditions`, whole;
  - `tests.test_tier_honouring`, whole;
  - `tests.test_wave_driver_routes`, whole;
  - `tests.test_terminal_owner.TerminalOwnerTests`;
  - `tests.test_lifecycle_path_census.LifecycleSinkCensusTests`;
  - `tests.test_artifact_layout`, whole;
  - `tests.test_lightweight_contract`, whole.
  The final close's whole-tree gate runs the `test_wave_driver*`, `test_terminal_owner*` and `test_round_close*` modules whole. The integrator runs at least the classes the card's diff touches.

#### Definition of Done
- [ ] `OP-04`'s reading prints `1 0 1 / none` at this card's integration commit, and the key half stays `none` at the round's result commit.
- [ ] **Removed names.** `grep -rn "ANTIGRAVITY_PROTECTED_STEP\|protected_step_refusal\|PROTECTED_STEP_BY_COMMAND" tools references` prints nothing.
- [ ] **The verifier.** `launch-verify --orchestrator-runtime antigravity` writes one verifier plan whose member carries `gemini-4-neon-xhigh` and the dispatch payload's own path and SHA-256. It writes no Workflow agent call.
- [ ] **Admission and preflight.** `protected_runtime_record.py --runtime antigravity` admits a verifier collection record, built from IMPL-2's fixtures and bound to that plan, at `gemini-4-neon-xhigh`. It refuses the same record at `gemini-4-neon-high` with the floor named. `--preflight` on an `antigravity` call at the floor reads `ready`, and below it reads `blocked` with the floor named.
- [ ] **The outcome owner.** `launch-outcome --runtime antigravity` writes one outcome-owner plan at the floor.
- [ ] **The terminal owner.** `round_close.py terminal --context <antigravity context>` writes a terminal-owner plan at the floor. `--collect` on its collection record returns the same result object on two calls. A collection at `gemini-4-neon-high` refuses with the floor named.
- [ ] **The other runtimes.** Every `claude-code` and `codex` route test of these three steps keeps its result.
- [ ] **Unchanged files.** `review-cycle/SKILL.md`, `start-impl/SKILL.md`, `impl-verify/SKILL.md` and `references/runtime-execution.md` are byte-unchanged from IMPL-3's integration commit.
- [ ] **Readers pass.** The whole-tree readers named in Scope pass at the round's result commit.
- [ ] **Assertion style.** New tests compare exact values with `assertEqual`.
- [ ] **Lint and types.** `python3 -m ruff format --check` and `python3 -m ruff check` exit 0 over the card's files, and `python3 -m mypy` exits 0.
- [ ] Existing tests pass.
- [ ] New tests cover the change.
- [ ] Local gate block passes.

#### Edge cases
- A verifier collection whose member's `add_brief_sha256` binds another dispatch payload refuses by name. The adapter's authorship proof reads the plan the launch wrote, never a later one.
- A terminal-owner `--collect` before the member is `KILLED` refuses, as `retain` does. The terminal owner is still a single terminal writer.
- A `claude-code` `launch-verify` with no `--orchestrator-runtime` writes the same Workflow call it wrote at the planning base.

#### Test scenarios
- **Unit:** `preflight_launch` on an `antigravity` call `gemini-4-neon-xhigh`/`xhigh` with the recorded listing → `ready`. The same call at `gemini-4-neon-high`/`high` → `blocked`, with a `reason` naming `high/default`.
- **Integration:** terminal launch → stand-in retain from fixtures → `--collect` twice → equal results. Mutating one retained byte → a refusal naming the file.

#### Dependencies
- Blocked by: IMPL-1, IMPL-2, IMPL-3, IMPL-4
- Blocks: IMPL-6

### IMPL-6: the end-to-end acceptance — `tests/test_agy_delivery_e2e.py` drives the delivery route to `cycle_complete` under agy in the legacy and new layouts, replaying agy-shaped records bound to its own plans, as two `CHAIN_MATRIX` cells; the verifier runs one live `/review-cycle` under agy on a sample repository to `cycle_complete`

**Source:** `docs/audits/operator-findings-20261202-2109-antigravity-delivery.md#OP-04`
**Severity/Priority:** medium
**Workstream:** F — the agy end-to-end cell
**Wave:** 5
**Reasoning tier:** high
**Critical business path:** none — this repository's record declares no running application (`docs/plumbrule/critical-paths.md`)
**Test baseline:** `Ran 6484 tests in 749.1s across 163 modules (0 failed)`, `python3 tools/concurrent_test_run.py`, measured at `a5201df5567332abaf1ef908b476837b904d43cc` on this host by the 16.12.66 release gate; the round's own integrated whole-tree run is its measurement. modules: `tests.test_consumer_chain_e2e` 245.4 s (26 tests), `tests.test_delivery_flow_e2e` 141.8 s (18 tests), `tests.test_consumer_chain_e2e_2` 128.7 s (1 test). Read from `~/.local/state/plumbrule/gate-timings.jsonl` at `jobs` 18; the seconds figures are retained only to size the run.

#### Context

`G-435-Q1` requires every new end-to-end cell to run to `cycle_complete` in both layouts, with no `NO_CHAIN_SHAPE` exemption.

`CHAIN_MATRIX` in `tests/test_consumer_chain_e2e.py` names each cell's layout, shape, steps, module and test. `ChainCensusTests.test_matrix_has_all_twelve_layout_shape_pairs_and_ends_at_terminal` pins exactly twelve pairs. `chain_matrix_defects` requires each cell's class to be a `DeliveryFlowFixture` subclass, defined in its own module, that runs the fixture's step self-check.

The fixture drives these steps through the real CLIs: package, prepare, close-round, report, launch-verify, verify-publication, observe, resume, launch-outcome, outcome-publication, observe-outcome, resume-cycle-complete and terminal. It stands in for each launched role with a synthetic Claude transcript.

After waves 1 to 4, every step has an agy route and no refusal remains (deviation 2 states how records are replayed).

#### Reading at guide time

`docs/audits/operator-findings-20261202-2109-antigravity-delivery.md#OP-04` — Read how: `python3 -c "import sys,unittest;sys.path.insert(0,'.');r=unittest.TextTestRunner(stream=open('/dev/null','w')).run(unittest.defaultTestLoader.loadTestsFromName('tests.test_agy_delivery_e2e'));import tools.agy_models as m;print(r.testsRun,len(r.failures),len(r.errors),'/',' '.join(sorted(getattr(m,'PROTECTED_STEPS',{}))) or 'none')"` — from the toolkit root; unittest's own result and the module's own key set

Value at emission: `1 0 1 / launch-verify outcome-owner report-signing terminal-owner writer-wave` at `a1fd28ef` (E-04, E-22)

The two lines above are the source cell and its value, verbatim. Re-run at the planning base, the reading prints `1 0 1 / launch-verify outcome-owner report-signing terminal-owner writer-wave` (`plan/runs/base-op04.out`). After IMPL-5 it prints `1 0 1 / none`. This card moves the triple to `N 0 0` with `N` ≥ 2, one cell per layout, by creating `tests.test_agy_delivery_e2e`. `OP-04`'s target is `N 0 0 / none`. The live acceptance below is read by the verifier, outside this reading.

#### What to do

1. **The cells.** In `tests/test_agy_delivery_e2e.py`, add two `DeliveryFlowFixture` subclasses, one per layout (`artifact_root` legacy and new). Each runs the base chain shape through terminal under agy:
   - `prepare --orchestrator-runtime antigravity`;
   - for every launched role, the coordinator's work replayed as agy records: `members.json`, `board.jsonl`, `subagents/<cid>.json`, the coordinator's `add` rows, each member's `transcript_full.jsonl` with its single terminal post, the `executor_metadata` and `steps` rows, and the two summaries rows. Render them in the exact shape of IMPL-2's committed fixtures, with values bound to the cell's own plan: brief SHA-256, conversation IDs, models at each role's resolved ID, and the writer's work in a stand-in `share` worktree;
   - IMPL-1's `collect-heads` before the stand-in `kill` and `retain` after it;
   - close-round, report, launch-verify, observe and resume, launch-outcome, the outcome publication, then resume to `"cycle_complete": true`, and terminal.
   Override the fixture's native-capture seams in the subclasses. Change `tests/test_delivery_flow_e2e.py` only if a seam is missing, and then change only that seam, keeping every existing cell's result.
2. **One refusal case.** Add one cell-level refusal case: a verifier member whose board return differs from its post refuses at `launch-verify` admission, naming unaltered return, and the chain does not advance past it.
3. **`CHAIN_MATRIX`.** Add two cells, `("legacy", "agy", THROUGH_TERMINAL, "tests.test_agy_delivery_e2e", …)` and `("new", "agy", …)`, each with provenance `docs/audits/operator-findings-20261202-2109-antigravity-delivery.md#OP-04`. Widen `test_matrix_has_all_twelve_layout_shape_pairs_and_ends_at_terminal`'s expected set by exactly these two pairs, and add no `NO_CHAIN_SHAPE` entry.
4. **Placement.** Place `test_agy_delivery_e2e` in `tests/artifact_layout.py` `NOT_IN_LANE` with `_SEAM_BUILDS_BOTH`.
5. **The live acceptance, verifier-owned (`G-441`).** The writer prepares nothing for it beyond the cells; the verifier runs it after the integrated round.
   - **The sample.** Create a fresh sample repository under `/Users/botmateusz/workspaces/claude/claude-skills/.plumbrule/tmp.noindex/agy-acceptance-<stamp>/`. Its workspace `.agents/skills/` links every skill to a clean clone of the toolkit at the round's result commit, so no change to `~/.gemini/config/skills` is needed.
   - **The source.** One synthetic operator-findings source report with one small code finding and its expected effect.
   - **The run.** Run `agy -p "/review-cycle <that source> --direct-change" --dangerously-skip-permissions --output-format stream-json` in it. Retain the stream, every collection record and the run directories.
   - **What the run must show.** It reaches `round_close.py resume`'s `"cycle_complete": true` with every protected role admitted through the adapter at its plan's model: writers at their tier's ID, the verifier, the outcome owner and the terminal owner (if requested) at `gemini-4-neon-xhigh`.
   - **Where it goes.** The verifier records the sample's path, the agy version, the stream's SHA-256 and the resume line in its report.

Reuse:
- `DeliveryFlowFixture` and its `first_chain_round`, `launch_verify`, `launch_outcome`, `finish_closing_outcome` and `terminal_cell`;
- `NewBaseChainTests` and `DeliveryFlowSlowE2ETests` as the two layouts' shapes;
- IMPL-2's fixtures, as the record shape;
- IMPL-1's `collect-heads` and `retain`.

#### Scope
- Files: `tests/test_consumer_chain_e2e.py`, `tests/test_delivery_flow_e2e.py`, `tests/artifact_layout.py`
- New files: `tests/test_agy_delivery_e2e.py`
- Dependencies: none
- Whole-tree readers this change reaches, run by name at integration:
  - `tests.test_agy_delivery_e2e`, whole;
  - `tests.test_consumer_chain_e2e.ChainCensusTests`;
  - `tests.test_consumer_chain_e2e.UnshapedConsumerReportTests`;
  - `tests.test_artifact_layout`, whole;
  - `tests.test_lightweight_contract`, whole;
  - `tests.test_agy_models`, `tests.test_agy_launch`, `tests.test_agy_native_records`, `tests.test_agy_judgment_floor` and `tests.test_agy_routes`, each whole.
  When `tests/test_delivery_flow_e2e.py` changes, the integrator also runs `tests.test_delivery_flow_e2e`, `tests.test_delivery_flow_e2e_2` and `tests.test_consumer_chain_e2e_2` whole. The final close's whole-tree gate runs every end-to-end module.

#### Definition of Done
- [ ] `OP-04`'s reading prints `N 0 0 / none` with `N` ≥ 2 at the round's result commit, where the planning base prints `1 0 1 / launch-verify outcome-owner report-signing terminal-owner writer-wave`.
- [ ] **Two cells.** The legacy and new cells each log every `THROUGH_TERMINAL` step, `census_failure` returns `None` for both, and each reaches `resume`'s `"cycle_complete": true`. `CHAIN_MATRIX` gains exactly the two `agy` cells, and `NO_CHAIN_SHAPE` gains no entry.
- [ ] **No model, no `~/.gemini`.** In each cell, every launched role's model is the one its plan names, and no step starts `agy`, `claude` or `codex`. A test-wide patch of `subprocess` that refuses those three binaries leaves both cells green. No path under `~/.gemini` is read or written: the cells set `--records-root` to a temporary directory, and `HOME` points into one.
- [ ] **The refusal case.** A verifier member whose board return differs from its post by one byte refuses at `launch-verify` admission, naming unaltered return, and no verification report is published.
- [ ] **Placement.** `tests.artifact_layout.unplaced_modules(Path('.'))` returns `[]`, with `test_agy_delivery_e2e` in `NOT_IN_LANE`.
- [ ] **The other cells.** Every existing `CHAIN_MATRIX` cell keeps its result, and `ChainCensusTests` passes with the two added pairs.
- [ ] **The live acceptance (verifier-owned, `G-441`).** One live `/review-cycle` run under agy on a fresh sample repository under `.plumbrule/tmp.noindex/`, with `--dangerously-skip-permissions`, reaches `"cycle_complete": true`. The verifier's report records:
  - the sample path, the agy version and the stream's SHA-256;
  - every protected role's collection record admitted by the adapter at its plan's model;
  - no `ANTIGRAVITY_PROTECTED_STEP` in the stream.
  No consumer repository and no `~/.gemini/config/skills` entry is touched.
- [ ] **Unchanged files.** No `tools/*.py`, no `references/*.md` and no `SKILL.md` changes in this card.
- [ ] **Readers pass.** The whole-tree readers named in Scope pass at the round's result commit.
- [ ] **Assertion style.** New tests compare exact values with `assertEqual`.
- [ ] **Lint and types.** `python3 -m ruff format --check` and `python3 -m ruff check` exit 0 over the card's files, and `python3 -m mypy` exits 0.
- [ ] Existing tests pass.
- [ ] New tests cover the change.
- [ ] Local gate block passes.

#### Edge cases
- Both cells share no mutable fixture state: running one cell alone gives the same logged steps as running both.
- A cell whose replayed writer record names a model other than its plan's refuses at close-round, not at terminal. The adapter refuses at the earliest admission.
- If a seam in `tests/test_delivery_flow_e2e.py` changes, the Claude cells' logged steps are byte-identical to the planning base's.
- The live acceptance is not testable in the suite, because it starts real agy members (`G-441`). The verifier runs it once, and its evidence is the stream and the collection records.

#### Test scenarios
- **Integration:** the legacy and new agy cells → `"cycle_complete": true` and a terminal result with `goal_handoff`. Restoring one `PROTECTED_STEPS` key reddens both cells at that step.
- **Integration:** the one-byte board change on the verifier member → a `launch-verify` refusal naming unaltered return.

#### Dependencies
- Blocked by: IMPL-1, IMPL-2, IMPL-3, IMPL-4, IMPL-5
- Blocks: nothing

## Execution plan

**Internal redispatch limit:** 1

Resolve runtime and workspace mode per `references/runtime-execution.md`. Compose by ownership and dependencies first, and split by tier/profile only when the launch call requires it. All waves remain inside this guide's initial `/start-impl` attempt and do not consume `delivery_round`. That attempt's fresh verify completes one round, and a dirty exact repair starts the next one. Each agent owns its listed files, and no agent line carries a tier range.

Every agent runs natively on Claude at `high`, because `X-10` keeps `high` with Claude; `prepare` passes no executor choice. No card needs a decision.

### Guide execution wave 1 (parallel)
- **Agent 1 — Workstream A: the swarm launch plan** — IMPL-1 — files: `tools/agy_models.py`, `references/antigravity-runtime.md`, `tests/artifact_layout.py`, `tests/test_agy_launch.py` — complexity: L — reasoning: high
- **Agent 2 — Workstream B: the agy record adapter** — IMPL-2 — files: `tools/protected_runtime_record.py`, `tools/round_evidence.py`, `tools/delegated_routing.py`, `tests/test_tier_honouring.py`, `tests/test_round_evidence.py`, `tests/test_agy_native_records.py`, `tests/fixtures/agy/` — complexity: L — reasoning: high

The two agents own disjoint paths. The four relations between them:
- Neither records a measurement over the other's bytes.
- Neither extends an artifact the other creates.
- Agent 2's registration moves `native_runtimes()[0]` and `RuntimeRegistryTests`' family set. Agent 2 owns both readers (planning evidence 3). Agent 1 moves no recorded value: the `table` output is unchanged, and the one-liner prints `[]` for its files.
- Neither removes anything the other's subject needs.
Their one shared contract is the guide's `agy-swarm-collection-v1` schema, which each implements from `## New Patterns This Guide Introduces` and neither imports from the other.

### Guide execution wave 2 (sequential; after wave 1)
- Relation forced by: file ownership — `tools/protected_runtime_record.py` (Agent 2) and `tools/agy_models.py` and `references/antigravity-runtime.md` (Agent 1); dependency — IMPL-3 routes IMPL-1's `judgment_model`
- **Agent 3 — Workstream C: the agy judgment floor** — IMPL-3 — files: `tools/launch_preconditions.py`, `tools/protected_runtime_record.py`, `tools/terminal_owner.py`, `tools/agy_models.py`, `references/runtime-execution.md`, `references/antigravity-runtime.md`, `tests/test_agy_judgment_floor.py` — complexity: M — reasoning: high

Integration: all of IMPL-3's paths land in one `lifecycle_gate_dispatch.py --commit-index --message-file` commit, followed by the two-pass context re-record as two separate commits (`## Open at planning`). Relation 3 is derived by running the reader: the row moves `tests.test_skill_behaviour`'s recorded context figures (planning evidence 5).

### Guide execution wave 3 (sequential; after wave 2)
- Relation forced by: dependency — IMPL-4 calls IMPL-1's plan and collection, IMPL-2's adapter and IMPL-3's floor; file ownership — `tools/agy_models.py`, `references/antigravity-runtime.md`, `tests/artifact_layout.py`
- **Agent 4 — Workstream D: the agy writer and signer route** — IMPL-4 — files: `tools/wave_driver.py`, `tools/codex_wave.py`, `tools/round_close.py`, `tools/implementation_authorship.py`, `tools/report_kit.py`, `tools/round_evidence.py`, `tools/agy_models.py`, `references/antigravity-runtime.md`, `tests/test_agy_models.py`, `tests/artifact_layout.py`, `tests/test_agy_routes.py` — complexity: L — reasoning: high

### Guide execution wave 4 (sequential; after wave 3)
- Relation forced by: dependency — IMPL-5 removes the last keys and `protected_step_refusal` after IMPL-4's removal; file ownership — `tools/wave_driver.py`, `tools/round_close.py`, `tools/agy_models.py`, `references/antigravity-runtime.md`, `tests/test_agy_models.py`, `tests/test_agy_routes.py`, `tests/artifact_layout.py`
- **Agent 5 — Workstream E: the agy judgment-role route** — IMPL-5 — files: `tools/wave_driver.py`, `tools/protected_runtime_record.py`, `tools/terminal_owner.py`, `tools/round_close.py`, `tools/agy_models.py`, `references/antigravity-runtime.md`, `tests/test_agy_models.py`, `tests/test_agy_routes.py`, `tests/test_agy_judgment_floor.py`, `tests/artifact_layout.py` — complexity: L — reasoning: high

### Guide execution wave 5 (sequential; after wave 4)
- Relation forced by: a card whose subject exists only after a sibling's removal — the end-to-end cell drives steps that exist only after IMPL-4 and IMPL-5 remove their refusals; dependency — IMPL-1..IMPL-5; file ownership — `tests/artifact_layout.py`
- **Agent 6 — Workstream F: the agy end-to-end cell** — IMPL-6 — files: `tests/test_consumer_chain_e2e.py`, `tests/test_delivery_flow_e2e.py`, `tests/artifact_layout.py`, `tests/test_agy_delivery_e2e.py` — complexity: L — reasoning: high

| Guide execution wave | Agents | Cards | Complexity | Reasoning | Start profile | Dependencies | Target repository | Fast lane | Wave lane | Full lane |
|---|---|---|---|---|---|---|---|---|---|---|
| 1 | 2 | 2 | L | high | default | none | `/Users/botmateusz/workspaces/claude/claude-skills-overhead-cuts` | `full — no shallower recall admission` | `full — no shallower recall admission` | `python3 tools/concurrent_test_run.py` |
| 2 | 1 | 1 | M | high | default | wave 1 | `/Users/botmateusz/workspaces/claude/claude-skills-overhead-cuts` | `full — no shallower recall admission` | `full — no shallower recall admission` | `python3 tools/concurrent_test_run.py` |
| 3 | 1 | 1 | L | high | default | wave 2 | `/Users/botmateusz/workspaces/claude/claude-skills-overhead-cuts` | `full — no shallower recall admission` | `full — no shallower recall admission` | `python3 tools/concurrent_test_run.py` |
| 4 | 1 | 1 | L | high | default | wave 3 | `/Users/botmateusz/workspaces/claude/claude-skills-overhead-cuts` | `full — no shallower recall admission` | `full — no shallower recall admission` | `python3 tools/concurrent_test_run.py` |
| 5 | 1 | 1 | L | high | default | wave 4 | `/Users/botmateusz/workspaces/claude/claude-skills-overhead-cuts` | `full — no shallower recall admission` | `full — no shallower recall admission` | `python3 tools/concurrent_test_run.py` |

**Worker targeted commands.** A worker runs its card's own reading and the tests that read its files, by module, class or method name, never as the whole suite:
- the card's source cell, in its own invocation;
- the card's new test module, whole;
- the whole-tree readers its Scope names, by name;
- the `CLAUDE.md` context one-liner over each scoped `references/*.md` and `tools/*.py`;
- `python3 -m ruff format --check`, `python3 -m ruff check` and `python3 -m mypy`.

**Not in a worker:**
- the whole suite;
- `tests.test_skill_behaviour`, `tests.test_lightweight_contract`, `tests.test_runtime_execution_contract`, the `test_wave_driver*`, `test_round_close*`, `test_terminal_owner*` and end-to-end modules, each whole, unless its Scope names it whole;
- `python3 tools/context_budget_rerecord.py apply`, in any form;
- `./install.sh`;
- any other repository;
- a real `agy`, `claude` or `codex`;
- any read or write under `~/.gemini`;
- any push or remote call.
The whole-tree gate runs everything else.

**Environment.** Run every reading from the repository root under the skills-runtime venv interpreter first on `PATH`, with `PYTHONPATH` and `VIRTUAL_ENV` unset, as `scripts/env.sh` sets them.

Runs and integration:
- **Records root.** Every `prepare` and `close-round` passes `--records-root /Users/botmateusz/workspaces/claude/claude-skills/.plumbrule/tmp.noindex/evidence/c30-next-20261116/records.noindex`. Run `tools/claude_models.py refresh` before `prepare`, `report-kit` and `launch-verify`.
- **Run IDs.** The runs are `c30-agy-w1` to `c30-agy-w5`, one per wave. Each is prepared with its wave's `--cards`, and wave 1 with both cards. The last is closed by `close-round 5 c30-agy-w5 --final`, under the integration owner `close-round` records.
- **Wave 2's integration.** See `## Open at planning`: one `--commit-index` commit, then the two-pass re-record.
- **Whole-tree gate.** The final close's `full-gate` is the round's integrated whole-tree run, once, at the round's final integration commit, with the layout-differential lane included. It runs under the host gate lock on a quiet host, with `/usr/local/opt/node@22/bin` first on `PATH`.
- **Final readings.** `close-round --final` runs the four source cells in its clean clone.
- **Report kit.** Run `round_close.py report-kit` at the round's final integration commit, with `--output-dir /Users/botmateusz/workspaces/claude/claude-skills/.plumbrule/tmp.noindex/evidence/c30-next-20261116/report-kit-agy` and the five run directories.
- **Before the verifier.** With no wave, gate or protected owner in flight, the protected verifier launches with explicit model and effort after `protected_runtime_record.py --preflight` reads `ready`.
  - It may re-run the planner's `plan/` readings and stand-ins, read-only, in its own scratch clone.
  - It runs IMPL-6's live acceptance (`G-441`).
  - Its `IV-` rows carry `Class:` and the `First found by:` clause.
- **Release step.** Under `G-162` and `G-175`, the coordinator releases 16.12.67 once, after every card is verified.
- **Closing outcome.** At the closing verification-chain head, the owner of `docs/audits/operator-findings-20261202-2109-antigravity-delivery.md` re-runs the four readings with their controls. Business-verify then reads the Goal doc's BC-1 to BC-7.

## Handoff
- Source: `docs/audits/operator-findings-20261202-2109-antigravity-delivery.md`
- Scope: `docs/audits/operator-findings-20261202-2109-antigravity-delivery.md#OP-01`, `docs/audits/operator-findings-20261202-2109-antigravity-delivery.md#OP-02`, `docs/audits/operator-findings-20261202-2109-antigravity-delivery.md#OP-03`, `docs/audits/operator-findings-20261202-2109-antigravity-delivery.md#OP-04`
- State: `planned`
- Evidence: `uncommitted`; planned at `a5201df5567332abaf1ef908b476837b904d43cc`, where every planning reading ran. Its staged gate and plan admission ran in a shared clone of it
- Next: `/start-impl docs/impl-guides/operator-findings-20261202-2109-antigravity-delivery-impl-guide-20261202-2202.md`
