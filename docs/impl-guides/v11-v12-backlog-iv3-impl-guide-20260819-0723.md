# Implementation Guide — the delivery pair must agree, and a waiver must identify one finding

**Toolkit version:** 9.0.0
**Source:** `docs/impl-guides/v11-v12-backlog-iv2-impl-guide-20260819-0528-verify-report-20260819-0645.md`
**Source:** `docs/impl-guides/v11-v12-kept-backlog-impl-guide-20260818-2235-verify-report-20260819-0202-impl-guide-20260819-0314-verify-report-20260819-0700.md`
**Generated:** 2026-08-19 07:23:00
**Severity filter:** medium
**Start profile:** default
**Goal doc:** `docs/impl-guides/v11-v12-kept-backlog-impl-guide-20260818-2235-goal.md`
**First guide:** `docs/impl-guides/v11-v12-kept-backlog-impl-guide-20260818-2235.md`
**Parent cycle:** `docs/impl-guides/review-cycle-delivery-20260818-2235.md`

## Scope, and the fact that this is the cycle's last admitted round

Four cards: two ⚠️ medium and two 💡 low. The two lows are carded rather than left below the floor
for a reason stated per card — one is a **target IV** whose `Source` names `IMPL-02`, and the other
sits inside the same anchor as a medium card and would otherwise need a second agent to touch the
same lines a round later.

**This is delivery round 5 of a bound of 5.** The four rounds spent are: the 37-card round
(`…-2235` → `…-0202`), the four-IV round (`…-0314` → `…-0450`), its repair (`…-0314` →
`…-0700`), and the probe-row/waiver round (`…-0528` → `…-0645`). `BOUND` fires in
`begin_implementation_attempt` before a sixth `/start-impl`, so whatever this round does not close is
carried into the cycle's terminal ledger as open work, not attempted again here. The cards below are
sized with that in mind: each is a bounded change with a measured reading, and none opens a new
design question.

---

### IMPL-01: Make both delivery templates say what a probe cell may hold

**Source:** `docs/impl-guides/v11-v12-backlog-iv2-impl-guide-20260819-0528-verify-report-20260819-0645.md#IV-01`
**Severity/Priority:** ⚠️ med.
**Workstream:** A — probe-row contract
**Reasoning tier:** high
**Complexity:** M
**Files:** `impl-verify/SKILL.md`, `tests/test_runtime_execution_contract.py`

#### Context

The previous round taught `start-impl/SKILL.md` that a `Command` cell is the `run-probes` invocation
and a `Reddened` cell the runner's own output, and that a set read from staged artifacts moves with
the index. **It taught only that one file.** `impl-verify/SKILL.md`'s probe prose carries none of
`predicted`, `staged` or `index`, so the exact defect `…-0450.md#IV-01` named is still fully
reachable through the **verification** half of the delivery pair — the template that generates the
probe table of the very report that found this.

The two templates are already required to agree on their column vocabulary: `documented_probe_columns()`
asserts the two headers identical. The round left them agreeing on the columns and disagreeing on
the prose that says what those columns may hold, and `start_impl_probe_template()` reads
`start-impl/SKILL.md` alone.

The implementation report reported this in `## Follow-up`. **A Follow-up paragraph creates no open
ref**, so nothing carried it forward — which is why it is a finding rather than a note, and worth
remembering as a shape: a follow-up that matters must become a finding or it is a wish.

#### Definition of done

- Both clauses land in `impl-verify/SKILL.md`'s `## Probe results` section, saying the same thing as
  `start-impl`'s in that skill's own voice.
- `start_impl_probe_template()` is generalized into a helper **parameterized by skill**, and both new
  rules are asserted over **both** delivery templates — in the same shape `documented_probe_columns()`
  already uses for the headers, so the pair cannot drift again on prose the way it just did.
- **Paid for by a trim, not an exemption.** `impl-verify/SKILL.md` measures 29,985 B against the
  30,000 B target — **15 B of headroom**. The fixture's own `on_failure` ranks "move detail off the
  mandatory path" above "record a new ceiling"; `start-impl` paid the same way one round ago by
  merging a rule stated twice. Find the equivalent and say what you cut.
- The existing header-identity assertion still passes, and the generalization does not weaken it.
- A revert probe per direction: remove the clause from `impl-verify` and confirm the new assertion
  reddens; and confirm the same assertion still reddens for `start-impl`, so the helper is not
  silently checking one file twice.
- `python3 -m unittest tests.test_runtime_execution_contract` green and
  `python3 tools/skill_payload_budget.py` rc 0.

#### Reading at guide time

```bash
python3 -c "$(printf '%s\n' 'import pathlib' 't=pathlib.Path("impl-verify/SKILL.md").read_text(encoding="utf-8")' 'sec=t.rsplit(chr(10)+"## Probe results",1)[1].split(chr(10)+"## ",1)[0]' 'print({w: (w in sec.lower()) for w in ("run-probes","predicted","staged","index")})' 'print("bytes:", len(pathlib.Path("impl-verify/SKILL.md").read_bytes()))')"
```

