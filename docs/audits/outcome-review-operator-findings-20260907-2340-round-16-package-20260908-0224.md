*plumbrule v14.0.0*

# Outcome Review — operator findings 20260907-2340, the round-16 package

## Review moment
- **Date:** 2026-09-08 02:24:39 +0200
- **Branch:** main
- **Commit:** `670000846252d9862d60241e30b797f489956ae0` — decisions: D-41 — the repair claims no closure and round 17 carries the residue
- **Source report:** `docs/audits/operator-findings-20260907-2340-round-16-package.md`
- **Closing report:** `docs/impl-guides/operator-findings-20260907-2340-round-16-package-impl-guide-20260908-0007-verify-report-20260908-0132.md`
- **Guide:** `docs/impl-guides/operator-findings-20260907-2340-round-16-package-impl-guide-20260908-0007.md` — read from the closing report's `## Handoff` `Source:` field and never assumed. That field names three values; exactly one is a guide, the second being the round's implementation report and the third the literal `none`, so no disambiguation was needed. The mapping was then re-derived from the guide's own per-card `**Source:**` refs rather than from the closing report's prose.
- **Findings:** 8 in source — 5 measured, 3 excluded (card verified `partial`, finding still open: 3)
- **Reviewer:** Claude (outcome-review skill), freshly launched independent no-history sub-agent with no history of the implementation or its verification
- **Toolkit version:** 14.0.0
- **Protected admission:** `direct-protected-admission-v1` — **admitted**, recomputed here in full by the code-owned tools rather than reasoned to or copied from any report (`### Recomputed admission, verbatim tool output`). Complete recomputed envelope: `task_class=outcome measurement`; `route=freshly launched no-history sub-agent, Claude harness Workflow subagent, workflow wf_13e44ae3-7b9, primary checkout, read-only until this report is written`; `authority=final`; `capability=independent effect measurement of Python and Markdown lifecycle artifacts in this repository`; `reasoning_tier=claude-opus-5/xhigh`; `required_reasoning_tier=claude-opus-5/xhigh` — the maximum of the `standard/promoted` floor and the closing report's own verifier rung, which its `**Reasoning tier applied:**` line records as `claude-opus-5`/`xhigh`; this run equals it and is never `economy`; `start_profile=default`; `resolved_model=claude-opus-5`; `resolved_effort=xhigh` — both read from this run's own native record `~/.claude/projects/-Users-botmateusz-workspaces-claude-claude-skills/85be2667-1d76-4647-8140-b1a71a5d8b88/subagents/workflows/wf_13e44ae3-7b9/agent-af48ab475d41d2c2a.jsonl`, whose 70 assistant records are every one `claude-opus-5` with top-level `effort` `xhigh`, and never from any report; `workspace_mode=primary checkout, no managed probe worktree allocated, no mutation, no commit`; `expected_base=670000846252d9862d60241e30b797f489956ae0`; `started_head=670000846252d9862d60241e30b797f489956ae0`; `recovered_head=head=670000846252d9862d60241e30b797f489956ae0` (equal, no recovery); `head_tree=ce4ae2b792a77b8e8a162531e5c44fac33a29d34`; `index_tree=ce4ae2b792a77b8e8a162531e5c44fac33a29d34` (`git write-tree`, equal to the head tree); `staged_paths=[]`; `tracked_worktree_diff=[]`; `untracked_paths=[]` — all three dirty sets empty at admission, `git status --porcelain` and `--untracked-files=all` both printing nothing; `canonical_cwd=/Users/botmateusz/workspaces/claude/claude-skills`; `worktree_git_dir=/Users/botmateusz/workspaces/claude/claude-skills/.git`; `no_history_run_id=af48ab475d41d2c2a`; `no_history_semantic_inputs=` this run's launching brief — the two exact ordered argument paths in that order, the `references/untrusted-content.md` rule, the HEAD precondition and the orchestrator's undertaking to commit nothing while this run lasts, the two exact retained collection paths and the instruction to pass both, the five measurable and three excluded refs to reconcile, the `0f38834..9fd7acc` Step 6 range, the `F-80`/`F-81`/`F-82` shape to test the measurable set against, the staged-not-committed instruction, and the prohibition on starting any Codex session, touching `~/.codex`, or using a pairing code; `mechanical_launch_envelope=` the Workflow launch record named above, 507,991 B at the time of reading, whose first record is `2026-09-08T00:14:58.368Z` and whose code-owned issue instant is `2026-09-08T00:15:00.683Z`; `writer_terminal_evidence=` **ten** admitted writer rows unioned from the round's two retained collections — the wave's `collected2.json` and the same-guide repair's `collected-repair.json` — each carrying its own canonical `worker-terminal-receipt-v1`, each `terminal_state=complete` and `workspace_closeout=clean`, each `joined_at` strictly before `admission_started_at`, owners `a2e0e74428967ac6b`, `a4b5bb0a389d196a6`, `a7f262480aa602d59`, `a8950412375542ac5`, `ab82c5de0e4563e54`, `ac8c30d226ee6b5bd`, `afe3958c1dc73af81`, `orchestrator:cycle-state`, `orchestrator:integration`, `orchestrator:report`, their union reaching `670000846252d9862d60241e30b797f489956ae0`, which is this checkout's HEAD; `execution_owner=outcome:af48ab475d41d2c2a`; `verdict_owner=outcome:af48ab475d41d2c2a`, neither an admitted writer; `fallback=none`; `escalation=none`.
- **Routing receipt:** source — the two exact paths above, supplied as arguments, not discovered. Open set re-derived here by `python3 references/finding_guard.py open --root .` → `open findings: 113 / 1127`, exit 0; that listing carries `OP-01`, `OP-02` and `OP-04` of this source report and none of the other five, so the closed set is exactly five. `python3 references/finding_guard.py check --root . --base HEAD` → `finding guard: ok (1127 findings, 1193 cards, 113 open); 964 artifacts in scope, 964 Git-visible, 0 changed since the base`, exit 0. Route: freshly launched no-history sub-agent outcome measurement; authority `final`; capability independent effect measurement; rung `claude-opus-5`/`xhigh`, at the required tier and never economy. Expected base `670000846252d9862d60241e30b797f489956ae0`; started HEAD the same commit, still HEAD when this report was written; workspace the primary checkout, with no managed probe worktree allocated and no commit, stash, checkout, branch or reset performed by this run — the only index operation is staging this report by its exact path. Execution owner and verdict owner are both `outcome:af48ab475d41d2c2a`. Fallback: none taken. Escalation: none.
- **Concurrent-pair collisions:** `0 collisions` — Step 6's recipe extracted from `outcome-review/SKILL.md` unmodified (2,243 B) and run from the repository root against the guide named above and the round's range `0f38834..9fd7acc`, exit 0. **Neither arm of that test could fire for this range**, so the string is not a pass: see `## Round-completion reading`, which records the independently derived arm counts and names the still-open finding that already carries this defect.
- **Cost vector:** tokens — read from this run's own native record and not estimated, summed over the 70 assistant records carrying a `usage` object at the time this line was written: 140 uncached input, 464,751 cache-creation input, 10,000,766 cache-read input, 9,149 output, 10,474,806 total. Money — `unavailable`, not estimated; this runtime records no pricing in the native record. Wall clock — first record `2026-09-08T00:14:58.368Z`, admission issue instant `2026-09-08T00:15:00.683Z`, report written 2026-09-08 02:24:39 +0200; about 8 minutes. Coordination — 0 sub-agent launches by this run, 0 delegated runtimes, 0 handoffs, 0 retries, 0 managed probe batches, 0 permission refusals, 0 Codex sessions started and no read or write anywhere under `~/.codex`. Counts — 4 admission CLI invocations (`round_evidence.py admitted-state` full form over both collections exit 0, `protected_runtime_record.py --state` exit 0, `--validate` exit 0, and an independent `admitted-state --probe --head` over the same pair exit 0); 2 open-set derivations (`open`, `check`); **5 of the source report's 8 `Read how` cells executed verbatim**, each exactly once, each exit 0; 4 supporting readings of the same subjects, recorded as supporting evidence and never as a finding's value; 1 Step 6 reading plus 1 independent non-vacuity re-derivation of its plan inputs and commit range; 6 direct reads of the checkout envelope. Prompt/context bytes — the launching brief is 3,013 B; this run's own native record file is 507,991 B at the time of reading.

