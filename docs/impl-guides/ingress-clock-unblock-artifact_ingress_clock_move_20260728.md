# Integration receipt — unblocking the ingress clock

- **Artifact:** `artifact_ingress_clock_move_20260728`
- **Run:** `run_ingress_clock_move_20260728` (`run_type: integration`)
- **Operation:** `manual_hotfix` — attemptless movement record
- **Toolkit version:** 1.23.0

## What this receipt is

Code arrived in the working tree outside the pipeline. `attempt_ids` and
`case_ids` are both empty: this record claims **no repair, no case and no
closure**, per `### Out-of-pipeline code movement`.

It is unusual in one respect that must be stated rather than glossed: the change
it records is itself a **repair**, and the contract is explicit that a movement
record never stands in for work. It is recorded this way because the pipeline
could not open a case for the defect — the defect *was* that the pipeline could
open no case at all. The honest ledger is therefore this event **plus a real
attempt over the same defect afterwards**, which the review admitted immediately
after this movement makes possible.

## Heads

| | Ref set |
|---|---|
| `expected_head_set` (graph `current_refs`) | `sha256:815b4afe30c572ee8ca897ac5819007c7d38afe8e08cccf3b0e9448ccce26168` |
| `result_ref_set` (verified snapshot) | `sha256:dc9ac99552632dbf75072bff7492dbf18bfab732c8c12fd3c31efcc597f5a64b` |

Commit `06d6fde`. Snapshot `.review-lineage/pending/v5-ingress-fix.snapshot.json`,
`verify-snapshot` → `complete`. Exclusions: `DEFAULT_EXCLUSIONS` unioned with this
run's `docs/audits` and `docs/impl-guides`.

## What moved, and why it could not go through the pipeline

`lineage/ingress.py`, `lineage/cli.py` and `tests/test_lineage_v4_hardening.py`.
Every ingress — `ingest_review`, `ingest_proposal`, `ingest_findings`,
`ingest_merged_review` — gained an optional `recorded_at`, threaded from the CLI
request.

The block was real and measured. `_append_event`, added by IMPL-5 earlier the
same day, refuses an event whose `recorded_at` strictly precedes the maximum of
its parents'. This ledger is stamped in local wall-clock time (CEST) labelled
`Z`, so its head `evt_v5_impl_report` carried `2026-07-28T12:20:01Z` while true
UTC was `10:29:34Z`. An ingress builds its whole event itself and had no
`recorded_at` parameter, so it supplied `utc_now()` and was refused:

```
RECORDED_AT_PRECEDES_PARENT:2026-07-28T10:28:34Z:evt_v5_impl_report:2026-07-28T12:20:01Z
```

**No case could be opened on this graph for 1h50m**, and the defect that caused
it could not itself be planned through the graph during that window — opening
its case required the ingress the defect had disabled. That circularity is why
this is movement rather than an attempt.

Equality is accepted by the check, so a caller may restate the parent's own
instant; that is always legal and never widens the skew. `utc_now()` remains the
default. The three events of this movement record are stamped
`2026-07-28T12:20:01Z` — the parent's exact instant, the minimal honest
restatement.

## Provenance of the change

This is **finding 1** of
`docs/impl-guides/v5-remediation-impl-artifact_v5_impl_report_20260728.md`
(`artifact_v5_impl_report_20260728`, registered at
`sha256:58f96c6e555ebc7edae07ac18468ac58170b7818b81318fe2dbc4704c4be5c42`), and
the change implements that finding's own recommendation verbatim: *"give
`ingest-review` an explicit `recorded_at` the caller can set"*.

The finding was written before the block occurred, from the same reasoning; the
block then confirmed it in production. All four ingresses were changed rather
than the one that failed, because a fix that names only its observed site is the
failure mode this repository has recorded five times.

## Evidence

- `python3 -m unittest discover -s tests -t .` → **400 tests, OK** (was 398; two added)
- `python3 -m ruff check .` → clean · `python3 -m mypy` → clean, 13 source files
- Two new tests in `tests/test_lineage_v4_hardening.py`, both mutation-probed:
  removing `recorded_at` from one ingress signature failed the containment test
  naming `ingest_merged_review`; removing the CLI passthrough from
  `run_ingest_findings` failed the second test naming that handler. Both restored.
- **The change does not repair the defect it sits next to.** Row 7 of the review
  admitted immediately after this movement asserts that `ingest-proposal` silently
  drops items when the request uses the `findings` key. Re-reproduced on a clean
  repository *after* this change: `status: complete`, `appended: true`, `cases: 0`.
  `items=request.get("items", [])` is untouched.

## Boundary

Unverified. Not merged upstream, not deployed, not live. This event moves the
recorded code head and grants no other authority. It closes no case, and the
defect it carries still needs an attempt and a verification of its own.
