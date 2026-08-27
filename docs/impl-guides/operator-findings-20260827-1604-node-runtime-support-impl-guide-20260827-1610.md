# Implementation guide — Node runtime support policy

**Toolkit version:** 12.0.1
**Source:** `docs/audits/operator-findings-20260827-1604-node-runtime-support.md`
**Generated:** 2026-08-27 16:10:02 CEST
**Severity filter:** medium
**Start profile:** default

## Triage notes

All three source findings are `medium`, so the filter admits all three and each becomes a card. No
finding was proposed for rejection, and none is eligible for a `landed` row: each observable was run
at 16:04 and each still returns its emission value.

**Prior cycles on these subjects**, counted before any card was written:

| Subject | Prior cycles | What that cycle changed | What it emitted afterwards |
|---|---|---|---|
| wrong-major handling is a silent skip (`OP-03`) | 1 — `docs/audits/operator-findings-20260819-1044-gate-economy-and-node-pin.md#OP-03`, 2026-08-19 | Made `tests/node_runtime.py` **fail** with `NODE_RUNTIME_WRONG_MAJOR` when `node` is present with the wrong major, and skip only when `node` is absent; added the CI pin. | Nothing further about the subject; that report has zero findings open. |
| the enforced major is narrower than the declared one (`OP-01`) | 1 — `docs/audits/code-review-report-v13.md`, section 10 | Recorded the contradiction as **prose only** — "declares `engines.node: \">=22\"` while its own gate enforces major 22 exactly" — and minted no finding for it. A round that records a subject as prose and declines to card it consumed a cycle, so it is counted here. | No finding; the subject stayed unowned until now. |
| the precondition's recorded cause (`OP-02`) | 0 | — | — |

No arm of the loop gate fires: the highest count is one, no subject has two cycles each emitting a
fresh finding, and no two consecutive cycles changed only this lineage's own artifacts. The `OP-03`
row above is the informative one — the shape this guide applies to the Node suite is the shape that
cycle already established on the Python side, so `IMPL-3` is applying a decided convention rather
than inventing one.

**Related open finding this guide does not address.**
`docs/audits/code-review-report-v13.md#CR-10` is open and adjacent: its first half (a hardcoded
`/opt/homebrew/opt/node@22/bin` prepend that was a silent no-op) is already fixed —
`tests/test_prototype_delivery_handoff_contract.py:485` now calls `resolve_node_22()` — but its
published observable measures the second half, the literal `# pass 15` count assertion, and
re-running that observable now returns `1`, unchanged from emission. It is `💡 low`, so the `medium`
filter excludes it; it stays open and unproposed rather than being folded in here.

## New patterns this guide introduces

| Pattern | Created by | Location | Used by |
|---------|-----------|----------|---------|
| A supported-Node-major set, separate from the coverage measurement contract's single exact major | IMPL-1 | `tests/node_runtime.py`, `design-prototype/tools/quality/run-node-coverage.js` | IMPL-1, IMPL-2, IMPL-3 |

`IMPL-1` defines what "supported" means; `IMPL-2` documents it and `IMPL-3` enforces it in the Node
suite. Both depend on it, which is why they sit in a later wave.

---

### IMPL-1: Separate the runtime floor from the coverage measurement contract

**Source:** `docs/audits/operator-findings-20260827-1604-node-runtime-support.md#OP-01`
**Severity/Priority:** medium
**Workstream:** A — runtime support policy
**Wave:** 1
**Reasoning tier:** high

#### Context

One constraint is doing two jobs. `design-prototype/tools/quality/run-node-coverage.js:19,149`
pins `REQUIRED_NODE_MAJOR = 22` with `===`, and `tests/node_runtime.py:26` reuses the same equality
through `resolve_node_22` — but the Python resolver gates **every** Python-suite `node` shell-out,
not only native coverage. `design-prototype/tools/package.json` meanwhile declares
`engines.node = ">=22"`, a floor, so `npm ci` succeeds on an ordinary host and the next command of
the published block refuses it.

Only one of those jobs is justified by measurement. The ratchet needs one exact major because V8
branch counters drift; the Python suite's shell-outs measure no branch counters at all.

#### Reading at guide time