### Recomputed admission, verbatim tool output

Derived here from the two retained collections the brief named, unioned by the tool itself, with this
run's own native record. No coordinate was hand-typed and no value was copied from the round's own
verification report. Both collections are required because this round has a wave **and** a same-guide
repair: the wave's five writers plus `orchestrator:integration` and `orchestrator:report` live in the
first, the repair's two writers plus `orchestrator:cycle-state` in the second, and only their union
reaches this checkout's HEAD.

```text
$ python3 tools/round_evidence.py admitted-state --root . \
    --collected <scratchpad>/round16/wave1c/collected2.json \
    --collected <scratchpad>/round16/wave1c/collected-repair.json \
    --runtime claude --native <this run's own native record> \
    --execution-owner outcome:af48ab475d41d2c2a \
    --verdict-owner outcome:af48ab475d41d2c2a --output <state>
{"admission_started_at":"2026-09-08T00:15:00.683Z","canonical_cwd":"/Users/botmateusz/workspaces/claude/claude-skills","execution_owner":"outcome:af48ab475d41d2c2a","expected_base":"670000846252d9862d60241e30b797f489956ae0","no_history_run_id":"af48ab475d41d2c2a","verdict_owner":"outcome:af48ab475d41d2c2a","verifier_resolved_effort":"xhigh","verifier_resolved_model":"claude-opus-5","writers":[ ... ten rows ... ]}
exit=0

$ python3 tools/protected_runtime_record.py --runtime claude \
    --native <this run's own native record> --state <state> > <record>
exit=0

$ python3 tools/protected_runtime_record.py --validate <record>
valid
exit=0

$ python3 tools/round_evidence.py admitted-state --root . \
    --collected <the same two collections, same order> --probe \
    --head 670000846252d9862d60241e30b797f489956ae0
{"admission_kind":"probe", ... ,"expected_base":"670000846252d9862d60241e30b797f489956ae0", ... }
exit=0
```

