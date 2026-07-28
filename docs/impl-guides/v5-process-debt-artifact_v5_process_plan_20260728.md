# Implementation Guide — V5 round process debt

- **Source:** `docs/impl-guides/v5-remediation-impl-artifact_v5_impl_report_20260728.md`
- **Generated:** 2026-07-28
- **Severity filter:** low (all 12 findings became cards)
- **Toolkit version:** 1.23.0

## Lineage
- **Project:** `project_claude_skills` / `github.com/mkoslacz/claude-skills`; initiative `N/A`
- **Planning run / guide artifact:** `run_v5_process_plan_20260728` / `artifact_v5_process_plan_20260728`
- **Based on:** source artifact `artifact_v5_impl_report_20260728` at `sha256:58f96c6e555ebc7edae07ac18468ac58170b7818b81318fe2dbc4704c4be5c42`, producing run `run_v5_implementation_20260728`, at exact `ref_set` `repo_claude_skills` / `toolkit` → `sha256:815b4afe30c572ee8ca897ac5819007c7d38afe8e08cccf3b0e9448ccce26168`; graph frontier `evt_10881119cc105cfc9de5f125`. Not a merged review — one raw source receipt only.
- **Cases:** `case_9bc8342adf64a2385d92377a`, `case_dd27ddd2237154c4ffb3957f`, `case_c468e83cbcdf5e4271c73a7d`, `case_3efc617e93080ef61837317f`, `case_2800e438b1e2ebe4e3a46cd6`, `case_878d272fd27199966986ebf6`, `case_a8a75c45f063d8980ad93b19`, `case_d3e3a72af947628cfdd210f2`, `case_c6a0a430477788f097f59d8c`, `case_6936be2c308236532164d862`, `case_ef96cbdf569e0ba83acc4f46`, `case_5e5bea8df21e72c8da1663da` — each card below names exactly one; each workstream's attempt scope is the union of its cards' cases.
- **Authority:** this immutable plan is not an attempt, integration, verification, merge, deployment, or live proof.

## Semantic retrieval
- **Semantic summary:** Plans the twelve process defects the v5 remediation round observed while executing itself and never planned — a content-addressed head recorded without the manifest, exclusion set or scope that produced it; documented quality gates that poison the next snapshot; four orchestration rules that existed only as an agent noticing; a second unprotected write site in the `.fig` exporter; two defects fixed incidentally with no attempt behind them; and a read path that cannot answer the derivation the contract mandates of it.
- **Delivery state:** planned — this guide is not implementation, verification, merge, or deployment evidence.
- **Source provenance:** `docs/impl-guides/v5-remediation-impl-artifact_v5_impl_report_20260728.md` at content digest `sha256:58f96c6e…`, ref set `sha256:815b4afe…` (content-addressed worktree digest, not a commit)
- **Retrieval terms:** snapshot manifest persistence; recorded exclusion set convention; machine-local state in the audited tree; gate cache redirection; orchestrator-owned DoD item; exclusive file ownership and API removal; temp-then-rename `.fig` export; `project-cases` observation text

---

## New Patterns This Guide Introduces

| Pattern | Created by | Location | Used by |
|---------|-----------|----------|---------|
| A run's snapshot manifest persisted beside the run that produced it | IMPL-1 | `.review-lineage/pending/`, `references/lineage-v4.md` | IMPL-1; every later flow that must re-derive a head |
| The exclusion set as a recorded project convention rather than a per-skill decision | IMPL-2 | repository event payload, `references/lineage-v4.md` | IMPL-2, IMPL-3 |
| Orchestrator-owned DoD items, marked when the card is written | IMPL-6 | `impl-guide/SKILL.md`, `start-impl/SKILL.md` | IMPL-6 |

**Note:** IMPL-2 changes what a ref set is derived from, so it lands before IMPL-3 widens the set. Both are inside workstream A and sequential within it.

---

## Workstream A — Snapshot provenance and the exclusion set

**Attempt:** attempt_v5p_a_snapshot_provenance
**Hypothesis ID:** hyp_8285e3c4a3184d06 — sha256:8285e3c4a3184d06b38d7dfa7fe8b107fbe7a1b2a40d3f0910757751f88712f6
**Root cause digest:** sha256:a27eb655d4ecfb078d37ac57c21cfe1eb15561ddfab8b84a6091c3cb264cce90

**Hypothesis:** Make a run's snapshot self-describing — persist the manifest beside the run that produced it, record the exclusion set as the project's own convention, and keep machine-local agent state out of the audited tree — so a recorded head can be re-derived rather than guessed.

**Root cause:** A content-addressed head is recorded without the manifest, the exclusion set or the scope that produced it, so nothing downstream can reconstruct what the digest described.

**Files this workstream owns exclusively:** `lineage/snapshot.py`, `references/lineage-v4.md`,
`tests/test_lineage_v4_validation.py`.

### IMPL-1: Persist the snapshot manifest beside its run

**Source:** `docs/impl-guides/v5-remediation-impl-artifact_v5_impl_report_20260728.md`#2
**Case ID:** `case_dd27ddd2237154c4ffb3957f`
**Source artifact:** `artifact_v5_impl_report_20260728` at `sha256:815b4afe…`
**Severity/Priority:** ⚠️ medium
**Workstream:** A — Snapshot provenance and the exclusion set
**Model:** opus

#### Context

