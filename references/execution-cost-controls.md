# Execution cost controls

Read the relevant section when preparing a launch, writer dispatch or retained-evidence publication.
This procedure extends `runtime-execution.md`; the existing ledger and execution receipts remain authoritative.

### Internal redispatch bound

Each formal cycle attempt has an **internal redispatch limit**: default **1** additional
hunt→repair cycle. The guide's final Execution plan may explicitly
set `**Internal redispatch limit:** 0` through `9`; omission on an existing guide means 1.
This counts additional whole-scope review/repair batches, including a repair without a hunt.
It excludes each planned wave's first dispatch, its declared integration checkpoint, and a
worker's ordinary local edit/test loop. Repeated work for a planned wave and owner consumes a repair
unless it replaces an unlaunched reservation or resumes a confirmed worker read denial
(see below). A cycle admits one hunt, then one repair dispatch per
planned wave/owner, and one integration checkpoint; another hunt or repeated repair starts the next
cycle.

Before dispatch, supply `execution_budget` in the existing call/context; both wave CLIs accept
`--execution-budget <request.json>` with these exact fields:

```json
{"record":"docs/cycle-state/<plan stem>-ledger-YYYYMMDD-HHMM.md","feedback":"initial","kind":"planned","cycle":0,"dispatch":"attempt1-wave1"}
```

`feedback` is the execution feedback: `initial` before the First guide's first verification; a
target-IV replan guide's first pass is fed by its replan source verification, and its `prepare`
also names that report as `--verification` and lists its cards with an explicit nonempty
`--cards` (an EFF first pass adds `--attempt-context <repair-preflight JSON>`); an EFF replan
guide's first pass, which has no verification yet, by its sole `**Source:**`, the committed
`**Mode:** closing` outcome report whose `EFF-nn` findings are every card's source; any later pass by
this guide's own exact verification head admitted by repair-preflight. It is never the report's
previous verification-chain head (`report-draft-preflight.md`). `kind` is `planned`, `hunt`, `repair`, or
`integration`; extra cycles start at 1. A repair cycle numbers the attempts of one `(guide, feedback)`
pair: every wave of one attempt reserves that attempt's cycle, the next attempt of the pair takes
the next integer, and an operator grant raises the limit, not the numbering. The request is launch
input, not a state store.
The record is the live ledger that `round_close.py ledger-init` created and the package commit
carries (`package-intake.md`). With a real `Parent cycle` and no committed ledger, stop
`BLOCKED` naming `round_close.py ledger-init`; never render briefs, author launch prompts or
launch writers by hand around the refusal. The live ledger stays the input the terminal owner
reads; the terminal ledger it writes under `docs/impl-guides/` is a separate immutable output.
The existing committed cycle ledger owns the visible `## Internal dispatch cost` table. `tools/inner_redispatch.py` locks that
file, appends each reservation and commits only that record through `lifecycle_gate_dispatch.py
--commit-index` before the wave base is read, so the base contains it; its event ID joins
the existing receipt's `launch` events. Aborted reservations stay spent. A `prepare` refused after
its reservation commit launched nothing: its retry, from that commit or the base it was made on,
starts at the same commit without reserving again, while a run under the records root whose calls
already carry the dispatch keeps a second `prepare` refused. The one exception is that run's own
`--run-id` while it holds no launch evidence (below): re-preparing it at its reservation commit renews
an expired launch script's model evidence and spends nothing. Keep this section last (only the
code-owned `## Planned dispatch abandonments` appendix
may follow it). Never create a second ledger or remove
rows to make a new session, directory, dispatch ID, or edited limit regain budget.

#### Worker read denial

For a coordinator-confirmed sandbox read denial, follow the generated recovery command.
The new planned dispatch at cycle 0 carries `recovery: {"dispatch": "<original dispatch>", "run": "<absolute run directory>"}`
in its budget request. The evidence must identify the prior launch and affected cards for the
same guide, feedback, wave and owners. Keep both cost events. Each affected owner gets at
most one such continuation, limited to denied cards. An ordinary logic failure still uses
the repair budget. Never combine recovery with `abandons`.

#### Planned reservation relaunch

Only a `planned` reservation whose prepared run never launched may be replaced without spending an
additional cycle. Its relaunch uses a new `dispatch` identity and may include this optional field in
the `execution_budget` request:

