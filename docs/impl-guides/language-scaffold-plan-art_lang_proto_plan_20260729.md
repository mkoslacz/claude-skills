# Implementation Guide — Repository language and prototype scaffolding

- **Source:** `docs/impl-guides/repo-language-scaffold-art_lang_proto_proposal_20260729.md`
- **Generated:** 2026-07-29
- **Severity filter:** n/a — a proposal has no severity model; both items became cards
- **Toolkit version:** 1.25.0

## Lineage
- **Project:** `project_claude_skills` / `github.com/mkoslacz/claude-skills`; initiative `N/A`
- **Planning run / guide artifact:** `run_lang_proto_plan_20260729` / `art_lang_proto_plan_20260729`
- **Based on:** source artifact `art_lang_proto_proposal_20260729` at `sha256:ca04858e5f382bd8712ec141d59c92d8b32bce02c28317560b4966b2c3afd419`, producing run `run_lang_proto_proposal_20260729`, at exact `ref_set` `repo_claude_skills` / `toolkit` → `sha256:0c5c7b8714863b64dd565c25377682c2feb43b8f517ddcd81dadfbf7defef62f`; graph frontier at planning time `evt_5315c1782ef48316aa5a53fd`. Not a merged review — one operator proposal, no audit.
- **Cases:** `case_5331e5b9e2f7b87c1dac2f87`, `case_5b9e9be425ef575d6ff60255` — both `kind: capability`; each card below names exactly one; each workstream's attempt scope is the union of its cards' cases.
- **Authority:** this immutable plan is not an attempt, integration, verification, merge, deployment, or live proof.

## Semantic retrieval
- **Semantic summary:** Plans two things the operator asked for after seeing 2,529 Polish comment lines in 25 of 25 Swift files of a repository this pipeline manages: one shared rule saying a repository is English everywhere except the strings its users read, cited by the skills that write and the skills that audit; and an entry into `design-prototype` for an existing project that has no prototype or a prototype missing part of the contract, neither of which workshop mode serves.
- **Delivery state:** planned — this guide is not implementation, verification, merge, or deployment evidence.
- **Source provenance:** `docs/impl-guides/repo-language-scaffold-art_lang_proto_proposal_20260729.md` at ref set `sha256:0c5c7b87…`
- **Retrieval terms:** English except user strings; comment language policy; localization exemption; prototype scaffolded into existing project; prototype contract gap inventory

---

## New Patterns This Guide Introduces

| Pattern | Created by | Location | Used by |
|---------|-----------|----------|---------|
| A shared repository-language policy with an explicit exemption boundary | IMPL-7 | `references/repo-language-policy.md` | every skill that writes or audits repository content |
| Artifact-state classification at prototype entry (build / scaffold / complete) | IMPL-8 | `design-prototype/SKILL.md` | IMPL-8 |

---

## Workstream D — No skill states which text must be English

**Attempt:** attempt_lp_d_language_policy
**Hypothesis ID:** hyp_9e4765829c4cee2e — sha256:9e4765829c4cee2e2d578166e9a15c7b69b601bcf97db302d524f92970f5b720
**Approach digest:** sha256:f7ccda42086aca386acc21d3799c3c6aafc34918c564810a920f2a89dc70394a

**Hypothesis:** Stating the English-except-user-strings rule once in a shared reference, cited by the skills that write repository content and by the skills that audit it, makes the boundary enforceable where today no skill states which of a comment and a printed message is which.

**Approach:** Add `references/repo-language-policy.md` defining the rule and its exemption, cite it from every skill that writes or audits repository content, and add it as a check in the shared review-area list.

### IMPL-7: One repository-language policy, cited by writers and auditors

**Source:** `art_lang_proto_proposal_20260729`#item 1
**Case ID:** `case_5331e5b9e2f7b87c1dac2f87`
**Source artifact:** `art_lang_proto_proposal_20260729` at `sha256:ca04858e…`
**Severity/Priority:** n/a — capability
**Workstream:** D — No skill states which text must be English
**Model:** opus

