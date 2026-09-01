# Outcome Review — operator-findings-20260831-1034-phase-machine-standalone-continuation

## Review moment
- **Date:** 2026-08-31 18:32:53
- **Branch:** wip/20260830-2116-learning-ingest
- **Commit:** `42dc4a3f15ffeed8271c4a4e124f6dd16b34b1ec` — docs: verify the merged-review-v4 round-1 delivery [IMPL-01, IMPL-02, IMPL-03]
- **Source report:** `docs/audits/operator-findings-20260831-1034-phase-machine-standalone-continuation.md`
- **Closing report:** `docs/impl-guides/merged-review-v4-impl-guide-20260831-1102-verify-report-20260831-1733.md`
- **Guide:** `docs/impl-guides/merged-review-v4-impl-guide-20260831-1102.md` — read from the closing report's `## Handoff` `Source:` field, which names it first of three
- **Findings:** 1 in source — 1 measured, 0 excluded
- **Reviewer:** Claude (outcome-review skill)
- **Toolkit version:** 12.0.1
- **Protected admission:** `direct-protected-admission-v1`; resolved_model `claude-opus-5`, resolved_effort `xhigh`, expected_base `42dc4a3f15ffeed8271c4a4e124f6dd16b34b1ec`, no_history_run_id `ae2524174bd903d29`, execution_owner `execution:ae2524174bd903d29`, verdict_owner `verdict:ae2524174bd903d29`. task_class `outcome measurement`; route `standard/promoted`; authority `final`; capability domain-capable; reasoning_tier and required_reasoning_tier both `max(standard/promoted, strongest closing rung)`; start_profile `default`; workspace_mode shared target checkout, no probe checkout allocated. started_head = recovered_head = head = expected_base = `42dc4a3f15ffeed8271c4a4e124f6dd16b34b1ec`, so no fast-forward was needed; head_tree = index_tree = `93b99d1edfe348e937189e05e830199f7c1496ac`; staged_paths, tracked_worktree_diff and untracked_paths all empty at admission; canonical_cwd `/private/tmp/claude-skills-learning-ingest-20260830-continuation`; worktree_git_dir `/Users/botmateusz/workspaces/claude/claude-skills/.git/worktrees/claude-skills-learning-ingest-20260830-continuation`. no_history_semantic_inputs: this brief's ordered invocation and the ordered path tuple (docs/audits/operator-findings-20260831-1034-phase-machine-standalone-continuation.md, docs/impl-guides/merged-review-v4-impl-guide-20260831-1102-verify-report-20260831-1733.md, docs/impl-guides/merged-review-v4-impl-guide-20260831-1102.md) plus `references/untrusted-content.md` and the ban on implementation reasoning. writer_terminal_evidence: one duplicate-free writer `a78cff209df1e368a`, terminal_state `complete`, joined_at `2026-08-31T14:30:57.014Z` strictly before admission_started_at `2026-08-31T16:19:11.870Z`, final_head `42dc4a3f15ffeed8271c4a4e124f6dd16b34b1ec`, workspace_closeout `clean`. fallback none; escalation none.
- **Routing receipt:** source/open set — `python3 references/finding_guard.py open --root .` printed `open findings: 129 / 819`, and `docs/audits/operator-findings-20260831-1034-phase-machine-standalone-continuation.md#OP-01` is absent from it, so the source report's only finding is closed. Route/authority/capability/rung as above. Expected base and started HEAD `42dc4a3f15ffeed8271c4a4e124f6dd16b34b1ec`; workspace the shared target checkout. execution_owner `execution:ae2524174bd903d29`; verdict_owner `verdict:ae2524174bd903d29`. No fallback and no escalation fired.
- **Cost vector:** tokens `unavailable` — the runtime exposes no per-invocation token counter to this agent; money `unavailable` for the same reason and never estimated; wall clock 2026-08-31 18:19:09Z admission to 18:32:53 local at report writing, one serial critical path with no parallel launch; coordination 0 sub-agent launches, 0 handoffs, 0 waits, 0 retries, 1 reader (this agent). Local counts: 1 finding measured, 1 `Read how` re-run, 2 independently authored probes (one end-to-end rehydration driver, one falsification), 1 real test module run against a mutated copy, 0 managed probe worktrees allocated, 0 aborted actions. Prompt/context bytes: 95,266 B on this skill's mandatory invocation path, derived live from `tests.test_skill_behaviour.invocation_bytes("outcome-review")` at this commit; the `delivery` family maximum is a different figure owned by `tests/fixtures/skill-behaviour/context-budget.json`.

