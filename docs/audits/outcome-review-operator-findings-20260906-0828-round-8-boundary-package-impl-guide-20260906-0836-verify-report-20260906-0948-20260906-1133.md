*plumbrule v12.0.1*

# Outcome Review — the round-8 boundary package's verification report

## Review moment
- **Date:** 2026-09-06 11:33:34 +0200
- **Branch:** main
- **Commit:** `8551ddef037d0a81f1dca3cceb33cf64786ca22e` — verify: round 9 — both target-IV cards verified by a fresh verifier; two target IVs emitted (the source's own moved negative control, the reader's pinned call sites)
- **Source report:** `docs/impl-guides/operator-findings-20260906-0828-round-8-boundary-package-impl-guide-20260906-0836-verify-report-20260906-0948.md`
- **Closing report:** `docs/impl-guides/operator-findings-20260906-0828-round-8-boundary-package-impl-guide-20260906-0836-verify-report-20260906-0948-impl-guide-20260906-1013-verify-report-20260906-1118.md`
- **Guide:** `docs/impl-guides/operator-findings-20260906-0828-round-8-boundary-package-impl-guide-20260906-0836-verify-report-20260906-0948-impl-guide-20260906-1013.md` — read from the closing report's `## Handoff` `Source:` field, never assumed. That field lists three entries: this guide, the implementation report `…-impl-report-20260906-1051.md`, and the literal `none`. Exactly one guide is named, so no disambiguation was needed.
- **Findings:** 2 in source — 2 measured, 0 excluded
- **Reviewer:** Claude (outcome-review skill), a freshly launched no-history sub-agent with no history of the implementation or its verification
- **Toolkit version:** 12.0.1 — resolved through the skill's own `references/version-display.md` real path (`Path(__file__).resolve().parents[1] / "version.txt"`), not from the working directory
- **Protected admission:** `task_class=outcome measurement`; `route=direct fresh no-history sub-agent on the Claude Code harness, reading the shared primary checkout; no delegated runtime, no probe worktree`; `authority=final`; `capability=independent effect measurement over Python and Markdown lifecycle artifacts in this repository`; `reasoning_tier=final` / `claude-opus-5` at `xhigh`; `required_reasoning_tier=max(standard/promoted, strongest closing rung)` — the closing report's own verifier ran `final`/`promoted`, `claude-opus-5`/`xhigh`, so the floor is that rung and this run meets it exactly, never below and never `economy`; `start_profile=default` (the guide's own `Start profile`); `resolved_model=claude-opus-5`; `resolved_effort=xhigh`; `workspace_mode=shared primary checkout, read-only except this report`; `expected_base=8551ddef037d0a81f1dca3cceb33cf64786ca22e`; `started_head=8551ddef037d0a81f1dca3cceb33cf64786ca22e`; `recovered_head=8551ddef037d0a81f1dca3cceb33cf64786ca22e` (equal to `expected_base`, so nothing fast-forwarded); `canonical_cwd=/Users/botmateusz/workspaces/claude/claude-skills`; `worktree_git_dir=/Users/botmateusz/workspaces/claude/claude-skills/.git`; `head=8551ddef037d0a81f1dca3cceb33cf64786ca22e`; `head_tree=517f38028f37648efe0de43003afde463acbf230`; `index_tree=517f38028f37648efe0de43003afde463acbf230` (equal); `staged_paths=[]`; `tracked_worktree_diff=[]`; `untracked_paths=[]` — all three empty at admission, from `git diff --cached --name-only`, `git diff --name-only` and `git ls-files --others --exclude-standard`; `no_history_run_id=a8769eb76638289b3`; `no_history_semantic_inputs=` this run's own launch brief — the ordered invocation (`outcome-review`, source report, closing report), the complete ordered path tuple it names, the `references/untrusted-content.md` rule and the ban on reading implementation meaning before admission — carried in this run's own native record and in no other; `mechanical_launch_envelope=` the `direct_launch_receipt` in the fence below, whose `issued_at` `2026-09-06T09:28:35.320Z` exactly equals `admission_started_at`; `writer_terminal_evidence=` two duplicate-free writers, `ae2adc194552e4504` (`complete`, `clean`, `4759a90c…` → `a899ae58…`, cards `IMPL-1`, `IMPL-2`) and `orchestrator:integration` (`complete`, `clean`, `8b741ec1…` → `8551ddef…`), both joined strictly before `admission_started_at`; `execution_owner=outcome-reviewer:a8769eb76638289b3`; `verdict_owner=outcome-reviewer:a8769eb76638289b3` (a direct fresh protected verifier may execute; neither owner is a writer); `fallback=none fired`; `escalation=none fired`.
- **Routing receipt:** source `docs/impl-guides/operator-findings-20260906-0828-round-8-boundary-package-impl-guide-20260906-0836-verify-report-20260906-0948.md`; closing report `docs/impl-guides/operator-findings-20260906-0828-round-8-boundary-package-impl-guide-20260906-0836-verify-report-20260906-0948-impl-guide-20260906-1013-verify-report-20260906-1118.md`; open set re-derived here by `python3 references/finding_guard.py open --root .` → `open findings: 175 / 1051`, exit 0, 180 lines, containing neither `#IV-01` nor `#IV-02` of the source report. Task class `outcome measurement`, route direct fresh no-history sub-agent, authority `final`, capability `claude-opus-5`/`xhigh` accepted by the launch call and retained in this run's own native record, rung `final` (≥ `standard`/`promoted` and ≥ the closing rung `final`/`promoted`). Expected base `8551ddef…`; started HEAD `8551ddef…` (equal, no fast-forward); workspace the shared primary checkout, read-only except this report; execution owner and verdict owner both `outcome-reviewer:a8769eb76638289b3`; no fallback and no escalation fired.
- **Concurrent-pair collisions:** `0 collisions` — Step 6's output verbatim, run against the guide above and the round range `3c56408..d385ed7d2d880d0d32ea368d5ee23945c5dd8507`. It is a measurement and not `unmeasurable`: the plan's per-wave agent card tags parsed, wave 1 yielding one agent carrying `IMPL-1, IMPL-2`. What that measurement can and cannot say is set out in `## Round-completion reading`.
- **Cost vector:** tokens — read from this run's own native record, not estimated: 138 uncached input, 296,715 cache-creation input, 8,412,571 cache-read input, 11,307 output, summed over the 69 of 156 records carrying a `usage` object at the time this line was written. Money — `unavailable`, not estimated; this runtime records no pricing in the native record. Wall clock — first record `2026-09-06T09:28:33.029Z` to this line, 5 minutes. Coordination — 0 sub-agent launches, 0 handoffs, 0 retries, 0 delegated runtimes, 0 probe worktrees, 0 background commands. Local counts — 1 `finding_guard.py open` run, 2 published `Read how` re-runs, 2 declared negative controls re-executed, 4 corroborating structural reads, 1 Step 6 reading, 3 admission commands (`admitted-state`, `--state`, `--validate`). Prompt/context bytes — the launch brief for this run is 3,474 B; this run's own native record measured 426,881 B at the time this line was written.

