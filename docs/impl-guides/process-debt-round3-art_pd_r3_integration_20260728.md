# Integration receipt — process-debt round 3

## Lineage
- **Project:** `project_claude_skills` / `github.com/mkoslacz/claude-skills`
- **Integration run / receipt artifact:** `run_pd_r3_integration_20260728` / `art_pd_r3_integration_20260728`
- **Operation:** `cherry_pick`
- **Heads:** `sha256:1ea82fe479554c88047d9262cab78f31a9998cc8edcf133b62af77c329552258` → `sha256:b68e01fb82d5d5c0424551bda5ad9a3d9b06e99d6e90a9b3d7faa917884a954e`
- **Attempts bound:** two; **cases:** two, the exact union of those attempts' scopes
- **Authority:** this receipt records that work arrived and was integrated. It is not verification and closes no case.

## Semantic retrieval
- **Semantic summary:** Closes the four-guide process-debt round with its last two workstreams, both of which disproved their card's premise at the base and said so; carries this run's mandatory post-implementation writes — the graph-derived Known Issues re-derivation, the 1.24.0 bump and its changelog — inside the commit the integration pins.
- **Delivery state:** implemented and integrated; unverified. Not merged to any upstream, not deployed.
- **Provenance:** two agent commits cherry-picked onto `d693049`, plus one handed-over test patch and the orchestrator's cross-file edits; round commit `17eb61a`.
- **Retrieval terms:** project-cases title already present; TITLE_TRUNCATED marker; silent request default inventory; workstream owning no test file; last-round write ordering

## What was integrated

| Attempt | Card | Case | Agent commit | Merged as |
|---|---|---|---|---|
| `attempt_v5p_f_projection_text` | IMPL-12 | `case_5e5bea8df21e72c8da1663da` | `3de20db` | `4f4857a` |
| `attempt_pcv_a_request_defaults` | IMPL-1 | `case_afa70a753ea3422cdc8a4763` | `b1802d6` | `1daa546` |

Round commit `17eb61a`. Both attempts `implemented` / `unverified`.

## Gates at the integrated ref

```
unittest              590 tests, OK (round 2 left 554, +36)
ruff                  All checks passed
mypy                  Success: no issues found in 13 source files
coverage              77.5% branch (fail_under=73; round 2 left 77.3%)
install.sh            OK, run in the main tree only — a worktree is a
                      core.symlinks=false checkout and would misreport
lint --root .         complete, warnings [], document_integrity
                      verified 64 / mutated 0 / unavailable 0
```

## Both cards had their premise disproved at the base

**IMPL-12** was planned to add subject text to `project-cases`, on the finding
that the command returns no problem or location. `title` has been in
`_project_case` since the commit that created it, and the workstream walked all
335 events to establish that **no ledger event carries `problem` or `location`
at all**. The defect was documentation: the contract's enumeration of what the
command returns omits `title`, so an agent reading the contract correctly
concluded the check was unanswerable while the code was answering it.

Route 1 — return the observation's text — was rejected on measurement rather
than preference. The card asserted the `findings_observed` payload holds an
untruncated copy; it holds the byte-identical string and only when
`match == "new"`, so the payload is strictly poorer. Implementing route 1 would
have needed four modules the workstream does not own and would still answer
nothing for the 97 cases already on an append-only ledger.

Route 2 shipped: the check is restated against what the command returns, plus a
`TITLE_TRUNCATED` marker in `absent`. That marker is load-bearing — 20 of 97
titles are cut short, so without it a subject match silently misses on a fifth
of the graph. It is detected by the ellipsis and **not** by a length threshold,
because one untruncated title measures exactly 111 characters, the same as all
twenty truncated ones.

