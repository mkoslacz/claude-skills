# Implementation Guide — outcome verification: the expected-effect contract and `outcome-review`

- **Source report:** `docs/audits/operator-findings-20260803-1724.md`
- **Generated:** 2026-08-03 17:41
- **Base commit:** `3bb1aa1` — docs: plan the 1721 verification findings [IV-01..IV-03 + CR-33]
  (scoped against `4a32a0b`; `3bb1aa1` landed from a concurrent session mid-plan and adds only a
  guide — see `## Concurrent guides` for the file collisions it creates)
- **Severity filter:** none (`low` — every actionable row becomes a card)
- **Toolkit version:** 5.7.0

## Triage

One actionable row in the source report: `OP-01` (⚠️ medium). It becomes cards; nothing is proposed
for rejection, so no `## Finding decisions` row and no `operator-decisions-*.md` report belongs to
this round.

`OP-01` is a contract change, not a patch, and it names **two halves that must ship together**:

1. **The obligation** — `references/review-lifecycle.md` requires every emitted finding to state an
   expected effect: the observable, how it is read, and its value at emission.
2. **The measurer** — a 19th skill, `outcome-review`, that re-reads those observables against the
   current artifact and reports the deltas as new findings.

**This guide delivers both halves.** Order matters and is dependency-driven, not preference: the
obligation (IMPL-1) and the guard that keeps it structurally honest (IMPL-2) land in Round 2, the
report templates that emit it in Round 3, and the skill that consumes it in Round 2 alongside the
contract because their files are disjoint and the shape is fully specified here. A plan that shipped
only the skill would produce a re-litigator of recommendations — exactly the re-derivation the
toolkit exists to avoid — and a plan that shipped only the field would produce a field nobody reads.

**Honest scope caveat, stated now rather than discovered later.** The obligation binds findings
emitted *after* it lands. Every finding already committed in `docs/audits/` has no expected effect,
so `outcome-review`'s first runs against the existing corpus will mostly return detection class C
(the finding itself is unmeasurable). That is the correct answer for those rows, and it is precisely
what the `CR-39`/`IMPL-14` fixture demonstrates. No retrofit of the committed corpus is planned;
committed artifacts are immutable.

## What this guide deliberately does not build

Binding, from the source report's `## Boundary` section:

- **No state machine.** No new lifecycle states, no status transitions, no ordering protocol.
- **No second closing word.** `verified` and an operator-confirmed `rejected` remain the only two
  closures. `outcome-review` closes nothing and reopens nothing.
- **No persisted outcome store.** No registry, event log, sidecar, generated manifest, or duplicate
  JSON. The report is Markdown; the graph stays derived in memory.
- **No mutation of a prior verification outcome.** A finding that closed on conformance stays
  closed. An unmet effect travels forward as a **new** `EFF-nn` finding row — the same mechanic the
  `IV-nn` downgrade rule already uses, for the same reason: the union has no ordering, so the only
  way to carry a regression forward is a new identity.
- **No third guard outcome table.** `tests/test_skill_behaviour.py` asserts the guard defines
  exactly two (`test_documented_outcomes_stay_inside_the_guard_vocabulary`). That tripwire is
  correct and stays green: `outcome-review` expresses its measurements as ordinary `## Findings`
  rows plus a non-parsed measurement table, never as a guard-registered outcome vocabulary.

---

## New Patterns This Guide Introduces

| Pattern | Created by | Location | Used by |
|---------|-----------|----------|---------|
| `## Expected effects` table — the per-finding observable, its read procedure, and its value at emission | IMPL-1 | `references/review-lifecycle.md` | IMPL-2, IMPL-3, IMPL-4, IMPL-5, IMPL-7 |
| `EFF-nn` finding identity — the outcome-review finding prefix | IMPL-2 | `references/finding_guard.py` (`FINDING_TOKEN`) | IMPL-5, IMPL-7 |
| Admissibility rubric — what makes an expected effect measurable, and the rule that an inadmissible one is a defect **of the finding** | IMPL-1 | `references/review-lifecycle.md` | IMPL-5, IMPL-7 |
| Citation-derived sweep for the expected-effects section, mirroring the IMPL-24 version-display guard | IMPL-7 | `tests/test_skill_behaviour.py` | — |
| 19th-skill registration path (directory + symlink + families + routing + docs + budget re-record) | IMPL-5 | `outcome-review/` and the fixtures | IMPL-6, IMPL-8, IMPL-9 |

Cards that create patterns run before cards that consume them; the execution plan reflects it.

---

### IMPL-1: The expected-effect obligation in the lifecycle contract

**Source:** `docs/audits/operator-findings-20260803-1724.md#OP-01`
**Severity/Priority:** ⚠️ medium
**Workstream:** A — Lifecycle contract
**Reasoning tier:** high

#### Context

`references/review-lifecycle.md` guarantees that an emitted finding is never silently lost. It says
nothing about whether the delivered fix achieved what the finding wanted, because a finding is not
required to state anything falsifiable. `OP-01` calls this the load-bearing half: without it,
`outcome-review` has nothing to measure and degenerates into re-litigating the recommendation.

