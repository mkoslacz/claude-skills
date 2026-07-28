# Implementation Guide — Pipeline contract remediation

- **Source:** `docs/audits/pipeline-contract-review-art_pipeline_contract_20260728.md`
- **Generated:** 2026-07-28
- **Severity filter:** low (all 9 findings became cards)
- **Toolkit version:** 1.23.0

## Lineage
- **Project:** `project_claude_skills` / `github.com/mkoslacz/claude-skills`
- **Planning run / guide artifact:** `run_pipeline_contract_plan_20260728` / `artifact_pipeline_contract_plan_20260728`
- **Based on:** `art_pipeline_contract_20260728` at ref set `repo_claude_skills` / `toolkit` → `sha256:dc9ac99552632dbf75072bff7492dbf18bfab732c8c12fd3c31efcc597f5a64b`; graph frontier `evt_38cb2f2678667c697668348c`
- **Cases:** `case_40a1ac6ae1dfc09d36735a9e`, `case_fa4f0ab3619a5de7ab2df284`, `case_3f494f79934aee6a720b11ce`, `case_6ad6dcb032d8fef38b269043`, `case_f8e9f3e75e592052cd528d63`, `case_d98d7956c532dca83879cbeb`, `case_ccedc13f7ff8b2d1aff283e6`, `case_a6b0bce734baae55e9159d6b`, `case_3ff383243314b9fc364b4e8e`
- **Authority:** this immutable plan is not an attempt, integration, verification, merge, deployment, or live proof.

## Semantic retrieval
- **Semantic summary:** Plans the remediation of the nine findings the scoped pipeline-contract review observed — the silent `ingest-proposal` item loss, the unmarked proposal-rooted graph, the version-display path that does not reach `version.txt`, three `start-impl` sections that generalize from this repository's own layout, the impossible postflight, the finalization order that cannot carry its own late findings, and the ingress clock freeze whose repair arrived as movement — in six workstreams whose file sets are disjoint within a round.
- **Delivery state:** planned — not implementation, verification, merge, or deployment evidence.
- **Source provenance:** `docs/audits/pipeline-contract-review-art_pipeline_contract_20260728.md` at ref `sha256:dc9ac995…`
- **Retrieval terms:** `ingest-proposal` items key; proposal root bootstrap marker; version-display repo root; expected base as correctness condition; exclusion union derivation; postflight resolve window; finalization order late findings; ingress `recorded_at` escape

---

## New Patterns This Guide Introduces

| Pattern | Created by | Location | Used by |
|---|---|---|---|
| An ingress refusal for a request whose item list is empty or misnamed | IMPL-1 | `lineage/ingress.py`, `lineage/cli.py` | IMPL-1; every future ingress |
| A bootstrap source kind for a root that observed no code | IMPL-4 | `lineage/schema.py` | IMPL-4 |
| A rule stated as a derivation plus a worked example, rather than as one repository's example | IMPL-3 | `start-impl/SKILL.md` | IMPL-3, IMPL-6, IMPL-8 |

---

## Workstream A — The silent proposal item loss

**Attempt:** attempt_pc_a_proposal_items
**Hypothesis ID:** hyp_b170d58513325e93 — sha256:b170d58513325e93288fd2beb9c7713862345c3ff80ee8e308ec483b040a2c7a
**Root cause digest:** sha256:1048922aa84625127b315489acf40c2f2b6ddc027a036655aa4f07867e9c4a16

**Hypothesis:** Reject an ingest-proposal request that carries no admissible items, and reject an unrecognized key, so an operator's feature request cannot be reported as a success it did not achieve.

**Root cause:** `run_ingest_proposal` defaults a missing `items` key to the empty list, so a request naming its items under any other key is indistinguishable from a proposal that legitimately carried none — and for a proposal, none is never legitimate.

**Files this workstream owns exclusively:** `lineage/cli.py`, `lineage/ingress.py`, `tests/test_lineage_v4_validation.py`.

### IMPL-1: Refuse a proposal that carries no items

**Source:** review row 7 · **Case ID:** `case_40a1ac6ae1dfc09d36735a9e` · **Severity:** ⚠️ medium · **Model:** opus

#### Context

