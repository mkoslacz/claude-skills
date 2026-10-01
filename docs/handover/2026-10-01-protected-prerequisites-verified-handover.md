# Verified protected-prerequisite repair — consumer handover

Recorded 2026-10-01. Toolkit version 15.3.0. This is the completed implementation/verification/outcome and local activation handover for the existing protected-prerequisites package. The separate public terminal driver owns final attestation; this document does not mint it. The earlier blocked handover remains immutable historical evidence.

## Delivered scope and exact refs

| Subject | Exact evidence |
|---|---|
| Final implementation code | `c01e0fd13eb70a97e2c976310e33a19f834d12bc`; includes core capability commits `ea4254d38f4c4940374e4b1313b122464f61a001` and `b49df938c020022d7b97ab570232eb2f62464648` |
| Continued implementation report / full-gate measured HEAD | `f384f85b9073b65647112ed22ce61c1d5a3ab839`, `docs/impl-guides/protected-prerequisites-impl-report-20261001-1033.md` |
| Independent verification publication | `228963263e2681f7f596d781202fba6cdf46d12c`, `docs/impl-guides/protected-prerequisites-verify-report-20261001-1132.md` |
| Fresh closing outcome measured HEAD | `9cad1accf104969deea5c438267eb0618ba452f0` |
| Outcome publication and installed activation ref | `8443cbf0cf6f8e44a47aa950239fe584f15d782a`, `docs/audits/outcome-review-operator-findings-20260930-2244-protected-prerequisites-20261001-1158.md` |
| Original package | `docs/audits/operator-findings-20260930-2244-protected-prerequisites.md`; `docs/impl-guides/operator-findings-20260930-2244-protected-prerequisites-impl-guide-20260930-2244.md`; its `-goal.md`; `docs/impl-guides/review-cycle-protected-prerequisites-20260930-2244.md` |
| Retained history / current iteration and stages | `docs/handover/2026-10-01-protected-prerequisites-blocked-handover.md`; `docs/cycle-state/review-cycle-protected-prerequisites-20260930-2244-ledger-20260930-2304.md`; sibling `-stages-20260930-2304.md` |

The original Goal, First guide, Parent cycle and IMPL-1 identity are unchanged. Formal delivery round is 1/5. The original internal repair limit of one was extended by Mateusz's native message “Dodaje 2 rundy i komtynuuj”; three internal repair cycles are consumed (3/3). That grant, its canonical message hash and every previous negative run remain in the same ledger. It does not alter the consumer's separate two-new-attempt cap or consumed historical terminal recovery.

`external-temporary-storage` provides a physically separate writable temporary resource outside Git, bound to the existing worktree owner's lease, device/inode, capacity admission and teardown. `process-inspection` grants only the exact genuine root-owned `/bin/ps` execution rule. Its caller, source, shared Git and unrelated paths remain protected. Both capabilities are explicit in the public request; defaults remain unchanged. No symlink/Git-environment disguise, process stub, assertion weakening, consumer test edit or blanket unsandboxing was used.

## Proof and ownership

