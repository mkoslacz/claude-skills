*plumbrule v12.0.1*

# Implementation guide — a stamped artifact is declared by its directory, an alias is refused at declare time, a probe launches without a guide, the cheaper tier is the default, and no selector reads a report as a guide

**Toolkit version:** 12.0.1
**Source:** `docs/audits/operator-findings-20260906-0828-round-8-boundary-package.md`
**Source:** `docs/audits/operator-findings-20260906-0418-boundary-package.md`
**Source:** `docs/audits/operator-findings-20260905-1225-convergence-provenance-and-the-binary.md`
**Generated:** 2026-09-06 08:36:00 CEST
**Severity filter:** medium
**Start profile:** default
**Goal doc:** `docs/impl-guides/operator-findings-20260904-2115-session-close-impl-guide-20260904-2155-goal.md`
**First guide:** `docs/impl-guides/operator-findings-20260904-2115-session-close-impl-guide-20260904-2155.md`
**Parent cycle:** `docs/impl-guides/review-cycle-delivery-20260904-2130.md`
**Target:** /Users/botmateusz/workspaces/claude/claude-skills
**Base commit:** `bc38681`

## Why this guide, and what round 7 already proved

Round 7 delivered fourteen cards on the Claude harness and verified twelve. Four things the fallback measured
(`F-27`–`F-30`), one rule the operator restated (`D-15`), and the two cards the verification left `partial`
are the whole of this package: five findings, five cards, three agents, two waves. Nothing rewrites a committed
artifact. `OP-12` and `OP-14` of the round-7 report close through `IMPL-3` and `IMPL-5`, which cite them as
additional sources, because the phase machine admits a same-guide repair only for both dirty cards together and
`IMPL-12` cannot converge inside its own scope.

This guide is the first measurement of `D-15`: the default tier is `standard`, and `high` appears exactly once —
on `IMPL-3`, the third attempt at a subject that recorded `partial` twice.

## Triage notes (Step 1)

Five findings clear the `medium` filter; every one becomes a card. No rejection and no `landed`
row is proposed for a finding of this report. `EFF-01` of the round-7 outcome review is **not** a source here:
its proposed closure is a `landed` decision row that needs the operator's confirmation (A-01 of the source
report), and a card whose only work is to read a value would be paperwork.

### Recurrence (Step 1.7) — attempted cycles per subject, from the lineage

- **Stamped-artifact ownership (OP-01).** `F-27` recorded in round 7 as a refusal; never carded. **attempted = 0.**
- **Alias refusal at declare time (OP-02).** `F-28` recorded in round 7; the correction (canonical ids in the
  launch call) was procedural, never a card. **attempted = 0.**
- **A probe or listing outside a guide wave (OP-03).** Round 4, `docs/impl-guides/operator-findings-20260905-1225-convergence-provenance-impl-guide-20260905-1330.md#IMPL-4`
  (`partial`: the report recorded a different call, no `status`); round 7, `docs/impl-guides/operator-findings-20260906-0418-boundary-package-impl-guide-20260906-0421.md#IMPL-12`
  (`partial`: the listing was recorded in-process, the CLI form refuses a guide-less context — `F-29`). Two
  attempted cycles, each ending with the subject open. **attempted = 2 — gate 5 fired and the operator ratified
  a third attempt on 2026-09-06 08:20 ("Tak próbuj"): `ratified at attempted=2`.** The gate fires again only
  when an attempt takes the count to 3.
- **The tier default (OP-04).** Never carded; the rule lived in the operator's vault and in one sentence of the
  toolkit that said the opposite. **attempted = 0.**
- **A selector that globs lifecycle paths (OP-05).** `F-30` measured by the round-7 verifier; `IMPL-14`'s own
  selector is the instance. **attempted = 0** — round 7's `IMPL-14` attempted the DoD rule, not the selector class.

### Paperwork spinning (Step 1.8)

No subject above has two consecutive paperwork cycles: `OP-03`'s two cycles each changed tools and tests.

### Three hazards for the writers

1. **The `proceed` anchor tuple.** `test_recovery_block_proceed_anchor_rejects_the_wrong_iv23_occurrence` in
   `tests/test_runtime_execution_contract.py` pins the first `proceed` of `references/runtime-execution.md` at a
   character offset and line (`(46266, 629, [804])` at the base commit). `## Delegated execution` starts at line
   388, so `IMPL-3`'s contract sentence moves the tuple; `IMPL-3` owns that test file and re-derives the tuple
   from the edited file in the same commit. Nothing else in this guide touches `references/runtime-execution.md`.