The emitted `direct-protected-admission-v1` record carries `schema` exactly
`direct-protected-admission-v1`, `verifier_resolved_model` `claude-opus-5`, `verifier_resolved_effort`
`xhigh`, `admission_started_at` `2026-09-08T00:15:00.683Z`, a `direct_launch_receipt` whose
`accepted_model`/`accepted_effort` equal those two fields, whose `issued_at` equals
`admission_started_at`, whose `expected_base` is this checkout's HEAD, and whose
`admitted_writer_owners` is the sorted ten-owner set matching `admitted_writer_rows` exactly. Neither
owner of this run appears among them. The independent `--probe --head` run over the same ordered pair
was executed **after** the full form rather than instead of it, and its exit status was re-measured
here rather than taken from the brief.

## Measurable set

Derived in the order `outcome-review` Step 1 fixes: the source report's own finding list, then the
open set, then the closing report's card outcomes, then the guide's own per-card `**Source:**` refs.
Every one of the source report's eight findings appears exactly once, here or in
`## Excluded from measurement`.

| Source finding | Card | Outcome in the closing report |
|---|---|---|
| `docs/audits/operator-findings-20260907-2340-round-16-package.md#OP-03` | `docs/impl-guides/operator-findings-20260907-2340-round-16-package-impl-guide-20260908-0007.md#IMPL-3` | verified |
| `docs/audits/operator-findings-20260907-2340-round-16-package.md#OP-05` | `docs/impl-guides/operator-findings-20260907-2340-round-16-package-impl-guide-20260908-0007.md#IMPL-6` | verified |
| `docs/audits/operator-findings-20260907-2340-round-16-package.md#OP-06` | `docs/impl-guides/operator-findings-20260907-2340-round-16-package-impl-guide-20260908-0007.md#IMPL-7` | verified |
| `docs/audits/operator-findings-20260907-2340-round-16-package.md#OP-07` | `docs/impl-guides/operator-findings-20260907-2340-round-16-package-impl-guide-20260908-0007.md#IMPL-4` | verified |
| `docs/audits/operator-findings-20260907-2340-round-16-package.md#OP-08` | `docs/impl-guides/operator-findings-20260907-2340-round-16-package-impl-guide-20260908-0007.md#IMPL-9` | verified |

The guide's card numbering is not the finding's: `OP-07` is carded as `IMPL-4` and `OP-04` as
`IMPL-5`, so a run that assumed `OP-nn` → `IMPL-nn` would have measured the wrong two findings and
produced an entirely plausible-looking report. The mapping above is read from each card's own
`**Source:**` line in the guide and cross-checked against the closing report's card table.

## Measurements

Every `Value now` below is what the cell's own bytes returned when executed from the repository root
at `670000846252d9862d60241e30b797f489956ae0`, this run, exit 0 in every case. No value was taken
from the implementation report, the guide, a card's DoD, or the closing report; where those artifacts
also quote a number, they were not consulted for it.