The three measured cases in the source report show the shape of the gap. `CR-38` wanted routing
evidence reflecting real phrasing; the observable (a paraphrase brief's score) existed and was
recorded as `known_limit`, but nowhere as an obligation of the finding. `OP-03` was entirely about a
39,579 B invocation path; the number was measurable throughout and the finding still closed with it
unchanged. `CR-39` had no statable observable at all — the guide's own triage table admits the card
exists "so the ref can be closed rather than staying open forever".

#### What to do

1. Add a `## Expected effects` section to `references/review-lifecycle.md`, sitting alongside
   `## Finding decisions` and written in the same register: shape first, rules second, no prose the
   checker cannot back.
2. Define the table. Four cells, all mandatory, one row per finding, first cell an exact `path#ID`
   ref to a finding **in the same report**:

   ```markdown
   ## Expected effects
   | Finding | Observable | Read how | Value at emission |
   |---|---|---|---|
   | `docs/audits/review.md#CR-27` | `design-prototype/SKILL.md` mandatory invocation bytes | `python3 tools/skill_payload_budget.py` | 39,579 B |
   ```

3. State the obligation: every report that emits `## Findings` rows carries `## Expected effects`
   with one row per emitted row. A missing section, or a finding without a row, is a defect of the
   report.
4. Write the **admissibility rubric** — this is the anti-ritual mechanism and the reason the card is
   `high`, not `standard`. An expected effect is admissible only when a third party with repository
   access can, **without re-reading the finding's prose**:
   - run what `Read how` names and obtain a value comparable to `Value at emission`;
   - decide from the two values alone whether the effect landed.

   Make the failure mode explicit and name it: `"the code is correct"`, `"the issue is fixed"`, and
   any restatement of the recommendation are **inadmissible** — they name no observable, so they
   yield no reading at emission and no comparison later. `Value at emission` is the cell that makes
   this structural rather than exhortative: a sentence of judgement cannot produce one.
5. State that an inadmissible or absent expected effect is a **defect of the finding**, not of the
   implementation that addressed it, and that `outcome-review` reports it as such. This sentence is
   what stops the obligation from becoming a box to tick.
6. Cover the binary/structural case so the obligation does not read as unsatisfiable for ordinary
   code findings: when the observable is existence rather than a quantity, the admissible form is
   this repository's own revert probe — `Observable:` the named test, `Read how:` revert the fix and
   confirm the test fails, `Value at emission:` no such test exists.
7. Add one line to `## Guarantee and boundary` noting what the new obligation does **not** change:
   `verified` and `rejected` remain the only closures; an unmet expected effect opens a new finding
   and never mutates an earlier outcome.

Follow the pattern in: `## Finding decisions` in the same file — mandatory cells, an exact-ref first
cell, an explicit statement of which rule the checker enforces and which one is the author's.

#### Scope
- Files: `references/review-lifecycle.md`
- New files: none
- Dependencies: none

#### Definition of Done
- [ ] `## Expected effects` documents the four-cell table with an exact-ref first cell and a worked example
- [ ] The rubric names at least one rejected phrasing verbatim and explains why it is rejected
- [ ] The text states that an inadmissible expected effect is a defect of the finding
- [ ] The revert-probe form is documented for existence-shaped observables
- [ ] `## Guarantee and boundary` states that the obligation adds no closure and mutates no outcome
- [ ] `python3 references/finding_guard.py check --root . --base HEAD` passes
- [ ] `python3 -m coverage run --branch -m unittest discover -s tests -t .` passes

#### Edge cases
- A finding whose observable is a third-party system the repository cannot read: the rubric must say
  the read procedure may name a manual observation, provided it names *what* is read and *by whom* —
  reproducibility, not automation, is the bar.
- A merge report or open-threads snapshot: these mint no findings, so they carry no expected effects.
  Say so, or the projection tables will look non-compliant.
- The section grows `references/review-lifecycle.md`, which is on the mandatory path of all five
  families. Design's ceiling has the least headroom (46,190 B measured, 51,000 B ceiling). Keep the
  addition inside ~2 kB; IMPL-9 re-records the measurement.

#### Test scenarios
- **Unit:** none in this card — IMPL-2 owns the structural checks and IMPL-7 the sweep.
- **Integration:** the full unittest suite still passes with the enlarged reference; no family
  exceeds its recorded ceiling (`ContextCostTests.test_no_invocation_exceeds_its_family_ceiling`).

#### Dependencies
- Blocked by: none
- Blocks: IMPL-2, IMPL-3, IMPL-4, IMPL-5, IMPL-7

---

### IMPL-2: Guard support for `## Expected effects` and the `EFF-nn` identity

**Source:** `docs/audits/operator-findings-20260803-1724.md#OP-01`
**Severity/Priority:** ⚠️ medium
**Workstream:** B — Lossless checker
**Reasoning tier:** high

#### Context

`references/finding_guard.py` is the only mechanism that makes a lifecycle rule non-optional. It
parses `## Findings`, `## Finding decisions`, `## Card results`, `## Card verification`, and
`## Handoff`; it knows nothing about expected effects, and `FINDING_TOKEN` (line 18) has no prefix
for a skill that emits outcome findings.

Two things are needed and one thing must be avoided. Needed: a new finding prefix, and a structural
check that a report which opts into `## Expected effects` fills it consistently. Avoided: any
enforcement that reddens the committed corpus — every report under `docs/audits/` predates the
obligation, `check --base HEAD` reads them all, and an unconditional requirement would deadlock
against the immutability guard with no legal repair.

#### What to do

1. Add the outcome-review prefix to `FINDING_TOKEN` (`references/finding_guard.py:18`): `EFF`. It
   flows automatically into `FINDING_ID`, `ANY_ID`, `BACKTICK_REF`, `PLAIN_REF`, and `GROUPED_REF`.
   Confirm no existing artifact contains an `EFF-\d+` token before landing it — measured clean at
   `4a32a0b`, re-check on the working tree.
2. Parse `## Expected effects` in `parse_artifact`, following `_parse_decisions` for structure:
   collect rows, record errors on the `Artifact`. Store the subject refs on a new field.
3. Enforce, **only when the section is present**:
   - every row's first cell is an exact `path#ID` ref (a bare ID collides across reports, exactly as
     for decision rows);
   - the ref resolves to a finding **in this same report** — an expected effect for someone else's
     finding is a dangling claim;
   - all four cells are non-empty;
   - no duplicate subject;
   - **completeness within the report**: every `## Findings` row in that report has exactly one
     expected-effect row. A half-filled table is the failure this check exists for.
4. Do **not** require the section to exist. Presence-gating is what keeps the blast radius at zero;
   the forcing function lives in the skills (IMPL-3, IMPL-4, IMPL-5) and in the sweep (IMPL-7), and
   the normative statement lives in the contract (IMPL-1).
5. Extend `tests/test_finding_guard.py` with the rules above. Per this repository's standing gotcha
   about guards that cannot fail: build each fixture to *reproduce the defect*, check the fixture
   against the parser, and settle every new assertion with a revert probe — remove the new check,
   confirm the test goes red, restore it. A fixture merely shaped like the failure is the exact
   trap that has been hit three times here.
6. Non-vacuity for the presence gate specifically: one fixture report with findings and **no**
   `## Expected effects` section must pass, proving the gate is opt-in and the committed corpus is
   safe. One fixture with the section and a missing row must fail.

Follow the pattern in: `_parse_decisions` and its rules in `references/finding_guard.py`, and the
decision-row tests already in `tests/test_finding_guard.py`.

#### Scope
- Files: `references/finding_guard.py`, `tests/test_finding_guard.py`
- New files: none
- Dependencies: none

