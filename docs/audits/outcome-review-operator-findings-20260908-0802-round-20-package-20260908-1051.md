*plumbrule v14.0.0*

# Outcome Review — operator findings 20260908-0802, the round-20 package

## Review moment
- **Date:** 2026-09-08 10:51:52 +0200
- **Branch:** main
- **Commit:** `491a6b00d5630fdf10cf29530f06dc840fe08c5d` — chore: stage table records round 20's verification as done
- **Source report:** `docs/audits/operator-findings-20260908-0802-round-20-package.md`
- **Closing report:** `docs/impl-guides/operator-findings-20260908-0802-round-20-package-impl-guide-20260908-0820-verify-report-20260908-1026.md`
- **Guide:** `docs/impl-guides/operator-findings-20260908-0802-round-20-package-impl-guide-20260908-0820.md` — read from the closing report's `## Handoff` `Source:` field and from nowhere else. That field names three values; exactly one is a guide, the second is the round's implementation report, the third is the literal `none`, so no disambiguation was needed and no path discovery was performed.
- **Findings:** 2 in source — 2 measured, 0 excluded
- **Reviewer:** Claude (outcome-review skill), a freshly launched no-history sub-agent with no history of the implementation or its verification
- **Toolkit version:** 14.0.0
- **Protected admission:** **BLOCKED on the writer-provenance half; admitted on every other coordinate.** The code-owned route refuses at this HEAD and the refusal is recorded verbatim in `### Recomputed admission, verbatim tool output` rather than smoothed; `### The base deviation, named` says exactly what is missing. Complete recomputed envelope: `task_class=outcome measurement`; `route=freshly launched no-history sub-agent on the Claude Code harness, workflow wf_41b04ab4-57e, primary checkout for read-only derivation plus lazily created detached managed probe worktrees for every pre-round reading`; `authority=final verdict owner`; `capability=model and effort read back from this run's own native launch record, not from a default`; `reasoning_tier=final`; `required_reasoning_tier=final` (the maximum of the `standard/promoted` floor and the strongest closing rung, the closing verification's `high` / `claude-opus-5` / `xhigh`); `start_profile=default`; `resolved_model=claude-opus-5`; `resolved_effort=xhigh`; `workspace_mode=shared working directory, read-only in the primary checkout, serialized managed probe worktrees for every pre-round execution`; `expected_base=491a6b00d5630fdf10cf29530f06dc840fe08c5d`; `started_head=491a6b00d5630fdf10cf29530f06dc840fe08c5d`; `recovered_head=491a6b00d5630fdf10cf29530f06dc840fe08c5d` (no recovery needed; started head equals expected base); `canonical_cwd=/Users/botmateusz/workspaces/claude/claude-skills`; `worktree_git_dir=/Users/botmateusz/workspaces/claude/claude-skills/.git`; `head=491a6b00d5630fdf10cf29530f06dc840fe08c5d`; `head_tree=1dc237a144febec616f5585fea5e7f3647ac4293`; `index_tree=1dc237a144febec616f5585fea5e7f3647ac4293` (equal, both re-derived here); `staged_paths` empty at admission; `tracked_worktree_diff` empty; `untracked_paths` empty; `no_history_run_id=affb972cce92fd3b0` (this launch's own `agentId`, not the parent `sessionId` `85be2667-1d76-4647-8140-b1a71a5d8b88`); `no_history_semantic_inputs` the two ordered argument paths of this run plus `references/untrusted-content.md` and the ban on taking any value from the implementation report, the guide or the verification; `mechanical_launch_envelope` the Claude Code launch record `~/.claude/projects/-Users-botmateusz-workspaces-claude-claude-skills/85be2667-1d76-4647-8140-b1a71a5d8b88/subagents/workflows/wf_41b04ab4-57e/agent-affb972cce92fd3b0.jsonl`, whose first `assistant` record carries `message.model` `claude-opus-5` and top-level `effort` `xhigh` at `2026-09-08T08:39:13.484Z`; `writer_terminal_evidence` five `worker-terminal-receipt-v1` records in the supplied collection — four delegated writers plus `orchestrator:integration`, every one `complete` with `workspace_closeout` `clean` — which reach `54d56d92d1c83ce64f1a54228c1d137f0b472024` and **not** this HEAD; `execution_owner=outcome-reviewer:affb972cce92fd3b0`; `verdict_owner=outcome-reviewer:affb972cce92fd3b0`, both disjoint from every writer owner; `fallback` none exercised; `escalation` none.
- **Routing receipt:** source — the two exact paths above, supplied as arguments, never discovered. Open set re-derived here by `python3 references/finding_guard.py open --root .` → `open findings: 115 / 1154`, exit 0; that listing carries neither `OP-01` nor `OP-02` of this source report, so the closed set is exactly two. `python3 references/finding_guard.py check --root . --base HEAD` → `finding guard: ok (1154 findings, 1219 cards, 115 open); 984 artifacts in scope, 984 Git-visible, 0 changed since the base`, exit 0. Route Claude Code workflow sub-agent; authority final verdict owner; capability accepted model and effort read back from the launch record; rung `final` / `claude-opus-5` / `xhigh`. Expected base `491a6b00d5630fdf10cf29530f06dc840fe08c5d`; started HEAD the same; HEAD re-read at the first and last measurement and unchanged. Workspace: the primary checkout for read-only derivation, three serial detached managed probe owners for every pre-round execution. Execution owner and verdict owner both `outcome-reviewer:affb972cce92fd3b0`. No fallback, no escalation.
- **Concurrent-pair collisions:** `0 collisions`, `corpus: 9 concurrent pairs`, `shared-file arm: 0 pairs share a declared file`, `subject arm: 1 commits name two or more cards` — Step 6's recipe extracted programmatically from `outcome-review/SKILL.md` at this commit, unmodified, and run from the repository root against the guide named above and the round's range `a19737ad6d000ca062f0908fddc5afc5c93f8be7..491a6b00d5630fdf10cf29530f06dc840fe08c5d`, exit 0. The **shared-file arm could not fire** over this range: the wave's four agents declare pairwise disjoint file lists, so no concurrent pair shares a declared file and that arm is structurally unable to produce a hit. The **subject arm could** and reached one commit, `e44bbd5` "fix(IMPL-1, IMPL-2): a creation obligation needs a governing verb, and seven citation connectives get their first test", which names only the two cards Agent 1 ran in sequence — correctly not a concurrent pair. So this `0 collisions` is one live arm returning nothing plus one dead arm, never "packing was checked on both arms and found sound". Full verbatim output in `## Round-completion reading`.
- **Cost vector:** tokens — read from this run's own native record and not estimated, summed over the 134 assistant records carrying a `usage` object at the moment this line was frozen: 268 uncached input, 405,259 cache-creation input, 22,722,498 cache-read input, 17,023 output, 23,145,048 total. Money — `unavailable`, not estimated; this runtime records no pricing in the native record. Wall clock — `2026-09-08T08:39:11.320Z` to `2026-09-08T08:50:40.463Z` at the moment this line was frozen, about 11.5 min. Local counts: three serial managed probe owners, five probe children, every one exit 0, longest the pre-round `tests.test_runtime_execution_contract` in-process run behind the `PROBE-05` re-measurement; four in-process readings at HEAD; one whole-guide-corpus scan on each of the two trees. Coordination — one launch, no sub-launches. Prompt/context bytes: the two argument paths total 110,081 B (source report 23,079 B, closing report 87,002 B); the guide read for its card-to-finding mapping is 42,764 B; `outcome-review/SKILL.md` is 34,100 B.

