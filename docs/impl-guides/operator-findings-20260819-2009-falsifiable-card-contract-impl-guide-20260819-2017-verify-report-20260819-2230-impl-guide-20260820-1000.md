# Implementation guide — make probe evidence replayable and inspect produced reports

**Toolkit version:** 10.0.0
**Source:** `docs/impl-guides/operator-findings-20260819-2009-falsifiable-card-contract-impl-guide-20260819-2017-verify-report-20260819-2230.md`
**Generated:** 2026-08-20 10:00:00
**Severity filter:** low
**Start profile:** default

## Triage notes

Both source findings remain open and clear the `low` filter. All seven cards of the predecessor
guide are independently verified, so this is a target-IV replan rather than a repair of the
original guide.

The subject in `IV-01` has one prior delivery cycle: the falsifiable-card-contract delivery added
the probe-evidence rule and then emitted the finding after its own recorded payloads proved
unreplayable. That cycle changed instruction, test, and lifecycle surfaces; it was not a
lineage-only pass, and the recurrence gate is not met. `IV-02`'s prerequisite is now satisfied:
`docs/impl-guides/operator-findings-20260819-1515-operator-experience-impl-guide-20260819-1526-impl-report-20260820-0005.md`
is the first committed implementation report containing `## Card walk`. The plan must not alter
either immutable predecessor report.

### IMPL-01: Make every recorded probe payload replayable from its report

**Source:** `docs/impl-guides/operator-findings-20260819-2009-falsifiable-card-contract-impl-guide-20260819-2017-verify-report-20260819-2230.md#IV-01`
**Severity/Priority:** ⚠️ med.
**Workstream:** A — report evidence contract
**Wave:** guide execution wave 1
**Reasoning tier:** high

#### Context

Five rows in the predecessor implementation report cannot be rerun from the evidence they publish:
some flatten multi-line payloads, one elides content, and one names an old value that occurs twice.
The actual probe specs were untracked and removed. The lifecycle requires a byte-exact old-to-new
payload, but it has no report-safe representation for multi-line or non-unique text; both report
templates therefore teach a field whose values a third party cannot always execute.

#### What to do

1. Define one self-contained, reversible report representation for a probe's old and new payloads,
   including newlines, Markdown table delimiters, and enough target context to resolve the old value
   uniquely. If a committed, row-named spec artifact is selected instead of inline encoding, make
   it the only authoritative representation and require the report to name it exactly; never rely
   on an untracked overlay.
2. State that representation once in `references/review-lifecycle.md` and project the same fields
   into both `start-impl` and `impl-verify` report templates. A prose summary, ellipsis, flattened
   payload, or ambiguous old value must be visibly invalid rather than accepted as probe evidence.
3. Add a report-content contract in `tests/test_report_content_contract.py` that derives the
   post-rule implementation-report corpus, resolves each row against its own result commit, and
   rejects payloads that are absent, ambiguous, non-reversible, or not backed by the selected
   committed representation. Derive the pre-rule boundary and any waiver mechanics from Git so
   immutable historical reports are read as baseline, not rewritten.
4. Ensure the guard reads staged reports, so the implementation report produced by this delivery is
   validated before its commit. Use the existing report-role and Git-ancestry patterns rather than
   a literal list of report paths.

Follow the pattern in: `tools/probe_runner.py`'s authoritative `payload_old` resolution rules and
the report-corpus derivation used by `NamedModelInReportsTests` and
`ProbeResultsTableInImplementationReportsTests`.

#### Scope

- Files: `references/review-lifecycle.md`, `start-impl/SKILL.md`, `impl-verify/SKILL.md`,
  `tests/test_report_content_contract.py`
- New files: only if the selected representation needs a committed, row-named probe spec
- Dependencies: none

#### Definition of Done

- [ ] The lifecycle and both report templates prescribe one reversible, unambiguous payload-evidence
  form for future reports.
- [ ] A report row cannot claim replayable evidence with an ellipsis, collapsed multiline payload,
  ambiguous old text, or an untracked spec.
- [ ] The derived guard checks post-rule records at their stated result commits and leaves the
  immutable pre-rule corpus outside its failure set.
- [ ] The delivery's staged implementation report is a valid subject of the new guard.
- [ ] Mandatory-path context budgets, targeted tests, and the complete documented quality gates pass.

#### Edge cases

- A payload containing a newline or literal Markdown-table delimiter round-trips to the exact bytes
  the runner needs.
- An old value that occurs more than once in its target has an explicit context or committed spec
  that makes the replay target unique.
- A post-rule report with an omitted payload representation fails rather than being treated as a
  benign report with no probe evidence.

#### Test scenarios

- **Unit:** a payload whose old text is multi-line, contains a table delimiter, or occurs twice in
  its target is accepted only through the canonical reversible representation.
- **Integration:** a staged post-rule implementation report with a non-replayable probe row fails
  the report-content guard, while an immutable pre-rule report is treated as baseline evidence.

#### Dependencies

- Blocked by: none
- Blocks: IMPL-02

---

### IMPL-02: Require the new report sections in produced lifecycle evidence

