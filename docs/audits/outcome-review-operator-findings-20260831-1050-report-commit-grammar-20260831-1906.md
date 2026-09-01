# Outcome Review — operator-findings-20260831-1050-report-commit-grammar

## Review moment
- **Date:** 2026-08-31 19:06:12
- **Branch:** wip/20260830-2116-learning-ingest
- **Commit:** `9f744b2243a6d881aa665f25dbf4b76c723e6886` — docs: measure the phase-machine standalone-continuation outcome [EFF-01]
- **Source report:** `docs/audits/operator-findings-20260831-1050-report-commit-grammar.md`
- **Closing report:** `docs/impl-guides/merged-review-v4-impl-guide-20260831-1102-verify-report-20260831-1733.md`
- **Guide:** `docs/impl-guides/merged-review-v4-impl-guide-20260831-1102.md` — read from the closing report's `## Handoff` `Source:` field, which names it first of three
- **Findings:** 2 in source — 2 measured, 0 excluded
- **Reviewer:** Claude (outcome-review skill)
- **Toolkit version:** 12.0.1
- **Protected admission:** `direct-protected-admission-v1`; resolved_model `claude-opus-5`, resolved_effort `xhigh`, expected_base `9f744b2243a6d881aa665f25dbf4b76c723e6886`, no_history_run_id `a4600d2f3aa2b0fe3`, execution_owner `execution:a4600d2f3aa2b0fe3`, verdict_owner `verdict:a4600d2f3aa2b0fe3`. task_class `outcome measurement`; route `standard/promoted`; authority `final`; capability domain-capable; reasoning_tier and required_reasoning_tier both `max(standard/promoted, strongest closing rung)`; start_profile `default`; workspace_mode shared target checkout, no probe checkout allocated. started_head = recovered_head = head = expected_base = `9f744b2243a6d881aa665f25dbf4b76c723e6886`, so no fast-forward was needed; the base named in the launch brief, `42dc4a3f15ffeed8271c4a4e124f6dd16b34b1ec`, is the base of the first review in this chain and is confirmed an ancestor of this head by `git merge-base --is-ancestor`. head_tree = index_tree = `c8f17b0dd5abb44cdeecbafc48259bfb96f64b08`; staged_paths, tracked_worktree_diff and untracked_paths all empty at admission; canonical_cwd `/private/tmp/claude-skills-learning-ingest-20260830-continuation`; worktree_git_dir `/Users/botmateusz/workspaces/claude/claude-skills/.git/worktrees/claude-skills-learning-ingest-20260830-continuation`. no_history_semantic_inputs: this brief's ordered invocation and the ordered path tuple (docs/audits/operator-findings-20260831-1050-report-commit-grammar.md, docs/impl-guides/merged-review-v4-impl-guide-20260831-1102-verify-report-20260831-1733.md, docs/impl-guides/merged-review-v4-impl-guide-20260831-1102.md) plus `references/untrusted-content.md` and the ban on implementation reasoning. writer_terminal_evidence: one duplicate-free writer `ae2524174bd903d29`, terminal_state `complete`, joined_at `2026-08-31T16:19:09.786Z` strictly before admission_started_at `2026-08-31T16:55:36.587Z`, final_head `9f744b2243a6d881aa665f25dbf4b76c723e6886` — equal to this head, as required — workspace_closeout `clean`. fallback none; escalation none.
- **Routing receipt:** source/open set — `python3 references/finding_guard.py open --root .` printed `open findings: 130 / 820` at exit 0, and neither `…#OP-01` nor `…#OP-02` of the source report appears in it, so both findings are closed. Route/authority/capability/rung as above. Expected base and started HEAD `9f744b2243a6d881aa665f25dbf4b76c723e6886`; workspace the shared target checkout. execution_owner `execution:a4600d2f3aa2b0fe3`; verdict_owner `verdict:a4600d2f3aa2b0fe3`. No fallback and no escalation fired.
- **Cost vector:** tokens `unavailable` — the runtime exposes no per-invocation token counter to this agent; money `unavailable` for the same reason and never estimated; wall clock 2026-08-31 16:55:36Z admission to 19:06 local at report writing, one serial critical path with no parallel launch; coordination 0 sub-agent launches, 0 handoffs, 0 waits, 0 retries, 1 reader (this agent). Local counts: 2 findings measured, 2 `Read how` cells re-run verbatim, 2 independently authored falsification trees, 11 direct reader evaluations, 2 full runs of `tests.test_report_content_contract` (89.6 s and 101.0 s), 0 managed probe worktrees allocated, 0 aborted actions. Prompt/context bytes: 95,266 B on this skill's mandatory invocation path, derived live from `tests.test_skill_behaviour.invocation_bytes("outcome-review")` at this commit; the `delivery` family maximum is a different figure owned by `tests/fixtures/skill-behaviour/context-budget.json`.

