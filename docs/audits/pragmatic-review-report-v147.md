# Pragmatic Review — v147

## Review moment
- **Date:** 2026-11-29 19:39:17
- **Branch:** claude/delivery-overhead-cuts-20261013 (reviewed in a detached clone)
- **Commit:** f4656d239ed0e6224fb995d11abee34c0c38e3c1 — docs: G-399 — the staged-gate dry run is admitted and wired into every report producer (Mateusz D10-A)
- **Scope:** one class in the 16.12.48 class form (`references/finding-class.md`, operator decision G-391, "fix classes, not instances").
  - **Subject.** Every route that tells a report producer to run `round_close.py preflight` before publication, and whether it runs the staged-gate dry run that `docs/audits/pragmatic-review-report-v146.md#CR-01` wrote and G-399 (`docs/audits/operator-decisions-20261129-1923-staged-gate-dry-run.md`, "D10-A") admitted. G-399 re-opens G-363's rejected D2-B for this form only; G-363's shared payload codec stays.
  - **Toolkit text read:**
    - `tools/report_kit.py` (`_brief`, `generate`), `tools/round_close.py` (`preflight`, `report-author`, `report`), `tools/wave_driver.py` (`launch_verify` and `launch_outcome` envelopes), `tools/report_preflight.py` (`draft_errors`), `tools/implementation_authorship.py` (`errors`), `tools/lifecycle_gate_dispatch.py` (`main`, `_run_fixed`), `tools/host_gate_lock.py`, `references/finding_guard.py` (`GateId`, `_ROLE_GATES`).
    - `references/report-draft-preflight.md`, `references/implementation-report-authorship.md`, `references/runtime-execution.md` (`### Draft report preflight`, `### Protected dispatch payload`), `references/finding-class.md`, `references/inline-repair.md`.
    - The preflight steps of `start-impl/SKILL.md`, `impl-verify/SKILL.md`, `outcome-review/SKILL.md` and `extended-code-review/SKILL.md`.
    - The v146 patch `…/v146/fix-CR-01.patch` (written against `196a924a`).
  - **Where readings ran.**
    - A `git clone --shared` checkout under `…/c30-next-20261116/v147/clone`, detached at the reviewed commit, with the patch applied in the working tree.
    - A second clean clone, `…/v147/census-clone`, detached at the reviewed commit, for the base readings and the sandbox targets.
    - Each run sourced `env.sh`, unset `TMUX` and `TMUX_PANE`, set the private `PLUMBRULE_HOST_GATE_LOCK`, and used a fresh `TMPDIR` under the session scratchpad. Git was `2.54.0 (Apple Git-157)`, Python 3.14.10, ruff 0.16.2.
    - No real `claude` or `codex` was started, and no consumer repository was read.
- **Reviewer:** Claude (pragmatic-review skill)
- **Toolkit version:** 16.12.49

## Summary

**The dry run exists only on paper until a producer runs it.** v146 wrote `round_close.py preflight --staged-gate`, and G-399 admitted it. At the reviewed commit no producer route can run it:
- the option does not exist yet (the v146 patch is not landed);
- the signer brief that `round_close.py report-kit` renders says nothing about a preflight;
- the protected verifier envelope tells the verifier to run `round_close.py preflight --role verification` with no dry run;
- the protected outcome envelope carries no publication instruction at all;
- `references/report-draft-preflight.md`, the reference that `start-impl`, `impl-verify`, `outcome-review` and the cost-receipt route of every review skill send their producers to, has no dry-run command.

The exact sweep finds **7 instances** (R1). One root cause, one finding.

**CR-01 (⚠️ med.)** lands v146's mechanism unchanged (it applies cleanly to `f4656d23`) and wires every route:
- the signer brief gains one generated paragraph;
- the verifier envelope's `publication` names `--staged-gate` and `TMPDIR=verifier_scratch`;
- the outcome envelope gains `publication` and an `outcome_scratch` directory;
- the reference's command block and its cost-receipt command carry the flag.

No `SKILL.md` and no mandatory-path file changes, so no context re-record is owed (R7).

**One route cannot run it cleanly, measured.** An unsigned implementation draft is refused `REPORT_UNSIGNED_DRAFT` by the report reader by construction (R2, R3). The dispatcher stops at that gate, so inside the signer's run the runtime reader never reads the draft. The signer brief names that one refusal as expected. The signed report meets the runtime reader at publication, and a mechanical refusal there is re-signed by `report-author` with the same native signer record, so no second signer run is lost.

