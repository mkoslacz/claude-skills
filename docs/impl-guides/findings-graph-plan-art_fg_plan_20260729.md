# Implementation Guide — Findings on the graph

- **Source:** `docs/impl-guides/findings-on-graph-art_findings_graph_proposal_20260729.md`
- **Generated:** 2026-07-29
- **Severity filter:** n/a — a proposal has no severity model; all three items became cards
- **Toolkit version:** 1.24.0

## Lineage
- **Project:** `project_claude_skills` / `github.com/mkoslacz/claude-skills`; initiative `N/A`
- **Planning run / guide artifact:** `run_fg_plan_20260729` / `art_fg_plan_20260729`
- **Based on:** source artifact `art_findings_graph_proposal_20260729` at `sha256:43f06321427ba8463299ec65dee3ed0b3352c167ae34994357dbcb407e56ecfd`, producing run `run_findings_graph_proposal_20260729`, at exact `ref_set` `repo_claude_skills` / `toolkit` → `sha256:60c004f5d1ec6d55650b71ea92d72089d536593852e907776789a65864114f41`; graph frontier at planning time `evt_*` of the proposal ingress. Not a merged review — one operator proposal, no audit.
- **Cases:** `case_58608dce44ce7d9fb91eb791`, `case_209592ede3e31d0c4827f112`, `case_9359c4de19aa596ad50f9c73` — all `kind: capability`; each card below names exactly one; each workstream's attempt scope is the union of its cards' cases.
- **Authority:** this immutable plan is not an attempt, integration, verification, merge, deployment, or live proof.

## Semantic retrieval
- **Semantic summary:** Plans the operator's request that a finding written anywhere reach the lineage graph by itself — today a `## Findings` row in a registered artifact is on the graph in no form at all, `project-cases` cannot see it, no event carries its text, and no command reports that an artifact holds rows no case corresponds to, so five real findings survived only as a `CLAUDE.md` paragraph inside the section whose own preamble mandates deleting it.
- **Delivery state:** planned — this guide is not implementation, verification, merge, or deployment evidence.
- **Source provenance:** `docs/impl-guides/findings-on-graph-art_findings_graph_proposal_20260729.md` at ref set `sha256:60c004f5…` (content-addressed worktree digest at commit `5fc13e2`)
- **Retrieval terms:** unadmitted findings census; lint reads every registered document; findings admission without a remembered step; capability case approach digest; graph holds the status not the file

---

## New Patterns This Guide Introduces

| Pattern | Created by | Location | Used by |
|---------|-----------|----------|---------|
| A findings-table parser shared by the detector and whatever admits | IMPL-1 | `lineage/` (module chosen by the implementer) | IMPL-1, IMPL-2, IMPL-3 |
| An `unadmitted_findings` census on every `lint` result, beside `document_integrity` | IMPL-1 | `lineage/linter.py` | IMPL-1, IMPL-2 |

**Note:** IMPL-1 creates the parser and the census; IMPL-2 reports through them and IMPL-3 admits through them. Round 1 is IMPL-1 and IMPL-2 together (one workstream, one file set); IMPL-3 follows.

---

## Workstream A — The graph can see what is written but not admitted

**Attempt:** attempt_fg_a_unadmitted_census
**Hypothesis ID:** hyp_f7c57fdc8aafe109 — sha256:f7c57fdc8aafe109ebf6332ba7f8e43d62e4a5ab5bf0805abc9b645b895450c4
**Approach digest:** sha256:5ab3d3f19940bc2479c0324acfeed989523193a7b30c4babf2dbf736859201bc

**Hypothesis:** Have the check that already re-reads every registered document also compare its findings table against the graph's observations, so an unadmitted finding is reported by the ordinary flow, named by artifact, row and document ref.

**Approach:** Extend the existing per-artifact document read in `lint` rather than adding a second walker, and report the gap as a warning with a census entry, the way byte integrity already is.

> **These are capability cases, so the attempt names `approach_digest`, not
> `root_cause_digest`.** `_apply_attempt_started` refuses the wrong one by name
> (`CAPABILITY_ATTEMPT_HAS_NO_ROOT_CAUSE`). The digest input used above is
> `sha256({"approach": <the Approach sentence>})`, by symmetry with the two the
> contract does fix — **that convention is invented by this run** and is carried
> to the handoff table below, because `references/lineage-v4.md` fixes three
> digest inputs and `approach_digest` is not one of them.

