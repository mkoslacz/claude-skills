# Implementation Guide — V5-process verification findings

- **Source:** `docs/impl-guides/v5-process-verify-art_pd_v5p_verify_20260728.md`
- **Generated:** 2026-07-29
- **Severity filter:** low (all four findings became cards)
- **Toolkit version:** 1.24.0

## Lineage
- **Project:** `project_claude_skills` / `github.com/mkoslacz/claude-skills`; initiative `N/A`
- **Planning run / guide artifact:** `run_v5p_findings_plan_20260729` / `art_v5p_findings_plan_20260729`
- **Based on:** source artifact `art_pd_v5p_verify_20260728` at `sha256:0eb2bf31004d4f7390fc020bdf87fd9fa4d6d035cd24f3842cc76187bb90ca2a`, producing run `run_pd_v5p_verify_20260728`, at exact `ref_set` `repo_claude_skills` / `toolkit` → `sha256:b68e01fb82d5d5c0424551bda5ad9a3d9b06e99d6e90a9b3d7faa917884a954e`; that ref is carried forward into `current_refs` `sha256:60c004f5…` through the proposal ingress's `observed` head move. Not a merged review — one raw source receipt only.
- **Cases:** `case_37e0b5cce794ca5901964b22`, `case_2b2500b718c6d3c90f70ab52`, `case_7c7c1489131de208f998f70c`, `case_c25f6650f2b5f0a740705e2a` — admitted 2026-07-29 through `ingest-findings` against that artifact; each card below names exactly one; each workstream's attempt scope is the union of its cards' cases.
- **Authority:** this immutable plan is not an attempt, integration, verification, merge, deployment, or live proof.

## Semantic retrieval
- **Semantic summary:** Plans the four process defects the 2026-07-28 verification round observed while executing itself — a release whose fourth step nothing checks, an implementation report whose file list comes from card scope rather than the diff, a ledger frozen for two hours by a hand-written local timestamp relabelled `Z`, and DoD bullets whose deliverable is a record and which therefore close by omission.
- **Delivery state:** planned — this guide is not implementation, verification, merge, or deployment evidence.
- **Source provenance:** `docs/impl-guides/v5-process-verify-art_pd_v5p_verify_20260728.md` at content digest `sha256:0eb2bf31…`, ref set `sha256:b68e01fb…`, committed at `5fc13e2`
- **Retrieval terms:** untagged release step; Files-changed derived from diff; recorded_at ahead of host clock; report-the-result DoD marker; ownership collision reaching the report

---

## New Patterns This Guide Introduces

| Pattern | Created by | Location | Used by |
|---------|-----------|----------|---------|
| A DoD marker whose deliverable is a *record*, closed only by pasted output | IMPL-4 | `impl-guide/SKILL.md`, `start-impl/SKILL.md` | IMPL-4 |

**Note:** IMPL-4's marker sits beside the `**(orchestrator-only)**` /
`**(orchestrator-confirms)**` pair the 2026-07-28 round added, and must reuse
that mechanism's shape rather than inventing a parallel one.

---

## Workstream A — What a report says the run did

**Attempt:** attempt_v5pf_a_report_mechanics
**Hypothesis ID:** hyp_9e858b020b1f480b — sha256:9e858b020b1f480b8ec9d1bdc93b59c5d0ef4ace65a54bbf991f9406d1571ab0
**Root cause digest:** sha256:892074119230b17b394d254bd4d82aee8394f02b722720c1005727cc9852a7ea

**Hypothesis:** Derive the implementation report's file list from the diff and mark a DoD bullet whose deliverable is a record, so neither a sanctioned out-of-ownership edit nor a required report can close by omission.

**Root cause:** Both the Files-changed column and the report-the-result bullet are produced from what a card said rather than from what the run did, and nothing compares either against the run's own evidence.

**Files this workstream owns exclusively:** `start-impl/SKILL.md`,
`impl-guide/SKILL.md`, `tests/test_lineage_v4_routing_contract.py`.

