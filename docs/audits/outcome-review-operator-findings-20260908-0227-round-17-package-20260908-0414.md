*plumbrule v14.0.0*

# Outcome Review — operator findings 20260908-0227, the round-17 package

## Review moment
- **Date:** 2026-09-08 04:14:00 +0200
- **Branch:** main
- **Commit:** `af97297a1f95ae64808af292b94da9b596798ac9` — registers: F-86 — a hand-typed scope, and a prospective rule blind to its own round
- **Source report:** `docs/audits/operator-findings-20260908-0227-round-17-package.md`
- **Closing report:** `docs/impl-guides/operator-findings-20260908-0227-round-17-package-impl-guide-20260908-0241-verify-report-20260908-0355.md`
- **Guide:** `docs/impl-guides/operator-findings-20260908-0227-round-17-package-impl-guide-20260908-0241.md` — read from the closing report's `## Handoff` `Source:` field, never assumed. That field names three values; exactly one is a guide, the second is the round's implementation report and the third is the literal `none`, so no disambiguation was needed. The card-to-finding mapping below is then re-derived from each card's own `**Source:**` line in the guide, not from the closing report's prose.
- **Findings:** 7 in source — 6 measured, 1 excluded (card verified `partial`, finding still open: 1)
- **Reviewer:** Claude (outcome-review skill), freshly launched independent no-history sub-agent with no history of the implementation or its verification
- **Toolkit version:** 14.0.0
- **Protected admission:** `direct-protected-admission-v1` — **admitted**, recomputed here in full by the code-owned tools and never copied from a report (`### Recomputed admission, verbatim tool output`). Complete recomputed envelope: `task_class=outcome measurement`; `route=freshly launched no-history sub-agent, Claude harness Workflow subagent, workflow wf_c75e91a7-1a3, primary checkout, read-only until this report is written, plus one managed detached probe worktree for the pre-round readings`; `authority=final`; `capability=independent effect measurement of Python and Markdown lifecycle artifacts in this repository`; `reasoning_tier=claude-opus-5/xhigh`; `required_reasoning_tier=claude-opus-5/xhigh` — the maximum of the `standard/promoted` floor and the closing report's own verifier rung, which its `**Reasoning tier applied:**` line records as `claude-opus-5`/`xhigh`; this run equals it and is never `economy`; `start_profile=default`; `resolved_model=claude-opus-5`; `resolved_effort=xhigh` — both read from this run's own native record `~/.claude/projects/-Users-botmateusz-workspaces-claude-claude-skills/85be2667-1d76-4647-8140-b1a71a5d8b88/subagents/workflows/wf_c75e91a7-1a3/agent-a8ac97cad4a92c924.jsonl`, whose 94 assistant records at the time of reading are every one `claude-opus-5` carrying `effort` `xhigh`, and never from any report; `workspace_mode=primary checkout for every reading at HEAD, one lazily created detached managed probe worktree pinned to d885d8b for the pre-round half, no mutation of the primary checkout, no commit`; `expected_base=af97297a1f95ae64808af292b94da9b596798ac9`; `started_head=af97297a1f95ae64808af292b94da9b596798ac9`; `recovered_head=head=af97297a1f95ae64808af292b94da9b596798ac9` (equal, no recovery); `head_tree=1198266d8e638db741f31de32fb60162eb3a60c9`; `index_tree=1198266d8e638db741f31de32fb60162eb3a60c9` (`git write-tree`, equal to the head tree); `staged_paths=[]`; `tracked_worktree_diff=[]`; `untracked_paths=[]` — all three dirty sets empty at admission; `canonical_cwd=/Users/botmateusz/workspaces/claude/claude-skills`; `worktree_git_dir=/Users/botmateusz/workspaces/claude/claude-skills/.git`; `no_history_run_id=a8ac97cad4a92c924`; `no_history_semantic_inputs=` this run's launching brief — the two exact ordered argument paths in that order, the `references/untrusted-content.md` rule, the HEAD precondition, the exact retained collection path to admit from, the six measurable and one excluded ref with the excluded one's stated reason, the instruction to re-read every `Read how` verbatim and never take a value from the implementation report/guide/verification, the forward-half question this round is about, the Step 6 guide and range `d885d8b..ef2706b265430c2f8a5d17d7c335ec102e0c2ee3`, the staged-not-committed instruction, and the prohibition on starting any Codex session, touching `~/.codex`, or using a pairing code; `mechanical_launch_envelope=` the Workflow launch record named above, 566,266 B at the time of reading, whose first record is `2026-09-08T02:05:53.598Z` and whose code-owned issue instant is `2026-09-08T02:05:56.035Z`; `writer_terminal_evidence=` **six** admitted writer rows derived by the tool from the round's retained collection `collected3.json`, each carrying its own canonical `worker-terminal-receipt-v1`, each `terminal_state=complete` and `workspace_closeout=clean`, each `joined_at` strictly before `admission_started_at`, owners `a017b15a5c6a63115`, `a2301f0dd07826e60`, `a346e10665805bc3d`, `a50df656ed1248454`, `a52e362afba6e674d`, `orchestrator:integration`, the last reaching `af97297a1f95ae64808af292b94da9b596798ac9`, which is this checkout's HEAD; `execution_owner=outcome:a8ac97cad4a92c924`; `verdict_owner=outcome:a8ac97cad4a92c924`, neither an admitted writer; `fallback=none`; `escalation=none`.
- **Routing receipt:** source — the two exact paths above, supplied as arguments, not discovered. Open set re-derived here by `python3 references/finding_guard.py open --root .` → `open findings: 113 / 1135`, exit 0; that listing carries `OP-06` of this source report and none of the other six, so the closed set is exactly six. `python3 references/finding_guard.py check --root . --base HEAD` → `finding guard: ok (1135 findings, 1202 cards, 113 open); 969 artifacts in scope, 969 Git-visible, 0 changed since the base`, exit 0. Route: freshly launched no-history sub-agent outcome measurement; authority `final`; capability independent effect measurement; rung `claude-opus-5`/`xhigh`, at the required tier and never economy. Expected base `af97297a1f95ae64808af292b94da9b596798ac9`; started HEAD the same commit, still HEAD when this report was written; workspace the primary checkout for the readings at HEAD plus one managed detached probe worktree pinned to `d885d8b` for the pre-round half, with no commit, stash, checkout, branch or reset performed against the primary checkout — the only index operation is staging this report by its exact path. Execution owner and verdict owner are both `outcome:a8ac97cad4a92c924`. Fallback: none taken. Escalation: none.
- **Concurrent-pair collisions:** `0 collisions`, `corpus: 31 concurrent pairs`, `shared-file arm: 0 pairs share a declared file`, `subject arm: 3 commits name two or more cards` — Step 6's recipe extracted from `outcome-review/SKILL.md` unmodified (2,633 B) and run from the repository root against the guide named above and the round's range `d885d8b..ef2706b265430c2f8a5d17d7c335ec102e0c2ee3`, exit 0. The shared-file arm is structurally unable to fire over this range; the subject arm reached three candidate commits and matched no concurrent pair. See `## Round-completion reading` for the verbatim output and what each figure does and does not license.
- **Cost vector:** tokens — read from this run's own native record and not estimated, summed over the 94 assistant records carrying a `usage` object at the time this line was written: 188 uncached input, 413,345 cache-creation input, 14,019,502 cache-read input, 12,722 output, 14,445,757 total. Money — `unavailable`, not estimated; this runtime records no pricing in the native record. Wall clock — first record `2026-09-08T02:05:53.598Z`, admission issue instant `2026-09-08T02:05:56.035Z`, report written 2026-09-08 04:14 +0200; about 9 minutes. Coordination — 0 sub-agent launches by this run, 0 delegated runtimes, 0 handoffs, 0 retries, 1 managed probe batch (one owner, six read-only children), 0 permission refusals, 0 Codex sessions started and no read or write anywhere under `~/.codex`. Counts — 4 admission CLI invocations (`launch_preconditions.py --expected-base --admission-collection` exit 0, `round_evidence.py admitted-state` full form exit 0, `protected_runtime_record.py --state` exit 0, `--validate` exit 0); 2 open-set derivations (`open`, `check`); **6 of the source report's 7 `Read how` cells executed verbatim at HEAD**, each exactly once, each exit 0, and the same six executed once more on the pre-round tree; 1 Step 6 reading, run twice — once from the block extracted by the shipped test module's own `READING_BLOCK`, once as the literal heredoc — with byte-identical output; 1 supporting reading of the new modification reader's boundary constant; 6 direct reads of the checkout envelope; 1 managed-probe audit. Prompt/context bytes — the launching brief is 3,023 B; this run's own native record file is 566,266 B at the time of reading.