`python3 -c "import json,re;eng=json.load(open('design-prototype/tools/package.json'))['engines']['node'];src=open('design-prototype/tools/quality/run-node-coverage.js',encoding='utf-8').read()+open('tests/node_runtime.py',encoding='utf-8').read();pin={int(m) for m in re.findall(r'REQUIRED_NODE_MAJOR[ :=]+(\d+)',src)};cand=[22,24,26];floor=int(re.search(r'>=[ ]*(\d+)',eng).group(1));print({'engines':eng,'engines_accepts':[c for c in cand if c>=floor],'gate_accepts':sorted(c for c in cand if c in pin)})"`

Value at emission: `{'engines': '>=22', 'engines_accepts': [22, 24, 26], 'gate_accepts': [22]}`

#### What to do

1. Introduce two named constraints where one exists now: a **supported-major set** for general
   `node` use, agreeing with what `package.json` declares, and a **coverage measurement major**,
   still exactly one value, used only by the native-coverage path.
2. `tests/node_runtime.py` resolves against the supported set. Its resolver name currently encodes a
   version (`resolve_node_22`); rename it so it does not, and update its callers. Keep the existing
   two-way behaviour the 2026-08-19 cycle established — **fail** when `node` is present but
   unsupported, **skip** only when `node` is absent.
3. `run-node-coverage.js` keeps its single-major equality and its
   `NODE_COVERAGE_RUNTIME_UNSUPPORTED` code. Do not rename that error: operator repositories
   generated from the prototype template may match on it.
4. `tests/test_node_runtime_contract.py:213` asserts the constant equals 22. Move it with the
   constant: assert the invariant that the supported set is non-empty and that the coverage major is
   a member of it, rather than restating a literal.
5. Leave the CI pins alone. Pinning one exact major in CI is reproducibility, not a support policy,
   and it stays correct under this change.

Follow the fail-closed shape already in `run-node-coverage.js:145-154`: parse, then decide, with a
named code in the message.

#### Scope
- Files: `tests/node_runtime.py`, `tests/test_node_runtime_contract.py`,
  `design-prototype/tools/quality/run-node-coverage.js`, `design-prototype/tools/package.json`
- New files: none
- Dependencies: none

#### Definition of Done
- [ ] The reader above returns a `gate_accepts` equal to `engines_accepts` for the general path, with the coverage major still a single value
- [ ] `tests/node_runtime.py` fails on a present-but-unsupported `node` and skips only when `node` is absent
- [ ] No identifier in the changed code encodes a version number in its name
- [ ] `NODE_COVERAGE_RUNTIME_UNSUPPORTED` is unchanged as a string
- [ ] `python3 tools/concurrent_test_run.py` green; the four coverage floors, `finding_guard.py check`, `ruff format --check`, `ruff check`, `mypy` each exit 0
- [ ] `npm run test`, `npm run test:coverage`, `npm run lint`, `npm run format:check` each exit 0 on the coverage major

#### Edge cases
- A `node` absent from `PATH` skips rather than fails, and the skip message names absence, not a version.
- A `node` reporting an unparseable version resolves to `None` and is treated as unsupported, not as supported-by-default.
- The coverage path refuses a supported-but-non-measurement major — being in the supported set does not admit a major to the ratchet.
- An EOL major inside the declared floor (25) is not admitted merely because it is numerically above the floor.

#### Test scenarios
- **Unit:** an unsupported present major raises with the named code; an absent `node` skips; an unparseable version string is unsupported rather than accepted.
- **Integration:** the Python suite's `node` shell-outs run to completion under a supported non-coverage major, while `run-node-coverage.js` refuses that same major with `NODE_COVERAGE_RUNTIME_UNSUPPORTED`.

#### Dependencies
- Blocked by: none
- Blocks: IMPL-2, IMPL-3

---

### IMPL-2: State the measured cause, and describe the behaviour IMPL-1 leaves behind

**Source:** `docs/audits/operator-findings-20260827-1604-node-runtime-support.md#OP-02`
**Severity/Priority:** medium
**Workstream:** B — documented precondition
**Wave:** 2
**Reasoning tier:** high

#### Context

`CLAUDE.md:648-649` gives the precondition's cause as "Node 26 changes the `node --test` reporter
contract". That is measurably false: `check-node-coverage.js:96` already strips `ℹ` or `#` and
`:108` accepts either prefix, so both reporters parse today. The real mechanism is recorded in a
file no skill invocation reads — `design-prototype/tools/README.md:84-86`, "later V8 versions can
change branch counters" — and measurement confirms that one: four source files drift downward
between Node 22 and Node 26, and 32 recorded floors sit at exactly zero margin, `build-changelog.js`
landing precisely on its floor.

