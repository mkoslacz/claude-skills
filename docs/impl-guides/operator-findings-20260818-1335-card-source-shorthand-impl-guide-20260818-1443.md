# Implementation Guide — checker refs, the wave-dispatch contract, and the report-cell class

**Toolkit version:** 9.0.0
**Source:** `docs/audits/operator-findings-20260818-1335-card-source-shorthand.md`, `docs/audits/operator-findings-20260817-2339-wave-dispatch-and-test-scoping.md`, `docs/audits/operator-findings-20260818-1310-report-cell-class.md`, `docs/audits/operator-findings-20260818-1510-duplicate-full-suite-runs.md`, `docs/impl-guides/code-review-report-v14-impl-guide-20260817-2209-verify-report-20260818-0341.md`
**Generated:** 2026-08-18 14:43:43
**Severity filter:** medium
**Start profile:** default
**Goal doc:** `docs/impl-guides/operator-findings-20260818-1335-card-source-shorthand-impl-guide-20260818-1443-goal.md`
**First guide:** `docs/impl-guides/operator-findings-20260818-1335-card-source-shorthand-impl-guide-20260818-1443.md`
**Parent cycle:** `docs/impl-guides/review-cycle-delivery-20260818-1443.md`

## Scope and triage

Seven cards over eight refs from five ordered source reports. `entry_projection` is `none`; the guide
carries the four roots directly.

**The byte cascade is this guide's hardest constraint and it is measured, not estimated.**

| Budget | Live value | Consequence |
|---|---|---|
| `delivery` ceiling | 96,000 B | — |
| `review-cycle` invocation | 95,891 B | **109 B** left on `references/review-lifecycle.md`, which it reads and which makes it the family maximum |
| `impl-guide` invocation | 95,448 B | 552 B on `references/runtime-execution.md` before `impl-guide` breaches; `review-cycle` does not read that file, so the recorded maximum does not move |
| `start-impl/SKILL.md` | 29,551 B | 449 B under its 30,000 B target |

Any byte added to `references/review-lifecycle.md` moves the delivery family's **measured maximum**,
which `tests/test_skill_behaviour.py` pins against the module constant `DELIVERY_REMEASUREMENT_HISTORY`
and against two rationale prose blocks in `tests/fixtures/skill-behaviour/context-budget.json`.
**No card owns that cascade.** Cards write content only; the integration wave re-measures once and
updates the fixture, the history constant and both rationale blocks together. Three cards fighting
over one constant is how a round goes red on a file nobody owns.

CLAUDE.md ranks the remedies: move detail off the mandatory path **before** recording a new ceiling.
`IMPL-03` therefore lands its contract in a **new on-demand reference**, not in `review-lifecycle.md`.

**Raising a ceiling is permitted where it is justified — operator decision, 2026-08-18.** The ranking
above is a preference, not a prohibition, and this repository has moved a ceiling correctly before
(`IMPL-9`'s +344 B on `references/untrusted-content.md`, where the added text *was* the capability the
card existed to add). A card here may do the same rather than contorting to fit 109 B. What it may
**not** do is move a number without saying where the number came from. Any card that raises the
`delivery` ceiling or adds a `TARGET_EXEMPTIONS` entry MUST record, in its implementation report:

1. **Why the rewrite-in-place route was insufficient** — genuinely, not merely less convenient.
2. **Which family actually bound it**, re-measured live with `invocation_bytes()` and the exact
   command, never copied from this guide.
3. **Why the new number is that number** — what it is derived from and what headroom it leaves. A
   ceiling set to "current usage plus a round number" is the shape to avoid.
4. **What the raise costs the other readers.** The `delivery` ceiling bounds what every delivery-family
   skill loads per invocation; `references/review-lifecycle.md` is read by four of the five family
   maxima, so a byte there is paid on every one of those invocations. Say what the new ceiling means
   for the family with the least remaining headroom after the change.