The v5 review's snapshot manifest was never written to disk, so its recorded head
`sha256:756ac186…` cannot be re-derived. Every other run in this repository wrote its manifest
to `.review-lineage/pending/`; nothing requires it. The v5 implementation run tried four
reconstructions of that ref and matched none, so "what exactly did the head describe" is
permanently unanswerable for that audit. A content-addressed head without its manifest is a
digest nobody can reproduce.

#### What to do

1. Require the manifest to be persisted beside the run that produced it, and name the path in
   `### Artifact finalization order` — the manifest is what makes a content-addressed head
   auditable, so it belongs in the order that governs everything else a flow writes.
2. Decide where it lives and say so once: `.review-lineage/pending/` is where every run that did
   write one put it, so prefer that unless reading the code argues otherwise.
3. Check whether the ingresses that build their own snapshot (`ingest-review`,
   `ingest-proposal`) already have a manifest in hand at append time — if so, persisting is
   nearly free there and the rule should say they must.

#### Scope

- Files: `references/lineage-v4.md` (`### Artifact finalization order` and wherever the snapshot
  step is described), `lineage/snapshot.py` if a helper is warranted
- New files: none
- Dependencies: none

#### Definition of Done

- [ ] The contract states that a run's snapshot manifest is persisted, names the path, and says
      why (a head with no manifest cannot be re-derived)
- [ ] The rule names which flows it binds, rather than leaving "every run" to interpretation
- [ ] An exact-string test pins the requirement, scoped between anchors and mutation-checked
- [ ] `python3 -m unittest discover -s tests -t .` passes; `ruff` and `mypy` clean

#### Edge cases

- `.review-lineage/pending/` is inside the ledger directory, which every snapshot excludes by
  default — confirm that writing there cannot itself move the head
- A manifest for a head that was never recorded is clutter, not evidence; say whether it is
  removed and when
- Historical runs have no manifest and cannot get one — the rule is forward-looking and must say
  so rather than implying the back-catalogue is recoverable

#### Test scenarios

- **Unit:** the pinned contract sentence is present and scoped
- **Integration:** a snapshot taken through the CLI leaves a manifest at the stated path

#### Dependencies

- Blocked by: none
- Blocks: IMPL-2 (same file, and the exclusion convention is recorded in the same place)

---

### IMPL-2: Record the exclusion set as a project convention

**Source:** `docs/impl-guides/v5-remediation-impl-artifact_v5_impl_report_20260728.md`#3
**Case ID:** `case_c468e83cbcdf5e4271c73a7d`
**Source artifact:** `artifact_v5_impl_report_20260728` at `sha256:815b4afe…`
**Severity/Priority:** ⚠️ medium
**Workstream:** A — Snapshot provenance and the exclusion set
**Model:** opus

#### Context

Nothing states which exclusion set a run's snapshot uses. Measured on this ledger: the v5
planning run used the defaults only; the root review, the v4 audit, the v4 plan and the v4
movement all used defaults plus `docs/audits` and `docs/impl-guides`. `/start-impl` had to choose
one with no rule to cite, and the choice decides whether a run's own report and receipts
invalidate the head it just recorded. Pipeline-contract IMPL-3 separated the rule from this
repository's example but deliberately did not fix which set a run picks.

#### What to do

1. Make the exclusion set a recorded property of the project rather than a per-skill decision —
   the report recommends the repository event, so every later snapshot derives it instead of
   re-deciding.
2. **Read `DEFAULT_EXCLUSIONS`' own warning before touching it.** That constant is an input to
   every ref set already on the ledger; changing it makes historical refs unreproducible. A
   recorded per-project set is additive to the defaults, never a replacement.
3. Say what happens for a project that recorded nothing — the defaults, explicitly, not
   "whatever the caller passes".

#### Scope

- Files: `references/lineage-v4.md`, `lineage/snapshot.py` (only if the derivation needs a
  helper; the repository event payload is schema, so check `lineage/schema.py` before widening)
- New files: none
- Dependencies: none

#### Definition of Done

- [ ] The exclusion set a run uses is derivable from the graph rather than chosen by the skill
- [ ] The union-with-defaults invariant is preserved — `_normalise_exclusions` still cannot be
      narrowed, and the existing 11 negative tests still pass unchanged
- [ ] The no-recorded-set case is stated explicitly
- [ ] Historical ref sets remain reproducible; state in one line why the change cannot
      retroactively alter them
- [ ] `python3 -m unittest discover -s tests -t .` passes; `ruff` and `mypy` clean

#### Edge cases

- A repository registered before this field existed has none — that is the common case here
- Two components of one repository may want different sets; decide and state whether that is
  supported rather than leaving it implied
- The set must not become a route to admit `.review-lineage` — that refusal has no override by
  design

#### Test scenarios

- **Unit:** a project with a recorded set derives it; one without gets the defaults
- **Unit:** a recorded set that omits a default still yields every default
- **Integration:** two snapshots of one tree under the same recorded set produce one digest

#### Dependencies

- Blocked by: IMPL-1 (same file)
- Blocks: IMPL-3

---

### IMPL-3: Keep machine-local agent state out of the audited tree

**Source:** `docs/impl-guides/v5-remediation-impl-artifact_v5_impl_report_20260728.md`#4
**Case ID:** `case_3efc617e93080ef61837317f`
**Source artifact:** `artifact_v5_impl_report_20260728` at `sha256:815b4afe…`
**Severity/Priority:** ⚠️ medium
**Workstream:** A — Snapshot provenance and the exclusion set
**Model:** sonnet

#### Context

`.claude/settings.local.json` is inside the audited tree. It is gitignored globally, is
machine-local, and is written by the agent harness whenever permissions change — so a permission
grant mid-run silently moves the recorded code head. It was one of exactly three entries
separating the v5 run's tree from committed `HEAD`.

