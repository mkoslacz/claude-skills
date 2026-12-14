# Implementation guide — B-14 managed probes, shared guardian and final-gate gitlinks

**Toolkit version:** 16.12.89
**Source:** `docs/audits/operator-findings-20261214-1315-b14-swiftpm-guardian-and-gitlink.md`
**Generated:** 2026-12-14 14:28:00 CET
**Severity filter:** medium
**Start profile:** default
**Goal doc:** `docs/impl-guides/b14-swiftpm-guardian-and-gitlink-impl-guide-20261214-1428-goal.md`
**First guide:** `docs/impl-guides/b14-swiftpm-guardian-and-gitlink-impl-guide-20261214-1428.md`
**Parent cycle:** `docs/impl-guides/review-cycle-delivery-20261214-1428.md`
**Acceptance sweep:** none

## Triage notes

All three high-severity findings clear the parent cycle's medium floor. The source's example uses `low`, which selects the same rows. The specification is `docs/specs/b14-swiftpm-guardian-and-gitlink-20261214-1315.md`. B-04 applies to every writer. One initial attempt covers all three cards within 5 rounds and a two-observation stall window.

| Finding | Disposition | Route and reason |
|---|---|---|
| OP-01 | IMPL-1, managed SwiftPM and Xcode child execution | `standard/default`. Use the existing managed lease, fixed argv shapes and the existing XCTest reader. The outer confinement and its authority stay fixed. |
| OP-02 | IMPL-2, a single host guardian | `high/default`. The host command contract, registration copy and both runtime procedures must share a new ownership and delivery protocol. Its author must design how a caller's observed authority, the live host and the intended recipient stay bound through concurrent startup, cross-runtime delivery and host changes, including failures of that proof. |
| OP-03 | IMPL-3, final-gate gitlinks | `standard/default`. The source fixes the index predicate, exact detached materialization and both production callers. The fixtures can observe the entire change. |

### Lineage and attempts

At `fc4b29141d1c754260d572bb7e0ca21875d080a1`, `python3 references/finding_guard.py open --root .` shows all three source refs unplanned. The exact context-packet request selected full reads because G-295 is a decision identifier. The source, specification and decision were read in full. No other open ref in this tree asks for these three changes.

- SwiftPM lease wiring has zero prior attempts. The consumer's verification at `a4882f1` exposed the refusal. The parked `feat/swift-probe-runner-20261005` work concerns test discovery and XCTest collection. Neither is an attempted B-14 lease repair.
- Single guardian has zero prior attempts. In the 2026-11-26 guardian cycle `docs/impl-guides/operator-findings-20261126-0005-guardian-mode-impl-guide-20261126-0049.md#IMPL-2` and `docs/impl-guides/operator-findings-20261126-0005-guardian-mode-impl-guide-20261126-0049.md#IMPL-4` described separate runtime hosts. Both read `partial` in the 04:25 and 17:18 reports for their own live acceptance. G-295 selected two hosts. Its replacement is new work. Those historical refs stay global and their live readings are outside this cycle.
- Gitlink admission has zero prior attempts. `77917ec6` supplied ignored environments. The separate `guardian/gitlink-gate-overlay-20261214` branch is one commit ahead by `git rev-list --count HEAD..guardian/gitlink-gate-overlay-20261214`. Its sole commit `499cb4ea` records a review and an uncommitted candidate, with no guide execution for this fix. Treat it as evidence only.
- No subject has two consecutive paperwork cycles or a failed attempt at its B-14 requirement. No decision or ratification is pending. The B-13 budget amendment route remains outside scope.

### Common boundaries

Work only in `/Users/botmateusz/workspaces/claude/claude-skills-b14` on `claude/b14-swiftpm-guardian-and-gitlink-20261214` and its admitted disposable workspaces under `.plumbrule/tmp.noindex/`. No change to a consumer checkout, live guardian, operator settings, source report, specification, `main`, `version.txt` or `CHANGELOG.md`. No merge to main, `./install.sh`, release, push or tag. Use temporary fixture homes, stub processes and synthetic repositories. No live guardian detection, messages, startup, mutation or teardown.

Use the qualified Python environment for all commands. Preserve existing tests and assertions. Where a former policy is superseded, keep its negative case at the remaining forbidden boundary and add the admitted positive case. No heuristic parsers, ambient permission widening, alternate lifecycle store, or weakening of tests, coverage floors or byte budgets. `python3 tools/skill_payload_budget.py` reports 4,365,295 B of orchestration and a 47,484 B largest skill at the planning base. Keep orchestration comfortably below 4,420,000 B and all skills at most 48,000 B with zero warnings. No skill body needs editing.

### Baseline and measurements

The qualified interpreter counted 7,399 tests in 195 discovered modules at `fc4b29141d1c754260d572bb7e0ca21875d080a1`. The count used `python3 -c 'import unittest; from pathlib import Path; from tools.concurrent_test_run import discover_modules; names=discover_modules(Path.cwd()); print(sum(unittest.defaultTestLoader.loadTestsFromName(n).countTestCases() for n in names))'`. This is a discovery count. It makes no claim about a passing execution, elapsed time or failing records. Apply `start-impl` baseline admission to the exact command and commit. Record a live comparison if required and retain any discrepancy. Each source command below ran verbatim with exit 0 at that base and reproduced its emission value.