### Recomputed admission record, verbatim tool output

Derived here and copied from no report. `python3 tools/round_evidence.py admitted-state --root .
--collected <the orchestrator's collection> --runtime claude --native <this run's own native
record> --execution-owner outcome-reviewer:a8769eb76638289b3 --verdict-owner
outcome-reviewer:a8769eb76638289b3 --output <state>` exited 0; its output was passed **unchanged**
to `python3 tools/protected_runtime_record.py --runtime claude --native <the same native record>
--state <state>`, which exited 0 and printed the object below; `python3
tools/protected_runtime_record.py --validate <that object>` printed `valid` and exited 0. No
coordinate was hand-typed.

```json
{"admission_started_at":"2026-09-06T09:28:35.320Z","admitted_writer_rows":[{"final_head":"a899ae58815968dd1e48577a7921f4efeb0187f5","joined_at":"2026-09-06T08:38:28.785004+00:00","owner":"ae2adc194552e4504","terminal_receipt":{"actual_changed_paths":["impl-guide/SKILL.md","tests/test_falsifiable_card_contract.py","tests/test_skill_behaviour.py"],"cards":["IMPL-1","IMPL-2"],"collector_status":"normal","expected_base":"4759a90c7dc72718d315b46c7554d9c1d52d31ac","final_head":"a899ae58815968dd1e48577a7921f4efeb0187f5","owner":"ae2adc194552e4504","schema":"worker-terminal-receipt-v1","terminal_state":"complete","workspace_closeout":"clean"},"terminal_state":"complete","workspace_closeout":"clean"},{"final_head":"8551ddef037d0a81f1dca3cceb33cf64786ca22e","joined_at":"2026-09-06T09:28:18.592924+00:00","owner":"orchestrator:integration","terminal_receipt":{"actual_changed_paths":["docs/cycle-state/review-cycle-delivery-20260904-2130-stages-20260904-2130.md","docs/cycle-state/worker-reports/round9-wave1-agent1-workstream-A.md","docs/impl-guides/operator-findings-20260906-0828-round-8-boundary-package-impl-guide-20260906-0836-verify-report-20260906-0948-impl-guide-20260906-1013-impl-report-20260906-1051.md","docs/impl-guides/operator-findings-20260906-0828-round-8-boundary-package-impl-guide-20260906-0836-verify-report-20260906-0948-impl-guide-20260906-1013-verify-report-20260906-1118.md","tests/fixtures/skill-behaviour/context-budget.json"],"cards":[],"collector_status":"normal","expected_base":"8b741ec126718309ead9a09450b5a5c6b9ea71dd","final_head":"8551ddef037d0a81f1dca3cceb33cf64786ca22e","owner":"orchestrator:integration","schema":"worker-terminal-receipt-v1","terminal_state":"complete","workspace_closeout":"clean"},"terminal_state":"complete","workspace_closeout":"clean"}],"direct_launch_receipt":{"accepted_effort":"xhigh","accepted_model":"claude-opus-5","admitted_writer_owners":["ae2adc194552e4504","orchestrator:integration"],"execution_owner":"outcome-reviewer:a8769eb76638289b3","expected_base":"8551ddef037d0a81f1dca3cceb33cf64786ca22e","issued_at":"2026-09-06T09:28:35.320Z","no_history_run_id":"a8769eb76638289b3","verdict_owner":"outcome-reviewer:a8769eb76638289b3"},"schema":"direct-protected-admission-v1","verifier_resolved_effort":"xhigh","verifier_resolved_model":"claude-opus-5"}
```