## Protected independent admission

```json
{"admission_started_at":"2026-08-31T16:19:11.870Z","admitted_writer_rows":[{"final_head":"42dc4a3f15ffeed8271c4a4e124f6dd16b34b1ec","joined_at":"2026-08-31T14:30:57.014Z","owner":"a78cff209df1e368a","terminal_state":"complete","workspace_closeout":"clean"}],"direct_launch_receipt":{"accepted_effort":"xhigh","accepted_model":"claude-opus-5","admitted_writer_owners":["a78cff209df1e368a"],"execution_owner":"execution:ae2524174bd903d29","expected_base":"42dc4a3f15ffeed8271c4a4e124f6dd16b34b1ec","issued_at":"2026-08-31T16:19:11.870Z","no_history_run_id":"ae2524174bd903d29","verdict_owner":"verdict:ae2524174bd903d29"},"schema":"direct-protected-admission-v1","verifier_resolved_effort":"xhigh","verifier_resolved_model":"claude-opus-5"}
```

Produced by the code-owned path `python tools/protected_runtime_record.py --runtime claude-code --native <this agent's receipt> --writer-native <the writer's receipt> --state <admitted state>` at exit 0, and revalidated by `python tools/protected_runtime_record.py --validate <record>` printing `valid` at exit 0. `admission_started_at` and every writer `joined_at` are the adapter's own derived values, not values I typed: my first reading of the receipt took `admission_started_at` from the first record's timestamp (`2026-08-31T16:19:09.786Z`) and the writer's `joined_at` from its terminal record (`2026-08-31T16:17:16.722Z`), and the producer refused both. The code owns those coordinates; this record carries what it derived.

## Measurements

| Finding | Class | Observable | Value at emission | Value now | Read how |
|---|---|---|---|---|---|
| `docs/audits/operator-findings-20260831-1034-phase-machine-standalone-continuation.md#OP-01` | C | whether the two package-identity contracts agree about the standalone sentinel | `{"continuation_identity": false, "terminal_context": true}` | `{"continuation_identity": true, "terminal_context": true}` at exit 0 — the value moved as the expected effect said | `python3 -c 'exec('"'"'import importlib.util,sys,json\ns=importlib.util.spec_from_file_location("pc","references/review-cycle-phase-contract.py")\npc=importlib.util.module_from_spec(s);sys.modules["pc"]=pc;s.loader.exec_module(pc)\nD=dict(goal_doc="docs/impl-guides/g-goal.md",goal_sha256="0"*64,first_guide="docs/impl-guides/g.md",severity_floor=pc.SeverityFloor.MEDIUM,start_profile="default",business_criterion_ids=("BC-1",))\ndef ok(f):\n try:\n  f(pc.STANDALONE_PARENT_CYCLE);return True\n except Exception:\n  return False\nprint(json.dumps({"continuation_identity":ok(lambda p:pc.ContinuationPackageIdentity(parent_cycle=p,**D)),"terminal_context":ok(lambda p:pc.TerminalPackageContext(parent_cycle=p,entry_guide="docs/impl-guides/g.md",**D))},sort_keys=True))\n'"'"')'` |

The reading moved, and the purpose behind it landed too. Two further readings, run now and authored
here rather than taken from any report, establish that:

- **The purpose landed.** An end-to-end driver built from the module's own dataclass definitions
  calls `DeliveryPhaseMachine.rehydrate_continuation` twice with configurations differing **only** in
  `parent_cycle`, and prints
  `{"parented_control": {"delivery_round": 1, "rehydrated": true}, "standalone": {"delivery_round": 1, "rehydrated": true}}`
  at exit 0. A standalone Goal package now rehydrates on exactly the terms a parented one does,
  which is what the finding asked for.
- **The observable cannot tell that.** Restoring the finding's own defect class in an isolated copy —
  one private unconditional `_exact_markdown_path(exact_terminal_context.parent_cycle, ...)` inside
  `rehydrate_continuation`, which is precisely the "any other consumer of `parent_cycle` makes the
  same unconditional assumption" case the finding's own `What to do` item 4 names — leaves the
  `Read how` above printing `{"continuation_identity": true, "terminal_context": true}` at exit 0,
  byte-identical to the value recorded as success, while the same end-to-end driver reports
  `"standalone": {"rehydrated": false, "error": "EvidenceViolation: injected private reader must be a repository-relative Markdown path"}`
  with the parented control still `true`. A third party following `Read how` and comparing it to
  `Value at emission` cannot decide from the two alone whether the effect landed, which is the
  operative admissibility clause in `references/review-lifecycle.md#expected-effects`.
