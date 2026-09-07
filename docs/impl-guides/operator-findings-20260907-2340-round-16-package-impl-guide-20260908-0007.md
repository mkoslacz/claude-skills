*plumbrule v14.0.0*

# Implementation guide — the round-16 package: every late refusal becomes an executable precondition, and every vacuous reading grows a way to fail

**Toolkit version:** 14.0.0
**Source:** `docs/audits/operator-findings-20260907-2340-round-16-package.md`
**Source:** `docs/impl-guides/operator-findings-20260907-1910-round-15-package-impl-guide-20260907-1925-verify-report-20260907-2145.md`
**Generated:** 2026-09-08 00:07:00 CEST
**Severity filter:** medium
**Start profile:** default
**Goal doc:** `docs/impl-guides/operator-findings-20260904-2115-session-close-impl-guide-20260904-2155-goal.md`
**First guide:** `docs/impl-guides/operator-findings-20260904-2115-session-close-impl-guide-20260904-2155.md`
**Parent cycle:** `docs/impl-guides/review-cycle-delivery-20260904-2130.md`
**Target:** /Users/botmateusz/workspaces/claude/claude-skills
**Base commit:** `2c5d646`

## Why this guide

Round 15 recorded thirteen failure rows while it ran — more than any round of this cycle — and closed 32 findings rounds 13 and 14 could not. 10 cards, 5 agents, one wave. **Eight cards are the durable repairs** for those thirteen rows, each citing the rows it makes durable; **two are record-only re-cards** of the `IV` rows round 15's own verification emitted against its implementation report, carded here by exact ref so neither crosses a second boundary. Every reading below was executed at `2c5d646` and every agent line is the union of its cards' files including each card's `New files` (`F-43`). Wave agents run only the modules their cards name (`D-17`); the whole tree runs once, at the result commit.

## Triage notes (Step 1)

All 10 refs clear the `medium` filter or are round 15's own `IV` rows. No rejection, `landed` or `discharged` row is proposed. The two `IV` cards are record-only: round 15 removed the condition each measured after its admission — the parked register commit was re-applied and the round's evidence retained — and removing a condition is not closing a finding, so each card re-measures its row against the current tree and closes it on that reading. Nothing here repairs a `partial`: round 15 verified 36 of 36 cards.

### Recurrence (Step 1.7) — attempted cycles per subject, from the lineage

- **`docs/audits/operator-findings-20260907-2340-round-16-package.md#OP-01`** — IMPL-1: first carding of this subject. **attempted = 0**.
- **`docs/audits/operator-findings-20260907-2340-round-16-package.md#OP-02`** — IMPL-2: first carding of this subject. **attempted = 0**.
- **`docs/audits/operator-findings-20260907-2340-round-16-package.md#OP-03`** — IMPL-3: first carding of this subject. **attempted = 0**.
- **`docs/audits/operator-findings-20260907-2340-round-16-package.md#OP-07`** — IMPL-4: first carding of this subject. **attempted = 0**.
- **`docs/audits/operator-findings-20260907-2340-round-16-package.md#OP-04`** — IMPL-5: first carding of this subject. **attempted = 0**.
- **`docs/audits/operator-findings-20260907-2340-round-16-package.md#OP-05`** — IMPL-6: first carding of this subject. **attempted = 0**.
- **`docs/audits/operator-findings-20260907-2340-round-16-package.md#OP-06`** — IMPL-7: first carding of this subject. **attempted = 0**.
- **`docs/impl-guides/operator-findings-20260907-1910-round-15-package-impl-guide-20260907-1925-verify-report-20260907-2145.md#IV-02`** — IMPL-8: carded and delivered once already; that round's verification could not be admitted, so the subject has never been measured by a verifier. **attempted = 1**, and this carding is record-only: it re-reads rather than re-implements.
- **`docs/audits/operator-findings-20260907-2340-round-16-package.md#OP-08`** — IMPL-9: first carding of this subject. **attempted = 0**.
- **`docs/impl-guides/operator-findings-20260907-1910-round-15-package-impl-guide-20260907-1925-verify-report-20260907-2145.md#IV-01`** — IMPL-10: carded and delivered once already; that round's verification could not be admitted, so the subject has never been measured by a verifier. **attempted = 1**, and this carding is record-only: it re-reads rather than re-implements.

### Tier (D-15)

Standard by default. Four agents run `high` for the written architectural reason `D-15` admits. Workstream A carries `OP-01` and `OP-02`, which add an executable precondition to the launch path and make two readings able to fail; both change what the toolkit refuses. Workstream C carries `OP-04`, which closes an ownership hole in the admission check without weakening admission. Workstream D carries `OP-06`, which extends the tool that drives Git, four other tools and the launch input from generated inputs. Workstreams B and E are `standard`: contract prose plus its readers. No card is promoted for a repeat after a recorded `failed`/`partial`.

### Paperwork spinning (Step 1.8)

Derived. Eight of these subjects are first cardings of failures observed once each, so the gate's *what changed* half has nothing to read. The two `IV` cards are second cardings of subjects whose condition round 15 already removed; what changed is that the removal is in the tree and the finding is not yet closed, which is what a record-only re-card exists to settle.

### Hazards for the writers

1. **Two of the ten cards change nothing.** `R15-IV-01` and `R15-IV-02` are record-only: run the reading, paste the output, change no byte. If a record-only reading is **not** at target, report that card `blocked — not at target` and do not repair it — its scope grants no file, and a writer changing a byte no agent line admits is what blocked rounds 13 and 14.
2. **Mandatory-path files.** `review-cycle/SKILL.md`, `impl-guide/SKILL.md`, `references/runtime-execution.md` and `references/review-lifecycle.md` are on the mandatory path; the context-budget re-record is the integration writer's step. Add sentences, never paragraphs, and run `python3 tools/skill_payload_budget.py` if you touched any `*/SKILL.md`.
3. **The `proceed` anchor tuple** in `tests/test_runtime_execution_contract.py` moves with any addition to `references/runtime-execution.md` before its anchor line; the agent that edits both re-derives it once, after its edits.
4. **Table cells.** No raw bar inside a Markdown table cell; alternations are tuples in code and words in prose.
5. **Targeted tests only.** Run the modules the card names and the modules the change reaches; never the whole suite. Modules above 200 s on this host (`tests.test_report_content_contract`, `tests.test_finding_guard`, `tests.test_runtime_execution_contract`, `tests.test_falsifiable_card_contract`, `tests.test_skill_behaviour`) go to the background with one blocking wait on a completion marker.
6. **A restarted agent** reads its worktree (`git status --short`, its own worker report) before it works.
7. **Never edit a committed report or guide.** Every `docs/audits/**` and `docs/impl-guides/**` artifact is immutable; a defect inside one is discharged by name in a reader, never by a rewrite.

---

### IMPL-1: The tool whose stated job is to "make `references/runtime-execution.md`'s two launch preconditions executable" checks ownership and base commit only, 

**Source:** docs/audits/operator-findings-20260907-2340-round-16-package.md#OP-01
**Severity/Priority:** critical
**Workstream:** A — SKILL.md, test_launch_preconditions.py, test_round_close.py and 2 more
**Wave:** 1
**Reasoning tier:** high
**Test baseline:** `Ran 3145 tests in 275.4s across 56 modules (0 failed)`, `python3 tools/concurrent_test_run.py`, measured at `1f0d5fa00775078f0256ea7cf2b16aa54cbabafe`

#### Context

**The tool whose stated job is to "make `references/runtime-execution.md`'s two launch preconditions executable" checks ownership and base commit only, so admission freshness — the one precondition `round_close.py report` breaks by construction on every round — has no executable gate at all, and the capture the round then needs to repair it is emitted under an owner literal that collides with the wave's own integration capture.** Measured on the current tree: `tools/launch_preconditions.py::main` registers exactly three options, `--expected-base`, `--owner`, `--root`, and none of the five admission identifiers `admitted_state`, `admitted-state`, `admitted_probe`, `collection_reaches`, `admission` appears anywhere in its 32 functions; run for real against HEAD with one owner it exits `0`, which is the same answer it gives whether the round's collection still reaches HEAD or not. `tests/test_launch_preconditions.py` carries 51 tests and zero naming admission or freshness, against 10 in `tests/test_round_evidence.py`. The gap is not theoretical: `admitted_state` reads the checkout's own HEAD at `tools/round_evidence.py:930` and `admitted_probe` refuses at `:900` unless the `--head` handed to it already equals that checkout HEAD, so no flag points a pre-render probe at the commit the render is about to make — while `round_close.py report` stages the report and hands `--then-commit` to `tools/lifecycle_gate_dispatch.py`, which commits it as an atomic part of rendering. A probe run before rendering is therefore always stale by launch time. Round 15 paid for that: probe at `1f0d5fa` exit 0, report committed as `508dfd5`, and the verifier refused with `admitted tree changed paths differ from terminal writer union` (`tools/worker_terminal_record.py:643`) because `git diff --name-only 1e5cf07..508dfd5` was 15 paths against a 14-path writer union, the difference being the report itself — 184,764 tokens, 62 tool uses and 517 s, 30.4% of the whole verification step's tokens, against roughly one command and one second for the check that forecloses it. `impl-verify/SKILL.md:385` says such a refusal is "repaired by a capture to HEAD and a re-collect before launch, never discovered by the verifier", yet nothing between rendering and launching performs that capture. The second half blocks the repair the first half needs: `orchestrator:integration` is a hardcoded AST constant at both round-close capture sites, once in `tools/round_close.py` (lines 278-279) and once in `tools/lifecycle_gate_dispatch.py::_commit_gated_plan` (line 920), while `round_evidence.py capture --integration-owner` accepts any string. `--capture-output` is *required* on `round_close.py report`, so every report run mints a second capture owned `orchestrator:integration`; `collect_receipts` then appends `duplicate terminal worker receipt for {owner!r}` (`tools/worker_terminal_record.py:688`) and `merge_collections` refuses `writer {owner!r} is admitted by more than one collection` (`tools/round_evidence.py:875`). The artifact the tool produces is unusable by construction in any round whose wave took an integration capture, which is every round: round 15's `capture-report.json` read owner `orchestrator:integration`, `expected_base 1f0d5fa`, `observed_head 508dfd5`, and the working repair was a hand-made fresh capture under `orchestrator:report`. Repair shape: admission freshness becomes a third executable precondition in `tools/launch_preconditions.py` that no verifier launch may skip, and the capture owner at both round-close sites becomes a threaded argument whose report default is distinct from the wave's integration owner. Recorded in this cycle's failure register as rows `F-71`, `F-72`, observed while round 15 ran; the rows stay the observation and this finding is the durable repair.

#### Reading at guide time