#### What to do

1. Exclude it for **new** ref sets, through whatever route IMPL-2 lands — not by editing
   `DEFAULT_EXCLUSIONS`, whose warning applies here with full force.
2. Or move machine-local state outside `.claude/`; if you take that route, say why it is better
   and what it costs the harness.
3. Whichever route, state the reasoning where the next person will meet it.

#### Scope

- Files: `references/lineage-v4.md`, plus the recorded-convention mechanism from IMPL-2
- New files: none
- Dependencies: none

#### Definition of Done

- [ ] A permission grant during a run no longer changes the recorded head
- [ ] `DEFAULT_EXCLUSIONS` is unchanged, or the change is argued against the historical-refs
      warning explicitly rather than silently
- [ ] The reason is written where a reader meets the exclusion, not only in this card

#### Edge cases

- `.claude/worktrees` is already a default exclusion; do not duplicate it
- `.claude/settings.json` (non-local) is project state and **is** reviewable — do not exclude it

#### Test scenarios

- **Unit:** a tree differing only in `.claude/settings.local.json` yields one digest
- **Integration:** `.claude/settings.json` still participates in the digest

#### Dependencies

- Blocked by: IMPL-2
- Blocks: nothing

---

## Workstream B — The documented gate commands

**Attempt:** attempt_v5p_b_gate_commands
**Hypothesis ID:** hyp_17e1a80ce28ded95 — sha256:17e1a80ce28ded953e5926320b30590a199c854079ee74998ee2c4b908ade6f0
**Root cause digest:** sha256:470719ba8b9cd3f0f574330491cc210a4f11cde3f5f42f34ee787a3051b30c69

**Hypothesis:** Publish the quality-gate commands with their cache redirection already applied, so the command an agent copies is the safe one and a local run cannot move the head it is about to record.

**Root cause:** The gate commands were documented in their bare form and the cache redirection was added only to CI, so the copy an agent runs locally writes generated caches into the audited tree.

**Files this workstream owns exclusively:** `CLAUDE.md`, `references/quality-feedback-loop.md`.

### IMPL-4: Publish the gate commands with their cache redirection

**Source:** `docs/impl-guides/v5-remediation-impl-artifact_v5_impl_report_20260728.md`#5
**Case ID:** `case_2800e438b1e2ebe4e3a46cd6`
**Source artifact:** `artifact_v5_impl_report_20260728` at `sha256:815b4afe…`
**Severity/Priority:** ⚠️ medium
**Workstream:** B — The documented gate commands
**Model:** sonnet

#### Context

Running this project's own documented quality gates poisons the next snapshot: `ruff` and `mypy`
write `.ruff_cache/` and `.mypy_cache/` into the audited tree, which the snapshot walks because
it deliberately ignores `.gitignore`. The v5 run hit it live — the tree digest moved after a
routine lint and returned to its exact prior value once the caches were deleted. v5's IMPL-9
redirected the caches **in CI only**; a local invocation of the documented command still does it.

Confirmed still live at the ref this guide plans against: `CLAUDE.md`'s Environment & Setup
publishes the bare forms, and the verification of 2026-07-28 had to pass `--cache-dir` by hand to
avoid moving the head it was verifying.

#### What to do

1. Publish the gate commands in Environment & Setup **with** `COVERAGE_FILE` and `--cache-dir`
   already applied, so the copy-paste form is the safe one.
2. Mirror the same treatment in `references/quality-feedback-loop.md`, which is where other
   projects read the tier definitions from.
3. Say in one clause why — a generated cache inside the audited tree makes the recorded head
   depend on when someone last ran the linter.

#### Scope

- Files: `CLAUDE.md` (Environment & Setup), `references/quality-feedback-loop.md`
- New files: none
- Dependencies: none

#### Definition of Done

- [ ] Every gate command published in either file carries its cache redirection
- [ ] Running the published commands verbatim leaves the tree digest unchanged — demonstrate with
      a snapshot before and after, not by assertion
- [ ] The reason is stated in one clause beside the commands
- [ ] `CLAUDE.md` stays within its cap (`wc -c`); overflow goes to `docs/pipeline-notes.md`
- [ ] `python3 -m unittest discover -s tests -t .` passes

#### Edge cases

- The Gotchas entry about deleting caches before a snapshot becomes partly obsolete — update it
  rather than leaving two rules that disagree
- A target project has no `pyproject.toml` and different tools; `quality-feedback-loop.md` is
  portable and must not hard-code this repository's flags as universal
- `coverage` writes `.coverage` at the repo root by default — `COVERAGE_FILE` is not optional here

#### Test scenarios

- **Integration:** snapshot → run every published gate command → snapshot; digests equal
- **Unit:** `wc -c CLAUDE.md` under the cap

#### Dependencies

- Blocked by: none
- Blocks: nothing. **Cross-guide note:** `case_580f9e58bb86c1503f644878` (pipeline-contract
  finding 5, planned in `artifact_pc_process_plan_20260728`) edits the same two files for the
  neighbouring `mypy`-scope defect. Land this card first, or run the two rounds sequentially.

---

## Workstream C — Orchestration rules the skills never stated

**Attempt:** attempt_v5p_c_orchestration_rules
**Hypothesis ID:** hyp_f8a24e2ad6d09078 — sha256:f8a24e2ad6d090781e293c38fefaa974ce82017386e504a301e032e36ca06bcd
**Root cause digest:** sha256:be062342d2a13ff908b39c3e4f2a828167ccb53882c7eeadf0e9eedd3e7c35a4

