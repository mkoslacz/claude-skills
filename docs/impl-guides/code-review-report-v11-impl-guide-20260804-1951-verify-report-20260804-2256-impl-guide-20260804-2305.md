# Implementation guide — v11 round 2, from the independent verification

**Source:** `docs/impl-guides/code-review-report-v11-impl-guide-20260804-1951-verify-report-20260804-2256.md`
**Previous attempt:** `docs/impl-guides/code-review-report-v11-impl-guide-20260804-1951.md`
**Generated:** 2026-08-04 23:05
**Severity filter:** none — all 26 `IV-nn` findings are carded, plus the 5 `CR-nn` refs still open
**Toolkit version:** 5.10.1

## Scope and triage notes

Round 1 closed 11 of the operator's 16 refs. This guide plans the 26 findings the independent
verification emitted, and every card that also repairs a still-open `CR-nn` cites that ref as an
additional `**Source:**`, per this repository's persisting-finding convention.

Five source refs remain open: `CR-01` (IMPL-1 partial), `CR-03` (IMPL-3 partial), `CR-12` (IMPL-8
partial), `CR-34` (IMPL-17 partial), `CR-64` (IMPL-7 partial).

**Two of the five close by re-measurement, not by new work.** `IMPL-8` and `IMPL-17` carry no
refutation at all — both were downgraded solely by abstentions the previous round's own verification
harness caused (agents were forbidden `coverage` and the gate list because those write into a shared
tree five agents were reading). `references/review-lifecycle.md` has a named path for exactly this:
re-run `impl-verify` on the **original** guide, re-measuring those two cards' own DoD against the
current tree, which writes a new minute-stamped report and never edits the committed one. That
re-verification is listed in the execution plan's integration round; `IMPL-8`'s and `IMPL-17`'s
*substantive* residuals (`IV-08`, `IV-23`) are separate cards below.

### Subject-recurrence count (Step 1.6)

Three subjects trip the gate. All three are recorded; only one needed an operator decision, because
only one had a cycle that made the tree **worse** rather than merely incomplete.

**Fence visibility — 2 prior cycles, each emitting a fresh finding. Operator-decided.**

| Cycle | Commit | What it changed | What it emitted afterwards |
|---|---|---|---|
| 1 | `8b9def9` (v10 `CR-02`) | stripped fenced regions in `parse_artifact`, derived from a column-0 reproduction | `CR-01` — a 4+-space-indented fence was still fully visible |
| 2 | `15e67fd` (this round's `IMPL-1`) | widened the opener to `^ *`, covering indents 4..7, `~~~` and list items | `IV-01` (**critical regression** — the same widening widened the *closer*, so a 4+-space marker now terminates a column-0 fence and quoted text mints identity) and `IV-02` (tab indentation still uncovered) |

Cycle 2 is the first on this subject to leave the tree **less safe than it found it** for one input
class. That is new information the operator's original brief could not have anticipated, so the gate
was raised and answered in this conversation: **bound the closer relative to its opener and match
tabs, keeping the hand-rolled matcher.** The alternatives offered and declined were reverting
`IMPL-1` outright, and replacing the fence emulation with a stricter structural rule. `IMPL-1` below
implements the chosen option, and its risk is stated in the card rather than hidden: a fourth cycle
is possible if CommonMark holds a case neither of the first two anticipated, and twice now it has.

**A wedged `git` — 3 prior cycles. Recorded, not re-raised.**
`0faf8af` (added `timeout=60`) → `b7d3d5a` (routed two call sites) → `15e67fd`'s `IMPL-3` (routed the
third). The gate fires on the count, but the substance has converged: the independent verification
walked all five `_git` call sites and confirmed every one routes a timeout. What is owed is not a
fourth fix — it is that the invariant still has no executable form, so a sixth call site added later
is caught by nothing. `IMPL-2` makes the sweep a test rather than a claim in a report, which is what
ends the cycle rather than continuing it.

**The untrusted-content boundary — 2 prior cycles, each emitting a fresh finding. Recorded.**
`v10 CR-10` (wired the two vault readers) → `15e67fd`'s `IMPL-11` (wired all 20 skills' mandatory
path) → `IV-09`/`IV-13`. This one is not a third attempt at the same code: cycles 1 and 2 both
addressed the *orchestrator's* path, and the finding now names a different surface — the brief handed
to a launched sub-agent, which is the process that actually reads the attacker-authorable files.
New scope, not a re-fix, so the gate is recorded and the work proceeds.

### Not taken

The version bump is deliberately **not** in this guide. The operator's decision: hold `5.10.1` until
the loop closes, because `IV-01` is an unclosed critical regression and a version would otherwise
name a state with one in it.

---

### IMPL-1: Bound the fence closer to its opener, and match tabs

**Source:** `docs/impl-guides/code-review-report-v11-impl-guide-20260804-1951-verify-report-20260804-2256.md#IV-01`
**Source:** `docs/impl-guides/code-review-report-v11-impl-guide-20260804-1951-verify-report-20260804-2256.md#IV-02`
**Source:** `docs/audits/code-review-report-v11.md#CR-01`
**Severity/Priority:** ❌ critical
**Workstream:** A — lifecycle guard parser
**Reasoning tier:** high

#### Context
`FENCE` is now `^ *(\`{3,}|~{3,})[ \t]*(\S*)[ \t]*$`. Widening the opener widened the closer with it,
because `_visible_lines` reuses one pattern for both, so a marker indented 4+ spaces terminates a
fence opened at column 0. CommonMark allows a closing fence at most three spaces of indentation; past
that the line is **content**. So a document a renderer shows entirely quoted now has its tail parsed
as live lifecycle state, and the measured consequence is a real `critical` finding closed at exit 0 —
the same observable `CR-01` was rated critical for, in the fix written for `CR-01`. Separately `^ *`
matches spaces only, so a tab-indented fence is still fully visible.

Third cycle on this subject; read the recurrence table above before starting. The operator chose this
approach over reverting or restructuring.

#### What to do
1. Record the **opener's indentation** when a fence opens, and accept a closer only when its own
   indentation is within CommonMark's three-space tolerance *of the opener's*. A more-indented marker
   is content and must not close.
2. Match leading whitespace rather than spaces so a tab-indented fence opens and closes.
3. Preserve every rule that is currently correct and was not the defect: same marker character,
   closer at least as long, at most one info token, unclosed fence swallows the rest of the file.
