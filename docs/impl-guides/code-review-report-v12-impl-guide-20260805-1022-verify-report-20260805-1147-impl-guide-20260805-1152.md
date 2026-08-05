# Implementation guide — conform to the spec, refuse the malformed, normalise once

**Source:** `docs/impl-guides/code-review-report-v12-impl-guide-20260805-1022-verify-report-20260805-1147.md`
**Previous attempt:** `docs/impl-guides/code-review-report-v12-impl-guide-20260805-1022.md`
**Generated:** 2026-08-05 11:52
**Severity filter:** operator-selected — the three defects the previous round's own verification found in it
**Toolkit version:** 5.10.1

## What is different about this round

The previous round adopted the right bias — resolve ambiguity toward *refuse / keep quoted* — and
still produced two defects, because it implemented the bias with **new rules of its own invention**.
The lookahead ("a multi-token fence opens only if a closer exists later") is not in CommonMark. The
reach normalisation was applied to a set that was already normalised.

So this round's principle is narrower and harder to get wrong:

> **Where a specification already decides, conform to it. Where it does not, refuse loudly. Invent
> no third rule.**

Two of the three cards therefore **delete code**. That is the sign the diagnosis is right: a fix that
makes the function smaller is not another heuristic layered on the last one.

### Subject-recurrence counts (Step 1.6)

**Fence — this is the sixth finding, and the operator has been asked once.** The count is not being
re-raised, because the answer this time is not another rule. `IMPL-1` removes the only
repository-invented rule in the function and leaves the spec's own. If a seventh finding follows a
round that made the function strictly smaller and spec-conformant, that is the evidence that would
justify the parser dependency — and this round is what produces it either way.

Prior cycles, for the record: v10 `CR-02` (strip fences at all) → v11 `CR-01` (4+-space indentation)
→ the remediation's two `IMPL-1`s (widened opener; closer bound to opener, tab columns) → v12
`CR-01` (multi-token info string) → this.

**Hollow `ok` — fourth instance, but of a different half.** v10 `CR-20`, v11 `CR-07` and v12 `CR-03`
were all *silent passes*. `IV-01`/`IV-03` are the first *false refusal* on the same machinery. The
class fix from last round (the reach assertion) is sound and stays; only its input is wrong.

---

### IMPL-1: Delete the delimitation lookahead

**Source:** `docs/impl-guides/code-review-report-v12-impl-guide-20260805-1022-verify-report-20260805-1147.md#IV-02`
**Source:** `docs/impl-guides/code-review-report-v12-impl-guide-20260805-1022-verify-report-20260805-1147.md#IV-04`
**Source:** `docs/impl-guides/code-review-report-v12-impl-guide-20260805-1022-verify-report-20260805-1147.md#IV-05`
**Severity/Priority:** ❌ critical
**Workstream:** A — lifecycle guard
**Reasoning tier:** high

#### Context
`_opens_fence` has three rules. Two are CommonMark's; the third is ours, and it is the defect:

    rule 3: a multi-token info string opens a fence only if a matching closer exists later

CommonMark requires no closer — an unclosed fence runs to the end of the document or enclosing
block. So our rule creates an asymmetry the spec does not have, and the asymmetry is the silent-loss
shape. Measured:

    _visible_lines(['```md example','## Card verification'])  -> both lines LIVE
    _visible_lines(['```md','## Card verification'])          -> []

Same situation, different token count, opposite outcome — and the multi-token side is the one that
lets a quoted `## Card verification` table close a real card.

#### What to do
1. **Delete rule 3 and its lookahead.** A multi-token info string opens exactly as a single-token
   one does. The whole opening rule becomes: *opens, unless a backtick fence's info string contains
   a backtick* — which is the spec's own restriction and the only one that remains.
2. Keep everything else untouched: the closer bound to its opener's column, the four-column tab
   stop, matching marker character, closer at least as long, unclosed fence swallowing the rest.
3. Delete the tests that exist only to pin the lookahead, and keep the ones that pin the spec.
   **Say which you deleted and why** — removing a test is the one edit that can silently weaken a
   suite, so it needs its reason recorded here.
4. **Re-run the corpus sweep.** Old rule vs new over every tracked `*.md`: report lines moving
   quoted→live and live→quoted, and the file count. The previous round claimed 1,742 lines across 73
   files and an independent measurement got 1,780 over the same 73. Report your own number and say
   how you counted, so the next reader can reproduce rather than trust.

#### Scope
- Files: `references/finding_guard.py`, `tests/test_finding_guard.py`