#### Definition of Done
- [ ] `EFF-01` parses as a finding ID; `grep -rn "EFF-[0-9]" .` shows no pre-existing collision
- [ ] A report with `## Expected effects` and one row per finding passes
- [ ] Each of these fails with a message naming the offending row: bare-ID first cell, ref to a finding in another report, empty cell, duplicate subject, finding with no row
- [ ] A report with findings and no `## Expected effects` section passes unchanged
- [ ] Every new assertion is settled by a revert probe, and the probe is recorded in the card's implementation notes
- [ ] `python3 -m coverage report --include='references/finding_guard.py' --fail-under=82` passes
- [ ] `python3 references/finding_guard.py check --root . --base HEAD` passes on the live tree
- [ ] `python3 -m ruff format --check .`, `python3 -m ruff check .`, `python3 -m mypy` pass

#### Edge cases
- A fenced code block containing an example expected-effects table: the guard already ignores fenced
  blocks, and `references/review-lifecycle.md` itself will contain one. Confirm the contract file
  does not register rows.
- `## Expected effects` inside an impl-guide or verification report: cards and card outcomes are not
  findings. The completeness check keys on that report's own `## Findings` rows, so a report with no
  findings and no section is unaffected — assert it.
- Grouped refs (`` `path.md#{CR-01,CR-02}` ``) in the first cell: one decision per row is the
  decision-table rule; mirror it and reject a grouped first cell, or the completeness count lies.

#### Test scenarios
- **Unit:** each malformed shape above against `parse_artifact`; the clean shape; the section-absent
  shape; the fenced-block shape.
- **Integration:** `check --root . --base HEAD` on the live repository; the lifecycle-chain fixture
  under `tests/fixtures/skill-behaviour/lifecycle-chain` still derives the same open set.

#### Dependencies
- Blocked by: none (IMPL-1 fixes the shape; this guide states it in full)
- Blocks: IMPL-5, IMPL-7

---

### IMPL-5: The `outcome-review` skill

**Source:** `docs/audits/operator-findings-20260803-1724.md#OP-01`
**Severity/Priority:** ⚠️ medium
**Workstream:** C — New skill
**Reasoning tier:** high

#### Context

Every closure in the toolkit is a conformance closure. `impl-verify` answers "did the card get
built as specified" — narrowly and well, and `OP-01` explicitly does not propose weakening it.
`redo-code-review` is the only skill that re-asks the original question, and only through the
code-review lens against a previous code-review report. Nothing re-asks a `ux-review`,
`product-review`, `conversion-review`, `legal-review`, `vault-review`, or conversation-born
`operator-findings-*` question against what actually changed.

Re-running the source review skill is not a substitute: it audits current state with no knowledge of
which findings a guide claimed to fix, and this repository mints a new identity for a persisting
finding in every audit version, so a recurrence arrives looking like unrelated new work.

#### What to do

1. Create `outcome-review/` with `SKILL.md` and the `references -> ../references` symlink
   (`ln -s ../references outcome-review/references`). Run `./install.sh` from the repository root
   afterwards; it refuses to install a skill whose references do not resolve.
2. Write `SKILL.md`. Required elements, each of which a test or gate checks:
   - Frontmatter `name: outcome-review` and a `description:` carrying English and Polish triggers.
     Word it to describe *effect measurement against a closed finding*; IMPL-6 measures whether it
     steals an existing brief and owns any reword.
   - The opening lifecycle line, in the register the other skills use: follow
     `references/review-lifecycle.md`, put every new row in `## Findings` with an `EFF-nn` ID,
     carry `## Expected effects` for its own rows, list every ID in Handoff Scope, run the lossless
     check after saving.
   - **Version display citation with a named display target** — the IMPL-24 guard is
     citation-derived and fails a citation with no target. Use exactly:
     `**Version display:** follow \`references/version-display.md\`; display target:`
     `` `**Toolkit version:**` `` ` in the report metadata.`
   - Inputs: two explicit paths — the source report whose findings closed, and the verification
     report that closed them. Explicit paths only; automatic selection considers only unambiguous
     five-field artifacts, and never file time.
3. Write the procedure around **three detection classes**. These are the skill's whole substance and
   IMPL-7 pins them; use the three measured cases from `OP-01` as the worked examples rather than
   inventing any:
   - **A — effect not achieved.** The expected effect is admissible, re-read now, and the value has
     not moved. Worked example: `CR-38` / `IMPL-20` — every DoD bullet met, and the routing scores
     the finding was about are still `impl-guide` 0.0 against its own outcome-phrased paraphrase and
     `ux-review` 0.155 against a 1.44 winner, recorded as `known_limit`, which creates no addressable
     identity.
   - **B — closed correctly, observable unchanged.** The closure was legitimate — a decision, an
     exemption, a reviewed trade — and the observable the finding was about reads the same as at
     emission. Worked example: `OP-03` / `IMPL-26` — a finding whose entire subject was a 39,579 B
     mandatory invocation path, closed by recording a reviewed exemption, with
     `design-prototype/SKILL.md` still 39,579 B. Class B is not an accusation; it is the fact that
     the cost is unchanged, kept addressable instead of evaporating.
   - **C — the finding is defective.** No admissible expected effect, either absent or failing the
     rubric. Worked example: `CR-39` / `IMPL-14`, whose guide states in its own triage table that
     *"The card exists so the ref can be closed rather than staying open forever"* — closure as
     bookkeeping, written down honestly, with nothing in the graph able to notice. The `EFF-nn` row
     here names the **finding** as its subject, not the implementation.
4. State the boundary inside the skill, not only in this guide: `outcome-review` closes nothing,
   reopens nothing, and never edits an earlier outcome. A class A or B result is a new `EFF-nn` row
   carrying the work forward, exactly as the `IV-nn` downgrade rule does.
5. Keep the review discipline the other review skills use and cite it as the reason: evidence is
   separated from hypothesis, and a missing observation is never evidence of success. An observable
   that cannot be read now is `not read`, with the reason — never "effect achieved".
6. Define the report: `docs/audits/outcome-review-{source-report-name}-YYYYMMDD-HHMM.md`, minute
   stamp as identity, never an edit of a committed file. Sections: metadata header with
   `**Toolkit version:**`; a `## Measurements` table
   (`| Finding | Class | Observable | Value at emission | Value now | Read how |`) that is narrative
   and **not** guard-parsed; `## Findings` with `EFF-nn` rows; `## Expected effects` for those rows;
   `## Handoff` with all five fields. Say explicitly that `## Measurements` mints no identity, so a
   row there without a matching `EFF-nn` row is lost work.