### Recomputed admission, verbatim tool output

Derived here from the retained collection the brief named, with this run's own native record. No
coordinate was hand-typed and no value was copied from the round's implementation report or its
verification. The brief's claim that `launch_preconditions.py --admission-collection` had returned
exit 0 before this launch was re-measured rather than trusted, and it reproduces.

```text
$ python3 tools/launch_preconditions.py \
    --expected-base af97297a1f95ae64808af292b94da9b596798ac9 \
    --admission-collection <scratchpad>/round17/wave1c/collected3.json --root .
exit=0

$ python3 tools/round_evidence.py admitted-state --root . \
    --collected <scratchpad>/round17/wave1c/collected3.json \
    --runtime claude --native <this run's own native record> \
    --execution-owner outcome:a8ac97cad4a92c924 \
    --verdict-owner outcome:a8ac97cad4a92c924 --output <state>
{"admission_started_at":"2026-09-08T02:05:56.035Z","canonical_cwd":"/Users/botmateusz/workspaces/claude/claude-skills","execution_owner":"outcome:a8ac97cad4a92c924","expected_base":"af97297a1f95ae64808af292b94da9b596798ac9","no_history_run_id":"a8ac97cad4a92c924","verdict_owner":"outcome:a8ac97cad4a92c924","verifier_resolved_effort":"xhigh","verifier_resolved_model":"claude-opus-5","writers":[ ... six rows ... ]}
exit=0

$ python3 tools/protected_runtime_record.py --runtime claude \
    --native <this run's own native record> --state <state> > <record>
exit=0

$ python3 tools/protected_runtime_record.py --validate <record>
exit=0
```

The emitted `direct-protected-admission-v1` record carries `schema` exactly
`direct-protected-admission-v1`, `verifier_resolved_model` `claude-opus-5`, `verifier_resolved_effort`
`xhigh`, `admission_started_at` `2026-09-08T02:05:56.035Z`, and a `direct_launch_receipt` whose
`admitted_writer_owners` is the six-owner set above, whose `expected_base` is this checkout's HEAD,
and whose `execution_owner` and `verdict_owner` are both `outcome:a8ac97cad4a92c924` — neither of
them a writer. Every one of the six `admitted_writer_rows` is `terminal_state` `complete` with
`workspace_closeout` `clean`.

Independently of the tools, the checkout envelope was read directly: `git rev-parse HEAD` and
`git rev-parse HEAD^{tree}` against `git write-tree` agree, and `git diff --cached --name-only`,
`git diff --name-only` and `git ls-files --others --exclude-standard` each printed nothing, before
the readings and again after them.

## Measurable set

Derived in the order `outcome-review` Step 1 fixes: the source report's own finding list, then the
open set, then the closing report's card outcomes, then the guide's own per-card `**Source:**` refs.
Every one of the source report's seven findings appears exactly once, here or in
`## Excluded from measurement`.