| Finding | Class | Observable | Value at emission | Value now | Read how |
|---|---|---|---|---|---|
| `docs/audits/operator-findings-20260907-2340-round-16-package.md#OP-03` | achieved | the number of DoD-governing clauses in impl-guide's card-format span that oblige a card to name a corpus sweep its change can redden, beside the count of tracked carriers the real sweep actually reads | ``{'subject': 'impl-guide card-format span', 'subject_bytes': 5249, 'rules_read': 3, 'rules_naming_a_sweep': 0, 'sweep_tokens_in_subject': 0, 'derivation_scoped_to_card_files': True, 'sweep_carriers_any_card_can_redden': 81, 'sweep_module': 'tests/test_lifecycle_gate_dispatch.py'}`` | ``{'subject': 'impl-guide card-format span', 'subject_bytes': 6848, 'rules_read': 4, 'rules_naming_a_sweep': 1, 'sweep_tokens_in_subject': 8, 'derivation_scoped_to_card_files': True, 'sweep_carriers_any_card_can_redden': 81, 'sweep_module': 'tests/test_lifecycle_gate_dispatch.py'}`` | ``python3 -c "import sys; sys.path.insert(0,'.'); import tests.test_runtime_execution_contract as R, tests.test_lifecycle_gate_dispatch as G; k=next(v for v in vars(R).values() if isinstance(v,type) and hasattr(v,'CARD_FORMAT_SPAN_BOUNDS')); p=(R.ROOT/'impl-guide'/'SKILL.md').read_text(encoding='utf-8'); a,b=(p.index(x) for x in k.CARD_FORMAT_SPAN_BOUNDS); span=' '.join(p[a:b].split()); tok=('sweep','corpus sweep','corpus-sweep','whole corpus','does not own','redden'); rules=k.CARD_FORMAT_PROVENANCE_CLAUSES; print({'subject':'impl-guide card-format span','subject_bytes':len(span),'rules_read':len(rules),'rules_naming_a_sweep':sum(1 for c in rules if any(t in c for t in tok)),'sweep_tokens_in_subject':sum(span.count(t) for t in tok),'derivation_scoped_to_card_files':all(s in span for s in ('Derive the optional','emit every scoped test module that')),'sweep_carriers_any_card_can_redden':len(G.tracked_recipe_carriers()),'sweep_module':'tests/test_lifecycle_gate_dispatch.py'})"`` |
| `docs/audits/operator-findings-20260907-2340-round-16-package.md#OP-05` | achieved | the number of report-content readers whose output changes when an implementation report's failure-register claim, or a deviation's quoted guide literal, is falsified against the tree it is committed into | ``{'readers_run': 5, 'baseline_errors': 0, 'register_claim_flagged': 0, 'guide_literal_claim_flagged': 0, 'mutations_applied': [True, True]}`` | ``{'readers_run': 7, 'baseline_errors': 1, 'register_claim_flagged': 1, 'guide_literal_claim_flagged': 1, 'mutations_applied': [True, True]}`` | ``python3 -c "import sys,inspect,pathlib;sys.path.insert(0,'.');import tests.test_report_content_contract as M;R=[f for n,f in vars(M).items() if n.endswith('_errors') and inspect.isfunction(f) and list(inspect.signature(f).parameters)[:1]==['text']];t=pathlib.Path('docs/impl-guides/operator-findings-20260907-1910-round-15-package-impl-guide-20260907-1925-impl-report-20260907-2044.md').read_text();run=lambda x:{f.__name__:f(x) for f in R};b=run(t);reg=t.replace('F-64','F-641').replace('F-70','F-701').replace('F-68','F-681');gid=t.replace('docs/cycle-state/evidence/round-13/','docs/cycle-state/evidence/round-97/');print({'readers_run':len(R),'baseline_errors':sum(len(v) for v in b.values()),'register_claim_flagged':sum(1 for k,v in run(reg).items() if v!=b[k]),'guide_literal_claim_flagged':sum(1 for k,v in run(gid).items() if v!=b[k]),'mutations_applied':[reg!=t,gid!=t]})"`` |
| `docs/audits/operator-findings-20260907-2340-round-16-package.md#OP-06` | achieved | the launch inputs that `tools/wave_driver.py prepare` leaves unwritten after a successful run, and whether the module bounds the harness launch script it never writes | ``{'subject': 'wave_driver.prepare output', 'files_read': 5, 'has_calls_json': False, 'has_tier_resolution': False, 'model_effort_declarations': 0, 'brief_bytes': [233217, 233937, 235072, 236533], 'brief_bytes_total': 938759, 'workflow_script_limit_named_in_module': False}`` | ``{'subject': 'wave_driver.prepare output', 'files_read': 8, 'has_calls_json': True, 'has_tier_resolution': True, 'model_effort_declarations': 12, 'brief_bytes': [234268, 234988, 236123, 237584], 'brief_bytes_total': 942963, 'workflow_script_limit_named_in_module': True}`` | ``python3 -c "import sys,tempfile;from pathlib import Path;sys.path.insert(0,'.');from tools import wave_driver as W;run=Path(tempfile.mkdtemp());r=W.prepare(root=Path('.').resolve(),guide=Path('docs/impl-guides/operator-findings-20260907-1910-round-15-package-impl-guide-20260907-1925.md'),wave=1,base='1e5cf07110d0400a0fadd2d23645be7f738ff8e0',records_root=run,run_id='probe');d=Path(r['run_dir']);fs=sorted(p.name for p in d.rglob('*') if p.is_file());txt=''.join(p.read_text(errors='ignore') for p in sorted(d.rglob('*.json')) if p.is_file());briefs=sorted(p.stat().st_size for p in d.rglob('*.brief.txt'));print({'subject':'wave_driver.prepare output','files_read':len(fs),'has_calls_json':'calls.json' in fs,'has_tier_resolution':'tier-resolution.json' in fs,'model_effort_declarations':txt.count('effort'),'brief_bytes':briefs,'brief_bytes_total':sum(briefs),'workflow_script_limit_named_in_module':'524288' in Path('tools/wave_driver.py').read_text()})"`` |
| `docs/audits/operator-findings-20260907-2340-round-16-package.md#OP-07` | achieved | the verdict every live single-`str` block reader of tests/test_falsifiable_card_contract.py returns for a committed guide card whose Definition of Done asserts a whole-tree wall-clock threshold, beside that bullet's presence in the card | ``{'card': 'IMPL-5', 'dod_bullets': 6, 'wall_clock_dod_bullets': 1, 'str_list_readers_read': 8, 'refusals_per_reader': (('dod_bullet_scope_defects', 0), ('joined_bullets', 14), ('negative_control_key_coverage_defects', 0), ('numbered_steps', 3), ('proxy_reading_defects', 0), ('proxy_reading_reasons', 0), ('recorded_reading_defects', 0), ('table_header_cells', 0))}`` | ``{'card': 'IMPL-5', 'dod_bullets': 6, 'wall_clock_dod_bullets': 1, 'str_list_readers_read': 9, 'refusals_per_reader': (('dod_bullet_scope_defects', 0), ('joined_bullets', 14), ('negative_control_key_coverage_defects', 0), ('numbered_steps', 3), ('proxy_reading_defects', 0), ('proxy_reading_reasons', 0), ('recorded_reading_defects', 0), ('table_header_cells', 0), ('wall_clock_dod_defects', 1))}`` | ``python3 -c "import sys,inspect;sys.path.insert(0,'.');from pathlib import Path;import tests.test_falsifiable_card_contract as C;block=dict(C.card_blocks(Path('docs/impl-guides/operator-findings-20260906-1952-round-12-package-impl-guide-20260906-2147.md').read_text(encoding='utf-8')))['IMPL-5'];readers=[n for n,f in sorted(vars(C).items()) if inspect.isfunction(f) and f.__module__==C.__name__ and [p.annotation for p in inspect.signature(f).parameters.values()]==['str'] and inspect.signature(f).return_annotation=='list[str]'];bullets=C.joined_bullets(C.section_of_block(block,C.DOD_HEADING));wall='- [ ] The whole-tree wall clock at the result commit is below round 10'+chr(39)+'s 297.4 s';print({'card':'IMPL-5','dod_bullets':len(bullets),'wall_clock_dod_bullets':sum(1 for b in bullets if b==wall),'str_list_readers_read':len(readers),'refusals_per_reader':tuple((n,len(getattr(C,n)(block))) for n in readers)})"`` |
| `docs/audits/operator-findings-20260907-2340-round-16-package.md#OP-08` | achieved | the set of non-gate status sources the wave-gate exit-status contract excludes by name, and whether the shipped reader refuses a status recorded from a backgrounded launch rather than from the gate's own process | ``{'chars_read': 68717, 'field_labels_read': 1, 'admits_a_status_no_one_observed': True, 'status_exclusion_windows': 4, 'naming_a_compound_command': 4, 'naming_a_backgrounded_or_unobserved_run': 0}`` | ``{'chars_read': 70254, 'field_labels_read': 1, 'admits_a_status_no_one_observed': False, 'status_exclusion_windows': 4, 'naming_a_compound_command': 4, 'naming_a_backgrounded_or_unobserved_run': 4}`` | ``python3 -c "import re,sys,pathlib;sys.path.insert(0,'.');from tests.test_worker_terminal_record import SUMMARY_FIELD,published_wave_gate_field,wave_gate_record_defects;P=('references/worker-execution-protocol.md','start-impl/SKILL.md');T=[pathlib.Path(x).read_text(encoding='utf-8') for x in P];t=' '.join(' '.join(T).split());L=[m.group(1) for m in SUMMARY_FIELD.finditer(T[1]) if 'wave gate' in m.group(1).lower()];f=published_wave_gate_field(T[1]) if len(L)==1 else 'Wave gate exit status';rec=('## Summary'+chr(10)+'- **'+f+':** wave 1: 0'+chr(10)) if len(L)==1 else T[1];E=('is not the gate','is not a gate result','status is not one','timeout is not one');B=('background','wrapper','launcher','notification','harness','detach','marker','unobserved','still running');W=[t[max(0,m.start()-260):m.start()+120] for k in E for m in re.finditer(re.escape(k),t)];print({'chars_read':len(t),'field_labels_read':len(L),'admits_a_status_no_one_observed':wave_gate_record_defects(rec,1,f)==[],'status_exclusion_windows':len(W),'naming_a_compound_command':sum(1 for w in W if 'compound' in w.lower()),'naming_a_backgrounded_or_unobserved_run':sum(1 for w in W if any(b in w.lower() for b in B))})"`` |