## Protected independent admission

```json
{"admission_started_at":"2026-08-31T16:55:36.587Z","admitted_writer_rows":[{"final_head":"9f744b2243a6d881aa665f25dbf4b76c723e6886","joined_at":"2026-08-31T16:19:09.786Z","owner":"ae2524174bd903d29","terminal_state":"complete","workspace_closeout":"clean"}],"direct_launch_receipt":{"accepted_effort":"xhigh","accepted_model":"claude-opus-5","admitted_writer_owners":["ae2524174bd903d29"],"execution_owner":"execution:a4600d2f3aa2b0fe3","expected_base":"9f744b2243a6d881aa665f25dbf4b76c723e6886","issued_at":"2026-08-31T16:55:36.587Z","no_history_run_id":"a4600d2f3aa2b0fe3","verdict_owner":"verdict:a4600d2f3aa2b0fe3"},"schema":"direct-protected-admission-v1","verifier_resolved_effort":"xhigh","verifier_resolved_model":"claude-opus-5"}
```

Produced by the code-owned path `python tools/protected_runtime_record.py --runtime claude-code --native <this agent's receipt> --writer-native <the writer's receipt> --state <admitted state>` at exit 0, and revalidated by `python tools/protected_runtime_record.py --validate <record>` printing `valid` at exit 0. `admission_started_at` and the writer's `joined_at` are the adapter's own derived values, not values typed here: the launch brief directs `admission_started_at` to the first record's timestamp (`2026-08-31T16:55:34.220Z`), and the producer derives `2026-08-31T16:55:36.587Z` from the first record that carries a model. The code owns that coordinate; this record carries what it derived. The writer is the outcome reviewer that ran immediately before this one in the same workflow, and its `final_head` equals this head.

## Measurements

| Finding | Class | Observable | Value at emission | Value now | Read how |
|---|---|---|---|---|---|
| `docs/audits/operator-findings-20260831-1050-report-commit-grammar.md#OP-01` | C | whether each published report template shows the backticked full-SHA form its reader requires | `{"impl_verify_commit_backticked": false, "start_impl_result_commit_backticked": false}` | `{"impl_verify_commit_backticked": true, "start_impl_result_commit_backticked": true}` at exit 0 — the value moved, and the purpose landed, but the reading cannot decide either question | ``python3 -c 'import json,pathlib,re;t=pathlib.Path("impl-verify/SKILL.md").read_text(encoding="utf-8");s=pathlib.Path("start-impl/SKILL.md").read_text(encoding="utf-8");print(json.dumps({"impl_verify_commit_backticked":bool(re.search(r"^- \*\*Commit:\*\* `\{SHA\}",t,re.M)),"start_impl_result_commit_backticked":bool(re.search(r"\*\*Result commit:\*\* `",s))},sort_keys=True))'`` |
| `docs/audits/operator-findings-20260831-1050-report-commit-grammar.md#OP-02` | achieved | the failure count of the report-content contract module over the committed corpus | `FAILED (failures=5)` after `Ran 170 tests` | `FAILED (failures=3)` after `Ran 177 tests in 89.621s` — and the two grammar failures are the ones that left | `python3 -m unittest tests.test_report_content_contract 2>&1 &#124; tail -3` |