| Source finding | Card | Outcome in the closing report |
|---|---|---|
| `docs/audits/operator-findings-20260908-0227-round-17-package.md#OP-01` | `docs/impl-guides/operator-findings-20260908-0227-round-17-package-impl-guide-20260908-0241.md#IMPL-1` | verified |
| `docs/audits/operator-findings-20260908-0227-round-17-package.md#OP-02` | `docs/impl-guides/operator-findings-20260908-0227-round-17-package-impl-guide-20260908-0241.md#IMPL-4` | verified |
| `docs/audits/operator-findings-20260908-0227-round-17-package.md#OP-03` | `docs/impl-guides/operator-findings-20260908-0227-round-17-package-impl-guide-20260908-0241.md#IMPL-2` | verified |
| `docs/audits/operator-findings-20260908-0227-round-17-package.md#OP-04` | `docs/impl-guides/operator-findings-20260908-0227-round-17-package-impl-guide-20260908-0241.md#IMPL-6` | verified |
| `docs/audits/operator-findings-20260908-0227-round-17-package.md#OP-05` | `docs/impl-guides/operator-findings-20260908-0227-round-17-package-impl-guide-20260908-0241.md#IMPL-3` | verified |
| `docs/audits/operator-findings-20260908-0227-round-17-package.md#OP-07` | `docs/impl-guides/operator-findings-20260908-0227-round-17-package-impl-guide-20260908-0241.md#IMPL-9` | verified |

The guide's card numbering is not the finding's — `OP-02` is carded as `IMPL-4`, `OP-03` as `IMPL-2`,
`OP-04` as `IMPL-6` and `OP-05` as `IMPL-3` — so a run that assumed `OP-nn` → `IMPL-nn` would have
measured four wrong findings and produced an entirely plausible-looking report. Two of the guide's
nine cards, `IMPL-5` and `IMPL-7`, are re-cards of round 16's `IV-01` and `IV-02` and carry no
`OP-nn` of this source report at all, which is a second way the naive mapping fails.

## Measurements

Every `Value now` below is what the cell's own bytes returned when executed from the repository root
at `af97297a1f95ae64808af292b94da9b596798ac9`, this run, exit 0 in every case, with
`git status --porcelain` empty immediately after each. No value was taken from the implementation
report, the guide, a card's DoD, or the closing report; where those artifacts also quote a number,
they were not consulted for it.

