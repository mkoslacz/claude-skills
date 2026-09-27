# Native Codex writer execution repair

## Delivery boundary

Current repair-scope/Goal candidate: `befba1e00802cf60b95cb02c6b0ce280f984c2eb`. The final follow-up below records the exact subset/feedback repair, canonical Goal checks and successful full gate. Earlier readiness assessments and measurements remain historical; activation and Asystent continuation require a separate instruction.

- Requested baseline: `63f7569ac79bfacc32bd68bc901343698e94a881`; the original checkout matched it.
- Initial implementation: `5c1b809cbd6c7a548cd6992c1f170c737fd96701`.
- Initial code, instructions and context-provenance snapshot tested by the full gate: `49db71f94e5fd1ffccd12ab8761c05fb53689ad3`.
- Delivery branch: `codex/native-writer-consistency`, isolated worktree `/Users/botmateusz/workspaces/claude/claude-skills-native-writer`.
- The original checkout and its untracked `docs/learnings/session-learnings-20260926-0855-asystent-remainder-cost.md` were preserved. No installation, symlink change, merge or push was performed. No file, guide, budget, tier or historical report in the Asystent source checkout was changed.

## Reproduction and cause

On the baseline, passing `runtime: codex` and native `arguments` through `round_evidence.read_calls` produced the reported `RoundEvidenceError: Codex calls require the launcher's own recorded argv`. No model was started.

The default Codex registry entry supplied CLI argument parsing and CLI version/catalogue preflight to every writer. The documentation also admitted native children, but the generator was fixed to Claude Workflow and the Codex wave launcher used the app-server transport. These surfaces therefore disagreed before dispatch. Cross-runtime delegation scope was also being applied to native children, conflating executor selection with cost policy.

The repaired flow exposed additional failures within the requested chain. A shared native checkout needed individual producing-commit intervals for disjoint writers, rather than treating the integrated HEAD as every writer's commit. The tier gate rejected an intentional economy/standard-default pair collapse even though the advisory resolver maps both to the same pair. A targeted red reproduction then showed that taking a new native capture after integration could attribute the integrator's bytes to the writer; this new native-path regression justified a retained-capture correction. Previously confirmed redispatch and retained-evidence fixes were otherwise left intact.

## Repair

The existing `wave_driver prepare` now accepts the current host's native capability snapshot. It generates the same brief and writer test scope, resolves the same advisory tier/profile against native accepted values, checks shared-workspace HEAD and ownership, calls the ordinary declaration/budget machinery, and emits exact native arguments for the host tool. Native preparation never calls CLI version or `model/list`. CLI/app-server remains on its own catalogue and launcher path. Missing required models refuse; older model families are never aliases.

`round_evidence bind-native` joins the pre-launch declaration to the parent's recorded `collaboration.spawn_agent` selectors and matching tool return, the child's parent/task identity, native `git.commit_hash` at start, accepted model/effort and terminal turn. The runtime reader revalidates this binding during capture and tier comparison. No child-written statement establishes its model or tier. Desktop-encrypted message bodies are not decrypted or claimed to be byte-verified: readable messages are compared exactly; encrypted bodies retain independent selector and generated task-identity binding.

Native writers use the current shared checkout with disjoint ownership and do not commit or launch descendants. After all writers terminate, the orchestrator commits each captured output verbatim in its own commit, then integration/report/budget changes. Native capture is accepted only while HEAD still equals its declared launch base, before any producing or integration commit. Original captures are retained through integration; collection derives exact parent/commit intervals without reading later integration bytes as writer output. The existing whole-difference and complete-union provenance validator remains unchanged. Combined writer commits refuse. The tier gate permits identical cross-tier pairs only with the runtime adapter's validated calibration, rather than accepting equal declarations alone.

The cost ledger and its limits are unchanged. Capability/evidence/HEAD failures before declaration create no reservation. A dispatched attempt retains its reservation on later refusal. Runtime selection and model/cost policy are now explicitly separate in `review-cycle`, `start-impl` and the shared runtime reference. Detailed native mechanics are loaded from `references/codex-native-writer.md` on demand. Existing context measurements were rederived with the repository tool without increasing ceilings or skill-size targets.

## Evidence and test limits

