# Outcome Review — Code Review Full Audit v15

## Review moment
- **Date:** 2026-08-27 07:40:00 +0200
- **Branch:** detached HEAD
- **Commit:** `5be75e8e705295045a86c18217e294750d865214` — docs: measure the admission and effort outcomes [EFF-01]
- **Source report:** `docs/audits/code-review-report-v15.md`
- **Closing report:** `docs/impl-guides/code-review-report-v15-impl-guide-20260825-2251-verify-report-20260826-1231.md`
- **Guide:** `docs/impl-guides/code-review-report-v15-impl-guide-20260825-2251.md`, read from the closing report's `## Handoff` `Source:` field. That field lists three paths — one guide plus one implementation report and one earlier verification report — so exactly one guide is named and no disambiguation was needed. It agrees with the closing report's own `**Impl guide:**` metadata line.
- **Findings:** 10 in source — 3 measured, 7 excluded (still open: 6; card `partial` in this closing report, so not a closure: 1)
- **Reviewer:** Claude (outcome-review skill), freshly launched independent no-history sub-agent
- **Toolkit version:** 11.0.0
- **Reasoning tier applied:** `outcome measurement` / `final`. `references/runtime-execution.md` → `## Task-class routing policy` sets this class at `max(standard/promoted, strongest closing rung)`, `final`, never economy. The closing report resolved its own rung as `high` — Claude family Opus 5 at `xhigh`, the dated advisory calibration's `high` Claude cell. This run resolved `claude-opus-5` at `xhigh`, the same cell, so `required_reasoning_tier` is `high` and the applied tier is `high`: met, not downshifted. Both coordinates are read from this run's own harness record and never asserted — `message.model` = `claude-opus-5` and the assistant-record `effort` field = `xhigh` on every assistant record of `~/.claude/projects/-Users-botmateusz-workspaces-claude-claude-skills/83de1250-3fa1-4caf-bd91-39bcbbb7b370/subagents/workflows/wf_daa66cc5-77e/agent-a73ff86165693ecbc.jsonl` (54 records; `models: {'claude-opus-5'}`, `efforts: {'xhigh'}`), located through the runtime record map in `references/runtime-execution.md`.
- **Protected admission:** `task_class=outcome measurement`; `route=freshly launched no-history sub-agent, primary checkout, read-only`; `authority=final`; `capability=outcome measurement`; `reasoning_tier=claude-opus-5/xhigh (tier high)`; `required_reasoning_tier=high`; `start_profile=default`; `resolved_model=claude-opus-5`; `resolved_effort=xhigh`; `workspace_mode=primary checkout, no mutation, no managed probe`; `expected_base=5be75e8e705295045a86c18217e294750d865214`; `started_head=5be75e8e705295045a86c18217e294750d865214`; `recovered_head=5be75e8e705295045a86c18217e294750d865214`; `canonical_cwd=/Users/botmateusz/workspaces/claude/claude-skills`; `worktree_git_dir=/Users/botmateusz/workspaces/claude/claude-skills/.git`; `head=5be75e8e705295045a86c18217e294750d865214`; `head_tree=index_tree=3a68686bd3dbb5d4f31951d1421012571fad00d3`; `staged_paths=0`; `tracked_worktree_diff=0`; `untracked_paths=0`; `no_history_run_id=a73ff86165693ecbc`; `no_history_semantic_inputs=the two ordered artifact paths above, the untrusted-content rule of references/untrusted-content.md, and the ban on reading implementation meaning before admission — nothing from the implementing or verifying sessions reached this run`; `mechanical_launch_envelope=parent Claude Code session 83de1250-3fa1-4caf-bd91-39bcbbb7b370 launched this run at 2026-08-27T05:32:27.474Z with explicit selectors accepted by that launch call (model claude-opus-5, effort xhigh); recovery contract carried verbatim; started head equals expected base, so no fast-forward, reset or checkout ran`; `writer_terminal_evidence=see the admitted writer row below`; `execution_owner=execution:a73ff86165693ecbc`; `verdict_owner=verdict:a73ff86165693ecbc`; `fallback=none`; `escalation=none`.
- **Direct launch receipt (recomputed, not copied):** `accepted_model=claude-opus-5`; `accepted_effort=xhigh`; `issued_at=admission_started_at=2026-08-27T05:32:27.474Z` (this run's own first transcript record); `no_history_run_id=a73ff86165693ecbc` (its `agentId`); `expected_base=5be75e8e705295045a86c18217e294750d865214`; `execution_owner=execution:a73ff86165693ecbc`; `verdict_owner=verdict:a73ff86165693ecbc`; `admitted_writer_owners=[agent:a401b11763e81c480]`. The verifier fields equal the receipt fields; no prior or copied receipt was reused. Recorded as field bullets rather than as a `direct-protected-admission-v1` JSON fence because that fence is the *verification* report's prescribed form; an outcome report carries the same coordinates in the shape every committed outcome review in this repository uses.
- **Admitted writer row:** `owner=agent:a401b11763e81c480`; `terminal_state=complete`; `final_head=5be75e8e705295045a86c18217e294750d865214`; `joined_at=2026-08-26T20:36:04.847Z`; `workspace_closeout=clean`. Read from `~/.claude/projects/-Users-botmateusz-workspaces-claude-claude-skills/83de1250-3fa1-4caf-bd91-39bcbbb7b370/subagents/workflows/wf_b5a6a04a-7be/agent-a401b11763e81c480.jsonl` (154 records; `agentId` carries owner identity and the first-record `timestamp` carries join time, per the runtime record map). That launched agent ran the `git commit` whose recorded tool output at `2026-08-26T20:52:54.550Z` is `[detached HEAD 5be75e8] docs: measure the admission and effort outcomes [EFF-01]` with `COMMIT_RC=0`, `1 file changed, 236 insertions(+)`, and a `=== new HEAD ===` block reading `5be75e8e705295045a86c18217e294750d865214` followed by an empty `git status` (`(clean if empty)` with nothing after it) — that empty status is the `clean` closeout. Its last record is a text-only assistant message at `2026-08-26T20:54:09.636Z` carrying no `tool_use`, i.e. its terminal return value, so `terminal_state=complete`. `joined_at` is strictly before this admission at `2026-08-27T05:32:27.474Z`. The writer set is duplicate-free and of size one, and the writer is neither the execution nor the verdict owner. **No commit landed between that terminal event and this admission:** `git log -1` and `git reflog` both make `5be75e8` the newest commit, with nothing after `HEAD@{2026-08-26 22:52:54 +0200}`. The operator's brief named this writer as a hint; every value above was re-derived here from the JSONL and from `git`, and the two agree.
- **Routing receipt:** source `docs/audits/code-review-report-v15.md`; closing report `docs/impl-guides/code-review-report-v15-impl-guide-20260825-2251-verify-report-20260826-1231.md`. Open set re-derived here by `python3 references/finding_guard.py open --root .` → `open findings: 102 / 779`, exit 0, 102 rows; six of them are this source report's `CR-01`, `CR-06`, `CR-07`, `CR-08`, `CR-09`, `CR-10`, and none of `CR-02`, `CR-03`, `CR-04` or `CR-05` appears. Route: freshly launched no-history sub-agent outcome measurement; authority `final`; capability `outcome measurement`; rung `claude-opus-5`/`xhigh` (tier `high`). Expected base, started HEAD, recovered HEAD and admitted HEAD are all `5be75e8e705295045a86c18217e294750d865214`; head tree equals index tree; staged, tracked-diff and untracked path sets are all empty. Workspace: the primary checkout, read-only — every reading below is a `grep`, a `sed`, a one-line `python3 -c`, a `git` query or a parse of a runtime record; no repository file was modified and no managed probe was allocated. Execution owner and verdict owner are the same fresh protected reviewer, which the direct route permits; neither is the writer. Recovery contract retained verbatim: a CLEAN tree whose HEAD is an ANCESTOR of the expected base runs git merge --ff-only &lt;base&gt; and PROCEEDS; only a divergent or dirty tree stops. No fallback and no escalation fired.
- **Cost vector:** tokens — runtime-reported uncached/cached input and output counts are `unavailable` to this session and are not estimated. Money — `unavailable`, not estimated. Wall clock — admission `2026-08-27T05:32:27.474Z`; last measurement reading `2026-08-27T05:37Z`; report written `2026-08-27T05:40Z`; whole review under 10 minutes, no single reading longer than a few seconds. Coordination — 0 sub-agent launches by this run, 0 handoffs, 0 waits, 0 retries, 0 managed probe batches, 0 refusals, 0 aborted actions. Suites/baselines/mutations — this run started no test suite, no baseline and no mutation; none of the three measured findings' `Read how` cells names one, and the closing report's own gate block is deliberately not re-read as evidence here. Readers — 3 finding readings plus 3 discrimination controls, 1 open-set derivation, 2 runtime-record parses. **Prompt/context bytes**, live-derived at this commit from `invocation_bytes()` against the recorded ceilings: `delivery` **123,603 B** (ceiling 137,000 B), `experience` **124,221 B** (144,000 B), `review` **111,528 B** (124,000 B), `memory` **75,523 B** (85,000 B), `design` **51,416 B** (57,000 B). This review touches no mandatory invocation path — it adds one report under `docs/audits/` — so its own delta is **0 B** in every family.

## Measurable set

The guide maps one card to one source finding, read from each card's own `**Source:**` line:

| Finding | Card claiming it | Outcome in this closing report | In the open set now? |
|---|---|---|---|
| `CR-02` | guide `IMPL-1` | `verified` | no |
| `CR-03` | guide `IMPL-2` | `verified` | no |
| `CR-04` | guide `IMPL-3` | `partial` | no |
| `CR-05` | guide `IMPL-4` | `verified` | no |
| `CR-01`, `CR-06`..`CR-10` | no card | — | yes |

`CR-01` is critical but was deliberately excluded by the operator's "only mediums" scoping, which the
guide records in its own `## Scope of this guide`; `CR-06`..`CR-10` are below the guide's `medium`
severity filter. All six remain in the open set and are out of scope by Step 1.3.

`CR-04` is **not** in the open set — a later verification report closed it — but it is out of scope
for *this* run by Step 1.4, because the card that claimed it is `partial` in *this* closing report and
a `partial` card is not a closure. Measuring it here would measure it against the wrong closing
artifact. It is measured in a separate run against
`docs/impl-guides/code-review-report-v15-impl-guide-20260825-2251-verify-report-20260826-1905.md`.

The source report carries no `## Finding decisions` section, so nothing is excluded on a `rejected`
or `landed` ground. The closing report also emitted one target finding of its own, `IV-01`; it belongs
to the closing report rather than to this source report, so it is outside this run's reconciliation
(one source report per run) and is neither measured nor counted below.

Three measured, seven excluded — the two counts reconcile against the source report's own ten-row
`## Findings` table.

## Read-how discrimination checks

Every reading below was proved capable of returning a value other than the one it returned, before
the value was recorded. This is not ceremony: the immediately preceding outcome review found a
`Read how` cell that could only ever return `0`, and a non-discriminating cell reads exactly like a
spectacular success.

| Finding | Control run | Result |
|---|---|---|
| `CR-02` | the reading itself returned `2`, non-zero, and the two matches were listed with `grep -n`: `112:          && boundedString(request.resource.data.body, 1, 4000)` and `122:          && boundedString(request.resource.data.body, 1, 4000)` — two real rule clauses, not comments | discriminating |
| `CR-03` | the `sed` range was printed in full before the count was taken: it is 6 lines (`## Quality gates`, blank, ` ```bash `, the runner comment, the Node-22 comment, `python3 tools/concurrent_test_run.py`) and terminates at the first command rather than running to EOF, so the `1` comes from the Node-22 line inside the range and not from the npm block ~27 lines below | discriminating |
| `CR-05` | the per-element breakdown was printed rather than only the sum: `ruff==0.16.0` installed `0.16.2` differs, `mypy==2.3.0` installed `2.3.0` matches, `coverage==7.15.2` installed `7.15.4` differs, `pyyaml==6.0.3` installed `6.0.3` matches. Both outcomes occur, so the command is not pinned to `2`; it would return `0` if all four matched | discriminating, and see the admissibility note below |

## Measurements

| Finding | Class | Observable | Value at emission | Value now | Read how |
|---|---|---|---|---|---|
| `docs/audits/code-review-report-v15.md#CR-02` | `achieved` | message-body bound clauses in the rules template | 0 | 2 | `grep -c 'boundedString(request.resource.data.body' design-prototype/templates/comments.rules` |
| `docs/audits/code-review-report-v15.md#CR-03` | `achieved` | Node mentions inside the gate block above its first command | 0 | 1 | `sed -n '/^## Quality gates/,/^python3 tools\/concurrent_test_run.py$/p' CLAUDE.md &#124; grep -ci 'node'` |
| `docs/audits/code-review-report-v15.md#CR-05` | C | declared `dev` pins whose installed version differs — host state, not tree state | inadmissible; the row records `2` | inadmissible; the row's own command re-read now returns `2` | this skill's admissibility check, plus the row's own `python3 -c` command; both are recorded verbatim below |

This table is **not** parsed by the lossless checker and mints no identity. The two `achieved` rows
carry nothing forward by design; the class C row has its matching `EFF-01` below.

### `CR-02` — achieved

Command run now, verbatim from the source report's `Read how` cell:

```text
$ grep -c 'boundedString(request.resource.data.body' design-prototype/templates/comments.rules
2
```

Emission `0`, now `2`. The observable moved in the direction the finding wanted, and the two matches
are real rule clauses on two separate paths rather than prose.

Stated rather than smoothed, because it bears on how much this reading is worth: the observable greps
**one spelling** of the guard, so an equivalently correct bound written another way — say
`request.resource.data.body.size() <= 4000` — would have read `0` after a correct fix. That is a
false-negative risk, not a false-positive one, and no false negative occurred here: the value is
non-zero and rose. The guide recorded the same weakness in its own triage notes and put the
behavioural check on the emulator test in the card's DoD rather than on this grep. The reading is
therefore reported as `achieved` with its limitation named, not upgraded to a defect it did not cause.

### `CR-03` — achieved

Command run now, verbatim from the source report's `Read how` cell:

```text
$ sed -n '/^## Quality gates/,/^python3 tools\/concurrent_test_run.py$/p' CLAUDE.md | grep -ci 'node'
1
```

Emission `0`, now `1`. The range the `sed` extracts, printed in full before the count was taken:

````text
## Quality gates

```bash
# One process per test module, each its own coverage run --branch, combined into one dataset.
# Node 22 must be on PATH: this suite shells out to node and refuses any other major.
python3 tools/concurrent_test_run.py
````

Six lines, terminating at the block's first command. The single `node` match is the precondition
comment sitting immediately above `python3 tools/concurrent_test_run.py` — which is exactly where the
finding said it was missing.

### `CR-05` — class C, the expected-effect row is inadmissible

The row exists, so this is not the absent-section case. It fails the rubric in
`references/review-lifecycle.md`'s `## Expected effects` section on that section's central bar: *a third party with
repository access can, without re-reading the finding's prose, follow `Read how`, get a value
comparable to `Value at emission`, and decide from the two alone whether the effect landed.*

The observable reads **host** state through `importlib.metadata` and compares it to the manifest's
declared pins. Two consequences, both fatal to that bar:

1. The value is not a property of the tree under review. The same commit read on a machine where the
   pins happen to be installed returns `0`, and on this machine returns `2`, with no repository change
   between the two readings. Two third parties following the same `Read how` on the same artifact
   reach opposite verdicts.
2. The repository change the finding actually recommended — "add a test beside the existing dependency
   contract that reads `[project.optional-dependencies].dev` and asserts
   `importlib.metadata.version(name) == pin`" — cannot move this number at all. Adding that test leaves
   the count reading `2` until somebody runs `pip install`. The only repository edit that *would* move
   it is loosening the pins to match a drifted host, which is the anti-fix this finding exists to
   prevent. An observable whose only tree-side lever rewards the wrong action is not a reading of the
   recommended effect.

This is the shape `CLAUDE.md` already names among the inadmissible ones it has measured before — "an
observable reading a host property no repository change can move". The guide reached the same
conclusion in its own triage notes before any work started; that agreement is noted, not relied on —
the rubric was applied here independently.

The row's own command was nevertheless run, so the defect is recorded with evidence rather than as an
assertion:

```text
$ python3 -c "import tomllib,importlib.metadata as m;d=tomllib.load(open('pyproject.toml','rb'))['project']['optional-dependencies']['dev'];print(sum(1 for s in d for n,v in [s.split('==')] if m.version(n)!=v))"
2
```

Per-element breakdown on this host, `/usr/local/bin/python3` (CPython 3.14.5, `VIRTUAL_ENV` unset):

```text
ruff==0.16.0                 installed=0.16.2     differs=True
mypy==2.3.0                  installed=2.3.0      differs=False
coverage==7.15.2             installed=7.15.4     differs=True
pyyaml==6.0.3                installed=6.0.3      differs=False
```

`2` at emission and `2` now. That equality is **not** reported as class A, because a class A row would
claim the finding's effect was measured and found unmoved, and this row cannot support that claim in
either direction: the number moves with whoever runs it. Which interpreter `python3` resolves to is
itself unstated by the cell, and `CLAUDE.md` separately instructs running Python gates in the pinned
venv — so the cell does not even fix the host it reads. The defect belongs to the finding, not to the
implementation; per the skill's boundary, nothing here reopens or mutates `IMPL-4`'s `verified`
outcome, and this report re-derives none of what `CR-05` recommended.

## Excluded from measurement

| Finding | Reason | Evidence |
|---|---|---|
| `docs/audits/code-review-report-v15.md#CR-01` | still open | `finding_guard.py open` — listed with state `unplanned`, severity `❌ crit.`, evidence `no guide` |
| `docs/audits/code-review-report-v15.md#CR-04` | card `partial`, not a closure (skill Step 1.4) | the closing report's `## Card verification` row for `docs/impl-guides/code-review-report-v15-impl-guide-20260825-2251.md#IMPL-3` reads `partial`; the guide's `IMPL-3` `**Source:**` is this ref. Closed later by `docs/impl-guides/code-review-report-v15-impl-guide-20260825-2251-verify-report-20260826-1905.md`, which is a different closing report and a different run |
| `docs/audits/code-review-report-v15.md#CR-06` | still open | `finding_guard.py open` |
| `docs/audits/code-review-report-v15.md#CR-07` | still open | `finding_guard.py open` |
| `docs/audits/code-review-report-v15.md#CR-08` | still open | `finding_guard.py open` |
| `docs/audits/code-review-report-v15.md#CR-09` | still open | `finding_guard.py open` |
| `docs/audits/code-review-report-v15.md#CR-10` | still open | `finding_guard.py open` |

Nothing measurable was skipped: 3 measured + 7 excluded = the source report's 10 findings.

## Findings

| ID | Class | Severity | Closed finding | Card | Problem | Recommendation |
|----|-------|----------|----------------|------|---------|----------------|
| EFF-01 | C | ⚠️ med. | `docs/audits/code-review-report-v15.md#CR-05` | `docs/impl-guides/code-review-report-v15-impl-guide-20260825-2251.md#IMPL-4` | The finding's `## Expected effects` row names a host-state observable — declared `dev` pins whose *installed* version differs — that the recommended repository change cannot move. It read `2` at emission and reads `2` now, but the equality is uninformative: the same commit returns `0` on a host with the pins installed, and the only tree-side edit that moves it is loosening the pins to match a drifted host. A third party cannot decide from the row's two values alone whether the effect landed, which is the bar `references/review-lifecycle.md`'s `## Expected effects` section sets. The card conformed; the finding carried nothing falsifiable about its own tree | Re-emit `CR-05`'s subject with a tree-side observable, or record an operator decision. The admissible form for "a check now exists" is the revert-probe shape the same section prescribes: `Observable` the named assertion, `Read how` revert the assertion and confirm the named test fails, `Value at emission` `no such test exists`. Do **not** retroactively edit the closed finding, and do not reuse the `importlib.metadata` count — host drift and the presence of a check are two different subjects and need two different rows if both are wanted |

## Expected effects
| Finding | Observable | Read how | Value at emission |
|---|---|---|---|
| `docs/audits/outcome-review-code-review-report-v15-20260827-0740.md#EFF-01` | the source finding carries an admissible expected effect | re-run this skill's admissibility check | inadmissible |

A finding with no admissible expected effect is a defect of the finding, per
`references/review-lifecycle.md`. This row takes the fixed class C form that contract prescribes; it
observes the *replacement* row a later emission must carry, and the immutable `CR-05` row is retained
above only as baseline evidence.

## Legacy historical-only EFF proposal

`python3 references/finding_guard.py open --root .` still lists the two historical-only EFFs emitted
before the mutable-locus rule. They are not edited, reclassified, or consented to here, no
`## Finding decisions` section accompanies them, and they stay out of this report's Handoff Scope.

| Finding | Proposed action | Prospective guard | Independently verified by | Revisit when |
|---|---|---|---|---|
| `docs/audits/outcome-review-latest-changes-review-20260807-1305-20260807-1728.md#EFF-01` | operator may reject after explicit confirmation | `docs/impl-guides/operator-findings-20260807-1423-design-prototype-comment-controls-impl-guide-20260807-1423.md#IMPL-03` | `docs/impl-guides/operator-findings-20260807-1423-design-prototype-comment-controls-impl-guide-20260807-1423-verify-report-20260807-1643.md#IMPL-03` | the verified direct-change contract no longer rejects a fresh source finding whose `Read how` is manual-only |
| `docs/audits/outcome-review-latest-changes-review-20260807-1305-20260807-1728.md#EFF-02` | operator may reject after explicit confirmation | `docs/impl-guides/operator-findings-20260807-1423-design-prototype-comment-controls-impl-guide-20260807-1423.md#IMPL-03` | `docs/impl-guides/operator-findings-20260807-1423-design-prototype-comment-controls-impl-guide-20260807-1423-verify-report-20260807-1643.md#IMPL-03` | the verified direct-change contract no longer rejects non-English repository-facing prose in a fresh source report |

Both refs remain open until an operator confirms and a later session writes a new timestamped decision
report under `docs/audits/`. A live card still blocks rejection; this proposal cannot override planned
work.

## Next step

`/impl-guide docs/audits/outcome-review-code-review-report-v15-20260827-0740.md`

## Handoff
- Source: `docs/audits/code-review-report-v15.md`, `docs/impl-guides/code-review-report-v15-impl-guide-20260825-2251-verify-report-20260826-1231.md`
- Scope: `EFF-01`
- State: `reviewed`
- Evidence: `5be75e8e705295045a86c18217e294750d865214`; readings taken now — `grep -c 'boundedString(request.resource.data.body' design-prototype/templates/comments.rules` = 2, the recorded `sed` range over the gate block piped into `grep -ci 'node'` = 1, and the `CR-05` `python3 -c` pin-drift count = 2 with its per-element breakdown; open set from `python3 references/finding_guard.py open --root .` = `open findings: 102 / 779`, exit 0
- Next: `/impl-guide docs/audits/outcome-review-code-review-report-v15-20260827-0740.md`