7. Self-application, and it is not decoration: `outcome-review`'s own findings carry expected
   effects. For a class C row the admissible form is `Observable:` the source finding carries an
   admissible expected effect; `Read how:` re-run this skill's admissibility check; `Value at
   emission:` inadmissible. Include it as a worked row — it is the cheapest available proof the
   contract is satisfiable by the skill that enforces it.
8. Next step: findings feed `/impl-guide {this report path}`, same as any other review report.
9. Keep `SKILL.md` **under 30,000 B with no exemption** — `python3 tools/skill_payload_budget.py`
   must report `ok`. Push checklist depth to an on-demand `references/` file only if it is genuinely
   conditional; moving mandatory content there lowers the per-file number and not the invocation
   cost, and IMPL-9's re-record will show that.

Follow the pattern in: `impl-verify/SKILL.md` for the report contract and Handoff shape;
`redo-code-review/SKILL.md` for how a re-ask skill states what it may and may not conclude from an
absent observation.

#### Scope
- Files: `outcome-review/SKILL.md`, `outcome-review/references` (symlink)
- New files: `outcome-review/SKILL.md`
- Dependencies: none

#### Definition of Done
- [ ] `outcome-review/references` is a symlink to `../references` and resolves
- [ ] `./install.sh` completes and reports 19 skills linked per target
- [ ] `python3 tools/skill_payload_budget.py` reports `ok` for `outcome-review` (< 30,000 B) with no new `TARGET_EXEMPTIONS` entry
- [ ] The version-display citation names `**Toolkit version:**` as its display target
- [ ] All three detection classes are present, each with its measured case (`CR-38`/`IMPL-20`, `OP-03`/`IMPL-26`, `CR-39`/`IMPL-14`)
- [ ] The report template documents `## Findings` with `EFF-nn`, `## Expected effects`, and the five-field `## Handoff`
- [ ] The skill states it closes nothing and mutates no prior outcome
- [ ] `python3 -m coverage run --branch -m unittest discover -s tests -t .` passes

#### Edge cases
- A source report predating the obligation (every one committed today): the skill must resolve this
  to class C and say so, not fail. This is the common case for months and must be the smoothest path
  through the procedure, not an error branch.
- A finding closed by an operator `rejected` decision row: out of scope. The operator decided
  against the work; there is no claimed effect to measure. Say so explicitly, or the skill will
  re-litigate rejections — the precise degeneration `OP-01` warns about.
- A finding still open: also out of scope. `outcome-review` measures what was claimed delivered.
- The verification report says `not checked`: an abstention, not a closure. No effect claim exists,
  so no `EFF-nn` row.
- The skill documents outcome words under `## Card results` or `## Card verification`: it must not.
  `RequiredEvidenceTests` sweeps every evidence skill against the guard's two vocabularies, and
  `test_the_delivery_family_documents_the_whole_outcome_vocabulary` asserts set **equality** for the
  delivery family — an out-of-vocabulary word under either heading reddens both.

#### Test scenarios
- **Unit:** `RoutingTests` and `RequiredEvidenceTests` accept the new skill; `documented_ids` returns `EFF-01`; the guard registers the documented `## Findings` shape.
- **Integration:** `install.sh` links 19 skills; `skill_payload_budget.py` reports `ok`; no family exceeds its ceiling before the IMPL-9 re-record.

#### Dependencies
- Blocked by: none
- Blocks: IMPL-6, IMPL-7, IMPL-9

---

### IMPL-3: `## Expected effects` in the eight straightforward report templates

**Source:** `docs/audits/operator-findings-20260803-1724.md#OP-01`
**Severity/Priority:** ⚠️ medium
**Workstream:** D — Emitting templates
**Reasoning tier:** standard

#### Context

Nine shipped skills carry a `## Findings` template. A contract nobody's template emits ships dead —
this repository already measured that failure once, in IMPL-24: four skills cited
`references/version-display.md` while naming no display target, and the citation alone changed
nothing until a sweep made the omission red.

Eight of the nine take an identical insert. `vault-review` does not (IMPL-4): it sits 21 B under the
30,000 B target, so the same insert breaches it.

#### What to do

1. In each of these eight `SKILL.md` report templates, add a `## Expected effects` section
   immediately after the `## Findings` table, in the shape IMPL-1 defines:

   `extended-code-review`, `redo-code-review`, `latest-changes-review`, `impl-verify`,
   `ux-review`, `product-review`, `conversion-review`, `legal-review`

2. Keep the insert identical across all eight: the four-cell header, one example row using that
   skill's own ID prefix, and one sentence stating that a finding with no admissible expected effect
   is a defect of the finding, per `references/review-lifecycle.md`.
3. Do not restate the admissibility rubric in any of them. One authority, cited — the pattern
   `references/version-display.md` and `references/severity-mapping.md` established.
4. `latest-changes-review` has a documented split: a clean quick review stays chat-only, and only an
   actionable one saves findings. Attach the section to the saved-report path only; the chat-only
   path emits no findings and therefore owes no expected effects.

#### Scope
- Files: `extended-code-review/SKILL.md`, `redo-code-review/SKILL.md`, `latest-changes-review/SKILL.md`, `impl-verify/SKILL.md`, `ux-review/SKILL.md`, `product-review/SKILL.md`, `conversion-review/SKILL.md`, `legal-review/SKILL.md`
- New files: none
- Dependencies: none

#### Definition of Done
- [ ] `grep -L "## Expected effects" extended-code-review/SKILL.md redo-code-review/SKILL.md latest-changes-review/SKILL.md impl-verify/SKILL.md ux-review/SKILL.md product-review/SKILL.md conversion-review/SKILL.md legal-review/SKILL.md` prints nothing
- [ ] Each example row's first cell is an exact `path#ID` ref using that skill's own prefix
- [ ] No file restates the rubric; each cites `references/review-lifecycle.md`
- [ ] `python3 tools/skill_payload_budget.py` reports no new `over-target` skill among these eight
- [ ] `python3 -m coverage run --branch -m unittest discover -s tests -t .` passes

#### Edge cases
- `impl-verify` emits `IV-nn` rows; its expected effects describe the observable behind the
  regression, not the card's DoD. Say so in one clause, or the section duplicates `## Card
  verification`.
- `conversion-review` ranks by expected value and emits no severity column; its example row must use
  a conversion observable (a funnel-step rate), not a severity.
- `legal-review` findings often have no repository-readable observable. Its example should use the
  rubric's manual-observation form — naming what is read and by whom.
- Byte headroom: the smallest four (`ux-review` 4,801 B, `legal-review` 5,241 B,
  `conversion-review` 5,309 B, `extended-code-review` 7,536 B) have room to spare. None of the eight
  approaches the target.

#### Test scenarios
- **Unit:** covered by IMPL-7's sweep, which lands in the next round; the `grep -L` in the DoD is
  this card's own in-round check.
- **Integration:** the full unittest suite and the payload budget after the eight edits.

#### Dependencies
- Blocked by: IMPL-1
- Blocks: IMPL-7

---

### IMPL-4: `vault-review` absorbs the section inside the 30 kB target

**Source:** `docs/audits/operator-findings-20260803-1724.md#OP-01`
**Severity/Priority:** ⚠️ medium
**Workstream:** E — vault-review byte budget
**Reasoning tier:** standard