```json
{"abandons":{"dispatch":"old-dispatch","run":"/absolute/prepared/run","reason":"one-line reason"}}
```

`abandons` has exactly `dispatch`, `run`, and `reason`: the earlier planned reservation, its absolute
prepared run directory, and the reason for replacing it. The guard verifies that exactly one live
planned reservation for the same writer batch is named and that its run has no launch evidence. It
commits the replacement and one row in the `## Planned dispatch abandonments` table, which the first
abandonment appends to the ledger: `Abandoned dispatch`, `Relaunch dispatch`, `Abandoned run`,
`Reason`, `Abandonment event`. A started or aborted launch stays spent; its dispatch ID is never
reused. The table is cost evidence, not a second ledger. A `prepare` refused after its reservation
commit removes its run, so `run` may name that absent directory when no run under its parent carries
the dispatch and no Workflow transcript written since the reservation launched a brief whose run is
gone or carries it; a native Codex launch writes no such transcript, so the guard cannot see one.

#### Budget approvals

The request may also carry `budget_amendments`, the committed operator approval paths of
`references/package-intake.md` in approval order, beside `abandons`:

```json
{"budget_amendments":["docs/audits/operator-decisions-budget.md"]}
```

Every chain replay the launch makes (the phase-oracle admission of `prepare` and both wave CLIs, a
target-IV replan's first pass, and the final `close-round`'s attempt admission, through the approvals
`prepare` records in its launch input) reads the cycle under them, as `resume` does. A value other than
a list of non-empty strings is refused with `INNER_REDISPATCH: budget_amendments must be a list of
non-empty strings`, before any replay or reservation write.

Native shared writers use the generated `start-native` check instead of global cleanliness:
declared disjoint sibling writes are admissible, while their own pre-existing edits and foreign
changes refuse. The launch declaration names the reservation's event, re-read from the ledger
committed at the base. This read-only startup check neither reserves again nor changes HEAD; the
existing ledger remains the only cost authority.

`wave_driver.py prepare` reserves actual writer batches and `round_evidence.py declare` reads that
reservation at the base; the native and Codex wave preparers check before provisioning, and Codex
checks before catalogue access. A Codex wave launched by `codex_wave.py` starts at a reservation
already committed (`tools/inner_redispatch.py --reserve`, below) with its briefs rendered there. Every writer launch and
protected hunt bound to a real `Parent cycle` requires this request; omitting the plan limit
still means 1. Absent parent or `none` / `none — standalone goal` means standalone execution,
which retains its existing launch path without a mandatory budget record. A final immutable
implementation report is never a mutable cost ledger. Formal `/impl-verify`, `/outcome-review`
and validated terminal/historical-reader roles retain their existing admission.
Native protected launch inventories carry the same metadata as `execution_context`;
`protected_runtime_record.preflight_and_launch` checks and reserves before invoking the transport.
For a native protected batch launched outside that callback, call `tools/inner_redispatch.py --root . --guide <guide> --wave <N>
--agent <whole-scope-batch-owner> --request <existing-launch-request> --reserve` before launching,
adding `--hunt-brief <brief.json>` when the request's kind is `hunt`.
A dispatch ID is never reused for another batch. A batch that started or aborted stays spent, and
only a prepared `planned` run with no launch evidence can use the `abandons` relaunch above.
`wave_driver.py resume <run-id>` continues the dispatch already reserved: it relaunches only that
run's native Claude writers that never returned, adds no row and spends no cycle. A completed or
`FAILED` writer, a changed brief or pair, and a new dispatch keep today's cost.

At the cap, do not start another batch, raise the limit, or mint a package. Complete the
implementation evidence and hand off to formal independent verification when its existing
readiness checks pass. Otherwise return `BLOCKED`, naming the cap and the missing readiness
condition. A local test failure is evidence for that handoff, not permission for an extra
whole-scope dispatch. The delivery-round counter remains unchanged by this internal accounting.

#### Explicit operator continuation

An operator may explicitly add a finite number of internal cycles to a pending attempt whose
recorded cap is spent: the initial one with no verification, or a later one keyed by its exact
`(guide, feedback)` pair until an implementation report names it. It is an operator exception,
never an agent's reading of a failed test. Keep the guide, package, delivery round and all
spent reservations. Record the grant with:

```bash
python3 <resolved-toolkit>/tools/inner_redispatch.py --root . --guide <same-guide> --amend-request <request.json>
```

The request contains `record`, `feedback` (as the attempt's cost rows spell it), `additional`,
`native` and `message`; optional `report` provenance is `path@commit` or `none`, and `none` for a
later attempt:

```json
{"record":"docs/cycle-state/<existing-ledger>.md","feedback":"initial","additional":2,"report":"none","native":"/absolute/path/to/original-codex-rollout.jsonl","message":"<original-user-message-id>"}
```

The `--amend-request` route reads one original operator message and retains its visible quote and
canonical SHA-256. `native` may name a Codex native JSONL record with one user `response_item`, or a
Claude Code transcript for the current `CLAUDE_CODE_SESSION_ID` with one top-level human-origin,
external user message; both accept text-only content. Harness/meta rows, sidechains, tool results,
and messages from another session are refused. The route stages an append in the existing ledger's
`## Operator budget amendments` table immediately before its cost section. Its prior-row count and
digest bind the complete spent history. The caller must establish that the quoted instruction
authorizes the requested number and scope; a found user message does not prove that meaning.
Commit the amendment before dispatch. The immutable guide limit and every old cost row stay
unchanged; the effective bound is derived from committed grants and cannot exceed 9. For a
spent limit 1, an added 2 admits consecutive repair cycles 2 and 3, never planned cycle 0 or
cycle 4. Reservations still happen before launch and aborted launches remain spent.

This route refuses an unspent cap, reused authorization, another guide/report, dirty amendment,
changed cost prefix, non-user native item, or any verification of the attempt. It does
not reopen completed delivery or reset a consumer's acceptance counter. If admission itself
needs the authorized repair, record that bootstrap deviation and its allocation before writing;
later command success cannot retroactively claim that its earlier launch passed admission.

Sequential repairs keep every original card writer receipt. Admission accepts repeated card
attribution only when Git proves the prior writer's output was delivered before the next
writer's base, by ancestry or one exact verbatim cherry-pick (paths, before/after blobs and
modes). Equal/concurrent bases and a prior writer whose output never landed remain refused.
The complete writer union, card coverage and independent verdict checks still apply.

#### Hunt dispatch

A hunt is one reservation (`kind: hunt`) under one owner however many agents run inside it —
owner `whole-scope-hunt` on the protected-hunt path, the batch owner named with `--agent` on the
manual route above — so the limit bounds how many hunts start, never how large one grows. Its
dispatch states, before launch:

- **Disjoint responsibility.** Each hunt agent owns one named defect class or area and the exact
  files, surfaces or inputs it covers; no two agents own the same one. An overlap found after
  launch is reported, not hunted twice.
- **Prior evidence reused.** Name the reports, probes and retained readings the hunt builds on,
  by path and commit, and what each already established. A prior reading is context to
  re-measure, not evidence, unless it is a block `references/protected-delivery-evidence.md`
  admits for reuse; semantic judgment never is.
- **Stopping condition per class.** A defect class is done once it has sufficient reproducible
  evidence: one minimal failing case with its exact input, command, observed and expected result,
  and the nearest passing neighbour that bounds it. Further cases of that class are explored only
  to separate a different root cause; the agent then moves to its next class.
- **Re-measuring an unchanged case** records its reason with the result: a change since the
  earlier measurement (name the commit), nondeterminism that reading could not rule out, or
  evidence the reuse rules refuse. A regression check after a change is required work, not a
  repeat.
- **Interrupted and retried work stays accounted.** An interrupted hunt keeps its reservation
  spent; a relaunch is a new `hunt` reservation against the same limit, never the old dispatch ID.
  Retries, aborted actions and reruns inside a hunt are counted in the runtime cost receipt's
  `coordination` dimension (`runtime-execution.md`); no second register is kept.