### What the adversarial pass changed

The external report asks for the parser to learn the abbreviated `Source:` form. Two independent
corpus sweeps (582 artifacts, separate patched builds) agree that teaching it changes **no committed
artifact's ref set** — `analyze()` is identical both ways at 601 findings / 345 cards / 219 open. That
safety claim holds.

The **rule** as first designed does not, and five defects were measured. They are mandatory
amendments in `IMPL-02`, not suggestions. The operator was shown the alternative — fix only the error
message and document the already-supported grouped form, leaving the parser untouched — and chose to
do both cards sequentially, message first.

One correction the cards must not inherit from the source report: **the parser change does not fix
the headline harm.** `open` blanking for the whole repository is a deliberate policy — `main()`
returns 1 before `_print_open` for any error from any artifact — pinned twice with the rationale that
a silent no-op must not read as a closure. The derivation underneath is unaffected. `IMPL-01`'s
message is what turns that failure from unactionable into a thirty-second fix.

---

### IMPL-01: Make the scope error name its cause

**Source:** `docs/audits/operator-findings-20260818-1335-card-source-shorthand.md#OP-02`
**Severity/Priority:** ⚠️ med.
**Workstream:** A — checker diagnostics
**Reasoning tier:** standard

#### Context

`_validate_scope` emits `Handoff Scope exact refs differ: expected {sorted(...)}, got {sorted(...)}` —
two sorted lists of long paths a reader must diff by eye. In the reported incident the **shorter**
list is the "expected" one, so the message blames the correctly-written Scope and never names the
card, the cell, or the unreadable ref. Two independent sessions in the consuming repository each had
to derive the real closed set by hand before they could trust the checker.

#### What to do

Carry the precedence chain as a `(role_label, refs)` pair and print the set **differences** with
origin attribution instead of two full lists. Keep the literal prefix `Handoff Scope exact refs
differ:` — a substring assertion in `tests/test_skill_behaviour.py` depends on it.

Measured target shapes:
- `Scope names {ref}, which no card **Source:** line does`
- `card **Source:** lines name {ref} ({card ID}), which Scope omits`
- `## Finding decisions rows name {ref}, which Scope omits`

#### Scope

- Files: `references/finding_guard.py`, `tests/test_finding_guard.py`
- New files: none

#### Definition of Done

- [ ] The message names the offending ref, the role that names it, and the card ID where the role is
      a card source; it no longer prints two full sorted lists.
- [ ] The literal prefix `Handoff Scope exact refs differ:` survives.
- [ ] Role labels carry singular/plural explicitly. **Do not** derive them with `role.rstrip('s')`.
- [ ] `tests/test_finding_guard.py`'s test that pins the old literal is **updated, not weakened** —
      replace the pinned string with the new one; do not relax it to a substring.
- [ ] A revert probe is specified and its reddened set measured.
- [ ] `python3 -m unittest tests.test_finding_guard tests.test_skill_behaviour` green;
      `python3 references/finding_guard.py check --root . --base HEAD` reports the same counts as at
      emission (601 findings, 345 cards, 219 open).

#### Dependencies
- Blocked by: none
- Blocks: `IMPL-02` (same two files)

---

### IMPL-02: Teach the checker the abbreviated card-source ref, with named refusals

**Source:** `docs/audits/operator-findings-20260818-1335-card-source-shorthand.md#OP-01`
**Severity/Priority:** ❌ crit.
**Workstream:** B — checker ref grammar
**Reasoning tier:** high

#### Context

A card `**Source:**` line abbreviated after the first ref yields **one** source; the rest become bare
IDs planned by nothing, the guide fails `_validate_scope`, and both CLI paths fail closed. The
grouped form `` `path#{A,B}` `` is already expanded for the same contract, so the toolkit teaches the
habit in one place and fails it in another.

#### What to do

Add a backticked continuation form and **refuse** every ambiguous shape. The five amendments below
are measured defects in the first design and are mandatory.

