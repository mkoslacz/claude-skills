*plumbrule v14.0.0*

# Outcome Review — operator findings 20260908-1112, the round-21 package

## Review moment
- **Date:** 2026-09-08 16:55:00 +0200
- **Branch:** main
- **Commit:** `8a763f3026a38c3098fa296276c7210363be47f0` — registers: F-105 and D-47 — the display nothing emits, and the convergence gate on IMPL-2
- **Source report:** `docs/audits/operator-findings-20260908-1112-round-21-package.md`
- **Closing report:** `docs/impl-guides/operator-findings-20260908-1112-round-21-package-impl-guide-20260908-1205-verify-report-20260908-1633.md`
- **Guide:** `docs/impl-guides/operator-findings-20260908-1112-round-21-package-impl-guide-20260908-1205.md` — read from the closing report's `## Handoff` `Source:` field and from nowhere else. That field names three values; exactly one is a guide, the other two are this package's implementation report and its previous verification-chain head, so no disambiguation was needed and no path discovery was performed.
- **Findings:** 7 in source — 6 measured, 1 excluded (still open: 1)
- **Reviewer:** Claude (outcome-review skill), a freshly launched no-history sub-agent with no history of the implementation or its verification
- **Toolkit version:** 14.0.0
- **Protected admission:** **BLOCKED on the writer-provenance half; admitted on every other coordinate.** The code-owned route refuses at this HEAD and its refusal is recorded verbatim in `### Recomputed admission, verbatim tool output` rather than smoothed; `### The base deviation, named` says exactly what is missing. That refusal is not incidental to this run — it is `OP-01`'s own subject, reproduced one round after `OP-01` closed, and `EFF-01` below carries it. Complete recomputed envelope: `task_class=outcome measurement`; `route=freshly launched no-history sub-agent on the Claude Code harness, workflow wf_1e7fcf47-7b2, primary checkout for read-only derivation plus lazily created detached managed probe worktrees for every pre-round and mutating reading`; `authority=final verdict owner`; `capability=model and effort read back from this run's own native launch record, not from a default`; `reasoning_tier=final`; `required_reasoning_tier=final` (the maximum of the `standard/promoted` floor and the strongest closing rung, the closing verification's `high` / `claude-opus-5` / `xhigh`); `start_profile=default`; `resolved_model=claude-opus-5`; `resolved_effort=xhigh`; `workspace_mode=shared working directory, read-only in the primary checkout, serialized managed probe worktrees for the pre-round arm and for the one mutating probe`; `expected_base=8a763f3026a38c3098fa296276c7210363be47f0`; `started_head=8a763f3026a38c3098fa296276c7210363be47f0`; `recovered_head=8a763f3026a38c3098fa296276c7210363be47f0` (no recovery needed; started head equals expected base); `canonical_cwd=/Users/botmateusz/workspaces/claude/claude-skills`; `worktree_git_dir=/Users/botmateusz/workspaces/claude/claude-skills/.git`; `head=8a763f3026a38c3098fa296276c7210363be47f0`; `head_tree=df26ab0f99212734f8b774a96929c3b45fdf8b64`; `index_tree=df26ab0f99212734f8b774a96929c3b45fdf8b64` (equal, both re-derived here); `staged_paths` empty at admission; `tracked_worktree_diff` empty; `untracked_paths` empty; `no_history_run_id=a11fafeebb77dceb0` (this launch's own `agentId`, not the parent `sessionId` `85be2667-1d76-4647-8140-b1a71a5d8b88`); `no_history_semantic_inputs` the two ordered argument paths of this run plus `references/untrusted-content.md` and the ban on taking any value from the implementation report, the guide or the verification; `mechanical_launch_envelope` the Claude Code launch record `~/.claude/projects/-Users-botmateusz-workspaces-claude-claude-skills/85be2667-1d76-4647-8140-b1a71a5d8b88/subagents/workflows/wf_1e7fcf47-7b2/agent-a11fafeebb77dceb0.jsonl`, whose first `assistant` record carries `message.model` `claude-opus-5` and top-level `effort` `xhigh` at `2026-09-08T14:38:58.977Z`; `writer_terminal_evidence` two `worker-terminal-receipt-v1` records in the round's own collection — the delegated Codex writer `01a08142-cfb7-7d10-8ee3-818ecdc7244e` and `orchestrator:integration`, both `complete` with `workspace_closeout` `clean` — which reach `6135d2330056be3a388d059989c997bf0336aa1a` and **not** this HEAD; `execution_owner=outcome-reviewer:a11fafeebb77dceb0`; `verdict_owner=outcome-reviewer:a11fafeebb77dceb0`, both disjoint from both writer owners; `fallback` none exercised; `escalation` none.
- **Routing receipt:** source — the two exact paths above, supplied as arguments, never discovered. Open set re-derived here by `python3 references/finding_guard.py open --root .` → `open findings: 115 / 1166`, exit 0; that listing carries `OP-02` of this source report and none of the other six, so the closed set is exactly six. `python3 references/finding_guard.py check --root . --base HEAD` → `finding guard: ok (1166 findings, 1231 cards, 115 open); 995 artifacts in scope, 995 Git-visible, 0 changed since the base`, exit 0. Route Claude Code workflow sub-agent; authority final verdict owner; capability accepted model and effort read back from the launch record; rung `final` / `claude-opus-5` / `xhigh`. Expected base `8a763f3026a38c3098fa296276c7210363be47f0`; started HEAD the same; HEAD, `git write-tree` and `git status --porcelain` re-read before and after every probe batch and unchanged (`df26ab0f99212734f8b774a96929c3b45fdf8b64`, 0 dirty paths, both times). Workspace: the primary checkout for read-only derivation, two serial detached managed probe owners — `verifier:outcome21-20260908-1644` for the pre-round arm and `verifier:outcome21-migrate-20260908-1650` for the one mutating reading. Execution owner and verdict owner both `outcome-reviewer:a11fafeebb77dceb0`. No fallback, no escalation.
- **Concurrent-pair collisions:** `0 collisions`, `corpus: 62 concurrent pairs`, `shared-file arm: 0 pairs share a declared file`, `subject arm: 4 commits name two or more cards` — Step 6's recipe extracted programmatically from `outcome-review/SKILL.md` at this commit, unmodified, and run from the repository root against the guide named above and the round's range `a4a2138e301e51c5355ab39b3f7ec660a9a20af4..8a763f3026a38c3098fa296276c7210363be47f0`, exit 0. The **shared-file arm could not fire** over this range: the guide's own execution plan states that all eight agents own disjoint file sets, so no concurrent pair shares a declared file and that arm is structurally unable to produce a hit. The **subject arm could** and reached four commits — `7bdbebc` (`IMPL-10, IMPL-12`), `8e36bb9` (`IMPL-4, IMPL-6`), `b609ed8` (`IMPL-5, IMPL-8`) and `174ad4d` (`IMPL-1, IMPL-7`) — each naming a pair one agent ran in sequence (agents 7, 5, 3 and 2 respectively), correctly not a concurrent pair. So this `0 collisions` is one live arm returning nothing plus one dead arm, never "packing was checked on both arms and found sound". Full verbatim output in `## Round-completion reading`.
- **Cost vector:** tokens — read from this run's own native record and not estimated, summed over the 158 assistant records carrying a `usage` object at the moment this line was frozen: 316 uncached input, 399,842 cache-creation input, 26,711,916 cache-read input, 26,496 output, 27,138,570 total. Money — `unavailable`, not estimated; this runtime records no pricing in the native record. Wall clock — `2026-09-08T14:38:57.014Z` to `2026-09-08T14:51:59.275Z` at the moment this line was frozen, about 13 min. Local counts: two serial managed probe owners, nine probe children (one interpreter/HEAD identity check plus the seven pre-round readings, plus one `finding_guard.py migrate` attempt), every reading child exit 0 and the migrate child exit 1 by design; seven verbatim readings at HEAD in the primary checkout; four code-owned admission commands; one live registry exercise, one live `tier_honouring` re-derivation against the round's own records directory, one end-to-end resolver experiment in a disposable git repository outside the checkout, one live run of the shipped `proxy_reading_defects` reader over the source report. Coordination — one launch, no sub-launches. Prompt/context bytes: the two argument paths total 68,233 B (source report 22,568 B, closing report 45,665 B); the guide read for its card-to-finding mapping is 59,277 B; `outcome-review/SKILL.md` is 34,100 B; `references/untrusted-content.md` is 3,421 B.

