# Implementation Guide — Open threads collected into one document

- **Source:** `docs/impl-guides/open-threads-sweep-art_open_threads_proposal_20260729.md`
- **Generated:** 2026-07-29
- **Severity filter:** n/a — a proposal has no severity model; all six items became cards
- **Toolkit version:** 1.25.0

## Lineage
- **Project:** `project_claude_skills` / `github.com/mkoslacz/claude-skills`; initiative `N/A`
- **Planning run / guide artifact:** `run_open_threads_plan_20260729` / `art_open_threads_plan_20260729`
- **Based on:** source artifact `art_open_threads_proposal_20260729` at `sha256:a9c627fee62ee3b1eae26fb16b9f6d8d2eb6bdfb54f6a88edcf3255886451e0c`, producing run `run_open_threads_proposal_20260729`, at exact `ref_set` `repo_claude_skills` / `toolkit` → `sha256:0c5c7b8714863b64dd565c25377682c2feb43b8f517ddcd81dadfbf7defef62f`; graph frontier at planning time `evt_4e5b1184471f243ef2740e07`. Not a merged review — one operator proposal, no audit.
- **Cases:** `case_49b1e892a5590b7057f32fd7`, `case_66f363d3b6cd91f12a2b70bf`, `case_1ca9c81135ca27b885234ac4`, `case_1287d70667cddcffeb4ddd9b`, `case_5bdb1270c92bc831df74fea7`, `case_efa45f7cb354ebb03dd332cb` — all `kind: capability`; each card below names exactly one; each workstream's attempt scope is the union of its cards' cases.
- **Authority:** this immutable plan is not an attempt, integration, verification, merge, deployment, or live proof.

## Semantic retrieval
- **Semantic summary:** Plans an eighteenth skill that answers the one question the toolkit cannot — what is still open, across every source artifact and every repository — by reading the graph's own census, admitting the 87 finding rows that 13 registered artifacts hold without cases, measuring each against the current tree before it becomes a card, and writing one dated sweep that is deliberately not a graph artifact because it observes no code and spans two graphs.
- **Delivery state:** planned — this guide is not implementation, verification, merge, or deployment evidence.
- **Source provenance:** `docs/impl-guides/open-threads-sweep-art_open_threads_proposal_20260729.md` at ref set `sha256:0c5c7b87…` (content-addressed worktree digest at commit `6ed55f8`)
- **Retrieval terms:** open threads across repositories; unadmitted findings with an expiry date; producer literal reproduced not guessed; one guide per source artifact; a sweep that is not a graph artifact; columns_unreadable resolved by counting

---

## New Patterns This Guide Introduces

| Pattern | Created by | Location | Used by |
|---------|-----------|----------|---------|
| A pipeline document that is deliberately **not** a graph artifact | IMPL-1 | `open-threads/SKILL.md`, `docs/audits/open-threads-{date}.md` | IMPL-1, IMPL-3, IMPL-4 |
| Producer-literal resolution ladder, contract-level | IMPL-2 | `references/lineage-v4.md` | IMPL-2, and every skill that admits |
| Per-row triage state (`live` / `absent` / `foreign` / `unmeasurable`) recorded with the measurement that decided it | IMPL-3 | `open-threads/SKILL.md` | IMPL-3, IMPL-4 |
| `unreadable_findings_artifacts` on every `lint` result | IMPL-5 | `lineage/linter.py` | IMPL-1, IMPL-5 |

**Note:** IMPL-1 creates the skill body every other card writes into, so it runs first inside workstream A. IMPL-5 is independent of A. IMPL-6 needs the skill directory to exist, so it follows A.

---

## Workstream A — Nothing collects the open threads

**Attempt:** attempt_ot_a_sweep_skill
**Hypothesis ID:** hyp_a548daeaafb95ee5 — sha256:a548daeaafb95ee5e2cfe7c55249369da5a3abe0874ec5f7ac6f864d49b971cd
**Approach digest:** sha256:441a3cc1f5a34e897dd4e1681e724b598fcf4c62fa49726124f3088b019183b9

**Hypothesis:** A single procedural skill that reads the graph's own census, admits what is mechanically admissible, and measures every admitted row against the current tree before routing it turns a backlog nobody can see into a document work continues from.