| Finding | Class | Observable | Value at emission | Value now | Read how |
|---|---|---|---|---|---|
| `docs/audits/operator-findings-20260908-0227-round-17-package.md#OP-01` | achieved | the module-level readers of a card's `#### Reading at guide time` command in `tests/test_falsifiable_card_contract.py` that reject a card whose reading prints a key the card's own steps forbid moving | ``{'subject': 'docs/impl-guides/operator-findings-20260907-2340-round-16-package-impl-guide-20260908-0007.md#IMPL-1', 'readers_exercised': ['control_key_scope_defects', 'dod_bullet_scope_defects'], 'reading_keys': ['admission_terms_read', 'admission_tests', 'functions_read', 'hardcoded_owner_literals', 'launch_gate_exit', 'main_flags', 'subject'], 'flagging_readers': []}`` | ``{'subject': 'docs/impl-guides/operator-findings-20260907-2340-round-16-package-impl-guide-20260908-0007.md#IMPL-1', 'readers_exercised': ['control_key_scope_defects', 'dod_bullet_scope_defects', 'pinned_literal_key_defects'], 'reading_keys': ['admission_terms_read', 'admission_tests', 'functions_read', 'hardcoded_owner_literals', 'launch_gate_exit', 'main_flags', 'subject'], 'flagging_readers': ['pinned_literal_key_defects']}`` | ``python3 -c "import sys,ast,inspect,shlex,pathlib;sys.path.insert(0,'.');import tests.test_falsifiable_card_contract as m;G='docs/impl-guides/operator-findings-20260907-2340-round-16-package-impl-guide-20260908-0007.md';C='IMPL-1';B=dict(m.card_blocks(pathlib.Path(G).read_text(encoding='utf-8')))[C];S=pathlib.Path(m.__file__).read_text(encoding='utf-8');T=ast.parse(S);R=sorted(n.name for n in T.body if isinstance(n,ast.FunctionDef) and n.name!='card_reading_command' and 'card_reading_command' in (ast.get_source_segment(S,n) or ''));K=sorted(k.value for n in ast.walk(ast.parse(m._dash_c_payload(shlex.split(m.card_reading_command(B))))) if isinstance(n,ast.Call) and isinstance(n.func,ast.Name) and n.func.id=='print' for d in n.args if isinstance(d,ast.Dict) for k in d.keys if isinstance(k,ast.Constant));RUN=lambda n:(getattr(m,n)([(C,B)]) if str(list(inspect.signature(getattr(m,n)).parameters.values())[0].annotation).startswith('list') else getattr(m,n)(B));print({'subject':G+'#'+C,'readers_exercised':R,'reading_keys':K,'flagging_readers':sorted(n for n in R if RUN(n))})"`` |
| `docs/audits/operator-findings-20260908-0227-round-17-package.md#OP-02` | achieved | whether the report capture owner `tools/round_close.py` computes actually reaches `tools/lifecycle_gate_dispatch.py`, and whether `impl-verify/SKILL.md`'s pre-launch admission step routes through the executable precondition in `tools/launch_preconditions.py` | ``{'round_close_reader_sees_the_dispatcher_flag': False, 'dispatcher_integration_owner_literals': 1, 'skill_names_the_precondition_tool': False, 'skill_names_the_admission_flag': False, 'functions_read': 22}`` | ``{'round_close_reader_sees_the_dispatcher_flag': True, 'dispatcher_integration_owner_literals': 0, 'skill_names_the_precondition_tool': True, 'skill_names_the_admission_flag': True, 'functions_read': 22}`` | ``python3 -c "import sys,ast,pathlib;sys.path.insert(0,'.');from tools import round_close;d=pathlib.Path('tools/lifecycle_gate_dispatch.py');t=ast.parse(d.read_text(encoding='utf-8'));k=[w for n in ast.walk(t) if isinstance(n,ast.Call) for w in n.keywords if w.arg=='integration_owner'];s=pathlib.Path('impl-verify/SKILL.md').read_text(encoding='utf-8');print({'round_close_reader_sees_the_dispatcher_flag':round_close.dispatcher_forwards_capture_owner(),'dispatcher_integration_owner_literals':sum(1 for w in k if isinstance(w.value,ast.Constant)),'skill_names_the_precondition_tool':'launch_preconditions.py' in s,'skill_names_the_admission_flag':'--admission-collection' in s,'functions_read':sum(1 for n in ast.walk(t) if isinstance(n,ast.FunctionDef))})"`` |
| `docs/audits/operator-findings-20260908-0227-round-17-package.md#OP-03` | achieved | the number of live instruction-derived path readers in `tests/test_runtime_execution_contract.py` and the defects they report on round 16's guide, beside the count of instruction-derivation clauses `impl-guide/SKILL.md` carries and the cards whose `#### What to do` names a tracked repository path their `#### Scope` does not cover | ``{'guide': 'operator-findings-20260907-2340-round-16-package-impl-guide-20260908-0007.md', 'planner': 'impl-guide/SKILL.md', 'cards_read': 10, 'functions_read': ['card_required_new_path_defects', 'card_required_removal_path_defects'], 'defects_those_readers_report': 0, 'planner_instruction_derivation_sentences': 2, 'cards_whose_instruction_names_an_unscoped_tracked_path': 5, 'unscoped_paths_by_card': {'IMPL-1': ['impl-verify/SKILL.md', 'references/runtime-execution.md', 'tools/lifecycle_gate_dispatch.py', 'tools/round_evidence.py'], 'IMPL-3': ['tests/gate_scope.py'], 'IMPL-4': ['tests/test_report_content_contract.py'], 'IMPL-6': ['tools/lifecycle_gate_dispatch.py'], 'IMPL-9': ['tools/worker_terminal_record.py']}}`` | ``{'guide': 'operator-findings-20260907-2340-round-16-package-impl-guide-20260908-0007.md', 'planner': 'impl-guide/SKILL.md', 'cards_read': 10, 'functions_read': ['card_required_modification_path_defects', 'card_required_new_path_defects', 'card_required_removal_path_defects'], 'defects_those_readers_report': 10, 'planner_instruction_derivation_sentences': 3, 'cards_whose_instruction_names_an_unscoped_tracked_path': 5, 'unscoped_paths_by_card': {'IMPL-1': ['impl-verify/SKILL.md', 'references/runtime-execution.md', 'tools/lifecycle_gate_dispatch.py', 'tools/round_evidence.py'], 'IMPL-3': ['tests/gate_scope.py'], 'IMPL-4': ['tests/test_report_content_contract.py'], 'IMPL-6': ['tools/lifecycle_gate_dispatch.py'], 'IMPL-9': ['tools/worker_terminal_record.py']}}`` | ``python3 -c "import sys; sys.path.insert(0,'.'); import re, pathlib, subprocess; import tests.test_runtime_execution_contract as R; guide, planner = sys.argv[1], sys.argv[2]; tracked = set(subprocess.run(['git','ls-files'],capture_output=True,text=True,check=True).stdout.split()); txt = pathlib.Path(guide).read_text(encoding='utf-8'); blocks = list(R.implementation_card_blocks(txt)); readers = sorted(n for n in dir(R) if n.startswith('card_required_') and n.endswith('_path_defects')); reported = sum(len(getattr(R, n)(txt)) for n in readers); prose = ' '.join(pathlib.Path(planner).read_text(encoding='utf-8').split()); sents = [s for s in re.split(r'(?<=[.]) ', prose) if 'derived' in s and 'instruction' in s]; U = {i: sorted({p for p in [r.split('::')[0].split(':')[0].strip() for r in R._backtick_paths(R.card_subsection(b, 'What to do'))] if R.REPOSITORY_PATH.match(p) and p in tracked and not R._path_covered(p, set(R._backtick_paths(R.card_subsection(b, 'Scope'))))}) for i, b in blocks if R._backtick_paths(R.card_subsection(b, 'Scope'))}; U = {k: v for k, v in U.items() if v}; print({'guide': guide.rsplit('/', 1)[-1], 'planner': planner, 'cards_read': len(blocks), 'functions_read': readers, 'defects_those_readers_report': reported, 'planner_instruction_derivation_sentences': len(sents), 'cards_whose_instruction_names_an_unscoped_tracked_path': len(U), 'unscoped_paths_by_card': U})" docs/impl-guides/operator-findings-20260907-2340-round-16-package-impl-guide-20260908-0007.md impl-guide/SKILL.md`` |
| `docs/audits/operator-findings-20260908-0227-round-17-package.md#OP-04` | achieved | whether the shipped Step 6 block's own output carries any figure about the corpus it searched, and whether the committed round-12 regression class's asserted string constant is byte-equal to that whole output | ``{'blocks_found': 1, 'step6_stdout': '0 collisions', 'stdout_lines': 1, 'printed_names': ['commit', 'first', 'hits', 'len', 'second'], 'pinned_constants': ['0 collisions'], 'pinned_equals_stdout': True, 'chars_read': 58150}`` | ``{'blocks_found': 1, 'step6_stdout': '0 collisions\ncorpus: 910 concurrent pairs\nshared-file arm: 0 pairs share a declared file\nsubject arm: 10 commits name two or more cards', 'stdout_lines': 4, 'printed_names': ['commit', 'first', 'hits', 'len', 'multi_card_commits', 'pairs', 'second', 'shared_file_pairs'], 'pinned_constants': ['0 collisions'], 'pinned_equals_stdout': False, 'chars_read': 65239}`` | ``python3 -c "import sys,ast,pathlib; sys.path.insert(0,'.'); import tests.test_outcome_review_achieved_contract as m; text=pathlib.Path('outcome-review/SKILL.md').read_text(encoding='utf-8'); tt=pathlib.Path('tests/test_outcome_review_achieved_contract.py').read_text(encoding='utf-8'); b=m.READING_BLOCK.search(text); src=b.group(1) if b else ''; out=m.run_reading_block(src, m.RoundTwelveOwnRangeRegressionTests.ROUND_12_GUIDE, m.RoundTwelveOwnRangeRegressionTests.ROUND_12_RANGE, cwd=m.ROOT).stdout.strip() if b else ''; printed=sorted({n.id for c in ast.walk(ast.parse(src)) if isinstance(c, ast.Call) and getattr(c.func, 'id', '')=='print' for arg in c.args for n in ast.walk(arg) if isinstance(n, ast.Name)}) if b else []; pinned=sorted({a.value for node in ast.walk(ast.parse(tt)) if isinstance(node, ast.ClassDef) and node.name=='RoundTwelveOwnRangeRegressionTests' for c in ast.walk(node) if isinstance(c, ast.Call) and isinstance(c.func, ast.Attribute) and c.func.attr=='assertEqual' for a in c.args if isinstance(a, ast.Constant) and isinstance(a.value, str)}); print({'blocks_found': 1 if b else 0, 'step6_stdout': out, 'stdout_lines': len(out.splitlines()), 'printed_names': printed, 'pinned_constants': pinned, 'pinned_equals_stdout': bool(out) and pinned==[out], 'chars_read': len(text)+len(tt)})"`` |
| `docs/audits/operator-findings-20260908-0227-round-17-package.md#OP-05` | achieved | whether a round's collection records the `--integration-path` declaration that widened the boundary its own ownership result was measured against | ``{'reader': 'tools.round_evidence.generate_round', 'functions_read': ['plan_ownership', 'integration_boundary', 'generate_round'], 'substituted_input': '--integration-path declaration', 'input_is_load_bearing_in_this_run': True, 'collection_changes_when_the_input_is_supplied': False, 'collection_top_level_keys': ['manifest', 'receipts', 'terminal_records', 'writers'], 'round_16_retained_collection_keys': ['manifest', 'receipts', 'terminal_records', 'writers']}`` | ``{'reader': 'tools.round_evidence.generate_round', 'functions_read': ['plan_ownership', 'integration_boundary', 'generate_round'], 'substituted_input': '--integration-path declaration', 'input_is_load_bearing_in_this_run': True, 'collection_changes_when_the_input_is_supplied': True, 'collection_top_level_keys': ['integration_declaration', 'manifest', 'receipts', 'terminal_records', 'writers'], 'round_16_retained_collection_keys': ['manifest', 'receipts', 'terminal_records', 'writers']}`` | ``python3 -c "import sys;sys.path.insert(0,'.');import json;import tests.test_round_evidence as T;from tools import round_evidence as R;t=T.RoundEvidenceTests('test_an_integration_capture_inside_the_admitted_union_still_passes');t.setUp();plan,snaps,produced,admitted=t.two_commit_fixture();D='ops/declared-only.txt';own=R.plan_ownership(plan,1);wide=R.generate_round(t.root,plan,1,snaps,admitted,None,None,[D]);plain=R.generate_round(t.root,plan,1,snaps,admitted);retained=json.load(open('docs/cycle-state/evidence/round-16/collected2.json'));print({'reader':'tools.round_evidence.generate_round','functions_read':['plan_ownership','integration_boundary','generate_round'],'substituted_input':'--integration-path declaration','input_is_load_bearing_in_this_run':D in R.integration_boundary(own,[D]),'collection_changes_when_the_input_is_supplied':R.canonical_json(wide)!=R.canonical_json(plain),'collection_top_level_keys':sorted(wide),'round_16_retained_collection_keys':sorted(retained)})"`` |
| `docs/audits/operator-findings-20260908-0227-round-17-package.md#OP-07` | achieved | the lifecycle role that `references/finding_guard.py` derives for each round record `tests/test_codex_wave.py` commits into a lifecycle directory | ``{'module': 'tests/test_codex_wave.py', 'write_text_constants_read': 11, 'committed_records': [('docs/impl-guides/report.md', '# round record\n'), ('docs/impl-guides/report.md', '# round record\n')], 'derived_roles': ['unknown'], 'derived_reasons': ['unsupported lifecycle shape selects the full safe superset'], 'real_record_role': 'implementation'}`` | the value contains bar characters and cannot sit in a table cell — recorded verbatim in `### OP-07's value now, verbatim` immediately below this table | ``python3 -c "import ast,importlib.util,pathlib,sys;s=importlib.util.spec_from_file_location('fg','references/finding_guard.py');g=importlib.util.module_from_spec(s);sys.modules['fg']=g;s.loader.exec_module(g);r='docs/impl-guides/code-review-report-v10-impl-guide-20260803-1000-impl-report-20260803-1021.md';p=pathlib.Path('tests/test_codex_wave.py');t=ast.parse(p.read_bytes().decode());W=sorted((n.lineno,n.args[0].value) for n in ast.walk(t) if isinstance(n,ast.Call) and isinstance(n.func,ast.Attribute) and n.func.attr=='write_text' and n.args and isinstance(n.args[0],ast.Constant) and isinstance(n.args[0].value,str));P=sorted({(n.lineno,a.value) for n in ast.walk(t) if isinstance(n,ast.Call) and isinstance(n.func,ast.Name) and n.func.id=='git' for a in n.args if isinstance(a,ast.Constant) and isinstance(a.value,str) and a.value.startswith(('docs/audits/','docs/cycle-state/','docs/impl-guides/'))});R=[(q,[c for l,c in W if l<k][-1]) for k,q in P if [c for l,c in W if l<k]];print({'module':str(p),'write_text_constants_read':len(W),'committed_records':R,'derived_roles':sorted({str(g._classify_lifecycle(q,c)[0]) for q,c in R}),'derived_reasons':sorted({g._classify_lifecycle(q,c)[2] for q,c in R}),'real_record_role':str(g._classify_lifecycle(r,pathlib.Path(r).read_text(encoding='utf-8'))[0])})"`` |