A wrong cause on the file every invocation reads is what let the constraint stand unexamined, and it
points a reader at a mechanism that would survive any change to the real one.

The gate-block comment `# Node 22 must be on PATH: this suite shells out to node and refuses any
other major.` is a statement of behaviour, and `IMPL-1` makes it false. It is byte-identical across
three published copies plus CI, so it moves in one commit or not at all.

#### Reading at guide time

`python3 -c "import re,subprocess as s;t=s.run(['git','grep','-h','-A2','-F','Node 22 is mandatory','--','CLAUDE.md'],capture_output=True,text=True).stdout;m=re.search(r'Node 26 changes ([^.]+)\.',' '.join(t.split()));print(m.group(1) if m else 'NOT-FOUND')"`

Value at emission: ``the `node --test` reporter contract; select `node@22` on PATH before either suite``

#### What to do

1. Replace the cause in `CLAUDE.md`'s gotcha with the measured one, and say what makes it bite: the
   floors are recorded tight, so a downward drift has nowhere to go. Do not restate any coverage
   percentage in prose — `design-prototype/tools/README.md:130-131` records why a figure copied into
   prose goes stale with nothing to redden.
2. Update the gate-block comments in `CLAUDE.md`, `AGENTS.md` and `README.md` to describe what
   `IMPL-1` implemented, keeping all three byte-identical, and move
   `.github/workflows/tests.yml` with them as the fourth copy.
3. Cross-reference `design-prototype/tools/README.md`'s existing account rather than duplicating it;
   that file already states the mechanism correctly and is not the defect.
4. `handover/SKILL.md:156,182` names "Node 22 first on PATH" as a precondition it prints for the next
   session. Bring it into line with whatever `IMPL-1` makes true.

#### Scope
- Files: `CLAUDE.md`, `AGENTS.md`, `README.md`, `.github/workflows/tests.yml`, `handover/SKILL.md`
- New files: none
- Dependencies: none

#### Definition of Done
- [ ] The reader above no longer returns the reporter-contract claim
- [ ] `test_every_documented_gate_block_copy_is_identical` green, and the CI-copy test that ties `tests.yml` to the other three green
- [ ] No coverage percentage appears in any prose added by this card
- [ ] `design-prototype/tools/README.md`'s existing account is referenced, not duplicated or rewritten
- [ ] The context-budget family maxima are re-read after the edits; a mandatory-path file that moved is recorded or offset

#### Edge cases
- A reader following `CLAUDE.md` alone can state why the coverage major is pinned without opening the tools README.
- The three published copies remain byte-identical after the edit, so the identity test cannot pass by all three drifting together.
- `handover`'s printed precondition matches what the gate actually enforces, so a next session is not told to install a major the gate no longer requires.

#### Test scenarios
- **Unit:** the gate-block copy test fails if any one of the three copies is edited alone.
- **Integration:** the reader above returns the measured mechanism, and the skill-behaviour context-budget test still matches a live re-measure.

#### Dependencies
- Blocked by: IMPL-1
- Blocks: nothing

---

### IMPL-3: Make an unsupported runtime an explicit outcome in the Node suite

**Source:** `docs/audits/operator-findings-20260827-1604-node-runtime-support.md#OP-03`
**Severity/Priority:** medium
**Workstream:** C — Node gate honesty
**Wave:** 2
**Reasoning tier:** standard

#### Context

`design-prototype/tools/test/quality/executable-quality.test.js:33` computes
`NODE_COVERAGE_RUNTIME_SUPPORTED` as an `=== 22` equality and `:775` consumes it as `skip:`, so on
any other major the nested full-suite coverage run is simply not performed and nothing says so.
Measured like-for-like, `npm run test` exits 0 on both majors with `tests 359`, `fail 0`, but Node 22
reports `skipped 5` and Node 26 reports `skipped 6`. "Green" therefore means two different things
depending on which `node` was first on `PATH`.

The convention for this is already decided in this repository: the 2026-08-19 cycle
(`docs/audits/operator-findings-20260819-1044-gate-economy-and-node-pin.md#OP-03`) made the Python
resolver **fail** on a present-but-wrong major and skip only when `node` is absent. This card applies
that same shape on the Node side.

#### Reading at guide time

