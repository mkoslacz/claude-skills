# Integration receipt — findings on the graph, round 3

- **Guide:** `art_fg_plan_20260729` at `sha256:0047d795da39a112cc45e544847d61b60384a0c875b42057792060d22518516b`, producing run `run_fg_plan_20260729`
- **Run:** `run_fga_integration_20260729` (`integration`)
- **Artifact:** `artifact_fga_integration_20260729` (`integration_receipt`)
- **Operation:** `cherry_pick`
- **Expected head:** `sha256:5e7a9164d7b52acbf16af156a9bb020377005c326307d2c5a45566e89b1c2a5a`
- **Result head:** `sha256:5886b955fcb195bab614740ad9ca33263866e5d40984f9e9e5d3c19c5d2d861a`
- **Manifest:** `.review-lineage/pending/run_fga_integration_20260729.snapshot.json`, `verify-snapshot` → `complete`
- **Round commit:** `5ad79769040851d2cb7886959213b47892fc25d7`

## Case scope — computed before this receipt was written

One attached attempt, so `case_ids` is exactly its scope: **2 of this guide's 3
cases**. `case_58608dce44ce7d9fb91eb791` (IMPL-3) is deliberately outstanding and
closes on the next round, which is why the postflight carries
`GUIDE_CASES_REMAIN_OUTSTANDING`.

| Attempt | Cards | Cases | Workstream commit |
|---|---|---|---|
| `attempt_fg_a_unadmitted_census` | IMPL-1, IMPL-2 | `case_209592ede3e31d0c4827f112`, `case_9359c4de19aa596ad50f9c73` | `dacb316b0c6a5d199ad5626830f8f9d6f810f964` |

These are `kind: capability` cases, so the attempt carries `approach_digest`
rather than `root_cause_digest`.

## Route change

**Yes.** The hypothesis — extend the check that already re-reads every registered
document, rather than add a second walker — shipped for the *walk*. Its stated
*mechanism* was refuted:

- The card's join is on `graph.observations`, which holds no `producer_key` at
  all. Measured on the real ledger: all 216 observations carry exactly
  `artifact_id`, `run_id`, `case_id`, `status`, `ref_set`. The workstream reached
  the same conclusion independently from the source side, naming the five-key
  literal in `_apply_observation` and the single write site
  `review_projections[(artifact_id, producer_key)]` inside `_apply_case_operations`.
- The join was therefore built on `graph.review_projections`, keyed
  `(artifact_id, producer_key)` — 120 entries across 16 of 77 artifacts. **The
  card's stated join would have reported every row of every artifact as
  unadmitted, forever.**
- Also refuted: "answering it costs no extra read". `file_digest` reads the bytes
  and discards them, and sharing one read would restate the digest definition
  inside the one function whose whole job is detecting a byte-level difference.
  The second read is confined to case-opening documents and measured below.

## Cross-file work applied at the merge

Two edits the workstream reported rather than made, both applied before its
`attempt_progressed`, so no deferral attempt was needed:

1. **`CLAUDE.md`** — the `lineage/` module bullet: `findings_table.py` added to
   the list, `13 files` → `14 files`, coverage figure refreshed.
   `tests/test_claude_md_enumerations.py` fails until this is applied, and it did
   (exactly two failures, nothing else) before the edit.
2. **`references/lineage-v4.md`** — the census paragraph after the
   `document_integrity` text. Owned by workstream B, which runs next.

Applying (1) pushed `CLAUDE.md` to 40,053 bytes, over its own 40,000-byte cap,
failing `ClaudeMdBudgetTests`. Two gotcha bullets moved their measured detail to
`docs/pipeline-notes.md#gotchas--full-list`, keeping the rule and the actionable
grep forms in `CLAUDE.md`. Result: 39,776 bytes, 224 free.

No `Ownership collision:` was reported.

## Verification evidence at this head