| Reading | Actual result and evidence |
|---|---|
| Four unchanged selectors before repair | 3 failures + 1 PermissionError, native exit 1, 0.667 s. `before-four-tests/measurement-1.json`, SHA256 `20b4c883848155dec4f9d9ffae44b6117321edc6a58bcf6ea453eb75aabf5011` |
| Fresh protected verification | Astra/ultra owner `01a0f6b4-2871-7660-9e92-13a7a4f7333f`; IMPL-1 verified, 7/7 DoD, all 3 Global checks PASS, no IV. Exact four selectors: 4/4 in 0.700 s, native 0; SHA256 `55b8bbc993f7aa4a7e8e1de8042972a3517964151a7d90000441fa7b4801169d` |
| Fresh protected outcome | Different Astra/ultra owner `01a0f6dd-cca5-7360-8f82-593e02e8967b`; OP-01–OP-03 achieved, no EFF. Four selectors: 4/4 in 0.696 s, native 0; SHA256 `d90b89639a15f115058a6b21bbf99b64cc4bbafa4f4c088bc66ccd5a4e3aa4fa` |
| Cheap prerequisites | Outcome measurement 1: `TEMP_OUTSIDE_GIT_AND_PS_OWN_PID_OK`, native 0, SHA256 `5644d7f2c43fdee3d00167f65629bc1d1adc598865823e129d9b8cd0f58c9251`. Measurement 2 independently reads genuine no-Git exit 128, writable nonsymlink temp and real own-PID ps exit 0; SHA256 `4b37d7f1990e3f12be0cc31868838747b9841b5b0b8d8ba46cf0a32a695e5047` |
| Failure/isolation controls | Each missing capability fails natively; intentional exit 23 preserves both streams; timeout and capacity refusal remain failures. Verification checked 15/15 direct/symlink/sibling refs/hooks denials. Outcome checked six protected write-open denials. Success/failure/timeout cleanup and final audits show zero managed resources and unchanged source/Git. |
| Assertion sensitivity | 16 conclusive matches from 18 managed probe attempts against 237 new/changed assertions; two baselines refused because their default temp remained inside Git. They are retained refusals, not PASS. Supplemental probes supplied the required 16 matches. |
| Published full toolkit block | Fresh authorized host producer at `f384f85b9073b65647112ed22ce61c1d5a3ab839`: 4496 tests, 84 modules, 0 failed; suite 1053.1 s, full block 1069.660591959 s; 12/12 quality stages. Coverage floors passed: finding 93%, tools 88%, scratch 87%, phase 88%, learning 98%. Ruff format/check, mypy, shellcheck, payload and lossless passed. Full log SHA256 `77ef91985b88d68cb5c762d2b9038192ee92901900fbba7c1aa36547d600bd75`. |

The full-access implementing/host producer is not an independent verifier. Standard implementation and ordinary corrections used Luna/max; security-sensitive admission, evidence binding and lifecycle continuation used Astra/ultra under the toolkit contract. Fresh verifier and outcome owners both used read-only protected native Codex at Astra/ultra, distinct native identities and pinned clean HEADs. The verifier independently read the fresh same-HEAD gate evidence and full log through the supported bridge; no older red gate was called green or reused as fresh.

Evidence root (all relative evidence names above resolve here):
`/Users/botmateusz/.local/share/plumbrule/delivery-evidence/toolkit-protected-prerequisites-20260930/`.
The full broker directories are retained byte-for-byte under `verification2/broker-retained/` and `outcome1/broker-retained/`; their manifests retain every file SHA256. Exact commands, start/end times, native exits and complete output are in each launch/publication/gate record. Original temporary evidence paths in reports have stable copies there. The raw report drafts are retained.

Two publication-format corrections were mechanical and did not change independent judgments: verification stripped base64url padding from ten encoded probe cells with decoded-byte equality checks, and named the existing prompt/context-byte dimension; outcome named that same dimension before its existing 35302-byte value. Native author/admission, evidence, values, scope, verdict and Handoff were preserved. First refused publications and subsequent ordinary passing gates remain in `verification2/publication*` and `outcome1/publication*`; normalization records bind raw/published hashes. No new semantic owner or model run was substituted.

Actual native cumulative counters: verifier 15,238,239 total tokens (14,300,928 cached input), 2128.858 s; outcome 6,315,839 total tokens (6,059,008 cached input), 793.052 s. These are per-owner cumulative counters, not the whole-task bill; reasoning tokens are already included in output and are not added twice. Earlier actual worker counters and every red/refused attempt are retained in the implementation report and `recovery2/`, `recovery3/`. Whole-task money telemetry is **unavailable**, not estimated. Short transport polls never killed a healthy measurement.

## Local activation and preserved boundaries

After both independent verdicts were published, the primary checkout at `/Users/botmateusz/workspaces/claude/claude-skills` was fast-forwarded from `dd6154688f467f729cce31c70084c06f57187487` to `8443cbf0cf6f8e44a47aa950239fe584f15d782a` on its existing `codex/round12-toolkit-repairs` branch. `./install.sh` exited 0 from that primary checkout at 2026-10-01T10:10:45Z readback. It linked 30 skills per target (60 total), pruned zero, and set the ordinary local hook path to `hooks`.