**Hypothesis:** State in start-impl and impl-guide the round rules that until now depended on an agent noticing — orchestrator-owned DoD items, the sanctioned edit when an API removal breaks another owner's file, the stale-base rate as a characteristic, and full baseline output capture — so a correct round does not rest on luck.

**Root cause:** Each rule was discovered while executing a round and written into that round's report rather than into the skill that runs the next one.

**Files this workstream owns exclusively:** `start-impl/SKILL.md`, `impl-guide/SKILL.md`,
`tests/test_lineage_v4_routing_contract.py`.

### IMPL-5: Mark DoD items only the orchestrator can run

**Source:** `docs/impl-guides/v5-remediation-impl-artifact_v5_impl_report_20260728.md`#6
**Case ID:** `case_878d272fd27199966986ebf6`
**Source artifact:** `artifact_v5_impl_report_20260728` at `sha256:815b4afe…`
**Severity/Priority:** ⚠️ medium
**Workstream:** C — Orchestration rules the skills never stated
**Model:** opus

#### Context

A DoD item may name a graph command the agent is forbidden to run. v5's IMPL-2 and IMPL-5 both
required `lineage-v4.py lint --root .`; `### The ledger in the agent briefing` correctly forbids
it, since a worktree's `.review-lineage/` is absent or stale. Both agents built in-process
equivalents and deferred the real check, which worked only because the orchestrator had been told
to expect it. Nothing in either skill prevents a card from stating an unrunnable DoD item.

#### What to do

1. Have `/impl-guide` mark any DoD item requiring live-graph state as **orchestrator-owned** when
   it writes the card — a marker on the item, not a note elsewhere.
2. Have `/start-impl` collect those explicitly at merge time rather than relying on each agent to
   notice and report.
3. Name the class precisely: what makes an item orchestrator-owned is that it reads state the
   worktree does not have, not that it is hard.

#### Scope

- Files: `impl-guide/SKILL.md` (card format and DoD guidance), `start-impl/SKILL.md` (the merge
  protocol and the ledger briefing)
- New files: none
- Dependencies: none

#### Definition of Done

- [ ] The card format carries a way to mark an item orchestrator-owned, with its criterion stated
- [ ] `start-impl` collects marked items at a named step instead of relying on agent initiative
- [ ] The two texts agree — the marker `impl-guide` writes is the marker `start-impl` reads
- [ ] An exact-string test pins both halves, scoped between anchors and mutation-checked
- [ ] `python3 -m unittest discover -s tests -t .` passes

#### Edge cases

- An item that is *partly* orchestrator-owned (the agent can run an in-process equivalent, the
  orchestrator runs the real one) is the actual observed case — the marker must express it
- Not every graph command is forbidden; `project-cases` against a copied ledger is fine. Bind the
  rule to the state, not to the command name
- A graphless root run has no ledger at all; the marker must not make those cards unsatisfiable

#### Test scenarios

- **Unit:** the pinned sentences are present in both skills and scoped
- **Unit (mutation):** remove the marker from `impl-guide` → the paired test fails

#### Dependencies

- Blocked by: none
- Blocks: nothing

---

### IMPL-6: Give exclusive file ownership a rule for a breaking API removal

**Source:** `docs/impl-guides/v5-remediation-impl-artifact_v5_impl_report_20260728.md`#7
**Case ID:** `case_a8a75c45f063d8980ad93b19`
**Source artifact:** `artifact_v5_impl_report_20260728` at `sha256:815b4afe…`
**Severity/Priority:** ⚠️ medium
**Workstream:** C — Orchestration rules the skills never stated
**Model:** opus

#### Context

Exclusive file ownership has no rule for a change that makes another workstream's file stop
compiling. v5's workstream A dropped `append_event` from `lineage/__init__.py`'s `__all__`, which
broke the import in `tests/test_lineage_v4_merge.py` — owned by workstream F. A's only options
were to edit a file it did not own or to ship a commit whose suite could not import. It edited,
flagged it, and the regions merged cleanly, but the ownership model sanctioned neither move.

#### What to do

1. Add the rule: a change that breaks another owner's file is **reported as a required edit *and*
   applied**, with the collision named in the workstream report so the merge can re-check it.
2. Say why the current "report, do not edit" rule fails here — it assumes the reporting workstream
   can still be green, which an API removal makes false.
3. State what the merge does with the collision, or the report is a note nobody acts on.

#### Scope

- Files: `start-impl/SKILL.md` (exclusive file ownership and the merge protocol)
- New files: none
- Dependencies: none

#### Definition of Done

- [ ] The rule covers the case where reporting without editing is impossible, and says so in those
      terms
- [ ] The workstream report has a named place for the collision
- [ ] The merge protocol states what it does with a reported collision
- [ ] An exact-string test pins the rule, scoped and mutation-checked
- [ ] `python3 -m unittest discover -s tests -t .` passes

#### Edge cases

- This must not become general permission to edit another owner's file — bind it to "the change
  makes the other file fail to build or import"
- Two workstreams each breaking the other is a design error in the guide, not a merge problem; say
  which side surfaces it
- The collision may be in a file no workstream owns at all

#### Test scenarios

- **Unit:** the pinned rule is present and scoped between anchors
- **Unit (mutation):** delete the collision-reporting sentence → the test fails

#### Dependencies

- Blocked by: none
- Blocks: nothing

---

### IMPL-7: Record the stale-base rate as 100%, not as occasional