| Gate | Result |
|---|---|
| `python3 -m unittest discover -s tests -t .` | 657 passed, 1 pre-existing skip (632 before this round, +25) |
| `python3 -m ruff check .` | All checks passed |
| `python3 -m mypy` | Success: no issues found in **14** source files |
| branch coverage, `fail_under = 73` | TOTAL **78.3%** (from 77.6%); `findings_table.py` 100.0%, `linter.py` 97.5% |
| `./install.sh` | 17 skills, 34 links across 2 agents |
| `python3 references/lineage-v4.py lint --root .` | `complete`, no errors, one warning (below) |

## Orchestrator-owned DoD items run in the main checkout

**`lint --root .` on the real ledger — `complete`, exit 0.** Census:

```
unadmitted_findings: {'all_rows_admitted': 7, 'columns_unreadable': 4,
                      'no_findings_table': 4, 'not_case_opening': 55,
                      'other_repository': 0, 'rows_unadmitted': 7,
                      'unavailable': 0}
sum = 77 = counts['artifacts']            document_integrity: 77 verified
warnings = ['ARTIFACT_FINDINGS_UNADMITTED:art_pd_impl_report_20260728,
             art_pipeline_contract_20260728, artifact_pipeline_impl_report_20260727,
             artifact_pipeline_verify_report_20260727, artifact_v3_verify_report_20260727,
             artifact_v4_impl_report_20260728, artifact_v4_verify_report_20260728']
```

**The DoD's predicted value was wrong, and the honest result is recorded rather
than the predicted one.** The bullet reads "`lint --root .` over this
repository's real ledger reports **zero** unadmitted rows after the 2026-07-29
admission". It reports **56 rows across 7 artifacts**:

| rows | artifact |
|---|---|
| 14 | `art_pd_impl_report_20260728` |
| 12 | `artifact_v4_impl_report_20260728` |
| 10 | `artifact_pipeline_impl_report_20260727` |
| 9 | `art_pipeline_contract_20260728` |
| 5 | `artifact_v4_verify_report_20260728` |
| 4 | `artifact_pipeline_verify_report_20260727` |
| 2 | `artifact_v3_verify_report_20260727` |

The DoD's *intent* is met exactly: both artifacts admitted on 2026-07-29 —
`art_pd_v5p_verify_20260728` and `art_pd_pcp_verify_20260728` — report
`all_rows_admitted`. What the prediction missed is that the detector also finds
**real historical debt**, including the 14 rows of `art_pd_impl_report_20260728`
that `CLAUDE.md` already records as "remaining to be planned from that artifact".
Finding them is the capability working, not failing.

**Output-size delta over the real ledger** (IMPL-2, orchestrator-only):

```
lint output without the new keys ..........     613 bytes
+ unadmitted_findings census only .........     798 bytes  (+185, +30.2%)
+ unadmitted_findings_rows (56 rows) ......   19620 bytes  (+19007, +3100.7%)
```

Steady state on a fully-admitted ledger is the census alone: **+185 bytes**. The
56 rows are historical debt this run surfaced, not a permanent cost.

**Fingerprint agreement** (IMPL-1, orchestrator-confirms) — independently
reproduced before the workstream reported, against the real ledger:

```
producer 'impl-verify' + {type, severity, location, problem} trimmed+lowercased,
read from row 2 of docs/impl-guides/v5-process-verify-art_pd_v5p_verify_20260728.md
  -> sha256:3733b4026ad8fc2e40ffdae03771c98fb5a96272f7adaa28e47a19b5540f6760
recorded on case_2b2500b718c6d3c90f70ab52:
     sha256:3733b4026ad8fc2e40ffdae03771c98fb5a96272f7adaa28e47a19b5540f6760
```

Splitting on `(?<!\\)\|` parsed that table's 7 columns correctly, escaped pipe
included.

## Boundary

This receipt records that code moved from one head to another and that the gates
above passed at the result head. It is **not** verification: both cases in scope
remain `open`, the attempt remains `unverified`, nothing is merged to a remote
and nothing is deployed. Only `/impl-verify` may close a case.
