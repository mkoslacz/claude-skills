# Code Review — Full Audit v8

Partial review (areas: 3, 7).

## Audit Metadata
- **Date:** 2026-07-31 16:05:00
- **Branch:** main
- **Commit:** cc12fa7590f04f574875c3a32cdeb81039858ed5 — feat(skills)!: deduplicate skill prose — 66 KB out of SKILL.md mass [diet step 4]
- **Reviewer:** Claude (extended-code-review skill)
- **Toolkit version:** 4.0.0

## Source lineage (detached ingress receipt)
- **Planned review run / artifact IDs:** `run_code_review_v8_20260731` / `art_code_review_v8_20260731`
- **Status at report finalization:** pending detached ingress
- **Authority after ingress:** only the `review_ingested` graph event and its detached receipt bind the final content digest, canonical ref set, graph frontier, and producer-key → case/observation mapping.
- **Immutability rule:** never amend this Markdown after hashing to copy those values into it.

## Summary

This is a deliberately narrow review of two areas over the freshly cut lean
lineage root (diet steps 2–4, `docs/impl-guides/lineage-diet-plan-20260731.md`),
run as the live cycle of step 5. The surviving `lineage/` package is in good
shape for its age: error paths carry named codes rather than bare exceptions,
every `OSError` inside the digest and git-identity seams is converted at its
boundary, and the linter's "cannot be read" branches are documented where a
reader would otherwise add a redundant pre-check.

One critical defect is not in the code but in the contract that drives it: the
shared ingress recipe tells every review producer to stage its request inside
the working tree, and the lean admission — new in step 2 — refuses the tree that
staging just dirtied. The two instructions were written a release apart and
deterministically block each other, so no review can currently be admitted onto
the lean root by following the documented procedure. It was found by executing
that procedure, not by reading it.

Beyond that: one resilience gap where `OSError` escapes the CLI's status
contract as a traceback, and two duplications left behind by the cut, both of
which restate a load-bearing refusal in more than one place.

## Findings (sorted by severity)

| # | Type | Area | Severity | Location | Problem | Recommendation | Match |
|---|------|------|----------|----------|---------|----------------|-------|
| 1 | defect | 7. Error Handling & Resilience | ❌ crit. | references/review-ingress.md:109 | The documented ingress recipe writes its request under `.review-lineage/pending/`, which no `.gitignore` rule covers, so `git status --porcelain` reports one untracked path; the lean admission introduced in diet step 2 then refuses that same tree with `GIT_TREE_DIRTY:1`. Following the recipe as written deterministically blocks every review ingress on the lean root. Three sibling procedures stage the same way — `references/impl-guide-proposal.md:41` blocks the proposal ingress identically, and `references/active-backlog-companion.md:19,35,36` plus `references/impl-guide-active-backlog.md:40,42` write read-only command output that leaves residue blocking the next admission. The predecessor root tracked 555 files under `.review-lineage/pending/`, so the conflict did not exist before the cutover deleted them without adding an ignore rule. | Add `.review-lineage/pending/` to `.gitignore`. One rule covers all four sites, keeps the recipes' wording valid, and matches `references/lineage-v4.md:108`, which already calls the directory caller-written staging that is never ledger state. | |
| 2 | defect | 7. Error Handling & Resilience | ⚠️ med. | lineage/cli.py:349 | `run_gc` calls `lstat`, `unlink` and `rmdir` with no error handling, and `main()` (lineage/cli.py:1638) maps only `StaleGraphHead`, `LedgerError`, `GraphError`, `DigestError`, `GitHeadError` and `ValueError` onto `EXIT_BY_STATUS`. An `OSError` therefore escapes as a Python traceback on stderr with **nothing on stdout** and exit code `1`, which is not one of the contract's five statuses (0/10/11/12/13). Reproduced: `gc` against a `pending/` directory with mode 500 raises `PermissionError` and exits 1. The same class of escape exists in `lineage/model.py` at the unguarded `mkdir`/`touch`/`glob`/`unlink` calls in `_append_event`, `_initialize_ledger`, `_write_event_file`, `_load_event_files`, `_abort_initialization`, `append_verification_batch`, `recover_initialization` and `recover_verification_batch` — not reproduced here, but reachable on a read-only or permission-constrained checkout. | Catch `OSError` in `main()` and emit `{"status": "unavailable", "reasons": [...]}` with `EXIT_BY_STATUS["unavailable"]`, so the whole subcommand surface fails inside the status contract rather than only the handlers someone remembered. Guard it with a test asserting no handler can produce an exit code outside `EXIT_BY_STATUS`. | |
| 3 | duplication | 3. Duplication & Shared Mechanisms | 💡 low | lineage/ingress.py:363 | The divergent-frontier refusal is written out four times byte-identically — `lineage/ingress.py:363`, `lineage/ingress.py:1485`, `lineage/active_planning.py:508`, `lineage/projection.py:300` — plus a fifth warnings-shaped variant at `lineage/linter.py:397`. Rule of Three is exceeded, and the duplicated block is load-bearing: `references/lineage-v4.md` promises that a divergent frontier answers `ambiguous` and returns no rows on *every* read path, so the five copies must agree forever. | Extract one `divergent_frontier_refusal(graph)` helper returning the canonical `ambiguous` payload, and have the linter compose its warnings variant from it rather than restating the dict. | |
| 4 | duplication | 3. Duplication & Shared Mechanisms | 💡 low | lineage/git_head.py:73 | `current_git_ref_set` (lines 73–77) and `require_ref_set_matches_git` (lines 102–106) contain the same four-line block: `rev-parse HEAD`, `rev-parse HEAD^{tree}`, `status --porcelain`, and the `GIT_TREE_DIRTY:<n>` refusal. Two copies do not meet Rule of Three on their own, but what is duplicated is the write-time half of stale-head detection — one of the three invariants the diet plan protects — so a change applied to one copy silently weakens the invariant on the other path. | Extract a `_clean_head_and_tree(root) -> tuple[str, str]` helper that reads both SHAs and raises `GIT_TREE_DIRTY`, and call it from both functions. | |