**Source:** `docs/impl-guides/v5-remediation-impl-artifact_v5_impl_report_20260728.md`#10
**Case ID:** `case_6936be2c308236532164d862`
**Source artifact:** `artifact_v5_impl_report_20260728` at `sha256:815b4afe…`
**Severity/Priority:** 💡 low
**Workstream:** C — Orchestration rules the skills never stated
**Model:** sonnet

#### Context

**Read this card's premise first: this is largely already done.** Pipeline-contract IMPL-6 raised
the expected-base block to a round-correctness condition and recorded 3/3 · 5/6 · 9/9 as a
characteristic of the harness. The verification of 2026-07-28 confirmed that text at
`start-impl/SKILL.md:468-495`.

The case stays open because it was opened by a different producer — the v5 implementation
report's finding 10 — and no attempt has ever covered *this* case. Two producers observed one
defect, so two cases exist; the contract needs an attempt over each, and a movement or a
neighbouring card never stands in for one.

#### What to do

1. Verify the current text yourself before changing anything: the rate must read as a
   characteristic, `Started from base` must be mandatory, and the harness-side fix must be stated
   as out of this repository's control.
2. If it is all present, say so plainly in the implementation report — "no production change
   required, the behaviour is carried on this attempt and guarded" is the honest outcome.
3. Put the attempt's weight on the guard: assert the three measured rates and the mandatory field
   survive a future edit.

#### Scope

- Files: `start-impl/SKILL.md` (only if the text is actually deficient),
  `tests/test_lineage_v4_routing_contract.py`
- New files: none
- Dependencies: none

#### Definition of Done

- [ ] The current text is verified against this card and the finding, and the verdict recorded
- [ ] A test pins the three measured rates and the mandatory `Started from base` field, scoped
      between anchors
- [ ] The pin is mutation-checked: break one rate, confirm the failure, restore
- [ ] `python3 -m unittest discover -s tests -t .` passes

#### Edge cases

- Do not re-litigate the wording pipeline-contract IMPL-6 landed; this case buys the guard
- A fourth measurement will be added later — pin the *presence and shape* of the rates, not a
  hard-coded count of three

#### Test scenarios

- **Unit:** the pinned rates and field are present and scoped
- **Unit (mutation):** change `9/9` → the test fails and names the file

#### Dependencies

- Blocked by: none
- Blocks: nothing

---

### IMPL-8: Capture full baseline output so a flake is identifiable first time

**Source:** `docs/impl-guides/v5-remediation-impl-artifact_v5_impl_report_20260728.md`#11
**Case ID:** `case_ef96cbdf569e0ba83acc4f46`
**Source artifact:** `artifact_v5_impl_report_20260728` at `sha256:815b4afe…`
**Severity/Priority:** 💡 low
**Workstream:** C — Orchestration rules the skills never stated
**Model:** sonnet

#### Context

One intermittent test error was observed at the v5 baseline, in the first of seven runs, while
the suite ran concurrently with `ruff` and `mypy` (106 s against a normal 16 s). It never
reproduced — six later runs, two deliberately concurrent with both linters, were green — and its
identity is unrecoverable because only `unittest`'s summary line was captured.

**The card is about the capture, not about the flake.** Do not go hunting for the flake; it has no
identity to hunt.

#### What to do

1. Have `/start-impl` capture full output on every baseline run rather than the tail, so a
   one-in-seven flake is identifiable the first time it appears.
2. Say where the output goes and for how long — an unbounded log in the audited tree would move
   the head, which is this round's other lesson.

#### Scope

- Files: `start-impl/SKILL.md` (the baseline step)
- New files: none
- Dependencies: none

#### Definition of Done

- [ ] The baseline step requires full output capture, not a summary line
- [ ] The destination is named and is outside the audited tree
- [ ] The rule says what to do when a baseline run fails intermittently — record and continue, or
      stop; pick one
- [ ] `python3 -m unittest discover -s tests -t .` passes

#### Edge cases

- A very large suite produces a lot of output; state a bound rather than implying unlimited
- A baseline failure that reproduces is a blocked round, not a flake — the rule must distinguish

#### Test scenarios

- **Unit:** the pinned baseline-capture sentence is present and scoped

#### Dependencies

- Blocked by: none
- Blocks: nothing

---

## Workstream D — The second unprotected write site

**Attempt:** attempt_v5p_d_fig_export
**Hypothesis ID:** hyp_56f93bccc5ac0ea5 — sha256:56f93bccc5ac0ea51d1dcec5d68a3ab6359bac302b046d37f1b4257fdb01905c
**Root cause digest:** sha256:272e694674fe6de1d28a3dd444c3088097b5da22d0b24f89bd0a661f393d63fe

**Hypothesis:** Apply the temp-then-rename shape IMPL-16 gave the frame dump to generate-fig.js's zip step, so an interrupted export cannot leave a corrupt .fig where a good one used to be.

**Root cause:** The card that fixed the truncated dump named one site, and the .fig writer deletes its target before writing at the final path.

**Files this workstream owns exclusively:** `design-prototype/tools/generate-fig.js`.

### IMPL-9: Temp-then-rename the `.fig` export

**Source:** `docs/impl-guides/v5-remediation-impl-artifact_v5_impl_report_20260728.md`#8
**Case ID:** `case_d3e3a72af947628cfdd210f2`
**Source artifact:** `artifact_v5_impl_report_20260728` at `sha256:815b4afe…`
**Severity/Priority:** ⚠️ medium
**Workstream:** D — The second unprotected write site
**Model:** sonnet

#### Context