`python3 -c "import ast,pathlib,subprocess,sys;TERMS=('admitted_state','admitted-state','admitted_probe','collection_reaches','admission');TR=lambda p: ast.parse(pathlib.Path(p).read_text(encoding='utf-8'));FU=lambda p: sum(1 for n in ast.walk(TR(p)) if isinstance(n,ast.FunctionDef));FL=lambda p: sorted({c.value for m in TR(p).body if isinstance(m,ast.FunctionDef) and m.name=='main' for c in ast.walk(m) if isinstance(c,ast.Constant) and isinstance(c.value,str) and c.value.startswith('--')});TE=lambda p: [t for t in TERMS if t in pathlib.Path(p).read_text(encoding='utf-8')];OW=lambda p: sum(1 for c in ast.walk(TR(p)) if isinstance(c,ast.Constant) and c.value=='orchestrator:integration');AT=lambda p: sorted(n.name for n in ast.walk(TR(p)) if isinstance(n,ast.FunctionDef) and n.name.startswith('test') and any(k in n.name for k in ('admit','admission','fresh')));H=subprocess.run(['git','rev-parse','HEAD'],capture_output=True,text=True).stdout.strip();RC=subprocess.run([sys.executable,'tools/launch_preconditions.py','--expected-base',H,'--owner','agentA','tools/round_close.py','--root','.'],capture_output=True,text=True).returncode;S='tools/launch_preconditions.py';print({'subject':S,'functions_read':FU(S),'main_flags':FL(S),'admission_terms_read':TE(S),'launch_gate_exit':RC,'hardcoded_owner_literals':{p:OW(p) for p in ('tools/round_close.py','tools/lifecycle_gate_dispatch.py')},'admission_tests':AT('tests/test_launch_preconditions.py')})"` — run from the repository root.

Value at emission: ``{'subject': 'tools/launch_preconditions.py', 'functions_read': 32, 'main_flags': ['--expected-base', '--owner', '--root'], 'admission_terms_read': [], 'launch_gate_exit': 0, 'hardcoded_owner_literals': {'tools/round_close.py': 1, 'tools/lifecycle_gate_dispatch.py': 1}, 'admission_tests': []}``

Proxy and control: proxy: the `admission_terms_read` key substring-matches five admission identifiers against the module's own source bytes; every other key is exact — `main_flags` and `hardcoded_owner_literals` are AST `Constant` reads of the real modules, `admission_tests` are AST `FunctionDef` names, and `launch_gate_exit` is the real CLI's own exit status; negative control: tools/round_evidence.py -> functions_read 24, admission_terms_read all five present, launch_gate_exit 2, hardcoded_owner_literals 0 and 0; negative control → ``{'subject': 'tools/round_evidence.py', 'functions_read': 24, 'main_flags': ['--admitted-head', '--agent', '--calls', '--capture', '--cards', '--closed-by', '--collected', '--diagnose', '--execution-owner', '--expected-base', '--failure-register', '--failure-register needs --observed-against', '--guide', '--head', '--integration-owner', '--native', '--observed-against', '--output', '--probe', '--record', '--root', '--runtime', '--verdict-owner', '--wave'], 'admission_terms_read': ['admitted_state', 'admitted-state', 'admitted_probe', 'collection_reaches', 'admission'], 'launch_gate_exit': 2, 'hardcoded_owner_literals': {'tools/round_evidence.py': 0, 'tools/launch_preconditions.py': 0}, 'admission_tests': ['test_a_probe_state_can_never_stand_in_for_a_verifiers_admission', 'test_admitted_state_cli_projects_both_files_without_hand_edited_fields', 'test_admitted_state_refuses_a_changed_receipt_projection', 'test_an_admission_refusal_appends_one_complete_failure_row', 'test_an_ownership_refusal_carries_the_repair_that_would_admit_the_bytes', 'test_declare_and_collect_admit_a_card_subset_of_a_wave', 'test_diagnose_emits_the_record_and_never_admits_the_refused_bytes', 'test_omitting_the_integration_capture_refuses_the_admitted_union', 'test_probe_admits_the_collection_without_any_verifier_record', 'test_the_dry_run_admits_a_directory_boundary_and_reads_new_files']}``

#### What to do

1. Add admission freshness as the third executable precondition in `tools/launch_preconditions.py::main`: accept a repeatable `--admission-collection PATH` (and the guide/wave it belongs to), import `tools/round_evidence.py::admitted_probe`, call it against the checkout's current HEAD read by the tool itself, and count any `RoundEvidenceError` or `OwnershipRefusal` as a breach so `main()` returns 1 while admission is stale. Print the refusal text unchanged on stderr so the operator sees the same diagnosis the verifier would have produced.
2. Update the module docstring of `tools/launch_preconditions.py`, which currently opens "Make `references/runtime-execution.md`'s two launch preconditions executable" and enumerates exactly two, to name the third; leave `PROBE_TASK_CLASS` alone — that constant is the Codex task class and must not be conflated with the admission probe.
3. Make `impl-verify/SKILL.md:385` route its pre-launch check through the new precondition rather than a standalone `round_evidence.py admitted-state --probe` step, and state that no verifier launch is emitted while that single command is non-zero. Keep the sentence "never discovered by the verifier" only once the command that forecloses it exists.
4. Parameterise the capture owner. Give `tools/round_close.py`'s `report` subcommand a `--capture-owner` argument defaulting to `orchestrator:report`, thread it into the `--capture-owner` forwarded to `tools/lifecycle_gate_dispatch.py`, and replace the literal at `tools/lifecycle_gate_dispatch.py::_commit_gated_plan` line 920 (`integration_owner="orchestrator:integration"`) with that value. Do the same for `tools/round_close.py::integrate` lines 278-279, defaulting there to `orchestrator:integration` so the wave path is unchanged.
5. Add a `--capture-owner` argument to `tools/lifecycle_gate_dispatch.py`'s dispatch parser, validated against the same owner shape `tools/round_evidence.py` already enforces, and refuse an owner already present in any collection handed to `merge_collections` rather than letting `writer {owner!r} is admitted by more than one collection` surface later.
6. Extend `tests/test_launch_preconditions.py` with three tests, since it currently has none naming admission: one where the collection no longer reaches HEAD and `main()` returns 1 naming the stale writer union; one where it does reach HEAD and `main()` returns 0; and one asserting the two round-close capture sites emit distinct owners for the same round, so a future edit that re-hardcodes either literal reddens by name.

2. Re-run the reading above after your change and record its output in the worker report; a reading whose command is a row probe is re-read as the row's own `Read how` cell, executed by hand, and the executed command is written into the report.

#### Scope
- Files: `tests/test_launch_preconditions.py`, `tools/launch_preconditions.py`, `tools/round_close.py`
- New files: none
- Dependencies: none

#### Definition of Done
- [ ] The card's own reading returns its target after the change (the ref's `Read how` cell, re-read)
- [ ] `python3 -m unittest tests.test_launch_preconditions` exits 0
- [ ] Existing tests pass
- [ ] New tests cover the change
- [ ] Linting / CI passes

#### Edge cases
- The cited row is immutable; the repair lands in the files named above, never in the report that emitted it.
- A reading that already returns its target at the base commit makes this a record-only card: record it and change nothing.

#### Test scenarios
- **Unit:** the card's own reading before and after the change, and the modules the DoD names.

#### Dependencies
- Blocked by: none
- Blocks: nothing

---

### IMPL-2: Two readings this cycle trusts report a measurement they never made: `tools.round_close.observe` writes `— (first observation)` into both movement cel

**Source:** docs/audits/operator-findings-20260907-2340-round-16-package.md#OP-02
**Severity/Priority:** critical
**Workstream:** A — SKILL.md, test_launch_preconditions.py, test_round_close.py and 2 more
**Wave:** 1
**Reasoning tier:** high
**Test baseline:** `Ran 3145 tests in 275.4s across 56 modules (0 failed)`, `python3 tools/concurrent_test_run.py`, measured at `1f0d5fa00775078f0256ea7cf2b16aa54cbabafe`

#### Context

**Two readings this cycle trusts report a measurement they never made: `tools.round_close.observe` writes `— (first observation)` into both movement cells whenever `--previous` is absent, silently and at exit 0 at any iteration, and `outcome-review` Step 6 prints `0 collisions` for a round in which neither of its two collision arms can fire.** Calling the real `observe` with `previous=None` returns normally — no refusal — and the ledger row it writes carries `observe_left_cell` and `observe_entered_cell` both `— (first observation)` with `observe_previous_cardinality` null (`tools/round_close.py:745-749`); argparse declares `--previous` with neither `required=True` nor any other default (`tools/round_close.py:1052`), so a missing predecessor is indistinguishable from a genuine iteration 0 — and that same string legitimately heads the ledger at iteration 0 (`docs/cycle-state/review-cycle-delivery-20260904-2130-ledger-20260904-2130.md:17`), which is precisely why it cannot also stand for "not measured". The movement cells are the exact cells the loop's own stall terminator reads. On the second half, executing the shipped Step 6 recipe unmodified — 2,243 B extracted verbatim from `outcome-review/SKILL.md` — against the round-15 guide and that round's range `1e5cf07..1f0d5fa` prints `0 collisions` over 486 concurrent pairs drawn from 36 cards with declared files and 6 commits, while the same run's own bindings measure `step6_pairs_sharing_a_declared_file` **0** and `step6_commits_naming_a_concurrent_pair` **0**: both arms are structurally unable to fire, so the printed string cannot separate a well-packed round from an unmeasured one. Sweeping every guide in `docs/impl-guides/` finds **zero** guides whose concurrent pairs share any declared file, so the file arm has never fired anywhere in this repository. The recipe already owns exactly one non-measurement word, `unmeasurable - no per-wave agent card tags`, and stops one condition short of the case that actually occurs. Repair shape: `observe` refuses a missing `--previous` instead of substituting a first-observation cell, with iteration 0 the single admitted exception and the round close retaining its own snapshot; Step 6 computes and prints its two arm counts beside the result and records its own `unmeasurable` string when both are 0. Recorded in this cycle's failure register as rows `F-75`, `F-76`, observed while round 15 ran; the rows stay the observation and this finding is the durable repair.

#### Reading at guide time

`python3 -c "import sys; sys.path.insert(0,'.'); import importlib, io, json, pathlib, re, subprocess, tempfile; rc=importlib.import_module('tools.round_close'); B=chr(124); nl=chr(10); L=pathlib.Path('docs/cycle-state/review-cycle-delivery-20260904-2130-ledger-20260904-2130.md').read_text(encoding='utf-8').splitlines(); h=[n for n,s in enumerate(L) if s.startswith(rc.LEDGER_HEADER)][0]; led=pathlib.Path(tempfile.mkdtemp())/'l.md'; led.write_text(L[h]+nl+L[h+1]+nl,encoding='utf-8'); o=rc.observe(root=pathlib.Path('.'),ledger=led,iteration=999,delivery_round=999,phase='p',guide='g',target_subset=[],round_cost='c',progress='pr',gate='ok',terminator='t',previous=None); row=[c.strip() for c in led.read_text(encoding='utf-8').splitlines()[2].strip().strip(B).split(B)]; sk=pathlib.Path('outcome-review/SKILL.md').read_text(encoding='utf-8'); code=sk.split(chr(39)+'PY'+chr(39)+nl,1)[1].split(nl+'PY'+nl,1)[0]; gd='docs/impl-guides/operator-findings-20260907-1910-round-15-package-impl-guide-20260907-1925.md'; rg='1e5cf07..1f0d5fa'; G={'__name__':'__main__'}; buf=io.StringIO(); ao=sys.argv; so=sys.stdout; sys.argv=['r',gd,rg]; sys.stdout=buf; exec(compile(code,'step6','exec'),G); sys.stdout=so; sys.argv=ao; P=G['pairs']; W=G['owned']; log=subprocess.run(['git','log','--format=%H%x00%s%x1e',rg],capture_output=True,text=True,check=True).stdout; subs=[e.partition(chr(0))[2] for e in log.split(chr(30)) if e.strip()]; print(json.dumps({'observe_left_cell':row[4],'observe_entered_cell':row[5],'observe_previous_cardinality':o['previous_cardinality'],'step6_output':buf.getvalue().strip(),'step6_pairs':len(P),'step6_pairs_sharing_a_declared_file':sum(1 for a,b in P if W.get(a,set()) & W.get(b,set())),'step6_commits_naming_a_concurrent_pair':sum(1 for s in subs for p in P if set(p) <= set(re.findall(r'IMPL-\d+',s))),'functions_read':['tools.round_close.observe','outcome-review Step 6 recipe '+str(len(code))+' B']},ensure_ascii=False))"` — run from the repository root.

