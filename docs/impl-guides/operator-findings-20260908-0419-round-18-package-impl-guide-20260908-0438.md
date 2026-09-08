*plumbrule v14.0.0*

# Implementation guide — the round-18 package: the last four rows of this session, and a half-built guard finished

**Toolkit version:** 14.0.0
**Source:** `docs/audits/operator-findings-20260908-0419-round-18-package.md`
**Source:** `docs/impl-guides/operator-findings-20260908-0227-round-17-package-impl-guide-20260908-0241-verify-report-20260908-0355.md`
**Source:** `docs/audits/operator-findings-20260908-0227-round-17-package.md`
**Generated:** 2026-09-08 04:38:00 CEST
**Severity filter:** medium
**Start profile:** default
**Goal doc:** `docs/impl-guides/operator-findings-20260904-2115-session-close-impl-guide-20260904-2155-goal.md`
**First guide:** `docs/impl-guides/operator-findings-20260904-2115-session-close-impl-guide-20260904-2155.md`
**Parent cycle:** `docs/impl-guides/review-cycle-delivery-20260904-2130.md`
**Target:** /Users/botmateusz/workspaces/claude/claude-skills
**Base commit:** `cfca5ab`

## Why this guide

Rounds 16 and 17 closed nineteen of this session's twenty-three recorded failures. Four rows remain, all of them round 17's own. 6 cards, 3 agents, one wave. Four cards close those four rows; two re-card round 17's residue — its `OP-06`, whose scope was typed by hand as two paths beside a recommendation naming six, and the `IV-01` its verification emitted about that. **`IMPL-1` and `IMPL-3` are in one agent by the fourth wave relation**: `IMPL-1` edits the card template in `impl-guide/SKILL.md`, which has 19 bytes of headroom against the payload target that is `IMPL-3`'s own subject. Every reading below was executed at `cfca5ab` and re-executed independently by the orchestrator. Wave agents run only the modules their cards name (`D-17`); the whole tree runs once, at the result commit.

## Triage notes (Step 1)

All 6 refs clear the `medium` filter or are round 17's own rows. No rejection, `landed` or `discharged` row is proposed. The two re-cards are not record-only: `R17-OP-06` ships with the six-path scope its own recommendation named and is expected to cover a branch that is live and untested. Three of the four new findings are the same shape — a guard that exists, works, and was never pointed at the case in front of it — so none of them adds a mechanism; each aims an existing one.

### Recurrence (Step 1.7) — attempted cycles per subject, from the lineage

- **`docs/audits/operator-findings-20260908-0419-round-18-package.md#OP-01`** — IMPL-1: first carding of this subject. **attempted = 0**.
- **`docs/audits/operator-findings-20260908-0419-round-18-package.md#OP-02`** — IMPL-2: first carding of this subject. **attempted = 0**.
- **`docs/audits/operator-findings-20260908-0419-round-18-package.md#OP-04`** — IMPL-3: first carding of this subject. **attempted = 0**.
- **`docs/audits/operator-findings-20260908-0227-round-17-package.md#OP-06`** — IMPL-4: carded and delivered once already; that round's verification could not be admitted, so the subject has never been measured by a verifier. **attempted = 1**, and this carding is record-only: it re-reads rather than re-implements.
- **`docs/impl-guides/operator-findings-20260908-0227-round-17-package-impl-guide-20260908-0241-verify-report-20260908-0355.md#IV-01`** — IMPL-5: carded and delivered once already; that round's verification could not be admitted, so the subject has never been measured by a verifier. **attempted = 1**, and this carding is record-only: it re-reads rather than re-implements.
- **`docs/audits/operator-findings-20260908-0419-round-18-package.md#OP-03`** — IMPL-6: first carding of this subject. **attempted = 0**.

### Tier (D-15)

Standard by default. Workstream A runs `high`: it carries `IMPL-1`, `IMPL-2` and `IMPL-3` together, which change what a Definition of Done may be conditioned on, what a card's scope must derive from, and the payload bound one of them has to land inside — three rules about what the planner will accept, on a mandatory-path file with 19 bytes of room. Workstreams B and C are `standard`: one covers a live branch and states its rule, the other makes a test module exercise both sides of its subject's condition.

### Paperwork spinning (Step 1.8)

Derived. Two subjects are second cardings: round 17's `OP-06` and the `IV` its verification raised about the same scope. What changed is that the scope is now the one its own recommendation named, which is the whole reason the first carding could not finish. The other four are first cardings of rows round 17 recorded about itself.

### Hazards for the writers

1. **Your card's reading must be able to fail after you are done.** Re-run it at the end and confirm it returns a value different from its recorded one; if it does not, say so plainly rather than adjusting the repair to suit the cell. Round 17's outcome review measured this on two trees for all six of its cells and this round is held to the same standard.
1a. **`impl-guide/SKILL.md` has 19 bytes of headroom against its payload target.** `IMPL-3` is that target's own card and sits in your agent for that reason. Sequence it so the bound is correct before `IMPL-1` grows the file, and run `python3 tools/skill_payload_budget.py` after every edit to that file rather than at the end.
2. **Mandatory-path files.** `review-cycle/SKILL.md`, `impl-guide/SKILL.md`, `references/runtime-execution.md` and `references/review-lifecycle.md` are on the mandatory path; the context-budget re-record is the integration writer's step. Add sentences, never paragraphs, and run `python3 tools/skill_payload_budget.py` if you touched any `*/SKILL.md`.
3. **The `proceed` anchor tuple** in `tests/test_runtime_execution_contract.py` moves with any addition to `references/runtime-execution.md` before its anchor line; the agent that edits both re-derives it once, after its edits.
4. **Table cells.** No raw bar inside a Markdown table cell; alternations are tuples in code and words in prose.
5. **Targeted tests only.** Run the modules the card names and the modules the change reaches; never the whole suite. Modules above 200 s on this host (`tests.test_report_content_contract`, `tests.test_finding_guard`, `tests.test_runtime_execution_contract`, `tests.test_falsifiable_card_contract`, `tests.test_skill_behaviour`) go to the background with one blocking wait on a completion marker.
6. **A restarted agent** reads its worktree (`git status --short`, its own worker report) before it works.
7. **Never edit a committed report or guide.** Every `docs/audits/**` and `docs/impl-guides/**` artifact is immutable; a defect inside one is discharged by name in a reader, never by a rewrite.

---

### IMPL-1: Every card the toolkit plans carries a Definition-of-Done bullet this repository forbids satisfying, and no reader anywhere notices — so a card's DoD 

**Source:** docs/audits/operator-findings-20260908-0419-round-18-package.md#OP-01
**Severity/Priority:** critical
**Workstream:** A — SKILL.md, test_falsifiable_card_contract.py, test_runtime_execution_contract.py
**Wave:** 1
**Reasoning tier:** high
**Gate reader:** `tests/test_falsifiable_card_contract.py`
**Test baseline:** `Ran 3224 tests in 253.6s across 56 modules (0 failed)`, `python3 tools/concurrent_test_run.py`, measured at `ef2706b265430c2f8a5d17d7c335ec102e0c2ee3`

#### Context