#### Definition of Done
- [ ] an unclosed multi-token fence quotes its contents, exactly as an unclosed single-token one does
- [ ] a closed multi-token fence still quotes its contents
- [ ] a backtick inside a backtick fence's info string still opens nothing; a tilde fence still may
      contain one
- [ ] `_opens_fence` is strictly smaller than before, and the function contains no rule that
      CommonMark does not
- [ ] the corpus sweep is reported with its counting method
- [ ] full Python suite green

#### Revert probe
Restore the lookahead. Predict the new unclosed-multi-token test name. Scope to
`tests.test_finding_guard`.

#### Edge cases
- A tilde fence with backticks in the info string — legal, must open.
- An info string of only whitespace.
- A fence at EOF with no trailing newline.

#### Dependencies
- Blocked by: none · **Blocks: IMPL-2** — after this card a malformed document swallows more, so the
  refusal in `IMPL-2` is what keeps that loud.

---

### IMPL-2: Refuse an artifact that looks like a report and parses to nothing

**Source:** `docs/impl-guides/code-review-report-v12-impl-guide-20260805-1022-verify-report-20260805-1147.md#IV-06`
**Severity/Priority:** ❌ critical
**Workstream:** A — lifecycle guard
**Reasoning tier:** high

#### Context
After `IMPL-1`, a prose line beginning with backticks opens a fence and swallows the rest of the
file. **That is correct** — a CommonMark renderer does the same, and the document is genuinely
malformed Markdown. What is wrong is the silence: the artifact becomes inactive, its findings never
enter the graph, `open` reports 0 and `check` exits 0. Measured on the current tree, before
`IMPL-1` even lands: a report whose body follows such a line yields 3 visible lines out of 14, and
`## Findings` is not among them.

This is `CR-05`'s class — an inactive artifact is silent — reached by a different route. The answer
is the same one this cycle already adopted: make it loud, in the file its author is writing.

#### What to do
1. Compare the artifact's **raw** text against its **parsed** content. If the raw text carries
   lifecycle headings (`## Findings`, `## Card verification`, `## Handoff`, the ones that create or
   close identity) and the parsed content carries none of them, refuse with an error that names the
   file and says what happened — that a fence opened and swallowed the document.
2. Point the author at the cause. The error should be actionable in one read: which line opened the
   fence, and that a line beginning with backticks is a fence opener in Markdown.
3. Do **not** guess or repair. The document is malformed; the guard's job is to say so, not to
   reinterpret it.
4. A document that legitimately contains no lifecycle headings at all is not a report and must stay
   silent — the check keys on the *difference*, not on absence.

#### Scope
- Files: `references/finding_guard.py`, `tests/test_finding_guard.py`

#### Definition of Done
- [ ] a report whose lifecycle content is swallowed by a fence is refused, naming the file and the
      opening line
- [ ] a report whose content parses normally is unaffected
- [ ] an ordinary Markdown file with no lifecycle headings is unaffected
- [ ] a *deliberately* quoted example (the documented templates, `references/review-lifecycle.md`)
      does not trip it — those carry their real content outside the fence
- [ ] full Python suite green, and `check --root . --base HEAD` still `ok` over this repository

#### Revert probe
Remove the refusal. Predict its test name. Scope to `tests.test_finding_guard`.

#### Edge cases
- **This repository's own corpus is the hardest case**: `references/review-lifecycle.md` and the ten
  documented templates all quote lifecycle headings inside fences on purpose. Run the check over
  every tracked `*.md` and report any file it would refuse — a false positive here is worse than the
  hole, because it stops the toolkit on its own artifacts.
- A file where a fence swallows *some* headings but not others.

#### Dependencies
- Blocked by: `IMPL-1` · Blocks: nothing

---

### IMPL-3: Normalise the path namespace once, in the one place that needs it

**Source:** `docs/impl-guides/code-review-report-v12-impl-guide-20260805-1022-verify-report-20260805-1147.md#IV-01`
**Source:** `docs/impl-guides/code-review-report-v12-impl-guide-20260805-1022-verify-report-20260805-1147.md#IV-03`
**Severity/Priority:** ❌ critical
**Workstream:** B — lifecycle guard, path handling
**Reasoning tier:** high

#### Context
A clean, fully committed repository whose `--root` is below the work-tree root now **fails** on valid
input:

    check --root base/project --base HEAD
      -> ERROR: the base comparison reached none of the 1 lifecycle artifacts under --root ...
      exit 1