#### Context
Measured in `github.com/mkoslacz/discinventoryz`: 46 tracked files carry Polish
diacritics, all 25 Swift source files among them, 2,529 comment lines under
`Sources/`. Two populations are mixed and only one is a defect —
`Sources/DIXCLI/main.swift:6` is a doc comment that should be English;
`Sources/DIXCLICore/CLIParser.swift:186` is a message `dix` prints to its
Polish-speaking user and is correct as it stands. No skill in this toolkit
states that distinction, so nothing has flagged the first or protected the
second.

The toolkit already has the convention for itself — `CLAUDE.md` says "Language:
English for skill instructions; operator-facing bootstrap prompts may be
Polish". It has never been stated as a rule about the *managed repository*.

#### What to do
1. Write `references/repo-language-policy.md`: the rule, the exemption, and how
   to tell them apart in a diff. Cover code, identifiers, comments, docstrings,
   documentation, reports, guides, test names and commit messages on the English
   side; UI copy, CLI output, user-visible error messages, localization
   catalogues, fixtures asserting them, and content authored by the product's
   users on the exempt side.
2. State the ambiguous cases explicitly rather than leaving them to judgement: a
   log line (English — an operator reads it, not a user), a database seed of
   product copy (exempt), a test asserting a Polish string (exempt), a comment
   *explaining* a Polish string (English).
3. Cite it from the skills that **write** repository content — `kickstart`,
   `learn-project`, `impl-guide`, `start-impl`, `session-wrap-up` — as the
   language they write in.
4. Cite it from the skills that **audit** — `extended-code-review`,
   `redo-code-review`, `latest-changes-review`, `impl-verify` — as a finding they
   report.
5. Add it to `references/review-areas.md` so the 24-area audit carries it.
6. State the migration boundary the proposal fixed: the rule governs what is
   written from now on and what an audit reports. It does not mass-translate an
   existing repository; that stays the operator's decision.

#### Scope
- Files: `references/repo-language-policy.md`, `references/review-areas.md`,
  `kickstart/SKILL.md`, `learn-project/SKILL.md`, `impl-guide/SKILL.md`,
  `start-impl/SKILL.md`, `session-wrap-up/SKILL.md`,
  `extended-code-review/SKILL.md`, `redo-code-review/SKILL.md`,
  `latest-changes-review/SKILL.md`, `impl-verify/SKILL.md`
- New files: `references/repo-language-policy.md`
- Dependencies: none

#### Definition of Done
- [ ] `references/repo-language-policy.md` exists, states the rule, the
      exemption, and at least four ambiguous cases decided
- [ ] Every skill in Scope cites it; **the set is derived** from "writes or
      audits repository content", not from this card's list — report any site
      the card missed **(record-required)**
- [ ] `references/review-areas.md` carries the check
- [ ] The migration boundary is stated where an auditing skill would otherwise
      turn 2,529 lines into 2,529 findings
- [ ] `tests/test_shared_reference_integrity.py` passes unchanged
- [ ] The four gates pass

#### Edge cases
- A repository whose product language *is* English — the exemption still applies,
  it just never fires.
- A monorepo with two products in two languages — the exemption is per product
  surface, not per repository.

#### Test scenarios
- **Unit:** an exact-string pin on the rule sentence, scoped between anchors, with
  the cross-reference asserted absent from the slice.
- **Integration:** `grep -L repo-language-policy` over the skills in scope.

#### Dependencies
- Blocked by: none
- Blocks: nothing

---

## Workstream E — A prototype can only be built, never scaffolded or completed

**Attempt:** attempt_lp_e_prototype_scaffold
**Hypothesis ID:** hyp_d34d534d774896d2 — sha256:d34d534d774896d2f063c7c28543de724791a6e393b3bbe9024a509131407c45
**Approach digest:** sha256:b4882c95e9d8b2f4e64508c065b314e1fd8f3f080128f570bbdc3af7a9c32016

**Hypothesis:** Splitting `design-prototype`'s entry into build, scaffold-into-existing-project and complete-in-place makes the two states the skill cannot serve today reachable without a rebuild.

**Approach:** Give PHASE 0 an artifact-state classification with three entries, and define a contract-gap inventory that names which prototype pieces are absent so the run adds exactly those.

### IMPL-8: `design-prototype` scaffolds into an existing project and completes in place