The writer union reaches this checkout's HEAD by proof rather than assertion, and the tool checked
it: writer `ae2adc194552e4504` ran `4759a90c…` → `a899ae58…` in its own workspace and the
orchestrator cherry-picked that commit onto the primary as `8b741ec1…`; `orchestrator:integration`
ran `8b741ec1…` → `8551ddef…`. Re-measured here, `git merge-base --is-ancestor` answers yes for
`4759a90c…`, `8b741ec1…` and `8551ddef…` against HEAD and no for `a899ae58…`, which is exactly the
cherry-pick shape the direct-admission contract admits — and `produce_record` accepted the union,
which it refuses when either provenance half fails.

## Measurable set

`python3 references/finding_guard.py open --root .` exited 0 and printed `open findings: 175 / 1051`
over 180 lines. Grepping that table for the source report's own path returns two rows, and **both
belong to the closing report**, not to the source:

```text
| unplanned | 2026-09-06 | ⚠️ med. | `…-verify-report-20260906-0948-impl-guide-20260906-1013-verify-report-20260906-1118.md#IV-01` | no guide |
| unplanned | 2026-09-06 | ⚠️ med. | `…-verify-report-20260906-0948-impl-guide-20260906-1013-verify-report-20260906-1118.md#IV-02` | no guide |
```

Neither `…-verify-report-20260906-0948.md#IV-01` nor `…#IV-02` appears anywhere in the open set, so
both are closed and both are in the measurable set. The source report emits exactly those two
findings — `grep '^| IV-'` over it returns two rows and no other finding table exists in it.