### IMPL-1: Derive the report's file list from the diff, not from card scope

**Source:** `docs/impl-guides/v5-process-verify-art_pd_v5p_verify_20260728.md`#2
**Case ID:** `case_2b2500b718c6d3c90f70ab52`
**Source artifact:** `art_pd_v5p_verify_20260728` at `sha256:b68e01fb…`
**Severity/Priority:** ⚠️ medium
**Workstream:** A — What a report says the run did
**Model:** sonnet

#### Context

The 2026-07-28 round's implementation report lists, per card, the files that card
changed — taken from the card's stated scope. Two files the round really changed
appear nowhere: `lineage/legacy_bootstrap.py`, edited by v5-process IMPL-2 in
`9fb4618` under the ownership-collision rule that same round added, and
`merge-reviews/SKILL.md`, edited at the round-3 merge in `17eb61a`.

This is not cosmetic. `impl-verify/SKILL.md` §3e scopes coverage and mutation
**from that column** — so a verifier following the documented route would have
scoped away `lineage/legacy_bootstrap.py`, the lowest-covered module the round
touched (73.1%). The collision rule requires the *workstream report* to carry an
`Ownership collision:` line; nothing requires it to reach the implementation
report, which is the artifact the graph holds.

#### What to do

1. Have `/start-impl`'s report step derive the file list from
   `git diff {base}..{result} --name-only` rather than from each card's stated
   scope. The base and result refs are already on the report's own
   `**Base / expected / result refs:**` line.
2. Keep the per-card attribution — the column is useful — but reconcile it: a
   file in the diff that no card claims is exactly the signal this card exists to
   surface, so it must appear, attributed to the round rather than dropped.
3. Require every `Ownership collision:` line from a workstream report to reach
   the implementation report's `## Deviations from plan`, so the sanctioned edit
   is visible in the artifact the graph binds.

#### Scope

- Files: `start-impl/SKILL.md` (the report step and the merge protocol)
- New files: none
- Dependencies: none

#### Definition of Done

- [ ] The report's file list is specified as derived from the diff between the
      round's own recorded refs, not from card scope
- [ ] A file changed by the round but claimed by no card appears in the report,
      and the rule says under what heading
- [ ] Every reported `Ownership collision:` is required to reach the
      implementation report, and the rule says where
- [ ] An exact-string test pins both halves, scoped between anchors and
      mutation-checked
- [ ] `python3 -m unittest discover -s tests -t .` passes

#### Edge cases

- A round whose base is a worktree digest rather than a commit — the diff form
  needs a git range, so say what happens when one side is content-addressed
- Documentation files the round wrote *after* the snapshot (the report itself,
  the receipts) are inside `docs/impl-guides`, which is snapshot-excluded but not
  diff-excluded; decide whether they belong in the column
- `.review-lineage/` churn will dominate a naive diff — exclude it explicitly

#### Test scenarios

- **Unit:** the pinned sentences are present and scoped between anchors
- **Unit (mutation):** delete the derive-from-diff sentence → the test fails

#### Dependencies

- Blocked by: none
- Blocks: nothing

---

### IMPL-2: Mark a DoD bullet whose deliverable is a record

**Source:** `docs/impl-guides/v5-process-verify-art_pd_v5p_verify_20260728.md`#4
**Case ID:** `case_c25f6650f2b5f0a740705e2a`
**Source artifact:** `art_pd_v5p_verify_20260728` at `sha256:b68e01fb…`
**Severity/Priority:** 💡 low
**Workstream:** A — What a report says the run did
**Model:** sonnet

#### Context

Two DoD bullets in the 2026-07-28 round required a *result to be reported* —
v5-verify IMPL-2's "the file is scanned for other inlined figures of the same
kind and the result reported, including the negative", and pc-process IMPL-5's
"both forms are demonstrated in the implementation report — clean without a path,
noisy with one". Both conclusions turned out correct when verification
re-established them, and neither result reached any registered artifact. The
commit bodies asserted the conclusions without the scan or the output.