Neither `Read how` was transcribed. Both were extracted programmatically from the source report's own
`## Expected effects` cells: the `OP-01` command is 376 B, sha256
`8766f2963dc60fb01f988817aa3bce2c01cef07f67e88f0b863b46f9d5db5a2e`, and the `OP-02` command is the
cell's text with its `&#124;` escape unescaped to a real pipe, 69 B, sha256
`ea5f71ae1ac83bbc6b35f3bf90de442f2e5a35f5aef8c66f914c71d7f721ebcd`. Each was written to a file and
run with `bash <file>`.

### `OP-02` — why this is `achieved` and not a defect row

The observable is a module-wide count, which is the shape the rubric warns about, so it was not taken
at face value. Three further readings, all run now, establish that the count moved for this finding's
own reason and that the reading discriminates:

- **The purpose landed.** `report_result_commit` was called directly on the two committed immutable
  reports the finding names. Both are **accepted**:
  `…-verify-report-20260830-2318.md` returns `488a85c9e39c9ce11eb9f50bd532970129139294` from the line
  `- **Commit:** 488a85c9…` (bare), and
  `…-iv-guide-20260831-0002-impl-report-20260831-1016.md` returns
  `7f50b11102b268798b1f6641ef1e2c22c01c9a01` from a bare `- **Result commit:**` line. The artifacts
  were not edited; the reader was taught, which is what `references/committed-artifact-repair.md`
  step 1 requires.
- **The count moved for that reason.** The pre-round backtick-only grammar, rebuilt from the source
  finding's own description and applied to the same reader-visible lines, returns **0** matches on
  both reports while the delivered grammar returns exactly **1** each. So a not-landed tree carries
  those two failures on top of the survivors and reads 5, where this tree reads 3 — the reading
  distinguishes the two states.
- **The three survivors are other rules.** `python3 -m unittest tests.test_report_content_contract -v`
  names them: `test_no_post_rule_report_violates_the_chain_head_rule` and
  `test_the_pre_rule_corpus_would_have_failed_and_is_load_bearing` (the
  `Previous verification-chain head` rule) and
  `test_every_post_rule_verification_report_has_one_valid_direct_record` (the direct-admission
  record). None is `test_every_git_derived_post_rule_probe_row_replays_at_its_report_commit`, and no
  failure message contains `report must carry exactly one full 40-character`. The grammar failures
  named at emission are gone.
- **Nothing widened.** The finding required the fix to admit no short SHA, no second commit line and
  no SHA in prose. Read directly against the delivered reader: bare full SHA and backticked full SHA
  are accepted; a short SHA, an uppercase SHA, two declared lines, a SHA in prose, a SHA in a table
  cell, and a 41-hex run are each refused. A half-backticked value is refused too.

`achieved` emits no `EFF-nn` row, and none is emitted for `OP-02`.

### `OP-01` — the value moved, the purpose landed, and the reading still cannot tell

The delivered bytes are correct. `impl-verify/SKILL.md:321` now publishes ``- **Commit:** `{SHA}` — {message}``
and `start-impl/SKILL.md:315` publishes ``- **Result commit:** `{SHA}`, or `uncommitted` with reason``,
and a line an author produces from either is accepted by `report_result_commit`. That is the
finding's purpose and it landed.

The expected effect is what fails, and it fails in **both** directions. Measured now, on private
scratchpad copies of the two files — the target repository was never mutated and no managed probe
worktree was allocated:

- **False pass.** Half-backticking both delivered lines — an opening delimiter with no closer,
  reproducing exactly the `OP-01` defect class of a template whose reader refuses what it tells
  authors to write — leaves the `Read how` printing
  `{"impl_verify_commit_backticked": true, "start_impl_result_commit_backticked": true}` at exit 0,
  **byte-identical to the landed value above**. Against that same shape the real reader returns
  `report must carry exactly one full 40-character 'Commit'; got 0`.
- **False alarm.** Writing both lines in the bare form makes the `Read how` print
  `{"impl_verify_commit_backticked": false, "start_impl_result_commit_backticked": false}` — the
  emission value, reading as "not landed" — even though the delivered reader **accepts** the bare
  form, so a bare template would satisfy the finding's own stated outcome.

