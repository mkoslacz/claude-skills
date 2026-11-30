# Specification — lifecycle-ref versus physical-path types

**Toolkit version:** 16.12.56
**Target:** `/Users/botmateusz/workspaces/claude/claude-skills-overhead-cuts`, branch `claude/delivery-overhead-cuts-20261013`, read at `37cbd246ee757ca31b27a5161d78d650a724191e` (16.12.56)
**Input:** Mateusz's decision G-408 "D1-B", item (1), in `docs/audits/operator-decisions-20261130-0909-structural-class-queue-and-iv01-carding.md`: "close the lifecycle-ref versus physical-path class at the type level, with two `NewType`s, `artifact_file`/`_blob_at` as the only conversion and mypy refusing a ref handed to Git history, `open` or an unfolded comparison". It reached this run through the coordinator's brief `…/c30-next-20261116/ptc/author-brief.md`, which runs in continuous mode. The brief's motivation and design are data to verify, not to copy. Every further open question takes the author's recommended default and is recorded as a coordinator default under register **G-418**, for Mateusz's review.
**Status:** draft — not a lifecycle artifact; promotion writes the source report `docs/audits/operator-findings-20261130-2340-lifecycle-path-types.md`

## What was measured

- **Ten releases repaired an instance of this class:** 16.8.1 (v19 CR-01), 16.8.3 (v21 CR-02), 16.9.0 (v22 CR-07), 16.12.23 (v99 CR-01), 16.12.24 (v100 CR-01), 16.12.47 (v142 CR-01), 16.12.51 (v149 CR-01), 16.12.53 (v150 CR-03), 16.12.54 (v153 CR-01) and 16.12.56 (v156 CR-02). The method has three steps:
  - `class_census.py` flags 18 CR/LCR/IV rows across all pragmatic reviews.
  - Every flagged row carries a hand adjudication; an unadjudicated row stops the reading.
  - Each instance maps to the oldest CHANGELOG section that cites it.

  The rule has existed as `CLAUDE.md` prose since `288cd96e` (2026-09-21). All ten releases came after it.
- **Nothing types the seam.** `tools/` and `references/` define no `NewType`. `references/finding_guard.py`'s `_canonical_artifact_path` reaches `tools/` through `report_preflight._guard()`, an `importlib` loader returning `ModuleType`, so every fold result is `Any` to mypy. mypy already runs `strict = true` over `tools`, `references` and `tools/codex` and passes on 55 files.
- **The two existing censuses are hand-listed taint trackers.** They are `physical_open_census` and `identity_spelling_census` in `tests/test_source_field_census.py`, added for v149 and v150, and both read `[]` at HEAD. Both still read `[]` when v153's `cycle_ledgers` repair (`a040fbbe`) and v156's `context_packet` repair (`3c2529da`) are reverse-applied, so two instances came after them and they did not see either.
- **Migration size** (`sinks.py`, `op01.sh`, `op03.sh` and two mypy probes, all at `37cbd246`):
  - **Fold calls:** 373 in `tools/` across 14 files. A re-export keeps all of them in place.
  - **Retyping `canonical_ref`:** with only its return retyped to `LifecycleRef`, mypy reports 12 errors, all in `tools/round_close.py`. They are annotations lost on values that were already folded: `_previous_head` folds but is typed `str | None`.
  - **Untyped folds and conversions:** 33 untyped `_canonical_artifact_path` references and 6 ad hoc `replace("docs/", "docs/plumbrule/", 1)` resolvers, in 12 files. The census already lists 7 resolver functions under `PHYSICAL_RESOLVERS`.
  - **Git sites:** 71 Git object, `ls-tree` or `--follow` sites in 59 functions across 23 `tools/` files. A provisional read classes about 29 of those functions as lifecycle.
  - **Disk reads:** 42 direct `root / x` content reads.
  - **Census table:** 88 `path:function` entries to classify.
  - **Two sinks annotated:** typing `path: PhysicalPath` on just `_committed_blob` and `_history` gives 23 `[arg-type]` errors in 3 files.

## Asked for

1. **Two `NewType`s and one conversion each way** (G-408 (1); brief design 1–2). `LifecycleRef` is the folded identity. `PhysicalPath` is the repository-relative path that exists on disk and in Git. Both live in one owning module, and nowhere else constructs them. `canonical_ref` returns `LifecycleRef`. The worktree and committed-tree resolvers return `PhysicalPath`, and the existing names (`artifact_file`, `_blob_at`, `committed_artifact_path`) become thin callers of them. *Acceptance:* the OP-01 sweep prints nothing; at HEAD it prints 40 lines.
2. **mypy refuses a ref handed to Git history, `open`, or an unfolded comparison** (G-408 (1); brief design 3, 5). The typed sinks are `blob_at`, `history` and `read_artifact`, each taking `path: PhysicalPath`. Every lifecycle Git object, history and content read in `tools/` goes through them. Identity comparisons and keyed lookups at the instance sites hold `LifecycleRef`. *Acceptance:* a misuse module reaches each refusal under the repository's own mypy configuration:
   - `history`, `blob_at` and `read_artifact` handed a `LifecycleRef` give `[arg-type]`;
   - `history` handed a bare `str` gives `[arg-type]`;
   - `LifecycleRef == PhysicalPath` gives `[comparison-overlap]`;
   - the correct use passes.

   The OP-02 sweep prints nothing; at HEAD it prints 5 lines.