The native transport in `tests/test_codex_native_flow.py` is a test double. Its nine tests use real temporary Git repositories and the public preparation, binding, capture, collection and admission entry points. They cover economy/standard-default on the native resolver's selected pair, high, the existing standard promotion rule, divergent native/CLI catalogues, missing capabilities, actual-call mismatch, accepted-pair mismatch, missing terminal evidence, bad lineage/start HEAD, resumed children, descendants, combined commits, and reservation preservation. The successful flow reaches the existing protected-record admission with a fresh fake verifier record. It does not claim a real semantic verification or product acceptance pass.

Targeted validation: 410 tests across the native flow, tier honouring, launch preconditions, round evidence, wave driver, Codex wave and native record modules passed before the final metadata/doc refinements; the final nine-test native flow plus ten step-ownership checks passed (19 tests, 10.998 s). The retained-capture reproduction failed before the native HEAD guard and passed with it; the full success case retains writer output across a later integration correction and reaches independent admission. The existing CLI/app-server launch and wave-close tests ran with their established fake daemon, not provider calls.

Historical local logs were read to confirm the actual parent function-call/return and child rollout shapes, including encrypted messages, task identity, `turn_context`, Git start HEAD and `task_complete`. They were not used to fabricate a pre-launch declaration. No actual model, Asystent product test or new review-cycle was run. The required whole-toolkit gate includes the existing Asystent-named history replays: they read pinned history in disposable clones, use fake native transport, and check that the source checkout's HEAD/status remain unchanged. They are toolkit regression tests, not product tests or authorization to continue the live cycle. No external CI result is claimed.

## Initial full-gate result

PASS on final implementation commit `49db71f94e5fd1ffccd12ab8761c05fb53689ad3`:
4,074 tests across 75 modules, zero failed modules, suite wall time 775.5 s
(778.036 s including runner completion). All twelve published commands exited 0.
Python 3.14.5 used the installed pinned ruff 0.16.2 and coverage 7.15.4. The inherited
runtime `PYTHONPATH` was retained after clearing it made `markdown_it` unavailable,
as prescribed by the repository's interpreter preflight.

| Coverage scope | Result | Required floor |
|---|---:|---:|
| `references/finding_guard.py` | 94% | 91% |
| `tools/*` | 87% | 83% |
| `references/scratch_workspace.py` | 88% | 83% |
| `references/review-cycle-phase-contract.py` | 88% | 85% |
| `references/learning_report_guard.py` | 98% | 95% |

The lossless check passed (1,221 findings, 1,281 cards, 45 open). Payload, format,
ruff, mypy (32 source files) and shellcheck passed. Existing lifecycle findings were
not marked resolved by this implementation report. This report is the only repository
addition after the successful full gate; its addition receives a lossless check,
without repeating the unchanged source gate.

Executed commands:

```bash
python3 tools/concurrent_test_run.py
python3 -m coverage report --include=references/finding_guard.py --fail-under=91
python3 -m coverage report '--include=tools/*' --fail-under=83
python3 -m coverage report --include=references/scratch_workspace.py --fail-under=83
python3 -m coverage report --include=references/review-cycle-phase-contract.py --fail-under=85
python3 -m coverage report --include=references/learning_report_guard.py --fail-under=95
python3 references/finding_guard.py check --root . --base HEAD
python3 tools/skill_payload_budget.py
python3 -m ruff format --check .
python3 -m ruff check .
python3 -m mypy
git ls-files -z -- '*.sh' | xargs -0 --no-run-if-empty shellcheck --severity=error
```

Local output: `/tmp/native-writer-final-gate-00.log` through `-11.log` and
`/tmp/native-writer-final-gate-results.json`.

- Suite log SHA-256: `0a330f4e67729c69aca29e33a78475d008baa18994ff35cc757b61e52dee9b67`.
- Result manifest SHA-256: `15ac8dd1697a61e0b69f32335c6d12c24c07da9a58b71264b89c6da44d49afc1`.


The first full-gate attempt on `a3ec394b5d3af3d45f86e5266c9e993512f70a85` ran 4,074 tests in 75 modules. Two tests in the step-ownership module failed because the new helper had no named step; all other gate commands passed. The step row was fixed without changing its byte size. The second full run is justified by that failure and the subsequently reproduced native capture defect. No unchanged green full gate was repeated.

