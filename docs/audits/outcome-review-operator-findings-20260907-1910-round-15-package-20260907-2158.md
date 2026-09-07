*plumbrule v14.0.0*

# Outcome Review — operator findings 20260907-1910, the round-15 package

## Review moment
- **Date:** 2026-09-07 21:58:05 +0200
- **Branch:** main
- **Commit:** `fde691be5f327ecd51b31c2bfeaff47e17602d6d` — evidence: retain round 15's generated inputs, closing IV-02's substance
- **Source report:** `docs/audits/operator-findings-20260907-1910-round-15-package.md`
- **Closing report:** `docs/impl-guides/operator-findings-20260907-1910-round-15-package-impl-guide-20260907-1925-verify-report-20260907-2145.md`
- **Guide:** `docs/impl-guides/operator-findings-20260907-1910-round-15-package-impl-guide-20260907-1925.md` — read from the closing report's `## Handoff` `Source:` field and never assumed. That field names three paths; exactly one of them is a guide, the other two being an implementation report and the round's earlier pre-admission verification report, so no disambiguation was needed. It agrees with the report's own standalone `**Impl guide:**` line.
- **Findings:** 4 in source — 0 measured, 4 excluded (protected admission `BLOCKED` before any observable was read: 4)
- **Reviewer:** Claude (outcome-review skill), freshly launched independent no-history sub-agent with no history of the implementation or its verification
- **Toolkit version:** 14.0.0
- **Missing admission coordinate:** `admitted_writer_rows`
- **Receipt-producing launch call:** `Claude harness Workflow sub-agent launch, workflow wf_e4162de0-c0c, whose own native record ~/.claude/projects/-Users-botmateusz-workspaces-claude-claude-skills/85be2667-1d76-4647-8140-b1a71a5d8b88/subagents/workflows/wf_e4162de0-c0c/agent-ab7711e6882e9885e.jsonl carries accepted model claude-opus-5 and accepted effort xhigh`
- **Protected admission:** `pre-admission-blocked-v1` — recomputed here in full, and the blocking half derived by the code-owned tool rather than reasoned to (`### Recomputed admission, verbatim tool output`). Complete recomputed envelope: `task_class=outcome measurement`; `route=freshly launched no-history sub-agent, Claude harness Workflow subagent, workflow wf_e4162de0-c0c, primary checkout, read-only until this report is written`; `authority=final`; `capability=independent effect measurement of Python and Markdown lifecycle artifacts`; `reasoning_tier=claude-opus-5/xhigh`; `required_reasoning_tier=claude-opus-5/xhigh` — the maximum of the `standard/promoted` floor and the closing report's own verifier rung, which its `**Reasoning tier applied:**` line records as `claude-opus-5`/`xhigh`; this run equals it and is never `economy`; `start_profile=default`; `resolved_model=claude-opus-5`; `resolved_effort=xhigh` — both read from this run's own native record named above, whose 67 assistant records are every one `claude-opus-5` with top-level `effort` `xhigh`, and never from any report; `workspace_mode=primary checkout, no managed probe worktree allocated, no mutation, no commit`; `expected_base=fde691be5f327ecd51b31c2bfeaff47e17602d6d`; `started_head=fde691be5f327ecd51b31c2bfeaff47e17602d6d`; `recovered_head=head=fde691be5f327ecd51b31c2bfeaff47e17602d6d` (equal, no recovery); `head_tree=ec58b1a32c9810ed7529b0ba7bb56fdac80bcab8`; `index_tree=ec58b1a32c9810ed7529b0ba7bb56fdac80bcab8` (`git write-tree`, equal to the head tree); `staged_paths=[]`; `tracked_worktree_diff=[]`; `untracked_paths=[]` — all three dirty sets empty at admission, `git status --porcelain` and `--untracked-files=all` both printing nothing; `canonical_cwd=/Users/botmateusz/workspaces/claude/claude-skills`; `worktree_git_dir=/Users/botmateusz/workspaces/claude/claude-skills/.git`; `no_history_run_id=ab7711e6882e9885e`; `no_history_semantic_inputs=` this run's launching brief, 4,249 B — the two exact ordered paths under test in that order, the `references/untrusted-content.md` rule, the exact retained collection path, the HEAD precondition, the round's own commit range, the prohibition on committing or touching any other index entry, and the round-15 specifics block; `mechanical_launch_envelope=` the Workflow launch record named above, whose code-owned issue instant is `2026-09-07T19:51:51.092Z` (its first assistant record; the file's first record is `2026-09-07T19:51:48.783Z`); `writer_terminal_evidence=` **`BLOCKED`** — the round's retained collection reaches `efd475f5f1ac58fe4392849b23fdcd34d5ff0669`, four commits below this checkout's HEAD, and the four commits above it carry no terminal writer receipt of any kind; `execution_owner=outcome-reviewer:ab7711e6882e9885e`; `verdict_owner=outcome-reviewer:ab7711e6882e9885e`, neither an admitted writer; `fallback=none`; `escalation=none`.
- **Routing receipt:** source — the two exact paths above, supplied as arguments, not discovered. Open set re-derived here by `python3 references/finding_guard.py open --root .` → `open findings: 110 / 1117`, exit 0; none of this source report's four refs appears in it, so the closed set is all four. `python3 references/finding_guard.py check --root . --base HEAD` → `finding guard: ok (1117 findings, 1183 cards, 110 open); 958 artifacts in scope, 958 Git-visible, 0 changed since the base`, exit 0. Route: freshly launched no-history sub-agent outcome measurement; authority `final`; capability independent effect measurement; rung `claude-opus-5`/`xhigh`, at the required tier and never economy. Expected base `fde691be5f327ecd51b31c2bfeaff47e17602d6d`; started HEAD the same commit, still HEAD when this report was written; workspace the primary checkout, no managed probe worktree allocated, and no commit, stash, checkout, branch or reset performed by this run — the only index operation is staging this report by its exact path. Execution owner and verdict owner are both `outcome-reviewer:ab7711e6882e9885e`. Fallback: none taken. Escalation: none.
- **Concurrent-pair collisions:** `0 collisions` — Step 6's recipe extracted from `outcome-review/SKILL.md` unmodified and run from the repository root against the guide named above and the round's range `1e5cf07..1f0d5fa`, exit 0. Reproduced verbatim with its non-vacuity evidence, and with the structural limit that evidence exposes, in `## Round-completion reading`.
- **Cost vector:** tokens — read from this run's own native record and not estimated, summed over the 67 assistant records carrying a `usage` object at the time this line was written: 134 uncached input, 340,373 cache-creation input, 8,490,507 cache-read input, 2,156 output, 8,833,170 total. Money — `unavailable`, not estimated; this runtime records no pricing in the native record. Wall clock — first record `2026-09-07T19:51:48.783Z`, admission issue instant `2026-09-07T19:51:51.092Z`, report written 21:58 local; about 7 minutes. Coordination — 0 sub-agent launches by this run, 0 delegated runtimes, 0 handoffs, 0 retries, 0 managed probe batches, 0 permission refusals. Counts — 2 admission CLI invocations (`round_evidence.py admitted-state`, full form and `--probe` form, both exit 1), 2 open-set derivations (`open`, `check`), **0** of the source report's four `Read how` cells executed, because the protected admission blocked before any observable could be read, 1 Step 6 reading plus 1 independent non-vacuity re-derivation of its plan inputs, 4 direct reads of the checkout envelope. Prompt/context bytes — the launching brief is 4,249 B; this run's own native record file is 440,961 B at the time of reading.

### Recomputed admission, verbatim tool output

Derived here, not copied from the round's own verification report. The retained collection named by
the orchestrator was turned into a verifier state exactly as `references/runtime-execution.md`
prescribes, with this run's own native record:

```text
$ python3 tools/round_evidence.py admitted-state --root . \
    --collected docs/cycle-state/evidence/round-15/collected2.json \
    --runtime claude --native <this run's own native record> \
    --execution-owner outcome-reviewer:ab7711e6882e9885e \
    --verdict-owner outcome-reviewer:ab7711e6882e9885e --output <state>
round evidence blocked: admitted tree changed paths differ from terminal writer union
exit=1
```

No state file was produced, so `python3 tools/protected_runtime_record.py --state …` was never
reachable and no coordinate was hand-typed in its place. The collection half was then asked on its
own, with no verifier record at all, and refused identically:

```text
$ python3 tools/round_evidence.py admitted-state --root . \
    --collected docs/cycle-state/evidence/round-15/collected2.json \
    --probe --head fde691be5f327ecd51b31c2bfeaff47e17602d6d
round evidence blocked: admitted tree changed paths differ from terminal writer union
exit=1
```

The verifier half of the record is fully provable and is **not** what blocks: this run's own native
record yields `{"accepted_effort": "xhigh", "accepted_model": "claude-opus-5", "issued_at":
"2026-09-07T19:51:51.092Z", "no_history_run_id": "ab7711e6882e9885e"}` through
`tools.round_evidence.ADAPTERS["claude"].read_verifier`. The blocking coordinate is
`admitted_writer_rows`.

### Why the union no longer reaches HEAD

Read independently of the refusal, from Git alone. The collection's six writers — the four wave-1
Claude-harness writers `a4719031fd39761d1`, `a596957f357350d39`, `a7e001e6e2f326b5e`,
`ac12a4a4a6e898791`, plus `orchestrator:integration` and `orchestrator:report` — share the common
earliest base `1e5cf07110d0400a0fadd2d23645be7f738ff8e0` and their receipt paths union to exactly
16 paths. `git diff --name-only 1e5cf07110d0400a0fadd2d23645be7f738ff8e0
efd475f5f1ac58fe4392849b23fdcd34d5ff0669` equals that union exactly, so the collection is sound at
the head it was produced against. Against this checkout's HEAD the same diff carries 33 paths: the
17 additional ones are this round's own closing verification report, the two cycle-state registers,
and the fourteen retained evidence files, landed by the four commits `7e19676`, `3827c07`,
`2bc17cd` and `fde691b`. None of the four carries a `worker-terminal-receipt-v1`, which is the
precondition `references/runtime-execution.md` states as "No commit may land between the last
writer's terminal event and admission if its changes are unaccounted for by terminal writer
provenance."

This is a property of when this review was launched, not of the round's delivery: the round's own
verification was admitted at `efd475f…` and its verdict is untouched by this report.

## Measurable set

`python3 references/finding_guard.py open --root .` is authoritative for what is still open. None of
`#OP-01`, `#OP-02`, `#OP-03`, `#OP-04` appears in the 110-row open set, and the closing report marks
each of their four cards `verified`, so all four findings are **closed and would otherwise be
eligible**. The card mapping was read from the guide's own `**Source:**` lines and its triage table:

| Finding | Card | Closing report's card outcome |
|---|---|---|
| `docs/audits/operator-findings-20260907-1910-round-15-package.md#OP-01` | `docs/impl-guides/operator-findings-20260907-1910-round-15-package-impl-guide-20260907-1925.md#IMPL-1` | verified |
| `docs/audits/operator-findings-20260907-1910-round-15-package.md#OP-02` | `docs/impl-guides/operator-findings-20260907-1910-round-15-package-impl-guide-20260907-1925.md#IMPL-10` | verified |
| `docs/audits/operator-findings-20260907-1910-round-15-package.md#OP-03` | `docs/impl-guides/operator-findings-20260907-1910-round-15-package-impl-guide-20260907-1925.md#IMPL-19` | verified |
| `docs/audits/operator-findings-20260907-1910-round-15-package.md#OP-04` | `docs/impl-guides/operator-findings-20260907-1910-round-15-package-impl-guide-20260907-1925.md#IMPL-28` | verified |

The closing report also emits `IV-01` and `IV-02`. Neither is a finding of this source report, so
neither is in scope here, and neither is measured or excluded by this run's reconciliation.

Eligibility is therefore not what stopped this run. The protected admission is, and
`outcome-review/SKILL.md` gates reading implementation meaning on it: "Before reading implementation
meaning, recompute and report `references/runtime-execution.md` → `## Protected independent
admission`. Missing capability, freshness, checkout, terminal-writer, no-history, authority, or rung
evidence is `BLOCKED`; only an observable unavailable after admission may be `not read`." The four
`Read how` cells were consequently **not executed**, and no value for them appears anywhere in this
report. `not read` is deliberately not used: that word is reserved for an observable that fails
after admission, and admission never happened.

## Measurements

No rows. Nothing was measured, because the protected admission is `pre-admission-blocked-v1` and the
abstention precedes any reading of implementation meaning. This is an abstention, not a measurement
of zero: it does not close, reopen, or partially complete anything, and it leaves every outcome the
closing report recorded exactly as written.

## Excluded from measurement

| Finding | Reason | Evidence |
|---|---|---|
| `docs/audits/operator-findings-20260907-1910-round-15-package.md#OP-01` | protected admission `BLOCKED` on `admitted_writer_rows` before any observable was read | `round_evidence.py admitted-state` exit 1, `### Recomputed admission, verbatim tool output` |
| `docs/audits/operator-findings-20260907-1910-round-15-package.md#OP-02` | protected admission `BLOCKED` on `admitted_writer_rows` before any observable was read | `round_evidence.py admitted-state` exit 1, `### Recomputed admission, verbatim tool output` |
| `docs/audits/operator-findings-20260907-1910-round-15-package.md#OP-03` | protected admission `BLOCKED` on `admitted_writer_rows` before any observable was read | `round_evidence.py admitted-state` exit 1, `### Recomputed admission, verbatim tool output` |
| `docs/audits/operator-findings-20260907-1910-round-15-package.md#OP-04` | protected admission `BLOCKED` on `admitted_writer_rows` before any observable was read | `round_evidence.py admitted-state` exit 1, `### Recomputed admission, verbatim tool output` |

4 of 4 findings excluded, 0 measured; the two counts reconcile against this source report's complete
finding list and nothing is left unaccounted for.

## Findings

| ID | Class | Severity | Closed finding | Card | Problem | Recommendation |
|----|-------|----------|----------------|------|---------|----------------|

Empty by contract, not by omission. The pre-admission blocked disposition in
`references/runtime-execution.md` permits no non-empty `Findings`, no expected effect, and no
semantic verdict before admission, and the launching brief instructed this run to write the
canonical blocked handoff and stop. The measurement this round owes is therefore still owed; the
route that discharges it is in `## Next step`, and it is the orchestrator's, not this report's.

## Expected effects

| Finding | Observable | Read how | Value at emission |
|---|---|---|---|

Empty for the same reason: this report emits no `EFF-nn`, so it owes no expected effect.

## Round-completion reading

Step 6's recipe, extracted from `outcome-review/SKILL.md` unmodified, run from the repository root
against the guide and the round's own range:

```text
$ python3 - "docs/impl-guides/operator-findings-20260907-1910-round-15-package-impl-guide-20260907-1925.md" "1e5cf07..1f0d5fa" <<'PY'
  ... the recipe exactly as `outcome-review/SKILL.md` Step 6 publishes it ...
PY
0 collisions
exit=0
```

Non-vacuity evidence, derived independently of the recipe's own print: the plan carries one guide
execution wave with four agents of nine cards each, 36 cards tagged in total, every one of them
carrying declared files, yielding **486 concurrent pairs**; `git log 1e5cf07..1f0d5fa` returns **6
commits**. So the reading had a real corpus on both sides and `0 collisions` is a measurement rather
than the `unmeasurable` string.

One honest limit of that measurement, recorded because a later reader would otherwise over-read it:
**0 of the 486 concurrent pairs share a declared file**, because this guide's four agents own four
disjoint file sets, and each of the four writer commits names only its own agent's nine cards in its
subject. Both arms of the collision test — a commit changing a file two concurrent cards' scopes
both name, and a commit subject naming two such cards — are therefore structurally unable to fire
for this round's range. `0 collisions` is true and is what the recipe returns; it is not evidence
that packing was checked and found sound. This is an observation about the reading, not a finding:
it is outside every source finding's subject, and the blocked disposition permits no finding here in
any case.

## Legacy historical-only EFF proposal

`python3 references/finding_guard.py open --root .` still lists the two historical-only EFFs emitted
before the mutable-locus rule, both `unplanned`, `💡 low`, `no guide`:
`docs/audits/outcome-review-latest-changes-review-20260807-1305-20260807-1728.md#EFF-01` and
`#EFF-02`. They are not edited, reclassified, or consented to here. The known proposal in
`outcome-review/SKILL.md` stands unchanged and is reproduced by reference only; it creates no
lifecycle state, is out of Handoff Scope, and both refs remain open.

## Next step

`none` for `/impl-guide` — this report emits no finding to plan against.

The measurement is owed and the precondition is the orchestrator's: a re-run of this skill against
the same two reports once the round's closing commits carry their own terminal writer provenance, or
against a checkout whose HEAD the round-15 collection still reaches.
`references/runtime-execution.md` names the recovery in its own words — "Recover with a fresh
implementation report from a writer and collect the missing provenance, then revalidate the complete
union against the new admitted HEAD; never edit a committed report."

`/outcome-review docs/audits/operator-findings-20260907-1910-round-15-package.md docs/impl-guides/operator-findings-20260907-1910-round-15-package-impl-guide-20260907-1925-verify-report-20260907-2145.md`

## Handoff
- Source: `docs/audits/operator-findings-20260907-1910-round-15-package.md`, `docs/impl-guides/operator-findings-20260907-1910-round-15-package-impl-guide-20260907-1925-verify-report-20260907-2145.md`
- Scope: `none`
- State: `blocked`
- Evidence: `Admission facts unavailable.`
- Next: `/outcome-review docs/audits/operator-findings-20260907-1910-round-15-package.md docs/impl-guides/operator-findings-20260907-1910-round-15-package-impl-guide-20260907-1925-verify-report-20260907-2145.md`