### Recomputed admission, verbatim tool output

Derived here with this run's own native record and the round's own evidence collection. No coordinate
was hand-typed and no value was copied from the round's implementation report or its verification.

```text
$ python3 tools/round_evidence.py admitted-state --root . \
    --collected <scratchpad>/round21/repair2/collected2.json \
    --runtime claude --native <this run's own native record> \
    --execution-owner outcome-reviewer:a11fafeebb77dceb0 \
    --verdict-owner outcome-reviewer:a11fafeebb77dceb0 --output <state>
round evidence blocked: admitted tree changed paths differ from terminal writer union
exit=1

$ python3 tools/round_evidence.py admitted-state --root . \
    --collected <scratchpad>/round21/repair2/collected2.json \
    --probe --head 8a763f3026a38c3098fa296276c7210363be47f0
round evidence blocked: admitted tree changed paths differ from terminal writer union
exit=1

$ python3 tools/round_evidence.py admitted-state --root . \
    --collected <scratchpad>/round21/repair2/collected2.json \
    --probe --head 6135d2330056be3a388d059989c997bf0336aa1a
round evidence blocked: admitted head 6135d2330056be3a388d059989c997bf0336aa1a is not the checkout's HEAD 8a763f3026a38c3098fa296276c7210363be47f0
exit=1

$ python3 tools/launch_preconditions.py --root . \
    --expected-base 8a763f3026a38c3098fa296276c7210363be47f0 \
    --admission-collection <scratchpad>/round21/repair2/collected2.json
admission is stale: admitted tree changed paths differ from terminal writer union
exit=1
```

`tools/protected_runtime_record.py` was therefore never reachable: its `--state` argument is
mandatory and its only legal producer is the `admitted-state` call above, which refuses. A record
hand-assembled in Markdown is explicitly not evidence, so none was written.

### The base deviation, named