All five moved in the direction their own row predicted, so all five are `achieved` and none emits an
`EFF-nn` row. What follows is the honest residue — supporting readings and clearly labelled
hypotheses that are **not** any of the five findings' values and mint no identity.

**`OP-05`'s `baseline_errors` moved `0` → `1`, and that is the reader working, not a regression.**
Re-running the five-key differential's baseline half alone over the same subject names the single
error: `deviation_guide_claim_errors` returns `a deviation attributes
docs/cycle-state/evidence/round-13/ to the plan, but
docs/impl-guides/operator-findings-20260907-1910-round-15-package-impl-guide-20260907-1925.md at the
live tree carries no such literal`. That is round 15's real `F-74` defect, on a committed report,
caught by the reader this finding asked for — the strongest evidence in this run that an effect
landed on a live subject rather than on a synthetic one.

**`OP-07`'s new reader has no caller outside its own module — hypothesis, not a finding.**
`git grep -n "wall_clock_dod_defects" -- '*.py'` returns four lines, all in
`tests/test_falsifiable_card_contract.py`: the definition, a docstring, and two synthetic-card
assertions. Nothing sweeps it over live guides. Two facts hold it below the finding line, and both
are readings rather than judgement: the finding's own stated repair shape asked for "the reader in
`tests/test_falsifiable_card_contract.py` that refuses such a bullet" and nothing more; and the
cell's own reading exercises that reader against a **real committed guide card**
(`docs/impl-guides/operator-findings-20260906-1952-round-12-package-impl-guide-20260906-2147.md#IMPL-5`)
and gets `1`, so the reader is demonstrably live on a real subject. The same `git grep` shows the
module's pre-existing sibling `dod_bullet_scope_defects` has exactly the same shape, so this is the
module's standing pattern and not a regression this round introduced. Whether a *gate* should run it
over the corpus is a question for the lens that owns test coverage, not for an `EFF-nn` row.