2. **Mandatory-path files.** `impl-guide/SKILL.md` and `references/runtime-execution.md` are on the mandatory
   path; the context-budget re-record (`python3 tools/context_budget_rerecord.py apply`, then `check`) is the
   integration writer's step, never a card's. `start-impl/SKILL.md` (86 B under its target) is touched by no card.
3. **Table cells.** No writer puts a raw bar character inside a Markdown table cell, in prose or in a code span:
   the guard splits on it and `_parse_effects` refuses the row. Alternations are tuples in code and words in prose.

---

### IMPL-1: A minute-stamped artifact is declared by its directory boundary, and the ownership reader says so

**Source:** docs/audits/operator-findings-20260906-0828-round-8-boundary-package.md#OP-01
**Severity/Priority:** medium
**Workstream:** A — the planner's rules and the declare step
**Wave:** 1
**Reasoning tier:** standard
**Gate reader:** `tests/test_skill_behaviour.py`
**Test baseline:** `Ran 2944 tests in 313.9s across 59 modules (3 failed)`, `python3 tools/concurrent_test_run.py`, measured at `bc38681c020003c8422dbe54a01796a151b941a5`

#### Context

`generate_round` in `tools/round_evidence.py` admits an owned path when it equals a declared boundary or when the
boundary ends with a slash and the path starts with it. Round 7's guide declared `docs/audits/open-threads-YYYYMMDD-HHMM.md`,
the writer created `docs/audits/open-threads-20260906-0451.md`, and `collect` refused the capture and then the
collection (`F-27`). The reader was right; the rule that would have told the planner which form to use does not exist.

#### Reading at guide time

`python3 -c "import pathlib,re;g=pathlib.Path('impl-guide/SKILL.md').read_text();t=pathlib.Path('tools/round_evidence.py').read_text();i=t.index('def plan_ownership');doc=t[i:i+1600];print({'impl_guide_names_the_directory_boundary_form':bool(re.search(r'minute-stamped[^.]{0,300}trailing slash',g,re.I)),'ownership_reader_docstring_names_the_admitted_forms':bool(re.search(r'trailing slash',doc,re.I)),'control_reader_admits_a_prefix_today':'p.startswith(boundary)' in t})"` — run from the repository root.

Value at emission: ```{'impl_guide_names_the_directory_boundary_form': False, 'ownership_reader_docstring_names_the_admitted_forms': False, 'control_reader_admits_a_prefix_today': True}```

#### What to do

1. `impl-guide/SKILL.md` Step 3 (the files rule) and Step 4 (agent lines): one sentence each — a card that creates a
   minute-stamped artifact declares its directory boundary with a trailing slash (`docs/audits/`), never a
   `YYYYMMDD-HHMM` placeholder; the ownership reader admits exactly the two forms, an exact path or a trailing-slash prefix.
2. `plan_ownership`'s docstring in `tools/round_evidence.py` names the two admitted forms in those words.
3. A reader in `tests/test_skill_behaviour.py` pins the Step 3 sentence (the same shape as the socket-fixture reader
   `IMPL-4` of round 7 added there).
4. A test in `tests/test_round_evidence.py`: a fixture guide whose agent files cell reads `docs/audits/` collects a
   capture producing `docs/audits/open-threads-20260906-0451.md` without refusal; the same capture against a fixture
   guide declaring the placeholder form is refused with `changed outside guide ownership`.

#### Scope
- Files: `impl-guide/SKILL.md`, `tools/round_evidence.py`, `tests/test_round_evidence.py`, `tests/test_skill_behaviour.py`
- New files: none
- Dependencies: none

#### Definition of Done
- [ ] The card's own reading returns `impl_guide_names_the_directory_boundary_form: True` and `ownership_reader_docstring_names_the_admitted_forms: True`, control unchanged
- [ ] The two fixture collections in `tests/test_round_evidence.py` behave as item 4 states
- [ ] `python3 -m unittest tests.test_round_evidence tests.test_skill_behaviour` exits 0 apart from the context-budget figures the integration writer re-records
- [ ] Existing tests pass
- [ ] New tests cover the change
- [ ] Linting / CI passes

