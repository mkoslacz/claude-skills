# Implementation Verification Report — the parser round, and the layer it moved the problem to

## Verification moment
- **Date:** 2026-08-05 15:35:00
- **Branch:** main
- **Commit:** `b6bde12` — fix: refuse a probe that measured nothing, and name the dependency the install path now needs
- **Impl guide:** `docs/impl-guides/code-review-report-v12-impl-guide-20260805-1022-verify-report-20260805-1147-impl-guide-20260805-1152-verify-report-20260805-1301-impl-guide-20260805-1306.md`
- **Implementation report:** `docs/impl-guides/code-review-report-v12-impl-guide-20260805-1022-verify-report-20260805-1147-impl-guide-20260805-1152-verify-report-20260805-1301-impl-guide-20260805-1306-impl-report-20260805-1435.md`
- **Source report:** `docs/impl-guides/code-review-report-v12-impl-guide-20260805-1022-verify-report-20260805-1147-impl-guide-20260805-1152-verify-report-20260805-1301.md`
- **Reviewer:** Claude (impl-verify skill)
- **Toolkit version:** 5.10.1
- **Reasoning tier applied:** verification ran at `high` → **Opus 5** at effort **`xhigh`**, resolved
  per agent by `Workflow`'s `effort` parameter, against an implementation the report records at the
  same pair. Three independent verifiers plus one adversarial refuter; the orchestrating session
  re-measured both critical claims itself before recording them.

## Dashboard

| Metric | Value |
|--------|-------|
| Total cards | 2 |
| ✅ Implemented | 0 (0%) |
| ⚠️ Partial | 2 (100%) |
| ❌ Not implemented | 0 (0%) |
| Total DoD points | 11 |
| DoD points met | 9 (82%) |
| Tests passing | 465 / 465 |
| Branch coverage (`references/finding_guard.py`) | 93% (floor 91) |
| Branch coverage (`tools/*`) | 88% (floor 83) |
| New findings (holistic audit) | 18 |

## Completion score: 50%

Both cards land the substance of their change and miss one DoD criterion each. Neither miss is
cosmetic: one keeps the retired line model reachable, the other leaves a regression guard that
cannot fire off macOS.

---

## Card verification

| Card | Outcome | Evidence |
|------|---------|----------|
| `docs/impl-guides/code-review-report-v12-impl-guide-20260805-1022-verify-report-20260805-1147-impl-guide-20260805-1152-verify-report-20260805-1301-impl-guide-20260805-1306.md#IMPL-1` | partial | `b25801a`; all seven retired symbols absent and 0 `.splitlines()` AST nodes in the module, both re-measured; DoD 2 fails at `_visible_lines` — see `IV-01` |
| `docs/impl-guides/code-review-report-v12-impl-guide-20260805-1022-verify-report-20260805-1147-impl-guide-20260805-1152-verify-report-20260805-1301-impl-guide-20260805-1306.md#IMPL-2` | partial | `b25801a`; shortfall refusal reproduced and `PROBE-V2` matches on one route; DoD 2 fails — the NFD guard is macOS-only (`IV-03`) and the `diff.relative` route is unclosed (`IV-09`) |

---

## Probe results