**`OP-08`'s equivalent gap is already open work and is deliberately not duplicated here.** Re-measured
independently: `git grep -n "wave_gate_record_defects(" -- '*.py'` returns callers only inside
`tests/test_worker_terminal_record.py` — 0 outside it. The closing report's own `IV-02`
(`docs/impl-guides/operator-findings-20260907-2340-round-16-package-impl-guide-20260908-0007-verify-report-20260908-0132.md#IV-02`) is exactly that subject, and
`finding_guard.py open` lists it as `unplanned … no guide`, so it travels forward as open work
already. `OP-08`'s own observable moved (`admits_a_status_no_one_observed` `True` → `False`,
`naming_a_backgrounded_or_unobserved_run` `0` → `4`), which is what this skill measures; re-emitting
`IV-02`'s subject as an `EFF-nn` would double-count open work.

**`OP-03`'s purpose-level question cannot be read today — recorded as `not read` for the hypothesis,
never for the finding.** The finding's own observable moved and is `achieved`. Its wider purpose — a
card whose `#### Scope` names a corpus-sweep carrier actually names that sweep's module in its DoD —
can only be read against a guide rendered *after* the clause landed, and no such guide exists yet:
the round-16 guide predates the clause and the same-guide repair reused it. This is stated so a later
reader does not mistake the achieved reading for evidence that a rendered card has ever carried the
new obligation.