### Recomputed admission, verbatim tool output

Derived here from the collection the brief named, using this run's own native record. No coordinate
was hand-typed and no value was copied from the round's implementation report or its verification.

```text
$ python3 tools/round_evidence.py admitted-state --root . \
    --collected <scratchpad>/round20/wave1c/collected2.json \
    --runtime claude --native <this run's own native record> \
    --execution-owner verifier:affb972cce92fd3b0 \
    --verdict-owner verifier:affb972cce92fd3b0 --output <state>
round evidence blocked: admitted tree changed paths differ from terminal writer union
exit=1

$ python3 tools/round_evidence.py admitted-state --root . \
    --collected <scratchpad>/round20/wave1c/collected2.json \
    --probe --head 491a6b00d5630fdf10cf29530f06dc840fe08c5d
round evidence blocked: admitted tree changed paths differ from terminal writer union

$ python3 tools/round_evidence.py admitted-state --root . \
    --collected <scratchpad>/round20/wave1c/collected2.json \
    --probe --head 54d56d92d1c83ce64f1a54228c1d137f0b472024
round evidence blocked: admitted head 54d56d92d1c83ce64f1a54228c1d137f0b472024 is not the checkout's HEAD 491a6b00d5630fdf10cf29530f06dc840fe08c5d

$ python3 tools/launch_preconditions.py --root . \
    --expected-base 491a6b00d5630fdf10cf29530f06dc840fe08c5d \
    --admission-collection <scratchpad>/round20/wave1c/collected2.json
admission is stale: admitted tree changed paths differ from terminal writer union
exit=1
```