`python3 -c "import re;t=open('design-prototype/tools/test/quality/executable-quality.test.js',encoding='utf-8').read();print(len(re.findall(r'skip:[^\n]*RUNTIME_SUPPORTED',t)))"`

Value at emission: `1`

#### What to do

1. Replace the runtime-gated `skip:` with an explicit outcome against the coverage major `IMPL-1`
   defines: on an unsupported major the run reports a named non-measurement rather than folding into
   a green summary.
2. Keep the `COVERAGE_INSTRUMENTED` half of the condition as it is — that skip is about avoiding a
   recursive coverage run, not about the runtime, and it legitimately fires on the coverage major too.
3. Whatever shape is chosen, a reader must be able to tell a run that measured coverage from one that
   did not **without counting skips by hand**.

#### Scope
- Files: `design-prototype/tools/test/quality/executable-quality.test.js`
- New files: none
- Dependencies: none

#### Definition of Done
- [ ] The reader above returns `0`
- [ ] A run on an unsupported major is distinguishable from a run on the coverage major without comparing skip counts
- [ ] `COVERAGE_INSTRUMENTED` still suppresses the nested run on the coverage major
- [ ] `npm run test` exits 0 on the coverage major with `fail 0`
- [ ] `npm run lint` and `npm run format:check` exit 0

#### Edge cases
- On the coverage major under instrumentation the nested run is still suppressed, and that suppression reads as deliberate rather than as an unsupported runtime.
- On an unsupported major the run names the runtime as the reason, so the outcome is not attributable to a missing fixture or a failed assertion.
- The distinction survives a change in total test count, so it cannot be read off `tests N` alone.

#### Test scenarios
- **Unit:** with the runtime reported as unsupported, the suite emits the named non-measurement; with it reported as the coverage major and instrumentation off, the nested run is attempted.
- **Integration:** `npm run test` on the coverage major and on an unsupported major produce outputs a reader can tell apart without diffing skip counts.

#### Dependencies
- Blocked by: IMPL-1
- Blocks: nothing

---

## Execution plan

Runtime and workspace mode: resolved at execution time per `references/runtime-execution.md`.
Workstreams are composed by file ownership and dependencies first; the three cards own disjoint
paths. With per-agent model and effort selectors, `IMPL-2` (high) and `IMPL-3` (standard) run as two
agents inside one guide execution wave and create no tier-only boundary. Both depend on `IMPL-1`,
which is what puts them in wave 2 — the dependency, not the tier. All waves are inside this guide's
initial `/start-impl` attempt and no wave alone consumes or increments `delivery_round`.

### Guide execution wave 1 — (sequential)
- **Agent 1 — Workstream A: runtime support policy** — IMPL-1 — files: `tests/node_runtime.py`, `tests/test_node_runtime_contract.py`, `design-prototype/tools/quality/run-node-coverage.js`, `design-prototype/tools/package.json` — complexity: M — reasoning: high

### Guide execution wave 2 — (parallel; after wave 1)
- **Agent 2 — Workstream B: documented precondition** — IMPL-2 — files: `CLAUDE.md`, `AGENTS.md`, `README.md`, `.github/workflows/tests.yml`, `handover/SKILL.md` — requires: Workstream A — complexity: M — reasoning: high
- **Agent 3 — Workstream C: Node gate honesty** — IMPL-3 — files: `design-prototype/tools/test/quality/executable-quality.test.js` — requires: Workstream A — complexity: S — reasoning: standard

### Guide execution wave 3 (sequential) — Integration
- Run the full documented gate block in a venv holding the manifest's exact dev pins with `PYTHONPATH` unset, on the coverage major; then repeat `npm run test` on an unsupported major and confirm the two runs are distinguishable.

| Guide execution wave | Agents | Cards | Complexity | Reasoning | Start profile | Dependencies |
|-------|--------|-------|------------|-----------|---------------|--------------|
| 1     | 1 | 1 | M | high | default | none |
| 2     | 2 | 2 | M | high, standard | default | wave 1 |
| 3     | 1 sequential | integration | M | high | default | wave 2 |

## Handoff
- Source: `docs/audits/operator-findings-20260827-1604-node-runtime-support.md`
- Scope: `docs/audits/operator-findings-20260827-1604-node-runtime-support.md#{OP-01,OP-02,OP-03}`
- State: `planned`
- Evidence: `uncommitted`
- Next: `/start-impl docs/impl-guides/operator-findings-20260827-1604-node-runtime-support-impl-guide-20260827-1610.md`