Value at emission: ``{"observe_left_cell": "— (first observation)", "observe_entered_cell": "— (first observation)", "observe_previous_cardinality": null, "step6_output": "0 collisions", "step6_pairs": 486, "step6_pairs_sharing_a_declared_file": 0, "step6_commits_naming_a_concurrent_pair": 0, "functions_read": ["tools.round_close.observe", "outcome-review Step 6 recipe 2243 B"]}``

Proxy and control: exact: the real `tools.round_close.observe` is imported and called, and its ledger row is read back from the file it wrote; the Step 6 recipe is extracted verbatim from `outcome-review/SKILL.md` and executed unmodified, with `pairs` and `owned` read out of its own execution namespace rather than re-derived; negative control → ``{"control_observe_left_cell": "**empty**", "control_observe_entered_cell": "**empty**", "control_observe_previous_cardinality": 110, "control_step6_output": "2 collisions\n  c73c766 IMPL-1+IMPL-2\n  d22298f IMPL-1+IMPL-2", "control_step6_pairs": 1, "control_step6_pairs_sharing_a_declared_file": 1, "control_step6_commits_naming_a_concurrent_pair": 1, "control_functions_read": ["tools.round_close.observe", "outcome-review Step 6 recipe 2243 B", "open refs read: 110"]}``

#### What to do

1. In `tools/round_close.py`, in `observe`, delete the `previous is None` substitution at lines 745-749 (`left_cell = entered_cell = "— (first observation)"`) and raise `RoundCloseError` naming the missing predecessor snapshot instead, admitting exactly one exception: `iteration == 0`, the cycle's real first observation, which is the only row the ledger may carry that string on. Keep `previous_cardinality` `None` only on that admitted path.
2. In the same file, make the absence explicit at the CLI boundary: `observation.add_argument("--previous", type=Path)` at line 1052 currently defaults to `None` silently, so the refusal message should name the round whose close was supposed to leave the snapshot behind rather than surfacing as a generic missing-argument error.
3. Have the round close retain its own `O(n)` refs snapshot as a JSON file under `docs/cycle-state/evidence/round-<n>/`, which the existing `RETAINED_SUFFIXES` rule already admits, so the next `observe` has a predecessor to be given; round-15's evidence directory holds 14 tracked files and no observation snapshot, which is why the defect reproduces rather than being a one-off.
4. In `tests/test_round_close.py`, narrow the assertion at line 395 (`self.assertIn("— (first observation)", rows[0])`) so it holds only for iteration 0, and add a test that `observe` at a non-zero iteration with no `--previous` raises `RoundCloseError` and writes no ledger row at all.
5. In `outcome-review/SKILL.md` Step 6, extend the recipe so that before printing it computes two counts — concurrent pairs whose two cards share at least one declared file, and commits whose subject names both members of one concurrent pair — and prints them beside the result; when both are 0 it must record its own string, `unmeasurable - no pair can collide`, distinct from the existing `unmeasurable - no per-wave agent card tags`, instead of `0 collisions`. Extend the three-case list under the recipe and the report template's `- **Concurrent-pair collisions:**` line to name this fourth case, so the vacuous reading can never be recorded as a measurement again.
6. Re-run this finding's reading after the repair: `observe_left_cell` must become a refusal rather than a cell, and `step6_output` must become the non-vacuity string carrying its two arm counts.

2. Re-run the reading above after your change and record its output in the worker report; a reading whose command is a row probe is re-read as the row's own `Read how` cell, executed by hand, and the executed command is written into the report.

#### Scope
- Files: `outcome-review/SKILL.md`, `tests/test_round_close.py`, `tools/round_close.py`
- New files: none
- Dependencies: none

#### Definition of Done
- [ ] The card's own reading returns its target after the change (the ref's `Read how` cell, re-read)
- [ ] `python3 -m unittest tests.test_round_close` exits 0
- [ ] Existing tests pass
- [ ] New tests cover the change
- [ ] Linting / CI passes

#### Edge cases
- The cited row is immutable; the repair lands in the files named above, never in the report that emitted it.
- A reading that already returns its target at the base commit makes this a record-only card: record it and change nothing.

#### Test scenarios
- **Unit:** the card's own reading before and after the change, and the modules the DoD names.

#### Dependencies
- Blocked by: none
- Blocks: nothing

---

### IMPL-3: A guide card's `#### Definition of Done` is composed only out of the card's own scope, so a corpus sweep — a gate whose subject is a set of live track

**Source:** docs/audits/operator-findings-20260907-2340-round-16-package.md#OP-03
**Severity/Priority:** high
**Workstream:** B — SKILL.md, test_falsifiable_card_contract.py, test_runtime_execution_contract.py
**Wave:** 1
**Reasoning tier:** standard
**Gate reader:** `tests/test_runtime_execution_contract.py`
**Test baseline:** `Ran 3145 tests in 275.4s across 56 modules (0 failed)`, `python3 tools/concurrent_test_run.py`, measured at `1f0d5fa00775078f0256ea7cf2b16aa54cbabafe`

#### Context

**A guide card's `#### Definition of Done` is composed only out of the card's own scope, so a corpus sweep — a gate whose subject is a set of live tracked paths rather than the editing card's files — is structurally unreachable from any DoD the renderer can produce.** `impl-guide/SKILL.md` states the derivation once, at the head of `## IMPLEMENTATION CARD FORMAT`: "Derive the optional `**Gate reader:**` row from the card's final `#### Scope`: emit every scoped test module that `GATE_COMMANDS` runs as a whole `markdown-*` reader once". Both halves of that sentence are present in the span the toolkit's own reader slices (`derivation_scoped_to_card_files` reads True), and that span is the whole of what governs a card's DoD provenance: sliced with the real `CARD_FORMAT_SPAN_BOUNDS` of `ExecutionPlanTierTests` in `tests/test_runtime_execution_contract.py` it is 5,249 B of collapsed text carrying `rules_read` = 3 DoD-governing clauses, of which `rules_naming_a_sweep` = 0, and the span carries `sweep_tokens_in_subject` = 0 across the six tokens a sweep obligation would have to use. Against that, the real sweep is not marginal: `tracked_recipe_carriers()` in `tests/test_lifecycle_gate_dispatch.py` returns 81 tracked carriers, so 81 distinct files a card may legitimately list in `#### Scope` can redden `InstalledToolkitRecipeSweepTests.test_tracked_recipes_resolve_toolkit_executables_from_the_toolkit`, and that test lives in a module no such card owns. The consequence is measured, not predicted. Round 15 wave 1's `IMPL-1` grew a Step and Performed-by table into `review-cycle/SKILL.md` naming 19 tools as bare `tools/x.py`; re-read now from the committed guide, that card's `#### Definition of Done` names exactly one module, `python3 -m unittest tests.test_continuous_mode_contract`, and the string `lifecycle_gate_dispatch` appears nowhere in the card at all. The writer ran four modules, all green; the orchestrator's integrated whole-tree run at `5ffe32b` was `Ran 3145 tests in 344.8s across 56 modules (1 failed)` with 11 residue pairs, and the repair at `1f0d5fa` had to be written as integration bytes outside the plan — `review-cycle/SKILL.md` now carries 23 `<resolved-toolkit>` occurrences. The defect is not that the writer was careless; it is that the DoD-derivation rule quantifies over the card's own files, and a corpus sweep is by definition the class of gate whose subject is not the editing card's files, so no amount of care inside the rule can reach one. Repair shape: the card-format span gains a fourth provenance clause that obliges a card whose final `#### Scope` names any carrier a declared `corpus-sweep` reads to name that sweep's module in its DoD, derived from the live census rather than a typed list of module names, and `CARD_FORMAT_PROVENANCE_CLAUSES` in `tests/test_runtime_execution_contract.py` gains that clause so splicing it out reddens by name through the existing `without_clause` mutation. Recorded in this cycle's failure register as row `F-68`, observed while round 15 ran; the row stays the observation and this finding is the durable repair.

#### Reading at guide time

`python3 -c "import sys; sys.path.insert(0,'.'); import tests.test_runtime_execution_contract as R, tests.test_lifecycle_gate_dispatch as G; k=next(v for v in vars(R).values() if isinstance(v,type) and hasattr(v,'CARD_FORMAT_SPAN_BOUNDS')); p=(R.ROOT/'impl-guide'/'SKILL.md').read_text(encoding='utf-8'); a,b=(p.index(x) for x in k.CARD_FORMAT_SPAN_BOUNDS); span=' '.join(p[a:b].split()); tok=('sweep','corpus sweep','corpus-sweep','whole corpus','does not own','redden'); rules=k.CARD_FORMAT_PROVENANCE_CLAUSES; print({'subject':'impl-guide card-format span','subject_bytes':len(span),'rules_read':len(rules),'rules_naming_a_sweep':sum(1 for c in rules if any(t in c for t in tok)),'sweep_tokens_in_subject':sum(span.count(t) for t in tok),'derivation_scoped_to_card_files':all(s in span for s in ('Derive the optional','emit every scoped test module that')),'sweep_carriers_any_card_can_redden':len(G.tracked_recipe_carriers()),'sweep_module':'tests/test_lifecycle_gate_dispatch.py'})"` — run from the repository root.

Value at emission: ``{'subject': 'impl-guide card-format span', 'subject_bytes': 5249, 'rules_read': 3, 'rules_naming_a_sweep': 0, 'sweep_tokens_in_subject': 0, 'derivation_scoped_to_card_files': True, 'sweep_carriers_any_card_can_redden': 81, 'sweep_module': 'tests/test_lifecycle_gate_dispatch.py'}``

Proxy and control: proxy: the six-token tuple matches sweep-naming prose inside a span sliced structurally by the reader's own `CARD_FORMAT_SPAN_BOUNDS`, and `rules_naming_a_sweep` matches the same tokens inside the reader's own `CARD_FORMAT_PROVENANCE_CLAUSES` tuple; `rules_read`, `subject_bytes` and `sweep_carriers_any_card_can_redden` are exact structural reads of the live reader and the live sweep; negative control: `tests/gate_scope.py` module docstring plus its three real `GATE_SCOPES` names -> `{'rules_naming_a_sweep': 1, 'sweep_tokens_in_subject': 5, 'derivation_scoped_to_card_files': False}`; negative control → ``{'subject': 'gate_scope module docstring', 'subject_bytes': 2875, 'rules_read': 3, 'rules_naming_a_sweep': 1, 'sweep_tokens_in_subject': 5, 'derivation_scoped_to_card_files': False, 'sweep_carriers_any_card_can_redden': 81, 'sweep_module': 'tests/gate_scope.py'}``

#### What to do