`tools/protected_runtime_record.py` was therefore never reachable: its `--state` argument is
mandatory and its only legal producer is the `admitted-state` call above, which refuses. A record
hand-assembled in Markdown is explicitly not evidence, so none was written.

### The base deviation, named

The refusal is exact and I re-derived what causes it rather than accepting the message. The five
receipts in the collection share the earliest common base `a19737ad6d000ca062f0908fddc5afc5c93f8be7`
and their union is 12 paths. `git diff --name-only a19737a 54d56d9` is those same 12 paths, with no
path in the tree that no writer produced and no produced path missing — the collection is internally
sound at its own admitted head. `git diff --name-only a19737a 491a6b0` is 13, and the extra one is
`docs/impl-guides/operator-findings-20260908-0802-round-20-package-impl-guide-20260908-0820-verify-report-20260908-1026.md`.

Two commits stand above the collection's admitted head and neither has a terminal evidence writer in
it:

- `af74806` "verify: round 20 — all five cards verified, four IV rows emitted" — `A` on the
  verification report path above, which no admitted writer claims at all.
- `491a6b0` "chore: stage table records round 20's verification as done" — `M` on
  `docs/cycle-state/review-cycle-delivery-20260904-2130-stages-20260904-2130.md`. That path *is* in
  the integration writer's owned set, but the blob at this HEAD is not the object that writer
  produced, so the per-path producer check fails as well as the path-set check.

`references/runtime-execution.md` is explicit that this class is not exempt — "Report and stage-table
commits need their own terminal evidence writers: no path class is exempt" — so this is a real
`BLOCKED`, not a formality. Round 19's equivalent run admitted at its post-verification HEAD because
its collection carried a third writer row covering that commit; this round's collection stops one
commit short of the verification report and two short of HEAD.

What that does and does not change, stated rather than smoothed: **nothing in this report is offered
as an admitted protected verdict.** Every value below is the stdout of a command this session
executed at `491a6b0` or, for the pre-round arm, inside a detached managed worktree pinned to
`a19737a`; none depends on writer provenance, because none of it reads what a writer delivered — it
reads what the tree does now. This skill closes nothing and reopens nothing, so the blocked admission
alters no prior closure. A fully admitted re-measurement needs one thing and only one thing: a
collection carrying terminal evidence writers for `af74806` and `491a6b0`.

## Measurements

Both `Read how` cells were extracted **programmatically** from the source report's
`## Expected effects` table rather than retyped, and executed verbatim — the same bytes, through
`shlex.split`, on both trees. No value in this section comes from the implementation report, the
guide, or the verification report. Both exited 0 on both trees.

The forward-discrimination half was measured rather than argued, on two trees per row: at
`491a6b00d5630fdf10cf29530f06dc840fe08c5d` in the primary checkout, and at the pre-round
`a19737ad6d000ca062f0908fddc5afc5c93f8be7` in a detached managed probe worktree, never by mutating
this checkout. Both commands return the recorded emission value on the pre-round tree and a
different value now, which is exactly what the rule asks and what makes each `achieved` a reading
rather than a hope.

