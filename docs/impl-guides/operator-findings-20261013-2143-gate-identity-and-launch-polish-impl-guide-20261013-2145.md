# Implementation guide — gate-run identity, the launch polish and the reuse claim

**Toolkit version:** 15.5.0
**Source:** `docs/audits/operator-findings-20261013-2143-gate-identity-and-launch-polish.md`
**Generated:** 2026-10-13 21:45
**Severity filter:** low
**Start profile:** default
**Acceptance sweep:** none

## Subject history and triage

Mateusz asked for one more round in this cycle for five items the cut-3 delivery left open (`docs/audits/operator-findings-20261013-2143-gate-identity-and-launch-polish.md`), and to repair without a further question what that delivery's verification `docs/impl-guides/operator-findings-20261013-1616-verifier-gate-reuse-effect-verify-report-20261013-2116.md` downgraded: `docs/impl-guides/operator-findings-20261013-1616-verifier-gate-reuse-effect-impl-guide-20261013-1622.md#IMPL-4` (`partial`) and its new findings `IV-01` and `IV-02`. IMPL-1 holds the three small `tools/wave_driver.py` and documentation items (new, attempted cycles: 0) at `standard`. IMPL-2 repeats the `partial` card (`docs/audits/operator-findings-20261013-1616-verifier-gate-reuse-effect.md#OP-02`, attempted once) and carries the two findings and the two identity items that touch the same reuse code, so it runs at `high`. Nothing is proposed as `rejected`, `discharged` or `landed`. Two cards whose outcomes are all `implemented` give the report one author.

Context budget: IMPL-2 grows `impl-verify/SKILL.md` and `references/protected-delivery-evidence.md`, which an invocation of at most 236,995 B reaches (about 1,180 B of room under the 1.10 floor); `references/start-impl-on-demand.md` is on no mandatory path. The integration writer re-records the context figures once, at the final integration.

## Requirement trace

| Source | Production caller and owner | Observable | Integration owner |
|---|---|---|---|
| `docs/audits/operator-findings-20261013-2143-gate-identity-and-launch-polish.md#OP-02` | `wave_driver.py close-round --final`, `readings` step; IMPL-1, Agent 1 | OP-02 reading | Orchestrator integrator |
| `docs/audits/operator-findings-20261013-2143-gate-identity-and-launch-polish.md#OP-03` | `wave_driver.py launch-verify`; IMPL-1, Agent 1 | OP-03 reading | Orchestrator integrator |
| `docs/audits/operator-findings-20261013-2143-gate-identity-and-launch-polish.md#OP-05` | the on-demand start-impl reference read by orchestrators; IMPL-1, Agent 1 | OP-05 reading | Orchestrator integrator |
| `docs/audits/operator-findings-20261013-1616-verifier-gate-reuse-effect.md#OP-02` | draft preflight and the staged readers re-checking a verification's reuse claim; IMPL-2, Agent 2 | OP-02 reading and this round's verifier publishing its reuse claims from its own process | Orchestrator integrator |
| `docs/impl-guides/operator-findings-20261013-1616-verifier-gate-reuse-effect-verify-report-20261013-2116.md#IV-01` | `tests/test_round_evidence.py` boundary test; IMPL-2, Agent 2 | IV-01 reading | Orchestrator integrator |
| `docs/impl-guides/operator-findings-20261013-1616-verifier-gate-reuse-effect-verify-report-20261013-2116.md#IV-02` | `round_evidence.py gate-run` and `gate-reuse`; IMPL-2, Agent 2 | IV-02 reading | Orchestrator integrator |
| `docs/audits/operator-findings-20261013-2143-gate-identity-and-launch-polish.md#OP-01` | `round_evidence.py gate-run`, run by the orchestrator; IMPL-2, Agent 2 | OP-01 reading on this round's report | Orchestrator integrator |
| `docs/audits/operator-findings-20261013-2143-gate-identity-and-launch-polish.md#OP-04` | `round_evidence.py` receipt admission; IMPL-2, Agent 2 | OP-04 reading | Orchestrator integrator |

## Cards

### IMPL-1: The final close's readings follow the round's subset, `launch-verify` refuses repair inputs without a verification up front, and the on-demand example follows cut 2