**Lens note.** This repair adds wiring, and this lens never adds; the brief and G-399 direct it. The subtraction is the second copy of the gate's rules every new reader had to be ported into (v146), now reachable from every producer.

## Findings

| ID | Area | Severity | Location | Price | Breaks if removed | Recorded justification | Proposed subtraction |
|----|------|----------|----------|-------|-------------------|------------------------|----------------------|
| CR-01 | 6 | ⚠️ med. | `tools/round_close.py` `preflight` has no `--staged-gate` (v146's mechanism is unlanded). `tools/report_kit.py` `_brief`: the signer brief names no preflight. `tools/wave_driver.py` `launch_verify`: the envelope's `publication` names `round_close.py preflight --role verification` without the dry run. `tools/wave_driver.py` `launch_outcome`: the envelope carries no publication instruction. `references/report-draft-preflight.md`: its command block and its cost-receipt command carry no dry run. `references/implementation-report-authorship.md` `### Draft and sign`: the same. Class: every route that tells a report producer to run `round_close.py preflight` before publication runs it with `--staged-gate` before the draft is returned; sweep: `python3 -c "import inspect,subprocess,sys;from tools import report_kit as K,wave_driver as W;G='--staged-gate';S=inspect.getsource;L=lambda p,n:p+':'+str(next(i+1 for i,l in enumerate(open(p,encoding='utf-8').read().split(chr(10))) if n in l));h=subprocess.run([sys.executable,'tools/round_close.py','preflight','--help'],capture_output=True,text=True).stdout;P=[l for l in open('references/report-draft-preflight.md',encoding='utf-8').read().split(chr(10)) if l.startswith('python3 <resolved-toolkit>/tools/round_close.py preflight') and '--before-verifier' not in l];a=open('references/implementation-report-authorship.md',encoding='utf-8').read();C=[('STAGED_GATE_DRY_RUN' in S(K._brief) and G in getattr(K,'STAGED_GATE_DRY_RUN',''),L('tools/report_kit.py','def _brief(')),('VERIFY_PUBLICATION' in S(W.launch_verify) and G in getattr(W,'VERIFY_PUBLICATION',''),L('tools/wave_driver.py','def launch_verify(')),('OUTCOME_PUBLICATION' in S(W.launch_outcome) and G in getattr(W,'OUTCOME_PUBLICATION',''),L('tools/wave_driver.py','def launch_outcome(')),(G in h,L('tools/round_close.py','preflight = commands.add_parser(')),(any(G in l for l in P if '--require-cost-receipt' not in l),L('references/report-draft-preflight.md','round_close.py preflight --root')),(all(G in l for l in P if '--require-cost-receipt' in l),L('references/report-draft-preflight.md','--draft <bound.md>')),(G in a,L('references/implementation-report-authorship.md','round_close.py preflight --required-readings'))];[print(x) for ok,x in C if not ok]"`; instances: 7 | **One protected run per refusal found only at commit.** A protected verifier or outcome owner writes a report that names its clean HEAD, so a staged-gate refusal found at commit repeats the run. v146 counted v70, v76, v109, v131 and the 16.12.48 finding-class verifier. **Divergence at this commit:** the 7 sweep instances (R1). Every producer that follows its route today runs only `draft_errors`. v146 measured 32 staged report readers that this check cannot reach. **Per dry run:** one gate run. Measured 47.6 s for an implementation draft that reached the report reader (R2), 13–33 s in v146, and 42.9 s for this report (R9). The clone costs well under a second | **Nothing.** `--staged-gate` stays opt-in, and plain `preflight` is byte-for-byte unchanged: `tests.test_round_close` and `tests.test_round_close_2` are green (R6). The target is never written. The dry run clones into `TMPDIR`, and under an OS sandbox that denies every write outside `TMPDIR` it runs and leaves the target unchanged (R8). Envelope keys are read by no validator, so the added `outcome_scratch` and `publication` break no admission (R5, R6). No `SKILL.md` or mandatory-path file changes (R7) | **For:** G-399 (2026-11-29, "D10-A"): land the dry run and "wire it into every report producer's procedure (signer brief, protected verifier payload, protected outcome payload, the producing skills' preflight step)". It supersedes G-363's D2-B for this form only. **Against:** G-363 (v119 CR-03) rejected a verifier-run staged dispatcher in the target, and G-222 ruled "the staged gate's refusal is enough". G-399 overrides both for this form. The difference from D2-B is unchanged from v146: the clone lives in `TMPDIR`, never in the target. Searched: `git grep -n G-399 -- docs/audits/`, `git grep -n G-363 -- docs/audits/`, `git grep -n 'round_close.py preflight' -- tools references` and `git grep -n 'report-author' -- tools references`, and the routes' text | **Subtract the producer's blind spot: every route runs the gate the commit runs.** (1) Land v146's `report_preflight.staged_gate_errors` and `round_close.py preflight --staged-gate` unchanged. (2) `tools/report_kit.py`: add `STAGED_GATE_DRY_RUN`, one paragraph in the signer brief between Output and Summary labels. It names `round_close.py preflight --role implementation --staged-gate` on the rendered facts and the one expected unsigned refusal. (3) `tools/wave_driver.py`: add `VERIFY_PUBLICATION`, the old text plus `--staged-gate` and `TMPDIR set to verifier_scratch`. Add `OUTCOME_PUBLICATION`, a new `publication` instruction (`--role outcome --staged-gate`, `TMPDIR set to outcome_scratch`), with `outcome_scratch` created under the launch's output directory. (4) `references/report-draft-preflight.md`: add a second command carrying `--staged-gate`, put the flag on the cost-receipt command (the final bytes), and rewrite v146's paragraph: every producer's last preflight carries the flag, a protected owner sets `TMPDIR` to its scratch, and the unsigned-draft limit. (5) `references/implementation-report-authorship.md`: add one sentence. Pins: `StagedGateProducerRouteTests` (two tests), `ReportKitTests.test_the_signer_brief_dry_runs_its_publication_gate_before_returning` and `LaunchOutcomeTests.test_both_protected_payloads_dry_run_their_publication_gate`, plus v146's four `StagedGateDryRunTests`. `fix-CR-01.patch` numstat: `2 1 references/implementation-report-authorship.md`, `15 1 references/report-draft-preflight.md`, `14 0 tests/test_report_kit.py`, `230 0 tests/test_report_preflight.py`, `43 0 tests/test_wave_driver_2.py`, `16 0 tools/report_kit.py`, `150 0 tools/report_preflight.py`, `14 0 tools/round_close.py`, `25 1 tools/wave_driver.py`. **Inline fit: no** (R10: `inline_repair_bound` returns "it changes more than one file plus one added-only test file"). The P1 route under G-399's approved scope |

## Expected effects

| Finding | Observable | Read how | Value at emission |
|---|---|---|---|
| `docs/audits/pragmatic-review-report-v147.md#CR-01` | report-producer preflight routes that do not run the staged-gate dry run | From the repository root run `python3 -c "import inspect,subprocess,sys;from tools import report_kit as K,wave_driver as W;G='--staged-gate';S=inspect.getsource;L=lambda p,n:p+':'+str(next(i+1 for i,l in enumerate(open(p,encoding='utf-8').read().split(chr(10))) if n in l));h=subprocess.run([sys.executable,'tools/round_close.py','preflight','--help'],capture_output=True,text=True).stdout;P=[l for l in open('references/report-draft-preflight.md',encoding='utf-8').read().split(chr(10)) if l.startswith('python3 <resolved-toolkit>/tools/round_close.py preflight') and '--before-verifier' not in l];a=open('references/implementation-report-authorship.md',encoding='utf-8').read();C=[('STAGED_GATE_DRY_RUN' in S(K._brief) and G in getattr(K,'STAGED_GATE_DRY_RUN',''),L('tools/report_kit.py','def _brief(')),('VERIFY_PUBLICATION' in S(W.launch_verify) and G in getattr(W,'VERIFY_PUBLICATION',''),L('tools/wave_driver.py','def launch_verify(')),('OUTCOME_PUBLICATION' in S(W.launch_outcome) and G in getattr(W,'OUTCOME_PUBLICATION',''),L('tools/wave_driver.py','def launch_outcome(')),(G in h,L('tools/round_close.py','preflight = commands.add_parser(')),(any(G in l for l in P if '--require-cost-receipt' not in l),L('references/report-draft-preflight.md','round_close.py preflight --root')),(all(G in l for l in P if '--require-cost-receipt' in l),L('references/report-draft-preflight.md','--draft <bound.md>')),(G in a,L('references/implementation-report-authorship.md','round_close.py preflight --required-readings'))];[print(x) for ok,x in C if not ok]"`; proxy: the producer instruction each route publishes (the signer brief constant, the two envelope constants, the preflight help, the reference's preflight commands and the authorship section) checked for the `--staged-gate` substring, each printing its route's anchor line when absent; negative control: the tree with fix-CR-01.patch applied and the flag removed from `OUTCOME_PUBLICATION` → `tools/wave_driver.py:7611` (R4) | 7 instances: `tools/report_kit.py:47`, `tools/wave_driver.py:6568`, `tools/wave_driver.py:7591`, `tools/round_close.py:9400`, `references/report-draft-preflight.md:9`, `references/report-draft-preflight.md:84`, `references/implementation-report-authorship.md:25`; target: 0 |

## Questions answered

1. **(a) The class: which routes tell a producer to run preflight before publication** (`test.log` R1).
   - **Census.** `git grep -n -E "round_close\.py.? (preflight|report-author)|preflight --role"` over `tools/wave_driver.py`, `tools/report_kit.py`, `references/*.md` and `*/SKILL.md`, plus `git grep -n "Draft report preflight"` over the skills. Each hit was then read in context.

     | Route | Producer | At `f4656d23` | Fix |
     |---|---|---|---|
     | `tools/report_kit.py` `_brief` (generated signer brief) | single implementation-report author | names no preflight | `STAGED_GATE_DRY_RUN` paragraph |
     | `tools/wave_driver.py` `launch_verify` envelope `publication` (the protected verifier payload's dispatch section) | protected verifier | `round_close.py preflight --role verification` | `VERIFY_PUBLICATION` with `--staged-gate`, `TMPDIR set to verifier_scratch` |
     | `tools/wave_driver.py` `launch_outcome` envelope | protected outcome owner | no publication instruction | `OUTCOME_PUBLICATION` plus `outcome_scratch` |
     | `tools/round_close.py` `preflight` | every producer | no `--staged-gate` option | v146's mechanism |
     | `references/report-draft-preflight.md` command block and cost-receipt command | every producer: `impl-verify/SKILL.md` (publication step), `outcome-review/SKILL.md` (Step 5), `start-impl/SKILL.md` (report preflight) through `references/runtime-execution.md` `### Draft report preflight`; `extended-code-review/SKILL.md` and its siblings through the cost-receipt section | no dry run | second command with the flag; the flag on the cost-receipt command |
     | `references/implementation-report-authorship.md` `### Draft and sign` | the signer | no dry run | one sentence |

   - **Out of the class, by reading.**
     - `report-draft-preflight.md`'s `--before-verifier` command reads a report already committed. It is readiness before verification, not a producer's last preflight.
     - `round_close.py report-author --role signer` runs `draft_errors` on the signed candidate after the signer's run has ended. A refusal there and a refusal at `round_close.py report` have the same remedy: correct the facts and re-sign with the same native signer record. A dry run there only moves the refusal one step earlier and still costs a gate run. So it is not wired (see `## Priced and kept`).
     - `ingest-learnings/SKILL.md` `### Uncommitted report preflight` is a `git status` reading, not `round_close.py preflight`.
   - **SKILL.md budgets.** No `SKILL.md` changes. Every skill reaches the instruction through `references/report-draft-preflight.md`, so `impl-verify/SKILL.md` stays at 47,205 B against its 48,000 B target.
   - **Mandatory paths** (R7). The live-derivation command from `CLAUDE.md` returns `[]` for `references/report-draft-preflight.md`, `references/implementation-report-authorship.md`, `tools/report_kit.py` and `tools/wave_driver.py`. `references/runtime-execution.md` (on the review and delivery paths) is unchanged. **No two-pass context re-record is owed.**

2. **(b) One patch: mechanism plus wiring** (`test.log` R4–R6, R10, R11).
   - v146's `fix-CR-01.patch` passes `git apply --check` at `f4656d23` unchanged. Since `196a924a`, `tools/round_close.py` changed by 176 lines and `tools/report_preflight.py` by 13, none in its hunks. `fix-CR-01.patch` carries v146's code and tests verbatim, rewrites v146's reference paragraph, adds the wiring, and applies cleanly to the base (R11).
   - **Pins added:**
     - `tests.test_report_preflight.StagedGateProducerRouteTests.test_every_generated_producer_instruction_names_the_staged_gate`: the three generated instructions name `preflight --role {implementation,verification,outcome} --staged-gate`, and both envelopes name their `TMPDIR`.
     - `tests.test_report_preflight.StagedGateProducerRouteTests.test_the_producer_reference_runs_the_last_preflight_with_the_staged_gate`: of the reference's non-readiness preflight commands, the first stays plain and the dry-run and cost-receipt commands carry the flag. It is declared a prose subject.
     - `tests.test_report_kit.ReportKitTests.test_the_signer_brief_dry_runs_its_publication_gate_before_returning`: the generated brief carries the paragraph, exactly, before `## Summary labels`.
     - `tests.test_wave_driver_2.LaunchOutcomeTests.test_both_protected_payloads_dry_run_their_publication_gate`: real `launch-verify` and `launch-outcome` runs write envelopes whose `publication` equals the constants. `outcome_scratch` exists, is `<out>/outcome` and lies outside the target.
     - From v146, unchanged: the four `tests.test_report_preflight.StagedGateDryRunTests`.
   - **Mutation controls** (R4). Each of the following fails its named pin, and restoring the file returns the diff to its exact numstat:
     - dropping the paragraph from the brief;
     - restoring the old verifier text;
     - removing the outcome `publication`;
     - removing the flag from `OUTCOME_PUBLICATION` (this one also moves the sweep 0 → 1, `tools/wave_driver.py:7611`);
     - removing the reference's dry-run command.

3. **(c) Safety in a delegated `workspace-write` sandbox and in the protected verifier's read-only target** (`test.log` R8).
   - **Model.** macOS `sandbox-exec` with `(deny file-write* (require-not (require-any (subpath <TMPDIR>) (subpath "/dev") …)))`, the patched toolkit's `round_close.py preflight --staged-gate`, and fresh `TMPDIR`s.
   - **Read-only target** (the protected verifier: target read-only, writable scratch only). Writes are allowed under `TMPDIR` and `/dev` only. Target: the clean `census-clone` at `f4656d23` (a foreign root, gated by the toolkit's dispatcher). The dry run of this report's draft ran to completion. The target's `git status --porcelain`, index digest and `HEAD` were byte-identical before and after, and `TMPDIR` was empty on return (R8a). The same run with the toolkit gating itself (the clone's own dispatcher at HEAD) behaved the same (R8b).
   - **Delegated `workspace-write`** (a linked worktree; writes allowed in the worktree and `TMPDIR` only, as Codex pins them). `git add` in the target worktree exits 128 (`index.lock` under the primary checkout's `.git/worktrees/`), which reproduces `CLAUDE.md` "a delegated runtime never commits". `preflight --staged-gate --root <worktree>` ran to completion and left the worktree unchanged (R8c).
   - **Why it holds.**
     - The dry run reads the target through `git rev-parse` and `git clone --shared`. Alternates point at the target's object store read-only.
     - It writes only the clone, its index and its loose objects, all under `TMPDIR`.
     - A report path selects only reader gates, and no reader gate takes the host gate lock (`host_gate_lock.call` wraps only the integration gates).
     - The test processes write their own temporaries under `TMPDIR`. A `__pycache__` write into a read-only toolkit fails silently.
   - **Limits.** A Codex `--sandbox read-only` shell denies every write, `TMPDIR` included. There the dry run can run only where the envelope's scratch directory is writable, which is why the envelopes name `TMPDIR` explicitly. Whether a given protected runtime grants that was not measured with a real `claude` or `codex`.

## Readings

- **Base readings:** R1 (the class sweep at `f4656d23`: 7 instances), R2 (an unsigned copy of the latest implementation report dry-run through the patched mechanism: refused, `REPORT_UNSIGNED_DRAFT` among the refusals, 47.6 s), R3 (the authorship reader on the signed report, on its unsigned copy, and in preflight's `require_signer=False` form).
- **Patched:** R4 (sweep 0, pins, mutation controls, planted sibling), R5 and R6 (targeted modules), R7 (mandatory-path derivation), R8 (sandbox runs), R9 (this report's staged dry run and its gate), R10 (inline bound), R11 (patch application).
- **Targeted tests** on the patched clone (one process and a fresh `TMPDIR` each; counts in `test.log`):
  - `tests.test_report_preflight`: 72 tests, `OK`.
  - `tests.test_report_kit`: 14, `OK`.
  - `tests.test_launch_outcome_routes`: 18, `OK`.
  - `tests.test_wave_driver_routes`: 19, `OK`.
  - `tests.test_git_spawn_census`: 42, `OK`.
  - `tests.test_durable_projection`: 23, `OK`.
  - `tests.test_wave_driver_2`: 112, `OK`.
  - `tests.test_round_close`: 187, `OK`; `tests.test_round_close_2`: 130, `OK`; `tests.test_round_close_outcome_resume`: 51, `OK`.
  - `tests.test_delivery_flow_e2e`, `_2` and `_3`: 17, 4 and 2, `OK`.
  - `tests.test_lightweight_contract`: 130, `OK` (the prose-assertion sweep included).
  - `tests.test_skill_behaviour`, `tests.test_version_consistency` and `tests.test_skill_payload_budget`: 356, `OK`.
  - The five tests that read `references/implementation-report-authorship.md` or the report-kit route in `tests.test_runtime_execution_contract` and `tests.test_round_evidence`: 5, `OK`.
- **Lint** on the patched clone (R6): `ruff format --check .` ("334 files already formatted"), `ruff check .` ("All checks passed!") and `python3 -m mypy` ("Success: no issues found in 55 source files"). All exit 0.

## What was not done

- **The whole suite was not run**, because the brief forbids the whole-tree runner. The touched modules and the modules reading the touched references were run.
- **No real protected runtime was started.** (c) is an OS-sandbox model of the two write boundaries, not a Workflow or Codex launch. A runtime whose read-only shell also denies its scratch directory cannot run the dry run.
- **The signer's dry run is partial by construction.** The report reader refuses an unsigned draft, and the dispatcher's fail-fast then skips the runtime reader. The signer brief says so. A signed-candidate dry run in `report-author` was priced and not wired.
- **The dispatcher's fail-fast was not changed** (kept in v146).
- The consumer repositories were not read.

## Open operator questions

1. **Signer stage.** Is the partial signer dry run acceptable? The alternative is a code-owned exemption of `REPORT_UNSIGNED_DRAFT` that lets the dispatcher continue past the report reader. That exemption would change the publication gate's runner, which v146 and this review both declined.
2. **Route.** `fix-CR-01.patch` does not fit `inline_repair_bound`. G-399's approved scope names "its P1 landing and the 16.12.50 release".

## Priced and kept

| Subject | Price | Why it stays | Evidence |
|---|---|---|---|
| `card_cell_reader_errors` and the plain `draft_errors` path | about 1 s per implementation or verification draft | the iterative preflight a producer runs while editing stays cheap; only the last call pays a gate run | R6; `references/report-draft-preflight.md` keeps the plain command first |
| `report-author --role signer` without a dry run | one 13–48 s gate run per signing if wired | the signed bytes meet the same gate at `round_close.py report`, and a refusal at either step is re-signed by `report-author` from the same native signer record, so wiring it buys nothing | `tools/round_close.py` `report_author`, `report` |
| The dispatcher stopping at its first failing gate | one more dry run per newly surfaced gate; the signer's runtime reader is read only at publication | the commit route stops there as well; changing `_run_fixed` touches the publication gate | R2; v146 R5 |

## Additive recommendations found and dropped

- **A `--staged-gate` default for the 21 automated preflight call sites.** Each would start a 13–48 s gate on fixture repositories, and G-399 asked for opt-in.
- **A whole-payload pin through `context_packet.py protected-payload`.** The envelope is what the payload embeds, and the launch-context pin reads it exactly.

## Handoff
- Source: `operator request`
- Scope: `CR-01`
- State: `reviewed`
- Evidence: `f4656d239ed0e6224fb995d11abee34c0c38e3c1`
- Next: `/impl-guide docs/audits/pragmatic-review-report-v147.md`