**Files this workstream owns exclusively:** `lineage/linter.py`, and one new
module for the parser if the implementer wants one; `tests/test_lineage_v4_hardening.py`.

### IMPL-1: Parse a registered artifact's findings table and compare it to the graph

**Source:** `docs/impl-guides/findings-on-graph-art_findings_graph_proposal_20260729.md`#2
**Case ID:** `case_209592ede3e31d0c4827f112`
**Source artifact:** `art_findings_graph_proposal_20260729` at `sha256:60c004f5…`
**Severity/Priority:** capability — no severity
**Workstream:** A — The graph can see what is written but not admitted
**Model:** opus

#### Context

`lint` already opens every registered artifact whose `document_ref` resolves
under its root — `check_registered_documents` in `lineage/linter.py` reads the
bytes to compare them against the bound digest, and reports a
`document_integrity` census on every result. So the file is already in memory at
exactly the moment the question "does this artifact hold rows the graph has no
case for" could be answered, and answering it costs no extra read.

What is missing is the comparison. The producer scheme is already fixed for every
case-opening type in `### Partial-bootstrap ingress` — producer key
`<artifact_id>:finding-<n>`, where `n` is the row number — and
`graph.observations` already holds a `producer_key` per observation. So the join
is: rows parsed out of the document, minus producer keys already observed against
that artifact.

#### What to do

1. Write a parser for the `## Findings` table that yields, per row, the row
   number and the four fingerprinted cells (`type`, `severity`, `location`,
   `problem`). It must handle an escaped `\|` inside a cell — the tables in this
   repository contain them — and it must not treat the header or the separator
   row as data.
2. Join it against `graph.observations` on `(artifact_id, producer_key)`, only
   for artifacts whose type is in `CASE_OPENING_ARTIFACT_TYPES`. A `guide` has no
   findings table by contract and must not be scanned for one.
3. Report the result as a census on every `lint` result, beside
   `document_integrity` — same shape, same reasoning: a clean check has to be
   tellable apart from one that resolved nothing.
4. Decide what an artifact whose document is `unavailable` contributes. It cannot
   be scanned, and the existing byte check already treats absence as neither
   error nor warning; say which bucket it lands in and why.

Follow the pattern in: `check_registered_documents` (`lineage/linter.py`) for the
walk and the census, and `review_case_fingerprint` (`lineage/ingress.py`) for the
normalization, so a row this parser yields fingerprints identically to one an
ingress admits.

#### Scope

- Files: `lineage/linter.py`; a new module only if the parser genuinely belongs
  below the linter — the layering rule is that a module imports only downwards
- New files: at most one, for the parser
- Dependencies: none; stdlib only, as the whole package is

#### Definition of Done

- [ ] `lint` reports, per registered case-opening artifact, the finding rows with
      no observation against that artifact — by row number, not only a count
- [ ] The census sums to the number of scanned artifacts, so "nothing unadmitted"
      is tellable apart from "nothing scanned"
- [ ] A row with an escaped `\|` inside a cell parses as one cell —
      demonstrated against a real table in `docs/impl-guides/`, not a synthetic one
- [ ] The parser's normalization produces the same fingerprint as
      `review_case_fingerprint` for a row already admitted — asserted against one
      of the five cases admitted on 2026-07-29, by recomputing and comparing
- [ ] An artifact whose document is absent is handled explicitly and the choice
      is stated where a reader meets it
- [ ] `lint --root .` still returns `complete` on this repository
- [ ] The added cost is measured and recorded, as IMPL-2 of the pipeline-contract
      round did for the byte check
- [ ] `python3 -m unittest discover -s tests -t .` passes; `ruff` and `mypy` clean

#### Edge cases

- An artifact registered before this existed whose document has no `## Findings`
  section at all — that is the common case, and it is zero rows, not an error
- A document that has a findings table **and** a row saying "None." — the
  verification reports of 2026-07-28 do exactly this; a prose row is not a finding
- Two artifacts registered from the same document path at different revisions:
  the join is on artifact ID, never on path
- The census must not make `lint` non-complete. An unadmitted finding is a fact
  about work, not a defect in the ledger

#### Test scenarios