The brief is a `hunt-brief-v1` JSON — `agents` (each `agent`, `responsibility`, `surfaces`),
`prior_evidence` (each `ref` as `path@<full commit>` and what it `established`; empty when none),
`stop_rule`, `remeasure_rule`, and `cost` naming this reservation's `record` and `dispatch`. It
travels as `hunt_brief` in the protected dispatch's `envelope`, and the generated payload renders
it with these rules; on the manual route it is `--hunt-brief <file>`, each agent's prompt carries
its copy from the returned `hunt_briefs` verbatim, and `--render-hunt-brief` returns those copies
again without reserving. `tools/inner_redispatch.py` refuses, before anything is reserved or
launched: a missing brief; a brief on any protected dispatch that is not a budgeted guide hunt
(formal verification and outcome are never narrowed by one); surfaces two agents share once
normalised (equal, one containing the other, or `.`), absolute, globbed or `..` surfaces; an
evidence ref naming no file at its commit; an empty rule; another reservation's cost. That check
is structural only: whether surfaces are semantically disjoint, a repro sufficient or a
re-measurement justified stays each agent's obligation, never a verdict of the code. On the
manual route nothing records which prompts carried the copies; the protected route binds them in
its payload digest.

None of this narrows the required coverage, the regression checks, independent verification, or
the route a semantic reviewer resolves to: a hunt's cost is bounded by its brief, not by a
cheaper model.

## Writer test scope

`wave_driver.py` generates the sole structured `Test scope`: card IDs, owned files,
owned modules/targeted reproductions, and `final-integration` as whole-tree owner.
Its `test_modules_by_layout` field lists each owned `tests/*.py` module once for `default`
and once for `PLUMBRULE_TEST_ARTIFACT_LAYOUT=new`.
A message-text change runs every module that spells the message, whole and in both layouts
(`G-449-D18`): each old message a card names on its `- Pinned text:` Scope line adds the modules
`gate_depth.test_reach` selects for it, each half for its own layout.
Quoted card baselines, hazards and project-wide gate instructions are requirements for that
checkpoint, not permission for each writer to run them. Missing fast/wave lanes keep the
writer scoped; unavailable targeted execution is reported to integration. Full gates and
independent verification retain their existing rules, including safe evidence reuse.

A non-final `close-round` checks its own wave in a clone of the integrated head (`G-449-D10-B`,
`D22`). Where the target carries `tools/gate_depth.py`, it runs the modules
`gate_depth.test_reach` selects over the wave diff, each layout half once, and `ruff` plus
`mypy` over that diff's Python paths; a red reached module refuses the close by module and
layout, and the handover's next step is its repair, never the next wave's `prepare`. Elsewhere
it records the reach step as not applicable. Every non-final close runs the readings of the
wave's cards that carry one, and a wave whose execution-plan heading carries the word
`cross-module` also runs the full gate; the final close keeps its steps.

The writer runs each targeted check through `<resolved-toolkit>/tools/writer_checks.py`, whose ledger the scope
names (`checks_ledger`). A capability counts as unavailable only when that runner measured it
in the writer's own sandbox or a check met the refusal, never from a setting such as
`network_access`. The runner starts no check needing a denied capability. After a family's
first environment refusal it starts none of that family's checks or repetitions, while other
families keep running. What it did not run stays pending for `pending_owner`, never a pass,
never a product defect and never a card failure. The writer pastes the `pending` output into its report. Final
integration treats each pending command as a claim: it runs the admitted ones on the
integrated tree, outside the writer's sandbox, and records their exit status in the
implementation report. That status is integration evidence, never a verification verdict.
The runner never widens a sandbox and never executes a pending check itself.

