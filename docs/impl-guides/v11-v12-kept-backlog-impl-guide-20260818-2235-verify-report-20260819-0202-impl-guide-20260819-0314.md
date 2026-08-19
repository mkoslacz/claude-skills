# Implementation Guide — the four IVs of the backlog round, and the README floors

**Toolkit version:** 9.0.0
**Source:** `docs/impl-guides/v11-v12-kept-backlog-impl-guide-20260818-2235-verify-report-20260819-0202.md`
**Source:** `docs/audits/code-review-report-v11.md`
**Generated:** 2026-08-19 03:14:00
**Severity filter:** medium
**Start profile:** default
**Goal doc:** `docs/impl-guides/v11-v12-kept-backlog-impl-guide-20260818-2235-goal.md`
**First guide:** `docs/impl-guides/v11-v12-kept-backlog-impl-guide-20260818-2235.md`
**Parent cycle:** `docs/impl-guides/review-cycle-delivery-20260818-2235.md`

## Scope

Five cards. Four carry the `IV-nn` findings the round's independent verification emitted; the fifth
carries a v11 finding the same cycle predicted would close by re-measurement and which the
re-measurement then refused to close.

`IV-04` is a **target IV** — its `Source` names `IMPL-37` — so this guide exists before any further
implementation attempt on the 2235 guide, which is what the lifecycle requires. The other three name
`holistic` and are carded here because they are open at medium in this lineage and because three of
the four are defects of the orchestrator's own implementation report.

### The scope gate this guide fires, and its answer

The 2235 guide stated that `v11#CR-17` would close through a second `/impl-verify` on the
`…-20260805-0805.md` guide, "not through a card here". That re-measurement ran, and it **refused the
upgrade**: `IMPL-9`'s DoD bullet 2 is an either/or and neither branch holds. The prediction was
wrong, measurably, so the ref needs a card. It is in target lineage — `code-review-report-v11.md` is
a source report of this cycle — and the gate is recorded as fired and answered rather than glossed.

### What this guide does not carry

`…-0805-verify-report-20260819-0241.md#IV-01` is 💡 low, below the cycle's `medium` floor, and is the
same class as the already-open report-cell finding. It stays open deliberately.

`v12#CR-26` and `…-1752-verify-report-20260818-2233.md#IV-01` are held open only by `IMPL-05` and
`IMPL-37` of the 2235 guide sitting at `partial`. `IMPL-05`'s remaining DoD bullet was satisfied
verbatim by the 0241 re-measurement, and `IMPL-37`'s is `IV-04` below. Both close through a second
`/impl-verify` on the **2235** guide once this round lands — the documented `partial` → `verified`
path, which this cycle has now used successfully once.

---

### IMPL-01: Give a Node revert probe a legal spelling

**Source:** `docs/impl-guides/v11-v12-kept-backlog-impl-guide-20260818-2235-verify-report-20260819-0202.md#IV-04`
**Severity/Priority:** ⚠️ med.
**Workstream:** A — probe-row contract
**Reasoning tier:** high
**Complexity:** M
**Files:** `tests/test_runtime_execution_contract.py`

#### Context

`IMPL-37` of the previous round widened `NAMED_MEMBER` so a `Reddened (set difference)` cell must
name a backticked token matching `test_[A-Za-z0-9_]+`, optionally dotted or parenthesised. That is
right for Python. A `node --test` title is a free-form sentence — `the ignore guard covers an
explicit --out, not only the implicit default path` — and can never match it. `EMPTY_SET_MARKERS`
admits `—` only for a declared green control. So **a Node-side revert probe with a real, non-empty
reddened set has no legal spelling** in the `## Probe results` table the report template mandates.

This is not hypothetical and it is not a style question. `tools/probe_runner.py` is Python/unittest
only by design; `CLAUDE.md` documents hand-measured Node probes as the correct route and this cycle
measured eight of them that way. The rule was measured on the first report written after the card
landed — the verifier's own: with three Node rows in `## Probe results`,
`python3 -m unittest tests.test_runtime_execution_contract` **failed**.