The production checks below supplement the exact source readings. Integration owns the full local block and the combined budget check. Writers run the named focused tests and retain the evidence of the input, child call, resulting bytes, result and refusal controls. The critical-path register declares no running application.

## Cards

### IMPL-1: Confine SwiftPM and Xcode writes to the managed probe lease

**Source:** `docs/audits/operator-findings-20261214-1315-b14-swiftpm-guardian-and-gitlink.md#OP-01`
**Severity/Priority:** high
**Workstream:** A — managed Swift probes
**Wave:** 1
**Reasoning tier:** standard
**Critical business path:** none — `docs/plumbrule/critical-paths.md`
**Test baseline:** 7,399 tests across 195 modules, discovery at `fc4b29141d1c754260d572bb7e0ca21875d080a1` with `python3 -c 'import unittest; from pathlib import Path; from tools.concurrent_test_run import discover_modules; names=discover_modules(Path.cwd()); print(sum(unittest.defaultTestLoader.loadTestsFromName(n).countTestCases() for n in names))'`. Full gate `python3 tools/concurrent_test_run.py`. Timings unmeasured.

#### Context

The scratch runner supplies a native child boundary. The inner `_run` launches the validated argv without controlling the Swift cache roots or nested sandbox. An unavailable SDK can disappear behind the generic collection failure. Protect the managed tree while exposing the actual command result.

#### Reading at guide time

`python3 -c "import ast,pathlib as P;tree=ast.parse(P.Path('tools/probe_runner.py').read_text(encoding='utf-8'));strs={n.value for n in ast.walk(tree) if isinstance(n,ast.Constant) and isinstance(n.value,str)};fn=next(n for n in ast.walk(tree) if isinstance(n,ast.FunctionDef) and n.name=='_run');popen_kw={k.arg for n in ast.walk(fn) if isinstance(n,ast.Call) and isinstance(n.func,ast.Attribute) and n.func.attr=='Popen' for k in n.keywords if k.arg};print({'CLANG_MODULE_CACHE_PATH','SWIFTPM_MODULECACHE_OVERRIDE','--disable-sandbox'}.issubset(strs),{'env'}.issubset(popen_kw))"` — from the toolkit root

`docs/audits/operator-findings-20261214-1315-b14-swiftpm-guardian-and-gitlink.md#OP-01` — Read how: `python3 -c "import ast,pathlib as P;tree=ast.parse(P.Path('tools/probe_runner.py').read_text(encoding='utf-8'));strs={n.value for n in ast.walk(tree) if isinstance(n,ast.Constant) and isinstance(n.value,str)};fn=next(n for n in ast.walk(tree) if isinstance(n,ast.FunctionDef) and n.name=='_run');popen_kw={k.arg for n in ast.walk(fn) if isinstance(n,ast.Call) and isinstance(n.func,ast.Attribute) and n.func.attr=='Popen' for k in n.keywords if k.arg};print({'CLANG_MODULE_CACHE_PATH','SWIFTPM_MODULECACHE_OVERRIDE','--disable-sandbox'}.issubset(strs),{'env'}.issubset(popen_kw))"` — from the toolkit root

Value at emission: `False False` at `84aa4dd1`; target: `True True`

Reading subject: `tools/probe_runner.py`.

#### What to do

1. Trace `run-probes` from `references/scratch_workspace.py` through `_run_probes`, `ScratchWorkspace.run` and `_child_environment` to `tools/probe_runner.py`. Bind managed execution to the exact runner, lease, canonical working tree and admitted writable temp root under the existing native boundary. Use an explicit internal handoff. A directory name, caller-supplied environment, spec flag or standalone invocation cannot establish confinement. Reserve the managed selectors against overrides. Preserve the lease identity check for separately admitted external storage, capacity checks and the source and shared Git write denials.
2. Keep validation and execution on one argv path. In `_run` prepare a fresh writable, owner-private temp subtree for each managed Swift segment and pass an explicit child environment to `subprocess.Popen`. Point `TMPDIR`, `CLANG_MODULE_CACHE_PATH`, `SWIFTPM_MODULECACHE_OVERRIDE` and `XDG_CACHE_HOME` inside it. Route xcrun cache files, Xcode derived output and Swift output maps into lease-owned storage. Verify the destination actually used and handle native tools that cannot honour it with the precise refusal below. Keep the parent process environment intact.
3. For `swift test` and `swift build`, direct and via `xcrun`, supply a single lease-contained `--scratch-path` and a single `--disable-sandbox` inside established confinement only. Respect each safe explicit option independently, including an explicit scratch path in either token form. Refuse an unsafe, conflicting or missing path value before launch. Apply only Xcode-appropriate options to `xcrun xcodebuild test`. Preserve `&&` short circuit, one deadline and termination before cleanup. A successful build may precede a test and contributes zero cases. A build alone never satisfies falsifiability. Preserve the unsupported-runner refusal for non-test shapes outside the managed route.
4. Use structured command, exit and collection evidence for missing SDK, unsupported UI harness and tool write failures. Carry the actual bounded diagnostic and next step through baseline and mutated result JSON, identifying the failing phase and tool. Never infer a cause from fuzzy stderr or claim a missing XCTest is a red test. Keep unrelated XCTest failures, collection loss and ordinary refusals distinct. Restore mutated bytes and release temp paths on success, error, timeout and interruption.
5. In `references/managed-probe-worktrees.md` explain when `same-head-gate-before-verify` covers the full regression and quality gates on the measured HEAD. A mutation requires managed baseline, mutation, discrimination and restoration evidence. If unavailable, identify the missing capability or SDK and leave the measurement explicitly blocked. Host evidence cannot supply it.
6. Extend `tests/test_probe_runner.py` and `tests/test_scratch_workspace_contract.py` using deterministic Swift, xcrun and Xcode fixtures. Exercise the foreign target entry in `tests/test_foreign_repo_gate.py` with an isolated fake package and a real generated spec. Verify the fixture sees the writable directories and can write representative cache files and output maps while target and shared administration stay protected.