Pre-final targeted evidence is retained locally at `/tmp/native-writer-targeted-final.log`, `/tmp/native-writer-capture-regression.log` and `/tmp/native-writer-final-targeted.log`. The interim 320-test run loaded the step table before its edit and retained those same two failures; the current table's ten checks then passed. These logs are local diagnostics, not model execution records.

## Initial continuation assessment — superseded by P1 follow-up

With this revision selected as the toolkit, a normal continuation prompt plus the existing cost constraint is sufficient for the supported native Codex surface: the skills determine transport, resolve the remaining tiers, and prepare true native evidence without asking the operator for argv or transport-specific permissions. This statement is supported by the full fake-transport chain and the observed native record format; live model execution was explicitly excluded.

The installed toolkit remains at the original checkout, so it still requires explicit later activation or integration of this branch. A runtime lacking the required model selectors, model/effort pair, parent/child record access or start-HEAD/terminal evidence must refuse with that specific missing capability. Product regressions and the existing Asystent cycle budget remain outside this repair.

## P1 follow-up: shared-workspace startup

This section supersedes the earlier continuation-readiness assessment for candidate
`32684d184f8d79b4e1c6fbcf9919343f79a1b53c`. The independent review at
`/private/tmp/latest-changes-review-20260927-0934.md` confirmed the existing adapter,
model selection, binding and provenance, but identified one remaining P1 (`LCR-01`).
Only that startup defect is addressed here. No new review-cycle or lifecycle source was created.

### Cause and reproduction

The native transport shares the parent's checkout. Its first public preparation reserves
cost and stages the ledger without moving HEAD, as the cost contract requires. Both the
brief tail and canonical prefix nevertheless inherited the isolated writer's global
CLEAN-or-STOP instruction. Native prepare/declare also rejected a valid pending hunt
reservation. The transport double previously skipped the emitted startup condition,
so its green capture/collection result did not establish that a compliant writer could start.

Before editing, the supplied command was run unchanged:

```bash
PYTHONDONTWRITEBYTECODE=1 python3 /tmp/codex-native-shared-ledger-repro.py
```

It reproduced `M  ledger.md`, a valid `pending_records` result, unchanged launch HEAD,
the unconditional CLEAN clause, and native repair refusal. Output is retained at
`/tmp/native-shared-p1-red.log`. That external diagnostic expects the old rejection;
the persistent repository tests below are the green acceptance oracle.

### Bounded repair

- Native prepare and declare now share workspace admission that retains exact HEAD,
  validates disjoint ownership, and uses the existing pending-cost validator. Only
  valid pending reservations may accompany source before dispatch.
- Every generated native brief carries a read-only `round_evidence.py start-native`
  command. The canonical recovery sentence explicitly distinguishes native shared
  writers from other writers; isolated writers still require CLEAN. A native writer
  proceeds only on startup exit 0. No operator override or cleanup is needed.
- At startup, only validated pending cost appends and changes inside declared sibling
  scopes are admissible. The new writer's own scope must remain untouched. Foreign
  edits, changed HEAD and overlapping scope still refuse. CLI callers retain the
  pending-cost validator's strict default without the sibling-path allowance.
- The existing ephemeral declaration retains ledger byte-prefix lengths and digests.
  This allows later valid appends but detects removal/rewrite of pending history even
  if both index and working ledger are rolled back together. It creates no second
  cost ledger or reservation route and spends no budget at writer startup.
- The fake transport now executes the actual command extracted from the complete
  generated brief, including checks of the canonical prefix, before any writer output.
  The public flow still reaches capture, collection and independent admission.

### Validation and delivery

Final implementation/test commit: `1c45184c7dce7b8bfa39dc8a743f091310bee22f`. The workspace-admission fix itself is
`b8af78c359cee72b08ab3a90d654ed07775200cd`; context measurement/provenance is retained
through `c7985494d3eac3404430b025b6706889889f61f2`. The generated protocol grew by 4 B;
delivery context is 233,612 B, with unchanged ceilings and skill-size limits.

Targeted commands:

```bash
python3 -m unittest tests.test_codex_native_flow tests.test_inner_redispatch tests.test_context_packet tests.test_wave_driver tests.test_codex_wave tests.test_round_evidence tests.test_skill_behaviour.AgentRecoveryBriefTests tests.test_skill_behaviour.StableWorkerProtocolTests -q
python3 -m unittest tests.test_codex_native_flow tests.test_lightweight_contract.ProseAssertionSubjectTests tests.test_review_cycle_phase_contract.ContractShapeTests.test_delivery_round_contract_is_one_attempt_not_a_wave_or_ledger_tick -q
```

The first passed 334 tests in 215.037 s; the second passed 25 tests in 37.873 s after
the test-contract correction. The native suite contains 14 public-flow tests. Local
logs are `/tmp/native-shared-p1-targeted.log` and `/tmp/native-shared-p1-final-targeted.log`.

| Acceptance condition | Observed regression result |
|---|---|
| First budgeted preparation permits startup | Actual emitted startup command exits 0 with staged ledger and unchanged HEAD. Complete prefix/brief is checked, including absence of the old unconditional CLEAN clause. |
| Hunt to repair retains cost | Both public prepare and its public declaration complete; hunt and repair rows remain, startup changes no ledger bytes, HEAD stays at the launch base. |
| Disjoint siblings may already be writing | The full flow starts each later writer after earlier siblings have changed their owned files. Every start passes before that writer produces output. |
| Foreign work, HEAD, ownership and ledger drift refuse | Negative cases cover own pre-existing edits, foreign files, moved HEAD, overlapping declaration, unstaged/staged ledger changes, full rollback, a well-formed replacement reservation and removal of an earlier hunt. |
| Capture/collect and verifier admission remain reachable | The public native flow still reaches retained capture, per-writer producing commits, union collection and protected independent admission. |
| CLI and isolated protection remain | Existing CLI/wave regressions pass; the generic pending-cost call grants no sibling exemption, and the canonical contract still requires CLEAN for other writers. |

The first full attempt at `c7985494d3eac3404430b025b6706889889f61f2` ran 4,079 tests,
with two failed modules. One test retained the old recovery literal; the other
classified eight new substring assertions as prose-presence assertions. The former
now asserts the scoped recovery contract; the latter now asserts exact refused CLI
results, retaining nonzero-exit checks. No rule was waived and no runtime code changed
in that correction. The other eleven published gate commands passed. This actual
failure and the subsequent test edit justify the second full run.

**Final full gate: PASS — 4,079 tests across 75 modules, zero failures, 758.3 s suite
wall time (760.641 s runner command).** All twelve commands listed in the initial
full-gate section above were executed again and exited 0 on `1c45184c7dce7b8bfa39dc8a743f091310bee22f`.
Coverage remains 94% for finding_guard, 87% for tools, 88% for scratch_workspace,
88% for the phase contract and 98% for learning_report_guard; all required floors pass.
Lossless, payload, ruff format/check, mypy and shellcheck also pass. Python/runtime
selection follows the same checked preflight as the initial delivery.

The failed attempt remains under `/tmp/native-shared-p1-full-gate-00.log` through
`-11.log`; final output is `/tmp/native-shared-p1-final-gate-00.log` through `-11.log`.
The final result manifest is `/tmp/native-shared-p1-final-gate-results.json`.

- Final suite log SHA-256: `6eb85fae5059708cfe2cbcd0b6f6fbffc8bed1b50b3aab9bcb8b3b7f50576cd8`.
- Final result manifest SHA-256: `cd73013f664c685e9c49e52f965b59b81bb4031db6c5abbc699b52f7c84ce044`.

Only this delivery report is updated after the successful final source gate. Its update
receives the ordinary lossless check; the unchanged green source gate is not repeated.
This is implementation evidence, not an independent lifecycle finding-closure record.

All execution transports in these tests are doubles. No model, Asystent product command,
activation, installation/symlink change, merge or push occurred. The existing whole-toolkit
history replays use disposable clones and fake native records; they preserve the Asystent
source checkout. The active toolkit remains at `63f7569ac79bfacc32bd68bc901343698e94a881`.

**Ready for separate activation.** The remaining P1 is repaired and the specified
startup, cost, concurrency, refusal and downstream-admission criteria pass. A normal
continuation prompt needs no operator instructions for bypassing cleanliness or selecting
transport. The candidate remains deliberately unactivated; actual model execution was
excluded, so this readiness verdict covers the tested toolkit contract and fake-transport
chain, not an observed live model run.