The pressure the rule creates is toward the two dishonest escapes: write `—` for a set that was not
empty, or fabricate a Python-looking name. That is the class of defect `IMPL-37` exists to prevent,
so the rule as shipped is self-defeating.

#### Definition of done

- `NAMED_MEMBER`'s Python direction is **byte-identical** to what shipped; nothing about a Python row
  changes.
- A second admitted vocabulary covers a `node --test` reddened set, keyed off something the row
  itself carries — the natural anchor is a `Command` cell naming `node --test`. Derive the accepted
  shape from what the Node reporter actually prints rather than listing spellings.
- Both fixtures land, each asserted individually under `subTest`: a Node row naming its reddened test
  titles is **accepted**; a Node row naming none of them is still **rejected**.
- The bare-count control (`14 reddened, 9 predicted`) still flags, and the `mutation-failed:`
  refusal-code cell `IMPL-37` was written for is still rejected. The repair widens the rule without
  narrowing it.
- A revert probe: revert the new vocabulary and confirm the Node-row fixture reddens.
- `python3 -m unittest tests.test_runtime_execution_contract` green.

#### Reading at guide time

```bash
python3 -c "import sys;sys.path.insert(0,'.');import tests.test_runtime_execution_contract as T;t='\`the ignore guard covers an explicit --out\`';print('a node --test title is an admitted member:', bool(T.NAMED_MEMBER.search(t)))"
```

Measured 2026-08-19 on `f908d1c`: `a node --test title is an admitted member: False`

---

### IMPL-02: Make a claimed probe produce a table a third party can re-run

**Source:** `docs/impl-guides/v11-v12-kept-backlog-impl-guide-20260818-2235-verify-report-20260819-0202.md#IV-02`
**Severity/Priority:** ⚠️ med.
**Workstream:** B — report contracts
**Reasoning tier:** high
**Complexity:** M
**Files:** `tests/test_report_content_contract.py`

#### Context

The 2235 round's implementation report carries **no `## Probe results` table**. Six cards require a
revert probe in their own Definition of done — `IMPL-10`, `IMPL-11`, `IMPL-13`, `IMPL-26`, `IMPL-27`,
`IMPL-35` — and two of those require the reddened set to be *recorded*. The report instead asserts in
prose that there were "43 probes, 43 restores verified byte-identical, no `refused`" and points at
each workstream's section of a wave transcript, **which is not a committed artifact**. No third party
can re-run, audit or contradict any of the 43. The verifier could re-run none of them and built six
of its own instead.

Stated fairly, because the verifier did: several cards landed their probe as a permanent in-process
test, which is *better* than a report row —
`test_narrowing_one_declared_range_reddens_the_tiling_check` and
`test_dropping_any_one_dependabot_entry_reddens_the_contract` are in the tree and green. That covers
three of the 43.

#### Definition of done

- A contract test asserts that a tracked `-impl-report-` artifact which **claims** probe evidence
  carries a `## Probe results` table with the template's columns. Derive the subject set from
  `tracked_markdown_records()` narrowed by report-role name shape, exactly as
  `NamedModelInReportsTests` does; assert the invariant, never a literal count.
- "Claims probe evidence" is itself derived, not a fixed phrase list: a report whose text names a
  probe identifier, or a `Reddened` / `revert probe` construction, is in scope. State in the test's
  docstring what makes a report a subject and why.
- The pre-rule corpus is excluded by deriving ancestry against a boundary commit — those reports are
  immutable, so an ungated sweep deadlocks with no legal repair. Any waiver is self-invalidating:
  it fails the day its subject becomes compliant.
- Floors, not equalities, on the derived subject sets, with a message saying the parser has stopped
  matching if a floor is missed.