**Approach:** Write one procedural skill that reads `lint` and `project-cases` for every named root, admits the mechanically admissible rows through `ingest-findings --artifact-file`, measures each admitted row against the current tree, and writes one dated sweep document that is not a graph artifact.

> These are capability cases, so the attempt names `approach_digest`, not
> `root_cause_digest` (`_apply_attempt_started` refuses the wrong one by name).
> The digest input is `sha256({"approach": <the Approach sentence>})`, following
> `art_fg_plan_20260729`, **which invented that convention** — the contract fixes
> three digest inputs and this is not one of them. This run follows the
> precedent rather than minting a third convention, and carries the gap as a
> finding instead of fixing it unplanned.

### IMPL-1: The `open-threads` skill and its sweep document

**Source:** `art_open_threads_proposal_20260729`#item 1
**Case ID:** `case_49b1e892a5590b7057f32fd7`
**Source artifact:** `art_open_threads_proposal_20260729` at `sha256:a9c627fe…`
**Severity/Priority:** n/a — capability
**Workstream:** A — Nothing collects the open threads
**Model:** opus

#### Context
`project-cases` answers one case; `lint` answers graph consistency. Neither answers
"what is still open, everywhere". Measured on the two graphs the operator named:
34 open cases, 22 of them with no attempt, 10 attempts `implemented`/`unverified`,
87 finding rows in 13 registered artifacts that have no case at all, and 6
findings tables whose reading the canonical parser cannot repeat.

The product cannot be one impl-guide. `_resolve_guide` requires, for a source
other than `merged_review`, that **every** planned case carry an observation with
`artifact_id` equal to the source artifact and a ref set equal to
`source_ref_set`; otherwise `MISSING_REF:source_observation:{case_id}` — and it
returns that only after the whole document has been written. Thirteen artifacts
are thirteen guides.

#### What to do
1. Create `open-threads/SKILL.md` with `name` + `description` frontmatter whose
   trigger phrases cover both languages the operator works in.
2. Create the `open-threads/references -> ../references` symlink.
3. Define the procedure: resolve roots → per-root `lint` preflight → census →
   expiry check → producer resolution → admission → triage → routing → write the
   sweep.
4. Define the sweep document format and save it to
   `docs/audits/open-threads-{YYYYMMDD}.md`, re-derived per run, never edited.
5. State the boundaries as refusals, not as advice: closes nothing, edits no
   registered artifact, paraphrases no row, resolves authority by ID/digest/ref
   set and never by filename or `latest`, never guesses `producer`.
6. Cite `references/lineage-v4.md`, `references/untrusted-content.md` at the
   first foreign read, and `references/version-display.md` with this skill's own
   **Display target:** clause.

#### Scope
- Files: `open-threads/SKILL.md`, `open-threads/references` (symlink)
- New files: both of the above
- Dependencies: none

#### Definition of Done
- [ ] `open-threads/SKILL.md` exists with valid frontmatter and PL + EN triggers
- [ ] `open-threads/references` resolves to the top-level `references/`
- [ ] `wc -c open-threads/SKILL.md` is inside the procedural band 10,000–35,000 B
      and under the 88,000 B cap **(record-required)**
- [ ] The skill states, as its own refusals, all five boundaries the operator set
- [ ] The sweep document is stated to be **not** a graph artifact, with the reason
- [ ] `./install.sh` creates the symlink for both clients
- [ ] Existing tests pass; `tests/test_shared_reference_integrity.py` covers the
      new skill without being edited to name it

#### Edge cases
- A root with no `.review-lineage/v4/` — reported as "no graph", never skipped.
- A root whose `lint` is `ambiguous`/`unavailable`/`invalid` — that root is BLOCKED
  with its exact reason and contributes no admission; other roots continue.

#### Test scenarios
- **Unit:** the symlink test resolves 18 skills, not 17, without a literal.
- **Integration:** `./install.sh` then `ls -l ~/.claude/skills/open-threads`.

#### Dependencies
- Blocked by: none
- Blocks: IMPL-2, IMPL-3, IMPL-4, IMPL-6

### IMPL-2: Admission performed by the skill, with the producer reproduced