#### Context

`vault-review/SKILL.md` is 29,979 B — 21 B under the 30,000 B target. `CLAUDE.md` already records
this: "the next editorial touch there needs a reviewed exemption or a shrink." IMPL-3's insert is
that touch, roughly 350–450 B of it.

The default is the shrink. `TARGET_EXEMPTIONS` currently holds exactly one entry, granted with a
measurement and a review; minting a second is an operator decision, not an implementation
convenience.

#### What to do

1. Recover at least the insert's size from `vault-review/SKILL.md`, then add the same
   `## Expected effects` section IMPL-3 adds to the other eight.
2. Prefer a genuine trim: redundant restatement of shared rules already in `references/`, worked
   examples that duplicate each other, or prose the area checklist already carries.
3. If instead you move a block to a new on-demand `references/vault-review-*.md`, the block must be
   genuinely **conditional** — read only on a branch the skill names. Moving mandatory content to a
   reference lowers the per-file number and leaves the invocation cost identical; IMPL-9's
   context-budget re-record measures the mandatory path and will expose the difference. State which
   route you took and why.
4. Do not delete an area, a safety rule, or the untrusted-content boundary. `vault-review` audits a
   bot-written corpus; that boundary is load-bearing.
5. If no honest shrink reaches the target, **stop and report**. Do not add a `TARGET_EXEMPTIONS`
   entry — record what you measured, what you considered cutting, and why each cut would lose
   content, and let the operator decide.

Follow the pattern in: `references/skill-byte-budget.md` for what may move and what must stay, and
the `conversion-review` area-file split for the on-demand shape.

#### Scope
- Files: `vault-review/SKILL.md`
- New files: possibly one `references/vault-review-*.md`, only on the conditional route
- Dependencies: none

#### Definition of Done
- [ ] `vault-review/SKILL.md` contains the `## Expected effects` section
- [ ] `python3 tools/skill_payload_budget.py` reports `ok` for `vault-review` (≤ 30,000 B)
- [ ] `TARGET_EXEMPTIONS` is unchanged — still exactly `design-prototype`
- [ ] The implementation notes record the byte delta and which route was taken
- [ ] No area, safety rule, or untrusted-content boundary was removed
- [ ] `python3 -m coverage run --branch -m unittest discover -s tests -t .` passes

#### Edge cases
- The `memory` family ceiling is 59,000 B against `vault-review`'s 53,288 B measured max. A
  conditional move lowers that figure; a trim lowers both. Either is safe, and IMPL-9 re-records.
- `tests/test_skill_payload_budget.py:56` asserts `TARGET_EXEMPTIONS` is exactly
  `["design-prototype"]`. Adding an entry reddens the suite by design — that is the guard doing its
  job, not an obstacle to route around.

#### Test scenarios
- **Unit:** `test_skill_payload_budget.py` unchanged and green.
- **Integration:** `python3 tools/skill_payload_budget.py` exits 0 with no `over-target` line.

#### Dependencies
- Blocked by: IMPL-1
- Blocks: IMPL-7, IMPL-9

---

### IMPL-6: Routing and family registration for the 19th skill

**Source:** `docs/audits/operator-findings-20260803-1724.md#OP-01`
**Severity/Priority:** ⚠️ medium
**Workstream:** F — Skill-behaviour fixtures
**Reasoning tier:** standard

#### Context

`tests/test_skill_behaviour.py` fails on a skill that is neither in a family nor explicitly
unassigned (`test_every_family_and_every_installed_skill_is_accounted_for`), and its false-positive
sweep runs **every** installed skill against **every** brief — so a 19th description is a new
competitor on all 25 existing briefs, not just its own. `false_positive_rule` records why the sweep
is unbounded: a curated forbidden list missed `brain-memory` claiming the full-code-review brief at
0.55 while the suite stayed green.

`outcome-review` belongs to the `delivery` family. Its neighbours in routing are `impl-verify` and
`start-impl` — it consumes a verification report and sits at the tail of the delivery loop — and
`delivery` already carries the paraphrase and Polish briefs the per-family tests require, so no new
family is needed.

#### What to do

1. `tests/fixtures/skill-behaviour/families.json`: add `outcome-review` to `delivery.skills` **and**
   `delivery.evidence_skills`. It emits a lifecycle artifact with stable IDs and a five-field
   Handoff, so it belongs in the evidence set; a member left out needs a `gaps` reason, and there is
   no honest one here.
2. `tests/fixtures/skill-behaviour/routing-briefs.json`: add at least two briefs.
   - One direct brief, `expected: ["outcome-review"]` — phrased as an operator would ask: whether a
     fix that was verified actually achieved what the finding wanted.
   - One `paraphrase: true` brief, built to the `known_limit_rule`: deliberately avoiding the
     skill's own description vocabulary. If it honestly loses, record a `known_limit` with the
     measured winner, its score, the expected owner's score and ratio, and a non-empty reason. Do
     **not** reword it until it passes, and do **not** lower `claim_threshold` — it stays 0.5.
   - Consider one Polish brief; `delivery` already satisfies the per-family requirement, so this is
     optional coverage rather than a gate.
3. **Measure, do not assume.** Run the suite and read the actual scores. Two directions to check:
   - `outcome-review` wins its own briefs;
   - `outcome-review` claims no existing brief above 0.5. The overlap risk is concrete — its
     description will contain *verify*, *implementation*, *finding*, *report*, *review* — and the
     briefs most at risk are `delivery`'s `impl-verify` pair and `review`'s `redo-code-review` brief.
   If it claims one, the fix is the **description** (this card owns `outcome-review/SKILL.md`
   frontmatter for that reason), or a declared per-brief `allowances` entry with a real reason —
   never a threshold change.
4. Update the `measured` block in `routing-briefs.json`: brief counts, paraphrase count,
   `known_limits`, `strongest_competitor_ratio`, `measured_at_commit`, and a note recording what
   this round measured. It is documentation of an honest measurement; a stale block is a quiet lie.