The refusal is exact, and I derived what causes it rather than accepting the message. The round's two
terminal receipts share the earliest base `6371f8bc3c6dab3d2fd426679376405ef1ebe09e` and their union
is three paths:

```text
docs/impl-guides/operator-findings-20260908-1112-round-21-package-impl-guide-20260908-1205-impl-report-20260908-1610.md
tests/test_lifecycle_gate_dispatch.py
tools/lifecycle_gate_dispatch.py
```

`git diff --name-only 6371f8bc3c6dab3d2fd426679376405ef1ebe09e 8a763f3026a38c3098fa296276c7210363be47f0`
returns six, so three paths at this HEAD are produced by no terminal writer:

```text
docs/cycle-state/review-cycle-delivery-20260904-2130-decisions-20260904-2130.md
docs/cycle-state/review-cycle-delivery-20260904-2130-failures-20260904-2130.md
docs/impl-guides/operator-findings-20260908-1112-round-21-package-impl-guide-20260908-1205-verify-report-20260908-1633.md
```

They arrived in `6f98342` (the verification report) and `8a763f3` (the two registers), both committed
above the round's last capture. This is the shape `F-96` recorded in round 20 and `OP-01` was emitted
to end: a report commit and a register commit with no terminal evidence writer, and no further
capture taken before the round's next admission-requiring delegation, which is this one.

## Round-completion reading

Step 6's recipe, extracted programmatically from `outcome-review/SKILL.md` at this commit and run
unmodified from the repository root:

```text
$ python3 <extracted recipe> docs/impl-guides/operator-findings-20260908-1112-round-21-package-impl-guide-20260908-1205.md a4a2138e301e51c5355ab39b3f7ec660a9a20af4..8a763f3026a38c3098fa296276c7210363be47f0
0 collisions
corpus: 62 concurrent pairs
shared-file arm: 0 pairs share a declared file
subject arm: 4 commits name two or more cards
```

The `shared-file arm` figure is `0`, so that arm could not fire over this range at all; the subject
arm reached four commits and correctly matched none, because each names a same-agent sequence. Read
the count as one live arm returning nothing, not as a two-armed check that passed.

## Readings at HEAD, verbatim

Each `Read how` cell was extracted programmatically from the source report's `## Expected effects`
table — never retyped — written to a file, and executed with `bash` from the repository root at
`8a763f3026a38c3098fa296276c7210363be47f0`. `git write-tree` and `git status --porcelain` were read
immediately before and after the batch and are identical (`df26ab0f99212734f8b774a96929c3b45fdf8b64`,
0 dirty paths).

```text
$ OP-01
{'start-impl/SKILL.md': {'mentions': 2, 'states_ordering': True}, 'impl-verify/SKILL.md': {'mentions': 3, 'states_ordering': True}, 'tools/round_evidence.py': {'mentions': 2, 'states_ordering': False}, 'tools/wave_driver.py': {'mentions': 0, 'states_ordering': False}}

$ OP-03
{'runtime_exclusions': 0, 'runtime_inclusions': 0, 'binary_name_checks': 0, 'cards_flag_in_codex_wave': True, 'registry_symbol': True}

$ OP-04
{'progress_status_fields': 13, 'names_delegated_implementer': True, 'names_agent_tier_stats': True, 'emits_after_each_stage': True}

$ OP-05
{'under_docs_plumbrule': 1, 'under_docs_total': 1114}

$ OP-06
{'references/continuous-mode.md': 3, 'tests/test_foreign_repo_gate.py': 5, 'review-cycle/SKILL.md': 0}

$ OP-07
{'areas': 24, 'executable_readings': 2, 'areas_stating_the_comment_rule': 1, 'absolute_thresholds': 4, 'derived_from_target_thresholds': 2}
```

`OP-02`'s cell was executed in the same batch and returns `{'guard_symbol': True, 'writer_facing_copies': 0}`; it is recorded here only because the batch ran it, and it is measured into no closure — `OP-02` is open.

## The same readings on the pre-round tree, verbatim

The forward-discrimination test's backward half. Managed detached worktree pinned to
`a4a2138e301e51c5355ab39b3f7ec660a9a20af4` — the round-21 guide commit, before any card landed —
owner `verifier:outcome21-20260908-1644`, capacity limits `--max-live-owners 2`,
`--max-managed-bytes 3221225472`, `--min-free-bytes 2147483648`; eight children, all exit 0; the
child confirmed its own `git rev-parse HEAD` is that SHA before any reading ran, and the read-only
audit after close reports `managed_path_count` 0 and `allocated_bytes` 0.

```text
$ OP-01 (pre-round, a4a2138)
{'start-impl/SKILL.md': {'mentions': 0, 'states_ordering': False}, 'impl-verify/SKILL.md': {'mentions': 1, 'states_ordering': False}, 'tools/round_evidence.py': {'mentions': 2, 'states_ordering': False}, 'tools/wave_driver.py': {'mentions': 0, 'states_ordering': False}}

$ OP-03 (pre-round, a4a2138)
{'runtime_exclusions': 3, 'runtime_inclusions': 1, 'binary_name_checks': 3, 'cards_flag_in_codex_wave': False, 'registry_symbol': False}

$ OP-04 (pre-round, a4a2138)
{'progress_status_fields': 7, 'names_delegated_implementer': False, 'names_agent_tier_stats': False, 'emits_after_each_stage': False}

$ OP-05 (pre-round, a4a2138)
{'under_docs_plumbrule': 0, 'under_docs_total': 1106}

$ OP-06 (pre-round, a4a2138)
{'references/continuous-mode.md': 1, 'tests/test_foreign_repo_gate.py': 0, 'review-cycle/SKILL.md': 0}

$ OP-07 (pre-round, a4a2138)
{'areas': 24, 'executable_readings': 1, 'areas_stating_the_comment_rule': 1, 'absolute_thresholds': 4, 'derived_from_target_thresholds': 0}
```