**Source:** `docs/impl-guides/operator-findings-20260819-2009-falsifiable-card-contract-impl-guide-20260819-2017-verify-report-20260819-2230.md#IV-02`
**Severity/Priority:** 💡 low
**Workstream:** A — report evidence contract
**Wave:** guide execution wave 1
**Reasoning tier:** high

#### Context

The card-walk and falsifiability-sample requirements are presently checked only against their skill
templates. A template can contain correct headings while an actual implementation or verification
report omits the table entirely. There is now a produced `## Card walk` report to make the subject
set non-empty, but no test opens it; report-content tests already provide the correct staged-artifact
and ancestry-boundary pattern.

#### What to do

1. Extend `tests/test_report_content_contract.py` with a report-reader that derives post-rule
   implementation and verification reports from `tracked_markdown_records()`, their role names, and
   a Git-derived boundary rather than a fixed list of paths.
2. Require each post-rule implementation report to carry an actual `## Card walk` section and each
   post-rule verification report to carry an actual `## Falsifiability samples` section in the
   mandated form. Parse headings/tables, not incidental prose mentioning those phrases.
3. Add non-vacuity floors and a boundary lock so a parser that finds no reports, or silently moves
   the rule boundary, fails visibly. Ensure staged current-round reports participate before commit.
4. Keep this test focused on actual report presence and structural readability. The semantic
   reconciliation of the card-walk dispositions belongs to the separate
   `...-verify-report-20260820-0025.md#IV-02` and `#IV-03` delivery.

#### Scope

- Files: `tests/test_report_content_contract.py`
- New files: none
- Dependencies: IMPL-01

#### Definition of Done

- [ ] The test reads at least one real post-rule report in each applicable role corpus and rejects a
  missing required section.
- [ ] Template-only text cannot satisfy the report evidence requirement.
- [ ] The rule boundary and subject floors are derived and guarded against accidental broadening,
  narrowing, or vacuity.
- [ ] The current delivery's staged reports are included in the checked corpus.
- [ ] Targeted tests and the complete documented quality gates pass.

#### Edge cases

- A post-rule report that mentions `## Card walk` or `## Falsifiability samples` in prose but omits
  the actual section fails.
- A post-rule report with a heading but no table/required structure fails.
- A pre-rule immutable report lacking the section does not require an illegal historical edit.

#### Test scenarios

- **Unit:** synthetic report records with only prose or an incomplete table are rejected by the
  parser while a valid table is accepted.
- **Integration:** staging a new report without its required section makes the corpus-derived test
  fail before the report can be committed.

#### Dependencies

- Blocked by: IMPL-01
- Blocks: nothing

## New Patterns This Guide Introduces

| Pattern | Created by | Location | Used by |
|---------|------------|----------|---------|
| Git-bound report-evidence contract | IMPL-01 | `tests/test_report_content_contract.py` | IMPL-01, future probe-report writers |
| Produced-report structural sweep | IMPL-02 | `tests/test_report_content_contract.py` | IMPL-02 and future lifecycle report rules |

**Note:** IMPL-01 defines replayable evidence before IMPL-02 extends the same report-content reader;
one workstream owns their shared test module.

## Execution plan

Runtime and workspace mode: resolved at execution time per `references/runtime-execution.md`.
Guide execution waves are composed by tier and start profile — one combination per wave, cheapest
first — then split by file ownership inside each wave. All waves remain inside this guide's initial
`/start-impl` attempt; no wave alone consumes or increments `delivery_round`. That attempt's fresh
verify completes one round; a dirty exact repair starts the next one, while outcome consumes none.
Each agent below owns exactly the files listed for it; no path is owned by two agents, and no agent
line carries a tier range.

### Guide execution wave 1 — `high` (sequential)

- **Agent 1 — Workstream A: report evidence contract** — IMPL-01, IMPL-02 — files:
  `references/review-lifecycle.md`, `start-impl/SKILL.md`, `impl-verify/SKILL.md`,
  `tests/test_report_content_contract.py` — complexity: L — reasoning: high

| Guide execution wave | Agents | Cards | Complexity | Reasoning | Start profile | Dependencies |
|-------|--------|-------|------------|-----------|---------------|--------------|
| 1 | 1 sequential | 2 | L | high | default | none |

## Handoff

- Source: `docs/impl-guides/operator-findings-20260819-2009-falsifiable-card-contract-impl-guide-20260819-2017-verify-report-20260819-2230.md`
- Scope: `docs/impl-guides/operator-findings-20260819-2009-falsifiable-card-contract-impl-guide-20260819-2017-verify-report-20260819-2230.md#IV-01`, `docs/impl-guides/operator-findings-20260819-2009-falsifiable-card-contract-impl-guide-20260819-2017-verify-report-20260819-2230.md#IV-02`
- State: `planned`
- Evidence: `c50a4bd47e6bb50b289554b3a62eb00eb392f4ce`; direct target-IV replan against the current clean base
- Next: `/start-impl docs/impl-guides/operator-findings-20260819-2009-falsifiable-card-contract-impl-guide-20260819-2017-verify-report-20260819-2230-impl-guide-20260820-1000.md`