**None of the five carries the `F-80`/`F-81`/`F-82` shape.** Tested explicitly, because the brief
named it and because three of this round's own findings failed exactly there. `F-80` is a reading
that samples the set its own repair widened; `F-81` a reading that counts a literal the same card
forbids changing; `F-82` a card step whose output an already-committed test pins to a different
value. For each of the five: the reading's subject was checked against what the card's own steps
change, and each reading discriminates — every one of the five returned a value different from its
emission value at this commit, which is the property all three defect shapes destroy. Two of the five
lean on prose-token proxies that a repair writes into the very text the reading counts
(`OP-03`'s `sweep_tokens_in_subject`, `OP-08`'s `naming_a_backgrounded_or_unobserved_run`), which is
weak but admissible: each declares its proxy, each carries an executed negative control, and each is
paired in the same cell with a structural half read out of live code (`rules_read` from
`CARD_FORMAT_PROVENANCE_CLAUSES`; `admits_a_status_no_one_observed` from the shipped reader itself).
Neither is a self-invalidating cell in the `F-80`..`F-82` sense.

## Excluded from measurement

| Finding | Reason | Evidence |
|---|---|---|
| `docs/audits/operator-findings-20260907-2340-round-16-package.md#OP-01` | still open — the closing report marks its card `partial`, which is not a closure | `python3 references/finding_guard.py open --root .` lists it `verification open / critical`, evidence `…verify-report-20260908-0132.md:partial`; the closing report's `IMPL-1` row reads `partial`, DoD 4 of 5 |
| `docs/audits/operator-findings-20260907-2340-round-16-package.md#OP-02` | still open — the closing report marks its card `partial`, which is not a closure | `python3 references/finding_guard.py open --root .` lists it `verification open / critical`, evidence `…verify-report-20260908-0132.md:partial`; the closing report's `IMPL-2` row reads `partial`, DoD 4 of 5 |
| `docs/audits/operator-findings-20260907-2340-round-16-package.md#OP-04` | still open — the closing report marks its card `partial`, which is not a closure | `python3 references/finding_guard.py open --root .` lists it `verification open / high`, evidence `…verify-report-20260908-0132.md:partial`; the closing report's `IMPL-5` row reads `partial`, DoD 4 of 5 |

Three exclusions, five measurements, eight findings in the source report: the counts reconcile
exactly and no finding is in neither list. The three are excluded under `outcome-review`'s own rule
that a card marked `partial` is not a closure and the work already travels forward at the lifecycle
level — not because their readings are uninteresting. The failure register already records why each
is stuck, in rows `F-80` (`OP-04`), `F-81` (`OP-01`) and `F-82` (`OP-02`), and each of those rows
describes a defect of the **finding's own observable** rather than of the implementation. That is the
same class this skill calls **C**, and it is named here rather than measured because the refs are
open: measuring an open finding is out of scope, and emitting a `C` row for one would create a second
identity for work the graph is already carrying.

## Findings

| ID | Class | Severity | Closed finding | Card | Problem | Recommendation |
|----|-------|----------|----------------|------|---------|----------------|

Empty because nothing needs repair, which is `outcome-review`'s `### Nothing needs repair` branch and
not its deferral branch. The measurable set was non-empty — eight findings in the source report, five
of them closed and all five measured — and every one classified `achieved`: each expected effect's
observable moved in the direction its own row predicted, read now, by the cell's own bytes.
`achieved` is the one class with nothing to carry forward, so `Scope` is `none` and `Next` is `none`.
The report is saved anyway: `## Measurements` is where this toolkit records success as a reading
rather than as conformance.

## Expected effects

| Finding | Observable | Read how | Value at emission |
|---|---|---|---|

Empty because this report emits no `EFF-nn` row, so it owes no expected effect.

## Round-completion reading

Step 6's recipe, extracted from `outcome-review/SKILL.md` unmodified — 2,243 B, the same size the
source report's own `OP-02` cell measured — run from the repository root against the guide named
above and the round's own range:

```text
$ python3 - "docs/impl-guides/operator-findings-20260907-2340-round-16-package-impl-guide-20260908-0007.md" "0f38834..9fd7acc" <<'PY'
  ... the recipe exactly as `outcome-review/SKILL.md` Step 6 publishes it ...
PY
0 collisions
exit=0
```

**Neither arm of the test could fire for this range.** Derived independently of the recipe's own
print, by re-running its plan parse and its `git log` alone and then evaluating the two arm
predicates over its own `pairs` and `owned` namespaces:

```text
step6_output                            0 collisions
waves                                   1 wave, 5 agents, cards IMPL-1..IMPL-10
cards_with_declared_files               10
step6_pairs                             40
step6_commits_in_range                  9
step6_pairs_sharing_a_declared_file     0
step6_commits_naming_a_concurrent_pair  0
```

