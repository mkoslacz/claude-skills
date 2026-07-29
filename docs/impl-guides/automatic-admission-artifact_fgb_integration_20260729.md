# Integration receipt — findings on the graph, round 4

- **Guide:** `art_fg_plan_20260729` at `sha256:0047d795da39a112cc45e544847d61b60384a0c875b42057792060d22518516b`, producing run `run_fg_plan_20260729`
- **Run:** `run_fgb_integration_20260729` (`integration`)
- **Artifact:** `artifact_fgb_integration_20260729` (`integration_receipt`)
- **Operation:** `cherry_pick`
- **Expected head:** `sha256:5886b955fcb195bab614740ad9ca33263866e5d40984f9e9e5d3c19c5d2d861a`
- **Result head:** `sha256:2e4e33dc20fdbfee2d7c13d65086419c84cf317b8a083922d87fcce93f817baa`
- **Manifest:** `.review-lineage/pending/run_fgb_integration_20260729.snapshot.json`, `verify-snapshot` → `complete`
- **Round commit:** `08e2e7fc88ce10997c4cfc6230713b27c76b8277`
- **Release:** 1.25.0, annotated tag `v1.25.0` on that commit

## Case scope — computed before this receipt was written

One attached attempt, so `case_ids` is exactly its scope: **1 case**, this
guide's third and last. Its other two closed on round 3's integration and are
still `open` — the postflight's `GUIDE_CASES_REMAIN_OUTSTANDING` names them
because only `/impl-verify` resolves a case, not an integration.

| Attempt | Card | Case | Workstream commit |
|---|---|---|---|
| `attempt_fg_b_automatic_admission` | IMPL-3 | `case_58608dce44ce7d9fb91eb791` | `397c655429dd04cda71b6d3ec7102b563b5f6b3d` |

`kind: capability`, so the attempt carries `approach_digest`.

## Route change

**None in direction.** The card required one of two named routes implemented and
the other recorded with its reason. **Widening who may admit** shipped:
`ingest-findings --artifact-file` reads the rows out of the registered document
through `lineage/findings_table.py` — round 3's parser, imported rather than
re-written — and `impl-verify` and `start-impl` carry that append for their own
artifact.

**Admitting inside `register-artifact` was rejected**, recorded in
`references/lineage-v4.md` `#### Reading the rows out of the registered document`
and beside `run_ingest_findings` in `lineage/cli.py`: a dedicated writer exists
to run exactly one check the graph cannot run for itself, and
`register-artifact`'s is "these bytes are this digest, at an admitted revision".
Folding admission in would make `_apply_artifact` a case-opening handler for
every artifact type there is — `guide`, `merged_review`, `session_note`,
`legacy` — and registration is the one step no flow can skip, so admission would
become unavoidable exactly where it is sometimes wrong (`merge-reviews` registers
a document over observations whose cases already exist).

## Authority boundary

`impl-verify` and `start-impl` may now open a case, which on an existing graph
only `impl-guide` could do. Three limits keep that safe, and each is enforced
rather than asserted: only the skill's **own** artifact at the digest just
registered; **opening is not closing** — a new case has no attempt, and
`verification_recorded` resolves only cases an attempt covers, so neither skill
can open a case and then close it; and nothing new is trusted, because the rows
come from bytes `register-artifact` already digest-bound, read by the same parser
`lint` uses.

## Two code/contract divergences repaired

Both are the "a fix that names its sites will be incomplete" class, from the
contract side:

- `CASE_OPENING_ARTIFACT_TYPES` was called a **three-member** closed set; the
  code has held **four** since the operator-proposal route landed. Now named
  rather than re-listed, guarded by a test asserting no member is enumerated in
  that slice, plus one checking the single section that legitimately introduces
  the set against the live constant.
- The provenance-writer table listed **seven** event types; `PROVENANCE_EVENT_WRITERS`
  holds **eight** — `findings_observed` → `ingest-findings` had a dedicated writer
  and no contract row, so the contract read as though `append` could emit it. Row
  added, and a test derives the check from the code.

`CLAUDE.md` carried the same defect in both numbers (six event types, five
writers named) and now states it against the symbol.

## Verification evidence at this head

| Gate | Result |
|---|---|
| `python3 -m unittest discover -s tests -t .` | 687 passed, 1 pre-existing skip (657 before this round, +30; 590 at the run's baseline) |
| `python3 -m ruff check .` | All checks passed |
| `python3 -m mypy` | Success: no issues found in 14 source files |
| branch coverage, `fail_under = 73` | TOTAL **78.5%** (77.5% at baseline); `lineage/cli.py` 92.3% |
| `./install.sh` | 17 skills, 34 links across 2 agents |
| `python3 references/lineage-v4.py lint --root .` | `complete`, no errors |

**The release-tag gate this run added caught its own release in progress.** After
`version.txt` went to `1.25.0` the suite failed with "version.txt is '1.25.0' but
the newest v* tag is 'v1.24.0'" — the transient red window that card documented
on purpose, closed by creating the annotated `v1.25.0` tag on the round commit.
Verified after: `git cat-file -t v1.25.0` → `tag`, newest tag `v1.25.0`,
`version.txt` `1.25.0`, suite 687 OK.

## `## AFTER ALL CARDS` writes, done before this round's commit

Per `### The last snapshot follows the last in-scope write`, the three in-scope
writes landed ahead of the commit whose tree this integration pins:

- `CLAUDE.md` — Known Issues re-derived from `project-cases` over 105 cases, the
  stale provenance-writer sentence repaired, three Key Conventions entries added.
  Its 40,000-byte cap bound **twice** during this round; four skill bullets and
  three context-flow bullets moved to `docs/pipeline-notes.md`. Final: 39,423
  bytes, 577 free.
- `version.txt` — 1.24.0 → 1.25.0.
- `CHANGELOG.md` — the `## [1.25.0] - 2026-07-29` entry.

## Boundary

This receipt records that code moved from one head to another and that the gates
above passed at the result head. It is **not** verification: the case in scope
remains `open`, the attempt remains `unverified`, nothing is merged to a remote
and nothing is deployed. Only `/impl-verify` may close a case.
