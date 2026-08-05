# Implementation guide — the three structural fixes, biased to fail loud

**Source:** `docs/audits/code-review-report-v12.md`
**Generated:** 2026-08-05 10:22
**Severity filter:** operator-selected — 4 refs of 41, chosen for failure mode rather than severity
**Toolkit version:** 5.10.1

## The governing principle for this round

Every previous round asked "is this fix correct for the input the finding showed?" and every one
answered yes. Six criticals later, the class inventory is stable and the sizing is the defect.

So this round optimises a different property: **no silent loss.** Where an input is ambiguous, the
guard must bias toward *refuse / keep open / treat as quoted* rather than *accept / close / treat as
live*. Over-refusing costs a loud error an author can fix in the file they are writing.
Under-refusing costs a finding that closes with nobody watching, which is the one outcome this
toolkit exists to prevent.

That principle is the acceptance test for all three cards. A fix that merely handles the reported
input, without moving the failure mode, has not done this round's job.

## Scope

Three of the 41 v12 findings, plus the guard that was supposed to catch one of them:

- `CR-01` — a multi-token fence info string opens no fence, so quoted text parses as live rows.
- `CR-03` — `--root` below the work-tree root makes two guards compare nothing while `check` prints `ok`.
- `CR-05` — 8 of 10 report templates carry no five-field `## Handoff`, so a report written verbatim
  from them is **inactive**: its findings never enter the graph.
- `CR-15` — the test that is supposed to prove a skill reaches the Handoff contract passes on
  `review-lifecycle.md`'s *quoted example*, so it cannot fail for `CR-05`.

`CR-15` is in scope because `CR-05` without it is a one-round repair: the next template that drops
its Handoff would be invisible again. That is not scope creep, it is the difference between fixing an
instance and closing a class — which is the whole reason this round exists.

The other 37 v12 findings stay open and unplanned, recorded in the audit for a later decision.

### Subject-recurrence counts (Step 1.6)

**Fence — 3 prior cycles on this one function, and this is its fifth finding. Gate fires.**

| Cycle | What it changed | What it emitted afterwards |
|---|---|---|
| 1 | v10 `CR-02` — strip fenced regions at all | v11 `CR-01`: a 4+-space-indented fence stayed visible |
| 2 | the remediation's `IMPL-1` — widen the opener to any indentation | `IV-01` (critical: the widened closer terminated a column-0 fence) and `IV-02` (tabs) |
| 3 | the remediation's second `IMPL-1` — bind the closer to its opener, measure in columns | `IV-02` of the re-measurement (the dedent direction) and now `CR-01` (multi-token info string) |

The operator has been asked about this subject once and chose to keep the hand-rolled matcher. This
round does **not** ask again, because the answer this time is not "patch it again" — it is the bias
above. A fourth cycle that widens one more pattern would be the same mistake; a fourth cycle that
makes every ambiguity resolve toward *quoted* is a different move, and it is the one that ends the
sequence.

**Hollow `ok` — 2 prior instances, both closed, this is the third.** v10 `CR-20` (`--root` that is
not a directory) and v11 `CR-07` (empty `--base`) were each fixed by refusing one specific input.
`CR-03` is a third way to reach the same state. Recorded; the card is written to close the *state*,
not the third input.

**Template vs. its own skill's check — 2 prior instances.** CLAUDE.md records the `impl-verify`
case; v11 `CR-05` hit four templates for the findings-vs-effects rule. `CR-05` here is the same four
plus four more, for the Handoff rule. Recorded.

---

### IMPL-1: Make every fence ambiguity resolve toward "quoted"

**Source:** `docs/audits/code-review-report-v12.md#CR-01`
**Severity/Priority:** ❌ critical
**Workstream:** A — lifecycle guard
**Reasoning tier:** high

#### Context
`FENCE` accepts an opener only when the line is the marker plus **at most one** `\S*` info token. An
ordinary CommonMark fence with a multi-token info string — ` ```markdown example `, ` ```js title="x" `,
` ```diff --git ` — therefore opens no fence, and every line inside the block is handed to the parser
as live lifecycle state. Measured:

    _visible_lines(['```markdown example','## Card verification','```'])
      -> ['```markdown example', '## Card verification']      # must be []

The one-token rule exists for a real reason the docstring states: a wrapped prose line that begins
with backticks (this repository commits such lines) must not open a fence. That rationale is sound;
the rule chosen to serve it is what over-reaches.

Fifth finding on this function across three cycles. Read the recurrence table above.

#### What to do
1. **Adopt the bias explicitly, in code and in the docstring:** where a line could be read either as
   a fence opener or as prose, treat it as an opener. Quoting more text is fail-safe — an artifact
   goes inactive and its findings stay open, loudly. Quoting less is the silent-closure failure this
   function exists to prevent.
