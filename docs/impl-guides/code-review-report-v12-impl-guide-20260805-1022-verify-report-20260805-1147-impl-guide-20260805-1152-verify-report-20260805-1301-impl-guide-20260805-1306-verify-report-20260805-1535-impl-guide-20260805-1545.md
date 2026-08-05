# Implementation guide — one line model, one answer about what a reader sees

**Source:** `docs/impl-guides/code-review-report-v12-impl-guide-20260805-1022-verify-report-20260805-1147-impl-guide-20260805-1152-verify-report-20260805-1301-impl-guide-20260805-1306-verify-report-20260805-1535.md`
**Generated:** 2026-08-05 15:45
**Severity filter:** low — all 18 findings become cards, because four are critical and the rest are
the same two derivation errors repeated in cheaper places
**Toolkit version:** 5.10.1

## What the previous round actually achieved, and what it claimed

It deleted every rule of this repository's own about **fence structure**, and that is real: seven
symbols gone, zero `.splitlines()` AST nodes, `IV-01`/`IV-07` now agreeing with a renderer where the
retired scanner disagreed, and an artifact-level differential over 448 files showing **0**
differences.

It claimed the class closed *by construction*. That claim is false, and the verification measured
both reasons. The guard still owns two rules about **what a reader is shown**: which parsed block
types count as quoted (`IV-02`), and a second entry point that reconstructs the retired line model
from a caller's pre-split list (`IV-01`). Neither is about fence syntax; both decide the same
question the fence rules used to decide.

So this round is not an eighth fence patch. It removes the last two places where the guard answers
"is this line content?" with a rule instead of with the parser.

### Subject-recurrence count (Step 1.6)

Fence *structure*: four cycles, seven findings, closed last round and **not** reopened here — no card
below changes how a fence is recognised. What recurs is a different subject with two prior cycles:
*the guard's own use of the parse result*. Cycle 1 was `IV-05`'s line array, repaired at
`_read_markdown` only. Cycle 2 is now. Two cycles, one fresh finding each, so the operator gate is
**not** tripped — but a third would trip it, and the honest reading is that this subject and the
fence subject were never separate: they were one subject the round split when it fixed the half it
could see.

---

### IMPL-1: Delete the second line model

**Source:** `docs/impl-guides/code-review-report-v12-impl-guide-20260805-1022-verify-report-20260805-1147-impl-guide-20260805-1152-verify-report-20260805-1301-impl-guide-20260805-1306-verify-report-20260805-1535.md#IV-01`
**Source:** `docs/impl-guides/code-review-report-v12-impl-guide-20260805-1022-verify-report-20260805-1147-impl-guide-20260805-1152-verify-report-20260805-1301-impl-guide-20260805-1306-verify-report-20260805-1535.md#IV-15`
**Severity/Priority:** ❌ critical
**Workstream:** A — lifecycle guard
**Reasoning tier:** high

#### Context
`_visible_lines(lines)` takes an already-split list and rejoins it with `"\n"`. Because
`str.splitlines()` discards the separator, the rejoin **substitutes a real CommonMark newline** for
each of the eight breaks CommonMark does not recognise. The retired line model is therefore fully
alive at this entry point — measured 8 for 8: the production path returns `[]` where the helper
returns `['## Handoff']`.

`_visible_lines` has **no caller inside `finding_guard.py`**. Its two callers are
`tests/test_finding_guard.py` (the `IV-01` container regression guard) and
`tests/test_lightweight_contract.py` (the `CR-05` documented-template Handoff gate). That second one
is defeated in production terms: a template whose five Handoff bullets are joined by U+2028 reports
all five fields to the gate while the production parser reads one field and the artifact is
**INACTIVE** — verbatim the failure that gate's message says it exists to prevent.

#### What to do
1. Change `_visible_lines` to take **content**, not a line list, so there is one line model and the
   parser owns it. Update both call sites.
2. If a caller genuinely needs to pass lines, it must pass the parser's own array — but prefer
   removing the need.
3. Fix the module docstring: it currently says `_visible_lines` "only filters indices". It
   constructs a different document, and that sentence is what let this survive review.