**Every card the toolkit plans carries a Definition-of-Done bullet this repository forbids satisfying, and no reader anywhere notices — so a card's DoD score cannot separate work that fell short from work that could not be scored.** The card template's last `#### Definition of Done` bullet is `- [ ] Linting / CI passes`, read structurally through the module's own `template_block('impl-guide','card')`, `section_of_block` and `joined_bullets`: 4 template bullets, the first a placeholder that expands, hence 5 on every rendered card. Its CI half is unsatisfiable here — `CLAUDE.md` records every `tests.yml` run concluding `failure` in the same second it starts with `jobs.total_count: 0`, and `D-39` closed the diagnosis with the operator's own answer that Actions billing is unconfigured. The bullet has already reached 488 occurrences across 36 committed artifacts, 19 of them guides. Round 17 measured the cost exactly: nine cards, the implementation report scoring 37/45 and the verification report re-scoring the same nine cards at 35/45, the two disagreeing only on `IMPL-9` (5/5 against 4/5) over precisely this bullet; of the ten missing points nine are impossible by construction and exactly one (`IMPL-8`, `New tests cover the change`) is substantive. A denominator counting a forbidden bullet makes those two indistinguishable, and 45/45 would have said the same thing about a perfect round. The module that should catch it does not: 8 single-argument `*_defect(s)` readers in `tests/test_falsifiable_card_contract.py` run over a card DoD, and appending `- [ ] Linting / CI passes` changes **none** of their outputs, while appending the host-timing bullet `- [ ] The whole-tree suite completes in under 300 s` changes exactly one, `wall_clock_dod_defects`. The toolkit already refuses a DoD bullet that turns on host state and does not refuse one that turns on CI state — the same defect class, half-guarded. Repair shape: the template's fifth bullet names the local gate block this repository actually runs, and a sibling of `wall_clock_dod_defects` refuses a DoD bullet conditioned on a gate that has never executed a job. Recorded in this cycle's failure register as `F-85`, observed while round 17 ran; the row stays the observation and this finding is the durable repair.

#### Reading at guide time

`python3 -c "import sys,inspect;sys.path.insert(0,'.');exec('def safe(f,s):\n try:\n  return str(f(s))\n except Exception:\n  return None\n');from tests import test_falsifiable_card_contract as m;base='#### Definition of Done\n- [ ] Specific, verifiable criterion\n- [ ] Existing tests pass\n- [ ] New tests cover the change';bullet='- [ ] Linting / CI passes';R=[(n,f) for n,f in sorted(vars(m).items()) if inspect.isfunction(f) and f.__module__==m.__name__ and n.endswith(('defect','defects')) and len([p for p in inspect.signature(f).parameters.values() if p.default is inspect.Parameter.empty and p.kind in (p.POSITIONAL_ONLY,p.POSITIONAL_OR_KEYWORD)])==1];O=[(n,safe(f,base),safe(f,base+chr(10)+bullet)) for n,f in R];B=[m.normalized(x) for x in m.joined_bullets(m.section_of_block(m.template_block('impl-guide','card'),'#### Definition of Done'))];print({'template_last_dod_bullet':B[-1],'template_dod_bullet_count':len(B),'appended_bullet':bullet,'readers_exercised':len([1 for n,a,b in O if a is not None and b is not None]),'readers_responding_to_the_bullet':sorted(n for n,a,b in O if a is not None and b is not None and a!=b)})"` — run from the repository root.

Value at emission: ``{'template_last_dod_bullet': '- [ ] Linting / CI passes', 'template_dod_bullet_count': 4, 'appended_bullet': '- [ ] Linting / CI passes', 'readers_exercised': 8, 'readers_responding_to_the_bullet': []}``

Proxy and control: exact: the template's own DoD bullets through the module's `template_block`, `section_of_block` and `joined_bullets`, and each reader's own return value compared between a card DoD carrying the bullet and the identical DoD without it — no substring, regex or ordinal anywhere in the reading; negative control → ``{'template_last_dod_bullet': '- [ ] Linting / CI passes', 'template_dod_bullet_count': 4, 'appended_bullet': '- [ ] The whole-tree suite completes in under 300 s', 'readers_exercised': 8, 'readers_responding_to_the_bullet': ['wall_clock_dod_defects']}``

#### What to do

1. In `impl-guide/SKILL.md`, replace the card template's fifth `#### Definition of Done` bullet `- [ ] Linting / CI passes` (line 503) with one naming only what this repository actually executes, e.g. `- [ ] Local gate block passes`. Byte budget is the binding constraint: `tools/skill_payload_budget.py` reads `largest: impl-guide (47981 B)` against the 48,000 B target, 19 B of headroom (`F-84`), so the replacement may be at most 19 B longer than the 24-byte bullet it replaces, and any accompanying prose sentence exceeds it. If the card wants prose, sequence this card after `F-84`'s repair. Run `python3 tools/skill_payload_budget.py` (run-only, no edit) inside the card's own DoD.
2. In `tests/test_falsifiable_card_contract.py`, add `unsatisfiable_gate_dod_defects(dod: str) -> list[str]` immediately beside `wall_clock_dod_defects`, in the same module and the same shape — exactly one required positional string parameter, returning a list of defect strings, so the reading above exercises it without being told its name. It returns one defect per DoD bullet whose condition names a gate this repository has never executed a job of, and its message names the bullet. Add its `unittest.TestCase` with the same mutation-control shape `WallClockDoDTests` uses.
3. Bind that reader to the template, never retroactively to the committed corpus: `grep -rl "Linting / CI passes" docs/` is 36 files and 488 occurrences, 19 of them guides, all immutable — a corpus sweep would redden the whole tree permanently. Let the new test's subject be `template_block('impl-guide','card')` plus any guide staged as new; if a guide sweep is wanted at all, copy the boundary-commit shape of `card_required_modification_path_defects` and its `GUIDE_SCOPE_MODIFICATION_RULE_BOUNDARY_COMMIT`.
4. Declare the new test's gate scope. `tests/test_gate_reader_scope_contract.py` (run-only, no edit) derives membership from the test body: `RULE_PREDICATE_SUFFIXES` is `("_errors", "_defects")`, and a body that directly calls both a `CORPUS_SUBJECT_HELPERS` derivation and a rule predicate must declare `corpus-sweep`, not `whole-tree`. A template-only test declares `staged-artifact`. Run `python3 -m unittest tests.test_gate_reader_scope_contract`.
5. `tests/test_runtime_execution_contract.py` is granted because its `CARD_FORMAT_PROVENANCE_CLAUSES` tuple pins four card-format-span clauses of `impl-guide/SKILL.md` verbatim, one of them `is a standing obligation and owes no reading` — the very sentence at `impl-guide/SKILL.md:540` that lists `lint passes` among the bullets owing no reading, and `test_card_format_span_binds_both_context_and_definition_of_done` splices each clause out and requires exactly one hit. If step 1 or 2 moves that sentence's wording, or adds a fifth span clause stating the new rule, this tuple is edited in the same card; if the sentence is left untouched the file ends the card unchanged and is only re-run. It is granted either way so the card is never blocked mid-execution, which is the `F-86` failure.
6. Corpus grep, run before this reading was settled and recorded here so the repairer need not redo it: `grep -rn "Linting" tests/ tools/ references/` returns nothing, so no committed test pins the bullet text the repair changes; and no test pins the card template's DoD bullets — `CardPointStatesAClaimTests` slices only the `#### Edge cases` to `#### Dependencies` region, and the other `template_block("impl-guide", "card")` use at line 1124 reads `block_headings` alone. Neither required output is pinned to a different value anywhere in the corpus.
7. Re-run the reading above; it must show `template_last_dod_bullet` no longer naming CI and `readers_responding_to_the_bullet` carrying the new reader's name. Then `python3 -m unittest tests.test_falsifiable_card_contract tests.test_runtime_execution_contract tests.test_gate_reader_scope_contract tests.test_lightweight_contract`, then the whole-tree gate block.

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