1. **Continuation is `` `#ID` ``, backticked**, `#` immediately after the opening backtick, ID matching
   `FINDING_TOKEN` or `CARD_TOKEN`. Measured: the corpus holds 196 backticked `#ID` tokens and 17
   unbackticked, and all 17 are prose.
2. **Antecedents are `GROUPED_REF` and `BACKTICK_REF` matches only — drop `PLAIN_REF`.** The safety
   argument is "backticks keep prose out", and admitting an unbackticked antecedent contradicts it.
   Measured latent today, but it is the accept-what-should-refuse direction.
3. **Antecedent scope must handle the soft-wrapped `**Source:**` line.** Physical-line scope fails on
   exactly the shape the finding targets: four committed guides already wrap that line, and
   `docs/impl-guides/latest-changes-review-20260815-1511-impl-guide-20260815-1538.md` is a two-full-ref
   wrap — the prime candidate for abbreviation. Either scope to the parsed bullet, **or** keep the
   physical line and add a loud refusal when a continuation opens a line whose previous line ends in
   a ref. Silence here reproduces `OP-01`. Ship a test built on that real committed shape.
4. **Masking must be span-indexed.** `_masked_refs` masks with a global `str.replace`, which has no
   span, so a resolvable `#OP-02` on the Source line also erases a genuinely bare `#OP-02` five lines
   down — measured: `_bare_ids` goes `{'OP-02','IMPL-1'}` → `{'IMPL-1'}`. That is silent loss. Test
   the same token resolvable on one line and bare on another.
5. **A continuation reached from a report whose downgrades span more than one guide REFUSES.**
   `_silent_downgrades` already refuses a bare card ID there, on the stated ground that a card ID is
   unique only within its guide. Do **not** pin the accepting behaviour as correct.
6. **`len(refs) > 1` refuses in `_parse_outcomes`**, matching `_parse_decisions`/`_parse_effects`.
   Without it, `| `g.md#IMPL-01`, `#IMPL-02` | verified |` keeps `refs[0]` and discards IMPL-02's
   outcome silently — a new loss channel shipped by the fix itself.

Zero antecedents resolves nothing and stays a bare ID; that branch is load-bearing and preserves the
existing named refusals. Surface refusals only at `_parse_cards` (prefixed with the card ID) and
`_validate_scope`, via an optional `problems` out-parameter, so the row parsers do not double-report.

#### Scope

- Files: `references/finding_guard.py`, `tests/test_finding_guard.py`, `references/review-lifecycle.md`
- New files: none

**`references/review-lifecycle.md` has 109 B of headroom.** Try trimming first. If the rule genuinely
does not fit, a justified ceiling raise is operator-approved — record the four justifications named in
`## Scope and triage`. Either way, do **not** edit `tests/fixtures/skill-behaviour/context-budget.json`
or `tests/test_skill_behaviour.py`: the integration wave owns the cascade and applies whatever ceiling
this card's report justifies.

#### Definition of Done

- [ ] All six rules above implemented, each branch pinned by its own test: the reported 4-ref line →
      4 refs; grouped antecedent + continuation → 3; no antecedent → stays bare; two distinct
      antecedents → named refusal, unresolved; continuation before any path → unresolved; the real
      wrapped `Source:` shape → resolved or loudly refused, never silently one ref; the same token
      resolvable on one line and bare on another → both correct.
- [ ] A corpus A/B proves `analyze()` is byte-identical before and after: 601 findings, 345 cards,
      219 open, 0 errors. **Re-run it; do not cite this guide's figure.**
- [ ] The multi-guide `IV-nn` acceptance is pinned as a **refusal**, not as correct behaviour.
- [ ] A revert probe is specified with its measured reddened set.
- [ ] `python3 -m unittest tests.test_finding_guard tests.test_foreign_repo_gate tests.test_skill_behaviour tests.test_lightweight_contract tests.test_report_content_contract` green.

