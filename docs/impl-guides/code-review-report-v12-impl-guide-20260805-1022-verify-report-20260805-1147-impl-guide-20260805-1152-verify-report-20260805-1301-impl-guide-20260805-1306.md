# Implementation guide — stop parsing Markdown, and make partial coverage a failure

**Source:** `docs/impl-guides/code-review-report-v12-impl-guide-20260805-1022-verify-report-20260805-1147-impl-guide-20260805-1152-verify-report-20260805-1301.md`
**Generated:** 2026-08-05 13:06
**Severity filter:** operator-selected — the two decisions the previous verification named, and nothing else
**Toolkit version:** 5.10.1

## Why this round is different in kind, and what it does not promise

Seven findings on `_visible_lines` across four cycles. Every previous round replaced one rule of ours
with a better rule of ours. This round **deletes our rule and calls a specification implementation**,
so the class *"our reading of a fence differs from a renderer's"* is closed by construction rather
than by another rule being right this time.

It does not promise there is no eighth finding anywhere. It promises there is no eighth finding *of
this class*, because after it there is no code of ours left to be wrong about fence structure.

The measurement that earned this: the previous round made `_opens_fence` strictly smaller (−13 lines,
3 statements → 1) and provably spec-conformant on **32 of 32** cases against markdown-it-py, and the
seventh payload still existed — because the missing piece is a *container model*, which no local rule
supplies. That was the reversal condition written into the previous guide before the outcome was
known.

### Subject-recurrence count (Step 1.6)

Fence: four prior cycles, seven findings. The gate has been raised once and the operator answered.
It is not raised again, because the answer this round is categorically different from the four that
preceded it: not a new rule, but the removal of the last one. If an eighth fence finding follows a
round in which the guard contains **no fence-parsing code of its own**, the conclusion is not "patch
again" — it is that the oracle itself is wrong, which is a different investigation entirely.

---

### IMPL-1: Replace the hand-rolled fence scanner with a CommonMark implementation

**Source:** `docs/impl-guides/code-review-report-v12-impl-guide-20260805-1022-verify-report-20260805-1147-impl-guide-20260805-1152-verify-report-20260805-1301.md#IV-01`
**Source:** `docs/impl-guides/code-review-report-v12-impl-guide-20260805-1022-verify-report-20260805-1147-impl-guide-20260805-1152-verify-report-20260805-1301.md#IV-02`
**Source:** `docs/impl-guides/code-review-report-v12-impl-guide-20260805-1022-verify-report-20260805-1147-impl-guide-20260805-1152-verify-report-20260805-1301.md#IV-05`
**Source:** `docs/impl-guides/code-review-report-v12-impl-guide-20260805-1022-verify-report-20260805-1147-impl-guide-20260805-1152-verify-report-20260805-1301.md#IV-07`
**Severity/Priority:** ❌ critical
**Workstream:** A — lifecycle guard
**Reasoning tier:** high

#### Context
The guard must decide, for every line of an artifact, whether a reader is shown it as content or as
quoted code. That is not a heuristic question — it is exactly what a CommonMark parser computes. Four
cycles of approximating it have produced seven findings, and the current residue is structural:

- **`IV-01`** — `_is_closer` bounds a closer against its *opener*; CommonMark bounds it against the
  *containing block*. A fence opened at two spaces in a list item is not closed by a column-0
  marker: that marker ends the list and opens a **new** top-level fence. Reproduced — the guard reads
  as live what a renderer quotes.
- **`IV-05`** — `content.splitlines()` breaks on U+000B, U+000C, U+001C–U+001E, U+0085, U+2028 and
  U+2029. CommonMark recognises only `\n`, `\r` and `\r\n`. Reader-invisible characters therefore
  create lifecycle identity.
- **`IV-07`** — the opener is accepted at any indentation; CommonMark allows at most three spaces.
  Since the previous round this over-quoting is a hard refusal, so the guard now *rejects* documents
  a renderer reads as entirely live.
- **`IV-02`** — `and not match.group("info")` in `_is_closer` has no guard at all: deleting it
  reddens nothing.

Every one of these disappears when the question is answered by an implementation of the spec.