#### Edge cases
- A trailing-slash boundary makes the whole directory the card's; the sentence says so and tells the planner to keep the boundary as narrow as the artifact's directory.
- The reader is not widened to patterns; a placeholder stays refused.

#### Test scenarios
- **Unit:** the two fixture guides of item 4; the docstring substring.

#### Dependencies
- Blocked by: none
- Blocks: nothing

---

### IMPL-2: `declare` refuses a harness alias for a non-Codex call and names the canonical form

**Source:** docs/audits/operator-findings-20260906-0828-round-8-boundary-package.md#OP-02
**Severity/Priority:** medium
**Workstream:** A — the planner's rules and the declare step
**Wave:** 1
**Reasoning tier:** standard
**Test baseline:** `Ran 2944 tests in 313.9s across 59 modules (3 failed)`, `python3 tools/concurrent_test_run.py`, measured at `bc38681c020003c8422dbe54a01796a151b941a5`

#### Context

`launch_pair` reads `arguments.model` verbatim for a non-Codex call. Round 7's wave-1 declaration carried the
harness aliases `opus` and `sonnet`, the Claude adapter compares the canonical ids the transcripts record, and all
five agents read `mismatch` although every pair was the declared rung (`F-28`). The toolkit holds no alias table by
design, so the caller must declare what the runtime reports — and nothing refused the alias before launch.

#### Reading at guide time

`python3 -c "import sys;sys.path.insert(0,'.');from tools import round_evidence as r;exec('def pair(c):\n try: return r.launch_pair(c)\n except r.RoundEvidenceError as e: return '+chr(34)+'refused: '+chr(34)+'+str(e)[:60]');a={'runtime':'claude','arguments':{'model':'opus','effort':'xhigh'}};k={'runtime':'claude','arguments':{'model':'claude-opus-5','effort':'xhigh'}};print({'declare_refuses_a_harness_alias':str(pair(a)).startswith('refused'),'declare_records_the_canonical_id':pair(k)==('claude-opus-5','xhigh'),'control_alias_pair_today':pair(a)})"` — run from the repository root.

Value at emission: ```{'declare_refuses_a_harness_alias': False, 'declare_records_the_canonical_id': True, 'control_alias_pair_today': ('opus', 'xhigh')}```

#### What to do

1. `launch_pair` in `tools/round_evidence.py`: for a call whose `runtime` is not `codex`, a model value that does not
   match the canonical identifier grammar the Claude adapter reads from transcripts (`claude-` followed by a family
   and a version, e.g. `claude-opus-5`, `claude-sonnet-5`, `claude-fable-5-1`) raises `RoundEvidenceError` with a
   named prefix (`DECLARED_MODEL_IS_AN_ALIAS`) that prints the value and the canonical form. No translation.
2. Tests in `tests/test_round_evidence.py`: the alias refuses with that prefix; the canonical id records; the Codex path
   is unchanged (the existing argv tests still pass).

#### Scope
- Files: `tools/round_evidence.py`, `tests/test_round_evidence.py`
- New files: none
- Dependencies: none

#### Definition of Done
- [ ] The card's own reading returns `declare_refuses_a_harness_alias: True` and `declare_records_the_canonical_id: True`, control unchanged
- [ ] The refusal text names both the alias and the canonical form
- [ ] `python3 -m unittest tests.test_round_evidence tests.test_tier_honouring` exits 0
- [ ] Existing tests pass
- [ ] New tests cover the change
- [ ] Linting / CI passes

#### Edge cases
- A Codex call is read from argv as before; the grammar applies to the non-Codex branch only.
- `declare` over round 7's wave-1 call artifact (`scratchpad/round7/wave1c/calls.json`, if present) now refuses — that is the intended baseline, not a regression.

#### Test scenarios
- **Unit:** alias → refusal with prefix; canonical → pair; Codex argv → unchanged.

#### Dependencies
- Blocked by: none
- Blocks: nothing

---

### IMPL-3: A probe or a read-only listing launches without a guide wave — the third attempt, ratified