Reuse: `SWIFT_COMMAND_NAMES`, `_runner_name`, `command_argv`, `_RunStep`, `_swift_test_reading`, `_MutationWindow` and the existing lease owner closeout. The child already receives lease-local temporary and home selectors. Extend those facilities without a second lease or a new shell dispatcher.

#### Scope

- Files: `tools/probe_runner.py`, `references/scratch_workspace.py`, `references/managed-probe-worktrees.md`, `tests/test_probe_runner.py`, `tests/test_scratch_workspace_contract.py`, `tests/test_foreign_repo_gate.py`
- Pinned text: `command-refused: expected swift test or xcrun test runner`, `baseline-uncollected:`
- New files: none
- Dependencies: none added

#### Definition of Done

- [ ] reading: `python3 -c "import ast,pathlib as P;tree=ast.parse(P.Path('tools/probe_runner.py').read_text(encoding='utf-8'));strs={n.value for n in ast.walk(tree) if isinstance(n,ast.Constant) and isinstance(n.value,str)};fn=next(n for n in ast.walk(tree) if isinstance(n,ast.FunctionDef) and n.name=='_run');popen_kw={k.arg for n in ast.walk(fn) if isinstance(n,ast.Call) and isinstance(n.func,ast.Attribute) and n.func.attr=='Popen' for k in n.keywords if k.arg};print({'CLANG_MODULE_CACHE_PATH','SWIFTPM_MODULECACHE_OVERRIDE','--disable-sandbox'}.issubset(strs),{'env'}.issubset(popen_kw))"` prints `True True`.
- [ ] judgment: Supported shapes are managed `swift test`, `swift build`, `xcrun swift test`, `xcrun swift build` and `xcrun xcodebuild test` with ordinary trailing selectors, `--scratch-path DIR`, `--scratch-path=DIR`, `--disable-sandbox` and the existing `&&` sequencing. Test each positive and a rejected or unchanged neighbour. Out-of-scope shapes are `swift run`, `xcrun sh`, build-only Xcode actions, new shell wrappers and arbitrary tools. Keep existing aliases and non-Swift commands unchanged.
- [ ] judgment: In both baseline and mutation the recorded child environment and actual writes are lease-local. Eligible SwiftPM argv contains each required option once. Xcode receives no SwiftPM-only option. Explicit local values survive, escaping values refuse and a standalone run receives no automatic sandbox override. Build output alone cannot establish a test result.
- [ ] judgment: A controlled green baseline followed by exactly the predicted failing XCTest gives `match`. An unavailable SDK, unsupported UI harness or denied cache write returns the specific diagnostic and next action in the managed result. The host-evidence boundary is documented. Failure, timeout and normal completion restore bytes and remove owned temporary state without touching a peer or source.
- [ ] judgment: `python3 -m unittest tests.test_probe_runner tests.test_scratch_workspace_contract tests.test_foreign_repo_gate` passes. Integration runs the published local block, including `tests.test_lightweight_contract`, `tests.test_finding_guard`, `tests.test_gate_reader_scope_contract`, `tests.test_runtime_execution_contract`, `tests.test_review_cycle_change_brief_contract`, `tests.test_report_content_contract_2`, `tests.test_lifecycle_gate_dispatch`, `tests.test_falsifiable_card_contract`, `tests.test_goal_loop_contract`.

#### Edge cases

- A path through an escaping symlink, conflicting duplicate flags and an empty scratch argument each fail before an unsafe child write. A safe caller-supplied option leaves the other default active.
- A Python step adjacent to Swift inherits no Swift-only state. A failed build prevents the following test. A case missing after mutation remains a collection failure.
- An absent native boundary refuses before launching any managed probe. A forged managed selector or a normal standalone command cannot turn on automatic `--disable-sandbox`.

#### Test scenarios

- **Unit:** Paired managed and standalone argv fixtures expose all four environment selectors, the effective xcrun and output paths, option multiplicities and an unchanged parent environment. A fake tool recording an outside write, duplicate option or false test count fails the test.
- **Integration:** IMPL-1 drives the actual `run-probes` entry through the scratch workspace and child runner. Record baseline and red XCTest identities, owner closeout, unchanged source status and byte equality. Run the SDK and UI refusals through that same return path. The integration owner checks the result beside OP-01.

#### Dependencies

- Blocked by: none
- Blocks: nothing

