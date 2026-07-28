# Implementation Guide — Pipeline contract round process debt

- **Source:** `docs/impl-guides/pipeline-contract-impl-artifact_pc_impl_report_20260728.md`
- **Generated:** 2026-07-28
- **Severity filter:** low (all 5 findings became cards)
- **Toolkit version:** 1.23.0

## Lineage
- **Project:** `project_claude_skills` / `github.com/mkoslacz/claude-skills`; initiative `N/A`
- **Planning run / guide artifact:** `run_pc_process_plan_20260728` / `artifact_pc_process_plan_20260728`
- **Based on:** source artifact `artifact_pc_impl_report_20260728` at `sha256:5b4c96d267b2a7a8f814ede546974da18af8a24f3f332c0ea137615fa6c74455`, producing run `run_pc_implementation_20260728`, at exact `ref_set` `repo_claude_skills` / `toolkit` → `sha256:44699a9cc2251beacca56d2f7c265f4997118995be6b6a47d6107638df6bf834`; graph frontier `evt_v5_process_plan_artifact`. Not a merged review — one raw source receipt only.
- **Cases:** `case_4e0c85827db37be81461a3b9`, `case_bdd3428725abb0ddeef96fbc`, `case_81ea1b57ec63ff54ac0b1381`, `case_f1ef2bc72386ee83175e9953`, `case_580f9e58bb86c1503f644878` — each card below names exactly one; each workstream's attempt scope is the union of its cards' cases.
- **Authority:** this immutable plan is not an attempt, integration, verification, merge, deployment, or live proof.

## Semantic retrieval
- **Semantic summary:** Plans the five defects the pipeline-contract round observed while executing itself — an attempt-to-integration window that a concurrent head move strands permanently, artifact mutation that is detectable but never detected, an ingress that still reads past an unrecognized key, two skill descriptions that under-describe a documented capability, and a type-check command whose natural variant reads a clean repository as broken.
- **Delivery state:** planned — this guide is not implementation, verification, merge, or deployment evidence.
- **Source provenance:** `docs/impl-guides/pipeline-contract-impl-artifact_pc_impl_report_20260728.md` at content digest `sha256:5b4c96d2…`, ref set `sha256:44699a9c…` (content-addressed worktree digest, not a commit)
- **Retrieval terms:** attempt-integration concurrency window; carried-forward head chain binding; registered artifact mutation detection; ingress request key whitelist; skill description capability parity; mypy configured scope override

---

## New Patterns This Guide Introduces

| Pattern | Created by | Location | Used by |
|---------|-----------|----------|---------|
| A request-key whitelist pinned against its own handler's source | IMPL-1 | `lineage/cli.py` | IMPL-1; every future ingress handler |
| `lint` as a byte-integrity check, not only a structural one | IMPL-2 | `lineage/linter.py` | IMPL-2 |
| Binding an attempt through the recorded head chain rather than by head equality | IMPL-3 | `lineage/projection_handlers.py` | IMPL-3 |

---

## Workstream A — The ingress key whitelist, at every handler

**Attempt:** attempt_pcp_a_ingress_keys
**Hypothesis ID:** hyp_a94871da725899cd — sha256:a94871da725899cd1856c7e85d629ff4d05e8d413a43fbe7b21297ed8c118d29
**Root cause digest:** sha256:72c12b2032b91e352ae0052d1f21b0559bafcb9c2e33a3ed62bde711a2e3da58

**Hypothesis:** Apply the proposal ingress's key whitelist to every other ingress request handler, keeping an empty findings list legal where it is meaningful, so a misnamed key is refused instead of silently producing zero cases.

**Root cause:** The whitelist was added to the one handler whose defect was observed, leaving every sibling handler reading past an unrecognized key exactly as it did before.

**Files this workstream owns exclusively:** `lineage/cli.py`, `lineage/ingress.py`,
`tests/test_lineage_v4_validation.py`.

### IMPL-1: Extend the request-key whitelist to `run_ingest_review`

**Source:** `docs/impl-guides/pipeline-contract-impl-artifact_pc_impl_report_20260728.md`#3
**Case ID:** `case_81ea1b57ec63ff54ac0b1381`
**Source artifact:** `artifact_pc_impl_report_20260728` at `sha256:44699a9c…`
**Severity/Priority:** ⚠️ medium
**Workstream:** A — The ingress key whitelist, at every handler
**Model:** opus