**Source:** docs/audits/operator-findings-20260906-0828-round-8-boundary-package.md#OP-03
**Source:** docs/audits/operator-findings-20260906-0418-boundary-package.md#OP-12
**Source:** docs/audits/operator-findings-20260905-1225-convergence-provenance-and-the-binary.md#OP-04
**Severity/Priority:** high
**Workstream:** B — the guide-less probe
**Wave:** 1
**Reasoning tier:** high
**Gate reader:** `tests/test_runtime_execution_contract.py`
**Test baseline:** `Ran 2944 tests in 313.9s across 59 modules (3 failed)`, `python3 tools/concurrent_test_run.py`, measured at `bc38681c020003c8422dbe54a01796a151b941a5`

#### Context

`record_launch` in `tools/launch_preconditions.py` indexes `metadata["calls"]` (a pre-created file refuses
`File exists`) and `metadata["guide"]`, then declares against the wave's agent lines. Both the probe launch and
`--list-threads` in `tools/codex_thread.py` call it, so a question with no guide behind it is refused three times
before the daemon is reached (`F-29`), and `IMPL-12`'s live listing could only be taken in-process. `high` under
`D-15`'s own exception: this subject recorded `partial` in rounds 4 and 7, and the operator ratified the third
attempt (`ratified at attempted=2`).

#### Reading at guide time

`python3 -c "import pathlib,re;t=pathlib.Path('tools/launch_preconditions.py').read_text();i=t.index('def record_launch');f=t[i:i+3000];c=pathlib.Path('tools/codex_thread.py').read_text();print({'record_launch_has_a_guide_less_probe_branch':bool(re.search(r'metadata\.get\((.)guide',f)),'client_allocates_the_calls_inventory_when_absent':any(w in c+f for w in ('mkstemp','NamedTemporaryFile',chr(46)+'get('+chr(34)+'calls'+chr(34),chr(46)+'get('+chr(39)+'calls'+chr(39))),'control_probe_class_exists':'PROBE_TASK_CLASS' in t})"` — run from the repository root.

Value at emission: ```{'record_launch_has_a_guide_less_probe_branch': False, 'client_allocates_the_calls_inventory_when_absent': False, 'control_probe_class_exists': True}```

#### What to do

1. `record_launch` accepts a probe context — `task_class` equal to the probe class — that names no `guide` and no
   `wave` (read with `metadata.get("guide")`); for it the call is recorded with `provenance: probe` and the resolved
   probe pair, and the wave `declare` is skipped because a probe has no wave. A guide context keeps today's path byte for byte.