## P2 follow-up: canonical startup references

The independent review `/private/tmp/latest-changes-review-20260927-1226.md` confirmed
P1 on `77326c73934106eafd431283f38ae9d9e78b549a` and identified the remaining documentation
contradiction. This follow-up supersedes the earlier readiness assessment without reopening
the passing adapter or rewriting historical reviews. No new review-cycle or lifecycle source
was created; this is implementation evidence, not independent finding closure.

### Change and scope

`references/runtime-execution.md` and `references/goal-loop.md` now refer to the canonical
worker protocol and its full-prefix generator instead of mandating a copied recovery sentence.
The scan also found the split-line copy in goal-loop's no-history launch instructions and the
general dirty-tree refusal in runtime-execution's Mandatory HEAD precondition. All four
consumer locations now agree: native shared writers require generated `start-native` PASS;
other executors require CLEAN. Exact HEAD and the prohibition on recovery/discarding work remain.

The exact generated full prefix remains mandatory. Protected admission, no-history execution,
original-source access, writer/verdict separation and isolated-workspace safeguards remain intact.
No adapter, generator, native-flow regression or test logic changed. The only Python-file diff
contains automatically remeasured context constants in `tests/test_skill_behaviour.py`.

### Checks and delivery

Documentation is committed through `028804b07c3c8eb352bd89c0984fcbba1ca2e5d8`; generated
context measurements and final provenance are committed through
`085a9e3379c00f4295569bb98203928838797280`, the final tested documentation/context snapshot.
The subsequent delivery commit updates only this report.

- Active-instruction scan: 101 tracked Markdown files outside reports/test fixtures/changelog;
  three retired literal copies before, zero after, including the line-wrapped occurrence.
  The additional semantic copy in Mandatory HEAD precondition was inspected and scoped.
- Actual `context_packet.py full-prefix` stdout equals the generator output, carries the canonical
  protocol bytes and digest, and has no retired literal. The canonical protocol is byte-identical
  to the independently reviewed candidate. Evidence: `/tmp/native-doc-p2-final-scan.log`.
- Initial contract check: 116 tests PASS. After the final wording and context changes:
  **199 tests PASS in 44.662 s**, `/tmp/native-doc-p2-final-tests.log`, using:

```bash
PYTHONDONTWRITEBYTECODE=1 python3 -m unittest tests.test_skill_behaviour.AgentRecoveryBriefTests tests.test_skill_behaviour.StableWorkerProtocolTests tests.test_skill_behaviour.RuntimeExecutionLaunchPreconditionsCitationTests tests.test_skill_behaviour.PhaseOrderingInstructionsTests tests.test_runtime_execution_contract.RuntimeExecutionContractTests tests.test_skill_behaviour.ContextCostTests tests.test_skill_behaviour.PerFileClaimInContextBudgetTests tests.test_skill_behaviour.ContextBudgetGotchaTests tests.test_version_consistency -q
```

`python3 tools/context_budget_rerecord.py apply --advance-provenance --json` completed its
two committed passes with `final_verified`; the final `check --json` passes. An initial longer
draft was refused by the headroom rule, so duplicated explanation was shortened instead of raising
limits. Final maxima are review 190,006 B and delivery 233,633 B (+21 B each); ceilings remain
214,000 B and 257,000 B. The Goal condition template shrank from 3,847 to 3,783 characters.
Evidence: `/tmp/native-doc-p2-context-pass2.json` and
`/tmp/native-doc-p2-context-final-check.json`.

`python3 tools/skill_payload_budget.py`, ruff format/check on the measurement-only Python diff,
and `git diff --check` all pass; commands and exit codes are in
`/tmp/native-doc-p2-static-results.json`. The staged report passes
`python3 references/finding_guard.py check --root . --base HEAD`: 1,221 findings,
1,281 cards and 45 open, with 1,047 artifacts in scope (`/tmp/native-doc-p2-lossless.log`).

The full 4,079-test suite was deliberately not repeated for this documentation-only correction.
Its earlier passing evidence remains scoped to `1c45184c7dce7b8bfa39dc8a743f091310bee22f`.
These checks launch no models; earlier execution evidence remains bounded by fake transports.
No Asystent run/change, installation, activation, symlink change, merge or push occurred.