1. In `impl-guide/SKILL.md`, inside the `## IMPLEMENTATION CARD FORMAT` span (between the `## IMPLEMENTATION CARD FORMAT` and `## New Patterns This Guide Introduces` bounds that `ExecutionPlanTierTests.CARD_FORMAT_SPAN_BOUNDS` slices), add a fourth provenance clause beside the three the span already carries. It must say that a card whose final `#### Scope` names any file a declared `corpus-sweep` reads owes that sweep's module a named line in its `#### Definition of Done`, and that the obligation is derived — the planner runs the sweep's own carrier derivation over the card's scope, never a written list of module names, because a written list goes stale the moment an eighth sweep ships.
2. State in the same clause why file ownership cannot answer this: a `corpus-sweep`'s subject is a set of live tracked paths, so it lives in a module the editing card never owns, and the existing `**Gate reader:**` derivation from `#### Scope` therefore reaches it never rather than sometimes. Name `tests/gate_scope.py` as the declaration site and `staged_subject_paths` as what narrows such a sweep, so the planner has an executable place to look.
3. Add the new clause verbatim to `CARD_FORMAT_PROVENANCE_CLAUSES` in `tests/test_runtime_execution_contract.py`, making the tuple four entries. `test_card_format_span_binds_both_context_and_definition_of_done` already splices each clause out with `without_clause` and asserts `assert_card_format_binds_context_and_dod` raises, so the new clause inherits its own mutation proof with no new test body; confirm the relocation half of that test (a correct clause written outside the span must still fail) covers the fourth entry by extending the `CARD_FORMAT_PROVENANCE_CLAUSES[:2]` slice or by giving the fourth clause its own relocation case.
4. Add one reader in `tests/test_runtime_execution_contract.py` that derives the census rather than trusting the prose: collect the modules named in `tools/lifecycle_gate_dispatch.GATE_COMMANDS`, use `tests.gate_scope.module_test_cases` and `declared_gate_scopes` to find the ones declaring `CORPUS_SWEEP_SCOPE`, and assert the count is greater than zero, so the clause can never be satisfied by a repository that has no sweeps left and the rule stays live.
5. Re-run the emission reading afterwards. `rules_naming_a_sweep` must leave 0 and `sweep_tokens_in_subject` must leave 0; if either stays at 0 the clause landed outside the span the reader slices, which is exactly the drift the span bounds exist to catch.
6. Stage `impl-guide/SKILL.md` and `tests/test_runtime_execution_contract.py` by exact path and run the staged-role dispatcher before committing, then the whole-tree gate — this repair's own subject is a corpus sweep, so measuring it only on the card's four owned modules would repeat the failure it repairs.

2. Re-run the reading above after your change and record its output in the worker report; a reading whose command is a row probe is re-read as the row's own `Read how` cell, executed by hand, and the executed command is written into the report.

#### Scope
- Files: `impl-guide/SKILL.md`, `tests/test_runtime_execution_contract.py`
- New files: none
- Dependencies: none

#### Definition of Done
- [ ] The card's own reading returns its target after the change (the ref's `Read how` cell, re-read)
- [ ] `python3 -m unittest tests.test_runtime_execution_contract` exits 0
- [ ] Existing tests pass
- [ ] New tests cover the change
- [ ] Linting / CI passes

#### Edge cases
- The cited row is immutable; the repair lands in the files named above, never in the report that emitted it.
- A reading that already returns its target at the base commit makes this a record-only card: record it and change nothing.

#### Test scenarios
- **Unit:** the card's own reading before and after the change, and the modules the DoD names.

#### Dependencies
- Blocked by: none
- Blocks: nothing

---

### IMPL-4: A guide DoD bullet whose truth is a whole-tree wall-clock threshold is unfalsifiable on this host, and not one live reader refuses it. The whole-tree 

**Source:** docs/audits/operator-findings-20260907-2340-round-16-package.md#OP-07
**Severity/Priority:** medium
**Workstream:** B — SKILL.md, test_falsifiable_card_contract.py, test_runtime_execution_contract.py
**Wave:** 1
**Reasoning tier:** standard
**Gate reader:** `tests/test_falsifiable_card_contract.py`
**Test baseline:** `Ran 3145 tests in 275.4s across 56 modules (0 failed)`, `python3 tools/concurrent_test_run.py`, measured at `1f0d5fa00775078f0256ea7cf2b16aa54cbabafe`

#### Context

**A guide DoD bullet whose truth is a whole-tree wall-clock threshold is unfalsifiable on this host, and not one live reader refuses it.** The whole-tree wall clock is not reproducible between sessions at comparable work: round 14 recorded `Ran 3117 tests in 189.7s across 56 modules (0 failed)` at `fd6b14ef289806b6752429ebb5d07f9f39c5e2d2` (`docs/impl-guides/operator-findings-20260907-1910-round-15-package-impl-guide-20260907-1925.md` `**Test baseline:**`, seven copies); round 15, +28 tests and +1% corpus, measured `317.2s` on the main checkout and `307.2s` in an isolated worktree at `1f0d5fa` — a 65% increase over 189.7 s with no corresponding change in work. Both proposed mechanisms are eliminated by the round's own recorded A/B at that same commit: disabling `IMPL-28`'s process pool made the run **slower** (`324.6s` against `307.2s`), and corpus growth was 1%. Test count and exit status stayed exactly reproducible across every one of those runs. Yet the toolkit still admits the threshold as a Definition-of-Done claim. Measured now: `docs/impl-guides/operator-findings-20260906-1952-round-12-package-impl-guide-20260906-2147.md#IMPL-5` carries 6 DoD bullets, exactly 1 of which is the literal `- [ ] The whole-tree wall clock at the result commit is below round 10's 297.4 s`, and all 8 live single-`str` block readers of `tests/test_falsifiable_card_contract.py` were exercised over that card's own bytes with every refusal reader returning 0 — `dod_bullet_scope_defects` 0, `negative_control_key_coverage_defects` 0, `proxy_reading_defects` 0, `recorded_reading_defects` 0. The same eight readers refuse a neighbouring card (`dod_bullet_scope_defects` 1 on the control), so the zero is a genuine silence, not a dead harness. The scale is corpus-wide rather than anecdotal: 308 of the 324 committed `**Test baseline:**` fields carry a seconds figure, and `impl-guide/SKILL.md:462` explicitly invites more of them (`modules: name seconds, …`), while the DoD rule paragraph at `impl-guide/SKILL.md:527-531` — which already forbids a bullet the tree rather than the card makes true — says nothing about a bullet the host clock makes true. Repair shape: state in `impl-guide/SKILL.md` that a DoD bullet may not be a host-timing threshold and that a recorded `**Test baseline:**` time is context, not a comparable, then add the reader in `tests/test_falsifiable_card_contract.py` that refuses such a bullet. Recorded in this cycle's failure register as row `F-70`, observed while round 15 ran; the row stays the observation and this finding is the durable repair.

#### Reading at guide time

`python3 -c "import sys,inspect;sys.path.insert(0,'.');from pathlib import Path;import tests.test_falsifiable_card_contract as C;block=dict(C.card_blocks(Path('docs/impl-guides/operator-findings-20260906-1952-round-12-package-impl-guide-20260906-2147.md').read_text(encoding='utf-8')))['IMPL-5'];readers=[n for n,f in sorted(vars(C).items()) if inspect.isfunction(f) and f.__module__==C.__name__ and [p.annotation for p in inspect.signature(f).parameters.values()]==['str'] and inspect.signature(f).return_annotation=='list[str]'];bullets=C.joined_bullets(C.section_of_block(block,C.DOD_HEADING));wall='- [ ] The whole-tree wall clock at the result commit is below round 10'+chr(39)+'s 297.4 s';print({'card':'IMPL-5','dod_bullets':len(bullets),'wall_clock_dod_bullets':sum(1 for b in bullets if b==wall),'str_list_readers_read':len(readers),'refusals_per_reader':tuple((n,len(getattr(C,n)(block))) for n in readers)})"` — run from the repository root.

Value at emission: ``{'card': 'IMPL-5', 'dod_bullets': 6, 'wall_clock_dod_bullets': 1, 'str_list_readers_read': 8, 'refusals_per_reader': (('dod_bullet_scope_defects', 0), ('joined_bullets', 14), ('negative_control_key_coverage_defects', 0), ('numbered_steps', 3), ('proxy_reading_defects', 0), ('proxy_reading_reasons', 0), ('recorded_reading_defects', 0), ('table_header_cells', 0))}``

Proxy and control: exact: the real `card_blocks`, `section_of_block` and `joined_bullets` readers slice the committed guide bytes, the wall-clock bullet is counted by full-string equality against its literal text, the reader set is selected by live signature introspection (single parameter annotated `str`, return annotation `list[str]`) rather than by name matching, and each reader is invoked on the real card block — no substring, regular expression or ordinal occurrence anywhere in the reading; negative control → ``{'card': 'IMPL-2', 'dod_bullets': 4, 'wall_clock_dod_bullets': 0, 'str_list_readers_read': 8, 'refusals_per_reader': (('dod_bullet_scope_defects', 1), ('joined_bullets', 13), ('negative_control_key_coverage_defects', 0), ('numbered_steps', 3), ('proxy_reading_defects', 0), ('proxy_reading_reasons', 0), ('recorded_reading_defects', 0), ('table_header_cells', 0))}``

#### What to do

1. In `impl-guide/SKILL.md`, extend the DoD rule paragraph that currently ends "A bullet compressing a finding's recommendation must keep the recommendation's qualifier" (around line 527-531, the paragraph beginning "A card's `#### Context` may not assert a measurement"): add that a `Definition of Done` bullet may not be a host-timing threshold — a whole-tree or per-module wall clock, elapsed seconds, or any comparison against a seconds figure recorded in another session — because the same tree on the same host measured 189.7 s, 307.2 s and 317.2 s for the same suite, so the bullet passes or fails on host state rather than on the card's work. Name the reproducible substitutes explicitly: the test **count**, the module set, the exit status, and the `Failing records:` set.
2. In the same file, amend the `**Test baseline:**` field text at line 462 so the recorded seconds and the optional `modules: name seconds, …` clause are labelled as non-comparable context: state that the count, command and commit are what a later round compares against and that the seconds figure is retained only to size the run, never as a threshold a card can be measured against.
3. In `tests/test_falsifiable_card_contract.py`, add a single-`str` block reader beside `dod_bullet_scope_defects` — same shape, `def wall_clock_dod_defects(block: str) -> list[str]` — that walks `joined_bullets(section_of_block(block, DOD_HEADING))` and returns one defect per bullet stating a duration comparison, naming the card and the seconds figure. Reuse the existing bullet machinery; do not add a second Markdown slicer.
4. Give it a `@gate_scope(STAGED_ARTIFACT_SCOPE)` `TestCase` in the two halves the module already uses for this rule class (see `DoDBulletScopeTests`): a prose half asserting the live `impl-guide/SKILL.md` states the rule from step 1, and a mechanical half exercising the new reader against synthetic bullets — one duration threshold refused, one count-and-exit-status bullet admitted.
5. Make the rule prospective, exactly as `tests/test_report_content_contract.py` and the proxy-declaration rule already are: it binds new guide material only, so the two committed bullets that carry this shape today (`operator-findings-20260906-1952-round-12-package-impl-guide-20260906-2147.md#IMPL-5` and its verification report's copy) stay as they are rather than deadlocking against the immutability guard.
6. Do not add a timing baseline, a variance budget, or a per-host calibration file — the measured conclusion is that the wall clock carries no comparable signal on this host, not that it needs a wider tolerance.

2. Re-run the reading above after your change and record its output in the worker report; a reading whose command is a row probe is re-read as the row's own `Read how` cell, executed by hand, and the executed command is written into the report.

#### Scope
- Files: `impl-guide/SKILL.md`, `tests/test_falsifiable_card_contract.py`
- New files: none
- Dependencies: none

#### Definition of Done
- [ ] The card's own reading returns its target after the change (the ref's `Read how` cell, re-read)
- [ ] `python3 -m unittest tests.test_falsifiable_card_contract` exits 0
- [ ] Existing tests pass
- [ ] New tests cover the change
- [ ] Linting / CI passes