Five of the six reproduce their recorded `Value at emission` byte-for-byte, so no `achieved` below is
the "same value before and after" false pass the rule exists to catch. The sixth, `OP-05`, reproduces
`under_docs_plumbrule` `0` exactly and reads `under_docs_total` `1106` against the recorded `1103`:
that key is a corpus count of every `.md` under `docs/`, measured at emission at `275b3ed` and read
here three lifecycle artifacts later. It moves with any committed artifact and belongs to the class
`references/review-lifecycle.md` calls a whole-graph count; only the first key carries `OP-05`'s
subject, and `EFF-03` records what that first key can and cannot see.

## What the readings do not say

Three findings were checked past their own cells, because a cell can move while the thing it names
does not. Every value below is a command run now, in this session.

### `OP-04` — the display nothing emits

The cell's fourth key, `emits_after_each_stage`, tests whether any of four phrases appears in
lowercased `review-cycle/SKILL.md`. It moved `False` → `True`, and what moved it is one heading:

```text
$ grep -n -i -E "after each stage|after every stage|after each phase|after every phase" review-cycle/SKILL.md
416:## Status after each stage
```

The section under it instructs a reader to "print `progress-status`'s display for the current guide
before moving to the next step". Four readings against that promise:

- **Nothing executable emits it.** `tools/` holds 21 modules and none is a status reader; the
  display is a Markdown template in `progress-status/SKILL.md` (`## Output — one fixed table…`,
  three parts, eleven rows, twelve header fields) that an agent fills in by hand from the guide,
  the chain, the registers and the graph.
- **No instance of it exists anywhere in the tree.** `grep -rn "^# Progress — " --include='*.md' .`
  returns exactly one hit, and it is the template's own placeholder line inside
  `progress-status/SKILL.md`. Count of files carrying a rendered display: 0.
- **Its reader reads the sentence, not the emission.** `ProgressStatusDisplayTests` in
  `tests/test_continuous_mode_contract.py` has six tests; every one reads the text of
  `progress-status/SKILL.md` or `review-cycle/SKILL.md`. `test_review_cycle_states_the_after_each_stage_rule`
  asserts the phrase is present and `test_removing_the_after_each_stage_rule_reddens` asserts that
  renaming the heading removes it. No test observes any stage.
- **Five committed stages have passed since it landed and none recorded a display.** The heading
  entered at `8e36bb9`; between that commit and this HEAD the repository committed
  `…-verify-report-20260908-1436.md`, `…-impl-report-20260908-1520.md`,
  `…-verify-report-20260908-1538.md`, `…-impl-report-20260908-1610.md` and
  `…-verify-report-20260908-1633.md` — five stages of the cycle — and the tree holds no display for
  any of them. This outcome review is the sixth.

The operator's own record of the same gap is `F-105` in
`docs/cycle-state/review-cycle-delivery-20260904-2130-failures-20260904-2130.md`; that is their
chat-side observation, not a reading of mine, and I record it as theirs.

### `OP-05` — a marker, not a migration

`under_docs_plumbrule` moved `0` → `1`. The one file is `docs/plumbrule/README.md`, 604 B, which
states in its own words that "This repository predates the root and keeps its artifacts under
`docs/audits/` and `docs/impl-guides/`". It is the new root's marker; it is not a lifecycle artifact
and the reading cannot tell the two apart, because it counts every `.md` under `docs/plumbrule`.

The two halves of the recommendation that could be measured here both landed, and I exercised them
rather than reading the code:

- **Both roots resolve.** `references/finding_guard.py`'s `ARTIFACT_ROOTS` is
  `('docs/audits/', 'docs/impl-guides/', 'docs/plumbrule/audits/', 'docs/plumbrule/impl-guides/')`.
  End to end in a disposable git repository outside this checkout: a report written to
  `docs/plumbrule/audits/review-v1.md` is parsed, its `CR-01` reaches `open` as
  `docs/audits/review-v1.md#CR-01` (identity folded, as the contract says), and `check` exits 0.
- **Automigration refuses by name.** Run in a detached managed worktree pinned to this HEAD, owner
  `verifier:outcome21-migrate-20260908-1650`, never in the checkout:

```text
$ python3 references/finding_guard.py migrate --root .
ERROR: a committed citation would be rewritten: docs/audits/code-review-report-v11.md cites `docs/audits/code-review-report-v11.md#CR-01`. Every committed lifecycle artifact is immutable, so that ref can never be repaired; this repository keeps its existing root and both roots resolve
exit=1
```

The half that did not land is the one the recommendation opens with — "Artifacts are born under
`docs/plumbrule/`". Measured over the 30 installed skills at this HEAD: **26 cite a bare
`docs/audits/` or `docs/impl-guides/` path, 0 name `docs/plumbrule/`, and 15 carry an explicit save
instruction under the bare root** — `conversion-review`, `extended-code-review`, `impl-guide`,
`impl-verify`, `merge-reviews`, `open-threads`, `outcome-review`, `pragmatic-review`,
`product-review`, `redo-code-review`, `review-cycle`, `start-impl`, `tests-review`, `ux-review`,
`vault-review`. A repository the toolkit newly enters today still receives its artifacts under the
bare root, because no writer was told otherwise. Reader half shipped, writer half did not.

### `OP-03` — exercised for real, and its close path measured

This is the one finding of the six whose delivery was put to work rather than only read.

- **The registry refuses an unregistered name by name**, exercised live:
  `registered_runtime('gemini')` → `UNREGISTERED_RUNTIME: 'gemini' is not a registered runtime;
  registered: claude, claude-code, codex`; the same for `'glm'`, and an empty name returns
  `UNREGISTERED_RUNTIME: launch call names no runtime`. `codex` and `claude` return entries carrying
  `adapter`, `advisory_section`, `binary_name`, `capabilities`, `catalogue_probe`, `label`, `name`,
  `pair_resolver`, `pair_source`, `sandboxes` and `thread_client`.
- **The capability floor is data, not prose:** `codex` carries `['implementation', 'probe']`;
  `claude` carries `['guide-authoring', 'implementation', 'probe', 'review', 'verification']`. Guide
  authoring, verification and review cannot be routed to the delegated runtime because the entry does
  not carry them.
- **`--cards` was used, twice.** `tools/codex_wave.py --help` publishes `--cards`, and the round's
  own two repair launches each wrote a records directory holding exactly one agent's native record
  (`agent-4-native.jsonl`), against eight agents in the full wave — a single-agent subset launch, the
  thing `F-62` worked around for five rounds.
- **And the close path it needs cannot pass.** Re-derived here, independently, against the round's
  own records directory rather than any report: `python3 tools/tier_honouring.py report --guide
  …-1205.md --records <round22 repair2 records> --wave 1 --cards IMPL-2` exits **2** with
  `tier honouring: no runtime for agent-4-events.jsonl`. `tools/codex_wave.py` writes both
  `{label}-native.jsonl` and `{label}-events.jsonl` into `--records`; `close_integration` runs that
  exact command and raises `CODEX_WAVE_TIER` on a non-zero exit, so the close path can never pass for
  a wave `codex_wave.py` launched itself. That defect is already open as
  `docs/impl-guides/operator-findings-20260908-1112-round-21-package-impl-guide-20260908-1205-verify-report-20260908-1633.md#IV-01`
  and carries its own lineage; it is recorded here because it is what the delivered capability meets
  in use, and it is **not** re-emitted as an `EFF-nn`.

### Every row of this source report is an undeclared proxy

Run once, over the source report, with the toolkit's own shipped reader:

```text
$ python3 -c "import sys,pathlib;sys.path.insert(0,'.');from tests.test_falsifiable_card_contract import proxy_reading_defects;print(len(proxy_reading_defects(pathlib.Path('docs/audits/operator-findings-20260908-1112-round-21-package.md').read_text())))"
7
```

All seven rows — `OP-01` (`re.search`/`re.findall`), `OP-02` (`in`), `OP-03` (`in`, `re.findall`),
`OP-04` (`.startswith(`, `in`), `OP-05` (`.endswith(`), `OP-06` (`.count(`), `OP-07` (`.count(`,
`.startswith(`) — reach their observable through a substring or a regular expression and none carries
the `proxy: …; negative control: … → …` declaration `references/review-lifecycle.md` has required
since `c366717` (2026-09-04), four days before this report was written. The report's own
`## Expected effects` preamble asserts the opposite in so many words: "Each reading is exact rather
than a proxy … with no substring, regex or ordinal standing between the command and the observable it
names."

The rule has a working reader and nothing points it at a report: `proxy_reading_defects` is exercised
only against synthetic tables and the one worked row inside `references/review-lifecycle.md`'s fenced
template, so no gate ran it over this report and it committed clean. That is evidence for `EFF-02`
below, not a separate finding — it is why `OP-04`'s cell could read `True` of a sentence and be
believed of a behaviour.

## Measurements