### OP-07's value now, verbatim

The only reading of the six whose output carries bar characters — the fixture record body is
itself a Markdown table now, which is exactly what `IMPL-9` changed. Recorded here unaltered
rather than escaped inside a table cell:

```text
{'module': 'tests/test_codex_wave.py', 'write_text_constants_read': 11, 'committed_records': [('docs/impl-guides/report-impl-report-20260802-2330.md', '# Implementation Report — wave fixture\n\n## Card results\n| Card | Outcome | Evidence |\n|---|---|---|\n| `docs/impl-guides/guide.md#IMPL-1` | implemented | commit |\n| `docs/impl-guides/guide.md#IMPL-2` | implemented | commit |\n\n## Handoff\n- Source: `docs/impl-guides/guide.md`\n- Scope: `docs/impl-guides/guide.md#{IMPL-1,IMPL-2}`\n- State: `implemented`\n- Evidence: `abc123`\n- Next: `none`\n'), ('docs/impl-guides/report-impl-report-20260802-2330.md', '# Implementation Report — wave fixture\n\n## Card results\n| Card | Outcome | Evidence |\n|---|---|---|\n| `docs/impl-guides/guide.md#IMPL-1` | implemented | commit |\n| `docs/impl-guides/guide.md#IMPL-2` | implemented | commit |\n\n## Handoff\n- Source: `docs/impl-guides/guide.md`\n- Scope: `docs/impl-guides/guide.md#{IMPL-1,IMPL-2}`\n- State: `implemented`\n- Evidence: `abc123`\n- Next: `none`\n')], 'derived_roles': ['implementation'], 'derived_reasons': ['Card results shape in staged blob'], 'real_record_role': 'implementation'}
```

Its `Value at emission`, for the same comparison, is `{'module': 'tests/test_codex_wave.py', 'write_text_constants_read': 11, 'committed_records': [('docs/impl-guides/report.md', '# round record\n'), ('docs/impl-guides/report.md', '# round record\n')], 'derived_roles': ['unknown'], 'derived_reasons': ['unsupported lifecycle shape selects the full safe superset'], 'real_record_role': 'implementation'}`, which carries no bar and stays in the table.

All six moved in the direction their own row predicted, so all six are `achieved` and none emits an
`EFF-nn` row.

### The forward half — can each reading still fail now that its card is done

This round's whole subject is a reading that cannot fail once the card is done: round 16 paid three
`partial` cards for exactly that, and `OP-01` is the finding that names the class. A run that
measured this round's own effects without applying the test to itself would be the weakest possible
report on it, so each of the six was put to both halves, by measurement rather than by argument.

The backward half is the difference between `Value at emission` and `Value now` above. The forward
half is the same command executed against the tree the repair is absent from — commit `d885d8b`, the
round's own base, which differs from the source report's emission commit `bec1bc8` only by this
round's source report, guide and specification, none of which any of the six readings opens. It was
run in one lazily created detached managed probe worktree pinned to that full SHA
(`references/scratch_workspace.py`, owner `verifier:a8ac97cad4a92c924`, limits
`max_live_owners=2`, `max_managed_bytes=2000000000`, `min_free_bytes=2000000000`, free space
11.5 GB at admission), one owner, six read-only children, every child exit 0. The primary checkout
was not touched: HEAD and `git status --porcelain` are identical before and after, and
`python3 references/scratch_workspace.py audit --repo . --assert-clean --json` afterwards reports
`"rows": []`, `"violations": []`, `"managed_path_count": 0`, `"logical_bytes": 0`, exit 0.

| Finding | Moves at this commit | Returns to the emission value when the repair is absent | Verdict on the row itself | Value on the pre-round tree `d885d8b` |
|---|---|---|---|---|
| `docs/audits/operator-findings-20260908-0227-round-17-package.md#OP-01` | yes — the value now differs from the recorded emission value | yes — the same command on the pre-round tree `d885d8b` returns a string byte-identical to `Value at emission` | admissible; the reading can still fail once the card is done | ``{'subject': 'docs/impl-guides/operator-findings-20260907-2340-round-16-package-impl-guide-20260908-0007.md#IMPL-1', 'readers_exercised': ['control_key_scope_defects', 'dod_bullet_scope_defects'], 'reading_keys': ['admission_terms_read', 'admission_tests', 'functions_read', 'hardcoded_owner_literals', 'launch_gate_exit', 'main_flags', 'subject'], 'flagging_readers': []}`` |
| `docs/audits/operator-findings-20260908-0227-round-17-package.md#OP-02` | yes — the value now differs from the recorded emission value | yes — the same command on the pre-round tree `d885d8b` returns a string byte-identical to `Value at emission` | admissible; the reading can still fail once the card is done | ``{'round_close_reader_sees_the_dispatcher_flag': False, 'dispatcher_integration_owner_literals': 1, 'skill_names_the_precondition_tool': False, 'skill_names_the_admission_flag': False, 'functions_read': 22}`` |
| `docs/audits/operator-findings-20260908-0227-round-17-package.md#OP-03` | yes — the value now differs from the recorded emission value | yes — the same command on the pre-round tree `d885d8b` returns a string byte-identical to `Value at emission` | admissible; the reading can still fail once the card is done | ``{'guide': 'operator-findings-20260907-2340-round-16-package-impl-guide-20260908-0007.md', 'planner': 'impl-guide/SKILL.md', 'cards_read': 10, 'functions_read': ['card_required_new_path_defects', 'card_required_removal_path_defects'], 'defects_those_readers_report': 0, 'planner_instruction_derivation_sentences': 2, 'cards_whose_instruction_names_an_unscoped_tracked_path': 5, 'unscoped_paths_by_card': {'IMPL-1': ['impl-verify/SKILL.md', 'references/runtime-execution.md', 'tools/lifecycle_gate_dispatch.py', 'tools/round_evidence.py'], 'IMPL-3': ['tests/gate_scope.py'], 'IMPL-4': ['tests/test_report_content_contract.py'], 'IMPL-6': ['tools/lifecycle_gate_dispatch.py'], 'IMPL-9': ['tools/worker_terminal_record.py']}}`` |
| `docs/audits/operator-findings-20260908-0227-round-17-package.md#OP-04` | yes — the value now differs from the recorded emission value | yes — the same command on the pre-round tree `d885d8b` returns a string byte-identical to `Value at emission` | admissible; the reading can still fail once the card is done | ``{'blocks_found': 1, 'step6_stdout': '0 collisions', 'stdout_lines': 1, 'printed_names': ['commit', 'first', 'hits', 'len', 'second'], 'pinned_constants': ['0 collisions'], 'pinned_equals_stdout': True, 'chars_read': 58150}`` |
| `docs/audits/operator-findings-20260908-0227-round-17-package.md#OP-05` | yes — the value now differs from the recorded emission value | yes — the same command on the pre-round tree `d885d8b` returns a string byte-identical to `Value at emission` | admissible; the reading can still fail once the card is done | ``{'reader': 'tools.round_evidence.generate_round', 'functions_read': ['plan_ownership', 'integration_boundary', 'generate_round'], 'substituted_input': '--integration-path declaration', 'input_is_load_bearing_in_this_run': True, 'collection_changes_when_the_input_is_supplied': False, 'collection_top_level_keys': ['manifest', 'receipts', 'terminal_records', 'writers'], 'round_16_retained_collection_keys': ['manifest', 'receipts', 'terminal_records', 'writers']}`` |
| `docs/audits/operator-findings-20260908-0227-round-17-package.md#OP-07` | yes — the value now differs from the recorded emission value | yes — the same command on the pre-round tree `d885d8b` returns a string byte-identical to `Value at emission` | admissible; the reading can still fail once the card is done | ``{'module': 'tests/test_codex_wave.py', 'write_text_constants_read': 11, 'committed_records': [('docs/impl-guides/report.md', '# round record\n'), ('docs/impl-guides/report.md', '# round record\n')], 'derived_roles': ['unknown'], 'derived_reasons': ['unsupported lifecycle shape selects the full safe superset'], 'real_record_role': 'implementation'}`` |