- **The property is nonetheless guarded.** Against that same mutated tree,
  `python3 -m unittest tests.test_review_cycle_phase_contract.CycleAContinuationTests.test_standalone_and_parented_packages_rehydrate_alike`
  exits 1 with `FAILED (errors=1)`, raising from the injected line. Unmutated it exits 0. So the
  guide's end-to-end coverage requirement did land; the gap is confined to the finding's stated
  observable, not to the delivery and not to the suite.

Mutation was performed only on private copies under this session's scratchpad — the target
repository was never modified, so no managed probe worktree was allocated and `## Probe results` is
not a section this report's format carries. A first attempt at the mutated-tree test reading
symlinked `tests/`, and `Path(__file__).resolve()` followed the symlink back to the real repository,
so the test read the **unmutated** contract and passed: a green that measured nothing. It is recorded
here because the corrected run is the one above, and the discarded one is exactly the
non-measurement that reads like a success.

This table is **not** parsed by the lossless checker and mints no identity; the row above carries its
matching `EFF-01` row below.

## Excluded from measurement

No finding of the source report was excluded. The report emits exactly one finding, `OP-01`; it is
absent from `finding_guard.py open`, and the closing report marks its card
`docs/impl-guides/merged-review-v4-impl-guide-20260831-1102.md#IMPL-01` `verified`, so it is measured above. 1 in source = 1 measured + 0 excluded.

## Findings

| ID | Class | Severity | Closed finding | Card | Problem | Recommendation |
|----|-------|----------|----------------|------|---------|----------------|
| EFF-01 | C | 💡 low | `docs/audits/operator-findings-20260831-1034-phase-machine-standalone-continuation.md#OP-01` | `docs/impl-guides/merged-review-v4-impl-guide-20260831-1102.md#IMPL-01` | The delivery is sound and the effect landed: standalone and parented packages rehydrate alike at this commit, and a real test reddens when that breaks. The defect is in the finding's expected effect, which observes only two constructors and never reaches `rehydrate_continuation` — the function the finding is actually about. Measured: restoring the finding's own defect class leaves the `Read how` printing the exact success value while standalone rehydration is refused, so the row cannot decide the question it names. | Re-emit with an observable that drives `rehydrate_continuation` end to end for a standalone package against a parented control differing only in `parent_cycle` — the shape `test_standalone_and_parented_packages_rehydrate_alike` already has — or record an operator decision. Do not edit `OP-01`: it is closed and immutable, and this row changes no earlier outcome. |

## Expected effects
| Finding | Observable | Read how | Value at emission |
|---|---|---|---|
| `docs/audits/outcome-review-operator-findings-20260831-1034-phase-machine-standalone-continuation-20260831-1832.md#EFF-01` | the source finding carries an admissible expected effect | re-run this skill's admissibility check | inadmissible |

A finding with no admissible expected effect is a defect of the finding, per
`references/review-lifecycle.md`. The repair locus is a **future** re-emission — a new source
report, which is mutable — never an edit of the committed `OP-01`, which this row observes only as
baseline.

## Next step

`/impl-guide docs/audits/outcome-review-operator-findings-20260831-1034-phase-machine-standalone-continuation-20260831-1832.md`

## Handoff
- Source: `docs/audits/operator-findings-20260831-1034-phase-machine-standalone-continuation.md`, `docs/impl-guides/merged-review-v4-impl-guide-20260831-1102-verify-report-20260831-1733.md`
- Scope: `EFF-01`
- State: `reviewed`
- Evidence: `42dc4a3f15ffeed8271c4a4e124f6dd16b34b1ec`; the source row's `Read how` re-run verbatim printed `{"continuation_identity": true, "terminal_context": true}` at exit 0; an independently authored end-to-end `rehydrate_continuation` driver printed both arms `rehydrated: true` at exit 0; the same `Read how` printed that identical success value against a copy carrying the finding's own defect class while the end-to-end driver refused the standalone arm; `python3 -m unittest tests.test_review_cycle_phase_contract.CycleAContinuationTests.test_standalone_and_parented_packages_rehydrate_alike` exits 0 unmutated and 1 against that copy
- Next: `/impl-guide docs/audits/outcome-review-operator-findings-20260831-1034-phase-machine-standalone-continuation-20260831-1832.md`