| Finding | Class | Observable | Value at emission | Value now | Read how |
|---|---|---|---|---|---|
| `docs/audits/operator-findings-20260908-1112-round-21-package.md#OP-01` | A | whether the integration-capture ordering is stated where the capture is taken | 4 paths, all `states_ordering: False` | `start-impl` and `impl-verify` `True`; `round_evidence.py` and `wave_driver.py` still `False`; and this run's own admission is refused at HEAD by the exact stale-capture failure the finding names | the source report's `#OP-01` `Read how`, extracted programmatically and run verbatim, plus the four code-owned admission commands above |
| `docs/audits/operator-findings-20260908-1112-round-21-package.md#OP-03` | achieved | the runtime-keyed literal sites, the missing subset flag, and whether a registry exists | `{'runtime_exclusions': 3, 'runtime_inclusions': 1, 'binary_name_checks': 3, 'cards_flag_in_codex_wave': False, 'registry_symbol': False}` | `{'runtime_exclusions': 0, 'runtime_inclusions': 0, 'binary_name_checks': 0, 'cards_flag_in_codex_wave': True, 'registry_symbol': True}`, and the registry refuses `gemini`/`glm`/`""` by name while two real subset launches used `--cards` | the source report's `#OP-03` `Read how`, run verbatim, plus a live `registered_runtime` exercise and the round's own records directories |
| `docs/audits/operator-findings-20260908-1112-round-21-package.md#OP-04` | C | the status reader's field count and whether it names the delegated implementer or any tier statistic | `{'progress_status_fields': 7, 'names_delegated_implementer': False, 'names_agent_tier_stats': False, 'emits_after_each_stage': False}` | `{'progress_status_fields': 13, 'names_delegated_implementer': True, 'names_agent_tier_stats': True, 'emits_after_each_stage': True}` — and `emits_after_each_stage` is an undeclared substring proxy satisfied by one heading, while 0 displays exist, no executable emits one, and five committed stages passed without one | the source report's `#OP-04` `Read how`, run verbatim, plus the shipped `proxy_reading_defects` reader and the four checks in `## What the readings do not say` |
| `docs/audits/operator-findings-20260908-1112-round-21-package.md#OP-05` | A | how many tracked artifacts live under the toolkit's own root versus the project's bare docs folders | `{'under_docs_plumbrule': 0, 'under_docs_total': 1103}` | `{'under_docs_plumbrule': 1, 'under_docs_total': 1114}` — the 1 is `docs/plumbrule/README.md`, a marker; 0 lifecycle artifacts are born there, 0 of 30 skills name the root and 15 still instruct a save under the bare root | the source report's `#OP-05` `Read how`, run verbatim, plus the skill-corpus count, the disposable-repository resolver run and the managed-worktree `migrate` attempt |
| `docs/audits/operator-findings-20260908-1112-round-21-package.md#OP-06` | achieved | how many of the three foreign-repository surfaces carry a non-blocking clause | `{'references/continuous-mode.md': 1, 'tests/test_foreign_repo_gate.py': 0, 'review-cycle/SKILL.md': 0}` | `{'references/continuous-mode.md': 3, 'tests/test_foreign_repo_gate.py': 5, 'review-cycle/SKILL.md': 0}`; the third surface cites the owning reference twice rather than duplicating its clauses, which is this repository's own stated convention | the source report's `#OP-06` `Read how`, run verbatim, plus reading `ForeignRepositoryNonBlockingTests` and `ForeignRepositoryNonBlockingFixtureTests` in `tests/test_foreign_repo_gate.py` |
| `docs/audits/operator-findings-20260908-1112-round-21-package.md#OP-07` | achieved | how many of the 24 code-review areas carry an executable reading, and whether any threshold is derived from the target repository | `{'areas': 24, 'executable_readings': 1, 'areas_stating_the_comment_rule': 1, 'absolute_thresholds': 4, 'derived_from_target_thresholds': 0}` | `{'areas': 24, 'executable_readings': 2, 'areas_stating_the_comment_rule': 1, 'absolute_thresholds': 4, 'derived_from_target_thresholds': 2}`; area 1's new reading, run here over this repository's 21 tracked `tools/*.py` and `references/*.py` files, returns `ratio_median` 0.0296, `block_median` 6.0 and seven ratio flags — a working per-target derivation, not a bullet | the source report's `#OP-07` `Read how`, run verbatim, plus one live execution of the delivered area-1 command |

The three `achieved` rows carry no `EFF-nn` by contract. `OP-03`'s achieved row is recorded with the
`IV-01` close-path observation beside it; that observation belongs to the closing report's own
lineage and is not re-emitted here.

## Excluded from measurement

| Finding | Reason | Evidence |
|---|---|---|
| `docs/audits/operator-findings-20260908-1112-round-21-package.md#OP-02` | still open — its card `IMPL-2` is `partial` after two repair attempts | `python3 references/finding_guard.py open --root .` lists it as `verification open` with `…-verify-report-20260908-1436.md:partial`, `…-1538.md:not checked`, `…-1633.md:partial` |

`OP-02`'s cell was executed in the HEAD batch and returns `{'guard_symbol': True,
'writer_facing_copies': 0}`. That value closes nothing and is measured into nothing: the finding is
open, the work travels forward at the lifecycle level, and the closing report's own
`### Missed aspects` already records that this reading would read as achieved while the guard cannot
fire. It is recorded here so the exclusion is visibly an exclusion and not a silent omission.

Six measured plus one excluded reconciles against the source report's seven findings.

## Findings