| Probe | Card | Verdict | Reddened (set difference) |
|-------|------|---------|---------------------------|
| `PROBE-V1` | `#IMPL-1` | match | `test_no_fence_parsing_code_of_this_repository_survives`, `test_the_committed_corpus_carries_the_line_model_defect`, `test_the_line_model_is_commonmarks_and_not_pythons` |
| `PROBE-V2` | `#IMPL-2` | match | `test_a_partially_reached_corpus_is_refused_and_names_the_gap` |
| `PROBE-V3` | `#IMPL-1` | match | `test_a_closer_is_bounded_by_its_container_not_by_its_opener`, `test_a_fence_inside_a_blockquote_quotes_its_contents`, `test_a_list_item_fence_closes_at_its_container_content_column`, `test_the_seven_recorded_payloads_all_agree_with_the_renderer` |
| `PROBE-V4` | `#IMPL-1` | **green — and that is the finding** | emptying the `payloads` dict of `test_the_seven_recorded_payloads_all_agree_with_the_renderer` leaves it `Ran 1 test / OK` (`IV-05`) |
| `PROBE-V5` | `#IMPL-1` | **green — and that is the finding** | `MarkdownIt("commonmark")` → `MarkdownIt()` reddens nothing (`IV-07`) |
| `PROBE-V6` | `#IMPL-1` | **green — and that is the finding** | `quoted.setdefault(index, start)` → `quoted[index] = start` reddens nothing (`IV-17`) |
| `PROBE-V7` | `#IMPL-1` | match | `QUOTED_BLOCKS` → `frozenset({"fence"})` reddens 6 tests |

The three green rows are not green controls. A green control is declared in advance and states what
staying green demonstrates; these were predicted to redden and did not, which is the vacuity result.
Every probe restored its target byte-for-byte, verified by `cmp`, including under the concurrent
contamination recorded in `IV-18`.

---

## Per-card verification

### IMPL-1 — replace the hand-rolled fence scanner with a CommonMark implementation ⚠️

**Status:** The deletion is real and complete; the replacement does not reach every place the old
model lived.

**DoD checklist:**
- [x] no fence-parsing code of this repository's own remains — `hasattr` is `False` for all seven
      retired symbols, and an AST walk finds 0 `.splitlines()` Call *and* 0 Attribute nodes. A grep
      would have matched the word in five docstrings; the AST walk is what settles it.
- [ ] IV-01, IV-05 and IV-07 behave as a renderer does — **two of three.** IV-01 and IV-07 agree
      with the renderer where the retired scanner disagreed. IV-05 is closed at `_read_markdown` and
      **alive at `_visible_lines`**, measured on all eight characters. See `IV-01`.
- [x] a missing `markdown-it-py` exits 1 with the install line and never falls back — reproduced
      twice, once with a stub raising `ImportError` and once with the real system `python3`, which
      genuinely lacks the package. Exit 1, no traceback, no fallback path in the module.
- [x] `check` still `ok`, open count unchanged at 181 — and verified as more than a coincidence: the
      pre-round guard extracted from `cc82414` and the new one produce **byte-identical** `open`
      output over the current tree, so the count was not preserved by two compensating moves.
- [x] the corpus differential test passes over every tracked `*.md` — it passes, and its own
      docstring correctly labels it a green control. Weaker than the DoD line reads: see `IV-08`.
- [x] full suite green; `ruff format --check`, `ruff check`, `mypy` clean — 465 tests OK.

**Corpus effect, re-measured:** 5 files change their visible set, 28 net lines lost, 0 gained. Four
files and 26 lines are indented code blocks, the block type the retired scanner never modelled; the
fifth is the committed U+2028/U+2029 bullet in `docs/impl-guides/code-review-report-v11-impl-guide-20260804-1951.md`.
**No identity-bearing line moved quoted→live.**

**Notes:** the round's headline claim — that the class closes *by construction* because no code of
ours remains to be wrong about it — is overclaimed, and `IV-02` is why. Selecting which parsed block
types count as quoted is a rule of this repository's own, and it is incomplete.

### IMPL-2 — make partial reach a failure, not a number on a passing line ⚠️

**Status:** The threshold is right and it fires; two of the three named routes are actually guarded.

**DoD checklist:**
- [x] `compared C of T` with `C < T` exits 1 and names the unreached artifacts — reproduced.
- [ ] each of the three routes has a test that fails without the change — **two of three, and one of
      those two only on macOS.** `PROBE-V2` (restore the zero-check) reddens exactly one test, which
      carries the symlink and NFD routes together. The NFD fixture depends on
      `core.precomposeunicode`, a macOS-only Git option (`IV-03`); the `diff.relative=true` route is
      not closed by a threshold at all and has no test (`IV-09`).