Transported writer calls carry `writer_dispatch` (base, brief path, test scope, plus an optional
`decisions` member naming a decision-bearing agent's decisions input and its SHA-256). The public
`round_evidence.py declare` path and Codex wave preflight regenerate the entire brief and
compare the actual launch prompt, so an appended override, altered scope, stale prefix or
later native wrapper refuses before admission. Native generated wrappers bind the exact
brief SHA-256 and require the worker to refuse changed bytes. Regenerate briefs for later
repairs; never append a second task/test suffix or author launch prompts by hand. Operator
gate answers and approved criteria reach a writer only through `--decisions` on `wave_driver.py
prepare` or `codex_wave.py`, rendered into the brief's code-owned section; never insert them by hand.

## Retained-evidence publication

Publication classifies only flat `docs/cycle-state/evidence/round-N/<name>.json|txt|md`
files (also under the existing `docs/plumbrule/` root) as retained evidence, with un-padded `N`;
`observe` and `ledger-init` retain the O(0) open-set snapshot under `round-0/`, or under the
predecessor's spent-round count for a metadata successor. The staged blob must be a non-executable regular file, at most 256 KiB,
readable UTF-8 without unsafe control bytes; JSON must be an object or array with unique
keys, finite numbers and at most 64 nesting levels. Executable modes, script shebangs
(including BOM-prefixed ones), recognizable Python programs and common shell command
signatures retain the integration gate, even in `.txt` or `.md`. These conservative
signatures can also select integration for a retained source excerpt; no arbitrary prose
is evaluated to prove it inert. Invalid or unreadable candidate data refuses publication.
A text file named for a program (`probe.swift.txt`, `read.py.txt`) keeps it as well, in
any directory. Unrecognized paths and extensions keep their normal gate class. This data-only class keeps all Markdown,
integrity and lifecycle readers without selecting the toolkit's Python/shell/Node integration
block. A real executable or configuration change in the same staged set still selects that
block. Retained bytes neither become lifecycle state nor authorize any command inside them.

## Pre-close sequence

A round's coordinator runs these in order, once per wave from step 3 on. Each command carries the
flags its own argument parser requires; placeholders in angle brackets are the round's own values.

Before step 1, write `<facts.json>`, the one file `package-preflight` and `ledger-init` read. This is its
minimal shape; every key below is read, and each path may be written in its `docs/` or its
`docs/plumbrule/` spelling because the reader folds both to one identity:

```json
{
  "pointers": {
    "root_sources": ["docs/audits/<source>.md"],
    "work_source": "docs/audits/<source>.md",
    "closure_guide": "docs/impl-guides/<first-guide>.md",
    "current_guide": "docs/impl-guides/<first-guide>.md",
    "severity_floor": "medium",
    "round_bound": 50,
    "target_open_refs": ["docs/audits/<source>.md#OP-01"],
    "global_open_set": ["docs/audits/<source>.md#OP-01"]
  },
  "terminal_context": {
    "goal_doc": "docs/impl-guides/<first-guide>-goal.md",
    "goal_sha256": "<64 lowercase hex characters: the SHA-256 of the goal doc's bytes>",
    "first_guide": "docs/impl-guides/<first-guide>.md",
    "parent_cycle": "docs/cycle-state/<cycle-plan>.md",
    "entry_guide": "docs/impl-guides/<first-guide>.md",
    "severity_floor": "medium",
    "start_profile": "default",
    "business_criterion_ids": ["BC-1"]
  },
  "target_cards": ["docs/impl-guides/<first-guide>.md#IMPL-1"],
  "target_findings": ["docs/audits/<source>.md#OP-01"],
  "attempted_cards": ["docs/impl-guides/<first-guide>.md#IMPL-1"]
}
```

`goal_doc` is the first guide's own name with `-goal` before the extension, `target_open_refs` is a
subset of `target_findings`, and `parent_cycle` names a real cycle plan, because `ledger-init`
refuses a standalone Goal. The pointers may also carry an optional `entry_projection`.

1. `package-preflight` admits the editable package before the ledger exists. It is the identity-only
   check: pass `--facts` alone and no `--root`. This is the source's "`--before-ledger`" check, and no such
   flag exists. Copied verbatim before any ledger exists it prints `package-identity-preflight-v1`,
   which admits identity only and no execution.

```text
python3 <resolved-toolkit>/tools/round_close.py package-preflight --facts <facts.json>
```

2. `ledger-init` creates and stages the cycle's live ledger once, and never commits.

```text
python3 <resolved-toolkit>/tools/round_close.py ledger-init --root <target-repository> --facts <facts.json>
```

It prints the `ledger` and `stages` paths it created, relative to the target repository. Only then
run the full check with `package-preflight` over them: placed before `ledger-init` it fails on the
missing ledger.

```text
python3 <resolved-toolkit>/tools/round_close.py package-preflight --root <target-repository> --facts <facts.json> --ledger <ledger> --stages <stages>
```

3. `plan-admission` dry-runs one wave's ownership before anything is launched.

```text
python3 <resolved-toolkit>/tools/round_evidence.py plan-admission --guide <guide> --root <target-repository> --wave <N>
```

4. `wave_driver.py prepare` makes the wave's single batch reservation, then renders the briefs, the calls
   and `launch.workflow.js` in the run directory. Reserve nothing before it: a prior
   `inner_redispatch.py --reserve` makes it refuse `dispatch already reserved`, because that command serves
   only the direct or Codex routes that never call `prepare`.

```text
python3 <resolved-toolkit>/tools/wave_driver.py prepare <guide> <N> <base> --root <target-repository> --execution-budget <request.json> --run-id <run-id>
```

5. `args.launchedAt` is the launch instant: start `<run-dir>/launch.workflow.js` with the Workflow
   tool and the args below, in epoch milliseconds read at that moment; the script reads no clock.

```text
{"launchedAt": <epoch milliseconds at launch>}
```

6. `close-round --final` retains, commits and closes the last wave and runs the official gates.

```text
python3 <resolved-toolkit>/tools/wave_driver.py close-round <N> <run-id> --root <target-repository> --workflow-dir <Workflow directory> --final
```

A single-wave final close carries no `--collection`. A multi-wave final close carries each earlier
wave's own `collect.json`, one repeated `--collection` per wave, ahead of this wave's; without
them `launch-verify` refuses the missing card receipts.

```text
python3 <resolved-toolkit>/tools/wave_driver.py close-round <N> <run-id> --root <target-repository> --workflow-dir <Workflow directory> --final --collection <earlier wave's collect.json> --collection <another earlier wave's collect.json>
```

The final close's `handover.md` `## Post-close sequence` and the `verify.workflow.js` that `launch-verify`
writes beside its `dispatch-calls.json` are what follow.

After an outcome review emits an `EFF` finding, the next observation and every later resume carry the
accounting of the entering refs: `observe` takes `--outcome-accounting` with the closing report(s) and
one `--target-subset` per ref the replay admits, and `resume` takes `--outcome-accounting` beside
`--outcome`.

```text
python3 <resolved-toolkit>/tools/round_close.py observe --root <target-repository> --ledger <ledger> --iter <n> --delivery-round <round> --phase <phase> --guide <guide> --target-subset <ref> --round-cost <cost> --progress-render --gate <gate> --terminator <terminator> --previous <snapshot> --outcome <closing report> --outcome-accounting <accounting.json>
```

```text
python3 <resolved-toolkit>/tools/round_close.py resume --root <target-repository> --guide <guide> --verification <verification report> --ledger <ledger> --outcome <closing report> --outcome-accounting <accounting.json>
```

## Compact orchestrator stdout

`compact-orchestrator-stdout`: the orchestrator sends verbose gate, test and diff output to a scratch
file outside the repository and reads only its tail (`tail -n 40`) plus the command's own exit status,
because every printed line re-enters its cached context on each later turn. The full log stays on disk
as the evidence; the gate's captured exit status stays its verdict.

## Planner pre-flight checks

Before manual grep, run `python3 <resolved-toolkit>/tools/plan_facts.py --root . --source <source report>` once: `files` saves path-by-path location checks, `test_reach` saves test-module sweeps, `budgets` saves fixture and skill-size arithmetic, and `test_classes` saves opening large reached test modules.

The guide readers of `tests/test_runtime_execution_contract.py` run in the gate over the newest guide, so
a planner that meets them first spends no round on their refusals. `newest_guide_subjects` chooses the
guide the gate reads: the staged one, else the newest of the committed additions plus the guide-shaped
paths staged as new, never an untracked or unstaged draft. `reading_at_guide_time_scope_defects` names a
card whose reading names none of its owned paths, `required_removal_paths` lists the paths a card's
instruction makes absent, `card_required_modification_path_defects` names a path a card must change that
its Scope or agent line omits, and `guide_card_plan_assignments` reconciles every card with its agent and
wave. Before staging a draft guide, run them over its path from the toolkit root; each empty list is a
reader that finds nothing:

```text
python3 -c "import sys,pathlib as P;sys.path.insert(0,'.');from tests import test_runtime_execution_contract as T;g=P.Path(sys.argv[1]).read_text(encoding='utf-8');print(T.reading_at_guide_time_scope_defects(g),T.card_required_modification_path_defects(g),T.guide_card_plan_assignments(g)[2],[(i,T.required_removal_paths(b)) for i,b in T.implementation_card_blocks(g)])" <draft-guide.md>
```

A source `Read how` command never swallows `TypeError` or `ValueError` with a bare `except Exception:`.
A swallowed error prints the value at emission whatever the tree holds, so the reading cannot move; that is a
defect of the finding, not of the implementation, and `outcome-review` records it as one.