3. **A code-owned census that fails when a new sink appears unannotated** (brief design 4–5). It is not a prose list. Every Git object, history and `ls-tree` site and every direct `root / x` content read in `tools/` outside the owning module must meet one condition: it is gone into the typed sinks, or its `path:function` is in the census's `NOT_LIFECYCLE` table with a reason. Each sink's `path` stays annotated `PhysicalPath`. *Acceptance:* the OP-03 sweep prints nothing; at HEAD it prints 114 lines. A planted `f"{commit}:{path}"` in a new function prints its site, and reverting `blob_at`'s annotation prints the owning module.
4. **No runtime behaviour change** (brief design 6). `NewType` is erased at runtime. The existing suite and both layouts' consumer-chain cells stay green and unchanged.
5. **Honest sizing** (brief design 4). The measurements above are carried into the report, and the boundary is the smallest closed one: `tools/*.py`. All ten instances' toolkit sites lie there; v149 also had one test reader.

## Proposed (not asked for)

1. **P1 — a third `NewType`, `WrittenRef`, for refs read from Markdown.** This would apply to the shared Source and card readers, `_previous_head`, `ledger_parent` and table-row readers. *Why:* `NewType` over `str` cannot refuse `str == LifecycleRef`, `str in set[LifecycleRef]` or a substring search, because `str` overlaps its own subtype. Measured: neither line is flagged under `--strict`. So the written-versus-folded comparisons of v153, v156 CR-02, v142's subset check and v150's text search stay outside the two-type boundary. A `WrittenRef` compared with a `LifecycleRef` would be `[comparison-overlap]`. *Cost:* every Markdown ref reader's return type changes, with a fallout mypy has not yet measured, and the G-408 decision names two types. · **accept / drop / defer** — unanswered; not promoted.
2. **P2 — retire `physical_open_census` and `identity_spelling_census` once the typed boundary covers their shapes.** *Why:* they are about 550 lines of hand-listed taint tracking (`REF_CALLS`, `WRITTEN_REF_CALLS`, `PHYSICAL_RESOLVERS`) that missed v153 and v156. *Cost:* they also scan the staged gate reader modules under `tests/`, which mypy does not check, so removing them drops that coverage. · **accept / drop / defer** — unanswered; not promoted.

## Open questions (each answered by a G-418 coordinator default)

- **Owning module.** Default: a new leaf, `tools/lifecycle_paths.py`, for three reasons:
  - `references/finding_guard.py` is loaded as `ModuleType`, so its types never reach `tools/`.
  - `tools/round_close.py` is 9,000+ lines and imports `context_packet`, which would have to import the types back.
  - `references/artifact_roots.py` does not exist.

  `report_preflight._guard` moves into it or is imported from it, so the module stays a leaf.
- **Conversion names.** Default: `canonical_ref -> LifecycleRef`, `physical_path(root, value) -> PhysicalPath` (worktree) and `committed_physical_path(root, commit, value) -> PhysicalPath` (at a commit). `artifact_file` keeps returning an absolute `Path` built from `physical_path`, so its 21 call sites do not move.
- **An escape hatch for names Git printed.** Default: none. Such a name passes through the resolver, where the exact path wins.
- **Boundary.** Default: `tools/*.py`. `references/` keeps the reader authority (`finding_guard`) and the probe workspace, and `tests/` stays covered by the existing taint censuses.
- **Unfolded comparisons.** Default: the two types refuse folded-versus-physical comparisons (`[comparison-overlap]`) and keyed lookups with a `str` or `PhysicalPath` (`[index]`, `[call-overload]`). A bare-`str` `==` or `in` stays a named residual, which is P1.
- **Disk-read census form.** Default: direct `root / x` content reads only. An indirect `p = root / x; p.read_text()` is a named residual.
- **Test homes.** Default: `tests/test_lifecycle_paths.py` (unit tests plus the mypy misuse test) and `tests/test_lifecycle_path_census.py` (the census).
- **The rule's prose owner.** Default: the existing `CLAUDE.md` Lifecycle sentence "Alias folding belongs …" is amended in place to name `tools/lifecycle_paths.py` and the census (about +120 B). `CLAUDE.md` reaches no invocation family.
- **Severity.** Default: `medium` for all three findings, floor `medium`.

## Out of scope

- G-408 item (2), the layout-differential run of the lifecycle tests. It is a separate later cycle.
- `references/finding_guard.py`'s internal Git and identity handling, and `references/scratch_workspace.py`.
- Discovery globs and regular expressions that already match both roots (`docs/(?:plumbrule/)?…`). They discover physical paths; they do not convert identities.
- Any `SKILL.md` or mandatory-path reference.
- Retiring the taint censuses (P2) and a third type (P1).
- Reading any consumer repository.