| Card | Closes | Closing report's outcome |
|---|---|---|
| `docs/impl-guides/operator-findings-20260906-0828-round-8-boundary-package-impl-guide-20260906-0836-verify-report-20260906-0948-impl-guide-20260906-1013.md#IMPL-1` | `docs/impl-guides/operator-findings-20260906-0828-round-8-boundary-package-impl-guide-20260906-0836-verify-report-20260906-0948.md#IV-01` | verified |
| `docs/impl-guides/operator-findings-20260906-0828-round-8-boundary-package-impl-guide-20260906-0836-verify-report-20260906-0948-impl-guide-20260906-1013.md#IMPL-2` | `docs/impl-guides/operator-findings-20260906-0828-round-8-boundary-package-impl-guide-20260906-0836-verify-report-20260906-0948.md#IV-02` | verified |

The card-to-finding map is the guide's own `**Source:**` line under each card heading (lines 54 and
113), read from the guide the closing report's Handoff names. Neither card is `partial`, `failed`,
`blocked` or `not checked`, and neither closure is an operator `rejected` decision row, so nothing
in the source report is excluded. 2 measured, 0 excluded, reconciling against the source's 2.

## Admissibility of the two `Read how` cells

Both rows were judged against the rubric in `references/review-lifecycle.md#expected-effects`, as
written, and both are **admissible**:

- Each names an observable a third party can read without the finding's prose, each `Read how` is
  one exact command runnable from the repository root, and each `Value at emission` is comparable to
  what the command returns.
- None of the four inadmissible shapes is present: no absolute line range, no single spelling of a
  call standing in for behaviour, no whole-graph count, and no literal `|` in any cell. Neither
  command writes an alternation as `\|`; `IV-01` escapes parentheses only, and `IV-02` alternates
  through a Python tuple `('key', 'moved')`, which is the form the rubric asks for.
- Each observable has a mutable post-emission locus — `tests/test_falsifiable_card_contract.py`,
  `tests/test_skill_behaviour.py`, `impl-guide/SKILL.md` — so neither is a committed lifecycle
  artifact read as its own sole observable.
- Each declares its proxy and names a negative control with the control's recorded result.

One measured caveat, recorded because it is a reading and not an impression. The shipped machine
reader for that last bullet, `proxy_declaration_defect` in `tests/test_falsifiable_card_contract.py`,
partitions the declaration on the Unicode arrow `→`, and both source cells write the ASCII `->`. Run
here over the two cells it returns, for each, ``reaches its observable through a proxy without
declaring it as `proxy: {what it matches}; negative control: {named input} → {result}` ``. That is a
glyph mismatch, not a rubric failure: the declaration is present, names what the reading matches,
names the substituted input and records its result, and — decisively — both readings ran verbatim
and discriminated. Nothing feeds committed reports to that reader either; its only non-synthetic
subject is the worked block inside `references/review-lifecycle.md` itself (`tests/test_falsifiable_card_contract.py:3518`),
and the rule is prospective by its author's decision. So neither row is class C. See
`## Out of scope, named` for where the forward-looking half of that observation belongs.

## Measurements

| Finding | Class | Observable | Value at emission | Value now | Read how |
|---|---|---|---|---|---|
| `docs/impl-guides/operator-findings-20260906-0828-round-8-boundary-package-impl-guide-20260906-0836-verify-report-20260906-0948.md#IV-01` | `achieved` | whether the shipped `lifecycle_glob_selector_offenders` still admits a single-selection wildcard glob over `docs/impl-guides` that names neither report suffix, and how many such call sites `tests/test_skill_behaviour.py` still carries | ``{'sweep_admits_a_single_selection_lifecycle_glob': True, 'live_single_selection_sites': 2}`` | ``{'sweep_admits_a_single_selection_lifecycle_glob': False, 'live_single_selection_sites': 0}`` | the row's own command, extracted from the report's bytes and run verbatim from the repository root, exit 0 — reproduced in full below |
| `docs/impl-guides/operator-findings-20260906-0828-round-8-boundary-package-impl-guide-20260906-0836-verify-report-20260906-0948.md#IV-02` | `achieved` | whether `impl-guide/SKILL.md` requires a guide-time reading's control key to read something outside the card's own scope, and whether any reader in `tests/` flags a control key the card's own repair moves | ``{'impl_guide_requires_a_control_key_the_repair_cannot_move': False, 'a_reader_flags_a_control_key_the_repair_moves': False}`` | ``{'impl_guide_requires_a_control_key_the_repair_cannot_move': True, 'a_reader_flags_a_control_key_the_repair_moves': True}`` | the row's own command, extracted from the report's bytes and run verbatim from the repository root, exit 0 — reproduced in full below |