#### Context

`run_ingest_review` reads past any unrecognized request key, exactly as `run_ingest_proposal` did
before the pipeline-contract IMPL-1. A review request naming its list `items` instead of
`findings` registers the artifact and the run and opens zero cases, returning `complete`. Unlike a
proposal, an empty findings table is a legal review result, so the empty-list half must stay — but
the unknown-key half is the same silent-loss defect and was left standing when its sibling was
fixed.

Confirmed at this ref: `PROPOSAL_REQUEST_KEYS` is the only whitelist in `lineage/cli.py`.

#### What to do

1. Apply the same whitelist shape to `run_ingest_review`: reject an unrecognized key with a reason
   naming the expected one, and keep `findings: []` legal.
2. Pin the whitelist against the handler's own source the way `PROPOSAL_REQUEST_KEYS` is — the
   existing test that asserts "the whitelist covers every key the handler actually reads" is the
   model to copy, not to re-invent.
3. **Find all occurrences.** The verification of 2026-07-28 recorded that `run_ingest_findings`
   and `run_ingest_merged_review` carry the same shape and are named in no report; that is
   `case_afa70a753ea3422cdc8a4763`, planned separately in
   `artifact_pc_verify_plan_20260728`. Coordinate rather than duplicate: if this card's
   mechanism generalizes cleanly to all of them, say so and let the other card verify the
   inventory rather than re-implement.

#### Scope

- Files: `lineage/cli.py` (`run_ingest_review` and the whitelist constants), `lineage/ingress.py`
  only if the refusal must sit below the CLI
- New files: none
- Dependencies: none

#### Definition of Done

- [ ] A review request carrying an unrecognized key is refused with a reason naming the expected
      key, and appends nothing
- [ ] `findings: []` remains a legal review result — asserted by a test that would fail if the
      proposal's `PROPOSAL_HAS_NO_ITEMS` rule were copied across
- [ ] The whitelist is pinned against the handler's own source, so the two cannot drift
- [ ] The defect is reproduced before the fix and shown refused after it, with actual command
      output in the implementation report
- [ ] `python3 -m unittest discover -s tests -t .` passes; `ruff` and `mypy` clean

#### Edge cases

- `ingest_proposal` delegates to `ingest_review`; the refusal must not fire twice or contradict
  the proposal path's own reasons
- An alias map already exists for keys the handler does not read — extend it rather than
  duplicating the concept
- A caller passing a key that a *future* version will read gets a refusal today; that is correct,
  but the reason must name the expected key so it is actionable

#### Test scenarios

- **Unit:** a review request with `items` instead of `findings` → refused, zero events
- **Unit:** `findings: []` → accepted, artifact and run registered, zero cases, `complete`
- **Unit:** the whitelist equals the set of keys the handler reads

#### Dependencies

- Blocked by: none
- Blocks: nothing. **Cross-guide note:** `case_afa70a753ea3422cdc8a4763`
  (`artifact_pc_verify_plan_20260728`) touches `lineage/cli.py` for the sibling-site inventory.
  Run the two rounds sequentially.

---

## Workstream B — Detecting a mutated artifact

**Attempt:** attempt_pcp_b_artifact_integrity
**Hypothesis ID:** hyp_b5ded8609055b7f7 — sha256:b5ded8609055b7f7471dd4e6447867ce381d6660e5780ec270d7afc3a7a7fc58
**Root cause digest:** sha256:81d260d936f21cbd59ea21e998505a3d9a5a916a770df76051dc344d2136427d

**Hypothesis:** Have lint verify the bytes of every registered artifact whose document is present in the tree, reporting a warning rather than an error, so a mutated artifact is detected by the ordinary flow instead of by someone remembering to check.

**Root cause:** Artifact mutation is detectable only through a command nobody is required to run, so the digest already on the graph is never compared against the file it binds.

**Files this workstream owns exclusively:** `lineage/linter.py`,
`tests/test_lineage_v4_hardening.py`.

### IMPL-2: Make `lint` detect a mutated registered artifact