- [x] a repository with no artifacts stays `ok` — the legitimate zero-of-zero case is not banned.
- [x] `check --root . --base HEAD` still `ok` over this repository.
- [x] full Python suite green.

**Notes:** the card's `**Source:**` ref names a finding about a missing implementation report rather
than the reach rule it actually repairs (`IV-13`).

---

## Holistic audit

### Consistency across cards — ✅
The two cards touch the same two files and do not conflict. The artifact-level differential over all
448 tracked `*.md` — comparing handoff, findings, downgrade refs, cards, projections, decisions,
discharges, effects, results, verifications and errors — shows **0 differences** against the
pre-round guard.

### Regressions — ✅
465 tests pass; no previously passing test fails. `open` output is byte-identical to the pre-round
guard's over the same tree.

### Missed aspects — ⚠️
The guide's instruction 2 said, in as many words, "do not keep using `str.splitlines()` beside it, or
`IV-05` survives the change." Two call sites remain and both feed `_visible_lines`. The instruction
was specific, and the round satisfied its letter in the module while leaving the pattern it named.

### Implementation cleanliness — ⚠️
No debug code, no commented-out blocks. Two documentation defects instead: a module docstring that
states the opposite of what `_visible_lines` does (`IV-01`), and an implementation report claiming a
guard that does not exist (`IV-11`).

### Quality metrics — ✅
`references/finding_guard.py` 93% branch against a floor of 91; `tools/*` 88% against 83.

### Security & performance of new code — ⚠️
No injection or resource surface added. One supply-chain exposure: the guard binds to private
module paths of `markdown-it-py` under an unbounded upper pin (`IV-06`).

---

## Findings (sorted by severity)