5. If a third family's paraphrase ends up recorded as `known_limit`, the
   `routing_escalation_trigger` in `families.json` fires by its own terms. Do not build the
   model-in-the-loop golden set inside this round — report it as a finding for the operator.

Follow the pattern in: the existing `delivery` paraphrase brief and its `known_limit` object.

#### Scope
- Files: `tests/fixtures/skill-behaviour/families.json`, `tests/fixtures/skill-behaviour/routing-briefs.json`, `outcome-review/SKILL.md` (frontmatter `description:` only, and only if a measured claim forces a reword)
- New files: none
- Dependencies: none

#### Definition of Done
- [ ] `outcome-review` appears in `delivery.skills` and `delivery.evidence_skills`
- [ ] At least one direct brief and one `paraphrase: true` brief name `outcome-review` as expected owner
- [ ] `claim_threshold` is still 0.5 and no global tolerance was added
- [ ] The full `RoutingTests` class passes, including `test_no_skill_outside_the_expected_set_claims_any_brief` across all briefs
- [ ] Any `known_limit` carries measured winner, winner score, expected score, ratio, and a non-empty reason
- [ ] The `measured` block reflects this round's real numbers and commit
- [ ] `python3 -m coverage run --branch -m unittest discover -s tests -t .` passes

#### Edge cases
- The paraphrase loses outright: that is a legitimate recorded outcome, not a failure to fix. Four
  honestly-worded attempts is the precedent set by the existing `delivery` entry.
- A reword to dodge a false claim weakens the real triggers: prefer an `allowances` entry with a
  stated reason over a description that no longer describes the skill.
- `test_every_family_has_a_paraphrase_brief` and `test_every_family_has_a_polish_brief` key on
  families, not skills — both already satisfied by `delivery`. Do not add a family.

#### Test scenarios
- **Unit:** the whole `RoutingTests` class; `test_every_family_and_every_installed_skill_is_accounted_for`; `RequiredEvidenceTests` over the enlarged `delivery` evidence set.
- **Integration:** full suite green with 19 installed skills.

#### Dependencies
- Blocked by: IMPL-5
- Blocks: IMPL-9

---

### IMPL-7: Sweeps that make an omitted expected-effects section and a hollowed skill visible

**Source:** `docs/audits/operator-findings-20260803-1724.md#OP-01`
**Severity/Priority:** ⚠️ medium
**Workstream:** G — Behaviour sweeps
**Reasoning tier:** high

#### Context

Two things in this round can rot silently. A skill added later can ship a `## Findings` template
with no `## Expected effects` — the exact shape of the IMPL-24 failure, where a citation existed and
the obligation it carried did not. And `outcome-review`'s three detection classes with their
measured cases are the anti-ritual substance of the whole change; an ordinary editorial round could
trim them out and nothing would notice.

This repository's standing warning applies with full force here: three times an adversarial
verification found a fix whose guard could not fail — an untested half of a two-sided fix, a sweep
listing only already-clean files, and a fixture merely *shaped* like the failure. All three were
silent: reverting the fix left the suite green.

#### What to do

1. Add a sweep to `tests/test_skill_behaviour.py`: every `SKILL.md` whose text documents a
   `## Findings` heading must also document `## Expected effects`. Derive the skill list from disk,
   never from a literal list — a skill added tomorrow must be covered the moment it exists. Reuse
   `skill_files()` and `documented_shapes()`, which already normalize placeholders.
2. Add a non-vacuity assertion in the same style as
   `test_the_mandatory_path_excludes_conditional_references`: prove the predicate discriminates —
   a probe document with `## Findings` and no `## Expected effects` must be reported, and a probe
   with both must not. Without it, the sweep passes vacuously if the heading detection breaks.
3. Add a sweep pinning `outcome-review/SKILL.md`'s substance: all three detection classes and all
   three measured case identifiers (`CR-38`, `OP-03`, `CR-39`) are present. This is the same
   technique the two `design-prototype` contract suites use to pin material inside named sections,
   and it is what stops the fixtures from being paraphrased away.
4. **Settle every new assertion with a revert probe.** Remove the section from one real skill file,
   confirm the sweep goes red and names that file, restore. Delete one detection class from
   `outcome-review/SKILL.md`, confirm red, restore. Record both probes in the implementation notes.
   A guard nobody has seen fail is not evidence.
5. Update the module docstring's numbered property list to include the new property, in the register
   the existing five use.

Follow the pattern in: the version-display block at `tests/test_skill_behaviour.py:991-1112` —
constants, helper returning one message per offending skill, the sweep, and the non-vacuity test
that removes a display target and asserts the sweep notices.

#### Scope
- Files: `tests/test_skill_behaviour.py`
- New files: none
- Dependencies: none

#### Definition of Done
- [ ] The expected-effects sweep derives its skill list from disk and covers all nine emitting skills plus `outcome-review`
- [ ] A non-vacuity test proves the predicate separates a compliant probe from a non-compliant one
- [ ] The `outcome-review` substance sweep asserts three detection classes and the three measured case IDs
- [ ] Both revert probes were run and recorded: each new sweep was observed failing on a real file, then restored
- [ ] The module docstring lists the new property
- [ ] `python3 -m coverage run --branch -m unittest discover -s tests -t .` passes
- [ ] `python3 -m ruff format --check .`, `python3 -m ruff check .`, `python3 -m mypy` pass

#### Edge cases
- `merge-reviews` and `open-threads` document `## Finding projection`, not `## Findings`, and mint no
  findings. The predicate must key on `## Findings` so they stay out; assert one of them is excluded,
  or the sweep will demand a section from a presentation-only skill.
- `impl-guide` and `start-impl` document cards and card results, not findings — likewise excluded.
- A skill mentioning `## Findings` only in prose rather than as a heading: `documented_shapes` reads
  headings, which is the correct discrimination. Confirm it, rather than assuming it.
- The substance sweep must assert the case identifiers, not full sentences. Pinning prose verbatim
  would block legitimate editing while proving nothing about the content.

#### Test scenarios
- **Unit:** compliant probe passes; non-compliant probe is reported; a projection-only skill is excluded; `outcome-review` with a class removed is reported.
- **Integration:** full suite green; both revert probes reproduced and restored.

#### Dependencies
- Blocked by: IMPL-3, IMPL-4, IMPL-5
- Blocks: IMPL-9

---

### IMPL-8: Nineteen skills in the project documentation

**Source:** `docs/audits/operator-findings-20260803-1724.md#OP-01`
**Severity/Priority:** ⚠️ medium
**Workstream:** H — Documentation counts
**Reasoning tier:** economy