#### What to do
1. Take `markdown-it-py` as a **runtime dependency** of `references/finding_guard.py` — declare it in
   `pyproject.toml` alongside the existing dev extras, in the main dependency list, because the guard
   is not a dev tool.
2. Derive the visible-line set from the parser's token stream rather than from a line scan. A
   `fence` or `code_block` token carries its source line range (`token.map`); every line inside one is
   quoted, everything else is visible. Take the line splitting from the parser too — do not keep
   using `str.splitlines()` beside it, or `IV-05` survives the change.
3. **Delete** `FENCE`, `_opens_fence`, `_is_closer`, `_fence_scan`, `_indent_width`,
   `CLOSER_INDENT_TOLERANCE` and their tab-stop machinery. If any survives, say which and why —
   the card's whole value is that no fence-parsing code of ours remains.
4. **A missing dependency must fail loud, once, with the install line.** No silent fallback to a
   scanner: two parsing paths would be two behaviours and a new class waiting. `ImportError` →
   a clear message naming `pip install markdown-it-py` and exit 1.
5. Keep the tests that describe *behaviour* (a quoted `## Card verification` closes nothing, an
   unclosed fence swallows the rest, a tilde fence may carry backticks) and delete only those that
   pin the removed implementation. List every deletion with its reason — the previous round lost a
   live condition's only guard this way, which is `IV-02`.
6. Add a **differential test against the corpus**: for every tracked `*.md`, the parser-derived
   visible set must equal what the guard computes. That is cheap, and it is the assertion that would
   have caught all seven findings at once.

#### Scope
- Files: `references/finding_guard.py`, `tests/test_finding_guard.py`, `pyproject.toml`
- Dependencies: `markdown-it-py` (which itself requires only `mdurl` — two packages, not an ecosystem)

#### Definition of Done
- [ ] no fence-parsing code of this repository's own remains in `finding_guard.py`
- [ ] `IV-01`'s container case, `IV-05`'s U+000B case and `IV-07`'s 4-space-indent case all behave as
      a renderer does — assert each against the parser, not against a reading of the spec
- [ ] a missing `markdown-it-py` exits 1 with an install instruction, and never falls back
- [ ] `check --root . --base HEAD` still `ok` over this repository, with the open count unchanged at
      181 unless a finding genuinely moves — **report the before/after count and explain any delta**
- [ ] the corpus differential test passes over every tracked `*.md`
- [ ] full Python suite green; `ruff format --check`, `ruff check`, `mypy` clean

#### Revert probe
Two: restore the hand-rolled opener check ahead of the parser; and revert the line splitting to
`str.splitlines()`. Predict each one's test names separately — the second is `IV-05`'s and it must
be shown to fail on its own.

#### Edge cases
- **The corpus is the hard case.** `references/review-lifecycle.md` and the ten documented templates
  quote lifecycle headings inside fences deliberately. Any change in what they parse to is a finding,
  not a fix — report the diff before and after.
- Indented code blocks (4-space, no fence) are quoted too and the old scanner never modelled them.
  Say what changes because of that.
- A `>` blockquote containing a fence.

#### Dependencies
- Blocked by: none · Blocks: nothing

---

### IMPL-2: Make partial reach a failure, not a number on a passing line

**Source:** `docs/impl-guides/code-review-report-v12-impl-guide-20260805-1022-verify-report-20260805-1147-impl-guide-20260805-1152-verify-report-20260805-1301.md#IV-09`
**Severity/Priority:** ⚠️ medium
**Workstream:** A — lifecycle guard
**Reasoning tier:** standard

#### Context
The reach rule is `if discovered and not reached` — a zero-check. Three separate routes produce
*partial* reach and all three exit 0 today:

- `diff.relative=true`, a documented and commonly-set git config, makes `git diff --name-only` print
  cwd-relative paths, so the normalisation strips a prefix that is not there.
- A symlinked `docs/audits` directory is followed by discovery and invisible to the reach set.
- A filename written NFD on macOS is discovered under its on-disk name while git stores NFC; the two
  strings never compare equal. **This one is live for any repository with accented filenames.**

