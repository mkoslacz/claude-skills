# SKILL.md Byte Budget

Shared budget for every `{skill}/SKILL.md` in this toolkit. The companion budget
for `CLAUDE.md` is in `references/claude-md-template.md`; the two are stated in
the same unit and checked the same way, with `wc -c`.

**Target size depends on what the skill is — measured in bytes, checked with `wc -c {skill}/SKILL.md`:**

- Procedure-only skill (one workflow, no area list): ~10,000-35,000 bytes
- Multi-area review skill (18-28 areas), after the per-area split: ~40,000-50,000 bytes
- **Hard cap: 88,000 bytes** (~22,000 tokens). Past it, move per-area material to
  `references/` — see the overflow target below.

At the historical ref where this budget was written, 13 of the then-17 skills measured inside the
first band, `ux-review` 39,854 and `legal-review` 46,337 inside the second, and
`conversion-review` 82,473 — the only file the cap actually binds, which is the
point: it is the one that was 166,391 before the split.

## Cross-cutting terminal marker

Every discovered `SKILL.md` carries the one literal terminal-continuation
marker owned by [`terminal-continuation.md`](terminal-continuation.md). It is a
small, intentional shared footprint: do not paraphrase or duplicate its router,
writer, handoff, or action-selection procedure in a skill body. The dynamic
contract test extracts that marker from the reference and requires it exactly
once in every present and future skill.

When a skill needs a terminal-specific fact, keep it short and local in its
terminal facts/constraints section. Graph-touching skills cite the shared
refresh proof and confirmation boundary; graphless skills do not invent graph
facts. Move any longer explanation to the shared reference or
`docs/pipeline-notes.md`, never by growing a second terminal algorithm in all
skills.

## Why bytes, and why this number

**A skill body is paid at invocation, and it is paid on top of `CLAUDE.md`.**
That is the whole cost model, and it is what makes the number different from
`CLAUDE.md`'s 40,000. `CLAUDE.md` is unconditional — every session, re-paid on
every compaction — so its share is deliberately small. A `SKILL.md` is
conditional: nothing pays for `conversion-review` unless someone invokes it. But
when it does fire, it fires at the *start* of the session that then has to hold
the entire job: the running product's DOM and network traces, the source the
findings are settled against, and a report that in this repository runs to 600
lines. The instructions and the work they describe come out of the same context.

**The figure comes from two derivations that agree:**

1. **The combined invocation share.** At roughly 4 bytes per token, 88,000 bytes
   is about 22,000 tokens — 11% of a 200,000-token working context. A review
   invocation pays `CLAUDE.md` as well, so the ceiling on instructions before the
   first tool call is 40,000 + 88,000 = 128,000 bytes ≈ 32,000 tokens, **16% of
   the context, leaving 84% for the audit itself**. Measured before the split,
   `conversion-review` alone was 166,391 bytes ≈ 41,600 tokens — 21% on its own
   and 26% with `CLAUDE.md`, a quarter of the session spent before the first
   screenshot. That is the number this cap exists to stop.
2. **The demonstrated floor plus measured maintenance growth.** With every
   per-area checklist moved to `references/`, the largest review procedure in the
   toolkit measures **82,473 bytes** — `conversion-review`'s preparation, ingress
   contract, protocols, prioritization rules, report template and the retained
   area index. A cap below that would forbid a procedure the toolkit actually
   uses. Above it sits the growth allowance: across 11 cross-cutting maintenance
   rounds measured in git history, a single `SKILL.md` moved by **127 to 1,030
   bytes** (median 290). The 5,527 bytes between the floor and the cap therefore
   cover roughly 19 such rounds at the median, or 5 at the largest observed.

**The allowance is deliberate, not slack.** A cap set flush against the measured
floor fires on the next cross-cutting edit and forces a curation pass every
round — the exact failure `CLAUDE.md` hit at 6 bytes of headroom. Structural
growth is a different thing and is not what the allowance is for: the +27,439
bytes that gave `conversion-review` its artifact-maturity axis and the +36,586
that rewrote `ux-review` are capability changes, and the moment to re-run the
split, not to spend the allowance.

## Overflow target: per-area `references/` files

When a skill exceeds the cap, the material that moves is the **per-area
checklists**, and the target is a file in the **top-level `references/`**
directory. Each skill directory carries a `references -> ../references` symlink,
so `references/{file}.md` resolves both in-repo and through the install symlinks;
a new file placed inside a skill directory does not resolve for any other skill
and must not be created there.

**Naming:** `{skill-name}-areas-{NN}-{NN}.md`, zero-padded, ranges contiguous and
non-overlapping — `references/conversion-review-areas-10-16.md`. One scheme
across every skill, so the file holding area 14 is derivable from the number
alone without reading an index.

**What moves and what stays.** Only the per-area checklists move. Everything that
makes the file the skill stays in `SKILL.md`: frontmatter and trigger phrases,
the procedure, every protocol, the prioritization rules, the report format, the
lineage routing and ingress rules, and every cross-cutting rule. Two constraints
follow:

- **The area index stays in `SKILL.md`.** A skill invoked with no area argument
  still has to know which areas exist. The index lists every area by number and
  title and cites exactly one reference file per area; only the checks beneath
  each heading move.
- **Two skills covering the same subject still get their own files.** The
  ownership fence between skills is deliberate — `ux-review` and
  `conversion-review` both look at above-the-fold economics and ask different
  questions about it. A shared area file would blur a boundary the toolkit
  documents on purpose.

**Content is moved, not summarized.** Verify it the way the `CLAUDE.md` overflow
was verified: take the set difference of area headings between the pre-change
file and the union of `SKILL.md` plus its new reference files, and require zero.
Rewriting a checklist while relocating it is how a review silently loses a check.

## Named exception: `start-impl`

`start-impl/SKILL.md` is **deliberately not split**, and the exemption rests on
its body's shape, not a byte count: it has no area list. Its body is one
continuous procedure: worktree isolation, base-commit verification, per-card
agent dispatch, model routing, the merge and the lineage record, each step
depending on the one before it. The per-area overflow target has nothing to
bite on, and cutting a linear procedure into reference files would put a
mid-procedure step behind a second file read. The criterion holds regardless of
size — it stays true as long as the body remains one procedure rather than
growing an area list — so it needs no edit when the file grows again. A second
named exception, should one ever be needed, extends the same test rather than
inventing a different one: procedure-only body, no area list.

**Every byte count below is history, and this paragraph is the reason the
criterion above is what carries the exemption.** The first version of this
section quoted 69,474 bytes and was 7,214 stale by the time anyone corrected it.
The correction quoted 76,688 and was 8,318 stale **within the same
implementation round**, because a sibling workstream grew the file between the
measurement and the merge. That correction's own replacement was stale again
before the round committed. Three successive attempts to state a live size
failed; `wc -c start-impl/SKILL.md` is the only answer that stays true.

It is named here rather than left as an unexplained large file. If it approaches
the cap, the remedy is a different one — split by execution phase (dispatch /
merge / record), not by area — and that split should be argued on its own
measurements when it is needed, not pre-emptively. **That condition is now met**:
measure the file and the cap, and if the head room is under about 5% the next
round which adds a procedure step should expect to argue the split rather than
absorb it. It crossed that line during the 2026-07-28 process-debt round.