**Source:** `docs/audits/operator-findings-20261013-2143-gate-identity-and-launch-polish.md#OP-02`, `docs/audits/operator-findings-20261013-2143-gate-identity-and-launch-polish.md#OP-03`, `docs/audits/operator-findings-20261013-2143-gate-identity-and-launch-polish.md#OP-05`
**Severity/Priority:** low
**Workstream:** A — Launch polish
**Wave:** 1
**Reasoning tier:** standard
**Test baseline:** `Ran 5159 tests in 1675.1s across 103 modules (0 failed)`, `python3 tools/concurrent_test_run.py`, measured at `c5ca5ddbf15c710845afe4765530affc1a204d7d` (log SHA-256 `6eeb316da456c97386540149d39deb2cc858576e3694ea98a1e37d6ff77fb123`); the tree at the guide's base differs from it only under `docs/`. Modules: `tests.test_wave_driver` 200.8 s (above the foreground bound: background it, then block once).

#### Context

The cut-3 delivery's Agent 1 noticed two gaps it left alone (`/Users/botmateusz/.local/share/plumbrule/delivery-evidence/overhead-cuts-20261013/cut3/returns/agent1.txt`, deviation 4). `close_round`'s `readings` step in `tools/wave_driver.py` keeps only cards named by close-round's own `--cards`, while its collect uses close-round's `--cards` or, without it, the subset the run declared at prepare (`launch-input.json` `cards`), so a repair round closed without `--cards` reads every card's reading. `launch_verify` accepts `--measurement-repairs` and `--attempt-context` without `--verification`; only its `collect` step refuses them, after the capture step ran. The progress example on line 16 of `references/start-impl-on-demand.md` still shows a walk for a merged card whose DoD names no probe (E-05 of `docs/audits/operator-findings-20261013-2143-gate-identity-and-launch-polish.md`).

#### Reading at guide time

`docs/audits/operator-findings-20261013-2143-gate-identity-and-launch-polish.md#OP-02` — From the repository root: `python3 -c "import unittest as u;r=u.TextTestRunner(stream=open('/dev/null','w'),verbosity=0).run(u.defaultTestLoader.loadTestsFromNames(['tests.test_wave_driver.CloseRoundTests.test_the_final_readings_follow_the_round_s_declared_card_subset']));print({'run':r.testsRun,'failures':len(r.failures),'errors':len(r.errors),'skipped':len(r.skipped)})"`

Value at emission: At emission head `581c3354`: `{'run': 1, 'failures': 0, 'errors': 1, 'skipped': 0}` (the test does not exist yet)

`docs/audits/operator-findings-20261013-2143-gate-identity-and-launch-polish.md#OP-03` — From the repository root: `python3 -c "import unittest as u;r=u.TextTestRunner(stream=open('/dev/null','w'),verbosity=0).run(u.defaultTestLoader.loadTestsFromNames(['tests.test_wave_driver.LaunchVerifyTests.test_repair_inputs_without_a_verification_are_refused_before_any_step']));print({'run':r.testsRun,'failures':len(r.failures),'errors':len(r.errors),'skipped':len(r.skipped)})"`

Value at emission: At emission head `581c3354`: `{'run': 1, 'failures': 0, 'errors': 1, 'skipped': 0}` (the test does not exist yet)

`docs/audits/operator-findings-20261013-2143-gate-identity-and-launch-polish.md#OP-05` — From the repository root: `python3 -c "t=open('references/start-impl-on-demand.md').read();print({'walk_shown_without_a_probe':'Walk: 5 bullets' in t})"` — proxy: the substring `Walk: 5 bullets`, the example's unconditional walk line; negative control: `references/worker-execution-protocol.md`, which states the probe-conditioned walk → `{'walk_shown_without_a_probe': False}`

Value at emission: At emission head `581c3354`: `{'walk_shown_without_a_probe': True}`

#### What to do

1. In `tools/wave_driver.py`, make the `readings` step keep the cards of close-round's `--cards` or, without it, of the run's declared subset — the same subset its collect uses — and read every card only when neither names one.
2. Make `launch-verify` refuse `--measurement-repairs` or `--attempt-context` without `--verification` before its first step, naming the missing flag, with no stub tool run.
3. Add `CloseRoundTests.test_the_final_readings_follow_the_round_s_declared_card_subset` and `LaunchVerifyTests.test_repair_inputs_without_a_verification_are_refused_before_any_step` to `tests/test_wave_driver.py`.
4. In `references/start-impl-on-demand.md`, make the example's walk line follow cut 2: a merged card whose DoD names no probe shows its targeted tests and reading instead of a walk.