4. Derive the tests from the invariant — quoted text creates no identity, at any indentation, for
   either marker. Cover **both** new directions: a column-0 opener with an indented marker inside
   (must stay quoted) and a tab-indented fence (must strip). Add the paired negative: a legitimately
   *less*-indented closer still closes.

#### Scope
- Files: `references/finding_guard.py`, `tests/test_finding_guard.py`

#### Definition of Done
- [ ] `_visible_lines(['\`\`\`markdown', '    \`\`\`', '## Card verification'])` returns `[]`
- [ ] `_visible_lines(['\t\`\`\`markdown', '## Card verification', '\t\`\`\`'])` returns `[]`
- [ ] indents 0..12, both markers, list-item nesting and the info-token rule all still hold
- [ ] a closer indented within three spaces of its opener still closes
- [ ] `check --root . --base HEAD` still reports the repository's real open set, unchanged
- [ ] full Python suite green; `ruff format --check`, `ruff check`, `mypy` clean

#### Revert probe
Revert the closer bound alone. Predicted reddened set: the new column-0-opener/indented-closer test
name(s). A second probe reverts the tab match; predict its own test names separately, because one
probe covering both halves cannot show which half failed.

#### Edge cases
- A closer indented *less* than its opener is legal and must still close.
- Tab-plus-space and space-plus-tab pads; CommonMark counts a leading tab as four columns.
- The fixture trap this subject has already produced twice: a block indented *throughout* is inert
  for a second reason, because lifecycle heading regexes are column-anchored. Indent the **markers**
  around column-0 content, and check each fixture against the pattern before trusting it.

#### Test scenarios
- **Unit:** `_visible_lines` over the two DoD shapes, over indents 0..12 × `\`\`\``/`~~~`, over tab
  pads, and over a closer less-indented than its opener.
- **Integration:** `parse_artifact` yields `{}` for a `## Card verification` table in each shape.

#### Dependencies
- Blocked by: none
- Blocks: nothing

---

### IMPL-2: Make the `_git` timeout-routing invariant executable

**Source:** `docs/impl-guides/code-review-report-v11-impl-guide-20260804-1951-verify-report-20260804-2256.md#IV-03`
**Source:** `docs/impl-guides/code-review-report-v11-impl-guide-20260804-1951-verify-report-20260804-2256.md#IV-26`
**Source:** `docs/audits/code-review-report-v11.md#CR-03`
**Severity/Priority:** ⚠️ medium
**Workstream:** A — lifecycle guard parser
**Reasoning tier:** standard

#### Context
Three rounds have now found unrouted `_git` results one call site at a time. Round 1 routed the third
and its DoD required the implementation report to *enumerate* every site — the report asserted a count
twice and named none, so the artifact meant to make a fourth cycle unnecessary carries no list anyone
can check. The report is committed and immutable, so the repair is not a correction to it: it is to
give the invariant an executable form, which is what actually ends the cycle.

The independent verification confirmed all five sites (`:896`, `:901`, `:954`, `:971`, `:1005`)
currently route. This card is about site six.

#### What to do
1. Add a contract test that walks the module's own source for `_git(` call sites and asserts each
   result is either `isinstance(..., str)`-checked or returned to a caller that checks it. Derive the
   set from the AST or the source text — never from a hand-written list, which is the shape that
   fails silently when the code grows.
2. Add the missing `wedged_git("status")` case; `rev-parse`, `diff` and `show` are covered and
   `status` is not.
3. Record the five sites and their routing in the `_git` docstring, so the enumeration lives beside
   the code rather than in a report.

#### Scope
- Files: `references/finding_guard.py`, `tests/test_finding_guard.py`

#### Definition of Done
- [ ] a test fails when a new `_git(` call site discards its result
- [ ] the test's subject set is derived from the module, and emptying it fails rather than passing
- [ ] `wedged_git("status")` exercises the status call site
- [ ] full Python suite green

#### Revert probe
Add a synthetic unrouted `_git` call in a scratch copy — or, byte-exactly, delete one existing
`isinstance` check. Predict the sweep test name.

#### Edge cases
- A `_git` result deliberately discarded (if one exists) needs a recorded exemption that
  self-invalidates, in the `TIER_ROW_EXCEPTIONS` shape — not a silent skip.

#### Test scenarios
- **Unit:** the sweep against a source string with a discarded result.
- **Integration:** in-process `main()` under `wedged_git("status")` exits 1.

#### Dependencies
- Blocked by: none
- Blocks: nothing

---

### IMPL-3: Close the naming-cell residue's two edges

**Source:** `docs/impl-guides/code-review-report-v11-impl-guide-20260804-1951-verify-report-20260804-2256.md#IV-14`
**Source:** `docs/impl-guides/code-review-report-v11-impl-guide-20260804-1951-verify-report-20260804-2256.md#IV-15`
**Severity/Priority:** 💡 low
**Workstream:** A — lifecycle guard parser
**Reasoning tier:** standard

#### Context
`_naming_mentions` accepts a cell whose non-ID remainder holds no word character. Two edges fall out
of that. An ID invisible in rendered Markdown still licenses reopening — `<!-- IMPL-01 -->` counts —
which is the same reader-facing failure `CR-02` named, from the other side. And the rule rejects a
shape the committed corpus itself writes: `holistic / IMPL-4` is not a naming cell because "holistic"
is a word. Nothing deadlocks today, and the rejection direction is fail-safe, but it is undocumented.

#### What to do
1. Strip HTML comments before computing the residue so a commented-out ID contributes nothing.
   Consider strikethrough at the same time.
2. Decide the `holistic / IMPL-4` case explicitly and say so in `references/review-lifecycle.md`:
   either a naming cell may hold refs, IDs and punctuation only, or the error message names the
   offending cell so an author can see why an apparently-naming row was refused. State whichever is
   chosen; the negative test already pins the current behaviour.

#### Scope
- Files: `references/finding_guard.py`, `references/review-lifecycle.md`, `tests/test_finding_guard.py`

#### Definition of Done
- [ ] `_naming_mentions('<!-- IMPL-01 -->')` returns `set()`
- [ ] the contract text states what a naming cell may contain, or the error names the cell
- [ ] the corpus's existing downgrade rows still pass `check`
- [ ] full Python suite green

#### Revert probe
Revert the comment stripping. Predict the new invisible-licence test name.