4. `IV-15`: the retired-symbol sweep iterates a literal tuple; emptying it leaves that half green.
   Derive the symbol set from something the artifact carries, the way `MEASURED_CASES` was fixed.

#### Scope
- Files: `references/finding_guard.py`, `tests/test_finding_guard.py`, `tests/test_lightweight_contract.py`

#### Definition of Done
- [ ] one line model: no code path reaches a parse whose line array came from `str.splitlines()`
- [ ] the `CR-05` gate rejects a Handoff whose bullets are joined by U+2028 — assert it, because
      today it passes that exact input
- [ ] an assertion compares the helper and the production path on all eight characters
- [ ] `check --root . --base HEAD` still `ok`; **report the open count before and after**
- [ ] full suite green; `ruff`, `mypy` clean

#### Revert probe
Restore the line-list signature. Predict the names; the U+2028 gate test must be among them.

#### Dependencies
- Blocked by: none · Blocks: IMPL-2 (same file, same function neighbourhood)

---

### IMPL-2: Stop deciding what a reader sees with an allowlist

**Source:** `docs/impl-guides/code-review-report-v12-impl-guide-20260805-1022-verify-report-20260805-1147-impl-guide-20260805-1152-verify-report-20260805-1301-impl-guide-20260805-1306-verify-report-20260805-1535.md#IV-02`
**Source:** `docs/impl-guides/code-review-report-v12-impl-guide-20260805-1022-verify-report-20260805-1147-impl-guide-20260805-1152-verify-report-20260805-1301-impl-guide-20260805-1306-verify-report-20260805-1535.md#IV-07`
**Severity/Priority:** ❌ critical
**Workstream:** A — lifecycle guard
**Reasoning tier:** high

#### Context
`QUOTED_BLOCKS = frozenset({"fence", "code_block"})` carries a comment calling these "the two block
types CommonMark shows a reader as code". That is false, and the gap is reachable: a
`## Card verification` table inside an `<!-- -->` HTML block is **visible to the guard** while the
renderer emits no `<h2>` at all. It closes a card from text no reader is ever shown. **25 HTML
comment blocks already sit in `docs/impl-guides/`**, so the shape is native to this corpus rather
than hypothetical.

The principle the round established — do not own a rule the parser can answer — applies here and was
not applied. An `html_block` token's contents are not parsed as Markdown by CommonMark; that is a
fact about the token type, not a judgement call.

`IV-07` belongs with this card because it is the same defect one level up: changing
`MarkdownIt("commonmark")` to `MarkdownIt()` reddens **nothing**, so the preset the whole design
rests on is unpinned while the oracle test hardcodes it.

#### What to do
1. Bring HTML blocks into the quoted set, and rewrite the comment to say what the set actually
   means: block types whose contents CommonMark does not parse as Markdown.
2. **Measure the corpus before and after.** 25 comment blocks exist; if any currently creates
   lifecycle identity, this change removes it. A changed open count is a finding to report, not a
   number to accept silently — say which artifacts moved and why.
3. Consider whether the allowlist should be inverted — derive quoted-ness from the renderer rather
   than from a set of names — and say what you decided. An allowlist that must be extended by hand
   for each new block type is the same shape as the retired scanner, one level up.
4. `IV-07`: assert the preset, or have the oracle read it from the module so the two cannot diverge.

#### Scope
- Files: `references/finding_guard.py`, `tests/test_finding_guard.py`

#### Definition of Done
- [ ] a lifecycle table inside an HTML comment creates no identity, asserted against the renderer
- [ ] the same for `<pre>`, `<script>`, `<style>`, `<textarea>`
- [ ] the open-count delta over this repository is reported with the artifacts that moved
- [ ] changing the preset reddens at least one test
- [ ] full suite green

#### Revert probe
Two: restore the two-element `QUOTED_BLOCKS`, and revert the preset pin. Predict each separately.

#### Dependencies
- Blocked by: IMPL-1 · Blocks: nothing

---

### IMPL-3: Make the reach guards fire off macOS, and close the third route