Before rewording any sentence, run `grep -rn` for it under `tests/`; a sentence a test outside this card's Scope pins stays byte-identical. Never edit `CLAUDE.md`, `tests/fixtures/skill-behaviour/context-budget.json` or `tests/test_skill_behaviour.py`: the orchestrator re-records context figures and updates `CLAUDE.md` once, at the final integration.

#### Scope
- Files: `tools/wave_driver.py`, `tests/test_wave_driver.py`, `references/start-impl-on-demand.md`
- New files: none
- Dependencies: none

#### Definition of Done
- [ ] OP-02's reading prints `{'run': 1, 'failures': 0, 'errors': 0, 'skipped': 0}` at the round's result commit, and its test fails against the code at the guide's base.
- [ ] OP-03's reading prints `{'run': 1, 'failures': 0, 'errors': 0, 'skipped': 0}` at the round's result commit, and its test fails against the code at the guide's base.
- [ ] OP-05's reading prints `{'walk_shown_without_a_probe': False}` at the round's result commit.
- [ ] Existing tests pass; the integrated whole-tree run and quality gates pass at the round's result commit.

#### Edge cases
- A round without any subset keeps reading every card's reading.
- `--verification` alone, or with either repair input, launches as at the guide's base.

#### Test scenarios
- **Unit:** the subset the `readings` step uses equals the one collect receives.
- **Integration:** close-round `--final` for a repair round prepared with a subset and closed without `--cards` writes required readings only for that subset.

#### Dependencies
- Blocked by: none
- Blocks: nothing

### IMPL-2: A reuse claim names the environment it was admitted under, and a run's identity covers every file and tool its argv starts

**Source:** `docs/audits/operator-findings-20261013-1616-verifier-gate-reuse-effect.md#OP-02`, `docs/impl-guides/operator-findings-20261013-1616-verifier-gate-reuse-effect-verify-report-20261013-2116.md#IV-01`, `docs/impl-guides/operator-findings-20261013-1616-verifier-gate-reuse-effect-verify-report-20261013-2116.md#IV-02`, `docs/audits/operator-findings-20261013-2143-gate-identity-and-launch-polish.md#OP-01`, `docs/audits/operator-findings-20261013-2143-gate-identity-and-launch-polish.md#OP-04`
**Severity/Priority:** high
**Workstream:** B — Reuse identity and its claims
**Wave:** 1
**Reasoning tier:** high
**Test baseline:** `Ran 5159 tests in 1675.1s across 103 modules (0 failed)`, `python3 tools/concurrent_test_run.py`, measured at `c5ca5ddbf15c710845afe4765530affc1a204d7d` (log SHA-256 `6eeb316da456c97386540149d39deb2cc858576e3694ea98a1e37d6ff77fb123`); the tree at the guide's base differs from it only under `docs/`. Modules: `tests.test_round_evidence` 206.6 s (above the foreground bound: background it, then block once), `tests.test_report_preflight` and `tests.test_verification_checks` under a minute each.

#### Context

`docs/impl-guides/operator-findings-20261013-1616-verifier-gate-reuse-effect-impl-guide-20261013-1622.md#IMPL-4` was verified `partial` by `docs/impl-guides/operator-findings-20261013-1616-verifier-gate-reuse-effect-verify-report-20261013-2116.md` (its `### IMPL-4` section): `gate-reuse --environment` admits the orchestrator's run from a verifier whose `PATH` differs, but draft preflight's re-check of a `reused from` claim (`tools/report_preflight.py` `full_gate_currency_error` → `_reused_identity_error` → `round_evidence.full_gate_reuse`) passes no environment file and misreads a digit run inside the recorded command as a commit, so the verifier's mandated preflight, and the staged readers that call it, refuse the reuse its `gate-reuse` admitted unless the process adopts the recorded selector values (the orchestrator committed that verification only under them). The same verification emitted `IV-01` (a boundary test that cannot fail: every case commits a blob the planner classifies `unknown`) and `IV-02` (a record binds argv[0] and declared tools only, so a `/bin/sh <script>` run outside the repository stays reusable after the script changes). `docs/audits/operator-findings-20261013-2143-gate-identity-and-launch-polish.md#OP-01` asks the run to record `git`, `node` and `shellcheck`, and `docs/audits/operator-findings-20261013-2143-gate-identity-and-launch-polish.md#OP-04` to pin `LIFECYCLE_STAGED_ROLES` to `finding_guard`'s lifecycle roles. The card repeats a `partial` card, so it runs at `high`.