Match unpopulated — this report was finalized before its detached ingress; read
`case_mapping` from the receipt for run `run_code_review_v8_20260731` / artifact
`art_code_review_v8_20260731`.

## Open on the graph

Re-derived immediately before finalization:

```bash
python3 references/lineage-v4.py project-cases --root .
```

```json
{"reasons": ["LEDGER_UNAVAILABLE"], "status": "unavailable", "warnings": []}
```

Exit code `12`. The status is **`unavailable`**, and the reason is that this
repository's graph is at `GENESIS`: the 2026-07-31 lean cutover archived the
predecessor ledger byte-for-byte at `.review-lineage-archive/20260731-v4/` and
left a fresh root holding no events at all. There are therefore no open cases to
list, and no case rows are being withheld.

Per `## Routing preflight` in `references/lineage-v4.md`, the row that applies is
"No graph (`GENESIS`), the invoked skill **is** a root review → proceed; its
ingest initializes the graph atomically". This review's own ingress is that
initialization. Work still open from before the cutover lives as a plain
markdown backlog in `docs/lineage-backlog-20260731.md`, which carries no live
graph authority and re-enters only through a new review or proposal ingest.

## Details per Area

### 3. Duplication & Shared Mechanisms — ⚠️

The cut left the package smaller than it has ever been (10,453 lines across 14
modules), and most of what it removed was genuine duplication: `digests.py` now
holds exactly one definition of what an artifact's digest is, and its docstring
records why the manifest walker died with it. The linter's second read of a
document is deliberate, confined to the case-opening subset, and justified in
place rather than left for a reader to rediscover.

Two restatements survive, both above. The divergent-frontier refusal (finding 3)
is the clearer breach — four identical copies, one variant, and a contract
sentence that binds all five to the same behaviour. The `git_head.py` pair
(finding 4) is only two copies, but they are two copies of an invariant the
project's own plan of record names as one of the three that must survive every
cut, which is what earns it a row rather than a mention.