### IMPL-2: Share one host guardian and isolate report-only clients

**Source:** `docs/audits/operator-findings-20261214-1315-b14-swiftpm-guardian-and-gitlink.md#OP-02`
**Severity/Priority:** high
**Workstream:** B — single host guardian
**Wave:** 1
**Reasoning tier:** high
**Critical business path:** none — `docs/plumbrule/critical-paths.md`
**Test baseline:** 7,399 tests across 195 modules, discovery at `fc4b29141d1c754260d572bb7e0ca21875d080a1` with `python3 -c 'import unittest; from pathlib import Path; from tools.concurrent_test_run import discover_modules; names=discover_modules(Path.cwd()); print(sum(unittest.defaultTestLoader.loadTestsFromName(n).countTestCases() for n in names))'`. Full gate `python3 tools/concurrent_test_run.py`. Timings unmeasured.

#### Context

The runtime-specific host name and separate startup procedures allow independent guardians to compete for the same toolkit folder. The installed wrapper is a privileged boundary. The client must be able to deliver a report without acquiring any host management capability.

#### Reading at guide time

`python3 -c "import pathlib as P,sys;sys.path.insert(0,'.');from markdown_it import MarkdownIt;from tools import guardian_host as GH;gm=P.Path('references/guardian-mode.md');C={c.content for t in MarkdownIt().parse(gm.read_text(encoding='utf-8')) if t.type=='inline' and t.children for c in t.children if c.type=='code_inline'};print(GH.SESSION=='plumbrule-guardian',{'single-host-guardian'}.issubset(C))"` — from the toolkit root

`docs/audits/operator-findings-20261214-1315-b14-swiftpm-guardian-and-gitlink.md#OP-02` — Read how: `python3 -c "import pathlib as P,sys;sys.path.insert(0,'.');from markdown_it import MarkdownIt;from tools import guardian_host as GH;gm=P.Path('references/guardian-mode.md');C={c.content for t in MarkdownIt().parse(gm.read_text(encoding='utf-8')) if t.type=='inline' and t.children for c in t.children if c.type=='code_inline'};print(GH.SESSION=='plumbrule-guardian',{'single-host-guardian'}.issubset(C))"` — from the toolkit root

Value at emission: `False False` at `84aa4dd1`; target: `True True`

Reading subject: `tools/guardian_host.py` and `references/guardian-mode.md`.

#### What to do

1. Replace the per-runtime host rule with `single-host-guardian` in `references/guardian-mode.md`, superseding G-295 and retaining the toolkit-target and opt-out checks, ownership and single release batch, D8-A, untrusted peer data and nonblocking stage boundaries. Make both runtime procedures use the same executable host decision, with exact commands for startup, client send, guardian receive and reply, and client reads. Align the name, prompt, active acceptance reading, command table, recovery and collision rules. No hidden second runtime path.
2. In `tools/guardian_host.py` implement the smallest fixed-command bridge with `SESSION = "plumbrule-guardian"`. First detect the exact live tmux session and validate runtime, canonical toolkit folder, live pane and destination identity. Attach to either runtime before consulting a preference. A collision, ambiguous or stale identity, unknown state or incompatible legacy host must not trigger another host or a takeover. On an absent session only, read optional `guardian.runtime` from `${XDG_CONFIG_HOME:-~/.config}/plumbrule/config.json`. Omission selects the cycle runtime. Accept `claude` and `codex`. Refuse invalid values or malformed configuration. A losing concurrent spawn must revalidate the winner.
3. Permit an authorized fresh host only with an explicit bounded launch for the chosen runtime. Preserve observed permissions or apply a proven narrower mapping. Fail closed where equivalence cannot be established. Bind the caller's effective mode to the actual host operations across both the client and any retained low-level routes. A `danger-full-access` Codex cycle may inspect and read its own replies and submit a report to the already live host only. No question, privileged handshake, spawn in either runtime, registration, rename, thread assignment, command delivery, permission change, daemon operation or alternate queue route may expand that authority. A missing host yields a precise unavailable result and no side effects.
4. Bind normal `hello`, `question` and `report` to the intended host and `ready`, `answer` and `notice` to their intended client. Use transient per-message envelopes only under `~/.local/state/plumbrule/guardian/` for cross-runtime delivery. Native same-runtime delivery must obey the same authorization. Define a finite schema with version, direction, addressed parties, runtime, canonical root, message identity and reply correlation. Scope reads and consumption to that exchange. Use private directories, atomic publication, safe consumption and bounded cleanup. Reject wrong recipients, malformed data, replay, path escapes and stale host bindings. Do not execute peer text or interpret an address as approval. No broker, durable registry, daemon restart or broader grant.
5. Update `tools/guardian_register.py` so the trusted installed copy exposes the same bridge while preserving its root-specific rule, self-contained isolated launch, trust opt-outs and idempotence. Register neither arbitrary executables nor a shell. Keep operator preferences untouched. Exercise the copy under a disposable home only.
6. Extend `tests/test_guardian_host.py` and `tests/test_guardian_register.py`, with documentation and installation contract coverage in `tests/test_toolkit_repair_contract.py` and `tests/test_install_contract.py`. Use stub tmux, runtime clients and queues plus temporary config and state directories. Run the wrapper's real entry point with a closed test PATH. Assert exactly which operations execute and which are refused. Keep live session, rollout and installation data out of every fixture.