2. When the context names no `calls`, the recorder (or the client, one place) allocates the inventory itself next to
   the context (`tempfile.mkstemp` in the context's directory or an equivalent) and records the path in the call.
3. `--list-threads` in `tools/codex_thread.py` shares the probe form: with a guide-less probe context it performs
   `initialize` → `initialized` → `thread/list` and prints the rows, recording the launch as a probe.
4. `references/runtime-execution.md` `## Delegated execution`: one sentence — a probe or a read-only listing launches
   with a probe context that names no guide wave, its pair resolved through the resolver and recorded as a probe.
   Re-derive the `proceed` anchor tuple in `tests/test_runtime_execution_contract.py` from the edited file (hazard 1).
5. Tests: the recorder over a guide-less probe context (no `KeyError`, no `File exists`, a probe call recorded), the
   client's listing over the fake app-server with that context, and the reader that pins the contract sentence.
6. The orchestrator, not the writer, runs the live reading after integration: `python3 tools/codex_thread.py
   --list-threads exec --launch-context <probe context>` against the live daemon and records the rows and their
   `status` in the implementation report — the daemon answers `thread/list` under the account's turn limit.

#### Scope
- Files: `tools/launch_preconditions.py`, `tools/codex_thread.py`, `tests/test_launch_preconditions.py`, `tests/test_codex_thread.py`, `references/runtime-execution.md`, `tests/test_runtime_execution_contract.py`
- New files: none
- Dependencies: none

#### Definition of Done
- [ ] The card's own reading returns `record_launch_has_a_guide_less_probe_branch: True` and `client_allocates_the_calls_inventory_when_absent: True`, control unchanged
- [ ] A guide-less probe context reaches the fake app-server in `tests/test_codex_thread.py` for both the probe turn and `--list-threads`
- [ ] The implementation report records one live `--list-threads exec` run through the CLI with a guide-less context (item 6, run by the orchestrator)
- [ ] `python3 -m unittest tests.test_launch_preconditions tests.test_codex_thread tests.test_runtime_execution_contract` exits 0
- [ ] Existing tests pass
- [ ] New tests cover the change
- [ ] Linting / CI passes

#### Edge cases
- A guide context that also says `task_class: probe` keeps the wave path: the guide, not the class, decides whether `declare` runs.
- The account's turn limit (`F-25`) blocks a probe *turn*, not `thread/list`; the live listing is recorded even while the limit holds.

#### Test scenarios
- **Unit:** probe context without `guide`/`calls` → recorded call, no declaration; guide context → unchanged path.
- **Integration:** the fake app-server listing through the CLI with a probe context.

#### Dependencies
- Blocked by: none
- Blocks: nothing

---

### IMPL-4: The tier default is `standard`, and `high` needs a recorded failure or a written architectural reason

**Source:** docs/audits/operator-findings-20260906-0828-round-8-boundary-package.md#OP-04
**Severity/Priority:** medium
**Workstream:** A — the planner's rules and the declare step
**Wave:** 1
**Reasoning tier:** standard
**Gate reader:** `tests/test_skill_behaviour.py`
**Test baseline:** `Ran 2944 tests in 313.9s across 59 modules (3 failed)`, `python3 tools/concurrent_test_run.py`, measured at `bc38681c020003c8422dbe54a01796a151b941a5`

#### Context

`impl-guide/SKILL.md` `## REASONING TIER AND CAPABILITY REQUIREMENTS` says "Default: `high` — when uncertain,
prefer the stronger tier". Round 7 tiered 12 of 14 cards `high`; both `standard` cards landed first time. The
operator's standing rule (`D-15`) is the opposite: the cheaper model at every rung unless a card repeats after a
recorded failure or is genuinely architectural.

#### Reading at guide time

`python3 -c "import pathlib,re;g=pathlib.Path('impl-guide/SKILL.md').read_text();i=g.index('## REASONING TIER');s=g[i:i+4000];print({'default_tier_is_standard':bool(re.search(r'Default:\s*'+chr(96)+'standard'+chr(96),s)),'high_needs_a_recorded_failure_or_an_architectural_reason':any(w in s for w in ('recorded '+chr(96)+'failed'+chr(96),'architectural reason')),'control_section_found':len(s)>1000})"` — run from the repository root.

Value at emission: ```{'default_tier_is_standard': False, 'high_needs_a_recorded_failure_or_an_architectural_reason': False, 'control_section_found': True}```

#### What to do

1. Rewrite the section's three assignment blocks and the default: **Default: `standard`**; `economy` when the card is
   well-specified mechanical work with an exact DoD and revert-checkable tests; `high` only when the card repeats one
   that recorded `failed` or `partial` in an earlier round, or the card's own triage line names the architectural
   change — a new shared mechanism other cards depend on, or a contract rewrite across modules. "Creates a pattern",
   "touches more than three files" and "redesigns a guard" alone do not select it. Name the promoted rung and the
   retry ladder of `references/runtime-execution.md` as the escalation path, so evidence buys the stronger model.
2. The reader in `tests/test_skill_behaviour.py` that pins this section pins the new default sentence and the two
   conditions for `high`; keep the payload target in view (`impl-guide/SKILL.md` is 39,825 B against 43,900 B).

#### Scope
- Files: `impl-guide/SKILL.md`, `tests/test_skill_behaviour.py`
- New files: none
- Dependencies: none

#### Definition of Done
- [ ] The card's own reading returns `default_tier_is_standard: True` and `high_needs_a_recorded_failure_or_an_architectural_reason: True`, control unchanged
- [ ] `python3 tools/skill_payload_budget.py` exits 0
- [ ] `python3 -m unittest tests.test_skill_behaviour` exits 0 apart from the context-budget figures the integration writer re-records
- [ ] Existing tests pass
- [ ] New tests cover the change
- [ ] Linting / CI passes

#### Edge cases
- Planning- and verification-related cards keep "never below `standard`"; the verifier's and reviewer's admission rung is not this section's business.
- A card with no recorded failure and no architectural line is `standard` even when its files are many.

#### Test scenarios
- **Unit:** the reader over the edited section → no defect; over the old text → the default sentence named.

#### Dependencies
- Blocked by: none
- Blocks: nothing

---

### IMPL-5: No test selector reads a lifecycle report as a guide — the exact path, and a sweep that names offenders

**Source:** docs/audits/operator-findings-20260906-0828-round-8-boundary-package.md#OP-05
**Source:** docs/audits/operator-findings-20260906-0418-boundary-package.md#OP-14
**Severity/Priority:** medium
**Workstream:** C — the selector sweep
**Wave:** 2
**Reasoning tier:** standard
**Gate reader:** `tests/test_falsifiable_card_contract.py`
**Test baseline:** `Ran 2944 tests in 313.9s across 59 modules (3 failed)`, `python3 tools/concurrent_test_run.py`, measured at `bc38681c020003c8422dbe54a01796a151b941a5`

#### Context

`DoDBulletScopeTests.test_every_card_of_this_rounds_own_guide_is_readable` selects its guide by the glob
`operator-findings-20260906-0418-boundary-package-impl-guide-*.md`, excluding only `verify-report`; `-` sorts
before `.`, so the round's implementation report sorts first and is read as the guide (`F-30`). The whole-tree
verdict was true at `I4` and false one commit later. `OP-14` of round 7 closes here: the DoD rule it asked for is
delivered and verified except for this selector, which this card re-measures.

#### Reading at guide time

`python3 -c "import pathlib,re;t=pathlib.Path('tests/test_falsifiable_card_contract.py').read_text();ts=list(pathlib.Path('tests').glob('test_*.py'));sweep=any(re.search(r'def test_[a-z_]*'+w+'[a-z_]*glob',p.read_text()) for p in ts for w in ('lifecycle','selector'));print({'impl14_selector_is_the_exact_guide_path':'boundary-package-impl-guide-*.md' not in t and 'boundary-package-impl-guide-20260906-0421.md' in t,'a_reader_sweeps_test_selectors_that_glob_lifecycle_paths':sweep,'control_glob_present_today':'boundary-package-impl-guide-*.md' in t})"` — run from the repository root.

Value at emission: ```{'impl14_selector_is_the_exact_guide_path': False, 'a_reader_sweeps_test_selectors_that_glob_lifecycle_paths': False, 'control_glob_present_today': True}```

#### What to do

1. The selector names the exact guide path `docs/impl-guides/operator-findings-20260906-0418-boundary-package-impl-guide-20260906-0421.md`.
2. A new `TestCase` in `tests/test_falsifiable_card_contract.py` sweeps every `tests/test_*.py` for a `glob(` or
   `rglob(` call whose pattern reaches `docs/impl-guides` or `docs/audits` and does not exclude both `impl-report`
   and `verify-report` (an exclusion is a substring test on the name, a `-` prefix in the pattern, or an exact path);
   it names each offender by file and line and passes only when the list is empty. Its own text and fixtures are excluded by construction.
3. `IMPL-14`'s DoD is re-measured by this card: `python3 -m unittest tests.test_falsifiable_card_contract.DoDBulletScopeTests` exits 0 at the round's implementation-report commit, not only at its result commit.

#### Scope
- Files: `tests/test_falsifiable_card_contract.py`
- New files: none
- Dependencies: none

#### Definition of Done
- [ ] The card's own reading returns `impl14_selector_is_the_exact_guide_path: True` and `a_reader_sweeps_test_selectors_that_glob_lifecycle_paths: True`, control unchanged
- [ ] The sweep names the round-7 glob when run over the base commit's text (a fixture copy) and passes over the edited tree
- [ ] `python3 -m unittest tests.test_falsifiable_card_contract` exits 0
- [ ] Existing tests pass
- [ ] New tests cover the change
- [ ] Linting / CI passes

#### Edge cases
- A glob under `docs/impl-guides` that excludes both suffixes is admitted; a glob that excludes one is an offender.
- The sweep reads test modules as text and never imports them.

#### Test scenarios
- **Unit:** the sweep over a fixture module with the round-7 glob → one offender; over the edited module → none.

#### Dependencies
- Blocked by: none
- Blocks: nothing

---

## New Patterns This Guide Introduces

| Pattern | Created by | Location | Used by |
|---------|-----------|----------|---------|
| Guide-less probe context | IMPL-3 | `tools/launch_preconditions.py`, `tools/codex_thread.py` | every probe and listing recipe |
| Alias refusal at declare time | IMPL-2 | `tools/round_evidence.py` | every Claude-harness declaration |
| Lifecycle-selector sweep | IMPL-5 | `tests/test_falsifiable_card_contract.py` | every test module |

**Note:** Cards that CREATE patterns must be implemented BEFORE cards that USE them. The execution plan below reflects this.

---

## Execution plan

Resolve runtime and workspace mode per `references/runtime-execution.md`. Compose by ownership and
dependencies first; split by tier/profile only when the launch call requires it. All waves remain
inside this guide's initial `/start-impl` attempt and do not consume `delivery_round`. That
attempt's fresh verify completes one round; a dirty exact repair starts the next one. Each agent
owns its listed files, and no agent line carries a tier range.

### Guide execution wave 1 (parallel)
- **Agent 1 — Workstream A: the planner's rules and the declare step** — IMPL-1, IMPL-2, IMPL-4 — files: `impl-guide/SKILL.md`, `tools/round_evidence.py`, `tests/test_round_evidence.py`, `tests/test_skill_behaviour.py` — complexity: M — reasoning: standard
- **Agent 2 — Workstream B: the guide-less probe** — IMPL-3 — files: `tools/launch_preconditions.py`, `tools/codex_thread.py`, `tests/test_launch_preconditions.py`, `tests/test_codex_thread.py`, `references/runtime-execution.md`, `tests/test_runtime_execution_contract.py` — complexity: L — reasoning: high

### Guide execution wave 2 (sequential; after wave 1)
- Relation forced by: a card's test reads files it does not own — `IMPL-5`'s sweep reads every `tests/test_*.py`, four of which wave 1 rewrites, so it runs against final text.
- **Agent 3 — Workstream C: the selector sweep** — IMPL-5 — requires: Workstream A, Workstream B — files: `tests/test_falsifiable_card_contract.py` — complexity: M — reasoning: standard

### Integration (after the last wave) — the integration writer
- Re-record the context budget (`python3 <resolved-toolkit>/tools/context_budget_rerecord.py apply`, then `check`), run `./install.sh`, take the whole-tree verdict and diff its record-set block against the previous integration commit's, run the live `--list-threads exec` reading for `IMPL-3` (item 6) and record it in the implementation report, and close each wave through `tools/codex_wave.py close` and `close --integration` when the wave ran on Codex.

| Guide execution wave | Agents | Cards | Complexity | Reasoning | Start profile | Dependencies | Target repository | Fast lane | Wave lane | Full lane |
|-------|--------|-------|------------|-----------|---------------|---------------|--------------------|-----------|-----------|-----------|
| 1 | 2 | 4 | L | standard, high | default | none | `/Users/botmateusz/workspaces/claude/claude-skills` | `full — references/gate-depth.md admits no gate point below full` | `full — references/gate-depth.md admits no gate point below full` | `python3 tools/concurrent_test_run.py` |
| 2 | 1 | 1 | M | standard | default | wave 1 | `/Users/botmateusz/workspaces/claude/claude-skills` | `full — references/gate-depth.md admits no gate point below full` | `full — references/gate-depth.md admits no gate point below full` | `python3 tools/concurrent_test_run.py` |

The three lane cells are the target repository's own declaration, read rather than invented:
`references/gate-depth.md` admits no gate point below `full` for this repository, so both shallower
lanes record `full` with that reason, and the full lane is the published runner.

## Handoff
- Source: `docs/audits/operator-findings-20260906-0828-round-8-boundary-package.md`
- Scope: `docs/audits/operator-findings-20260906-0828-round-8-boundary-package.md#OP-01`, `docs/audits/operator-findings-20260906-0828-round-8-boundary-package.md#OP-02`, `docs/audits/operator-findings-20260906-0828-round-8-boundary-package.md#OP-03`, `docs/audits/operator-findings-20260906-0418-boundary-package.md#OP-12`, `docs/audits/operator-findings-20260905-1225-convergence-provenance-and-the-binary.md#OP-04`, `docs/audits/operator-findings-20260906-0828-round-8-boundary-package.md#OP-04`, `docs/audits/operator-findings-20260906-0828-round-8-boundary-package.md#OP-05`, `docs/audits/operator-findings-20260906-0418-boundary-package.md#OP-14`
- State: `planned`
- Evidence: `uncommitted`
- Next: `/start-impl docs/impl-guides/operator-findings-20260906-0828-round-8-boundary-package-impl-guide-20260906-0836.md`