### IMPL-2: A guide card's `#### Scope` is a hand-typed list while the finding it cites names more, and the one reader built to catch that is prospective from the

**Source:** docs/audits/operator-findings-20260908-0419-round-18-package.md#OP-02
**Severity/Priority:** critical
**Workstream:** A — SKILL.md, test_falsifiable_card_contract.py, test_runtime_execution_contract.py
**Wave:** 1
**Reasoning tier:** high
**Gate reader:** `tests/test_runtime_execution_contract.py`
**Test baseline:** `Ran 3224 tests in 253.6s across 56 modules (0 failed)`, `python3 tools/concurrent_test_run.py`, measured at `ef2706b265430c2f8a5d17d7c335ec102e0c2ee3`

#### Context

**A guide card's `#### Scope` is a hand-typed list while the finding it cites names more, and the one reader built to catch that is prospective from the very commit that adds the guide shipping it, so the round that introduces the rule is the single round the rule is defined to skip.** Measured at HEAD `6e5b740` on round 17's committed guide. Seven of its nine cards cite an operator finding whose report carries an `Area` column; six of those seven grant every tracked repository path their finding names. `IMPL-8` grants two of the five `OP-06` names (`tests/test_report_content_contract.py`, `tools/round_close.py`) and omits `references/review-lifecycle.md`, `start-impl/SKILL.md` and `tests/test_round_close.py` — omitted although the card's own step 6 enumerates them under "Files this repair requires beyond the two named in the finding's expected set, stated so a card's Scope grants them up front", and step 2 says in plain English "This file is NOT in the finding's originally named repair set and must be granted in the card's Scope". Of those three, the module's five live single-parameter guide readers name exactly one: `card_required_modification_path_defects` names `start-impl/SKILL.md` only, because `MODIFICATION_TARGET` needs a change verb ahead of the backticked path in a run carrying no sentence punctuation, and step 2 puts the path before its verb while step 6 uses no verb at all. The one path a reader does name is reported to nobody. Two of the module's three `*_BOUNDARY_COMMIT` constants are set to a commit that itself adds a guide — `GUIDE_REMOVAL_RULE_BOUNDARY_COMMIT` to the round-14 guide, `GUIDE_SCOPE_MODIFICATION_RULE_BOUNDARY_COMMIT` to the round-17 guide — and `those_guides_inside_their_own_sweep` is empty for both, while the live readers return four defects on the round-17 one (the two `IMPL-8` pairs round 17's `IV-01` recorded, plus two `IMPL-9` creation defects). Nothing anywhere holds them: the string `20260908-0241` occurs in zero tracked `tests/*.py`, and `module_functions_reading_a_boundary_constant` is empty because both sweeps read their constant inside a test method rather than a reader. The consequence already shipped: `IMPL-8` verified `partial` with `tools/round_close.py` lines 464-475 live and untested and `tests/test_round_close.py` byte-unchanged. Repair shape: two clauses in `impl-guide/SKILL.md` — a card's Scope floor is derived from its source finding's own `Area` cell and its own steps rather than typed, and a card delivering a new prospective guide reader runs that reader against the guide its own boundary skips and records the result — plus two module-level readers in `tests/test_runtime_execution_contract.py`, `card_source_finding_path_defects(guide)` and `boundary_skipped_guide_defects()`, with the skipped guide's four defects pinned by name. Recorded in this cycle's failure register as `F-86`, observed while round 17 ran; the row stays the observation and this finding is the durable repair.

#### Reading at guide time

`python3 -c "import sys,pathlib,inspect,ast,subprocess;sys.path.insert(0,'.');import tests.test_runtime_execution_contract as R;G,C=sys.argv[1],sys.argv[2];t=pathlib.Path(G).read_text(encoding='utf-8');b=dict(R.implementation_card_blocks(t))[C];s=[l for l in b.splitlines() if l.startswith('**Source:**')][0].split('**Source:**')[1].strip();rp,fid=s.rsplit('#',1);head,rows=R.markdown_table(R.section_by_title(pathlib.Path(rp).read_text(encoding='utf-8'),'Findings'),'ID');cell=[r for r in rows if r and r[0]==fid][0][head.index('Area')];tracked=R.tracked_repository_paths();area=sorted({p for p in R._backtick_paths(cell) if p in tracked});scope=sorted(set(R._backtick_paths(R.card_subsection(b,'Scope'))));missing=[p for p in area if not R._path_covered(p,set(scope))];readers={n:f for n,f in vars(R).items() if inspect.isfunction(f) and n.endswith('_defects') and list(inspect.signature(f).parameters)==['guide']};out={n:f(t) for n,f in readers.items()};named=sorted({p for n,d in out.items() for p in missing if any(p in x for x in d)});by=sorted({n for n,d in out.items() for p in missing if any(p in x for x in d)});adds=R.tracked_guide_additions();B={n:v for n,v in vars(R).items() if n.endswith('_BOUNDARY_COMMIT')};full={n:subprocess.run(['git','rev-parse',v],capture_output=True,text=True,check=True).stdout.strip() for n,v in B.items()};sb={n:sorted(p for p,c in adds.items() if c==full[n]) for n in sorted(B)};sb={n:g for n,g in sb.items() if g};hidden={pathlib.Path(p).name[-16:]:sum(len(f(pathlib.Path(p).read_text(encoding='utf-8'))) for f in readers.values()) for ps in sb.values() for p in ps};insweep=sorted(pathlib.Path(p).name[-16:] for n,ps in sb.items() for p in ps if p in set(R.tracked_guides_added_after(B[n],adds) or []));selfref=sorted(fn.name for fn in ast.parse(pathlib.Path(R.__file__).read_text(encoding='utf-8')).body if isinstance(fn,ast.FunctionDef) and any(isinstance(x,ast.Name) and x.id.endswith('_BOUNDARY_COMMIT') for x in ast.walk(fn)));print({'card':C,'source':pathlib.Path(rp).name+'#'+fid,'area_paths':area,'scope_paths':scope,'area_paths_the_scope_omits':missing,'omitted_paths_a_live_reader_names':named,'readers_naming_one':by,'live_guide_readers':len(readers),'boundaries':sorted(B),'boundaries_set_on_a_guide_adding_commit':{n:[pathlib.Path(p).name[-16:] for p in ps] for n,ps in sb.items()},'defects_live_readers_report_on_those_guides':hidden,'those_guides_inside_their_own_sweep':insweep,'module_functions_reading_a_boundary_constant':selfref})" docs/impl-guides/operator-findings-20260908-0227-round-17-package-impl-guide-20260908-0241.md IMPL-8` — run from the repository root.