Both rows are `achieved`, which is the one class with nothing to carry forward, so neither mints an
`EFF-nn` row and neither is lost work.

### The two commands and their output, verbatim

Each command was extracted programmatically from the source report's own bytes — the third cell of
its `## Expected effects` row, unwrapped from its double-backtick fence — and run through the shell
from the repository root. No value below was taken from the implementation report, the guide, or the
closing report.

`IV-01`:

```text
python3 -c "import sys,re,pathlib;sys.path.insert(0,'.');from tests.test_falsifiable_card_contract import lifecycle_glob_selector_offenders as f;s='guide = next((root / '+chr(34)+'docs/impl-guides'+chr(34)+').glob('+chr(34)+'*impl-guide*.md'+chr(34)+'))';t=pathlib.Path('tests/test_skill_behaviour.py').read_text();print({'sweep_admits_a_single_selection_lifecycle_glob':f([('f.py',s)])==[],'live_single_selection_sites':len(re.findall(r'next\(\(root / .docs/impl-guides.\)\.glob\(',t))})"
exit 0
{'sweep_admits_a_single_selection_lifecycle_glob': False, 'live_single_selection_sites': 0}
```

`IV-02`:

```text
python3 -c "import pathlib,re;g=pathlib.Path('impl-guide/SKILL.md').read_text();ts=sorted(pathlib.Path('tests').glob('test_*.py'));print({'impl_guide_requires_a_control_key_the_repair_cannot_move':bool(re.search(r'control[^.]{0,200}outside the card',g,re.I)),'a_reader_flags_a_control_key_the_repair_moves':any(any(re.search(r'def (test_)?[a-z_]*control[a-z_]*'+w+r'[a-z_]*\(',p.read_text()) for w in ('key','moved')) for p in ts)})"
exit 0
{'impl_guide_requires_a_control_key_the_repair_cannot_move': True, 'a_reader_flags_a_control_key_the_repair_moves': True}
```

### What the two `True` values in `IV-02` actually match

Both keys of `IV-02` are declared proxies, so the value alone would be a weak reading. Re-run here
with the matches printed rather than reduced to a boolean, the first key matches the span
`'control` must read something\noutside the card'` in `impl-guide/SKILL.md`, and the second matches
three definitions, all in `tests/test_falsifiable_card_contract.py`:
`def control_key_scope_defects(`, `def test_a_control_key_reading_an_unrelated_reference_file_is_not_flagged(`
and `def test_impl_guide_documents_the_control_key_scope_rule(`. The reader named by the finding's
recommendation exists under its own name and is exercised by its own tests, so the `True` is
substantive rather than a name coincidence.

### The declared negative controls, re-executed now

Recorded because a control is part of the row and because one of them is the subject of an already
open finding. Re-executed here with the same substitutions the cells name:

- `IV-01`, `tests/test_goal_loop_contract.py` in place of the module →
  ``{'sweep_admits_a_single_selection_lifecycle_glob': False, 'live_single_selection_sites': 0}``.
  At emission this control read ``{… True, … 0}``. Its proxy key — `live_single_selection_sites`,
  the one key the substitution reaches — is `0` then and `0` now, so the control still does not
  match on the key it controls. The other key moved with the repair because the substitution cannot
  reach it: that key is computed from a hard-coded source string and the shipped reader. That
  residue is not a new observation here — it is exactly
  `docs/impl-guides/operator-findings-20260906-0828-round-8-boundary-package-impl-guide-20260906-0836-verify-report-20260906-0948-impl-guide-20260906-1013-verify-report-20260906-1118.md#IV-01`,
  which the closing report emitted and which is open in the graph now.