Deliberate near-duplication checked and cleared: the six
`MISSING_REF:expected_graph_heads` sites are per-handler guards over different
request shapes, not one refusal copied; `except (OSError, json.JSONDecodeError)`
appears four times but the `cli.py` instance is the shared `load_json` seam and
the three in `model.py` guard reads of different on-disk structures with
different failure semantics.

### 7. Error Handling & Resilience — ❌

The named-code discipline is good. Every error carries a machine-readable
identifier with its context appended (`GIT_TREE_DIRTY:<n>`,
`SOURCE_HEAD_STALE:<field>:<stated>:<actual>`, `ARTIFACT_UNREADABLE:<name>`), and
the two exception boundaries that matter — `file_digest` and `git_head._git` —
convert `OSError` at the seam so callers never see a raw filesystem exception.
Both broad `except Exception:` blocks in `cli.py` are cleanup-then-re-raise, not
swallows. `project-cases`, `lint` and `project-cases --summary` were each
measured on the empty root and return exit `12` with a `LEDGER_UNAVAILABLE`
reason — the status contract holds where it is implemented.

It is not implemented everywhere, which is finding 2: `main()`'s five exception
families do not include `OSError`, and `run_gc` is the one CLI handler that
performs filesystem work outside a `try`. An AST scan of every handler in
`lineage/cli.py` confirms `run_gc` is the only such site in that module (the
apparent second hit, `_unlink_project_cases_compact_output_if_owned`, sits inside
`with suppress(OSError)`), while `lineage/model.py` has eight more in the ledger
write path.

Finding 1 is an error-handling defect of a different kind: the system fails
closed correctly and says exactly why, but the only documented route into it
guarantees that failure, and neither the recipe nor the error names the way out.
Failing closed is right; failing closed on the happy path is a defect.

## Quick Wins

1. `.gitignore` += `.review-lineage/pending/` — one line, unblocks the entire
   ingress surface (finding 1).
2. `except OSError` in `main()` mapped to `unavailable` — one site, covers every
   present and future subcommand (finding 2).
3. Extract the divergent-frontier refusal helper (finding 3) — mechanical, and
   the five call sites are already identical.

## Strategic Recommendations

None at this size. The package is 10k lines with a 962-test offline suite; the
two duplications are the kind that are cheaper to fix now than to govern with a
rule.

## Technical Debt

The `.review-lineage/pending/` directory has no lifecycle owner beyond `gc`
being available. Nothing runs it, no gate notices residue, and the predecessor
root reached 555 tracked staging files, 4.5 MB, before anyone looked. Ignoring
the directory (finding 1) removes the admission conflict but not the growth; a
periodic `gc` in whichever skill finishes a cycle would.

## Audit Statistics
- Files analyzed: 16 Python modules (`lineage/`, `tools/`), 48 test modules, 18 `SKILL.md` files, 47 shared references
- Findings: 1 critical, 1 medium, 2 low
- Areas ✅: —
- Areas ⚠️: 3
- Areas ❌: 7
- Areas not reviewed (partial run): 1, 2, 4, 5, 6, 8–24

## Suggested CLAUDE.md Updates

### Known Issues Updates
- Add finding 1 as the first entry once its case exists: the in-tree staging
  instruction versus the clean-tree admission is the kind of two-releases-apart
  contradiction that the Known Issues section exists to surface.

### Audit Baseline
- Maturity: mature toolkit, freshly cut lineage core
- Findings: 1 critical, 1 medium, 2 low (areas 3 and 7 only)
- Areas OK / needing attention: area 3 ⚠️, area 7 ❌

### Pattern Gaps to Document
- **A deletion that removes tracked files must ask whether the path now needs
  ignoring.** The cutover deleted 555 tracked files under
  `.review-lineage/pending/` and left the directory both untracked and
  un-ignored, which is what turned a clean-tree admission into a deadlock. The
  existing "a fix that names its sites will be incomplete" gotcha covers
  incomplete edits; this is its deletion-shaped sibling.

### Architecture Clarifications
- `references/lineage-v4.md:108` already states that `.review-lineage/pending/`
  is caller-written staging and never ledger state. Nothing in the repository's
  git configuration reflected that sentence. Worth stating in CLAUDE.md that the
  contract's storage boundary and `.gitignore` are two halves of one rule.