#### Edge cases
- The cited row is immutable; the repair lands in the files named above, never in the report that emitted it.
- A reading that already returns its target at the base commit makes this a record-only card: record it and change nothing.

#### Test scenarios
- **Unit:** the card's own reading before and after the change, and the modules the DoD names.

#### Dependencies
- Blocked by: none
- Blocks: nothing

---

### IMPL-5: `round_evidence.py collect` applies its guide-ownership boundary only to *named* agents, so the integration writer can carry any path at all into a ro

**Source:** docs/audits/operator-findings-20260907-2340-round-16-package.md#OP-04
**Severity/Priority:** high
**Workstream:** C — review-lifecycle.md, test_report_content_contract.py, test_round_evidence.py and 1 more
**Wave:** 1
**Reasoning tier:** high
**Test baseline:** `Ran 3145 tests in 275.4s across 56 modules (0 failed)`, `python3 tools/concurrent_test_run.py`, measured at `1f0d5fa00775078f0256ea7cf2b16aa54cbabafe`

#### Context

**`round_evidence.py collect` applies its guide-ownership boundary only to *named* agents, so the integration writer can carry any path at all into a round's admitted diff.** The check sits inside `if name:` at `tools/round_evidence.py:739` (`:557` at round 15's wave-1 base `1e5cf07`, the position the failure register recorded, before that round's own edits grew the file); a snapshot with no `agent` takes the `elif not snapshot["committed"]` arm instead, which measures committedness and nothing whatever about paths. Executed against the shipped `generate_round` and the round-15 guide's real four wave-1 agent lines, the identical three paths `CLAUDE.md`, `tests/fixtures/skill-behaviour/context-budget.json` and `tests/test_skill_behaviour.py` — granted by none of those four lines — refuse with `OwnershipRefusal` when carried by `Agent 2`, and pass the ownership check entirely when carried by `orchestrator:integration`, reaching only the unrelated later `RoundEvidenceError` about a commit mismatch. Round 15's integration capture claimed 5 paths and exactly these 3 were granted to no agent line; `collect` accepted every one and the wave gate exited 0. Round 13 was blocked because a *delegated* writer touched 115 paths its agent line omitted, so identical bytes are refused or admitted purely by which writer carries them. The property at stake: that every byte in a round's admitted diff was produced by a writer a card's agent line grants the path to. Repair shape: measure ownership for every snapshot, deriving the integration writer's boundary from the round's own admitted plan instead of skipping the check, and pin it with a test that an ungranted path in an integration capture refuses by name. Recorded in this cycle's failure register as row `F-67`, observed while round 15 ran; the row stays the observation and this finding is the durable repair.

#### Reading at guide time

`python3 -c "import sys,subprocess;sys.path.insert(0,'.');from tools import round_evidence as R;G='docs/impl-guides/operator-findings-20260907-1910-round-15-package-impl-guide-20260907-1925.md';guide=open(G).read();ROOT=R.Path('.');head=subprocess.run(['git','rev-parse','HEAD'],capture_output=True,text=True).stdout.strip();U=['CLAUDE.md','tests/fixtures/skill-behaviour/context-budget.json','tests/test_skill_behaviour.py'];C=['IMPL-'+str(i) for i in range(10,19)];S=lambda o,p,a: dict({'owner':o,'produced_entries':dict.fromkeys(p,'x'),'committed':True,'observed_head':head,'expected_base':head,'workspace':'/nonexistent','workspace_closeout':'retained-clean','worktree_list':'x','terminal_state':'complete','captured_at':'2026-09-07T00:00:00+00:00'}, **({'agent':a} if a else {}));exec('def P(m,s):'+chr(10)+' try:'+chr(10)+'  m.generate_round(ROOT,guide,1,s,head,C)'+chr(10)+'  return None'+chr(10)+' except BaseException as e:'+chr(10)+'  return type(e).__name__');own=R.plan_ownership(guide,1);i=P(R,[S('orchestrator:integration',U,None),S('w2',[],'Agent 2')]);n=P(R,[S('w2',U,'Agent 2')]);src=R.Path('tools/round_evidence.py').read_text();print({'reader':'tools.round_evidence.generate_round','ownership_guard_line':1+src.splitlines().index('        if name:'),'ungranted_paths':[p for p in U if all(R.outside_ownership(b,[p]) for b in own.values())],'integration_ownership_refusal':i=='OwnershipRefusal','integration_outcome':i,'named_ownership_refusal':n=='OwnershipRefusal','named_outcome':n,'agent_lines_read':len(own)})"` — run from the repository root.

Value at emission: ``{'reader': 'tools.round_evidence.generate_round', 'ownership_guard_line': 739, 'ungranted_paths': ['CLAUDE.md', 'tests/fixtures/skill-behaviour/context-budget.json', 'tests/test_skill_behaviour.py'], 'integration_ownership_refusal': False, 'integration_outcome': 'RoundEvidenceError', 'named_ownership_refusal': True, 'named_outcome': 'OwnershipRefusal', 'agent_lines_read': 4}``

Proxy and control: exact: the shipped `tools.round_evidence.generate_round` is executed twice over the round-15 guide's real wave-1 plan and its refusal class is read directly, and the guard's own position comes from a whole-line equality on a line that occurs exactly once in the file; negative control → ``{'reader': 'repaired copy of tools.round_evidence.generate_round', 'ownership_guard_line': 739, 'ungranted_paths': ['CLAUDE.md', 'tests/fixtures/skill-behaviour/context-budget.json', 'tests/test_skill_behaviour.py'], 'integration_ownership_refusal': True, 'integration_outcome': 'OwnershipRefusal', 'named_ownership_refusal': True, 'named_outcome': 'OwnershipRefusal', 'agent_lines_read': 4, 'control_patched_bytes': 46181, 'control_substitutions': 2}``

#### What to do

1. In `tools/round_evidence.py`, inside `generate_round`, lift the ownership measurement out of the `if name:` branch at line 739 so it runs for every snapshot. Keep the card-closure fan-out (`closes_via`) inside the named branch, where it belongs, and move only the `outside_ownership` call plus its `OwnershipRefusal` raise to a position both arms reach.
2. Give the unnamed snapshot a real boundary instead of an exemption: for `snapshot.get("agent") is None`, derive it from the round's own admitted plan — the union of `ownership.values()` for that wave — so the integration writer may carry only paths some agent line already grants. Call `ownership_diagnosis(guide, wave, owner, name, outside)` on that path too; it already tolerates `agent=None` (`if agent in plan` guards the lookup), and it names the minimal edit that would admit each path.
3. If the integration writer legitimately needs more than that union — the round's own `docs/audits/` and `docs/impl-guides/` record, for instance — make that widening an explicit named constant in `tools/round_evidence.py` (for example `INTEGRATION_BOUNDARY`) rather than an implicit consequence of `if name:`, and state it in `references/review-lifecycle.md` beside the integration-capture rule so it is reviewable text rather than a hole in a conditional.
4. Keep the existing `elif not snapshot["committed"]` refusal. Committedness and ownership are two separate properties of the integration capture; the repair must leave both refusals live, not trade one for the other.
5. Add to `tests/test_round_evidence.py`, next to `test_integration_capture_derives_its_own_committed_paths` and `test_omitting_the_integration_capture_refuses_the_admitted_union`, a test asserting that an integration snapshot whose `produced_entries` include a path no wave agent line grants raises `OwnershipRefusal`, and assert the message and diagnosis name that exact path — so a repair that silently widens the boundary to everything cannot pass it. Add the mirror test that a granted path in an integration capture still passes, so the fix does not simply block the integrator.
6. Re-run the reading in this finding after the repair: `integration_ownership_refusal` must read `True` and `integration_outcome` `OwnershipRefusal`, matching what the control already returns from the repaired copy.

2. Re-run the reading above after your change and record its output in the worker report; a reading whose command is a row probe is re-read as the row's own `Read how` cell, executed by hand, and the executed command is written into the report.

#### Scope
- Files: `references/review-lifecycle.md`, `tests/test_round_evidence.py`, `tools/round_evidence.py`
- New files: none
- Dependencies: none

#### Definition of Done
- [ ] The card's own reading returns its target after the change (the ref's `Read how` cell, re-read)
- [ ] `python3 -m unittest tests.test_round_evidence` exits 0
- [ ] Existing tests pass
- [ ] New tests cover the change
- [ ] Linting / CI passes

#### Edge cases
- The cited row is immutable; the repair lands in the files named above, never in the report that emitted it.
- A reading that already returns its target at the base commit makes this a record-only card: record it and change nothing.

#### Test scenarios
- **Unit:** the card's own reading before and after the change, and the modules the DoD names.

#### Dependencies
- Blocked by: none
- Blocks: nothing

---

### IMPL-6: An implementation report can assert a failure-register state and a guide literal that its own tree contradicts, and every reader the report-content co

**Source:** docs/audits/operator-findings-20260907-2340-round-16-package.md#OP-05
**Severity/Priority:** medium
**Workstream:** C — review-lifecycle.md, test_report_content_contract.py, test_round_evidence.py and 1 more
**Wave:** 1
**Reasoning tier:** high
**Gate reader:** `tests/test_report_content_contract.py`
**Test baseline:** `Ran 3145 tests in 275.4s across 56 modules (0 failed)`, `python3 tools/concurrent_test_run.py`, measured at `1f0d5fa00775078f0256ea7cf2b16aa54cbabafe`

#### Context

**An implementation report can assert a failure-register state and a guide literal that its own tree contradicts, and every reader the report-content contract owns still returns clean — the module has five report-text readers and none of them resolves a report's claim against the artifact it names.** Measured by importing `tests.test_report_content_contract` and collecting the readers whose first parameter is the report text: 5 readers (`implementation_report_source_errors`, `whole_tree_reading_errors`, `next_invocation_errors`, `wave_gate_evidence_errors`, `toolkit_version_errors`), all returning 0 errors on the committed round-15 implementation report. Falsifying that report's `## Follow-up` register claim so it names ids no register version carries (`F-64`/`F-68`/`F-70` rewritten to `F-641`/`F-681`/`F-701`) changes the output of **0 of 5** readers. Falsifying Deviation 1's quoted guide literal (`docs/cycle-state/evidence/round-13/` to `docs/cycle-state/evidence/round-97/`) changes the output of **0 of 5**. The differential is not dead: the identical harness over the identical 5 readers, blanking the `- **Final tests:**` figure to `unavailable`, changes exactly 1 (`whole_tree_reading_errors`), because that one claim *is* bound. So the contract binds the report's test reading to the tree and leaves its register and guide claims entirely unread — which is why round 15's two false assertions (F-73: `F-64`..`F-70` reported as "registered" when the register at `2b5b573` ended at `F-63` and no tree file mentioned `F-64`; F-74: a deviation attributing a `round-13` literal to a guide whose only such literal is `round-15`) were caught by a human verifier as `IV-01` and `IV-02` rather than by any gate. The second one was load-bearing, not clerical: the false premise excused not retaining the round's evidence, leaving its collection, captures and declaration unreadable from the repository. Repair shape: two new report-text readers in `tests/test_report_content_contract.py` that resolve a report's asserted register ids and its deviations' quoted guide literals against those artifacts at the report's own adding commit, plus the rule in `references/review-lifecycle.md` that makes such a sentence a checkable claim rather than prose. Recorded in this cycle's failure register as rows `F-73`, `F-74`, observed while round 15 ran; the rows stay the observation and this finding is the durable repair.