**Source:** `docs/impl-guides/code-review-report-v12-impl-guide-20260805-1022-verify-report-20260805-1147-impl-guide-20260805-1152-verify-report-20260805-1301-impl-guide-20260805-1306-verify-report-20260805-1535.md#IV-03`
**Source:** `docs/impl-guides/code-review-report-v12-impl-guide-20260805-1022-verify-report-20260805-1147-impl-guide-20260805-1152-verify-report-20260805-1301-impl-guide-20260805-1306-verify-report-20260805-1535.md#IV-09`
**Source:** `docs/impl-guides/code-review-report-v12-impl-guide-20260805-1022-verify-report-20260805-1147-impl-guide-20260805-1152-verify-report-20260805-1301-impl-guide-20260805-1306-verify-report-20260805-1535.md#IV-14`
**Severity/Priority:** ❌ critical
**Workstream:** A — lifecycle guard
**Reasoning tier:** high

#### Context
`IV-03`: the NFD route's regression guard depends on `core.precomposeunicode`, which Git sets at
`init` on macOS and ignores everywhere else. On CI the test passes **without exercising the route** —
a guard that cannot fail on the platform that runs it.

`IV-09`: the `diff.relative=true` route is named in the previous card's DoD and is not closed. A
threshold cannot see it: `ls-files` is unaffected while the changed half empties, so `C == T` holds
by construction.

`IV-14`: the partial-reach message names two causes; a third — an artifact tree Git partially
ignores — reaches the same branch and is misdescribed by it.

#### What to do
1. Construct the normalisation mismatch directly rather than relying on a platform-conditional Git
   option, so the guard fires wherever the suite runs.
2. Close the `diff.relative` route with a mechanism that can see it — normalise the diff paths
   against the worktree prefix, or refuse when the config is set. Say which and why.
3. Name the third cause in the message.

#### Scope
- Files: `references/finding_guard.py`, `tests/test_finding_guard.py`

#### Definition of Done
- [ ] the NFD guard fails without the fix on a platform where `core.precomposeunicode` is unset —
      demonstrate by unsetting it, not by reasoning
- [ ] a test covers `diff.relative=true` and fails without the change
- [ ] the message names all three causes
- [ ] full suite green

#### Revert probe
One per route. The NFD probe must be run with the option unset.

#### Dependencies
- Blocked by: IMPL-2 (same file) · Blocks: nothing

---

### IMPL-4: Derive the uncollected refusal from the invariant it states

**Source:** `docs/impl-guides/code-review-report-v12-impl-guide-20260805-1022-verify-report-20260805-1147-impl-guide-20260805-1152-verify-report-20260805-1301-impl-guide-20260805-1306-verify-report-20260805-1535.md#IV-04`
**Source:** `docs/impl-guides/code-review-report-v12-impl-guide-20260805-1022-verify-report-20260805-1147-impl-guide-20260805-1152-verify-report-20260805-1301-impl-guide-20260805-1306-verify-report-20260805-1535.md#IV-10`
**Severity/Priority:** ❌ critical
**Workstream:** B — probe runner
**Reasoning tier:** high

#### Context
The refusal added last round states the invariant "a set difference is evidence only when both runs
actually executed the suite" and then implements the two shapes the reproduction happened to print.
Both directions are wrong:

- **Under-refusing (`IV-04`):** a run emitting no `Ran N tests` line at all — an absent interpreter,
  a shell error, a segfault, a non-unittest runner — returns `""` and reads as collected. That is the
  most basic member of the class, and it is the case the round's own measured input would have been
  had the command been misspelled rather than the dependency missing.
- **Over-refusing (`IV-10`):** any `unittest.loader._FailedTest` line anywhere in the output refuses
  the run, even when `unittest discover` executed hundreds of tests and one module failed to import.

This card is the round's own defect, introduced by the fix written to close exactly this class. Treat
that as the reason to derive the rule from the invariant this time and to prove each direction
separately.

#### What to do
1. Treat "no recognisable completion line" as uncollected; keep the two named shapes as recognised
   sub-cases rather than as the definition.
2. Make the collapse refusal proportionate — a collapse that does not account for the run is not a
   collapse. Compare against the reported count.
3. The docstring already says which runners are covered. Keep that honesty and extend it.