- **Unit:** a fixture artifact with three rows and one observation → two reported
- **Unit:** an escaped `\|` inside a `location` cell parses as one cell
- **Unit:** a `guide` artifact is not scanned even if its bytes contain a table
- **Integration:** `lint --root .` over this repository's real ledger reports zero
  unadmitted rows after the 2026-07-29 admission, and the census names how many
  artifacts it scanned

#### Dependencies

- Blocked by: none
- Blocks: IMPL-2, IMPL-3

---

### IMPL-2: Make the report reach the finding without knowing its file

**Source:** `docs/impl-guides/findings-on-graph-art_findings_graph_proposal_20260729.md`#3
**Case ID:** `case_9359c4de19aa596ad50f9c73`
**Source artifact:** `art_findings_graph_proposal_20260729` at `sha256:60c004f5…`
**Severity/Priority:** capability — no severity
**Workstream:** A — The graph can see what is written but not admitted
**Model:** sonnet

#### Context

The operator's words: *"nie trzeba było pamiętać gdzie w jakim pliku"*. IMPL-1
establishes that a row is unadmitted; this card is about the row being
**reachable** from that report. The graph already holds everything needed —
`document_ref` is a portable locator and the row number is the producer key's
own suffix — so this is about what the output carries, not about new state.

#### What to do

1. Have each reported row carry enough to open it: the artifact ID, its
   `document_ref`, and the row number.
2. Decide whether the row's `problem` text belongs in the output. It is the thing
   a human recognizes, and it is also the largest field; `project-cases` faced the
   same choice for `title` and measured the cost before deciding. Measure and say.
3. Do not add a second command if `lint`'s result already carries it. The
   proposal asks that the question be answerable from the graph, not that a new
   surface exist.

#### Scope

- Files: `lineage/linter.py` (the census shape from IMPL-1)
- New files: none
- Dependencies: none

#### Definition of Done

- [ ] A reader with only `lint`'s output can open the exact finding — artifact,
      document ref and row — without searching the repository
- [ ] The output-size cost is measured against this repository's real ledger and
      recorded, the way `project-cases`' `+0.27%` was
- [ ] Whether the `problem` text is included is decided with its reason, not left
      implicit
- [ ] `python3 -m unittest discover -s tests -t .` passes

#### Edge cases

- A `document_ref` naming another repository is not resolvable here — the byte
  check already has an `other_repository` bucket; reuse it rather than inventing
  a second answer
- An artifact whose document moved: the locator is still the authority, and the
  row is unreachable — say so rather than guessing a path

#### Test scenarios

- **Unit:** a reported row carries artifact ID, document ref and row number
- **Integration:** the measured output-size delta over the real ledger is recorded

#### Dependencies

- Blocked by: IMPL-1
- Blocks: nothing

---

## Workstream B — Admission stops being a step someone has to remember

**Attempt:** attempt_fg_b_automatic_admission
**Hypothesis ID:** hyp_e11ca6716708415e — sha256:e11ca6716708415e3d1afff5be0b34597baaeb3ac7fb410224043429c4f93fd1
**Approach digest:** sha256:80271ade9338b8167d11cc5e3ed66e647661bc9d5b55ee9ee948aebfe5da6b78

**Hypothesis:** Close the gap the detector reports by making admission part of the flow that produces findings rather than a step someone must remember, so a finding cannot exist off the graph for longer than the run that observed it.

**Approach:** Decide between widening who may append `ingest-findings` and moving admission into artifact registration, implement one, and record the rejected route with its reason.

**Files this workstream owns exclusively:** `lineage/cli.py`,
`references/lineage-v4.md`, `impl-verify/SKILL.md`, `start-impl/SKILL.md`,
`tests/test_lineage_v4_validation.py`.

### IMPL-3: Admit a registered artifact's findings without a remembered step

**Source:** `docs/impl-guides/findings-on-graph-art_findings_graph_proposal_20260729.md`#1
**Case ID:** `case_58608dce44ce7d9fb91eb791`
**Source artifact:** `art_findings_graph_proposal_20260729` at `sha256:60c004f5…`
**Severity/Priority:** capability — no severity
**Workstream:** B — Admission stops being a step someone has to remember
**Model:** opus

#### Context

This is the card the proposal's own assumptions section flags as undecided, and
the decision is genuinely yours to make with the code in front of you.