The comparison is byte equality on the whole stdout string, not an eyeballed resemblance: for all six,
`value_now == value_at_emission` is `False` and `value_at_d885d8b == value_at_emission` is `True`.
So none of this round's own seven findings repeated the round-16 shape it was written to name. That
is a measurement about this round's `## Expected effects` cells and nothing more — it says the cells
discriminate, not that the repairs are complete.

### Supporting readings, which are not any finding's value

**`OP-03`'s new reader can see the round-17 guide's own breach, but the sweep that would report it
cannot reach it.** Read now, separately from the finding's own cell:
``{'boundary_constant': 'd885d8bdbadc1199c42ee02b3a02fdeaf8198c26', 'round17_guide_adding_commit': 'd885d8bdbadc1199c42ee02b3a02fdeaf8198c26', 'defects_on_round17_guide': ['card IMPL-8 must change `start-impl/SKILL.md`, but its `#### Scope` omits it', 'card IMPL-8 must change `start-impl/SKILL.md`, but its agent line omits it']}``. The
reader called directly on the round-17 guide returns two defects; its prospective boundary constant
`GUIDE_SCOPE_MODIFICATION_RULE_BOUNDARY_COMMIT` is byte-equal to that guide's own adding commit, so a
boundary-respecting sweep excludes the one guide that carries the breach. This is **not** a new
finding here and emits no `EFF-nn` row: the closing report already emitted it as
`docs/impl-guides/operator-findings-20260908-0227-round-17-package-impl-guide-20260908-0241-verify-report-20260908-0355.md#IV-01`, `finding_guard.py open` lists it, and a second identity for work the graph is
already carrying is exactly what this skill must not create. It is recorded because `OP-03`'s own
observable moved while this stayed true, and a later reader should not have to rediscover that the
two facts are compatible.