**Source:** `docs/impl-guides/pipeline-contract-impl-artifact_pc_impl_report_20260728.md`#2
**Case ID:** `case_bdd3428725abb0ddeef96fbc`
**Source artifact:** `artifact_pc_impl_report_20260728` at `sha256:44699a9c…`
**Severity/Priority:** ⚠️ medium
**Workstream:** B — Detecting a mutated artifact
**Model:** opus

#### Context

Mutating a registered artifact is detectable but nothing detects it. `verify-artifact` reports
`ARTIFACT_BYTES_MUTATED` only when a human thinks to run it; no writer, no `lint` and no resolver
checks that a registered document still matches its bound digest. Reproduced during the
pipeline-contract round by the orchestrator editing a registered integration receipt: the mutation
stood undetected until `verify-artifact` was run by hand, and nothing in the ordinary flow would
have caught it.

Confirmed at this ref: zero digest checks in `lineage/linter.py`.

#### What to do

1. Have `lint` verify the bytes of every registered artifact **whose document is present in the
   tree**, using the digest already on the graph and the path already in `document_ref`.
2. Report it as a **warning, not an error** — a moved or absent file is normal and must not be
   fatal. `lint` returning non-complete for an artifact someone archived would break every flow.
3. Say what the check costs: one read per artifact. This ledger holds 55+; state the measured
   time so a future reader can judge whether it should become opt-out.

#### Scope

- Files: `lineage/linter.py`
- New files: none
- Dependencies: none

#### Definition of Done

- [ ] `lint` reports a warning naming the artifact when a registered document's bytes no longer
      match its bound digest — demonstrated by mutating a copy, not asserted
- [ ] An absent or moved document is **not** an error and not a warning of the same kind; state
      which it is and why
- [ ] `lint --root .` still returns `complete` on this repository with no warnings
- [ ] The added cost is measured and recorded
- [ ] `python3 -m unittest discover -s tests -t .` passes; `ruff` and `mypy` clean

#### Edge cases

- `document_ref` is a portable locator, not a filesystem path — resolving it to a local file is
  the part most likely to be wrong; a locator naming another repository is not checkable here
- A worktree checkout may legitimately lack `docs/`; that is the absent case, not mutation
- The check must stay read-only and offline — `lint` has no network and must keep none

#### Test scenarios

- **Unit:** registered artifact with matching bytes → no warning
- **Unit:** same artifact with one byte changed → warning naming it, `lint` still usable
- **Unit:** artifact whose document is absent → no mutation warning

#### Dependencies

- Blocked by: none
- Blocks: nothing

---

## Workstream C — The attempt-to-integration window

**Attempt:** attempt_pcp_c_integration_window
**Hypothesis ID:** hyp_abb5ec59081005a9 — sha256:abb5ec59081005a9426900b098edd7af3b5ebbd9b1183ce8fb35db41a598f5be
**Root cause digest:** sha256:9935b90f7ad2f4db6f8998875d3ee26236711f27a0784a4c371e268015cc83a6

**Hypothesis:** Let an integration bind an attempt whose opening head is an ancestor of current_refs through the recorded head chain, the way observation and planning already carry forward, so a concurrent head move stops stranding correct work permanently.

**Root cause:** _apply_integration requires one value to equal both current_refs and each attempt's own recorded head, and any concurrent head move between attempt_started and integration separates those two values forever.

**Files this workstream owns exclusively:** `lineage/projection_handlers.py`,
`references/lineage-v4.md`, `tests/test_lineage_v4_attempt_verify_reconcile.py`.

### IMPL-3: Let an integration bind an attempt across a carried-forward head

**Source:** `docs/impl-guides/pipeline-contract-impl-artifact_pc_impl_report_20260728.md`#1
**Case ID:** `case_4e0c85827db37be81461a3b9`
**Source artifact:** `artifact_pc_impl_report_20260728` at `sha256:44699a9c…`
**Severity/Priority:** ⚠️ medium
**Workstream:** C — The attempt-to-integration window
**Model:** opus

#### Context

`_apply_integration` requires the integration's `expected_head_set` to equal `current_refs`
(`projection_handlers.py:1034`) and, separately, to equal every attached attempt's own
`expected_head_set` (`:1067`). Any writer advancing the head between an attempt opening and its
round integrating separates those two values permanently, and **no value satisfies both**.