| ID | Type | Severity | Source | Location | Problem | Recommendation |
|----|------|----------|--------|----------|---------|----------------|
| IV-01 | DoD gap | ❌ crit. | IMPL-1 | `references/finding_guard.py:228` | `_visible_lines(lines)` takes a pre-split list and rejoins it with `"\n"`, substituting real newlines for the eight breaks `str.splitlines()` invents — the retired line model, reachable. Measured 8/8: production returns `[]`, the helper returns `['## Handoff']`. Its two callers are the `IV-01` regression guard itself and the `CR-05` documented-template Handoff gate, and that gate is defeated — five bullets joined by U+2028 report all five fields while the production parser reads one and the artifact is INACTIVE | Delete `_visible_lines`' line-list entry point and have it take content, so one line model exists; assert the helper against the line model, not only `_read_markdown` |
| IV-02 | Design gap | ❌ crit. | holistic | `references/finding_guard.py` `QUOTED_BLOCKS` | The comment calls these "the two block types CommonMark shows a reader as code". False: an HTML block opening `<pre`, `<script`, `<style` or `<textarea` renders preformatted and one opening `<!--` renders invisibly. Measured — a `## Card verification` table inside an HTML comment is visible to the guard while the renderer emits no `<h2>`, so it closes a card from text no reader is shown. 25 such comment blocks already sit in `docs/impl-guides/` | Derive quoted-ness from what the renderer shows rather than from a block-type allowlist, or extend the set and state that selecting block types is a rule of ours |
| IV-03 | Vacuous guard | ❌ crit. | IMPL-2 | `tests/test_finding_guard.py:3386` | The NFD route's regression guard fires only on macOS: its fixture depends on `core.precomposeunicode`, which Git sets at `init` on macOS and ignores elsewhere. On Linux the guard passes without exercising the route, so CI never covers the one route the card calls live for this operator | Construct the normalisation mismatch directly rather than relying on a platform-conditional Git option |
| IV-04 | Design gap | ❌ crit. | holistic | `tools/probe_runner.py:368` | `uncollected_reason` recognises the two shapes the reproduction printed and returns `""` for a run that emits no `Ran N tests` line at all — an absent interpreter, a shell error, a segfault, a non-unittest runner. That is the most basic member of the invariant the function's own docstring states, and the refusal was introduced as derived from the invariant rather than the reproduction | Treat "no recognisable completion line" as uncollected; keep the two named shapes as the recognised sub-cases |
| IV-05 | Vacuous guard | ⚠️ med. | IMPL-1 | `tests/test_finding_guard.py:2194` | `test_the_seven_recorded_payloads_all_agree_with_the_renderer` iterates a hand-written dict with no assertion that it is non-empty or matches anything derived from the artifact; replacing the literal with `{}` leaves it `Ran 1 test / OK`. Today's eight fixtures do bite, so this is a trap for the next edit rather than a live hole — and it lands on the one guard the round designates as carrying the teeth. Its docstring also says seven where the dict holds eight | Assert the subject set both ways against something derived from the fixtures, as the `MEASURED_CASES` fix established |
| IV-06 | Supply chain | ⚠️ med. | holistic | `pyproject.toml:14` | The guard imports `markdown_it.rules_block.state_block.StateBlock` and `markdown_it.rules_core.StateCore` and reads internal `StateBlock` attributes, under `markdown-it-py>=3` with no ceiling. A minor release may move any of it, and the dependency is on every skill's mandatory path with no fallback by design | Pin an upper bound, and add a test that fails when the private surface the guard uses stops resolving |
| IV-07 | Missing guard | ⚠️ med. | IMPL-1 | `references/finding_guard.py` `_COMMONMARK` | Changing `MarkdownIt("commonmark")` to `MarkdownIt()` reddens nothing. The preset the entire round rests on is unpinned by any assertion, while the oracle test hardcodes `commonmark` — the two can diverge silently | Assert the preset, or derive the oracle's preset from the module |
| IV-08 | Test gap | ⚠️ med. | IMPL-1 | `tests/test_finding_guard.py` corpus sweep | `test_every_tracked_artifact_agrees_with_the_rendered_document` short-circuits on `if not titles: continue`, asserting on 203 of 448 tracked files, and compares `<h2>` counts for six heading texts rather than the visible-line set — so a table row crossing the quoted boundary is invisible to it | Compare the visible-line set, and assert the skipped count against a floor so the sweep cannot silently narrow |
| IV-09 | DoD gap | ⚠️ med. | IMPL-2 | `references/finding_guard.py` `_reach_error` | The `diff.relative=true` route is named in the DoD and is not closed: the threshold cannot see it, because `ls-files` is unaffected while the changed half empties, so `C == T` by construction | Normalise the diff paths against the worktree prefix, or refuse when `diff.relative` is set |
| IV-10 | Over-refusal | ⚠️ med. | holistic | `tools/probe_runner.py:382` | `COLLECTION_FAILURE` is searched over the whole output, so one unimportable module under `unittest discover` refuses a run that executed hundreds of tests — the same derivation error as `IV-04`, in the opposite direction | Refuse only when the collapse accounts for the run, e.g. by comparing against the reported test count |
| IV-11 | False claim | ⚠️ med. | holistic | `README.md:65`; impl report `## Integration fixes` | The README half of integration fix 3 ships with no assertion — deleting both additions leaves the suite green — while the implementation report states "Each addition carries a contract assertion in the same change and a revert probe that settles it". The claim is false for one of the three | Add the assertion, and correct the report's claim in the next round's report rather than by editing a committed one |
| IV-12 | Template violation | ⚠️ med. | holistic | impl report `## Probe results` | The table carries four columns where `start-impl/SKILL.md` mandates seven (Probe, Card, Target, Payload, Command, Verdict, Reddened), and two rows record counts — "14 reddened, 9 predicted" — where the template explicitly requires the set difference and forbids a total | Emit the seven-column table and the named sets |
| IV-13 | Wrong ref | ⚠️ med. | IMPL-2 | guide `#IMPL-2` `**Source:**` | The card cites `…-verify-report-20260805-1301.md#IV-09`, which is about a missing implementation report. The work closes `IV-13` and `IV-15` and partially addresses `IV-11` and `IV-12` of that report | Cite the refs the work actually closes; the miscitation leaves real refs open and closes an unrelated one |
| IV-14 | Misleading message | ⚠️ low | IMPL-2 | `references/finding_guard.py` partial-reach branch | The message names two causes, but a third reaches the same branch and is misdescribed by it: an artifact tree Git partially ignores — which is that finding's own measured reproduction | Name the third cause |
| IV-15 | Vacuous guard | ⚠️ low | IMPL-1 | `tests/test_finding_guard.py:1987` | The retired-symbol tuple is a literal; emptying it leaves that half green. The test's two module-level assertions do bite, so this is the milder sibling of `IV-05` | Derive the symbol set from the round's record rather than restating it |
| IV-16 | Doc defect | ⚠️ low | holistic | `README.md:68` | The install block says `pip install markdown-it-py` while `install.sh` and the guard both resolve `python3` from `PATH`. On a machine where `pip` binds a different interpreter — including this checkout — an operator follows the instruction and the guard still fails | Instruct `python3 -m pip install markdown-it-py` |
| IV-17 | Missing guard | ⚠️ low | IMPL-1 | `references/finding_guard.py` `_read_markdown` | `quoted.setdefault(index, start)` → `quoted[index] = start` reddens nothing, so the docstring's "setdefault keeps the outermost block when ranges nest" is unguarded; `min(end, len(lines))` is likewise defensive-only | Add a nested-range fixture, or state that the branch is defensive |
| IV-18 | Process | ⚠️ med. | holistic | this verification round | Three verifying agents ran probes concurrently against one shared working tree and corrupted each other's measurements — `references/finding_guard.py` was observed mutated twice mid-run and one agent's first suite run reported 40 spurious failures before it re-measured in an isolated clone. The tree survived (`probe_runner`'s restore invariant held; final `git status` clean), but the measurements did not | A round whose agents run probes needs isolated checkouts, or probe execution serialised to one agent |

## Expected effects

| Finding | Observable | Read how | Value at emission |
|---|---|---|---|
| `docs/impl-guides/code-review-report-v12-impl-guide-20260805-1022-verify-report-20260805-1147-impl-guide-20260805-1152-verify-report-20260805-1301-impl-guide-20260805-1306-verify-report-20260805-1535.md#IV-01` | `_visible_lines` and `_read_markdown` agreeing on a document carrying U+2028 | call both on `"```\n## Card verification ```\n## Handoff"` and compare | they disagree: `[]` versus `['## Handoff']`, on all eight characters |
| `docs/impl-guides/code-review-report-v12-impl-guide-20260805-1022-verify-report-20260805-1147-impl-guide-20260805-1152-verify-report-20260805-1301-impl-guide-20260805-1306-verify-report-20260805-1535.md#IV-02` | a `## Card verification` table inside an HTML comment | parse it and compare against `MarkdownIt("commonmark").render` | guard sees the heading, renderer emits no `<h2>` |
| `docs/impl-guides/code-review-report-v12-impl-guide-20260805-1022-verify-report-20260805-1147-impl-guide-20260805-1152-verify-report-20260805-1301-impl-guide-20260805-1306-verify-report-20260805-1535.md#IV-03` | the NFD reach test on a non-macOS platform | run it with `core.precomposeunicode` unset | it passes without exercising the route |
| `docs/impl-guides/code-review-report-v12-impl-guide-20260805-1022-verify-report-20260805-1147-impl-guide-20260805-1152-verify-report-20260805-1301-impl-guide-20260805-1306-verify-report-20260805-1535.md#IV-04` | `uncollected_reason` on output with no `Ran N tests` line | call it with `""` or a shell error message | returns `""` — the run reads as collected |
| `docs/impl-guides/code-review-report-v12-impl-guide-20260805-1022-verify-report-20260805-1147-impl-guide-20260805-1152-verify-report-20260805-1301-impl-guide-20260805-1306-verify-report-20260805-1535.md#IV-05` | the payload sweep with its dict emptied | replace the literal with `{}` and run the one test | `Ran 1 test / OK` |
| `docs/impl-guides/code-review-report-v12-impl-guide-20260805-1022-verify-report-20260805-1147-impl-guide-20260805-1152-verify-report-20260805-1301-impl-guide-20260805-1306-verify-report-20260805-1535.md#IV-06` | an upper bound on `markdown-it-py` and a test over the private surface | read `pyproject.toml` and grep the tests | no ceiling, no such test |
| `docs/impl-guides/code-review-report-v12-impl-guide-20260805-1022-verify-report-20260805-1147-impl-guide-20260805-1152-verify-report-20260805-1301-impl-guide-20260805-1306-verify-report-20260805-1535.md#IV-07` | the preset assertion | change `MarkdownIt("commonmark")` to `MarkdownIt()` and run the suite | reddens nothing |
| `docs/impl-guides/code-review-report-v12-impl-guide-20260805-1022-verify-report-20260805-1147-impl-guide-20260805-1152-verify-report-20260805-1301-impl-guide-20260805-1306-verify-report-20260805-1535.md#IV-08` | the corpus sweep's asserted subject count | count paths reaching an assertion versus tracked `*.md` | 203 of 448 |
| `docs/impl-guides/code-review-report-v12-impl-guide-20260805-1022-verify-report-20260805-1147-impl-guide-20260805-1152-verify-report-20260805-1301-impl-guide-20260805-1306-verify-report-20260805-1535.md#IV-09` | a test failing under `diff.relative=true` | set the config in a fixture repo and run `check` | no such test; `check` exits 0 |
| `docs/impl-guides/code-review-report-v12-impl-guide-20260805-1022-verify-report-20260805-1147-impl-guide-20260805-1152-verify-report-20260805-1301-impl-guide-20260805-1306-verify-report-20260805-1535.md#IV-10` | a probe command that discovers many modules with one unimportable | run `probe_runner` against it | refused, though the run executed |
| `docs/impl-guides/code-review-report-v12-impl-guide-20260805-1022-verify-report-20260805-1147-impl-guide-20260805-1152-verify-report-20260805-1301-impl-guide-20260805-1306-verify-report-20260805-1535.md#IV-11` | a test that reads README's install block | delete both README additions and run the suite | green |
| `docs/impl-guides/code-review-report-v12-impl-guide-20260805-1022-verify-report-20260805-1147-impl-guide-20260805-1152-verify-report-20260805-1301-impl-guide-20260805-1306-verify-report-20260805-1535.md#IV-12` | the implementation report's probe table | count its columns and read its two under-prediction rows | four columns; counts instead of sets |
| `docs/impl-guides/code-review-report-v12-impl-guide-20260805-1022-verify-report-20260805-1147-impl-guide-20260805-1152-verify-report-20260805-1301-impl-guide-20260805-1306-verify-report-20260805-1535.md#IV-13` | `IMPL-2`'s `**Source:**` ref | read it against the finding it closes | names `#IV-09`, a report-absence finding |
| `docs/impl-guides/code-review-report-v12-impl-guide-20260805-1022-verify-report-20260805-1147-impl-guide-20260805-1152-verify-report-20260805-1301-impl-guide-20260805-1306-verify-report-20260805-1535.md#IV-14` | the partial-reach message | read it against the three causes that reach the branch | names two of three |
| `docs/impl-guides/code-review-report-v12-impl-guide-20260805-1022-verify-report-20260805-1147-impl-guide-20260805-1152-verify-report-20260805-1301-impl-guide-20260805-1306-verify-report-20260805-1535.md#IV-15` | the retired-symbol sweep with its tuple emptied | empty the tuple and run the test | that half stays green |
| `docs/impl-guides/code-review-report-v12-impl-guide-20260805-1022-verify-report-20260805-1147-impl-guide-20260805-1152-verify-report-20260805-1301-impl-guide-20260805-1306-verify-report-20260805-1535.md#IV-16` | README's install command against the interpreter the guard uses | run `pip install markdown-it-py`, then `python3 -c "import markdown_it"` | on this checkout the import still fails |
| `docs/impl-guides/code-review-report-v12-impl-guide-20260805-1022-verify-report-20260805-1147-impl-guide-20260805-1152-verify-report-20260805-1301-impl-guide-20260805-1306-verify-report-20260805-1535.md#IV-17` | the nesting semantics guard | change `setdefault` to assignment and run the suite | reddens nothing |
| `docs/impl-guides/code-review-report-v12-impl-guide-20260805-1022-verify-report-20260805-1147-impl-guide-20260805-1152-verify-report-20260805-1301-impl-guide-20260805-1306-verify-report-20260805-1535.md#IV-18` | a round's agents sharing one tree while running probes | read the round's execution plan for isolation | no isolation stated; contamination observed this round |

## Recommendation

⚠️ **Requires fixes** — 18 findings, 4 critical. Run
`/impl-guide docs/impl-guides/code-review-report-v12-impl-guide-20260805-1022-verify-report-20260805-1147-impl-guide-20260805-1152-verify-report-20260805-1301-impl-guide-20260805-1306-verify-report-20260805-1535.md`.

`IV-01` and `IV-02` belong together: both say the same thing from different sides — the round removed
this repository's rules about *fence structure* and kept its rules about *what a reader is shown*.
That is a real reduction and it is not the claim the round made.

## Suggested CLAUDE.md Updates

### Known Issues Updates
- ADD: `_visible_lines` is a second line model and the `CR-05` gate depends on it (`IV-01`).
- ADD: `QUOTED_BLOCKS` is a rule of ours, and HTML blocks are outside it (`IV-02`).

### Pattern Clarifications
- The fence gotcha rewritten at `b6bde12` predicts that a further finding is "either an oracle bug or
  a finding about how the guard *uses* the parsed result." Both `IV-01` and `IV-02` are the second
  kind, within the hour. The prediction was right and the sentence should say it was tested.

## Next step

`/impl-guide docs/impl-guides/code-review-report-v12-impl-guide-20260805-1022-verify-report-20260805-1147-impl-guide-20260805-1152-verify-report-20260805-1301-impl-guide-20260805-1306-verify-report-20260805-1535.md`

## Handoff
- Source: `docs/impl-guides/code-review-report-v12-impl-guide-20260805-1022-verify-report-20260805-1147-impl-guide-20260805-1152-verify-report-20260805-1301-impl-guide-20260805-1306.md`, `docs/impl-guides/code-review-report-v12-impl-guide-20260805-1022-verify-report-20260805-1147-impl-guide-20260805-1152-verify-report-20260805-1301-impl-guide-20260805-1306-impl-report-20260805-1435.md`
- Scope: `docs/impl-guides/code-review-report-v12-impl-guide-20260805-1022-verify-report-20260805-1147-impl-guide-20260805-1152-verify-report-20260805-1301-impl-guide-20260805-1306.md#IMPL-1`, `docs/impl-guides/code-review-report-v12-impl-guide-20260805-1022-verify-report-20260805-1147-impl-guide-20260805-1152-verify-report-20260805-1301-impl-guide-20260805-1306.md#IMPL-2`, IV-01, IV-02, IV-03, IV-04, IV-05, IV-06, IV-07, IV-08, IV-09, IV-10, IV-11, IV-12, IV-13, IV-14, IV-15, IV-16, IV-17, IV-18
- State: `partial`
- Evidence: `b6bde12`; 465 tests OK; 7 probes re-executed, 4 match and 3 green-where-reddening-was-predicted
- Next: `/impl-guide docs/impl-guides/code-review-report-v12-impl-guide-20260805-1022-verify-report-20260805-1147-impl-guide-20260805-1152-verify-report-20260805-1301-impl-guide-20260805-1306-verify-report-20260805-1535.md`