#### Scope
- Files: `tools/probe_runner.py`, `tests/test_probe_runner.py`

#### Definition of Done
- [ ] a command that produces no completion line is refused, with a test per cause (nonexistent
      interpreter, shell error, non-unittest output)
- [ ] a discover run with one unimportable module among many is **measured**, not refused
- [ ] the existing four uncollected tests still pass
- [ ] the two-direction refusal-vocabulary sweep still holds
- [ ] full suite green

#### Revert probe
One per direction. Neither may redden the same test as the other.

#### Dependencies
- Blocked by: none · Blocks: nothing

---

### IMPL-5: Give the dependency a ceiling and the install instruction a guard

**Source:** `docs/impl-guides/code-review-report-v12-impl-guide-20260805-1022-verify-report-20260805-1147-impl-guide-20260805-1152-verify-report-20260805-1301-impl-guide-20260805-1306-verify-report-20260805-1535.md#IV-06`
**Source:** `docs/impl-guides/code-review-report-v12-impl-guide-20260805-1022-verify-report-20260805-1147-impl-guide-20260805-1152-verify-report-20260805-1301-impl-guide-20260805-1306-verify-report-20260805-1535.md#IV-11`
**Source:** `docs/impl-guides/code-review-report-v12-impl-guide-20260805-1022-verify-report-20260805-1147-impl-guide-20260805-1152-verify-report-20260805-1301-impl-guide-20260805-1306-verify-report-20260805-1535.md#IV-16`
**Severity/Priority:** ⚠️ medium
**Workstream:** C — dependency and install story
**Reasoning tier:** standard

#### Context
The guard imports `markdown_it.rules_block.state_block.StateBlock` and
`markdown_it.rules_core.StateCore` and reads internal `StateBlock` attributes, under
`markdown-it-py>=3` with **no ceiling** — private surface on every skill's mandatory path with no
fallback by design (`IV-06`).

README's install block ships with **no assertion at all** — deleting both additions leaves the suite
green — while the previous implementation report claims "Each addition carries a contract assertion
in the same change" (`IV-11`). The claim is false for one of three; correct it in this round's
report rather than by editing a committed one.

`IV-16`: README says `pip install markdown-it-py` while the guard resolves `python3` from `PATH`.
On this very checkout those are different interpreters, so an operator can follow the instruction
exactly and still have a guard that will not start.

#### What to do
1. Add an upper bound to the dependency, and a test that fails when the private surface the guard
   uses stops resolving — that test is the early warning the ceiling cannot give.
2. Add an assertion that README's install block names the dependency, in a new test module so this
   workstream owns no file another one owns.
3. Change the instruction to `python3 -m pip install markdown-it-py`, and keep `install.sh`'s
   warning consistent with it.

#### Scope
- Files: `README.md`, `pyproject.toml`, `install.sh`
- New files: `tests/test_dependency_contract.py`

#### Definition of Done
- [ ] the dependency carries a ceiling
- [ ] a test names each private attribute the guard reads and fails if one stops resolving
- [ ] deleting README's install-block additions reddens a test
- [ ] `install.sh` and README name the same command
- [ ] full suite green

#### Revert probe
Delete the README additions; predict the new test.

#### Dependencies
- Blocked by: none · Blocks: nothing

---

### IMPL-6: Make the round's own execution rules enforceable

**Source:** `docs/impl-guides/code-review-report-v12-impl-guide-20260805-1022-verify-report-20260805-1147-impl-guide-20260805-1152-verify-report-20260805-1301-impl-guide-20260805-1306-verify-report-20260805-1535.md#IV-12`
**Source:** `docs/impl-guides/code-review-report-v12-impl-guide-20260805-1022-verify-report-20260805-1147-impl-guide-20260805-1152-verify-report-20260805-1301-impl-guide-20260805-1306-verify-report-20260805-1535.md#IV-18`
**Severity/Priority:** ⚠️ medium
**Workstream:** D — execution contract
**Reasoning tier:** standard