#### Edge cases
- A cell holding both a comment and a real ref must still license via the real ref.

#### Test scenarios
- **Unit:** `_naming_mentions` over commented, struck-through, and plain cells.

#### Dependencies
- Blocked by: none
- Blocks: nothing

---

### IMPL-4: Escape `&` in `cssStr`, before anything else

**Source:** `docs/impl-guides/code-review-report-v11-impl-guide-20260804-1951-verify-report-20260804-2256.md#IV-04`
**Source:** `docs/audits/code-review-report-v11.md#CR-64`
**Severity/Priority:** ⚠️ medium
**Workstream:** B — prototype renderer
**Reasoning tier:** standard

#### Context
`cssStr` escapes `\`, `'`, `"` and CR/LF — not `&`. Its output lands in a CSS string inside an HTML
`style` attribute, so **two** parsers read it in sequence and the HTML attribute decoder runs first,
turning any character reference back into a literal. `&#39;` therefore passes `cssStr` byte-for-byte
unchanged and is decoded into the apostrophe that closes the CSS string — a full CSS *declaration*
injection into a page this skill opens in Chrome. `esc` is immune to the identical trick only because
it replaces `&` first. The two shipped tests assert the audit's two literal payloads, so nothing
reaches the entity-encoded class.

#### What to do
1. Escape `&` → `&amp;` as the **first** replacement in `cssStr`, mirroring `esc`'s ordering.
2. Prefer removing the hand-quoting where you can: validate `fontName.family` against an allowlist
   charset and drop a non-conforming value; derive the image URL from the on-disk filename rather
   than a manifest-controlled hash.
3. Test the **class**, not another literal: an entity-encoded quote, a double-encoded one
   (`&amp;#39;`), `&apos;`, `&#x27;`, and a zero-padded `&#0000039;`.

#### Scope
- Files: `design-prototype/tools/render.js`, its Node tests

#### Definition of Done
- [ ] `cssStr('x&#39;;color:red')` no longer returns its input unchanged
- [ ] rendering a hostile `fontName.family` produces a `style` attribute whose HTML-decoded value
      contains no injected declaration
- [ ] the two round-1 payloads stay inert
- [ ] `npm run test`, `test:coverage`, `lint`, `format:check` all pass

#### Revert probe
Revert the `&` replacement. Predict the entity-encoding test name(s). Note the runner cannot validate
a Node probe — write the spec anyway and say so; the integrator measures it by hand.

#### Edge cases
- Must not double-escape a value that legitimately contains `&amp;`.
- Ordering is the whole fix: `&` last would re-escape the entities the other replacements introduce.

#### Test scenarios
- **Unit:** `cssStr` over each encoding form.
- **Integration:** render, then HTML-decode the attribute and assert no live declaration.

#### Dependencies
- Blocked by: none
- Blocks: nothing

---

### IMPL-5: Close the second execution route out of the untrusted prototype root

**Source:** `docs/impl-guides/code-review-report-v11-impl-guide-20260804-1951-verify-report-20260804-2256.md#IV-12`
**Severity/Priority:** ⚠️ medium
**Workstream:** C — prototype refresh pipeline
**Reasoning tier:** high