#### Dependencies
- Blocked by: `IMPL-01` (same two files)
- Blocks: `IMPL-03` (`references/review-lifecycle.md`)

---

### IMPL-03: State what a project does when the committed artifact is the defect

**Source:** `docs/audits/operator-findings-20260818-1335-card-source-shorthand.md#OP-03`
**Severity/Priority:** ⚠️ med.
**Workstream:** C — lifecycle repair path
**Reasoning tier:** standard

#### Context

A committed guide whose card sources are unreadable has no repair path. It is immutable by contract;
a successor guide restating implemented and verified cards is `BLOCKED` by the competing-histories
rule; and no `## Finding decisions` verb fits, because nothing was rejected, discharged or landed.
A correct, complete delivery finished with its own checker permanently red on a defect nobody there
introduced and nobody there could close.

#### What to do

Write the contract in a **new on-demand reference**, cited from `review-lifecycle.md` by a pointer
short enough to fit its 109 B. CLAUDE.md ranks moving detail off the mandatory path above recording a
new ceiling, and this is detail: only a project hitting the case needs it.

The bar for a **fourth decision verb** is explicitly high — CLAUDE.md records that a new closure word
"need[s] their own measured failure first", and `landed` earned its place that way. **One observed
instance does not clear it.** Prefer stating the case and its named, checkable handling; if the work
argues for a verb anyway, it must carry the same structural tail `landed` does, and the guide records
that as a proposed decision for the operator rather than shipping it.

#### Scope

- Files: `references/review-lifecycle.md` (pointer only)
- New files: `references/committed-artifact-repair.md`

Do not edit the context-budget fixture or `tests/test_skill_behaviour.py`.

#### Definition of Done

- [ ] The new reference states the case, what a project does, and what it must never do (edit the
      committed artifact, or restate verified cards in a successor guide).
- [ ] The handling is **checkable**: a test pins that the reference exists, is cited, and that its
      named rule matches what the guard actually emits. A rule stated in prose that no code reads is
      the class this cycle exists to close — do not add another instance of it.
- [ ] `review-lifecycle.md` grows by ≤ 109 B, or the card justifies a ceiling raise with all four
      recorded justifications and hands the fixture edit to the integrator.
- [ ] No fourth decision verb ships without an operator decision recorded in this conversation.
- [ ] `python3 -m unittest tests.test_finding_guard tests.test_lightweight_contract tests.test_skill_behaviour` green.

#### Dependencies
- Blocked by: `IMPL-02` (`references/review-lifecycle.md`)
- Blocks: nothing

---

### IMPL-04: Prevent a wave dispatched against a base its worktrees do not carry

**Source:** `docs/audits/operator-findings-20260817-2339-wave-dispatch-and-test-scoping.md#OP-01`, `docs/audits/operator-findings-20260817-2339-wave-dispatch-and-test-scoping.md#OP-02`
**Severity/Priority:** ❌ critical
**Workstream:** D — dispatch contract
**Reasoning tier:** high

#### Context

The HEAD precondition detects a stale base **after** dispatch and prescribes only "stop". Measured:
three of four workstreams produced nothing at 547,175 subagent tokens — the second recorded
occurrence, the first being 2026-08-02, whose fix was detection-only. The existing contract test pins
that agents must *look*, and nothing else. Separately, the block `start-impl/SKILL.md` copies verbatim
into every agent prompt tells each agent to run the whole suite, so a wave of N agents runs it N + 1
times; the suite is 985 tests and ~10–28 minutes.

#### What to do

1. **Pre-dispatch verification** by the orchestrator, plus an **authorised recovery**: clean tree and
   HEAD an ancestor of the expected base → fast-forward and proceed; divergent or dirty → stop. Seven
   agents used exactly this recovery successfully in the session that reported the finding.
2. **Move the full-suite obligation**, do not delete it. The copied block requires targeted tests; the
   orchestrator runs the block whole at integration.