#### Reading at guide time

`docs/audits/operator-findings-20261013-1616-verifier-gate-reuse-effect.md#OP-02` — From the repository root: `python3 -c "import unittest as u;r=u.TextTestRunner(stream=open('/dev/null','w'),verbosity=0).run(u.defaultTestLoader.loadTestsFromNames(['tests.test_round_evidence.GateEnvironmentHandoverTests.test_gate_reuse_under_the_recorded_environment_admits_a_run_from_a_process_with_another_path','tests.test_wave_driver.LaunchVerifyTests.test_launch_verify_records_the_gate_environment_in_the_envelope']));print({'run':r.testsRun,'failures':len(r.failures),'errors':len(r.errors),'skipped':len(r.skipped)})"`

Value at emission: At emission head `089d39d9`: `{'run': 2, 'failures': 0, 'errors': 2, 'skipped': 0}` (neither test exists yet)

`docs/impl-guides/operator-findings-20261013-1616-verifier-gate-reuse-effect-verify-report-20261013-2116.md#IV-01` — `python3 -c 'import sys, unittest; sys.path.insert(0, "."); from tools import round_evidence as ev; o = ev.full_gate_boundary; ev.full_gate_boundary = lambda root, tree: {**o(root, tree), "receipt_roles": [*ev.LIFECYCLE_STAGED_ROLES, "documentation"]}; r = unittest.TextTestRunner(stream=open("/dev/null", "w"), verbosity=0).run(unittest.defaultTestLoader.loadTestsFromNames(["tests.test_round_evidence.FullGateReuseTests.test_a_boundary_that_omits_the_path_s_role_keeps_it_a_gate_input"])); print({"run": r.testsRun, "failures": len(r.failures), "errors": len(r.errors)})'` (run from the repository root)

Value at emission: {'run': 1, 'failures': 0, 'errors': 0}

`docs/impl-guides/operator-findings-20261013-1616-verifier-gate-reuse-effect-verify-report-20261013-2116.md#IV-02` — `python3 -c 'import json, shlex, shutil, subprocess as sp, sys, tempfile, pathlib as pl; sys.path.insert(0, "."); from tools import round_evidence as ev; d = pl.Path(tempfile.mkdtemp()); r = d / "repo"; r.mkdir(); g = lambda *a: sp.run(["git", "-C", str(r), *a], check=True, capture_output=True, text=True).stdout.strip(); g("init", "-q"); g("config", "user.email", "v@example.invalid"); g("config", "user.name", "v"); (r / ".plumbrule").mkdir(); (r / ".plumbrule" / "full-gate-boundary.json").write_text(json.dumps({"schema": "plumbrule-full-gate-boundary-v1", "unread": ["docs/impl-guides/"], "reason": "the gate reads no report"})); g("add", "-A"); g("commit", "-qm", "b"); m = g("rev-parse", "HEAD"); s = d / "gates.sh"; s.write_text("echo ok\n"); argv = ["/bin/sh", str(s)]; rec = ev.full_gate_run(r, ["quality gates"], argv, log=d / "q.log"); p = "docs/impl-guides/x-impl-report-20990101-0000.md"; (r / p).parent.mkdir(parents=True); fence = chr(96) * 3; (r / p).write_text("# r\n\n" + ev.FULL_GATE_RUNS_HEADING + "\n\n" + fence + "json\n" + ev.canonical_json(rec).rstrip("\n") + "\n" + fence + "\n"); g("add", "-A"); g("commit", "-qm", "r"); h = g("rev-parse", "HEAD"); reuse = lambda: ev.full_gate_reuse(r, m, h, implementation_report=p, gate="quality gates", command=shlex.join(argv))["reusable"]; before = reuse(); s.write_text("exit 1\n"); after = reuse(); print({"reusable_before_edit": before, "reusable_after_script_edit": after}); shutil.rmtree(d)'` (run from the repository root)

Value at emission: {'reusable_before_edit': True, 'reusable_after_script_edit': True}