A bullet like this has no guard. A bullet that asks for a *change* is checked by
the change existing; a bullet that asks for a *record* is checked by nothing, so
it is the bullet most likely to be skipped — which is the reporting half of the
pattern this repository already records as "a fix that names its sites will be
incomplete".

#### What to do

1. Give `/impl-guide` a marker for a DoD item whose deliverable is a record —
   a scan result, a measurement, a reproduction, a negative. Reuse the shape of
   `**(orchestrator-only)**` / `**(orchestrator-confirms)**` rather than inventing
   a second marker vocabulary; that pair is defined at
   `## IMPLEMENTATION CARD FORMAT` and read by `/start-impl`.
2. Have `/start-impl` refuse to close a marked bullet without pasted output —
   the same way it now collects orchestrator-owned items at a named step.
3. Say what "pasted output" means when the deliverable is a negative: a scan that
   found nothing still has output, and "I checked and found none" is the claim
   this card exists to stop being sufficient.

#### Scope

- Files: `impl-guide/SKILL.md` (card format and DoD guidance), `start-impl/SKILL.md`
  (the workstream report and the merge collection step)
- New files: none
- Dependencies: none

#### Definition of Done

- [ ] The card format carries the marker, with its criterion stated — the
      deliverable is a record, not a change
- [ ] `/start-impl` requires pasted output to close a marked item, at a named step
- [ ] The negative case is covered explicitly
- [ ] The marker `impl-guide` writes is the marker `start-impl` reads — pinned in
      both directions, the way the orchestrator-owned pair is
- [ ] The pins are scoped between anchors and assert the cross-reference is
      **absent** from the scoped region, so a pointer cannot satisfy them
- [ ] `python3 -m unittest discover -s tests -t .` passes

#### Edge cases

- A bullet that asks for both a change and a record — the marker must not force
  it into one or the other
- Output that is enormous (a full test log): the retention rule the baseline
  capture uses already answers this; reuse it rather than capping bytes
- This must not turn every DoD bullet into a marked one; the criterion is that
  **the deliverable itself is the record**

#### Test scenarios

- **Unit:** the marker is present in both skills and scoped between anchors
- **Unit:** the restating cross-reference is not inside the scoped region
- **Unit (mutation):** remove the marker from `impl-guide` → the paired test fails

#### Dependencies

- Blocked by: none
- Blocks: nothing

---

## Workstream B — A timestamp nobody checks against the writer's own clock

**Attempt:** attempt_v5pf_b_ledger_clock
**Hypothesis ID:** hyp_e73982392350b366 — sha256:e73982392350b366460ca4d67a8dd50bc5e1111a0718901864254f64b76e225a
**Root cause digest:** sha256:f27a295efe228cc85923c8b3e8bec2ec7622396eb31b60ef9d4b0f060aecd83a

**Hypothesis:** Refuse a `recorded_at` that is ahead of the writing host's own UTC clock at the moment of the append, so a hand-authored local timestamp relabelled `Z` is caught where it is written instead of freezing every later ingress.

**Root cause:** `recorded_at` may be supplied by hand and is validated only against its parents, never against the writer's own clock, so local wall-clock time labelled `Z` is accepted and becomes the frontier every later event must not precede.

**Files this workstream owns exclusively:** `lineage/model.py`,
`tests/test_lineage_v4_hardening.py`.

### IMPL-3: Catch a future-stamped `recorded_at` where it is written

**Source:** `docs/impl-guides/v5-process-verify-art_pd_v5p_verify_20260728.md`#3
**Case ID:** `case_7c7c1489131de208f998f70c`
**Source artifact:** `art_pd_v5p_verify_20260728` at `sha256:b68e01fb…`
**Severity/Priority:** ⚠️ medium
**Workstream:** B — A timestamp nobody checks against the writer's own clock
**Model:** opus