#### Reading at guide time

`python3 -c "import sys,inspect,pathlib;sys.path.insert(0,'.');import tests.test_report_content_contract as M;R=[f for n,f in vars(M).items() if n.endswith('_errors') and inspect.isfunction(f) and list(inspect.signature(f).parameters)[:1]==['text']];t=pathlib.Path('docs/impl-guides/operator-findings-20260907-1910-round-15-package-impl-guide-20260907-1925-impl-report-20260907-2044.md').read_text();run=lambda x:{f.__name__:f(x) for f in R};b=run(t);reg=t.replace('F-64','F-641').replace('F-70','F-701').replace('F-68','F-681');gid=t.replace('docs/cycle-state/evidence/round-13/','docs/cycle-state/evidence/round-97/');print({'readers_run':len(R),'baseline_errors':sum(len(v) for v in b.values()),'register_claim_flagged':sum(1 for k,v in run(reg).items() if v!=b[k]),'guide_literal_claim_flagged':sum(1 for k,v in run(gid).items() if v!=b[k]),'mutations_applied':[reg!=t,gid!=t]})"` — run from the repository root.

Value at emission: ``{'readers_run': 5, 'baseline_errors': 0, 'register_claim_flagged': 0, 'guide_literal_claim_flagged': 0, 'mutations_applied': [True, True]}``

Proxy and control: proxy: the reader set is matched by the name suffix `_errors` plus a first parameter literally named `text`, over the real imported module, and each claim is falsified by exact `str.replace` of the report's own literals; negative control: the `- **Final tests:**` line substituted for the two claims -> `control_whole_tree_claim_flagged` 1 and `control_flagged_readers` `['whole_tree_reading_errors']`, against 0 and 0 for the claims; negative control → ``{'control_readers_run': 5, 'control_baseline_errors': 0, 'control_whole_tree_claim_flagged': 1, 'control_flagged_readers': ['whole_tree_reading_errors'], 'control_mutation_applied': True}``

#### What to do

1. In `references/review-lifecycle.md`, beside `## Card results` and the existing whole-tree precondition, add the rule this finding makes durable: a report sentence that asserts the state of another lifecycle artifact — a failure-register row id claimed as registered, or a literal attributed to the guide the report deviates from — is a claim about the tree the report is committed into, and must resolve there. State both halves explicitly, because F-73 and F-74 are two different artifacts (the run's failure register, and the report's own guide), and name the authority split already used elsewhere: a committed report is read against its adding commit, a staged-new report against the live tree.
2. In `tests/test_report_content_contract.py`, add `register_claim_errors(text, *, root=ROOT)`. Extract every `F-nn` id the report asserts as registered (the `## Follow-up` and `## Deviations from plan` sections, including range forms such as the round-15 report's `F-64`..`F-70` and its per-deviation `Registered as F-68`), resolve the run's failure-register path from `docs/cycle-state/`, and read that register with `git_bytes('show', f'{adding_commit}:{register_path}')` — reusing `path_adding_commits` and the committed/staged-new fallback `toolkit_version_errors` already implements — then emit one error per id absent from that register text. Do not read the register from the live tree for a committed report: at HEAD the register now carries `F-64`..`F-70` (76 rows, highest `F-76`), so a live-tree read would report the round-15 defect as clean.
3. Add `deviation_guide_claim_errors(text, *, root=ROOT)`. For each `## Deviations from plan` entry, collect the backticked path literals it attributes to the plan or guide, resolve the guide path from the report's own guide/`Source:` field, read the guide at the same adding commit, and emit one error per literal absent from those bytes. Round 15's Deviation 1 is the fixture case: `docs/cycle-state/evidence/round-13/` attributed to a guide containing only `docs/cycle-state/evidence/round-15/`.
4. Give both readers `gate_scope('staged-artifact')` so `tools/lifecycle_gate_dispatch.py` runs them over the report's own staged bytes before the commit that would make it immutable, and keep them prospective in the `D5-A` sense — bind only reports added after the rule, so the 12 pre-rule artifacts and the immutable round-15 report are untouched.
5. Add unit cases in the same module driving each reader over fixture report text, not over the committed artifacts: a report claiming `F-641` fails, a report claiming an id the register carries passes, a deviation quoting `docs/cycle-state/evidence/round-97/` fails, and one quoting the guide's real `round-15` literal passes. Then re-run this finding's `read_how`: `readers_run` becomes 7 and both `register_claim_flagged` and `guide_literal_claim_flagged` become at least 1.

2. Re-run the reading above after your change and record its output in the worker report; a reading whose command is a row probe is re-read as the row's own `Read how` cell, executed by hand, and the executed command is written into the report.

#### Scope
- Files: `references/review-lifecycle.md`, `tests/test_report_content_contract.py`
- New files: none
- Dependencies: none

#### Definition of Done
- [ ] The card's own reading returns its target after the change (the ref's `Read how` cell, re-read)
- [ ] `python3 -m unittest tests.test_report_content_contract` exits 0
- [ ] Existing tests pass
- [ ] New tests cover the change
- [ ] Linting / CI passes

#### Edge cases
- The cited row is immutable; the repair lands in the files named above, never in the report that emitted it.
- A reading that already returns its target at the base commit makes this a record-only card: record it and change nothing.

#### Test scenarios
- **Unit:** the card's own reading before and after the change, and the modules the DoD names.

#### Dependencies
- Blocked by: none
- Blocks: nothing

---

### IMPL-7: `tools/wave_driver.py prepare` stops one artifact short of a launch — it renders the briefs, writes `launch-input.json`, exits 0, and leaves the three

**Source:** docs/audits/operator-findings-20260907-2340-round-16-package.md#OP-06
**Severity/Priority:** medium
**Workstream:** D — test_wave_driver.py, wave_driver.py
**Wave:** 1
**Reasoning tier:** high
**Test baseline:** `Ran 3145 tests in 275.4s across 56 modules (0 failed)`, `python3 tools/concurrent_test_run.py`, measured at `1f0d5fa00775078f0256ea7cf2b16aa54cbabafe`

#### Context

**`tools/wave_driver.py prepare` stops one artifact short of a launch — it renders the briefs, writes `launch-input.json`, exits 0, and leaves the three inputs a launch actually consumes to be hand-written every round — and the hand-written route it hands off to carries an undiagnosed 524,288 B ceiling that nothing in the toolkit names.** Running the real `prepare` against the committed round-15 guide at base `1e5cf07110d0400a0fadd2d23645be7f738ff8e0` produces exactly 5 files, four briefs plus `launch-input.json`, and the census reads `has_calls_json False`, `has_tier_resolution False`, `model_effort_declarations 0`. Each agent record carries `['brief', 'cards', 'files', 'label', 'name', 'start_profile', 'tier']`: the tier is resolved, but the canonical model id and effort that `round_evidence.launch_pair` refuses a launch without are not. The identical census over `docs/cycle-state/evidence/round-15/`, the directory the completed launch actually needed, reads 14 files with `calls.json` present, `tier-resolution.json` present and 8 model/effort declarations — that difference is precisely the 34 lines of scratch measured this round (F-65), written by hand after `prepare` had already resolved every input those lines consume, and the gap is silent because `prepare` exits 0 and its JSON looks complete. F-64 is the same unowned surface one artifact over: the round-15 guide renderer's `title()` read a finding whose record-only re-card prefix had already been prepended, so 32 re-cards rendered the one identical heading and the first render read 5 distinct headings for 36 cards; the staged-role gate passed it because no reader checks heading distinctness, and it was caught by eye. The size half is measurable from the same run: the briefs `prepare` writes are 233,217, 233,937, 235,072 and 236,533 B, 938,759 B of material in total, so the hand-written script that inlined them came to 957,849 B against the Workflow tool's 524,288 B refusal threshold and was rejected outright with no partial launch and no diagnosis naming the cause (F-66) — while the literal `524288` appears nowhere in `tools/wave_driver.py`, and `tests/test_wave_driver.py` asserts the gap rather than closing it (`test_prepare_launches_nothing`). A wave one agent larger would have hit the same wall in the same silence. Repair shape: `prepare` additionally emits `calls.json` and the tier-resolution declaration from each agent's already-resolved tier and start profile, and emits the launch script itself passing every brief **by path** rather than inlined — the `F-42` repair that took the refused script to 2,926 B — refusing with the exact byte figure when what it would emit exceeds 524,288 B; `tests/test_wave_driver.py` grows the produced-artifact census and a ceiling case. Recorded in this cycle's failure register as rows `F-64`, `F-65`, `F-66`, observed while round 15 ran; the rows stay the observation and this finding is the durable repair.

#### Reading at guide time

`python3 -c "import sys,tempfile;from pathlib import Path;sys.path.insert(0,'.');from tools import wave_driver as W;run=Path(tempfile.mkdtemp());r=W.prepare(root=Path('.').resolve(),guide=Path('docs/impl-guides/operator-findings-20260907-1910-round-15-package-impl-guide-20260907-1925.md'),wave=1,base='1e5cf07110d0400a0fadd2d23645be7f738ff8e0',records_root=run,run_id='probe');d=Path(r['run_dir']);fs=sorted(p.name for p in d.rglob('*') if p.is_file());txt=''.join(p.read_text(errors='ignore') for p in sorted(d.rglob('*.json')) if p.is_file());briefs=sorted(p.stat().st_size for p in d.rglob('*.brief.txt'));print({'subject':'wave_driver.prepare output','files_read':len(fs),'has_calls_json':'calls.json' in fs,'has_tier_resolution':'tier-resolution.json' in fs,'model_effort_declarations':txt.count('effort'),'brief_bytes':briefs,'brief_bytes_total':sum(briefs),'workflow_script_limit_named_in_module':'524288' in Path('tools/wave_driver.py').read_text()})"` — run from the repository root.

Value at emission: ``{'subject': 'wave_driver.prepare output', 'files_read': 5, 'has_calls_json': False, 'has_tier_resolution': False, 'model_effort_declarations': 0, 'brief_bytes': [233217, 233937, 235072, 236533], 'brief_bytes_total': 938759, 'workflow_script_limit_named_in_module': False}``