`docs/audits/operator-findings-20261013-2143-gate-identity-and-launch-polish.md#OP-01` — From the repository root: `python3 -c "import re,json,pathlib;f=chr(96)*3;v=[(m.group(1),x) for x in pathlib.Path('docs/impl-guides').glob('*.md') for m in [re.search(r'-impl-report-(\d{8}-\d{4})\.md$',x.name)] if m];t=max(v)[1].read_text(encoding='utf-8').split('\n## Full-gate runs\n',1)[1].split('\n## ',1)[0];print([sorted(json.loads(b)['executables']) for b in re.findall(f+'json\n(.*?)\n'+f,t,re.S)])"` — proxy: the newest implementation report by its own minute stamp, its `## Full-gate runs` section cut at the next heading, and its fenced JSON blocks; negative control: `docs/impl-guides/operator-findings-20261013-1616-verifier-gate-reuse-effect-impl-guide-20261013-1622-impl-report-20261013-1908.md`, whose runs predate the change → `[['python3'], ['/bin/sh']]`

Value at emission: At emission head `581c3354`: `[['python3'], ['/bin/sh']]`, read from `docs/impl-guides/operator-findings-20261013-1616-verifier-gate-reuse-effect-impl-guide-20261013-1622-impl-report-20261013-1908.md`

`docs/audits/operator-findings-20261013-2143-gate-identity-and-launch-polish.md#OP-04` — From the repository root: `python3 -c "import unittest as u;r=u.TextTestRunner(stream=open('/dev/null','w'),verbosity=0).run(u.defaultTestLoader.loadTestsFromNames(['tests.test_round_evidence.ReceiptRoleCensusTests.test_the_receipt_roles_equal_finding_guard_s_lifecycle_roles']));print({'run':r.testsRun,'failures':len(r.failures),'errors':len(r.errors),'skipped':len(r.skipped)})"`

Value at emission: At emission head `581c3354`: `{'run': 1, 'failures': 0, 'errors': 1, 'skipped': 0}` (the test does not exist yet)

#### What to do

1. Make a verification's reuse claim name the environment file it was admitted under: the Global checks cell of each reused full-gate row carries that file's path and SHA-256 beside ``reused from `<R>` ``; draft preflight and every reader that re-checks the claim read the file (refusing a missing file or a digest mismatch) and pass it to `full_gate_reuse(..., environment=...)`. A claim naming no file keeps today's comparison. Read the claim's commit from the `reused from` match only, never from a digit run inside the recorded command.
2. Make `impl-verify/SKILL.md` and `references/protected-delivery-evidence.md` state that the reuse cell names that file; keep both within 1,000 B of growth together.
3. In `tests/test_round_evidence.py`, make `FullGateReuseTests.test_a_boundary_that_omits_the_path_s_role_keeps_it_a_gate_input` commit, for each case, a blob the planner classifies as that case's receipt role, so it fails when `_staged_gate_commit_proof` stops consulting `receipt_roles`.
4. In `tools/round_evidence.py`, make `gate-run` record and `gate-reuse` re-probe the SHA-256 of every argv element that resolves to an existing file outside the repository (a script such as `quality_gates.sh`), and record `git`, `node` and `shellcheck` whenever each resolves on the run's `PATH`; the record's key set stays unchanged and nothing recorded is executed.
5. Add `ReceiptRoleCensusTests.test_the_receipt_roles_equal_finding_guard_s_lifecycle_roles` to `tests/test_round_evidence.py`, without importing `finding_guard` into `tools/round_evidence.py`.

Before rewording any sentence, run `grep -rn` for it under `tests/`; a sentence a test outside this card's Scope pins stays byte-identical. Never edit `CLAUDE.md`, `tests/fixtures/skill-behaviour/context-budget.json` or `tests/test_skill_behaviour.py`: the orchestrator re-records context figures and updates `CLAUDE.md` once, at the final integration.

#### Scope
- Files: `tools/round_evidence.py`, `tests/test_round_evidence.py`, `tools/report_preflight.py`, `tests/test_report_preflight.py`, `tests/test_verification_checks.py`, `impl-verify/SKILL.md`, `references/protected-delivery-evidence.md`
- New files: none
- Dependencies: none