Each is `compared 1 of 4` with a broken artifact among the three unreached, exiting 0. And the fix is
a threshold, not a mechanism: **both numbers are already computed and already printed on the `ok`
line.**

#### What to do
1. Refuse when reach is **less than** the discovered set, not only when it is zero. Name the
   unreached paths in the error — the operator needs to know *which* artifact went unchecked, and
   with the names in hand each of the three causes is diagnosable in one read.
2. A repository with no artifacts still reaches zero of zero legitimately and stays `ok`.
3. Test all three routes, and test the legitimate-zero case so the refusal is not a ban on empty
   repositories.
4. Consider whether the NFD case deserves normalisation rather than only a refusal — a refusal is
   correct and loud, but an accented filename is ordinary in this operator's repositories, so say
   what you decided and why.

#### Scope
- Files: `references/finding_guard.py`, `tests/test_finding_guard.py`

#### Definition of Done
- [ ] `compared C of T` with `C < T` exits 1 and names the unreached artifacts
- [ ] each of the three routes is covered by a test that fails without the change
- [ ] a repository with no artifacts stays `ok`
- [ ] `check --root . --base HEAD` still `ok` over this repository, `compared 360 of 360`
- [ ] full Python suite green

#### Revert probe
Restore the zero-check. Predict the test names for all three routes.

#### Edge cases
- An artifact legitimately untracked because it was just written — it is `changed`, so it is reached;
  confirm that, because otherwise this refuses every round's own new report.
- A `.gitignore`d artifact tree, which the previous round's reach assertion already refused.

#### Dependencies
- Blocked by: none · Blocks: nothing

---

## Execution plan

Runtime and workspace mode: resolved at execution time per `references/runtime-execution.md`.
Both cards write the same two files, so **one sequential owner**, `IMPL-1` first — it removes the
machinery `IMPL-2`'s neighbours sit beside.

### Round 1 — `high` (sequential, one agent)
- **Agent 1 — Workstream A: lifecycle guard** — IMPL-1, then IMPL-2 — files:
  `references/finding_guard.py`, `tests/test_finding_guard.py`, `pyproject.toml` — complexity: L —
  reasoning: high (resolved from high+standard; `IMPL-2` pays the uplift, and the round boundary a
  split would have cost is not worth paying for one threshold change in a file the same agent is
  already rewriting)

### Round 2 (sequential) — Integration
- Full documented gate list, every revert probe, the corpus differential, the before/after open
  count, and CLAUDE.md's fence gotcha rewritten — it will describe deleted code.

| Round | Agents | Cards | Complexity | Reasoning | Dependencies |
|---|---|---|---|---|---|
| 1 | 1 sequential | 2 | L | high | none |
| 2 | 1 sequential | integration | M | high | Round 1 |

## Handoff
- Source: `docs/impl-guides/code-review-report-v12-impl-guide-20260805-1022-verify-report-20260805-1147-impl-guide-20260805-1152-verify-report-20260805-1301.md`
- Scope: `docs/impl-guides/code-review-report-v12-impl-guide-20260805-1022-verify-report-20260805-1147-impl-guide-20260805-1152-verify-report-20260805-1301.md#IV-01`, `docs/impl-guides/code-review-report-v12-impl-guide-20260805-1022-verify-report-20260805-1147-impl-guide-20260805-1152-verify-report-20260805-1301.md#IV-02`, `docs/impl-guides/code-review-report-v12-impl-guide-20260805-1022-verify-report-20260805-1147-impl-guide-20260805-1152-verify-report-20260805-1301.md#IV-05`, `docs/impl-guides/code-review-report-v12-impl-guide-20260805-1022-verify-report-20260805-1147-impl-guide-20260805-1152-verify-report-20260805-1301.md#IV-07`, `docs/impl-guides/code-review-report-v12-impl-guide-20260805-1022-verify-report-20260805-1147-impl-guide-20260805-1152-verify-report-20260805-1301.md#IV-09`
- State: `planned`
- Evidence: `uncommitted`
- Next: `/start-impl docs/impl-guides/code-review-report-v12-impl-guide-20260805-1022-verify-report-20260805-1147-impl-guide-20260805-1152-verify-report-20260805-1301-impl-guide-20260805-1306.md`