| ID | Class | Severity | Closed finding | Card | Problem | Recommendation |
|----|-------|----------|----------------|------|---------|----------------|
| EFF-01 | A | ⚠️ med. | `docs/audits/operator-findings-20260908-1112-round-21-package.md#OP-01` | `docs/impl-guides/operator-findings-20260908-1112-round-21-package-impl-guide-20260908-1205.md#IMPL-1` | The sentence landed in the two skill files and is pinned per-file, but the two tools that actually take the capture still read `states_ordering: False`, the reader binds the sentence rather than the behaviour (round 20's `F-95`/`F-96` appear only in a docstring), and `outcome-review/SKILL.md` — the delegation surface that was blocked — carries the word "integration capture" 0 times. Measured live: this run's admission is refused at HEAD because `6f98342` and `8a763f3` carry no terminal evidence writer, the same shape `F-96` recorded before the card | State the obligation on the surfaces that consume it — `outcome-review/SKILL.md` beside `start-impl` and `impl-verify`, and in `tools/round_evidence.py` and `tools/wave_driver.py` where the capture is taken — and give it a behavioural fixture: a collection whose head is two commits stale must refuse, and the same collection re-captured to HEAD must be admitted |
| EFF-02 | C | ⚠️ med. | `docs/audits/operator-findings-20260908-1112-round-21-package.md#OP-04` | `docs/impl-guides/operator-findings-20260908-1112-round-21-package-impl-guide-20260908-1205.md#IMPL-4` | The row's `emits_after_each_stage` key is an undeclared substring proxy over `review-cycle/SKILL.md`, and one heading satisfies it. So the cell reads `True` of a sentence and is believed of a behaviour that does not exist: no executable emits the display, 0 rendered displays exist in the tree, its own reader reads only prose, and five committed stages passed with none shown. The finding carries no reading that could ever distinguish the two | Re-emit with an admissible expected effect that observes an emission — the round record or stage row carrying the display, or an executable that renders it — or record an operator `rejected` decision if the prose instruction is the whole intent. Separately, point the shipped `proxy_reading_defects` reader at the staged report in the staged-role gate; it currently sweeps only synthetic tables, which is why all seven rows of this source report committed undeclared |
| EFF-03 | A | ⚠️ med. | `docs/audits/operator-findings-20260908-1112-round-21-package.md#OP-05` | `docs/impl-guides/operator-findings-20260908-1112-round-21-package-impl-guide-20260908-1205.md#IMPL-5` | The reader half landed and is real — both roots resolve end to end, and `migrate` refuses by name — but the writer half did not: 0 lifecycle artifacts are born under `docs/plumbrule/`, 0 of 30 skills name the root, 15 still instruct a save under the bare root, so a repository the toolkit newly enters today still gets bare-root artifacts. The observable moved only because a 604 B `README.md` marker was committed, which the count cannot tell from a migration | Give the writers the root: every skill that instructs a save resolves its destination against `references/review-lifecycle.md` `## Artifact roots` instead of hard-coding `docs/audits/`, and the reading counts artifacts under `docs/plumbrule/audits/` and `docs/plumbrule/impl-guides/` rather than every `.md` under the root |

## Expected effects

| Finding | Observable | Read how | Value at emission |
|---|---|---|---|
| `docs/audits/outcome-review-operator-findings-20260908-1112-round-21-package-20260908-1655.md#EFF-01` | whether the capture-ordering obligation reaches the surfaces that consume it, including the outcome-review delegation that was refused | `python3 -c "import pathlib,re;paths=['start-impl/SKILL.md','impl-verify/SKILL.md','outcome-review/SKILL.md','tools/round_evidence.py','tools/wave_driver.py'];tails=('last','after the','after every','after all');read=lambda p:pathlib.Path(p).read_text();ordering=lambda t:any(re.search('(?s)integration capture[^.]{0,200}'+re.escape(w),t,re.I) for w in tails);print({p:{'mentions':len(re.findall('integration capture',read(p),re.I)),'states_ordering':ordering(read(p))} for p in paths})"` — proxy: a regular expression matching the phrase `integration capture` followed within 200 non-sentence-ending characters by one of `last`, `after the`, `after every`, `after all`; negative control: `references/worker-execution-protocol.md`, a writer-facing protocol file that never uses the phrase → `{'mentions': 0, 'states_ordering': False}`, executed at emission | `{'start-impl/SKILL.md': {'mentions': 2, 'states_ordering': True}, 'impl-verify/SKILL.md': {'mentions': 3, 'states_ordering': True}, 'outcome-review/SKILL.md': {'mentions': 0, 'states_ordering': False}, 'tools/round_evidence.py': {'mentions': 2, 'states_ordering': False}, 'tools/wave_driver.py': {'mentions': 0, 'states_ordering': False}}` |
| `docs/audits/outcome-review-operator-findings-20260908-1112-round-21-package-20260908-1655.md#EFF-02` | the source finding carries an admissible expected effect | re-run this skill's admissibility check, whose mechanical half is the shipped reader: `python3 -c "import sys,pathlib;sys.path.insert(0,'.');from tests.test_falsifiable_card_contract import proxy_reading_defects;print(len(proxy_reading_defects(pathlib.Path('docs/audits/operator-findings-20260908-1112-round-21-package.md').read_text())))"` | inadmissible — 7 undeclared-proxy rows, `#OP-04` among them |
| `docs/audits/outcome-review-operator-findings-20260908-1112-round-21-package-20260908-1655.md#EFF-03` | how many skills name the toolkit artifact root, and how many lifecycle artifacts are born under it | `python3 -c "import pathlib,subprocess;skills=sorted(pathlib.Path('.').glob('*/SKILL.md'));born=[f for f in subprocess.run(['git','ls-files','docs/plumbrule/audits','docs/plumbrule/impl-guides'],capture_output=True,text=True).stdout.split() if f.endswith('.md')];print({'skills':len(skills),'skills_naming_the_toolkit_root':sum(1 for p in skills if 'docs/plumbrule/' in p.read_text()),'artifacts_born_under_the_toolkit_root':len(born)})"` — the second half is exact (a Git path-set count under the two artifact directories, so a marker at the root cannot enter it); proxy: `skills_naming_the_toolkit_root` matches the literal `docs/plumbrule/` in a skill's text; negative control: the text `see docs/plumbrule-notes/audits/report.md`, a near-miss root sharing the prefix → not matched, executed at emission | `{'skills': 30, 'skills_naming_the_toolkit_root': 0, 'artifacts_born_under_the_toolkit_root': 0}` |

A finding with no admissible expected effect is a defect of the finding, per
`references/review-lifecycle.md`.

## Legacy historical-only EFF proposal — proposal only, no lifecycle state

`finding_guard.py open --root .` still exposes both legacy historical-only EFFs. Neither is edited,
reclassified, or consented to here, and neither is in this report's Handoff Scope.

| Finding | Proposed action | Prospective guard | Independently verified by | Revisit when |
|---|---|---|---|---|
| `docs/audits/outcome-review-latest-changes-review-20260807-1305-20260807-1728.md#EFF-01` | operator may reject after explicit confirmation | `docs/impl-guides/operator-findings-20260807-1423-design-prototype-comment-controls-impl-guide-20260807-1423.md#IMPL-03` | `docs/impl-guides/operator-findings-20260807-1423-design-prototype-comment-controls-impl-guide-20260807-1423-verify-report-20260807-1643.md#IMPL-03` | the verified direct-change contract no longer rejects a fresh source finding whose `Read how` is manual-only |
| `docs/audits/outcome-review-latest-changes-review-20260807-1305-20260807-1728.md#EFF-02` | operator may reject after explicit confirmation | `docs/impl-guides/operator-findings-20260807-1423-design-prototype-comment-controls-impl-guide-20260807-1423.md#IMPL-03` | `docs/impl-guides/operator-findings-20260807-1423-design-prototype-comment-controls-impl-guide-20260807-1423-verify-report-20260807-1643.md#IMPL-03` | the verified direct-change contract no longer rejects non-English repository-facing prose in a fresh source report |

## Next step

`/impl-guide docs/audits/outcome-review-operator-findings-20260908-1112-round-21-package-20260908-1655.md`

## Handoff
- Source: `docs/audits/operator-findings-20260908-1112-round-21-package.md`, `docs/impl-guides/operator-findings-20260908-1112-round-21-package-impl-guide-20260908-1205-verify-report-20260908-1633.md`
- Scope: `EFF-01`, `EFF-02`, `EFF-03`
- State: `reviewed`
- Evidence: measured at `8a763f3026a38c3098fa296276c7210363be47f0`, with the forward-discrimination test's backward arm at `a4a2138e301e51c5355ab39b3f7ec660a9a20af4` in a detached managed probe worktree (owner `verifier:outcome21-20260908-1644`, eight children, all exit 0) and one mutating `finding_guard.py migrate` attempt in a second managed worktree (owner `verifier:outcome21-migrate-20260908-1650`, exit 1 by design); both closed with `python3 references/scratch_workspace.py audit --repo . --assert-clean --json` reporting `managed_path_count` 0, `allocated_bytes` 0 and no violations, and the primary checkout's `git write-tree` unchanged at `df26ab0f99212734f8b774a96929c3b45fdf8b64` throughout. All seven `Read how` cells were extracted programmatically from the source report and executed verbatim on both trees; five of six measured findings reproduce their recorded `Value at emission` byte-for-byte pre-round, and `OP-05`'s subject key reproduces exactly while its whole-graph companion key drifts by three artifacts. Beyond the cells: `registered_runtime` refuses `gemini`, `glm` and `""` by name; `tier_honouring.py report` exits 2 on the round's own records directory; a `docs/plumbrule/audits/` report resolves end to end in a disposable repository; `finding_guard.py migrate` refuses naming `docs/audits/code-review-report-v11.md`; area 1's new reading runs over 21 tracked modules and returns real flags; `proxy_reading_defects` returns 7 over the source report. `python3 references/finding_guard.py open --root .` → `open findings: 115 / 1166` exit 0; `python3 references/finding_guard.py check --root . --base HEAD` → `finding guard: ok (1166 findings, 1231 cards, 115 open); 995 artifacts in scope, 995 Git-visible, 0 changed since the base` exit 0. **Protected admission is `BLOCKED` on the writer-provenance half**: `round_evidence.py admitted-state` and `launch_preconditions.py` both refuse against the round's own collection at this HEAD because `6f98342` and `8a763f3` carry no terminal evidence writer, so `protected_runtime_record.py` was never reachable and no admission record was written; every other coordinate is recomputed and admitted, no reading here depends on writer provenance, and that refusal is itself `EFF-01`'s live evidence.
- Next: `/impl-guide docs/audits/outcome-review-operator-findings-20260908-1112-round-21-package-20260908-1655.md`