- A revert probe: weaken the "claims probe evidence" derivation and confirm a real report drops out
  of the subject set and the floor reddens.
- `python3 -m unittest tests.test_report_content_contract` green.

**This card does not retro-fit the 2235 report.** That artifact is committed and immutable. The
missing table is emitted by **this round's own implementation report**, which must carry one row per
probe it runs — and which the new guard will then police.

#### Reading at guide time

```bash
python3 -c "import sys;sys.path.insert(0,'.');import pathlib;t=pathlib.Path('docs/impl-guides/v11-v12-kept-backlog-impl-guide-20260818-2235-impl-report-20260819-0109.md').read_text(encoding='utf-8');print('claims probes:', 'revert probe' in t.lower(), '| carries a Probe results table:', '## Probe results' in t)"
```

Measured 2026-08-19 on `f908d1c`: `claims probes: True | carries a Probe results table: False`

---

### IMPL-03: Make the Goal tuple comparable in every implementation report

**Source:** `docs/impl-guides/v11-v12-kept-backlog-impl-guide-20260818-2235-verify-report-20260819-0202.md#IV-03`
**Severity/Priority:** ⚠️ med.
**Workstream:** B — report contracts
**Reasoning tier:** standard
**Complexity:** S
**Files:** `tests/test_report_content_contract.py`

#### Context

`impl-verify`'s invocation contract requires the guide, the Goal doc and the implementation report to
agree byte-for-byte on a five-value tuple — Goal doc, First guide, Parent cycle, severity floor,
start profile — and to fail closed on missing evidence. The 2235 round's report omitted three of the
five (`First guide`, `Severity floor`, `Start profile`) and carried `Runtime profile: default` in
place of the last, so **only two of five could be compared**. Nothing present contradicted the
package, which is the only reason the verification was not blocked — a fail-closed contract that
happens not to bite is still a contract nobody enforced.

#### Definition of done

- A contract test asserts that a tracked `-impl-report-` artifact carries all five tuple labels.
  Same derived-subject shape as `IMPL-02`; same ancestry gate for the pre-rule corpus; same
  self-invalidating waiver rule; floors rather than equalities.
- The test checks the **labels**, not their values — value agreement is `impl-verify`'s job and
  duplicating it here would put two authorities on one rule.
- A revert probe: drop one label from a report added since the boundary and confirm the guard names
  which label is missing and in which file.
- `python3 -m unittest tests.test_report_content_contract` green.

#### Reading at guide time

```bash
python3 -c "$(printf '%s\n' 'import pathlib' 't=pathlib.Path("docs/impl-guides/v11-v12-kept-backlog-impl-guide-20260818-2235-impl-report-20260819-0109.md").read_text(encoding="utf-8")' 'labels=["Goal doc:","First guide:","Parent cycle:","Severity floor:","Start profile:"]' 'print("tuple labels present:", sum(1 for l in labels if l in t), "of", len(labels), "| missing:", [l for l in labels if l not in t])')"
```

Measured 2026-08-19 on `f908d1c`: `tuple labels present: 2 of 5 | missing: ['First guide:', 'Severity floor:', 'Start profile:']`

---

### IMPL-04: Correct the escaped-pipe figure a shipped test now publishes

**Source:** `docs/impl-guides/v11-v12-kept-backlog-impl-guide-20260818-2235-verify-report-20260819-0202.md#IV-01`
**Severity/Priority:** ⚠️ med.
**Workstream:** C — corpus figure
**Reasoning tier:** standard
**Complexity:** S
**Files:** `tests/test_finding_guard.py`

#### Context

The docstring of `test_a_backslash_does_not_escape_a_pipe_in_a_lifecycle_row` publishes "216 rows in
70 files". The independent verifier measured **225 rows / 71 files / 532 occurrences** raw,
**224 / 70 / 531** with quoted blocks masked, **223 / 69 / 529** counting only body rows of real
tables, and **225 / 71 / 532** through the guard's own `_reader_visible` — identically at `377c5f3`,
`3cdd818` and `25eeead`. The implementation report's "216 of 216 rows whose split changes" comes out
at **225 of 225** when derived by actually diffing `GUARD._cells` against an escape-aware split.