The defect v5's IMPL-16 fixed exists at a second site that card did not name.
`generate-fig.js:366-408` calls `fs.rmSync(outFig, {force: true})` to delete any prior `.fig` and
then runs `zip` straight at the final path, with no temp-and-rename and no timeout wrapper. An
interruption mid-`zip` leaves a corrupt `.fig` at the final path **with the previous good copy
already gone** — strictly worse than the `job.out` case, which at least left the old file. Found
by the IMPL-16 agent and correctly left out of scope then.

Confirmed still live at this ref: `rmSync(outFig)` present, no `renameSync` anywhere in the file.

#### What to do

1. Apply the same shape `dump-frames.js` now uses: zip to a same-directory temp path with a pid
   and random suffix, and rename onto `outFig` only after a clean exit.
2. Remove the pre-emptive `rmSync` of the final path — the rename replaces it, which is the whole
   point.
3. Clean the temp file on every failure path, including an exception.

#### Scope

- Files: `design-prototype/tools/generate-fig.js`
- New files: none
- Dependencies: none — Node ≥ 22, already declared in `design-prototype/tools/package.json`

#### Definition of Done

- [ ] A failed or interrupted export leaves any pre-existing `.fig` byte-identical
- [ ] A successful export produces the same `.fig` it produces today
- [ ] The temp file is removed on every failure path
- [ ] The behaviour is demonstrated, not assumed — the tool's dependencies install in the target
      prototype, so use a scripted dry run against the real script and say which you did

#### Edge cases

- A rename across filesystems is not atomic — keep the temp file beside the target
- Two concurrent exports must not rename over each other; include the pid or a random suffix, as
  `dump-frames.js` does
- `zip` is an external process; a non-zero exit is a failure path like any other

#### Test scenarios

- **Unit:** simulate a failing `zip` → temp gone, existing `.fig` unchanged
- **Integration:** successful export → `.fig` present and valid; re-run that fails → the good file
  survives

#### Dependencies

- Blocked by: none
- Blocks: nothing

---

## Workstream E — Two incidental fixes with no attempt

**Attempt:** attempt_v5p_e_carry_incidental
**Hypothesis ID:** hyp_f0f72af343194ef8 — sha256:f0f72af343194ef8d5af91c7625f161e4cded1b7ef211fb16836d179a9c13be3
**Root cause digest:** sha256:3a647b5c7c37ed1d3ebc3480c4a4b0db1f7c872e00319044acdaeb66e1c365aa

**Hypothesis:** Carry onto real attempts the two defects the rounds fixed incidentally, and leave a guard behind each, so the behaviour rests on work rather than on a side effect of another card.

**Root cause:** Both were repaired as a by-product of a different card, so no attempt covers either and nothing in the suite fails if one regresses.

**Files this workstream owns exclusively:** `tests/test_lineage_v4_hardening.py`,
`tests/test_lineage_v4_cli_flags.py`.

### IMPL-10: Carry the ingress `recorded_at` escape

**Source:** `docs/impl-guides/v5-remediation-impl-artifact_v5_impl_report_20260728.md`#1
**Case ID:** `case_9bc8342adf64a2385d92377a`
**Source artifact:** `artifact_v5_impl_report_20260728` at `sha256:815b4afe…`
**Severity/Priority:** ⚠️ medium
**Workstream:** E — Two incidental fixes with no attempt
**Model:** sonnet

#### Context

**The defect is already fixed at this ref.** All four ingresses take an optional `recorded_at`
threaded from the CLI, and `IngressRecordedAtEscapeTests` guards it — delivered by
pipeline-contract IMPL-5 under `case_a6b0bce734baae55e9159d6b`, which is `verified_resolved`.

This case is the *other* producer's view of the same defect: the v5 implementation report's
finding 1, observed independently. Two producers, two cases, and this one has never had an
attempt. It closes on a carry-and-guard attempt, not on a repair — and the verification is where
the two meet.

#### What to do

1. Confirm the escape works for every ingress by running it, not by reading the neighbouring
   case's report.
2. Extend the guard where it is thin. The existing tests cover acceptance and CLI pass-through;
   check whether a *future-stamped head* is covered end to end for each of the four ingresses.
3. If nothing needs changing, say so plainly in the implementation report.

#### Scope

- Files: `tests/test_lineage_v4_hardening.py`
- New files: none
- Dependencies: none

#### Definition of Done

- [ ] Each of the four ingresses is shown to accept a caller-supplied `recorded_at`, by execution
- [ ] The guard fails when the escape is removed — mutation-probed, probe recorded
- [ ] The relationship to `case_a6b0bce734baae55e9159d6b` is stated in the report so the
      verification can say the two meet
- [ ] `python3 -m unittest discover -s tests -t .` passes; `ruff` and `mypy` clean

#### Edge cases

- Do not re-open the stamping-convention decision; it is decided and `verified_resolved`
- Do not merge the two cases — two producers observed one defect and the graph records both

#### Test scenarios

- **Unit:** each ingress accepts an explicit `recorded_at`
- **Unit (mutation):** remove the parameter from one ingress → the guard fails, naming it

#### Dependencies

- Blocked by: none
- Blocks: nothing

---

### IMPL-11: Carry the fixture that encoded a defect as expected behaviour

**Source:** `docs/impl-guides/v5-remediation-impl-artifact_v5_impl_report_20260728.md`#9
**Case ID:** `case_c6a0a430477788f097f59d8c`
**Source artifact:** `artifact_v5_impl_report_20260728` at `sha256:815b4afe…`
**Severity/Priority:** ⚠️ medium
**Workstream:** E — Two incidental fixes with no attempt
**Model:** sonnet