Reproduced twice today on a clean repository, before and after an unrelated change to the same
file: a request carrying `findings` instead of `items` returns `status: complete`,
`appended: true`, `reasons: []`, `warnings: []` — and the graph holds one artifact, one run,
**zero cases and zero observations**, with `lint` → `complete`. `findings` is the key every
other ingress in this toolkit uses and the one `### Partial-bootstrap ingress` names, so the
mistake is the default one, not an exotic one.

#### What to do

1. Refuse an empty item list for `ingest-proposal` with its own reason — the review suggests
   `PROPOSAL_HAS_NO_ITEMS` — instead of `request.get("items", [])`. For a proposal an empty list
   is never meaningful, unlike a review with no findings table, which the contract deliberately
   allows.
2. Refuse a request carrying an unrecognized `findings` key with a reason that names the correct
   key, rather than ignoring it. **Decide and state** whether other unrecognized keys are also
   refused; a whitelist and a single-key special case are both defensible and the choice belongs
   to whoever reads the request-parsing code.
3. **Find all occurrences.** Check every `request.get(..., [])` and `request.get(..., {})` in
   `lineage/cli.py` for the same silent-default shape and report what you find, even where you
   leave it alone.

#### Definition of Done

- [ ] A request with `items: []` is refused, appends nothing, and names its own reason
- [ ] A request carrying `findings` instead of `items` is refused with a reason naming `items`
- [ ] A valid request with items still succeeds and opens its cases unchanged
- [ ] **The defect is reproduced before the fix and shown refused after it**, both recorded in the
      workstream report with the actual command output
- [ ] Every other silent `request.get(key, [])` in `lineage/cli.py` is listed in the report
- [ ] `python3 -m unittest discover -s tests -t .` passes; `ruff` and `mypy` clean

#### Edge cases

- A review with no findings table stays legal — do not tighten `ingest-review`
- `ingest_proposal` delegates to `ingest_review`, so the refusal must sit where the proposal
  path can be distinguished from the review path
- The empty-list refusal and the unknown-key refusal are different failures and need different
  reasons, or the operator cannot tell which mistake they made

---

## Workstream B — The version path that does not reach the version

**Attempt:** attempt_pc_b_version_path
**Hypothesis ID:** hyp_2a296de5889fd845 — sha256:2a296de5889fd845783bb37da3130066a57af55a79d266b59ad8a753099e4f54
**Root cause digest:** sha256:ad71b342d9582c153018bb209959e2e1381b62bbdbceb912964228595b5022ab

**Hypothesis:** Resolve `version.txt` from the toolkit repository root the way `lineage-v4.py` already does, so the published procedure reproduces the value it publishes.

**Root cause:** The shared procedure names the parent directory of its own file as the repo root, which is true for a file at the root and false for every file under `references/` — where this file lives.

**Files this workstream owns exclusively:** `references/version-display.md`.

### IMPL-2: Point the version procedure at the repository root

**Source:** review row 2 · **Case ID:** `case_fa4f0ab3619a5de7ab2df284` · **Severity:** 💡 low · **Model:** sonnet

#### Context

`references/version-display.md:7` says "resolve it via this file's real path → parent dir →
`version.txt`". Verified today: the real path is `<repo>/references/version-display.md`, its
parent is `<repo>/references/`, and `ls references/version.txt` fails — `version.txt` is one
level up. `references/lineage-v4.py:9` does it correctly with
`Path(__file__).resolve().parents[1]`.

All 17 skills cite this file, so every one of them carries the defect.

#### What to do

1. Correct the step to name the **repository root**, deriving it the way `lineage-v4.py` does.
2. Keep the surrounding reasoning intact — the point about the symlink and about the working
   directory being the target project is correct and load-bearing; only the hop is wrong.
3. Check whether any skill restates the resolution rather than citing it. If one does, that is a
   second site: report it rather than editing a file this workstream does not own.

#### Definition of Done

- [ ] The step names the repository root and the derivation is stated concretely enough to follow
- [ ] Following the corrected procedure by hand from `references/version-display.md` reaches
      `version.txt` — demonstrated in the report, not asserted
- [ ] Any skill restating rather than citing the rule is reported, not edited
- [ ] `python3 -m unittest discover -s tests -t .` passes