The situation that produced the request: `/impl-verify` observed five findings,
wrote them into two registered `verification_report` artifacts, and could not
admit them — `ingest-findings` is an allowed append for `impl-guide` only
(`## Required preflight and postflight`), and `impl-verify`'s row does not carry
it. So the findings existed, were bound to bytes, and were on the graph in no
form. They were admitted a day later by hand, and only because someone
remembered.

Two routes, and **the rejected one must be recorded with its reason** — this
repository's own precedent for that is pc-process IMPL-3, whose refused
relaxation is written into the contract, a code comment and the commit:

- **Widen who may admit.** Let the producing skill admit its own artifact's
  findings as part of finalizing it. Cheap, and it keeps admission next to the
  run that observed the code. The cost is that `impl-verify`'s
  forbidden-transition row exists for a reason, and the reason is that a
  verification must not be able to manufacture the thing it verifies — check
  whether admitting a *new* case is actually that, or whether the boundary is
  only about closing existing ones.
- **Move admission into registration.** `register-artifact` already digests the
  file; it could admit the rows in the same operation for a case-opening type.
  Nothing would ever have to remember. The cost is that registration currently
  asserts one thing — these bytes are this digest — and this makes it also open
  cases, which is a much larger authority for one command.

#### What to do

1. Read `## Required preflight and postflight` and
   `### Which events the generic writer may emit` before choosing. Both bear
   directly on this, and the second states the criterion for when a writer needs
   to be dedicated.
2. Implement one route. Reuse IMPL-1's parser rather than writing a second one —
   a row the detector reports and a row the admitter admits must be the same row.
3. Record the rejected route where the next person meets the code that invites
   it, not only in the report.
4. Whatever route is chosen, the idempotence that already exists must survive:
   re-admitting appends nothing and returns `FINDINGS_ALREADY_ADMITTED`, and an
   empty findings list must stay legal for a review that found nothing.

#### Scope

- Files: `lineage/cli.py`, `references/lineage-v4.md`, and the producing skills'
  `SKILL.md` if the chosen route changes what they run
- New files: none
- Dependencies: none

#### Definition of Done

- [ ] One route implemented; the rejected one recorded with its reason, in the
      contract and beside the code
- [ ] A run that produces an artifact with findings leaves those findings as
      cases without a separate remembered command — demonstrated end to end
- [ ] `FINDINGS_ALREADY_ADMITTED` idempotence still holds, and `findings: []`
      is still legal for a review
- [ ] The authority boundary the chosen route touches is stated explicitly:
      which skill may now open a case that could not before, and why that is safe
- [ ] **(orchestrator-confirms)** `lint --root .` complete on the real ledger
      after the change, with no case opened that no artifact observed
- [ ] An exact-string test pins the contract change, scoped between anchors and
      mutation-checked
- [ ] `python3 -m unittest discover -s tests -t .` passes; `ruff` and `mypy` clean

#### Edge cases

- A verification report whose findings table says "None." must open nothing
- An artifact registered at a ref the head chain no longer carries forward cannot
  admit — that refusal is correct and must not be relaxed to make this card work
- A case already `verified_resolved` must not be reopened by a carried-forward
  re-admission; that condition exists and is load-bearing
- Automatic admission must not fire for a `guide`

#### Test scenarios

- **Unit:** the chosen route admits a two-row table and opens two cases
- **Unit:** the same operation run twice appends once
- **Unit:** a `guide` artifact admits nothing, by name
- **Integration:** a full produce-then-admit cycle leaves `lint` complete and the
  detector from IMPL-1 reporting zero unadmitted rows for that artifact

#### Dependencies

- Blocked by: IMPL-1 (shares the parser)
- Blocks: nothing

---

## Execution plan

### Round 1 (parallel)

- **Agent 1 — Workstream A: The graph can see what is written but not admitted** — IMPL-1, IMPL-2 — files: `lineage/linter.py`, `tests/test_lineage_v4_hardening.py` — complexity: L — model: opus

### Round 2 (after Round 1)

- **Agent 2 — Workstream B: Admission stops being a step someone has to remember** — IMPL-3 — requires: Workstream A (shares the parser) — files: `lineage/cli.py`, `references/lineage-v4.md`, `impl-verify/SKILL.md`, `start-impl/SKILL.md`, `tests/test_lineage_v4_validation.py` — complexity: L — model: opus

### Round 3 (sequential) — Integration