#### Context

Three files state the skill count in prose and one carries the skill map. They are the first thing a
fresh session reads; a stale count teaches the wrong inventory on every future run.

#### What to do

1. `CLAUDE.md:5` — "This repository is an 18-skill, review-driven toolkit" → 19.
2. `CLAUDE.md:92` — "All 18 now do" (the version-display convention) → 19.
3. `CLAUDE.md:143` — "- 18 discovered skills." → 19.
4. `CLAUDE.md` skill map table — add a row: `| outcome-review | verify that a closed finding's
   expected effect actually landed |`. Place it after the `impl-guide / start-impl / impl-verify`
   row; that is where it belongs in the flow.
5. `CLAUDE.md` `## Lifecycle` — one sentence: every emitted finding carries an expected effect
   (`references/review-lifecycle.md`), an inadmissible one is a defect of the finding, and
   `outcome-review` measures it without closing or mutating anything.
6. `AGENTS.md:3` — "an 18-skill, Markdown-first review toolkit" → 19.
7. `README.md` — update any skill inventory or count it carries; the numbered figures live around
   lines 22–23 and 82–90.
8. Leave the quality-gate block untouched. `tests/test_version_consistency.py`
   (`test_every_documented_gate_block_copy_is_identical`) asserts the copies in `CLAUDE.md`,
   `README.md`, `AGENTS.md`, and CI are byte-identical.

#### Scope
- Files: `CLAUDE.md`, `AGENTS.md`, `README.md`
- New files: none
- Dependencies: none

#### Definition of Done
- [ ] `grep -rn "18-skill\|18 discovered" CLAUDE.md AGENTS.md README.md` prints nothing
- [ ] The skill map lists `outcome-review` with a one-line responsibility
- [ ] `CLAUDE.md` `## Lifecycle` states the expected-effect obligation in one sentence
- [ ] The gate block is byte-identical across all copies
- [ ] `python3 -m coverage run --branch -m unittest discover -s tests -t .` passes

#### Edge cases
- `AGENTS.md` must name no literal toolkit semver (`test_agents_md_names_no_literal_toolkit_semver`).
  Change the count, not the version.
- The `## Current state` bullet list also carries the review-area counts; leave them alone — no
  review area changed.

#### Test scenarios
- **Unit:** `tests/test_version_consistency.py` in full.
- **Integration:** the grep in the DoD returns empty.

#### Dependencies
- Blocked by: none
- Blocks: nothing

---

### IMPL-9: Round integration — install, re-record, version, full gate

**Source:** `docs/audits/operator-findings-20260803-1724.md#OP-01`
**Severity/Priority:** ⚠️ medium
**Workstream:** I — Integration
**Reasoning tier:** standard

#### Context

Two measurements in this repository are only valid once every byte-moving edit has landed: the
per-family context budget, and the payload budget. Re-recording early produces a number that is
wrong by the next card. `CLAUDE.md` states the rule for the budget: a **single** re-record after all
`SKILL.md` edits.

This round moves bytes in five places: `references/review-lifecycle.md` (IMPL-1, on the mandatory
path of all five families), eight `SKILL.md` files (IMPL-3), `vault-review/SKILL.md` (IMPL-4), the
new `outcome-review/SKILL.md` (IMPL-5), and possibly a new `references/vault-review-*.md` (IMPL-4).

#### What to do

1. Run `./install.sh` from the repository root. Confirm 19 links per target. Run it from the **main
   checkout**, never a worktree — a `core.symlinks=false` checkout materializes every
   `{skill}/references` symlink as a 13-byte file and the contract test fails 19 times against a
   healthy repository.
2. Re-record `tests/fixtures/skill-behaviour/context-budget.json`, once:
   - Measure each family's real maximum with the suite's own classifier — never a hand estimate.
   - Update `measured_max_bytes`, `measured_max_skill`, and `measured_at_commit` for every family
     that moved. `delivery` gains a member, so re-check whether `start-impl` is still its maximum.
   - Extend each moved family's `rationale` with what grew and why, in the register the existing
     entries use.
   - Raise a `ceiling_bytes` only if a measurement genuinely breaches it, and then only by the
     recorded `headroom_rule` (measured × 1.10, rounded up to the next 1,000 B) with the reason
     written down. `design` has the least headroom: 46,190 B measured against 51,000 B.
3. Run `python3 tools/skill_payload_budget.py`. `TARGET_EXEMPTIONS` must still contain exactly
   `design-prototype`, and no skill may report `over-target`.
4. Bump `version.txt` to `5.8.0` — a new skill and a new contract obligation, both additive. Update
   every copy `tests/test_version_consistency.py` checks, and add a `CHANGELOG.md` entry naming the
   expected-effect contract and `outcome-review`.
5. Run the full gate block from `CLAUDE.md` — Python suite, both coverage floors, `finding_guard.py
   check`, the payload budget, `ruff format --check`, `ruff check`, `mypy`, and `shellcheck`. The
   `design-prototype/tools` Node block is unaffected by this round; run it if anything under
   `design-prototype/` changed, and say so either way.
6. Commit the round's lifecycle artifacts after the check passes, staging no unrelated work.

#### Scope
- Files: `tests/fixtures/skill-behaviour/context-budget.json`, `version.txt`, `CHANGELOG.md`, plus any file carrying a version copy
- New files: none
- Dependencies: none

#### Definition of Done
- [ ] `./install.sh` reports 19 skills linked per target, run from the main checkout
- [ ] `context-budget.json` re-recorded exactly once, with `measured_at_commit` naming this round's tree
- [ ] Every moved family's `rationale` says what grew; every unmoved family is left untouched
- [ ] No `ceiling_bytes` raised without a measured breach and a written reason
- [ ] `python3 tools/skill_payload_budget.py` exits 0 with no `over-target` and no new exemption
- [ ] `version.txt` is `5.8.0`, every copy agrees, `CHANGELOG.md` has the entry
- [ ] The full gate block passes; the Node block's status is stated explicitly
- [ ] `python3 references/finding_guard.py check --root . --base HEAD` passes

#### Edge cases
- `references/review-lifecycle.md` grows on all five mandatory paths at once. If `design` breaches
  51,000 B, the honest first move is to shrink the contract addition, not to raise the ceiling —
  IMPL-1 budgets ~2 kB for exactly this reason.
- `delivery` gains `outcome-review`. If it becomes the family maximum, `measured_max_skill` changes
  and the rationale must say so.