**Source:** `art_open_threads_proposal_20260729`#item 2
**Case ID:** `case_66f363d3b6cd91f12a2b70bf`
**Source artifact:** `art_open_threads_proposal_20260729` at `sha256:a9c627fe…`
**Severity/Priority:** n/a — capability
**Workstream:** A — Nothing collects the open threads
**Model:** opus

#### Context
The `producer` literal decides the case fingerprint and is not written into the
`findings_observed` payload, so it cannot be read back off the graph. A wrong
literal opens a different case and nothing signals it. `### Partial-bootstrap
ingress` fixes two of the three literals this repository actually uses; `review`
→ `extended-code-review` is in no table and was recovered by measurement.

Admission is the one step here that is purely mechanical: `--artifact-file` reads
the registered bytes with the same parser `lint` uses, so nothing is transcribed
and nothing is judged. That is why it may be automatic while triage may not.

#### What to do
1. In `open-threads/SKILL.md`, specify the four-rung producer-resolution ladder:
   the contract table, then the document's own `**Producer:**` line, then
   reproduction against a registered fingerprint, then **halt** — never a guess.
2. Specify the admission loop: oldest artifact first, `expected_graph_heads`
   re-read before each call, `--artifact-file` always, the `findings` key never.
3. Add the ladder and the reproduction snippet to `references/lineage-v4.md` as a
   subsection of the ingress contract, so every admitting skill has it.
4. Add the expiry rule to the same file: an artifact's rows are admissible only
   while its ref set is current or carried forward, and the first `revert`,
   `rollback` or `override` in the head-move chain ends that permanently.
5. Add the one-guide-per-source-artifact constraint to the same file, stated as
   the resolver's own gate with its error code.

#### Scope
- Files: `open-threads/SKILL.md`, `references/lineage-v4.md`
- New files: none
- Dependencies: none

#### Definition of Done
- [ ] The ladder is in `SKILL.md` and its last rung is a halt, not a default
- [ ] `references/lineage-v4.md` states the three facts, each with the symbol or
      error code that enforces it, and none of them re-lists a closed vocabulary
- [ ] The reproduction is demonstrated once against a registered fingerprint on
      this repository's own graph, with the command and its output **(record-required)**
- [ ] Existing tests pass

#### Edge cases
- An artifact with zero admitted rows cannot self-reproduce; the ladder falls to
  the nearest same-type artifact on the same graph, and halts if there is none.
- A findings table the parser cannot read is never admitted — it goes to IMPL-5's
  bucket instead.

#### Test scenarios
- **Unit:** n/a — this card is contract text plus a measured reproduction.
- **Integration:** the reproduction command re-run from a clean shell.

#### Dependencies
- Blocked by: IMPL-1
- Blocks: IMPL-3

### IMPL-3: Live threads separated from fixed ones by measurement

**Source:** `art_open_threads_proposal_20260729`#item 3
**Case ID:** `case_1ca9c81135ca27b885234ac4`
**Source artifact:** `art_open_threads_proposal_20260729` at `sha256:a9c627fe…`
**Severity/Priority:** n/a — capability
**Workstream:** A — Nothing collects the open threads
**Model:** opus

#### Context
`ingest-findings` opens every row as `open`, including rows describing a defect
gone four rounds ago. Without a measuring step between admission and planning the
sweep produces a task list that is mostly stale — and worse than no list, because
it is trusted.

#### What to do
1. Specify the triage step as **mandatory between admission and routing**, with
   four states: `live`, `absent`, `foreign`, `unmeasurable`.
2. Require the measurement that decided each state to be recorded beside the row
   — the command, grep or read — and forbid deciding by the row's age or by
   re-reading the finding's own wording.
3. Specify that an `absent` row still becomes a card, batched one per source
   artifact: confirm absence at the current head, cite the measurement, add the
   guard where none exists. Dropping it silently leaves an eternally open case,
   which is the defect this skill exists to cure.
4. Specify `unmeasurable` as an open question in the sweep, never silently folded
   into `live` or `absent`.

#### Scope
- Files: `open-threads/SKILL.md`
- New files: none
- Dependencies: none

#### Definition of Done
- [ ] Four triage states defined, each with what evidence establishes it
- [ ] "Never by age, never by re-reading the row" stated as a refusal
- [ ] The `absent` route produces a card rather than a prose note, with the
      reason stated