**IMPL-1** finished the site inventory an earlier card's DoD asked for and
skipped. Its three sites resolved as two exploitable and one exempt:
`run_ingest_findings` returned `complete` while reporting the findings were
already admitted; `run_ingest_merged_review`'s `presentation_rows` produced a
`complete` presentation-only merge carrying an empty presentation, reachable
only with the right graph shape — where every source found nothing, the coverage
rule accepts zero rows; `source_artifacts` is exempt because
`_prepare_merge_sources` rejects any list shorter than two.

Its guard is an absence test asserting the offender list is empty, keyed on
`(function, key)` pairs rather than line numbers — the card's own `:536/:557/:558`
were 108 lines stale, which is the case study. It derives "protected" from the
handler's body, requiring the refusal call at a **lower line number than the
read**, so a whitelist placed after the reads protects nothing.

**Neither handler had ever been reached by a CLI test.** The library functions
below them were well covered; the CLI layer where the defect lived was not
covered at all. That is why the defect survived a 554-test suite, and it is not
something a coverage percentage can show.

## A workstream that owned no test file

The guide's ownership map assigns four test files to round-1 workstreams and
none to Workstream F, whose card nevertheless requires test scenarios. The
workstream wrote 12 tests, ran them, mutation-probed all six of its pins, then
**reverted them** to respect exclusive ownership and handed the patch over.
Applied here. Had it been dropped, the fix would have shipped unguarded — the
loss this project has recorded under "a fix that names its sites will be
incomplete" six times across this round's three rounds.

## Cross-file work and mandatory writes applied at merge

- `impl-guide/SKILL.md` — the `ingest-findings` request keys, their three refusal reasons, and the caveat that `FINDINGS_ALREADY_ADMITTED` also answers an empty list, so it reads as "nothing was retained" rather than "your table is on the graph".
- `merge-reviews/SKILL.md` — the two list keys, their refusals, why `findings`/`items` get no correction on that path, and the empty-coverage case. Inserted as a new step, with the following two renumbered.
- `CLAUDE.md` — the Known Issues preamble now states how to match a described subject to a case and what `TITLE_TRUNCATED` means for that match.
- `tests/test_lineage_v4_projection.py` — Workstream F's handed-over patch.

**This is the run's last round, so its in-scope writes precede the round commit**
rather than following it: `CLAUDE.md` re-derived from the graph, `version.txt`
at 1.24.0, and the `CHANGELOG.md` entry all landed before `17eb61a`. The
integration therefore pins a tree that already contains them, which is what
keeps the next skill off `STALE_CODE_HEAD`. This receipt and the implementation
report sit under `docs/impl-guides`, which this project's recorded exclusion set
excludes, so writing them moves nothing.

## Per-attempt evidence

| Attempt | `evidence_digest` |
|---|---|
| `attempt_v5p_f_projection_text` | `sha256:247dd620261ba4092b361bcf8b4afa8f79cde6cede037141dc37a78fc48093b8` |
| `attempt_pcv_a_request_defaults` | `sha256:94c0362f855015cf3cd33ac356cdd38c137403c547c0be2089c9e9bb290f1086` |

## Postflight

`resolve` returned `complete` for both attempts in its one valid window — after
the progress events, before this integration.

`attempt_pcv_a_request_defaults` carried **no warning**: its guide has one case
and this attempt covers it. `attempt_v5p_f_projection_text` carried
`GUIDE_CASES_REMAIN_OUTSTANDING` naming eleven cases, and the mechanism is worth
stating exactly, because the two earlier receipts of this round describe it
loosely. `outstanding_case_ids` is **not** "cases this attempt does not cover" —
the resolver returns all twelve of that guide's cases, including the eleven
already attempted and integrated in round 1, and subtracts only this attempt's
own. A case leaves that list when it is **resolved**, not when it is attempted.
So the warning is the graph correctly saying the guide's work is not finished:
every case is attempted, none is verified, and `/impl-verify` is what clears it.

## Boundary

Two attempts are `implemented` and `unverified`, bringing this round's total to
fourteen across three integrations and twenty cases. No case outcome changed and
none may until an `impl-verify` run records one. Nothing here is merged upstream
or deployed.