Reuse: `_root`, `SESSION_TARGET`, `THREAD_OPTION`, `_child_command`, `GuardianHostRefusal`, the versioned message headers and the registration copy and rule writers. The existing per-runtime transports do not supply a cross-runtime destination. Document the chosen binding and failure transitions alongside the commands both participants actually call.

#### Scope

- Files: `tools/guardian_host.py`, `tools/guardian_register.py`, `references/guardian-mode.md`, `tests/test_guardian_host.py`, `tests/test_guardian_register.py`, `tests/test_install_contract.py`, `tests/test_toolkit_repair_contract.py`
- Pinned text: `guardian: unavailable — danger-full-access`
- New files: none
- Dependencies: none added

#### Definition of Done

- [ ] reading: `python3 -c "import pathlib as P,sys;sys.path.insert(0,'.');from markdown_it import MarkdownIt;from tools import guardian_host as GH;gm=P.Path('references/guardian-mode.md');C={c.content for t in MarkdownIt().parse(gm.read_text(encoding='utf-8')) if t.type=='inline' and t.children for c in t.children if c.type=='code_inline'};print(GH.SESSION=='plumbrule-guardian',{'single-host-guardian'}.issubset(C))"` prints `True True`.
- [ ] judgment: Supported shapes are the two caller runtimes paired with either live host, absent preference or `claude` or `codex` at permitted spawn, the six directed message kinds above and report-only attachment. Each has a positive fixture and a denied counterpart. Out-of-scope shapes are unrecognized runtimes, unknown message kinds, unstructured command delivery and version fallback. They fail closed.
- [ ] judgment: Both runtime entry procedures use the unified bridge. A live matching host takes precedence over an opposite preference. Absence, invalid preference, wrong root or process, legacy collision, a lost race and host replacement have deterministic outcomes. Concurrent starts create at most one matching session.
- [ ] judgment: With either runtime on each side, normal messages and correlated replies traverse the real client and host routes. Wrong-root, wrong-recipient, malformed, symlinked, stale or duplicate envelopes never reach another client or execute a command. Successful processing cleans its transient artifacts. Peer text cannot trigger instructions, grants or releases.
- [ ] judgment: Under `danger-full-access`, report to an existing host and read-only retrieval succeed. A question, unauthorized send, forged lower mode, state-changing wrapper call or direct or indirect spawn refuses. Missing host produces zero launches. No new permission, daemon control or live session change occurs. Registration retains narrow trust and the copied executable behaves identically on repeat registration.
- [ ] judgment: `python3 -m unittest tests.test_guardian_host tests.test_guardian_register tests.test_toolkit_repair_contract tests.test_install_contract` passes with isolated fixtures. Integration runs the published local block, including `tests.test_lightweight_contract`, `tests.test_finding_guard`, `tests.test_gate_reader_scope_contract`, `tests.test_runtime_execution_contract`, `tests.test_review_cycle_change_brief_contract`, `tests.test_report_content_contract_2`, `tests.test_lifecycle_gate_dispatch`, `tests.test_falsifiable_card_contract`, `tests.test_goal_loop_contract`.

#### Edge cases

- A same-name pane in a different toolkit directory is left untouched. If a valid guardian is busy the cycle continues and reads again at the next boundary.
- A report containing text that resembles a command remains data. A stale answer cannot satisfy a new question. A missing or unreadable privilege observation grants no spawn right.
- Configuration may choose another hosting runtime only before a valid spawn. A restricted cycle cannot gain a question or spawn path by changing that preference.

#### Test scenarios

- **Unit:** A table of controlled caller, host, permission and configuration facts detects precedence inversions and any prohibited child command. A competing start rechecks the winner before addressing it.
- **Integration:** IMPL-2 runs the wrapper installed by the registration fixture, then exchanges addressed messages in both cross-runtime directions and same-runtime controls. Record the observed session count, accepted and refused operations and post-read state. The integration owner checks these against OP-02 and the revised stage-boundary procedure.

#### Dependencies

- Blocked by: none
- Blocks: nothing

### IMPL-3: Materialize requested gitlinks at the recorded commit for both final closes

**Source:** `docs/audits/operator-findings-20261214-1315-b14-swiftpm-guardian-and-gitlink.md#OP-03`
**Severity/Priority:** high
**Workstream:** C — gitlink final gates
**Wave:** 1
**Reasoning tier:** standard
**Critical business path:** none — `docs/plumbrule/critical-paths.md`
**Test baseline:** 7,399 tests across 195 modules, discovery at `fc4b29141d1c754260d572bb7e0ca21875d080a1` with `python3 -c 'import unittest; from pathlib import Path; from tools.concurrent_test_run import discover_modules; names=discover_modules(Path.cwd()); print(sum(unittest.defaultTestLoader.loadTestsFromName(n).countTestCases() for n in names))'`. Full gate `python3 tools/concurrent_test_run.py`. Timings unmeasured.

#### Context

The final shared clone leaves the nested content absent. The common overlay validator refuses every tracked path and the applier normally creates links for ignored inputs. A tracked gitlink records the exact nested commit the gate must measure.