- [ ] Existing tests pass

#### Edge cases
- A row whose `Location` no longer exists — that is evidence of `absent` only if
  the defect moved with the file; otherwise `unmeasurable`.

#### Test scenarios
- **Unit:** n/a — procedure text.
- **Integration:** the demonstration run classifies real rows on both graphs.

#### Dependencies
- Blocked by: IMPL-2
- Blocks: IMPL-4

### IMPL-4: A finding's repository named, and the route to a case there

**Source:** `art_open_threads_proposal_20260729`#item 4
**Case ID:** `case_1287d70667cddcffeb4ddd9b`
**Source artifact:** `art_open_threads_proposal_20260729` at `sha256:a9c627fe…`
**Severity/Priority:** n/a — capability
**Workstream:** A — Nothing collects the open threads
**Model:** opus

#### Context
Four of the six findings in `impl-report-v4-07-08` name files of this toolkit,
not of `discinventoryz`. No `/impl-verify` in `discinventoryz` can close them.
The precedent for the fix already exists and was executed in this repository:
`art_pipeline_contract_20260728` is a scoped review of **this** repo that carried
rows first observed in `discinventoryz`, independently re-verifying each one
before writing it into its own findings table.

#### What to do
1. Specify the `foreign` classification: `Location` resolves outside the root that
   observed it. Name the target repository.
2. Specify the only legal route to a case in the target repository — a scoped
   review **of that repository** that independently re-verifies each row and
   carries it as its own findings row — and state that the sweep does not perform
   it and cannot.
3. Specify the carry brief the sweep emits: the exact rows, verbatim, with source
   artifact ID, digest and producer key.
4. Specify the parking of the case in the observing repository: propose
   `case_outcome_recorded` with `deferred`, its required `reason` and
   `review_after`, and **require operator confirmation** before appending. State
   why this one step is confirmed while admission is not.

#### Scope
- Files: `open-threads/SKILL.md`
- New files: none
- Dependencies: none

#### Definition of Done
- [ ] `foreign` defined by location resolution, not by guesswork
- [ ] The scoped-review route is named as the only one, with the precedent cited
      by artifact ID
- [ ] `deferred` is stated as **not** closure, and gated on operator confirmation
- [ ] Existing tests pass

#### Edge cases
- A row naming a file that exists in both repositories — resolve against the
  repository the observing artifact's ref set names, then re-check by content.

#### Test scenarios
- **Unit:** n/a — procedure text.
- **Integration:** the demonstration run classifies the four known foreign rows.

#### Dependencies
- Blocked by: IMPL-3
- Blocks: nothing

---

## Workstream B — `columns_unreadable` is a count nobody can act on

**Attempt:** attempt_ot_b_name_unreadable
**Hypothesis ID:** hyp_ef5ad57e24667f70 — sha256:ef5ad57e24667f70d5606477cb95c3597fb579db250aeb297b044277358a1cfa
**Approach digest:** sha256:75ce84dc8ae2fa4dba4987f9e6049b1b35c7beb690afe66d4709c2849ef51a17

**Hypothesis:** Reporting the artifact IDs behind the `columns_unreadable` census, symmetrically with `unadmitted_findings_rows`, lets any reader resolve a table the parser cannot repeat instead of re-deriving the set by hand.

**Approach:** Return the artifact IDs behind `columns_unreadable` from the same walk that already produces the census, beside `unadmitted_findings_rows`, and pin the field with an absence test over every artifact that could hold one.

### IMPL-5: `lint` names the artifacts whose findings table it could not read

**Source:** `art_open_threads_proposal_20260729`#item 5
**Case ID:** `case_5bdb1270c92bc831df74fea7`
**Source artifact:** `art_open_threads_proposal_20260729` at `sha256:a9c627fe…`
**Severity/Priority:** n/a — capability
**Workstream:** B — `columns_unreadable` is a count nobody can act on
**Model:** opus