#### Context
`IV-18`: three verifying agents ran probes concurrently against one shared working tree and corrupted
each other's measurements — the guard module was observed mutated twice mid-run and one agent's first
suite run reported 40 spurious failures. The tree survived, because `probe_runner`'s restore
invariant held; the measurements did not. `start-impl` already forbids implementing agents from
running probes, which is why this did not happen during implementation — but nothing states the rule
for a round whose agents legitimately re-execute them, which verification does.

`IV-12`: the previous implementation report's probe table carried four columns where the template
mandates seven, and two rows recorded counts where the template requires the set difference and
forbids a total. The template is documented and nothing reads it.

#### What to do
1. State, where the probe contract lives, that probes mutate the working tree and therefore may not
   run concurrently against a shared one — either isolated checkouts or serialised execution. Note
   that isolated **worktrees** are contraindicated in this repository for the recorded symlink
   reason; a `git clone --local` is what the refuting agent actually used successfully.
2. Give the seven-column probe table an assertion, so a report that emits four columns fails rather
   than being noticed by a reader.
3. Both additions are text on a mandatory path — size them against the live family headroom and
   re-measure the budget fixture after the edit.

#### Scope
- Files: `references/review-lifecycle.md` or `references/runtime-execution.md` (choose and say why),
  `tests/test_lightweight_contract.py` is **owned by workstream A** — put the new assertion in
  `tests/test_runtime_execution_contract.py` instead
- Files: `tests/test_runtime_execution_contract.py`

#### Definition of Done
- [ ] the concurrency rule is stated once, in the file that owns the probe contract
- [ ] deleting either addition reddens a test — this is the sixth guard shape and the round that
      emitted `IV-18` shipped two instances of it
- [ ] the context-budget fixture is re-measured and rewritten if a family moved
- [ ] full suite green; `python3 tools/skill_payload_budget.py` clean

#### Revert probe
One per addition.

#### Dependencies
- Blocked by: none · Blocks: nothing

---

### IMPL-7: Give the two remaining vacuous guards their subjects

**Source:** `docs/impl-guides/code-review-report-v12-impl-guide-20260805-1022-verify-report-20260805-1147-impl-guide-20260805-1152-verify-report-20260805-1301-impl-guide-20260805-1306-verify-report-20260805-1535.md#IV-05`
**Source:** `docs/impl-guides/code-review-report-v12-impl-guide-20260805-1022-verify-report-20260805-1147-impl-guide-20260805-1152-verify-report-20260805-1301-impl-guide-20260805-1306-verify-report-20260805-1535.md#IV-08`
**Source:** `docs/impl-guides/code-review-report-v12-impl-guide-20260805-1022-verify-report-20260805-1147-impl-guide-20260805-1152-verify-report-20260805-1301-impl-guide-20260805-1306-verify-report-20260805-1535.md#IV-17`
**Severity/Priority:** ⚠️ medium
**Workstream:** A — lifecycle guard
**Reasoning tier:** standard

#### Context
`IV-05`: `test_the_seven_recorded_payloads_all_agree_with_the_renderer` — the one guard the round
designates as carrying the teeth — passes with its dict emptied. Today's eight fixtures do bite, so
this is a trap for the next edit rather than a live hole; it is still the exact shape CLAUDE.md
records five times. Its docstring says seven where the dict holds eight.

`IV-08`: the corpus sweep short-circuits on `if not titles: continue`, asserting on 203 of 448
tracked files, and compares `<h2>` counts for six heading texts rather than the visible-line set.

`IV-17`: `quoted.setdefault(index, start)` → `quoted[index] = start` reddens nothing, so the
docstring's claim about nested ranges is unguarded.

#### What to do
1. Assert each iterated constant against something derived from the artifact, in both directions, so
   trimming an entry fails and adding a fixture without recording its expected outcome fails too.
2. Widen the corpus sweep to compare the visible-line set, and floor the skipped count so it cannot
   silently narrow.
3. Add a nested-range fixture, or state in the code that the branch is defensive and why.
4. Fix the seven/eight discrepancy in the docstring.

#### Scope
- Files: `tests/test_finding_guard.py`, `references/finding_guard.py`