Four amendments from the adversarial pass, all mandatory:

- **No denylist.** A four-element phrase list (`all must pass|full test suite|…`) is the exact shape
  `tests/test_lightweight_contract.py` records as `IV-07`, closed by inversion. Derive every imperative
  testing instruction in the copied section and require each to be a member of an approved scoped set,
  with a non-vacuity positive assertion *before* the membership check.
- **Scope the imperative, not only the prohibition.** The copied block's header says its rules apply
  "whether executed by you or by a sub-agent", so an unconditional "run targeted tests" reaches a solo
  orchestrator whose full sweep lives in a section the agent prompt never carries.
- **Pin the verifier carve-out as an agreement** between `start-impl/SKILL.md` and
  `impl-verify/SKILL.md`, not as two independent literal assertions. Leave `impl-verify/SKILL.md`
  unedited. **A fresh verifier must still measure the whole tree — that is what makes it
  independent**, and wording that could be read as scoping a verifier's gates is a worse regression
  than the defect being fixed.
- **Budget:** `references/runtime-execution.md` has **552 B** before `impl-guide` breaches; `review-cycle`
  does not read it, so the recorded maximum does not move. Re-measure live after editing. Do not
  trust any figure in this guide.

#### Scope

- Files: `references/runtime-execution.md`, `start-impl/SKILL.md`, `tests/test_runtime_execution_contract.py`
- New files: none

Do not edit the context-budget fixture, `tests/test_skill_behaviour.py`, or `tools/skill_payload_budget.py`.

#### Definition of Done

- [ ] Pre-dispatch verification and the authorised recovery are both stated, and a test pins **both**
      halves — the existing test pins neither.
- [ ] The copied block requires targeted tests and forbids the whole suite **by inversion**, never by
      a phrase denylist, with a non-vacuity assertion first.
- [ ] The imperative is actor-scoped, so a solo orchestrator is not told to skip its own full sweep.
- [ ] A test asserts `start-impl/SKILL.md` and `impl-verify/SKILL.md` **agree** that a fresh verifier
      measures the whole tree.
- [ ] No literal test count appears in any assertion over a computed subject set.
- [ ] `references/runtime-execution.md` grows by ≤ 552 B, re-measured live with `invocation_bytes()`,
      **or** the card justifies a raise with all four recorded justifications.
- [ ] `start-impl/SKILL.md` stays ≤ 30,000 B, **or** carries a justified `TARGET_EXEMPTIONS` entry
      recorded the same way; `python3 tools/skill_payload_budget.py` rc 0 either way.
- [ ] A revert probe is specified with its measured reddened set.
- [ ] `python3 -m unittest tests.test_runtime_execution_contract tests.test_skill_behaviour tests.test_lightweight_contract` green.

#### Dependencies
- Blocked by: none
- Blocks: `IMPL-05` (`start-impl/SKILL.md`)

---

### IMPL-05: Derive the report's measurable cells as a set, and fail closed on an unclassified one

**Source:** `docs/audits/operator-findings-20260818-1310-report-cell-class.md#OP-01`
**Severity/Priority:** ⚠️ med.
**Workstream:** E — report-cell class
**Reasoning tier:** standard

#### Context

The implementation-report template mandates **27** bullets; roughly half assert something a machine
can check, and exactly two are guarded. Nothing derives the mandated set from the template, so a
twenty-eighth cell arrives unguarded by construction. Five cycles have worked this subject and three
consecutive rounds ended with a fresh verifier finding a different mandated cell untrue.

#### What to do

One guard whose subject set is **derived from `start-impl/SKILL.md`'s template**, which requires every
mandated cell to carry an explicit measurable-or-narrative classification, checks the measurable ones,
and **fails closed with a named message when the template carries a cell no classification covers**.
Subsume the two existing guards; do not replace them.