The decisive figure — **1 committed artifact of 602 whose parsed graph changes** — reproduces exactly,
so `IMPL-36`'s withdrawal decision stands and is not in question. What is wrong is a number a test
publishes, which is the worst place for one, because a reader meets it as a measurement.

The implementation report that carries the same figures is committed and immutable and is **not**
edited. The correction lands where a reader of the test will meet it.

#### Definition of done

- The docstring carries the measured figure **and names which reading it uses** — a bare number
  without its reading is what produced four irreconcilable counts in the first place.
- The figure is not typed from this card: re-derive it before writing it, and record the command in
  the implementation report.
- If the count is derivable in-process cheaply, prefer a derivation over a literal; if it is not,
  say in the docstring that the number is a point-in-time measurement and name the commit.
- `python3 -m unittest tests.test_finding_guard` green.

#### Reading at guide time

```bash
python3 -c "import pathlib;t=pathlib.Path('tests/test_finding_guard.py').read_text(encoding='utf-8');print('docstring publishes 216 rows in 70 artifacts:', '216 rows in' in t)"
```

Measured 2026-08-19 on `f908d1c`: `docstring publishes 216 rows in 70 artifacts: True`

---

### IMPL-05: Stop the README publishing floors that are inert

**Source:** `docs/audits/code-review-report-v11.md#CR-17`
**Severity/Priority:** ⚠️ med.
**Workstream:** D — prototype documentation
**Reasoning tier:** standard
**Complexity:** S
**Files:** `design-prototype/tools/README.md`, `design-prototype/tools/test/quality/readme-quality-floors.test.js`

#### Context

`IMPL-9` of the `…-0805` guide was re-measured on 2026-08-19 and **stayed `partial`**, with the
reason measured rather than asserted. Its DoD bullet 2 is an either/or and neither branch holds:

- The README still publishes `64 tests, 62.98% lines, 37.31% branches, 56.76% functions`. The prose
  around them has been repaired — they are now explicitly labelled a one-time historical record and
  the baseline JSON is named as the source of truth — but the numbers are still there.
- And they are **inert**: lowering the enforced floors to exactly those numbers left the quality
  suite at `# tests 38 / # pass 38 / # fail 0`, a set difference of **empty**. The floors section has
  zero commits since `fb089ef`.

So a maintainer can still honour the README's own numbers and lower the real floors to them without
anything going red. That is the harm `CR-17` named, surviving in a narrower form.

#### Definition of done

- One of the two branches is taken and the report says which: delete the historical numbers and
  point at `quality/executable-quality-baseline.json`, **or** make those numbers non-inert by pinning
  them to the enforced floors.
- Whichever is taken, a test in `readme-quality-floors.test.js` fails if the README regains a
  floor-shaped number that the baseline JSON does not carry. Derive the subject from the README text
  and the JSON; assert the invariant, not a count.
- A revert probe measured by hand — this is Node-side, so `tools/probe_runner.py` will refuse it
  `predicted-test-unknown` and that refusal is correct: snapshot, byte-exact payload, scoped command,
  recorded reddened set, restore, `cmp`. Its row goes in `## Probe results`, which is exactly the
  shape `IMPL-01` of this guide makes legal.
- `timeout 900 node --test test/quality/readme-quality-floors.test.js` green, and `npm run lint`
  and `npm run format:check` rc 0.

#### Reading at guide time

```bash
python3 -c "import pathlib;t=pathlib.Path('design-prototype/tools/README.md').read_text(encoding='utf-8');print('README publishes the historical floor numbers:', all(n in t for n in ('64 tests','62.98','37.31','56.76')))"
```