**Ready for separate activation.** The remaining documentation contradiction is repaired and
the applicable contract, context and document checks pass. The candidate remains unactivated.

## Repair subset and Goal-reader follow-up

The preserved execution diagnostic
`/Users/botmateusz/workspaces/asystent-2/docs/context/i1-alpha-remainder-native-repair-20260927-1605.md`
and its retained calls/captures exposed two defects after activation of `6caab34`.
This follow-up supersedes that candidate's earlier readiness assessment, not its retained
measurements. The earlier checks did not cover a subset inside multi-card writers or the
whole Goal contract module. The interrupted real writer launches remain spent execution;
this toolkit repair creates no product verdict, lifecycle closure or new review-cycle.

### Cause and bounded change

`wave_card_subset` previously selected whole agents and retained all their cards. The generator,
declaration, validator and collection therefore agreed on an over-wide assignment. It now
intersects each selected agent's cards with the admitted subset, preserving plan order,
ownership and `closed-by` sibling semantics. Both wave launch paths use that same projected
plan. Full-wave selection remains unchanged.

Repair briefs carry the exact committed verification path, relative to the target checkout,
and its SHA-256. The writer must read it before writing, including in isolated worktrees.
Declaration rebuilds the expected brief from trusted repair arguments before reservation;
changed cards, feedback or prompt bytes refuse before dispatch. Native collection additionally
compares its requested cards with the existing bound launch declaration, so selecting the
same agents cannot broaden the collected repair. Startup, binding, producing-commit evidence,
protected admission and the existing cost mechanism are retained.

The entire Goal module now obtains the recovery contract from `context_packet` and checks
canonical full-prefix transport at both launch sites. It no longer counts copied recovery
sentences. Envelope checks still cover exact HEAD, clean protected starts, no-history,
independent owners and no recovery. Prefix mutations cover native startup admission, CLEAN
for other executors and the recovery prohibition; textual mutations must change a passing
baseline.

### Reproductions and focused validation

- Baseline `6caab34`: the whole Goal module ran 35 tests with 5 failures
  (`/tmp/native-subset-goal-red.log`).
- The persistent public-flow regression was also run against `6caab34` in a disposable toolkit
  clone. It reproduced three selected cards becoming five across two multi-card agents
  (`/tmp/native-subset-repair-red.log`). The production diagnostic separately preserves the
  real three-to-eight assignment; no original evidence was rewritten.
- The new regression uses real preparation, repair feasibility, declaration, budget, startup,
  binding, capture and collection. Only native transport/execution records are doubles.
  It checks one selected card for the first writer, two for the second, other cards already
  verified, full-wave preparation, exact feedback, pre-launch refusal of extra cards and
  substituted feedback, collection refusal of broadened scope, and retained planned/repair cost.
- Final focused check on `18bdbcfbb9b8e6945bfe54920cb1344e3d268aee`: **52 tests PASS in 55.918 s**,
  including all 35 Goal tests and all 15 native-flow tests. Log:
  `/tmp/native-subset-final-targeted-corrected.log`.

```bash
PYTHONDONTWRITEBYTECODE=1 python3 -m unittest tests.test_goal_loop_contract tests.test_codex_native_flow tests.test_codex_wave.CodexWaveTests.test_repair_reader_projection_and_feedback_reach_declaration_and_context tests.test_wave_driver.WriterTestScopeAdmissionTests.test_selective_repair_generates_only_the_admitted_writer -q
```

The broader four-module run exercised 237 tests; its only error was a tuple-index mistake in
the new test fixture, corrected before the final checks. An intermediate focused invocation
also named a nonexistent test class; the corrected command above passed. No admission or
behavioral assertion was removed to obtain green.

### Public documentation gate

All 20 staged Asystent paths were copied byte-for-byte into a disposable clone at `fd57805`.
The public dispatcher planned and executed the full documentation safe superset there:
`python3 tools/lifecycle_gate_dispatch.py --root <isolated-copy> --path <each-of-the-20-paths> --execute`.
The exact argv and result are retained in `/tmp/native-subset-document-gate-result.json`;
full output is `/tmp/native-subset-document-gate.log`.