#### Context

Every event the 2026-07-28 process-debt round appended carries local CEST
wall-clock relabelled `Z`. The head `evt_pd_impl_artifact` reads
`2026-07-28T22:55:10Z`; true UTC at verification time was `2026-07-28T20:59:20Z`
— a skew of exactly the local offset. `_require_recorded_at_not_before_parents`
then refuses any writer using `utc_now()` with `RECORDED_AT_PRECEDES_PARENT`
until real time catches up, which for that head was about two hours. The
verification of the same round had to restate the parent's stamp to append at
all, and the follow-up work a day later only succeeded because the clock had
overtaken the skew.

The contract already documents the failure and its recovery
(`## Event envelope`). What nothing does is *prevent* it: `utc_now()` has always
produced a correct instant, so every skewed stamp on this ledger came from a
hand-authored event document, and the writer accepted it without ever comparing
it to its own clock.

#### What to do

1. Compare a caller-supplied `recorded_at` against the writing host's own UTC
   clock at append time, and refuse one that is meaningfully ahead of it.
2. Choose the tolerance and argue it. Zero is wrong — clocks differ and a
   legitimate offset-carrying stamp must pass — and an hour is wide enough to
   admit the defect this card is about. State the number and the reasoning where
   the refusal lives, not in this card.
3. Keep the escape hatch that exists for a good reason: an ingress may still
   carry an explicit `recorded_at` (`case_a6b0bce734baae55e9159d6b`,
   `verified_resolved`), and this check must refuse a *future* stamp without
   refusing a *past* one.
4. Say what a caller should do instead — the correct form is either omitting the
   field or carrying the real offset (`2026-07-28T22:55:10+02:00`), which the
   envelope already admits and compares correctly.

#### Scope

- Files: `lineage/model.py` (`utc_now`, `_require_recorded_at_not_before_parents`
  and the append path)
- New files: none
- Dependencies: none

#### Definition of Done

- [ ] A `recorded_at` ahead of the host's own UTC clock beyond the chosen
      tolerance is refused at append time, with a reason naming both values
- [ ] The tolerance is stated with its argument where the refusal lives
- [ ] A stamp carrying a real non-`Z` offset is still accepted, and a past stamp
      is still accepted — both asserted
- [ ] The existing ingress `recorded_at` escape still works for all four
      ingresses — the guard added by v5-process IMPL-10 must stay green
- [ ] The 384 events already on this ledger are untouched; the check is
      write-time only, and one line says why it cannot be retroactive
- [ ] An exact-string test pins the contract sentence, scoped and mutation-checked
- [ ] `python3 -m unittest discover -s tests -t .` passes; `ruff` and `mypy` clean

#### Edge cases

- A host whose clock is genuinely wrong will now be refused rather than silently
  poisoning the ledger — that is the intent; make the reason say so