#### Context

A fixture in `tests/test_lineage_v4_cli_flags.py` registered an artifact whose `document_ref`
used the **project** key at a revision no ref set admitted. It passed only because the defect v5's
IMPL-2 fixed allowed it — the test encoded the bug as expected behaviour, and would have failed
the moment the bug was fixed, reading as a regression caused by the fix. The v5 workstream A found
and rewrote it while implementing IMPL-2, and found two identical fixtures in its own file.

The rewrite happened; no attempt covers this case.

#### What to do

1. Verify the current fixture derives `document_ref` from the graph's own repo key and an admitted
   head — confirmed at `tests/test_lineage_v4_cli_flags.py:157` by the handover triage, but check
   it rather than trusting the note.
2. Do the durable half the finding recommends: **scan for the pattern**. A fixture that only
   passes because of an open defect is invisible until that defect is fixed. Look for other
   `document_ref` constructions in `tests/` that do not derive from the graph.
3. Report what the scan found, including where it found nothing.

#### Scope

- Files: `tests/test_lineage_v4_cli_flags.py`
- New files: none
- Dependencies: none

#### Definition of Done

- [ ] The fixture is verified to derive its locator from admitted graph state
- [ ] The scan for the same shape across `tests/` is performed and its result reported, including
      the negative
- [ ] Any further instance found is fixed or explicitly exempted with a reason
- [ ] `python3 -m unittest discover -s tests -t .` passes

#### Edge cases

- A fixture that *deliberately* builds an inadmissible locator to test a refusal is correct — do
  not "fix" those; the test asserting `DOCUMENT_REF_REVISION_NOT_ADMITTED` needs one
- Distinguishing the two is the whole skill of this card: the question is whether the test asserts
  a refusal or assumes an acceptance

#### Test scenarios

- **Unit:** the suite passes with the write-time binding active
- **Unit:** the deliberate-refusal fixtures still assert their refusals

#### Dependencies

- Blocked by: none
- Blocks: nothing

---

## Workstream F — The read path that cannot answer its own check

**Attempt:** attempt_v5p_f_projection_text
**Hypothesis ID:** hyp_3220a1c9aca2272a — sha256:3220a1c9aca2272a94256e6664e6b451935ea66c2ed75485f40576acc698cd99
**Root cause digest:** sha256:79e198dea6d1c0bed616031eb81cc65dfeeea27b4cdc33f097a40a0e7eb26a85

**Hypothesis:** Return the observation's problem and location from project-cases, so the Known Issues derivation the contract mandates is satisfiable through the graph's own sanctioned read path.

**Root cause:** project-cases was designed to answer case history, and the derivation step added later requires subject text that command never returned.

**Files this workstream owns exclusively (round 2):** `lineage/projection.py`,
`references/lineage-v4.md`.

### IMPL-12: Give `project-cases` the subject text its consumers need

**Source:** `docs/impl-guides/v5-remediation-impl-artifact_v5_impl_report_20260728.md`#12
**Case ID:** `case_5e5bea8df21e72c8da1663da`
**Source artifact:** `artifact_v5_impl_report_20260728` at `sha256:815b4afe…`
**Severity/Priority:** 💡 low
**Workstream:** F — The read path that cannot answer its own check
**Model:** opus

#### Context

v5's IMPL-15 requires verifying that every item under *Not graph cases* matches no case, and names
listing all case IDs as the honest check. But `project-cases` returns only `artifact_id`,
`observation_id`, `ref_set`, `run_id` and `status` for an observation — **no problem or location
text** — so a subject cannot be matched against a case through the graph's only sanctioned read
path. The check is satisfiable today only by reading the source reports, which is exactly what the
preamble tells the next agent not to fall back to.

This verification hit it: the *Not graph cases* half of the re-derivation could not be done
through the graph.

#### What to do

1. Return the observation's problem and location from `project-cases`, or restate that half of the
   check against the source artifacts — the report offers both and the choice belongs to whoever
   reads the code.
2. If you return the text: it lives on the case (`title`) and in the `findings_observed` payload.
   Decide which is authoritative and say why; the case title is truncated, the payload is not.
3. If you restate the check instead: `CLAUDE.md`'s Known Issues preamble is owned by no workstream
   in this guide — surface the required edit rather than making it, per the ownership rule
   IMPL-6 is fixing.

#### Scope

- Files: `lineage/projection.py`, `references/lineage-v4.md`
- New files: none
- Dependencies: none

#### Definition of Done

- [ ] Either `project-cases` returns enough to match a subject to a case, or the contract restates
      the check against what it does return — one route, with the other's rejection recorded
- [ ] `project-cases` stays read-only and appends nothing
- [ ] The output shape change, if any, does not break existing consumers — the Known Issues
      preamble, `impl-verify`'s case-outcome table, and `merge-reviews`' `last_ingress_match`
- [ ] `python3 -m unittest discover -s tests -t .` passes; `ruff` and `mypy` clean

#### Edge cases

- Case titles are truncated at ~110 characters with an ellipsis; a match on truncated text is a
  false negative waiting to happen
- A case with several observations has several problem texts — decide which, or return all
- Output size: `project-cases --root .` over this ledger already returns 137 KB; adding full
  problem text to every observation could multiply that. Say what it costs

#### Test scenarios

- **Unit:** a case with a known problem string is matchable from `project-cases` output alone
- **Integration:** the full-graph form still completes and its consumers still parse it