2. Accept a multi-token info string. Keep wrapped prose out by a rule that discriminates on
   something prose actually violates — a backtick inside the info string is already forbidden by
   CommonMark for backtick fences, which is a far tighter discriminator than a token count.
3. Preserve everything currently correct: the closer bound to its opener's column, the four-column
   tab stop, same marker character, closer at least as long, unclosed fence swallowing the rest.
4. **Sweep the corpus before and after.** Run the old and new `_visible_lines` over every tracked
   `*.md` and report how many files change visibility and in which direction. A file that *gains*
   visible lines is a red flag; a file that loses them is the fix working. The previous cycle set
   this precedent and it is what caught its own blast radius.

#### Scope
- Files: `references/finding_guard.py`, `tests/test_finding_guard.py`

#### Definition of Done
- [ ] a `## Card verification` table inside ` ```markdown example `, ` ```js title="x" ` and
      ` ```diff --git ` yields `{}` from `parse_artifact`
- [ ] a wrapped prose line beginning with backticks still opens no fence
- [ ] every rule the previous two cycles established still holds, with their tests unchanged
- [ ] the corpus sweep is reported: files changed, and the direction of each change
- [ ] full Python suite green

#### Revert probe
Revert the info-string widening alone. Predict the new multi-token test names. Scope the command to
`tests.test_finding_guard`.

#### Edge cases
- ` ```` ` inside an info string (CommonMark forbids it for backtick fences — use that).
- A tilde fence, where backticks in the info string are legal.
- An info string that is only whitespace.

#### Dependencies
- Blocked by: none · Blocks: nothing

---

### IMPL-2: A gate that compared nothing must not print `ok`

**Source:** `docs/audits/code-review-report-v12.md#CR-03`
**Severity/Priority:** ❌ critical
**Workstream:** A — lifecycle guard
**Reasoning tier:** high

#### Context
`git diff --name-only` and `git status --porcelain` emit **repository-root-relative** paths;
`_discover`/`parse_artifact` produce paths relative to `--root`. When `--root` is below the work-tree
root the namespaces never intersect, so `current.get(path)` is `None` for every changed artifact and
`artifact.path not in changed` is always true. The immutability guard still fires — it resolves
repo-root-relative — but the **silent-downgrade guard and the Handoff guard both compare nothing**,
and `check` prints `ok`. Measured:

    --root base/project  ->  ok (0 findings, 0 cards, 0 open), exit 0
    --root .  (identical content)  ->  ERROR: lifecycle rows require a complete Handoff, exit 1

Reachable from a shipped flow: `open-threads/SKILL.md:30` runs `check --root <root> --base HEAD` for
each operator-named repository root, which need not be a work-tree root.

Third instance of the hollow-`ok` class. The first two were closed by refusing one specific input
each; that is why there is a third.

#### What to do
1. Fix the immediate defect: resolve the work-tree prefix once
   (`git -C <root> rev-parse --show-prefix`) and normalise every `_changed_paths` record into
   `--root`-relative form before comparing. Refusing a non-root `--root` outright is acceptable and
   simpler — say which you chose and why.
2. **Then close the class, which is the point of this card.** Make a vacuous comparison
   unrepresentable as success: `check` should know how many artifacts it compared against the base,
   and a run that compared **zero while active artifacts exist** must not print a bare `ok`. Name
   the number in the output so the operator can see it.
3. Test both: the specific namespace bug, and the general property — construct any other way to make
   the comparison empty and confirm it is refused rather than reported as success.

#### Scope
- Files: `references/finding_guard.py`, `tests/test_finding_guard.py`

#### Definition of Done
- [ ] the downgrade and Handoff fixtures produce the same errors from a subdirectory root as from the top
- [ ] a run that compares zero artifacts while active artifacts exist does not print a bare `ok`
- [ ] `check` reports what it compared
- [ ] the existing `--root` and `--base` refusals still behave as before
- [ ] full Python suite green

#### Revert probe
Two probes, one per half: revert the path normalisation; and revert the non-vacuity assertion.
Predict each one's test names separately — the second is the one that closes the class, and it must
be shown to fail on its own.

#### Edge cases
- `--root` given as an absolute path, a relative path, and through a symlink.
- A repository with no artifacts at all: zero compared is correct there and must stay `ok`.

#### Dependencies
- Blocked by: none · Blocks: nothing

---

### IMPL-3: Give the eight templates their Handoff, and the guard the ability to fail

**Source:** `docs/audits/code-review-report-v12.md#CR-05`
**Source:** `docs/audits/code-review-report-v12.md#CR-15`
**Severity/Priority:** ❌ critical
**Workstream:** B — skill templates and their contract
**Reasoning tier:** high