**The classification must not merely sit next to the guard.** The adversarial pass showed the first
design's classification could be orphaned by a template edit with nothing failing — the same defect
one level up, which is the whole subject. Whatever mechanism you choose, prove by construction that a
template edit cannot leave a cell unclassified and green: add a bullet to the template and show the
named failure.

Land the classification, the fail-closed derivation, and **at least one new cell's checker**. The rest
of the measurable cells may follow in later work.

#### Scope

- Files: `start-impl/SKILL.md`, `tests/test_report_content_contract.py`
- New files: none

#### Definition of Done

- [ ] The mandated set is read from the template with a **line-anchored** reader. A `str.index`
      reader returns 0 here, because `## Card results` occurs earlier in prose — that defect was
      measured while writing the source report.
- [ ] Every mandated cell carries an explicit classification, and an unclassified cell is a **named**
      failure, demonstrated by adding a bullet to the template and showing the message.
- [ ] No literal count or list appears in any assertion over the derived set; floors only.
- [ ] Both existing guards still pass unchanged.
- [ ] At least one additional measurable cell is checked.
- [ ] A revert probe is specified with its measured reddened set.
- [ ] `python3 -m unittest tests.test_report_content_contract tests.test_lightweight_contract tests.test_skill_behaviour` green; `python3 tools/skill_payload_budget.py` rc 0.

#### Dependencies
- Blocked by: `IMPL-04` (`start-impl/SKILL.md`), `IMPL-06` (`tests/test_report_content_contract.py`)
- Blocks: nothing

---

### IMPL-06: Close the residue guard's own edge case

**Source:** `docs/impl-guides/code-review-report-v14-impl-guide-20260817-2209-verify-report-20260818-0341.md#IV-01`
**Severity/Priority:** ⚠️ med.
**Workstream:** F — residue guard repair
**Reasoning tier:** standard

#### Context

`SourceIntegrityGitResidueInImplementationReportsTests` was verified `partial`. Its
`_RESIDUE_COMMAND_SPAN` accepts **any** backtick span as "a command", while the template the same
commit ships mandates the category names in backticks — so a cell reading the template's three field
names with three zeroes and no command passes. The guard is defeated by its own template, and the
module comment asserts the opposite as fact. Independently reproduced by the orchestrator.

#### What to do

Require a command verb in the span. The verifier measured the repair:
`` `(?:git|npm|python3|node)\b[^`]*` ``, the module's own `COMMAND_RESULT` shape — it closes the hole,
keeps both post-rule reports passing, and leaves the 11/11 floors unmoved. Correct the module comment,
which currently states the opposite.

#### Scope

- Files: `tests/test_report_content_contract.py`
- New files: none

#### Definition of Done

- [ ] A cell carrying the template's three field names, three zeroes and no command **narrates**.
- [ ] Both post-rule reports still pass and the pre-rule floors are unmoved.
- [ ] The module comment no longer asserts the closed-over-`0`-alone behaviour as fact.
- [ ] The constructed test's `digit_alone` fixture no longer passes only because it strips backticks.
- [ ] A revert probe is specified with its measured reddened set.
- [ ] `python3 -m unittest tests.test_report_content_contract` green.

#### Dependencies
- Blocked by: none
- Blocks: `IMPL-05` (same test module)

---

### IMPL-07: Run the gate block once, with the round's artifacts already staged

**Source:** `docs/audits/operator-findings-20260818-1510-duplicate-full-suite-runs.md#OP-01`
**Severity/Priority:** ⚠️ medium
**Workstream:** G — single measurement per role
**Reasoning tier:** standard

#### Context

`start-impl/SKILL.md:477` and `impl-verify/SKILL.md:488` both mandate a staged **re-run**. The rule is
right and has caught a real defect — round 1's staged run found five malformed cells inside the
implementation report itself. The word *re-run* is what costs: it presupposes an earlier pass, so
every role executes the documented block twice against what is, apart from its own report, the same
tree.