| Finding | Class | Observable | Value at emission | Value now | Read how |
|---|---|---|---|---|---|
| `docs/audits/operator-findings-20260908-0802-round-20-package.md#OP-01` | achieved | the creation-obligation defects `card_required_new_path_defects` emits on round 18's committed guide, the exact lead span that claimed each path, and whether any claimed path is a placeholder no writer can produce | `cards` 6, `creation_defects` 2, `claimed_paths` `['references/impl-guide-areas-NN-NN.md']`, `lead_that_claimed_them` `['into ']`, `unproducible_placeholder_paths` `['references/impl-guide-areas-NN-NN.md']`, `creation_reader_consults_modification_relation` `False` | `cards` 6, `creation_defects` **0**, `claimed_paths` **`[]`**, `lead_that_claimed_them` **`[]`**, `unproducible_placeholder_paths` **`[]`**, `creation_reader_consults_modification_relation` **`True`** | the source report's own `OP-01` `Read how`, extracted programmatically and run verbatim from the repository root, plus its declared negative control re-executed |
| `docs/audits/operator-findings-20260908-0802-round-20-package.md#OP-02` | achieved | the pass or fail outcome of the real `test_main_reports_no_exemption_when_the_list_is_empty` method when the headroom floor it guards is actually breached | `outcome_when_the_floor_is_breached` `failure`, `failure_detail` `AssertionError: '499 B' not found in 'headroom: impl-guide leaves 1 B under the 48000 B target, ...'` | `outcome_when_the_floor_is_breached` **`pass`**, `failure_detail` **empty** | the source report's own `OP-02` `Read how`, extracted programmatically and run verbatim from the repository root |

This table is not parsed by the lossless checker and mints no identity. Both rows are `achieved` and
carry nothing forward, so no `EFF-nn` row is owed by either.

### The two values now, verbatim

```text
$ OP-01 (primary checkout, 491a6b0)
{'cards': 6, 'creation_defects': 0, 'claimed_paths': [], 'lead_that_claimed_them': [], 'unproducible_placeholder_paths': [], 'creation_reader_consults_modification_relation': True}

$ OP-01 declared negative control, round 12's guide substituted (primary checkout, 491a6b0)
{'cards': 78, 'creation_defects': 2, 'claimed_paths': ['references/managed-probe-worktrees.md'], 'lead_that_claimed_them': ['1. Move the section verbatim into '], 'unproducible_placeholder_paths': [], 'creation_reader_consults_modification_relation': True}

$ OP-02 (primary checkout, 491a6b0)
{'test': 'test_main_reports_no_exemption_when_the_list_is_empty', 'live_shortfall': 0, 'forced_shortfall': 499, 'asserted_figure': '499 B', 'asserted_figure_printed_by_main': False, 'outcome_when_the_floor_is_breached': 'pass', 'failure_detail': ''}
```

### The same three readings on the pre-round tree, verbatim

Managed detached worktree pinned to `a19737ad6d000ca062f0908fddc5afc5c93f8be7`, owner
`verifier:outcome20-20260908-1045`, capacity limits `--max-live-owners 2`,
`--max-managed-bytes 3221225472`, `--min-free-bytes 2147483648`; three children, all exit 0; the
read-only audit after close reports `managed_path_count` 0 and `allocated_bytes` 0.

```text
$ OP-01 (pre-round, a19737a)
{'cards': 6, 'creation_defects': 2, 'claimed_paths': ['references/impl-guide-areas-NN-NN.md'], 'lead_that_claimed_them': ['into '], 'unproducible_placeholder_paths': ['references/impl-guide-areas-NN-NN.md'], 'creation_reader_consults_modification_relation': False}

$ OP-01 declared negative control (pre-round, a19737a)
{'cards': 78, 'creation_defects': 2, 'claimed_paths': ['references/managed-probe-worktrees.md'], 'lead_that_claimed_them': ['into '], 'unproducible_placeholder_paths': [], 'creation_reader_consults_modification_relation': False}

$ OP-02 (pre-round, a19737a)
{'test': 'test_main_reports_no_exemption_when_the_list_is_empty', 'live_shortfall': 0, 'forced_shortfall': 499, 'asserted_figure': '499 B', 'asserted_figure_printed_by_main': False, 'outcome_when_the_floor_is_breached': 'failure', 'failure_detail': "AssertionError: '499 B' not found in 'headroom: impl-guide leaves 1 B under the 48000 B target, under the 500 B floor; the recorded rule re-derives 53000 B, over the 50000 B hard cap, which has no waivers — re-deriving the target is unavailable'"}
```