#### Context
`check_registered_documents` already knows which artifact produced each census
bucket; `columns_unreadable` is the one bucket whose members are discarded. The
docstring for `unadmitted_findings` says collapsing `columns_unreadable` into
`no_findings_table` "would let a table full of real findings report as 'nothing
here', which is the gap this check exists to close" — and then reports a count.
Measured: 4 in this repository, 2 in `discinventoryz`, all six `review`
artifacts, and all 106 of their rows are in fact admitted under the older
`CR-A{NN}[-{hex}]` scheme. Nobody can learn that from `lint` today.

#### What to do
1. Carry the artifact IDs out of `_scan_findings` the way `unadmitted_rows`
   already is, and return them from `check_registered_documents`.
2. Add `unreadable_findings_artifacts` to every `lint` result that carries
   `unadmitted_findings` — all three return sites, unconditionally, for the
   reason the census itself is unconditional.
3. Add a test asserting the field is present on a clean graph and names the
   artifact on a fixture whose table heads `Area` instead of `Type`.
4. Add an absence-style assertion: no `lint` return path carrying
   `unadmitted_findings` may omit the new key. Assert over the return sites
   derived from the source, not over the one you edited.

#### Scope
- Files: `lineage/linter.py`, `tests/test_lineage_v4_findings_ingress.py`
- New files: none
- Dependencies: none

#### Definition of Done
- [ ] `lint` returns `unreadable_findings_artifacts` on `complete`, `ambiguous`
      (both branches) — every site that returns `unadmitted_findings`
- [ ] A test names the artifact for an `Area`-headed table
- [ ] A test derives the `lint` return sites from the source and asserts none
      omits the key, and separately asserts the deriving matcher is not
      vacuously empty
- [ ] Mutation-checked: break the field, confirm the failure, restore **(record-required)**
- [ ] The four gates pass in their cache-redirected forms

#### Edge cases
- An artifact whose document is absent or in another repository never reaches the
  parser, so it can never appear in this list.

#### Test scenarios
- **Unit:** fixture document with `| # | Area | Severity | Location | Problem |`
  registered as a `review` → its ID appears in the new field.
- **Integration:** `lint --root .` on this repository names exactly the four
  measured artifacts.

#### Dependencies
- Blocked by: none
- Blocks: nothing

---

## Workstream C — A counter in prose that nothing watches

**Attempt:** attempt_ot_c_derivable_count
**Hypothesis ID:** hyp_eb917628cc0454bb — sha256:eb917628cc0454bb71b28c2acd5cfc0210994e23b5daa883fe81d33a74417bfc
**Approach digest:** sha256:729012eab8d99bdfbf515066ee499fd6901b93fde3b0edf504c895c4847e3b1c

**Hypothesis:** Deriving the skill count from the filesystem in a test, and dropping the literal from prose where it earns nothing, stops a number that an eighteenth skill invalidates from being restated in five places.

**Approach:** Derive the skill count from `*/SKILL.md` in the existing enumeration test and delete the literal from prose wherever the sentence still reads without it.

### IMPL-6: The skill count becomes derivable, and the new skill is documented

**Source:** `art_open_threads_proposal_20260729`#item 6
**Case ID:** `case_efa45f7cb354ebb03dd332cb`
**Source artifact:** `art_open_threads_proposal_20260729` at `sha256:a9c627fe…`
**Severity/Priority:** n/a — capability
**Workstream:** C — A counter in prose that nothing watches
**Model:** opus

#### Context
`17 skills` stands in `README.md:3` and `CLAUDE.md:30`, `:40`, `:175`, `:293`.
`tests/test_claude_md_enumerations.py` already derives the `lineage/*.py` list
and count from the filesystem and is the shape to copy — this repository's own
answer to "a counter in prose that nothing watches", applied to one enumeration
and not to the other.

#### What to do
1. Delete the literal wherever the sentence reads without it; keep it only where
   the count itself is the information.
2. Where it is kept, add an assertion to `tests/test_claude_md_enumerations.py`
   deriving it from `*/SKILL.md` on disk, and assert the deriving matcher is not
   vacuously empty.
3. Add `open-threads` to the `README.md` skills table and pipeline diagram, and to
   the `CLAUDE.md` Key Modules table with what it reads and writes.

#### Scope
- Files: `README.md`, `CLAUDE.md`, `tests/test_claude_md_enumerations.py`
- New files: none
- Dependencies: none