Value at emission: ``{'card': 'IMPL-8', 'source': 'operator-findings-20260908-0227-round-17-package.md#OP-06', 'area_paths': ['references/review-lifecycle.md', 'start-impl/SKILL.md', 'tests/test_report_content_contract.py', 'tests/test_round_close.py', 'tools/round_close.py'], 'scope_paths': ['tests/test_report_content_contract.py', 'tools/round_close.py'], 'area_paths_the_scope_omits': ['references/review-lifecycle.md', 'start-impl/SKILL.md', 'tests/test_round_close.py'], 'omitted_paths_a_live_reader_names': ['start-impl/SKILL.md'], 'readers_naming_one': ['card_required_modification_path_defects'], 'live_guide_readers': 5, 'boundaries': ['GUIDE_REMOVAL_RULE_BOUNDARY_COMMIT', 'GUIDE_SCOPE_MODIFICATION_RULE_BOUNDARY_COMMIT', 'GUIDE_START_PROFILE_BOUNDARY_COMMIT'], 'boundaries_set_on_a_guide_adding_commit': {'GUIDE_REMOVAL_RULE_BOUNDARY_COMMIT': ['20260907-1549.md'], 'GUIDE_SCOPE_MODIFICATION_RULE_BOUNDARY_COMMIT': ['20260908-0241.md']}, 'defects_live_readers_report_on_those_guides': {'20260907-1549.md': 0, '20260908-0241.md': 4}, 'those_guides_inside_their_own_sweep': [], 'module_functions_reading_a_boundary_constant': []}``

Proxy and control: proxy: the live-reader set is matched by the name suffix `_defects` plus a single parameter named `guide` over the real imported module, the boundary constants by the name suffix `_BOUNDARY_COMMIT`, the card's source ref by the line prefix `**Source:**`, and a path counts as named by a reader when it occurs inside that reader's own returned defect string; every other step is exact — the module's own `implementation_card_blocks`, `card_subsection`, `section_by_title`, `markdown_table`, `_backtick_paths`, `_path_covered`, `tracked_repository_paths`, `tracked_guide_additions` and `tracked_guides_added_after` on real bytes, real `git rev-parse`, and an AST walk of the module for function-level constant reads; negative control → ``{'card': 'IMPL-2', 'source': 'operator-findings-20260908-0227-round-17-package.md#OP-03', 'area_paths': ['impl-guide/SKILL.md', 'tests/test_runtime_execution_contract.py'], 'scope_paths': ['impl-guide/SKILL.md', 'tests/test_runtime_execution_contract.py'], 'area_paths_the_scope_omits': [], 'omitted_paths_a_live_reader_names': [], 'readers_naming_one': [], 'live_guide_readers': 5, 'boundaries': ['GUIDE_REMOVAL_RULE_BOUNDARY_COMMIT', 'GUIDE_SCOPE_MODIFICATION_RULE_BOUNDARY_COMMIT', 'GUIDE_START_PROFILE_BOUNDARY_COMMIT'], 'boundaries_set_on_a_guide_adding_commit': {'GUIDE_REMOVAL_RULE_BOUNDARY_COMMIT': ['20260907-1549.md'], 'GUIDE_SCOPE_MODIFICATION_RULE_BOUNDARY_COMMIT': ['20260908-0241.md']}, 'defects_live_readers_report_on_those_guides': {'20260907-1549.md': 0, '20260908-0241.md': 4}, 'those_guides_inside_their_own_sweep': [], 'module_functions_reading_a_boundary_constant': []}``

#### What to do

1. `impl-guide/SKILL.md`, the card-authoring step that owns `#### Scope`: add the derivation clause. A card's Scope floor is derived, never typed — it must cover every tracked repository path its `**Source:**` finding's own `Area` cell names plus every path the card's own `#### What to do` requires changed, and a path deliberately left out is named in the card with its reason. Byte constraint, measured now: `impl-guide/SKILL.md` is 47,981 B against `TARGET_BYTES = 48_000` in `tools/skill_payload_budget.py`, whose `main()` returns 1 when over target, so this clause and step 2's together must be net 19 B or less, or be offset by an equal trim inside the same file; re-run `python3 tools/skill_payload_budget.py` and require exit 0. The binding context-budget family is `delivery` with 56,776 B of headroom (live-derived), so it does not bind.
2. `impl-guide/SKILL.md`, same step: add the self-application clause. A card that delivers a new prospective guide reader must, as its first step, run that reader against the guide its own boundary constant skips — the round's own guide, committed before the card runs — record the exact defect list in the worker report, and either pin it in the module or card it for the next round. State that a boundary may not be set to the round's own guide-adding commit without that record, since that is precisely the artifact the sweep can never reach.
3. `tests/test_runtime_execution_contract.py`: add `card_source_finding_path_defects(guide: str) -> list[str]` — exactly one parameter named `guide`, so the live-reader enumeration finds it. It resolves each card's `**Source:**` ref, reads that report with the module's own `section_by_title` plus `markdown_table(..., 'ID')`, takes the column whose header cell is `Area` by name rather than index, keeps paths in `tracked_repository_paths()`, and emits one defect per path not `_path_covered` by the card's `#### Scope` and one per path missing from its agent line, in the wording the three existing `card_required_*_path_defects` readers use. Two false positives measured on rounds 13 to 15 must be excluded by construction: a source whose table carries no `Area` header (an `IV` verification row, as `IMPL-5` and `IMPL-7` of the round-17 guide cite) and a card whose Scope files field `_is_none_field` reads as `none` (a record-only card).
4. Same module: add `boundary_skipped_guide_defects()` as a module-level function, not a test method, so `module_functions_reading_a_boundary_constant` moves. It resolves every `*_BOUNDARY_COMMIT` constant with `git rev-parse`, finds the guides `tracked_guide_additions()` maps to that exact commit, and returns each guide with the defects the module's single-`guide` readers report on it. Pin today's values in a `@gate_scope(WHOLE_TREE_SCOPE)` test: the round-14 guide 0, and the round-17 guide's four — the two `IMPL-8` modification defects `IV-01` recorded plus the two `IMPL-9` `docs/audits/` creation defects.
5. Sweep the new source-finding reader prospectively with its own boundary constant, and apply step 2 to it in this same round: run it against round 18's own guide before wave 1 lands, record the result, and only then choose the boundary. Add no entry to the guide-plan defect baseline fixture — the boundary is the mechanism, not a ceiling, and a staged-new guide has no adding commit so it can never be a key.
6. Declare `@gate_scope(...)` on every new test; `tests/gate_scope.py` is imported, never modified.
7. Files this repair edits, complete: `impl-guide/SKILL.md` and `tests/test_runtime_execution_contract.py`. No committed lifecycle artifact is touched, and the round-17 guide stays immutable — its four defects are recorded, not repaired. Gates to re-run: `python3 -m unittest tests.test_runtime_execution_contract`, `python3 tools/skill_payload_budget.py`, `python3 -m ruff format --check .`, `python3 -m ruff check .`, `python3 -m mypy`.
8. Grep for committed pins on the required outputs, run at HEAD `6e5b740`, results: no module outside `tests/test_runtime_execution_contract.py` enumerates readers by the `_defects` suffix, so nothing pins `live_guide_readers: 5` and adding two readers moves no other assertion; the string `20260908-0241` appears in zero tracked `tests/*.py`, so nothing pins the four defects the modification boundary skips, and `RequiredModificationPathTests.MEASURED_GUIDE` names the round-16 guide only; the pinned counts in `tests/test_gate_reader_scope_contract.py` at lines 312, 313, 328 and 335 (10, 7, 11, 10) count gate-reader modules, which adding functions to an existing module does not move; no test asserts the number of instruction-derivation sentences in `impl-guide/SKILL.md` and none asserts its byte size, so the only pin on that file is the payload target in step 1; `tests/test_version_consistency.py` checks `TARGET_BYTES` against CLAUDE.md and the family ceilings, none of which this repair moves.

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