Proxy and control: proxy: the file census, the agent-record shape and the brief byte sizes are exact readings of what the real `prepare()` wrote to disk, while `model_effort_declarations` counts the substring `effort` across the run directory's JSON and `workflow_script_limit_named_in_module` matches the literal `524288` in the module source; negative control: `docs/cycle-state/evidence/round-15` with `tools/codex_wave.py` -> `files_read 14, has_calls_json True, has_tier_resolution True, model_effort_declarations 8`; negative control → ``{'subject': 'round-15 completed launch directory, tools.codex_wave', 'files_read': 14, 'has_calls_json': True, 'has_tier_resolution': True, 'model_effort_declarations': 8, 'brief_bytes': [], 'brief_bytes_total': 0, 'workflow_script_limit_named_in_module': False}``

#### What to do

1. In `tools/wave_driver.py`, extend `prepare()` to resolve each plan agent's canonical runtime pair from the `tier` and `start_profile` it already reads into the agent record, and write `calls.json` into the run directory in the shape `tools/round_evidence.py read_calls` and `launch_pair` admit — `runtime`, `record`, `arguments.model`, `arguments.effort`, `launcher` — so no hand-written step supplies the model id. Keep the existing alias refusal path: `launch_pair` rejects a harness alias, so `prepare` must emit the canonical transcript id, never `opus`.
2. In the same function, invoke the real `tools/round_evidence.py declare` with the guide, the wave and the `calls.json` it just wrote, and place the resulting `tier-resolution.json` in the run directory beside `launch-input.json`; record its exit status in `prepare`'s returned dict so a failure to declare is a refusal rather than a silent absence.
3. Add a `LAUNCH_SCRIPT_LIMIT_BYTES = 524288` constant to `tools/wave_driver.py` with the measurement that fixed it (round-15 wave 1, the refused 957,849 B script at base `1e5cf07`), and have `prepare` emit the harness launch script itself, passing each agent's brief **by path** — the `F-42` repair — never inlining brief text into the script body.
4. Make `prepare` refuse with a named `WAVE_DRIVER_SCRIPT_SIZE` error carrying the exact emitted and limit byte figures when the script it composed would exceed that constant, so a wave one agent larger fails with a diagnosis instead of an opaque harness rejection.
5. Extend `prepare`'s returned dict and `launch-input.json` with the paths of `calls.json`, the tier resolution and the launch script, and add `model` and `effort` to each agent record so `launch-input.json` alone is a complete launch description.
6. In `tests/test_wave_driver.py`, replace the gap-asserting shape of `test_prepare_launches_nothing` with tests that (a) census the produced run directory and require `calls.json`, the tier resolution and the launch script beside the briefs, (b) assert each agent record carries a canonical model id and an effort and that a harness alias is refused, (c) assert the emitted script references each brief by path and that no brief body appears in the script bytes, and (d) drive `prepare` with a synthetic plan whose briefs exceed `LAUNCH_SCRIPT_LIMIT_BYTES` and assert the named refusal. Keep the existing assertion that `prepare` launches nothing, cuts no worktree and leaves the checkout clean.
7. Fold the round's guide renderer into the same owner rather than leaving it as session scratch (F-64): give the card renderer an explicit heading source per ref so a record-only prefix cannot be read as the finding's first sentence, and add a reader asserting that a rendered guide's `### IMPL-` headings are distinct across its cards, since the staged-role gate checks no such thing.

2. Re-run the reading above after your change and record its output in the worker report; a reading whose command is a row probe is re-read as the row's own `Read how` cell, executed by hand, and the executed command is written into the report.

#### Scope
- Files: `tests/test_wave_driver.py`, `tools/wave_driver.py`
- New files: none
- Dependencies: none

#### Definition of Done
- [ ] The card's own reading returns its target after the change (the ref's `Read how` cell, re-read)
- [ ] `python3 -m unittest tests.test_wave_driver` exits 0
- [ ] Existing tests pass
- [ ] New tests cover the change
- [ ] Linting / CI passes

#### Edge cases
- The cited row is immutable; the repair lands in the files named above, never in the report that emitted it.
- A reading that already returns its target at the base commit makes this a record-only card: record it and change nothing.

#### Test scenarios
- **Unit:** the card's own reading before and after the change, and the modules the DoD names.

#### Dependencies
- Blocked by: none
- Blocks: nothing

---

### IMPL-8: Record-only re-card of IV-02: `docs/cycle-state/evidence/round-15/` did not exist, and the report's Deviation 1 excused that by asserting the guide's

**Source:** docs/impl-guides/operator-findings-20260907-1910-round-15-package-impl-guide-20260907-1925-verify-report-20260907-2145.md#IV-02
**Severity/Priority:** ⚠️ med.
**Workstream:** D — test_wave_driver.py, wave_driver.py
**Wave:** 1
**Reasoning tier:** high
**Test baseline:** `Ran 3145 tests in 275.4s across 56 modules (0 failed)`, `python3 tools/concurrent_test_run.py`, measured at `1f0d5fa00775078f0256ea7cf2b16aa54cbabafe`

#### Context

**Emitted by round 15's verification against round 15's own implementation report, and carded here without exception.** `docs/cycle-state/evidence/round-15/` did not exist, and the report's Deviation 1 excused that by asserting the guide's Integration step named `…/round-13/`; the committed round-15 guide contains `docs/cycle-state/evidence/round-15/` and never the round-13 literal, which lives in the round-14 guide. The deviation described the renderer's pre-patch state instead of the artifact. The evidence was retained after admission, which is not a closure — this card re-measures the row and closes it on that reading.

#### Reading at guide time

`python3 -c "import pathlib,re;t=pathlib.Path('docs/impl-guides/operator-findings-20260907-1910-round-15-package-impl-guide-20260907-1925-verify-report-20260907-2145.md').read_text();m=re.search(r'^' + re.escape('| ' + chr(96) + 'docs/impl-guides/operator-findings-20260907-1910-round-15-package-impl-guide-20260907-1925-verify-report-20260907-2145.md#IV-02' + chr(96) + ' |') + r'(.*)$',t,re.M);cells=[c.strip() for c in m.group(1).strip().strip(chr(124)).split(chr(124))] if m else [];print({'effects_row_cells':len(cells),'source_row_present':bool(m)})"` — run from the repository root.

Value at emission: ``{'effects_row_cells': 3, 'source_row_present': True}``

#### What to do

1. Re-run the row's own `Read how` against the current tree and paste its exact output into the worker report. Change no bytes; if it is not at target, report `blocked — not at target` with the output.

2. Re-run the reading above after your change and record its output in the worker report; a reading whose command is a row probe is re-read as the row's own `Read how` cell, executed by hand, and the executed command is written into the report.

#### Scope
- Files: none
- New files: none
- Dependencies: none

#### Definition of Done
- [ ] The card's own reading returns its target after the change (the ref's `Read how` cell, re-read)
- [ ] `python3 -m unittest tests.test_version_consistency` exits 0
- [ ] Existing tests pass
- [ ] New tests cover the change
- [ ] Linting / CI passes

#### Edge cases
- The cited row is immutable; the repair lands in the files named above, never in the report that emitted it.
- A reading that already returns its target at the base commit makes this a record-only card: record it and change nothing.

#### Test scenarios
- **Unit:** the card's own reading before and after the change, and the modules the DoD names.

#### Dependencies
- Blocked by: none
- Blocks: nothing

---

### IMPL-9: The wave-gate contract excludes exactly one way of recording a status that is not the gate's — a compound command's — so a backgrounded launch's retur

**Source:** docs/audits/operator-findings-20260907-2340-round-16-package.md#OP-08
**Severity/Priority:** medium
**Workstream:** E — worker-execution-protocol.md, SKILL.md, test_worker_terminal_record.py
**Wave:** 1
**Reasoning tier:** standard
**Test baseline:** `Ran 3145 tests in 275.4s across 56 modules (0 failed)`, `python3 tools/concurrent_test_run.py`, measured at `1f0d5fa00775078f0256ea7cf2b16aa54cbabafe`

#### Context

**The wave-gate contract excludes exactly one way of recording a status that is not the gate's — a compound command's — so a backgrounded launch's return, including a harness "completed, exit code 0" notification for a gate that had not finished a single module, is recorded as the wave's verdict and the shipped reader admits it without a defect.** Measured over the two writer files (68,717 characters of normalized text): 4 status-exclusion windows exist, all 4 name a compound command, and 0 name a backgrounded launch, a wrapper, a launcher, a harness notification, a completion marker or an unobserved run. The protocol positively authorizes the launch shape that produced the failure — `references/worker-execution-protocol.md:235` offers "a plain `&` job", and lines 325-326 say only that backgrounding "changes the launch, never that boundary", never that the launching shell's exit status is not the gate's. The reader half is exact: `published_wave_gate_field` derives 1 field label from `start-impl/SKILL.md`, and `wave_gate_record_defects` returns `[]` for `wave 1: 0` — byte-for-byte the status round 15's `( python3 tools/concurrent_test_run.py > log 2>&1; touch marker ) &` produced one second after launch, with the log at 0 B, no marker on disk, and the real work still alive at pid 35338. Neither `tests/test_worker_terminal_record.py` nor `tools/worker_terminal_record.py` contains the substring `background` (0 occurrences each), so no reader anywhere asks whether the recorded status was observed. Repair shape: the exclusion clause gains the backgrounded-launch class beside the compound one; the field's contract requires the gate's own captured exit plus completion evidence (marker present and log non-empty, or the job's own wait status) before a status may be written; and the reader gains the matching refusal class with a test that reddens on a status recorded from a launcher. Recorded in this cycle's failure register as row `F-69`, observed while round 15 ran; the row stays the observation and this finding is the durable repair.

#### Reading at guide time

`python3 -c "import re,sys,pathlib;sys.path.insert(0,'.');from tests.test_worker_terminal_record import SUMMARY_FIELD,published_wave_gate_field,wave_gate_record_defects;P=('references/worker-execution-protocol.md','start-impl/SKILL.md');T=[pathlib.Path(x).read_text(encoding='utf-8') for x in P];t=' '.join(' '.join(T).split());L=[m.group(1) for m in SUMMARY_FIELD.finditer(T[1]) if 'wave gate' in m.group(1).lower()];f=published_wave_gate_field(T[1]) if len(L)==1 else 'Wave gate exit status';rec=('## Summary'+chr(10)+'- **'+f+':** wave 1: 0'+chr(10)) if len(L)==1 else T[1];E=('is not the gate','is not a gate result','status is not one','timeout is not one');B=('background','wrapper','launcher','notification','harness','detach','marker','unobserved','still running');W=[t[max(0,m.start()-260):m.start()+120] for k in E for m in re.finditer(re.escape(k),t)];print({'chars_read':len(t),'field_labels_read':len(L),'admits_a_status_no_one_observed':wave_gate_record_defects(rec,1,f)==[],'status_exclusion_windows':len(W),'naming_a_compound_command':sum(1 for w in W if 'compound' in w.lower()),'naming_a_backgrounded_or_unobserved_run':sum(1 for w in W if any(b in w.lower() for b in B))})"` — run from the repository root.

Value at emission: ``{'chars_read': 68717, 'field_labels_read': 1, 'admits_a_status_no_one_observed': True, 'status_exclusion_windows': 4, 'naming_a_compound_command': 4, 'naming_a_backgrounded_or_unobserved_run': 0}``