Result: exit 0; lossless 154 findings / 139 cards / 13 open; seven reader groups ran
22, 103, 19, 76, 308, 35 and 198 tests without failure. The staged-artifact Goal reader's
19 tests include four intentional scope skips. Its final index tree stayed
`91cfa5ad979ef59fed92f0b5198d215682c3816c`, exactly the original staged tree. No documentation
commit or product command ran in the Asystent source checkout.

### Full-gate fixture corrections

The first full gate on `18bdbcfbb9b8e6945bfe54920cb1344e3d268aee` ran all 4,080 tests
and found three failing modules (seven failures and one error); the other eleven published
commands passed. Historical round-14 and round-16 replays share a synthetic writer-call helper
that had not supplied the newly required exact feedback. That helper now uses the admitted
`IMPL-108` projection and the same verification argument as declaration.

The context bookkeeping module's default 19-byte synthetic growth crossed the existing delivery
headroom floor (233,633 B became 233,652 B against a 257,000 B ceiling). A focused run against
unchanged `6caab34` reproduced this failure: `/tmp/native-subset-context-baseline-red.log`.
Bookkeeping and provenance tests now use the smallest positive growth, one byte; independent
floor/ceiling refusal tests still derive their own boundary-crossing amounts. No production
ceiling, headroom rule, retained constant or assertion was relaxed. These two test-file updates
are the only source changes after the first full gate and justify its repetition.

First-run output: `/tmp/native-subset-full-gate-00.log` through `-11.log` and
`/tmp/native-subset-full-gate-results.json`. Corrected fixture validation:
**28 tests PASS in 556.694 s**; `PYTHONDONTWRITEBYTECODE=1 python3 -m unittest tests.test_context_budget_rerecord tests.test_asystent_round14_flow tests.test_asystent_round16_flow -q`, log `/tmp/native-subset-gate-fixtures-green.log`.

### Final gate and delivery boundary

PASS on `befba1e00802cf60b95cb02c6b0ce280f984c2eb`: **4080 tests across 75 modules, zero failed modules**;
suite wall time 812.8 s (815.758 s including runner completion).
All twelve published commands listed in this report exited 0 on this final source/fixture commit.

| Coverage scope | Result | Required floor |
|---|---:|---:|
| `references/finding_guard.py` | 94% | 91% |
| `tools/*` | 87% | 83% |
| `references/scratch_workspace.py` | 88% | 83% |
| `references/review-cycle-phase-contract.py` | 88% | 85% |
| `references/learning_report_guard.py` | 98% | 95% |

The lossless check, payload budget, formatter, ruff, mypy and shellcheck passed.
Output: `/tmp/native-subset-full-gate-v2-00.log` through `-11.log`, with exact argv,
exit codes, durations and log hashes in `/tmp/native-subset-full-gate-v2-results.json`.
Suite log SHA-256: `09d11a5f3bfed16a90d029b096896c59807124e079ab50bd2d5628bba2cf97ba`.
Result manifest SHA-256: `b6ba12a923ddf3cbbf4a7187e22b7588488d816f6b900d76eed476532d2fb727`.

Red/green and isolated documentation-gate digests are retained in
`/tmp/native-subset-evidence-digests.json` (SHA-256 `ff008c4424ba2532e74e546fbc02e79b616ab89b9300f02e877594e18b5f2f3f`).

Context-budget check passed with no remeasurement or ceiling change: the updated native
reference is on demand. Core repair: `18bdbcfbb9b8e6945bfe54920cb1344e3d268aee`; final tested source/fixture commit: `befba1e00802cf60b95cb02c6b0ce280f984c2eb`.
The following delivery commit changes only this report and receives its own lossless check.

Asystent remains at `fd5780512d0b503a26bba46795173d784b0538df`; original status and staged
patch bytes match the retained baseline. Patch SHA-256:
`04bfb2c72360f6e6934a853d4d7d0813443d9b70370ff629c1fd40582955931e`.
Attempt 2's planned dispatch and cost remain recorded; one additional internal repair slot
remains available. This work neither spends that slot nor authorizes another planned dispatch.

No model, product test, activation, installation/symlink change, merge, push or Asystent resume
was performed. Toolkit historical-fixture tests use disposable clones and fake transports.
Readiness is limited to the repaired and tested toolkit candidate. Activation and continuation
of the preserved product attempt require a separate operator instruction.