Reproduced live in the pipeline-contract round: a concurrent session recorded a `manual_hotfix`
between round 2's `attempt_started` and its integration, and both attempts became
`INTEGRATION_ATTEMPT_HEAD_MISMATCH` forever. The work was merged and correct; only the binding was
lost. `attempt_pc_d_proposal_root` and `attempt_pc_e_ingress_clock` are still on the graph at
`integration_state: candidate` as evidence, and the verification of 2026-07-28 confirmed they
carry hypothesis and root-cause digests identical to their re-bound twins.

#### What to do

1. Give an integration a way to bind an attempt whose opening head is an ancestor of
   `current_refs` **through the recorded head chain** — `ref_set_is_current_or_carried_forward`
   already does exactly this for observation and planning, so the mechanism exists and should be
   reused rather than re-invented.
2. If that is genuinely unsafe, take the documented alternative instead: state in the contract
   that a concurrent head move strands every open attempt, and name re-binding at the current head
   as the **sanctioned** recovery — so it is a procedure rather than the improvisation this round
   had to invent.
3. Whichever route, record why the other was not taken.

#### Scope

- Files: `lineage/projection_handlers.py` (`_apply_integration`), `references/lineage-v4.md`
- New files: none
- Dependencies: none

#### Definition of Done

- [ ] One route chosen, implemented, and the rejected one recorded with its reason
- [ ] If route 1: an attempt opened at a head that `current_refs` carries forward binds, and a
      genuinely divergent attempt still does **not** — both demonstrated
- [ ] If route 2: the contract states the stranding and the re-binding procedure, and an
      exact-string test pins both, scoped and mutation-checked
- [ ] The two stranded attempts on this ledger stay exactly as they are — they are evidence, and
      no route may retroactively bind them
- [ ] `lint --root .` still returns `complete`
- [ ] `python3 -m unittest discover -s tests -t .` passes; `ruff` and `mypy` clean

#### Edge cases

- Loosening the head gate is a correctness change to the one event that moves `current_refs` —
  the risk is binding an attempt whose work was built on a tree the integration does not describe
- More than one graph head is reconciliation, not carry-forward; this route must not swallow that
- An attempt opened at a head that was *superseded by a revert* is not carried forward in the
  meaningful sense even if the chain reaches it

#### Test scenarios

- **Unit:** attempt opened at H1, movement H1→H2, integration at H2 → binds under route 1
- **Unit:** attempt opened on a divergent branch → still refused
- **Integration:** the repository's own ledger still lints complete and no historical attempt
  changes state

#### Dependencies

- Blocked by: none
- Blocks: nothing

---

## Workstream D — Descriptions that under-describe their skill

**Attempt:** attempt_pcp_d_skill_descriptions
**Hypothesis ID:** hyp_48a708a781d49e69 — sha256:48a708a781d49e69c64a3a95d0fd59c1f8fa12fb87bac11dfe1a4976c503845e
**Root cause digest:** sha256:ab66fa55caf32d1dbeab7fcaec6afa1b714b7b958d24406f5b9033618da42a7e

**Hypothesis:** State in each skill's description the capability its body already documents, and decide whether the toolkit wants that as a stated rule, so an operator can learn from the description what the skill will do.

**Root cause:** A capability added to a skill's body never reached the frontmatter description, which is the only text an operator and the router actually read.

**Files this workstream owns exclusively:** `impl-verify/SKILL.md`, `legal-review/SKILL.md`,
`tests/test_lineage_v4_routing_contract.py`.

### IMPL-4: Put the two undocumented capabilities in their descriptions

**Source:** `docs/impl-guides/pipeline-contract-impl-artifact_pc_impl_report_20260728.md`#4
**Case ID:** `case_f1ef2bc72386ee83175e9953`
**Source artifact:** `artifact_pc_impl_report_20260728` at `sha256:44699a9c…`
**Severity/Priority:** 💡 low
**Workstream:** D — Descriptions that under-describe their skill
**Model:** sonnet

#### Context

Two skills' descriptions under-describe a capability their body documents. `impl-verify` never
mentions its **detached-legacy assessment** mode, which has its own preflight, its own delivery
states and its own artifact naming. `legal-review` never mentions the **self-delta re-run** that
its two structurally parallel siblings, `ux-review` and `conversion-review`, both state verbatim
in their own descriptions.

Distinct from the routing failure the pipeline-contract IMPL-9 fixed: the trigger already reaches
these skills, so nothing is unreachable — the operator simply cannot learn from the description
what the skill will do.