#### Definition of Done
- [ ] No occurrence of a hand-maintained skill count survives unguarded — proved
      by a repository-wide scan whose output is pasted **(record-required)**
- [ ] Every surviving count is asserted against `*/SKILL.md` on disk
- [ ] The matcher's non-vacuity is asserted separately
- [ ] `open-threads` appears in the README table, the README pipeline diagram and
      the CLAUDE.md Key Modules table
- [ ] The four gates pass

#### Edge cases
- `docs/` and `CHANGELOG.md` entries describing a past release state a count that
  was true then; those are history and must not be rewritten.

#### Test scenarios
- **Unit:** add a temporary directory with a `SKILL.md`, assert the derived count
  moves.
- **Integration:** `grep -rn "1[0-9] skills"` over the tracked tree.

#### Dependencies
- Blocked by: IMPL-1
- Blocks: nothing

---

## Execution plan

### Round 1 (parallel)
- Workstream A — IMPL-1 (then IMPL-2, IMPL-3, IMPL-4 in order; they share one file)
- Workstream B — IMPL-5

### Round 2 (after Round 1)
- Workstream C — IMPL-6 (needs `open-threads/` to exist)

### Round 3 (sequential) — Integration
- Release step in `CLAUDE.md` order: `version.txt`, `CHANGELOG.md`, the four
  gates, commit, annotated tag.
- `record-integration`, implementation report, `register-artifact`,
  `ingest-findings --artifact-file` on that report.

**File ownership.** A owns `open-threads/**` and `references/lineage-v4.md`; B owns
`lineage/linter.py` and `tests/test_lineage_v4_findings_ingress.py`; C owns
`README.md`, `CLAUDE.md` and `tests/test_claude_md_enumerations.py`. No file is
owned twice. `version.txt`, `CHANGELOG.md` and `install.sh` belong to the
integration round only.

## Handoff to the attempt writer

| Workstream | Attempt | Hypothesis ID | Hypothesis digest | Approach digest | Cases |
|---|---|---|---|---|---|
| A | `attempt_ot_a_sweep_skill` | `hyp_a548daeaafb95ee5` | `sha256:a548daeaafb95ee5e2cfe7c55249369da5a3abe0874ec5f7ac6f864d49b971cd` | `sha256:441a3cc1f5a34e897dd4e1681e724b598fcf4c62fa49726124f3088b019183b9` | `case_49b1e892a5590b7057f32fd7`, `case_66f363d3b6cd91f12a2b70bf`, `case_1ca9c81135ca27b885234ac4`, `case_1287d70667cddcffeb4ddd9b` |
| B | `attempt_ot_b_name_unreadable` | `hyp_ef5ad57e24667f70` | `sha256:ef5ad57e24667f70d5606477cb95c3597fb579db250aeb297b044277358a1cfa` | `sha256:75ce84dc8ae2fa4dba4987f9e6049b1b35c7beb690afe66d4709c2849ef51a17` | `case_5bdb1270c92bc831df74fea7` |
| C | `attempt_ot_c_derivable_count` | `hyp_eb917628cc0454bb` | `sha256:eb917628cc0454bb71b28c2acd5cfc0210994e23b5daa883fe81d33a74417bfc` | `sha256:729012eab8d99bdfbf515066ee499fd6901b93fde3b0edf504c895c4847e3b1c` | `case_efa45f7cb354ebb03dd332cb` |

All six cases are `kind: capability`, so each attempt carries `approach_digest`
and no `root_cause_digest`, and a successful verification closes them as
`verified_delivered`.

## What this planning run itself observed

Carried to the implementation report's `## Findings` table rather than stated
here, because a `guide` cannot open a case
(`## WHERE THIS RUN'S OWN OBSERVATIONS GO` in `impl-guide/SKILL.md`):

- `approach_digest`'s digest input is still not fixed by
  `references/lineage-v4.md`. Two planning runs have now invented the same
  convention independently; a third could differ and the anti-loop guard would
  not notice.
- The proposal route's `## OPERATOR PROPOSAL` step 2 does not say which text is
  the "normalized outcome sentence". It is the `## ` heading, recovered here by
  reproducing `PROP-1e160661206e` from `art_findings_graph_proposal_20260729`.