Exact installed targets are `/Users/botmateusz/.codex/skills/<skill>` and `/Users/botmateusz/.claude/skills/<skill>`, each resolving to `/Users/botmateusz/workspaces/claude/claude-skills/<skill>`. In particular `review-cycle`, `start-impl`, `impl-verify`, `outcome-review` and their `references` resolve to this primary checkout. `activation/readback.json` records all 60 exact paths and payload hashes; `activation/commands.json` and `command-1.log`, `command-2.log` retain actual commands/results. Later documentation/terminal fast-forwards do not change these symlink targets; final readback records the terminal ref.

All four pre-existing unrelated untracked files retain their original hashes (recorded in `activation/readback.json`). Consumer source, tests, acceptance probes and lifecycle artifacts were never edited. Consumer local HEAD remains clean `6841109ca9b6e72e5cc13decaaf6500f4a50917b`; locally recorded `origin/main` and peeled `v0.1.0a0` remain `7e463e91aee5d921e012035d67138b61ad64c868`. No remote fetch/push, release, tag change, real provider/data, beta implementation, service or deployment occurred. Local installed skills are active; this is not consumer deployment.

Two early optional CLI smoke tests in the original execution invoked Claude with empty input, exited 1 and created no model task/message. That violated the no-Claude-launch constraint and remains disclosed, not erased. Subsequent commands and all fresh independent owners used the retained no-Claude PATH; the installer only updates filesystem links and launches no Claude. Owned development worktrees remain for provenance; this is distinct from the zero remaining managed measurement resources. No unrelated worktree, branch or file was pruned.

## Exact supported prerequisite route for the waiting consumer session

First read the activated `AGENTS.md`, `CLAUDE.md`, `references/runtime-execution.md`, `references/full-measurements.md`, `references/managed-probe-worktrees.md` and the two consumer continuation documents below. Follow ordinary protected Codex admission/collection against the consumer's actual pinned clean HEAD with a fresh independent owner at the required model/effort. A full-access host fixture is not that admission. The generated public tool is `plumbrule_workspace`; use action `run-measurement` with the explicit capabilities and limits below. Do not override TMPDIR/TMP/TEMP, create an in-checkout disguise or add a broad sandbox exception.

Before any costly gate, send this exact cheap request to the admitted public tool (the command is the documented prerequisite in `references/full-measurements.md`):

```json
{
  "action": "run-measurement",
  "capabilities": [
    "external-temporary-storage",
    "process-inspection"
  ],
  "command": [
    "python3",
    "-B",
    "-c",
    "import os, pathlib, stat, subprocess, tempfile\nwith tempfile.TemporaryDirectory(prefix='plumbrule-prerequisite-') as value:\n p=pathlib.Path(value).resolve(); f=p/'write-check.txt'; f.write_text('ok')\n if f.read_text()!='ok': raise SystemExit('TEMP_WRITE_FAILED')\n g=subprocess.run(['git','-C',str(p),'rev-parse','--show-toplevel'],capture_output=True,text=True)\n if g.returncode==0 or 'not a git repository' not in g.stderr.lower(): raise SystemExit('GIT_NO_ROOT_FAILED:'+g.stderr)\n ps_path=pathlib.Path('/bin/ps'); ps_info=ps_path.stat()\n if ps_info.st_uid!=0 or not stat.S_ISREG(ps_info.st_mode): raise SystemExit('PS_SYSTEM_BINARY_FAILED')\n q=subprocess.run(['/bin/ps','-p',str(os.getpid()),'-o','pid=,ppid=,command='],capture_output=True,text=True)\n if q.returncode or not any(row.split() and row.split()[0]==str(os.getpid()) for row in q.stdout.splitlines()): raise SystemExit('PS_OWN_PID_FAILED:'+q.stderr+q.stdout)\n print('TEMP_OUTSIDE_GIT_AND_PS_OWN_PID_OK')\n f.unlink()"
  ],
  "kind": "reading",
  "max_live_owners": 1,
  "max_managed_bytes": 1000000000,
  "max_output_bytes": 16384,
  "min_free_bytes": 100000000,
  "timeout": 30
}
```