Both pre-round values reproduce the recorded `Value at emission` byte-for-byte, including
`OP-02`'s whole `failure_detail` string. So neither row is a reading nothing can move, and neither
`achieved` above is the "same value before and after" false pass the rule exists to catch.

### `OP-01`: did the repair trade a true positive for the false ones it removed?

The source report's own `## Conflicts` makes this the constraint on the repair, and it is the one
claim in the round I would not take on the closing report's word. I derived it from the corpus
rather than from the round's warning, by running the shipped `card_required_new_path_defects` over
**every** guide-shaped artifact under `docs/impl-guides/` on both trees and diffing the two result
sets. Pre-round, five artifacts emit creation defects; at HEAD, one does.

| Artifact and card | Claimed path | Pre-round | At HEAD |
|---|---|---|---|
| `…round-12-package-impl-guide-20260906-2147.md#IMPL-67` | `references/managed-probe-worktrees.md` | 2 defects | **2 defects, retained** |
| `…round-17-package-impl-guide-20260908-0241.md#IMPL-9` | `docs/audits/` | 2 defects | 0 |
| `…round-18-package-impl-guide-20260908-0438.md#IMPL-3` | `references/impl-guide-areas-NN-NN.md` | 2 defects | 0 |
| `…round-19-package-impl-guide-20260908-0626.md#IMPL-2` | `references/impl-guide-areas-NN-NN.md` | 2 defects | 0 |
| `prototype-stakeholder-loop-art_prototype_loop_plan_20260728.md#IMPL-13` | `.github/workflows/` | 1 defect | 0 |

Seven defects left; two stayed. I read each dropped claim against its own step's text:

- **Round 17 `IMPL-9`** — the step opens `3. In tests/test_lightweight_contract.py, add one corpus
  sweep`, and its `into` introduces "the records that file commits into `docs/audits/`,
  `docs/cycle-state/` or `docs/impl-guides/`". A list of three directories the card *reads*, one
  taken by ordinal position. False.
- **Round 18 `IMPL-3` and round 19 `IMPL-2`** — both claim `references/impl-guide-areas-NN-NN.md`, a
  name containing a placeholder run no writer can produce. Round 19's own step says so in the same
  sentence: "Note deliberately out of scope: the round-18 guide's `references/impl-guide-areas-NN-NN.md`
  entry is the same mention-not-verb defect". False, twice.
- **`prototype-stakeholder-loop…#IMPL-13`** — the disputed one, and it is false on the card's own
  text before any question of what exists on disk. Its step reads `1. **Extend PHASE 9.** After the
  Pages setup, copy \`prototype-refresh.yml\` into \`.github/workflows/\`, commit the minimal schema
  donor, and confirm the first run.` The governing imperative is **Extend**, and what it extends is
  prose: the card's `#### Scope` is `Files: design-prototype/SKILL.md` and `New files: none`, which
  is correct, because the copying is an instruction the *skill's* PHASE 9 gives to a person
  publishing a prototype — it is not an artifact this card produces. The reader was claiming a scope
  omission where the scope was right.

  The closing report reaches the same verdict by a different route, and I record where I differ: it
  argues the claim was false because `.github/workflows/` is tracked (`git ls-files .github/workflows`
  → `tests.yml`, which reproduces here), and adds that "the artifact the step actually produces is
  `.github/workflows/prototype-refresh.yml`". The first half is true but not decisive — the creation
  derivation is deliberately blind to what is on disk, so existence alone never makes a claim false.
  The second half overstates in the opposite direction: **no** file is produced by this card, so
  there was no true positive to lose whether or not the directory existed. `prototype-refresh.yml`
  is not tracked anywhere in this repository, and `design-prototype` left it on 2026-09-07.

**So the repair dropped seven claims and every one of them was false, and it kept the corpus's single
true positive.** Round 12's `IMPL-67` still emits both of its defects, and its lead now shows the
governing verb it was always missing: `'into '` became `'1. Move the section verbatim into '`. That
is the trade the finding's `## Conflicts` demanded, measured on the corpus rather than asserted.