### IMPL-3: The payload target's derivation is a comment, not a check — nothing in the toolkit re-applies the rule that produced 48,000 B, and the rule re-applied

**Source:** docs/audits/operator-findings-20260908-0419-round-18-package.md#OP-04
**Severity/Priority:** high
**Workstream:** A — SKILL.md, test_falsifiable_card_contract.py, test_runtime_execution_contract.py
**Wave:** 1
**Reasoning tier:** high
**Test baseline:** `Ran 3224 tests in 253.6s across 56 modules (0 failed)`, `python3 tools/concurrent_test_run.py`, measured at `ef2706b265430c2f8a5d17d7c335ec102e0c2ee3`

#### Context

**The payload target's derivation is a comment, not a check — nothing in the toolkit re-applies the rule that produced 48,000 B, and the rule re-applied today asks for a number the hard cap forbids.** Measured at round 17's result commit `6e5b740` by importing `tools/skill_payload_budget.py` and running its own `discover`/`measure` readers over the tree: the binding non-exempt skill is `impl-guide` at 47,981 B against `TARGET_BYTES` 48,000 — **19 B** of headroom. The module's own recorded rule, the one all four raises used (30,000 -> 33,000 -> 37,000 -> 43,900 -> 48,000: largest surviving skill x 1.10, rounded up to the next 1,000 B), re-applied to that live maximum gives **53,000 B**, which is **3,000 B above** `HARD_CAP_BYTES` = 50,000 — a cap the module states three separate times has no waivers. So the escape hatch four raises used is arithmetically unavailable for a fifth, quite apart from `D-42` having already refused it on principle ("re-deriving a target because the thing it bounds grew is how a bound stops bounding"). And the module performs none of that arithmetic: of the three names `('derived_target', 'headroom_shortfall', 'measure')` only `measure` exists on the imported module, so `TARGET_BYTES` is a bare literal and every figure justifying it is prose no run re-derives. The asymmetry with its twin is the point F-84 makes: the context budget already has the live half — `headroom_acknowledgement_defects` in `tests/test_skill_behaviour.py:2697` derives each family's headroom from the fixture, forces a recorded acknowledgement below `headroom_rule_fraction`, and forbids moving the ceiling to clear it — which is why the context budget stopped round 17 and demanded an acknowledgement while the payload target exited 0 with 19 bytes and said nothing. D-42's own trigger ("a value under 500 B means this decision is due") is stated in a decision register and read by no code. Repair shape: give the payload target the live half its twin already has — the module re-derives its recorded rule on every run and reports the binding skill, the live headroom, D-42's 500 B floor, the re-derived target and the fact that it now exceeds the hard cap — on stdout, on the human-readable path only, with the exit status unchanged. `TARGET_BYTES` itself does not move, which is what keeps the repair inside two files.

#### Reading at guide time

`python3 -c "import sys,math,pathlib;sys.path.insert(0,'.');from tools import skill_payload_budget as bud;m=[bud.measure(p) for p in bud.discover(pathlib.Path('.').resolve()) if p.parent.name not in bud.TARGET_EXEMPTIONS];top=max(m,key=lambda i:i.bytes);rule=math.ceil(top.bytes*1.10/1000)*1000;print({'binding_skill':top.skill,'binding_bytes':top.bytes,'target_bytes':bud.TARGET_BYTES,'headroom_bytes':bud.TARGET_BYTES-top.bytes,'rule_target_from_live_max':rule,'rule_target_minus_hard_cap':rule-bud.HARD_CAP_BYTES,'module_symbols_present':sorted(n for n in ('derived_target','headroom_shortfall','measure') if hasattr(bud,n))})"` — run from the repository root.

Value at emission: ``{'binding_skill': 'impl-guide', 'binding_bytes': 47981, 'target_bytes': 48000, 'headroom_bytes': 19, 'rule_target_from_live_max': 53000, 'rule_target_minus_hard_cap': 3000, 'module_symbols_present': ['measure']}``

Proxy and control: exact: the module's own `discover` and `measure` readers over the given root, its `TARGET_BYTES`, `HARD_CAP_BYTES` and `TARGET_EXEMPTIONS` constants, and attribute presence on the imported module object — no substring match, no regex, no ordinal occurrence; negative control → ``{'binding_skill': 'control-skill', 'binding_bytes': 100, 'target_bytes': 48000, 'headroom_bytes': 47900, 'rule_target_from_live_max': 1000, 'rule_target_minus_hard_cap': -49000, 'module_symbols_present': ['measure']}``

#### What to do

FILES THE STEPS REQUIRE — exactly two, both writable, no fixture, no declaration, no gate document: (1) `tools/skill_payload_budget.py`, (2) `tests/test_skill_payload_budget.py`. `tools/gate_depth.py` already declares `tests.test_skill_payload_budget` in its `fast` frozenset (line 62) and `tools/lifecycle_gate_dispatch.py:715` already runs the tool as a `toolkit` gate command, so neither moves.