#### What to do

1. State both capabilities in the two descriptions, matching the wording the parallel skills
   already use for the self-delta case rather than inventing a third phrasing.
2. Keep every existing trigger — this adds, it does not replace.
3. Decide whether the toolkit wants a stated rule that a capability documented in a skill's body
   must appear in its `description`. This is the third instance; say yes or no with a reason
   rather than leaving it for a fourth.

#### Scope

- Files: `impl-verify/SKILL.md`, `legal-review/SKILL.md`, and — if the answer to step 3 is yes —
  the convention's home in `references/claude-md-template.md` **is owned by no workstream here**;
  surface the required edit rather than making it
- New files: none
- Dependencies: none

#### Definition of Done

- [ ] `impl-verify`'s description names the detached-legacy assessment mode
- [ ] `legal-review`'s description names the self-delta re-run, in the wording its siblings use
- [ ] Every pre-existing trigger in both files is still present — verified against the
      whitespace-normalized frontmatter, because a YAML line break defeats a naive grep
- [ ] The rule question from step 3 is answered in one line with its reason
- [ ] Both files stay under the 88,000-byte `SKILL.md` cap
- [ ] `python3 -m unittest discover -s tests -t .` passes — check whether any test pins either
      description before editing

#### Edge cases

- `impl-verify`'s detached mode is deliberately *not* a graph flow; the description must not imply
  it produces closure
- `legal-review`'s sibling wording is pinned by tests in at least one of the three skills — reuse
  it exactly rather than paraphrasing
- A description is matched by the router; adding text changes trigger behaviour, so do not remove
  or reorder existing phrases

#### Test scenarios

- **Unit:** both capabilities appear in the respective descriptions
- **Unit:** the pre-existing trigger set is unchanged, checked on normalized whitespace

#### Dependencies

- Blocked by: none
- Blocks: nothing

---

## Workstream E — The type-check command's configured scope

**Attempt:** attempt_pcp_e_mypy_scope
**Hypothesis ID:** hyp_763a84d4125c6c64 — sha256:763a84d4125c6c64937c0a39b2a0e02287ff3fd0f0bef4bbda7520ee52638ccb
**Root cause digest:** sha256:232bf61b60ebf0f3031d3dfd15a704baa628349fa49bd2ba656418eb7873e6a2

**Hypothesis:** Publish the type-check command in its exact configured-scope form and say in one clause that a positional path overrides that scope, so an agent cannot land in the variant that reads a clean repository as broken.

**Root cause:** The documented command omits that a positional path overrides pyproject's configured file set, so the natural variant surfaces pre-existing errors the gate deliberately excludes.

**Files this workstream owns exclusively:** `CLAUDE.md`,
`references/quality-feedback-loop.md`.

### IMPL-5: Publish the type-check command with its scope caveat

**Source:** `docs/impl-guides/pipeline-contract-impl-artifact_pc_impl_report_20260728.md`#5
**Case ID:** `case_580f9e58bb86c1503f644878`
**Source artifact:** `artifact_pc_impl_report_20260728` at `sha256:44699a9c…`
**Severity/Priority:** 💡 low
**Workstream:** E — The type-check command's configured scope
**Model:** sonnet

#### Context

The documented type-check command is ambiguous in a way that produces a false failure.
`python3 -m mypy` honours `pyproject.toml`'s `files = ["lineage"]` and reports clean;
`python3 -m mypy .` overrides that scope and surfaces roughly 98 pre-existing errors in `tests/`,
which the gate deliberately excludes. An agent that adds a path or a flag positionally lands in
the second form and reads a clean repository as broken. One workstream hit it during the
pipeline-contract round.

#### What to do

1. Publish the exact invocation with **no path argument** in Environment & Setup.
2. Say in one clause that adding a positional path overrides the configured scope — the caveat is
   the point, not the command.
3. Mirror it in `references/quality-feedback-loop.md`, keeping that file portable: the *shape* of
   the caveat generalizes, this repository's `files = ["lineage"]` does not.

#### Scope

- Files: `CLAUDE.md` (Environment & Setup), `references/quality-feedback-loop.md`
- New files: none
- Dependencies: none

#### Definition of Done