Measured from this session's own logs: **24 suite runs, 357 minutes**, of which roughly **74 minutes**
is one role measuring the same tree a second time. Each verifier alone spent ~50 minutes on two runs
of 985 tests. The staged run measures a strict superset of the unstaged one, so nothing the first can
catch escapes the second.

#### What to do

State that the block is run **once, with the round's own artifacts already staged**, so the staged
state *is* the measurement state rather than a second pass. Then state the failure path, because that
is where the removed run earns its keep: on a red staged run, unstage the report and re-run to
separate a defect in the report from a defect in the tree. The cost is paid on failure, not on every
success.

Both skills carry the sentence in identical words; keep them identical.

#### Scope

- Files: `start-impl/SKILL.md`, `impl-verify/SKILL.md`
- New files: none

#### Definition of Done

- [ ] Neither skill instructs a role to re-run the suite after a first pass;
      `grep -c 're-run the full test suite' start-impl/SKILL.md impl-verify/SKILL.md` reads `0` for both.
- [ ] Both state the single-run-staged rule, and both state the unstage-and-re-run failure path;
      `grep -cE '\bunstage\b'` reads non-zero for both. **The word boundary matters** — the adjective
      `unstaged` already occurs in both files, so a naive `grep -ci 'unstage'` reads `1` where the
      imperative is absent. That defect was measured while writing the source report.
- [ ] The two sentences stay **byte-identical** across the two skills.
- [ ] **The wording cannot be read as licence for a verifier to measure less than the whole tree.**
      A fresh verifier still measures it once, and that single measurement is what makes verification
      independent; a fix that reads otherwise is a worse regression than the cost it saves. Nothing
      here changes what a wave agent owes, nor what the integrator owes at a wave boundary.
- [ ] `start-impl/SKILL.md` stays ≤ 30,000 B and `impl-verify/SKILL.md` is not pushed over its own
      target; `python3 tools/skill_payload_budget.py` rc 0. **`impl-verify/SKILL.md`'s template line is
      pinned byte-exactly by `tests/test_skill_behaviour.py`** — check what you are allowed to touch
      before editing, and if a pinned line must move, update its test in the same card.
- [ ] A revert probe is specified with its measured reddened set.
- [ ] `python3 -m unittest tests.test_skill_behaviour tests.test_lightweight_contract tests.test_runtime_execution_contract` green.

#### Edge cases

- **This is not `OP-02` of the wave-dispatch report.** That one *moves* an obligation off wave agents;
  this one removes a **duplicate** of one and moves nothing. Do not let the two rewrites collide —
  `IMPL-04` owns `start-impl/SKILL.md`'s copied-executor block, this card owns its report-staging
  paragraph.

#### Dependencies
- Blocked by: `IMPL-04` (`start-impl/SKILL.md`)
- Blocks: nothing

---

## Execution plan

Runtime and workspace mode: resolved at execution time per `references/runtime-execution.md`. Waves
are composed by tier and start profile, then split by file ownership. All waves stay inside this
guide's initial `/start-impl` attempt.

### Guide execution wave 1 — `standard` (parallel)
- **Agent 1 — Workstream A: checker diagnostics** — IMPL-01 — files: `references/finding_guard.py`, `tests/test_finding_guard.py` — complexity: S — reasoning: standard
- **Agent 2 — Workstream F: residue guard repair** — IMPL-06 — files: `tests/test_report_content_contract.py` — complexity: S — reasoning: standard

### Guide execution wave 2 — `high` (parallel; after wave 1)
- **Agent 3 — Workstream B: checker ref grammar** — IMPL-02 — requires: Workstream A — files: `references/finding_guard.py`, `tests/test_finding_guard.py`, `references/review-lifecycle.md` — complexity: L — reasoning: high
- **Agent 4 — Workstream D: dispatch contract** — IMPL-04 — files: `references/runtime-execution.md`, `start-impl/SKILL.md`, `tests/test_runtime_execution_contract.py` — complexity: L — reasoning: high