**Two sub-keys inside moved readings could not move, and correctly did not.** `OP-03`'s
`cards_whose_instruction_names_an_unscoped_tracked_path` reads 5 and `unscoped_paths_by_card` is
unchanged, because its subject is round 16's committed guide and a committed lifecycle artifact is
immutable. `OP-05`'s `round_16_retained_collection_keys` still reads the four pre-repair keys for the
same reason — the round-16 collection is a retained artifact of a finished round. In both rows the
keys that carry the repair (`functions_read`, `defects_those_readers_report`,
`planner_instruction_derivation_sentences`; `collection_changes_when_the_input_is_supplied`,
`collection_top_level_keys`) are the ones that moved, so neither row is a settled historical baseline
and neither needs the mutable-locus treatment.

## Excluded from measurement

| Finding | Reason | Evidence |
|---|---|---|
| `docs/audits/operator-findings-20260908-0227-round-17-package.md#OP-06` | still open — the closing report marks its card `partial`, which is not a closure | `python3 references/finding_guard.py open --root .` lists it `verification open / medium`, evidence `…verify-report-20260908-0355.md:partial`; the closing report's `IMPL-8` row reads `partial`, DoD 3 of 5, its stated cause being that a scope the guide typed by hand granted two of the six paths `OP-06`'s own `Files` cell names |

One exclusion, six measurements, seven findings in the source report: the counts reconcile exactly
and no finding is in neither list. `OP-06` is excluded under `outcome-review`'s own rule that a card
marked `partial` is not a closure and the work already travels forward at the lifecycle level — not
because its reading is uninteresting. Its reading was therefore **not** run, at HEAD or on the
pre-round tree: measuring an open finding is out of scope, and a value recorded here would read as a
closure measurement of something nobody closed.

## Findings

| ID | Class | Severity | Closed finding | Card | Problem | Recommendation |
|----|-------|----------|----------------|------|---------|----------------|