1. In `tools/skill_payload_budget.py`, beside `TARGET_BYTES`, add `HEADROOM_RULE_MULTIPLIER = 1.10` and `HEADROOM_FLOOR_BYTES = 500`, the floor cited verbatim to `D-42` of this cycle's decision register ("a value under 500 B means this decision is due"), not chosen here.
2. Add `derived_target(measurements: list[Measurement]) -> int`: the largest measurement whose skill is not in `TARGET_EXEMPTIONS`, times `HEADROOM_RULE_MULTIPLIER`, rounded up to the next 1,000 B — the rule the four raise comments state in prose, now executable. Return 0 for an empty list rather than raising.
3. Add `headroom_shortfall(measurements) -> int` returning `max(0, HEADROOM_FLOOR_BYTES - (TARGET_BYTES - largest_non_exempt_bytes))`, and have `main` print one `headroom:` line naming the binding skill, the live headroom, `HEADROOM_FLOOR_BYTES`, `derived_target(...)`, and — when `derived_target(...) > HARD_CAP_BYTES` — that the re-derivation route is unavailable because the rule's own answer (53,000 B today) exceeds a cap with no waivers.
4. Three hard constraints on step 3, each measured against a committed test rather than assumed. The line goes to **stdout**, never stderr: `test_main_reports_no_exemption_when_the_list_is_empty` asserts `err.getvalue() == ""` over the live ROOT. The **exit status does not change**: only `over-target`, `over-cap` and stale exemptions still return 1 — the same test and `SkillDiscoveryCompletenessTests.json_records` both assert exit 0 over ROOT, and D-42's own trigger reserves a non-zero exit for "overdue". The line must **not appear under `--json`**: `json_records` does a bare `json.loads(out.getvalue())` on `--json` over ROOT, feeding `test_the_json_rendering_emits_one_record_per_discovered_skill` and `test_session_learnings_is_discovered_exactly_once`, so a stray line there breaks two tests by parse error.
5. In `tests/test_skill_payload_budget.py`, add a class covering `derived_target` on synthetic `Measurement` lists at three sizes (including an exempt skill that must be excluded from the maximum), `headroom_shortfall` returning 0 above the floor and the exact shortfall below it, `main` on a scratch root with a 100 B skill printing no `headroom:` line, `main` on a scratch root with a `TARGET_BYTES - 1` skill printing one, and the live-tree assertion that `derived_target(live) > HARD_CAP_BYTES` today — the fact that makes a fifth raise unavailable.
6. In the same file, amend `test_main_reports_no_exemption_when_the_list_is_empty` to keep its exit-0 and empty-stderr assertions and additionally assert the `headroom:` line is present on stdout. Without this the new line is asserted by nothing on the live tree and the round ships a live untested branch, which is `F-86` exactly.
7. Do **not** move `TARGET_BYTES`. Besides D-42 refusing it and 53,000 B exceeding the 50,000 B cap, a raise drags in four more files and two more readers: `tests/test_version_consistency.py` (`BUDGET_REGIONS` at line 137 plus `published_target_defects` at 193) binds the constant to the `target is N bytes` prose in `CLAUDE.md` `## Quality gates`, `AGENTS.md` `## Quality gates` and `README.md` `## Development`, and `tests/test_skill_behaviour.py:9096` derives `PER_FILE_TARGET_CLAIM` from it. Shrinking `impl-guide/SKILL.md` into `references/impl-guide-areas-NN-NN.md` is the content answer D-42 names and stays its own card.

GREP OF THE TEST CORPUS FOR ANYTHING PINNING THE REQUIRED OUTPUT: `grep -rn "derived_target\ piped to headroom_shortfall\ piped to HEADROOM_FLOOR\ piped to headroom:" --include='*.py' tests/ tools/ references/` returns no hit for any of the four; the only `headroom` matches are the twin context-budget mechanism (`tests/test_skill_behaviour.py:2692-2751`) and `tests/test_context_budget_rerecord.py:127`, a different budget with a different fixture, neither of which this repair touches. What the grep DID find pinned is `main`'s live-root behaviour, handled in step 4: exit 0 and empty stderr in `test_main_reports_no_exemption_when_the_list_is_empty`, and pure-JSON stdout in `SkillDiscoveryCompletenessTests.json_records`. `tests/test_tests_review_contract.py:177` and `:1320` assert two skills measure under `TARGET_BYTES` and stay green because the constant does not move.

2. Re-run the reading above after your change and record its output in the worker report; a reading whose command is a row probe is re-read as the row's own `Read how` cell, executed by hand, and the executed command is written into the report.

#### Scope
- Files: `tests/test_skill_payload_budget.py`, `tools/skill_payload_budget.py`
- New files: none
- Dependencies: none

#### Definition of Done
- [ ] The card's own reading returns its target after the change (the ref's `Read how` cell, re-read)
- [ ] `python3 -m unittest tests.test_skill_payload_budget` exits 0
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

### IMPL-4: Re-card of round 17 OP-06 with the six-path scope its own recommendation named

**Source:** docs/audits/operator-findings-20260908-0227-round-17-package.md#OP-06
**Severity/Priority:** medium
**Workstream:** B — review-lifecycle.md, SKILL.md, test_round_close.py and 1 more
**Wave:** 1
**Reasoning tier:** standard
**Test baseline:** `Ran 3224 tests in 253.6s across 56 modules (0 failed)`, `python3 tools/concurrent_test_run.py`, measured at `ef2706b265430c2f8a5d17d7c335ec102e0c2ee3`

#### Context

**Delivered `partial` in round 17 because the orchestrator typed its scope by hand as two paths while its own recommendation named six.** `tools/round_close.py` gained a live `RoundCloseError` branch binding an implementation report's `## Card results` evidence cell to the tree — the branch refused round 17's own report until every cell quoting a mapping named the result commit — but lines 464-475 are uncovered and `tests/test_round_close.py` is byte-unchanged, because that file was never granted. Re-carded here with the full scope its recommendation named, so the branch can be covered and documented.

#### Reading at guide time

`python3 -c "import pathlib,re;t=pathlib.Path('docs/audits/operator-findings-20260908-0227-round-17-package.md').read_text();m=re.search(r'^' + re.escape('| ' + chr(96) + 'docs/audits/operator-findings-20260908-0227-round-17-package.md#OP-06' + chr(96) + ' |') + r'(.*)$',t,re.M);cells=[c.strip() for c in m.group(1).strip().strip(chr(124)).split(chr(124))] if m else [];print({'effects_row_cells':len(cells),'source_row_present':bool(m)})"` — run from the repository root.

Value at emission: ``{'effects_row_cells': 3, 'source_row_present': True}``

#### What to do

1. Cover the `RoundCloseError` branch in `tools/round_close.py` with tests in `tests/test_round_close.py`, including one that builds an evidence cell quoting a mapping literal without a commit and asserts the refusal. 2. State the rule where the report contract lives, in `references/review-lifecycle.md` and `start-impl/SKILL.md`. 3. Re-run the finding's own reading and record it.

2. Re-run the reading above after your change and record its output in the worker report; a reading whose command is a row probe is re-read as the row's own `Read how` cell, executed by hand, and the executed command is written into the report.

#### Scope
- Files: `references/review-lifecycle.md`, `start-impl/SKILL.md`, `tests/test_round_close.py`, `tools/round_close.py`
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

### IMPL-5: Re-card of IV-01: a card scope that cannot authorize the files its own steps require

**Source:** docs/impl-guides/operator-findings-20260908-0227-round-17-package-impl-guide-20260908-0241-verify-report-20260908-0355.md#IV-01
**Severity/Priority:** ⚠️ med.
**Workstream:** B — review-lifecycle.md, SKILL.md, test_round_close.py and 1 more
**Wave:** 1
**Reasoning tier:** standard
**Test baseline:** `Ran 3224 tests in 253.6s across 56 modules (0 failed)`, `python3 tools/concurrent_test_run.py`, measured at `ef2706b265430c2f8a5d17d7c335ec102e0c2ee3`

#### Context

**Emitted by round 17's verification and carded here without exception.** A card's `#### Scope` could not authorize the files its own steps require, so a live refusal shipped untested and undocumented, and the round's own `card_required_modification_path_defects` reports exactly those defects on that guide while its boundary commit keeps the sweep blind to them.

#### Reading at guide time

`python3 -c "import pathlib,re;t=pathlib.Path('docs/impl-guides/operator-findings-20260908-0227-round-17-package-impl-guide-20260908-0241-verify-report-20260908-0355.md').read_text();m=re.search(r'^' + re.escape('| ' + chr(96) + 'docs/impl-guides/operator-findings-20260908-0227-round-17-package-impl-guide-20260908-0241-verify-report-20260908-0355.md#IV-01' + chr(96) + ' |') + r'(.*)$',t,re.M);cells=[c.strip() for c in m.group(1).strip().strip(chr(124)).split(chr(124))] if m else [];print({'effects_row_cells':len(cells),'source_row_present':bool(m)})"` — run from the repository root.