#### Reading at guide time

`python3 -c "import pathlib as P,shutil,subprocess as S,sys,tempfile;d=P.Path(tempfile.mkdtemp(prefix='b14-op03-'));g=lambda c,*a:S.run(['git','-C',str(c),*a],check=True,capture_output=True,text=True).stdout;sub=d/'sub';sub.mkdir();g(sub,'init','-q');g(sub,'config','user.email','t@t');g(sub,'config','user.name','t');(sub/'f').write_text('x');g(sub,'add','f');g(sub,'commit','-qm','s');r=d/'r';r.mkdir();g(r,'init','-q');g(r,'config','user.email','t@t');g(r,'config','user.name','t');g(r,'clone','-q',str(sub),str(r/'displayer'));g(r,'add','displayer');g(r,'commit','-qm','p');c=d/'c';g(d,'clone','-q','--shared',str(r),str(c));p=S.run([sys.executable,'-c','import pathlib as P,sys;sys.path.insert(0,\".\");from tools import wave_driver as W;r,c=P.Path(sys.argv[1]),P.Path(sys.argv[2]);W.apply_gate_overlays(r,c,W.validate_gate_overlays(r,[\"displayer\"]))',str(r),str(c)],capture_output=True,text=True);ok=p.returncode==0 and g(c,'status','--porcelain=v1','--untracked-files=all')=='' and (c/'displayer'/'f').is_file() and (c/'displayer'/'f').read_text()=='x';shutil.rmtree(d);print(ok)"` — from the toolkit root

`docs/audits/operator-findings-20261214-1315-b14-swiftpm-guardian-and-gitlink.md#OP-03` — Read how: `python3 -c "import pathlib as P,shutil,subprocess as S,sys,tempfile;d=P.Path(tempfile.mkdtemp(prefix='b14-op03-'));g=lambda c,*a:S.run(['git','-C',str(c),*a],check=True,capture_output=True,text=True).stdout;sub=d/'sub';sub.mkdir();g(sub,'init','-q');g(sub,'config','user.email','t@t');g(sub,'config','user.name','t');(sub/'f').write_text('x');g(sub,'add','f');g(sub,'commit','-qm','s');r=d/'r';r.mkdir();g(r,'init','-q');g(r,'config','user.email','t@t');g(r,'config','user.name','t');g(r,'clone','-q',str(sub),str(r/'displayer'));g(r,'add','displayer');g(r,'commit','-qm','p');c=d/'c';g(d,'clone','-q','--shared',str(r),str(c));p=S.run([sys.executable,'-c','import pathlib as P,sys;sys.path.insert(0,\".\");from tools import wave_driver as W;r,c=P.Path(sys.argv[1]),P.Path(sys.argv[2]);W.apply_gate_overlays(r,c,W.validate_gate_overlays(r,[\"displayer\"]))',str(r),str(c)],capture_output=True,text=True);ok=p.returncode==0 and g(c,'status','--porcelain=v1','--untracked-files=all')=='' and (c/'displayer'/'f').is_file() and (c/'displayer'/'f').read_text()=='x';shutil.rmtree(d);print(ok)"` — from the toolkit root

Value at emission: `False` at `84aa4dd1`; target: `True`

Reading subject: `tools/wave_driver.py`.

#### What to do

1. In `tools/wave_driver.py` keep `validate_gate_overlays` and `apply_gate_overlays` as the single shared path. Parse exact literal, NUL-delimited `git ls-files -s` records with a path separator. Require the exact requested path, mode `160000`, stage zero and the recorded object ID. Refuse ordinary tracked files and directory prefixes with `WAVE_DRIVER_GATE_OVERLAY: <path> is tracked in the root`. Keep ignored overlays, normalized deduplication and the final-only boundary. A child below a gitlink cannot enter via the untracked path rule.
2. Require an actual readable nested worktree rooted at that path and the exact local commit object. Reject a missing, uninitialized, symlinked, escaped, wrong-root or unreadable nested repository, non-commit object, unresolved stage or missing revision. Name the path and required revision when known, use `WAVE_DRIVER_GATE_OVERLAY` and give a concrete recovery via the existing route helper. Never fetch, trust a module URL or alter the source. Keep `tests/test_refusal_route_census.py` and `tests/refusal_routes_wave_driver.py` in sync with any new sites, preserving the existing refusal coverage.
3. At application revalidate the pin against the final clone's own recorded entry. Refuse a changed pin, unsafe parent, existing nonempty destination or conflicting overlay. Fill just the expected empty or absent directory with `git clone --shared --no-checkout <root>/<path> <clone>/<path>` followed by `git -C <clone>/<path> checkout --detach <recorded>`, using direct bounded local Git calls with hooks disabled. Check detached HEAD and report clone or checkout failure through the named refusal. Never copy or link host working bytes, add an exclude for a gitlink, or suppress the post-gate dirtiness check.
4. Trace `close_round` and `tools/codex_wave.py` `close --final` through validation, cloning, `_close_final` where applicable, application and the real target gate. Update both help strings to expose the narrow exception. Keep path lists serializable and preserve ordinary overlay behaviour and route failures on both CLIs.
5. Exercise the exact final calls with disposable repositories in `tests/test_wave_driver.py`, `tests/test_wave_driver_2.py` and `tests/test_codex_wave.py`. In the two existing `wave-close-reach` cells in `tests/test_consumer_chain_e2e.py`, retain earlier provenance and add this source's OP-03. Extend the shared test in `tests/test_wave_close_reach_chain_e2e.py` and its `tests/test_wave_close_reach_chain_e2e_2.py` counterpart so an actual pinned overlay is observed at final close before both layouts continue to `cycle_complete`. Preserve every prior assertion about the earlier wave, repair and terminal path.