Require native exit 0, the exact marker, valid evidence, source/Git unchanged and clean closeout. A refusal or native nonzero remains a failure and prevents the dependent costly run; preserve the full result.

For the consumer's own admitted checkout, the four unchanged selectors use this exact request:

```json
{
  "action": "run-measurement",
  "capabilities": [
    "external-temporary-storage",
    "process-inspection"
  ],
  "command": [
    "/Users/botmateusz/workspaces/asystent-2/.venv/bin/python3",
    "-m",
    "unittest",
    "-v",
    "tests.test_check_runner.ReleaseRef.test_outside_a_checkout_the_ref_is_the_string_unknown",
    "tests.test_release.GitIdentity.test_outside_a_checkout_the_sha_falls_back_rather_than_raising_or_borrowing",
    "tests.test_release.GitIdentity.test_worktree_dirtiness_outside_a_checkout_is_false_rather_than_an_error",
    "tests.test_modules_runner.OneWorkTable.test_after_a_run_no_module_process_survives"
  ],
  "kind": "reading",
  "max_live_owners": 2,
  "max_managed_bytes": 4294967296,
  "max_output_bytes": 4194304,
  "min_free_bytes": 1073741824,
  "timeout": 180
}
```

The consumer interpreter above already exists. With a toolkit-root admission (as in these independent proof runs), importing a consumer test also requires a consumer-specific Python import context; the report's exact request removes the toolkit cwd from `sys.path` and inserts the read-only consumer root. The first verifier import collision is retained as a failed launch, followed by its corrected context. No test source was changed. For a consumer-root admission the `-m unittest` request above naturally loads the measured consumer checkout.

## Separate Asystent continuation and remaining limitations

Required exact consumer readings:

- `/Users/botmateusz/workspaces/asystent-2/docs/context/i1-alpha-acceptance-intake-20260930-2215.md` — diagnosis and reconciliation of all 14 historical open refs.
- `/Users/botmateusz/workspaces/asystent-2/docs/handover/2026-09-29-i1-alpha-to-beta-handover.md` — continuation contract.

Documentation IV-01 is formally closed at `4fc70f38ace7246a2132caeeea982e5f0498ede1`. The other 14 refs remain open; the historical strict sweep remains 77/78; **new acceptance attempts remain 0/2**. No full consumer acceptance run was started by this toolkit repair.

The historical 77/78 failure concerned original OP-01's unseeded control arm. Its stdout/stderr and temporary copy were discarded, and the isolated control later passed. Its cause remains **unknown** and must not be attributed to this broker defect. The byte-identical historical `prior-protected-check-measurement-9.json`, SHA256 `b1aaa0c5d0f60f4cde16ebb6fe603d147862a255a82ec29cb93b654975c89fc7`, is historical evidence, never a new run. The earlier Sol/ultra prerequisite review confirms the limitation, not an impl-verify verdict.

The waiting consumer session must perform its own authorized minimal OP-01 log-capture supplement before one justified full strict sweep: retain each of the three labeled arms' exact argv/cwd, separate stdout/stderr, exit/timeout/launch error, safe offline environment keys and hashes before cleanup. Preserve seeds, assertions, `at_target`, 1800-second arm and 5400-second OP-01 deadlines. Its exact future strict command, executed only through its supported protected measurement/gate route with declared bounds and existing gate locks, is:

```text
env -u PYTHONPATH python3 acceptance/run.py --strict --jsonl --jobs 6 --probe-timeout 900 --no-cache
```

That consumer supplement, sweep, reconciliation and acceptance closure are not executed or authorized anew by this handover. Preserve its existing subject/history and consumed old terminal-recovery claim.

The native managed sandbox is macOS-only. It cannot nest itself; a toolkit self-test full gate therefore uses the documented fresh same-HEAD host mechanical producer and protected read-only evidence bridge, not a protected general-purpose host executor. This does not change the ordinary consumer measurement route. Capacity is conservative admission, not a live disk quota or a physical-reclaim promise. The skill payload gate passed at 47,991/48,000 bytes for review-cycle (9-byte headroom warning); no ceiling was raised. Whole-task money remains unavailable. The top-level session owns exactly one local V3 memory receipt and the public terminal driver owns final cycle attestation.