Measured 2026-08-19 on `10cec82`: `{'run-probes': True, 'predicted': False, 'staged': False, 'index': False}` / `bytes: 29985`

---

### IMPL-02: Read a module-level `test(` as a root, whatever precedes it

**Source:** `docs/impl-guides/v11-v12-kept-backlog-impl-guide-20260818-2235-verify-report-20260819-0202-impl-guide-20260819-0314-verify-report-20260819-0700.md#IV-01`
**Severity/Priority:** ⚠️ med.
**Workstream:** A — probe-row contract
**Reasoning tier:** high
**Complexity:** M
**Files:** `tests/test_runtime_execution_contract.py`

#### Context

`NODE_TITLE_CALL`'s optional `identifier .` prefix **spans a newline**. So a module-level `test(`
preceded by a comment sentence ending in a word and a full stop takes that word as its `receiver` and
is classified a **subtest**. Measured: 353 title sites, **331 classified as roots** and 22 as
subtests, where 351 of them are at column 0 — so roughly **20 real roots the anchor's root half never
reads**, among them `converter-policy.test.js:70` and `readme-quality-floors.test.js:27`.

It is invisible to both floors, because they count files and sites and neither number moves. That is
the interesting half: a guard can be wrong about the *classification* of its subjects while every
count it asserts stays correct.

#### Definition of done

- The receiver prefix cannot span a line break. Derive the fix from what a JavaScript call site
  actually looks like rather than by adding a special case for the comment shape that exposed it.
- The root/subtest split is re-measured after the change and the new numbers recorded. A column-0
  `test(` is a root regardless of what precedes it on earlier lines.
- Add the exact shape that exposed this — a comment sentence ending in a word and a full stop,
  immediately above a module-level `test(` — as a fixture asserted to classify as a **root**.
- A floor or invariant that would have caught this: assert something about the *classification*, not
  only about the counts. The two existing floors did not move, so a third count is not the answer.
- A revert probe naming the tests it reddens.
- `python3 -m unittest tests.test_runtime_execution_contract` green.

#### Reading at guide time

```bash
python3 -c "$(printf '%s\n' 'import sys;sys.path.insert(0,".")' 'import tests.test_runtime_execution_contract as T, subprocess, pathlib' 'files=subprocess.run(["git","ls-files","--"]+list(T.NODE_DISCOVERY_PATHSPECS),capture_output=True,text=True).stdout.split()' 'sites=[]' '[sites.extend(T.node_title_sites(f, pathlib.Path(f).read_text(encoding="utf-8"))) for f in files]' 'roots=[s for s in sites if not s.receiver]' 'print("files:",len(files),"| title sites:", len(sites), "| classified as roots:", len(roots), "| as subtests:", len(sites)-len(roots))')"
```

Measured 2026-08-19 on `10cec82`: `files: 39 | title sites: 353 | classified as roots: 331 | as subtests: 22`

---

### IMPL-03: Stop the anchor over-claiming for a module that throws on load

**Source:** `docs/impl-guides/v11-v12-kept-backlog-impl-guide-20260818-2235-verify-report-20260819-0202-impl-guide-20260819-0314-verify-report-20260819-0700.md#IV-02`
**Severity/Priority:** 💡 low
**Workstream:** A — probe-row contract
**Reasoning tier:** standard
**Complexity:** S
**Files:** `tests/test_runtime_execution_contract.py`

#### Context

`test_every_reddened_set_the_node_runner_can_print_has_a_legal_cell` claims more than it checks: a
file whose module load throws prints as a lone root-level `not ok 1 - broken.test.js`, and a bare
path is refused by the vocabulary — deliberately, pinned by the `converter-policy.js` control.
Nothing ties a `refused` verdict to what a reddened cell may hold.

This is carded below the floor because it lives in the **same anchor** as `IMPL-02` and would
otherwise send a second agent into the same lines a round later. It is the second time in this cycle
a test has been found promising more than it checks; the first was removed rather than renamed, and
the same standard applies.

#### Definition of done

- The claim the test makes matches what it checks. Either the load-failure shape is admitted through
  a stated route, or the test's name and docstring stop covering it and say what covers it instead.
- Whichever is chosen, the `converter-policy.js` bare-path control still refuses — the vocabulary must
  not gain paths as a side effect of admitting a load failure.
- A revert probe.
- `python3 -m unittest tests.test_runtime_execution_contract` green.

#### Reading at guide time

```bash
python3 -c "import sys;sys.path.insert(0,'.');import tests.test_runtime_execution_contract as T;print('a bare module path is an admitted member:', bool(T.NAMED_MEMBER.search('\`broken.test.js\`')) or bool(T.node_title_members('\`broken.test.js\`')))"
```

Measured 2026-08-19 on `10cec82`: `a bare module path is an admitted member: False`

---

### IMPL-04: Make a waiver's finding id identify exactly one finding

**Source:** `docs/impl-guides/v11-v12-backlog-iv2-impl-guide-20260819-0528-verify-report-20260819-0645.md#IV-02`
**Severity/Priority:** 💡 low
**Workstream:** B — waiver shape
**Reasoning tier:** standard
**Complexity:** S
**Files:** `tests/test_report_content_contract.py`