The plan does carry the two tags the recipe wants — `### Guide execution wave 1` and five
`- **Agent n …**` card lists — so the reading is not the `unmeasurable - no per-wave agent card tags`
case. But the five agents own five disjoint file sets, so **0 of the 40 concurrent pairs share a
declared file**; and each writer commit's subject names only its own agent's two cards, which are a
same-agent sequence and not a concurrent pair, so **0 of the 9 commits name a concurrent pair**. Both
arms are structurally unable to fire. `0 collisions` is what the recipe returns and it is true; it is
**not** evidence that this round's packing was checked and found sound, and it is recorded here as a
non-measurement rather than as a pass.

This is not a new finding. It is exactly the defect `docs/audits/operator-findings-20260907-2340-round-16-package.md#OP-02`
already carries — its own `Value at emission` recorded the same vacuity over round 15's range — and
`OP-02` verified `partial` and is open. The failure register's `F-82` records why the repair as the
card states it is unsatisfiable: `OP-02` step 5 requires the recipe to print
`unmeasurable - no pair can collide` when both arms are zero, while
`RoundTwelveOwnRangeRegressionTests.test_the_round_12_range_now_reads_zero_collisions` pins the real
round-12 guide over its real range at exactly `0 collisions`, and that range **is** the both-arms-zero
case. Both statements were re-read here from the tree at this commit rather than taken from the
register's prose. The residue belongs to `OP-02`, which is open, and mints nothing here.

One boundary, stated because a later reader could otherwise over-read the range: `0f38834..9fd7acc`
is the wave's own range and stops at the integration commit, so it excludes the report commit
`1645771`, the verification `5bb3db9`, and the three same-guide repair commits `5043b51`, `7b4daf6`
and `020a5f3`. Re-reading the two repair writer subjects from `git log` shows each names only one
agent's own two cards (`IMPL-1`,`IMPL-2` for one and `IMPL-5`,`IMPL-6` for the other), which are
same-agent sequences in this plan, so widening the range would not have moved either arm off zero.

## Legacy historical-only EFF proposal

`python3 references/finding_guard.py open --root .` still lists the two historical-only EFFs emitted
before the mutable-locus rule, both `unplanned`, `💡 low`, `no guide`:
`docs/audits/outcome-review-latest-changes-review-20260807-1305-20260807-1728.md#EFF-01` and
`#EFF-02`. They are not edited, reclassified, or consented to here. The known proposal in
`outcome-review/SKILL.md` stands unchanged and is reproduced by reference only; it creates no
lifecycle state, is out of Handoff Scope, and both refs remain open.

## Next step

`none` — this report emits no finding to plan against, so there is nothing for `/impl-guide` to carry.
The round's still-open work is unchanged by this run and is reached by its own routes: the selective
repair set `IMPL-1,IMPL-2,IMPL-5` on the round-16 guide, and the `IV-01`/`IV-02` replan the closing
report already recommends.

## Handoff
- Source: `docs/audits/operator-findings-20260907-2340-round-16-package.md`, `docs/impl-guides/operator-findings-20260907-2340-round-16-package-impl-guide-20260908-0007-verify-report-20260908-0132.md`
- Scope: `none`
- State: `reviewed`
- Evidence: `measured at 670000846252d9862d60241e30b797f489956ae0 under an admitted direct-protected-admission-v1 record unioned from both retained collections (round_evidence.py admitted-state exit 0, protected_runtime_record.py --state exit 0, --validate exit 0 printing valid, independent admitted-state --probe --head exit 0); the five closed findings' Read how cells run verbatim from the repository root, OP-03 returning rules_read 4 with rules_naming_a_sweep 1 and sweep_tokens_in_subject 8, OP-05 readers_run 7 with register_claim_flagged 1 and guide_literal_claim_flagged 1, OP-06 files_read 8 with has_calls_json and has_tier_resolution True and workflow_script_limit_named_in_module True, OP-07 str_list_readers_read 9 with wall_clock_dod_defects 1 and every pre-existing refusal reader still 0, OP-08 admits_a_status_no_one_observed False with naming_a_backgrounded_or_unobserved_run 4; supporting readings deviation_guide_claim_errors naming round 15's F-74 defect on the committed round-15 implementation report, git grep showing 0 callers of wave_gate_record_defects and of wall_clock_dod_defects outside their own module; python3 references/finding_guard.py open --root . at 113 / 1127 listing OP-01, OP-02 and OP-04 and none of the other five; python3 references/finding_guard.py check --root . --base HEAD exit 0 with 964 artifacts and 0 changed since the base; Step 6 over 0f38834..9fd7acc returning 0 collisions across 40 concurrent pairs and 9 commits with both arm counts 0`
- Next: `none`