#### Edge cases

- A skill reached through `~/.claude/skills/{skill}` → repo symlink: the real path resolves into
  the repository, which is the case the sentence exists for
- `~/.codex/skills/` is the second install location and behaves the same way
- Do not make the rule depend on the working directory — it is the target project

---

## Workstream C — Rules stated at the level they actually hold

**Attempt:** attempt_pc_c_start_impl_rules
**Hypothesis ID:** hyp_7df6d9c130f2e540 — sha256:7df6d9c130f2e540a962eb07cd4d84d17a746c4592f881c2ec9a8c0e3a55d7f3
**Root cause digest:** sha256:fb328071a4c071f5e67480f7b5b36844b902ac9d249d6d9c884c337cd5b2b316

**Hypothesis:** State each rule in `start-impl` at the level it actually holds — the exclusion union as a derivation rather than one repository's example, the expected-base check as a round-correctness condition rather than a recommendation, and the postflight as the checks that can actually run — so a project whose layout differs from the toolkit's own is not led into the failure the rule exists to prevent.

**Root cause:** Three sections of `start-impl` generalize from this repository's own layout and this repository's own tooling, so each states as fact something that is only true here, and the reader in a different project follows an instruction that produces the exact state it was written to avoid.

**Files this workstream owns exclusively:** `start-impl/SKILL.md`, `references/lineage-v4.md`, `tests/test_lineage_v4_routing_contract.py`.

**Four cards, one file.** They are one workstream because all four land in `start-impl/SKILL.md`
and two also in `references/lineage-v4.md`. Never run them in parallel.

### IMPL-3: Separate the exclusion rule from this repository's example

**Source:** review row 3 · **Case ID:** `case_6ad6dcb032d8fef38b269043` · **Severity:** 💡 low · **Model:** opus

`start-impl/SKILL.md:890-894` derives the exclusion union correctly and then concludes from
**this repository's** union that the implementation report and integration receipts "sit outside
the audited tree". Under defaults-only exclusions both are inside, and the section's own ordering
then leaves the last in-scope write after the last snapshot — producing the `STALE_CODE_HEAD` the
section exists to prevent.

- [ ] The rule (derive the union; everything outside it is in scope) is stated separately from the
      toolkit-repository example, and the example is labelled as one
- [ ] A variant is written for a project where `docs/` is in scope: round artifacts are created
      **before** the result snapshot and registered on a ref set that already contains them
- [ ] The two orderings are distinguishable by a reader who knows only their own exclusion set
- [ ] `python3 -m unittest discover -s tests -t .` passes

### IMPL-6: Raise the expected-base block to a round-correctness condition

**Source:** review row 1 · **Case ID:** `case_3f494f79934aee6a720b11ce` · **Severity:** ⚠️ medium · **Model:** opus

Measured across three independent rounds: 3/3, 5/6, and — in this toolkit's own v5 remediation —
**9/9** worktree agents created at a stale base. Every one recovered only because the prompt
carried the block.

**Half of this card cannot be closed here and the DoD must say so.** The worktree's base commit
is assigned by the Claude Code harness, not by the toolkit; this card can close the **mitigation**
side only.

- [ ] The expected-base block is stated as a condition of a correct round, not a recommendation
- [ ] `Started from base` is a **mandatory** field of the workstream report, and the orchestrator's
      `git merge-base --is-ancestor` check before each pick is stated as part of the same rule
      rather than as a separate instruction elsewhere
- [ ] The measured rate is recorded as a characteristic (three rounds, 3/3 · 5/6 · 9/9), not as
      one round's anecdote
- [ ] The DoD states explicitly that the harness-side fix — returning the worktree base commit in
      the agent result — is **out of this repository's control**, and does not promise it
- [ ] `python3 -m unittest discover -s tests -t .` passes

### IMPL-7: Say what the postflight actually is for start-impl

**Source:** review row 4 · **Case ID:** `case_f8e9f3e75e592052cd528d63` · **Severity:** ⚠️ medium · **Model:** opus