Measured 2026-08-19 on `f908d1c`: `README publishes the historical floor numbers: True`

---

## Execution plan

Four workstreams, each one sequential agent, one guide execution wave. `IMPL-02` and `IMPL-03` share
`tests/test_report_content_contract.py` and are therefore one agent, in that order — `IMPL-02` builds
the derived-subject machinery `IMPL-03` reuses.

| Agent | Workstream | Cards | Tier | Files |
|---|---|---|---|---|
| A | probe-row contract | IMPL-01 | high | `tests/test_runtime_execution_contract.py` |
| B | report contracts | IMPL-02, IMPL-03 | high | `tests/test_report_content_contract.py` |
| C | corpus figure | IMPL-04 | standard | `tests/test_finding_guard.py` |
| D | prototype documentation | IMPL-05 | standard | `design-prototype/tools/README.md`, `test/quality/readme-quality-floors.test.js` |

No two workstreams share a file. Integration runs both documented gate blocks whole over the merged
tree, with Node 22 first on `PATH` for both — and this round has a measured reason to check that:
**on ambient Node 26 the Python suite reports `Ran 1097` instead of `Ran 1102` while still printing
`OK`**, because a class-level skip hides four tests. Treat any count under 1102 as proof Node 22 was
not selected.

### The round's own implementation report is a subject of two of its cards

`IMPL-02` and `IMPL-03` both police implementation reports, and the guard reads `git ls-files`. The
report must therefore be `git add`-staged and the full gate block re-run with it staged, before it is
committed — and it must itself carry the `## Probe results` table and the five tuple labels, or the
round ships a guard its own artifact fails.

### After the wave

Run a second `/impl-verify` on `docs/impl-guides/v11-v12-kept-backlog-impl-guide-20260818-2235.md`,
re-measuring `IMPL-05` and `IMPL-37` against the tree. `IMPL-05`'s remaining bullet was satisfied
verbatim by the 0241 re-measurement; `IMPL-37`'s is `IMPL-01` of this guide. That closes
`v12#CR-26` and `…-1752-verify-report-20260818-2233.md#IV-01`.

## Gates this guide raises

| # | Gate | Card | Question for the operator |
|---|---|---|---|
| 1 | scope | IMPL-05 | `v11#CR-17` was declared out of card scope by the 2235 guide, on the prediction that a re-measurement would close it. The re-measurement refused. Carding it is a scope change, recorded as one. |
| 2 | decision | IMPL-05 | Deleting the historical numbers versus pinning them to the enforced floors is a documentation-policy choice. The card takes either; the report must say which and why. |

## Handoff
- Source: `docs/impl-guides/v11-v12-kept-backlog-impl-guide-20260818-2235-verify-report-20260819-0202.md`, `docs/audits/code-review-report-v11.md`
- Scope: `docs/impl-guides/v11-v12-kept-backlog-impl-guide-20260818-2235-verify-report-20260819-0202.md#IV-04`, `docs/impl-guides/v11-v12-kept-backlog-impl-guide-20260818-2235-verify-report-20260819-0202.md#IV-02`, `docs/impl-guides/v11-v12-kept-backlog-impl-guide-20260818-2235-verify-report-20260819-0202.md#IV-03`, `docs/impl-guides/v11-v12-kept-backlog-impl-guide-20260818-2235-verify-report-20260819-0202.md#IV-01`, `docs/audits/code-review-report-v11.md#CR-17`
- State: `planned`
- Evidence: `f908d1c`; all five readings executed as written on 2026-08-19 — `a node --test title is an admitted member: False`, `claims probes: True | carries a Probe results table: False`, `tuple labels present: 2 of 5`, `docstring publishes 216/70: True`, `README publishes the historical floor numbers: True`
- Next: `/start-impl docs/impl-guides/v11-v12-kept-backlog-impl-guide-20260818-2235-verify-report-20260819-0202-impl-guide-20260819-0314.md`