#### Context
`CR-63` was about arbitrary program execution from a data file the codebase's own policy module
declares untrusted. Round 1 closed the `prototype.json` route — and left `packagePreviewCommand()`,
which reads `package.json` from the **same** untrusted prototype root and hands its `refresh:previews`
script to `npm run`. Measured in a scratch copy: `id -un > MARKER` executed, exit 0. An attacker who
can write one file can write the other, so the capability is unchanged; only the filename moved.
The new header comment *asserts* the boundary ("package.json is the project's own build
configuration") rather than enforcing it — exactly the assumption `converter-policy.js:3-6` refuses
to make about anything in that directory.

#### What to do
1. Decide the threat model explicitly and implement the decision. Either extend containment to the
   packaged route (resolve the npm script through the same policy, or require an operator opt-in flag
   before any project-supplied previews command runs), or name `package.json` in
   `converter-policy.js` as trusted-to-execute **and say why** — a reviewed exception, not a comment.
2. Whichever is chosen, add the Node test for the hostile-`package.json` case. There is none today.

#### Scope
- Files: `design-prototype/tools/refresh.js`, `design-prototype/tools/converter-policy.js`, its Node
  tests, `executable-quality-baseline.json`

#### Definition of Done
- [ ] a hostile `package.json` in the prototype root either does not execute, or executes only behind
      a documented, tested operator opt-in
- [ ] the decision and its reasoning are recorded in `converter-policy.js`, not in a passing comment
- [ ] the ordinary packaged `npm run refresh:previews` path still works
- [ ] all Node gates pass

#### Revert probe
Revert the containment (or the opt-in gate). Predict the hostile-`package.json` test name. Node
probe: specify it, note the runner cannot validate it.

#### Edge cases
- A prototype root that legitimately *is* the project root — do not break the normal developer path.
- `npm` resolving a script from a parent directory.

#### Test scenarios
- **Integration:** scratch copy with a hostile `package.json`, `node tools/refresh.js --only previews`
  writes no marker.

#### Dependencies
- Blocked by: none
- Blocks: nothing

---

### IMPL-6: Guard the probe runner's stop-before-restore ordering, and the second signal

**Source:** `docs/impl-guides/code-review-report-v11-impl-guide-20260804-1951-verify-report-20260804-2256.md#IV-05`
**Source:** `docs/impl-guides/code-review-report-v11-impl-guide-20260804-1951-verify-report-20260804-2256.md#IV-25`
**Source:** `docs/impl-guides/code-review-report-v11-impl-guide-20260804-1951-verify-report-20260804-2256.md#IV-16`
**Severity/Priority:** ⚠️ medium
**Workstream:** D — probe runner
**Reasoning tier:** high

#### Context
Three residuals in the crash-safety path round 1 built, all in the same invariant: *the runner never
leaves the tree in a state it created.*

`IV-05` is the sharp one and is this repository's own recorded failure shape. The module docstring
calls the ordering inside `close()` load-bearing — stop the command **before** restoring, "because a
command that writes to the target itself must not be alive to overwrite the restore" — and that
ordering has **no guard**: replacing `_stop_command`'s entire body with `return` leaves all 40
probe-runner tests green, and the invariant then really breaks. The existing tests do not reach the
class "a command still alive at `close()` that writes to the target": the signal test's command only
sleeps, and the clobbering test's command has already exited.

`IV-25`: `close()` sets `_closed = True` *before* `_stop_command()` (up to 1.0 s) and `restore()`, so
a second signal arriving inside that window returns immediately, restores the default disposition and
re-raises — killing the process mid-restore and leaving the **mutated** bytes on the target. That is
the `CR-09` outcome, one signal deeper.

`IV-16`: a signal between `mkstemp` and `os.replace` leaves an orphan `.{target}.XXXXXX.probe`; the
cleanup lives only in an `except BaseException` the signal path never unwinds into.

#### What to do
1. Add the ordering guard: a fixture whose command writes to the target *after* a delay and then
   sleeps, signalled as soon as it reports the window is open, asserting the target is byte-identical
   afterwards and the process group is gone. Settle it with the revert probe — neutering
   `_stop_command` must redden it.
2. Split the idempotence flag into `_closing` and `_closed` so a re-entrant signal waits for the
   restore instead of racing it. Test two signals in quick succession.
3. Track the in-flight temporary on the window and unlink it in `close()`, so the signal path cleans
   up the way the exception path does.

#### Scope
- Files: `tools/probe_runner.py`, `tests/test_probe_runner.py`

#### Definition of Done
- [ ] neutering `_stop_command` reddens a named test
- [ ] two signals delivered inside the mutation window leave the target byte-identical
- [ ] no `.probe` temporary survives a signal
- [ ] the existing 40 tests still pass; full Python suite green

#### Revert probe
One probe per half, not one for all three: neuter `_stop_command`; and revert the `_closing` split.
Predict each one's test names separately.

#### Edge cases
- The reap wait must not make the suite slow enough to hit the runner's own bound.
- A command that ignores SIGTERM — SIGKILL must still land.

#### Test scenarios
- **Unit:** `_MutationWindow` re-entrancy.
- **Integration:** drive the real runner with a writing-then-sleeping command and signal it.

#### Dependencies
- Blocked by: none
- Blocks: nothing

---

### IMPL-7: Fail on a HEAD-equal CI base, and assert the base as a class

**Source:** `docs/impl-guides/code-review-report-v11-impl-guide-20260804-1951-verify-report-20260804-2256.md#IV-06`
**Source:** `docs/impl-guides/code-review-report-v11-impl-guide-20260804-1951-verify-report-20260804-2256.md#IV-11`
**Source:** `docs/impl-guides/code-review-report-v11-impl-guide-20260804-1951-verify-report-20260804-2256.md#IV-07`
**Severity/Priority:** ⚠️ medium
**Workstream:** E — build and CI configuration
**Reasoning tier:** standard

#### Context
Two defects, one of them mine as integrator.

The base: on `main`, every event where `github.event.before` is unavailable — a force-push, a
`workflow_dispatch`, the first push — resolves to `merge-base origin/main HEAD`, which already equals
HEAD. The range is empty and **both** Git-backed guards run with no subject, where `HEAD^` inspected
one commit. A force-push to `main` is precisely the history rewrite the immutability guard exists to
catch, so for that class the round traded one commit of coverage for zero. It is announced with a
`::notice::` and exits 0, and disclosure is not a fix.

The guard: `test_ci_runs_the_lossless_guard` forbids a single-commit base with a four-element
**denylist** of spellings while its own comment claims to assert the absence "as a class". `HEAD~`
passes. So does `$(git rev-parse HEAD@{1})`. And `assertIn("exit 1", workflow)` is a substring test
over the whole file, so the fail-loud branch can be deleted as long as any other step contains
`exit 1`. I wrote that test in round 1; it is the milder form of the exact shape this whole cycle is
about.

#### What to do
1. Discriminate by event in the HEAD-equal branch: on a `push` whose `before` was unavailable, an
   empty range is an ERROR — that run genuinely has no guarded subject. Reserve the notice-and-pass
   path for `workflow_dispatch`, where an empty range is an honest re-run of an already-guarded
   commit.
2. Invert the test to an **allowlist derived from the invariant**: extract the guard-base step from
   the YAML, collect every `base=` assignment inside it, and assert each right-hand side is one of
   the approved expressions. Any new spelling — literal or computed — then fails by construction.
   Scope the `exit 1` assertion to that same extracted block.

#### Scope
- Files: `.github/workflows/tests.yml`, `tests/test_lightweight_contract.py`

#### Definition of Done
- [ ] a push whose base resolves to HEAD fails the step
- [ ] `workflow_dispatch` with an empty range still passes, announced
- [ ] `base="HEAD~"` and a subshell-computed single-commit base both redden the test
- [ ] deleting the fail-loud branch reddens the test even when another step contains `exit 1`
- [ ] full Python suite green

#### Revert probe
Restore a single-commit fallback in a spelling **outside** the old denylist — `HEAD~` is the one the
verification measured as passing. Predict the rewritten test's name; the probe is only meaningful in
that spelling, because the old one already reddened.

#### Edge cases
- A repository whose default branch is not `main`.
- The very first commit, where no parent exists at all.

#### Test scenarios
- **Unit:** the extracted step block against each approved and each rejected right-hand side.

#### Dependencies
- Blocked by: none
- Blocks: nothing

---

### IMPL-8: Pin the coverage `source` config

**Source:** `docs/impl-guides/code-review-report-v11-impl-guide-20260804-1951-verify-report-20260804-2256.md#IV-08`
**Source:** `docs/audits/code-review-report-v11.md#CR-12`
**Severity/Priority:** ⚠️ medium
**Workstream:** E — build and CI configuration
**Reasoning tier:** standard

#### Context
Nothing pins `[tool.coverage.run] source = ["tools", "references"]`. Deleting those two lines leaves
all 362 tests **and both coverage gates** green, because on a full run the percentages are identical
with and without it — so `CR-12` is silently restored and no gate can see it. This is CLAUDE.md's
sixth shape (text shipped with no guard) applied to a config file. The round's declared green control
was right about the *floors* and does not cover the config line itself. The precedent exists: the
sibling config file is pinned by `test_ci_runs_the_lossless_guard`.

#### What to do
Read `pyproject.toml` with `tomllib` and assert `tool.coverage.run.source` contains both entries, in
the shape the workflow assertion already uses. No test reads `pyproject.toml` today.

#### Scope
- Files: `tests/test_lightweight_contract.py`

#### Definition of Done
- [ ] removing either `source` entry reddens a named test
- [ ] full Python suite green

#### Revert probe
Delete one `source` entry. Predict the new test name.

#### Edge cases
- The assertion should read the parsed config, not grep the file, so a reordering or a comment does
  not break it.

#### Test scenarios
- **Unit:** the assertion against a temp `pyproject.toml` missing an entry.

#### Dependencies
- Blocked by: none
- Blocks: nothing

---

### IMPL-9: Carry the untrusted-content boundary into the agent brief

**Source:** `docs/impl-guides/code-review-report-v11-impl-guide-20260804-1951-verify-report-20260804-2256.md#IV-09`
**Source:** `docs/impl-guides/code-review-report-v11-impl-guide-20260804-1951-verify-report-20260804-2256.md#IV-13`
**Severity/Priority:** ⚠️ medium
**Workstream:** F — instructions and contracts
**Reasoning tier:** high

#### Context
`CR-04`'s stated harm is that a review of a third-party repo "fans up to 5 agents over arbitrary
attacker-authorable content with no data-not-commands instruction". Round 1 put the boundary on the
**orchestrator's** mandatory path in all 20 skills and proved it stays there — and the fanned agents,
which are the processes that actually read those files, still do not receive it. Each agent-fanning
skill specifies the sub-agent prompt as an enumerated list ("Each agent gets: …") and the boundary
appears in none of them, in a repository whose whole convention is that an enumerated contract *is*
the contract. `references/untrusted-content.md` contains no propagation instruction at all.

#### What to do
1. Add the boundary to the "Each agent gets:" contract of every agent-launching skill — one line
   each.
2. Add a propagation sentence to `references/untrusted-content.md` itself: a launched sub-agent
   inherits nothing, so the brief must carry it.
3. Extend the Property 7 sweep with a companion predicate: a skill whose procedure instructs
   launching agents must name the boundary **inside its launch instruction**, not only in its
   preamble. Derive the agent-fanning set from the text, the way `untrusted_content_defects` derives
   its own — do not list the four.
4. Re-measure the budget. `delivery` had 717 B of headroom before this card; see `IMPL-16`.

#### Scope
- Files: the SKILL.md of every agent-launching skill, `references/untrusted-content.md`,
  `tests/test_skill_behaviour.py`

#### Definition of Done
- [ ] every agent-launching skill names the boundary inside its agent-prompt contract
- [ ] the new predicate derives its subject set from the text and fails when a launch instruction
      drops the boundary
- [ ] `references/untrusted-content.md` states the propagation obligation
- [ ] no family breaches its ceiling
- [ ] full Python suite green

#### Revert probe
Delete the boundary line from one launch instruction. Predict the new sweep test name.

#### Edge cases
- A skill that launches agents over content it *did* author needs no boundary — say which side the
  predicate puts it on.
- Budget: `delivery` is the tight family; measure before and after.

#### Test scenarios
- **Unit:** the predicate over a synthetic launch instruction with and without the boundary.

#### Dependencies
- Blocked by: none
- Blocks: `IMPL-16` (budget re-measure)

---

### IMPL-10: Give the probe-results table its target and payload

**Source:** `docs/impl-guides/code-review-report-v11-impl-guide-20260804-1951-verify-report-20260804-2256.md#IV-10`
**Severity/Priority:** ⚠️ medium
**Workstream:** F — instructions and contracts
**Reasoning tier:** standard

#### Context
`references/review-lifecycle.md` says a revert probe is specified, never prose: target path,
byte-exact payload, command, predicted set. The `## Probe results` table in both delivery templates
carries only Probe / Card / Verdict / Reddened. For `PROBE-F-11` that is load-bearing — the spec said
"delete the citation from one obligated skill", 20 skills qualify, and the recorded reddened set is
only correct if the chosen skill is not a family maximum. The artifact does not say which skill was
used, so the verdict cannot be reproduced from the artifact alone, which is the entire property the
recorded set is supposed to buy.

#### What to do
Add Target and Payload (old → new) columns to `## Probe results` in both delivery templates, and
record the exact command each probe ran rather than only its `ran=` count. Add the contract assertion
in the same card, or record why the templates need none.

#### Scope
- Files: `start-impl/SKILL.md`, `impl-verify/SKILL.md`, `tests/test_skill_behaviour.py`

#### Definition of Done
- [ ] both templates' probe tables carry target, payload and command
- [ ] an assertion fails if a template's probe table loses a column
- [ ] both skills stay inside the delivery ceiling
- [ ] full Python suite green

#### Revert probe
Drop a column from one template. Predict the assertion name.

#### Edge cases
- A payload containing a pipe character must not break the table — say how it is escaped.

#### Test scenarios
- **Unit:** the assertion against a template missing a column.

#### Dependencies
- Blocked by: none
- Blocks: nothing

---

### IMPL-11: Make the inlined-figure guard case-insensitive

**Source:** `docs/impl-guides/code-review-report-v11-impl-guide-20260804-1951-verify-report-20260804-2256.md#IV-17`
**Severity/Priority:** 💡 low
**Workstream:** F — instructions and contracts
**Reasoning tier:** standard

#### Context
`BYTE_LITERAL = r'\b[\d,]+\s*B\b'` is case-sensitive on the unit, so `2801 bytes` and `2801b` both
escape the guard that exists to keep an inlined headroom figure out of the CLAUDE.md gotcha. The
regex does reach the house style the staleness actually appeared in, so the miss is a rewording
rather than the natural regression — but this assertion is the only thing standing between the
gotcha and the number it was written to remove.

#### What to do
Widen the unit to cover `b`, `B` and `bytes`, keeping the pattern anchored to the extracted bullet
rather than the whole file.

#### Scope
- Files: `tests/test_skill_behaviour.py`

#### Definition of Done
- [ ] `2801 bytes` and `2801b` inserted into the gotcha both redden the test
- [ ] the assertion stays scoped to the bullet
- [ ] full Python suite green

#### Revert probe
Narrow the unit back. Predict the test name — and note the payload must insert a lower-case figure,
because the upper-case one reddens either way.

#### Edge cases
- Do not match a legitimate byte figure elsewhere in CLAUDE.md.

#### Test scenarios
- **Unit:** the assertion against mutated gotcha texts in each unit spelling.

#### Dependencies
- Blocked by: none
- Blocks: nothing

---

### IMPL-12: Repair the three templates the round broke

**Source:** `docs/impl-guides/code-review-report-v11-impl-guide-20260804-1951-verify-report-20260804-2256.md#IV-22`
**Source:** `docs/impl-guides/code-review-report-v11-impl-guide-20260804-1951-verify-report-20260804-2256.md#IV-19`
**Severity/Priority:** 💡 low
**Workstream:** E — build and CI configuration
**Reasoning tier:** standard

#### Context
To satisfy the new "every template pairs each finding row with an expected effect" assertion, round 1
added a worked `## Findings` row to three templates whose block is a bare column legend with **no GFM
separator row**. The result renders as two lines of pipe-delimited text rather than a table, so a
report written verbatim from them carries a broken table — and the sweep the same card added cannot
see it, because `finding_guard` skips separator lines and never requires one. The check the card
added is blind to the malformation the card introduced.

Separately, that change silently superseded the guide's own edge case ("a template with no `## Findings`
rows needs no effects rows; do not manufacture one") and the deviation was not recorded.

#### What to do
1. Add the `|---|` separator to `conversion-review`, `legal-review` and `ux-review`.
2. Assert in `DocumentedReportTemplateTests` that every materialized `## Findings` and
   `## Expected effects` table carries a separator immediately after its header — a one-line
   predicate that also protects the seven templates currently correct by accident.
3. Record the superseded edge case in `references/review-lifecycle.md` so the next author does not
   read the old rule as live.

#### Scope
- Files: `conversion-review/SKILL.md`, `legal-review/SKILL.md`, `ux-review/SKILL.md`,
  `tests/test_lightweight_contract.py`

#### Definition of Done
- [ ] all three templates render as tables
- [ ] removing a separator from any documented template reddens the new assertion
- [ ] the superseded edge case is recorded
- [ ] full Python suite green

#### Revert probe
Delete one separator row. Predict the new assertion name.

#### Edge cases
- A template legitimately documenting no table at all.

#### Test scenarios
- **Unit:** the separator predicate over each materialized template.

#### Dependencies
- Blocked by: none
- Blocks: nothing

---

### IMPL-13: Fix CLAUDE.md's downgrade gotcha and stop it drifting again

**Source:** `docs/impl-guides/code-review-report-v11-impl-guide-20260804-1951-verify-report-20260804-2256.md#IV-21`
**Severity/Priority:** 💡 low
**Workstream:** F — instructions and contracts
**Reasoning tier:** standard

#### Context
Round 1 narrowed the downgrade licence to a cell that *is* the ref and to a row whose own ID carries
the `IV-` prefix, and updated both `references/review-lifecycle.md` and the guard docstring. CLAUDE.md's
gotcha was not updated: it still says "exact ref or bare ID, any column", describing the pre-fix rule
and omitting the cell-level test. CLAUDE.md now contradicts itself, since the same round's own v11
paragraph states the new rule. This is the `CR-26` class — a narrow restatement of a rule whose
canonical home is correct — in the file every agent reads first.

#### What to do
1. Update the gotcha to the shipped rule.
2. Bring it under the AST-derived comparison `IMPL-13` of round 1 built for `impl-verify`, so the
   restatement and the guard cannot drift apart again. Today `DowngradeVocabularyTests` reads
   `impl-verify/SKILL.md` and not CLAUDE.md.

#### Scope
- Files: `CLAUDE.md`, `tests/test_skill_behaviour.py`

#### Definition of Done
- [ ] the gotcha states the cell-level rule and the `IV-` prefix
- [ ] an assertion compares it to the guard's own source and fails on drift
- [ ] full Python suite green

#### Revert probe
Restore the old wording. Predict the assertion name.

#### Edge cases
- CLAUDE.md is prose; anchor the assertion to the gotcha bullet, not the file.

#### Test scenarios
- **Unit:** the comparison against a mutated gotcha.

#### Dependencies
- Blocked by: none
- Blocks: nothing

---

### IMPL-14: Record two conventions the round proved the hard way

**Source:** `docs/impl-guides/code-review-report-v11-impl-guide-20260804-1951-verify-report-20260804-2256.md#IV-18`
**Source:** `docs/impl-guides/code-review-report-v11-impl-guide-20260804-1951-verify-report-20260804-2256.md#IV-20`
**Severity/Priority:** 💡 low
**Workstream:** F — instructions and contracts
**Reasoning tier:** standard

#### Context
`IV-18`: the round-1 guide compressed `CR-25`'s recommendation ("merge-base **for the
`before`-unavailable cases**") into a DoD bullet that dropped the qualifier ("push/dispatch runs use
the merge-base"). An implementer obeying the DoD literally shipped the regression that had to be
backed out at integration. The compression is what created the defect, and nothing warns against it.

`IV-20`: the untrusted-content predicate resolves to all 20 of 20 skills, so its discrimination
between a reader and a writer is exercised only on two synthetic fixtures. Nothing is at risk — the
over-inclusive direction is the safe one and is argued for in the code — but a reader could take the
sweep as evidence a given skill was *measured* to read unauthored content, which it was not.

#### What to do
1. Add a line to `impl-guide/SKILL.md`: a DoD bullet that compresses a finding's recommendation must
   keep the recommendation's qualifier, because the DoD is what the implementer is measured against.
   Give it a contract assertion in this card, or record why it needs none.
2. Add one line to the sweep's class docstring stating that the predicate resolves to the whole
   corpus today, so its value is the escape guard rather than per-skill discrimination.

#### Scope
- Files: `impl-guide/SKILL.md`, `tests/test_skill_behaviour.py`

#### Definition of Done
- [ ] the DoD-qualifier rule is stated on `impl-guide`'s mandatory path
- [ ] it carries an assertion, or the card records why none is warranted
- [ ] the docstring states the predicate's real reach
- [ ] `impl-guide` stays inside the delivery ceiling
- [ ] full Python suite green

#### Revert probe
Delete the new rule from `impl-guide/SKILL.md`. Predict its assertion name, or declare a green
control and say what staying green demonstrates.

#### Edge cases
- Do not turn this into a general instruction-quality rule; it is about one compression.

#### Test scenarios
- **Unit:** the assertion over the skill text with the rule removed.

#### Dependencies
- Blocked by: none
- Blocks: nothing

---

### IMPL-15: One extractor, one traversal

**Source:** `docs/impl-guides/code-review-report-v11-impl-guide-20260804-1951-verify-report-20260804-2256.md#IV-24`
**Severity/Priority:** 💡 low
**Workstream:** G — integration
**Reasoning tier:** standard

#### Context
Two round-1 cards each added a helper duplicating an existing one. `subsections()` is a near-copy of
`detection_classes()` — its own docstring calls it "the generic form" — but `detection_classes` was
not refactored onto it, so the same traversal exists twice with subtly different bodies. And
`FENCED_BLOCK` matches any fence while `contract_support.MARKDOWN_BLOCK` matches only ` ```markdown `,
so one module now uses two extractors with divergent semantics, one per test class — the kind of split
that lets a template satisfy one sweep and escape the other.

Placed in the integration round because it is a behaviour-preserving refactor across files two
parallel workstreams own.

#### What to do
1. Refactor `detection_classes` onto `subsections` by composing, not copying.
2. Either widen `MARKDOWN_BLOCK` into one shared extractor in `contract_support.py`, or give
   `FENCED_BLOCK` a comment stating why the delivery chain must stay ` ```markdown `-only. One
   extractor should decide what counts as a documented template.

#### Scope
- Files: `tests/test_skill_behaviour.py`, `tests/test_lightweight_contract.py`,
  `tests/contract_support.py`

#### Definition of Done
- [ ] one traversal implementation, one extractor decision, both with the reason recorded
- [ ] every test that used either helper still passes unchanged
- [ ] full Python suite green

#### Revert probe
None — this is a behaviour-preserving refactor with no new rule. Declare it as such: the evidence is
that the full suite passes unchanged, which is a green control on the refactor itself.

#### Edge cases
- If the two extractors' semantics differ for a real template, that difference is a finding, not a
  merge conflict — report it rather than picking one silently.

#### Test scenarios
- **Integration:** full suite before and after, identical results.

#### Dependencies
- Blocked by: every card that touches these files
- Blocks: nothing

---

### IMPL-16: Re-floor `delivery`, re-measure, and re-verify the two abstained cards

**Source:** `docs/impl-guides/code-review-report-v11-impl-guide-20260804-1951-verify-report-20260804-2256.md#IV-23`
**Source:** `docs/audits/code-review-report-v11.md#CR-34`
**Severity/Priority:** 💡 low
**Workstream:** G — integration
**Reasoning tier:** standard

#### Context
Round 1 spent `delivery` down to 717 B of headroom (start-impl 77,283 B against 78,000 B) — 0.9%
against the fixture's own recorded 10% rule. That is the same condition `CR-34` was written about,
re-created in a different family by the round that fixed it. `IMPL-9` and `IMPL-10` both add to
delivery-family skills, so the next breach is this guide's own.

The operator's call is owed, so take it now rather than at the breach: the recorded arithmetic gives
86,000 B (77,283 × 1.10, rounded up).

#### What to do
1. Re-floor `delivery` to 86,000 B with the reason recorded in its `rationale`, or record why 717 B
   is deliberate and what the next addition is expected to do.
2. Re-measure all five families live and rewrite `measured_max_bytes`, `measured_max_skill` and each
   moved family's rationale, naming which card moved which bytes.
3. Run the full documented gate list with the round's report staged.
4. **Then re-run `impl-verify` on the *original* guide** (`…-1951.md`), re-measuring `IMPL-8`'s and
   `IMPL-17`'s own DoD against the current tree, with the gates actually executed this time. Both were
   downgraded only by abstentions the previous harness caused; a re-measurement is the contract's
   named closure path for exactly that, and it writes a new minute-stamped report rather than editing
   the committed one. This is what closes `CR-12` and `CR-34`.

#### Scope
- Files: `tests/fixtures/skill-behaviour/context-budget.json`, `CLAUDE.md`

#### Definition of Done
- [ ] `delivery`'s ceiling and rationale reflect a decision, not a deferral
- [ ] `test_the_recorded_family_maximum_matches_a_live_remeasure` passes with no family stale
- [ ] the full documented gate list passes with the report staged, coverage included
- [ ] the re-verification of the original guide is run and its report committed

#### Revert probe
None — this card records measurements and takes a recorded decision. Its evidence is the byte-exact
test passing against a live re-measure.

#### Edge cases
- If a family's maximum changes skill, `measured_max_skill` moves with it.

#### Test scenarios
- **Integration:** full documented gate list, report staged.

#### Dependencies
- Blocked by: every other card
- Blocks: nothing

---

## New Patterns This Guide Introduces

| Pattern | Created by | Location | Used by |
|---------|-----------|----------|---------|
| Source-derived call-site sweep (an invariant as a test, not a report claim) | IMPL-2 | `tests/test_finding_guard.py` | IMPL-2 |
| Allowlist-derived config assertion (approved right-hand sides, not forbidden spellings) | IMPL-7 | `tests/test_lightweight_contract.py` | IMPL-7, IMPL-8 |
| Boundary propagation into a launched agent's brief | IMPL-9 | `references/untrusted-content.md` | IMPL-9 |

---

## Execution plan

Runtime and workspace mode: resolved at execution time per `references/runtime-execution.md`.
Rounds are composed by tier — one tier per round, cheapest first — then split by file ownership.
Each agent owns exactly the files listed for it; no path is owned by two agents in the same round,
and no agent line carries a tier range.

Workstreams A and F are **sequential single owners** across both rounds, for the same reason as the
previous guide: their cards contend on `references/finding_guard.py` and on the SKILL.md corpus plus
`tests/test_skill_behaviour.py`.

### Round 1 — `standard` (parallel)
- **Agent 1 — Workstream A: lifecycle guard parser** — IMPL-2, IMPL-3 — files:
  `references/finding_guard.py`, `tests/test_finding_guard.py`, `references/review-lifecycle.md` —
  complexity: M — reasoning: standard
- **Agent 2 — Workstream B: prototype renderer** — IMPL-4 — files:
  `design-prototype/tools/render.js`, its Node tests — complexity: S — reasoning: standard
- **Agent 3 — Workstream E: build, CI and review templates** — IMPL-7, IMPL-8, IMPL-12 — files:
  `.github/workflows/tests.yml`, `pyproject.toml`, `tests/test_lightweight_contract.py`,
  `conversion-review/SKILL.md`, `legal-review/SKILL.md`, `ux-review/SKILL.md` — complexity: M —
  reasoning: standard
- **Agent 4 — Workstream F: instructions and contracts** — IMPL-10, IMPL-11, IMPL-13, IMPL-14 —
  files: `CLAUDE.md`, `impl-guide/SKILL.md`, `start-impl/SKILL.md`, `impl-verify/SKILL.md`,
  `tests/test_skill_behaviour.py` — complexity: M — reasoning: standard

### Round 2 — `high` (parallel; after Round 1)
- **Agent 1 — Workstream A: lifecycle guard parser** — IMPL-1 — files:
  `references/finding_guard.py`, `tests/test_finding_guard.py` — complexity: M — reasoning: high
- **Agent 2 — Workstream C: prototype refresh pipeline** — IMPL-5 — files:
  `design-prototype/tools/refresh.js`, `design-prototype/tools/converter-policy.js`, its Node tests,
  `executable-quality-baseline.json` — complexity: M — reasoning: high
- **Agent 3 — Workstream D: probe runner** — IMPL-6 — files: `tools/probe_runner.py`,
  `tests/test_probe_runner.py` — complexity: L — reasoning: high
- **Agent 4 — Workstream F: instructions and contracts** — IMPL-9 — files: the SKILL.md of every
  agent-launching skill, `references/untrusted-content.md`, `tests/test_skill_behaviour.py` —
  complexity: M — reasoning: high

`tests/fixtures/skill-behaviour/context-budget.json` is owned by **nobody** in either round. Round 1's
Workstream F and Round 2's Workstream F both move mandatory-path bytes, so
`test_the_recorded_family_maximum_matches_a_live_remeasure` is an **expected red** at the end of each
round; `IMPL-16` closes it. Editing the fixture from inside a round is a race, not a fix.

### Round 3 (sequential) — Integration
- IMPL-15, IMPL-16 — the cross-file refactor, the budget decision and re-measure, the full gate list
  with the report staged, and the re-verification of the original guide that closes `CR-12` and `CR-34`.

No round keeps a mixed-tier bundle; every agent line resolves to one tier.

| Round | Agents | Cards | Complexity | Reasoning | Dependencies |
|-------|--------|-------|------------|-----------|--------------|
| 1 | 4 | 8 | M | standard | none |
| 2 | 4 | 4 | L | high | Round 1 |
| 3 | 1 sequential | 2 | M | standard | Round 2 |

## Handoff
- Source: `docs/impl-guides/code-review-report-v11-impl-guide-20260804-1951-verify-report-20260804-2256.md`
- Scope: `docs/impl-guides/code-review-report-v11-impl-guide-20260804-1951-verify-report-20260804-2256.md#IV-01`, `docs/impl-guides/code-review-report-v11-impl-guide-20260804-1951-verify-report-20260804-2256.md#IV-02`, `docs/impl-guides/code-review-report-v11-impl-guide-20260804-1951-verify-report-20260804-2256.md#IV-03`, `docs/impl-guides/code-review-report-v11-impl-guide-20260804-1951-verify-report-20260804-2256.md#IV-04`, `docs/impl-guides/code-review-report-v11-impl-guide-20260804-1951-verify-report-20260804-2256.md#IV-05`, `docs/impl-guides/code-review-report-v11-impl-guide-20260804-1951-verify-report-20260804-2256.md#IV-06`, `docs/impl-guides/code-review-report-v11-impl-guide-20260804-1951-verify-report-20260804-2256.md#IV-07`, `docs/impl-guides/code-review-report-v11-impl-guide-20260804-1951-verify-report-20260804-2256.md#IV-08`, `docs/impl-guides/code-review-report-v11-impl-guide-20260804-1951-verify-report-20260804-2256.md#IV-09`, `docs/impl-guides/code-review-report-v11-impl-guide-20260804-1951-verify-report-20260804-2256.md#IV-10`, `docs/impl-guides/code-review-report-v11-impl-guide-20260804-1951-verify-report-20260804-2256.md#IV-11`, `docs/impl-guides/code-review-report-v11-impl-guide-20260804-1951-verify-report-20260804-2256.md#IV-12`, `docs/impl-guides/code-review-report-v11-impl-guide-20260804-1951-verify-report-20260804-2256.md#IV-13`, `docs/impl-guides/code-review-report-v11-impl-guide-20260804-1951-verify-report-20260804-2256.md#IV-14`, `docs/impl-guides/code-review-report-v11-impl-guide-20260804-1951-verify-report-20260804-2256.md#IV-15`, `docs/impl-guides/code-review-report-v11-impl-guide-20260804-1951-verify-report-20260804-2256.md#IV-16`, `docs/impl-guides/code-review-report-v11-impl-guide-20260804-1951-verify-report-20260804-2256.md#IV-17`, `docs/impl-guides/code-review-report-v11-impl-guide-20260804-1951-verify-report-20260804-2256.md#IV-18`, `docs/impl-guides/code-review-report-v11-impl-guide-20260804-1951-verify-report-20260804-2256.md#IV-19`, `docs/impl-guides/code-review-report-v11-impl-guide-20260804-1951-verify-report-20260804-2256.md#IV-20`, `docs/impl-guides/code-review-report-v11-impl-guide-20260804-1951-verify-report-20260804-2256.md#IV-21`, `docs/impl-guides/code-review-report-v11-impl-guide-20260804-1951-verify-report-20260804-2256.md#IV-22`, `docs/impl-guides/code-review-report-v11-impl-guide-20260804-1951-verify-report-20260804-2256.md#IV-23`, `docs/impl-guides/code-review-report-v11-impl-guide-20260804-1951-verify-report-20260804-2256.md#IV-24`, `docs/impl-guides/code-review-report-v11-impl-guide-20260804-1951-verify-report-20260804-2256.md#IV-25`, `docs/impl-guides/code-review-report-v11-impl-guide-20260804-1951-verify-report-20260804-2256.md#IV-26`, `docs/audits/code-review-report-v11.md#CR-01`, `docs/audits/code-review-report-v11.md#CR-03`, `docs/audits/code-review-report-v11.md#CR-12`, `docs/audits/code-review-report-v11.md#CR-34`, `docs/audits/code-review-report-v11.md#CR-64`
- State: `planned`
- Evidence: `uncommitted`
- Next: `/start-impl docs/impl-guides/code-review-report-v11-impl-guide-20260804-1951-verify-report-20260804-2256-impl-guide-20260804-2305.md`