#### Context

This is a **target IV** — its `Source` names `IMPL-02` of the guide that landed the helper — which is
why a low finding is carded rather than left open: a target IV blocks that card's branch until it is
replanned, and leaving it would carry the block into the terminal ledger for no gain.

`IMPL-02` closed the blank-id half of the recorded "unconstrained waiver field" class and left the
other half open. `finding_id` is asserted non-blank, but the downstream check is a plain substring
test, so an id that is not a finding of the named report passes whenever it **prefixes** one that is.
Measured end to end: `docs/audits/code-review-report-v11.md#CR-3` is accepted — the path exists and
`"CR-3" in text` is `True` because that report carries `CR-30`…`CR-39`, while `CR-3` is not one of
its 80 declared findings; it zero-pads to `CR-03`. A truncated or mistyped id is the natural way to
reach this, not a deliberately bogus one.

The precedent is the repository's own, and the card that closed the first half cited it: when this
class was closed for the `row` field the fix was **two-sided** — non-blank *and* "a prefix of exactly
one row, checked over all rows".

#### Definition of done

- The id must identify **exactly one** finding of the named report — matched as an identity against
  the finding-row IDs the report declares, not as a substring — and the check fails when the count is
  not one.
- It stays in the single shared helper (or a companion the same four call sites use), so the fifth
  copy of this guard inherits the fix rather than the gap.
- The `#CR-3`-shaped case joins `WaiverFindingReferenceShapeTests` beside the two subTests already
  there, each under its own `subTest`.
- All four exception maps' current entries still pass — the two non-empty ones carry real historical
  waivers and this card must not invalidate them. Verify that before you assert it.
- A revert probe naming the test it reddens, with its `Command` cell the mandated `run-probes`
  invocation.
- `python3 -m unittest tests.test_report_content_contract` green.

#### Reading at guide time

```bash
python3 -c "$(printf '%s\n' 'import sys;sys.path.insert(0,".")' 'import tests.test_report_content_contract as T, unittest, pathlib' 'class X(unittest.TestCase):' '    def runTest(self): pass' 'x=X()' 'try:' '    r=T.waiver_finding_reference(x,"rec","docs/audits/code-review-report-v11.md#CR-3")' '    text=pathlib.Path(r[0]).read_text(encoding="utf-8")' '    print("a truncated id is accepted:", True, "| by substring:", r[1] in text)' 'except AssertionError as e:' '    print("rejected:", e)')"
```

Measured 2026-08-19 on `10cec82`: `a truncated id is accepted: True | by substring: True`

---

## Execution plan

Two workstreams. `IMPL-01`, `IMPL-02` and `IMPL-03` all write
`tests/test_runtime_execution_contract.py`, so they are one sequential agent in that order —
`IMPL-02` and `IMPL-03` touch the same anchor and `IMPL-01` generalizes the template helper around it.

| Agent | Workstream | Cards | Tier | Files |
|---|---|---|---|---|
| A | probe-row contract | IMPL-01, IMPL-02, IMPL-03 | high | `impl-verify/SKILL.md`, `tests/test_runtime_execution_contract.py` |
| B | waiver shape | IMPL-04 | standard | `tests/test_report_content_contract.py` |

No shared file between workstreams. Integration runs both documented gate blocks whole with Node 22
first on `PATH`; the Python count at this base is **1126** and anything lower means the wrong Node.

Every probe row in this round's implementation report carries the mandated `run-probes` invocation in
its `Command` cell, the runner's own output in its `Reddened` cell, and a statement of what was
staged — the rules this cycle landed two rounds ago, applied to the round that extends them.

## Handoff
- Source: `docs/impl-guides/v11-v12-backlog-iv2-impl-guide-20260819-0528-verify-report-20260819-0645.md`, `docs/impl-guides/v11-v12-kept-backlog-impl-guide-20260818-2235-verify-report-20260819-0202-impl-guide-20260819-0314-verify-report-20260819-0700.md`
- Scope: `docs/impl-guides/v11-v12-backlog-iv2-impl-guide-20260819-0528-verify-report-20260819-0645.md#IV-01`, `docs/impl-guides/v11-v12-kept-backlog-impl-guide-20260818-2235-verify-report-20260819-0202-impl-guide-20260819-0314-verify-report-20260819-0700.md#IV-01`, `docs/impl-guides/v11-v12-kept-backlog-impl-guide-20260818-2235-verify-report-20260819-0202-impl-guide-20260819-0314-verify-report-20260819-0700.md#IV-02`, `docs/impl-guides/v11-v12-backlog-iv2-impl-guide-20260819-0528-verify-report-20260819-0645.md#IV-02`
- State: `planned`
- Evidence: `10cec82`; all four readings executed as written — `{'run-probes': True, 'predicted': False, 'staged': False, 'index': False}` with `bytes: 29985`; `files: 39 | title sites: 353 | classified as roots: 331 | as subtests: 22`; `a bare module path is an admitted member: False`; `a truncated id is accepted: True | by substring: True`
- Next: `/start-impl docs/impl-guides/v11-v12-backlog-iv3-impl-guide-20260819-0723.md`