- `IV-02`, `references/version-display.md` in place of the skill and `tests/test_goal_loop_contract.py`
  alone in place of the corpus →
  ``{'impl_guide_requires_a_control_key_the_repair_cannot_move': False, 'a_reader_flags_a_control_key_the_repair_moves': False}``,
  byte-identical to the value recorded at emission. This control is unmoved and still discriminates
  on both keys.

## Excluded from measurement

| Finding | Reason | Evidence |
|---|---|---|
| — | none | both findings of the source report were measured; `python3 references/finding_guard.py open --root .` lists neither of them |

## Findings

| ID | Class | Severity | Closed finding | Card | Problem | Recommendation |
|----|-------|----------|----------------|------|---------|----------------|

No finding is emitted. The measurable set was non-empty and both of its members classified
`achieved`, so nothing carries forward. This is the `## Empty runs` "nothing needs repair" case and
**not** an empty eligible set: two measurements were made, and this report is the record of the
readings. `Scope:` is therefore `none` rather than a deferral row.

Nothing here closes, reopens or edits anything. `IV-01` and `IV-02` of the source report were
already closed by the independent verification; this report adds only the reading that their
purposes, and not merely their cards, landed. The two residues this round left — the source `IV-01`
row's negative control that could not reach one of its own keys, and the new reader's three pinned
subjects — are `#IV-01` and `#IV-02` of the **closing** report, both already open in the graph, and
both stay exactly where the graph has them.

## Expected effects
| Finding | Observable | Read how | Value at emission |
|---|---|---|---|

No rows are emitted because no finding is. A finding with no admissible expected effect is a defect
of the finding, per `references/review-lifecycle.md`; both rows measured this round were admissible
and both were re-read verbatim against the current tree.

## Legacy historical-only EFF proposal

Proposal only. It creates no lifecycle state, infers no operator consent, edits and reclassifies
nothing, writes no `## Finding decisions`, and stays out of Handoff Scope. Both refs below are still
listed by `finding_guard.py open` at this commit and both remain open until an operator confirms
otherwise in a later, separately timestamped decision report.

| Finding | Proposed action | Prospective guard | Independently verified by | Revisit when |
|---|---|---|---|---|
| `docs/audits/outcome-review-latest-changes-review-20260807-1305-20260807-1728.md#EFF-01` | operator may reject after explicit confirmation | `docs/impl-guides/operator-findings-20260807-1423-design-prototype-comment-controls-impl-guide-20260807-1423.md#IMPL-03` | `docs/impl-guides/operator-findings-20260807-1423-design-prototype-comment-controls-impl-guide-20260807-1423-verify-report-20260807-1643.md#IMPL-03` | the verified direct-change contract no longer rejects a fresh source finding whose `Read how` is manual-only |
| `docs/audits/outcome-review-latest-changes-review-20260807-1305-20260807-1728.md#EFF-02` | operator may reject after explicit confirmation | `docs/impl-guides/operator-findings-20260807-1423-design-prototype-comment-controls-impl-guide-20260807-1423.md#IMPL-03` | `docs/impl-guides/operator-findings-20260807-1423-design-prototype-comment-controls-impl-guide-20260807-1423-verify-report-20260807-1643.md#IMPL-03` | the verified direct-change contract no longer rejects non-English repository-facing prose in a fresh source report |

## Round-completion reading

Step 6's reading, run from the repository root against the guide the closing report's Handoff names
and the range this round was given:

```text
python3 - "docs/impl-guides/operator-findings-20260906-0828-round-8-boundary-package-impl-guide-20260906-0836-verify-report-20260906-0948-impl-guide-20260906-1013.md" "3c56408..d385ed7d2d880d0d32ea368d5ee23945c5dd8507"
0 collisions
```