Two further observations, both readings, neither a finding:

- The row's `unproducible_placeholder_paths` key reads `[]` at HEAD for the *same* reason
  `claimed_paths` does — the line anchor removed the match before the placeholder refusal could be
  reached. That key alone cannot separate "the placeholder refusal works" from "nothing matched"; it
  is the composite of all three keys, plus the retained true positive in the control, that carries
  the result.
- The writer-side half of the recommendation also landed, which the row's observable does not
  reach. `git diff a19737a 491a6b0 -- impl-guide/SKILL.md` shows the three-relation sentence moved
  above the creation paragraph and reworded to govern both derivations ("Say which of the three
  relations a step means **in either derivation below**"), and the placeholder clause now reads
  "never a `YYYYMMDD-HHMM` or `NN-NN` placeholder run". Recorded here because the effect row measures
  only the reader half.

### `OP-02`: is the `pass` real, or does the repaired assertion assert nothing?

The finding's whole subject is a guarded branch that could not pass, so a reading that flips to
`pass` is exactly the shape a vacuous repair would also produce. I measured the assertion's
aliveness independently of the round's own probe and without mutating the checkout: compile
`tools/skill_payload_budget.py` in memory with one byte-exact substitution in the line `main`
prints — `" B under "` → `" B below "` — install it as the module `tests.test_skill_payload_budget`
actually binds (asserted, `t.budget is mod`), force the binding measurement to `TARGET_BYTES - 1`
so the guard is true, and run the real method.

```text
{'mutation': 'B under -> B below in main headroom line', 'outcome_when_the_floor_is_breached': 'failure', 'detail': "AssertionError: '1 B under the 48000 B target' not found in 'headroom: impl-guide leaves 1 B below the 48000 B target, under the 500 B floor; ...'"}
```

The repaired assertion fails when the figure `main` prints moves, so the `pass` at HEAD is a real
pass. This is an independent, non-mutating route to the same conclusion the round's `PROBE-07`
recorded, and it agrees.

One honest artefact of the row rather than of the repair: the two informational keys
`asserted_figure` (`'499 B'`) and `asserted_figure_printed_by_main` (`False`) still describe the
**pre-repair** assertion, because the reading computes `f"{shortfall:,} B"` itself. At emission that
was the assertion; the repair replaced it with `f"{TARGET_BYTES - binding.bytes} B under the
{TARGET_BYTES} B target"`. The row's Observable cell names only the outcome, which moved, so this
changes nothing about the class — but a later reader should not mistake those two unchanged keys for
an unmoved observable.

### `PROBE-05`: is round 19's control evidence still standing?

The closing report calls this its most load-bearing row, so I re-derived both halves.

The payloads are byte-identical: I decoded round 19's `PROBE-10` and round 20's `PROBE-05` from
their own report rows and compared the base64 strings, which are equal. The mutation is
`    if CITATION_CONNECTIVE.search(lead):\n        return "cite"\n` → `    if False:\n        return "cite"\n`
in `tests/test_runtime_execution_contract.py`.

I re-measured it on both trees by in-memory module substitution rather than by mutating either
checkout, asserting the single occurrence first:

```text
$ pre-round tree a19737a (managed detached worktree)
{'payload_occurrences': 1, 'module': 'tests.test_runtime_execution_contract', 'tests_run': 284, 'failures_plus_errors': 0, 'reddened': []}

$ HEAD 491a6b0 (primary checkout)
{'payload_occurrences': 1, 'module': 'tests.test_runtime_execution_contract', 'tests_run': 292, 'failures_plus_errors': 7, 'reddened': ["test_every_admitted_connective_derives_a_citation (connective='cited to')", "... (connective='cited verbatim to')", "... (connective='named in')", "... (connective='per')", "... (connective='recorded in')", "... (connective='sourced to')", "... (connective='stated in')"]}
```

**Round 19's control evidence is standing, and this round did not invalidate it — it closed the gap
the control measured.** The 284-green result reproduces exactly on the tree round 19 measured, so
that reading was correct when it was taken; the same payload now reddens seven subtests of the test
round 20's `IMPL-2` added. A green control turning red under an unchanged payload is the forward half
of a discrimination demonstration, not a contradiction of the backward half.

One correction of scope, because "round 19's `EFF` evidence" could be read too widely: round 19's
outcome review, `docs/audits/outcome-review-operator-findings-20260908-0614-round-19-package-20260908-0815.md`,
emitted **no** `EFF-nn` row at all — all three of its measured findings classified `achieved` and its
Scope is `none`. So there is no round-19 `EFF` row for this round to have invalidated. The artifact
actually at stake is round 19's `IV-03` finding and its declared green control, and both stand: the
finding was true when emitted and is now closed on evidence that is stronger, not weaker, than the
control that produced it.

## Excluded from measurement

| Finding | Reason | Evidence |
|---|---|---|

No finding of the source report was excluded. The report emits exactly two, `OP-01` and `OP-02`;
`python3 references/finding_guard.py open --root .` lists neither, and the closing report marks the
card claiming each of them `verified` — `IMPL-1` for `OP-01`, `IMPL-3` for `OP-02`, read from the
guide's own `**Source:**` lines. 2 in source, 2 measured, 0 excluded; the counts reconcile.

## Findings

| ID | Class | Severity | Closed finding | Card | Problem | Recommendation |
|----|-------|----------|----------------|------|---------|----------------|

No finding is emitted. The measurable set was non-empty and both of its members classified
`achieved`, so nothing carries forward. This is the `## Empty runs` "nothing needs repair" case and
**not** an empty eligible set: two measurements were made on two trees each, plus a corpus-wide
differential behind `OP-01` and an independent aliveness mutation behind `OP-02`, and this report is
the record of those readings. `Scope:` is therefore `none` rather than a deferral row.

Nothing here closes, reopens or edits anything. `OP-01` and `OP-02` were already closed by the
independent verification; this report adds only the reading that their purposes, and not merely
their cards, landed. The four residues the round left — `IV-01`, `IV-02`, `IV-03` and `IV-04` of the
closing report — are already open in the graph and stay exactly where the graph has them; none is an
unmet effect of a finding this report measures. The blocked writer-provenance admission recorded in
`### The base deviation, named` is a property of the round's evidence collection, not of either
finding's effect, so it takes no `EFF-nn` row either; it is carried in this report's Handoff
evidence instead.

## Expected effects

| Finding | Observable | Read how | Value at emission |
|---|---|---|---|

No rows are emitted because no finding is. A finding with no admissible expected effect is a defect
of the finding, per `references/review-lifecycle.md`; both rows measured this round were admissible
— each names its own subject's shipped reader, each declares its proxy or its exactness, and each
was demonstrated to discriminate in both directions against the pre-round tree.

## Legacy historical-only EFF proposal

`python3 references/finding_guard.py open --root .` still lists the two historical-only EFFs emitted
before the mutable-locus rule. They are not edited, reclassified, or consented to here, no
`## Finding decisions` section accompanies them, and they stay out of this report's Handoff Scope.

| Finding | Proposed action | Prospective guard | Independently verified by | Revisit when |
|---|---|---|---|---|
| `docs/audits/outcome-review-latest-changes-review-20260807-1305-20260807-1728.md#EFF-01` | operator may reject after explicit confirmation | `docs/impl-guides/operator-findings-20260807-1423-design-prototype-comment-controls-impl-guide-20260807-1423.md#IMPL-03` | `docs/impl-guides/operator-findings-20260807-1423-design-prototype-comment-controls-impl-guide-20260807-1423-verify-report-20260807-1643.md#IMPL-03` | the verified direct-change contract no longer rejects a fresh source finding whose `Read how` is manual-only |
| `docs/audits/outcome-review-latest-changes-review-20260807-1305-20260807-1728.md#EFF-02` | operator may reject after explicit confirmation | `docs/impl-guides/operator-findings-20260807-1423-design-prototype-comment-controls-impl-guide-20260807-1423.md#IMPL-03` | `docs/impl-guides/operator-findings-20260807-1423-design-prototype-comment-controls-impl-guide-20260807-1423-verify-report-20260807-1643.md#IMPL-03` | the verified direct-change contract no longer rejects non-English repository-facing prose in a fresh source report |

Both refs remain open until an operator confirms; a live card still blocks rejection, and this
proposal cannot override planned work.

## Round-completion reading

Step 6's recipe, extracted programmatically from `outcome-review/SKILL.md` at this commit and run
unmodified from the repository root against the guide and the round's range
`a19737ad6d000ca062f0908fddc5afc5c93f8be7..491a6b00d5630fdf10cf29530f06dc840fe08c5d`. Output
verbatim:

```text
0 collisions
corpus: 9 concurrent pairs
shared-file arm: 0 pairs share a declared file
subject arm: 1 commits name two or more cards
```

The corpus is the 9 cross-agent pairs of the round's single wave: Agent 1 ran `IMPL-1` and `IMPL-2`,
Agent 2 `IMPL-3`, Agent 3 `IMPL-4`, Agent 4 `IMPL-5`, so 2x1 + 2x1 + 2x1 + 1 + 1 + 1 = 9. The
**shared-file arm cannot fire** over this range at all: the four agents' declared file lists are
pairwise disjoint (`impl-guide/SKILL.md`, `tests/test_runtime_execution_contract.py` against
`tests/test_lightweight_contract.py`, `tests/test_skill_payload_budget.py` against
`tests/test_report_content_contract.py`, `tools/round_close.py` against
`tests/test_skill_behaviour.py`, `tools/context_budget_rerecord.py`), so no pair shares a declared
file and no commit can produce a hit through it. The **subject arm can** and reached exactly one
commit, `e44bbd5` "fix(IMPL-1, IMPL-2): a creation obligation needs a governing verb, and seven
citation connectives get their first test", which names only the two cards Agent 1 ran in sequence —
which Step 6 correctly does not count as a concurrent pair. Read that `0 collisions` as one live arm
finding nothing plus one arm that could not fire, never as "packing was checked on both arms and
found sound".

The remaining commits in the range are the three other per-card fixes, the integration writer's
`b8f1206`, the implementation report `d1710a9`, two stage-table rows and the failure register
`54d56d9`, plus the verification report `af74806`; none names two cards.

## Next step

`none` — no `EFF-nn` was emitted, so there is nothing for `/impl-guide` to plan from this report.

## Handoff
- Source: `docs/audits/operator-findings-20260908-0802-round-20-package.md`, `docs/impl-guides/operator-findings-20260908-0802-round-20-package-impl-guide-20260908-0820-verify-report-20260908-1026.md`
- Scope: `none`
- State: `reviewed`
- Evidence: measured at `491a6b00d5630fdf10cf29530f06dc840fe08c5d`, with the pre-round arm at `a19737ad6d000ca062f0908fddc5afc5c93f8be7` in three serial detached managed probe worktrees, all children exit 0 and the closing audit reporting `managed_path_count` 0. `OP-01` and `OP-02` were re-read through their own `Read how` cells, extracted programmatically from the source report and executed verbatim on both trees, plus `OP-01`'s declared negative control; both reproduce their recorded `Value at emission` on the pre-round tree and both moved at HEAD. Corpus differential behind `OP-01`: `card_required_new_path_defects` over every guide under `docs/impl-guides/` on both trees — seven defects dropped across four artifacts, every dropped claim independently derived as false, and round 12's single true positive retained with its governing verb now in the lead. Aliveness mutation behind `OP-02`: the printed headroom figure changed in memory reddens the repaired assertion. `PROBE-05` re-derived: the payload is byte-identical to round 19's `PROBE-10`, green on the pre-round tree (284 tests, 0 failures) and red at HEAD (292 tests, 7 subtests). `python3 references/finding_guard.py open --root .` `open findings: 115 / 1154` exit 0; `python3 references/finding_guard.py check --root . --base HEAD` exit 0. **Protected admission is `BLOCKED` on the writer-provenance half**: `round_evidence.py admitted-state` and `launch_preconditions.py` both refuse against the supplied collection at this HEAD because `af74806` and `491a6b0` carry no terminal evidence writer, so `protected_runtime_record.py` was never reachable and no admission record was written; every other coordinate is recomputed and admitted, and no reading here depends on writer provenance.
- Next: `none`