Value at emission: ``{'effects_row_cells': 3, 'source_row_present': True}``

#### What to do

1. Re-run the row's own `Read how` against the current tree and paste its exact output; change bytes only where the row's repair requires it and never outside this card's `#### Scope`.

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

### IMPL-6: `tests/test_context_budget_rerecord.py`'s only test of the below-the-headroom-line branch reaches that branch through a hand-tuned byte literal, so th

**Source:** docs/audits/operator-findings-20260908-0419-round-18-package.md#OP-03
**Severity/Priority:** high
**Workstream:** C — test_context_budget_rerecord.py, test_lightweight_contract.py
**Wave:** 1
**Reasoning tier:** standard
**Gate reader:** `tests/test_lightweight_contract.py`
**Test baseline:** `Ran 3224 tests in 253.6s across 56 modules (0 failed)`, `python3 tools/concurrent_test_run.py`, measured at `ef2706b265430c2f8a5d17d7c335ec102e0c2ee3`

#### Context

**`tests/test_context_budget_rerecord.py`'s only test of the below-the-headroom-line branch reaches that branch through a hand-tuned byte literal, so the branch is exercised by accident of today's tree and stops being exercised 10,116 B from now.** The module has 20 test functions; exactly one hands `self.grow` a literal byte count against a named skill file — `test_existing_acknowledgement_is_not_silently_rewritten` grows `redo-code-review/SKILL.md` by 29,890 B and then 1 B more. Review's live maximum is 173,993 B against a 214,000 B ceiling, so after that growth the sandbox sits at 203,884 B: 10,116 B under the ceiling, 4.73% headroom, below the fixture's 0.1 `headroom_rule_fraction`, which is the only reason the stale-acknowledgement refusal fires at all. That literal works only while review's maximum sits between 162,710 and 184,109 B, and it has a hole: at exactly 164,109 B the derived headroom equals the hard-coded "20,000 B" string, the acknowledgement reads fresh, `apply` returns 0, and `assert_refused` fails for the opposite reason. The tree is 10,116 B from the top edge, and round 17 alone added 1,645 B to `references/review-lifecycle.md` (38,818 to 40,463 at `d323a1b`), a file every family reads. Past that edge the writer refuses with `review: ceiling` and the test fails naming its own probe constant instead of the behaviour it exists to assert — the same failure `tests/test_skill_behaviour.py:3710` already records in prose ("A hard-coded 120,000 B was chosen when review's maximum was 115,828 B and went stale the moment a measured breach raised the ceiling"), and the one this module's own `test_floor_violation_names_both_figures` comment forbids ("Derived, not tuned"). Round 17's integration repaired the eight tests the crossing broke but left the crossing itself unreadable: nothing in the corpus reads whether this module exercises both sides of `headroom_rule_fraction`, and its two surviving premises — this literal, and `test_newly_owed_acknowledgement_refuses` needing `review` to *start* above the fraction, 18,607 B of slack — are properties of the live tree that no test states and no reader checks. Repair shape: derive the growth and the deliberately stale acknowledgement figure from `self.live.maxima` and the fixture ceiling the way three sibling tests already do, choose the newly-owed family at runtime instead of naming one, and add one AST reader in `tests/test_lightweight_contract.py` that fails when a `self.grow` call in this module pairs a literal skill-directory path with a literal int count. Recorded in this cycle's failure register as `F-83`, observed while round 17 ran; the row stays the observation and this finding is the durable repair.

#### Reading at guide time

`python3 -c "import ast,sys,pathlib;sys.path.insert(0,'.');from tools import context_budget_rerecord as w;M='tests/test_context_budget_rerecord.py';T=ast.parse(pathlib.Path(M).read_text(encoding='utf-8'));F=[n for n in ast.walk(T) if isinstance(n,ast.FunctionDef) and n.name.startswith('test_')];fam=w.BEHAVIOUR.load_fixture('families.json')['families'];own={s:f for f,sp in fam.items() for s in sp['skills']};bud=w.BEHAVIOUR.load_fixture('context-budget.json')['families'];live=w.measure(pathlib.Path('.').resolve()).maxima;tuned={};[tuned.__setitem__((n.name,own[str(c.args[0].value).split('/')[0]]),tuned.get((n.name,own[str(c.args[0].value).split('/')[0]]),0)+c.args[1].value) for n in F for c in ast.walk(n) if isinstance(c,ast.Call) and isinstance(c.func,ast.Attribute) and c.func.attr=='grow' and len(c.args)>1 and isinstance(c.args[0],ast.Constant) and isinstance(c.args[1],ast.Constant) and isinstance(c.args[1].value,int) and str(c.args[0].value).split('/')[0] in own];print({'module':M,'test_functions':len(F),'literal_growth_against_a_skill_file':{k[0]:{'family':k[1],'literal_bytes':v,'live_max':live[k[1]][0],'ceiling':bud[k[1]]['ceiling_bytes'],'margin_before_the_literal_breaches_the_ceiling':bud[k[1]]['ceiling_bytes']-live[k[1]][0]-v} for k,v in sorted(tuned.items())}})"` — run from the repository root.

Value at emission: ``{'module': 'tests/test_context_budget_rerecord.py', 'test_functions': 20, 'literal_growth_against_a_skill_file': {'test_existing_acknowledgement_is_not_silently_rewritten': {'family': 'review', 'literal_bytes': 29891, 'live_max': 173993, 'ceiling': 214000, 'margin_before_the_literal_breaches_the_ceiling': 10116}}}``

Proxy and control: exact: the module's own AST (`ast.FunctionDef` names beginning `test_`, `ast.Call` nodes whose `func` is an `ast.Attribute` named `grow`, and their first two arguments only when both are `ast.Constant`), the skill-to-family map read from `tests/fixtures/skill-behaviour/families.json`, and the live family maxima returned by `tools/context_budget_rerecord.measure` against the repository root. No substring search, no regular expression, no ordinal selection.; negative control → ``{'module': 'tests/test_lightweight_contract.py', 'test_functions': 106, 'literal_growth_against_a_skill_file': {}}``

#### What to do

Grep result, run before settling the reading: `29_890` occurs exactly once in the whole corpus, at `tests/test_context_budget_rerecord.py:418`; `20,000 B` occurs at lines 422 and 428 of that same module and, unrelatedly, in a comment and an assertion message at `tests/test_skill_behaviour.py:3710` and `:3725`; no fixture under `tests/fixtures/` enumerates any module's test-function count or its `self.grow` calls; the only other file naming this module is `tests/test_runtime_execution_contract.py:9824`, whose subject is `impl-guide/SKILL.md` prose about wave relation four and which this repair does not touch. Nothing committed pins the output this reading requires, in either direction.