#### Definition of Done
- [ ] `docs/audits/operator-findings-20261013-1616-verifier-gate-reuse-effect.md#OP-02`'s reading prints `{'run': 2, 'failures': 0, 'errors': 0, 'skipped': 0}` at the round's result commit, and this round's verifier publishes its reuse claims through draft preflight and the staged readers from its own process, without adopting the recorded selector values.
- [ ] `IV-01`'s reading prints at least one failure at the round's result commit.
- [ ] `IV-02`'s reading prints `{'reusable_before_edit': True, 'reusable_after_script_edit': False}` at the round's result commit.
- [ ] `docs/audits/operator-findings-20261013-2143-gate-identity-and-launch-polish.md#OP-01`'s reading lists `git`, `node` and `shellcheck` in both records of this round's implementation report.
- [ ] `docs/audits/operator-findings-20261013-2143-gate-identity-and-launch-polish.md#OP-04`'s reading prints `{'run': 1, 'failures': 0, 'errors': 0, 'skipped': 0}` at the round's result commit.
- [ ] Existing tests pass; the integrated whole-tree run and quality gates pass at the round's result commit.

#### Edge cases
- A claim whose named environment file differs from its digest, or is missing, refuses.
- A recorded argv element inside the repository stays covered by the committed-tree comparison and is not digested twice.

#### Test scenarios
- **Unit:** the claim's commit and environment file are read from their own spans; a digit run in the command is never a commit.
- **Integration:** draft preflight over a verification report whose reuse claim names the environment file admits it from a process whose `PATH` differs; a script edited after the run refuses reuse.

#### Dependencies
- Blocked by: none
- Blocks: nothing

## Execution plan

Resolve runtime and workspace mode per `references/runtime-execution.md`. Compose by ownership and dependencies first; split by tier/profile only when the launch call requires it. All waves remain inside this guide's initial `/start-impl` attempt. Each agent owns its listed files, and no agent line carries a tier range. Every agent runs natively on Claude.

### Guide execution wave 1 (parallel)
- **Agent 1 — Workstream A: Launch polish** — IMPL-1 — files: `tools/wave_driver.py`, `tests/test_wave_driver.py`, `references/start-impl-on-demand.md` — complexity: S — reasoning: standard
- **Agent 2 — Workstream B: Reuse identity and its claims** — IMPL-2 — files: `tools/round_evidence.py`, `tests/test_round_evidence.py`, `tools/report_preflight.py`, `tests/test_report_preflight.py`, `tests/test_verification_checks.py`, `impl-verify/SKILL.md`, `references/protected-delivery-evidence.md` — complexity: L — reasoning: high

| Guide execution wave | Agents | Cards | Complexity | Reasoning | Start profile | Dependencies | Target repository | Fast lane | Wave lane | Full lane |
|---|---|---|---|---|---|---|---|---|---|---|
| 1 | 2 | 2 | L | standard, high | default | none | `/Users/botmateusz/workspaces/claude/claude-skills-overhead-cuts` | `full — no shallower recall admission` | `full — no shallower recall admission` | `python3 tools/concurrent_test_run.py` |

Worker targeted commands: each card's own readings plus `python3 -m unittest` of its `#### Scope` test modules and of every test module that names a file the card changes. The orchestrator runs the integrated whole-tree gate once at the round's final integration commit through `round_evidence.py gate-run` under the host lock with a frozen `ASYSTENT_REPRO_ROOT`.

## Handoff
- Source: `docs/audits/operator-findings-20261013-2143-gate-identity-and-launch-polish.md`
- Scope: `docs/audits/operator-findings-20261013-2143-gate-identity-and-launch-polish.md#OP-02`, `docs/audits/operator-findings-20261013-2143-gate-identity-and-launch-polish.md#OP-03`, `docs/audits/operator-findings-20261013-2143-gate-identity-and-launch-polish.md#OP-05`, `docs/audits/operator-findings-20261013-1616-verifier-gate-reuse-effect.md#OP-02`, `docs/impl-guides/operator-findings-20261013-1616-verifier-gate-reuse-effect-verify-report-20261013-2116.md#IV-01`, `docs/impl-guides/operator-findings-20261013-1616-verifier-gate-reuse-effect-verify-report-20261013-2116.md#IV-02`, `docs/audits/operator-findings-20261013-2143-gate-identity-and-launch-polish.md#OP-01`, `docs/audits/operator-findings-20261013-2143-gate-identity-and-launch-polish.md#OP-04`
- State: `planned`
- Evidence: `63be3fc2de87bffcaed4c80dae356d03c26d4e61`; each reading re-run at that commit reproduces its value at emission or, for a repeated card, its current value
- Next: `/start-impl docs/impl-guides/operator-findings-20261013-2143-gate-identity-and-launch-polish-impl-guide-20261013-2145.md`