Root cause, reproduced directly:

    _worktree_prefix   -> 'base/project/'
    _tracked_artifacts -> {'docs/audits/r.md'}     # ALREADY --root-relative
    _under_root(...)   -> []                       # prefix stripped a second time

`_git` runs `git -C <root>`, and **`git ls-files` prints paths relative to that directory while
`git diff --name-only` and `git status --porcelain` print them relative to the repository root.**
Two conventions inside one tool; one normalisation applied to both.

This breaks a shipped flow outright: `open-threads/SKILL.md:30` runs `check --root <root>` per
operator-named repository root and stops that repository on any integrity error.

#### What to do
1. Apply `_under_root` **only** to the outputs that are repo-root-relative — `git diff` and
   `git status`. Leave `git ls-files` alone.
2. Record the two conventions in a comment where the normalisation happens. This is a genuine git
   inconsistency and the next reader will not expect it.
3. **Test the clean tree**, which is the state a repository is normally in and the one the previous
   round's three subdirectory tests never reached — all of them dirtied the tree before measuring,
   so `changed` was never empty and the defect had nowhere to show.
4. Keep the reach assertion itself: it is sound, it caught two genuinely hollow routes, and only its
   input was wrong.

#### Scope
- Files: `references/finding_guard.py`, `tests/test_finding_guard.py`

#### Definition of Done
- [ ] a clean, fully committed subdirectory root exits 0 and reports the same `compared C of T` as
      the same content at the work-tree root
- [ ] the downgrade, no-Handoff and tampered-artifact fixtures still produce identical errors from
      depth 0 and depth 2
- [ ] the two genuinely hollow routes the reach assertion closed are still refused
- [ ] a test covers the **clean** subdirectory case specifically
- [ ] full Python suite green

#### Revert probe
Re-apply `_under_root` to the `ls-files` result. Predict the clean-subdirectory test name.

#### Edge cases
- `--root` at the work-tree root, where the prefix is empty and normalisation is a no-op.
- `--root` through a symlink.
- A repository with no artifacts at all — must stay `ok` with `compared 0 of 0`.

#### Dependencies
- Blocked by: none · Blocks: nothing

---

## Execution plan

Runtime and workspace mode: resolved at execution time per `references/runtime-execution.md`.
All three cards write `references/finding_guard.py` and `tests/test_finding_guard.py`, so file
ownership forces **one sequential owner**. `IMPL-2` is blocked by `IMPL-1` on substance as well.

### Round 1 — `high` (sequential, one agent)
- **Agent 1 — Workstream A: lifecycle guard** — IMPL-1, then IMPL-2, then IMPL-3 — files:
  `references/finding_guard.py`, `tests/test_finding_guard.py` — complexity: L — reasoning: high

### Round 2 (sequential) — Integration
- Run the full documented gate list, execute every specified revert probe, run the corpus sweep both
  cards owe, and re-measure the budget if any mandatory-path file moved.

| Round | Agents | Cards | Complexity | Reasoning | Dependencies |
|---|---|---|---|---|---|
| 1 | 1 sequential | 3 | L | high | none |
| 2 | 1 sequential | integration | S | high | Round 1 |

A single agent is the right shape here rather than a cost: the three cards touch the same two files
and two of them touch the same function, so parallelism would buy nothing and cost a merge.

## Handoff
- Source: `docs/impl-guides/code-review-report-v12-impl-guide-20260805-1022-verify-report-20260805-1147.md`
- Scope: `docs/impl-guides/code-review-report-v12-impl-guide-20260805-1022-verify-report-20260805-1147.md#IV-01`, `docs/impl-guides/code-review-report-v12-impl-guide-20260805-1022-verify-report-20260805-1147.md#IV-02`, `docs/impl-guides/code-review-report-v12-impl-guide-20260805-1022-verify-report-20260805-1147.md#IV-03`, `docs/impl-guides/code-review-report-v12-impl-guide-20260805-1022-verify-report-20260805-1147.md#IV-04`, `docs/impl-guides/code-review-report-v12-impl-guide-20260805-1022-verify-report-20260805-1147.md#IV-05`, `docs/impl-guides/code-review-report-v12-impl-guide-20260805-1022-verify-report-20260805-1147.md#IV-06`
- State: `planned`
- Evidence: `uncommitted`
- Next: `/start-impl docs/impl-guides/code-review-report-v12-impl-guide-20260805-1022-verify-report-20260805-1147-impl-guide-20260805-1152.md`