The row therefore fails the operative clause of `references/review-lifecycle.md#expected-effects`: a
third party following `Read how` and comparing against `Value at emission`, without re-reading the
finding's prose, cannot decide whether the effect landed. The cause is visible in the cell itself —
the `impl-verify` half asserts only an opening backtick, and the `start-impl` half asserts only that
the substring ``**Result commit:** ` `` occurs somewhere, with no `{SHA}` and no closer. It is a
proxy for the property, not the property.

The closing report reached the same conclusion from the implementation side and routed it here
explicitly rather than to a card; its `IV-01` is a separate, still-open finding about the missing
assertion over the same bytes, and was not re-measured in this run.

## Excluded from measurement

No finding of the source report was excluded. The report emits exactly two findings, `OP-01` and
`OP-02`; both are absent from `finding_guard.py open`, and the closing report's `## Card verification`
marks their cards `docs/impl-guides/merged-review-v4-impl-guide-20260831-1102.md#IMPL-03` and
`#IMPL-02` `verified`. The card-to-finding mapping was confirmed from the guide's own `**Source:**`
lines, not from the launch brief: `IMPL-03` cites `…#OP-01` and `IMPL-02` cites `…#OP-02`.
2 in source = 2 measured + 0 excluded.

## Findings

| ID | Class | Severity | Closed finding | Card | Problem | Recommendation |
|----|-------|----------|----------------|------|---------|----------------|
| EFF-01 | C | ⚠️ med. | `docs/audits/operator-findings-20260831-1050-report-commit-grammar.md#OP-01` | `docs/impl-guides/merged-review-v4-impl-guide-20260831-1102.md#IMPL-03` | The delivery is sound and the effect landed: both templates now publish a declared-commit line the real reader accepts. The defect is in the finding's expected effect, which asserts an opening backtick rather than reading the line. Measured in both directions: a half-backticked pair of templates — the finding's own defect class, refused by `report_result_commit` — prints the exact landed value, and the bare pair, which that reader now accepts, prints the exact emission value. The observable produces both false passes and false alarms on a finding emitted at ❌ critical. | Re-emit with an observable that runs the real reader over the published bytes: for each report-producing template, extract the declared-commit line, substitute a full 40-character SHA for `{SHA}`, and require `report_result_commit` to return that SHA — a landed tree and a refused tree then print different values. `IV-01` of the closing report recommends the assertion form of the same check and would subsume it. Do not edit `OP-01`: it is closed and immutable, and this row changes no earlier outcome. |

## Expected effects
| Finding | Observable | Read how | Value at emission |
|---|---|---|---|
| `docs/audits/outcome-review-operator-findings-20260831-1050-report-commit-grammar-20260831-1906.md#EFF-01` | the source finding carries an admissible expected effect | re-run this skill's admissibility check | inadmissible |

A finding with no admissible expected effect is a defect of the finding, per
`references/review-lifecycle.md`. The repair locus is a **future** re-emission — a new source
report, which is mutable — never an edit of the committed `OP-01`, which this row observes only as
baseline.

## Next step

`/impl-guide docs/audits/outcome-review-operator-findings-20260831-1050-report-commit-grammar-20260831-1906.md`

## Handoff
- Source: `docs/audits/operator-findings-20260831-1050-report-commit-grammar.md`, `docs/impl-guides/merged-review-v4-impl-guide-20260831-1102-verify-report-20260831-1733.md`
- Scope: `EFF-01`
- State: `reviewed`
- Evidence: `9f744b2243a6d881aa665f25dbf4b76c723e6886`; the `OP-01` row's `Read how` re-run verbatim printed both booleans `true` at exit 0, and printed that identical value against a half-backticked copy whose shape `report_result_commit` refuses with `got 0`, and printed both `false` against a bare copy whose shape that reader accepts; the `OP-02` row's `Read how` re-run verbatim printed `Ran 177 tests in 89.621s` and `FAILED (failures=3)`, with `python3 -m unittest tests.test_report_content_contract -v` attributing all three survivors to the chain-head and direct-admission rules, `report_result_commit` accepting both named committed reports, and the rebuilt pre-round grammar returning 0 matches on both
- Next: `/impl-guide docs/audits/outcome-review-operator-findings-20260831-1050-report-commit-grammar-20260831-1906.md`