That is a measurement, not `unmeasurable`: the plan's tags parsed, and `### Guide execution wave 1`
yielded one agent line carrying `IMPL-1, IMPL-2`.

It is also a **weak** measurement, and saying so is cheaper than a later reader over-reading it.
Wave 1 of this guide has exactly one agent, so the reading's `pairs` set — built from
`itertools.combinations(agents, 2)` across the agents of a wave — is empty by construction, and no
commit in any range could have produced a nonzero count. `IMPL-1` and `IMPL-2` ran in **sequence in
one agent**, which the skill's own text excludes from the concurrent-pair definition, so `0
collisions` here is a correct answer to a question this round's packing could not fail. It should
not be read as evidence that a two-agent wave would have been safe. The contrast is close at hand:
the same reading over round 8's five-card, multi-agent plan returned `3 collisions`.

The range covers rounds 8 and 9 up to `d385ed7d…` — `git log --oneline 3c56408..d385ed7d…` lists 14
commits including round 8's `f4c7c29` — so the round-8 commits were inside the log this reading
searched, and they still produced no hit, because the pairs came from this guide's single-agent
plan.

## Out of scope, named

- **A finding still open.** None of the source report's findings is open. The two open refs sharing
  this lineage belong to the closing report and are that report's to carry.
- **A finding closed by an operator `rejected` decision row.** There is none in this source report.
- **A card marked `not checked`, `partial`, `failed` or `blocked`.** There is none; both cards are
  `verified`.
- **Anything the finding was not about.** One observation was made while reading and is deliberately
  *not* an `EFF-nn` row: `proxy_declaration_defect` partitions a declared negative control on the
  Unicode arrow `→` and would flag any cell written with the ASCII `->`, while nothing points that
  reader at a committed or staged report — its only non-synthetic subject is the worked block inside
  `references/review-lifecycle.md`. That is a property of a gate reader's subject, not of either
  closed finding's effect, so it belongs to the lens that owns test-reader scope
  (`tests-review`/`pragmatic-review`) or to an operator-findings source report, and never to an
  effect row here. It is recorded so that the exclusion is visible rather than silent.

## Next step

`none`

## Handoff
- Source: `docs/impl-guides/operator-findings-20260906-0828-round-8-boundary-package-impl-guide-20260906-0836-verify-report-20260906-0948.md`, `docs/impl-guides/operator-findings-20260906-0828-round-8-boundary-package-impl-guide-20260906-0836-verify-report-20260906-0948-impl-guide-20260906-1013-verify-report-20260906-1118.md`
- Scope: `none`
- State: `reviewed`
- Evidence: `8551ddef037d0a81f1dca3cceb33cf64786ca22e`; the two `Read how` cells of the source report's `## Expected effects`, each extracted from that report's own bytes and run verbatim from the repository root, both exit 0, reproduced in full in `## Measurements` — `IV-01` `{'sweep_admits_a_single_selection_lifecycle_glob': False, 'live_single_selection_sites': 0}` against an emission value of `{True, 2}`, `IV-02` `{'impl_guide_requires_a_control_key_the_repair_cannot_move': True, 'a_reader_flags_a_control_key_the_repair_moves': True}` against an emission value of `{False, False}`; both declared negative controls re-executed with the substitutions their cells name; the corroborating reads naming the three `control`-matching definitions in `tests/test_falsifiable_card_contract.py` and the matched span in `impl-guide/SKILL.md`; `python3 references/finding_guard.py open --root .` → `open findings: 175 / 1051`, exit 0, listing neither source ref; the Step 6 reading over `3c56408..d385ed7d2d880d0d32ea368d5ee23945c5dd8507` → `0 collisions`; and the recomputed protected-admission envelope from `python3 tools/round_evidence.py admitted-state` → `python3 tools/protected_runtime_record.py --state` → `--validate` (`valid`), all exit 0, against a checkout whose `head_tree` and `index_tree` are both `517f38028f37648efe0de43003afde463acbf230` with all three dirty-path sets empty
- Next: `none`