- [ ] The published command has no positional path and the override caveat sits beside it
- [ ] Both forms are demonstrated in the implementation report — clean without a path, noisy with
      one — so the caveat is evidenced rather than asserted
- [ ] `references/quality-feedback-loop.md` states the shape without hard-coding this repository's
      configured file set
- [ ] `CLAUDE.md` stays within its cap (`wc -c`)
- [ ] `python3 -m unittest discover -s tests -t .` passes

#### Edge cases

- The same class of trap applies to `ruff` and `coverage` with different symptoms — say whether
  they are affected rather than leaving it implied
- This card and `case_2800e438b1e2ebe4e3a46cd6` (cache redirection, planned in
  `artifact_v5_process_plan_20260728`) edit the **same paragraph**; the published command must end
  up carrying both the redirection and the scope caveat
- Do not change `pyproject.toml`'s `files` setting — the gate's scope is deliberate

#### Test scenarios

- **Integration:** the published command run verbatim exits 0 on a clean tree
- **Unit:** `wc -c CLAUDE.md` under the cap

#### Dependencies

- Blocked by: none
- Blocks: nothing. **Cross-guide note:** land after `case_2800e438b1e2ebe4e3a46cd6`, or merge the
  two edits by hand — they share one paragraph in two files.

---

## Execution plan

### Round 1 (parallel)

- **Agent 1 — Workstream A: The ingress key whitelist** — IMPL-1 — files: `lineage/cli.py`, `lineage/ingress.py`, `tests/test_lineage_v4_validation.py` — complexity: M — model: opus
- **Agent 2 — Workstream B: Detecting a mutated artifact** — IMPL-2 — files: `lineage/linter.py`, `tests/test_lineage_v4_hardening.py` — complexity: M — model: opus
- **Agent 3 — Workstream C: The attempt-to-integration window** — IMPL-3 — files: `lineage/projection_handlers.py`, `references/lineage-v4.md`, `tests/test_lineage_v4_attempt_verify_reconcile.py` — complexity: L — model: opus
- **Agent 4 — Workstream D: Descriptions that under-describe their skill** — IMPL-4 — files: `impl-verify/SKILL.md`, `legal-review/SKILL.md`, `tests/test_lineage_v4_routing_contract.py` — complexity: S — model: sonnet
- **Agent 5 — Workstream E: The type-check command's configured scope** — IMPL-5 — files: `CLAUDE.md`, `references/quality-feedback-loop.md` — complexity: S — model: sonnet

### Round 2 (sequential) — Integration

- Full suite, `ruff`, `mypy`, coverage against `fail_under=73`, `./install.sh`, and
  `python3 references/lineage-v4.py lint --root .`. Workstream C changes the projection, so run
  the full ledger lint before and after and diff the CLI JSON, the way a pure refactor is proved.

| Round | Agents | Cards | Complexity | Model | Dependencies |
|-------|--------|-------|------------|-------|--------------|
| 1     | 5 parallel | 5 | L | opus, sonnet | none |
| 2     | 1 sequential | integration | M | opus | Round 1 |

### File ownership map — no two round-1 workstreams share a file

| Workstream | Owns |
|---|---|
| A | `lineage/cli.py`, `lineage/ingress.py`, `tests/test_lineage_v4_validation.py` |
| B | `lineage/linter.py`, `tests/test_lineage_v4_hardening.py` |
| C | `lineage/projection_handlers.py`, `references/lineage-v4.md`, `tests/test_lineage_v4_attempt_verify_reconcile.py` |
| D | `impl-verify/SKILL.md`, `legal-review/SKILL.md`, `tests/test_lineage_v4_routing_contract.py` |
| E | `CLAUDE.md`, `references/quality-feedback-loop.md` |

**Two cross-guide collisions, both forced by the one-source-per-guide rule.** Workstream E shares
`CLAUDE.md` and `references/quality-feedback-loop.md` with `artifact_v5_process_plan_20260728`'s
workstream B; workstream A shares `lineage/cli.py` with `artifact_pc_verify_plan_20260728`. Run
the four rounds sequentially rather than concurrently.

---

## Handoff — observations this planning run made about the pipeline

Recorded once, in `artifact_v5_process_plan_20260728`'s handoff table, because both planning runs
observed the same two things and a reworded row would open a second case beside the first. Nothing
new was observed here.