`_resolve_start` (`lineage/resolver.py:415`; the review's row names `_resolve_start_impl`, which
does not exist under that spelling — carried unchanged, see the review's carrying rule) gates
`expected_head_set` against `current_refs` at `:436` **and** against the attempt's own recorded
head at `:470`. A round's integration separates those two values, so after it no request returns
`complete`. Reproduced in both directions on this repository today.

**The card recommends the goal, not the realization.** Two routes are open and the choice belongs
to whoever reads the code: (a) state in `## Required preflight and postflight` that `start-impl`'s
postflight `resolve` runs **after the attempt events and before the round integration**, where
`mode: resume` does return `complete`; or (b) add a third resolver mode that verifies a closed
attempt against a carried-forward ref set, as `impl-verify` and findings admission already do.

- [ ] One route is chosen, implemented, and the reason the other was not taken is written down
- [ ] If route (a): the window is stated in `references/lineage-v4.md` **and** `start-impl` runs its
      postflight inside it — demonstrate a `complete` result
- [ ] If route (b): the new mode is tested, and it accepts a closed attempt while still refusing a
      genuinely stale one — both demonstrated
- [ ] Until whichever is chosen lands, the skill names the checks that *do* work as the real
      postflight (`lint`, `verify-artifact` on registered bytes, `project-cases`) rather than
      leaving an agent with a step that always fails
- [ ] `python3 -m unittest discover -s tests -t .` passes; `ruff` and `mypy` clean

### IMPL-8: Reconcile the finalization order with its own collection deadline

**Source:** review row 8 · **Case ID:** `case_d98d7956c532dca83879cbeb` · **Severity:** ⚠️ medium · **Model:** opus

`### Artifact finalization order` ends `… → register those exact bytes → append the events that
resolve the artifact → lint → postflight resolve`, so two mandatory steps run **after** the bytes
are digested. Anything they surface cannot enter the `## Findings` table of the artifact that
surfaced it. `start-impl` names the deadline and then mandates the order that breaks it.
Reproduced by the v5 run: the postflight result could not reach
`artifact_v5_impl_report_20260728`.

- [ ] The contradiction is resolved in one direction and the resolution is written in **both**
      files, so neither can be read alone and mislead
- [ ] Findings from `lint` and the postflight `resolve` have a stated home — the next artifact, or
      an earlier position in the order for the flows that can move them
- [ ] The postflight is read-only, so if it can run before finalization, say so and say against
      which frontier
- [ ] `python3 -m unittest discover -s tests -t .` passes

---

## Workstream D — The root that observed nothing

**Attempt:** attempt_pc_d_proposal_root
**Hypothesis ID:** hyp_9ecdb8908851f5b9 — sha256:9ecdb8908851f5b99dc187c9223123308c305116d24cbd8673616fba7be9664c
**Root cause digest:** sha256:a7889ded0524d63d918daa06a33419fcbcf15a35901155a5ac0ad6001c3749bb

**Hypothesis:** Give a proposal-rooted graph its own bootstrap source kind, so a root that observed no code carries a warning stronger than the one carried by a root that observed some.

**Root cause:** `ROOT_BOOTSTRAP_SOURCE_KINDS` enumerates the artifact types that had looked at code, so the one root kind that looked at none cannot declare a bootstrap at all and is silently treated as complete.

**Files this workstream owns exclusively:** `lineage/schema.py`, `references/lineage-v4.md`, `tests/test_lineage_v4_bootstrap.py`.

### IMPL-4: Mark a proposal-rooted graph

**Source:** review row 6 · **Case ID:** `case_ccedc13f7ff8b2d1aff283e6` · **Severity:** 💡 low · **Model:** sonnet

Reproduced today: a graph rooted only on a `proposal` returns `lint: complete`, `warnings: []`,
`Graph.root_bootstrap` `None`, and opens `kind: capability` cases. Meanwhile a graph rooted on a
verification report — which *did* observe code — carries `ROOT_BOOTSTRAPPED_FROM_PARTIAL_SOURCE`
forever. The relation is inverted.

**Blocked by IMPL-1:** both cards work the proposal ingress and this one is only meaningful once
that path refuses a request that carries nothing.

#### What to do

1. Admit `proposal` as a bootstrap source with its **own** `source_kind`, so the warning it
   carries is stronger than partial — not "sees only one findings table" but "contains no
   observation of code at all".
2. Do **not** mark a proposal that arrives at an existing graph. The marker is about the root.
3. Update `### Partial-bootstrap ingress` in `references/lineage-v4.md` to describe the new kind.

- [ ] A graph rooted only on a `proposal` carries a marker, and its warning text is distinguishable
      from the partial-source one
- [ ] A proposal appended to an existing graph carries no marker — asserted by a test
- [ ] The resolver's `_attach_root_bootstrap_warning` surfaces the new kind on every flow
- [ ] `references/lineage-v4.md` describes it
- [ ] `python3 -m unittest discover -s tests -t .` passes; `ruff` and `mypy` clean

---

## Workstream E — The ingress clock, carried on an attempt

**Attempt:** attempt_pc_e_ingress_clock
**Hypothesis ID:** hyp_7f5be0e96be136d1 — sha256:7f5be0e96be136d1e030e44bf449af2db56de016a803b7c41639b2862bb12ec9
**Root cause digest:** sha256:ca3c58d6baa40427d9dcc052d9886189648f9e9ed8e4f9b7ef8fe6408d8a56db

**Hypothesis:** Carry the ingress clock repair on a real attempt and decide the half the movement left open — whether the pipeline should keep writing local wall-clock time labelled `Z` at all — so the guard rests on work rather than on a movement record.

**Root cause:** The repair arrived through an attemptless movement record because opening its case required the ingress it had disabled, and the convention that caused the outage — local time labelled `Z` — was never itself decided.

**Files this workstream owns exclusively:** `lineage/model.py`, `lineage/ingress.py`, `tests/test_lineage_v4_hardening.py`, `references/lineage-v4.md`.

### IMPL-5: Carry the clock repair and decide the stamping convention

**Source:** review row 9 · **Case ID:** `case_a6b0bce734baae55e9159d6b` · **Severity:** ⚠️ medium · **Model:** opus

**Read this card's premise first: the repair is already in the tree.** All four ingresses take an
optional `recorded_at`, threaded from the CLI, and two mutation-probed tests guard it
(`IngressRecordedAtEscapeTests`). It arrived through an **attemptless movement record**
(`artifact_ingress_clock_move_20260728`), and the contract says a movement never stands in for
work — closing this case on movement-delivered code would be exactly the substitution it forbids.
This is the same shape as IMPL-4 of the v5 round.

So this card has two jobs, and only the second is new code:

1. **Carry the existing behaviour on this attempt** — confirm the guard is real, extend it where
   the existing tests are thin. If nothing needs changing, say so plainly; that is the honest
   outcome, not a failure.
2. **Decide the half the movement left open.** This ledger stamps local wall-clock time labelled
   `Z`. That is what turned a correct write-time check into a two-hour outage, and nothing has
   decided whether it should continue. Options, and the card recommends the **goal** rather than
   the realization: make the pipeline write true UTC and accept that historical events stay
   inverted; or state the local-as-`Z` convention explicitly as this ledger's and make the check
   compare accordingly; or something better. Whatever is chosen, write down what a reader should
   do when they meet a head stamped in the future.

- [ ] The `recorded_at` escape is guarded by tests that fail when it is removed — mutation-probed,
      probe recorded
- [ ] The stamping convention is **decided and written down**, with the reason
- [ ] The refusal message is checked against the decision: it must let an operator act, which today
      means naming the parent and its instant
- [ ] Whatever is decided does not make this repository's own ledger invalid — the three historical
      inversions must still project, and `lint --root .` must still return `complete`
- [ ] `python3 -m unittest discover -s tests -t .` passes; `ruff` and `mypy` clean

---

## Workstream F — The path routing cannot see

**Attempt:** attempt_pc_f_proposal_routing
**Hypothesis ID:** hyp_1f7caff449b27f2f — sha256:1f7caff449b27f2f8537a502f1150eb9e7c9d4d6d11e504f137b9e6ae7303902
**Root cause digest:** sha256:881c528e74a44a43cb1437c1c5a2798a0f8dcb1c70a1c474d74f76592faef155

**Hypothesis:** Name the operator-proposal path in the one sentence routing reads, in both languages, so the fourth case-opening artifact type is reachable from chat.

**Root cause:** `impl-guide`'s `description` was written when a report was its only input, and the operator-proposal path was added to the body without ever reaching the frontmatter that routing matches against.

**Files this workstream owns exclusively:** `impl-guide/SKILL.md`.

### IMPL-9: Put the operator-proposal path in the description

**Source:** review row 5 · **Case ID:** `case_3ff383243314b9fc364b4e8e` · **Severity:** ⚠️ medium · **Model:** sonnet

Verified today: the frontmatter `description` contains none of `feature`, `proposal`,
`capability`, `funkcjon`, `operator`. `## OPERATOR PROPOSAL` exists in the body at `:34` and `:42`,
where routing cannot see it — routing reads only `description`.

**Written last, deliberately.** The description must promise what the path actually does after
workstreams A and D land, not what it did before.

#### What to do

1. State in `description` that the skill accepts an **operator feature request**, with triggers in
   both Polish and English — the review names "dodaj funkcję", "chcę żeby aplikacja robiła",
   "feature request", "nowa funkcjonalność", "zaplanuj feature".
2. Name the effect: a `proposal` document, admitted as `kind: capability` cases.
3. Keep every existing trigger — this adds a path, it does not replace one.
4. Check the `description` against what workstreams A and D actually left behind before finalizing
   the wording.

- [ ] `description` names the operator-feature-request path and its effect
- [ ] Triggers in both languages, and every pre-existing trigger still present
- [ ] The wording matches the behaviour after IMPL-1 and IMPL-4 — verified by reading them, not
      assumed
- [ ] `python3 -m unittest discover -s tests -t .` passes — check whether any test pins the
      description before editing

---

## Execution plan

### Round 1 (parallel — file sets disjoint)

- **Agent 1 — Workstream A** — IMPL-1 — `lineage/cli.py`, `lineage/ingress.py`, `tests/test_lineage_v4_validation.py` — M — opus
- **Agent 2 — Workstream B** — IMPL-2 — `references/version-display.md` — S — sonnet
- **Agent 3 — Workstream C** — IMPL-3, IMPL-6, IMPL-7, IMPL-8 — `start-impl/SKILL.md`, `references/lineage-v4.md`, `tests/test_lineage_v4_routing_contract.py` — L — opus

### Round 2 (after Round 1)

- **Agent 4 — Workstream D** — IMPL-4 — requires A (same ingress path) and C (frees `references/lineage-v4.md`) — `lineage/schema.py`, `references/lineage-v4.md`, `tests/test_lineage_v4_bootstrap.py` — M — sonnet
- **Agent 5 — Workstream E** — IMPL-5 — requires A (frees `lineage/ingress.py`) — `lineage/model.py`, `lineage/ingress.py`, `tests/test_lineage_v4_hardening.py` — M — opus

*D and E are parallel to each other: `schema.py`+`lineage-v4.md` and `model.py`+`ingress.py` are disjoint.*

### Round 3

- **Agent 6 — Workstream F** — IMPL-9 — requires A and D — `impl-guide/SKILL.md` — S — sonnet

| Round | Agents | Cards | Dependencies |
|---|---|---|---|
| 1 | 3 parallel | 6 | none |
| 2 | 2 parallel | 2 | Round 1 |
| 3 | 1 | 1 | Round 2 |

### File ownership map — no two workstreams in a round share a file

| Workstream | Owns |
|---|---|
| A | `lineage/cli.py`, `lineage/ingress.py`, `tests/test_lineage_v4_validation.py` |
| B | `references/version-display.md` |
| C | `start-impl/SKILL.md`, `references/lineage-v4.md`, `tests/test_lineage_v4_routing_contract.py` |
| D (r2) | `lineage/schema.py`, `references/lineage-v4.md`, `tests/test_lineage_v4_bootstrap.py` |
| E (r2) | `lineage/model.py`, `lineage/ingress.py`, `tests/test_lineage_v4_hardening.py` |
| F (r3) | `impl-guide/SKILL.md` |

`references/lineage-v4.md` is held by C in round 1 and by D in round 2 — that is the reason D is
in round 2 rather than beside C, and it is not negotiable within a round.