Reuse: `_git` where it preserves exact bytes, `next_step`, `_driver`, the existing target-gate arguments and clean-checkout reader. Keep one gitlink classifier for both final closes and reuse the real repository and wave-close fixtures.

#### Scope

- Files: `tools/wave_driver.py`, `tools/codex_wave.py`, `tests/test_wave_driver.py`, `tests/test_wave_driver_2.py`, `tests/test_codex_wave.py`, `tests/test_refusal_route_census.py`, `tests/refusal_routes_wave_driver.py`, `tests/test_consumer_chain_e2e.py`, `tests/test_wave_close_reach_chain_e2e.py`, `tests/test_wave_close_reach_chain_e2e_2.py`
- New files: none
- Dependencies: none added

#### Definition of Done

- [ ] reading: `python3 -c "import pathlib as P,shutil,subprocess as S,sys,tempfile;d=P.Path(tempfile.mkdtemp(prefix='b14-op03-'));g=lambda c,*a:S.run(['git','-C',str(c),*a],check=True,capture_output=True,text=True).stdout;sub=d/'sub';sub.mkdir();g(sub,'init','-q');g(sub,'config','user.email','t@t');g(sub,'config','user.name','t');(sub/'f').write_text('x');g(sub,'add','f');g(sub,'commit','-qm','s');r=d/'r';r.mkdir();g(r,'init','-q');g(r,'config','user.email','t@t');g(r,'config','user.name','t');g(r,'clone','-q',str(sub),str(r/'displayer'));g(r,'add','displayer');g(r,'commit','-qm','p');c=d/'c';g(d,'clone','-q','--shared',str(r),str(c));p=S.run([sys.executable,'-c','import pathlib as P,sys;sys.path.insert(0,\".\");from tools import wave_driver as W;r,c=P.Path(sys.argv[1]),P.Path(sys.argv[2]);W.apply_gate_overlays(r,c,W.validate_gate_overlays(r,[\"displayer\"]))',str(r),str(c)],capture_output=True,text=True);ok=p.returncode==0 and g(c,'status','--porcelain=v1','--untracked-files=all')=='' and (c/'displayer'/'f').is_file() and (c/'displayer'/'f').read_text()=='x';shutil.rmtree(d);print(ok)"` prints `True`.
- [ ] judgment: Supported shapes are exact stage-zero `160000` entries with and without `.gitmodules`, including nested relative paths. For each, the clone sees the recorded file bytes and detached ID despite a newer or dirty nested host. The clean `git status --porcelain=v1 --untracked-files=all` output is empty. A gate writing the nested file fails the cleanliness check even when the gate process exits 0.
- [ ] judgment: Out-of-scope shapes are unmerged entries, path prefixes, tracked ordinary files or directories, symbolic links in a gitlink route and non-commit objects. Pin each against its accepted neighbour. A missing repository or unreadable recorded commit fails through `WAVE_DRIVER_GATE_OVERLAY`. Ordinary tracked paths retain their original text. Ignored untracked overlays still work, including alongside a gitlink.
- [ ] judgment: Both production final-close CLIs exercise clean and dirty gates, preserving the host tree and the original source index. The consumer chain reaches `cycle_complete` in both artifact layouts with real pinned file contents. Neither launch-target interface changes.
- [ ] judgment: `python3 -m unittest tests.test_wave_driver tests.test_wave_driver_2 tests.test_codex_wave tests.test_refusal_route_census tests.test_consumer_chain_e2e tests.test_wave_close_reach_chain_e2e tests.test_wave_close_reach_chain_e2e_2` passes. Integration runs the published local block, including `tests.test_lightweight_contract` and `tests.test_class_history`.

#### Edge cases

- An empty subdirectory that merely discovers its parent repository fails validation. A mode-160000 path containing spaces remains a single exact name. An index conflict refuses before a checkout.
- A missing recorded revision never falls back to the nested host's HEAD. Replacing the destination with a symlink or planting bytes in it cannot overwrite a file outside the clone.
- Declaring the same gitlink twice materializes it once. Two independent links keep their own revisions. A clean nested directory without the expected committed file fails the fixture.

#### Test scenarios

- **Unit:** Use real local Git indexes and objects for `no-gitmodules`, `gitmodules` and `nested-path`. Pair each success with a missing revision or invalid entry, then check the exact refusal class and the ordinary tracked-path control.
- **Integration:** IMPL-3 drives `close-round --final --gate-overlay` and `close --integration --final --gate-overlay` with the target command last. The gate reads pinned bytes, then a separate negative run dirties those bytes. Assert the real post-gate refusal and clean host. The integration owner checks both terminal chain cells beside OP-03.

#### Dependencies