### Guide execution wave 3 — `standard` (parallel; after wave 2)
- **Agent 5 — Workstream C: lifecycle repair path** — IMPL-03 — requires: Workstream B — files: `references/review-lifecycle.md`, `references/committed-artifact-repair.md` — complexity: M — reasoning: standard
- **Agent 6 — Workstream E: report-cell class** — IMPL-05 — requires: Workstreams D and F — files: `tests/test_report_content_contract.py` — complexity: L — reasoning: standard
- **Agent 7 — Workstream G: single measurement per role** — IMPL-07 — requires: Workstream D — files: `start-impl/SKILL.md`, `impl-verify/SKILL.md` — complexity: S — reasoning: standard

Wave 3 is `standard` after a `high` wave because both its cards are blocked on wave-2 file ownership;
a blocker may never sit in a later wave than the card it blocks, and that rule outranks cheapest-first.

### Guide execution wave 4 (sequential) — Integration
- **The integrator owns the byte cascade, and no card does.** Re-measure every family live with
  `invocation_bytes()`, then update `tests/fixtures/skill-behaviour/context-budget.json`,
  `DELIVERY_REMEASUREMENT_HISTORY` in `tests/test_skill_behaviour.py`, and **both** rationale prose
  blocks — `current_remeasure` and `families.delivery.latest_remeasurement_rationale` — together. The
  moved-family set is **derived** (`"review-lifecycle.md" in {p.name for p in invocation_files(max_skill(f))}`),
  never listed. Also check the hardcoded `measured_max_skill == "review-cycle"` assertion. Where a card
  justified a ceiling raise, the integrator applies **that** number and copies its four justifications
  into the integration record; the integrator never invents a ceiling of its own.
- Run **both** documented gate blocks whole with every new file staged, Node 22 first on `PATH`, each
  Node invocation wrapped in `timeout 900`.
- Execute every card's revert probe as the integrator and record each reddened set by name.

| Guide execution wave | Agents | Cards | Complexity | Reasoning | Start profile | Dependencies |
|-------|--------|-------|------------|-----------|---------------|--------------|
| 1     | 2 | 2 | S | standard | default | none |
| 2     | 2 | 2 | L | high | default | wave 1 |
| 3     | 3 | 3 | L | standard | default | wave 2 |
| 4     | 1 sequential | integration | M | high | default | wave 3 |

## Handoff
- Source: `docs/audits/operator-findings-20260818-1335-card-source-shorthand.md`, `docs/audits/operator-findings-20260817-2339-wave-dispatch-and-test-scoping.md`, `docs/audits/operator-findings-20260818-1310-report-cell-class.md`, `docs/audits/operator-findings-20260818-1510-duplicate-full-suite-runs.md`, `docs/impl-guides/code-review-report-v14-impl-guide-20260817-2209-verify-report-20260818-0341.md`
- Scope: `docs/audits/operator-findings-20260818-1510-duplicate-full-suite-runs.md#OP-01`, `docs/audits/operator-findings-20260818-1335-card-source-shorthand.md#{OP-01,OP-02,OP-03}`, `docs/audits/operator-findings-20260817-2339-wave-dispatch-and-test-scoping.md#{OP-01,OP-02}`, `docs/audits/operator-findings-20260818-1310-report-cell-class.md#OP-01`, `docs/impl-guides/code-review-report-v14-impl-guide-20260817-2209-verify-report-20260818-0341.md#IV-01`
- State: `planned`
- Evidence: `200da33`; two independent corpus sweeps agreeing `analyze()` is unchanged under the proposed parser rule; the byte cascade measured live (`review-cycle` 95,891 B against a 96,000 B ceiling)
- Next: `/start-impl docs/impl-guides/operator-findings-20260818-1335-card-source-shorthand-impl-guide-20260818-1443.md`