- Full suite, `ruff`, `mypy`, coverage against `fail_under=73`, `./install.sh`, and
  `python3 references/lineage-v4.py lint --root .`. Record the round integration.

| Round | Agents | Cards | Complexity | Model | Dependencies |
|-------|--------|-------|------------|-------|--------------|
| 1     | 1 | 2 | L | opus | none |
| 2     | 1 | 1 | L | opus | Round 1 |
| 3     | 1 sequential | integration | M | opus | Round 2 |

### File ownership map

| Workstream | Owns |
|---|---|
| A | `lineage/linter.py`, `tests/test_lineage_v4_hardening.py`, plus one new parser module if created |
| B (r2) | `lineage/cli.py`, `references/lineage-v4.md`, `impl-verify/SKILL.md`, `start-impl/SKILL.md`, `tests/test_lineage_v4_validation.py` |

**Cross-guide collision.** Workstream B edits `start-impl/SKILL.md`, which
`art_v5p_findings_plan_20260729`'s workstream A and
`art_pcp_findings_plan_20260729`'s workstream A also edit. Run those rounds
sequentially with this one, not concurrently.

---

## Handoff — observations this planning run made about the pipeline

A `guide` cannot open a case, so these are not cards and this guide is not their
source. They go to a **scoped review of the pipeline surface this planning run
exercised** — the proposal ingress, the capability-attempt digest vocabulary, and
the guide-source constraint. Reproduce the rows verbatim in that review's
findings table; `### Partial-bootstrap ingress` reads the findings table and only
the findings table, and the fingerprint covers `type`, `severity`, `location` and
`problem`, so a reworded cell opens a new case beside the one it meant to continue.

| Type | Severity | Location | Problem | Recommendation |
|---|---|---|---|---|
| Contract gap | ⚠️ medium | `references/lineage-v4.md` `## Case-scoped attempts, integration proof, and partial verification`; `lineage/projection_handlers.py` `_apply_attempt_started` | The contract fixes the digested input for exactly three digests — `hypothesis_digest`, `root_cause_digest`, `evidence_digest` — under a heading that says "What the three digests cover". `_apply_attempt_started` requires a fourth, `approach_digest`, for any attempt whose cases are all `kind: capability`, and refuses `root_cause_digest` there by name. Nothing states what object `approach_digest` is a digest of, so this planning run invented `sha256({"approach": <the Approach sentence>})` by symmetry and recorded that it invented it. The next run will invent something else, and then the anti-loop guard compares values from two conventions and silently stops discriminating retries — which is the exact failure the digest-input section was written to prevent for the other three. | State the `approach_digest` input beside the other three and rename the heading from "the three digests"; it is the same section and the same table. Add a worked example beside the existing three — `tests/test_lineage_v4_routing_contract.py` and `tests/test_lineage_v4_planner_contract.py` already pin those — so the value is reproducible from the document rather than from a reading of the handler. |
| Contract gap | 💡 low | `impl-guide/SKILL.md` `## ATTEMPT GROUP HEADER FORMAT` | The attempt group header template prints `**Root cause digest:**` unconditionally and the digest formulas below it name only `hypothesis_digest` and `root_cause_digest`. For a workstream over capability cases that header is wrong — `/start-impl` would carry a field `_apply_attempt_started` refuses. This run emitted `**Approach digest:**` instead, which no template sanctions, so two guides planning capability work will disagree on the label. | Give the header a capability variant, or state the substitution rule in one line beside the template. The skill already knows the distinction exists — `## OPERATOR PROPOSAL` says a proposal case has no root cause — so the header is the one place it was not carried through. |
| Process defect | 💡 low | `lineage/resolver.py` `_resolve_guide`; `impl-guide/SKILL.md` | One operator request that spans a proposal and two existing verification reports cannot become one guide: `_resolve_guide` requires every planned case to carry an observation against a single `source_artifact_id`, and expands that set only for `merged_review`, which `ingest-merged-review` restricts to `review` artifacts (`lineage/ingress.py:1049`). Measured this run: one request, three guides, three attempts, three `/start-impl` invocations — a split forced by the source vocabulary rather than by the work. This is the same constraint the 2026-07-28 round recorded from the other direction, now hit by a proposal rather than by two implementation reports. | Either let a non-merged plan name a set of source artifacts, requiring each case to be observed by one of them, or widen merge ingress past `review`. Silence currently reads as support for the single-request case, which is the common one. |