- Blocked by: none
- Blocks: nothing

## New Patterns This Guide Introduces

| Pattern | Created by | Location | Used by |
|---|---|---|---|
| A single host with bounded cross-runtime message delivery | IMPL-2 | `tools/guardian_host.py` and `references/guardian-mode.md` | IMPL-2's two cycle procedures and installed wrapper |

## Execution plan

**Internal redispatch limit:** 1

Resolve selectors, execution workspace and writer receipts through `references/runtime-execution.md`. One parallel wave and its integration belong to the initial `/start-impl` attempt. Its fresh verification completes one delivery round. Each writer owns the union on its line. Honor each exact route independently. No tier uplift or shared bundle is planned.

### Guide execution wave 1 (parallel)

- Relation forced by: file ownership — none between A, B and C. For A/B, A/C and B/C there is no shared write, prerequisite, sibling byte measurement, artifact extension, shared recorded value or post-removal dependency. Their acceptance claims are compatible. The long workstreams begin together. The integration writer measures the combined tree after all three are collected.
- **Agent 1 — Workstream A: managed Swift probes** — IMPL-1 — files: `tools/probe_runner.py`, `references/scratch_workspace.py`, `references/managed-probe-worktrees.md`, `tests/test_probe_runner.py`, `tests/test_scratch_workspace_contract.py`, `tests/test_foreign_repo_gate.py` — complexity: L — reasoning: standard
- **Agent 2 — Workstream B: single host guardian** — IMPL-2 — files: `tools/guardian_host.py`, `tools/guardian_register.py`, `references/guardian-mode.md`, `tests/test_guardian_host.py`, `tests/test_guardian_register.py`, `tests/test_install_contract.py`, `tests/test_toolkit_repair_contract.py` — complexity: L — reasoning: high
- **Agent 3 — Workstream C: gitlink final gates** — IMPL-3 — files: `tools/wave_driver.py`, `tools/codex_wave.py`, `tests/test_wave_driver.py`, `tests/test_wave_driver_2.py`, `tests/test_codex_wave.py`, `tests/test_refusal_route_census.py`, `tests/refusal_routes_wave_driver.py`, `tests/test_consumer_chain_e2e.py`, `tests/test_wave_close_reach_chain_e2e.py`, `tests/test_wave_close_reach_chain_e2e_2.py` — complexity: L — reasoning: standard

| Guide execution wave | Agents | Cards | Complexity | Reasoning | Start profile | Dependencies | Target repository | Fast lane | Wave lane | Full lane |
|---|---|---|---|---|---|---|---|---|---|---|
| 1 | 3 | 3 | L | standard, high | default | none | `/Users/botmateusz/workspaces/claude/claude-skills-b14` | `full — no shallower recall admission` | `full — no shallower recall admission` | `python3 tools/concurrent_test_run.py` |

The lanes follow `references/gate-depth.md` and the published `CLAUDE.md` block. Recorded project commands require the ordinary invocation opt-in. Writers retain their focused checks and original source readings. Collect all three receipts, verify owned diffs and record the wave gate's actual exit status.

**Integration owner.** The integrator alone owns the generated outputs `tests/fixtures/skill-behaviour/context-budget.json`, `tests/test_skill_behaviour.py` and `CLAUDE.md`. The measured mandatory path of `review-cycle` includes `references/guardian-mode.md`. After the input commits, run `python3 tools/context_budget_rerecord.py apply --advance-provenance` before whole-tree tests. If an output commit is requested, commit just those generated outputs and repeat the command against the real commit. Require verified status and `python3 tools/context_budget_rerecord.py check` before the final output commit. Never edit generated figures by hand.

Run the original three readings on the joined tree and require `True True`, `True True` and `True` in OP order. Reconcile the three behavioural paths, combined byte headroom, test census, unchanged limits and no release actions. Run the entire published local block at full depth. Retain all failing records and any discrepancy with the discovery count. A worker run cannot supply this integrated verdict.

**Before every independent verification.** Apply `same-head-gate-before-verify`. On the exact HEAD after report and stage commits, snapshot all joined writers with `tools/protected_gate_evidence.py snapshot`, run the complete published host block through `tools/round_evidence.py gate-run` and bind the complete log and record using `tools/protected_gate_evidence.py bind`. Attach that descriptor before protected admission and require readiness. Repeat from snapshot if HEAD changes. The independent verifier owns fresh falsifiability checks and verdicts.

## Handoff

- Source: `docs/audits/operator-findings-20261214-1315-b14-swiftpm-guardian-and-gitlink.md`
- Scope: `docs/audits/operator-findings-20261214-1315-b14-swiftpm-guardian-and-gitlink.md#OP-01`, `docs/audits/operator-findings-20261214-1315-b14-swiftpm-guardian-and-gitlink.md#OP-02`, `docs/audits/operator-findings-20261214-1315-b14-swiftpm-guardian-and-gitlink.md#OP-03`
- State: `planned`
- Evidence: `uncommitted` at planning base `fc4b29141d1c754260d572bb7e0ca21875d080a1`. All three source readings reproduced their stated baselines.
- Next: `/start-impl docs/impl-guides/b14-swiftpm-guardian-and-gitlink-impl-guide-20261214-1428.md`
