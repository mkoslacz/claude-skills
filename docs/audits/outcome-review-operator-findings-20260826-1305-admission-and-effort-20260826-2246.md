# Outcome Review — operator findings, admission launch precondition and Codex effort floor

## Review moment
- **Date:** 2026-08-26 22:46:00 +0200
- **Branch:** detached HEAD
- **Commit:** `112df90fc76f90a66cc66d8b7db3d58d0e502905` — docs: record v15 IMPL-3 verification
- **Source report:** `docs/audits/operator-findings-20260826-1305-admission-and-effort.md`
- **Closing report:** `docs/impl-guides/operator-findings-20260826-1305-admission-and-effort-impl-guide-20260826-1316-verify-report-20260826-1722.md`
- **Guide:** `docs/impl-guides/operator-findings-20260826-1305-admission-and-effort-impl-guide-20260826-1316.md`, read from the closing report's `## Handoff` `Source:` field. That field names one guide plus one implementation report and one `none`, so no disambiguation was needed. The guide's cards `IMPL-1`..`IMPL-5` each cite exactly one of this source report's five findings; `IMPL-6` cites a finding of a different report and is out of this run's scope.
- **Findings:** 5 in source — 5 measured, 0 excluded
- **Reviewer:** Claude (outcome-review skill), freshly launched independent no-history sub-agent
- **Toolkit version:** 11.0.0
- **Reasoning tier applied:** `outcome measurement` / `final`. `references/runtime-execution.md` → `## Task-class routing policy` sets this class at `max(standard/promoted, strongest closing rung)`, `final`, never economy. The closing report resolved `gpt-5.6-sol` at `ultra`, which is the `high` tier's GPT cell in the dated advisory calibration; this run resolved `claude-opus-5` at `xhigh`, which is that same `high` row's Claude cell. So `required_reasoning_tier` is `high` and the applied tier is `high`, meeting rather than downshifting the closing rung. Both coordinates are read from this run's own harness record, never asserted: `message.model` = `claude-opus-5` and the assistant-record `effort` field = `xhigh` on every assistant record of `~/.claude/projects/-Users-botmateusz-workspaces-claude-claude-skills/83de1250-3fa1-4caf-bd91-39bcbbb7b370/subagents/workflows/wf_b5a6a04a-7be/agent-a401b11763e81c480.jsonl`, located through the runtime record map this round's own `IMPL-3` added.
- **Protected admission:** `task_class=outcome measurement`; `route=freshly launched no-history sub-agent, primary checkout, read-only`; `authority=final`; `capability=outcome measurement`; `reasoning_tier=claude-opus-5/xhigh (tier high)`; `required_reasoning_tier=high`; `start_profile=default`; `resolved_model=claude-opus-5`; `resolved_effort=xhigh`; `workspace_mode=primary checkout, no mutation, no managed probe`; `expected_base=112df90fc76f90a66cc66d8b7db3d58d0e502905`; `started_head=112df90fc76f90a66cc66d8b7db3d58d0e502905`; `recovered_head=112df90fc76f90a66cc66d8b7db3d58d0e502905`; `canonical_cwd=/Users/botmateusz/workspaces/claude/claude-skills`; `worktree_git_dir=/Users/botmateusz/workspaces/claude/claude-skills/.git`; `head=112df90fc76f90a66cc66d8b7db3d58d0e502905`; `head_tree=index_tree=69cb172cbb5b548f8697a5393dbd8fcdaacac897`; `staged_paths=0`; `tracked_worktree_diff=0`; `untracked_paths=0`; `no_history_run_id=a401b11763e81c480`; `no_history_semantic_inputs=the two ordered artifact paths above, the untrusted-content rule of references/untrusted-content.md, and the ban on reading implementation meaning before admission — nothing from the implementing or verifying session reached this run`; `mechanical_launch_envelope=parent Claude Code session 83de1250-3fa1-4caf-bd91-39bcbbb7b370 launched this run at 2026-08-26T20:36:04.847Z with explicit selectors accepted by that launch call (model claude-opus-5, effort xhigh); recovery contract carried verbatim; started head equals expected base so no fast-forward, reset or checkout ran`; `writer_terminal_evidence=see the next bullet`; `execution_owner=execution:a401b11763e81c480`; `verdict_owner=verdict:a401b11763e81c480`; `fallback=none`; `escalation=none`.
- **Direct launch receipt (recomputed, not copied):** `accepted_model=claude-opus-5`; `accepted_effort=xhigh`; `issued_at=admission_started_at=2026-08-26T20:36:04.847Z` (this run's first transcript record); `no_history_run_id=a401b11763e81c480` (its `agentId`); `expected_base=112df90fc76f90a66cc66d8b7db3d58d0e502905`; `execution_owner=execution:a401b11763e81c480`; `verdict_owner=verdict:a401b11763e81c480`; `admitted_writer_owners=[session:01a03dec-c896-7773-a3a5-c8b1554232c3]`. The verifier fields equal the receipt fields; no prior or copied receipt was reused. This is recorded as a field bullet rather than as a `direct-protected-admission-v1` JSON fence because that fence is the verification report's form; an outcome report carries the same coordinates in the shape every committed outcome review here uses.
- **Admitted writer row:** `owner=session:01a03dec-c896-7773-a3a5-c8b1554232c3`; `terminal_state=complete`; `final_head=112df90fc76f90a66cc66d8b7db3d58d0e502905`; `joined_at=2026-08-26T11:55:28.671Z`; `workspace_closeout=clean`. Read from `~/.codex/sessions/2026/08/26/rollout-2026-08-26T13-55-23-01a03dec-c896-7773-a3a5-c8b1554232c3.jsonl` (`session_meta.id`, `turn_context.model` `gpt-5.6-luna`, `turn_context.effort` `xhigh`, cwd this repository). That session is the only 2026-08-26 rollout containing `112df90` at all; it ran the `git commit -m "docs: record v15 IMPL-3 verification"` whose recorded stdout at `2026-08-26T17:37:46.060Z` is `[detached HEAD 112df90]`, and its terminal `event_msg`/`task_complete` is `2026-08-26T17:42:44.848Z`, strictly before this admission. Stated rather than smoothed: the same session also carries an earlier `turn_aborted` at `2026-08-26T11:57:54.997Z` with `reason: interrupted`, on turn `01a03dec-dd19-7ee0-8947-004b05716e5c`. That aborted turn is not the turn that produced the head; the producing turn `01a03def-3b2e-7780-882d-1f62f7a5e06e` ended `task_complete`, which is the session's terminal event, so the writer's terminal state is `complete`. The writer set is duplicate-free and the writer is neither the execution nor the verdict owner. No commit landed between that terminal event and this admission: `git log -1` and `git reflog` both make `112df90` the newest commit, with nothing after `HEAD@{2026-08-26 19:37:46 +0200}`.
- **Routing receipt:** source `docs/audits/operator-findings-20260826-1305-admission-and-effort.md` plus the closing report named above. Open set re-derived here by `python3 references/finding_guard.py open --root .` → `open findings: 101 / 778`, 101 rows, and none of `OP-01`..`OP-05` appears in it. Route: freshly launched no-history sub-agent outcome measurement; authority `final`; capability `outcome measurement`; rung `claude-opus-5`/`xhigh` (tier `high`). Expected base, started HEAD, recovered HEAD and admitted HEAD are all `112df90fc76f90a66cc66d8b7db3d58d0e502905`; head tree equals index tree; staged, tracked-diff and untracked path sets are all empty. Workspace: the primary checkout, read-only — every reading below is a `git` query, a `sed`/`grep` read, an in-process import of a test module, or a parse of a runtime record; no repository file was modified and no managed probe was allocated. Execution owner and verdict owner are the same fresh protected reviewer, which the direct route permits; neither is the writer. Recovery contract retained verbatim: a CLEAN tree whose HEAD is an ANCESTOR of the expected base runs git merge --ff-only <base> and PROCEEDS; only a divergent or dirty tree stops. No fallback and no escalation fired.
- **Cost vector:** tokens — runtime-reported uncached/cached input and output counts are `unavailable` to this session and are not estimated. Money — `unavailable`, not estimated. Wall clock — admission `2026-08-26T20:36:04.847Z`; last measurement reading `2026-08-26T20:43:57Z`; report written `2026-08-26T20:46Z`; whole review under 15 minutes. No reading took more than a few seconds; the heaviest were the two in-process imports of `tests.test_report_content_contract` and `tests.test_skill_behaviour`. Coordination — 0 sub-agent launches by this run, 0 handoffs, 0 waits, 0 retries, 0 managed probe batches, 0 refusals, 0 aborted actions. Suites/baselines/mutations — this run started no test suite, no baseline and no mutation; it is a read-only measurement, and the closing report's own gate block is deliberately not re-read as evidence here. **Prompt/context bytes**, live-derived at this commit from `invocation_bytes()` against the recorded ceilings: `delivery` **123,603 B** (ceiling 137,000 B), `experience` **124,221 B** (144,000 B), `review` **111,528 B** (124,000 B), `memory` **75,523 B** (85,000 B), `design` **51,416 B** (57,000 B). This review touches no mandatory invocation path — it adds one report under `docs/audits/` — so its own delta is **0 B** in every family.

## Measurable set

All five of the source report's findings are closed. None of `OP-01`, `OP-02`, `OP-03`, `OP-04` or
`OP-05` appears in `python3 references/finding_guard.py open --root .`, which lists 101 open refs and
none from this report.

The cards that claimed them, with the outcome the closing report gave each:

| Finding | Card claiming it | Outcome in the closing report |
|---|---|---|
| `OP-01` | guide `IMPL-1` | `verified` |
| `OP-02` | guide `IMPL-2` | `verified` |
| `OP-03` | guide `IMPL-3` | `verified` |
| `OP-04` | guide `IMPL-4` | `verified` |
| `OP-05` | guide `IMPL-5` | `verified` |

No card is `partial`, `failed`, `blocked` or `not checked`, and the source report carries no
`## Finding decisions` section, so nothing is excluded on any of the named grounds. Five measured,
zero excluded — the two counts reconcile against the source report's own five-row `## Findings`
table.

Stated rather than smoothed: the closing report's `## Handoff` `State` is `blocked`, and its
`## Recommendation` is `❌ Blocked`. That block is report-level and environmental — one red
`python3 tools/concurrent_test_run.py` caused by a gate venv supplying `ruff 0.16.2` and
`coverage 7.15.4` against the repository's exact pins. It is not a card outcome. This skill's
exclusion rule keys on the card outcome, every card reads `verified`, and `finding_guard.py open`
independently agrees the five refs are closed. So the five are in scope, and the environmental block
is recorded here rather than used as a reason to measure nothing.

The guide's sixth card `IMPL-6` closes
`docs/impl-guides/code-review-report-v15-impl-guide-20260825-2251-verify-report-20260826-1231.md#IV-01`,
a finding of a different source report. One source report per run: it is not measured here and is not
counted as an exclusion of this report, because it is not this report's finding.

## Measurements

| Finding | Class | Observable | Value at emission | Value now | Read how |
|---|---|---|---|---|---|
| `docs/audits/operator-findings-20260826-1305-admission-and-effort.md#OP-01` | achieved | launch-requiring wording inside the skill's fresh-session section | 0 | **2** | the source row's `Read how`, run verbatim — exact text and literal output in `### OP-01` below |
| `docs/audits/operator-findings-20260826-1305-admission-and-effort.md#OP-02` | achieved | field matchers the blocked `## Verification moment` accepts, derived from the guard's own source | 2 | **3** | the source row's `Read how`, run verbatim — exact text and literal output in `### OP-02` below |
| `docs/audits/operator-findings-20260826-1305-admission-and-effort.md#OP-03` | achieved | record-location tokens inside the direct protected-admission record section | 0 | **2** | the source row's `Read how`, run verbatim — exact text and literal output in `### OP-03` below |
| `docs/audits/operator-findings-20260826-1305-admission-and-effort.md#OP-04` | achieved | effort tokens below `max` in the advisory calibration's `economy` row, GPT column | 2 | **0** | the source row's `Read how`, run verbatim — exact text and literal output in `### OP-04` below |
| `docs/audits/operator-findings-20260826-1305-admission-and-effort.md#OP-05` | C | sentences in the admission section constraining commits between the last writer and admission | 0 | inadmissible — the recorded command returns **0** for every possible tree | this skill's admissibility check; the reading and the proof of non-discrimination are in `### OP-05` below |

This table is not parsed by the lossless checker and mints no identity. `OP-05` is the only row
carrying forward, as `EFF-01` below; `OP-01`..`OP-04` are `achieved` and carry nothing.

A note on how the commands were resolved, because it decides one of the five classes. Every literal
`|` inside a cell of the source report's `## Expected effects` table is written as an escaped pipe,
which is the table-level escape a GFM reader removes before inline parsing. Resolving them any other
way makes `OP-01` unrunnable — its shell pipe would reach `sed` as a filename. So all five commands
below are the escape-resolved forms, and they are exactly what this repository's own CommonMark
implementation produces: `markdown_it.MarkdownIt("gfm-like")` was run over the source report's
`## Expected effects` section and each `code_inline` token's `.content` was printed. The five
resolved commands are quoted verbatim below.

### OP-01 — achieved

```console
$ sed -n '/^## FRESH SESSION REQUIREMENT/,/^## MUTATION/p' impl-verify/SKILL.md | grep -ci 'launch'
2
```

Emission recorded `0`. A count alone can be a false pass, so both matched lines were opened:

```text
3:**Run this skill through a freshly launched sub-agent**, never the implementation session. Its launch
4:call carries explicit model and effort selectors that call accepts and retains the launch receipt;
```

The section also carries `an inline top-level session cannot satisfy this requirement.` The finding's
subject was that the fresh-session paragraph never said the session must be a **launched** sub-agent
with a retained receipt. It says both now, in the section the finding named, and the effect landed.

This run is itself an independent confirmation of the same effect at the behavioural level rather
than the textual one: it was launched with explicit accepted selectors precisely because the skill
now demands it, and the launch receipt those two lines require is what the `## Review moment`
admission bullets above are built from.

### OP-02 — achieved

```console
$ python3 -c "import sys,inspect;sys.path.insert(0,'.');import tests.test_report_content_contract as m;print(inspect.getsource(m._pre_admission_moment_errors).count('.match(line) is None'))"
3
```

Emission recorded `2`. The third matcher was read rather than counted:
`_pre_admission_moment_errors` now admits `PRE_ADMISSION_BLOCKED_MISSING_COORDINATE_FIELD` beside
`VERIFICATION_MOMENT_COMMIT_FIELD` and `PROTECTED_ADMISSION_ENVELOPE_FIELD`, and below that gate it
requires exactly one such field and rejects a key outside
`DIRECT_PROTECTED_ADMISSION_REPORT_FIELDS | DIRECT_PROTECTED_ADMISSION_RECEIPT_FIELDS`. The finding's
subject was that a blocked report structurally could not name what was missing; the channel exists,
is mandatory, and is bound to the contract's own key set.

### OP-03 — achieved

```console
$ sed -n '/^### Direct protected-admission record/,/^## Step/p' references/runtime-execution.md | grep -cEi 'rollout|agent-<|\.jsonl'
2
```

Emission recorded `0`. Both matched lines are the two rows of the runtime record map — one naming
`~/.claude/projects/<slug>/subagents/workflows/<runId>/agent-<id>.jsonl` with `message.model`,
assistant-record `effort`, `agentId` and the first-record `timestamp`; the other naming
`$CODEX_HOME/sessions/<YYYY>/<MM>/<DD>/rollout-*-<threadId>.jsonl` with `session_meta.id`,
`turn_context.model`, `turn_context.effort`, and the terminal `event_msg`/`task_complete`, with
`turn_aborted` marking a writer that did not complete.

The strongest evidence for this one is not the count. The finding said each verifier re-derives the
route or blocks. This verifier did not re-derive it: it read the map, followed the Claude Code row to
its own launch receipt and the Codex row to the writer's terminal record, and both admission bullets
above were produced that way — including the `turn_aborted` distinction, which the map is what made
readable.

### OP-04 — achieved

```console
$ python3 -c "import pathlib;t=pathlib.Path('references/runtime-execution.md').read_text();row=[l for l in t.splitlines() if l.startswith('| `economy`')][0];cell=row.split('|')[3];print(sum(cell.count(k) for k in ('`low`','`medium`','`high`','`xhigh`')))"
0
```

Emission recorded `2`. The row itself, at `references/runtime-execution.md:355`, now reads its GPT
cell as `Luna at its strongest accepted effort`, so no effort token below `max` remains in it. The
finding's subject — an `economy` card resolving Luna to `xhigh` while the runtime accepts `max` — is
gone, and the wording is runtime-neutral rather than a new literal ceiling.

One presentation defect of this row is worth recording without inflating it into a finding. The
`Read how` cell wraps a double-quoted shell string containing backticks in a single-backtick code
span, so a CommonMark reader terminates the span at the first inner backtick and the rendered cell is
a truncated command. That is a **loud** failure: a reader who copies it gets a shell syntax error,
not a plausible number. The row is still admissible on the rubric's own test, because a third party
reading the report file resolves the escapes exactly as they must for `OP-01` and `OP-03`, runs it,
and gets `0` against `2` — a decision the two values settle by themselves. Nothing carries forward
from this row.

### OP-05 — class C, the finding is defective

The recorded `Read how`, resolved the same way as the four above and confirmed against
`markdown-it-py`'s own `code_inline` content, is:

```console
$ sed -n '/^## Protected independent admission/,/^## Step/p' references/runtime-execution.md | grep -ci 'intervening|between the last writer|no commit'
0
```

Emission recorded `0`. Read at face value, this is class A: the value did not move.

It is not class A. `grep -ci` selects a basic regular expression, in which `|` is a literal
character, so the pattern matches only a line containing the whole 52-character string
`intervening|between the last writer|no commit`. No line in this repository does, and none ever
will. Run against the whole file rather than the section, the same pattern still returns `0`:

```console
$ grep -rci 'intervening|between the last writer|no commit' references/runtime-execution.md
references/runtime-execution.md:0
```

The observable is therefore incapable of moving. It returned `0` before the work and returns `0`
after it, and a third party following it decides "the effect did not land" — which is false. This is
the shape `CLAUDE.md` already records from `EFF-02` of the 2146 round: a false negative
indistinguishable from "the fix never landed", surfacing at outcome review one round too late.

For completeness, and as evidence rather than as the measurement: the substance the finding asked
for **is** present. `references/runtime-execution.md:210` reads `No commit may land between the last
writer's terminal event and admission: it becomes the admitted HEAD, but no admitted writer row can
then satisfy the required HEAD equality.`, followed by the recovery sentence naming a fresh
implementation report from a writer. The sibling spelling `grep -ci 'intervening\|…'`, in which the
backslash-pipe reaches the BRE as GNU-style alternation instead of being consumed as the table
escape, returns `1` and names exactly that line. So the implementation is not at fault and the card
met its DoD; the published reading is.

The defect is confined to the `Read how` cell's `grep` flag: `OP-03`'s sibling row on the same table
uses `grep -cEi` and its alternation survives the escape correctly. `OP-05` uses `grep -ci`. Two
rows, one round, one character apart, and only one of them can report its own effect.

## Excluded from measurement

| Finding | Reason | Evidence |
|---|---|---|
| — | none excluded | all five source findings are closed on `verified` cards, none appears in `finding_guard.py open`, and all five were measured |

## Findings

| ID | Class | Severity | Closed finding | Card | Problem | Recommendation |
|----|-------|----------|----------------|------|---------|----------------|
| EFF-01 | C | ⚠️ med. | `docs/audits/operator-findings-20260826-1305-admission-and-effort.md#OP-05` | `docs/impl-guides/operator-findings-20260826-1305-admission-and-effort-impl-guide-20260826-1316.md#IMPL-5` | The expected effect is inadmissible: its `Read how` selects a basic regular expression with `grep -ci` while its pattern relies on alternation, and the table's pipe escape is consumed by the GFM reader before the shell sees it. The resulting command matches only one literal 52-character string that no line carries, so it returns `0` for every possible tree — before the work and after it. A third party following the row decides the effect did not land, which is false; the rule is present at `references/runtime-execution.md:210`. The implementation is not at fault and the card met its DoD. | Re-emit the row against a discriminating observable — the same section and the same subject, read with `grep -cEi` so the alternation survives the escape, or with a named executable guard — and record the corrected value beside it. Alternatively record an operator `rejected` decision row against the re-emission. Never edit `OP-05` in place, and never rewrite the committed source report to manufacture the reading. |

## Expected effects
| Finding | Observable | Read how | Value at emission |
|---|---|---|---|
| `docs/audits/outcome-review-operator-findings-20260826-1305-admission-and-effort-20260826-2246.md#EFF-01` | the source finding carries an admissible expected effect — one whose reading distinguishes a tree carrying the no-intervening-commit rule from a tree without it | re-run this skill's admissibility check against a re-emitted row, then execute the re-emitted command: it is admissible only if it returns a non-zero count on the current tree and `0` on a tree with the rule deleted. The corrected spelling of the recorded recipe is `grep -cEi` in place of `grep -ci`, which reads `1` today and names `references/runtime-execution.md:210` | inadmissible |

A finding with no admissible expected effect is a defect of the finding, per
`references/review-lifecycle.md`.

## Legacy historical-only EFF proposal

Proposal only. This block creates no lifecycle state, sits outside Handoff Scope, edits nothing, and
infers no operator consent. Both refs remain open until an operator confirms in conversation and a
later session writes a `## Finding decisions` report. Both were re-derived as still open from
`python3 references/finding_guard.py open --root .` at this commit.

| Finding | Proposed action | Prospective guard | Independently verified by | Revisit when |
|---|---|---|---|---|
| `docs/audits/outcome-review-latest-changes-review-20260807-1305-20260807-1728.md#EFF-01` | operator may reject after explicit confirmation | `docs/impl-guides/operator-findings-20260807-1423-design-prototype-comment-controls-impl-guide-20260807-1423.md#IMPL-03` | `docs/impl-guides/operator-findings-20260807-1423-design-prototype-comment-controls-impl-guide-20260807-1423-verify-report-20260807-1643.md#IMPL-03` | the verified direct-change contract no longer rejects a fresh source finding whose `Read how` is manual-only |
| `docs/audits/outcome-review-latest-changes-review-20260807-1305-20260807-1728.md#EFF-02` | operator may reject after explicit confirmation | `docs/impl-guides/operator-findings-20260807-1423-design-prototype-comment-controls-impl-guide-20260807-1423.md#IMPL-03` | `docs/impl-guides/operator-findings-20260807-1423-design-prototype-comment-controls-impl-guide-20260807-1423-verify-report-20260807-1643.md#IMPL-03` | the verified direct-change contract no longer rejects non-English repository-facing prose in a fresh source report |

## Next step

`/impl-guide docs/audits/outcome-review-operator-findings-20260826-1305-admission-and-effort-20260826-2246.md`

## Handoff
- Source: `docs/audits/operator-findings-20260826-1305-admission-and-effort.md`, `docs/impl-guides/operator-findings-20260826-1305-admission-and-effort-impl-guide-20260826-1316-verify-report-20260826-1722.md`
- Scope: `EFF-01`
- State: `reviewed`
- Evidence: measured at `112df90fc76f90a66cc66d8b7db3d58d0e502905`, which is this run's expected base, started head and admitted head with a clean tree. `OP-01`: the recorded `sed`/`grep -ci 'launch'` reading over the fresh-session section returns `2`, up from `0`, both matches opened and confirmed to be the launched-sub-agent requirement and the explicit-selector/receipt sentence. `OP-02`: the recorded `inspect.getsource` count over `_pre_admission_moment_errors` returns `3`, up from `2`, the third matcher confirmed to be `PRE_ADMISSION_BLOCKED_MISSING_COORDINATE_FIELD` with a mandatory single occurrence bound to the direct-admission key set. `OP-03`: the recorded `sed`/`grep -cEi` reading over the direct protected-admission record section returns `2`, up from `0`, both matches confirmed to be the Claude Code and Codex rows of the runtime record map, and the map was used in this run to locate both this verifier's launch receipt and the writer's terminal record. `OP-04`: the recorded Python one-liner over the advisory calibration's `economy` GPT cell returns `0`, down from `2`, the cell confirmed at `references/runtime-execution.md:355` to read `Luna at its strongest accepted effort`. `OP-05`: the recorded reading returns `0`, unchanged from emission, and is proven non-discriminating — `grep -ci` with a pipe-escaped alternation matches one literal 52-character string that returns `0` over the whole file as well; the rule itself is present at `references/runtime-execution.md:210`, so the defect is the published reading, not the implementation.
- Next: `/impl-guide docs/audits/outcome-review-operator-findings-20260826-1305-admission-and-effort-20260826-2246.md`