#### Dependencies

- Blocked by: Workstream A (shares `references/lineage-v4.md`)
- Blocks: nothing

---

## Execution plan

### Round 1 (parallel)

- **Agent 1 — Workstream A: Snapshot provenance and the exclusion set** — IMPL-1, IMPL-2, IMPL-3 — files: `lineage/snapshot.py`, `references/lineage-v4.md`, `tests/test_lineage_v4_validation.py` — complexity: L — model: opus
- **Agent 2 — Workstream B: The documented gate commands** — IMPL-4 — files: `CLAUDE.md`, `references/quality-feedback-loop.md` — complexity: S — model: sonnet
- **Agent 3 — Workstream C: Orchestration rules the skills never stated** — IMPL-5, IMPL-6, IMPL-7, IMPL-8 — files: `start-impl/SKILL.md`, `impl-guide/SKILL.md`, `tests/test_lineage_v4_routing_contract.py` — complexity: L — model: opus
- **Agent 4 — Workstream D: The second unprotected write site** — IMPL-9 — files: `design-prototype/tools/generate-fig.js` — complexity: S — model: sonnet
- **Agent 5 — Workstream E: Two incidental fixes with no attempt** — IMPL-10, IMPL-11 — files: `tests/test_lineage_v4_hardening.py`, `tests/test_lineage_v4_cli_flags.py` — complexity: M — model: sonnet

### Round 2 (after Round 1)

- **Agent 6 — Workstream F: The read path that cannot answer its own check** — IMPL-12 — requires: Workstream A (frees `references/lineage-v4.md`) — files: `lineage/projection.py`, `references/lineage-v4.md` — complexity: M — model: opus

### Round 3 (sequential) — Integration

- Full suite, `ruff`, `mypy`, coverage against `fail_under=73`, `./install.sh`, and
  `python3 references/lineage-v4.py lint --root .`. Resolve conflicts, then record the round
  integrations.

| Round | Agents | Cards | Complexity | Model | Dependencies |
|-------|--------|-------|------------|-------|--------------|
| 1     | 5 parallel | 11 | L | opus, sonnet | none |
| 2     | 1 | 1 | M | opus | Round 1 (Workstream A) |
| 3     | 1 sequential | integration | M | opus | Round 2 |

### File ownership map — no two round-1 workstreams share a file

| Workstream | Owns |
|---|---|
| A | `lineage/snapshot.py`, `references/lineage-v4.md`, `tests/test_lineage_v4_validation.py` |
| B | `CLAUDE.md`, `references/quality-feedback-loop.md` |
| C | `start-impl/SKILL.md`, `impl-guide/SKILL.md`, `tests/test_lineage_v4_routing_contract.py` |
| D | `design-prototype/tools/generate-fig.js` |
| E | `tests/test_lineage_v4_hardening.py`, `tests/test_lineage_v4_cli_flags.py` |
| F (r2) | `lineage/projection.py`, `references/lineage-v4.md` |

**Cross-guide collision, stated because the resolver forced the split.** Workstream B edits
`CLAUDE.md` Environment & Setup and `references/quality-feedback-loop.md`; so does the
`mypy`-scope card in `artifact_pc_process_plan_20260728`. The two defects are neighbours in one
paragraph and could not be one workstream, because a guide binds to exactly one source artifact
and they were observed by two. Run these two rounds sequentially, not concurrently.

---

## Handoff — observations this planning run made about the pipeline

A `guide` cannot open a case, so these are not cards and this guide is not their source. They go
to a **scoped review of the pipeline surface this planning run exercised** —
`impl-guide`'s routing preflight, multi-source planning, and findings admission. Reproduce the
rows verbatim in that review's findings table; `### Partial-bootstrap ingress` reads the findings
table and only the findings table, and the fingerprint covers `type`, `severity`, `location` and
`problem`, so a reworded cell opens a new case beside the one it meant to continue.

| Type | Severity | Location | Problem | Recommendation |
|---|---|---|---|---|
| Contract defect | ⚠️ medium | `lineage/resolver.py` `_resolve_guide`, `impl-guide/SKILL.md` `## Lineage preflight` | A guide binds to exactly one `source_artifact_id`, and every planned case must carry an observation against that artifact at that ref set, so cases observed by two artifacts cannot be planned in one guide. Measured this run: planning the 17 unplanned process cases required two guides and the three verification findings two more, because the cases span four registered artifacts. The `merged_review` path exists but admits only reviews, not implementation or verification reports. The handover written for this exact task instructed a single `/impl-guide` naming both sources, which the resolver refuses with `MISSING_REF:source_observation:{case_id}` — so the constraint is not discoverable from the skill either. | Either accept a set of source artifacts for a non-merged plan, requiring each case to be observed by one of them, or state the one-artifact rule in `impl-guide/SKILL.md` and say that planning across producers needs one guide per producer. Silence currently reads as support. |
| Rule discovered from code | 💡 low | `lineage/ingress.py` `review_case_fingerprint`, `references/lineage-v4.md` `### Partial-bootstrap ingress` | The `producer` argument to `review_case_fingerprint` is the **skill name** (`start-impl` for an implementation report, `impl-verify` for a verification report), but `### Partial-bootstrap ingress` documents only the producer *key* format `<artifact_id>:finding-<n>` and never says what string the fingerprint's producer argument takes. This run recovered it by brute-forcing candidates against an existing case's recorded fingerprint. Getting it wrong opens a different case for the same finding, silently. | State the producer string beside the producer-key format — it is the second column of the same table, so the table already knows it. |