1. `tests/test_context_budget_rerecord.py`, `test_existing_acknowledgement_is_not_silently_rewritten` (lines 411-428): replace the literal `29_890` with a derived growth, exactly as `test_ceiling_breach_refuses_without_writing`, `test_floor_violation_names_both_figures` and `test_newly_owed_acknowledgement_refuses` already derive theirs. Compute `ceiling = self.budget["families"]["review"]["ceiling_bytes"]`, pick `target = ceiling * 19 // 20` (5% headroom, half the fixture's `headroom_rule_fraction`, and 10,700 B clear of the ceiling), and grow by `target - self.live.maxima["review"][0]`.
2. Same test: derive the deliberately stale acknowledgement instead of hard-coding "20,000 B". Write the fixture value as `f"{ceiling - target + 1:,} B — test-only acknowledgement …"` and assert on `f"review's headroom_acknowledgement leads with {ceiling - target + 1:,} B"`. `headroom_acknowledgement_defects` in `tests/test_skill_behaviour.py:2697` requires the leading figure to equal the live headroom exactly, so any fixed string can silently become correct — at a review maximum of 164,109 B today's literal does, and the test then fails with status 0 instead of 2.
3. Same module: make each test's side of the condition its own choice, not the tree's. In `test_newly_owed_acknowledgement_refuses` (lines 328-343) replace the hard-named `review` with the family whose live headroom share is largest, derived from `self.live.maxima` and `self.budget`, so the "newly owed" premise cannot be removed by another family crossing the line. Delete or rewrite the two comments that still assert the pre-round-17 premise "No family currently sits below the headroom_rule_fraction" (lines 411-414) and the `review`-specific justification at 329-333.
4. `tests/test_lightweight_contract.py`: add one test that parses `tests/test_context_budget_rerecord.py` with `ast` (already imported at line 22) and fails when any `self.grow` call pairs a literal string path whose first segment is a skill directory with a literal `int` count — the same walk as `Read how`, with the offending test names in the message. This is the reader that makes the class durable rather than the single instance.
5. Every file the steps above require: `tests/test_context_budget_rerecord.py` (edited, steps 1-3); `tests/test_lightweight_contract.py` (edited, step 4); `tests/gate_scope.py` (read only — the new test either stays undeclared, which runs it in both gates, or takes `WHOLE_TREE_SCOPE` from this module's existing import block at lines 43-48); `tests/fixtures/skill-behaviour/context-budget.json` (read only for `ceiling_bytes` and `headroom_rule_fraction`; it must not be edited — the ceilings are operator-decision material and the module's own `tearDown` asserts they are byte-unchanged); `tests/fixtures/skill-behaviour/families.json` (read only, the skill-to-family map the new reader needs); `tools/context_budget_rerecord.py` (read only for `measure`, `FIXTURE`, `OUTPUTS`; no edit); `tests/test_skill_behaviour.py` (read only — `headroom_acknowledgement_defects` is the refusal being asserted; no edit, and note that `"review": {` appears in several dicts there); `CLAUDE.md` (one convention bullet naming the new reader and its subject, if the round records the rule — the context-ledger figures in its `## Current state` are `tools/context_budget_rerecord.py` output and must never be hand-edited).
6. Verify by running `python3 -m unittest tests.test_context_budget_rerecord tests.test_lightweight_contract` and then the published gate block, and re-run the `Read how` command: `literal_growth_against_a_skill_file` must lose the 29,891 B entry, leaving at most the residual 1 B grow whose margin reads 40,006.

2. Re-run the reading above after your change and record its output in the worker report; a reading whose command is a row probe is re-read as the row's own `Read how` cell, executed by hand, and the executed command is written into the report.

#### Scope
- Files: `tests/test_context_budget_rerecord.py`, `tests/test_lightweight_contract.py`
- New files: none
- Dependencies: none

#### Definition of Done
- [ ] The card's own reading returns its target after the change (the ref's `Read how` cell, re-read)
- [ ] `python3 -m unittest tests.test_context_budget_rerecord tests.test_lightweight_contract` exits 0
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
- **Agent 1 — Workstream A: SKILL.md, test_falsifiable_card_contract.py, test_runtime_execution_contract.py** — IMPL-1, IMPL-2, IMPL-3 — files: `impl-guide/SKILL.md`, `tests/test_falsifiable_card_contract.py`, `tests/test_runtime_execution_contract.py`, `tests/test_skill_payload_budget.py`, `tools/skill_payload_budget.py` — complexity: M — reasoning: high
- **Agent 2 — Workstream B: review-lifecycle.md, SKILL.md, test_round_close.py and 1 more** — IMPL-4, IMPL-5 — files: `references/review-lifecycle.md`, `start-impl/SKILL.md`, `tests/test_round_close.py`, `tools/round_close.py` — complexity: M — reasoning: standard
- **Agent 3 — Workstream C: test_context_budget_rerecord.py, test_lightweight_contract.py** — IMPL-6 — files: `tests/test_context_budget_rerecord.py`, `tests/test_lightweight_contract.py` — complexity: M — reasoning: standard

### Integration (after the last wave) — the integration writer
- Re-record the context budget (`python3 tools/context_budget_rerecord.py apply`, then `check`) **before** the verdict run, not after (`F-46`), run `./install.sh`, reclaim the round's own harness worktrees, take the whole-tree verdict once at the round's result commit and diff its record-set block against round 17's, retain this round's generated inputs under `docs/cycle-state/evidence/round-18/`, and write the implementation report from the wave facts with `python3 tools/round_close.py report`.

| Guide execution wave | Agents | Cards | Complexity | Reasoning | Start profile | Dependencies | Target repository | Fast lane | Wave lane | Full lane |
|-------|--------|-------|------------|-----------|---------------|---------------|--------------------|-----------|-----------|-----------|
| 1 | 3 | 6 | M | high, standard | default | none | `/Users/botmateusz/workspaces/claude/claude-skills` | `full — references/gate-depth.md admits no gate point below full` | `full — references/gate-depth.md admits no gate point below full` | `python3 tools/concurrent_test_run.py` |

The three lane cells are the target repository's own declaration, read rather than invented: `references/gate-depth.md` admits no gate point below `full` for this repository, so both shallower lanes record `full` with that reason, and the full lane is the published runner.

## Handoff
- Source: `docs/audits/operator-findings-20260908-0419-round-18-package.md`, `docs/impl-guides/operator-findings-20260908-0227-round-17-package-impl-guide-20260908-0241-verify-report-20260908-0355.md`, `docs/audits/operator-findings-20260908-0227-round-17-package.md`
- Scope: `docs/audits/operator-findings-20260908-0419-round-18-package.md#OP-01`, `docs/audits/operator-findings-20260908-0419-round-18-package.md#OP-02`, `docs/audits/operator-findings-20260908-0419-round-18-package.md#OP-04`, `docs/audits/operator-findings-20260908-0227-round-17-package.md#OP-06`, `docs/impl-guides/operator-findings-20260908-0227-round-17-package-impl-guide-20260908-0241-verify-report-20260908-0355.md#IV-01`, `docs/audits/operator-findings-20260908-0419-round-18-package.md#OP-03`
- State: `planned`
- Evidence: `cfca5ab56f22e452045fbe9d7be9b297961132b1`; every reading above executed at that commit, none refused
- Next: `/start-impl docs/impl-guides/operator-findings-20260908-0419-round-18-package-impl-guide-20260908-0438.md`