- The version bump touches `AGENTS.md` only if it carries a copy — it must name no literal semver.

#### Test scenarios
- **Unit:** `tests/test_version_consistency.py`, `tests/test_install_contract.py`, `tests/test_skill_payload_budget.py`, `ContextCostTests`.
- **Integration:** the complete gate block, in order, from a clean tree.

#### Dependencies
- Blocked by: IMPL-1, IMPL-3, IMPL-4, IMPL-5, IMPL-6, IMPL-7
- Blocks: nothing

---

## Execution plan

Runtime and workspace mode: resolved at execution time per `references/runtime-execution.md`.
Rounds are composed by tier — one tier per round — then split by file ownership inside each round.
Each agent owns exactly the files listed for it; no path is owned by two agents, and no agent line
carries a tier range.

**Ordering note.** Cheapest-first is overridden by dependencies in one place and one place only:
Round 1 is `economy` and stands alone, but Rounds 2–5 cannot be reordered by price because the
contract (`high`) must precede the templates (`standard`), and the sweeps (`high`) must follow the
templates or they land red. The skill's own rule settles it: a blocker never sits in a later round
than what it blocks.

**Worktree isolation is not used.** A `core.symlinks=false` checkout materializes every
`{skill}/references` symlink as a regular file, so implementation rounds here run in a shared
working directory with disjoint file ownership as the only conflict control.

### Round 1 — `economy` (single agent)
- **Agent 1 — Workstream H: Documentation counts** — IMPL-8 — files: `CLAUDE.md`, `AGENTS.md`, `README.md` — complexity: S — reasoning: economy

### Round 2 — `high` (parallel; after Round 1)
- **Agent 2 — Workstream A: Lifecycle contract** — IMPL-1 — files: `references/review-lifecycle.md` — complexity: M — reasoning: high
- **Agent 3 — Workstream B: Lossless checker** — IMPL-2 — files: `references/finding_guard.py`, `tests/test_finding_guard.py` — complexity: M — reasoning: high
- **Agent 4 — Workstream C: New skill** — IMPL-5 — files: `outcome-review/**` — complexity: L — reasoning: high

### Round 3 — `standard` (parallel; after Round 2)
- **Agent 5 — Workstream D: Emitting templates** — IMPL-3 — files: `extended-code-review/SKILL.md`, `redo-code-review/SKILL.md`, `latest-changes-review/SKILL.md`, `impl-verify/SKILL.md`, `ux-review/SKILL.md`, `product-review/SKILL.md`, `conversion-review/SKILL.md`, `legal-review/SKILL.md` — complexity: M — reasoning: standard
- **Agent 6 — Workstream E: vault-review byte budget** — IMPL-4 — files: `vault-review/SKILL.md`, `references/vault-review-*.md` — complexity: M — reasoning: standard
- **Agent 7 — Workstream F: Skill-behaviour fixtures** — IMPL-6 — files: `tests/fixtures/skill-behaviour/families.json`, `tests/fixtures/skill-behaviour/routing-briefs.json`, `outcome-review/SKILL.md` — complexity: M — reasoning: standard

### Round 4 — `high` (single agent; after Round 3)
- **Agent 8 — Workstream G: Behaviour sweeps** — IMPL-7 — files: `tests/test_skill_behaviour.py` — complexity: M — reasoning: high

### Round 5 — `standard` (single agent; after Round 4)
- **Agent 9 — Workstream I: Integration** — IMPL-9 — files: `tests/fixtures/skill-behaviour/context-budget.json`, `version.txt`, `CHANGELOG.md` — complexity: M — reasoning: standard

### Round 6 (sequential) — Verification handoff
- Full gate block, then `/impl-verify` on this guide in a fresh session.

Every round is single-tier; no round keeps a mixed bundle, so no uplift line is owed.

**IMPL-3 tier note.** Eight files exceeds the `standard` heuristic's ≤3-file bound, but the bound is
a proxy for reasoning depth and there is none here: one identical insert, text specified in IMPL-1,
with a `grep -L` in the DoD as an in-round check and IMPL-7's sweep as the standing guard. Splitting
it into three cards would buy nothing and cost two more agents re-reading the same contract.

**Ownership note for Agent 7.** IMPL-6 owns `outcome-review/SKILL.md`'s `description:` frontmatter
because a measured false claim on an existing brief is repaired by rewording the description. Agent
4 creates that file in Round 2 and does not touch it afterwards, so the rounds keep the ownership
disjoint in time.

| Round | Agents | Cards | Complexity | Reasoning | Dependencies |
|-------|--------|-------|------------|-----------|--------------|
| 1 | 1 | 1 | S | economy | none |
| 2 | 3 | 3 | M–L | high | Round 1 |
| 3 | 3 | 3 | M | standard | Round 2 |
| 4 | 1 | 1 | M | high | Round 3 |
| 5 | 1 | 1 | M | standard | Round 4 |
| 6 | 1 sequential | verification handoff | S | standard | Round 5 |

## Concurrent guides

`docs/impl-guides/code-review-report-v10-impl-guide-20260803-1430-verify-report-20260803-1721-impl-guide-20260803-1740.md`
was committed as `3bb1aa1` while this plan was being written. It is a separate, unrelated round
(`IV-01..IV-03` plus `CR-33`), and it **collides on files with two cards here**:

| That guide's card | Files it owns | Collides with |
|---|---|---|
| `IMPL-2` | `references/finding_guard.py`, `tests/test_finding_guard.py`, `CLAUDE.md` | IMPL-2 (guard + guard tests) and IMPL-8 (`CLAUDE.md`) here |
| `IMPL-3` | `tests/test_finding_guard.py` | IMPL-2 here |

**Do not run the two guides concurrently.** File ownership is the only conflict control in this
repository — worktree isolation is unavailable, as the execution plan notes — and it holds only
within a single guide's rounds. Run one guide to completion, then re-read the other against the
resulting tree: the 1740 round changes `check`'s behaviour on a wedged Git, which IMPL-2 here
extends, and its `CLAUDE.md` edit lands in the same file IMPL-8 renumbers.

Sequencing recommendation: run the 1740 guide first. It is three `standard` cards against a
committed plan, and finishing it removes the collision entirely rather than forcing a merge inside
this round.

## Handoff
- Source: `docs/audits/operator-findings-20260803-1724.md`
- Scope: `docs/audits/operator-findings-20260803-1724.md#OP-01`
- State: `planned`
- Evidence: `uncommitted`
- Next: `/start-impl docs/impl-guides/operator-findings-20260803-1724-impl-guide-20260803-1741.md`