**Source:** `art_lang_proto_proposal_20260729`#item 2
**Case ID:** `case_5b9e9be425ef575d6ff60255`
**Source artifact:** `art_lang_proto_proposal_20260729` at `sha256:ca04858e…`
**Severity/Priority:** n/a — capability
**Workstream:** E — A prototype can only be built, never scaffolded or completed
**Model:** opus

#### Context
`design-prototype/SKILL.md` runs `## PHASE 0 — Scope` through `## PHASE 10 —
Verify` as one build, and `## WORKSHOP MODE (re-running on an existing
prototype)` iterates a prototype that already exists. Neither serves the two
states the operator named: an existing project with **no** prototype, and an
existing prototype missing part of the contract — a token stylesheet, the
settings panel, the review hub, previews, the `.fig` export.

#### What to do
1. Add an artifact-state classification to PHASE 0 with three entries: **build**
   (no prototype), **scaffold** (an existing project, prototype boilerplate to be
   laid into it), **complete** (a prototype present but incomplete). Classify by
   what is on disk, never by what the invocation says.
2. For **scaffold**: define what boilerplate means as a list of the contract's
   own pieces, and require the existing project's own conventions — directory
   layout, build tooling, asset paths — to be read before anything is written.
   Nothing outside the prototype's own directory is modified.
3. For **complete**: define the contract-gap inventory — check each piece of the
   prototype contract for presence, list what is absent, add exactly those, and
   report what was already there and left alone.
4. State the boundary that keeps this from becoming a rebuild: an existing
   token stylesheet, screen or panel is never regenerated because a phase would
   have produced one; it is read and extended.
5. Say plainly how this differs from workshop mode — workshop mode changes what
   exists on the operator's direction, these two add what is missing.

#### Scope
- Files: `design-prototype/SKILL.md`
- New files: none
- Dependencies: none

#### Definition of Done
- [ ] PHASE 0 classifies into three entries by reading disk
- [ ] The scaffold entry lists the boilerplate pieces and the read-first rule
- [ ] The complete entry defines the gap inventory and requires reporting what
      was left alone
- [ ] The "never regenerate what exists" boundary is stated as a refusal
- [ ] `wc -c design-prototype/SKILL.md` stays under the 88,000 B cap **(record-required)**
- [ ] The four gates pass

#### Edge cases
- A project with a prototype under a non-standard path — resolve by content, not
  by directory name, and say what was found.
- A prototype whose `.fig` export is stale rather than absent — that is workshop
  mode's business, not this card's.

#### Test scenarios
- **Unit:** exact-string pin on the three entry names, scoped between anchors.
- **Integration:** n/a — no executable path changes.

#### Dependencies
- Blocked by: none
- Blocks: nothing

---

## Execution plan

### Round 1 (parallel)
- Workstream D — IMPL-7
- Workstream E — IMPL-8

### Round 2 (sequential) — Integration
Shared with the other two guides of this session; see
`art_open_threads_plan_20260729`'s integration round.

**File ownership.** D owns `references/repo-language-policy.md`,
`references/review-areas.md` and the eleven skills it cites from; E owns
`design-prototype/SKILL.md`. No overlap, and neither touches a file owned by
`art_open_threads_plan_20260729` or `art_graph_ops_plan_20260729`.

## Handoff to the attempt writer

| Workstream | Attempt | Hypothesis ID | Hypothesis digest | Approach digest | Cases |
|---|---|---|---|---|---|
| D | `attempt_lp_d_language_policy` | `hyp_9e4765829c4cee2e` | `sha256:9e4765829c4cee2e2d578166e9a15c7b69b601bcf97db302d524f92970f5b720` | `sha256:f7ccda42086aca386acc21d3799c3c6aafc34918c564810a920f2a89dc70394a` | `case_5331e5b9e2f7b87c1dac2f87` |
| E | `attempt_lp_e_prototype_scaffold` | `hyp_d34d534d774896d2` | `sha256:d34d534d774896d2f063c7c28543de724791a6e393b3bbe9024a509131407c45` | `sha256:b4882c95e9d8b2f4e64508c065b314e1fd8f3f080128f570bbdc3af7a9c32016` | `case_5b9e9be425ef575d6ff60255` |

Both cases are `kind: capability`, so each attempt carries `approach_digest` and
no `root_cause_digest`, and a successful verification closes them as
`verified_delivered`.