Empty because nothing needs repair, which is `outcome-review`'s `### Nothing needs repair` branch and
not its deferral branch. The measurable set was non-empty — seven findings in the source report, six
of them closed and all six measured — and every one classified `achieved`: each expected effect's
observable moved in the direction its own row predicted, read now, by the cell's own bytes, and each
returns to its emission value on the tree the repair is absent from. `achieved` is the one class with
nothing to carry forward, so `Scope` is `none` and `Next` is `none`. The report is saved anyway:
`## Measurements` is where this toolkit records success as a reading rather than as conformance.

## Expected effects

| Finding | Observable | Read how | Value at emission |
|---|---|---|---|

Empty because this report emits no `EFF-nn` row, so it owes no expected effect.

## Round-completion reading

Step 6, run from the repository root against `docs/impl-guides/operator-findings-20260908-0227-round-17-package-impl-guide-20260908-0241.md` and the round's range
`d885d8b..ef2706b265430c2f8a5d17d7c335ec102e0c2ee3`. The block was taken from `outcome-review/SKILL.md`
two ways — extracted by the shipped test module's own `READING_BLOCK` regular expression, and typed
back as the literal heredoc the skill publishes — and both runs produced byte-identical output, so the
figures below are not an artefact of how the block was obtained. Output verbatim:

```text
  0 collisions
  corpus: 31 concurrent pairs
  shared-file arm: 0 pairs share a declared file
  subject arm: 3 commits name two or more cards
```

The three corpus figures are `IMPL-6`'s own addition this round, and this is the first outcome review
that gets them from the recipe instead of having to derive them in prose. Read them exactly:

- `corpus: 31 concurrent pairs` — the reading had a real corpus. The plan's per-wave agent card tags
  were found and parsed; this is a measurement, not the `unmeasurable` string.
- `shared-file arm: 0 pairs share a declared file` — **this arm was structurally unable to fire.** No
  two cards that ran in different agents of the same wave declare a file in common, so no repair
  commit touching a shared file could ever have been detected over this range. `0 collisions` carries
  no information from this arm.
- `subject arm: 3 commits name two or more cards` — this arm could fire and did not. Three commits in
  the range name more than one `IMPL-nn` in their subject, and none of those pairs is a concurrent
  pair: the round's five workstream commits each carry one agent's own cards in sequence, which the
  rule explicitly excludes.

So `0 collisions` here is one arm silent by construction and one arm reaching three candidate commits
and matching none. It is evidence that no *subject-named* concurrent pair was repaired together, and
it is not evidence that this round's packing was checked and found sound. That distinction is the
whole point of the figures, and saying it out loud is what the shipped rule requires of a run where
an arm cannot fire.

## Legacy historical-only EFF proposal

`finding_guard.py open --root .` still exposes two historical-only EFFs emitted before the
mutable-locus rule. This block is proposal-only: it creates no lifecycle state, closes nothing,
stays out of Handoff Scope, and infers no operator consent.

| Finding | Proposed action | Prospective guard | Independently verified by | Revisit when |
|---|---|---|---|---|
| `docs/audits/outcome-review-latest-changes-review-20260807-1305-20260807-1728.md#EFF-01` | operator may reject after explicit confirmation | `docs/impl-guides/operator-findings-20260807-1423-design-prototype-comment-controls-impl-guide-20260807-1423.md#IMPL-03` | `docs/impl-guides/operator-findings-20260807-1423-design-prototype-comment-controls-impl-guide-20260807-1423-verify-report-20260807-1643.md#IMPL-03` | the verified direct-change contract no longer rejects a fresh source finding whose `Read how` is manual-only |
| `docs/audits/outcome-review-latest-changes-review-20260807-1305-20260807-1728.md#EFF-02` | operator may reject after explicit confirmation | `docs/impl-guides/operator-findings-20260807-1423-design-prototype-comment-controls-impl-guide-20260807-1423.md#IMPL-03` | `docs/impl-guides/operator-findings-20260807-1423-design-prototype-comment-controls-impl-guide-20260807-1423-verify-report-20260807-1643.md#IMPL-03` | the verified direct-change contract no longer rejects non-English repository-facing prose in a fresh source report |

Both refs remain open until an operator confirms in conversation and a later session writes its own
timestamped decision report.

## Next step

`none` — this report emits no `EFF-nn` row, so there is nothing for `/impl-guide` to plan from it.
The round's remaining open work is already carried by `docs/audits/operator-findings-20260908-0227-round-17-package.md#OP-06` and by
`docs/impl-guides/operator-findings-20260908-0227-round-17-package-impl-guide-20260908-0241-verify-report-20260908-0355.md#IV-01`, both listed by `finding_guard.py open` and neither of them this report's to close.

## Handoff
- Source: `docs/audits/operator-findings-20260908-0227-round-17-package.md`, `docs/impl-guides/operator-findings-20260908-0227-round-17-package-impl-guide-20260908-0241-verify-report-20260908-0355.md`
- Scope: `none`
- State: `reviewed`
- Evidence: `af97297a1f95ae64808af292b94da9b596798ac9`; six `Read how` cells executed verbatim from the repository root at that commit, each exit 0, and the same six re-executed on the pre-round tree `d885d8b` in one managed detached probe worktree, each exit 0; `python3 references/finding_guard.py open --root .` → `open findings: 113 / 1135`; `python3 references/finding_guard.py check --root . --base HEAD` → `finding guard: ok (1135 findings, 1202 cards, 113 open); 969 artifacts in scope, 969 Git-visible, 0 changed since the base`; Step 6 over `d885d8b..ef2706b265430c2f8a5d17d7c335ec102e0c2ee3` → `0 collisions` with `corpus: 31 concurrent pairs`, `shared-file arm: 0`, `subject arm: 3`; protected admission recomputed by `launch_preconditions.py`, `round_evidence.py admitted-state`, `protected_runtime_record.py --state` and `--validate`, all exit 0; `scratch_workspace.py audit --repo . --assert-clean --json` clean afterwards
- Next: `none`