#### Definition of Done
- [ ] emptying either iterated constant fails its test
- [ ] the corpus sweep's asserted subject count is floored and reported
- [ ] the nesting branch is either guarded or documented as defensive
- [ ] full suite green

#### Revert probe
Empty each constant in turn; each must redden its own test and no other.

#### Dependencies
- Blocked by: IMPL-3 (same files) · Blocks: nothing

---

## Triage notes

`IV-13` — the previous guide's `IMPL-2` cites a finding about a missing implementation report rather
than the reach rule it repairs. That guide is committed and immutable, so there is nothing to edit
and **no card can close this finding**. It is therefore not in this guide's Scope and **stays open**;
the lossless check refused an earlier draft that listed it there, which is the check working. What
this guide can do about it, it does: `IMPL-3` cites the reach findings directly, so the same mistake
is not repeated forward.

Whether `IV-13` is worth carrying as permanent open work or should be closed by a
`## Finding decisions` row is an operator call, not this skill's. No rejection is written here.
Every other finding became a card.

## Execution plan

Runtime and workspace mode: resolved at execution time per `references/runtime-execution.md`.
**No agent runs a revert probe** — `start-impl` already requires that probes are specified and never
executed by the implementer, and `IV-18` is what that rule prevents. The orchestrator executes every
probe serially at integration, in a shared tree with no agent running.

Workstream A owns `references/finding_guard.py` and `tests/test_finding_guard.py` and must run
**sequentially within itself** — four of its cards touch the same function neighbourhood.

### Round 1 — `standard` (parallel)
- **Agent 1 — Workstream C: dependency and install story** — IMPL-5 — files: `README.md`,
  `pyproject.toml`, `install.sh`, `tests/test_dependency_contract.py` — complexity: S — reasoning: standard
- **Agent 2 — Workstream D: execution contract** — IMPL-6 — files: `references/runtime-execution.md`,
  `references/review-lifecycle.md`, `tests/test_runtime_execution_contract.py` — complexity: S —
  reasoning: standard

### Round 2 — `high` (parallel; after Round 1)
- **Agent 3 — Workstream A: lifecycle guard** — IMPL-1, then IMPL-2, then IMPL-3, then IMPL-7 —
  files: `references/finding_guard.py`, `tests/test_finding_guard.py`,
  `tests/test_lightweight_contract.py` — complexity: L — reasoning: high (resolved from high+standard;
  `IMPL-7` pays the uplift, and the round boundary a split would have cost is not worth paying for
  three assertions in files the same agent is already rewriting)
- **Agent 4 — Workstream B: probe runner** — IMPL-4 — files: `tools/probe_runner.py`,
  `tests/test_probe_runner.py` — complexity: M — reasoning: high

### Round 3 (sequential) — Integration
- Full documented gate list, every revert probe executed serially by the orchestrator, the
  open-count delta from `IMPL-2` reported with the artifacts that moved, the budget fixture
  re-measured, and CLAUDE.md updated — its fence gotcha's prediction fired and should say so.

| Round | Agents | Cards | Complexity | Reasoning | Dependencies |
|---|---|---|---|---|---|
| 1 | 2 parallel | 2 | S | standard | none |
| 2 | 2 parallel | 5 | L | high | Round 1 |
| 3 | 1 sequential | integration | M | high | Round 2 |