Proxy and control: proxy: the reader half is exact — it imports and calls the shipped `published_wave_gate_field` and `wave_gate_record_defects` on the real `start-impl/SKILL.md` bytes — while the contract half matches four fixed exclusion phrases and scans a 380-character window around each occurrence for words naming a backgrounded or unobserved run; negative control: `references/untrusted-content.md` plus `references/gate-depth.md` -> `{'control_chars_read': 6344, 'control_field_labels_read': 0, 'admits_a_status_no_one_observed': False, 'status_exclusion_windows': 0, 'naming_a_compound_command': 0, 'naming_a_backgrounded_or_unobserved_run': 0}`, executed at emission.; negative control → ``{'control_chars_read': 6344, 'control_field_labels_read': 0, 'admits_a_status_no_one_observed': False, 'status_exclusion_windows': 0, 'naming_a_compound_command': 0, 'naming_a_backgrounded_or_unobserved_run': 0}``

#### What to do

1. In `references/worker-execution-protocol.md`, extend the exclusion sentence at lines 133-134 ("a compound command's exit status is not the gate's") so it names the second source in the same breath: a backgrounded launch's return is not the gate's exit status either, and neither is a harness completion notification for the launching process. Do the same for the launch-boundary paragraph at lines 242-245 and the Step 5 sentence at lines 325-326, which currently says backgrounding "changes the launch, never that boundary" without saying whose exit status the boundary means.
2. In the same file, make the block-once rule at lines 234-239 produce evidence rather than only a shape: state that the gate's own process must write its exit status (for example `python3 tools/concurrent_test_run.py > log 2>&1; echo $? > status` inside the backgrounded subshell), and that the recorded value is read from that file only after the completion marker exists and the log is non-empty. A marker that does not exist, or a 0-byte log, is `blocked` with that exact reason, never an exit code.
3. In `start-impl/SKILL.md`, apply the same two sentences where the field is mandated (the wave-gate step at lines 282-297, which today excludes only "a compound command's status", and the closing gate rule at lines 608-609), and extend the `## Summary` template at line 468 so the field's value carries the completion evidence beside the code.
4. In `tests/test_worker_terminal_record.py`, add the refusal class to `wave_gate_record_defects` next to the existing three (absent entry, `blocked` with no reason, neither form): a bare exit code recorded without its completion evidence is malformed under its own name. Neither this module nor `tools/worker_terminal_record.py` contains the substring `background` today, so add a test that reddens on the round-15 shape — a status recorded from a launcher with a 0-byte log and no marker — and a companion that keeps a gate-measured status admitted.
5. Add a reader in `tests/test_worker_terminal_record.py` over the two writer files asserting the exclusion clause names both classes, so deleting the backgrounded-launch half from either file reddens by name, mirroring the existing `gate_repetition_defects` pattern that reads both copies of a rule.

2. Re-run the reading above after your change and record its output in the worker report; a reading whose command is a row probe is re-read as the row's own `Read how` cell, executed by hand, and the executed command is written into the report.

#### Scope
- Files: `references/worker-execution-protocol.md`, `start-impl/SKILL.md`, `tests/test_worker_terminal_record.py`
- New files: none
- Dependencies: none

#### Definition of Done
- [ ] The card's own reading returns its target after the change (the ref's `Read how` cell, re-read)
- [ ] `python3 -m unittest tests.test_worker_terminal_record` exits 0
- [ ] Existing tests pass
- [ ] New tests cover the change
- [ ] Linting / CI passes

#### Edge cases
- The cited row is immutable; the repair lands in the files named above, never in the report that emitted it.
- A reading that already returns its target at the base commit makes this a record-only card: record it and change nothing.

#### Test scenarios
- **Unit:** the card's own reading before and after the change, and the modules the DoD names.

#### Dependencies
- Blocked by: none
- Blocks: nothing

---

### IMPL-10: Record-only re-card of IV-01: The report's `## Follow-up` stated that failure rows `F-64`..`F-70` "were registered" while the register ended at `F-63`

**Source:** docs/impl-guides/operator-findings-20260907-1910-round-15-package-impl-guide-20260907-1925-verify-report-20260907-2145.md#IV-01
**Severity/Priority:** ⚠️ med.
**Workstream:** E — worker-execution-protocol.md, SKILL.md, test_worker_terminal_record.py
**Wave:** 1
**Reasoning tier:** standard
**Test baseline:** `Ran 3145 tests in 275.4s across 56 modules (0 failed)`, `python3 tools/concurrent_test_run.py`, measured at `1f0d5fa00775078f0256ea7cf2b16aa54cbabafe`

#### Context

**Emitted by round 15's verification against round 15's own implementation report, and carded here without exception.** The report's `## Follow-up` stated that failure rows `F-64`..`F-70` "were registered" while the register ended at `F-63` and no file in the tree mentioned `F-64`: the rows had been drafted and their commit parked as a patch to protect the round's admitted diff, and the report was written from the draft rather than from the tree. The condition was removed after admission by re-applying the parked commit, which is not a closure — this card re-measures the row against the current tree and closes it on that reading.

#### Reading at guide time

`python3 -c "import pathlib,re;t=pathlib.Path('docs/impl-guides/operator-findings-20260907-1910-round-15-package-impl-guide-20260907-1925-verify-report-20260907-2145.md').read_text();m=re.search(r'^' + re.escape('| ' + chr(96) + 'docs/impl-guides/operator-findings-20260907-1910-round-15-package-impl-guide-20260907-1925-verify-report-20260907-2145.md#IV-01' + chr(96) + ' |') + r'(.*)$',t,re.M);cells=[c.strip() for c in m.group(1).strip().strip(chr(124)).split(chr(124))] if m else [];print({'effects_row_cells':len(cells),'source_row_present':bool(m)})"` — run from the repository root.

Value at emission: ``{'effects_row_cells': 3, 'source_row_present': True}``

#### What to do

1. Re-run the row's own `Read how` against the current tree and paste its exact output into the worker report. Change no bytes; if it is not at target, report `blocked — not at target` with the output.

2. Re-run the reading above after your change and record its output in the worker report; a reading whose command is a row probe is re-read as the row's own `Read how` cell, executed by hand, and the executed command is written into the report.

#### Scope
- Files: none
- New files: none
- Dependencies: none

#### Definition of Done
- [ ] The card's own reading returns its target after the change (the ref's `Read how` cell, re-read)
- [ ] `python3 -m unittest tests.test_version_consistency` exits 0
- [ ] Existing tests pass
- [ ] New tests cover the change
- [ ] Linting / CI passes

#### Edge cases
- The cited row is immutable; the repair lands in the files named above, never in the report that emitted it.
- A reading that already returns its target at the base commit makes this a record-only card: record it and change nothing.

#### Test scenarios
- **Unit:** the card's own reading before and after the change, and the modules the DoD names.

#### Dependencies
- Blocked by: none
- Blocks: nothing

---

## Execution plan

Resolve runtime and workspace mode per `references/runtime-execution.md`. Compose by ownership and dependencies first; split by tier/profile only when the launch call requires it. All waves remain inside this guide's initial `/start-impl` attempt and do not consume `delivery_round`. That attempt's fresh verify completes one round; a dirty exact repair starts the next one. Each agent owns its listed files, and no agent line carries a tier range.

### Guide execution wave 1 (parallel)
- **Agent 1 — Workstream A: SKILL.md, test_launch_preconditions.py, test_round_close.py and 2 more** — IMPL-1, IMPL-2 — files: `outcome-review/SKILL.md`, `tests/test_launch_preconditions.py`, `tests/test_round_close.py`, `tools/launch_preconditions.py`, `tools/round_close.py` — complexity: M — reasoning: high
- **Agent 2 — Workstream B: SKILL.md, test_falsifiable_card_contract.py, test_runtime_execution_contract.py** — IMPL-3, IMPL-4 — files: `impl-guide/SKILL.md`, `tests/test_falsifiable_card_contract.py`, `tests/test_runtime_execution_contract.py` — complexity: M — reasoning: standard
- **Agent 3 — Workstream C: review-lifecycle.md, test_report_content_contract.py, test_round_evidence.py and 1 more** — IMPL-5, IMPL-6 — files: `references/review-lifecycle.md`, `tests/test_report_content_contract.py`, `tests/test_round_evidence.py`, `tools/round_evidence.py` — complexity: M — reasoning: high
- **Agent 4 — Workstream D: test_wave_driver.py, wave_driver.py** — IMPL-7, IMPL-8 — files: `tests/test_wave_driver.py`, `tools/wave_driver.py` — complexity: M — reasoning: high
- **Agent 5 — Workstream E: worker-execution-protocol.md, SKILL.md, test_worker_terminal_record.py** — IMPL-9, IMPL-10 — files: `references/worker-execution-protocol.md`, `start-impl/SKILL.md`, `tests/test_worker_terminal_record.py` — complexity: M — reasoning: standard

### Integration (after the last wave) — the integration writer
- Re-record the context budget (`python3 tools/context_budget_rerecord.py apply`, then `check`) **before** the verdict run, not after (`F-46`), run `./install.sh`, reclaim the round's own harness worktrees, take the whole-tree verdict once at the round's result commit and diff its record-set block against round 15's, retain this round's generated inputs under `docs/cycle-state/evidence/round-16/`, and write the implementation report from the wave facts with `python3 tools/round_close.py report`.

| Guide execution wave | Agents | Cards | Complexity | Reasoning | Start profile | Dependencies | Target repository | Fast lane | Wave lane | Full lane |
|-------|--------|-------|------------|-----------|---------------|---------------|--------------------|-----------|-----------|-----------|
| 1 | 5 | 10 | M | high, standard | default | none | `/Users/botmateusz/workspaces/claude/claude-skills` | `full — references/gate-depth.md admits no gate point below full` | `full — references/gate-depth.md admits no gate point below full` | `python3 tools/concurrent_test_run.py` |

The three lane cells are the target repository's own declaration, read rather than invented: `references/gate-depth.md` admits no gate point below `full` for this repository, so both shallower lanes record `full` with that reason, and the full lane is the published runner.

## Handoff
- Source: `docs/audits/operator-findings-20260907-2340-round-16-package.md`, `docs/impl-guides/operator-findings-20260907-1910-round-15-package-impl-guide-20260907-1925-verify-report-20260907-2145.md`
- Scope: `docs/audits/operator-findings-20260907-2340-round-16-package.md#OP-01`, `docs/audits/operator-findings-20260907-2340-round-16-package.md#OP-02`, `docs/audits/operator-findings-20260907-2340-round-16-package.md#OP-03`, `docs/audits/operator-findings-20260907-2340-round-16-package.md#OP-07`, `docs/audits/operator-findings-20260907-2340-round-16-package.md#OP-04`, `docs/audits/operator-findings-20260907-2340-round-16-package.md#OP-05`, `docs/audits/operator-findings-20260907-2340-round-16-package.md#OP-06`, `docs/impl-guides/operator-findings-20260907-1910-round-15-package-impl-guide-20260907-1925-verify-report-20260907-2145.md#IV-02`, `docs/audits/operator-findings-20260907-2340-round-16-package.md#OP-08`, `docs/impl-guides/operator-findings-20260907-1910-round-15-package-impl-guide-20260907-1925-verify-report-20260907-2145.md#IV-01`
- State: `planned`
- Evidence: `2c5d6468ce6bb3d31eace92d87e58edd9210b4e5`; every reading above executed at that commit, none refused
- Next: `/start-impl docs/impl-guides/operator-findings-20260907-2340-round-16-package-impl-guide-20260908-0007.md`