#### Context
**`CR-05`:** 8 of the 10 findings-emitting skills document a report template with no five-field
`## Handoff`. Four (`extended-code-review`, `redo-code-review`, `product-review`, `vault-review`)
carry a complete report body with no `## Handoff` heading at all; `conversion-review`, `legal-review`
and `ux-review` carry the bare heading with none of the five fields; `latest-changes-review` omits it
from the fence and compensates in prose at Step 6.2. A report written verbatim from any of them is an
**inactive** artifact: its findings never enter the graph, `open` reports 0, `check` exits 0. This is
the first report any of those skills emits on a fresh repository.

**`CR-15` is why nobody noticed.** `test_each_family_carries_the_five_field_handoff` reads
`invocation_text(skill)` — the SKILL.md *plus every mandatory reference* — and matches on raw lines
with no fence stripping. `references/review-lifecycle.md` is on every evidence skill's mandatory path
and quotes the five-field block inside a ```markdown fence, so 8 of 11 evidence skills pass on the
shared reference's **quoted example** — the very text `finding_guard` deliberately ignores. The test
cannot fail for `CR-05`, and its failure message is literally true while the template omits the block.

Fixing the templates without fixing the guard would leave the next dropped Handoff equally invisible.

#### What to do
1. Add the five-field `## Handoff` block to each of the eight documented templates — the same block
   `impl-verify` and `outcome-review` already carry.
2. Drop the `SYNTHESIZED_HANDOFF` fallback in `tests/test_lightweight_contract.py` so
   `DocumentedReportTemplateTests` measures each template **as written** rather than a repaired copy.
   That fallback is why the templates could ship incomplete and still materialise green.
3. Fix `CR-15`'s guard: keep the mandatory-path check, and add a second assertion over the skill's
   **own** text — or over the fenced report template `report_template()` already extracts —
   **fence-stripped**, so a shared reference's quoted example cannot satisfy it.
4. Settle step 3 with a revert probe: deleting the Handoff from `impl-verify`'s template must redden
   the new assertion. If it does not, the new guard has the same defect as the old one.
5. Re-measure the byte budget: eight templates growing moves four families. Report the figures; do
   **not** edit the fixture if another workstream is mid-round — the integrator owns it.

#### Scope
- Files: the eight emitting skills' `SKILL.md`, `tests/test_lightweight_contract.py`,
  `tests/test_skill_behaviour.py`

#### Definition of Done
- [ ] all ten documented report templates carry the complete five-field `## Handoff`
- [ ] a report materialised verbatim from each is an **active** artifact whose findings enter the graph
- [ ] `SYNTHESIZED_HANDOFF` is gone and the templates pass as written
- [ ] deleting a Handoff from any template reddens a named test
- [ ] no family breaches its ceiling; figures reported
- [ ] full Python suite green

#### Revert probe
Two: delete the Handoff from one newly fixed template; and revert the `CR-15` assertion to the
mandatory-path-only form. Predict each one's test names. Scope to the module carrying each.

#### Edge cases
- `latest-changes-review` compensates in prose — decide whether the fence must carry it too, and say
  why. The lifecycle judges the report, not the prose.
- A template that legitimately emits no findings needs no Handoff obligation; state which, if any.

#### Dependencies
- Blocked by: none · Blocks: nothing

---

## Execution plan

Runtime and workspace mode: resolved at execution time per `references/runtime-execution.md`.
One tier, one round. Workstream A is a single sequential owner — both its cards write
`references/finding_guard.py` and `tests/test_finding_guard.py`.

### Round 1 — `high` (parallel)
- **Agent 1 — Workstream A: lifecycle guard** — IMPL-1, IMPL-2 — files:
  `references/finding_guard.py`, `tests/test_finding_guard.py` — complexity: L — reasoning: high
- **Agent 2 — Workstream B: skill templates and their contract** — IMPL-3 — files: the eight emitting
  skills' `SKILL.md`, `tests/test_lightweight_contract.py`, `tests/test_skill_behaviour.py` —
  complexity: L — reasoning: high

`tests/fixtures/skill-behaviour/context-budget.json` is owned by nobody in the round; the integrator
re-measures.

### Round 2 (sequential) — Integration
- Re-measure the budget, run the full documented gate list with the report staged, execute every
  specified revert probe, and run the corpus visibility sweep `IMPL-1` owes.

| Round | Agents | Cards | Complexity | Reasoning | Dependencies |
|---|---|---|---|---|---|
| 1 | 2 | 3 | L | high | none |
| 2 | 1 sequential | integration | M | high | Round 1 |

## Handoff
- Source: `docs/audits/code-review-report-v12.md`
- Scope: `docs/audits/code-review-report-v12.md#CR-01`, `docs/audits/code-review-report-v12.md#CR-03`, `docs/audits/code-review-report-v12.md#CR-05`, `docs/audits/code-review-report-v12.md#CR-15`
- State: `planned`
- Evidence: `uncommitted`
- Next: `/start-impl docs/impl-guides/code-review-report-v12-impl-guide-20260805-1022.md`