## Handoff
- Source: `docs/impl-guides/code-review-report-v12-impl-guide-20260805-1022-verify-report-20260805-1147-impl-guide-20260805-1152-verify-report-20260805-1301-impl-guide-20260805-1306-verify-report-20260805-1535.md`
- Scope: `docs/impl-guides/code-review-report-v12-impl-guide-20260805-1022-verify-report-20260805-1147-impl-guide-20260805-1152-verify-report-20260805-1301-impl-guide-20260805-1306-verify-report-20260805-1535.md#IV-01`, `docs/impl-guides/code-review-report-v12-impl-guide-20260805-1022-verify-report-20260805-1147-impl-guide-20260805-1152-verify-report-20260805-1301-impl-guide-20260805-1306-verify-report-20260805-1535.md#IV-02`, `docs/impl-guides/code-review-report-v12-impl-guide-20260805-1022-verify-report-20260805-1147-impl-guide-20260805-1152-verify-report-20260805-1301-impl-guide-20260805-1306-verify-report-20260805-1535.md#IV-03`, `docs/impl-guides/code-review-report-v12-impl-guide-20260805-1022-verify-report-20260805-1147-impl-guide-20260805-1152-verify-report-20260805-1301-impl-guide-20260805-1306-verify-report-20260805-1535.md#IV-04`, `docs/impl-guides/code-review-report-v12-impl-guide-20260805-1022-verify-report-20260805-1147-impl-guide-20260805-1152-verify-report-20260805-1301-impl-guide-20260805-1306-verify-report-20260805-1535.md#IV-05`, `docs/impl-guides/code-review-report-v12-impl-guide-20260805-1022-verify-report-20260805-1147-impl-guide-20260805-1152-verify-report-20260805-1301-impl-guide-20260805-1306-verify-report-20260805-1535.md#IV-06`, `docs/impl-guides/code-review-report-v12-impl-guide-20260805-1022-verify-report-20260805-1147-impl-guide-20260805-1152-verify-report-20260805-1301-impl-guide-20260805-1306-verify-report-20260805-1535.md#IV-07`, `docs/impl-guides/code-review-report-v12-impl-guide-20260805-1022-verify-report-20260805-1147-impl-guide-20260805-1152-verify-report-20260805-1301-impl-guide-20260805-1306-verify-report-20260805-1535.md#IV-08`, `docs/impl-guides/code-review-report-v12-impl-guide-20260805-1022-verify-report-20260805-1147-impl-guide-20260805-1152-verify-report-20260805-1301-impl-guide-20260805-1306-verify-report-20260805-1535.md#IV-09`, `docs/impl-guides/code-review-report-v12-impl-guide-20260805-1022-verify-report-20260805-1147-impl-guide-20260805-1152-verify-report-20260805-1301-impl-guide-20260805-1306-verify-report-20260805-1535.md#IV-10`, `docs/impl-guides/code-review-report-v12-impl-guide-20260805-1022-verify-report-20260805-1147-impl-guide-20260805-1152-verify-report-20260805-1301-impl-guide-20260805-1306-verify-report-20260805-1535.md#IV-11`, `docs/impl-guides/code-review-report-v12-impl-guide-20260805-1022-verify-report-20260805-1147-impl-guide-20260805-1152-verify-report-20260805-1301-impl-guide-20260805-1306-verify-report-20260805-1535.md#IV-12`, `docs/impl-guides/code-review-report-v12-impl-guide-20260805-1022-verify-report-20260805-1147-impl-guide-20260805-1152-verify-report-20260805-1301-impl-guide-20260805-1306-verify-report-20260805-1535.md#IV-14`, `docs/impl-guides/code-review-report-v12-impl-guide-20260805-1022-verify-report-20260805-1147-impl-guide-20260805-1152-verify-report-20260805-1301-impl-guide-20260805-1306-verify-report-20260805-1535.md#IV-15`, `docs/impl-guides/code-review-report-v12-impl-guide-20260805-1022-verify-report-20260805-1147-impl-guide-20260805-1152-verify-report-20260805-1301-impl-guide-20260805-1306-verify-report-20260805-1535.md#IV-16`, `docs/impl-guides/code-review-report-v12-impl-guide-20260805-1022-verify-report-20260805-1147-impl-guide-20260805-1152-verify-report-20260805-1301-impl-guide-20260805-1306-verify-report-20260805-1535.md#IV-17`, `docs/impl-guides/code-review-report-v12-impl-guide-20260805-1022-verify-report-20260805-1147-impl-guide-20260805-1152-verify-report-20260805-1301-impl-guide-20260805-1306-verify-report-20260805-1535.md#IV-18`
- State: `planned`
- Evidence: `uncommitted`
- Next: `/start-impl docs/impl-guides/code-review-report-v12-impl-guide-20260805-1022-verify-report-20260805-1147-impl-guide-20260805-1152-verify-report-20260805-1301-impl-guide-20260805-1306-verify-report-20260805-1535-impl-guide-20260805-1545.md`