- The recovery route in `## Event envelope` (restate the parent's stamp) must
  still work, and it produces a stamp that is *not* ahead of the host clock, so
  it should pass unchanged — verify that rather than assuming it
- `recorded_at` equal to the host clock to the second is the normal case; the
  comparison must not be strict-greater in a way that fails on equality

#### Test scenarios

- **Unit:** a stamp two hours ahead is refused, naming the supplied and host values
- **Unit:** the same instant expressed as `+02:00` is accepted
- **Unit:** a stamp in the past is accepted
- **Unit:** the parent-restatement recovery still appends
- **Integration:** the four ingresses still accept an explicit `recorded_at`

#### Dependencies

- Blocked by: none
- Blocks: nothing

---

## Workstream C — The release step nothing checks

**Attempt:** attempt_v5pf_c_release_tag
**Hypothesis ID:** hyp_27053e415755d109 — sha256:27053e415755d1092a271524b318fb5aec0de9050d258f5873f826f62589df5f
**Root cause digest:** sha256:3fd35dc9a1c0761a9ca10eebe599880f7cbe4c356d6529fc7a2637932efef0f9

**Hypothesis:** Gate the tag against `version.txt` the way the byte cap is gated, so the one step of the release procedure that nothing checks cannot be skipped silently.

**Root cause:** The release procedure has four steps and only three of them are checked by anything, so the annotated tag is the step that is skipped without any signal.

**Files this workstream owns exclusively:** `CLAUDE.md`,
`tests/test_claude_md_enumerations.py`.

### IMPL-4: Gate the release tag against `version.txt`

**Source:** `docs/impl-guides/v5-process-verify-art_pd_v5p_verify_20260728.md`#1
**Case ID:** `case_37e0b5cce794ca5901964b22`
**Source artifact:** `art_pd_v5p_verify_20260728` at `sha256:b68e01fb…`
**Severity/Priority:** ⚠️ medium
**Workstream:** C — The release step nothing checks
**Model:** sonnet

#### Context

The 2026-07-28 round released 1.24.0: `version.txt` says `1.24.0`, `CHANGELOG.md`
carries a `## [1.24.0] - 2026-07-28` entry, and no annotated tag was created —
`git tag --list 'v*' --sort=-version:refname | head -1` still returns `v1.23.0`.
`CLAUDE.md`'s own release procedure states these two must be equal and that an
untagged release makes `session-wrap-up`'s manifest comparison silently degrade
to "first release candidate".

Steps 1–3 of that procedure all have something that notices: the version bump is
visible, the changelog entry is visible, the gates run. Step 4 has nothing, and
it is the step that was skipped.

**Read this card's premise before changing anything.** The tag may have been
created since; check the repository rather than trusting this paragraph, and if
it exists, the card's weight moves entirely to the gate.

#### What to do

1. Add a check that `git tag --list 'v*' --sort=-version:refname | head -1`
   equals `version.txt`, alongside the existing `CLAUDE.md` byte-cap check —
   `tests/test_claude_md_enumerations.py` is where that class of self-check lives
   and its docstring explains why it is scoped to this repository.
2. Decide what the check does in a checkout with no tags at all — a fresh clone
   with `--depth 1` or a worktree has none, and a test that fails there is worse
   than the defect. Skipping is legitimate; state the condition.
3. Create the missing `v1.24.0` tag on the commit whose `version.txt` holds
   `1.24.0` if it is still missing. `CLAUDE.md` states the mapping is recoverable
   with `git log --format='%h %s' -- version.txt`; use that rather than guessing,
   and the tag must be annotated — a lightweight tag is explicitly not acceptable
   there.

#### Scope

- Files: `tests/test_claude_md_enumerations.py`, `CLAUDE.md` (only if the
  procedure's wording needs to name the gate)
- New files: none
- Dependencies: none

#### Definition of Done

- [ ] A version in `version.txt` with no matching annotated tag fails a gate,
      with a message naming both values
- [ ] The no-tags-at-all case is handled deliberately and the condition is stated
- [ ] **(orchestrator-only)** The `v1.24.0` annotated tag exists on the commit
      whose `version.txt` holds `1.24.0` — an agent's worktree has no authority to
      create a tag in the main repository, and the sweep at run start deletes
      `impl-save/*` tags, so this belongs to the merge step
- [ ] A lightweight tag does not satisfy the gate — asserted, since that is the
      failure `CLAUDE.md` calls out by name
- [ ] `python3 -m unittest discover -s tests -t .` passes

#### Edge cases

- The six deliberately untagged changelog-only versions must not fail this gate —
  the check compares the *newest* tag against `version.txt`, not every changelog
  entry against a tag
- A release commit that has not been tagged *yet*, mid-round: decide whether the
  gate belongs in the suite or only in the release checklist, and say why

#### Test scenarios

- **Unit:** `version.txt` and the newest annotated tag agree on this repository
- **Unit:** a fixture where they disagree fails with both values named
- **Unit:** a repository with no `v*` tags is handled by the stated condition

#### Dependencies

- Blocked by: none
- Blocks: nothing

---

## Execution plan

### Round 1 (parallel)

- **Agent 1 — Workstream A: What a report says the run did** — IMPL-1, IMPL-2 — files: `start-impl/SKILL.md`, `impl-guide/SKILL.md`, `tests/test_lineage_v4_routing_contract.py` — complexity: M — model: sonnet
- **Agent 2 — Workstream B: A timestamp nobody checks against the writer's own clock** — IMPL-3 — files: `lineage/model.py`, `tests/test_lineage_v4_hardening.py` — complexity: L — model: opus
- **Agent 3 — Workstream C: The release step nothing checks** — IMPL-4 — files: `CLAUDE.md`, `tests/test_claude_md_enumerations.py` — complexity: S — model: sonnet

### Round 2 (sequential) — Integration

- Full suite, `ruff`, `mypy`, coverage against `fail_under=73`, `./install.sh`, and
  `python3 references/lineage-v4.py lint --root .`. Workstream C's
  orchestrator-only tag creation happens here, on the main tree.

| Round | Agents | Cards | Complexity | Model | Dependencies |
|-------|--------|-------|------------|-------|--------------|
| 1     | 3 parallel | 4 | M | opus, sonnet | none |
| 2     | 1 sequential | integration | M | opus | Round 1 |

### File ownership map — no two round-1 workstreams share a file

| Workstream | Owns |
|---|---|
| A | `start-impl/SKILL.md`, `impl-guide/SKILL.md`, `tests/test_lineage_v4_routing_contract.py` |
| B | `lineage/model.py`, `tests/test_lineage_v4_hardening.py` |
| C | `CLAUDE.md`, `tests/test_claude_md_enumerations.py` |

**Two cross-guide collisions, both forced by the one-source-per-guide rule.**
Workstream A edits `start-impl/SKILL.md` and `impl-guide/SKILL.md`; so does
`art_fg_plan_20260729`'s workstream B, and so does
`art_pcp_findings_plan_20260729`'s workstream A. Workstream B edits
`lineage/model.py`. Run the three rounds sequentially rather than concurrently.

---

## Handoff — observations this planning run made about the pipeline

Three of this round's observations are recorded once, in
`art_fg_plan_20260729`'s handoff table, because all three planning runs of
2026-07-29 made them and a reworded row would open a second case beside the
first. The row below was observed **after** that guide's bytes were finalized, so
it is carried here instead — the next artifact this loop produced with a table to
carry it, which is what `### Artifact finalization order` prescribes.

| Type | Severity | Location | Problem | Recommendation |
|---|---|---|---|---|
| Contract defect | ⚠️ medium | `lineage/projection_handlers.py` `_apply_artifact`; `lineage/resolver.py` `_resolve_guide`; `impl-guide/SKILL.md` | The resolver and the projection disagree about which ref a guide may be registered at. `_resolve_guide` gates `source_ref_set` through `_carried_forward_ref_gate`, so a report whose ref the head chain merely carries forward is a legal planning source — that relaxation is deliberate and documented under `### Partial-bootstrap ingress`. `_apply_artifact` then requires the guide's own `ref_set` to be **equal** to every source artifact's, so the guide must be registered at the source's older ref rather than at the tree it was written on. Nothing states this: the skill's finalization order says to register the finalized bytes on the frontier the run left, and says nothing about which ref set they carry. Measured this run: a planning run appended at the current head produced `GUIDE_SOURCE_REF_MISMATCH` at registration, and because events are immutable the correction cost a second run ID and left the first orphaned on the ledger — `run_v5p_findings_plan_20260729`, referenced by no artifact. | State in `impl-guide/SKILL.md` that a guide and its planning run carry the **source artifact's** ref set, not the current head, and say why the two gates differ. Alternatively relax `_apply_artifact` to the same carry-forward test the resolver uses — but only with the reason recorded, since equality there may be carrying a second rule the way `_apply_integration`'s did. |
